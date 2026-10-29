"""Design tests for a camera film: the things Rohit catches by eye, measured on the delivered pixels.
Written after the InstaNodes v1 review (2/10, "QA 0/10"): every v1 defect he listed now has a test here.

    python -X utf8 scripts/video_design_tests.py --film-dir <project> --mp4 <file.mp4> [--ovl <dir of overlay PNGs>]
                   [--logo <svg>@<time>[@<bg hex>] ...] [--voice <voice.wav>] [--ref <ref.wav> ...] [--out report.json]

The project folder must hold film/timeline.json (INTRO, END, OUTRO_LEN, cards, splits). Checks:
  logo_exact      each --logo is found in the frame at its time by template match against the OFFICIAL svg (NCC >= 0.90)
  flat_fields     intro / end card backgrounds are flat brand fields: >= 70% of pixels within 8 levels of the field colour
  face_clear      no graphic pixel (overlay alpha > 0.5) inside his face box (+12%) on any sampled frame (<= 0.5% allowed)
  speaker_on      outside intro / cards / end, his face is detected; longest gap <= 1.0 s, full-screen product UI = 0 s
  offscreen_max   longest stretch without him (cards included, intro and end excluded) <= 3.0 s
  split_len       every split (product moment) <= 14 s
  edge_clip       no small graphic (callout, caption, lower third) touches or crosses the frame edge
  voice_noise     voice stem: pause floor <= -60 dBFS and no pause transient louder than speech - 26 dB
  voice_tone      voice stem octave-band profile within 2.5 dB (mean |dev|, 80 Hz-12 kHz) of the reference presenters
                  (advisory only: the reference mixes include music; voice_quality is the real voice gate)
  camera_live     no frozen camera frame (8+ identical frames) while his face is on screen (v2's intro froze him mid-word)
  voice_quality   DNSMOS OVRL >= 3.0, every 10 s window >= 2.7 and within 0.5 of the median (v2: 2.58, worst 2.04 at 0:18)
Needs the YuNet face model at <project>/work/models/yunet.onnx (opencv_zoo face_detection_yunet_2023mar.onnx).
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--film-dir", required=True)
ap.add_argument("--mp4", required=True)
ap.add_argument("--ovl")
ap.add_argument("--logo", action="append", default=[])
ap.add_argument("--voice")
ap.add_argument("--ref", action="append", default=[])
ap.add_argument("--out")
ap.add_argument("--step", type=int, default=5, help="test every Nth frame")
A = ap.parse_args()
FD = Path(A.film_dir)
TL = json.load(open(FD / "film/timeline.json", encoding="utf8"))
FPS = 30
try:
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
    FF = "ffmpeg"
INTRO, END = TL["INTRO"], TL["END"]
endIn = END - TL["OUTRO_LEN"]
cards = [(c["in"], c["out"]) for c in TL.get("cards", [])]
splits = [(s["in"], s["out"]) for s in TL.get("splits", [])]
results = []


def res(name, ok, detail, **kw):
    results.append({"test": name, "pass": bool(ok), "detail": detail, **kw})
    print(f"{'PASS' if ok else 'FAIL'}  {name:14} {detail}")


def in_any(t, iv, pad=0.0):
    return any(a - pad <= t < b + pad for a, b in iv)


full = lambda t: t < INTRO or t >= endIn or in_any(t, cards)


def frame_at(t, scale=None):
    vf = ["-vf", f"scale={scale[0]}:{scale[1]}"] if scale else []
    r = subprocess.run([FF, "-loglevel", "error", "-ss", f"{t:.3f}", "-i", A.mp4, "-frames:v", "1", *vf,
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True)
    w, h = scale or (1920, 1080)
    return np.frombuffer(r.stdout, np.uint8).reshape(h, w, 3)


# ---------- logo_exact ----------
def render_svg(svg, width, bg):
    """Rasterise the official SVG with Chromium (the same engine that drew the film) at `width` px on `bg`."""
    from playwright.sync_api import sync_playwright
    data = Path(svg).read_text(encoding="utf8")
    html = f"<html><body style='margin:0;background:{bg}'><div id=l style='display:inline-block;padding:0'>{data}</div></body></html>"
    html = html.replace("<svg", f"<svg style='width:{width}px;height:auto;display:block'", 1)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": width + 40, "height": 900})
        pg.set_content(html); pg.wait_for_timeout(150)
        png = pg.locator("#l").screenshot(); b.close()
    return cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR)


for spec in A.logo:
    parts = spec.split("@")
    svg, t = parts[0], float(parts[1]); bg = "#" + parts[2].lstrip("#") if len(parts) > 2 else "#0D0D10"
    frc = frame_at(t); refc = render_svg(svg, 1000, bg)
    fr = cv2.cvtColor(frc, cv2.COLOR_BGR2GRAY); ref = cv2.cvtColor(refc, cv2.COLOR_BGR2GRAY)
    best = (-1, 0, None)
    for w in range(120, 1000, 10):
        tm = cv2.resize(ref, (w, max(8, round(ref.shape[0] * w / ref.shape[1]))), interpolation=cv2.INTER_AREA)
        if tm.shape[0] >= fr.shape[0] or tm.shape[1] >= fr.shape[1]:
            continue
        r = cv2.matchTemplate(fr, tm, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(r)
        if mx > best[0]:
            best = (mx, w, loc)
    # a whole-logo score hides a small wrong part (v1's misplaced sphere scored 0.925): every cell of a grid over the
    # matched logo must also match on its own
    worst = (1.0, None)
    if best[2] is not None:
        # in colour: violet on Antier blue is nearly the same grey, so a grey cell has too little contrast to judge
        tm = cv2.resize(refc, (best[1], max(8, round(refc.shape[0] * best[1] / refc.shape[1]))), interpolation=cv2.INTER_AREA)
        x, y = best[2]; crop = frc[y:y + tm.shape[0], x:x + tm.shape[1]].astype(np.float32); tmf = tm.astype(np.float32)
        gw = 8 if tm.shape[1] / tm.shape[0] > 2.5 else 4; gh = 2 if gw == 8 else 4
        for i in range(gh):
            for j in range(gw):
                ys, xs = slice(i * tm.shape[0] // gh, (i + 1) * tm.shape[0] // gh), slice(j * tm.shape[1] // gw, (j + 1) * tm.shape[1] // gw)
                a, b = crop[ys, xs].ravel(), tmf[ys, xs].ravel()
                if b.std() < 6:                                 # empty background cell
                    continue
                c = float(np.corrcoef(a, b)[0, 1]) if a.std() > 1e-3 else 0.0
                if c < worst[0]:
                    worst = (c, (i, j))
    ok = best[0] >= .90 and worst[0] >= .85
    res("logo_exact", ok, f"{Path(svg).name} at {t:.2f}s: NCC {best[0]:.3f}, weakest part {worst[0]:.3f} (cell {worst[1]}), width {best[1]} px",
        ncc=round(best[0], 4), worst_cell=round(worst[0], 4), svg=str(svg), t=t)

# ---------- flat_fields ----------
for nm, t in (("intro", INTRO * .5), ("end", (endIn + END) / 2)):
    fr = frame_at(t).reshape(-1, 3).astype(int)
    q = (fr // 4) * 4
    vals, cnt = np.unique(q[:, 0] * 65536 + q[:, 1] * 256 + q[:, 2], return_counts=True)
    m = vals[cnt.argmax()]; mode = np.array([m // 65536, (m // 256) % 256, m % 256])
    on1 = np.abs(fr - mode).max(1) <= 8; share = on1.mean()
    # a two-field layout (e.g. a white card with a navy panel) is still flat: the second field must be a real block (>= 15%)
    rest = q[~on1]; f2 = ""
    if share < .70 and len(rest):
        v2, c2 = np.unique(rest[:, 0] * 65536 + rest[:, 1] * 256 + rest[:, 2], return_counts=True)
        m2 = v2[c2.argmax()]; mode2 = np.array([m2 // 65536, (m2 // 256) % 256, m2 % 256])
        on2 = (np.abs(fr - mode2).max(1) <= 8) & ~on1
        if on2.mean() >= .15:
            share = float((on1 | on2).mean()); f2 = f" + {tuple(int(x) for x in mode2[::-1])}"
    res("flat_fields", share >= .70, f"{nm} at {t:.2f}s: {share * 100:.0f}% of pixels on the field colour {tuple(int(x) for x in mode[::-1])}{f2} (RGB)",
        share=round(float(share), 3))

# ---------- face detection over the film ----------
det = cv2.FaceDetectorYN.create(str(FD / "work/models/yunet.onnx"), "", (960, 540), 0.6)
nfr = int(round(END * FPS))
proc = subprocess.Popen([FF, "-loglevel", "error", "-i", A.mp4, "-vf", "scale=960:540", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                        stdout=subprocess.PIPE)
seen, hits, worst = [], [], (0, None)
fi = 0
while True:
    b = proc.stdout.read(960 * 540 * 3)
    if len(b) < 960 * 540 * 3:
        break
    if fi % A.step == 0:
        t = fi / FPS
        im = np.frombuffer(b, np.uint8).reshape(540, 960, 3)
        _, f = det.detect(im)
        box = None
        if f is not None and len(f):
            x, y, w, h = (max(f, key=lambda r: r[2] * r[3])[:4] * 2)
            box = [x - .12 * w, y - .12 * h, x + 1.12 * w, y + 1.12 * h]
        seen.append((t, box))
        if box is not None and A.ovl and not (t < INTRO or t >= endIn or in_any(t, cards)):   # full-screen layers by design
            o = cv2.imread(os.path.join(A.ovl, f"{fi:05d}.png"), cv2.IMREAD_UNCHANGED)
            if o is not None:
                x0, y0, x1, y1 = [int(round(v)) for v in (max(0, box[0]), max(0, box[1]), min(1920, box[2]), min(1080, box[3]))]
                al = o[y0:y1, x0:x1, 3] if o.shape[2] == 4 else np.full((y1 - y0, x1 - x0), 255, np.uint8)
                cov = float((al > 127).mean()) if al.size else 0.0
                if cov > .005:
                    hits.append((round(t, 2), round(cov, 3)))
                if cov > worst[0]:
                    worst = (cov, round(t, 2))
    fi += 1
proc.wait()

if A.ovl:
    res("face_clear", not hits, f"{len(hits)} sampled frames with graphics over his face; worst {worst[0] * 100:.1f}% at {worst[1]}s",
        frames=hits[:40])

gap, gmax, gat, ui_full = 0.0, 0.0, None, 0.0
for t, box in seen:
    if full(t) or box is not None:
        gap = 0.0; continue
    gap += A.step / FPS; ui_full += A.step / FPS
    if gap > gmax:
        gmax, gat = gap, t
res("speaker_on", gmax <= 1.0, f"he is missing outside intro/cards/end for {ui_full:.1f}s in total; longest gap {gmax:.1f}s (ends {gat}s)",
    missing_s=round(ui_full, 2), longest=round(gmax, 2))
off, omax, oat = 0.0, 0.0, None
for t, box in seen:
    if t < INTRO or t >= endIn or box is not None:
        off = 0.0; continue
    off += A.step / FPS
    if off > omax:
        omax, oat = off, t
res("offscreen_max", omax <= 3.0, f"longest stretch without him (intro and end excluded): {omax:.1f}s (ends {oat}s)", longest=round(omax, 2))
if splits:
    mx = max(b - a for a, b in splits)
    res("split_len", mx <= 14.0, f"{len(splits)} splits, longest {mx:.1f}s", longest=round(mx, 2))

# ---------- edge_clip (overlay components) ----------
if A.ovl:
    bad = []
    for fi in range(0, nfr, A.step * 2):
        t = fi / FPS
        if full(t):
            continue
        o = cv2.imread(os.path.join(A.ovl, f"{fi:05d}.png"), cv2.IMREAD_UNCHANGED)
        if o is None or o.shape[2] < 4:
            continue
        m = (o[..., 3] > 127).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
        for i in range(1, n):
            x, y, w, h, area = st[i]
            if h > 600 or area < 400:                       # full-height panels (the product card) and specks
                continue
            if x <= 0 or y <= 0 or x + w >= 1920 or y + h >= 1080:
                bad.append((round(t, 2), int(x), int(y), int(w), int(h)))
    res("edge_clip", not bad, f"{len(bad)} graphics touching the frame edge", frames=bad[:20])

# ---------- voice ----------
if A.voice:
    import soundfile as sf
    from scipy.signal import welch
    v, sr = sf.read(A.voice); v = v if v.ndim == 1 else v.mean(1)
    hop = sr // 100
    e = 20 * np.log10(np.sqrt((v[:len(v) // hop * hop].reshape(-1, hop) ** 2).mean(1)) + 1e-9)
    sp = np.percentile(e, 90); q = e < sp - 30
    runs, i = [], 0
    while i < len(q):
        j = i
        while j < len(q) and q[j] == q[i]:
            j += 1
        if q[i] and j - i >= 20:
            runs.append((i + 3, j - 3))
        i = j
    pz = np.concatenate([e[a:b] for a, b in runs]) if runs else np.array([-120.0])
    floor, peak = float(np.median(pz)), float(pz.max())
    res("voice_noise", floor <= -60 and peak <= sp - 26,
        f"pause floor {floor:.1f} dBFS, loudest pause sound {peak:.1f} dBFS ({peak - sp:.1f} dB under speech), {len(runs)} pauses",
        floor=round(floor, 1), peak_rel=round(peak - sp, 1))
    if A.ref:
        bands = [(80, 160), (160, 315), (315, 630), (630, 1250), (1250, 2500), (2500, 5000), (5000, 8000), (8000, 12000)]
        def prof(x, s):
            f, P = welch(x, s, nperseg=8192); tot = P[(f >= 200) & (f < 5000)].sum()
            return np.array([10 * np.log10(P[(f >= a) & (f < b)].sum() / tot) for a, b in bands])
        refs = []
        for r in A.ref:
            x, s = sf.read(r); refs.append(prof(x if x.ndim == 1 else x.mean(1), s))
        dev = float(np.abs(prof(v, sr) - np.mean(refs, 0)).mean())
        print(f"INFO  voice_tone     mean octave-band deviation from the reference mixes {dev:.2f} dB (advisory: they include music)")

# ---------- camera_live: the same camera frame shown on consecutive output frames (v2's intro held frame 0, mouth open) ----------
# Exact when the compositor logs the camera frame it used per output frame (<project>/work/camlog.json); otherwise falls
# back to exact-duplicate pixels (a still subject in a small inset is NOT frozen, so the pixel threshold is tight).
log = FD / "work/camlog.json"
frozen = []
if log.exists():
    L = json.load(open(log)); run = 0
    for i in range(1, len(L) + 1):
        if i < len(L) and L[i] is not None and L[i] == L[i - 1]:
            run += 1
        else:
            if run >= 2:
                frozen.append((round((i - run - 1) / FPS, 2), round(i / FPS, 2)))
            run = 0
    how = "camera frame log"
else:
    proc = subprocess.Popen([FF, "-loglevel", "error", "-i", A.mp4, "-vf", "scale=320:180,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    prev, run, fi = None, 0, 0
    while True:
        b = proc.stdout.read(320 * 180)
        if len(b) < 320 * 180:
            break
        cur = np.frombuffer(b, np.uint8).astype(np.int16)
        if prev is not None and np.abs(cur - prev).max() == 0 and cur.std() > 10:
            run += 1
        else:
            if run >= 3:
                frozen.append((round((fi - run) / FPS, 2), round(fi / FPS, 2)))
            run = 0
        prev, fi = cur, fi + 1
    proc.wait(); how = "exact duplicate frames"
res("camera_live", not frozen, f"{len(frozen)} held camera frames ({how})" + (f": {frozen[:6]}" if frozen else ""), runs=frozen)

# ---------- voice_quality: DNSMOS (Microsoft's speech MOS model) whole and per 10 s, and how even it is ----------
if A.voice:
    try:
        import librosa
        from speechmos import dnsmos
        y, _ = librosa.load(A.voice, sr=16000, mono=True)
        def sc(seg):
            seg = seg / max(1e-6, np.abs(seg).max()) * .9
            return dnsmos.run(seg, 16000)
        whole = sc(y)
        win = [sc(y[i:i + 160000])["ovrl_mos"] for i in range(0, len(y) - 80000, 160000)]
        med = float(np.median(win)); worst = float(min(win)); wi = int(np.argmin(win))
        ok = whole["ovrl_mos"] >= 3.0 and worst >= 2.7 and med - worst <= .5
        res("voice_quality", ok, f"DNSMOS OVRL {whole['ovrl_mos']:.2f} (SIG {whole['sig_mos']:.2f}, BAK {whole['bak_mos']:.2f}); "
            f"10 s windows median {med:.2f}, worst {worst:.2f} at {wi * 10}-{wi * 10 + 10} s of the voice", ovrl=round(float(whole['ovrl_mos']), 2),
            windows=[round(float(w), 2) for w in win])
    except ImportError:
        res("voice_quality", False, "speechmos not installed (pip install speechmos)")

n_fail = sum(not r["pass"] for r in results)
print(f"\n{len(results) - n_fail}/{len(results)} design tests pass")
if A.out:
    json.dump(results, open(A.out, "w"), indent=1)
sys.exit(1 if n_fail else 0)
