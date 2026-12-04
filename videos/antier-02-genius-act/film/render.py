from playwright.sync_api import sync_playwright
import pathlib, glob, os
url = pathlib.Path("vox-film.html").resolve().as_uri() + "#render-auto"
print("URL", url)
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome", headless=True,
        args=["--autoplay-policy=no-user-gesture-required","--hide-scrollbars","--force-device-scale-factor=1"])
    ctx = b.new_context(viewport={"width":1280,"height":720},
        record_video_dir="vid", record_video_size={"width":1280,"height":720})
    pg = ctx.new_page()
    pg.goto(url)
    pg.wait_for_timeout(int((1.4+45.8+1.6)*1000))
    pg.close(); ctx.close(); b.close()
files=sorted(glob.glob("vid/*.webm"), key=os.path.getmtime)
print("VIDEO", files[-1] if files else "NONE", os.path.getsize(files[-1]) if files else 0)
