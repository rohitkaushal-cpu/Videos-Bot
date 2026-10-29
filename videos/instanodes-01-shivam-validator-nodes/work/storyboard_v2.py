"""Storyboard v2 for Figma: stills from the delivered film + a Figma plugin that lays them out beside the v1 board.
    python -I -X utf8 work/storyboard_v2.py   -> work/sb2/*.jpg, E:/Downloads/InstaNodes storyboard v2 plugin/{manifest.json,code.js}
Run in Figma desktop: Plugins > Development > Import plugin from manifest... > pick manifest.json > run it in file
QKW0G67TZjbvpMYwvmsUDh. It builds "Storyboard v2 / InstaNodes / Shivam Pandya" right of frame 15917:30139 and renames that one v1."""
import base64, json, subprocess
from pathlib import Path
import imageio_ffmpeg

HERE = Path(__file__).parent.parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
TL = json.load(open(HERE / "film/timeline.json", encoding="utf8"))
MP4 = HERE / "renders/final.mp4"
OUT = HERE / "work/sb2"; OUT.mkdir(exist_ok=True)
PLUG = Path("E:/Downloads/InstaNodes storyboard v3 plugin"); PLUG.mkdir(exist_ok=True)

def spoken(a, b):
    return " ".join(c[2] for c in TL["captions"] if c[0] < b and c[1] > a)

