# -*- coding: utf-8 -*-
import os
OUT=r"C:\Users\Rohit-ATR456\AppData\Local\Temp\claude\a361d6b5e9404c4f\78d2b4b8-bd94-4bef-a646-52231aa5b58e\scratchpad\sb_img"

CSS = """
:root{--ink:#0A1628;--navy:#022446;--cy:#0C9EDA;--cy2:#49C4F2;--mut:#5E7088;--line:#E6EBF2;--bg:#EEF2F6;
 --pill:rgba(6,12,38,.86);--red:#C0362C;--redbg:#FBE7E5;--grn:#0C7CB0;--grnbg:#E3F4FB;--ok:#1C9E6A;}
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:'Inter','Segoe UI',system-ui,sans-serif;background:var(--bg);color:var(--ink);line-height:1.5;-webkit-font-smoothing:antialiased}
.wrap{max-width:1000px;margin:0 auto;padding:36px 18px 90px}
header{border-bottom:2px solid var(--ink);padding-bottom:18px;margin-bottom:6px}
h1{font-size:25px;letter-spacing:-.02em}
.sub{color:var(--mut);font-size:14px;margin-top:5px}
.bench{display:flex;gap:7px;flex-wrap:wrap;margin-top:14px}
.bench span{font-size:11.5px;font-weight:600;background:#fff;border:1px solid var(--line);border-radius:999px;padding:5px 11px;color:var(--ink)}
.trans{display:flex;align-items:center;gap:16px;margin:26px 0 11px}
.trans::before,.trans::after{content:"";flex:1;height:1px;background:linear-gradient(90deg,transparent,var(--line) 30%,var(--line) 70%,transparent)}
.trans .tl{display:inline-flex;align-items:center;gap:9px;font-size:12px;font-weight:600;letter-spacing:.005em;color:#5a6b80;background:#fff;border:1px solid var(--line);border-radius:999px;padding:6px 16px 6px 13px;box-shadow:0 2px 6px rgba(10,22,40,.05)}
.trans .tl svg{width:13px;height:13px;color:var(--cy);opacity:.9}
.trans .tl b{color:var(--ink);font-weight:700}
.scene{background:#fff;border:1px solid var(--line);border-radius:14px;overflow:hidden;box-shadow:0 2px 10px rgba(10,22,40,.04)}
.stage{position:relative;aspect-ratio:16/9;background:#0b0d11 center/cover no-repeat;overflow:hidden}
.stage>img.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.meta{padding:13px 16px 15px;display:flex;gap:14px;align-items:flex-start}
.tc{font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;color:#fff;background:var(--ink);border-radius:6px;padding:4px 8px;white-space:nowrap}
.mt b{font-size:14px;display:block;margin-bottom:2px}
.mt p{font-size:13px;color:var(--mut)}
.n{position:absolute;top:10px;right:12px;z-index:60;font-family:'JetBrains Mono',monospace;font-size:11px;font-weight:700;color:#fff;background:rgba(10,22,40,.55);border-radius:999px;padding:3px 9px}
/* brand bar */
.bar{position:absolute;top:4.2%;left:2.4%;z-index:40;background:rgba(255,255,255,.96);border-radius:10px;padding:9px 15px 10px;box-shadow:0 4px 14px rgba(2,20,50,.2)}
.bar.rt{left:auto;right:5.5%;top:8%}
.bar img{height:20px;display:block}
/* caption pill */
.cap{position:absolute;left:50%;transform:translateX(-50%);bottom:6%;z-index:45;background:var(--pill);color:#fff;font-weight:500;font-size:20px;line-height:1.26;padding:7px 20px 9px;border-radius:10px;text-align:center;max-width:90%;width:max-content;text-wrap:balance;white-space:normal}
.cap.rt{left:70%;max-width:56%}
/* lower third */
.lt{position:absolute;left:4%;bottom:12%;z-index:45;display:flex;align-items:stretch;box-shadow:0 10px 30px rgba(2,20,50,.4)}
.lt .acc{width:7px;background:var(--cy)}
.lt .tx{background:rgba(6,16,38,.93);padding:11px 20px 12px 16px;border-radius:0 8px 8px 0}
.lt .nm{font-weight:800;font-size:23px;color:#fff;letter-spacing:-.01em;line-height:1.05}
.lt .rl{font-size:13px;color:#9db4cf;margin-top:3px;letter-spacing:.02em}
/* showcase callout — clean type directly on the footage (no card), left side below the logo */
.bstat{position:absolute;left:4.5%;top:15%;z-index:45;max-width:46%}
.bstat .row{display:flex;align-items:baseline;gap:11px}
.bstat .bn{font-size:70px;font-weight:800;color:#fff;letter-spacing:-.04em;line-height:.95;text-shadow:0 4px 26px rgba(0,0,0,.85)}
.bstat .un{font-size:18px;font-weight:700;color:var(--cy2);text-shadow:0 2px 12px rgba(0,0,0,.9)}
.bstat .bl{font-size:16px;color:#eaf2fb;margin-top:10px;font-weight:600;letter-spacing:-.005em;text-shadow:0 2px 14px rgba(0,0,0,.95);max-width:320px;line-height:1.3}
.bstat .bl small{display:none}
/* showcase thesis line (b-roll breather with a point) — large type on footage, no subtitle pill */
.kline{position:absolute;left:5%;bottom:11%;z-index:45;max-width:72%}
.kline .big{font-size:60px;font-weight:800;color:#fff;letter-spacing:-.03em;line-height:1.03;text-shadow:0 4px 30px rgba(0,0,0,.82)}
.kline .big .cy{color:var(--cy2)}
.kline .sub{margin-top:15px;font-size:21px;font-weight:600;color:#cfe6fa;text-shadow:0 2px 16px rgba(0,0,0,.88)}
.vtag{position:absolute;right:2.4%;bottom:5%;z-index:46;font-size:10.5px;font-weight:700;letter-spacing:.06em;color:var(--cy2);background:rgba(6,16,38,.72);border:1px solid rgba(73,196,242,.4);border-radius:999px;padding:4px 11px}
/* question card */
.qc{position:absolute;inset:0;z-index:50;background:#006edf;display:flex;flex-direction:column;justify-content:center;padding:0 9%;overflow:hidden}
.qc .k{font-size:13px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:rgba(255,255,255,.72);margin-bottom:17px;z-index:2}
.qc h3{font-size:42px;font-weight:800;color:rgba(255,255,255,.72);letter-spacing:-.022em;line-height:1.08;max-width:80%;z-index:2}
.qc h3 .hl{color:#fff}
.wipe{position:absolute;left:0;top:0;bottom:0;width:48%;z-index:1;background:linear-gradient(102deg,rgba(26,135,214,.5),rgba(12,158,218,.14) 38%,transparent 70%);mix-blend-mode:screen;pointer-events:none}
/* question-card depth (same #006edf bg, just richer) */
.qc .qglow{position:absolute;inset:0;z-index:0;background:radial-gradient(72% 92% at 22% 28%,rgba(135,192,255,.36),rgba(0,110,223,0) 60%),radial-gradient(64% 84% at 96% 104%,rgba(0,52,130,.55),transparent 56%)}
.qc .qsmoke{position:absolute;inset:0;z-index:0;mix-blend-mode:multiply;opacity:.55}
.qc .qsmoke.a{-webkit-mask-image:radial-gradient(58% 70% at 100% 0%,#000 0,transparent 54%);mask-image:radial-gradient(58% 70% at 100% 0%,#000 0,transparent 54%)}
.qc .qsmoke.b{-webkit-mask-image:radial-gradient(66% 78% at 0% 104%,#000 0,transparent 54%);mask-image:radial-gradient(66% 78% at 0% 104%,#000 0,transparent 54%)}
.qc .k,.qc h3{position:relative}
/* statement card */
.sc{position:absolute;inset:0;z-index:50;background:radial-gradient(130% 120% at 50% 0%,#0d2036,#05101f 70%);display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;padding:0 11%;overflow:hidden}
.sc::after{content:"";position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:70%;height:90%;border-radius:50%;background:radial-gradient(circle,rgba(73,196,242,.14),transparent 66%)}
.sc .qmark{position:relative;z-index:2;font-family:Georgia,'Times New Roman',serif;font-size:130px;line-height:.5;color:var(--cy2);opacity:.45;height:60px}
.sc .q{position:relative;z-index:2}
.sc .q div{color:#fff;font-weight:800;font-size:58px;line-height:1.06;letter-spacing:-.025em}
.sc .q div.hl{color:var(--cy2)}
.sc .eb{position:relative;z-index:2;margin-top:28px;font-size:14px;font-weight:600;color:#8fb4d6;letter-spacing:.01em}
.sc .eb::before{content:"";display:block;width:40px;height:2px;background:var(--cy2);margin:0 auto 12px;opacity:.7}
/* sting */
.sting{position:absolute;inset:0;z-index:50;background:radial-gradient(circle at 50% 44%,#123a63,#061227 72%);display:grid;place-items:center}
.sting .box{border:2px solid rgba(73,196,242,.6);border-radius:6px;padding:26px 44px;box-shadow:0 0 40px rgba(73,196,242,.25)}
.sting .box img{height:40px;filter:brightness(0) invert(1)}
/* 60/40 split */
.split{position:absolute;inset:0;z-index:40;background:#0b0d11}
.split .person{position:absolute;right:3%;top:4.2%;width:54%;height:91.6%;border-radius:16px;overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,.45)}
.split .person img{width:100%;height:100%;object-fit:cover;object-position:60% 22%}
.split .ui{position:absolute;left:3%;top:4.2%;width:37%;height:91.6%;background:#fff;border-radius:16px;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,.45)}
.ui .uhead{flex:none;padding:7% 7% 5.5%;border-bottom:1px solid #EEF1F5}
.ui .umid{flex:1 1 auto;min-height:0;display:flex;flex-direction:column;justify-content:center;padding:4% 7%}
.ui .ufoot{flex:none;padding:5.5% 7%;border-top:1px solid #EEF1F5;background:#FAFBFC}
.ui .ufoot .fn{font-size:12px;color:#7a8a9c;font-weight:600;line-height:1.4}
.ui .ufoot .fn b{color:var(--ink)}
.ui .uh{display:flex;align-items:center;gap:7px}
.ui .uh .ti{font-weight:800;font-size:16px;color:var(--ink);letter-spacing:-.01em;display:block}
.ui .uh .tih{display:block;font-size:11px;color:#9AA7B6;font-weight:600;margin-top:1px}
.ui .uh .av{margin-left:auto;width:26px;height:26px;border-radius:50%;background:var(--ink);color:#fff;font-size:10px;font-weight:700;display:grid;place-items:center}
.ui .brand{display:flex;align-items:center;gap:9px}
.ui .brand .mk{width:26px;height:26px;border-radius:7px;background:var(--ink);display:grid;place-items:center}
.ui .brand .mk svg{width:15px;height:15px}
.ui .brand b{font-weight:800;font-size:16px;color:var(--ink);letter-spacing:-.01em}
.ui .uhl{font-size:19px;font-weight:800;color:var(--ink);letter-spacing:-.018em;margin:4% 0 3%;line-height:1.15}
.ui .chips{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:1%}
.ui .chips span{font-size:10.5px;font-weight:600;color:#5E7088;background:#F2F5F8;border:1px solid #E6EBF2;border-radius:999px;padding:4px 10px}
.ui .chips span.ok::before{content:"";display:inline-block;width:5px;height:5px;border-radius:50%;background:var(--ok);margin-right:5px;vertical-align:1px}
.ui .btn{display:block;width:100%;text-align:left;background:var(--cy);color:#fff;border:none;border-radius:11px;padding:13px 44px 13px 16px;font-size:15px;font-weight:700;margin-top:4%;box-shadow:0 10px 24px rgba(12,158,218,.3);position:relative;cursor:pointer}
.ui .btn small{display:block;font-weight:500;font-size:12px;color:rgba(255,255,255,.88);margin-top:2px}
.ui .btn::after{content:"→";position:absolute;right:16px;top:50%;transform:translateY(-50%);font-size:19px}
.ui .gl{font-size:11.5px;font-weight:700;color:#8593A4;margin:4% 0 1.5%;letter-spacing:.005em}
.ui .gl.red{color:#C0362C} .ui .gl.grn{color:var(--grn)}
.ui .ur{display:flex;align-items:center;gap:9px;padding:2.6% 0}
.ui .ur .tile{width:28px;height:28px;border-radius:8px;background:#11161F;flex:none;display:grid;place-items:center;color:#fff;font-size:11px;font-weight:700}
.ui .ur .tile svg{width:15px;height:15px;display:block}
.ui .ur .tile.red{background:#C0362C} .ui .ur .tile.cy{background:var(--cy)}
.ui .ur .lab{font-size:14px;color:var(--ink);line-height:1.18;font-weight:600;text-wrap:balance}
.ui .ur .lab small{display:block;color:#90a0b2;font-size:11px;font-weight:500;letter-spacing:.01em}
.ui .ur .chip{margin-left:auto;font-size:10.5px;font-weight:700;padding:4px 10px;border-radius:999px;background:#EEF1F5;color:#5E7088;white-space:nowrap;align-self:flex-start;margin-top:2px}
.ui .ur .chip.bad{background:var(--redbg);color:var(--red)}
.ui .ur .chip.good{background:var(--grnbg);color:var(--grn)}
.ui .ur .chip .dot{display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--ok);margin-right:5px;vertical-align:1px}
.ui .ur.cta{background:#F1FAFE;border:1.5px solid var(--cy);border-radius:11px;padding:3.6% 4%;margin-top:2.5%;box-shadow:0 6px 18px rgba(12,158,218,.14)}
.ui .ur.cta .lab{font-size:13px}
.ui .ur.off{opacity:.4}
.ui .bdry{display:flex;align-items:center;gap:10px;margin:3.5% 0 1.5%}
.ui .bdry .ln{flex:1;border-top:1px solid #E6EBF2}
.ui .bdry span{font-size:10.5px;font-weight:600;color:#A7B2C0}
.ui .meter{height:8px;border-radius:999px;background:#EEF1F5;overflow:hidden;margin:5% 0 1.4%}
.ui .meter i{display:block;height:100%;width:82%;background:linear-gradient(90deg,#E8663B,#C0362C);border-radius:999px}
.ui .mlab{display:flex;justify-content:space-between;font-size:10.5px;color:#90a0b2;font-weight:600}
.ui .mlab .hi{color:var(--red);font-weight:800}
.ui .big{font-size:52px;font-weight:800;letter-spacing:-.03em;color:var(--ink);line-height:.98;margin:4% 0 1%}
.ui .big small{display:block;font-size:15px;color:var(--cy);font-weight:800;letter-spacing:.06em;text-transform:uppercase;margin-top:4px}
.ui .cl{display:flex;align-items:flex-start;gap:9px;padding:3.6% 0;border-bottom:1px solid #F0F3F7}
.ui .cl .bx{width:20px;height:20px;border:2px solid var(--cy);border-radius:5px;flex:none;margin-top:1px}
.ui .cl .t{font-size:14px;color:var(--ink);line-height:1.25}
.ui .foot{font-size:11px;color:#90a0b2;font-weight:600;padding-top:4%;margin-top:3%;border-top:1px solid #F0F3F7}
.ui .tl{display:flex;gap:9px;padding:3.2% 0}
.ui .tl .yr{font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;color:var(--cy);flex:none;width:58px}
.ui .tl .ev{font-size:13.5px;color:var(--ink);line-height:1.2}
.splabel{position:absolute;right:2.4%;bottom:4%;z-index:46;font-size:11px;font-weight:700;color:#fff;background:rgba(10,22,40,.7);border-radius:999px;padding:4px 11px}
.note{margin:4px 16px 0;font-size:12px;color:var(--grn);background:var(--grnbg);border-radius:7px;padding:7px 11px;display:inline-block}
.note.r{color:var(--red);background:var(--redbg)}
"""

