// NIGHT SHIFT S2 Ep 7 "The mela giant wheel" (YOU NEVER COME DOWN). NO-VOICE episode (owner, 2026-11-28: no ElevenLabs spend
// on payg until the 12-05 renewal): one serif sentence at a time (nv_timeline.py 15) over the mela's own sound (crowd, a
// tinny loudspeaker tune, the wheel's motor and creak) + score. v5 recipe: a mela giant wheel (everyone has ridden one), its
// most familiar figure (the child in the top cabin) wrong in outline (her neck hangs from the top cabin down to the ground),
// the trap is the wheel's own ritual (one ticket, one round; the wheel man takes every ticket), twist "You never come down."
// Bright warm opening held to 34 s (ANALYTICS 2026-12-01: no dark beat inside the first 6 s).
const D = require('./draw');
const M = require('./sets_mela');
const Wd8 = require('./sets_wedding');
const L4 = require('./look4');
const { W, H, clamp, lerp, E, shake } = D;
const { CX, CY, R, GY, WIN, BOOTH } = M;

module.exports = function build(TL) {
const Ln = id => TL.lines[id - 1];
const Wd = (id, k) => Ln(id).words[k].start;
const S0 = id => Ln(id).start - 0.04;
const C2 = id => Ln(id).captions[1].start - 0.04;
const END = TL.duration;
const K = {
  hang: C2(2), groundW: Wd(2, 11), you: S0(3), r1: S0(4), r1act: Wd(4, 3), r2: S0(5), r2act: C2(5), off: S0(6), kept: C2(6),
  stays: S0(7), neck: S0(8), booth: C2(8), boothW: Wd(8, 9), teeth: S0(9), tkW: Wd(9, 4), every: S0(10), take: C2(10), takeW: Wd(10, 8),
  out: S0(11), outW: Wd(11, 3), turns: S0(12), wraps: C2(12), lifts: S0(13), sits: S0(14), seat: C2(14),
  on: S0(15), onW: Wd(15, 4), cabin: S0(16), twist: S0(17), cap: S0(18), capW: C2(18), ask: S0(19), loop: END - 0.72,
};
const light = t => (t < K.outW ? 1 : t < K.onW ? 0.14 : 1);
const shots = [];
const shot = (name, start, draw, meta) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.35, col = '255,245,225') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pulse = (ctx, t, t0, a = 0.35, k = 2.2) => { if (t < t0) return; const v = a * Math.exp(-(t - t0) * k); if (v < 0.01) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createRadialGradient(540, 960, 300, 540, 960, 1200); g.addColorStop(0, 'rgba(200,20,30,0)'); g.addColorStop(1, `rgba(200,20,30,${v})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const mela = (ctx, t, o = {}) => M.mela(ctx, t, { light: light(t), ...o });
const YOU = { x: BOOTH.x0 - 60, view: 'back', h: 200, armR: -0.6 };

// 1. HOOK: the bright mela, the wheel ringed with bulbs, a white neck hanging from the top cabin to the ground. Dead centre.
shot('hook', 0, (ctx, t, lt) => {
  L4.cam(ctx, 610, lerp(880, 870, clamp(lt / 1.7)), lerp(1.06, 1.12, E.out(clamp(lt / 1.7))), t, { hand: 4 });
  mela(ctx, t, { rot: t * 0.05 });
}, {});
shot('closer', 1.7, (ctx, t, lt) => {
  L4.cam(ctx, 680, lerp(1000, 980, clamp(lt / 1.2)), lerp(1.3, 1.38, E.inOut(clamp(lt / 1.2))), t, { hand: 5, seed: 2 });
  mela(ctx, t, { rot: t * 0.05 });
}, {});
// 2. But the girl in the top cabin | lets her head hang to the ground. — the top cabin close; then tilt down the neck to the head
shot('top', S0(2), (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(900, 940, clamp(lt / 2.5)), lerp(1.0, 1.06, clamp(lt / 2.5)), t, { hand: 4, seed: 3, rot: -0.03 });
  M.topClose(ctx, t, {});
}, {});
shot('hang', K.hang, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.8));
  L4.cam(ctx, lerp(600, 760, k), lerp(560, 1120, k), lerp(1.9, 1.6, k), t, { hand: 4, seed: 4, rot: 0.04 });
  mela(ctx, t, { crowd: false });
  pulse(ctx, t, K.groundW, 0.28);
}, { capY: () => 1640 });
// 3. You run the wheel. — behind you at the lever, the wheel above
shot('you', K.you, (ctx, t, lt) => {
  L4.cam(ctx, 620, lerp(1060, 1040, clamp(lt / 1.8)), lerp(1.15, 1.2, clamp(lt / 1.8)), t, { hand: 5, seed: 5 });
  mela(ctx, t, { rot: t * 0.05, you: YOU, lever: lerp(-0.3, 0.2, clamp(lt / 1.2)), crowd: { n: 10 } });
}, {});
// 4. Rule one: one ticket, one round. — the sign in the booth; then hands, tickets, your hand tearing each stub
shot('note1', K.r1, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'nBg', 0.08, (x) => M.mela(x, t, {}), 1);
  L4.cam(ctx, 540, 950, lerp(1.0, 1.06, E.out(clamp(lt / 1.4))), t, { hand: 5, seed: 6, rot: -0.02 });
  M.note(ctx, t, { l1: K.r1 + 0.15, l2: 999 });
}, {});
shot('r1act', K.r1act, (ctx, t, lt) => {
  L4.cam(ctx, 540, 960, lerp(1.0, 1.06, clamp(lt / 2)), t, { hand: 5, seed: 7 });
  M.tickets(ctx, t - K.r1act + 0.2, {});
}, {});
// 5. Rule two: never take a ticket | from the top cabin. — the sign's 2nd line; then push in on the top cabin
shot('note2', K.r2, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'nBg2', 0.08, (x) => M.mela(x, t, {}), 1);
  L4.cam(ctx, 540, 960, lerp(1.06, 1.12, E.out(clamp(lt / 1.4))), t, { hand: 5, seed: 8, rot: -0.02 });
  M.note(ctx, t, { l1: 0, l2: K.r2 + 0.1 });
}, {});
shot('r2act', K.r2act, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.6));
  L4.cam(ctx, CX + 20, lerp(560, 420, k), lerp(1.5, 2.3, k), t, { hand: 4, seed: 9 });
  mela(ctx, t, { crowd: false });
  pulse(ctx, t, K.r2act + 0.5, 0.22);
}, {});
// 6. Everyone gets off. Rule one, kept. — the crowd streams away, the cabins empty, your lever down
shot('off', K.off, (ctx, t, lt) => {
  const k = clamp((t - K.off) / (K.stays - K.off));
  L4.cam(ctx, 600, lerp(900, 880, k), lerp(1.0, 1.04, k), t, { hand: 5, seed: 10 });
  mela(ctx, t, { empty: k > 0.25, you: { ...YOU, h: 190 }, lever: 0.3, crowd: { leave: E.inOut(k) * 0.8 } });
}, {});
// 7. But her cabin stays at the top. — low angle: her little body in the cabin, no head, the neck over the bar
shot('stays', K.stays, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(980, 920, clamp(lt / 2.4)), lerp(1.0, 1.1, clamp(lt / 2.4)), t, { hand: 3, seed: 12, rot: 0.03 });
  M.topClose(ctx, t, {});
  pulse(ctx, t, K.stays + 1.2, 0.22);
}, {});
// 8. Her neck keeps coming down. | Her head stops at your booth. — wide: the head lowers toward your booth; then from the booth
shot('neck', K.neck, (ctx, t, lt) => {
  const k = clamp((t - K.neck) / (K.booth - K.neck));
  L4.cam(ctx, 660, lerp(860, 1000, E.inOut(k)), lerp(1.0, 1.15, k), t, { hand: 4, seed: 13 });
  mela(ctx, t, { empty: true, crowd: false, neck: lerp(0.45, 0.92, E.inOut(k)), you: { ...YOU, h: 190, fear: 0.5 } });
}, {});
shot('boothHead', K.booth, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.boothW, 12, 0.35);
  L4.cam(ctx, 560, 960, lerp(1.0, 1.06, clamp(lt / 2)), t, { hand: 3, seed: 14, sx, sy });
  M.headClose(ctx, t, { drop: clamp((t - K.booth) / 1.0) });
  pulse(ctx, t, K.boothW, 0.3);
}, { capY: () => 1640 });
// 9. In her teeth: a ticket. — push in on the inverted mouth, the pink ticket
shot('teeth', K.teeth, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.6));
  L4.cam(ctx, lerp(560, 640, k), lerp(820, 660, k), lerp(1.15, 1.6, k), t, { hand: 3, seed: 15 });
  M.headClose(ctx, t, { ticket: clamp((t - K.tkW + 0.2) / 0.3) });
  pulse(ctx, t, K.tkW, 0.3);
}, { capY: () => 1640 });
// 10. Every wheel man takes the ticket. | So you take it. — your face; then your hand takes the ticket from her teeth
shot('face', K.every, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.05, 1.12, clamp(lt / 2)), t, { hand: 4, seed: 16 });
  Wd8.myFace(ctx, t, { fear: 0.4, look: -0.5, rim: '#ffc27a', bg0: '#c8507a', bg1: '#5a2010' });
}, {});
shot('take', K.take, (ctx, t, lt) => {
  L4.cam(ctx, 640, lerp(760, 720, clamp(lt / 2)), lerp(1.2, 1.28, clamp(lt / 2)), t, { hand: 4, seed: 17 });
  M.headClose(ctx, t, { ticket: 1, hand: clamp((t - K.take) / 0.9), take: clamp((t - K.takeW) / 0.8) });
}, {});
// 11. The bulbs go out. — wide; the bulbs snap off on "out", blue moonlight
shot('out', K.out, (ctx, t, lt) => {
  L4.cam(ctx, 620, 900, lerp(1.04, 1.1, clamp(lt / 1.8)), t, { hand: 3, seed: 18 });
  mela(ctx, t, { empty: true, crowd: false, you: { ...YOU, h: 190, view: 'back' } });
}, {});
// 12. The wheel turns by itself. | Her neck wraps around it. — SCALE: the dark wheel turning, the neck winding round the rim
shot('turns', K.turns, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.turns + 0.4, 8, 0.6);
  L4.cam(ctx, 560, lerp(900, 860, clamp(lt / 2)), lerp(1.08, 1.0, clamp(lt / 2)), t, { hand: 3, seed: 19, sx, sy, rot: -0.03 });
  mela(ctx, t, { empty: true, crowd: false, rot: (t - K.turns) * 0.5, you: { ...YOU, h: 190, view: 'front', fear: 0.8 } });
}, {});
shot('wraps', K.wraps, (ctx, t, lt) => {
  const k = clamp((t - K.wraps) / 1.8);
  L4.cam(ctx, 560, 860, lerp(0.96, 0.9, k), t, { hand: 3, seed: 20, rot: 0.03 });
  mela(ctx, t, { empty: true, crowd: false, rot: (t - K.turns) * 0.5, girl: false, coil: 0.2 + 0.8 * E.inOut(k), you: { ...YOU, h: 190, view: 'front', fear: 1 } });
  pulse(ctx, t, K.wraps + 0.1, 0.35, 1.6);
}, {});
// 13. It lifts you up to the top. — the neck's end holds you and carries you up the wheel
shot('lifts', K.lifts, (ctx, t, lt) => {
  const k = clamp((t - K.lifts) / (K.sits - K.lifts - 0.2));
  L4.cam(ctx, 600, lerp(1000, 640, E.inOut(k)), 0.95, t, { hand: 4, seed: 21 });
  mela(ctx, t, { empty: true, crowd: false, rot: (t - K.turns) * 0.5, girl: false, coil: 1, lift: k });
}, {});
// 14. It sits you in her cabin. | Her seat. — you in the top cabin, the bar down, your face; then closer
shot('sits', K.sits, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(900, 880, clamp(lt / 2)), lerp(1.0, 1.06, clamp(lt / 2)), t, { hand: 4, seed: 22 });
  M.topClose(ctx, t, { you: true, fear: true, light: 0.14 });
}, {});
shot('seat', K.seat, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(720, 700, clamp(lt / 2)), lerp(1.5, 1.6, clamp(lt / 2)), t, { hand: 3, seed: 23, rot: -0.04 });
  M.topClose(ctx, t, { you: true, fear: true, light: 0.14 });
  pulse(ctx, t, K.seat + 0.1, 0.35, 1.6);
}, { capY: () => 1640 });
// 15. The bulbs come back on. — smash to the bright mela: the crowd back, a dark-shirted figure in the top cabin
shot('on', K.on, (ctx, t, lt) => {
  L4.cam(ctx, 600, 880, lerp(1.0, 1.05, clamp(lt / 2.4)), t, { hand: 4, seed: 24 });
  mela(ctx, t, { girl: false, youTop: true, crowd: {} });
  flash(ctx, t, K.onW, 0.85, 0.3);
}, {});
// 16. The wheel turns. Your cabin doesn't. — every other cabin goes round; yours hangs at the top
shot('cabin', K.cabin, (ctx, t, lt) => {
  L4.cam(ctx, 560, lerp(820, 760, clamp(lt / 2.2)), lerp(1.0, 1.1, clamp(lt / 2.2)), t, { hand: 4, seed: 25, rot: 0.02 });
  mela(ctx, t, { girl: false, youTop: true, topFixed: true, wave: true, rot: (t - K.cabin) * 0.6, crowd: {} });
}, {});
// 17. You never come down. — close on you in the top cabin, bright again, the crowd far below
shot('twist', K.twist, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(760, 720, clamp(lt / 1.6)), lerp(1.4, 1.55, clamp(lt / 1.6)), t, { hand: 6, seed: 26, rot: 0.04 });
  M.topClose(ctx, t, { you: true, fear: true });
  flash(ctx, t, K.twist, 0.5, 0.3); pulse(ctx, t, K.twist + 0.1, 0.32);
}, {});
// 18-19. She sells tickets | in your cap. Which rule would you break? — the booth window: the little girl, your blue cap
shot('cap', K.cap, (ctx, t, lt) => {
  const k = clamp(lt / 6);
  L4.cam(ctx, lerp(760, 790, k), lerp(1100, 1180, k), lerp(1.6, 2.1, E.inOut(k)), t, { hand: 4, seed: 27, rot: lerp(0.02, 0.04, k) });
  mela(ctx, t, { girl: false, youTop: true, topFixed: true, girlBooth: true, rot: (t - K.cabin) * 0.6, crowd: false });
  pulse(ctx, t, K.capW + 0.2, 0.22);
}, { capY: (lt) => (lt + K.cap >= K.ask ? 1400 : 1640) });
// loop: back to the frame-1 picture so the replay is seamless
shot('loop', K.loop, (ctx, t, lt) => {
  L4.cam(ctx, 600, 860, 0.98, t, { hand: 4 });
  M.mela(ctx, t, { light: 1, rot: t * 0.05 });
}, { captions: false });

function post(ctx, canvas, t, cur) {
  const lt = ['sits', 'seat'].includes(cur.name) ? 0.14 : light(t);
  L4.bloom(ctx, canvas, lt > 0.5 ? 0.32 : 0.22);
  L4.grade(ctx, lt > 0.5 ? '#ff9a3c' : '#3c7aa8', 0.05, ['teeth', 'take', 'twist'].includes(cur.name) ? 0.65 : 0.45);
  if (cur.meta.captions !== false) { const cy = (cur.meta.capY && cur.meta.capY(t - cur.start)) || 1530; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, cy - 190, 0, cy + 150); g.addColorStop(0, 'rgba(14,5,6,0)'); g.addColorStop(0.5, `rgba(14,5,6,${lt > 0.5 ? 0.45 : 0.3})`); g.addColorStop(1, 'rgba(14,5,6,0)'); ctx.fillStyle = g; ctx.fillRect(0, cy - 190, W, 340); ctx.restore(); }
  for (const [t0, dir] of [[K.booth, 1], [K.take, -1], [K.wraps, 1], [K.on, 1], [K.twist, -1], [K.cap, 1]]) { const k = 1 - clamp((t - t0) / 0.14); if (t >= t0 && k > 0) L4.whip(ctx, canvas, k, dir); }
}
function overlay(ctx, t, cur) {
  if (t < 1.7) {
    const a = clamp(t / 0.15) * clamp((1.7 - t) / 0.15);
    ctx.save(); ctx.globalAlpha = 0.4 * a; const g = ctx.createLinearGradient(0, 120, 0, 360); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(20,6,4,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 120, W, 240); ctx.restore();
    L4.title(ctx, 'Her head hangs to the ground.', 540, 262, 64, '#fbf6ee', a, true);
  }
  if (t >= K.ask && t < K.loop) {
    const a = clamp((t - K.ask - 0.3) / 0.25) * clamp((K.loop - t) / 0.2);
    ctx.save(); ctx.globalAlpha = 0.75 * clamp((t - K.ask) / 0.3) * clamp((K.loop - t) / 0.2); const gb = ctx.createLinearGradient(0, 1300, 0, 1920); gb.addColorStop(0, 'rgba(10,4,4,0)'); gb.addColorStop(0.1, 'rgba(10,4,4,0.85)'); gb.addColorStop(1, 'rgba(10,4,4,0.95)'); ctx.fillStyle = gb; ctx.fillRect(0, 1300, W, 620); ctx.restore();
    L4.title(ctx, 'A · give her a 2nd round', 540, 1590, 64, '#ffb84a', a);
    L4.title(ctx, 'B · take her ticket', 540, 1685, 64, '#ff4a3d', a);
    L4.title(ctx, 'Just type A or B', 540, 1790, 40, '#fbf6ee', a * 0.85, true);
  }
}
function cover(ctx, t) {
  ctx.save(); L4.cam(ctx, 620, 1010, 1.06, 0, { hand: 0 });
  M.mela(ctx, 3, { light: 1, crowd: { n: 10 } });
  ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  L4.bloom(ctx, ctx.canvas, 0.32); L4.grade(ctx, '#ff9a3c', 0.05, 0.5);
  const g = ctx.createLinearGradient(0, 1300, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.85)'); ctx.fillStyle = g; ctx.fillRect(0, 1300, W, 620);
  L4.title(ctx, 'Her head hangs', 540, 1530, 110, '#fbf6ee');
  L4.title(ctx, 'to the ground.', 540, 1655, 124, '#ff4a3d');
  L4.title(ctx, 'NIGHT SHIFT · the mela giant wheel', 540, 1770, 44, '#ffb84a', 0.95, true);
  L4.grain(ctx, 0.5, 0.06);
}
return { look: 'v4', shots, K, post, overlay, cover, capY: 1530, hudState: () => ({}) };
};
