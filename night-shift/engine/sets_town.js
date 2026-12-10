// IN THIS TOWN — the blocky toy-town mohalla (package P1). Built on box3d.js: candy-pastel boxy houses with balconies, black water
// tanks, shop shutters and signboards, street lamps + wires, game-light flicker in every window, and blocky people with square
// painted-face heads (our own designs). The lane runs along +z; the chowkidar jogs towards -z; the last house closes the lane at z = 0.
const B3 = require('./box3d');
const { Scene, Renderer, T, RY, RX, RZ, S, chain, mul, ap, hexc, css } = B3;
const D = require('./draw');
const { W, H, clamp, lerp, E, hash, noise1 } = D;

const HOUSE_COLS = ['#7fe3c6', '#ff9fcb', '#ffd96e', '#86c9ff', '#c3a9ff', '#ffae6e', '#f1ebdd', '#5fd6dc', '#c5ec7a', '#ffc2a0'];
const GAME = [[0.25, 0.95, 1], [1, 0.32, 0.86], [0.42, 1, 0.5], [1, 0.62, 0.22], [0.72, 0.58, 1], [0.95, 0.97, 1]];
const SIGNS = ['KIRANA', 'CHAI', 'XEROX', 'TAILOR', 'MOBILE', 'MEDICAL', 'SWEETS', 'DAIRY'];
const LANE_END = 0, ROAD = 4.6;

// ---------- static layout (seeded) ----------
const HOUSES = [];
(function gen() {
  for (const side of [-1, 1]) {
    let z = 0.25, i = 0;
    while (z < 175) {
      const w = 5.6 + hash(i * 3.1 + side * 17) * 3.2;
      const fl = hash(i * 5.3 + side * 9) < 0.3 ? 3 : 2;
      HOUSES.push({
        side, z0: z, z1: z + w, fl, h: fl * 3.1 + 0.25, id: HOUSES.length,
        col: HOUSE_COLS[Math.floor(hash(i * 7.7 + side * 3.3) * HOUSE_COLS.length)],
        shop: hash(i * 2.2 + side * 1.7) < 0.4, tank: hash(i * 9.1 + side) < 0.75, balc: hash(i * 4.4 + side * 5) < 0.55,
        sign: SIGNS[Math.floor(hash(i * 6.6 + side * 2) * SIGNS.length)], seed: i * 13 + side * 7,
        wins: [],
      });
      z += w + 0.3; i++;
    }
  }
  // windows: upper floors, 1-2 per floor (+ one ground window on non-shops); each gets a game-light id
  let wid = 0;
  for (const h of HOUSES) {
    const w = h.z1 - h.z0;
    for (let f = 0; f < h.fl; f++) {
      if (f === 0 && h.shop) continue;
      const n = f === 0 ? 1 : (w > 7 ? 2 : 1);
      for (let k = 0; k < n; k++) {
        const uc = f === 0 ? 0.68 : (n === 1 ? 0.5 : (k ? 0.72 : 0.28));
        h.wins.push({ id: wid++, f, uc, y0: f * 3.1 + 1.0, y1: f * 3.1 + 2.45, ww: 1.35, lit: hash(wid * 4.7) < 0.9, sil: hash(wid * 2.9) < 0.75 });
      }
    }
  }
})();
const ROOM_HOUSE = HOUSES.find(h => h.side === 1 && h.z0 < 50 && h.z1 > 50);
const LAMPS = []; for (let k = 0; k < 14; k++) LAMPS.push({ z: 5 + k * 12.5, side: k % 2 ? 1 : -1 });

// ---------- window state: game light flicker, PAUSE (frozen), HIDE (curtains shut, light off in a wave) ----------
function winLight(w, z, t, st = {}) {
  const tt = st.pause != null && t >= st.pause ? st.pause : t;
  const rate = 2.2 + hash(w.id * 3.3) * 4;
  const k = Math.floor(tt * rate + hash(w.id) * 17);
  const c = GAME[(k + w.id) % GAME.length];
  let I = 0.72 + 0.28 * noise1(tt * 9 + w.id);
  let curtain = 0;
  if (st.pause != null && t >= st.pause) { I *= 0.9; }
  if (st.hide != null) {
    const th = st.hide + (st.hideWave ? clamp((z - st.hideZ0) / st.hideWave, 0, 1) * st.hideDur : 0) + hash(w.id * 1.9) * 0.15;
    curtain = clamp((t - th) / 0.18);
    if (t > th + 0.18) I *= Math.max(0, 1 - (t - th - 0.18) / 0.12);
  }
  return { col: c, I: w.lit ? I : 0, curtain, sitUp: st.pause != null ? clamp((t - st.pause - 0.25) / 0.4) : 0 };
}

