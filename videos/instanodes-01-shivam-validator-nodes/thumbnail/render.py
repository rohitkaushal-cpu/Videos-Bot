"""YouTube thumbnails: type, logos and the UI card over the photo plates (plates.py), rendered with headless Chrome.
    python -I -X utf8 render.py   -> out/v1..v4 (2560x1440 PNG + 1280x720 JPG)
Copy is verbatim from the film: the title "One-Click validator nodes" and his line
"Instanodes runs the validator. You keep your keys." """
import subprocess
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent.resolve()
A = (HERE / "../../film/assets").resolve()
OUT = HERE / "out"; OUT.mkdir(exist_ok=True)
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
svg = lambda f: (A / f).read_text(encoding="utf8")

# same visible width for both logos (antier-full 1054x337, instanodes 269x51 with +3.2% for its padding)
def lockup(h, light=False, gap=26):
    a = svg("antier-full.svg" if light else "antier-full-white.svg")
    t = svg("instanodes-ink.svg" if light else "instanodes.svg")
    div = "rgba(13,13,16,.22)" if light else "rgba(255,255,255,.4)"
    return (f'<div class="lk" style="gap:{gap}px"><span style="height:{h}px">{a}</span>'
            f'<i style="height:{h * .8:.0f}px;background:{div}"></i><span style="height:{h * .6116:.1f}px">{t}</span></div>')


BASE = f"""
@font-face{{font-family:Inter;src:url('{(A / "Inter-latin.woff2").as_uri()}') format('woff2');font-weight:100 900}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1280px;height:720px;overflow:hidden}}
body{{position:relative;font-family:Inter,sans-serif;-webkit-font-smoothing:antialiased}}
.plate{{position:absolute;inset:0;width:1280px;height:720px}}
.lk{{position:absolute;display:flex;align-items:center}}
.lk span{{display:block}} .lk span svg{{height:100%;width:auto;display:block}} .lk i{{display:block;width:1.5px}}
h1{{position:absolute;font-weight:800;letter-spacing:-.035em;line-height:.98}}
.sub{{position:absolute;font-weight:500;line-height:1.3}}
"""
VI_DARK, VI_INK = "#B48CFF", "#8C2EFF"

V = {
 # 1. split panel (side angle): Antier navy panel, violet + cyan pinstripe seam
 "v1": f"""
<style>
.panel{{position:absolute;left:700px;top:0;right:0;bottom:0;background:linear-gradient(180deg,#05305E 0%,#022446 45%,#011631 100%)}}
.feather{{position:absolute;left:640px;top:0;width:62px;bottom:0;background:linear-gradient(90deg,rgba(2,36,70,0),rgba(2,36,70,.85))}}
.seam{{position:absolute;top:0;bottom:0;left:690px;width:40px}}
.seam b{{position:absolute;top:0;bottom:0;width:2px}}
</style>
<img class="plate" src="plate_v1.png">
<div class="feather"></div><div class="panel"></div>
<div class="seam"><b style="left:0;background:#8C2EFF;opacity:.9"></b><b style="left:9px;background:#0C9EDA;opacity:.75"></b><b style="left:16px;background:#8C2EFF;opacity:.45"></b></div>
{lockup(48).replace('class="lk"', 'class="lk" style="right:56px;top:52px;gap:22px"', 1)}
<h1 style="left:764px;top:196px;font-size:84px;color:#fff">One-Click<br><span style="color:{VI_DARK}">Validator</span><br>Nodes</h1>
<div class="sub" style="left:766px;top:480px;font-size:27px;color:#B9C6DB">Instanodes runs the validator.<br><b style="color:#fff;font-weight:700">You keep your keys.</b></div>
""",
 # 2. light (front): warm white panel, Antier logo in its original colours
 "v2": f"""
<style>
.panel{{position:absolute;left:690px;top:0;right:0;bottom:0;background:#F7F6F1}}
.edge{{position:absolute;left:690px;top:0;bottom:0;width:6px;background:{VI_INK}}}
</style>
<img class="plate" src="plate_v2.png">
<div class="panel"></div><div class="edge"></div>
{lockup(48, light=True).replace('class="lk"', 'class="lk" style="right:56px;top:52px;gap:22px"', 1)}
<h1 style="left:756px;top:196px;font-size:84px;color:#0D0D10">One-Click<br><span style="color:{VI_INK}">Validator</span><br>Nodes</h1>
<div class="sub" style="left:758px;top:480px;font-size:27px;color:#5A5A62">Instanodes runs the validator.<br><b style="color:#0D0D10;font-weight:700">You keep your keys.</b></div>
""",
 # 3. hook (side close-up): his line, large
 "v3": f"""
<img class="plate" src="plate_v3.png">
{lockup(48).replace('class="lk"', 'class="lk" style="right:56px;top:52px;gap:22px"', 1)}
<div class="sub" style="left:772px;top:206px;font-size:28px;color:#C3CEE0;font-weight:600">Instanodes runs the validator.</div>
<h1 style="left:768px;top:258px;font-size:96px;color:#fff">You keep<br><span style="color:{VI_DARK}">your keys.</span></h1>
<div class="sub" style="left:772px;top:500px;font-size:22px;color:#8FA0BC;font-weight:600;letter-spacing:.01em">One-Click validator nodes</div>
""",
 # 4. product: the real "Your node" card from the film
 "v4": f"""
<style>
.card{{position:absolute;left:676px;top:318px;width:548px;border-radius:16px;overflow:hidden;
  box-shadow:0 30px 60px rgba(0,8,24,.55),0 0 0 1px rgba(255,255,255,.08)}}
.card img{{display:block;width:100%}}
</style>
<img class="plate" src="plate_v4.png">
{lockup(48).replace('class="lk"', 'class="lk" style="right:56px;top:52px;gap:22px"', 1)}
<h1 style="left:676px;top:148px;font-size:70px;color:#fff">One-Click<br><span style="color:{VI_DARK}">Validator</span> Nodes</h1>
<div class="card"><img src="ui_card.png"></div>
""",
}

for k, body in V.items():
    html = HERE / f"{k}.html"
    html.write_text(f"<!doctype html><meta charset=utf-8><style>{BASE}</style><body>{body}</body>", encoding="utf8")
    png = OUT / f"{k}.png"
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
                    "--window-size=1280,720", "--allow-file-access-from-files", f"--screenshot={png}", html.as_uri()],
                   check=True, capture_output=True)
    im = Image.open(png).convert("RGB")
    print(k, im.size)
    im.resize((1280, 720), Image.LANCZOS).save(OUT / f"{k}.jpg", quality=92)
