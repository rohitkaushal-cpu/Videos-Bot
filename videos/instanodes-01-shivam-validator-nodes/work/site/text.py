import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1600, "height": 1000})
        await pg.goto("https://instanodes.io/solutions/validator-nodes", wait_until="networkidle")
        for y in range(0, 9000, 500):
            await pg.evaluate(f"window.scrollTo(0,{y})"); await pg.wait_for_timeout(250)
        open("validator.txt", "w", encoding="utf8").write(await pg.evaluate("document.body.innerText"))
        await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(500)
        await pg.screenshot(path="validator-full2.png", full_page=True)
        await b.close()
asyncio.run(main())
