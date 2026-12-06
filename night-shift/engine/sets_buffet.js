// NIGHT SHIFT S3 Ep 4 — the wedding buffet line (v4 look). Palette: saffron + crimson striped shamiana, cream kanat walls with a
// maroon block print, marigold garlands, warm bulb strings, polished steel chafing dishes; lights-out = deep oxblood with only the
// chafing-dish burners glowing blue. World = 1080x1920 seen from behind the counter (your side). Tent roof (y < 520), kanat walls to
// FLOOR (y 1150), the buffet counter across the bottom (top edge y 1560). The monster: the last guest in line, a thin man in a cream
// Nehru jacket, taller than the tent (his head pushes the shamiana up), one arm too long, holding a steel plate out across the line.
const D = require('./draw');
const L = require('./look4');
const { clamp, lerp, E, hash } = D;
const { mix, rgba } = L;

const FLOOR = 1150, ROOF = 520, CTOP = 1560;
const DARK = '#140608';
const dk = (c, lt) => mix(c, DARK, (1 - lt) * 0.9);
const hexOf = s => { const m = s.match(/\d+/g).map(Number); return '#' + m.map(v => v.toString(16).padStart(2, '0')).join(''); };
const BEAT = 0.75;                                   // the band outside: 80 bpm
const beatK = t => Math.exp(-((t % BEAT) / BEAT) * 5);

