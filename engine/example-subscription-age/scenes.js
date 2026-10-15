// ===== timeline + scenes: "Why everything is becoming a subscription" =====
let WORDS = [], LINES = [], T = {}, SCN = [], SFX = [], END = 0;
const ORDER = ['hook', 'everyday', 'why', 'psych', 'hidden', 'owning', 'future', 'reveal'];
const LOFF = 0;
const LS = li => LINES[li + LOFF].s, LE = li => LINES[li + LOFF].e;
function WT(li, w, n = 0) {
  const ws = LINES[li + LOFF].words.filter(x => norm(x.w) === norm(w));
  if (!ws.length) { console.warn('cue missing', li, w); return LINES[li + LOFF].s; }
  return (ws[n] || ws[ws.length - 1]).s;
}
const cue = (k, t, v = 1) => SFX.push({ k, t, v });
const SCENE = {};
const SEP = { bg: '#120C07', paper: '#EFE3C8', ink: '#3A2716', mid: '#8A6A44', warm: '#FFB066', old: '#E9D3A8' };
const RUPEE = '₹';

// ---------- shared drawing ----------
function arrowGlyph(x, y, len, col, a = 1, dir = 0, lw = 5) {
  if (a <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(dir); ctx.globalAlpha = a; ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(-len / 2, 0); ctx.lineTo(len / 2, 0); ctx.moveTo(len / 2 - 14, -13); ctx.lineTo(len / 2, 0); ctx.lineTo(len / 2 - 14, 13); ctx.stroke(); ctx.restore();
}
function ripple(x, y, t, t0, col = COL.white, r0 = 10, r1 = 90) {
  const p = (t - t0) / 0.7; if (p < 0 || p > 1) return;
  additive(() => { ctx.globalAlpha = (1 - p) * 0.9; ctx.strokeStyle = col; ctx.lineWidth = 4 * (1 - p) + 1; ctx.beginPath(); ctx.arc(x, y, lerp(r0, r1, eo(p)), 0, 7); ctx.stroke(); });
}
function pill(x, y, label, col, a = 1, { size = 30, h = 76, glowA = 0, fill = 0.6, tcol = COL.white, solid = 0 } = {}) {
  if (a <= 0.003) return 0;
  const f = F.mono(size), w = mw(label, f, 3) + 64;
  glass(x - w / 2, y - h / 2, w, h, h / 2, a, { edge: col, glowA, fill });
  if (solid > 0) { ctx.save(); ctx.globalAlpha = a * solid; rr(x - w / 2, y - h / 2, w, h, h / 2); ctx.fillStyle = col; ctx.fill(); ctx.restore(); }
  txt(label, x, y + size * 0.36, f, { color: tcol, alpha: a, ls: 3 });
  return w;
}
// icons, unit box 100, centered; falls back to the engine's icon()
function ic(name, x, y, s, col, a = 1, lw = 5) {
  if (a <= 0.003) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(s / 100, s / 100); ctx.globalAlpha = Math.min(1, a);
  ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = lw; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const P = () => ctx.beginPath(), S = () => ctx.stroke(), dot = (x, y, r) => { P(); ctx.arc(x, y, r, 0, 7); ctx.fill(); };
  switch (name) {
    case 'tv': rr(-46, -30, 92, 62, 10); S(); rr(-36, -21, 58, 44, 6); S(); dot(34, -12, 3.5); dot(34, 2, 3.5);
      P(); ctx.moveTo(-16, -48); ctx.lineTo(0, -30); ctx.lineTo(16, -48); ctx.moveTo(-30, 32); ctx.lineTo(-36, 46); ctx.moveTo(30, 32); ctx.lineTo(36, 46); S(); break;
    case 'car': P(); ctx.moveTo(-48, 16); ctx.lineTo(-48, 0); ctx.lineTo(-32, -4); ctx.lineTo(-18, -24); ctx.lineTo(18, -24); ctx.lineTo(32, -4); ctx.lineTo(48, 0); ctx.lineTo(48, 16); ctx.closePath(); S();
      P(); ctx.moveTo(0, -24); ctx.lineTo(0, -4); ctx.moveTo(-32, -4); ctx.lineTo(32, -4); S(); P(); ctx.arc(-26, 18, 10, 0, 7); S(); P(); ctx.arc(26, 18, 10, 0, 7); S(); break;
    case 'disc': P(); ctx.arc(0, 0, 42, 0, 7); S(); P(); ctx.arc(0, 0, 11, 0, 7); S(); P(); ctx.arc(0, 0, 28, -2.4, -1.6); S(); break;
    case 'computer': rr(-44, -42, 88, 62, 8); S(); P(); ctx.moveTo(-10, 20); ctx.lineTo(-14, 32); ctx.lineTo(14, 32); ctx.lineTo(10, 20); S(); rr(-42, 38, 84, 10, 3); S(); break;
    case 'note': P(); ctx.moveTo(-8, 26); ctx.lineTo(-8, -34); ctx.lineTo(30, -42); ctx.lineTo(30, 18); S(); P(); ctx.moveTo(-8, -20); ctx.lineTo(30, -28); S();
      P(); ctx.ellipse(-20, 26, 13, 10, -0.4, 0, 7); ctx.fill(); P(); ctx.ellipse(18, 18, 13, 10, -0.4, 0, 7); ctx.fill(); break;
    case 'film': rr(-42, -14, 84, 54, 6); S(); rr(-42, -36, 84, 16, 4); S();
      P(); for (const dx of [-24, -4, 16]) { ctx.moveTo(dx, -36); ctx.lineTo(dx + 10, -20); } S();
      P(); ctx.moveTo(-10, 0); ctx.lineTo(14, 13); ctx.lineTo(-10, 26); ctx.closePath(); ctx.fill(); break;
    case 'window': rr(-44, -36, 88, 72, 8); S(); P(); ctx.moveTo(-44, -18); ctx.lineTo(44, -18); S(); dot(-33, -27, 3.5); dot(-22, -27, 3.5);
      P(); ctx.moveTo(-12, -4); ctx.lineTo(-24, 9); ctx.lineTo(-12, 22); ctx.moveTo(12, -4); ctx.lineTo(24, 9); ctx.lineTo(12, 22); S(); break;
    case 'dumbbell': P(); ctx.moveTo(-26, 0); ctx.lineTo(26, 0); S(); rr(-40, -22, 12, 44, 3); S(); rr(28, -22, 12, 44, 3); S(); rr(-52, -13, 10, 26, 3); S(); rr(42, -13, 10, 26, 3); S(); break;
    case 'food': P(); ctx.moveTo(-44, -2); ctx.lineTo(44, -2); ctx.quadraticCurveTo(40, 38, 0, 38); ctx.quadraticCurveTo(-40, 38, -44, -2); S();
      P(); ctx.moveTo(-14, -12); ctx.quadraticCurveTo(-22, -24, -14, -38); ctx.moveTo(8, -12); ctx.quadraticCurveTo(0, -24, 8, -38); S(); break;
    case 'house': P(); ctx.moveTo(-44, -2); ctx.lineTo(0, -42); ctx.lineTo(44, -2); S(); P(); ctx.moveTo(-32, -12); ctx.lineTo(-32, 40); ctx.lineTo(32, 40); ctx.lineTo(32, -12); S(); rr(-10, 12, 20, 28, 3); S(); break;
    case 'brief': rr(-44, -20, 88, 58, 8); S(); P(); ctx.moveTo(-16, -20); ctx.lineTo(-16, -34); ctx.lineTo(16, -34); ctx.lineTo(16, -20); S(); P(); ctx.moveTo(-44, 6); ctx.lineTo(44, 6); S(); break;
    case 'health': P(); ctx.moveTo(0, 38); ctx.bezierCurveTo(-62, -4, -32, -54, 0, -22); ctx.bezierCurveTo(32, -54, 62, -4, 0, 38); ctx.closePath(); S();
      P(); ctx.moveTo(0, -10); ctx.lineTo(0, 16); ctx.moveTo(-13, 3); ctx.lineTo(13, 3); S(); break;
    case 'cap': P(); ctx.moveTo(0, -32); ctx.lineTo(50, -10); ctx.lineTo(0, 12); ctx.lineTo(-50, -10); ctx.closePath(); S();
      P(); ctx.moveTo(-28, 2); ctx.lineTo(-28, 24); ctx.quadraticCurveTo(0, 42, 28, 24); ctx.lineTo(28, 2); S(); P(); ctx.moveTo(50, -10); ctx.lineTo(50, 18); S(); break;
    case 'register': rr(-48, 2, 96, 40, 6); S(); P(); ctx.moveTo(-38, 2); ctx.lineTo(-30, -24); ctx.lineTo(30, -24); ctx.lineTo(38, 2); S(); rr(-20, -48, 40, 20, 4); S();
      for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) dot(-16 + i * 16, -16 + j * 10, 3);
      P(); ctx.moveTo(-48, 24); ctx.lineTo(48, 24); S(); break;
    case 'lock': rr(-30, -6, 60, 46, 8); S(); P(); ctx.moveTo(-20, -6); ctx.lineTo(-20, -20); ctx.arc(0, -20, 20, Math.PI, 0); ctx.lineTo(20, -6); S(); dot(0, 15, 5); break;
    case 'key': P(); ctx.arc(-24, 0, 16, 0, 7); S(); P(); ctx.moveTo(-8, 0); ctx.lineTo(44, 0); ctx.moveTo(30, 0); ctx.lineTo(30, 14); ctx.moveTo(42, 0); ctx.lineTo(42, 10); S(); break;
    case 'play': P(); ctx.moveTo(-18, -26); ctx.lineTo(28, 0); ctx.lineTo(-18, 26); ctx.closePath(); ctx.fill(); break;
    case 'refresh': { P(); ctx.arc(0, 0, 30, -0.4, 4.5); S(); const ex = Math.cos(4.5) * 30, ey = Math.sin(4.5) * 30;
      P(); ctx.moveTo(ex - 14, ey - 4); ctx.lineTo(ex, ey); ctx.lineTo(ex + 2, ey + 15); S(); break; }
    case 'building': rr(-30, -46, 60, 92, 4); S(); for (let i = 0; i < 2; i++) for (let j = 0; j < 4; j++) { rr(-18 + i * 22, -34 + j * 18, 14, 10, 2); ctx.fill(); } break;
    case 'coin': P(); ctx.arc(0, 0, 42, 0, 7); S(); P(); ctx.arc(0, 0, 32, 0, 7); S();
      ctx.font = F.B(46); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(RUPEE, 0, 2); break;
    default: ctx.restore(); icon(name, x, y, s, col, a, lw); return;
  }
  ctx.restore();
}
// back view of a person (shoulder line at y); used in the psychology and reveal scenes
function backView(x, y, s, a, rim = COL.cyan, headDx = 0, rimA = 1) {
  if (a <= 0) return;
  const path = () => {
    ctx.beginPath();
    ctx.moveTo(-240, 330); ctx.bezierCurveTo(-240, 120, -205, 40, -95, 18); ctx.quadraticCurveTo(-48, 8, -44, -26);
    ctx.lineTo(44, -26); ctx.quadraticCurveTo(48, 8, 95, 18); ctx.bezierCurveTo(205, 40, 240, 120, 240, 330); ctx.closePath();
    ctx.moveTo(headDx + 80, -120); ctx.ellipse(headDx, -120, 80, 96, 0, 0, 7);
  };
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.globalAlpha = a;
  path(); ctx.fillStyle = grad(0, -220, 0, 330, [[0, '#0B1020'], [1, '#03050B']]); ctx.fill();
  ctx.restore();
  additive(() => {
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
    path(); ctx.globalAlpha = a * rimA * 0.75; ctx.lineWidth = 4; ctx.strokeStyle = grad(0, -220, 0, 260, [[0, rgba(rim, 0.95)], [0.6, rgba(rim, 0.35)], [1, rgba(rim, 0)]]); ctx.stroke();
    ctx.globalAlpha = a * rimA * 0.25; ctx.lineWidth = 16; ctx.stroke();
    ctx.restore();
  });
}