// ---------- facade decal (u across, v down) ----------
function facade(h, t, st) {
  const w = h.z1 - h.z0, HH = h.h;
  const V = y => 1 - y / HH, U = m => m / w;
  return F => {
    // floor bands / plinth lines
    for (let f = 1; f < h.fl; f++) F.quad(0, V(f * 3.1 + 0.12), 1, V(f * 3.1 - 0.05), '#000000', 0.12);
    F.quad(0, V(0.35), 1, 1, '#3c3450', 0.5);
    if (h.shop) {   // ground floor shutter + signboard
      F.quad(U(0.6), V(2.55), U(w - 0.6), V(0.35), '#9aa0b8');
      for (let y = 0.5; y < 2.5; y += 0.16) F.quad(U(0.6), V(y + 0.05), U(w - 0.6), V(y), '#5f6480', 0.8);
      F.quad(U(0.4), V(3.0), U(w - 0.4), V(2.6), '#ffffff');
      F.quad(U(0.5), V(2.95), U(w - 0.5), V(2.65), h.side > 0 ? '#e8384f' : '#2f6fe0');
      const p = F.pt(0.5, V(2.8)); const s = F.s / w;
      if (s > 6) { const c = F.ctx; c.save(); c.fillStyle = '#fff'; c.font = `${Math.round(s * 0.26)}px Osw700`; c.textAlign = 'center'; c.textBaseline = 'middle';
        const p0 = F.pt(0.3, V(2.8)), p1 = F.pt(0.7, V(2.8)); c.translate(p.x || p[0], p[1]); c.rotate(Math.atan2(p1[1] - p0[1], p1[0] - p0[0])); c.scale(1, 0.92); c.fillText(h.sign, 0, 0); c.restore(); }
    } else {        // door
      F.quad(U(0.5), V(2.3), U(1.6), V(0.35), '#6b3f2a'); F.quad(U(0.62), V(2.18), U(1.48), V(0.45), '#8a5636');
      F.quad(U(1.35), V(1.3), U(1.42), V(1.15), '#ffd56a', 1, 1);
    }
    for (const wn of h.wins) {
      const L = winLight(wn, (h.z0 + h.z1) / 2, t, st);
      const u0 = U(wn.uc * w - wn.ww / 2), u1 = U(wn.uc * w + wn.ww / 2), v0 = V(wn.y1), v1 = V(wn.y0);
      F.quad(u0 - 0.02, v0 - 0.02, u1 + 0.02, v1 + 0.03, '#2a2238');
      const g = L.col, I = L.I;
      const glass = I > 0.01 ? css([0.08 + g[0] * I, 0.08 + g[1] * I, 0.1 + g[2] * I]) : '#1c1830';
      F.quad(u0, v0, u1, v1, glass, 1, 1);
      if (wn.sil && I > 0.01) {   // a gamer's square head, lit from the side by the screen
        const up = L.sitUp, cx = lerp(0.35, 0.5, up) * (u1 - u0) + u0, hw = (u1 - u0) * 0.17;
        const hv = lerp(v1 - (v1 - v0) * 0.42, v1 - (v1 - v0) * 0.7, up);
        F.quad(cx - hw * 1.6, hv + (v1 - v0) * 0.18, cx + hw * 1.6, v1, '#120e1c', 0.92, 1);
        F.quad(cx - hw, hv - (v1 - v0) * 0.04, cx + hw, hv + (v1 - v0) * 0.2, '#120e1c', 0.92, 1);
        if (up > 0.5) { F.quad(cx - hw * 0.6, hv + 0.02 * (v1 - v0), cx - hw * 0.2, hv + 0.09 * (v1 - v0), '#ffffff', 1, 1); F.quad(cx + hw * 0.2, hv + 0.02 * (v1 - v0), cx + hw * 0.6, hv + 0.09 * (v1 - v0), '#ffffff', 1, 1); }
      }
      if (L.curtain > 0) { const k = L.curtain * 0.5 * (u1 - u0); F.quad(u0, v0, u0 + k, v1, '#7a2f52', 1, 0.3); F.quad(u1 - k, v0, u1, v1, '#7a2f52', 1, 0.3); }
      for (let b = 1; b < 4; b++) { const u = u0 + (u1 - u0) * b / 4; F.quad(u - 0.004, v0, u + 0.004, v1, '#2a2238', 0.9); }
      F.quad(u0, (v0 + v1) / 2 - 0.004, u1, (v0 + v1) / 2 + 0.004, '#2a2238', 0.9);
      F.quad(u0 - 0.03, v1, u1 + 0.03, v1 + 0.012, '#f4efe4');      // sill
    }
  };
}

