// NIGHT SHIFT S2 Ep 6 — the exam hall (no-voice episode). Palette: amber-cream walls, red-oxide floor, green blackboard with a
// saffron "BOARD EXAMINATION" banner, orange-brown benches, white school shirts, tube lights + warm bulbs; lights-out = blue
// window light only. World: one-point perspective from the back of the hall toward the blackboard. P(x, y, z): x metres right
// of the centre line, y metres DOWN from eye height (floor +1.6, ceiling -1.6), z metres ahead. 5 columns x 8 rows of benches;
// seat 13 = centre column, 2nd row (z = ROW13).
const D = require('./draw');
const L = require('./look4');
const Wd = require('./sets_wedding');
const { clamp, lerp, E, hash } = D;
const { mix, rgba, dust } = L;

const F = 1500, VPY = 760, FL = 1.6, CE = -1.6, LW = -4.3, RW = 4.3, ZMAX = 15;
const P = (x, y, z) => [540 + (x * F) / z, VPY + (y * F) / z];
const S = z => F / z;
const NIGHT = '#0a1830';
const COLS = [-3.0, -1.5, 0, 1.5, 3.0];
const ROWS = [2.5, 3.8, 5.1, 6.4, 7.7, 9.0, 10.3, 11.6];
const ROW13 = 3.8, COL13 = 0;
const H = h => FL - h;                                         // height above floor (m) -> y
const dk = (c, lt) => (lt >= 1 ? c : mix(c, NIGHT, (1 - lt) * 0.86));
function quad(ctx, a, b, c, d, col) { ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...b); ctx.lineTo(...c); ctx.lineTo(...d); ctx.closePath(); ctx.fill(); }
function limb(ctx, pts, w0, w1, col) {
  ctx.strokeStyle = col; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (let i = 0; i < pts.length - 1; i++) { ctx.lineWidth = lerp(w0, w1, i / Math.max(1, pts.length - 2)); ctx.beginPath(); ctx.moveTo(...pts[i]); ctx.lineTo(...pts[i + 1]); ctx.stroke(); }
}

// ---------------------------------------------------------------- one bench: desk (far) + seat plank (near)
function bench(ctx, x, z, lt, o = {}) {
  const wd = dk('#c0682c', lt), wdE = dk('#8a4318', lt), wdD = dk('#5a2a10', lt);
  // legs
  ctx.strokeStyle = wdD; ctx.lineWidth = Math.max(1, S(z) * 0.05);
  for (const s of [-0.42, 0.42]) { ctx.beginPath(); ctx.moveTo(...P(x + s, H(0.75), z + 0.5)); ctx.lineTo(...P(x + s, H(0), z + 0.5)); ctx.stroke(); }
  // desk top + its near edge
  quad(ctx, P(x - 0.48, H(0.75), z + 0.12), P(x + 0.48, H(0.75), z + 0.12), P(x + 0.48, H(0.75), z + 0.6), P(x - 0.48, H(0.75), z + 0.6), wd);
  quad(ctx, P(x - 0.48, H(0.75), z + 0.12), P(x + 0.48, H(0.75), z + 0.12), P(x + 0.48, H(0.70), z + 0.12), P(x - 0.48, H(0.70), z + 0.12), wdE);
  // answer sheet on the desk
  if (o.sheet !== false) quad(ctx, P(x + 0.05, H(0.751), z + 0.2), P(x + 0.32, H(0.751), z + 0.2), P(x + 0.3, H(0.751), z + 0.52), P(x + 0.03, H(0.751), z + 0.52), dk('#f6f2e6', lt));
  // seat plank + legs
  quad(ctx, P(x - 0.5, H(0.45), z - 0.1), P(x + 0.5, H(0.45), z - 0.1), P(x + 0.5, H(0.45), z + 0.05), P(x - 0.5, H(0.45), z + 0.05), wd);
  quad(ctx, P(x - 0.5, H(0.45), z - 0.1), P(x + 0.5, H(0.45), z - 0.1), P(x + 0.5, H(0.4), z - 0.1), P(x - 0.5, H(0.4), z - 0.1), wdE);
  ctx.strokeStyle = wdD; for (const s of [-0.44, 0.44]) { ctx.beginPath(); ctx.moveTo(...P(x + s, H(0.4), z - 0.09)); ctx.lineTo(...P(x + s, H(0), z - 0.09)); ctx.stroke(); }
  // roll-number plate on the seat edge
  if (o.num) { const u = S(z - 0.1), [nx, ny] = P(x + 0.3, H(0.425), z - 0.1); ctx.fillStyle = dk('#f6f1e2', lt); ctx.fillRect(nx - u * 0.11, ny - u * 0.035, u * 0.22, u * 0.07); ctx.fillStyle = dk('#a01020', lt); ctx.font = `${Math.max(6, Math.round(u * 0.06))}px Serif4`; ctx.textAlign = 'center'; ctx.fillText(o.num, nx, ny + u * 0.022); }
}

// a normal student from behind, head bowed over the sheet. o.you = you (dark shirt) at seat 13 after the twist
function student(ctx, x, z, t, lt, seed, o = {}) {
  const u = S(z), [hx, hy] = P(x, H(0.47), z), [, sy] = P(x, H(1.0), z), wr = Math.sin(t * 7 + seed * 3) * 0.012;
  const shirt = o.you ? dk('#2a2a34', lt) : dk(hash(seed) > 0.85 ? '#dfe8f4' : '#f4f1ea', lt), shade = o.you ? dk('#18181e', lt) : dk('#c9c3b4', lt);
  const lean = (hash(seed * 2.3) - 0.5) * 0.05;
  ctx.save(); ctx.translate(hx, hy); ctx.rotate(lean); ctx.translate(-hx, -hy);
  // torso: hips -> rounded shoulders, elbows out on the desk
  ctx.fillStyle = shirt; ctx.beginPath();
  ctx.moveTo(hx - u * 0.18, hy); ctx.quadraticCurveTo(hx - u * 0.24, lerp(hy, sy, 0.6), hx - u * 0.2, sy);
  ctx.quadraticCurveTo(hx, sy - u * 0.08, hx + u * 0.2, sy); ctx.quadraticCurveTo(hx + u * 0.24, lerp(hy, sy, 0.6), hx + u * 0.18, hy); ctx.closePath(); ctx.fill();
  ctx.fillStyle = o.you ? dk('#141418', lt) : dk('#3a4058', lt); ctx.beginPath(); ctx.ellipse(hx, hy + u * 0.02, u * 0.2, u * 0.07, 0, 0, 7); ctx.fill();
  ctx.fillStyle = shade; ctx.fillRect(hx - u * 0.01, sy + u * 0.02, u * 0.02, hy - sy - u * 0.04);
  for (const s of [-1, 1]) { ctx.fillStyle = shirt; ctx.beginPath(); ctx.ellipse(hx + s * (u * 0.27 + (s > 0 ? wr * u : 0)), lerp(hy, sy, 0.62), u * 0.07, u * 0.13, s * 0.4, 0, 7); ctx.fill(); }
  // bowed head: only the crown shows above the shoulders
  ctx.fillStyle = dk(o.you ? '#0b0706' : '#141016', lt); ctx.beginPath(); ctx.ellipse(hx + u * 0.01, sy - u * 0.02, u * 0.1, u * 0.095, 0, 0, 7); ctx.fill();
  ctx.fillStyle = rgba('#ffffff', 0.12 * lt); ctx.beginPath(); ctx.ellipse(hx - u * 0.02, sy - u * 0.08, u * 0.05, u * 0.02, 0, 0, 7); ctx.fill();
  ctx.restore();
}

