"""EP2 VO via Chatterbox voice-cloning of EP1's own Sam / Pip / Narrator.
Refs were cut from E:\\Downloads\\ep1-16x9.mp4 into voice-ref/{sam,pip,nar}-ref.wav.
Conversation-first script: Sam and Pip talk; the narrator only states one-line card facts.

    python -I -X utf8 gen_voice.py                 # generate missing takes + assemble
    python -I -X utf8 gen_voice.py --redo 7,12      # regenerate just these lines (more takes)
    python -I -X utf8 gen_voice.py --assemble       # re-assemble from cache only

Output: work/voice.wav (48k mono, -16 LUFS), timeline.json, captions.srt.
"""
import os, sys, json, re, subprocess, tempfile, time
os.environ["CUDA_VISIBLE_DEVICES"] = ""   # 2060 has no free VRAM -> CPU
from pathlib import Path
from difflib import SequenceMatcher
import numpy as np, soundfile as sf, imageio_ffmpeg, torch

HERE = Path(__file__).parent
REF = HERE/"voice-ref"
CL = HERE/"work"/"cl"; CL.mkdir(parents=True, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 24000           # chatterbox native
OUT_SR = 48000
LEAD = 0.45
TAKES = 2
REFW = {"SAM": REF/"sam-ref.wav", "PIP": REF/"pip-ref.wav", "NAR": REF/"nar-ref.wav"}
GEN = {"SAM": dict(exaggeration=0.55, cfg_weight=0.5, temperature=0.75),
       "PIP": dict(exaggeration=0.6,  cfg_weight=0.45, temperature=0.8),
       "NAR": dict(exaggeration=0.4,  cfg_weight=0.5, temperature=0.7)}

# (scene, speaker, caption_text, gap_after_s [, spoken_override]).  speaker 'BEAT' = silent hold.
LINES = [
 ("S0","SAM","Pip, rain jacket for Saturday. Size M, under ninety.",0.30),
 ("S0","PIP","On it.",0.70),
 ("S1","SAM","Wait. How do you even find the right store?",0.30),
 ("S1","PIP","Watch.",0.60),
 ("S2","PIP","The web's built for human eyes. Not mine.",0.30),
 ("S2","SAM","So how do you read a store?",0.45),
 ("S3","PIP","Good stores leave a card by the back door.",0.40),
 ("S3","NAR","UCP profile. What the store supports, and where to send each request.",0.35,
             "U C P profile. What the store supports, and where to send each request."),
 ("S3","NAR","A2A agent card. The store's own agent: its name and address.",0.35,
             "A to A agent card. The store's own agent, its name and address."),
 ("S3","SAM","A back door, just for agents.",0.55),
 ("S4","SAM","And you searched their shelves?",0.30),
 ("S4","PIP","Their catalog speaks my language.",0.40),
 ("S4","NAR","MCP. The agent searches the catalog as tools it can call.",0.35,
             "M C P. The agent searches the catalog as tools it can call."),
 ("S4","NAR","Product feeds. The store sends its catalog ahead of time.",0.55),
 ("S5","SAM","Robots talking to robots now?",0.30),
 ("S5","PIP","I asked their agent. Saved us both a lot of clicking.",0.40),
 ("S5","NAR","A2A. One agent asks another, and gets a clean answer back.",0.55,
             "A to A. One agent asks another, and gets a clean answer back."),
 ("S6","PIP","Find the store. Search the shelves. Ask its agent.",0.35),
 ("S6","PIP","That's discovery.",0.60),
 ("S7","PIP","Found one cheaper. DealDen. Fifty-nine.",0.30,
             "Found one cheaper. Deal Den. Fifty-nine."),
 ("S7","SAM","DealDen? Never heard of them.",0.25,"Deal Den? Never heard of them."),
 ("S7","PIP","Their profile looks great.",0.25),
 ("S7","SAM","Written by them.",0.30),
 ("S7","PIP","I can find anyone. I can't tell you who to trust.",0.30),
 ("S7","SAM","So who decides where you can buy?",0.55),
 ("S8","PIP","Let's run that again. With KYI.",0.40,"Let's run that again. With Kai."),
 ("S8","NAR","KYI. Your signed mandate, checked before every agent payment.",0.35,
             "Kai. Your signed mandate, checked before every agent payment."),
 ("S8","NAR","Store off your list? Denied, with a receipt.",0.35),
 ("S8","NAR","On your list, in budget? Allowed. Same receipt.",0.45),
 ("S8","SAM","Can you still show me DealDen?",0.25,"Can you still show me Deal Den?"),
 ("S8","PIP","Sure. Buying there is your call.",0.60),
 ("S9","NAR","Agentic Commerce, Explained.",0.45),
 ("S9","NAR","Next: how a store knows your agent is for real.",0.70),
]

def spoken_of(row):
    return row[4] if len(row) > 4 else row[2]
def caption_of(row):
    return row[2]

nz = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
sim = lambda a, b: 1.0 if a == b else (SequenceMatcher(None, a, b).ratio() if a and b else 0.0)

def audio16k(fn):
    raw = subprocess.run([FF,"-loglevel","error","-i",str(fn),"-f","f32le","-ac","1","-ar","16000","-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def generate(redo, asr):
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    tts = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    for li, row in enumerate(LINES):
        sc, sp = row[0], row[1]
        if sp == "BEAT": continue
        cache = CL/f"l{li:02d}.npy"
        if cache.exists() and li not in redo: continue
        text = spoken_of(row); target = nz(text); best = None
        takes = TAKES if li not in redo else max(TAKES, 4)
        for k in range(takes):
            torch.manual_seed(100 + li*10 + k)
            wav = tts.generate(text, language_id="en", audio_prompt_path=str(REFW[sp]), **GEN[sp])
            a = wav.squeeze(0).cpu().numpy().astype(np.float32)
            fn = os.path.join(tempfile.gettempdir(), "ep2_take.wav"); sf.write(fn, a, tts.sr)
            segs,_ = asr.transcribe(audio16k(fn), language="en", beam_size=3)
            heard = " ".join(s.text for s in segs)
            score = sim(target, nz(heard))
            if best is None or score > best[0]: best = (score, a, heard)
            if score > 0.93: break
        np.save(cache, best[1])
        print(f"  l{li:02d} {sp:3} match {best[0]:.2f}  {text[:44]!r}  |  {best[2].strip()[:44]!r}", flush=True)

def assemble():
    buf = [np.zeros(int(LEAD*SR), np.float32)]; cursor = LEAD
    scenes = {}; order = []; lrec = []
    for li, row in enumerate(LINES):
        sc, sp, gap = row[0], row[1], row[3]
        if sc not in scenes: scenes[sc] = {"id":sc,"in":round(cursor,3),"out":None}; order.append(sc)
        if sp == "BEAT":
            buf.append(np.zeros(int(gap*SR), np.float32)); cursor += gap
            scenes[sc]["out"] = round(cursor,3); continue
        a = np.load(CL/f"l{li:02d}.npy").astype(np.float32)
        # crop to speech
        thr = 0.012; idx = np.where(np.abs(a) > thr)[0]
        if len(idx): a = a[max(0,idx[0]-int(0.03*SR)):min(len(a),idx[-1]+int(0.10*SR))]
        # even level line-to-line (RMS), short fades so joins don't click
        a = a / max(1e-6, np.sqrt(np.mean(a**2))) * 0.09
        fi, fo = int(0.01*SR), int(0.03*SR)
        a[:fi] *= np.linspace(0,1,fi); a[-fo:] *= np.linspace(1,0,fo)
        st = cursor; buf.append(a); cursor += len(a)/SR
        lrec.append({"scene":sc,"speaker":sp,"in":round(st,3),"out":round(cursor,3),
                     "spoken":spoken_of(row),"cap":caption_of(row)})
        buf.append(np.zeros(int(gap*SR), np.float32)); cursor += gap
        scenes[sc]["out"] = round(cursor,3)
    buf.append(np.zeros(int(0.5*SR), np.float32))
    y = np.concatenate(buf); y = y / max(1e-6, np.abs(y).max()) * 0.95
    END = round(len(y)/SR, 3)
    for k in range(len(order)-1): scenes[order[k]]["out"] = scenes[order[k+1]]["in"]
    scenes[order[-1]]["out"] = END
    raw = HERE/"work"/"voice_raw.wav"; sf.write(raw, y, SR)
    subprocess.run([FF,"-y","-v","error","-i",str(raw),"-af","loudnorm=I=-16:TP=-1.5:LRA=11",
                    "-ar",str(OUT_SR),"-ac","1",str(HERE/"work"/"voice.wav")], check=True)
    json.dump({"END":END,"fps":30,"W":1920,"H":1080,
               "scenes":[scenes[s] for s in order],"lines":lrec},
              open(HERE/"timeline.json","w"), indent=1)
    def ts(t):
        h=int(t//3600);m=int(t%3600//60);s=t%60;return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".",",")
    with open(HERE/"captions.srt","w",encoding="utf-8") as f:
        for n,l in enumerate(lrec,1): f.write(f"{n}\n{ts(l['in'])} --> {ts(l['out'])}\n{l['cap']}\n\n")
    print(f"\nEND={END}s")
    for s in order: print(f"  {s}: {scenes[s]['in']:6.2f} - {scenes[s]['out']:6.2f}")

if __name__ == "__main__":
    t0 = time.time()
    if "--assemble" in sys.argv:
        assemble()
    else:
        from faster_whisper import WhisperModel
        asr = WhisperModel("medium.en", device="cpu", compute_type="int8")
        redo = {int(x) for x in (sys.argv[sys.argv.index("--redo")+1].split(",") if "--redo" in sys.argv else []) if x}
        generate(redo, asr)
        assemble()
    print(f"[{time.time()-t0:.0f}s total]")
