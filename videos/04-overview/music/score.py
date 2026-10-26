"""Original score for film 04 (v7: premium/mature palette). Instruments come from score_lib.py.

Rohit rejected v6 as childish: bright major key, glockenspiel, marimba, harp runs, piano melody. v7 is restrained and
adult: D minor modal harmony, a warm filtered analog pulse, felt piano (dark, sparse, no melody), low strings,
deep half-time drums, air textures, sub weight on the big moments. Nothing tinkly above the pad.
    python -I -X utf8 score.py  -> score.wav (stereo 48 kHz)
"""
import os
import sys

import numpy as np
import soundfile as sf
from pedalboard import Chorus, Compressor, HighpassFilter, LowpassFilter, Pedalboard, Reverb

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I drops the script dir
from score_lib import BAR, BEAT, END, FILM, HERE, N, SR, midi, piano, place, vc, vla  # noqa: E402

rng = np.random.default_rng(23)


def st(m):
    return np.repeat(m[:, None], 2, 1).astype(np.float32)


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------------- voices ----------------
def pulse(m, dur=BEAT / 2, bright=.5):
    """Analog-style pulse bass: two detuned saws + sub sine; a fast filter 'pluck' over a dark sustain."""
    n = int((dur + .05) * SR); t = np.arange(n) / SR; f = hz(m)
    saw = sum(2 * ((t * f * d + rng.random()) % 1) - 1 for d in (1.0, 1.006)) / 2
    x = st(saw.astype(np.float32))
    dark = LowpassFilter(260 + 300 * bright)(x, SR)
    pl = LowpassFilter(900 + 2200 * bright)(x, SR)
    e_dark = np.minimum(1, t / .004) * np.exp(-t * 6)
    e_pl = np.exp(-t * 32)
    y = dark * e_dark[:, None] + pl * (e_pl * .7)[:, None]
    y += st(np.sin(2 * np.pi * f * t) * .6 * e_dark)
    y[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR))[:, None]
    return y * .5


def pad(notes, dur, cutoff=900, attack=1.2):
    """Warm wide pad: 5 detuned saws per note, slow attack, low-passed, slow filter drift."""
    n = int((dur + 1.5) * SR); t = np.arange(n) / SR; x = np.zeros((n, 2), np.float32)
    for m in notes:
        for i, d in enumerate(np.linspace(-.12, .12, 5)):
            f = hz(m) * 2 ** (d / 12)
            x[:, i % 2] += (2 * ((t * f + rng.random()) % 1) - 1)
    env = np.minimum(1, t / attack) * np.where(t < dur, 1, np.exp(-(t - dur) * 3))
    x *= env[:, None] / (5 * len(notes))
    a = LowpassFilter(cutoff * .6)(x, SR); b = LowpassFilter(cutoff * 1.4)(x, SR)
    lfo = (.5 + .5 * np.sin(2 * np.pi * t / 6.0 - np.pi / 2))[:, None]
    return (a * (1 - lfo) + b * lfo) * .5


def felt(m, gain=1.0):
    """Felt piano: the sampled upright, darkened and softened (no bright hammer)."""
    x = piano.note(m)
    return LowpassFilter(1600)(x, SR) * gain


def kick(v=1.0):
    n = int(.6 * SR); t = np.arange(n) / SR
    f = 42 + 70 * np.exp(-t * 28)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 5.5)
    x[:int(.004 * SR)] += rng.standard_normal(int(.004 * SR)) * .08
    return st(np.tanh(1.4 * x) * .8 * v)


def snap():
    """Soft clap/snap with a long dark plate: the only backbeat element."""
    n = int(.25 * SR); t = np.arange(n) / SR
    env = sum(np.exp(-np.clip(t - d, 0, None) * 70) * (t >= d) for d in (0, .009, .018)) + .3 * np.exp(-t * 12)
    x = rng.standard_normal((n, 2)) * env[:, None]
    return Pedalboard([HighpassFilter(700), LowpassFilter(5200), Reverb(room_size=.85, damping=.7, wet_level=.45, dry_level=.6)])(x.astype(np.float32), SR) * .45


