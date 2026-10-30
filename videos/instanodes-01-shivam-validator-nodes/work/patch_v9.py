"""One-off: v9 (Rohit's v8 review: "why you add the blue box in the animation, the box animation looks cheap").
No tiles anywhere:
  - opening 1.45-2.0 s: the navy gives way to white through a circle that grows from the mark's own circle
  - opening to camera: the lockup dissolves to Shivam with a slight push (no tile cut)
  - end card: the camera dips to navy, then the lockup builds as in v8
Also the top-bar Antier logo is 15% larger so it sits level with InstaNodes ("antier top logo little bit small")."""
from pathlib import Path
p = Path("film/index.src.html"); s = p.read_text(encoding="utf8")
assert "v9 no tiles" not in s, "already patched"


def rep(a, b):
    global s
    assert a in s, a[:90]
    s = s.replace(a, b, 1)


rep(".fld{position:absolute;inset:0;background:#fff}",
    ".fld{position:absolute;inset:0;background:#fff}\n/* v9 no tiles: plain navy fields; the white arrives through a growing circle */\n.nav{position:absolute;inset:0;background:var(--ab)}")
rep("""<div id="intro" class="layer">
  <div class="fld"></div>""", """<div id="intro" class="layer">
  <div class="nav"></div>
  <div class="fld"></div>""")
rep("""<div id="end" class="layer">
  <div class="tiles"></div>""", """<div id="end" class="layer">
  <div class="nav" id="enav"></div>""")
rep("const econ = [...document.getElementById('econ').children], ifld = $(intro, '.fld');",
    "const econ = [...document.getElementById('econ').children], ifld = $(intro, '.fld'), inav = $(intro, '.nav'), enav = document.getElementById('enav');")
rep("#bar .a svg{height:46px;width:auto}", "#bar .a svg{height:53px;width:auto}")

# ---------- opening ----------
rep("""  // v7 opening, on INTRO (3.6 s). 0-1.45 the house mark builds on navy; 1.45-2.0 the navy breaks into tiles and the mark
  // flies into the lockup; 1.85-2.8 the lockup completes; INTRO-.65 the tile cut takes it to camera.
  const cut0 = INTRO - .65, back = t >= INTRO - .3;""",
    """  // v9 opening, on INTRO (3.6 s). 0-1.45 the house mark builds on navy; 1.45-1.95 white grows out of the mark's circle
  // while the mark flies into the lockup; 1.85-2.8 the lockup completes; INTRO-.55 the lockup dissolves to camera.
  const dis = sio(p(t, INTRO - .55, INTRO - .05)), back = t >= INTRO - .05;""")
rep("""  const gm = eio(p(t, 2.3, 2.85)), sh = (1 - gm) * G.sh, dr = 1 + .015 * sio(p(t, 2.6, INTRO));
  tf(lock, `translate(-50%,-50%) translateX(${sh.toFixed(2)}px) scale(${dr.toFixed(4)})`);""",
    """  const gm = eio(p(t, 2.3, 2.85)), sh = (1 - gm) * G.sh, dr = 1 + .035 * dis;
  tf(lock, `translate(-50%,-50%) translateX(${sh.toFixed(2)}px) scale(${dr.toFixed(4)})`);
  // the white field arrives through a circle centred on the mark's circle (the shared corner of the two squares)
  css(ifld, 'clipPath', `circle(${(1150 * eio(p(t, 1.45, 1.95))).toFixed(1)}px at ${MX}px ${MY}px)`);
  op(ifld, 1 - dis); op(lock, 1 - dis); op(inav, t < 1.95 ? 1 : 0);""")
i = s.index("  // the navy field is the tile grid: whole until 1.45"); j = s.index("  // 1) a giant square pulls back", i)
s = s[:i] + s[j:]
rep("vis(ifld, !back); vis(lock, !back); vis(imk, !back && t < 2.05);", "vis(ifld, !back); vis(lock, !back); vis(imk, t < 2.05);")

# ---------- end card: dip to navy ----------
rep("  for (const o of eT) tileK(o, eo(p(e, diag(o) * .26, diag(o) * .26 + .2)));", "  op(enav, sio(p(e, 0, .45)));                            // the camera dips to navy (no tiles)")
p.write_text(s, encoding="utf8")
print("patched")
