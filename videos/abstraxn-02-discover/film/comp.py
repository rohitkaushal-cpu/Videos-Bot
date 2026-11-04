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
    if sp in ("SAM","PIP"): add_ev(t-0.03, "pop.wav", 0.13)            # soft bubble pop-in (EP1)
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

# EP1 talk-blips: a soft blip every 3rd character as each Sam/Pip bubble types on
import random as _rnd
for l in TL["lines"]:
    sp=l.get("speaker","")
    if sp not in ("SAM","PIP"): continue
    txt=l.get("spoken") or l.get("cap",""); dur=l["out"]-l["in"]; n=len(txt)
    if n<2 or dur<=0: continue
    elig=0
    for i,ch in enumerate(txt):
        if not ch.isalnum(): continue
        if elig%3==0:
            v=1+int(_rnd.Random(f"{l['in']:.3f}-{i}").random()*8)
            add_ev(l["in"]+i*dur/n, f"{sp.lower()}-blip-{v}.wav", 0.05)
        elig+=1

# Build the SFX/blip bed in batches of 24 inputs (Windows command-line limit), then mix the batch beds.
def mix_batch(events, out):
    ins, filt, labels = [], [], []
    for j,(t,f,g) in enumerate(events):
        ins += ["-i", str(SFX/f)]; d=int(round(max(0,t)*1000))
        filt.append(f"[{j}:a]aformat=channel_layouts=stereo,volume={g},adelay={d}|{d}[e{j}]")
        labels.append(f"[e{j}]")
    filt.append("".join(labels)+f"amix=inputs={len(labels)}:normalize=0:dropout_transition=0,atrim=0:{END},apad=whole_dur={END}[sb]")
    run(ins + ["-filter_complex",";".join(filt),"-map","[sb]","-t",str(END),str(out)])
BATCH=24; parts=[]
for bi in range(0, len(ev), BATCH):
    pw=WORK/f"bed_{bi:04d}.wav"; mix_batch(ev[bi:bi+BATCH], pw); parts.append(pw)
pins=[]; plabels=[]
for j,pw in enumerate(parts): pins += ["-i",str(pw)]; plabels.append(f"[{j}:a]")
run(pins + ["-filter_complex","".join(plabels)+f"amix=inputs={len(parts)}:normalize=0:dropout_transition=0,atrim=0:{END}[sb]","-map","[sb]","-t",str(END),str(WORK/"sfxbed.wav")])

# ---- 3. final mix + mux, master to EP1's loudness (-19 LUFS) ----
run(["-i",str(HERE/"renders"/"video.mp4"),"-i",str(WORK/"voice.wav"),"-i",str(WORK/"musd.wav"),"-i",str(WORK/"sfxbed.wav"),
     "-filter_complex",
     "[1:a]aformat=channel_layouts=stereo[v];[2:a]aformat=channel_layouts=stereo[m];[3:a]aformat=channel_layouts=stereo[s];"
     "[v][m][s]amix=inputs=3:normalize=0:dropout_transition=0[mix];"
     "[mix]loudnorm=I=-19:TP=-1.5:LRA=11[out]",
     "-map","0:v:0","-map","[out]","-c:v","copy","-ar","48000","-c:a","aac","-b:a","256k","-shortest",
     str(HERE/"renders"/"final.mp4")])
print("wrote renders/final.mp4  (END %.2fs, %d EP1 sfx events, EP1 music)" % (END, len(ev)))
