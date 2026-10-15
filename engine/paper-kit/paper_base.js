// ===== paper cut-out engine (from reels/fde-paper), shared by the paper reels =====
﻿// ===== Paper cut-out reel: Forward Deployed Engineer (FDE) =====
const W = 1080, H = 1920, CX = 540;
const cv = document.getElementById('c'), ctx = cv.getContext('2d');

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const eo = t => 1 - Math.pow(1 - clamp(t), 3);
const eio = t => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const eback = t => { t = clamp(t); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');

const INK = '#2A2420', SKIN = '#E9B48C', HAIR = '#2B2118';
const P = { cream: '#F2E8D5', blue: '#D6E6F2', peach: '#F7D9C4', lav: '#E3DDF2', mint: '#D8EDD3', cork: '#C59D6E', navy: '#1E2A47', red: '#E0483E', green: '#3FA65B', yellow: '#F6D55C', pink: '#F3A6B8', sky: '#7CB7E8', orange: '#EF8D3C', white: '#FBF7EF', grey: '#9AA0A6', wood: '#B98656', dark: '#33415C' };
const HF = s => `${s}px "Patrick Hand", cursive`;
const BF = (w, s) => `${w} ${s}px "Baloo 2", sans-serif`;

// ---------- stop motion: everything moves on 12 fps steps with a little hand jitter ----------
let STEP = 0;
const FPS_STOP = 12;
const jit = (id, amt = 1.5) => (hash(STEP * 7.13 + id * 13.7) - 0.5) * 2 * amt;

// ---------- paper texture ----------
const TEX = document.createElement('canvas'); TEX.width = TEX.height = 512;
{
  const g = TEX.getContext('2d'), d = g.createImageData(512, 512);
  for (let i = 0; i < d.data.length; i += 4) { const v = 232 + Math.random() * 23; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
  g.putImageData(d, 0, 0);
  for (let i = 0; i < 900; i++) { g.strokeStyle = `rgba(150,140,125,${0.08 + Math.random() * 0.12})`; g.lineWidth = 0.6 + Math.random(); const x = Math.random() * 512, y = Math.random() * 512, a = Math.random() * 6.3, l = 4 + Math.random() * 14; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a + 0.5) * l / 2, y + Math.sin(a + 0.5) * l / 2, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke(); }
}
let TEXP = null;

// ---------- jagged cut-out paths ----------
function edgePts(pts, seed, amp, step) {
  const out = []; let i = 0;
  for (let e = 0; e < pts.length; e++) {
    const [x1, y1] = pts[e], [x2, y2] = pts[(e + 1) % pts.length], len = Math.hypot(x2 - x1, y2 - y1) || 1, n = Math.max(1, Math.round(len / step));
    const nx = -(y2 - y1) / len, ny = (x2 - x1) / len;
    for (let k = 0; k < n; k++) { const p = k / n, o = (hash(seed * 31.7 + i++) - 0.5) * 2 * amp; out.push([x1 + (x2 - x1) * p + nx * o, y1 + (y2 - y1) * p + ny * o]); }
  }
  return out;
}
function pathPts(pts) { ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]); ctx.closePath(); }
const jagPoly = (pts, seed = 1, amp = 1.8, step = 14) => () => pathPts(edgePts(pts, seed, amp, step));
const jagRect = (x, y, w, h, seed = 1, amp = 1.8) => jagPoly([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], seed, amp);
const jagCircle = (x, y, r, seed = 1, amp = 1.6) => () => { const n = Math.max(12, Math.round(r / 4)), pts = []; for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, rr2 = r + (hash(seed * 17 + i) - 0.5) * 2 * amp; pts.push([x + Math.cos(a) * rr2, y + Math.sin(a) * rr2]); } pathPts(pts); };

