// NIGHT SHIFT S3 Ep 2 — the haldi morning. A home courtyard in morning sun: whitewashed walls, a mango-leaf toran,
// marigold strings, banana plants, a white rangoli with yellow petals around the low wooden patla. On the patla sits the
// COUSIN nobody remembers (haldi-yellow lehenga, orange dupatta over her head, white-and-yellow flower jewellery), her face
// thick with haldi paste — and her head is UPSIDE DOWN: chin on top, bun and dupatta at the bottom, jhumkas pointing up.
// The dark beat is the yellow chadar (the cloth canopy four cousins hold over her) dropping over you both: amber gloom.
// World = 1080x1920. Floor line y=1120, patla at (540, 1520).
const D = require('./draw');
const L = require('./look4');
const M = require('./sets_mehndi');
const { clamp, lerp, E, hash } = D;
const { mix, rgba } = L;

const DARK = '#2a1604';
const dk = (c, lt) => mix(c, DARK, (1 - lt) * 0.82);
const FLOOR = 1120;
const HEAD = [540, 830];
const SKIN = '#c98a4a', PASTE = '#f2b41a', PASTE2 = '#ffcf3a';

// ------------------------------------------------------------------ the head (used at every scale)
// centre (x,y), scale s (s=1: face 95x115), rot (0 = right way up, PI = upside down). o: lt, grin 0..1, paste 0..1,
// glow (eyes in the dark), look, swing (jhumka swing), you (your head: short hair, no dupatta)
function head(ctx, x, y, s, rot, o = {}) {
  const lt = o.lt ?? 1, grin = o.grin || 0, paste = o.paste ?? 1, t = o.t || 0;
  const skin = dk(o.you ? '#9a6440' : SKIN, lt), hair = dk('#0c0807', lt), dup = dk('#ff7a12', lt), gold = dk('#ffd84a', lt);
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  if (!o.you) {
    // dupatta over the head, falling past the chin on both sides (the outline cue: upside down it flares up like a flame)
    ctx.fillStyle = dup; ctx.beginPath(); ctx.moveTo(0, -210); ctx.bezierCurveTo(-120, -200, -170, -40, -165, 210); ctx.lineTo(-95, 200); ctx.bezierCurveTo(-110, 40, -90, -110, 0, -150); ctx.bezierCurveTo(90, -110, 110, 40, 95, 200); ctx.lineTo(165, 210); ctx.bezierCurveTo(170, -40, 120, -200, 0, -210); ctx.fill();
    ctx.strokeStyle = gold; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(-165, 210); ctx.bezierCurveTo(-170, -40, -120, -200, 0, -210); ctx.bezierCurveTo(120, -200, 170, -40, 165, 210); ctx.stroke();
    for (let i = 0; i < 14; i++) { const k = i / 13; const bx = lerp(-165, 165, k), by = 214 + Math.sin(i) * 3; ctx.fillStyle = gold; ctx.beginPath(); ctx.arc(bx < 0 ? lerp(-165, -100, (i % 7) / 6) : lerp(100, 165, (i % 7) / 6), by, 6, 0, Math.PI * 2); ctx.fill(); }
    // bun with a gajra on top
    ctx.fillStyle = hair; ctx.beginPath(); ctx.arc(0, -138, 50, 0, Math.PI * 2); ctx.fill();
    for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; ctx.fillStyle = dk(i % 2 ? '#fff6e0' : '#ffd84a', lt); ctx.beginPath(); ctx.arc(Math.cos(a) * 52, -138 + Math.sin(a) * 30, 11, 0, Math.PI * 2); ctx.fill(); }
  }
  // face
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, 0, 95, 115, 0, 0, Math.PI * 2); ctx.fill();
  // hair cap with a centre parting
  ctx.fillStyle = hair; ctx.beginPath(); ctx.ellipse(0, -48, 99, o.you ? 80 : 72, 0, Math.PI, 0); ctx.quadraticCurveTo(60, -70, 0, -86); ctx.quadraticCurveTo(-60, -70, -99, -48); ctx.fill();
  if (o.you) { ctx.beginPath(); ctx.ellipse(0, -62, 102, 66, 0, Math.PI, 0); ctx.fill(); }
  // haldi paste: thick blotches over cheeks, forehead, chin
  if (paste > 0) {
    ctx.save(); ctx.beginPath(); ctx.ellipse(0, 0, 95, 115, 0, 0, Math.PI * 2); ctx.clip();
    ctx.globalAlpha = 0.92 * paste;
    const blobs = [[-52, 30, 46, 38], [52, 30, 46, 38], [0, -40, 60, 26], [0, 86, 44, 26], [-30, 64, 30, 22], [34, 60, 30, 22]];
    blobs.forEach(([bx, by, rx, ry], i) => { ctx.fillStyle = dk(i % 2 ? PASTE : PASTE2, lt); ctx.beginPath(); ctx.ellipse(bx, by, rx, ry, i * 0.7, 0, Math.PI * 2); ctx.fill(); });
    ctx.globalAlpha = 0.5 * paste; ctx.strokeStyle = dk('#d08a0a', lt); ctx.lineWidth = 6;
    for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.moveTo(-80 + i * 8, 10 + i * 12); ctx.quadraticCurveTo(-40, 20 + i * 10, -18, 40 + i * 9); ctx.stroke(); ctx.beginPath(); ctx.moveTo(80 - i * 8, 10 + i * 12); ctx.quadraticCurveTo(40, 20 + i * 10, 18, 40 + i * 9); ctx.stroke(); }
    ctx.restore();
  }
  if (!o.you) {
    // maang tikka down the parting
    ctx.strokeStyle = gold; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, -86); ctx.lineTo(0, -54); ctx.stroke();
    ctx.fillStyle = gold; ctx.beginPath(); ctx.arc(0, -46, 10, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = dk('#e0203a', lt); ctx.beginPath(); ctx.arc(0, -46, 5, 0, Math.PI * 2); ctx.fill();
    // jhumkas: hang "down" from the ears (upside down they point up into the air)
    const sw = Math.sin(t * 3.2) * 0.12 * (o.swing ?? 1);
    for (const sd of [-1, 1]) { ctx.save(); ctx.translate(sd * 96, 10); ctx.rotate(sw * sd); ctx.strokeStyle = gold; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 40); ctx.stroke();
      ctx.fillStyle = gold; ctx.beginPath(); ctx.moveTo(-26, 78); ctx.quadraticCurveTo(0, 30, 26, 78); ctx.closePath(); ctx.fill(); for (let k = -2; k <= 2; k++) { ctx.beginPath(); ctx.arc(k * 11, 86, 5, 0, Math.PI * 2); ctx.fill(); } ctx.restore(); }
  }
  // eyes: small, black, wide open, no blink (hers); yours white with pupils
  const lk = (o.look || 0) * 8;
  for (const sd of [-1, 1]) {
    if (o.you) { ctx.fillStyle = dk('#f3ece2', lt); ctx.beginPath(); ctx.ellipse(sd * 36, -6, 17, 12 * (o.fear ? 1.4 : 1), 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#140804'; ctx.beginPath(); ctx.arc(sd * 36 + lk, -6, 7, 0, Math.PI * 2); ctx.fill(); }
    else { ctx.fillStyle = '#070303'; ctx.beginPath(); ctx.ellipse(sd * 36, -8, 12, 16, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = rgba('#ffffff', 0.7); ctx.beginPath(); ctx.arc(sd * 36 + 4, -13, 3, 0, Math.PI * 2); ctx.fill(); if (o.glow) D.glow(ctx, sd * 36, -8, 34, 'rgba(255,230,160,A)', o.glow); }
  }
  // bindi + nose
  if (!o.you) { ctx.fillStyle = dk('#d0103a', lt); ctx.beginPath(); ctx.arc(0, -30, 7, 0, Math.PI * 2); ctx.fill(); }
  ctx.strokeStyle = 'rgba(60,24,6,0.7)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(4, 0); ctx.quadraticCurveTo(14, 30, 0, 38); ctx.stroke();
  // mouth: hers a smile (upside down it reads as a frown above her eyes); grin widens it
  if (o.you) { ctx.fillStyle = '#2a0e08'; ctx.beginPath(); ctx.ellipse(0, 66, 16 + (o.fear || 0) * 4, 6 + (o.fear || 0) * 16, 0, 0, Math.PI * 2); ctx.fill(); }
  else {
    const w = lerp(44, 80, grin);
    ctx.fillStyle = '#2a0806'; ctx.beginPath(); ctx.moveTo(-w, 56); ctx.quadraticCurveTo(0, 96 + grin * 30, w, 56); ctx.quadraticCurveTo(0, 74 + grin * 8, -w, 56); ctx.fill();
    ctx.fillStyle = '#f3ead8'; for (let i = -3; i <= 3; i++) ctx.fillRect(i * w / 4 - 4, 62 + grin * 4, 7, 9);
  }
  ctx.restore();
}

// ------------------------------------------------------------------ the courtyard
function walls(ctx, t, lt) {
  const g = ctx.createLinearGradient(0, 0, 0, FLOOR); g.addColorStop(0, dk('#fff3d6', lt)); g.addColorStop(1, dk('#f4dcae', lt));
  ctx.fillStyle = g; ctx.fillRect(-500, -500, 2080, FLOOR + 500);
  // a yellow dado band + a carved blue door at the back left, a window at the right
  ctx.fillStyle = dk('#ffcf3a', lt); ctx.fillRect(-500, FLOOR - 230, 2080, 230);
  ctx.fillStyle = dk('#e0a21a', lt); ctx.fillRect(-500, FLOOR - 236, 2080, 10);
  ctx.fillStyle = dk('#1f7aa8', lt); D.rrect(ctx, -60, 520, 230, FLOOR - 520, 20); ctx.fill();
  ctx.strokeStyle = dk('#ffd84a', lt); ctx.lineWidth = 8; D.rrect(ctx, -40, 540, 190, FLOOR - 560, 14); ctx.stroke();
  ctx.fillStyle = dk('#1f7aa8', lt); D.rrect(ctx, 900, 560, 200, 260, 16); ctx.fill();
  ctx.fillStyle = dk('#bfe8ff', lt); ctx.fillRect(925, 585, 150, 210); ctx.strokeStyle = dk('#1f7aa8', lt); ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(1000, 585); ctx.lineTo(1000, 795); ctx.moveTo(925, 690); ctx.lineTo(1075, 690); ctx.stroke();
  // mango-leaf toran across the top + marigold strings hanging
  ctx.strokeStyle = dk('#6a4a20', lt); ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-100, 250); ctx.quadraticCurveTo(540, 330, 1180, 250); ctx.stroke();
  for (let i = 0; i < 26; i++) { const x = -80 + i * 50, y = 250 + Math.sin(i / 25 * Math.PI) * 78; ctx.save(); ctx.translate(x, y); ctx.rotate(Math.sin(t * 1.3 + i) * 0.08); ctx.fillStyle = dk(i % 2 ? '#2f9a3a' : '#4fbf4a', lt); ctx.beginPath(); ctx.moveTo(0, 0); ctx.quadraticCurveTo(16, 40, 0, 80); ctx.quadraticCurveTo(-16, 40, 0, 0); ctx.fill(); ctx.restore(); }
  for (let i = 0; i < 12; i++) { const x = -40 + i * 100; const n = 9 + (i % 3) * 3; for (let k = 0; k < n; k++) { ctx.fillStyle = dk((k + i) % 3 ? '#ff9d1c' : '#ffd23a', lt); ctx.beginPath(); ctx.arc(x + Math.sin(t + i + k * 0.4) * 2 * k / n, 300 + k * 24 + Math.sin(i / 11 * Math.PI) * 60, 12, 0, Math.PI * 2); ctx.fill(); } }
  // banana plants by the stool
  for (const [x, sd] of [[170, -1], [910, 1]]) {
    ctx.fillStyle = dk('#a85a2a', lt); D.rrect(ctx, x - 60, 1180, 120, 110, 18); ctx.fill();
    ctx.strokeStyle = dk('#3a8a2a', lt); ctx.lineWidth = 22; ctx.beginPath(); ctx.moveTo(x, 1190); ctx.lineTo(x + sd * 10, 700); ctx.stroke();
    for (let k = 0; k < 5; k++) { const a = -Math.PI / 2 + (k - 2) * 0.55 + Math.sin(t * 0.8 + k) * 0.04; ctx.save(); ctx.translate(x + sd * 10, 740 + k * 70); ctx.rotate(a + Math.PI / 2); ctx.fillStyle = dk(k % 2 ? '#3fae3a' : '#57c44a', lt); ctx.beginPath(); ctx.ellipse(0, -170, 50, 180, 0, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = dk('#2a7a2a', lt); ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -340); ctx.stroke(); ctx.restore(); }
  }
}
function floor(ctx, t, lt) {
  const g = ctx.createLinearGradient(0, FLOOR, 0, 1920); g.addColorStop(0, dk('#e8d2a8', lt)); g.addColorStop(1, dk('#d8b880', lt));
  ctx.fillStyle = g; ctx.fillRect(-500, FLOOR, 2080, 1300);
  ctx.strokeStyle = dk('#c09a60', lt); ctx.lineWidth = 3;
  for (let j = 0; j < 8; j++) { const y = FLOOR + Math.pow(j / 8, 1.5) * 800; ctx.beginPath(); ctx.moveTo(-500, y); ctx.lineTo(1580, y); ctx.stroke(); }
  for (let i = -6; i <= 6; i++) { ctx.beginPath(); ctx.moveTo(540 + i * 60, FLOOR); ctx.lineTo(540 + i * 260, 1920); ctx.stroke(); }
  // white rangoli ring with marigold petals around the patla
  ctx.save(); ctx.translate(540, 1560); ctx.scale(1, 0.32);
  ctx.strokeStyle = dk('#fffaf0', lt); ctx.lineWidth = 14; ctx.beginPath(); ctx.arc(0, 0, 420, 0, Math.PI * 2); ctx.stroke(); ctx.lineWidth = 8; ctx.beginPath(); ctx.arc(0, 0, 470, 0, Math.PI * 2); ctx.stroke();
  for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2; ctx.fillStyle = dk(i % 2 ? '#ff9d1c' : '#ffd23a', lt); ctx.beginPath(); ctx.arc(Math.cos(a) * 445, Math.sin(a) * 445, 22, 0, Math.PI * 2); ctx.fill(); }
  ctx.restore();
}
function sun(ctx, t, lt) {
  if (lt < 0.5) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 4; i++) L.beam(ctx, 1150, -100, 2.1 + i * 0.12, 2300, 60, 300, '#fff0b0', 0.07 * lt);
  ctx.restore();
  L.dust(ctx, t, 300, 300, 700, 1100, 40, '#fff2c0', 0.5 * lt, 3);
}
// the patla: low wooden stool painted red with green and gold
function patla(ctx, lt) {
  ctx.fillStyle = dk('#7a2a10', lt); ctx.fillRect(330, 1530, 30, 60); ctx.fillRect(720, 1530, 30, 60);
  ctx.fillStyle = dk('#c2181a', lt); D.rrect(ctx, 300, 1490, 480, 56, 12); ctx.fill();
  ctx.fillStyle = dk('#2f9a3a', lt); ctx.fillRect(310, 1510, 460, 10); ctx.fillStyle = dk('#ffd23a', lt); for (let i = 0; i < 11; i++) { ctx.beginPath(); ctx.arc(330 + i * 42, 1530, 6, 0, Math.PI * 2); ctx.fill(); }
}
// HER on the patla. o: rot (head), lt, grin, reach (arms up towards you 0..1), glow
function cousin(ctx, t, o = {}) {
  const lt = o.lt ?? 1;
  const yel = dk('#ffc61a', lt), yel2 = dk('#f2a40c', lt), pink = dk('#ff3a8a', lt), skin = dk(SKIN, lt), paste = dk(PASTE, lt);
  // lehenga mound (cross-legged)
  ctx.fillStyle = yel; ctx.beginPath(); ctx.ellipse(540, 1470, 280, 92, 0, Math.PI, 0); ctx.lineTo(820, 1500); ctx.lineTo(260, 1500); ctx.fill();
  ctx.strokeStyle = pink; ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(262, 1492); ctx.quadraticCurveTo(540, 1520, 818, 1492); ctx.stroke();
  for (let i = 0; i < 9; i++) { ctx.fillStyle = dk('#2f9a3a', lt); ctx.beginPath(); ctx.arc(300 + i * 60, 1470 + Math.sin(i) * 6, 8, 0, Math.PI * 2); ctx.fill(); }
  // torso
  const br = Math.sin(t * 1.1) * 3;
  ctx.fillStyle = yel; ctx.beginPath(); ctx.moveTo(400, 1030 + br); ctx.quadraticCurveTo(380, 1250, 410, 1420); ctx.lineTo(670, 1420); ctx.quadraticCurveTo(700, 1250, 680, 1030 + br); ctx.quadraticCurveTo(540, 990, 400, 1030 + br); ctx.fill();
  ctx.fillStyle = yel2; ctx.beginPath(); ctx.moveTo(410, 1040); ctx.lineTo(450, 1040); ctx.lineTo(690, 1380); ctx.lineTo(650, 1410); ctx.closePath(); ctx.fill();
  // flower jewellery: long garland
  for (let i = 0; i <= 20; i++) { const a = Math.PI * (0.05 + 0.9 * i / 20); ctx.fillStyle = dk(i % 2 ? '#fff6e0' : '#ffd84a', lt); ctx.beginPath(); ctx.arc(540 + Math.cos(a) * 120, 1020 + Math.sin(a) * 190, 15, 0, Math.PI * 2); ctx.fill(); }
  // arms: resting on the knees, palms up and yellow; reach lifts them towards the camera
  const rk = E.inOut(clamp(o.reach || 0));
  ctx.strokeStyle = skin; ctx.lineCap = 'round'; ctx.lineWidth = 44;
  for (const sd of [-1, 1]) {
    const sx = 540 + sd * 135, sy = 1060;
    const ex = 540 + sd * lerp(220, 150, rk), ey = lerp(1260, 1160, rk);
    const hx = 540 + sd * lerp(230, 110, rk), hy = lerp(1420, 1320, rk);
    ctx.strokeStyle = skin; ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(ex, ey); ctx.lineTo(hx, hy); ctx.stroke();
    for (let b = 0; b < 4; b++) { ctx.fillStyle = dk(b % 2 ? '#fff6e0' : '#ffd84a', lt); ctx.beginPath(); ctx.arc(lerp(ex, hx, 0.7) + b * 3 * sd, lerp(ey, hy, 0.7) - b * 9, 14, 0, Math.PI * 2); ctx.fill(); }
    ctx.fillStyle = paste; ctx.beginPath(); ctx.ellipse(hx, hy + 8, 40, 30, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = paste; ctx.lineWidth = 16; for (let f = 0; f < 4; f++) { ctx.beginPath(); ctx.moveTo(hx - 24 + f * 16, hy + 20); ctx.lineTo(hx - 30 + f * 20, hy + 52 + Math.sin(t * 2 + f) * 3); ctx.stroke(); }
    ctx.strokeStyle = skin; ctx.lineWidth = 44;
  }
  // neck
  ctx.fillStyle = skin; ctx.fillRect(518, 930, 44, 90);
  head(ctx, HEAD[0], HEAD[1], 1, o.rot ?? Math.PI, { lt, grin: o.grin, glow: o.glow, t, swing: o.swing });
}
// you on the patla (after the chadar lifts): white kurta, haldi on your face, YOUR head upside down now
function youOnStool(ctx, t, o = {}) {
  const lt = o.lt ?? 1, wh = dk('#f3ece2', lt), skin = dk('#9a6440', lt), paste = dk(PASTE, lt);
  ctx.fillStyle = dk('#e8e0d0', lt); ctx.beginPath(); ctx.ellipse(540, 1470, 250, 80, 0, Math.PI, 0); ctx.lineTo(790, 1500); ctx.lineTo(290, 1500); ctx.fill();
  ctx.fillStyle = wh; ctx.beginPath(); ctx.moveTo(410, 1040); ctx.quadraticCurveTo(390, 1250, 420, 1420); ctx.lineTo(660, 1420); ctx.quadraticCurveTo(690, 1250, 670, 1040); ctx.quadraticCurveTo(540, 1000, 410, 1040); ctx.fill();
  ctx.strokeStyle = dk('#d8cbb4', lt); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(540, 1030); ctx.lineTo(540, 1200); ctx.stroke();
  // yellow handprints all over the kurta
  for (let i = 0; i < 9; i++) { ctx.fillStyle = rgba(PASTE, 0.85 * lt); ctx.beginPath(); ctx.ellipse(430 + hash(i * 3) * 220, 1080 + hash(i * 7) * 300, 26, 20, hash(i) * 3, 0, Math.PI * 2); ctx.fill(); }
  ctx.strokeStyle = skin; ctx.lineCap = 'round'; ctx.lineWidth = 40;
  for (const sd of [-1, 1]) { ctx.beginPath(); ctx.moveTo(540 + sd * 130, 1060); ctx.lineTo(540 + sd * 200, 1260); ctx.lineTo(540 + sd * 120, 1400); ctx.stroke(); ctx.fillStyle = paste; ctx.beginPath(); ctx.ellipse(540 + sd * 120, 1404, 34, 26, 0, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = skin; ctx.fillRect(520, 940, 40, 90);
  head(ctx, 540, 845, 0.95, o.rot ?? Math.PI, { lt, you: true, fear: 1, look: Math.sin(t * 2) * 0.6, t });
}
// HER standing at the side with YOUR brass bowl, head the right way up now, smiling
function herStanding(ctx, t, o = {}) {
  const lt = o.lt ?? 1, x = o.x ?? 860, s = o.s ?? 1;
  const yel = dk('#ffc61a', lt), skin = dk(SKIN, lt);
  ctx.save(); ctx.translate(x, 1700); ctx.scale(s, s); ctx.translate(-540, -1700);
  ctx.fillStyle = yel; ctx.beginPath(); ctx.moveTo(470, 1080); ctx.lineTo(380, 1720); ctx.lineTo(700, 1720); ctx.lineTo(610, 1080); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = dk('#ff3a8a', lt); ctx.lineWidth = 16; ctx.beginPath(); ctx.moveTo(384, 1700); ctx.lineTo(696, 1700); ctx.stroke();
  ctx.fillStyle = yel; ctx.beginPath(); ctx.moveTo(455, 900); ctx.quadraticCurveTo(440, 1000, 470, 1090); ctx.lineTo(610, 1090); ctx.quadraticCurveTo(640, 1000, 625, 900); ctx.quadraticCurveTo(540, 870, 455, 900); ctx.fill();
  ctx.strokeStyle = skin; ctx.lineCap = 'round'; ctx.lineWidth = 30; for (const sd of [-1, 1]) { ctx.beginPath(); ctx.moveTo(540 + sd * 78, 920); ctx.lineTo(540 + sd * 100, 1040); ctx.lineTo(540 + sd * 40, 1080); ctx.stroke(); }
  bowl(ctx, 540, 1090, 0.62, lt, t);
  ctx.fillStyle = skin; ctx.fillRect(525, 820, 30, 80);
  head(ctx, 540, 740, 0.75, o.rot ?? 0, { lt, grin: o.grin ?? 0.7, t });
  ctx.restore();
}
// the chadar: yellow cloth on four poles held over the patla. drop 0..1 (1 = fallen over the stool)
function chadar(ctx, t, lt, drop = 0) {
  const k = E.in(clamp(drop));
  const top = lerp(560, 1260, k), sag = lerp(40, 160, k);
  ctx.strokeStyle = dk('#8a5a20', lt); ctx.lineWidth = 14;
  for (const x of [240, 840]) { ctx.beginPath(); ctx.moveTo(x, 1600); ctx.lineTo(x + (x < 540 ? -1 : 1) * k * 80, top); ctx.stroke(); }
  const x0 = 240 - k * 120, x1 = 840 + k * 120;
  ctx.fillStyle = dk('#ffd21a', lt); ctx.beginPath(); ctx.moveTo(x0, top); ctx.quadraticCurveTo(540, top + sag, x1, top); ctx.lineTo(x1, top + 40 + k * 300); ctx.quadraticCurveTo(540, top + sag + 60 + k * 340, x0, top + 40 + k * 300); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = dk('#ff3a8a', lt); ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(x0, top + 40 + k * 300); ctx.quadraticCurveTo(540, top + sag + 60 + k * 340, x1, top + 40 + k * 300); ctx.stroke();
  for (let i = 0; i <= 16; i++) { const u = i / 16, bx = lerp(x0, x1, u), by = top + 40 + k * 300 + (1 - Math.pow(2 * u - 1, 2)) * (sag + 20 + k * 40); ctx.fillStyle = dk(i % 2 ? '#ff9d1c' : '#ffffff', lt); ctx.beginPath(); ctx.arc(bx, by + 14 + Math.sin(t * 3 + i) * 3, 12, 0, Math.PI * 2); ctx.fill(); }
}
// relatives around the stool (seated, from the mehndi set) in haldi colours
const RELS = [
  { x: 120, y: 1760, u: 360, col: '#ffd23a', acc: '#2f9a3a', pallu: true, cush: '#c2181a' }, { x: 960, y: 1760, u: 360, col: '#ff9d1c', acc: '#ff3a8a', cush: '#2f9a3a' },
  { x: 230, y: 1440, u: 250, col: '#2fae5e', acc: '#ffd23a', pallu: true, cush: '#ffcf3a' }, { x: 860, y: 1440, u: 250, col: '#ffe14a', acc: '#e0206a', pallu: true, cush: '#c2181a' },
  { x: 330, y: 1250, u: 170, col: '#ff5aa5', acc: '#ffd23a', cush: '#2f9a3a' }, { x: 760, y: 1250, u: 170, col: '#ffcf3a', acc: '#1f8a9a', pallu: true, cush: '#ff9d1c' },
];
function courtyard(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  walls(ctx, t, lt); floor(ctx, t, lt); sun(ctx, t, lt);
  const back = RELS.filter(r => r.y < 1400), front = RELS.filter(r => r.y >= 1400);
  back.forEach((g, i) => M.seated(ctx, g.x, g.y, g.u, { ...g, skin: '#a8703e' }, t, { lt: lt, hands: true, done: true, look: o.look ?? (g.x < 540 ? 0.6 : -0.6), up: o.up || 0, smile: o.smile, blink: ((t * 0.7 + i) % 3) < 0.08 }));
  if (o.chadar !== undefined && o.chadar < 0.5) chadar(ctx, t, lt, 0);
  patla(ctx, lt);
  if (o.you) youOnStool(ctx, t, { lt, rot: o.yourRot });
  else if (o.her !== false && !(o.chadar >= 0.95)) cousin(ctx, t, { lt, rot: o.rot, grin: o.grin, reach: o.reach, glow: o.glow, swing: o.swing });
  if (o.chadar !== undefined && o.chadar >= 0.5) chadar(ctx, t, lt, o.chadar);
  if (o.stand) herStanding(ctx, t, { lt, ...o.stand });
  front.forEach((g, i) => M.seated(ctx, g.x, g.y, g.u, { ...g, skin: '#a8703e' }, t, { lt: lt, hands: true, done: true, look: o.look ?? (g.x < 540 ? 0.6 : -0.6), up: o.up || 0, smile: o.smile, blink: ((t * 0.9 + i * 2) % 3) < 0.08 }));
  if (o.bowl !== false) bowl(ctx, o.bowlX ?? 540, o.bowlY ?? 1800, 1.1, lt, t, true);
}
// brass bowl (urli) of haldi paste; hands = your fingers on the rim
function bowl(ctx, x, y, s, lt, t, hands = false) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const br = ctx.createLinearGradient(-200, 0, 200, 0); br.addColorStop(0, dk('#8a5a10', lt)); br.addColorStop(0.45, dk('#ffd870', lt)); br.addColorStop(1, dk('#9a6a14', lt));
  ctx.fillStyle = br; ctx.beginPath(); ctx.ellipse(0, 0, 200, 46, 0, 0, Math.PI); ctx.quadraticCurveTo(0, 190, -200, 0); ctx.fill();
  ctx.beginPath(); ctx.moveTo(-200, 0); ctx.quadraticCurveTo(0, 190, 200, 0); ctx.fill();
  ctx.fillStyle = dk('#ffcf3a', lt); ctx.beginPath(); ctx.ellipse(0, 0, 190, 40, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#e8a414', lt); for (let i = 0; i < 7; i++) { ctx.beginPath(); ctx.ellipse(-120 + i * 40, -4 + Math.sin(i * 2) * 10, 26, 10, 0, 0, Math.PI * 2); ctx.fill(); }
  ctx.strokeStyle = dk('#fff0b0', lt); ctx.lineWidth = 6; ctx.beginPath(); ctx.ellipse(0, 0, 196, 44, 0, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke();
  for (let i = 0; i < 4; i++) { ctx.fillStyle = dk(i % 2 ? '#ff9d1c' : '#ffffff', lt); ctx.beginPath(); ctx.arc(-60 + i * 40, -6, 10, 0, Math.PI * 2); ctx.fill(); }
  if (hands) { ctx.fillStyle = dk('#9a6440', lt); for (const sd of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sd * 205, 30, 46, 70, sd * 0.3, 0, Math.PI * 2); ctx.fill(); } ctx.fillStyle = dk('#f3ece2', lt); for (const sd of [-1, 1]) ctx.fillRect(sd * 205 - 60, 80, 120, 300); }
  ctx.restore();
}

// ------------------------------------------------------------------ close-ups
// her head filling the frame. o: rot, lt (1 bright courtyard behind, low = amber cloth), grin, glow
function herClose(ctx, t, o = {}) {
  const lt = o.lt ?? 1;
  if (o.amber) amberBg(ctx, t, o.amber);
  else {
    const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, dk('#fff0c0', lt)); bg.addColorStop(0.5, dk('#ffcf3a', lt)); bg.addColorStop(1, dk('#ff9d1c', lt)); ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
    for (let i = 0; i < 26; i++) D.glow(ctx, hash(i * 3.1) * 1300 - 110, hash(i * 5.7) * 1700, 40 + hash(i) * 50, 'rgba(255,250,220,A)', 0.4 * lt);
  }
  // shoulders + garland
  ctx.fillStyle = dk('#ffc61a', o.amber ? 0.35 : lt); ctx.beginPath(); ctx.moveTo(-200, 2100); ctx.bezierCurveTo(-150, 1500, 200, 1450, 400, 1420); ctx.lineTo(680, 1420); ctx.bezierCurveTo(880, 1450, 1230, 1500, 1280, 2100); ctx.fill();
  for (let i = 0; i <= 22; i++) { const a = Math.PI * (0.05 + 0.9 * i / 22); ctx.fillStyle = dk(i % 2 ? '#fff6e0' : '#ffd84a', o.amber ? 0.35 : lt); ctx.beginPath(); ctx.arc(540 + Math.cos(a) * 380, 1400 + Math.sin(a) * 260, 34, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = dk(SKIN, o.amber ? 0.35 : lt); ctx.fillRect(470, 1200, 140, 240);
  head(ctx, 540, 900, 3.3, o.rot ?? Math.PI, { lt: o.amber ? 0.35 : lt, grin: o.grin, glow: o.glow, t, swing: o.swing });
}
// under the chadar: yellow cloth lit from outside by the sun, folds, warm gloom. a = 0..1 amount of light through cloth
function amberBg(ctx, t, a = 1) {
  const g = ctx.createRadialGradient(540, 700, 100, 540, 900, 1300); g.addColorStop(0, mix('#c88a10', '#2a1604', 1 - a * 0.9)); g.addColorStop(1, '#1a0c02');
  ctx.fillStyle = g; ctx.fillRect(-300, -300, 1680, 2520);
  ctx.save(); ctx.globalAlpha = 0.25 * a; ctx.strokeStyle = '#ffd060'; ctx.lineWidth = 40;
  for (let i = 0; i < 7; i++) { ctx.beginPath(); ctx.moveTo(-200 + i * 220, -200); ctx.quadraticCurveTo(-100 + i * 220 + Math.sin(t * 0.7 + i) * 40, 700, -260 + i * 240, 2200); ctx.stroke(); }
  ctx.restore();
}
// her two yellow palms coming at the camera (POV) — k 0..1
function hands(ctx, t, o = {}) {
  const k = E.inOut(clamp(o.k ?? 1));
  amberBg(ctx, t, o.amber ?? 0.7);
  const sk = mix(SKIN, '#3a2008', 0.45), pa = mix(PASTE, '#3a2008', 0.35);
  for (const sd of [-1, 1]) {
    const x = 540 + sd * lerp(560, 190, k), y = lerp(560, 920, k), s = lerp(0.9, 2.3, k);
    ctx.save(); ctx.translate(x, y); ctx.scale(s * -sd, s); ctx.rotate(-0.35);
    ctx.fillStyle = sk; ctx.fillRect(-70, 120, 140, 900);
    ctx.fillStyle = pa; ctx.beginPath(); ctx.ellipse(0, 0, 130, 150, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = pa; ctx.lineCap = 'round'; ctx.lineWidth = 56;
    for (let f = 0; f < 4; f++) { ctx.beginPath(); ctx.moveTo(-84 + f * 56, -100); ctx.lineTo(-96 + f * 64 + Math.sin(t * 6 + f) * 6, -330 + Math.abs(f - 1.5) * 30); ctx.stroke(); }
    ctx.beginPath(); ctx.moveTo(120, 10); ctx.lineTo(240, -120); ctx.stroke();
    ctx.strokeStyle = 'rgba(120,60,0,0.4)'; ctx.lineWidth = 6; for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.arc(0, 10, 40 + i * 22, 3.6, 5.8); ctx.stroke(); }
    for (let b = 0; b < 4; b++) { ctx.fillStyle = mix(b % 2 ? '#fff6e0' : '#ffd84a', '#3a2008', 0.4); ctx.beginPath(); ctx.ellipse(0, 190 + b * 34, 90, 22, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.restore();
  }
  if (o.cover) { ctx.save(); ctx.globalAlpha = clamp(o.cover); ctx.fillStyle = mix(PASTE, '#2a1604', 0.4); ctx.fillRect(-300, -300, 1680, 2520); ctx.restore(); }
}
// a row of family faces getting haldi on the cheeks; k 0..1, your yellow fingers at [x,y]
function cheeks(ctx, t, o = {}) {
  const k = o.k || 0;
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, '#fff0c0'); bg.addColorStop(0.55, '#ffcf3a'); bg.addColorStop(1, '#ff9d1c'); ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  for (let i = 0; i < 26; i++) D.glow(ctx, hash(i * 3.1) * 1300 - 110, hash(i * 5.7) * 1700, 40 + hash(i) * 50, 'rgba(255,250,220,A)', 0.4);
  const fam = [{ x: 220, y: 760, c: '#2fae5e' }, { x: 860, y: 820, c: '#ff3a8a' }, { x: 300, y: 1240, c: '#1f8a9a' }, { x: 790, y: 1300, c: '#7a2a9a' }];
  fam.forEach((f, i) => {
    const kk = clamp(k * 4 - i);
    ctx.fillStyle = f.c; ctx.beginPath(); ctx.ellipse(f.x, f.y + 300, 220, 140, 0, Math.PI, 0); ctx.fill();
    head(ctx, f.x, f.y + Math.sin(t * 1.6 + i) * 6, 1.45, Math.sin(t * 1.1 + i) * 0.06, { you: true, paste: kk * 0.75, look: i % 2 ? -0.5 : 0.5, t });
  });
  if (o.finger) { const [x, y] = o.finger; ctx.save(); ctx.translate(x, y); ctx.rotate(-0.5); ctx.fillStyle = '#9a6440'; ctx.fillRect(-60, 40, 140, 700); ctx.fillStyle = PASTE; ctx.beginPath(); ctx.ellipse(0, 0, 70, 90, 0, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = PASTE; ctx.lineCap = 'round'; ctx.lineWidth = 34; for (let f = 0; f < 3; f++) { ctx.beginPath(); ctx.moveTo(-36 + f * 34, -50); ctx.lineTo(-40 + f * 36, -170); ctx.stroke(); } ctx.restore(); }
}
// the rules note (from Dadi), tucked under the bowl
function note(ctx, t, o = {}) {
  ctx.save(); ctx.translate(560, 930); ctx.rotate(-0.05);
  ctx.fillStyle = 'rgba(0,0,0,0.4)'; ctx.fillRect(-350, -220, 720, 470);
  const pg = ctx.createLinearGradient(-360, 0, 360, 0); pg.addColorStop(0, '#fff4d0'); pg.addColorStop(0.7, '#f0d890'); pg.addColorStop(1, '#b08a3a');
  ctx.fillStyle = pg; ctx.beginPath(); ctx.moveTo(-360, -240); ctx.lineTo(350, -228); ctx.lineTo(360, 220); ctx.lineTo(-350, 236); ctx.closePath(); ctx.fill();
  ctx.fillStyle = rgba(PASTE, 0.7); for (let i = 0; i < 4; i++) { ctx.beginPath(); ctx.ellipse(250 + i * 18, -170 + i * 30, 30, 18, i, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = '#2a1608'; ctx.font = '56px Serif4i'; ctx.textAlign = 'left';
  const a1 = clamp((t - (o.l1 || 0)) / 0.25), a2 = clamp((t - (o.l2 || 0)) / 0.25);
  ctx.globalAlpha = 0.25 + 0.75 * a1; ctx.fillText('1. Haldi on', -310, -95); ctx.fillText('    every cheek.', -310, -32);
  ctx.globalAlpha = 0.25 + 0.75 * a2; ctx.fillStyle = '#8a1010'; ctx.fillText('2. Never touch', -310, 50); ctx.fillText('    her face.', -310, 112);
  ctx.globalAlpha = 0.8; ctx.font = '36px Serif4i'; ctx.fillStyle = '#5a3a18'; ctx.fillText('— Dadi', 120, 190);
  ctx.globalAlpha = 1; ctx.restore();
}
// your own face close (bright), haldi on it, rotated (PI = upside down), water drops, your scrubbing hands
function yourFace(ctx, t, o = {}) {
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, '#fff3d6'); bg.addColorStop(1, '#ffcf3a'); ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  for (let i = 0; i < 20; i++) D.glow(ctx, hash(i * 3.1) * 1300 - 110, hash(i * 5.7) * 1700, 40 + hash(i) * 50, 'rgba(255,250,220,A)', 0.35);
  head(ctx, 540, 900, 4.2, o.rot ?? Math.PI, { you: true, paste: o.paste ?? 1, fear: 1, look: Math.sin(t * 3) * 0.7, t });
  // water running down (falls downwards whatever the head does)
  ctx.strokeStyle = 'rgba(200,235,255,0.55)'; ctx.lineWidth = 5;
  for (let i = 0; i < 14; i++) { const x = 240 + hash(i) * 600, y = ((t * 900 + hash(i * 3) * 1900) % 1900); ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, y + 60); ctx.stroke(); }
  if (o.scrub) {
    for (const sd of [-1, 1]) { const x = 540 + sd * (330 + Math.sin(t * 14 + sd) * 50), y = 1000 + Math.cos(t * 14 + sd) * 60;
      ctx.save(); ctx.translate(x, y); ctx.rotate(sd * 0.5); ctx.fillStyle = '#9a6440'; ctx.fillRect(-90, 120, 180, 1000); ctx.fillStyle = PASTE; ctx.beginPath(); ctx.ellipse(0, 0, 110, 140, 0, 0, Math.PI * 2); ctx.fill(); ctx.restore(); }
  }
}

module.exports = { courtyard, cousin, youOnStool, herStanding, chadar, bowl, head, herClose, amberBg, hands, cheeks, note, yourFace, patla, HEAD, PASTE, dk };
