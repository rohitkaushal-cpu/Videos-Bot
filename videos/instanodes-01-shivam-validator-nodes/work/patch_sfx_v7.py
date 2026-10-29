"""One-off: v7 sound design (Rohit: "take care the animation sounds work according to the actions"). sfx.wav had not been
regenerated since v4, so every sound sat on old timings. The events below mirror the animation times in film/index.src.html
(renderIntro, renderEnd, life(), stepState) so each sound lands on what you see. Still no noise whooshes (his v3 ruling)."""
from pathlib import Path
p = Path("music/score.py"); s = p.read_text(encoding="utf8")
i = s.index('put(bloom(1.4, 48), .2, -22)'); j = s.index('sf.write(HERE / "sfx.wav", out, SR)')
s = s[:i] + r'''# ---------- v7: every sound sits on an action in film/index.src.html ----------
def click():                                                  # a mouse click: a bright tick over a short low thock
    return body(1900, 1500, .025, 260) * .5 + body(320, 210, .05, 80) * .6


def chime(f=587.3):                                           # soft felt mallet (D, the score's key) for the circle
    n = int(.9 * SR); t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * f * 2.01 * t)) * env(n, .004, 5.5)
    return ROOM(st(x) * .5, SR)


def cascade(t0, dur, n=14, g=-34, f0=300, f1=420):            # tiles growing / falling: quiet felt ticks spread in time
    for k in range(n):
        q = k / max(1, n - 1); f = f0 + (f1 - f0) * q
        put(body(f, f * .72, .045, 95) * .55, t0 + dur * q + rng.uniform(-.012, .012), g + rng.uniform(-2, 1), pan=-.6 + 1.2 * q)


I = INTRO
# opening (renderIntro): the big square lands, the second meets it, the circle fills, the field breaks, the mark lands,
# InstaNodes wipes on, the lockup settles, the tile cut to camera
put(bloom(1.0, 46), 0, -24); put(weight(), .78, -24)
put(tick(), 1.08, -24); put(weight(), 1.1, -29)
put(chime(), 1.08, -27)
cascade(1.47, .5, 16, -33, 280, 380)
put(tick(), 1.98, -23); put(click() * .6, 2.0, -27)
put(tick(), 2.42, -27); put(weight(), 2.82, -27)
cascade(I - .65, .36, 12, -32, 330, 430); cascade(I - .3, .3, 10, -34, 430, 330)
put(bloom(.9), I - .45, -27)
# lower third, statements, the close stack, cards, splits
L3 = TL["lower"]; put(tick(), L3["in"] + .05, -27)
for s_ in TL["statements"]:
    put(tick(), s_["in"] + .05, -28)
for _, t in TL["close"]["items"]:
    put(tick(), t - .05, -28)
for c in cards:
    put(bloom(1.1), c["in"] - .05, -24); put(tick(), c["in"] + .55, -27)
for sp in TL["splits"]:
    put(bloom(1.0), sp["in"] - .1, -25)
    if not sp.get("hard_out"):
        put(bloom(.9, 44), sp["out"] - TL["SPLIT_T"] - .1, -28)
# UI (life() and the scene renderers): clicks where the cursor presses, ticks where a ring or a step lands
for u in TL["ui"]:
    cu, uid = u["cues"], u["id"]
    if uid == "oneclick":
        put(click(), cu["pick"] + .1, -23); put(click(), cu["period"] + .1, -23); put(click(), cu["checkout"], -22)
        put(weight(), cu["checkout"] + .35, -28)
    elif uid == "provision":
        for t in (u["in"] + .9, cu["provisions"], cu["url"]):            # each provisioning step ticks
            put(tick(), t + .05, -26)
        put(click(), cu["url"] + 1.65, -23)                               # Copy
    elif uid == "boundary":
        put(tick(), cu["run"], -27); put(tick(), cu["monitor"], -27)
    elif uid == "rules":
        put(tick(), cu["min"], -28); put(tick(), cu["wait"], -28); put(tick(), cu["show"] + .3, -27)
    elif uid == "x402":
        for k in ("agents", "pay", "crypto", "x402"):
            put(tick(), cu[k] + .05, -27)
        put(weight(), cu["x402"] + .2, -29)
# end card (renderEnd): tiles cover the camera, the left columns fall away, the logo, the statement, the URL button
cascade(endIn, .46, 14, -32, 320, 440); cascade(endIn + .5, .5, 12, -34, 440, 320)
put(bloom(1.6, 46), endIn, -23)
put(tick(), endIn + .9, -28); put(tick(), endIn + 1.05, -27); put(tick(), endIn + 1.17, -28)
put(click() * .7, endIn + 1.65, -25); put(weight(), endIn + 2.2, -26)
''' + s[j:]
p.write_text(s, encoding="utf8")
print("patched")
