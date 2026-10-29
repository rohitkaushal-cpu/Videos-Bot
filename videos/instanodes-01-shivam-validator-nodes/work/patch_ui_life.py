"""One-off: add the v4 'UI life' layer to film/index.src.html (cursor, ripples, rings, live dots, focus push)."""
from pathlib import Path

p = Path("film/index.src.html"); s = p.read_text(encoding="utf8")
assert "planLife" not in s, "already patched"

CSS = """
/* v4 UI life (Rohit: "the UI looks static while Shivam talks about it"): a cursor that does what he says, click ripples,
   a focus ring on what he names, live status dots, and a slow push toward the focus inside the card */
.cur{position:absolute;left:0;top:0;width:40px;height:40px;z-index:30;opacity:0;filter:drop-shadow(0 4px 8px rgba(13,13,16,.28))}
.cur svg{width:40px;height:40px}
.rip{position:absolute;left:0;top:0;width:76px;height:76px;margin:-38px 0 0 -38px;border-radius:50%;border:3px solid var(--vio);background:rgba(140,46,255,.10);opacity:0;z-index:29}
.ring{position:absolute;left:0;top:0;border:3px solid var(--vio);border-radius:16px;opacity:0;z-index:28;box-shadow:0 0 0 7px rgba(140,46,255,.12)}
.live{display:inline-block;width:9px;height:9px;border-radius:50%;background:currentColor;margin-right:9px;vertical-align:1px}
"""
i = s.rfind("</style></head>")
s = s[:i] + CSS + s[i:]

for a, b in [
    ("'<span class=\"badge ok\">Running</span>'", "'<span class=\"badge ok\"><i class=\"live\"></i>Running</span>'"),
    ("'<span class=\"badge ok\">Online</span>'", "'<span class=\"badge ok\"><i class=\"live\"></i>Online</span>'"),
    ("'<span class=\"badge vio\" data-ok>Live</span>'", "'<span class=\"badge vio\" data-ok><i class=\"live\"></i>Live</span>'"),
    ('<span class="cp">Copy</span>', '<span class="cp" id="cpb">Copy</span>'),
]:
    assert a in s, a; s = s.replace(a, b)

A = "const pcTtl = $(pc, '.ttl');"
assert A in s
s = s.replace(A, """const pcTtl = $(pc, '.ttl'), win = $(pc, '.win');
const CUR_SVG = '<svg viewBox="0 0 24 24"><path d="M4 2.5l15.5 9.2-6.9 1.4 4 7.1-2.9 1.6-4-7.1-4.7 5.3z" fill="#0D0D10" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
const cur = mk(CUR_SVG, 'cur', win), rip = mk('', 'rip', win), ring = mk('', 'ring', win);
const SC = .86585;""")

