"""Render film/index.html frame by frame (transparent PNG) with headless Chromium, 1080x1920.
    python -I -X utf8 render.py stills 2.0 20.0 ...   -> renders/stills/ + composited sheet
    python -I -X utf8 render.py all [workers]          -> work/ovl/#####.png
Contiguous blocks per worker (anti-shake): each browser rasterises text slightly differently.
"""
import asyncio
import json
import math
import subprocess
import sys
from pathlib import Path

from playwright.async_api import async_playwright

HERE = Path(__file__).parent
URL = (HERE / "film" / "index.html").resolve().as_uri()
FPS = 30
TL = json.load(open(HERE / "film/timeline.json", encoding="utf8"))


async def worker(browser, frames, outdir, done):
    page = await browser.new_page(viewport={"width": 1080, "height": 1920})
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
        print("PAGE ERRORS:", errs[:5], flush=True)
    await page.close()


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
            subprocess.run([sys.executable, "-I", "-X", "utf8", str(HERE / "comp.py"), "stills", *sys.argv[2:]], check=True)
            return
        workers = int(sys.argv[2]) if len(sys.argv) > 2 else 6
        frames = list(range(int(math.ceil(TL["END"] * FPS))))
        out = HERE / "work" / "ovl"; out.mkdir(parents=True, exist_ok=True)
        for f in out.glob("*.png"):
            f.unlink()
        size = -(-len(frames) // workers)
        done = [0]
        await asyncio.gather(*[worker(browser, frames[i * size:(i + 1) * size], out, done) for i in range(workers)])
        print("rendered", len(frames), "frames", flush=True)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
