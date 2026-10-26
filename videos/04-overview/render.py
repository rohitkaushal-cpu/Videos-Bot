"""Render film/index.html frame by frame with headless Chromium.

    python -I -X utf8 render.py stills 1.0 4.2 20 ...   -> renders/stills/t####.jpg + contact sheet
    python -I -X utf8 render.py all [workers]            -> renders/frames/#####.jpg (resumable)
    python -I -X utf8 render.py range 30 45 [workers]    -> just those seconds (for fixes)
"""
import asyncio
import math
import sys
from pathlib import Path

from playwright.async_api import async_playwright

HERE = Path(__file__).parent
URL = (HERE / "film" / "index.html").resolve().as_uri()
FPS = 30
SS = 1          # 1x: GPU-layer scenes (will-change) give the smoothest sub-pixel motion; 2x measured worse


async def worker(browser, frames, outdir, quality, done):
    page = await browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=SS)
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    await page.goto(URL)
    await page.evaluate("document.fonts.ready")
    for f in frames:
        path = outdir / (f"{f:05d}.jpg" if isinstance(f, int) else f"t{int(round(f * 100)):05d}.jpg")
        if path.exists() and isinstance(f, int):
            done[0] += 1
            continue
        t = f / FPS if isinstance(f, int) else f
        await page.evaluate(f"window.render({t})")
        await page.screenshot(path=str(path), type="jpeg", quality=quality)
        done[0] += 1
        if done[0] % 150 == 0:
            print(f"  {done[0]} frames", flush=True)
    if errs:
        print("PAGE ERRORS:", errs[:5])
    await page.close()


async def main():
    mode = sys.argv[1]
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--disable-gpu-vsync", "--force-color-profile=srgb"])
        page = await browser.new_page(viewport={"width": 1920, "height": 1080})
        await page.goto(URL)
        end = await page.evaluate("window.END")
        await page.close()
        if mode == "stills":
            times = [float(x) for x in sys.argv[2:]]
            out = HERE / "renders" / "stills"
            out.mkdir(parents=True, exist_ok=True)
            for f in out.glob("*.jpg"):
                f.unlink()
            await worker(browser, times, out, 88, [0])
            sheet(out, times)
            return
        workers = int(sys.argv[-1]) if sys.argv[-1].isdigit() and mode == "all" or (mode == "range" and len(sys.argv) > 4) else 4
        if mode == "range":
            a, b = float(sys.argv[2]), float(sys.argv[3])
            frames = list(range(int(a * FPS), int(b * FPS)))
            out = HERE / "renders" / "frames"
            for f in frames:
                (out / f"{f:05d}.jpg").unlink(missing_ok=True)
        else:
            frames = list(range(int(math.ceil(end * FPS))))
            out = HERE / "renders" / "frames"
            for f in out.glob("*.jpg"):          # workers skip existing frames: a full render must start clean
                f.unlink()
        out.mkdir(parents=True, exist_ok=True)
        # contiguous blocks, never interleaved: each browser rasterises text slightly differently, so alternating
        # workers frame by frame makes text shimmer. One worker per block keeps consecutive frames identical in raster.
        size = -(-len(frames) // workers)
        chunks = [frames[i * size:(i + 1) * size] for i in range(workers)]
        done = [0]
        await asyncio.gather(*[worker(browser, c, out, 92, done) for c in chunks])
        print("rendered", len(frames), "frames, end", end)
        await browser.close()


def sheet(out, times):
    from PIL import Image, ImageDraw
    cols, w, h = 4, 480, 270
    rows = (len(times) + cols - 1) // cols
    im = Image.new("RGB", (cols * w, rows * (h + 20)), "white")
    d = ImageDraw.Draw(im)
    for i, t in enumerate(times):
        f = out / f"t{int(round(t * 100)):05d}.jpg"
        x, y = (i % cols) * w, (i // cols) * (h + 20)
        im.paste(Image.open(f).resize((w, h)), (x, y + 20))
        d.text((x + 4, y + 4), f"{t:.2f}s", fill="black")
    im.save(out / "_sheet.jpg", quality=86)
    print("sheet:", out / "_sheet.jpg")


asyncio.run(main())
