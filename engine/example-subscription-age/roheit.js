// ---------- cartoon Roheit: the guide (copied from reels/gandhi-currency/roheit.js, look unchanged) ----------
const INK = '#2A1913', SKIN = '#EDB98A', SKIN_D = '#D19A6B', SKIN_L = '#F8D6B2', HAIR = '#1E1917', HAIR_L = '#4E433E';
const TANK = '#24386F', TANK_D = '#17254E', TANK_L = '#3A5296';
const ARM = { down: [97, 90], wave: [205, 266], point: [210, 300], finger: [215, 274], thumb: [212, 282], wow: [168, 236], shrug: [128, 186] };
const GEST = {
  hook: ['finger', 'down'], everyday: ['point', 'down'], why: ['down', 'point'], psych: ['shrug', 'shrug'], hidden: ['finger', 'down'],
  owning: ['point', 'down'], future: ['wow', 'wow'], reveal: ['down', 'down'], outro: ['wave', 'thumb'],
};
const HAND = { down: 'open', wave: 'open', point: 'point', finger: 'point', thumb: 'thumb', wow: 'open', shrug: 'open' };
const RBLINK = Array.from({ length: 70 }, (_, i) => 1.1 + i * 3.3 + (i % 4) * 0.4);
const LOOKR = { hook: [0, 0.1], everyday: [0, -0.7], why: [0, -0.7], psych: [0, -0.6], hidden: [0, -0.7], owning: [0, -0.7], future: [0.1, -0.7], reveal: [0, 0.1], outro: [0, 0.1] };
const BROW = { hook: [8, 8, -0.04], everyday: [6, 6, 0], why: [10, 10, 0], psych: [-2, 22, 0.05], hidden: [4, 4, 0.06], owning: [8, 8, 0], future: [16, 16, -0.06], reveal: [12, 12, 0.02], outro: [12, 12, -0.08] };
const WIDE = ['future', 'outro'];
let AMP = [], FPS = 30, RKS = [];
function rkSetup(amp, fps) {
  AMP = amp || []; FPS = fps || 30;
  RKS = SCN.filter(s => s.id !== 'outro').map((s, i) => ({ id: s.id, t0: i ? s.t0 : 0 })).concat([{ id: 'outro', t0: T.cta - 0.7 }]);
}
function sceneAt(t) { let k = 0; for (let i = 0; i < RKS.length; i++) if (t >= RKS[i].t0) k = i; return k; }
function blend(t, tab) {
  const k = sceneAt(t), cur = RKS[k], prev = RKS[Math.max(0, k - 1)];
  const e = k === 0 ? 1 : eio((t - cur.t0) / 0.5), a = tab[prev.id], b = tab[cur.id];
  return a.map((v, i) => lerp(v, b[i], e));
}
function armAngles(t, side) {
  const k = sceneAt(t), cur = RKS[k], prev = RKS[Math.max(0, k - 1)];
  const gc = GEST[cur.id][side];
  let gp = GEST[prev.id][side], e = k === 0 ? 1 : eio((t - cur.t0) / 0.42);
  if (k === 0) { e = eback((t - 0.15) / 0.6); gp = 'down'; }
  const a = ARM[gp], b = ARM[gc];
  let up = lerp(a[0], b[0], e), fo = lerp(a[1], b[1], e);
  if (gc === 'wave') fo += 20 * Math.sin(t * 13) * clamp(e);
  if (gc === 'wow') { up += 4 * Math.sin(t * 5 + side); fo += 6 * Math.sin(t * 5 + side); }
  if (gc === 'point') fo += 3 * Math.sin(t * 3);
  return { up, fo, hand: HAND[e > 0.5 ? gc : gp] };
}

function capsule(x1, y1, x2, y2, w, fill) {
  ctx.lineCap = 'round';
  ctx.strokeStyle = INK; ctx.lineWidth = w + 9; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
  ctx.strokeStyle = fill; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
}

