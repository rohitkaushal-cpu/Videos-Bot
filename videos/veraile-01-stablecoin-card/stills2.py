"""Quick verification compositor: render overlay at chosen film times over the real graded camera.
Full frame normally; left rounded inset on ink during UI-split beats (approx of comp.py's 60/40).
    python -I -X utf8 stills2.py 6.0 14.0 ...   -> renders/stills2/c*.jpg + sheet.jpg
"""
import io
import json
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
TL = json.load(open(HERE / "film/timeline.json", encoding="utf8"))
INTRO, CUT_END = TL["INTRO"], TL["CUT_END"]
W, H = 1920, 1080
INSET = (48, 48, 1066, 984)      # x,y,w,h  (matches comp.py 60/40)
INK = (16, 13, 13)
GRADE = "curves=all='0/0 0.25/0.22 0.5/0.5 0.75/0.79 1/1',eq=saturation=0.97,vignette=angle=0.3:mode=forward"


def cam(t):
    ct = t - INTRO
    if ct < 0 or ct > CUT_END - INTRO - .02:
        return Image.new("RGB", (W, H), (0, 0, 0))
    r = subprocess.run([FF, "-loglevel", "error", "-ss", f"{ct:.3f}", "-i", str(HERE / "renders/camera.mp4"),
                        "-frames:v", "1", "-vf", GRADE, "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")


def in_split(t):
    for u in TL["ui"]:
        if u["in"] <= t < u["out"]:
            return True
    return False


def base(t):
    c = cam(t)
    if not in_split(t):
        return c
    bg = Image.new("RGB", (W, H), INK)
    x, y, w, h = INSET
    # cover-crop camera to inset aspect, centred a bit left-of-face
    ar = w / h
    cw, ch = (int(c.height * ar), c.height) if c.width / c.height > ar else (c.width, int(c.width / ar))
    cx = (c.width - cw) // 2
    crop = c.crop((cx, (c.height - ch) // 2, cx + cw, (c.height - ch) // 2 + ch)).resize((w, h), Image.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w, h), radius=24, fill=255)
    bg.paste(crop, (x, y), mask)
    return bg


def main(times):
    out = HERE / "renders" / "stills2"; out.mkdir(parents=True, exist_ok=True)
    for f in out.glob("*"):
        f.unlink()
    url = (HERE / "film" / "index.html").resolve().as_uri()
    ims = []
    with sync_playwright() as p:
        br = p.chromium.launch(args=["--force-color-profile=srgb"])
        pg = br.new_page(viewport={"width": W, "height": H})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_function("window.READY === true")
        for t in times:
            pg.evaluate(f"window.render({t})")
            png = pg.screenshot(type="png", omit_background=True)
            ovl = Image.open(io.BytesIO(png)).convert("RGBA")
            bg = base(t).convert("RGBA"); bg.alpha_composite(ovl)
            im = bg.convert("RGB"); im.save(out / f"c{int(round(t*100)):05d}.jpg", quality=92)
            ims.append(im.resize((640, 360)))
        if errs:
            print("PAGE ERRORS:", errs[:6])
        br.close()
    cols = 3; rows = -(-len(ims) // cols)
    S = Image.new("RGB", (640 * cols, 360 * rows), "white")
    for i, im in enumerate(ims):
        S.paste(im, ((i % cols) * 640, (i // cols) * 360))
    S.save(out / "sheet.jpg", quality=88)
    print("sheet", out / "sheet.jpg")


if __name__ == "__main__":
    main([float(x) for x in sys.argv[1:]])