ANTIER='<img src="antier-full.svg">'

def bar(): return f'<div class="bar">{ANTIER}</div>'
def cap(t): return f'<div class="cap">{t}</div>' if t else ''
def lt(nm,rl): return f'<div class="lt"><div class="acc"></div><div class="tx"><div class="nm">{nm}</div><div class="rl">{rl}</div></div></div>' if nm else ''

def _svg(p): return f'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICON={
 'key':_svg('<circle cx="7.5" cy="15.5" r="3.6"/><path d="M10 13 20 3"/><path d="M15.5 7.5l2.5 2.5"/><path d="M18 5l2.2 2.2"/>'),
 'shield':_svg('<path d="M12 3l7 3v5c0 4.5-3 7.6-7 9-4-1.4-7-4.5-7-9V6z"/><path d="M8.8 12l2.2 2.2L15.4 10"/>'),
 'arrow':_svg('<path d="M7 17 17 7"/><path d="M8 7h9v9"/>'),
 'swap':_svg('<path d="M4 8h13l-3-3"/><path d="M20 16H7l3 3"/>'),
 'pen':_svg('<path d="M12 20h8"/><path d="M15.5 4.5a2 2 0 0 1 3 3L7 19l-4 1 1-4Z"/>'),
 'cube':_svg('<path d="M12 2 3 7v10l9 5 9-5V7z"/><path d="M3.2 7 12 12l8.8-5"/><path d="M12 12v10"/>'),
 'check':_svg('<path d="M20 6 9 17l-5-5"/>'),
 'cpu':_svg('<rect x="6.5" y="6.5" width="11" height="11" rx="2"/><path d="M10 3.5v3M14 3.5v3M10 17.5v3M14 17.5v3M3.5 10h3M3.5 14h3M17.5 10h3M17.5 14h3"/>'),
 'map':_svg('<path d="M9 4 3.5 6.3v13.4L9 17.4l6 2.3 5.5-2.3V4L15 6.3 9 4z"/><path d="M9 4v13.4M15 6.3v13.4"/>'),
 'target':_svg('<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.3"/>'),
}

