"""Layout test for a paper reel before its voice exists: fake word timings from lines.json, render stills.

python test_stills.py <folder>  -> <folder>/review/test_sheet.jpg (+ JS errors printed)
"""
import base64
import json
import pathlib
import re
import subprocess
import sys

from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

d = pathlib.Path(__file__).parent.parent / sys.argv[1]
subprocess.run([sys.executable, str(d / "build_html.py")], check=True, capture_output=True)
L = json.load(open(d / "lines.json", encoding="utf-8"))
words, t = [], 0.45
for li, row in enumerate(L):
    for tok in row[2].split():
        m = re.match(r"^(.*?)([.,?!:;]+|\.\.\.)?$", tok); w = m.group(1); dur = 0.12 + 0.055 * len(w)
        words.append({"w": w, "p": m.group(2) or "", "s": round(t, 3), "e": round(t + dur, 3), "l": li, "sc": row[0]}); t += dur + 0.06
    t += 0.5
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto((d / "reel.html").as_uri()); pg.evaluate("() => Promise.all([document.fonts.load('800 80px \"Baloo 2\"'), document.fonts.load('40px \"Patrick Hand\"')])"); pg.wait_for_timeout(300)
    cues = pg.evaluate("([w]) => init(w, [], 30)", [words])
    shots = []
    for s in cues["scenes"]:
        for f in (0.35, 0.85):
            tt = s["t0"] + (s["t1"] - s["t0"]) * f
            try:
                shots.append((s["id"], tt, base64.b64decode(pg.evaluate("t => { render(t); return cv.toDataURL('image/jpeg', 0.85); }", tt).split(",", 1)[1])))
            except Exception as e:
                errs.append(f"{s['id']} {tt:.1f}: {e}")
    b.close()
(d / "review").mkdir(exist_ok=True)
w, h, cols = 216, 384, 10
rows = -(-len(shots) // cols)
S = Image.new("RGB", (cols * w, rows * h), "black"); dr = ImageDraw.Draw(S)
import io
for i, (sid, tt, jpg) in enumerate(shots):
    S.paste(Image.open(io.BytesIO(jpg)).resize((w, h)), ((i % cols) * w, (i // cols) * h)); dr.text(((i % cols) * w + 3, (i // cols) * h + 3), f"{sid} {tt:.1f}", fill="yellow")
S.save(d / "review" / "test_sheet.jpg", quality=85)
print(sys.argv[1], "end", round(cues["end"], 1), "errors:", errs[:4])
