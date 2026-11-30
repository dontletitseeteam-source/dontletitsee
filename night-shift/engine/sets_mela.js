// NIGHT SHIFT S2 Ep 7 — the mela giant wheel (no-voice episode). Palette: dusk-violet to saffron sky, a giant wheel ringed
// with warm bulbs (red rim, gold spokes), candy-coloured cabins, striped stalls, bunting; lights-out = blue moonlight only.
// World = screen space at zoom 1: wheel hub C, radius R, ground at GY, the ticket booth at the wheel's right foot.
// The girl sits in the top cabin; her neck hangs over the cabin's front bar all the way down to the ground (o.neck 0..1).
const D = require('./draw');
const L = require('./look4');
const Wd = require('./sets_wedding');
const { clamp, lerp, E, hash } = D;
const { mix, rgba, dust } = L;

const CX = 540, CY = 720, R = 430, GY = 1400, NIGHT = '#0a1830';
const BOOTH = { x0: 700, x1: 900, top: 1170 };
const WIN = [800, 1255];                     // the booth window (where her head stops)
const NC = 8;                                // cabins
const dk = (c, lt) => (lt >= 1 ? c : mix(c, NIGHT, (1 - lt) * 0.86));
const CABC = ['#e8343a', '#2a8ae0', '#f2b81e', '#2fb07a', '#e0408a', '#ff7a1a', '#7a4ae0', '#18b0c0'];
const rim = (a, r = R) => [CX + Math.cos(a) * r, CY + Math.sin(a) * r];

function bulb(ctx, x, y, r, col, lt, a = 1) {
  if (lt < 0.4) { ctx.fillStyle = dk('#5a4a3a', lt); ctx.beginPath(); ctx.arc(x, y, r * 0.7, 0, 7); ctx.fill(); return; }
  ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill();
  ctx.fillStyle = rgba('#fffbe8', 0.9 * a); ctx.beginPath(); ctx.arc(x, y, r * 0.5, 0, 7); ctx.fill();
}

