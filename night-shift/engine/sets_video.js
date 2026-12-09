// NIGHT SHIFT S3 Ep 8 (SEASON FINALE) — the wedding video. Two worlds:
//  1) the TAPES: the wedding stage of S2 Ep 8 (sets_photo.js: hall, family on the stage, the man taller than the backdrop), re-coloured
//     per year (each tape a different family, the same man), with a camcorder VHS look (date stamp, PLAY / PAUSE / FF, tracking band).
//     The man can stand behind the couple (classic) or step closer, stooping his long neck so his face hangs towards the lens.
//  2) the STUDIO: a small, bright "video mixing" shop: mint wall, tube light, painted sign, framed wedding photos, a shelf of tapes,
//     a beige CRT with a marigold garland on top, two VCRs, the edit controller; you in a khaki shirt in the chair.
const D = require('./draw');
const L = require('./look4');
const X = require('./sets_photo');
const Wd8 = require('./sets_wedding');
const { clamp, lerp, E, hash } = D;
const { mix, rgba } = L;

const DARK = '#0b141a';
const dk = (c, lt) => mix(c, DARK, (1 - lt) * 0.9);

// ---------------------------------------------------------------- the tapes
const YEARS = {
  1996: { pal: ['#f2a20c', '#e0287a', '#eae0c8', '#1f8a9a', null, null, '#7a2a9a', '#2e7d4a', '#2a8ad8', '#ff7a1c'], tint: ['#ffa24a', 0.2], date: 'DEC 12 1996', time: 'PM 8:14' },
  2004: { pal: ['#2a8ad8', '#ff7a1c', '#f3e6c4', '#b3168a', null, null, '#1f9a6a', '#d8a20c', '#e0287a', '#3a5ad0'], tint: ['#ff5aa0', 0.12], date: 'NOV 21 2004', time: 'PM 9:02' },
  2011: { pal: ['#d81b72', '#2fae5e', '#e8d0a0', '#ff9d1c', null, null, '#2a6ad8', '#b3161e', '#f2c20c', '#7a2a9a'], tint: ['#5ab8ff', 0.1], date: 'JAN 30 2011', time: 'PM 7:40' },
  2019: { pal: ['#ff7a1c', '#7a2a9a', '#f3e6c4', '#e0287a', null, null, '#f0b443', '#1f8a9a', '#2fae5e', '#d81b72'], tint: null, date: 'FEB 03 2019', time: 'PM 8:55' },
  2026: { pal: ['#f2a20c', '#ff4a8a', '#eae0c8', '#2fae5e', null, null, '#ff7a1c', '#2a6ad8', '#e0287a', '#b3168a'], tint: ['#ffb060', 0.06], date: 'DEC 12 2026', time: 'PM 9:31' },
  2027: { pal: ['#2fae5e', '#ff7a1c', '#f3e6c4', '#d81b72', null, null, '#1f8a9a', '#f0b443', '#7a2a9a', '#2a8ad8'], tint: ['#ffb060', 0.04], date: 'FEB 14 2027', time: 'PM 8:20' },
};
function withFam(year, fn) {
  const Y = YEARS[year] || YEARS[1996], F = X.FAM, old = F.map(f => f.col);
  Y.pal.forEach((c, i) => { if (c) F[i].col = c; });
  try { fn(); } finally { old.forEach((c, i) => { F[i].col = c; }); }
}

