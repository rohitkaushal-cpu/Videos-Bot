// ---------- scene state (each change lands on his word) ----------
function stepState(stp, t, at, last) {
  const ck = $(stp, '.ck'), pu = $(stp, '.pu'), ok = $(stp, '[data-ok]'), fill = $(stp, '.fill');
  const act = p(t, at - .5, at - .1), done = eo5(p(t, at + .1, at + .55));
  op(stp, .42 + .58 * Math.max(act, done));
  tf(ck, `scale(${done.toFixed(3)})`);
  op(pu, act * (1 - done) * (.5 + .5 * Math.sin((t - at) * 9)));
  if (ok) { op(ok, eo(p(t, at + .3, at + .8))); tf(ok, `translateX(${((1 - eo(p(t, at + .3, at + .8))) * 12).toFixed(2)}px)`); }
  if (fill && !last) css(fill, 'height', `calc((100% - 46px) * ${eo(p(t, at + .4, at + 1.4)).toFixed(4)})`);
}
const press = (el, t, at) => tf(el, `scale(${(1 - .05 * Math.sin(Math.PI * p(t, at, at + .35))).toFixed(4)})`);
const R = {
  oneclick(o, t, c) {
    // the network tile is picked as he says "pick the network": Ethereum lights up, the summary fills in
    const pk = eo5(p(t, c.pick + .15, c.pick + .6));
    $$(o.el, '.nt').forEach(n => {
      const on = n.dataset.n === 'ETH';
      css(n, 'borderColor', on && pk > .5 ? '#8C2EFF' : 'rgba(13,13,16,.1)');
      css(n, 'background', on && pk > .5 ? '#FBF8FF' : '#fff');
      if (on) { tf($(n, '.ck3'), `scale(${pk.toFixed(3)})`); press(n, t, c.pick + .1); }
      else op(n, 1 - .35 * pk);
    });
    txt($(o.el, '#snet'), pk > .5 ? 'Ethereum' : 'Choose a network');
    // the period knob slides to 6 months on "time period"
    const seg = $(o.el, '#seg'), knob = $(seg, '.knob'), labs = $$(seg, 'div'), X = o.segX;
    const kq = eio(p(t, c.period + .1, c.period + .6));
    op(knob, eo(p(t, c.period - .1, c.period + .3)));
    css(knob, 'left', '0px'); css(knob, 'width', X[2][1] + 'px'); tf(knob, `translateX(${(X[0][0] + (X[2][0] - X[0][0]) * kq).toFixed(1)}px)`);
    labs.forEach((l, i) => css(l, 'color', i === 2 && kq > .5 ? '#0D0D10' : '#76767E'));
    txt($(o.el, '#sper'), kq > .5 ? '6 months' : 'Choose a period');
    // checkout: the button presses as he says it
    const cta = $(o.el, '#cta'); press(cta, t, c.checkout);
    txt(cta, t > c.checkout + .3 ? 'Processing…' : 'Proceed to checkout');
    css(cta, 'background', t > c.checkout + .3 ? '#6E1FD6' : '#8C2EFF');
  },
  provision(o, t, c) {
    const stps = $$(o.el, '.stp'), at = [o.u.in + 1.3, c.provisions, c.url];
    stps.forEach((s, i) => stepState(s, t, at[i], i === stps.length - 1));
    // the clock runs from the order to the URL (illustrative time, inside the promised 10 minutes)
    const k = eio(p(t, o.u.in + 1.3, c.url)), secs = Math.round(k * 446);       // lands on 07:26
    txt($(o.el, '#clock'), `${String(Math.floor(secs / 60)).padStart(2, '0')}:${String(secs % 60).padStart(2, '0')}`);
    css($(o.el, '#cbar'), 'width', (k * 74.3).toFixed(2) + '%');               // 7:26 of 10:00
    // the dedicated URL types itself out when he says it
    const u = 'https://eth-validator-7f3a.instanodes.io', n = Math.round(u.length * eo(p(t, c.url + .1, c.url + 1.3)));
    txt($(o.el, '#urlt'), u.slice(0, n) + (n < u.length && n > 0 ? '▍' : ''));
    css($(o.el, '#url1'), 'borderColor', n === u.length ? '#8C2EFF' : 'rgba(13,13,16,.1)');
  },
  boundary(o, t, c) {
    const you = $$(o.el, '#zyou .zi'), us = $$(o.el, '#zus .zi');
    [c.keys, c.sign, c.stake].forEach((a, i) => rise(you[i], t, a - .1, .6, 14));
    [c.run, c.monitor, c.monitor + .9].forEach((a, i) => rise(us[i], t, a - .1, .6, 14));
    op($(o.el, '#bnd'), eo(p(t, o.u.in + 1.2, o.u.in + 2.2)));
    css($(o.el, '#zyou'), 'boxShadow', t < c.run ? '0 0 0 4px rgba(13,13,16,.06)' : 'none');
  },
  rules(o, t, c) {
    const kn = $(o.el, '#knote'); press(kn, t, c.safe);
    // the column he names lights up: minimum stake, then waiting period
    $$(o.el, '[data-c]').forEach(d => {
      const isMin = d.dataset.c === 'min', a = isMin ? c.min : c.wait, b = isMin ? c.wait - .2 : o.u.out;
      const on = t >= a - .1 && t < b, th = d.tagName === 'TH';
      css(d, 'color', on ? (th ? '#8C2EFF' : '#0D0D10') : (th ? '#76767E' : t >= c.min - .1 ? '#A3A3AA' : '#0D0D10'));
      css(d, 'background', on && !th ? 'rgba(140,46,255,.06)' : 'transparent');
    });
  },
  x402(o, t, c) {
    // log lines arrive on his words; the payment dot crosses the wire on "crypto"
    const at = [c.agents, c.pay, c.crypto, c.x402 + .6];
    $$(o.el, '.lg2').forEach((l, i) => rise(l, t, at[i], .6, 14));
    const pk = $(o.el, '#pkt'), k = sio(p(t, c.crypto, c.crypto + 1.2));
    op(pk, k > 0 && k < 1 ? 1 : 0); css(pk, 'left', (k * 100).toFixed(2) + '%');
    css($(o.el, '#agB'), 'borderColor', t > c.crypto + 1.2 ? '#0F7A4A' : 'rgba(13,13,16,.1)');
  },
};