def card(head,body,foot):
    return f'<div class="ui"><div class="uhead">{head}</div><div class="umid">{body}</div><div class="ufoot"><div class="fn">{foot}</div></div></div>'
def hdr(name,mark,av,headline,chips):
    ch='<div class="chips">'+''.join(f'<span class="{c[1]}">{c[0]}</span>' for c in chips)+'</div>'
    return (f'<div class="uh"><div class="brand"><span class="mk">{mark}</span><b>{name}</b></div></div>'
            f'<div class="uhl">{headline}</div>{ch}')

def ui_wallet():
    head=hdr('Wallet',ICON['key'],'0x','Is this wallet quantum-safe?',
             [('Ethereum · Mainnet',''),('Scan complete','ok')])+'<div class="meter"><i></i></div><div class="mlab"><span>Quantum exposure</span><span class="hi">High</span></div>'
    body=f"""<div class="gl red">Exposed today</div>
      <div class="ur"><span class="tile red">{ICON['key']}</span><span class="lab">secp256k1 keys<small>Bitcoin · Ethereum · L2s</small></span><span class="chip bad">Vulnerable</span></div>
      <div class="ur"><span class="tile red">{ICON['key']}</span><span class="lab">Ed25519 keys<small>Solana</small></span><span class="chip bad">Vulnerable</span></div>
      <div class="bdry"><div class="ln"></div><span>Quantum boundary</span><div class="ln"></div></div>
      <div class="gl grn">Quantum-safe path</div>
      <div class="ur"><span class="tile">{ICON['shield']}</span><span class="lab">ML-DSA / SLH-DSA<small>NIST-standardised</small></span><span class="chip good"><span class="dot"></span>Ready</span></div>
      <button class="btn">Migrate to a smart account<small>ERC-4337 · one signature upgrade</small></button>"""
    return card(head,body,'Checked against NIST post-quantum standards.')