// his (or your) head at (hx, hy), radius hr. o: turn 0 = faces camera .. 1 = back of the head; grin 0..1; look; eyes (open 0..1);
// you (your scared face); glow (red eye glow); lt
function headDraw(ctx, hx, hy, hr, t, o = {}) {
  const lt = o.lt ?? 1, you = !!o.you, skin = o.skin || dk(you ? '#8a5638' : '#b5aba0', lt), hair = dk('#0b0807', lt);
  const turn = clamp(o.turn || 0), phi = turn * Math.PI, cs = Math.cos(phi), sn = Math.sin(phi);
  const rx = hr * 0.86, ry = hr * 1.12;
  ctx.save(); ctx.translate(hx, hy); ctx.rotate(o.tilt || 0);
  const clip = () => { ctx.beginPath(); ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2); };
  ctx.fillStyle = skin; clip(); ctx.fill();
  const sh = ctx.createLinearGradient(-rx, 0, rx, 0); sh.addColorStop(0, 'rgba(0,0,0,0.35)'); sh.addColorStop(0.55, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,0.25)');
  ctx.fillStyle = sh; clip(); ctx.fill();
  ctx.save(); clip(); ctx.clip();
  // features (only while the face is towards us): slide left + squash as the head turns away
  if (cs > 0.02) {
    ctx.save(); ctx.translate(-sn * rx * 0.75, 0); ctx.scale(cs, 1);
    const lk = (o.look || 0) * hr * 0.1, op = o.eyes ?? 1;
    if (you) {
      for (const s of [-1, 1]) { ctx.fillStyle = '#f3ece2'; ctx.beginPath(); ctx.ellipse(s * hr * 0.33, -hr * 0.02, hr * 0.2, hr * 0.17 * op, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#120804'; ctx.beginPath(); ctx.arc(s * hr * 0.33 + lk, -hr * 0.02, hr * 0.08, 0, Math.PI * 2); ctx.fill(); }
      ctx.strokeStyle = 'rgba(20,8,4,0.9)'; ctx.lineWidth = hr * 0.06; for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(s * hr * 0.18, -hr * 0.3); ctx.lineTo(s * hr * 0.5, -hr * 0.38); ctx.stroke(); }
      ctx.fillStyle = '#2a0e08'; ctx.beginPath(); ctx.ellipse(0, hr * 0.52, hr * 0.16, hr * (0.12 + 0.14 * (o.mouth ?? 1)), 0, 0, Math.PI * 2); ctx.fill();
    } else {
      for (const s of [-1, 1]) {
        ctx.fillStyle = '#0a0606'; ctx.beginPath(); ctx.ellipse(s * hr * 0.32 + lk, -hr * 0.02, hr * (0.09 + 0.05 * (o.wide || 0)), hr * (0.12 + 0.06 * (o.wide || 0)) * op, 0, 0, Math.PI * 2); ctx.fill();
        if (o.glow) { D.glow(ctx, s * hr * 0.32 + lk, -hr * 0.02, hr * 0.35, 'rgba(255,40,40,A)', o.glow); ctx.fillStyle = rgba('#ffe0d0', o.glow); ctx.beginPath(); ctx.arc(s * hr * 0.32 + lk, -hr * 0.04, hr * 0.03, 0, Math.PI * 2); ctx.fill(); }
      }
      const g = clamp(o.grin || 0), r = hr * 0.62 * (1 + 0.22 * g), a0 = lerp(0.16, 0.06, g) * Math.PI, a1 = lerp(0.84, 0.94, g) * Math.PI;
      if (g > 0.05) { // open grin: a dark crescent with a strip of teeth
        ctx.fillStyle = 'rgba(30,6,6,0.95)'; ctx.beginPath(); ctx.arc(0, hr * 0.1, r, a0, a1); ctx.arc(0, hr * 0.1 - r * 0.25 * g, r * 0.92, a1, a0, true); ctx.closePath(); ctx.fill();
        ctx.save(); ctx.clip(); ctx.fillStyle = rgba('#f4eee2', 0.95); ctx.beginPath(); ctx.arc(0, hr * 0.1 - r * 0.05, r * 0.97, a0, a1); ctx.arc(0, hr * 0.1 - r * 0.2 * g, r * 0.93, a1, a0, true); ctx.fill(); ctx.restore();
      }
      ctx.strokeStyle = 'rgba(30,10,8,0.9)'; ctx.lineWidth = hr * 0.09; ctx.beginPath(); ctx.arc(0, hr * 0.1, r, a0, a1); ctx.stroke();
      ctx.lineWidth = hr * 0.05; for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(s * r * 0.97, hr * 0.45 - g * hr * 0.2); ctx.lineTo(s * r * 1.1, hr * 0.33 - g * hr * 0.2); ctx.stroke(); }
    }
    ctx.restore();
  }
  // the back of the head: a hair "cap" slides across as he turns away
  if (turn > 0.01) { ctx.fillStyle = hair; ctx.beginPath(); ctx.ellipse(rx * 2.05 * (1 - turn), -hr * 0.05, rx * 1.02, ry * 1.02, 0, 0, Math.PI * 2); ctx.fill();
    if (turn > 0.75) { // the back of a real head: a crown whorl, strands, the nape
      const a = clamp((turn - 0.75) / 0.25); ctx.strokeStyle = rgba('#5a4636', 0.7 * a); ctx.lineWidth = hr * 0.04;
      ctx.beginPath(); ctx.arc(hr * 0.05, -hr * 0.45, hr * 0.12, 0, Math.PI * 1.6); ctx.stroke();
      for (let i = -3; i <= 3; i++) { ctx.beginPath(); ctx.moveTo(hr * 0.05 + i * hr * 0.04, -hr * 0.35); ctx.quadraticCurveTo(i * hr * 0.2, hr * 0.1, i * hr * 0.25, hr * 0.7); ctx.stroke(); }
      ctx.fillStyle = rgba('#9a8e80', a); ctx.beginPath(); ctx.ellipse(0, ry * 0.98, rx * 0.45, ry * 0.2, 0, Math.PI, 0); ctx.fill(); }
    if (turn > 0.15 && turn < 0.9) { ctx.fillStyle = mix(skin.startsWith('#') ? skin : '#b5aba0', '#3a2a20', 0.3); ctx.beginPath(); ctx.ellipse(rx * 2.05 * (1 - turn) - rx * 0.95, hr * 0.05, rx * 0.16, hr * 0.26, 0, 0, Math.PI * 2); ctx.fill(); } }
  ctx.restore();
  if (turn > 0.75) { ctx.fillStyle = skin; for (const e of [-1, 1]) { ctx.beginPath(); ctx.ellipse(e * rx * 1.02, hr * 0.05, rx * 0.15, hr * 0.26, 0, 0, Math.PI * 2); ctx.fill(); } }
  // neat side-parted hair on top
  ctx.fillStyle = hair; ctx.beginPath(); ctx.moveTo(-rx * 1.05, -hr * 0.05); ctx.bezierCurveTo(-rx * 1.16, -hr * 1.35, rx * 1.16, -hr * 1.35, rx * 1.05, -hr * 0.15); ctx.quadraticCurveTo(hr * 0.2, -hr * 0.7, -rx * 1.05, -hr * 0.05); ctx.fill();
  ctx.restore();
}

