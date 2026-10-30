"""Graphics + caption timeline, every beat anchored to a spoken word in work/cut_words.json (cut time).
Times written out are FILM time (cut time + INTRO).   -> film/timeline.json
Same rules as the approved Tokel film: cards hold until their last word has landed, statements never sit on a card
or straddle a camera cut, a caption never repeats a box, UI states change on his words.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
INTRO, OUTRO = 3.6, 6.0
INTRO_V = 3.6
W = json.load(open(HERE / "work/cut_words.json", encoding="utf8"))["words"]
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
# Whisper hallucinates short sign-offs at island ends ("Thank you for joining me.", "Cool."): drop near-zero-length words
# that are not in the script; and split the one fused word back into the script's two
# v10 (Rohit): the brand is written "Instanodes" (small n), as on instanodes.io
for w in W:
    w["w"] = w["w"].replace("InstaNodes", "Instanodes")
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
# v3 cut (medium.en on the denoised voice): a "Thanks." in a pause, "matrix." for "metrics", a stray "You" before "Next,"
W = [w for w in W if not (w["src"] == "spoken" and w["w"] == "Thanks.")]
# v6 (take 1053 in the first half): Whisper filled the pauses with stock phrases; none of them is in the script
HALLU = ("Thanks", "watching!", "Bye.", "For", "more", "information,", "please", "visit", "www", ".plastics", "-car", ".com", ".")
W = [w for w in W if not (w["src"] == "spoken" and w["w"] in HALLU)]
# v7: captions follow what he says, not the script, where he clearly said otherwise ("provisions a node")
for w in W:
    if w["src"] == "script<-a" and w["w"] == "the":
        w["w"] = "a"
W = [w for i, w in enumerate(W) if not (w["w"] == "You" and i + 1 < len(W) and W[i + 1]["w"] == "Next,")]
for w in W:
    if w["w"] == "matrix.":
        w["w"] = "metrics"
# Whisper splits/expands some words the script writes as one: merge them back (same speech, script spelling)
MERGE = {("One", "-Click"): "One-Click", ("trade", "-offs"): "trade-offs", ("I", "am"): "I am", ("x", "402."): "x402.",
         ("Agentic", "RPC."): "AgenticRPC.", ("Agentic", "RPC"): "AgenticRPC", ("Insta", "Nodes"): "Instanodes"}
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
end_ = lambda phrase, after=0.0: T(find(phrase, after)[1])
LAST = find("official website.")[1]
END = round(T(LAST) + OUTRO, 2)

# ---- his face, per shot (work/faces.py), in film time: graphics keep clear of it, the split crop centres on it ----
faces = [{"in": T(f["t0"]), "out": T(f["t1"]), "framing": f["framing"], "box": f["box"]}
         for f in json.load(open(HERE / "work/faces.json"))]
face_at = lambda t: next((f for f in faces if f["in"] <= t < f["out"]), faces[-1])
_cuts = [f["in"] for f in faces]
side_of = lambda box: "r" if (box[0] + box[2]) / 2 < 860 else "l"     # the open side of the frame
# v10 (Rohit: "the transition from the side angle to the main angle should be smooth"): every change between the side
# camera and the front camera dissolves over XF_D, centred on the cut (comp.py renders real handles from both cameras)
XF_D = .6
xfades = [b["in"] for a, b in zip(faces, faces[1:]) if (a["framing"] == "S") != (b["framing"] == "S")]

# ---- v2 structure (SAP "What is" grammar): full-frame Shivam carries the callouts, product moments are a 50/50 split
# with Shivam kept on screen in an inset, section cards are short flat headings. Nothing covers his face.
# section cards: a short heading taken from his line, hard cut in on the line, ~2.5 s
def card(num, text, hi, phrase, hold=3.0):
    a = at(phrase)
    return {"num": num, "text": text, "hi": hi, "in": round(a - .45, 3), "out": round(a - .45 + hold, 3)}   # the wipe lands on the line

cards = [
    card("01", "Companies usually have two options.", "two options.", "Companies usually have"),
    card("02", "We keep the trade-offs real and transparent.", "real and transparent.", "We keep the trade-offs"),
    card("03", "Agentic commerce for AI agents", "for AI agents", "Next, Instanodes is building"),
]

# split screens: the camera eases into a left inset and the product window rises on the right; each one is a beat of
# his explanation (at most ~12.5 s) with full-frame Shivam between them
SPLIT_T = .7
def split(start, end, pad_in=.35, pad_out=.45):
    return {"in": round(at(start) - pad_in, 3), "out": round(end_(end) + pad_out, 3)}

splits = [
    split("This is One-Click", "dedicated node endpoint"),
    split("You can pick the network", "10 minutes."),
    split("So Instanodes can only", "monitor your node."),
    split("Each network sets", "selecting the node."),
    split("AgenticRPC lets them", "called x402."),
]
for sp in splits:                          # a section card never meets a split mid-move
    for c in cards:
        if c["in"] - SPLIT_T < sp["out"] < c["in"] + SPLIT_T:
            sp["out"] = round(c["in"], 3); sp["hard_out"] = True

# the product window's content inside each split (one window changes scene on his word)
def scene(id_, a, b, cues):
    return {"id": id_, "in": round(a, 3), "out": round(b, 3), "cues": {k: at(v) for k, v in cues.items()}}

s1, s2, s3, s4, s5 = splits
_prov = at("After that,") - .25
ui = [
    scene("oneclick", s1["in"], _prov, {"pick": "pick the network", "period": "time period", "checkout": "checkout."}),
    scene("provision", _prov, s2["out"], {"provisions": "provisions", "url": "dedicated URL"}),
    scene("boundary", s3["in"], s3["out"], {"run": "run the validator", "monitor": "monitor your node."}),
    scene("rules", s4["in"], s4["out"], {"min": "minimum stake", "wait": "waiting period.", "show": "We show these"}),
    scene("x402", s5["in"], s5["out"], {"agents": "AgenticRPC lets them", "pay": "those payments", "crypto": "crypto,", "x402": "x402."}),
]

# ---- callouts: a solid ink box beside him, the key words in violet, on the open side of his face ----
def stmt(lines, hi, at_, out):
    return {"lines": lines, "hi": hi, "in": T(find(at_)[0] - .1), "out": round(out, 3)}

statements = [
    stmt(["Staking looks simple.", "Running a validator", "is not."], "is not.", "Staking looks simple", at("It must stay online,") - .25),
    stmt(["Build a DevOps team,", "or hand control", "to a custodian."], "to a custodian.", "Build a dedicated", at("We came up") - .2),
    stmt(["We came up", "with a third."], "with a third.", "We came up", at("Instanodes runs the validator") - .2),
    stmt(["Instanodes runs", "the validator.", "You keep your keys."], "You keep your keys.", "Instanodes runs the validator", s1["in"]),
    stmt(["You create the keys", "on your side."], "on your side.", "You create the keys", s3["in"]),
    stmt(["You are responsible for", "keeping your keys safe."], "keeping your keys safe.", "You are responsible", s4["in"]),
    stmt(["As AI agents do the real work,", "they will need to pay each other."], "they will need to pay each other.", "As AI agents", s5["in"]),
]
for _s in statements:
    for _c in cards:                       # never on top of a section card
        if _c["in"] < _s["in"] < _c["out"] + .05:
            _s["in"] = round(_c["out"] + .05, 3)
    for sp in splits:                      # waits for a split to leave; leaves as a split starts
        if sp["in"] <= _s["in"] < sp["out"] + .15:
            _s["in"] = round(sp["out"] + .15, 3)
        if _s["in"] < sp["in"] < _s["out"] + .35:
            _s["out"] = round(sp["in"] - .4, 3)
    nxt = [c for c in _cuts if c > _s["in"] + .3]    # never straddle a camera cut: hold to it, leave with the picture
    if nxt and _s["out"] + .5 > nxt[0]:
        if nxt[0] in xfades:               # v10: across a camera dissolve it fades out with the picture instead
            _s["out"] = round(nxt[0] - .3, 3)
        else:
            _s["out"] = round(nxt[0] - 1 / 30, 3); _s["hard"] = True
    _s["face"] = face_at(_s["in"] + .05)["box"]; _s["side"] = side_of(_s["face"])

# ---- the three musts stack as he says them (the engine's "close" box), following him across the cut to the side angle ----
close = {"items": [[x, at(a)] for x, a in [("Stay online.", "stay online,"), ("Stay up to date.", "up to date."),
                                           ("Never sign the same block twice.", "never sign")]],
         "hi": "Never sign the same block twice.", "out": T(find("takes part of your stake.")[1] + .4)}
close["moves"] = [{"t": f["in"], "face": f["box"], "side": side_of(f["box"])} for f in faces
                  if f["out"] > close["items"][0][1] - .2 and f["in"] < close["out"]]

lower = {"in": round(INTRO_V + .35, 3), "out": T(find("Staking looks")[0] - .3), "name": "Shivam Pandya",
         "role": "Product Manager, Instanodes"}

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
captions = []
for i, g in enumerate(caps):
    a, b = T(g[0]["a"]), T(g[-1]["b"])
    nxt = T(caps[i + 1][0]["a"]) if i + 1 < len(caps) else b + .8
    b = min(nxt - .05, b + .7) if nxt - b < 1.2 else b + .35
    captions.append([round(a, 3), round(b, 3), " ".join(x["w"] for x in g)])
# never say it twice: drop a caption while a box shows the same words
boxes = [(x["in"], x["out"], " ".join(x["lines"])) for x in statements] + [(c["in"], c["out"], c["text"]) for c in cards] + \
        [(close["items"][0][1] - .15, close["out"], "It must stay online. It must stay up to date. never sign the same block twice")]
_w = lambda s: {norm(x) for x in s.split() if norm(x)}
subs = [c[:] for c in captions]                               # v7: the .srt carries every spoken line
drop = [any(c[1] > a + .2 and c[0] < b - .2 and len(_w(c[2]) & _w(txt)) / max(1, len(_w(c[2]))) >= .5 for a, b, txt in boxes)
        for c in captions]
# v7: a fragment whose continuation went to a box would read cut off ("And most crucially, it must"): drop it too
for i in range(len(captions) - 1):
    if not drop[i] and drop[i + 1] and captions[i][2][-1] not in ".?!":
        drop[i] = True
for c, d in zip(captions, drop):
    if d:
        print("dedupe:", c[2])
captions = [c for c, d in zip(captions, drop) if not d]

json.dump({"INTRO": INTRO, "INTRO_V": INTRO_V, "END": END, "OUTRO_LEN": round(END - T(LAST + .35), 2), "CUT_END": CUT_END,
           "cards": cards, "pills": [], "ui": ui, "splits": splits, "SPLIT_T": SPLIT_T, "faces": faces, "statements": statements,
           "close": close, "lower": lower, "captions": captions, "subs": subs, "xfades": xfades, "XF_D": XF_D},
          open(HERE / "film/timeline.json", "w", encoding="utf8"), indent=1, ensure_ascii=False)
for c in captions:
    print(f"{c[0]:7.2f}-{c[1]:7.2f} {len(c[2]):3} {c[2]}")
print("END", END, "cards", [(c["in"], c["out"]) for c in cards])
print("splits", [(sp["in"], sp["out"], round(sp["out"] - sp["in"], 1)) for sp in splits])
print("ui", [(u["id"], u["in"], u["out"]) for u in ui])
print("statements", [(x["in"], x["out"], x["side"], x["lines"][0]) for x in statements])
print("xfades", xfades)
