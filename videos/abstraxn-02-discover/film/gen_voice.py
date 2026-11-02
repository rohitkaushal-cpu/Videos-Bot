"""EP2 two-voice VO via edge-tts. Sam=Eric, Pip=Andrew(+pitch), Narrator=Guy.
Outputs work/voice.wav (48k mono), timeline.json (scene+line times), captions.srt.
    python -I -X utf8 gen_voice.py            # synth missing + assemble
    python -I -X utf8 gen_voice.py --assemble # re-assemble from cache only
"""
import asyncio, json, subprocess, sys, re
from pathlib import Path
import edge_tts, imageio_ffmpeg, numpy as np, soundfile as sf

HERE = Path(__file__).parent
CL = HERE/"work"/"cl"; CL.mkdir(parents=True, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000
LEAD = 0.40
VOICE = {"SAM":("en-US-EricNeural","-2%","+0Hz"),
         "PIP":("en-US-AndrewNeural","+3%","+10Hz"),
         "NAR":("en-US-GuyNeural","+0%","+0Hz")}

# (scene, speaker, text, gap_after_seconds).  speaker 'BEAT' = silent hold of `gap` seconds.
LINES = [
 ("S0","SAM","Pip, rain jacket for Saturday. Size M. Under ninety dollars.",0.30),
 ("S0","PIP","On it!",0.55),
 ("S1","NAR","How does an A.I. agent find what to buy?",0.55),
 ("S2","NAR","Last time, we followed one purchase through six layers. Today, we zoom into the first one. Discover.",0.30),
 ("S2","SAM","Back already?",0.22),
 ("S2","PIP","The internet wasn't built for me.",0.55),
 ("S3","BEAT","",2.00),
 ("S3","SAM","So how do you read a store?",0.25),
 ("S3","PIP","Good stores leave a card by the back door.",0.35),
 ("S3","NAR","Instead of reading pages built for people, the agent checks a fixed address on the store's website. A U.C.P. profile lists what the store supports, like checkout, discounts and order tracking, and where to send each request. An A-to-A agent card introduces the store's own agent: its name, its skills, and how to reach it.",0.55),
 ("S4","BEAT","",0.80),
 ("S4","SAM","You searched their shelves directly?",0.25),
 ("S4","PIP","Their catalog speaks my language.",0.35),
 ("S4","NAR","Some stores let the agent search their catalog directly, as M.C.P. tools. Others send their whole catalog to the AI app ahead of time, as a product feed. That's how a shopping assistant can already know what's in stock.",0.55),
 ("S5","BEAT","",0.80),
 ("S5","SAM","Robots talking to robots now?",0.25),
 ("S5","PIP","Saves us both a lot of clicking.",0.35),
 ("S5","NAR","With A-to-A, Pip doesn't scrape a page. It asks Sole Shack's own agent, and gets a structured answer. And because U.C.P. runs over plain A.P.I.s, A-to-A or M.C.P., one store can serve many different agents.",0.55),
 ("S6","NAR","Find the store. Search the shelves. Ask the store's agent. That's discovery.",0.55),
 ("S7","PIP","Found one cheaper. DealDen, fifty-nine dollars!",0.30),
 ("S7","SAM","DealDen? Never heard of them.",0.25),
 ("S7","PIP","Their profile looks great.",0.25),
 ("S7","SAM","Their profile. Written by them.",0.30),
 ("S7","PIP","I can find anyone. I don't know who you trust.",0.30),
 ("S7","SAM","So who decides where you can buy?",0.20),
 ("S7","BEAT","",1.80),
 ("S8","PIP","Let's run that again. With K.Y.I.",0.40),
 ("S8","NAR","K.Y.I. Sam's signed mandate, checked before every agent payment.",0.35),
 ("S8","NAR","Store not on Sam's list? Denied. With a signed receipt.",0.35),
 ("S8","NAR","On the list, inside the limit? Allowed. Same receipt.",0.35),
 ("S8","SAM","You can still show me DealDen, right?",0.25),
 ("S8","PIP","Sure. Buying there is your call.",0.55),
 ("S9","NAR","Agentic Commerce, Explained. Next time: how a store knows your agent is legit.",0.70),
]
# caption text shown on screen (what the viewer reads) can differ from spoken (dots removed)
def caption_text(t):
    return t.replace("A.I.","AI").replace("U.C.P.","UCP").replace("M.C.P.","MCP").replace("A-to-A","A2A").replace("K.Y.I.","KYI").replace("A.P.I.s","APIs")

def wav_of(fn):
    raw = subprocess.run([FF,"-v","error","-i",str(fn),"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).copy()

async def synth(i, speaker, text):
    v,rate,pitch = VOICE[speaker]
    mp3 = CL/f"l{i:02d}.mp3"
    c = edge_tts.Communicate(text, v, rate=rate, pitch=pitch)
    await c.save(str(mp3))
    a = wav_of(mp3)
    # trim leading/trailing near-silence
    thr = 0.012
    idx = np.where(np.abs(a)>thr)[0]
    if len(idx): a = a[max(0,idx[0]-int(0.03*SR)):min(len(a),idx[-1]+int(0.06*SR))]
    sf.write(CL/f"l{i:02d}.wav", a, SR)
    return len(a)/SR

async def main():
    assemble_only = "--assemble" in sys.argv
    if not assemble_only:
        for i,(sc,sp,tx,gap) in enumerate(LINES):
            if sp=="BEAT": continue
            d = await synth(i,sp,tx)
            print(f"  l{i:02d} {sp:3} {d:5.2f}s  {tx[:48]}")
    # assemble
    buf = np.zeros(int(LEAD*SR),np.float32)
    cursor = LEAD
    scenes={}; order=[]; lrec=[]
    for i,(sc,sp,tx,gap) in enumerate(LINES):
        if sc not in scenes: scenes[sc]={"id":sc,"in":round(cursor,3),"out":None}; order.append(sc)
        if sp=="BEAT":
            buf=np.concatenate([buf,np.zeros(int(gap*SR),np.float32)]); cursor+=gap
            scenes[sc]["out"]=round(cursor,3); continue
        a,_=sf.read(CL/f"l{i:02d}.wav",dtype="float32")
        st=cursor; buf=np.concatenate([buf,a]); cursor+=len(a)/SR
        lrec.append({"scene":sc,"speaker":sp,"in":round(st,3),"out":round(cursor,3),
                     "spoken":tx,"cap":caption_text(tx)})
        buf=np.concatenate([buf,np.zeros(int(gap*SR),np.float32)]); cursor+=gap
        scenes[sc]["out"]=round(cursor,3)
    # tail
    buf=np.concatenate([buf,np.zeros(int(0.5*SR),np.float32)]); END=round(len(buf)/SR,3)
    # set scene outs to next scene in
    for k in range(len(order)-1): scenes[order[k]]["out"]=scenes[order[k+1]]["in"]
    scenes[order[-1]]["out"]=END
    # loudness normalize to -16 (two-pass light)
    sf.write(HERE/"work"/"voice_raw.wav",buf,SR)
    subprocess.run([FF,"-y","-v","error","-i",str(HERE/"work"/"voice_raw.wav"),
                    "-af","loudnorm=I=-16:TP=-1.5:LRA=11","-ar",str(SR),"-ac","1",str(HERE/"work"/"voice.wav")],check=True)
    tl={"END":END,"fps":30,"W":1920,"H":1080,
        "scenes":[scenes[s] for s in order],"lines":lrec}
    json.dump(tl,open(HERE/"timeline.json","w"),indent=1)
    # SRT
    def ts(t):
        h=int(t//3600);m=int(t%3600//60);s=t%60;return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".",",")
    with open(HERE/"captions.srt","w",encoding="utf-8") as f:
        for n,l in enumerate(lrec,1):
            f.write(f"{n}\n{ts(l['in'])} --> {ts(l['out'])}\n{l['cap']}\n\n")
    print(f"\nEND={END}s  scenes:")
    for s in order: print(f"  {s}: {scenes[s]['in']:6.2f} - {scenes[s]['out']:6.2f}")

asyncio.run(main())
