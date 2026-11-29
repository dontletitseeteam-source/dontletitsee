// NIGHT SHIFT S2 Ep 5 "The sleeper coach" (HIS LEGS REACH THE FLOOR). NO-VOICE episode (owner, 2026-11-28: no ElevenLabs
// spend on payg until the 12-05 renewal): one serif sentence at a time (nv_timeline.py 13) over train rumble + score.
// v5 recipe: a sleeper coach (everyone has slept in one), its most familiar figure (the passenger asleep on the top berth)
// wrong in outline (legs hanging from the top berth all the way to the floor), the trap is the coach's own ritual (the TTE
// checks the chart and wakes a ticketless sleeper by tapping his foot), twist "Your legs reach the floor." Bright warm opening.
const D = require('./draw');
const X = require('./sets_sleeper');
const Wd8 = require('./sets_wedding');
const L4 = require('./look4');
const { W, H, clamp, lerp, inv, E, shake } = D;
const { P, S, MZ, FL, CE, SIDE_UP } = X;

module.exports = function build(TL) {
const Ln = id => TL.lines[id - 1];
const Wd = (id, k) => Ln(id).words[k].start;
const S0 = id => Ln(id).start - 0.04;
const C2 = id => Ln(id).captions[1].start - 0.04;
const END = TL.duration;
const K = {
  down: C2(2), floorW: Wd(2, 11), you: S0(3), r1: S0(4), r1act: Wd(4, 2), r2: S0(5), r2act: Wd(5, 3), tick: S0(6), kept: C2(6),
  reach: S0(7), empty: S0(8), emptyW: Wd(8, 4), toes: Wd(8, 4) + 0.7, wake: S0(9), tap: C2(9), tapW: Wd(9, 9), out: S0(10), outW: Wd(10, 3),
  slide: S0(11), climb: S0(12), tall: C2(12), takes: S0(13), writes: S0(14), yours: C2(14), on: S0(15), lying: S0(16), twist: S0(17),
  coat: S0(18), ask: S0(19), loop: END - 0.72,
};
const light = t => (t < K.outW ? 1 : t < K.on ? 0.14 : 1);
const shots = [];
const shot = (name, start, draw, meta) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.35, col = '255,245,225') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pulse = (ctx, t, t0, a = 0.35, k = 2.2) => { if (t < t0) return; const v = a * Math.exp(-(t - t0) * k); if (v < 0.01) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createRadialGradient(540, 960, 300, 540, 960, 1200); g.addColorStop(0, 'rgba(200,20,30,0)'); g.addColorStop(1, `rgba(200,20,30,${v})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const [LX, LTOP] = P(0.5, SIDE_UP, MZ), [, LFOOT] = P(0.5, FL, MZ);    // the legs on screen
const coach = (ctx, t, o = {}) => X.coach(ctx, t, { light: light(t), ...o });

// 1. HOOK: the bright coach, berth 72's legs hang from the top berth to the floor, centred. Toes flex at 0.3 s.
shot('hook', 0, (ctx, t, lt) => {
  L4.cam(ctx, lerp(720, 735, clamp(lt / 1.7)), 1080, lerp(1.0, 1.06, E.out(clamp(lt / 1.7))), t, { hand: 4 });
  coach(ctx, t, { him: { tap: inv(0.2, 0.5, t) } });
}, {});
shot('closer', 1.7, (ctx, t, lt) => {
  L4.cam(ctx, 770, lerp(1000, 980, clamp(lt / 1.4)), lerp(1.45, 1.55, E.inOut(clamp(lt / 1.4))), t, { hand: 5, seed: 2 });
  coach(ctx, t, { him: { tap: 0.6 } });
}, {});
// 2. But his legs hang from the top berth down to the floor. — tilt from the blanket on 72 down the legs to the feet, dutch
shot('legs', S0(2), (ctx, t, lt) => {
  const k = E.inOut(clamp((t - S0(2)) / (K.floorW - S0(2) + 0.3)));
  L4.cam(ctx, LX - 20, lerp(LTOP + 80, LFOOT - 120, k), 2.1, t, { hand: 4, seed: 3, rot: -0.05 });
  coach(ctx, t, { him: { tap: 0.4 } });
  pulse(ctx, t, K.floorW, 0.28);
}, {});
// 3. You are the TTE tonight. — from behind you in the aisle, the legs ahead
shot('you', K.you, (ctx, t, lt) => {
  L4.cam(ctx, 640, lerp(1060, 1040, clamp(lt / 2)), lerp(1.12, 1.18, clamp(lt / 2)), t, { hand: 5, seed: 4 });
  coach(ctx, t, { you: { z: 1.95, x: 0.0, view: 'back', walk: t * 4, armR: -0.12 } });
}, {});
// 4. Rule one: check every berth against the chart. — the note, then the chart ticks
shot('note1', K.r1, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'nBg', 0.08, (x) => coach(x, t, {}), 1);
  L4.cam(ctx, 540, 950, lerp(1.0, 1.06, E.out(clamp(lt / 1.4))), t, { hand: 5, seed: 5, rot: -0.02 });
  X.note(ctx, t, { l1: K.r1 + 0.15, l2: 999 });
}, {});
shot('r1act', K.r1act, (ctx, t, lt) => {
  L4.cam(ctx, 540, 960, lerp(1.0, 1.06, clamp(lt / 2)), t, { hand: 5, seed: 6 });
  X.chart(ctx, t, { ticks: clamp((t - K.r1act) / 2.2) * 0.45 });
}, {});
// 5. Rule two: never wake berth 72. — the note's 2nd line, then the number plate 72 above the legs
shot('note2', K.r2, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'nBg2', 0.08, (x) => coach(x, t, {}), 1);
  L4.cam(ctx, 540, 960, lerp(1.06, 1.12, E.out(clamp(lt / 1.4))), t, { hand: 5, seed: 7, rot: -0.02 });
  X.note(ctx, t, { l1: 0, l2: K.r2 + 0.1 });
}, {});
shot('r2act', K.r2act, (ctx, t, lt) => {
  const [nx, ny] = P(0.6, SIDE_UP, MZ - 0.45);
  L4.cam(ctx, lerp(nx + 60, LX, E.inOut(clamp(lt / 1.6))), lerp(ny + 40, LTOP + 120, E.inOut(clamp(lt / 1.6))), lerp(3.2, 2.2, E.inOut(clamp(lt / 1.6))), t, { hand: 4, seed: 8 });
  coach(ctx, t, { him: { tap: 0.3 } });
  pulse(ctx, t, K.r2act + 0.4, 0.22);
}, {});
// 6. Every ticket matches the chart. Rule one, kept. — ticks run down the chart; then your face, calm
shot('tick', K.tick, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(900, 1000, clamp(lt / 2.2)), 1.25, t, { hand: 5, seed: 9, rot: 0.03 });
  X.chart(ctx, t, { ticks: lerp(0.45, 0.99, clamp((t - K.tick) / 1.8)) });
}, {});
shot('kept', K.kept, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.05, 1.1, clamp(lt / 1.8)), t, { hand: 4, seed: 10 });
  Wd8.myFace(ctx, t, { fear: 0.15, look: 0.4, rim: '#ffc27a', bg0: '#6a4a24', bg1: '#2a1a0c' });
}, {});
// 7. Then you reach berth 72. — low wide: you stop right in front of the legs
shot('reach', K.reach, (ctx, t, lt) => {
  const k = E.out(clamp(lt / 1.4));
  L4.cam(ctx, 690, lerp(1180, 1150, k), lerp(1.2, 1.3, k), t, { hand: 4, seed: 11, rot: 0.04 });
  coach(ctx, t, { you: { z: lerp(1.85, 2.3, k), x: 0.0, view: 'back', walk: k < 1 ? t * 4 : null, armR: -0.25 } });
}, {});
// 8. The chart says 72 is empty. — chart, row 72 lights red; then the toes tap the floor with the train
shot('empty', K.empty, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1060, 1120, E.inOut(clamp(lt / 1.4))), lerp(1.3, 1.6, E.inOut(clamp(lt / 1.6))), t, { hand: 4, seed: 12 });
  X.chart(ctx, t, { ticks: 1, hl: inv(K.emptyW - 0.2, K.emptyW + 0.2, t) });
  pulse(ctx, t, K.emptyW, 0.3);
}, {});
shot('toes', K.toes, (ctx, t, lt) => {
  L4.cam(ctx, 540, 1100, lerp(1.0, 1.08, clamp(lt / 1.6)), t, { hand: 3, seed: 13 });
  X.foot(ctx, t, { twitch: 1 });
}, {});
// 9. Every TTE wakes a ticketless sleeper. So you tap his foot. — your hand comes in, taps
shot('wake', K.wake, (ctx, t, lt) => {
  const k = clamp((t - K.wake) / (K.tapW - K.wake + 0.2));
  const [sx, sy] = shake(t, K.tapW + 0.25, 10, 0.3);
  L4.cam(ctx, 540, 1150, lerp(1.0, 1.1, k), t, { hand: 4, seed: 14, sx, sy });
  X.foot(ctx, t, { tap: k, t0: K.tapW, twitch: t > K.tapW + 0.3 ? 1.5 : 0 });
}, {});
// 10. The lights go out. — wide; bulbs snap off on "out", the blue night lamps come on
shot('out', K.out, (ctx, t, lt) => {
  L4.cam(ctx, 690, 1120, lerp(1.15, 1.22, clamp(lt / 1.8)), t, { hand: 3, seed: 15 });
  coach(ctx, t, { you: { z: 2.3, x: 0.0, view: 'back', armR: -0.25 }, fans: t < K.outW ? 9 : 3 });
}, {});
// 11. The legs slide up into the dark. — low angle on the legs, they pull up into the berth
shot('slide', K.slide, (ctx, t, lt) => {
  const up = clamp((lt - 0.3) / 1.8);
  L4.cam(ctx, LX - 10, lerp(LFOOT - 260, LTOP + 260, E.inOut(up)), 1.75, t, { hand: 3, seed: 16, rot: 0.04 });
  coach(ctx, t, { him: { up } , fans: 3 });
}, {});
// 12. He climbs down. He is taller than the coach. — he drops into the aisle; SCALE: you small, him bent under the roof
shot('climb', K.climb, (ctx, t, lt) => {
  const k = E.outBack(clamp((lt - 0.25) / 0.5));
  const [sx, sy] = shake(t, K.climb + 0.6, 16, 0.4);
  L4.cam(ctx, 640, 900, 1.3, t, { hand: 4, seed: 17, sx, sy });
  coach(ctx, t, { him: { up: 1 }, empty72: k > 0.5, tall: k > 0 ? { z: 2.6, x: 0.3, turn: 0, light: 0.6 } : null, fans: 3 });
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(0,0,0,${0.8 * (1 - clamp((lt - 0.2) / 0.45))})`; if (lt < 0.65) ctx.fillRect(0, 0, W, H); ctx.restore();
}, {});
shot('tall', K.tall, (ctx, t, lt) => {
  L4.cam(ctx, 600, lerp(900, 870, clamp(lt / 2.4)), lerp(0.92, 0.98, clamp(lt / 2.4)), t, { hand: 4, seed: 18, rot: -0.03 });
  coach(ctx, t, { him: { up: 1 }, empty72: true, tall: { z: 2.45, x: 0.22, turn: 1, light: 0.6 }, fans: 3 });
  pulse(ctx, t, K.tall + 0.1, 0.35, 1.6);
}, {});
// 13. He takes the chart from your hand. — your face, terrified; his sideways head lowers in behind you
shot('takes', K.takes, (ctx, t, lt) => {
  const k = E.inOut(clamp((lt - 0.2) / 1.6));
  L4.cam(ctx, 560, 960, lerp(1.05, 1.12, clamp(lt / 2.4)), t, { hand: 5, seed: 19 });
  Wd8.myFace(ctx, t, { fear: 0.95, look: -0.6, rim: '#7fb0ff', light: 0.3, bg0: '#0d1c34', bg1: '#03070e', behind: (c) => {
    c.save(); c.translate(250, lerp(-200, 360, k)); c.rotate(1.3); c.fillStyle = '#5e6c80'; c.beginPath(); c.ellipse(0, 0, 210, 260, 0, 0, 7); c.fill();
    c.fillStyle = '#05070c'; c.beginPath(); c.ellipse(0, -110, 215, 170, 0, Math.PI, 0); c.fill();
    for (const s of [-1, 1]) { c.fillStyle = '#020306'; c.beginPath(); c.ellipse(s * 75, 10, 40, 20, 0, 0, 7); c.fill(); c.fillStyle = '#f4f8ff'; c.beginPath(); c.arc(s * 75, 8, 7, 0, 7); c.fill(); }
    c.restore();
  } });
}, {});
// 14. He writes a name on 72. Yours. — the chart in the blue dark, his long grey hand in YOUR black sleeve writing
shot('writes', K.writes, (ctx, t, lt) => {
  const w = clamp((t - K.writes - 0.3) / (K.yours - K.writes - 0.2));
  const [sx, sy] = shake(t, K.yours, 14, 0.35);
  L4.cam(ctx, 540, 1080, lerp(1.35, 1.5, clamp(lt / 3.8)), t, { hand: 3, seed: 20, sx, sy });
  const o = { ticks: 1, hl: 1, write: w, light: 0.45 }; const pen = X.chart(ctx, t, o) || [-240, 250];
  const a = -0.06, px = 540 + pen[0] * Math.cos(a) - pen[1] * Math.sin(a), py = 980 + pen[0] * Math.sin(a) + pen[1] * Math.cos(a);
  if (w < 1) X.penHand(ctx, px + 10, py - 260, t, { light: 0.45, ang: -0.25 });
  pulse(ctx, t, K.yours, 0.4, 1.6);
}, {});
// 15. The lights come back on. — smash to the bright coach; the legs hang from 72 again (black trousers, polished shoes)
shot('on', K.on, (ctx, t, lt) => {
  L4.cam(ctx, 735, 1080, lerp(1.05, 1.12, clamp(lt / 2.4)), t, { hand: 4, seed: 21 });
  coach(ctx, t, { him: { you: true } });
  flash(ctx, t, K.on, 0.85, 0.3);
}, {});
// 16. You're lying on the top berth. — your face on its side on the blue rexine, a caged fan turning right above you
shot('lying', K.lying, (ctx, t, lt) => {
  L4.cam(ctx, 540, 960, lerp(1.0, 1.06, clamp(lt / 2.4)), t, { hand: 3, seed: 22 });
  ctx.fillStyle = '#1a3a9a'; ctx.fillRect(-400, -400, 1880, 2720);
  ctx.save(); ctx.translate(540, 960); ctx.rotate(-Math.PI / 2); ctx.translate(-540, -960);
  Wd8.myFace(ctx, t, { fear: 0.85, look: 0.7, rim: '#ffc27a', bg0: '#3a6ad8', bg1: '#1a3a9a', blink: (t - K.lying) % 1.7 > 1.6 });
  ctx.restore();
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#fbe4b4'; ctx.fillRect(0, 0, 1080, 150);
  const r = 210; ctx.strokeStyle = '#7a7e86'; ctx.lineWidth = 10; ctx.beginPath(); ctx.arc(860, 140, r, 0, Math.PI * 2); ctx.stroke();
  for (let k = 0; k < 3; k++) { const an = t * 9 + k * 2.094; ctx.fillStyle = 'rgba(90,94,104,0.85)'; ctx.beginPath(); ctx.ellipse(860 + Math.cos(an) * 90, 140 + Math.sin(an) * 90, 100, 26, an, 0, 7); ctx.fill(); }
  ctx.restore();
}, { capY: () => 1640 });
// 17. Your legs reach the floor. — wide, bright: from berth 72 YOUR legs (black trousers) hang to the floor; tilt to the shoes
shot('twist', K.twist, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.8));
  L4.cam(ctx, LX - 30, lerp(LTOP + 200, LFOOT - 160, k), lerp(1.7, 1.9, k), t, { hand: 4, seed: 23, rot: 0.05 });
  coach(ctx, t, { him: { you: true } });
  flash(ctx, t, K.twist, 0.5, 0.3); pulse(ctx, t, K.twist + 0.1, 0.32);
}, {});
// 18-19. He checks tickets in your coat. Which rule would you break? — him in your black coat with your chart, coming down the aisle
shot('coat', K.coat, (ctx, t, lt) => {
  const k = clamp(lt / 6);
  L4.cam(ctx, lerp(640, 620, k), lerp(1000, 960, k), lerp(1.08, 1.16, k), t, { hand: 5, seed: 24, rot: lerp(0.03, 0.05, k) });
  coach(ctx, t, { him: { you: true }, tall: { z: lerp(5.0, 3.5, k), x: 0.2, coat: true, chart: true, walk: t * 2.2, turn: 1, side: 1 } });
  pulse(ctx, t, K.coat + 0.2, 0.22);
}, { capY: (lt) => (lt + K.coat >= K.ask ? 1400 : 1640) });
// loop: back to the frame-1 picture so the replay is seamless
shot('loop', K.loop, (ctx, t, lt) => {
  L4.cam(ctx, 720, 1080, 1.0, t, { hand: 4 });
  coach(ctx, t, { light: 1 });
}, { captions: false });

