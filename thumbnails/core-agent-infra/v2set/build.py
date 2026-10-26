"""Agentic Payment Infrastructure, round 2: Abstraxn mark elements behind the speaker.

Layer order per version: ground -> mark elements -> speaker cutout -> (preview only) lockup + headline.
Writes vN.html (full preview) and bgN.html (plate without lockup/headline, for Figma).
"""
import re, pathlib

HERE = pathlib.Path(__file__).parent
SRC = (HERE.parent / "abx-mark.svg").read_text()
D = re.findall(r'<path d="([^"]+)"', SRC)
FACET, FACET_R, TILES = D[0], D[1], D[3]  # main facet, right sub-facet, tile fan

def mark(x, y, s, a="#0C9EDA", b="#3DB4E8", t="#0C9EDA", op=1.0, facet=True, tiles=True, extra=""):
    """The Abstraxn mark drawn from its own geometry, recoloured. s = px per mark unit."""
    parts = []
    if facet:
        parts.append(f'<path d="{FACET}" fill="{a}"/><path d="{FACET_R}" fill="{b}"/>')
    if tiles:
        parts.append(f'<path d="{TILES}" fill="{t}"/>')
    return (f'<svg style="position:absolute;left:{x}px;top:{y}px;opacity:{op};{extra}" '
            f'width="{19.5*s}" height="{19*s}" viewBox="-0.5 -0.5 19.5 19">{"".join(parts)}</svg>')

def person(scale=0.6, left=-40, top=-100, shadow="none"):
    w, h = 3000*scale, 1440*scale
    return (f'<img src="person-clean.png" style="position:absolute;left:{left}px;top:{top}px;'
            f'width:{w}px;height:{h}px;filter:{shadow}">')

def room(scale=0.6, left=-40, top=-100, filt="none"):
    w, h = 3000*scale, 1440*scale
    return (f'<img src="../photo.png" style="position:absolute;left:{left}px;top:{top}px;'
            f'width:{w}px;height:{h}px;filter:{filt}">')

HEAD = """<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Inter;font-weight:800;src:url('file:///C:/Users/Rohit-ATR456/AppData/Local/Microsoft/Windows/Fonts/Inter-ExtraBold.otf')}
@font-face{font-family:Inter;font-weight:700;src:url('file:///C:/Users/Rohit-ATR456/AppData/Local/Microsoft/Windows/Fonts/Inter-Bold.otf')}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1280px;height:720px;overflow:hidden;position:relative;font-family:Inter;background:%(bg)s}
.lock{position:absolute;left:64px;top:50px;display:flex;align-items:center;gap:27px;z-index:9}
.lock .a{height:47px} .lock .div{width:2px;height:45px;background:%(div)s;opacity:.45} .lock .b{height:50px}
h1{position:absolute;left:62px;top:190px;font-weight:700;font-size:76px;line-height:84px;letter-spacing:-0.025em;color:%(c1)s;z-index:9}
h1 .acc{color:%(c2)s}
</style></head><body>"""

LOCK = '<div class="lock"><img class="a" src="../antier-%(lk)s.svg"><div class="div"></div><img class="b" src="../abx-%(lk)s.svg"></div>'
H1 = '<h1>The Agentic<br><span class="acc">Payment<br>Infrastructure</span><br>in Abstraxn</h1>'

NAVY, BLUE, LIGHT = "#0A1628", "#0C9EDA", "#F4F6FA"
P = dict(scale=0.6, left=-40, top=-100)

V = {}

# V8 Wall mark: the real room, graded; the mark sits on the wall behind him like signage.
V[8] = dict(bg=NAVY, c1="#FFFFFF", c2=BLUE, div="#fff", lk="white", layers=[
    room(**P),
    '<div style="position:absolute;inset:0;background:linear-gradient(90deg,#0A1628 0%,#0A1628 34%,rgba(10,22,40,.88) 46%,rgba(10,22,40,0) 64%)"></div>',
    mark(520, -150, 60, a="#0C9EDA", b="#0A7FC0", tiles=False, extra="mix-blend-mode:multiply"),
    person(**P),
    '<div style="position:absolute;inset:0;background:linear-gradient(0deg,rgba(10,22,40,.55) 0%,rgba(0,0,0,0) 26%)"></div>',
])