// ---------------------------------------------------------------- background: sky, stalls, bunting, ground
function backdrop(ctx, t, lt) {
  const sk = ctx.createLinearGradient(0, -400, 0, GY);
  sk.addColorStop(0, dk('#5a2a78', lt)); sk.addColorStop(0.45, dk('#c8507a', lt)); sk.addColorStop(0.8, dk('#ff9a52', lt)); sk.addColorStop(1, dk('#ffc874', lt));
  ctx.fillStyle = sk; ctx.fillRect(-900, -900, 2880, GY + 900);
  if (lt < 0.6) { D.glow(ctx, 230, 210, 260, 'rgba(150,190,255,A)', 0.35 * (1 - lt)); ctx.fillStyle = rgba('#dfe8ff', 0.9 * (1 - lt)); ctx.beginPath(); ctx.arc(230, 210, 46, 0, 7); ctx.fill(); }
  // far stalls: striped awnings + bulb strings on both sides of the wheel
  for (let i = 0; i < 9; i++) {
    const x = -260 + i * 200 + (i > 3 ? 120 : 0), w = 170, top = 1180 + (i % 2) * 20;
    if (x > 250 && x < 660) continue;
    ctx.fillStyle = dk(['#7a2a1a', '#2a3a6a', '#6a1a4a'][i % 3], lt); ctx.fillRect(x, top + 40, w, GY - top - 40);
    ctx.fillStyle = dk('#ffd27a', lt); ctx.fillRect(x + 14, top + 60, w - 28, 70);        // lit counter
    for (let k = 0; k < 6; k++) { ctx.fillStyle = dk(k % 2 ? '#fbf2e0' : ['#e8343a', '#2a8ae0', '#2fb07a'][i % 3], lt); ctx.beginPath(); ctx.moveTo(x + k * w / 6, top); ctx.lineTo(x + (k + 1) * w / 6, top); ctx.lineTo(x + (k + 1) * w / 6, top + 44); ctx.quadraticCurveTo(x + (k + 0.5) * w / 6, top + 60, x + k * w / 6, top + 44); ctx.closePath(); ctx.fill(); }
    for (let k = 0; k < 7; k++) bulb(ctx, x + 8 + k * (w - 16) / 6, top - 6, 5, '#ffe08a', lt);
  }
  // ground: lit dust, trampled
  const g = ctx.createLinearGradient(0, GY - 20, 0, 2300); g.addColorStop(0, dk('#e0905a', lt)); g.addColorStop(0.4, dk('#a85a34', lt)); g.addColorStop(1, dk('#4a2414', lt));
  ctx.fillStyle = g; ctx.fillRect(-900, GY - 20, 2880, 1400);
  if (lt > 0.5) D.glow(ctx, CX, GY, 700, 'rgba(255,200,120,A)', 0.35 * lt);
}
function bunting(ctx, t, lt, x0, y0, x1, y1, sag, n, seed) {
  ctx.strokeStyle = dk('#3a2418', lt); ctx.lineWidth = 2; ctx.beginPath();
  const pt = k => [lerp(x0, x1, k), lerp(y0, y1, k) + Math.sin(Math.PI * k) * sag];
  for (let i = 0; i <= 20; i++) { const [x, y] = pt(i / 20); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke();
  for (let i = 0; i < n; i++) {
    const k = (i + 0.5) / n, [x, y] = pt(k), sw = Math.sin(t * 2.2 + i + seed) * 4;
    ctx.fillStyle = dk(['#ffcf3a', '#e8343a', '#2fb07a', '#2a8ae0', '#ff7ab0'][(i + seed) % 5], lt);
    ctx.beginPath(); ctx.moveTo(x - 16, y); ctx.lineTo(x + 16, y); ctx.lineTo(x + sw, y + 38); ctx.closePath(); ctx.fill();
  }
}

// ---------------------------------------------------------------- the wheel
function cabin(ctx, px, py, col, lt, o = {}) {
  // pivot (px,py) on the rim; the cabin hangs below it
  const sw = o.sway || 0;
  ctx.save(); ctx.translate(px, py); ctx.rotate(sw);
  ctx.strokeStyle = dk('#3a2a20', lt); ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(-44, 40); ctx.moveTo(0, 0); ctx.lineTo(44, 40); ctx.stroke();
  // canopy
  ctx.fillStyle = dk(col, lt); ctx.beginPath(); ctx.moveTo(-56, 40); ctx.quadraticCurveTo(0, 8, 56, 40); ctx.lineTo(56, 48); ctx.lineTo(-56, 48); ctx.closePath(); ctx.fill();
  // riders (heads + shoulders behind the front panel)
  if (o.riders) for (let k = 0; k < o.riders; k++) { const rx = (k - (o.riders - 1) / 2) * 34; ctx.fillStyle = dk('#1a1218', lt); ctx.beginPath(); ctx.ellipse(rx, 80, 15, 17, 0, 0, 7); ctx.fill(); ctx.beginPath(); ctx.ellipse(rx, 104, 20, 12, 0, 0, 7); ctx.fill(); }
  if (o.inside) o.inside(ctx);
  // front panel (bucket)
  const pg = ctx.createLinearGradient(-58, 0, 58, 0); pg.addColorStop(0, dk(mix(col, '#000000', 0.35), lt)); pg.addColorStop(0.5, dk(col, lt)); pg.addColorStop(1, dk(mix(col, '#ffffff', 0.25), lt));
  ctx.fillStyle = pg; ctx.beginPath(); ctx.moveTo(-58, 98); ctx.lineTo(58, 98); ctx.lineTo(50, 146); ctx.quadraticCurveTo(0, 156, -50, 146); ctx.closePath(); ctx.fill();
  ctx.fillStyle = dk('#fbf2e0', lt); ctx.fillRect(-58, 96, 116, 6);
  if (lt > 0.4) for (const s of [-46, 0, 46]) bulb(ctx, s, 124, 4, '#ffe9a0', lt);
  if (o.front) o.front(ctx);
  ctx.restore();
}
// the girl in the top cabin: o.neck 0..1 (0 = head on her shoulders, 1 = head hanging at the ground/booth)
function neckPath(o, t) {
  const [px, py] = rim(-Math.PI / 2), sx = px, sy = py + 84;      // where the neck leaves her collar
  const k = E.inOut(clamp(o.neck ?? 1));
  const to = o.headTo || WIN;
  const ex = lerp(sx + 10, to[0], k), ey = lerp(sy - 12, to[1], k);
  const sway = Math.sin(t * 1.3) * 26 * k;
  // over the front bar (lip at sy+18), then a long hanging curve
  return { pts: [[sx, sy], [sx + 6, sy + 22], [lerp(sx + 30, sx + 190, k) + sway, lerp(sy + 40, sy + 300, k)], [lerp(sx + 20, ex - 170, k) - sway * 0.6, lerp(sy + 30, ey - 200, k)], [ex, ey]], head: [ex, ey], k };
}
function strokePath(ctx, pts, w, col) {
  ctx.strokeStyle = col; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(...pts[0]); ctx.lineTo(...pts[1]);
  ctx.bezierCurveTo(...pts[2], ...pts[3], ...pts[4]); ctx.stroke();
}
function hangingHead(ctx, x, y, s, lt, t, o = {}) {
  // upside down: the crown at the bottom, hair streaming to the ground, the face (if shown) inverted above it
  ctx.save(); ctx.translate(x, y); ctx.scale(s, s);
  ctx.fillStyle = dk('#0c080a', lt);
  ctx.beginPath(); ctx.moveTo(-36, -10); ctx.bezierCurveTo(-48, 60, -40, 130, -30 + Math.sin(t * 2) * 6, 170); ctx.lineTo(30 + Math.sin(t * 2 + 1) * 6, 172); ctx.bezierCurveTo(42, 120, 48, 60, 36, -10); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.ellipse(0, 6, 38, 42, 0, 0, 7); ctx.fill();
  if (o.face) {      // pale inverted face, white eyes low, mouth high
    ctx.fillStyle = dk('#e8d6c2', lt); ctx.beginPath(); ctx.ellipse(0, -8, 30, 34, 0, 0, 7); ctx.fill();
    ctx.fillStyle = '#fbfbf6'; for (const sx of [-12, 12]) { ctx.beginPath(); ctx.ellipse(sx, 6, 7, 5, 0, 0, 7); ctx.fill(); }
    ctx.fillStyle = '#2a0a0a'; ctx.beginPath(); ctx.ellipse(0, -24, 10, 4, 0, 0, 7); ctx.fill();
  }
  ctx.restore();
}
function girl(ctx, t, lt, o = {}) {
  const [px, py] = rim(-Math.PI / 2);
  const np = neckPath(o, t);
  // her little body in the cabin: red frock, shoulders above the front bar
  const body = c => { c.fillStyle = dk('#f2c230', lt); c.beginPath(); c.moveTo(-32, 104); c.quadraticCurveTo(-32, 66, 0, 62); c.quadraticCurveTo(32, 66, 32, 104); c.closePath(); c.fill(); c.fillStyle = dk('#ffffff', lt); c.fillRect(-10, 78, 20, 5); };
  cabin(ctx, px, py, '#e8343a', lt, { inside: body, front: c => { for (const s of [-1, 1]) { c.fillStyle = dk('#e8d6c2', lt); c.beginPath(); c.ellipse(s * 20, 98, 7, 5, 0, 0, 7); c.fill(); } } });
  // the neck: dark edge + pale skin + a soft highlight, drawn over the cabin
  strokePath(ctx, np.pts, 28, dk('#2a1a18', lt));
  strokePath(ctx, np.pts, 19, dk('#ead8c4', Math.max(lt, 0.45)));
  ctx.save(); ctx.globalAlpha = 0.4; strokePath(ctx, np.pts.map(([x, y]) => [x - 4, y]), 6, '#fffaf0'); ctx.restore();
  if (np.k > 0.05) hangingHead(ctx, np.head[0], np.head[1], lerp(0.9, 1.7, np.k), Math.max(lt, 0.45), t, { face: o.face ?? true });
  else { ctx.fillStyle = dk('#0c080a', lt); ctx.beginPath(); ctx.ellipse(px, py + 60, 22, 24, 0, 0, 7); ctx.fill(); }
  return np;
}
function wheel(ctx, t, lt, o = {}) {
  const rot = o.rot || 0;
  // A-frame legs
  ctx.strokeStyle = dk('#8a2a22', lt); ctx.lineWidth = 26; ctx.lineCap = 'round';
  for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(CX, CY); ctx.lineTo(CX + s * 330, GY); ctx.stroke(); }
  ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(CX - 200, GY - 240); ctx.lineTo(CX + 200, GY - 240); ctx.stroke();
  // spokes with bulb chains
  for (let i = 0; i < 16; i++) {
    const a = rot + i * Math.PI / 8, [x, y] = rim(a, R - 12);
    ctx.strokeStyle = dk('#e0a030', lt); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(CX, CY); ctx.lineTo(x, y); ctx.stroke();
    for (let k = 1; k < 9; k++) { const [bx, by] = rim(a, (R - 12) * k / 9); bulb(ctx, bx, by, 5, k % 2 ? '#ffd860' : '#ff8a3a', lt); }
  }
  // rim: double ring + bulbs
  for (const [r, w, c] of [[R, 16, '#c8282a'], [R - 30, 8, '#e0a030']]) { ctx.strokeStyle = dk(c, lt); ctx.lineWidth = w; ctx.beginPath(); ctx.arc(CX, CY, r, 0, 7); ctx.stroke(); }
  for (let i = 0; i < 64; i++) { const [x, y] = rim(rot + i * Math.PI / 32, R + 2); bulb(ctx, x, y, 7, ['#fff0a0', '#ff6a5a', '#7ae0ff', '#ffd040'][i % 4], lt); }
  // hub
  ctx.fillStyle = dk('#f2c040', lt); ctx.beginPath(); ctx.arc(CX, CY, 46, 0, 7); ctx.fill(); ctx.fillStyle = dk('#c8282a', lt); ctx.beginPath(); ctx.arc(CX, CY, 24, 0, 7); ctx.fill();
  if (lt > 0.4) D.glow(ctx, CX, CY, 620, 'rgba(255,190,110,A)', 0.28 * lt);
  // cabins (the top one is hers unless o.girl === false && !o.youTop)
  const topFixed = o.topFixed;
  for (let i = 0; i < NC; i++) {
    let a = rot + i * Math.PI * 2 / NC - Math.PI / 2;
    const isTop = i === 0;
    if (isTop && (topFixed || o.girl !== false || o.youTop)) continue;
    const [x, y] = rim(a, R - 4);
    cabin(ctx, x, y, CABC[i], lt, { riders: o.empty ? 0 : (hash(i * 7.1) > 0.35 ? 1 + (i % 2) : 0), sway: Math.sin(t * 1.5 + i) * 0.05 });
  }
  if (o.youTop) {
    const [px, py] = rim(-Math.PI / 2);
    cabin(ctx, px, py, '#e8343a', lt, { inside: c => { c.fillStyle = dk('#22222a', lt); c.beginPath(); c.ellipse(0, 104, 26, 14, 0, 0, 7); c.fill(); c.fillStyle = dk('#3a2418', lt); c.beginPath(); c.ellipse(0, 80, 15, 17, 0, 0, 7); c.fill(); c.fillStyle = dk('#1a3a8a', lt); c.beginPath(); c.ellipse(0, 66, 17, 7, 0, Math.PI, 0); c.fill(); c.fillRect(2, 63, 22, 4); if (o.wave) { c.strokeStyle = dk('#22222a', lt); c.lineWidth = 7; c.lineCap = 'round'; c.beginPath(); c.moveTo(18, 96); c.lineTo(34, 70 + Math.sin(t * 7) * 6); c.stroke(); } } });
  }
  return null;
}

