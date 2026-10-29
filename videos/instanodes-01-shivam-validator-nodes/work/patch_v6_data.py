"""One-off: v6 keeps the designed UI cards (Rohit: "our UI presentation is good") but fills them with the REAL data from
Shivam's screen recording of the InstaNodes app (Screen Recording 2026-10-29 at 4.44.24 PM). Values read off the frames:
  header  "Stake tokens. We run the node."  chips: 99.98% uptime over 90 days | No Slashing Risk | No Custody - You own the keys
  cards   Ethereum VALIDATOR 3.84% 32 ETH | Solana VALIDATOR 7.12% 1 SOL | Avalanche VALIDATOR 8.23% 25 AVAX | Cosmos VALIDATOR
          15.8% 10 ATOM | Celestia VALIDATOR 14.21% 50 TIA | Cardano STAKE POOL 4.56% 10 ADA | Sentinel DVPN RELAY 9.7% 1000 DVPN
          | Autheo AUTHEO 10% 1000 THEO
  modal   Ethereum Validator Node; 1 Months / 6 Months / 12 Months; 1 Month $250.00 total $250.00; 6 Months $219.00, total $1314.00
  after   Charged today $1314.00; My nodes: Ethereum VALIDATOR Running, Started on Oct 29, 2026, Expires in 182 days;
          panel: Status Active, End Date 29/04/2027, Node URL https://chain.instanodes.io/eth-mainnet/?apikey=... (key hidden)
Run once on film/index.src.html."""
import re
from pathlib import Path
p = Path("film/index.src.html"); s = p.read_text(encoding="utf8")
assert "Stake tokens. We run the node." not in s, "already patched"


def rep(a, b):
    global s
    assert a in s, a[:90]
    s = s.replace(a, b, 1)


s = re.sub(r"const NETS = \[.*?\]\];", """const NETS = [['Ethereum', 'ETH', '#627EEA', '3.84%', '32 ETH'], ['Solana', 'SOL', '#14A37F', '7.12%', '1 SOL'],
              ['Avalanche', 'AVAX', '#E84142', '8.23%', '25 AVAX'], ['Cosmos', 'ATOM', '#2E3148', '15.8%', '10 ATOM'],
              ['Celestia', 'TIA', '#7B2BF9', '14.21%', '50 TIA'], ['Cardano', 'ADA', '#0033AD', '4.56%', '10 ADA'],
              ['Sentinel', 'DVPN', '#1A4FD6', '9.7%', '1000 DVPN'], ['Autheo', 'THEO', '#0D0D10', '10%', '1000 THEO']];""", s, count=1, flags=re.S)
assert "'3.84%'" in s

rep("""    <div class="pnl" data-r><h4>1 · Choose a network</h4>
      <div class="net">${NETS.map(n => `<div class="nt" data-n="${n[1]}"><span class="ck3">${CHECK}</span><span class="nl" style="background:${n[2]}">${n[1][0]}</span><b>${n[0]}</b><small>${n[1]}</small></div>`).join('')}</div></div>
    <div class="pnl" data-r><h4>2 · Subscription period</h4>
      <div class="seg" id="seg"><span class="knob"></span><div>1 month</div><div>3 months</div><div>6 months</div><div>12 months</div></div></div>
    <div class="pnl" data-r><h4>Order summary</h4>
      <div class="sumr"><span>Node</span><b>Dedicated validator node</b></div>
      <div class="sumr"><span>Network</span><b id="snet">Choose a network</b></div>
      <div class="sumr"><span>Period</span><b id="sper">Choose a period</b></div>
      <div class="sumr" style="border:0"><span>Endpoint</span><b>Dedicated URL</b></div>
      <div class="cta" id="cta">Proceed to checkout</div></div>`,""",
    """    <div class="hd" data-r><b>Stake tokens. We run the node.</b>
      <div class="chips"><span>99.98% uptime over 90 days</span><span>No Slashing Risk</span><span>No Custody - You own the keys</span></div></div>
    <div class="pnl" data-r><h4>1 · Choose a network</h4>
      <div class="net">${NETS.map(n => `<div class="nt" data-n="${n[1]}"><span class="ck3">${CHECK}</span><span class="nl" style="background:${n[2]}">${n[1][0]}</span><b>${n[0]}</b><small><i>${n[3]}</i> APR</small><small>Min ${n[4]}</small></div>`).join('')}</div></div>
    <div class="pnl" data-r><h4>2 · Subscription period</h4>
      <div class="seg" id="seg"><span class="knob"></span><div>1 Month</div><div>6 Months</div><div>12 Months</div></div></div>
    <div class="pnl" data-r><h4>Order summary</h4>
      <div class="sumr"><span>Node</span><b id="snet">Choose a network</b></div>
      <div class="sumr"><span>Price</span><b id="spri">-</b></div>
      <div class="sumr"><span>Period</span><b id="sper">-</b></div>
      <div class="sumr" style="border:0"><span>Total</span><b id="stot">-</b></div>
      <div class="cta" id="cta">Proceed to Checkout</div></div>`,""")

