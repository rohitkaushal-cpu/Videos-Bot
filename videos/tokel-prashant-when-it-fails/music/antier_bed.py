"""Music bed from the published Antier/Tokel video (Vts7Hg7In2w, Rohit's pick): music stem separated with
Demucs (htdemucs, two-stems) in references/r3, then shortened to this film's length with one splice.
The splice removes a whole span from the steady middle, at the pair of points whose rhythm (onset envelope)
and harmony (chroma) match best, joined with a 0.8 s equal-power crossfade; the track's own intro and outro stay.
    python -I -X utf8 music/antier_bed.py -> music/antier_bed.wav
"""
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = Path(__file__).parent
SRC = HERE.parents[1] / "references/r3/sep/htdemucs/a48/no_vocals.wav"
TL = json.load(open(HERE.parent / "film/timeline.json", encoding="utf8"))
x, sr = sf.read(SRC, dtype="float32")
if sr != 48000:                                  # Demucs writes 44.1 kHz; the film mix is 48 kHz
    x = resample_poly(x, 160, 147, axis=0).astype(np.float32) if sr == 44100 else resample_poly(x, 48000, sr, axis=0).astype(np.float32)
    sr = 48000
L = len(x) / sr
# the track fades out by itself from ~164.5 s; keep it full under the end card: its 163.5 s lands 0.5 s before END
D = 163.5 - (TL["END"] - .5)                      # seconds to remove
hop = 1024
mono = x.mean(1)
frames = np.lib.stride_tricks.sliding_window_view(mono, 4096)[::hop] * np.hanning(4096)
S = np.abs(np.fft.rfft(frames, axis=1))
flux = np.maximum(0, np.diff(np.log1p(S), axis=0)).sum(1); flux = np.r_[0, flux]
freqs = np.fft.rfftfreq(4096, 1 / sr)
pc = np.round(12 * np.log2(np.maximum(freqs, 1) / 440)) % 12
band = (freqs > 80) & (freqs < 4000)
chroma = np.stack([S[:, band & (pc == k)].sum(1) for k in range(12)], 1)
chroma /= np.linalg.norm(chroma, axis=1, keepdims=True) + 1e-9
fps = sr / hop
W = int(3 * fps)


def score(a, b):
    fa, fb = flux[a - W:a + W], flux[b - W:b + W]
    r = np.corrcoef(fa, fb)[0, 1]
    c = (chroma[a - W:a + W] * chroma[b - W:b + W]).sum(1).mean()
    return r + c


best = (-9, 0, 0)
for a_s in np.arange(40, L - D - 30, .05):              # cut out [a, b) with b - a in D +- 0.6 s
    a = int(a_s * fps)
    for d in np.arange(D - .6, D + .6, .02):
        b = int((a_s + d) * fps)
        s = score(a, b)
        if s > best[0]:
            best = (s, a_s, a_s + d)
s, a_s, b_s = best
print(f"splice {a_s:.2f} -> {b_s:.2f} (removes {b_s - a_s:.2f} s), match {s:.3f}")
xf = int(.8 * sr); ia, ib = int(a_s * sr), int(b_s * sr)
t = np.linspace(0, np.pi / 2, xf)[:, None]
mid = x[ia - xf // 2:ia + xf // 2] * np.cos(t) + x[ib - xf // 2:ib + xf // 2] * np.sin(t)
y = np.concatenate([x[:ia - xf // 2], mid, x[ib + xf // 2:]])[:int(TL["END"] * sr)]
f = int(2.5 * sr); y[-f:] *= (np.linspace(1, 0, f) ** 1.6)[:, None]       # our own fade, under the end card
print(f"length {len(y) / sr:.2f} s for film END {TL['END']}")
sf.write(HERE / "antier_bed.wav", y, sr)
json.dump({"source": str(SRC), "splice_from": round(a_s, 3), "splice_to": round(b_s, 3), "match": round(float(s), 3)},
          open(HERE / "antier_bed.json", "w"), indent=1)
