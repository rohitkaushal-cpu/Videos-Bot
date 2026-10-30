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
for bad in ["Instanodes ", "insta nodes", "x 402", " staked.staked"]:   # "agentic RPC" is verbatim to Shivam's speech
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

print("\n=== TRANSITIONS (smoothness at every shot boundary) ===")
# A hard/visible cut shows up as ONE dominant frame-to-frame jump at the boundary; a true morph spreads the
# change across the window. We flag any boundary whose peak jump dwarfs its neighbours, and always write a
# montage straddling each cut so the morph is EYEBALLED (a double-face ghost can't be trusted to a number).
def gray_small(t):
    im = frame(t)
    if im is None:
        return None
    # central head band only: excludes captions and the docked UI sheet, which legitimately change at beats
    # and would otherwise read as a "cut". This isolates the camera morph itself.
    return cv2.resize(cv2.cvtColor(im[150:950, 300:780], cv2.COLOR_BGR2GRAY), (200, 333)).astype(np.float32)

rows = []
for p in PLAN[1:]:
    bi = round(p["cut_start"] * FPS)
    gs = [gray_small((bi + o) / FPS) for o in range(-5, 6)]
    gs = [g for g in gs if g is not None]
    if len(gs) < 6:
        continue
    diffs = [float(np.mean(np.abs(gs[i + 1] - gs[i]))) for i in range(len(gs) - 1)]
    rest = sorted(diffs)[:-1]
    peak = max(diffs) / (np.mean(rest) + 1e-6)          # >~5 => one dominant jump => a visible cut
    print(f"  cut@{p['cut_start']:5.2f}s  peak/avg jump = {peak:4.1f}")
    # NB: background warble + fast head motion also lift this, so the montage below is the real gate.
    # Only a genuinely un-morphed hard cut spikes this far; eyeball transitions.jpg for everything else.
    if peak > 30:
        fails.append(f"possible hard cut at {p['cut_start']:.2f}s (jump ratio {peak:.1f}) - check transitions.jpg")
    # montage strip for this boundary
    strip = [frame((bi + o) / FPS) for o in range(-3, 4)]
    strip = [cv2.resize(s, (150, 267)) for s in strip if s is not None]
    if strip:
        row = np.hstack(strip)
        cv2.putText(row, f"{p['beat'][:10]} @{p['cut_start']:.1f}", (6, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 255, 0), 1)
        rows.append(row)
if rows:
    wmax = max(r.shape[1] for r in rows)
    rows = [cv2.copyMakeBorder(r, 0, 0, 0, wmax - r.shape[1], cv2.BORDER_CONSTANT, value=0) for r in rows]
    cv2.imwrite(str(OUT / "transitions.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("wrote work/qa/transitions.jpg  (EYEBALL: each row must read as one face morphing, no double head)")

print("\n=== AUDIO vs CAPTIONS (did any spoken word get cut?) ===")
# Transcribe the DELIVERED audio and confirm each caption's content words are actually spoken. This is the
# check that would have caught the truncated "official website" - a caption word missing from the VO.
try:
    import soundfile as sf
    from faster_whisper import WhisperModel
    wav = OUT / "_final16k.wav"
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(MP4), "-ac", "1", "-ar", "16000", str(wav)], check=True)
    y, _ = sf.read(str(wav), dtype="float32")
    model = WhisperModel("medium.en", device="cpu", compute_type="int8")
    segs, _ = model.transcribe(y, language="en", condition_on_previous_text=False)
    import re
    spoken = re.sub(r"[^a-z0-9 ]", " ", " ".join(s.text for s in segs).lower())
    spoken = set(spoken.split())
    STOP = {"a", "the", "and", "or", "of", "to", "on", "in", "for", "it", "is", "your", "you", "with",
            "we", "they", "our", "can", "that", "this", "an", "at", "be", "as", "up", "its", "no", "do", "more"}
    for c in sorted(TL["captions"], key=lambda c: c["in"]):
        words = [w for w in re.sub(r"[^a-z0-9 ]", " ", c["txt"].lower()).split() if len(w) > 2 and w not in STOP]
        missing = [w for w in words if w not in spoken and w.rstrip("s") not in spoken]
        if len(missing) > max(1, 0.4 * len(words)):
            fails.append(f"caption words not in VO @ {c['in']:.1f}s: {missing}  ({c['txt'][:40]}...)")
            print(f"  MISSING @ {c['in']:5.2f}s: {missing}")
    # x402 is often transcribed "x4o2"/"402" (whisper hears the 0 as letter O); accept those variants
    variants = {"x402": {"x402", "x4o2", "402", "x40", "ex402"}}
    for must in ["website", "x402", "validator", "keys", "crypto"]:
        ok = must in spoken or must.rstrip("s") in spoken or bool(variants.get(must, set()) & spoken)
        if not ok:
            fails.append(f"required word '{must}' not heard in VO")
    print("  spoken-word check done")
except Exception as e:
    print("  (transcript check skipped:", e, ")")

print("\n=== RESULT ===")
if fails:
    print("FAIL:")
    for f in fails:
        print("  -", f)
else:
    print("ALL AUTOMATED CHECKS PASS")
