// ---------- build: Instanodes console scenes (sample data is illustrative; network rules are from instanodes.io) ----------
const ICON = {
  Overview: 'M4.5 3h5A1.5 1.5 0 0 1 11 4.5v5A1.5 1.5 0 0 1 9.5 11h-5A1.5 1.5 0 0 1 3 9.5v-5A1.5 1.5 0 0 1 4.5 3zM14.5 3h5A1.5 1.5 0 0 1 21 4.5v5a1.5 1.5 0 0 1-1.5 1.5h-5A1.5 1.5 0 0 1 13 9.5v-5A1.5 1.5 0 0 1 14.5 3zM4.5 13h5a1.5 1.5 0 0 1 1.5 1.5v5A1.5 1.5 0 0 1 9.5 21h-5A1.5 1.5 0 0 1 3 19.5v-5A1.5 1.5 0 0 1 4.5 13zM14.5 13h5a1.5 1.5 0 0 1 1.5 1.5v5a1.5 1.5 0 0 1-1.5 1.5h-5a1.5 1.5 0 0 1-1.5-1.5v-5a1.5 1.5 0 0 1 1.5-1.5z',
  'One-Click Nodes': 'M13 2L4 14h7l-1 8 9-12h-7z',
  Endpoints: 'M4 5h16a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zm0 8h16a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-4a1 1 0 0 1 1-1zm2-6v2h2V7zm0 8v2h2v-2z',
  Validators: 'M12 2l8 3v6c0 5-3.4 9.5-8 11-4.6-1.5-8-6-8-11V5zm-1.2 13.2l5.7-5.7-1.4-1.4-4.3 4.3-2-2-1.4 1.4z',
  AgenticRPC: 'M9 3h6v2h2a2 2 0 0 1 2 2v3h2v4h-2v3a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-3H3v-4h2V7a2 2 0 0 1 2-2h2zm0 8a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zm6 0a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3z',
  Billing: 'M3 6a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v2H3zm0 4h18v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2zm3 5v2h5v-2z',
  Bell: 'M12 22a2.5 2.5 0 0 0 2.45-2h-4.9A2.5 2.5 0 0 0 12 22zm7-6v-5a7 7 0 0 0-5.5-6.84V3.5a1.5 1.5 0 0 0-3 0v.66A7 7 0 0 0 5 11v5l-2 2v1h18v-1z',
  Key: 'M7 14a3 3 0 1 1 0-6 3 3 0 0 1 0 6zm5.6-4A5 5 0 1 0 12.6 14H15v3h3v-3h3v-4z',
  Lock: 'M7 10V7a5 5 0 0 1 10 0v3h1a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V11a1 1 0 0 1 1-1zm2 0h6V7a3 3 0 0 0-6 0z',
  Coin: 'M12 2a10 10 0 1 1 0 20 10 10 0 0 1 0-20zm1 4h-2v1.1c-1.7.4-3 1.6-3 3.2 0 1.9 1.6 2.6 3.6 3.1 1.5.4 2.2.7 2.2 1.4s-.8 1.2-1.8 1.2c-1.2 0-2-.6-2.1-1.5H7.8c.1 1.7 1.4 2.9 3.2 3.3V19h2v-1.2c1.8-.4 3-1.6 3-3.2 0-2-1.6-2.7-3.6-3.2-1.5-.4-2.2-.6-2.2-1.3 0-.6.7-1.1 1.6-1.1 1 0 1.7.5 1.8 1.3h2.1c-.1-1.6-1.3-2.8-2.7-3.2z',
  Server: 'M4 3h16a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zm0 11h16a1 1 0 0 1 1 1v5a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-5a1 1 0 0 1 1-1zm2-8v2h2V6zm0 11v2h2v-2z',
  Pulse: 'M3 12h4l2.5-6 4 12 2.5-6H21v2h-3.7L14 21.5 10 9.6 8.3 14H3z',
  Bot: 'M11 2h2v3h4a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3V8a3 3 0 0 1 3-3h4zM9 10a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zm6 0a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zM8 21h8v1H8z',
};
const ico = n => `<svg viewBox="0 0 24 24" fill="currentColor" fill-rule="evenodd"><path d="${ICON[n]}"/></svg>`;
const NAV = ['Overview', 'One-Click Nodes', 'Endpoints', 'Validators', 'AgenticRPC', 'Billing'];
function shell(active, title, body) {
  return `<div class="wp"></div><div class="wn"><div class="field"></div>${MARK.replace('<svg', '<svg class="mk"')}<div class="pane p1"></div><div class="pane p2"></div></div>
  <div class="cam"><div class="win"><div class="gl"></div>
    <div class="side"><div class="lg">${LOGO_NAVY}</div><div class="nav">${NAV.map(n => `<div class="it ${n === active ? 'on' : ''}">${ico(n)}${n}</div>`).join('')}</div>
      <div class="up">GLOBAL UPTIME<b><i></i>99.95%</b></div></div>
    <div class="main"><div class="top"><div class="ttl">${title}</div><div class="bell">${ico('Bell')}</div><div class="av">SP</div></div>
    <div class="body">${body}</div></div></div></div>`;
}
const step = (t1, t2, rt = '') => `<div class="stp"><div class="ic"><div class="pu"></div><div class="ck">${CHECK}</div></div>
  <div class="tx"><div class="t1">${t1}</div><div class="t2">${t2}</div></div><div class="rt">${rt}</div><div class="fill"></div></div>`;
