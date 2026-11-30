// NIGHT SHIFT S2 Ep 6 "The exam hall" (YOU CAN'T STOP WRITING). NO-VOICE episode (owner, 2026-11-28: no ElevenLabs spend on
// payg until the 12-05 renewal): one serif sentence at a time (nv_timeline.py 14) over the hall's own sound (fans, a clock,
// forty pens) + score. v5 recipe: an exam hall (everyone has sat a board exam), its most familiar figure (the student bent over
// his paper) wrong in outline (his folded back towers over every bench), the trap is the hall's own ritual (the invigilator
// matches every face to its hall ticket, so you lift his head), twist "You can't stop writing." Bright warm opening.
const D = require('./draw');
const X = require('./sets_exam');
const Wd8 = require('./sets_wedding');
const L4 = require('./look4');
const { W, H, clamp, lerp, inv, E, shake } = D;
const { P, S, ROW13, FL } = X;

module.exports = function build(TL) {
const Ln = id => TL.lines[id - 1];
const Wd = (id, k) => Ln(id).words[k].start;
const S0 = id => Ln(id).start - 0.04;
const C2 = id => Ln(id).captions[1].start - 0.04;
const END = TL.duration;
const K = {
  bench: C2(2), tallW: Wd(2, 4), you: S0(3), r1: S0(4), r1act: Wd(4, 3), r2: S0(5), r2act: Wd(5, 3), bell: S0(6), ring: S0(6) + 0.25,
  collect: Wd(6, 3), kept: C2(6), reach: S0(7), still: S0(8), down: C2(8), ticket: S0(9), noW: Wd(9, 4), face: S0(10), lift: C2(10),
  liftW: Wd(10, 7), out: S0(11), outW: Wd(11, 3), unfold: S0(12), tall: C2(12), pen: S0(13), photo: S0(14), yours: C2(14),
  on: S0(15), sitting: S0(16), twist: S0(17), badge: S0(18), ask: S0(19), loop: END - 0.72,
};
K.penFace = K.pen + 1.7;
const light = t => (t < K.outW ? 1 : t < K.on ? 0.14 : 1);
const shots = [];
const shot = (name, start, draw, meta) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.35, col = '255,245,225') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pulse = (ctx, t, t0, a = 0.35, k = 2.2) => { if (t < t0) return; const v = a * Math.exp(-(t - t0) * k); if (v < 0.01) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createRadialGradient(540, 960, 300, 540, 960, 1200); g.addColorStop(0, 'rgba(200,20,30,0)'); g.addColorStop(1, `rgba(200,20,30,${v})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const [BX, BFOOT] = P(0, FL, ROW13), [, BTOP] = P(0, X.H(2.55), ROW13);   // him on screen
const hall = (ctx, t, o = {}) => X.hall(ctx, t, { light: light(t), ...o });

// 1. HOOK: the bright hall, forty heads bowed, one white back towering over the 2nd row, dead centre.
shot('hook', 0, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(880, 870, clamp(lt / 1.7)), lerp(1.04, 1.1, E.out(clamp(lt / 1.7))), t, { hand: 4 });
  hall(ctx, t, { boy: { } });
}, {});
shot('closer', 1.7, (ctx, t, lt) => {
  L4.cam(ctx, BX, lerp(820, 800, clamp(lt / 1.4)), lerp(1.45, 1.55, E.inOut(clamp(lt / 1.4))), t, { hand: 5, seed: 2 });
  hall(ctx, t, {});
}, {});
// 2. But one boy is too tall | for his bench. — tilt up the hump, dutch; then low on the bench: knees above the desk, plate 13
shot('back', S0(2), (ctx, t, lt) => {
  const k = E.inOut(clamp((t - S0(2)) / (K.bench - S0(2))));
  L4.cam(ctx, BX + 20, lerp(BFOOT - 300, BTOP + 260, k), 2.0, t, { hand: 4, seed: 3, rot: -0.05 });
  hall(ctx, t, {});
  pulse(ctx, t, K.tallW, 0.26);
}, {});
shot('bench', K.bench, (ctx, t, lt) => {
  L4.cam(ctx, BX + 20, lerp(1060, 1030, clamp(lt / 1.8)), lerp(1.4, 1.5, clamp(lt / 1.8)), t, { hand: 4, seed: 4, rot: 0.04 });
  hall(ctx, t, {});
}, { capY: () => 1640 });
// 3. You are the invigilator. — behind you in the aisle, the hall ahead, his back over the rows
shot('you', K.you, (ctx, t, lt) => {
  L4.cam(ctx, 740, lerp(1000, 980, clamp(lt / 2)), lerp(1.0, 1.05, clamp(lt / 2)), t, { hand: 5, seed: 5 });
  hall(ctx, t, { you: { z: 2.2, x: 0.75, view: 'back', walk: t * 4, armR: -0.12 } });
}, {});
// 4. Rule one: collect every sheet at the bell. — the note, then the clock at 2:59 under the bell
shot('note1', K.r1, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'nBg', 0.08, (x) => hall(x, t, {}), 1);
  L4.cam(ctx, 540, 950, lerp(1.0, 1.06, E.out(clamp(lt / 1.4))), t, { hand: 5, seed: 6, rot: -0.02 });
  X.note(ctx, t, { l1: K.r1 + 0.15, l2: 999 });
}, {});
shot('r1act', K.r1act, (ctx, t, lt) => {
  L4.cam(ctx, 540, 900, lerp(1.0, 1.08, clamp(lt / 2)), t, { hand: 5, seed: 7 });
  X.bell(ctx, t, { min: 59, sec: 40 + (t - K.r1act) * 6 });
}, {});
// 5. Rule two: never lift the head of seat 13. — the note's 2nd line, then push in on the hump over plate 13
shot('note2', K.r2, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'nBg2', 0.08, (x) => hall(x, t, {}), 1);
  L4.cam(ctx, 540, 960, lerp(1.06, 1.12, E.out(clamp(lt / 1.4))), t, { hand: 5, seed: 8, rot: -0.02 });
  X.note(ctx, t, { l1: 0, l2: K.r2 + 0.1 });
}, {});
shot('r2act', K.r2act, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.8));
  L4.cam(ctx, BX, lerp(BTOP + 420, BTOP + 330, k), lerp(1.4, 1.9, k), t, { hand: 4, seed: 9 });
  hall(ctx, t, {});
  pulse(ctx, t, K.r2act + 0.4, 0.22);
}, {});
// 6. The bell rings. Pens down. Rule one, kept. — the bell shakes; then you walk the rows taking sheets
shot('bell', K.bell, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.ring, 10, 0.8);
  L4.cam(ctx, 640, 960, lerp(1.1, 1.18, clamp(lt / 1.4)), t, { hand: 4, seed: 10, sx, sy });
  X.bell(ctx, t, { min: 0, sec: (t - K.bell) * 6, ring: t > K.ring ? 1 : 0 });
}, {});
shot('collect', K.collect, (ctx, t, lt) => {
  const k = clamp((t - K.collect) / (K.reach - K.collect));
  L4.cam(ctx, lerp(740, 700, k), lerp(980, 920, k), lerp(1.0, 1.06, k), t, { hand: 5, seed: 11, rot: 0.02 });
  hall(ctx, t, { collected: k > 0.4 ? 1 : 0, you: { z: lerp(2.2, 3.0, k), x: 0.75, view: 'back', walk: t * 4, armR: -0.5, stack: 1 + k * 3 } });
}, {});
// 7. Then you reach seat 13. — low wide: you stop beside him; your head barely reaches his elbows
shot('reach', K.reach, (ctx, t, lt) => {
  const k = E.out(clamp(lt / 1.4));
  L4.cam(ctx, 680, lerp(900, 880, k), lerp(1.12, 1.18, k), t, { hand: 4, seed: 12, rot: 0.04 });
  hall(ctx, t, { collected: 1, you: { z: lerp(3.0, 3.5, k), x: 0.75, view: 'back', walk: k < 1 ? t * 4 : null, armR: -0.4, stack: 4 } });
}, {});
// 8. He is still writing. His head stays down. — his desk from above: the head on the paper, the long grey hand writing
shot('still', K.still, (ctx, t, lt) => {
  L4.cam(ctx, 560, lerp(1060, 1100, clamp(lt / 1.8)), lerp(1.0, 1.06, clamp(lt / 1.8)), t, { hand: 4, seed: 13 });
  X.desk(ctx, t, { write: 0.55 + (t - K.still) * 0.08 });
}, {});
shot('down', K.down, (ctx, t, lt) => {
  L4.cam(ctx, 620, lerp(500, 470, clamp(lt / 1.8)), lerp(1.5, 1.65, clamp(lt / 1.8)), t, { hand: 3, seed: 14, rot: -0.04 });
  X.desk(ctx, t, { write: 0.7 + (t - K.down) * 0.08 });
  pulse(ctx, t, K.down + 0.9, 0.24);
}, { capY: () => 1640 });
// 9. His hall ticket has no photo. — the ticket, the dashed empty photo box
shot('ticket', K.ticket, (ctx, t, lt) => {
  L4.cam(ctx, lerp(560, 760, E.inOut(clamp(lt / 2))), 900, lerp(1.0, 1.5, E.inOut(clamp(lt / 2))), t, { hand: 4, seed: 15 });
  X.ticket(ctx, t, { photo: 0 });
  pulse(ctx, t, K.noW, 0.3);
}, { capY: () => 1560 });
// 10. Every invigilator checks the face. So you lift his head. — your face, then your hand grips his hair and lifts
shot('face', K.face, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.05, 1.12, clamp(lt / 2)), t, { hand: 4, seed: 16 });
  Wd8.myFace(ctx, t, { fear: 0.35, look: 0.5, rim: '#ffc27a', bg0: '#8a5a24', bg1: '#3a200c' });
}, {});
shot('lift', K.lift, (ctx, t, lt) => {
  const reach = clamp((t - K.lift) / 0.9), lift = clamp((t - K.liftW) / 1.6);
  L4.cam(ctx, 600, lerp(700, 640, clamp(lt / 2)), lerp(1.2, 1.3, clamp(lt / 2)), t, { hand: 4, seed: 17 });
  X.desk(ctx, t, { write: 0.8, hand: lift < 0.05, lift, reach });
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(0,0,0,${0.5 * lift})`; ctx.fillRect(0, 0, W, H); ctx.restore();
}, {});
// 11. The lights go out. — wide, you beside him; the tubes snap off on "out", only blue window light
shot('out', K.out, (ctx, t, lt) => {
  L4.cam(ctx, 680, 880, lerp(1.18, 1.24, clamp(lt / 1.8)), t, { hand: 3, seed: 18 });
  hall(ctx, t, { collected: 1, you: { z: 3.5, x: 0.75, view: 'back', armR: -0.4, stack: 4 }, fans: t < K.outW ? 8 : 3 });
}, {});
// 12. His back unfolds. He is taller than the hall. — from behind he rises to the ceiling; SCALE: he turns, you tiny below
shot('unfold', K.unfold, (ctx, t, lt) => {
  const r = clamp((lt - 0.3) / 1.4), [sx, sy] = shake(t, K.unfold + 1.4, 14, 0.4);
  L4.cam(ctx, 620, lerp(860, 640, E.inOut(r)), lerp(1.15, 1.0, r), t, { hand: 3, seed: 19, sx, sy, rot: 0.03 });
  hall(ctx, t, { collected: 1, boy: { rise: r }, you: { z: 3.5, x: 0.75, view: 'back', armR: -0.4, stack: 4 }, fans: 3 });
}, {});
shot('tall', K.tall, (ctx, t, lt) => {
  L4.cam(ctx, 600, lerp(900, 880, clamp(lt / 2.4)), lerp(0.95, 1.0, clamp(lt / 2.4)), t, { hand: 4, seed: 20, rot: -0.03 });
  hall(ctx, t, { collected: 1, boy: false, front: { z: 3.2, x: 0 }, you: { z: 2.4, x: 0.75, view: 'back', armR: -0.4, stack: 4 }, fans: 3 });
  pulse(ctx, t, K.tall + 0.1, 0.35, 1.6);
}, {});
// 13. He puts his pen in your hand. — his grey fingers lay the pen in your palm; then your face, his hanging head behind
shot('pen', K.pen, (ctx, t, lt) => {
  L4.cam(ctx, 540, 960, lerp(1.0, 1.08, clamp(lt / 1.8)), t, { hand: 3, seed: 21 });
  X.penGive(ctx, t, { k: clamp((t - K.pen - 0.1) / 1.4) });
}, {});
shot('penFace', K.penFace, (ctx, t, lt) => {
  const k = E.inOut(clamp((lt - 0.1) / 1.0));
  L4.cam(ctx, 560, 960, lerp(1.05, 1.1, clamp(lt / 1.4)), t, { hand: 5, seed: 22 });
  Wd8.myFace(ctx, t, { fear: 0.95, look: -0.6, rim: '#7fb0ff', light: 0.3, bg0: '#0d1c34', bg1: '#03070e', behind: (c) => {
    c.save(); c.translate(260, lerp(-300, 330, k));
    c.fillStyle = '#9a9488'; c.fillRect(-40, -700, 80, 560);
    c.fillStyle = '#0e0c10'; c.beginPath(); c.ellipse(0, -60, 210, 210, 0, 0, 7); c.fill();
    c.fillStyle = '#8a8478'; c.beginPath(); c.ellipse(0, 60, 170, 200, 0, 0, 7); c.fill();
    c.fillStyle = '#0e0c10'; c.beginPath(); c.ellipse(0, -80, 205, 100, 0, Math.PI, 0); c.fill();
    c.restore();
  } });
}, {});
// 14. He sticks a photo on his ticket. Yours. — his fingers press a photo into the box: YOUR face
shot('photo', K.photo, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.yours, 14, 0.35);
  L4.cam(ctx, lerp(620, 790, E.inOut(clamp((t - K.photo) / (K.yours - K.photo + 0.4)))), 900, lerp(1.1, 1.65, E.inOut(clamp((t - K.photo) / (K.yours - K.photo + 0.4)))), t, { hand: 3, seed: 23, sx, sy });
  X.ticket(ctx, t, { light: 0.45, photo: inv(K.yours - 0.35, K.yours + 0.1, t), press: clamp((t - K.photo - 0.2) / (K.yours - K.photo - 0.4)) });
  pulse(ctx, t, K.yours, 0.4, 1.6);
}, {});
// 15. The lights come back on. — smash to the bright hall; at seat 13 sits a normal-sized figure in a dark shirt
shot('on', K.on, (ctx, t, lt) => {
  L4.cam(ctx, 540, 880, lerp(1.05, 1.12, clamp(lt / 2.4)), t, { hand: 4, seed: 24 });
  hall(ctx, t, { boy: false, you13: true });
  flash(ctx, t, K.on, 0.85, 0.3);
}, {});
// 16. You're sitting at seat 13. — closer on the dark shirt bowed over the sheet, plate 13
shot('sitting', K.sitting, (ctx, t, lt) => {
  L4.cam(ctx, BX + 30, lerp(1020, 1000, clamp(lt / 2.4)), lerp(2.1, 2.25, clamp(lt / 2.4)), t, { hand: 3, seed: 25, rot: 0.03 });
  hall(ctx, t, { boy: false, you13: true });
}, { capY: () => 1640 });
// 17. You can't stop writing. — your own hand racing across a sheet already full, your photo on the ticket
shot('twist', K.twist, (ctx, t, lt) => {
  L4.cam(ctx, 560, 1000, lerp(1.0, 1.1, clamp(lt / 1.8)), t, { hand: 6, seed: 26, rot: 0.04 });
  X.myWriting(ctx, t, {});
  flash(ctx, t, K.twist, 0.5, 0.3); pulse(ctx, t, K.twist + 0.1, 0.32);
}, {});
// 18-19. He walks the rows with your badge. Which rule would you break? — him walking down the aisle toward you, your badge on
shot('badge', K.badge, (ctx, t, lt) => {
  const k = clamp(lt / 6);
  L4.cam(ctx, lerp(600, 610, k), lerp(820, 780, k), lerp(1.0, 1.08, k), t, { hand: 5, seed: 27, rot: lerp(0.02, 0.04, k) });
  hall(ctx, t, { boy: false, you13: true, front: { z: lerp(9.0, 3.4, E.out(k)), x: 0.75, badge: true, walk: t * 2.2 } });
  pulse(ctx, t, K.badge + 0.2, 0.22);
}, { capY: (lt) => (lt + K.badge >= K.ask ? 1400 : 1640) });
// loop: back to the frame-1 picture so the replay is seamless
shot('loop', K.loop, (ctx, t, lt) => {
  L4.cam(ctx, 540, 880, 1.04, t, { hand: 4 });
  hall(ctx, t, { light: 1 });
}, { captions: false });

