# -*- coding: utf-8 -*-
"""Animated 40/60 UI cards for the Leeza & Shubham render.

Each card is the EXACT storyboard card (same CSS/markup as scripts/build_storyboard.py), sized to the
left panel of the 40/60 layout. Entrance animation is driven deterministically by a ?t=MS query param
through the Web Animations API (seek + pause), so plain headless Chrome --screenshot can capture any
frame. We render the ENTRANCE as 30fps PNG frames (card slides in, rows stagger up, meter fills, big
number counts up); the beat composite then holds the final frame for the rest of the shot.

    python -I -X utf8 card_render.py <name> <out_dir>      # one card -> out_dir/<name>_000.png ...
    python -I -X utf8 card_render.py all <out_dir>

Panel geometry matches .split .ui in build_storyboard.py: left 3%, top 4.2%, width 37%, height 91.6%
of a 1920x1080 frame -> 710 x 989 px at (58, 45). Rendered at device-scale-factor 2 for crispness.
"""
import os, sys, subprocess, shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).parent
SB = Path(r"C:\Users\Rohit-ATR456\AppData\Local\Temp\claude\a361d6b5e9404c4f\78d2b4b8-bd94-4bef-a646-52231aa5b58e\scratchpad\sb_img")
LOGO = SB / "antier-full.svg"
FPS = 30
ENTRANCE_MS = 780            # entrance length; frames = ceil(ENTRANCE_MS/1000*FPS)+1
PW, PH = 710, 989            # panel px in a 1920x1080 frame

CHROME = None
for c in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
          r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"]:
    if os.path.exists(c):
        CHROME = c; break
# Keep Chrome's scratch (scoped_dir*) off C: — redirect its TEMP to an E: folder and wipe it after.
CHROME_TMP = Path(r"E:\Antier-Video\leeza-shubham\_chrometemp_cards")
shutil.rmtree(CHROME_TMP, ignore_errors=True); CHROME_TMP.mkdir(parents=True, exist_ok=True)
CHROME_ENV = {**os.environ, "TEMP": str(CHROME_TMP), "TMP": str(CHROME_TMP)}
CHROME_QUIET = ["--no-first-run","--disable-breakpad","--disable-crash-reporter","--disable-features=Crashpad"]
import atexit; atexit.register(lambda: shutil.rmtree(CHROME_TMP, ignore_errors=True))

ROOT_VARS = ("--ink:#0A1628;--navy:#022446;--cy:#0C9EDA;--cy2:#49C4F2;--mut:#5E7088;--line:#E6EBF2;"
             "--red:#C0362C;--redbg:#FBE7E5;--grn:#0C7CB0;--grnbg:#E3F4FB;--ok:#1C9E6A;")