// ---------- 1. hook: old family footage, then cut to black ----------
const FR = [ // [slot x, slot y, rotation, content]
  [292, 470, -0.045, 'tv'], [790, 455, 0.035, 'car'], [300, 835, 0.03, 'cd'], [786, 850, -0.03, 'pc']];
function setupHook() {
  T.h0 = LS(0); T.buy = WT(1, 'buy'); T.fr = [WT(2, 'tv'), WT(2, 'car'), WT(2, 'music'), WT(2, 'software')];
  T.lekin = LS(3); T.black = WT(3, 'aaj') + 0.3; T.own = WT(4, 'own'); T.subs = WT(4, 'subscribe');
  cue('projector', 0.05, 1); cue('stamp', T.buy - 0.1, 0.8);
  T.fr.forEach((x, i) => { if (i) cue('stamp', x - 0.05, 0.9); });
  cue('cut', T.black - 0.12, 1); cue('hit', T.own - 0.05, 0.7); cue('drop', T.subs - 0.05, 0.9);
}
function person(x, y, s) { ctx.beginPath(); ctx.arc(x, y - 66 * s, 17 * s, 0, 7); ctx.fill(); rr(x - 27 * s, y - 46 * s, 54 * s, 76 * s, 22 * s); ctx.fill(); }
function frameArt(kind, iw, ih) {
  const k = ih / 300;
  ctx.save(); ctx.scale(k, k);
  ctx.fillStyle = 'rgba(58,39,22,0.85)'; ctx.strokeStyle = SEP.ink;
  ctx.fillRect(-400, 90, 800, 200); // floor/table
  if (kind === 'tv') { ic('tv', 30, -10, 190, SEP.ink, 1, 7); ctx.fillStyle = SEP.ink; person(-140, 120, 1.5); person(-60, 140, 0.95); }
  if (kind === 'car') { ic('car', 20, 10, 270, SEP.ink, 1, 7); ctx.fillStyle = SEP.ink; person(-170, 125, 1.45); }
  if (kind === 'cd') { ic('disc', -60, -10, 170, SEP.ink, 1, 7); ctx.save(); ctx.translate(90, 0); ctx.rotate(0.12); ctx.lineWidth = 7; rr(-70, -70, 140, 140, 6); ctx.stroke(); ctx.restore(); }
  if (kind === 'pc') { ic('computer', 0, -10, 200, SEP.ink, 1, 7); ctx.fillStyle = SEP.ink; person(160, 140, 1.3); }
  ctx.restore();
}
function photoFrame(x, y, w, h, rot, a, kind, t, dark = 0) {
  if (a <= 0.003) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.globalAlpha = a;
  ctx.fillStyle = 'rgba(0,0,0,0.55)'; rr(-w / 2 + 12, -h / 2 + 16, w, h, 6); ctx.fill();
  ctx.fillStyle = SEP.paper; rr(-w / 2, -h / 2, w, h, 6); ctx.fill();
  const b = w * 0.035, iw = w - b * 2, ih = h - b * 2 - h * 0.08, top = -h / 2 + b;
  ctx.save(); ctx.beginPath(); ctx.rect(-iw / 2, top, iw, ih); ctx.clip();
  const g = ctx.createRadialGradient(-iw * 0.15, top + ih * 0.35, 10, 0, top + ih * 0.5, iw * 0.8);
  g.addColorStop(0, '#D8B47E'); g.addColorStop(0.55, '#9E774A'); g.addColorStop(1, '#3E2A16');
  ctx.fillStyle = g; ctx.fillRect(-iw / 2, top, iw, ih);
  ctx.save(); ctx.translate(0, top + ih / 2); frameArt(kind, iw, ih); ctx.restore();
  // scratches and age
  const R = rng(Math.floor(t * 12) + kind.length * 31);
  ctx.globalAlpha = a * 0.35; ctx.strokeStyle = '#FFF4DC'; ctx.lineWidth = 1.5;
  for (let i = 0; i < 3; i++) { const sx = (R() - 0.5) * iw; ctx.beginPath(); ctx.moveTo(sx, top); ctx.lineTo(sx + (R() - 0.5) * 20, top + ih); ctx.stroke(); }
  const v = ctx.createRadialGradient(0, top + ih / 2, ih * 0.3, 0, top + ih / 2, iw * 0.75);
  v.addColorStop(0, 'rgba(30,18,8,0)'); v.addColorStop(1, 'rgba(30,18,8,0.75)');
  ctx.globalAlpha = a; ctx.fillStyle = v; ctx.fillRect(-iw / 2, top, iw, ih);
  if (dark > 0) { ctx.globalAlpha = a * dark; ctx.fillStyle = '#000'; ctx.fillRect(-iw / 2, top, iw, ih); }
  ctx.restore();
  ctx.restore();
}
SCENE.hook = t => {
  if (t >= T.black) {
    ctx.globalAlpha = 1; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
    const a = clamp((t - T.own + 0.6) / 0.6);
    additive(() => { soft(CX, 760, 620, COL.blue, 0.12 * a); });
    reveal('FROM OWNERSHIP', CX, 700, F.B(96), t, T.own - 0.05, { fill: SEP.old, ls: -1 });
    const lw = eo((t - T.subs + 0.3) / 0.8);
    additive(() => line(CX - 300 * lw, 760, CX + 300 * lw, 760, rgba(COL.cyan, 0.8), 2, lw));
    reveal('TO ACCESS', CX, 870, F.B(110), t, T.subs - 0.05, { fill: HERO(), ls: -1 });
    return;
  }
  // sepia room
  const flick = 0.85 + 0.15 * hash(Math.floor(t * 18));
  ctx.globalAlpha = 1; ctx.fillStyle = SEP.bg; ctx.fillRect(0, 0, W, H);
  additive(() => { soft(CX, 620, 900, SEP.warm, 0.20 * flick); soft(CX, 360, 500, '#FFE2B0', 0.10 * flick); });
  // film leader before the first photo
  const la = clamp((t - 0.1) / 0.4) * (1 - clamp((t - T.buy + 0.3) / 0.4));
  if (la > 0) {
    ctx.save(); ctx.globalAlpha = la * 0.8; ctx.strokeStyle = SEP.old; ctx.lineWidth = 4;
    ctx.beginPath(); ctx.arc(CX, 520, 230, 0, 7); ctx.stroke(); ctx.beginPath(); ctx.arc(CX, 520, 190, 0, 7); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(CX - 300, 520); ctx.lineTo(CX + 300, 520); ctx.moveTo(CX, 220); ctx.lineTo(CX, 820); ctx.stroke();
    ctx.globalAlpha = la * 0.28; ctx.fillStyle = SEP.old; ctx.beginPath(); ctx.moveTo(CX, 520); ctx.arc(CX, 520, 190, -Math.PI / 2, -Math.PI / 2 + ((t * 1.3) % 1) * 6.283); ctx.closePath(); ctx.fill();
    ctx.restore();
  }
  // photos
  const dark = clamp((t - T.lekin) / 1.2) * 0.45, push = 1 + 0.05 * eio((t - T.lekin) / 2);
  ctx.save(); ctx.translate(CX, 660); ctx.scale(push, push); ctx.translate(-CX, -660);
  FR.forEach(([sx, sy, rot, kind], i) => {
    const at = i ? T.fr[i] - 0.12 : T.buy - 0.15;
    const p = (t - at) / 0.5; if (p <= 0) return;
    let x = sx, y = sy, w = 450, h = 360, r = rot;
    if (i === 0) {
      const m = eio((t - T.fr[0] + 0.15) / 0.6);
      x = lerp(CX, sx, m); y = lerp(560, sy, m); w = lerp(660, 450, m); h = lerp(528, 360, m); r = lerp(-0.02, rot, m);
    }
    const drop = eback(p), sc = lerp(1.25, 1, drop);
    photoFrame(x, y - (1 - eo(p)) * 40, w * sc, h * sc, r + (1 - drop) * 0.12, clamp(p * 3), kind, t, dark);
  });
  ctx.restore();
  // film grain, scratches, burn at the cut
  const R = rng(Math.floor(t * 24));
  ctx.save(); ctx.globalAlpha = 0.25; ctx.strokeStyle = '#FFF0D0'; ctx.lineWidth = 2;
  for (let i = 0; i < 2; i++) { const x = R() * W; ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x + (R() - 0.5) * 30, H); ctx.stroke(); }
  ctx.fillStyle = '#FFF0D0'; for (let i = 0; i < 14; i++) { ctx.globalAlpha = 0.35 * R(); ctx.beginPath(); ctx.arc(R() * W, R() * 1500, 1 + R() * 3, 0, 7); ctx.fill(); }
  ctx.globalAlpha = 0.12 * (1 - flick) * 4; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  const burn = clamp((t - (T.black - 0.22)) / 0.22);
  if (burn > 0) { ctx.globalAlpha = Math.sin(burn * Math.PI) * 0.5; ctx.fillStyle = '#FFB066'; ctx.fillRect(0, 0, W, H); }
  ctx.restore();
};