def ui_nist():
    head=hdr('NIST',ICON['shield'],'✓','The standards already exist',[('FIPS 203 / 204 / 205',''),('Finalised 2024','ok')])
    body=f"""<div class="gl grn">Three post-quantum standards</div>
      <div class="ur"><span class="tile">{ICON['swap']}</span><span class="lab">ML-KEM<small>FIPS 203 · key exchange</small></span><span class="chip good">Standard</span></div>
      <div class="ur"><span class="tile">{ICON['pen']}</span><span class="lab">ML-DSA<small>FIPS 204 · signatures</small></span><span class="chip good">Standard</span></div>
      <div class="ur"><span class="tile">{ICON['shield']}</span><span class="lab">SLH-DSA<small>FIPS 205 · hash-based</small></span><span class="chip good">Standard</span></div>"""
    return card(head,body,'Standards are finalised. <b>Adoption is the early part.</b>')
def ui_eth():
    head=hdr('Ethereum',ICON['cube'],'⟠','A public, dated plan',[('Mainnet roadmap',''),('Goal · 2030','')])
    body="""<div class="gl">Roadmap · goal, not a guarantee</div>
      <div class="tl"><span class="yr">2024</span><span class="ev">NIST PQ standards finalised</span></div>
      <div class="tl"><span class="yr">2025-27</span><span class="ev">Account abstraction · PQ signatures</span></div>
      <div class="tl"><span class="yr">BIP-360</span><span class="ev">Bitcoin quantum-resistant address type</span></div>
      <div class="tl"><span class="yr">2030</span><span class="ev"><b>Goal:</b> post-quantum resistant</span></div>"""
    return card(head,body,'An agenda, not a guarantee.')
