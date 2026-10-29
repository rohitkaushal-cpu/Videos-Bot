"""One-off: v5 opener, end card and top bar (Rohit's v4 review). Run once on film/index.src.html."""
from pathlib import Path
p = Path("film/index.src.html"); s = p.read_text(encoding="utf8")
assert "v5 intro" not in s, "already patched"


def rep(a, b):
    global s
    assert a in s, a[:80]
    s = s.replace(a, b, 1)


def cut(a, b, new):
    """replace everything from marker a up to (not including) marker b"""
    global s
    i = s.index(a); j = s.index(b, i)
    s = s[:i] + new + s[j:]


# ---------- CSS ----------
cut("/* ---------- intro + end:", "#fade{", """/* ---------- v5 intro + end (Rohit, v4 review): a white field with the ORIGINAL colour logos (Antier always with its
   "Trust Empowering Intelligence" tagline). The Antier grid carries the film: a navy tile field condenses into the two
   squares of the mark, the circle rolls in to the i, and the same tiles cut to camera and back to the end card. ---------- */
#intro,#end{inset:0;visibility:hidden}
.fld{position:absolute;inset:0;background:#fff}
.tiles{position:absolute;inset:0}
.tiles i{position:absolute;width:120px;height:120px;background:var(--ab);transform-origin:50% 50%}
#lock{position:absolute;left:50%;top:50%;display:flex;align-items:center;gap:64px}
#lock .a svg{height:250px;width:auto}#lock .d{width:2px;height:150px;background:rgba(2,36,70,.22);transform-origin:50% 50%}
#lock .t svg{height:86px;width:auto}
#idot{position:absolute;left:0;top:0;border-radius:50%;background:var(--ac);opacity:0}
/* end card: white left with the statement and the link, a navy panel of the same tiles on the right with InstaNodes */
#epan{position:absolute;left:1200px;top:0;width:720px;height:1080px;opacity:0;
  background-image:linear-gradient(90deg,rgba(255,255,255,.07) 1px,transparent 1px),linear-gradient(rgba(255,255,255,.07) 1px,transparent 1px);
  background-size:120px 120px}
#elogo{position:absolute;left:1560px;top:540px}#elogo svg{width:470px;height:auto}
#elive{position:absolute;left:1200px;width:720px;top:650px;text-align:center;color:rgba(255,255,255,.72);font-size:24px;font-weight:500;letter-spacing:.01em;opacity:0}
#ea{position:absolute;left:150px;top:150px;opacity:0}#ea svg{height:118px;width:auto}
#eh{position:absolute;left:150px;top:400px;color:var(--ab);font-size:112px;font-weight:600;line-height:1.04;letter-spacing:-.025em}
#eh span{display:block;overflow:hidden;padding-bottom:6px}#eh span b{display:block;font-weight:600;white-space:nowrap}
#esub{position:absolute;left:152px;top:700px;color:#5A6577;font-size:30px;font-weight:500;opacity:0}
#eurl{position:absolute;left:150px;top:762px;display:flex;align-items:center;gap:18px;background:var(--ab);color:#fff;
  padding:22px 34px;border-radius:12px;font-size:36px;font-weight:600;letter-spacing:.005em;opacity:0}
#eurl svg{width:30px;height:30px}
""")
# top bar on camera: the original colour logos (Antier with tagline), a soft light scrim so navy reads on any frame
rep("#scrim{left:0;right:0;top:0;height:190px;background:linear-gradient(rgba(0,0,0,.42),rgba(0,0,0,0));opacity:0}",
    "#scrim{left:0;top:0;width:900px;height:230px;background:radial-gradient(120% 100% at 0 0,rgba(255,255,255,.78),rgba(255,255,255,.5) 45%,rgba(255,255,255,0) 75%);opacity:0}")
rep("#bar .a svg{height:30px;width:auto}#bar .d{width:1.5px;height:30px;background:rgba(255,255,255,.55)}#bar .t svg{height:30px;width:auto}",
    "#bar .a svg{height:62px;width:auto}#bar .d{width:1.5px;height:44px;background:rgba(2,36,70,.35)}#bar .t svg{height:28px;width:auto}")
rep("#bar{left:56px;top:44px;", "#bar{left:52px;top:38px;")

# ---------- DOM ----------
rep('<div id="bar" class="abs"><span class="a">{{ANTIER_WORD_WHITE}}</span><span class="d"></span><span class="t">{{IN_LOGO}}</span></div>',
    '<div id="bar" class="abs"><span class="a">{{ANTIER_FULL}}</span><span class="d"></span><span class="t">{{IN_DARK}}</span></div>')