// ---------- the town ----------
function town(sc, t, st = {}) {
  // road + drains
  sc.flat([[-ROAD, 0, -0.3], [ROAD, 0, -0.3], [ROAD, 0, 190], [-ROAD, 0, 190]], '#5a4f86');
  for (const s of [-1, 1]) sc.flat([[s * 3.9, 0.005, -0.3], [s * ROAD, 0.005, -0.3], [s * ROAD, 0.005, 190], [s * 3.9, 0.005, 190]], '#8a82b0');
  for (let k = 0; k < 18; k++) { const z = 3 + k * 9.7 + hash(k) * 4, x = (hash(k * 3.3) - 0.5) * 5, w = 0.6 + hash(k * 5) * 1.2;
    sc.flat([[x - w, 0.008, z], [x + w, 0.008, z], [x + w * 0.8, 0.008, z + w * 0.7], [x - w * 0.7, 0.008, z + w * 0.8]], '#4b4172'); }
  // lamp pools on the road
  for (const L of LAMPS) {
    const cx = L.side * 2.7, cz = L.z;
    for (const [r, a] of [[4.2, 0.1], [2.6, 0.12], [1.3, 0.14]]) {
      const pts = []; for (let i = 0; i < 18; i++) { const an = i / 18 * Math.PI * 2; pts.push([cx + Math.cos(an) * r, 0.012, cz + Math.sin(an) * r]); }
      sc.flat(pts, '#ffd27a', { raw: true, a });
    }
  }
  // houses
  for (const h of HOUSES) {
    if (st.openRoom && h === ROOM_HOUSE) { room(sc, t, st, h); continue; }
    const x0 = h.side > 0 ? ROAD : -ROAD - 8, x1 = h.side > 0 ? ROAD + 8 : -ROAD;
    const dec = {}; dec[h.side > 0 ? 'nx' : 'px'] = facade(h, t, st);
    sc.box(I3(), [x0, 0, h.z0, x1, h.h, h.z1], h.col, { decals: dec, shadow: false });
    houseExtras(sc, h, t, st);
  }
  // the last house (closes the lane)
  lastHouse(sc, t, st);
  // lamps
  for (const L of LAMPS) {
    const x = L.side * 4.3;
    sc.box(T(x, 0, L.z), [-0.09, 0, -0.09, 0.09, 5.6, 0.09], '#3a3550', { shadow: true });
    sc.box(T(x, 5.45, L.z), [Math.min(0, -L.side * 1.7), -0.06, -0.06, Math.max(0, -L.side * 1.7), 0.06, 0.06], '#3a3550');
    sc.box(T(L.side * 2.7, 5.25, L.z), [-0.32, 0, -0.16, 0.32, 0.2, 0.16], '#fff1c8', { emit: 1 });
    sc.light([L.side * 2.7, 5.0, L.z], '#ffcf7a', 1.1, 7);
    sc.glow([L.side * 2.7, 5.1, L.z], [1, 0.85, 0.55], 2.2, 0.55);
  }
  // wires: pole to pole on each side + a few across
  for (const s of [-1, 1]) {
    const ps = LAMPS.filter(L => L.side === s);
    for (let i = 0; i + 1 < ps.length; i++) for (const dy of [0, 0.35]) sc.wire(sag([s * 4.3, 5.55 - dy, ps[i].z], [s * 4.3, 5.55 - dy, ps[i + 1].z], 0.7), '#1b1730', 3);
  }
  for (let i = 0; i + 1 < LAMPS.length; i += 2) sc.wire(sag([-4.3, 5.5, LAMPS[i].z], [4.3, 5.4, LAMPS[i + 1].z], 0.5), '#1b1730', 3);
  // window light spill on the facades / street (only lit windows, coloured, flickering)
  for (const h of HOUSES) for (const wn of h.wins) {
    const L = winLight(wn, (h.z0 + h.z1) / 2, t, st); if (L.I < 0.05) continue;
    const z = h.z0 + (h.side > 0 ? (1 - wn.uc) : wn.uc) * (h.z1 - h.z0);
    sc.light([h.side * (ROAD - 1.2), (wn.y0 + wn.y1) / 2, z], L.col, 0.4 * L.I, 3.0);
    sc.glow([h.side * (ROAD - 0.05), (wn.y0 + wn.y1) / 2, z], L.col, 1.1, 0.22 * L.I);
  }
  // parked scooters
  for (const [x, z, c, yaw] of [[3.2, 14, '#e8384f', 0.2], [-3.3, 27, '#2f9be0', -0.1], [3.3, 58, '#ffd04a', 0.1], [-3.2, 83, '#ffffff', 0.25], [3.1, 104, '#7cd957', -0.2]]) scooter(sc, x, z, c, yaw);
}
const I3 = () => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0];
function sag(a, b, d) { const p = []; for (let i = 0; i <= 10; i++) { const k = i / 10; p.push([lerp(a[0], b[0], k), lerp(a[1], b[1], k) - Math.sin(k * Math.PI) * d, lerp(a[2], b[2], k)]); } return p; }

