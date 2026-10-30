"""Master: voice at -14 + a light music bed (ducked under voice, lifted on the end card), then composite -> renders/final.mp4 + .srt
    python -I -X utf8 final.py
"""
import json
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
TL = json.load(open(HERE / "film/timeline.json", encoding="utf8"))
SR, FPS = 48000, 30
INTRO, END, CUT_END = TL["INTRO"], TL["END"], TL["CUT_END"]
N = int(round(END * FPS)) * SR // FPS


def fit(x, n):
    if x.ndim == 1:
        x = np.repeat(x[:, None], 2, 1)
    return np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]


def movavg(x, w):
    c = np.cumsum(np.concatenate([np.zeros(w // 2 + 1), x, np.zeros(w)]))
    return (c[w:w + len(x)] - c[:len(x)]) / w


def rms_db(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


v, sr = sf.read(HERE / "work/voice.wav", dtype="float32"); assert sr == SR
voice = np.zeros((N, 2), np.float32)
a = int(INTRO * SR)
voice[a:a + len(v)] = (np.repeat(v[:, None], 2, 1) if v.ndim == 1 else v)[:N - a]

bed = fit(sf.read(HERE / "music/bed.wav", dtype="float32")[0], N)

# voice-activity envelope -> ducking (30 ms attack, 450 ms release)
hop = int(.01 * SR)
e = np.sqrt(np.convolve(voice[:, 0] ** 2, np.ones(hop * 5) / (hop * 5), mode="same"))[::hop]
speak = (20 * np.log10(e + 1e-9) > -40).astype(float)
g = np.zeros_like(speak); cur = 0.0
for i, s in enumerate(speak):
    cur += (s - cur) * (.3 if s > cur else .02); g[i] = cur
duck = np.interp(np.arange(N) / hop, np.arange(len(g)), g)

talk = slice(int((INTRO + 1) * SR), int((CUT_END - 1) * SR))
talking = np.repeat(speak, hop)[:N][talk] > .5
v_db = rms_db(voice[talk][talking]); m_db = rms_db(bed[talk])
base = 10 ** ((v_db - 16 - m_db) / 20)            # bed sits 16 dB under the voice in pauses
gain = base * 10 ** (-8 * duck / 20)              # ducks a further 8 dB while he speaks
# end card: no voice, bed comes up (to voice-5)
t = np.arange(N) / SR
full = 10 ** ((v_db - 5 - m_db) / 20)
lift = np.clip((t - (CUT_END - .3)) / .7, 0, 1)
gain = gain + (full - gain) * lift

mix = voice + bed * gain[:, None]
tail = int(.4 * SR); mix[-tail:] *= np.linspace(1, 0, tail)[:, None]   # clean bed tail at the end
raw = HERE / "work/mix_raw.wav"
sf.write(raw, mix / max(np.abs(mix).max(), 1e-6) * .95, SR, subtype="FLOAT")


def integrated(path):
    e = subprocess.run([FF, "-hide_banner", "-i", str(path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(e[e.rindex("I:"):].split()[1])


master = HERE / "work/mix.wav"
LIM = ",aresample=192000,alimiter=limit=0.85:attack=1:release=60:level=false,aresample=48000"
gdb = -14 - integrated(raw)
for _ in range(2):
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(raw), "-af", f"volume={gdb:.2f}dB" + LIM, "-ar", "48000", str(master)], check=True)
    gdb += -14 - integrated(master)
print("mastered; bed gain", round(20 * np.log10(base), 1), "dB")


def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}".replace(",1000", ",999")


srt = HERE / "renders/final.srt"
subs = sorted((c["in"], c["out"], c["txt"]) for c in TL["captions"] if c.get("txt"))
srt.write_text("".join(f"{i}\n{ts(x)} --> {ts(y)}\n{t}\n\n" for i, (x, y, t) in enumerate(subs, 1)), encoding="utf8")

dst = HERE / "renders/final.mp4"
subprocess.run([sys.executable, "-I", "-X", "utf8", str(HERE / "comp.py"), "final", str(master), str(dst)], check=True)
print("wrote", dst, "and", srt)