cut('<div id="intro" class="layer">', '<div id="fade"', """<div id="intro" class="layer">
  <div class="fld"></div>
  <div id="lock"><span class="a">{{ANTIER_FULL}}</span><span class="d"></span><span class="t">{{IN_DARK}}</span></div>
  <i id="idot"></i>
  <div class="tiles"></div>
</div>
<div id="end" class="layer">
  <div class="fld"></div>
  <div class="tiles"></div>
  <div id="epan"></div>
  <div id="elogo">{{IN_LOGO}}</div>
  <div id="elive">Validator, RPC and dedicated nodes</div>
  <div id="ea">{{ANTIER_FULL}}</div>
  <div id="eh"><span><b>Infrastructure</b></span><span><b>that never sleeps.</b></span></div>
  <div id="esub">Learn more on our official website</div>
  <div id="eurl">www.instanodes.io<svg viewBox="0 0 24 24" fill="none"><path d="M5 12h13M13 6l6 6-6 6" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
</div>
""")

# ---------- refs ----------
cut("const intro = document.getElementById('intro'), iBands", "cards.forEach(o => stage.appendChild(o.el));", """const intro = document.getElementById('intro'), lock = document.getElementById('lock'), idot = document.getElementById('idot');
const end = document.getElementById('end'), fade = document.getElementById('fade');
const epan = document.getElementById('epan'), elogo = document.getElementById('elogo'), ea = document.getElementById('ea');
const ehl = $$(end, '#eh b'), esub = document.getElementById('esub'), eurl = document.getElementById('eurl'), elive = document.getElementById('elive');
const efld = $(end, '.fld'), ifld = $(intro, '.fld');
""")
rep("""const BW = 1920 / 4;
[...iBands, ...eBands].forEach((b, i) => { css(b, 'left', `${(i % 4) * BW - 1}px`); css(b, 'width', `${BW + 2}px`); });
""", """// the Antier grid: 16 x 9 tiles of 120 px fill the frame exactly
const TS = 120;
function tileSet(host) {
  const a = [];
  for (let r = 0; r < 9; r++) for (let c = 0; c < 16; c++) {
    const el = document.createElement('i'); el.style.left = c * TS + 'px'; el.style.top = r * TS + 'px'; host.appendChild(el);
    a.push({ el, c, r, x: c * TS + TS / 2, y: r * TS + TS / 2 });
  }
  return a;
}
const iT = tileSet($(intro, '.tiles')), eT = tileSet($(end, '.tiles'));
const tileK = (o, k) => { op(o.el, k > .001 ? 1 : 0); tf(o.el, `scale(${k.toFixed(4)})`); };
// the cut through the grid: tiles grow in a diagonal wave (top-left first), the field behind is swapped, they shrink away
const diag = o => (o.c + o.r) / 23;
""")

# ---------- layout: measure the lockup parts ----------
cut("  // lockup parts: the antier wordmark's first two paths", "}\nconst box = ", """  // lockup parts in antier-full.svg: paths 0-26 the tagline glyphs, 27 and 28 the two squares, 29 the cyan dot, 30 the wordmark
  vis(intro, true); tf(lock, 'translate(-50%,-50%)');
  const sv = $(lock, '.a svg'), ps = $$(lock, '.a svg path'), r = el => el.getBoundingClientRect();
  const la = r($(lock, '.a')), lw = r(lock);
  G = { A: r(ps[27]), B: r(ps[28]), D: r(ps[29]), tag: ps.slice(0, 27), word: ps[30], sq: [ps[27], ps[28]], dotP: ps[29],
        sh: (lw.left + lw.width / 2) - (la.left + la.width / 2) };
  // a clip rect on the wordmark so it can open out from the t (the path itself is never touched)
  const NS = 'http://www.w3.org/2000/svg', cp = document.createElementNS(NS, 'clipPath'), rc = document.createElementNS(NS, 'rect');
  cp.id = 'wclip'; rc.setAttribute('y', '-10'); rc.setAttribute('height', '400'); cp.appendChild(rc);
  let defs = sv.querySelector('defs'); if (!defs) { defs = document.createElementNS(NS, 'defs'); sv.prepend(defs); }
  defs.appendChild(cp); G.word.setAttribute('clip-path', 'url(#wclip)'); G.wrc = rc;
  vis(intro, false);
""")
rep("const S = 120, MX = 960, MY = 540;\n", "")

