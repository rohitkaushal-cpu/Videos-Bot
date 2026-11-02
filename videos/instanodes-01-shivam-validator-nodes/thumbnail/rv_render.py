"""'Run a Validator. Keep Your Keys.' thumbnails: type + lockup + panels over rv_plate_*.png (Chrome).
   python -I -X utf8 rv_render.py  -> rv_out/v1..v3 (2560x1440 PNG + 1280x720 JPG)."""
import subprocess
from pathlib import Path
from PIL import Image
HERE=Path(__file__).parent.resolve()
A=(HERE/"../film/assets").resolve()
OUT=HERE/"rv_out"; OUT.mkdir(exist_ok=True)
CHROME="C:/Program Files/Google/Chrome/Application/chrome.exe"
svg=lambda f:(A/f).read_text(encoding="utf8")
def lockup(h,light=False,gap=22):
    a=svg("antier-full.svg" if light else "antier-full-white.svg")
    t=svg("instanodes-ink.svg" if light else "instanodes.svg")
    div="rgba(13,13,16,.22)" if light else "rgba(255,255,255,.4)"
    return (f'<div class="lk" style="right:56px;top:50px;gap:{gap}px"><span style="height:{h}px">{a}</span>'
            f'<i style="height:{h*.8:.0f}px;background:{div}"></i><span style="height:{h*.6116:.1f}px">{t}</span></div>')
BASE=f"""
@font-face{{font-family:Inter;src:url('{(A/'Inter-latin.woff2').as_uri()}') format('woff2');font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1280px;height:720px;overflow:hidden}}
body{{position:relative;font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}}
.plate{{position:absolute;inset:0;width:1280px;height:720px}}
.lk{{position:absolute;display:flex;align-items:center}}
.lk span{{display:block}} .lk span svg{{height:100%;width:auto;display:block}} .lk i{{display:block;width:1.5px}}
h1{{position:absolute;font-weight:800;letter-spacing:-.035em;line-height:.96}}
.ey{{position:absolute;font-weight:700;font-size:20px;letter-spacing:.16em;text-transform:uppercase}}
"""
VI="#B48CFF"; VINK="#8C2EFF"
V={
# v1 split dark: navy panel right + violet/cyan seam; two-part headline
"v1":f"""
<style>
.panel{{position:absolute;left:706px;top:0;right:0;bottom:0;background:linear-gradient(180deg,#05305E 0%,#022446 46%,#011430 100%)}}
.feather{{position:absolute;left:648px;top:0;width:60px;bottom:0;background:linear-gradient(90deg,rgba(2,36,70,0),rgba(2,36,70,.9))}}
.seam{{position:absolute;top:0;bottom:0;left:697px;width:40px}}
.seam b{{position:absolute;top:0;bottom:0;width:2px}}
</style>
<img class="plate" src="rv_plate_v1.png">
<div class="feather"></div><div class="panel"></div>
<div class="seam"><b style="left:0;background:#8C2EFF;opacity:.9"></b><b style="left:9px;background:#0C9EDA;opacity:.75"></b><b style="left:16px;background:#8C2EFF;opacity:.45"></b></div>
{lockup(46)}
<div class="ey" style="left:760px;top:150px;color:#7FA8E6">Instanodes · Validator nodes</div>
<h1 style="left:758px;top:196px;font-size:82px;color:#fff">Run a<br>Validator.</h1>
<h1 style="left:758px;top:410px;font-size:82px;color:{VI}">Keep Your<br>Keys.</h1>
""",
# v2 big hook: dark room, type right over fade
"v2":f"""
<img class="plate" src="rv_plate_v2.png">
{lockup(46)}
<div class="ey" style="left:712px;top:168px;color:#8FB0EA">One-Click validator nodes</div>
<h1 style="left:710px;top:214px;font-size:90px;color:#fff">Run a<br>Validator.</h1>
<h1 style="left:710px;top:452px;font-size:66px;color:{VI}">Keep your keys.</h1>
""",
# v3 light panel: off-white panel right, antier original colours, ink headline
"v3":f"""
<style>
.panel{{position:absolute;left:694px;top:0;right:0;bottom:0;background:#F7F6F1}}
.edge{{position:absolute;left:694px;top:0;bottom:0;width:6px;background:{VINK}}}
</style>
<img class="plate" src="rv_plate_v3.png">
<div class="panel"></div><div class="edge"></div>
{lockup(46,light=True)}
<div class="ey" style="left:748px;top:168px;color:#8C2EFF">Instanodes · Validator nodes</div>
<h1 style="left:746px;top:214px;font-size:80px;color:#0D0D10">Run a<br>Validator.</h1>
<h1 style="left:746px;top:430px;font-size:80px;color:{VINK}">Keep Your<br>Keys.</h1>
""",
}
for k,body in V.items():
    html=HERE/f"rv_{k}.html"
    html.write_text(f"<!doctype html><meta charset=utf-8><style>{BASE}</style><body>{body}</body>",encoding="utf8")
    png=OUT/f"{k}.png"
    subprocess.run([CHROME,"--headless=new","--disable-gpu","--hide-scrollbars","--force-device-scale-factor=2",
        "--window-size=1280,720","--allow-file-access-from-files",f"--screenshot={png}",html.as_uri()],check=True,capture_output=True)
    im=Image.open(png).convert("RGB"); print(k,im.size)
    im.resize((1280,720),Image.LANCZOS).save(OUT/f"{k}.jpg",quality=92)