// ---------- 2. everyday reality: the phone fills with subscriptions ----------
const TILE_IC = ['note', 'film', 'window', 'cloud', 'dumbbell', 'food', 'game', 'tv', 'cap', 'health', 'brief', 'house', 'note', 'film', 'window', 'cloud', 'dumbbell', 'food', 'game', 'tv', 'cap', 'health', 'brief', 'house'];
const TILE_COL = [COL.pink, COL.red, COL.blue, COL.cyan, COL.green, COL.amber, COL.violet, COL.cyan, COL.blue, COL.red, COL.amber, COL.green];
const PH = { x: 540, y: 790, w: 540, h: 1020 };
function tileXY(i) { return [-225 + 48 + (i % 4) * 118, -300 + Math.floor(i / 4) * 118]; }
function setupEveryday() {
  T.e = [WT(5, 'music'), WT(6, 'movies'), WT(7, 'software'), WT(8, 'cloud'), WT(9, 'fitness'), WT(9, 'food')];
  T.burst = WT(9, 'food') + 0.6; T.pay = WT(10, 'payment'); T.enahi = WT(10, 'nahi');
  T.tiles = TILE_IC.map((_, i) => i < 6 ? T.e[i] - 0.1 : T.burst + (i - 6) * 0.05);
  T.e.forEach(x => cue('pop', x - 0.05, 1.0));
  for (let i = 6; i < 24; i += 2) cue('tick', T.tiles[i], 0.8);
  cue('coin', T.pay + 0.25, 1); cue('glitch', T.enahi, 0.6); cue('unfold', T.enahi + 0.1, 1);
}
function tile(x, y, s, i, a, t) {
  if (a <= 0.003) return;
  const col = TILE_COL[i % TILE_COL.length], w = 96 * s;
  ctx.save(); ctx.globalAlpha = a;
  rr(x - w / 2, y - w / 2, w, w, 24 * s); ctx.fillStyle = grad(x, y - w / 2, x, y + w / 2, [[0, rgba(col, 0.55)], [1, rgba(col, 0.18)]]); ctx.fill();
  ctx.lineWidth = 2; ctx.strokeStyle = rgba(col, 0.9); ctx.stroke(); ctx.restore();
  ic(TILE_IC[i], x, y, 56 * s, '#FFFFFF', a, 6);
}
SCENE.everyday = t => {
  const t0 = SCN[1].t0;
  const ap = eo5((t - t0 + 0.2) / 1.0), shrink = eio((t - T.pay + 0.5) / 0.8);
  const sc = lerp(0.9, 1, ap) * lerp(1, 0.84, shrink), dy = (1 - ap) * 260 + shrink * 110;
  ctx.save(); ctx.translate(PH.x, PH.y + dy); ctx.scale(sc, sc);
  additive(() => soft(0, 0, 700, COL.violet, 0.22 * ap));
  glass(-PH.w / 2, -PH.h / 2, PH.w, PH.h, 70, ap, { edge: COL.cyan, fill: 0.85, lw: 3, glowA: 0.6 });
  ctx.save(); ctx.globalAlpha = ap; rr(-PH.w / 2 + 18, -PH.h / 2 + 18, PH.w - 36, PH.h - 36, 54); ctx.fillStyle = '#050914'; ctx.fill();
  rr(-60, -PH.h / 2 + 36, 120, 30, 15); ctx.fillStyle = '#000'; ctx.fill(); ctx.restore();
  // tiles
  TILE_IC.forEach((_, i) => {
    const at = T.tiles[i], p = (t - at) / (i < 6 ? 0.6 : 0.4); if (p <= 0) return;
    let [x, y] = tileXY(i), s = eback(Math.min(1, p));
    if (i < 6) { const m = eo5(p); x = lerp(0, x, m); y = lerp(-120, y, m); s = lerp(2.6, 1, m); }
    tile(x, y, s, i, clamp(p * 3) * ap, t);
    if (i < 6) ripple(...tileXY(i), t, at + 0.55, TILE_COL[i], 30, 110);
    // recurring badge
    const bp = eback((t - T.enahi - 0.15 - i * 0.03) / 0.4);
    if (bp > 0) {
      const [bx, by] = tileXY(i);
      ctx.save(); ctx.globalAlpha = ap; ctx.beginPath(); ctx.arc(bx + 38, by - 38, 19 * bp, 0, 7); ctx.fillStyle = COL.ink; ctx.fill(); ctx.restore();
      ctx.save(); ctx.translate(bx + 38, by - 38); ctx.rotate(t * 3 + i); ic('refresh', 0, 0, 30 * bp, COL.green, ap, 9); ctx.restore();
    }
  });
  ctx.restore();
  // a single one-time payment falls, then loses
  const cp = (t - T.pay) / 0.7;
  if (cp > 0) {
    const gone = eio((t - T.enahi) / 0.8);
    const y = lerp(-80, 215, eback(Math.min(1, cp))) + gone * 60;
    const col = mix(COL.amber, COL.dim, gone);
    additive(() => soft(CX, y, 160, col, 0.5 * (1 - gone)));
    ic('coin', CX, y, 120, col, clamp(cp * 3) * (1 - gone * 0.8), 6);
  }
};

