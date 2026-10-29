"""Re-render only the overlay frames inside given film-time ranges (after a scene-local change), then fix RGBA.
    python -I -X utf8 work/render_ranges.py 33.6-45.3 102.7-112.2"""
import asyncio, math, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import render
from playwright.async_api import async_playwright

async def main():
    frames = sorted({f for r in sys.argv[1:] for a, b in [map(float, r.split("-"))]
                     for f in range(int(a * render.FPS), int(math.ceil(b * render.FPS)) + 1)})
    out = render.HERE / "work" / "ovl"
    async with async_playwright() as p:
        br = await p.chromium.launch(args=["--disable-gpu-vsync", "--force-color-profile=srgb"])
        n = 6; size = -(-len(frames) // n); done = [0]
        await asyncio.gather(*[render.worker(br, frames[i * size:(i + 1) * size], out, done) for i in range(n)])
        await br.close()
    print("re-rendered", len(frames), "frames")
    subprocess.run([sys.executable, "-I", str(render.HERE / "work" / "fix_rgba.py")], cwd=render.HERE, check=True)
asyncio.run(main())
