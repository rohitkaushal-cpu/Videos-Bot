"""Graphics + caption timeline, every beat anchored to a spoken word in work/cut_words.json (cut time).
Times written out are FILM time (cut time + INTRO).   -> film/timeline.json
Same rules as the approved Tokel film: cards hold until their last word has landed, statements never sit on a card
or straddle a camera cut, a caption never repeats a box, UI states change on his words.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
INTRO, OUTRO = 3.3, 7.0
INTRO_V = 4.0
W = json.load(open(HERE / "work/cut_words.json", encoding="utf8"))["words"]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
# Whisper hallucinates short sign-offs at island ends ("Thank you for joining me.", "Cool."): drop near-zero-length words
# that are not in the script; and split the one fused word back into the script's two
W = [w for w in W if not (w["src"] == "spoken" and w["b"] - w["a"] < .12)]
W = [w for w in W if not (w["src"] == "spoken" and w["w"] in ("Okay.", "Thank", "you", "for", "joining", "me.", "time.", "tricks.", "Cool."))]
_fix = []
for w in W:
    if w["w"] == "AgenticCommerce":
        m = round((w["a"] + w["b"]) / 2, 3)
        _fix += [{**w, "w": "agentic", "b": m}, {**w, "w": "commerce", "a": m}]
    else:
        _fix.append(w)
W = _fix
# Whisper splits/expands some words the script writes as one: merge them back (same speech, script spelling)
MERGE = {("One", "-Click"): "One-Click", ("trade", "-offs"): "trade-offs", ("I", "am"): "I am", ("x", "402."): "x402.",
         ("Agentic", "RPC."): "AgenticRPC.", ("Agentic", "RPC"): "AgenticRPC", ("Insta", "Nodes"): "InstaNodes"}
out, i = [], 0
while i < len(W):
    for k, v in MERGE.items():
        if tuple(x["w"] for x in W[i:i + len(k)]) == k and W[i]["src"] == "spoken":
            out.append({**W[i], "w": v, "b": W[i + len(k) - 1]["b"], "src": "merged"}); i += len(k); break
    else:
        out.append(W[i]); i += 1
W = out
CUT_TOTAL = json.load(open(HERE / "work/plan.json"))
CUT_END = round(sum(s["n"] for s in CUT_TOTAL) / 30, 3)


def find(phrase, after=0.0):
    """(start of first word, end of last word) of the first match of phrase at or after `after` (cut time)."""
    p = [norm(x) for x in phrase.split()]
    ws = [norm(w["w"]) for w in W]
    for i in range(len(W) - len(p) + 1):
        if W[i]["a"] >= after - .01 and ws[i:i + len(p)] == p:
            return W[i]["a"], W[i + len(p) - 1]["b"]
    raise SystemExit(f"not found: {phrase!r} after {after}")


T = lambda x: round(x + INTRO, 3)
at = lambda phrase, after=0.0: T(find(phrase, after)[0])
LAST = find("official website.")[1]
END = round(T(LAST) + OUTRO, 2)

# ---- section cards: the line, revealed word by word as he says it; holds until the last word has been read ----
def card(num, line):
    s, e = find(line)
    words = [w for w in W if s - .01 <= w["a"]][:len(line.split())]
    ws = [[w["w"], T(w["a"])] for w in words]
    return {"num": num, "in": T(s - .7), "out": round(ws[-1][1] + 1.65, 3), "words": ws}

cards = [
    card("01", "Companies usually have two options."),
    card("02", "We keep the trade-offs real and transparent."),
    card("03", "Next, InstaNodes is building agentic commerce for AI agents using our AgenticRPC."),
]

# ---- product UI cutaways: every state change lands on his word ----
def scene(id_, start, end, cues, pad_in=.9, pad_out=.8):
    return {"id": id_, "in": round(at(start) - pad_in, 3), "out": round(T(find(end)[1]) + pad_out, 3),
            "cues": {k: at(v) for k, v in cues.items()}}

ui = [
    scene("oneclick", "This is the One-Click", "proceed to checkout.",
          {"pick": "pick the network", "period": "time period", "checkout": "checkout."}),
    scene("provision", "After that,", "10 minutes.", {"provisions": "provisions", "url": "dedicated URL"}),
    scene("boundary", "You create the keys", "monitor your node.",
          {"keys": "create the keys", "sign": "on your side", "stake": "stake on", "run": "run the validator", "monitor": "monitor"}),
    scene("rules", "You are responsible", "selecting the node.",
          {"safe": "keys safe.", "min": "minimum stake", "wait": "waiting period."}),
    scene("x402", "As AI agents", "called x402.", {"agents": "real work,", "pay": "pay each other", "crypto": "crypto,", "x402": "x402."}),
]

# chained scenes: a scene that starts while (or just after) the previous one is up wipes in over it, and the one
# underneath leaves only once covered; a section card (drawn above the scenes) covers the scene it interrupts
for prev, nxt in zip(ui, ui[1:]):
    if nxt["in"] < prev["out"] + 1.2:
        prev["out"] = round(nxt["in"] + .9, 3)
for u in ui:
    for c in cards:
        if c["in"] < u["out"] and u["in"] < c["in"]:
            u["out"] = round(c["in"] + .9, 3)

# ---- statements: white on ink, the closing words in pale violet ----
def stmt(lines, hi, at_, out):
    return {"lines": lines, "hi": hi, "in": T(find(at_)[0] - .1), "out": T(out)}

statements = [
    stmt(["Staking looks simple.", "Running a validator", "is not."], "is not.", "Staking looks simple", find("It must stay online,")[0] - .25),
    stmt(["Build a DevOps team,", "or hand control", "to a custodian."], "to a custodian.", "Build a dedicated", find("We came up")[0] - .2),
    stmt(["We came up", "with a third."], "with a third.", "We came up", find("InstaNodes runs the validator")[0] - .2),
    stmt(["InstaNodes runs the validator.", "You keep your keys."], "You keep your keys.", "InstaNodes runs the validator", find("This is the One-Click")[0] - .3),
]
for _s in statements:                      # never on top of a section card
    for _c in cards:
        if _c["in"] < _s["in"] < _c["out"] + .05:
            _s["in"] = round(_c["out"] + .05, 3)
    for _u in ui:                          # hand over to a UI scene under its wipe
        if _s["in"] < _u["in"] < _s["out"]:
            _s["out"] = round(_u["in"] + .4, 3)

# never straddle a camera cut: hold to the cut and leave with the picture
_plan = json.load(open(HERE / "work/plan.json"))
_cuts, _t = [], 0
for s in _plan:
    _cuts.append(T(_t / 30)); _t += s["n"]
for _s in statements:
    nxt = [c for c in _cuts if c > _s["in"] + .3]
    if nxt and _s["out"] + .5 > nxt[0]:
        _s["out"] = round(nxt[0] - 1 / 30, 3); _s["hard"] = True

# on the side angle he sits left of frame: the statement moves to the right side
_starts, _t = [], 0
for sh in _plan:
    _starts.append((T(_t / 30), sh["framing"])); _t += sh["n"]
for _s in statements:
    fr = [f for t0, f in _starts if t0 <= _s["in"] + .05][-1]
    if fr == "S":
        _s["side"] = "r"

# ---- the three musts stack as he says them (the engine's "close" box) ----
close = {"items": [[x, at(a)] for x, a in [("Stay online.", "stay online,"), ("Stay up to date.", "up to date."),
                                           ("Never sign the same block twice.", "never sign")]],
         "hi": "Never sign the same block twice.", "out": T(find("takes part of your stake.")[1] + .4)}

lower = {"in": round(INTRO_V + .15, 3), "out": T(find("Staking looks")[0] - .3), "name": "Shivam Pandya",
         "role": "Product Manager, InstaNodes"}

# ---- captions: one sentence at a time, balanced lines of <= 42 chars, preferring breaks after commas ----
sents, cur = [], []
for w in W:
    cur.append(w)
    if w["w"][-1] in ".?!" or w["w"] == "twice,":       # "or the network takes part of your stake." reads as its own line
        sents.append(cur); cur = []
if cur:
    sents.append(cur)
MAXC = 42


def split(g):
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
# never say it twice: drop a caption while a box shows the same words
boxes = [(x["in"], x["out"], " ".join(x["lines"])) for x in statements] + \
        [(close["items"][0][1] - .15, close["out"], "It must stay online. It must stay up to date. never sign the same block twice")]
_w = lambda s: {norm(x) for x in s.split() if norm(x)}
kept = []
for c in captions:
    cw = _w(c[2])
    if any(c[1] > a + .2 and c[0] < b - .2 and len(cw & _w(txt)) / max(1, len(cw)) >= .5 for a, b, txt in boxes):
        print("dedupe:", c[2])
    else:
        kept.append(c)
captions = kept

json.dump({"INTRO": INTRO, "INTRO_V": INTRO_V, "END": END, "OUTRO_LEN": round(END - T(LAST + .35), 2), "CUT_END": CUT_END,
           "cards": cards, "pills": [], "ui": ui, "statements": statements, "close": close, "lower": lower, "captions": captions},
          open(HERE / "film/timeline.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
for c in captions:
    print(f"{c[0]:7.2f}-{c[1]:7.2f} {len(c[2]):3} {c[2]}")
print("END", END, "cards", [(c["in"], c["out"]) for c in cards], "ui", [(u["id"], u["in"], u["out"]) for u in ui])
