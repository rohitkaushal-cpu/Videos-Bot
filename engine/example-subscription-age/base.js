// ===== engine: helpers, 3D camera, glow, type, captions, post =====
const W = 1080, H = 1920, CX = 540, CY = 960;
const cv = document.getElementById('c'), MAIN = cv.getContext('2d');
let ctx = MAIN;

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const eo = t => 1 - Math.pow(1 - clamp(t), 3);
const eo5 = t => 1 - Math.pow(1 - clamp(t), 5);
const ei = t => Math.pow(clamp(t), 3);
const eio = t => { t = clamp(t); return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
const eexpo = t => { t = clamp(t); return t === 1 ? 1 : 1 - Math.pow(2, -10 * t); };
const eback = t => { t = clamp(t); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const win = (t, a, b, fi = 0.5, fo = 0.5) => clamp((t - a) / fi) * clamp((b - t) / fo);
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const norm = w => w.toLowerCase().replace(/[^a-z0-9]/g, '');

const COL = {
  bg: '#02040A', cyan: '#4BE3FF', blue: '#3D7BFF', violet: '#8C62FF', amber: '#FFB547',
  green: '#3DF5A6', red: '#FF4D6A', white: '#EEF4FF', dim: '#7D8CA8', ink: '#0A1124', pink: '#FF5FD2',
};
function rgb(hex) { const n = parseInt(hex.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; }
const RGB = {};
function rgba(hex, a) { const c = RGB[hex] || (RGB[hex] = rgb(hex)); return `rgba(${c[0]},${c[1]},${c[2]},${a})`; }
function mix(h1, h2, k) { const a = rgb(h1), b = rgb(h2); return '#' + a.map((v, i) => Math.round(lerp(v, b[i], clamp(k))).toString(16).padStart(2, '0')).join(''); }

const F = {
  B: px => `800 ${px}px "Inter Tight"`,
  M: px => `700 ${px}px "Inter Tight"`,
  R: px => `500 ${px}px "Inter Tight"`,
  mono: px => `600 ${px}px "JetBrains Mono"`,
  monoL: px => `400 ${px}px "JetBrains Mono"`,
};

// ---------- glow sprites ----------
const GLOW = {};
function glowSprite(hex, core = 0.35) {
  const key = hex + core;
  if (GLOW[key]) return GLOW[key];
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, `rgba(255,255,255,1)`);
  gr.addColorStop(core * 0.4, rgba(hex, 0.95));
  gr.addColorStop(core, rgba(hex, 0.35));
  gr.addColorStop(0.7, rgba(hex, 0.07));
  gr.addColorStop(1, rgba(hex, 0));
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  return (GLOW[key] = c);
}
function softSprite(hex) {
  const key = 'soft' + hex;
  if (GLOW[key]) return GLOW[key];
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, rgba(hex, 1)); gr.addColorStop(0.35, rgba(hex, 0.45)); gr.addColorStop(1, rgba(hex, 0));
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  return (GLOW[key] = c);
}
function glow(x, y, r, hex, a = 1, core) {
  if (a <= 0.003 || r < 0.3) return;
  ctx.globalAlpha = Math.min(1, a); ctx.drawImage(glowSprite(hex, core), x - r, y - r, r * 2, r * 2);
}
function soft(x, y, r, hex, a = 1) {
  if (a <= 0.003 || r < 0.3) return;
  ctx.globalAlpha = Math.min(1, a); ctx.drawImage(softSprite(hex), x - r, y - r, r * 2, r * 2);
}
function additive(fn) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; fn(); ctx.restore(); }

