import json, re, os

WORK=r"E:\Antier-Video\leeza-shubham\work"
tx=json.load(open(os.path.join(WORK,"full_transcript.json"),encoding="utf-8"))

# ---- heuristic diarisation ----
# Leeza = host/interviewer: asks questions, short, 2nd-person ("you", "your thoughts"), ends with "?"
# Shubham = expert: long technical answers, "so", "algorithm", named tech.
HOST_CUES=["welcome to","your thoughts","another question","i have another","so is it only",
           "how prepared are you","in your thoughts","is it the real thing","so there is a saying",
           "so you are saying","hope you are doing","how are you","so how","would the shift",
           "is industry doing","so shubham","let me ask","my next question","thank you"]
TECH=["algorithm","secp","curve","nist","mldsa","slhdsa","ml-dsa","slh-dsa","erc","bip","qubit",
      "cryptograph","lattice","private key","post quantum","signature","hash","blockchain protocol"]

def is_question(t):
    return t.strip().endswith("?")
def host_score(t):
    tl=t.lower(); s=0
    for c in HOST_CUES:
        if c in tl: s+=2
    if is_question(t): s+=1
    if len(t.split())<14: s+=0.5
    return s
def tech_score(t):
    tl=t.lower(); return sum(1 for c in TECH if c in tl)

segs=[]
for s in tx:
    t=s["text"].strip()
    spk = "host" if host_score(t)>=2 else "expert"
    segs.append({"start":s["start"],"end":s["end"],"text":t,"spk":spk,"tech":tech_score(t)})

# merge consecutive same-speaker into "turns"
turns=[]
for s in segs:
    if turns and turns[-1]["spk"]==s["spk"] and s["start"]-turns[-1]["end"]<2.0:
        turns[-1]["end"]=s["end"]; turns[-1]["lines"].append(s)
        turns[-1]["tech"]+=s["tech"]
    else:
        turns.append({"spk":s["spk"],"start":s["start"],"end":s["end"],"tech":s["tech"],"lines":[s]})

# ---- camera assignment ----
# host turn -> Leeza single (0238), question card if it's a question
# expert turn -> alternate Shubham single (0149) <-> front 2-shot; tech-heavy sub-span -> 60/40 UI split
OFF={"front":0.0,"shub":-0.398,"leeza":1.479}
SRC={"front":r"E:\Videos\Leeza and Shubham\Front\IMG_1094.MOV",
     "shub":r"E:\Videos\Leeza and Shubham\Side\IMG_0149.MOV",
     "leeza":r"E:\Videos\Leeza and Shubham\Side\IMG_0238.MOV"}

edl=[]  # each: {t0,t1,cam, src_in, src, ui(bool)}
qcards=[]
flip=0
for tn in turns:
    dur=tn["end"]-tn["start"]
    if tn["spk"]=="host":
        cam="leeza"
        # question card for a genuine question turn >1.5s
        qtext=" ".join(l["text"] for l in tn["lines"])
        if "?" in qtext and dur>1.2:
            qcards.append({"t":tn["start"],"text":qtext})
        edl.append({"t0":tn["start"],"t1":tn["end"],"cam":cam,"ui":False})
    else:
        # break long expert turns into ~10-16s shots, alternate cam, tech->ui
        t=tn["start"]
        while t < tn["end"]-0.4:
            seg_end=min(t+13.0, tn["end"])
            # is this sub-span tech heavy?
            texts=[l for l in tn["lines"] if l["start"]<seg_end and l["end"]>t]
            tech=sum(l["tech"] for l in texts)
            if tech>=1:
                cam="shub"; ui=True
            else:
                cam = "shub" if flip%2==0 else "front"; ui=False; flip+=1
            edl.append({"t0":t,"t1":seg_end,"cam":cam,"ui":ui})
            t=seg_end

# ---- captions: every transcript line, split long lines ----
def wrap(t,maxc=46):
    words=t.split(); lines=[]; cur=""
    for w in words:
        if len(cur)+len(w)+1<=maxc: cur=(cur+" "+w).strip()
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines[:2]  # max 2 lines on pill
caps=[{"t0":s["start"],"t1":s["end"],"lines":wrap(s["text"])} for s in segs]

plan={"off":OFF,"src":SRC,"edl":edl,"qcards":qcards,"caps":caps,
      "n_turns":len(turns),"dur":tx[-1]["end"]}
json.dump(plan,open(os.path.join(WORK,"edit_plan.json"),"w",encoding="utf-8"),indent=1)

# summary
host_t=sum(t["end"]-t["start"] for t in turns if t["spk"]=="host")
exp_t=sum(t["end"]-t["start"] for t in turns if t["spk"]=="expert")
ncam={}
for e in edl: ncam[e["cam"]]=ncam.get(e["cam"],0)+1
ui_n=sum(1 for e in edl if e["ui"])
print(f"duration: {tx[-1]['end']:.0f}s  turns:{len(turns)}  host {host_t:.0f}s / expert {exp_t:.0f}s")
print(f"edl shots:{len(edl)}  cam counts:{ncam}  ui(60/40) beats:{ui_n}")
print(f"question cards:{len(qcards)}  captions:{len(caps)}")
print("--- question cards ---")
for q in qcards: print(f" {q['t']:6.1f}  {q['text'][:70]}")
