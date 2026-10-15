"""PREMIUM soundtrack for a paper reel (copied into the reel folder as audio.py by setup_premium.py).

python audio.py [out.mp4]      (run inside the reel folder, after render.py wrote timeline.json + video.mp4)

- Voice: the same clarity chain as the classic audio.py (high-pass, mud cut, presence, de-esser, compression), mono, centred.
- Music: warm stereo bed in 96 BPM: detuned pad, kalimba/marimba plucks, round bass, and light percussion (soft kick,
  shaker, rim) whose density follows each scene's energy (how many sound cues the scene has); calmer on lesson/end.
- Foley: every cue gets a random pitch (+-2 semitones) and level (+-2.5 dB) so repeats never sound identical; pops get
  a paper tick on top; paper rustles are crinkle textures. Transitions (tr_slide / tr_tear / tr_whip / tr_turn) and
  camera punch-ins (swish) get matched whooshes that pan with the motion.
- Soft stereo room tone under everything; stereo width on music and foley only.
- Ducking: music and foley dip while he speaks. Master: two-pass loudnorm to -14 LUFS integrated, -1.5 dBTP.
"""
import json
import re
import subprocess
import sys
import wave

import imageio_ffmpeg
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

FF = imageio_ffmpeg.get_ffmpeg_exe()
OUT = sys.argv[1] if len(sys.argv) > 1 else "premium-reel.mp4"
SR = 48000
cue = json.load(open("timeline.json"))
T, END, SCN = cue["T"], cue["end"], cue["scenes"]
n = int(END * SR) + SR
rnd = np.random.default_rng(7)

sos = lambda kind, f: butter(2, f, kind, fs=SR, output="sos")
lp = lambda x, f: sosfilt(sos("lp", f), x)
hp = lambda x, f: sosfilt(sos("hp", f), x)
bp = lambda x, a, b: sosfilt(sos("bp", [a, b]), x)
tt = lambda d: np.arange(int(d * SR)) / SR
nzz = lambda d: rnd.standard_normal(int(d * SR))
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
smooth = lambda x, w: np.convolve(x, np.ones(w) / w, mode="same")
db = lambda x: 10 ** (x / 20)


def place(dst, sig, at, g=1.0, pan=0.0):
    """Add a mono (or stereo) signal into a stereo bus at time `at`, constant-power pan -1..1."""
    i = int(at * SR)
    if sig.ndim == 1:
        a = (pan + 1) * np.pi / 4; sig = np.stack([sig * np.cos(a), sig * np.sin(a)], 1) * np.sqrt(2)
    if i >= len(dst) or i + len(sig) <= 0:
        return
    a, b = max(i, 0), min(len(dst), i + len(sig))
    dst[a:b] += g * sig[a - i:b - i]


def env(d, a=0.003, r=0.1):
    x = tt(d); return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / r)


def pan_sweep(sig, p0, p1):
    p = np.linspace(p0, p1, len(sig)); a = (p + 1) * np.pi / 4
    return np.stack([sig * np.cos(a), sig * np.sin(a)], 1) * np.sqrt(2)


def vary(sig, semis=2.0, gain_db=2.5):
    """Random pitch (resample) and level so repeated sounds are never identical."""
    f = 2 ** (rnd.uniform(-semis, semis) / 12)
    idx = np.arange(0, len(sig) - 1, f)
    return np.interp(idx, np.arange(len(sig)), sig) * db(rnd.uniform(-gain_db, gain_db))


