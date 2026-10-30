"""Full QA on renders/final.mp4: specs, loudness, content, cut frames, shake, contact sheets.
    python -I -X utf8 qa.py
"""
import json
import shutil
import subprocess
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
PROBE = shutil.which("ffprobe") or "ffprobe"
MP4 = HERE / "renders/final.mp4"
TL = json.load(open(HERE / "film/timeline.json"))
PLAN = json.load(open(HERE / "work/plan.json"))
W, H, FPS = 1080, 1920, 30
OUT = HERE / "work/qa"; OUT.mkdir(parents=True, exist_ok=True)
fails = []


def frame(t):
    r = subprocess.run([FF, "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(MP4), "-frames:v", "1",
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(r, np.uint8).reshape(H, W, 3) if len(r) >= W * H * 3 else None


print("=== SPECS ===")
meta = subprocess.run([PROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
                       "stream=width,height,r_frame_rate,nb_frames", "-show_entries", "format=duration",
                       "-of", "default=noprint_wrappers=1", str(MP4)], capture_output=True, text=True).stdout
print(meta.strip())
dur = float([l for l in meta.splitlines() if l.startswith("duration")][0].split("=")[1])
if abs(dur - TL["END"]) > 0.2:
    fails.append(f"duration {dur:.2f} != END {TL['END']:.2f}")

print("\n=== LOUDNESS ===")
eb = subprocess.run([FF, "-hide_banner", "-i", str(MP4), "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
                    capture_output=True, text=True).stderr
tail = eb[eb.rindex("Integrated loudness"):]
print(tail[:220])
I = float(tail[tail.index("I:") + 2:].split()[0])
tp = float(tail[tail.index("Peak:") + 5:].split()[0]) if "Peak:" in tail else 0
if abs(I + 14) > 1.0:
    fails.append(f"loudness {I} not ~-14")
if tp > -1.0:
    fails.append(f"true peak {tp} > -1 dBTP")

print("\n=== CONTENT (captions) ===")
for c in sorted(TL["captions"], key=lambda c: c["in"]):
    t = c.get("txt", "")
    print(f"  {c['in']:5.2f}-{c['out']:5.2f}  {t}")
    if "—" in t or "–" in t:
        fails.append(f"em/en dash in caption: {t}")
for bad in ["Instanodes ", "insta nodes", "agentic RPC", "x 402", " staked.staked"]:
    if any(bad in c.get("txt", "") for c in TL["captions"]):
        fails.append(f"bad token '{bad}'")

print("\n=== CONTACT SHEET (full timeline) ===")
times = [round(i * TL["END"] / 23, 2) for i in range(24)]
ims = []
for t in times:
    im = frame(t)
    if im is None:
        im = np.zeros((H, W, 3), np.uint8)
    sm = cv2.resize(im, (300, 533))
    cv2.putText(sm, f"{t:.1f}", (8, 522), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 2)
    ims.append(sm)
cols = 8
while len(ims) % cols:
    ims.append(np.zeros((533, 300, 3), np.uint8))
rows = [np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]
cv2.imwrite(str(OUT / "timeline.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 86])
print("wrote work/qa/timeline.jpg")

print("\n=== CUT FRAMES (first frame of each shot: blink/frozen/open-mouth check) ===")
ims = []
for p in PLAN:
    t = p["cut_start"] + 0.05
    im = frame(t)
    if im is None:
        continue
    sm = cv2.resize(im, (300, 533))
    cv2.putText(sm, f"{p['beat'][:9]} {t:.1f}", (8, 522), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 255, 255), 1)
    ims.append(sm)
cols = 8
while len(ims) % cols:
    ims.append(np.zeros((533, 300, 3), np.uint8))
rows = [np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]
cv2.imwrite(str(OUT / "cuts.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 86])
print("wrote work/qa/cuts.jpg")

print("\n=== SHAKE TEST (text shimmer on overlay frames; camera/hands excluded) ===")
# Measure the GRAPHICS layer only (work/ovl alpha*luma): isolates text rasterisation shimmer from camera + hand motion.
def ovl_lum(f):
    im = cv2.imread(str(HERE / f"work/ovl/{f:05d}.png"), cv2.IMREAD_UNCHANGED)
    if im is None:
        return None
    if im.shape[2] == 4:
        a = im[..., 3].astype(np.float32) / 255
        return cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) * a
    return cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)


mx = 0
for lo, hi in [(118, 129), (700, 708), (1328, 1336)]:          # a caption hold, the dashboard, the agentic log
    prev = None
    for f in range(lo, hi):
        g = ovl_lum(f)
        if g is None:
            continue
        g = g[1300:1900, 40:1040]
        if prev is not None:
            (dx, dy), _ = cv2.phaseCorrelate(prev, g)
            mx = max(mx, (dx ** 2 + dy ** 2) ** .5)
        prev = g
print(f"  max overlay-text jitter: {mx:.3f} px")
if mx > 0.4:
    fails.append(f"shake {mx:.3f}px > 0.4 (text shimmer)")

print("\n=== RESULT ===")
if fails:
    print("FAIL:")
    for f in fails:
        print("  -", f)
else:
    print("ALL AUTOMATED CHECKS PASS")
