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

# EP1's actual music bed, separated from the reference with demucs (same background music),
# run as a continuous bed ducked under the voice; mastered to EP1's loudness (~-19 LUFS).
BED = HERE/"work"/"sep"/"htdemucs"/"ep1"/"no_vocals.wav"
sc_in = {s["id"]:s["in"] for s in TL["scenes"]}

# ---- 1. EP1 music bed: loop to length, duck under the voice, fade out at the end ----
run(["-stream_loop","-1","-i",str(BED),"-i",str(WORK/"voice.wav"),
     "-filter_complex",
     f"[0:a]atrim=0:{END},aformat=channel_layouts=stereo,highpass=90,loudnorm=I=-24:TP=-5:LRA=13,"
     f"afade=t=in:st=0:d=0.8,afade=t=out:st={END-1.6:.2f}:d=1.6[m];"
     f"[1:a]aformat=channel_layouts=stereo[sc];"
     f"[m][sc]sidechaincompress=threshold=0.05:ratio=5:attack=12:release=320[md]",
     "-map","[md]","-t",str(END),str(WORK/"musd.wav")])

# ---- 2. subtle synced SFX (no whooshes) ----
ev = []  # (t, file, gain)
for l in TL["lines"]:
    sp, sc, txt = l.get("speaker",""), l["scene"], l["spoken"].lower()
    if sp=="NAR" and sc in ("S3","S4","S5"):
        ev.append((max(0,l["in"]-0.06), "pop.mp3", 0.13))            # card drop
    if sc=="S8" and "signed mandate" in txt:
        ev.append((l["in"], "chime.mp3", 0.20))
    if "denied" in txt:  ev.append((l["in"]+0.22, "deny_tone.mp3", 0.26))
    if "allowed" in txt: ev.append((l["in"]+0.22, "confirm.mp3", 0.24))
ins, filt, labels = [], [], []
for i,(t,f,g) in enumerate(ev):
    ins += ["-i", str(SFX/f)]; d=int(round(t*1000))
    filt.append(f"[{i}:a]aformat=channel_layouts=stereo,volume={g},adelay={d}|{d}[e{i}]")
    labels.append(f"[e{i}]")
filt.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0,atrim=0:{END},apad=whole_dur={END}[sb]")
run(ins + ["-filter_complex",";".join(filt),"-map","[sb]","-t",str(END),str(WORK/"sfxbed.wav")])

# ---- 3. final mix + mux, master to EP1's loudness (-19 LUFS) ----
run(["-i",str(HERE/"renders"/"video.mp4"),"-i",str(WORK/"voice.wav"),"-i",str(WORK/"musd.wav"),"-i",str(WORK/"sfxbed.wav"),
     "-filter_complex",
     "[1:a]aformat=channel_layouts=stereo[v];[2:a]aformat=channel_layouts=stereo[m];[3:a]aformat=channel_layouts=stereo[s];"
     "[v][m][s]amix=inputs=3:normalize=0:dropout_transition=0[mix];"
     "[mix]loudnorm=I=-19:TP=-1.5:LRA=11[out]",
     "-map","0:v:0","-map","[out]","-c:v","copy","-ar","48000","-c:a","aac","-b:a","256k","-shortest",
     str(HERE/"renders"/"final.mp4")])
print("wrote renders/final.mp4  (END %.2fs, %d sfx events, EP1 bed)" % (END, len(ev)))