# ---------- voice: the same clarity chain as the classic audio.py ----------
raw = subprocess.run([FF, "-v", "error", "-i", "voice.mp3", "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
v = np.frombuffer(raw, np.int16).astype(np.float64) / 32768
voice = np.zeros(n); voice[:min(n, len(v))] = v[:n]
voice = hp(voice, 85)
voice = voice - 0.3 * bp(voice, 180, 420)
voice = voice + 0.45 * bp(voice, 1800, 4500)
s_band = bp(voice, 5000, 9500)
s_env = smooth(np.abs(s_band), 240) + 1e-6
voice = voice - s_band * np.clip(1 - (0.02 / s_env), 0, 0.6)
e = np.sqrt(smooth(voice ** 2, 480)) + 1e-6
gain = np.minimum(1, (0.08 / e) ** 0.6)
voice = voice * smooth(gain, 960)
voice *= 0.9 / np.abs(voice).max()
vact = np.clip(smooth(np.abs(voice), 4800) / (smooth(np.abs(voice), 4800).max() * 0.25), 0, 1)
speech = vact > 0.5
v_rms = np.sqrt(np.mean(voice[speech] ** 2)) if speech.any() else 0.1

# ---------- scene energy: sound cues per second in each scene (transitions and camera moves not counted) ----------
plain = [c for c in cue["sfx"] if not c["k"].startswith("tr_") and c["k"] != "swish"]
dens = []
for s in SCN:
    k = sum(1 for c in plain if s["t0"] <= c["t"] < s["t1"]); dens.append(k / max(1.0, s["t1"] - s["t0"]))
dens = np.array(dens); en = np.clip((dens - dens.min()) / (np.ptp(dens) + 1e-6), 0, 1) * 0.6 + 0.3
en[0] = max(en[0], 0.75)                                   # the hook always has drive
for i, s in enumerate(SCN):
    if s["id"] in ("lesson", "end") or i >= len(SCN) - 2:
        en[i] = min(en[i], 0.3)                          # calmer close
def scene_i(t):
    k = 0
    for i, s in enumerate(SCN):
        if t >= s["t0"]: k = i
    return k

# ---------- music: warm layered bed ----------
CH = {"Am": [57, 60, 64], "F": [53, 57, 60], "C": [55, 60, 64], "G": [55, 59, 62], "Dm": [57, 62, 65], "Em": [55, 59, 64]}
ROOT = {"Am": 45, "F": 41, "C": 48, "G": 43, "Dm": 50, "Em": 40}
PROG = [["Am", "F", "C", "G"], ["F", "C", "G", "Am"], ["C", "G", "Am", "F"], ["Dm", "Am", "F", "G"], ["Am", "Em", "F", "G"]]
BEAT = 60 / 96; BAR = 4 * BEAT
music = np.zeros((n, 2)); drums = np.zeros((n, 2))
nbars = int(END / BAR) + 1
def chord_of_bar(b):
    t = b * BAR; si = scene_i(t + 0.01)
    if SCN[si]["id"] == "end" or t > END - 2 * BAR:
        return ["F", "G", "C", "C"][b % 4]
    return PROG[si % len(PROG)][b % 4]

def pad_note(f, d, det):
    x = tt(d); s = np.zeros(len(x))
    for k in range(1, 7):
        s += np.sin(2 * np.pi * f * k * det * x + k) / k ** 1.3
    a = np.minimum(1, x / 0.7) * np.minimum(1, (d - x) / 0.9)
    return lp(s * a, 1400)

def kalimba(f, d=0.9):
    x = tt(d)
    return (np.sin(2 * np.pi * f * x) + 0.22 * np.sin(2 * np.pi * 2.76 * f * x) * np.exp(-x / 0.05) + 0.08 * np.sin(2 * np.pi * 5.4 * f * x) * np.exp(-x / 0.02)) * env(d, 0.003, 0.22)

for b in range(nbars):
    t0 = b * BAR
    if t0 > END - 0.5: break
    ch = chord_of_bar(b); e_ = en[scene_i(t0 + 0.01)]
    for m in CH[ch]:                                           # pad: detuned left/right for width
        d = BAR + 1.0
        L = pad_note(mtof(m), d, 1.0 - 0.0025); R = pad_note(mtof(m), d, 1.0 + 0.0025)
        place(music, np.stack([L, R], 1), t0 - 0.3, 0.035)
    for k in range(8):                                         # plucks: 8th notes, thinned when the scene is calm
        tk = t0 + k * BEAT / 2
        if tk > END - 0.8: break
        if rnd.random() > 0.35 + 0.65 * e_ and k % 2: continue
        notes = CH[ch] + [CH[ch][0] + 12]
        m = notes[[0, 2, 1, 3, 2, 1, 3, 2][k]] + 12
        place(music, vary(kalimba(mtof(m)), 0.0, 1.5), tk + rnd.uniform(-0.006, 0.006), 0.055 * (1 if k % 2 == 0 else 0.7), pan=[-0.35, 0.35][k % 2])
    for k in (0, 2) + ((3.5,) if e_ > 0.6 else ()):          # bass
        tk = t0 + k * BEAT
        if tk > END - 0.8: break
        x = tt(0.9); f = mtof(ROOT[ch]); s = np.tanh(1.6 * (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(4 * np.pi * f * x))) * env(0.9, 0.006, 0.35)
        place(music, lp(s, 320), tk, 0.11)
    for k in range(16):                                        # percussion follows the scene energy
        tk = t0 + k * BEAT / 4
        if tk > END - 1.0: break
        e_k = en[scene_i(tk)]
        if k % 8 == 0 and e_k > 0.35:
            x = tt(0.3); f = 48 + 70 * np.exp(-x / 0.03); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.3, 0.002, 0.11)
            place(drums, s, tk, 0.16 * e_k)
        if k % 8 == 4 and e_k > 0.55:
            s = bp(nzz(0.09), 1200, 5000) * env(0.09, 0.001, 0.025) + 0.3 * np.sin(2 * np.pi * 1750 * tt(0.09)) * env(0.09, 0.001, 0.012)
            place(drums, s, tk, 0.05 * e_k, pan=-0.25)
        if e_k > 0.3:
            acc = [1, 0.35, 0.6, 0.35][k % 4]
            place(drums, hp(nzz(0.06), 7000) * env(0.06, 0.004, 0.018), tk + rnd.uniform(0, 0.008), 0.03 * acc * e_k * db(rnd.uniform(-2, 2)), pan=0.3)
# final ring
x = tt(3.0)
for m in [48, 55, 60, 64, 67]:
    place(music, np.sin(2 * np.pi * mtof(m) * x) * env(3.0, 0.01, 0.9), END - 2.2, 0.03, pan=rnd.uniform(-0.4, 0.4))

# warm it up, glue, stereo reverb, a little width
music = np.stack([lp(music[:, c], 6500) for c in (0, 1)], 1); music = np.tanh(music * 2.0) / 2.0
music += drums
ir_len = int(1.8 * SR); irs = []
for c in range(2):
    ir = rnd.standard_normal(ir_len) * np.exp(-tt(1.8) / 0.38); ir = lp(ir, 5000); irs.append(ir / np.sqrt(np.sum(ir ** 2)) * 0.5)
wet = np.stack([fftconvolve(music[:, 0] + music[:, 1], irs[c])[:n] for c in (0, 1)], 1) * 0.5
music = music + 0.28 * wet
mid, side = (music[:, 0] + music[:, 1]) / 2, (music[:, 0] - music[:, 1]) / 2 * 1.3
music = np.stack([mid + side, mid - side], 1)
m_rms = np.sqrt(np.mean(music ** 2)) + 1e-9
music *= v_rms * db(-19) / m_rms                               # bed about 19 dB under the voice before ducking

# ---------- foley ----------
def crinkle(d, lo=1500, hi=7500, dens=900):
    # smooth airy brush, no impulses: the old crackle read as a weird "chrr" (Rohit, 2026-10-14)
    x = tt(d); tex = lp(bp(rnd.standard_normal(len(x)), lo * 0.4, min(hi * 0.45, SR / 2 - 100)), 2500)
    return tex * np.sin(np.pi * x / d) ** 1.5 * 0.45

def whoosh(d, f0, f1, q=0.35, peak=0.6):
    """noise swept through a moving band: blocks of bandpassed noise crossfaded along the sweep"""
    x = tt(d); out = np.zeros(len(x)); N = 10; base = rnd.standard_normal(len(x))
    for i in range(N):
        fc = f0 * (f1 / f0) ** (i / (N - 1)); band = bp(base, fc * (1 - q), min(fc * (1 + q), SR / 2 - 100))
        c = (i + 0.5) / N; w = np.exp(-((x / d - c) ** 2) / (2 * (0.6 / N) ** 2)); out += band * w
    shape = np.where(x / d < peak, (x / d / peak) ** 1.6, ((1 - x / d) / (1 - peak)) ** 1.2)
    return out * shape

def paper_tick():
    return hp(nzz(0.02), 3500) * env(0.02, 0.0005, 0.005)

def sfx(k):
    if k == "paper":
        return crinkle(rnd.uniform(0.35, 0.5)) * 0.9
    if k == "slap":
        return lp(nzz(0.09), 3500) * env(0.09, 0.0005, 0.018) * 1.2 + np.sin(2 * np.pi * 110 * tt(0.09)) * env(0.09, 0.001, 0.03) * 0.6
    if k == "thud":
        x = tt(0.45); f = 55 + 130 * np.exp(-x / 0.025)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.45, 0.001, 0.12) + 0.6 * lp(nzz(0.45), 1800) * env(0.45, 0.001, 0.04)
    if k == "pop":
        x = tt(0.18); f = 380 + 600 * np.exp(-x / 0.015); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(0.18, 0.001, 0.05)
        s[:len(paper_tick())] += 0.5 * paper_tick(); return s
    if k == "tick2":
        return np.sin(2 * np.pi * 1700 * tt(0.07)) * env(0.07, 0.001, 0.014)
    if k == "stretch":
        x = tt(0.6); f = 300 + 200 * np.sin(x * 14); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / 0.6) * 0.35
    if k == "slide":
        return crinkle(0.8, 600, 3200, 400) * 0.6
    if k == "marker":
        return lp(whoosh(0.45, 700, 1800, 0.35, 0.5), 2500) * 0.3
    if k == "sputter":
        out = np.zeros(int(1.0 * SR))
        for i in range(5):
            s = lp(nzz(0.12), 600) * env(0.12, 0.002, 0.04); a = int(i * 0.17 * SR); out[a:a + len(s)] += s[:len(out) - a]
        return out
    if k == "chime":
        out = np.zeros(int(1.3 * SR))
        for i, m in enumerate([79, 84, 88]):
            s = np.sin(2 * np.pi * mtof(m) * tt(1.1)) * env(1.1, 0.002, 0.3); a = int(i * 0.08 * SR); out[a:a + len(s)] += s[:len(out) - a]
        return out * 0.5
    return None

