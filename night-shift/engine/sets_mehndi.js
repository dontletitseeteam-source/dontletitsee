// NIGHT SHIFT S3 Ep 1 — the mehndi night. A home courtyard under a striped shamiana: mehndi green, haldi yellow, hot pink and
// marigold, fairy-light curtains, women on floor cushions holding out their hands. At the back, on her own cushion, sits the
// AUNTY nobody knows (pink saree, pallu over her head, a smile too wide); her right arm, jointed three times, reaches over
// everyone's heads across the whole courtyard to rest her open palm on your cushion. Lights-off = teal moonlight + one diya.
// World = 1080x1920 seen from your stall at the front. Floor line y=1000, vanishing point (540, 900).
const D = require('./draw');
const L = require('./look4');
const { clamp, lerp, E, hash } = D;
const { mix, rgba } = L;

const DARK = '#12202c';
const dk = (c, lt) => mix(c, DARK, (1 - lt) * 0.86);
const FLOOR = 1000;
const AUNTY = { x: 540, y: 1000 };            // her cushion (base)
const SHOULDER = [612, 640];
const PALM = [548, 1268];                     // her palm on your cushion
const SKIN = '#b8784a', HENNA = '#7a2a0c';

// ------------------------------------------------------------------ the courtyard
function canopy(ctx, t, lt) {
  // striped shamiana radiating from a point above the frame
  const cols = ['#ffcf3a', '#ff4f9a', '#3fbf6a', '#ff8a1c'];
  for (let i = -10; i <= 10; i++) {
    const a0 = (i - 0.5) * 0.16, a1 = (i + 0.5) * 0.16;
    ctx.fillStyle = dk(cols[(i + 20) % 4], lt);
    ctx.beginPath(); ctx.moveTo(540, -420); ctx.lineTo(540 + Math.sin(a0) * 2400, -420 + Math.cos(a0) * 900); ctx.lineTo(540 + Math.sin(a1) * 2400, -420 + Math.cos(a1) * 900); ctx.closePath(); ctx.fill();
  }
  // scalloped hem
  for (let x = -300; x < 1400; x += 60) { ctx.fillStyle = dk(((x / 60) | 0) % 2 ? '#ff4f9a' : '#ffcf3a', lt); ctx.beginPath(); ctx.arc(x + 30, 420, 32, 0, Math.PI); ctx.fill(); }
  const g = ctx.createLinearGradient(0, -200, 0, 460); g.addColorStop(0, 'rgba(0,0,0,0.35)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(-400, -400, 1880, 860);
}
function backWall(ctx, t, lt) {
  // drapes: yellow / green / pink panels with gold edges
  const cols = ['#ffd84a', '#2fae5e', '#ff5aa5', '#ffb21c'];
  for (let i = 0; i < 14; i++) {
    const x = -260 + i * 120;
    const g = ctx.createLinearGradient(x, 0, x + 120, 0); g.addColorStop(0, dk(mix(cols[i % 4], '#000000', 0.25), lt)); g.addColorStop(0.5, dk(cols[i % 4], lt)); g.addColorStop(1, dk(mix(cols[i % 4], '#000000', 0.3), lt));
    ctx.fillStyle = g; ctx.fillRect(x, 420, 120, FLOOR - 420);
  }
  // marigold strings
  for (let i = 0; i < 16; i++) {
    const x = -220 + i * 100 + 50, n = 10 + (i % 3) * 2;
    for (let k = 0; k < n; k++) { const sx = Math.sin(t * 0.9 + i + k * 0.3) * 2 * k / n; ctx.fillStyle = dk((k + i) % 4 ? '#ff9d1c' : '#ffd23a', lt); ctx.beginPath(); ctx.arc(x + sx, 450 + k * 24, 11, 0, Math.PI * 2); ctx.fill(); }
  }
  // fairy-light curtains (warm points)
  if (lt > 0.3) {
    for (let i = 0; i < 70; i++) {
      const x = -250 + (i % 35) * 46 + (i > 34 ? 23 : 0), y = 470 + hash(i * 3.3) * 480;
      D.glow(ctx, x, y, 9 + hash(i) * 6, 'rgba(255,214,140,A)', (0.55 + 0.35 * Math.sin(t * 3 + i)) * lt);
    }
  }
}
function floorSheet(ctx, t, lt) {
  const g = ctx.createLinearGradient(0, FLOOR, 0, 1920); g.addColorStop(0, dk('#f3e6cf', lt)); g.addColorStop(1, dk('#e2cfae', lt));
  ctx.fillStyle = g; ctx.fillRect(-400, FLOOR, 1880, 1300);
  // dhurrie runner down the middle: magenta with yellow borders, in perspective
  const vx = 540, vy = 900;
  const at = (x, y) => [vx + (x - vx), y];
  ctx.fillStyle = dk('#c2186b', lt); ctx.beginPath(); ctx.moveTo(470, FLOOR); ctx.lineTo(610, FLOOR); ctx.lineTo(1000, 1920); ctx.lineTo(80, 1920); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = dk('#ffcf3a', lt); ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(480, FLOOR); ctx.lineTo(110, 1920); ctx.moveTo(600, FLOOR); ctx.lineTo(970, 1920); ctx.stroke();
  for (let j = 0; j < 9; j++) { const k = Math.pow(j / 9, 1.6), y = FLOOR + k * 920; const w = lerp(70, 450, k); ctx.strokeStyle = dk('#ffe08a', lt); ctx.lineWidth = lerp(2, 8, k); ctx.beginPath(); ctx.moveTo(540 - w, y); ctx.lineTo(540 + w, y); ctx.stroke(); }
  void at;
  // petals scattered
  for (let i = 0; i < 60; i++) { const x = hash(i * 1.7) * 1080, y = FLOOR + 40 + hash(i * 2.9) * 880; ctx.fillStyle = dk(i % 3 ? '#ff9d1c' : '#ff4f9a', lt); ctx.beginPath(); ctx.ellipse(x, y, 5 + 6 * (y - FLOOR) / 900, 3 + 3 * (y - FLOOR) / 900, i, 0, Math.PI * 2); ctx.fill(); }
}

// a woman sitting cross-legged on a floor cushion, base at (x,y), u = scale (seated height = 100u). o: look (-1..1), up (0..1),
// hands (held out palm up), done (mehndi on hands), turn (0 front .. 1 back of head), smile
function seated(ctx, x, y, u, c, t, o = {}) {
  const lt = o.lt ?? 1, col = dk(c.col, lt), acc = dk(c.acc, lt), skin = dk(c.skin || SKIN, lt);
  ctx.save(); ctx.translate(x, y);
  ctx.fillStyle = dk(c.cush || '#d0204a', lt); ctx.beginPath(); ctx.ellipse(0, 0, 46 * u / 100 * 10 / 10 * 1.0 * 1, 10 * u / 100, 0, 0, Math.PI * 2); ctx.fill();
  const s = u / 100;
  // lap / folded legs: a wide saree mound
  ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, -10 * s, 40 * s, 14 * s, 0, Math.PI, 0); ctx.lineTo(40 * s, -2 * s); ctx.lineTo(-40 * s, -2 * s); ctx.fill();
  ctx.strokeStyle = acc; ctx.lineWidth = 3 * s; ctx.beginPath(); ctx.moveTo(-40 * s, -3 * s); ctx.lineTo(40 * s, -3 * s); ctx.stroke();
  // torso
  const sw = Math.sin(t * 1.3 + x) * 0.6 * s;
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-16 * s, -66 * s + sw); ctx.quadraticCurveTo(-20 * s, -40 * s, -18 * s, -14 * s); ctx.lineTo(18 * s, -14 * s); ctx.quadraticCurveTo(20 * s, -40 * s, 16 * s, -66 * s + sw); ctx.quadraticCurveTo(0, -71 * s, -16 * s, -66 * s + sw); ctx.fill();
  ctx.strokeStyle = acc; ctx.lineWidth = 5 * s; ctx.beginPath(); ctx.moveTo(-14 * s, -66 * s); ctx.quadraticCurveTo(2 * s, -40 * s, 17 * s, -18 * s); ctx.stroke();
  // arms: held out (palms up, forward) or in the lap
  ctx.strokeStyle = skin; ctx.lineCap = 'round'; ctx.lineWidth = 6 * s;
  for (const sd of [-1, 1]) {
    ctx.beginPath(); ctx.moveTo(sd * 15 * s, -62 * s);
    if (o.hands) { ctx.quadraticCurveTo(sd * 22 * s, -40 * s, sd * 12 * s, -30 * s); ctx.stroke();
      ctx.fillStyle = o.done ? dk('#8a3a14', lt) : skin; ctx.beginPath(); ctx.ellipse(sd * 10 * s, -28 * s, 6 * s, 4 * s, 0, 0, Math.PI * 2); ctx.fill(); }
    else { ctx.quadraticCurveTo(sd * 20 * s, -36 * s, sd * 6 * s, -20 * s); ctx.stroke(); }
    for (let b = 0; b < 3; b++) { ctx.fillStyle = dk(b % 2 ? '#ffd23a' : '#e0203a', lt); ctx.fillRect(sd * (o.hands ? 15 : 12) * s - 3 * s, (o.hands ? -36 : -28) * s + b * 2 * s, 6 * s, 1.6 * s); }
  }
  // head + pallu / bun
  ctx.fillStyle = skin; ctx.fillRect(-3.5 * s, -76 * s, 7 * s, 8 * s);
  const hx = (o.tilt || 0) * 4 * s;
  ctx.beginPath(); ctx.ellipse(hx, -84 * s, 8.5 * s, 10 * s, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#0c0807', lt); ctx.beginPath(); ctx.ellipse(hx, -89 * s, 9 * s, 6.5 * s, 0, Math.PI, 0); ctx.fill();
  if (c.pallu) { ctx.fillStyle = acc; ctx.globalAlpha = 0.92; ctx.beginPath(); ctx.moveTo(hx - 11 * s, -70 * s); ctx.quadraticCurveTo(hx - 12 * s, -99 * s, hx, -98 * s); ctx.quadraticCurveTo(hx + 12 * s, -99 * s, hx + 11 * s, -70 * s); ctx.lineTo(hx + 8.5 * s, -86 * s); ctx.quadraticCurveTo(hx, -93 * s, hx - 8.5 * s, -86 * s); ctx.closePath(); ctx.fill(); ctx.globalAlpha = 1; }
  else { ctx.fillStyle = dk('#0c0807', lt); ctx.beginPath(); ctx.arc(hx + 7 * s, -82 * s, 4 * s, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = dk('#ffffff', lt); for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.arc(hx + 10 * s, -85 * s + k * 2.4 * s, 1 * s, 0, Math.PI * 2); ctx.fill(); } }
  if (o.turn > 0.5) { ctx.fillStyle = dk('#0c0807', lt); ctx.beginPath(); ctx.ellipse(hx, -84 * s, 8.6 * s, 9.6 * s, 0, 0, Math.PI * 2); ctx.fill(); }
  else {
    const lk = (o.look || 0) * 1.8 * s, up = (o.up || 0) * 2 * s;
    for (const sd of [-1, 1]) { ctx.fillStyle = rgba('#fff4e6', 0.95); ctx.beginPath(); ctx.ellipse(hx + sd * 3.2 * s, -85 * s, 1.7 * s, 1.3 * s * (o.blink ? 0.2 : 1), 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#1a0d08'; ctx.beginPath(); ctx.arc(hx + sd * 3.2 * s + lk, -85 * s - up * 0.4, 0.85 * s, 0, Math.PI * 2); ctx.fill(); }
    ctx.fillStyle = dk('#d0103a', lt); ctx.beginPath(); ctx.arc(hx, -90 * s, 1 * s, 0, Math.PI * 2); ctx.fill();
    if (o.smile !== false) { ctx.strokeStyle = 'rgba(40,14,8,0.85)'; ctx.lineWidth = 1 * s; ctx.beginPath(); ctx.arc(hx, -81 * s, 3 * s, 0.2 * Math.PI, 0.8 * Math.PI); ctx.stroke(); }
    else { ctx.fillStyle = 'rgba(40,14,8,0.85)'; ctx.beginPath(); ctx.ellipse(hx, -79.5 * s, 1.3 * s, 1.7 * s, 0, 0, Math.PI * 2); ctx.fill(); }
  }
  ctx.restore();
}
// the guests: x, base y, scale, clothes
const GUESTS = [
  { x: 95, y: 1150, u: 300, col: '#2fae5e', acc: '#ffd23a', pallu: true }, { x: 250, y: 1080, u: 230, col: '#ffcf3a', acc: '#e0206a' },
  { x: 345, y: 1030, u: 180, col: '#7a2a9a', acc: '#ffb21c', pallu: true }, { x: 150, y: 1010, u: 170, col: '#ff7a1c', acc: '#2fae5e' },
  { x: 985, y: 1150, u: 300, col: '#e0206a', acc: '#ffd23a' }, { x: 830, y: 1080, u: 230, col: '#1f8a9a', acc: '#ffb21c', pallu: true },
  { x: 735, y: 1030, u: 180, col: '#ffd84a', acc: '#c2186b' }, { x: 930, y: 1010, u: 170, col: '#2fae5e', acc: '#ff5aa5', pallu: true },
];
// the dholak player at the back left
function dholak(ctx, t, lt, play) {
  const x = 250, y = 985, s = 1.5;
  seated(ctx, x, y, 150, { col: '#f3ead8', acc: '#ff9d1c' }, t, { lt });
  ctx.save(); ctx.translate(x, y - 22 * s); ctx.fillStyle = dk('#8a3a14', lt); D.rrect(ctx, -40 * s, -10 * s, 80 * s, 22 * s, 10 * s); ctx.fill();
  ctx.strokeStyle = dk('#ffd23a', lt); ctx.lineWidth = 2; for (let i = -3; i <= 3; i++) { ctx.beginPath(); ctx.moveTo(i * 10 * s, -10 * s); ctx.lineTo(i * 10 * s + 5 * s, 12 * s); ctx.stroke(); }
  const b = play ? Math.abs(Math.sin(t * 14)) * 6 : 0; ctx.fillStyle = dk(SKIN, lt); ctx.beginPath(); ctx.arc(-42 * s, -14 * s - b, 5 * s, 0, Math.PI * 2); ctx.arc(42 * s, -14 * s - (play ? Math.abs(Math.cos(t * 14)) * 6 : 0), 5 * s, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}

// ------------------------------------------------------------------ HER
// the arm path: shoulder -> 3 elbows -> wrist. reach 0..1 (0 = folded back near her, 1 = palm on your cushion)
function armPts(reach = 1, t = 0, o = {}) {
  const sw = Math.sin(t * 0.8) * 6;
  const end = o.end || PALM;
  // shoulder -> up and right over the canopy edge -> down the right side -> ALL the way across over the guests' heads -> your cushion
  if (o.end) return [SHOULDER, [700, 560 + sw], [o.end[0] + 30, o.end[1] - 10]];
  const P = [SHOULDER, [930, 470 + sw], [1010, 880], [150 + sw, 1080], [end[0] - 40, end[1] - 80]];
  if (reach < 1) { const k = E.inOut(clamp(reach)); const F = [[960, 700], [900, 880], [820, 960]]; for (let i = 2; i < P.length; i++) { const f = F[i - 2]; P[i] = [lerp(f[0], P[i][0], k), lerp(f[1], P[i][1], k)]; } }
  return P;
}
function arm(ctx, t, o = {}) {
  const lt = o.lt ?? 1, P = armPts(o.reach ?? 1, t, o);
  const skin = dk(SKIN, lt), shade = dk('#6a3a1e', lt);
  ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  // thickness tapers from 34 at the shoulder to 22 at the wrist; draw shade then skin then a highlight
  for (const [col, w, dy] of [[shade, 1, 4], [skin, 0.86, 0], [rgba('#ffd6a8', 0.25 * lt), 0.25, -6]]) {
    for (let i = 0; i < P.length - 1; i++) { const a = P[i], b = P[i + 1]; ctx.strokeStyle = col; ctx.lineWidth = lerp(52, 34, i / (P.length - 1)) * w; ctx.beginPath(); ctx.moveTo(a[0], a[1] + dy); ctx.lineTo(b[0], b[1] + dy); ctx.stroke(); }
  }
  // knobbly elbows (the wrong joints)
  for (let i = 1; i < P.length - 1; i++) { ctx.fillStyle = shade; ctx.beginPath(); ctx.arc(P[i][0], P[i][1], lerp(30, 22, i / 4), 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = skin; ctx.beginPath(); ctx.arc(P[i][0] - 2, P[i][1] - 3, lerp(25, 18, i / 4), 0, Math.PI * 2); ctx.fill(); }
  // pink blouse sleeve at the shoulder
  ctx.fillStyle = dk('#ff2f86', lt); ctx.beginPath(); ctx.ellipse(SHOULDER[0] + 12, SHOULDER[1] - 6, 30, 24, -0.5, 0, Math.PI * 2); ctx.fill();
  // bangles stacked on the wrist
  const w = P[P.length - 1], pv = P[P.length - 2], ang = Math.atan2(w[1] - pv[1], w[0] - pv[0]);
  ctx.save(); ctx.translate(w[0], w[1]); ctx.rotate(ang);
  for (let b = 0; b < 9; b++) { ctx.fillStyle = dk(['#e0203a', '#2fae5e', '#ffd23a'][b % 3], lt); D.rrect(ctx, -66 + b * 7, -22, 5.5, 44, 2); ctx.fill(); }
  ctx.restore();
  ctx.restore();
  // the palm, open, palm-up, with mehndi
  if (o.palm !== false) palmSmall(ctx, w[0] + 30, w[1] + 60, 2.0, lt, t, o);
  return P;
}
function palmSmall(ctx, x, y, s, lt, t, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  const skin = dk(SKIN, lt), hn = dk(HENNA, lt);
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, 0, 30, 36, 0.1, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = skin; ctx.lineCap = 'round'; ctx.lineWidth = 11;
  const cl = o.close || 0;
  for (let f = 0; f < 4; f++) { const fx = -18 + f * 12; ctx.beginPath(); ctx.moveTo(fx, 20); ctx.quadraticCurveTo(fx - 2, 50 - cl * 20, fx - 3 + cl * 8, 70 - Math.abs(f - 1.5) * 6 - cl * 46 + Math.sin(t * 2 + f) * 1.5); ctx.stroke(); }
  ctx.beginPath(); ctx.moveTo(26, 0); ctx.quadraticCurveTo(46, 14, 48, 34 - cl * 20); ctx.stroke();
  ctx.strokeStyle = hn; ctx.lineWidth = 2.2; ctx.beginPath(); ctx.arc(0, 0, 14, 0, Math.PI * 2); ctx.stroke(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; ctx.beginPath(); ctx.arc(Math.cos(a) * 22, Math.sin(a) * 26, 3, 0, Math.PI * 2); ctx.stroke(); }
  ctx.restore();
}
// her body at the back on her cushion: big, pink saree, pallu over her head, a smile too wide
function aunty(ctx, t, o = {}) {
  const lt = o.lt ?? 1, x = AUNTY.x, y = AUNTY.y, s = 4.6;
  const col = dk('#ff2f86', lt), acc = dk('#ffcf3a', lt), skin = dk(SKIN, lt);
  ctx.save(); ctx.translate(x, y);
  ctx.fillStyle = dk('#3fbf6a', lt); ctx.beginPath(); ctx.ellipse(0, 0, 60 * s, 12 * s, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = col; ctx.beginPath(); ctx.ellipse(0, -10 * s, 46 * s, 16 * s, 0, Math.PI, 0); ctx.lineTo(46 * s, -2 * s); ctx.lineTo(-46 * s, -2 * s); ctx.fill();
  ctx.strokeStyle = acc; ctx.lineWidth = 3 * s; ctx.beginPath(); ctx.moveTo(-46 * s, -4 * s); ctx.lineTo(46 * s, -4 * s); ctx.stroke();
  const br = Math.sin(t * 1.1) * 0.5 * s;
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-17 * s, -78 * s + br); ctx.quadraticCurveTo(-22 * s, -44 * s, -20 * s, -14 * s); ctx.lineTo(20 * s, -14 * s); ctx.quadraticCurveTo(22 * s, -44 * s, 17 * s, -78 * s + br); ctx.quadraticCurveTo(0, -83 * s, -17 * s, -78 * s + br); ctx.fill();
  // gold border pallu across the chest and up over the head
  ctx.strokeStyle = acc; ctx.lineWidth = 4 * s; ctx.beginPath(); ctx.moveTo(-15 * s, -78 * s); ctx.quadraticCurveTo(0, -46 * s, 18 * s, -16 * s); ctx.stroke();
  // left hand resting in the lap
  ctx.strokeStyle = skin; ctx.lineCap = 'round'; ctx.lineWidth = 6 * s; ctx.beginPath(); ctx.moveTo(-16 * s, -72 * s); ctx.quadraticCurveTo(-24 * s, -40 * s, -6 * s, -22 * s); ctx.stroke();
  ctx.restore();
  arm(ctx, t, { lt, reach: o.reach, close: o.close, end: o.end, palm: o.palm });
  ctx.save(); ctx.translate(x, y);
  // neck, head (tilted), pallu
  const tl = (o.tilt || 0) + Math.sin(t * 0.7) * 0.03;
  ctx.fillStyle = skin; ctx.fillRect(-4 * s, -90 * s, 8 * s, 14 * s);
  ctx.save(); ctx.translate(0, -90 * s); ctx.rotate(tl);
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, -10 * s, 9.5 * s, 11.5 * s, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#0c0807', lt); ctx.beginPath(); ctx.ellipse(0, -16 * s, 9.8 * s, 6.5 * s, 0, Math.PI, 0); ctx.fill();
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-13 * s, 6 * s); ctx.quadraticCurveTo(-15 * s, -27 * s, 0, -26 * s); ctx.quadraticCurveTo(15 * s, -27 * s, 13 * s, 6 * s); ctx.lineTo(10 * s, -12 * s); ctx.quadraticCurveTo(0, -21 * s, -10 * s, -12 * s); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = acc; ctx.lineWidth = 1.4 * s; ctx.beginPath(); ctx.moveTo(-13 * s, 6 * s); ctx.quadraticCurveTo(-15 * s, -27 * s, 0, -26 * s); ctx.quadraticCurveTo(15 * s, -27 * s, 13 * s, 6 * s); ctx.stroke();
  // face: small black eyes, big bindi, gold nath, a smile far too wide
  for (const sd of [-1, 1]) { ctx.fillStyle = '#0a0606'; ctx.beginPath(); ctx.ellipse(sd * 3.6 * s, -11 * s, 1.1 * s, 1.5 * s, 0, 0, Math.PI * 2); ctx.fill(); }
  if (o.eyesGlow) for (const sd of [-1, 1]) D.glow(ctx, sd * 3.6 * s, -11 * s, 5 * s, 'rgba(230,240,255,A)', o.eyesGlow);
  ctx.fillStyle = dk('#d0103a', lt); ctx.beginPath(); ctx.arc(0, -16.5 * s, 1.5 * s, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = dk('#ffcf3a', lt); ctx.lineWidth = 0.6 * s; ctx.beginPath(); ctx.arc(2.6 * s, -5 * s, 2.2 * s, 0, Math.PI * 2); ctx.stroke();
  ctx.strokeStyle = 'rgba(40,10,8,0.95)'; ctx.lineWidth = 0.9 * s; ctx.beginPath(); ctx.arc(0, -8 * s, 7.2 * s, 0.14 * Math.PI, 0.86 * Math.PI); ctx.stroke();
  for (const sd of [-1, 1]) { ctx.beginPath(); ctx.moveTo(sd * 6.9 * s, -4.5 * s); ctx.lineTo(sd * 8 * s, -6.5 * s); ctx.stroke(); }
  ctx.restore();
  ctx.restore();
}
const headPos = () => [AUNTY.x, AUNTY.y - 90 * 4.6 - 10 * 4.6];

// the whole courtyard. o: light, reach, guests (0..1 who is still there), look/up (guests' eyes), you (you beside her), close (her fingers)
function courtyard(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  ctx.fillStyle = dk('#3a1030', lt); ctx.fillRect(-500, -500, 2080, 2920);
  canopy(ctx, t, lt); backWall(ctx, t, lt); floorSheet(ctx, t, lt);
  // warm bulb strings across the canopy
  for (let s = 0; s < 3; s++) for (let i = 0; i < 22; i++) { const x = -200 + i * 70, y = 330 + s * 90 + Math.sin(i / 21 * Math.PI) * 60; ctx.fillStyle = lt > 0.3 ? '#fff0c0' : '#2a3440'; ctx.beginPath(); ctx.arc(x, y, 6, 0, Math.PI * 2); ctx.fill(); if (lt > 0.3) D.glow(ctx, x, y, 22, 'rgba(255,200,110,A)', 0.6 * lt); }
  dholak(ctx, t, lt, lt > 0.5 && o.band !== false);
  const gN = Math.round((o.guests ?? 1) * GUESTS.length);
  const order = [...GUESTS].sort((a, b) => a.y - b.y);
  aunty(ctx, t, { lt, reach: o.reach, close: o.close, tilt: o.tilt, eyesGlow: o.eyesGlow, end: o.end, palm: o.palm });
  order.forEach((g, i) => { if (GUESTS.indexOf(g) % 4 < Math.ceil(gN / 2)) seated(ctx, g.x, g.y, g.u, g, t, { lt, hands: !o.you, done: o.done, look: o.look ?? (g.x < 540 ? 0.6 : -0.6), up: o.up || 0, smile: o.smile, blink: ((t * 0.7 + hash(i) * 3) % 3) < 0.08 }); });
  if (o.you) youBeside(ctx, t, lt, o);
  // your low stall at the front: velvet cushion (her palm lands here), cone tray, the sign
  if (o.stall !== false) stall(ctx, t, lt, o);
  if (o.diya) diya(ctx, 300, 1420, t, 1);
}
function stall(ctx, t, lt, o = {}) {
  ctx.fillStyle = dk('#8a0f2a', lt); ctx.beginPath(); ctx.ellipse(548, 1330, 170, 46, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#b0183a', lt); ctx.beginPath(); ctx.ellipse(548, 1318, 160, 40, 0, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = dk('#ffcf3a', lt); ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(548, 1318, 150, 34, 0, 0, Math.PI * 2); ctx.stroke();
  // tray of cones
  ctx.fillStyle = dk('#c9a46a', lt); D.rrect(ctx, 790, 1300, 190, 70, 14); ctx.fill();
  for (let i = 0; i < 5; i++) { ctx.save(); ctx.translate(815 + i * 36, 1330); ctx.rotate(-0.5); ctx.fillStyle = dk('#e6d2a0', lt); ctx.beginPath(); ctx.moveTo(-8, -30); ctx.lineTo(8, -30); ctx.lineTo(0, 30); ctx.closePath(); ctx.fill(); ctx.fillStyle = dk('#3a7a2a', lt); ctx.fillRect(-8, -34, 16, 6); ctx.restore(); }
  if (o.sign !== false) sign(ctx, 170, 1270, 1, lt);
  if (o.palmGlow) D.glow(ctx, PALM[0], PALM[1], 80, 'rgba(255,190,120,A)', o.palmGlow);
}
function sign(ctx, x, y, s, lt) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(-0.04);
  ctx.fillStyle = dk('#5a3a1a', lt); ctx.fillRect(-6, 40, 12, 120);
  ctx.fillStyle = dk('#fff4dc', lt); D.rrect(ctx, -120, -60, 240, 110, 12); ctx.fill();
  ctx.strokeStyle = dk('#2fae5e', lt); ctx.lineWidth = 6; D.rrect(ctx, -112, -52, 224, 94, 8); ctx.stroke();
  ctx.fillStyle = dk('#7a2a0c', lt); ctx.textAlign = 'center'; ctx.font = '50px Serif4i'; ctx.fillText('Ravi', 0, -6);
  ctx.font = '24px Serif4'; ctx.fillStyle = dk('#2a6a2a', lt); ctx.fillText('MEHNDI ARTIST', 0, 30);
  ctx.restore();
}
function diya(ctx, x, y, t, a = 1) {
  ctx.fillStyle = '#7a3a14'; ctx.beginPath(); ctx.ellipse(x, y, 30, 12, 0, 0, Math.PI); ctx.fill();
  const f = 1 + 0.12 * Math.sin(t * 23) + 0.08 * Math.sin(t * 7.3);
  ctx.fillStyle = '#ffe2a0'; ctx.beginPath(); ctx.ellipse(x, y - 14 * f, 6, 14 * f, 0, 0, Math.PI * 2); ctx.fill();
  D.glow(ctx, x, y - 14, 260 * f, 'rgba(255,150,60,A)', 0.35 * a);
}
// you (the mehndi artist) sitting beside her at the back, small; her hand holds yours up
function youBeside(ctx, t, lt, o) {
  const x = 790, y = 1000, s = 3.3;
  ctx.save(); ctx.translate(x, y);
  ctx.fillStyle = dk('#3fbf6a', lt); ctx.beginPath(); ctx.ellipse(0, 0, 44 * s, 9 * s, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#2a5a8a', lt); ctx.beginPath(); ctx.ellipse(0, -10 * s, 36 * s, 12 * s, 0, Math.PI, 0); ctx.fill();
  ctx.fillStyle = dk('#e8e0cc', lt); ctx.beginPath(); ctx.moveTo(-14 * s, -66 * s); ctx.quadraticCurveTo(-18 * s, -40 * s, -16 * s, -12 * s); ctx.lineTo(16 * s, -12 * s); ctx.quadraticCurveTo(18 * s, -40 * s, 14 * s, -66 * s); ctx.quadraticCurveTo(0, -70 * s, -14 * s, -66 * s); ctx.fill();
  // green apron with cones in the pocket
  ctx.fillStyle = dk('#2a7a3a', lt); D.rrect(ctx, -12 * s, -48 * s, 24 * s, 34 * s, 3 * s); ctx.fill();
  ctx.fillStyle = dk('#8a5638', lt); ctx.fillRect(-3 * s, -74 * s, 6 * s, 8 * s); ctx.beginPath(); ctx.ellipse(0, -82 * s, 8 * s, 9.5 * s, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#0b0706'; ctx.beginPath(); ctx.ellipse(0, -87 * s, 8.4 * s, 6 * s, 0, Math.PI, 0); ctx.fill();
  for (const sd of [-1, 1]) { ctx.fillStyle = '#f3ece2'; ctx.beginPath(); ctx.ellipse(sd * 3 * s - 1.5 * s, -83 * s, 2 * s, 1.8 * s, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#120804'; ctx.beginPath(); ctx.arc(sd * 3 * s - 2.2 * s, -83 * s, 0.9 * s, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = '#2a0e08'; ctx.beginPath(); ctx.ellipse(0, -77 * s, 1.6 * s, 2.4 * s, 0, 0, Math.PI * 2); ctx.fill();
  // your raised hand (in hers)
  ctx.strokeStyle = dk('#e8e0cc', lt); ctx.lineCap = 'round'; ctx.lineWidth = 6 * s; ctx.beginPath(); ctx.moveTo(-13 * s, -62 * s); ctx.lineTo(-30 * s, -66 * s); ctx.stroke();
  ctx.restore();
}
const YOUHAND = [790 - 30 * 3.3 - 10, 1000 - 66 * 3.3];

// ------------------------------------------------------------------ close-ups
// a palm filling the frame (palm up, fingers to the top). o: her (her arm: pink sleeve far away + red/green bangles),
// k (pattern progress 0..1), name (text) + nameK, cone ([x,y] tip, or null), close (fingers 0..1), lt, bg
const PATTERN = (() => {
  const s = [];
  // centre mandala: rings + petals
  s.push({ type: 'ring', r: 70 }); s.push({ type: 'ring', r: 40 });
  for (let i = 0; i < 12; i++) s.push({ type: 'petal', a: i * Math.PI / 6, r: 70 });
  for (let i = 0; i < 16; i++) s.push({ type: 'dot', a: i * Math.PI / 8, r: 132 });
  // vines up each finger
  for (let f = 0; f < 4; f++) s.push({ type: 'vine', f });
  s.push({ type: 'vine', f: 4 });
  // cuff lines at the wrist
  for (let i = 0; i < 3; i++) s.push({ type: 'cuff', i });
  return s;
})();
const FINGERS = [[-150, -170, -175, -520], [-55, -200, -60, -600], [45, -200, 50, -590], [140, -170, 160, -480]];
function bigPalm(ctx, t, o = {}) {
  const lt = o.lt ?? 1, skin = dk(o.skin || SKIN, lt), hn = dk(HENNA, lt), cl = o.close || 0;
  ctx.save(); ctx.translate(540, 1060); ctx.rotate(o.rot || 0);
  // forearm + bangles
  ctx.fillStyle = skin; ctx.beginPath(); ctx.moveTo(-150, 200); ctx.lineTo(-170, 1200); ctx.lineTo(170, 1200); ctx.lineTo(150, 200); ctx.fill();
  const bc = o.her ? ['#e0203a', '#2fae5e', '#ffd23a'] : ['#7a2a9a', '#ffd23a', '#e8e0cc'];
  for (let b = 0; b < (o.her ? 12 : 6); b++) { ctx.fillStyle = dk(bc[b % 3], lt); D.rrect(ctx, -178, 300 + b * 22, 356, 15, 7); ctx.fill(); ctx.fillStyle = rgba('#ffffff', 0.25 * lt); ctx.fillRect(-150, 302 + b * 22, 300, 3); }
  // palm
  ctx.fillStyle = skin; ctx.beginPath(); ctx.moveTo(-200, -170); ctx.quadraticCurveTo(-215, 80, -150, 210); ctx.lineTo(150, 210); ctx.quadraticCurveTo(225, 60, 200, -170); ctx.quadraticCurveTo(0, -230, -200, -170); ctx.fill();
  // fingers (curl closes them towards the palm)
  ctx.strokeStyle = skin; ctx.lineCap = 'round'; ctx.lineWidth = 92;
  FINGERS.forEach(([x0, y0, x1, y1], i) => { const cy = lerp(y1, y0 + 60, cl), cx = lerp(x1, x0 * 0.6, cl); ctx.beginPath(); ctx.moveTo(x0, y0); ctx.quadraticCurveTo(lerp(x0, x1, 0.6), lerp(y0, y1, 0.6) + cl * 150 + Math.sin(t * 2 + i) * 3, cx, cy); ctx.stroke(); });
  ctx.lineWidth = 98; ctx.beginPath(); ctx.moveTo(190, 40); ctx.quadraticCurveTo(320, -40, lerp(360, 160, cl), lerp(-210, -60, cl)); ctx.stroke();
  const lg = ctx.createRadialGradient(-60, -60, 40, 0, 0, 420); lg.addColorStop(0, rgba('#ffd6a8', 0.25 * lt)); lg.addColorStop(1, 'rgba(0,0,0,0.25)'); ctx.fillStyle = lg; ctx.beginPath(); ctx.ellipse(0, 0, 260, 260, 0, 0, Math.PI * 2); ctx.fill();
  // the mehndi pattern (progress k)
  const n = Math.floor((o.k ?? 1) * PATTERN.length);
  ctx.strokeStyle = hn; ctx.fillStyle = hn; ctx.lineWidth = 7; ctx.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    const p = PATTERN[i];
    if (p.type === 'ring') { ctx.beginPath(); ctx.arc(0, -10, p.r, 0, Math.PI * 2); ctx.stroke(); }
    else if (p.type === 'petal') { ctx.save(); ctx.translate(0, -10); ctx.rotate(p.a); ctx.beginPath(); ctx.moveTo(0, -p.r); ctx.quadraticCurveTo(28, -p.r - 36, 0, -p.r - 62); ctx.quadraticCurveTo(-28, -p.r - 36, 0, -p.r); ctx.stroke(); ctx.restore(); }
    else if (p.type === 'dot') { ctx.beginPath(); ctx.arc(Math.cos(p.a) * p.r, -10 + Math.sin(p.a) * p.r, 7, 0, Math.PI * 2); ctx.fill(); }
    else if (p.type === 'vine' && cl < 0.3) { const [x0, y0, x1, y1] = p.f < 4 ? FINGERS[p.f] : [200, 0, 330, -190]; ctx.beginPath(); for (let k = 0; k <= 12; k++) { const x = lerp(x0, x1, k / 12) + Math.sin(k * 1.6) * 14, y = lerp(y0, y1, k / 12); if (k) ctx.lineTo(x, y); else ctx.moveTo(x, y); } ctx.stroke(); for (let k = 2; k <= 12; k += 3) { ctx.beginPath(); ctx.arc(lerp(x0, x1, k / 12), lerp(y0, y1, k / 12), 10, 0, Math.PI * 2); ctx.stroke(); } }
    else if (p.type === 'cuff') { ctx.beginPath(); ctx.moveTo(-160, 215 + p.i * 24); ctx.quadraticCurveTo(0, 200 + p.i * 24, 160, 215 + p.i * 24); ctx.stroke(); }
  }
  // the name, hidden in the pattern under the mandala
  if (o.name) {
    const nk = clamp(o.nameK ?? 1);
    ctx.save(); ctx.font = `${o.nameSize || 118}px Serif4i`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    const wdt = ctx.measureText(o.name).width;
    ctx.beginPath(); ctx.rect(-wdt / 2 - 10, 30, (wdt + 20) * nk, 150); ctx.clip();
    if (o.nameGlow) { ctx.shadowColor = rgba('#ff3a2a', 0.9); ctx.shadowBlur = 30 * o.nameGlow; }
    ctx.fillStyle = o.nameCol ? dk(o.nameCol, lt) : hn; ctx.fillText(o.name, 0, 105);
    ctx.restore();
  }
  ctx.restore();
  if (o.cone) cone(ctx, o.cone[0], o.cone[1], lt, o.coneSelf);
}
// a henna cone held in your hand, tip at (x,y)
function cone(ctx, x, y, lt = 1, self = false) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(-0.55);
  ctx.fillStyle = dk('#e6d2a0', lt); ctx.beginPath(); ctx.moveTo(-34, -300); ctx.lineTo(34, -300); ctx.lineTo(0, 0); ctx.closePath(); ctx.fill();
  ctx.fillStyle = rgba('#ffffff', 0.3 * lt); ctx.beginPath(); ctx.moveTo(-20, -290); ctx.lineTo(-6, -290); ctx.lineTo(0, -20); ctx.closePath(); ctx.fill();
  ctx.fillStyle = dk('#3a7a2a', lt); ctx.fillRect(-36, -318, 72, 20);
  if (!self) {
    // your fingers pinching the cone
    const sk = dk('#7a4a30', lt);
    ctx.fillStyle = sk; ctx.beginPath(); ctx.ellipse(-36, -150, 30, 44, 0.2, 0, Math.PI * 2); ctx.fill(); ctx.beginPath(); ctx.ellipse(34, -170, 28, 40, -0.2, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = dk('#e8e0cc', lt); ctx.fillRect(-40, -1000, 160, 760); ctx.fillStyle = sk; ctx.beginPath(); ctx.ellipse(40, -240, 90, 110, 0, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();
}
// her fingers wrapping your wrist (k 0..1), long, patterned; dark (diya-lit) or bright
function grip(ctx, t, o = {}) {
  const k = clamp(o.k ?? 1), lt = o.lt ?? 0.2;
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, mix('#2a0e18', '#0a1620', 1 - lt)); bg.addColorStop(1, mix('#140608', '#03070a', 1 - lt)); ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  if (o.diya) { diya(ctx, 860, 1650, t, 1); }
  // your forearm coming from the bottom right, hand at the centre
  const sk = mix('#8a5638', '#5a4a40', 1 - lt);
  ctx.save(); ctx.translate(560, 980); ctx.rotate(-0.25);
  ctx.fillStyle = mix('#e8e0cc', '#2a3440', 1 - lt); ctx.fillRect(-120, 300, 240, 1100);
  ctx.fillStyle = sk; ctx.fillRect(-100, -40, 200, 360);
  ctx.beginPath(); ctx.ellipse(0, -110, 130, 150, 0, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = sk; ctx.lineCap = 'round'; ctx.lineWidth = 62;
  for (let f = 0; f < 4; f++) { const fx = -90 + f * 60; ctx.beginPath(); ctx.moveTo(fx, -200); ctx.lineTo(fx + (o.spread || 0) * (f - 1.5) * 20, -380 + Math.abs(f - 1.5) * 26); ctx.stroke(); }
  if (o.yourHenna) { ctx.strokeStyle = mix(HENNA, '#1a1010', 1 - lt); ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(0, -110, 60, 0, Math.PI * 2); ctx.stroke(); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5; ctx.beginPath(); ctx.arc(Math.cos(a) * 92, -110 + Math.sin(a) * 100, 9, 0, Math.PI * 2); ctx.stroke(); } for (let f = 0; f < 4; f++) { ctx.beginPath(); ctx.moveTo(-90 + f * 60, -220); ctx.lineTo(-90 + f * 60, -340); ctx.stroke(); } }
  if (o.cone) { ctx.save(); ctx.translate(-20, -260); ctx.rotate(0.2 + Math.sin(t * 9) * 0.05 * (o.shakeCone || 0)); ctx.fillStyle = mix('#e6d2a0', '#3a4450', 1 - lt); ctx.beginPath(); ctx.moveTo(-30, -280); ctx.lineTo(30, -280); ctx.lineTo(0, 20); ctx.closePath(); ctx.fill(); ctx.restore(); }
  ctx.restore();
  // her long fingers come from the top-left, wrap the wrist
  const hsk = mix(SKIN, '#3a4a58', 1 - lt), hn = mix(HENNA, '#141c24', 1 - lt);
  const wx = 600, wy = 1290;
  ctx.save();
  ctx.strokeStyle = hsk; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.lineWidth = 120; ctx.beginPath(); ctx.moveTo(-300, -200); ctx.lineTo(lerp(-100, 180, E.out(k)), lerp(300, 900, E.out(k))); ctx.stroke();
  for (let b = 0; b < 9; b++) { const kk = lerp(0.72, 0.92, b / 8); const bx = lerp(-300, lerp(-100, 180, E.out(k)), kk), by = lerp(-200, lerp(300, 900, E.out(k)), kk); ctx.fillStyle = mix(['#e0203a', '#2fae5e', '#ffd23a'][b % 3], '#202830', (1 - lt) * 0.8); ctx.beginPath(); ctx.ellipse(bx, by, 74, 20, -0.9, 0, Math.PI * 2); ctx.fill(); }
  const hx = lerp(-60, 260, E.out(k)), hy = lerp(380, 1010, E.out(k));
  ctx.fillStyle = hsk; ctx.beginPath(); ctx.ellipse(hx, hy, 120, 150, -0.7, 0, Math.PI * 2); ctx.fill();
  for (let f = 0; f < 4; f++) {
    const wrap = E.inOut(clamp((k - 0.3) / 0.7));
    const x0 = hx + 40 + f * 18, y0 = hy + 80 + f * 44;
    ctx.strokeStyle = hsk; ctx.lineWidth = 46;
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.bezierCurveTo(x0 + 260, y0 + 60, wx + 280 * (1 - wrap) + 120, wy - 140 + f * 70, wx + lerp(380, -40, wrap), wy + lerp(-200, 40, wrap) + f * 56); ctx.stroke();
    ctx.strokeStyle = hn; ctx.lineWidth = 5; ctx.setLineDash([14, 16]); ctx.stroke(); ctx.setLineDash([]);
  }
  ctx.restore();
  if (o.flash) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = `rgba(255,170,90,${o.flash * 0.4})`; ctx.fillRect(-300, -300, 1680, 2520); ctx.restore(); }
}
// her face close: pallu, bindi, nath, the too-wide smile. lt light, grin 0..1 (smile widens), glow (eyes in the dark)
function face(ctx, t, o = {}) {
  const lt = o.lt ?? 1, grin = o.grin || 0;
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, dk('#ffcf3a', lt)); bg.addColorStop(0.5, dk('#ff5aa5', lt)); bg.addColorStop(1, dk('#8a0f2a', lt)); ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  if (lt > 0.3) for (let i = 0; i < 40; i++) D.glow(ctx, hash(i * 3.1) * 1300 - 110, hash(i * 5.7) * 900 + 100, 30 + hash(i) * 40, 'rgba(255,220,150,A)', (0.35 + 0.2 * Math.sin(t * 2 + i)) * lt);
  const skin = dk(SKIN, lt), col = dk('#ff2f86', lt), acc = dk('#ffcf3a', lt);
  ctx.save(); ctx.translate(540, 980); ctx.rotate(Math.sin(t * 0.6) * 0.03 + (o.tilt || 0));
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-560, 1100); ctx.bezierCurveTo(-520, 500, -380, 420, -200, 380); ctx.lineTo(200, 380); ctx.bezierCurveTo(380, 420, 520, 500, 560, 1100); ctx.fill();
  ctx.fillStyle = skin; ctx.fillRect(-110, 220, 220, 200);
  ctx.beginPath(); ctx.ellipse(0, -30, 290, 350, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#0c0807'; ctx.beginPath(); ctx.ellipse(0, -200, 300, 210, 0, Math.PI, 0); ctx.fill();
  ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(-420, 560); ctx.quadraticCurveTo(-460, -460, 0, -440); ctx.quadraticCurveTo(460, -460, 420, 560); ctx.lineTo(300, 0); ctx.quadraticCurveTo(300, -330, 0, -330); ctx.quadraticCurveTo(-300, -330, -300, 0); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = acc; ctx.lineWidth = 26; ctx.beginPath(); ctx.moveTo(-300, 0); ctx.quadraticCurveTo(-300, -330, 0, -330); ctx.quadraticCurveTo(300, -330, 300, 0); ctx.stroke();
  for (let i = 0; i < 9; i++) { const a = Math.PI * (1.08 + i * 0.105); ctx.fillStyle = acc; ctx.beginPath(); ctx.arc(Math.cos(a) * 330, -20 + Math.sin(a) * 340, 9, 0, Math.PI * 2); ctx.fill(); }
  // eyes: small, black, no white
  for (const sd of [-1, 1]) { ctx.fillStyle = '#060303'; ctx.beginPath(); ctx.ellipse(sd * 105, -40, 30, 40, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = rgba('#ffffff', 0.6); ctx.beginPath(); ctx.arc(sd * 105 + 8, -52, 6, 0, Math.PI * 2); ctx.fill(); if (o.glow) D.glow(ctx, sd * 105, -40, 80, 'rgba(220,240,255,A)', o.glow); }
  ctx.fillStyle = dk('#d0103a', lt); ctx.beginPath(); ctx.arc(0, -150, 26, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = 'rgba(40,14,8,0.6)'; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(10, -10); ctx.quadraticCurveTo(40, 70, 0, 90); ctx.stroke();
  ctx.strokeStyle = dk('#ffcf3a', lt); ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(52, 96, 44, 0, Math.PI * 2); ctx.stroke(); ctx.strokeStyle = dk('#ffcf3a', lt); ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(90, 80); ctx.quadraticCurveTo(200, 0, 270, -80); ctx.stroke();
  // the smile: far too wide, up to the ears
  const w = lerp(150, 250, grin);
  ctx.fillStyle = '#1a0606'; ctx.beginPath(); ctx.moveTo(-w, 150); ctx.quadraticCurveTo(0, 150 + 120 + grin * 60, w, 150); ctx.quadraticCurveTo(0, 190 + grin * 30, -w, 150); ctx.fill();
  ctx.fillStyle = '#efe6d6'; for (let i = -5; i <= 5; i++) { const x = i * w / 6.2; ctx.fillRect(x - 9, 158 + Math.abs(i) * -3 + 14, 16, 24); }
  ctx.restore();
}
// the rules note (written by the old mehndiwali), on the cone tray
function note(ctx, t, o = {}) {
  ctx.save(); ctx.translate(560, 930); ctx.rotate(-0.05);
  ctx.fillStyle = 'rgba(0,0,0,0.5)'; ctx.fillRect(-350, -220, 720, 470);
  const pg = ctx.createLinearGradient(-360, 0, 360, 0); pg.addColorStop(0, '#f4e4bc'); pg.addColorStop(0.7, '#e2c690'); pg.addColorStop(1, '#9a7a44');
  ctx.fillStyle = pg; ctx.beginPath(); ctx.moveTo(-360, -240); ctx.lineTo(350, -228); ctx.lineTo(360, 220); ctx.lineTo(-350, 236); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = 'rgba(122,42,12,0.5)'; ctx.lineWidth = 4; for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.arc(-310 + i * 18, 190, 8, 0, Math.PI * 2); ctx.stroke(); }
  ctx.fillStyle = 'rgba(240,240,230,0.6)'; ctx.fillRect(-60, -262, 120, 40);
  ctx.fillStyle = '#2a1608'; ctx.font = '56px Serif4i'; ctx.textAlign = 'left';
  const a1 = clamp((t - (o.l1 || 0)) / 0.25), a2 = clamp((t - (o.l2 || 0)) / 0.25);
  ctx.globalAlpha = 0.25 + 0.75 * a1; ctx.fillText('1. Every hand', -310, -95); ctx.fillText('    gets mehndi.', -310, -32);
  ctx.globalAlpha = 0.25 + 0.75 * a2; ctx.fillStyle = '#8a1010'; ctx.fillText('2. Never write a name', -310, 50); ctx.fillText('    in her palm.', -310, 112);
  ctx.globalAlpha = 0.8; ctx.font = '36px Serif4i'; ctx.fillStyle = '#5a3a18'; ctx.fillText('— the old mehndiwali', -90, 190);
  ctx.globalAlpha = 1; ctx.restore();
  const sh = ctx.createLinearGradient(700, 0, 1000, 0); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = sh; ctx.fillRect(0, 0, 1080, 1920);
}
// a row of guests' hands held out to you (from the bottom), each gets its pattern in turn. k 0..1
function handsRow(ctx, t, o = {}) {
  const lt = o.lt ?? 1, k = o.k || 0;
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, '#ffcf3a'); bg.addColorStop(0.5, '#ff5aa5'); bg.addColorStop(1, '#2fae5e'); ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  for (let i = 0; i < 30; i++) D.glow(ctx, hash(i * 3.1) * 1300 - 110, hash(i * 5.7) * 1000, 30 + hash(i) * 40, 'rgba(255,240,190,A)', 0.4);
  const sleeves = ['#7a2a9a', '#2fae5e', '#ff7a1c', '#1f8a9a', '#e0206a'];
  for (let i = 0; i < 5; i++) {
    const x = 120 + i * 210, y = 1000 + (i % 2) * 90;
    ctx.save(); ctx.translate(x, y); ctx.scale(0.42, 0.42); ctx.translate(-540, -1060); ctx.translate(0, Math.sin(t * 1.5 + i) * 10);
    ctx.fillStyle = sleeves[i]; ctx.fillRect(330, 1500, 420, 900);
    bigPalm(ctx, t, { lt, k: clamp(k * 5 - i), her: false });
    ctx.restore();
  }
  if (o.cone) cone(ctx, o.cone[0], o.cone[1], lt);
}

module.exports = { courtyard, aunty, arm, armPts, seated, stall, sign, diya, bigPalm, cone, grip, face, note, handsRow, headPos, palmSmall, AUNTY, PALM, SHOULDER, YOUHAND, GUESTS, FLOOR, dk };