function hand(x, y, dir, kind) {
  const dx = Math.cos(dir), dy = Math.sin(dir);
  if (kind === 'open') {
    for (let i = -2; i <= 1; i++) {
      const a = dir + i * 0.32 + 0.16, L = 52 - Math.abs(i + 0.5) * 6;
      capsule(x + Math.cos(a) * 20, y + Math.sin(a) * 20, x + Math.cos(a) * L, y + Math.sin(a) * L, 20, SKIN);
    }
    const ta = dir - 1.25; capsule(x, y, x + Math.cos(ta) * 46, y + Math.sin(ta) * 46, 21, SKIN);
    ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(x, y, 38, 0, 6.283); ctx.fill();
    ctx.fillStyle = SKIN; ctx.beginPath(); ctx.arc(x, y, 33, 0, 6.283); ctx.fill();
    return;
  }
  if (kind === 'point') capsule(x + dx * 18, y + dy * 18, x + dx * 66, y + dy * 66, 21, SKIN);
  ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(x, y, 38, 0, 6.283); ctx.fill();
  ctx.fillStyle = SKIN; ctx.beginPath(); ctx.arc(x, y, 33, 0, 6.283); ctx.fill();
  ctx.strokeStyle = SKIN_D; ctx.lineWidth = 3;
  for (const o of [-10, 4]) { ctx.beginPath(); ctx.arc(x + dx * 8 - dy * o, y + dy * 8 + dx * o, 12, dir - 0.9, dir + 0.9); ctx.stroke(); }
  if (kind === 'thumb') capsule(x, y - 18, x + 4, y - 66, 23, SKIN);
}

function arm(t, side) {
  const { up, fo, hand: hk } = armAngles(t, side);
  const sx = side ? 250 : -250, sy = 300;
  const m = a => (side ? 180 - a : a) * Math.PI / 180;
  const ua = m(up), fa = m(fo);
  const ex = sx + Math.cos(ua) * 200, ey = sy + Math.sin(ua) * 200;
  const hx = ex + Math.cos(fa) * 178, hy = ey + Math.sin(fa) * 178;
  const mx = lerp(sx, ex, 0.5), my = lerp(sy, ey, 0.5);
  capsule(ex, ey, hx, hy, 76, SKIN);
  capsule(mx, my, ex, ey, 84, SKIN);
  capsule(sx, sy, mx + Math.cos(ua) * 8, my + Math.sin(ua) * 8, 118, TANK);
  ctx.strokeStyle = TANK_L; ctx.lineWidth = 7; ctx.beginPath();
  ctx.moveTo(mx - Math.sin(ua) * 52, my + Math.cos(ua) * 52); ctx.lineTo(mx + Math.sin(ua) * 52, my - Math.cos(ua) * 52); ctx.stroke();
  ctx.save(); ctx.translate(hx, hy); ctx.scale(1.35, 1.35); hand(0, 0, fa, hk); ctx.restore();
}

function body(t) {
  ctx.save(); ctx.lineJoin = 'round';
  // neck
  ctx.fillStyle = SKIN_D; ctx.strokeStyle = INK; ctx.lineWidth = 6;
  ctx.beginPath(); ctx.roundRect(-70, 150, 140, 170, 30); ctx.fill(); ctx.stroke();
  // navy crew-neck T-shirt
  ctx.beginPath();
  ctx.moveTo(-110, 262); ctx.bezierCurveTo(-210, 268, -310, 285, -330, 380);
  ctx.lineTo(-350, 900); ctx.lineTo(350, 900); ctx.lineTo(330, 380);
  ctx.bezierCurveTo(310, 285, 210, 268, 110, 262); ctx.closePath();
  const tg = ctx.createLinearGradient(-340, 0, 340, 0);
  tg.addColorStop(0, TANK_D); tg.addColorStop(0.4, TANK); tg.addColorStop(0.65, TANK_L); tg.addColorStop(1, TANK_D);
  ctx.fillStyle = tg; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 7; ctx.stroke();
  // soft fabric folds
  ctx.strokeStyle = 'rgba(10,18,45,0.35)'; ctx.lineWidth = 5; ctx.lineCap = 'round';
  for (const [x0, x1] of [[-150, -120], [130, 165]]) { ctx.beginPath(); ctx.moveTo(x0, 470); ctx.quadraticCurveTo((x0 + x1) / 2 - 15, 600, x1, 760); ctx.stroke(); }
  // crew neck with rib
  ctx.fillStyle = SKIN_D; ctx.beginPath(); ctx.ellipse(0, 268, 96, 52, 0, 0, Math.PI); ctx.fill();
  ctx.strokeStyle = TANK_L; ctx.lineWidth = 16; ctx.beginPath(); ctx.ellipse(0, 268, 104, 60, 0, 0.05, Math.PI - 0.05); ctx.stroke();
  ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.ellipse(0, 268, 112, 68, 0, 0.08, Math.PI - 0.08); ctx.stroke();
  ctx.beginPath(); ctx.ellipse(0, 268, 96, 52, 0, 0.05, Math.PI - 0.05); ctx.stroke();
  ctx.restore();
}