// fill a cut-out with colour, texture, shadow and a light paper edge
function paper(path, col, o = {}) {
  ctx.save(); ctx.shadowColor = `rgba(45,32,20,${o.sh ?? 0.3})`; ctx.shadowBlur = o.blur ?? 12; ctx.shadowOffsetX = o.sx ?? 3; ctx.shadowOffsetY = o.sy ?? 7;
  path(); ctx.fillStyle = col; ctx.fill(); ctx.restore();
  ctx.save(); path(); ctx.clip(); ctx.globalCompositeOperation = 'multiply'; ctx.globalAlpha *= o.tex ?? 0.6; ctx.fillStyle = TEXP; ctx.fillRect(-3000, -3000, 7000, 7000); ctx.restore();
  ctx.save(); path(); ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 1.5; ctx.stroke(); ctx.restore();
}
function ink(s, x, y, font, col = INK, align = 'center', a = 1) { if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.font = font; ctx.fillStyle = col; ctx.textAlign = align; ctx.textBaseline = 'middle'; ctx.fillText(s, x, y); ctx.restore(); }
function tape(x, y, w, rot = 0) { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.globalAlpha *= 0.72; ctx.fillStyle = '#EADFB4'; pathPts(edgePts([[-w / 2, -16], [w / 2, -16], [w / 2, 16], [-w / 2, 16]], w + x, 2.2, 7)); ctx.fill(); ctx.restore(); }
// a paper tag with text, taped on
function tag(s, x, y, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate((o.rot ?? -0.03) + jit(x + y, 0.006)); const sc = o.s ?? 1; ctx.scale(sc, sc);
  const font = o.font || HF(o.size || 46); ctx.font = font; const w = ctx.measureText(s).width + (o.pad ?? 56), h = (o.size || 46) * 1.7;
  paper(jagRect(-w / 2, -h / 2, w, h, s.length + x), o.col || P.white);
  ink(s, 0, 2, font, o.ink || INK);
  if (o.tape !== false) tape(0, -h / 2, Math.min(120, w * 0.4), 0.05);
  ctx.restore();
}
function check(x, y, s, col, p = 1, lw = 9) { if (p <= 0) return; ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; const pts = [[-0.45, 0], [-0.12, 0.33], [0.5, -0.35]]; ctx.beginPath(); ctx.moveTo(x + pts[0][0] * s, y + pts[0][1] * s); const a1 = clamp(p * 2), a2 = clamp(p * 2 - 1); ctx.lineTo(x + lerp(pts[0][0], pts[1][0], a1) * s, y + lerp(pts[0][1], pts[1][1], a1) * s); if (a2 > 0) ctx.lineTo(x + lerp(pts[1][0], pts[2][0], a2) * s, y + lerp(pts[1][1], pts[2][1], a2) * s); ctx.stroke(); ctx.restore(); }
function cross(x, y, s, col, p = 1, lw = 12) { if (p <= 0) return; ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'round'; const a1 = clamp(p * 2), a2 = clamp(p * 2 - 1); ctx.beginPath(); ctx.moveTo(x - s / 2, y - s / 2); ctx.lineTo(x - s / 2 + s * a1, y - s / 2 + s * a1); if (a2 > 0) { ctx.moveTo(x + s / 2, y - s / 2); ctx.lineTo(x + s / 2 - s * a2, y - s / 2 + s * a2); } ctx.stroke(); ctx.restore(); }
function marker(pts, p, col = P.red, lw = 10) { if (p <= 0) return; ctx.save(); ctx.strokeStyle = col; ctx.globalAlpha *= 0.85; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; const n = Math.max(2, Math.floor(pts.length * clamp(p))); ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < n; i++) ctx.lineTo(pts[i][0], pts[i][1]); ctx.stroke(); ctx.restore(); }
const pop = (t, at, d = 0.35) => eback((t - at) / d);

