// NIGHT SHIFT S2 Ep 5 — the sleeper coach, return journey (no-voice episode). Palette: warm bulb light on mustard-cream
// walls, saturated blue rexine berths, saffron / red-check / maroon blankets, caged ceiling fans; lights-out = the blue
// night lamp. World: one-point perspective down the aisle. P(x, y, z): x metres right of the aisle centre line, y metres
// DOWN from eye height (floor +1.5, ceiling -1.15), z metres ahead. Left = bays of 3-tier berths, right = side berths.
const D = require('./draw');
const L = require('./look4');
const Wd = require('./sets_wedding');
const { clamp, lerp, E, hash } = D;
const { mix, rgba, dust } = L;

const F = 1500, VPY = 820, FL = 1.5, CE = -1.15, LW = -1.45, AL = -0.15, AR = 0.65, RW = 1.35;
const P = (x, y, z) => [540 + (x * F) / z, VPY + (y * F) / z];
const S = z => F / z;
const NIGHT = '#0b1a30';
const Y_LO = 1.05, Y_MID = 0.3, Y_UP = -0.45;              // 3-tier heights (0.45 / 1.2 / 1.95 m)
const SIDE_LO = 1.05, SIDE_UP = -0.45;
const BAYS = [1.3, 3.2, 5.1, 7.0, 8.9, 10.8, 12.7, 14.6];
const MZ = 2.75;                                              // depth of berth 72 (side upper, right)
const BLK = ['#e8601e', '#c8243a', '#f0a530', '#7a1a3a', '#e9e2d0', '#d44a7a'];
function quad(ctx, a, b, c, d, col) { ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...b); ctx.lineTo(...c); ctx.lineTo(...d); ctx.closePath(); ctx.fill(); }
const dk = (c, lt) => (lt >= 1 ? c : mix(c, NIGHT, (1 - lt) * 0.88));
function limb(ctx, pts, w0, w1, col) {
  ctx.strokeStyle = col; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  for (let i = 0; i < pts.length - 1; i++) { ctx.lineWidth = lerp(w0, w1, i / Math.max(1, pts.length - 2)); ctx.beginPath(); ctx.moveTo(...pts[i]); ctx.lineTo(...pts[i + 1]); ctx.stroke(); }
}

