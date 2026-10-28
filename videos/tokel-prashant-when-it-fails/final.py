"""Final: mix voice + music bed + graphics sounds, then composite camera + graphics frames into the delivery mp4.
    python -I -X utf8 final.py   -> renders/final.mp4, renders/final.srt
Music (the published Antier video's track) sits ~12 dB under the voice in pauses and ducks a further 6 dB while he speaks;
it comes up to full for the intro and the end card. Master: -14 LUFS, true-peak safe after AAC.
"""
import json
import subprocess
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


def rms_db(x):
    return 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)


v, _ = sf.read(HERE / "work/voice.wav", dtype="float32")
voice = np.zeros((N, 2), np.float32)
a = int(INTRO * SR); voice[a:a + len(v)] = np.repeat(v[:, None], 2, 1)[:N - a]
# vocal rider (Rohit: "mean losing your asset" was low): 0.6 s level while he speaks, pulled toward his median,
# up to +5 dB / down to -2 dB, smoothed over 0.35 s so it never pumps
_w = int(.6 * SR); _e = np.sqrt(np.convolve(voice[:, 0] ** 2, np.ones(_w) / _w, mode="same")); _d = 20 * np.log10(_e + 1e-9)
_sp = _d > -40
_g = np.where(_sp, np.clip(np.median(_d[_sp]) - _d, -2, 5), 0.0)
_k = int(.35 * SR); _g = np.convolve(_g, np.ones(_k) / _k, mode="same")
voice *= (10 ** (_g / 20))[:, None].astype(np.float32)
music = fit(*sf.read(HERE / "music/antier_bed.wav", dtype="float32")[:1], N, sf.info(HERE / "music/antier_bed.wav").samplerate)   # the Antier video's own track (Rohit's pick)
sfx = fit(sf.read(HERE / "music/sfx.wav", dtype="float32")[0], N, sf.info(HERE / "music/sfx.wav").samplerate)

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
gain = bed * 10 ** (-6 * duck / 20)
# intro and end card: no voice, the music carries (ramps over .6 s)
t = np.arange(N) / SR
full = 10 ** ((v_db - 4 - m_db) / 20)
lift = np.clip(1 - (t - (INTRO - .3)) / .6, 0, 1) + np.clip((t - (endIn - .2)) / .6, 0, 1)
gain = gain + (full - gain) * np.clip(lift, 0, 1)
mix = voice + music * gain[:, None] + sfx * 10 ** (6 / 20)
print(f"voice {v_db:.1f} dB rms, bed gain {20 * np.log10(bed):.1f} dB")
raw = HERE / "work/mix_raw.wav"
sf.write(raw, mix / max(np.abs(mix).max(), 1e-6) * .9, SR, subtype="FLOAT")

chain = "loudnorm=I=-14:TP=-2:LRA=9"
p1 = subprocess.run([FF, "-hide_banner", "-i", str(raw), "-af", chain + ":print_format=json", "-f", "null", "-"],
                    capture_output=True, text=True).stderr
js = json.loads(p1[p1.rindex("{"):p1.rindex("}") + 1])
ln = (f"{chain}:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
      f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
master = HERE / "work/mix.wav"
subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(raw), "-af",
                ln + ",volume=0.8dB,aresample=192000,alimiter=limit=0.79:level=false,aresample=48000", "-ar", "48000",
                str(master)], check=True)

# subtitles file for YouTube upload (same text and timing as the burned-in captions)
def ts(x):
    h, r = divmod(x, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)):03d}".replace(",1000", ",999")


srt = HERE / "renders/final.srt"
subs = sorted([(c[0], c[1], c[2]) for c in TL["captions"]] +
              [(c["words"][0][1], c["words"][-1][1] + .8, " ".join(x[0] for x in c["words"])) for c in TL["cards"]])
srt.write_text("".join(f"{i}\n{ts(a)} --> {ts(b)}\n{txt}\n\n" for i, (a, b, txt) in enumerate(subs, 1)), encoding="utf8")

# picture: black base, camera from INTRO, graphics frames on top
dst = HERE / "renders/final.mp4"
nfr = int(round(END * FPS))
fc = (f"color=c=black:s=1920x1080:r={FPS}:d={END}[base];"
      f"[0:v]curves=all='0/0 0.25/0.22 0.5/0.5 0.75/0.79 1/1',selectivecolor=correction_method=relative:reds='0.16 -0.12 -0.04 0':yellows='0.06 -0.08 0 0',eq=saturation=0.95,vignette=angle=0.42:mode=forward,tpad=start_duration=1.2:start_mode=clone:stop_duration=2.0:stop_mode=clone,setpts=PTS+{INTRO - 1.2}/TB[cam];"   # hold first/last frame under the wipes
      f"[base][cam]overlay=eof_action=pass[bc];"
      f"[1:v]format=rgba[g];[bc][g]overlay=format=auto,format=yuv420p[v]")
subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(HERE / "renders/camera.mp4"),
                "-framerate", str(FPS), "-i", str(HERE / "work/ovl/%05d.png"), "-i", str(master),
                "-filter_complex", fc, "-map", "[v]", "-map", "2:a", "-frames:v", str(nfr),
                "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-c:a", "aac", "-b:a", "320k", "-shortest", "-movflags", "+faststart", str(dst)], check=True)
print("wrote", dst, "and", srt)