fx = np.zeros((n, 2))
_last = {}
for c in sorted(cue["sfx"], key=lambda c: c["t"]):
    k, t0, g = c["k"], c["t"], c["g"]
    if not k.startswith("tr_") and t0 - _last.get(k, -9) < 0.3:
        continue                            # no rapid-fire repeats of one sound
    _last[k] = t0
    if k == "tr_slide":                     # page slides in: airy sweep right->left, paper scrape, soft landing
        w = whoosh(0.55, 500, 2600, 0.4, 0.55) * 0.8 + crinkle(0.55, 1500, 6000, 300) * 0.35
        place(fx, pan_sweep(w, 0.6, -0.3), t0 - 0.05, 0.3 * g); place(fx, vary(sfx("slap")), t0 + 0.42, 0.06 * g)
    elif k == "tr_tear":                    # torn-paper wipe: dense crackle with a body, wide
        # no crackle: Rohit (2026-10-14) found the ripping "chrr" sound weird, so a torn wipe gets a soft paper slide
        w = whoosh(0.55, 400, 2200, 0.4, 0.55) * 0.8
        place(fx, pan_sweep(w, -0.5, 0.5), t0 - 0.05, 0.26 * g); place(fx, vary(sfx("slap")), t0 + 0.42, 0.05 * g)
    elif k == "tr_whip":                    # camera whip-pan: fast resonant whoosh panning with the move
        w = whoosh(0.5, 350, 4200, 0.25, 0.5)
        place(fx, pan_sweep(w, 0.8, -0.8), t0 - 0.06, 0.42 * g)
    elif k == "tr_turn":                    # page turn: air push, flutter, flap
        x = tt(0.65); air = lp(nzz(0.65), 450) * np.sin(np.pi * x / 0.65) ** 2 * 1.6
        flut = hp(nzz(0.65), 2500) * (0.5 + 0.5 * np.sin(2 * np.pi * 22 * x)) * np.sin(np.pi * x / 0.65) * 0.5
        place(fx, pan_sweep(air + flut, -0.5, 0.4), t0, 0.3 * g); place(fx, vary(sfx("slap")), t0 + 0.55, 0.07 * g)
    elif k == "swish":                      # camera punch-in: a soft breath of air
        place(fx, pan_sweep(lp(whoosh(0.7, 250, 1400, 0.5, 0.7), 2500), -0.2, 0.2), t0 - 0.15, 0.14 * min(1.0, g))
    elif k.startswith("tr_"):
        continue
    else:
        s = sfx(k)
        if s is None: continue
        if k != "chime": s = vary(s)
        else: s = s * db(rnd.uniform(-1.5, 1.5))
        place(fx, s, t0 + rnd.uniform(-0.004, 0.004), 0.28 * g * 0.8, pan=rnd.uniform(-0.3, 0.3))
