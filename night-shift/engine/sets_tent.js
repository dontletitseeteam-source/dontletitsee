// NIGHT SHIFT S3 Ep 7 — the tent house at dawn (v4 look). Palette: rose-to-gold dawn sky, red / saffron / cream striped
// shamiana half taken down, bamboo frame wrapped in red and white, cream side walls, red dhurrie, white chair covers with red-
// gold sashes and towers of red plastic chairs; the wedding bulbs are still on. Under-the-cloth dark = oxblood with light
// leaking through the weave. World = 1080x1920 seen from the front of the tent: the back wall is already gone, so the city
// rooftops and the rising sun show behind. Eave beam y 420, ridge y 150 (the top of the tent), floor back edge FLOOR 1150.
// The monster: the last guest asleep in the last chair, a December uncle in a mustard monkey cap, checked muffler and beige
// shawl, whose neck is taller than the tent: it rises through the gap in the roof and his head sleeps up in the sky.
// Every snore pushes it a little higher.
const D = require('./draw');
const L = require('./look4');
const Wd8 = require('./sets_wedding');
const { clamp, lerp, E, hash } = D;
const { mix, rgba } = L;

const FLOOR = 1150, EAVE = 420, RIDGE = 150, GROUND = 1560;
const DARK = '#1a0810';
const dk = (c, lt) => mix(c, DARK, (1 - lt) * 0.9);
const mx = (a, b, k) => { const A = L.hex(a), B = L.hex(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], clamp(k))).toString(16).padStart(2, '0')).join(''); };

// ---------------------------------------------------------------- sky + city
const BLD = [];
for (let i = 0, x = -320; x < 1420; i++) { const w = 70 + hash(i * 3.3) * 120, h = 50 + hash(i * 7.9) * 190; BLD.push({ x, w, h, tank: hash(i * 5.1) > 0.55, ant: hash(i * 9.7) > 0.7 }); x += w - 4; }
function sky(ctx, t, lt, o = {}) {
  const su = o.sun ?? 0.15;
  const g = ctx.createLinearGradient(0, -700, 0, FLOOR);
  g.addColorStop(0, dk(mx('#f2708c', '#ffb0a0', su), lt)); g.addColorStop(0.45, dk(mx('#ff9a72', '#ffc89a', su), lt)); g.addColorStop(1, dk(mx('#ffd27c', '#fff0c4', su), lt));
  ctx.fillStyle = g; ctx.fillRect(-900, -1400, 2880, FLOOR + 1400);
  // soft cloud streaks lit from below
  for (let i = 0; i < 7; i++) { const y = 80 + i * 120 + Math.sin(i) * 40, x = (hash(i * 4.1) * 1600 - 300 + t * 6) % 1700 - 300; ctx.fillStyle = rgba(mx('#ffd0c0', '#fff4e0', su), 0.35 * lt); ctx.beginPath(); ctx.ellipse(x, y, 260 + hash(i) * 200, 18 + hash(i * 2) * 14, 0, 0, Math.PI * 2); ctx.fill(); }
  // the sun
  const sx = o.sunX ?? 600, sy = lerp(1080, 560, su);
  if (lt > 0.2) { D.glow(ctx, sx, sy, 520, 'rgba(255,214,140,A)', 0.55 * lt); D.glow(ctx, sx, sy, 220, 'rgba(255,240,200,A)', 0.7 * lt); }
  ctx.fillStyle = dk('#fff6dc', lt); ctx.beginPath(); ctx.arc(sx, sy, 92, 0, Math.PI * 2); ctx.fill();
  // rooftops: flat roofs, water tanks, antennas, a neem tree
  const rc = dk(mx('#d4707e', '#e0a088', su), lt), rc2 = dk(mx('#b05a70', '#c88878', su), lt);
  for (const b of BLD) {
    ctx.fillStyle = rc; ctx.fillRect(b.x, FLOOR - b.h, b.w, b.h + 4);
    ctx.fillStyle = rc2; for (let k = 0; k < 3; k++) if (hash(b.x + k) > 0.4) ctx.fillRect(b.x + 12 + k * (b.w / 3.2), FLOOR - b.h + 24, 14, 18);
    if (b.tank) { ctx.fillStyle = rc2; D.rrect(ctx, b.x + b.w * 0.3, FLOOR - b.h - 34, 40, 36, 6); ctx.fill(); }
    if (b.ant) { const ax = b.x + b.w * 0.7, ay = FLOOR - b.h; ctx.strokeStyle = rc2; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(ax, ay - 22); ctx.stroke(); ctx.fillStyle = rc2; ctx.beginPath(); ctx.ellipse(ax - 6, ay - 34, 9, 20, -0.6, 0, Math.PI * 2); ctx.fill(); }
  }
  ctx.fillStyle = rc2; for (let k = 0; k < 9; k++) { ctx.beginPath(); ctx.arc(-60 + k * 26 + Math.sin(k) * 10, FLOOR - 190 - Math.abs(4 - k) * -8 + Math.sin(k * 2) * 14, 46, 0, Math.PI * 2); ctx.fill(); }
}
// crows taking off from the roof at t0: n small V shapes flying up and out
function crows(ctx, t, t0, x, y, n = 6, lt = 1) {
  if (t < t0) { ctx.fillStyle = dk('#2a1418', lt); for (let i = 0; i < n; i++) { ctx.beginPath(); ctx.ellipse(x - 90 + i * 34, y - 8, 11, 8, 0, 0, Math.PI * 2); ctx.fill(); } return; }
  const k = t - t0;
  ctx.strokeStyle = dk('#2a1418', lt); ctx.lineWidth = 5; ctx.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    const dir = i % 2 ? 1 : -1, px = x - 90 + i * 34 + dir * k * (180 + i * 30), py = y - 8 - k * (260 + hash(i) * 160) + Math.sin(k * 3 + i) * 10;
    const f = Math.sin(t * 22 + i) * 10;
    ctx.beginPath(); ctx.moveTo(px - 18, py - f); ctx.quadraticCurveTo(px - 6, py - 4, px, py + 2); ctx.quadraticCurveTo(px + 6, py - 4, px + 18, py - f); ctx.stroke();
  }
}