// ---------- 3. why companies love it ----------
const PILLS_A = [['BUY', -320], ['PAYMENT', 0], ['END', 320]];
const LOOP = [['SUBSCRIBE', 0, -300], ['MONTHLY PAYMENT', 300, 0], ['CONTINUE', 0, 300], ['RENEW', -300, 0]];
function setupWhy() {
  T.w0 = LS(11); T.loop = WT(11, 'predictable') - 0.3; T.cust = WT(12, 'customer'); T.month = WT(13, 'month');
  T.chart = LS(14) - 0.1; T.cnt = WT(15, 'customers'); T.rev = WT(16, 'revenue'); T.kal = WT(17, 'kal');
  T.orbit = T.loop + 0.9; T.lap = 2.6;
  cue('coin', T.w0 + 0.2, 0.7); cue('click', T.w0 + 1.4, 0.8); cue('morph', T.loop, 1); cue('success', T.loop + 0.8, 0.8);
  cue('pop', T.cust, 0.9); cue('hit', T.month - 0.05, 0.6);
  for (let k = 0; k < 6; k++) cue('chime', T.orbit + T.lap * k, 0.45);
  cue('whoosh', T.chart, 0.6); cue('tick', T.cnt, 1); cue('sweep', T.rev - 0.1, 0.8); cue('swell', T.kal - 0.2, 0.7);
}
SCENE.why = t => {
  const g = eio((t - T.chart) / 0.9), cy = lerp(780, 600, g), k = lerp(1, 0.56, g);
  const m = eio((t - T.loop) / 0.9);
  ctx.save(); ctx.translate(CX, cy); ctx.scale(k, k);
  // register over the linear flow
  const ra = clamp((t - T.w0 + 0.4) / 0.5) * (1 - m);
  additive(() => soft(0, -300, 300, COL.amber, 0.25 * ra));
  ic('register', 0, -300, 200, COL.amber, ra, 5);
  // loop ring
  const la = clamp((t - T.loop - 0.4) / 0.6);
  if (la > 0) additive(() => {
    ctx.globalAlpha = 0.55 * la; ctx.strokeStyle = COL.cyan; ctx.lineWidth = 3; ctx.setLineDash([14, 14]); ctx.lineDashOffset = -t * 60;
    ctx.beginPath(); ctx.arc(0, 0, 300, 0, 7); ctx.stroke(); ctx.setLineDash([]);
    for (let q = 0; q < 4; q++) { const an = -Math.PI / 4 + q * Math.PI / 2; arrowGlyph(Math.cos(an) * 300, Math.sin(an) * 300, 40, COL.cyan, la, an + Math.PI / 2, 5); }
    if (t > T.orbit) { const th = -Math.PI / 2 + (t - T.orbit) / T.lap * 6.283; glow(Math.cos(th) * 300, Math.sin(th) * 300, 60, COL.green, la); glow(Math.cos(th) * 300, Math.sin(th) * 300, 18, '#FFFFFF', la); }
  });
  // linear flow: coin rides BUY -> PAYMENT -> END, then stops
  if (m < 1) {
    const ca = clamp((t - T.w0 + 0.3) / 0.5) * (1 - m);
    arrowGlyph(-160, -40 + 0, 50, COL.dim, ca * 0.8); arrowGlyph(160, -40, 50, COL.dim, ca * 0.8);
    const cp = eio((t - T.w0 - 0.2) / 1.2);
    if (cp > 0 && cp < 1.2) ic('coin', lerp(-320, 320, cp), -130, 60, COL.amber, ca, 6);
  }
  const endRed = clamp((t - T.w0 - 1.4) / 0.3) * (1 - m);
  PILLS_A.forEach(([lab, x], i) => {
    const [lab2, x2, y2] = LOOP[i];
    const a0 = clamp((t - T.w0 + 0.3 - i * 0.15) / 0.5);
    const px = lerp(x, x2, m), py = lerp(-40, y2, m);
    pill(px, py, lab, i === 2 ? mix(COL.white, COL.red, endRed) : COL.white, a0 * (1 - clamp(m * 2)), { glowA: i === 2 ? endRed : 0 });
  });
  LOOP.forEach(([lab, x, y], i) => {
    let near = 0;
    if (t > T.orbit) { const th = ((t - T.orbit) / T.lap * 6.283) % 6.283, ang = (i * Math.PI / 2); near = Math.exp(-(((th - ang + 9.42) % 6.283 - 3.14) ** 2) / 0.08); }
    pill(x, y, lab, [COL.cyan, COL.green, COL.violet, COL.amber][i], clamp((m - 0.4) * 2.5 - (i === 3 ? 0.3 : 0)), { glowA: near, solid: near * 0.25 });
  });
  // the customer in the middle
  const ua = eback((t - T.cust) / 0.5);
  if (ua > 0.001) {
    additive(() => soft(0, 0, 200, COL.green, 0.35 * clamp(ua)));
    ic('user', 0, 10, 130 * ua, COL.white, clamp(ua), 6);
    for (let q = 0; q < 6; q++) ripple(0, 0, t, T.orbit + T.lap * q, COL.green, 60, 200);
  }
  ctx.restore();
  // ONE CUSTOMER -> RECURRING REVENUE
  const out = LE(17) + 0.4;
  reveal('ONE CUSTOMER', CX, 200, F.B(72), t, T.month - 0.1, { t1: out, fill: '#FFFFFF', ls: -1 });
  arrowGlyph(CX, 262, 52, COL.cyan, eo((t - T.month - 0.15) / 0.4) * (1 - clamp((t - out) / 0.45)), Math.PI / 2, 6);
  reveal('RECURRING REVENUE', CX, 355, F.B(72), t, T.month + 0.3, { t1: out, fill: HERO(), ls: -1 });
  // chart: customers, revenue, and the months still to come
  if (t > T.chart) {
    const ca = clamp((t - T.chart) / 0.6);
    const base = 1300, x0 = 170, st = 62;
    line(140, base, 940, base, rgba(COL.dim, 0.7), 2, ca);
    for (let i = 0; i < 8; i++) { const p = eback((t - T.cnt - i * 0.06) / 0.4); if (p > 0) ic('user', 230 + i * 89, 960, 62 * p, COL.cyan, clamp(p), 7); }
    for (let i = 0; i < 12; i++) {
      const fut = i >= 8, at = fut ? T.kal + (i - 8) * 0.12 : T.rev + i * 0.07;
      const p = eo5((t - at) / 0.6); if (p <= 0) continue;
      const h = (100 + i * 13) * p, x = x0 + i * st;
      ctx.save(); ctx.globalAlpha = ca;
      if (fut) { ctx.setLineDash([8, 8]); ctx.strokeStyle = rgba(COL.green, 0.85); ctx.lineWidth = 3; rr(x, base - h, 40, h, 6); ctx.stroke(); ctx.setLineDash([]); ctx.fillStyle = rgba(COL.green, 0.12); ctx.fill(); }
      else { rr(x, base - h, 40, h, 6); ctx.fillStyle = grad(0, base - h, 0, base, [[0, COL.cyan], [1, rgba(COL.blue, 0.35)]]); ctx.fill(); }
      ctx.restore();
      if (!fut) additive(() => glow(x + 20, base - h, 26, COL.cyan, 0.5 * ca));
    }
  }
};

// ---------- 4. the psychology ----------
function setupPsych() {
  T.p0 = LS(18); T.smart = WT(18, 'smart'); T.change = WT(19, 'change'); T.cA = LS(20) - 0.1; T.exp = WT(20, 'expensive');
  T.cB = LS(21) - 0.1; T.easy = WT(22, 'easy'); T.lift = LS(23) - 0.2; T.own2 = WT(24, 'ownership'); T.nahi2 = WT(24, 'nahi'); T.conv = WT(24, 'convenience');
  cue('sparkle', T.smart, 0.8); cue('charge', T.change - 0.5, 0.7); cue('slam', T.cA + 0.2, 0.9); cue('drop', T.exp, 0.5);
  cue('pop', T.cB + 0.2, 0.9); cue('success', T.easy, 1); cue('whoosh', T.lift, 0.6); cue('click', T.nahi2, 1); cue('resolve', T.conv - 0.05, 1);
}
function priceCard(x, y, s, a, price, sub, col, glowA, t) {
  if (a <= 0.003) return;
  const w = 400, h = 300;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  glass(-w / 2, -h / 2, w, h, 34, a, { edge: col, fill: 0.75, lw: 3, glowA });
  txt(price, 0, 10, F.B(104), { color: '#FFFFFF', alpha: a, ls: -2, maxW: 340 });
  txt(sub, 0, 92, F.mono(30), { color: col, alpha: a, ls: 5 });
  ctx.restore();
}
SCENE.psych = t => {
  const ba = clamp((t - T.p0 + 0.2) / 0.6) * (1 - clamp((t - T.cA + 0.4) / 0.4));
  [340, 540, 740].forEach((x, i) => {
    ic('building', x, 560 - (i === 1 ? 30 : 0), i === 1 ? 190 : 150, COL.blue, ba, 4);
    const sp = (t - T.smart - i * 0.12) / 0.6;
    if (sp > 0 && sp < 1) additive(() => glow(x + 40, 440, 60 * Math.sin(sp * Math.PI), COL.amber, ba));
  });
  // the viewer, from behind
  const va = clamp((t - T.p0) / 0.8), turn = eio((t - T.easy) / 0.6) * 26 - eio((t - T.cA) / 0.6) * 18 * (1 - eio((t - T.cB) / 0.5));
  backView(CX, 1210, 1, va, mix(COL.amber, COL.cyan, eio((t - T.change) / 0.8)), turn, 1);
  const lift = eio((t - T.lift) / 0.8);
  const ly = lerp(560, 330, lift), ls = lerp(1, 0.72, lift);
  // ₹12,000 one-time: heavy
  const pa = eback((t - T.cA) / 0.5), sink = eio((t - T.exp) / 0.6);
  const shake = Math.sin(t * 40) * 6 * clamp(1 - Math.abs(t - T.exp - 0.15) / 0.2);
  priceCard(lerp(CX, 292, eio((t - T.cB) / 0.6)) + shake, ly + (1 - clamp(pa)) * -60 + sink * 60 * (1 - lift), ls * lerp(0.9, 1, clamp(pa)), clamp(pa) * (1 - sink * 0.35),
    RUPEE + '12,000', 'ONE-TIME', mix(COL.amber, COL.red, sink), sink * 0.6, t);
  // ₹999 / month: easy
  const pb = eback((t - T.cB) / 0.5), up = eio((t - T.easy) / 0.5);
  priceCard(790, ly - up * 50 * (1 - lift), ls * lerp(0.9, 1, clamp(pb)) * (1 + 0.07 * up), clamp(pb), RUPEE + '999', '/ MONTH', mix(COL.cyan, COL.green, up), up, t);
  if (up > 0) { ic('check', 790 + 150 * ls, ly - up * 50 * (1 - lift) - 115 * ls, 70 * eback((t - T.easy) / 0.4), COL.green, up * (1 - lift), 9); }
  // ownership nahi... convenience
  reveal('OWNERSHIP', CX, 660, F.B(104), t, T.own2 - 0.05, { fill: '#FFFFFF', alpha: 1 - 0.55 * eio((t - T.nahi2) / 0.4), ls: -1 });
  const sk = eo5((t - T.nahi2) / 0.35);
  if (sk > 0) additive(() => line(CX - 300, 625, CX - 300 + 600 * sk, 625, rgba(COL.red, 0.95), 9, 1));
  reveal('CONVENIENCE.', CX, 800, F.B(104), t, T.conv - 0.05, { fill: HERO(), ls: -1 });
};