// ---------------------------------------------------------------- the legs from berth 72
// o.up 0..1 slides them up into the berth, o.tap toe-tap phase, o.you: black TTE trousers + shoes (the twist)
function legs(ctx, t, o = {}) {
  const lt = o.light ?? 1, z = o.z ?? MZ, u = S(z), up = E.inOut(clamp(o.up || 0));
  const sway = Math.sin(t * 1.9) * 0.012 * (o.sway ?? 1);
  const yTop = SIDE_UP + 0.06, yFoot = lerp(FL - 0.02, yTop + 0.05, up);
  const skin = dk('#cdbfae', lt), skinD = dk('#8a7c70', lt);
  const pj = o.you ? dk('#17161c', lt) : dk('#d9d0bc', lt), pjS = o.you ? dk('#2a2932', lt) : dk('#5a6a9a', lt);
  for (const [dx, ph] of [[-0.075, 0], [0.075, 1.3]]) {
    const x = (o.x ?? 0.5) + dx + sway, [hx, hy] = P(x, yTop, z), [fx, fy] = P(x + sway * 2, yFoot, z);
    if (fy - hy < 4) continue;
    const kneeK = 0.52, kx = lerp(hx, fx, kneeK) + u * 0.035 * (dx > 0 ? 1 : -1), ky = lerp(hy, fy, kneeK);
    const cuff = o.you ? 0.97 : 0.5;                                   // pyjama ends at mid-shin; trousers to the shoe
    const cx = lerp(kx, fx, (cuff - kneeK) / (1 - kneeK)), cy = lerp(ky, fy, (cuff - kneeK) / (1 - kneeK));
    // trouser leg
    ctx.strokeStyle = pj; ctx.lineCap = 'round'; ctx.lineWidth = u * (o.you ? 0.12 : 0.115);
    ctx.beginPath(); ctx.moveTo(hx, hy); ctx.lineTo(kx, ky); ctx.lineTo(cx, cy); ctx.stroke();
    if (!o.you) { ctx.strokeStyle = rgba('#3a4a7a', 0.55 * (0.4 + 0.6 * lt)); ctx.lineWidth = u * 0.018; for (const s of [-0.035, 0.035]) { ctx.beginPath(); ctx.moveTo(hx + s * u, hy); ctx.lineTo(kx + s * u, ky); ctx.lineTo(cx + s * u, cy); ctx.stroke(); } }
    ctx.strokeStyle = rgba('#ffffff', 0.18 * lt); ctx.lineWidth = u * 0.02; ctx.beginPath(); ctx.moveTo(hx - u * 0.05, hy); ctx.lineTo(kx - u * 0.05, ky); ctx.stroke();
    // bare shin + bony ankle (or the shoe)
    const tap = o.tap ? Math.max(0, Math.sin(t * 6.2 + ph * 2)) * (o.tap) : 0;
    if (!o.you) { limb(ctx, [[cx, cy], [kx + (fx - kx) * 0.3, ky + (fy - ky) * 0.3], [fx, fy - u * 0.06]], u * 0.075, u * 0.05, skin); ctx.strokeStyle = rgba('#fff4e0', 0.35 * lt); ctx.lineWidth = u * 0.012; ctx.beginPath(); ctx.moveTo(cx - u * 0.025, cy); ctx.lineTo(fx - u * 0.02, fy - u * 0.1); ctx.stroke(); ctx.fillStyle = skinD; ctx.beginPath(); ctx.arc(fx + u * 0.03, fy - u * 0.08, u * 0.028, 0, 7); ctx.fill(); }
    if (up < 0.97) {
      ctx.save(); ctx.translate(fx, fy); ctx.rotate(-tap * 0.25 * (dx > 0 ? 1 : -1));
      if (o.you) { ctx.fillStyle = dk('#0a0a0c', lt); ctx.beginPath(); ctx.ellipse(0, -u * 0.03, u * 0.085, u * 0.05, 0, 0, 7); ctx.fill(); ctx.fillStyle = rgba('#ffffff', 0.4 * lt); ctx.beginPath(); ctx.ellipse(-u * 0.03, -u * 0.05, u * 0.03, u * 0.012, 0, 0, 7); ctx.fill(); }
      else {
        ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, -u * 0.025, u * 0.075, u * 0.045, 0, 0, 7); ctx.fill();
        for (let k = -2; k <= 2; k++) { ctx.fillStyle = skinD; ctx.beginPath(); ctx.ellipse(k * u * 0.028, u * 0.005 - tap * u * 0.02, u * 0.014, u * 0.02, 0, 0, 7); ctx.fill(); }
      }
      ctx.restore();
    }
  }
  // shadow pool on the floor
  if (up < 0.9) { const [sx, sy] = P(o.x ?? 0.5, FL, z); ctx.fillStyle = `rgba(0,0,0,${0.3 * (1 - up)})`; ctx.beginPath(); ctx.ellipse(sx, sy + 4, u * 0.28, u * 0.05, 0, 0, 7); ctx.fill(); }
}