def ui_erc():
    head=hdr('Smart account',ICON['cube'],'0x','Post-quantum on Ethereum, today',[('ERC-4337',''),('InstaNodes','ok')])
    body=f"""<div class="gl grn">How it works</div>
      <div class="ur"><span class="tile">{ICON['cube']}</span><span class="lab">Smart account<small>ERC-4337</small></span><span class="chip good">Enabled</span></div>
      <div class="ur"><span class="tile">{ICON['shield']}</span><span class="lab">PQ signature verify<small>On-chain</small></span><span class="chip good">On-chain</span></div>
      <div class="ur cta"><span class="tile cy">{ICON['check']}</span><span class="lab">InstaNodes signatures<small>In production</small></span><span class="chip good"><span class="dot"></span>Live</span></div>"""
    return card(head,body,'Post-quantum signatures for Ethereum, today.')
def ui_qday():
    head=hdr('Q-day',ICON['cpu'],'⚛','What it takes to break a key',[('ECC-256',''),('BTC · ETH','')])
    body=f"""<div class="big">~1,000<small> logical qubits</small></div>
      <div class="ur"><span class="tile">{ICON['cpu']}</span><span class="lab">Physical qubits<small>Error-corrected</small></span><span class="chip bad">tens of thousands+</span></div>
      <div class="ur"><span class="tile">{ICON['target']}</span><span class="lab">Q-day estimate<small>When it arrives</small></span><span class="chip">~10 years</span></div>"""
    return card(head,body,'Threat today: <b>harvest now, decrypt later.</b>')
def ui_crypto():
    head=hdr('Cryptography',ICON['key'],'🔑','What protects every wallet',[('Public-key',''),('One-way function','')])
    body=f"""<div class="gl">The one-way maths</div>
      <div class="ur"><span class="tile">{ICON['arrow']}</span><span class="lab">Private key → public key<small>Fast to compute</small></span><span class="chip good">Easy</span></div>
      <div class="ur"><span class="tile">{ICON['shield']}</span><span class="lab">Public key → private key<small>Classically infeasible</small></span><span class="chip">Hard</span></div>
      <div class="bdry"><div class="ln"></div><span>Quantum changes this</span><div class="ln"></div></div>
      <div class="ur"><span class="tile red">{ICON['cpu']}</span><span class="lab">Shor's algorithm<small>Reverses the hard step</small></span><span class="chip bad">Breaks it</span></div>"""
    return card(head,body,'All wallet security rests on that one hard direction.')
def ui_hybrid():
    head=hdr('Hybrid signature',ICON['swap'],'+','Why not just switch?',[('Classical + PQ',''),('Transitional','')])
    body=f"""<div class="gl">Two signatures, side by side</div>
      <div class="ur"><span class="tile">{ICON['shield']}</span><span class="lab">Classical · secp256k1<small>Battle-tested</small></span><span class="chip good">Proven</span></div>
      <div class="ur"><span class="tile">{ICON['key']}</span><span class="lab">Post-quantum · ML-DSA<small>New, unproven at scale</small></span><span class="chip">New</span></div>
      <div class="bdry"><div class="ln"></div><span>Combined</span><div class="ln"></div></div>
      <div class="ur cta"><span class="tile cy">{ICON['check']}</span><span class="lab">One hybrid signature<small>Safe if either holds</small></span><span class="chip good"><span class="dot"></span>Belt + braces</span></div>"""
    return card(head,body,'Drop the classical one only when the new one is proven.')
def ui_founders():
    head=hdr('This week',ICON['check'],'✓','Start now, not at Q-day',[('3 steps',''),('Actionable','ok')])
    body="""<div class="gl">Do the right thing now</div>
      <div class="cl"><span class="bx"></span><span class="t">Map where you use cryptography</span></div>
      <div class="cl"><span class="bx"></span><span class="t">Identify quantum-vulnerable systems</span></div>
      <div class="cl"><span class="bx"></span><span class="t">Plan your post-quantum migration path</span></div>"""
    return card(head,body,'Know your system, in and out.')
UICARDS={'wallet':ui_wallet,'nist':ui_nist,'eth':ui_eth,'erc':ui_erc,'qday':ui_qday,'founders':ui_founders,'crypto':ui_crypto,'hybrid':ui_hybrid}
def bstat(d):
    # d = (number, unit, label, sub)
    return f'<div class="bstat"><div class="row"><span class="bn">{d[0]}</span><span class="un">{d[1]}</span></div><div class="bl">{d[2]}<small>{d[3]}</small></div></div>' if d else ''

