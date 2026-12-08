// NIGHT SHIFT S3 Ep 7 "The tent house at dawn" (NOW YOU'RE THE LAST GUEST). NO-VOICE build (nv_timeline.py 23): the shell has no
// network, so a paid voice take could not be downloaded; the story is told one serif sentence at a time over a morning shehnai on
// a Bhairav-ish phrase, birds, the clack of plastic chairs and his snoring. v5 recipe: a place everyone has been (the wedding tent
// the morning after), its most familiar figure made wrong in outline (the last uncle asleep in his chair, whose neck rises out of
// the tent), the place's own ritual as the trap (the tent man counts every chair back: "Every tent man does it. You pull the
// chair."), twist <= 5 words about "you" ("Now you're the last guest."). ANALYTICS 12-09, the one video change: no stand-alone
// role line and no note card; the two rules ride on action shots (8-12 s) and his neck grows on every snore from 0.15 s on, so
// something new happens every ~2 s through the 4-12 s stretch that cost half the viewers in the last curves. Bright dawn held
// until the tent comes down at ~35 s.
const D = require('./draw');
const T = require('./sets_tent');
const Wd8 = require('./sets_wedding');
const L4 = require('./look4');
const { W, H, clamp, lerp, E, shake } = D;

module.exports = function build(TL) {
const Ln = id => TL.lines[id - 1];
const Wd = (id, k) => Ln(id).words[k].start;
const S0 = id => Ln(id).start - 0.04;
const C2 = id => Ln(id).captions[1].start - 0.04;
const END = TL.duration;
const K = {
  asleep: C2(1) - 0.15, snore: S0(2), snoreW: Wd(2, 2), grow: C2(2), growW: Wd(2, 5), r1: S0(3), stackW: Wd(3, 2), r2: S0(4), twitch: Wd(4, 3),
  stack: S0(5), higher: C2(5), higherW: Wd(5, 5), count: S0(6), num: Wd(6, 2), missing: C2(6), one: S0(7), sleeping: C2(7),
  every: S0(8), pull: C2(8), pullW: Wd(8, 6), sky: S0(9), eyes: C2(9), eyesW: Wd(9, 6), bend: S0(10), face: C2(10), faceW: Wd(10, 6),
  down: S0(11), downW: Wd(11, 2), under: S0(12), wrap: C2(12), wrapW: Wd(12, 5), lift: S0(13), liftW: Wd(13, 2), youChair: S0(14),
  yourNeck: C2(14), twist: S0(15), vest: S0(16), vestW: Wd(16, 6), ask: S0(17), loop: END - 0.72,
};
K.cover = K.downW + 0.35;                                 // the cloth covers the frame
const dark = t => t >= K.cover && t < K.liftW;
// ---- his neck: grows on every snore (world px above his shoulders), the head jerks, a puff of breath in the cold air
const SN = [[0.15, 70], [2.7, 30], [K.snoreW + 0.1, 60], [K.growW, 170], [K.twitch + 0.55, 40], [K.higherW, 190], [K.sleeping + 0.6, 40]];
const neckAt = t => { let n = 840; for (const [ts, d] of SN) n += d * E.outBack(clamp((t - ts) / 0.4)); return n; };
const lastSn = t => { let l = -9; for (const [ts] of SN) if (t >= ts) l = ts; return l; };
const HO = (t, o = {}) => { const ls = t - lastSn(t); return { neck: neckAt(t), mist: ls, mouth: 0.35 + 0.65 * Math.exp(-ls * 2.5), tilt: 0.32 + 0.18 * Math.exp(-ls * 5) * Math.sin(ls * 18), ...o }; };
const headY = (t, fallen) => T.GROUND - (fallen ? 4 : 46) * 5 - 52 * 5 + 5 - neckAt(t);   // world y of his head (x 540, s 5)
const shots = [];
const shot = (name, start, draw, meta) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.35, col = '255,246,226') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pulse = (ctx, t, t0, a = 0.35, k = 2.2) => { if (t < t0) return; const v = a * Math.exp(-(t - t0) * k); if (v < 0.01) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createRadialGradient(540, 960, 300, 540, 960, 1200); g.addColorStop(0, 'rgba(200,20,40,0)'); g.addColorStop(1, `rgba(200,20,40,${v})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const sunAt = t => lerp(0.12, 0.55, clamp((t - K.stack) / (K.missing - K.stack)));
const tl = t => clamp((t - K.stack) / (K.count - K.stack));     // the time-lapse while you stack
const wide = (ctx, t, o = {}) => T.scene(ctx, t, { sunX: 330, sun: o.sun ?? sunAt(t), left: o.left ?? lerp(1, 0, tl(t)), towers: o.towers ?? lerp(0.3, 1, tl(t)), ...o, him: o.him === false ? null : HO(t, o.him || {}) });

// 1. HOOK: the bright tent at dawn, the last uncle asleep in the last chair, his neck rising out of the roof; he snores at 0.15 s
//    and the neck jumps, the bulbs swing, a puff of breath
shot('hook', 0, (ctx, t, lt) => {
  const [sx, sy] = shake(t, 0.15, 6, 0.35);
  L4.cam(ctx, 540, lerp(915, 900, clamp(lt / 1.7)), lerp(0.94, 0.98, E.out(clamp(lt / 1.7))), t, { hand: 4, sx, sy });
  wide(ctx, t, { rattle: 6 * Math.exp(-Math.max(0, t - 0.15) * 3) });
}, {});
// One uncle is still asleep. — closer on his body: folded hands rising with each breath, then tilt all the way up the neck
shot('asleep', K.asleep, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.asleep - 0.5) / (K.snore - K.asleep - 0.5)));
  L4.cam(ctx, 540, lerp(1240, headY(t) + 80, k), lerp(2.0, 2.3, k), t, { hand: 4, seed: 2 });
  wide(ctx, t, {});
}, { capY: lt => 1700 });
// 2. And every snore, — his face up in the sky, mouth open; the snore puffs the breath out and the head jumps up out of frame
shot('snore', K.snore, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.snoreW + 0.1, 10, 0.4);
  const lag = clamp((t - K.snoreW - 0.35) / 0.6);
  L4.cam(ctx, 560, headY(Math.min(t, K.snoreW + 0.1)) * (1 - E.inOut(lag)) + headY(t) * E.inOut(lag) + 30, 4.0, t, { hand: 5, seed: 3, sx, sy });
  wide(ctx, t, { him: { eyes: 0 } });
}, { capY: () => 1640 });
// his neck grows a little more. — low wide: the neck shoots up, the crows burst off the roof, the frame rattles
shot('grow', K.grow, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.growW, 12, 0.5);
  L4.cam(ctx, 540, lerp(820, 700, E.inOut(clamp(lt / 2.2))), 0.9, t, { hand: 4, seed: 4, sx, sy, rot: -0.02 });
  wide(ctx, t, { crows: K.growW, rattle: 10 * Math.exp(-Math.max(0, t - K.growW) * 2.5) * (t > K.growW ? 1 : 0) });
  pulse(ctx, t, K.growW + 0.05, 0.25);
}, { capY: () => 1700 });
// 3. Rule one: stack every chair. — YOU, the tent man: you rip the cover off a chair and swing it up onto the tower, him behind
shot('r1', K.r1, (ctx, t, lt) => {
  const k = clamp((t - K.r1) / 1.3), up = E.inOut(clamp((t - K.stackW + 0.4) / 0.6));
  L4.blurLayer(ctx, 'tnR1', 0.09, (x) => { x.save(); x.translate(540, 960); x.scale(1.6, 1.6); x.translate(-640, -900); wide(x, t, {}); x.restore(); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.06, k), t, { hand: 4, seed: 5 });
  T.tower(ctx, 200, 1760, 3.2, 6, 1, t);
  T.tentMan(ctx, 600, 1900, 1180, t, { pose: up > 0.02 ? 'stack' : 'stand', k: up, chair: true, look: -0.6, up: 0.3, fear: 0.2 });
  if (k < 0.5) { const c = E.in(clamp(k / 0.5)); ctx.save(); ctx.translate(lerp(820, 1300, c), lerp(1400, 900, c)); ctx.rotate(c * 2); ctx.fillStyle = 'rgba(255,250,242,0.95)'; ctx.beginPath(); ctx.ellipse(0, 0, 220 * (1 - c * 0.3), 140, 0.3, 0, Math.PI * 2); ctx.fill(); ctx.restore(); }
}, { capY: () => 1420 });
// 4. Rule two: never wake him. — his sleeping face in the sky, eyelids twitching; a smaller snore
shot('r2', K.r2, (ctx, t, lt) => {
  const tw = Math.abs(Math.sin((t - K.twitch) * 30)) * clamp(1 - Math.abs(t - K.twitch - 0.15) / 0.25);
  L4.cam(ctx, 545, headY(t) + 20, lerp(3.8, 4.3, clamp(lt / 2)), t, { hand: 3, seed: 6 });
  wide(ctx, t, { him: { eyes: 0.12 * tw } });
}, { capY: () => 1640 });
// 5. Chair after chair, — time-lapse wide: rows vanish, towers rise, the sun climbs, you zip about
shot('stack', K.stack, (ctx, t, lt) => {
  L4.cam(ctx, 540, 960, 0.98, t, { hand: 3, seed: 7 });
  const ph = Math.floor((t - K.stack) / 0.35), spots = [[240, 1330], [820, 1330], [340, 1450], [760, 1460], [180, 1380], [900, 1400]];
  const [yx, yy] = spots[ph % spots.length];
  wide(ctx, t, { extraBack: (x, l) => T.tentMan(x, yx, yy, 240, t, { pose: 'lift', k: 1, chair: true, look: 0.4 }) });
}, { capY: () => 1700 });
// he snores higher. — tilt up the neck from his shoulders into the sky; the snore throws the head up again
shot('higher', K.higher, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.4)), [sx, sy] = shake(t, K.higherW, 10, 0.45);
  L4.cam(ctx, 540, lerp(800, headY(t) + 160, k), 1.1, t, { hand: 4, seed: 8, sx, sy });
  wide(ctx, t, { crows: K.growW });
  pulse(ctx, t, K.higherW + 0.05, 0.22);
}, { capY: () => 1640 });
// 6. By sunrise: 299 chairs. — the tent-house register in your hand, the tally, 299 written and circled
shot('count', K.count, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'tnCnt', 0.08, (x) => wide(x, t, { sun: 0.55, left: 0, towers: 1 }), 1);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.08, E.out(clamp(lt / 1.8))), t, { hand: 4, seed: 9, rot: 0.02 });
  T.register(ctx, t, { x: 540, y: 960, s: 0.95, tally: clamp((t - K.count) / 0.8), num: K.num, circle: K.missing - 0.4, now: t });
}, { capY: () => 1640 });
// One is missing. — wide: every chair stacked, the floor empty, ONE chair in the middle with him in it; you by the towers
shot('missing', K.missing, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1000, 1060, E.inOut(clamp(lt / 1.8))), lerp(0.98, 1.1, E.inOut(clamp(lt / 1.8))), t, { hand: 3, seed: 10 });
  wide(ctx, t, { sun: 0.55, left: 0, towers: 1, garland: false, extraBack: (x, l) => T.tentMan(x, 300, 1300, 230, t, { look: 0.9, fear: 0.4 }) });
}, { capY: () => 1700 });
// 7. It's the one — your POV walking up to his chair (bob), the neck rising out of frame
shot('one', K.one, (ctx, t, lt) => {
  const k = clamp(lt / 1.7), bob = Math.sin(lt * 9) * 10;
  L4.cam(ctx, 540, lerp(1250, 1300, k) + bob, lerp(1.4, 2.1, E.inOut(k)), t, { hand: 5, seed: 11 });
  wide(ctx, t, { sun: 0.55, left: 0, towers: 1, garland: false });
}, { capY: () => 1700 });
// he's sleeping in. — low close: the chair's legs bowing under him, his sandals, his fingers twitching
shot('sleeping', K.sleeping, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1450, 1430, clamp(lt / 1.8)), lerp(2.6, 2.8, clamp(lt / 1.8)), t, { hand: 3, seed: 12, rot: 0.03 });
  wide(ctx, t, { sun: 0.55, left: 0, towers: 1, garland: false });
}, { capY: () => 1700 });
// 8. Every tent man does it. — your face: you breathe in and decide
shot('every', K.every, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.04, 1.12, clamp(lt / 2)), t, { hand: 4, seed: 13 });
  T.youFace(ctx, t, { fear: 0.35, look: 0.5, rim: '#ffd8a0', light: 1, bg0: '#ffc890', bg1: '#e07050', blink: (t - K.every) % 1.7 > 1.58 });
}, { capY: () => 1640 });
// You pull the chair. — you yank it out from under him; he drops onto the dhurrie, the neck whips
shot('pull', K.pull, (ctx, t, lt) => {
  const yank = E.out(clamp((t - K.pullW) / 0.3)), fell = t >= K.pullW + 0.12, [sx, sy] = shake(t, K.pullW + 0.15, 16, 0.5);
  L4.cam(ctx, 600, 1180, 1.45, t, { hand: 4, seed: 14, sx, sy });
  const whip = fell ? Math.sin((t - K.pullW) * 9) * 90 * Math.exp(-(t - K.pullW) * 2) : 0;
  wide(ctx, t, { sun: 0.55, left: 0, towers: 1, garland: false, him: { fallen: fell, noChair: true, sway: whip, eyes: 0 },
    extraBack: (x, l) => { T.chair(x, 540 + yank * 300, T.GROUND, 5 * 0.84, l, {}); T.tentMan(x, 760 + yank * 220, T.GROUND + 20, 560, t, { pose: 'pull', k: 1, look: -0.8, fear: 0.3 + yank * 0.5 }); } });
  pulse(ctx, t, K.pullW + 0.1, 0.25);
}, { capY: () => 1760 });
// 9. Up in the sky, — tilt up the long neck from the body on the ground to the head among the crows
shot('sky', K.sky, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.7));
  L4.cam(ctx, 540, lerp(1150, headY(t, true) + 250, k), lerp(1.3, 1.9, k), t, { hand: 4, seed: 15 });
  wide(ctx, t, { sun: 0.6, left: 0, towers: 1, garland: false, crows: K.growW, him: { fallen: true, noChair: true, eyes: 0 } });
}, { capY: () => 1640 });
// his eyes open. — close: they snap open, wide, tiny pupils, looking straight down at you
shot('eyes', K.eyes, (ctx, t, lt) => {
  const op = E.outBack(clamp((t - K.eyesW + 0.05) / 0.25)), [sx, sy] = shake(t, K.eyesW, 16, 0.4);
  L4.cam(ctx, 545, headY(t, true) + 40, lerp(4.3, 4.8, clamp(lt / 2)), t, { hand: 3, seed: 16, sx, sy });
  wide(ctx, t, { sun: 0.6, left: 0, towers: 1, garland: false, him: { fallen: true, noChair: true, eyes: op, look: 1, mouth: 0.2, mist: 9, tilt: 0.1, eyeGlow: 0.3 * op } });
  flash(ctx, t, K.eyesW, 0.35, 0.2, '255,230,220'); pulse(ctx, t, K.eyesW + 0.05, 0.4);
}, { capY: () => 1640 });
// 10. His neck bends down — wide: the neck arcs over like a crane, the head swooping down at you beside the empty chair
const bendHead = t => { const k = E.inOut(clamp((t - K.bend - 0.1) / 1.7)); return { x: lerp(540, 790, k), y: lerp(headY(t, true), 1180, k), arcY: lerp(headY(t, true) + 10, -120, k) }; };
shot('bend', K.bend, (ctx, t, lt) => {
  L4.cam(ctx, 600, lerp(860, 980, E.inOut(clamp(lt / 1.8))), 0.96, t, { hand: 4, seed: 17 });
  const b = bendHead(t);
  wide(ctx, t, { sun: 0.6, left: 0, towers: 1, garland: false, him: { fallen: true, noChair: true, head: { x: b.x, y: b.y }, arcY: b.arcY, eyes: 1, look: 0.8, mouth: 0.15, mist: 9, tilt: -0.2 },
    extraBack: (x, l) => { T.chair(x, 840, T.GROUND, 5 * 0.84, l, {}); T.tentMan(x, 980, T.GROUND + 20, 560, t, { look: -0.9, up: 0.6, fear: 0.9 }); } });
}, { capY: () => 1700 });
// to your face. — over your shoulder: his face stops an inch from yours, eyes wide, breath on you, the grin starting
shot('face', K.face, (ctx, t, lt) => {
  const k = E.outBack(clamp((t - K.face) / 0.45)), g = clamp((t - K.faceW) / 0.6), [sx, sy] = shake(t, K.faceW, 12, 0.4);
  L4.cam(ctx, 790, 1180 + lerp(-120, 0, k), lerp(2.7, 3.2, clamp(lt / 2)), t, { hand: 4, seed: 18, sx, sy });
  wide(ctx, t, { sun: 0.6, left: 0, towers: 1, garland: false, him: { fallen: true, noChair: true, head: { x: 790, y: 1180 }, arcY: -120, eyes: 1, look: 0.2, mouth: 0.1, grin: g, mist: (t - K.faceW) % 2.2, tilt: 0 } });
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);                              // the back of your head, out of focus, foreground
  ctx.fillStyle = '#0d0907'; ctx.beginPath(); ctx.ellipse(140, 1820, 360, 420, 0.2, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#5a3524'; ctx.beginPath(); ctx.ellipse(420, 1760, 40, 70, 0.3, 0, Math.PI * 2); ctx.fill(); ctx.restore();
  pulse(ctx, t, K.faceW + 0.05, 0.35);
}, { capY: () => 1530 });
// 11. The tent comes down. — wide: his neck slams the frame, poles tilt, the striped cloth drops over the camera
shot('down', K.down, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.downW, 18, 0.7);
  L4.cam(ctx, 540, 960, 0.96, t, { hand: 5, seed: 19, sx, sy, rot: 0.03 * clamp((t - K.downW) / 0.4) });
  wide(ctx, t, { sun: 0.6, left: 0, towers: 1, garland: false, rattle: t > K.downW - 0.2 ? 14 : 3, him: { fallen: true, noChair: true, head: { x: 790, y: 1180 }, arcY: -120, eyes: 1, grin: 1, mist: 9, tilt: 0 } });
  T.clothDrop(ctx, t, clamp((t - K.downW + 0.05) / 0.45));
}, { capY: () => 1700 });
// 12. Under the cloth, — oxblood dark, light through the weave, your face barely lit
shot('under', K.under, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.0, 1.08, clamp(lt / 2)), t, { hand: 6, seed: 20 });
  T.underCloth(ctx, t);
  ctx.save(); ctx.globalAlpha = 0.85; T.youFace(ctx, t, { fear: 0.95, look: -0.3, rim: '#ff6a5a', light: 0.25, bg0: '#2a0a10', bg1: '#140408', behind: (x) => T.underCloth(x, t) }); ctx.restore();
}, { capY: () => 1640 });
// his neck wraps around you. — his face glowing in the dark above, the neck coiling round the camera, once, twice
shot('wrap', K.wrap, (ctx, t, lt) => {
  const n = clamp((t - K.wrap - 0.1) / 1.6) * 2, [sx, sy] = shake(t, K.wrapW, 10, 0.5);
  L4.cam(ctx, 540, 960, 1.0, t, { hand: 6, seed: 21, sx, sy });
  T.underCloth(ctx, t);
  ctx.save(); ctx.translate(540, 640); ctx.scale(12, 12); ctx.rotate(Math.PI);                      // his head, upside down, eyes glowing
  T.head(ctx, t, 1.5, 0.25, { eyes: 1, look: -1, grin: 1, eyeGlow: 1 }); ctx.restore();
  for (let i = 0; i < 2; i++) {
    const k = clamp(n - i); if (k <= 0) continue;
    const y = 1180 + i * 280, th = 260;
    ctx.save(); ctx.beginPath(); ctx.rect(-300, -300, lerp(-300, 1680, E.out(k)) + 300, 2520); ctx.clip();
    ctx.fillStyle = '#2a1010'; ctx.beginPath(); ctx.ellipse(540, y, 920, th * 0.62, (i ? -0.08 : 0.06), 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = '#8a5040'; ctx.beginPath(); ctx.ellipse(540, y, 900, th * 0.5, (i ? -0.08 : 0.06), 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = 'rgba(30,8,8,0.6)'; ctx.lineWidth = 8; for (let c = -6; c <= 6; c++) { ctx.beginPath(); ctx.moveTo(540 + c * 140, y - th * 0.45); ctx.quadraticCurveTo(540 + c * 140 + 30, y, 540 + c * 140, y + th * 0.45); ctx.stroke(); }
    ctx.restore();
  }
  pulse(ctx, t, K.wrapW + 0.05, 0.35);
}, { capY: () => 1640 });
// 13. The cloth lifts. — dark, then the cloth is pulled away: flash into bright morning, the bare frame, one chair
const after = (ctx, t, o = {}) => T.scene(ctx, t, { sunX: 540, sun: 0.85, left: 0, towers: 1, garland: false, gone: true, bare: 1, ...o });
shot('lift', K.lift, (ctx, t, lt) => {
  if (t < K.liftW) { T.underCloth(ctx, t); return; }
  L4.cam(ctx, 540, 1000, lerp(1.05, 1.0, clamp((t - K.liftW) / 1)), t, { hand: 4, seed: 22 });
  after(ctx, t, { him: { you: true, neck: 30, eyes: 1, fear: 1, mouth: 0.6, mist: 9, tilt: 0, look: -0.2 } });
  const k = clamp((t - K.liftW) / 0.5); ctx.save(); ctx.translate(0, -k * 2400); T.underCloth(ctx, t); ctx.restore();
  flash(ctx, t, K.liftW, 0.85, 0.35);
}, { capY: () => 1700 });
// 14. You're in the last chair. — medium: you, in his monkey cap and shawl, wide awake, can't get up
const yourNeck = t => 30 + 900 * E.inOut(clamp((t - K.yourNeck - 0.3) / 2.4)) + 120 * clamp((t - K.twist) / 2);
shot('youChair', K.youChair, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1150, 1120, clamp(lt / 2)), lerp(2.0, 2.1, clamp(lt / 2)), t, { hand: 4, seed: 23 });
  after(ctx, t, { him: { you: true, neck: yourNeck(t), eyes: 1, fear: 1, mouth: 0.7, mist: (t - K.youChair) % 2.2, tilt: 0.05 * Math.sin(t * 3), look: -0.3 } });
}, { capY: () => 1700 });
// And your neck keeps growing. — the camera can't keep up: your head rises out of the tent frame
shot('yourNeck', K.yourNeck, (ctx, t, lt) => {
  const n = yourNeck(t);
  L4.cam(ctx, 540, Math.max(T.GROUND - 485 - n + 120, -200), 2.0, t, { hand: 5, seed: 24 });
  after(ctx, t, { him: { you: true, neck: n, eyes: 1, fear: 1, mouth: 0.8, mist: 9, tilt: 0.1 * Math.sin(t * 2), look: 1 } });
}, { capY: () => 1640 });
// 15. Now you're the last guest. (TWIST) — hero wide: you in the last chair, your neck towering out of the bare tent into the sun
shot('twist', K.twist, (ctx, t, lt) => {
  const k = clamp((t - K.twist) / 2);
  L4.cam(ctx, 540, lerp(880, 860, k), lerp(0.95, 0.98, k), t, { hand: 3, seed: 25, rot: -0.015 });
  after(ctx, t, { sunX: 540, sun: 0.95, crows: K.twist + 0.2, him: { you: true, neck: yourNeck(t), eyes: 1, fear: 1, mouth: 0.6, mist: (t - K.twist) % 2.2, tilt: 0.1, look: 1 } });
  flash(ctx, t, K.twist, 0.45, 0.3); pulse(ctx, t, K.twist + 0.1, 0.3);
}, { capY: () => 1700 });
// 16. He stacks the chairs — him, normal-sized now, in YOUR white vest and gamchha, swinging a chair onto the tower;
//     in your vest. — he turns to the camera and grins
shot('vest', K.vest, (ctx, t, lt) => {
  const up = E.inOut(clamp((t - K.vest - 0.2) / 0.7)), turn = clamp((t - K.vestW + 0.3) / 0.4);
  L4.blurLayer(ctx, 'tnVest', 0.09, (x) => { x.save(); x.translate(540, 960); x.scale(1.5, 1.5); x.translate(-440, -800); after(x, t, { him: { you: true, neck: yourNeck(t), eyes: 1, fear: 1, mist: 9, look: 1 } }); x.restore(); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.08, clamp(lt / 3)), t, { hand: 4, seed: 26 });
  T.tower(ctx, 220, 1760, 3.2, 7, 1, t);
  T.tentMan(ctx, 620, 1900, 1180, t, { him: true, muffler: true, pose: turn > 0 ? 'stand' : 'stack', k: turn > 0 ? 0 : up, chair: true, look: lerp(-0.8, 0.1, turn), grin: turn });
}, { capY: () => 1420 });
// 17. Which rule would you break? — wide: you in the chair, neck in the sky; he walks off with a chair on his head; A/B
shot('ask', K.ask, (ctx, t, lt) => {
  L4.cam(ctx, 540, 930, lerp(0.95, 1.0, clamp(lt / 3)), t, { hand: 3, seed: 27 });
  after(ctx, t, { him: { you: true, neck: yourNeck(t), eyes: 1, fear: 1, mouth: 0.6, mist: (t - K.ask) % 2.2, tilt: 0.1, look: 1 },
    extraBack: (x, l) => T.tentMan(x, lerp(780, 1000, clamp((t - K.ask) / 3.2)), 1330, 240, t, { him: true, muffler: true, pose: 'lift', k: 1, chair: true, grin: 1 }) });
}, { capY: () => 1420 });
// loop: back to the frame-1 picture
shot('loop', K.loop, (ctx, t, lt) => {
  L4.cam(ctx, 540, 915, 0.94, t, { hand: 4 });
  T.scene(ctx, t, { sunX: 330, sun: 0.12, left: 1, towers: 0.3, him: HO(0.05) });
}, { captions: false });

function post(ctx, canvas, t, cur) {
  const dk = dark(t) || cur.name === 'under' || cur.name === 'wrap' || (cur.name === 'lift' && t < K.liftW);
  L4.bloom(ctx, canvas, dk ? 0.22 : 0.3);
  L4.grade(ctx, dk ? '#6a1a2a' : '#ffb070', 0.05, dk ? 0.72 : 0.38);
  if (cur.meta.captions !== false) { const cy = (cur.meta.capY && cur.meta.capY(t - cur.start)) || 1530; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, cy - 190, 0, cy + 150); g.addColorStop(0, 'rgba(30,8,10,0)'); g.addColorStop(0.5, `rgba(30,8,10,${dk ? 0.3 : 0.58})`); g.addColorStop(1, 'rgba(30,8,10,0)'); ctx.fillStyle = g; ctx.fillRect(0, cy - 190, W, 340); ctx.restore(); }
  for (const [t0, dir] of [[K.snore, 1], [K.grow, -1], [K.r1, 1], [K.r2, -1], [K.stack, 1], [K.count, -1], [K.missing, 1], [K.every, -1], [K.pull, 1], [K.eyes, -1], [K.bend, 1], [K.face, -1], [K.down, 1], [K.twist, -1], [K.vest, 1], [K.ask, -1]]) { const k = 1 - clamp((t - t0) / 0.14); if (t >= t0 && k > 0) L4.whip(ctx, canvas, k, dir); }
}
function overlay(ctx, t, cur) {
  if (t < 1.7) {
    const a = clamp(t / 0.15) * clamp((1.7 - t) / 0.15);
    ctx.save(); ctx.globalAlpha = 0.4 * a; const g = ctx.createLinearGradient(0, 1640, 0, 1880); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(40,6,12,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 1640, W, 240); ctx.restore();
    L4.title(ctx, 'His neck rose above the tent.', 540, 1782, 64, '#fbf6ee', a, true);
  }
  if (t >= K.ask && t < K.loop) {
    const a = clamp((t - K.ask - 0.3) / 0.25) * clamp((K.loop - t) / 0.2);
    ctx.save(); ctx.globalAlpha = 0.75 * clamp((t - K.ask) / 0.3) * clamp((K.loop - t) / 0.2); const gb = ctx.createLinearGradient(0, 1300, 0, 1920); gb.addColorStop(0, 'rgba(20,4,8,0)'); gb.addColorStop(0.1, 'rgba(20,4,8,0.85)'); gb.addColorStop(1, 'rgba(20,4,8,0.95)'); ctx.fillStyle = gb; ctx.fillRect(0, 1300, W, 620); ctx.restore();
    L4.title(ctx, 'A · leave his chair', 540, 1590, 64, '#ffb84a', a);
    L4.title(ctx, 'B · pull the chair', 540, 1685, 64, '#ff4a3d', a);
    L4.title(ctx, 'Just type A or B', 540, 1790, 40, '#fbf6ee', a * 0.85, true);
  }
}
function cover(ctx, t) {
  ctx.save(); L4.cam(ctx, 540, 930, 0.94, 0, { hand: 0 });
  T.scene(ctx, 0.6, { sunX: 330, sun: 0.12, left: 1, towers: 0.3, him: HO(0.6, { mist: 0.4 }) });
  ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  L4.bloom(ctx, ctx.canvas, 0.3); L4.grade(ctx, '#ffb070', 0.05, 0.42);
  const g = ctx.createLinearGradient(0, 1300, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.85)'); ctx.fillStyle = g; ctx.fillRect(0, 1300, W, 620);
  L4.title(ctx, 'His neck was taller', 540, 1530, 104, '#fbf6ee');
  L4.title(ctx, 'than the tent.', 540, 1650, 104, '#ff4a3d');
  L4.title(ctx, 'NIGHT SHIFT · the tent house at dawn', 540, 1770, 44, '#ffb84a', 0.95, true);
  L4.grain(ctx, 0.5, 0.06);
}
return { look: 'v4', shots, K, post, overlay, cover, capY: 1530, hudState: () => ({}) };
};
