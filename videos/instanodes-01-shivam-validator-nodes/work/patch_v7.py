"""One-off: v7 (Rohit's v6 review). Run once on film/index.src.html.
1. Opening: the Antier house mark build from the Abstraxn film's first 3 s (navy field, a giant square pulls back with two
   ghost trails, the second square meets it corner to corner, the cyan circle fills the shared corner). Then the navy field
   breaks into tiles, the squares fly into the t of the v5 lockup, the circle becomes the i dot, and the lockup completes.
   The v5 tile cut takes it to camera.
2. Top bar like the Prashant film: logos on a white rounded plate top-left, the URL on its own white plate top-right."""
from pathlib import Path
p = Path("film/index.src.html"); s = p.read_text(encoding="utf8")
assert "v7 opening" not in s, "already patched"


def rep(a, b):
    global s
    assert a in s, a[:90]
    s = s.replace(a, b, 1)


def cut(a, b, new):
    global s
    i = s.index(a); j = s.index(b, i)
    s = s[:i] + new + s[j:]


# ---------- CSS ----------
rep("#idot{position:absolute;left:0;top:0;border-radius:50%;background:var(--ac);opacity:0}",
    """#idot{position:absolute;left:0;top:0;border-radius:50%;background:var(--ac);opacity:0}
/* v7 opening: the house mark (white squares, cyan circle) builds on the navy tile field */
.mk{position:absolute;left:0;top:0;width:0;height:0}
.mk .sq,.mk .gh{position:absolute;background:#fff}
.mk .qc{position:absolute;overflow:hidden}
.mk .qc i{position:absolute;border-radius:50%;background:var(--ac)}""")
rep("#scrim{left:0;top:0;width:900px;height:230px;background:radial-gradient(120% 100% at 0 0,rgba(255,255,255,.46),rgba(255,255,255,.3) 45%,rgba(255,255,255,0) 75%);opacity:0}",
    "#scrim{display:none}")
rep("#bar{left:52px;top:38px;", "#bar{left:44px;top:36px;background:#fff;border-radius:12px;padding:11px 20px;box-shadow:0 2px 10px rgba(2,36,70,.14);")
rep("#bar .a svg{height:62px;width:auto}#bar .d{width:1.5px;height:44px;background:rgba(2,36,70,.35)}#bar .t svg{height:28px;width:auto}",
    "#bar .a svg{height:46px;width:auto}#bar .d{width:1.5px;height:32px;background:rgba(2,36,70,.25)}#bar .t svg{height:21px;width:auto}")
rep("#bar{", "#bar{gap:18px !important;")
rep("#burl{right:56px;top:47px;color:#fff;font-size:24px;font-weight:500;letter-spacing:.01em;opacity:0}",
    "#burl{right:44px;top:36px;background:#fff;color:#022446;border-radius:12px;padding:14px 20px;font-size:21px;font-weight:600;letter-spacing:.01em;box-shadow:0 2px 10px rgba(2,36,70,.14);opacity:0}")

# ---------- DOM: the mark sits above the tiles ----------
rep("""  <i id="idot"></i>
  <div class="tiles"></div>
</div>""", """  <div class="tiles"></div>
  <div class="mk" id="imk"><div class="gh"></div><div class="gh"></div><div class="sq" id="sqA"></div><div class="sq" id="sqB"></div>
    <div class="qc" id="qA"><i></i></div><div class="qc" id="qB"><i></i></div></div>
  <i id="idot"></i>
</div>""")
rep("const intro = document.getElementById('intro'), lock = document.getElementById('lock'), idot = document.getElementById('idot');",
    """const intro = document.getElementById('intro'), lock = document.getElementById('lock'), idot = document.getElementById('idot');
const imk = document.getElementById('imk'), sqA = document.getElementById('sqA'), sqB = document.getElementById('sqB'), ghs = $$(imk, '.gh');
const qA = document.getElementById('qA'), qB = document.getElementById('qB');
const S = 120, MX = 960, MY = 540;""")
rep("  vis(intro, false);\n", """  vis(intro, false);
  [qA, qB].forEach((q, i) => { css(q, 'left', `${MX - (i ? 0 : S)}px`); css(q, 'top', `${MY - (i ? 0 : S)}px`); css(q, 'width', S + 'px'); css(q, 'height', S + 'px'); });
""")

