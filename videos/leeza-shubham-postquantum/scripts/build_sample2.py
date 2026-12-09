import os, subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT=r"E:\Antier-Video\leeza-shubham"; WORK=os.path.join(ROOT,"work"); OUT=os.path.join(ROOT,"out")
FONTS=os.path.join(WORK,"fonts"); SRC=r"E:\Videos\Leeza and Shubham"
def font(n,s): return ImageFont.truetype(os.path.join(FONTS,n),s)
W,H=1920,1080
CAPDIR=os.path.join(WORK,"caps"); os.makedirs(CAPDIR,exist_ok=True)

# ---- caption pills: Shivam/Prashant style — Inter Medium, white on dark navy rounded pill, centred bottom ----
FS=37; PAD_X=26; PAD_T=10; PAD_B=15; RAD=11; GAP=56; LINE=int(FS*1.25); BG=(5,10,40,205)
fnt=font("Inter-Medium.otf",FS)
caps=[
 (0.0 ,7.4 ,["Ethereum uses the same secp256k1 curve as Bitcoin."]),
 (7.4 ,9.6 ,["So do Solana and every L2, like Arbitrum and Base."]),
 (9.6 ,13.9,["Every wallet in the market is vulnerable."]),
 (13.9,20.9,["There's a term for it:","save now, decrypt later."]),
 (20.9,26.3,["If you stay on today's private keys..."]),
 (26.3,35.4,["...they can be decrypted","once quantum arrives."]),
 (35.6,42.0,["So is the industry actually","doing anything about it?"]),
]
def render_cap(lines, path):
    img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    dims=[d.textbbox((0,0),ln,font=fnt) for ln in lines]
    widths=[b[2]-b[0] for b in dims]
    txt_w=max(widths); txt_h=LINE*len(lines)
    pill_w=txt_w+2*PAD_X; pill_h=txt_h+PAD_T+PAD_B
    px=(W-pill_w)//2; py=H-GAP-pill_h
    d.rounded_rectangle((px,py,px+pill_w,py+pill_h),radius=RAD,fill=BG)
    y=py+PAD_T
    for ln,w in zip(lines,widths):
        d.text(((W-w)//2, y), ln, font=fnt, fill=(255,255,255,255))
        y+=LINE
    img.save(path)
cap_files=[]
for i,(a,b,lines) in enumerate(caps):
    p=os.path.join(CAPDIR,f"cap{i}.png"); render_cap(lines,p); cap_files.append((a,b,p))
print("caption pills done")

# ---- colour: libplacebo bt.2446a (locked, matches player) ----
PL="libplacebo=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv:tonemapping=bt.2446a"
shub_in,shub_dur=304.896,35.6; leeza_in,leeza_dur=338.622,6.5

def run(cmd):
    r=subprocess.run(cmd,cwd=WORK,capture_output=True,text=True)
    if r.returncode!=0:
        print(r.stderr[-1800:]); raise SystemExit("ffmpeg failed")

# build body segments (libplacebo) then concat
run(["ffmpeg","-y","-ss",str(shub_in),"-t",str(shub_dur),"-i",os.path.join(SRC,"Side","IMG_0149.MOV"),
     "-vf",f"{PL},format=yuv420p,scale=1920:1080:flags=lanczos,fps=30,setsar=1",
     "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-an","seg_shub.mp4","-loglevel","error"])
run(["ffmpeg","-y","-ss",str(leeza_in),"-t",str(leeza_dur),"-i",os.path.join(SRC,"Side","IMG_0238.MOV"),
     "-vf",f"{PL},format=yuv420p,scale=1920:1080:flags=lanczos,fps=30,setsar=1",
     "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-an","seg_leeza.mp4","-loglevel","error"])
run(["ffmpeg","-y","-i","seg_shub.mp4","-i","seg_leeza.mp4","-filter_complex",
     "[0:v][1:v]concat=n=2:v=1:a=0[v]","-map","[v]","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","body.mp4","-loglevel","error"])
print("body (libplacebo) done")

# ---- composite: body + lowerthird + card + caption pills + audio ----
inputs=["-i","body.mp4","-loop","1","-framerate","30","-i","lowerthird.png","-loop","1","-framerate","30","-i","card.png"]
idx=3; cap_idx=[]
for (a,b,p) in cap_files:
    inputs+=["-loop","1","-framerate","30","-i",p]; cap_idx.append((idx,a,b)); idx+=1
aud_idx=idx; inputs+=["-i","clean.wav"]

fc=("[1:v]fade=t=in:st=1.0:d=0.3:alpha=1,fade=t=out:st=6.0:d=0.3:alpha=1[lt];"
    "[2:v]fade=t=in:st=13.9:d=0.35:alpha=1,fade=t=out:st=31.4:d=0.4:alpha=1[cd];"
    "[0:v][lt]overlay=0:0:enable='between(t,1,6.5)'[a0];"
    "[a0][cd]overlay=0:0:enable='between(t,13.9,32)'[a1]")
prev="a1"
for n,(ii,a,b) in enumerate(cap_idx):
    lbl=f"c{n}"; nxt=f"s{n}"
    fade_out_st=max(a, b-0.25)
    fc+=(f";[{ii}:v]fade=t=in:st={a}:d=0.15:alpha=1,fade=t=out:st={fade_out_st}:d=0.2:alpha=1[{lbl}];"
         f"[{prev}][{lbl}]overlay=0:0:enable='between(t,{a},{b})'[{nxt}]")
    prev=nxt

cmd=["ffmpeg","-y"]+inputs+["-filter_complex",fc,"-map",f"[{prev}]","-map",f"{aud_idx}:a",
     "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",
     "-c:a","aac","-b:a","192k","-shortest",os.path.join(OUT,"sample_v2.mp4"),"-loglevel","error"]
run(cmd)
print("SAMPLE v2 DONE ->", os.path.join(OUT,"sample_v2.mp4"))