// ---------- paper props ----------
function person(x, y, s, o = {}) {
  ctx.save(); ctx.translate(x + jit(x, 1.2), y + jit(y, 1.2)); ctx.rotate((o.rot || 0) + jit(x + 3, 0.012)); ctx.scale(s * (o.flip ? -1 : 1), s);
  const shirt = o.shirt || P.sky, seed = o.seed || 3;
  if (!o.sit) { paper(jagRect(-40, 58, 32, 120, seed), P.dark, { sh: 0.2 }); paper(jagRect(8, 58, 32, 120, seed + 1), P.dark, { sh: 0.2 }); }
  // arms
  for (const [sx, ang] of [[-1, o.armL ?? 0.25], [1, o.armR ?? 0.25]]) { ctx.save(); ctx.translate(sx * 54, -46); ctx.rotate(sx < 0 ? ang : -ang); paper(jagRect(-14, 0, 28, 104, seed + sx * 5), shirt, { sh: 0.2 }); paper(jagCircle(0, 108, 15, seed + sx), SKIN, { sh: 0.15 }); ctx.restore(); }
  paper(jagPoly([[-62, -66], [62, -66], [54, 70], [-54, 70]], seed + 9), shirt);
  paper(jagCircle(0, -122, 54, seed + 2), SKIN);
  paper(jagPoly([[-56, -128], [-50, -168], [-20, -186], [22, -186], [52, -166], [58, -126], [36, -150], [-30, -152]], seed + 4, 2.4, 10), HAIR, { sh: 0.15 });
  ctx.fillStyle = INK; for (const ex of [-19, 19]) { ctx.beginPath(); ctx.arc(ex, -118, 6, 0, 7); ctx.fill(); }
  ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.lineCap = 'round'; ctx.beginPath();
  if (o.mood === 'sad') ctx.arc(0, -82, 16, Math.PI * 1.15, Math.PI * 1.85); else if (o.mood === 'wow') { ctx.arc(0, -92, 9, 0, 7); } else ctx.arc(0, -104, 18, Math.PI * 0.15, Math.PI * 0.85);
  ctx.stroke();
  if (o.laptop) { paper(jagRect(-70, 10, 140, 90, seed + 7), '#C9CED6'); paper(jagRect(-90, 96, 180, 16, seed + 8), '#A9AFB8'); ctx.fillStyle = P.white; ctx.beginPath(); ctx.arc(0, 54, 9, 0, 7); ctx.fill(); }
  ctx.restore();
}
function desk(x, y, s, seed = 11) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  paper(jagRect(-200, 0, 400, 28, seed), P.wood); paper(jagRect(-180, 26, 22, 160, seed + 1), '#9C6E45'); paper(jagRect(158, 26, 22, 160, seed + 2), '#9C6E45');
  paper(jagRect(-110, -150, 220, 140, seed + 3), '#3A4256'); paper(jagRect(-96, -138, 196, 112, seed + 4), '#8FC3EE', { sh: 0 }); paper(jagRect(-16, -12, 32, 14, seed + 5), '#3A4256', { sh: 0.1 });
  ctx.restore();
}
function building(x, y, w, h, col, seed, kind = 'office') {
  paper(jagRect(x - w / 2, y - h, w, h, seed), col);
  if (kind === 'bank') { paper(jagPoly([[x - w / 2 - 20, y - h], [x, y - h - 90], [x + w / 2 + 20, y - h]], seed + 3), col); for (let i = 0; i < 4; i++) paper(jagRect(x - w / 2 + 24 + i * (w - 48) / 3.6, y - h + 30, 26, h - 60, seed + 10 + i), P.white, { sh: 0.12 }); }
  else for (let r = 0; r < Math.floor((h - 60) / 70); r++) for (let c = 0; c < 3; c++) paper(jagRect(x - w / 2 + 26 + c * (w - 52) / 3 + 6, y - h + 30 + r * 70, (w - 52) / 3 - 12, 44, seed + r * 3 + c), '#BFE0F7', { sh: 0.08 });
}
function sticky(x, y, s, col, label, rot, seed) {
  ctx.save(); ctx.translate(x + jit(seed, 1), y + jit(seed + 1, 1)); ctx.rotate(rot); ctx.scale(s, s);
  paper(jagPoly([[-150, -150], [150, -150], [150, 128], [128, 150], [-150, 150]], seed, 1.2, 18), col, { sy: 10, blur: 16 });
  paper(jagPoly([[128, 150], [150, 128], [126, 126]], seed + 2, 0.5), 'rgba(0,0,0,0.12)', { sh: 0 });
  ink(label, 0, -10, HF(78)); tape(0, -150, 140, -0.04);
  ctx.restore();
}
function stamp(s, x, y, p, rot = -0.22) {
  if (p <= 0) return; const sc = lerp(1.8, 1, clamp(p)); ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc); ctx.globalAlpha *= clamp(p * 2) * 0.92;
  ctx.globalCompositeOperation = 'multiply'; ctx.strokeStyle = P.red; ctx.lineWidth = 12; pathPts(edgePts([[-260, -78], [260, -78], [260, 78], [-260, 78]], 5, 3, 12)); ctx.stroke();
  ink(s, 0, 6, BF(800, 104), P.red); ctx.restore();
}