// ---------------------------------------------------------------- HIM at seat 13, from behind
// o.rise 0..1: from folded over the bench (back hump far above every other student) to standing, pressed under the ceiling
function boy(ctx, t, o = {}) {
  const lt = o.light ?? 1, z = o.z ?? ROW13, x = o.x ?? COL13, u = S(z), r = E.inOut(clamp(o.rise || 0));
  const breathe = Math.sin(t * 1.6) * 0.02 * (1 - r);
  const hipH = lerp(0.47, 1.35, r), shH = lerp(2.4, 3.0, r) + breathe, kneeH = lerp(1.45, 0.7, r);
  const [hx, hy] = P(x, H(hipH), z), [, sy] = P(x, H(shH), z), [, ky] = P(x, H(kneeH), z), [, fy] = P(x, H(0), z);
  const shirt = dk('#f4f1ea', lt), shade = dk('#b5ad9c', lt), trou = dk('#4a5068', lt), skin = dk('#b9ad9e', lt);
  const rim = rgba(lt > 0.5 ? '#ffd796' : '#86b4ff', 0.6);
  const hw = u * 0.2, sw = u * 0.44;                       // half-width at the hips and at the shoulders
  // legs: knees splayed wide and jutting above the desk like a folded insect (seated), straight when standing
  for (const s of [-1, 1]) {
    const kx = hx + s * u * lerp(0.72, 0.2, r);
    limb(ctx, [[hx + s * u * 0.12, hy], [kx, ky], [hx + s * u * lerp(0.5, 0.18, r), fy - u * 0.05]], u * 0.15, u * 0.11, trou);
    ctx.fillStyle = dk('#141216', lt); ctx.beginPath(); ctx.ellipse(hx + s * u * lerp(0.5, 0.18, r), fy - u * 0.03, u * 0.1, u * 0.045, 0, 0, 7); ctx.fill();
    if (r < 0.5) { ctx.fillStyle = rgba('#ffffff', 0.18 * lt); ctx.beginPath(); ctx.ellipse(kx - s * u * 0.02, ky - u * 0.03, u * 0.06, u * 0.035, 0, 0, 7); ctx.fill(); }
  }
  // the long arms: from the shoulder points, elbows wide, forearms down to the desk
  for (const s of [-1, 1]) {
    const ex = hx + s * u * lerp(0.66, 0.5, r), ey = lerp(sy, hy, 0.5), wx = hx + s * u * lerp(0.34, 0.4, r), wy = lerp(sy, hy, lerp(1.0, 1.1, r));
    limb(ctx, [[hx + s * sw * 0.92, sy + u * 0.06], [ex + (s > 0 ? Math.sin(t * 8) * u * 0.015 * (1 - r) : 0), ey], [wx, wy]], u * 0.14, u * 0.1, shirt);
    ctx.strokeStyle = shade; ctx.lineWidth = Math.max(1, u * 0.012); ctx.beginPath(); ctx.moveTo(hx + s * sw * 0.92, sy + u * 0.2); ctx.lineTo(ex, ey); ctx.stroke();
    if (r > 0.3) { ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(wx, wy + u * 0.12, u * 0.06, u * 0.14, 0, 0, 7); ctx.fill(); }
  }
  // the back: a V of white shirt from narrow hips to wide hunched shoulders, shaded on the left
  const g = ctx.createLinearGradient(hx - sw, 0, hx + sw, 0); g.addColorStop(0, dk('#c9c2b2', lt)); g.addColorStop(0.55, shirt); g.addColorStop(1, dk('#fffdf6', lt));
  ctx.fillStyle = g; ctx.beginPath();
  ctx.moveTo(hx - hw, hy - u * 0.12); ctx.bezierCurveTo(hx - hw * 1.3, lerp(hy, sy, 0.45), hx - sw * 0.95, lerp(hy, sy, 0.8), hx - sw, sy + u * 0.12);
  ctx.quadraticCurveTo(hx - sw * 0.98, sy - u * 0.02, hx - sw * 0.6, sy - u * 0.04); ctx.quadraticCurveTo(hx, sy - u * 0.09, hx + sw * 0.6, sy - u * 0.04);
  ctx.quadraticCurveTo(hx + sw * 0.98, sy - u * 0.02, hx + sw, sy + u * 0.12); ctx.bezierCurveTo(hx + sw * 0.95, lerp(hy, sy, 0.8), hx + hw * 1.3, lerp(hy, sy, 0.45), hx + hw, hy - u * 0.12);
  ctx.closePath(); ctx.fill();
  // band of grey skin where the too-small shirt rides up, spine knobs, trousers waist
  ctx.fillStyle = skin; ctx.fillRect(hx - hw, hy - u * 0.12, hw * 2, u * 0.12);
  ctx.fillStyle = dk('#857a6c', lt); for (let k = 0; k < 2; k++) { ctx.beginPath(); ctx.ellipse(hx, hy - u * (0.03 + k * 0.055), u * 0.022, u * 0.016, 0, 0, 7); ctx.fill(); }
  ctx.fillStyle = trou; ctx.fillRect(hx - hw * 1.05, hy, hw * 2.1, u * 0.1);
  // spine + shoulder blades through the shirt, creases
  ctx.strokeStyle = shade; ctx.lineWidth = Math.max(1.5, u * 0.018); ctx.beginPath(); ctx.moveTo(hx, hy - u * 0.14); ctx.quadraticCurveTo(hx + u * 0.02, lerp(hy, sy, 0.5), hx, sy + u * 0.1); ctx.stroke();
  for (let k = 0; k < 8; k++) { const yy = lerp(hy - u * 0.2, sy + u * 0.14, k / 7); ctx.fillStyle = shade; ctx.beginPath(); ctx.ellipse(hx + u * 0.01, yy, u * 0.024, u * 0.011, 0, 0, 7); ctx.fill(); }
  for (const s of [-1, 1]) { ctx.lineWidth = Math.max(1.5, u * 0.016); ctx.beginPath(); ctx.moveTo(hx + s * u * 0.08, sy + u * 0.16); ctx.quadraticCurveTo(hx + s * u * 0.3, sy + u * 0.18, hx + s * u * 0.22, sy + u * 0.5); ctx.stroke(); }
  ctx.strokeStyle = rgba('#8a8474', 0.45 * (0.5 + 0.5 * lt)); ctx.lineWidth = Math.max(1, u * 0.01);
  for (let k = 0; k < 4; k++) { const yy = lerp(hy, sy, 0.25 + k * 0.13); ctx.beginPath(); ctx.moveTo(hx - u * 0.3, yy); ctx.quadraticCurveTo(hx - u * 0.18, yy - u * 0.04, hx - u * 0.06, yy + u * 0.03); ctx.stroke(); }
  ctx.strokeStyle = rim; ctx.lineWidth = Math.max(1.5, u * 0.014); ctx.beginPath(); ctx.moveTo(hx + sw, sy + u * 0.12); ctx.bezierCurveTo(hx + sw * 0.95, lerp(hy, sy, 0.8), hx + hw * 1.3, lerp(hy, sy, 0.45), hx + hw, hy - u * 0.12); ctx.stroke();
  // collar + the crown of his bowed head just above the shoulder line (like every other student's, only up there)
  const hd = lerp(0.03, 0.2, r);
  ctx.fillStyle = dk('#0e0c10', lt); ctx.beginPath(); ctx.ellipse(hx, sy - u * 0.02 + u * hd, u * 0.15, u * 0.13, 0, 0, 7); ctx.fill();
  ctx.fillStyle = rgba('#ffffff', 0.14 * lt); ctx.beginPath(); ctx.ellipse(hx - u * 0.04, sy - u * 0.09 + u * hd, u * 0.07, u * 0.025, 0, 0, 7); ctx.fill();
  ctx.fillStyle = shirt; ctx.beginPath(); ctx.moveTo(hx - u * 0.16, sy + u * 0.03); ctx.quadraticCurveTo(hx, sy + u * 0.1, hx + u * 0.16, sy + u * 0.03); ctx.lineTo(hx + u * 0.14, sy + u * 0.09); ctx.quadraticCurveTo(hx, sy + u * 0.15, hx - u * 0.14, sy + u * 0.09); ctx.closePath(); ctx.fill();
}

