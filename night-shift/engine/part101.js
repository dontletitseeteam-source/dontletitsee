// IN THIS TOWN #1 "Everyone got GTA 6" (package P1 x P5, RESEARCH.md v6 / v6.1). Voiced: Tate Dalton, flat deadpan.
// Look: BLOCKY TOY-TOWN (box3d.js + sets_town.js), game camera (front tracking, drone, top-down, snap zooms, whip pans), meme edit
// (memecap.js: outlined captions, red circle, stickers, freeze + record scratch). Story: everyone in town stays in gaming; the night
// chowkidar jogs his round alone ("huss, huss, huss"), whistling at every door. The viewer sees from frame 1 what he doesn't: a giant
// blank-faced copy of him jogging behind him in his rhythm. At the last house he stops to breathe; the huss doesn't stop. Every
// window pauses: they weren't playing, they were hiding. "And I just stopped running." End: the giant runs the round, wearing his
// face and cap. Hindi cut (v6.5): same 12 lines, so a Hindi timeline re-times every shot through K.
const D = require('./draw');
const L4 = require('./look4');
const TW = require('./sets_town');
const MC = require('./memecap');
const { W, H, clamp, lerp, E, shake, hash, noise1 } = D;

module.exports = function build(TL) {
const Ln = id => TL.lines[id - 1];
const Wd = (id, k) => Ln(id).words[k].start;
const S0 = id => Ln(id).start - 0.04;
const END = TL.duration;
const K = {
  town: Wd(1, 2), every: Wd(1, 3), gta: Wd(1, 5), nobody: S0(2), weeks: Wd(2, 3), except: Wd(3, 0), chow: Wd(3, 2) + 0.36,
  h1: Wd(4, 0), h2: Wd(4, 1), h3: Wd(4, 2), blow: S0(5), whistle: Wd(5, 3), doors: Wd(5, 4), know: Wd(5, 7), someone: Wd(5, 10),
  looks: S0(6), tonight: S0(7), last: Wd(7, 1), stopped: Wd(7, 6), gap: Ln(7).end, but: S0(8), g1: Wd(8, 2), g2: Wd(8, 3), g3: Wd(8, 4),
  didnt: Wd(8, 5), right: S0(9), behind: Wd(9, 3), rhythm: Wd(9, 5), windows: S0(10), paused: Wd(10, 5), playing: S0(11),
  hiding: Wd(11, 3), hidingW: Wd(11, 5), and: S0(12), stopRun: Wd(12, 3), running: Wd(12, 4), end: Ln(12).end,
};
K.black = K.running + 0.42; K.outro = Ln(12).end + 0.12; K.loop = END - 0.5;
// giant breaths heard in the gap and under L8 (mix.py uses these too)
K.gh = [K.gap + 0.25, K.gap + 0.75, K.g1, K.g2, K.g3];
K.sync = []; for (let tt = K.behind; tt < K.windows + 0.6; tt += 0.6429) K.sync.push(+tt.toFixed(3));   // dotted quarters at 140 bpm
K.endHuss = [K.outro + 0.3, K.outro + 0.95, K.outro + 1.6];

// ---------- motion ----------
const V = 4.2, ZSTOP = 3.7, TSTOP = K.stopped - 0.05;
const fz = x => (x < 0.8 ? x * x / 1.6 : x - 0.4);
const zc = t => ZSTOP + V * fz(Math.max(0, TSTOP - t));
const runA = t => clamp((TSTOP - t) / 0.7);
const PH = t => t * 2 * Math.PI * 1.25;
const bendA = t => E.inOut(clamp((t - TSTOP + 0.15) / 0.55));
const zg = t => zc(t) + lerp(4.6, 3.6, clamp((t - TSTOP) / 2.0)) - 0.9 * E.inOut(clamp((t - K.and) / 1.0));
const jogPuffs = []; for (let tt = 1.45; tt < TSTOP - 0.3; tt += 0.8) jogPuffs.push(tt);   // none in the first 1.4 s: frame 1 stays clean
const myHuss = [K.h1, K.h2, K.h3, TSTOP + 0.25, TSTOP + 0.7, TSTOP + 1.1].concat(K.sync);
const gHuss = jogPuffs.concat(K.gh, K.sync);
const nearAny = (t, arr, w) => arr.some(x => t >= x - 0.05 && t < x + w);
const DUMMY = { box() {}, wire() {} };
const R = TW.makeRenderer();

function meO(t, o = {}) {
  const r = runA(t), b = bendA(t);
  let mouth = nearAny(t, myHuss, 0.35) ? 'o' : null;
  if (t > K.gap + 0.15 && t < K.behind) mouth = 'shut';
  return { x: 0, z: zc(t), yaw: Math.PI, run: r, phase: PH(t), bend: b, hands: b > 0.5 ? 'knees' : 'run', cap: true, lathi: b < 0.5, uniform: true,
    mouth, nod: b * 0.9, breath: nearAny(t, myHuss, 0.3) ? 1 : 0, eyes: 0, ...o };
}
function gO(t, o = {}) {
  const r = runA(t), b = E.inOut(clamp((t - K.right - 0.1) / 0.6));
  let bend = b, nod = b * 0.9;
  let crouch = 0; if (t > K.and) { const k = E.inOut(clamp((t - K.and) / 1.0)); bend = lerp(b, 1.5, k); nod = lerp(nod, 1.45, k); }
  return { x: 0, z: zg(t), yaw: Math.PI, s: 3.4, run: r, phase: PH(t), bend, nod, crouch, hands: b > 0.5 ? 'knees' : 'run', uniform: true, face: 'blank',
    breath: nearAny(t, gHuss, 0.3) ? 1 : 0, skin: '#c9bcaa', shirt: '#b59d70', pants: '#5e4b33', ...o };
}
const mouthAt = (fn, t) => TW.person(DUMMY, fn(t)).mouth;
const myHead = t => TW.person(DUMMY, meO(t)).headC;
const gHead = t => TW.person(DUMMY, gO(t)).headC;
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const mixp = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const cx = x => clamp(x, 170, 910);
// puffs: his own (forward, small) and the giant's (big; after the stop they drift down past his face)
function puffList(t, o = {}) {
  const L = [];
  if (!o.noMe) for (const tt of myHuss.concat(jogPuffs)) if (t >= tt && t - tt < 1.5) L.push({ t: tt, pos: mouthAt(meO, tt), dir: [0.05, 0.15, -0.5], s: 1 });
  if (!o.noGiant) for (const tt of gHuss) if (t >= tt && t - tt < 1.5) {
    const m = mouthAt(gO, tt);
    if (tt > TSTOP + 0.4 && tt < K.behind) { const hd = [0.0, 1.55, zc(tt) + 0.05]; L.push({ t: tt, pos: m, dir: [(hd[0] - m[0]) / 1.0, (hd[1] - m[1]) / 1.0, (hd[2] - m[2]) / 1.0], s: 1.8 }); }
    else if (tt >= K.behind - 0.1) continue;   // keep the blank face clear from the reveal on
    else L.push({ t: tt, pos: m, dir: [0, -0.1, -0.9], s: 2.4 });
  }
  return L;
}
const ST = t => {
  const s = {};
  if (t >= K.paused) s.pause = K.paused;
  if (t >= K.hidingW + 0.25) { s.hide = K.hidingW + 0.25; s.hideWave = 40; s.hideZ0 = 0; s.hideDur = 0.7; }
  return s;
};
function world(ctx, t, cam, o = {}) {
  const sc = new TW.Scene();
  const st = { ...ST(t), ...(o.st || {}) };
  TW.town(sc, t, st);
  if (!o.noMe) TW.person(sc, meO(t, o.me));
  if (!o.noGiant) TW.person(sc, gO(t, o.giant));
  if (o.extra) o.extra(sc, t);
  TW.puffs(sc, puffList(t, o), t);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  R.setCam(cam); TW.sky(ctx, R, t); R.render(ctx, sc, cam);
}
const look = (from, to, fov = 50, roll = 0) => {
  const dx = to[0] - from[0], dy = to[1] - from[1], dz = to[2] - from[2];
  return { x: from[0], y: from[1], z: from[2], yaw: Math.atan2(dx, dz), pitch: -Math.atan2(dy, Math.hypot(dx, dz)), fov, roll };
};
const sh = (t, t0, a, d = 0.35) => { const [x, y] = shake(t, t0, a, d); return [x * 0.004, y * 0.004]; };
const scrPt = (p) => R.P(p);              // world -> screen with the last camera
const shots = [];
const shot = (name, start, draw, meta = {}) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.3, col = '255,255,255') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
let OV = null;   // per-frame screen positions shared with overlays