// ---------- 5. the hidden cost ----------
const PRICES = [199, 499, 999], PCOL = { 199: COL.cyan, 499: COL.violet, 999: COL.pink };
const SUBTILE_IC = ['note', 'film', 'window', 'cloud', 'dumbbell', 'food', 'game', 'tv', 'cap', 'health'];
function gridXY(i) { return [212 + (i % 4) * 219, 420 + Math.floor(i / 4) * 162]; }
function setupHidden() {
  T.prob = LS(25); T.one = LS(26); T.p199 = WT(27, '199'); T.p499 = WT(27, '499'); T.p999 = WT(27, '999');
  T.judte = WT(28, 'judte'); T.stack = WT(28, 'cost') - 0.3; T.dis = WT(28, 'disappear'); T.shat = WT(29, 'pieces') - 0.1; T.hide = WT(29, 'hide');
  T.tin = Array.from({ length: 20 }, (_, i) => i === 0 ? T.one : i < 5 ? T.p499 + (i - 1) * 0.06 : i < 10 ? T.p999 + (i - 5) * 0.05 : T.judte + (i - 10) * 0.04);
  const R = rng(55); T.frag = Array.from({ length: 120 }, () => [(R() - 0.5) * 900, (R() - 0.5) * 700 - 150, (R() - 0.5) * 3]);
  cue('glitch', T.prob - 0.05, 1); cue('alert', T.prob, 1); cue('pop', T.one, 0.8); cue('tick', T.p199, 1);
  cue('blip', T.p499, 0.9); cue('blip', T.p999, 1.0); cue('unfold', T.judte, 1);
  for (let k = 0; k < 8; k++) cue('click', T.stack + 0.15 + k * 0.08, 0.5);
  cue('slam', T.dis - 0.05, 1); cue('glitch', T.shat, 0.8); cue('dissolve', T.shat + 0.1, 1);
}
function subTile(x, y, w, h, i, a, priceA) {
  if (a <= 0.003) return;
  const pr = PRICES[i % 3], col = PCOL[pr];
  glass(x - w / 2, y - h / 2, w, h, Math.min(24, h / 2), a, { edge: col, fill: 0.7, lw: 2.5 });
  const ca = a * clamp((h - 60) / 60), k = Math.max(1, h / 130);
  ic(SUBTILE_IC[i % SUBTILE_IC.length], x - w / 2 + 52 * k, y, 52 * k, col, ca, 6);
  txt(RUPEE + pr, x + 30 * k, y + 15 * k, F.B(44 * k), { color: '#FFFFFF', alpha: ca * priceA, maxW: w - 110 * k });
}
SCENE.hidden = t => {
  // problem: red glitch
  const pg = clamp(1 - (t - T.prob) / 0.7) * clamp((t - T.prob + 0.1) / 0.1);
  if (pg > 0) {
    const R = rng(Math.floor(t * 30));
    ctx.save(); ctx.globalAlpha = 0.14 * pg; ctx.fillStyle = COL.red; ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 9; i++) { ctx.globalAlpha = 0.5 * pg * R(); ctx.fillRect(0, R() * 1400, W, 4 + R() * 30); }
    ctx.restore();
  }
  const sp = i => eio((t - T.stack - i * 0.035) / 0.75);
  const shat = clamp((t - T.shat) / 1.6);
  for (let i = 19; i >= 0; i--) {
    const p = (t - T.tin[i]) / 0.45; if (p <= 0) continue;
    let [x, y] = gridXY(i), w = 196, h = 130;
    if (i === 0) { const m = eio((t - T.p499 + 0.2) / 0.6); x = lerp(CX, x, m); y = lerp(700, y, m); w = lerp(330, 196, m); h = lerp(210, 130, m); }
    const s = sp(i);
    x = lerp(x, CX, s); y = lerp(y, 1190 - i * 34, s); w = lerp(w, 440, s); h = lerp(h, 30, s);
    const pop = eback(Math.min(1, p));
    if (shat > 0) continue;
    subTile(x, y, w * pop, h * pop, i, clamp(p * 3), i === 0 ? clamp((t - T.p199) / 0.25) : 1);
    if (s > 0.6) additive(() => { ctx.globalAlpha = (s - 0.6) * 2.5 * 0.5; rr(x - w / 2, y - h / 2, w, h, 8); ctx.fillStyle = rgba(mix(COL.amber, COL.red, i / 19), 0.9); ctx.fill(); });
  }
  if (t > T.dis - 0.2 && shat === 0) additive(() => soft(CX, 870, 520, COL.red, 0.25 * clamp((t - T.dis + 0.2) / 0.5)));
  // shatter into small pieces that hide in the dark; the outline of the total stays
  if (shat > 0) {
    const e = eo(shat);
    T.frag.forEach(([vx, vy, vr], k) => {
      const i = k % 20, j = Math.floor(k / 20), x0 = CX - 183 + j * 73, y0 = 1190 - i * 34;
      const x = x0 + vx * e, y = y0 + vy * e, a = lerp(1, 0.16, e);
      ctx.save(); ctx.translate(x, y); ctx.rotate(vr * e); ctx.globalAlpha = a; ctx.fillStyle = mix(COL.amber, COL.red, i / 19); rr(-30 * (1 - e * 0.5), -12, 60 * (1 - e * 0.5), 24, 5); ctx.fill(); ctx.restore();
    });
    const ga = clamp((t - T.hide) / 0.6) * (0.55 + 0.25 * Math.sin(t * 4));
    ctx.save(); ctx.globalAlpha = ga; ctx.setLineDash([12, 12]); ctx.lineDashOffset = -t * 30; ctx.strokeStyle = COL.red; ctx.lineWidth = 3;
    rr(CX - 225, 1190 - 19 * 34 - 20, 450, 19 * 34 + 40, 10); ctx.stroke(); ctx.restore();
  }
  const out = SCN[4].t1;
  reveal('SMALL PAYMENTS.', CX, 205, F.B(76), t, T.p999 + 0.2, { t1: out, fill: '#FFFFFF', ls: -1 });
  reveal('BIG TOTAL.', CX, 300, F.B(84), t, T.dis - 0.05, { t1: out, fill: grad(300, 0, 780, 0, [[0, COL.amber], [1, COL.red]]), ls: -1 });
};