// HIM (or YOU): feet (x, y), height h (feet to the top of a normal head). o: lt, legs, hands ('shoulders'|'down'), head {x, y, r}
// (a stooped head on a bending neck), turn, grin, look, eyes, glow, you (your face + khaki shirt), vest (him in your khaki shirt)
function man(ctx, x, y, h, t, o = {}) {
  const lt = o.lt ?? 1, u = h / 100, you = !!o.you, kh = you || o.vest;
  const suit = dk(kh ? '#8a7a52' : '#4a1420', lt), suit2 = dk(kh ? '#6a5c3a' : '#2a0a10', lt);
  const shirt = dk(kh ? '#2b2a33' : '#e3a53c', lt), skin = dk(you ? '#8a5638' : '#b5aba0', lt);
  const shY = y - 80 * u, breathe = Math.sin(t * 1.2) * 0.3 * u;
  ctx.save();
  if (o.legs) {
    ctx.fillStyle = dk(kh ? '#3b3a44' : '#efe6d6', lt);
    for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(x + s * 0.8 * u, y - 31 * u); ctx.lineTo(x + s * 6.4 * u, y - 31 * u); ctx.lineTo(x + s * 4.6 * u, y - 1 * u); ctx.lineTo(x + s * 1.8 * u, y - 1 * u); ctx.closePath(); ctx.fill(); }
    ctx.fillStyle = dk('#2a1408', lt); for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(x + s * 3.6 * u, y - 0.6 * u, 3.2 * u, 1.3 * u, 0, 0, Math.PI * 2); ctx.fill(); }
    ctx.fillStyle = 'rgba(0,0,0,0.3)'; ctx.beginPath(); ctx.ellipse(x, y, 13 * u, 2 * u, 0, 0, Math.PI * 2); ctx.fill();
  }
  // long body (achkan / shirt), narrow and too long
  const g = ctx.createLinearGradient(x - 8 * u, 0, x + 8 * u, 0); g.addColorStop(0, suit2); g.addColorStop(0.5, suit); g.addColorStop(1, suit2);
  ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(x - 9.5 * u, shY + 1.5 * u + breathe); ctx.lineTo(x - 7 * u, y - 30 * u); ctx.lineTo(x + 7 * u, y - 30 * u); ctx.lineTo(x + 9.5 * u, shY + 1.5 * u + breathe);
  ctx.quadraticCurveTo(x, shY - 2.5 * u, x - 9.5 * u, shY + 1.5 * u + breathe); ctx.fill();
  ctx.fillStyle = shirt; ctx.beginPath(); ctx.moveTo(x - 1.6 * u, shY); ctx.lineTo(x, shY + 14 * u); ctx.lineTo(x + 1.6 * u, shY); ctx.fill();
  if (kh) { ctx.strokeStyle = dk('#4a3e24', lt); ctx.lineWidth = 0.5 * u; for (const s of [-1, 1]) ctx.strokeRect(x + s * 3.6 * u - 2 * u, shY + 10 * u, 4 * u, 4.5 * u);
    ctx.fillStyle = dk('#e8e0cc', lt); for (let i = 0; i < 6; i++) { ctx.beginPath(); ctx.arc(x, shY + 6 * u + i * 7 * u, 0.45 * u, 0, Math.PI * 2); ctx.fill(); } }
  else { ctx.fillStyle = dk('#e3a53c', lt); for (let i = 0; i < 9; i++) { ctx.beginPath(); ctx.arc(x + 0.2 * u, shY + 4 * u + i * 4.5 * u, 0.5 * u, 0, Math.PI * 2); ctx.fill(); }
    // the old camera on its strap (the last photographer)
    ctx.strokeStyle = dk('#c9a46a', lt); ctx.lineWidth = 0.55 * u; ctx.beginPath(); ctx.moveTo(x - 4.5 * u, shY + 1 * u); ctx.lineTo(x - 2.5 * u, shY + 17 * u); ctx.moveTo(x + 4.5 * u, shY + 1 * u); ctx.lineTo(x + 2.5 * u, shY + 17 * u); ctx.stroke();
    ctx.fillStyle = dk('#18161a', lt); D.rrect(ctx, x - 4 * u, shY + 16 * u, 8 * u, 5.2 * u, 0.8 * u); ctx.fill();
    ctx.fillStyle = dk('#3a3a44', lt); ctx.beginPath(); ctx.arc(x, shY + 18.8 * u, 1.9 * u, 0, Math.PI * 2); ctx.fill(); }
  // arms: long and jointed; hands on the couple's shoulders, or hanging to the knees
  for (const s of [-1, 1]) {
    const sx = x + s * 8.6 * u, sy = shY + 1.5 * u + breathe;
    let hx, hy, ex, ey;
    if (o.hands === 'shoulders') { const [bx, by] = [s < 0 ? X.BRIDE.x : X.GROOM.x, X.STAGE_FEET - (s < 0 ? X.BRIDE.h : X.GROOM.h) * 0.79]; hx = bx + s * 2; hy = by - 4; ex = x + s * 15 * u; ey = shY + 26 * u + Math.sin(t * 0.9 + s) * 0.4 * u; }
    else { hx = x + s * 10 * u; hy = y - 28 * u + Math.sin(t * 1.3 + s) * 0.5 * u; ex = x + s * 12.5 * u; ey = shY + 30 * u; }
    ctx.strokeStyle = suit2; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.lineWidth = 3.1 * u;
    ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(ex, ey); ctx.lineTo(hx, hy - 3 * u); ctx.stroke();
    ctx.strokeStyle = skin; ctx.lineWidth = 0.9 * u;
    for (let f = -2; f <= 1; f++) { ctx.beginPath(); ctx.moveTo(hx + f * 0.8 * u, hy - 3 * u); ctx.quadraticCurveTo(hx + f * 1.1 * u - s * 1.5 * u, hy + 1 * u, hx + f * 0.9 * u - s * 0.5 * u, hy + 4.5 * u + Math.abs(f) * 0.3 * u); ctx.stroke(); }
    ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(hx, hy - 3.5 * u, 1.7 * u, 2.2 * u, 0, 0, Math.PI * 2); ctx.fill();
  }
  // neck + head: upright, or bending forward so the head hangs towards the lens
  const hr = 5.4 * u * (o.head && o.head.r ? o.head.r : 1);
  let hx = x, hy = shY - 10 * u - hr * 1.05;
  if (o.head) {
    hx = o.head.x ?? x; hy = o.head.y ?? hy;
    const nw = 4.3 * u, side = o.side ?? 1, p = [[x, shY + 1 * u], [x + side * 1 * u, shY - 7 * u], [hx + side * hr * 1.3, hy - hr * 1.9], [hx + side * hr * 0.25, hy - hr * 0.75]];
    ctx.strokeStyle = skin; ctx.lineWidth = nw; ctx.lineCap = 'butt';
    ctx.beginPath(); ctx.moveTo(p[0][0], p[0][1]); ctx.bezierCurveTo(p[1][0], p[1][1], p[2][0], p[2][1], p[3][0], p[3][1]); ctx.stroke();
    ctx.strokeStyle = 'rgba(0,0,0,0.25)'; ctx.lineWidth = nw * 0.35; ctx.beginPath(); ctx.moveTo(p[0][0] + nw * 0.3, p[0][1]); ctx.bezierCurveTo(p[1][0] + nw * 0.3, p[1][1], p[2][0] + nw * 0.3, p[2][1], p[3][0] + nw * 0.3, p[3][1]); ctx.stroke();
  } else { ctx.fillStyle = skin; ctx.beginPath(); ctx.moveTo(x - 2 * u, shY + 1 * u); ctx.lineTo(x - 1.7 * u, shY - 10 * u); ctx.lineTo(x + 1.7 * u, shY - 10 * u); ctx.lineTo(x + 2 * u, shY + 1 * u); ctx.fill(); }
  headDraw(ctx, hx, hy, hr, t, { ...o, skin, lt });
  ctx.restore();
}

// where he stands on a tape. c: 0 behind the couple, 1 the stage front, 2 in the aisle (stooped), 3 nearest (stooped), up to 4 = his
// face fills the lens. Returns the man() arguments.
function pose(c) {
  if (c <= 0) return { x: 540, y: 995, h: 830, behind: true, hands: 'shoulders' };
  if (c <= 1) return { x: 560, y: 1062, h: 930, legs: true, hands: 'down' };
  if (c <= 2) return { x: 540, y: 1330, h: 1250, legs: true, hands: 'down', head: { x: 545, y: 300, r: 1.15 } };
  const k = clamp(c - 3);
  const h = lerp(1800, 4200, k * k);
  return { x: 560, y: lerp(1720, 3900, k * k), h, legs: true, hands: 'down', head: { x: lerp(560, 540, k), y: lerp(440, 560, k), r: lerp(1.2, 1.55, k) } };
}

// one frame of a wedding video, in stage-world coords. o: year, light, man {c, turn, grin, look, eyes, glow, you, tilt} (false = none),
// freeze (family/hall time when the tape is paused)
function tape(ctx, t, o = {}) {
  const Y = YEARS[o.year || 1996], lt = o.light ?? 1, ft = o.freeze ?? t, m = o.man;
  withFam(o.year || 1996, () => {
    Wd8.hall(ctx, ft, { light: lt, guests: 1, band: false, chand: 1 });
    const P = m ? { ...pose(m.c || 0), ...(m.at || {}) } : null;
    const drawMan = () => man(ctx, P.x, P.y, P.h, t, { lt, legs: P.legs, hands: P.hands, head: P.head, ...m });
    if (P && P.behind) drawMan();
    X.FAM.forEach((f, i) => X.relative(ctx, f, ft, { lt, look: o.famLook ?? 0, blink: !o.freeze && ((ft * 0.7 + hash(i) * 3) % 3) < 0.08 }));
    if (P && !P.behind) drawMan();
  });
  if (Y.tint) { ctx.save(); ctx.globalCompositeOperation = 'soft-light'; ctx.fillStyle = rgba(Y.tint[0], Y.tint[1] * 3); ctx.fillRect(-600, -500, 2280, 3000); ctx.restore(); }
}

