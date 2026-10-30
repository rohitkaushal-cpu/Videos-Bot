"""Render each .frame in film/styleframes.html to a 1080x1920 PNG, then a contact sheet.
    python -I -X utf8 render_frames.py
"""
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE = Path(__file__).parent
OUT = HERE / "work" / "frames"; OUT.mkdir(parents=True, exist_ok=True)
IDS = ["f1", "f2", "f3", "f4", "f5", "f6"]
url = (HERE / "film" / "styleframes.html").as_uri()

with sync_playwright() as p:
    b = p.chromium.launch(args=["--force-color-profile=srgb"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    pg.goto(url)
    pg.wait_for_timeout(1200)  # fonts + images
    try:
        pg.evaluate("document.fonts.ready")
    except Exception:
        pass
    pg.wait_for_timeout(300)
    for i in IDS:
        el = pg.query_selector(f"#{i}")
        el.screenshot(path=str(OUT / f"{i}.png"))
        print("shot", i, flush=True)
    b.close()

# contact sheet: 6 frames in a row, scaled to 360 wide each
FF = __import__("imageio_ffmpeg").get_ffmpeg_exe()
ins = []
for i in IDS:
    ins += ["-i", str(OUT / f"{i}.png")]
fc = "".join(f"[{k}:v]scale=360:-1[s{k}];" for k in range(len(IDS)))
fc += "".join(f"[s{k}]" for k in range(len(IDS))) + f"hstack=inputs={len(IDS)}[o]"
subprocess.run([FF, "-y", "-loglevel", "error", *ins, "-filter_complex", fc, "-map", "[o]",
                str(OUT / "contact.png")], check=True)
print("wrote contact sheet", flush=True)