// ---------- 6. ownership is changing ----------
const OX = [230, 540, 850], OY = 600;
const CARDS = ['LOGIN', 'ACCOUNT', 'ACTIVE PLAN'];
function setupOwning() {
  T.o0 = LS(30); T.prod = WT(30, 'product'); T.acc = WT(31, 'access') - 0.1;
  T.mv = LS(32) - 0.1; T.mvOwn = WT(32, 'own'); T.mvAcc = WT(33, 'access'); T.sw = LS(34) - 0.1; T.rtu = WT(35, 'righttouse'); T.mean = WT(36, 'ownership'); T.chg = WT(36, 'change');
  const R = rng(31); T.parts = [];
  for (let o = 0; o < 3; o++) for (let k = 0; k < 170; k++) T.parts.push({ o, sx: OX[o] + (R() - 0.5) * 190, sy: OY + (R() - 0.5) * 250, ex: OX[o] + (R() - 0.5) * 250, ey: OY + (R() - 0.5) * 300, d: R() * 0.45, c: R() });
  cue('stamp', T.o0 + 0.1, 0.6); cue('stamp', T.prod - 0.1, 0.6); cue('stamp', T.prod + 0.2, 0.6);
  cue('morph', T.acc, 1.1); cue('success', T.acc + 0.9, 0.6);
  cue('whoosh', T.mv, 0.5); cue('alert', T.mvOwn, 1); cue('charge', T.mvAcc - 0.3, 0.8); cue('swipe', T.sw, 1); cue('click', T.rtu + 0.2, 1); cue('chime', T.rtu + 0.3, 0.7);
  cue('swell', T.mean - 0.4, 0.8); cue('hit', T.chg, 0.5);
}
function physObj(o, x, y, a) {
  if (a <= 0.003) return;
  ctx.save(); ctx.globalAlpha = a;
  if (o === 0) { // DVD in its case
    ctx.beginPath(); ctx.arc(x, y - 110, 84, 0, 7); ctx.fillStyle = grad(x - 80, y - 190, x + 80, y - 30, [[0, '#DDE6F2'], [0.45, '#9FB6D6'], [0.55, '#F4D9FF'], [1, '#8EA2C2']]); ctx.fill();
    ctx.beginPath(); ctx.arc(x, y - 110, 16, 0, 7); ctx.fillStyle = '#1B2238'; ctx.fill();
    rr(x - 95, y - 100, 190, 230, 10); ctx.fillStyle = grad(x, y - 100, x, y + 130, [[0, '#2A3657'], [1, '#141B30']]); ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = '#C9D4EA'; ctx.stroke();
    ic('film', x, y + 10, 100, '#E8EEF9', a, 6);
  } else if (o === 1) { // a downloaded song file
    ctx.beginPath(); ctx.moveTo(x - 90, y - 125); ctx.lineTo(x + 50, y - 125); ctx.lineTo(x + 90, y - 85); ctx.lineTo(x + 90, y + 125); ctx.lineTo(x - 90, y + 125); ctx.closePath();
    ctx.fillStyle = grad(x, y - 125, x, y + 125, [[0, '#F7F3EA'], [1, '#D9D0BE']]); ctx.fill();
    ctx.beginPath(); ctx.moveTo(x + 50, y - 125); ctx.lineTo(x + 50, y - 85); ctx.lineTo(x + 90, y - 85); ctx.fillStyle = '#BDB29C'; ctx.fill();
    ic('note', x, y + 5, 120, '#2A3040', a, 7);
  } else { // software CD box
    ctx.beginPath(); ctx.moveTo(x - 95, y - 120); ctx.lineTo(x - 60, y - 150); ctx.lineTo(x + 120, y - 150); ctx.lineTo(x + 85, y - 120); ctx.closePath(); ctx.fillStyle = '#5B7FD8'; ctx.fill();
    ctx.beginPath(); ctx.moveTo(x + 85, y - 120); ctx.lineTo(x + 120, y - 150); ctx.lineTo(x + 120, y + 100); ctx.lineTo(x + 85, y + 130); ctx.closePath(); ctx.fillStyle = '#26408A'; ctx.fill();
    ctx.fillStyle = grad(x, y - 120, x, y + 130, [[0, '#3D63C9'], [1, '#22397E']]); ctx.fillRect(x - 95, y - 120, 180, 250);
    ic('disc', x - 5, y, 120, '#E8EEF9', a, 6);
  }
  ctx.restore();
}
function accessCard(o, x, y, a, t, glowA = 0) {
  if (a <= 0.003) return;
  const w = 270, h = 320, col = [COL.cyan, COL.violet, COL.green][o];
  glass(x - w / 2, y - h / 2, w, h, 30, a, { edge: col, fill: 0.75, lw: 3, glowA });
  txt(CARDS[o], x, y - 110, F.mono(26), { color: col, alpha: a, ls: 4, maxW: w - 30 });
  ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = rgba(COL.white, 0.35); ctx.lineWidth = 2;
  if (o === 0) {
    rr(x - 100, y - 70, 200, 44, 12); ctx.stroke(); rr(x - 100, y - 12, 200, 44, 12); ctx.stroke();
    ctx.fillStyle = rgba(COL.white, 0.8); for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.arc(x - 76 + i * 20, y + 10, 5, 0, 7); ctx.fill(); }
    rr(x - 100, y + 52, 200, 52, 26); ctx.fillStyle = rgba(COL.cyan, 0.85); ctx.fill();
  } else if (o === 1) {
    ctx.beginPath(); ctx.arc(x, y - 10, 58, 0, 7); ctx.fillStyle = rgba(COL.violet, 0.2); ctx.fill(); ctx.strokeStyle = rgba(COL.violet, 0.9); ctx.stroke();
    ctx.restore(); ic('user', x, y - 4, 92, '#FFFFFF', a, 7); ctx.save(); ctx.globalAlpha = a;
    rr(x - 80, y + 72, 160, 12, 6); ctx.fillStyle = rgba(COL.white, 0.3); ctx.fill(); rr(x - 55, y + 96, 110, 12, 6); ctx.fill();
  } else {
    ctx.restore();
    additive(() => glow(x, y - 10, 70 + 10 * Math.sin(t * 4), COL.green, a));
    ctx.save(); ctx.translate(x, y - 10); ctx.rotate(t * 1.4); ic('refresh', 0, 0, 150, COL.green, a * 0.8, 4); ctx.restore();
    ctx.save(); ctx.globalAlpha = a;
    rr(x - 100, y + 90, 200, 12, 6); ctx.fillStyle = rgba(COL.white, 0.2); ctx.fill(); rr(x - 100, y + 90, 200 * (0.3 + 0.7 * ((t * 0.15) % 1)), 12, 6); ctx.fillStyle = COL.green; ctx.fill();
  }
  ctx.restore();
}
SCENE.owning = t => {
  const dis = clamp((t - T.acc) / 0.35);
  [T.o0 - 0.1, T.prod - 0.2, T.prod + 0.1].forEach((at, o) => {
    const p = eback((t - at) / 0.5);
    const j = dis > 0 ? (hash(Math.floor(t * 30) + o) - 0.5) * 16 * dis : 0;
    physObj(o, OX[o] + j, OY + (1 - clamp(p)) * 60, clamp(p * 2) * (1 - dis));
  });
  // dissolve into particles that re-form as access
  if (t > T.acc) additive(() => {
    for (const q of T.parts) {
      const p = (t - T.acc - q.d) / 1.0; if (p <= 0 || p >= 1.3) continue;
      const e = eio(Math.min(1, p)), mx = (q.sx + q.ex) / 2 + (q.c - 0.5) * 200, my = Math.min(q.sy, q.ey) - 260;
      const x = (1 - e) ** 2 * q.sx + 2 * (1 - e) * e * mx + e * e * q.ex, y = (1 - e) ** 2 * q.sy + 2 * (1 - e) * e * my + e * e * q.ey;
      const col = q.c < 0.33 ? COL.cyan : q.c < 0.66 ? COL.violet : COL.white;
      glow(x, y, 9, col, 0.9 * (1 - clamp((p - 0.8) / 0.5)));
    }
  });
  const ca = eo((t - T.acc - 0.75) / 0.5), dim = 1 - 0.55 * eio((t - T.mean) / 0.6) * (1 - eio((t - T.chg) / 0.5));
  OX.forEach((x, o) => {
    let ga = 0;
    if (o === 0) ga = clamp((t - T.mvAcc) / 0.3) * (1 - clamp((t - T.sw) / 0.4));
    if (o === 2) ga = clamp((t - T.rtu) / 0.3) * (1 - clamp((t - T.mean) / 0.4));
    accessCard(o, x, OY + (1 - ca) * 40, ca * dim, t, ga + 0.4 * Math.max(0, Math.sin((t - T.chg) * 3)) * clamp((t - T.chg) / 0.2) * (1 - clamp((t - T.chg - 1.2) / 0.5)));
    ripple(x, OY, t, T.chg + o * 0.1, [COL.cyan, COL.violet, COL.green][o], 80, 240);
  });
  // the media panel: a movie you access, software you get the right to use
  const pa = eo((t - T.mv) / 0.5) * (1 - eio((t - T.mean + 0.2) / 0.5));
  if (pa > 0) {
    const px = CX, py = 1060, pw = 760, ph = 300, sw = eio((t - T.sw) / 0.5);
    glass(px - pw / 2, py - ph / 2, pw, ph, 30, pa, { edge: mix(COL.cyan, COL.green, sw), fill: 0.8, lw: 3 });
    // movie
    const ma = pa * (1 - sw);
    if (ma > 0) {
      ctx.save(); ctx.globalAlpha = ma; ctx.fillStyle = rgba(COL.white, 0.12);
      for (let i = 0; i < 10; i++) { rr(px - pw / 2 + 26 + i * 72, py - ph / 2 + 16, 40, 18, 4); ctx.fill(); rr(px - pw / 2 + 26 + i * 72, py + ph / 2 - 34, 40, 18, 4); ctx.fill(); }
      ctx.restore();
      const on = clamp((t - T.mvAcc) / 0.3);
      additive(() => glow(px, py - 10, 130, COL.cyan, 0.6 * on * ma));
      ic('play', px, py - 10, 130, mix(COL.dim, '#FFFFFF', on), ma, 5);
      const pr = clamp((t - T.mvAcc) / 4);
      rr(px - 300, py + 100, 600, 8, 4); ctx.save(); ctx.globalAlpha = ma; ctx.fillStyle = rgba(COL.white, 0.2); ctx.fill(); rr(px - 300, py + 100, 600 * pr, 8, 4); ctx.fillStyle = COL.cyan; ctx.fill(); ctx.restore();
      const da = clamp((t - T.mvOwn) / 0.3) * ma;
      ic('disc', px + 280, py - 10, 90, COL.dim, da, 5);
      if (da > 0) line(px + 245, py + 25, px + 315, py - 45, COL.red, 7, da);
      if (on > 0) { const bp = eio((t - T.mvAcc) / 0.5); beam(OX[0], OY + 160, lerp(OX[0], px - 200, bp), lerp(OY + 160, py - ph / 2, bp), COL.cyan, ma * on, 3); }
    }
    // software
    if (sw > 0) {
      ic('window', px - 120, py, 170, '#FFFFFF', pa * sw, 5);
      const kr = eback((t - T.rtu) / 0.6);
      ctx.save(); ctx.translate(px + 160, py); ctx.rotate(-0.6 * (1 - clamp(kr))); ic('key', 0, 0, 170, clamp((t - T.rtu) / 0.3) > 0 ? COL.green : COL.dim, pa * sw, 7); ctx.restore();
      const on = clamp((t - T.rtu) / 0.3);
      if (on > 0) { const bp = eio((t - T.rtu) / 0.5); beam(OX[2], OY + 160, lerp(OX[2], px + 160, bp), lerp(OY + 160, py - ph / 2, bp), COL.green, pa * on, 3); }
    }
  }
};