// ---------------------------------------------------------------- booth + you
function booth(ctx, t, lt, o = {}) {
  const { x0, x1, top } = BOOTH, w = x1 - x0;
  ctx.fillStyle = dk('#8a4a22', lt); ctx.fillRect(x0, top + 40, w, GY - top - 40);
  ctx.fillStyle = dk('#5a2a10', lt); for (let k = 1; k < 6; k++) ctx.fillRect(x0 + k * w / 6, top + 40, 3, GY - top - 40);
  for (let k = 0; k < 5; k++) { ctx.fillStyle = dk(k % 2 ? '#fbf2e0' : '#e8343a', lt); ctx.beginPath(); ctx.moveTo(x0 - 14 + k * (w + 28) / 5, top); ctx.lineTo(x0 - 14 + (k + 1) * (w + 28) / 5, top); ctx.lineTo(x0 - 14 + (k + 1) * (w + 28) / 5, top + 46); ctx.quadraticCurveTo(x0 - 14 + (k + 0.5) * (w + 28) / 5, top + 64, x0 - 14 + k * (w + 28) / 5, top + 46); ctx.closePath(); ctx.fill(); }
  // window (lit)
  ctx.fillStyle = dk('#ffe6a0', lt); ctx.fillRect(WIN[0] - 70, WIN[1] - 40, 140, 90);
  if (o.inside) o.inside(ctx);
  ctx.fillStyle = dk('#3a1a0a', lt); ctx.fillRect(WIN[0] - 80, WIN[1] + 50, 160, 12);
  // sign
  ctx.fillStyle = dk('#1a2a6a', lt); ctx.fillRect(x0 + 10, top - 70, w - 20, 60);
  ctx.fillStyle = dk('#ffd860', lt); ctx.font = '23px Serif4'; ctx.textAlign = 'center'; ctx.fillText('GIANT WHEEL · Rs 30', (x0 + x1) / 2, top - 30);
  // the brake lever
  ctx.strokeStyle = dk('#2a2a30', lt); ctx.lineWidth = 10; ctx.lineCap = 'round'; const la = o.lever ?? -0.3;
  ctx.beginPath(); ctx.moveTo(x0 - 30, GY - 10); ctx.lineTo(x0 - 30 + Math.sin(la) * 150, GY - 10 - Math.cos(la) * 150); ctx.stroke();
  ctx.fillStyle = dk('#e8343a', lt); ctx.beginPath(); ctx.arc(x0 - 30 + Math.sin(la) * 150, GY - 10 - Math.cos(la) * 150, 14, 0, 7); ctx.fill();
}
function op(ctx, x, y, h, lt, o = {}) {           // you: the wheel man, dark shirt + blue cap
  Wd.person(ctx, x, y, h, { col: dk('#24242c', Math.max(lt, 0.5)), rim: lt > 0.5 ? '#ffc27a' : '#86b4ff', rimSide: o.rimSide ?? 1, view: o.view || 'back', fear: o.fear || 0, look: o.look || 0, walk: o.walk ?? null, armL: o.armL ?? 0.1, armR: o.armR ?? -0.3, lean: o.lean });
  const u = h / 100; ctx.save(); ctx.translate(x, y);
  ctx.fillStyle = dk('#1a3a8a', Math.max(lt, 0.5)); ctx.beginPath(); ctx.ellipse(0, -96 * u, 6.8 * u, 4.2 * u, 0, Math.PI, 0); ctx.fill();
  ctx.fillRect(o.view === 'front' ? -2 * u : -9 * u, -97 * u, 11 * u, 1.8 * u);
  ctx.restore();
}
function littleGirl(ctx, x, y, h, lt, t, o = {}) {  // the girl after the twist: normal neck, red frock, your blue cap
  const u = h / 100; ctx.save(); ctx.translate(x, y);
  ctx.fillStyle = dk('#f2c230', lt); ctx.beginPath(); ctx.moveTo(-16 * u, -40 * u); ctx.lineTo(16 * u, -40 * u); ctx.lineTo(26 * u, 0); ctx.lineTo(-26 * u, 0); ctx.closePath(); ctx.fill();
  ctx.fillRect(-11 * u, -68 * u, 22 * u, 30 * u);
  ctx.fillStyle = dk('#e8d6c2', lt); ctx.fillRect(-3 * u, -76 * u, 6 * u, 9 * u);
  ctx.fillStyle = dk('#0c080a', lt); ctx.beginPath(); ctx.ellipse(0, -86 * u, 11 * u, 12 * u, 0, 0, 7); ctx.fill(); ctx.fillRect(-11 * u, -86 * u, 22 * u, 30 * u);
  ctx.fillStyle = dk('#e8d6c2', lt); ctx.beginPath(); ctx.ellipse(0, -84 * u, 8 * u, 9 * u, 0, 0, 7); ctx.fill();
  ctx.fillStyle = '#fbfbf6'; for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(s * 3.4 * u, -85 * u, 1.8 * u, 1.3 * u, 0, 0, 7); ctx.fill(); }
  ctx.fillStyle = dk('#1a3a8a', lt); ctx.beginPath(); ctx.ellipse(0, -94 * u, 12 * u, 7 * u, 0, Math.PI, 0); ctx.fill(); ctx.fillRect(-2 * u, -95 * u, 17 * u, 3 * u);
  if (o.ticket) { ctx.fillStyle = dk('#ff8ab0', lt); ctx.save(); ctx.translate(20 * u, -52 * u); ctx.rotate(-0.3 + Math.sin(t * 3) * 0.1); ctx.fillRect(0, -4 * u, 14 * u, 8 * u); ctx.restore(); }
  ctx.restore();
}
function crowd(ctx, t, lt, o = {}) {
  const n = o.n ?? 18, leave = o.leave || 0;
  for (let i = 0; i < n; i++) {
    const s = hash(i * 3.7), x = -60 + (i / (n - 1)) * 1200 + (s - 0.5) * 60 + (i % 2 ? 1 : -1) * leave * 900, y = 1720 + (i % 3) * 45, h = 290 + s * 90;
    Wd.person(ctx, x, y, h, { col: dk(['#2a1418', '#1a1a2a', '#3a1a10'][i % 3], Math.max(lt, 0.4)), rim: lt > 0.5 ? '#ffc27a' : '#86b4ff', rimSide: x < CX ? 1 : -1, view: 'back', walk: leave > 0 ? t * 5 + i : null, armL: 0.12, armR: o.wave && i % 3 === 0 ? -2.6 + Math.sin(t * 6 + i) * 0.2 : -0.12 });
  }
}

