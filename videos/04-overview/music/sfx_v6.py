"""Sound design for film 04: one designed sound per animation, timed to the engine's own windows (film/index.src.html).

Joule's UI sounds are soft, tonal and airy: glassy taps, small pitched pops, breathy whooshes on camera moves, never
stock "notification" clips. Every tonal sound here is pitched to the score's D major so it sits inside the music.
    python -I -X utf8 sfx.py  -> sfx.wav (stereo 48 kHz, same length as score.wav)
"""
import numpy as np
import soundfile as sf
from pedalboard import HighpassFilter, LowpassFilter, Pedalboard, Reverb

import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I drops the script dir
import score_lib as S  # noqa: E402

SR, END = S.SR, 60.0
N = int(END * SR)
rng = np.random.default_rng(11)
out = np.zeros((N, 2), np.float32)
ROOM = Pedalboard([Reverb(room_size=.5, wet_level=.22, dry_level=.9, width=1.0)])


def db(x):
    return 10 ** (x / 20)


def put(x, t, gain_db, pan=0.0):
    x = x * db(gain_db)
    x = x * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)
    S.place(out, x.astype(np.float32), t)


def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * d)


def st(m):
    return np.repeat(m[:, None], 2, 1).astype(np.float32)


def sine(f, dur, decay, f_end=None):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = f if f_end is None else f * (f_end / f) ** (t / dur)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, .002, decay)


def noise(dur, hp, lp):
    x = rng.standard_normal((int(dur * SR), 2)).astype(np.float32)
    return Pedalboard([HighpassFilter(hp), LowpassFilter(lp)])(x, SR)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---- sound kit ----
def tap(m=86):                      # glassy UI tap: tiny transient + pitched glass body
    c = noise(.03, 3000, 7000) * st(env(int(.03 * SR), .0005, 260)) * .25
    b = st(sine(hz(m), .25, 28) * .5 + np.pad(sine(hz(m) * 2.01, .2, 45), (0, int(.05 * SR))) * .15)
    b[:len(c)] += c
    return ROOM(b, SR)


def click():                        # cursor press: soft, low, short
    c = noise(.025, 1500, 5000) * st(env(int(.025 * SR), .0005, 300)) * .3
    b = st(sine(520, .08, 70, 380) * .5)
    b[:len(c)] += c
    return b


def pop(m=81):                      # card / tile appears: pitched bubble falling into place
    x = st(sine(hz(m) * 1.5, .22, 22, hz(m)) * .55)
    x[:int(.22 * SR)] += S.glock.note(m + 12)[:int(.22 * SR)] * .25 if m + 12 <= 98 else 0
    return ROOM(x, SR)


