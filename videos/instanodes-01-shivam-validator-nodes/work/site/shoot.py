import asyncio, json
from playwright.async_api import async_playwright
URLS = {"home": "https://instanodes.io/", "oneclick": "https://app.instanodes.io/app/one-click", "validator": "https://instanodes.io/solutions/validator-nodes"}
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": 1600, "height": 1000}, device_scale_factor=1)
        info = {}
        for k, u in URLS.items():
            try:
                await pg.goto(u, wait_until="networkidle", timeout=45000)
            except Exception as e:
                print(k, "timeout", e)
            await pg.wait_for_timeout(2500)
            await pg.screenshot(path=f"{k}.png")
            await pg.screenshot(path=f"{k}-full.png", full_page=True)
            info[k] = await pg.evaluate("""() => { const cs = getComputedStyle(document.body);
              const fonts = new Set(), cols = {};
              document.querySelectorAll('*').forEach(e => { const s = getComputedStyle(e); fonts.add(s.fontFamily.split(',')[0]);
                [s.color, s.backgroundColor].forEach(c => { if (c && c !== 'rgba(0, 0, 0, 0)') cols[c] = (cols[c]||0)+1 }) });
              return {url: location.href, title: document.title, bg: cs.backgroundColor, fonts: [...fonts].slice(0,8),
                      colors: Object.entries(cols).sort((a,b)=>b[1]-a[1]).slice(0,14), text: document.body.innerText.slice(0,1500)} }""")
        json.dump(info, open("site.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
        await b.close()
asyncio.run(main())
