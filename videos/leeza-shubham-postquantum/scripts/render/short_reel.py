# -*- coding: utf-8 -*-
"""Vertical Shorts/Reels (1080x1920) from the Leeza & Shubham interview.

Two layouts (mix per clip):
  - "solo"   : active speaker in the top ~58%, brand band below with big captions + a chip
  - "stack"  : Leeza top half / Shubham bottom half (both cams, synced), captions at the seam

Same graded cams, offsets and verbatim captions as the full film. Denoised voice + quiet bed.

    python -I -X utf8 short_reel.py            # render all SHORTS
    python -I -X utf8 short_reel.py hook        # render one by name
"""
import os, sys, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import json

VW, VH, FPS = 1080, 1920, 30
SRCDIR = Path(r"E:\Videos\Leeza and Shubham")
WORK = Path(r"E:\Antier-Video\leeza-shubham\work")
FONTS = WORK / "fonts"
SB = Path(r"C:\Users\Rohit-ATR456\AppData\Local\Temp\claude\a361d6b5e9404c4f\78d2b4b8-bd94-4bef-a646-52231aa5b58e\scratchpad\sb_img")
OUT = Path(r"E:\Antier-Video\leeza-shubham\shorts"); OUT.mkdir(parents=True, exist_ok=True)
TMP = OUT/"tmp"; TMP.mkdir(exist_ok=True)
PL = "libplacebo=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv:tonemapping=bt.2446a"
CAM = {"front": SRCDIR/"Front"/"IMG_1094.MOV", "shub": SRCDIR/"Side"/"IMG_0149.MOV", "leeza": SRCDIR/"Side"/"IMG_0238.MOV"}
OFF = {"front": 0.0, "shub": -0.398, "leeza": 1.479}
HLG = {"front", "leeza"}
# face centre x (fraction of frame width) for a vertical crop that never cuts the face
FACEX = {"leeza": 0.44, "shub": 0.55, "front": 0.5}
CAPS = json.load(open(WORK/"edit_plan.json", encoding="utf-8"))["caps"]
def font(n, s): return ImageFont.truetype(str(FONTS/n), s)
def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(" ".join(str(c) for c in cmd[:6])+" ...\n"+r.stderr[-1400:]+"\n"); raise SystemExit("cmd failed")

BLUE=(0,110,223); NAVY=(3,18,52)
def cam_vert(cam, t0, t1, panel_w, panel_h, out):
    """Graded cam cropped to a vertical panel, centred on the face (no face cut)."""
    src=CAM[cam]; ss=t0+OFF[cam]; dur=t1-t0
    grade=(f"{PL},format=yuv420p," if cam in HLG else "")
    # scale to cover the panel by height, then crop width centred on the face
    sw=int(round(panel_h*1920/1080))   # width after scaling src to panel_h tall
    cx=FACEX[cam]*sw
    x=max(0,min(sw-panel_w, cx-panel_w/2))
    vf=f"{grade}scale=-2:{panel_h}:flags=lanczos,crop={panel_w}:{panel_h}:{int(x)}:0,fps={FPS},setsar=1"
    run(["ffmpeg","-y","-ss",f"{ss:.3f}","-t",f"{dur:.3f}","-i",src,"-vf",vf,"-an",
         "-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p",out,"-loglevel","error"])

def band_png(path, chip=None):
    """Bottom brand band (1080 x 800) with a chip at top."""
    BH=800; img=Image.new("RGBA",(VW,BH),(0,0,0,0)); d=ImageDraw.Draw(img)
    for y in range(BH):
        t=y/BH; c=tuple(int(BLUE[i]+(NAVY[i]-BLUE[i])*t) for i in range(3))
        d.line([(0,y),(VW,y)],fill=c+(255,))
    if chip:
        fc=font("Inter-ExtraBold.otf",30); tw=d.textbbox((0,0),chip,font=fc)[2]
        cx0=(VW-tw-56)//2
        d.rounded_rectangle((cx0,40,cx0+tw+56,40+64),radius=32,fill=(255,255,255,38))
        d.text((cx0+28,40+15),chip,font=fc,fill=(225,238,255,255))
    img.save(path)

