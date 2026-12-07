// NIGHT SHIFT S3 Ep 6 — the vidaai car (v4 look). Palette: the bride's home at night: a cream facade drowned in golden
// fairy-light cascades, a marigold + mango-leaf toran over the gate, halogen poles, a red carpet, rice and rose petals; the white
// doli car dressed in red roses and white rajnigandha strings. Lights-out = deep indigo-black, only the tail lights and her
// gold border catch light. World = 1080x1920, ground line FLOOR = 1180.
// The monster: the bride, far taller than the car (head and veil far above its roof); folded in the back seat her veil keeps
// rising and bends the roof up into a dome. Under the veil: your face.
const D = require('./draw');
const L = require('./look4');
const B = require('./sets_buffet');
const Wd8 = require('./sets_wedding');
const { clamp, lerp, E, hash } = D;
const { mix, rgba } = L;
const PI = Math.PI;

const FLOOR = 1180;
const DARK = '#0c0a18';
const dk = (c, lt) => mix(c, DARK, (1 - lt) * 0.92);

// ---------------------------------------------------------------- the bride's home at the gate
// o.ox: horizontal scroll (parallax for driving shots), o.popAt: lights pop off from this time, o.gate (draw the gate/toran)
function facade(ctx, t, lt, o = {}) {
  const ox = o.ox || 0;
  const sky = ctx.createLinearGradient(0, -900, 0, 300); sky.addColorStop(0, dk('#1a1036', lt * 0.6)); sky.addColorStop(1, dk('#5a2a6a', lt));
  ctx.fillStyle = sky; ctx.fillRect(-800, -900, 2680, 1300);
  ctx.save(); ctx.translate(-ox, 0);
  const x0 = Math.floor((ox - 900) / 620) * 620, x1 = ox + 2000;
  for (let hx = x0; hx < x1; hx += 620) {                   // a row of houses, each 620 wide
    const k = Math.round(hx / 620), wall = ['#f3d9b0', '#f6cfa0', '#efd6c0'][((k % 3) + 3) % 3];
    const top = 150 + hash(k * 3.3) * 60;
    ctx.fillStyle = dk(wall, lt); ctx.fillRect(hx, top, 616, FLOOR - top);
    ctx.fillStyle = dk('#c88a58', lt); ctx.fillRect(hx, top - 18, 616, 22);            // parapet
    for (const wy of [top + 140, top + 520]) for (const wx of [hx + 70, hx + 410]) {   // lit windows
      ctx.fillStyle = dk('#6a3a1e', lt); ctx.fillRect(wx - 6, wy - 6, 152, 222);
      const wg = ctx.createLinearGradient(0, wy, 0, wy + 210); wg.addColorStop(0, dk('#ffe6a0', lt)); wg.addColorStop(1, dk('#ffb050', lt));
      ctx.fillStyle = wg; ctx.fillRect(wx, wy, 140, 210);
      ctx.fillStyle = dk('#8a4a22', lt); ctx.fillRect(wx + 66, wy, 8, 210); ctx.fillRect(wx, wy + 100, 140, 8);
    }
    ctx.fillStyle = dk('#7a3a1a', lt); ctx.fillRect(hx, top + 430, 616, 14);        // balcony rail
    for (let r = 0; r < 24; r++) ctx.fillRect(hx + r * 26, top + 380, 5, 56);
  }
  // fairy-light cascades (jhalar): dense vertical strands of warm bulbs over every facade
  for (let i = Math.floor((ox - 900) / 24); i < (ox + 2000) / 24; i++) {
    const x = i * 24, len = 420 + hash(i * 1.37) * 640, y0 = 150 + hash(Math.floor(x / 620) * 3.3) * 60;
    const on = o.popAt === undefined ? 1 : (t < o.popAt + clamp((x - ox) / 1080, 0, 1) * 0.5 + hash(i) * 0.12 ? 1 : 0);
    const b = lt * on;
    ctx.strokeStyle = dk('#5a3a20', Math.max(lt, 0.2)); ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(x, y0); ctx.lineTo(x, y0 + len); ctx.stroke();
    for (let y = y0 + 8; y < y0 + len; y += 22) {
      const tw = 0.75 + 0.25 * Math.sin(t * 4 + i * 0.7 + y * 0.03);
      ctx.fillStyle = b > 0.05 ? mix('#7a5a30', (i + Math.floor(y / 22)) % 7 ? '#fff0b0' : '#ffb0c0', b * tw) : '#1a1426';
      ctx.fillRect(x - 2.5, y - 2.5, 5, 5);
    }
    if (b > 0.05 && i % 2 === 0) D.glow(ctx, x, y0 + len * 0.45, 70, 'rgba(255,214,140,A)', 0.16 * b);
  }
  ctx.restore();
}
function gate(ctx, t, lt, o = {}) {
  facade(ctx, t, lt, o);
  const gx = o.gx ?? 540;
  // halogen poles either side
  for (const px of [gx - 520, gx + 520]) {
    ctx.fillStyle = dk('#3a3040', lt); ctx.fillRect(px - 8, 220, 16, FLOOR - 220);
    const on = o.popAt === undefined || t < o.popAt + 0.35 ? lt : 0;
    ctx.fillStyle = on > 0.05 ? '#fffbe8' : '#2a2436'; D.rrect(ctx, px - 46, 190, 92, 40, 10); ctx.fill();
    if (on > 0.05) { D.glow(ctx, px, 210, 260, 'rgba(255,240,200,A)', 0.55 * on); L.beam(ctx, px, 228, 0, 900, 90, 520, '#fff2d0', 0.16 * on); }
  }
  // gate pillars wrapped in marigold, the open iron gate, the toran
  for (const s of [-1, 1]) {
    const px = gx + s * 330;
    ctx.fillStyle = dk('#f6e4c8', lt); ctx.fillRect(px - 44, 560, 88, FLOOR - 560);
    ctx.fillStyle = dk('#d8b088', lt); ctx.fillRect(px - 54, 540, 108, 32);
    for (let k = 0; k < 26; k++) { const y = 590 + k * 23; ctx.fillStyle = dk(k % 2 ? '#ff9d1c' : '#ffd23a', lt); ctx.beginPath(); ctx.arc(px + Math.sin(k * 1.3) * 34, y, 13, 0, PI * 2); ctx.fill(); }
    ctx.strokeStyle = dk('#2a1a26', lt); ctx.lineWidth = 6;                            // gate leaf swung open against the wall
    for (let k = 0; k < 7; k++) { const x = px + s * (60 + k * 16); ctx.beginPath(); ctx.moveTo(x, 760); ctx.lineTo(x, FLOOR - 10); ctx.stroke(); }
    ctx.beginPath(); ctx.moveTo(px + s * 56, 770); ctx.lineTo(px + s * 160, 770); ctx.moveTo(px + s * 56, FLOOR - 40); ctx.lineTo(px + s * 160, FLOOR - 40); ctx.stroke();
  }
  // toran: marigold rope + mango leaves, sagging between the pillars
  for (let k = 0; k <= 40; k++) {
    const u = k / 40, x = lerp(gx - 330, gx + 330, u), y = 560 + Math.sin(u * PI) * 70 + Math.sin(t * 1.2 + k) * 2;
    ctx.fillStyle = dk(k % 3 ? '#ff8a10' : '#ffd23a', lt); ctx.beginPath(); ctx.arc(x, y, 15, 0, PI * 2); ctx.fill();
    if (k % 3 === 0) { ctx.fillStyle = dk('#3a8a2a', lt); ctx.beginPath(); ctx.ellipse(x, y + 42, 10, 30, Math.sin(t + k) * 0.1, 0, PI * 2); ctx.fill(); }
  }
  ground(ctx, t, lt, o);
}
function ground(ctx, t, lt, o = {}) {
  const gx = o.gx ?? 540;
  const fg = ctx.createLinearGradient(0, FLOOR, 0, 1920); fg.addColorStop(0, dk('#b89a86', lt)); fg.addColorStop(1, dk('#8a6a5a', lt));
  ctx.fillStyle = fg; ctx.fillRect(-800, FLOOR, 2680, 1600);
  // light pools from the halogens
  if (lt > 0.05) for (const px of [gx - 520, gx + 520]) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createRadialGradient(px, FLOOR + 160, 20, px, FLOOR + 160, 520); g.addColorStop(0, rgba('#ffe8c0', 0.22 * lt)); g.addColorStop(1, rgba('#ffe8c0', 0)); ctx.fillStyle = g; ctx.fillRect(px - 600, FLOOR - 100, 1200, 900); ctx.restore(); }
  if (o.carpet !== false) {
    ctx.fillStyle = dk('#c2142e', lt); ctx.beginPath(); ctx.moveTo(gx - 150, FLOOR); ctx.lineTo(gx + 150, FLOOR); ctx.lineTo(gx + 560, 2000); ctx.lineTo(gx - 560, 2000); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = dk('#ffc23a', lt); ctx.lineWidth = 7; for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(gx + s * 132, FLOOR); ctx.lineTo(gx + s * 520, 2000); ctx.stroke(); }
  }
  for (let i = 0; i < 70; i++) { const x = hash(i * 1.7) * 1300 - 110, y = FLOOR + 14 + hash(i * 2.9) * 760; ctx.fillStyle = dk(i % 3 ? '#ff3a6a' : '#ffb21a', lt); ctx.beginPath(); ctx.ellipse(x, y, 8 + (y - FLOOR) / 80, 4 + (y - FLOOR) / 160, i, 0, PI * 2); ctx.fill(); }
  ctx.fillStyle = dk('#fffaf0', lt); for (let i = 0; i < 160; i++) { const x = hash(i * 4.1) * 1200 - 60, y = FLOOR + 10 + hash(i * 6.3) * 700; ctx.fillRect(x, y, 3 + (y - FLOOR) / 300, 2); }   // rice grains
}
// ---------------------------------------------------------------- the doli car (profile, nose to the LEFT)
// (x,y) = centre of the car on the ground, s = scale (1 => 460 units = 1000 px long). o: bulge 0..1 (roof dome), door 0..1
// (rear door open toward camera), inside(ctx, u) draws occupants (clipped to the windows), tail, head, lt, roll (wheel turn), sink
const CAR_U = 1000 / 460;
function cabinPath(ctx, u, bulge) {
  const rb = 150 * bulge;
  ctx.beginPath(); ctx.moveTo(-150 * u, -78 * u); ctx.lineTo(-98 * u, -136 * u);
  ctx.bezierCurveTo(-60 * u, (-140 - rb * 0.9) * u, 60 * u, (-140 - rb) * u, 96 * u, (-136 - rb * 0.2) * u);
  ctx.lineTo(150 * u, -80 * u); ctx.closePath();
}
function car(ctx, x, y, s, t, o = {}) {
  const lt = o.lt ?? 1, u = s * CAR_U, bulge = o.bulge || 0;
  const white = dk('#f6f4f0', lt), white2 = dk('#cfd2d8', lt), glass = dk('#2a2c3e', lt), chrome = dk('#e8e8f0', lt);
  ctx.save(); ctx.translate(x, y - (o.sink || 0) * 8 * u); ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  // shadow
  ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.beginPath(); ctx.ellipse(0, 4 * u, 250 * u, 12 * u, 0, 0, PI * 2); ctx.fill();
  // cabin (greenhouse): body colour pillars + windows
  cabinPath(ctx, u, bulge); ctx.fillStyle = white; ctx.fill(); ctx.strokeStyle = dk('#8a8c98', lt); ctx.lineWidth = 2 * u; ctx.stroke();
  // windows (front + rear) clipped, interior drawn by o.inside
  ctx.save(); cabinPath(ctx, u, bulge); ctx.clip();
  ctx.fillStyle = glass; ctx.fillRect(-160 * u, (-300 - 150 * bulge) * u, 320 * u, 230 * u);
  if (o.inside) { ctx.save(); o.inside(ctx, u); ctx.restore(); }
  ctx.fillStyle = rgba('#ffffff', 0.07 * lt + 0.02); ctx.beginPath(); ctx.moveTo(-90 * u, -132 * u); ctx.lineTo(-40 * u, -132 * u); ctx.lineTo(-90 * u, -80 * u); ctx.lineTo(-140 * u, -80 * u); ctx.fill();  // glare
  ctx.restore();
  ctx.fillStyle = white; ctx.fillRect(-6 * u, (-140 - 150 * bulge) * u, 10 * u, (62 + 150 * bulge) * u);   // B pillar
  ctx.beginPath(); ctx.moveTo(-150 * u, -78 * u); ctx.lineTo(-98 * u, -136 * u); ctx.lineTo(-92 * u, -136 * u); ctx.lineTo(-138 * u, -78 * u); ctx.fill();
  // roof stretch marks when bulging
  if (bulge > 0.05) { ctx.strokeStyle = rgba('#7a7c88', 0.6 * bulge); ctx.lineWidth = 1.4 * u; for (let k = -3; k <= 3; k++) { ctx.beginPath(); ctx.moveTo(k * 22 * u, (-138 - 150 * bulge * (1 - Math.abs(k) / 5)) * u); ctx.lineTo(k * 30 * u, -130 * u); ctx.stroke(); } }
  // lower body
  ctx.beginPath(); ctx.moveTo(-232 * u, -38 * u); ctx.quadraticCurveTo(-236 * u, -66 * u, -200 * u, -72 * u); ctx.lineTo(-150 * u, -80 * u); ctx.lineTo(150 * u, -82 * u);
  ctx.lineTo(214 * u, -76 * u); ctx.quadraticCurveTo(236 * u, -70 * u, 234 * u, -40 * u); ctx.lineTo(230 * u, -20 * u); ctx.lineTo(-230 * u, -20 * u); ctx.closePath();
  const bg = ctx.createLinearGradient(0, -82 * u, 0, -20 * u); bg.addColorStop(0, white); bg.addColorStop(0.55, white); bg.addColorStop(1, white2);
  ctx.fillStyle = bg; ctx.fill(); ctx.strokeStyle = dk('#8a8c98', lt); ctx.lineWidth = 2 * u; ctx.stroke();
  ctx.strokeStyle = chrome; ctx.lineWidth = 2.4 * u; ctx.beginPath(); ctx.moveTo(-200 * u, -52 * u); ctx.lineTo(214 * u, -52 * u); ctx.stroke();
  ctx.strokeStyle = dk('#9a9ca8', lt); ctx.lineWidth = 1.2 * u; ctx.beginPath(); ctx.moveTo(-4 * u, -80 * u); ctx.lineTo(-4 * u, -22 * u); ctx.moveTo(-112 * u, -80 * u); ctx.lineTo(-112 * u, -22 * u); ctx.moveTo(118 * u, -82 * u); ctx.lineTo(118 * u, -22 * u); ctx.stroke();
  // lights
  const hl = o.head ? 1 : 0.35;
  ctx.fillStyle = mix('#c8c8b8', '#fffbe0', hl * lt); ctx.beginPath(); ctx.ellipse(-226 * u, -56 * u, 7 * u, 9 * u, 0, 0, PI * 2); ctx.fill();
  if (o.head) D.glow(ctx, -232 * u, -56 * u, 60 * u, 'rgba(255,248,220,A)', 0.6);
  const tl = o.tail ?? 0.4;
  ctx.fillStyle = mix('#5a1010', '#ff2a2a', tl); ctx.fillRect(224 * u, -66 * u, 10 * u, 22 * u);
  if (tl > 0.5) D.glow(ctx, 236 * u, -55 * u, 70 * u, 'rgba(255,40,40,A)', 0.5 * tl);
  // wheels
  for (const wx of [-150, 152]) {
    ctx.fillStyle = dk('#16141c', lt); ctx.beginPath(); ctx.arc(wx * u, -20 * u, 31 * u, 0, PI * 2); ctx.fill();
    ctx.fillStyle = dk('#b8bcc8', lt); ctx.beginPath(); ctx.arc(wx * u, -20 * u, 17 * u, 0, PI * 2); ctx.fill();
    ctx.strokeStyle = dk('#6a6e7a', lt); ctx.lineWidth = 2.4 * u; const r = (o.roll || 0);
    for (let k = 0; k < 5; k++) { const a = r + k * PI * 0.4; ctx.beginPath(); ctx.moveTo(wx * u, -20 * u); ctx.lineTo(wx * u + Math.cos(a) * 15 * u, -20 * u + Math.sin(a) * 15 * u); ctx.stroke(); }
  }
  // flowers: rose + rajnigandha strings along the roof line and the waist, a heart of roses on the bonnet, ribbon
  const roofY = (xx) => { const k = clamp((xx + 98) / 194); const by = -136 - 4 * Math.sin(k * PI) - 150 * bulge * Math.sin(k * PI) * (0.9 + 0.1 * k); return xx < -98 ? lerp(-78, -136, (xx + 150) / 52) : xx > 96 ? lerp(-136 - 150 * bulge * 0.2, -80, (xx - 96) / 54) : by; };
  for (let k = 0; k <= 34; k++) {
    const xx = lerp(-146, 146, k / 34), yy = roofY(xx) - 3;
    const fall = o.fall ? clamp(o.fall - hash(k) * 0.6) : 0;
    ctx.fillStyle = dk(k % 2 ? '#e0102a' : '#fffaf0', lt); ctx.beginPath(); ctx.arc(xx * u + fall * hash(k * 2) * 60 * u, (yy + fall * 120) * u, 5.2 * u, 0, PI * 2); ctx.fill();
  }
  for (let k = 0; k <= 22; k++) { const xx = lerp(-200, 212, k / 22), sag = Math.sin((k % 4) / 4 * PI) * 6; ctx.fillStyle = dk(k % 2 ? '#ffffff' : '#ff3a5a', lt); ctx.beginPath(); ctx.arc(xx * u, (-46 + sag) * u, 4 * u, 0, PI * 2); ctx.fill(); }
  ctx.save(); ctx.translate(-186 * u, -84 * u); ctx.fillStyle = dk('#d00a26', lt);       // rose heart on the bonnet (side-on)
  ctx.beginPath(); ctx.moveTo(0, 6 * u); ctx.bezierCurveTo(-30 * u, -6 * u, -24 * u, -30 * u, -6 * u, -24 * u); ctx.bezierCurveTo(0, -30 * u, 26 * u, -20 * u, 12 * u, 6 * u); ctx.closePath(); ctx.fill();
  for (let k = 0; k < 9; k++) { ctx.fillStyle = dk(k % 2 ? '#ff2a4a' : '#9a0018', lt); ctx.beginPath(); ctx.arc((-16 + hash(k) * 26) * u, (-18 + hash(k * 3) * 18) * u, 4 * u, 0, PI * 2); ctx.fill(); }
  ctx.restore();
  ctx.strokeStyle = dk('#ff4a6a', lt); ctx.lineWidth = 3 * u; ctx.beginPath(); ctx.moveTo(-150 * u, -80 * u); ctx.quadraticCurveTo(-176 * u, -64 * u + Math.sin(t * 3) * 4 * u, -170 * u, -40 * u); ctx.stroke();
  // rear door swung open toward camera
  if (o.door > 0.01) {
    const d = E.inOut(clamp(o.door));
    ctx.save(); ctx.transform(1 - 0.5 * d, 0.12 * d, 0, 1, 0, 0);
    ctx.fillStyle = white; ctx.beginPath(); ctx.moveTo(-4 * u, -136 * u); ctx.lineTo(96 * u, -136 * u); ctx.lineTo(118 * u, -82 * u); ctx.lineTo(118 * u, -22 * u); ctx.lineTo(-4 * u, -22 * u); ctx.closePath();
    ctx.globalAlpha = d; ctx.fill(); ctx.strokeStyle = dk('#8a8c98', lt); ctx.lineWidth = 2 * u; ctx.stroke(); ctx.globalAlpha = 1;
    ctx.restore();
  }
  ctx.restore();
}
// ---------------------------------------------------------------- the bride
// feet at (x,y), height h. o: throw 0..1 (arms swing back over her head, rice), veil 0..1 (lifted), face 'you', lt, bend (head tilt),
// lean (whole-body lean), drive (seated at the wheel: draws only from the hips up, arms forward)
function bride(ctx, x, y, h, t, o = {}) {
  const lt = o.lt ?? 1, u = h / 100, br = Math.sin(t * 1.2) * 0.35 * u;
  const red = dk('#c0141e', lt), red2 = dk('#7a0a12', lt), gold = dk('#f2b844', lt), skin = dk('#9c4a24', lt);
  ctx.save(); ctx.translate(x, y); ctx.rotate(o.lean || 0); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  if (!o.drive) {
    ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.beginPath(); ctx.ellipse(0, 0, 28 * u, 3 * u, 0, 0, PI * 2); ctx.fill();
    // lehenga: a wide bell, heavy gold border, embroidered panels
    const sway = Math.sin(t * 0.9) * 1.2 * u;
    const g = ctx.createLinearGradient(-26 * u, 0, 26 * u, 0); g.addColorStop(0, red2); g.addColorStop(0.4, red); g.addColorStop(0.7, red); g.addColorStop(1, red2);
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-6 * u, -50 * u); ctx.bezierCurveTo(-14 * u, -30 * u, -26 * u + sway, -10 * u, -27 * u + sway, 0); ctx.lineTo(27 * u + sway, 0); ctx.bezierCurveTo(26 * u + sway, -10 * u, 14 * u, -30 * u, 6 * u, -50 * u); ctx.closePath(); ctx.fill();
    ctx.fillStyle = gold; ctx.fillRect(-27 * u + sway, -4.5 * u, 54 * u, 4.5 * u);
    ctx.strokeStyle = gold; ctx.lineWidth = 0.5 * u; ctx.globalAlpha = 0.7;
    for (let i = -4; i <= 4; i++) { ctx.beginPath(); ctx.moveTo(i * 1.4 * u, -49 * u); ctx.quadraticCurveTo(i * 3.8 * u, -25 * u, i * 6 * u + sway, -5 * u); ctx.stroke(); }
    ctx.globalAlpha = 1;
    for (let i = 0; i < 16; i++) D.glow(ctx, lerp(-24, 24, i / 15) * u + sway, -2.2 * u, 2.4 * u, 'rgba(255,214,120,A)', 0.45 * lt);
  }
  // choli + long torso
  ctx.translate(0, br);
  { // the dupatta's back drape: from the crown down behind the shoulders to the knees (behind torso and arms)
    const vg = ctx.createLinearGradient(0, -100 * u, 0, -20 * u); vg.addColorStop(0, dk('#d81c2a', lt)); vg.addColorStop(1, dk('#8a0c16', lt));
    ctx.fillStyle = vg; ctx.beginPath(); ctx.moveTo(-9 * u, -98 * u); ctx.quadraticCurveTo(-16 * u, -80 * u, -15 * u, -22 * u); ctx.quadraticCurveTo(0, -18 * u, 15 * u, -22 * u); ctx.quadraticCurveTo(16 * u, -80 * u, 9 * u, -98 * u); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = dk('#f2b844', lt); ctx.lineWidth = 1.1 * u; ctx.beginPath(); ctx.moveTo(-15 * u, -22 * u); ctx.quadraticCurveTo(0, -18 * u, 15 * u, -22 * u); ctx.stroke();
  }
  ctx.fillStyle = red; ctx.beginPath(); ctx.moveTo(-6 * u, -50 * u); ctx.lineTo(-8 * u, -79 * u); ctx.lineTo(8 * u, -79 * u); ctx.lineTo(6 * u, -50 * u); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = gold; ctx.lineWidth = 1.2 * u; ctx.beginPath(); ctx.moveTo(-6 * u, -51 * u); ctx.lineTo(6 * u, -51 * u); ctx.stroke();
  // arms: too long, mehndi hands, red-and-white chooda, gold kaleere swinging
  const th = E.inOut(clamp(o.throw || 0));
  const arm = (s) => {
    ctx.save(); ctx.translate(s * 8 * u, -77 * u);
    const len = 50 * u, ang = o.drive ? -s * 0.9 + 0.05 * Math.sin(t * 2) : lerp(s * 0.06, s * 2.6, th) + (o.reach ? -s * 0.7 : 0);
    ctx.rotate(ang);
    ctx.fillStyle = red2; ctx.beginPath(); ctx.moveTo(-2 * u, 0); ctx.lineTo(2 * u, 0); ctx.lineTo(1.3 * u, len); ctx.lineTo(-1.3 * u, len); ctx.closePath(); ctx.fill();
    for (let b = 0; b < 9; b++) { ctx.strokeStyle = b % 3 ? dk('#e01020', lt) : dk('#fff6ea', lt); ctx.lineWidth = 0.8 * u; ctx.beginPath(); ctx.moveTo(-1.9 * u, len - 16 * u + b * 1.2 * u); ctx.lineTo(1.9 * u, len - 16 * u + b * 1.2 * u); ctx.stroke(); }
    for (let k = 0; k < 3; k++) { const sw = Math.sin(t * 3 + k + s) * 0.3; ctx.fillStyle = gold; ctx.beginPath(); ctx.ellipse((k - 1) * 1.2 * u + sw * u, len - 3 * u + k * 0.4 * u, 0.8 * u, 2.4 * u, sw, 0, PI * 2); ctx.fill(); }
    ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, len + 2 * u, 1.8 * u, 2.8 * u, 0, 0, PI * 2); ctx.fill();
    ctx.strokeStyle = skin; ctx.lineWidth = 0.7 * u; for (let f = -2; f <= 2; f++) { ctx.beginPath(); ctx.moveTo(f * 0.7 * u, len + 4 * u); ctx.lineTo(f * 0.9 * u, len + (10 - Math.abs(f)) * u); ctx.stroke(); }
    ctx.restore();
  };
  arm(-1); arm(1);
  // head + dupatta (ghoonghat) falling over the face to the chest and down her back
  ctx.save(); ctx.translate(0, -88 * u); ctx.rotate(o.bend || 0);
  const veil = E.inOut(clamp(o.veil || 0));
  ctx.fillStyle = dk('#c81a26', lt); ctx.beginPath(); ctx.ellipse(0, 0, 10.5 * u, 12 * u, 0, 0, PI * 2); ctx.fill();   // dupatta over the crown
  // the face area: hidden by the front veil unless lifted
  if (veil > 0.02 && o.face === 'you') {
    ctx.save(); ctx.beginPath(); ctx.ellipse(0, 0, 6 * u, 8 * u, 0, 0, PI * 2); ctx.clip();
    ctx.fillStyle = dk('#b77a50', lt); ctx.fillRect(-7 * u, -9 * u, 14 * u, 18 * u);
    ctx.fillStyle = '#0b0706'; ctx.beginPath(); ctx.ellipse(0, -6 * u, 7 * u, 4 * u, 0, PI, 0); ctx.fill();
    for (const s of [-1, 1]) { ctx.fillStyle = '#efe6da'; ctx.beginPath(); ctx.ellipse(s * 2.4 * u, -0.5 * u, 1.6 * u, 1.1 * u, 0, 0, PI * 2); ctx.fill(); ctx.fillStyle = '#100808'; ctx.beginPath(); ctx.arc(s * 2.4 * u, -0.5 * u, 0.5 * u, 0, PI * 2); ctx.fill(); }
    ctx.strokeStyle = '#2a0e08'; ctx.lineWidth = 0.7 * u; ctx.beginPath(); ctx.moveTo(-3.6 * u, 3.6 * u); ctx.quadraticCurveTo(0, 6.4 * u, 3.6 * u, 3.6 * u); ctx.stroke();
    ctx.restore();
  }
  ctx.save(); ctx.translate(0, -veil * 12 * u); ctx.scale(1, 1 - veil * 0.65);
  ctx.fillStyle = dk('#b0121e', lt); ctx.globalAlpha = 0.97;
  ctx.beginPath(); ctx.moveTo(-9 * u, -6 * u); ctx.quadraticCurveTo(0, -16 * u, 9 * u, -6 * u); ctx.lineTo(11 * u, 22 * u); ctx.quadraticCurveTo(0, 26 * u, -11 * u, 22 * u); ctx.closePath(); ctx.fill();
  ctx.globalAlpha = 1;
  ctx.save(); ctx.clip(); ctx.strokeStyle = rgba('#ffd28a', 0.14 * lt + 0.04); ctx.lineWidth = 0.25 * u;
  for (let i = -14; i <= 14; i++) { ctx.beginPath(); ctx.moveTo(i * 1.3 * u - 12 * u, -16 * u); ctx.lineTo(i * 1.3 * u + 12 * u, 26 * u); ctx.stroke(); ctx.beginPath(); ctx.moveTo(i * 1.3 * u + 12 * u, -16 * u); ctx.lineTo(i * 1.3 * u - 12 * u, 26 * u); ctx.stroke(); }
  ctx.fillStyle = 'rgba(0,0,0,0.22)'; ctx.beginPath(); ctx.ellipse(0, 1 * u, 6 * u, 8 * u, 0, 0, PI * 2); ctx.fill();   // the head shape pressing through
  ctx.restore();
  ctx.strokeStyle = gold; ctx.lineWidth = 1.3 * u; ctx.beginPath(); ctx.moveTo(-11 * u, 22 * u); ctx.quadraticCurveTo(0, 26 * u, 11 * u, 22 * u); ctx.stroke();
  for (let k = 0; k < 9; k++) D.glow(ctx, lerp(-10, 10, k / 8) * u, (23 + Math.sin(k / 8 * PI) * 2.6) * u, 1.6 * u, 'rgba(255,214,120,A)', 0.6 * lt + 0.15);
  ctx.restore();
  ctx.strokeStyle = gold; ctx.lineWidth = 1.1 * u; ctx.beginPath(); ctx.ellipse(0, -1 * u, 10.5 * u, 12.5 * u, 0, PI * 1.08, PI * 1.92); ctx.stroke();
  D.glow(ctx, 0, -12 * u, 3.6 * u, 'rgba(255,226,150,A)', 0.5 + 0.3 * Math.sin(t * 3));          // maang tikka
  if (o.eyes) for (const s of [-1, 1]) D.glow(ctx, s * 2.4 * u, 0, 2.6 * u, 'rgba(255,240,220,A)', o.eyes);
  ctx.restore();
  ctx.restore();
}
// rice grains thrown back over her head: burst from (x,y) at t0, k = time since
function rice(ctx, x, y, k, s = 1, lt = 1) {
  if (k < 0 || k > 2.2) return;
  for (let i = 0; i < 70; i++) {
    const a = -PI / 2 + (hash(i * 1.9) - 0.5) * 1.6, v = (380 + hash(i * 3.7) * 520) * s;
    const px = x + Math.cos(a) * v * k * 0.9, py = y + Math.sin(a) * v * k + 900 * s * k * k;
    ctx.fillStyle = rgba('#fffdf4', (1 - k * 0.35) * (0.4 + 0.6 * lt)); ctx.save(); ctx.translate(px, py); ctx.rotate(i); ctx.fillRect(-4 * s, -6 * s, 8 * s, 12 * s); ctx.restore();
    if (i % 4 === 0) D.glow(ctx, px, py, 18 * s, 'rgba(255,250,230,A)', 0.6 * lt);
  }
}
// ---------------------------------------------------------------- the family
const FAM = [[110, 1240, 330, 0], [250, 1270, 360, 2], [60, 1360, 440, 4], [960, 1240, 330, 1], [830, 1270, 360, 3], [1020, 1360, 440, 5]];
function relative(ctx, x, y, h, t, seed, o = {}) {
  const lt = o.lt ?? 1, u = h / 100;
  B.guest(ctx, x, y, h, t, seed, { lt, stare: o.stare, noPlate: !o.plate });
  const skin = dk(seed % 3 ? '#a8703e' : '#c98a5a', lt);
  if (o.cry) { ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(x, y - 93 * u, 3.2 * u, 2 * u, 0, 0, PI * 2); ctx.fill(); ctx.strokeStyle = '#140a0a'; ctx.lineWidth = 0.8 * u; ctx.beginPath(); ctx.arc(x, y - 91 * u, 2.2 * u, PI + 0.3, -0.3); ctx.stroke(); }
  if (o.cry) { const sob = Math.sin(t * 7 + seed) * 0.8 * u; ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(x + 3 * u, y - 94 * u + sob, 3 * u, 3.6 * u, 0.3, 0, PI * 2); ctx.fill(); ctx.fillStyle = dk('#fffaf0', lt); ctx.fillRect(x + 4 * u, y - 92 * u + sob, 4 * u, 4 * u); }
  if (o.wave) { const w = Math.sin(t * 6 + seed) * 0.4; ctx.strokeStyle = skin; ctx.lineWidth = 4.4 * u; ctx.beginPath(); ctx.moveTo(x + 11 * u, y - 80 * u); ctx.lineTo(x + (16 + w * 8) * u, y - 108 * u); ctx.stroke(); }
}
function family(ctx, t, lt, o = {}) { FAM.forEach(([x, y, h, sd]) => relative(ctx, x + (o.dx || 0), y, h, t, sd, { lt, cry: !o.wave, wave: o.wave, stare: o.stare })); }
// ---------------------------------------------------------------- inside the car
// driver POV: windshield (outside drawn by o.out), dashboard, wheel, your hands, the rear-view mirror (o.mirror callback), tassel
function cockpit(ctx, t, o = {}) {
  const lt = o.lt ?? 1;
  ctx.save(); ctx.beginPath(); ctx.moveTo(-200, 140); ctx.quadraticCurveTo(540, 60, 1280, 140); ctx.lineTo(1280, 1180); ctx.quadraticCurveTo(540, 1120, -200, 1180); ctx.closePath(); ctx.clip();
  if (o.out) o.out(ctx); else { ctx.fillStyle = DARK; ctx.fillRect(-200, 0, 1480, 1300); }
  ctx.restore();
  // roof lining + A pillars
  ctx.fillStyle = dk('#d8ccb8', lt * 0.8); ctx.beginPath(); ctx.moveTo(-300, -300); ctx.lineTo(1380, -300); ctx.lineTo(1380, 140); ctx.quadraticCurveTo(540, 60, -300, 140); ctx.closePath(); ctx.fill();
  ctx.fillStyle = dk('#b8ac98', lt * 0.8); for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(540 + s * 840, 140); ctx.lineTo(540 + s * 700, 140); ctx.lineTo(540 + s * 840, 1180); ctx.lineTo(540 + s * 980, 1180); ctx.closePath(); ctx.fill(); }
  // flower strings hanging on the windshield edge
  for (let k = 0; k <= 30; k++) { const x = lerp(-80, 1160, k / 30), y = 120 + Math.sin(k / 30 * PI) * -40 + 26 + Math.sin(t * 1.5 + k) * 3; ctx.fillStyle = dk(k % 2 ? '#ff2a4a' : '#fffaf0', lt); ctx.beginPath(); ctx.arc(x, y, 11, 0, PI * 2); ctx.fill(); }
  // dashboard
  const dg = ctx.createLinearGradient(0, 1120, 0, 1920); dg.addColorStop(0, dk('#3a2a30', lt)); dg.addColorStop(1, dk('#140c12', lt));
  ctx.fillStyle = dg; ctx.beginPath(); ctx.moveTo(-300, 1170); ctx.quadraticCurveTo(540, 1100, 1380, 1170); ctx.lineTo(1380, 2200); ctx.lineTo(-300, 2200); ctx.closePath(); ctx.fill();
  for (let k = 0; k <= 22; k++) { const x = lerp(120, 980, k / 22), y = 1150 + Math.sin(k / 22 * PI) * 30; ctx.fillStyle = dk(k % 3 ? '#ff9d1c' : '#ffd23a', lt); ctx.beginPath(); ctx.arc(x, y, 16, 0, PI * 2); ctx.fill(); }   // marigold on the dash
  // steering wheel + your hands
  if (o.wheel !== false) {
    ctx.save(); ctx.translate(380, 1640); ctx.rotate(Math.sin(t * 0.6) * 0.05 + (o.turn || 0));
    ctx.strokeStyle = dk('#1a1418', lt); ctx.lineWidth = 46; ctx.beginPath(); ctx.arc(0, 0, 330, 0, PI * 2); ctx.stroke();
    ctx.strokeStyle = dk('#ff3a5a', lt); ctx.lineWidth = 8; ctx.setLineDash([18, 22]); ctx.beginPath(); ctx.arc(0, 0, 330, PI * 1.1, PI * 1.9); ctx.stroke(); ctx.setLineDash([]);
    ctx.fillStyle = dk('#221a20', lt); ctx.beginPath(); ctx.arc(0, 0, 90, 0, PI * 2); ctx.fill(); ctx.fillRect(-300, -20, 600, 40);
    for (const s of [-1, 1]) { ctx.fillStyle = dk('#9a6440', lt); ctx.beginPath(); ctx.ellipse(s * 300, -110, 70, 90, s * 0.5, 0, PI * 2); ctx.fill(); ctx.fillStyle = dk('#f4efe6', lt); ctx.fillRect(s * 300 - 80, -60, 160, 300); }
    ctx.restore();
  }
  // rear-view mirror
  const mk = o.mirrorTilt || 0;
  ctx.save(); ctx.translate(560, 300); ctx.rotate(-0.04 + mk * 0.12);
  ctx.fillStyle = dk('#1a1418', lt); ctx.fillRect(-12, -220, 24, 160);
  ctx.fillStyle = dk('#16121a', lt); D.rrect(ctx, -250, -80, 500, 170, 40); ctx.fill();
  ctx.save(); D.rrect(ctx, -236, -68, 472, 146, 32); ctx.clip();
  if (o.mirror) { ctx.save(); ctx.translate(0, 5); ctx.scale(0.44, 0.44); ctx.translate(-540, -960); o.mirror(ctx); ctx.restore(); } else { ctx.fillStyle = '#2a2230'; ctx.fillRect(-240, -70, 480, 150); }
  ctx.fillStyle = 'rgba(255,255,255,0.07)'; ctx.beginPath(); ctx.moveTo(-236, -68); ctx.lineTo(-80, -68); ctx.lineTo(-180, 78); ctx.lineTo(-236, 78); ctx.fill();
  ctx.restore();
  // marigold tassel swinging under the mirror
  const sw = Math.sin(t * 2.2) * 0.25 + (o.swing || 0);
  ctx.save(); ctx.translate(0, 90); ctx.rotate(sw); ctx.strokeStyle = dk('#ffd23a', lt); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 170); ctx.stroke();
  for (let k = 0; k < 6; k++) { ctx.fillStyle = dk(k % 2 ? '#ff8a10' : '#ffd23a', lt); ctx.beginPath(); ctx.arc(0, 30 + k * 26, 13, 0, PI * 2); ctx.fill(); }
  ctx.restore();
  ctx.restore();
}
// the old driver's card tucked in the sun visor: the 2 rules
function visorNote(ctx, t, o = {}) {
  ctx.save(); ctx.translate(o.x ?? 560, o.y ?? 900); ctx.rotate(o.rot ?? 0.04);
  ctx.fillStyle = 'rgba(0,0,0,0.4)'; ctx.fillRect(-350, -230, 720, 480);
  ctx.fillStyle = '#3a2a30'; ctx.fillRect(-420, -340, 840, 130);                                 // the visor edge
  const pg = ctx.createLinearGradient(-360, 0, 360, 0); pg.addColorStop(0, '#fff8e8'); pg.addColorStop(0.7, '#fbe8cc'); pg.addColorStop(1, '#e8c8a0');
  ctx.fillStyle = pg; ctx.beginPath(); ctx.moveTo(-360, -250); ctx.lineTo(350, -240); ctx.lineTo(360, 230); ctx.lineTo(-352, 240); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = '#c2142e'; ctx.lineWidth = 6; ctx.strokeRect(-330, -215, 670, 420);
  ctx.fillStyle = 'rgba(208,16,42,0.3)'; ctx.beginPath(); ctx.ellipse(-280, -160, 26, 34, 0.4, 0, PI * 2); ctx.fill();
  ctx.fillStyle = '#2a0a0a'; ctx.font = '56px Serif4i'; ctx.textAlign = 'left';
  const a1 = clamp((t - (o.l1 || 0)) / 0.25), a2 = clamp((t - (o.l2 || 0)) / 0.25);
  ctx.globalAlpha = 0.25 + 0.75 * a1; ctx.fillText("1. Don't stop till", -300, -100); ctx.fillText('    the lane ends.', -300, -38);
  ctx.globalAlpha = 0.25 + 0.75 * a2; ctx.fillStyle = '#9a0a1a'; ctx.fillText('2. Never look in', -300, 44); ctx.fillText('    the mirror.', -300, 106);
  ctx.globalAlpha = 0.8; ctx.font = '36px Serif4i'; ctx.fillStyle = '#5a1a18'; ctx.fillText('— the old driver', 40, 186);
  ctx.globalAlpha = 1; ctx.restore();
}
// the back seat seen from the front passenger seat: the bride folded, her veil pressing the roof up (o.rise 0..1)
function backSeat(ctx, t, o = {}) {
  const lt = o.lt ?? 1, rise = E.inOut(clamp(o.rise || 0));
  ctx.fillStyle = dk('#2a1a22', lt); ctx.fillRect(-300, -300, 1680, 2520);
  // rear window: the lit lane behind, blurred bokeh
  ctx.save(); ctx.beginPath(); ctx.moveTo(140, 420); ctx.lineTo(940, 420); ctx.lineTo(1000, 760); ctx.lineTo(80, 760); ctx.closePath(); ctx.clip();
  ctx.fillStyle = dk('#3a2040', lt); ctx.fillRect(0, 380, 1080, 400);
  for (let i = 0; i < 40; i++) { const x = (hash(i * 2.3) * 1200 + (o.scroll || 0) * (0.5 + hash(i) * 0.5)) % 1200 - 60; D.glow(ctx, x, 440 + hash(i * 5.1) * 300, 26 + hash(i) * 30, i % 5 ? 'rgba(255,210,130,A)' : 'rgba(255,120,160,A)', 0.6 * lt); }
  ctx.restore();
  // roof lining (stretches up with her head), C pillars
  ctx.fillStyle = dk('#e4d8c4', lt * 0.85); ctx.beginPath(); ctx.moveTo(-300, -300); ctx.lineTo(1380, -300); ctx.lineTo(1380, 400); ctx.lineTo(940, 420);
  ctx.quadraticCurveTo(700, 400 - 40, 600, 420 - 330 * rise); ctx.quadraticCurveTo(470, 380, 140, 420); ctx.lineTo(-300, 400); ctx.closePath(); ctx.fill();
  if (rise > 0.05) { ctx.strokeStyle = rgba('#8a7a68', 0.6 * rise); ctx.lineWidth = 3; for (let k = -4; k <= 4; k++) { ctx.beginPath(); ctx.moveTo(600 + k * 30, 420 - 330 * rise * (1 - Math.abs(k) / 6)); ctx.lineTo(600 + k * 90, 120); ctx.stroke(); } }
  // back seat
  ctx.fillStyle = dk('#efe0c8', lt); D.rrect(ctx, 0, 720, 1080, 620, 60); ctx.fill();
  ctx.strokeStyle = dk('#c8b498', lt); ctx.lineWidth = 6; for (const x of [360, 720]) { ctx.beginPath(); ctx.moveTo(x, 740); ctx.lineTo(x, 1320); ctx.stroke(); }
  ctx.fillStyle = dk('#d8c8b0', lt); D.rrect(ctx, -40, 1260, 1160, 400, 50); ctx.fill();
  // the bride, folded: knees up to her chin, back bent, head against the roof, veil rising with it
  const bx = 600, sc = 1;
  ctx.save(); ctx.translate(bx, 0);
  ctx.fillStyle = dk('#a0101a', lt); ctx.beginPath(); ctx.moveTo(-330, 1500); ctx.quadraticCurveTo(-360, 1000, -180, 860); ctx.lineTo(200, 860); ctx.quadraticCurveTo(380, 1000, 340, 1500); ctx.closePath(); ctx.fill();   // lehenga over knees
  ctx.fillStyle = dk('#f2b844', lt); ctx.fillRect(-340, 1470, 690, 30);
  for (const s of [-1, 1]) { ctx.fillStyle = dk('#c0141e', lt); ctx.beginPath(); ctx.ellipse(s * 120, 900, 130, 90, s * 0.2, 0, PI * 2); ctx.fill(); }   // knees
  // torso folded forward, then the neck bending up into the roof
  const hy = lerp(520, 520 - 330 * rise, 1), neck = 1 + rise * 0.9;
  ctx.fillStyle = dk('#b0121e', lt); ctx.beginPath(); ctx.moveTo(-170, 880); ctx.quadraticCurveTo(-200, 700, -80, hy + 200 * neck); ctx.lineTo(80, hy + 200 * neck); ctx.quadraticCurveTo(200, 700, 170, 880); ctx.closePath(); ctx.fill();
  ctx.save(); ctx.translate(-10, hy); ctx.rotate(-0.35 - 0.1 * rise);
  const vg = ctx.createLinearGradient(0, -200, 0, 300); vg.addColorStop(0, dk('#d81c2a', lt)); vg.addColorStop(1, dk('#7a0a12', lt));
  ctx.fillStyle = vg; ctx.beginPath(); ctx.ellipse(0, 40, 150, 230, 0, 0, PI * 2); ctx.fill();                         // veiled head pressed to the roof
  ctx.strokeStyle = dk('#f2b844', lt); ctx.lineWidth = 14; ctx.beginPath(); ctx.ellipse(0, 40, 156, 236, 0, PI * 0.1, PI * 0.9); ctx.stroke();
  ctx.fillStyle = 'rgba(0,0,0,0.25)'; ctx.beginPath(); ctx.ellipse(10, 20, 80, 110, 0, 0, PI * 2); ctx.fill();
  if (o.eyes) for (const s of [-1, 1]) D.glow(ctx, s * 32, 0, 30, 'rgba(255,240,220,A)', o.eyes);
  ctx.restore();
  // her long mehndi hands with chooda, resting on her knees
  for (const s of [-1, 1]) {
    ctx.save(); ctx.translate(s * 200, 960); ctx.rotate(s * 0.4);
    ctx.fillStyle = dk('#7a0a12', lt); ctx.fillRect(-26, -160, 52, 200);
    for (let b = 0; b < 8; b++) { ctx.fillStyle = b % 3 ? dk('#e01020', lt) : dk('#fff6ea', lt); ctx.fillRect(-30, -40 + b * 12, 60, 8); }
    ctx.fillStyle = dk('#9c4a24', lt); ctx.beginPath(); ctx.ellipse(0, 90, 34, 52, 0, 0, PI * 2); ctx.fill();
    ctx.strokeStyle = dk('#9c4a24', lt); ctx.lineWidth = 14; ctx.lineCap = 'round'; for (let f = -2; f <= 2; f++) { ctx.beginPath(); ctx.moveTo(f * 12, 130); ctx.lineTo(f * 16, 230 - Math.abs(f) * 14); ctx.stroke(); }
    ctx.restore();
  }
  ctx.restore();
  // front seat backs in the foreground (out of focus)
  ctx.fillStyle = dk('#1a1218', lt); D.rrect(ctx, -200, 1560, 560, 700, 80); ctx.fill(); D.rrect(ctx, 760, 1560, 560, 700, 80); ctx.fill();
}
// the side window from inside: outside (o.out) behind the glass, family hands slapping on it (o.knock: time of the first knock)
function windowHands(ctx, t, o = {}) {
  const lt = o.lt ?? 1;
  ctx.fillStyle = dk('#2a1a22', lt); ctx.fillRect(-300, -300, 1680, 2520);
  ctx.save(); ctx.beginPath(); ctx.moveTo(60, 380); ctx.lineTo(1020, 380); ctx.lineTo(1040, 1420); ctx.lineTo(40, 1420); ctx.closePath(); ctx.clip();
  if (o.out) o.out(ctx);
  // hands on the glass
  const H = [[250, 760, 0, 1.1], [700, 640, 1, 1.0], [480, 1080, 2, 1.25], [880, 1060, 3, 0.95], [180, 1180, 4, 0.9]];
  H.forEach(([x, y, sd, s], i) => {
    const t0 = (o.knock ?? 0) + i * 0.32; if (t < t0) return;
    const hit = Math.exp(-((t - t0) % 0.9) * 8), sc = s * (1 + 0.08 * hit);
    const skin = sd % 2 ? '#a8703e' : '#c98a5a';
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); ctx.rotate((hash(sd) - 0.5) * 0.5);
    ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.beginPath(); ctx.ellipse(0, 20, 150, 170, 0, 0, PI * 2); ctx.fill();   // breath fog
    ctx.fillStyle = dk(skin, lt); ctx.beginPath(); ctx.ellipse(0, 40, 80, 95, 0, 0, PI * 2); ctx.fill();
    ctx.strokeStyle = dk(skin, lt); ctx.lineCap = 'round'; ctx.lineWidth = 30; for (let f = -2; f <= 1; f++) { ctx.beginPath(); ctx.moveTo(f * 26 + 12, -20); ctx.lineTo(f * 32 + 14, -130 + Math.abs(f + 0.5) * 16); ctx.stroke(); }
    ctx.beginPath(); ctx.moveTo(-70, 40); ctx.lineTo(-130, -20); ctx.stroke();
    ctx.fillStyle = dk('#e01020', lt); ctx.fillRect(-70, 128, 140, 16); ctx.fillStyle = dk('#f2b844', lt); ctx.fillRect(-70, 150, 140, 12);
    if (sd % 2 === 0) { ctx.strokeStyle = rgba('#6a2a10', 0.6); ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(0, 40, 30, 0, PI * 2); ctx.stroke(); }
    ctx.restore();
  });
  ctx.fillStyle = 'rgba(255,255,255,0.06)'; ctx.beginPath(); ctx.moveTo(60, 380); ctx.lineTo(420, 380); ctx.lineTo(140, 1420); ctx.lineTo(40, 1420); ctx.fill();
  ctx.restore();
  ctx.fillStyle = dk('#e4d8c4', lt * 0.8); ctx.fillRect(-300, -300, 1680, 670);
  ctx.fillStyle = dk('#3a2a30', lt); ctx.fillRect(-300, 1420, 1680, 900);
  ctx.fillStyle = dk('#c0b8b0', lt); ctx.fillRect(-300, 1420, 1680, 26);
}
// the mother at your window, close: dupatta over her head, tears, knuckles tapping the glass (o.tap: first tap time)
function motherWin(ctx, t, o = {}) {
  const lt = o.lt ?? 1;
  ctx.save(); ctx.beginPath(); ctx.rect(-300, 300, 1680, 1150); ctx.clip();
  if (o.out) o.out(ctx);
  const tp = o.tap ?? 99, tk = t >= tp ? Math.exp(-((t - tp) % 0.55) * 9) : 0;
  ctx.save(); ctx.translate(560, 980 - tk * 8); ctx.scale(1.25, 1.25);
  ctx.fillStyle = dk('#e8a01a', lt); ctx.beginPath(); ctx.moveTo(-300, 700); ctx.bezierCurveTo(-300, 260, -170, 120, 0, 110); ctx.bezierCurveTo(170, 120, 300, 260, 300, 700); ctx.fill();          // her saree
  ctx.fillStyle = '#a8703e'; ctx.fillRect(-36, 80, 72, 80); ctx.beginPath(); ctx.ellipse(0, 0, 112, 132, 0, 0, PI * 2); ctx.fill();
  ctx.fillStyle = dk('#d0102a', lt); ctx.beginPath(); ctx.moveTo(-150, 200); ctx.quadraticCurveTo(-160, -170, 0, -175); ctx.quadraticCurveTo(160, -170, 150, 200); ctx.lineTo(118, 200); ctx.quadraticCurveTo(116, -100, 0, -105); ctx.quadraticCurveTo(-116, -100, -118, 200); ctx.closePath(); ctx.fill();   // dupatta
  ctx.strokeStyle = dk('#f2b844', lt); ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(-150, 200); ctx.quadraticCurveTo(-160, -170, 0, -175); ctx.quadraticCurveTo(160, -170, 150, 200); ctx.stroke();
  ctx.fillStyle = '#120808'; ctx.beginPath(); ctx.ellipse(0, -70, 104, 50, 0, PI, 0); ctx.fill();
  ctx.fillStyle = '#d0102a'; ctx.beginPath(); ctx.arc(0, -36, 9, 0, PI * 2); ctx.fill(); ctx.fillRect(-3, -100, 6, 50);     // bindi + sindoor
  for (const s of [-1, 1]) {
    ctx.strokeStyle = '#3a1a10'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(s * 64, -30); ctx.quadraticCurveTo(s * 40, -44, s * 16, -34); ctx.stroke();   // brows up (pleading)
    ctx.fillStyle = '#efe6da'; ctx.beginPath(); ctx.ellipse(s * 40, 0, 22, 13, 0, 0, PI * 2); ctx.fill(); ctx.fillStyle = '#1a0c06'; ctx.beginPath(); ctx.arc(s * 40, 2, 9, 0, PI * 2); ctx.fill();
    ctx.fillStyle = rgba('#d8f0ff', 0.75); const ty = 20 + ((t * 70 + (s > 0 ? 40 : 0)) % 110); ctx.beginPath(); ctx.ellipse(s * 46, ty, 6, 10, 0, 0, PI * 2); ctx.fill();   // tears
  }
  ctx.fillStyle = '#3a0a0a'; ctx.beginPath(); ctx.ellipse(0, 76, 30, 10 + 8 * Math.abs(Math.sin(t * 5)), 0, 0, PI * 2); ctx.fill();
  ctx.restore();
  // her palm flat on the glass, tapping (fingers up, red-and-gold bangles)
  ctx.save(); ctx.translate(840, 820 - tk * 26); ctx.rotate(0.12); ctx.scale(1.1, 1.1);
  ctx.fillStyle = 'rgba(255,255,255,0.10)'; ctx.beginPath(); ctx.ellipse(0, 10, 150, 170, 0, 0, PI * 2); ctx.fill();
  ctx.fillStyle = '#a8703e'; ctx.beginPath(); ctx.ellipse(0, 40, 80, 95, 0, 0, PI * 2); ctx.fill();
  ctx.strokeStyle = '#a8703e'; ctx.lineCap = 'round'; ctx.lineWidth = 30; for (let f = -2; f <= 1; f++) { ctx.beginPath(); ctx.moveTo(f * 26 + 12, -20); ctx.lineTo(f * 32 + 14, -130 + Math.abs(f + 0.5) * 16); ctx.stroke(); }
  ctx.beginPath(); ctx.moveTo(-70, 40); ctx.lineTo(-130, -20); ctx.stroke();
  ctx.fillStyle = dk('#d0102a', lt); ctx.fillRect(-70, 128, 140, 16); ctx.fillStyle = dk('#f2b844', lt); ctx.fillRect(-70, 150, 140, 12); ctx.fillStyle = dk('#d0102a', lt); ctx.fillRect(-70, 168, 140, 14);
  ctx.restore();
  if (tk > 0.3) D.glow(ctx, 840, 760, 110, 'rgba(255,255,255,A)', 0.25 * tk);
  ctx.fillStyle = 'rgba(255,255,255,0.07)'; ctx.beginPath(); ctx.moveTo(-300, 300); ctx.lineTo(300, 300); ctx.lineTo(-100, 1450); ctx.lineTo(-300, 1450); ctx.fill();
  ctx.restore();
  ctx.fillStyle = dk('#e4d8c4', lt * 0.8); ctx.fillRect(-300, -300, 1680, 600);
  ctx.fillStyle = dk('#3a2a30', lt); ctx.fillRect(-300, 1450, 1680, 900); ctx.fillStyle = dk('#c0b8b0', lt); ctx.fillRect(-300, 1450, 1680, 24);
}
// close-up of the rear-view mirror: in it, her veiled head bent under the roof; o.lift lifts the veil off YOUR face; o.dark
function mirrorClose(ctx, t, o = {}) {
  const lt = o.lt ?? 1;
  L.blurLayer(ctx, 'vdMirBg', 0.07, (x) => { if (o.bg) o.bg(x); else { x.fillStyle = DARK; x.fillRect(0, 0, 1080, 1920); } }, 1);
  ctx.save(); ctx.translate(540, 900); ctx.rotate(o.rot || -0.03);
  ctx.fillStyle = '#121016'; ctx.fillRect(-26, -760, 52, 420);
  ctx.fillStyle = '#16121a'; D.rrect(ctx, -500, -360, 1000, 620, 90); ctx.fill();
  ctx.save(); D.rrect(ctx, -470, -330, 940, 560, 70); ctx.clip();
  mirrorView(ctx, t, { ...o, x: 0, y: -50, s: 1.0 });
  ctx.fillStyle = 'rgba(255,255,255,0.08)'; ctx.beginPath(); ctx.moveTo(-470, -330); ctx.lineTo(-170, -330); ctx.lineTo(-420, 240); ctx.lineTo(-470, 240); ctx.fill();
  ctx.restore();
  ctx.restore();
}
// what the mirror shows (drawn around (x,y) at scale s): the back seat, the rear window, her veil, maybe your face
function mirrorView(ctx, t, o = {}) {
  const lt = o.lt ?? 1, s = o.s ?? 1, lift = E.inOut(clamp(o.lift || 0));
  ctx.save(); ctx.translate(o.x || 0, o.y || 0); ctx.scale(s, s);
  ctx.fillStyle = dk('#3a2430', lt); ctx.fillRect(-600, -400, 1200, 800);
  ctx.fillStyle = dk('#e4d8c4', lt * 0.8); ctx.fillRect(-600, -400, 1200, 180);                          // roof lining
  for (let i = 0; i < 14; i++) D.glow(ctx, -500 + hash(i * 3.3) * 1000, -120 + hash(i * 1.7) * 140, 40, 'rgba(255,210,130,A)', 0.4 * lt);   // rear window lights
  // her head bent sideways under the roof, veil red
  ctx.save(); ctx.translate(40, 10); ctx.rotate(0.28);
  const vg = ctx.createLinearGradient(0, -260, 0, 300); vg.addColorStop(0, dk('#e0202e', lt)); vg.addColorStop(1, dk('#7a0a12', lt));
  ctx.fillStyle = vg; ctx.beginPath(); ctx.ellipse(0, 60, 330, 420, 0, 0, PI * 2); ctx.fill();
  if (lift > 0.01) {                                  // the veil lifts: under it, your face, smiling
    ctx.save(); ctx.beginPath(); ctx.ellipse(0, 40, 230 * lift + 10, 300, 0, 0, PI * 2); ctx.clip();
    ctx.translate(-20, 10); ctx.scale(0.62, 0.62);
    face(ctx, t, { grin: o.grin ?? 1, eyes: o.eyesW ?? 1, lt });
    ctx.restore();
    ctx.strokeStyle = dk('#f2b844', lt); ctx.lineWidth = 14; ctx.beginPath(); ctx.ellipse(0, 40 - 300 * lift, 300, 120, 0, 0, PI); ctx.stroke();   // the lifted edge
  } else {
    ctx.fillStyle = 'rgba(0,0,0,0.22)'; ctx.beginPath(); ctx.ellipse(0, 20, 180, 240, 0, 0, PI * 2); ctx.fill();
  }
  ctx.strokeStyle = dk('#f2b844', lt); ctx.lineWidth = 16; ctx.beginPath(); ctx.ellipse(0, 60, 340, 430, 0, PI * 1.1, PI * 1.9); ctx.stroke();
  ctx.restore();
  ctx.restore();
}
// your face (front, simple, origin = face centre) used under her veil: o.grin (a too-wide smile), o.fear, o.eyes (whites size)
function face(ctx, t, o = {}) {
  const lt = o.lt ?? 1, f = o.fear || 0, g = o.grin || 0;
  ctx.fillStyle = dk('#b77a50', lt); ctx.beginPath(); ctx.moveTo(-250, -120); ctx.bezierCurveTo(-260, -420, 250, -430, 260, -120); ctx.bezierCurveTo(270, 60, 200, 300, 0, 380); ctx.bezierCurveTo(-200, 300, -270, 60, -250, -120); ctx.fill();
  ctx.fillStyle = '#0b0706'; ctx.beginPath(); ctx.moveTo(-275, -40); ctx.bezierCurveTo(-310, -430, 290, -470, 275, -110); ctx.bezierCurveTo(200, -250, 40, -230, -100, -240); ctx.bezierCurveTo(-170, -200, -230, -120, -275, -40); ctx.fill();
  ctx.strokeStyle = '#120a07'; ctx.lineWidth = 20; ctx.lineCap = 'round';
  for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(s * 150 - 60, -105 - f * 30); ctx.quadraticCurveTo(s * 150, -125 - f * 40 + g * 18, s * 150 + 60, -105 - f * 30); ctx.stroke(); }
  for (const s of [-1, 1]) {
    const rw = 50 + (o.eyes || 0) * 8, rh = 24 + f * 22 + (o.eyes || 0) * 8;
    ctx.fillStyle = '#efe6da'; ctx.beginPath(); ctx.ellipse(s * 120, -30, rw, rh, 0, 0, PI * 2); ctx.fill();
    ctx.fillStyle = '#2a170c'; ctx.beginPath(); ctx.arc(s * 120, -30, 18 - (o.eyes || 0) * 6, 0, PI * 2); ctx.fill();
    ctx.fillStyle = '#050302'; ctx.beginPath(); ctx.arc(s * 120, -30, 8, 0, PI * 2); ctx.fill();
  }
  ctx.strokeStyle = 'rgba(30,14,8,0.8)'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(10, 0); ctx.quadraticCurveTo(40, 100, 0, 130); ctx.stroke();
  if (g > 0) {                                          // the too-wide smile, teeth
    ctx.fillStyle = '#2a0608'; ctx.beginPath(); ctx.moveTo(-170 * g - 40, 210); ctx.quadraticCurveTo(0, 290 + 60 * g, 170 * g + 40, 210); ctx.quadraticCurveTo(0, 240, -170 * g - 40, 210); ctx.fill();
    ctx.fillStyle = '#f4efe6'; for (let i = -6; i <= 6; i++) ctx.fillRect(i * 22 * g - 7, 222 + (1 - Math.abs(i) / 7) * 12, 14, 18);
  } else { ctx.fillStyle = '#2a0e08'; ctx.beginPath(); ctx.ellipse(0, 230, 60 + f * 10, 8 + f * 40, 0, 0, PI * 2); ctx.fill(); }
}
// you in the back seat under a red veil (after the swap): myFace + translucent veil net over head, rice in your hands
function youVeiled(ctx, t, o = {}) {
  const lt = o.lt ?? 1;
  Wd8.myFace(ctx, t, { fear: o.fear ?? 0.9, look: o.look ?? 0.3, rim: '#ffb0a0', light: 1, bg0: o.bg0 || '#5a2a3a', bg1: o.bg1 || '#1a0a14', behind: o.behind, blink: o.blink });
  ctx.save(); ctx.translate(560, 980);
  const vg = ctx.createLinearGradient(0, -520, 0, 900); vg.addColorStop(0, rgba('#e0202e', 0.62)); vg.addColorStop(1, rgba('#8a0c16', 0.8));
  ctx.fillStyle = vg; ctx.beginPath(); ctx.moveTo(0, -540); ctx.bezierCurveTo(-380, -540, -420, -100, -460, 300); ctx.lineTo(-560, 1000); ctx.lineTo(560, 1000); ctx.lineTo(480, 300); ctx.bezierCurveTo(440, -100, 380, -540, 0, -540); ctx.fill();
  ctx.save(); ctx.clip(); ctx.strokeStyle = rgba('#ffd28a', 0.16); ctx.lineWidth = 2;
  for (let i = -40; i <= 40; i++) { ctx.beginPath(); ctx.moveTo(i * 22 - 600, -600); ctx.lineTo(i * 22 + 600, 1000); ctx.stroke(); ctx.beginPath(); ctx.moveTo(i * 22 + 600, -600); ctx.lineTo(i * 22 - 600, 1000); ctx.stroke(); }
  ctx.restore();
  ctx.strokeStyle = dk('#f2b844', lt); ctx.lineWidth = 18; ctx.beginPath(); ctx.moveTo(-430, 200); ctx.bezierCurveTo(-400, -200, -340, -530, 0, -530); ctx.bezierCurveTo(340, -530, 400, -200, 430, 200); ctx.stroke();
  for (let k = 0; k < 18; k++) { const a = PI * (1.05 + 0.9 * k / 17); D.glow(ctx, Math.cos(a) * 420, -60 + Math.sin(a) * 470, 14, 'rgba(255,214,120,A)', 0.6); }
  ctx.restore();
  if (o.rice) {                                          // your cupped mehndi hands full of rice at the bottom
    ctx.save(); ctx.translate(540, 1780);
    ctx.fillStyle = '#9c4a24'; ctx.beginPath(); ctx.ellipse(-90, 0, 150, 90, 0.2, 0, PI * 2); ctx.fill(); ctx.beginPath(); ctx.ellipse(90, 0, 150, 90, -0.2, 0, PI * 2); ctx.fill();
    for (let b = 0; b < 6; b++) { ctx.fillStyle = b % 3 ? '#e01020' : '#fff6ea'; ctx.fillRect(-300, 60 + b * 18, 600, 12); }
    ctx.fillStyle = '#fffaf0'; for (let i = 0; i < 90; i++) ctx.fillRect(-120 + hash(i * 3.1) * 240, -70 + hash(i * 7.3) * 60, 5, 9);
    ctx.restore();
  }
}
// the red veil dropping over the camera in the dark: k 0..1 (top edge travels down), then everything seen through the net
function veilDrop(ctx, t, k) {
  if (k <= 0) return;
  const y = lerp(-200, 2100, E.in(clamp(k)));
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(1080, 0); ctx.lineTo(1080, y + Math.sin(t * 3) * 30);
  for (let x = 1080; x >= 0; x -= 60) ctx.lineTo(x, y + Math.sin(x * 0.012 + t * 4) * 40);
  ctx.closePath(); ctx.fillStyle = 'rgba(150,10,22,0.78)'; ctx.fill();
  ctx.save(); ctx.clip(); ctx.strokeStyle = 'rgba(255,190,120,0.16)'; ctx.lineWidth = 2;
  for (let i = -60; i <= 60; i++) { ctx.beginPath(); ctx.moveTo(i * 26, 0); ctx.lineTo(i * 26 + 1100, 2000); ctx.stroke(); ctx.beginPath(); ctx.moveTo(i * 26 + 1100, 0); ctx.lineTo(i * 26, 2000); ctx.stroke(); }
  ctx.restore();
  ctx.strokeStyle = '#d8a040'; ctx.lineWidth = 16; ctx.beginPath(); for (let x = 0; x <= 1080; x += 60) { const yy = y + Math.sin(x * 0.012 + t * 4) * 40; x ? ctx.lineTo(x, yy) : ctx.moveTo(x, yy); } ctx.stroke();
  ctx.restore();
}
// a streetlight at the end of the lane (sodium), world x
function streetLight(ctx, x, t, lt, on = 1) {
  ctx.fillStyle = dk('#2a2436', Math.max(lt, 0.3)); ctx.fillRect(x - 10, 300, 20, FLOOR - 300); ctx.fillRect(x - 10, 300, -140, 16);
  const b = lt * on;
  ctx.fillStyle = b > 0.05 ? '#ffd890' : '#1a1622'; D.rrect(ctx, x - 190, 300, 90, 30, 10); ctx.fill();
  if (b > 0.05) { D.glow(ctx, x - 145, 320, 200, 'rgba(255,200,120,A)', 0.6 * b); L.beam(ctx, x - 145, 330, 0, 900, 80, 560, '#ffd890', 0.14 * b); }
}

