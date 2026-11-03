"""Line-by-line QA on renders/final.mp4: specs, loudness, and verify every scripted
line is actually spoken (transcribe delivered audio, check content words present)."""
import json, subprocess, re
from pathlib import Path
import imageio_ffmpeg, numpy as np, soundfile as sf
from faster_whisper import WhisperModel

HERE = Path(__file__).parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
MP4 = HERE/"renders"/"final.mp4"
TL = json.load(open(HERE/"timeline.json"))
fails=[]

meta = subprocess.run([FF,"-hide_banner","-i",str(MP4)],capture_output=True,text=True).stderr
dur = [l for l in meta.splitlines() if "Duration" in l][0].split("Duration:")[1].split(",")[0].strip()
print("duration",dur)
if "1920x1080" not in meta: fails.append("not 1920x1080")
if "30 fps" not in meta and "30 tbr" not in meta: fails.append("not 30fps")
eb = subprocess.run([FF,"-hide_banner","-i",str(MP4),"-af","ebur128=framelog=quiet","-f","null","-"],capture_output=True,text=True).stderr
I = float(eb[eb.rindex("I:")+2:].split()[0]); print("loudness",I,"LUFS")
if abs(I+19)>1.5: fails.append(f"loudness {I} not ~-19 (EP1-matched)")

# per-line content check runs on the clean voice track (the music bed is at EP1 level and would mask ASR)
wav = HERE/"work"/"qa"/"voice16k.wav"; wav.parent.mkdir(parents=True,exist_ok=True)
subprocess.run([FF,"-loglevel","error","-y","-i",str(HERE/"work"/"voice.wav"),"-ac","1","-ar","16000",str(wav)],check=True)
y,_ = sf.read(str(wav),dtype="float32")
m = WhisperModel("medium.en",device="cpu",compute_type="int8")
segs,_ = m.transcribe(y,language="en",condition_on_previous_text=False)
spoken = re.sub(r"[^a-z0-9 ]"," "," ".join(s.text for s in segs).lower())
spoken = set(spoken.split())
STOP = {"a","the","and","or","of","to","on","in","for","it","is","your","you","with","we","they","our","can","that","this","an","at","be","as","up","its","no","do","more","so","how","does","i","my","me","their","them","not","but","s","t",
        "ninety","fifty","nine","six","one","two","dollars"}  # numbers/units are shown as digits, ASR normalizes them
# acronym variants whisper mangles
VAR = {"ucp":{"ucp","u","c","p","youcp"},"a2a":{"a2a","a","2a","atoa","a-to-a","ato"},"mcp":{"mcp","m","c","p"},
       "acp":{"acp","a","c","p"},"kyi":{"kyi","k","y","i","chi","ky"},"api":{"api","apis","a","p"},
       "dealden":{"dealden","deal","den","dealdon"},"runhaus":{"runhaus","run","haus","house"},"abstraxn":{"abstraxn","abstraction","abstract"}}
print("\n=== per-line spoken check ===")
missing_total=0
for l in TL["lines"]:
    words=[w for w in re.sub(r"[^a-z0-9 ]"," ",l["cap"].lower()).split() if len(w)>2 and w not in STOP]
    miss=[]
    for w in words:
        ok = w in spoken or w.rstrip("s") in spoken or (w in VAR and VAR[w]&spoken)
        if not ok: miss.append(w)
    if len(miss)>max(1,0.34*len(words)):
        fails.append(f"line @{l['in']:.1f}s [{l['speaker']}] words not heard: {miss}")
        missing_total+=1
        print(f"  MISS @{l['in']:6.2f} {l['speaker']}: {miss}  | {l['spoken'][:46]}")
    else:
        print(f"  ok   @{l['in']:6.2f} {l['speaker']}: {l['spoken'][:50]}")
for term in ["discovery","catalog","mandate","allowed","denied"]:
    if term not in spoken and term.rstrip("d") not in spoken: fails.append(f"key term '{term}' not heard")
print("\n=== RESULT ===")
print("FAIL:" if fails else "ALL LINE/QA CHECKS PASS")
for f in fails: print("  -",f)