// ---------- timeline helpers shared by every paper reel ----------
let WORDS = [], LINES = [], T = {}, END = 45, SCN = [], SFX = [];
const A = {};
function wordAt(l, w, nth = 0) { const xs = LINES[l].words.filter(q => norm(q.w) === w); const x = xs[nth] || xs[0]; return x ? x.s : LINES[l].s; }
function cue(k, t, g = 1) { SFX.push({ k, t: +t.toFixed(3), g }); }
// one scene per scene label (first line with that label starts it); returns label -> [first line, last line]
function scenesFromLabels(ids, endPad = 2.4) {
  const first = {}, last = {};
  LINES.forEach((L, i) => { if (first[L.sc] === undefined) first[L.sc] = i; last[L.sc] = i; });
  SCN = ids.map((id, k) => ({ id, t0: k ? LINES[first[id]].s - 0.25 : 0, t1: k < ids.length - 1 ? LINES[first[ids[k + 1]]].s - 0.25 : 0 }));
  END = LINES[LINES.length - 1].e + endPad; SCN[SCN.length - 1].t1 = END;
  T.q = END + 10;
  SCN.slice(1).forEach(s => cue('paper', s.t0, 0.9)); cue('paper', 0.02, 0.8);
  return { first, last };
}
function loadLines(words) {
  TEXP = ctx.createPattern(TEX, 'repeat');
  WORDS = words; LINES = [];
  words.forEach(w => { if (!LINES[w.l]) LINES[w.l] = { s: w.s, e: w.e, words: [], sc: w.sc }; LINES[w.l].e = w.e; LINES[w.l].words.push(w); });
}
// a tag with the handle, used on every end card
function handle(ts, at) { const p = pop(ts, at, 0.4); if (p > 0) tag('@roheit.ai', CX, 1420, { size: 64, font: BF(800, 64), col: P.yellow, s: clamp(p) }); }
// big paper letters, one tile per character
function tiles(s2, x, y, size, cols, ts, at, gap = 0.08) {
  const ch = s2.split(''), w = size * 0.78, tot = ch.length * w; let n = 0;
  ch.forEach((c, i) => { if (c === ' ') return; const p = pop(ts, at + (n++) * gap, 0.3); if (p <= 0) return; const cx = x - tot / 2 + w * (i + 0.5);
    ctx.save(); ctx.translate(cx, y); ctx.rotate(((i * 37) % 7 - 3) * 0.02); ctx.scale(clamp(p), clamp(p));
    paper(jagRect(-w * 0.46, -size * 0.55, w * 0.92, size * 1.1, 900 + i + size), cols[i % cols.length], { sy: 10 }); ink(c, 0, size * 0.06, BF(800, size * 0.82), P.white); ctx.restore(); });
}

