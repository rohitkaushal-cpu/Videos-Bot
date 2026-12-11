# -*- coding: utf-8 -*-
"""FULL ~15-min film (1080p) — same approved treatment as the 1-min opening.

Structure:
  PART A  the APPROVED 1-min opening, beat-for-beat (sting -> Leeza hook -> Leeza reveal
          -> welcome -> Shubham reveal -> greeting -> Q1 -> first reaction).  0 -> 65.8s
  PART B  the body: Q2..Q11 question cards (same Shivam wipe + approved card style), 8 data
          stat cards (person + 40/60 card), 2 b-roll inserts, two-shot breathers, close, endcard.

Treatment ported from the approved render_1min.py:
  - slate "three two one go" cut (voice + video start at her real first line 5.3s)
  - libplacebo bt.2446a grade on the HLG cams, scale-only on Shubham's bt709 cam
  - Shivam two-layer wipe for every reveal and question card
  - verbatim caption pills, Antier logo chip on camera beats
  - voice denoise (highpass + afftdn x2), music bed ducked to 0.42 under the voice

Per-beat, resumable: beats1080/<nn>_<name>.mp4 (skipped if present). Then concat + audio mux.
    python -I -X utf8 render_full_v2.py            # all beats, then assemble
    python -I -X utf8 render_full_v2.py assemble    # concat existing beats + mux audio
"""
import os, sys, json, subprocess, shutil as _shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
STING_DUR = 2.4
ENDCARD_DUR = 6.0
BODY_END = 890.62

REVEAL2 = Path(r"C:\Users\Rohit-ATR456\AppData\Local\Temp\claude\a361d6b5e9404c4f\78d2b4b8-bd94-4bef-a646-52231aa5b58e\scratchpad\reveal2")
SB = Path(r"C:\Users\Rohit-ATR456\AppData\Local\Temp\claude\a361d6b5e9404c4f\78d2b4b8-bd94-4bef-a646-52231aa5b58e\scratchpad\sb_img")
SRCDIR = Path(r"E:\Videos\Leeza and Shubham")
WORK = Path(r"E:\Antier-Video\leeza-shubham\work")
FONTS = WORK / "fonts"
RD = Path(r"E:\Antier-Video\leeza-shubham\render")      # has cards/ (pre-rendered stat cards)
CARDS = RD / "cards"
BEATS = RD / "beats1080"; BEATS.mkdir(parents=True, exist_ok=True)
TMP = RD / "tmp1080"; TMP.mkdir(parents=True, exist_ok=True)
FR = RD / "frames1080"; FR.mkdir(parents=True, exist_ok=True)

