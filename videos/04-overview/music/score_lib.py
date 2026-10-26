"""Instruments for the film 04 score and sound design (samplers, synth voices, placement).

Original score for film 04, arranged to picture (Joule-style: scored music that builds with the edit).

Real recorded instruments (VSCO-2 Community Edition samples, CC0 / redistributable: upright piano, violin/viola/cello
sections, spiccato violins, harp, glockenspiel, marimba, shaker, suspended cymbal) + produced drums, sub bass, pads,
risers and impacts. 100 BPM in D major; the film's two big moments (6.0 s, 48.0 s) land on the beat.
    python -I -X utf8 score.py  -> score.wav (stereo 48 kHz)
"""
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from pedalboard import Chorus, Compressor, Delay, HighpassFilter, LowpassFilter, Pedalboard, Reverb
from scipy.signal import resample_poly

HERE = Path(__file__).parent
LIB = HERE.parents[2] / "audio_lib"
SR = 48000
BPM = 100
BEAT = 60 / BPM
BAR = 4 * BEAT
END = 62.2
# film/index.src.html stretches engine 26.0-29.15 (scene 8) to 26.0-31.35; later engine times move +2.2 s
STR_A, STR_B, SHIFT = 26.0, 29.15, 2.2
K = (STR_B - STR_A + SHIFT) / (STR_B - STR_A)


def FILM(t):
    """Engine time (the numbers in film/index.src.html) -> film time (what is heard and seen)."""
    return t if t <= STR_A else STR_A + (t - STR_A) * K if t <= STR_B else t + SHIFT
N = int((END + 2) * SR)
rng = np.random.default_rng(7)

NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(name):
    m = re.match(r"([A-G])([#b]?)(-?\d)", name)
    return 12 * (int(m[3]) + 1) + NOTE[m[1]] + (1 if m[2] == "#" else -1 if m[2] == "b" else 0)


def load(path):
    x, sr = sf.read(path, dtype="float32", always_2d=True)
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    if sr != SR:
        x = resample_poly(x, SR, sr, axis=0).astype(np.float32)
    nz = np.where(np.abs(x).max(1) > 0.004)[0]                   # trim leading silence so notes land on time
    x = x[nz[0]:] if len(nz) else x
    return x / max(np.abs(x).max(), 1e-6) * .5                    # VSCO levels vary ~20 dB: peak-match every sample


class Sampler:
    def __init__(self, files, pat, gain=1.0):
        self.map = {}
        for f in files:
            m = re.search(pat, f.name)
            if m:
                self.map.setdefault(midi(m[1]), f)
        self.keys = sorted(self.map)
        self.gain = gain

    @lru_cache(maxsize=None)
    def note(self, m):
        k = min(self.keys, key=lambda q: abs(q - m))
        x = load(self.map[k])
        st = m - k
        if st:                                                    # resample = natural pitch shift for small intervals
            r = 2 ** (st / 12)
            up, dn = int(round(1000 / r)), 1000
            x = resample_poly(x, up, dn, axis=0).astype(np.float32)
        return x * self.gain


def place(buf, x, t, gain=1.0, dur=None, rel=.25):
    a = int(t * SR)
    if a >= len(buf):
        return
    if dur is not None:
        n = int((dur + rel) * SR)
        x = x[:n].copy()
        r = int(rel * SR)
        if len(x) > r:
            x[-r:] *= np.linspace(1, 0, r)[:, None]
    seg = x[:len(buf) - a] * gain
    buf[a:a + len(seg)] += seg