// ---------- 7. the future: a city where everything says SUBSCRIBE ----------
const CITY = {};
const ITEMS = ['car', 'house', 'brief', 'health', 'cap'];
function setupFuture() {
  T.f0 = LS(37); T.items = [WT(38, 'car'), WT(39, 'home'), WT(39, 'workspace'), WT(39, 'healthcare'), WT(39, 'education')];
  T.every = WT(40, 'everything'); T.q0 = LS(41); T.what = WT(42, 'what'); T.qh = LS(43);
  const R = rng(77); CITY.b = [];
  for (let k = 0; k < 26; k++) for (const side of [-1, 1]) CITY.b.push({ x: side * (360 + R() * 280), z: k * 320 + R() * 140, w: 170 + R() * 170, d: 170 + R() * 170, h: 420 + R() * 1400, side, seed: R() * 1000, tag: R() });
  CITY.L = 26 * 320;
  cue('rise', T.f0 - 0.3, 0.8); T.items.forEach(x => cue('pop', x - 0.05, 1.1));
  cue('swell', T.every - 0.3, 1); for (let k = 0; k < 10; k++) cue('blip', T.every + 0.1 + k * 0.11, 0.5);
  cue('drop', T.q0, 0.6); cue('boom', T.what - 0.05, 0.7);
}
function holo(x, y, s, name, a, t, lit = 0) {
  if (a <= 0.003) return;
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  glass(-200, -200, 400, 400, 36, a, { edge: COL.cyan, fill: 0.55, lw: 3, glowA: 0.5 + lit });
  additive(() => soft(0, -50, 220, COL.cyan, 0.25 * a));
  ic(name, 0, -55, 190, '#FFFFFF', a, 5);
  pill(0, 115, 'SUBSCRIBE', COL.cyan, a, { size: 32, h: 78, solid: 0.35 + 0.3 * lit, glowA: lit });
  ctx.restore();
}
SCENE.future = t => {
  const t0 = SCN[6].t0, camZ = (t - t0) * 300, dimC = 1 - 0.65 * eio((t - T.q0) / 0.8);
  const ca = clamp((t - t0 + 0.3) / 0.8) * dimC;
  const P = cam({ yaw: 0.05 * Math.sin(t * 0.25), pitch: 0.06, dist: 0, f: 820, cy: 840 });
  const GY = 430, lit = eio((t - T.every) / 0.8);
  // ground grid
  additive(() => {
    ctx.lineWidth = 2;
    for (let gx = -1600; gx <= 1600; gx += 200) {
      const a = P(gx, GY, 60), b = P(gx, GY, CITY.L); if (!a || !b) continue;
      ctx.globalAlpha = 0.22 * ca; ctx.strokeStyle = Math.abs(gx) < 250 ? COL.violet : COL.blue; ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }
    for (let k = 0; k < 26; k++) {
      const z = ((k * 320 - camZ) % CITY.L + CITY.L) % CITY.L + 60;
      const a = P(-1600, GY, z), b = P(1600, GY, z); if (!a || !b) continue;
      ctx.globalAlpha = 0.18 * ca * clamp(1 - z / CITY.L); ctx.strokeStyle = COL.blue; ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
    }
  });
  // buildings, far to near
  const bs = CITY.b.map(b => ({ b, z: ((b.z - camZ) % CITY.L + CITY.L) % CITY.L + 80 })).sort((p, q) => q.z - p.z);
  for (const { b, z } of bs) {
    const fa = ca * clamp(1 - z / (CITY.L * 0.95)) * clamp((z - 80) / 260);
    if (fa <= 0.01) continue;
    const zf = z - b.d / 2, zb = z + b.d / 2, x0 = b.x - b.w / 2, x1 = b.x + b.w / 2, yt = GY - b.h;
    const inner = b.side < 0 ? x1 : x0;
    const f = [P(x0, GY, zf), P(x1, GY, zf), P(x1, yt, zf), P(x0, yt, zf)], sd = [P(inner, GY, zf), P(inner, GY, zb), P(inner, yt, zb), P(inner, yt, zf)];
    if (f.some(q => !q) || sd.some(q => !q)) continue;
    const quad = (q, fill) => { ctx.beginPath(); ctx.moveTo(q[0].x, q[0].y); for (let i = 1; i < 4; i++) ctx.lineTo(q[i].x, q[i].y); ctx.closePath(); ctx.fillStyle = fill; ctx.fill(); };
    ctx.globalAlpha = fa; quad(sd, '#060A18'); quad(f, '#081028');
    additive(() => {
      ctx.globalAlpha = 0.55 * fa; ctx.lineWidth = 2; ctx.strokeStyle = b.side < 0 ? COL.cyan : COL.violet;
      ctx.beginPath(); ctx.moveTo(f[0].x, f[0].y); [1, 2, 3].forEach(i => ctx.lineTo(f[i].x, f[i].y)); ctx.closePath(); ctx.moveTo(sd[1].x, sd[1].y); ctx.lineTo(sd[2].x, sd[2].y); ctx.lineTo(sd[3].x, sd[3].y); ctx.stroke();
      // windows on the front
      if (z < 4200) {
        const rows = Math.floor(b.h / 80), cols = Math.max(2, Math.floor(b.w / 55));
        for (let r = 1; r < rows; r++) for (let c = 0; c < cols; c++) {
          const hsh = hash(b.seed + r * 13 + c * 7);
          const on = hsh > 0.62 || (lit > 0 && hsh > 0.62 - 0.35 * lit);
          if (!on) continue;
          const q = P(x0 + (c + 0.5) * b.w / cols, GY - r * 80, zf); if (!q) continue;
          ctx.globalAlpha = fa * (hsh > 0.62 ? 0.6 : 0.7 * lit); ctx.fillStyle = hsh > 0.85 ? COL.amber : COL.cyan;
          ctx.fillRect(q.x - 10 * q.s, q.y - 7 * q.s, 20 * q.s, 14 * q.s);
        }
      }
    });
    // SUBSCRIBE on every building
    if (lit > 0 && z < 3000) {
      const q = P(b.x, GY - b.h * (0.55 + 0.3 * b.tag), zf);
      const ta = fa * clamp((lit * 1.6) - b.tag * 0.6);
      if (q && q.s > 0.18 && ta > 0) { ctx.save(); ctx.translate(q.x, q.y); ctx.scale(q.s * 1.6, q.s * 1.6); pill(0, 0, 'SUBSCRIBE', COL.cyan, ta, { size: 26, h: 60, solid: 0.45, glowA: 0.6 }); ctx.restore(); }
    }
  }
  // the things we'd subscribe to
  const fade = 1 - eio((t - T.q0) / 0.6);
  T.items.forEach((at, i) => {
    const p = (t - at) / 0.5; if (p <= 0) return;
    const nxt = i < 4 ? T.items[i + 1] : T.every, m = eio((t - nxt + 0.1) / 0.6);
    const x = lerp(CX, 140 + i * 200, m), y = lerp(700, 250, m), s = lerp(eback(Math.min(1, p)), 0.42, m);
    holo(x, y, s, ITEMS[i], clamp(p * 3) * fade, t, lit);
  });
  reveal('‘WHAT DO YOU OWN?’', CX, 720, F.B(84), t, T.what - 0.05, { t1: T.qh + 0.3, fill: HERO(), ls: -1, out: 0.8 });
};

