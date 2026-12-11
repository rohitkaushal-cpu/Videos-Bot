# -*- coding: utf-8 -*-
"""Full-film orchestrator for the Leeza & Shubham post-quantum interview (4K, v1).

Renders the approved 33-beat storyboard as the real film: graded multicam (libplacebo on the HLG cams,
scale on the bt709 single), verbatim caption pills, animated 40/60 UI cards (pre-rendered by
card_render.py), blue-wipe question cards, dip-to-navy statement cards, Getty b-roll, lower thirds,
intro sting + animated end card, and the voice + music mix.

Per-beat, resumable: each beat -> beats/<nn>_<name>.mp4 (skipped if present). Then concat + audio mux.

    python -I -X utf8 render_full.py            # all beats, then assemble
    python -I -X utf8 render_full.py 1 7         # render beats 1..7 only (validation slice)
    python -I -X utf8 render_full.py assemble     # concat existing beats + mux audio

HOLD: v1 keeps ALL spoken audio verbatim (no micro-cuts) per PROGRESS.md.
"""
import os, sys, json, subprocess, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 3840, 2160, 30
S = 2                       # 4K scale vs the 1920-based storyboard geometry

# Palette: main blue dominant; 5 spot colours (blue->teal ramp) for stepped cards,
# chips and stat accents only. Reveals + statement cards stay pure BLUE.
BLUE = "#006edf"            # main
SPOT = ["#1A2676","#2340AC","#2460E0","#1BA3DE","#2EE0C6"]  # indigo->royal->blue->sky->teal
SPOT_SAFE = "#2EE0C6"       # teal = safe / proven / done
SPOT_DARK = "#1A2676"       # indigo = darkest step / grounds
HERE = Path(__file__).parent
RD = Path(r"E:\Antier-Video\leeza-shubham\render")
WORK = Path(r"E:\Antier-Video\leeza-shubham\work")
SB = Path(r"C:\Users\Rohit-ATR456\AppData\Local\Temp\claude\a361d6b5e9404c4f\78d2b4b8-bd94-4bef-a646-52231aa5b58e\scratchpad\sb_img")
SRCDIR = Path(r"E:\Videos\Leeza and Shubham")
FONTS = WORK / "fonts"
BEATS_DIR = RD / "beats"; BEATS_DIR.mkdir(parents=True, exist_ok=True)
TMP = RD / "tmp"; TMP.mkdir(exist_ok=True)