// ---------------------------------------------------------------- the tent
// o.bulge: 0..1 how far his head pushes the roof up at o.bx
function tent(ctx, t, lt, o = {}) {
  const bx = o.bx ?? 540, bulge = o.bulge || 0;
  // roof: radiating saffron / crimson / cream stripes from the centre pole
  const top = (x) => ROOF - 470 - bulge * 260 * Math.exp(-Math.pow((x - bx) / 220, 2));
  ctx.fillStyle = dk('#f4d9a0', lt); ctx.fillRect(-600, -800, 2280, ROOF + 800);
  const cols = ['#e8481c', '#ffc23a', '#fff1d0', '#c2142e'];
  for (let i = -14; i < 15; i++) {
    const x0 = 540 + i * 110, x1 = x0 + 110;
    ctx.fillStyle = dk(cols[(i + 40) % 4], lt);
    ctx.beginPath(); ctx.moveTo(540 + (x0 - 540) * 0.25, top(540 + (x0 - 540) * 0.25) - 300); ctx.lineTo(540 + (x1 - 540) * 0.25, top(540 + (x1 - 540) * 0.25) - 300);
    ctx.lineTo(x1 + (x1 - 540) * 0.4, ROOF + 10); ctx.lineTo(x0 + (x0 - 540) * 0.4, ROOF + 10); ctx.closePath(); ctx.fill();
  }
  // the bulge: fabric stretched over his head (light ridge + shadow folds)
  if (bulge > 0.01) {
    const g = ctx.createRadialGradient(bx, top(bx) + 120, 10, bx, top(bx) + 160, 300);
    g.addColorStop(0, rgba('#ffffff', 0.35 * bulge * lt)); g.addColorStop(0.5, rgba('#ffffff', 0.08 * bulge * lt)); g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g; ctx.fillRect(bx - 320, -200, 640, ROOF + 200);
    ctx.strokeStyle = rgba('#3a0a0a', 0.35 * bulge); ctx.lineWidth = 6;
    for (const s of [-1, 1]) for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.moveTo(bx + s * (30 + k * 18), top(bx) + 120 + k * 10); ctx.quadraticCurveTo(bx + s * (140 + k * 50), 260 + k * 40, bx + s * (260 + k * 70), ROOF - 10); ctx.stroke(); }
  }
  // kanat walls: cream with a maroon block-print border
  const wg = ctx.createLinearGradient(0, ROOF, 0, FLOOR); wg.addColorStop(0, dk('#fff0d6', lt)); wg.addColorStop(1, dk('#f2d6a8', lt));
  ctx.fillStyle = wg; ctx.fillRect(-600, ROOF, 2280, FLOOR - ROOF);
  for (let i = -6; i < 20; i++) { const x = i * 120; ctx.fillStyle = dk(i % 2 ? '#e8b06a' : '#f6dcae', lt); ctx.fillRect(x, ROOF, 6, FLOOR - ROOF); }
  for (let i = -10; i < 30; i++) { const x = i * 60; ctx.fillStyle = dk('#8a1424', lt); ctx.beginPath(); ctx.moveTo(x, FLOOR - 90); ctx.lineTo(x + 30, FLOOR - 120); ctx.lineTo(x + 60, FLOOR - 90); ctx.lineTo(x + 30, FLOOR - 60); ctx.closePath(); ctx.fill(); }
  ctx.fillStyle = dk('#8a1424', lt); ctx.fillRect(-600, FLOOR - 40, 2280, 40); ctx.fillRect(-600, ROOF + 60, 2280, 14);
  // valance: scalloped crimson + gold
  for (let i = -8; i < 22; i++) { const x = i * 80; ctx.fillStyle = dk(i % 2 ? '#c2142e' : '#ffb21a', lt); ctx.beginPath(); ctx.moveTo(x, ROOF - 6); ctx.lineTo(x + 80, ROOF - 6); ctx.lineTo(x + 80, ROOF + 26); ctx.quadraticCurveTo(x + 40, ROOF + 76, x, ROOF + 26); ctx.closePath(); ctx.fill(); }
  // marigold garlands hanging from the valance
  for (let i = 0; i < 13; i++) { const x = -20 + i * 92; const n = 6 + (i % 3) * 2; for (let k = 0; k < n; k++) { ctx.fillStyle = dk((k + i) % 3 ? '#ff9d1c' : '#ffe15a', lt); ctx.beginPath(); ctx.arc(x + Math.sin(t * 1.3 + i + k * 0.5) * 2, ROOF + 60 + k * 26, 12, 0, Math.PI * 2); ctx.fill(); } }
  bulbs(ctx, t, lt, o);
}
function bulbs(ctx, t, lt, o = {}) {
  for (let s = 0; s < 3; s++) {
    const y0 = ROOF - 60 + s * 26, sag = 60;
    const pt = u => [lerp(-120, 1200, u), y0 + Math.sin(u * Math.PI * 3) * sag * 0.4 + sag * 0.3];
    ctx.strokeStyle = dk('#4a2a1a', Math.max(lt, 0.3)); ctx.lineWidth = 3; ctx.beginPath();
    for (let i = 0; i <= 40; i++) { const [x, y] = pt(i / 40); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke();
    for (let i = 0; i <= 22; i++) {
      const [x, y] = pt(i / 22); const off = o.popAt !== undefined && t > o.popAt + (s * 0.06 + hash(i + s * 17) * 0.25);
      const b = off ? 0 : lt * (0.8 + 0.2 * Math.sin(t * 5 + i * 1.7 + s));
      ctx.fillStyle = b > 0.05 ? mix('#5a3a30', '#fff4c0', b) : '#2a1012'; ctx.beginPath(); ctx.arc(x, y + 8, 10, 0, Math.PI * 2); ctx.fill();
      if (b > 0.05) D.glow(ctx, x, y + 8, 50, 'rgba(255,214,130,A)', 0.5 * b);
    }
  }
}
function carpet(ctx, t, lt) {
  const g = ctx.createLinearGradient(0, FLOOR, 0, 1920); g.addColorStop(0, dk('#a8182c', lt)); g.addColorStop(1, dk('#6a0a1a', lt));
  ctx.fillStyle = g; ctx.fillRect(-600, FLOOR, 2280, 1400);
  ctx.strokeStyle = dk('#e8a83a', lt); ctx.lineWidth = 5;
  for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(540 + s * 160, FLOOR); ctx.lineTo(540 + s * 900, 1920); ctx.stroke(); }
}
// ---------------------------------------------------------------- people
const OUT = ['#e0206a', '#ffb000', '#1fa3b8', '#ff6a1a', '#8a3ad0', '#2fae5e', '#ff4a8a', '#f2d22a'];
// a wedding guest standing in line, plate held at the chest. o.stare: turned to look up at him; o.eat: spoon to mouth
function guest(ctx, x, y, h, t, seed, o = {}) {
  const lt = o.lt ?? 1, u = h / 100;
  const col = dk(OUT[seed % OUT.length], lt), acc = dk(OUT[(seed + 3) % OUT.length], lt), skin = dk(seed % 3 ? '#a8703e' : '#c98a5a', lt);
  const saree = seed % 2 === 0, sway = Math.sin(t * 1.4 + seed) * 0.6 * u;
  ctx.save(); ctx.translate(x + sway, y); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.fillStyle = col;
  if (saree) { ctx.beginPath(); ctx.moveTo(-10 * u, -56 * u); ctx.lineTo(10 * u, -56 * u); ctx.lineTo(16 * u, 0); ctx.lineTo(-16 * u, 0); ctx.closePath(); ctx.fill(); ctx.fillStyle = acc; ctx.fillRect(-16 * u, -4 * u, 32 * u, 4 * u); ctx.fillStyle = col; D.rrect(ctx, -11 * u, -84 * u, 22 * u, 32 * u, 4 * u); ctx.fill(); ctx.strokeStyle = acc; ctx.lineWidth = 4 * u; ctx.beginPath(); ctx.moveTo(-10 * u, -83 * u); ctx.lineTo(10 * u, -56 * u); ctx.stroke(); }
  else { ctx.strokeStyle = dk('#2a1a22', lt); ctx.lineWidth = 7 * u; for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(s * 5 * u, -46 * u); ctx.lineTo(s * 6 * u, -2 * u); ctx.stroke(); } ctx.fillStyle = col; D.rrect(ctx, -12 * u, -84 * u, 24 * u, 44 * u, 5 * u); ctx.fill(); ctx.fillStyle = acc; ctx.fillRect(-1 * u, -84 * u, 2 * u, 26 * u); }
  // forearms + steel plate at the chest
  ctx.strokeStyle = skin; ctx.lineWidth = 4.6 * u;
  for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(s * 11 * u, -80 * u); ctx.lineTo(s * 12 * u, -62 * u); ctx.lineTo(s * 5 * u, -58 * u); ctx.stroke(); }
  if (!o.noPlate) { ctx.fillStyle = dk('#dfe4ea', lt); ctx.beginPath(); ctx.ellipse(0, -59 * u, 15 * u, 4.5 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = dk('#e0a020', lt); ctx.beginPath(); ctx.ellipse(-4 * u, -61 * u, 5 * u, 2 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = dk('#f4e6c0', lt); ctx.beginPath(); ctx.ellipse(5 * u, -61 * u, 5 * u, 2 * u, 0, 0, Math.PI * 2); ctx.fill(); }
  // head
  ctx.fillStyle = skin; ctx.fillRect(-2.4 * u, -90 * u, 4.8 * u, 7 * u);
  const turn = o.stare ? -0.25 : 0;
  ctx.save(); ctx.translate(0, -95 * u); ctx.rotate(turn);
  ctx.beginPath(); ctx.ellipse(0, 0, 6.2 * u, 7.4 * u, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#140a0a'; ctx.beginPath(); ctx.ellipse(0, -3 * u, 6.6 * u, 4.8 * u, 0, Math.PI, 0); ctx.fill();
  if (saree) { ctx.beginPath(); ctx.ellipse(0, -7 * u, 3.4 * u, 2.6 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#d0102a'; ctx.beginPath(); ctx.arc(0, -1.5 * u, 0.8 * u, 0, Math.PI * 2); ctx.fill(); }
  if (o.stare) for (const s of [-1, 1]) { ctx.fillStyle = '#fff4e6'; ctx.beginPath(); ctx.arc(s * 2.4 * u, -1.5 * u, 1.4 * u, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#140a0a'; ctx.beginPath(); ctx.arc(s * 2.4 * u, -2.2 * u, 0.6 * u, 0, Math.PI * 2); ctx.fill(); }
  else { ctx.strokeStyle = '#140a0a'; ctx.lineWidth = 0.8 * u; ctx.beginPath(); ctx.arc(0, 2 * u, 2.4 * u, 0.2, Math.PI - 0.2); ctx.stroke(); }
  ctx.restore();
  ctx.restore();
}
// the monster. feet at (x,y), height h. o: grin 0..1, chew (mouth open 0..1), lt, plate {x,y} world target for the plate hand
// (default: held at his hip), tilt (head bent under the roof), stoop (0..1 neck bent forward), food (0..1 heaped plate), you (on plate)
function giant(ctx, x, y, h, t, o = {}) {
  const lt = o.lt ?? 1, u = h / 100;
  const jacket = dk('#efe2c4', lt), jacket2 = dk('#cdbb94', lt), trouser = dk('#2a2230', lt), skin = dk('#c9bcb2', lt), rim = dk('#4a1a12', lt);
  const breathe = Math.sin(t * 1.1) * 0.4 * u;
  ctx.save(); ctx.translate(x, y); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  // legs: very long and thin
  for (const s of [-1, 1]) {
    ctx.strokeStyle = rim; ctx.lineWidth = 5.6 * u; ctx.beginPath(); ctx.moveTo(s * 4 * u, -52 * u); ctx.lineTo(s * 5 * u, -2 * u); ctx.stroke();
    ctx.strokeStyle = trouser; ctx.lineWidth = 4.4 * u; ctx.beginPath(); ctx.moveTo(s * 4 * u, -52 * u); ctx.lineTo(s * 5 * u, -2 * u); ctx.stroke();
    ctx.fillStyle = dk('#120a0a', lt); ctx.beginPath(); ctx.ellipse(s * 6 * u, -1 * u, 4.4 * u, 1.6 * u, 0, 0, Math.PI * 2); ctx.fill();
  }
  ctx.translate(0, breathe);
  // Nehru jacket: narrow, too long in the body
  const body = () => { ctx.beginPath(); ctx.moveTo(-7.5 * u, -84 * u); ctx.quadraticCurveTo(-9 * u, -66 * u, -8.5 * u, -48 * u); ctx.lineTo(8.5 * u, -48 * u); ctx.quadraticCurveTo(9 * u, -66 * u, 7.5 * u, -84 * u); ctx.quadraticCurveTo(0, -86 * u, -7.5 * u, -84 * u); ctx.closePath(); };
  body(); ctx.lineWidth = 1.8 * u; ctx.strokeStyle = rim; ctx.stroke(); ctx.fillStyle = jacket; ctx.fill();
  ctx.fillStyle = jacket2; ctx.fillRect(-0.5 * u, -84 * u, 1 * u, 36 * u);
  ctx.fillStyle = dk('#b8862a', lt); for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.arc(1.6 * u, -81 * u + i * 5.5 * u, 0.7 * u, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = dk('#c2142e', lt); ctx.beginPath(); ctx.moveTo(-6 * u, -80 * u); ctx.lineTo(-3 * u, -80 * u); ctx.lineTo(-4.5 * u, -76 * u); ctx.closePath(); ctx.fill();   // pocket square
  // left arm: hangs far too low, past the knee
  for (const [c, w] of [[rim, 5.2], [jacket, 3.6]]) { ctx.strokeStyle = c; ctx.lineWidth = w * u; ctx.beginPath(); ctx.moveTo(-8 * u, -82 * u); ctx.quadraticCurveTo(-12 * u, -55 * u, -11 * u, -22 * u); ctx.stroke(); }
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(-11 * u, -19 * u, 2.2 * u, 3.4 * u, 0, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = skin; ctx.lineWidth = 0.9 * u; for (let f = -1; f <= 1; f++) { ctx.beginPath(); ctx.moveTo(-11 * u + f * u, -17 * u); ctx.lineTo(-11 * u + f * 1.4 * u, -11 * u); ctx.stroke(); }
  // right arm: holding the steel plate out (to o.plate in world coords, else at the hip)
  const sh = [8 * u, -82 * u];
  const tgt = o.plate ? [(o.plate.x - x), (o.plate.y - y - breathe)] : [16 * u, -54 * u];
  const len = Math.hypot(tgt[0] - sh[0], tgt[1] - sh[1]);
  const el = [lerp(sh[0], tgt[0], 0.5) + (tgt[1] - sh[1]) / len * 4 * u * (o.plate ? -1 : 1), lerp(sh[1], tgt[1], 0.5) - (tgt[0] - sh[0]) / len * 4 * u * (o.plate ? -1 : 1)];
  ctx.strokeStyle = rim; ctx.lineWidth = 5.4 * u; ctx.beginPath(); ctx.moveTo(...sh); ctx.lineTo(...el); ctx.lineTo(...tgt); ctx.stroke();
  ctx.strokeStyle = jacket; ctx.lineWidth = 3.8 * u; ctx.beginPath(); ctx.moveTo(...sh); ctx.lineTo(...el); ctx.lineTo(...tgt); ctx.stroke();
  // the plate (in his hand): steel thali with katoris
  const ps = (o.plateS ?? 1) * u;
  ctx.save(); ctx.translate(tgt[0], tgt[1] - 1.5 * ps);
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, 2.5 * ps, 4 * ps, 2.2 * ps, 0, 0, Math.PI * 2); ctx.fill();
  plateDraw(ctx, 0, 0, 16 * ps, lt, { food: o.food ?? 0.15, you: o.you });
  ctx.restore();
  // neck (long) + head
  const st = o.stoop || 0;
  ctx.fillStyle = skin; ctx.save(); ctx.translate(0, -85 * u); ctx.rotate(st * 0.5);
  ctx.fillRect(-1.8 * u, -9 * u, 3.6 * u, 10 * u);
  ctx.translate(0, -15 * u); ctx.rotate(Math.sin(t * 0.9) * 0.04 + (o.tilt || 0));
  ctx.lineWidth = 1.2 * u; ctx.strokeStyle = rim; ctx.fillStyle = skin;
  ctx.beginPath(); ctx.ellipse(0, 0, 5.6 * u, 7.4 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  // oiled side-parted hair
  ctx.fillStyle = '#0d0808'; ctx.beginPath(); ctx.ellipse(0, -3.4 * u, 6 * u, 4.6 * u, 0, Math.PI, 0); ctx.fill(); ctx.beginPath(); ctx.moveTo(-6 * u, -3.4 * u); ctx.quadraticCurveTo(-2 * u, -6.5 * u, 4 * u, -4.6 * u); ctx.lineTo(6 * u, -3 * u); ctx.lineTo(-6 * u, -2.6 * u); ctx.fill();
  // eyes: wide, tiny pupils, always on you
  for (const s of [-1, 1]) { ctx.fillStyle = '#fbf4ea'; ctx.beginPath(); ctx.ellipse(s * 2.3 * u, -0.2 * u, 1.5 * u, 1.3 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#100808'; ctx.beginPath(); ctx.arc(s * 2.3 * u, 0.1 * u, 0.45 * u, 0, Math.PI * 2); ctx.fill(); }
  // thin moustache + the mouth: a polite grin that opens far too wide when he chews
  ctx.fillStyle = '#1a0e0a'; ctx.beginPath(); ctx.ellipse(0, 2.4 * u, 2.4 * u, 0.45 * u, 0, 0, Math.PI * 2); ctx.fill();
  const g = o.grin ?? 0.5, ch = (o.chew || 0) * (0.5 + 0.5 * Math.abs(Math.sin(t * 7)));
  ctx.fillStyle = '#1a0608'; ctx.beginPath(); ctx.moveTo(-4.6 * u, 3.4 * u); ctx.quadraticCurveTo(0, (5.6 + g * 3 + ch * 4) * u, 4.6 * u, 3.4 * u); ctx.quadraticCurveTo(0, (4.2 + g * 0.8) * u, -4.6 * u, 3.4 * u); ctx.fill();
  ctx.fillStyle = '#f4efe6'; for (let i = -4; i <= 4; i++) ctx.fillRect(i * 0.95 * u - 0.32 * u, (3.8 + (1 - Math.abs(i) / 5) * 0.7) * u, 0.64 * u, 0.8 * u);
  if (ch > 0.05) for (let i = -3; i <= 3; i++) ctx.fillRect(i * 0.95 * u - 0.32 * u, (4.6 + g * 2.6 + ch * 3.4 - (1 - Math.abs(i) / 4) * 0.5) * u, 0.64 * u, 0.8 * u);
  ctx.restore();
  ctx.restore();
}
// a steel thali seen at a low angle. r = radius. o.food 0..1 heaped; o.you: you lying on it
function plateDraw(ctx, x, y, r, lt, o = {}) {
  ctx.save(); ctx.translate(x, y);
  ctx.fillStyle = dk('#8a929c', lt); ctx.beginPath(); ctx.ellipse(0, r * 0.08, r, r * 0.32, 0, 0, Math.PI * 2); ctx.fill();
  const g = ctx.createLinearGradient(-r, 0, r, 0); g.addColorStop(0, dk('#c8ced6', lt)); g.addColorStop(0.45, dk('#ffffff', lt)); g.addColorStop(1, dk('#a8b0ba', lt));
  ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(0, 0, r, r * 0.3, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#dfe4ea', lt); ctx.beginPath(); ctx.ellipse(0, 0, r * 0.82, r * 0.24, 0, 0, Math.PI * 2); ctx.fill();
  const f = o.food || 0;
  if (f > 0) {
    const items = [[-0.45, -0.02, '#e0a020'], [0.0, -0.08, '#7a2a10'], [0.45, -0.02, '#f4e6c0'], [-0.2, 0.08, '#c85a1a'], [0.25, 0.1, '#ffd060']];
    items.forEach(([px, py, c], i) => { if (i / items.length > f) return; ctx.fillStyle = dk(c, lt); ctx.beginPath(); ctx.ellipse(px * r, py * r - r * 0.05 * f, r * 0.2, r * (0.07 + 0.05 * f), 0, 0, Math.PI * 2); ctx.fill(); });
  }
  if (o.you) youSmall(ctx, 0, -r * 0.02, r * 1.3, lt, o.you);
  ctx.restore();
}
// you, tiny, lying on the plate (white kurta, catering cap). w = body length. o.you = {wake: 0..1}
function youSmall(ctx, x, y, w, lt, o = {}) {
  ctx.save(); ctx.translate(x, y); const s = w / 100;
  ctx.fillStyle = dk('#f4efe6', lt); ctx.beginPath(); ctx.ellipse(0, -4 * s, 30 * s, 9 * s, 0, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = dk('#2a2230', lt); ctx.lineWidth = 7 * s; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(26 * s, -4 * s); ctx.lineTo(46 * s, -2 * s); ctx.moveTo(26 * s, -6 * s); ctx.lineTo(45 * s, -9 * s); ctx.stroke();
  ctx.fillStyle = dk('#b77a50', lt); ctx.beginPath(); ctx.arc(-38 * s, -7 * s, 9 * s, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#ffffff', lt); ctx.beginPath(); ctx.ellipse(-44 * s, -10 * s, 6 * s, 8 * s, 0.4, 0, Math.PI * 2); ctx.fill();
  const wk = o.wake ?? 1;
  for (const k of [-1, 1]) { ctx.fillStyle = '#fbf4ea'; ctx.beginPath(); ctx.arc(-36 * s, -8 * s + k * 3.2 * s, 2 * s * wk, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#100808'; ctx.beginPath(); ctx.arc(-36.5 * s, -8 * s + k * 3.2 * s, 0.9 * s * wk, 0, Math.PI * 2); ctx.fill(); }
  // a sprig of coriander and a lemon wedge beside you (garnish)
  ctx.fillStyle = dk('#3ca83c', lt); for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.ellipse(10 * s + i * 7 * s, 8 * s, 3 * s, 2 * s, i, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = dk('#ffe14a', lt); ctx.beginPath(); ctx.moveTo(-14 * s, 9 * s); ctx.arc(-14 * s, 9 * s, 7 * s, Math.PI, Math.PI * 2); ctx.fill();
  ctx.restore();
}
// ---------------------------------------------------------------- the counter
const DISHES = [['DAL MAKHANI', '#7a2a10'], ['SHAHI PANEER', '#e88a2a'], ['PULAO', '#f4e6c0'], ['GULAB JAMUN', '#6a1a0a']];
function counter(ctx, t, lt, o = {}) {
  const y0 = o.y ?? CTOP;
  // table cloth + pleated skirt
  ctx.fillStyle = dk('#fff8ec', lt); ctx.fillRect(-600, y0, 2280, 60);
  for (let i = -8; i < 24; i++) { const x = i * 60; ctx.fillStyle = dk(i % 2 ? '#c2142e' : '#ffb21a', lt); ctx.fillRect(x, y0 + 60, 60, 500); ctx.fillStyle = rgba('#000000', 0.14); ctx.fillRect(x + 44, y0 + 60, 16, 500); }
  ctx.fillStyle = dk('#ffe15a', lt); for (let i = -10; i < 30; i++) { ctx.beginPath(); ctx.arc(i * 50, y0 + 64, 12, 0, Math.PI * 2); ctx.fill(); }
  // chafing dishes
  DISHES.forEach(([name, c], i) => {
    const x = 135 + i * 270, y = y0 + 10;
    if (o.burners !== false) { const fl = 0.6 + 0.4 * Math.sin(t * 13 + i * 2); D.glow(ctx, x, y + 50, 70, 'rgba(80,150,255,A)', 0.55 * fl); ctx.fillStyle = `rgba(120,190,255,${0.8 * fl})`; ctx.beginPath(); ctx.ellipse(x, y + 52, 18, 9, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.fillStyle = dk('#9aa2ac', lt); ctx.fillRect(x - 110, y - 30, 220, 58);
    const g = ctx.createLinearGradient(x - 120, 0, x + 120, 0); g.addColorStop(0, dk('#aab2bc', lt)); g.addColorStop(0.4, dk('#ffffff', lt)); g.addColorStop(1, dk('#8a929c', lt));
    ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(x, y - 30, 120, 34, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = dk(c, lt); ctx.beginPath(); ctx.ellipse(x, y - 30, 100, 24, 0, 0, Math.PI * 2); ctx.fill();
    if (i === 3) for (let k = 0; k < 6; k++) { ctx.fillStyle = dk('#4a0e06', lt); ctx.beginPath(); ctx.arc(x - 60 + k * 24, y - 32 + (k % 2) * 8, 13, 0, Math.PI * 2); ctx.fill(); }
    // steam
    if (lt > 0.3) for (let k = 0; k < 3; k++) { const ph = (t * 0.6 + k / 3 + i * 0.2) % 1; D.glow(ctx, x - 30 + k * 30 + Math.sin(t * 2 + k) * 10, y - 60 - ph * 160, 40 + ph * 30, 'rgba(255,255,255,A)', 0.22 * (1 - ph) * lt); }
    ctx.fillStyle = dk('#3a0a12', lt); ctx.font = '22px Serif4'; ctx.textAlign = 'center'; ctx.fillText(name, x, y + 44);
  });
}
// the whole buffet from behind the counter. o: him {x,y,h,...} | null, light, popAt, stare, line (guests on), bulge, counter (false = hide)
function hall(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  const him = o.him;
  tent(ctx, t, lt, { popAt: o.popAt, bulge: o.bulge ?? (him ? clamp(((him.h ?? 1000) - (him.y ?? 1240) + ROOF - 120) / 300) : 0), bx: him ? (him.x ?? 540) : 540 });
  carpet(ctx, t, lt);
  // tables + seated guests at the sides (eating)
  for (const [x, y, s] of [[70, 1240, 1], [1010, 1240, 1]]) { ctx.fillStyle = dk('#fff8ec', lt); ctx.fillRect(x - 120 * s, y - 70, 240 * s, 22); ctx.fillStyle = dk('#c2142e', lt); ctx.fillRect(x - 120 * s, y - 48, 240 * s, 60); }
  if (o.line !== false) {
    const line = [[640, 1215, 300, 5], [470, 1260, 340, 0], [690, 1320, 400, 3], [420, 1400, 470, 6], [700, 1500, 540, 1]];
    if (him) giant(ctx, him.x ?? 540, him.y ?? 1240, him.h ?? 1000, t, { lt: Math.max(lt, him.lt || 0), ...him });
    line.forEach(([x, y, h, sd], i) => guest(ctx, x, y, h, t, sd, { lt: Math.max(lt, o.glow ? 0.08 : 0), stare: o.stare && i < 4 }));
  } else if (him) giant(ctx, him.x ?? 540, him.y ?? 1240, him.h ?? 1000, t, { lt: Math.max(lt, him.lt || 0), ...him });
  if (o.counter !== false) counter(ctx, t, lt, { burners: true });
}
// ---------------------------------------------------------------- close-ups
// your hands serving (POV from above the counter): ladle into a held-out plate. o: plate 'guest' | 'his' (grey long fingers),
// scoop 0..1 (ladle travel), food 0..1, light
function serve(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  // blurred tent behind
  L.blurLayer(ctx, 'bfServeBg' + (o.his ? 'H' : 'G'), 0.08, (x) => { x.save(); x.translate(540, 960); x.scale(1.5, 1.5); x.translate(-540, -700); hall(x, t, { him: o.his ? { x: 540, y: 1240, h: 1260 } : { x: 560, y: 1240, h: 980 }, light: lt }); x.restore(); }, 1);
  ctx.fillStyle = rgba('#000000', 0.15); ctx.fillRect(-300, -300, 1680, 2520);
  // the chafing dish at the bottom
  const g = ctx.createLinearGradient(-200, 0, 1280, 0); g.addColorStop(0, dk('#9aa2ac', lt)); g.addColorStop(0.45, dk('#ffffff', lt)); g.addColorStop(1, dk('#8a929c', lt));
  ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(540, 1820, 640, 220, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#7a2a10', lt); ctx.beginPath(); ctx.ellipse(540, 1820, 560, 170, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#fff2d0', lt); for (let i = 0; i < 7; i++) { ctx.beginPath(); ctx.ellipse(300 + i * 80, 1790 + (i % 2) * 30, 22, 8, 0, 0, Math.PI * 2); ctx.fill(); }
  // the plate held out
  const px = 560, py = 880;
  if (o.his) {
    ctx.strokeStyle = dk('#efe2c4', lt); ctx.lineWidth = 120; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(760, -400); ctx.lineTo(700, 820); ctx.stroke();
    ctx.fillStyle = dk('#c9bcb2', lt); ctx.beginPath(); ctx.ellipse(690, 930, 120, 70, 0.2, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = dk('#c9bcb2', lt); ctx.lineWidth = 34; for (let f = 0; f < 4; f++) { ctx.beginPath(); ctx.moveTo(620 + f * 40, 960); ctx.lineTo(560 + f * 46, 1040); ctx.lineTo(520 + f * 50, 1110); ctx.lineTo(500 + f * 52, 1150); ctx.stroke(); ctx.fillStyle = dk('#9a8e86', lt); ctx.beginPath(); ctx.arc(560 + f * 46, 1040, 9, 0, Math.PI * 2); ctx.fill(); }
  } else {
    ctx.strokeStyle = dk('#e0206a', lt); ctx.lineWidth = 110; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(220, -300); ctx.lineTo(330, 820); ctx.stroke();
    ctx.fillStyle = dk('#a8703e', lt); ctx.beginPath(); ctx.ellipse(350, 900, 90, 60, -0.3, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = dk('#ffd23a', lt); ctx.lineWidth = 16; ctx.beginPath(); ctx.ellipse(330, 830, 70, 24, -0.3, 0, Math.PI * 2); ctx.stroke();
  }
  plateDraw(ctx, px, py, 330, lt, { food: o.food ?? 0.4 });
  // your hand with the ladle (white kurta sleeve from bottom right)
  const k = E.inOut(clamp(o.scoop ?? 0));
  const lx = lerp(760, 600, k), ly = lerp(1700, 860, k);
  ctx.fillStyle = dk('#f2ede4', lt); ctx.save(); ctx.translate(lx + 260, ly + 420); ctx.rotate(-0.5); ctx.fillRect(-90, 0, 180, 900); ctx.restore();
  ctx.fillStyle = dk('#9a6440', lt); ctx.beginPath(); ctx.ellipse(lx + 230, ly + 360, 90, 120, -0.5, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = dk('#c8ced6', lt); ctx.lineWidth = 26; ctx.beginPath(); ctx.moveTo(lx + 230, ly + 340); ctx.lineTo(lx + 20, ly + 40); ctx.stroke();
  const lg = ctx.createRadialGradient(lx, ly, 10, lx, ly, 110); lg.addColorStop(0, dk('#ffffff', lt)); lg.addColorStop(1, dk('#8a929c', lt));
  ctx.fillStyle = lg; ctx.beginPath(); ctx.ellipse(lx, ly, 110, 70, -0.2, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#7a2a10', lt); ctx.beginPath(); ctx.ellipse(lx, ly - 6, 88, 50, -0.2, 0, Math.PI * 2); ctx.fill();
}
// the rules, written on the back of a catering menu card by the head halwai
function note(ctx, t, o = {}) {
  ctx.save(); ctx.translate(o.x ?? 560, o.y ?? 930); ctx.scale(o.s ?? 1, o.s ?? 1); ctx.rotate(o.rot ?? -0.05);
  ctx.fillStyle = 'rgba(0,0,0,0.4)'; ctx.fillRect(-350, -220, 720, 470);
  const pg = ctx.createLinearGradient(-360, 0, 360, 0); pg.addColorStop(0, '#fff6e0'); pg.addColorStop(0.7, '#ffe6b8'); pg.addColorStop(1, '#d8b07a');
  ctx.fillStyle = pg; ctx.beginPath(); ctx.moveTo(-360, -240); ctx.lineTo(350, -228); ctx.lineTo(360, 220); ctx.lineTo(-350, 236); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = '#c2142e'; ctx.lineWidth = 6; ctx.strokeRect(-330, -210, 670, 420);
  // a turmeric thumbprint
  ctx.fillStyle = 'rgba(230,160,20,0.35)'; ctx.beginPath(); ctx.ellipse(260, -150, 34, 44, 0.4, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#2a0a0a'; ctx.font = '58px Serif4i'; ctx.textAlign = 'left';
  const a1 = clamp((t - (o.l1 || 0)) / 0.25), a2 = clamp((t - (o.l2 || 0)) / 0.25);
  ctx.globalAlpha = 0.25 + 0.75 * a1; ctx.fillText('1. No guest leaves', -310, -95); ctx.fillText('    hungry.', -310, -32);
  ctx.globalAlpha = 0.25 + 0.75 * a2; ctx.fillStyle = '#9a0a1a'; ctx.fillText('2. Never give him', -310, 50); ctx.fillText('    seconds.', -310, 112);
  ctx.globalAlpha = 0.8; ctx.font = '36px Serif4i'; ctx.fillStyle = '#5a1a18'; ctx.fillText('— Halwai ji', 80, 190);
  ctx.globalAlpha = 1; ctx.restore();
}
// white catering cap over Wd8.myFace (origin 560,980)
function cap(ctx, lt = 1) {
  ctx.save(); ctx.translate(560, 980);
  ctx.fillStyle = dk('#fbf8f2', lt); ctx.beginPath(); ctx.moveTo(-270, -250); ctx.quadraticCurveTo(-240, -470, 0, -480); ctx.quadraticCurveTo(250, -470, 275, -240); ctx.quadraticCurveTo(0, -300, -270, -250); ctx.fill();
  ctx.fillStyle = dk('#c2142e', lt); ctx.beginPath(); ctx.moveTo(-272, -250); ctx.quadraticCurveTo(0, -300, 276, -240); ctx.lineTo(278, -205); ctx.quadraticCurveTo(0, -262, -274, -214); ctx.closePath(); ctx.fill();
  ctx.restore();
}
// close: his head pressed up into the shamiana, the fabric stretched over it, garlands caught on his ears
function headRoof(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  ctx.save(); ctx.translate(540, 960); ctx.scale(2.6, 2.6); ctx.translate(-540, -330);
  tent(ctx, t, lt, { bulge: o.bulge ?? 1, bx: 540 });
  ctx.restore();
  ctx.save(); ctx.translate(540, 1020); const s = 16; ctx.scale(s, s);
  giant(ctx, 0, 100, 100, t, { lt, grin: o.grin ?? 0.6, chew: o.chew || 0, tilt: o.tilt ?? 0.25, plate: null });
  ctx.restore();
  // fabric draped over the top of his head
  ctx.save(); ctx.globalAlpha = 0.92;
  const fg = ctx.createLinearGradient(0, -200, 0, 620); fg.addColorStop(0, dk('#e8481c', lt)); fg.addColorStop(1, dk('#ffc23a', lt));
  ctx.fillStyle = fg; ctx.beginPath(); ctx.moveTo(-300, -300); ctx.lineTo(1380, -300); ctx.lineTo(1380, 260); ctx.quadraticCurveTo(900, 340, 760, 520); ctx.quadraticCurveTo(560, 400, 330, 520); ctx.quadraticCurveTo(180, 330, -300, 260); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = rgba('#5a0a0a', 0.4); ctx.lineWidth = 10; for (let k = 0; k < 6; k++) { ctx.beginPath(); ctx.moveTo(-100 + k * 240, -200); ctx.quadraticCurveTo(300 + k * 100, 200, 540 + (k - 2.5) * 60, 470); ctx.stroke(); }
  ctx.restore();
  bulbs(ctx, t + 2, lt, {});
}
// the aunty who shouts "give him more!" (bust), blurred buffet behind
function aunty(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  L.blurLayer(ctx, 'bfAuntyBg', 0.08, (x) => { x.save(); x.translate(540, 960); x.scale(1.3, 1.3); x.translate(-540, -900); hall(x, t, { him: { x: 760, y: 1240, h: 1300 } }); x.restore(); }, 1);
  const sh = clamp((t - (o.shout || 0)) / 0.2);
  ctx.save(); ctx.translate(560, 1150 + Math.sin(t * 9) * 6 * sh); ctx.scale(1.25, 1.25);
  // arm pointing at the giant (off right), bangles
  ctx.strokeStyle = '#a8703e'; ctx.lineWidth = 46; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(150, 240); ctx.lineTo(260 + sh * 40, lerp(260, -40, sh)); ctx.stroke();
  for (let k = 0; k < 4; k++) { ctx.strokeStyle = k % 2 ? '#ffd23a' : '#d0102a'; ctx.lineWidth = 10; const bx = lerp(205, 240 + sh * 20, 0.6), by = lerp(250, 120 - sh * 60, 0.6); ctx.beginPath(); ctx.ellipse(bx + k * 6, by + k * 10, 26, 10, -0.8, 0, Math.PI * 2); ctx.stroke(); }
  ctx.fillStyle = dk('#2fae5e', lt); ctx.beginPath(); ctx.moveTo(-230, 760); ctx.bezierCurveTo(-230, 300, -150, 170, 0, 160); ctx.bezierCurveTo(150, 170, 230, 300, 230, 760); ctx.fill();
  ctx.fillStyle = dk('#ff4a8a', lt); ctx.beginPath(); ctx.moveTo(-60, 170); ctx.lineTo(60, 170); ctx.lineTo(220, 520); ctx.lineTo(150, 560); ctx.closePath(); ctx.fill();
  // her plate, heaped
  ctx.save(); ctx.translate(-120, 420); plateDraw(ctx, 0, 0, 150, lt, { food: 1 }); ctx.restore();
  ctx.fillStyle = '#a8703e'; ctx.fillRect(-36, 100, 72, 80);
  ctx.beginPath(); ctx.ellipse(0, 20, 108, 128, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#120808'; ctx.beginPath(); ctx.ellipse(0, -40, 116, 86, 0, Math.PI, 0); ctx.fill(); ctx.beginPath(); ctx.arc(0, -120, 40, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#2fae5e', lt); ctx.beginPath(); ctx.moveTo(-130, -30); ctx.quadraticCurveTo(0, -190, 130, -30); ctx.lineTo(150, 140); ctx.lineTo(118, 140); ctx.quadraticCurveTo(110, -60, 0, -70); ctx.quadraticCurveTo(-110, -60, -118, 140); ctx.lineTo(-150, 140); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#d0102a'; ctx.beginPath(); ctx.arc(0, -18, 10, 0, Math.PI * 2); ctx.fill();
  for (const s2 of [-1, 1]) { ctx.fillStyle = '#efe6da'; ctx.beginPath(); ctx.ellipse(s2 * 40, 12, 20, 14, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#1a0c06'; ctx.beginPath(); ctx.arc(s2 * 40 + 6, 12, 8, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = '#3a0a0a'; ctx.beginPath(); ctx.ellipse(0, 78, 34, 10 + sh * 30, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#ffd23a'; for (const s2 of [-1, 1]) { ctx.beginPath(); ctx.arc(s2 * 108, 60, 16, 0, Math.PI * 2); ctx.fill(); }
  ctx.restore();
}
// POV in the dark: the long grey hand closing round you from above and lifting; the counter dropping away below
function lift(ctx, t, o = {}) {
  const g = clamp(o.grab || 0), up = E.inOut(clamp(o.lift || 0));
  ctx.fillStyle = DARK; ctx.fillRect(-300, -300, 1680, 2520);
  ctx.save(); ctx.translate(0, up * 700);
  counter(ctx, t, 0.08, { y: 1200 });
  ctx.restore();
  // your own hands still holding the ladle, dropping it
  ctx.save(); ctx.translate(0, up * 500);
  ctx.fillStyle = '#4a4440'; ctx.save(); ctx.translate(780, 1500); ctx.rotate(-0.4); ctx.fillRect(-80, 0, 160, 800); ctx.restore();
  ctx.fillStyle = '#4a3020'; ctx.beginPath(); ctx.ellipse(740, 1460, 80, 104, -0.4, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
  // the hand: fingers far too long, wrapping in from both sides
  const k = E.out(g);
  ctx.strokeStyle = '#6a6058'; ctx.lineCap = 'round';
  for (let f = 0; f < 4; f++) {
    const s = f < 2 ? -1 : 1, yy = 700 + f * 180;
    ctx.lineWidth = 70;
    ctx.beginPath(); ctx.moveTo(540 + s * 900, yy - 200); ctx.lineTo(lerp(540 + s * 900, 540 + s * 380, k), yy); ctx.lineTo(lerp(540 + s * 900, 540 + s * 120, k), yy + 90); ctx.stroke();
    ctx.fillStyle = '#4a423c'; ctx.beginPath(); ctx.arc(lerp(540 + s * 900, 540 + s * 380, k), yy, 16, 0, Math.PI * 2); ctx.fill();
  }
  ctx.strokeStyle = '#5a524a'; ctx.lineWidth = 110; ctx.beginPath(); ctx.moveTo(-200, 300); ctx.lineTo(lerp(-200, 260, k), 520); ctx.stroke();
}
// the steel plate from above, big, you lying on it among puris and katoris; his fingers at the rim; o.face: his face looming above
function plateTop(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  const bg = ctx.createRadialGradient(540, 960, 200, 540, 960, 1200); bg.addColorStop(0, dk('#c2142e', lt)); bg.addColorStop(1, dk('#5a0a14', lt));
  ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  for (let i = 0; i < 18; i++) D.glow(ctx, hash(i * 3.3) * 1200 - 60, hash(i * 6.1) * 1900, 50 + hash(i) * 50, 'rgba(255,214,130,A)', 0.35 * lt);
  // round thali, top view
  const R = 470;
  const pg = ctx.createRadialGradient(470, 900, 40, 540, 980, R); pg.addColorStop(0, dk('#ffffff', lt)); pg.addColorStop(0.7, dk('#cfd5dc', lt)); pg.addColorStop(1, dk('#8a929c', lt));
  ctx.fillStyle = dk('#7a828c', lt); ctx.beginPath(); ctx.arc(540, 990, R + 14, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = pg; ctx.beginPath(); ctx.arc(540, 980, R, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = dk('#a8b0ba', lt); ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(540, 980, R - 50, 0, Math.PI * 2); ctx.stroke();
  // katoris round the rim
  [['#7a2a10', -2.4], ['#e88a2a', -1.6], ['#f4e6c0', -0.8], ['#6a1a0a', 2.2]].forEach(([c, a]) => { const x = 540 + Math.cos(a) * 330, y = 980 + Math.sin(a) * 330; ctx.fillStyle = dk('#b8c0ca', lt); ctx.beginPath(); ctx.arc(x, y, 92, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = dk(c, lt); ctx.beginPath(); ctx.arc(x, y, 74, 0, Math.PI * 2); ctx.fill(); });
  // puris
  for (let i = 0; i < 3; i++) { ctx.fillStyle = dk('#e8b45a', lt); ctx.beginPath(); ctx.ellipse(300 + i * 40, 1240 - i * 30, 110, 92, 0.3, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = dk('#c88a3a', lt); ctx.beginPath(); ctx.ellipse(300 + i * 40, 1240 - i * 30, 60, 46, 0.3, 0, Math.PI * 2); ctx.fill(); }
  // you, lying across the middle, looking up
  youTop(ctx, 600, 1000, 1, lt, t, o);
  // his fingers on the rim
  if (o.fingers !== false) { ctx.strokeStyle = dk('#c9bcb2', lt); ctx.lineCap = 'round'; ctx.lineWidth = 52; for (let f = 0; f < 4; f++) { ctx.beginPath(); ctx.moveTo(1180, 1180 + f * 90); ctx.lineTo(980, 1160 + f * 70); ctx.lineTo(930, 1140 + f * 60); ctx.stroke(); } }
}
// you seen from above, lying on your back: s scale. o.look: eye direction; o.fear
function youTop(ctx, x, y, s, lt, t, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(-0.25);
  ctx.fillStyle = rgba('#000000', 0.25); ctx.beginPath(); ctx.ellipse(20, 20, 330, 120, 0, 0, Math.PI * 2); ctx.fill();
  // legs
  ctx.strokeStyle = dk('#e8e2d6', lt); ctx.lineWidth = 70; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(60, -30); ctx.lineTo(300, -60); ctx.moveTo(60, 30); ctx.lineTo(300, 50); ctx.stroke();
  ctx.fillStyle = dk('#2a2230', lt); for (const yy of [-60, 50]) { ctx.beginPath(); ctx.ellipse(320, yy, 30, 44, 0, 0, Math.PI * 2); ctx.fill(); }
  // kurta body
  ctx.fillStyle = dk('#fbf8f2', lt); D.rrect(ctx, -170, -95, 260, 190, 60); ctx.fill();
  ctx.strokeStyle = dk('#d8d0c2', lt); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-160, 0); ctx.lineTo(80, 0); ctx.stroke();
  // arms
  ctx.strokeStyle = dk('#fbf8f2', lt); ctx.lineWidth = 56; ctx.beginPath(); ctx.moveTo(-130, -90); ctx.lineTo(-30, -170); ctx.moveTo(-130, 90); ctx.lineTo(-40, 170); ctx.stroke();
  ctx.fillStyle = dk('#b77a50', lt); for (const yy of [-180, 180]) { ctx.beginPath(); ctx.arc(-25, yy, 30, 0, Math.PI * 2); ctx.fill(); }
  // head + cap
  ctx.fillStyle = dk('#b77a50', lt); ctx.beginPath(); ctx.arc(-250, 0, 95, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#fbf8f2', lt); ctx.beginPath(); ctx.arc(-300, 0, 92, Math.PI * 0.5, Math.PI * 1.5); ctx.fill();
  ctx.fillStyle = dk('#c2142e', lt); ctx.fillRect(-300, -92, 18, 184);
  const f = o.fear ?? 1, lk = o.look ?? 0;
  for (const k of [-1, 1]) { ctx.fillStyle = '#fbf4ea'; ctx.beginPath(); ctx.ellipse(-230, k * 34, 22 + f * 6, 18 + f * 6, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#100808'; ctx.beginPath(); ctx.arc(-230 + lk * 8, k * 34, 9, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = '#2a0e08'; ctx.beginPath(); ctx.ellipse(-180, 0, 14 + f * 8, 22 + f * 10, 0, 0, Math.PI * 2); ctx.fill();
  // garnish on your chest
  ctx.fillStyle = dk('#3ca83c', lt); for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.ellipse(-60 + i * 26, -20 + (i % 2) * 30, 14, 9, i, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = dk('#ffe14a', lt); ctx.beginPath(); ctx.moveTo(40, 40); ctx.arc(40, 40, 36, Math.PI, Math.PI * 2); ctx.fill();
  ctx.restore();
}
// his face, huge, looming down over the plate (low angle), mouth opening
function faceDown(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, dk('#ffc23a', lt)); bg.addColorStop(1, dk('#c2142e', lt));
  ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  ctx.save(); ctx.translate(540, 960); ctx.scale(1.6, 1.6); ctx.translate(-540, -300); tent(ctx, t, lt, { bulge: 1 }); ctx.restore();
  ctx.save(); ctx.translate(540, 3650); const s = 30; ctx.scale(s, s);
  giant(ctx, 0, 0, 100, t, { lt, grin: o.grin ?? 1, chew: o.chew || 0, tilt: 0, plate: { x: 0, y: -70 }, plateS: 0.9, food: 0, you: { wake: 1 } });
  ctx.restore();
}
module.exports = { hall, tent, bulbs, carpet, guest, giant, plateDraw, youSmall, counter, serve, note, cap, headRoof, aunty, lift, plateTop, youTop, faceDown, BEAT, beatK, dk, FLOOR, ROOF, CTOP, DARK };