// ---------------------------------------------------------------- the tent frame
// o.bare 0..1: how much of the roof cloth is taken down (the centre is already open); o.rattle px; o.gone (only poles left)
function bamboo(ctx, x0, y0, x1, y1, w, lt, wrap = true) {
  ctx.lineCap = 'round'; ctx.strokeStyle = dk('#c8a040', lt); ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
  ctx.strokeStyle = dk('#ecd27a', lt); ctx.lineWidth = w * 0.35; ctx.beginPath(); ctx.moveTo(x0 - w * 0.18, y0); ctx.lineTo(x1 - w * 0.18, y1); ctx.stroke();
  if (!wrap) return;
  const L0 = Math.hypot(x1 - x0, y1 - y0), n = Math.floor(L0 / (w * 1.6));
  ctx.lineWidth = w * 0.5;
  for (let i = 0; i < n; i++) { const a = i / n, b = (i + 0.5) / n; ctx.strokeStyle = dk(i % 2 ? '#d8202e' : '#fff3dc', lt); ctx.beginPath(); ctx.moveTo(lerp(x0, x1, a), lerp(y0, y1, a)); ctx.lineTo(lerp(x0, x1, b), lerp(y0, y1, b)); ctx.stroke(); }
}
function frame(ctx, t, lt, o = {}) {
  const r = o.rattle || 0, jx = Math.sin(t * 41) * r, jy = Math.cos(t * 37) * r * 0.6;
  const bare = o.bare ?? 0, gl = lerp(400, -260, bare), gr = lerp(680, 1340, bare);
  const back = o.layer !== 'front', front = o.layer !== 'back';
  if (back) {
  // side walls (cream kanat, perspective) — they frame the shot and keep it bright
  for (const s of [-1, 1]) {
    const xN = s < 0 ? -260 : 1340, xB = s < 0 ? 210 : 870;
    ctx.fillStyle = dk('#fff0d6', lt); ctx.beginPath(); ctx.moveTo(xN, EAVE + 20); ctx.lineTo(xB, 570); ctx.lineTo(xB, FLOOR); ctx.lineTo(xN, 1900); ctx.closePath(); ctx.fill();
    for (let i = 0; i < 9; i++) { const k = i / 9, x = lerp(xN, xB, k); ctx.fillStyle = dk(i % 2 ? '#f0c888' : '#ffe6bc', lt); ctx.beginPath(); ctx.moveTo(x, lerp(EAVE + 20, 570, k)); ctx.lineTo(lerp(xN, xB, k + 0.05), lerp(EAVE + 20, 570, k + 0.05)); ctx.lineTo(lerp(xN, xB, k + 0.05), lerp(1900, FLOOR, k + 0.05)); ctx.lineTo(x, lerp(1900, FLOOR, k)); ctx.closePath(); ctx.fill(); }
    // maroon diamond border along the bottom
    for (let i = 0; i < 14; i++) { const k = i / 14, x = lerp(xN, xB, k), y = lerp(1820, FLOOR - 40, k), sc = lerp(1.6, 0.6, k); ctx.fillStyle = dk('#8a1424', lt); ctx.beginPath(); ctx.moveTo(x, y - 22 * sc); ctx.lineTo(x + 18 * sc * -s, y); ctx.lineTo(x, y + 22 * sc); ctx.lineTo(x - 18 * sc * -s, y); ctx.closePath(); ctx.fill(); }
  }
  ctx.save(); ctx.translate(jx, jy);
  // back poles + back beam
  bamboo(ctx, 230, FLOOR, 230, 560, 22, lt); bamboo(ctx, 850, FLOOR, 850, 560, 22, lt);
  bamboo(ctx, -100, 565, 1180, 565, 18, lt, false);
  ctx.restore();
  }
  if (!front) return;
  ctx.save(); ctx.translate(jx, jy);
  // the roof: a gable of radiating stripes, open in the middle (gl..gr) where the cloth is already down
  if (!o.gone) {
    ctx.save(); ctx.beginPath(); ctx.moveTo(-300, EAVE + 10); ctx.lineTo(540, RIDGE); ctx.lineTo(1380, EAVE + 10); ctx.closePath(); ctx.clip();
    ctx.beginPath(); ctx.rect(-400, -100, gl + 400, 700); ctx.rect(gr, -100, 1600, 700); ctx.clip();
    const cols = ['#d8202e', '#ffc23a', '#fff3dc', '#e8601c'];
    for (let i = -12; i < 13; i++) { ctx.fillStyle = dk(cols[(i + 40) % 4], lt); ctx.beginPath(); ctx.moveTo(540, RIDGE - 40); ctx.lineTo(540 + i * 120, EAVE + 20); ctx.lineTo(540 + (i + 1) * 120, EAVE + 20); ctx.closePath(); ctx.fill(); }
    // torn edge shadow + loose ropes where the centre panel came off
    ctx.restore();
    ctx.strokeStyle = rgba('#5a1010', 0.35 * lt); ctx.lineWidth = 10;
    for (const x of [gl, gr]) if (x > -250 && x < 1330) { const yT = x < 540 ? lerp(EAVE + 10, RIDGE, (x + 300) / 840) : lerp(RIDGE, EAVE + 10, (x - 540) / 840); ctx.beginPath(); ctx.moveTo(x, yT); ctx.lineTo(x + Math.sin(t * 2 + x) * 8, EAVE + 10); ctx.stroke(); }
    ctx.strokeStyle = dk('#e8d8b0', lt); ctx.lineWidth = 3; for (const x of [gl + 30, gr - 30]) { ctx.beginPath(); ctx.moveTo(x, EAVE + 10); ctx.quadraticCurveTo(x + 20, EAVE + 120 + Math.sin(t * 1.7 + x) * 10, x - 10, EAVE + 200); ctx.stroke(); }
  }
  // rafters + ridge finial + front eave beam + front poles
  bamboo(ctx, -300, EAVE + 10, 540, RIDGE, 20, lt); bamboo(ctx, 1380, EAVE + 10, 540, RIDGE, 20, lt);
  ctx.fillStyle = dk('#ffc23a', lt); ctx.beginPath(); ctx.arc(540, RIDGE - 14, 16, 0, Math.PI * 2); ctx.fill();
  if (!o.gone) {
    // valance: scalloped red + gold along the eave
    for (let i = -6; i < 20; i++) { const x = i * 80; ctx.fillStyle = dk(i % 2 ? '#c2142e' : '#ffb21a', lt); ctx.beginPath(); ctx.moveTo(x, EAVE); ctx.lineTo(x + 80, EAVE); ctx.lineTo(x + 80, EAVE + 34); ctx.quadraticCurveTo(x + 40, EAVE + 84, x, EAVE + 34); ctx.closePath(); ctx.fill(); }
    // marigold strands hanging from the eave (none in the open middle)
    for (let i = 0; i < 14; i++) { const x = -10 + i * 84; if (x > 390 && x < 690) continue; const n = 5 + (i % 3) * 2; for (let k = 0; k < n; k++) { ctx.fillStyle = dk((k + i) % 3 ? '#ff9d1c' : '#ffe15a', lt); ctx.beginPath(); ctx.arc(x + Math.sin(t * 1.3 + i + k * 0.5) * (2 + r * 0.6), EAVE + 70 + k * 26, 12, 0, Math.PI * 2); ctx.fill(); } }
  }
  bamboo(ctx, -200, EAVE, 1280, EAVE, 26, lt, false);
  bulbs(ctx, t, lt, { r });
  bamboo(ctx, 30, 2000, 30, EAVE - 30, 30, lt); bamboo(ctx, 1050, 2000, 1050, EAVE - 30, 30, lt);
  ctx.restore();
}
function bulbs(ctx, t, lt, o = {}) {
  for (let s = 0; s < 2; s++) {
    const y0 = EAVE + 18 + s * 22;
    const pt = u => [lerp(-120, 1200, u), y0 + Math.abs(Math.sin(u * Math.PI * 4)) * 50 + Math.sin(t * 9) * (o.r || 0) * 0.8];
    ctx.strokeStyle = dk('#4a2a1a', Math.max(lt, 0.3)); ctx.lineWidth = 3; ctx.beginPath();
    for (let i = 0; i <= 48; i++) { const [x, y] = pt(i / 48); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke();
    for (let i = 0; i <= 24; i++) {
      const [x, y] = pt(i / 24); const b = lt * (0.8 + 0.2 * Math.sin(t * 5 + i * 1.7 + s));
      ctx.fillStyle = b > 0.05 ? mix('#5a3a30', '#fff4c0', b) : '#2a1012'; ctx.beginPath(); ctx.arc(x, y + 8, 10, 0, Math.PI * 2); ctx.fill();
      if (b > 0.05) D.glow(ctx, x, y + 8, 46, 'rgba(255,214,130,A)', 0.45 * b);
    }
  }
}
// ---------------------------------------------------------------- the ground
function ground(ctx, t, lt, o = {}) {
  const g = ctx.createLinearGradient(0, FLOOR, 0, 1920); g.addColorStop(0, dk('#c8283a', lt)); g.addColorStop(1, dk('#9a1428', lt));
  ctx.fillStyle = g; ctx.fillRect(-900, FLOOR, 2880, 1600);
  ctx.strokeStyle = dk('#ffc23a', lt); ctx.lineWidth = 6;
  for (const k of [-3, -2, -1, 1, 2, 3]) { ctx.beginPath(); ctx.moveTo(540 + k * 130, FLOOR); ctx.lineTo(540 + k * 620, 2000); ctx.stroke(); }
  for (const y of [1240, 1380, 1590, 1880]) { ctx.fillStyle = rgba('#ffd060', 0.25 * lt); ctx.fillRect(-900, y, 2880, 6); }
  // long morning light across the floor from the open back
  if (lt > 0.3) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const lg = ctx.createLinearGradient(0, FLOOR, 0, 1700); lg.addColorStop(0, rgba('#ffd890', 0.35 * lt)); lg.addColorStop(1, rgba('#ffd890', 0)); ctx.fillStyle = lg; ctx.beginPath(); ctx.moveTo(300, FLOOR); ctx.lineTo(800, FLOOR); ctx.lineTo(1100, 1800); ctx.lineTo(0, 1800); ctx.closePath(); ctx.fill(); ctx.restore(); }
  // petals, paper cups, a dropped garland
  for (let i = 0; i < 70; i++) { const x = hash(i * 1.7) * 1300 - 110, y = FLOOR + 20 + hash(i * 2.9) * 760, sc = 0.5 + (y - FLOOR) / 500; ctx.fillStyle = dk(i % 3 ? '#ff7a2a' : '#ffe15a', lt); ctx.beginPath(); ctx.ellipse(x, y, 7 * sc, 4 * sc, i, 0, Math.PI * 2); ctx.fill(); }
  for (const [x, y, s] of [[180, 1700, 1.2], [880, 1620, 1], [640, 1820, 1.4]]) { ctx.fillStyle = dk('#fff8ee', lt); ctx.beginPath(); ctx.moveTo(x - 14 * s, y - 10 * s); ctx.lineTo(x + 14 * s, y - 10 * s); ctx.lineTo(x + 10 * s, y + 14 * s); ctx.lineTo(x - 10 * s, y + 14 * s); ctx.closePath(); ctx.fill(); }
  if (o.garland !== false) for (let k = 0; k < 22; k++) { const a = k / 21; ctx.fillStyle = dk(k % 3 ? '#ff9d1c' : '#ffe15a', lt); ctx.beginPath(); ctx.arc(760 + a * 220, 1760 + Math.sin(a * Math.PI) * 40, 13, 0, Math.PI * 2); ctx.fill(); }
}

