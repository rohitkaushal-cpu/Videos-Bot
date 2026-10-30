"""Vertical (9:16) camera cut from edl.json, single front camera.
HLG 4K portrait (2160x3840 after autorotate) -> Rec.709 1080x1920, framing by zoom factor.
    python -I -X utf8 edit.py   -> renders/camera.mp4, work/voice.wav, work/cut16k.wav, work/plan.json
Audio: the same ranges from each clip's 48 kHz track, 8 ms crossfade at every join, then the voice chain at -14 LUFS.
"""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
E = json.load(open(HERE / "edl.json", encoding="utf8"))
FPS, SR, W, H = 30, 48000, 1080, 1920
SEG = HERE / "work" / "seg"; SEG.mkdir(parents=True, exist_ok=True)
OUT = HERE / "renders"; OUT.mkdir(exist_ok=True)

TONE = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
        "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


def plan():
    """Frame-exact cut times per take (no drift), for caption anchoring in timeline.py."""
    out, f0 = [], 0
    for tk in E["takes"]:
        n = round((tk["out"] - tk["in"]) * FPS)
        out.append({"clip": tk["clip"], "in": round(tk["in"], 3), "out": round(tk["out"], 3),
                    "fr": tk["fr"], "beat": tk["beat"], "n": n,
                    "cut_start": round(f0 / FPS, 4), "cut_end": round((f0 + n) / FPS, 4)})
        f0 += n
    return out


def render_shot(i, s):
    z = E["framing"][s["fr"]]["z"]
    src = E["clips"][s["clip"]]["front"]
    if z == 1.0:
        vf = f"{TONE},scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS}"
    else:
        vf = (f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})/2,{TONE},"
              f"scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS}")
    dst = SEG / f"{i:03d}.mp4"
    subprocess.run([FF, "-loglevel", "error", "-y", "-ss", f"{s['in']:.3f}", "-i", src, "-frames:v", str(s["n"]),
                    "-an", "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", str(FPS), str(dst)],
                   check=True)
    return dst


def build_audio(pl):
    total = sum(s["n"] for s in pl)
    cache, parts = {}, []
    for tk in pl:
        if tk["clip"] not in cache:
            y, sr = sf.read(HERE / "work" / "clips" / f"IMG_{tk['clip']}.48k.wav", dtype="float32"); assert sr == SR
            cache[tk["clip"]] = y
        parts.append(cache[tk["clip"]][int(tk["in"] * SR):int(tk["out"] * SR)].copy())
    xf = int(.008 * SR)
    a = parts[0]
    for b in parts[1:]:
        r = np.linspace(0, 1, xf)
        a = np.concatenate([a[:-xf], a[-xf:] * (1 - r) + b[:xf] * r, b[xf:]])
    n = int(round(total / FPS * SR))
    a = np.pad(a, (0, max(0, n - len(a))))[:n]
    fade = int(.04 * SR); a[:fade] *= np.linspace(0, 1, fade); a[-int(.2 * SR):] *= np.linspace(1, 0, int(.2 * SR))
    raw = HERE / "work" / "voice_raw.wav"
    sf.write(raw, a, SR, subtype="FLOAT")
    # DE-REVERB (the room was "hall"-y): spectral de-reverb/denoise with noisereduce (noise profile = quietest
    # 0.4 s), then a ffmpeg tone chain + downward expansion (compand) to pull the remaining reverb tails down.
    # NO big air/exciter (that lifted the room). Tuned so soft word endings survive (verified by re-transcribing).
    import noisereduce as nr
    hop = int(0.02 * SR)
    rr = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2) + 1e-9) for i in range(0, len(a) - hop, hop)])
    qi = int(np.argmin(np.convolve(rr, np.ones(20) / 20, "same"))) * hop
    noise = a[max(0, qi - int(0.2 * SR)):qi + int(0.2 * SR)]
    red = nr.reduce_noise(y=a, sr=SR, y_noise=noise, stationary=False, prop_decrease=0.8, n_fft=1024, time_mask_smooth_ms=48)
    nrw = HERE / "work" / "voice_nr.wav"
    sf.write(nrw, red.astype("float32"), SR)
    raw = nrw   # the ffmpeg chain + loudnorm now run on the de-reverbed signal
    chain = ("highpass=f=95,"
             "compand=attacks=0.003:decays=0.12:points=-90/-115|-56/-80|-40/-46|-26/-26|0/0:soft-knee=6,"
             "equalizer=f=300:t=q:w=1.2:g=-2.0,equalizer=f=450:t=q:w=1.4:g=-1.4,"
             "equalizer=f=2500:t=q:w=1.4:g=1.3,equalizer=f=4000:t=q:w=1.3:g=1.0,"
             "highshelf=f=9000:g=0.8,deesser=i=0.35,"
             "acompressor=threshold=-20dB:ratio=3:attack=8:release=160:makeup=2")
    p1 = subprocess.run([FF, "-hide_banner", "-i", str(raw), "-af", chain + ",loudnorm=I=-14:TP=-1.5:LRA=7:print_format=json",
                         "-f", "null", "-"], capture_output=True, text=True).stderr
    js = json.loads(p1[p1.rindex("{"):p1.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=7:measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}:"
          f"measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    dst = HERE / "work" / "voice.wav"
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(raw), "-af", chain + "," + ln, "-ar", str(SR), str(dst)], check=True)
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", str(raw), "-ac", "1", "-ar", "16000", str(HERE / "work" / "cut16k.wav")], check=True)
    return dst


def main():
    pl = plan()
    json.dump(pl, open(HERE / "work" / "plan.json", "w"), indent=1)
    total = sum(s["n"] for s in pl)
    print(f"{len(pl)} shots, {total} frames = {total / FPS:.2f} s")
    with ThreadPoolExecutor(4) as ex:
        segs = list(ex.map(lambda a: render_shot(*a), enumerate(pl)))
    lst = HERE / "work" / "concat.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in segs), encoding="utf8")
    voice = build_audio(pl)
    dst = OUT / "camera.mp4"
    subprocess.run([FF, "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(voice),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
                    "-movflags", "+faststart", str(dst)], check=True)
    print("wrote", dst, f"({total/FPS:.2f}s)")


if __name__ == "__main__":
    main()