function star(x, y, r, rot) {
  ctx.beginPath();
  for (let i = 0; i < 10; i++) { const a = rot + i * Math.PI / 5 - Math.PI / 2, rr = i % 2 ? r * 0.45 : r; ctx.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); }
  ctx.closePath();
}

// curly mop: fixed curl layout so it doesn't flicker
const CURLS = (() => {
  const r = rng(21), out = [];
  for (let i = 0; i < 34; i++) {                       // outer contour, ear to ear over the top
    const a = Math.PI * (1.0 + i / 33);
    const rad = 168 + r() * 26 + (Math.sin(a) < -0.6 ? 18 : 0) + (i > 18 && i < 28 ? 12 : 0);
    out.push({ x: Math.cos(a) * rad * 1.04, y: -95 + Math.sin(a) * rad, r: 24 + r() * 13, rot: r() * 6.28, hl: r() < 0.5 });
  }
  for (let i = 0; i < 16; i++) out.push({ x: -120 + r() * 240, y: -250 + r() * 70, r: 22 + r() * 12, rot: r() * 6.28, hl: r() < 0.5 });
  for (let i = 0; i < 7; i++) out.push({ x: -100 + i * 33 + (r() - 0.5) * 12, y: -158 + r() * 8 - (i === 3 ? 6 : 0), r: 18 + r() * 6, rot: r() * 6.28, hl: r() < 0.4 });
  return out;
})();

function hair(t) {
  ctx.lineJoin = 'round';
  ctx.fillStyle = HAIR;
  ctx.beginPath(); ctx.moveTo(-180, -20);
  ctx.bezierCurveTo(-204, -160, -140, -278, 0, -282); ctx.bezierCurveTo(140, -278, 204, -160, 180, -20);
  ctx.lineTo(162, -30); ctx.bezierCurveTo(160, -100, 124, -140, 64, -150); ctx.quadraticCurveTo(0, -156, -64, -150);
  ctx.bezierCurveTo(-124, -140, -160, -100, -162, -30); ctx.closePath(); ctx.fill();
  for (const c of CURLS) { ctx.beginPath(); ctx.arc(c.x, c.y, c.r + 4, 0, 6.283); ctx.fillStyle = INK; ctx.fill(); }
  for (const c of CURLS) { ctx.beginPath(); ctx.arc(c.x, c.y, c.r, 0, 6.283); ctx.fillStyle = HAIR; ctx.fill(); }
  // cover the inner outlines so the mop reads as one mass
  ctx.beginPath(); ctx.ellipse(0, -175, 150, 85, 0, 0, 6.283); ctx.fill();
  ctx.strokeStyle = HAIR_L; ctx.lineWidth = 3; ctx.lineCap = 'round';
  for (const c of CURLS) if (c.hl) { ctx.beginPath(); ctx.arc(c.x, c.y, c.r * 0.55, c.rot, c.rot + 2.2); ctx.stroke(); }
  ctx.strokeStyle = HAIR; ctx.lineWidth = 6;
  for (const [x0, dx] of [[-60, -14], [10, 12], [70, -10]]) { ctx.beginPath(); ctx.moveTo(x0, -150); ctx.quadraticCurveTo(x0 + dx * 2, -138, x0 + dx, -128); ctx.stroke(); }
}