function houseExtras(sc, h, t, st) {
  const s = h.side, fx = s > 0 ? ROAD : -ROAD, inX = s > 0 ? ROAD + 8 : -ROAD - 8;
  const zc = (h.z0 + h.z1) / 2, w = h.z1 - h.z0;
  // parapet
  sc.box(I3(), [Math.min(fx, fx + s * 0.25), h.h, h.z0, Math.max(fx, fx + s * 0.25), h.h + 0.6, h.z1], h.col);
  // water tank
  if (h.tank) { const tx = fx + s * (3 + hash(h.seed) * 2), tz = zc + (hash(h.seed * 3) - 0.5) * (w - 2.5);
    sc.box(T(tx, h.h, tz), [-0.6, 0, -0.6, 0.6, 1.3, 0.6], '#232129', { shadow: false }); sc.box(T(tx, h.h + 1.3, tz), [-0.32, 0, -0.32, 0.32, 0.16, 0.32], '#3a3644'); }
  // balcony on the first floor
  if (h.balc && h.fl >= 2) {
    const z0 = h.z0 + 0.8, z1 = h.z1 - 0.8, y = 3.1;
    sc.box(I3(), [Math.min(fx, fx - s * 1.0), y - 0.18, z0, Math.max(fx, fx - s * 1.0), y, z1], '#efe7d6');
    sc.box(I3(), [Math.min(fx - s * 1.0, fx - s * 0.92), y, z0, Math.max(fx - s * 1.0, fx - s * 0.92), y + 0.95, z1], h.col === '#f1ebdd' ? '#ff9fcb' : '#f1ebdd', {
      decals: { [s > 0 ? 'nx' : 'px']: F => { for (let k = 1; k < 9; k++) F.quad(k / 9 - 0.006, 0.15, k / 9 + 0.006, 1, '#3a3350', 0.7); F.quad(0, 0.1, 1, 0.16, '#3a3350', 0.7); } } });
    // laundry line with clothes
    if (hash(h.seed * 7) < 0.6) { const yl = y + 1.9, xl = fx - s * 0.7;
      sc.wire([[xl, yl, z0 + 0.1], [xl, yl - 0.12, (z0 + z1) / 2], [xl, yl, z1 - 0.1]], '#e9e3ff', 2);
      for (let k = 0; k < 4; k++) { const z = z0 + 0.6 + k * (z1 - z0 - 1.2) / 3, c = ['#ff5f7e', '#ffe066', '#5fd6dc', '#ffffff'][(k + h.id) % 4];
        sc.box(T(xl, yl - 0.08, z), [-0.03, -0.75, -0.3, 0.03, 0, 0.3], c); } }
  }
  // AC box / dish
  if (hash(h.seed * 5) < 0.5) sc.box(T(fx - s * 0.25, 3.1 + 2.6, h.z0 + 0.9), [-0.25, 0, -0.4, 0.25, 0.5, 0.4], '#e9e6ef');
}

function lastHouse(sc, t, st) {
  const HH = 6.6;
  const win = { id: 999, f: 1, uc: 0.5, y0: 4.1, y1: 5.55, ww: 1.5, lit: true, sil: true };
  const dec = F => {
    const U = x => (x + 7) / 14, V = y => 1 - y / HH;
    F.quad(0, V(3.22), 1, V(3.05), '#000000', 0.12); F.quad(0, V(0.35), 1, 1, '#3c3450', 0.5);
    F.quad(U(-0.85), V(2.4), U(0.85), V(0.35), '#7a2f52'); F.quad(U(-0.75), V(2.3), U(0.75), V(0.45), '#a43f6a');
    F.quad(U(-1.25), V(2.6), U(1.25), V(2.42), '#ffe9a8', 1, 1);   // toran-ish strip over the door
    F.quad(U(0.45), V(1.4), U(0.55), V(1.25), '#ffd56a', 1, 1);
    F.quad(U(-1.6), V(2.0), U(-1.0), V(1.6), '#ffffff', 1, 1); F.quad(U(-1.55), V(1.95), U(-1.05), V(1.65), '#2f6fe0', 1, 1);   // house number plate
    const L = winLight(win, 0, t, st), g = L.col, I = L.I;
    F.quad(U(-0.85), V(5.6), U(0.85), V(4.05), '#2a2238');
    F.quad(U(-0.75), V(5.5), U(0.75), V(4.15), css([0.08 + g[0] * I, 0.08 + g[1] * I, 0.1 + g[2] * I]), 1, 1);
    if (L.curtain > 0) { const k = L.curtain * 0.75; F.quad(U(-0.75), V(5.5), U(-0.75 + k), V(4.15), '#7a2f52', 1, 0.3); F.quad(U(0.75 - k), V(5.5), U(0.75), V(4.15), '#7a2f52', 1, 0.3); }
    for (const xx of [-0.38, 0, 0.38]) F.quad(U(xx - 0.02), V(5.5), U(xx + 0.02), V(4.15), '#2a2238');
  };
  sc.box(I3(), [-7, 0, -9, 7, HH, -0.3], '#86c9ff', { decals: { pz: dec } });
  sc.box(I3(), [-7, HH, -0.6, 7, HH + 0.6, -0.3], '#86c9ff');
  sc.box(T(3.2, HH, -4), [-0.7, 0, -0.7, 0.7, 1.4, 0.7], '#232129');
  sc.box(T(0, 0, 0.2), [-1.2, 0, -0.5, 1.2, 0.22, 0.4], '#c9c3d9');      // step
  const L = winLight(win, 0, t, st);
  if (L.I > 0.05) { sc.light([0, 4.8, 1.2], L.col, 0.7 * L.I, 3.5); sc.glow([0, 4.85, -0.2], L.col, 1.3, 0.25 * L.I); }
}