def kline(d):
    # d = (big_html, sub) — showcase thesis line on footage, no subtitle pill
    return f'<div class="kline"><div class="big">{d[0]}</div><div class="sub">{d[1]}</div></div>' if d else ''

def stage(sc):
    k=sc['kind']; inner=''
    if k=='sting':
        inner=f'<video class="bg" src="antier-intro-2.4s.mp4" autoplay muted loop playsinline></video>'
    elif k=='qcard':
        hl=sc.get('hl','')
        h=sc['q']
        if hl: h=h.replace(hl,f'<span class="hl">{hl}</span>')
        inner=(f'<div class="qc"><div class="qglow"></div>'
               f'<svg class="qsmoke a" viewBox="0 0 1920 1080" preserveAspectRatio="none"><rect width="1920" height="1080" filter="url(#qsmk)"/></svg>'
               f'<svg class="qsmoke b" viewBox="0 0 1920 1080" preserveAspectRatio="none"><rect width="1920" height="1080" filter="url(#qsmk)"/></svg>'
               f'<div class="k">Question {sc["qn"]:02d}</div><h3>{h}</h3></div>')
    elif k=='statement':
        if sc.get('img'):
            inner=f'<img class="bg" src="{sc["img"]}"><div class="vtag">▶ animated graphic</div>'
        else:
            inner=f'<div class="sc"><div class="q"><div>{sc["l1"]}</div><div class="hl">{sc["l2"]}</div></div><div class="eb">{sc.get("eb","The threat")}</div></div>'
    elif k=='endcard':
        inner=f'<video class="bg" src="endcard-animated.mp4" autoplay muted loop playsinline></video>'
    elif k=='broll':
        media=(f'<video class="bg" src="{sc["vid"]}" poster="{sc["img"]}" autoplay muted loop playsinline></video>'
               if sc.get('vid') else f'<img class="bg" src="{sc["img"]}">')
        if sc.get('keyline'):
            inner=f'{media}<div class="vtag">▶ live motion</div>{bar()}{kline(sc.get("keyline"))}'
        else:
            inner=f'{media}<div class="vtag">▶ live motion</div>{bar()}{bstat(sc.get("stat"))}{cap(sc.get("cap"))}'
    elif k=='ui':
        caphtml=f'<div class="cap rt">{sc["cap"]}</div>' if sc.get("cap") else ''
        inner=(f'<div class="split"><div class="person"><img src="{sc["img"]}"></div>'
               f'{UICARDS[sc["ui"]]()}</div>'
               f'{caphtml}'
               f'<div class="splabel">40 / 60 · {sc["ui"]}</div>')
    elif k=='reveal':
        inner=f'<img class="bg" src="{sc["img"]}"><div class="vtag">▶ name reveal</div>'
    elif k=='fullgfx':
        inner=f'<img class="bg" src="{sc["img"]}"><div class="vtag">▶ {sc.get("vt","live motion")}</div>'
    else: # plain / lowerthird
        inner=f'<img class="bg" src="{sc["img"]}">{bar()}{cap(sc.get("cap"))}{lt(*sc["lt"]) if sc.get("lt") else ""}'
    return f'<div class="stage"><div class="n">{sc["n"]:02d}</div>{inner}</div>'

def scene_html(sc):
    _sweep='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h12"/><path d="M12 6l6 6-6 6"/></svg>'
    t=f'<div class="trans"><span class="tl">{_sweep}<b>{sc["trans"]}</b></span></div>' if sc.get('trans') else ''
    note=''
    if sc.get('note'): note=f'<div class="note{" r" if sc.get("noter") else ""}">{sc["note"]}</div>'
    return (f'{t}<div class="scene">{stage(sc)}'
            f'<div class="meta"><span class="tc">{sc["tc"]}</span>'
            f'<div class="mt"><b>{sc["title"]}</b><p>{sc["desc"]}</p></div></div>{note}</div>')

