"""Print on-screen bounding boxes of elements at given times, to frame shots by measurement.
    python -I -X utf8 film/probe.py 7.0:wbtn,acard 11.5:wbadge 44.5:rcpt
Flags any box that leaves the 1920x1080 frame."""
import asyncio
import sys
from pathlib import Path

from playwright.async_api import async_playwright


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1920, "height": 1080})
        await pg.goto((Path(__file__).parent / "index.html").resolve().as_uri())
        await pg.evaluate("document.fonts.ready")
        for arg in sys.argv[1:]:
            t, ids = arg.split(":")
            await pg.evaluate(f"window.render({t})")
            for i in ids.split(","):
                r = await pg.evaluate(f"(()=>{{const e=document.getElementById('{i}');if(!e)return null;const r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom].map(Math.round)}})()")
                flag = "" if r and r[0] >= 0 and r[1] >= 0 and r[2] <= 1920 and r[3] <= 1080 else "  << OUT OF FRAME"
                print(f"{t:>6} {i:<10} {r}{flag}")
        await b.close()


asyncio.run(main())
