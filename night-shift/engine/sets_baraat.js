// NIGHT SHIFT S2 Ep 4 — the baraat (no-voice episode). Palette: hot pink + turmeric + marigold facades under fairy-light
// curtains, red-and-gold band uniforms, white horse, cream-gold sherwani; lights-out = deep teal with one pale groom.
// World: a lane seen down its length. P(X, Y, z): X metres right of centre, Y metres above the road, z metres ahead.
const D = require('./draw');
const L = require('./look4');
const { clamp, lerp, E, hash, noise1, flicker } = D;
const { mix, rgba, dust } = L;

const F = 600, VPY = 820, EYE = 1.6, HW = 4.3;
const P = (X, Y, z) => [540 + X * F / z, VPY + (EYE - Y) * F / z];
const S = z => F / z;                                        // px per metre at depth z
const DK = '#0c1a22';                                        // the dark (lights out) colour
const dk = (c, lt, to = DK) => (lt >= 1 ? c : mix(c, to, 1 - lt));
const HOUSES = ['#e86a92', '#f2b632', '#3fb1a8', '#f08a3a', '#c9629e', '#f4d06a', '#5fa0d8', '#e84f5c'];

function quad(ctx, a, b, c, d, col) { ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...b); ctx.lineTo(...c); ctx.lineTo(...d); ctx.closePath(); ctx.fill(); }

// ---------------------------------------------------------------- the lane
function lane(ctx, t, o = {}) {
  const lt = o.light ?? 1, curt = o.curtain ?? lt;
  // sky (only seen far down the lane)
  const sky = ctx.createLinearGradient(0, -400, 0, VPY + 40);
  sky.addColorStop(0, dk('#2a1036', lt, '#050b12')); sky.addColorStop(1, dk('#8a3a58', lt, '#0a1820'));
  ctx.fillStyle = sky; ctx.fillRect(-600, -800, 2280, VPY + 840);
  if (lt > 0.05) D.glow(ctx, 540, VPY - 20, 260, 'rgba(255,170,110,A)', 0.55 * lt);
  // road
  const rd = ctx.createLinearGradient(0, VPY, 0, 2400);
  rd.addColorStop(0, dk('#8a4a3a', lt)); rd.addColorStop(0.35, dk('#a8603e', lt)); rd.addColorStop(1, dk('#5a3024', lt, '#060d12'));
  ctx.fillStyle = rd; ctx.fillRect(-600, VPY, 2280, 2400);
  // warm pools of light on the road + petals
  if (lt > 0.05) for (const z of [3, 5, 8, 12]) { const [x, y] = P(0, 0, z); ctx.save(); ctx.globalAlpha = 0.35 * lt; ctx.fillStyle = '#ffcf8a'; ctx.beginPath(); ctx.ellipse(x, y, 3.2 * S(z), 0.5 * S(z), 0, 0, Math.PI * 2); ctx.fill(); ctx.restore(); }
  for (let i = 0; i < 70; i++) {
    const z = 1.6 + hash(i * 3.3) * 12, X = (hash(i * 7.1) - 0.5) * 7; const [x, y] = P(X, 0, z);
    ctx.fillStyle = dk(i % 3 ? '#ff9d1c' : '#e8304a', lt); ctx.beginPath(); ctx.ellipse(x, y, 0.06 * S(z), 0.025 * S(z), hash(i), 0, Math.PI * 2); ctx.fill();
  }
  // houses, far to near
  const segs = []; let z = 1.2; let k = 0;
  while (z < 45) { const w = 3.2 + hash(k * 9.1) * 2.6; segs.push([z, z + w, k]); z += w; k++; }
  for (let i = segs.length - 1; i >= 0; i--) {
    const [za, zb, n] = segs[i];
    for (const s of [-1, 1]) {
      const id = (n * 2 + (s > 0 ? 1 : 0)), hc = HOUSES[id % HOUSES.length], h = 7 + hash(id * 1.7) * 4;
      const lit = lt * (0.55 + 0.45 * clamp(1 - za / 40));
      quad(ctx, P(s * HW, 0, za), P(s * HW, 0, zb), P(s * HW, h, zb), P(s * HW, h, za), dk(hc, lit));
      // shading toward the back edge
      const shd = 0.12 + 0.1 * hash(id); quad(ctx, P(s * HW, 0, za), P(s * HW, 0, zb), P(s * HW, 0.5, zb), P(s * HW, 0.5, za), `rgba(0,0,0,${shd + 0.15})`);
      // windows (warm, lit), balcony rail
      for (const wy of [2.4, 5.0]) for (const wz of [0.25, 0.62]) {
        const a = za + (zb - za) * wz, b = a + (zb - za) * 0.22;
        const on = hash(id * 5 + wy + wz) > 0.25 ? lt : 0;
        quad(ctx, P(s * HW, wy, a), P(s * HW, wy, b), P(s * HW, wy + 1.3, b), P(s * HW, wy + 1.3, a), on > 0.05 ? mix('#2a1410', '#ffd58a', 0.8 * on) : dk('#1a0e10', 0.2));
      }
      quad(ctx, P(s * HW, 3.75, za), P(s * HW, 3.75, zb), P(s * HW, 3.95, zb), P(s * HW, 3.95, za), dk('#f7ead0', lit * 0.9));
      // fairy-light curtains (jhalar) on the wedding houses
      if (id % 3 !== 2 && curt > 0.02) {
        const nl = Math.max(4, Math.floor((zb - za) * 4));
        for (let j = 0; j < nl; j++) {
          const zz = za + (zb - za) * (j + 0.5) / nl, len = h - 1.2 - hash(j + id) * 1.6;
          const [x0, y0] = P(s * (HW - 0.05), h - 0.2, zz), [, y1] = P(s * HW, h - 0.2 - len, zz);
          const nb = Math.max(4, Math.floor((y1 - y0) / Math.max(5, S(zz) * 0.28)));
          const cols = ['#fff1c8', '#ffd060', '#ff8fb0', '#ffe9a8'];
          for (let b = 0; b < nb; b++) {
            const tw = 0.6 + 0.4 * Math.sin(t * 3 + j * 1.7 + b * 0.9 + id);
            const yy = lerp(y0, y1, b / nb), r = Math.max(1.2, S(zz) * 0.035);
            ctx.globalAlpha = curt * tw; ctx.fillStyle = cols[(j + id) % 4];
            ctx.beginPath(); ctx.arc(x0, yy, r, 0, Math.PI * 2); ctx.fill();
          }
          ctx.globalAlpha = 1;
        }
        if (zb < 18) { const [gx, gy] = P(s * HW, h * 0.6, (za + zb) / 2); D.glow(ctx, gx, gy, S((za + zb) / 2) * 2.6, 'rgba(255,190,120,A)', 0.4 * curt); }
      }
    }
  }
  // overhead bulb strings across the lane (catenaries)
  for (const zz of [2.4, 3.6, 5.2, 7.2, 9.8, 13, 18]) {
    const sg = o.stringsPush && Math.abs(zz - 4.6) < 1.3 ? o.stringsPush : 0;
    const [ax, ay] = P(-HW, 6.2, zz), [bx] = P(HW, 6.2, zz);
    const sag = S(zz) * (0.8 + sg * 0.9) + Math.sin(t * 1.1 + zz) * S(zz) * 0.04;
    ctx.strokeStyle = dk('#3a2418', lt, '#0a1418'); ctx.lineWidth = Math.max(1, S(zz) * 0.02);
    ctx.beginPath(); ctx.moveTo(ax, ay); ctx.quadraticCurveTo(540, ay + sag * 2, bx, ay); ctx.stroke();
    const nb = 22;
    for (let b = 1; b < nb; b++) {
      const u = b / nb, x = lerp(ax, bx, u), y = ay + sag * 2 * 2 * u * (1 - u) * 1.0 + S(zz) * 0.06;
      const on = (o.bulbs ?? lt) * (0.75 + 0.25 * flicker(t, b + zz * 7, 0.05));
      const c = ['#ffe8a0', '#ff6a8a', '#ffd040', '#7ad8ff'][b % 4];
      ctx.fillStyle = on > 0.05 ? c : '#1a262c'; ctx.globalAlpha = Math.max(0.35, on);
      ctx.beginPath(); ctx.arc(x, y, Math.max(1.6, S(zz) * 0.05), 0, Math.PI * 2); ctx.fill(); ctx.globalAlpha = 1;
      if (on > 0.05 && zz < 10) D.glow(ctx, x, y, S(zz) * 0.22, 'rgba(255,210,140,A)', 0.35 * on);
    }
  }
}

