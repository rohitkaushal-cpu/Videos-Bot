"""Render reel.html frame by frame into video.mp4 (no audio), split across parallel workers.

python render.py                 -> full video (WORKERS processes, then joined)
python render.py stills 1 5 12.5 -> review/still_<t>.jpg at those seconds
"""
import base64
import json
import pathlib
import subprocess
import sys
import time

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

FF = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 30
WORKERS = 10
HERE = pathlib.Path(__file__).parent
words = json.load(open(HERE / "words.json", encoding="utf-8"))
import numpy as np
_raw = subprocess.run([FF, "-v", "error", "-i", str(HERE / "voice.mp3"), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout
_pcm = np.frombuffer(_raw, np.int16).astype(np.float32) / 32768
_hop = 16000 // FPS
AMP = np.array([np.sqrt(np.mean(_pcm[i:i + _hop] ** 2)) for i in range(0, len(_pcm), _hop)])
AMP = np.clip(np.convolve(AMP / AMP.max(), np.ones(3) / 3, mode="same") * 1.3, 0, 1).round(3).tolist()
FONTS = """() => Promise.all([
    document.fonts.load('800 80px "Inter Tight"'), document.fonts.load('700 60px "Inter Tight"'),
    document.fonts.load('500 30px "Inter Tight"'), document.fonts.load('600 40px "JetBrains Mono"'),
    document.fonts.load('400 40px "JetBrains Mono"')])"""
GRAB = "t => { render(t); return cv.toDataURL('image/jpeg', 0.95); }"


def open_page(p):
    browser = p.chromium.launch(args=["--disable-gpu-vsync", "--disable-background-timer-throttling"])
    page = browser.new_page(viewport={"width": 1080, "height": 1920})
    page.goto((HERE / "reel.html").as_uri())
    page.evaluate(FONTS)
    page.wait_for_timeout(300)
    cues = page.evaluate("([w, a, f]) => init(w, a, f)", [words, AMP, FPS])
    return browser, page, cues


def jpeg(page, t):
    return base64.b64decode(page.evaluate(GRAB, t).split(",", 1)[1])


def worker(k, a, b):
    with sync_playwright() as p:
        browser, page, cues = open_page(p)
        out = HERE / f"seg_{k:02d}.mp4"
        ff = subprocess.Popen([FF, "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-pix_fmt", "yuv420p", "-r", str(FPS), str(out)], stdin=subprocess.PIPE)
        for i in range(a, b):
            ff.stdin.write(jpeg(page, i / FPS))
            if (i - a) % 300 == 0:
                print(f"[{k}] {i - a}/{b - a}", flush=True)
        ff.stdin.close(); ff.wait(); browser.close()


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "worker":
        worker(*map(int, sys.argv[2:5])); return
    with sync_playwright() as p:
        browser, page, cues = open_page(p)
        json.dump(cues, open(HERE / "timeline.json", "w"), indent=1)
        if len(sys.argv) > 1 and sys.argv[1] == "stills":
            (HERE / "review").mkdir(exist_ok=True)
            for s in sys.argv[2:]:
                (HERE / "review" / f"still_{s}.jpg").write_bytes(jpeg(page, float(s)))
            print("end", round(cues["end"], 2)); browser.close(); return
        browser.close()
    n = int(cues["end"] * FPS)
    import os
    if os.environ.get("PREVIEW"):
        n = min(n, int(float(os.environ["PREVIEW"]) * FPS))
    step = -(-n // WORKERS)
    t0 = time.time()
    procs = [subprocess.Popen([sys.executable, __file__, "worker", str(k), str(k * step), str(min(n, (k + 1) * step))]) for k in range(WORKERS) if k * step < n]
    for pr in procs:
        pr.wait()
    lst = HERE / "segs.txt"
    lst.write_text("".join(f"file 'seg_{k:02d}.mp4'\n" for k in range(len(procs))))
    subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(HERE / "video.mp4")], check=True)
    for k in range(len(procs)):
        (HERE / f"seg_{k:02d}.mp4").unlink()
    lst.unlink()
    print(f"video.mp4 written, {n} frames in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