// ---------------------------------------------------------------- HIM standing: taller than the coach, bent under the roof
// feet at world (x, FL, z); o.coat: wears your black TTE coat; o.walk phase; o.chart: holds the chart; o.turn head toward camera
function tall(ctx, t, o = {}) {
  const lt = o.light ?? 1, z = o.z ?? 4, u = S(z), x = o.x ?? 0.25;
  const [fx, fy] = P(x, FL, z), [, cyl] = P(x, CE, z);
  const hip = fy - u * 1.95, sh = cyl + u * 0.16, wk = o.walk === undefined ? 0 : Math.sin(o.walk);
  const skin = dk('#d6c8b6', lt), vest = o.coat ? dk('#141318', lt) : dk('#e9e3d4', lt), pj = dk('#d9d0bc', lt);
  const rim = rgba(lt > 0.5 ? '#ffd08a' : '#7fb0ff', 0.6);
  ctx.save(); ctx.translate(fx, 0);
  // legs
  for (const s of [-1, 1]) {
    limb(ctx, [[s * u * 0.08, hip], [s * u * 0.11 + wk * s * u * 0.06, lerp(hip, fy, 0.5)], [s * u * 0.09 + wk * s * u * 0.1, fy - u * 0.05]], u * 0.13, u * 0.09, pj);
    ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(s * u * 0.09 + wk * s * u * 0.1, fy - u * 0.02, u * 0.08, u * 0.04, 0, 0, 7); ctx.fill();
  }
  // torso crushed under the roof: hip -> shoulders hunched against the ceiling
  ctx.fillStyle = vest; ctx.beginPath();
  ctx.moveTo(-u * 0.17, hip + u * 0.05); ctx.quadraticCurveTo(-u * 0.26, lerp(hip, sh, 0.5), -u * 0.3, sh);
  ctx.quadraticCurveTo(0, sh - u * 0.1, u * 0.3, sh); ctx.quadraticCurveTo(u * 0.26, lerp(hip, sh, 0.5), u * 0.17, hip + u * 0.05); ctx.closePath(); ctx.fill();
  if (o.coat) { ctx.fillStyle = dk('#f2efe6', lt); ctx.beginPath(); ctx.moveTo(-u * 0.05, sh); ctx.lineTo(0, sh + u * 0.25); ctx.lineTo(u * 0.05, sh); ctx.fill(); ctx.fillStyle = dk('#e3b64a', lt); ctx.fillRect(u * 0.1, sh + u * 0.12, u * 0.07, u * 0.04); }
  ctx.strokeStyle = rim; ctx.lineWidth = Math.max(1.5, u * 0.012); ctx.beginPath(); ctx.moveTo(u * 0.3, sh); ctx.quadraticCurveTo(u * 0.26, lerp(hip, sh, 0.5), u * 0.17, hip); ctx.stroke();
  // arms hanging past the knees
  for (const s of [-1, 1]) {
    const ex = s * u * 0.36, hx2 = s * u * 0.3 + (o.chart && s > 0 ? -u * 0.2 : 0), hy2 = o.chart && s > 0 ? hip + u * 0.1 : lerp(hip, fy, 0.45);
    limb(ctx, [[s * u * 0.28, sh + u * 0.03], [ex, lerp(sh, hip, 0.55)], [hx2, hy2]], u * 0.08, u * 0.055, o.coat ? vest : skin);
    ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(hx2, hy2 + u * 0.06, u * 0.045, u * 0.08, 0, 0, 7); ctx.fill();
    if (o.chart && s > 0) { ctx.fillStyle = dk('#8a5a2a', lt); ctx.fillRect(hx2 - u * 0.14, hy2 - u * 0.05, u * 0.24, u * 0.32); ctx.fillStyle = dk('#f4efe2', lt); ctx.fillRect(hx2 - u * 0.12, hy2 - u * 0.02, u * 0.2, u * 0.27); }
  }
  // neck snapped sideways: the head lies beside the shoulder, pressed against the ceiling, face to the camera
  const hs = o.side ?? -1, hxh = hs * u * 0.42, hyh = sh + u * 0.04;
  ctx.save(); ctx.translate(hxh, hyh); ctx.rotate(hs * (1.35 - 0.2 * (o.turn || 0)));
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, 0, u * 0.11, u * 0.14, 0, 0, 7); ctx.fill();
  ctx.fillStyle = dk('#0e0c0c', lt); ctx.beginPath(); ctx.ellipse(0, -u * 0.06, u * 0.115, u * 0.09, 0, Math.PI, 0); ctx.fill();
  for (const s of [-1, 1]) { ctx.fillStyle = '#05050a'; ctx.beginPath(); ctx.ellipse(s * u * 0.04, u * 0.01, u * 0.022, u * 0.012, 0, 0, 7); ctx.fill(); ctx.fillStyle = rgba('#fff8ea', 0.95); ctx.beginPath(); ctx.arc(s * u * 0.04, u * 0.008, Math.max(1, u * 0.006), 0, 7); ctx.fill(); }
  ctx.restore();
  ctx.restore();
}

// you: the TTE (black coat, white shirt, the chart on a clipboard)
function tte(ctx, x, y, h, o = {}) {
  Wd.person(ctx, x, y, h, { col: '#121016', rim: o.rim || '#ffc27a', rimSide: o.rimSide ?? 1, view: o.view || 'back', fear: o.fear || 0, look: o.look || 0, walk: o.walk ?? null, armL: o.armL ?? 0.1, armR: o.armR ?? -0.5, lean: o.lean });
  const u = h / 100; ctx.save(); ctx.translate(x, y);
  if (o.view === 'front') { ctx.fillStyle = '#f2efe6'; ctx.beginPath(); ctx.moveTo(-3 * u, -80 * u); ctx.lineTo(0, -66 * u); ctx.lineTo(3 * u, -80 * u); ctx.fill(); ctx.fillStyle = '#e3b64a'; ctx.fillRect(4 * u, -72 * u, 4 * u, 2 * u); }
  if (o.chart !== false) { ctx.fillStyle = '#8a5a2a'; ctx.fillRect(10 * u, -62 * u, 10 * u, 13 * u); ctx.fillStyle = '#f4efe2'; ctx.fillRect(11 * u, -61 * u, 8 * u, 11 * u); }
  ctx.restore();
}

