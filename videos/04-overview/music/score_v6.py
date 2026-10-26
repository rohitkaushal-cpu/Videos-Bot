"""Original score for film 04, arranged to picture. Instruments live in score_lib.py.
    python -I -X utf8 score.py  -> score.wav (stereo 48 kHz)
"""
import os

import numpy as np
import soundfile as sf
from pedalboard import Chorus, Compressor, Delay, HighpassFilter, LowpassFilter, Pedalboard, Reverb

import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I drops the script dir
from score_lib import *  # noqa: F403  instruments, BEAT/BAR, place(), midi()

# ---------------- harmony ----------------
# D major: Dmaj9 | Bm7 | Gmaj7 | Asus4 -> A ; chorus lifts to G | A | Bm | D
PROG = [("D2", ["D3", "A3", "E4", "F#4", "C#5"]), ("B1", ["B2", "F#3", "D4", "A4", "C#5"]),
        ("G1", ["G2", "D3", "B3", "F#4", "A4"]), ("A1", ["A2", "E3", "D4", "E4", "A4"])]
CHORUS = [("G1", ["G2", "D3", "B3", "D4", "F#4"]), ("A1", ["A2", "E3", "C#4", "E4", "A4"]),
          ("B1", ["B2", "F#3", "D4", "F#4", "B4"]), ("D2", ["D3", "A3", "D4", "F#4", "A4"])]