CHROME = next((c for c in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"] if os.path.exists(c)), None)
# Keep Chrome's auto scratch (scoped_dir*) off C: — point its TEMP at this drive (RD/TMP live on E:).
import shutil as _shutil
CHROME_TMP = TMP / "_chrometemp"; _shutil.rmtree(CHROME_TMP, ignore_errors=True); CHROME_TMP.mkdir(parents=True, exist_ok=True)
CHROME_ENV = {**os.environ, "TEMP": str(CHROME_TMP), "TMP": str(CHROME_TMP)}
CHROME_QUIET = ["--no-first-run","--disable-breakpad","--disable-crash-reporter","--disable-features=Crashpad"]
def chrome_cleanup(): _shutil.rmtree(CHROME_TMP, ignore_errors=True)
PL = "libplacebo=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv:tonemapping=bt.2446a"

CAM = {"front": SRCDIR/"Front"/"IMG_1094.MOV", "shub": SRCDIR/"Side"/"IMG_0149.MOV",
       "leeza": SRCDIR/"Side"/"IMG_0238.MOV"}
OFF = {"front": 0.0, "shub": -0.398, "leeza": 1.479}   # side_time = front_time + off
HLG = {"front", "leeza"}                                 # these need libplacebo; shub is bt709
def font(n, s): return ImageFont.truetype(str(FONTS/n), s)

# ---------- BEATS (start sec on the front/transcript clock; end = next start) ----------
# kind: sting|plain|qcard|ui|broll|statement|endcard   cam: front|shub|leeza
B = [
 dict(name="sting",  t=0.0,  kind="sting"),
 dict(name="cold",   t=0.0,  kind="plain", cam="front"),
 # Order follows the audio: Leeza opens (31.4s "welcome to today's session"),
 # then she names Shubham at 35.0s ("We have Shubham Gupta...") -> his reveal fires there.
 dict(name="iLeeza", t=31,   kind="reveal", who="leeza", cam="leeza", lt=("Leeza Singh","Product Owner")),
 dict(name="iShub",  t=35,   kind="reveal", who="shub",  cam="shub",  lt=("Shubham Gupta","Head of Blockchain, Antier")),
 dict(name="Q1", t=52, kind="qcard", qn=1, q="Why is everyone in crypto talking about post-quantum?", hl="post-quantum?"),
 dict(name="a1",     t=62,   kind="plain", cam="shub"),
 dict(name="crypto", t=80,   kind="ui", card="crypto", cam="shub"),
 dict(name="front1", t=130,  kind="plain", cam="front"),
 dict(name="Q2", t=148, kind="qcard", qn=2, q="Is it real, or just a word out there?", hl="real,"),
 dict(name="a2",     t=160,  kind="plain", cam="shub"),
 dict(name="quantum",t=172,  kind="broll", clip="broll_quantum.mp4",
      stat=("~100","qubits today","Tens of thousands needed to break a key"), cap="It's real, and it's being built right now."),
 dict(name="Q3", t=245, kind="qcard", qn=3, q="Is it only Bitcoin that is exposed?", hl="only Bitcoin"),
 dict(name="wallet", t=255,  kind="ui", card="wallet", cam="shub"),
 dict(name="stmt1",  t=324,  kind="plain", cam="front"),  # "save now, decrypt later" — front 2-shot, no card
 dict(name="Q4", t=340, kind="qcard", qn=4, q="Is the industry doing anything about it?", hl="doing anything"),
 dict(name="nist",   t=348,  kind="ui", card="nist", cam="shub"),
 dict(name="eth",    t=390,  kind="ui", card="eth", cam="shub"),
 dict(name="Q5", t=421, kind="qcard", qn=5, q="How prepared are you for the shift?", hl="prepared"),
 dict(name="erc",    t=480,  kind="ui", card="erc", cam="shub"),
 dict(name="Q6", t=506, kind="qcard", qn=6, q="What does building for the quantum world involve?", hl="building"),
 dict(name="qday",   t=580,  kind="ui", card="qday", cam="shub"),
 dict(name="Q7", t=597, kind="qcard", qn=7, q="Why hybrid, not just switch the algorithm?", hl="hybrid,"),
 dict(name="a7",     t=604,  kind="plain", cam="shub"),
 dict(name="hybrid", t=622,  kind="ui", card="hybrid", cam="shub"),
 dict(name="Q8", t=662, kind="qcard", qn=8, q="Can other projects learn from this?", hl="learn"),
 dict(name="nodes",  t=672,  kind="broll", clip="broll_nodes.mp4",
      keyline=('The whole <span class="cy">network</span><br>has to move.', "not one wallet")),
 dict(name="Q9", t=704, kind="qcard", qn=9, q="Is there a roadmap or mantra to follow?", hl="mantra"),
 dict(name="Q10", t=764, kind="qcard", qn=10, q="If Q-day is years away, why act today?", hl="act today?"),
 dict(name="stmt2",  t=790,  kind="plain", cam="front"),  # reprise "save now, decrypt later" — front 2-shot, no card
 dict(name="Q11", t=828, kind="qcard", qn=11, q="What should founders do this week?", hl="this week?"),
 dict(name="founders",t=835, kind="ui", card="founders", cam="shub"),
 dict(name="close",  t=875,  kind="plain", cam="front"),  # front 2-shot: "thank you, Shubham" shows both; no lower-third (named in opener)
 dict(name="endcard",t=890.62, kind="endcard"),
]
BODY_END = 890.62
for i, b in enumerate(B):
    b["end"] = B[i+1]["t"] if i+1 < len(B) and b["kind"] != "sting" else (2.4 if b["kind"]=="sting" else BODY_END)
B[0]["end"] = 2.4                    # sting fixed 2.4s (prepended, not on body clock)
B[-1]["dur"] = 6.0                   # end card length

def run(cmd, env=None):
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if r.returncode != 0:
        sys.stderr.write(" ".join(str(c) for c in cmd[:6]) + " ...\n" + r.stderr[-2000:] + "\n")
        raise SystemExit("ffmpeg/cmd failed")

# ---------- caption pills (verbatim transcript) ----------
CAPS = json.load(open(WORK/"edit_plan.json", encoding="utf-8"))["caps"]
def cap_png(lines, path):
    FS=74; PADX=52; PADT=20; PADB=30; RAD=22; GAP=112; LINE=int(FS*1.25); BG=(5,10,40,205)
    fnt=font("Inter-Medium.otf",FS)
    img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    widths=[d.textbbox((0,0),ln,font=fnt)[2] for ln in lines]
    tw=max(widths); th=LINE*len(lines); pw=tw+2*PADX; ph=th+PADT+PADB
    px=(W-pw)//2; py=H-GAP-ph
    d.rounded_rectangle((px,py,px+pw,py+ph),radius=RAD,fill=BG)
    y=py+PADT
    for ln,w in zip(lines,widths):
        d.text(((W-w)//2,y),ln,font=fnt,fill=(255,255,255,255)); y+=LINE
    img.save(path)

def caps_overlay_filter(t0, t1, in_label, idx_start):
    """Return (filter_str, extra_inputs, out_label) overlaying every caption whose span hits [t0,t1)."""
    segs=[c for c in CAPS if c["t1"]>t0 and c["t0"]<t1 and c.get("lines")]
    inputs=[]; fc=""; prev=in_label; ii=idx_start
    for k,c in enumerate(segs):
        p=TMP/f"cap_{int(c['t0']*1000)}.png"
        if not p.exists(): cap_png(c["lines"][:2], p)
        inputs += ["-loop","1","-framerate",str(FPS),"-t",f"{t1-t0:.3f}","-i",str(p)]
        a=max(0,c["t0"]-t0); b=min(t1-t0,c["t1"]-t0)
        nxt=f"cp{k}"
        fc += (f"[{ii}:v]format=rgba,fade=t=in:st={a:.3f}:d=0.12:alpha=1,"
               f"fade=t=out:st={max(a,b-0.18):.3f}:d=0.18:alpha=1[cl{k}];"
               f"[{prev}][cl{k}]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[{nxt}];")
        prev=nxt; ii+=1
    return fc, inputs, prev, ii

# ---------- lower third ----------
def lt_png(nm, rl, path):
    fn=font("Inter-ExtraBold.otf",54); fr=font("Inter-Medium.otf",34)
    img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    x=int(.055*W); y=int(.80*H)
    nw=d.textbbox((0,0),nm,font=fn)[2]; rw=d.textbbox((0,0),rl,font=fr)[2]
    bw=max(nw,rw)+120; bh=170
    d.rounded_rectangle((x,y,x+bw,y+bh),radius=18,fill=(5,10,40,210))
    d.rectangle((x,y+24,x+9,y+bh-24),fill=(12,158,218,255))
    d.text((x+34,y+30),nm,font=fn,fill=(255,255,255,255))
    d.text((x+34,y+98),rl,font=fr,fill=(173,200,220,255))
    img.save(path)

# ---------- camera segment (graded) ----------
def cam_segment(cam, t0, t1, out):
    src=CAM[cam]; off=OFF[cam]; dur=t1-t0; ss=t0+off
    vf=(f"{PL},format=yuv420p," if cam in HLG else "")+f"scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1"
    run(["ffmpeg","-y","-ss",f"{ss:.3f}","-t",f"{dur:.3f}","-i",str(src),"-vf",vf,
         "-an","-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p",str(out),"-loglevel","error"])

# ---------- chrome one-shot PNG (qcard / statement full-frame) ----------
def chrome_png(html, out, w=W, h=H):
    f=TMP/"page.html"; f.write_text(html,encoding="utf-8")
    for a in SB.glob("antier-full.svg"):
        (TMP/"antier-full.svg").write_bytes(a.read_bytes())
    run([CHROME,"--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars",
         f"--window-size={w},{h}","--default-background-color=00000000",*CHROME_QUIET,
         f"--screenshot={out}", f"file:///{f.as_posix()}"], env=CHROME_ENV)

ROOT="--ink:#0A1628;--cy:#0C9EDA;--cy2:#49C4F2;"
def qcard_html(qn,q,hl):
    h=q.replace(hl,f'<span style="color:#fff">{hl}</span>') if hl else q
    return (f'<!doctype html><meta charset=utf-8><style>:root{{{ROOT}}}*{{margin:0;box-sizing:border-box}}'
            f'html,body{{width:{W}px;height:{H}px;font-family:Inter,sans-serif;overflow:hidden}}'
            f'.qc{{position:absolute;inset:0;background:#006edf;display:flex;flex-direction:column;justify-content:center;padding:0 9%}}'
            f'.k{{font-size:{13*S}px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:rgba(255,255,255,.72);margin-bottom:{17*S}px}}'
            f'h3{{font-size:{42*S}px;font-weight:800;color:rgba(255,255,255,.72);letter-spacing:-.022em;line-height:1.08;max-width:80%}}'
            f'</style><div class=qc><div class=k>Question {qn:02d}</div><h3>{h}</h3></div>')
def stmt_html(eb,l1,l2):
    return (f'<!doctype html><meta charset=utf-8><style>:root{{{ROOT}}}*{{margin:0;box-sizing:border-box}}'
            f'html,body{{width:{W}px;height:{H}px;font-family:Inter,sans-serif;overflow:hidden}}'
            f'.sc{{position:absolute;inset:0;background:radial-gradient(130% 120% at 50% 0%,#0d2036,#05101f 70%);display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:0 11%}}'
            f'.q div{{color:#fff;font-weight:800;font-size:{58*S}px;line-height:1.06;letter-spacing:-.025em}}'
            f'.q div.hl{{color:var(--cy2)}}'
            f'.eb{{margin-top:{28*S}px;font-size:{14*S}px;font-weight:600;color:#8fb4d6}}'
            f'.eb::before{{content:"";display:block;width:{40*S}px;height:{2*S}px;background:var(--cy2);margin:0 auto {12*S}px;opacity:.7}}'
            f'</style><div class=sc><div class=q><div>{l1}</div><div class=hl>{l2}</div></div><div class=eb>{eb}</div></div>')

# ---------- rounded-rect alpha mask ----------
def rrect_mask(w, h, r, path):
    m=Image.new("L",(w,h),0); d=ImageDraw.Draw(m)
    d.rounded_rectangle((0,0,w-1,h-1),radius=r,fill=255); m.save(path)

# person panel + card panel geometry (4K); panel dims forced even for yuv420p
def ev(x): return int(x)//2*2
PX, PY, PW_, PH_ = int(.43*W), ev(.042*H), ev(.54*W), ev(.916*H)      # person
CX, CY, CW_, CH_ = int(.03*W), ev(.042*H), ev(.37*W), ev(.916*H)      # card
RAD = 16*S
PMASK = TMP/"pmask.png"
rrect_mask(PW_, PH_, RAD, PMASK)   # always regen so it matches current geometry

def cap_png_cx(lines, path, cx=0.5):
    FS=74; PADX=52; PADT=20; PADB=30; RAD2=22; GAP=112; LINE=int(FS*1.25); BG=(5,10,40,205)
    fnt=font("Inter-Medium.otf",FS)
    img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    widths=[d.textbbox((0,0),ln,font=fnt)[2] for ln in lines]
    tw=max(widths); th=LINE*len(lines); pw=tw+2*PADX; ph=th+PADT+PADB
    px=int(cx*W-pw/2); py=H-GAP-ph
    d.rounded_rectangle((px,py,px+pw,py+ph),radius=RAD2,fill=BG)
    y=py+PADT
    for ln,w in zip(lines,widths):
        d.text((int(cx*W-w/2),y),ln,font=fnt,fill=(255,255,255,255)); y+=LINE
    img.save(path)

def logo_chip_png(path):
    html=('<!doctype html><meta charset=utf-8><style>*{margin:0}html,body{background:transparent}'
          '.bar{display:inline-block;background:rgba(255,255,255,.96);border-radius:20px;padding:18px 30px 20px;box-shadow:0 8px 28px rgba(2,20,50,.22)}'
          '.bar img{height:77px;display:block}</style><div class=bar><img src="antier-full.svg"></div>')
    chrome_png(html, path, w=1000, h=260)

def overlay_caps_lt(base, b, out):
    """Second pass: caption pills (+ lower third, + logo chip on camera beats) over a base clip."""
    t0,t1=b["t"],b["end"]; dur=t1-t0; cx=0.70 if b["kind"]=="ui" else 0.5
    segs=[c for c in CAPS if c["t1"]>t0 and c["t0"]<t1 and c.get("lines")]
    inputs=["-i",str(base)]; fc=""; prev="0:v"; ii=1
    for k,c in enumerate(segs):
        p=TMP/f"cap_{int(c['t0']*1000)}_{int(cx*100)}.png"
        if not p.exists(): cap_png_cx(c["lines"][:2], p, cx)
        inputs+=["-i",str(p)]
        a=max(0,c["t0"]-t0); bb=min(dur,c["t1"]-t0)
        fc+=(f"[{ii}:v]fade=t=in:st={a:.3f}:d=0.12:alpha=1,fade=t=out:st={max(a,bb-0.18):.3f}:d=0.18:alpha=1[cl{k}];"
             f"[{prev}][cl{k}]overlay=0:0:enable='between(t,{a:.3f},{bb:.3f})'[v{k}];")
        prev=f"v{k}"; ii+=1
    if b.get("lt"):
        lp=TMP/f"lt_{b['name']}.png"
        if not lp.exists(): lt_png(b["lt"][0],b["lt"][1],lp)
        inputs+=["-i",str(lp)]
        fc+=(f"[{ii}:v]fade=t=in:st=0.6:d=0.3:alpha=1,fade=t=out:st={min(dur-0.5,6.0):.3f}:d=0.3:alpha=1[ltl];"
             f"[{prev}][ltl]overlay=0:0:enable='between(t,0.6,{min(dur,7.0):.3f})'[vlt];")
        prev="vlt"; ii+=1
    if b["kind"]=="plain":                     # Antier logo chip top-left (not on 40/60 ui beats)
        lg=TMP/"logo_chip.png"
        if not lg.exists(): logo_chip_png(lg)
        inputs+=["-i",str(lg)]
        fc+=(f"[{ii}:v]fade=t=in:st=0.3:d=0.3:alpha=1[lg];"
             f"[{prev}][lg]overlay={int(.024*W)}:{int(.042*H)}[vlg];")
        prev="vlg"; ii+=1
    if not fc:
        run(["ffmpeg","-y","-i",str(base),"-c","copy",str(out),"-loglevel","error"]); return
    run(["ffmpeg","-y"]+inputs+["-filter_complex",fc[:-1],"-map",f"[{prev}]",
         "-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p",str(out),"-loglevel","error"])

def card_clip(card, dur, out):
    """Animated card entrance (frames) then hold last, scaled to the card panel."""
    frames=RD/"cards"
    n=len(list(frames.glob(f"{card}_*.png")))
    ent=n/FPS
    run(["ffmpeg","-y","-framerate",str(FPS),"-start_number","0","-i",str(frames/f"{card}_%03d.png"),
         "-vf",f"scale={CW_}:{CH_}:flags=lanczos,tpad=stop_mode=clone:stop_duration={max(0,dur-ent):.3f},format=rgba",
         "-frames:v",str(int(dur*FPS)),"-c:v","qtrle",str(out),"-loglevel","error"])

def render_ui(b, out):
    t0,t1=b["t"],b["end"]; dur=t1-t0
    person=TMP/f"person_{b['name']}.mp4"; cam_segment(b["cam"],t0,t1,person)
    card=TMP/f"card_{b['name']}.mov"; card_clip(b["card"],dur,card)
    # bg + rounded person + card overlay
    fc=(f"color=c=0x0b0d11:s={W}x{H}:r={FPS}:d={dur:.3f}[bg];"
        f"[1:v]scale={PW_}:{PH_}:force_original_aspect_ratio=increase,crop={PW_}:{PH_}:(iw-ow)*0.6:(ih-oh)*0.22,setsar=1[pc];"
        f"[pc][2:v]alphamerge[pr];"
        f"[bg][pr]overlay={PX}:{PY}[b1];"
        f"[b1][3:v]overlay={CX}:{CY}:format=auto[vo]")
    run(["ffmpeg","-y","-i",str(person),"-i",str(person),"-loop","1","-i",str(PMASK),"-i",str(card),
         "-filter_complex",fc,"-map","[vo]","-t",f"{dur:.3f}",
         "-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p",str(out),"-loglevel","error"])

def render_qcard(b, out):
    dur=b["end"]-b["t"]; png=TMP/f"q{b['qn']}.png"
    chrome_png(qcard_html(b["qn"],b["q"],b.get("hl","")),png)
    # blue wipe: navy -> card wiperight over 0.4s, then hold
    fc=(f"color=c=0x004a97:s={W}x{H}:r={FPS}:d=0.5[nv];"
        f"[0:v]loop=loop=-1:size=1,fps={FPS},trim=duration={dur:.3f}[cd];"
        f"[nv][cd]xfade=transition=wiperight:duration=0.4:offset=0.1[vo]")
    run(["ffmpeg","-y","-loop","1","-t",f"{dur:.3f}","-i",str(png),"-filter_complex",fc,
         "-map","[vo]","-t",f"{dur:.3f}","-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p",str(out),"-loglevel","error"])

def render_statement(b, out):
    dur=b["end"]-b["t"]; png=TMP/f"st_{b['name']}.png"
    chrome_png(stmt_html(b["eb"],b["l1"],b["l2"]),png)
    run(["ffmpeg","-y","-loop","1","-t",f"{dur:.3f}","-i",str(png),
         "-vf",f"fps={FPS},fade=t=in:d=0.4,format=yuv420p","-c:v","libx264","-preset","medium","-crf","16",str(out),"-loglevel","error"])

def broll_overlay_html(b):
    css=(f":root{{--cy2:#49C4F2}}*{{margin:0;box-sizing:border-box}}html,body{{width:{W}px;height:{H}px;font-family:Inter,sans-serif;overflow:hidden}}"
         f".bar{{position:absolute;left:2.4%;top:4.2%;background:#fff;border-radius:20px;padding:18px 30px 20px;display:flex}}.bar img{{height:77px;display:block}}")
    body='<div class="bar"><img src="antier-full.svg"></div>'
    if b.get("stat"):
        s=b["stat"]
        css+=(f".bs{{position:absolute;left:4.5%;top:15%;max-width:46%}}.bn{{font-size:{70*S}px;font-weight:800;color:#fff;letter-spacing:-.04em;line-height:.95;text-shadow:0 4px 26px rgba(0,0,0,.85)}}"
              f".un{{font-size:{18*S}px;font-weight:700;color:var(--cy2);text-shadow:0 2px 12px rgba(0,0,0,.9)}}.bl{{font-size:{16*S}px;color:#eaf2fb;margin-top:{10*S}px;font-weight:600;max-width:{320*S}px;line-height:1.3;text-shadow:0 2px 14px rgba(0,0,0,.95)}}")
        body+=f'<div class="bs"><div style="display:flex;align-items:baseline;gap:{11*S}px"><span class="bn">{s[0]}</span><span class="un">{s[1]}</span></div><div class="bl">{s[2]}</div></div>'
    if b.get("keyline"):
        kl=b["keyline"]
        css+=(f".kl{{position:absolute;left:5%;bottom:11%;max-width:72%}}.big{{font-size:{60*S}px;font-weight:800;color:#fff;letter-spacing:-.03em;line-height:1.03;text-shadow:0 4px 30px rgba(0,0,0,.82)}}.big .cy{{color:var(--cy2)}}"
              f".sub{{margin-top:{15*S}px;font-size:{21*S}px;font-weight:600;color:#cfe6fa;text-shadow:0 2px 16px rgba(0,0,0,.88)}}")
        body+=f'<div class="kl"><div class="big">{kl[0]}</div><div class="sub">{kl[1]}</div></div>'
    return f'<!doctype html><meta charset=utf-8><style>{css}</style>{body}'

def render_broll(b, out):
    dur=b["end"]-b["t"]; clip=SB/b["clip"]
    ov=TMP/f"brov_{b['name']}.png"; chrome_png(broll_overlay_html(b),ov)
    base=TMP/f"brbase_{b['name']}.mp4"
    run(["ffmpeg","-y","-stream_loop","-1","-i",str(clip),"-t",f"{dur:.3f}",
         "-vf",f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1",
         "-an","-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p",str(base),"-loglevel","error"])
    # overlay graphics (fade in) then captions
    tmp2=TMP/f"brov2_{b['name']}.mp4"
    run(["ffmpeg","-y","-i",str(base),"-loop","1","-t",f"{dur:.3f}","-i",str(ov),"-filter_complex",
         f"[1:v]fade=t=in:st=0.2:d=0.5:alpha=1[o];[0:v][o]overlay=0:0[vo]","-map","[vo]",
         "-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p",str(tmp2),"-loglevel","error"])
    if b.get("cap"): overlay_caps_lt(tmp2,b,out)
    else: run(["ffmpeg","-y","-i",str(tmp2),"-c","copy",str(out),"-loglevel","error"])

def render_mp4clip(src, dur, out):
    run(["ffmpeg","-y","-stream_loop","-1","-i",str(src),"-t",f"{dur:.3f}",
         "-vf",f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1",
         "-an","-c:v","libx264","-preset","medium","-crf","16","-pix_fmt","yuv420p",str(out),"-loglevel","error"])

def render_beat(i, b):
    out=BEATS_DIR/f"{i:02d}_{b['name']}.mp4"
    if out.exists(): print("skip",out.name); return out
    k=b["kind"]
    if k=="sting": render_mp4clip(SB/"antier-intro-2.4s.mp4",2.4,out)
    elif k=="endcard": render_mp4clip(SB/"endcard-animated.mp4",b.get("dur",6.0),out)
    elif k=="qcard": render_qcard(b,out)
    elif k=="statement": render_statement(b,out)
    elif k=="broll": render_broll(b,out)
    elif k=="ui":
        base=TMP/f"uibase_{b['name']}.mp4"; render_ui(b,base); overlay_caps_lt(base,b,out)
    else:  # plain camera
        base=TMP/f"camb_{b['name']}.mp4"; cam_segment(b["cam"],b["t"],b["end"],base); overlay_caps_lt(base,b,out)
    print("done",out.name); return out

def assemble():
    # video concat: sting + body beats + endcard (in B order)
    lst=TMP/"concat.txt"
    with open(lst,"w") as f:
        for i,b in enumerate(B):
            f.write(f"file '{(BEATS_DIR/f'{i:02d}_{b['name']}.mp4').as_posix()}'\n")
    vid=RD/"_video.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(lst),"-c","copy",str(vid),"-loglevel","error"])
    # audio: music bed for full length + voice delayed by sting; duck music under voice
    total=2.4+BODY_END+B[-1].get("dur",6.0)
    bed=RD/"antier_bed_full.wav"
    if not bed.exists():
        subprocess.run([sys.executable,"-I","-X","utf8",str(HERE.parents[1]/"music"/"antier_bed.py"),f"{total:.2f}"],check=True)
        os.replace(HERE.parents[1]/"music"/"antier_bed.wav", bed)
    af=(f"[1:a]adelay=2400|2400[v];"                       # voice after the sting
        f"[0:a]volume=0.5[m0];"                             # bed base -12 dB-ish
        f"[m0][v]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md];"
        f"[md][v]amix=inputs=2:normalize=0[a]")
    out=RD/"leeza-shubham-v1-4k.mp4"
    run(["ffmpeg","-y","-i",str(bed),"-i",str(WORK/"clean_full.wav"),"-i",str(vid),
         "-filter_complex",af,"-map","2:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","256k",
         "-shortest",str(out),"-loglevel","error"])
    print("ASSEMBLED ->",out)

if __name__=="__main__":
    args=sys.argv[1:]
    try:
        if args and args[0]=="assemble": assemble()
        else:
            lo=int(args[0]) if len(args)>=1 else 1
            hi=int(args[1]) if len(args)>=2 else len(B)
            for i,b in enumerate(B):
                if lo<=i+1<=hi: render_beat(i,b)
            print(f"rendered beats {lo}..{hi}")
    finally:
        chrome_cleanup()   # wipe Chrome's scratch so it never refills the drive