// HIM standing, front view, bent under the ceiling, head hanging in front of his chest with a blank face.
// o.badge: wears your invigilator badge (red lanyard); o.walk phase
function boyFront(ctx, t, o = {}) {
  const lt = o.light ?? 1, z = o.z ?? 4, u = S(z), x = o.x ?? 0;
  const [fx, fy] = P(x, FL, z), [, cy] = P(x, CE, z), wk = o.walk === undefined ? 0 : Math.sin(o.walk);
  const hip = fy - u * 1.35, sh = cy + u * 0.12;
  const shirt = dk('#f4f1ea', lt), shade = dk('#c2bbab', lt), trou = dk('#5a6070', lt), skin = dk('#c4b8aa', lt);
  ctx.save(); ctx.translate(fx, 0);
  for (const s of [-1, 1]) {
    limb(ctx, [[s * u * 0.11, hip], [s * u * 0.13 + wk * s * u * 0.05, lerp(hip, fy, 0.5)], [s * u * 0.12 + wk * s * u * 0.08, fy - u * 0.05]], u * 0.15, u * 0.11, trou);
    ctx.fillStyle = dk('#141216', lt); ctx.beginPath(); ctx.ellipse(s * u * 0.12 + wk * s * u * 0.08, fy - u * 0.02, u * 0.1, u * 0.045, 0, 0, 7); ctx.fill();
  }
  // torso, shirt too short: grey skin band at the belt
  ctx.fillStyle = shirt; ctx.beginPath(); ctx.moveTo(-u * 0.2, hip - u * 0.1); ctx.quadraticCurveTo(-u * 0.28, lerp(hip, sh, 0.5), -u * 0.36, sh);
  ctx.quadraticCurveTo(0, sh - u * 0.14, u * 0.36, sh); ctx.quadraticCurveTo(u * 0.28, lerp(hip, sh, 0.5), u * 0.2, hip - u * 0.1); ctx.closePath(); ctx.fill();
  ctx.fillStyle = skin; ctx.fillRect(-u * 0.2, hip - u * 0.1, u * 0.4, u * 0.08); ctx.fillStyle = trou; ctx.fillRect(-u * 0.2, hip - u * 0.03, u * 0.4, u * 0.08);
  ctx.strokeStyle = shade; ctx.lineWidth = Math.max(1, u * 0.012); ctx.beginPath(); ctx.moveTo(0, sh + u * 0.1); ctx.lineTo(0, hip - u * 0.12); ctx.stroke();
  for (let k = 0; k < 5; k++) { ctx.fillStyle = shade; ctx.beginPath(); ctx.arc(0, lerp(sh + u * 0.5, hip - u * 0.15, k / 4), Math.max(1, u * 0.012), 0, 7); ctx.fill(); }
  // arms to the knees
  for (const s of [-1, 1]) {
    const hx2 = s * u * 0.34, hy2 = lerp(hip, fy, 0.42) + (s > 0 ? wk : -wk) * u * 0.03;
    limb(ctx, [[s * u * 0.33, sh + u * 0.04], [s * u * 0.4, lerp(sh, hip, 0.55)], [hx2, hy2]], u * 0.1, u * 0.075, shirt);
    ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(hx2, hy2 + u * 0.1, u * 0.05, u * 0.12, 0, 0, 7); ctx.fill();
    ctx.strokeStyle = skin; ctx.lineWidth = Math.max(1, u * 0.018); ctx.lineCap = 'round'; for (let f = 0; f < 4; f++) { ctx.beginPath(); ctx.moveTo(hx2 + (f - 1.5) * u * 0.02, hy2 + u * 0.18); ctx.lineTo(hx2 + (f - 1.5) * u * 0.025, hy2 + u * 0.34); ctx.stroke(); }
  }
  // head hanging forward on a bent neck, below the shoulders: blank pale face, black hair
  const hy = sh + u * 0.42 + Math.sin(t * 1.3) * u * 0.01;
  ctx.fillStyle = skin; ctx.fillRect(-u * 0.05, sh - u * 0.02, u * 0.1, hy - sh - u * 0.1);
  ctx.fillStyle = dk('#0e0c10', lt); ctx.beginPath(); ctx.ellipse(0, hy - u * 0.06, u * 0.15, u * 0.15, 0, 0, 7); ctx.fill();
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, hy + u * 0.04, u * 0.12, u * 0.14, 0, 0, 7); ctx.fill();
  ctx.fillStyle = rgba('#000000', 0.18); ctx.beginPath(); ctx.ellipse(0, hy + u * 0.09, u * 0.08, u * 0.06, 0, 0, 7); ctx.fill();
  ctx.fillStyle = dk('#0e0c10', lt); ctx.beginPath(); ctx.ellipse(0, hy - u * 0.07, u * 0.15, u * 0.07, 0, Math.PI, 0); ctx.fill();
  // your badge on a red lanyard
  if (o.badge) {
    ctx.strokeStyle = dk('#d01a2a', lt); ctx.lineWidth = Math.max(1.5, u * 0.02); ctx.beginPath(); ctx.moveTo(-u * 0.14, sh + u * 0.02); ctx.lineTo(0, sh + u * 0.55); ctx.lineTo(u * 0.14, sh + u * 0.02); ctx.stroke();
    ctx.fillStyle = dk('#fbf7ec', lt); ctx.fillRect(-u * 0.08, sh + u * 0.55, u * 0.16, u * 0.2); ctx.fillStyle = dk('#1a3aa0', lt); ctx.fillRect(-u * 0.08, sh + u * 0.55, u * 0.16, u * 0.04);
    ctx.fillStyle = dk('#7a4a30', lt); ctx.fillRect(-u * 0.05, sh + u * 0.61, u * 0.05, u * 0.07);
  }
  ctx.restore();
}

