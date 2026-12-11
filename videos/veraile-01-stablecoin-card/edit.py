"""Build the Veraile base camera cut from work/match.json (front camera only).
HLG -> Rec.709 via libplacebo bt.2446a on SYSTEM ffmpeg (Gyan), tight medium framing,
clean voice at -14 LUFS. One ffmpeg job per line on a 30 fps grid, then concatenated.
    python -I -X utf8 edit.py      -> renders/camera.mp4, work/plan.json
Overlay (co-brand bar, Veraile UI splits, captions) and face-matched dissolves are later stages.
"""
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()                 # audio + concat
SYS_FF = ("C:/Users/Rohit-ATR456/AppData/Local/Microsoft/WinGet/Packages/"
          "Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.0.2-full_build/bin/ffmpeg.exe")  # libplacebo
RAW = "E:/Videos/Shubham Attri"
FPS, SR = 30, 48000
M = json.load(open(HERE / "work" / "match.json", encoding="utf8"))
SEG = HERE / "work" / "seg"; SEG.mkdir(parents=True, exist_ok=True)
OUT = HERE / "renders"; OUT.mkdir(exist_ok=True)

# tight medium crop on the 4K (3840x2160) front frame, proven on 1124 (16:9)
CROP = "crop=2200:1238:820:300"
LP = ("libplacebo=tonemapping=bt.2446a:colorspace=bt709:color_primaries=bt709:"
      "color_trc=bt709:range=tv,format=yuv420p")


def plan():
    shots, t_out, out = [], 0.0, []
    for r in M:
        a, b = r["in"], r["out"]
        f0, f1 = round(t_out * FPS), round((t_out + b - a) * FPS)
        out.append({"clip": r["clip"], "in": round(a, 3), "n": f1 - f0, "i": r["i"]})
        t_out += b - a
    return out


def render_shot(i, s):
    src = f"{RAW}/IMG_{s['clip']}.MOV"
    vf = f"{CROP},{LP},scale=1920:1080:flags=lanczos,fps={FPS},setsar=1"
    dst = SEG / f"{i:03d}.mp4"
    subprocess.run([SYS_FF, "-loglevel", "error", "-y", "-ss", f"{s['in']:.3f}", "-i", src,
                    "-frames:v", str(s["n"]), "-an", "-vf", vf, "-c:v", "libx264", "-preset", "medium",
                    "-crf", "14", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-colorspace", "bt709", "-r", str(FPS), str(dst)], check=True)
    return dst


def build_audio(pl):
    total = sum(s["n"] for s in pl)
    cache, parts = {}, []
    for r in M:
        c = r["clip"]
        if c not in cache:
            y, sr = sf.read(HERE / "work" / "clips" / f"IMG_{c}.48k.wav", dtype="float32"); assert sr == SR
            cache[c] = y
        parts.append(cache[c][int(r["in"] * SR):int(r["out"] * SR)].copy())
    xf = int(.008 * SR)
    a = parts[0]
    for b in parts[1:]:
        r = np.linspace(0, 1, xf)
        a = np.concatenate([a[:-xf], a[-xf:] * (1 - r) + b[:xf] * r, b[xf:]])
    n = int(round(total / FPS * SR))
    a = np.pad(a, (0, max(0, n - len(a))))[:n]
    fade = int(.05 * SR); a[:fade] *= np.linspace(0, 1, fade); a[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))
    raw = HERE / "work" / "voice_raw.wav"
    sf.write(raw, a, SR, subtype="FLOAT")
    chain = ("adeclip,highpass=f=75,afftdn=nr=10:nf=-52:tn=1,"
             "equalizer=f=280:t=q:w=1.1:g=-2.5,equalizer=f=120:t=q:w=0.9:g=1.5,equalizer=f=3200:t=q:w=1.2:g=2.2,"
             "highshelf=f=9000:g=2,deesser=i=0.3,"
             "acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120:makeup=2")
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
    with ThreadPoolExecutor(3) as ex:
        segs = list(ex.map(lambda a: render_shot(*a), enumerate(pl)))
    lst = HERE / "work" / "concat.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in segs), encoding="utf8")
    voice = build_audio(pl)
    dst = OUT / "camera.mp4"
    subprocess.run([FF, "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(voice),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
                    "-movflags", "+faststart", str(dst)], check=True)
    print("wrote", dst)


if __name__ == "__main__":
    main()