def hat(open_=False):
    n = int((.16 if open_ else .035) * SR); t = np.arange(n) / SR
    x = rng.standard_normal((n, 2)) * np.exp(-t * (18 if open_ else 110))[:, None]
    return Pedalboard([HighpassFilter(7500), LowpassFilter(13000)])(x.astype(np.float32), SR) * .22


def air(dur, lo=500, hi=3500):
    """Breath of filtered noise, slow swell: the room the music sits in."""
    n = int(dur * SR); t = np.arange(n) / SR
    x = Pedalboard([HighpassFilter(lo), LowpassFilter(hi)])(rng.standard_normal((n, 2)).astype(np.float32), SR)
    return x * (np.sin(np.pi * t / dur) ** 2)[:, None] * .15


def boom(size=1.0):
    """Deep sub hit with a dark tail (no cymbal)."""
    n = int(3.0 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(30 + 55 * np.exp(-t * 7)) / SR) * np.exp(-t * 1.6)
    x += .3 * np.sin(2 * np.pi * np.cumsum(60 + 80 * np.exp(-t * 9)) / SR) * np.exp(-t * 4)
    y = st(np.tanh(1.2 * x))
    burst = Pedalboard([HighpassFilter(150), LowpassFilter(2000)])(rng.standard_normal((int(.08 * SR), 2)).astype(np.float32), SR)
    burst *= np.exp(-np.arange(len(burst)) / SR * 40)[:, None]
    burst = np.pad(burst, ((0, int(2.0 * SR)), (0, 0)))
    tail = Pedalboard([LowpassFilter(1200), Reverb(room_size=.95, damping=.8, wet_level=.5, dry_level=.0)])(burst, SR)
    y[:len(tail)] += tail[:n] * .6
    return y * .8 * size


def swell(notes, dur):
    """Reverse-reverb swell built from the felt piano chord: sucks in toward a hit."""
    n = int((dur + 4) * SR); x = np.zeros((n, 2), np.float32)
    for m in notes:
        place(x, felt(m), 0.0, .6)
    w = Pedalboard([Reverb(room_size=1.0, damping=.5, wet_level=1.0, dry_level=0.0, width=1.0)])(x, SR)
    w = w[::-1][-int(dur * SR):].copy()
    k = np.linspace(0, 1, len(w)) ** 2.5
    return w * k[:, None] * 1.4


def riser_dark(dur):
    """Filtered noise rising: tension without the EDM whoosh."""
    n = int(dur * SR); t = np.arange(n) / SR; k = t / dur
    x = rng.standard_normal((n, 2)).astype(np.float32); out = np.zeros_like(x)
    for i in range(0, n, 2400):
        out[i:i + 2400] = Pedalboard([HighpassFilter(200), LowpassFilter(300 + 4500 * k[i] ** 2)])(x[i:i + 2400], SR)
    return out * (k ** 2.5)[:, None] * .35


# ---------------- harmony: D minor modal ----------------
# Dm9 | Bbmaj9 | Fmaj7/A | Csus2  (i - VI - III - VII), voiced low and close
PROG = [("D2", ["D3", "A3", "E4", "F4", "C5"]), ("Bb1", ["Bb2", "F3", "C4", "D4", "A4"]),
        ("F2", ["A2", "F3", "C4", "E4", "A4"]), ("C2", ["C3", "G3", "D4", "G4", "D5"])]


def chord(i):
    root, notes = PROG[i % 4]
    return midi(root), [midi(n) for n in notes]


# arrangement: (start, end, energy) 0 = bed, 1 = pulse, 2 = groove, 2.5 = groove + double kick, 3 = full
SECT = [(0.0, 3.0, 0), (3.0, 6.0, 1), (6.0, 13.1, 2), (14.7, 19.2, 1), (19.2, 26.0, 2), (26.0, 37.2, 2.5),
        (37.2, 42.4, 2), (48.0, 53.4, 3), (53.4, 60.0, 0)]