function post(ctx, canvas, t, cur) {
  const lt = light(t);
  L4.bloom(ctx, canvas, lt > 0.5 ? 0.3 : 0.22);
  L4.grade(ctx, lt > 0.5 ? '#ff9a3c' : '#3c7aa8', 0.05, ['wake', 'toes', 'writes'].includes(cur.name) ? 0.7 : 0.5);
  if (cur.meta.captions !== false) { const cy = (cur.meta.capY && cur.meta.capY(t - cur.start)) || 1530; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, cy - 190, 0, cy + 150); g.addColorStop(0, 'rgba(14,5,6,0)'); g.addColorStop(0.5, `rgba(14,5,6,${lt > 0.5 ? 0.45 : 0.3})`); g.addColorStop(1, 'rgba(14,5,6,0)'); ctx.fillStyle = g; ctx.fillRect(0, cy - 190, W, 340); ctx.restore(); }
  for (const [t0, dir] of [[K.wake, 1], [K.climb, -1], [K.on, 1], [K.twist, -1], [K.coat, 1]]) { const k = 1 - clamp((t - t0) / 0.14); if (t >= t0 && k > 0) L4.whip(ctx, canvas, k, dir); }
}
function overlay(ctx, t, cur) {
  if (t < 1.7) {
    const a = clamp(t / 0.15) * clamp((1.7 - t) / 0.15);
    ctx.save(); ctx.globalAlpha = 0.4 * a; const g = ctx.createLinearGradient(0, 120, 0, 360); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(20,6,4,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 120, W, 240); ctx.restore();
    L4.title(ctx, 'His legs reach the floor.', 540, 262, 70, '#fbf6ee', a, true);
  }
  if (t >= K.ask && t < K.loop) {
    const a = clamp((t - K.ask - 0.3) / 0.25) * clamp((K.loop - t) / 0.2);
    ctx.save(); ctx.globalAlpha = 0.75 * clamp((t - K.ask) / 0.3) * clamp((K.loop - t) / 0.2); const gb = ctx.createLinearGradient(0, 1300, 0, 1920); gb.addColorStop(0, 'rgba(10,4,4,0)'); gb.addColorStop(0.1, 'rgba(10,4,4,0.85)'); gb.addColorStop(1, 'rgba(10,4,4,0.95)'); ctx.fillStyle = gb; ctx.fillRect(0, 1300, W, 620); ctx.restore();
    L4.title(ctx, 'A · skip berth 72', 540, 1590, 66, '#ffb84a', a);
    L4.title(ctx, 'B · wake him', 540, 1685, 66, '#ff4a3d', a);
    L4.title(ctx, 'Just type A or B', 540, 1790, 40, '#fbf6ee', a * 0.85, true);
  }
}
function cover(ctx, t) {
  ctx.save(); L4.cam(ctx, 735, 1010, 1.12, 0, { hand: 0 });
  X.coach(ctx, 3, { light: 1, him: { tap: 0.4 } });
  ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  L4.bloom(ctx, ctx.canvas, 0.32); L4.grade(ctx, '#ff9a3c', 0.05, 0.55);
  const g = ctx.createLinearGradient(0, 1300, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.85)'); ctx.fillStyle = g; ctx.fillRect(0, 1300, W, 620);
  L4.title(ctx, 'His legs reach', 540, 1530, 112, '#fbf6ee');
  L4.title(ctx, 'the floor.', 540, 1655, 132, '#ff4a3d');
  L4.title(ctx, 'NIGHT SHIFT · the sleeper coach', 540, 1770, 44, '#ffb84a', 0.95, true);
  L4.grain(ctx, 0.5, 0.06);
}
return { look: 'v4', shots, K, post, overlay, cover, capY: 1530, hudState: () => ({}) };
};
