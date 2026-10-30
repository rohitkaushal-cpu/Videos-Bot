"""Cut-point check on a delivered render: what happens at every cut, measured on the pixels and the audio.
Idea borrowed from browser-use/video-use (MIT): self-eval the RENDERED output at every cut boundary, never the sources.

    python -I -X utf8 scripts/cut_check.py --mp4 <render.mp4> [--film-dir <project>] [--cuts 10.7,17.6] [--out <dir>]

Cuts = picture cuts found in the render (frame difference) + the edges in film/timeline.json if --film-dir is given
(INTRO, END - OUTRO_LEN, xfades, cards, splits) + any --cuts. Checks:
  flash_frame     no single frame that differs from both neighbours while they match each other (a stray frame)
  cut_click       advisory: ranks the 3 cuts with the sharpest broadband transient, to listen to first (no pass/fail:
                  on a finished mix plosives and music score as high as a click)
  section_level   intro / end card short-term loudness within 8 dB of the body (v-use: "an end card 15 dB under the
                  dialogue is a bug"); reported per section either way
Writes <out>/cuts_sheet.jpg: one row per cut, 8 frames around it (-4..+3) and the waveform +-0.5 s with the cut marked.
Look at the sheet; the numbers only catch what can be measured.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

try:
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
    FF = "ffmpeg"

ap = argparse.ArgumentParser()
ap.add_argument("--mp4", required=True)
ap.add_argument("--film-dir")
ap.add_argument("--cuts", default="")
ap.add_argument("--out")
A = ap.parse_args()
MP4 = Path(A.mp4)
OUT = Path(A.out) if A.out else MP4.parent / "qa" / "cuts"
OUT.mkdir(parents=True, exist_ok=True)
SR, SW, SH = 48000, 320, 180
results = []


def res(name, ok, detail):
    results.append({"test": name, "pass": bool(ok), "detail": detail})
    print(f"{'PASS' if ok else 'FAIL'}  {name:14} {detail}")


def probe_fps():
    e = subprocess.run([FF, "-hide_banner", "-i", str(MP4)], capture_output=True, text=True).stderr
    for tok in e.split(","):
        if tok.strip().endswith(" fps"):
            return float(tok.split()[0])
    return 30.0


FPS = probe_fps()
raw = subprocess.run([FF, "-loglevel", "error", "-i", str(MP4), "-vf", f"scale={SW}:{SH}", "-f", "rawvideo",
                      "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
V = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW, 3)
G = V.mean(3).astype(np.float32)
pcm = subprocess.run([FF, "-loglevel", "error", "-i", str(MP4), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
X = np.frombuffer(pcm, np.float32)
dur = len(G) / FPS
print(f"{MP4.name}: {len(G)} frames at {FPS:g} fps ({dur:.2f} s), audio {len(X) / SR:.2f} s")

# picture cuts: a frame-to-frame jump well above the local motion
d = np.r_[0, np.abs(np.diff(G, axis=0)).mean((1, 2))]
cuts = set()
for i in range(1, len(d)):
    loc = np.median(d[max(1, i - 15):i + 15])
    if d[i] > 18 and d[i] > 5 * max(loc, 1):
        cuts.add(round(i / FPS, 3))
TL = {}
if A.film_dir:
    p = Path(A.film_dir) / "film/timeline.json"
    if p.exists():
        TL = json.load(open(p, encoding="utf8"))
        for k in ("INTRO",):
            if k in TL: cuts.add(TL[k])
        if "END" in TL and "OUTRO_LEN" in TL: cuts.add(TL["END"] - TL["OUTRO_LEN"])
        cuts.update(TL.get("xfades", []))
        for grp in ("cards", "splits"):
            for c in TL.get(grp, []):
                cuts.update([c["in"], c["out"]])
cuts.update(float(c) for c in A.cuts.split(",") if c.strip())
cuts = sorted(c for c in cuts if .2 < c < dur - .2)
merged = []
for c in cuts:                                         # timeline edge and detected cut count once
    if not merged or c - merged[-1] > .25:   # a dissolve's edges and centre also count once
        merged.append(c)
cuts = merged
print(f"{len(cuts)} cuts: " + ", ".join(f"{c:.2f}" for c in cuts))

# flash_frame: i differs from i-1 and i+1, but i-1 and i+1 agree
flashes = []
for i in range(1, len(G) - 1):
    a, b = d[i], np.abs(G[i + 1] - G[i]).mean()
    if a > 12 and b > 12 and np.abs(G[i + 1] - G[i - 1]).mean() < .35 * min(a, b):
        flashes.append(f"{i / FPS:.2f}s (frame {i})")
res("flash_frame", not flashes, ", ".join(flashes[:8]) or "none")

# cut_click (advisory): short broadband transient at the cut, HF (>6 kHz) energy of a 2 ms frame vs the 40 ms around it.
# On a finished mix plosives and music reach the same scores (v11: natural max 21.7 dB), so this ranks the cuts to listen
# to first; it does not pass or fail the film. The waveform in the sheet is the other half of the check.
from scipy.signal import butter, sosfilt
SOS = butter(4, 6000, "hp", fs=SR, output="sos")


def transient_db(c):
    a, b = int((c - .1) * SR), int((c + .1) * SR)
    if a < 0 or b > len(X): return 0.0
    e = sosfilt(SOS, X[a:b]) ** 2
    e = e[: len(e) // 96 * 96].reshape(-1, 96).mean(1)
    best = max(e[k] / (np.median(np.r_[e[k - 12:k - 1], e[k + 2:k + 13]]) + 1e-12) for k in range(20, 80))
    return 10 * np.log10(best)


tr = sorted(((transient_db(c), c) for c in cuts), reverse=True)
print("INFO  cut_click      listen first at: " + ", ".join(f"{c:.2f}s ({v:.0f} dB)" for v, c in tr[:3]))

# section_level: short-term loudness (3 s, ebur128) averaged per section
e = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(MP4), "-vn", "-af", "ebur128=framelog=info", "-f", "null", "-"],
                   capture_output=True, text=True).stderr
ST = []
for ln in e.splitlines():
    if "Parsed_ebur128" in ln and " t:" in ln and " S:" in ln:
        t = float(ln.split(" t:")[1].split()[0]); s = float(ln.split(" S:")[1].split()[0])
        ST.append((t, s))
ST = np.array(ST) if ST else np.zeros((0, 2))


def lvl(a, b):
    s = ST[(ST[:, 0] >= a + 1.5) & (ST[:, 0] <= b + 1.5), 1] if len(ST) else []   # S at t covers t-3..t
    s = [v for v in s if v > -70]
    return 10 * np.log10(np.mean(10 ** (np.array(s) / 10))) if s else None


if "INTRO" in TL and "END" in TL:
    endIn = TL["END"] - TL.get("OUTRO_LEN", 0)
    secs = {"intro": (0, TL["INTRO"]), "body": (TL["INTRO"], endIn), "end card": (endIn, TL["END"])}
else:
    secs = {"first 3 s": (0, 3), "body": (3, dur - 3), "last 3 s": (dur - 3, dur)}
L = {k: lvl(*v) for k, v in secs.items()}
body = L.get("body")
bad = [k for k, v in L.items() if k != "body" and v is not None and body is not None and abs(v - body) > 8]
res("section_level", not bad, "  ".join(f"{k} {v:.1f}" if v is not None else f"{k} silent" for k, v in L.items())
    + " LUFS-S" + (f"; off by >8 dB: {bad}" if bad else ""))

# sheet
try:
    font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 14)
except OSError:
    font = ImageFont.load_default()
TW, TH, WH, PAD = 200, 113, 60, 8
rows = []
for c in cuts:
    ci = int(round(c * FPS))
    row = Image.new("RGB", (8 * (TW + 4) + PAD * 2, TH + WH + 34), (18, 18, 22))
    dr = ImageDraw.Draw(row)
    dr.text((PAD, 4), f"cut {c:.2f}s  (frames {ci - 4}..{ci + 3})", fill=(235, 235, 235), font=font)
    for k, fi in enumerate(range(ci - 4, ci + 4)):
        if 0 <= fi < len(V):
            row.paste(Image.fromarray(V[fi]).resize((TW, TH)), (PAD + k * (TW + 4), 24))
        if fi == ci:
            dr.rectangle((PAD + k * (TW + 4) - 2, 22, PAD + k * (TW + 4) + TW + 1, 24 + TH + 1), outline=(255, 140, 60), width=2)
    seg = X[max(0, int((c - .5) * SR)):int((c + .5) * SR)]
    if len(seg):
        w = row.width - PAD * 2; y0 = 24 + TH + 6 + WH // 2
        env = np.abs(seg[: len(seg) // w * w]).reshape(w, -1).max(1) if len(seg) >= w else np.abs(seg)
        for x, v in enumerate(env):
            dr.line((PAD + x, y0 - v * WH / 2, PAD + x, y0 + v * WH / 2), fill=(140, 180, 255))
        dr.line((PAD + w // 2, y0 - WH / 2, PAD + w // 2, y0 + WH / 2), fill=(255, 140, 60))
    rows.append(row)
if rows:
    sheet = Image.new("RGB", (rows[0].width, sum(r.height for r in rows)), (18, 18, 22))
    y = 0
    for r in rows:
        sheet.paste(r, (0, y)); y += r.height
    sheet.save(OUT / "cuts_sheet.jpg", quality=88)
    print("wrote", OUT / "cuts_sheet.jpg")
json.dump({"cuts": cuts, "results": results}, open(OUT / "cut_check.json", "w"), indent=1)
sys.exit(1 if any(not r["pass"] for r in results) else 0)