// networks with one-click validators (instanodes.io validator page + the live Autheo banner)
const NETS = [['Ethereum', 'ETH', '#627EEA'], ['Solana', 'SOL', '#14A37F'], ['Avalanche', 'AVAX', '#E84142'], ['Polkadot', 'DOT', '#E6007A'],
              ['Cosmos Hub', 'ATOM', '#2E3148'], ['Polygon PoS', 'POL', '#7B3FE4'], ['Celo', 'CELO', '#2DB37D'], ['Autheo', 'THEO', '#0D0D10']];
const zi = (icon, bg, fg, text, tag = '') => `<div class="zi"><span class="zic" style="background:${bg};color:${fg}">${ico(icon)}</span>${text}<span class="tg">${tag}</span></div>`;
const UI = {
  oneclick: shell('One-Click Nodes', 'One-Click Nodes', `
    <div style="display:grid;grid-template-columns:1fr 430px;gap:20px;min-height:0">
      <div style="display:flex;flex-direction:column;gap:20px;min-width:0">
        <div class="pnl" id="pnet"><h4>1 · Choose a network</h4>
          <div class="net">${NETS.map(n => `<div class="nt" data-n="${n[1]}"><span class="ck3">${CHECK}</span><span class="nl" style="background:${n[2]}">${n[1][0]}</span><b>${n[0]}</b><small>${n[1]}</small></div>`).join('')}</div></div>
        <div class="pnl" id="pper"><h4>2 · Subscription period</h4>
          <div class="seg" id="seg"><span class="knob"></span><div>1 month</div><div>3 months</div><div>6 months</div><div>12 months</div></div></div>
      </div>
      <div class="pnl" id="psum"><h4>Order summary</h4>
        <div class="sumr"><span>Node</span><b>Dedicated validator node</b></div>
        <div class="sumr"><span>Network</span><b id="snet">Choose a network</b></div>
        <div class="sumr"><span>Period</span><b id="sper">Choose a period</b></div>
        <div class="sumr" style="border:0"><span>Endpoint</span><b>Dedicated URL</b></div>
        <div class="cta" id="cta">Proceed to checkout</div>
        <div class="sub" style="font-size:15px;margin-top:14px;text-align:center">You keep your keys. Staking happens on your side.</div>
      </div>
    </div>`),
  provision: shell('One-Click Nodes', 'Your node', `
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;min-height:0">
      <div class="pnl" id="psteps"><h4>Provisioning</h4><div class="steps">
        ${step('Order confirmed', 'Ethereum validator node, 6 months', '<span class="badge ok" data-ok>Paid</span>')}
        ${step('Node provisioned', 'Dedicated infrastructure for you alone', '<span class="badge ok" data-ok>Ready</span>')}
        ${step('Dedicated URL issued', 'Your own node endpoint', '<span class="badge vio" data-ok>Live</span>')}
      </div></div>
      <div style="display:flex;flex-direction:column;gap:20px;min-width:0">
        <div class="pnl" id="ptime"><h4>Time to ready</h4>
          <div class="row"><div class="h mono" style="font-size:54px;font-weight:500;letter-spacing:-.02em" id="clock">00:00</div>
            <span class="badge vio" style="margin-left:auto">Under 10 minutes</span></div>
          <div class="bar" style="margin-top:18px;background:#EFEFEA"><i id="cbar" style="background:#8C2EFF"></i></div></div>
        <div class="pnl" id="purl"><h4>Dedicated endpoint</h4>
          <div class="url" id="url1"><span id="urlt"></span><span class="cp">Copy</span></div>
          <div class="sub" style="font-size:15px;margin-top:12px">Illustrative endpoint</div></div>
      </div>
    </div>`),
  boundary: shell('Validators', 'Validator · Ethereum', `
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:56px;min-height:0;position:relative">
      <div class="zone you" id="zyou"><h5>YOUR SIDE</h5>
        ${zi('Key', '#0D0D10', '#fff', 'Validator keys, created by you', '<span class="badge">Never shared</span>')}
        ${zi('Lock', '#0D0D10', '#fff', 'Signing stays on your side', '')}
        ${zi('Coin', '#0D0D10', '#fff', 'Your stake on the network', '<span class="badge mono" data-stk>32 ETH</span>')}
      </div>
      <div class="zone us" id="zus"><h5>INSTANODES SIDE</h5>
        ${zi('Server', '#F3ECFF', '#8C2EFF', 'Runs the validator', '<span class="badge ok">Running</span>')}
        ${zi('Pulse', '#F3ECFF', '#8C2EFF', 'Monitors your node, 24/7', '<span class="badge ok">Online</span>')}
        ${zi('Lock', '#EBEBE6', '#76767E', 'No access to your keys', '<span class="badge">None</span>')}
      </div>
      <div class="bnd" id="bnd" style="left:50%"><span>BOUNDARY</span></div>
    </div>`),
  rules: shell('One-Click Nodes', 'Before you pick a node', `
    <div class="note" id="knote"><i>!</i>You are responsible for keeping your keys safe.</div>
    <div class="pnl" id="prules"><h4>Each network sets its own rules</h4>
      <table class="tbl"><tr><th>Network</th><th class="r" data-c="min">Minimum stake</th><th class="r" data-c="wait">Waiting period</th></tr>
      ${[['Ethereum', 'ETH', '32 ETH', 'Exit queue + ~27 h'], ['Avalanche', 'AVAX', '2,000 AVAX', '14 days to 1 year'], ['Polkadot', 'DOT', 'Nominate, or 10K DOT', '24 to 48 hours'], ['Cosmos Hub', 'ATOM', 'No minimum (delegate)', '21 days']].map(r =>
        `<tr><td><span class="row" style="gap:12px"><span class="nl" style="width:30px;height:30px;border-radius:50%;display:inline-grid;place-items:center;color:#fff;font-size:13px;font-weight:700;font-family:JBM,monospace;background:${NETS.find(n => n[1] === r[1])[2]}">${r[1][0]}</span>${r[0]}</span></td>
         <td class="r mono" data-c="min">${r[2]}</td><td class="r mono" data-c="wait">${r[3]}</td></tr>`).join('')}
      </table><div class="sub" style="font-size:14px;margin-top:14px">Protocol parameters, as listed on instanodes.io. They change when a network upgrades.</div></div>`),
  x402: shell('AgenticRPC', 'AgenticRPC', `
    <div class="pnl" id="pflow"><h4>Agent-to-agent payment · x402</h4>
      <div class="flow">
        <div class="ag" id="agA"><span class="gi" style="background:#F3ECFF;color:#8C2EFF">${ico('Bot')}</span><div><b>Agent A</b><small>Asks for the work</small></div></div>
        <div class="wire" id="wire"><span class="pkt" id="pkt"></span></div>
        <div class="ag" id="agB"><span class="gi" style="background:#0D0D10;color:#fff">${ico('Bot')}</span><div><b>Agent B</b><small>Does the work</small></div></div>
      </div></div>
    <div class="pnl" id="plog"><h4>Request log</h4><div class="log">
      <div class="lg2" data-l="0"><span class="code" style="background:#F4F3EE;color:#3A3A40">GET</span>Agent A requests the work<span class="tm">via AgenticRPC</span></div>
      <div class="lg2" data-l="1"><span class="code" style="background:#FFF1DB;color:#9A5B00">x402</span>Payment required<span class="tm">x402</span></div>
      <div class="lg2" data-l="2"><span class="code" style="background:#F3ECFF;color:#8C2EFF">PAY</span>Agent A pays in crypto<span class="tm">settled on-chain</span></div>
      <div class="lg2" data-l="3"><span class="code" style="background:#E3F2EA;color:#0F7A4A">200</span>The request goes through<span class="tm">done</span></div>
    </div></div>`),
};