function scooter(sc, x, z, col, yaw) {
  const M = chain(T(x, 0, z), RY(yaw));
  sc.box(mul(M, T(0, 0, -0.62)), [-0.07, 0, -0.2, 0.07, 0.4, 0.2], '#1d1b24');
  sc.box(mul(M, T(0, 0, 0.62)), [-0.07, 0, -0.2, 0.07, 0.4, 0.2], '#1d1b24');
  sc.box(M, [-0.28, 0.28, -0.55, 0.28, 0.72, 0.75], col, { shadow: true });
  sc.box(M, [-0.25, 0.72, -0.3, 0.25, 0.84, 0.5], '#2a2633');
  sc.box(M, [-0.22, 0.3, -0.8, 0.22, 1.15, -0.62], col);
  sc.box(M, [-0.4, 1.1, -0.78, 0.4, 1.18, -0.7], '#2a2633');
}

// ---------- the gamers' room (first floor of ROOM_HOUSE), used when st.openRoom ----------
function room(sc, t, st, h) {
  const fx = ROAD, z0 = h.z0, z1 = h.z1, zc = 50, y0 = 3.1, y1 = 6.2, wy0 = 3.75, wy1 = 5.85, wz0 = zc - 1.05, wz1 = zc + 1.05;
  const out = h.col, inn = '#f3d9b0';
  // outside shell, built around the window gap (so the room can be seen into)
  sc.box(I3(), [fx, 0, z0, fx + 8, y0, z1], out);
  sc.box(I3(), [fx, y1, z0, fx + 8, h.h, z1], out);
  sc.box(I3(), [fx, y0, z0, fx + 0.25, y1, wz0], out, { faceCol: { px: inn } });
  sc.box(I3(), [fx, y0, wz1, fx + 0.25, y1, z1], out, { faceCol: { px: inn } });
  sc.box(I3(), [fx, y0, wz0, fx + 0.25, wy0, wz1], out, { faceCol: { px: inn, py: '#f4efe4' } });
  sc.box(I3(), [fx, wy1, wz0, fx + 0.25, y1, wz1], out, { faceCol: { px: inn } });
  // interior: floor, ceiling, back wall, side walls
  sc.box(I3(), [fx + 0.25, y0 - 0.1, z0, fx + 8, y0, z1], '#c98a5a', { bias: 30 });
  sc.box(I3(), [fx + 0.25, y1, z0, fx + 8, y1 + 0.1, z1], '#7d6a8c', { bias: 30 });
  sc.box(I3(), [fx + 6.2, y0, z0, fx + 6.4, y1, z1], inn, { bias: 20 });
  sc.box(I3(), [fx + 0.25, y0, z0, fx + 6.2, y1, z0 + 0.2], inn, { bias: 20, decals: { pz: F => { F.quad(0.55, 0.25, 0.75, 0.5, '#ff9fcb'); F.quad(0.57, 0.27, 0.73, 0.48, '#5fd6dc'); } } });
  sc.box(I3(), [fx + 0.25, y0, z1 - 0.2, fx + 6.2, y1, z1], inn, { bias: 20, decals: { nz: F => { F.quad(0.3, 0.2, 0.42, 0.33, '#ffffff'); F.line([[0.36, 0.22], [0.36, 0.27], [0.39, 0.27]], '#222', 2); } } });
  // glass + grill + curtains
  const cur = st.curtain || 0;
  sc.box(I3(), [fx + 0.1, wy0, wz0, fx + 0.12, wy1, wz1], '#bfe9ff', { alpha: 0.12, noLine: true, bias: -0.5 });
  for (let k = 1; k < 4; k++) { const z = wz0 + (wz1 - wz0) * k / 4; sc.box(I3(), [fx + 0.13, wy0, z - 0.025, fx + 0.17, wy1, z + 0.025], '#2a2238', { bias: -0.6 }); }
  sc.box(I3(), [fx + 0.13, (wy0 + wy1) / 2 - 0.025, wz0, fx + 0.17, (wy0 + wy1) / 2 + 0.025, wz1], '#2a2238', { bias: -0.6 });
  if (cur > 0) {
    const k = cur * (wz1 - wz0) / 2;
    sc.box(I3(), [fx + 0.3, wy0 - 0.1, wz0 - 0.1, fx + 0.36, wy1 + 0.1, wz0 + k], '#b0416f', { bias: -0.7 });
    sc.box(I3(), [fx + 0.3, wy0 - 0.1, wz1 - k, fx + 0.36, wy1 + 0.1, wz1 + 0.1], '#b0416f', { bias: -0.7 });
  }
  // sofa (facing +x, the TV is on the back wall behind the camera)
  const sx = fx + 1.6;
  sc.box(T(sx, y0, zc), [-0.45, 0, -1.5, 0.45, 0.45, 1.5], '#3f6fd8');
  sc.box(T(sx - 0.45, y0, zc), [-0.3, 0, -1.5, 0, 1.15, 1.5], '#3a63c8');
  for (const s of [-1, 1]) sc.box(T(sx, y0, zc + s * 1.6), [-0.5, 0, -0.18, 0.5, 0.75, 0.18], '#3a63c8');
  // the TV glow (paused = frozen colour)
  const tv = winLight({ id: 501, lit: true }, 0, t, st);
  sc.light([fx + 5.8, 4.5, zc], tv.col, 0.85 * Math.max(0.25, tv.I), 3.6);
  sc.box(T(fx + 6.15, 4.0, zc), [-0.08, 0, -0.95, 0, 1.1, 0.95], '#111018', { emit: 0, decals: { nx: F => F.quad(0.04, 0.06, 0.96, 0.94, css(tv.col.map(c => 0.1 + c * tv.I)), 1, 1) } });
  // the family
  const fam = [{ z: zc - 0.8, shirt: '#ffd04a', s: 0.9 }, { z: zc + 0.05, shirt: '#ff6f91', s: 1 }, { z: zc + 0.9, shirt: '#7cd957', s: 0.75 }];
  fam.forEach((p, i) => {
    if (st.famHide) person(sc, { x: sx - 1.05 + (i - 1) * 0.12, y: y0, z: p.z, yaw: -Math.PI / 2, s: p.s, crouch: 1, shirt: p.shirt, pants: '#3b3d5c', skin: i === 1 ? '#b47a4e' : '#c98a55', face: 'scared', shake: t * 30 + i, look: 0, hands: 'mouth' });
    else person(sc, { x: sx, y: y0 + 0.05, z: p.z, yaw: Math.PI / 2, s: p.s, sit: 1, shirt: p.shirt, pants: '#3b3d5c', skin: i === 1 ? '#b47a4e' : '#c98a55', face: 'gamer', hands: 'pad', look: 0 });
  });
}

