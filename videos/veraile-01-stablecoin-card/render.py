"""Render film/index.html frame by frame (transparent PNG) with headless Chromium.
    python -I -X utf8 render.py stills 1.0 4.2 ...   -> renders/stills/ + contact sheet composited over the camera
    python -I -X utf8 render.py all [workers]         -> work/ovl/#####.png
Contiguous blocks per worker (never interleaved): each browser rasterises text slightly differently.
"""
import asyncio
import json
import math
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
from PIL import Image
from playwright.async_api import async_playwright

HERE = Path(__file__).parent
URL = (HERE / "film" / "index.html").resolve().as_uri()
FPS = 30
FF = imageio_ffmpeg.get_ffmpeg_exe()
TL = json.load(open(HERE / "film/timeline.json", encoding="utf8"))


async def worker(browser, frames, outdir, done):
    page = await browser.new_page(viewport={"width": 1920, "height": 1080})
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    await page.goto(URL)
    await page.wait_for_function("window.READY === true")
    for f in frames:
        path = outdir / (f"{f:05d}.png" if isinstance(f, int) else f"t{int(round(f * 100)):05d}.png")
        t = f / FPS if isinstance(f, int) else f
        await page.evaluate(f"window.render({t})")
        await page.screenshot(path=str(path), type="png", omit_background=True)
        done[0] += 1
        if done[0] % 300 == 0:
            print(f"  {done[0]} frames", flush=True)
    if errs:
        print("PAGE ERRORS:", errs[:5])
    await page.close()


def cam_frame(t):
    """Camera frame under the overlay at film time t (black during the intro / end card)."""
    ct = t - TL["INTRO"]
    if ct < 0 or ct > TL["CUT_END"] - .02:
        return Image.new("RGB", (1920, 1080), "black")
    r = subprocess.run([FF, "-loglevel", "error", "-ss", f"{ct:.3f}", "-i", str(HERE / "renders/camera.mp4"), "-frames:v", "1",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    import io
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")


def sheet(out, times):
    ims = []
    for t in times:
        o = Image.open(out / f"t{int(round(t * 100)):05d}.png").convert("RGBA")
        c = cam_frame(t).convert("RGBA"); c.alpha_composite(o)
        c = c.convert("RGB"); c.save(out / f"c{int(round(t * 100)):05d}.jpg", quality=90)
        ims.append(c.resize((640, 360)))
    cols = 3; rows = -(-len(ims) // cols)
    S = Image.new("RGB", (640 * cols, 360 * rows), "white")
    for i, im in enumerate(ims):
        S.paste(im, ((i % cols) * 640, (i // cols) * 360))
    S.save(out / "_sheet.jpg", quality=88)


async def main():
    mode = sys.argv[1]
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--disable-gpu-vsync", "--force-color-profile=srgb"])
        if mode == "stills":
            times = [float(x) for x in sys.argv[2:]]
            out = HERE / "renders" / "stills"; out.mkdir(parents=True, exist_ok=True)
            for f in out.glob("*"):
                f.unlink()
            await worker(browser, times, out, [0])
            await browser.close()
            subprocess.run([sys.executable, "-I", "-X", "utf8", str(HERE / "comp.py"), "stills", *sys.argv[2:]], check=True)   # v2: composite like the delivery
            return
        workers = int(sys.argv[2]) if len(sys.argv) > 2 else 6
        frames = list(range(int(math.ceil(TL["END"] * FPS))))
        out = HERE / "work" / "ovl"; out.mkdir(parents=True, exist_ok=True)
        for f in out.glob("*.png"):
            f.unlink()
        size = -(-len(frames) // workers)
        done = [0]
        await asyncio.gather(*[worker(browser, frames[i * size:(i + 1) * size], out, done) for i in range(workers)])
        print("rendered", len(frames), "frames")
        # Chrome saves fully opaque frames as RGB; a pixel-format switch mid-sequence makes ffmpeg re-initialise the
        # overlay and drop/duplicate frames at every full-screen transition. Keep the whole sequence RGBA.
        import subprocess as _sp, sys as _sys
        _sp.run([_sys.executable, "-I", str(HERE / "work" / "fix_rgba.py")], cwd=HERE, check=True)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