S=[]
def add(**k): S.append(k)
n=lambda: len(S)+1
# 1 sting
add(n=1,kind='sting',tc='0:00',trans='Open · logo sting',title='Antier intro sting (2.4s)',desc='Your 2.4s intro animation — white circle opens, the Antier mark (grid blocks + cyan dot) builds in the centre. No title-text card. (This is the START clip, not the end card.)')
# 2 host on her own side angle, carrying the hook + welcome
add(n=2,kind='plain',img='leeza_side.jpg',cap='Every wallet on blockchain is protected by one thing: a maths problem.',tc='0:02',trans='Cut to host · side angle',title='Host — Leeza side angle (VO hook)',desc='Straight after the sting we cut to Leeza on her own side-angle camera. She carries the cold-open hook and the welcome. This single camera holds until she names Shubham.')
# 3 host designation — 2s card, 5-8s in
add(n=3,kind='reveal',img='reveal_leeza.png',tc='0:08',trans='Name card · 2s takeover',title='Host designation — 2s card',desc='5-8s into her side-angle shot, the full-frame reveal card takes over for ~2 seconds (measured snapSettle entry, settles ~1.2s, brief hold), then cuts back to her. Clean cutout on the blue field, HOST ghost word, corner smoke. Her voice continues underneath.')
# 4 back on host, hook finishes into the welcome
add(n=4,kind='plain',img='leeza_side.jpg',cap='...it is a current, hot topic in the crypto industry. So, hi everyone, welcome to today\'s session.',tc='0:12',trans='Back to host',title='Host continues (side angle)',desc='Card out, back on Leeza. She finishes the hook and opens the session, right up to the moment she introduces the guest.')
# 5 cut to front two-shot exactly when she introduces Shubham
add(n=5,kind='plain',img='front_intro.jpg',cap='We have Shubham Gupta, head of the blockchain department at Antier, and our post-quantum engineer at InstaNodes.',tc='0:35',trans='Cut to FRONT angle',title='Front 2-shot — she introduces Shubham',desc='Exactly when she names him (0:35), cut to the front two-shot so we see both of them together for the introduction.')
# 6 guest card — 2s, 2-3s after the front cut
add(n=6,kind='reveal',img='reveal_shub.png',tc='0:38',trans='Name card · 2s takeover',title='Guest designation — 2s card',desc='2-3s after the front cut, the guest reveal card takes over for ~2 seconds, then back to the two-shot. Mirror of the host card: person right, name left, EXPERT ghost.')
add(n=5,kind='qcard',qn=1,q='Why is everyone in crypto talking about post-quantum?',hl='post-quantum?',tc='0:52',trans='0.4s blue wipe',title='Question 01',desc='Full-screen navy question card, keyword in cyan, wipes in.')
add(n=6,kind='plain',img='a1_shub.jpg',cap='Every cryptography is a maths problem.',tc='1:02',trans='Cut to answer',title='Answer 01',desc='Shubham single, alternating with 2-shot cutaways.')
add(n=6.5,kind='ui',ui='crypto',img='a1_shub.jpg',cap='Easy one way. Infeasible the other way, until quantum.',tc='1:20',trans='Card slides in',title='GRAPHIC — the one-way maths',desc='NEW graphic beat. 60/40 while he explains "a maths problem" — shows the public/private key asymmetry and that Shor reverses it. Turns an abstract sentence into a visual.')
add(n=6.7,kind='plain',img='front_120.jpg',cap=None,tc='2:10',trans='Soft cut (cross-dissolve)',title='Front 2-shot — rhythm',desc='FRONT ANGLE. Cut wide to both of them as he lands the point. Breaks up the singles and lets the room breathe before Q2.')
add(n=7,kind='qcard',qn=2,q='Is it real, or just a word out there?',hl='real,',tc='2:28',trans='0.4s blue wipe',title='Question 02',desc='Question card.')
add(n=8,kind='plain',img='a2_qubits.jpg',cap='Google has already built around 100 physical qubits.',tc='2:40',trans='Hard cut',title='Answer 02 — qubits',desc='The "lightning fast → milliseconds" clause is trimmed here (misconception).',note='EDIT: micro-cut removes "a minute becomes milliseconds" — covered by a 2-shot cutaway.')
add(n=8.5,kind='fullgfx',img='beat13_split.png',vt='live motion',tc='2:52',trans='Dip to navy',title='GRAPHIC — real quantum hardware (split)',desc='NEW. Split frame: your Getty "Quantum Computing" clip PLAYS on the right (feathered into the navy); all the text sits on the left — Antier chip, the "~100 qubits today" stat, the "tens of thousands to break a key" line, and the spoken caption. Proves "it is real" with the machine in motion, without text sitting on top of the footage.')
add(n=9,kind='qcard',qn=3,q='Is it only Bitcoin that is exposed?',hl='only Bitcoin',tc='4:05',trans='0.4s blue wipe',title='Question 03',desc='Question card.')
add(n=10,kind='ui',ui='wallet',img='secp_shub.jpg',cap='Every wallet in the market is vulnerable.',tc='4:15',trans='Card slides in',title='Hero beat — wallet vulnerability',desc='60/40: Shubham on 60%, enhanced wallet UI on 40%. Correct curves: secp256k1 (BTC/ETH) + Ed25519 (Solana).',note='EDIT: micro-cut removes "Solana also uses that [secp256k1]" — UI shows the correct curves instead.')
add(n=11,kind='plain',img='front_324.jpg',cap='There is a term in post-quantum: save now, decrypt later.',tc='5:24',trans='Cut to front angle',title='Key line — front 2-shot',desc='No card. He lands the "save now, decrypt later" term, so we cut to the front two-shot (different angle from his single) to give the line weight on the people.')
add(n=12,kind='qcard',qn=4,q='Is the industry doing anything about it?',hl='doing anything',tc='5:40',trans='0.4s blue wipe',title='Question 04',desc='Question card.')
add(n=13,kind='ui',ui='nist',img='nist_shub.jpg',cap='NIST has issued post-quantum-safe algorithms.',tc='5:48',trans='Card slides in',title='NIST standards',desc='60/40 + NIST card. Labelled finalised 2024 standards (fix for "early phases").')
add(n=14,kind='ui',ui='eth',img='eth_shub.jpg',cap="Ethereum's agenda: post-quantum resistant by 2030.",tc='6:30',trans='Card slides in',title='Ethereum 2030 roadmap',desc='60/40 + roadmap card. Framed as agenda, not a guarantee. BIP-360 (fix for "361").')
add(n=15,kind='qcard',qn=5,q='How prepared are you for the shift?',hl='prepared',tc='7:01',trans='0.4s blue wipe',title='Question 05',desc='Question card.')
add(n=16,kind='ui',ui='erc',img='erc_shub.jpg',cap='We built post-quantum signatures on ERC-4337.',tc='8:00',trans='Card slides in',title='ERC-4337 migration',desc='60/40 + migration card. InstaNodes smart-account approach.')
add(n=17,kind='qcard',qn=6,q='What does building for the quantum world involve?',hl='building',tc='8:26',trans='0.4s blue wipe',title='Question 06',desc='Question card.')
add(n=18,kind='ui',ui='qday',img='qday_shub.jpg',cap='To break an address: around 1,000 logical qubits.',tc='9:40',trans='Card slides in',title='Q-day stat',desc='60/40 + resource-estimate card. ~1,000 logical qubits (accurate); physical far higher.')
add(n=19,kind='qcard',qn=7,q='Why hybrid, not just switch the algorithm?',hl='hybrid,',tc='9:57',trans='0.4s blue wipe',title='Question 07',desc='Question card.')
add(n=20,kind='plain',img='q7_leeza.jpg',cap='The new algorithms are new. No one knows how they behave yet.',tc='10:04',trans='Cut to answer',title='Answer 07 — hybrid',desc='Shubham single + 2-shot. Hybrid rationale (correct industry stance).')
add(n=20.5,kind='ui',ui='hybrid',img='hybrid_shub.jpg',cap='So you run both. Safe if either one holds.',tc='10:22',trans='Card slides in',title='GRAPHIC — hybrid signature',desc='NEW graphic beat. 60/40 over SHUBHAM (UI cards only ever sit beside him, never Leeza) while he explains "why hybrid": classical secp256k1 (proven) + post-quantum ML-DSA (new) combined into one signature.')
add(n=21,kind='qcard',qn=8,q='Can other projects learn from this?',hl='learn',tc='11:02',trans='0.4s blue wipe',title='Question 08',desc='Question card.')
add(n=21.5,kind='broll',img='broll_nodes.jpg',vid='broll_nodes.mp4',keyline=('The whole <span class="cy">network</span><br>has to move.','not one wallet'),tc='11:12',trans='Dip to navy',title='GRAPHIC — network b-roll (plays)',desc='NEW. Getty "Nodes" clip (navy/cyan) PLAYS as a breather between three question cards. The thesis line is set as a large showcase statement (verbatim to audio), not a subtitle pill, so this reads as a point, not ordinary dialogue.')
add(n=22,kind='qcard',qn=9,q='Is there a roadmap or mantra to follow?',hl='mantra',tc='11:44',trans='0.4s blue wipe',title='Question 09',desc='Question card. Answer: "know your system, in and out."')
add(n=23,kind='qcard',qn=10,q='If Q-day is years away, why act today?',hl='act today?',tc='12:44',trans='0.4s blue wipe',title='Question 10',desc='Question card.')
add(n=24,kind='plain',img='front_790.jpg',cap='Why we need to move now is the same threat: save now, decrypt later.',tc='13:10',trans='Cut to front angle',title='Key line reprise — front 2-shot',desc='No card. He reprises "save now, decrypt later" as the reason to act now, so again we cut to the front two-shot (different angle) to mark the line on the people.')
add(n=25,kind='qcard',qn=11,q='What should founders do this week?',hl='this week?',tc='13:48',trans='0.4s blue wipe',title='Question 11',desc='Question card.')
add(n=26,kind='ui',ui='founders',img='founders_shub.jpg',cap='Understand your complete ecosystem.',tc='13:55',trans='Card slides in',title='Founder checklist',desc='60/40 + checklist card. The actionable close.')
add(n=27,kind='plain',img='front_close.jpg',cap='Thank you, Shubham. More sessions soon.',tc='14:35',trans='Hard cut',title='Close — front 2-shot',desc='Front two-shot for the sign-off so we see both of them as she thanks Shubham. No lower third — both were already named in the opener.')
add(n=28,kind='endcard',tc='14:50',trans='Frame draws in',title='Animated end card',desc='Your real antier.com end card — the glowing frame draws in. Not static.')

