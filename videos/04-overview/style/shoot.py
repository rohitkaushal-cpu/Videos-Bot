"""Render frames.html (A..D) and a side-by-side sheet against the matched Joule frames (jA..jD)."""
import asyncio
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.async_api import async_playwright

HERE = Path(__file__).parent


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--force-color-profile=srgb"])
        pg = await b.new_page(viewport={"width": 1920, "height": 1080})
        await pg.goto((HERE / "frames.html").resolve().as_uri())
        await pg.evaluate("document.fonts.ready")
        for f in "ABCD":
            await pg.evaluate(f"document.querySelectorAll('.f').forEach(e => e.style.display = e.id === '{f}' ? 'block' : 'none')")
            await pg.wait_for_timeout(150)
            await pg.screenshot(path=str(HERE / f"a{f}.png"))
        await b.close()
    W, H = 960, 540
    sheet = Image.new("RGB", (W * 2, (H + 30) * 4), "white")
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate("ABCD"):
        y = i * (H + 30)
        sheet.paste(Image.open(HERE / f"j{f}.jpg").convert("RGB").resize((W, H)), (0, y + 30))
        sheet.paste(Image.open(HERE / f"a{f}.png").convert("RGB").resize((W, H)), (W, y + 30))
        d.text((6, y + 8), f"Joule {f}", fill="black")
        d.text((W + 6, y + 8), f"Abstraxn {f}", fill="black")
    sheet.save(HERE / "side_by_side.jpg", quality=88)
    print("sheet:", HERE / "side_by_side.jpg")


asyncio.run(main())