LIFE = r"""// ---------- UI life: where the cursor goes, what gets a ring, where the card pushes in (all on his words) ----------
function relBox(el) {
  const w = win.getBoundingClientRect(), r = el.getBoundingClientRect(), k = w.width / 820;
  return { x: (r.left - w.left) / k, y: (r.top - w.top) / k, w: r.width / k, h: r.height / k,
           cx: (r.left - w.left + r.width / 2) / k, cy: (r.top - w.top + r.height / 2) / k };
}
function planLife() {
  for (const o of scenes) {
    const c = o.u.cues, q = sel => $(o.el, sel);
    const at = (sel, dx = .52, dy = .58) => { const b = relBox(q(sel)); return [b.x + b.w * dx, b.y + b.h * dy]; };
    const park = [700, 1040];
    o.way = []; o.clicks = []; o.rings = []; o.foc = [];
    if (o.u.id === 'oneclick') {
      const segs = $$(o.el, '#seg > div'), sb = relBox(segs[2]);
      const eth = at('.nt[data-n="ETH"]'), six = [sb.cx, sb.cy + 4], cta = at('#cta', .5, .6);
      o.way = [[o.u.in + .6, park], [c.pick + .05, eth], [c.period + .05, six], [c.checkout - .05, cta]];
      o.clicks = [[c.pick + .1, eth], [c.period + .1, six], [c.checkout, cta]];
      o.foc = [[o.u.in, relBox(q('.net'))], [c.period - .6, relBox(q('#seg'))], [c.checkout - .8, relBox(q('#cta'))]];
    } else if (o.u.id === 'provision') {
      const cp = at('#cpb', .5, .6);
      o.way = [[o.u.in + .3, park], [c.url + 1.55, cp]];
      o.clicks = [[c.url + 1.65, cp]];
      o.rings = [[c.provisions - .1, c.url - .2, relBox($$(o.el, '.stp')[1])], [c.url - .1, c.url + 2.6, relBox(q('#url1'))]];
      o.foc = [[o.u.in, relBox(q('.steps'))], [c.url - .5, relBox(q('#url1'))]];
    } else if (o.u.id === 'boundary') {
      const us = $$(o.el, '#zus .zi');
      o.rings = [[c.run - .1, c.monitor - .15, relBox(us[0])], [c.monitor - .1, o.u.out, relBox(us[1])]];
      o.foc = [[o.u.in, relBox(q('.zone.you'))], [c.run - .5, relBox(q('#zus'))]];
    } else if (o.u.id === 'rules') {
      const mn = at('th[data-c="min"]', .5, .5), wt = at('th[data-c="wait"]', .5, .5), sh = at('#shown', .3, .55);
      o.way = [[o.u.in + .6, park], [c.min - .05, mn], [c.wait - .05, wt], [c.show + .25, sh]];
      o.foc = [[o.u.in, relBox(q('.tbl'))], [c.show - .3, relBox(q('#shown'))]];
    } else if (o.u.id === 'x402') {
      const ls = $$(o.el, '.lg2'), ats = [c.agents, c.pay, c.crypto, c.x402 - .2];
      o.rings = ats.map((a, i) => [a + .05, i < 3 ? ats[i + 1] : o.u.out, relBox(ls[i])]);
      o.foc = [[o.u.in, relBox(q('.flow'))], [c.agents, relBox(q('.log'))]];
    }
  }
}
function life(o, t) {
  // cursor: glides to each target and arrives on his word (0.6 s cubic move), presses on the click
  if (o.way.length) {
    let i = 0; while (i + 1 < o.way.length && t >= o.way[i + 1][0] - .6) i++;
    const a = o.way[i], b = o.way[Math.min(i + 1, o.way.length - 1)];
    const m = i + 1 < o.way.length ? eio(p(t, b[0] - .6, b[0])) : 0;
    const x = lerp(a[1][0], b[1][0], m), y = lerp(a[1][1], b[1][1], m);
    let press = 1; for (const [ct] of o.clicks) press = Math.min(press, 1 - .14 * Math.sin(Math.PI * p(t, ct - .05, ct + .15)));
    op(cur, eo(p(t, o.way[0][0] - .3, o.way[0][0] + .2)) * (1 - p(t, o.u.out - .35, o.u.out - .05)));
    tf(cur, `translate(${(x - 6).toFixed(1)}px, ${(y - 4).toFixed(1)}px) scale(${press.toFixed(3)})`);
  } else op(cur, 0);
  // click ripple
  let rk = -1, rp = null; for (const [ct, pt] of o.clicks) { const k = p(t, ct, ct + .5); if (k > 0 && k < 1) { rk = k; rp = pt; } }
  if (rp) { op(rip, .9 * (1 - rk)); tf(rip, `translate(${rp[0].toFixed(1)}px, ${rp[1].toFixed(1)}px) scale(${(.3 + 1.3 * eo(rk)).toFixed(3)})`); } else op(rip, 0);
  // focus ring on what he names
  let rg = null; for (const r of o.rings) if (t >= r[0] && t < r[1]) rg = r;
  if (rg) {
    const b = rg[2], a = eo(p(t, rg[0], rg[0] + .35)), z = p(t, rg[1] - .25, rg[1]);
    op(ring, a * (1 - z)); css(ring, 'left', `${(b.x - 8).toFixed(1)}px`); css(ring, 'top', `${(b.y - 6).toFixed(1)}px`);
    css(ring, 'width', `${(b.w + 16).toFixed(1)}px`); css(ring, 'height', `${(b.h + 12).toFixed(1)}px`);
    tf(ring, `scale(${(1.04 - .04 * a).toFixed(4)})`);
  } else op(ring, 0);
  // the card pushes in toward the focus (up to 6%) keeping the focus fixed on screen; scaling up never shows an edge
  let fi = 0; while (fi + 1 < o.foc.length && t >= o.foc[fi + 1][0]) fi++;
  const fa = o.foc[Math.max(0, fi - 1)][1], fb = o.foc[fi][1], fm = fi === 0 ? 1 : sio(p(t, o.foc[fi][0], o.foc[fi][0] + 1.2));
  const fx = lerp(fa.cx, fb.cx, fm), fy = lerp(fa.cy, fb.cy, fm);
  const z = 1 + .06 * sio(p(t, o.u.in + .8, o.u.in + 5));
  tf(win, `translate(${(fx * SC * (1 - z)).toFixed(2)}px, ${(fy * SC * (1 - z)).toFixed(2)}px) scale(${(SC * z).toFixed(5)})`);
  // live dots breathe, the copy button confirms
  $$(o.el, '.live').forEach((d, i) => op(d, .45 + .55 * (.5 + .5 * Math.sin(t * 4.2 + i))));
  const cp = $(o.el, '#cpb');
  if (cp) { const done = o.clicks.length && t > o.clicks[0][0] + .1; txt(cp, done ? 'Copied' : 'Copy'); css(cp, 'background', done ? '#F3ECFF' : 'transparent'); }
}

"""
A = "// ---------- scene state: every change lands on his word ----------"
assert A in s; s = s.replace(A, LIFE + A)

A = """      R[o.u.id](o, t, o.u.cues);
    }
  }"""
assert A in s; s = s.replace(A, """      R[o.u.id](o, t, o.u.cues);
      life(o, t);
    }
  }""")

A = "  const sc = scenes.find(s => s.u.id === 'oneclick');"
assert A in s; s = s.replace(A, "  planLife();\n" + A, 1)
p.write_text(s, encoding="utf8")
print("patched")