for i,s in enumerate(S): s['n']=i+1
body='\n'.join(scene_html(s) for s in S)
HTML=f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Full video storyboard — Leeza &amp; Shubham</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<svg width="0" height="0" style="position:absolute"><filter id="qsmk" x="-20%" y="-20%" width="140%" height="140%"><feTurbulence type="fractalNoise" baseFrequency="0.009 0.013" numOctaves="6" seed="7" stitchTiles="stitch" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0.004  0 0 0 0 0.03  0 0 0 0 0.09  1.25 0 0 0 -0.06"/></filter></svg>
<div class="wrap">
<header><h1>Post-Quantum Security — full video storyboard</h1>
<div class="sub">Leeza Singh &amp; Shubham Gupta · ~15 min · every beat, in order, with the real graded footage and the on-screen graphics. This is the whole video in image form, to approve before I render.</div>
<div class="bench"><span>{len(S)} beats</span><span>11 questions</span><span>8 UI graphic cards</span><span>3 b-roll graphics</span><span>questions = blue wipe</span><span>cards slide in · b-roll dips to navy</span><span>animated end card</span></div></header>
{body}
</div></body></html>"""
open(os.path.join(OUT,'index.html'),'w',encoding='utf-8').write(HTML)
print("storyboard written:",len(S),"scenes")
