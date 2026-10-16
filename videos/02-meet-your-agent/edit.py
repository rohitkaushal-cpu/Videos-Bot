"""Film 02 edit: cut list -> renders/cuts/<n>/ frames -> renders/frames/ -> mix -> mp4.

Shot kinds
  foot    : stock footage (frames extracted at 30 fps, gentle push-in)
  screen  : an agent screen (mascot/screen.html view) tracked onto a green phone/monitor in footage
  full    : a full-frame agent shot (screen.html full_* view)
  end     : end card (screen.html end view)
  open    : the brand open, reused from film 01's first two seconds
    python -I -X utf8 edit.py frames     # build every cut's frames (resumable, cuts render in parallel)
    python -I -X utf8 edit.py assemble   # concatenate, mix audio, encode renders/meet-your-agent.mp4
"""
import json
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
V01 = HERE.parent / "01-the-email"
FFMPEG = None
FPS = 30
TL = json.loads((HERE / "timeline.json").read_text(encoding="utf8"))
L = {l["id"]: l for l in TL["lines"]}
END = TL["end"]
CLIPS = {**{p.stem: p for p in (V01 / "stock" / "clips").glob("*.mp4")}, **{p.stem: p for p in (HERE / "stock" / "clips").glob("*.mp4")}}

# ---- cut list (start, end, kind, args) ----
C = []
def add(a, b, kind, **kw): C.append({"s": round(a, 3), "e": round(b, 3), "kind": kind, **kw})

add(0.0, 2.0, "open")
add(2.0, L["d02"]["s"] - .2, "full", view="full_meera")
add(L["d02"]["s"] - .2, 8.6, "foot", clip="s03_head_docs", src=0.6, push=1.06)
add(8.6, 12.8, "screen", view="monitor_meera", clip="monitor_green_typing", src=3.0, mode="laptop", push=1.22)
add(12.8, 15.6, "foot", clip="s03_head_writing", src=2.0, push=1.06)
add(15.6, L["d03"]["e"] + .5, "screen", view="monitor_meera", clip="monitor_green_typing", src=8.0, mode="laptop", push=1.25)
add(L["d03"]["e"] + .5, 28.4, "foot", clip="arjun_smile_text", src=0.4, push=1.05)
add(28.4, 32.9, "screen", view="phone_arjun", clip="s10_phone_shelf", src=1.0, mode="phone", push=1.14)
add(32.9, L["d05"]["s"] - .15, "foot", clip="arjun_videocall", src=2.2, push=1.05)
add(L["d05"]["s"] - .15, L["d05"]["e"] + .55, "full", view="full_arjun")
m0 = L["d05"]["e"] + .55; m1 = L["d06"]["s"] - .2; step = (m1 - m0) / 4
for k, (clip, src) in enumerate([("s01_office_wide", 2.0), ("s01_spreadsheet", 4.0), ("s02_typing_calc", 6.0), ("s02_excel", 10.0)]):
    add(m0 + k * step, m0 + (k + 1) * step, "foot", clip=clip, src=src, push=1.08)
add(m1, L["d07"]["s"] - .2, "screen", view="monitor_meera", clip="monitor_green_typing", src=14.0, mode="laptop", push=1.25)
add(L["d07"]["s"] - .2, L["d08"]["s"] - .25, "foot", clip="s11_head_phone", src=6.0, push=1.06)
add(L["d08"]["s"] - .25, L["d08"]["s"] + 4.6, "screen", view="phone_arjun", clip="s10_phone_shelf", src=4.0, mode="phone", push=1.14)
add(L["d08"]["s"] + 4.6, L["d09"]["s"] - .2, "full", view="full_arjun")
add(L["d09"]["s"] - .2, L["d10"]["s"] - .3, "foot", clip="arjun_smile_text", src=3.2, push=1.05)
add(L["d10"]["s"] - .3, L["d10"]["s"] + 1.8, "foot", clip="s10_priya_smile", src=2.0, push=1.05)
add(L["d10"]["s"] + 1.8, L["d13"]["s"] - .3, "screen", view="phone_priya", clip="s10_phone_desk", src=1.2, mode="phone", push=1.14)
add(L["d13"]["s"] - .3, L["d14"]["s"] - .2, "foot", clip="s16_face_a", src=1.0, push=1.05)
add(L["d14"]["s"] - .2, L["d14"]["e"] + .4, "full", view="full_meera")
add(L["d14"]["e"] + .4, END, "end", view="end")


