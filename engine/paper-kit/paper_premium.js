// ===== paper_premium.js: opt-in premium layer for the paper reels =====
// Load AFTER paper_base.js and BEFORE story.js (setup_premium.py wires this in). paper_base.js itself is untouched:
// this file re-points a few of its functions at runtime (paper, sheet, floor, handle, scenesFromLabels, render),
// so only reels built with setup_premium.py get the premium look.
//
// Adds: a virtual camera (auto push/drift per shot + cam.focus punch-ins), depth layers with parallax and
// depth-scaled cast shadows, richer paper grain and cut edges, a warm key light + vignette that follow the camera,
// near-layer paper dust, and paper-world transitions (slide, rise, tear, whip, turn) instead of hard cuts.
// Captions and the @handle are drawn in screen space: the camera never moves or zooms them.

const PREMIUM = { dust: true, grain: 0.075, light: 1, vignette: 1 };
const PY = 820;                                   // camera pivot height (zooms grow away from here; keeps y>1450 safe)
const DEPTHS = {
  back:  { d: 0.55, shf: 0.8, sha: 0.9 },         // the sheet
  floor: { d: 0.85, shf: 0.8, sha: 0.9 },         // floor strip (close to mid so props stay planted)
  mid:   { d: 1.0,  shf: 1.0, sha: 1.0 },         // people, props (default)
  fg:    { d: 1.15, shf: 1.65, sha: 0.92 },       // tags, cards, stickers: float above the props
  near:  { d: 1.4,  shf: 2.4, sha: 0.75 },        // dust, out-of-focus scraps
  ui:    { d: 0,    shf: 1.0, sha: 1.0 },         // screen space (captions, handle)
};
let LAYER = DEPTHS.ui, LAYER_NAME = 'ui', BASE = null;
let CAM = { ox: 0, oy: 0, z: 1 }, LIGHT = { sx: 0, sy: 0 };
const PEASE = t => 0.5 - 0.5 * Math.cos(Math.PI * clamp(t));     // sine in/out: slow, sickness-free

// ---------- depth layers ----------
function applyCam(d) {
  const z = 1 + (CAM.z - 1) * d;
  ctx.translate(CX, PY); ctx.scale(z, z); ctx.translate(-CX - CAM.ox * d, -PY - CAM.oy * d);
}
// switch the drawing layer; call at the top level of a scene function (not inside your own ctx.save/translate)
function layer(name) {
  LAYER = DEPTHS[name] || DEPTHS.mid; LAYER_NAME = DEPTHS[name] ? name : 'mid';
  if (!BASE) return;
  ctx.setTransform(BASE);
  if (LAYER_NAME !== 'ui') applyCam(LAYER.d);
}
// draw fn on a layer, then return to the layer you were on
function onLayer(name, fn) { const prev = LAYER_NAME; layer(name); fn(); layer(prev); }

