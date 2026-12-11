# -*- coding: utf-8 -*-
"""Antier intro-sequence MOCK (image-first), modelled on KPMG 'Table of Her Own' 22-37s:
 1. Shubham name-reveal (person right, name left) on a flat #006edf field + faded role watermark
 2. Leeza name-reveal (person left, name right) - mirror
 3. Title card - Antier logo on a light banner + episode title, over the field
Renders three 1920x1080 frames via headless Chrome, then an index.html artifact page showing them.

    python -I -X utf8 intro_mock.py
"""
import os, subprocess, shutil
from pathlib import Path

RD = Path(r"E:\Antier-Video\leeza-shubham\render")
INTRO = RD/"intro"; MOCK = INTRO/"mock"; MOCK.mkdir(parents=True, exist_ok=True)
SB = Path(r"C:\Users\Rohit-ATR456\AppData\Local\Temp\claude\a361d6b5e9404c4f\78d2b4b8-bd94-4bef-a646-52231aa5b58e\scratchpad\sb_img")
CHROME = next((c for c in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"] if os.path.exists(c)), None)
W, H = 1920, 1080
BLUE = "#006edf"
# assets into the mock dir so file:/// can see them
for a in ["shub_cut.png","leeza_cut.png"]:
    shutil.copy(INTRO/a, MOCK/a)
shutil.copy(SB/"antier-full.svg", MOCK/"antier-full.svg")

FONT = "Inter','Segoe UI"  # Inter is installed system-wide via fonts; fall back to Segoe
HEAD = f"""<meta charset=utf-8><style>
@font-face{{font-family:Inter;src:local('Inter')}}
*{{margin:0;box-sizing:border-box}}
html,body{{width:{W}px;height:{H}px;overflow:hidden;font-family:'{FONT}',sans-serif}}
.fr{{position:relative;width:{W}px;height:{H}px;background:{BLUE};overflow:hidden}}
.wm{{position:absolute;inset:-10% -5%;z-index:1;font-weight:800;font-size:300px;line-height:.82;
   color:rgba(255,255,255,.07);letter-spacing:-.03em;transform:rotate(-9deg);white-space:nowrap;pointer-events:none}}
.per{{position:absolute;bottom:0;height:104%;z-index:2}}
.per img{{height:100%;display:block;filter:drop-shadow(0 20px 60px rgba(2,12,40,.45))}}
.nm{{position:absolute;z-index:3;top:50%;transform:translateY(-50%)}}
.nm .role{{font-size:26px;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:rgba(255,255,255,.9);margin-bottom:14px}}
.nm .f{{font-size:168px;font-weight:800;letter-spacing:-.04em;color:#fff;line-height:.86}}
.nm .l{{font-size:104px;font-weight:800;letter-spacing:-.03em;color:#fff;line-height:.9;margin-top:6px}}
.edge{{position:absolute;z-index:2;width:48%;height:40%;background:#003a86;opacity:.5;filter:blur(2px)}}
/* title card */
.tc{{position:absolute;inset:0;z-index:3;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.tc .ban{{background:#fff;border-radius:14px;padding:26px 54px;box-shadow:0 20px 60px rgba(2,12,40,.4)}}
.tc .ban img{{height:66px;display:block}}
.tc .ttl{{font-size:108px;font-weight:800;letter-spacing:-.03em;color:#fff;margin-top:40px;line-height:1}}
.tc .rule{{width:120px;height:5px;background:#49C4F2;border-radius:3px;margin:30px 0 22px}}
.tc .with{{font-size:30px;font-weight:600;color:rgba(255,255,255,.92);letter-spacing:.01em}}
.tc .ser{{position:absolute;top:8%;font-size:22px;font-weight:700;letter-spacing:.22em;text-transform:uppercase;color:rgba(255,255,255,.72)}}
</style>"""

def reveal(side, role, first, last, img, wm):
    # side: 'right' person right / name left ; 'left' person left / name right
    if side == "right":
        per = f'<div class="per" style="right:-2%"><img src="{img}" style="transform:translateX(10%)"></div>'
        nm  = '<div class="nm" style="left:7%">'
        edge= '<div class="edge" style="left:0;top:0;border-bottom-right-radius:60% 80%"></div>'
        wmstyle = "left:-4%"
    else:
        per = f'<div class="per" style="left:-6%"><img src="{img}" style="transform:translateX(-6%)"></div>'
        nm  = '<div class="nm" style="right:7%;text-align:right">'
        edge= '<div class="edge" style="right:0;bottom:0;border-top-left-radius:60% 80%"></div>'
        wmstyle = "right:-4%"
    return (f'<div class="fr"><div class="wm" style="{wmstyle}">{wm} {wm}</div>{edge}{per}'
            f'{nm}<div class="role">{role}</div><div class="f">{first}</div><div class="l">{last}</div></div></div>')

def title_card():
    return (f'<div class="fr"><div class="wm" style="left:-4%">ANTIER ANTIER</div>'
            f'<div class="tc"><div class="ser">Antier Conversations</div>'
            f'<div class="ban"><img src="antier-full.svg"></div>'
            f'<div class="ttl">Post-Quantum Security</div><div class="rule"></div>'
            f'<div class="with">with Shubham Gupta &amp; Leeza Singh</div></div></div>')

FRAMES = {
 "01_shub":  reveal("right","Head of Blockchain \u00b7 Antier","SHUBHAM","GUPTA","shub_cut.png","EXPERT"),
 "02_leeza": reveal("left","Product Owner \u00b7 Antier","LEEZA","SINGH","leeza_cut.png","HOST"),
 "03_title": title_card(),
}

def render():
    pngs=[]
    for name, body in FRAMES.items():
        html = MOCK/f"{name}.html"; html.write_text(f"<!doctype html><html><head>{HEAD}</head><body>{body}</body></html>",encoding="utf-8")
        png = MOCK/f"{name}.png"
        subprocess.run([CHROME,"--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars",
            f"--window-size={W},{H}", f"--screenshot={png}", f"file:///{html.as_posix()}"],capture_output=True)
        pngs.append(png.name); print("rendered",png.name)
    # artifact page
    cards="".join(f'<figure><img src="{p}"><figcaption>{p.split(".")[0]}</figcaption></figure>' for p in pngs)
    page=f"""<!doctype html><html><head><meta charset=utf-8><title>Antier intro sequence - name reveals + title</title>
<style>body{{margin:0;background:#0b0f14;font-family:Inter,Segoe UI,sans-serif;color:#dfe7ef}}
header{{padding:26px 34px;border-bottom:1px solid #1d2630}}h1{{font-size:20px;margin:0}}
p.s{{color:#8a97a6;font-size:13px;margin:6px 0 0}}
.wrap{{padding:28px 34px;display:flex;flex-direction:column;gap:30px;max-width:1300px;margin:0 auto}}
figure{{margin:0}}img{{width:100%;display:block;border-radius:12px;box-shadow:0 14px 40px rgba(0,0,0,.5)}}
figcaption{{color:#9fb0c2;font-size:12px;margin-top:8px;letter-spacing:.04em;text-transform:uppercase}}</style></head>
<body><header><h1>Antier intro sequence - name reveals + title card</h1>
<p class="s">Modelled on the KPMG reveal: speaker cut out on a flat #006edf field, faded role watermark, big kinetic name. Shubham (expert) person-right/name-left; Leeza (host) mirrored; title card = Antier logo on a light banner. In motion: brush/wipe in, name scales up, slow push on the person. Static mock below.</p></header>
<div class="wrap">{cards}</div></body></html>"""
    (MOCK/"index.html").write_text(page,encoding="utf-8")
    print("mock page ->", MOCK/"index.html")

if __name__=="__main__":
    render()