function post(ctx, canvas, t, cur) {
  const lt = light(t);
  L4.bloom(ctx, canvas, lt > 0.5 ? 0.3 : 0.22);
  L4.grade(ctx, lt > 0.5 ? '#ff9a3c' : '#3c7aa8', 0.05, ['still', 'down', 'lift', 'twist'].includes(cur.name) ? 0.7 : 0.5);
  if (cur.meta.captions !== false) { const cy = (cur.meta.capY && cur.meta.capY(t - cur.start)) || 1530; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, cy - 190, 0, cy + 150); g.addColorStop(0, 'rgba(14,5,6,0)'); g.addColorStop(0.5, `rgba(14,5,6,${lt > 0.5 ? 0.45 : 0.3})`); g.addColorStop(1, 'rgba(14,5,6,0)'); ctx.fillStyle = g; ctx.fillRect(0, cy - 190, W, 340); ctx.restore(); }
  for (const [t0, dir] of [[K.bell, 1], [K.lift, -1], [K.tall, 1], [K.on, 1], [K.twist, -1], [K.badge, 1]]) { const k = 1 - clamp((t - t0) / 0.14); if (t >= t0 && k > 0) L4.whip(ctx, canvas, k, dir); }
}
function overlay(ctx, t, cur) {
  if (t < 1.7) {
    const a = clamp(t / 0.15) * clamp((1.7 - t) / 0.15);
    ctx.save(); ctx.globalAlpha = 0.4 * a; const g = ctx.createLinearGradient(0, 120, 0, 360); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(20,6,4,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 120, W, 240); ctx.restore();
    L4.title(ctx, 'He is too tall for his bench.', 540, 262, 66, '#fbf6ee', a, true);
  }
  if (t >= K.ask && t < K.loop) {
    const a = clamp((t - K.ask - 0.3) / 0.25) * clamp((K.loop - t) / 0.2);
    ctx.save(); ctx.globalAlpha = 0.75 * clamp((t - K.ask) / 0.3) * clamp((K.loop - t) / 0.2); const gb = ctx.createLinearGradient(0, 1300, 0, 1920); gb.addColorStop(0, 'rgba(10,4,4,0)'); gb.addColorStop(0.1, 'rgba(10,4,4,0.85)'); gb.addColorStop(1, 'rgba(10,4,4,0.95)'); ctx.fillStyle = gb; ctx.fillRect(0, 1300, W, 620); ctx.restore();
    L4.title(ctx, 'A · leave his sheet', 540, 1590, 66, '#ffb84a', a);
    L4.title(ctx, 'B · lift his head', 540, 1685, 66, '#ff4a3d', a);
    L4.title(ctx, 'Just type A or B', 540, 1790, 40, '#fbf6ee', a * 0.85, true);
  }
}
function cover(ctx, t) {
  ctx.save(); L4.cam(ctx, 540, 830, 1.12, 0, { hand: 0 });
  X.hall(ctx, 3, { light: 1 });
  ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  L4.bloom(ctx, ctx.canvas, 0.32); L4.grade(ctx, '#ff9a3c', 0.05, 0.55);
  const g = ctx.createLinearGradient(0, 1300, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.85)'); ctx.fillStyle = g; ctx.fillRect(0, 1300, W, 620);
  L4.title(ctx, 'Too tall for', 540, 1530, 112, '#fbf6ee');
  L4.title(ctx, 'his bench.', 540, 1655, 132, '#ff4a3d');
  L4.title(ctx, 'NIGHT SHIFT · the exam hall', 540, 1770, 44, '#ffb84a', 0.95, true);
  L4.grain(ctx, 0.5, 0.06);
}
return { look: 'v4', shots, K, post, overlay, cover, capY: 1530, hudState: () => ({}) };
};