// ---------- blocky person ----------
// o: x,y,z, yaw, s (scale), phase, run 0..1, bend 0..1 (hands on knees), sit, crouch, look (head yaw), nod (head pitch),
//    face: 'chow' | 'blank' | 'copy' | 'gamer' | 'scared' | fn, eyes (-1..1 sideways), mouth: 'o'|'shut'|..., cap, lathi, whistle,
//    shirt/pants/skin colours, hands: 'run'|'knees'|'pad'|'mouth'|'whistle', breath (0..1 chest pump), shake
function person(sc, o) {
  const s = o.s || 1, ph = o.phase || 0, run = o.run ?? 0, bend = o.bend || 0;
  const shirt = o.shirt || '#c8a46a', pants = o.pants || '#6b5536', skin = o.skin || '#c98a55', boots = o.boots || '#2b2420';
  const jx = o.shake ? (noise1(o.shake) - 0.5) * 0.06 : 0;
  const root = chain(T(o.x + jx, o.y || 0, o.z), RY(o.yaw || 0), S(s));
  const bob = Math.abs(Math.sin(ph)) * 0.09 * run + (o.breath || 0) * 0.02;
  const sit = o.sit || 0, crouch = o.crouch || 0;
  const hipY = 0.82 - sit * 0.4 - crouch * 0.45 + bob;
  const lean = 0.16 * run + bend * 0.95 + crouch * 0.35 + (o.lean || 0);
  const hips = mul(root, T(0, hipY, 0));
  const legSw = Math.sin(ph) * 0.75 * run;
  const legA = [legSw - sit * Math.PI / 2 - crouch * 1.2, -legSw - sit * Math.PI / 2 - crouch * 1.2];
  [[-0.14, legA[0]], [0.14, legA[1]]].forEach(([lx, a]) => {
    const L = mul(hips, chain(T(lx, 0, 0), RX(a)));
    sc.box(L, [-0.12, -0.8, -0.13, 0.12, 0, 0.13], pants, { shadow: true });
    sc.box(L, [-0.13, -0.82, -0.14, 0.13, -0.66, 0.2], boots);
  });
  const torso = mul(hips, RX(lean));
  const tw = o.thin ? 0.26 : 0.3;
  sc.box(torso, [-tw, 0, -0.18, tw, 0.7 + (o.breath || 0) * 0.03, 0.18], shirt, { shadow: true, decals: { pz: o.uniform === false ? null : F => {
    if (o.uniform !== true && !o.cap) return;
    F.quad(0, 0.86, 1, 1, '#3a2a1c'); F.quad(0.44, 0.87, 0.56, 0.99, '#d9b45a', 1, 0.3);       // belt + buckle
    F.quad(0.6, 0.22, 0.84, 0.4, '#b08c55'); F.quad(0.16, 0.22, 0.4, 0.4, '#b08c55');          // pockets
    F.quad(0.62, 0.12, 0.82, 0.18, '#2f6fe0'); F.quad(0.49, 0.1, 0.51, 0.85, '#a8874f');      // name badge, placket
  } } });
  // arms (pivot at the shoulders)
  const armSw = Math.sin(ph) * 0.85 * run;
  let aL = -armSw, aR = armSw, zL = 0.08, zR = -0.08;
  if (o.hands === 'knees') { aL = aR = -0.15; zL = 0.18; zR = -0.18; }
  if (o.hands === 'pad') { aL = aR = -1.25; zL = -0.35; zR = 0.35; }
  if (o.hands === 'mouth') { aL = aR = -2.3; zL = -0.45; zR = 0.45; }
  if (o.hands === 'whistle') { aL = -2.5; zL = -0.35; aR = armSw; }
  if (o.armL != null) aL = o.armL; if (o.armR != null) aR = o.armR;
  const hand = [];
  [[-tw - 0.1, aL, zL, 'L'], [tw + 0.1, aR, zR, 'R']].forEach(([ax, a, zr, side]) => {
    const A = mul(torso, chain(T(ax, 0.64, 0), RZ(zr), RX(a)));
    sc.box(A, [-0.1, -0.6, -0.1, 0.1, 0.06, 0.1], shirt);
    sc.box(A, [-0.09, -0.75, -0.09, 0.09, -0.58, 0.09], skin);
    hand.push(A);
  });
  if (o.hands === 'pad') sc.box(mul(torso, T(0, 0.28, 0.55)), [-0.2, -0.04, -0.06, 0.2, 0.06, 0.06], '#1a1824', { bias: -0.2 });
  if (o.lathi) { const Lm = mul(hand[1], chain(T(0, -0.68, 0), RX(0.3 + (o.lathiA || 0)))); sc.box(Lm, [-0.035, -0.75, -0.035, 0.035, 0.7, 0.035], '#d8b25a', { bias: -0.05 }); }
  // head
  const head = mul(torso, chain(T(0, 0.72, 0.0), RY(o.look || 0), RX(-(o.nod ?? bend * 0.8))));
  const fd = o.face === 'blank' ? (F => { F.quad(0.2, 0.36, 0.4, 0.52, '#000000', 0.2); F.quad(0.6, 0.36, 0.8, 0.52, '#000000', 0.2); F.quad(0.4, 0.74, 0.6, 0.77, '#000000', 0.12); }) : faceDecal(o);
  sc.box(head, [-0.28, 0, -0.27, 0.28, 0.56, 0.27], skin, { decals: fd ? { pz: fd } : null });
  if (o.cap) {
    sc.box(head, [-0.3, 0.5, -0.29, 0.3, 0.68, 0.29], '#a07e46');
    sc.box(head, [-0.29, 0.5, 0.26, 0.29, 0.55, 0.46], '#2b2420');
    sc.box(head, [-0.07, 0.56, 0.285, 0.07, 0.64, 0.3], '#e8c25a');
  }
  if (o.hair) sc.box(head, [-0.3, 0.44, -0.3, 0.3, 0.62, 0.22], o.hair);
  if (o.whistle) {
    const wm = mul(head, T(0.05, 0.13, 0.3)); sc.box(wm, [-0.04, -0.03, 0, 0.1, 0.05, 0.16], '#d9dde8', { bias: -0.3 });
    const a = ap(wm, [0, 0, 0]), b = ap(torso, [0.12, 0.62, 0.19]), c = ap(torso, [-0.1, 0.62, 0.19]);
    sc.wire([a, b, c, a], '#e8384f', 2);
  }
  return { head, torso, hips, root, mouth: ap(head, [0, 0.15, 0.32]), headC: ap(head, [0, 0.28, 0]) };
}