# ---- card CSS (copied from build_storyboard.py .ui rules) ----
CARD_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{background:transparent}
body{font-family:'Inter','Segoe UI',system-ui,sans-serif;color:var(--ink);line-height:1.5;-webkit-font-smoothing:antialiased}
.ui{position:relative;width:%(PW)spx;height:%(PH)spx;background:#fff;border-radius:16px;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 10px 30px rgba(0,0,0,.45)}
.ui .uhead{flex:none;padding:7%% 7%% 5.5%%;border-bottom:1px solid #EEF1F5}
.ui .umid{flex:1 1 auto;min-height:0;display:flex;flex-direction:column;justify-content:center;padding:4%% 7%%}
.ui .ufoot{flex:none;padding:5.5%% 7%%;border-top:1px solid #EEF1F5;background:#FAFBFC}
.ui .ufoot .fn{font-size:12px;color:#7a8a9c;font-weight:600;line-height:1.4}
.ui .ufoot .fn b{color:var(--ink)}
.ui .uh{display:flex;align-items:center;gap:7px}
.ui .uh .av{margin-left:auto;width:26px;height:26px;border-radius:50%%;background:var(--ink);color:#fff;font-size:10px;font-weight:700;display:grid;place-items:center}
.ui .brand{display:flex;align-items:center;gap:9px}
.ui .brand .mk{width:26px;height:26px;border-radius:7px;background:var(--ink);display:grid;place-items:center}
.ui .brand .mk svg{width:15px;height:15px}
.ui .brand b{font-weight:800;font-size:16px;color:var(--ink);letter-spacing:-.01em}
.ui .uhl{font-size:19px;font-weight:800;color:var(--ink);letter-spacing:-.018em;margin:4%% 0 3%%;line-height:1.15}
.ui .chips{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:1%%}
.ui .chips span{font-size:10.5px;font-weight:600;color:#5E7088;background:#F2F5F8;border:1px solid #E6EBF2;border-radius:999px;padding:4px 10px}
.ui .chips span.ok::before{content:"";display:inline-block;width:5px;height:5px;border-radius:50%%;background:var(--ok);margin-right:5px;vertical-align:1px}
.ui .btn{display:block;width:100%%;text-align:left;background:var(--cy);color:#fff;border:none;border-radius:11px;padding:13px 44px 13px 16px;font-size:15px;font-weight:700;margin-top:4%%;box-shadow:0 10px 24px rgba(12,158,218,.3);position:relative}
.ui .btn small{display:block;font-weight:500;font-size:12px;color:rgba(255,255,255,.88);margin-top:2px}
.ui .btn::after{content:"\\2192";position:absolute;right:16px;top:50%%;transform:translateY(-50%%);font-size:19px}
.ui .gl{font-size:11.5px;font-weight:700;color:#8593A4;margin:4%% 0 1.5%%;letter-spacing:.005em}
.ui .gl.red{color:#C0362C} .ui .gl.grn{color:var(--grn)}
.ui .ur{display:flex;align-items:center;gap:9px;padding:2.6%% 0}
.ui .ur .tile{width:28px;height:28px;border-radius:8px;background:#11161F;flex:none;display:grid;place-items:center;color:#fff;font-size:11px;font-weight:700}
.ui .ur .tile svg{width:15px;height:15px;display:block}
.ui .ur .tile.red{background:#C0362C} .ui .ur .tile.cy{background:var(--cy)}
.ui .ur .lab{font-size:14px;color:var(--ink);line-height:1.18;font-weight:600}
.ui .ur .lab small{display:block;color:#90a0b2;font-size:11px;font-weight:500;letter-spacing:.01em}
.ui .ur .chip{margin-left:auto;font-size:10.5px;font-weight:700;padding:4px 10px;border-radius:999px;background:#EEF1F5;color:#5E7088;white-space:nowrap;align-self:flex-start;margin-top:2px}
.ui .ur .chip.bad{background:var(--redbg);color:var(--red)}
.ui .ur .chip.good{background:var(--grnbg);color:var(--grn)}
.ui .ur .chip .dot{display:inline-block;width:6px;height:6px;border-radius:50%%;background:var(--ok);margin-right:5px;vertical-align:1px}
.ui .ur.cta{background:#F1FAFE;border:1.5px solid var(--cy);border-radius:11px;padding:3.6%% 4%%;margin-top:2.5%%;box-shadow:0 6px 18px rgba(12,158,218,.14)}
.ui .ur.cta .lab{font-size:13px}
.ui .ur.off{opacity:.4}
.ui .bdry{display:flex;align-items:center;gap:10px;margin:3.5%% 0 1.5%%}
.ui .bdry .ln{flex:1;border-top:1px solid #E6EBF2}
.ui .bdry span{font-size:10.5px;font-weight:600;color:#A7B2C0}
.ui .meter{height:8px;border-radius:999px;background:#EEF1F5;overflow:hidden;margin:5%% 0 1.4%%}
.ui .meter i{display:block;height:100%%;width:82%%;background:linear-gradient(90deg,#E8663B,#C0362C);border-radius:999px}
.ui .mlab{display:flex;justify-content:space-between;font-size:10.5px;color:#90a0b2;font-weight:600}
.ui .mlab .hi{color:var(--red);font-weight:800}
.ui .big{font-size:52px;font-weight:800;letter-spacing:-.03em;color:var(--ink);line-height:.98;margin:4%% 0 1%%}
.ui .big small{display:block;font-size:15px;color:var(--cy);font-weight:800;letter-spacing:.06em;text-transform:uppercase;margin-top:4px}
.ui .cl{display:flex;align-items:flex-start;gap:9px;padding:3.6%% 0;border-bottom:1px solid #F0F3F7}
.ui .cl .bx{width:20px;height:20px;border:2px solid var(--cy);border-radius:5px;flex:none;margin-top:1px}
.ui .cl .t{font-size:14px;color:var(--ink);line-height:1.25}
.ui .foot{font-size:11px;color:#90a0b2;font-weight:600;padding-top:4%%;margin-top:3%%;border-top:1px solid #F0F3F7}
.ui .tl{display:flex;gap:9px;padding:3.2%% 0}
.ui .tl .yr{font-family:'JetBrains Mono',monospace;font-size:12px;font-weight:700;color:var(--cy);flex:none;width:58px}
.ui .tl .ev{font-size:13.5px;color:var(--ink);line-height:1.2}
""" % {"PW": PW, "PH": PH}

ANTIER = '<img src="antier-full.svg">'
def _svg(p): return f'<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
ICON = {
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
    return (f'<div class="uh"><div class="brand"><span class="mk">{mark}</span><b>{name}</b></div><span class="av">{av}</span></div>'
            f'<div class="uhl">{headline}</div>{ch}')

def ui_wallet():
    head=hdr('Wallet',ICON['key'],'0x','Is this wallet quantum-safe?',
             [('Ethereum \u00b7 Mainnet',''),('Scan complete','ok')])+'<div class="meter"><i></i></div><div class="mlab"><span>Quantum exposure</span><span class="hi">High</span></div>'
    body=f"""<div class="gl red">Exposed today</div>
      <div class="ur"><span class="tile red">{ICON['key']}</span><span class="lab">secp256k1 keys<small>Bitcoin \u00b7 Ethereum \u00b7 L2s</small></span><span class="chip bad">Vulnerable</span></div>
      <div class="ur"><span class="tile red">{ICON['key']}</span><span class="lab">Ed25519 keys<small>Solana</small></span><span class="chip bad">Vulnerable</span></div>
      <div class="bdry"><div class="ln"></div><span>Quantum boundary</span><div class="ln"></div></div>
      <div class="gl grn">Quantum-safe path</div>
      <div class="ur"><span class="tile">{ICON['shield']}</span><span class="lab">ML-DSA / SLH-DSA<small>NIST-standardised</small></span><span class="chip good"><span class="dot"></span>Ready</span></div>
      <button class="btn">Migrate to a smart account<small>ERC-4337 \u00b7 one signature upgrade</small></button>"""
    return card(head,body,'Checked against NIST post-quantum standards.')
def ui_nist():
    head=hdr('NIST',ICON['shield'],'\u2713','The standards already exist',[('FIPS 203 / 204 / 205',''),('Finalised 2024','ok')])
    body=f"""<div class="gl grn">Three post-quantum standards</div>
      <div class="ur"><span class="tile">{ICON['swap']}</span><span class="lab">ML-KEM<small>FIPS 203 \u00b7 key exchange</small></span><span class="chip good">Standard</span></div>
      <div class="ur"><span class="tile">{ICON['pen']}</span><span class="lab">ML-DSA<small>FIPS 204 \u00b7 signatures</small></span><span class="chip good">Standard</span></div>
      <div class="ur"><span class="tile">{ICON['shield']}</span><span class="lab">SLH-DSA<small>FIPS 205 \u00b7 hash-based</small></span><span class="chip good">Standard</span></div>"""
    return card(head,body,'Standards are finalised. <b>Adoption is the early part.</b>')
def ui_eth():
    head=hdr('Ethereum',ICON['cube'],'\u27e0','A public, dated plan',[('Mainnet roadmap',''),('Goal \u00b7 2030','')])
    body="""<div class="gl">Roadmap \u00b7 goal, not a guarantee</div>
      <div class="tl"><span class="yr">2024</span><span class="ev">NIST PQ standards finalised</span></div>
      <div class="tl"><span class="yr">2025-27</span><span class="ev">Account abstraction \u00b7 PQ signatures</span></div>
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
    head=hdr('Q-day',ICON['cpu'],'\u269b','What it takes to break a key',[('ECC-256',''),('BTC \u00b7 ETH','')])
    body=f"""<div class="big" data-count="1000" data-pre="~" data-suf=""><small> logical qubits</small></div>
      <div class="ur"><span class="tile">{ICON['cpu']}</span><span class="lab">Physical qubits<small>Error-corrected</small></span><span class="chip bad">tens of thousands+</span></div>
      <div class="ur"><span class="tile">{ICON['target']}</span><span class="lab">Q-day estimate<small>When it arrives</small></span><span class="chip">~10 years</span></div>"""
    return card(head,body,'Threat today: <b>harvest now, decrypt later.</b>')
def ui_crypto():
    head=hdr('Cryptography',ICON['key'],'\U0001f511','What protects every wallet',[('Public-key',''),('One-way function','')])
    body=f"""<div class="gl">The one-way maths</div>
      <div class="ur"><span class="tile">{ICON['arrow']}</span><span class="lab">Private key \u2192 public key<small>Fast to compute</small></span><span class="chip good">Easy</span></div>
      <div class="ur"><span class="tile">{ICON['shield']}</span><span class="lab">Public key \u2192 private key<small>Classically infeasible</small></span><span class="chip">Hard</span></div>
      <div class="bdry"><div class="ln"></div><span>Quantum changes this</span><div class="ln"></div></div>
      <div class="ur"><span class="tile red">{ICON['cpu']}</span><span class="lab">Shor's algorithm<small>Reverses the hard step</small></span><span class="chip bad">Breaks it</span></div>"""
    return card(head,body,'All wallet security rests on that one hard direction.')
def ui_hybrid():
    head=hdr('Hybrid signature',ICON['swap'],'+','Why not just switch?',[('Classical + PQ',''),('Transitional','')])
    body=f"""<div class="gl">Two signatures, side by side</div>
      <div class="ur"><span class="tile">{ICON['shield']}</span><span class="lab">Classical \u00b7 secp256k1<small>Battle-tested</small></span><span class="chip good">Proven</span></div>
      <div class="ur"><span class="tile">{ICON['key']}</span><span class="lab">Post-quantum \u00b7 ML-DSA<small>New, unproven at scale</small></span><span class="chip">New</span></div>
      <div class="bdry"><div class="ln"></div><span>Combined</span><div class="ln"></div></div>
      <div class="ur cta"><span class="tile cy">{ICON['check']}</span><span class="lab">One hybrid signature<small>Safe if either holds</small></span><span class="chip good"><span class="dot"></span>Belt + braces</span></div>"""
    return card(head,body,'Drop the classical one only when the new one is proven.')
def ui_founders():
    head=hdr('This week',ICON['check'],'\u2713','Start now, not at Q-day',[('3 steps',''),('Actionable','ok')])
    body=f"""<div class="gl">Do the right thing now</div>
      <div class="cl"><div class="bx"></div><div class="t">Inventory every signature scheme you depend on</div></div>
      <div class="cl"><div class="bx"></div><div class="t">Move to ERC-4337 smart accounts (upgradeable keys)</div></div>
      <div class="cl"><div class="bx"></div><div class="t">Add a post-quantum signature in hybrid mode</div></div>"""
    return card(head,body,'Understand your complete ecosystem, in and out.')

UICARDS={'wallet':ui_wallet,'nist':ui_nist,'eth':ui_eth,'erc':ui_erc,'qday':ui_qday,
         'crypto':ui_crypto,'hybrid':ui_hybrid,'founders':ui_founders}

# JS: build entrance animations with WAAPI, seek to ?t, pause; update data-count numbers.
ANIM_JS = """
<script>
const T = +(new URLSearchParams(location.search).get('t')||0);
function ease(x){return 1-Math.pow(1-x,3);}   // easeOutCubic
window.addEventListener('load',()=>{
  const ui=document.querySelector('.ui');
  // card slide-in
  ui.animate([{opacity:0,transform:'translateX(34px)'},{opacity:1,transform:'none'}],
             {duration:520,easing:'cubic-bezier(.22,.9,.3,1)',fill:'both'});
  // stagger rows
  const rows=[...document.querySelectorAll('.ui .umid > *')];
  rows.forEach((el,i)=>el.animate([{opacity:0,transform:'translateY(13px)'},{opacity:1,transform:'none'}],
             {duration:380,delay:120+i*70,easing:'cubic-bezier(.22,.9,.3,1)',fill:'both'}));
  // meter fill
  const m=document.querySelector('.ui .meter i');
  if(m){const w=getComputedStyle(m).width; m.animate([{width:'0px'},{width:w}],{duration:720,delay:260,easing:'cubic-bezier(.22,.9,.3,1)',fill:'both'});}
  // seek + pause all
  document.getAnimations().forEach(a=>{a.currentTime=T;a.pause();});
  // count-up numbers (deterministic from T)
  document.querySelectorAll('.big[data-count]').forEach(b=>{
    const n=+b.dataset.count, pre=b.dataset.pre||'', suf=b.dataset.suf||'';
    const p=Math.max(0,Math.min(1,(T-260)/800)); const v=Math.round(n*ease(p));
    const sm=b.querySelector('small'); b.firstChild? b.insertBefore(document.createTextNode(''),b.firstChild):0;
    b.childNodes[0].nodeType===3 ? b.childNodes[0].textContent=pre+v.toLocaleString()+suf : 0;
  });
  document.title='READY';
});
</script>"""

def page(name):
    body = UICARDS[name]()
    return (f'<!doctype html><html><head><meta charset="utf-8">'
            f'<style>:root{{{ROOT_VARS}}}{CARD_CSS}</style></head>'
            f'<body>{body}{ANIM_JS}</body></html>')

def render_card(name, out_dir):
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    # local serving dir so the logo + card html sit together
    work = out / f"_html_{name}"; work.mkdir(exist_ok=True)
    shutil.copy(LOGO, work / "antier-full.svg")
    html = work / f"{name}.html"
    html.write_text(page(name), encoding="utf-8")
    nframes = int(round(ENTRANCE_MS/1000*FPS)) + 1
    def one(i):
        t = round(i*1000/FPS)
        png = out / f"{name}_{i:03d}.png"
        ud = CHROME_TMP / f"_ud_{name}_{i}"   # unique profile per frame so parallel Chromes don't collide
        subprocess.run([CHROME,"--headless=new","--disable-gpu","--no-sandbox","--hide-scrollbars",
            "--force-device-scale-factor=2","--default-background-color=00000000",
            f"--window-size={PW},{PH}","--virtual-time-budget=1500",f"--user-data-dir={ud}",*CHROME_QUIET,
            f"--screenshot={png}", f"file:///{html.as_posix()}?t={t}"],
            capture_output=True, env=CHROME_ENV)
        shutil.rmtree(ud, ignore_errors=True)
    with ThreadPoolExecutor(max_workers=10) as ex:
        list(ex.map(one, range(nframes)))
    print(f"{name}: {nframes} frames -> {out}")
    return nframes

if __name__ == "__main__":
    name, out_dir = sys.argv[1], sys.argv[2]
    if name == "all":
        for n in UICARDS: render_card(n, out_dir)
    else:
        render_card(name, out_dir)
