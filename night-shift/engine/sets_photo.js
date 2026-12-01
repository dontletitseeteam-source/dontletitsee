// NIGHT SHIFT S2 Ep 8 (season finale) — the wedding family photo. Built on the Season 1 Ep 8 wedding hall (sets_wedding.js):
// marigold + crimson + tungsten gold, now with the whole family lined up on the stage in saturated wedding colours, and
// HIM: the relative behind the couple, so tall his head is above the backdrop, long arms resting on the couple's shoulders,
// an old camera on a strap on his chest (the last photographer). Lights-off = teal moonlight + camera-flash strobes.
const D = require('./draw');
const L = require('./look4');
const Wd8 = require('./sets_wedding');
const { createCanvas } = require('@napi-rs/canvas');
const { clamp, lerp, E, hash } = D;
const { mix, rgba } = L;

const STAGE_FEET = 1002;
const DARK = '#16222e';
const dk = (c, lt) => mix(c, DARK, (1 - lt) * 0.85);
// the family, left to right: x, height, clothes, accent (dupatta/stole), skin, saree?
const FAM = [
  { x: 205, h: 150, col: '#f2a20c', acc: '#c81a30', skin: '#9a6440', kid: true },
  { x: 268, h: 252, col: '#d81b72', acc: '#f0b443', skin: '#a8714a', saree: true },
  { x: 334, h: 272, col: '#eae0c8', acc: '#e3a53c', skin: '#8a5638' },
  { x: 404, h: 240, col: '#1f8a9a', acc: '#f0b443', skin: '#9a6440', saree: true, old: true },
  { x: 482, h: 252, col: '#b3161e', acc: '#f0b443', skin: '#b07a50', saree: true, bride: true },
  { x: 598, h: 276, col: '#f3e6c4', acc: '#c81a30', skin: '#8a5638', groom: true },
  { x: 672, h: 262, col: '#7a2a9a', acc: '#ffc23a', skin: '#a8714a', saree: true },
  { x: 740, h: 268, col: '#2e7d4a', acc: '#eae0c8', skin: '#7a4a30' },
  { x: 806, h: 156, col: '#2a8ad8', acc: '#f2a20c', skin: '#9a6440', kid: true },
  { x: 868, h: 246, col: '#ff7a1c', acc: '#b3161e', skin: '#a8714a', saree: true },
];
const BRIDE = FAM[4], GROOM = FAM[5];
const shoulder = (f) => [f.x, STAGE_FEET - f.h * 0.79];