PHRASES = [(0.0, 13.1), (14.7, 42.4), (48.0, 60.0)]
# landmarks above are engine time (film/index.src.html); convert to film time (scene 8 is stretched, later scenes +2.2 s)
SECT = [(FILM(a), FILM(b), e) for a, b, e in SECT]
PHRASES = [(FILM(a), FILM(b)) for a, b in PHRASES]


def energy(t):
    for a, b, e in SECT:
        if a <= t < b:
            return e
    return -1


L = {k: np.zeros((N, 2), np.float32) for k in ("felt", "str", "pad", "pulse", "kick", "snap", "hat", "air", "fx")}

for p0, p1 in PHRASES:
    bi = 0; t0 = p0
    while t0 < p1 - .3:
        e = energy(t0 + .01); root, notes = chord(bi)
        dur = min(BAR, p1 - t0)
        place(L["pad"], pad(notes[1:4], dur, 700 + 350 * max(e, 0), attack=.9 if bi else 1.6), t0, 1.0)
        if e >= 2:                                                   # low strings: cello root + viola fifth
            place(L["str"], vc.note(root + 12), t0, .55, dur, rel=.8)
            place(L["str"], vla.note(notes[1]), t0 + .1, .3 + .1 * (e - 2), dur, rel=.8)
        place(L["felt"], felt(notes[2], .5), t0, 1.0)                # felt piano: two soft chord tones per bar, never a tune
        if e >= 1:
            place(L["felt"], felt(notes[4], .32), t0 + 2.5 * BEAT, 1.0)
        bi += 1; t0 += BAR