// you: the invigilator (dark grey shirt, red lanyard + badge), o.stack = a stack of answer sheets
function inv(ctx, x, y, h, o = {}) {
  Wd.person(ctx, x, y, h, { col: '#24242c', rim: o.rim || '#ffc27a', rimSide: o.rimSide ?? 1, view: o.view || 'back', fear: o.fear || 0, look: o.look || 0, walk: o.walk ?? null, armL: o.armL ?? 0.1, armR: o.armR ?? -0.5, lean: o.lean });
  const u = h / 100; ctx.save(); ctx.translate(x, y);
  if (o.view === 'front') { ctx.strokeStyle = '#d01a2a'; ctx.lineWidth = Math.max(1, u * 1.2); ctx.beginPath(); ctx.moveTo(-4 * u, -80 * u); ctx.lineTo(0, -64 * u); ctx.lineTo(4 * u, -80 * u); ctx.stroke(); ctx.fillStyle = '#fbf7ec'; ctx.fillRect(-3 * u, -64 * u, 6 * u, 7 * u); }
  if (o.stack) { ctx.fillStyle = '#e9e3d2'; ctx.fillRect(9 * u, -58 * u, 13 * u, 4 * u + o.stack * 4 * u); ctx.fillStyle = '#f8f4ea'; ctx.fillRect(9 * u, -59 * u, 13 * u, 2 * u); }
  ctx.restore();
}