# ---------- the opening ----------
cut("function renderIntro(t) {", "function renderEnd(t) {", r"""function renderIntro(t) {
  // v7 opening, on INTRO (3.6 s). 0-1.45 the house mark builds on navy; 1.45-2.0 the navy breaks into tiles and the mark
  // flies into the lockup; 1.85-2.8 the lockup completes; INTRO-.65 the tile cut takes it to camera.
  const cut0 = INTRO - .65, back = t >= INTRO - .3;
  const gm = eio(p(t, 2.3, 2.85)), sh = (1 - gm) * G.sh, dr = 1 + .015 * sio(p(t, 2.6, INTRO));
  tf(lock, `translate(-50%,-50%) translateX(${sh.toFixed(2)}px) scale(${dr.toFixed(4)})`);
  // the navy field is the tile grid: whole until 1.45, then it falls away from the mark outwards; it returns for the cut
  for (const o of iT) {
    const d = Math.hypot(o.x - MX, o.y - MY) / 1100, k0 = 1 - eo(p(t, 1.45 + d * .4, 1.75 + d * .4));
    const g = eo(p(t, cut0 + diag(o) * .22, cut0 + diag(o) * .22 + .16)), sOut = 1 - eio(p(t, INTRO - .3 + diag(o) * .14, INTRO - .3 + diag(o) * .14 + .16));
    tileK(o, t < cut0 ? k0 : back ? sOut : g);
  }
  // 1) a giant square pulls back with two ghost trails and lands top-left of centre (as the house opener)
  const z = k => 1 + 17 * (1 - eo5(k));
  [[ghs[0], .16, .35], [ghs[1], .08, .55], [sqA, 0, 1]].forEach(([el, lag, a]) => {
    const sz = z(p(t, lag, .8 + lag)) * S;
    if (el !== sqA || t < 1.5) box(el, MX - sz, MY - sz, sz, sz);
    op(el, el === sqA ? 1 : a * (1 - p(t, .8, 1.1)));
  });
  // 2) the second square meets it corner to corner
  const bk = eo5(p(t, .75, 1.1));
  if (t < 1.5) box(sqB, MX + (1 - bk) * S * 1.4, MY + (1 - bk) * S * 1.4, S, S);
  op(sqB, p(t, .75, .85));
  // 3) the circle grows from the shared corner, seen inside the squares (two quarters)
  const ck = eo(p(t, 1.05, 1.45)), R = S / 2 * ck;
  [[qA, S, S], [qB, 0, 0]].forEach(([q, cx, cy]) => { const i = $(q, 'i'); box(i, cx - R, cy - R, 2 * R, 2 * R); });
  // 4) the field turns white: the squares turn navy and fly into the t of the lockup; the circle leaves as the i dot
  const m = eio(p(t, 1.5, 2.0)), nav = p(t, 1.5, 1.72);
  const col = `rgb(${Math.round(lerp(255, 2, nav))},${Math.round(lerp(255, 36, nav))},${Math.round(lerp(255, 70, nav))})`;
  [sqA, sqB].forEach(e => css(e, 'background', col));
  if (t >= 1.5) {
    [[sqA, G.A, MX - S, MY - S], [sqB, G.B, MX, MY]].forEach(([e, R2, x0, y0]) =>
      box(e, lerp(x0, R2.left + sh, m), lerp(y0, R2.top, m), lerp(S, R2.width, m), lerp(S, R2.height, m)));
  }
  const landed = t >= 2.0;
  [sqA, sqB].forEach(e => op(e, landed ? 0 : 1)); G.sq.forEach(e => css(e, 'opacity', landed ? '1' : '0'));
  [qA, qB].forEach(q => op(q, t < 1.5 ? 1 : 0));
  { const D = G.D, cr = lerp(S / 2, D.width / 2, m), cx = lerp(MX, D.left + D.width / 2 + sh, m), cy = lerp(MY, D.top + D.height / 2, m) - Math.sin(Math.PI * m) * 70;
    box(idot, cx - cr, cy - cr, 2 * cr, 2 * cr); op(idot, t >= 1.5 && !landed ? 1 : 0); css(G.dotP, 'opacity', landed ? '1' : '0'); }
  // 5) the wordmark opens out from the t, the tagline rises, the divider grows and InstaNodes wipes on
  { const k = eio(p(t, 1.85, 2.35)), half = 560 * k; G.wrc.setAttribute('x', (540 - half).toFixed(1)); G.wrc.setAttribute('width', (2 * half).toFixed(1));
    css(G.word, 'opacity', k > 0 ? '1' : '0'); }
  G.tag.forEach((e, i) => { const q = eo(p(t, 2.1 + i * .01, 2.45 + i * .01)); css(e, 'opacity', q.toFixed(3)); css(e, 'transform', q < 1 ? `translateY(${((1 - q) * 18).toFixed(2)}px)` : 'none'); });
  tf($(lock, '.d'), `scaleY(${eo(p(t, 2.3, 2.6)).toFixed(3)})`);
  clipR($(lock, '.t'), eo(p(t, 2.4, 2.8)));
  vis(ifld, !back); vis(lock, !back); vis(imk, !back && t < 2.05);
}

""")
p.write_text(s, encoding="utf8")
print("patched")