// ---------------------------------------------------------------- chairs
// covered chair, front view, feet at (x,y). s = scale (1 => ~110 px tall). o.plastic: bare red monobloc; o.back: seen from behind
function chair(ctx, x, y, s, lt, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  if (o.plastic) {
    const c = dk(o.col || '#d8202e', lt), c2 = dk('#9a1020', lt);
    ctx.fillStyle = c2; for (const sx of [-24, 20]) ctx.fillRect(sx, -50, 6, 50);
    ctx.fillStyle = c; D.rrect(ctx, -30, -58, 60, 12, 4); ctx.fill();
    D.rrect(ctx, -26, -112, 52, 52, 10); ctx.fill();
    ctx.fillStyle = c2; for (let i = 0; i < 3; i++) ctx.fillRect(-15 + i * 12, -100, 6, 26);
    ctx.fillStyle = c; ctx.fillRect(-34, -76, 8, 22); ctx.fillRect(26, -76, 8, 22);
  } else {
    ctx.fillStyle = rgba('#000000', 0.15 * lt); ctx.beginPath(); ctx.ellipse(0, 2, 36, 6, 0, 0, Math.PI * 2); ctx.fill();
    const w = dk('#fffaf2', lt), w2 = dk('#e8ddd0', lt);
    ctx.fillStyle = w2; ctx.beginPath(); ctx.moveTo(-30, -56); ctx.lineTo(30, -56); ctx.lineTo(34, 0); ctx.lineTo(-34, 0); ctx.closePath(); ctx.fill();
    ctx.fillStyle = w; for (let i = 0; i < 4; i++) ctx.fillRect(-30 + i * 17, -56, 8, 56);
    ctx.fillStyle = w; D.rrect(ctx, -27, -118, 54, 66, 14); ctx.fill();
    ctx.fillStyle = dk('#f4ece2', lt); ctx.fillRect(-32, -60, 64, 8);
    // sash + bow
    ctx.fillStyle = dk(o.sash || '#c2142e', lt); ctx.fillRect(-27, -92, 54, 12);
    ctx.fillStyle = dk('#ffc23a', lt); ctx.beginPath(); ctx.ellipse(-9, -86, 10, 7, 0.4, 0, Math.PI * 2); ctx.ellipse(9, -86, 10, 7, -0.4, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = dk(o.sash || '#c2142e', lt); ctx.beginPath(); ctx.arc(0, -86, 5, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.moveTo(-3, -84); ctx.lineTo(-10, -64); ctx.lineTo(-4, -66); ctx.closePath(); ctx.moveTo(3, -84); ctx.lineTo(10, -64); ctx.lineTo(4, -66); ctx.closePath(); ctx.fill();
  }
  ctx.restore();
}
// a tower of n red plastic chairs, feet at (x,y), drawn bottom-up; o.wob sway
function tower(ctx, x, y, s, n, lt, t = 0, o = {}) {
  for (let i = 0; i < n; i++) { const sway = Math.sin(t * 2 + x) * (o.wob || 0) * i * 0.4; chair(ctx, x + sway, y - i * 17 * s, s, lt, { plastic: true, col: i % 7 === 3 ? '#c81828' : '#d8202e' }); }
}
// the chair rows (covered chairs, uncovered by k) and the towers at the back. o.left 0..1 fraction of covered chairs still out,
// o.towers 0..1 how tall the stacks are
const ROWSP = [];
for (let r = 0; r < 4; r++) for (let c = 0; c < 5; c++) for (const s of [-1, 1]) { const y = 1290 + r * 150, sc = 0.9 + r * 0.32; ROWSP.push({ x: 540 + s * (200 + c * 110 * sc * 0.9), y, sc, k: hash(r * 11 + c * 3 + s) }); }
ROWSP.sort((a, b) => a.y - b.y);
function rows(ctx, t, lt, o = {}) {
  const left = o.left ?? 1, tw = o.towers ?? 0.3, part = o.part || 'all';
  const TW = [[110, 1210, 1.0], [250, 1190, 0.9], [830, 1190, 0.9], [970, 1210, 1.0]];
  if (part !== 'front') TW.forEach(([x, y, s], i) => tower(ctx, x, y, s, Math.max(1, Math.round(lerp(3, 26, tw) - i % 2 * 3)), lt, t, { wob: o.wob }));
  ROWSP.forEach(p => { if (p.k < left && Math.abs(p.x - 540) > 150 && (part === 'all' || (part === 'back') === (p.y < GROUND))) chair(ctx, p.x, p.y, p.sc, lt, {}); });
}

// ---------------------------------------------------------------- THE UNCLE
// seated in the last chair, feet at (x,y), body scale s (u px per unit; body ~105 units tall seated). o:
//  neck: px the neck rises above his shoulders (default 900); head {x,y}: world point for the head (overrides neck, for the bend)
//  sway, tilt, eyes 0..1 (open), look (pupils, -1..1 down/up), mouth 0..1 (snore), mist (time since the last snore, for the puff),
//  fallen (sat on the ground, chair gone), noChair, you (YOU in his cap and shawl: young face, no moustache, fear), lt
function neckPath(bx, by, hx, hy, sway, arcY) {
  if (arcY !== undefined) return [[bx, by], [bx + sway * 0.3, arcY], [hx, arcY], [hx, hy]];
  const Ln = Math.hypot(hx - bx, hy - by);
  return [[bx, by], [bx + sway * 0.4, by - Ln * 0.42], [hx - sway * 0.2 - (hx - bx) * 0.25, hy + Ln * 0.3], [hx, hy]];
}
function bez(P, k) { const a = 1 - k; return [a * a * a * P[0][0] + 3 * a * a * k * P[1][0] + 3 * a * k * k * P[2][0] + k * k * k * P[3][0], a * a * a * P[0][1] + 3 * a * a * k * P[1][1] + 3 * a * k * k * P[2][1] + k * k * k * P[3][1]]; }
function uncle(ctx, x, y, s, t, o = {}) {
  const lt = o.lt ?? 1, u = s, me = !!o.you;
  const skin = dk(me ? '#b07a52' : '#dca282', lt), skinD = dk(me ? '#6a4028' : '#9a5a44', lt);
  const shawl = dk(me ? '#b8905a' : '#b8905a', lt), border = dk('#8a1424', lt), kurta = dk('#f6eedc', lt);
  const fall = o.fallen ? 1 : 0, by0 = y - (fall ? 4 : 46) * u;          // hip line
  const part = o.part || 'all';
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  if (part === 'head') { const sh0 = by0 - 52 * u, bx = x, byN = sh0 + 1 * u; const hx = o.head ? o.head.x : x + (o.sway || 0), hy = o.head ? o.head.y : byN - (o.neck ?? 900); const P = neckPath(bx, byN, hx, hy, (o.sway || 0) + Math.sin(t * 0.7) * 14, o.arcY); const [ax, ay] = bez(P, 0.97), ang = Math.atan2(hy - ay, hx - ax) + Math.PI / 2; const [cx0, cy0] = bez(P, 0.9); ctx.strokeStyle = skinD; ctx.lineWidth = 10.5 * u; ctx.beginPath(); ctx.moveTo(cx0, cy0); ctx.lineTo(hx, hy); ctx.stroke(); ctx.strokeStyle = skin; ctx.lineWidth = 8.4 * u; ctx.beginPath(); ctx.moveTo(cx0, cy0); ctx.lineTo(hx, hy); ctx.stroke(); ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang + (o.tilt ?? 0.32)); head(ctx, t, u * (o.hs ?? 1.8), lt, o); ctx.restore(); ctx.restore(); return; }
  if (!fall && !o.noChair) chair(ctx, x, y, u * 0.84, lt, {});
  // legs: pyjama + grey socks + sandals
  if (!fall) {
    for (const sd of [-1, 1]) {
      ctx.strokeStyle = dk('#5a4a3e', lt); ctx.lineWidth = 9 * u; ctx.beginPath(); ctx.moveTo(x + sd * 7 * u, by0 + 2 * u); ctx.lineTo(x + sd * 9 * u, y - 4 * u); ctx.stroke();
      ctx.fillStyle = dk('#8a8a90', lt); ctx.fillRect(x + sd * 9 * u - 4.5 * u, y - 7 * u, 9 * u, 5 * u);
      ctx.fillStyle = dk('#5a3018', lt); ctx.beginPath(); ctx.ellipse(x + sd * 10 * u, y - 1.5 * u, 6 * u, 2.4 * u, 0, 0, Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = dk('#6a584a', lt); D.rrect(ctx, x - 18 * u, by0 - 4 * u, 36 * u, 12 * u, 4 * u); ctx.fill();       // lap
  } else {
    for (const sd of [-1, 1]) {                                     // sat on the dhurrie: knees up, feet out towards you
      ctx.strokeStyle = dk('#5a4a3e', lt); ctx.lineWidth = 9 * u; ctx.beginPath(); ctx.moveTo(x + sd * 7 * u, by0 - 2 * u); ctx.lineTo(x + sd * 16 * u, by0 - 18 * u); ctx.lineTo(x + sd * 20 * u, y + 6 * u); ctx.stroke();
      ctx.fillStyle = dk('#5a3018', lt); ctx.beginPath(); ctx.ellipse(x + sd * 21 * u, y + 8 * u, 6 * u, 2.6 * u, 0, 0, Math.PI * 2); ctx.fill();
    }
  }
  // torso under the shawl
  const sh = by0 - 52 * u;                                          // shoulder line
  const breathe = Math.sin(t * 1.6) * 0.6 * u;
  ctx.fillStyle = kurta; ctx.beginPath(); ctx.moveTo(x - 16 * u, by0); ctx.lineTo(x - 18 * u, sh + 6 * u); ctx.lineTo(x + 18 * u, sh + 6 * u); ctx.lineTo(x + 16 * u, by0); ctx.closePath(); ctx.fill();
  ctx.fillStyle = shawl; ctx.beginPath();
  ctx.moveTo(x - 23 * u, sh + 4 * u + breathe); ctx.quadraticCurveTo(x - 31 * u, sh + 22 * u, x - 25 * u, by0 - 2 * u); ctx.lineTo(x - 6 * u, by0 - 10 * u); ctx.lineTo(x - 4 * u, sh + 10 * u);
  ctx.lineTo(x + 4 * u, sh + 10 * u); ctx.lineTo(x + 6 * u, by0 - 10 * u); ctx.lineTo(x + 25 * u, by0 - 2 * u); ctx.quadraticCurveTo(x + 31 * u, sh + 22 * u, x + 23 * u, sh + 4 * u + breathe); ctx.quadraticCurveTo(x, sh - 6 * u, x - 23 * u, sh + 4 * u + breathe); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = dk('#6a4a2a', lt); ctx.lineWidth = 1.2 * u; ctx.stroke();
  ctx.strokeStyle = border; ctx.lineWidth = 2.4 * u; ctx.beginPath(); ctx.moveTo(x - 6 * u, by0 - 10 * u); ctx.lineTo(x - 4 * u, sh + 10 * u); ctx.moveTo(x + 6 * u, by0 - 10 * u); ctx.lineTo(x + 4 * u, sh + 10 * u); ctx.stroke();
  ctx.strokeStyle = rgba('#5a4020', 0.25 * lt); ctx.lineWidth = 1 * u; for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.moveTo(x - 20 * u + i * 2 * u, sh + 14 * u); ctx.quadraticCurveTo(x - 16 * u, sh + 30 * u, x - 18 * u + i * 3 * u, by0 - 8 * u); ctx.stroke(); }
  // hands folded on the belly
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(x - 3 * u, by0 - 14 * u + breathe, 6 * u, 4 * u, 0.2, 0, Math.PI * 2); ctx.ellipse(x + 3 * u, by0 - 13 * u + breathe, 6 * u, 4 * u, -0.2, 0, Math.PI * 2); ctx.fill();
  // the neck
  const bx = x, byN = sh + 1 * u;
  const hx = o.head ? o.head.x : x + (o.sway || 0), hy = o.head ? o.head.y : byN - (o.neck ?? 900);
  const P = neckPath(bx, byN, hx, hy, (o.sway || 0) + Math.sin(t * 0.7) * 14, o.arcY);
  const draw = (w, c) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(...P[0]); ctx.bezierCurveTo(...P[1], ...P[2], ...P[3]); ctx.stroke(); };
  draw(10.5 * u, skinD); draw(8.4 * u, skin);
  ctx.save(); ctx.translate(2.6 * u, 0); ctx.strokeStyle = rgba('#7a3a2a', 0.35 * lt); ctx.lineWidth = 3 * u; ctx.beginPath(); ctx.moveTo(...P[0]); ctx.bezierCurveTo(...P[1], ...P[2], ...P[3]); ctx.stroke(); ctx.restore();
  ctx.strokeStyle = rgba('#fff0e0', 0.35 * lt); ctx.lineWidth = 1.6 * u; ctx.save(); ctx.translate(-2.6 * u, 0); ctx.beginPath(); ctx.moveTo(...P[0]); ctx.bezierCurveTo(...P[1], ...P[2], ...P[3]); ctx.stroke(); ctx.restore();
  const NL = Math.hypot(hx - bx, hy - byN), nr = Math.max(4, Math.floor(NL / (7 * u)));
  ctx.strokeStyle = rgba('#7a3424', 0.55 * lt); ctx.lineWidth = 1.1 * u;
  for (let i = 1; i < nr; i++) { const k = i / nr, [px, py] = bez(P, k), [qx, qy] = bez(P, Math.min(1, k + 0.01)); const a = Math.atan2(qy - py, qx - px) + Math.PI / 2; ctx.beginPath(); ctx.moveTo(px + Math.cos(a) * 3.6 * u, py + Math.sin(a) * 3.6 * u); ctx.quadraticCurveTo(px + Math.cos(a - 0.4) * 0.5 * u, py + 1.4 * u, px - Math.cos(a) * 3.6 * u, py - Math.sin(a) * 3.6 * u); ctx.stroke(); }
  // muffler (red/green check) at the base
  ctx.fillStyle = dk('#b8202a', lt); D.rrect(ctx, bx - 12 * u, byN - 5 * u, 24 * u, 9 * u, 4 * u); ctx.fill();
  ctx.fillStyle = dk('#2a6a3a', lt); for (let i = 0; i < 4; i++) ctx.fillRect(bx - 11 * u + i * 6 * u, byN - 5 * u, 2 * u, 9 * u);
  ctx.fillStyle = dk('#b8202a', lt); ctx.beginPath(); ctx.moveTo(bx + 6 * u, byN + 2 * u); ctx.lineTo(bx + 11 * u, byN + 22 * u); ctx.lineTo(bx + 4 * u, byN + 22 * u); ctx.closePath(); ctx.fill();
  // the head
  const [ax, ay] = bez(P, 0.97), ang = Math.atan2(hy - ay, hx - ax) + Math.PI / 2;
  if (part !== 'body') { ctx.save(); ctx.translate(hx, hy); ctx.rotate(ang + (o.tilt ?? 0.32)); head(ctx, t, u * (o.hs ?? 1.8), lt, o); ctx.restore(); }
  ctx.restore();
}
// the head (cap, face) at the origin; neck comes in from +y
function head(ctx, t, u, lt, o = {}) {
  const me = !!o.you, skin = dk(me ? '#a8724a' : '#c49a74', lt), skinD = dk(me ? '#6a4028' : '#8a6044', lt);
  const cap = dk('#e0a020', lt), capD = dk('#b07810', lt);
  // monkey cap: knitted mustard balaclava, maroon pom-pom
  ctx.fillStyle = cap; ctx.beginPath(); ctx.ellipse(0, -0.5 * u, 10 * u, 11.5 * u, 0, 0, Math.PI * 2); ctx.fill();
  ctx.save(); ctx.beginPath(); ctx.ellipse(0, -0.5 * u, 10 * u, 11.5 * u, 0, 0, Math.PI * 2); ctx.clip();
  ctx.strokeStyle = rgba('#8a5a08', 0.3 * lt); ctx.lineWidth = 0.9 * u; for (let i = -2; i <= 2; i++) { ctx.beginPath(); ctx.moveTo(i * 3.4 * u, -12 * u); ctx.quadraticCurveTo(i * 4.2 * u, -2 * u, i * 3.4 * u, 11 * u); ctx.stroke(); }
  const cs = ctx.createLinearGradient(-10 * u, 0, 10 * u, 0); cs.addColorStop(0, 'rgba(255,240,200,0.25)'); cs.addColorStop(0.6, 'rgba(0,0,0,0)'); cs.addColorStop(1, 'rgba(80,40,0,0.3)'); ctx.fillStyle = cs; ctx.fillRect(-11 * u, -13 * u, 22 * u, 26 * u);
  ctx.restore();
  ctx.fillStyle = capD; D.rrect(ctx, -9.6 * u, -6.4 * u, 19.2 * u, 3 * u, 1.4 * u); ctx.fill();
  ctx.fillStyle = dk('#8a1424', lt); ctx.beginPath(); ctx.arc(0, -13.5 * u, 3.2 * u, 0, Math.PI * 2); ctx.fill();
  // face opening
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, 1.2 * u, 6.6 * u, 6.4 * u, 0, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = capD; ctx.lineWidth = 1.2 * u; ctx.stroke();
  // eyes: closed (curved lids) or open (wide whites, tiny pupils)
  const op = clamp(o.eyes || 0), lk = o.look || 0;
  for (const sd of [-1, 1]) {
    const ex = sd * 2.7 * u, ey = -0.8 * u;
    if (op < 0.05) { ctx.strokeStyle = dk('#2a1408', lt); ctx.lineWidth = 0.8 * u; ctx.beginPath(); ctx.arc(ex, ey - 0.6 * u, 1.6 * u, 0.25 * Math.PI, 0.75 * Math.PI); ctx.stroke(); }
    else {
      ctx.fillStyle = mix('#fbf4ea', '#ffffff', o.eyeGlow || 0); ctx.beginPath(); ctx.ellipse(ex, ey, 1.9 * u, 1.9 * u * op, 0, 0, Math.PI * 2); ctx.fill();
      if (!me) { ctx.strokeStyle = rgba('#c0102a', 0.7 * op); ctx.lineWidth = 0.35 * u; ctx.stroke(); ctx.lineWidth = 0.15 * u; for (let v = 0; v < 4; v++) { const a = v * 1.6 + sd; ctx.beginPath(); ctx.moveTo(ex + Math.cos(a) * 1.8 * u, ey + Math.sin(a) * 1.8 * u * op); ctx.lineTo(ex + Math.cos(a) * 1.0 * u, ey + Math.sin(a + 0.3) * 1.0 * u * op); ctx.stroke(); } }
      ctx.fillStyle = '#100808'; ctx.beginPath(); ctx.arc(ex, ey + lk * 0.8 * u * op, (me ? 0.9 : 0.45) * u, 0, Math.PI * 2); ctx.fill();
      if (o.eyeGlow) D.glow(ctx, ex, ey, 6 * u, 'rgba(255,240,210,A)', 0.5 * o.eyeGlow);
    }
  }
  if (me) { ctx.strokeStyle = dk('#1a0a06', lt); ctx.lineWidth = 0.8 * u; for (const sd of [-1, 1]) { ctx.beginPath(); ctx.moveTo(sd * 1.4 * u, -3.6 * u - (o.fear || 0) * 0.8 * u); ctx.lineTo(sd * 4.2 * u, -3.2 * u - (o.fear || 0) * 1.4 * u); ctx.stroke(); } }
  // nose
  ctx.fillStyle = skinD; ctx.beginPath(); ctx.ellipse(0, 1.6 * u, 1.1 * u, 1.5 * u, 0, 0, Math.PI * 2); ctx.fill();
  // moustache (him) + mouth
  const m = clamp(o.mouth ?? 0.3), g = o.grin || 0;
  if (!me) { ctx.fillStyle = dk('#3a3434', lt); ctx.beginPath(); ctx.moveTo(-4.2 * u, 3.9 * u); ctx.quadraticCurveTo(0, 2.0 * u, 4.2 * u, 3.9 * u); ctx.quadraticCurveTo(0, 3.4 * u, -4.2 * u, 3.9 * u); ctx.fill(); }
  ctx.fillStyle = '#2a0a08';
  if (g > 0.05) { ctx.beginPath(); ctx.moveTo(-4.4 * u, 4.4 * u); ctx.quadraticCurveTo(0, (5.4 + g * 2.6) * u, 4.4 * u, 4.4 * u); ctx.quadraticCurveTo(0, 5 * u, -4.4 * u, 4.4 * u); ctx.fill(); ctx.fillStyle = '#f4efe6'; for (let i = -3; i <= 3; i++) ctx.fillRect(i * 1.0 * u - 0.35 * u, 4.6 * u, 0.7 * u, 0.8 * u); }
  else { ctx.beginPath(); ctx.ellipse(0, 4.8 * u, (1.2 + m * 0.8) * u, (0.4 + m * 1.6) * u, 0, 0, Math.PI * 2); ctx.fill(); }
  // breath mist in the cold dawn air, puffed out on every snore (o.mist = seconds since the snore)
  if (o.mist !== undefined && o.mist >= 0 && o.mist < 2.2) {
    const k = o.mist / 2.2;
    for (let i = 0; i < 4; i++) { const r = (3 + i * 1.6 + k * 10) * u; ctx.fillStyle = rgba('#ffffff', 0.32 * (1 - k) * lt); ctx.beginPath(); ctx.arc((3 + i * 2 + k * 14) * u, (6 - i * 1.4 - k * 16) * u, r, 0, Math.PI * 2); ctx.fill(); }
  }
}
// ---------------------------------------------------------------- YOU, the tent man (and him in your vest at the end)
// feet at (x,y), height h. o: pose 'stand' | 'lift' (a chair over your head) | 'pull' (both hands forward-low) | 'stack';
// k 0..1 pose progress, look (-1 left .. 1 right), up (head tilted up), fear, him (older: moustache, grin), lt, chair (draw a chair in hand)
function tentMan(ctx, x, y, h, t, o = {}) {
  const lt = o.lt ?? 1, u = h / 100, him = !!o.him;
  const skin = dk(him ? '#c49a74' : '#9a6440', lt), skinD = dk(him ? '#8a6044' : '#5a3524', lt), vest = dk('#f8f4ea', lt), pants = dk('#1e2a4a', lt);
  const k = E.inOut(clamp(o.k ?? 0));
  ctx.save(); ctx.translate(x, y); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.fillStyle = rgba('#000000', 0.18 * lt); ctx.beginPath(); ctx.ellipse(0, 0, 20 * u, 3 * u, 0, 0, Math.PI * 2); ctx.fill();
  // legs
  for (const sd of [-1, 1]) {
    ctx.strokeStyle = pants; ctx.lineWidth = 8 * u; ctx.beginPath(); ctx.moveTo(sd * 5 * u, -48 * u); ctx.lineTo(sd * 7 * u, -4 * u); ctx.stroke();
    ctx.strokeStyle = dk('#e8e8f0', lt); ctx.lineWidth = 1.2 * u; ctx.beginPath(); ctx.moveTo(sd * 8.5 * u, -46 * u); ctx.lineTo(sd * 10.6 * u, -5 * u); ctx.stroke();
    ctx.fillStyle = dk('#2a4aa0', lt); ctx.beginPath(); ctx.ellipse(sd * 8 * u, -1.5 * u, 6 * u, 2.2 * u, 0, 0, Math.PI * 2); ctx.fill();
  }
  // vest (baniyan)
  ctx.fillStyle = vest; ctx.beginPath(); ctx.moveTo(-12 * u, -50 * u); ctx.quadraticCurveTo(-13 * u, -68 * u, -10 * u, -82 * u); ctx.lineTo(-6 * u, -84 * u); ctx.quadraticCurveTo(0, -74 * u, 6 * u, -84 * u); ctx.lineTo(10 * u, -82 * u); ctx.quadraticCurveTo(13 * u, -68 * u, 12 * u, -50 * u); ctx.closePath(); ctx.fill();
  ctx.fillStyle = skin; ctx.beginPath(); ctx.moveTo(-6 * u, -84 * u); ctx.quadraticCurveTo(0, -74 * u, 6 * u, -84 * u); ctx.closePath(); ctx.fill();
  // arms (bare): shoulder -> elbow -> hand, per pose
  const sh = [[-11 * u, -80 * u], [11 * u, -80 * u]];
  const poseHands = {
    stand: [[-14 * u, -46 * u], [14 * u, -46 * u]],
    lift: [[-12 * u, -118 * u], [12 * u, -118 * u]],
    pull: [[-10 * u, -52 * u], [26 * u, -60 * u]],
    stack: [[-18 * u, -96 * u], [18 * u, -96 * u]],
  };
  const A0 = poseHands.stand, A1 = poseHands[o.pose || 'stand'];
  const hands = A0.map((p, i) => [lerp(p[0], A1[i][0], k), lerp(p[1], A1[i][1], k)]);
  if (o.chair && (o.pose === 'lift' || o.pose === 'stack')) chair(ctx, (hands[0][0] + hands[1][0]) / 2, (hands[0][1] + hands[1][1]) / 2 + 16 * u, u * 0.62, lt, { plastic: true });
  for (let i = 0; i < 2; i++) {
    const [sx, sy] = sh[i], [hx2, hy2] = hands[i], sd = i ? 1 : -1;
    const ex = (sx + hx2) / 2 + sd * 5 * u, ey = (sy + hy2) / 2 + 2 * u;
    ctx.strokeStyle = skinD; ctx.lineWidth = 6 * u; ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(ex, ey); ctx.lineTo(hx2, hy2); ctx.stroke();
    ctx.strokeStyle = skin; ctx.lineWidth = 4.6 * u; ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(ex, ey); ctx.lineTo(hx2, hy2); ctx.stroke();
    ctx.fillStyle = skin; ctx.beginPath(); ctx.arc(hx2, hy2, 3 * u, 0, Math.PI * 2); ctx.fill();
  }
  if (o.chair && o.pose === 'pull') chair(ctx, hands[1][0] + 18 * u, -2 * u, u * 0.9, lt, {});
  // gamchha: red/white check over the left shoulder
  ctx.fillStyle = dk('#d8202e', lt); ctx.beginPath(); ctx.moveTo(-12 * u, -84 * u); ctx.lineTo(-4 * u, -84 * u); ctx.lineTo(-7 * u, -56 * u); ctx.lineTo(-14 * u, -58 * u); ctx.closePath(); ctx.fill();
  ctx.fillStyle = dk('#fff3dc', lt); for (let i = 0; i < 4; i++) ctx.fillRect(-13 * u + (i % 2) * 3 * u, -82 * u + i * 6.5 * u, 6 * u, 1.6 * u);
  // neck + head
  ctx.fillStyle = skin; ctx.fillRect(-2.6 * u, -89 * u, 5.2 * u, 7 * u);
  if (o.muffler) { ctx.fillStyle = dk('#b8202a', lt); D.rrect(ctx, -7 * u, -88 * u, 14 * u, 5 * u, 2 * u); ctx.fill(); ctx.fillStyle = dk('#2a6a3a', lt); for (let i = 0; i < 4; i++) ctx.fillRect(-6 * u + i * 3.6 * u, -88 * u, 1.2 * u, 5 * u); ctx.fillStyle = dk('#b8202a', lt); ctx.beginPath(); ctx.moveTo(3 * u, -84 * u); ctx.lineTo(7 * u, -66 * u); ctx.lineTo(2 * u, -66 * u); ctx.closePath(); ctx.fill(); }
  ctx.save(); ctx.translate(0, -95 * u); ctx.rotate((o.look || 0) * 0.12 - (o.up || 0) * 0.05);
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, 0, 6.6 * u, 7.8 * u, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#0b0706'; ctx.beginPath(); ctx.ellipse(0, -3.6 * u, 7 * u, 5.2 * u, 0, Math.PI, 0); ctx.fill();
  if (him) { ctx.fillStyle = '#3a3434'; ctx.beginPath(); ctx.ellipse(0, -4.6 * u, 6.4 * u, 3.4 * u, 0, Math.PI, 0); ctx.fill(); }
  const f = o.fear || 0, up = o.up || 0, lk = o.look || 0;
  for (const sd of [-1, 1]) {
    ctx.fillStyle = '#fbf4ea'; ctx.beginPath(); ctx.ellipse(sd * 2.6 * u + lk * 0.8 * u, -0.8 * u - up * 0.6 * u, (1.3 + f * 0.5) * u, (1.1 + f * 0.8) * u, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#100808'; ctx.beginPath(); ctx.arc(sd * 2.6 * u + lk * 1.3 * u, -0.8 * u - up * 1.1 * u, (him ? 0.45 : 0.75) * u, 0, Math.PI * 2); ctx.fill();
  }
  if (him) { ctx.fillStyle = '#3a3434'; ctx.beginPath(); ctx.moveTo(-4 * u, 3 * u); ctx.quadraticCurveTo(0, 1.4 * u, 4 * u, 3 * u); ctx.quadraticCurveTo(0, 2.6 * u, -4 * u, 3 * u); ctx.fill(); const g = o.grin ?? 1; ctx.fillStyle = '#2a0a08'; ctx.beginPath(); ctx.moveTo(-4.4 * u, 3.6 * u); ctx.quadraticCurveTo(0, (4.6 + g * 2.6) * u, 4.4 * u, 3.6 * u); ctx.quadraticCurveTo(0, 4.2 * u, -4.4 * u, 3.6 * u); ctx.fill(); ctx.fillStyle = '#f4efe6'; for (let i = -3; i <= 3; i++) ctx.fillRect(i * u - 0.35 * u, 3.8 * u, 0.7 * u, 0.8 * u); }
  else { ctx.fillStyle = '#2a0e08'; ctx.beginPath(); ctx.ellipse(0, 3.6 * u, 1.3 * u, (0.4 + f * 1.4) * u, 0, 0, Math.PI * 2); ctx.fill(); }
  ctx.restore();
  ctx.restore();
}
// your face close (3/4 view) in the white vest with the gamchha on your shoulder
function youFace(ctx, t, o = {}) {
  Wd8.myFace(ctx, t, o);
  const lt = o.light ?? 1;
  ctx.save(); ctx.translate(560, 980);
  ctx.fillStyle = dk('#f4f0e6', lt); ctx.beginPath(); ctx.moveTo(-380, 1000); ctx.lineTo(-300, 560); ctx.lineTo(-160, 520); ctx.quadraticCurveTo(10, 720, 190, 520); ctx.lineTo(340, 570); ctx.lineTo(420, 1000); ctx.closePath(); ctx.fill();
  ctx.fillStyle = dk('#b77a50', lt); ctx.beginPath(); ctx.moveTo(-520, 1000); ctx.bezierCurveTo(-500, 700, -420, 590, -300, 560); ctx.lineTo(-380, 1000); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.moveTo(560, 1000); ctx.bezierCurveTo(540, 700, 460, 600, 340, 570); ctx.lineTo(420, 1000); ctx.closePath(); ctx.fill();
  ctx.fillStyle = dk('#d8202e', lt); ctx.beginPath(); ctx.moveTo(-300, 555); ctx.lineTo(-170, 520); ctx.lineTo(-200, 1000); ctx.lineTo(-360, 1000); ctx.closePath(); ctx.fill();
  ctx.fillStyle = dk('#fff3dc', lt); for (let i = 0; i < 6; i++) ctx.fillRect(-330 + (i % 2) * 40, 580 + i * 70, 110, 20);
  ctx.restore();
}
// the tent-house register in your hand: "Kursi: 300", the tally, 299 circled. o.circle time the red circle draws
function register(ctx, t, o = {}) {
  ctx.save(); ctx.translate(o.x ?? 540, o.y ?? 900); ctx.rotate(o.rot ?? -0.05); ctx.scale(o.s ?? 1, o.s ?? 1);
  ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillRect(-330, -380, 680, 800);
  const pg = ctx.createLinearGradient(-340, 0, 340, 0); pg.addColorStop(0, '#fff6e2'); pg.addColorStop(1, '#f0d8b4');
  ctx.fillStyle = pg; ctx.fillRect(-340, -400, 680, 800);
  ctx.strokeStyle = 'rgba(60,90,180,0.35)'; ctx.lineWidth = 3; for (let i = 0; i < 11; i++) { ctx.beginPath(); ctx.moveTo(-340, -270 + i * 64); ctx.lineTo(340, -270 + i * 64); ctx.stroke(); }
  ctx.strokeStyle = 'rgba(200,30,40,0.5)'; ctx.beginPath(); ctx.moveTo(-250, -400); ctx.lineTo(-250, 400); ctx.stroke();
  ctx.fillStyle = '#8a1424'; ctx.font = '56px Serif4i'; ctx.textAlign = 'center'; ctx.fillText('Lucky Tent House', 30, -300);
  ctx.textAlign = 'left'; ctx.fillStyle = '#1a1a3a'; ctx.font = '58px Serif4i';
  ctx.fillText('Kursi (chairs):  300', -220, -170);
  ctx.fillText('Stacked:', -220, -40);
  // tally marks drawn in groups of five
  const n = Math.floor(clamp(o.tally ?? 1) * 12);
  ctx.strokeStyle = '#1a1a3a'; ctx.lineWidth = 6; ctx.lineCap = 'round';
  for (let i = 0; i < n; i++) { const gx = -220 + Math.floor(i / 5) * 150 + (i % 5) * 24, gy = 30; if (i % 5 === 4) { ctx.beginPath(); ctx.moveTo(gx - 100, gy + 40); ctx.lineTo(gx + 6, gy - 10); ctx.stroke(); } else { ctx.beginPath(); ctx.moveTo(gx, gy - 20); ctx.lineTo(gx + 4, gy + 50); ctx.stroke(); } }
  const a = clamp(((o.now ?? t) - (o.num ?? 0)) / 0.3);
  ctx.globalAlpha = a; ctx.fillStyle = '#1a1a3a'; ctx.font = '120px Serif4i'; ctx.fillText('299', -60, 230);
  const c = clamp(((o.now ?? t) - (o.circle ?? 99)) / 0.4);
  if (c > 0) { ctx.globalAlpha = 1; ctx.strokeStyle = '#d0102a'; ctx.lineWidth = 9; ctx.beginPath(); ctx.ellipse(40, 190, 170, 90, -0.08, -0.5, -0.5 + Math.PI * 2 * c); ctx.stroke(); }
  ctx.globalAlpha = 1;
  ctx.fillStyle = '#9a6440'; ctx.beginPath(); ctx.ellipse(-300, 330, 70, 110, 0.4, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}
// the striped tent cloth falling over the camera (k 0..1); at 1 it covers the frame
function clothDrop(ctx, t, k, lt = 1) {
  if (k <= 0) return;
  const e = E.in(clamp(k)), yb = lerp(-300, 2300, e);
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.beginPath(); ctx.moveTo(-50, -50); ctx.lineTo(1130, -50);
  for (let i = 0; i <= 12; i++) { const x = 1130 - i * 98.3; ctx.lineTo(x, yb + Math.sin(i * 1.3 + t * 6) * 70); }
  ctx.closePath(); ctx.clip();
  const cols = ['#d8202e', '#ffc23a', '#fff3dc', '#e8601c'];
  for (let i = -2; i < 14; i++) { ctx.fillStyle = dk(cols[(i + 40) % 4], lt * (1 - 0.6 * e)); ctx.beginPath(); ctx.moveTo(540 + (i - 6) * 60, -60); ctx.lineTo(540 + (i - 5) * 60, -60); ctx.lineTo(540 + (i - 5) * 200, yb + 80); ctx.lineTo(540 + (i - 6) * 200, yb + 80); ctx.closePath(); ctx.fill(); }
  const sh = ctx.createLinearGradient(0, yb - 500, 0, yb); sh.addColorStop(0, 'rgba(20,4,8,0)'); sh.addColorStop(1, `rgba(20,4,8,${0.5 * e})`); ctx.fillStyle = sh; ctx.fillRect(0, yb - 500, 1080, 520);
  ctx.restore();
}
// under the cloth: oxblood dark, the weave leaking pinpoints of dawn; o.wrap 0..2 coils of his neck going round you
function underCloth(ctx, t, o = {}) {
  ctx.fillStyle = '#2a0a10'; ctx.fillRect(-400, -400, 1880, 2720);
  const g = ctx.createRadialGradient(540, 700, 100, 540, 900, 1100); g.addColorStop(0, 'rgba(150,40,40,0.55)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(-400, -400, 1880, 2720);
  for (let i = 0; i < 90; i++) { const x = hash(i * 3.7) * 1200 - 60, y = hash(i * 9.1) * 1300 - 100; const tw = 0.5 + 0.5 * Math.sin(t * 3 + i); D.glow(ctx, x, y, 14, 'rgba(255,170,120,A)', 0.35 * tw); }
  // stripes of the cloth faintly visible above, sagging on your head
  ctx.strokeStyle = 'rgba(255,190,120,0.12)'; ctx.lineWidth = 60; for (let i = -3; i < 10; i++) { ctx.beginPath(); ctx.moveTo(i * 140, -200); ctx.quadraticCurveTo(i * 140 + 60, 500, i * 140 - 40, 900); ctx.stroke(); }
}
// the whole wide: sky, floor, tent, rows, the uncle (o.him: uncle options + x,y,s), o.sun, o.bare, o.left, o.towers, o.rattle, o.gone
function scene(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  sky(ctx, t, lt, { sun: o.sun, sunX: o.sunX });
  if (o.crows !== undefined) crows(ctx, t, o.crows, 540, RIDGE - 30, 6, lt);
  ground(ctx, t, lt, { garland: o.garland });
  frame(ctx, t, lt, { layer: 'back', bare: o.bare, rattle: o.rattle, gone: o.gone });
  rows(ctx, t, lt, { left: o.left, towers: o.towers, wob: o.wob, part: 'back' });
  if (o.extraBack) o.extraBack(ctx, lt);
  if (o.him) uncle(ctx, o.him.x ?? 540, o.him.y ?? GROUND, o.him.s ?? 5, t, { lt, ...o.him, part: 'body' });
  if (o.extra) o.extra(ctx, lt);
  rows(ctx, t, lt, { left: o.left, towers: o.towers, part: 'front' });
  frame(ctx, t, lt, { layer: 'front', bare: o.bare, rattle: o.rattle, gone: o.gone });
  if (o.him) uncle(ctx, o.him.x ?? 540, o.him.y ?? GROUND, o.him.s ?? 5, t, { lt, ...o.him, part: 'head' });
  if (o.extraFront) o.extraFront(ctx, lt);
}
module.exports = { scene, sky, crows, frame, bulbs, ground, chair, tower, rows, uncle, head, tentMan, youFace, register, clothDrop, underCloth, bamboo, FLOOR, EAVE, RIDGE, GROUND, DARK, dk };
