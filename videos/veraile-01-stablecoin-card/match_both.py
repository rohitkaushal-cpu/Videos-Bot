"""Match each script line against BOTH angles (front clips.json + side clips_side.json), pick the best
take in each, then assign the angle to use per beat: front for UI-split product beats (the 60/40 inset
suits the front framing), side for talking/statement beats (couch + antier wall) when its take is clean.
    python -I -X utf8 match_both.py      -> work/match_both.json
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
F = json.load(open(HERE / "work/clips.json", encoding="utf8"))
S = json.load(open(HERE / "work/clips_side.json", encoding="utf8"))
TL = json.load(open(HERE / "film/timeline.json", encoding="utf8"))
UI_LINES = set()   # script-line indices that are UI-split beats (built from match.json order below)

from json import load
SCRIPT = [o["line"] for o in load(open(HERE / "work/match.json", encoding="utf8"))]


def stream(D):
    st = {}
    for cid, rec in D.items():
        ws = [(w["a"], w["b"], norm(w["w"])) for isl in rec["islands"] for w in isl["words"] if norm(w["w"])]
        st[cid] = ws
    return st


def best_for(line, st):
    toks = [norm(w) for w in line.split() if norm(w)]
    tset = set(toks); L = len(toks); best = None
    for cid, ws in st.items():
        words = [w[2] for w in ws]; n = len(words)
        for i in range(n):
            for wlen in range(max(3, int(L * 0.7)), int(L * 1.7) + 1):
                j = min(n, i + wlen); win = words[i:j]
                if not win:
                    continue
                wset = set(win); inter = len(tset & wset)
                s = (inter / max(1, len(tset))) * 0.75 + (inter / max(1, len(set(win)))) * 0.25
                if best is None or s > best[0]:
                    best = (s, cid, ws[i][0], ws[j - 1][1], " ".join(win))
                if j >= n:
                    break
    return best


# which lines are UI-split beats: map timeline ui in/out back to script-line index via match.json cut order
cut = json.load(open(HERE / "work/match.json", encoding="utf8"))
INTRO = TL["INTRO"]; t = 0.0; linestart = []
for o in cut:
    linestart.append(t + INTRO); t += o["dur"]
for u in TL["ui"]:
    for k, o in enumerate(cut):
        if u["in"] - 0.01 <= linestart[k] < u["out"]:
            UI_LINES.add(k)

SF, SS = stream(F), stream(S)
out = []
for k, line in enumerate(SCRIPT):
    bf, bs = best_for(line, SF), best_for(line, SS)
    fscore = bf[0] if bf else 0; sscore = bs[0] if bs else 0
    # angle assignment
    if k in UI_LINES:
        angle = "front"
    elif sscore >= 0.70 and sscore >= fscore - 0.12:
        angle = "side"
    else:
        angle = "front"
    pick = bf if angle == "front" else bs
    row = {"i": k, "line": line, "angle": angle,
           "clip": pick[1], "in": round(pick[2], 2), "out": round(pick[3], 2), "dur": round(pick[3] - pick[2], 2),
           "score": round(pick[0], 2),
           "front": {"clip": bf[1], "in": round(bf[2], 2), "out": round(bf[3], 2), "score": round(bf[0], 2)} if bf else None,
           "side": {"clip": bs[1], "in": round(bs[2], 2), "out": round(bs[3], 2), "score": round(bs[0], 2)} if bs else None}
    out.append(row)
    print(f"{k:2} {angle:5} [{pick[1]:>5} {pick[2]:6.1f}-{pick[3]:6.1f} {pick[0]:.2f}]  f={fscore:.2f} s={sscore:.2f}  {line[:46]}")
json.dump(out, open(HERE / "work/match_both.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
nside = sum(1 for o in out if o["angle"] == "side")
print(f"\n{nside} side / {len(out)-nside} front   (UI-split lines forced front: {sorted(UI_LINES)})")