// ---------------------------------------------------------------- the whole mela, wide
function mela(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  backdrop(ctx, t, lt);
  bunting(ctx, t, lt, -300, 120, CX - 20, CY - R - 40, 120, 9, 0);
  bunting(ctx, t, lt, CX + 20, CY - R - 40, 1380, 160, 120, 9, 2);
  wheel(ctx, t, lt, o);
  booth(ctx, t, lt, { lever: o.lever, inside: o.girlBooth ? c => littleGirl(c, WIN[0], WIN[1] + 52, 120, lt, t, { ticket: true }) : null });
  if (o.you) { const y = o.you; op(ctx, y.x ?? 640, y.y ?? GY + 4, y.h ?? 190, lt, y); }
  let np = null;
  if (o.girl !== false && !o.youTop) np = girl(ctx, t, lt, o);
  if (o.coil) coil(ctx, t, lt, o);
  if (o.crowd !== false) crowd(ctx, t, lt, o.crowd || {});
  if (lt < 0.9) { ctx.save(); ctx.globalCompositeOperation = 'lighter'; D.glow(ctx, 230, 210, 1400, 'rgba(60,110,220,A)', 0.12 * (1 - lt)); ctx.restore(); }
  dust(ctx, t, 0, 300, 1080, 1300, 26, lt > 0.5 ? '#ffe2a8' : '#9cc4ff', 0.2, 7);
  return np;
}
// lights out: the wheel turns by itself, her neck wound around the rim (k 0..1), its end lifting you (o.lift 0..1)
function coil(ctx, t, lt, o) {
  const k = clamp(o.coil), turns = 1.3 * k, pts = [];
  const [px, py] = rim(-Math.PI / 2);
  pts.push([px, py + 84]);
  const a0 = -Math.PI / 2 + 0.25, n = 80;
  for (let i = 0; i <= n; i++) { const a = a0 + (i / n) * turns * Math.PI * 2 + (o.rot || 0) * 0.3, r = R + 34 + Math.sin(i * 0.9 + t * 3) * 16; pts.push([CX + Math.cos(a) * r, CY + Math.sin(a) * r]); }
  const lift = E.inOut(clamp(o.lift || 0)), [ex, ey] = pts[pts.length - 1];
  const yx = lerp(BOOTH.x0 - 60, CX + 40, lift), yy = lerp(GY, CY - R + 120, lift);
  if (o.lift !== undefined) pts.push([lerp(ex, yx + 30, 0.5), lerp(ey, yy - 120, 0.5)], [yx + 10, yy - 170]);
  const line = (w, c) => { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(...p) : ctx.moveTo(...p))); ctx.stroke(); };
  line(34, '#0c0a12'); line(24, mix('#ead8c4', '#7a9ac8', 0.45)); ctx.save(); ctx.globalAlpha = 0.35; ctx.translate(-4, -3); line(6, '#e8f0ff'); ctx.restore();
  if (o.lift !== undefined) { op(ctx, yx, yy, 180, 0.6, { view: 'front', fear: 1, armL: -2.4, armR: 2.4 }); hangingHead(ctx, yx + 10, yy - 200, 0.9, 0.6, t, { face: true }); }
}

