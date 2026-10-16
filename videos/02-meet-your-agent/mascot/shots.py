"""Render screen.html views to PNG sequences: python -I -X utf8 shots.py <view> <t0> <t1> <out_dir> [fps]
Serves the parent folder (videos/02-meet-your-agent) so the page can fetch ../timeline.json."""
import asyncio, http.server, threading, sys
from pathlib import Path
from playwright.async_api import async_playwright
ROOT = Path(__file__).resolve().parent.parent
SIZE = {"end": (1920, 1080), "monitor_meera": (1600, 1000), "phone_arjun": (900, 1950), "phone_priya": (900, 1950), "full_meera": (1920, 1080), "full_arjun": (1920, 1080)}
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(ROOT), **k)
    def log_message(self, *a): pass
async def main(view, t0, t1, out, fps):
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
    w, h = SIZE[view]; out = Path(out); out.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        pg = await b.new_page(viewport={"width": w, "height": h}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/mascot/screen.html?view={view}")
        await pg.wait_for_function("window.READY === true", timeout=120000); await pg.evaluate("document.fonts.ready")
        n = int(round((t1 - t0) * fps))
        for i in range(n):
            await pg.evaluate(f"window.render({t0 + i / fps})")
            await pg.screenshot(path=str(out / f"{i + 1:04d}.png"))
        if errs: print("PAGE ERRORS", errs[:3])
        await b.close()
    print(view, n, "frames ->", out)
if __name__ == "__main__":
    v, t0, t1, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    asyncio.run(main(v, t0, t1, out, int(sys.argv[5]) if len(sys.argv) > 5 else 30))
