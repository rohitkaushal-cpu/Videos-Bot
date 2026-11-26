import asyncio, pathlib, math
from playwright.async_api import async_playwright

HERE = pathlib.Path(__file__).parent
URL = (HERE / "overlay.html").resolve().as_uri()
FPS = 25
DUR = 17.5
OUT = HERE / "work" / "ovl"
OUT.mkdir(parents=True, exist_ok=True)
for f in OUT.glob("*.png"):
    f.unlink()

async def main():
    n = int(round(DUR * FPS))
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width":1920,"height":1080}, device_scale_factor=1)
        await pg.goto(URL)
        try:
            await pg.evaluate("document.fonts.ready")
        except Exception:
            pass
        await pg.wait_for_timeout(600)
        for i in range(n):
            t = i / FPS
            await pg.evaluate("window.render(%f)" % t)
            await pg.screenshot(path=str(OUT / ("f%04d.png" % i)), omit_background=True)
            if i % 100 == 0:
                print(i, "frames", flush=True)
        await b.close()
    print("done", n, "frames")

asyncio.run(main())