// ---------------------------------------------------------------- people of the procession
// a light-carrier: a labourer with a tall lamp frame (roshni) on his head. feet at (x,y), scale s px/m
function carrier(ctx, x, y, s, t, o = {}) {
  const lt = o.light ?? 1, on = o.on ?? lt, wk = t * 4 + (o.seed || 0);
  ctx.save(); ctx.translate(x, y);
  const h = 1.68 * s, u = h / 100;
  // body (simple dark silhouette with warm rim from his own lamp)
  require('./sets_wedding').person(ctx, 0, 0, h, { view: o.view || 'front', walk: wk, rim: on > 0.1 ? '#ffd9a0' : '#5a7a8a', rimSide: o.side || 1, armL: -2.7, armR: 2.7, eyes: o.eyes ?? (lt < 0.5), fear: 0 });
  // the lamp frame: pole up from the head, a fan of 7 glowing tubes in an arch
  const top = -h - 0.1 * s;
  ctx.strokeStyle = dk('#c8a050', lt, '#2a3a40'); ctx.lineWidth = Math.max(1.5, 0.04 * s);
  ctx.beginPath(); ctx.moveTo(0, top + 0.08 * s); ctx.lineTo(0, top - 0.55 * s); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-0.5 * s, top - 0.45 * s); ctx.quadraticCurveTo(0, top - 1.35 * s, 0.5 * s, top - 0.45 * s); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(-0.5 * s, top - 0.45 * s); ctx.lineTo(0.5 * s, top - 0.45 * s); ctx.stroke();
  for (let i = 0; i < 7; i++) {
    const a = -Math.PI / 2 + (i - 3) * 0.32, r0 = 0.12 * s, r1 = (0.55 + (i % 2) * 0.15) * s;
    const cx = 0, cy = top - 0.45 * s;
    const x0 = cx + Math.cos(a) * r0, y0 = cy + Math.sin(a) * r0, x1 = cx + Math.cos(a) * r1, y1 = cy + Math.sin(a) * r1;
    ctx.strokeStyle = on > 0.05 ? mix('#5a6a70', i % 2 ? '#fff6d8' : '#ffe08a', on) : '#2a3438'; ctx.lineWidth = Math.max(2, 0.06 * s); ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
  }
  if (on > 0.05) { D.glow(ctx, 0, top - 0.8 * s, 1.6 * s, 'rgba(255,214,150,A)', 0.55 * on * flicker(t, o.seed || 1, 0.04)); D.glow(ctx, 0, top - 0.8 * s, 0.45 * s, 'rgba(255,250,230,A)', 0.8 * on); }
  ctx.restore();
}

