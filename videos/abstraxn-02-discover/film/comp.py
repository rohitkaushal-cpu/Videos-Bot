"""Mix VO + EP1's real music bed + EP1's exact SFX (spec mapping), mux onto renders/video.mp4
-> renders/final.mp4, mastered to -19 LUFS. Assets from the EP1 source project (public/audio, public/sfx).
    python -I comp.py
"""
import json, subprocess
from pathlib import Path
import imageio_ffmpeg

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
TL = json.load(open(HERE/"timeline.json"))
END = TL["END"]
SFX = HERE/"audio"/"ep1"
BED = HERE/"audio"/"ep1"/"music.mp3"
WORK = HERE/"work"; WORK.mkdir(exist_ok=True)
def run(args): subprocess.run([FF,"-y","-v","error"]+args, check=True)

sc = {s["id"]:s for s in TL["scenes"]}

# ---- 1. EP1's real music bed: loop to length, duck under voice, fade out ----
run(["-stream_loop","-1","-i",str(BED),"-i",str(WORK/"voice.wav"),
     "-filter_complex",
     f"[0:a]atrim=0:{END},aformat=channel_layouts=stereo,loudnorm=I=-25:TP=-4:LRA=13,"
     f"afade=t=in:st=0:d=0.8,afade=t=out:st={END-1.8:.2f}:d=1.8[m];"
     f"[1:a]aformat=channel_layouts=stereo[v];"
     f"[m][v]sidechaincompress=threshold=0.05:ratio=5:attack=10:release=320[md]",
     "-map","[md]","-t",str(END),str(WORK/"musd.wav")])

# ---- 2. SFX events (EP1's exact sounds, timed to the spec beats) ----
ev = []
def add_ev(t,f,g): ev.append((max(0,t),f,g))
if "S0" in sc: add_ev(sc["S0"]["out"]-0.6, "zip.wav", 0.32)              # Pip zips off
if "S3" in sc:
    b=sc["S3"]["in"]
    for k in range(6): add_ev(b+0.6+k*0.22, "pop.wav", 0.18)            # clutter pop-ups
    add_ev(b+2.7, "buzzer.wav", 0.2)                                    # Pip eyes spiral
if "S6" in sc:
    b=sc["S6"]["in"]
    for k in range(5): add_ev(b+0.6+k*0.3, "tick.wav", 0.16)           # chips drop
if "S8" in sc:
    add_ev(sc["S8"]["in"]+0.1, "rewind.wav", 0.28)                     # VHS rewind
    add_ev(sc["S8"]["in"]+1.35, "click.wav", 0.42)                     # KYI cube badge clicks onto Pip's antenna
for l in TL["lines"]:
    t, sp, s, cap = l["in"], l.get("speaker",""), l["scene"], l["cap"].lower()
    if sp=="NAR" and s in ("S3","S4","S5") and any(k in cap for k in
        ["ucp profile","a2a agent card","mcp tools","product feed","with a2a","ucp runs"]):
        add_ev(t-0.05, "card.wav", 0.3)                                # card drop
    if s=="S4" and "catalog speaks" in cap:
        for k in range(2): add_ev(t+1.0+k*0.5, "tick.wav", 0.16)       # printout lines
    if s=="S4" and "product feed" in cap:
        add_ev(t+1.0,"whoosh.wav",0.2); add_ev(t+1.5,"clunk.wav",0.26) # feed van
    if s=="S8" and "signed mandate" in cap: add_ev(t+0.2,"stamp.wav",0.36)
    if "denied" in cap: add_ev(t+0.25,"stamp-heavy.wav",0.42)
    if "allowed" in cap: add_ev(t+0.25,"stamp.wav",0.36)
    if s=="S7" and "written by them" in cap: add_ev(t+0.1,"glitch.wav",0.28)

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
print("wrote renders/final.mp4  (END %.2fs, %d EP1 sfx events, EP1 music)" % (END, len(ev)))
