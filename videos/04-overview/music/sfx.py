"""Sound design for film 04 (v7), timed to the engine's own p(t, a, b) windows in film/index.src.html.

v6 was rejected as childish: pitched bubble pops, glockenspiel chimes, marimba, harp runs. v7 is the premium-product
grammar: almost nothing is pitched. UI events get muted, low-mid taps and soft air; confirmations get weight (a low
thump + a breath of high air), not a melody; camera moves get dark whooshes; only the logo gets a tone.
Fewer sounds than v6: groups of cards share one gesture instead of one sound each.
    python -I -X utf8 sfx.py  -> sfx.wav (stereo 48 kHz)
"""
import os
import sys

import numpy as np
import soundfile as sf
from pedalboard import HighpassFilter, LowpassFilter, Pedalboard, Reverb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I drops the script dir
import score_lib as S  # noqa: E402

SR, END = S.SR, S.END
N = int(END * SR)
rng = np.random.default_rng(31)
out = np.zeros((N, 2), np.float32)
ROOM = Pedalboard([Reverb(room_size=.45, damping=.7, wet_level=.18, dry_level=.9, width=1.0)])


def db(x):
    return 10 ** (x / 20)


def put(x, t, gain_db, pan=0.0):
    x = x * db(gain_db) * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)
    S.place(out, x.astype(np.float32), S.FILM(t))       # cue times are engine time


def st(m):
    return np.repeat(m[:, None], 2, 1).astype(np.float32)


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * d)


def noise(dur, hp, lp):
    return Pedalboard([HighpassFilter(hp), LowpassFilter(lp)])(rng.standard_normal((int(dur * SR), 2)).astype(np.float32), SR)


def body(f0, f1, dur, decay):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = f0 * (f1 / f0) ** (t / dur)
    return st(np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, .001, decay))


# ---- kit: muted, un-pitched, weighty ----
def tap():                          # UI tap: soft felt-tip "tk", low-mid, no ring
    n = int(.06 * SR)
    x = noise(.06, 900, 3800) * st(env(n, .0004, 180)) * .5
    x += body(240, 170, .06, 70) * .5
    return ROOM(x, SR)


def press():                        # button press: a slightly heavier tap with a low "thock"
    n = int(.12 * SR)
    x = noise(.12, 700, 3200) * st(env(n, .0004, 150)) * .45
    x += body(150, 95, .12, 38) * .5
    return ROOM(x, SR)


def appear(dur=.22):                # card / panel appears: a short breath that settles, no pitch
    n = int(dur * SR); t = np.arange(n) / SR
    e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5 * np.exp(-t * 4)
    x = noise(dur, 600, 3000) * st(e) * .5
    return ROOM(x, SR)


def confirm():                      # success: low weight + a soft rush of high air (felt, not heard as a tune)
    x = body(110, 82, .5, 9) * .45
    n = int(.9 * SR); t = np.arange(n) / SR
    a = noise(.9, 5000, 11000) * st(np.minimum(1, t / .05) * np.exp(-t * 5)) * .28
    y = np.zeros((n, 2), np.float32); y[:len(x)] += x; y += a
    return Pedalboard([Reverb(room_size=.75, damping=.6, wet_level=.3, dry_level=.85)])(y, SR)


def whoosh(dur=.7, lo=150, hi=3800):        # camera move: dark, wide air
    n = int(dur * SR); t = np.arange(n) / SR; k = t / dur
    x = rng.standard_normal((n, 2)).astype(np.float32); y = np.zeros_like(x)
    for i in range(0, n, 1200):
        c = lo + 300 + (hi - lo) * np.sin(np.pi * k[i]) ** 1.5
        y[i:i + 1200] = Pedalboard([HighpassFilter(lo), LowpassFilter(c)])(x[i:i + 1200], SR)
    e = np.sin(np.pi * k) ** 2
    pan = np.stack([1 - .35 * k, .65 + .35 * k], 1)
    return Pedalboard([Reverb(room_size=.7, damping=.7, wet_level=.3, dry_level=.8)])((y * e[:, None] * pan).astype(np.float32), SR) * .7


def thump(f=60, size=1.0):          # seal / gate / stamp: weight you feel
    x = body(f * 2, f, .5, 7) * .9
    x[:int(.015 * SR)] += noise(.015, 300, 2500)[:int(.015 * SR)] * .25
    return x * size


def keys(t0, t1, rate=14, gain=-22):  # typing: soft, dark keyboard
    t = t0
    while t < t1:
        n = int(.022 * SR)
        k = noise(.022, 900 + rng.random() * 600, 3500) * st(env(n, .0003, 260)) * (.4 + .3 * rng.random())
        k += body(180 + 40 * rng.random(), 140, .022, 120) * .25
        put(k, t, gain, pan=rng.uniform(-.15, .15))
        t += 1 / rate * (.6 + .8 * rng.random())


def scan(dur=.85):                  # Face ID: a slow rising breath of air
    n = int(dur * SR); t = np.arange(n) / SR; k = t / dur
    x = rng.standard_normal((n, 2)).astype(np.float32); y = np.zeros_like(x)
    for i in range(0, n, 1200):
        y[i:i + 1200] = Pedalboard([HighpassFilter(1500 + 3000 * k[i]), LowpassFilter(4000 + 6000 * k[i])])(x[i:i + 1200], SR)
    return ROOM(y * (np.sin(np.pi * k) ** 2)[:, None] * .3, SR)


def line(dur=.35):                  # connector draws: a faint filtered stroke
    n = int(dur * SR); t = np.arange(n) / SR; k = t / dur
    x = rng.standard_normal((n, 2)).astype(np.float32); y = np.zeros_like(x)
    for i in range(0, n, 600):
        y[i:i + 600] = Pedalboard([HighpassFilter(800 + 1200 * k[i]), LowpassFilter(2000 + 2500 * k[i])])(x[i:i + 600], SR)
    return y * (np.sin(np.pi * k) ** 1.5)[:, None] * .35


