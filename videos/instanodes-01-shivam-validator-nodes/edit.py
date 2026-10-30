"""Build the camera cut from edl.json across many clip pairs: HLG -> Rec.709 front (4K crops per framing),
side camera through its per-clip sync offset, clean voice at -14 LUFS.
    python -I -X utf8 edit.py            -> renders/camera.mp4, work/plan.json

edl.json:
  clips:   {"1047": {"front": path, "side": path|null, "offset": side_t = front_t + offset}}
  framing: {"M": {crop x,y,w,h on the 4K front}, "C": {...}, "S": {"side": true, crop on the 1080p side}}
  takes:   [{"clip": "1047", "in": s, "out": s, "shots": [[t, "M"], [t, "S"], ...]}]   (times in clip seconds)
Video: one ffmpeg job per shot, frame-exact on a 30 fps grid, then concatenated.
Audio: the same ranges from each clip's 48 kHz front track, 8 ms crossfade at every join, then the voice chain.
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
FPS, SR = 30, 48000
SEG = HERE / "work" / "seg"; SEG.mkdir(parents=True, exist_ok=True)
OUT = HERE / "renders"; OUT.mkdir(exist_ok=True)

TONE = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
        "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
SIDE_GRADE = E.get("side_grade", "null")         # fitted on paired frames (work/match.py)


def plan():
    """Every shot as {clip, in, n frames, framing}; frames assigned on the running total so nothing drifts."""
    shots, t_out, out = [], 0.0, []
    for tk in E["takes"]:
        marks = tk["shots"] + [[tk["out"], None]]
        for (a, f), (b, _) in zip(marks, marks[1:]):
            a = max(a, tk["in"])
            if b - a > 1e-3:
                shots.append((tk["clip"], a, b, f))
    for clip, a, b, f in shots:
        f0, f1 = round(t_out * FPS), round((t_out + b - a) * FPS)
        out.append({"clip": clip, "in": round(a, 3), "n": f1 - f0, "framing": f})
        t_out += b - a
    return out


def render_shot(i, s, dst=None):
    fr, cl = E["framing"][s["framing"]], E["clips"][s["clip"]]
    if fr.get("side"):
        src, t0, tone = cl["side"], s["in"] + cl["offset"], SIDE_GRADE
    else:
        src, t0, tone = cl["front"], s["in"], TONE
    vf = f"crop={fr['w']}:{fr['h']}:{fr['x']}:{fr['y']},{tone},scale=1920:1080:flags=lanczos,fps={FPS},setsar=1"
    dst = dst or SEG / f"{i:03d}.mp4"
    subprocess.run([FF, "-loglevel", "error", "-y", "-ss", f"{t0:.3f}", "-i", src, "-frames:v", str(s["n"]), "-an",
                    "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", str(FPS), str(dst)],
                   check=True)
    return dst


def build_audio(pl):
    total = sum(s["n"] for s in pl)
    cache, parts = {}, []
    for tk in E["takes"]:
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
    fade = int(.05 * SR); a[:fade] *= np.linspace(0, 1, fade); a[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))
    raw = HERE / "work" / "voice_raw.wav"
    sf.write(raw, a, SR, subtype="FLOAT")      # v3: float, so the overshoot above full scale survives for the declipper
    # enhance, never change the voice: declip, rumble cut, light denoise, -2.5 dB box at 280 Hz, warmth, presence, air, de-ess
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
    # 16 kHz copy of the cut for the word-time pass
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
    print("wrote", dst)


if __name__ == "__main__":
    main()