CHROME = next((c for c in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"] if os.path.exists(c)), None)
CHROME_TMP = TMP / "_chrometemp"; _shutil.rmtree(CHROME_TMP, ignore_errors=True); CHROME_TMP.mkdir(parents=True, exist_ok=True)
CHROME_ENV = {**os.environ, "TEMP": str(CHROME_TMP), "TMP": str(CHROME_TMP)}
CHROME_QUIET = ["--no-first-run","--disable-breakpad","--disable-crash-reporter","--disable-features=Crashpad"]
def chrome_cleanup(): _shutil.rmtree(CHROME_TMP, ignore_errors=True)

PL = "libplacebo=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv:tonemapping=bt.2446a"
CAM = {"front": SRCDIR/"Front"/"IMG_1094.MOV", "shub": SRCDIR/"Side"/"IMG_0149.MOV", "leeza": SRCDIR/"Side"/"IMG_0238.MOV"}
OFF = {"front": 0.0, "shub": -0.398, "leeza": 1.479}
HLG = {"front", "leeza"}
CAPS = json.load(open(WORK/"edit_plan.json", encoding="utf-8"))["caps"]
def font(n, s): return ImageFont.truetype(str(FONTS/n), s)

def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(" ".join(str(c) for c in cmd[:6]) + " ...\n" + r.stderr[-1500:] + "\n")
        raise SystemExit("cmd failed")

# ======================= BEATS =======================
# PART A — approved 1-min opening, verbatim from render_1min.py
OPENING = [
 dict(name="sting",  kind="sting", dur=2.4),
 dict(name="leezaA",  kind="cam", cam="leeza", t=5.3, end=7.6),
 dict(name="leezaA2", kind="cam", cam="leeza", t=7.6, end=9.9, zoom=1.16),
 dict(name="rLeeza",  kind="wipecard", card="card_nlee.png",  revcam="leeza", wipeout=True, t=9.9, end=11.9),
 dict(name="leezaB",  kind="cam", cam="leeza", t=11.9, end=18.0),
 dict(name="leezaB2", kind="cam", cam="leeza", t=18.0, end=24.0, zoom=1.14),
 dict(name="leezaB3", kind="cam", cam="leeza", t=24.0, end=31.36),
 dict(name="welcomeL", kind="cam", cam="leeza", t=31.36, end=35.02),
 dict(name="introF",   kind="cam", cam="front", t=35.02, end=38.0),
 dict(name="rShub",    kind="wipecard", card="card_nshub.png", revcam="front", wipeout=True, t=38.0, end=40.0),
 dict(name="introF2",  kind="cam", cam="front", t=40.0, end=44.92),
 dict(name="shubHi",    kind="cam", cam="shub",  t=44.92, end=46.92),
 dict(name="leezaResp", kind="cam", cam="leeza", t=46.92, end=49.4),
 dict(name="leezaAsk",  kind="cam", cam="leeza", t=49.4,  end=52.16),
 dict(name="centerAsk", kind="cam", cam="front", t=52.16, end=56.0),
 dict(name="Q1",        kind="wipecard", card="card_q1.png", revcam="front", wipeout=False, t=56.0, end=59.0),
 dict(name="shubListen",kind="cam", cam="shub",  t=59.0,  end=62.38),
 dict(name="shubAns",   kind="cam", cam="shub",  t=62.38, end=64.0),
 dict(name="leezaListen",kind="cam",cam="leeza", t=64.0,  end=65.8),
]

# Question-card headlines (approved card style: Anton headline, "Question NN", one word highlighted)
QDEFS = {
 2:("Question 02", 'Is it <span class="hl">real</span>,<br>or just a word out there?'),
 3:("Question 03", 'Is it <span class="hl">only Bitcoin</span><br>that is exposed?'),
 4:("Question 04", 'Is the industry<br><span class="hl">doing anything</span> about it?'),
 5:("Question 05", 'How <span class="hl">prepared</span> are you<br>for the shift?'),
 6:("Question 06", 'What does <span class="hl">building</span> for the<br>quantum world involve?'),
 7:("Question 07", 'Why <span class="hl">hybrid</span>, not just<br>switch the algorithm?'),
 8:("Question 08", 'Can other projects<br><span class="hl">learn</span> from this?'),
 9:("Question 09", 'Is there a roadmap or<br><span class="hl">mantra</span> to follow?'),
 10:("Question 10", 'If Q-day is years away,<br>why <span class="hl">act today?</span>'),
 11:("Question 11", 'What should founders<br>do <span class="hl">this week?</span>'),
}

# PART B — body, built contiguously from a running cursor (clean_full clock).
# Each tuple: (name, kind, arg, end)  arg = cam | card-topic | qn | broll-clip
_BODY = [
 ("a1",      "cam",  "shub",            80.0),
 ("crypto",  "ui",   "crypto",          130.0),
 ("front1",  "cam",  "front",           148.3),
 ("Q2",      "q",    2,                 158.2),
 ("a2",      "cam",  "shub",            190.0),
 ("quantum", "broll","broll_quantum.mp4",225.0),
 ("a2b",     "cam",  "shub",            243.2),
 ("Q3",      "q",    3,                 255.1),
 ("wallet",  "ui",   "wallet",          300.0),
 ("a3b",     "cam",  "shub",            324.0),
 ("stmt1",   "cam",  "front",           340.4),
 ("Q4",      "q",    4,                 348.2),
 ("nist",    "ui",   "nist",            390.0),
 ("eth",     "ui",   "eth",             421.6),
 ("Q5",      "q",    5,                 430.9),
 ("a5",      "cam",  "shub",            452.0),
 ("front3",  "cam",  "front",           459.0),
 ("a5b",     "cam",  "shub",            480.0),
 ("erc",     "ui",   "erc",             506.0),
 ("Q6",      "q",    6,                 512.2),
 ("a6",      "cam",  "shub",            540.0),
 ("front4",  "cam",  "front",           547.0),
 ("a6b",     "cam",  "shub",            580.0),
 ("qday",    "ui",   "qday",            597.1),
 ("Q7",      "q",    7,                 604.1),
 ("a7",      "cam",  "shub",            622.0),
 ("hybrid",  "ui",   "hybrid",          662.8),
 ("Q8",      "q",    8,                 672.2),
 ("nodes",   "broll","broll_nodes.mp4", 704.1),
 ("Q9",      "q",    9,                 712.6),
 ("a9",      "cam",  "shub",            735.0),
 ("front5",  "cam",  "front",           742.0),
 ("a9b",     "cam",  "shub",            764.6),
 ("Q10",     "q",    10,                773.7),
 ("a10",     "cam",  "shub",            810.0),
 ("stmt2",   "cam",  "front",           828.5),
 ("Q11",     "q",    11,                835.5),
 ("founders","ui",   "founders",        875.0),
 ("close",   "cam",  "front",           890.62),
]

def build_B():
    B = list(OPENING)
    cur = 65.8
    for name, kind, arg, end in _BODY:
        d = dict(name=name, kind=kind, t=cur, end=end)
        if kind == "cam":    d["cam"] = arg
        elif kind == "ui":   d["card"] = arg
        elif kind == "q":    d["qn"] = arg; d["revcam"] = "front"; d["wipeout"] = False
        elif kind == "broll":d["clip"] = arg
        B.append(d); cur = end
    B.append(dict(name="endcard", kind="endcard", t=cur, end=cur, dur=ENDCARD_DUR))
    return B
B = build_B()

# ======================= captions / logo =======================
def cap_png_cx(lines, path, cx=0.5):
    FS=37; PADX=26; PADT=10; PADB=15; RAD=12; GAP=58; LINE=int(FS*1.26); BG=(5,10,40,205)
    fnt=font("Inter-Medium.otf",FS)
    img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    widths=[d.textbbox((0,0),ln,font=fnt)[2] for ln in lines]
    tw=max(widths); th=LINE*len(lines); pw=tw+2*PADX; ph=th+PADT+PADB
    px=int(cx*W-pw/2); py=H-GAP-ph
    d.rounded_rectangle((px,py,px+pw,py+ph),radius=RAD,fill=BG)
    y=py+PADT
    for ln,w in zip(lines,widths):
        d.text((int(cx*W-w/2),y),ln,font=fnt,fill=(255,255,255,255)); y+=LINE
    img.save(path)

def logo_chip_png(path):
    html=('<!doctype html><meta charset=utf-8><style>*{margin:0}html,body{background:transparent}'
          '.bar{display:inline-block;background:rgba(255,255,255,.96);border-radius:12px;padding:9px 16px 10px;box-shadow:0 5px 16px rgba(2,20,50,.22)}'
          '.bar img{height:40px;display:block}</style><div class=bar><img src="antier-full.svg"></div>')
    (TMP/"antier-full.svg").write_bytes((SB/"antier-full.svg").read_bytes())
    _chrome_shot(html, path, 520, 150, vtb=3000)

def _chrome_shot(html, out, w, h, vtb=2500, params="", bg="00000000"):
    uid = Path(out).stem
    hf = TMP/f"_pg_{uid}.html"; hf.write_text(html, encoding="utf-8")
    ud = TMP/f"_ud_{uid}"
    cmd = [CHROME,"--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars",
           "--force-device-scale-factor=1",f"--window-size={w},{h}",f"--virtual-time-budget={vtb}",
           f"--user-data-dir={ud}",f"--default-background-color={bg}",*CHROME_QUIET,
           f"--screenshot={out}", f"file:///{hf.as_posix()}{params}"]
    subprocess.run([str(c) for c in cmd], capture_output=True, env=CHROME_ENV)
    _shutil.rmtree(ud, ignore_errors=True)

def overlay_caps(base, t0, t1, out, logo=True, cx=0.5):
    dur=t1-t0
    segs=[c for c in CAPS if c["t1"]>t0 and c["t0"]<t1 and c.get("lines")]
    inputs=["-i",str(base)]; fc=""; prev="0:v"; ii=1
    for k,c in enumerate(segs):
        p=TMP/f"cap_{int(c['t0']*1000)}_{int(cx*100)}.png"
        if not p.exists(): cap_png_cx(c["lines"][:2], p, cx)
        inputs+=["-loop","1","-framerate",str(FPS),"-t",f"{dur:.3f}","-i",str(p)]
        a=max(0,c["t0"]-t0); bb=min(dur,c["t1"]-t0)
        fc+=(f"[{ii}:v]format=rgba,fade=t=in:st={a:.3f}:d=0.12:alpha=1,fade=t=out:st={max(a,bb-0.18):.3f}:d=0.18:alpha=1[cl{k}];"
             f"[{prev}][cl{k}]overlay=0:0:enable='between(t,{a:.3f},{bb:.3f})'[v{k}];")
        prev=f"v{k}"; ii+=1
    if logo:
        lg=TMP/"logo_chip.png"
        if not lg.exists(): logo_chip_png(lg)
        inputs+=["-loop","1","-framerate",str(FPS),"-t",f"{dur:.3f}","-i",str(lg)]
        fc+=(f"[{ii}:v]format=rgba,fade=t=in:st=0.3:d=0.3:alpha=1[lg];[{prev}][lg]overlay={int(.024*W)}:{int(.042*H)}[vlg];")
        prev="vlg"; ii+=1
    if not fc:
        run(["ffmpeg","-y","-i",base,"-c","copy",out,"-loglevel","error"]); return
    run(["ffmpeg","-y"]+inputs+["-filter_complex",fc[:-1],"-map",f"[{prev}]",
        "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",str(out),"-loglevel","error"])

# ======================= camera =======================
def cam_segment(cam, t0, t1, out, zoom=1.0):
    src=CAM[cam]; off=OFF[cam]; dur=t1-t0; ss=t0+off
    vf=(f"{PL},format=yuv420p," if cam in HLG else "")+f"scale={W}:{H}:flags=lanczos"
    if zoom and zoom>1.001:
        vf+=f",scale={int(W*zoom)}:{int(H*zoom)}:flags=lanczos,crop={W}:{H}:(iw-{W})/2:(ih-{H})/2"
    vf+=f",fps={FPS},setsar=1"
    run(["ffmpeg","-y","-ss",f"{ss:.3f}","-t",f"{dur:.3f}","-i",src,"-vf",vf,"-an",
         "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",out,"-loglevel","error"])

# ======================= Shivam two-layer wipe (reveals + question cards) =======================
def nframes_of(path):
    r=subprocess.run(["ffprobe","-v","error","-count_frames","-select_streams","v:0",
        "-show_entries","stream=nb_read_frames","-of","default=nk=1:nw=1",str(path)],capture_output=True,text=True)
    try: return int(r.stdout.strip())
    except: return 0

ACCENT="#0C9EDA"
def wipe_html(card_url, dur, wipeout):
    WIPE=0.49; LAG=0.14; OUT=(dur-WIPE) if wipeout else 9999
    return f'''<!doctype html><html><head><meta charset=utf-8><style>
*{{margin:0}}html,body{{width:{W}px;height:{H}px;overflow:hidden;background:transparent}}
.l{{position:absolute;inset:0;background-size:cover;background-position:center;will-change:transform}}
#wp{{background:{ACCENT}}}
</style></head><body>
<div class="l" id=wp></div>
<div class="l" id=card style="background-image:url('{card_url}')"></div>
<script>
const clamp=x=>x<0?0:x>1?1:x, eo=x=>{{x=clamp(x);return 1-Math.pow(1-x,4);}};
const T=parseFloat(new URLSearchParams(location.search).get('t')||'0')/1000;
const W={WIPE}, LAG={LAG}, OUT={OUT};
const i1=eo(T/W), i2=eo((T-LAG)/W);
const o1=eo((T-OUT)/W), o2=eo((T-(OUT+LAG))/W);
document.getElementById('wp').style.transform=`translateX(${{-100+100*i1+100*o1}}%)`;
document.getElementById('card').style.transform=`translateX(${{-100+100*i2+100*o2}}%)`;
</script></body></html>'''

def render_wipecard(b, out):
    dur=b["end"]-b["t"]; revcam=b["revcam"]; wipeout=b.get("wipeout",True)
    nfull=int(round(dur*FPS))
    cambase=TMP/f"wcam_{b['name']}.mp4"; cam_segment(revcam, b["t"], b["end"], cambase)
    # resolve card art -> copy into TMP so the html url is local
    cardpath = b.get("cardpath") or (REVEAL2/b["card"])
    local = TMP/f"card_{b['name']}.png"; local.write_bytes(Path(cardpath).read_bytes())
    pg=TMP/f"_wipe_{b['name']}.html"; pg.write_text(wipe_html(local.name,dur,wipeout),encoding="utf-8")
    fd=FR/b["name"]; fd.mkdir(parents=True,exist_ok=True)
    ent = nfull if wipeout else min(nfull, int(round(0.95*FPS))+1)
    def one(j):
        png=fd/f"f{j:03d}.png"; ms=int(j/FPS*1000)
        for attempt in range(3):
            ud=TMP/f"_udw_{b['name']}_{j}_{attempt}"
            cmd=[CHROME,"--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars","--force-device-scale-factor=1",
                 f"--window-size={W},{H}","--virtual-time-budget=1800",f"--user-data-dir={ud}",
                 "--default-background-color=00000000",*CHROME_QUIET,
                 f"--screenshot={png}", f"file:///{pg.as_posix()}?t={ms}"]
            subprocess.run([str(c) for c in cmd],capture_output=True, env=CHROME_ENV)
            _shutil.rmtree(ud,ignore_errors=True)
            if png.exists() and png.stat().st_size>1000: return
    with ThreadPoolExecutor(max_workers=10) as ex: list(ex.map(one,range(ent)))
    good=None
    for j in range(ent):
        p=fd/f"f{j:03d}.png"
        if p.exists() and p.stat().st_size>1000: good=p
        elif good is not None: _shutil.copy(good, p)
    if ent<nfull:
        last=fd/f"f{ent-1:03d}.png"
        for j in range(ent,nfull): _shutil.copy(last, fd/f"f{j:03d}.png")
    def composite():
        run(["ffmpeg","-y","-i",str(cambase),"-framerate",str(FPS),"-start_number","0","-i",str(fd/"f%03d.png"),
             "-filter_complex",f"[0:v]fps={FPS}[bg];[1:v]fps={FPS}[ov];[bg][ov]overlay=0:0:shortest=1,format=yuv420p[v]",
             "-map","[v]","-r",str(FPS),"-frames:v",str(nfull),
             "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",str(out),"-loglevel","error"])
    for _ in range(3):
        composite()
        if nframes_of(out) >= nfull: break

# ======================= question card PNG (approved static style) =======================
def qcard_png(qn, path):
    eyebrow, headline = QDEFS[qn]
    html=f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@600;700;800&display=swap" rel="stylesheet">
<style>*{{margin:0;box-sizing:border-box}}html,body{{width:1920px;height:1080px;overflow:hidden}}
.stage{{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:Inter,sans-serif;
  background:radial-gradient(120% 120% at 88% 10%, rgba(11,134,246,.95), rgba(11,134,246,0) 55%),
    radial-gradient(130% 120% at 6% 96%, rgba(1,24,80,1), rgba(1,24,80,0) 60%),
    linear-gradient(120deg,#01205f 0%, #063da7 45%, #0a56d6 100%);}}
.wrap{{position:absolute;left:150px;top:0;height:1080px;width:1360px;display:flex;flex-direction:column;justify-content:center}}
.eyebrow{{display:flex;align-items:center;gap:22px;margin-bottom:30px}}
.eyebrow b{{font-family:Inter;font-weight:800;font-size:26px;letter-spacing:7px;color:#cfe4ff;text-transform:uppercase}}
.q{{font-family:Anton,sans-serif;font-weight:400;font-size:104px;line-height:1.08;color:#fff;letter-spacing:.5px;max-width:1360px;text-shadow:0 6px 30px rgba(0,20,60,.35)}}
.q .hl{{color:#8fd0ff}}
</style></head><body><div class="stage"><div class="wrap">
<div class="eyebrow"><b>{eyebrow}</b></div><div class="q">{headline}</div>
</div></div></body></html>'''
    _chrome_shot(html, path, W, H, vtb=3500, bg="ffffffff")

# ======================= UI 40/60 card (person panel + stat card) =======================
def ev(x): return int(x)//2*2
PX, PY, PW_, PH_ = int(.43*W), ev(.042*H), ev(.54*W), ev(.916*H)
CX, CY, CW_, CH_ = int(.03*W), ev(.042*H), ev(.37*W), ev(.916*H)
RAD = 16
PMASK = TMP/"pmask.png"
def rrect_mask(w,h,r,path):
    m=Image.new("L",(w,h),0); d=ImageDraw.Draw(m); d.rounded_rectangle((0,0,w-1,h-1),radius=r,fill=255); m.save(path)
rrect_mask(PW_, PH_, RAD, PMASK)

def card_clip(card, dur, out):
    n=len(list(CARDS.glob(f"{card}_*.png")))
    if n==0: raise SystemExit(f"no card frames for {card}")
    ent=n/FPS
    run(["ffmpeg","-y","-framerate",str(FPS),"-start_number","0","-i",str(CARDS/f"{card}_%03d.png"),
         "-vf",f"scale={CW_}:{CH_}:flags=lanczos,tpad=stop_mode=clone:stop_duration={max(0,dur-ent):.3f},format=rgba",
         "-frames:v",str(int(dur*FPS)),"-c:v","qtrle",str(out),"-loglevel","error"])

def render_ui(b, out):
    t0,t1=b["t"],b["end"]; dur=t1-t0
    person=TMP/f"person_{b['name']}.mp4"; cam_segment("shub",t0,t1,person)
    card=TMP/f"card_{b['name']}.mov"; card_clip(b["card"],dur,card)
    fc=(f"color=c=0x0b0d11:s={W}x{H}:r={FPS}:d={dur:.3f}[bg];"
        f"[1:v]scale={PW_}:{PH_}:force_original_aspect_ratio=increase,crop={PW_}:{PH_}:(iw-ow)*0.6:(ih-oh)*0.22,setsar=1[pc];"
        f"[pc][2:v]alphamerge[pr];"
        f"[bg][pr]overlay={PX}:{PY}[b1];"
        f"[b1][3:v]overlay={CX}:{CY}:format=auto[vo]")
    base=TMP/f"uibase_{b['name']}.mp4"
    run(["ffmpeg","-y","-i",str(person),"-i",str(person),"-loop","1","-i",str(PMASK),"-i",str(card),
         "-filter_complex",fc,"-map","[vo]","-t",f"{dur:.3f}",
         "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",str(base),"-loglevel","error"])
    overlay_caps(base,t0,t1,out,logo=False,cx=0.72)   # captions under the person (right), not over the card

# ======================= b-roll =======================
def broll_overlay_html():
    css=(f"*{{margin:0;box-sizing:border-box}}html,body{{width:{W}px;height:{H}px;font-family:Inter,sans-serif;overflow:hidden}}"
         f".bar{{position:absolute;left:2.4%;top:4.2%;background:#fff;border-radius:12px;padding:9px 16px 10px;display:flex}}.bar img{{height:40px;display:block}}")
    (TMP/"antier-full.svg").write_bytes((SB/"antier-full.svg").read_bytes())
    return f'<!doctype html><meta charset=utf-8><style>{css}</style><div class="bar"><img src="antier-full.svg"></div>'

def render_broll(b, out):
    t0,t1=b["t"],b["end"]; dur=t1-t0; clip=SB/b["clip"]
    ov=TMP/f"brov_{b['name']}.png"; _chrome_shot(broll_overlay_html(),ov,W,H,vtb=2500)
    base=TMP/f"brbase_{b['name']}.mp4"
    run(["ffmpeg","-y","-stream_loop","-1","-i",str(clip),"-t",f"{dur:.3f}",
         "-vf",f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,eq=brightness=-0.04",
         "-an","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",str(base),"-loglevel","error"])
    tmp2=TMP/f"brov2_{b['name']}.mp4"
    run(["ffmpeg","-y","-i",str(base),"-loop","1","-t",f"{dur:.3f}","-i",str(ov),"-filter_complex",
         f"[1:v]fade=t=in:st=0.2:d=0.5:alpha=1[o];[0:v][o]overlay=0:0[vo]","-map","[vo]",
         "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",str(tmp2),"-loglevel","error"])
    overlay_caps(tmp2,t0,t1,out,logo=False,cx=0.5)

# ======================= beat dispatch =======================
def render_beat(i, b):
    out=BEATS/f"{i:02d}_{b['name']}.mp4"
    if out.exists(): print("skip",out.name); return out
    k=b["kind"]
    if k=="sting":
        run(["ffmpeg","-y","-stream_loop","-1","-i",SB/"antier-intro-2.4s.mp4","-t",f"{b['dur']:.3f}",
             "-vf",f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1","-an",
             "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",out,"-loglevel","error"])
    elif k=="endcard":
        run(["ffmpeg","-y","-stream_loop","-1","-i",SB/"endcard-animated.mp4","-t",f"{b.get('dur',ENDCARD_DUR):.3f}",
             "-vf",f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1","-an",
             "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",out,"-loglevel","error"])
    elif k=="cam":
        base=TMP/f"cam_{b['name']}.mp4"; cam_segment(b["cam"],b["t"],b["end"],base,zoom=b.get("zoom",1.0))
        overlay_caps(base,b["t"],b["end"],out,logo=True,cx=0.5)
    elif k=="wipecard":
        render_wipecard(b, out)
    elif k=="q":
        png=TMP/f"q{b['qn']}.png"
        if not png.exists(): qcard_png(b["qn"], png)
        b2=dict(b); b2["cardpath"]=str(png); render_wipecard(b2, out)
    elif k=="ui":
        render_ui(b, out)
    elif k=="broll":
        render_broll(b, out)
    print("done",out.name); return out

# ======================= assemble =======================
def assemble():
    lst=TMP/"concat.txt"
    with open(lst,"w") as f:
        for i,b in enumerate(B):
            bp=(BEATS/f"{i:02d}_{b['name']}.mp4").as_posix()
            f.write(f"file '{bp}'\n")
    vid=RD/"_video_full.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",lst,"-c","copy",vid,"-loglevel","error"])
    body_i=next(i for i,b in enumerate(B) if b["kind"]!="sting")
    LEAD=B[body_i]["t"]                 # her first real word (slate "3 2 1 go" trimmed)
    pre=sum(b.get("dur",0) for b in B[:body_i] if b["kind"]=="sting")   # sting precedes the voice
    total=pre+(BODY_END-LEAD)+ENDCARD_DUR
    voice_total=pre+(BODY_END-LEAD)     # voice ends where body ends (endcard is music-only)
    dly=int(round(pre*1000))
    sting=SB/"antier-intro-2.4s.mp4"
    bed=RD/"bed_full.wav"
    if not bed.exists():
        MUSIC=Path(r"C:\Users\Rohit-ATR456\Abstraxn-YouTube\videos\leeza-shubham-postquantum\music\antier_bed.py")
        subprocess.run([sys.executable,"-I","-X","utf8",str(MUSIC),f"{total:.2f}"],check=True)
        _shutil.move(str(MUSIC.parent/"antier_bed.wav"), str(bed))
    out=RD/"leeza-shubham-full-1080.mp4"
    af=(f"[3:a]atrim=0:2.4,asetpts=N/SR/TB,volume=1.1[st];"
        f"[1:a]atrim=start={LEAD:.3f}:end={BODY_END:.3f},asetpts=N/SR/TB,highpass=f=85,afftdn=nr=12:nf=-25,afftdn=nr=10:nf=-28,adelay={dly}|{dly},volume=1.08,asplit=2[v1][v2];"
        f"[0:a]atrim=0:{total:.3f},volume=0.42[m0];"
        f"[m0][v2]sidechaincompress=threshold=0.09:ratio=3.5:attack=25:release=350[md];"
        f"[md][v1][st]amix=inputs=3:normalize=0:dropout_transition=0[a]")
    run(["ffmpeg","-y","-i",bed,"-i",WORK/"clean_full.wav","-i",vid,"-i",sting,
         "-filter_complex",af,"-map","2:v","-map","[a]","-t",f"{total:.3f}",
         "-c:v","copy","-c:a","aac","-b:a","256k",out,"-loglevel","error"])
    print("ASSEMBLED ->",out, "total", round(total,2),"s")

if __name__=="__main__":
    try:
        if sys.argv[1:] and sys.argv[1]=="assemble": assemble()
        elif sys.argv[1:] and sys.argv[1]=="plan":
            for i,b in enumerate(B):
                print(f"{i:02d} {b.get('t',0.0):7.2f}->{b.get('end',0.0):7.2f} {b['kind']:9} {b['name']}")
            print("beats",len(B))
        else:
            lo=int(sys.argv[1]) if len(sys.argv)>1 else 0
            hi=int(sys.argv[2]) if len(sys.argv)>2 else len(B)-1
            for i,b in enumerate(B):
                if lo<=i<=hi: render_beat(i,b)
            if lo==0 and hi>=len(B)-1: assemble()
    finally:
        chrome_cleanup()
