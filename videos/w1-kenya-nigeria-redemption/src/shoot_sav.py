import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width":1920,"height":1100}, device_scale_factor=1)
        await pg.goto("http://localhost:8096/scenes_savanna.html")
        await pg.wait_for_function("window.READY===true")
        await pg.wait_for_timeout(700)
        for i in range(1,14):
            el = await pg.query_selector(f"#s{i}")
            await el.screenshot(path=f"aft/a_{i:02d}.png")
            print("shot", i)
        await b.close()

asyncio.run(main())