// ---------------------------------------------------------------- the coach
function coach(ctx, t, o = {}) {
  const lt = o.light ?? 1, rock = Math.sin(t * 1.9) * 0.004;
  ctx.save(); ctx.translate(540, VPY); ctx.rotate(rock); ctx.translate(-540, -VPY);
  ctx.fillStyle = dk('#3a2a1c', lt); ctx.fillRect(-800, -800, 2680, 3520);
  const ZMAX = 16.5;
  // end wall + door window at the far end
  quad(ctx, P(LW, CE, ZMAX), P(RW, CE, ZMAX), P(RW, FL, ZMAX), P(LW, FL, ZMAX), dk('#e8b860', lt));
  const d0 = P(0.0, -0.5, ZMAX), d1 = P(0.5, FL, ZMAX); ctx.fillStyle = dk('#6a4a30', lt); ctx.fillRect(d0[0], d0[1], d1[0] - d0[0], d1[1] - d0[1]);
  // ceiling + floor
  quad(ctx, P(LW, CE, 0.6), P(RW, CE, 0.6), P(RW, CE, ZMAX), P(LW, CE, ZMAX), dk('#fbe4b4', lt));
  const fg = ctx.createLinearGradient(0, VPY, 0, 1920); fg.addColorStop(0, dk('#8a6a48', lt)); fg.addColorStop(1, dk('#5a4030', lt));
  quad(ctx, P(LW, FL, 0.6), P(RW, FL, 0.6), P(RW, FL, ZMAX), P(LW, FL, ZMAX), fg);
  // floor plates
  ctx.strokeStyle = rgba('#000000', 0.18); for (let z = 1; z < ZMAX; z += 0.8) { ctx.lineWidth = Math.max(1, 5 / z); ctx.beginPath(); ctx.moveTo(...P(AL, FL, z)); ctx.lineTo(...P(AR, FL, z)); ctx.stroke(); }
  // right wall (window side) with side berths
  for (let i = BAYS.length - 1; i >= 0; i--) {
    const za = BAYS[i] - 0.65, zb = BAYS[i] + 1.25;
    quad(ctx, P(RW, CE, za), P(RW, CE, zb), P(RW, FL, zb), P(RW, FL, za), dk('#f0c262', lt));
    // window between the berths: night outside, bars, a passing light
    const pass = Math.exp(-Math.pow(((t * 0.45 + i * 0.37) % 1 - 0.5) / 0.08, 2));
    quad(ctx, P(RW, -0.25, za + 0.3), P(RW, -0.25, zb - 0.3), P(RW, 0.55, zb - 0.3), P(RW, 0.55, za + 0.3), dk(mix('#1a2a5a', '#ffb060', pass * 0.6), Math.max(lt, 0.5)));
    ctx.strokeStyle = dk('#9aa0a8', lt); ctx.lineWidth = Math.max(1, 14 / BAYS[i]);
    for (let k = 1; k < 6; k++) { const zz = lerp(za + 0.3, zb - 0.3, k / 6); ctx.beginPath(); ctx.moveTo(...P(RW, -0.25, zz)); ctx.lineTo(...P(RW, 0.55, zz)); ctx.stroke(); }
    // side lower berth (top visible) + side upper berth (underside visible)
    for (const [Y, top] of [[SIDE_LO, true], [SIDE_UP, false]]) {
      const th = 0.09;
      if (top) quad(ctx, P(AR, Y, za), P(RW, Y, za), P(RW, Y, zb), P(AR, Y, zb), dk('#2f62d8', lt));
      else quad(ctx, P(AR, Y + th, za), P(RW, Y + th, za), P(RW, Y + th, zb), P(AR, Y + th, zb), dk('#1c3f9a', lt));
      quad(ctx, P(AR, Y, za), P(AR, Y, zb), P(AR, Y + th, zb), P(AR, Y + th, za), dk('#244fb8', lt));
      // the sleeper: a blanket lump, a blanket corner over the edge
      const b = BLK[(i * 2 + (top ? 0 : 1)) % BLK.length];
      if (!(i === 0 && !top && o.empty72)) {
        if (top) { const [x0, y0] = P(AR + 0.35, Y, (za + zb) / 2); ctx.fillStyle = dk(b, lt); ctx.beginPath(); ctx.ellipse(x0, y0, S((za + zb) / 2) * 0.32, S((za + zb) / 2) * 0.14, 0, Math.PI, 0); ctx.fill(); }
        const [c0x, c0y] = P(AR, Y + th, za + 0.4), [c1x, c1y] = P(AR, Y + th, zb - 0.3);
        quad(ctx, [c0x, c0y], [c1x, c1y], [c1x, c1y + S(zb) * 0.22], [c0x, c0y + S(za) * 0.3], dk(b, lt));
        ctx.strokeStyle = rgba('#ffffff', 0.22 * lt); ctx.lineWidth = Math.max(1, S(za) * 0.012); for (let k = 1; k < 4; k++) { const q = k / 4; ctx.beginPath(); ctx.moveTo(lerp(c0x, c1x, q), lerp(c0y, c1y, q)); ctx.lineTo(lerp(c0x, c1x, q), lerp(c0y, c1y, q) + S(lerp(za, zb, q)) * 0.25); ctx.stroke(); }
      }
    }
    // berth number plate on the upper berth edge
    if (i === 0) { const pz = MZ - 0.45, u2 = S(pz), [nx, ny] = P(AR, SIDE_UP + 0.045, pz); ctx.fillStyle = dk('#f4efe2', lt); ctx.fillRect(nx - u2 * 0.2, ny - u2 * 0.05, u2 * 0.2, u2 * 0.09); ctx.fillStyle = dk('#a01020', lt); ctx.font = `${Math.round(u2 * 0.075)}px Serif4`; ctx.textAlign = 'center'; ctx.fillText('72', nx - u2 * 0.1, ny + u2 * 0.03); }
  }
  // left side: 3-tier bays, far to near
  for (let i = BAYS.length - 1; i >= 0; i--) {
    const z0 = BAYS[i] - 0.65, z1 = z0 + 1.9;
    // far partition face (visible slice next to the aisle)
    quad(ctx, P(LW, CE, z1), P(AL, CE, z1), P(AL, FL, z1), P(LW, FL, z1), dk('#f5cf78', lt));
    // window glimpse on the outer wall inside the bay
    quad(ctx, P(LW, -0.25, z0 + 0.7), P(LW, -0.25, z1 - 0.7), P(LW, 0.55, z1 - 0.7), P(LW, 0.55, z0 + 0.7), dk('#1a2a5a', Math.max(lt, 0.5)));
    // stacks: B (against the far partition) then A (against the near one)
    for (const [a, b, st] of [[z1 - 0.62, z1, 1], [z0, z0 + 0.62, 0]]) {
      for (const [Y, k] of [[Y_UP, 0], [Y_MID, 1], [Y_LO, 2]]) {
        const th = 0.09, col = dk('#2f62d8', lt), colE = dk('#1f48aa', lt);
        if (Y > 0) quad(ctx, P(AL, Y, a), P(LW, Y, a), P(LW, Y, b), P(AL, Y, b), col);
        else quad(ctx, P(AL, Y + th, a), P(LW, Y + th, a), P(LW, Y + th, b), P(AL, Y + th, b), colE);
        quad(ctx, P(AL, Y, a), P(AL, Y, b), P(AL, Y + th, b), P(AL, Y + th, a), colE);
        // occupant: feet at the aisle end, blanket hanging down
        const s = i * 7 + st * 3 + k, bl = BLK[Math.floor(hash(s * 3.1) * BLK.length)];
        const [bx0, by0] = P(AL, Y + th, a + 0.08), [bx1, by1] = P(AL, Y + th, b - 0.05);
        if (hash(s * 1.7) > 0.3) quad(ctx, [bx0, by0], [bx1, by1], [bx1, by1 + S(b) * 0.2], [bx0, by0 + S(a) * 0.26], dk(bl, lt));
        if (Y > 0 && a > 1.6 && hash(s * 5.3) > 0.45) { const [fx, fy] = P(AL - 0.02, Y - 0.06, (a + b) / 2); ctx.fillStyle = dk('#c99a78', lt); for (const d of [-1, 1]) { ctx.beginPath(); ctx.ellipse(fx + d * S(a) * 0.04, fy, S(a) * 0.03, S(a) * 0.05, 0, 0, 7); ctx.fill(); } }
      }
      // ladder on stack B
      if (st === 1) { ctx.strokeStyle = dk('#b8bcc4', lt); ctx.lineWidth = Math.max(1, 18 / a); const lx = AL - 0.05; ctx.beginPath(); ctx.moveTo(...P(lx, Y_UP, a + 0.05)); ctx.lineTo(...P(lx, FL - 0.4, a + 0.05)); ctx.stroke(); for (let r = 0; r < 4; r++) { const yy = lerp(Y_UP + 0.2, FL - 0.5, r / 3); ctx.beginPath(); ctx.moveTo(...P(lx, yy, a + 0.05)); ctx.lineTo(...P(lx, yy, a + 0.25)); ctx.stroke(); } }
    }
    // luggage under the lower berths
    if (z0 > 1.2) { const [gx, gy] = P(AL - 0.2, FL, z0 + 1.0); ctx.fillStyle = dk(['#5a3a2a', '#2a4a3a', '#6a2a3a'][i % 3], lt); D.rrect(ctx, gx - S(z0 + 1) * 0.25, gy - S(z0 + 1) * 0.3, S(z0 + 1) * 0.3, S(z0 + 1) * 0.3, 4); ctx.fill(); }
  }
  // ceiling: tube lights down the middle + warm bulbs + caged fans per bay
  for (let i = BAYS.length - 1; i >= 0; i--) {
    const z = BAYS[i] + 0.3;
    const a = P(-0.15, CE + 0.01, z), b = P(0.15, CE + 0.01, z + 0.7);
    ctx.fillStyle = lt > 0.3 ? '#fffaf0' : '#2a3a55'; ctx.fillRect(a[0], a[1], b[0] - a[0], Math.max(3, 36 / z));
    if (lt > 0.3) D.glow(ctx, (a[0] + b[0]) / 2, a[1] + 10, 1000 / z, 'rgba(255,215,150,A)', 0.4 * lt);
    for (const fxw of [-0.75, 0.95]) {
      const [cx, cy] = P(fxw, CE + 0.12, z + 0.2), r = S(z + 0.2) * 0.2;
      ctx.strokeStyle = dk('#8a8e96', lt); ctx.lineWidth = Math.max(1, r * 0.06); ctx.beginPath(); ctx.ellipse(cx, cy, r, r * 0.35, 0, 0, 7); ctx.stroke();
      ctx.fillStyle = dk('#6a6e76', lt); const sp = t * (o.fans ?? 9) + i;
      for (let k = 0; k < 3; k++) { const an = sp + k * 2.094; ctx.beginPath(); ctx.ellipse(cx + Math.cos(an) * r * 0.5, cy + Math.sin(an) * r * 0.17, r * 0.42, r * 0.07, 0, 0, 7); ctx.fill(); }
    }
    if (lt > 0.3) for (const bx of [-1.0, 1.1]) { const q = P(bx, CE + 0.05, z + 0.9); ctx.fillStyle = '#fff1c0'; ctx.beginPath(); ctx.arc(q[0], q[1], Math.max(2, 50 / z), 0, 7); ctx.fill(); D.glow(ctx, q[0], q[1], 900 / z, 'rgba(255,170,70,A)', 0.4 * lt); }
  }
  // the blue night lamps (on when the lights go out)
  if (lt < 0.9) for (let i = 0; i < 5; i++) { const q = P(0, CE + 0.02, BAYS[i] + 1); ctx.fillStyle = '#5aa0ff'; ctx.beginPath(); ctx.arc(q[0], q[1], Math.max(2, 40 / BAYS[i]), 0, 7); ctx.fill(); D.glow(ctx, q[0], q[1], 700 / (BAYS[i] + 1), 'rgba(70,130,255,A)', 0.4 * (1 - lt)); }
  // berth 72's sleeper: blanket over the side upper berth + the legs
  if (o.him !== false) {
    const h = o.him || {};
    if (!o.empty72 || h.you) { const za = BAYS[0] - 0.65, zb = BAYS[0] + 1.25; const [c0x, c0y] = P(AR, SIDE_UP + 0.09, za + 0.2), [c1x, c1y] = P(AR, SIDE_UP + 0.09, zb - 0.2); quad(ctx, [c0x, c0y], [c1x, c1y], [c1x, c1y + S(zb) * 0.3], [c0x, c0y + S(za) * 0.36], dk(h.you ? '#3a3a44' : '#9a1a2c', lt)); ctx.strokeStyle = rgba('#f0c060', 0.5 * lt); ctx.lineWidth = Math.max(1, S(za) * 0.012); for (let k = 1; k < 6; k++) { const q = k / 6; ctx.beginPath(); ctx.moveTo(lerp(c0x, c1x, q), lerp(c0y, c1y, q)); ctx.lineTo(lerp(c0x, c1x, q), lerp(c0y, c1y, q) + S(lerp(za, zb, q)) * 0.32); ctx.stroke(); } }
    if (!h.none) legs(ctx, t, { light: lt, ...h });
  }
  if (o.tall) tall(ctx, t, { light: lt, ...o.tall });
  if (o.you) { const z = o.you.z ?? 2.2, [x, y] = P(o.you.x ?? 0.15, FL, z); tte(ctx, x, y, S(z) * 1.7, o.you); }
  dust(ctx, t, 0, 200, 1080, 1500, 34, lt > 0.5 ? '#ffe2a8' : '#9cc4ff', 0.25, 5);
  ctx.restore();
}