for p0, p1 in PHRASES:                                               # beats restart on each phrase's cut
    k = 0; t0 = p0
    while t0 < p1 - .05:
        e = energy(t0 + .01); bi = int((t0 - p0) // BAR); root, _ = chord(bi)
        if e >= 1:
            sub_n = 2 if e < 3 else 4                                # 8ths, 16ths on the climax
            step = BEAT / sub_n
            for h in range(sub_n):
                m = root + 24
                place(L["pulse"], pulse(m, step * .9, bright=min(1, .25 + .2 * e)), t0 + h * step, .9 if h == 0 else .7)
        if e >= 2:
            if k % 4 == 0 or (e >= 2.5 and k % 8 == 7) or e >= 3:
                place(L["kick"], kick(1.0 if k % 4 == 0 else .75), t0)
            if k % 4 == 2:
                place(L["snap"], snap(), t0, 1.0)
            for h in range(2):
                place(L["hat"], hat(open_=(h == 1 and e >= 3)), t0 + h * BEAT / 2, .5 if h else .3)
        t0 += BEAT; k += 1

for a, b in PHRASES:
    place(L["air"], air(b - a), a, 1.0)

# the freeze and the hold: a low D bed so the stops read as held breath, not a dropout
place(L["fx"], pad([midi("D2"), midi("A2")], 1.8, 500, attack=.25), 12.95, 1.0)
place(L["fx"], pad([midi("D2"), midi("A2"), midi("E3")], 5.2, 520, attack=.6), FILM(42.5), 1.0)
place(L["fx"], vc.note(midi("D2")), FILM(42.6), .35, 5.0, rel=1.0)

# hits: dark risers and reverse piano swells into the big moments, sub booms on them
for t_hit, d in [(6.0, 2.4), (48.0, 2.6)]:
    place(L["fx"], riser_dark(d), FILM(t_hit) - d, 1.0)
for t_hit, notes in [(6.0, ["D3", "A3", "F4"]), (48.0, ["D3", "A3", "E4", "F4"]), (56.95, ["D3", "A3", "F4", "C5"])]:
    sw = swell([midi(n) for n in notes], 1.6)
    place(L["fx"], sw, FILM(t_hit) - len(sw) / SR, .9)
for t_hit, sz in [(6.0, .8), (45.7, .6), (48.0, 1.0), (56.95, .8)]:
    place(L["fx"], boom(sz), FILM(t_hit), 1.0)
for n in ("D2", "A2", "F3", "C4", "E4"):                             # logo: low felt chord rings out
    place(L["felt"], felt(midi(n), .7), FILM(56.95), 1.0)

# ---------------- mix ----------------
kick_env = np.convolve(np.abs(L["kick"][:, 0]), np.ones(int(.09 * SR)) / int(.09 * SR), mode="same")
duck = 1 - .45 * np.clip(kick_env / max(kick_env.max(), 1e-6) * 2.5, 0, 1)
L["pulse"] *= duck[:, None]; L["pad"] *= duck[:, None]

bus = {
    "felt": Pedalboard([HighpassFilter(70), Reverb(room_size=.85, damping=.6, wet_level=.4, dry_level=.7)]),
    "str": Pedalboard([HighpassFilter(50), LowpassFilter(4500), Reverb(room_size=.85, damping=.6, wet_level=.35, dry_level=.75)]),
    "pad": Pedalboard([Chorus(rate_hz=.3, depth=.25, mix=.35), Reverb(room_size=.9, damping=.7, wet_level=.4, dry_level=.65)]),
    "pulse": Pedalboard([HighpassFilter(35), Compressor(-20, 3, attack_ms=5, release_ms=80)]),
    "kick": Pedalboard([Compressor(-14, 3)]),
    "snap": Pedalboard([]),
    "hat": Pedalboard([Reverb(room_size=.4, wet_level=.15)]),
    "air": Pedalboard([]),
    "fx": Pedalboard([]),
}
GAIN = {"felt": .8, "str": .6, "pad": .85, "pulse": .8, "kick": .7, "snap": .4, "hat": 1.6, "air": .6, "fx": .6}
mix = np.zeros((N, 2), np.float32)
for k, x in L.items():
    y = bus[k](x, SR) * GAIN[k]
    if os.environ.get("STEMS"):
        r = lambda a, b: 20 * np.log10(np.sqrt((y[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
        print(f"{k:6} intro {r(0, 3):6.1f}  build {r(3, 6):6.1f}  verse {r(16, 19):6.1f}  flow {r(32, 37):6.1f}  climax {r(48, 53):6.1f}")
    if k == "fx":
        fx = y
    else:
        mix += y

# the freeze (13.1-14.7) and the hold (42.4-48): music stops on a short fade, the fx bed carries on; clean re-entry
g = np.ones(N)
for a, b in [(13.1, 14.7), (42.4, 48.0)]:
    i0, i1, f = int(FILM(a) * SR), int(FILM(b) * SR), int(.25 * SR)
    g[i0:i0 + f] = np.linspace(1, 0, f); g[i0 + f:i1] = 0; g[i1:i1 + int(.004 * SR)] = np.linspace(0, 1, int(.004 * SR))
mix = mix * g[:, None] + fx
mix = Pedalboard([Compressor(-16, 1.8, attack_ms=25, release_ms=250)])(mix, SR)
lift = np.ones(len(mix))
a0, a1, b0, b1 = (int(FILM(x) * SR) for x in (47.6, 48.0, 53.2, 54.2))
lift[a0:a1] = np.linspace(1, 1.3, a1 - a0); lift[a1:b0] = 1.3; lift[b0:b1] = np.linspace(1.3, 1, b1 - b0)
mix *= lift[:, None]                                                 # after the bus compressor, so the climax lift survives
fade = int(2.5 * SR); mix[int((END - 2.5) * SR):int(END * SR)] *= np.linspace(1, 0, fade)[:, None] ** 1.5
mix = mix[:int(END * SR)]
mix /= max(np.abs(mix).max(), 1e-6) / .89
sf.write(HERE / "score.wav", mix, SR)
print("wrote", HERE / "score.wav")