function face(t, id, amp) {
  // ears with black plugs
  for (const sd of [-1, 1]) {
    ctx.fillStyle = SKIN; ctx.strokeStyle = INK; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.ellipse(sd * 180, 18, 34, 50, 0, 0, 6.283); ctx.fill(); ctx.stroke();
    ctx.fillStyle = SKIN_D; ctx.beginPath(); ctx.ellipse(sd * 184, 14, 16, 28, 0, 0, 6.283); ctx.fill();
    ctx.fillStyle = '#111'; ctx.beginPath(); ctx.arc(sd * 186, 52, 13, 0, 6.283); ctx.fill();
    ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.beginPath(); ctx.arc(sd * 186 - 4, 48, 4, 0, 6.283); ctx.fill();
  }
  // round face
  const fp = () => { ctx.beginPath(); ctx.ellipse(0, 16, 180, 210, 0, 0, 6.283); };
  fp();
  const sk = ctx.createRadialGradient(-40, -50, 20, 0, 10, 250);
  sk.addColorStop(0, SKIN_L); sk.addColorStop(0.6, SKIN); sk.addColorStop(1, SKIN_D);
  ctx.fillStyle = sk; ctx.fill();
  // full beard, up the cheeks to the ears
  ctx.save(); ctx.beginPath(); ctx.ellipse(0, 16, 180, 210, 0, 0, 6.283); ctx.ellipse(0, 200, 112, 34, 0, 0, 6.283); ctx.clip();
  ctx.beginPath();
  ctx.moveTo(-190, 30); ctx.quadraticCurveTo(-165, 100, -112, 110); ctx.quadraticCurveTo(-70, 112, -50, 104); ctx.quadraticCurveTo(0, 96, 50, 104);
  ctx.quadraticCurveTo(70, 112, 112, 110); ctx.quadraticCurveTo(165, 100, 190, 30);
  ctx.lineTo(200, 330); ctx.lineTo(-200, 330); ctx.closePath();
  const bg = ctx.createLinearGradient(0, -10, 0, 270); bg.addColorStop(0, 'rgba(70,52,42,0.55)'); bg.addColorStop(0.25, 'rgba(40,30,25,0.88)'); bg.addColorStop(1, '#231B17');
  ctx.fillStyle = bg; ctx.fill();
  const r = rng(5); ctx.strokeStyle = 'rgba(110,90,78,0.4)'; ctx.lineWidth = 2;
  for (let i = 0; i < 60; i++) { const x = -160 + r() * 320, y = 110 + r() * 130; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + (r() - 0.5) * 9, y + 11); ctx.stroke(); }
  ctx.restore();
  fp(); ctx.strokeStyle = INK; ctx.lineWidth = 7; ctx.stroke();
  ctx.beginPath(); ctx.ellipse(0, 200, 112, 34, 0, 0.2, Math.PI - 0.2); ctx.stroke();

  // mouth: full pink lips inside the beard
  const open = clamp(amp * 1.25);
  const mw = 44 + 12 * open, mh = 6 + 28 * open, my = 136;
  ctx.fillStyle = '#E39A92'; ctx.beginPath(); ctx.ellipse(0, my, mw + 10, mh + 12, 0, 0, 6.283); ctx.fill();
  if (open > 0.07) {
    ctx.fillStyle = '#5B1C1F'; ctx.beginPath(); ctx.ellipse(0, my, mw, mh, 0, 0, 6.283); ctx.fill();
    ctx.save(); ctx.clip();
    ctx.fillStyle = '#E87A82'; ctx.beginPath(); ctx.ellipse(0, my + mh * 0.8, mw * 0.6, mh * 0.55, 0, 0, 6.283); ctx.fill();
    ctx.fillStyle = '#FFFFFF'; ctx.fillRect(-mw, my - mh, mw * 2, Math.min(11, mh * 0.42));
    ctx.restore();
  } else {
    ctx.strokeStyle = '#A85A55'; ctx.lineWidth = 5; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(-42, my); ctx.quadraticCurveTo(0, my + 8, 42, my); ctx.stroke();
  }
  ctx.fillStyle = 'rgba(255,235,230,0.45)'; ctx.beginPath(); ctx.ellipse(-12, my + mh + 4, 14, 4, 0, 0, 6.283); ctx.fill();
  // moustache joining the beard
  ctx.fillStyle = '#231B17'; ctx.beginPath();
  ctx.moveTo(-84, 128); ctx.quadraticCurveTo(-56, 96, 0, 104); ctx.quadraticCurveTo(56, 96, 84, 128);
  ctx.quadraticCurveTo(46, 112, 0, 118 - 4 * open); ctx.quadraticCurveTo(-46, 112, -84, 128); ctx.fill();
  // nose
  ctx.fillStyle = 'rgba(200,130,90,0.45)'; ctx.beginPath(); ctx.ellipse(0, 58, 34, 22, 0, 0, 6.283); ctx.fill();
  ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-8, -6); ctx.quadraticCurveTo(-30, 46, -20, 66); ctx.stroke();
  ctx.beginPath(); ctx.arc(-16, 64, 8, 0.3, 2.8); ctx.stroke(); ctx.beginPath(); ctx.arc(18, 64, 8, 0.3, 2.8); ctx.stroke();
  ctx.fillStyle = 'rgba(255,245,230,0.7)'; ctx.beginPath(); ctx.ellipse(-4, 46, 8, 7, 0, 0, 6.283); ctx.fill();

  // eyes: hazel-brown, slightly hooded
  const look = blend(t, LOOKR);
  let lid = RBLINK.some(bt => t > bt && t < bt + 0.14) ? 1 : (WIDE.includes(id) ? 0.14 : 0.36);
  const starry = t > T.dEnd && t < T.dEnd + 2.2;
  for (const sd of [-1, 1]) {
    const ex = sd * 72, ey = -30;
    ctx.fillStyle = '#FFFFFF'; ctx.strokeStyle = INK; ctx.lineWidth = 6;
    ctx.beginPath(); ctx.ellipse(ex, ey, 42, 40, 0, 0, 6.283); ctx.fill();
    ctx.save(); ctx.clip();
    const px = ex + look[0] * 13, py = ey + look[1] * 12;
    if (starry) {
      ctx.fillStyle = '#FFD54A'; star(px, py, 28, t * 2); ctx.fill(); ctx.strokeStyle = '#C79A12'; ctx.lineWidth = 3; ctx.stroke();
    } else {
      const ir = ctx.createRadialGradient(px, py, 4, px, py, 26);
      ir.addColorStop(0, '#C48A2E'); ir.addColorStop(0.7, '#8A5A1E'); ir.addColorStop(1, '#4A2C10');
      ctx.fillStyle = ir; ctx.beginPath(); ctx.arc(px, py, 26, 0, 6.283); ctx.fill();
      ctx.fillStyle = '#0D0806'; ctx.beginPath(); ctx.arc(px, py, 12, 0, 6.283); ctx.fill();
      ctx.fillStyle = '#FFFFFF'; ctx.beginPath(); ctx.arc(px - 9, py - 9, 7, 0, 6.283); ctx.fill(); ctx.beginPath(); ctx.arc(px + 8, py + 7, 3, 0, 6.283); ctx.fill();
    }
    if (lid > 0) {
      ctx.fillStyle = SKIN; ctx.fillRect(ex - 46, ey - 44, 92, 84 * lid);
      ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(ex - 46, ey - 44 + 84 * lid); ctx.lineTo(ex + 46, ey - 44 + 84 * lid); ctx.stroke();
    }
    ctx.restore();
    ctx.strokeStyle = INK; ctx.lineWidth = 6; ctx.beginPath(); ctx.ellipse(ex, ey, 42, 40, 0, 0, 6.283); ctx.stroke();
    // soft under-eye shadow
    ctx.strokeStyle = 'rgba(180,120,85,0.45)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(ex, ey + 6, 40, 0.5, Math.PI - 0.5); ctx.stroke();
  }
  hair(t);
  // thick, straight brows
  const br = blend(t, BROW);
  for (const sd of [-1, 1]) {
    const raise = (sd < 0 ? br[0] : br[1]) + (amp > 0.55 ? 6 : 0), tilt = sd * br[2];
    ctx.save(); ctx.translate(sd * 76, -94 - raise); ctx.rotate(tilt);
    ctx.fillStyle = HAIR; ctx.beginPath();
    ctx.moveTo(-sd * 54, 8); ctx.quadraticCurveTo(-sd * 10, -16, sd * 56, -8); ctx.lineTo(sd * 52, 8); ctx.quadraticCurveTo(-sd * 5, 2, -sd * 54, 14); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  // cheeks
  ctx.fillStyle = 'rgba(235,120,110,0.16)';
  for (const sd of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sd * 112, 34, 30, 16, 0, 0, 6.283); ctx.fill(); }

}

