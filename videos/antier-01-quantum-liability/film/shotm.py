from playwright.sync_api import sync_playwright
import pathlib,time
base=pathlib.Path("vox.html").resolve().as_uri()
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True,args=["--hide-scrollbars","--force-device-scale-factor=1"])
    ctx=b.new_context(viewport={"width":1920,"height":1080})
    for tag,wait in [("build",900),("settled",2400)]:
        pg=ctx.new_page(); pg.goto(base+"?v=0#s=0play-render"); pg.wait_for_timeout(wait)
        pg.screenshot(path=f"../work/mark_{tag}.png"); pg.close(); print(tag)
    b.close()
