// NIGHT SHIFT S3 Ep 1 "The mehndi night" (HER PALM SAYS YOUR NAME). NO-VOICE episode (ElevenLabs still payg on 2026-12-03,
// owner rule: no paid voice until the renewal): one serif sentence at a time (nv_timeline.py 17) over a dholak + harmonium
// sangeet groove, women singing "ooh" pads, clapping and bangles. v5 recipe: a place everyone has been to (the mehndi night),
// its most familiar figure made wrong in outline (the aunty nobody knows, whose arm, jointed three times, reaches over every head
// across the whole courtyard to rest her palm on your cushion), the place's own ritual as the trap (every mehndi artist hides
// the groom's name in the pattern), twist <= 5 words about "you" ("Her palm says your name." — "Ravi", from your stall sign).
// Bright warm opening held until ~33 s (ANALYTICS: no dark beat inside the first 6 s; the baraat's band carries the hook).
const D = require('./draw');
const M = require('./sets_mehndi');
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
  across: C2(2), acrossW: Wd(2, 6), you: S0(3), r1: S0(4), r1act: Wd(4, 3), r2: S0(5), r2act: C2(5), finish: S0(6), kept: C2(6),
  waiting: S0(7), cushion: C2(7), nobody: S0(8), whose: C2(8), every: S0(9), hide: C2(9),
  out: S0(10), outW: Wd(10, 3), cone: S0(11), self: C2(11), grip: S0(12), wrist: C2(12), pull: S0(13), across2: C2(13),
  on: S0(14), onW: Wd(14, 3), beside: S0(15), back: C2(15), twist: S0(16), hold: S0(17), letgo: C2(17), ask: S0(18), loop: END - 0.72,
};
const light = t => (t < K.outW ? 1 : t < K.onW ? 0.1 : 1);
const shots = [];
const shot = (name, start, draw, meta) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.35, col = '255,240,220') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pulse = (ctx, t, t0, a = 0.35, k = 2.2) => { if (t < t0) return; const v = a * Math.exp(-(t - t0) * k); if (v < 0.01) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createRadialGradient(540, 960, 300, 540, 960, 1200); g.addColorStop(0, 'rgba(200,20,30,0)'); g.addColorStop(1, `rgba(200,20,30,${v})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const court = (ctx, t, o = {}) => M.courtyard(ctx, t, { light: light(t), ...o });
const reachHook = t => 0.35 + 0.65 * E.outBack(clamp((t - 0.2) / 0.32));
// camera path along the arm: palm -> 3rd elbow -> 2nd elbow -> 1st elbow -> her face
const ARMPATH = [[560, 1240, 2.3], [200, 1080, 2.1], [980, 860, 2.0], [900, 520, 2.0], [560, 560, 2.2]];
const along = (k) => { const n = ARMPATH.length - 1, f = clamp(k) * n, i = Math.min(n - 1, Math.floor(f)), u = E.inOut(f - i); return ARMPATH[i].map((v, j) => lerp(v, ARMPATH[i + 1][j], u)); };
// the cone tracing the pattern (tip position in world coords of bigPalm's frame)
const coneAt = (t, r = 150, cx = 540, cy = 1050) => [cx + Math.cos(t * 3.1) * r * 0.8 + Math.sin(t * 7.3) * 18, cy + Math.sin(t * 2.3) * r + Math.cos(t * 5.1) * 14];

// 1. HOOK: the bright courtyard; at the back the aunty's arm swings forward over every head and her palm slaps onto your cushion.
shot('hook', 0, (ctx, t, lt) => {
  L4.cam(ctx, 560, lerp(880, 860, clamp(lt / 1.7)), lerp(1.12, 1.18, E.out(clamp(lt / 1.7))), t, { hand: 4 });
  court(ctx, t, { reach: reachHook(t) });
}, {});
shot('closer', 1.7, (ctx, t, lt) => {
  L4.cam(ctx, 600, lerp(860, 820, clamp(lt / 1.4)), lerp(1.5, 1.62, E.inOut(clamp(lt / 1.4))), t, { hand: 5, seed: 2 });
  court(ctx, t, {});
}, {});
// 2. But one aunty's arm reaches across the whole courtyard. — follow the arm from her palm, over the heads, back to her smile
shot('arm', S0(2), (ctx, t, lt) => {
  const [x, y, z] = along(lt / (K.across + 1.6 - S0(2)));
  L4.cam(ctx, x, y, z, t, { hand: 4, seed: 3, rot: -0.03 });
  court(ctx, t, {});
  pulse(ctx, t, K.acrossW, 0.25);
}, { capY: () => 1560 });
// 3. You are the mehndi artist. — you from behind at your stall, cone up; your sign "Ravi"; her palm waiting on the cushion
shot('you', K.you, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.0, 1.07, clamp(lt / 2)), t, { hand: 4, seed: 4 });
  Wd8.myFace(ctx, t, { fear: 0.05, look: 0.4, rim: '#ffd080', light: 1, bg0: '#ff5aa5', bg1: '#6a0a30',
    behind: (x) => { for (let i = 0; i < 30; i++) D.glow(x, D.hash(i * 3.1) * 1300 - 110, D.hash(i * 5.7) * 800 + 100, 30 + D.hash(i) * 40, 'rgba(255,220,150,A)', 0.45); } });
  ctx.fillStyle = '#2a7a3a'; ctx.beginPath(); ctx.moveTo(250, 1700); ctx.lineTo(870, 1700); ctx.lineTo(900, 2300); ctx.lineTo(220, 2300); ctx.closePath(); ctx.fill();
  const ty = lerp(1340, 1300, clamp(lt / 1.5));
  ctx.fillStyle = '#e8e0cc'; ctx.beginPath(); ctx.moveTo(880, 1180); ctx.lineTo(990, 1140); ctx.lineTo(1150, 1800); ctx.lineTo(990, 1840); ctx.closePath(); ctx.fill();
  M.cone(ctx, 1010, ty, 1, true);
  ctx.fillStyle = '#8a5638'; ctx.beginPath(); ctx.ellipse(925, ty - 150, 62, 80, -0.5, 0, Math.PI * 2); ctx.fill();
  M.sign(ctx, 250, 330, 1.3, 1);
}, {});
// 4. Rule one: every hand gets mehndi. — the note, then a row of hands held out, the cone working along them
shot('note1', K.r1, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'nBg', 0.08, (x) => { L4.cam(x, 540, 800, 1.3, t, { hand: 0 }); court(x, t, {}); }, 1);
  L4.cam(ctx, 540, 950, lerp(1.0, 1.08, E.out(clamp(lt / 1.6))), t, { hand: 5, seed: 5, rot: -0.02 });
  M.note(ctx, t, { l1: K.r1 + 0.2, l2: 999 });
}, {});
shot('r1act', K.r1act, (ctx, t, lt) => {
  const k = clamp((t - K.r1act) / 2.2);
  L4.cam(ctx, 540, 1000, lerp(1.0, 1.06, k), t, { hand: 5, seed: 6 });
  const i = Math.min(4, Math.floor(k * 5)); M.handsRow(ctx, t, { k: k * 0.95, cone: [120 + i * 210 + Math.cos(t * 9) * 20, 1000 + (i % 2) * 90 + Math.sin(t * 7) * 18] });
}, {});
// 5. Rule two: never write a name in her palm. — note line 2; then HER palm, bare, fingers twitching, red-green bangles
shot('note2', K.r2, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'nBg2', 0.08, (x) => { L4.cam(x, 540, 800, 1.3, t, { hand: 0 }); court(x, t, {}); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.08, 1.14, E.out(clamp(lt / 1.6))), t, { hand: 5, seed: 7, rot: -0.02 });
  M.note(ctx, t, { l1: 0, l2: K.r2 + 0.15 });
}, {});
shot('r2act', K.r2act, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(900, 860, clamp(lt / 2)), lerp(1.0, 1.12, clamp(lt / 2.4)), t, { hand: 4, seed: 8, rot: 0.03 });
  ctx.fillStyle = '#8a0f2a'; ctx.fillRect(-300, -300, 1680, 2520);
  M.bigPalm(ctx, t, { her: true, k: 0, close: 0.12 + 0.1 * Math.sin(t * 5) });
  pulse(ctx, t, K.r2act + 0.5, 0.22);
}, {});
// 6. You finish every hand. Rule one, kept. — the last hands get done; then the guests admire their mehndi
shot('finish', K.finish, (ctx, t, lt) => {
  const k = clamp((t - K.finish) / 1.3);
  L4.cam(ctx, 540, 1000, lerp(1.06, 1.0, k), t, { hand: 5, seed: 9 });
  M.handsRow(ctx, t, { k: lerp(0.6, 1.0, k), cone: [960 + Math.cos(t * 9) * 20, 1000 + Math.sin(t * 7) * 18] });
}, {});
shot('kept', K.kept, (ctx, t, lt) => {
  L4.cam(ctx, 560, lerp(900, 880, clamp(lt / 2)), lerp(1.25, 1.3, clamp(lt / 2)), t, { hand: 4, seed: 10 });
  court(ctx, t, { done: true });
}, {});
// 7. But her palm is still waiting on your cushion. — the long arm comes down into frame; the palm on the cushion, fingers curling
shot('waiting', K.waiting, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 3));
  L4.cam(ctx, lerp(430, 560, k), lerp(1100, 1290, k), lerp(2.0, 2.8, k), t, { hand: 4, seed: 11 });
  court(ctx, t, { done: true, close: 0.15 + 0.15 * Math.sin(t * 4) });
  pulse(ctx, t, K.cushion + 0.2, 0.3);
}, {});
// 8. And nobody knows whose aunty she is. — the guests turn and look up at her; then your face
shot('nobody', K.nobody, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.nobody - 0.2) / 0.8));
  L4.cam(ctx, 540, lerp(780, 740, clamp(lt / 2.4)), lerp(1.4, 1.5, clamp(lt / 2.4)), t, { hand: 4, seed: 12, rot: 0.03 });
  court(ctx, t, { done: true, look: lerp(0.5, 0, k), up: k, smile: k < 0.5, tilt: 0.1 * k });
}, {});
shot('whose', K.whose, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.05, 1.12, clamp(lt / 1.8)), t, { hand: 4, seed: 13 });
  Wd8.myFace(ctx, t, { fear: 0.5, look: -0.5, rim: '#ffd080', light: 1, bg0: '#c2186b', bg1: '#3a0a20', blink: (t - K.whose) % 1.7 > 1.56,
    behind: (x) => { for (let i = 0; i < 30; i++) D.glow(x, D.hash(i * 3.1) * 1300 - 110, D.hash(i * 5.7) * 800 + 100, 30 + D.hash(i) * 40, 'rgba(255,220,150,A)', 0.4); } });
}, {});
// 9. Every mehndi artist does it. You hide the groom's name. — you draw her palm; then the name goes into the pattern
shot('every', K.every, (ctx, t, lt) => {
  const k = clamp((t - K.every) / (K.hide - K.every));
  L4.cam(ctx, 540, 1000, lerp(1.0, 1.05, k), t, { hand: 4, seed: 14 });
  ctx.fillStyle = '#8a0f2a'; ctx.fillRect(-300, -300, 1680, 2520);
  M.bigPalm(ctx, t, { her: true, k: lerp(0.1, 0.9, k), cone: coneAt(t) });
}, {});
shot('hide', K.hide, (ctx, t, lt) => {
  const k = clamp((t - K.hide - 0.2) / 1.4);
  L4.cam(ctx, 540, lerp(1000, 1140, E.inOut(clamp(lt / 1.2))), lerp(1.0, 1.6, E.inOut(clamp(lt / 1.2))), t, { hand: 4, seed: 15 });
  ctx.fillStyle = '#8a0f2a'; ctx.fillRect(-300, -300, 1680, 2520);
  M.bigPalm(ctx, t, { her: true, k: 1, name: 'Sameer', nameK: k, nameSize: 96, cone: [540 + lerp(-150, 150, k), 1170 + Math.sin(t * 20) * 6] });
}, { capY: () => 1640 });
// 10. The lights go out. — wide; the canopy bulbs and fairy lights die on "out"
shot('out', K.out, (ctx, t, lt) => {
  L4.cam(ctx, 560, 860, lerp(1.15, 1.2, clamp(lt / 2)), t, { hand: 3, seed: 16 });
  court(ctx, t, { diya: t > K.outW + 0.3, eyesGlow: t > K.outW + 0.6 ? 0.5 : 0 });
}, {});
// 11. Your cone keeps drawing by itself. — diya light; the cone moves on its own over her palm, scribbling where the name was
shot('cone', K.cone, (ctx, t, lt) => {
  L4.cam(ctx, 540, 1080, lerp(1.25, 1.35, clamp(lt / 2.6)), t, { hand: 4, seed: 17 });
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, '#0a1620'); bg.addColorStop(1, '#02050a'); ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  M.bigPalm(ctx, t, { her: true, k: 1, lt: 0.28, name: 'Sameer', nameK: 1, nameSize: 96, cone: [540 + Math.sin(t * 6) * 150, 1160 + Math.cos(t * 11) * 30], coneSelf: t > K.self });
  M.diya(ctx, 860, 1560, t, 1);
  pulse(ctx, t, K.self + 0.1, 0.3);
}, { capY: () => 1640 });
// 12. Her fingers close around your wrist.
shot('grip', K.grip, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.wrist + 0.1, 12, 0.35);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.08, clamp(lt / 2.4)), t, { hand: 4, seed: 18, sx, sy });
  M.grip(ctx, t, { k: clamp((t - K.grip - 0.2) / 1.8), cone: true, diya: true, shakeCone: 1, lt: 0.4 });
  pulse(ctx, t, K.wrist + 0.1, 0.35);
}, {});
// 13. The arm pulls you across the courtyard. — POV dragged down the runner in the dark, towards her glowing eyes; then her face
shot('pull', K.pull, (ctx, t, lt) => {
  const k = E.in(clamp(lt / (K.across2 - K.pull + 0.9)));
  const [sx, sy] = shake(t, K.pull, 10, 3, 18);
  L4.cam(ctx, 540, lerp(1500, 560, k), lerp(1.2, 3.2, k), t, { hand: 8, seed: 19, sx, sy, rot: Math.sin(t * 3) * 0.04 });
  court(ctx, t, { diya: false, eyesGlow: 0.8, reach: 1 - k * 0.8 });
}, {});
shot('faceDark', K.across2 + 0.9, (ctx, t, lt) => {
  L4.cam(ctx, 540, 960, lerp(1.1, 1.2, clamp(lt / 1.2)), t, { hand: 5, seed: 20 });
  M.face(ctx, t, { lt: 0.12, grin: 0.6, glow: 0.7 });
}, {});
// 14. The lights come back on. — smash to the bright courtyard, music back
shot('on', K.on, (ctx, t, lt) => {
  L4.cam(ctx, 560, 860, lerp(1.15, 1.2, clamp(lt / 2)), t, { hand: 4, seed: 21 });
  if (t < K.onW) { ctx.fillStyle = '#02050a'; ctx.fillRect(-300, -300, 1680, 2520); return; }
  court(ctx, t, { you: true, end: M.YOUHAND, palm: false, look: 0.3, up: 0.6 });
  flash(ctx, t, K.onW, 0.85, 0.3);
}, {});
// 15. You're sitting beside her at the back. — push in: you, small, on her cushion, her hand holding yours up; everyone smiling at you
shot('beside', K.beside, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 2.6));
  L4.cam(ctx, lerp(620, 670, k), lerp(760, 700, k), lerp(1.7, 2.4, k), t, { hand: 4, seed: 22, rot: 0.03 });
  court(ctx, t, { you: true, end: M.YOUHAND, palm: false, look: 0.3, up: 0.6, done: true });
}, {});
// 16. Her palm says your name. — her palm: the pattern now says "Ravi" (the name on your stall sign)
shot('twist', K.twist, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1050, 1120, E.out(clamp(lt / 2))), lerp(1.1, 1.45, E.out(clamp(lt / 2))), t, { hand: 4, seed: 23 });
  ctx.fillStyle = '#8a0f2a'; ctx.fillRect(-300, -300, 1680, 2520);
  for (let i = 0; i < 30; i++) D.glow(ctx, D.hash(i * 3.1) * 1300 - 110, D.hash(i * 5.7) * 900, 30 + D.hash(i) * 40, 'rgba(255,200,140,A)', 0.35);
  M.bigPalm(ctx, t, { her: true, k: 1, name: 'Ravi', nameK: 1, nameGlow: 1, nameCol: '#5a0a04' });
  flash(ctx, t, K.twist, 0.6, 0.3); pulse(ctx, t, K.twist + 0.1, 0.3);
}, { capY: () => 1700 });
// 17. And she won't let go of your hand. — her long fingers wrapped round your hand, YOUR palm covered in her mehndi now
shot('hold', K.hold, (ctx, t, lt) => {
  L4.cam(ctx, 560, 980, lerp(1.0, 1.1, clamp(lt / 3)), t, { hand: 5, seed: 24 });
  M.grip(ctx, t, { k: 1, lt: 1, yourHenna: true, spread: 1 });
  pulse(ctx, t, K.letgo + 0.1, 0.25);
}, {});
// 18. Which rule would you break? — her face, bright, the smile widening; A/B over it
shot('ask', K.ask, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(900, 880, clamp(lt / 4)), lerp(1.0, 1.12, clamp(lt / 4)), t, { hand: 4, seed: 25, rot: lerp(0, 0.05, clamp(lt / 4)) });
  M.face(ctx, t, { lt: 1, grin: E.inOut(clamp(lt / 3)) });
}, { capY: () => 1400 });
// loop: back to the frame-1 picture so the replay is seamless
shot('loop', K.loop, (ctx, t, lt) => {
  L4.cam(ctx, 560, 880, 1.12, t, { hand: 4 });
  M.courtyard(ctx, t, { light: 1, reach: 0.35 });
}, { captions: false });

function post(ctx, canvas, t, cur) {
  const lt = light(t);
  L4.bloom(ctx, canvas, lt > 0.5 ? 0.3 : 0.22);
  L4.grade(ctx, lt > 0.5 ? '#ff9a3c' : '#3c7aa8', 0.05, ['grip', 'cone', 'faceDark'].includes(cur.name) ? 0.7 : 0.5);
  if (lt > 0.5 && cur.meta.captions !== false) { const cy = (cur.meta.capY && cur.meta.capY(t - cur.start)) || 1530; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, cy - 190, 0, cy + 150); g.addColorStop(0, 'rgba(14,5,6,0)'); g.addColorStop(0.5, 'rgba(14,5,6,0.42)'); g.addColorStop(1, 'rgba(14,5,6,0)'); ctx.fillStyle = g; ctx.fillRect(0, cy - 190, W, 340); ctx.restore(); }
  for (const [t0, dir] of [[K.out, 1], [K.grip, -1], [K.pull, 1], [K.on, 1], [K.twist, -1], [K.ask, 1]]) { const k = 1 - clamp((t - t0) / 0.14); if (t >= t0 && k > 0) L4.whip(ctx, canvas, k, dir); }
}
function overlay(ctx, t, cur) {
  if (t < 1.7) {
    const a = clamp(t / 0.15) * clamp((1.7 - t) / 0.15);
    ctx.save(); ctx.globalAlpha = 0.35 * a; const g = ctx.createLinearGradient(0, 120, 0, 360); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(20,6,4,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 120, W, 240); ctx.restore();
    L4.title(ctx, 'Her arm crossed the courtyard.', 540, 262, 64, '#fbf6ee', a, true);
  }
  if (t >= K.ask && t < K.loop) {
    const a = clamp((t - K.ask - 0.3) / 0.25) * clamp((K.loop - t) / 0.2);
    ctx.save(); ctx.globalAlpha = 0.75 * clamp((t - K.ask) / 0.3) * clamp((K.loop - t) / 0.2); const gb = ctx.createLinearGradient(0, 1300, 0, 1920); gb.addColorStop(0, 'rgba(10,4,4,0)'); gb.addColorStop(0.1, 'rgba(10,4,4,0.85)'); gb.addColorStop(1, 'rgba(10,4,4,0.95)'); ctx.fillStyle = gb; ctx.fillRect(0, 1300, W, 620); ctx.restore();
    L4.title(ctx, 'A · skip her hand', 540, 1590, 66, '#ffb84a', a);
    L4.title(ctx, 'B · hide the name', 540, 1685, 66, '#ff4a3d', a);
    L4.title(ctx, 'Just type A or B', 540, 1790, 40, '#fbf6ee', a * 0.85, true);
  }
}
function cover(ctx, t) {
  ctx.save(); L4.cam(ctx, 560, 900, 1.12, 0, { hand: 0 });
  M.courtyard(ctx, 3, { light: 1 });
  ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  L4.bloom(ctx, ctx.canvas, 0.32); L4.grade(ctx, '#ff9a3c', 0.05, 0.55);
  const g = ctx.createLinearGradient(0, 1300, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.85)'); ctx.fillStyle = g; ctx.fillRect(0, 1300, W, 620);
  L4.title(ctx, 'Her arm crossed', 540, 1530, 112, '#fbf6ee');
  L4.title(ctx, 'the courtyard.', 540, 1655, 112, '#ff4a3d');
  L4.title(ctx, 'NIGHT SHIFT · the mehndi night', 540, 1770, 44, '#ffb84a', 0.95, true);
  L4.grain(ctx, 0.5, 0.06);
}
return { look: 'v4', shots, K, post, overlay, cover, capY: 1530, hudState: () => ({}) };
};
