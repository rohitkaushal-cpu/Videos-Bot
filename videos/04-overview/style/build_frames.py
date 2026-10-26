"""Style frames for the Joule-matched rebuild: 4 frames, each matched to a Joule shot (jA..jD).
    python -I -X utf8 build_frames.py  -> frames.html, then shoot.py renders f1..f4.png and the side-by-side sheet."""
import re
from pathlib import Path

HERE = Path(__file__).parent
svg = (HERE.parents[2] / "brand/logos/abstraxn-logo-light.svg").read_text(encoding="utf8")
paths = re.findall(r"<path[^>]*/>", svg)[:5]
# the real mark: kite facet, fold facet (+ its gradient), halftone dot trail (+ its gradient)
mark = "\n".join(paths).replace('fill="#3ECF8E"', 'fill="url(#mkA)"', 1).replace('fill="#68F4B5"', 'fill="url(#mkB)"', 1)
mark = mark.replace("url(#paint0_linear_700_5459)", "url(#mkFold)").replace("url(#paint1_linear_700_5459)", "url(#mkDots)")
DEFS = """
<linearGradient id="mkA" x1="0" y1="0" x2="551" y2="420" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#B9FBDB"/><stop offset=".55" stop-color="#4FDB9C"/><stop offset="1" stop-color="#1E9E66"/></linearGradient>
<linearGradient id="mkB" x1="275" y1="0" x2="551" y2="420" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#8DF8C8"/><stop offset="1" stop-color="#3ECF8E"/></linearGradient>
<linearGradient id="mkFold" x1="275.44" y1="86.87" x2="484.8" y2="162.3" gradientUnits="userSpaceOnUse"><stop stop-color="#16784D"/><stop offset="1" stop-color="#3ECF8E"/></linearGradient>
<linearGradient id="mkDots" x1="330" y1="421" x2="105" y2="323" gradientUnits="userSpaceOnUse"><stop stop-color="#249361"/><stop offset="1" stop-color="#7CF0BC"/></linearGradient>
"""
SYMBOL = f'<symbol id="mark" viewBox="0 0 560 540">{mark}</symbol>'

# frame A: a field of tiled marks (Joule opens on a field of its brand shape)
tiles = []
for r in range(4):
    for c in range(6):
        x = c * 400 - 160 + (120 if r % 2 else 0)
        y = r * 300 - 90
        flip = (r + c) % 2
        tiles.append(f'<svg class="tile" style="left:{x}px;top:{y}px;opacity:{.92 if flip else .78};transform:scale({1 if flip else -1},1)" width="300" height="290"><use href="#mark"/></svg>')

HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:Figtree;src:url(../../../brand/fonts/Figtree-Variable.ttf);font-weight:300 900}}
*{{box-sizing:border-box;margin:0;padding:0}} body{{width:1920px;height:1080px;overflow:hidden;font-family:Figtree;-webkit-font-smoothing:antialiased}}
.f{{position:absolute;inset:0;overflow:hidden;display:none}} .abs{{position:absolute}}
/* A */
#A{{background:linear-gradient(125deg,#EFFCF5 0%,#B7EFD3 32%,#4FD79B 64%,#0C7A4E 100%)}}
#A .tile{{position:absolute;filter:drop-shadow(0 18px 24px rgba(5,60,38,.18))}}
/* B: composer macro with lens depth */
#B{{background:#E9ECEA}}
#B .bg{{position:absolute;inset:-40px;filter:blur(14px)}}
#B .card{{position:absolute;left:70px;top:-40px;width:1790px;height:980px;border-radius:56px;background:linear-gradient(170deg,#FFFFFF 0%,#F2F4F3 60%,#E7EAE8 100%);box-shadow:0 60px 120px -40px rgba(10,40,26,.35)}}
#B .box{{position:absolute;left:142px;top:318px;width:1640px;height:400px;border-radius:72px;border:5px solid #12A066;background:linear-gradient(180deg,#fff,#F6F8F7)}}
#B .lens{{position:absolute;inset:0;backdrop-filter:blur(7px);-webkit-mask-image:radial-gradient(ellipse 62% 58% at 50% 50%,transparent 62%,#000 100%);mask-image:radial-gradient(ellipse 62% 58% at 50% 50%,transparent 62%,#000 100%)}}
/* C: KYI check as a glossy node flow */
#C{{background:radial-gradient(ellipse 80% 70% at 55% 40%,#0B2B21 0%,#061A13 55%,#030C08 100%)}}
#C .grid{{position:absolute;inset:0;background-image:radial-gradient(rgba(114,227,173,.10) 1.4px,transparent 1.6px);background-size:34px 34px}}
.node{{position:absolute;height:210px;border-radius:30px;display:flex;flex-direction:column;justify-content:center;align-items:flex-start;padding:0 60px 0 92px;color:#fff;font-size:58px;font-weight:600;white-space:nowrap;box-shadow:0 40px 80px -30px rgba(0,0,0,.6)}}
.node small{{display:block;font-size:34px;font-weight:500;opacity:.85;margin-top:6px;font-style:italic}}
.ring{{position:absolute;left:-40px;top:65px;width:80px;height:80px;border-radius:50%;border:6px solid #fff;background:#0B2B21;display:grid;place-items:center}}
.conn{{position:absolute;fill:none;stroke:#F1FFF7;stroke-width:7;stroke-linecap:round;stroke-linejoin:round}}
/* D: dark statement over the real mark */
#D{{background:radial-gradient(ellipse 90% 85% at 30% 100%,#12844F 0%,#0A4A30 38%,#05281A 70%,#031A11 100%)}}
#D h1{{position:absolute;left:0;width:1920px;top:360px;text-align:center;color:#fff;font-size:150px;font-weight:600;letter-spacing:-.025em}}
#D h2{{position:absolute;left:0;width:1920px;top:560px;text-align:center;color:#fff;font-size:84px;font-weight:400;letter-spacing:-.02em}}
#D h2 span{{color:rgba(170,245,210,.5)}}
</style></head><body>
<svg width="0" height="0" style="position:absolute"><defs>{DEFS}
<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="18" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="rimlight" x="-10%" y="-10%" width="120%" height="120%"><feMorphology in="SourceAlpha" operator="erode" radius="3" result="e"/><feComposite in="SourceAlpha" in2="e" operator="out" result="ring"/><feFlood flood-color="#E6FFF3"/><feComposite in2="ring" operator="in" result="rim"/><feGaussianBlur in="rim" stdDeviation="5" result="rb"/><feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="rb"/><feMergeNode in="rim"/></feMerge></filter>
</defs>{SYMBOL}</svg>

<div id="A" class="f">{''.join(tiles)}</div>

<div id="B" class="f">
  <div class="bg">
    <div class="abs" style="left:0;top:40px;width:280px;height:200px;background:#0E8754;border-radius:0 18px 18px 0"></div>
    <div class="abs" style="left:1680px;top:90px;width:300px;height:160px;background:#1F6B58;border-radius:18px"></div>
    <div class="abs" style="left:1210px;top:930px;width:330px;height:220px;background:#0B6E47;border-radius:22px"></div>
    <div class="abs" style="left:1580px;top:930px;width:330px;height:220px;background:#2BB5A0;border-radius:22px"></div>
    <div class="abs" style="left:20px;top:930px;width:600px;height:20px;background:#C9D2CD;border-radius:6px"></div>
    <div class="abs" style="left:20px;top:975px;width:420px;height:18px;background:#D5DCD8;border-radius:6px"></div>
  </div>
  <div class="card">
    <svg class="abs" style="left:122px;top:168px" width="460" height="80" viewBox="0 0 460 80" fill="none" stroke="#5E6B66" stroke-width="5" stroke-linejoin="round"><path d="M10 34h14v38H10zM24 70h34a8 8 0 0 0 8-7l5-24a8 8 0 0 0-8-9H50l3-14a8 8 0 0 0-15-4L24 34"/><path d="M160 46h14V8h-14zM174 10h34a8 8 0 0 1 8 7l5 24a8 8 0 0 1-8 9h-13l3 14a8 8 0 0 1-15 4L174 46"/><circle cx="335" cy="40" r="32"/><path d="M335 30v-2M335 40v18"/></svg>
    <div class="box">
      <div class="abs" style="left:74px;top:88px;font-size:72px;font-weight:600;color:#3D4A45;letter-spacing:-.01em">Restock studio supplies every Monday.</div>
      <svg class="abs" style="left:62px;top:262px" width="72" height="72" viewBox="0 0 24 24" fill="none" stroke="#12A066" stroke-width="2"><path d="M3 7h10M17 7h4M3 17h4M11 17h10"/><circle cx="15" cy="7" r="2"/><circle cx="9" cy="17" r="2"/></svg>
      <div class="abs" style="left:214px;top:240px;height:116px;padding:0 44px;border-radius:58px;border:4px solid #A9B5AF;display:flex;align-items:center;gap:30px;font-size:60px;color:#0E8754">@ops agent<span style="color:#0E8754">x</span></div>
      <div class="abs" style="right:44px;top:236px;width:124px;height:124px;border-radius:50%;background:#7BD9AE;display:grid;place-items:center"><svg width="62" height="62" viewBox="0 0 24 24" fill="#fff"><path d="M3 11L21 3l-7 18-3-7z"/></svg></div>
    </div>
    <div class="abs" style="left:0;width:1790px;top:770px;text-align:center;font-size:52px;color:#A6AFAB">Know Your Intent checks every payment.</div>
  </div>
  <div class="lens"></div>
</div>

<div id="C" class="f"><div class="grid"></div>
  <div class="node" style="left:540px;top:-80px;width:640px;background:linear-gradient(100deg,#0F7A50 0%,#1BA56B 60%,#0B5236 100%);filter:blur(1.5px)"><div class="ring" style="border-color:#E6FFF3"><svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3"><path d="M5 12l5 5 9-10"/></svg></div>Freight quotes<small>0.03 USDC</small></div>
  <svg class="conn" style="left:500px;top:140px" width="120" height="210"><path d="M10 0 L10 120 Q10 195 70 195 L102 195"/><path d="M88 181 L104 195 L88 209"/></svg>
  <div class="node" style="left:610px;top:230px;width:720px;background:linear-gradient(100deg,#1B9E66 0%,#13784E 55%,#0A4A30 100%)"><div class="ring" style="background:#0A3A27;border-color:#3ECF8E"></div>Mandate check</div>
  <svg class="conn" style="left:640px;top:440px" width="230" height="230"><path d="M10 0 L10 140 Q10 165 35 165 L212 165"/><path d="M198 151 L214 165 L198 179"/></svg>
  <div class="node" style="left:860px;top:500px;width:760px;background:linear-gradient(100deg,#B8FFE0 0%,#5BE3A6 30%,#1E9E66 70%,#0C6A44 100%);color:#08321F"><div class="ring" style="background:#fff;border-color:#fff"><svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#0E8754" stroke-width="3"><path d="M5 12l5 5 9-10"/></svg></div>Amount<small style="color:#0B4A30">0.03 USDC, under $1</small></div>
  <svg class="conn" style="left:890px;top:710px;opacity:.55;filter:blur(1.5px)" width="230" height="200"><path d="M10 0 L10 150 Q10 175 35 175 L212 175"/></svg>
  <div class="node" style="left:1110px;top:780px;width:700px;background:linear-gradient(100deg,#2CC07F,#0E7A4E);filter:blur(2.5px);opacity:.75"><div class="ring" style="background:#fff;border-color:#fff"></div>Merchant</div>
</div>

<div id="D" class="f">
  <svg class="abs" style="left:-420px;top:470px;transform:rotate(-10deg);opacity:.62" width="1300" height="1254" viewBox="0 0 560 540" filter="url(#glow)"><g filter="url(#rimlight)"><use href="#mark"/></g></svg>
  <svg class="abs" style="left:1500px;top:-120px;transform:rotate(18deg);filter:blur(16px);opacity:.55" width="560" height="540" viewBox="0 0 560 540"><use href="#mark"/></svg>
  <h1>Held.</h1><h2>Before a cent <span>moved.</span></h2>
</div>
</body></html>"""
(HERE / "frames.html").write_text(HTML, encoding="utf8")
print("wrote frames.html")