function faceDecal(o) {
  const ex = (o.eyes || 0) * 0.07;
  if (typeof o.face === 'function') return o.face;
  return F => {
    const K = '#17110d';
    if (o.face === 'gamer' || o.face === 'scared') {
      const sc = o.face === 'scared';
      F.quad(0.2 + ex, sc ? 0.3 : 0.4, 0.4 + ex, sc ? 0.55 : 0.52, sc ? '#ffffff' : '#ffffff', 1, 1);
      F.quad(0.6 + ex, sc ? 0.3 : 0.4, 0.8 + ex, sc ? 0.55 : 0.52, '#ffffff', 1, 1);
      F.quad(0.26 + ex, sc ? 0.38 : 0.43, 0.34 + ex, sc ? 0.48 : 0.5, K); F.quad(0.66 + ex, sc ? 0.38 : 0.43, 0.74 + ex, sc ? 0.48 : 0.5, K);
      if (sc) F.quad(0.38, 0.66, 0.62, 0.86, '#3a1010'); else F.quad(0.38, 0.72, 0.62, 0.76, K);
      return;
    }
    const copy = o.face === 'copy';
    const j = copy ? 0.04 : 0;
    // brows
    F.quad(0.16, 0.26 - j, 0.42, 0.32 - j, K); F.quad(0.58, 0.27 + j, 0.84, 0.33 + j, K);
    // eyes (white + pupil)
    const eh = copy ? 0.2 : 0.14;
    F.quad(0.2, 0.37, 0.4, 0.37 + eh, '#ffffff'); F.quad(0.6, 0.37, 0.8, 0.37 + eh, '#ffffff');
    F.quad(0.25 + ex, 0.39, 0.35 + ex, 0.37 + eh - 0.02, K); F.quad(0.65 + ex, 0.39, 0.75 + ex, 0.37 + eh - 0.02, K);
    // moustache (big handlebar)
    F.poly([[0.14, 0.7 + j], [0.3, 0.62], [0.5, 0.65], [0.7, 0.62], [0.86, 0.7 - j], [0.8, 0.74], [0.6, 0.7], [0.5, 0.72], [0.4, 0.7], [0.2, 0.74]], K);
    // mouth
    if (o.mouth === 'o') F.quad(0.43, 0.76, 0.57, 0.9, '#3a1010');
    else if (o.mouth === 'shut') { F.quad(0.4, 0.78, 0.6, 0.8, K); F.quad(0.08, 0.6, 0.2, 0.7, '#e07a6a', 0.7); F.quad(0.8, 0.6, 0.92, 0.7, '#e07a6a', 0.7); }
    else F.quad(0.42, 0.79, 0.58, 0.82, K);
  };
}