// one relative, feet at (x,y). o: lt, look (-1..1 eye dir), up (0..1 eyes up), smile, blink
function relative(ctx, f, t, o = {}) {
  const lt = o.lt ?? 1, h = f.h, u = h / 100, x = f.x, y = STAGE_FEET;
  const col = dk(f.col, lt), acc = dk(f.acc, lt), skin = dk(f.skin, lt);
  ctx.save(); ctx.translate(x, y);
  const sway = Math.sin(t * 1.1 + x) * 0.25 * u;
  ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.beginPath(); ctx.ellipse(0, 0, 16 * u, 2.4 * u, 0, 0, Math.PI * 2); ctx.fill();
  // lower body: saree / lehenga flare, or kurta + churidar
  ctx.fillStyle = col;
  if (f.saree) { ctx.beginPath(); ctx.moveTo(-10 * u, -50 * u); ctx.bezierCurveTo(-13 * u, -25 * u, -16 * u, -8 * u, -17 * u, 0); ctx.lineTo(17 * u, 0); ctx.bezierCurveTo(16 * u, -8 * u, 13 * u, -25 * u, 10 * u, -50 * u); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = acc; ctx.lineWidth = 1.6 * u; ctx.beginPath(); ctx.moveTo(-17 * u, -1.5 * u); ctx.lineTo(17 * u, -1.5 * u); ctx.stroke(); }
  else { ctx.fillStyle = dk('#efe6d6', lt); ctx.fillRect(-7 * u, -36 * u, 5.5 * u, 36 * u); ctx.fillRect(1.5 * u, -36 * u, 5.5 * u, 36 * u);
    ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-11 * u, -80 * u); ctx.lineTo(-13 * u, -30 * u); ctx.lineTo(13 * u, -30 * u); ctx.lineTo(11 * u, -80 * u); ctx.closePath(); ctx.fill(); }
  // torso
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-11 * u, -79 * u + sway); ctx.quadraticCurveTo(-12.5 * u, -62 * u, -10 * u, -48 * u); ctx.lineTo(10 * u, -48 * u); ctx.quadraticCurveTo(12.5 * u, -62 * u, 11 * u, -79 * u + sway); ctx.quadraticCurveTo(0, -83 * u, -11 * u, -79 * u + sway); ctx.fill();
  // dupatta / stole across the chest
  ctx.strokeStyle = acc; ctx.lineWidth = 3.2 * u; ctx.beginPath(); ctx.moveTo(-9 * u, -80 * u); ctx.quadraticCurveTo(0, -62 * u, 10 * u, -50 * u); ctx.stroke();
  if (f.groom) { for (let i = 0; i <= 16; i++) { const a = Math.PI * (0.08 + 0.84 * i / 16); ctx.fillStyle = dk(i % 3 ? '#ff9d1c' : '#ffc23a', lt); ctx.beginPath(); ctx.arc(Math.cos(a) * 9.5 * u, -80 * u + Math.sin(a) * 24 * u, 2.1 * u, 0, Math.PI * 2); ctx.fill(); } }
  // arms (hanging, hands together for the photo)
  ctx.strokeStyle = col; ctx.lineCap = 'round'; ctx.lineWidth = 5 * u;
  for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(s * 10 * u, -77 * u); ctx.quadraticCurveTo(s * 13 * u, -60 * u, s * 4 * u, -52 * u); ctx.stroke(); }
  ctx.fillStyle = skin; ctx.beginPath(); ctx.arc(0, -51 * u, 3 * u, 0, Math.PI * 2); ctx.fill();
  // neck + head
  ctx.fillStyle = skin; ctx.fillRect(-2.6 * u, -86 * u, 5.2 * u, 7 * u);
  const hx = (o.tilt || 0) * 2 * u;
  ctx.beginPath(); ctx.ellipse(hx, -92 * u, 6.2 * u, 7.6 * u, 0, 0, Math.PI * 2); ctx.fill();
  // hair (bun / grey for the old, sehra for the groom, veil for the bride)
  ctx.fillStyle = f.old ? dk('#cfc8bc', lt) : dk('#0c0807', lt);
  ctx.beginPath(); ctx.ellipse(hx, -96 * u, 6.6 * u, 4.6 * u, 0, Math.PI, 0); ctx.fill();
  if (f.saree && !f.kid) { ctx.fillStyle = acc; ctx.globalAlpha = 0.85; ctx.beginPath(); ctx.moveTo(hx - 7.5 * u, -86 * u); ctx.quadraticCurveTo(hx - 8 * u, -102 * u, hx, -101 * u); ctx.quadraticCurveTo(hx + 8 * u, -102 * u, hx + 7.5 * u, -86 * u); ctx.lineTo(hx + 6 * u, -95 * u); ctx.quadraticCurveTo(hx, -99 * u, hx - 6 * u, -95 * u); ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1; }
  if (f.bride) { ctx.fillStyle = dk('#d42a30', lt); ctx.globalAlpha = 0.9; ctx.beginPath(); ctx.moveTo(hx - 8 * u, -80 * u); ctx.quadraticCurveTo(hx - 9 * u, -104 * u, hx, -103 * u); ctx.quadraticCurveTo(hx + 9 * u, -104 * u, hx + 8 * u, -80 * u); ctx.lineTo(hx + 6.5 * u, -94 * u); ctx.quadraticCurveTo(hx, -100 * u, hx - 6.5 * u, -94 * u); ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1;
    D.glow(ctx, hx, -99 * u, 3 * u, 'rgba(255,226,150,A)', 0.6 * lt); }
  if (f.groom) { ctx.fillStyle = dk('#e8a83a', lt); ctx.beginPath(); ctx.ellipse(hx, -99 * u, 7.4 * u, 4.4 * u, 0, Math.PI, 0); ctx.fill(); ctx.fillRect(hx - 7.4 * u, -99.5 * u, 14.8 * u, 2.4 * u);
    ctx.strokeStyle = dk('#fff2d8', lt); ctx.lineWidth = 0.8 * u; ctx.beginPath(); ctx.moveTo(hx + 3 * u, -103 * u); ctx.quadraticCurveTo(hx + 6 * u, -110 * u, hx + 8 * u, -108 * u); ctx.stroke(); }
  // face: eyes (look/up), smile
  const lk = (o.look || 0) * 1.3 * u, up = (o.up || 0) * 1.6 * u, bl = o.blink ? 0.2 : 1;
  for (const s of [-1, 1]) { ctx.fillStyle = rgba('#fff4e6', 0.95); ctx.beginPath(); ctx.ellipse(hx + s * 2.4 * u, -92.5 * u, 1.25 * u, 0.95 * u * bl, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#1a0d08'; ctx.beginPath(); ctx.arc(hx + s * 2.4 * u + lk, -92.5 * u - up * 0.5, 0.6 * u, 0, Math.PI * 2); ctx.fill(); }
  if (o.smile !== false) { ctx.strokeStyle = 'rgba(40,14,8,0.85)'; ctx.lineWidth = 0.7 * u; ctx.beginPath(); ctx.arc(hx, -89.5 * u, 2.2 * u, 0.2 * Math.PI, 0.8 * Math.PI); ctx.stroke(); }
  else { ctx.fillStyle = 'rgba(40,14,8,0.85)'; ctx.beginPath(); ctx.ellipse(hx, -88 * u, 1 * u, 1.2 * u, 0, 0, Math.PI * 2); ctx.fill(); }
  ctx.restore();
}

// HIM (or YOU at the end): feet hidden behind the family at (x, y), total height h. o: lt, tilt (head), hands ('shoulders'|'down'|'camera'),
// you (khaki vest, your face, scared), vest (him wearing your vest), cam (old camera on his chest), bend (0..1 head lowers + forward)
function tall(ctx, x, y, h, t, o = {}) {
  const lt = o.lt ?? 1, u = h / 100;
  const you = !!o.you;
  const suit = dk(you || o.vest ? '#8a7a52' : '#4a1420', lt), suit2 = dk(you || o.vest ? '#6a5c3a' : '#2a0a10', lt);
  const shirt = dk(you || o.vest ? '#2b2a33' : '#e3a53c', lt), skin = dk(you ? '#8a5638' : '#b5aba0', lt);
  const shY = y - 80 * u, breathe = Math.sin(t * 1.2) * 0.3 * u;
  ctx.save();
  // long body (achkan / vest): narrow, too long
  const g = ctx.createLinearGradient(x - 8 * u, 0, x + 8 * u, 0); g.addColorStop(0, suit2); g.addColorStop(0.5, suit); g.addColorStop(1, suit2);
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x - 9.5 * u, shY + 1.5 * u + breathe); ctx.lineTo(x - 7 * u, y - 30 * u); ctx.lineTo(x + 7 * u, y - 30 * u); ctx.lineTo(x + 9.5 * u, shY + 1.5 * u + breathe);
  ctx.quadraticCurveTo(x, shY - 2.5 * u, x - 9.5 * u, shY + 1.5 * u + breathe); ctx.fill();
  ctx.fillStyle = shirt; ctx.beginPath(); ctx.moveTo(x - 1.6 * u, shY); ctx.lineTo(x, shY + 14 * u); ctx.lineTo(x + 1.6 * u, shY); ctx.fill();
  if (you || o.vest) { ctx.strokeStyle = dk('#4a3e24', lt); ctx.lineWidth = 0.5 * u; for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { ctx.strokeRect(x + s * 3.6 * u - 2 * u, shY + 10 * u + i * 7 * u, 4 * u, 4.5 * u); } }
  else { ctx.fillStyle = dk('#e3a53c', lt); for (let i = 0; i < 9; i++) { ctx.beginPath(); ctx.arc(x + 0.2 * u, shY + 4 * u + i * 4.5 * u, 0.5 * u, 0, Math.PI * 2); ctx.fill(); } }
  // camera strap + old camera on the chest (the last photographer)
  if (o.cam !== false && !you) {
    ctx.strokeStyle = dk('#c9a46a', lt); ctx.lineWidth = 0.55 * u; ctx.beginPath(); ctx.moveTo(x - 4.5 * u, shY + 1 * u); ctx.lineTo(x - 2.5 * u, shY + 17 * u); ctx.moveTo(x + 4.5 * u, shY + 1 * u); ctx.lineTo(x + 2.5 * u, shY + 17 * u); ctx.stroke();
    ctx.fillStyle = dk('#18161a', lt); D.rrect(ctx, x - 4 * u, shY + 16 * u, 8 * u, 5.2 * u, 0.8 * u); ctx.fill();
    ctx.fillStyle = dk('#3a3a44', lt); ctx.beginPath(); ctx.arc(x, shY + 18.8 * u, 1.9 * u, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = rgba('#cfe6ff', 0.5 + 0.3 * lt); ctx.beginPath(); ctx.arc(x - 0.5 * u, shY + 18.3 * u, 0.6 * u, 0, Math.PI * 2); ctx.fill();
  }
  // arms: long, jointed; hands on the couple's shoulders (or hanging / holding your camera)
  const arm = (s) => {
    const sx = x + s * 8.6 * u, sy = shY + 1.5 * u + breathe;
    let hx, hy, ex, ey;
    if (o.hands === 'down') { hx = x + s * 9 * u; hy = y - 26 * u; ex = x + s * 10.5 * u; ey = shY + 28 * u; }
    else if (o.hands === 'camera') { hx = x + s * 3 * u; hy = shY + 30 * u; ex = x + s * 12 * u; ey = shY + 22 * u; }
    else { const [bx, by] = shoulder(s < 0 ? BRIDE : GROOM); hx = bx + s * 2; hy = by - 4; ex = x + s * 15 * u; ey = shY + 26 * u + Math.sin(t * 0.9 + s) * 0.4 * u; }
    ctx.strokeStyle = suit2; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 3.1 * u;
    ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(ex, ey); ctx.lineTo(hx, hy - 3 * u); ctx.stroke();
    // long pale hand, fingers curl over the shoulder
    ctx.strokeStyle = skin; ctx.lineWidth = 0.9 * u;
    for (let f = -2; f <= 1; f++) { ctx.beginPath(); ctx.moveTo(hx + f * 0.8 * u, hy - 3 * u); ctx.quadraticCurveTo(hx + f * 1.1 * u - s * 1.5 * u, hy + 1 * u, hx + f * 0.9 * u - s * 0.5 * u, hy + 4.5 * u + Math.abs(f) * 0.3 * u); ctx.stroke(); }
    ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(hx, hy - 3.5 * u, 1.7 * u, 2.2 * u, 0, 0, Math.PI * 2); ctx.fill();
  };
  arm(-1); arm(1);
  if (o.hands === 'camera') { ctx.fillStyle = dk('#141318', lt); D.rrect(ctx, x - 6 * u, shY + 25 * u, 12 * u, 8 * u, 1 * u); ctx.fill(); ctx.fillStyle = dk('#2a2a34', lt); ctx.beginPath(); ctx.arc(x, shY + 29 * u, 3 * u, 0, Math.PI * 2); ctx.fill(); }
  // long neck + head (tilted; bend lowers it forward)
  const bend = o.bend || 0;
  ctx.fillStyle = skin; ctx.beginPath(); ctx.moveTo(x - 2 * u, shY + 1 * u); ctx.lineTo(x - 1.7 * u, shY - 10 * u); ctx.lineTo(x + 1.7 * u, shY - 10 * u); ctx.lineTo(x + 2 * u, shY + 1 * u); ctx.fill();
  ctx.save(); ctx.translate(x, shY - 10 * u); ctx.rotate((o.tilt || 0) + bend * 0.3);
  const hr = 5.4 * u;
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, -hr * 1.05, hr * 0.86, hr * 1.12, 0, 0, Math.PI * 2); ctx.fill();
  const sh = ctx.createLinearGradient(-hr, 0, hr, 0); sh.addColorStop(0, 'rgba(0,0,0,0.35)'); sh.addColorStop(0.55, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,0.25)');
  ctx.fillStyle = sh; ctx.beginPath(); ctx.ellipse(0, -hr * 1.05, hr * 0.86, hr * 1.12, 0, 0, Math.PI * 2); ctx.fill();
  // neat side-parted hair
  ctx.fillStyle = dk('#0b0807', lt); ctx.beginPath(); ctx.moveTo(-hr * 0.9, -hr * 1.1); ctx.bezierCurveTo(-hr, -hr * 2.35, hr, -hr * 2.35, hr * 0.9, -hr * 1.2); ctx.quadraticCurveTo(hr * 0.2, -hr * 1.75, -hr * 0.9, -hr * 1.1); ctx.fill();
  if (you) { // your face: wide scared eyes, open mouth
    for (const s of [-1, 1]) { ctx.fillStyle = '#f3ece2'; ctx.beginPath(); ctx.ellipse(s * hr * 0.33, -hr * 1.05, hr * 0.2, hr * 0.17, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#120804'; ctx.beginPath(); ctx.arc(s * hr * 0.33, -hr * 1.05, hr * 0.08, 0, Math.PI * 2); ctx.fill(); }
    ctx.fillStyle = '#2a0e08'; ctx.beginPath(); ctx.ellipse(0, -hr * 0.5, hr * 0.14, hr * 0.2, 0, 0, Math.PI * 2); ctx.fill();
  } else { // his: small black eyes, a photo smile far too wide
    for (const s of [-1, 1]) { ctx.fillStyle = '#0a0606'; ctx.beginPath(); ctx.ellipse(s * hr * 0.32, -hr * 1.05, hr * 0.09, hr * 0.12, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.strokeStyle = 'rgba(30,10,8,0.9)'; ctx.lineWidth = hr * 0.09; ctx.beginPath(); ctx.arc(0, -hr * 0.95, hr * 0.62, 0.16 * Math.PI, 0.84 * Math.PI); ctx.stroke();
    ctx.lineWidth = hr * 0.05; for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(s * hr * 0.6, -hr * 0.6); ctx.lineTo(s * hr * 0.7, -hr * 0.72); ctx.stroke(); }
  }
  ctx.restore();
  ctx.restore();
}
const HIM = { x: 540, y: 995, h: 830 };
const headPos = (h = HIM.h) => [HIM.x, HIM.y - 80 * h / 100 - 10 * h / 100 - 5.7 * h / 100];

// the whole stage: hall + family + him/you. o: light, guests, tilt, look, up, him (false = nobody), you (you stand there)
function stage(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  Wd8.hall(ctx, t, { light: lt, guests: o.guests ?? 1, turn: o.turn || 0, band: false, chand: o.chand ?? 1, inAisle: o.inAisle });
  if (o.him !== false) tall(ctx, HIM.x, HIM.y, o.h || HIM.h, t, { lt, tilt: o.tilt || 0, you: o.you, vest: false, hands: o.hands });
  FAM.forEach((f, i) => relative(ctx, f, t, { lt, look: o.look ?? 0, up: o.up ?? 0, tilt: o.famTilt ? (i < 5 ? 0.6 : -0.6) * o.famTilt : 0, smile: o.smile, blink: ((t * 0.7 + hash(i) * 3) % 3) < 0.08 }));
  if (o.flashLight) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = `rgba(230,240,255,${o.flashLight * 0.55})`; ctx.fillRect(-400, -400, 1880, 2720); ctx.restore(); }
}

// the back of your camera, held in your hands; the LCD shows o.screen(ctx) (drawn in world coords, mapped by o.view)
function camBack(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  ctx.save(); ctx.translate(540, 1010);
  // hands
  const sk = mix('#8a5638', '#3a4a5a', 1 - lt);
  ctx.fillStyle = mix('#2c2a33', '#121820', 1 - lt); ctx.fillRect(-640, 120, 260, 900); ctx.fillRect(380, 120, 260, 900);
  ctx.fillStyle = sk; ctx.beginPath(); ctx.ellipse(-470, 120, 120, 170, 0.2, 0, Math.PI * 2); ctx.fill(); ctx.beginPath(); ctx.ellipse(470, 100, 120, 170, -0.2, 0, Math.PI * 2); ctx.fill();
  // body
  ctx.fillStyle = '#121116'; D.rrect(ctx, -500, -360, 1000, 700, 60); ctx.fill();
  ctx.fillStyle = '#1c1b22'; D.rrect(ctx, -500, -360, 1000, 90, 40); ctx.fill();
  ctx.fillStyle = '#26252d'; D.rrect(ctx, -120, -440, 240, 110, 20); ctx.fill();           // viewfinder hump
  ctx.fillStyle = '#0a0a0c'; ctx.beginPath(); ctx.arc(0, -385, 38, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#c81a30'; ctx.beginPath(); ctx.arc(390, -300, 16, 0, Math.PI * 2); ctx.fill();          // shutter button
  for (let i = 0; i < 4; i++) { ctx.fillStyle = '#2e2d36'; ctx.beginPath(); ctx.arc(430, -150 + i * 95, 26, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = sk; for (let f = 0; f < 3; f++) { ctx.beginPath(); ctx.ellipse(-505, -120 + f * 90, 40, 30, 0, 0, Math.PI * 2); ctx.fill(); }   // left fingers wrap
  ctx.beginPath(); ctx.ellipse(470, -40, 46, 70, -0.3, 0, Math.PI * 2); ctx.fill();                          // right thumb
  // LCD
  const sw = 760, sh = 507, sx = -430, sy = -250;
  ctx.fillStyle = '#000'; ctx.fillRect(sx - 8, sy - 8, sw + 16, sh + 16);
  ctx.save(); ctx.beginPath(); ctx.rect(sx, sy, sw, sh); ctx.clip();
  ctx.translate(sx, sy);
  if (o.screen) o.screen(ctx, sw, sh);
  ctx.restore();
  // UI
  ctx.font = '26px Mono500'; ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.textAlign = 'left';
  if (o.ui !== false) {
    ctx.fillText(o.uiL || 'ISO 800   1/60   F4.0', sx + 22, sy + 40);
    ctx.textAlign = 'right'; ctx.fillText(o.uiR || '02:58', sx + sw - 22, sy + 40);
    ctx.textAlign = 'left'; ctx.fillText(o.uiB || '[ 0412 ]', sx + 22, sy + sh - 22);
    ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.fillRect(sx + sw - 80, sy + sh - 44, 52, 22); ctx.fillStyle = '#121116'; ctx.fillRect(sx + sw - 76, sy + sh - 40, 14, 14);
    if (o.flashIcon) { ctx.fillStyle = '#ffd24a'; ctx.beginPath(); ctx.moveTo(sx + sw - 120, sy + sh - 50); ctx.lineTo(sx + sw - 136, sy + sh - 26); ctx.lineTo(sx + sw - 124, sy + sh - 26); ctx.lineTo(sx + sw - 132, sy + sh - 6); ctx.lineTo(sx + sw - 112, sy + sh - 34); ctx.lineTo(sx + sw - 124, sy + sh - 34); ctx.closePath(); ctx.fill(); }
  }
  // focus brackets on faces
  if (o.boxes) for (const [bx, by, bw, col] of o.boxes) { ctx.strokeStyle = col || '#7dff7a'; ctx.lineWidth = 4; const x0 = sx + bx, y0 = sy + by, L = bw * 0.3;
    for (const [cx, cy, dx, dy] of [[x0, y0, 1, 1], [x0 + bw, y0, -1, 1], [x0, y0 + bw, 1, -1], [x0 + bw, y0 + bw, -1, -1]]) { ctx.beginPath(); ctx.moveTo(cx + dx * L, cy); ctx.lineTo(cx, cy); ctx.lineTo(cx, cy + dy * L); ctx.stroke(); } }
  // glass glare
  const gg = ctx.createLinearGradient(sx, sy, sx + sw, sy + sh); gg.addColorStop(0, 'rgba(255,255,255,0.08)'); gg.addColorStop(0.4, 'rgba(255,255,255,0)'); ctx.fillStyle = gg; ctx.fillRect(sx, sy, sw, sh);
  ctx.restore();
}
// map the stage world into the LCD: (cx, cy) world point at the LCD centre, z = zoom
function lcdStage(cx, cy, z, fn) {
  return (ctx, sw, sh) => { ctx.save(); ctx.translate(sw / 2, sh / 2); ctx.scale(z, z); ctx.translate(-cx, -cy); fn(ctx); ctx.restore(); };
}

// HIS head lowering on a long neck out of the dark (POV from your lens). k 0..1 = distance (1 = at your lens), flash = light
function headDown(ctx, t, o = {}) {
  const k = o.k || 0, fl = o.flash ?? 1, s = lerp(0.6, 3.6, k * k), x = 540 + (o.dx || 0), y = lerp(560, 980, k);
  const skin = mix('#d8d2c8', '#2a3644', 1 - fl);
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  // neck going up and away into the dark
  ctx.fillStyle = skin; ctx.beginPath(); ctx.moveTo(-26, -40); ctx.bezierCurveTo(-30, -300, -10, -600, -18, -1400); ctx.lineTo(18, -1400); ctx.bezierCurveTo(10, -600, 30, -300, 26, -40); ctx.fill();
  const ng = ctx.createLinearGradient(-30, 0, 30, 0); ng.addColorStop(0, 'rgba(0,0,0,0.5)'); ng.addColorStop(1, 'rgba(0,0,0,0.1)'); ctx.fillStyle = ng; ctx.fillRect(-30, -1400, 60, 1360);
  // head, upside-down-ish (bowed towards you): hair at the bottom edge = top of the head nearest the lens
  ctx.rotate(o.rot || 0.12);
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, 40, 92, 116, 0, 0, Math.PI * 2); ctx.fill();
  const sh = ctx.createRadialGradient(-20, 20, 20, 0, 40, 130); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,0.45)'); ctx.fillStyle = sh; ctx.beginPath(); ctx.ellipse(0, 40, 92, 116, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#0b0807'; ctx.beginPath(); ctx.moveTo(-90, 10); ctx.bezierCurveTo(-96, -90, 96, -90, 90, 0); ctx.quadraticCurveTo(20, -50, -90, 10); ctx.fill();
  for (const sx of [-34, 34]) { ctx.fillStyle = '#050303'; ctx.beginPath(); ctx.ellipse(sx, 40, 11, 14, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = `rgba(255,255,255,${0.7 * fl})`; ctx.beginPath(); ctx.arc(sx + 3, 35, 3, 0, Math.PI * 2); ctx.fill(); }
  ctx.strokeStyle = 'rgba(30,10,8,0.95)'; ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(0, 52, 66, 0.14 * Math.PI, 0.86 * Math.PI); ctx.stroke();
  ctx.lineWidth = 4; for (const sx of [-1, 1]) { ctx.beginPath(); ctx.moveTo(sx * 64, 70); ctx.lineTo(sx * 74, 56); ctx.stroke(); }
  ctx.restore();
}
// a lens ring vignette (looking through your camera)
function lensRing(ctx, a = 1) {
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = a;
  ctx.fillStyle = '#050506'; ctx.beginPath(); ctx.rect(0, 0, 1080, 1920); ctx.arc(540, 960, 520, 0, Math.PI * 2, true); ctx.fill('evenodd');
  ctx.strokeStyle = 'rgba(120,130,150,0.35)'; ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(540, 960, 515, 0, Math.PI * 2); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,255,255,0.5)'; ctx.lineWidth = 3; for (const [dx, dy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { ctx.beginPath(); ctx.moveTo(540 + dx * 60, 960 + dy * 30); ctx.lineTo(540 + dx * 60, 960 + dy * 60); ctx.lineTo(540 + dx * 30, 960 + dy * 60); ctx.stroke(); }
  ctx.restore();
}
// his long grey hands taking the camera from yours (k 0..1)
function takeCam(ctx, t, o = {}) {
  const k = o.k || 0, lt = o.light ?? 0.25;
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, '#0a1620'); bg.addColorStop(1, '#03070a'); ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  L.dust(ctx, t, 100, 200, 900, 1400, 30, '#a9c8e8', 0.3, 7);
  const cy = lerp(1150, 700, E.inOut(clamp((k - 0.45) / 0.55)));
  // your hands at the bottom letting go
  const sk = mix('#8a5638', '#3a4a5a', 1 - lt), gr = '#9aa6ae';
  const lg = clamp((k - 0.4) / 0.3);
  ctx.fillStyle = '#121820'; ctx.fillRect(lerp(170, 60, lg), 1250, 220, 900); ctx.fillRect(lerp(690, 800, lg), 1250, 220, 900);
  ctx.fillStyle = sk; ctx.beginPath(); ctx.ellipse(lerp(300, 180, lg), lerp(1240, 1320, lg), 90, 120, 0.2, 0, Math.PI * 2); ctx.fill(); ctx.beginPath(); ctx.ellipse(lerp(780, 900, lg), lerp(1240, 1320, lg), 90, 120, -0.2, 0, Math.PI * 2); ctx.fill();
  // the camera (front: lens towards you)
  ctx.save(); ctx.translate(540, cy);
  ctx.fillStyle = '#16151b'; D.rrect(ctx, -330, -200, 660, 420, 50); ctx.fill();
  ctx.fillStyle = '#0c0c10'; ctx.beginPath(); ctx.arc(0, 20, 170, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = '#3a3a44'; ctx.lineWidth = 14; ctx.beginPath(); ctx.arc(0, 20, 150, 0, Math.PI * 2); ctx.stroke();
  const lg2 = ctx.createRadialGradient(-40, -20, 10, 0, 20, 120); lg2.addColorStop(0, 'rgba(160,200,255,0.6)'); lg2.addColorStop(1, 'rgba(20,30,50,0.2)'); ctx.fillStyle = lg2; ctx.beginPath(); ctx.arc(0, 20, 110, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
  // his fingers come down from the top, long and grey, and wrap the camera
  const dn = E.out(clamp(k / 0.5));
  for (const s of [-1, 1]) {
    const hx = 540 + s * 300, hy = lerp(-500, cy - 120, dn);
    ctx.fillStyle = '#d9cfb8'; ctx.fillRect(hx - 50, hy - 1400, 100, 1300);
    ctx.fillStyle = gr; ctx.beginPath(); ctx.ellipse(hx, hy - 20, 70, 110, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = gr; ctx.lineCap = 'round'; ctx.lineWidth = 26;
    for (let f = 0; f < 4; f++) { const fx = hx + (f - 1.5) * 30 * -s; ctx.beginPath(); ctx.moveTo(fx, hy + 40); ctx.quadraticCurveTo(fx - s * 60, hy + 200, fx - s * lerp(40, 150, dn) , hy + lerp(300, 330, dn)); ctx.stroke(); }
  }
}
// the gallery on the LCD: every photo of the night, you behind the couple (cached thumbnail)
let THUMB = null;
function thumb() {
  if (THUMB) return THUMB;
  const c = createCanvas(360, 240), x = c.getContext('2d');
  x.scale(360 / 760, 360 / 760);
  x.translate(380, 253); x.scale(0.8, 0.8); x.translate(-540, -560);
  stage(x, 3, { light: 1, you: true, h: 860 });
  THUMB = c; return c;
}
function gallery(ctx, sw, sh, t, o = {}) {
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, sw, sh);
  const im = thumb(), cols = 3, g = 6, tw = (sw - g * (cols + 1)) / cols, th = tw * 2 / 3;
  const n = Math.min(9, Math.floor((o.k || 0) * 9) + 1);
  for (let i = 0; i < n; i++) { const cx = g + (i % 3) * (tw + g), cy = g + Math.floor(i / 3) * (th + g); ctx.drawImage(im, cx, cy, tw, th); }
}

// the old photographer's note (rules)
function note(ctx, t, o = {}) {
  ctx.save(); ctx.translate(560, 930); ctx.rotate(-0.05);
  ctx.fillStyle = 'rgba(0,0,0,0.5)'; ctx.fillRect(-350, -220, 720, 470);
  const pg = ctx.createLinearGradient(-360, 0, 360, 0); pg.addColorStop(0, '#f0dcb0'); pg.addColorStop(0.7, '#dcbc84'); pg.addColorStop(1, '#8a6a3a');
  ctx.fillStyle = pg; ctx.beginPath(); ctx.moveTo(-360, -240); ctx.lineTo(350, -228); ctx.lineTo(360, 220); ctx.lineTo(-350, 236); ctx.closePath(); ctx.fill();
  ctx.fillStyle = 'rgba(240,240,230,0.6)'; ctx.fillRect(-60, -262, 120, 40);
  ctx.fillStyle = '#2a1608'; ctx.font = '54px Serif4i'; ctx.textAlign = 'left';
  const a1 = clamp((t - (o.l1 || 0)) / 0.25), a2 = clamp((t - (o.l2 || 0)) / 0.25);
  ctx.globalAlpha = 0.25 + 0.75 * a1; ctx.fillText('1. Fit everyone in', -310, -95); ctx.fillText('    the family photo.', -310, -32);
  ctx.globalAlpha = 0.25 + 0.75 * a2; ctx.fillStyle = '#8a1010'; ctx.fillText('2. Never tell anyone', -310, 50); ctx.fillText('    to bend down.', -310, 112);
  ctx.globalAlpha = 0.8; ctx.font = '36px Serif4i'; ctx.fillStyle = '#5a3a18'; ctx.fillText('— the old photographer', -90, 190);
  ctx.globalAlpha = 1; ctx.restore();
  const sh = ctx.createLinearGradient(700, 0, 1000, 0); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = sh; ctx.fillRect(0, 0, 1080, 1920);
}

// you, the photographer, from behind in the aisle with the camera up (feet at x,y, height h)
function photographer(ctx, x, y, h, lt = 1, t = 0, o = {}) {
  Wd8.person(ctx, x, y, h, { view: 'back', col: mix('#4e4430', '#0e151c', 1 - lt), rim: lt > 0.5 ? '#ffc890' : '#86b4d8', armL: -2.4, armR: 2.4 });
  const u = h / 100;
  ctx.fillStyle = '#121116'; D.rrect(ctx, x - 9 * u, y - 98 * u, 18 * u, 11 * u, 2 * u); ctx.fill();
  if (o.flash) D.glow(ctx, x, y - 99 * u, 60 * u * o.flash, 'rgba(240,248,255,A)', o.flash);
}

module.exports = { stage, relative, tall, camBack, lcdStage, headDown, lensRing, takeCam, gallery, note, photographer, FAM, HIM, BRIDE, GROOM, STAGE_FEET, headPos };
