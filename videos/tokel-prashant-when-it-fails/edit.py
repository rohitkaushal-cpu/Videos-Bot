"""Build the rough cut from edl.json: HDR (HLG) -> Rec.709, 4K crops per framing, clean voice, -14 LUFS.
    python -I -X utf8 edit.py            -> renders/rough_cut.mp4
Video: one ffmpeg job per shot (parallel), frame-exact on a 30 fps grid, then concatenated.
Audio: the same source ranges from the 48 kHz track, 8 ms crossfade at the take join, declip + light clean + loudnorm.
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
SRC = E["source"]
FPS, SR = 30, 48000
SEG = HERE / "work" / "seg"; SEG.mkdir(parents=True, exist_ok=True)
OUT = HERE / "renders"; OUT.mkdir(exist_ok=True)

# HLG (bt2020 / arib-std-b67) -> SDR bt709. Crop first at 4K, tone-map, then scale to 1080p.
TONE = ("zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
        "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
# side camera (Samsung SDR): matched to the tone-mapped front camera by eye on paired frames, see work/match_*.jpg
SIDE_GRADE = "format=rgb24,lutrgb=r='clip(val*1.0278-10.83,0,255)':g='clip(val*0.8852-6.73,0,255)':b='clip(val*0.9459-16.89,0,255)',format=yuv420p"   # fitted on paired frames, residual <= 5/255


def shots():
    """Split each take at the framing cuts that fall inside it -> [(src_in, src_out, framing, label)]."""
    cuts = E["cuts"]
    out = []
    for tk in E["takes"]:
        inside = [c for c in cuts if tk["in"] - .01 <= c[0] < tk["out"]]
        # framing in force at the take start (the last cut at or before it)
        prev = [c for c in cuts if c[0] <= tk["in"] + .01]
        cur = prev[-1] if prev else inside[0]
        marks = [(tk["in"], cur[1], cur[2])] + [(c[0], c[1], c[2]) for c in inside if c[0] > tk["in"] + .01]
        for (a, f, lab), nxt in zip(marks, marks[1:] + [(tk["out"], None, None)]):
            out.append((a, nxt[0], f, lab))
    return out


def frame_plan(sh):
    """Assign whole output frames to each shot so the total is exact (no drift between picture and sound)."""
    plan, t_out = [], 0.0
    for a, b, f, lab in sh:
        f0, f1 = round(t_out * FPS), round((t_out + b - a) * FPS)
        plan.append({"in": a, "n": f1 - f0, "framing": f, "label": lab})
        t_out += b - a
    return plan


def render_shot(i, s):
    fr = E["framing"][s["framing"]]
    src, t0, tone = SRC, s["in"], TONE
    if "src" in fr:                                   # second camera: same moment through the audio-sync offset, already SDR
        o = E["sources"][fr["src"]]
        src, t0, tone = o["path"], s["in"] + o["offset"], SIDE_GRADE
    vf = f"crop={fr['w']}:{fr['h']}:{fr['x']}:{fr['y']},{tone},scale=1920:1080:flags=lanczos,fps={FPS},setsar=1"
    dst = SEG / f"{i:03d}.mp4"
    subprocess.run([FF, "-loglevel", "error", "-y", "-ss", f"{t0:.3f}", "-i", src, "-frames:v", str(s["n"]), "-an",
                    "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-r", str(FPS), str(dst)],
                   check=True)
    return dst


def build_audio(plan):
    y, sr = sf.read(HERE / "work" / "a48k.wav", dtype="float32")
    assert sr == SR
    total = sum(s["n"] for s in plan)
    parts = []
    for tk in E["takes"]:
        parts.append(y[int(tk["in"] * SR):int(tk["out"] * SR)].copy())
    xf = int(.008 * SR)                                    # 8 ms crossfade at each take join: no click
    a = parts[0]
    for b in parts[1:]:
        r = np.linspace(0, 1, xf)
        mid = a[-xf:] * (1 - r) + b[:xf] * r
        a = np.concatenate([a[:-xf], mid, b[xf:]])
    n = int(round(total / FPS * SR))
    a = np.pad(a, (0, max(0, n - len(a))))[:n]
    fade = int(.05 * SR); a[:fade] *= np.linspace(0, 1, fade); a[-int(.3 * SR):] *= np.linspace(1, 0, int(.3 * SR))
    raw = HERE / "work" / "voice_raw.wav"
    sf.write(raw, a, SR, subtype="PCM_24")
    # phone mic: repair clipped plosives, cut rumble, adaptive denoise, then enhance without changing his voice:
    # -2.5 dB at 280 Hz takes the boxy room off, +1.5 dB at 120 Hz warmth, +2.2 dB at 3.2 kHz presence, +2 dB air,
    # a light de-esser for the lifted top, even out level, then -14 LUFS (two pass)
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
    return dst


def main():
    plan = frame_plan(shots())
    json.dump(plan, open(HERE / "work" / "plan.json", "w"), indent=1)
    total = sum(s["n"] for s in plan)
    print(f"{len(plan)} shots, {total} frames = {total / FPS:.2f} s")
    with ThreadPoolExecutor(4) as ex:
        segs = list(ex.map(lambda a: render_shot(*a), enumerate(plan)))
    lst = HERE / "work" / "concat.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in segs), encoding="utf8")
    voice = build_audio(plan)
    dst = OUT / "camera.mp4"
    subprocess.run([FF, "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(voice),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest",
                    "-movflags", "+faststart", str(dst)], check=True)
    print("wrote", dst)


if __name__ == "__main__":
    main()
