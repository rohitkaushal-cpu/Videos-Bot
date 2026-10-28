"""Graphics + caption timeline, every beat anchored to a spoken word in work/cut_words.json.
Times written out are FILM time (cut time + INTRO).   -> film/timeline.json
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
INTRO, OUTRO = 3.3, 8.0                     # v8: +1 s on the end card so the contact details can be read                     # camera + voice start (J-cut under the intro wipe)
INTRO_V = 4.0                               # the intro picture ends here
W = json.load(open(HERE / "work/src_words.json", encoding="utf8"))["words"]
# source time -> cut time through the EDL's takes (re-cutting never needs a re-transcription)
_takes, _o = [], 0.0
for _t in json.load(open(HERE / "edl.json", encoding="utf8"))["takes"]:
    _takes.append((_t["in"], _t["out"], _o)); _o += _t["out"] - _t["in"]
def to_cut(x):
    for a, b, o in _takes:
        if a - .3 <= x <= b + .3:
            return o + min(max(x, a), b) - a
    return None
W = [{**w, "a": round(to_cut(w["a"]), 3), "b": round(to_cut(w["b"]), 3)} for w in W if to_cut(w["a"]) is not None]
CUT_TOTAL = _o
# hand-placed times below were set on the v1 cut (takes 8.40-108.60 + 206.80-245.20): map them through source time
O = lambda t: round(to_cut(t + 8.40 if t < 100.2 else t - 100.2 + 206.80), 3)
# captions follow speech; where Whisper and the script disagree but he really said it differently, keep his words
SPOKEN = {("a", "system"): None}
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
for w in W:
    if w["src"].startswith("script<-") and w["w"].rstrip(".,") == "fail" and norm(w["src"][8:]) == "fails":
        w["w"] = "fails"
# Whisper splits/expands some words the script writes as one: merge them back (same speech, script spelling)
MERGE = {("re", "-verifies"): "re-verifies,", ("on", "chain."): "on-chain.", ("multi", "-party"): "multi-party",
         ("on", "-chain"): "on-chain", ("I", "am"): "I'm", ("I", "will"): "I'll", ("is", "not"): "isn't",
         ("cannot",): "can't"}
W = [w for w in W if not (w["src"] == "spoken" and w["w"] in ("end.", "Bye."))]
out, i = [], 0
while i < len(W):
    for k, v in MERGE.items():
        if tuple(x["w"] for x in W[i:i + len(k)]) == k and W[i]["src"] == "spoken":
            out.append({**W[i], "w": v, "b": W[i + len(k) - 1]["b"], "src": "merged"}); i += len(k); break
    else:
        out.append(W[i]); i += 1
W = out


def find(phrase, after=0.0):
    """(start of first word, end of last word) of the first match of phrase at or after `after` (cut time)."""
    p = [norm(x) for x in phrase.split()]
    ws = [norm(w["w"]) for w in W]
    for i in range(len(W) - len(p) + 1):
        if W[i]["a"] >= after - .01 and ws[i:i + len(p)] == p:
            return W[i]["a"], W[i + len(p) - 1]["b"]
    raise SystemExit(f"not found: {phrase!r} after {after}")


T = lambda x: round(x + INTRO, 3)
CUT_END = round(CUT_TOTAL, 2)
END = round(INTRO + CUT_END + OUTRO - .5, 2)            # end card starts .5 s before the cut ends (after "That's Tokel.")

# ---- section cards: the line about each failure, revealed word by word as he says it ----
def card(num, lead, line, until, early=False):
    a, _ = find(lead)
    s, e = find(line, a)
    if not early:                      # the lead-in line stays on camera; the card arrives just before its own line
        a = s - .55
    words = [w for w in W if s - .01 <= w["a"]][:len(line.split())]
    ws = [[w["w"], T(w["a"])] for w in words]
    # v8: the card holds until its last word has risen and been read (Rohit: "runs into trouble" was cut off by the wipe)
    return {"num": num, "in": T(a - .15), "out": round(max(T(until), ws[-1][1] + 1.65), 3), "words": ws}

cards = [
    card("01", "Let's start with the most common one", "An investor loses access to their wallet.", O(21.63), early=True),
    card("02", "Second.", "A court or a regulator orders assets to be frozen.", O(53.70), early=True),
    card("03", "And finally, the hardest one.", "The issuer behind the asset runs into trouble.", O(88.47), early=True),
]

# ---- pills: stacked short labels, each in on its word ----
def pills(items, out):
    return {"items": [[txt, T(find(at, after)[0])] for txt, at, after in items], "out": T(out)}

pill_groups_v2 = [
    pills([("The investor re-verifies", "re-verifies,", O(30)), ("The old wallet is frozen", "frozen", O(30)),
           ("Tokens recovered to a new, verified wallet", "recovered", O(30)), ("Every step recorded on-chain", "recorded", O(37))], O(43.3)),
    pills([("Freeze a full or partial balance", "freeze", O(58)), ("Move tokens under a legal order", "move", O(64))], O(67.4)),
    pills([("Multi-party approval", "multi-party", O(67)), ("Recorded on-chain the moment it happens", "recorded", O(70))], O(76.1)),
    pills([("Its own legal vehicle, separate from the issuer", "own", O(100)), ("Trading can be paused", "trading", O(106)),
           ("A live, exact register", "live,", O(111)), ("Recovery shared in proportion", "shared", O(111))], O(120.95)),
]

# ---- v3: product UI cutaways replace the text pills; every state change lands on his word ----
def at(phrase, after=0.0):
    return T(find(phrase, after)[0])

ui = [
    {"id": "recovery", "in": round(at("The investor re-verifies,") - .9, 3), "out": round(T(find("recorded on-chain.")[1]) + 1.0, 3),
     "cues": {"verify": at("re-verifies,"), "freeze": at("frozen,"), "recover": at("recovered"), "record": at("recorded")}},
    {"id": "legal", "in": round(at("Authorised agents") - .9, 3), "out": round(T(find("it happens.")[1]) + 1.0, 3),
     "cues": {"freeze": at("freeze"), "partial": at("partial"), "move": at("move tokens"), "approval": at("multi-party"),
              "record": at("recorded on-chain the moment")}},
    # v3.1: the issuer story as two short screens with Prashant on camera between (Rohit: 22 s was too long)
    {"id": "issuerA", "in": round(at("sit in its own legal vehicle,") - .9, 3), "out": round(T(find("inside information.")[1]) + .6, 3),
     "cues": {"vehicle": at("legal vehicle,"), "separate": at("separate"), "paused": at("Trading can be paused")}},
    {"id": "issuerB", "in": round(at("any recovery can be shared") - .9, 3), "out": round(T(find("each person holds.")[1]) + .6, 3),
     "cues": {"shared": at("shared"), "proportion": at("proportion")}},
]
pill_groups = []

# ---- statements: white in a navy box, the closing words in pale blue ----
def stmt(lines, hi, at, out, after=0):
    return {"lines": lines, "hi": hi, "in": T(find(at, after)[0] - .1), "out": T(out)}

statements = [
    stmt(["What happens", "when it doesn't."], "when it doesn't.", "what happens", O(13.5)),
    stmt(["Lost keys. Lost assets.", "Forever."], "Forever.", "Lost keys", O(24.9)),
    stmt(["Ownership follows", "the person,", "not the wallet."], "not the wallet.", "Ownership follows", O(47.2)),
    stmt(["Beyond the reach", "of the law?"], "of the law?", "People assume", O(57.9)),
    stmt(["On Tokel,", "it isn't."], "it isn't.", "On Tokel, it isn't", O(58.0)),
    stmt(["The law reaches a Tokel token", "the same way it reaches", "a bank account."], "a bank account.", "The law reaches", O(81.9)),
    stmt(["Investors aren't the last", "to know, or the last", "to be paid."], "to be paid.", "make sure investors", O(100.3)),
    stmt(["Every holder is known,", "and treated equally."], "and treated equally.", "every holder is known", O(128.4), O(123)),
]
# v8: a statement never lands on top of a section card; it waits for the card's wipe to clear
for _s in statements:
    for _c in cards:
        if _c["in"] < _s["in"] < _c["out"] + .05:
            _s["in"] = round(_c["out"] + .05, 3)
# "On Tokel, it isn't." replaces the question at once
statements[3]["out"] = round(statements[4]["in"] - .3, 3)
statements[4]["out"] = T(find("Authorised agents")[0] - .2)

# v3: statements hand over to the UI scenes (the wipe covers the change), and the legal scene clears before "The law reaches"
statements[4]["out"] = round(ui[1]["in"] + .4, 3)
statements[6]["out"] = round(ui[2]["in"] + .4, 3)
ui[1]["out"] = round(min(ui[1]["out"], statements[5]["in"] - .1), 3)

# v3: a statement never straddles a camera cut: it holds to the cut and leaves with the picture
_cuts = sorted(T(to_cut(c[0])) for c in json.load(open(HERE / "edl.json", encoding="utf8"))["cuts"] if to_cut(c[0]) is not None)
for _s in statements:
    nxt = [c for c in _cuts if c > _s["in"] + .3]
    if nxt and _s["out"] + .5 > nxt[0]:
        _s["out"] = round(nxt[0] - 1 / 30, 3); _s["hard"] = True     # holds through his last word, cuts out with the picture

# closing: the three words stack as he says them
close = {"items": [[x, T(find(at, O(129))[0])] for x, at in
                   [("Safely.", "safely,"), ("Predictably.", "predictably,"), ("In the open.", "in the open.")]],
         "out": T(find("That's Tokel.")[0] - .05)}

lower = {"in": round(max(T(.5), INTRO_V + .15), 3), "out": T(find("Anyone can show")[0] - .3), "name": "Prashant Hooda",
         "role": "Lead, Delivery at Antier & Tokel"}

# ---- captions: one sentence at a time, split into balanced lines of <= 44 chars, preferring breaks after commas ----
sents, cur = [], []
for w in W:
    cur.append(w)
    if w["w"][-1] in ".?!":
        sents.append(cur); cur = []
if cur:
    sents.append(cur)
MAXC = 44


def split(g):
    """Balanced split: minimise squared deviation from the mean line length, reward comma breaks, never orphan < 12 chars."""
    n = len(g); L = lambda i, j: len(" ".join(x["w"] for x in g[i:j]))
    total = L(0, n)
    if total <= MAXC:
        return [g]
    k = -(-total // MAXC); tgt = total / k
    best = {0: (0, [])}
    for j in range(1, n + 1):
        for i in range(j):
            if i in best and L(i, j) <= MAXC:
                c = best[i][0] + (L(i, j) - tgt) ** 2 + (400 if L(i, j) < 12 else 0) - (60 if g[j - 1]["w"][-1] == "," and j < n else 0)
                if j not in best or c < best[j][0]:
                    best[j] = (c, best[i][1] + [(i, j)])
    return [g[i:j] for i, j in best[n][1]]


caps = [c for sn in sents for c in split(sn)]
card_times = {t for c in cards for _, t in c["words"]}
captions = []
for i, g in enumerate(caps):
    a, b = T(g[0]["a"]), T(g[-1]["b"])
    nxt = T(caps[i + 1][0]["a"]) if i + 1 < len(caps) else b + .8
    b = min(nxt - .05, b + .7) if nxt - b < 1.2 else b + .35
    if a not in card_times:                                    # the card already shows these words
        captions.append([round(a, 3), round(b, 3), " ".join(x["w"] for x in g)])

# v3: never say it twice. A caption is dropped while a statement box (or the closing stack) shows the same words
boxes = [(x["in"], x["out"], " ".join(x["lines"])) for x in statements] +         [(close["items"][0][1] - .15, close["out"], " ".join(i[0] for i in close["items"]))]
def _w(s): return {norm(x) for x in s.split() if norm(x)}
kept = []
for c in captions:
    cw = _w(c[2])
    dup = any(c[1] > a + .2 and c[0] < b - .2 and len(cw & _w(txt)) / max(1, len(cw)) >= .5 for a, b, txt in boxes)
    if dup:
        print("dedupe:", c[2])
    else:
        kept.append(c)
captions = kept

json.dump({"INTRO": INTRO, "INTRO_V": INTRO_V, "END": END, "OUTRO_LEN": round(END - T(find("That's Tokel.")[1] + .35), 2), "CUT_END": CUT_END, "cards": cards, "pills": pill_groups, "ui": ui, "statements": statements,
           "close": close, "lower": lower, "captions": captions}, open(HERE / "film/timeline.json", "w", encoding="utf8"),
          indent=1, ensure_ascii=False)
for c in captions:
    print(f"{c[0]:7.2f}-{c[1]:7.2f} {len(c[2]):3} {c[2]}")
print("END", END, "cards", [(c["in"], c["out"]) for c in cards])