def tc(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"

sp = TL["splits"]; cd = TL["cards"]; st = TL["statements"]; endIn = TL["END"] - TL["OUTRO_LEN"]
# (still time, range start, range end, beat, on screen)
B = [
    (2.8, 0, TL["INTRO"], "Intro: the Antier mark builds", "Antier blue. A giant square pulls back, the second meets it corner to corner, the cyan circle fills, then the squares fly into the t of the antier wordmark and the circle rolls into the i dot. Antier | InstaNodes lockup holds, then a four-band push reveals him (live footage, no frozen frame)."),
    (3.6, TL["INTRO"], st[0]["in"], "Shivam introduces himself", "Top bar: antier | INSTANODES logos left, www.instanodes.io right. Lower third: ink bar + violet block wipes on: Shivam Pandya / Product Manager, InstaNodes."),
    (7.0, st[0]["in"], TL["close"]["items"][0][1], "The problem", "Callout left of his face: Staking looks simple. Running a validator / is not."),
    (15.5, TL["close"]["items"][0][1], cd[0]["in"], "Three musts", "Callout stack builds on each word: Stay online. Stay up to date. Never sign the same block twice."),
    (18.6, cd[0]["in"], cd[0]["out"], "Card 01", "Prashant-style wipe (violet edge, ink panel), numeral 01, line rises word by word: Companies usually have / two options."),
    (22.0, cd[0]["out"], st[2]["in"], "The two options", "Callout wipes on (violet edge, ink box) left of his face: Build a DevOps team, or hand control / to a custodian."),
    (25.5, st[2]["in"], st[3]["in"], "The turn", "Callout: We came up / with a third."),
    (27.5, st[3]["in"], sp[0]["in"], "The InstaNodes answer", "Callout: InstaNodes runs the validator. / You keep your keys."),
    (35.0, sp[0]["in"], sp[0]["out"], "Split 1: One-Click dashboard", "60/40 split: the frame eases into a left inset (60%), the One-Click Nodes card rides in behind a violet edge (40%)."),
    (43.6, sp[1]["in"], TL["ui"][1]["in"], "Split 2: pick and check out", "Ethereum is picked on 'pick the network', the period knob slides on 'time period', checkout presses on 'checkout'."),
    (51.5, TL["ui"][1]["in"], sp[1]["out"], "Split 2: provisioned", "Steps tick on his words; the dedicated URL types out on 'dedicated URL'; badge: Under 10 minutes."),
    (55.5, sp[1]["out"], sp[2]["in"], "Your keys", "Full frame. Callout: You create the keys / on your side."),
    (61.5, sp[2]["in"], sp[2]["out"], "Split 3: the boundary", "Your side vs InstaNodes side. InstaNodes rows light on 'run the validator' and 'monitor'."),
    (64.6, cd[1]["in"], cd[1]["out"], "Card 02", "Wipe card 02: We keep the trade-offs / real and transparent."),
    (67.5, cd[1]["out"], sp[3]["in"], "Your responsibility", "Callout: You are responsible for / keeping your keys safe."),
    (73.0, sp[3]["in"], sp[3]["out"], "Split 4: network rules", "Minimum stake and waiting period columns light as he names them (figures from instanodes.io); 'Shown at selection'."),
    (79.5, cd[2]["in"], cd[2]["out"], "Card 03", "Wipe card 03: Agentic commerce / for AI agents."),
    (86.5, cd[2]["out"], sp[4]["in"], "Agents pay agents", "Callout: As AI agents do the real work, / they will need to pay each other."),
    (95.0, sp[4]["in"], sp[4]["out"], "Split 5: x402", "Agent A to Agent B. Log lines on his words (GET, 402, PAY, 200); the payment dot crosses on 'crypto'."),
    (99.0, sp[4]["out"], endIn, "Close", "Full frame, no graphics: learn more on the InstaNodes website."),
    (endIn + 2.6, endIn, TL["END"], "End card", "Antier blue returns in four bands. Antier (with tagline) | InstaNodes, 'Infrastructure that never sleeps', 'Learn more on our official website / www.instanodes.io'. Fade to black."),
]
panels = []
for i, (t, a, b, beat, scr) in enumerate(B, 1):
    if i not in (1, len(B)):
        t = (a + b) / 2
    jp = OUT / f"p{i:02d}.jpg"
    subprocess.run([FF, "-loglevel", "error", "-y", "-ss", f"{t:.2f}", "-i", str(MP4), "-frames:v", "1", "-vf", "scale=960:540",
                    "-q:v", "3", str(jp)], check=True)
    panels.append({"n": i, "tc": f"{tc(a)} to {tc(b)}", "beat": beat, "spoken": spoken(a, b) or "(no speech)", "screen": scr,
                   "img": base64.b64encode(jp.read_bytes()).decode()})

code = r"""
const P = __PANELS__;
const dec = b64 => { const s = atob(b64), u = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i); return u; };
(async () => {
  for (const f of [['Inter','Regular'],['Inter','Semi Bold'],['Inter','Bold']]) await figma.loadFontAsync({family: f[0], style: f[1]});
  let page = figma.root.children.find(p => p.name === 'Video Storyboards') || figma.currentPage;
  await figma.setCurrentPageAsync(page);
  const old = await figma.getNodeByIdAsync('15917:30139');
  if (old && !old.name.includes('v1')) old.name = 'Storyboard v1 (superseded) / InstaNodes / Shivam Pandya';
  const COLS = 4, PW = 960, GAP = 48, PAD = 80;
  const F = figma.createFrame(); F.name = 'Storyboard v3 / InstaNodes / Shivam Pandya';
  F.fills = [{type: 'SOLID', color: {r: .96, g: .95, b: .93}}];
  const T = (txt, size, style, col, w) => { const t = figma.createText(); t.fontName = {family: 'Inter', style}; t.fontSize = size;
    t.characters = txt; t.fills = [{type: 'SOLID', color: col}]; if (w) { t.textAutoResize = 'HEIGHT'; t.resize(w, t.height); } F.appendChild(t); return t; };
  const INK = {r: .051, g: .051, b: .063}, MUTE = {r: .46, g: .46, b: .49}, VIO = {r: .549, g: .18, b: 1};
  let h1 = T('InstaNodes: One-Click validator nodes, Shivam Pandya (v3)', 56, 'Bold', INK); h1.x = PAD; h1.y = PAD;
  let h2 = T('v3 after Rohit reviews of v1 and v2: Antier house opener, Prashant-style wipes, 60/40 splits, top-bar logos, one take (1054) with a denoised voice. 1:48, 1920x1080.', 26, 'Regular', MUTE, COLS * PW + (COLS - 1) * GAP);
  h2.x = PAD; h2.y = PAD + 80;
  let y0 = PAD + 170, rowH = [];
  const cells = [];
  for (let i = 0; i < P.length; i++) {
    const p = P[i], c = i % COLS, r = Math.floor(i / COLS), x = PAD + c * (PW + GAP);
    const img = figma.createRectangle(); img.resize(PW, 540); img.cornerRadius = 12;
    img.fills = [{type: 'IMAGE', scaleMode: 'FILL', imageHash: figma.createImage(dec(p.img)).hash}];
    F.appendChild(img);
    const a = T(String(p.n).padStart(2, '0') + '  ' + p.tc, 24, 'Semi Bold', VIO);
    const b = T(p.beat, 32, 'Bold', INK, PW);
    const s = T('Spoken: ' + p.spoken, 22, 'Regular', INK, PW);
    const o = T('On screen: ' + p.screen, 22, 'Regular', MUTE, PW);
    cells.push({r, x, img, a, b, s, o});
    const hgt = 540 + 20 + a.height + 8 + b.height + 12 + s.height + 10 + o.height;
    rowH[r] = Math.max(rowH[r] || 0, hgt);
  }
  const rowY = []; let yy = y0; rowH.forEach((h, r) => { rowY[r] = yy; yy += h + 70; });
  for (const c of cells) {
    let y = rowY[c.r]; c.img.x = c.x; c.img.y = y; y += 560;
    for (const t of [c.a, c.b, c.s, c.o]) { t.x = c.x; t.y = y; y += t.height + (t === c.a ? 8 : t === c.b ? 12 : 10); }
  }
  F.resize(PAD * 2 + COLS * PW + (COLS - 1) * GAP, yy + PAD - 70);
  if (old) { F.x = old.x + old.width + 300; F.y = old.y; } else { F.x = 0; F.y = 0; }
  page.appendChild(F);
  figma.viewport.scrollAndZoomIntoView([F]);
  figma.closePlugin('Storyboard v3 built: ' + P.length + ' panels');
})().catch(e => figma.closePlugin('Error: ' + e.message));
"""
(PLUG / "code.js").write_text(code.replace("__PANELS__", json.dumps(panels)), encoding="utf8")
(PLUG / "manifest.json").write_text(json.dumps({"name": "InstaNodes storyboard v3", "id": "instanodes-storyboard-v3", "api": "1.0.0",
                                                 "main": "code.js", "editorType": ["figma"]}, indent=1), encoding="utf8")
print(len(panels), "panels;", PLUG)
