"""Stills of the overlay page at given film times, over a mid-grey (or a camera still) for layout review.
    python -I -X utf8 work/prev.py 1.5 5 12 ...   -> work/prev/t<time>.png"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
HERE = Path(__file__).resolve().parent
async def main(ts):
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1920, "height": 1080})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        await pg.goto((HERE.parent / "film/index.html").as_uri())
        await pg.wait_for_function("window.READY === true", timeout=20000)
        bg = (HERE / "front.jpg").as_uri()
        await pg.evaluate(f"document.body.style.background = 'url({bg}) center/cover'")
        for t in ts:
            await pg.evaluate(f"window.render({t})"); await pg.wait_for_timeout(60)
            await pg.screenshot(path=str(HERE / "prev" / f"t{t}.png"))
        print("errors:", errs[:5]); await b.close()
asyncio.run(main([float(x) for x in sys.argv[1:]]))