rep("""    <div class="pnl" data-r><h4>Provisioning</h4><div class="steps">
      ${step('Order confirmed', 'Ethereum validator node, 6 months', '<span class="badge ok" data-ok>Paid</span>')}
      ${step('Node provisioned', 'Dedicated infrastructure for you alone', '<span class="badge ok" data-ok>Ready</span>')}
      ${step('Dedicated URL issued', 'Your own node endpoint', '<span class="badge vio" data-ok><i class="live"></i>Live</span>')}
    </div></div>
    <div class="pnl" data-r><h4>Time to ready</h4>
      <div class="row"><div class="h mono" style="font-size:56px;font-weight:500;letter-spacing:-.02em" id="clock">00:00</div>
        <span class="badge vio" style="margin-left:auto">Under 10 minutes</span></div>
      <div class="bar" style="margin-top:18px"><i id="cbar"></i></div></div>
    <div class="pnl" data-r><h4>Dedicated endpoint</h4>
      <div class="url" id="url1"><span id="urlt"></span><span class="cp" id="cpb">Copy</span></div>
      <div class="fine" style="margin-top:12px">Illustrative endpoint</div></div>`,""",
    """    <div class="pnl" data-r><h4>Provisioning</h4><div class="steps">
      ${step('Payment confirmed', 'Charged today $1314.00', '<span class="badge ok" data-ok>Paid</span>')}
      ${step('Node provisioned', 'Ethereum · Validator · Started on Oct 29, 2026', '<span class="badge ok" data-ok><i class="live"></i>Running</span>')}
      ${step('Node URL issued', 'Your own dedicated endpoint', '<span class="badge vio" data-ok>Active</span>')}
    </div></div>
    <div class="pnl" data-r><h4>Ethereum Validator</h4>
      <div class="sumr"><span>Status</span><b id="pst" style="color:#0F7A4A">Active</b></div>
      <div class="sumr"><span>End Date</span><b>29/04/2027</b></div>
      <div class="sumr" style="border:0"><span>Expires in</span><b>182 days</b></div>
      <div class="row" style="margin-top:14px"><span class="badge vio">Under 10 minutes</span></div></div>
    <div class="pnl" data-r><h4>Node URL</h4>
      <div class="url" id="url1"><span id="urlt"></span><span class="cp" id="cpb">Copy</span></div>
      <div class="fine" style="margin-top:12px">API key hidden</div></div>`,""")

# card styles for the new header, APR lines and the longer URL
rep(".seg div{font-size:17px}", """.seg div{font-size:17px}
.hd b{display:block;font-size:30px;font-weight:700;color:var(--ink);letter-spacing:-.01em}
.hd .chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.hd .chips span{border:1px solid rgba(13,13,16,.12);border-radius:999px;padding:6px 13px;font-size:15px;color:#3A3A40;background:#fff}
.nt{padding:12px 12px 10px}.nt b{margin-top:8px}.nt small{display:block;margin-top:3px}.nt small i{font-style:normal;color:var(--vio);font-weight:600}
#url1{font-size:16px}""")

