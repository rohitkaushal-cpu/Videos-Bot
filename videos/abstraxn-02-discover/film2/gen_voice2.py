"""Video 2 single-narrator VO (premium documentary) via edge-tts.
Outputs work/voice.wav, timeline.json (scene+line times), captions.srt."""
import asyncio, json, subprocess, sys, re
from pathlib import Path
import edge_tts, imageio_ffmpeg, numpy as np, soundfile as sf

HERE = Path(__file__).parent
CL = HERE/"work"/"cl"; CL.mkdir(parents=True, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000; LEAD = 0.5
VOICE = ("en-GB-RyanNeural","-4%","+0Hz")

# (scene, text, gap_after). scene 'BEAT' => silent hold.
LINES = [
 ("HOOK","An A.I. agent just bought a rain jacket. Size medium. Under ninety dollars. It took nine seconds.",0.45),
 ("HOOK","Here's the part nobody shows you. How did it find anything at all?",0.75),
 ("NOISE","The web was built for human eyes. Pop-ups. Banners. Pages that rearrange themselves. An agent just sees noise.",0.45),
 ("NOISE","So the good stores started leaving a second entrance. A machine-readable one.",0.40),
 ("WAYS","There are three ways in.",0.60),
 ("FIND","First, find the store. At a fixed address on the site, a profile spells out what the store supports, and where to send each request.",0.35),
 ("FIND","That's the U.C.P. profile. Beside it, an A-two-A agent card names the store's own agent, and how to reach it.",0.55),
 ("SEARCH","Then, search the shelves. Some stores expose their catalog as tools the agent can call. That's M.C.P.",0.35),
 ("SEARCH","Others push their whole catalog to the app ahead of time, as a product feed. So an assistant already knows what's in stock.",0.55),
 ("ASK","And when it's faster to just ask, one agent talks to another, and gets a clean, structured answer back. That's A-two-A.",0.55),
 ("MAP","Find the store. Search the shelves. Ask its agent. That is discovery.",0.70),
 ("TWIST","But being found is not the same as being trusted.",0.45),
 ("TWIST","The agent turns up a store you've never heard of. Cheaper. Its profile looks flawless. Written, of course, by the store.",0.50),
 ("TWIST","Every protocol here answers one question. What can I find. None of them answer, where am I allowed to buy.",0.55),
 ("KYI","That is a different question. And it needs a different check.",0.45),
 ("KYI","K.Y.I. One signed mandate, checked before every agent payment.",0.45),
 ("KYI","Off your list? Denied. With a signed receipt.",0.45),
 ("KYI","On your list, inside your limit? Allowed. The same receipt, every time.",0.60),
 ("END","Agents can reach any store. Your intent decides which ones.",0.55),
 ("END","Agentic Commerce, explained. By Abstraxn.",0.80),
]
def cap(t):
    return (t.replace("A.I.","AI").replace("U.C.P.","UCP").replace("M.C.P.","MCP")
             .replace("A-two-A","A2A").replace("K.Y.I.","KYI"))

def wav_of(fn):
    raw=subprocess.run([FF,"-v","error","-i",str(fn),"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True,check=True).stdout
    return np.frombuffer(raw,np.float32).copy()

async def synth(i,text):
    v,rate,pitch=VOICE
    mp3=CL/f"l{i:02d}.mp3"
    await edge_tts.Communicate(text,v,rate=rate,pitch=pitch).save(str(mp3))
    a=wav_of(mp3); thr=0.012; idx=np.where(np.abs(a)>thr)[0]
    if len(idx): a=a[max(0,idx[0]-int(0.03*SR)):min(len(a),idx[-1]+int(0.08*SR))]
    sf.write(CL/f"l{i:02d}.wav",a,SR); return len(a)/SR

async def main():
    if "--assemble" not in sys.argv:
        for i,(sc,tx,g) in enumerate(LINES):
            d=await synth(i,tx); print(f"  l{i:02d} {d:5.2f}s {tx[:50]}")
    buf=np.zeros(int(LEAD*SR),np.float32); cursor=LEAD
    scenes={}; order=[]; lrec=[]
    for i,(sc,tx,g) in enumerate(LINES):
        if sc not in scenes: scenes[sc]={"id":sc,"in":round(cursor,3),"out":None}; order.append(sc)
        a,_=sf.read(CL/f"l{i:02d}.wav",dtype="float32"); st=cursor
        buf=np.concatenate([buf,a]); cursor+=len(a)/SR
        lrec.append({"scene":sc,"in":round(st,3),"out":round(cursor,3),"spoken":tx,"cap":cap(tx)})
        buf=np.concatenate([buf,np.zeros(int(g*SR),np.float32)]); cursor+=g
        scenes[sc]["out"]=round(cursor,3)
    buf=np.concatenate([buf,np.zeros(int(0.6*SR),np.float32)]); END=round(len(buf)/SR,3)
    for k in range(len(order)-1): scenes[order[k]]["out"]=scenes[order[k+1]]["in"]
    scenes[order[-1]]["out"]=END
    sf.write(HERE/"work"/"voice_raw.wav",buf,SR)
    subprocess.run([FF,"-y","-v","error","-i",str(HERE/"work"/"voice_raw.wav"),"-af","loudnorm=I=-16:TP=-1.5:LRA=11","-ar",str(SR),"-ac","1",str(HERE/"work"/"voice.wav")],check=True)
    json.dump({"END":END,"fps":30,"W":1920,"H":1080,"scenes":[scenes[s] for s in order],"lines":lrec},open(HERE/"timeline.json","w"),indent=1)
    def ts(t):
        h=int(t//3600);m=int(t%3600//60);s=t%60;return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".",",")
    with open(HERE/"captions.srt","w",encoding="utf-8") as f:
        for n,l in enumerate(lrec,1): f.write(f"{n}\n{ts(l['in'])} --> {ts(l['out'])}\n{l['cap']}\n\n")
    print(f"\nEND={END}s")
    for s in order: print(f"  {s}: {scenes[s]['in']:6.2f} - {scenes[s]['out']:6.2f}")
asyncio.run(main())
