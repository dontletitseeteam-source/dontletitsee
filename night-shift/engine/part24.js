// NIGHT SHIFT S3 Ep 8 (SEASON FINALE) "The wedding video" (YOU'RE IN THE NEXT ONE). NO-VOICE build (nv_timeline.py 24): the shell
// still has no network, so a paid voice take can't be downloaded. One serif sentence at a time over a tinny camcorder-audio reception
// band, VCR clunks, tape hiss and the studio's tube light hum.
// v5 recipe: a place everyone has seen (the wedding stage, inside thirty years of wedding videos), its familiar figure made wrong in
// outline (the relative behind the couple, taller than the backdrop: the S2 finale's man, now in every tape since 1996), the place's
// own ritual as the trap (the family watching a wedding video always says "Pause it! Who is that?"), twist <= 5 words about "you"
// ("You're in the next one."). Kept from ANALYTICS 12-09: no stand-alone role line, no note card; the tapes switch on every date word
// at 4-6 s and the two rules ride on action at the edit desk, while he moves on the screen every ~2 s. Bright warm tapes until the
// studio's power goes out at ~34 s.
const D = require('./draw');
const V = require('./sets_video');
const L4 = require('./look4');
const { W, H, clamp, lerp, E, shake } = D;

module.exports = function build(TL) {
const Ln = id => TL.lines[id - 1];
const Wd = (id, k) => Ln(id).words[k].start;
const S0 = id => Ln(id).start - 0.04;
const C2 = id => Ln(id).captions[1].start - 0.04;
const END = TL.duration;
const K = {
  same: C2(1), y96: S0(2), y04: Wd(2, 1), y19: Wd(2, 2), older: C2(2), r1: S0(3), cutW: Wd(3, 2), r1scr: Wd(3, 5) - 0.1, r2: S0(4), r2W: Wd(4, 3),
  every: S0(5), cutA: Wd(5, 4), closer: C2(5), closerW: Wd(5, 10), tonight: S0(6), cousin: C2(6), aunty: S0(7), pauseIt: C2(7),
  fam: S0(8), press: C2(8), pressW: Wd(8, 5), freeze: S0(9), turns: C2(9), turnW: Wd(9, 3), out: S0(10), outW: Wd(10, 3),
  stays: S0(11), walks: C2(11), walkW: Wd(11, 5), hand: S0(12), coverW: Wd(12, 2), back: S0(13), backW: Wd(13, 3),
  onTape: S0(14), behind: C2(14), twist: S0(15), edits: S0(16), editW: Wd(16, 1), chair: C2(16), chairW: Wd(16, 5), ask: S0(17), loop: END - 0.72,
};
K.back1 = K.cutA + 0.55;
K.scr2 = K.pressW + 0.5;
const FREEZE = K.pressW + 0.05;                               // the tape's own time once it is paused
// studio tube light: on, flickers out at "out", dark, back on at "back"
const tube = t => t < K.outW ? 1 : t < K.outW + 0.5 ? (Math.floor((t - K.outW) * 20) % 2 ? 0.1 : 0.85) * (1 - (t - K.outW) / 0.5) : t < K.backW ? 0 : 1;
const crtOn = t => t < K.coverW + 0.35 ? 1 : t < K.backW ? 0.0 : 1;
// his walk towards the lens in the dark (paused tape): jerky steps
const STEPS = [0, 0.42, 0.84, 1.26, 1.68].map(d => K.walkW + d);
const walkC = t => { let c = 3; for (const s of STEPS) c += 0.17 * E.out(clamp((t - s) / 0.12)); return c; };
const sw = (t, t0, d = 0.16) => (t >= t0 && t < t0 + d ? 1 - (t - t0) / d : 0);          // tape-switch static
const shots = [];
const shot = (name, start, draw, meta) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.35, col = '255,246,226') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pulse = (ctx, t, t0, a = 0.35, k = 2.2) => { if (t < t0) return; const v = a * Math.exp(-(t - t0) * k); if (v < 0.01) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createRadialGradient(540, 960, 300, 540, 960, 1200); g.addColorStop(0, 'rgba(200,20,40,0)'); g.addColorStop(1, `rgba(200,20,40,${v})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const FULL = { capY: () => 1560 };
const vm = (year, mode = 'play', noise = () => 0) => ({ ...FULL, vhs: t => ({ year, mode, noise: noise(t) }) });
const studioCam = (ctx, t, z, cy, o = {}) => L4.cam(ctx, 540, cy, z, t, { hand: o.hand ?? 4, seed: o.seed || 0, sx: o.sx, sy: o.sy, rot: o.rot });
const room = (ctx, t, o = {}) => V.studio(ctx, t, { light: tube(t), on: crtOn(t), ...o });
const blurRoom = (ctx, t, key, o = {}) => L4.blurLayer(ctx, key, 0.08, (x) => { x.save(); L4.cam(x, o.cx ?? 540, o.cy ?? 820, o.z ?? 1.25, t, { hand: 0 }); room(x, t, o.room || {}); x.restore(); }, 1);

// 1. HOOK: a 1996 wedding video, the whole family on the stage and behind the couple a man taller than the backdrop. At 0.25 s the
//    tape glitches and he snaps his face to the camera and smiles.
const hookMan = t => { const k = E.outBack(clamp((t - 0.25) / 0.3)); return { c: 0, turn: lerp(0.28, 0, k), grin: 0.35 * k, tilt: lerp(0.12, 0, k) }; };
shot('hook', 0, (ctx, t, lt) => {
  const [sx, sy] = shake(t, 0.25, 8, 0.35);
  L4.cam(ctx, 540, lerp(590, 570, clamp(lt / 1.7)), lerp(1.36, 1.42, E.out(clamp(lt / 1.7))), t, { hand: 4, sx, sy });
  V.tape(ctx, t, { year: 1996, man: hookMan(t) });
}, { ...vm(1996, 'play', t => sw(t, 0.2, 0.14) * 0.8), capY: () => 1430 });
// cut closer: his face over the marigold arch, the smile held too long
shot('closer', 1.7, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(330, 310, clamp(lt / 0.5)), lerp(2.2, 2.35, E.inOut(clamp(lt / 0.5))), t, { hand: 5, seed: 2 });
  V.tape(ctx, t, { year: 1996, man: { c: 0, grin: 0.35 } });
}, { ...vm(1996), capY: () => 1430 });
// The same man behind every couple. — switch to a 2004 tape: another family, the same man, same smile; his head tilts at ~3.3 s
shot('t2004', K.same, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(620, 560, E.inOut(clamp(lt / 2.2))), lerp(1.3, 1.5, E.inOut(clamp(lt / 2.2))), t, { hand: 4, seed: 3 });
  V.tape(ctx, t, { year: 2004, man: { c: 0, grin: 0.3, tilt: 0.16 * E.outBack(clamp((t - K.same - 1.1) / 0.3)) } });
}, vm(2004, 'play', t => sw(t, K.same) * 0.9));
// 2. 1996. 2004. 2019. — a tape per date word, each with its stamp
for (const [nm, t0, yr, cx] of [['y96', K.y96, 1996, 520], ['y04', K.y04, 2004, 560], ['y19', K.y19, 2019, 540]]) {
  shot(nm, t0, (ctx, t, lt) => {
    L4.cam(ctx, cx, 560, lerp(1.32, 1.4, clamp(lt / 0.4)), t, { hand: 3, seed: 4 });
    V.tape(ctx, t, { year: yr, man: { c: 0, grin: 0.35, tilt: yr === 2019 ? -0.06 : 0.04 } });
  }, vm(yr, 'play', t => sw(t, t0, 0.12) * 0.9));
}
// He never gets older. — three tapes stacked, his face in each: the same face; all three heads turn to the lens together at ~7.1 s
shot('older', K.older, (ctx, t, lt) => {
  const turn = E.outBack(clamp((t - K.older - 0.75) / 0.3));
  [1996, 2004, 2019].forEach((yr, i) => {
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.beginPath(); ctx.rect(0, i * 640, W, 634); ctx.clip();
    ctx.translate(540, i * 640 + 300); ctx.scale(2.7, 2.7); ctx.translate(-540 + (i - 1) * 6, -215);
    V.tape(ctx, t, { year: yr, man: { c: 0, grin: lerp(0.3, 0.55, turn), turn: lerp(0.3, 0, turn), look: 0 } });
    ctx.setTransform(1, 0, 0, 1, 0, 0); V.vhs(ctx, t, 0, i * 640, W, 634, { year: yr, mode: 'none', dateY: 200, seed: i * 0.3 });
    ctx.restore();
  });
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#060404'; ctx.fillRect(0, 634, W, 6); ctx.fillRect(0, 1274, W, 6); ctx.restore();
}, { capY: () => 1790 });
// 3. Rule one: cut him out of every tape. — the edit controller: your finger hits CUT
shot('r1', K.r1, (ctx, t, lt) => {
  L4.cam(ctx, 540, 1000, lerp(1.0, 1.06, clamp(lt / 1.2)), t, { hand: 4, seed: 5, rot: -0.02 });
  const p = clamp((t - K.cutW + 0.2) / 0.18) * (1 - clamp((t - K.cutW - 0.45) / 0.2));
  V.controls(ctx, t, { key: 'cut', press: p });
}, { capY: () => 1560 });
// over your shoulder: on the CRT he blinks out of the 2019 tape with a glitch
shot('r1scr', K.r1scr, (ctx, t, lt) => {
  studioCam(ctx, t, lerp(1.2, 1.28, clamp(lt / 1.5)), 800, { seed: 6 });
  const gone = t > K.r1scr + 0.25;
  room(ctx, t, { chair: 'you', seat: { look: -0.1 }, screen: V.onScreen({ tape: { year: 2019, man: gone ? null : { c: 0, grin: 0.35 } }, noise: sw(t, K.r1scr + 0.2, 0.2) }) });
}, { capY: () => 1700 });
// 4. Rule two: never pause on his face. — the CRT close, fast-forwarding: tape after tape, his face sweeps past, grinning wider, eyes following you
shot('r2', K.r2, (ctx, t, lt) => {
  studioCam(ctx, t, lerp(1.85, 1.95, clamp(lt / 2.4)), 730, { seed: 7, hand: 3 });
  const yrs = [1996, 2004, 2011, 2019], yr = yrs[Math.floor((t - K.r2) / 0.32) % 4], k = clamp(lt / 2.4);
  room(ctx, t, { chair: false, screen: V.onScreen({ cx: 540 + Math.sin(t * 9) * 30, cy: 330, ww: 620, tape: { year: yr, man: { c: 0, grin: lerp(0.3, 0.9, k), look: Math.sin(t * 5) * (1 - k) } }, mode: 'ff' }) });
  pulse(ctx, t, K.r2W, 0.25);
}, { capY: () => 1640 });
// 5. But every time you cut him, — CUT again
shot('every', K.every, (ctx, t, lt) => {
  L4.cam(ctx, 520, 1010, lerp(1.04, 1.1, clamp(lt / 0.9)), t, { hand: 4, seed: 8, rot: 0.02 });
  const p = clamp((t - K.cutA + 0.2) / 0.15) * (1 - clamp((t - K.cutA - 0.35) / 0.15));
  V.controls(ctx, t, { key: 'cut', press: p });
}, { capY: () => 1560 });
// ...he is back in the next tape: at the FRONT of the stage now, in front of the couple
shot('back1', K.back1, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(600, 560, E.inOut(clamp(lt / 1.4))), lerp(1.3, 1.45, E.inOut(clamp(lt / 1.4))), t, { hand: 4, seed: 9 });
  V.tape(ctx, t, { year: 2011, man: { c: 1, grin: 0.45, look: 0 } });
}, vm(2011, 'play', t => sw(t, K.back1) * 0.9));
// he stands a little closer. — cut, and he is in the aisle, his long neck bent so his face hangs towards the lens
shot('closerA', K.closer, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.closerW, 10, 0.4);
  L4.cam(ctx, 540, lerp(560, 470, E.inOut(clamp(lt / 1.9))), lerp(1.36, 1.7, E.inOut(clamp(lt / 1.9))), t, { hand: 4, seed: 10, sx, sy });
  V.tape(ctx, t, { year: 2019, man: { c: 2, grin: lerp(0.5, 0.8, clamp((t - K.closerW) / 0.4)), look: 0 } });
  pulse(ctx, t, K.closerW + 0.05, 0.3);
}, vm(2019, 'play', t => sw(t, K.closer) * 0.9));
// 6. Tonight's tape: — the cassette, "Riya weds Karan", into the VCR
shot('tonight', K.tonight, (ctx, t, lt) => {
  L4.cam(ctx, 540, 980, lerp(1.0, 1.05, clamp(lt / 1.6)), t, { hand: 4, seed: 11 });
  V.cassette(ctx, t, clamp((t - K.tonight - 0.25) / 1.2));
}, { capY: () => 1520 });
// your cousin's wedding. — the 2026 tape: bright marigold stage, the couple, and HIM nearest the camera, his back to us, face bent
//   towards the bride
const tonightMan = (o = {}) => ({ c: 3, at: { x: 740, head: { x: 690, y: 450, r: 1.2 } }, side: -1, turn: 1, ...o });
shot('cousin', K.cousin, (ctx, t, lt) => {
  L4.cam(ctx, 560, lerp(600, 570, clamp(lt / 1.7)), lerp(1.34, 1.42, clamp(lt / 1.7)), t, { hand: 4, seed: 12 });
  V.tape(ctx, t, { year: 2026, man: tonightMan(), famLook: 0.3 });
}, vm(2026, 'play', t => sw(t, K.cousin) * 0.8));
// 7. Your aunty points: "Pause it! Who is that?" — in the doorway behind you, pointing at the screen
shot('aunty', K.aunty, (ctx, t, lt) => {
  L4.cam(ctx, 540, 960, lerp(1.0, 1.06, E.inOut(clamp(lt / 3.4))), t, { hand: 5, seed: 13, sx: Math.sin(t * 9) * 4 * clamp((t - K.pauseIt) / 0.2) });
  V.aunty(ctx, t, { shout: clamp((t - K.pauseIt) / 0.25), behind: (x) => blurRoom(x, t, 'p24aBg', { cx: 300, cy: 900, z: 1.3, room: { screen: V.onScreen({ tape: { year: 2026, man: tonightMan() } }) } }) });
}, { capY: () => 1700 });
// 8. Every family does it. — your face: a breath, a glance at the screen
shot('fam', K.fam, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.04, 1.12, clamp(lt / 1.8)), t, { hand: 4, seed: 14 });
  V.face(ctx, t, { fear: 0.3, look: lt < 0.9 ? 0.4 : -0.7, rim: '#ffe0b0', blink: (t - K.fam) % 1.6 > 1.48, behind: (x) => blurRoom(x, t, 'p24fBg', { cx: 700, cy: 800, z: 1.4, room: { screen: V.onScreen({ tape: { year: 2026, man: tonightMan() } }) } }) });
}, { capY: () => 1640 });
// You pause on his face. — your thumb on PAUSE
shot('press', K.press, (ctx, t, lt) => {
  L4.cam(ctx, 600, 1010, lerp(1.08, 1.14, clamp(lt / 0.9)), t, { hand: 4, seed: 15, rot: -0.02 });
  V.controls(ctx, t, { key: 'pause', press: clamp((t - K.pressW + 0.15) / 0.15) });
}, { capY: () => 1560 });
// ...the CRT: PAUSE. The picture shivers; the screen pushes in on the back of his head
shot('scr2', K.scr2, (ctx, t, lt) => {
  studioCam(ctx, t, lerp(1.6, 1.95, E.inOut(clamp(lt / 1.1))), 730, { seed: 16, hand: 3 });
  room(ctx, t, { chair: false, screen: V.onScreen({ cx: lerp(560, 660, clamp(lt / 1.1)), cy: lerp(560, 480, clamp(lt / 1.1)), ww: lerp(1080, 760, E.inOut(clamp(lt / 1.1))), tape: { year: 2026, freeze: FREEZE, man: tonightMan() }, mode: 'pause' }) });
}, { capY: () => 1640 });
// 9. Everyone freezes. — the paused tape full screen: the family stopped mid-blink, the tracking band shivering
shot('freeze', K.freeze, (ctx, t, lt) => {
  L4.cam(ctx, lerp(560, 640, E.inOut(clamp(lt / 1.6))), lerp(580, 520, E.inOut(clamp(lt / 1.6))), lerp(1.36, 1.6, E.inOut(clamp(lt / 1.6))), t, { hand: 2, seed: 17 });
  V.tape(ctx, t, { year: 2026, freeze: FREEZE, man: tonightMan(), famLook: 0.3 });
}, vm(2026, 'pause'));
// He turns to the camera. — closer: on the paused tape his head turns round on its long neck, eyes on you, the grin opening
const turnK = t => E.inOut(clamp((t - K.turnW) / 0.5));
const grinK = t => clamp((t - K.turnW - 0.35) / 0.5);
shot('turns', K.turns, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.turnW + 0.45, 14, 0.5);
  L4.cam(ctx, 690, 470, lerp(2.0, 2.2, clamp(lt / 2)), t, { hand: 3, seed: 18, sx, sy });
  V.tape(ctx, t, { year: 2026, freeze: FREEZE, man: tonightMan({ turn: 1 - turnK(t), grin: grinK(t), wide: grinK(t) }), famLook: 0.3 });
  pulse(ctx, t, K.turnW + 0.45, 0.4);
}, vm(2026, 'pause', t => sw(t, K.turnW + 0.4, 0.2) * 0.5));
// 10. The power goes out. — the studio: you in the chair, his grin on the CRT; the tube flickers and dies; the screen stays lit
const grinMan = (o = {}) => tonightMan({ turn: 0, grin: 1, wide: 1, ...o });
shot('out', K.out, (ctx, t, lt) => {
  studioCam(ctx, t, lerp(1.0, 1.04, clamp(lt / 1.8)), 900, { seed: 19 });
  room(ctx, t, { chair: 'you', seat: { look: 0 }, glowCol: '#ffcf9a', screen: V.onScreen({ tape: { year: 2026, freeze: FREEZE, man: grinMan() }, mode: 'pause' }) });
}, { capY: () => 1700 });
// 11. The screen stays on. — dark room, slow push towards the glowing CRT
shot('stays', K.stays, (ctx, t, lt) => {
  studioCam(ctx, t, lerp(1.1, 1.5, E.inOut(clamp(lt / 1.8))), lerp(880, 760, E.inOut(clamp(lt / 1.8))), { seed: 20, hand: 5 });
  room(ctx, t, { chair: 'you', glowCol: '#ffcf9a', screen: V.onScreen({ tape: { year: 2026, freeze: FREEZE, man: grinMan() }, mode: 'pause' }) });
}, { capY: () => 1700 });
// He walks toward the lens. — the CRT close: still paused, but he steps forward, frame by frame, his face growing
shot('walks', K.walks, (ctx, t, lt) => {
  const st = STEPS.reduce((a, s) => (t >= s ? s : a), -9), [sx, sy] = shake(t, st, 8, 0.2);
  studioCam(ctx, t, lerp(1.9, 2.0, clamp(lt / 2)), 728, { seed: 21, hand: 3, sx, sy });
  const c = walkC(t);
  room(ctx, t, { chair: false, glowCol: '#ffcf9a', screen: V.onScreen({ cx: 600, cy: 520, ww: 1000, tape: { year: 2026, freeze: FREEZE, man: grinMan({ c, side: -1, at: c > 3.4 ? {} : { x: lerp(740, 560, (c - 3) / 0.4), head: { x: lerp(690, 560, (c - 3) / 0.4), y: 450, r: 1.2 } } }) }, mode: 'pause' }) });
}, { capY: () => 1700 });
// 12. His hand covers the lens. — the long grey palm rises and blacks the picture out
shot('hand', K.hand, (ctx, t, lt) => {
  studioCam(ctx, t, 2.0, 728, { seed: 22, hand: 3 });
  room(ctx, t, { chair: false, glowCol: '#ffcf9a', screen: V.onScreen({ cx: 600, cy: 520, ww: 1000, palm: clamp((t - K.hand - 0.1) / (K.coverW - K.hand + 0.25)), tape: { year: 2026, freeze: FREEZE, man: grinMan({ c: walkC(99), side: -1 }) }, mode: 'pause' }) });
  pulse(ctx, t, K.coverW + 0.2, 0.45);
}, { capY: () => 1700 });
// 13. The power comes back. — black, then the tube light snaps on: your chair is empty, still turning; the CRT plays
shot('back', K.back, (ctx, t, lt) => {
  studioCam(ctx, t, 1.0, 900, { seed: 23 });
  room(ctx, t, { chair: 'empty', spin: Math.max(0, (t - K.backW)) * 1.6 + 0.4, screen: V.onScreen({ tape: { year: 2026, man: { c: 0, you: true, eyes: 1 } } }) });
  flash(ctx, t, K.backW, 0.8, 0.35);
}, { capY: () => 1700 });
// 14. On the tape, — push in to the CRT over the empty chair
shot('onTape', K.onTape, (ctx, t, lt) => {
  studioCam(ctx, t, lerp(1.1, 1.9, E.inOut(clamp(lt / 1.6))), lerp(860, 730, E.inOut(clamp(lt / 1.6))), { seed: 24 });
  room(ctx, t, { chair: 'empty', spin: (t - K.backW) * 1.6 + 0.4, screen: V.onScreen({ tape: { year: 2026, man: { c: 0, you: true } } }) });
}, { capY: () => 1700 });
// you're behind the couple. — the tape full screen: YOU, too tall, your hands on the couple's shoulders, eyes wide
shot('behind', K.behind, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(560, 330, E.inOut(clamp(lt / 1.7))), lerp(1.4, 2.1, E.inOut(clamp(lt / 1.7))), t, { hand: 4, seed: 25 });
  V.tape(ctx, t, { year: 2026, man: { c: 0, you: true, mouth: 0.6 + 0.4 * Math.sin(t * 7) ** 2 } });
}, vm(2026, 'play', t => sw(t, K.behind) * 0.6));
// 15. You're in the next one. (TWIST) — the tape jumps to a wedding that hasn't happened yet: FEB 14 2027. You again, behind a new couple
shot('twist', K.twist, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.twist + 0.15, 12, 0.4);
  L4.cam(ctx, 540, lerp(600, 520, clamp(lt / 2)), lerp(1.3, 1.5, clamp(lt / 2)), t, { hand: 3, seed: 26, sx, sy });
  V.tape(ctx, t, { year: 2027, man: { c: 0, you: true, mouth: 0.8 } });
  flash(ctx, t, K.twist + 0.15, 0.5, 0.3); pulse(ctx, t, K.twist + 0.2, 0.3);
}, vm(2027, 'play', t => sw(t, K.twist, 0.2) * 0.9));
// 16. He edits the tapes — the controller: a long grey finger presses CUT
shot('edits', K.edits, (ctx, t, lt) => {
  L4.cam(ctx, 540, 1000, lerp(1.0, 1.06, clamp(lt / 1.8)), t, { hand: 4, seed: 27, rot: 0.02 });
  V.controls(ctx, t, { key: 'cut', hand: 'him', press: clamp((t - K.editW + 0.1) / 0.15) * (1 - clamp((t - K.editW - 0.5) / 0.15)) });
}, { capY: () => 1560 });
// in your chair. — the studio: your chair, your khaki shirt, his long neck rising out of the collar; his head turns round and grins
shot('chair', K.chair, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.chairW + 0.2) / 0.5)), [sx, sy] = shake(t, K.chairW + 0.3, 10, 0.4);
  studioCam(ctx, t, lerp(1.02, 1.08, clamp(lt / 1.6)), 900, { seed: 28, sx, sy });
  room(ctx, t, { chair: 'him', seat: { headX: 20, headY: 470, hr: 150, turn: 1 - k, grin: clamp((t - K.chairW) / 0.4), wide: k }, screen: V.onScreen({ tape: { year: 2027, man: { c: 0, you: true } } }) });
  pulse(ctx, t, K.chairW + 0.3, 0.3);
}, { capY: () => 1700 });
// 17. Which rule would you break? — the 2027 tape, you behind the couple; A/B
shot('ask', K.ask, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(520, 560, clamp(lt / 3)), lerp(1.5, 1.4, clamp(lt / 3)), t, { hand: 3, seed: 29 });
  V.tape(ctx, t, { year: 2027, man: { c: 0, you: true, mouth: 0.8 } });
}, { ...vm(2027), capY: () => 1420 });
// loop: back to the frame-1 picture
shot('loop', K.loop, (ctx, t, lt) => {
  L4.cam(ctx, 540, 590, 1.36, t, { hand: 4 });
  V.tape(ctx, t, { year: 1996, man: hookMan(0.05) });
}, { ...vm(1996), captions: false });

const DARKS = ['stays', 'walks', 'hand'];
function post(ctx, canvas, t, cur, lt) {
  const dkk = DARKS.includes(cur.name) || (cur.name === 'out' && t > K.outW + 0.3) || (cur.name === 'back' && t < K.backW);
  if (cur.name === 'back' && t < K.backW) { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#020304'; ctx.fillRect(0, 0, W, H); ctx.restore(); }
  if (cur.name === 'hand' && t > K.coverW + 0.6) { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(2,3,4,${clamp((t - K.coverW - 0.6) / 0.3)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); }
  L4.bloom(ctx, canvas, dkk ? 0.25 : 0.3);
  const m = cur.meta || {};
  if (m.vhs) { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = 0.12; ctx.drawImage(canvas, 7, 0); ctx.restore(); }
  L4.grade(ctx, dkk ? '#2a4a6a' : '#ffb070', 0.05, dkk ? 0.7 : 0.36);
  if (m.vhs) { const v = m.vhs(t); ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); V.vhs(ctx, t, 0, 0, W, H, { year: v.year, mode: v.mode, noise: v.noise, dateY: 70, labY: 140 }); ctx.restore(); }
  if (m.captions !== false) { const cy = (m.capY && m.capY(t - cur.start)) || 1530; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, cy - 190, 0, cy + 150); g.addColorStop(0, 'rgba(24,8,10,0)'); g.addColorStop(0.5, `rgba(24,8,10,${dkk ? 0.35 : m.vhs ? 0.8 : 0.62})`); g.addColorStop(1, 'rgba(24,8,10,0)'); ctx.fillStyle = g; ctx.fillRect(0, cy - 190, W, 340); ctx.restore(); }
  for (const [t0, dir] of [[K.r1, 1], [K.r1scr, -1], [K.r2, 1], [K.every, -1], [K.tonight, 1], [K.aunty, -1], [K.fam, 1], [K.press, -1], [K.scr2, 1], [K.freeze, -1], [K.out, 1], [K.walks, -1], [K.onTape, 1], [K.edits, -1], [K.chair, 1], [K.ask, -1]]) { const k = 1 - clamp((t - t0) / 0.14); if (t >= t0 && k > 0) L4.whip(ctx, canvas, k, dir); }
}
function overlay(ctx, t, cur) {
  if (t < 1.7) {
    const a = clamp(t / 0.15) * clamp((1.7 - t) / 0.15);
    ctx.save(); ctx.globalAlpha = 0.4 * a; const g = ctx.createLinearGradient(0, 1560, 0, 1800); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(40,6,12,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 1560, W, 240); ctx.restore();
    L4.title(ctx, "He's in every wedding video.", 540, 1700, 64, '#fbf6ee', a, true);
  }
  if (t >= K.ask && t < K.loop) {
    const a = clamp((t - K.ask - 0.3) / 0.25) * clamp((K.loop - t) / 0.2);
    ctx.save(); ctx.globalAlpha = 0.75 * clamp((t - K.ask) / 0.3) * clamp((K.loop - t) / 0.2); const gb = ctx.createLinearGradient(0, 1300, 0, 1920); gb.addColorStop(0, 'rgba(20,4,8,0)'); gb.addColorStop(0.1, 'rgba(20,4,8,0.85)'); gb.addColorStop(1, 'rgba(20,4,8,0.95)'); ctx.fillStyle = gb; ctx.fillRect(0, 1300, W, 620); ctx.restore();
    L4.title(ctx, 'A · cut him out', 540, 1570, 64, '#ffb84a', a);
    L4.title(ctx, 'B · pause on his face', 540, 1665, 64, '#ff4a3d', a);
    L4.title(ctx, 'Just type A or B', 540, 1760, 40, '#fbf6ee', a * 0.85, true);
  }
}
function cover(ctx, t) {
  ctx.save(); L4.cam(ctx, 540, 540, 1.42, 0, { hand: 0 });
  V.tape(ctx, 0.6, { year: 1996, man: { c: 0, grin: 0.45 } });
  ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  L4.bloom(ctx, ctx.canvas, 0.3); L4.grade(ctx, '#ffb070', 0.05, 0.4);
  V.vhs(ctx, 0.6, 0, 0, W, H, { year: 1996, mode: 'play', dateY: 640, labY: 140 });
  const g = ctx.createLinearGradient(0, 1300, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.88)'); ctx.fillStyle = g; ctx.fillRect(0, 1300, W, 620);
  L4.title(ctx, "He's in every", 540, 1530, 110, '#fbf6ee');
  L4.title(ctx, 'wedding video.', 540, 1650, 110, '#ff4a3d');
  L4.title(ctx, 'NIGHT SHIFT · the wedding video', 540, 1770, 44, '#ffb84a', 0.95, true);
  L4.grain(ctx, 0.5, 0.06);
}
return { look: 'v4', shots, K, post, overlay, cover, capY: 1530, hudState: () => ({}) };
};