// ---------- richer paper texture (neutral grey around 128, applied with soft-light: grain both ways, colours stay rich) ----------
const TEX2 = document.createElement('canvas'); TEX2.width = TEX2.height = 768;
{
  const N = 768, g = TEX2.getContext('2d'), d = g.createImageData(N, N);
  let sd = 9; const rnd = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
  const lf = (cell) => { const n = Math.ceil(N / cell) + 1, v = []; for (let i = 0; i < n * n; i++) v.push(rnd() - 0.5); return (x, y) => { const gx = x / cell, gy = y / cell, ix = Math.floor(gx), iy = Math.floor(gy), fx = gx - ix, fy = gy - iy, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy); const a = v[iy * n + ix], b = v[iy * n + ix + 1], c = v[(iy + 1) * n + ix], e = v[(iy + 1) * n + ix + 1]; return lerp(lerp(a, b, sx), lerp(c, e, sx), sy); }; };
  const m1 = lf(96), m2 = lf(24), m3 = lf(6);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const v = 128 + m1(x, y) * 26 + m2(x, y) * 16 + m3(x, y) * 12 + (rnd() - 0.5) * 22, i = (y * N + x) * 4;
    d.data[i] = v + 2; d.data[i + 1] = v; d.data[i + 2] = v - 3; d.data[i + 3] = 255;
  }
  g.putImageData(d, 0, 0);
  for (let i = 0; i < 2600; i++) {                // fibres: mostly light (pulp), some dark
    const lt = rnd() < 0.62; g.strokeStyle = lt ? `rgba(255,255,250,${0.12 + rnd() * 0.22})` : `rgba(40,30,20,${0.08 + rnd() * 0.14})`;
    g.lineWidth = 0.5 + rnd() * 1.1; const x = rnd() * N, y = rnd() * N, a = rnd() * 6.3, l = 5 + rnd() * 26;
    g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a + 0.6) * l / 2, y + Math.sin(a + 0.6) * l / 2, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
  }
  for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(60,45,30,${0.15 + rnd() * 0.25})`; g.beginPath(); g.arc(rnd() * N, rnd() * N, 0.6 + rnd() * 1.4, 0, 7); g.fill(); }
}
const TEXP2 = ctx.createPattern(TEX2, 'repeat');
// film-like grain for the whole frame
const GRN = document.createElement('canvas'); GRN.width = GRN.height = 256;
{ const g = GRN.getContext('2d'), d = g.createImageData(256, 256); for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (Math.random() - 0.5) * 90; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } g.putImageData(d, 0, 0); }
const GRNP = ctx.createPattern(GRN, 'repeat');
const PREM_OFF = document.createElement('canvas'); PREM_OFF.width = W; PREM_OFF.height = H; const PREM_OFFX = PREM_OFF.getContext('2d');

// ---------- paper(): depth-scaled shadow that follows the light, soft-light grain, embossed cut edge ----------
paper = function (path, col, o = {}) {
  const L = LAYER, f = L.shf, ga = ctx.globalAlpha;
  ctx.save();
  ctx.shadowColor = `rgba(40,26,14,${(o.sh ?? 0.3) * L.sha})`; ctx.shadowBlur = (o.blur ?? 12) * f;
  ctx.shadowOffsetX = ((o.sx ?? 3) + LIGHT.sx) * f; ctx.shadowOffsetY = ((o.sy ?? 7) + LIGHT.sy) * f;
  path(); ctx.fillStyle = col; ctx.fill(); ctx.restore();
  const solid = typeof col === 'string' && col[0] === '#';
  ctx.save(); path(); ctx.clip();
  ctx.globalCompositeOperation = 'soft-light'; ctx.globalAlpha = ga * Math.min(1, (o.tex ?? 0.6) * 1.15); ctx.fillStyle = TEXP2; ctx.fillRect(-3000, -3000, 7000, 7000);
  if (solid) {                                       // paper thickness: light rim top-left, shade rim bottom-right
    ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = ga; ctx.lineWidth = 3.2;
    ctx.translate(1.6, 2); path(); ctx.strokeStyle = 'rgba(255,250,235,0.30)'; ctx.stroke();
    ctx.translate(-3.2, -4); path(); ctx.strokeStyle = 'rgba(55,35,18,0.17)'; ctx.stroke();
  }
  ctx.restore();
  ctx.save(); path(); ctx.strokeStyle = 'rgba(255,255,255,0.32)'; ctx.lineWidth = 1.3; ctx.stroke(); ctx.restore();
};

// sheet and floor always go on their own depth, then drawing continues on the layer you were on
const _sheetBase = sheet, _floorBase = floor;
sheet = function (col, seed) { const prev = LAYER_NAME; layer('back'); _sheetBase(col, seed); layer(prev === 'back' ? 'mid' : prev); };
floor = function (y, col) { const prev = LAYER_NAME; layer('floor'); _floorBase(y, col); layer(prev === 'floor' || prev === 'back' ? 'mid' : prev); };
// the handle is queued and drawn in screen space after the light, never moved by the camera
let HANDLE_Q = null; const _handleBase = handle;
handle = function (ts, at) { HANDLE_Q = [ts, at]; };

// an out-of-focus paper scrap on the near layer (use sparingly, at the frame edges)
function scrap(x, y, w, h, col, seed = 5, blur = 5, rot = 0.2) {
  onLayer('near', () => { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.filter = `blur(${blur}px)`; paper(jagRect(-w / 2, -h / 2, w, h, seed, 3), col, { sh: 0.25 }); ctx.filter = 'none'; ctx.restore(); });
}

// ---------- camera + transition requests (called from story.js init, after scenesFromLabels) ----------
let TREQ = [], CUTS = [], FOC = [], SHOT_OV = [], PLAN = null;
const TKINDS = ['slide', 'tear', 'whip', 'turn', 'rise', 'tear', 'whip', 'turn', 'slide', 'rise'];
const TDUR = { slide: 0.5, rise: 0.5, tear: 0.55, whip: 0.42, turn: 0.6, cut: 0 };
const TSFX = { slide: 'tr_slide', rise: 'tr_slide', tear: 'tr_tear', whip: 'tr_whip', turn: 'tr_turn', cut: 'tr_none' };
const cam = {
  // look toward (x, y) and zoom (1.04 to 1.15) from time `at`, hold `dur` seconds, then ease back
  focus(x, y, zoom = 1.1, at = 0, dur = 1.5, o = {}) { const f = { x, y, z: clamp(zoom, 1, 1.25), at, dur, inT: o.in ?? 0.55, outT: o.out ?? 0.8 }; FOC.push(f); if (o.sound !== false) cue('swish', Math.max(0, at - 0.05), 0.35 + (f.z - 1) * 3); PLAN = null; return f; },
  // override the automatic move of the shot running at time `at`: mode 'push' | 'pull' | 'driftL' | 'driftR' | 'rise' | 'still', or explicit {z0,z1,x0,x1,y0,y1}
  shot(at, mode) { SHOT_OV.push({ at, mode }); PLAN = null; },
};
// a transition inside a scene, at the exact time your `if (ts < X)` branch switches sheets
function cut(at, kind) { kind = kind || ['rise', 'tear'][CUTS.length % 2]; const c = { k: TSFX[kind] || 'tr_slide', t: +Math.max(0, at).toFixed(3), g: 1 }; SFX.push(c); CUTS.push({ at, kind, cut: true, c }); PLAN = null; }
// choose the transition into a scene: trans('old', 'whip')
function trans(id, kind) { const r = TREQ.find(q => q.id === id); if (r) { r.kind = kind; r.c.k = TSFX[kind] || 'tr_slide'; } PLAN = null; }

const _sflBase = scenesFromLabels;
scenesFromLabels = function (ids, endPad) {
  const r = _sflBase(ids, endPad);
  for (let i = SFX.length - 1; i >= 0; i--) if (SFX[i].k === 'paper' && SFX[i].t > 0.05) SFX.splice(i, 1);   // transitions bring their own sounds
  TREQ = SCN.slice(1).map((s, k) => { const kind = TKINDS[k % TKINDS.length], c = { k: TSFX[kind], t: +s.t0.toFixed(3), g: 1 }; SFX.push(c); return { id: s.id, at: s.t0, kind, c }; });
  PLAN = null; return r;
};

const MODES = {
  push:   { z0: 1.0,  z1: 1.065, x0: 0,   x1: 0,   y0: 8,   y1: -10 },
  pull:   { z0: 1.065, z1: 1.01, x0: 0,   x1: 0,   y0: -8,  y1: 6 },
  driftL: { z0: 1.04, z1: 1.05,  x0: 22,  x1: -22, y0: 0,   y1: -4 },
  driftR: { z0: 1.035, z1: 1.055, x0: -22, x1: 22, y0: 4,   y1: -4 },
  rise:   { z0: 1.045, z1: 1.055, x0: 0,   x1: 0,   y0: 26,  y1: -18 },
  still:  { z0: 1.02, z1: 1.02,  x0: 0,   x1: 0,   y0: 0,   y1: 0 },
};
const AUTO = ['push', 'driftL', 'pull', 'driftR', 'rise', 'push', 'driftR', 'pull', 'driftL', 'push', 'rise'];

function sceneAt(t) { let id = SCN[0].id; SCN.forEach(s => { if (t >= s.t0) id = s.id; }); return id; }
function buildPlan() {
  const all = [...TREQ, ...CUTS].sort((a, b) => a.at - b.at), keep = [];
  all.forEach(q => { const last = keep.length ? keep[keep.length - 1].at : 0; if (q.at - last >= 0.9 && q.at < END - 0.8) keep.push(q); });
  const SH = [{ t0: 0 }]; keep.forEach(q => SH.push({ t0: q.at })); SH.forEach((s, i) => { s.t1 = i < SH.length - 1 ? SH[i + 1].t0 : END; s.id = sceneAt(s.t0 + 0.001); s.mode = MODES[AUTO[i % AUTO.length]]; });
  SHOT_OV.forEach(o => { const i = shotIdx(SH, o.at); SH[i].mode = typeof o.mode === 'string' ? MODES[o.mode] || MODES.push : o.mode; });
  FOC.forEach(f => { f.shot = shotIdx(SH, f.at); });
  const TR = keep.map((q, i) => ({ at: q.at, kind: q.kind, cut: !!q.cut, dur: TDUR[q.kind] ?? 0.5, from: i, to: i + 1, seed: 11 + i * 7 }));
  PLAN = { SH, TR };
}
function shotIdx(SH, t) { let k = 0; SH.forEach((s, i) => { if (t >= s.t0) k = i; }); return k; }
function premiumTransitions() { if (!PLAN) buildPlan(); return PLAN.TR.map(r => ({ at: r.at, dur: r.dur, kind: r.kind, cut: r.cut })); }

function clampCam(c) {
  // keep the sheet (back) and floor full-bleed: never show past their torn edges
  for (const d of [DEPTHS.back.d, DEPTHS.floor.d]) {
    const z = 1 + (c.z - 1) * d, k = 1 - 1 / z, m = 14;
    const ax = (CX * k + m) / d; c.ox = clamp(c.ox, -ax, ax);
    c.oy = clamp(c.oy, (-PY * k - m) / d, ((H - PY) * k + m) / d);
  }
  return c;
}
function camAt(i, t) {
  const S = PLAN.SH[i], md = S.mode, len = S.t1 - S.t0, amp = Math.min(1, len / 4), u = PEASE((t - S.t0) / Math.max(0.5, len));
  let z = 1 + (lerp(md.z0, md.z1, u) - 1) * (0.5 + 0.5 * amp), ox = lerp(md.x0, md.x1, u) * amp, oy = lerp(md.y0, md.y1, u) * amp;
  let wsum = 0, fz = 0, fx = 0, fy = 0;
  FOC.forEach(f => { if (f.shot !== i) return; const w = PEASE((t - f.at) / f.inT) * (1 - PEASE((t - f.at - f.dur) / f.outT)); if (w <= 0) return; wsum += w; fz += w * (f.z - 1); fx += w * (f.x - CX) * 0.35; fy += w * (f.y - PY) * 0.5; });
  if (wsum > 0) { const W2 = Math.min(1, wsum); z *= 1 + fz / wsum * W2; ox = lerp(ox, fx / wsum, W2); oy = lerp(oy, fy / wsum, W2); }
  return clampCam({ ox, oy, z });
}

// ---------- drawing one shot (a scene, or one sheet of a scene) through the camera ----------
let CAM_MAIN = { ox: 0, oy: 0, z: 1 };
function drawShot(i, t, ts) {
  const S = PLAN.SH[i];
  CAM = camAt(i, t); LIGHT = { sx: clamp(-CAM.ox * 0.05, -3, 3), sy: clamp(-CAM.oy * 0.04, -2, 2) };
  ctx.save(); BASE = ctx.getTransform(); layer('mid');
  SCENE[S.id](ts);
  if (PREMIUM.dust) dust(t, i);
  ctx.restore(); BASE = null; LAYER = DEPTHS.ui; LAYER_NAME = 'ui';
}
function dust(t, si) {
  layer('near'); ctx.save();
  for (let i = 0; i < 14; i++) {
    const h1 = hash(i * 3.1 + si * 17), h2 = hash(i * 5.7 + si * 29), h3 = hash(i * 9.3 + 1);
    const x = ((h1 * (W + 200) + t * (6 + 10 * h3) + Math.sin(t * 0.4 + i) * 18) % (W + 200)) - 100;
    const y = 90 + h2 * 1300 + Math.sin(t * 0.33 + i * 2) * 22 - t * 3 * h3;
    if (i % 4 === 0) {          // a tiny paper fleck
      ctx.save(); ctx.translate(x, y); ctx.rotate(t * (0.3 + h3) + i);
      ctx.globalAlpha = 0.85; paper(jagPoly([[-6, -4], [7, -5], [5, 5], [-5, 4]], i + 3, 1.2, 4), ['#FBF7EF', '#F2E8D5', '#F6D55C'][i % 3], { sh: 0.22, blur: 4, sx: 2, sy: 3, tex: 0 }); ctx.restore();
    } else {                    // a dust mote catching the light
      const r = 2 + h3 * 3.5, g = ctx.createRadialGradient(x, y, 0, x, y, r * 2.2);
      g.addColorStop(0, 'rgba(255,248,230,0.42)'); g.addColorStop(1, 'rgba(255,248,230,0)'); ctx.fillStyle = g; ctx.fillRect(x - r * 2.2, y - r * 2.2, r * 4.4, r * 4.4);
    }
  }
  ctx.restore();
}

// ---------- transitions ----------
function edgeShadow(x0, y0, w, h, horiz, a) {
  const g = horiz ? ctx.createLinearGradient(x0, 0, x0 + w, 0) : ctx.createLinearGradient(0, y0, 0, y0 + h);
  g.addColorStop(0, 'rgba(25,15,6,0)'); g.addColorStop(1, `rgba(25,15,6,${a})`); ctx.fillStyle = g; ctx.fillRect(x0, y0, w, h);
}
function trSlide(r, t, k, tsO, tsN, rise) {
  const e = 1 - Math.pow(1 - k, 3), e2 = eio(k);
  ctx.save(); ctx.translate(rise ? 0 : -W * 0.1 * e2, rise ? -H * 0.05 * e2 : 0); drawShot(r.from, t, tsO); ctx.restore();
  ctx.fillStyle = `rgba(28,17,8,${0.32 * e2})`; ctx.fillRect(0, 0, W, H);
  ctx.save();
  if (rise) { ctx.translate(0, (H + 60) * (1 - e)); ctx.translate(CX, 0); ctx.rotate(0.05 * (1 - e)); ctx.translate(-CX, 0); edgeShadow(-40, -170, W + 80, 170, false, 0.5); }
  else { ctx.translate((W + 60) * (1 - e), 0); ctx.translate(0, H); ctx.rotate(-0.07 * (1 - e)); ctx.translate(0, -H); edgeShadow(-170, -300, 170, H + 600, true, 0.5); }
  drawShot(r.to, t, tsN); ctx.restore();
}
function tornPts(Y, tilt, seed) { const pts = []; for (let x = W + 60, i = 0; x >= -60; x -= 15, i++) pts.push([x, Y + tilt * (x - CX) / CX + Math.sin(x * 0.012 + seed) * 16 + (hash(seed * 7 + i) - 0.5) * 18]); return pts; }
function trTear(r, t, k, tsO, tsN) {
  drawShot(r.to, t, tsN);
  const e = eio(k), sg = r.seed % 2 ? 1 : -1, Y = lerp(H + 150, -300, e), pts = tornPts(Y, 130 * sg, r.seed);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.beginPath(); ctx.moveTo(-60, -600); ctx.lineTo(W + 60, -600); pts.forEach(([x, y], i) => ctx.lineTo(x, y + 13 + hash(r.seed + i * 3) * 9)); ctx.closePath();
  ctx.shadowColor = 'rgba(25,15,5,0.45)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 18; ctx.fillStyle = '#FBF7EF'; ctx.fill();
  ctx.shadowColor = 'transparent'; ctx.globalCompositeOperation = 'soft-light'; ctx.fillStyle = TEXP2; ctx.fill(); ctx.restore();
  ctx.save(); ctx.beginPath(); ctx.moveTo(-60, -600); ctx.lineTo(W + 60, -600); pts.forEach(([x, y]) => ctx.lineTo(x, y)); ctx.closePath(); ctx.clip();
  ctx.translate(CX, 0); ctx.rotate(-0.025 * sg * e); ctx.translate(-CX, -50 * e); drawShot(r.from, t, tsO); ctx.restore();
}
// horizontal motion blur: squeeze the frame to a narrow strip and stretch it back (smooth, no ghost copies)
const PREM_OFFB = document.createElement('canvas'); PREM_OFFB.height = H; const PREM_OFFBX = PREM_OFFB.getContext('2d');
function motionBlurX(spread) {
  if (spread < 4) return;
  const target = Math.max(24, Math.round(W * 3 / spread));
  PREM_OFFB.width = W; PREM_OFFBX.drawImage(cv, 0, 0);
  let w = W;
  while (w > target) {                               // halve the width step by step: a true horizontal average, no aliasing
    const nw = Math.max(target, Math.round(w / 2));
    PREM_OFFBX.imageSmoothingEnabled = true; PREM_OFFBX.imageSmoothingQuality = 'high'; PREM_OFFBX.drawImage(PREM_OFFB, 0, 0, w, H, 0, 0, nw, H); w = nw;
  }
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
  ctx.globalAlpha = clamp(spread / 60); ctx.drawImage(PREM_OFFB, 0, 0, w, H, 0, 0, W, H); ctx.restore();
}
function trWhip(r, t, k, tsO, tsN) {
  const e = eio(k), z = 1 + 0.05 * Math.sin(Math.PI * k), gap = 50;
  ctx.save(); ctx.translate(CX, PY); ctx.scale(z, z); ctx.translate(-CX, -PY);
  ctx.save(); ctx.translate(-(W + gap) * e, 0); drawShot(r.from, t, tsO); ctx.restore();
  ctx.save(); ctx.translate((W + gap) * (1 - e), 0); drawShot(r.to, t, tsN); ctx.restore();
  ctx.restore();
  const v = k < 0.5 ? 12 * k * k : 12 * (1 - k) * (1 - k);   // derivative of eio (per unit k), max 3
  motionBlurX(Math.min(300, v * (W + gap) / (r.dur * 30) * 1.1));
}
function trTurn(r, t, k, tsO, tsN) {
  drawShot(r.from, t, tsO);
  PREM_OFFX.setTransform(1, 0, 0, 1, 0, 0); PREM_OFFX.globalAlpha = 1; PREM_OFFX.drawImage(cv, 0, 0);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#2A2420'; ctx.fillRect(0, 0, W, H);
  drawShot(r.to, t, tsN);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  const th = eio(k) * Math.PI / 2 * 1.04; if (th >= Math.PI / 2 - 0.01) { ctx.restore(); return; }
  const F = 2700, N = 40, cs = Math.cos(th), sn = Math.sin(th), cy = H / 2;
  const proj = u => { const X = u * W * cs, s = F / (F - u * W * sn); return [CX + (X - CX) * s, s]; };
  const [xe] = proj(1), fade = 1 - th / (Math.PI / 2);
  { const g = ctx.createLinearGradient(xe, 0, xe + 60 + 300 * sn, 0); g.addColorStop(0, `rgba(25,15,6,${0.5 * fade})`); g.addColorStop(1, 'rgba(25,15,6,0)'); ctx.fillStyle = g; ctx.fillRect(xe, 0, 60 + 300 * sn, H); }
  for (let i = 0; i < N; i++) {
    const u0 = i / N, u1 = (i + 1) / N, [x0, s0] = proj(u0), [x1, s1] = proj(u1), s = (s0 + s1) / 2, y0 = cy - cy * s, hh = H * s;
    ctx.drawImage(PREM_OFF, u0 * W, 0, W / N + 1, H, x0, y0, x1 - x0 + 1, hh);
    ctx.fillStyle = `rgba(20,10,3,${0.42 * sn * (0.35 + 0.65 * u0)})`; ctx.fillRect(x0, y0, x1 - x0 + 1, hh);
    if (i > N - 3) { ctx.fillStyle = `rgba(255,250,235,${0.25 * sn})`; ctx.fillRect(x1 - 2, y0, 2, hh); }
  }
  ctx.restore();
}

// ---------- light: warm key that follows the camera, falloff and vignette, fine grain ----------
function lighting(t) {
  const c = CAM_MAIN, lx = 300 - c.ox * 0.6, ly = 180 - c.oy * 0.5, zl = (c.z - 1) * 3;
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (PREMIUM.light) {
    ctx.globalCompositeOperation = 'soft-light';
    let g = ctx.createRadialGradient(lx, ly, 0, lx, ly, 1500);
    g.addColorStop(0, `rgba(255,232,190,${0.55 * PREMIUM.light})`); g.addColorStop(0.45, `rgba(255,222,180,${0.22 * PREMIUM.light})`); g.addColorStop(1, 'rgba(255,220,180,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.globalCompositeOperation = 'multiply';
    g = ctx.createRadialGradient(lx, ly, 700, lx + 200, ly + 400, 2100);
    g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(1, `rgba(150,128,140,${0.42 * PREMIUM.light})`);
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  }
  if (PREMIUM.vignette) {
    ctx.globalCompositeOperation = 'source-over';
    const g = ctx.createRadialGradient(CX, 880, 560 - zl * 30, CX, 880, 1320);
    g.addColorStop(0, 'rgba(20,12,6,0)'); g.addColorStop(1, `rgba(20,12,6,${(0.34 + zl * 0.06) * PREMIUM.vignette})`);
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  }
  if (PREMIUM.grain) {
    ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = PREMIUM.grain;
    ctx.translate(-hash(STEP * 1.7) * 256, -hash(STEP * 3.1) * 256); ctx.fillStyle = GRNP; ctx.fillRect(0, 0, W + 256, H + 256);
  }
  ctx.restore();
}

// ---------- render ----------
render = function (t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none';
  STEP = Math.floor(t * FPS_STOP); const ts = STEP / FPS_STOP;
  if (!PLAN) buildPlan();
  HANDLE_Q = null;
  ctx.fillStyle = '#2A2420'; ctx.fillRect(0, 0, W, H);
  const r = PLAN.TR.find(q => t >= q.at && t < q.at + q.dur);
  if (r) {
    const k = clamp((t - r.at) / r.dur), tsO = r.cut ? Math.floor((r.at - 0.01) * FPS_STOP) / FPS_STOP : ts, tsN = Math.max(ts, r.at + 0.001);
    CAM_MAIN = camAt(k < 0.5 ? r.from : r.to, t);
    if (r.kind === 'tear') trTear(r, t, k, tsO, tsN);
    else if (r.kind === 'whip') trWhip(r, t, k, tsO, tsN);
    else if (r.kind === 'turn') trTurn(r, t, k, tsO, tsN);
    else trSlide(r, t, k, tsO, tsN, r.kind === 'rise');
  } else {
    const i = shotIdx(PLAN.SH, t); CAM_MAIN = camAt(i, t); drawShot(i, t, ts);
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  LAYER = DEPTHS.ui; LAYER_NAME = 'ui'; LIGHT = { sx: 0, sy: 0 };
  lighting(t);
  captions(t);
  if (HANDLE_Q) { ctx.setTransform(1, 0, 0, 1, 0, 0); _handleBase(HANDLE_Q[0], HANDLE_Q[1]); }
  if (t > END - 0.35) { ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(0,0,0,${clamp((t - END + 0.35) / 0.35)})`; ctx.fillRect(0, 0, W, H); }
};
