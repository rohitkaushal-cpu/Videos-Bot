# -*- coding: utf-8 -*-
"""1-minute final-treatment cut (1080p) of the opening — for Rohit to check everything.

Follows the APPROVED storyboard opening exactly, with the FINAL animated pieces wired in:
  sting -> Leeza side (hook) -> Leeza reveal (animated 2s takeover) -> Leeza continues
  -> front two-shot (she introduces Shubham) -> Shubham reveal (animated 2s) -> front
  -> Q1 award-winning question-card transition (diagonal wipe + line-by-line mask reveal).

Real graded multicam (libplacebo on HLG cams), verbatim caption pills, continuous voice + music bed.
1080p for a fast check; 4K on approval.

    python -I -X utf8 render_1min.py            # render all beats, then assemble
    python -I -X utf8 render_1min.py assemble    # concat existing beats + mux audio
"""
import os, sys, json, subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
REVEAL2 = Path(r"C:\Users\Rohit-ATR456\AppData\Local\Temp\claude\a361d6b5e9404c4f\78d2b4b8-bd94-4bef-a646-52231aa5b58e\scratchpad\reveal2")
SB = Path(r"C:\Users\Rohit-ATR456\AppData\Local\Temp\claude\a361d6b5e9404c4f\78d2b4b8-bd94-4bef-a646-52231aa5b58e\scratchpad\sb_img")
SRCDIR = Path(r"E:\Videos\Leeza and Shubham")
WORK = Path(r"E:\Antier-Video\leeza-shubham\work")
FONTS = WORK / "fonts"
RD = Path(r"E:\Antier-Video\leeza-shubham\render1min")
BEATS = RD / "beats"; BEATS.mkdir(parents=True, exist_ok=True)
TMP = RD / "tmp"; TMP.mkdir(exist_ok=True)
FR = RD / "frames"; FR.mkdir(exist_ok=True)
CHROME = next((c for c in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"] if os.path.exists(c)), None)
# Keep Chrome's auto-created scratch (scoped_dir*) off C: — redirect its TEMP to a folder on this drive (RD lives on E:).
import shutil as _shutil
CHROME_TMP = TMP / "_chrometemp"; _shutil.rmtree(CHROME_TMP, ignore_errors=True); CHROME_TMP.mkdir(parents=True, exist_ok=True)
CHROME_ENV = {**os.environ, "TEMP": str(CHROME_TMP), "TMP": str(CHROME_TMP)}
CHROME_QUIET = ["--no-first-run","--disable-breakpad","--disable-crash-reporter","--disable-features=Crashpad"]
def chrome_cleanup():
    _shutil.rmtree(CHROME_TMP, ignore_errors=True)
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

# ---------- beats (body/front clock; reveals are 2s takeovers that replace camera, same timeline) ----------
B = [
 dict(name="sting",  kind="sting", dur=2.4),
 # Title now rides ON the live hook: her voice starts the instant the sting ends and plays UNDER the title,
 # which wipes on over her, holds, then wipes off to reveal her (no silent gap / "3-2-1" wait).
 dict(name="title",  kind="wipecard", card="card_title.png", revcam="leeza", wipeout=True, t=1.45, end=4.05),
 # --- Leeza cold-open hook continues once the title clears. Punch-in at 5.3 breaks the static hold. ---
 dict(name="leezaA",  kind="cam", cam="leeza", t=4.05, end=5.3),
 dict(name="leezaA2", kind="cam", cam="leeza", t=5.3,  end=8.0, zoom=1.16),   # punch-in cut (angle change, not a frozen hold)
 dict(name="rLeeza",  kind="wipecard", card="card_nlee.png",  revcam="leeza", wipeout=True, t=8.0, end=10.0),
 # --- Leeza monologue continues, with an internal punch-in for pace ---
 dict(name="leezaB",  kind="cam", cam="leeza", t=10.0, end=18.0),
 dict(name="leezaB2", kind="cam", cam="leeza", t=18.0, end=24.0, zoom=1.14),
 dict(name="leezaB3", kind="cam", cam="leeza", t=24.0, end=31.36),
 # --- she welcomes + introduces Shubham -> two-shot shows both (Shubham listening) ---
 dict(name="welcomeL", kind="cam", cam="leeza", t=31.36, end=35.02),
 dict(name="introF",   kind="cam", cam="front", t=35.02, end=38.0),
 dict(name="rShub",    kind="wipecard", card="card_nshub.png", revcam="front", wipeout=True, t=38.0, end=40.0),
 dict(name="introF2",  kind="cam", cam="front", t=40.0, end=44.92),
 # --- greeting back-and-forth: switch angle to whoever is speaking (listening angles) ---
 # after 44s: side angles for both, switch to whoever speaks, rotate every ~5-6s with the centre two-shot for variety
 dict(name="shubHi",    kind="cam", cam="shub",  t=44.92, end=46.92),   # Shubham greets -> his side
 dict(name="leezaResp", kind="cam", cam="leeza", t=46.92, end=49.4),    # Leeza responds -> her side
 dict(name="leezaAsk",  kind="cam", cam="leeza", t=49.4,  end=52.16),   # Leeza starts the question -> her side
 dict(name="centerAsk", kind="cam", cam="front", t=52.16, end=56.0),    # cut to centre two-shot as she continues (angle change ~5s)
 # --- question card: SAME two-layer wipe as the name cards (Shivam style), over the live two-shot; opens as she asks the crux ---
 dict(name="Q1",        kind="wipecard", card="card_q1.png", revcam="front", wipeout=True, t=56.0, end=59.0),
 dict(name="shubListen",kind="cam", cam="shub",  t=59.0,  end=62.38),   # Shubham LISTENING while she finishes the question
 dict(name="shubAns",   kind="cam", cam="shub",  t=62.38, end=64.0),    # he begins to answer -> his side
 dict(name="leezaListen",kind="cam",cam="leeza", t=64.0,  end=65.8),    # Leeza LISTENING to his answer (reaction)
]

# ---------- caption pill (1080p) ----------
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

# ---------- chrome frame rendering (parallel) ----------
def _chrome_shot(html, out, w, h, vtb=2500, params=""):
    uid = out.stem
    hf = TMP/f"_pg_{uid}.html"; hf.write_text(html, encoding="utf-8")
    ud = TMP/f"_ud_{uid}"
    cmd = [CHROME,"--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars",
           "--force-device-scale-factor=1",f"--window-size={w},{h}",f"--virtual-time-budget={vtb}",
           f"--user-data-dir={ud}","--default-background-color=00000000",*CHROME_QUIET,
           f"--screenshot={out}", f"file:///{hf.as_posix()}{params}"]
    subprocess.run([str(c) for c in cmd], capture_output=True, env=CHROME_ENV)
    _shutil.rmtree(ud, ignore_errors=True)

def render_anim_frames(anim_file, nframes, outdir, kind):
    """Render nframes of an anim HTML (?t=ms) in parallel -> outdir/f%03d.png."""
    outdir.mkdir(exist_ok=True, parents=True)
    # copy anim + its assets into TMP so relative srcs resolve
    html = (REVEAL2/anim_file).read_text(encoding="utf-8")
    for asset in ["leeza_person.png","shub_person.png"]:
        src=REVEAL2/asset
        if src.exists(): (TMP/asset).write_bytes(src.read_bytes())
    pg = TMP/f"_anim_{anim_file}"; pg.write_text(html, encoding="utf-8")
    def one(i):
        ms = int(i/FPS*1000)
        out = outdir/f"f{i:03d}.png"
        ud = TMP/f"_uda_{kind}_{i}"
        cmd=[CHROME,"--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars",
             "--force-device-scale-factor=1",f"--window-size={W},{H}","--virtual-time-budget=2500",
             f"--user-data-dir={ud}",*CHROME_QUIET, f"--screenshot={out}", f"file:///{pg.as_posix()}?t={ms}"]
        subprocess.run([str(c) for c in cmd], capture_output=True, env=CHROME_ENV)
        _shutil.rmtree(ud, ignore_errors=True)
    with ThreadPoolExecutor(max_workers=10) as ex:
        list(ex.map(one, range(nframes)))

def anim_qcard_html(qn, lines):
    body_lines = "".join(f'<span class=ln><i id=l{i+1}>{t}</i></span>' for i,t in enumerate(lines))
    stagger = "".join(f"line(document.getElementById('l{i+1}'),{0.26+0.14*i:.2f});" for i in range(len(lines)))
    return f'''<!doctype html><html><head><meta charset=utf-8>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@600;700;800&display=swap" rel="stylesheet">
<style>*{{margin:0;box-sizing:border-box}}html,body{{width:{W}px;height:{H}px;overflow:hidden}}
.stage{{position:relative;width:{W}px;height:{H}px;overflow:hidden;font-family:Inter,sans-serif;
  background:#006edf;background-image:radial-gradient(72% 92% at 20% 26%,rgba(140,195,255,.40),rgba(0,110,223,0) 60%),radial-gradient(70% 86% at 98% 106%,rgba(0,48,124,.6),transparent 56%),linear-gradient(#006edf,#006edf)}}
.cloud{{position:absolute;inset:-8%;z-index:1;mix-blend-mode:multiply;opacity:.5}}
.cloud.b{{-webkit-mask-image:radial-gradient(58% 72% at 100% 0%,#000 0,transparent 56%);mask-image:radial-gradient(58% 72% at 100% 0%,#000 0,transparent 56%)}}
.cloud.c{{-webkit-mask-image:radial-gradient(66% 82% at 0% 104%,#000 0,transparent 56%);mask-image:radial-gradient(66% 82% at 0% 104%,#000 0,transparent 56%)}}
.wrap{{position:absolute;z-index:3;left:9%;top:50%;transform:translateY(-50%);max-width:82%}}
.kick{{display:flex;align-items:center;font-size:{int(23*W/1920)}px;font-weight:700;letter-spacing:.17em;text-transform:uppercase;color:rgba(255,255,255,.85);margin-bottom:30px}}
.rule{{height:2px;width:132px;background:rgba(255,255,255,.7);margin-left:20px;transform-origin:left center}}
.h{{font-size:{int(80*W/1920)}px;font-weight:800;color:rgba(255,255,255,.74);letter-spacing:-.022em;line-height:1.12}}
.h .hl{{color:#fff}} .ln{{display:block;overflow:hidden;padding-bottom:.04em}} .ln i{{display:block;font-style:normal;will-change:clip-path,transform}}
</style></head><body><div class=stage>
<svg class="cloud b" id=cb viewBox="0 0 {W} {H}" preserveAspectRatio="none"><rect width="{W}" height="{H}" filter="url(#sm)"/></svg>
<svg class="cloud c" id=cc viewBox="0 0 {W} {H}" preserveAspectRatio="none"><rect width="{W}" height="{H}" filter="url(#sm)"/></svg>
<div class=wrap><div class=kick><span id=kk>Question {qn:02d}</span><span class=rule id=rule></span></div>
<div class=h>{body_lines}</div></div></div>
<svg width=0 height=0><filter id=sm x=-20% y=-20% width=140% height=140%><feTurbulence type=fractalNoise baseFrequency="0.009 0.013" numOctaves=6 seed=7 stitchTiles=stitch result=n/><feColorMatrix in=n type=matrix values="0 0 0 0 0.004  0 0 0 0 0.03  0 0 0 0 0.09  1.25 0 0 0 -0.06"/></filter></svg>
<script>
const expoOut=k=>{{const d=1-Math.exp(-k);return t=>(1-Math.exp(-k*t))/d;}};
const softLand=expoOut(3.41);
const smoothP=p=>t=>{{const a=Math.pow(t,p);return a/(a+Math.pow(1-t,p));}};
const softInOut=smoothP(1.42);
const clamp=t=>t<0?0:t>1?1:t;
const seg=(t,s,d,ez)=>ez(clamp((t-s)/d));
const T=parseFloat(new URLSearchParams(location.search).get('t')||'0')/2000;
document.getElementById('cb').style.transform=`translate(${{T*-22}}px,${{T*10}}px) scale(${{1.02+T*0.06}})`;
document.getElementById('cc').style.transform=`translate(${{T*24}}px,${{T*-12}}px) scale(${{1.02+T*0.06}})`;
const kp=seg(T,.08,.34,softLand),kk=document.getElementById('kk');
kk.style.transform=`translateY(${{(1-kp)*18}}px)`; kk.style.opacity=kp;
document.getElementById('rule').style.transform=`scaleX(${{seg(T,.16,.42,softInOut)}})`;
function line(el,s){{const p=seg(T,s,.56,softLand);el.style.clipPath=`inset(0 ${{(1-p)*100}}% -12% 0)`;el.style.transform=`translateY(${{(1-p)*14}}px)`;}}
{stagger}
</script></body></html>'''

# ---------- renderers ----------
def cam_segment(cam, t0, t1, out, zoom=1.0):
    src=CAM[cam]; off=OFF[cam]; dur=t1-t0; ss=t0+off
    vf=(f"{PL},format=yuv420p," if cam in HLG else "")+f"scale={W}:{H}:flags=lanczos"
    if zoom and zoom>1.001:   # punch-in: scale up then centre-crop back to frame (visible angle change)
        vf+=f",scale={int(W*zoom)}:{int(H*zoom)}:flags=lanczos,crop={W}:{H}:(iw-{W})/2:(ih-{H})/2"
    vf+=f",fps={FPS},setsar=1"
    run(["ffmpeg","-y","-ss",f"{ss:.3f}","-t",f"{dur:.3f}","-i",src,"-vf",vf,"-an",
         "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",out,"-loglevel","error"])

def overlay_caps(base, t0, t1, out, logo=True):
    dur=t1-t0
    segs=[c for c in CAPS if c["t1"]>t0 and c["t0"]<t1 and c.get("lines")]
    inputs=["-i",str(base)]; fc=""; prev="0:v"; ii=1
    for k,c in enumerate(segs):
        p=TMP/f"cap_{int(c['t0']*1000)}.png"
        if not p.exists(): cap_png_cx(c["lines"][:2], p, 0.5)
        inputs+=["-loop","1","-framerate",str(FPS),"-t",f"{dur:.3f}","-i",str(p)]  # loop image into a stream so fades have frames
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

def nframes_of(path):
    r=subprocess.run(["ffprobe","-v","error","-count_frames","-select_streams","v:0",
        "-show_entries","stream=nb_read_frames","-of","default=nk=1:nw=1",str(path)],
        capture_output=True,text=True)
    try: return int(r.stdout.strip())
    except: return 0

def frames_to_mp4(framedir, nframes, out):
    run(["ffmpeg","-y","-framerate",str(FPS),"-start_number","0","-i",str(framedir/"f%03d.png"),
         "-frames:v",str(nframes),"-vf",f"format=yuv420p","-c:v","libx264","-preset","medium","-crf","16",out,"-loglevel","error"])

ACCENT="#0C9EDA"  # the leading wipe panel (Prashant/Shivam two-layer wipe)
def wipe_html(card_name, dur, wipeout):
    # Transparent page: only the accent panel + card slide. The live camera is
    # composited underneath in ffmpeg, so the wipe plays over real motion (no freeze).
    WIPE=0.49; LAG=0.14; OUT=(dur-WIPE) if wipeout else 9999   # 0.7x feel (slower, deliberate) per Rohit
    return f'''<!doctype html><html><head><meta charset=utf-8><style>
*{{margin:0}}html,body{{width:{W}px;height:{H}px;overflow:hidden;background:transparent}}
.l{{position:absolute;inset:0;background-size:cover;background-position:center;will-change:transform}}
#wp{{background:{ACCENT}}}
</style></head><body>
<div class="l" id=wp></div>
<div class="l" id=card style="background-image:url('{card_name}')"></div>
<script>
const clamp=x=>x<0?0:x>1?1:x, eo=x=>{{x=clamp(x);return 1-Math.pow(1-x,4);}};  // snappy easeOutQuart
const T=parseFloat(new URLSearchParams(location.search).get('t')||'0')/1000;
const W={WIPE}, LAG={LAG}, OUT={OUT};
const i1=eo(T/W), i2=eo((T-LAG)/W);                 // accent leads in, card follows
const o1=eo((T-OUT)/W), o2=eo((T-(OUT+LAG))/W);     // and leads out
document.getElementById('wp').style.transform=`translateX(${{-100+100*i1+100*o1}}%)`;
document.getElementById('card').style.transform=`translateX(${{-100+100*i2+100*o2}}%)`;
</script></body></html>'''

def render_wipecard(b, out):
    """Shivam two-layer wipe: accent panel leads, card follows, sliding OVER the live
    graded camera (real motion underneath, not a frozen frame). Snappy 0.34s wipe."""
    dur=b["end"]-b["t"]; revcam=b["revcam"]; wipeout=b.get("wipeout",True)
    nfull=int(round(dur*FPS))
    # 1) live graded camera segment underneath (actual motion for the whole beat)
    cambase=TMP/f"wcam_{b['name']}.mp4"
    cam_segment(revcam, b["t"], b["end"], cambase)
    # 2) transparent wipe overlay (accent + card slide), rendered as alpha PNGs
    (TMP/b["card"]).write_bytes((REVEAL2/b["card"]).read_bytes())
    pg=TMP/f"_wipe_{b['name']}.html"; pg.write_text(wipe_html(b["card"],dur,wipeout),encoding="utf-8")
    fd=FR/b["name"]; fd.mkdir(parents=True,exist_ok=True)
    # reveals: overlay the full beat (motion shows at wipe-in AND wipe-out).
    # qcard: render entrance+settle, then the settled card fully covers -> freeze-hold copies.
    ent = nfull if wipeout else min(nfull, int(round(0.95*FPS))+1)
    def one(j):
        png=fd/f"f{j:03d}.png"; ms=int(j/FPS*1000)
        for attempt in range(3):        # retry: parallel Chrome occasionally writes no PNG
            ud=TMP/f"_udw_{b['name']}_{j}_{attempt}"
            cmd=[CHROME,"--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars","--force-device-scale-factor=1",
                 f"--window-size={W},{H}","--virtual-time-budget=1800",f"--user-data-dir={ud}",
                 "--default-background-color=00000000",*CHROME_QUIET,
                 f"--screenshot={png}", f"file:///{pg.as_posix()}?t={ms}"]
            subprocess.run([str(c) for c in cmd],capture_output=True, env=CHROME_ENV)
            _shutil.rmtree(ud,ignore_errors=True)
            if png.exists() and png.stat().st_size>1000: return
    with ThreadPoolExecutor(max_workers=10) as ex: list(ex.map(one,range(ent)))
    # guarantee a complete, gapless sequence (copy nearest good frame into any that still failed)
    good=None
    for j in range(ent):
        p=fd/f"f{j:03d}.png"
        if p.exists() and p.stat().st_size>1000: good=p
        elif good is not None: _shutil.copy(good, p)
    if ent<nfull:                       # fill the covered hold with copies of the settled overlay
        last=fd/f"f{ent-1:03d}.png"
        for j in range(ent,nfull): _shutil.copy(last, fd/f"f{j:03d}.png")
    # 3) composite the alpha overlay over the live camera -> live motion under the wipe.
    # Force fps=30 on BOTH so the image-sequence PTS aligns with the camera (else overlay drops frames).
    # Verify the output length and re-run if the image demuxer stopped short (occasional write race).
    def composite():
        run(["ffmpeg","-y","-i",str(cambase),"-framerate",str(FPS),"-start_number","0","-i",str(fd/"f%03d.png"),
             "-filter_complex",f"[0:v]fps={FPS}[bg];[1:v]fps={FPS}[ov];[bg][ov]overlay=0:0:shortest=1,format=yuv420p[v]",
             "-map","[v]","-r",str(FPS),"-frames:v",str(nfull),
             "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",str(out),"-loglevel","error"])
    for _ in range(3):
        composite()
        if nframes_of(out) >= nfull: break

# Animated question card — the APPROVED design (Anton headline, blue gradient, "Question 01",
# no rule line, no ghost word) with an accent wipe-reveal + line-by-line text reveal. Driven by ?t=ms.
QCARD_ANIM_HTML = '''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@600;700;800&display=swap" rel="stylesheet">
<style>
*{margin:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;overflow:hidden}
.stage{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:Inter,sans-serif;
  background:radial-gradient(120% 120% at 88% 10%, rgba(11,134,246,.95), rgba(11,134,246,0) 55%),
  radial-gradient(130% 120% at 6% 96%, rgba(1,24,80,1), rgba(1,24,80,0) 60%),
  linear-gradient(120deg,#01205f 0%, #063da7 45%, #0a56d6 100%);}
.grn{position:absolute;width:620px;height:620px;background:radial-gradient(closest-side, rgba(2,10,38,.85), rgba(2,10,38,0) 70%);filter:blur(2px)}
.g1{top:-180px;right:-120px;transform:rotate(18deg)}
.g2{bottom:-200px;left:-160px}
.wrap{position:absolute;left:150px;top:0;height:1080px;width:1360px;display:flex;flex-direction:column;justify-content:center}
.eyebrow{display:flex;align-items:center;gap:22px;margin-bottom:30px}
.eyebrow b{font-family:Inter;font-weight:800;font-size:26px;letter-spacing:7px;color:#cfe4ff;text-transform:uppercase}
.q{font-family:Anton,sans-serif;font-weight:400;font-size:104px;line-height:1.08;color:#fff;letter-spacing:.5px;max-width:1300px;text-shadow:0 6px 30px rgba(0,20,60,.35)}
.q .ln{display:block;overflow:hidden;padding-bottom:.06em}
.q .ln i{display:block;font-style:normal;will-change:clip-path,transform}
.q .hl{color:#8fd0ff}
#swipe{position:absolute;inset:0;z-index:9;background:linear-gradient(120deg,#0b86f6,#0a56d6)}
</style></head>
<body><div class="stage">
  <div class="grn g1"></div><div class="grn g2"></div>
  <div class="wrap">
    <div class="eyebrow" id=eb><b>Question 01</b></div>
    <div class="q"><span class=ln><i id=l1>Why is everyone in crypto</i></span><span class=ln><i id=l2>talking about <span class="hl">post-quantum?</span></i></span></div>
  </div>
  <div id=swipe></div>
<script>
const clamp=x=>x<0?0:x>1?1:x, eo=x=>{x=clamp(x);return 1-Math.pow(1-x,3);};
const seg=(t,s,d)=>eo((t-s)/d);
const T=parseFloat(new URLSearchParams(location.search).get('t')||'0')/1000;
document.getElementById('swipe').style.transform='translateX('+(100*eo(clamp(T/0.33)))+'%)';  // accent panel wipes off to the right, revealing the card
var eb=document.getElementById('eb'),pe=seg(T,0.30,0.34);
eb.style.opacity=pe; eb.style.transform='translateY('+((1-pe)*16)+'px)';
function line(el,s){var p=seg(T,s,0.52);el.style.clipPath='inset(0 '+((1-p)*100)+'% -8% 0)';el.style.transform='translateY('+((1-p)*18)+'px)';}
line(document.getElementById('l1'),0.42);
line(document.getElementById('l2'),0.58);
</script>
</div></body></html>'''

def render_qanim(b, out):
    dur=b["end"]-b["t"]; nfull=int(round(dur*FPS))
    pg=TMP/"_qanim.html"; pg.write_text(QCARD_ANIM_HTML, encoding="utf-8")
    fd=FR/b["name"]; fd.mkdir(parents=True, exist_ok=True)
    def one(j):
        png=fd/f"f{j:03d}.png"; ms=int(j/FPS*1000)
        for attempt in range(3):
            ud=TMP/f"_udq_{j}_{attempt}"
            cmd=[CHROME,"--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars","--force-device-scale-factor=1",
                 f"--window-size={W},{H}","--virtual-time-budget=3500",f"--user-data-dir={ud}","--default-background-color=ffffffff",
                 *CHROME_QUIET, f"--screenshot={png}", f"file:///{pg.as_posix()}?t={ms}"]
            subprocess.run([str(c) for c in cmd], capture_output=True, env=CHROME_ENV)
            _shutil.rmtree(ud, ignore_errors=True)
            if png.exists() and png.stat().st_size>1000: return
    with ThreadPoolExecutor(max_workers=10) as ex: list(ex.map(one, range(nfull)))
    good=None
    for j in range(nfull):
        p=fd/f"f{j:03d}.png"
        if p.exists() and p.stat().st_size>1000: good=p
        elif good is not None: _shutil.copy(good, p)
    frames_to_mp4(fd, nfull, str(out))

def render_beat(i, b):
    out=BEATS/f"{i:02d}_{b['name']}.mp4"
    if out.exists(): print("skip",out.name); return out
    k=b["kind"]
    if k=="sting":
        run(["ffmpeg","-y","-stream_loop","-1","-i",SB/"antier-intro-2.4s.mp4","-t",f"{b['dur']:.3f}",
             "-vf",f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1","-an",
             "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",out,"-loglevel","error"])
    elif k=="cam":
        base=TMP/f"cam_{b['name']}.mp4"; cam_segment(b["cam"],b["t"],b["end"],base,zoom=b.get("zoom",1.0))
        overlay_caps(base,b["t"],b["end"],out,logo=True)
    elif k=="wipecard":
        render_wipecard(b, out)
    elif k=="qanim":
        render_qanim(b, out)
    print("done",out.name); return out

def assemble():
    lst=TMP/"concat.txt"
    with open(lst,"w") as f:
        for i,b in enumerate(B): f.write(f"file '{(BEATS/f'{i:02d}_{b['name']}.mp4').as_posix()}'\n")
    vid=RD/"_video.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",lst,"-c","copy",vid,"-loglevel","error"])
    body_i=next(i for i,b in enumerate(B) if b["kind"]!="sting")  # first body-footage beat (title, on the live timeline)
    LEAD=B[body_i]["t"]            # her first word (silent lead-in trimmed) — voice starts under the title
    pre=sum(b["dur"] for b in B[:body_i] if b["kind"]=="sting")   # only the sting precedes the voice now
    body_end=B[-1]["end"]
    total=pre+(body_end-LEAD)
    dly=int(round(pre*1000))        # voice starts exactly when leezaA begins
    sting=SB/"antier-intro-2.4s.mp4"
    # generate music bed if missing
    bed=RD/"bed.wav"
    if not bed.exists():
        MUSIC=Path(r"C:\Users\Rohit-ATR456\Abstraxn-YouTube\videos\leeza-shubham-postquantum\music\antier_bed.py")
        subprocess.run([sys.executable,"-I","-X","utf8",str(MUSIC),f"{total:.2f}"],check=True)
        import shutil; shutil.move(str(MUSIC.parent/"antier_bed.wav"), str(bed))  # cross-drive safe
    out=RD/"leeza-shubham-1min-check.mp4"
    # inputs: 0=bed 1=voice 2=video 3=sting
    # sting's OWN audio for 0..2.4; voice trimmed of its silent lead then delayed past the sting;
    # bed audible under voice with a GENTLE duck so the music is clearly heard.
    # voice: trim silent lead, kill low rumble + background hiss (afftdn), then delay past the sting
    af=(f"[3:a]atrim=0:2.4,asetpts=N/SR/TB,volume=1.1[st];"
        f"[1:a]atrim=start={LEAD:.3f},asetpts=N/SR/TB,highpass=f=85,afftdn=nr=12:nf=-25,afftdn=nr=10:nf=-28,adelay={dly}|{dly},volume=1.08,asplit=2[v1][v2];"
        f"[0:a]atrim=0:{total:.3f},volume=0.85[m0];"
        f"[m0][v2]sidechaincompress=threshold=0.09:ratio=3.5:attack=25:release=350[md];"
        f"[md][v1][st]amix=inputs=3:normalize=0:dropout_transition=0[a]")
    run(["ffmpeg","-y","-i",bed,"-i",WORK/"clean_full.wav","-i",vid,"-i",sting,
         "-filter_complex",af,"-map","2:v","-map","[a]","-t",f"{total:.3f}",
         "-c:v","copy","-c:a","aac","-b:a","256k",out,"-loglevel","error"])
    print("ASSEMBLED ->",out)

if __name__=="__main__":
    try:
        if sys.argv[1:] and sys.argv[1]=="assemble": assemble()
        else:
            for i,b in enumerate(B): render_beat(i,b)
            assemble()
    finally:
        chrome_cleanup()   # wipe Chrome's scratch so it never refills the drive