// ---------------------------------------------------------------- close-ups
// the reservation chart on your clipboard. o.ticks 0..1 ticks the rows, o.hl highlights 72, o.write 0..1 scrawls a name on 72
function chart(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  ctx.fillStyle = dk('#3a2618', lt); ctx.fillRect(-300, -300, 1680, 2520);
  ctx.save(); ctx.translate(540, 980); ctx.rotate(o.rot ?? -0.06);
  ctx.fillStyle = 'rgba(0,0,0,0.45)'; ctx.fillRect(-400, -560, 820, 1160);
  ctx.fillStyle = dk('#8a5a2a', lt); D.rrect(ctx, -420, -600, 840, 1180, 22); ctx.fill();
  ctx.fillStyle = dk('#b9bec8', lt); D.rrect(ctx, -110, -640, 220, 90, 14); ctx.fill();
  ctx.fillStyle = dk('#f6f1e2', lt); ctx.fillRect(-380, -540, 760, 1080);
  ctx.fillStyle = dk('#1a2a6a', lt); ctx.font = '44px Serif4'; ctx.textAlign = 'center';
  ctx.fillText('RESERVATION CHART', 0, -470); ctx.font = '30px Serif4'; ctx.fillText('Coach S4 · 3 AM', 0, -425);
  const rows = [['67', 'R. SHARMA', '42'], ['68', 'P. DEVI', '61'], ['69', 'A. KHAN', '27'], ['70', 'S. IYER', '35'], ['71', 'M. GILL', '19'], ['72', '— VACANT —', ''], ['73', 'K. RAO', '50']];
  ctx.textAlign = 'left';
  rows.forEach(([n, name, age], i) => {
    const y = -350 + i * 120, is72 = n === '72';
    if (is72 && o.hl) { ctx.fillStyle = rgba('#ff3d34', 0.18 * clamp(o.hl)); ctx.fillRect(-370, y - 62, 740, 96); }
    ctx.strokeStyle = 'rgba(30,40,90,0.25)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(-370, y + 34); ctx.lineTo(370, y + 34); ctx.stroke();
    ctx.fillStyle = dk(is72 ? '#a01020' : '#1a1a2a', lt); ctx.font = '46px Serif4'; ctx.fillText(n, -350, y);
    ctx.font = is72 ? '40px Serif4i' : '40px Serif4'; ctx.fillText(name, -230, y); ctx.fillText(age, 200, y);
    const tk = clamp((o.ticks ?? 0) * rows.length - i);
    if (!is72 && tk > 0) { ctx.strokeStyle = '#1a3aa0'; ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(290, y - 14); ctx.lineTo(290 + 18 * Math.min(1, tk * 2), y + 4 * Math.min(1, tk * 2)); if (tk > 0.5) ctx.lineTo(290 + 18 + 36 * (tk - 0.5) * 2, y + 4 - 40 * (tk - 0.5) * 2); ctx.stroke(); }
  });
  // the scrawl on 72 (red, shaky), over the word VACANT
  const w = clamp(o.write || 0);
  if (w > 0) {
    const y = -350 + 5 * 120; ctx.strokeStyle = '#c4102a'; ctx.lineWidth = 9; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath();
    const n = Math.floor(90 * w); let px = 0, py = 0;
    for (let i = 0; i <= n; i++) { const k = i / 90; px = -240 + k * 420; py = y - 14 + Math.sin(k * 46) * 24 + Math.sin(k * 7) * 8 + (hash(i) - 0.5) * 4; i ? ctx.lineTo(px, py) : ctx.moveTo(px, py); }
    ctx.stroke(); o._pen = [px, py];
    if (w > 0.98) { ctx.font = '42px Serif4i'; ctx.fillStyle = '#c4102a'; ctx.fillText('TTE', 210, y + 6); }
  }
  ctx.restore();
  return o._pen;
}
// the handover note from the old TTE
function note(ctx, t, o = {}) {
  ctx.save(); ctx.translate(560, 930); ctx.rotate(-0.08 + Math.sin(t * 1.9) * 0.006);
  ctx.fillStyle = 'rgba(0,0,0,0.5)'; ctx.fillRect(-350, -220, 720, 470);
  const pg = ctx.createLinearGradient(-360, 0, 360, 0); pg.addColorStop(0, '#f3e6c8'); pg.addColorStop(0.7, '#e2cfa8'); pg.addColorStop(1, '#7a6444');
  ctx.fillStyle = pg; ctx.beginPath(); ctx.moveTo(-360, -240); ctx.lineTo(350, -228); ctx.lineTo(360, 220); ctx.lineTo(-350, 236); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#2a1608'; ctx.font = '56px Serif4i'; ctx.textAlign = 'left';
  const a1 = clamp((t - (o.l1 || 0)) / 0.25), a2 = clamp((t - (o.l2 || 0)) / 0.25);
  ctx.globalAlpha = 0.25 + 0.75 * a1; ctx.fillText('1. Check every berth', -310, -90); ctx.fillText('    against the chart.', -310, -25);
  ctx.globalAlpha = 0.25 + 0.75 * a2; ctx.fillStyle = '#8a1010'; ctx.fillText('2. Never wake berth 72.', -310, 75);
  ctx.globalAlpha = 0.8; ctx.font = '38px Serif4i'; ctx.fillStyle = '#5a3a18'; ctx.fillText('— the old TTE', -20, 175);
  ctx.globalAlpha = 1; ctx.restore();
  const sh = ctx.createLinearGradient(700, 0, 1000, 0); sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = sh; ctx.fillRect(0, 0, 1080, 1920);
}
// floor-level close-up: his huge grey foot flat on the floor, your hand comes in and taps it (o.tap 0..1), toes twitch (o.twitch)
function foot(ctx, t, o = {}) {
  const lt = o.light ?? 1, sk = dk('#b2a698', lt), skD = dk('#7a6e64', lt);
  const fg = ctx.createLinearGradient(0, 900, 0, 1920); fg.addColorStop(0, dk('#6a5038', lt)); fg.addColorStop(1, dk('#3a2a1c', lt));
  ctx.fillStyle = dk('#e0b060', lt); ctx.fillRect(-300, -300, 1680, 1300); ctx.fillStyle = fg; ctx.fillRect(-300, 900, 1680, 1400);
  // side berth (blue) behind, blurred into a band
  ctx.fillStyle = dk('#2f62d8', lt); ctx.fillRect(-300, 520, 1680, 140); ctx.fillStyle = dk('#1f48aa', lt); ctx.fillRect(-300, 660, 1680, 40);
  // the shin going up out of frame
  const tw = o.twitch ? Math.max(0, Math.sin(t * 9)) * o.twitch : 0;
  ctx.fillStyle = sk; ctx.beginPath(); ctx.moveTo(420, -300); ctx.lineTo(600, -300); ctx.lineTo(640, 1180); ctx.lineTo(430, 1180); ctx.closePath(); ctx.fill();
  ctx.fillStyle = dk('#d9d0bc', lt); ctx.fillRect(400, -300, 220, 520);
  ctx.strokeStyle = rgba('#3a4a7a', 0.5); ctx.lineWidth = 8; for (const x of [450, 520, 590]) { ctx.beginPath(); ctx.moveTo(x, -300); ctx.lineTo(x + 4, 220); ctx.stroke(); }
  ctx.fillStyle = skD; ctx.beginPath(); ctx.arc(640, 1150, 34, 0, 7); ctx.fill();
  // foot: long, flat, toes toward camera
  ctx.fillStyle = sk; ctx.beginPath(); ctx.ellipse(520, 1290, 230, 150, 0, 0, 7); ctx.fill();
  for (let k = 0; k < 5; k++) { const x = 340 + k * 85, y = 1420 - Math.abs(k - 1.2) * 14 - tw * 20 * (k % 2 ? 1 : 0.6); ctx.fillStyle = sk; ctx.beginPath(); ctx.ellipse(x, y, 44 - k * 3, 62, 0, 0, 7); ctx.fill(); ctx.fillStyle = skD; ctx.beginPath(); ctx.ellipse(x, y + 22, 26 - k * 2, 18, 0, 0, 7); ctx.fill(); }
  ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.beginPath(); ctx.ellipse(520, 1480, 300, 40, 0, 0, 7); ctx.fill();
  // your hand (from the left) tapping the top of the foot
  if (o.tap !== undefined) { const k = E.inOut(clamp(o.tap)), tp = Math.max(0, Math.sin((t - (o.t0 || 0)) * 14)) * (o.tap >= 1 ? 1 : 0); Wd.myHand(ctx, lerp(-200, 330, k), lerp(1500, 1160 + tp * 30, k), 1.25, 1.2, { curl: 0.5 }); }
}
// his long grey hand with the pen, writing on the chart
function penHand(ctx, x, y, t, o = {}) {
  const lt = o.light ?? 1;
  ctx.save(); ctx.translate(x, y); ctx.rotate(o.ang ?? -0.5);
  ctx.fillStyle = dk('#141318', lt); ctx.fillRect(-60, -1400, 120, 1150);        // your coat sleeve now (black)
  ctx.fillStyle = dk('#b2a698', lt); ctx.beginPath(); ctx.ellipse(0, -160, 58, 120, 0, 0, 7); ctx.fill();
  ctx.strokeStyle = dk('#b2a698', lt); ctx.lineCap = 'round'; ctx.lineWidth = 22;
  for (let f = 0; f < 4; f++) { ctx.beginPath(); ctx.moveTo(-36 + f * 24, -60); ctx.quadraticCurveTo(-30 + f * 22, 80, -60 + f * 14, 200 - f * 18); ctx.stroke(); }
  ctx.strokeStyle = '#1a1a1a'; ctx.lineWidth = 14; ctx.beginPath(); ctx.moveTo(-40, 120); ctx.lineTo(-10, 260); ctx.stroke();
  ctx.restore();
}

module.exports = { coach, legs, tall, tte, chart, note, foot, penHand, P, S, MZ, FL, CE, SIDE_UP, BAYS, dk };