// a bandsman: red jacket with gold braid, white cross-belt, peaked cap; inst 'trumpet' | 'drum' | 'tuba' | 'trombone'
function bandsman(ctx, x, y, s, t, o = {}) {
  const lt = o.light ?? 1, u = s, bob = Math.abs(Math.sin(t * 4.4 + (o.seed || 0))) * 0.03 * s * (o.play ?? 1);
  const red = dk('#c81e2c', lt), red2 = dk('#86101c', lt), gold = dk('#f2bd48', lt), wht = dk('#f6efe2', lt), skin = dk('#6a3a22', lt, '#0e1c24');
  const tall = o.tall || 1;                                     // >1 = the thing in the band at the end
  ctx.save(); ctx.translate(x, y - bob);
  // trousers (black with gold stripe)
  const st = Math.sin(t * 4.4 + (o.seed || 0)) * 0.05 * u;
  ctx.fillStyle = dk('#1a1418', lt);
  ctx.fillRect(-0.17 * u + st, -0.88 * u, 0.15 * u, 0.88 * u); ctx.fillRect(0.02 * u - st, -0.88 * u, 0.15 * u, 0.88 * u);
  ctx.fillStyle = gold; ctx.fillRect(-0.17 * u + st, -0.88 * u, 0.025 * u, 0.88 * u); ctx.fillRect(0.145 * u - st, -0.88 * u, 0.025 * u, 0.88 * u);
  // jacket (long torso if tall)
  const tl = 0.62 * u * tall, sh = -0.88 * u - tl;
  const g = ctx.createLinearGradient(-0.25 * u, 0, 0.25 * u, 0); g.addColorStop(0, red2); g.addColorStop(0.5, red); g.addColorStop(1, red2);
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-0.22 * u, -0.8 * u); ctx.lineTo(-0.25 * u, sh + 0.06 * u); ctx.quadraticCurveTo(0, sh - 0.04 * u, 0.25 * u, sh + 0.06 * u); ctx.lineTo(0.22 * u, -0.8 * u); ctx.closePath(); ctx.fill();
  // braid frogging + buttons + cross belt
  ctx.strokeStyle = gold; ctx.lineWidth = Math.max(1, 0.018 * u);
  for (let i = 0; i < 5; i++) { const yy = sh + (0.14 + i * 0.1) * u * tall; ctx.beginPath(); ctx.moveTo(-0.12 * u, yy); ctx.lineTo(0.12 * u, yy); ctx.stroke(); }
  ctx.strokeStyle = wht; ctx.lineWidth = Math.max(1.2, 0.04 * u); ctx.beginPath(); ctx.moveTo(-0.22 * u, sh + 0.08 * u); ctx.lineTo(0.2 * u, -0.85 * u); ctx.stroke();
  // epaulettes
  ctx.fillStyle = gold; for (const sd of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sd * 0.24 * u, sh + 0.05 * u, 0.08 * u, 0.035 * u, 0, 0, Math.PI * 2); ctx.fill(); }
  // head + cap
  const hy = sh - 0.15 * u;
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, hy, 0.1 * u, 0.13 * u, 0, 0, Math.PI * 2); ctx.fill();
  if (o.noFace) { ctx.fillStyle = dk('#d8d2c6', lt); ctx.beginPath(); ctx.ellipse(0, hy, 0.1 * u, 0.13 * u, 0, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = red; ctx.fillRect(-0.12 * u, hy - 0.2 * u, 0.24 * u, 0.1 * u);
  ctx.fillStyle = dk('#111', lt); ctx.beginPath(); ctx.ellipse(0, hy - 0.1 * u, 0.15 * u, 0.025 * u, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = gold; ctx.fillRect(-0.12 * u, hy - 0.13 * u, 0.24 * u, 0.02 * u);
  if (!o.noFace && o.eyes !== false) for (const sd of [-1, 1]) { ctx.fillStyle = rgba('#fff4e0', 0.8); ctx.beginPath(); ctx.arc(sd * 0.035 * u, hy, Math.max(1, 0.012 * u), 0, Math.PI * 2); ctx.fill(); }
  // arms + instrument
  const inst = o.inst || 'trumpet';
  ctx.fillStyle = red2;
  const armTo = (sx, ex, ey) => { ctx.strokeStyle = red2; ctx.lineWidth = 0.09 * u; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(sx * 0.22 * u, sh + 0.08 * u); ctx.quadraticCurveTo(sx * 0.3 * u, (sh + ey) / 2 + 0.1 * u, ex, ey); ctx.stroke(); ctx.fillStyle = skin; ctx.beginPath(); ctx.arc(ex, ey, 0.045 * u, 0, Math.PI * 2); ctx.fill(); };
  if (inst === 'trumpet' || inst === 'trombone') {
    const tilt = (o.raise ?? 0.25) + Math.sin(t * 2.2 + (o.seed || 0)) * 0.05;
    ctx.save(); ctx.translate(0, hy + 0.06 * u); ctx.rotate(-tilt * (o.dir || 1));
    ctx.strokeStyle = gold; ctx.lineWidth = Math.max(1.5, 0.035 * u);
    const Ln = inst === 'trombone' ? 0.9 : 0.5;
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, -0.0001); ctx.lineTo((o.dir || 1) * Ln * u * 0.15, 0.02 * u); ctx.lineTo((o.dir || 1) * Ln * u * 0.05, 0.08 * u); ctx.lineTo((o.dir || 1) * Ln * u, 0.08 * u); ctx.stroke();
    ctx.fillStyle = gold; ctx.beginPath(); ctx.moveTo((o.dir || 1) * Ln * u, 0.08 * u - 0.07 * u); ctx.lineTo((o.dir || 1) * (Ln + 0.1) * u, 0.08 * u - 0.12 * u); ctx.lineTo((o.dir || 1) * (Ln + 0.1) * u, 0.08 * u + 0.12 * u); ctx.lineTo((o.dir || 1) * Ln * u, 0.08 * u + 0.07 * u); ctx.fill();
    if (lt > 0.3) D.glow(ctx, (o.dir || 1) * (Ln + 0.08) * u, 0.08 * u, 0.12 * u, 'rgba(255,230,160,A)', 0.6 * lt);
    ctx.restore();
    armTo(-1, (o.dir || 1) * 0.1 * u, hy + 0.12 * u); armTo(1, (o.dir || 1) * 0.25 * u, hy + 0.14 * u);
  } else if (inst === 'drum') {
    ctx.fillStyle = wht; ctx.beginPath(); ctx.ellipse(0, -0.95 * u, 0.3 * u, 0.22 * u, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = red; ctx.fillRect(-0.3 * u, -0.95 * u, 0.6 * u, 0.2 * u); ctx.strokeStyle = gold; ctx.lineWidth = Math.max(1, 0.02 * u);
    for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.moveTo(-0.3 * u + i * 0.12 * u, -0.95 * u); ctx.lineTo(-0.24 * u + i * 0.12 * u, -0.75 * u); ctx.stroke(); }
    const hit = Math.pow(Math.max(0, Math.sin(t * Math.PI * 2.4 + (o.seed || 0))), 6);
    armTo(-1, -0.15 * u, -1.05 * u - hit * 0.15 * u); armTo(1, 0.18 * u, -1.0 * u - (1 - hit) * 0.12 * u);
  } else if (inst === 'tuba') {
    ctx.strokeStyle = gold; ctx.lineWidth = 0.07 * u; ctx.beginPath(); ctx.arc(0.05 * u, sh + 0.3 * u, 0.26 * u, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = gold; ctx.beginPath(); ctx.ellipse(0.12 * u, sh - 0.12 * u, 0.25 * u, 0.12 * u, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = dk('#3a2410', lt); ctx.beginPath(); ctx.ellipse(0.12 * u, sh - 0.12 * u, 0.18 * u, 0.07 * u, 0, 0, Math.PI * 2); ctx.fill();
    armTo(-1, -0.15 * u, sh + 0.35 * u); armTo(1, 0.2 * u, sh + 0.4 * u);
  }
  ctx.restore();
}

// ---------------------------------------------------------------- the white horse (front view), feet at (x,y), s px/m
function horse(ctx, x, y, s, t, o = {}) {
  const lt = o.light ?? 1, u = s, kn = o.kneel || 0;
  const wh = dk('#f6f0e6', Math.max(lt, 0.25), '#2a3a44'), wh2 = dk('#cfc4b4', Math.max(lt, 0.25), '#1a262e'), red = dk('#c0182a', lt), gold = dk('#f2c04a', lt);
  const drop = kn * 0.55 * u, nod = Math.sin(t * 1.6) * 0.02 * u;
  ctx.save(); ctx.translate(x, y);
  if (!o.headOnly) {
  ctx.fillStyle = 'rgba(0,0,0,0.35)'; ctx.beginPath(); ctx.ellipse(0, 0, 0.6 * u, 0.1 * u, 0, 0, Math.PI * 2); ctx.fill();
  // back legs (behind, darker)
  ctx.fillStyle = wh2; for (const sd of [-1, 1]) ctx.fillRect(sd * 0.24 * u - 0.04 * u, -0.95 * u + drop * 0.3, 0.08 * u, 0.93 * u - drop * 0.3);
  // front legs (fold when kneeling)
  for (const sd of [-1, 1]) {
    ctx.fillStyle = wh;
    if (kn < 0.05) ctx.fillRect(sd * 0.16 * u - 0.05 * u, -1.0 * u, 0.1 * u, 0.97 * u);
    else { ctx.fillRect(sd * 0.16 * u - 0.05 * u, -1.0 * u + drop, 0.1 * u, 0.5 * u); ctx.beginPath(); ctx.ellipse(sd * 0.16 * u, -0.48 * u + drop, 0.07 * u, 0.06 * u, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.fillStyle = dk('#2a2420', lt); if (kn < 0.05) ctx.fillRect(sd * 0.16 * u - 0.055 * u, -0.07 * u, 0.11 * u, 0.07 * u);
    // anklets of bells
    ctx.fillStyle = gold; for (let b = 0; b < 4; b++) { ctx.beginPath(); ctx.arc(sd * 0.16 * u + (b - 1.5) * 0.028 * u, (kn < 0.05 ? -0.2 : -0.5) * u + drop * (kn < 0.05 ? 0 : 1), 0.016 * u, 0, Math.PI * 2); ctx.fill(); }
  }
  ctx.save(); ctx.translate(0, drop);
  // barrel
  ctx.fillStyle = wh; ctx.beginPath(); ctx.ellipse(0, -1.25 * u, 0.34 * u, 0.36 * u, 0, 0, Math.PI * 2); ctx.fill();
  // jhool (red velvet cloth with gold border and mirror dots)
  ctx.fillStyle = red; ctx.beginPath(); ctx.moveTo(-0.3 * u, -1.6 * u); ctx.lineTo(-0.5 * u, -0.85 * u); ctx.lineTo(0.5 * u, -0.85 * u); ctx.lineTo(0.3 * u, -1.6 * u); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = gold; ctx.lineWidth = Math.max(1.5, 0.035 * u); ctx.beginPath(); ctx.moveTo(-0.5 * u, -0.87 * u); ctx.lineTo(0.5 * u, -0.87 * u); ctx.stroke();
  for (let i = 0; i < 12; i++) { const fx = lerp(-0.48, 0.48, i / 11) * u; ctx.beginPath(); ctx.moveTo(fx, -0.87 * u); ctx.lineTo(fx + Math.sin(t * 3 + i) * 0.01 * u, -0.8 * u); ctx.stroke(); }
  for (let i = 0; i < 8; i++) { const mx = lerp(-0.36, 0.36, i / 7) * u, my = -1.05 * u; D.glow(ctx, mx, my, 0.03 * u, 'rgba(255,240,200,A)', 0.8 * lt * (0.6 + 0.4 * Math.sin(t * 4 + i))); }
  ctx.restore();
  }
  if (o.noHead) { ctx.restore(); return; }
  // neck + head (foreshortened, pointing at camera)
  ctx.save(); ctx.translate(0, drop * 1.3 + nod); ctx.translate(0, -1.5 * u); ctx.scale(1.35, 1.35); ctx.translate(0, 1.5 * u);
  ctx.fillStyle = wh; ctx.beginPath(); ctx.moveTo(-0.13 * u, -1.5 * u); ctx.lineTo(-0.11 * u, -1.95 * u); ctx.lineTo(0.11 * u, -1.95 * u); ctx.lineTo(0.13 * u, -1.5 * u); ctx.closePath(); ctx.fill();
  ctx.beginPath(); ctx.moveTo(-0.12 * u, -2.15 * u); ctx.quadraticCurveTo(0, -2.22 * u, 0.12 * u, -2.15 * u); ctx.lineTo(0.08 * u, -1.55 * u); ctx.quadraticCurveTo(0, -1.48 * u, -0.08 * u, -1.55 * u); ctx.closePath(); ctx.fill();
  ctx.fillStyle = wh2; ctx.beginPath(); ctx.ellipse(0, -1.58 * u, 0.075 * u, 0.05 * u, 0, 0, Math.PI * 2); ctx.fill();   // muzzle
  ctx.fillStyle = dk('#3a2a28', lt); for (const sd of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sd * 0.03 * u, -1.57 * u, 0.012 * u, 0.018 * u, 0, 0, Math.PI * 2); ctx.fill(); }
  // ears
  ctx.fillStyle = wh; for (const sd of [-1, 1]) { ctx.beginPath(); ctx.moveTo(sd * 0.06 * u, -2.17 * u); ctx.lineTo(sd * 0.13 * u, -2.36 * u); ctx.lineTo(sd * 0.13 * u, -2.12 * u); ctx.closePath(); ctx.fill(); }
  // eyes (black, wide)
  ctx.fillStyle = '#0a0604'; for (const sd of [-1, 1]) { ctx.beginPath(); ctx.ellipse(sd * 0.115 * u, -2.0 * u, 0.022 * u, 0.03 * u, 0, 0, Math.PI * 2); ctx.fill(); }
  // bridle with gold beads + red-gold plume (kalgi)
  ctx.strokeStyle = gold; ctx.lineWidth = Math.max(1.2, 0.02 * u);
  ctx.beginPath(); ctx.moveTo(-0.12 * u, -2.05 * u); ctx.lineTo(0.12 * u, -2.05 * u); ctx.moveTo(-0.1 * u, -1.7 * u); ctx.lineTo(0.1 * u, -1.7 * u); ctx.stroke();
  ctx.fillStyle = red; ctx.beginPath(); ctx.moveTo(0, -2.18 * u); ctx.lineTo(-0.09 * u, -2.55 * u); ctx.quadraticCurveTo(0, -2.62 * u, 0.09 * u, -2.55 * u); ctx.closePath(); ctx.fill();
  ctx.fillStyle = gold; ctx.beginPath(); ctx.arc(0, -2.2 * u, 0.03 * u, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
  ctx.restore();
}

// ---------------------------------------------------------------- the groom (seated on the horse at x,y feet-level of the horse)
// o: tall (torso metres, normal 0.7, he is 3.0), turn (-1..1 head turn), part (0..1 sehra parts), arm (null | {to:[x,y], k})
function groom(ctx, x, y, s, t, o = {}) {
  const lt = o.light ?? 1, u = s, kn = o.kneel || 0, glowSelf = o.selfGlow ?? 0.35;
  const cream = dk('#f1e2bc', Math.max(lt, glowSelf), '#2c3c46'), cream2 = dk('#c9b48a', Math.max(lt, glowSelf), '#1a2830');
  const gold = dk('#e7b648', Math.max(lt, glowSelf * 0.8)), saff = dk('#e8541e', Math.max(lt, glowSelf * 0.8)), saff2 = dk('#b8361a', Math.max(lt, glowSelf * 0.8));
  const tl = o.tall ?? 3.0, seat = 1.6 - kn * 0.55, breathe = Math.sin(t * 1.2) * 0.02 * u;
  ctx.save(); ctx.translate(x, y - seat * u);
  // legs over the horse sides
  for (const sd of [-1, 1]) {
    ctx.strokeStyle = cream2; ctx.lineWidth = 0.11 * u; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(sd * 0.14 * u, 0); ctx.quadraticCurveTo(sd * 0.45 * u, 0.1 * u, sd * 0.42 * u, 0.62 * u); ctx.stroke();
    ctx.fillStyle = gold; ctx.beginPath(); ctx.ellipse(sd * 0.44 * u, 0.68 * u, 0.08 * u, 0.04 * u, sd * 0.3, 0, Math.PI * 2); ctx.fill();   // mojari
  }
  // sherwani: a pillar, far too long
  const top = -tl * u + breathe;
  const g = ctx.createLinearGradient(-0.3 * u, 0, 0.3 * u, 0); g.addColorStop(0, cream2); g.addColorStop(0.45, cream); g.addColorStop(1, cream2);
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-0.34 * u, 0.05 * u); ctx.bezierCurveTo(-0.2 * u, -0.5 * u, -0.15 * u, top * 0.55, -0.17 * u, top + 0.45 * u);
  ctx.quadraticCurveTo(-0.3 * u, top + 0.2 * u, -0.27 * u, top + 0.1 * u); ctx.quadraticCurveTo(0, top - 0.06 * u, 0.27 * u, top + 0.1 * u); ctx.quadraticCurveTo(0.3 * u, top + 0.2 * u, 0.17 * u, top + 0.45 * u);
  ctx.bezierCurveTo(0.15 * u, top * 0.55, 0.2 * u, -0.5 * u, 0.34 * u, 0.05 * u); ctx.closePath(); ctx.fill();
  ctx.strokeStyle = rgba('#5a4020', 0.35); ctx.lineWidth = Math.max(1, 0.015 * u); ctx.stroke();
  // embroidery: button line, borders, faint paisley
  ctx.strokeStyle = gold; ctx.lineWidth = Math.max(1, 0.02 * u);
  ctx.beginPath(); ctx.moveTo(0, top + 0.1 * u); ctx.lineTo(0, 0); ctx.stroke();
  for (let i = 0; i < Math.floor(tl * 6); i++) { ctx.fillStyle = gold; ctx.beginPath(); ctx.arc(0, top + 0.2 * u + i * 0.16 * u, Math.max(1, 0.018 * u), 0, Math.PI * 2); ctx.fill(); }
  ctx.globalAlpha = 0.35; for (let i = 0; i < 10; i++) { const py = lerp(top + 0.3 * u, -0.1 * u, i / 9); for (const sd of [-1, 1]) { ctx.beginPath(); ctx.arc(sd * 0.12 * u, py, 0.03 * u, 0, Math.PI * 1.5); ctx.stroke(); } } ctx.globalAlpha = 1;
  // garlands: marigold + a garland of notes
  for (let i = 0; i <= 16; i++) { const a = Math.PI * (0.1 + 0.8 * i / 16); ctx.fillStyle = dk(i % 3 ? '#ff9d1c' : '#ffc23a', lt); ctx.beginPath(); ctx.arc(Math.cos(a) * 0.17 * u, top + 0.1 * u + Math.sin(a) * 0.9 * u, 0.035 * u, 0, Math.PI * 2); ctx.fill(); }
  for (let i = 0; i <= 12; i++) { const a = Math.PI * (0.12 + 0.76 * i / 12); ctx.save(); ctx.translate(Math.cos(a) * 0.2 * u, top + 0.15 * u + Math.sin(a) * 1.4 * u); ctx.rotate(a - Math.PI / 2); ctx.fillStyle = dk(i % 2 ? '#a58ad8' : '#8fd0a0', lt); ctx.fillRect(-0.035 * u, -0.06 * u, 0.07 * u, 0.12 * u); ctx.restore(); }
  // arms: hang down the pillar, too long, pale long hands
  const handC = dk('#b9b2a8', Math.max(lt, 0.5), '#55646c');
  for (const sd of [-1, 1]) {
    if (o.arm && sd === 1) continue;
    ctx.strokeStyle = dk('#a8916a', Math.max(lt, glowSelf), '#1a2830'); ctx.lineWidth = 0.1 * u; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(sd * 0.28 * u, top + 0.15 * u); ctx.quadraticCurveTo(sd * 0.42 * u, top * 0.5, sd * 0.36 * u, -0.3 * u); ctx.stroke();
    ctx.strokeStyle = gold; ctx.lineWidth = 0.11 * u; ctx.lineCap = 'butt'; ctx.beginPath(); ctx.moveTo(sd * 0.362 * u, -0.36 * u); ctx.lineTo(sd * 0.36 * u, -0.3 * u); ctx.stroke(); ctx.lineCap = 'round';
    ctx.strokeStyle = handC; ctx.lineWidth = Math.max(1, 0.022 * u);
    for (let f = -2; f <= 2; f++) { ctx.beginPath(); ctx.moveTo(sd * 0.36 * u + f * 0.012 * u, -0.28 * u); ctx.lineTo(sd * 0.36 * u + f * 0.022 * u, 0.05 * u + Math.sin(t * 2 + f) * 0.01 * u); ctx.stroke(); }
  }
  if (o.arm) {     // one arm reaching out: shoulder to a target point (in local px), k = extension
    const [tx, ty] = o.arm.to; ctx.strokeStyle = cream2; ctx.lineWidth = 0.1 * u; ctx.lineCap = 'round';
    ctx.strokeStyle = dk('#a8916a', Math.max(lt, glowSelf), '#1a2830'); ctx.beginPath(); ctx.moveTo(0.28 * u, top + 0.15 * u); ctx.quadraticCurveTo(0.6 * u + tx * 0.2, top + 0.4 * u, tx, ty); ctx.stroke();
    ctx.fillStyle = handC; ctx.beginPath(); ctx.ellipse(tx, ty, 0.05 * u, 0.08 * u, 0, 0, Math.PI * 2); ctx.fill();
    if (o.arm.note) { ctx.save(); ctx.translate(tx, ty - 0.08 * u); ctx.rotate(Math.sin(t * 6) * 0.2); ctx.fillStyle = '#a58ad8'; ctx.fillRect(-0.1 * u, -0.05 * u, 0.2 * u, 0.1 * u); ctx.restore(); }
  }
  // head: turban + sehra, turning
  ctx.save(); ctx.translate((o.turn || 0) * 0.04 * u, top - 0.02 * u); ctx.rotate((o.tilt || 0));
  headSehra(ctx, u * 1.25, t, { lt, turn: o.turn || 0, part: o.part || 0, saff, saff2, gold, glowSelf, push: o.stringsPush || 0 });
  ctx.restore();
  ctx.restore();
}
// the turban + flower curtain at local origin (neck), u px per metre
function headSehra(ctx, u, t, o) {
  const lt = o.lt ?? 1, tn = o.turn || 0, pt = o.part || 0;
  const saff = o.saff || '#e8541e', saff2 = o.saff2 || '#b8361a', gold = o.gold || '#e7b648';
  // face (blank, smooth, no features) — only seen when the strands part
  ctx.fillStyle = dk('#c9beb0', Math.max(lt, 0.6), '#7a8a92'); ctx.beginPath(); ctx.ellipse(tn * 0.03 * u, -0.17 * u, 0.1 * u, 0.135 * u, 0, 0, Math.PI * 2); ctx.fill();
  // safa (turban): pleated dome
  const tg = ctx.createLinearGradient(-0.2 * u, 0, 0.2 * u, 0); tg.addColorStop(0, saff2); tg.addColorStop(0.5 + tn * 0.25, saff); tg.addColorStop(1, saff2);
  ctx.fillStyle = tg; ctx.beginPath(); ctx.moveTo(-0.17 * u, -0.27 * u); ctx.bezierCurveTo(-0.2 * u, -0.5 * u, 0.2 * u, -0.52 * u, 0.17 * u, -0.27 * u); ctx.quadraticCurveTo(0, -0.24 * u, -0.17 * u, -0.27 * u); ctx.fill();
  ctx.strokeStyle = rgba('#000000', 0.2); ctx.lineWidth = Math.max(1, 0.012 * u);
  for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.moveTo(-0.17 * u, -0.29 * u - i * 0.035 * u); ctx.quadraticCurveTo(0, -0.33 * u - i * 0.05 * u, 0.17 * u, -0.3 * u - i * 0.03 * u); ctx.stroke(); }
  // kalgi brooch + feather
  ctx.fillStyle = gold; ctx.beginPath(); ctx.arc(tn * 0.05 * u, -0.38 * u, 0.035 * u, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = dk('#fff6e6', Math.max(lt, 0.5)); ctx.lineWidth = Math.max(1, 0.02 * u); ctx.beginPath(); ctx.moveTo(tn * 0.05 * u, -0.4 * u); ctx.quadraticCurveTo(0.06 * u + tn * 0.05 * u, -0.6 * u, 0.12 * u, -0.66 * u); ctx.stroke();
  D.glow(ctx, tn * 0.05 * u, -0.38 * u, 0.06 * u, 'rgba(255,226,150,A)', 0.7 * Math.max(lt, 0.4));
  // sehra: strands of jasmine with red roses, hung from the turban brim, covering the face down past the chin
  const n = 15;
  for (let i = 0; i < n; i++) {
    const k = i / (n - 1), bx0 = lerp(-0.17, 0.17, k) * u + tn * 0.03 * u;
    let off = 0; const c = (k - 0.5) * 2;                       // parting: middle strands swing apart
    if (pt > 0) off = Math.sign(c || 0.01) * pt * (1 - Math.min(1, Math.abs(c))) * 0.14 * u;
    const len = (0.42 + 0.06 * Math.sin(i * 1.7)) * u, sway = Math.sin(t * 1.4 + i * 0.6) * 0.008 * u + (o.push || 0) * Math.sin(t * 3 + i) * 0.02 * u;
    const nb = 13;
    for (let b = 0; b < nb; b++) {
      const bk = b / nb, bx = bx0 + off * bk + sway * bk, by = -0.27 * u + bk * len;
      const rose = (b + i) % 5 === 0;
      ctx.fillStyle = rose ? dk('#d01c34', Math.max(lt, 0.4)) : dk(b % 2 ? '#fffaf0' : '#f0ecd8', Math.max(lt, o.glowSelf ?? 0.35), '#6a7e88');
      ctx.beginPath(); ctx.ellipse(bx, by, (rose ? 0.016 : 0.011) * u, (rose ? 0.016 : 0.015) * u, 0, 0, Math.PI * 2); ctx.fill();
    }
    if (i % 3 === 0) { ctx.strokeStyle = rgba('#ffd870', 0.5 * Math.max(lt, 0.3)); ctx.lineWidth = Math.max(0.8, 0.004 * u); ctx.beginPath(); ctx.moveTo(bx0, -0.27 * u); ctx.lineTo(bx0 + off + sway, -0.27 * u + len); ctx.stroke(); }
  }
  // gold brim band
  ctx.fillStyle = gold; ctx.fillRect(-0.18 * u + tn * 0.03 * u, -0.29 * u, 0.36 * u, 0.03 * u);
}

// full procession scene. o: light, carriers (0..1 how many still here; they leave from the back), carrierAway (0..1 walk-off),
// groom opts, kneel, band ('play' 0..1), me (draw you as a bandsman at the front-left), tallBand (final: the thing in the band)
const GZ = 4.4;
function procession(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  lane(ctx, t, { light: lt, curtain: o.curtain ?? lt, bulbs: o.bulbs ?? lt, stringsPush: o.stringsPush });
  const items = [];
  // light-carriers in two files
  for (let i = 0; i < 6; i++) for (const sd of [-1, 1]) {
    const z = 3.3 + i * 1.5 + (sd > 0 ? 0.6 : 0), id = i * 2 + (sd > 0 ? 1 : 0);
    const leaveAt = 1 - (id + 0.5) / 12, away = clamp(((o.carrierAway ?? 0) - leaveAt * 0.85) / 0.2);
    if (away >= 1) continue;
    const on = (o.carrierOn ?? lt) * (1 - clamp(away * 1.6));
    items.push({ z, draw: () => { const [x, y] = P(sd * (2.3 + away * 3.2), 0, z); carrier(ctx, x, y, S(z), t, { light: Math.max(lt, on), on, seed: id, side: -sd, view: away > 0.05 ? 'back' : 'front' }); } });
  }
  // the band at the front, on both sides of the horse
  const bandList = [[-1.55, 3.05, 'trumpet', 1], [1.5, 3.1, 'trumpet', -1], [-0.95, 2.75, 'drum', 1], [0.95, 2.7, 'tuba', 1], [-1.8, 3.8, 'trombone', 1], [1.75, 3.9, 'trumpet', -1]];
  if (o.band !== false) bandList.forEach(([X, z, inst, dir], i) => {
    if (o.meSlot && i === 0) return;
    items.push({ z, draw: () => { const [x, y] = P(X, 0, z); bandsman(ctx, x, y, S(z), t, { light: Math.max(lt, 0.15), inst, dir, seed: i * 1.3, play: o.play ?? 1 }); } });
  });
  if (o.tallBand) items.push({ z: 2.6, draw: () => { const [x, y] = P(-1.15, 0, 2.6); bandsman(ctx, x, y, S(2.6), t, { light: lt, inst: 'trumpet', dir: 1, seed: 9, tall: 4.2, noFace: true, raise: 0.5 }); } });
  if (o.horse !== false) {
    const hz = o.horseZ || GZ, hx = o.horseX || 0;
    items.push({ z: hz, draw: () => {
      const [x, y] = P(hx, 0, hz);
      horse(ctx, x, y, S(hz), t, { light: Math.max(lt, 0.35), kneel: o.kneel || 0, noHead: true });
      if (o.groom !== false) groom(ctx, x, y, S(hz), t, { light: lt, kneel: o.kneel || 0, ...(o.groom || {}) });
      horse(ctx, x, y, S(hz), t, { light: Math.max(lt, 0.35), kneel: o.kneel || 0, headOnly: true });
      if (o.rider) o.rider(ctx, x, y, S(hz));
    } });
  }
  items.sort((a, b) => b.z - a.z).forEach(it => it.draw());
  if (lt > 0.1) dust(ctx, t, 0, 300, 1080, 900, 50, '#ffd9a0', 0.4 * lt, 4);
}

// ---------------------------------------------------------------- close-ups
// the bandmaster's note (2 lines), held in a hand in the street light
function note(ctx, t, o = {}) {
  ctx.save(); ctx.translate(560, 930); ctx.rotate(-0.08 + Math.sin(t * 0.8) * 0.01);
  ctx.fillStyle = 'rgba(0,0,0,0.5)'; ctx.fillRect(-330, -200, 680, 440);
  const pg = ctx.createLinearGradient(-340, 0, 340, 0); pg.addColorStop(0, '#f6ead0'); pg.addColorStop(0.7, '#e6d2aa'); pg.addColorStop(1, '#8a6a48');
  ctx.fillStyle = pg; ctx.beginPath(); ctx.moveTo(-340, -230); ctx.lineTo(330, -215); ctx.lineTo(340, 215); ctx.lineTo(-330, 225); ctx.closePath(); ctx.fill();
  // printed letterhead of the band
  ctx.fillStyle = '#b3141c'; ctx.font = '38px Serif4'; ctx.textAlign = 'center'; ctx.fillText('Shahi Band · Night Booking', 0, -160);
  ctx.strokeStyle = '#b3141c'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(-260, -140); ctx.lineTo(260, -140); ctx.stroke();
  ctx.fillStyle = '#2a1608'; ctx.font = '56px Serif4i'; ctx.textAlign = 'left';
  const a1 = clamp((t - (o.l1 ?? 0)) / 0.25), a2 = clamp((t - (o.l2 ?? 0)) / 0.25);
  ctx.globalAlpha = 0.25 + 0.75 * a1; ctx.fillText('1. Play till he gets down.', -300, -40);
  ctx.globalAlpha = 0.25 + 0.75 * a2; ctx.fillText('2. Never take his money.', -300, 70);
  ctx.globalAlpha = 0.85; ctx.font = '38px Serif4i'; ctx.fillStyle = '#5a3a18'; ctx.fillText('— Masterji', 60, 170);
  ctx.globalAlpha = 1;
  ctx.fillStyle = '#3a2214'; ctx.beginPath(); ctx.ellipse(-330, 130, 60, 36, -0.4, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#c81e2c'; ctx.fillRect(-540, 100, 220, 260); ctx.fillStyle = '#f2bd48'; ctx.fillRect(-540, 110, 220, 14);  // red uniform cuff
  ctx.restore();
}
// your POV: your hands on a brass trumpet, bell pointing up the lane. lt light, blow (0..1 cheeks/shake)
function trumpetPOV(ctx, t, o = {}) {
  const lt = o.light ?? 1, gold = dk('#f2c04a', Math.max(lt, 0.3), '#5a7080'), gold2 = dk('#a87420', Math.max(lt, 0.3), '#2a3a44');
  const sh = Math.sin(t * 9) * 3 * (o.blow ?? 1);
  ctx.save(); ctx.translate(540 + sh, 1500); ctx.rotate(-0.06);
  // tubing loop
  ctx.strokeStyle = gold2; ctx.lineWidth = 46; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-40, 420); ctx.lineTo(-40, -120); ctx.quadraticCurveTo(-40, -260, 90, -260); ctx.quadraticCurveTo(200, -260, 200, -120); ctx.lineTo(200, 120); ctx.stroke();
  ctx.strokeStyle = gold; ctx.lineWidth = 38; ctx.beginPath(); ctx.moveTo(80, 600); ctx.lineTo(80, -560); ctx.stroke();
  // bell
  const bg = ctx.createRadialGradient(80, -700, 20, 80, -700, 220); bg.addColorStop(0, dk('#3a2410', lt)); bg.addColorStop(0.6, gold2); bg.addColorStop(1, gold);
  ctx.fillStyle = gold; ctx.beginPath(); ctx.moveTo(60, -520); ctx.quadraticCurveTo(40, -640, -130, -720); ctx.lineTo(290, -720); ctx.quadraticCurveTo(120, -640, 100, -520); ctx.closePath(); ctx.fill();
  ctx.fillStyle = bg; ctx.beginPath(); ctx.ellipse(80, -720, 210, 46, 0, 0, Math.PI * 2); ctx.fill();
  // valves
  for (let i = 0; i < 3; i++) { ctx.fillStyle = gold2; ctx.fillRect(-10 + i * 70, -80, 54, 260); ctx.fillStyle = dk('#fff2d0', lt); const pr = (o.press && hash(Math.floor(t * 5) + i) < 0.5) ? 14 : 0; ctx.beginPath(); ctx.ellipse(17 + i * 70, -96 + pr, 34, 14, 0, 0, Math.PI * 2); ctx.fill(); }
  if (lt > 0.2) D.glow(ctx, 60, -300, 140, 'rgba(255,230,170,A)', 0.35 * lt);
  ctx.restore();
  // your fingers on the valves + red sleeve with gold cuff
  ctx.save(); ctx.translate(560 + sh, 1500); ctx.rotate(-0.06);
  ctx.fillStyle = dk('#c81e2c', Math.max(lt, 0.3)); ctx.beginPath(); ctx.moveTo(120, 700); ctx.lineTo(260, 40); ctx.lineTo(560, 120); ctx.lineTo(560, 700); ctx.closePath(); ctx.fill();
  ctx.fillStyle = dk('#f2bd48', Math.max(lt, 0.3)); ctx.beginPath(); ctx.moveTo(240, 120); ctx.lineTo(262, 30); ctx.lineTo(560, 110); ctx.lineTo(560, 160); ctx.closePath(); ctx.fill();
  const skin = dk('#7a4a30', Math.max(lt, 0.4), '#3a4a54');
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(230, -10, 120, 90, -0.3, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = skin; ctx.lineWidth = 34; ctx.lineCap = 'round';
  for (let i = 0; i < 3; i++) { const pr = (o.press && hash(Math.floor(t * 5) + i) < 0.5) ? 14 : 0; ctx.beginPath(); ctx.moveTo(170 - i * 10, -40 + i * 10); ctx.quadraticCurveTo(110 - i * 70, -130 + pr, -3 + i * 70 - 70 + 70, -100 + pr); ctx.stroke(); }
  ctx.restore();
}
// extreme close-up of the head: turban + sehra filling the frame. o: turn, part, light
function sehraClose(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  ctx.save(); ctx.translate(540, 1250);
  headSehra(ctx, 2600, t, { lt, turn: o.turn || 0, part: o.part || 0, saff: dk('#e8541e', Math.max(lt, 0.45)), saff2: dk('#b8361a', Math.max(lt, 0.45)), gold: dk('#e7b648', Math.max(lt, 0.45)), glowSelf: 0.5 });
  ctx.restore();
}
// a lavender 100 note (stylised)
function money(ctx, x, y, s, rot) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  ctx.fillStyle = '#b9a2e0'; ctx.fillRect(-150, -68, 300, 136);
  ctx.strokeStyle = '#7a62b0'; ctx.lineWidth = 4; ctx.strokeRect(-140, -58, 280, 116);
  ctx.fillStyle = '#5e468e'; ctx.font = '54px Serif4'; ctx.textAlign = 'center'; ctx.fillText('100', 70, 20);
  ctx.globalAlpha = 0.4; ctx.beginPath(); ctx.arc(-70, 0, 40, 0, Math.PI * 2); ctx.fill(); ctx.globalAlpha = 1;
  ctx.restore();
}
// his long pale hand (from a cream sleeve that comes from off-frame). ang = direction the arm comes from
function longHand(ctx, x, y, ang, s, t, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s);
  const g = ctx.createLinearGradient(-50, 0, 50, 0); g.addColorStop(0, '#b8a27a'); g.addColorStop(0.5, '#f1e2bc'); g.addColorStop(1, '#b8a27a');
  ctx.fillStyle = g; ctx.fillRect(-55, -1900, 110, 1700);
  ctx.fillStyle = '#e7b648'; ctx.fillRect(-58, -230, 116, 34);
  ctx.fillStyle = '#c4bcb2'; ctx.beginPath(); ctx.ellipse(0, -120, 48, 90, 0, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = '#c4bcb2'; ctx.lineCap = 'round'; ctx.lineWidth = 17;
  for (let f = 0; f < 4; f++) { const fx = -30 + f * 20, L = 260 - Math.abs(f - 1.5) * 26; ctx.beginPath(); ctx.moveTo(fx, -40); ctx.quadraticCurveTo(fx + 8, L * 0.5, fx - (o.grip ?? 0.4) * 50, L + Math.sin(t * 3 + f) * 5); ctx.stroke(); }
  if (o.note) money(ctx, -20, 250, 1.1, 0.3 + Math.sin(t * 5) * 0.05);
  ctx.restore();
}

module.exports = { lane, procession, carrier, bandsman, horse, groom, headSehra, note, trumpetPOV, sehraClose, money, longHand, P, S, GZ, dk };