// ---------------------------------------------------------------- the hall
// o.light, o.boy {rise} | false, o.you13: you sitting at seat 13, o.you {z, x, view, walk, stack}, o.front {boyFront opts},
// o.collected: rows (from the back) whose sheets are gone, o.bell 0..1 shakes the bell
function hall(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  ctx.fillStyle = dk('#4a2a16', lt); ctx.fillRect(-800, -800, 2680, 3520);
  // far wall: blackboard, banner, clock, bell
  quad(ctx, P(LW, CE, ZMAX), P(RW, CE, ZMAX), P(RW, FL, ZMAX), P(LW, FL, ZMAX), dk('#f2c766', lt));
  quad(ctx, P(LW, H(1.0), ZMAX), P(RW, H(1.0), ZMAX), P(RW, FL, ZMAX), P(LW, FL, ZMAX), dk('#d8894a', lt));   // dado band
  const b0 = P(-2.6, H(2.45), ZMAX - 0.01), b1 = P(2.6, H(1.05), ZMAX - 0.01);
  ctx.fillStyle = dk('#7a4520', lt); ctx.fillRect(b0[0] - 8, b0[1] - 8, b1[0] - b0[0] + 16, b1[1] - b0[1] + 16);
  ctx.fillStyle = dk('#22604a', lt); ctx.fillRect(b0[0], b0[1], b1[0] - b0[0], b1[1] - b0[1]);
  ctx.fillStyle = dk('#e9f2ea', lt); ctx.textAlign = 'center'; ctx.font = `${Math.round(S(ZMAX) * 0.32)}px Serif4i`;
  ctx.fillText('Mathematics · 3 hrs', (b0[0] + b1[0]) / 2, b0[1] + S(ZMAX) * 0.55); ctx.font = `${Math.round(S(ZMAX) * 0.24)}px Serif4i`;
  ctx.fillText('Write your roll no. on every sheet', (b0[0] + b1[0]) / 2, b0[1] + S(ZMAX) * 1.0);
  const n0 = P(-2.2, H(3.0), ZMAX - 0.01), n1 = P(2.2, H(2.6), ZMAX - 0.01);
  ctx.fillStyle = dk('#d8362a', lt); ctx.fillRect(n0[0], n0[1], n1[0] - n0[0], n1[1] - n0[1]);
  ctx.fillStyle = dk('#ffe7a0', lt); ctx.font = `${Math.round(S(ZMAX) * 0.24)}px Serif4`; ctx.fillText('BOARD EXAMINATION 2026', (n0[0] + n1[0]) / 2, n1[1] - S(ZMAX) * 0.1);
  const [ckx, cky] = P(3.2, H(2.6), ZMAX - 0.01), cr = S(ZMAX) * 0.3;
  ctx.fillStyle = dk('#fbf7ec', lt); ctx.beginPath(); ctx.arc(ckx, cky, cr, 0, 7); ctx.fill(); ctx.strokeStyle = dk('#3a2a1a', lt); ctx.lineWidth = Math.max(1, cr * 0.12); ctx.stroke();
  ctx.lineWidth = Math.max(1, cr * 0.1); ctx.beginPath(); ctx.moveTo(ckx, cky); ctx.lineTo(ckx, cky - cr * 0.75); ctx.moveTo(ckx, cky); ctx.lineTo(ckx + cr * 0.5, cky - cr * 0.1); ctx.stroke();
  // ceiling + floor (red oxide)
  quad(ctx, P(LW, CE, 0.6), P(RW, CE, 0.6), P(RW, CE, ZMAX), P(LW, CE, ZMAX), dk('#f8e2b0', lt));
  const fg = ctx.createLinearGradient(0, VPY, 0, 1920); fg.addColorStop(0, dk('#b4472e', lt)); fg.addColorStop(1, dk('#8a2e1c', lt));
  quad(ctx, P(LW, FL, 0.6), P(RW, FL, 0.6), P(RW, FL, ZMAX), P(LW, FL, ZMAX), fg);
  ctx.strokeStyle = rgba('#000000', 0.14); for (let z = 1.2; z < ZMAX; z += 1.2) { ctx.lineWidth = Math.max(1, 6 / z); ctx.beginPath(); ctx.moveTo(...P(LW, FL, z)); ctx.lineTo(...P(RW, FL, z)); ctx.stroke(); }
  // side walls: left = tall windows (night outside, blue grilles), right = notice board + switchboard
  quad(ctx, P(LW, CE, 0.6), P(LW, CE, ZMAX), P(LW, FL, ZMAX), P(LW, FL, 0.6), dk('#f0bd58', lt));
  quad(ctx, P(RW, CE, 0.6), P(RW, CE, ZMAX), P(RW, FL, ZMAX), P(RW, FL, 0.6), dk('#ecb650', lt));
  for (const z0 of [2.0, 5.0, 8.0, 11.0]) {
    const win = lt > 0.5 ? '#1c3468' : '#2c5a9a';
    quad(ctx, P(LW, H(2.6), z0), P(LW, H(2.6), z0 + 1.6), P(LW, H(1.0), z0 + 1.6), P(LW, H(1.0), z0), dk(win, Math.max(lt, 0.7)));
    ctx.strokeStyle = dk('#2f7ac0', Math.max(lt, 0.6)); ctx.lineWidth = Math.max(1, 14 / z0);
    for (let k = 1; k < 5; k++) { const zz = lerp(z0, z0 + 1.6, k / 5); ctx.beginPath(); ctx.moveTo(...P(LW, H(2.6), zz)); ctx.lineTo(...P(LW, H(1.0), zz)); ctx.stroke(); }
    ctx.beginPath(); ctx.moveTo(...P(LW, H(1.8), z0)); ctx.lineTo(...P(LW, H(1.8), z0 + 1.6)); ctx.stroke();
  }
  quad(ctx, P(RW, H(2.3), 5.5), P(RW, H(2.3), 8.0), P(RW, H(1.3), 8.0), P(RW, H(1.3), 5.5), dk('#2a64c8', lt));
  for (let k = 0; k < 5; k++) { const z = 5.8 + k * 0.45; quad(ctx, P(RW, H(2.1 - (k % 2) * 0.2), z), P(RW, H(2.1 - (k % 2) * 0.2), z + 0.3), P(RW, H(1.6 - (k % 2) * 0.2), z + 0.3), P(RW, H(1.6 - (k % 2) * 0.2), z), dk(['#fbf3dc', '#ffd34a', '#ff8a5a'][k % 3], lt)); }
  // the bell on the right wall near the front
  { const bz = 3.2, [bx, by] = P(RW - 0.02, H(2.75), bz), br = S(bz) * 0.14, sh = (o.bell ? Math.sin(t * 90) * br * 0.08 * o.bell : 0);
    ctx.fillStyle = dk('#3a3a40', lt); ctx.fillRect(bx - br * 0.3, by - br * 0.2, br * 0.3, br * 0.4);
    ctx.fillStyle = dk('#e3ae3a', lt); ctx.beginPath(); ctx.arc(bx - br * 0.9 + sh, by, br, 0, 7); ctx.fill(); ctx.fillStyle = rgba('#fff3c0', 0.5 * lt); ctx.beginPath(); ctx.arc(bx - br * 1.15 + sh, by - br * 0.35, br * 0.3, 0, 7); ctx.fill(); }
  // ceiling: tube lights in two lines, warm bulbs, ceiling fans
  for (let z = ZMAX - 1.2; z > 1.0; z -= 2.6) {
    for (const lx of [-1.9, 1.9]) {
      const a = P(lx - 0.6, CE + 0.01, z), b = P(lx + 0.6, CE + 0.01, z);
      ctx.fillStyle = lt > 0.3 ? '#fffaf0' : '#22324a'; ctx.fillRect(a[0], a[1], b[0] - a[0], Math.max(3, 30 / z));
      if (lt > 0.3) D.glow(ctx, (a[0] + b[0]) / 2, a[1] + 8, 1100 / z, 'rgba(255,220,160,A)', 0.42 * lt);
    }
    for (const fxw of [-2.6, 2.6]) {
    const [cx, cyy] = P(fxw, CE + 0.35, z - 1.3), r = S(z - 1.3) * 0.55;
    ctx.strokeStyle = dk('#6a5a4a', lt); ctx.lineWidth = Math.max(1, r * 0.03); ctx.beginPath(); ctx.moveTo(cx, P(fxw, CE, z - 1.3)[1]); ctx.lineTo(cx, cyy); ctx.stroke();
    ctx.fillStyle = dk('#7a6a58', lt); const sp = t * (o.fans ?? 8) + z;
    for (let k = 0; k < 3; k++) { const an = sp + k * 2.094; ctx.beginPath(); ctx.ellipse(cx + Math.cos(an) * r * 0.5, cyy + Math.sin(an) * r * 0.12, r * 0.5, r * 0.05, 0, 0, 7); ctx.fill(); }
    ctx.beginPath(); ctx.ellipse(cx, cyy, r * 0.1, r * 0.05, 0, 0, 7); ctx.fill();
  }
  }
  // benches + students, far to near; free-standing figures (him in front view, you) go in front of the rows behind them
  const free = [];
  if (o.front) free.push({ z: o.front.z, f: () => boyFront(ctx, t, { light: lt, ...o.front }) });
  if (o.you) free.push({ z: o.you.z ?? 2.2, f: () => { const z = o.you.z ?? 2.2, [x, y] = P(o.you.x ?? 0.75, FL, z); inv(ctx, x, y, S(z) * 1.72, o.you); } });
  free.sort((a, b) => b.z - a.z);
  for (let ri = ROWS.length - 1; ri >= 0; ri--) {
    const z = ROWS[ri];
    while (free.length && free[0].z > z) free.shift().f();
    for (let ci = 0; ci < COLS.length; ci++) {
      const x = COLS[ci], is13 = ri === 1 && ci === 2, sd = ri * 11 + ci * 3, empty = ri === 0 && ci === 2;
      const gone = ri < (o.collected ?? 0);
      bench(ctx, x, z, lt, { sheet: !gone && !empty && !(is13 && o.boy === false && !o.you13), num: is13 ? '13' : null });
      if (is13) {
        if (o.you13) student(ctx, x, z, t, lt, 99, { you: true });
        else if (o.boy !== false) boy(ctx, t, { light: lt, ...(o.boy || {}) });
      } else if (!empty) student(ctx, x, z, t, lt, sd);
    }
  }
  while (free.length) free.shift().f();
  // blue moonlight shafts from the windows when the lights are out
  if (lt < 0.9) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; for (const z0 of [2.0, 5.0, 8.0]) { const g = ctx.createLinearGradient(...P(LW, H(2), z0), ...P(1.5, FL, z0 + 2)); g.addColorStop(0, `rgba(70,120,220,${0.18 * (1 - lt)})`); g.addColorStop(1, 'rgba(70,120,220,0)'); ctx.fillStyle = g; quad(ctx, P(LW, H(2.6), z0), P(LW, H(2.6), z0 + 1.6), P(1.5, FL, z0 + 3), P(0.5, FL, z0 + 1), g); } ctx.restore(); }
  dust(ctx, t, 0, 150, 1080, 1500, 30, lt > 0.5 ? '#ffe2a8' : '#9cc4ff', 0.22, 6);
}

