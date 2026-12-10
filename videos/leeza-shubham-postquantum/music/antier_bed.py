"""Music bed for the Leeza & Shubham post-quantum film — SAME track as the Shivam film
(Antier/Tokel video Vts7Hg7In2w, Rohit's pick), separated to its instrumental stem by
music/fetch_stem.py.

Shivam's film was 1:48, so its bed just removed a span to shorten the track. This film is ~15 min,
so the ~164 s stem is LOOPED to the cut length: we find the internal seam whose rhythm (onset flux)
and harmony (chroma) self-match best, and repeat the body across that seam with 0.8 s equal-power
crossfades, keeping the track's own intro once at the top and its own outro once at the end, then a
2.5 s fade under the end card.

    python -I -X utf8 music/antier_bed.py [LENGTH_SECONDS]

LENGTH comes from film/timeline.json ("END") when the body cut exists; pass it on the CLI to pre-build.
"""
import json, sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = Path(__file__).parent
SRC = HERE.parents[1] / "references/r3/sep/htdemucs/a48/no_vocals.wav"

# target length
TLJSON = HERE.parent / "film/timeline.json"
if len(sys.argv) > 1:
    END = float(sys.argv[1])
elif TLJSON.exists():
    END = float(json.load(open(TLJSON, encoding="utf8"))["END"])
else:
    sys.exit("no length: pass LENGTH_SECONDS or build film/timeline.json first")

x, sr = sf.read(SRC, dtype="float32")
if x.ndim == 1:
    x = x[:, None]
if sr != 48000:
    x = resample_poly(x, 160, 147, axis=0).astype(np.float32) if sr == 44100 else resample_poly(x, 48000, sr, axis=0).astype(np.float32)
    sr = 48000
L = len(x) / sr
print(f"stem {L:.1f} s, target {END:.1f} s")

# ---- analysis frames for seam matching ----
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

INTRO, OUTRO = 12.0, 14.0   # keep the track's own opening and its own tail once

def score(a, b):
    fa, fb = flux[a - W:a + W], flux[b - W:b + W]
    r = np.corrcoef(fa, fb)[0, 1]
    c = (chroma[a - W:a + W] * chroma[b - W:b + W]).sum(1).mean()
    return r + c

# best loop seam inside the steady middle: jump from late point `b` back to early point `a`
best = (-9, 0, 0)
for a_s in np.arange(INTRO, L - OUTRO - 40, .1):
    a = int(a_s * fps)
    for b_s in np.arange(a_s + 30, L - OUTRO, .1):
        b = int(b_s * fps)
        s = score(a, b)
        if s > best[0]:
            best = (s, a_s, b_s)
s, a_s, b_s = best
print(f"loop seam {b_s:.2f} -> {a_s:.2f} (body {b_s - a_s:.2f} s), match {s:.3f}")

xf = int(.8 * sr)
ia, ib = int(a_s * sr), int(b_s * sr)
t = np.linspace(0, np.pi / 2, xf)[:, None]
head = x[:ib - xf // 2]                       # intro + one body pass, up to the seam-out point
body_in = x[ia - xf // 2:ib - xf // 2]        # a looping body chunk (seam-matched both ends)

y = head.copy()
tail = x[int((L - OUTRO) * sr):]              # the track's own outro
while len(y) / sr < END - OUTRO:
    mid = y[-xf:] * np.cos(t) + body_in[:xf] * np.sin(t)
    y = np.concatenate([y[:-xf], mid, body_in[xf:]])
# crossfade into the real outro, then trim and fade
mid = y[-xf:] * np.cos(t) + tail[:xf] * np.sin(t)
y = np.concatenate([y[:-xf], mid, tail[xf:]])[:int(END * sr)]
f = int(2.5 * sr); y[-f:] *= (np.linspace(1, 0, f) ** 1.6)[:, None]
print(f"length {len(y) / sr:.2f} s for film END {END}")
sf.write(HERE / "antier_bed.wav", y, sr)
json.dump({"source": str(SRC), "track": "Vts7Hg7In2w (Antier/Tokel, Rohit's pick)",
           "loop_seam_from": round(b_s, 3), "loop_seam_to": round(a_s, 3),
           "match": round(float(s), 3), "length": round(len(y) / sr, 2)},
          open(HERE / "antier_bed.json", "w"), indent=1)