const FOCUS = {
  oneclick: c => [[-9, '.body', 1.0], [c.pick - .9, '#pnet', 1.22], [c.period - .9, '#pper', 1.3], [c.checkout - 1.0, '#psum', 1.3]],
  provision: c => [[-9, '#psteps', 1.18], [c.url - 1.0, '#purl', 1.34]],
  boundary: c => [[-9, '#zyou', 1.25], [c.run - 1.0, '#zus', 1.25]],
  rules: c => [[-9, '#knote', 1.3], [c.min - 1.0, '#prules', 1.16]],
  x402: c => [[-9, '#pflow', 1.18], [c.x402 - 1.0, '#plog', 1.25]],
};
function measureFocus(o) {
  const vis0 = o.el.style.visibility; o.el.style.visibility = 'hidden'; o.el.style.display = 'block';
  const cam = o.cam, tf0 = cam.style.transform; cam.style.transform = 'none';
  const cr = cam.getBoundingClientRect();
  o.W = cr.width; o.H = cr.height;
  o.F = FOCUS[o.u.id](o.u.cues).map(([at, sel, z]) => {
    const el = $(o.el, sel), r = el.getBoundingClientRect();
    return { at: o.u.in + Math.max(0, at - o.u.in), cx: r.left - cr.left + r.width / 2, cy: r.top - cr.top + r.height / 2, z,
             pnl: el.closest('.pnl,.zone,.note') };
  });
  o.F[0].at = o.u.in;
  cam.style.transform = tf0; o.el.style.visibility = vis0;
  o.side = $(o.el, '.side'); o.top = $(o.el, '.top'); o.gl = $(o.el, '.gl'); o.panes = $$(o.el, '.pane');
}
function focusCam(o, t) {
  const F = o.F; let k = 0; while (k + 1 < F.length && t >= F[k + 1].at) k++;
  const a = F[Math.max(0, k - 1)], b = F[k], q = k === 0 ? 1 : sio(p(t, b.at, b.at + 1.8));     // slow, soft travel
  const L = (x, y) => x + (y - x) * q;
  return { cx: L(a.cx, b.cx), cy: L(a.cy, b.cy), z: L(a.z, b.z), from: a.pnl, to: b.pnl, q };
}
const scenes = TL.ui.map(u => {
  const el = mk(UI[u.id], 'scene abs');
  el.querySelectorAll('.lg svg').forEach(s => { s.removeAttribute('class'); });
  const H = { oneclick: 640, provision: 560, boundary: 520, rules: 600, x402: 640 }[u.id], cam = $(el, '.cam');
  cam.style.height = H + 'px'; cam.style.marginTop = (-H / 2 - 20) + 'px';
  return { u, el, wp: $(el, '.wp'), wn: $(el, '.wn'), mk: $(el, '.mk'), cam, pnls: $$(el, '.pnl,.zone,.note'), base: { oneclick: 1.08, provision: 1.1, boundary: 1.12, rules: 1.1, x402: 1.1 }[u.id] };
});
