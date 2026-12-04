from playwright.sync_api import sync_playwright
import pathlib,time
base=pathlib.Path("cinematic.html").resolve().as_uri()+"#auto"
targets=[2,8.5,18,27.5,31.5,42.5]
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True,args=["--hide-scrollbars","--force-device-scale-factor=1"])
    ctx=b.new_context(viewport={"width":1920,"height":1080}); pg=ctx.new_page(); pg.goto(base); start=time.time()
    for tt in targets:
        while time.time()-start<0.7+tt: pg.wait_for_timeout(40)
        pg.screenshot(path=f"../work/c_{tt}.png"); print("shot",tt)
    b.close()
