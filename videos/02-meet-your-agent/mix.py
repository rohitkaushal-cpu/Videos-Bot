"""Film 02 sound: dialogue + soft music bed + UI sounds -> audio/mix.wav (-14 LUFS) -> renders/meet-your-agent.mp4.
Dialogue-led like the reference: music sits low under speech and lifts in the montage and on the end card.
    python -I -X utf8 mix.py
"""
import json
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf

HERE = Path(__file__).parent
SFX = HERE.parent / "01-the-email" / "audio" / "sfx"
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000
TL = json.loads((HERE / "timeline.json").read_text(encoding="utf8"))
L = {l["id"]: l for l in TL["lines"]}
END = TL["end"]
N = int(END * SR)
db = lambda x: 10 ** (x / 20)


def load(path, start=0.0, ch=2):
    raw = subprocess.run([FF, "-loglevel", "error", "-ss", str(start), "-i", str(path), "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, ch).copy()


def ramp(g, t0, t1, v0, v1):
    a, b = int(t0 * SR), int(t1 * SR)
    g[a:b] = np.linspace(v0, v1, max(1, b - a))


def main():
    voice = load(HERE / "audio" / "dialogue.wav")[:N]
    voice = np.pad(voice, ((0, N - len(voice)), (0, 0)))
    music = load(HERE / "audio" / "music.mp3", 0.0)[:N]
    music = np.pad(music, ((0, max(0, N - len(music))), (0, 0)))

    g = np.full(N, db(-21.0))                                   # bed under conversation
    ramp(g, 0, 1.5, db(-40), db(-18))
    m0, m1 = L["d05"]["e"] + .3, L["d06"]["s"] - .1               # montage lift
    ramp(g, m0 - .3, m0 + .4, db(-21), db(-12)); g[int((m0 + .4) * SR):int((m1 - .5) * SR)] = db(-12); ramp(g, m1 - .5, m1 + .3, db(-12), db(-21))
    e0 = L["d14"]["e"] + .3                                       # end card lift and fade
    ramp(g, e0, e0 + 1.0, db(-21), db(-11)); g[int((e0 + 1.0) * SR):] = db(-11); ramp(g, END - 2.5, END, db(-11), 0)
    env = np.convolve(np.abs(voice[:, 0]), np.ones(int(.15 * SR)) / int(.15 * SR), mode="same")
    g *= 1 - .5 * np.clip(env / (env.max() * .2), 0, 1)           # duck a little more on every word
    music *= g[:, None]

    cues = [(1.2, "start", -16), (L["d03"]["e"] - .4, "chime", -14), (L["d11"]["s"] + .1, "click_tone", -10), (L["d12"]["s"], "approve", -16),
            (L["d06"]["s"] - 1.2, "email_pop", -12), (END - 5.4, "whoosh_cine", -12)]
    for lid in ("d01", "d02", "d04", "d05", "d06", "d07", "d08", "d09", "d10", "d12", "d13", "d14"):   # message lands
        cues.append((L[lid]["s"] - .05, "pop", -20))
    fx = np.zeros((N, 2), np.float32)
    for t, name, gain in cues:
        clip = load(SFX / f"{name}.mp3"); a = int(t * SR)
        seg = clip[:N - a] * db(gain); fx[a:a + len(seg)] += seg

    mix = voice + music + fx
    mix = mix / max(np.abs(mix).max(), 1e-6) * .9
    sf.write(HERE / "audio" / "mix_raw.wav", mix, SR)
    p1 = subprocess.run([FF, "-hide_banner", "-i", str(HERE / "audio" / "mix_raw.wav"), "-af", "loudnorm=I=-14:TP=-1:LRA=9:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    js = json.loads(p1[p1.rindex("{"):p1.rindex("}") + 1])
    af = (f"loudnorm=I=-14:TP=-1:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(HERE / "audio" / "mix_raw.wav"), "-af", af, "-ar", str(SR), str(HERE / "audio" / "mix.wav")], check=True)
    out = HERE / "renders" / "meet-your-agent.mp4"
    subprocess.run([FF, "-loglevel", "error", "-y", "-framerate", "30", "-i", str(HERE / "renders" / "frames" / "%05d.jpg"), "-i", str(HERE / "audio" / "mix.wav"),
                    "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", "-shortest",
                    "-movflags", "+faststart", str(out)], check=True)
    print("wrote", out)


if __name__ == "__main__":
    main()