// ---------------------------------------------------------------- close-ups
// low angle on the top cabin: her small body, no head, the neck bending over the bar and down out of frame. o.you: you seated
function topClose(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  backdrop(ctx, t, lt);
  ctx.save(); ctx.translate(540, 700); ctx.scale(3.2, 3.2); ctx.translate(-CX, -(CY - R));
  ctx.strokeStyle = dk('#c8282a', lt); ctx.lineWidth = 16; ctx.beginPath(); ctx.arc(CX, CY, R, Math.PI * 1.2, Math.PI * 1.8); ctx.stroke();
  for (let i = 0; i < 20; i++) { const [x, y] = rim(Math.PI * 1.2 + i * Math.PI * 0.6 / 19, R + 2); bulb(ctx, x, y, 7, ['#fff0a0', '#ff6a5a', '#7ae0ff', '#ffd040'][i % 4], lt); }
  ctx.restore();
  // big cabin, screen space
  ctx.save(); ctx.translate(540, 520); ctx.scale(4.6, 4.6);
  const sw = Math.sin(t * 1.4) * 0.03;
  cabin(ctx, 0, 0, '#e8343a', lt, { sway: sw, inside: c => {
    if (o.you) { c.fillStyle = dk('#22222a', lt); c.beginPath(); c.moveTo(-30, 104); c.quadraticCurveTo(-28, 74, 0, 70); c.quadraticCurveTo(28, 74, 30, 104); c.fill(); c.fillStyle = dk('#7a4a30', lt); c.beginPath(); c.ellipse(0, 52, 14, 17, 0, 0, 7); c.fill(); c.fillStyle = '#fbfbf6'; for (const s of [-5, 5]) { c.beginPath(); c.ellipse(s, 50, 3, o.fear ? 2.6 : 1.6, 0, 0, 7); c.fill(); } c.fillStyle = dk('#1a3a8a', lt); c.beginPath(); c.ellipse(0, 38, 15, 7, 0, Math.PI, 0); c.fill(); c.fillRect(-2, 36, 20, 3); c.fillStyle = '#2a0a0a'; c.beginPath(); c.ellipse(0, 62, 4, o.fear ? 4 : 1.5, 0, 0, 7); c.fill(); }
    else { c.fillStyle = dk('#f2c230', lt); c.beginPath(); c.moveTo(-34, 104); c.quadraticCurveTo(-34, 64, 0, 60); c.quadraticCurveTo(34, 64, 34, 104); c.fill(); c.fillStyle = dk('#ffffff', lt); c.beginPath(); c.ellipse(0, 63, 13, 5, 0, 0, 7); c.fill(); for (const s of [-1, 1]) { c.fillStyle = dk('#e8d6c2', lt); c.beginPath(); c.moveTo(s * 30, 70); c.quadraticCurveTo(s * 34, 90, s * 18, 98); c.lineTo(s * 13, 95); c.quadraticCurveTo(s * 26, 88, s * 24, 72); c.fill(); } }
  }, front: c => {
    if (o.you) { for (const s of [-1, 1]) { c.fillStyle = dk('#7a4a30', lt); c.beginPath(); c.ellipse(s * 22, 98, 6, 5, 0, 0, 7); c.fill(); } return; }
    for (const s of [-1, 1]) { c.fillStyle = dk('#e8d6c2', lt); c.beginPath(); c.ellipse(s * 18, 98, 5, 4, 0, 0, 7); c.fill(); }
    const pts = [[0, 60], [4, 92], [16, 120], [40, 170], [50, 400]];
    c.strokeStyle = dk('#2a1a18', lt); c.lineWidth = 13; c.lineCap = 'round'; c.beginPath(); c.moveTo(...pts[0]); c.lineTo(...pts[1]); c.bezierCurveTo(...pts[2], ...pts[3], ...pts[4]); c.stroke();
    c.strokeStyle = dk('#ead8c4', Math.max(lt, 0.45)); c.lineWidth = 9; c.stroke();
    c.globalAlpha = 0.4; c.strokeStyle = '#fffaf0'; c.lineWidth = 2; c.stroke(); c.globalAlpha = 1;
  } });
  ctx.restore();
}
// her upside-down head at the booth window: hair streaming down, the inverted face, a ticket in her teeth; your hand taking it
function headClose(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, dk('#c8507a', lt)); bg.addColorStop(1, dk('#ff9a52', lt));
  ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  for (let i = 0; i < 22; i++) { const x = hash(i * 1.3) * 1080, y = hash(i * 2.9) * 1300; D.glow(ctx, x, y, 60 + hash(i) * 50, 'rgba(255,210,120,A)', 0.5 * lt); }
  // the booth window frame + counter
  ctx.fillStyle = dk('#5a2a10', lt); ctx.fillRect(-100, 1380, 1280, 700); ctx.fillStyle = dk('#8a4a22', lt); ctx.fillRect(-100, 1360, 1280, 40);
  ctx.fillStyle = dk('#5a2a10', lt); ctx.fillRect(-100, -100, 110, 1500); ctx.fillRect(1070, -100, 110, 1500);
  // ticket roll on the counter
  ctx.fillStyle = dk('#ff8ab0', lt); ctx.beginPath(); ctx.ellipse(200, 1330, 80, 50, 0, 0, 7); ctx.fill(); ctx.fillStyle = dk('#c84a7a', lt); ctx.beginPath(); ctx.ellipse(200, 1330, 24, 16, 0, 0, 7); ctx.fill();
  // the neck coming down from above, then the inverted head
  const sw = Math.sin(t * 1.3) * 20, hx = 560 + sw, hy = lerp(-400, 760, E.out(clamp(o.drop ?? 1)));
  ctx.strokeStyle = dk('#2a1a18', lt); ctx.lineWidth = 120; ctx.lineCap = 'butt'; ctx.beginPath(); ctx.moveTo(540, -200); ctx.quadraticCurveTo(600, hy - 500, hx, hy - 250); ctx.stroke();
  ctx.strokeStyle = dk('#ead8c4', lt); ctx.lineWidth = 96; ctx.stroke();
  ctx.globalAlpha = 0.3; ctx.strokeStyle = '#fffaf0'; ctx.lineWidth = 14; ctx.beginPath(); ctx.moveTo(520, -200); ctx.quadraticCurveTo(580, hy - 500, hx - 22, hy - 250); ctx.stroke(); ctx.globalAlpha = 1;
  ctx.save(); ctx.translate(hx, hy);
  // hair: falling below the face down to the counter
  ctx.fillStyle = '#0a0608';
  ctx.beginPath(); ctx.moveTo(-190, -120); ctx.bezierCurveTo(-240, 200, -200, 420, -150 + Math.sin(t * 1.7) * 14, 600); ctx.lineTo(160 + Math.sin(t * 1.7 + 1) * 14, 610); ctx.bezierCurveTo(210, 420, 240, 200, 190, -120); ctx.closePath(); ctx.fill();
  // face, upside down (chin up top)
  const fg = ctx.createLinearGradient(-170, 0, 170, 0); fg.addColorStop(0, dk('#b8a28e', lt)); fg.addColorStop(0.6, dk('#ead8c4', lt)); fg.addColorStop(1, dk('#f6eadc', lt));
  ctx.fillStyle = fg; ctx.beginPath(); ctx.ellipse(0, 0, 160, 190, 0, 0, 7); ctx.fill();
  ctx.fillStyle = '#0a0608'; ctx.beginPath(); ctx.ellipse(0, 150, 175, 80, 0, 0, Math.PI); ctx.fill();          // hairline (at the bottom: inverted)
  // eyes (below the nose because she is upside down): white, no iris
  for (const s of [-1, 1]) { ctx.fillStyle = '#3a2418'; ctx.beginPath(); ctx.ellipse(s * 62, 52, 46, 26, 0, 0, 7); ctx.fill(); ctx.fillStyle = '#fbfbf2'; ctx.beginPath(); ctx.ellipse(s * 62, 52, 36, 18 * (o.blink ? 0.1 : 1), 0, 0, 7); ctx.fill(); }
  ctx.strokeStyle = 'rgba(60,30,20,0.6)'; ctx.lineWidth = 7; ctx.beginPath(); ctx.moveTo(-10, -10); ctx.quadraticCurveTo(-26, -40, 6, -50); ctx.stroke();
  // mouth near the top, a pink ticket clenched in it
  ctx.fillStyle = '#2a0808'; ctx.beginPath(); ctx.ellipse(0, -110, 52, 16, 0, 0, 7); ctx.fill();
  ctx.fillStyle = '#f4efe4'; ctx.fillRect(-40, -116, 80, 6);
  const tk = clamp(o.ticket ?? 0), take = E.inOut(clamp(o.take || 0));
  if (tk > 0) {
    ctx.save(); ctx.translate(lerp(0, 260, take), lerp(-120, -60, take)); ctx.rotate(-0.12 + take * 0.3);
    ctx.globalAlpha = tk; ctx.fillStyle = dk('#ff8ab0', lt); ctx.fillRect(-20, -60, 230, 110); ctx.fillStyle = dk('#a01a4a', lt); ctx.font = '30px Serif4'; ctx.textAlign = 'left'; ctx.fillText('GIANT WHEEL', -4, -18); ctx.font = '26px Serif4i'; ctx.fillText('one round · Rs 30', -4, 22);
    ctx.setLineDash([6, 6]); ctx.strokeStyle = dk('#a01a4a', lt); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(150, -60); ctx.lineTo(150, 50); ctx.stroke(); ctx.setLineDash([]);
    ctx.restore();
  }
  ctx.restore();
  if (o.hand !== undefined) {       // your hand from the right
    const k = E.inOut(clamp(o.hand)), x = lerp(1300, hx + 330, k), y = hy - 90 + take * 40;
    ctx.fillStyle = '#24242c'; ctx.beginPath(); ctx.moveTo(1400, y + 140); ctx.lineTo(x + 90, y + 50); ctx.lineTo(x + 110, y - 40); ctx.lineTo(1400, y - 10); ctx.closePath(); ctx.fill();
    ctx.fillStyle = dk('#9a6a48', lt); ctx.beginPath(); ctx.ellipse(x + 40, y, 80, 48, -0.2, 0, 7); ctx.fill();
    for (let f = 0; f < 3; f++) { ctx.beginPath(); ctx.ellipse(x - 30, y - 28 + f * 22, 46, 12, -0.15, 0, 7); ctx.fill(); }
    ctx.beginPath(); ctx.ellipse(x - 10, y - 48, 36, 12, -0.6, 0, 7); ctx.fill();
  }
}
// the rules: a cardboard sign taped inside the booth
function note(ctx, t, o = {}) {
  ctx.save(); ctx.translate(560, 930); ctx.rotate(-0.06);
  ctx.fillStyle = 'rgba(0,0,0,0.5)'; ctx.fillRect(-350, -220, 720, 470);
  const pg = ctx.createLinearGradient(-360, 0, 360, 0); pg.addColorStop(0, '#e8c890'); pg.addColorStop(0.7, '#d4ac70'); pg.addColorStop(1, '#7a5a30');
  ctx.fillStyle = pg; ctx.beginPath(); ctx.moveTo(-360, -240); ctx.lineTo(350, -228); ctx.lineTo(360, 220); ctx.lineTo(-350, 236); ctx.closePath(); ctx.fill();
  ctx.fillStyle = 'rgba(240,240,230,0.6)'; ctx.fillRect(-60, -262, 120, 40);
  ctx.fillStyle = '#2a1608'; ctx.font = '54px Serif4i'; ctx.textAlign = 'left';
  const a1 = clamp((t - (o.l1 || 0)) / 0.25), a2 = clamp((t - (o.l2 || 0)) / 0.25);
  ctx.globalAlpha = 0.25 + 0.75 * a1; ctx.fillText('1. One ticket,', -310, -95); ctx.fillText('    one round.', -310, -32);
  ctx.globalAlpha = 0.25 + 0.75 * a2; ctx.fillStyle = '#8a1010'; ctx.fillText('2. Never take a ticket', -310, 50); ctx.fillText('    from the top cabin.', -310, 112);
  ctx.globalAlpha = 0.8; ctx.font = '36px Serif4i'; ctx.fillStyle = '#5a3a18'; ctx.fillText('— the old wheel man', -60, 190);
  ctx.globalAlpha = 1; ctx.restore();
  const sh = ctx.createLinearGradient(700, 0, 1000, 0); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = sh; ctx.fillRect(0, 0, 1080, 1920);
}
// rule one in action: hands hold out pink tickets, your hand tears each one (k = tear count)
function tickets(ctx, t, o = {}) {
  ctx.save(); ctx.translate(540, 960); ctx.scale(1.7, 1.7); ctx.translate(-480, -900);
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, '#d8607a'); bg.addColorStop(1, '#ffb066');
  ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  for (let i = 0; i < 18; i++) D.glow(ctx, hash(i * 4.1) * 1080, hash(i * 7.3) * 900, 70, 'rgba(255,220,140,A)', 0.55);
  ctx.fillStyle = '#5a2a10'; ctx.fillRect(-100, 1240, 1280, 900); ctx.fillStyle = '#8a4a22'; ctx.fillRect(-100, 1220, 1280, 40);
  const ph = (t * 0.9) % 1, n = Math.floor(t * 0.9);
  // a stranger's hand from the left holds out a ticket
  const hx = lerp(-200, 380, E.out(clamp(ph / 0.35))), hy = 900 + (n % 3) * 30;
  ctx.fillStyle = ['#3a1a28', '#1a2a4a', '#4a2a10'][n % 3]; ctx.beginPath(); ctx.moveTo(-200, hy + 120); ctx.lineTo(hx - 60, hy + 40); ctx.lineTo(hx - 60, hy - 40); ctx.lineTo(-200, hy - 20); ctx.fill();
  ctx.fillStyle = '#8a5a3a'; ctx.beginPath(); ctx.ellipse(hx, hy, 70, 42, 0.1, 0, 7); ctx.fill();
  const torn = ph > 0.55;
  ctx.fillStyle = '#ff8ab0'; ctx.fillRect(hx + 20, hy - 60, torn ? 120 : 230, 100);
  if (!torn) { ctx.fillStyle = '#a01a4a'; ctx.font = '28px Serif4'; ctx.textAlign = 'left'; ctx.fillText('GIANT WHEEL', hx + 34, hy - 18); }
  // your hand from the right tears the stub
  const yx = lerp(1250, hx + 200, E.inOut(clamp((ph - 0.25) / 0.3))) + (torn ? (ph - 0.55) * 500 : 0), yy = hy - 20 - (torn ? (ph - 0.55) * 200 : 0);
  if (torn) { ctx.save(); ctx.translate(yx - 70, yy - 10); ctx.rotate(0.3); ctx.fillStyle = '#ff8ab0'; ctx.fillRect(-55, -50, 110, 100); ctx.restore(); }
  ctx.fillStyle = '#24242c'; ctx.beginPath(); ctx.moveTo(1300, yy + 140); ctx.lineTo(yx + 60, yy + 50); ctx.lineTo(yx + 60, yy - 50); ctx.lineTo(1300, yy - 10); ctx.fill();
  ctx.fillStyle = '#9a6a48'; ctx.beginPath(); ctx.ellipse(yx, yy, 72, 44, -0.1, 0, 7); ctx.fill();
  ctx.beginPath(); ctx.ellipse(yx - 70, yy - 20, 40, 13, -0.2, 0, 7); ctx.fill();
  ctx.restore();
}
module.exports = { mela, wheel, booth, op, girl, littleGirl, crowd, topClose, headClose, note, tickets, neckPath, hangingHead, rim, CX, CY, R, GY, WIN, BOOTH, dk };
