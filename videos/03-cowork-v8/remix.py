"""Re-voice Rohit's Cowork film (Abstraxn_KYI_Film_v8) with Voice B, keeping every animation in sync.

audio/accomp.wav    music + sfx with the original narration removed (demucs htdemucs)
audio/vocals.wav    the original narration (used only to match level)
audio/sentences.json  every narration sentence with its original start time (Whisper word timings)
voiceB/             the same sentences in Rohit's cloned voice (roheit_voice.py)

Each new sentence starts exactly where the original one did; one that would run into the next sentence
is time-compressed (pitch kept) just enough to fit. Output: renders/Abstraxn_KYI_Film_v8_RohitVoice.mp4
(video stream copied untouched).
    python -I -X utf8 remix.py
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
SRC = HERE / "src" / "Abstraxn_KYI_Film_v8.mp4"


def load(path, ch=1):
    raw = subprocess.run([FF, "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", str(ch), "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, ch).copy() if ch > 1 else np.frombuffer(raw, dtype=np.float32).copy()


def stretch(clip, factor):
    """Speed up by `factor` with ffmpeg atempo (pitch preserved)."""
    if factor <= 1.001:
        return clip
    tmp_in, tmp_out = HERE / "audio" / "_in.wav", HERE / "audio" / "_out.wav"
    sf.write(tmp_in, clip, SR)
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(tmp_in), "-filter:a", f"atempo={factor:.4f}", str(tmp_out)], check=True)
    return sf.read(tmp_out, dtype="float32")[0]


def lufs(path):
    out = subprocess.run([FF, "-hide_banner", "-i", str(path), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(out[out.rindex("I:"):].split()[1])


def main():
    S = json.loads((HERE / "audio" / "sentences.json").read_text(encoding="utf8"))
    words = json.loads((HERE / "voiceB" / "words.json").read_text(encoding="utf8"))
    vb = load(HERE / "voiceB" / "voice.mp3")
    acc = load(HERE / "audio" / "accomp.wav", 2)
    orig_v = load(HERE / "audio" / "vocals.wav")
    N = len(acc)
    voice = np.zeros(N, np.float32)
    report = []
    for i, s in enumerate(S):
        ws = [w for w in words if w["l"] == i]
        a0, a1 = max(0, ws[0]["s"] - .05), ws[-1]["e"] + .12
        clip = vb[int(a0 * SR):int(a1 * SR)]
        start = s["s"]
        nxt = S[i + 1]["s"] if i + 1 < len(S) else N / SR
        room = nxt - start - .06
        f = len(clip) / SR / room if room > 0 else 1
        if f > 1:
            clip = stretch(clip, min(f, 1.25))
        fade = int(.01 * SR)
        clip[:fade] *= np.linspace(0, 1, fade); clip[-fade:] *= np.linspace(1, 0, fade)
        a = int(start * SR)
        seg = clip[:N - a]
        voice[a:a + len(seg)] += seg
        report.append((s["id"], round(start, 2), round(len(clip) / SR, 2), round(room, 2), round(f, 3)))
    # same clarity chain as film 01: high-pass, 2-5 kHz presence, gentle 2:1 compression
    voice = sosfilt(butter(2, 90, "high", fs=SR, output="sos"), voice)
    voice = voice + .4 * sosfilt(butter(2, [2000, 5000], "band", fs=SR, output="sos"), voice)
    env = np.convolve(np.abs(voice), np.ones(int(.02 * SR)) / int(.02 * SR), mode="same")
    thr = np.percentile(env[env > 1e-4], 70)
    gain = np.where(env > thr, (thr / np.maximum(env, 1e-9)) ** .5, 1.0)
    voice = voice * np.convolve(gain, np.ones(int(.01 * SR)) / int(.01 * SR), mode="same")
    # match the original narrator's loudness against the music (speech-active RMS), then +1.5 dB for clarity
    act = lambda x: np.sqrt(np.mean(x[np.abs(x) > .02] ** 2))
    voice *= act(orig_v) / act(voice) * 10 ** (1.5 / 20)
    mix = acc + voice[:, None]
    mix = mix / max(np.abs(mix).max(), 1e-6) * .95
    raw = HERE / "audio" / "mix_raw.wav"
    sf.write(raw, mix, SR)
    target = lufs(HERE / "audio" / "orig.wav")
    p1 = subprocess.run([FF, "-hide_banner", "-i", str(raw), "-af", f"loudnorm=I={target}:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    js = json.loads(p1[p1.rindex("{"):p1.rindex("}") + 1])
    af = (f"loudnorm=I={target}:TP=-1:LRA=11:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(raw), "-af", af, "-ar", str(SR), str(HERE / "audio" / "mix.wav")], check=True)
    out = HERE / "renders" / "Abstraxn_KYI_Film_v8_RohitVoice.mp4"
    out.parent.mkdir(exist_ok=True)
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(SRC), "-i", str(HERE / "audio" / "mix.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "272k", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    for r in report:
        print(*r, "STRETCHED" if r[4] > 1 else "")
    print("target LUFS", target, "->", out)


if __name__ == "__main__":
    main()
