"""Render each animatic beat as a full-res key-frame still (2560x1440).
    python -I -X utf8 stills.py   -> stills/beat-NN.png
"""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

HERE = Path(__file__).parent
URL = (HERE / "animatic" / "index.html").resolve().as_uri()
OUT = HERE / "stills"; OUT.mkdir(exist_ok=True)


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--force-color-profile=srgb"])
        pg = await b.new_page(viewport={"width": 1400, "height": 820}, device_scale_factor=2)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(400)
        await pg.evaluate("document.fonts.ready")
        n = await pg.evaluate("B.length")
        # pause the transport, hide all chrome, lock the stage to natural size for a clean element shot
        await pg.evaluate("""pause();
            document.querySelector('.bar-ctl').style.display='none';
            document.querySelector('.topbar').style.display='none';
            document.querySelector('.stageWrap').style.padding='0';
            const s=document.getElementById('stage'); s.style.transform='scale(1)'; s.style.borderRadius='0'; s.style.boxShadow='none';""")
        for i in range(n):
            # jump the clock into this beat and build it
            await pg.evaluate(f"t = (B[{i}][0]+B[{i}][1])/2; cur=-1; scene({i});")
            await pg.wait_for_timeout(4200)   # let staggered/keyframe UI settle
            await pg.evaluate("const s=document.getElementById('stage'); s.style.transform='scale(1)';")
            el = await pg.query_selector("#stage")
            await el.screenshot(path=str(OUT / f"beat-{i:02d}.png"), type="png")
            print(f"beat {i:02d} shot", flush=True)
        if errs:
            print("PAGE ERRORS:", errs[:5])
        await b.close()
    print("DONE")

asyncio.run(main())