// 1. HOOK (frame 1 = the poster): telephoto front, the chowkidar jogging at us, the giant blank-faced copy right behind him;
//    red circle on the giant's head at 0.45 s
shot('hook', 0, (ctx, t, lt) => {
  const z = zc(t), [ox, oy] = sh(t, 0.05, 6);
  const cam = look([0.35 + ox, 1.05 + oy, z - 8.6], [0, 3.6, z + 3], 44, -0.02);
  world(ctx, t, cam);
  OV = { g: scrPt([0, 6.4, zg(t) + 0.2]), me: scrPt([0, 1.6, z]) };
}, { capY: () => 1640, ov: (ctx, t, lt) => { if (OV && OV.g) MC.circle(ctx, OV.g[0], OV.g[1] + 10, 175, 190, lt - 0.45, { ax: 930, ay: 760 }); } });
// "everyone got" — snap zoom into a lit first-floor window: two gamers' square heads in the flicker
shot('win', K.every - 0.04, (ctx, t, lt) => {
  const k = E.outExpo(clamp(lt / 0.25));
  world(ctx, t, look([9.0, 4.15, 50.6], [6.1, 4.35, 50.0], lerp(56, 40, k), 0.03), { st: { openRoom: true }, noMe: true, noGiant: true });
}, { capY: () => 1520 });
// "GTA 6." — drone over the lane, every window flickering; a game-pad sticker pops
shot('drone', K.gta - 0.04, (ctx, t, lt) => {
  const k = lt / 1.2;
  world(ctx, t, look([0, 17 - k * 1.5, 95 + k * 3], [0, 0, 60 + k * 3], 52, -0.05 + k * 0.04));
}, { capY: () => 1560, ov: (ctx, t, lt) => MC.pad(ctx, 790, 560, lt - 0.08, 1.15) });
// 2. "Nobody's been outside" — a cricket bat and ball left in the lane, cobwebs; low and close
shot('bat', K.nobody, (ctx, t, lt) => {
  const z0 = 66;
  world(ctx, t, look([0.2 + lt * 0.2, 0.55, z0 - 1.6], [1.2, 0.3, z0 + 0.5], 44, 0.05), { noMe: true, noGiant: true, extra: (sc) => {
    for (const dx of [-0.13, 0, 0.13]) sc.box(TW_T(1.4 + dx, 0, z0 + 1.2, 0), [-0.025, 0, -0.025, 0.025, 0.72, 0.025], '#f2e2b8', { shadow: true });
    sc.box(TW_T(1.4, 0.72, z0 + 1.2, 0), [-0.16, 0, -0.02, 0.16, 0.03, 0.02], '#f2e2b8');
    sc.wire([[1.27, 0.7, z0 + 1.2], [1.1, 0.25, z0], [1.53, 0.5, z0 + 1.2]], 'rgba(235,235,255,0.6)', 1.5);
    sc.box(TW_T(1.1, 0.06, z0, 0.6), [-0.11, -0.04, -0.4, 0.11, 0.04, 0.55], '#e0b46a', { shadow: true });
    sc.box(TW_T(1.1, 0.06, z0, 0.6), [-0.04, -0.03, -0.85, 0.04, 0.03, -0.45], '#3a2a1c');
    sc.box(TW_T(0.35, 0.07, z0 + 0.5, 0), [-0.07, -0.07, -0.07, 0.07, 0.07, 0.07], '#d8243a', { shadow: true });
    for (let i = 0; i < 7; i++) { const a = i / 7 * Math.PI; sc.wire([[1.1, 0.1, z0], [1.1 + Math.cos(a) * 0.9, 0.0 + Math.sin(a) * 0.5, z0 + 0.6]], 'rgba(235,235,255,0.55)', 1.5); }
    for (const r of [0.3, 0.55, 0.8]) { const p = []; for (let i = 0; i <= 7; i++) { const a = i / 7 * Math.PI; p.push([1.1 + Math.cos(a) * r, Math.sin(a) * r * 0.55 + 0.02, z0 + 0.6 * r / 0.9]); } sc.wire(p, 'rgba(235,235,255,0.45)', 1.2); }
  } });
}, { capY: () => 1520 });
// "in three weeks." — 10-minute-delivery bags piled up to the top of a door; DAY 21 sticker
shot('bags', Wd(2, 3) - 0.04, (ctx, t, lt) => {
  const h = TW.HOUSES.find(h => h.side === -1 && !h.shop && h.z0 > 25), zd = h.z0 + (0.5 + 1.6) / 2 * 1;
  const k = E.outExpo(clamp(lt / 0.3));
  world(ctx, t, look([1.8, 1.4, zd - 3.4 + k * 0.6], [-4.4, 1.25, zd], lerp(56, 44, k)), { noMe: true, noGiant: true, extra: (sc) => {
    const cols = ['#c98f55', '#e8a85f', '#b97d45', '#f0c27a', '#a86d3c'];
    let n = 0; for (let row = 0; row < 5; row++) for (let i = 0; i < 4 - (row > 2 ? 1 : 0); i++) {
      const w = 0.42 + hash(n * 3.3) * 0.12, hh = 0.36 + hash(n * 5.1) * 0.12;
      sc.box(TW_T(-4.3, row * 0.44, zd - 0.6 + i * 0.42 + (row % 2) * 0.12, (hash(n) - 0.5) * 0.3), [-w / 2 * 0.8, 0, -w / 2, w / 2 * 0.8, hh, w / 2], cols[n % 5], { shadow: row === 0, decals: { px: F => { F.quad(0.2, 0.15, 0.8, 0.35, '#ffffff', 0.8); F.quad(0.3, 0.2, 0.7, 0.3, '#ff3b3b', 0.9); } } }); n++;
    }
  } });
}, { capY: () => 1560, ov: (ctx, t, lt) => MC.calendar(ctx, 800, 520, lt - 0.12, 'DAY 21', 1) });
// 3. "Except me." — snap zoom to his face, deadpan, jogging; freeze-zoom punch
shot('except', K.except - 0.04, (ctx, t, lt) => {
  const z = zc(t), k = E.outExpo(clamp(lt / 0.2));
  const tt = lt > 0.42 ? K.except + 0.42 : t;              // meme freeze on "me."
  const hd = myHead(tt);
  world(ctx, tt, look(add(hd, [0.15, 0.0, -3.0]), add(hd, [0, -0.05, 0]), lerp(40, lerp(17, 13, clamp((lt - 0.42) / 0.5)), k)), { me: { eyes: 0, mouth: null } });
  if (lt > 0.42) { flash(ctx, t, K.except + 0.38, 0.5, 0.2); }
}, { capY: () => 1560 });
// "The night chowkidar." — side tracking profile with the lathi; character card
shot('name', K.chow - 0.36, (ctx, t, lt) => {
  const hd = myHead(t);
  world(ctx, t, look(add(hd, [-3.1, -0.45, -0.9]), add(hd, [0, -0.35, 0]), 46));
}, { capY: () => 1600, ov: (ctx, t, lt) => MC.nameCard(ctx, 540, 250, lt - 0.3, 'NIGHT CHOWKIDAR', 'STAMINA', 0.78 - lt * 0.05) });
// 4. HUSS x3 — the beat drops; each huss a new game angle + a HUSS pop + puff
shot('h1', K.h1 - 0.05, (ctx, t, lt) => {
  const z = zc(t), [ox, oy] = sh(t, K.h1, 10);
  world(ctx, t, look([0.6 + ox, 0.45 + oy, z - 3.6], [0, 1.45, z], 50, 0.06));
  OV = { m: scrPt(mouthAt(meO, t)) };
}, { capY: () => 1640, ov: (ctx, t, lt) => { if (OV.m) MC.word(ctx, cx(OV.m[0] + 160), OV.m[1] - 60, lt - 0.05, 'HUSS', { rot: -0.18, s: 1.1 }); } });
shot('h2', K.h2 - 0.05, (ctx, t, lt) => {
  const z = zc(t), [ox, oy] = sh(t, K.h2, 8);
  world(ctx, t, look([4.2 + ox, 7.0 + oy - lt * 0.6, z - 9.5], [0, 2.4, z + 1.8], 48, 0.06));
  OV = { m: scrPt(mouthAt(meO, t)) };
}, { capY: () => 1640, ov: (ctx, t, lt) => { if (OV.m) MC.word(ctx, cx(OV.m[0] - 140), OV.m[1] - 80, lt - 0.05, 'HUSS', { rot: 0.14, s: 1.2 }); } });
shot('h3', K.h3 - 0.05, (ctx, t, lt) => {
  const z = zc(t), [ox, oy] = sh(t, K.h3, 10);
  world(ctx, t, look([2.2 + ox, 0.8 + oy, z - 2.3 + lt * 2.0], [0, 1.4, z + 0.2], 52, -0.08));
  OV = { m: scrPt(mouthAt(meO, t)) };
}, { capY: () => 1640, ov: (ctx, t, lt) => { if (OV.m) MC.word(ctx, cx(OV.m[0] - 120), OV.m[1] - 90, lt - 0.05, 'HUSS', { rot: -0.1, s: 1.35, col: '#ffe14a' }); } });
// 5. "I blow my whistle" — at a door, cheeks out
shot('whistle', K.blow, (ctx, t, lt) => {
  const z = zc(t), [ox, oy] = sh(t, K.whistle, 6, 0.4);
  const hd = myHead(t);
  world(ctx, t, look(add(hd, [-1.3 + ox, 0.05 + oy, -1.9]), add(hd, [0, -0.2, 0]), 38, 0.03), { me: { whistle: 1, hands: 'whistle', mouth: 'shut' } });
}, { capY: () => 1600 });
// "at every door," — three doors in quick cuts (whistle each time)
shot('doors', K.doors - 0.04, (ctx, t, lt) => {
  const i = Math.min(2, Math.floor(lt / 0.34)), z = zc(t);
  const xs = [0.9, -0.8, -0.6][i], hd = add(myHead(t), [xs, 0, 0]);
  const cams = [look(add(hd, [-2.4, -0.6, -3.4]), add(hd, [0, -0.4, 0]), 46, 0.05), look(add(hd, [2.2, 0.8, -2.9]), add(hd, [0, -0.4, 0]), 44, -0.06), look(add(hd, [0.4, -1.3, -3.4]), add(hd, [0, -0.3, 0]), 50, 0.0)];
  world(ctx, t, cams[i], { me: { whistle: 1, hands: 'whistle', mouth: 'shut', x: xs } });
  flash(ctx, t, K.doors - 0.04 + i * 0.34, 0.35, 0.12);
}, { capY: () => 1640 });
// "so they know someone's still out here." — drone behind/above: the giant right behind him; red circle on it
shot('drone2', K.know - 0.04, (ctx, t, lt) => {
  const z = zc(t);
  world(ctx, t, look([5.0, 10.5 - lt * 0.6, z - 11 + lt * 0.8], [0, 2.6, z + 2.2], 46, 0.04));
  OV = { g: scrPt([0, 4.6, zg(t)]) };
}, { capY: () => 1660, ov: (ctx, t, lt) => { if (OV.g) MC.circle(ctx, OV.g[0], OV.g[1], 200, 330, t - K.someone + 0.1, { ax: 950, ay: 380 }); } });
// 6. "Nobody looks up." — inside a first-floor room: the family gaming; behind them the giant's blank face slides past the window
shot('room', K.looks, (ctx, t, lt) => {
  const zr = 50;
  const cam = look([4.6 + 5.6, 4.45, zr + 0.1], [4.6, 4.85, zr], 46, 0.0);
  const k = E.out(clamp(lt / 0.55)), gz = lerp(zr + 4.5, zr, k);
  world(ctx, t, cam, { st: { openRoom: true }, noMe: true, giant: { z: gz, x: 0.9, yaw: Math.PI / 2, bend: 0.62 * k, nod: 0.25 * k, run: 1 - k, phase: t * 7.85, hands: 'run' } });
}, { capY: () => 1680 });
// 7. "Tonight," — the last house closing the lane, one window lit, the moon
shot('lasthouse', K.tonight, (ctx, t, lt) => {
  world(ctx, t, look([1.2, 1.6, 15 - lt * 1.5], [0, 3.6, -1], 44, 0.02), { noMe: true, noGiant: true });
}, { capY: () => 1500 });
// "at the last house," — side profile, tight: he jogs in and slows
shot('arrive', K.last - 0.04, (ctx, t, lt) => {
  const z = zc(t);
  const hd = myHead(t);
  world(ctx, t, look([-3.6, 1.45, hd[2] + 0.2], [0, 1.3, hd[2] + 0.25], 44), { me: { lathi: false } });
}, { capY: () => 1640 });
// "I stopped to breathe." — closer: hands on knees, panting puffs
shot('stop', K.stopped - 0.04, (ctx, t, lt) => {
  const z = zc(t);
  const hd = myHead(t);
  world(ctx, t, look(add(hd, [-1.9, -0.25, -2.0]), add(hd, [0, -0.4, 0.2]), 42, 0.03), { me: { lathi: false } });
}, { capY: () => 1660 });
// 8. the gap + "But the huss, huss, huss" — extreme close on his face: he holds his breath; the breath keeps coming, past his face
shot('hold', K.gap, (ctx, t, lt) => {
  const z = zc(t), eyes = -E.inOut(clamp((t - K.g1) / 1.6));
  const push = clamp((t - K.gap) / (K.didnt - K.gap));
  const hd = myHead(t);
  world(ctx, t, look(add(hd, [-1.0, 0.08, -1.15]), add(hd, [0, -0.02, 0]), lerp(32, 24, push), 0.02), { me: { eyes } });
  OV = { h: scrPt(hd) };
}, { capY: () => 1680, ov: (ctx, t, lt) => {
  for (const [i, gt] of K.gh.entries()) MC.word(ctx, 820 - (i % 2) * 60, 260 + i * 70, t - gt, 'huss', { rot: 0.18, s: 0.75 + i * 0.08, col: '#ff3b3b', size: 100, rise: 30 });
} });
// "didn't stop." — FREEZE FRAME + record scratch, red circle on the breath that isn't his
shot('freeze', K.didnt - 0.04, (ctx, t, lt) => {
  const tf = K.didnt - 0.06, hd = myHead(tf);
  const zoom = lerp(24, 19, E.out(clamp(lt / 0.5)));
  world(ctx, tf, look(add(hd, [-1.0, 0.08, -1.15]), add(hd, [0, -0.02, 0]), zoom, 0.02), { me: { eyes: -1 } });
  MC.freezeFx(ctx, lt);
  const pl = puffList(tf, { noMe: true }); const last = pl[pl.length - 1];
  OV = { p: last ? scrPt(add(last.pos, [last.dir[0] * (tf - last.t) * 0.9, last.dir[1] * (tf - last.t) * 0.9 + (tf - last.t) * 0.35, last.dir[2] * (tf - last.t) * 0.9])) : null };
}, { capY: () => 1680, ov: (ctx, t, lt) => { if (OV.p) MC.circle(ctx, OV.p[0], OV.p[1], 170, 150, lt - 0.12, { ax: 150, ay: 420 }); } });
// 9. "It was right" — his eyes all the way to the side, slow push
shot('right', K.right, (ctx, t, lt) => {
  const z = zc(t);
  const hd = myHead(t);
  world(ctx, t, look(add(hd, [-0.95, 0.05, -1.25]), add(hd, [-0.02, 0.0, -0.1]), lerp(34, 27, clamp(lt / 0.75)), 0.04), { me: { eyes: -1 } });
}, { capY: () => 1680 });
// "behind me." — WHIP to over his shoulder, looking up at the giant bent over him, blank face; the beat drops
shot('reveal', K.behind - 0.05, (ctx, t, lt) => {
  const z = zc(t), [ox, oy] = sh(t, K.behind, 16, 0.5);
  const k = E.out(clamp(lt / 0.6)), hd = myHead(t), gh = gHead(t);
  world(ctx, t, look(add(hd, [1.5 + ox, -1.0 + oy, -4.4]), mixp(hd, gh, lerp(0.5, 0.62, k)), lerp(62, 56, k), 0.05), { me: { eyes: -1, mouth: 'o' } });
  flash(ctx, t, K.behind - 0.05, 0.8, 0.25);
}, { capY: () => 1700, whip: 1 });
// "In my rhythm." — wide profile: both bent over, panting in sync
shot('rhythm', K.rhythm - 0.3, (ctx, t, lt) => {
  const z = zc(t);
  world(ctx, t, look([-3.7, 3.0, z - 8.8], [0, 2.6, z + 1.6], 46, 0));
  OV = { m: scrPt(mouthAt(meO, t)), g: scrPt(mouthAt(gO, t)) };
}, { capY: () => 1640, ov: (ctx, t, lt) => {
  for (const s of K.sync) { if (OV.m) MC.word(ctx, OV.m[0] - 60, OV.m[1] - 70, t - s, 'huss', { s: 0.6, rot: -0.1 }); if (OV.g) MC.word(ctx, OV.g[0] - 120, OV.g[1] - 100, t - s, 'HUSS', { s: 1.1, rot: -0.12, col: '#ff3b3b' }); }
} });
// 10. "Then every window in town paused." — high wide down the lane to the last house; every window freezes, pause icon
shot('paused', K.windows, (ctx, t, lt) => {
  world(ctx, t, look([-2.4, 4.4, 33 - lt * 0.7], [4.6, 4.0, 13], 48, 0.0));
  if (t >= K.paused) flash(ctx, t, K.paused, 0.45, 0.2);
}, { capY: () => 1640, ov: (ctx, t, lt) => { if (t >= K.paused) MC.pauseIcon(ctx, 540, 520, t - K.paused, 1); } });
// 11. "They weren't playing." — outside, at the window: inside, the family is crouched behind the sofa, terrified; the TV is paused
shot('playing', K.playing, (ctx, t, lt) => {
  const zr = 50;
  const cam = look([1.6 - lt * 0.5, 4.75, zr - 0.25], [8.0, 4.2, zr + 0.1], 42, 0.03);
  world(ctx, t, cam, { st: { openRoom: true, famHide: true, curtain: E.out(clamp((t - K.hidingW - 0.05) / 0.22)) }, noMe: true, noGiant: true });
}, { capY: () => 1640 });
// "They were hiding." -> curtains snap shut, then every house goes dark in a wave toward us
shot('hide', K.hidingW + 0.2, (ctx, t, lt) => {
  world(ctx, t, look([-2.4, 4.3, 31.8 - lt * 0.5], [4.6, 4.0, 11.5], 46, 0.0));
}, { capY: () => 1640 });
// 12. "And I just" — close two-shot: the blank face comes down beside his head
shot('face', K.and, (ctx, t, lt) => {
  const up = { eyes: -1, mouth: 'o', bend: lerp(1, 0.55, E.inOut(clamp(lt / 0.6))), nod: lerp(0.9, -0.2, E.inOut(clamp(lt / 0.6))) };
  const hd = myHead(t), gh = gHead(t);
  world(ctx, t, look(add(hd, [1.3, -0.9, -4.0]), mixp(hd, gh, 0.6), 56, 0.04), { me: up });
}, { capY: () => 1700 });
// "stopped running." — the blank face fills the frame; blackout + skull on "running"
shot('black', K.stopRun - 0.04, (ctx, t, lt) => {
  const z = zc(t);
  if (t < K.black) {
    const k = E.in(clamp(lt / (K.black - K.stopRun))), hd = myHead(t), gh = gHead(t), tg = mixp(hd, gh, lerp(0.6, 1, k));
    world(ctx, t, look(add(hd, [lerp(1.3, 0.4, k), lerp(-0.9, 0.2, k), lerp(-4.0, -2.0, k)]), tg, lerp(56, 30, k), 0.04), { me: { eyes: -1, mouth: 'o', bend: 0.55, nod: -0.2 } });
  } else { ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H); }
}, { capY: () => 1700, ov: (ctx, t, lt) => { if (t >= K.black) MC.skull(ctx, 540, 960, t - K.black, 1.4); } });
// OUTRO (loop): the lane again; the giant runs the round alone now, wearing his face and his cap; his lathi on the road
shot('outro', K.outro, (ctx, t, lt) => {
  const zg2 = 30 - lt * 3.6;
  world(ctx, t, look([0.35, 1.05, zg2 - 13.5], [0, 4.0, zg2 + 2], 44, -0.02), { noMe: true, giant: { z: zg2, run: 1, bend: 0, nod: 0, phase: t * 2 * Math.PI * 1.25, face: 'copy', cap: true, hands: 'run' }, extra: (sc) => {
    sc.box(TW_T(-0.6, 0.04, zg2 - 6, 1.2), [-0.035, -0.035, -0.75, 0.035, 0.035, 0.75], '#d8b25a', { shadow: true });
    sc.box(TW_T(0.8, 0.02, zg2 - 8.5, 0.4), [-0.3, 0, -0.29, 0.3, 0.18, 0.29], '#a07e46', { shadow: true });
  } });
}, { capY: () => 1640, ov: (ctx, t, lt) => MC.abCard(ctx, lt - 0.2, 'Open your door for him?', 'OPEN', 'HIDE', 330) });

