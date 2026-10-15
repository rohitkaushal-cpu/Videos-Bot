"""Pre-voice checks for a paper reel. Exits 1 if anything fails.

python lint_reel.py <folder>

Checks: lines.json shape; Devanagari column has no digits or Latin letters; Roman captions have no
comma-numbers, banned words or em dashes; scene labels are contiguous and match scenesFromLabels in order;
every wordAt(line, 'word') really is a caption word of that line; LINES[n] indexes exist; SCENE has a
function per label; POST-TO-INSTAGRAM.md exists, is marked not approved and has source links.
"""
import json
import pathlib
import re
import sys

d = pathlib.Path(__file__).parent.parent / sys.argv[1]
errs, warns = [], []
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
BANNED = ["kahaniyon", "kahaniyo"]

try:
    L = json.load(open(d / "lines.json", encoding="utf-8"))
except Exception as e:
    print("FAIL lines.json:", e); sys.exit(1)
if not 10 <= len(L) <= 20: warns.append(f"{len(L)} rows (expected 12-16)")
labels = []
for i, r in enumerate(L):
    if len(r) < 4: errs.append(f"row {i}: needs [scene, devanagari, roman, pause]"); continue
    sc, dev, rom, gap = r[:4]
    if not labels or labels[-1] != sc:
        if sc in labels: errs.append(f"row {i}: scene '{sc}' is not contiguous")
        labels.append(sc)
    if dev and re.search(r"[0-9A-Za-z]", dev): errs.append(f"row {i}: digits or Latin letters in the Devanagari column: {re.findall(r'[0-9A-Za-z]+', dev)[:4]}")
    if not dev.strip(): warns.append(f"row {i}: empty Devanagari (will be read as English)")
    if re.search(r"\d,\d", rom): errs.append(f"row {i}: comma inside a number in the caption")
    for b in BANNED:
        if b in rom.lower() or b in dev: errs.append(f"row {i}: banned word '{b}'")
    if "—" in rom or "—" in dev or "–" in rom: errs.append(f"row {i}: em/en dash")
    if not isinstance(gap, (int, float)): errs.append(f"row {i}: pause must be a number")
    if len(rom) > 150: warns.append(f"row {i}: long caption ({len(rom)} chars)")
if L and "?" not in L[-1][2]: warns.append("last row is not a question")
if not any("lesson" in r[2].lower() for r in L): warns.append("no Lesson row")

s = (d / "story.js").read_text(encoding="utf-8") if (d / "story.js").exists() else ""
if not s: errs.append("story.js missing")
m = re.search(r"scenesFromLabels\(\[([^\]]*)\]", s)
if not m: errs.append("scenesFromLabels([...]) not found")
else:
    ids = re.findall(r"'([^']+)'|\"([^\"]+)\"", m.group(1)); ids = [a or b for a, b in ids]
    if ids != labels: errs.append(f"scenesFromLabels {ids} != scene labels in lines.json {labels}")
    body = s[s.find("const SCENE"):]
    for lab in labels:
        if not re.search(rf"\b{re.escape(lab)}\s*\(\s*ts\s*\)", body): errs.append(f"SCENE has no function for '{lab}'")
toks = [[norm(t) for t in r[2].split()] for r in L]
for li, w in re.findall(r"wordAt\(\s*(\d+)\s*,\s*'([^']+)'", s):
    li = int(li)
    if li >= len(L): errs.append(f"wordAt({li}, '{w}'): no such row")
    elif norm(w) not in toks[li]: errs.append(f"wordAt({li}, '{w}'): '{w}' is not a word in row {li}: \"{L[li][2]}\"")
for li in re.findall(r"LINES\[(\d+)\]", s):
    if int(li) >= len(L): errs.append(f"LINES[{li}]: no such row")
if "—" in s: warns.append("em dash in story.js")
for bad in ("P.white]", "P.yellow]"):
    for mm in re.finditer(r"tiles\([^\n]*?\[([^\]]*)\]", s):
        if "P.white" in mm.group(1) or "P.yellow" in mm.group(1): errs.append("tiles() uses a pale tile colour (white letters will vanish): " + mm.group(1)); break
    break

p = d / "POST-TO-INSTAGRAM.md"
if not p.exists(): errs.append("POST-TO-INSTAGRAM.md missing")
else:
    t = p.read_text(encoding="utf-8")
    if "NOT APPROVED" not in t: errs.append("POST file: status must say NOT APPROVED")
    if t.count("http") < 2: errs.append("POST file: fewer than 2 source links")
    if "—" in t: errs.append("POST file: em dash")
    if any(b in t.lower() for b in BANNED): errs.append("POST file: banned word")
for f in ("build_html.py", "render.py", "audio.py"):
    if not (d / f).exists(): errs.append(f"{f} missing (run setup_reel.py)")
if (d / "audio.py").exists() and "loudnorm" not in (d / "audio.py").read_text(encoding="utf-8"): errs.append("audio.py lacks the -14 LUFS loudnorm")

# premium reels only (build_html.py loads paper_premium.js): layer names, transition kinds, camera zoom range
if (d / "build_html.py").exists() and "paper_premium.js" in (d / "build_html.py").read_text(encoding="utf-8"):
    for nm in re.findall(r"\b(?:layer|onLayer)\(\s*'([^']+)'", s):
        if nm not in ("back", "floor", "mid", "fg", "near", "ui"): errs.append(f"premium: unknown layer '{nm}'")
    for kd in re.findall(r"\b(?:cut\([^,\n]+,\s*|trans\(\s*'[^']+',\s*)'([^']+)'", s):
        if kd not in ("slide", "rise", "tear", "whip", "turn"): errs.append(f"premium: unknown transition '{kd}'")
    for z in re.findall(r"cam\.focus\([^,]+,[^,]+,\s*([0-9.]+)", s):
        if not 1.0 <= float(z) <= 1.15: warns.append(f"premium: cam.focus zoom {z} (keep 1.03 to 1.12)")
    if (d / "audio.py").exists() and "PREMIUM soundtrack" not in (d / "audio.py").read_text(encoding="utf-8"):
        errs.append("premium: audio.py is not the premium soundtrack (run setup_premium.py)")
for w in warns: print("warn:", w)
for e in errs: print("FAIL:", e)
print(sys.argv[1], "LINT", "FAIL" if errs else "PASS", f"({len(L)} rows, {len(errs)} errors, {len(warns)} warnings)")
sys.exit(1 if errs else 0)
