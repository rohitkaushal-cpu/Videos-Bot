"""Render frames of mascot.html (WebGL via SwiftShader in headless Chromium).

    python -I -X utf8 shoot.py test                 -> test sheet of three poses
    python -I -X utf8 shoot.py seq out_dir plan.json [w h bg]   -> one PNG per frame from a plan [[t, opts], ...]
"""
import asyncio
import http.server
import json
import sys
import threading
from pathlib import Path

from playwright.async_api import async_playwright

HERE = Path(__file__).parent


class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(HERE), **k)

    def log_message(self, *a):
        pass


def serve():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


async def frames(jobs, w=1080, h=1080, bg="#F4F4F2"):
    port = serve()
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = await b.new_page(viewport={"width": w, "height": h})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{port}/mascot.html?w={w}&h={h}&bg={bg.replace('#', '%23')}")
        await pg.wait_for_function("window.READY === true", timeout=120000)
        for t, opts, path in jobs:
            await pg.evaluate(f"window.render({t}, {json.dumps(opts)})")
            await pg.screenshot(path=str(path), omit_background=(bg == "transparent"))
        if errs:
            print("PAGE ERRORS:", errs[:5])
        await b.close()


if __name__ == "__main__":
    if sys.argv[1] == "test":
        jobs = [(0.5, {}, HERE / "test0.png"), (1.2, {"talk": 1, "look": [0.6, 0.2]}, HERE / "test1.png"),
                (2.0, {"blink": 1, "look": [-0.5, -0.3]}, HERE / "test2.png")]
        asyncio.run(frames(jobs))
        from PIL import Image
        s = Image.new("RGB", (1620, 540))
        for i in range(3):
            s.paste(Image.open(HERE / f"test{i}.png").convert("RGB").resize((540, 540)), (i * 540, 0))
        s.save(HERE / "test_sheet.png")
    else:
        out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
        plan = json.loads(Path(sys.argv[3]).read_text())
        w, h, bg = (int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]) if len(sys.argv) > 6 else (1080, 1080, "#F4F4F2")
        asyncio.run(frames([(t, o, out / f"{i:05d}.png") for i, (t, o) in enumerate(plan)], w, h, bg))