// drawn transport icons (the mono font has no ▶ / ❙❙): kind 'play' | 'pause' | 'ff', left edge x, baseline y, cap height sz
function glyph(ctx, kind, x, y, sz) {
  ctx.beginPath();
  const tri = (x0) => { ctx.moveTo(x0, y - sz); ctx.lineTo(x0 + sz * 0.85, y - sz / 2); ctx.lineTo(x0, y); ctx.closePath(); };
  if (kind === 'play') tri(x);
  else if (kind === 'ff') { tri(x); tri(x + sz * 0.8); }
  else { ctx.rect(x, y - sz, sz * 0.3, sz); ctx.rect(x + sz * 0.5, y - sz, sz * 0.3, sz); }
  ctx.fill();
}
// camcorder VHS overlay over the rect (x, y, w, h) in the current coords. o: year, mode ('play'|'pause'|'ff'), noise 0..1, t
function vhs(ctx, t, x, y, w, h, o = {}) {
  const s = w / 1080, Y = YEARS[o.year || 1996];
  ctx.save(); ctx.beginPath(); ctx.rect(x, y, w, h); ctx.clip();
  // scanlines
  ctx.fillStyle = 'rgba(0,0,0,0.11)'; for (let yy = y; yy < y + h; yy += 6 * s) ctx.fillRect(x, yy, w, 2.2 * s);
  // tracking band (rolls slowly; fixed + jittery when paused; many fast bands on FF)
  const band = (by, bh, a) => { for (let i = 0; i < 70; i++) { const r1 = hash(i * 3.3 + Math.floor(t * 30) * 7.1 + by), r2 = hash(i * 5.7 + Math.floor(t * 30) * 3.9); ctx.fillStyle = `rgba(255,255,255,${a * (0.3 + 0.7 * r2)})`; ctx.fillRect(x + r1 * w, by + r2 * bh, (20 + r2 * 140) * s, (2 + r1 * 3) * s); } ctx.fillStyle = `rgba(255,255,255,${a * 0.12})`; ctx.fillRect(x, by, w, bh); };
  if (o.mode === 'pause') band(y + h * 0.8 + Math.sin(t * 40) * 3 * s, 34 * s, 0.6);
  else if (o.mode === 'ff') { for (let k = 0; k < 3; k++) band(y + ((t * 1.9 + k * 0.33) % 1) * h, 40 * s, 0.7); }
  else band(y + ((t * 0.17 + (o.seed || 0)) % 1.25) * h - 0.1 * h, 26 * s, 0.35);
  if (o.noise) { for (let i = 0; i < 260; i++) { const r1 = hash(i * 1.7 + Math.floor(t * 30) * 13.1), r2 = hash(i * 9.1 + Math.floor(t * 30) * 2.3), r3 = hash(i * 4.4 + Math.floor(t * 30)); ctx.fillStyle = `rgba(${r3 > 0.5 ? 255 : 30},${r3 > 0.5 ? 255 : 30},${r3 > 0.5 ? 255 : 30},${o.noise * (0.5 + 0.5 * r3)})`; ctx.fillRect(x + r1 * w, y + r2 * h, (30 + r3 * 200) * s, (4 + r2 * 10) * s); }
    ctx.fillStyle = `rgba(120,120,130,${o.noise * 0.6})`; ctx.fillRect(x, y, w, h); }
  // labels: mode top-left, date stamp bottom-right (classic camcorder orange)
  ctx.textBaseline = 'alphabetic'; ctx.shadowColor = 'rgba(0,0,0,0.9)'; ctx.shadowBlur = 0; ctx.shadowOffsetX = 4 * s; ctx.shadowOffsetY = 4 * s;
  const mode = o.mode || 'play', lab = mode === 'pause' ? 'PAUSE' : mode === 'ff' ? 'FF' : 'PLAY';
  if (mode !== 'none' && (mode !== 'pause' || Math.floor(t * 2.5) % 2 === 0)) { ctx.font = `${62 * s}px Mono700`; ctx.textAlign = 'left'; ctx.fillStyle = mode === 'pause' ? '#ffe14a' : '#f4f4f4';
    const ly = y + (o.labY || 150) * s, tw = ctx.measureText(lab).width; ctx.fillText(lab, x + 64 * s, ly); glyph(ctx, mode, x + 64 * s + tw + 24 * s, ly, 44 * s); }
  ctx.font = `${58 * s}px Mono700`; ctx.textAlign = 'right'; ctx.fillStyle = '#ffb02e';
  ctx.fillText(Y.time, x + w - 60 * s, y + h - (o.dateY || 170) * s - 70 * s); ctx.fillText(Y.date, x + w - 60 * s, y + h - (o.dateY || 170) * s);
  ctx.restore();
}