def whoosh(dur=.7, hp=300, lp=6000, bright=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; k = t / dur
    x = rng.standard_normal((n, 2)).astype(np.float32)
    y = np.zeros_like(x)
    for i in range(0, n, 1200):     # moving band = air passing the lens
        c = lp * (.25 + .75 * np.sin(np.pi * k[i]) ** 1.2) * bright
        y[i:i + 1200] = LowpassFilter(max(c, hp + 200))(HighpassFilter(hp)(x[i:i + 1200], SR), SR)
    e = np.sin(np.pi * k) ** 2
    pan = np.stack([1 - .4 * k, .6 + .4 * k], 1)
    return Pedalboard([Reverb(room_size=.6, wet_level=.3, dry_level=.8)])((y * e[:, None] * pan).astype(np.float32), SR) * .6


def chime(notes=(86, 93)):
    x = np.zeros((int(2.5 * SR), 2), np.float32)
    for i, m in enumerate(notes):
        g = S.glock.note(m)[:len(x) - int(i * .07 * SR)]
        x[int(i * .07 * SR):int(i * .07 * SR) + len(g)] += g * 1.6
    return x


def harp_run(notes, step=.04):
    x = np.zeros((int((len(notes) * step + 2.5) * SR), 2), np.float32)
    for i, m in enumerate(notes):
        g = S.harp.note(m); a = int(i * step * SR)
        g = g[:len(x) - a]; x[a:a + len(g)] += g * .6
    return x


def thump(f=70):                    # seal / gate: soft low weight
    x = st(sine(f * 1.6, .45, 9, f) * .9)
    x[:int(.02 * SR)] += noise(.02, 200, 3000)[:int(.02 * SR)] * .3
    return x


def keys(t0, t1, rate=15):          # typing: soft random key ticks
    t = t0
    while t < t1:
        n = int(.018 * SR)
        k = noise(.018, 1800 + rng.random() * 1500, 6000) * st(env(n, .0003, 380)) * (.35 + .25 * rng.random())
        put(k, t, -26, pan=rng.uniform(-.2, .2))
        t += 1 / rate * (.6 + .8 * rng.random())


def scan(dur=.85):  # noqa: D401                  # Face ID: rising shimmer
    n = int(dur * SR); t = np.arange(n) / SR
    s = noise(dur, 5000, 14000) * st(np.sin(np.pi * t / dur) ** 2) * .25
    tr = np.sin(2 * np.pi * np.cumsum(hz(74) * 2 ** (2 * t / dur)) / SR) * np.sin(np.pi * t / dur) * .12
    return ROOM(s + st(tr), SR)


def deny():                         # policy hold: two soft marimba notes stepping down, minor colour
    x = np.zeros((int(1.5 * SR), 2), np.float32)
    for i, m in enumerate((77, 72)):
        g = S.mar.note(m); a = int(i * .14 * SR); g = g[:len(x) - a]; x[a:a + len(g)] += g * .8
    return ROOM(x, SR)


def zip_(dur=.18, up=True):         # connector line drawing
    n = int(dur * SR); t = np.arange(n) / SR
    f = np.linspace(900, 2600, n) if up else np.linspace(2600, 900, n)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur) * .12
    return st(x) + noise(dur, 3000, 7000) * st(np.sin(np.pi * t / dur)) * .1


def slide(dur=.5):                  # receipt / sheet slides in
    n = int(dur * SR); t = np.arange(n) / SR
    return noise(dur, 800, 5000) * st(np.sin(np.pi * t / dur) * np.exp(-t * 3)) * .4


def downlifter(dur=1.2):
    x = S.riser(dur)[::-1].copy()
    return x


# ---- the cue sheet (seconds come from the engine's p(t, a, b) windows) ----
D = [62, 66, 69, 74, 78, 81, 86, 90, 93, 98]           # D major tones, low to high

# 0-3 tiles field: a soft shimmer as the tiles light, the first line lands
put(harp_run([74, 78, 81, 86, 90, 93], .09), .2, -20, -.2)
put(whoosh(1.2, 2000, 9000, .8), .9, -24)
# 3.0 cut to the dots; the mark appears and dissolves into dots
put(whoosh(.6), 2.75, -18)
put(pop(81), 3.05, -27)
for i in range(10):
    put(tap(D[(i * 3) % 10] + 12 if D[(i * 3) % 10] + 12 <= 98 else D[(i * 3) % 10]), 3.6 + i * .13, -30 + i * .5, pan=rng.uniform(-.5, .5))
# 5.95 cut into the dashboard (the score's impact carries it; the camera whoosh leads in)
put(whoosh(.9, 200, 7000, 1.1), 5.15, -15)
put(pop(74), 6.3, -22)                                  # agent name
for i in range(3):
    put(tap(81 + i * 5 if i < 2 else 90), 6.5 + i * .12, -26)
put(click(), 7.12, -19)                                 # Create agent
put(scan(.85), 7.45, -9)                               # Face ID ring draws
put(chime((86, 93)), 8.6, -17)                          # Ready
put(whoosh(.5, 600, 5000, .7), 10.05, -26)             # card grows
put(pop(78), 10.45, -22)                                # ID appears
put(thump(80), 10.85, -22); put(chime((93, 98)), 10.9, -22)     # verified badge stamps
# 13.1 freeze: everything stops (the score cuts); one held tone
put(st(sine(hz(74), 1.7, .3) * .25), 13.12, -18)
# 15.95 composer: whoosh in, typing, send
put(whoosh(.7), 15.45, -18)
keys(16.3, 18.4)
put(click(), 18.6, -19); put(whoosh(.35, 1500, 9000, .8), 18.62, -22)
put(pop(81), 19.2, -22)                                  # read-back reply
for i in range(6):
    put(pop([74, 78, 81, 86, 81, 90][i]), 19.35 + i * .1, -24, pan=(-.3, 0, .3)[i % 3])     # six rule cards