def ff():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def footage(clip, src, n, out):
    out.mkdir(parents=True, exist_ok=True)
    subprocess.run([ff(), "-loglevel", "error", "-y", "-ss", str(src), "-i", str(CLIPS[clip]), "-t", f"{n / FPS + .2:.2f}", "-r", str(FPS),
                    "-vf", "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080", "-q:v", "2", str(out / "%04d.jpg")], check=True)
    fs = sorted(out.glob("*.jpg"))
    for f in fs[n:]:
        f.unlink()
    while len(fs) < n:          # pad by holding the last frame if the clip runs short
        shutil.copy(fs[-1], out / f"{len(fs) + 1:04d}.jpg"); fs = sorted(out.glob("*.jpg"))


def shots(view, t0, n, out):
    subprocess.run([sys.executable, "-I", "-X", "utf8", str(HERE / "mascot" / "shots.py"), view, str(t0), str(t0 + n / FPS), str(out), str(FPS)], check=True)


# ---- green-screen tracking (same method as film 01's device.py) ----
def green_mask(img):
    b, g, r = [img[:, :, k].astype(np.int16) for k in range(3)]
    return np.clip((g - np.maximum(r, b) - 18) / 40.0, 0, 1).astype(np.float32)


def quad(mask):
    m = cv2.morphologyEx((mask > .5).astype(np.uint8) * 255, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cs:
        return None
    hull = cv2.convexHull(max(cs, key=cv2.contourArea)); peri = cv2.arcLength(hull, True)
    for eps in np.linspace(.01, .08, 30):
        ap = cv2.approxPolyDP(hull, eps * peri, True)
        if len(ap) == 4:
            return ap.reshape(4, 2).astype(np.float32)
    return cv2.boxPoints(cv2.minAreaRect(hull)).astype(np.float32)


def order(pts, prev, portrait):
    if prev is not None:
        best = None
        for k in range(4):
            for cc in (np.roll(pts, k, axis=0), np.roll(pts, k, axis=0)[::-1]):
                d = np.linalg.norm(cc - prev, axis=1).sum()
                if best is None or d < best[0]:
                    best = (d, cc)
        return best[1]
    c = pts.mean(0); pts = pts[np.argsort(np.arctan2(pts[:, 1] - c[1], pts[:, 0] - c[0]))]
    q = np.roll(pts, -np.argmin(pts.sum(1)), axis=0)
    wide = np.linalg.norm(q[0] - q[1]) > np.linalg.norm(q[0] - q[3])
    if portrait == wide:
        q = np.roll(q, 1, axis=0)
    return q


def composite(raw_dir, ui_dir, out, mode):
    frames = sorted(raw_dir.glob("*.jpg")); ui = sorted(ui_dir.glob("*.png"))
    portrait = mode == "phone"
    prev, track = None, []
    for f in frames:
        q = quad(green_mask(cv2.imread(str(f))))
        q = prev if q is None else order(q, prev, portrait)
        track.append(q); prev = q
    tr = np.array(track); k = 5
    pad = np.pad(tr, ((k, k), (0, 0), (0, 0)), mode="edge")
    sm = np.array([pad[i:i + 2 * k + 1].mean(0) for i in range(len(tr))])
    out.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(frames):
        img = cv2.imread(str(f)).astype(np.float32)
        u = cv2.imread(str(ui[min(i, len(ui) - 1)]))
        h, w = u.shape[:2]
        H = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), sm[i].astype(np.float32))
        warped = cv2.warpPerspective(u, H, (img.shape[1], img.shape[0]), flags=cv2.INTER_CUBIC).astype(np.float32)
        poly = np.zeros(img.shape[:2], np.float32); cv2.fillConvexPoly(poly, sm[i].astype(np.int32), 1.0, lineType=cv2.LINE_AA)
        if portrait:
            a = cv2.GaussianBlur(cv2.dilate(green_mask(img.astype(np.uint8)), np.ones((5, 5), np.uint8)), (0, 0), 1.2) * poly
        else:
            a = cv2.GaussianBlur(cv2.dilate(poly, np.ones((7, 7), np.uint8)), (0, 0), 1.2)
        b, g, r = img[:, :, 0], img[:, :, 1], img[:, :, 2]
        band = cv2.GaussianBlur(cv2.dilate(poly, np.ones((81, 81), np.uint8)), (0, 0), 12)
        img[:, :, 1] = g - np.clip(g - np.minimum(np.maximum(r, b) + 2, (r + b) / 2 + 12), 0, None) * np.maximum(band, .35)
        o = img * (1 - a[:, :, None]) + warped * a[:, :, None]
        cv2.imwrite(str(out / f.name), np.clip(o, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])