# renderers: three periods (6 Months is index 1), real prices, the real URL with the key hidden
rep("css(knob, 'width', X[2][1] + 'px'); tf(knob, `translateX(${(X[0][0] + (X[2][0] - X[0][0]) * kq).toFixed(1)}px)`);",
    "css(knob, 'width', X[1][1] + 'px'); tf(knob, `translateX(${(X[0][0] + (X[1][0] - X[0][0]) * kq).toFixed(1)}px)`);")
rep("labs.forEach((l, i) => css(l, 'color', i === 2 && kq > .5 ? '#0D0D10' : '#76767E'));\n    txt($(o.el, '#sper'), kq > .5 ? '6 months' : 'Choose a period');",
    "labs.forEach((l, i) => css(l, 'color', i === 1 && kq > .5 ? '#0D0D10' : '#76767E'));\n"
    "    const six = kq > .5;\n"
    "    txt($(o.el, '#sper'), pk > .5 ? (six ? '6 Months' : '1 Month') : '-');\n"
    "    txt($(o.el, '#spri'), pk > .5 ? (six ? '$219.00' : '$250.00') : '-');\n"
    "    txt($(o.el, '#stot'), pk > .5 ? (six ? '$1314.00' : '$250.00') : '-');")
rep("txt($(o.el, '#snet'), pk > .5 ? 'Ethereum' : 'Choose a network');", "txt($(o.el, '#snet'), pk > .5 ? 'Ethereum · Validator Node' : 'Choose a network');")
rep("txt(cta, t > c.checkout + .3 ? 'Processing…' : 'Proceed to checkout');", "txt(cta, t > c.checkout + .3 ? 'Processing...' : 'Proceed to Checkout');")
rep("""    const k = eio(p(t, o.u.in + .9, c.url)), secs = Math.round(k * 446);       // illustrative: lands on 07:26
    txt($(o.el, '#clock'), `${String(Math.floor(secs / 60)).padStart(2, '0')}:${String(secs % 60).padStart(2, '0')}`);
    css($(o.el, '#cbar'), 'width', (k * 74.3).toFixed(2) + '%');
    const u = 'https://eth-validator-7f3a.instanodes.io', n""", """    const u = 'https://chain.instanodes.io/eth-mainnet/?apikey=••••••••', n""")
# the cursor targets the 6 Months segment (index 1 of 3)
rep("const segs = $$(o.el, '#seg > div'), sb = relBox(segs[2]);", "const segs = $$(o.el, '#seg > div'), sb = relBox(segs[1]);")

# rules: minimum stake as the app shows it; waiting periods from instanodes.io (the app does not show them)
rep("""      ${[['Ethereum', 'ETH', '32 ETH', 'Exit queue + ~27 h'], ['Avalanche', 'AVAX', '2,000 AVAX', '14 days to 1 year'], ['Polkadot', 'DOT', 'Nominate, or 10K DOT', '24 to 48 hours'], ['Cosmos Hub', 'ATOM', 'No minimum (delegate)', '21 days']].map(r =>""",
    """      ${[['Ethereum', 'ETH', '32 ETH', 'Exit queue + ~27 h'], ['Solana', 'SOL', '1 SOL', '1 epoch, ~2 days'], ['Avalanche', 'AVAX', '25 AVAX', '14 days to 1 year'], ['Cosmos', 'ATOM', '10 ATOM', '21 days']].map(r =>""")
rep("Protocol parameters, as listed on instanodes.io. They change when a network upgrades.",
    "Minimum stake as shown in the InstaNodes app. Waiting periods from instanodes.io.")
p.write_text(s, encoding="utf8")
print("patched")