put(pop(86), 20.0, -22)                                  # seal button appears
put(click(), 20.6, -19)
put(whoosh(.55, 400, 6000, .9), 20.75, -20)             # rules merge into the mandate
put(thump(65), 21.1, -20); put(chime((86, 90, 93)), 21.12, -16)  # mandate sealed
# 22.0 discovery: typing, tiles, pick
put(whoosh(.6), 21.6, -18)
keys(22.3, 23.1, 13)
for i in range(6):
    put(tap(D[2 + i]), 23.0 + i * .07, -17, pan=-.3 + i * .12)
put(click(), 24.25, -19); put(pop(90), 24.3, -21)
# 26.0 node flow, six steps: pop on each node, zip along each connector
put(whoosh(.6, 300, 7000, 1.1), 25.5, -16)
for i in range(6):
    put(pop([74, 78, 81, 86, 90, 93][i]), 25.98 + i * .44, -21)
    if i < 5:
        put(zip_(.35), 25.98 + (i + 1) * .44 - .3, -15)
put(chime((86, 93)), 28.2, -18)                          # flow complete
# 29.0 pills on the band
put(whoosh(.5, 400, 8000), 28.6, -19)
put(pop(81), 29.0, -19, -.25); put(pop(88), 30.3, -19, .25)
put(whoosh(2.0, 1500, 6000, .5), 29.9, -30)              # slow push under the hold
# 32.0 node flow, five steps
put(whoosh(.6, 300, 7000, 1.1), 31.5, -16)
for i in range(5):
    put(pop([78, 81, 86, 90, 93][i]), 31.98 + i * .78, -21)
    if i < 4:
        put(zip_(.35), 31.98 + (i + 1) * .78 - .3, -15)
put(chime((86, 90, 93)), 35.15, -17)                     # confirmed
# 37.0 phone: approve on device
put(whoosh(.7, 250, 7000), 36.5, -17)
put(click(), 38.7, -19); put(chime((90, 98)), 38.9, -17)
# 40.0 decision log; 42.4 the hold
put(whoosh(.6), 39.55, -17)
for i in range(6):
    put(tap(81 + [0, 5, 9, 12, 5, 9][i]), 40.2 + i * .3, -21)
put(deny(), 42.4, -14)
put(slide(.55), 42.9, -18)                               # receipt drops in
put(tap(93), 43.7, -30)                                  # verified tick on the receipt
put(whoosh(.9, 1000, 10000, 1.0), 45.1, -17)             # light sweep
put(whoosh(1.3, 150, 4000, 1.0), 45.35, -18)             # the mark flies in
# 48.0 zoom-through into the stack (score riser + impact); stack layers, ALLOW, chips, collapse
put(whoosh(.7, 150, 9000, 1.3), 47.45, -14)
for i in (0, 2):
    put(pop([74, 81, 86][i]), 48.45 + i * .1, -20)
put(zip_(.9, up=False), 49.7, -10)                       # the dot drops through the layers
put(thump(75), 50.6, -23); put(chime((86, 93)), 50.75, -16)     # gate: ALLOW
put(zip_(.7), 51.3, -21)
for i in range(4):
    put(tap([86, 90, 93, 98][i]), 51.75 + i * .22, -24)
put(downlifter(1.1), 52.85, -16)                           # stack collapses into the mark
# 53.2 the mark resolves, logo lands
put(whoosh(.8, 200, 5000, .8), 53.15, -20)
put(harp_run([62, 66, 69, 74, 78, 81, 86, 90], .05), 56.6, -20)
put(chime((74, 86, 93)), 56.95, -12)
put(st(sine(hz(50), 2.5, 1.2) * .5), 56.95, -16)          # warm low bloom under the logo

out[-int(1.5 * SR):] *= np.linspace(1, 0, int(1.5 * SR))[:, None]
sf.write(S.HERE / "sfx.wav", out, SR)
print("wrote", S.HERE / "sfx.wav", "peak", float(np.abs(out).max()))
