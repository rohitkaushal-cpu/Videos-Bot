"""Mix VO + ducked music bed + synced SFX + rain, mux onto renders/video.mp4 -> renders/final.mp4 (-14 LUFS).
    python -I comp.py
SFX are timed off timeline.json so they land on the card drops, stamps and scene cuts."""
import json, subprocess
from pathlib import Path
import imageio_ffmpeg

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
TL = json.load(open(HERE/"timeline.json"))
END = TL["END"]
SFX = HERE/"audio"/"sfx"
WORK = HERE/"work"; WORK.mkdir(exist_ok=True)

def run(args):
    subprocess.run([FF,"-y","-v","error"]+args, check=True)

# ---- 1. music bed, sidechain-ducked by the voice (dips under dialogue, swells in gaps) ----
run(["-stream_loop","-1","-i",str(HERE/"audio"/"music.mp3"),"-i",str(WORK/"voice.wav"),
     "-filter_complex",
     f"[0:a]atrim=0:{END},aformat=channel_layouts=stereo,volume=0.30,highpass=110,lowpass=3200[m];"
     f"[1:a]aformat=channel_layouts=stereo[sc];"
     f"[m][sc]sidechaincompress=threshold=0.028:ratio=9:attack=12:release=360[md]",
     "-map","[md]","-t",str(END),str(WORK/"musd.wav")])

# ---- 2. event list from the timeline ----
sc_in = {s["id"]:s["in"] for s in TL["scenes"]}
order = [s["id"] for s in TL["scenes"]]
ev = []  # (t, file, gain)
for k,s in enumerate(TL["scenes"]):      # scene-cut whooshes
    if k>0: ev.append((max(0,s["in"]-0.16), "whoosh.mp3", 0.38))
for l in TL["lines"]:
    sp, sc, txt = l.get("speaker",""), l["scene"], l["spoken"].lower()
    if sp=="NAR" and sc in ("S3","S4","S5"):
        ev.append((max(0,l["in"]-0.08), "pop.mp3", 0.5))          # card drop
    if sc=="S8" and "signed mandate" in txt:
        ev.append((l["in"], "chime.mp3", 0.5))
    if "denied" in txt:  ev.append((l["in"]+0.22, "deny_tone.mp3", 0.6))
    if "allowed" in txt: ev.append((l["in"]+0.22, "confirm.mp3", 0.55))
    if sc=="S7" and "cheaper" in txt: ev.append((l["in"], "click.mp3", 0.4))
# soft start on the title
if "S1" in sc_in: ev.append((sc_in["S1"], "sweep.mp3", 0.3))

# ---- 3. SFX bed (+ rain under S0) ----
s0_end = sc_in.get("S1", 7.0)
ins, filt, labels = [], [], []
# rain: brown noise, band-limited, gentle, only under the opening, fading out
ins += ["-f","lavfi","-t",f"{s0_end:.2f}","-i","anoisesrc=color=brown:amplitude=0.5:sample_rate=48000"]
filt.append(f"[0:a]aformat=channel_layouts=stereo,highpass=400,lowpass=2600,volume=0.055,"
            f"afade=t=in:st=0:d=0.8,afade=t=out:st={max(0.1,s0_end-1.0):.2f}:d=1.0,apad=whole_dur={END}[rain]")
labels.append("[rain]")
for i,(t,f,g) in enumerate(ev):
    idx = i+1
    ins += ["-i", str(SFX/f)]
    d = int(round(t*1000))
    filt.append(f"[{idx}:a]aformat=channel_layouts=stereo,volume={g},adelay={d}|{d}[e{i}]")
    labels.append(f"[e{i}]")
filt.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0,atrim=0:{END},apad=whole_dur={END}[sb]")
run(ins + ["-filter_complex",";".join(filt),"-map","[sb]","-t",str(END),str(WORK/"sfxbed.wav")])

# ---- 4. final mix + mux onto video, master to -14 LUFS ----
run(["-i",str(HERE/"renders"/"video.mp4"),"-i",str(WORK/"voice.wav"),"-i",str(WORK/"musd.wav"),"-i",str(WORK/"sfxbed.wav"),
     "-filter_complex",
     "[1:a]aformat=channel_layouts=stereo,volume=1.0[v];"
     "[2:a]volume=1.0[m];[3:a]volume=1.0[s];"
     "[v][m][s]amix=inputs=3:normalize=0:dropout_transition=0[mix];"
     "[mix]loudnorm=I=-14:TP=-1.0:LRA=11[out]",
     "-map","0:v:0","-map","[out]","-c:v","copy","-ar","48000","-c:a","aac","-b:a","256k","-shortest",
     str(HERE/"renders"/"final.mp4")])
print("wrote renders/final.mp4  (END %.2fs, %d sfx events)" % (END, len(ev)))
