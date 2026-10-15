"""Put our UI on the green screens of the device shots (the SAP tablet/phone move).

For each cut with device=True in film/data.js:
  1. render the screen content (film/screens.html) frame by frame,
  2. key the green screen in each footage frame and fit the screen quad (smoothed over time),
  3. warp the UI into the quad; fingers stay on top because only green pixels are replaced,
  4. write the composite over film/footage/<clip>_<src>/ (raw frames kept in film/footage_raw/).

    python -I -X utf8 device.py [tap_seconds]
"""
import asyncio
import json
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
from playwright.async_api import async_playwright

HERE = Path(__file__).parent
FILM = json.loads((HERE / "film" / "data.js").read_text(encoding="utf8")[len("window.FILM = "):-2])
TAP = float(sys.argv[1]) if len(sys.argv) > 1 else 0.75
SCREEN = {"phone": (900, 1950), "laptop": (1600, 1000)}


async def screens(mode, n):
    url = (HERE / "film" / "screens.html").resolve().as_uri() + f"?s={mode}&tap={TAP}"
    w, h = SCREEN[mode]
    out = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": w, "height": h})
        await pg.goto(url)
        await pg.evaluate("document.fonts.ready")
        for i in range(n):
            await pg.evaluate(f"window.render({i / 30})")
            png = await pg.screenshot(type="png")
            out.append(cv2.imdecode(np.frombuffer(png, np.uint8), cv2.IMREAD_COLOR))
        await b.close()
    return out


def green_mask(img):
    b, g, r = [img[:, :, k].astype(np.int16) for k in range(3)]
    dom = g - np.maximum(r, b)
    soft = np.clip((dom - 18) / 40.0, 0, 1)        # 0 = not green, 1 = surely green
    return soft.astype(np.float32)


def quad(mask):
    m = (mask > .5).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cs:
        return None
    c = max(cs, key=cv2.contourArea)
    hull = cv2.convexHull(c)
    peri = cv2.arcLength(hull, True)
    for eps in np.linspace(.01, .08, 30):
        ap = cv2.approxPolyDP(hull, eps * peri, True)
        if len(ap) == 4:
            return ap.reshape(4, 2).astype(np.float32)
    return cv2.boxPoints(cv2.minAreaRect(hull)).astype(np.float32)


def order(pts, prev):
    """Corners as TL, TR, BR, BL of the *screen*, kept consistent with the previous frame."""
    if prev is not None:
        best = None
        for k in range(4):
            cand = np.roll(pts, k, axis=0)
            for cc in (cand, cand[::-1]):
                d = np.linalg.norm(cc - prev, axis=1).sum()
                if best is None or d < best[0]:
                    best = (d, cc)
        return best[1]
    c = pts.mean(0)
    ang = np.arctan2(pts[:, 1] - c[1], pts[:, 0] - c[0])
    pts = pts[np.argsort(ang)]                  # clockwise from the left in image coords
    tl = np.argmin(pts.sum(1))
    return np.roll(pts, -tl, axis=0)


def composite(cut, mode):
    name = f"{cut['clip']}_{cut['src']:.1f}"
    raw_dir = HERE / "film" / "footage_raw" / name
    out_dir = HERE / "film" / "footage" / name
    if not raw_dir.exists():
        shutil.copytree(out_dir, raw_dir)
    frames = sorted(raw_dir.glob("*.jpg"))  # always composite from the untouched originals
    ui = asyncio.run(screens(mode, len(frames)))
    sw, sh = SCREEN[mode]
    src = np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]])
    prev, track = None, []
    for f in frames:
        img = cv2.imread(str(f))
        q = quad(green_mask(img))
        if q is None:
            q = prev
        q = order(q, prev)
        # portrait phone: make sure the long edge is vertical in screen space (TL->BL longer than TL->TR)
        if mode == "phone" and prev is None and np.linalg.norm(q[0] - q[1]) > np.linalg.norm(q[0] - q[3]):
            q = np.roll(q, 1, axis=0)
        if mode == "laptop" and prev is None and np.linalg.norm(q[0] - q[1]) < np.linalg.norm(q[0] - q[3]):
            q = np.roll(q, 1, axis=0)
        track.append(q)
        prev = q
    tr = np.array(track)
    # temporal smoothing (centred moving average) removes keying jitter
    k = 5
    pad = np.pad(tr, ((k, k), (0, 0), (0, 0)), mode="edge")
    sm = np.array([pad[i:i + 2 * k + 1].mean(0) for i in range(len(tr))])
    for i, f in enumerate(frames):
        img = cv2.imread(str(f)).astype(np.float32)
        H = cv2.getPerspectiveTransform(src, sm[i].astype(np.float32))
        warped = cv2.warpPerspective(ui[i % len(ui)], H, (img.shape[1], img.shape[0]), flags=cv2.INTER_CUBIC).astype(np.float32)
        poly = np.zeros(img.shape[:2], np.float32)
        cv2.fillConvexPoly(poly, sm[i].astype(np.int32), 1.0, lineType=cv2.LINE_AA)
        if mode == "phone":
            a = green_mask(img.astype(np.uint8))
            a = cv2.dilate(a, np.ones((5, 5), np.uint8))       # eat the green fringe
            a = cv2.GaussianBlur(a, (0, 0), 1.2) * poly
        else:
            a = cv2.GaussianBlur(cv2.dilate(poly, np.ones((7, 7), np.uint8)), (0, 0), 1.2)
        # despill: screen light leaves a green cast on fingers and bezels, strongest near the screen
        b, g, r = img[:, :, 0], img[:, :, 1], img[:, :, 2]
        band = cv2.GaussianBlur(cv2.dilate(poly, np.ones((81, 81), np.uint8)), (0, 0), 12)
        limit = np.minimum(np.maximum(r, b) + 2, (r + b) / 2 + 12)
        img[:, :, 1] = g - np.clip(g - limit, 0, None) * np.maximum(band, .35)
        warped *= 1.04                                          # screens glow a little
        out = img * (1 - a[:, :, None]) + warped * a[:, :, None]
        cv2.imwrite(str(out_dir / f.name), np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
    print(f"{name}: {len(frames)} frames composited ({mode})")


for c in FILM["cuts"]:
    if c.get("device"):
        composite(c, c["overlay"])