# ---------------- instruments ----------------
V = LIB / "vsco"
piano = Sampler([], r"^$", 1.0)
piano.map = {21 + 2 * int(re.search(r"p1_(\d+)", f.name)[1]): f for f in (LIB / "piano").glob("p1_*.wav")}
piano.keys = sorted(piano.map)
vln = Sampler(list((V / "Strings/Violin Section/susVib").glob("*_v1.wav")), r"susVib_([A-G][#b]?\d)", .7)
vla = Sampler(list((V / "Strings/Viola Section/susvib").glob("*_v1_1.wav")), r"susvib_([A-G][#b]?\d)", .7)
vc = Sampler(list((V / "Strings/Cello Section/susvib").glob("*_v1_1.wav")), r"susvib_([A-G][#b]?\d)", .8)
spic = Sampler(list((V / "Strings/Violin Section/Spic").glob("*_v1_rr1.wav")), r"Spic_([A-G][#b]?\d)", .9)
harp = Sampler(list((V / "Strings/Harp").glob("*.wav")), r"KSHarp_([A-G][#b]?\d)", .9)
glock = Sampler(list((V / "Percussion/Glock").glob("*.wav")), r"medium_([A-G][#b]?\d)", .5)
mar = Sampler(list((V / "Percussion/Marimba").glob("*.wav")), r"Outrigger_([A-G][#b]?\d)", .6)
shakers = [load(f) for f in sorted((V / "VSCO 1 Percussion/varWood/Camo's Shaker").glob("*.wav"))]
cym_hit = load(V / "VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_hardmall_mf.wav")


def synth_kick(vel=1.0):
    n = int(.45 * SR); t = np.arange(n) / SR
    f = 46 + 110 * np.exp(-t * 34)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7.5)
    x += .25 * rng.standard_normal(n) * np.exp(-t * 300)          # beater click
    x = np.tanh(1.6 * x) * .8 * vel
    return np.repeat(x[:, None], 2, 1).astype(np.float32)


def synth_hat(open_=False):
    n = int((.22 if open_ else .05) * SR); t = np.arange(n) / SR
    x = rng.standard_normal((n, 2)) * np.exp(-t * (14 if open_ else 90))[:, None]
    return (HighpassFilter(7000)(x.astype(np.float32), SR) * .35)


def synth_clap():
    n = int(.35 * SR); t = np.arange(n) / SR
    env = np.zeros(n)
    for d in (0, .011, .022):
        k = int(d * SR); env[k:] += np.exp(-(t[:n - k]) * 60)
    env += .35 * np.exp(-t * 9)
    x = rng.standard_normal((n, 2)) * env[:, None]
    return Pedalboard([HighpassFilter(900), LowpassFilter(9000), Reverb(room_size=.35, wet_level=.25)])(x.astype(np.float32), SR) * .5


def supersaw(m, dur, cutoff=1800):
    n = int((dur + .6) * SR); t = np.arange(n) / SR
    f0 = 440 * 2 ** ((m - 69) / 12); x = np.zeros((n, 2))
    for i, d in enumerate(np.linspace(-.18, .18, 7)):
        f = f0 * 2 ** (d / 12); ph = rng.random()
        s = 2 * ((t * f + ph) % 1) - 1
        x[:, i % 2] += s
    env = np.minimum(1, t / .5) * np.where(t < dur, 1, np.exp(-(t - dur) * 6))
    x = x * env[:, None] / 7
    return LowpassFilter(cutoff)(x.astype(np.float32), SR) * .32


def sub(m, dur):
    n = int((dur + .05) * SR); t = np.arange(n) / SR
    f = 440 * 2 ** ((m - 69) / 12)
    x = np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)
    x = np.tanh(1.3 * x) * np.minimum(1, t / .01) * np.where(t < dur, 1, np.exp(-(t - dur) * 40))
    return np.repeat(x[:, None], 2, 1).astype(np.float32) * .42


def riser(dur, peak=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; k = t / dur
    noise = rng.standard_normal((n, 2)).astype(np.float32)
    out = np.zeros((n, 2), np.float32)
    for i in range(0, n, 2400):                                    # sweeping band of noise + rising tone
        seg = noise[i:i + 2400]
        cut = 400 + 9000 * (k[min(i, n - 1)] ** 2)
        out[i:i + 2400] = LowpassFilter(cut)(seg, SR)
    tone = np.sin(2 * np.pi * np.cumsum(200 + 1600 * k ** 2) / SR)
    out += .25 * np.repeat(tone[:, None], 2, 1)
    return out * (k ** 2.2)[:, None] * .5 * peak


def impact(size=1.0):
    n = int(2.5 * SR); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-t * 10)) / SR) * np.exp(-t * 2.2)
    x = np.repeat(boom[:, None], 2, 1) * .9
    x[:len(cym_hit)] += cym_hit[:n] * .35
    return Pedalboard([Reverb(room_size=.85, wet_level=.35, dry_level=.8)])(x.astype(np.float32), SR) * size