ir = rnd.standard_normal(int(0.5 * SR)) * np.exp(-tt(0.5) / 0.08); ir = lp(ir, 6000); ir /= np.sqrt(np.sum(ir ** 2)) * 6
fx = fx + np.stack([fftconvolve(fx[:, c], np.roll(ir, 37 * c))[:n] for c in (0, 1)], 1)

# ---------- room tone ----------
room = np.stack([lp(hp(rnd.standard_normal(n), 60), 900) for _ in range(2)], 1)
room *= v_rms * db(-52) / (np.sqrt(np.mean(room ** 2)) + 1e-9)

# ---------- mix ----------
duck = smooth(1 - 0.58 * vact, 9600)[:, None]
# per-reel options in audio_settings.json (all optional; without the file the mix is the default one):
#   "fx_speech_db": extra dB on foley + whooshes while he speaks (e.g. -3; gaps unchanged)
#   "music_max_db": music under speech must stay at least this far below the voice (e.g. -22)
import os
OPT = json.load(open("audio_settings.json")) if os.path.exists("audio_settings.json") else {}
fx_under = 0.7 * db(OPT.get("fx_speech_db", 0.0))
fxd = smooth(1 - (1 - fx_under) * vact, 4800)[:, None]
if "music_max_db" in OPT:
    _m = 20 * np.log10(np.sqrt(np.mean((music * duck)[speech] ** 2)) + 1e-12) - 20 * np.log10(v_rms)
    if _m > OPT["music_max_db"] - 0.5: music *= db(OPT["music_max_db"] - 0.5 - _m)
