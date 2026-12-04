from playwright.sync_api import sync_playwright
import pathlib,time
base=pathlib.Path("index.html").resolve().as_uri()+"#auto"
targets=[1.8,11,18,29,35]
with sync_playwright() as p:
    b=p.chromium.launch(channel="chrome",headless=True,args=["--hide-scrollbars","--force-device-scale-factor=1"])
    ctx=b.new_context(viewport={"width":1920,"height":1080})
    pg=ctx.new_page(); pg.goto(base); start=time.time()
    for tt in targets:
        wall=0.7+tt
        while time.time()-start<wall: pg.wait_for_timeout(40)
        pg.screenshot(path=f"../work/q_{tt}.png"); print("shot",tt)
    b.close()
