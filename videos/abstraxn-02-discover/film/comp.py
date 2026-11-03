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

# EP1's own mix is DRY: no continuous music bed (gaps fall to silence), SFX a few dB under the voice,
# integrated ~-19 LUFS. We match it: faint music only under the title + end card, light SFX, master -16.
sc_in = {s["id"]:s["in"] for s in TL["scenes"]}
s0_end = sc_in.get("S1", 7.0)
s2_in  = sc_in.get("S2", 13.0)
s9_in  = sc_in.get("S9", END-6.0)

# ---- event list (SFX), timed off the VO ----
ev = []  # (t, file, gain)
for k,s in enumerate(TL["scenes"]):
    if k>0: ev.append((max(0,s["in"]-0.14), "whoosh.mp3", 0.12))     # scene cut, soft
for l in TL["lines"]:
    sp, sc, txt = l.get("speaker",""), l["scene"], l["spoken"].lower()
    if sp=="NAR" and sc in ("S3","S4","S5"):
        ev.append((max(0,l["in"]-0.06), "pop.mp3", 0.16))            # card drop
    if sc=="S8" and "signed mandate" in txt:
        ev.append((l["in"], "chime.mp3", 0.24))
    if "denied" in txt:  ev.append((l["in"]+0.22, "deny_tone.mp3", 0.30))
    if "allowed" in txt: ev.append((l["in"]+0.22, "confirm.mp3", 0.28))
    if sc=="S7" and "cheaper" in txt: ev.append((l["in"], "click.mp3", 0.13))

# ---- single sound bed: faint intro/outro music + rain(S0) + SFX ----
ins, filt, labels = [], [], []
# intro music (under title), fades out before the dialogue body
ins += ["-i", str(HERE/"audio"/"music.mp3")]
filt.append(f"[0:a]atrim=0:{s2_in+0.5},aformat=channel_layouts=stereo,volume=0.06,highpass=140,lowpass=2800,"
            f"afade=t=in:st=0:d=1.0,afade=t=out:st={max(0.2,s2_in-1.0):.2f}:d=1.2,apad=whole_dur={END}[mi]")
labels.append("[mi]")
# outro music (under end card)
ins += ["-i", str(HERE/"audio"/"music.mp3")]
od=int(round(s9_in*1000))
filt.append(f"[1:a]atrim=22:{22+(END-s9_in)+1},aformat=channel_layouts=stereo,volume=0.06,highpass=140,lowpass=2800,"
            f"afade=t=in:st=0:d=1.0,adelay={od}|{od},apad=whole_dur={END}[mo]")
labels.append("[mo]")
# rain under S0 only
ins += ["-f","lavfi","-t",f"{s0_end:.2f}","-i","anoisesrc=color=brown:amplitude=0.5:sample_rate=48000"]
filt.append(f"[2:a]aformat=channel_layouts=stereo,highpass=420,lowpass=2500,volume=0.03,"
            f"afade=t=in:st=0:d=0.8,afade=t=out:st={max(0.1,s0_end-1.0):.2f}:d=1.0,apad=whole_dur={END}[rain]")
labels.append("[rain]")
for i,(t,f,g) in enumerate(ev):
    idx=i+3; ins += ["-i", str(SFX/f)]; d=int(round(t*1000))
    filt.append(f"[{idx}:a]aformat=channel_layouts=stereo,volume={g},adelay={d}|{d}[e{i}]")
    labels.append(f"[e{i}]")
filt.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0,atrim=0:{END},apad=whole_dur={END}[sb]")
run(ins + ["-filter_complex",";".join(filt),"-map","[sb]","-t",str(END),str(WORK/"sfxbed.wav")])

# ---- final mix + mux, master to -16 LUFS (EP1 sits ~-19) ----
run(["-i",str(HERE/"renders"/"video.mp4"),"-i",str(WORK/"voice.wav"),"-i",str(WORK/"sfxbed.wav"),
     "-filter_complex",
     "[1:a]aformat=channel_layouts=stereo[v];[2:a]aformat=channel_layouts=stereo[s];"
     "[v][s]amix=inputs=2:normalize=0:dropout_transition=0[mix];"
     "[mix]loudnorm=I=-16:TP=-1.5:LRA=11[out]",
     "-map","0:v:0","-map","[out]","-c:v","copy","-ar","48000","-c:a","aac","-b:a","256k","-shortest",
     str(HERE/"renders"/"final.mp4")])
print("wrote renders/final.mp4  (END %.2fs, %d sfx events)" % (END, len(ev)))