rms = lambda x, m: 20 * np.log10(np.sqrt(np.mean(x[m] ** 2)) + 1e-12)
gap = vact < 0.05
print(f"levels vs voice (speech RMS): music under speech {rms(music * duck, speech) - rms(voice, speech):.1f} dB, "
      f"music in gaps {rms(music * duck, gap) - rms(voice, speech):.1f} dB, foley under speech {rms(fx * fxd, speech) - rms(voice, speech):.1f} dB, "
      f"room {rms(room, speech) - rms(voice, speech):.1f} dB")
mix = voice[:, None] * np.ones((1, 2)) + music * duck + fx * fxd + room
fo = np.ones(n); a = int((END - 0.6) * SR); fo[a:] = np.clip(1 - np.arange(n - a) / (0.6 * SR), 0, 1); fi = np.clip(np.arange(n) / (0.03 * SR), 0, 1)
mix *= (fo * fi)[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix *= 0.89 / np.abs(mix).max()


def write(x):
    with wave.open("mix.wav", "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def measure():
    r = subprocess.run([FF, "-hide_banner", "-i", "mix.wav", "-af", LN + ":print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    return json.loads(re.findall(r"\{[^{}]*\}", r.stderr)[-1])


def limit(x, thr):
    """true-peak-aware limiter: 4x oversampled peak detection, 3 ms look-ahead, smooth release"""
    from scipy.ndimage import minimum_filter1d
    from scipy.signal import resample_poly
    pk = np.max(np.abs(resample_poly(x, 4, 1, axis=0)), axis=1).reshape(-1, 4).max(1)[:len(x)]
    g = np.minimum(1, thr / np.maximum(pk, 1e-9))
    g = minimum_filter1d(g, int(0.003 * SR) * 2 + 1)
    g = np.convolve(g, np.ones(int(0.002 * SR)) / int(0.002 * SR), mode="same")
    rel = np.exp(-1 / (0.06 * SR)); gg = g.copy()
    for i in range(1, len(gg)):                    # release: gain recovers slowly, attacks instantly
        if gg[i] > gg[i - 1]: gg[i] = gg[i - 1] * rel + gg[i] * (1 - rel)
    return x * gg[:, None]


# ---------- master: two-pass loudnorm (-14 LUFS, -1.5 dBTP with ~0.8 dB left for the AAC encoder), mux ----------
LN = "loudnorm=I=-14:TP=-1.5:LRA=11"
write(mix); m = measure()
gain_db = -14 - float(m["input_i"])
if float(m["input_tp"]) + gain_db > -2.3:            # peaks would land above -2.3 dBTP after the linear gain: limit them first
    mix = limit(mix, db(-2.3 - gain_db - 0.2)); write(mix); m = measure()
ln2 = (f"{LN}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
       f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run([FF, "-y", "-v", "error", "-i", "video.mp4", "-i", "mix.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "19",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-af", ln2, "-ar", "48000", "-c:a", "aac", "-b:a", "256k", "-shortest", OUT], check=True)
print("written", OUT)
