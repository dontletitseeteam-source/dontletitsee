// NIGHT SHIFT S3 Ep 5 — the milni hug (v4 look). Palette: hot pink + magenta drapes, marigold and white-rajnigandha strands,
// a big floral gate at the venue entrance, warm bulb strings, cream marble floor with a red carpet runner and rose petals.
// Lights-out = deep violet-black, only the uncle's eyes and his marigold garland catch light. World = 1080x1920.
// Floral backdrop down to FLOOR (y 1150); the two families stand at the sides of the carpet facing the centre.
// The monster: the uncle in the cream kurta and saffron safa whose arms are far too long: they hang to the floor and drag
// behind him along the carpet; when he hugs, they go round you twice.
const D = require('./draw');
const L = require('./look4');
const B = require('./sets_buffet');
const { clamp, lerp, E, hash } = D;
const { mix, rgba } = L;

const FLOOR = 1150;
const DARK = '#0e0614';
const dk = (c, lt) => mix(c, DARK, (1 - lt) * 0.9);
const BEAT = 0.6;                                    // dhol outside: 100 bpm
const beatK = t => Math.exp(-((t % BEAT) / BEAT) * 5);

// ---------------------------------------------------------------- the venue entrance
function venue(ctx, t, lt, o = {}) {
  // backdrop: hot-pink pleated drape wall
  const bg = ctx.createLinearGradient(0, -400, 0, FLOOR); bg.addColorStop(0, dk('#ff7ab8', lt)); bg.addColorStop(1, dk('#e0307a', lt));
  ctx.fillStyle = bg; ctx.fillRect(-700, -900, 2480, FLOOR + 900);
  for (let i = -10; i < 24; i++) { const x = i * 80; ctx.fillStyle = rgba(i % 2 ? '#7a0a3a' : '#ffffff', i % 2 ? 0.18 * lt + 0.05 : 0.12 * lt); ctx.fillRect(x, -900, 40, FLOOR + 900); }
  // hanging strands: marigold + white rajnigandha, alternating
  for (let i = -8; i < 22; i++) {
    const x = i * 70 + 35, n = 14 + (i % 3) * 3;
    for (let k = 0; k < n; k++) {
      const c = i % 2 ? ((k % 3) ? '#ff9d1c' : '#ffe15a') : '#fffaf0';
      ctx.fillStyle = dk(c, lt); ctx.beginPath(); ctx.arc(x + Math.sin(t * 1.2 + i + k * 0.4) * 2, -200 + k * 34, i % 2 ? 13 : 9, 0, Math.PI * 2); ctx.fill();
    }
  }
  // the floral gate (arch) behind the centre
  const ax = o.ax ?? 540;
  ctx.save(); ctx.lineCap = 'round';
  for (const [w, c] of [[110, '#c2142e'], [80, '#ff9d1c'], [40, '#ffe15a']]) {
    ctx.strokeStyle = dk(c, lt); ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(ax - 420, FLOOR); ctx.lineTo(ax - 420, 360); ctx.quadraticCurveTo(ax - 420, -40, ax, -60); ctx.quadraticCurveTo(ax + 420, -40, ax + 420, 360); ctx.lineTo(ax + 420, FLOOR); ctx.stroke();
  }
  for (let k = 0; k < 60; k++) { const u = k / 59, a = Math.PI * (1 - u); const x = ax + Math.cos(a) * 420, y = (u < 0.15 || u > 0.85) ? lerp(FLOOR, 360, (u < 0.5 ? u : 1 - u) / 0.15) : 360 - Math.sin(a) * 400 * (1 - Math.abs(0.5 - u)) ; ctx.fillStyle = dk(k % 4 ? '#fffaf0' : '#ff3a7a', lt); ctx.beginPath(); ctx.arc(x, y, 14, 0, Math.PI * 2); ctx.fill(); }
  ctx.restore();
  bulbs(ctx, t, lt, o);
  // floor: cream marble, red carpet runner, petals
  const fg = ctx.createLinearGradient(0, FLOOR, 0, 1920); fg.addColorStop(0, dk('#f6e6d0', lt)); fg.addColorStop(1, dk('#e0c8a8', lt));
  ctx.fillStyle = fg; ctx.fillRect(-700, FLOOR, 2480, 1500);
  ctx.fillStyle = dk('#c2142e', lt); ctx.beginPath(); ctx.moveTo(ax - 170, FLOOR); ctx.lineTo(ax + 170, FLOOR); ctx.lineTo(ax + 620, 2000); ctx.lineTo(ax - 620, 2000); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = dk('#ffc23a', lt); ctx.lineWidth = 8; for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(ax + s * 150, FLOOR); ctx.lineTo(ax + s * 580, 2000); ctx.stroke(); }
  for (let i = 0; i < 60; i++) { const x = hash(i * 1.7) * 1200 - 60, y = FLOOR + 20 + hash(i * 2.9) * 780; ctx.fillStyle = dk(i % 3 ? '#ff3a6a' : '#ffb21a', lt); ctx.beginPath(); ctx.ellipse(x, y, 9 + (y - FLOOR) / 70, 5 + (y - FLOOR) / 140, i, 0, Math.PI * 2); ctx.fill(); }
}
function bulbs(ctx, t, lt, o = {}) {
  for (let s = 0; s < 2; s++) {
    const y0 = 120 + s * 60;
    const pt = u => [lerp(-140, 1220, u), y0 + Math.sin(u * Math.PI * 4 + s) * 40];
    ctx.strokeStyle = dk('#4a1a2a', Math.max(lt, 0.3)); ctx.lineWidth = 3; ctx.beginPath();
    for (let i = 0; i <= 40; i++) { const [x, y] = pt(i / 40); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke();
    for (let i = 0; i <= 24; i++) {
      const [x, y] = pt(i / 24); const off = o.popAt !== undefined && t > o.popAt + (s * 0.06 + hash(i + s * 17) * 0.25);
      const b = off ? 0 : lt * (0.8 + 0.2 * Math.sin(t * 5 + i * 1.7 + s));
      ctx.fillStyle = b > 0.05 ? mix('#5a3a30', '#fff4c0', b) : '#1a0a14'; ctx.beginPath(); ctx.arc(x, y + 8, 10, 0, Math.PI * 2); ctx.fill();
      if (b > 0.05) D.glow(ctx, x, y + 8, 50, 'rgba(255,214,150,A)', 0.5 * b);
    }
  }
}
// ---------------------------------------------------------------- people
function garland(ctx, x, y, w, h, lt, n = 18) {
  for (let i = 0; i <= n; i++) { const a = Math.PI * (i / n); ctx.fillStyle = dk(i % 3 ? '#ff9d1c' : '#ffe15a', lt); ctx.beginPath(); ctx.arc(x + Math.cos(a) * w, y + Math.sin(a) * h, Math.max(2, w * 0.13), 0, Math.PI * 2); ctx.fill(); }
}
// a relative (reuses the buffet guest). o.garland, o.stare, o.lean (hugging), o.clap
function relative(ctx, x, y, h, t, seed, o = {}) {
  const lt = o.lt ?? 1, u = h / 100;
  ctx.save(); ctx.translate(x, y); ctx.rotate(o.lean || 0); ctx.translate(-x, -y);
  B.guest(ctx, x, y, h, t, seed, { lt, stare: o.stare, noPlate: true });
  if (o.garland !== false) garland(ctx, x, y - 84 * u, 11 * u, 22 * u, lt, 12);
  if (o.clap) { const c = Math.abs(Math.sin(t * 9 + seed)); ctx.fillStyle = dk(seed % 3 ? '#a8703e' : '#c98a5a', lt); for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(x + s * (2 + 5 * c) * u, y - 92 * u, 3 * u, 4 * u, 0, 0, Math.PI * 2); ctx.fill(); } }
  ctx.restore();
}
// two rows of relatives either side of the carpet. o.stare, o.clap, o.pairs (hugging in pairs), o.gone (rows emptied)
const ROWS = [
  [150, 1210, 330, 0], [300, 1250, 360, 2], [80, 1330, 430, 4], [250, 1420, 500, 6],
  [930, 1210, 330, 1], [780, 1250, 360, 3], [1000, 1330, 430, 5], [830, 1420, 500, 7],
];
function families(ctx, t, lt, o = {}) {
  ROWS.forEach(([x, y, h, sd], i) => {
    const side = x < 540 ? 1 : -1;
    let xx = x, lean = 0;
    if (o.pairs) { const ph = (t * 0.5 + i * 0.37) % 1; const k = Math.sin(ph * Math.PI); xx = x + side * 50 * k; lean = side * 0.12 * k; }
    relative(ctx, xx, y, h, t, sd, { lt: Math.max(lt, o.glow ? 0.08 : 0), stare: o.stare, clap: o.clap, lean });
  });
}
// THE UNCLE. feet at (x,y), height h (the body; the arms are far longer). o: open 0..1 (arms spread for a hug),
// wrap {x,y,r,turns} world coords (arms spiral round a point), grin, lt, you (style: you in the white kurta, no safa),
// drag 0..1 (how far the arms trail behind on the floor)
function armPts(side, u, o) {
  const s = side, sh = [s * 8.5, -80];
  const dragL = 30 + 30 * (o.drag ?? 1);
  const hang = [sh, [s * 11, -60], [s * 12.5, -36], [s * 13, -10], [s * 16, -1], [s * (16 + dragL * 0.5), 1], [s * (16 + dragL), 0]];
  const open = [sh, [s * 22, -86], [s * 38, -84], [s * 52, -72], [s * 60, -52], [s * 58, -34], [s * 50, -26]];
  const k = E.inOut(clamp(o.open || 0));
  let pts = hang.map((p, i) => [lerp(p[0], open[i][0], k), lerp(p[1], open[i][1], k)]);
  if (o.you) {                                       // you: normal arms until o.armLong grows them to the floor
    const norm = [sh, [s * 10.5, -72], [s * 11.5, -64], [s * 12, -57], [s * 12.2, -53], [s * 12.4, -51], [s * 12.5, -50]];
    const g = clamp(o.armLong || 0); pts = norm.map((p, i) => [lerp(p[0], hang[i][0], g), lerp(p[1], hang[i][1], g)]);
  }
  if (o.wrapL) {                                     // local wrap target (cx, cy, r, turns)
    const { cx, cy, r, turns } = o.wrapL; const w = [];
    w.push(sh); w.push([sh[0] + s * 2, lerp(sh[1], cy, 0.55)]); w.push([lerp(sh[0], cx + s * r, 0.5), lerp(sh[1], cy, 0.9)]);
    const a0 = s > 0 ? 0 : Math.PI, steps = 26;
    for (let i = 0; i <= steps; i++) { const a = a0 - s * (i / steps) * turns * Math.PI * 2 + (s > 0 ? 0 : 0); const rr = r * (1 - 0.12 * i / steps) + (s > 0 ? 0 : 1.5); w.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr * 0.42 + (i / steps) * 6 * s]); }
    pts = w;
  }
  return pts;
}
function strokeArm(ctx, pts, u, cols, widths) {
  cols.forEach((c, j) => {
    ctx.strokeStyle = c; ctx.lineWidth = widths[j] * u; ctx.beginPath(); ctx.moveTo(pts[0][0] * u, pts[0][1] * u);
    for (let i = 1; i < pts.length - 1; i++) { const mx = (pts[i][0] + pts[i + 1][0]) / 2, my = (pts[i][1] + pts[i + 1][1]) / 2; ctx.quadraticCurveTo(pts[i][0] * u, pts[i][1] * u, mx * u, my * u); }
    const lp = pts[pts.length - 1]; ctx.lineTo(lp[0] * u, lp[1] * u); ctx.stroke();
  });
}
function uncle(ctx, x, y, h, t, o = {}) {
  const lt = o.lt ?? 1, u = h / 100, me = !!o.you;
  const kurta = dk(me ? '#fbf8f2' : '#f2e4c4', lt), border = dk(me ? '#c2142e' : '#c8962a', lt), skin = dk(me ? '#b77a50' : '#c4b6ac', lt);
  const rim = dk(me ? '#3a1a10' : '#4a1028', lt), leg = dk('#fbf6ee', lt);
  const breathe = Math.sin(t * 1.1) * 0.4 * u;
  ctx.save(); ctx.translate(x, y); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  const AO = !!o.armsOnly;
  if (!AO) {
  // shadow
  ctx.fillStyle = rgba('#000000', 0.18 * lt); ctx.beginPath(); ctx.ellipse(0, 1 * u, 16 * u, 2.6 * u, 0, 0, Math.PI * 2); ctx.fill();
  // legs (churidar) + mojaris
  for (const s of [-1, 1]) {
    ctx.strokeStyle = rim; ctx.lineWidth = 5.4 * u; ctx.beginPath(); ctx.moveTo(s * 3.6 * u, -40 * u); ctx.lineTo(s * 4.6 * u, -2 * u); ctx.stroke();
    ctx.strokeStyle = leg; ctx.lineWidth = 4 * u; ctx.beginPath(); ctx.moveTo(s * 3.6 * u, -40 * u); ctx.lineTo(s * 4.6 * u, -2 * u); ctx.stroke();
    ctx.fillStyle = dk('#b8862a', lt); ctx.beginPath(); ctx.ellipse(s * 6 * u, -1 * u, 4.2 * u, 1.5 * u, 0, 0, Math.PI * 2); ctx.fill();
  }
  }
  ctx.translate(0, breathe);
  if (!AO) {
  // long kurta to below the knee
  const body = () => { ctx.beginPath(); ctx.moveTo(-8 * u, -84 * u); ctx.quadraticCurveTo(-10 * u, -60 * u, -12.5 * u, -30 * u); ctx.lineTo(12.5 * u, -30 * u); ctx.quadraticCurveTo(10 * u, -60 * u, 8 * u, -84 * u); ctx.quadraticCurveTo(0, -86.5 * u, -8 * u, -84 * u); ctx.closePath(); };
  body(); ctx.lineWidth = 1.8 * u; ctx.strokeStyle = rim; ctx.stroke(); ctx.fillStyle = kurta; ctx.fill();
  ctx.fillStyle = border; ctx.fillRect(-12.5 * u, -32 * u, 25 * u, 2 * u); ctx.fillRect(-0.6 * u, -84 * u, 1.2 * u, 20 * u);
  }
  // arms: far too long
  const wrapL = o.wrap ? { cx: (o.wrap.x - x) / u, cy: (o.wrap.y - y) / u, r: o.wrap.r / u, turns: o.wrap.turns } : null;
  for (const s of [-1, 1]) {
    const pts = armPts(s, u, { ...o, wrapL });
    strokeArm(ctx, pts, u, [rim, skin], [4.6, 3.2]);
    if (!o.armsOnly) strokeArm(ctx, pts.slice(0, 3), u, [rim, kurta], [5.6, 4.2]);          // sleeve
    // hand + long fingers along the last segment
    const p = pts[pts.length - 1], q = pts[pts.length - 2], a = Math.atan2(p[1] - q[1], p[0] - q[0]);
    ctx.save(); ctx.translate(p[0] * u, p[1] * u); ctx.rotate(a);
    ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, 0, 3 * u, 2.4 * u, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = skin; ctx.lineWidth = 0.9 * u; for (let f = -1.5; f <= 1.5; f++) { ctx.beginPath(); ctx.moveTo(2 * u, f * 0.9 * u); ctx.quadraticCurveTo(6 * u, f * 1.6 * u, 8 * u, f * 1.1 * u + 1.2 * u); ctx.stroke(); }
    ctx.restore();
  }
  if (!AO) {
  // garland (thick marigold + a rupee-note mala for him)
  if (o.garland !== false) { garland(ctx, 0, -84 * u, 8 * u, 26 * u, lt, 16); if (!me) for (let i = 0; i < 5; i++) { ctx.fillStyle = dk('#7ad08a', lt); ctx.fillRect(-1.4 * u + (i - 2) * 2.8 * u, -62 * u + Math.abs(i - 2) * -2 * u, 2.2 * u, 3.6 * u); } }
  // neck + head
  ctx.fillStyle = skin; ctx.fillRect(-1.8 * u, -89 * u, 3.6 * u, 6 * u);
  ctx.save(); ctx.translate(0, -94 * u); ctx.rotate(Math.sin(t * 0.9) * 0.04 + (o.tilt || 0));
  ctx.lineWidth = 1.1 * u; ctx.strokeStyle = rim; ctx.fillStyle = skin;
  ctx.beginPath(); ctx.ellipse(0, 0, 5.4 * u, 6.8 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  if (me) { ctx.fillStyle = '#0b0706'; ctx.beginPath(); ctx.ellipse(0, -3 * u, 5.8 * u, 4.4 * u, 0, Math.PI, 0); ctx.fill(); }
  else {
    // saffron safa (turban) with a gold band and a long turra tail
    ctx.fillStyle = dk('#ff8a1a', lt); ctx.beginPath(); ctx.ellipse(0, -5.4 * u, 7.6 * u, 5.2 * u, 0, Math.PI, 0); ctx.fill();
    ctx.beginPath(); ctx.ellipse(0, -8.6 * u, 6.6 * u, 4 * u, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = dk('#d8541a', lt); ctx.lineWidth = 0.8 * u; for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.moveTo(-6.8 * u, -5 * u - k * 1.6 * u); ctx.quadraticCurveTo(0, -9 * u - k * 1.4 * u, 6.8 * u, -6 * u - k * 1.6 * u); ctx.stroke(); }
    ctx.fillStyle = dk('#ffd23a', lt); ctx.fillRect(-7 * u, -5.8 * u, 14 * u, 1.1 * u);
    ctx.fillStyle = dk('#ff8a1a', lt); ctx.beginPath(); ctx.moveTo(5 * u, -6 * u); ctx.quadraticCurveTo(10 * u, -2 * u, 9 * u, 12 * u); ctx.lineTo(7 * u, 12 * u); ctx.quadraticCurveTo(7.5 * u, -1 * u, 3.5 * u, -5 * u); ctx.fill();
  }
  // eyes: wide, tiny pupils, always on you
  const glow = o.eyeGlow || 0;
  for (const s of [-1, 1]) { ctx.fillStyle = mix('#fbf4ea', '#ffffff', glow); ctx.beginPath(); ctx.ellipse(s * 2.2 * u, 0, 1.5 * u, (me ? 1.6 : 1.25) * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#100808'; ctx.beginPath(); ctx.arc(s * 2.2 * u, 0.2 * u, (me ? 0.7 : 0.42) * u, 0, Math.PI * 2); ctx.fill(); if (glow > 0.05) D.glow(ctx, s * 2.2 * u, 0, 5 * u, 'rgba(255,240,210,A)', 0.6 * glow); }
  if (!me) { ctx.fillStyle = '#1a0e0a'; for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(0, 2.2 * u); ctx.quadraticCurveTo(s * 3 * u, 1.6 * u, s * 4.2 * u, 3.4 * u); ctx.quadraticCurveTo(s * 2.4 * u, 2.9 * u, 0, 2.9 * u); ctx.fill(); } }
  // mouth: a warm, far-too-wide welcoming grin
  const g = o.grin ?? 0.5;
  if (me) { ctx.fillStyle = '#2a0e08'; ctx.beginPath(); ctx.ellipse(0, 3.8 * u, 1.4 * u, (0.6 + (o.fear || 0) * 1.4) * u, 0, 0, Math.PI * 2); ctx.fill(); }
  else {
    ctx.fillStyle = '#1a0608'; ctx.beginPath(); ctx.moveTo(-4.4 * u, 3.6 * u); ctx.quadraticCurveTo(0, (5.4 + g * 3) * u, 4.4 * u, 3.6 * u); ctx.quadraticCurveTo(0, (4.3 + g * 0.6) * u, -4.4 * u, 3.6 * u); ctx.fill();
    ctx.fillStyle = '#f4efe6'; for (let i = -4; i <= 4; i++) ctx.fillRect(i * 0.9 * u - 0.3 * u, (3.9 + (1 - Math.abs(i) / 5) * 0.7) * u, 0.6 * u, 0.8 * u);
  }
  ctx.restore();
  }
  ctx.restore();
}
// the full wide: venue + families + the uncle centred. o.him {x,y,h,open,...}, o.rows false, o.light, o.popAt
function hall(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  venue(ctx, t, lt, { popAt: o.popAt });
  const him = o.him;
  const back = ROWS.filter(r => r[1] < 1300), front = ROWS.filter(r => r[1] >= 1300);
  if (o.rows !== false) back.forEach(([x, y, h, sd], i) => relative(ctx, x, y, h, t, sd, { lt, stare: o.stare, clap: o.clap }));
  if (o.extra) o.extra(ctx, lt);
  if (him) uncle(ctx, him.x ?? 540, him.y ?? 1300, him.h ?? 900, t, { lt: Math.max(lt, him.lt || 0), ...him });
  if (o.after) o.after(ctx, lt);
  if (o.rows !== false) front.forEach(([x, y, h, sd]) => relative(ctx, x, y, h, t, sd, { lt, stare: o.stare, clap: o.clap }));
}
// ---------------------------------------------------------------- close-ups
// the milni list card in your hand: names ticked one by one; o.ticks number ticked; o.last show the blank last line in red
const NAMES = ['Mama ji', 'Chacha ji', 'Fufa ji', 'Mausa ji', 'Tau ji'];
function listCard(ctx, t, o = {}) {
  ctx.save(); ctx.translate(o.x ?? 540, o.y ?? 900); ctx.scale(o.s ?? 1, o.s ?? 1); ctx.rotate(o.rot ?? -0.04);
  ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.fillRect(-330, -400, 680, 850);
  const pg = ctx.createLinearGradient(-340, 0, 340, 0); pg.addColorStop(0, '#fff6e8'); pg.addColorStop(1, '#f6dcc0');
  ctx.fillStyle = pg; ctx.fillRect(-340, -420, 680, 850);
  ctx.strokeStyle = '#c2142e'; ctx.lineWidth = 6; ctx.strokeRect(-310, -390, 620, 790);
  ctx.fillStyle = '#9a0a3a'; ctx.font = '60px Serif4i'; ctx.textAlign = 'center'; ctx.fillText('Milni', 0, -300);
  ctx.textAlign = 'left'; ctx.font = '52px Serif4i';
  NAMES.forEach((n, i) => {
    const y = -190 + i * 104; ctx.fillStyle = '#2a0a0a'; ctx.globalAlpha = 1; ctx.fillText(`${i + 1}. ${n}`, -260, y);
    if (i < (o.ticks || 0)) { ctx.strokeStyle = '#1a8a3a'; ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(190, y - 20); ctx.lineTo(215, y + 4); ctx.lineTo(262, y - 44); ctx.stroke(); }
  });
  if (o.last) { const a = clamp((t - o.last) / 0.3); ctx.globalAlpha = a; ctx.fillStyle = '#d0102a'; ctx.fillText('6. ?', -260, 330); }
  ctx.globalAlpha = 1;
  // your thumb holding it
  ctx.fillStyle = '#9a6440'; ctx.beginPath(); ctx.ellipse(-300, 330, 70, 110, 0.4, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}
// the rules: a card from the family priest, tucked in the list
function note(ctx, t, o = {}) {
  ctx.save(); ctx.translate(o.x ?? 560, o.y ?? 930); ctx.rotate(o.rot ?? -0.05);
  ctx.fillStyle = 'rgba(0,0,0,0.4)'; ctx.fillRect(-350, -220, 720, 470);
  const pg = ctx.createLinearGradient(-360, 0, 360, 0); pg.addColorStop(0, '#fff6e0'); pg.addColorStop(0.7, '#ffe6c8'); pg.addColorStop(1, '#e0b090');
  ctx.fillStyle = pg; ctx.beginPath(); ctx.moveTo(-360, -240); ctx.lineTo(350, -228); ctx.lineTo(360, 220); ctx.lineTo(-350, 236); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = '#d0307a'; ctx.lineWidth = 6; ctx.strokeRect(-330, -210, 670, 420);
  ctx.fillStyle = 'rgba(208,16,42,0.3)'; ctx.beginPath(); ctx.ellipse(270, -150, 30, 40, 0.4, 0, Math.PI * 2); ctx.fill();   // a kumkum thumbprint
  ctx.fillStyle = '#2a0a0a'; ctx.font = '58px Serif4i'; ctx.textAlign = 'left';
  const a1 = clamp((t - (o.l1 || 0)) / 0.25), a2 = clamp((t - (o.l2 || 0)) / 0.25);
  ctx.globalAlpha = 0.25 + 0.75 * a1; ctx.fillText('1. Every relative', -310, -95); ctx.fillText('    gets a hug.', -310, -32);
  ctx.globalAlpha = 0.25 + 0.75 * a2; ctx.fillStyle = '#9a0a1a'; ctx.fillText('2. Never let him', -310, 50); ctx.fillText('    hug you.', -310, 112);
  ctx.globalAlpha = 0.8; ctx.font = '36px Serif4i'; ctx.fillStyle = '#5a1a18'; ctx.fillText('— Pandit ji', 80, 190);
  ctx.globalAlpha = 1; ctx.restore();
}
// a hand-held mic in front of your face (Wd8.myFace origin 560,980)
function mic(ctx, lt = 1, k = 1) {
  ctx.save(); ctx.translate(lerp(560, 460, k), lerp(1900, 1420, k)); ctx.rotate(0.35);
  ctx.fillStyle = dk('#1a1a22', lt); D.rrect(ctx, -34, 0, 68, 420, 30); ctx.fill();
  const g = ctx.createRadialGradient(-20, -40, 10, 0, -20, 90); g.addColorStop(0, dk('#ffffff', lt)); g.addColorStop(1, dk('#6a6a78', lt));
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, -30, 80, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = rgba('#2a2a34', 0.5); ctx.lineWidth = 3; for (let i = -3; i <= 3; i++) { ctx.beginPath(); ctx.moveTo(-76, -30 + i * 20); ctx.lineTo(76, -30 + i * 20); ctx.stroke(); }
  ctx.fillStyle = dk('#9a6440', lt); ctx.beginPath(); ctx.ellipse(10, 230, 90, 70, 0.2, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}
// low shot along the carpet: his long hands dragging, pushing petals; o.k travel 0..1, o.light
function dragLow(ctx, t, o = {}) {
  const lt = o.light ?? 1, k = o.k ?? 0;
  ctx.save(); ctx.translate(540, 760); ctx.scale(2.2, 2.2); ctx.translate(-540, -1000);
  venue(ctx, t, lt, {});
  ctx.restore();
  // giant feet + kurta hem at the top, arms coming towards camera
  const skin = dk('#c4b6ac', lt), rim = dk('#4a1028', lt);
  ctx.fillStyle = dk('#f2e4c4', lt); ctx.beginPath(); ctx.moveTo(220, -200); ctx.lineTo(860, -200); ctx.lineTo(940, 520); ctx.lineTo(140, 520); ctx.closePath(); ctx.fill();
  ctx.fillStyle = dk('#c8962a', lt); ctx.fillRect(140, 490, 800, 30);
  ctx.strokeStyle = dk('#fbf6ee', lt); ctx.lineWidth = 120; for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(540 + s * 130, 520); ctx.lineTo(540 + s * 140, 860); ctx.stroke(); }
  ctx.lineCap = 'round';
  for (const s of [-1, 1]) {
    const hx = 540 + s * lerp(330, 380, k), hy = lerp(1500, 1800, E.inOut(k));
    for (const [c, w] of [[rim, 92], [skin, 70]]) { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.moveTo(540 + s * 360, -200); ctx.quadraticCurveTo(540 + s * 470, 900, hx, hy); ctx.stroke(); }
    ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(hx, hy + 60, 80, 70, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = skin; ctx.lineWidth = 30; for (let f = 0; f < 4; f++) { ctx.beginPath(); ctx.moveTo(hx - 50 + f * 34, hy + 100); ctx.lineTo(hx - 70 + f * 46, hy + 260 + Math.sin(t * 6 + f) * 6); ctx.stroke(); }
    // petals pushed ahead of the fingers
    for (let i = 0; i < 8; i++) { ctx.fillStyle = dk(i % 2 ? '#ff3a6a' : '#ffb21a', lt); ctx.beginPath(); ctx.ellipse(hx - 80 + i * 22, hy + 300 + hash(i + s) * 40, 22, 12, i, 0, Math.PI * 2); ctx.fill(); }
  }
}
// the aunty who shouts "hug the announcer!" (bust), blurred venue behind
function aunty(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  L.blurLayer(ctx, 'mlAuntyBg', 0.08, (x) => { x.save(); x.translate(540, 960); x.scale(1.3, 1.3); x.translate(-540, -900); hall(x, t, { him: { x: 780, y: 1300, h: 1000, open: 0.2 }, rows: false }); x.restore(); }, 1);
  const sh = clamp((t - (o.shout || 0)) / 0.2);
  ctx.save(); ctx.translate(560, 1150 + Math.sin(t * 9) * 6 * sh); ctx.scale(1.25, 1.25);
  ctx.strokeStyle = '#a8703e'; ctx.lineWidth = 46; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-150, 240); ctx.lineTo(-260 - sh * 40, lerp(260, -40, sh)); ctx.stroke();
  for (let k = 0; k < 4; k++) { ctx.strokeStyle = k % 2 ? '#ffd23a' : '#d0102a'; ctx.lineWidth = 10; const bx = lerp(-205, -240 - sh * 20, 0.6), by = lerp(250, 120 - sh * 60, 0.6); ctx.beginPath(); ctx.ellipse(bx - k * 6, by + k * 10, 26, 10, 0.8, 0, Math.PI * 2); ctx.stroke(); }
  ctx.fillStyle = dk('#8a3ad0', lt); ctx.beginPath(); ctx.moveTo(-230, 760); ctx.bezierCurveTo(-230, 300, -150, 170, 0, 160); ctx.bezierCurveTo(150, 170, 230, 300, 230, 760); ctx.fill();
  ctx.fillStyle = dk('#ffb000', lt); ctx.beginPath(); ctx.moveTo(-60, 170); ctx.lineTo(60, 170); ctx.lineTo(220, 520); ctx.lineTo(150, 560); ctx.closePath(); ctx.fill();
  garland(ctx, 0, 170, 130, 230, lt, 20);
  ctx.fillStyle = '#a8703e'; ctx.fillRect(-36, 100, 72, 80);
  ctx.beginPath(); ctx.ellipse(0, 20, 108, 128, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#120808'; ctx.beginPath(); ctx.ellipse(0, -40, 116, 86, 0, Math.PI, 0); ctx.fill(); ctx.beginPath(); ctx.arc(0, -120, 40, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#8a3ad0', lt); ctx.beginPath(); ctx.moveTo(-130, -30); ctx.quadraticCurveTo(0, -190, 130, -30); ctx.lineTo(150, 140); ctx.lineTo(118, 140); ctx.quadraticCurveTo(110, -60, 0, -70); ctx.quadraticCurveTo(-110, -60, -118, 140); ctx.lineTo(-150, 140); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#d0102a'; ctx.beginPath(); ctx.arc(0, -18, 10, 0, Math.PI * 2); ctx.fill();
  for (const s2 of [-1, 1]) { ctx.fillStyle = '#efe6da'; ctx.beginPath(); ctx.ellipse(s2 * 40, 12, 20, 14, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#1a0c06'; ctx.beginPath(); ctx.arc(s2 * 40 - 6, 12, 8, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = '#3a0a0a'; ctx.beginPath(); ctx.ellipse(0, 78, 34, 10 + sh * 30, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#ffd23a'; for (const s2 of [-1, 1]) { ctx.beginPath(); ctx.arc(s2 * 108, 60, 16, 0, Math.PI * 2); ctx.fill(); }
  ctx.restore();
}
// POV: your own arms (white kurta) opening at the bottom of the frame, mic dropping. k 0..1
function myArms(ctx, t, k, lt = 1) {
  const e = E.inOut(clamp(k));
  for (const s of [-1, 1]) {
    ctx.save(); ctx.translate(540 + s * lerp(260, 520, e), 2050); ctx.rotate(s * lerp(0.15, 0.9, e));
    ctx.fillStyle = dk('#fbf8f2', lt); D.rrect(ctx, -90, -760, 180, 820, 80); ctx.fill();
    ctx.fillStyle = dk('#c2142e', lt); ctx.fillRect(-92, -770, 184, 26);
    ctx.fillStyle = dk('#b77a50', lt); ctx.beginPath(); ctx.ellipse(0, -810, 80, 100, 0, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
}
// dark POV: his arm bands sweeping round the camera. n = turns completed (0..2)
function wrapPOV(ctx, t, n, o = {}) {
  ctx.fillStyle = DARK; ctx.fillRect(-300, -300, 1680, 2520);
  // his face close in the dark, eyes glowing, the garland catching light
  ctx.save(); ctx.translate(540, 780); const s = o.faceS ?? 12; ctx.scale(s, s);
  uncle(ctx, 0, 94, 100, t, { lt: 0.14, grin: 1, eyeGlow: 1, open: 0, drag: 0 });
  ctx.restore();
  const skin = '#3a3440', rim = '#120a14';
  for (let i = 0; i < 2; i++) {
    const k = clamp(n - i); if (k <= 0) continue;
    const y = 1180 + i * 260, th = 230 - i * 20;
    ctx.save(); ctx.beginPath(); ctx.rect(-300, -300, lerp(-300, 1680, E.out(k)) + 300, 2520); ctx.clip();
    ctx.fillStyle = rim; ctx.beginPath(); ctx.ellipse(540, y, 900, th * 0.62, (i ? -0.08 : 0.06), 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(540, y, 880, th * 0.5, (i ? -0.08 : 0.06), 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
}
module.exports = { venue, bulbs, garland, relative, families, uncle, hall, listCard, note, mic, dragLow, aunty, myArms, wrapPOV, ROWS, BEAT, beatK, dk, FLOOR, DARK };
