"""Soundtrack: voice + an original synthesized score + sound design on every visual cue,
then mux onto video.mp4 -> subscription-age-reel.mp4.

Score: an evolving pad that follows the scenes, a pulse arpeggio that builds with the story,
sub hits on the big beats, all through a shared reverb. Music ducks under the voice.
"""
import json
import subprocess
import wave

import imageio_ffmpeg
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

FF = imageio_ffmpeg.get_ffmpeg_exe()
import os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "subscription-age-reel.mp4"
SR = 48000
cue = json.load(open("timeline.json"))
END = cue["end"]
n = int(END * SR) + SR
t = np.arange(n) / SR
rnd = np.random.default_rng(11)
SC = {s["id"]: s for s in cue["scenes"]}
TT = cue["T"]

raw = subprocess.run([FF, "-v", "error", "-i", "voice.mp3", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
v = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
voice = np.zeros(n); voice[:min(n, len(v))] = v[:n]
# voice polish: gentle low cut, presence lift, light compression
voice = sosfilt(butter(2, 90, "hp", fs=SR, output="sos"), voice)
pres = sosfilt(butter(2, [2500, 6000], "bp", fs=SR, output="sos"), voice)
voice = voice + 0.35 * pres
env = np.sqrt(np.convolve(voice ** 2, np.ones(480) / 480, mode="same")) + 1e-6
gain = np.minimum(1, (0.12 / env) ** 0.35)
voice = voice * np.convolve(gain, np.ones(960) / 960, mode="same")
voice *= 0.82 / np.abs(voice).max()


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bp", fs=SR, output="sos"), x)


def lp(x, f, order=2):
    return sosfilt(butter(order, f, "lp", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return sosfilt(butter(order, f, "hp", fs=SR, output="sos"), x)


def place(dst, sig, at, g=1.0):
    i = int(at * SR)
    if i >= len(dst) or i + len(sig) <= 0:
        return
    a, b = max(i, 0), min(len(dst), i + len(sig))
    dst[a:b] += g * sig[a - i:b - i]


def nz(dur):
    return rnd.standard_normal(int(dur * SR))


def tt(dur):
    return np.arange(int(dur * SR)) / SR


def norm1(x):
    m = np.abs(x).max()
    return x / m if m > 0 else x


def mtof(m):
    return 440 * 2 ** ((m - 69) / 12)


# ---------- score ----------
# chords as midi notes; each scene gets one (or two) voicings
CH = {
    "Dm9": [38, 50, 53, 57, 60, 64], "Bbmaj9": [34, 46, 50, 53, 57, 60], "Fmaj9": [41, 48, 53, 57, 60, 67],
    "Gm9": [43, 50, 55, 58, 62, 69], "Ebmaj7#11": [39, 51, 55, 58, 62, 69], "Cadd9": [36, 48, 55, 60, 62, 64],
    "Am7": [45, 52, 55, 60, 64, 67],
}
plan = [  # (chord or None for silence, start, intensity 0..1 for the arpeggio)
    ("Fmaj9", 0, 0.0), (None, TT["black"] - 0.1, 0.0), ("Dm9", TT["own"] - 0.1, 0.25),
    ("Bbmaj9", SC["everyday"]["t0"], 0.45), ("Fmaj9", TT["burst"], 0.6), ("Gm9", TT["pay"], 0.3),
    ("Dm9", SC["why"]["t0"], 0.5), ("Bbmaj9", TT["loop"], 0.7), ("Fmaj9", TT["chart"], 0.75),
    ("Am7", SC["psych"]["t0"], 0.35), ("Gm9", TT["cA"], 0.5), ("Fmaj9", TT["easy"], 0.6), ("Bbmaj9", TT["conv"], 0.5),
    ("Ebmaj7#11", SC["hidden"]["t0"], 0.6), ("Gm9", TT["judte"], 0.85), ("Dm9", TT["shat"], 0.3),
    ("Am7", SC["owning"]["t0"], 0.4), ("Fmaj9", TT["acc"], 0.6), ("Cadd9", TT["mean"], 0.5),
    ("Dm9", SC["future"]["t0"], 0.7), ("Bbmaj9", TT["every"], 0.9), ("Gm9", TT["q0"], 0.2),
    ("Dm9", SC["reveal"]["t0"], 0.0), ("Bbmaj9", TT["fin"] - 0.4, 0.0), ("Fmaj9", TT["fin"] + 1.0, 0.35), ("Fmaj9", TT["hold"], 0.0),
]
bounds = [(c, a, (plan[i + 1][1] if i + 1 < len(plan) else END + 1), k) for i, (c, a, k) in enumerate(plan)]

padL = np.zeros(n); padR = np.zeros(n)
for ci, (c, a, b, k) in enumerate(bounds):
    if c is None:
        continue
    e = np.clip((t - a + 0.8) / 1.6, 0, 1) * np.clip((b - t + 0.8) / 1.6, 0, 1)
    idx = np.nonzero(e)[0]
    if not len(idx):
        continue
    tl = t[idx]
    for j, m in enumerate(CH[c]):
        f = mtof(m + 12 if j == 0 else m)
        lfo = 0.6 + 0.4 * np.sin(2 * np.pi * (0.07 + 0.03 * j) * tl + j * 1.3)
        amp = (0.55 if j == 0 else 1.0) * lfo * e[idx]
        for det, side in [(1.0025, 0), (0.9975, 1)]:
            s = np.sin(2 * np.pi * f * det * tl + j) + 0.22 * np.sin(4 * np.pi * f * det * tl + 2 * j) + 0.06 * np.sin(6 * np.pi * f * det * tl)
            (padL if side == 0 else padR)[idx] += amp * s
padL = lp(padL, 3200); padR = lp(padR, 3200)
pk = max(np.abs(padL).max(), np.abs(padR).max()); padL /= pk; padR /= pk

# sub drone (root), swelling with the big moments
sub = np.zeros(n)
for c, a, b, k in bounds:
    if c is None:
        continue
    e = np.clip((t - a + 0.5) / 1.0, 0, 1) * np.clip((b - t + 0.5) / 1.0, 0, 1)
    sub += e * np.sin(2 * np.pi * mtof(CH[c][0]) * t) * (0.4 + 0.6 * k)
sub = lp(sub, 140)

# pulse arpeggio: 16ths at 96 bpm, notes from the current chord, intensity sets density/level
BPM = 96; step = 60 / BPM / 4
arpL = np.zeros(n); arpR = np.zeros(n)
pl = tt(0.5)
patt = [0, 2, 3, 4, 2, 5, 3, 4, 1, 3, 4, 5, 3, 4, 2, 4]
k16 = 0
s0 = TT["own"]
while s0 + k16 * step < TT["hold"] + 1.0:
    at = s0 + k16 * step
    cur = [b for b in bounds if b[1] <= at < b[2]]
    if cur:
        c, a, b, inten = cur[0]
        dens = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0] if inten < 0.4 else [1, 0, 1, 0] * 4 if inten < 0.65 else [1] * 16
        if c is not None and inten > 0 and dens[k16 % 16]:
            m = CH[c][1 + patt[k16 % 16] % 5] + 12
            f = mtof(m)
            ph = 2 * np.pi * f * pl
            note = (np.sin(ph) + 0.5 * np.sin(2 * ph + 0.3) + 0.25 * np.sin(3 * ph)) * np.exp(-pl * 9) * np.minimum(1, pl / 0.003)
            note = lp(note, 2500 + 2500 * inten)
            g = inten * (0.85 if k16 % 4 == 0 else 0.6)
            pan = 0.5 + 0.35 * np.sin(k16 * 0.7)
            place(arpL, note, at, g * (1 - pan) * 2); place(arpR, note, at, g * pan * 2)
    k16 += 1
pk = max(np.abs(arpL).max(), np.abs(arpR).max()); arpL /= pk; arpR /= pk

# soft kick + hats on the high-intensity stretches
drums = np.zeros(n)
kl = tt(0.5); kick = np.sin(2 * np.pi * (45 * kl + 70 * (1 - np.exp(-kl * 25)) / 25)) * np.exp(-kl * 7)
hat = hp(nz(0.05), 7000) * np.exp(-tt(0.05) * 70)
beat = 60 / BPM
for c, a, b, inten in bounds:
    if c is None or inten < 0.65:
        continue
    k = 0
    while a + k * beat < b:
        at = a + k * beat
        place(drums, kick, at, 0.9 * inten)
        place(drums, norm1(hat), at + beat / 2, 0.12 * inten)
        k += 1

# ---------- sound design ----------
fx = np.zeros(n)


def whoosh(dur=0.9, lo=300, hi=6000):
    x = nz(dur); L = len(x); e = np.sin(np.pi * np.linspace(0, 1, L)) ** 2
    bands = 0
    for i in range(6):
        a = min(lo * 2 ** (i * 0.7), hi * 0.7); b = min(hi, max(a * 1.6, lo * 2 ** (i * 0.7 + 1)), 20000)
        bands = bands + bp(x, a, b, 2) * np.clip(np.sin(np.pi * (np.linspace(0, 1, L) * 1.3 - i * 0.08)), 0, 1)
    return norm1(bands * e)


def riser(dur=1.6):
    x = tt(dur); e = (x / dur) ** 2.5
    tone = np.sin(2 * np.pi * (200 * x + 600 * x ** 2 / dur))
    return norm1((hp(nz(dur), 2000) * 0.6 + tone * 0.4) * e)


def boom(dur=2.4, f0=40):
    x = tt(dur)
    s = np.sin(2 * np.pi * (f0 * x + 60 * (1 - np.exp(-x * 9)) / 9)) * np.exp(-x * 2.2)
    s += lp(nz(dur), 900) * np.exp(-x * 14) * 0.7
    return norm1(s)


def bell(freqs, dur=1.6, decay=3.0):
    x = tt(dur)
    s = sum(np.sin(2 * np.pi * f * x) * (0.55 ** i) for i, f in enumerate(freqs))
    s += 0.25 * np.sin(2 * np.pi * freqs[0] * 2.76 * x) * np.exp(-x * decay * 3)
    return norm1(s * np.exp(-x * decay) * np.minimum(1, x / 0.003))


def blip(f=1800, dur=0.09, up=1.5):
    x = tt(dur)
    return norm1(np.sin(2 * np.pi * (f * x + f * (up - 1) * x ** 2 / (2 * dur))) * np.exp(-x * 40) * np.minimum(1, x / 0.002))


def click():
    a = np.zeros(int(0.02 * SR)); place(a, hp(nz(0.012), 3000) * np.exp(-tt(0.012) * 400), 0); a += 0.5 * blip(3200, 0.02, 1)[:len(a)]; return norm1(a)


def sparkle(dur=2.0, count=40, lo=2000, hi=6000):
    out = np.zeros(int(dur * SR))
    for k in range(count):
        at = rnd.random() * dur * 0.85
        b = blip(lo + rnd.random() * (hi - lo), 0.12, 1.0) * (0.3 + 0.7 * rnd.random())
        place(out, b, at)
    return norm1(out * np.linspace(1, 0.3, len(out)))


def glitch(dur=1.6):
    out = np.zeros(int(dur * SR))
    for k in range(18):
        at = rnd.random() * dur
        L = rnd.uniform(0.02, 0.09)
        f = rnd.choice([220, 330, 880, 1320, 2600])
        x = tt(L); sq = np.sign(np.sin(2 * np.pi * f * x)) * 0.5
        place(out, sq * np.exp(-x * 20), at, rnd.uniform(0.3, 1))
    return norm1(lp(out, 6000))


def alarm():
    out = np.zeros(int(0.9 * SR))
    for k, f in enumerate([370, 311]):
        x = tt(0.22); s = np.sign(np.sin(2 * np.pi * f * x)) * 0.6 + np.sin(2 * np.pi * f * x)
        place(out, lp(s, 2000) * np.minimum(1, x / 0.01) * np.exp(-x * 4), k * 0.26)
    return norm1(out)


def sweep(dur=1.6):
    x = nz(dur); L = len(x); u = np.linspace(0, 1, L)
    lo = bp(x, 400, 1500); mid = bp(x, 1500, 4000); hi_ = bp(x, 4000, 10000)
    s = lo * np.clip(1 - u * 2, 0, 1) + mid * np.sin(np.pi * u) + hi_ * np.clip(u * 2 - 1, 0, 1)
    return norm1(s * np.sin(np.pi * u))


def charge(dur=1.0):
    x = tt(dur)
    s = sum(np.sin(2 * np.pi * (150 * h * x + 500 * h * x ** 2 / dur)) / h for h in (1, 2, 3))
    return norm1(lp(s, 3000) * (x / dur) ** 1.5)


def add(*sigs):
    out = np.zeros(max(len(x) for x in sigs))
    for x in sigs:
        out[:len(x)] += x
    return out


def projector(dur):
    out = np.zeros(int(dur * SR)); k = 0
    while k / 24 < dur:
        place(out, hp(nz(0.008), 1500) * np.exp(-tt(0.008) * 500), k / 24, 0.5 + 0.5 * rnd.random()); k += 1
    out = lp(out, 5000) + 0.15 * np.sin(2 * np.pi * 50 * tt(dur)) * np.sin(np.pi * np.linspace(0, 1, len(out))) ** 0.2
    return norm1(out * np.clip(tt(dur) / 0.4, 0, 1) * np.clip((dur - tt(dur)) / 0.05, 0, 1))


SFX = {
    "projector": lambda v: projector(TT["black"] - 0.12) * 0.07 * v,
    "cut": lambda v: add(boom(0.7, 70) * 0.35, click() * 0.3) * v,
    "coin": lambda v: add(bell([mtof(96), mtof(100)], 1.0, 5.0) * 0.10, click() * 0.15) * v,
    "stamp": lambda v: add(boom(0.45, 110) * 0.22, lp(nz(0.05), 2500) * np.exp(-tt(0.05) * 80) * 0.15) * v,
    "type": lambda v: add(click() * 0.22, boom(0.12, 160) * 0.06) * v,
    "sparkle": lambda v: sparkle(1.4, 25) * 0.08 * v,
    "rise": lambda v: riser(1.6) * 0.30 * v,
    "tap": lambda v: click() * 0.35 * v,
    "click": lambda v: click() * 0.32 * v,
    "chime": lambda v: bell([mtof(81), mtof(88)], 1.5, 3.2) * 0.12 * v,
    "swipe": lambda v: whoosh(0.5, 800, 9000) * 0.12 * v,
    "success": lambda v: (lambda a: (place(a, bell([mtof(84)], 1.0, 4), 0, 0.12), place(a, bell([mtof(88)], 1.2, 3.5), 0.08, 0.12), place(a, bell([mtof(91)], 1.6, 3), 0.16, 0.13), a)[-1])(np.zeros(int(2 * SR))) * v,
    "tick": lambda v: blip(2600, 0.04, 1.2) * 0.12 * v,
    "boom": lambda v: boom(2.6, 38) * 0.55 * v,
    "dissolve": lambda v: sparkle(2.6, 70) * 0.10 * v,
    "pop": lambda v: blip(900 * v, 0.14, 1.6) * 0.22,
    "swell": lambda v: riser(1.4) * 0.22 * v,
    "blip": lambda v: blip(1500, 0.08, 1.3) * 0.20 * v,
    "zip": lambda v: blip(700, 0.25, 3.0) * 0.10 * v,
    "whoosh": lambda v: whoosh(0.9) * 0.16 * v,
    "hit": lambda v: boom(1.6, 48) * 0.42 * v,
    "slam": lambda v: add(boom(1.2, 55) * 0.35, click() * 0.2) * v,
    "sweep": lambda v: sweep(1.6) * 0.16 * v,
    "alarm": lambda v: alarm() * 0.16 * v,
    "resolve": lambda v: (lambda a: (place(a, bell([mtof(74), mtof(78), mtof(81)], 2.4, 1.6), 0, 0.14), place(a, bell([mtof(86)], 2.4, 1.8), 0.1, 0.08), a)[-1])(np.zeros(int(2.6 * SR))) * v,
    "glitch": lambda v: glitch(1.8) * 0.10 * v,
    "unfold": lambda v: sparkle(1.4, 30, 1500, 4500) * 0.09 * v,
    "morph": lambda v: add(sparkle(1.6, 45, 1800, 7000) * 0.09, whoosh(1.2, 200, 4000) * 0.10) * v,
    "charge": lambda v: charge(1.0) * 0.12 * v,
    "alert": lambda v: blip(1250, 0.07, 1.0) * 0.06 * v,
    "drop": lambda v: add(boom(2.0, 34) * 0.4, whoosh(1.0, 100, 2000) * 0.1) * v,
    "final": lambda v: (boom(3.2, 36) * 0.5) * v,
    "tag": lambda v: bell([mtof(77), mtof(84)], 2.2, 2.2) * 0.10 * v,
}
for s in cue["sfx"]:
    f = SFX.get(s["k"])
    if f is not None:
        place(fx, f(s["v"]), s["t"])

# ---------- reverb ----------
def ir(dur=2.8, seed=3):
    r = np.random.default_rng(seed); x = np.arange(int(dur * SR)) / SR
    return lp(r.standard_normal(len(x)), 6000) * np.exp(-x * 2.4) * 0.02


IRL, IRR = ir(seed=3), ir(seed=4)
def verb(x, irv):
    return fftconvolve(x, irv)[:n]


# ---------- duck + mix ----------
win = int(0.05 * SR)
c = np.cumsum(np.concatenate([[0], voice ** 2]))
rms = np.sqrt(np.maximum(0, (c[win:] - c[:-win]) / win)); rms = np.concatenate([rms, np.zeros(n - len(rms))])
duck = 1 - 0.55 * np.clip(rms / rms.max() * 4, 0, 1)
duck = np.convolve(duck, np.ones(4800) / 4800, mode="same")

mL = padL * 0.10 + arpL * 0.07 + sub * 0.12 + drums * 0.10
mR = padR * 0.10 + arpR * 0.07 + sub * 0.12 + drums * 0.10
mL *= duck; mR *= duck
sendL = mL * 0.5 + fx * 0.6 + voice * 0.05
sendR = mR * 0.5 + fx * 0.6 + voice * 0.05
wetL, wetR = verb(sendL, IRL), verb(sendR, IRR)
fade = np.clip(t / 0.3, 0, 1) * np.clip((END - t) / 0.8, 0, 1)
L = (voice + mL + fx * 0.9 + wetL * 0.9) * fade
R = (voice + mR + fx * 0.9 + wetR * 0.9) * fade
mix = np.stack([L, R], 1)[: int(END * SR)]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix *= 0.93 / np.abs(mix).max()
with wave.open("mix.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("mix.wav written", round(END, 2), "s")

subprocess.run([FF, "-y", "-v", "error", "-i", "video.mp4", "-i", "mix.wav", "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-maxrate", "14M", "-bufsize", "28M",
                "-profile:v", "high", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-af", "loudnorm=I=-14:TP=-1.0:LRA=11",
                "-shortest", "-movflags", "+faststart", OUT], check=True)
print(OUT, "written")
