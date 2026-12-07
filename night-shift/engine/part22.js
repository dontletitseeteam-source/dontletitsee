// NIGHT SHIFT S3 Ep 6 "The vidaai car" (YOU'RE THE ONE LEAVING). NO-VOICE build (nv_timeline.py 22): the paid voice take could
// not be downloaded in this run (no network in the shell), so the story is told in one serif sentence at a time over a slow
// vidaai shehnai, dholak and the family's crying. v5 recipe: a place everyone has stood at (the bride's gate at the vidaai), its
// most familiar figure made wrong in outline (the bride, far taller than the doli car), the place's own ritual as the trap (her
// mother: "Bhaiya, let her see us once more" — every driver tilts the mirror), twist <= 5 words about "you" ("You're the one
// leaving."). ANALYTICS 12-07/12-08: ONE whole wrong body, big and centred, from frame 1; her arms swing up and the rice flies at
// 0.1-0.5 s. Bright golden facade held until the streetlights go out at ~41.6 s.
const D = require('./draw');
const V = require('./sets_vidaai');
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
  cry: 1.7, scale: S0(2), tallW: Wd(2, 4), you: S0(3), doli: Wd(3, 3) - 0.04, note1: S0(4), r1act: C2(4), note2: S0(5), mirror: C2(5),
  fold: S0(6), seat: C2(6), hands: S0(7), knock: Wd(7, 1), kept: C2(7), rising: S0(8), roof: C2(8), roofW: Wd(8, 6),
  laneEnd: S0(9), tap: C2(9), tapW: Wd(9, 3), plead: S0(10), every: S0(11), look: C2(11), lookW: Wd(11, 7),
  veilUp: S0(12), face: C2(12), faceW: Wd(12, 6), out: S0(13), outW: Wd(13, 2) - 0.08, dark: S0(14), drop: C2(14), dropW: Wd(14, 5),
  back: S0(15), backW: Wd(15, 2), you16: S0(16), driving: C2(16), drivW: Wd(16, 5), twist: S0(17), ask: S0(18), loop: END - 0.72,
};
const dark = t => t >= K.outW + 0.45 && t < K.backW;
const shots = [];
const shot = (name, start, draw, meta) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.35, col = '255,246,226') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pulse = (ctx, t, t0, a = 0.35, k = 2.2) => { if (t < t0) return; const v = a * Math.exp(-(t - t0) * k); if (v < 0.01) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createRadialGradient(540, 960, 300, 540, 960, 1200); g.addColorStop(0, 'rgba(200,20,40,0)'); g.addColorStop(1, `rgba(200,20,40,${v})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const goldBg = (x) => { for (let i = 0; i < 30; i++) D.glow(x, D.hash(i * 3.1) * 1300 - 110, D.hash(i * 5.7) * 900 + 60, 30 + D.hash(i) * 44, i % 5 ? 'rgba(255,220,150,A)' : 'rgba(255,140,170,A)', 0.5); };
// frame 1: her arms swing up and back over her head, the rice flies, within half a second
const hookThrow = t => E.outBack(clamp((t - 0.08) / 0.4)) * (1 - E.inOut(clamp((t - 1.6) / 0.9)));
const BR = { x: 560, y: 1610, h: 1040 };
const atGate = (ctx, t, o = {}) => {
  V.gate(ctx, t, o.lt ?? 1, { popAt: o.popAt });
  V.family(ctx, t, o.lt ?? 1, { wave: o.wave, stare: o.stare });
  V.car(ctx, o.cx ?? 450, 1470, 0.95, t, { door: o.door ?? 1, lt: o.lt ?? 1, tail: 0.6, inside: o.inside });
  if (o.bride !== false) V.bride(ctx, o.bx ?? BR.x, BR.y, o.bh ?? BR.h, t, { throw: o.throw || 0, lt: o.lt ?? 1, lean: o.lean || 0 });
};
// a moving side view: the car in the lane, the houses sliding past (o.speed px/s), relatives walking along
const drive = (ctx, t, o = {}) => {
  const lt = o.lt ?? 1, ox = (o.ox0 || 0) + (o.speed ?? 160) * t;
  V.facade(ctx, t, lt, { ox, popAt: o.popAt });
  if (o.street) { ctx.save(); ctx.translate(-((ox) % 1e9) + (o.streetX ?? 0), 0); V.streetLight(ctx, o.streetAt ?? 1500, t, lt, o.popAt === undefined || t < o.popAt ? 1 : 0); ctx.restore(); }
  V.ground(ctx, t, lt, { carpet: false });
  if (o.people) [[160, 1250, 340, 0], [330, 1280, 370, 2], [860, 1250, 340, 1]].forEach(([x, y, h, sd]) => V.relative(ctx, x + Math.sin(t * 1.5 + sd) * 14, y, h, t, sd, { lt, cry: !o.wave, wave: o.wave }));
  V.car(ctx, o.cx ?? 540, o.cy ?? 1520, o.cs ?? 1.0, t, { bulge: o.bulge || 0, tail: o.tail ?? 1, head: true, roll: t * 6, lt, fall: o.fall, inside: o.inside });
  if (o.front) [[60, 1880, 760, 4], [1040, 1900, 800, 5]].forEach(([x, y, h, sd]) => V.relative(ctx, x + Math.sin(t * 1.8 + sd) * 16, y, h, t, sd, { lt, cry: !o.wave, wave: o.wave }));
};
// the folded bride seen through the car's side windows (car local units)
const foldedIn = (lt = 1, rise = 0, front = false) => (x, u) => {
  const hx = front ? -60 : 60;
  x.fillStyle = V.dk('#2a1a22', lt); x.fillRect(-160 * u, -300 * u, 320 * u, 230 * u);
  x.fillStyle = V.dk('#a0101a', lt); x.beginPath(); x.ellipse(hx * u, -96 * u, 70 * u, 30 * u, 0, 0, Math.PI * 2); x.fill();
  x.save(); x.translate(hx * u, (-132 - 140 * rise) * u); x.rotate(front ? -0.5 : 0.5);
  const g = x.createLinearGradient(0, -30 * u, 0, 40 * u); g.addColorStop(0, V.dk('#e0202e', lt)); g.addColorStop(1, V.dk('#7a0a12', lt));
  x.fillStyle = g; x.beginPath(); x.ellipse(0, 10 * u, 34 * u, 44 * u, 0, 0, Math.PI * 2); x.fill();
  x.strokeStyle = V.dk('#f2b844', lt); x.lineWidth = 3 * u; x.beginPath(); x.ellipse(0, 10 * u, 36 * u, 46 * u, 0, Math.PI * 0.15, Math.PI * 0.85); x.stroke();
  x.restore();
  x.fillStyle = V.dk('#a0101a', lt); x.beginPath(); x.moveTo((hx - 50) * u, -80 * u); x.quadraticCurveTo(hx * u, (-150 - 100 * rise) * u, (hx + 50) * u, -80 * u); x.fill();
};
// you in the back seat behind the window, under the red veil (car local units)
const youIn = (lt = 1) => (x, u) => {
  x.fillStyle = V.dk('#2a1a22', lt); x.fillRect(-160 * u, -300 * u, 320 * u, 230 * u);
  x.save(); x.translate(60 * u, -112 * u); x.scale(0.075 * u, 0.075 * u); V.face(x, 0, { fear: 1, lt }); x.restore();
  x.fillStyle = 'rgba(200,16,30,0.55)'; x.beginPath(); x.ellipse(60 * u, -108 * u, 30 * u, 40 * u, 0, 0, Math.PI * 2); x.fill();
  x.strokeStyle = V.dk('#f2b844', lt); x.lineWidth = 2.5 * u; x.beginPath(); x.ellipse(60 * u, -108 * u, 31 * u, 41 * u, 0, Math.PI * 1.1, Math.PI * 1.9); x.stroke();
  x.fillStyle = V.dk('#9c4a24', lt); x.beginPath(); x.ellipse(96 * u, -112 * u, 8 * u, 10 * u, 0, 0, Math.PI * 2); x.fill();   // your palm on the glass
  // and her, huge, in the driver's seat, head bending the roof
  x.save(); x.translate(-70 * u, -150 * u); x.rotate(-0.45);
  x.fillStyle = V.dk('#c81a26', lt); x.beginPath(); x.ellipse(0, 10 * u, 36 * u, 50 * u, 0, 0, Math.PI * 2); x.fill();
  x.strokeStyle = V.dk('#f2b844', lt); x.lineWidth = 3 * u; x.beginPath(); x.ellipse(0, 10 * u, 38 * u, 52 * u, 0, Math.PI * 0.15, Math.PI * 0.85); x.stroke();
  x.restore();
};
const laneOut = (t, o = {}) => (x) => { x.save(); x.translate(540, 640); x.scale(0.78, 0.78); x.translate(-540, -800); V.laneVP(x, t, o.lt ?? 1, o); x.restore(); };
const gateOut = (t) => (x) => { x.save(); x.translate(540, 700); x.scale(0.8, 0.8); x.translate(-540, -900); V.gate(x, t, 1, { carpet: false }); V.family(x, t, 1, {}); V.bride(x, 560, 1400, 1100, t, {}); x.restore(); };
const mirrorVeil = (t, o = {}) => (x) => V.mirrorView(x, t, { x: 540, y: 960, s: 1, ...o });

// 1. HOOK: the bright gate, the bride centred and whole, far taller than the flower car; her arms fly up and the rice bursts
shot('hook', 0, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1000, 975, clamp(lt / 1.7)), lerp(1.0, 1.05, E.out(clamp(lt / 1.7))), t, { hand: 4 });
  atGate(ctx, t, { throw: hookThrow(t) });
  V.rice(ctx, 560, 560, t - 0.42, 1.1);
}, {});
// Everyone cries at the gate. — closer: the mother and aunties sobbing, rice still raining on them
shot('cry', K.cry, (ctx, t, lt) => {
  L4.cam(ctx, lerp(200, 250, E.inOut(clamp(lt / 1.6))), 980, 1.6, t, { hand: 5, seed: 2 });
  atGate(ctx, t, {});
  V.rice(ctx, 300, 260, t - K.cry + 0.3, 1.2);
}, { capY: () => 1640 });
// 2. But the bride is taller than the car. — scale shot: profile, the car in front, tilt up from the roof to her veiled head
shot('scale', K.scale, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.scale) / 2.4));
  const [sx, sy] = shake(t, K.tallW, 7, 0.3);
  L4.cam(ctx, 560, lerp(1300, 820, k), lerp(1.5, 1.05, k), t, { hand: 4, seed: 3, sx, sy });
  V.gate(ctx, t, 1, {}); V.family(ctx, t, 1, {});
  V.bride(ctx, 600, 1440, 1000, t, { bend: Math.sin(t * 0.7) * 0.04 });
  V.car(ctx, 520, 1560, 1.0, t, { tail: 0.6 });
  pulse(ctx, t, K.tallW + 0.1, 0.22);
}, { capY: () => 1700 });
// 3. You drive the doli car. — your face, warm bokeh; then POV over the wheel at the gate, the bride waiting
shot('you', K.you, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.0, 1.06, clamp(lt / 1.4)), t, { hand: 4, seed: 4 });
  Wd8.myFace(ctx, t, { fear: 0.08, look: -0.3, rim: '#ffd8a0', light: 1, bg0: '#ffc070', bg1: '#c05a2a', behind: goldBg });
}, { capY: () => 1640 });
shot('doli', K.doli, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1000, 960, clamp(lt / 2)), 1.0, t, { hand: 3, seed: 5 });
  V.cockpit(ctx, t, { out: gateOut(t), mirror: mirrorVeil(t) });
}, { capY: () => 1420 });
// 4. Rule one: don't stop | till the lane ends. — the old driver's card in the visor; POV down the bright lane to the streetlight
shot('note1', K.note1, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'vdN1', 0.08, (x) => { V.cockpit(x, t, { out: gateOut(t), mirror: mirrorVeil(t) }); }, 1);
  L4.cam(ctx, 540, 950, lerp(1.0, 1.07, E.out(clamp(lt / 1.6))), t, { hand: 5, seed: 6, rot: 0.02 });
  V.visorNote(ctx, t, { l1: K.note1 + 0.2, l2: 999 });
}, {});
shot('r1act', K.r1act, (ctx, t, lt) => {
  L4.cam(ctx, 540, 960, lerp(1.0, 1.08, clamp(lt / 1.8)), t, { hand: 4, seed: 7 });
  V.cockpit(ctx, t, { out: laneOut(t, { z: (t - K.r1act) * 2, end: 0.1, people: false }), mirror: mirrorVeil(t) });
}, { capY: () => 1420 });
// 5. Rule two: never look | in the mirror. — card line 2; then push into the mirror: the red veil in it, the tassel swinging
shot('note2', K.note2, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'vdN2', 0.08, (x) => { V.cockpit(x, t, { out: gateOut(t), mirror: mirrorVeil(t) }); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.07, 1.13, E.out(clamp(lt / 1.6))), t, { hand: 5, seed: 8, rot: 0.02 });
  V.visorNote(ctx, t, { l1: 0, l2: K.note2 + 0.15 });
}, {});
shot('mirror', K.mirror, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.mirror) / 1.6));
  L4.cam(ctx, 560, lerp(700, 330, k), lerp(1.1, 2.3, k), t, { hand: 4, seed: 9 });
  V.cockpit(ctx, t, { out: gateOut(t), mirror: mirrorVeil(t), swing: 0.2 * Math.sin(t * 5) });
  pulse(ctx, t, K.mirror + 0.9, 0.28);
}, { capY: () => 1530 });
// 6. She folds herself | into the back seat. — at the open door she bends double; then the back seat: knees at her chin
shot('fold', K.fold, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.fold) / 1.6));
  L4.cam(ctx, 600, lerp(1050, 1150, k), lerp(1.05, 1.2, k), t, { hand: 4, seed: 10 });
  V.gate(ctx, t, 1, {}); V.family(ctx, t, 1, {});
  V.car(ctx, 450, 1470, 0.95, t, { door: 1, tail: 0.6, sink: k, inside: foldedIn(1, 0) });
  V.bride(ctx, lerp(720, 600, k), lerp(1610, 1540, k), lerp(1040, 640, k), t, { lean: -0.28 * k, bend: -1.1 * k, reach: k > 0.3 });
}, {});
shot('seat', K.seat, (ctx, t, lt) => {
  L4.cam(ctx, 560, lerp(900, 860, clamp(lt / 1.8)), lerp(1.0, 1.08, clamp(lt / 1.8)), t, { hand: 4, seed: 11 });
  V.backSeat(ctx, t, { rise: 0.05, scroll: 0 });
}, { capY: () => 1700 });
// 7. Hands knock on every window. — from inside: palms slapping the glass, the lit houses sliding past; Rule one, kept. — wide
shot('hands', K.hands, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.knock, 5, 0.25);
  L4.cam(ctx, 540, 900, lerp(1.0, 1.05, clamp(lt / 2)), t, { hand: 5, seed: 12, sx, sy });
  V.windowHands(ctx, t, { knock: K.knock, out: (x) => { V.facade(x, t, 1, { ox: (t - K.hands) * 90 }); V.family(x, t, 1, { dx: -(t - K.hands) * 40 }); } });
}, { capY: () => 1640 });
shot('kept', K.kept, (ctx, t, lt) => {
  L4.cam(ctx, 540, 1150, 1.0, t, { hand: 4, seed: 13 });
  drive(ctx, t, { speed: 120, people: true, front: true, inside: foldedIn(1, 0.05) });
}, { capY: () => 1420 });
// 8. But her veil keeps rising. — the back seat, her head pushing the roof lining up; The roof bends up. — outside: a dome
shot('rising', K.rising, (ctx, t, lt) => {
  const k = clamp((t - K.rising) / 2.1);
  L4.cam(ctx, 560, lerp(860, 700, k), lerp(1.05, 1.2, k), t, { hand: 4, seed: 14 });
  V.backSeat(ctx, t, { rise: lerp(0.1, 0.65, k), scroll: (t - K.rising) * 200, eyes: 0 });
}, { capY: () => 1700 });
shot('roof', K.roof, (ctx, t, lt) => {
  const k = clamp((t - K.roof) / 1.4), [sx, sy] = shake(t, K.roofW, 10, 0.5);
  L4.cam(ctx, 540, 1250, 1.05, t, { hand: 4, seed: 15, sx, sy });
  drive(ctx, t, { speed: 100, people: true, bulge: lerp(0.2, 0.85, E.outBack(k)), fall: k * 1.4, inside: foldedIn(1, lerp(0.2, 0.85, k)) });
  pulse(ctx, t, K.roofW + 0.1, 0.3);
}, { capY: () => 1700 });
// 9. At the lane's end, — the car stops under the streetlight; her mother taps your window. — her face at your glass
shot('laneEnd', K.laneEnd, (ctx, t, lt) => {
  const k = E.out(clamp((t - K.laneEnd) / 1.6));
  L4.cam(ctx, 540, 1200, 1.0, t, { hand: 3, seed: 16 });
  drive(ctx, t, { speed: 0, ox0: 900 + 260 * k, street: true, streetAt: 1980, bulge: 0.85, inside: foldedIn(1, 0.85), cx: lerp(300, 520, k) });
}, { capY: () => 1700 });
shot('tap', K.tap, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.tapW, 5, 0.2);
  L4.cam(ctx, 540, 950, lerp(1.0, 1.06, clamp(lt / 2)), t, { hand: 4, seed: 17, sx, sy });
  V.motherWin(ctx, t, { tap: K.tapW, out: (x) => { V.facade(x, t, 1, { ox: 1300 }); } });
}, { capY: () => 1640 });
// 10. "Bhaiya, let her see us once more." — push in on her pleading face
shot('plead', K.plead, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 2.4));
  L4.cam(ctx, 560, lerp(930, 860, k), lerp(1.15, 1.45, k), t, { hand: 4, seed: 18 });
  V.motherWin(ctx, t, { tap: 99, out: (x) => { V.facade(x, t, 1, { ox: 1300 }); } });
}, { capY: () => 1640 });
// 11. Every driver does it. — your face, torn; You look in the mirror. — your hand tilts it; push in, the veil in the glass
shot('every', K.every, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.05, 1.12, clamp(lt / 1.8)), t, { hand: 4, seed: 19 });
  Wd8.myFace(ctx, t, { fear: 0.45, look: 0.6, rim: '#ffd8a0', light: 1, bg0: '#e8a060', bg1: '#6a2a2a', behind: goldBg, blink: (t - K.every) % 1.6 > 1.48 });
}, { capY: () => 1640 });
shot('look', K.look, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.look) / 1.8)), tilt = E.outBack(clamp((t - K.look - 0.2) / 0.6));
  const [sx, sy] = shake(t, K.lookW + 0.2, 6, 0.3);
  L4.cam(ctx, 560, lerp(600, 330, k), lerp(1.2, 2.2, k), t, { hand: 4, seed: 20, sx, sy });
  V.cockpit(ctx, t, { out: laneOut(t, { end: 0.85 }), mirror: mirrorVeil(t), mirrorTilt: tilt });
  if (tilt < 0.98) { ctx.save(); ctx.fillStyle = '#9a6440'; ctx.beginPath(); ctx.ellipse(lerp(900, 800, tilt), lerp(560, 330, tilt), 90, 70, -0.4, 0, Math.PI * 2); ctx.fill(); ctx.fillStyle = '#f4efe6'; ctx.fillRect(lerp(900, 800, tilt) + 20, lerp(560, 330, tilt) + 40, 300, 160); ctx.restore(); }
  pulse(ctx, t, K.lookW + 0.3, 0.3);
}, { capY: () => 1530 });
// 12. Her veil is up. — the mirror close: the red veil lifts slowly; She has your face. — your own face under it, grinning
shot('veilUp', K.veilUp, (ctx, t, lt) => {
  const k = clamp((t - K.veilUp) / 1.9);
  L4.cam(ctx, 540, lerp(900, 880, k), lerp(1.0, 1.08, k), t, { hand: 3, seed: 21 });
  V.mirrorClose(ctx, t, { lift: 0.45 * E.inOut(k), grin: 0.3, bg: (x) => V.cockpit(x, t, { out: laneOut(t, { end: 0.85 }) }) });
}, { capY: () => 1640 });
shot('face', K.face, (ctx, t, lt) => {
  const k = E.outBack(clamp((t - K.faceW + 0.4) / 0.5)), [sx, sy] = shake(t, K.faceW, 14, 0.45);
  L4.cam(ctx, 540, lerp(880, 850, k), lerp(1.12, 1.35, k), t, { hand: 4, seed: 22, sx, sy });
  V.mirrorClose(ctx, t, { lift: lerp(0.5, 1, clamp((t - K.face) / 0.5)), grin: lerp(0.3, 1.2, k), eyesW: k, bg: (x) => V.cockpit(x, t, { out: laneOut(t, { end: 0.85 }) }) });
  flash(ctx, t, K.faceW, 0.4, 0.2, '255,220,220'); pulse(ctx, t, K.faceW + 0.05, 0.4);
}, { capY: () => 1640 });
// 13. The streetlights go out. — wide: the strands and the streetlight die from the far end toward the car
shot('out', K.out, (ctx, t, lt) => {
  const l = 1 - E.in(clamp((t - K.outW - 0.4) / 0.4));
  L4.cam(ctx, 540, 1180, 0.98, t, { hand: 3, seed: 23 });
  drive(ctx, t, { speed: 0, ox0: 1160, street: true, streetAt: 1980, bulge: 0.85, lt: Math.max(l, 0.08), popAt: K.outW, tail: 1, inside: foldedIn(Math.max(l, 0.1), 0.85) });
}, {});
// 14. In the dark, a veil — the dark windshield, only the mirror glowing red; drops over your face. — red net falls over the lens
shot('dark', K.dark, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.dropW, 12, 0.5);
  L4.cam(ctx, 540, lerp(700, 600, clamp(lt / 3)), lerp(1.2, 1.4, clamp(lt / 3)), t, { hand: 5, seed: 24, sx, sy });
  V.cockpit(ctx, t, { lt: 0.1, wheel: true, mirror: (x) => { V.mirrorView(x, t, { x: 540, y: 960, s: 1, lt: 0.35, lift: 1, grin: 1.2, eyesW: 1 }); } });
  D.glow(ctx, 560, 300, 260, 'rgba(255,40,50,A)', 0.25 + 0.1 * Math.sin(t * 6));
  V.veilDrop(ctx, t, (t - K.drop - 0.15) / 0.9);
  pulse(ctx, t, K.dropW + 0.2, 0.35);
}, { capY: () => 1530 });
// 15. The lights come back. — flash: the lane lit again; the car under the streetlight, a giant red veil now in the DRIVER's seat
shot('back', K.back, (ctx, t, lt) => {
  if (t < K.backW) { ctx.fillStyle = 'rgba(120,8,20,1)'; ctx.fillRect(-500, -500, 2080, 2920); V.veilDrop(ctx, t, 1); return; }
  L4.cam(ctx, 540, 1200, lerp(0.98, 1.02, clamp((t - K.backW) / 1)), t, { hand: 4, seed: 25 });
  drive(ctx, t, { speed: 0, ox0: 1160, street: true, streetAt: 1980, bulge: 0.85, tail: 1, inside: youIn(1) });
  flash(ctx, t, K.backW, 0.85, 0.3);
}, {});
// 16. You're in the back seat. — your face under the red veil, rice in your hands; She's driving. — her red back at the wheel
shot('you16', K.you16, (ctx, t, lt) => {
  L4.cam(ctx, 560, lerp(1000, 960, clamp(lt / 2)), lerp(1.0, 1.06, clamp(lt / 2)), t, { hand: 4, seed: 26 });
  V.youVeiled(ctx, t, { fear: 0.95, rice: true, behind: goldBg, bg0: '#c06040', bg1: '#4a1a20', blink: (t - K.you16) % 1.4 > 1.3 });
}, { capY: () => 1500 });
shot('driving', K.driving, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.drivW, 9, 0.4);
  L4.cam(ctx, 540, lerp(980, 920, clamp(lt / 2)), lerp(1.0, 1.08, clamp(lt / 2)), t, { hand: 5, seed: 27, sx, sy });
  V.driverBack(ctx, t, { rise: 0.75, z: (t - K.driving) * 3 });
  pulse(ctx, t, K.drivW + 0.1, 0.3);
}, { capY: () => 1530 });
// 17. You're the one leaving. (TWIST) — outside: the car pulls away from the gate, the family waving at YOU in the back window
shot('twist', K.twist, (ctx, t, lt) => {
  const k = clamp((t - K.twist) / 1.7);
  L4.cam(ctx, lerp(560, 620, k), 1180, lerp(1.35, 1.45, k), t, { hand: 4, seed: 28 });
  drive(ctx, t, { speed: 0, ox0: 0, people: true, wave: true, front: true, bulge: 0.85, cx: lerp(520, 640, E.in(k)), inside: youIn(1) });
  flash(ctx, t, K.twist, 0.4, 0.25); pulse(ctx, t, K.twist + 0.1, 0.32);
}, { capY: () => 1700 });
// 18. Which rule would you break? — the car drives off down the bright lane; A/B over it
shot('ask', K.ask, (ctx, t, lt) => {
  L4.cam(ctx, 540, 960, lerp(1.0, 1.1, clamp(lt / 3)), t, { hand: 4, seed: 29 });
  V.laneVP(ctx, t, 1, { z: 0, end: 0.1, people: true });
  const k = clamp((t - K.ask) / 3.2), s = lerp(0.7, 0.36, k);
  ctx.save(); ctx.translate(540, lerp(1230, 1010, k)); ctx.scale(s, s);
  ctx.fillStyle = '#f2f0ec'; D.rrect(ctx, -330, -260, 660, 300, 50); ctx.fill();                       // the car from behind
  ctx.fillStyle = '#c81a26'; ctx.beginPath(); ctx.ellipse(-70, -330, 170, 150, -0.2, Math.PI, 0); ctx.fill();   // her dome through the roof
  ctx.fillStyle = '#f2f0ec'; ctx.beginPath(); ctx.moveTo(-260, -250); ctx.quadraticCurveTo(-70, -520, 240, -250); ctx.fill();
  ctx.fillStyle = '#2a2c3e'; D.rrect(ctx, -230, -240, 460, 120, 20); ctx.fill();
  ctx.fillStyle = 'rgba(200,16,30,0.8)'; ctx.beginPath(); ctx.ellipse(90, -180, 40, 50, 0, 0, Math.PI * 2); ctx.fill();   // you in the back window, veiled
  for (const sx2 of [-1, 1]) { ctx.fillStyle = '#ff2a2a'; ctx.fillRect(sx2 * 300 - 30, -80, 60, 40); D.glow(ctx, sx2 * 300, -60, 90, 'rgba(255,40,40,A)', 0.6); }
  for (let i = 0; i < 18; i++) { ctx.fillStyle = i % 2 ? '#e0102a' : '#fffaf0'; ctx.beginPath(); ctx.arc(-300 + i * 35, -250 + Math.sin(i) * 6, 12, 0, Math.PI * 2); ctx.fill(); }
  ctx.fillStyle = '#16141c'; ctx.fillRect(-320, 20, 120, 60); ctx.fillRect(200, 20, 120, 60);
  ctx.restore();
}, { capY: () => 1420 });
// loop: back to the frame-1 picture
shot('loop', K.loop, (ctx, t, lt) => {
  L4.cam(ctx, 540, 1000, 1.0, t, { hand: 4 });
  atGate(ctx, t, { throw: 0 });
}, { captions: false });

function post(ctx, canvas, t, cur) {
  const dk = dark(t) || cur.name === 'dark' || (cur.name === 'back' && t < K.backW);
  L4.bloom(ctx, canvas, dk ? 0.22 : 0.3);
  L4.grade(ctx, dk ? '#2a1a6a' : '#ffb070', 0.05, dk ? 0.72 : 0.42);
  if (cur.meta.captions !== false) { const cy = (cur.meta.capY && cur.meta.capY(t - cur.start)) || 1530; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, cy - 190, 0, cy + 150); g.addColorStop(0, 'rgba(24,6,10,0)'); g.addColorStop(0.5, `rgba(24,6,10,${dk ? 0.3 : 0.45})`); g.addColorStop(1, 'rgba(24,6,10,0)'); ctx.fillStyle = g; ctx.fillRect(0, cy - 190, W, 340); ctx.restore(); }
  for (const [t0, dir] of [[K.scale, 1], [K.you, -1], [K.fold, 1], [K.hands, -1], [K.roof, 1], [K.tap, -1], [K.face, 1], [K.twist, -1], [K.ask, 1]]) { const k = 1 - clamp((t - t0) / 0.14); if (t >= t0 && k > 0) L4.whip(ctx, canvas, k, dir); }
}
function overlay(ctx, t, cur) {
  if (t < 1.7) {
    const a = clamp(t / 0.15) * clamp((1.7 - t) / 0.15);
    ctx.save(); ctx.globalAlpha = 0.4 * a; const g = ctx.createLinearGradient(0, 1640, 0, 1880); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(40,6,12,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 1640, W, 240); ctx.restore();
    L4.title(ctx, 'She was taller than the car.', 540, 1782, 64, '#fbf6ee', a, true);
  }
  if (t >= K.ask && t < K.loop) {
    const a = clamp((t - K.ask - 0.3) / 0.25) * clamp((K.loop - t) / 0.2);
    ctx.save(); ctx.globalAlpha = 0.75 * clamp((t - K.ask) / 0.3) * clamp((K.loop - t) / 0.2); const gb = ctx.createLinearGradient(0, 1300, 0, 1920); gb.addColorStop(0, 'rgba(20,4,8,0)'); gb.addColorStop(0.1, 'rgba(20,4,8,0.85)'); gb.addColorStop(1, 'rgba(20,4,8,0.95)'); ctx.fillStyle = gb; ctx.fillRect(0, 1300, W, 620); ctx.restore();
    L4.title(ctx, 'A · stop the car', 540, 1590, 64, '#ffb84a', a);
    L4.title(ctx, 'B · look in the mirror', 540, 1685, 64, '#ff4a3d', a);
    L4.title(ctx, 'Just type A or B', 540, 1790, 40, '#fbf6ee', a * 0.85, true);
  }
}
function cover(ctx, t) {
  ctx.save(); L4.cam(ctx, 540, 1000, 0.95, 0, { hand: 0 });
  V.gate(ctx, 0.3, 1, {}); V.family(ctx, 0.3, 1, {}); V.car(ctx, 450, 1470, 0.95, 0.3, { door: 1, tail: 0.6 }); V.bride(ctx, 560, 1610, 1040, 0.3, { throw: 0.15 });
  ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  L4.bloom(ctx, ctx.canvas, 0.3); L4.grade(ctx, '#ffb070', 0.05, 0.45);
  const g = ctx.createLinearGradient(0, 1300, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.85)'); ctx.fillStyle = g; ctx.fillRect(0, 1300, W, 620);
  L4.title(ctx, 'She was taller', 540, 1530, 112, '#fbf6ee');
  L4.title(ctx, 'than the car.', 540, 1655, 112, '#ff4a3d');
  L4.title(ctx, 'NIGHT SHIFT · the vidaai car', 540, 1770, 44, '#ffb84a', 0.95, true);
  L4.grain(ctx, 0.5, 0.06);
}
return { look: 'v4', shots, K, post, overlay, cover, capY: 1530, hudState: () => ({}) };
};
