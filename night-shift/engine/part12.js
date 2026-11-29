// NIGHT SHIFT S2 Ep 4 "The baraat band" (THE GROOM TALLER THAN THE LIGHTS). NO-VOICE episode (owner, 2026-11-28: no
// ElevenLabs spend on payg until the 12-05 renewal): the story is told in one serif sentence at a time (nv_timeline.py),
// over brass-band music + SFX. v5 wedding recipe: a baraat (everyone has been in one), the groom on the white horse wrong
// in outline (a pillar of a body, head far above the light-carriers' lamps), the trap is the baraat's own ritual (notes
// circled over the groom's head and handed to the band), twist "You're the groom now." Bright, warm, colourful opening.
const D = require('./draw');
const X = require('./sets_baraat');
const Wd8 = require('./sets_wedding');
const L4 = require('./look4');
const { W, H, clamp, lerp, inv, E, shake } = D;
const { P, S, GZ } = X;

module.exports = function build(TL) {
const Ln = id => TL.lines[id - 1];
const Wd = (id, k) => Ln(id).words[k].start;
const S0 = id => Ln(id).start - 0.04;
const C2 = id => Ln(id).captions[1].start - 0.04;          // second caption of a line
const END = TL.duration;
const K = {
  tallW: Wd(2, 4), you: S0(3), r1: S0(4), r1act: Wd(4, 3), r2: S0(5), r2act: Wd(5, 4), away: S0(6), dark: S0(7), darkW: Wd(7, 3),
  play: S0(8), kept: C2(8), turn: S0(9), part: S0(10), noFace: C2(10), arm: S0(11), circle: S0(12), offer: S0(13),
  every: S0(14), take: C2(14), on: S0(15), kneel: C2(15), pov: S0(16), groomNow: S0(17), trumpet: S0(18), ask: S0(19), loop: END - 0.72,
};
// light level of the lane: bright, carriers leave (dims), snap dark on "dark", back on at K.on
const light = t => (t < K.away ? 1 : t < K.darkW ? lerp(1, 0.55, inv(K.away, K.darkW, t)) : t < K.on ? 0.1 : 1);
const away = t => (t < K.away ? 0 : t < K.on ? clamp((t - K.away) / (K.darkW - K.away + 0.2)) : 0);
const shots = [];
const shot = (name, start, draw, meta) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.35, col = '255,245,230') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pulse = (ctx, t, t0, a = 0.35, k = 2.2) => { if (t < t0) return; const v = a * Math.exp(-(t - t0) * k); if (v < 0.01) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createRadialGradient(540, 960, 300, 540, 960, 1200); g.addColorStop(0, 'rgba(200,20,30,0)'); g.addColorStop(1, `rgba(200,20,30,${v})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const u = S(GZ), [GX, GY] = P(0, 0, GZ);                   // horse feet on screen; groom seat is 1.6 m up, head ~3.1 m above that
const headY = GY - (1.6 + 3.0) * u, seatY = GY - 1.6 * u;
const proc = (ctx, t, o = {}) => X.procession(ctx, t, { light: light(t), carrierAway: away(t), stringsPush: 0.5 + 0.5 * Math.sin(t * 1.3), ...o });

// 1. HOOK: the bright lane, the whole procession; the groom's pillar of a body rises above every lamp. Head jerks at 0.3 s.
shot('hook', 0, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(690, 670, clamp(lt / 1.7)), lerp(1.28, 1.36, E.out(clamp(lt / 1.7))), t, { hand: 4 });
  const jerk = E.outBack(inv(0.25, 0.55, t)) * 0.22;
  proc(ctx, t, { groom: { tilt: jerk } });
}, {});
shot('closer', 1.7, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(560, 540, clamp(lt / 1.4)), lerp(2.0, 2.15, E.inOut(clamp(lt / 1.4))), t, { hand: 5, seed: 2 });
  proc(ctx, t, { groom: { tilt: 0.22 } });
}, {});
// 2. But the groom sits taller than the lights. — low angle past a light-carrier's lamp up to his head, dutch
shot('scale', S0(2), (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 2.6));
  L4.cam(ctx, lerp(560, 540, k), lerp(760, 600, k), lerp(1.55, 1.45, k), t, { hand: 4, seed: 3, rot: -0.05 });
  proc(ctx, t, { groom: { tilt: 0.22 - 0.12 * k } });
  pulse(ctx, t, K.tallW, 0.25);
}, {});
// 3. You play the trumpet in the band. — POV: your trumpet, the procession soft behind it
shot('you', K.you, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'youBg', 0.1, (x) => { x.translate(540, 960); x.scale(1.5, 1.5); x.translate(-540, -650); proc(x, t, {}); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.06, clamp(lt / 2.4)), t, { hand: 5, seed: 4 });
  X.trumpetPOV(ctx, t, { press: true, blow: 1 });
}, { capY: () => 1700 });
// 4. Rule one: play till he gets down. — the note (1.4 s), then the horse's legs + his dangling legs, the band marching
shot('note1', K.r1, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'nBg', 0.08, (x) => proc(x, t, {}), 1);
  L4.cam(ctx, 540, 950, lerp(1.0, 1.08, E.out(clamp(lt / 1.6))), t, { hand: 5, seed: 5, rot: -0.02 });
  X.note(ctx, t, { l1: K.r1 + 0.2, l2: 999 });
}, {});
shot('r1act', K.r1act, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1020, 980, clamp(lt / 2)), 2.0, t, { hand: 5, seed: 6, rot: 0.03 });
  proc(ctx, t, {});
}, {});
// 5. Rule two: never take money waved over him. — the note's 2nd line, then his garland of notes, close
shot('note2', K.r2, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'nBg2', 0.08, (x) => proc(x, t, {}), 1);
  L4.cam(ctx, 540, 960, lerp(1.08, 1.14, E.out(clamp(lt / 1.6))), t, { hand: 5, seed: 7, rot: -0.02 });
  X.note(ctx, t, { l1: 0, l2: K.r2 + 0.15 });
}, {});
shot('r2act', K.r2act, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(headY + 300, headY + 260, clamp(lt / 2)), lerp(4.0, 4.3, clamp(lt / 2.4)), t, { hand: 4, seed: 8 });
  proc(ctx, t, {});
  pulse(ctx, t, K.r2act + 0.9, 0.22);
}, {});
// 6-7. The light-carriers walk away, one by one. The street goes dark. — wide; lamps leave into the side lanes
shot('away', K.away, (ctx, t, lt) => {
  L4.cam(ctx, 540, 720, lerp(1.25, 1.18, clamp(lt / 4)), t, { hand: 4, seed: 9 });
  proc(ctx, t, { curtain: t < K.darkW ? light(t) : 0, bulbs: t < K.darkW ? light(t) : 0, play: 1 });
}, {});
shot('dark', K.dark, (ctx, t, lt) => {
  const z = lerp(1.5, 1.7, clamp(lt / 1.8));
  L4.cam(ctx, 540, 640, z, t, { hand: 3, seed: 10 });
  proc(ctx, t, { curtain: t < K.darkW ? light(t) : 0, bulbs: t < K.darkW ? light(t) : 0, carrierAway: 1 });
}, {});
// 8. You keep playing. Rule one, kept. — your trumpet in the dark, the pale groom ahead; then your face
shot('play', K.play, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'pBg', 0.1, (x) => { x.translate(540, 960); x.scale(1.5, 1.5); x.translate(-540, -650); proc(x, t, { light: 0.1, curtain: 0, bulbs: 0, carrierAway: 1 }); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.05, clamp(lt / 1.6)), t, { hand: 7, seed: 11 });
  X.trumpetPOV(ctx, t, { light: 0.25, press: true, blow: 1.6 });
}, { capY: () => 1700 });
shot('kept', K.kept, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.05, 1.12, clamp(lt / 1.8)), t, { hand: 4, seed: 12 });
  Wd8.myFace(ctx, t, { fear: 0.65, look: 0.3, rim: '#86b4d8', light: 0.3, bg0: '#0b1a22', bg1: '#03080b', blink: (t - K.kept) % 1.6 > 1.48 });
}, {});
// 9. His sehra turns towards you. — medium close on his head high above the dark lane
shot('turn', K.turn, (ctx, t, lt) => {
  const k = E.inOut(clamp((lt - 0.3) / 1.2));
  L4.cam(ctx, 540, headY - 10, lerp(8.5, 9.2, clamp(lt / 2)), t, { hand: 3, seed: 13 });
  proc(ctx, t, { curtain: 0, bulbs: 0, carrierAway: 1, groom: { turn: lerp(1, 0, k), stringsPush: 1 - k } });
}, {});
// 10. The flowers part. There is no face. — extreme close-up, strands swing apart, a smooth blank face
shot('part', K.part, (ctx, t, lt) => {
  const pt = E.inOut(clamp((t - K.part - 0.3) / 1.3));
  const [sx, sy] = shake(t, K.noFace, 18, 0.4);
  ctx.fillStyle = '#04090c'; ctx.fillRect(0, 0, W, H);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.12, E.inOut(clamp(lt / 3.4))), t, { hand: 3, seed: 14, sx, sy });
  X.sehraClose(ctx, t, { light: 0.35, part: pt });
  pulse(ctx, t, K.noFace, 0.4, 1.6);
}, { capY: () => 1700 });
// 11. A long arm comes down from the horse. — wide low angle, his arm unfolds down toward the camera (you)
shot('arm', K.arm, (ctx, t, lt) => {
  const k = E.inOut(clamp((lt - 0.2) / 1.8));
  L4.cam(ctx, 540, lerp(640, 760, k), lerp(1.55, 1.4, k), t, { hand: 5, seed: 15, rot: 0.04 });
  proc(ctx, t, { curtain: 0, bulbs: 0, carrierAway: 1, groom: { arm: { to: [lerp(0.4 * u, -0.9 * u, k), lerp(-2.6 * u, 1.6 * u, k)] } } });
}, {});
// 12. It circles a note over his head. — low angle on the head, the long hand circles a 100 note round the turban
shot('circle', K.circle, (ctx, t, lt) => {
  const a = (t - K.circle) * 5.2;
  L4.cam(ctx, 540, headY - 10, lerp(5.6, 6.0, clamp(lt / 2.4)), t, { hand: 4, seed: 16, rot: -0.04 });
  proc(ctx, t, { curtain: 0, bulbs: 0, carrierAway: 1, groom: { arm: { note: true, to: [Math.cos(a) * 0.45 * u, -3.0 * u - 0.55 * u + Math.sin(a) * 0.12 * u] } } });
}, {});
// 13. Then it holds the note out to you. — POV: the long hand comes down from the dark with the note
shot('offer', K.offer, (ctx, t, lt) => {
  const k = E.out(clamp(lt / 1.2));
  L4.blurLayer(ctx, 'oBg', 0.1, (x) => { x.translate(540, 960); x.scale(2.6, 2.6); x.translate(-540, -(headY + 250)); proc(x, t, { curtain: 0, bulbs: 0, carrierAway: 1 }); }, 1);
  L4.cam(ctx, 540, 960, 1.0, t, { hand: 5, seed: 17 });
  X.longHand(ctx, lerp(760, 600, k), lerp(-300, 700, k), 0.25, 1.15, t, { note: true, grip: 0.3 });
  pulse(ctx, t, Wd(13, 7), 0.3);
}, {});
// 14. Every band player takes this money. So you take it. — your hand comes up and closes on the note
shot('take', K.every, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.every) / (K.take - K.every + 0.3)));
  const c = clamp((t - K.take - 0.2) / 0.4);
  L4.blurLayer(ctx, 'tBg', 0.1, (x) => { x.translate(540, 960); x.scale(2.6, 2.6); x.translate(-540, -(headY + 250)); proc(x, t, { curtain: 0, bulbs: 0, carrierAway: 1 }); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.1, k), t, { hand: 5, seed: 18 });
  X.longHand(ctx, 600, 700, 0.25, 1.15, t, { note: c < 0.6, grip: 0.3 });
  Wd8.myHand(ctx, lerp(380, 520, k), lerp(1900, 1080, k), 0.2, 1.1, { curl: lerp(0.1, 0.8, c) });
  if (c >= 0.6) X.money(ctx, lerp(380, 520, k) + 40, lerp(1900, 1080, k) - 80, 0.9, 0.5);
}, {});
// 15. The lights come back on. The horse kneels. — smash to the bright lane, carriers back; the horse folds its legs
shot('on', K.on, (ctx, t, lt) => {
  const kn = E.inOut(clamp((t - K.kneel - 0.1) / 1.2));
  L4.cam(ctx, 540, lerp(720, 760, kn), lerp(1.3, 1.45, clamp(lt / 3.4)), t, { hand: 4, seed: 19 });
  proc(ctx, t, { kneel: kn, groom: { tilt: 0.1 } });
  flash(ctx, t, K.on, 0.85, 0.3);
}, {});
// 16. His sehra is on your head now. — POV from the saddle through the hanging strands, the lit lane ahead
shot('pov', K.pov, (ctx, t, lt) => {
  L4.cam(ctx, 540, 700, lerp(1.2, 1.3, clamp(lt / 2.4)), t, { hand: 5, seed: 20 });
  X.procession(ctx, t, { light: 1, horse: false, band: true, tallBand: true, stringsPush: 0.4 });
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const drop = E.out(clamp((t - K.pov) / 0.7));
  for (let i = 0; i < 9; i++) {
    const x = (i < 4 ? 30 + i * 85 : 1050 - (8 - i) * 85) + Math.sin(t * 1.3 + i) * 8, len = lerp(0, 1500 + Math.sin(i * 2.1) * 200, drop);
    for (let b = 0; b < 24; b++) { const y = -40 + b * 66; if (y > len) break; const rose = (b + i) % 5 === 0;
      ctx.fillStyle = rose ? '#c81a30' : (b % 2 ? '#fffaf0' : '#efe8d2'); ctx.beginPath(); ctx.ellipse(x + Math.sin(t * 1.4 + i + b * 0.2) * 3, y, rose ? 30 : 20, rose ? 30 : 27, 0, 0, Math.PI * 2); ctx.fill(); }
  }
  ctx.fillStyle = '#e7b648'; ctx.fillRect(0, -10, W, 60 * drop);
}, { capY: () => 1640 });
// 17. You're the groom now. — wide from the front: YOU on the kneeling horse in the sehra; the lane bright again
shot('groomNow', K.groomNow, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(760, 780, clamp(lt / 2)), lerp(1.65, 1.8, E.out(clamp(lt / 2))), t, { hand: 4, seed: 21 });
  X.procession(ctx, t, { light: 1, groom: { tall: 0.72, selfGlow: 1 }, kneel: 1 });
  flash(ctx, t, K.groomNow, 0.5, 0.3);
  pulse(ctx, t, K.groomNow + 0.1, 0.3);
}, {});
// 18-19. And he plays your trumpet. Which rule would you break? — the faceless pillar in a band uniform, trumpet up
shot('trumpet', K.trumpet, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 5));
  L4.cam(ctx, lerp(470, 480, k), lerp(760, 700, k), lerp(1.35, 1.5, k), t, { hand: 5, seed: 22, rot: lerp(0.05, 0.08, k) });
  X.procession(ctx, t, { light: 1, groom: { tall: 0.72, selfGlow: 1 }, kneel: 1, tallBand: true, meSlot: true });
  pulse(ctx, t, K.trumpet + 0.2, 0.25);
}, { capY: (lt) => (lt + K.trumpet >= K.ask ? 1400 : 1640) });
// loop: back to the frame-1 picture so the replay is seamless
shot('loop', K.loop, (ctx, t, lt) => {
  L4.cam(ctx, 540, 690, 1.28, t, { hand: 4 });
  X.procession(ctx, t, { light: 1, stringsPush: 0.5 + 0.5 * Math.sin(t * 1.3) });
}, { captions: false });

function post(ctx, canvas, t, cur) {
  const lt = light(t);
  L4.bloom(ctx, canvas, lt > 0.5 ? 0.3 : 0.2);
  L4.grade(ctx, lt > 0.5 ? '#ff9a3c' : '#3c7aa8', 0.05, cur.name === 'part' ? 0.7 : 0.5);
  if (lt > 0.5 && cur.meta.captions !== false) { const cy = (cur.meta.capY && cur.meta.capY(t - cur.start)) || 1530; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, cy - 190, 0, cy + 150); g.addColorStop(0, 'rgba(14,5,6,0)'); g.addColorStop(0.5, 'rgba(14,5,6,0.42)'); g.addColorStop(1, 'rgba(14,5,6,0)'); ctx.fillStyle = g; ctx.fillRect(0, cy - 190, W, 340); ctx.restore(); }
  for (const [t0, dir] of [[K.dark, 1], [K.part, -1], [K.on, 1], [K.groomNow, -1], [K.trumpet, 1]]) { const k = 1 - clamp((t - t0) / 0.14); if (t >= t0 && k > 0) L4.whip(ctx, canvas, k, dir); }
}
function overlay(ctx, t, cur) {
  if (t < 1.7) {
    const a = clamp(t / 0.15) * clamp((1.7 - t) / 0.15);
    ctx.save(); ctx.globalAlpha = 0.35 * a; const g = ctx.createLinearGradient(0, 120, 0, 360); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(20,6,4,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 120, W, 240); ctx.restore();
    L4.title(ctx, 'The groom is too tall.', 540, 262, 70, '#fbf6ee', a, true);
  }
  if (t >= K.ask && t < K.loop) {
    const a = clamp((t - K.ask - 0.3) / 0.25) * clamp((K.loop - t) / 0.2);
    ctx.save(); ctx.globalAlpha = 0.75 * clamp((t - K.ask) / 0.3) * clamp((K.loop - t) / 0.2); const gb = ctx.createLinearGradient(0, 1300, 0, 1920); gb.addColorStop(0, 'rgba(10,4,4,0)'); gb.addColorStop(0.1, 'rgba(10,4,4,0.85)'); gb.addColorStop(1, 'rgba(10,4,4,0.95)'); ctx.fillStyle = gb; ctx.fillRect(0, 1300, W, 620); ctx.restore();
    L4.title(ctx, 'A · stop playing', 540, 1590, 66, '#ffb84a', a);
    L4.title(ctx, 'B · take the money', 540, 1685, 66, '#ff4a3d', a);
    L4.title(ctx, 'Just type A or B', 540, 1790, 40, '#fbf6ee', a * 0.85, true);
  }
}
function cover(ctx, t) {
  ctx.save(); L4.cam(ctx, 540, 620, 1.62, 0, { hand: 0 });
  X.procession(ctx, 3, { light: 1, groom: { tilt: 0.18 }, stringsPush: 0.6 });
  ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  L4.bloom(ctx, ctx.canvas, 0.32); L4.grade(ctx, '#ff9a3c', 0.05, 0.55);
  const g = ctx.createLinearGradient(0, 1300, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.85)'); ctx.fillStyle = g; ctx.fillRect(0, 1300, W, 620);
  L4.title(ctx, 'The groom is', 540, 1530, 112, '#fbf6ee');
  L4.title(ctx, 'too tall.', 540, 1655, 132, '#ff4a3d');
  L4.title(ctx, 'NIGHT SHIFT · the baraat', 540, 1770, 44, '#ffb84a', 0.95, true);
  L4.grain(ctx, 0.5, 0.06);
}
return { look: 'v4', shots, K, post, overlay, cover, capY: 1530, hudState: () => ({}) };
};
