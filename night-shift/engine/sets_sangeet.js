// NIGHT SHIFT S3 Ep 3 — the sangeet dance floor (v4 look). Palette: hot pink + marigold drapes, warm fairy-light canopy, a
// cycling LED dance floor (magenta / cyan / gold / orange); lights-out = deep plum with only the floor tiles' last glow.
// World = 1080x1920 seen from the DJ booth. Back wall to FLOOR (y 1050); LED floor below in perspective (vanishing point 540,700).
// The monster: a dancer in a dark plum sherwani whose knees bend BACKWARDS (legs drawn in profile like a bird's: the knee points
// behind him, the feet forward), a blissful closed-eye smile, and he gets taller every song until his head is in the fairy lights.
const D = require('./draw');
const L = require('./look4');
const Wd8 = require('./sets_wedding');
const { clamp, lerp, E, hash } = D;
const { mix, rgba } = L;

const FLOOR = 1050, VPY = 700;
const DARK = '#160818';
const dk = (c, lt) => mix(c, DARK, (1 - lt) * 0.9);
const LED = ['#ff2e93', '#20d4ff', '#ffc21a', '#ff7a1a', '#b84dff', '#3ce07a'];
const BEAT = 0.6;                                     // the DJ track: 100 bpm
const beatK = t => Math.exp(-((t % BEAT) / BEAT) * 5);

