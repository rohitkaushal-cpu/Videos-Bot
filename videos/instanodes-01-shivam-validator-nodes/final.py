"""Final: mix voice + music bed + graphics sounds, then composite camera + graphics frames into the delivery mp4.
    python -I -X utf8 final.py   -> renders/final.mp4, renders/final.srt
Music (the published Antier video's track) sits ~12 dB under the voice in pauses and ducks a further 6 dB while he speaks;
it comes up to full for the intro and the end card. Master: -14 LUFS, true-peak safe after AAC.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
TL = json.load(open(HERE / "film/timeline.json", encoding="utf8"))
SR, FPS = 48000, 30
INTRO, END = TL["INTRO"], TL["END"]
endIn = END - TL["OUTRO_LEN"]
N = int(round(END * FPS)) * SR // FPS


def fit(x, n, sr=SR):
    assert sr == SR, f"stem is {sr} Hz, mix is {SR} Hz"
    return np.pad(x, ((0, max(0, n - len(x))), (0, 0)))[:n]


def movavg(x, w):
    """Same as np.convolve(x, ones(w)/w, 'same'), via a running sum (the direct convolution took minutes)."""
    c = np.cumsum(np.concatenate([np.zeros(w // 2 + 1), x, np.zeros(w)]))
    return (c[w:w + len(x)] - c[:len(x)]) / w


def rms_db(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


v, _ = sf.read(HERE / "work/voice.wav", dtype="float32")
voice = np.zeros((N, 2), np.float32)
# v5: the same warp as comp.py: the first 0.5 s of voice (the long "I'm") plays 1.5x, pitch kept, landing at +0.167 s,
# so it ends at +0.5 s exactly where the picture rejoins real time
from pedalboard import time_stretch
h = int(.5 * SR); head = time_stretch(v[:h][None, :].astype(np.float32), SR, 1.5)[0][:int(h / 1.5)]
xf = int(.01 * SR); head[-xf:] *= np.linspace(1, 0, xf); tail = v[h:].copy(); tail[:xf] *= np.linspace(0, 1, xf)
a = int(INTRO * SR); a0 = a + int(.5 * SR) - len(head)
voice[a0:a0 + len(head), :] = head[:, None]
voice[a + h:a + h + len(tail)] = np.repeat(tail[:, None], 2, 1)[:N - a - h]
# vocal rider (Rohit: "mean losing your asset" was low): 0.6 s level while he speaks, pulled toward his median,
# up to +5 dB / down to -2 dB, smoothed over 0.35 s so it never pumps
_w = int(.6 * SR); _e = np.sqrt(np.maximum(movavg(voice[:, 0].astype(np.float64) ** 2, _w), 0)); _d = 20 * np.log10(_e + 1e-9)
_sp = _d > -40
_g = np.where(_sp, np.clip(np.median(_d[_sp]) - _d, -2, 5), 0.0)
_k = int(.35 * SR); _g = movavg(_g, _k)
voice *= (10 ** (_g / 20))[:, None].astype(np.float32)
music = fit(*sf.read(HERE / "music/antier_bed.wav", dtype="float32")[:1], N, sf.info(HERE / "music/antier_bed.wav").samplerate)   # the Antier video's own track (Rohit's pick)
sfx = fit(sf.read(HERE / "music/sfx.wav", dtype="float32")[0], N, sf.info(HERE / "music/sfx.wav").samplerate)
# v2: carve the voice's consonant band out of the bed (with the bed in, Whisper heard "validator" as "evaluator")
from pedalboard import PeakFilter, Pedalboard
music = Pedalboard([PeakFilter(3000, -5, .7), PeakFilter(1200, -2.5, .9)])(music.T.copy(), SR).T.copy()

# voice activity envelope -> ducking (30 ms attack, 450 ms release)
hop = int(.01 * SR)
e = np.sqrt(np.convolve(voice[:, 0] ** 2, np.ones(hop * 5) / (hop * 5), mode="same"))[::hop]
speak = (20 * np.log10(e + 1e-9) > -38).astype(float)
g = np.zeros_like(speak); cur = 0.0
for i, s in enumerate(speak):
    k = .3 if s > cur else .022
    cur += (s - cur) * k; g[i] = cur
duck = np.interp(np.arange(N) / hop, np.arange(len(g)), g)

# levels: measure the voice and the bed over the talking section, set the bed 8 dB under the voice in pauses
talk = slice(int((INTRO + 1) * SR), int((endIn - 1) * SR))
talking = np.repeat(speak, hop)[:N][talk] > .5
v_db = rms_db(voice[talk][talking])                       # voice level while he is actually speaking
m_db = rms_db(music[talk])
bed = 10 ** ((v_db - 12 - m_db) / 20)            # v3: 4 dB lower than v2 (Rohit: hear Prashant clearly)
gain = bed * 10 ** (-10 * duck / 20)                     # v2: ducks 10 dB under his voice (was 6)
# intro and end card: no voice, the music carries (ramps over .6 s)
t = np.arange(N) / SR
full = 10 ** ((v_db - 4 - m_db) / 20)
lift = np.clip(1 - (t - (INTRO - .3)) / .6, 0, 1) + np.clip((t - (endIn - .2)) / .6, 0, 1)
gain = gain + (full - gain) * np.clip(lift, 0, 1)
mix = voice + music * gain[:, None] + sfx * 10 ** (6 / 20)
print(f"voice {v_db:.1f} dB rms, bed gain {20 * np.log10(bed):.1f} dB")
raw = HERE / "work/mix_raw.wav"
sf.write(raw, mix / max(np.abs(mix).max(), 1e-6) * .9, SR, subtype="FLOAT")

# v3: plain gain to -14 LUFS, then a 4x-oversampled limiter at -1.5 dBTP that only touches peaks. (loudnorm fell back
# to its "dynamic" mode on this voice and squashed it.) The limiter's gain loss is measured and made up in a second pass.
def integrated(path):
    e = subprocess.run([FF, "-hide_banner", "-i", str(path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(e[e.rindex("I:"):].split()[1])


master = HERE / "work/mix.wav"
LIM = ",aresample=192000,alimiter=limit=0.84:attack=1:release=60:level=false,aresample=48000"
g = -14 - integrated(raw)
for _ in range(2):
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(raw), "-af", f"volume={g:.2f}dB" + LIM, "-ar", "48000", str(master)], check=True)
    g += -14 - integrated(master)

# subtitles file for YouTube upload (same text and timing as the burned-in captions)
def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}".replace(",1000", ",999")


srt = HERE / "renders/final.srt"
subs = sorted((c[0], c[1], c[2]) for c in TL["captions"])      # v2: every spoken line is a caption (cards are headings)
srt.write_text("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{txt}\n\n" for i, (a, b, txt) in enumerate(subs, 1)), encoding="utf8")

# picture (v2): graded camera, full frame or split inset, graphics on top -> comp.py
dst = HERE / "renders/final.mp4"
if os.environ.get("AUDIO_ONLY"):                              # swap the new mix into the existing picture
    tmp = HERE / "renders/final_tmp.mp4"
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(dst), "-i", str(master), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(dst); print("audio swapped into", dst); raise SystemExit
subprocess.run([sys.executable, "-I", "-X", "utf8", str(HERE / "comp.py"), "final", str(master), str(dst)], check=True)
print("wrote", dst, "and", srt)
