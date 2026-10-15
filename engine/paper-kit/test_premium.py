"""Premium layout test: stills of every transition (25/50/75 %) and every camera focus peak, plus a frame-edge check.

python test_premium.py <folder>          -> <folder>/review/premium_sheet.jpg (fake word timings, like test_stills.py)
python test_premium.py <folder> --real   -> uses the real words.json (after the voice exists)

Also prints, for every focus peak, any fg/mid tag text that the camera pushes past the frame edge is NOT detected
automatically: look at the sheet. Run test_stills.py first for the normal per-scene stills.
"""
import base64
import io
import json
import pathlib
import re
import subprocess
import sys

from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw

d = pathlib.Path(__file__).parent.parent / sys.argv[1]
real = "--real" in sys.argv
subprocess.run([sys.executable, str(d / "build_html.py")], check=True, capture_output=True)
if real:
    words = json.load(open(d / "words.json", encoding="utf-8"))
else:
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
    pg.evaluate("([w]) => init(w, [], 30)", [words])
    if not pg.evaluate("typeof premiumTransitions === 'function'"):
        print("not a premium reel (paper_premium.js not loaded)"); sys.exit(1)
    tr = pg.evaluate("premiumTransitions()")
    foc = pg.evaluate("FOC.map(f => ({at: f.at, z: f.z, inT: f.inT}))")
    times = [(f"{r['kind']}{'*' if r['cut'] else ''} {int(f * 100)}%", r["at"] + r["dur"] * f) for r in tr for f in (0.25, 0.5, 0.75)]
    times += [(f"focus x{f['z']:.2f}", f["at"] + f["inT"] + 0.1) for f in foc]
    shots = []
    for lab, tt in times:
        try:
            shots.append((lab, tt, base64.b64decode(pg.evaluate("t => { render(t); return cv.toDataURL('image/jpeg', 0.85); }", tt).split(",", 1)[1])))
        except Exception as e:
            errs.append(f"{lab} {tt:.1f}: {e}")
    b.close()
(d / "review").mkdir(exist_ok=True)
w, h, cols = 216, 384, 12
rows = -(-len(shots) // cols)
S = Image.new("RGB", (cols * w, rows * h), "black"); dr = ImageDraw.Draw(S)
for i, (lab, tt, jpg) in enumerate(shots):
    S.paste(Image.open(io.BytesIO(jpg)).resize((w, h)), ((i % cols) * w, (i // cols) * h)); dr.text(((i % cols) * w + 3, (i // cols) * h + 3), f"{lab} {tt:.1f}", fill="yellow")
S.save(d / "review" / "premium_sheet.jpg", quality=85)
print(sys.argv[1], len(tr), "transitions,", len(foc), "focus moves", "errors:", errs[:4])