// ---------------------------------------------------------------- the hall
function drapes(ctx, t, lt) {
  const g = ctx.createLinearGradient(0, -400, 0, FLOOR); g.addColorStop(0, dk('#ffd6e8', lt)); g.addColorStop(1, dk('#ffb3cf', lt));
  ctx.fillStyle = g; ctx.fillRect(-600, -600, 2280, FLOOR + 600);
  // vertical drape folds, pink / blush / gold
  for (let i = -6; i < 22; i++) {
    const x = i * 80, c = i % 3 === 0 ? '#ff5fa2' : i % 3 === 1 ? '#ffc0da' : '#ffd36a';
    const dg = ctx.createLinearGradient(x, 0, x + 80, 0); dg.addColorStop(0, dk(c, lt)); dg.addColorStop(0.5, dk(mix(c, '#ffffff', 0.35).replace(/rgb\((\d+),(\d+),(\d+)\)/, (m, r, g2, b) => '#' + [r, g2, b].map(v => (+v).toString(16).padStart(2, '0')).join('')), lt)); dg.addColorStop(1, dk(c, lt));
    ctx.fillStyle = dg; ctx.fillRect(x, -600, 82, FLOOR + 600);
  }
  // marigold arch + hanging strings
  ctx.strokeStyle = dk('#ff9d1c', lt); ctx.lineWidth = 46; ctx.beginPath(); ctx.arc(540, 980, 520, Math.PI * 1.04, Math.PI * 1.96); ctx.stroke();
  for (let i = 0; i <= 40; i++) { const a = Math.PI * (1.04 + 0.92 * i / 40); ctx.fillStyle = dk(i % 2 ? '#ffc23a' : '#ff7a1a', lt); ctx.beginPath(); ctx.arc(540 + Math.cos(a) * 520, 980 + Math.sin(a) * 520, 26, 0, Math.PI * 2); ctx.fill(); }
  for (let i = 0; i < 14; i++) { const x = -30 + i * 88; const n = 7 + (i % 3) * 3; for (let k = 0; k < n; k++) { ctx.fillStyle = dk((k + i) % 3 ? '#ff9d1c' : '#fff1a8', lt); ctx.beginPath(); ctx.arc(x + Math.sin(t + i + k * 0.5) * 2, 470 + k * 30, 13, 0, Math.PI * 2); ctx.fill(); } }
  // stage lip
  ctx.fillStyle = dk('#c21a5a', lt); ctx.fillRect(-600, FLOOR - 26, 2280, 26);
}
function fairyLights(ctx, t, lt, o = {}) {
  const on = lt * (o.on ?? 1);
  for (let s = 0; s < 6; s++) {
    const y0 = 40 + s * 62, sag = 90 + s * 12, ph = s * 1.7;
    const pt = u => [lerp(-120, 1200, u), y0 + Math.sin(u * Math.PI) * sag + Math.sin(u * 7 + ph) * 8];
    ctx.strokeStyle = dk('#6a3a2a', Math.max(lt, 0.3)); ctx.lineWidth = 3; ctx.beginPath();
    for (let i = 0; i <= 40; i++) { const [x, y] = pt(i / 40); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke();
    for (let i = 0; i <= 30; i++) {
      const [x, y] = pt(i / 30); const off = o.popAt !== undefined && t > o.popAt + (s * 0.05 + hash(i + s * 31) * 0.25);
      const b = off ? 0 : on * (0.75 + 0.25 * Math.sin(t * 6 + i * 1.3 + s));
      ctx.fillStyle = b > 0.05 ? mix('#5a3a30', '#fff2b0', b) : '#2a1424'; ctx.beginPath(); ctx.arc(x, y + 8, 9, 0, Math.PI * 2); ctx.fill();
      if (b > 0.05) D.glow(ctx, x, y + 8, 46, 'rgba(255,220,140,A)', 0.5 * b);
    }
  }
}
// the LED floor: perspective tiles cycling on the beat. glow = residual brightness in the dark
function ledFloor(ctx, t, lt, o = {}) {
  ctx.fillStyle = dk('#3a1030', lt); ctx.fillRect(-600, FLOOR, 2280, 1400);
  const rows = 9, cols = 9, beat = Math.floor(t / BEAT), bk = beatK(t), slow = o.slow ? 1 : 0;
  const rowY = j => FLOOR + (1920 - FLOOR + 600) * Math.pow(j / rows, 1.6);
  for (let j = 0; j < rows; j++) for (let i = -cols; i < cols; i++) {
    const y0 = rowY(j), y1 = rowY(j + 1);
    const xAt = (x, y) => 540 + (x - 540) * (y - VPY) / (FLOOR - VPY);
    const xa = 540 + i * 150, xb = xa + 150;
    const c = LED[Math.floor(hash(i * 7.3 + j * 13.1 + (slow ? 0 : beat) * 3.7) * LED.length)];
    const on = Math.max(o.glow || 0, lt) * (0.55 + 0.45 * bk);
    ctx.fillStyle = on > 0.02 ? mix(DARK, c, on) : DARK;
    ctx.beginPath(); ctx.moveTo(xAt(xa, y0) + 3, y0 + 2); ctx.lineTo(xAt(xb, y0) - 3, y0 + 2); ctx.lineTo(xAt(xb, y1) - 3, y1 - 2); ctx.lineTo(xAt(xa, y1) + 3, y1 - 2); ctx.closePath(); ctx.fill();
  }
}
// ---------------------------------------------------------------- people
// crowd dancer (colourful): feet x,y, height h; seed changes outfit + move
const OUTFITS = ['#e0206a', '#ffb000', '#1fa3b8', '#ff6a1a', '#8a3ad0', '#2fae5e', '#ff4a8a', '#f2d22a'];
function crowdDancer(ctx, x, y, h, t, seed, o = {}) {
  const lt = o.lt ?? 1, u = h / 100, ph = t / BEAT * Math.PI + seed * 1.9, sw = Math.sin(ph);
  const up = o.still ? 0 : Math.abs(sw) * 3 * u;
  const col = dk(OUTFITS[seed % OUTFITS.length], lt), acc = dk(OUTFITS[(seed + 3) % OUTFITS.length], lt), skin = dk(seed % 3 ? '#a8703e' : '#c98a5a', lt);
  const lehenga = seed % 2 === 0;
  ctx.save(); ctx.translate(x, y - up); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  // legs
  ctx.strokeStyle = dk('#2a1a22', lt); ctx.lineWidth = 6 * u;
  if (!lehenga) for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(s * 5 * u, -46 * u); ctx.lineTo(s * (6 + (o.still ? 0 : s * sw * 3)) * u, -2 * u); ctx.stroke(); }
  // arms (behind the body when raised)
  const arm = (s) => {
    let a1, a2;
    if (o.clap) { a1 = s * 0.5; a2 = s * 1.2 + Math.abs(Math.sin(ph * 2)) * s * 0.3; }
    else if (o.still) { a1 = s * 0.12; a2 = 0; }
    else { a1 = s * (s * sw > 0 ? 2.6 : 1.9); a2 = s * (s * sw > 0 ? 0.3 : 0.9); }
    ctx.save(); ctx.translate(s * 10 * u, -78 * u); ctx.rotate(-a1);
    ctx.strokeStyle = skin; ctx.lineWidth = 4.6 * u; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 19 * u); ctx.stroke();
    ctx.translate(0, 19 * u); ctx.rotate(-a2); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 16 * u); ctx.stroke();
    ctx.fillStyle = dk('#ffd23a', lt); ctx.fillRect(-2.6 * u, 10 * u, 5.2 * u, 2 * u);
    ctx.restore();
  };
  arm(-1); arm(1);
  // body: lehenga (flared skirt + blouse) or kurta
  ctx.fillStyle = col;
  if (lehenga) {
    ctx.beginPath(); ctx.moveTo(-9 * u, -52 * u); ctx.lineTo(9 * u, -52 * u); ctx.lineTo((22 + sw * 2) * u, 0); ctx.lineTo((-22 + sw * 2) * u, 0); ctx.closePath(); ctx.fill();
    ctx.fillStyle = acc; ctx.fillRect(-22 * u, -5 * u, 44 * u, 5 * u);
    ctx.fillStyle = col; D.rrect(ctx, -10 * u, -82 * u, 20 * u, 32 * u, 4 * u); ctx.fill();
    ctx.strokeStyle = acc; ctx.lineWidth = 3 * u; ctx.beginPath(); ctx.moveTo(-9 * u, -81 * u); ctx.lineTo(9 * u, -54 * u); ctx.stroke();
  } else {
    D.rrect(ctx, -11 * u, -82 * u, 22 * u, 44 * u, 5 * u); ctx.fill();
    ctx.fillStyle = acc; ctx.fillRect(-1 * u, -82 * u, 2 * u, 24 * u);
  }
  // head + hair
  ctx.fillStyle = skin; ctx.fillRect(-2.4 * u, -88 * u, 4.8 * u, 7 * u);
  ctx.beginPath(); ctx.ellipse(0, -93 * u, 6.2 * u, 7.4 * u, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#140a0a'; ctx.beginPath(); ctx.ellipse(0, -96 * u, 6.6 * u, 4.8 * u, 0, Math.PI, 0); ctx.fill();
  if (lehenga) { ctx.beginPath(); ctx.ellipse(0, -100 * u, 3.4 * u, 2.6 * u, 0, 0, Math.PI * 2); ctx.fill(); }
  if (o.stare || o.eyes) for (const s of [-1, 1]) { ctx.fillStyle = '#fff4e6'; ctx.beginPath(); ctx.arc(s * 2.4 * u, -93 * u, 1.3 * u, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#140a0a'; ctx.beginPath(); ctx.arc(s * 2.4 * u, -93 * u, 0.6 * u, 0, Math.PI * 2); ctx.fill(); }
  else { ctx.strokeStyle = '#140a0a'; ctx.lineWidth = 0.8 * u; ctx.beginPath(); ctx.arc(0, -90 * u, 2.6 * u, 0.2, Math.PI - 0.2); ctx.stroke(); }
  ctx.restore();
}
// the monster. feet at (x,y) (front foot), height h. o: rev (0 normal knee -> 1 backwards), bob, you (white kurta, your face),
// grin, lt, arms ('dance' | 'reach' | 'down')
function dancer(ctx, x, y, h, t, o = {}) {
  const lt = o.lt ?? 1, rev = o.rev ?? 1, you = !!o.you;
  const ph = t / BEAT * Math.PI;
  const bob = (o.bob ?? 1) * Math.abs(Math.sin(ph)) * h * 0.025;
  const cloth = you ? dk('#f4efe6', lt) : dk('#3a1638', lt), cloth2 = you ? dk('#d8d0c2', lt) : dk('#24091f', lt);
  const trim = you ? dk('#c8b89a', lt) : dk('#e7b648', lt);
  const skin = you ? dk('#b77a50', lt) : dk('#b9aeb4', lt);
  const u = h / 100;
  ctx.save(); ctx.translate(x, y);
  // rim glow (pink stage light) so the outline pops on any background
  ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  // legs in profile: hip -> knee (backwards = +x) -> ankle -> foot (forward = -x)
  const hipY = -50 * u + bob * 0.2;
  const legs = (pass) => {
    for (const s of [-1, 1]) {
      const hx = s * 6 * u, kneeDX = lerp(-10, 19, rev) * u, kneeY = -27 * u + (1 - Math.abs(Math.sin(ph + s))) * 2 * u, anX = s * 8 * u + lerp(0, -6, rev) * u, anY = -5 * u;
      ctx.lineWidth = (pass ? 6.2 : 8.4) * u; ctx.strokeStyle = pass ? (s < 0 ? cloth2 : cloth) : (you ? dk('#9a8a70', lt) : dk('#ff7ab8', lt));
      ctx.beginPath(); ctx.moveTo(hx, hipY); ctx.lineTo(hx + kneeDX, kneeY); ctx.lineTo(anX, anY); ctx.stroke();
      // knee knob
      if (pass) { ctx.fillStyle = cloth2; ctx.beginPath(); ctx.arc(hx + kneeDX, kneeY, 4.2 * u, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = you ? dk('#ffffff', lt) : dk('#ff9ac8', lt); ctx.beginPath(); ctx.ellipse(hx + kneeDX + Math.sign(kneeDX) * 3 * u, kneeY, 1.8 * u, 2.8 * u, 0, 0, Math.PI * 2); ctx.fill(); }
      // jutti pointing forward (-x)
      ctx.fillStyle = pass ? trim : (you ? dk('#9a8a70', lt) : dk('#ff7ab8', lt)); ctx.beginPath(); ctx.moveTo(anX + 3 * u, anY - 2 * u); ctx.lineTo(anX + 3.5 * u, 0); ctx.lineTo(anX - 11 * u, 0); ctx.quadraticCurveTo(anX - 14 * u, -3 * u, anX - 10 * u, -2.5 * u); ctx.closePath(); ctx.fill();
    }
  };
  legs(false); legs(true);
  // sherwani / kurta: long coat to the knee
  ctx.translate(0, -bob);
  const coat = () => { ctx.beginPath(); ctx.moveTo(-10 * u, -82 * u); ctx.quadraticCurveTo(-13 * u, -60 * u, -14 * u, -40 * u); ctx.lineTo(14 * u, -40 * u); ctx.quadraticCurveTo(13 * u, -60 * u, 10 * u, -82 * u); ctx.quadraticCurveTo(0, -85 * u, -10 * u, -82 * u); ctx.closePath(); };
  ctx.save(); ctx.translate(0, 0); coat(); ctx.lineWidth = 2.6 * u; ctx.strokeStyle = you ? dk('#9a8a70', lt) : dk('#ff7ab8', lt); ctx.stroke(); ctx.fillStyle = cloth; ctx.fill(); ctx.restore();
  ctx.strokeStyle = trim; ctx.lineWidth = 1.2 * u; ctx.beginPath(); ctx.moveTo(0, -82 * u); ctx.lineTo(0, -41 * u); ctx.stroke();
  ctx.fillStyle = trim; for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.arc(1.8 * u, -79 * u + i * 6 * u, 0.9 * u, 0, Math.PI * 2); ctx.fill(); }
  if (!you) { ctx.strokeStyle = dk('#e7b648', lt); ctx.lineWidth = 2.2 * u; ctx.beginPath(); ctx.moveTo(-9 * u, -81 * u); ctx.quadraticCurveTo(2 * u, -64 * u, 12 * u, -44 * u); ctx.stroke(); }
  // arms: bhangra (one up, one out) alternating on the beat; 'reach' = both forward-down; 'down'
  const arm = (s, ang) => {
    ctx.save(); ctx.translate(s * 10 * u, -80 * u); ctx.rotate(ang);
    ctx.lineWidth = 5 * u; ctx.strokeStyle = cloth; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 22 * u); ctx.stroke();
    ctx.save(); ctx.translate(0, 22 * u); ctx.rotate(s * (o.arms === 'reach' ? 0.2 : -0.7));
    ctx.strokeStyle = cloth; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 18 * u); ctx.stroke();
    ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, 22 * u, 2.6 * u, 4 * u, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = skin; ctx.lineWidth = 1.1 * u; for (let f = -1; f <= 1; f++) { ctx.beginPath(); ctx.moveTo(f * 1.2 * u, 24 * u); ctx.lineTo(f * 1.8 * u, 31 * u); ctx.stroke(); }
    ctx.restore(); ctx.restore();
  };
  const sw = Math.sin(ph);
  if (o.arms === 'reach') { arm(-1, -0.5); arm(1, 0.5); }
  else if (o.arms === 'down') { arm(-1, 0.15); arm(1, -0.15); }
  else { arm(-1, sw > 0 ? 2.7 : 1.5); arm(1, sw > 0 ? -1.5 : -2.7); }
  // neck + head
  ctx.fillStyle = skin; ctx.fillRect(-2.6 * u, -88 * u, 5.2 * u, 7 * u);
  const hx = Math.sin(ph * 0.5) * 1.5 * u, hy = -95 * u;
  ctx.save(); ctx.translate(hx, hy); ctx.rotate(Math.sin(ph) * 0.12 + (o.tilt || 0));
  ctx.lineWidth = 1.6 * u; ctx.strokeStyle = you ? dk('#9a8a70', lt) : dk('#ff7ab8', lt);
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, 0, 6.4 * u, 8 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  if (you) {
    ctx.fillStyle = '#0b0706'; ctx.beginPath(); ctx.ellipse(0, -4.5 * u, 6.8 * u, 4.6 * u, 0, Math.PI, 0); ctx.fill();
    for (const s of [-1, 1]) { ctx.fillStyle = '#efe6da'; ctx.beginPath(); ctx.ellipse(s * 2.5 * u, -0.5 * u, 1.6 * u, 1.5 * u, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#1a0c06'; ctx.beginPath(); ctx.arc(s * 2.5 * u, -0.5 * u, 0.7 * u, 0, Math.PI * 2); ctx.fill(); }
    ctx.fillStyle = '#2a0e08'; ctx.beginPath(); ctx.ellipse(0, 4 * u, 1.6 * u, 2 * u, 0, 0, Math.PI * 2); ctx.fill();
  } else {
    // safa (turban) in gold + a too-wide closed-eye smile
    ctx.fillStyle = dk('#e7b648', lt); ctx.beginPath(); ctx.ellipse(0, -5 * u, 7.4 * u, 4.6 * u, 0, Math.PI, 0); ctx.fill(); ctx.fillRect(-7.4 * u, -5.4 * u, 14.8 * u, 2.6 * u);
    ctx.fillStyle = dk('#c21a5a', lt); ctx.beginPath(); ctx.arc(0, -6 * u, 1.4 * u, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#1a0a14'; ctx.lineWidth = 0.9 * u;
    for (const s of [-1, 1]) { ctx.beginPath(); ctx.arc(s * 2.6 * u, 0, 1.5 * u, Math.PI * 1.1, Math.PI * 1.9); ctx.stroke(); }
    const g = o.grin ?? 0.5;
    ctx.fillStyle = '#1a0a14'; ctx.beginPath(); ctx.moveTo(-5.4 * u, 2.4 * u); ctx.quadraticCurveTo(0, (5 + g * 4) * u, 5.4 * u, 2.4 * u); ctx.quadraticCurveTo(0, (3.6 + g * 1.4) * u, -5.4 * u, 2.4 * u); ctx.fill();
    ctx.fillStyle = '#f4efe6'; for (let i = -4; i <= 4; i++) ctx.fillRect(i * 1.05 * u - 0.35 * u, (2.9 + (1 - Math.abs(i) / 5) * 0.9) * u, 0.7 * u, 0.9 * u);
  }
  ctx.restore();
  ctx.restore();
}
// the whole dance floor. o: him {x, y, h, rev, grin, arms} | null, you {x,y,h}, light, popAt, crowd (0..1), stare, clap, glow
function floor(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  drapes(ctx, t, lt);
  fairyLights(ctx, t, lt, { popAt: o.popAt });
  ledFloor(ctx, t, lt, { glow: o.glow, slow: o.slow });
  const crowd = [[120, 1200, 320, 1], [960, 1200, 320, 2], [300, 1130, 260, 4], [790, 1130, 260, 3], [440, 1090, 220, 6], [650, 1090, 220, 5], [60, 1480, 470, 0], [1030, 1480, 470, 7], [180, 1800, 600, 2], [920, 1800, 600, 1]];
  const back = crowd.filter(c => c[1] < 1300), front = crowd.filter(c => c[1] >= 1300);
  const cOpt = { lt: Math.max(lt, o.glow ? 0.1 : 0), clap: o.clap, stare: o.stare, still: o.stare };
  if (o.crowd !== 0) back.forEach(c => crowdDancer(ctx, c[0], c[1], c[2], t, c[3], cOpt));
  if (o.him) { const m = o.him; dancer(ctx, m.x ?? 540, m.y ?? 1500, m.h ?? 1000, t, { lt: Math.max(lt, m.lt || 0), ...m }); }
  if (o.you) { const m = o.you; dancer(ctx, m.x ?? 540, m.y ?? 1500, m.h ?? 760, t, { lt, you: true, ...m }); }
  if (o.crowd !== 0) front.forEach(c => crowdDancer(ctx, c[0], c[1], c[2], t, c[3], cOpt));
}
// ---------------------------------------------------------------- the DJ booth (your POV, looking down at the console)
function console_(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  // the hall behind the decks, out of focus: pink drapes + fairy-light bokeh
  const hb = ctx.createLinearGradient(0, -700, 0, 1000); hb.addColorStop(0, dk('#ffc6de', lt * 0.85)); hb.addColorStop(1, dk('#e0408a', lt * 0.85));
  ctx.fillStyle = hb; ctx.fillRect(-600, -900, 2280, 1910);
  for (let i = 0; i < 30; i++) D.glow(ctx, hash(i * 3.1) * 1500 - 200, hash(i * 5.7) * 1500 - 500, 40 + hash(i) * 50, 'rgba(255,225,160,A)', 0.55 * lt);
  for (let i = 0; i < 7; i++) { ctx.fillStyle = dk(OUTFITS[i], lt * 0.8); ctx.beginPath(); ctx.ellipse(-60 + i * 200, 900 + Math.abs(Math.sin(t / BEAT * Math.PI + i)) * -30, 70, 160, 0, 0, Math.PI * 2); ctx.fill(); }
  // the table: black cloth with a pink LED strip, mixer + two jog wheels + laptop + phone
  ctx.fillStyle = dk('#1c1020', Math.max(lt, 0.5)); ctx.fillRect(-300, 1000, 1680, 1200);
  ctx.fillStyle = dk('#ff2e93', lt); ctx.fillRect(-300, 990, 1680, 14);
  ctx.fillStyle = '#26222c'; D.rrect(ctx, 120, 1120, 840, 560, 30); ctx.fill();
  ctx.fillStyle = '#16141a'; D.rrect(ctx, 140, 1140, 800, 520, 24); ctx.fill();
  for (const cx of [270, 810]) { ctx.fillStyle = '#0c0b0e'; ctx.beginPath(); ctx.arc(cx, 1330, 120, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = rgba('#20d4ff', 0.6 * Math.max(lt, 0.3)); ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(cx, 1330, 112, t * 3, t * 3 + 4.5); ctx.stroke(); ctx.fillStyle = '#3a3640'; ctx.beginPath(); ctx.arc(cx, 1330, 20, 0, Math.PI * 2); ctx.fill(); }
  // pads (beat-lit)
  const bk = beatK(t);
  for (let i = 0; i < 8; i++) { const c = LED[i % LED.length]; ctx.fillStyle = mix('#2a2630', c, Math.max(0.25, lt * (0.5 + 0.5 * (i % 4 === Math.floor(t / BEAT) % 4 ? bk : 0.2)))); D.rrect(ctx, 175 + (i % 4) * 62, 1500 + Math.floor(i / 4) * 62, 52, 52, 8); ctx.fill(); ctx.fillStyle = mix('#2a2630', c, Math.max(0.25, lt * 0.6)); D.rrect(ctx, 655 + (i % 4) * 62, 1500 + Math.floor(i / 4) * 62, 52, 52, 8); ctx.fill(); }
  // faders
  ctx.fillStyle = '#0c0b0e'; for (const fx of [480, 540, 600]) ctx.fillRect(fx - 5, 1220, 10, 220);
  ctx.fillStyle = '#d8d4dc'; for (const [fx, fy] of [[480, 1300], [540, 1260 + (o.fader || 0) * 140], [600, 1380]]) ctx.fillRect(fx - 22, fy, 44, 26);
  // the big PLAY button
  const pg = o.play ?? 0;
  ctx.fillStyle = mix('#3a1a2a', '#3ce07a', clamp(pg + 0.25 * lt)); ctx.beginPath(); ctx.arc(540, 1560, 62, 0, Math.PI * 2); ctx.fill();
  if (pg > 0) D.glow(ctx, 540, 1560, 200, 'rgba(60,224,122,A)', 0.6 * pg);
  ctx.fillStyle = '#0c0b0e'; ctx.beginPath(); ctx.moveTo(522, 1530); ctx.lineTo(522, 1590); ctx.lineTo(572, 1560); ctx.closePath(); ctx.fill();
  // laptop at the back with the waveform, phone at the right
  ctx.fillStyle = '#2a2832'; ctx.beginPath(); ctx.moveTo(300, 1100); ctx.lineTo(780, 1100); ctx.lineTo(820, 1010); ctx.lineTo(260, 1010); ctx.closePath(); ctx.fill();
  if (o.phone !== false) phone(ctx, t, { ...o.phone, x: 1010, y: 1300, s: 1, lt: Math.max(lt, 0.5) });
  if (o.note) note(ctx, t, { ...o.note, x: 380, y: 1260, s: 0.62, rot: -0.08 });
}
function phone(ctx, t, o = {}) {
  ctx.save(); ctx.translate(o.x ?? 540, o.y ?? 960); ctx.scale(o.s ?? 1, o.s ?? 1); ctx.rotate(o.rot ?? -0.12);
  ctx.fillStyle = '#0c0b0e'; D.rrect(ctx, -110, -200, 220, 400, 30); ctx.fill();
  const lit = o.lt ?? 1; const sg = ctx.createLinearGradient(0, -180, 0, 180); sg.addColorStop(0, mix('#1a1020', '#2a2050', lit)); sg.addColorStop(1, mix('#100a14', '#5a2a6a', lit));
  ctx.fillStyle = sg; D.rrect(ctx, -98, -186, 196, 372, 22); ctx.fill();
  ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.font = '64px Serif4'; ctx.fillText(o.time || '11:40', 0, -100);
  ctx.font = '22px Serif4i'; ctx.fillStyle = '#ffd6e8';
  const reqs = o.reqs || ['play kala chashma', 'one more bhangra pls'];
  reqs.forEach((r, i) => { ctx.fillStyle = 'rgba(255,255,255,0.16)'; D.rrect(ctx, -86, -50 + i * 64, 172, 50, 12); ctx.fill(); ctx.fillStyle = i >= (o.redFrom ?? 9) ? '#ff6a6a' : '#ffe6f2'; ctx.fillText(r, 0, -18 + i * 64); });
  ctx.restore();
}
// the rules, written on a sticky note by the event mama ji
function note(ctx, t, o = {}) {
  ctx.save(); ctx.translate(o.x ?? 560, o.y ?? 930); ctx.scale(o.s ?? 1, o.s ?? 1); ctx.rotate(o.rot ?? -0.05);
  ctx.fillStyle = 'rgba(0,0,0,0.4)'; ctx.fillRect(-350, -220, 720, 470);
  const pg = ctx.createLinearGradient(-360, 0, 360, 0); pg.addColorStop(0, '#ffe9f4'); pg.addColorStop(0.7, '#ffc6e0'); pg.addColorStop(1, '#d88aac');
  ctx.fillStyle = pg; ctx.beginPath(); ctx.moveTo(-360, -240); ctx.lineTo(350, -228); ctx.lineTo(360, 220); ctx.lineTo(-350, 236); ctx.closePath(); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.55)'; ctx.fillRect(-90, -262, 180, 52);
  ctx.fillStyle = '#2a0a1a'; ctx.font = '58px Serif4i'; ctx.textAlign = 'left';
  const a1 = clamp((t - (o.l1 || 0)) / 0.25), a2 = clamp((t - (o.l2 || 0)) / 0.25);
  ctx.globalAlpha = 0.25 + 0.75 * a1; ctx.fillText('1. Play every', -310, -95); ctx.fillText('    request.', -310, -32);
  ctx.globalAlpha = 0.25 + 0.75 * a2; ctx.fillStyle = '#9a0a1a'; ctx.fillText('2. Never play', -310, 50); ctx.fillText('    one last song.', -310, 112);
  ctx.globalAlpha = 0.8; ctx.font = '36px Serif4i'; ctx.fillStyle = '#5a1a38'; ctx.fillText('— Mama ji', 100, 190);
  ctx.globalAlpha = 1; ctx.restore();
}
// headphones over Wd8.myFace (same 560,980 origin)
function headphones(ctx, lt = 1) {
  ctx.save(); ctx.translate(560, 980);
  ctx.strokeStyle = '#18161c'; ctx.lineWidth = 46; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-285, -20); ctx.bezierCurveTo(-320, -520, 320, -520, 290, -40); ctx.stroke();
  for (const [x, r] of [[-280, 0.1], [285, -0.1]]) { ctx.fillStyle = '#18161c'; ctx.beginPath(); ctx.ellipse(x, 10, 70, 120, r, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = mix('#3a2a40', '#ff2e93', lt); ctx.beginPath(); ctx.ellipse(x + (x < 0 ? -30 : 30), 10, 26, 70, r, 0, Math.PI * 2); ctx.fill(); }
  ctx.restore();
}
// your hands on the faders (POV from above): wrist bottom, fingers at (x,y). lifted = 0..1 pulled up out of frame by o.grab
function myHands(ctx, t, o = {}) {
  const lift = o.lift || 0;
  for (const [x, y, s] of [[440, 1330, -1], [660, 1390, 1]]) {
    const yy = y - lift * 700, xx = x + s * lift * 60;
    ctx.save(); ctx.translate(xx, yy); ctx.rotate(s * 0.12);
    ctx.fillStyle = '#f2ede4'; ctx.fillRect(-80, 160, 160, 800);
    ctx.fillStyle = '#9a6440'; ctx.beginPath(); ctx.ellipse(0, 70, 78, 110, 0, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = '#9a6440'; ctx.lineWidth = 30; ctx.lineCap = 'round';
    for (let f = -1.5; f <= 1.5; f++) { ctx.beginPath(); ctx.moveTo(f * 30, 0); ctx.lineTo(f * 34, -90 + Math.abs(f) * 14); ctx.stroke(); }
    ctx.beginPath(); ctx.moveTo(-s * 60, 70); ctx.lineTo(-s * 110, 10); ctx.stroke();
    ctx.restore();
  }
  // cold grey hands with too many knuckles closing on your wrists from above
  if (o.grab !== undefined) {
    const g = clamp(o.grab);
    for (const [x, y, s] of [[440, 1330, -1], [660, 1390, 1]]) {
      const yy = lerp(-300, y + 120, E.out(g)) - lift * 700, xx = x + s * lift * 60;
      ctx.save(); ctx.translate(xx, yy);
      ctx.strokeStyle = '#3a1638'; ctx.lineWidth = 90; ctx.beginPath(); ctx.moveTo(0, -1600); ctx.lineTo(0, -120); ctx.stroke();
      ctx.fillStyle = '#b9aeb4'; ctx.beginPath(); ctx.ellipse(0, -40, 80, 100, 0, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = '#b9aeb4'; ctx.lineWidth = 22; ctx.lineCap = 'round';
      for (let f = -1.5; f <= 1.5; f++) { ctx.beginPath(); ctx.moveTo(f * 28, 20); ctx.lineTo(f * 40, 110); ctx.lineTo(f * 20, 190); ctx.lineTo(f * 6, 230); ctx.stroke(); ctx.fillStyle = '#7a6e76'; ctx.beginPath(); ctx.arc(f * 40, 110, 9, 0, Math.PI * 2); ctx.fill(); }
      ctx.restore();
    }
  }
}
// close: legs on the LED floor, profile. who 'him' | 'you'. rev 0..1
function legs(ctx, t, o = {}) {
  const lt = o.light ?? 1, you = o.who === 'you';
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, dk('#ff8ac0', lt)); bg.addColorStop(1, dk('#ffcf6a', lt));
  ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 1600);
  for (let i = 0; i < 14; i++) D.glow(ctx, hash(i * 2.3) * 1200 - 60, hash(i * 4.1) * 900, 60 + hash(i) * 60, 'rgba(255,236,180,A)', 0.5 * lt);
  // floor tiles in strong perspective
  const bk = beatK(t), beat = Math.floor(t / BEAT);
  for (let j = 0; j < 6; j++) for (let i = -4; i < 5; i++) {
    const y0 = 1240 + Math.pow(j / 6, 1.5) * 700, y1 = 1240 + Math.pow((j + 1) / 6, 1.5) * 700;
    const w0 = 160 + (y0 - 1240) * 1.1, w1 = 160 + (y1 - 1240) * 1.1;
    const c = LED[Math.floor(hash(i * 5.1 + j * 9.7 + beat * 2.3) * LED.length)];
    ctx.fillStyle = mix(DARK, c, Math.max(o.glow || 0, lt) * (0.55 + 0.45 * bk));
    ctx.beginPath(); ctx.moveTo(540 + i * w0 + 4, y0 + 3); ctx.lineTo(540 + (i + 1) * w0 - 4, y0 + 3); ctx.lineTo(540 + (i + 1) * w1 - 4, y1 - 3); ctx.lineTo(540 + i * w1 + 4, y1 - 3); ctx.closePath(); ctx.fill();
  }
  // two legs, profile, hips off the top of frame
  const rev = o.rev ?? 1, cloth = you ? dk('#f4efe6', lt) : dk('#3a1638', lt), cloth2 = you ? dk('#d8d0c2', lt) : dk('#24091f', lt);
  const step = Math.sin(t / BEAT * Math.PI);
  for (const [s, x0] of [[-1, 430], [1, 640]]) {
    const hip = [x0, -100], knee = [x0 + lerp(-200, 260, rev), 640 + s * step * 20], ank = [x0 - 20, 1290 + (s > 0 ? Math.max(0, step) * -60 : Math.max(0, -step) * -60)];
    ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.strokeStyle = you ? dk('#9a8a70', lt) : dk('#ff7ab8', lt); ctx.lineWidth = 172; ctx.beginPath(); ctx.moveTo(...hip); ctx.lineTo(...knee); ctx.lineTo(...ank); ctx.stroke();
    ctx.strokeStyle = s < 0 ? cloth2 : cloth; ctx.lineWidth = 150; ctx.beginPath(); ctx.moveTo(...hip); ctx.lineTo(...knee); ctx.lineTo(...ank); ctx.stroke();
    // churidar folds at the ankle, the knee joint
    ctx.strokeStyle = rgba('#000000', 0.25); ctx.lineWidth = 8; for (let k = 0; k < 4; k++) { ctx.beginPath(); ctx.moveTo(ank[0] - 70, ank[1] - 60 - k * 30); ctx.lineTo(ank[0] + 70, ank[1] - 80 - k * 30); ctx.stroke(); }
    ctx.fillStyle = cloth2; ctx.beginPath(); ctx.arc(...knee, 92, 0, Math.PI * 2); ctx.fill();
    // jutti pointing forward (left)
    ctx.fillStyle = you ? dk('#c8b89a', lt) : dk('#e7b648', lt); ctx.beginPath(); ctx.moveTo(ank[0] + 80, ank[1] - 40); ctx.lineTo(ank[0] + 90, ank[1] + 50); ctx.lineTo(ank[0] - 260, ank[1] + 50); ctx.quadraticCurveTo(ank[0] - 330, ank[1] - 10, ank[0] - 230, ank[1] - 20); ctx.closePath(); ctx.fill();
  }
}
// close: his head up in the fairy lights, strings caught round his neck
function headLights(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, dk('#ffe2ee', lt)); bg.addColorStop(1, dk('#ff9cc6', lt)); ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  ctx.save(); ctx.translate(540, 960); ctx.scale(3.2, 3.2); ctx.translate(-540, -260);
  fairyLights(ctx, t, lt);
  ctx.restore();
  ctx.save(); ctx.translate(540, 860); const s = 19; ctx.scale(s, s);
  dancer(ctx, 0, 95, 100, t, { lt, grin: o.grin ?? 0.6, bob: 0.2, arms: 'down', tilt: o.tilt || 0 });
  ctx.restore();
  // strings in front of him
  ctx.save(); ctx.translate(540, 960); ctx.scale(3.2, 3.2); ctx.translate(-540, -120);
  fairyLights(ctx, t + 3, lt);
  ctx.restore();
}
// aunties shouting "one last song!" (busts, bright)
function aunties(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  ctx.save(); L.blurLayer(ctx, 'sgBg', 0.08, (x) => { x.save(); x.translate(540, 960); x.scale(1.4, 1.4); x.translate(-540, -800); floor(x, t, { him: { x: 560, y: 1450, h: 1150 } }); x.restore(); }, 1); ctx.restore();
  const A = [[230, 1250, '#e0206a', '#ffd23a', 0.9], [560, 1180, '#ffb000', '#1fa3b8', 1.05], [880, 1270, '#2fae5e', '#ff4a8a', 0.92]];
  A.forEach(([x, y, c, b, s], i) => {
    const sh = clamp((t - (o.shout || 0) - i * 0.08) / 0.2);
    ctx.save(); ctx.translate(x, y + Math.sin(t * 9 + i) * 6 * sh); ctx.scale(s, s);
    // arm raised, pointing at you
    ctx.strokeStyle = '#a8703e'; ctx.lineWidth = 46; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(i === 1 ? 120 : -120, 220); ctx.lineTo((i === 1 ? 180 : -170) + sh * 20, lerp(240, -60, sh)); ctx.stroke();
    ctx.fillStyle = dk(c, lt); ctx.beginPath(); ctx.moveTo(-230, 760); ctx.bezierCurveTo(-230, 300, -150, 170, 0, 160); ctx.bezierCurveTo(150, 170, 230, 300, 230, 760); ctx.fill();
    ctx.fillStyle = dk(b, lt); ctx.beginPath(); ctx.moveTo(-60, 170); ctx.lineTo(60, 170); ctx.lineTo(220, 520); ctx.lineTo(150, 560); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#a8703e'; ctx.fillRect(-36, 100, 72, 80);
    ctx.beginPath(); ctx.ellipse(0, 20, 108, 128, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#120808'; ctx.beginPath(); ctx.ellipse(0, -40, 116, 86, 0, Math.PI, 0); ctx.fill(); ctx.beginPath(); ctx.arc(0, -120, 40, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = dk(c, lt); ctx.beginPath(); ctx.moveTo(-130, -30); ctx.quadraticCurveTo(0, -190, 130, -30); ctx.lineTo(150, 140); ctx.lineTo(118, 140); ctx.quadraticCurveTo(110, -60, 0, -70); ctx.quadraticCurveTo(-110, -60, -118, 140); ctx.lineTo(-150, 140); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#d0102a'; ctx.beginPath(); ctx.arc(0, -18, 10, 0, Math.PI * 2); ctx.fill();
    for (const s2 of [-1, 1]) { ctx.fillStyle = '#efe6da'; ctx.beginPath(); ctx.ellipse(s2 * 40, 12, 20, 14, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#1a0c06'; ctx.beginPath(); ctx.arc(s2 * 40, 12, 8, 0, Math.PI * 2); ctx.fill(); }
    ctx.fillStyle = '#3a0a0a'; ctx.beginPath(); ctx.ellipse(0, 78, 34, 10 + sh * 30, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#ffd23a'; for (const s2 of [-1, 1]) { ctx.beginPath(); ctx.arc(s2 * 108, 60, 16, 0, Math.PI * 2); ctx.fill(); }
    ctx.restore();
  });
}
// the booth from the FRONT (the floor's view): him behind the console, folded down, headphones on his long neck
function boothFront(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  drapes(ctx, t, lt); fairyLights(ctx, t, lt, {});
  ctx.fillStyle = dk('#3a1030', lt); ctx.fillRect(-600, FLOOR, 2280, 1400);
  // him, very tall, bent at the waist over the decks
  ctx.save(); ctx.translate(540, 1480); const u = 13;
  const lean = o.lean ?? 0.35;
  ctx.rotate(0); ctx.translate(0, 0);
  dancer(ctx, 0, 300, 1500, t, { lt, grin: o.grin ?? 0.8, arms: 'reach', bob: 0.3, tilt: lean * 0.5 });
  ctx.restore();
  // booth panel
  ctx.fillStyle = dk('#1c1020', Math.max(lt, 0.6)); ctx.fillRect(80, 1380, 920, 600);
  ctx.fillStyle = dk('#ff2e93', lt); ctx.fillRect(80, 1372, 920, 16);
  ctx.save(); ctx.font = '200px Serif4'; ctx.textAlign = 'center'; ctx.shadowColor = 'rgba(32,212,255,0.9)'; ctx.shadowBlur = 50; ctx.fillStyle = '#c8f4ff'; ctx.fillText('DJ', 540, 1680); ctx.restore();
  ctx.fillStyle = '#26222c'; ctx.fillRect(140, 1330, 800, 60);
  if (o.play) { D.glow(ctx, 640, 1330, 160, 'rgba(60,224,122,A)', 0.7 * o.play); }
}
module.exports = { floor, drapes, fairyLights, ledFloor, crowdDancer, dancer, console_, phone, note, headphones, myHands, legs, headLights, aunties, boothFront, LED, BEAT, beatK, dk, FLOOR };