// ---------- 8. the final reveal ----------
function setupReveal() {
  T.r0 = LE(43) + 0.1; T.fin = LE(46) + 0.45; T.hold = T.fin + 5.2; T.cta = T.hold + 1.0; END = T.cta + 2.6;
  const n = 'WHAT DO YOU ACTUALLY OWN?'.length;
  for (let k = 0; k < n; k++) if ('WHAT DO YOU ACTUALLY OWN?'[k] !== ' ') cue('type', T.r0 + 0.3 + k * 0.045, 1);
  cue('rise', T.fin - 1.2, 0.6); cue('final', T.fin + 1.0, 0.9); cue('tag', T.cta, 0.8); cue('pop', T.cta - 0.5, 0.7);
}
SCENE.reveal = t => {
  const t0 = SCN[7].t0, a = clamp((t - t0) / 1.0);
  ctx.globalAlpha = a; ctx.fillStyle = '#010205'; ctx.fillRect(0, 0, W, H);
  const scrA = a * (1 - eio((t - T.fin + 0.2) / 0.8));
  const push = 1 + 0.04 * clamp((t - t0) / 12);
  ctx.save(); ctx.translate(CX, 900); ctx.scale(push, push); ctx.translate(-CX, -900);
  // a single light from the screen
  additive(() => { soft(CX, 560, 760, COL.cyan, 0.16 * scrA); soft(CX, 1250, 600, COL.blue, 0.10 * a); });
  // floor
  ctx.save(); ctx.globalAlpha = a * 0.6; ctx.fillStyle = grad(0, 1240, 0, 1600, [[0, 'rgba(20,40,80,0.5)'], [1, 'rgba(0,0,0,0)']]); ctx.beginPath(); ctx.ellipse(CX, 1300, 520, 90, 0, 0, 7); ctx.fill(); ctx.restore();
  // the screen that asks
  if (scrA > 0) {
    glass(CX - 410, 370, 820, 380, 26, scrA, { edge: COL.cyan, fill: 0.9, lw: 3, glowA: 0.8 });
    const s = 'WHAT DO YOU ACTUALLY OWN?', n = Math.floor(clamp((t - T.r0 - 0.3) / (s.length * 0.045)) * s.length);
    const l1 = s.slice(0, Math.min(n, 12)), l2 = n > 12 ? s.slice(12, n) : '';
    txt(l1, CX, 535, F.B(76), { color: '#FFFFFF', alpha: scrA });
    txt(l2, CX, 630, F.B(76), { color: COL.cyan, alpha: scrA });
    const blink = Math.floor(t * 2.2) % 2 === 0 && t > T.r0;
    if (blink) { const row = n > 12 ? l2 : l1, w = mw(row, F.B(76)); ctx.save(); ctx.globalAlpha = scrA; ctx.fillStyle = COL.cyan; ctx.fillRect(CX + w / 2 + 8, (n > 12 ? 630 : 535) - 60, 8, 70); ctx.restore(); }
  }
  // the one human, sitting alone
  backView(CX, 1150, 0.82, a, COL.cyan, 0, 0.4 + 0.6 * scrA);
  ctx.restore();
  // the age of ownership is becoming the age of access
  const out = T.hold;
  reveal('THE AGE OF OWNERSHIP', CX, 380, F.B(76), t, T.fin, { t1: out, out: 1.0, fill: SEP.old, ls: -1 });
  reveal('IS BECOMING', CX, 480, F.M(58), t, T.fin + 0.55, { t1: out, out: 1.0, color: COL.dim, ls: 2 });
  reveal('THE AGE OF ACCESS.', CX, 600, F.B(92), t, T.fin + 1.0, { t1: out, out: 1.0, fill: HERO(), ls: -1 });
  reveal('BUY LESS.  ACCESS MORE.', CX, 720, F.mono(34), t, T.fin + 2.0, { t1: out, out: 1.0, color: COL.cyan, ls: 6, stagger: 0.015 });
};

// ---------- orchestration ----------
function init(words, amp, fps) {
  WORDS = words; LINES = [];
  words.forEach(w => { if (!LINES[w.l]) LINES[w.l] = { s: w.s, e: w.e, words: [], sc: w.sc }; LINES[w.l].e = w.e; LINES[w.l].words.push(w); });
  buildCaptions(words);
  const first = {}, last = {};
  LINES.forEach(L => { if (first[L.sc] === undefined) first[L.sc] = L.s; last[L.sc] = L.e; });
  SCN = ORDER.map((id, i) => {
    const b0 = i ? (last[ORDER[i - 1]] + first[id]) / 2 : 0, b1 = i < ORDER.length - 1 ? (last[id] + first[ORDER[i + 1]]) / 2 : 1e9;
    return { id, t0: b0, t1: b1 };
  });
  setupHook(); setupEveryday(); setupWhy(); setupPsych(); setupHidden(); setupOwning(); setupFuture(); setupReveal();
  SCN[7].t0 = LE(43) + 0.05; SCN[6].t1 = SCN[7].t0; SCN[7].t1 = END + 1;
  SCN.forEach((s, i) => { if (i && i < 7) cue('whoosh', s.t0, 0.7); });
  T.nahi = [WT(24, 'nahi'), WT(32, 'nahi')]; T.dEnd = -100;
  CAP_HIDE = () => 0;
  rkSetup(amp, fps);
  return { end: END, scenes: SCN, sfx: SFX, T };
}
const LAYER = document.createElement('canvas'); LAYER.width = W; LAYER.height = H; const lctx = LAYER.getContext('2d');
function render(t) {
  ctx = MAIN;
  background(t, { neb: t > T.hold ? 1 - clamp((t - T.hold) / 1.2) : 1, dust: t > T.hold ? 1 - clamp((t - T.hold) / 1.2) : 1 });
  for (const s of SCN) {
    const fi = 0.55, a = clamp((t - (s.t0 - fi / 2)) / fi) * clamp(((s.t1 + fi / 2) - t) / fi);
    if (a <= 0) continue;
    const ein = 1 - clamp((t - (s.t0 - fi / 2)) / (fi * 1.6)), eout = 1 - clamp(((s.t1 + fi / 2) - t) / (fi * 1.6));
    const sc = 1 - 0.035 * ein + 0.05 * ei(eout);
    if (a >= 1 && Math.abs(sc - 1) < 1e-4) { ctx = MAIN; ctx.save(); SCENE[s.id](t); ctx.restore(); continue; }
    lctx.setTransform(1, 0, 0, 1, 0, 0); lctx.globalAlpha = 1; lctx.globalCompositeOperation = 'source-over'; lctx.clearRect(0, 0, W, H);
    ctx = lctx; ctx.save(); ctx.translate(CX, CY); ctx.scale(sc, sc); ctx.translate(-CX, -CY); SCENE[s.id](t); ctx.restore();
    ctx = MAIN; ctx.save(); ctx.globalAlpha = a; ctx.drawImage(LAYER, 0, 0); ctx.restore();
  }
  ctx = MAIN;
  post(t, { fade: t > T.hold ? 1 - clamp((t - T.hold) / 1.0) : 1 });
  if (t > T.hold) { ctx.save(); ctx.globalAlpha = clamp((t - T.hold) / 1.0); ctx.fillStyle = grad(0, 0, 0, H, [[0, '#050A1C'], [1, '#02040A']]); ctx.fillRect(0, 0, W, H); ctx.restore();
    additive(() => { soft(CX, 700, 700, COL.blue, 0.22 * clamp((t - T.hold) / 1.0)); soft(CX, 1300, 600, COL.violet, 0.12 * clamp((t - T.hold) / 1.0)); }); }
  cartoon(t);
  if (t > T.cta - 0.6) {
    const a = eo((t - (T.cta - 0.4)) / 0.6) * (1 - clamp((t - (END - 0.5)) / 0.45));
    reveal('@roheit.ai', CX, 640, F.B(92), t, T.cta - 0.4, { fill: HERO(), alpha: a, t1: 1e9 });
  }
  captions(t);
  if (t > END - 0.5) { ctx.save(); ctx.globalAlpha = clamp((t - (END - 0.5)) / 0.45); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); ctx.restore(); }
}