# V9 Navy studio: no room; a giant blue facet behind him, tile fan under the headline.
V[9] = dict(bg=NAVY, c1="#FFFFFF", c2=BLUE, div="#fff", lk="white", layers=[
    mark(520, -150, 60, a="#0C9EDA", b="#3DB4E8", t="#0C9EDA", tiles=False),
    mark(-140, 230, 44, facet=False, t="#1B3D6E", op=1),
    person(**P, shadow="drop-shadow(-18px 0 40px rgba(0,0,0,.35))"),
])

# V10 Antier-blue ground: navy facet behind him, white tiles.
V[10] = dict(bg=BLUE, c1="#FFFFFF", c2=NAVY, div="#fff", lk="white", layers=[
    mark(520, -150, 60, a=NAVY, b="#14294A", tiles=False),
    mark(-140, 230, 44, facet=False, t="#FFFFFF", op=.22),
    person(**P, shadow="drop-shadow(-18px 0 40px rgba(10,22,40,.35))"),
])

# V11 Abstraxn brand colours: green-black ground, the mark in its own greens.
V[11] = dict(bg="#0B1D16", c1="#FFFFFF", c2="#72E3AD", div="#fff", lk="white", layers=[
    mark(520, -150, 60, a="#3ECF8E", b="#68F4B5", tiles=False),
    mark(-140, 230, 44, facet=False, t="#1F4434", op=1),
    person(**P, shadow="drop-shadow(-18px 0 40px rgba(0,0,0,.4))"),
])

# V12 Light: pale ground, navy facet behind him, blue tile fan.
V[12] = dict(bg=LIGHT, c1=NAVY, c2=BLUE, div=NAVY, lk="navy", layers=[
    mark(520, -150, 60, a=NAVY, b="#1C3156", tiles=False),
    mark(-140, 230, 44, facet=False, t="#CFE0F5", op=1),
    person(**P, shadow="drop-shadow(-18px 0 36px rgba(10,22,40,.22))"),
])

# ---- V9 family (Rohit picked V9) ----
SH = "drop-shadow(-18px 0 40px rgba(0,0,0,.35))"
# V13 Close-up: bigger speaker, same facet.
V[13] = dict(bg=NAVY, c1="#FFFFFF", c2=BLUE, div="#fff", lk="white", layers=[
    mark(560, -150, 60, a=BLUE, b="#3DB4E8", tiles=False),
    mark(-140, 230, 44, facet=False, t="#1B3D6E"),
    person(scale=0.78, left=-330, top=-200, shadow=SH),
])
# V14 Deeper facet: two-tone with the darker sub-facet, stronger tile fan, ground lifts slightly to the right.
V[14] = dict(bg="linear-gradient(90deg,#0A1628 0%,#0A1628 45%,#0E2142 100%)", c1="#FFFFFF", c2=BLUE, div="#fff", lk="white", layers=[
    mark(520, -150, 60, a=BLUE, b="#0A6FAE", tiles=False),
    mark(-175, 30, 70, facet=False, t="#0C9EDA", op=.45),
    person(**P, shadow=SH),
])
# V15 Type hierarchy: "Payment Infrastructure" big.
V[15] = dict(bg=NAVY, c1="#FFFFFF", c2=BLUE, div="#fff", lk="white", layers=V[9]["layers"],
    css=".s{position:absolute;left:64px;font-weight:700;font-size:46px;letter-spacing:-.02em;color:#fff;z-index:9;line-height:1}"
        ".k{position:absolute;left:58px;font-weight:800;font-size:94px;line-height:96px;letter-spacing:-.04em;color:#0C9EDA;z-index:9}",
    h1='<div class="s" style="top:206px">The Agentic</div><div class="k" style="top:262px">Payment<br>Infrastructure</div><div class="s" style="top:470px">in Abstraxn</div>')
# V16 White sub-facet: blue main facet, white right facet behind him.
V[16] = dict(bg=NAVY, c1="#FFFFFF", c2=BLUE, div="#fff", lk="white", layers=[
    mark(520, -150, 60, a=BLUE, b="#EAF3FB", tiles=False),
    mark(-140, 230, 44, facet=False, t="#1B3D6E"),
    person(**P, shadow=SH),
])

for n, v in V.items():
    body = "".join(v["layers"])
    head = HEAD % v + "<style>" + v.get("css", "") + "</style>"
    (HERE / f"v{n}.html").write_text(head + body + (LOCK % v) + v.get("h1", H1) + "</body></html>", encoding="utf-8")
    (HERE / f"bg{n}.html").write_text(head + body + "</body></html>", encoding="utf-8")
print("wrote", sorted(V))