def chord_at(t, chorus=False):
    i = int(t // BAR) % 4
    return (CHORUS if chorus else PROG)[i]


L = {k: np.zeros((N, 2), np.float32) for k in ("piano", "str", "spic", "harp", "glock", "mar", "pad", "bass", "kick", "perc", "fx")}

# arrangement sections (seconds): energy 0..3
SECT = [(0, 3.0, 0), (3.0, 6.0, 1), (6.0, 13.1, 2), (14.7, 16.2, 1), (16.2, 19.2, 1), (19.2, 22.2, 2), (22.2, 26.4, 2),
        (26.4, 29.0, 2), (29.0, 32.0, 1), (32.0, 37.2, 2), (37.2, 42.4, 2), (48.0, 53.4, 3), (53.4, 58.0, 0)]


def energy(t):
    for a, b, e in SECT:
        if a <= t < b:
            return e
    return -1                                                      # silence (freeze, the hold)


# strings + pad: chords restart on each section's downbeat (music re-enters on the cut, not on an abstract grid)
def anchor(t):
    """Start of the musical phrase containing t: after a silence the groove restarts on the cut."""
    for x, y in [(14.7, 42.4), (48.0, END)]:
        if x <= t < y:
            return x
    return 0.0


SEG = [(0.0, 13.1), (14.7, 42.4), (48.0, END)]
for s0, s1 in SEG:
    bar_t = s0
    while bar_t < s1 - .3:
        e = max(energy(bar_t + .01), 0)
        chorus = 48.0 <= bar_t < 53.4
        root, notes = chord_at(bar_t - s0, chorus)
        dur = min(BAR, s1 - bar_t)
        lv = [0.6, 0.65, 0.8, 0.95][e]
        for i, nm in enumerate(notes):
            inst = vc if i == 0 else vla if i < 3 else vln
            place(L["str"], inst.note(midi(nm)), bar_t, lv * (.9 if i == 0 else .6), dur, rel=.6)
        for nm in notes[1:4]:
            place(L["pad"], supersaw(midi(nm) + 12, dur, 1400 + 900 * e), bar_t, .5 + .25 * e)
        if energy(bar_t + .01) >= 1:
            place(L["bass"], sub(midi(root) + 12, dur - .05), bar_t, .8 + .1 * e)
        bar_t += BAR

# piano motif (intro, rebuild, outro) and chorus melody
MOTIF = [(0.0, "F#5"), (BEAT, "A5"), (2 * BEAT, "E5"), (3 * BEAT, "D5")]
for start in (0.15, 14.75, 53.45):
    for dt, nm in MOTIF:
        place(L["piano"], piano.note(midi(nm)), start + dt, .9)
for t0, nm in [(0.15, "D3"), (14.75, "B2"), (53.45, "D3"), (55.85, "G2"), (57.0, "D2")]:
    place(L["piano"], piano.note(midi(nm)), t0, .8)
MEL = ["D6", "E6", "F#6", "A6", "F#6", "E6", "D6", "A5"]
for k in range(int((53.4 - 48.0) / (BEAT))):
    t0 = 48.0 + k * BEAT
    place(L["piano"], piano.note(midi(MEL[k % len(MEL)])), t0, .6)

# rhythmic layers by beat
BEATS = sorted({round(s0 + k * BEAT, 4) for s0, s1 in SEG for k in range(int((s1 - s0) / BEAT) + 1)})
for b, t0 in enumerate(BEATS):
    e = energy(t0 + .01)
    if e < 0:
        continue
    b = int(round((t0 - anchor(t0)) / BEAT))
    root, notes = chord_at(t0 - anchor(t0), 48.0 <= t0 < 53.4)
    # spiccato 8ths from energy 2
    if e >= 2:
        for h in range(2):
            nm = notes[2 + ((b * 2 + h) % 3)]
            place(L["spic"], spic.note(midi(nm)), t0 + h * BEAT / 2, .42 + .12 * (e - 2))
    # marimba / pluck 16ths in the dots section and flows
    if e == 1 and 3.0 <= t0 < 6.0 or e == 3:
        for q in range(4):
            nm = notes[1 + ((b * 4 + q) % 4)]
            place(L["mar"], mar.note(midi(nm) + 12), t0 + q * BEAT / 4, .22 if e == 1 else .28)
    # piano comp: stabs on 1 and the and-of-2, upper chord tones
    if e >= 2 and b % 4 in (0, 1):
        tt = t0 if b % 4 == 0 else t0 + BEAT / 2
        for nm in notes[2:5]:
            place(L["piano"], piano.note(midi(nm)), tt, .38 if e == 2 else .45, BEAT * 1.4, rel=.3)
    # drums
    if e >= 2:
        place(L["kick"], synth_kick(.9 if e == 2 else 1.0), t0)
        if b % 2 == 1:
            place(L["perc"], synth_clap(), t0, .55 if e == 2 else .7)
    if e >= 1:
        for q in range(2):
            place(L["perc"], synth_hat(open_=(q == 1 and e == 3)), t0 + q * BEAT / 2, .5 if q else .35)
        if e >= 2:
            for q in range(4):
                place(L["perc"], shakers[(b * 4 + q) % len(shakers)][:int(.2 * SR)], t0 + q * BEAT / 4, .16)

# harp glisses and glock sparkle on reveals
def gliss(t0, notes, step=.045, gain=.5):
    for i, nm in enumerate(notes):
        place(L["harp"], harp.note(midi(nm)), t0 + i * step, gain)
for t0 in (5.95, 47.98, 56.95):
    gliss(t0 - .35, ["D4", "F#4", "A4", "D5", "E5", "F#5", "A5", "D6"])
for t0, nm in [(1.25, "A5"), (6.0, "D6"), (28.18, "F#6"), (35.1, "A6"), (48.0, "D6"), (50.75, "A6"), (56.95, "D6"), (57.0, "F#6")]:
    place(L["glock"], glock.note(midi(nm)), t0, .55)

# transitions: risers into big moments, impacts on them
for t_hit, dur in [(6.0, 2.4), (16.2, 1.4), (26.4, 1.6), (32.0, 1.4), (48.0, 2.2)]:
    place(L["fx"], riser(dur), t_hit - dur, .55)
for t_hit, sz in [(6.0, .8), (26.4, .45), (48.0, 1.0), (45.7, .7), (56.95, .55)]:
    place(L["fx"], impact(sz), t_hit, .6)

# the freeze (13.1-14.7): a quiet D bed so the stop reads as a held breath, not a dropout
for nm in ("D3", "A3"):
    place(L["fx"], supersaw(midi(nm), 1.5, 600) * .5, 13.2, .3)

# the hold (42.4-48): the groove stops but the room never goes dead; a low D drone and a far cello carry the tension
for nm in ("D3", "A3"):
    place(L["fx"], supersaw(midi(nm), 5.0, 650) * .5, 42.55, .35)
place(L["fx"], vc.note(midi("D2")), 42.6, .3, 5.0, rel=1.0)
place(L["fx"], vla.note(midi("A3")), 44.4, .18, 3.2, rel=.8)

# climax (48-53.4): the only place with the full section; violins double an octave up and glock doubles the melody
for k in range(int((53.4 - 48.0) / BAR) + 1):
    t0 = 48.0 + k * BAR
    _, notes = chord_at(t0 - 48.0, True)
    for nm in notes[2:]:
        place(L["str"], vln.note(midi(nm) + 12), t0, .45, min(BAR, 53.4 - t0), rel=.6)
for k in range(int((53.4 - 48.0) / BEAT)):
    if k % 2 == 0:
        place(L["glock"], glock.note(midi(MEL[k % len(MEL)])), 48.0 + k * BEAT, .35)
place(L["perc"], cym_hit, 48.0, .5)

# ---------------- mix ----------------
kick_env = np.convolve(np.abs(L["kick"][:, 0]), np.ones(int(.08 * SR)) / int(.08 * SR), mode="same")
duck = 1 - .55 * np.clip(kick_env / max(kick_env.max(), 1e-6) * 2.5, 0, 1)        # sidechain pump on bass + pad
L["bass"] *= duck[:, None]; L["pad"] *= duck[:, None]

bus = {
    "piano": Pedalboard([HighpassFilter(80), Reverb(room_size=.55, wet_level=.28, dry_level=.8), Compressor(-18, 2.5)]),
    "str": Pedalboard([HighpassFilter(60), Reverb(room_size=.8, wet_level=.35, dry_level=.75)]),
    "spic": Pedalboard([HighpassFilter(200), Reverb(room_size=.45, wet_level=.2, dry_level=.85)]),
    "harp": Pedalboard([Reverb(room_size=.7, wet_level=.35, dry_level=.75)]),
    "glock": Pedalboard([Delay(delay_seconds=BEAT * .75, feedback=.3, mix=.25), Reverb(room_size=.8, wet_level=.4, dry_level=.7)]),
    "mar": Pedalboard([Delay(delay_seconds=BEAT / 2, feedback=.25, mix=.2), Reverb(room_size=.4, wet_level=.2)]),
    "pad": Pedalboard([Chorus(rate_hz=.6, depth=.3, mix=.4), Reverb(room_size=.9, wet_level=.45, dry_level=.6)]),
    "bass": Pedalboard([LowpassFilter(240)]),
    "kick": Pedalboard([Compressor(-12, 3)]),
    "perc": Pedalboard([HighpassFilter(300)]),
    "fx": Pedalboard([]),
}
GAIN = {"piano": 1.0, "str": .45, "spic": .55, "harp": .6, "glock": 1.2, "mar": 1.3, "pad": .35, "bass": .3, "kick": .6, "perc": .8, "fx": .5}
mix = np.zeros((N, 2), np.float32)
for k, x in L.items():
    y = bus[k](x, SR) * GAIN[k]
    if os.environ.get("STEMS"):
        r = lambda a, b: 20 * np.log10(np.sqrt((y[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
        print(f"{k:6} intro {r(0, 3):6.1f}  verse {r(16, 22):6.1f}  flow {r(32, 37):6.1f}  chorus {r(48, 53):6.1f}")
    mix += y

# silences cut cleanly (freeze 13.1-14.7, hold 42.4-48.0) with short tails
g = np.ones(N)
for a, b in [(13.1, 14.7), (42.4, 47.4)]:
    i0, i1 = int(a * SR), int(b * SR)
    g[i0:i0 + int(.25 * SR)] = np.linspace(1, .0, int(.25 * SR)); g[i0 + int(.25 * SR):i1] = 0
    g[i1:i1 + int(.004 * SR)] = np.linspace(0, 1, int(.004 * SR))       # no tick on re-entry
# keep the Held impact + riser alive inside the hold
fx_only = bus["fx"](L["fx"], SR) * GAIN["fx"]
mix = mix * g[:, None] + fx_only * (1 - g[:, None])
fade = int(2.5 * SR); mix[int((END - 2.5) * SR):int(END * SR)] *= np.linspace(1, 0, fade)[:, None] ** 1.5
mix = mix[:int(END * SR)]
lift = np.ones(len(mix))
a0, a1, b0, b1 = (int(x * SR) for x in (47.6, 48.0, 53.2, 54.2))
lift[a0:a1] = np.linspace(1, 1.33, a1 - a0); lift[a1:b0] = 1.33; lift[b0:b1] = np.linspace(1.33, 1, b1 - b0)   # +2.5 dB climax
mix = Pedalboard([Compressor(-14, 2.0, attack_ms=20, release_ms=200)])(mix, SR)
mix *= lift[:, None]                                             # after the bus compressor, so the lift survives
mix /= max(np.abs(mix).max(), 1e-6) / .89
sf.write(HERE / "score.wav", mix, SR)
print("wrote", HERE / "score.wav")
