"""One-off: v8 (Rohit's v7 review). Run once on film/index.src.html.
1. End card = the centred navy card he picked (Antier with tagline | InstaNodes, "Infrastructure that never sleeps", a rule,
   "Learn more on our official website", www.instanodes.io), animated: the navy tiles cover the camera and stay as the field,
   then the lockup builds (Antier wipes on, the divider grows, InstaNodes wipes on), the lines rise, the rule draws.
2-3. Both logos the same size (equal width) in the end card, the opening lockup and the top bar."""
from pathlib import Path
p = Path("film/index.src.html"); s = p.read_text(encoding="utf8")
assert "v8 end card" not in s, "already patched"


def rep(a, b):
    global s
    assert a in s, a[:90]
    s = s.replace(a, b, 1)


def cut(a, b, new):
    global s
    i = s.index(a); j = s.index(b, i)
    s = s[:i] + new + s[j:]


# equal width: antier-full.svg is 1054 x 337, instanodes.svg 269 x 51 -> heights in that ratio give the same width
rep("#lock .a svg{height:250px;width:auto}", "#lock .a svg{height:198px;width:auto}")
rep("#lock .t svg{height:86px;width:auto}", "#lock .t svg{height:117.4px;width:auto}")     # both 619 px wide
rep("#bar .a svg{height:46px;width:auto}", "#bar .a svg{height:46px;width:auto}")
rep("#bar .t svg{height:21px;width:auto}", "#bar .t svg{height:27.3px;width:auto}")         # both 144 px wide

# ---------- end card ----------
cut("/* end card: white left", "#fade{", """/* v8 end card (Rohit picked the centred navy card): the tiles cover the camera and stay as the navy field */
#ecombo{position:absolute;left:50%;top:457px;display:flex;align-items:center;gap:72px;transform:translate(-50%,-50%)}
#ecombo .a svg{height:166px;width:auto}#ecombo .t svg{height:98.4px;width:auto}             /* both 519 px wide */
#ecombo .d{width:2px;height:150px;background:rgba(255,255,255,.4);transform-origin:50% 50%}
#etag{position:absolute;left:0;right:0;top:640px;text-align:center;color:#fff;font-size:34px;font-weight:500;opacity:0}
#erule{position:absolute;left:50%;top:731px;width:902px;height:1px;margin-left:-451px;background:rgba(255,255,255,.4);transform:scaleX(0)}
#econ{position:absolute;left:0;right:0;top:776px;text-align:center}
#econ b{display:block;color:#fff;font-size:42px;font-weight:600;margin-bottom:12px;opacity:0}
#econ div{color:#fff;font-size:36px;font-weight:500;opacity:0}
""")
cut('<div id="end" class="layer">', '<div id="fade"', """<div id="end" class="layer">
  <div class="tiles"></div>
  <div id="ecombo"><span class="a">{{ANTIER_FULL_WHITE}}</span><span class="d"></span><span class="t">{{IN_LOGO}}</span></div>
  <div id="etag">Infrastructure that never sleeps</div>
  <div id="erule"></div>
  <div id="econ"><b>Learn more on our official website</b><div>www.instanodes.io</div></div>
</div>
""")
rep("""const epan = document.getElementById('epan'), elogo = document.getElementById('elogo'), ea = document.getElementById('ea');
const ehl = $$(end, '#eh b'), esub = document.getElementById('esub'), eurl = document.getElementById('eurl'), elive = document.getElementById('elive');
const efld = $(end, '.fld'), ifld = $(intro, '.fld');""",
    """const ecombo = document.getElementById('ecombo'), etag = document.getElementById('etag'), erule = document.getElementById('erule');
const econ = [...document.getElementById('econ').children], ifld = $(intro, '.fld');""")
cut("function renderEnd(t) {", "// ---------- render ----------", r"""function renderEnd(t) {
  // v8 end card: 0-.46 the navy tiles cover the camera in the diagonal wave and stay as the field; .55 Antier wipes on
  // from the left and settles; .8 the divider grows; .95 InstaNodes wipes on; 1.3 the line rises; 1.5 the rule draws;
  // 1.7 the call to action and the URL rise; the last .7 s fade to black
  const e = t - endIn;
  for (const o of eT) tileK(o, eo(p(e, diag(o) * .26, diag(o) * .26 + .2)));
  const a = $(ecombo, '.a'), dv = $(ecombo, '.d'), lg = $(ecombo, '.t'), q = eo(p(e, .55, 1.1));
  op(ecombo, e > .5 ? 1 : 0);
  clipR(a, q); tf(a, `translateY(${((1 - eo(p(e, .55, 1.0))) * 14).toFixed(2)}px)`);
  tf(dv, `scaleY(${eo(p(e, .8, 1.1)).toFixed(3)})`);
  clipR(lg, eo(p(e, .95, 1.5)));
  tf(ecombo, `translate(-50%,-50%) scale(${(1 + .012 * sio(p(e, 1.1, 5.0))).toFixed(4)})`);
  rise(etag, t, endIn + 1.3, .6, 14);
  tf(erule, `scaleX(${sio(p(e, 1.5, 2.2)).toFixed(4)})`);
  econ.forEach((l, i) => rise(l, t, endIn + 1.7 + i * .15, .6, 14));
  op(fade, sio(p(t, END - .7, END)));
}

""")
p.write_text(s, encoding="utf8")
print("patched")