function TW_T(x, y, z, yaw) { const B3 = require('./box3d'); return B3.chain(B3.T(x, y, z), B3.RY(yaw)); }

return {
  look: 'v4', K, shots, grainAmt: 0.035,
  caption: (ctx, text, lt, o) => MC.caption(ctx, text, lt, o),
  post(ctx, canvas, t, cur, lt) {
    L4.bloom(ctx, canvas, 0.22);
    if (cur.meta.whip && lt < 0.16) L4.whip(ctx, canvas, 1 - lt / 0.16, 1);
    // punch-in bump on every cut (meme edit)
    const g = ctx.createRadialGradient(540, 900, 520, 540, 960, 1300); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(10,0,30,0.32)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  },
  overlay(ctx, t, cur, lt) { if (cur.meta.ov) { ctx.save(); cur.meta.ov(ctx, t, lt); ctx.restore(); } },
  cover(ctx, tt) {
    const { createCanvas } = require('@napi-rs/canvas');
    const s = shots[0];
    ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
    ctx.save(); s.draw(ctx, tt, tt); ctx.restore();
    ctx.setTransform(1, 0, 0, 1, 0, 0); L4.bloom(ctx, ctx.canvas, 0.2);
    const snap = createCanvas(W, H); snap.getContext('2d').drawImage(ctx.canvas, 0, 0);
    const g = ctx.createLinearGradient(0, 0, 0, 420); g.addColorStop(0, '#2a2fb8'); g.addColorStop(1, '#5b45d8');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.drawImage(snap, 0, 270);
    const gs = ctx.createLinearGradient(0, 250, 0, 330); gs.addColorStop(0, 'rgba(91,69,216,1)'); gs.addColorStop(1, 'rgba(91,69,216,0)');
    ctx.fillStyle = gs; ctx.fillRect(0, 250, W, 80);
    if (OV && OV.g) MC.circle(ctx, OV.g[0], OV.g[1] + 280, 175, 190, 1, { ax: 940, ay: 1050 });
    MC.caption(ctx, 'In this town,', 1, { y: 80, size: 84, rot: -0.015 });
    MC.caption(ctx, 'everyone got', 1, { y: 180, size: 84, rot: -0.015 });
    MC.caption(ctx, '[GTA 6...]', 1, { y: 300, size: 110, rot: -0.03 });
    MC.caption(ctx, '{Except me.}', 1, { y: 1790, size: 110, rot: -0.03 });
  },
};
};
