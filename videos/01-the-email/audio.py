"""Mix voice + music + sfx -> audio/mix.wav, master to -14 LUFS, mux with renders/frames -> final mp4.

    python -I -X utf8 audio.py          # mix + encode renders/the-email.mp4
Music: Mixkit "Raising Me Higher" (id 34), started 8 s in so its lift lands on the closing lines.
The turn: from the email the music thins (low-pass, down 7 dB); on "KYI doesn't." it drops to a
near-silent beat, then swells back on "The money never moves."
"""
import json
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000
CUE = json.loads((HERE / "sfx.json").read_text())
TL = json.loads((HERE / "timeline.json").read_text())
L = {l["id"]: l for l in TL["lines"]}
END = CUE["end"]
N = int(END * SR)
MUSIC_OFFSET = 8.0


def load(path, start=0.0):
    raw = subprocess.run([FF, "-loglevel", "error", "-ss", str(start), "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def db(x):
    return 10 ** (x / 20)


def ramp(t0, t1, v0, v1):
    """Piecewise gain curve helper: returns (index array slice, values)."""
    a, b = int(t0 * SR), int(t1 * SR)
    return a, b, np.linspace(v0, v1, max(1, b - a))


def main():
    voice = load(HERE / "audio" / "voice.wav")[:N]
    # voice clarity: high-pass the rumble, lift presence (2-5 kHz) so consonants cut through, gentle compression
    sos_hp = butter(2, 90, "high", fs=SR, output="sos")
    sos_pr = butter(2, [2000, 5000], "band", fs=SR, output="sos")
    voice = sosfilt(sos_hp, voice, axis=0)
    voice = voice + 0.45 * sosfilt(sos_pr, voice, axis=0)
    env_v = np.convolve(np.abs(voice[:, 0]), np.ones(int(.02 * SR)) / int(.02 * SR), mode="same")
    thr = np.percentile(env_v[env_v > 1e-4], 70) if (env_v > 1e-4).any() else 1.0
    gain = np.where(env_v > thr, (thr / np.maximum(env_v, 1e-9)) ** 0.5, 1.0)   # 2:1 above the threshold
    voice = voice * np.convolve(gain, np.ones(int(.01 * SR)) / int(.01 * SR), mode="same")[:, None]
    voice = np.pad(voice, ((0, N - len(voice)), (0, 0)))

    music = load(HERE / "audio" / "music" / "34.mp3", MUSIC_OFFSET)[:N]
    music = np.pad(music, ((0, max(0, N - len(music))), (0, 0)))

    # --- music gain automation ---
    g = np.full(N, db(-15.0))
    a, b, v = ramp(0, .6, db(-30), db(-15)); g[a:b] = v                       # fade in under the brand open
    # ducking under the voice (smoothed envelope)
    env = np.abs(voice[:, 0])
    win = int(.12 * SR)
    env = np.convolve(env, np.ones(win) / win, mode="same")
    duck = np.clip(env / (env.max() * .25), 0, 1)
    rel = int(.35 * SR)
    k = np.convolve(duck, np.ones(rel) / rel, mode="same")
    g *= 1 - .62 * np.clip(k * 1.6, 0, 1)                                       # about -8 dB while the voice speaks
    # the turn
    t_mail, t_hit, t_back = L["s11"]["s"] - .2, L["s13"]["s"], L["s13b"]["s"] - .15
    a, b, v = ramp(t_mail, t_mail + 1.2, 1, db(-7)); g[a:b] *= v; g[b:int(t_hit * SR)] *= db(-7)
    a, b, v = ramp(t_hit - .05, t_hit + .05, db(-7), db(-40)); g[a:b] *= v
    g[int((t_hit + .05) * SR):int(t_back * SR)] *= db(-40)
    a, b, v = ramp(t_back, t_back + 1.6, db(-14), 1); g[a:b] *= v
    # tail fade
    a, b, v = ramp(END - 2.8, END, 1, 0); g[a:b] *= v
    # low-pass blend during the tension
    sos = butter(4, 900, "low", fs=SR, output="sos")
    lp = sosfilt(sos, music, axis=0)
    mix_lp = np.zeros(N)
    a, b, v = ramp(t_mail, t_mail + 1.0, 0, 1); mix_lp[a:b] = v; mix_lp[b:int(t_back * SR)] = 1
    a, b, v = ramp(t_back, t_back + 1.4, 1, 0); mix_lp[a:b] = v
    music = music * (1 - mix_lp[:, None]) + lp * mix_lp[:, None]
    music *= g[:, None]

    # --- sfx ---
    fx = np.zeros((N, 2), np.float32)
    for t, name, gain in CUE["cues"]:
        clip = load(HERE / "audio" / "sfx" / f"{name}.mp3")
        if name == "typing":
            clip = clip[:int((L["s6"]["s"] - t - .6) * SR)]
            fade = int(.25 * SR)
            clip[-fade:] *= np.linspace(1, 0, fade)[:, None]
        a = int(t * SR)
        if a >= N:
            continue
        seg = clip[:N - a] * db(gain)
        fx[a:a + len(seg)] += seg

    mix = voice * db(0) + music + fx
    peak = np.abs(mix).max()
    mix = mix / max(peak, 1e-6) * .9
    raw = HERE / "audio" / "mix_raw.wav"
    sf.write(raw, mix, SR)
    # two-pass loudness normalisation to -14 LUFS, true peak -1 dB (the reference sits at -14.6)
    p1 = subprocess.run([FF, "-hide_banner", "-i", str(raw), "-af", "loudnorm=I=-14:TP=-1:LRA=9:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    js = json.loads(p1[p1.rindex("{"):p1.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(raw), "-af", af, "-ar", str(SR), str(HERE / "audio" / "mix.wav")], check=True)
    print("mixed; input", js["input_i"], "LUFS")

    out = HERE / "renders" / "the-email.mp4"
    subprocess.run([FF, "-loglevel", "error", "-y", "-framerate", "30", "-i", str(HERE / "renders" / "frames" / "%05d.jpg"),
                    "-i", str(HERE / "audio" / "mix.wav"), "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "256k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
