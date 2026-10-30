"""Original music bed + designed sounds for the Tokel / Prashant video, timed from film/timeline.json.
Palette is the one Rohit approved for Abstraxn film 04 (v7): D minor modal pad, dark felt piano with no melody,
a soft analog pulse, sub weight on the big moments, un-pitched UI sounds. Under a voice it stays sparse: no snare,
no busy hats until the closing lift, and the pulse only through the three failure cases.
    python -I -X utf8 music/score.py  -> music/score.wav, music/sfx.wav (stereo 48 kHz)
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from pedalboard import Chorus, Compressor, HighpassFilter, LowpassFilter, Pedalboard, Reverb

HERE = Path(__file__).parent
sys.path.insert(0, str(Path.home() / "Abstraxn-YouTube/videos/04-overview/music"))   # VSCO samplers + place()
from score_lib import SR, midi, piano, place, vc, vla  # noqa: E402

TL = json.load(open(HERE.parent / "film/timeline.json", encoding="utf8"))
END = TL["END"]; INTRO = TL["INTRO"]
N = int((END + 1) * SR)
BPM = 90; BEAT = 60 / BPM; BAR = 4 * BEAT
rng = np.random.default_rng(7)


def st(m):
    return np.repeat(m[:, None], 2, 1).astype(np.float32)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def pulse(m, dur, bright=.4):
    n = int((dur + .05) * SR); t = np.arange(n) / SR; f = hz(m)
    saw = sum(2 * ((t * f * d + rng.random()) % 1) - 1 for d in (1.0, 1.006)) / 2
    x = st(saw.astype(np.float32))
    dark = LowpassFilter(240 + 260 * bright)(x, SR); pl = LowpassFilter(700 + 1600 * bright)(x, SR)
    e = np.minimum(1, t / .004) * np.exp(-t * 6)
    y = dark * e[:, None] + pl * (np.exp(-t * 32) * .55)[:, None] + st(np.sin(2 * np.pi * f * t) * .6 * e)
    y[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR))[:, None]
    return y * .5


def pad(notes, dur, cutoff=800, attack=1.4):
    n = int((dur + 1.5) * SR); t = np.arange(n) / SR; x = np.zeros((n, 2), np.float32)
    for m in notes:
        for i, d in enumerate(np.linspace(-.12, .12, 5)):
            x[:, i % 2] += 2 * ((t * hz(m) * 2 ** (d / 12) + rng.random()) % 1) - 1
    env = np.minimum(1, t / attack) * np.where(t < dur, 1, np.exp(-(t - dur) * 2.5))
    x *= env[:, None] / (5 * len(notes))
    a = LowpassFilter(cutoff * .6)(x, SR); b = LowpassFilter(cutoff * 1.4)(x, SR)
    lfo = (.5 + .5 * np.sin(2 * np.pi * t / 7.0 - np.pi / 2))[:, None]
    return (a * (1 - lfo) + b * lfo) * .5


def felt(m, gain=1.0):
    return LowpassFilter(1500)(piano.note(m), SR) * gain


def kick(v=1.0):
    n = int(.6 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(42 + 60 * np.exp(-t * 28)) / SR) * np.exp(-t * 6)
    return st(np.tanh(1.3 * x) * .7 * v)


def hat():
    n = int(.03 * SR); t = np.arange(n) / SR
    x = rng.standard_normal((n, 2)) * np.exp(-t * 120)[:, None]
    return Pedalboard([HighpassFilter(8000), LowpassFilter(13000)])(x.astype(np.float32), SR) * .16


def air(dur, lo=500, hi=3200):
    n = int(dur * SR); t = np.arange(n) / SR
    x = Pedalboard([HighpassFilter(lo), LowpassFilter(hi)])(rng.standard_normal((n, 2)).astype(np.float32), SR)
    return x * (np.sin(np.pi * t / dur) ** 2)[:, None] * .12


def boom(size=1.0):
    n = int(3.0 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(30 + 50 * np.exp(-t * 7)) / SR) * np.exp(-t * 1.7)
    x += .3 * np.sin(2 * np.pi * np.cumsum(60 + 70 * np.exp(-t * 9)) / SR) * np.exp(-t * 4)
    return st(np.tanh(1.1 * x)) * .8 * size


def swell(notes, dur):
    n = int((dur + 4) * SR); x = np.zeros((n, 2), np.float32)
    for m in notes:
        place(x, felt(m), 0.0, .6)
    w = Pedalboard([Reverb(room_size=1.0, damping=.5, wet_level=1.0, dry_level=0.0, width=1.0)])(x, SR)
    w = w[::-1][-int(dur * SR):].copy()
    return w * (np.linspace(0, 1, len(w)) ** 2.5)[:, None] * 1.3


# ---------------- harmony ----------------
# the failure cases: Dm9 | Bbmaj9 | Fmaj7/A | Csus2 ; the close lifts to Bbmaj9 | F/A | Csus | Fmaj9 (resolves major)
DARK = [("D2", ["D3", "A3", "E4", "F4", "C5"]), ("Bb1", ["Bb2", "F3", "C4", "D4", "A4"]),
        ("F2", ["A2", "F3", "C4", "E4", "A4"]), ("C2", ["C3", "G3", "D4", "G4", "D5"])]
LIFT = [("Bb1", ["Bb2", "F3", "C4", "D4", "A4"]), ("A1", ["A2", "F3", "C4", "E4", "A4"]),
        ("C2", ["C3", "G3", "D4", "F4", "C5"]), ("F1", ["F2", "C3", "G3", "A3", "E4"])]

cards = TL["cards"]; c1, c2, c3 = cards[0]["in"], cards[1]["in"], cards[2]["in"]
endIn = END - TL["OUTRO_LEN"]
SECT = [(INTRO, c1, 0, DARK), (c1, c2, 1, DARK), (c2, c3, 1, DARK), (c3, endIn, 2, LIFT)]

L = {k: np.zeros((N, 2), np.float32) for k in ("felt", "str", "pad", "pulse", "kick", "hat", "air", "fx")}
for a, b, e, prog in SECT:
    t0, bi = a, 0
    while t0 < b - .3:
        root, notes = prog[bi % 4]; root = midi(root); notes = [midi(n) for n in notes]
        dur = min(BAR, b - t0)
        place(L["pad"], pad(notes[1:4], dur, 650 + 300 * e, attack=1.6 if bi == 0 else .9), t0, 1.0)
        place(L["felt"], felt(notes[2], .45), t0 + .02, 1.0)
        if bi % 2 == 1 or e >= 1:
            place(L["felt"], felt(notes[4], .26), t0 + 2.5 * BEAT, 1.0)
        if e >= 2:
            place(L["str"], vc.note(root + 12), t0, .5, dur, rel=.9)
            place(L["str"], vla.note(notes[1]), t0 + .1, .28, dur, rel=.9)
        for k in range(4):
            tb = t0 + k * BEAT
            if tb >= b - .05:
                break
            if e >= 1:
                for h in range(2):
                    place(L["pulse"], pulse(root + 24, BEAT / 2 * .85, bright=.25 + .15 * e), tb + h * BEAT / 2, .8 if h == 0 else .55)
            if e >= 2:
                if k in (0, 2):
                    place(L["kick"], kick(1.0 if k == 0 else .7), tb)
                place(L["hat"], hat(), tb + BEAT / 2, .8)
        t0 += BAR; bi += 1
    place(L["air"], air(b - a), a, 1.0)

# ---- hits ----
FX = L["fx"]
# intro: reverse piano swell lands with the logo slices, sub boom, low chord rings under the title
sw = swell([midi(n) for n in ("D3", "A3", "F4")], 1.1); place(FX, sw, max(0, .48 - len(sw) / SR), .9)
place(FX, boom(.75), .48)
for n in ("D2", "A2", "F3", "E4"):
    place(L["felt"], felt(midi(n), .55), .5, 1.0)
place(FX, pad([midi("D2"), midi("A2")], INTRO - .6, 500, attack=.3), .4, .9)
# each section card: swell into it, soft boom on the sweep
for c in cards:
    sw = swell([midi(n) for n in ("D3", "A3", "E4")], 1.3); place(FX, sw, c["in"] + .1 - len(sw) / SR, .75)
    place(FX, boom(.55), c["in"] + .1)
# end card: the lift resolves on F major
sw = swell([midi(n) for n in ("F3", "C4", "A4")], 1.6); place(FX, sw, endIn + .1 - len(sw) / SR, .9)
place(FX, boom(.8), endIn + .1)
for n in ("F2", "C3", "A3", "E4", "G4"):
    place(L["felt"], felt(midi(n), .6), endIn + .12, 1.0)
place(FX, pad([midi(n) for n in ("F2", "C3", "A3", "E4")], END - endIn - 1.2, 600, attack=.4), endIn + .1, 1.0)

# ---- mix ----
ke = np.convolve(np.abs(L["kick"][:, 0]), np.ones(int(.09 * SR)) / int(.09 * SR), mode="same")
duck = 1 - .4 * np.clip(ke / max(ke.max(), 1e-6) * 2.5, 0, 1)
L["pulse"] *= duck[:, None]; L["pad"] *= duck[:, None]
bus = {
    "felt": Pedalboard([HighpassFilter(70), Reverb(room_size=.85, damping=.6, wet_level=.42, dry_level=.65)]),
    "str": Pedalboard([HighpassFilter(50), LowpassFilter(4000), Reverb(room_size=.85, damping=.6, wet_level=.35, dry_level=.75)]),
    "pad": Pedalboard([Chorus(rate_hz=.3, depth=.25, mix=.35), Reverb(room_size=.9, damping=.7, wet_level=.4, dry_level=.65)]),
    "pulse": Pedalboard([HighpassFilter(35), Compressor(-20, 3, attack_ms=5, release_ms=80)]),
    "kick": Pedalboard([Compressor(-14, 3)]), "hat": Pedalboard([Reverb(room_size=.4, wet_level=.15)]),
    "air": Pedalboard([]), "fx": Pedalboard([]),
}
GAIN = {"felt": .8, "str": .55, "pad": .85, "pulse": .7, "kick": .6, "hat": 1.2, "air": .6, "fx": .7}
mix = np.zeros((N, 2), np.float32)
for k, x in L.items():
    y = bus[k](x, SR) * GAIN[k]
    if os.environ.get("STEMS"):
        r = lambda a, b: 20 * np.log10(np.sqrt((y[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
        print(f"{k:6} intro {r(0, 3.5):6.1f}  e0 {r(8, 16):6.1f}  e1 {r(30, 45):6.1f}  lift {r(c3 + 1, endIn):6.1f}  end {r(endIn, END):6.1f}")
    mix += y
mix = Pedalboard([Compressor(-16, 1.8, attack_ms=25, release_ms=250)])(mix, SR)
f = int(2.0 * SR); e = int(END * SR); mix[e - f:e] *= np.linspace(1, 0, f)[:, None] ** 1.5; mix = mix[:e]
mix /= max(np.abs(mix).max(), 1e-6) / .89
sf.write(HERE / "score.wav", mix, SR)
print("wrote score.wav", round(len(mix) / SR, 2), "s")

# ---------------- sound design for the graphics ----------------
out = np.zeros((e, 2), np.float32)
ROOM = Pedalboard([Reverb(room_size=.45, damping=.7, wet_level=.18, dry_level=.9, width=1.0)])


def db(x):
    return 10 ** (x / 20)


def put(x, t, g, pan=0.0):
    place(out, (x * db(g) * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)).astype(np.float32), max(0, t))


def noise(dur, hp, lp):
    return Pedalboard([HighpassFilter(hp), LowpassFilter(lp)])(rng.standard_normal((int(dur * SR), 2)).astype(np.float32), SR)


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * d)


def body(f0, f1, dur, decay):
    n = int(dur * SR); t = np.arange(n) / SR
    return st(np.sin(2 * np.pi * np.cumsum(f0 * (f1 / f0) ** (t / dur)) / SR) * env(n, .001, decay))


def appear(dur=.24):
    n = int(dur * SR); t = np.arange(n) / SR
    return ROOM(noise(dur, 600, 3000) * st(np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5 * np.exp(-t * 4)) * .5, SR)


def tap():
    n = int(.06 * SR)
    return ROOM(noise(.06, 900, 3600) * st(env(n, .0004, 180)) * .5 + body(230, 160, .06, 70) * .5, SR)


def whoosh(dur=.55, lo=150, hi=3600):
    n = int(dur * SR); t = np.arange(n) / SR; k = t / dur
    x = rng.standard_normal((n, 2)).astype(np.float32); y = np.zeros_like(x)
    for i in range(0, n, 1200):
        y[i:i + 1200] = Pedalboard([HighpassFilter(lo), LowpassFilter(lo + 300 + (hi - lo) * np.sin(np.pi * k[i]) ** 1.5)])(x[i:i + 1200], SR)
    pan = np.stack([1 - .35 * k, .65 + .35 * k], 1)
    return Pedalboard([Reverb(room_size=.7, damping=.7, wet_level=.3, dry_level=.8)])((y * (np.sin(np.pi * k) ** 2)[:, None] * pan).astype(np.float32), SR) * .7


def thump(f=60, size=1.0):
    x = body(f * 2, f, .5, 7) * .9
    x[:int(.015 * SR)] += noise(.015, 300, 2500)[:int(.015 * SR)] * .25
    return x * size


# v3 (Rohit: the "ffss" whooshes were irritating): no noise sweeps at all. Transitions get a soft, pitchless low
# bloom; UI state changes get a muted felt tick (body only, no hiss); confirmations a low, short weight.
def bloom(dur=1.1, f=52):
    n = int(dur * SR); t = np.arange(n) / SR
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    x = np.sin(2 * np.pi * f * t) * .8 + np.sin(2 * np.pi * f * 2 * t) * .25
    return Pedalboard([LowpassFilter(400), Reverb(room_size=.6, damping=.8, wet_level=.25, dry_level=.9)])(st(x * e), SR)


def tick():
    return body(260, 190, .05, 90) * .6


def weight():
    return body(120, 80, .3, 12) * .7


# ---------- v7: every sound sits on an action in film/index.src.html ----------
def click():                                                  # a mouse click: a bright tick over a short low thock
    x = body(320, 210, .05, 80) * .6; h = body(1900, 1500, .025, 260) * .5
    x[:len(h)] += h
    return x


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
put(bloom(.8, 58), 1.42, -25)                                 # v9: the white circle opens out of the mark
put(tick(), 1.98, -23); put(click() * .6, 2.0, -27)
put(tick(), 2.42, -27); put(weight(), 2.82, -27)
put(bloom(.9), I - .55, -27)                                  # the lockup dissolves to camera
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
        for t in (max(cu["agents"], u["in"] + 1.0), cu["pay"], cu["crypto"], cu["x402"] - .2):   # the rings in life()
            put(tick(), t + .05, -27)
        put(weight(), cu["x402"] + .2, -29)
# end card (renderEnd, v8): tiles cover the camera, Antier wipes on, the divider, InstaNodes, the line, the rule, the CTA
put(bloom(1.6, 46), endIn, -23)
put(tick(), endIn + .57, -26); put(tick(), endIn + .82, -29); put(tick(), endIn + .97, -26)
put(weight(), endIn + 1.15, -26)
put(tick(), endIn + 1.32, -29); put(tick(), endIn + 1.72, -28); put(tick(), endIn + 1.87, -29)
sf.write(HERE / "sfx.wav", out, SR)
print("wrote sfx.wav")