// ---------------------------------------------------------------- close-ups
// his desk from above: his head (black hair) lying on the sheet, his long grey hand writing, the hall ticket in the corner.
// o.write 0..1 lines filled, o.lift 0..1 your hand grabs his hair and lifts, o.light
function desk(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  const wg = ctx.createLinearGradient(0, 0, 1080, 1920); wg.addColorStop(0, dk('#c87434', lt)); wg.addColorStop(1, dk('#8a4318', lt));
  ctx.fillStyle = wg; ctx.fillRect(-300, -300, 1680, 2520);
  ctx.strokeStyle = rgba('#5a2a10', 0.35); ctx.lineWidth = 3; for (let k = 0; k < 26; k++) { ctx.beginPath(); ctx.moveTo(-300, k * 90 - 200); ctx.bezierCurveTo(300, k * 90 - 160 + Math.sin(k) * 30, 700, k * 90 - 230, 1380, k * 90 - 190); ctx.stroke(); }
  // the sheet
  ctx.save(); ctx.translate(560, 1080); ctx.rotate(0.05);
  ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillRect(-372, -552, 760, 1100);
  ctx.fillStyle = dk('#f7f3e8', lt); ctx.fillRect(-380, -560, 760, 1100);
  ctx.strokeStyle = rgba('#5a8ad8', 0.45); ctx.lineWidth = 2; for (let k = 0; k < 22; k++) { ctx.beginPath(); ctx.moveTo(-360, -470 + k * 46); ctx.lineTo(360, -470 + k * 46); ctx.stroke(); }
  ctx.strokeStyle = rgba('#d04040', 0.5); ctx.beginPath(); ctx.moveTo(-290, -560); ctx.lineTo(-290, 540); ctx.stroke();
  const n = Math.floor(22 * clamp(o.write ?? 0.6)), wf = 22 * clamp(o.write ?? 0.6) - n;
  ctx.strokeStyle = dk('#1a2a7a', lt); ctx.lineWidth = 4; ctx.lineCap = 'round';
  let pen = [-270, -480];
  for (let k = 0; k <= n && k < 22; k++) {
    const y = -480 + k * 46, len = k < n ? 1 : wf; ctx.beginPath();
    for (let i = 0; i <= 120 * len; i++) { const px = -270 + i * 5.2, py = y - 4 + Math.sin(i * 1.7 + k) * 7 + Math.sin(i * 0.31) * 3; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); pen = [px, py]; }
    ctx.stroke();
  }
  ctx.restore();
  // hall ticket in the top-left corner (blank photo box)
  ticketMini(ctx, 120, 330, 0.55, -0.12, lt, o.photo || 0);
  // his head lying on the top of the sheet, then lifted by your hand
  const lf = E.inOut(clamp(o.lift || 0));
  ctx.save(); ctx.translate(640, lerp(430, 330, lf)); ctx.rotate(-0.15 - lf * 0.12); ctx.scale(1 + lf * 0.06, 1 + lf * 0.06);
  ctx.fillStyle = 'rgba(0,0,0,0.4)'; ctx.beginPath(); ctx.ellipse(10, 60 + lf * 40, 330, 210, 0, 0, 7); ctx.fill();
  ctx.fillStyle = dk('#0c0a0c', lt); ctx.beginPath(); ctx.ellipse(0, 0, 320, 230, 0, 0, 7); ctx.fill();
  ctx.strokeStyle = rgba('#3a3a48', 0.6 * (0.4 + 0.6 * lt)); ctx.lineWidth = 4; for (let k = 0; k < 40; k++) { const a = -3.1 + k * 0.16 + (hash(k) - 0.5) * 0.2, r0 = 40 + hash(k * 3) * 120; ctx.beginPath(); ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0 * 0.7 - 60); ctx.quadraticCurveTo(Math.cos(a + 0.3) * 220, Math.sin(a + 0.3) * 150, Math.cos(a + 0.45) * (280 + hash(k * 7) * 40), Math.sin(a + 0.45) * 205); ctx.stroke(); }
  ctx.fillStyle = dk('#a89a8a', lt); ctx.beginPath(); ctx.ellipse(-300, 40, 40, 70, 0.3, 0, 7); ctx.fill(); ctx.fillStyle = dk('#7a6e62', lt); ctx.beginPath(); ctx.ellipse(-298, 40, 18, 40, 0.3, 0, 7); ctx.fill();
  ctx.fillStyle = dk('#f4f1ea', lt); ctx.beginPath(); ctx.ellipse(-60, -250, 420, 90, 0, 0, Math.PI); ctx.fill();   // collar
  ctx.restore();
  // his long grey hand writing (from the right), white sleeve
  if (o.hand !== false) {
    const wr = clamp(o.write ?? 0.6), hx = 560 + lerp(-150, 300, (t * 0.9) % 1), hy = lerp(700, 1500, wr) + Math.sin(t * 22) * 6;
    ctx.save(); ctx.translate(hx, hy); ctx.rotate(-0.9);
    ctx.fillStyle = dk('#f4f1ea', lt); ctx.fillRect(-70, 260, 140, 1100);
    ctx.fillStyle = dk('#b2a698', lt); ctx.beginPath(); ctx.ellipse(0, 150, 62, 140, 0, 0, 7); ctx.fill();
    ctx.strokeStyle = dk('#b2a698', lt); ctx.lineCap = 'round'; ctx.lineWidth = 24;
    for (let f = 0; f < 4; f++) { ctx.beginPath(); ctx.moveTo(-36 + f * 24, 60); ctx.quadraticCurveTo(-34 + f * 22, -110, -60 + f * 14, -260 + f * 22); ctx.stroke(); }
    ctx.strokeStyle = dk('#7a6e64', lt); ctx.lineWidth = 6; for (let f = 0; f < 4; f++) { ctx.beginPath(); ctx.moveTo(-60 + f * 14, -240 + f * 22); ctx.lineTo(-58 + f * 14, -262 + f * 22); ctx.stroke(); }
    ctx.strokeStyle = '#1a2a7a'; ctx.lineWidth = 14; ctx.beginPath(); ctx.moveTo(-50, -120); ctx.lineTo(-20, -330); ctx.stroke();
    ctx.restore();
  }
  // your hand reaching in from the bottom-left to grip his hair
  if (o.lift !== undefined) { const k = E.out(clamp((o.reach ?? 1))); Wd.myHand(ctx, lerp(-200, 560, k), lerp(1900, 560, k) - lf * 100, 0.55, 1.3, { curl: 0.2 + lf * 0.6 }); }
}