def cap_png(lines, path, w=VW, fs=58, y_from_top=None, box=True, cy=None):
    img=Image.new("RGBA",(w,VH),(0,0,0,0)); d=ImageDraw.Draw(img)
    fnt=font("Inter-ExtraBold.otf",fs); LINE=int(fs*1.22)
    # wrap lines to width
    wrapped=[]
    for ln in lines:
        words=ln.split(); cur=""
        for wd in words:
            test=(cur+" "+wd).strip()
            if d.textbbox((0,0),test,font=fnt)[2] > w-120 and cur: wrapped.append(cur); cur=wd
            else: cur=test
        if cur: wrapped.append(cur)
    th=LINE*len(wrapped)
    y0=(cy-th//2) if cy is not None else (y_from_top if y_from_top is not None else VH-th-120)
    for i,ln in enumerate(wrapped):
        tw=d.textbbox((0,0),ln,font=fnt)[2]; x=(w-tw)//2; y=y0+i*LINE
        if box:
            d.rounded_rectangle((x-18,y-6,x+tw+18,y+LINE-6),radius=10,fill=(4,10,34,205))
        # stroke
        for ox,oy in [(-2,0),(2,0),(0,-2),(0,2)]:
            d.text((x+ox,y+oy),ln,font=fnt,fill=(2,8,26,255))
        d.text((x,y),ln,font=fnt,fill=(255,255,255,255))
    img.save(path)

def voice_audio(t0, t1, out, bed=True):
    dur=t1-t0
    # denoised voice for the window
    run(["ffmpeg","-y","-ss",f"{t0:.3f}","-t",f"{dur:.3f}","-i",WORK/"clean_full.wav",
         "-af","highpass=f=85,afftdn=nr=12:nf=-25,afftdn=nr=10:nf=-28,volume=1.15,afade=t=in:d=0.08,afade=t=out:st="+f"{max(0,dur-0.15):.3f}"+":d=0.15",
         "-c:a","pcm_s16le",TMP/"v_voice.wav","-loglevel","error"])
    if not bed:
        os.replace(TMP/"v_voice.wav", out); return
    bedf=OUT/"bed_short.wav"
    if not bedf.exists() or True:
        MUSIC=Path(r"C:\Users\Rohit-ATR456\Abstraxn-YouTube\videos\leeza-shubham-postquantum\music\antier_bed.py")
        subprocess.run([sys.executable,"-I","-X","utf8",str(MUSIC),f"{dur+0.5:.2f}"],check=True, capture_output=True)
        import shutil; shutil.move(str(MUSIC.parent/"antier_bed.wav"), str(bedf))
    af=("[1:a]volume=0.30[m0];[0:a]asplit=2[v1][v2];"
        "[m0][v2]sidechaincompress=threshold=0.09:ratio=3.5:attack=25:release=350[md];"
        "[md][v1]amix=inputs=2:normalize=0:dropout_transition=0[a]")
    run(["ffmpeg","-y","-i",TMP/"v_voice.wav","-i",bedf,"-filter_complex",af,"-map","[a]","-t",f"{dur:.3f}",
         "-c:a","pcm_s16le",out,"-loglevel","error"])

def caps_in(t0, t1):
    return [c for c in CAPS if c["t1"]>t0 and c["t0"]<t1 and c.get("lines")]

def build_solo(spec):
    t0,t1=spec["t0"],spec["t1"]; dur=t1-t0; cam=spec["cam"]
    TOP_H=1180
    top=TMP/"solo_top.mp4"; cam_vert(cam,t0,t1,VW,TOP_H,top)
    band=TMP/"solo_band.png"; band_png(band, spec.get("chip"))
    # base: black 1080x1920, top cam at y=0, band at y=1120
    base=TMP/"solo_base.mp4"
    run(["ffmpeg","-y","-f","lavfi","-i",f"color=c=0x05101f:s={VW}x{VH}:r={FPS}:d={dur:.3f}",
         "-i",str(top),"-loop","1","-i",str(band),
         "-filter_complex",f"[0:v][1:v]overlay=0:0[b1];[b1][2:v]overlay=0:{VH-800}:format=auto[v]",
         "-map","[v]","-t",f"{dur:.3f}","-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p",base,"-loglevel","error"])
    # captions in the band (centred ~y 1500)
    segs=caps_in(t0,t1); inputs=["-i",str(base)]; fc=""; prev="0:v"; ii=1
    for k,c in enumerate(segs):
        p=TMP/f"scap_{int(c['t0']*1000)}.png"
        if not p.exists(): cap_png(c["lines"][:3], p, fs=58, cy=1500)
        inputs+=["-loop","1","-framerate",str(FPS),"-t",f"{dur:.3f}","-i",str(p)]
        a=max(0,c["t0"]-t0); bb=min(dur,c["t1"]-t0)
        fc+=(f"[{ii}:v]format=rgba,fade=t=in:st={a:.3f}:d=0.1:alpha=1,fade=t=out:st={max(a,bb-0.15):.3f}:d=0.15:alpha=1[cl{k}];"
             f"[{prev}][cl{k}]overlay=0:0:enable='between(t,{a:.3f},{bb:.3f})'[v{k}];"); prev=f"v{k}"; ii+=1
    vid=TMP/"solo_vid.mp4"
    if fc: run(["ffmpeg","-y"]+inputs+["-filter_complex",fc[:-1],"-map",f"[{prev}]","-t",f"{dur:.3f}",
               "-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p",vid,"-loglevel","error"])
    else: run(["ffmpeg","-y","-i",base,"-c","copy",vid,"-loglevel","error"])
    return vid

def build_stack(spec):
    t0,t1=spec["t0"],spec["t1"]; dur=t1-t0
    PH=960
    topc=spec.get("top","leeza"); botc=spec.get("bot","shub")
    top=TMP/"st_top.mp4"; cam_vert(topc,t0,t1,VW,PH,top)
    bot=TMP/"st_bot.mp4"; cam_vert(botc,t0,t1,VW,PH,bot)
    base=TMP/"st_base.mp4"
    run(["ffmpeg","-y","-i",str(top),"-i",str(bot),
         "-filter_complex",f"[0:v][1:v]vstack=2,drawbox=x=0:y={PH-2}:w={VW}:h=4:color=0x0C9EDA:t=fill[v]",
         "-map","[v]","-t",f"{dur:.3f}","-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p",base,"-loglevel","error"])
    segs=caps_in(t0,t1); inputs=["-i",str(base)]; fc=""; prev="0:v"; ii=1
    for k,c in enumerate(segs):
        p=TMP/f"stcap_{int(c['t0']*1000)}.png"
        if not p.exists(): cap_png(c["lines"][:2], p, fs=52, cy=VH-170)
        inputs+=["-loop","1","-framerate",str(FPS),"-t",f"{dur:.3f}","-i",str(p)]
        a=max(0,c["t0"]-t0); bb=min(dur,c["t1"]-t0)
        fc+=(f"[{ii}:v]format=rgba,fade=t=in:st={a:.3f}:d=0.1:alpha=1,fade=t=out:st={max(a,bb-0.15):.3f}:d=0.15:alpha=1[cl{k}];"
             f"[{prev}][cl{k}]overlay=0:0:enable='between(t,{a:.3f},{bb:.3f})'[v{k}];"); prev=f"v{k}"; ii+=1
    vid=TMP/"st_vid.mp4"
    if fc: run(["ffmpeg","-y"]+inputs+["-filter_complex",fc[:-1],"-map",f"[{prev}]","-t",f"{dur:.3f}",
               "-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p",vid,"-loglevel","error"])
    else: run(["ffmpeg","-y","-i",base,"-c","copy",vid,"-loglevel","error"])
    return vid

SHORTS = {
 "hook":   dict(layout="solo", cam="leeza", t0=5.30, t1=17.30, chip="POST-QUANTUM"),
 "bitcoin":dict(layout="stack", top="leeza", bot="shub", t0=245.0, t1=274.0, chip="ONLY BITCOIN?"),
}

def render_short(name, spec):
    af=TMP/f"aud_{name}.wav"; voice_audio(spec["t0"],spec["t1"],af,bed=True)
    vid = build_solo(spec) if spec["layout"]=="solo" else build_stack(spec)
    out=OUT/f"short_{name}.mp4"
    run(["ffmpeg","-y","-i",str(vid),"-i",str(af),"-map","0:v","-map","1:a",
         "-c:v","copy","-c:a","aac","-b:a","200k","-movflags","+faststart",out,"-loglevel","error"])
    print("SHORT ->",out)

if __name__=="__main__":
    args=sys.argv[1:]
    todo = {args[0]:SHORTS[args[0]]} if args else SHORTS
    for n,s in todo.items(): render_short(n,s)
