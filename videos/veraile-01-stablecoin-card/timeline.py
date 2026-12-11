"""Generate film/timeline.json for the Veraile Stablecoin Card film from work/match.json.
Front-only cut: film time = cut time + INTRO. Captions split each line into <=7-word chunks,
timed proportionally. Statements, UI splits, name tag, title, end card are placed by beat map.
    python -I -X utf8 timeline.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
M = json.load(open(HERE / "work" / "match.json", encoding="utf8"))
INTRO = 3.0          # Antier intro sting (provisional until the real file lands)
ENDCARD = 6.0        # Veraile end card length
XF_D = 0.5           # cross-dissolve length at jump cuts

# cut-time start per line
starts, t = [], 0.0
for r in M:
    starts.append(t); t += r["dur"]
CUT = t
def film(ct): return round(ct + INTRO, 3)   # cut time -> film time

def chunks(i, max_words=7):
    """Split line i into <=max_words caption chunks, timed proportionally across its span."""
    line = M[i]["line"]
    a, b = film(starts[i]), film(starts[i] + M[i]["dur"])
    words = line.split()
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words and re.search(r"[,.;:]$", w):
            out.append(" ".join(cur)); cur = []
    if cur: out.append(" ".join(cur))
    if len(out) == 1 and len(words) > max_words + 2:   # force a split on a comma near the middle
        mid = len(words) // 2
        out = [" ".join(words[:mid]), " ".join(words[mid:])]
    n = len(out); span = (b - a) / n
    return [[round(a + k * span, 2), round(a + (k + 1) * span, 2), c] for k, c in enumerate(out)]

captions = []
for i in range(len(M)):
    captions += chunks(i)

def S(i): return film(starts[i])                       # film start of line i
def E(i): return film(starts[i] + M[i]["dur"])         # film end of line i

# ---- statements (big multi-line type on the open side; hi = cyan emphasis) ----
statements = [
    {"lines": ["Pay for all of it.", "With one card."], "hi": "With one card.", "in": S(1) + .3, "out": E(1), "side": "l"},
    {"lines": ["You stay in control", "the whole time."], "hi": "the whole time.", "in": S(12), "out": E(12) + .3, "side": "l"},
    {"lines": ["Turn their balance", "into everyday money."], "hi": "everyday money.", "in": S(16) + 5.0, "out": E(16), "side": "l"},
    {"lines": ["Users keep their balance.", "And spend it every day."], "hi": "every day.", "in": S(18), "out": E(18), "side": "l"},
    {"lines": ["Everyday spending becomes", "a new revenue line."], "hi": "a new revenue line.", "in": S(20), "out": E(20) + .2, "side": "l"},
    {"lines": ["Your users see", "your brand. Not ours."], "hi": "Not ours.", "in": S(23), "out": E(23) + .3, "side": "l"},
    {"lines": ["One partner.", "One integration.", "Live in weeks."], "hi": "Live in weeks.", "in": S(32) + .6, "out": E(32), "side": "l"},
]

# ---- UI splits: camera left inset, Veraile console right (component id + cue beats) ----
ui = [
    {"id": "signup", "in": S(6), "out": E(6)},
    {"id": "wallet", "in": S(7), "out": E(7)},
    {"id": "plastic", "in": S(8), "out": E(8)},
    {"id": "topup", "in": S(9), "out": E(9)},
    {"id": "spend", "in": S(10), "out": E(11)},
    {"id": "feed", "in": S(13), "out": E(13)},
    {"id": "controls", "in": S(14), "out": E(14)},
    {"id": "whitelabel", "in": S(22), "out": E(22)},
    {"id": "tiers", "in": S(25), "out": E(27)},
    {"id": "admin", "in": S(28), "out": E(29)},
    {"id": "compliance", "in": S(30), "out": E(30)},
    {"id": "diy", "in": S(31), "out": E(31)},
]
splits = [{"in": u["in"], "out": u["out"]} for u in ui]

# ---- title lockup, chapter cues, name tag ----
title = {"text": "The Veraile Stablecoin Card", "in": S(2) + .2, "out": E(2) + .2}
chapters = [
    {"text": "For the people who carry it", "in": S(5), "out": S(5) + 2.2},
    {"text": "For the businesses that give it", "in": S(15), "out": S(15) + 2.4},
]
lower = {"in": S(3) + .2, "out": E(3) - .2, "name": "Shubham Attri", "role": "Product & Delivery, Veraile"}

# ---- cross-dissolves at same-clip non-contiguous joins ----
xfades = []
for k in range(1, len(M)):
    same = M[k]["clip"] == M[k - 1]["clip"]
    contiguous = abs(M[k]["in"] - M[k - 1]["out"]) < 0.5
    if not (same and contiguous):
        xfades.append(film(starts[k]))

TL = {
    "INTRO": INTRO, "ENDCARD": ENDCARD, "CUT_END": round(film(CUT), 3),
    "END": round(film(CUT) + ENDCARD, 3), "XF_D": XF_D,
    "title": title, "chapters": chapters, "lower": lower,
    "statements": statements, "ui": ui, "splits": splits,
    "captions": captions, "xfades": xfades,
    "endcard": {"url": "veraile.com", "tagline": "Turn a stablecoin balance into everyday spending"},
}
(HERE / "film").mkdir(exist_ok=True)
json.dump(TL, open(HERE / "film" / "timeline.json", "w", encoding="utf8"), indent=1)
print(f"cut {CUT:.1f}s | film {TL['END']:.1f}s | {len(captions)} caption chunks | "
      f"{len(statements)} statements | {len(ui)} UI beats | {len(xfades)} xfades")