// small hall ticket (also used inside desk): photo 0 = blank dashed box, 1 = your photo
function ticketMini(ctx, x, y, s, rot, lt, photo) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillRect(-212, -132, 440, 280);
  ctx.fillStyle = dk('#fbf3dc', lt); ctx.fillRect(-220, -140, 440, 280);
  ctx.fillStyle = dk('#1a3aa0', lt); ctx.fillRect(-220, -140, 440, 50);
  ctx.fillStyle = dk('#fbf7ec', lt); ctx.font = '30px Serif4'; ctx.textAlign = 'center'; ctx.fillText('HALL TICKET', 0, -104);
  ctx.fillStyle = dk('#1a1a2a', lt); ctx.textAlign = 'left'; ctx.font = '28px Serif4'; ctx.fillText('Roll No. 13', -200, -40); ctx.fillText('Name:', -200, 10); ctx.fillText('Sign:', -200, 60);
  ctx.strokeStyle = dk('#7a7a8a', lt); ctx.lineWidth = 3; ctx.setLineDash([10, 8]); ctx.strokeRect(70, -75, 130, 170); ctx.setLineDash([]);
  if (photo <= 0) { ctx.fillStyle = dk('#9a9aa8', lt); ctx.font = '24px Serif4'; ctx.textAlign = 'center'; ctx.fillText('PHOTO', 135, 18); }
  else { ctx.save(); ctx.translate(135, 10); ctx.rotate((1 - E.out(clamp(photo))) * 0.5); ctx.scale(lerp(1.5, 1, E.out(clamp(photo))), lerp(1.5, 1, E.out(clamp(photo)))); miniFace(ctx, lt); ctx.restore(); }
  ctx.restore();
}
// a passport-size photo of you (dark shirt, wide eyes)
function miniFace(ctx, lt) {
  ctx.fillStyle = dk('#d8e4f0', lt); ctx.fillRect(-62, -82, 124, 164);
  ctx.fillStyle = dk('#24242c', lt); ctx.beginPath(); ctx.ellipse(0, 82, 70, 46, 0, Math.PI, 0); ctx.fill();
  ctx.fillStyle = dk('#8a5638', lt); ctx.fillRect(-12, 18, 24, 26); ctx.beginPath(); ctx.ellipse(0, -8, 36, 46, 0, 0, 7); ctx.fill();
  ctx.fillStyle = dk('#0b0706', lt); ctx.beginPath(); ctx.ellipse(0, -36, 40, 24, 0, Math.PI, 0); ctx.fill();
  for (const s of [-1, 1]) { ctx.fillStyle = '#f4ece0'; ctx.beginPath(); ctx.ellipse(s * 14, -8, 8, 7, 0, 0, 7); ctx.fill(); ctx.fillStyle = '#120a06'; ctx.beginPath(); ctx.arc(s * 14, -8, 3.5, 0, 7); ctx.fill(); }
  ctx.fillStyle = '#3a1408'; ctx.beginPath(); ctx.ellipse(0, 22, 9, 7, 0, 0, 7); ctx.fill();
}
// the hall ticket, big. o.photo 0..1 his hand slaps your photo in, o.light
function ticket(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  const wg = ctx.createLinearGradient(0, 0, 0, 1920); wg.addColorStop(0, dk('#c87434', lt)); wg.addColorStop(1, dk('#7a3a14', lt));
  ctx.fillStyle = wg; ctx.fillRect(-300, -300, 1680, 2520);
  ticketMini(ctx, 540, 900, 2.1, -0.06, lt, o.photo || 0);
  if (o.press !== undefined) {   // his grey fingers pressing the photo down, from the top
    const k = E.out(clamp(o.press));
    ctx.save(); ctx.translate(lerp(900, 830, k), lerp(-300, 640, k)); ctx.rotate(0.35);
    ctx.fillStyle = dk('#f4f1ea', lt); ctx.fillRect(-80, -1400, 160, 1100);
    ctx.fillStyle = dk('#b2a698', lt); ctx.beginPath(); ctx.ellipse(0, -220, 70, 150, 0, 0, 7); ctx.fill();
    ctx.strokeStyle = dk('#b2a698', lt); ctx.lineCap = 'round'; ctx.lineWidth = 28; for (let f = 0; f < 4; f++) { ctx.beginPath(); ctx.moveTo(-42 + f * 28, -120); ctx.quadraticCurveTo(-40 + f * 28, 60, -50 + f * 30, 230 - Math.abs(f - 1.5) * 30); ctx.stroke(); }
    ctx.restore();
  }
}
// the handover note from the old invigilator
function note(ctx, t, o = {}) {
  ctx.save(); ctx.translate(560, 930); ctx.rotate(-0.07);
  ctx.fillStyle = 'rgba(0,0,0,0.5)'; ctx.fillRect(-350, -220, 720, 470);
  const pg = ctx.createLinearGradient(-360, 0, 360, 0); pg.addColorStop(0, '#f3e6c8'); pg.addColorStop(0.7, '#e2cfa8'); pg.addColorStop(1, '#7a6444');
  ctx.fillStyle = pg; ctx.beginPath(); ctx.moveTo(-360, -240); ctx.lineTo(350, -228); ctx.lineTo(360, 220); ctx.lineTo(-350, 236); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#2a1608'; ctx.font = '54px Serif4i'; ctx.textAlign = 'left';
  const a1 = clamp((t - (o.l1 || 0)) / 0.25), a2 = clamp((t - (o.l2 || 0)) / 0.25);
  ctx.globalAlpha = 0.25 + 0.75 * a1; ctx.fillText('1. Collect every sheet', -310, -95); ctx.fillText('    at the bell.', -310, -32);
  ctx.globalAlpha = 0.25 + 0.75 * a2; ctx.fillStyle = '#8a1010'; ctx.fillText('2. Never lift the head', -310, 50); ctx.fillText('    of seat 13.', -310, 112);
  ctx.globalAlpha = 0.8; ctx.font = '36px Serif4i'; ctx.fillStyle = '#5a3a18'; ctx.fillText('— the old invigilator', -60, 190);
  ctx.globalAlpha = 1; ctx.restore();
  const sh = ctx.createLinearGradient(700, 0, 1000, 0); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = sh; ctx.fillRect(0, 0, 1080, 1920);
}
// the brass bell + wall clock close-up; o.ring 0..1
function bell(ctx, t, o = {}) {
  ctx.fillStyle = '#ecb650'; ctx.fillRect(-300, -300, 1680, 2520);
  ctx.fillStyle = '#d8894a'; ctx.fillRect(-300, 1500, 1680, 900);
  const r = o.ring || 0, sh = Math.sin(t * 95) * 14 * r;
  // clock
  const cx = 300, cy = 640, cr = 230; ctx.fillStyle = '#fbf7ec'; ctx.beginPath(); ctx.arc(cx, cy, cr, 0, 7); ctx.fill(); ctx.strokeStyle = '#3a2a1a'; ctx.lineWidth = 22; ctx.stroke();
  ctx.fillStyle = '#3a2a1a'; for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; ctx.fillRect(cx + Math.cos(a) * 190 - 6, cy + Math.sin(a) * 190 - 6, 12, 12); }
  const m = (o.min ?? 59) + (o.sec ?? 0) / 60, ma = (m / 60) * Math.PI * 2 - Math.PI / 2, ha = ((2 + m / 60) / 12) * Math.PI * 2 - Math.PI / 2;
  ctx.lineCap = 'round'; ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(ha) * 110, cy + Math.sin(ha) * 110); ctx.stroke();
  ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(ma) * 170, cy + Math.sin(ma) * 170); ctx.stroke();
  const sa = ((o.sec ?? t * 6) / 60) * Math.PI * 2 - Math.PI / 2; ctx.strokeStyle = '#c4102a'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(sa) * 185, cy + Math.sin(sa) * 185); ctx.stroke();
  // bell
  const bx = 760 + sh, by = 1000; ctx.fillStyle = '#3a3a40'; ctx.fillRect(820, 940, 120, 120);
  const bg = ctx.createRadialGradient(bx - 60, by - 60, 20, bx, by, 220); bg.addColorStop(0, '#fff0b0'); bg.addColorStop(0.4, '#e3ae3a'); bg.addColorStop(1, '#8a5a12');
  ctx.fillStyle = bg; ctx.beginPath(); ctx.arc(bx, by, 200, 0, 7); ctx.fill();
  ctx.fillStyle = '#5a3a10'; ctx.beginPath(); ctx.arc(bx - 150 - sh * 2, by + 110, 24, 0, 7); ctx.fill();
  if (r > 0.1) { ctx.strokeStyle = rgba('#ffffff', 0.5 * r); ctx.lineWidth = 6; for (let k = 1; k <= 3; k++) { ctx.beginPath(); ctx.arc(bx, by, 220 + k * 40 + ((t * 300) % 40), -2.4, -0.7); ctx.stroke(); } }
  ctx.strokeStyle = '#7a5a3a'; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(940, 1000); ctx.lineTo(1200, 1000); ctx.stroke();
}
// two hands: your open hand from the bottom, his long grey fingers placing his pen in it (o.k 0..1)
function penGive(ctx, t, o = {}) {
  const lt = o.light ?? 0.3, k = E.inOut(clamp(o.k || 0));
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, dk('#1c2a48', 1)); bg.addColorStop(1, '#03060c');
  ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  Wd.myHand(ctx, 520, 1250, 0.15, 1.6, { curl: 0.05 + 0.5 * clamp((o.k - 0.85) / 0.15) });
  ctx.save(); ctx.translate(lerp(640, 560, k), lerp(-200, 760, k)); ctx.rotate(0.12);
  ctx.fillStyle = dk('#dcd8cc', 0.6); ctx.fillRect(-80, -1500, 160, 1200);
  ctx.fillStyle = dk('#9a9488', 0.7); ctx.beginPath(); ctx.ellipse(0, -230, 72, 160, 0, 0, 7); ctx.fill();
  ctx.strokeStyle = dk('#9a9488', 0.7); ctx.lineCap = 'round'; ctx.lineWidth = 26; for (let f = 0; f < 4; f++) { ctx.beginPath(); ctx.moveTo(-42 + f * 28, -120); ctx.quadraticCurveTo(-46 + f * 30, 120, -30 + f * 24, 330 - Math.abs(f - 1.5) * 40); ctx.stroke(); }
  ctx.strokeStyle = '#1a2a7a'; ctx.lineWidth = 18; ctx.beginPath(); ctx.moveTo(-20, 160); ctx.lineTo(60, 430); ctx.stroke(); ctx.fillStyle = '#d9b25a'; ctx.fillRect(48, 400, 20, 30);
  ctx.restore();
}
// your hand writing, fast and shaking, on a sheet already full of the same line; o.speed
function myWriting(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  const wg = ctx.createLinearGradient(0, 0, 1080, 1920); wg.addColorStop(0, dk('#c87434', lt)); wg.addColorStop(1, dk('#8a4318', lt));
  ctx.fillStyle = wg; ctx.fillRect(-300, -300, 1680, 2520);
  ctx.save(); ctx.translate(540, 980); ctx.rotate(-0.04);
  ctx.fillStyle = dk('#f7f3e8', lt); ctx.fillRect(-420, -700, 840, 1400);
  ctx.strokeStyle = rgba('#5a8ad8', 0.45); ctx.lineWidth = 2; for (let k = 0; k < 28; k++) { ctx.beginPath(); ctx.moveTo(-400, -640 + k * 48); ctx.lineTo(400, -640 + k * 48); ctx.stroke(); }
  ctx.strokeStyle = '#1a2a7a'; ctx.lineWidth = 4; ctx.lineCap = 'round';
  const done = 9 + Math.floor((t * 2.2) % 8); let pen = [0, 0];
  for (let k = 0; k < done; k++) { const y = -650 + k * 48; ctx.beginPath(); const L = k === done - 1 ? ((t * 2.2) % 1) : 1; for (let i = 0; i <= 150 * L; i++) { const px = -380 + i * 5, py = y - 4 + Math.sin(i * 1.9 + k * 0.7) * 8 + (hash(i + k * 7) - 0.5) * 6; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); pen = [px, py]; } ctx.stroke(); }
  ctx.restore();
  const jit = (hash(Math.floor(t * 30)) - 0.5) * 10;
  Wd.myHand(ctx, 540 + pen[0] + 40 + jit, 980 + pen[1] + 300, -0.35, 1.25, { curl: 0.55, pen: true });
  ticketMini(ctx, 840, 300, 0.75, 0.1, lt, 1);
}

module.exports = { hall, boy, boyFront, inv, bench, student, desk, ticket, ticketMini, note, bell, penGive, myWriting, P, S, ROW13, COL13, ROWS, COLS, FL, CE, H, dk };
