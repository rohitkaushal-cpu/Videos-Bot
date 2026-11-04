"""EP2 VO via Chatterbox voice-cloning of EP1's own Sam / Pip / Narrator.
Refs cut from E:\\Downloads\\ep1-16x9.mp4 into voice-ref/{sam,pip,nar}-ref.wav.
Script matches the authored EP2 storyboard spec (narrator for card facts + Sam/Pip banter).

    python -I -X utf8 gen_voice.py                 # generate missing takes + assemble
    python -I -X utf8 gen_voice.py --redo 7,12      # regenerate just these lines
    python -I -X utf8 gen_voice.py --assemble       # re-assemble from cache only

Output: work/voice.wav (48k mono, -16 LUFS), timeline.json, captions.srt.
"""
import os, sys, json, re, subprocess, tempfile, time
os.environ["CUDA_VISIBLE_DEVICES"] = ""   # CPU
from pathlib import Path
from difflib import SequenceMatcher
import numpy as np, soundfile as sf, imageio_ffmpeg, torch

HERE = Path(__file__).parent
REF = HERE/"voice-ref"
CL = HERE/"work"/"cl"; CL.mkdir(parents=True, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 24000
OUT_SR = 48000
LEAD = 0.45
TAKES = 2
REFW = {"SAM": REF/"sam-ref.wav", "PIP": REF/"pip-ref.wav", "NAR": REF/"nar-ref.wav"}
GEN = {"SAM": dict(exaggeration=0.55, cfg_weight=0.5, temperature=0.75),
       "PIP": dict(exaggeration=0.6,  cfg_weight=0.45, temperature=0.8),
       "NAR": dict(exaggeration=0.4,  cfg_weight=0.5, temperature=0.7)}

# (scene, speaker, caption_text, gap_after_s [, spoken_override]).  speaker 'BEAT' = silent hold.
LINES = [
 ("S0","SAM","Pip, rain jacket for Saturday. Size M. Under $90.",0.25,
             "Pip, rain jacket for Saturday. Size M. Under ninety dollars."),
 ("S0","PIP","On it!",0.60),
 ("S1","NAR","How does an AI agent find what to buy?",0.60,
             "How does an A I agent find what to buy?"),
 ("S2","NAR","Last time, we followed one purchase through six layers.",0.20),
 ("S2","NAR","Today, we zoom into the first one. Discover.",0.50),
 ("S2","SAM","Back already?",0.25),
 ("S2","PIP","The internet wasn't built for me.",0.55),
 ("S3","SAM","So how do you read a store?",0.25),
 ("S3","PIP","Good stores leave a card by the back door.",0.40),
 ("S3","NAR","Instead of reading pages built for people, the agent checks a fixed address on the store's website.",0.25),
 ("S3","NAR","A UCP profile lists what the store supports, like checkout, discounts and order tracking, and where to send each request.",0.25,
             "A U C P profile lists what the store supports, like checkout, discounts and order tracking, and where to send each request."),
 ("S3","NAR","An A2A agent card introduces the store's own agent: its name, its skills, and how to reach it.",0.55,
             "An A to A agent card introduces the store's own agent: its name, its skills, and how to reach it."),
 ("S4","SAM","You searched their shelves directly?",0.25),
 ("S4","PIP","Their catalog speaks my language.",0.40),
 ("S4","NAR","Some stores let the agent search their catalog directly, as MCP tools.",0.25,
             "Some stores let the agent search their catalog directly, as M C P tools."),
 ("S4","NAR","Others send their whole catalog to the AI app ahead of time, as a product feed.",0.25),
 ("S4","NAR","That's how a shopping assistant can already know what's in stock.",0.55),
 ("S5","SAM","Robots talking to robots now?",0.25),
 ("S5","PIP","Saves us both a lot of clicking.",0.40),
 ("S5","NAR","With A2A, Pip doesn't scrape a page. It asks Sole Shack's own agent, and gets a structured answer.",0.25,
             "With A to A, Pip doesn't scrape a page. It asks Sole Shack's own agent, and gets a structured answer."),
 ("S5","NAR","And because UCP runs over plain APIs, A2A or MCP, one store can serve many different agents.",0.55,
             "And because U C P runs over plain A P eyes, A to A or M C P, one store can serve many different agents."),
 ("S6","NAR","Find the store. Search the shelves. Ask the store's agent.",0.30),
 ("S6","NAR","That's discovery.",0.55),
 ("S7","PIP","Found one cheaper. DealDen, fifty-nine dollars!",0.30,
             "Found one cheaper. Deal Den, fifty-nine dollars!"),
 ("S7","SAM","DealDen? Never heard of them.",0.25,"Deal Den? Never heard of them."),
 ("S7","PIP","Their profile looks great.",0.25),
 ("S7","SAM","Their profile. Written by them.",0.30),
 ("S7","PIP","I can find anyone. I don't know who you trust.",0.30),
 ("S7","SAM","So who decides where you can buy?",0.30),
 ("S7","BEAT","",1.80),
 ("S8","PIP","Let's run that again. With KYI.",0.40,"Let's run that again. With Kay Why Eye."),
 ("S8","NAR","KYI. Sam's signed mandate, checked before every agent payment.",0.35,
             "Kay Why Eye. Sam's signed mandate, checked before every agent payment."),
 ("S8","NAR","Store not on Sam's list? Denied. With a signed receipt.",0.35),
 ("S8","NAR","On the list, inside the limit? Allowed. Same receipt.",0.45),
 ("S8","SAM","You can still show me DealDen, right?",0.25,"You can still show me Deal Den, right?"),
 ("S8","PIP","Sure. Buying there is your call.",0.60),
 ("S9","NAR","Agentic Commerce, Explained.",0.40),
 ("S9","NAR","Next time: how a store knows your agent is legit.",0.70),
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

def hfnoise(a):
    """Max high-freq energy ratio over voiced 0.2s windows — flags Chatterbox buzz/garble artifacts."""
    w=int(0.2*SR); worst=0.0
    for i in range(0,max(1,len(a)-w),w//2):
        s=a[i:i+w]
        if np.sqrt(np.mean(s**2))>0.03:
            f=np.abs(np.fft.rfft(s)); fr=np.fft.rfftfreq(len(s),1/SR)
            worst=max(worst, float(f[fr>6500].sum()/(f.sum()+1e-9)))
    return worst

def generate(redo, asr):
    import gc
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    tts = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    for li, row in enumerate(LINES):
        sc, sp = row[0], row[1]
        if sp == "BEAT": continue
        cache = CL/f"l{li:02d}.npy"
        if cache.exists() and li not in redo: continue
        text = spoken_of(row); target = nz(text); best = None
        takes = TAKES if li not in redo else max(TAKES, 6)
        for k in range(takes):
            torch.manual_seed(100 + li*10 + k)
            with torch.inference_mode():                              # no autograd graph = no per-line memory creep
                wav = tts.generate(text, language_id="en", audio_prompt_path=str(REFW[sp]), **GEN[sp])
            a = wav.squeeze(0).cpu().numpy().astype(np.float32)
            del wav
            fn = os.path.join(tempfile.gettempdir(), "ep2_take.wav"); sf.write(fn, a, tts.sr)
            segs,_ = asr.transcribe(audio16k(fn), language="en", beam_size=3)
            heard = " ".join(s.text for s in segs)
            noise = hfnoise(a)
            score = sim(target, nz(heard)) - 0.7*max(0, noise-0.28)   # penalise noisy/garbled takes
            if best is None or score > best[0]: best = (score, a, heard, noise)
            if sim(target, nz(heard)) > 0.93 and noise < 0.30: break
        np.save(cache, best[1])
        gc.collect()                                                 # release take tensors before the next line
        print(f"  l{li:02d} {sp:3} score {best[0]:.2f} noise {best[3]:.2f}  {text[:40]!r}  |  {best[2].strip()[:40]!r}", flush=True)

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
        thr = 0.012; idx = np.where(np.abs(a) > thr)[0]
        if len(idx): a = a[max(0,idx[0]-int(0.03*SR)):min(len(a),idx[-1]+int(0.10*SR))]
        # noise gate: attenuate between-word pauses where Chatterbox leaves faint hiss/buzz
        win=int(0.025*SR); env=np.sqrt(np.convolve(np.pad(a,(win,win),mode='edge')**2, np.ones(win)/win,'same'))[win:win+len(a)]
        pk=np.percentile(env,95)+1e-6; g=np.clip((env/pk-0.07)/0.10,0,1)
        k=max(1,int(0.02*SR)); g=np.convolve(np.pad(g,(k,k),mode='edge'), np.ones(2*k)/(2*k),'same')[k:k+len(a)]
        a = a*(0.06+0.94*g)
        a = a / max(1e-6, np.sqrt(np.mean(a**2))) * 0.09
        fi, fo = int(0.01*SR), int(0.03*SR)
        a[:fi] *= np.linspace(0,1,fi); a[-fo:] *= np.linspace(1,0,fo)
        # actual speech end within the clip (mouth/bulb stop here, not at the padded slot end)
        wn=max(1,int(0.03*SR)); wenv=np.sqrt(np.convolve(a**2,np.ones(wn)/wn,'same'))
        wpk=np.percentile(wenv,95)+1e-6; wl=np.where(wenv>0.18*wpk)[0]
        sdur=round((wl[-1]/SR) if len(wl) else len(a)/SR, 3)
        # per-frame mouth track (30fps) from a tighter envelope: open on syllables, closed in gaps -> real lip-sync
        mn=max(1,int(0.014*SR)); menv=np.sqrt(np.convolve(a**2,np.ones(mn)/mn,'same'))
        mpk=np.percentile(menv,96)+1e-6; FPS=30; nfr=max(1,int(round(sdur*FPS)))
        mth=''.join('1' if menv[min(int(fi/FPS*SR),len(menv)-1)] > 0.22*mpk else '0' for fi in range(nfr))
        st = cursor; buf.append(a); cursor += len(a)/SR
        lrec.append({"scene":sc,"speaker":sp,"in":round(st,3),"out":round(cursor,3),"sdur":sdur,"mouth":mth,
                     "spoken":spoken_of(row),"cap":caption_of(row)})
        buf.append(np.zeros(int(gap*SR), np.float32)); cursor += gap
        scenes[sc]["out"] = round(cursor,3)
    buf.append(np.zeros(int(0.5*SR), np.float32))
    y = np.concatenate(buf); y = y / max(1e-6, np.abs(y).max()) * 0.95
    END = round(len(y)/SR, 3)
    for k in range(len(order)-1): scenes[order[k]]["out"] = scenes[order[k+1]]["in"]
    scenes[order[-1]]["out"] = END
    raw = HERE/"work"/"voice_raw.wav"; sf.write(raw, y, SR)
    subprocess.run([FF,"-y","-v","error","-i",str(raw),"-af","lowpass=7600,loudnorm=I=-16:TP=-1.5:LRA=11",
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