// ---------- 3D ----------
// orbit camera: world -> translate(-target) -> yaw (Y) -> pitch (X) -> push by dist -> perspective
function cam(o) {
  const cyw = Math.cos(o.yaw || 0), syw = Math.sin(o.yaw || 0), cp = Math.cos(o.pitch || 0), sp = Math.sin(o.pitch || 0);
  const f = o.f || 1200, cx = o.cx ?? CX, cy = o.cy ?? CY, d = o.dist || 1000, tx = o.tx || 0, ty = o.ty || 0, tz = o.tz || 0;
  const P = (x, y, z) => {
    x -= tx; y -= ty; z -= tz;
    const x1 = x * cyw - z * syw, z1 = x * syw + z * cyw;
    const y1 = y * cp - z1 * sp, z2 = y * sp + z1 * cp + d;
    if (z2 < 8) return null;
    const s = f / z2;
    return { x: cx + x1 * s, y: cy + y1 * s, s, z: z2 };
  };
  P.d = d; return P;
}
function fibSphere(n, r, seed = 1) {
  const R = rng(seed), out = [];
  for (let i = 0; i < n; i++) {
    const y = 1 - (i + 0.5) / n * 2, rad = Math.sqrt(1 - y * y), th = i * 2.399963 + R() * 0.3;
    const rr = r * (0.92 + R() * 0.16);
    out.push([Math.cos(th) * rad * rr, y * rr, Math.sin(th) * rad * rr]);
  }
  return out;
}
function knn(pts, k) {
  const edges = new Set(), out = [];
  pts.forEach((p, i) => {
    const d = pts.map((q, j) => [j, (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2]).filter(a => a[0] !== i).sort((a, b) => a[1] - b[1]);
    for (let m = 0; m < k; m++) { const j = d[m][0], key = i < j ? i + '_' + j : j + '_' + i; if (!edges.has(key)) { edges.add(key); out.push([Math.min(i, j), Math.max(i, j)]); } }
  });
  return out;
}

// ---------- shapes ----------
function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
function glass(x, y, w, h, r, a = 1, { edge = COL.cyan, fill = 0.6, lw = 2, glowA = 0 } = {}) {
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a;
  const g = ctx.createLinearGradient(x, y, x, y + h);
  g.addColorStop(0, `rgba(22,34,66,${fill})`); g.addColorStop(1, `rgba(8,13,30,${fill + 0.15})`);
  rr(x, y, w, h, r); ctx.fillStyle = g; ctx.fill();
  const e = ctx.createLinearGradient(x, y, x + w, y + h);
  e.addColorStop(0, rgba(edge, 0.75)); e.addColorStop(0.5, rgba(edge, 0.18)); e.addColorStop(1, rgba(edge, 0.5));
  ctx.lineWidth = lw; ctx.strokeStyle = e; ctx.stroke();
  // top sheen
  const s = ctx.createLinearGradient(x, y, x, y + Math.min(h, 120));
  s.addColorStop(0, 'rgba(255,255,255,0.07)'); s.addColorStop(1, 'rgba(255,255,255,0)');
  rr(x + 2, y + 2, w - 4, Math.min(h, 120), r); ctx.fillStyle = s; ctx.fill();
  ctx.restore();
  if (glowA > 0) additive(() => { ctx.globalAlpha = glowA * a; ctx.lineWidth = 6; ctx.strokeStyle = rgba(edge, 0.35); rr(x, y, w, h, r); ctx.stroke(); });
}
function line(x1, y1, x2, y2, col, lw = 2, a = 1) {
  if (a <= 0) return;
  ctx.globalAlpha = a; ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
}
// glowing beam with a travelling highlight
function beam(x1, y1, x2, y2, hex, a = 1, lw = 2) {
  if (a <= 0) return;
  additive(() => {
    line(x1, y1, x2, y2, rgba(hex, 0.18), lw * 5, a);
    line(x1, y1, x2, y2, rgba(hex, 0.9), lw, a);
  });
}

// ---------- type ----------
const MW = new Map();
const wsp = font => { const m = /(\d+)px/.exec(font); return m ? Math.round(+m[1] * 0.14) + 'px' : '0px'; };
function mw(s, font, ls = 0) {
  const k = font + '|' + ls + '|' + s; let v = MW.get(k);
  if (v === undefined) { ctx.save(); ctx.font = font; ctx.letterSpacing = ls + 'px'; ctx.wordSpacing = wsp(font); v = ctx.measureText(s).width; ctx.restore(); MW.set(k, v); }
  return v;
}
function txt(s, x, y, font, { color = COL.white, alpha = 1, align = 'center', ls = 0, maxW = 0, fill } = {}) {
  if (alpha <= 0.003) return;
  ctx.save(); ctx.font = font; ctx.letterSpacing = ls + 'px'; ctx.wordSpacing = wsp(font); ctx.textAlign = align; ctx.textBaseline = 'alphabetic';
  ctx.globalAlpha = Math.min(1, alpha); ctx.fillStyle = fill || color;
  if (maxW) { const w = mw(s, font, ls); if (w > maxW) { ctx.translate(x, y); ctx.scale(maxW / w, maxW / w); ctx.fillText(s, 0, 0); ctx.restore(); return; } }
  ctx.fillText(s, x, y); ctx.restore();
}
// per-letter kinetic reveal; returns the drawn width
function reveal(s, x, y, font, t, t0, { color = COL.white, fill, stagger = 0.022, dur = 0.55, ls = 0, align = 'center', t1 = 1e9, out = 0.45, maxW = 980, rise = 46, alpha = 1, blurIn = true } = {}) {
  if (t < t0 - 0.05 || t > t1 + out + 0.1 || alpha <= 0) return 0;
  let w = mw(s, font, ls), sc = 1;
  if (maxW && w > maxW) sc = maxW / w;
  const x0 = align === 'center' ? x - w * sc / 2 : align === 'right' ? x - w * sc : x;
  ctx.save(); ctx.translate(x0, y); ctx.scale(sc, sc);
  ctx.font = font; ctx.letterSpacing = ls + 'px'; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
  const n = s.length, oa = t > t1 ? 1 - eo((t - t1) / out) : 1;
  for (let i = 0; i < n; i++) {
    const ch = s[i]; if (ch === ' ') continue;
    const p = eo5((t - t0 - i * stagger) / dur);
    if (p <= 0) continue;
    const xi = mw(s.slice(0, i), font, ls);
    ctx.globalAlpha = clamp(p * 1.4) * oa * alpha;
    ctx.fillStyle = fill || color;
    const dy = (1 - p) * rise + (t > t1 ? -eo((t - t1) / out) * 20 : 0);
    ctx.fillText(ch, xi, dy);
  }
  ctx.restore();
  return w * sc;
}
function grad(x0, y0, x1, y1, stops) { const g = ctx.createLinearGradient(x0, y0, x1, y1); stops.forEach(([o, c]) => g.addColorStop(o, c)); return g; }
const HERO = () => grad(0, 0, 900, 0, [[0, '#FFFFFF'], [0.55, '#CFF6FF'], [1, COL.cyan]]);

// headline block: array of {s, at, font, color, fill}; stacks downward from y
function headline(rows, t, y, t1, { gap = 92, align = 'center', x = CX } = {}) {
  rows.forEach((r, i) => reveal(r.s, x, y + i * (r.gap || gap), r.font || F.B(78), t, r.at, { t1: r.t1 ?? t1, align, fill: r.fill, color: r.color || COL.white, ls: r.ls ?? -1, stagger: r.stagger ?? 0.02, maxW: r.maxW || 960 }));
}
// small uppercase label
function kicker(s, x, y, t, t0, t1, col = COL.cyan, size = 26) {
  reveal(s, x, y, F.mono(size), t, t0, { t1, color: col, ls: 6, stagger: 0.012, rise: 18 });
}

// ---------- icons (unit box 100, centered) ----------
function icon(name, x, y, s, col, a = 1, lw = 5) {
  if (a <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(s / 100, s / 100); ctx.globalAlpha = a;
  ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const P = () => ctx.beginPath(), S = () => ctx.stroke();
  switch (name) {
    case 'user': P(); ctx.arc(0, -16, 17, 0, 7); S(); P(); ctx.arc(0, 44, 36, Math.PI * 1.12, Math.PI * 1.88); S(); break;
    case 'app': rr(-26, -42, 52, 84, 10); S(); P(); ctx.moveTo(-8, 32); ctx.lineTo(8, 32); S(); rr(-16, -28, 32, 30, 4); S(); break;
    case 'rpc': P(); ctx.arc(0, 0, 30, 0, 7); S(); P(); ctx.moveTo(-46, 0); ctx.lineTo(-30, 0); ctx.moveTo(30, 0); ctx.lineTo(46, 0); ctx.moveTo(0, -46); ctx.lineTo(0, -30); ctx.moveTo(0, 30); ctx.lineTo(0, 46); S(); P(); ctx.arc(0, 0, 9, 0, 7); ctx.fill(); break;
    case 'node': P(); ctx.moveTo(0, -40); ctx.lineTo(36, -20); ctx.lineTo(36, 22); ctx.lineTo(0, 42); ctx.lineTo(-36, 22); ctx.lineTo(-36, -20); ctx.closePath(); S(); P(); ctx.moveTo(-36, -20); ctx.lineTo(0, 0); ctx.lineTo(36, -20); ctx.moveTo(0, 0); ctx.lineTo(0, 42); S(); break;
    case 'chain': for (const dx of [-30, 0, 30]) { rr(dx - 12, -12, 24, 24, 4); S(); } P(); ctx.moveTo(-18, 0); ctx.lineTo(-12, 0); ctx.moveTo(12, 0); ctx.lineTo(18, 0); S(); break;
    case 'data': P(); ctx.ellipse(0, -28, 32, 11, 0, 0, 7); S(); P(); ctx.moveTo(-32, -28); ctx.lineTo(-32, 28); ctx.ellipse(0, 28, 32, 11, 0, Math.PI, 0, true); ctx.lineTo(32, -28); S(); P(); ctx.ellipse(0, 0, 32, 11, 0, 0, Math.PI); S(); break;
    case 'shield': P(); ctx.moveTo(0, -42); ctx.lineTo(34, -28); ctx.lineTo(32, 6); ctx.quadraticCurveTo(26, 30, 0, 44); ctx.quadraticCurveTo(-26, 30, -32, 6); ctx.lineTo(-34, -28); ctx.closePath(); S(); P(); ctx.moveTo(-13, 0); ctx.lineTo(-3, 11); ctx.lineTo(15, -10); S(); break;
    case 'server': for (const dy of [-30, -2, 26]) { rr(-38, dy - 11, 76, 22, 5); S(); P(); ctx.arc(24, dy, 3.5, 0, 7); ctx.fill(); P(); ctx.moveTo(-26, dy); ctx.lineTo(4, dy); S(); } break;
    case 'monitor': rr(-42, -32, 84, 58, 7); S(); P(); ctx.moveTo(-30, 2); ctx.lineTo(-14, 2); ctx.lineTo(-6, -16); ctx.lineTo(6, 16); ctx.lineTo(14, -2); ctx.lineTo(30, -2); S(); P(); ctx.moveTo(-14, 40); ctx.lineTo(14, 40); S(); break;
    case 'validator': P(); ctx.moveTo(0, -42); ctx.lineTo(38, 0); ctx.lineTo(0, 42); ctx.lineTo(-38, 0); ctx.closePath(); S(); P(); ctx.moveTo(-14, 0); ctx.lineTo(-3, 11); ctx.lineTo(16, -11); S(); break;
    case 'wallet': rr(-40, -28, 80, 58, 9); S(); P(); ctx.moveTo(-40, -14); ctx.lineTo(30, -14); S(); rr(14, -2, 28, 20, 6); S(); P(); ctx.arc(24, 8, 3.5, 0, 7); ctx.fill(); P(); ctx.moveTo(-30, -28); ctx.lineTo(18, -42); ctx.lineTo(24, -28); S(); break;
    case 'swap': P(); ctx.moveTo(-32, -14); ctx.lineTo(30, -14); ctx.moveTo(16, -28); ctx.lineTo(30, -14); ctx.lineTo(16, 0); S(); P(); ctx.moveTo(32, 16); ctx.lineTo(-30, 16); ctx.moveTo(-16, 2); ctx.lineTo(-30, 16); ctx.lineTo(-16, 30); S(); break;
    case 'game': P(); ctx.moveTo(-26, -20); ctx.lineTo(26, -20); ctx.quadraticCurveTo(44, -20, 46, 4); ctx.quadraticCurveTo(48, 30, 32, 28); ctx.lineTo(20, 14); ctx.lineTo(-20, 14); ctx.lineTo(-32, 28); ctx.quadraticCurveTo(-48, 30, -46, 4); ctx.quadraticCurveTo(-44, -20, -26, -20); S(); P(); ctx.moveTo(-26, -4); ctx.lineTo(-14, -4); ctx.moveTo(-20, -10); ctx.lineTo(-20, 2); S(); P(); ctx.arc(18, -6, 3.5, 0, 7); ctx.arc(28, 2, 3.5, 0, 7); ctx.fill(); break;
    case 'store': P(); ctx.moveTo(-40, -14); ctx.lineTo(-32, -38); ctx.lineTo(32, -38); ctx.lineTo(40, -14); ctx.closePath(); S(); P(); ctx.moveTo(-34, -14); ctx.lineTo(-34, 38); ctx.lineTo(34, 38); ctx.lineTo(34, -14); S(); rr(-12, 10, 24, 28, 3); S(); break;
    case 'bank': P(); ctx.moveTo(-42, -16); ctx.lineTo(0, -40); ctx.lineTo(42, -16); ctx.closePath(); S(); for (const dx of [-28, -9, 9, 28]) { P(); ctx.moveTo(dx, -8); ctx.lineTo(dx, 26); S(); } P(); ctx.moveTo(-44, 36); ctx.lineTo(44, 36); S(); break;
    case 'cloud': P(); ctx.moveTo(-30, 26); ctx.arc(-26, 8, 18, Math.PI * 0.5, Math.PI * 1.45); ctx.arc(-2, -10, 24, Math.PI * 1.1, Math.PI * 1.95); ctx.arc(26, 6, 20, Math.PI * 1.45, Math.PI * 0.5); ctx.closePath(); S(); break;
    case 'globe': P(); ctx.arc(0, 0, 38, 0, 7); S(); P(); ctx.ellipse(0, 0, 16, 38, 0, 0, 7); S(); P(); ctx.moveTo(-38, 0); ctx.lineTo(38, 0); ctx.moveTo(-32, -18); ctx.lineTo(32, -18); ctx.moveTo(-32, 18); ctx.lineTo(32, 18); S(); break;
    case 'check': P(); ctx.moveTo(-22, 2); ctx.lineTo(-6, 18); ctx.lineTo(24, -16); S(); break;
    case 'layers': for (const dy of [14, 0, -14]) { P(); ctx.moveTo(-38, dy); ctx.lineTo(0, dy - 20); ctx.lineTo(38, dy); ctx.lineTo(0, dy + 20); ctx.closePath(); S(); } break;
  }
  ctx.restore();
}

// ---------- isometric ----------
const ISO = { c: Math.cos(Math.PI / 6), s: Math.sin(Math.PI / 6) };
function iso(ox, oy, u, v, z, k = 1) { return [ox + (u - v) * ISO.c * k, oy + (u + v) * ISO.s * k - z * k]; }
function slab(ox, oy, w, h, col, a = 1, { k = 1, top = 0.35, detail = null, t = 0, edgeA = 1 } = {}) {
  if (a <= 0) return;
  const hw = w / 2;
  const p = (u, v, z) => iso(ox, oy, u, v, z, k);
  const A = p(-hw, -hw, h), B = p(hw, -hw, h), C = p(hw, hw, h), D = p(-hw, hw, h);
  const B0 = p(hw, -hw, 0), C0 = p(hw, hw, 0), D0 = p(-hw, hw, 0);
  ctx.save(); ctx.globalAlpha = a;
  // right face
  ctx.beginPath(); ctx.moveTo(...B); ctx.lineTo(...C); ctx.lineTo(...C0); ctx.lineTo(...B0); ctx.closePath();
  ctx.fillStyle = grad(B[0], B[1], C0[0], C0[1], [[0, rgba(col, 0.32)], [1, 'rgba(6,10,24,0.9)']]); ctx.fill();
  // left face
  ctx.beginPath(); ctx.moveTo(...D); ctx.lineTo(...C); ctx.lineTo(...C0); ctx.lineTo(...D0); ctx.closePath();
  ctx.fillStyle = grad(D[0], D[1], C0[0], C0[1], [[0, rgba(col, 0.22)], [1, 'rgba(4,7,18,0.95)']]); ctx.fill();
  // top
  ctx.beginPath(); ctx.moveTo(...A); ctx.lineTo(...B); ctx.lineTo(...C); ctx.lineTo(...D); ctx.closePath();
  ctx.fillStyle = grad(A[0], A[1], C[0], C[1], [[0, rgba(col, top + 0.15)], [1, rgba(col, top * 0.35)]]); ctx.fill();
  ctx.restore();
  if (detail) { ctx.save(); ctx.globalAlpha = a; detail(p, hw, h); ctx.restore(); }
  additive(() => {
    ctx.globalAlpha = a * edgeA; ctx.lineWidth = 2; ctx.strokeStyle = rgba(col, 0.95);
    ctx.beginPath(); ctx.moveTo(...A); ctx.lineTo(...B); ctx.lineTo(...C); ctx.lineTo(...D); ctx.closePath(); ctx.stroke();
    ctx.globalAlpha = a * edgeA * 0.7; ctx.beginPath(); ctx.moveTo(...D); ctx.lineTo(...D0); ctx.lineTo(...C0); ctx.lineTo(...B0); ctx.lineTo(...B); ctx.moveTo(...C); ctx.lineTo(...C0); ctx.stroke();
    ctx.globalAlpha = a * edgeA * 0.25; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(...A); ctx.lineTo(...B); ctx.lineTo(...C); ctx.lineTo(...D); ctx.closePath(); ctx.stroke();
  });
}

// ---------- background ----------
const DUST = (() => { const R = rng(42); return Array.from({ length: 260 }, () => [R() * 2 - 1, R() * 2 - 1, R(), R()]); })();
let NEB = [COL.blue, COL.violet, COL.cyan];
function background(t, { tint = null, dust = 1, neb = 1 } = {}) {
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, '#03060F'); g.addColorStop(0.55, '#040816'); g.addColorStop(1, '#02030A');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const cols = tint || NEB;
  additive(() => {
    soft(CX + Math.sin(t * 0.07) * 260, 520 + Math.cos(t * 0.05) * 140, 900, cols[0], 0.10 * neb);
    soft(CX + Math.cos(t * 0.06 + 2) * 300, 1300 + Math.sin(t * 0.045) * 160, 1000, cols[1], 0.09 * neb);
    soft(CX + Math.sin(t * 0.09 + 4) * 200, 960, 600, cols[2], 0.05 * neb);
    if (dust > 0) for (let i = 0; i < DUST.length; i++) {
      const d = DUST[i], z = 0.25 + d[2] * 0.75;
      const x = ((d[0] * 700 + t * 9 * z) % 1400 + 1400) % 1400 - 160;
      const y = ((d[1] * 1100 - t * 14 * z) % 2200 + 2200) % 2200 - 140;
      const tw = 0.4 + 0.6 * Math.sin(t * (0.8 + d[3]) + i);
      glow(x, y, 3 + z * 7, d[3] > 0.7 ? COL.violet : COL.cyan, (0.10 + 0.22 * z) * tw * dust);
    }
  });
}

// ---------- captions ----------
let CAPS = [];
function buildCaptions(words) {
  CAPS = []; let cur = [];
  const flush = () => { if (cur.length) CAPS.push(cur); cur = []; };
  words.forEach((w, i) => {
    const nxt = words[i + 1];
    if (cur.length && nxt === undefined) { }
    cur.push(w);
    const p = w.p || '';
    const lineEnd = !nxt || nxt.l !== w.l;
    const len = cur.reduce((a, x) => a + x.w.length + 1, 0);
    const nlen = nxt ? nxt.w.length + 1 : 0;
    const lastOfLine = nxt && (!words[i + 2] || words[i + 2].l !== nxt.l) && nxt.w.length <= 6;
    if (lineEnd || /[.?!]/.test(p) || (p === ',' && len >= 14) || (len + nlen > 28 && !lastOfLine)) flush();
  });
  flush();
  CAPS = CAPS.map((ws, i) => {
    const nx = CAPS[i + 1];
    const s = ws[0].s - 0.08, lastE = ws[ws.length - 1].e;
    const e = nx ? Math.min(nx[0].s - 0.08, lastE + 0.7) : lastE + 1.0;
    return { ws, s, e };
  });
}
let CAP_HIDE = () => 0;
function captions(t) {
  const c = CAPS.find(c => t >= c.s && t < c.e);
  if (!c) return;
  const hide = CAP_HIDE(t); if (hide >= 1) return;
  const a = clamp((t - c.s) / 0.12) * clamp((c.e - t) / 0.15) * (1 - hide);
  const font = F.M(48), sp = mw(' ', font);
  // wrap into lines of max 880px
  const rows = [[]]; let wsum = 0;
  c.ws.forEach(w => {
    const ww = mw(w.w + (w.p && w.p !== '...' ? w.p : w.p), font);
    if (wsum + ww > 880 && rows[rows.length - 1].length) { rows.push([]); wsum = 0; }
    rows[rows.length - 1].push([w, ww]); wsum += ww + sp;
  });
  const y0 = lerp(1800, 1488, rkK(t)) - (rows.length - 1) * 60;
  // legibility band
  ctx.save(); ctx.globalAlpha = a * 0.85;
  ctx.fillStyle = grad(0, y0 - 130, 0, y0 + rows.length * 66 + 40, [[0, 'rgba(2,4,10,0)'], [0.45, 'rgba(2,4,10,0.55)'], [1, 'rgba(2,4,10,0)']]);
  ctx.fillRect(0, y0 - 130, W, rows.length * 66 + 170); ctx.restore();
  rows.forEach((r, ri) => {
    const tw = r.reduce((s, [, ww]) => s + ww, 0) + sp * (r.length - 1);
    let x = CX - tw / 2;
    r.forEach(([w, ww]) => {
      const on = t >= w.s - 0.03, now = on && t < w.e + 0.05;
      const k = eo((t - w.s + 0.03) / 0.14);
      const col = now ? COL.cyan : on ? COL.white : 'rgba(238,244,255,0.38)';
      txt(w.w + (w.p || ''), x, y0 + ri * 66 - (on ? k * 0 : 0), font, { align: 'left', color: col, alpha: a });
      x += ww + sp;
    });
  });
}

// ---------- post ----------
const bloomA = document.createElement('canvas'); bloomA.width = 270; bloomA.height = 480;
const bloomB = document.createElement('canvas'); bloomB.width = 135; bloomB.height = 240;
const bA = bloomA.getContext('2d'), bB = bloomB.getContext('2d');
const GRAIN = [];
for (let k = 0; k < 6; k++) {
  const c = document.createElement('canvas'); c.width = 540; c.height = 960;
  const g = c.getContext('2d'), id = g.createImageData(540, 960), R = rng(100 + k);
  for (let i = 0; i < id.data.length; i += 4) { const v = R() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
  g.putImageData(id, 0, 0); GRAIN.push(c);
}
function post(t, { bloom = 0.85, fade = 1 } = {}) {
  ctx.save(); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  bA.globalCompositeOperation = 'copy'; bA.filter = 'blur(5px)'; bA.drawImage(cv, 0, 0, 270, 480);
  bB.globalCompositeOperation = 'copy'; bB.filter = 'blur(6px)'; bB.drawImage(bloomA, 0, 0, 135, 240);
  ctx.globalCompositeOperation = 'lighter';
  ctx.globalAlpha = 0.38 * bloom; ctx.drawImage(bloomA, 0, 0, W, H);
  ctx.globalAlpha = 0.45 * bloom; ctx.drawImage(bloomB, 0, 0, W, H);
  // vignette
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  const v = ctx.createRadialGradient(CX, CY, 420, CX, CY, 1250);
  v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.62)');
  ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  // grain
  ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = 0.07;
  ctx.drawImage(GRAIN[Math.floor(t * 24) % 6], 0, 0, W, H);
  ctx.globalCompositeOperation = 'source-over';
  if (fade < 1) { ctx.globalAlpha = 1 - fade; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); }
  ctx.restore();
}