// the lane in one-point perspective (driver POV / looking down the lane): houses drowned in light strands both sides, string
// lights across overhead, a streetlight at the lane's end. o.z travel (moves the strands toward camera), o.popAt, o.end (0..1
// the end wall + streetlight come closer), o.people (relatives walking at the sides)
const VPX = 540, VPY = 780;
function laneVP(ctx, t, lt, o = {}) {
  const sky = ctx.createLinearGradient(0, -400, 0, VPY); sky.addColorStop(0, dk('#1a1036', lt * 0.6)); sky.addColorStop(1, dk('#5a2a6a', lt));
  ctx.fillStyle = sky; ctx.fillRect(-400, -400, 1880, VPY + 420);
  const P = (side, d, h) => { const k = Math.pow(d, 0.55); const xn = side < 0 ? -420 : 1500, yt = -250, yb = 1560; const xf = VPX + side * 70; return [lerp(xn, xf, k), lerp(h ? yt : yb, h ? VPY - 230 : VPY + 40, k)]; };
  const end = o.end ?? 0;
  // end wall of the T-junction
  const ew = lerp(140, 900, end * end), eh = lerp(270, 1100, end * end);
  ctx.fillStyle = dk('#e8c8a0', lt); ctx.fillRect(VPX - ew / 2, VPY + 40 - eh, ew, eh);
  for (let k = 0; k < 9; k++) { const x = VPX - ew / 2 + (k + 0.5) * ew / 9; ctx.fillStyle = dk(k % 2 ? '#ffe6a0' : '#f0b060', lt); ctx.fillRect(x - ew / 40, VPY + 40 - eh * 0.75, ew / 20, eh * 0.3); }
  // road
  ctx.fillStyle = dk('#7a6660', lt); ctx.beginPath(); ctx.moveTo(-600, 2000); ctx.lineTo(1680, 2000); ctx.lineTo(VPX + 70, VPY + 40); ctx.lineTo(VPX - 70, VPY + 40); ctx.closePath(); ctx.fill();
  for (let i = 0; i < 50; i++) { const d = ((hash(i * 2.1) + (o.z || 0) * 0.1) % 1), k = Math.pow(d, 0.55); const x = lerp(hash(i * 5.3) * 1600 - 260, VPX + (hash(i * 5.3) - 0.5) * 120, k), y = lerp(1900, VPY + 44, k); ctx.fillStyle = dk(i % 3 ? '#ff3a6a' : '#ffb21a', lt); ctx.beginPath(); ctx.ellipse(x, y, 10 * (1 - k) + 1, 5 * (1 - k) + 1, i, 0, PI * 2); ctx.fill(); }
  // house walls both sides
  for (const side of [-1, 1]) {
    const a = P(side, 0, 1), b = P(side, 0, 0), c = P(side, 1, 0), d2 = P(side, 1, 1);
    const g = ctx.createLinearGradient(a[0], 0, c[0], 0); g.addColorStop(0, dk('#f2d2a6', lt)); g.addColorStop(1, dk('#c89a78', lt));
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.lineTo(c[0], c[1]); ctx.lineTo(d2[0], d2[1]); ctx.closePath(); ctx.fill();
    // vertical light strands receding (move toward camera with o.z)
    for (let i = 0; i < 46; i++) {
      const d = 1 - (((i / 46) + (o.z || 0) * 0.04) % 1); const top = P(side, d, 1), bot = P(side, d, 0);
      const on = o.popAt === undefined ? 1 : (t < o.popAt + (1 - d) * 0.5 + hash(i + side * 9) * 0.1 ? 1 : 0); const bb = lt * on;
      const n = 16, len = 0.45 + hash(i * 1.3 + side) * 0.4;
      for (let k = 0; k < n * len; k++) { const y = lerp(top[1], bot[1], k / n); ctx.fillStyle = bb > 0.05 ? mix('#7a5a30', k % 5 ? '#fff0b0' : '#ffb0c0', bb) : '#1a1426'; const r = 2 + 7 * (1 - d); ctx.fillRect(top[0] - r / 2, y - r / 2, r, r); }
      if (bb > 0.05 && i % 3 === 0) D.glow(ctx, top[0], lerp(top[1], bot[1], 0.25), 40 + 120 * (1 - d), 'rgba(255,214,140,A)', 0.18 * bb);
    }
  }
  // string lights across the lane, catenaries at several depths
  for (let j = 0; j < 7; j++) {
    const d = 1 - (((j / 7) + (o.z || 0) * 0.04) % 1); const l = P(-1, d, 1), r = P(1, d, 1); const y0 = lerp(l[1], VPY - 120, 0.15);
    const on = o.popAt === undefined ? 1 : (t < o.popAt + (1 - d) * 0.5 ? 1 : 0); const bb = lt * on;
    ctx.strokeStyle = dk('#3a2a30', Math.max(lt, 0.3)); ctx.lineWidth = 1 + 2 * (1 - d); ctx.beginPath();
    for (let k = 0; k <= 20; k++) { const x = lerp(l[0], r[0], k / 20), y = y0 + Math.sin(k / 20 * PI) * 120 * (1 - d * 0.8); k ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke();
    for (let k = 1; k < 20; k++) { const x = lerp(l[0], r[0], k / 20), y = y0 + Math.sin(k / 20 * PI) * 120 * (1 - d * 0.8) + 6; ctx.fillStyle = bb > 0.05 ? ['#ff5a7a', '#ffe15a', '#7ad0ff', '#fff0c0'][k % 4] : '#1a1426'; ctx.beginPath(); ctx.arc(x, y, 3 + 9 * (1 - d), 0, PI * 2); ctx.fill(); if (bb > 0.05 && k % 2) D.glow(ctx, x, y, 18 + 40 * (1 - d), 'rgba(255,220,170,A)', 0.3 * bb); }
  }
  // streetlight at the lane's end
  const sl = lerp(0.25, 1, end * end), sx = VPX + 40 + 340 * end * end, on = o.popAt === undefined || t < o.popAt ? 1 : 0;
  ctx.fillStyle = dk('#2a2436', Math.max(lt, 0.3)); ctx.fillRect(sx, VPY + 40 - 520 * sl, 10 * sl + 3, 520 * sl);
  ctx.fillStyle = lt * on > 0.05 ? '#ffd890' : '#1a1622'; D.rrect(ctx, sx - 60 * sl, VPY + 40 - 530 * sl, 70 * sl, 22 * sl, 6); ctx.fill();
  if (lt * on > 0.05) { D.glow(ctx, sx - 25 * sl, VPY + 40 - 515 * sl, 160 * sl, 'rgba(255,200,120,A)', 0.7 * lt); L.beam(ctx, sx - 25 * sl, VPY + 40 - 505 * sl, 0, 500 * sl, 40 * sl, 300 * sl, '#ffd890', 0.16 * lt); }
  if (o.people) {                                         // relatives walking alongside, near camera, both sides
    [[-40, 1500, 560, 0], [1120, 1520, 600, 1], [140, 1300, 360, 2], [940, 1300, 360, 3]].forEach(([x, y, h, sd]) => relative(ctx, x + Math.sin(t * 2 + sd) * 10, y, h, t, sd, { lt, cry: true }));
  }
}
// from the back seat looking forward: the bride in the DRIVER's seat, folded, head bending the roof, hands on the wheel
function driverBack(ctx, t, o = {}) {
  const lt = o.lt ?? 1, rise = clamp(o.rise ?? 0.7);
  ctx.save(); ctx.beginPath(); ctx.moveTo(-100, 420); ctx.quadraticCurveTo(540, 360, 1180, 420); ctx.lineTo(1180, 1060); ctx.lineTo(-100, 1060); ctx.closePath(); ctx.clip();
  ctx.save(); ctx.translate(540, 700); ctx.scale(0.62, 0.62); ctx.translate(-540, -800); laneVP(ctx, t, lt, { z: o.z || 0, end: 0.05 }); ctx.restore();
  ctx.restore();
  ctx.fillStyle = dk('#e4d8c4', lt * 0.8); ctx.beginPath(); ctx.moveTo(-300, -300); ctx.lineTo(1380, -300); ctx.lineTo(1380, 420); ctx.quadraticCurveTo(540, 360, 360, 420 - 300 * rise); ctx.quadraticCurveTo(200, 400, -300, 420); ctx.closePath(); ctx.fill();
  if (rise > 0.05) { ctx.strokeStyle = rgba('#8a7a68', 0.6 * rise); ctx.lineWidth = 3; for (let k = -4; k <= 4; k++) { ctx.beginPath(); ctx.moveTo(330 + k * 30, 420 - 300 * rise * (1 - Math.abs(k) / 6)); ctx.lineTo(330 + k * 90, 80); ctx.stroke(); } }
  ctx.fillStyle = dk('#3a2a30', lt); ctx.fillRect(-300, 1040, 1680, 300);                                  // dashboard
  for (let k = 0; k <= 16; k++) { ctx.fillStyle = dk(k % 3 ? '#ff9d1c' : '#ffd23a', lt); ctx.beginPath(); ctx.arc(lerp(80, 1000, k / 16), 1040 + Math.sin(k / 16 * PI) * 16, 14, 0, PI * 2); ctx.fill(); }
  // her: red back, the veil, head pressed up into the roof at the left
  const hx = 330, hy = 420 - 300 * rise + 120;
  const vg = ctx.createLinearGradient(0, hy - 120, 0, 1600); vg.addColorStop(0, dk('#d81c2a', lt)); vg.addColorStop(1, dk('#6a0810', lt));
  ctx.fillStyle = vg; ctx.beginPath(); ctx.moveTo(40, 1700); ctx.quadraticCurveTo(20, 900, hx - 140, hy + 160); ctx.quadraticCurveTo(hx, hy - 160, hx + 140, hy + 160); ctx.quadraticCurveTo(620, 900, 640, 1700); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = dk('#f2b844', lt); ctx.lineWidth = 12; ctx.beginPath(); ctx.moveTo(40, 1700); ctx.quadraticCurveTo(20, 900, hx - 140, hy + 160); ctx.stroke();
  for (let k = 0; k < 12; k++) D.glow(ctx, lerp(40, hx - 140, k / 11) + Math.sin(k) * 6, lerp(1700, hy + 160, k / 11), 14, 'rgba(255,214,120,A)', 0.5 * lt);
  // her long arm reaching far forward to the wheel
  ctx.strokeStyle = dk('#7a0a12', lt); ctx.lineWidth = 60; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(560, 900); ctx.quadraticCurveTo(760, 860, 820, 1000); ctx.stroke();
  for (let b = 0; b < 7; b++) { ctx.strokeStyle = b % 3 ? dk('#e01020', lt) : dk('#fff6ea', lt); ctx.lineWidth = 12; ctx.beginPath(); ctx.arc(780 + b * 6, 960 + b * 6, 34, 0, PI * 2); ctx.stroke(); }
  ctx.strokeStyle = dk('#1a1418', lt); ctx.lineWidth = 34; ctx.beginPath(); ctx.ellipse(800, 1050, 230, 70, 0, PI, PI * 2); ctx.stroke();        // the wheel rim
  ctx.fillStyle = dk('#9c4a24', lt); ctx.beginPath(); ctx.ellipse(850, 1000, 50, 36, 0.3, 0, PI * 2); ctx.fill();
  // passenger seat back (empty) + your knees in red at the bottom
  ctx.fillStyle = dk('#1e1418', lt); D.rrect(ctx, 700, 1100, 480, 900, 70); ctx.fill();
  ctx.fillStyle = dk('#a0101a', lt); ctx.beginPath(); ctx.ellipse(300, 2000, 420, 260, 0, 0, PI * 2); ctx.fill(); ctx.beginPath(); ctx.ellipse(800, 2020, 420, 260, 0, 0, PI * 2); ctx.fill();
  ctx.fillStyle = dk('#f2b844', lt); ctx.fillRect(-100, 1880, 1300, 14);
}
module.exports = { laneVP, driverBack,  facade, gate, ground, car, bride, rice, relative, family, cockpit, visorNote, backSeat, windowHands, motherWin, mirrorClose, mirrorView, face, youVeiled, veilDrop, streetLight, FAM, FLOOR, DARK, dk, CAR_U };