// placement: full size for the hello (house layout), then a lower-third presenter so the visuals keep the frame
const RK_BIG = { x: 540, y: 1262, s: 0.8 }, RK_SMALL = { x: 540, y: 1735, s: 0.46 };
function rkK(t) { return eio((t - (LE(0) + 0.05)) / 0.8) * (1 - eio((t - (T.cta - 0.9)) / 0.9)); }
function rkPos(t) {
  const k = rkK(t);
  return { x: lerp(RK_BIG.x, RK_SMALL.x, k), y: lerp(RK_BIG.y, RK_SMALL.y, k), s: lerp(RK_BIG.s, RK_SMALL.s, k) };
}
function cartoon(t) {
  const k = sceneAt(t), id = RKS[k].id;
  const amp = AMP[Math.min(AMP.length - 1, Math.floor(t * FPS))] || 0;
  const inA = eback((t - 0.02) / 0.55), outA = 1;
  if (outA <= 0) return;
  const RK = rkPos(t);
  const by = ((1 - clamp(inA)) * 420 + Math.sin(t * 2.1) * 6 - amp * 5) * RK.s / 0.8;
  additive(() => soft(RK.x, RK.y + 60 * RK.s, 560 * RK.s / 0.8, COL.cyan, 0.16 * outA));
  ctx.save(); ctx.globalAlpha = outA;
  ctx.translate(RK.x, RK.y + by); ctx.scale(RK.s, RK.s);
  ctx.lineJoin = 'round';
  body(t);
  let rot = 0.035 * Math.sin(t * 1.3) + amp * 0.025 * Math.sin(t * 9);
  if (id === 'psych' || id === 'hidden') rot += 0.08 * eo((t - RKS[k].t0) / 0.4) * (1 - eio((t - (RKS[k].t0 + 2.6)) / 0.4));
  for (const at of T.nahi) rot += 0.05 * Math.sin((t - at) * 14) * clamp(1 - Math.abs(t - at - 0.45) / 0.45);
  if (id === 'hi') rot += 0.06 * Math.sin(t * 6) * clamp(1 - t / 1.2);
  ctx.save(); ctx.translate(0, 190); ctx.rotate(rot); ctx.translate(0, -190 - amp * 4);
  face(t, id, amp);
  ctx.restore();
  arm(t, 0); arm(t, 1);
  ctx.restore();
  ctx.save(); ctx.globalAlpha = 1;
  ctx.fillStyle = grad(0, 1820, 0, H, [[0, 'rgba(2,4,10,0)'], [1, 'rgba(2,4,10,0.85)']]); ctx.fillRect(0, 1820, W, H - 1820);
  ctx.restore();
}