# ---------- intro + end renderers ----------
cut("function renderIntro(t) {", "// ---------- render ----------", r"""function renderIntro(t) {
  // lockup: antier alone at the centre, then it glides left as the divider grows and InstaNodes wipes on; a slow drift after
  const gm = eio(p(t, 1.7, 2.3)), sh = (1 - gm) * G.sh, dr = 1 + .018 * sio(p(t, 2.0, 3.0));
  tf(lock, `translate(-50%,-50%) translateX(${sh.toFixed(2)}px) scale(${dr.toFixed(4)})`);
  // 1) the navy grid fills the frame; it falls away from the centre, all but two tiles that meet corner to corner (the mark)
  const seeds = [iT[3 * 16 + 7], iT[4 * 16 + 8]], cut0 = 2.5, back = t >= 2.96;
  for (const o of iT) {
    if (seeds.includes(o) && t < 1.1) continue;
    const d = Math.hypot(o.x - 960, o.y - 480) / 1100, k0 = 1 - eo(p(t, .08 + d * .42, .4 + d * .42));
    const g = eo(p(t, cut0 + diag(o) * .26, cut0 + diag(o) * .26 + .2)), sOut = 1 - eio(p(t, 2.96 + diag(o) * .24, 2.96 + diag(o) * .24 + .2));
    tileK(o, t < cut0 ? k0 : back ? sOut : g);
  }
  // 2) the two seed tiles condense into the squares of the antier t (exact path positions); the real paths take over
  const m = eio(p(t, .55, 1.1));
  seeds.forEach((o, i) => {
    if (t >= 1.1) return;
    const R = i ? G.B : G.A, cx = R.left + R.width / 2 + sh, cy = R.top + R.height / 2;
    const x = lerp(o.x, cx, m) - o.x, y = lerp(o.y, cy, m) - o.y, k = lerp(1, R.width / TS, m);
    op(o.el, 1); tf(o.el, `translate(${x.toFixed(2)}px, ${y.toFixed(2)}px) scale(${k.toFixed(4)})`);
  });
  G.sq.forEach(e => css(e, 'opacity', t >= 1.1 ? '1' : '0'));
  // 3) the circle (intelligence) rolls in from outside the grid and settles as the dot of the i
  { const D = G.D, a = eo5(p(t, .85, 1.45)), cx = lerp(2050, D.left + D.width / 2 + sh, a), cy = D.top + D.height / 2;
    const sq = Math.sin(Math.PI * p(t, 1.38, 1.62)) * .1, w = D.width * (1 + sq), h = D.height * (1 - sq), land = t >= 1.62;
    box(idot, cx - w / 2, cy - h / 2 + (D.height - h) / 2, w, h); op(idot, t > .85 && !land ? 1 : 0); css(G.dotP, 'opacity', land ? '1' : '0'); }
  // 4) the wordmark opens out from the t; the tagline rises glyph by glyph
  { const k = eio(p(t, 1.05, 1.65)), half = 560 * k; G.wrc.setAttribute('x', (540 - half).toFixed(1)); G.wrc.setAttribute('width', (2 * half).toFixed(1));
    css(G.word, 'opacity', k > 0 ? '1' : '0'); }
  G.tag.forEach((e, i) => { const q = eo(p(t, 1.45 + i * .014, 1.85 + i * .014)); css(e, 'opacity', q.toFixed(3)); css(e, 'transform', q < 1 ? `translateY(${((1 - q) * 18).toFixed(2)}px)` : 'none'); });
  tf($(lock, '.d'), `scaleY(${eo(p(t, 1.8, 2.2)).toFixed(3)})`);
  clipR($(lock, '.t'), eo(p(t, 1.95, 2.45)));
  // 5) the cut: the white field and the lockup leave once every tile has covered them
  vis(ifld, !back); vis(lock, !back);
}

function renderEnd(t) {
  const e = t - endIn, white = e >= .48;
  // the tiles cover the camera in the diagonal wave; behind them the white field arrives; the left 10 columns fall away,
  // the right 6 stay as the navy panel
  for (const o of eT) {
    const g = eo(p(e, diag(o) * .26, diag(o) * .26 + .2));
    const s = o.c < 10 ? 1 - eio(p(e, .5 + (o.c + o.r) / 18 * .3, .72 + (o.c + o.r) / 18 * .3)) : 1;
    tileK(o, white ? s : g);
  }
  vis(efld, white);
  op(epan, eo(p(e, .9, 1.6)));
  // InstaNodes (official, white wordmark) wipes on in the panel; the line under it
  op(elogo, white ? 1 : 0); tf(elogo, 'translate(-50%,-50%)'); clipR(elogo, eo(p(e, .95, 1.5)));
  rise(elive, t, endIn + 1.55, .6, 10);
  // left: Antier (with tagline), the statement rises line by line out of its mask, then the link
  rise(ea, t, endIn + .85, .6, 16);
  ehl.forEach((l, i) => { const q = eo5(p(e, 1.0 + i * .12, 1.7 + i * .12)); tf(l, `translateY(${((1 - q) * 110).toFixed(2)}%)`); });
  rise(esub, t, endIn + 1.45, .6, 12);
  { const q = eo(p(e, 1.6, 2.15)); op(eurl, q > 0 ? 1 : 0); clipR(eurl, q, 12); tf($(eurl, 'svg'), `translateX(${(Math.sin(Math.PI * p(e, 2.3, 2.9)) * 6).toFixed(2)}px)`); }
  op(fade, sio(p(t, END - .7, END)));
}

""")
p.write_text(s, encoding="utf8")
print("patched")