// breath puffs: little white cubes from a mouth, drifting and fading (world space)
function puffs(sc, list, t) {
  for (const p of list) {
    const a = t - p.t; if (a < 0 || a > 1.5) continue;
    const k = a / 1.5;
    for (let i = 0; i < 4; i++) {
      const r = (0.08 + 0.2 * k) * (p.s || 1) * (0.6 + 0.5 * hash(i * 3.1 + p.t));
      const off = [(hash(i + p.t * 7) - 0.5) * 0.3 * (p.s || 1), (hash(i * 2 + p.t) - 0.3) * 0.25 * (p.s || 1), (hash(i * 5 + p.t * 3) - 0.5) * 0.3 * (p.s || 1)];
      const c = [p.pos[0] + p.dir[0] * a * 0.9 + off[0] * (1 + k), p.pos[1] + p.dir[1] * a * 0.9 + a * 0.35 + off[1], p.pos[2] + p.dir[2] * a * 0.9 + off[2] * (1 + k)];
      sc.box(chain(T(c[0], c[1], c[2]), RY(i + p.t), RX(i * 0.7)), [-r, -r, -r, r, r, r], '#f4f6ff', { alpha: 0.85 * (1 - k) * (1 - k), emit: 0.6, noLine: true, bias: -0.4 });
    }
  }
}

// sky: vertical gradient from the horizon line, moon + stars, rolled with the camera
function sky(ctx, R, t, o = {}) {
  const hz = R.dirToScreen([Math.sin(R.c.yaw || 0), 0, Math.cos(R.c.yaw || 0)]);
  const hy = hz ? hz[1] : (R.c.pitch > 0 ? -2000 : 4000);
  ctx.save();
  ctx.translate(540, hy); ctx.rotate(-(R.c.roll || 0));
  const g = ctx.createLinearGradient(0, -2600, 0, 0);
  const top = o.top || '#2c3bd4', mid = o.mid || '#7a55f0', low = o.low || '#ff7fb6';
  g.addColorStop(0, top); g.addColorStop(0.55, mid); g.addColorStop(1, low);
  ctx.fillStyle = g; ctx.fillRect(-2000, -6000, 4000, 6000);
  ctx.fillStyle = low; ctx.fillRect(-2000, 0, 4000, 4000);
  ctx.restore();
  // stars
  ctx.save(); ctx.fillStyle = '#ffffff';
  for (let i = 0; i < 90; i++) {
    const az = hash(i * 1.7) * Math.PI * 2, el = 0.15 + hash(i * 3.9) * 1.2;
    const p = R.dirToScreen([Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)]); if (!p) continue;
    ctx.globalAlpha = 0.5 + 0.5 * Math.sin(t * 3 + i); const r = 1.5 + hash(i) * 2.5; ctx.fillRect(p[0] - r / 2, p[1] - r / 2, r, r);
  }
  ctx.restore();
  // moon (a blocky square moon, game style)
  const md = o.moon || [0.28, 0.42, 1];
  const mp = R.dirToScreen(md);
  if (mp) {
    const r = R.f * 0.06;
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const gg = ctx.createRadialGradient(mp[0], mp[1], r * 0.5, mp[0], mp[1], r * 4); gg.addColorStop(0, 'rgba(255,244,214,0.55)'); gg.addColorStop(1, 'rgba(255,244,214,0)');
    ctx.fillStyle = gg; ctx.fillRect(mp[0] - r * 4, mp[1] - r * 4, r * 8, r * 8); ctx.restore();
    ctx.save(); ctx.translate(mp[0], mp[1]); ctx.rotate(-(R.c.roll || 0) + 0.12);
    ctx.fillStyle = '#fff6da'; ctx.fillRect(-r, -r, 2 * r, 2 * r);
    ctx.fillStyle = '#e9dcb4'; ctx.fillRect(-r * 0.5, -r * 0.4, r * 0.4, r * 0.4); ctx.fillRect(r * 0.2, r * 0.25, r * 0.5, r * 0.35); ctx.fillRect(-r * 0.2, r * 0.55, r * 0.25, r * 0.2);
    ctx.restore();
  }
}

function makeRenderer() {
  const R = new Renderer();
  R.amb = [0.42, 0.4, 0.66]; R.sun = B3.norm([-0.5, 0.75, 0.42]); R.sunCol = [0.34, 0.34, 0.48]; R.lightK = 0.9;
  R.fogCol = [0.62, 0.36, 0.78]; R.fog0 = 45; R.fog1 = 200; R.outline = 0.45; R.lineW = 3;
  R.shadowDir = B3.norm([0.55, -1, -0.35]); R.shadowA = 0.38; R.shadowCol = '#241650';
  return R;
}

module.exports = { HOUSES, LAMPS, ROOM_HOUSE, GAME, town, person, puffs, sky, makeRenderer, winLight, Scene, scooter };