function sheet(col, seed) { paper(jagRect(-20, -20, W + 40, H + 40, seed, 4), col, { sh: 0.45, blur: 30, sx: -8, sy: 0, tex: 0.75 }); }
function floor(y, col) { paper(jagRect(-20, y, W + 40, H - y + 40, 77, 3), col, { sh: 0.15, sy: -4 }); }


// ---------- captions on a torn paper strip, highlighter on the current word ----------
function captions(t) {
  if (t > T.q - 0.3) return;
  let li = -1; for (let i = 0; i < LINES.length; i++) if (t >= LINES[i].s - 0.15 && t <= LINES[i].e + 0.25) li = i;
  if (li < 0) return;
  const L = LINES[li], a = clamp((t - L.s + 0.15) / 0.12) * clamp((L.e + 0.25 - t) / 0.12);
  let ws = L.words; if (ws.length > 9) { let ci = 0; ws.forEach((q, i) => { if (t >= q.s - 0.03) ci = i; }); const half = Math.ceil(ws.length / 2); ws = ci < half ? ws.slice(0, half) : ws.slice(half); }
  const font = BF(800, 60), maxW = 900, rows = [[]]; ctx.font = font; let w = 0; const sp = ctx.measureText(' ').width;
  ws.forEach(q => { const s = q.w + q.p, ww = ctx.measureText(s).width; if (w + ww > maxW && rows[rows.length - 1].length) { rows.push([]); w = 0; } rows[rows.length - 1].push({ q, s, ww }); w += ww + sp; });
  const widths = rows.map(r => r.reduce((s, x) => s + x.ww, 0) + sp * (r.length - 1)), bw = Math.max(...widths) + 70, bh = rows.length * 78 + 40, y0 = 1600 - bh / 2;
  let cur = null; L.words.forEach(q => { if (t >= q.s - 0.03) cur = q; });
  ctx.save(); ctx.globalAlpha = a; ctx.translate(CX, 0); ctx.rotate(-0.008);
  paper(jagRect(-bw / 2, y0, bw, bh, li * 7 + 3, 3), P.white, { sy: 6 });
  rows.forEach((row, r) => {
    let x = -widths[r] / 2; const y = y0 + 20 + 39 + r * 78;
    row.forEach(({ q, s, ww }) => {
      if (q === cur && t < q.e + 0.15) { ctx.save(); ctx.globalAlpha *= 0.85; ctx.fillStyle = P.yellow; pathPts(edgePts([[x - 8, y - 34], [x + ww + 8, y - 30], [x + ww + 6, y + 30], [x - 6, y + 34]], q.s * 100, 2, 10)); ctx.fill(); ctx.restore(); }
      ink(s, x + ww / 2, y + 4, font, t >= q.s - 0.03 ? INK : 'rgba(42,36,32,0.38)');
      x += ww + sp;
    });
  });
  ctx.restore();
}

// ---------- render: each scene is a new sheet slid on top of the last ----------
function render(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  STEP = Math.floor(t * FPS_STOP); const ts = STEP / FPS_STOP;
  ctx.fillStyle = '#2A2420'; ctx.fillRect(0, 0, W, H);
  let ci = 0; SCN.forEach((s, i) => { if (t >= s.t0) ci = i; });
  const s = SCN[ci], k = ci ? eio((ts - s.t0) / 0.42) : 1;
  if (ci && k < 1) { ctx.save(); SCENE[SCN[ci - 1].id](ts); ctx.restore(); }
  ctx.save();
  if (k < 1) { ctx.translate(lerp(W * 1.05, 0, k), lerp(-80, 0, k)); ctx.rotate(lerp(0.12, 0, k)); }
  SCENE[s.id](ts); ctx.restore();
  captions(t);
  const v = ctx.createRadialGradient(CX, 900, 600, CX, 900, 1300); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(30,20,10,0.35)'); ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  if (t > END - 0.35) { ctx.fillStyle = `rgba(0,0,0,${clamp((t - END + 0.35) / 0.35)})`; ctx.fillRect(0, 0, W, H); }
}