def deny():                         # policy hold: two low, muffled pulses, then the filter closes
    n = int(1.2 * SR); y = np.zeros((n, 2), np.float32)
    for d in (0, .2):
        x = body(70, 55, .35, 10) * .9; a = int(d * SR); y[a:a + len(x)] += x
    y += noise(1.2, 100, 600) * st(env(n, .01, 3)) * .15
    return y


def slide(dur=.5):                  # receipt slides in: paper-soft air
    n = int(dur * SR); t = np.arange(n) / SR
    return noise(dur, 500, 2800) * st(np.sin(np.pi * t / dur) * np.exp(-t * 3)) * .4


def downlifter(dur=1.1):
    n = int(dur * SR); t = np.arange(n) / SR; k = t / dur
    x = rng.standard_normal((n, 2)).astype(np.float32); y = np.zeros_like(x)
    for i in range(0, n, 2400):
        y[i:i + 2400] = Pedalboard([HighpassFilter(120), LowpassFilter(4500 - 4000 * k[i])])(x[i:i + 2400], SR)
    return y * ((1 - k) ** 1.5)[:, None] * .4


# ---- cue sheet (seconds = the engine's p(t, a, b) windows; offsets fixed by the v6 QA sync pass) ----
put(whoosh(1.4, 200, 2500), .6, -26)                              # 0-3 tiles field breathes in
put(whoosh(.6), 2.75, -20)                                         # 3.0 cut to the dots
put(appear(.35), 3.05, -20)                                        # the mark appears
put(whoosh(.9, 120, 3500), 5.15, -17)                              # 5.95 into the dashboard (score boom lands the cut)
put(appear(), 6.3, -20)                                            # agent name
put(press(), 7.12, -24)                                            # Create agent
put(scan(.85), 7.45, -16)                                          # Face ID ring draws
put(confirm(), 8.6, -23)                                           # Ready
put(whoosh(.5, 300, 2500), 10.05, -28)                             # card grows
put(tap(), 10.45, -20)                                             # ID row
put(thump(60, .9), 10.85, -23)                                     # verified badge stamps
put(whoosh(.7), 15.45, -20)                                        # 15.95 composer
keys(16.3, 18.4)
put(press(), 18.6, -24); put(whoosh(.35, 600, 4000), 18.62, -26)  # send
put(appear(), 19.2, -19)                                           # read-back
put(appear(.6), 19.35, -17)                                        # six rule cards: one gesture for the group
put(tap(), 20.0, -21)                                              # seal button appears
put(press(), 20.6, -24)                                            # Confirm
put(whoosh(.55, 300, 3000), 20.75, -22)                            # rules fold into the mandate
put(thump(55), 21.1, -25); put(confirm(), 21.12, -28)             # mandate sealed
put(whoosh(.6), 21.6, -20)                                         # 22.0 discovery
keys(22.3, 23.1, 13)
put(appear(.5), 23.0, -18)                                         # result tiles
put(press(), 24.25, -24)                                           # pick
put(whoosh(.6, 150, 3800), 25.5, -18)                              # 26.0 node flow
for i in range(6):
    put(tap(), 25.98 + i * .44, -20)
    if i < 5:
        put(line(.35), 25.98 + (i + 1) * .44 - .3, -20)
put(confirm(), 28.2, -21)                                          # flow complete
put(whoosh(.5, 300, 3000), 28.6, -21)                              # 29.0 pills
put(appear(), 29.0, -18, -.2); put(appear(), 30.3, -18, .2)
put(whoosh(.6, 150, 3800), 31.5, -18)                              # 32.0 node flow
for i in range(5):
    put(tap(), 31.98 + i * .78, -20)
    if i < 4:
        put(line(.35), 31.98 + (i + 1) * .78 - .3, -20)
put(confirm(), 35.15, -24)                                         # confirmed
put(whoosh(.7, 150, 3500), 36.5, -19)                              # 37.0 phone
put(press(), 38.7, -24); put(confirm(), 38.9, -22)                 # approve on device
put(whoosh(.6), 39.55, -20)                                        # 40.0 decision log
for i in range(6):
    put(tap(), 40.2 + i * .3, -23)
put(deny(), 42.4, -21)                                             # HELD
put(slide(.55), 42.9, -20)                                         # receipt
put(appear(.18), 43.7, -27)                                              # verified tick (quiet: it lands in the hold)
put(whoosh(.9, 400, 6000), 45.1, -20)                              # light sweep
put(whoosh(1.3, 100, 2500), 45.35, -19)                            # the mark flies in
put(whoosh(.7, 100, 4500), 47.45, -16)                             # 48.0 zoom-through (score riser + boom)
put(appear(), 48.45, -18); put(appear(), 48.65, -18)               # stack layers lA, lS
put(line(.9), 49.7, -12)                                           # the dot drops through
put(thump(55), 50.6, -19); put(confirm(), 50.75, -18)             # gate: ALLOW
put(line(.7), 51.3, -20)
for i in range(4):
    put(tap(), 51.75 + i * .22, -22)                               # settlement chips
put(downlifter(1.1), 52.85, -18)                                   # stack collapses into the mark
put(whoosh(.8, 150, 3000), 53.15, -22)                             # 53.2 the mark resolves
# logo at 56.95: the score carries it (reverse piano swell, sub boom, low felt chord)

out[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR))[:, None]
sf.write(S.HERE / "sfx.wav", out, SR)
print("wrote", S.HERE / "sfx.wav", "peak", float(np.abs(out).max()))