// ---------------------------------------------------------------- the studio
const SCR = { x: 262, y: 520, w: 556, h: 417 };          // the CRT's picture (studio-world px)
// the tape world mapped into the CRT: window centre (cx, cy), width ww
function onScreen(o = {}) {
  const cx = o.cx ?? 540, cy = o.cy ?? 560, ww = o.ww ?? 1080;
  return (ctx, sw, sh, t) => { ctx.save(); ctx.translate(sw / 2, sh / 2); const z = sw / ww; ctx.scale(z, z); ctx.translate(-cx, -cy); tape(ctx, t, o.tape || {}); ctx.restore();
    if (o.palm) palm(ctx, t, o.palm, sw, sh);
    vhs(ctx, t, 0, 0, sw, sh, { year: (o.tape || {}).year, mode: o.mode || 'play', noise: o.noise || 0, labY: 170, dateY: 120 }); };
}
function crt(ctx, t, o = {}) {
  const lt = o.light ?? 1, on = o.on ?? 1;
  const { x, y, w, h } = SCR;
  // casing: a deep beige box (back shading on the sides)
  ctx.fillStyle = dk('#a89c80', lt); D.rrect(ctx, x - 70, y - 60, w + 140, h + 150, 46); ctx.fill();
  const cg = ctx.createLinearGradient(0, y - 60, 0, y + h + 90); cg.addColorStop(0, dk('#e6dcc2', lt)); cg.addColorStop(1, dk('#c9bd9e', lt));
  ctx.fillStyle = cg; D.rrect(ctx, x - 56, y - 48, w + 112, h + 128, 40); ctx.fill();
  ctx.fillStyle = dk('#26262a', lt); D.rrect(ctx, x - 18, y - 16, w + 36, h + 32, 30); ctx.fill();
  // speaker grille + knobs + power LED
  ctx.fillStyle = dk('#8a7e64', lt); for (let i = 0; i < 9; i++) ctx.fillRect(x + 30 + i * 22, y + h + 36, 10, 34);
  for (let i = 0; i < 3; i++) { ctx.fillStyle = dk('#5a5448', lt); ctx.beginPath(); ctx.arc(x + w - 40 - i * 60, y + h + 52, 16, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = on > 0.5 ? '#ff3a2a' : '#3a1010'; ctx.beginPath(); ctx.arc(x + w - 230, y + h + 52, 6, 0, Math.PI * 2); ctx.fill();
  if (on > 0.5) D.glow(ctx, x + w - 230, y + h + 52, 22, 'rgba(255,60,40,A)', 0.6);
  // the picture
  ctx.save(); ctx.beginPath(); D.rrect(ctx, x, y, w, h, 22); ctx.clip(); ctx.translate(x, y);
  if (on > 0.02 && o.screen) { o.screen(ctx, w, h, t); if (on < 1) { ctx.fillStyle = `rgba(0,0,0,${1 - on})`; ctx.fillRect(0, 0, w, h); } }
  else { ctx.fillStyle = '#121416'; ctx.fillRect(0, 0, w, h); }
  // tube curvature: dark corners, glass glare
  const vg = ctx.createRadialGradient(w / 2, h / 2, h * 0.35, w / 2, h / 2, w * 0.68); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, w, h);
  const gl = ctx.createLinearGradient(0, 0, w, h); gl.addColorStop(0, 'rgba(255,255,255,0.14)'); gl.addColorStop(0.35, 'rgba(255,255,255,0)'); ctx.fillStyle = gl; ctx.fillRect(0, 0, w, h);
  ctx.restore();
  // a marigold garland draped over the top of the set (shops do this in wedding season)
  for (let i = 0; i <= 30; i++) { const k = i / 30, gx = lerp(x - 60, x + w + 60, k), gy = y - 58 + Math.sin(k * Math.PI * 2) * 14 + (k < 0.05 || k > 0.95 ? 40 : 0); ctx.fillStyle = dk(i % 3 ? '#ff9d1c' : '#ffc23a', lt); ctx.beginPath(); ctx.arc(gx, gy, 13, 0, Math.PI * 2); ctx.fill(); }
  for (const s of [0, 1]) for (let i = 0; i < 6; i++) { ctx.fillStyle = dk(i % 2 ? '#ff9d1c' : '#ffc23a', lt); ctx.beginPath(); ctx.arc(s ? x + w + 64 : x - 64, y - 30 + i * 24, 12, 0, Math.PI * 2); ctx.fill(); }
}
// the whole room. o: light (tube), on (CRT), screen (fn), chair ('you'|'empty'|'him'|false), you {look} , him {turn, grin}, glowCol
function studio(ctx, t, o = {}) {
  const lt = o.light ?? 1, on = o.on ?? 1;
  // wall: mint shop paint, lit from the tube above
  const wg = ctx.createLinearGradient(0, -200, 0, 1250); wg.addColorStop(0, dk('#7ad6c2', lt)); wg.addColorStop(1, dk('#3e9e8e', lt));
  ctx.fillStyle = wg; ctx.fillRect(-500, -500, 2080, 1750);
  // the tube light
  ctx.fillStyle = dk('#d8d8d0', lt); ctx.fillRect(320, 92, 440, 22); ctx.fillStyle = lt > 0.5 ? '#ffffff' : '#3a4448'; D.rrect(ctx, 330, 100, 420, 16, 8); ctx.fill();
  if (lt > 0.05) { D.glow(ctx, 540, 108, 260, 'rgba(240,255,250,A)', 0.55 * lt); D.glow(ctx, 540, 108, 600, 'rgba(220,255,240,A)', 0.18 * lt); }
  // painted shop sign
  ctx.save(); ctx.translate(540, 250); ctx.rotate(-0.01);
  ctx.fillStyle = dk('#ffd23a', lt); D.rrect(ctx, -330, -78, 660, 150, 10); ctx.fill(); ctx.strokeStyle = dk('#c81a30', lt); ctx.lineWidth = 8; D.rrect(ctx, -318, -66, 636, 126, 8); ctx.stroke();
  ctx.fillStyle = dk('#c81a30', lt); ctx.textAlign = 'center'; ctx.font = '66px Osw700'; ctx.fillText('LUCKY VIDEO MIXING', 0, 8);
  ctx.fillStyle = dk('#1a4a8a', lt); ctx.font = '30px Osw600'; ctx.fillText('SHAADI  ·  BIRTHDAY  ·  VHS TO DVD', 0, 52);
  ctx.restore();
  // shelf of tapes (left)
  for (let r = 0; r < 3; r++) { const sy = 400 + r * 170; ctx.fillStyle = dk('#7a4a22', lt); ctx.fillRect(-60, sy + 120, 300, 16);
    for (let i = 0; i < 9; i++) { const tx = -40 + i * 30; ctx.fillStyle = dk('#16161a', lt); ctx.fillRect(tx, sy, 26, 120); ctx.fillStyle = dk('#f2ead6', lt); ctx.fillRect(tx + 4, sy + 14, 18, 70);
      ctx.fillStyle = dk(['#c81a30', '#1a4a8a', '#2e7d4a'][(i + r) % 3], lt); ctx.fillRect(tx + 6, sy + 22 + (i % 3) * 14, 14, 6); } }
  // framed wedding photos (right): every couple has a tall dark figure behind them
  for (const [fx, fy, fw, fh] of [[880, 360, 170, 220], [870, 620, 190, 140]]) {
    ctx.fillStyle = dk('#c99a3a', lt); ctx.fillRect(fx - 10, fy - 10, fw + 20, fh + 20); ctx.fillStyle = dk('#f1e2c4', lt); ctx.fillRect(fx, fy, fw, fh);
    ctx.fillStyle = dk('#e9b8a0', lt); ctx.fillRect(fx + 6, fy + 6, fw - 12, fh - 12);
    ctx.fillStyle = dk('#4a1420', lt); ctx.fillRect(fx + fw / 2 - 7, fy + 14, 14, fh * 0.75); ctx.beginPath(); ctx.arc(fx + fw / 2, fy + 18, 9, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = dk('#b3161e', lt); ctx.beginPath(); ctx.ellipse(fx + fw / 2 - 22, fy + fh - 34, 18, 30, 0, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = dk('#f3e6c4', lt); ctx.beginPath(); ctx.ellipse(fx + fw / 2 + 22, fy + fh - 34, 18, 32, 0, 0, Math.PI * 2); ctx.fill(); }
  // calendar
  ctx.fillStyle = dk('#fbf6ee', lt); ctx.fillRect(40, 900, 170, 210); ctx.fillStyle = dk('#c81a30', lt); ctx.fillRect(40, 900, 170, 46);
  ctx.fillStyle = dk('#fbf6ee', lt); ctx.font = '30px Osw700'; ctx.textAlign = 'center'; ctx.fillText('DEC 2026', 125, 935);
  ctx.fillStyle = dk('#8a8a8a', lt); for (let i = 0; i < 20; i++) ctx.fillRect(52 + (i % 5) * 31, 960 + Math.floor(i / 5) * 34, 20, 18);
  // desk (perspective) + VCRs + the controller
  ctx.fillStyle = dk('#8a4a22', lt); ctx.beginPath(); ctx.moveTo(-200, 1130); ctx.lineTo(1280, 1130); ctx.lineTo(1400, 1380); ctx.lineTo(-320, 1380); ctx.closePath(); ctx.fill();
  ctx.fillStyle = dk('#5a2e14', lt); ctx.fillRect(-400, 1380, 1880, 700);
  for (let i = 0; i < 2; i++) { const vy = 1000 + i * 64; ctx.fillStyle = dk('#1c1c20', lt); D.rrect(ctx, 220, vy, 640, 58, 6); ctx.fill(); ctx.fillStyle = dk('#2e2e34', lt); ctx.fillRect(300, vy + 18, 260, 14);
    ctx.font = '26px Mono700'; ctx.textAlign = 'left'; ctx.fillStyle = on > 0.5 ? '#5aff7a' : '#103a18'; ctx.fillText(i ? 'REC' : `0:${String(32 + Math.floor(t / 60)).padStart(2, '0')}:${String(Math.floor(t) % 60).padStart(2, '0')}`, 640, vy + 38); }
  crt(ctx, t, { light: lt, on, screen: o.screen });
  ctx.fillStyle = dk('#2a2a30', lt); D.rrect(ctx, 380, 1180, 330, 100, 14); ctx.fill();
  for (let i = 0; i < 4; i++) { ctx.fillStyle = dk(['#e0302a', '#ffd23a', '#3ac060', '#9a9aa4'][i], lt); D.rrect(ctx, 400 + i * 44, 1200, 34, 24, 4); ctx.fill(); }
  ctx.fillStyle = dk('#18181c', lt); ctx.beginPath(); ctx.arc(650, 1232, 36, 0, Math.PI * 2); ctx.fill();
  // the screen lights the room when the tube is off
  if (lt < 0.95 && on > 0.1) { const gl = ctx.createRadialGradient(540, 730, 100, 540, 900, 900); gl.addColorStop(0, rgba(o.glowCol || '#ffc890', 0.5 * on * (1 - lt))); gl.addColorStop(1, rgba(o.glowCol || '#ffc890', 0)); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = gl; ctx.fillRect(-300, -300, 1680, 2600); ctx.restore(); }
  // the chair and whoever sits in it (seen from behind)
  if (o.chair) chairBack(ctx, t, { lt, on, who: o.chair, spin: o.spin || 0, ...(o.seat || {}) });
}
// the office chair with you / him / nobody in it, from behind, foreground left
function chairBack(ctx, t, o = {}) {
  const lt = o.lt ?? 1, rim = o.on > 0.5 ? (lt > 0.5 ? '#ffe0b0' : '#ffc890') : '#222';
  const cx = o.cx ?? 330, sp = Math.cos(o.spin || 0);
  if (o.who === 'you' || o.who === 'him') {
    const kh = dk('#8a7a52', lt), kh2 = dk('#5a4c2e', lt);
    // shoulders + back in the khaki shirt
    ctx.fillStyle = kh2; ctx.beginPath(); ctx.moveTo(cx - 300, 2000); ctx.bezierCurveTo(cx - 300, 1640, cx - 230, 1500, cx - 60, 1470); ctx.lineTo(cx + 70, 1470); ctx.bezierCurveTo(cx + 240, 1500, cx + 300, 1640, cx + 300, 2000); ctx.closePath(); ctx.fill();
    ctx.fillStyle = kh; ctx.beginPath(); ctx.moveTo(cx - 270, 2000); ctx.bezierCurveTo(cx - 270, 1660, cx - 210, 1520, cx - 50, 1495); ctx.lineTo(cx + 60, 1495); ctx.bezierCurveTo(cx + 200, 1520, cx + 240, 1640, cx + 250, 2000); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = rgba(rim, 0.55); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(cx + 70, 1472); ctx.bezierCurveTo(cx + 240, 1500, cx + 300, 1640, cx + 300, 1900); ctx.stroke();
    if (o.who === 'you') {
      const skin = dk('#7a4a30', lt);
      ctx.fillStyle = skin; ctx.fillRect(cx - 46, 1400, 92, 100);
      ctx.save(); ctx.translate(cx + (o.look || 0) * 20, 1300); ctx.rotate((o.look || 0) * 0.15);
      ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(0, 0, 118, 140, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = dk('#0b0706', lt); ctx.beginPath(); ctx.ellipse(-8, -18, 122, 130, 0, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(-124 + (o.look || 0) * 30, 10, 20, 38, 0, 0, Math.PI * 2); ctx.fill(); ctx.beginPath(); ctx.ellipse(118 + (o.look || 0) * 30, 10, 20, 38, 0, 0, Math.PI * 2); ctx.fill();
      ctx.strokeStyle = rgba(rim, 0.6); ctx.lineWidth = 5; ctx.beginPath(); ctx.ellipse(-8, -18, 122, 130, 0, -1.3, 0.3); ctx.stroke();
      ctx.restore();
    } else { // HIM in your chair: the long grey neck rising out of your collar, his head up by the tube light
      const skin = dk('#b5aba0', lt), hx = cx + (o.headX || 40), hy = o.headY ?? 560;
      ctx.strokeStyle = skin; ctx.lineWidth = 70; ctx.lineCap = 'butt'; ctx.beginPath(); ctx.moveTo(cx, 1500); ctx.bezierCurveTo(cx, 1100, hx - 60, 900, hx, hy + 120); ctx.stroke();
      ctx.strokeStyle = 'rgba(0,0,0,0.25)'; ctx.lineWidth = 22; ctx.beginPath(); ctx.moveTo(cx + 22, 1500); ctx.bezierCurveTo(cx + 22, 1100, hx - 38, 900, hx + 22, hy + 120); ctx.stroke();
      headDraw(ctx, hx, hy, o.hr || 150, t, { lt, turn: o.turn ?? 1, grin: o.grin || 0, look: o.lk || 0, wide: o.wide || 0 });
    }
  }
  // the chair back in front (spins when empty)
  ctx.save(); ctx.translate(cx, 1760); ctx.scale(Math.max(0.15, Math.abs(sp)), 1);
  ctx.fillStyle = dk('#1e1e24', lt); D.rrect(ctx, -230, -150, 460, 380, 60); ctx.fill();
  ctx.fillStyle = dk('#2c2c34', lt); D.rrect(ctx, -200, -125, 400, 330, 48); ctx.fill();
  ctx.restore();
  if (o.who === 'empty') { ctx.fillStyle = dk('#1e1e24', lt); ctx.fillRect(cx - 18, 1980, 36, 200); }
}

// close insert: the edit controller, your finger pressing key ('cut'|'pause'|'play'|'ff') by press 0..1; o.hand: 'you'|'him'
const KEYS = { cut: [230, '#e0302a', 'CUT'], pause: [450, '#ffd23a', 'pause'], play: [670, '#3ac060', 'play'], ff: [890, '#9a9aa4', 'ff'] };
function controls(ctx, t, o = {}) {
  const lt = o.light ?? 1, key = o.key || 'cut', pr = clamp(o.press || 0);
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, dk('#3e9e8e', lt)); bg.addColorStop(0.35, dk('#7a4220', lt)); bg.addColorStop(1, dk('#4a2410', lt));
  ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  if (o.behind) o.behind(ctx);
  ctx.save(); ctx.translate(0, 0);
  ctx.fillStyle = dk('#1a1a1f', lt); D.rrect(ctx, 40, 760, 1000, 640, 40); ctx.fill();
  ctx.fillStyle = dk('#2a2a31', lt); D.rrect(ctx, 60, 780, 960, 600, 32); ctx.fill();
  // timecode LCD
  ctx.fillStyle = '#0a1a10'; D.rrect(ctx, 110, 820, 520, 90, 10); ctx.fill();
  ctx.font = '62px Mono700'; ctx.textAlign = 'left'; ctx.fillStyle = lt > 0.3 || o.lcd ? '#5aff7a' : '#1a5a2a';
  const tc = 1938 + Math.floor(t * 25); ctx.fillText(`00:${String(Math.floor(tc / 1500) % 60).padStart(2, '0')}:${String(Math.floor(tc / 25) % 60).padStart(2, '0')}:${String(tc % 25).padStart(2, '0')}`, 130, 888);
  // jog wheel
  ctx.fillStyle = dk('#101014', lt); ctx.beginPath(); ctx.arc(830, 860, 80, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = dk('#3a3a44', lt); ctx.beginPath(); ctx.arc(830 + Math.cos(t * 2) * 44, 860 + Math.sin(t * 2) * 44, 14, 0, Math.PI * 2); ctx.fill();
  // keys
  for (const [k, [kx, col, lab]] of Object.entries(KEYS)) {
    const down = k === key ? pr : 0, ky = 1060 + down * 14;
    ctx.fillStyle = 'rgba(0,0,0,0.6)'; D.rrect(ctx, kx - 92, 1066, 184, 210, 22); ctx.fill();
    ctx.fillStyle = dk(col, lt * (0.75 + 0.25 * down)); D.rrect(ctx, kx - 92, ky, 184, 196 - down * 10, 22); ctx.fill();
    if (down > 0.5) D.glow(ctx, kx, ky + 90, 190, `rgba(${k === 'cut' ? '255,70,50' : k === 'pause' ? '255,220,80' : '120,255,140'},A)`, 0.5 * lt + 0.3);
    ctx.fillStyle = dk('#16161a', lt);
    if (lab === 'CUT') { ctx.font = '64px Osw700'; ctx.textAlign = 'center'; ctx.fillText(lab, kx, ky + 125 - down * 5); }
    else { const gw = lab === 'ff' ? 1.65 : lab === 'pause' ? 0.8 : 0.85; glyph(ctx, lab, kx - gw * 30, ky + 128 - down * 5, 60); }
  }
  ctx.restore();
  // the hand: sleeve from the bottom right, index finger on the key
  const [kx] = KEYS[key], fy = lerp(860, 1090, E.inOut(pr)), him = o.hand === 'him';
  const skin = dk(him ? '#b5aba0' : '#8a5638', lt), sl = dk('#8a7a52', lt);
  ctx.save(); ctx.translate(kx + 90, fy);
  ctx.fillStyle = sl; ctx.beginPath(); ctx.moveTo(60, 380); ctx.lineTo(600, 1100); ctx.lineTo(900, 1000); ctx.lineTo(260, 260); ctx.closePath(); ctx.fill();
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(130, 250, 130, 110, -0.6, 0, Math.PI * 2); ctx.fill();
  ctx.lineCap = 'round'; ctx.strokeStyle = skin; ctx.lineWidth = 54;
  ctx.beginPath(); ctx.moveTo(60, 200); ctx.lineTo(-40, him ? -260 : 10); ctx.stroke();                         // index finger (his is far too long)
  for (let f = 0; f < 3; f++) { ctx.beginPath(); ctx.moveTo(110 + f * 40, 190 + f * 20); ctx.quadraticCurveTo(70 + f * 50, 120 + f * 25, 120 + f * 55, 90 + f * 40); ctx.stroke(); }
  ctx.strokeStyle = 'rgba(0,0,0,0.2)'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(-30, him ? -200 : 40); ctx.lineTo(-38, him ? -230 : 20); ctx.stroke();
  ctx.restore();
}

// close insert: the cassette going into the VCR. k 0..1. Label: o.label
function cassette(ctx, t, k, o = {}) {
  const lt = o.light ?? 1;
  ctx.fillStyle = dk('#1c1c20', lt); ctx.fillRect(-300, -300, 1680, 2520);
  ctx.fillStyle = dk('#26262c', lt); ctx.fillRect(-300, 1180, 1680, 900);
  ctx.fillStyle = '#060608'; D.rrect(ctx, 90, 1130, 900, 70, 12); ctx.fill();                                // the slot
  ctx.font = '40px Mono700'; ctx.textAlign = 'left'; ctx.fillStyle = '#5aff7a'; ctx.fillText(k > 0.9 ? 'PLAY' : 'LOAD', 120, 1330); if (k > 0.9) glyph(ctx, 'play', 240, 1330, 30);
  ctx.fillStyle = dk('#3a3a44', lt); for (let i = 0; i < 6; i++) { D.rrect(ctx, 520 + i * 80, 1290, 60, 36, 6); ctx.fill(); }
  const y = lerp(1010, 1840, E.inOut(clamp(k)));
  ctx.save(); ctx.beginPath(); ctx.rect(-300, -300, 1680, 1440); ctx.clip();
  ctx.save(); ctx.translate(540, y);
  ctx.fillStyle = '#121216'; D.rrect(ctx, -420, -700, 840, 700, 24); ctx.fill();
  ctx.fillStyle = '#0a0a0d'; D.rrect(ctx, -300, -420, 600, 140, 30); ctx.fill();                              // reel window
  for (const s of [-1, 1]) { ctx.fillStyle = '#f2ead6'; ctx.beginPath(); ctx.arc(s * 170, -350, 40, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#121216'; ctx.beginPath(); ctx.arc(s * 170, -350, 14, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = dk('#f6efdc', lt); ctx.fillRect(-380, -640, 760, 180);                                      // the label
  ctx.fillStyle = dk('#c81a30', lt); ctx.fillRect(-380, -640, 760, 26);
  ctx.fillStyle = dk('#1a2a6a', lt); ctx.font = '78px Serif4i'; ctx.textAlign = 'center'; ctx.fillText(o.label || 'Riya weds Karan', 0, -540);
  ctx.font = '44px Serif4i'; ctx.fillText(o.label2 || '12 . 12 . 2026', 0, -480);
  ctx.restore(); ctx.restore();
  // your hand pushing it in (from the top)
  const skin = dk('#8a5638', lt);
  ctx.fillStyle = dk('#8a7a52', lt); ctx.beginPath(); ctx.moveTo(620, -300); ctx.lineTo(980, -300); ctx.lineTo(820, y - 820); ctx.lineTo(560, y - 860); ctx.closePath(); ctx.fill();
  ctx.fillStyle = skin; ctx.beginPath(); ctx.ellipse(700, y - 760, 150, 110, 0.3, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = skin; ctx.lineCap = 'round'; ctx.lineWidth = 50; for (let f = 0; f < 3; f++) { ctx.beginPath(); ctx.moveTo(600 + f * 60, y - 720); ctx.lineTo(560 + f * 70, y - 650); ctx.stroke(); }
}

// your face (close), in the khaki shirt, the studio blurred behind
function face(ctx, t, o = {}) {
  const lt = o.light ?? 1;
  Wd8.myFace(ctx, t, { bg0: o.bg0 || dk('#5ab8a8', lt), bg1: o.bg1 || dk('#2a6a60', lt), ...o });
  ctx.save(); ctx.translate(560, 980);
  ctx.fillStyle = dk('#8a7a52', lt); ctx.beginPath(); ctx.moveTo(-560, 1000); ctx.bezierCurveTo(-520, 650, -330, 560, -150, 520); ctx.lineTo(-40, 700); ctx.lineTo(60, 520); ctx.bezierCurveTo(330, 560, 540, 640, 580, 1000); ctx.closePath(); ctx.fill();
  ctx.fillStyle = dk('#a8986a', lt); ctx.beginPath(); ctx.moveTo(-150, 520); ctx.lineTo(-60, 760); ctx.lineTo(-130, 760); ctx.lineTo(-260, 580); ctx.closePath(); ctx.fill(); ctx.beginPath(); ctx.moveTo(60, 520); ctx.lineTo(-20, 760); ctx.lineTo(50, 760); ctx.lineTo(200, 570); ctx.closePath(); ctx.fill();
  ctx.restore();
}

// the aunty in the doorway behind you, pointing at the screen (off left). o.shout 0..1
function aunty(ctx, t, o = {}) {
  const lt = o.light ?? 1, sh = clamp(o.shout || 0);
  if (o.behind) o.behind(ctx);
  ctx.save(); ctx.translate(600, 1150 + Math.sin(t * 9) * 6 * sh); ctx.scale(1.25, 1.25);
  ctx.strokeStyle = '#a8703e'; ctx.lineWidth = 46; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-150, 240); ctx.lineTo(-280 - sh * 40, lerp(200, -60, sh)); ctx.stroke();
  for (let k = 0; k < 4; k++) { ctx.strokeStyle = k % 2 ? '#ffd23a' : '#d0102a'; ctx.lineWidth = 10; const bx = lerp(-205, -250 - sh * 20, 0.6), by = lerp(230, 90 - sh * 70, 0.6); ctx.beginPath(); ctx.ellipse(bx - k * 6, by + k * 10, 26, 10, 0.8, 0, Math.PI * 2); ctx.stroke(); }
  ctx.fillStyle = dk('#e0287a', lt); ctx.beginPath(); ctx.moveTo(-230, 760); ctx.bezierCurveTo(-230, 300, -150, 170, 0, 160); ctx.bezierCurveTo(150, 170, 230, 300, 230, 760); ctx.fill();
  ctx.fillStyle = dk('#ffb000', lt); ctx.beginPath(); ctx.moveTo(-60, 170); ctx.lineTo(60, 170); ctx.lineTo(220, 520); ctx.lineTo(150, 560); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#a8703e'; ctx.fillRect(-36, 100, 72, 80);
  ctx.beginPath(); ctx.ellipse(0, 20, 108, 128, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#120808'; ctx.beginPath(); ctx.ellipse(0, -40, 116, 86, 0, Math.PI, 0); ctx.fill(); ctx.beginPath(); ctx.arc(0, -120, 40, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = dk('#e0287a', lt); ctx.beginPath(); ctx.moveTo(-130, -30); ctx.quadraticCurveTo(0, -190, 130, -30); ctx.lineTo(150, 140); ctx.lineTo(118, 140); ctx.quadraticCurveTo(110, -60, 0, -70); ctx.quadraticCurveTo(-110, -60, -118, 140); ctx.lineTo(-150, 140); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#d0102a'; ctx.beginPath(); ctx.arc(0, -18, 10, 0, Math.PI * 2); ctx.fill();
  for (const s2 of [-1, 1]) { ctx.fillStyle = '#efe6da'; ctx.beginPath(); ctx.ellipse(s2 * 40, 12, 20, 14 + sh * 4, 0, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#1a0c06'; ctx.beginPath(); ctx.arc(s2 * 40 - 7, 12, 8, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = '#3a0a0a'; ctx.beginPath(); ctx.ellipse(0, 78, 30 + sh * 6, 8 + sh * 30, 0, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#ffd23a'; for (const s2 of [-1, 1]) { ctx.beginPath(); ctx.arc(s2 * 108, 60, 16, 0, Math.PI * 2); ctx.fill(); }
  ctx.restore();
}

// inside the tape: his long grey palm rising to cover the lens. k 0..1, (sw, sh) = picture size
function palm(ctx, t, k, sw = 1080, sh = 1920) {
  if (k <= 0) return;
  const s = sw / 1080, e = E.in(clamp(k)), cx = sw / 2, cy = lerp(sh * 1.6, sh * 0.5, E.out(clamp(k * 1.4))), z = lerp(0.6, 4.2, e) * s;
  ctx.save(); ctx.translate(cx, cy); ctx.scale(z, z);
  const g = ctx.createRadialGradient(0, 0, 40, 0, 0, 420); g.addColorStop(0, '#c9c1b6'); g.addColorStop(1, '#6a645c');
  ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(0, 60, 250, 280, 0, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = '#a8a096'; ctx.lineCap = 'round'; ctx.lineWidth = 92;
  for (let f = 0; f < 4; f++) { const fx = -170 + f * 112; ctx.beginPath(); ctx.moveTo(fx, -80); ctx.quadraticCurveTo(fx + (f - 1.5) * 10, -420, fx + (f - 1.5) * 26, -640 - (f === 1 || f === 2 ? 90 : 0)); ctx.stroke(); }
  ctx.beginPath(); ctx.moveTo(220, 120); ctx.quadraticCurveTo(380, 0, 430, -150); ctx.stroke();
  ctx.strokeStyle = 'rgba(60,50,44,0.5)'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-160, 40); ctx.quadraticCurveTo(0, 120, 180, 30); ctx.moveTo(-120, 160); ctx.quadraticCurveTo(20, 220, 150, 140); ctx.stroke();
  ctx.restore();
  if (k > 0.85) { ctx.fillStyle = `rgba(4,4,6,${clamp((k - 0.85) / 0.15)})`; ctx.fillRect(0, 0, sw, sh); }
}

module.exports = { YEARS, tape, man, headDraw, pose, vhs, SCR, onScreen, crt, studio, chairBack, controls, cassette, face, aunty, palm, DARK, dk };
