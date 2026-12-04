from playwright.sync_api import sync_playwright
import pathlib
base=pathlib.Path("vox.html").resolve().as_uri()
scenes=[0,1,2,4,7,9,11]
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True,args=["--hide-scrollbars","--force-device-scale-factor=1"])
    ctx=b.new_context(viewport={"width":1920,"height":1080})
    for n in scenes:
        pg=ctx.new_page(); pg.goto(base+f"?v={n}#s={n}play-render"); pg.wait_for_timeout(2500)
        pg.screenshot(path=f"../storyboard-vox/f/{n:02d}.png"); pg.close(); print("shot",n)
    b.close()