def push(out, n, amount):
    """Slow push-in on a finished cut (1.0 -> amount over its length)."""
    for i, f in enumerate(sorted(out.glob("*.jpg"))[:n]):
        img = cv2.imread(str(f)); s = 1 + (amount - 1) * i / max(1, n - 1)
        h, w = img.shape[:2]; nh, nw = int(h / s), int(w / s); y, x = (h - nh) // 2, (w - nw) // 2
        cv2.imwrite(str(f), cv2.resize(img[y:y + nh, x:x + nw], (w, h), interpolation=cv2.INTER_CUBIC), [cv2.IMWRITE_JPEG_QUALITY, 94])


def build(i):
    c = C[i]
    n = int(round(c["e"] * FPS)) - int(round(c["s"] * FPS))
    out = HERE / "renders" / "cuts" / f"{i:02d}"
    done = out / ".done"
    if done.exists():
        return i
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    if c["kind"] == "open":
        for k in range(n):
            shutil.copy(V01 / "renders" / "frames" / f"{k:05d}.jpg", out / f"{k + 1:04d}.jpg")
    elif c["kind"] == "foot":
        footage(c["clip"], c["src"], n, out); push(out, n, c.get("push", 1.05))
    elif c["kind"] in ("full", "end"):
        tmp = out / "png"; shots(c["view"], c["s"], n, tmp)
        for k, p in enumerate(sorted(tmp.glob("*.png"))):
            cv2.imwrite(str(out / f"{k + 1:04d}.jpg"), cv2.imread(str(p)), [cv2.IMWRITE_JPEG_QUALITY, 94])
        shutil.rmtree(tmp)
    elif c["kind"] == "screen":
        raw = out / "raw"; ui = out / "ui"
        footage(c["clip"], c["src"], n, raw); shots(c["view"], c["s"], n, ui)
        composite(raw, ui, out, c["mode"]); shutil.rmtree(raw); shutil.rmtree(ui)
        push(out, n, c.get("push", 1.04))
    done.write_text("ok")
    return i


def frames():
    for i, c in enumerate(C):
        print(f"{i:02d} {c['s']:6.2f}-{c['e']:6.2f} {c['kind']:6} {c.get('view', '')} {c.get('clip', '')}")
    with ProcessPoolExecutor(max_workers=4) as ex:
        for i in ex.map(build, range(len(C))):
            print("built cut", i, flush=True)


def assemble():
    out = HERE / "renders" / "frames"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    k = 0
    for i, c in enumerate(C):
        n = int(round(c["e"] * FPS)) - int(round(c["s"] * FPS))
        fs = sorted((HERE / "renders" / "cuts" / f"{i:02d}").glob("*.jpg"))
        for j in range(n):
            shutil.copy(fs[min(j, len(fs) - 1)], out / f"{k:05d}.jpg"); k += 1
    print("frames", k, "=", round(k / FPS, 2), "s")


if __name__ == "__main__":
    {"frames": frames, "assemble": assemble}[sys.argv[1]]()
