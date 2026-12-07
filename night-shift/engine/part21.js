// NIGHT SHIFT S3 Ep 5 "The milni hug" (NOW YOU'RE HIS FAMILY). VOICED (eleven_v4, Jack). v5 recipe: a place everyone has stood at
// (the venue entrance where the two families meet for the milni), its most familiar figure made wrong in outline (the groom's
// uncle in a saffron safa whose arms are far too long: they hang to the floor and drag behind him along the carpet), the
// place's own ritual as the trap (an aunty's "hug the announcer!" — every announcer opens their arms), twist <= 5 words about
// "you" ("Now you're his family."). ANALYTICS 12-07: ONE whole wrong body, big and centred, from frame 1; his arms swing wide
// open for a hug at 0.1-0.5 s so the outline reads at thumbnail size. Bright pink + marigold gate held until ~38 s.
const D = require('./draw');
const M = require('./sets_milni');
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
  fam: Wd(1, 3) - 0.04, pair: Wd(1, 5) - 0.04, but: Wd(1, 10) - 0.04, drag: Wd(1, 14) - 0.04, dragW: Wd(1, 14),
  you: S0(2), note1: S0(3), r1act: Wd(3, 2) - 0.04, note2: S0(4), r2act: Wd(4, 2) - 0.04, hugW: Wd(4, 5),
  pairs: S0(5), call: Wd(5, 3) - 0.04, kept: Wd(5, 7) - 0.04, smaller: S0(6), smallW: Wd(6, 7), hugs6: Wd(6, 4),
  twice: S0(7), twiceW: Wd(7, 5), nobody: S0(8), whose: C2(8), list: S0(9), left: Wd(9, 4) - 0.04, leftW: Wd(9, 8),
  aunty: S0(10), shoutW: Wd(10, 3), every: S0(11), open: Wd(11, 4) - 0.04, openW: Wd(11, 5), broken: Wd(11, 8) - 0.04, brokenW: Wd(11, 10),
  out: S0(12), outW: Wd(12, 3), dark: S0(13), aroundW: Wd(13, 6), onceW: Wd(13, 8), then: S0(14), twice2W: Wd(14, 1),
  back: S0(15), backW: Wd(15, 3), clap: S0(16), garl: C2(16), garlW: Wd(16, 6), fam17: S0(17), famW: Wd(17, 3),
  arms: S0(18), touchW: Wd(18, 3), groundW: Wd(18, 5), ask: S0(19), loop: END - 0.72,
};
const dark = t => t >= K.outW + 0.3 && t < K.backW;
const shots = [];
const shot = (name, start, draw, meta) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.35, col = '255,244,230') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pulse = (ctx, t, t0, a = 0.35, k = 2.2) => { if (t < t0) return; const v = a * Math.exp(-(t - t0) * k); if (v < 0.01) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createRadialGradient(540, 960, 300, 540, 960, 1200); g.addColorStop(0, 'rgba(200,20,60,0)'); g.addColorStop(1, `rgba(200,20,60,${v})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pinkBg = (x) => { for (let i = 0; i < 26; i++) D.glow(x, D.hash(i * 3.1) * 1300 - 110, D.hash(i * 5.7) * 900 + 60, 34 + D.hash(i) * 40, 'rgba(255,214,170,A)', 0.5); };
// frame 1: his arms swing up off the floor and open wide for a hug within half a second
const hookOpen = t => E.outBack(clamp((t - 0.1) / 0.4)) * (1 - 0.35 * E.inOut(clamp((t - 1.0) / 0.8)));
const HIM = (o = {}) => ({ x: 540, y: 1300, h: 900, grin: 0.6, ...o });

// 1. HOOK: the bright floral gate; the uncle in the middle of the carpet, his arms lift off the floor and spread wide
shot('hook', 0, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1000, 970, clamp(lt / 1.8)), lerp(1.0, 1.05, E.out(clamp(lt / 1.8))), t, { hand: 4 });
  M.hall(ctx, t, { him: HIM({ open: hookOpen(t) }) });
}, {});
// The two families hug, — sideways dolly along the rows, pairs embracing
shot('fam', K.fam, (ctx, t, lt) => {
  L4.cam(ctx, lerp(380, 700, E.inOut(clamp(lt / 1.4))), 1150, 1.35, t, { hand: 5, seed: 2 });
  M.venue(ctx, t, 1, {}); M.families(ctx, t, 1, { pairs: true });
}, {});
// one pair at a time. — close two-shot: two uncles hug, garlands swing
shot('pair', K.pair, (ctx, t, lt) => {
  const k = Math.sin(clamp(lt / 1.4) * Math.PI);
  L4.cam(ctx, 540, 1000, lerp(2.2, 2.35, clamp(lt / 1.6)), t, { hand: 4, seed: 3 });
  M.venue(ctx, t, 1, {});
  M.relative(ctx, 470 + 30 * k, 1260, 380, t, 1, { lean: 0.15 * k });
  M.relative(ctx, 610 - 30 * k, 1260, 400, t, 2, { lean: -0.15 * k });
}, { capY: () => 1640 });
// But one uncle's arms — push in on him, arms hanging to the floor
shot('but', K.but, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.3));
  L4.cam(ctx, 540, lerp(1050, 900, k), lerp(1.0, 1.25, k), t, { hand: 4, seed: 4 });
  M.hall(ctx, t, { him: HIM({ open: 0, grin: 0.7 }) });
}, {});
// drag along the ground. — low along the carpet: his hands crawl towards camera pushing the petals
shot('drag', K.drag, (ctx, t, lt) => {
  const k = clamp((t - K.drag) / 1.6);
  const [sx, sy] = shake(t, K.dragW + 0.1, 8, 0.3);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.08, k), t, { hand: 4, seed: 5, sx, sy });
  M.dragLow(ctx, t, { k });
  pulse(ctx, t, K.dragW + 0.2, 0.25);
}, { capY: () => 1420 });
// 2. You hold the mic. — your face, mic rising into frame
shot('you', K.you, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.0, 1.06, clamp(lt / 1.4)), t, { hand: 4, seed: 6 });
  Wd8.myFace(ctx, t, { fear: 0.05, look: 0.3, rim: '#ffd0e0', light: 1, bg0: '#ffb0d0', bg1: '#d0307a', behind: pinkBg });
  M.mic(ctx, 1, E.out(clamp(lt / 0.5)));
}, { capY: () => 1640 });
// 3. Rule one. — the priest's card; Every relative gets a hug. — a pair embracing, wide
shot('note1', K.note1, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'mlN1', 0.08, (x) => { L4.cam(x, 540, 1100, 1.3, t, { hand: 0 }); M.hall(x, t, { him: HIM() }); }, 1);
  L4.cam(ctx, 540, 950, lerp(1.0, 1.08, E.out(clamp(lt / 1.4))), t, { hand: 5, seed: 7, rot: -0.02 });
  M.note(ctx, t, { l1: K.note1 + 0.2, l2: 999 });
}, {});
shot('r1act', K.r1act, (ctx, t, lt) => {
  L4.cam(ctx, lerp(560, 520, clamp(lt / 2)), 1130, 1.3, t, { hand: 4, seed: 8 });
  M.venue(ctx, t, 1, {}); M.families(ctx, t, 1, { pairs: true });
}, {});
// Rule two. Never let him hug you. — card line 2, then him at the gate turning his grin to camera, arms twitching open
shot('note2', K.note2, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'mlN2', 0.08, (x) => { L4.cam(x, 540, 1100, 1.3, t, { hand: 0 }); M.hall(x, t, { him: HIM() }); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.08, 1.14, E.out(clamp(lt / 1.4))), t, { hand: 5, seed: 9, rot: -0.02 });
  M.note(ctx, t, { l1: 0, l2: K.note2 + 0.15 });
}, {});
shot('r2act', K.r2act, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.hugW, 8, 0.3);
  const k = E.inOut(clamp(lt / 1.8));
  L4.cam(ctx, 540, lerp(820, 760, k), lerp(1.6, 1.8, k), t, { hand: 4, seed: 10, sx, sy });
  M.hall(ctx, t, { him: HIM({ open: 0.35 * E.outBack(clamp((t - K.hugW) / 0.4)), grin: 0.9 }) });
  pulse(ctx, t, K.hugW + 0.2, 0.3);
}, { capY: () => 1640 });
// 5. Pair after pair, — the list card, names ticking; you call the names. — wide, pairs hugging; Rule one, kept.
shot('pairs', K.pairs, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'mlP', 0.08, (x) => { L4.cam(x, 540, 1150, 1.3, t, { hand: 0 }); M.venue(x, t, 1, {}); M.families(x, t, 1, { pairs: true }); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.06, clamp(lt / 1.4)), t, { hand: 5, seed: 11, rot: 0.02 });
  M.listCard(ctx, t, { ticks: Math.min(5, Math.floor((t - K.pairs) / 0.32)) });
}, {});
shot('call', K.call, (ctx, t, lt) => {
  L4.cam(ctx, lerp(620, 460, clamp(lt / 1.6)), 1100, 1.15, t, { hand: 5, seed: 12 });
  M.hall(ctx, t, { him: HIM({ open: 0 }), extra: (c) => {} });
  M.families(ctx, t, 1, { pairs: true });
}, {});
shot('kept', K.kept, (ctx, t, lt) => {
  L4.cam(ctx, 540, 1000, lerp(1.04, 0.98, clamp(lt / 1.4)), t, { hand: 5, seed: 13 });
  M.hall(ctx, t, { him: HIM({ open: 0, h: 940, grin: 0.6 }) });
}, {});
// 6. But every uncle he hugs walks away smaller. — locked wide: a relative steps out of his arms, half the size
shot('smaller', K.smaller, (ctx, t, lt) => {
  const hugK = clamp((t - K.smaller) / (K.hugs6 + 0.3 - K.smaller)), out = clamp((t - K.hugs6 - 0.4) / 0.9);
  const sz = lerp(560, 260, E.outBack(clamp((t - K.smallW) / 0.35)));
  const rx = lerp(540, 330, E.inOut(out)), ry = lerp(1330, 1360, out);
  const [sx, sy] = shake(t, K.smallW + 0.1, 9, 0.3);
  L4.cam(ctx, 540, 1040, 0.95, t, { hand: 3, seed: 14, sx, sy });
  M.hall(ctx, t, { him: HIM({ open: out > 0 ? lerp(0.6, 0, out) : 0.6, wrap: out <= 0 ? { x: 540, y: 1120, r: 120, turns: 1.2 * hugK } : null, grin: 0.8 }),
    after: () => M.relative(ctx, rx, ry, sz, t, 3, { lean: Math.sin(t * 8) * 0.03 }) });
  pulse(ctx, t, K.smallW + 0.2, 0.28);
}, {});
// 7. His arms go around them twice now. — close: an uncle wrapped twice, only his safa poking out
shot('twice', K.twice, (ctx, t, lt) => {
  const k = clamp((t - K.twice) / (K.twiceW + 0.4 - K.twice));
  const [sx, sy] = shake(t, K.twiceW, 9, 0.4);
  L4.cam(ctx, 540, lerp(820, 860, k), lerp(1.7, 1.85, k), t, { hand: 4, seed: 15, sx, sy });
  M.hall(ctx, t, { rows: false, him: HIM({ wrap: { x: 540, y: 1080, r: 140, turns: 2 * E.inOut(k) }, grin: 0.95 }),
    after: () => { M.relative(ctx, 540, 1300, 440, t, 5, { garland: true }); M.uncle(ctx, 540, 1300, 900, t, { wrap: { x: 540, y: 1080, r: 140, turns: 2 * E.inOut(k) }, armsOnly: true }); } });
  pulse(ctx, t, K.twiceW + 0.2, 0.25);
}, { capY: () => 1640 });
// 8. And nobody knows — the families turn and look up at him; whose uncle he is. — your face
shot('nobody', K.nobody, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1060, 1000, clamp(lt / 1.4)), lerp(0.98, 1.06, clamp(lt / 1.4)), t, { hand: 4, seed: 16 });
  M.hall(ctx, t, { him: HIM({ h: 960, open: 0, grin: 0.9 }), stare: true });
}, {});
shot('whose', K.whose, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.05, 1.12, clamp(lt / 1.6)), t, { hand: 4, seed: 17 });
  Wd8.myFace(ctx, t, { fear: 0.55, look: -0.5, rim: '#ffd0e0', light: 1, bg0: '#ff9ac0', bg1: '#a01050', blink: (t - K.whose) % 1.7 > 1.56, behind: pinkBg });
  M.mic(ctx, 1, 1);
}, { capY: () => 1640 });
// 9. Then the list ends. — every name ticked, a red "6. ?"; He's the only one left. — wide: everyone back at the sides, him alone
shot('list', K.list, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'mlL', 0.08, (x) => { L4.cam(x, 540, 1150, 1.3, t, { hand: 0 }); M.hall(x, t, { him: HIM() }); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.1, E.out(clamp(lt / 1.6))), t, { hand: 5, seed: 18, rot: 0.02 });
  M.listCard(ctx, t, { ticks: 5, last: K.list + 0.6 });
}, {});
shot('left', K.left, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 2.2));
  L4.cam(ctx, 540, lerp(1000, 960, k), lerp(0.95, 1.1, k), t, { hand: 4, seed: 19 });
  M.hall(ctx, t, { him: HIM({ h: 960, open: 0.5 * E.outBack(clamp((t - K.leftW) / 0.5)), grin: 1 }), stare: true });
}, {});
// 10. An aunty shouts: hug the announcer!
shot('aunty', K.aunty, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.shoutW, 9, 0.5);
  L4.cam(ctx, 540, lerp(1060, 1020, clamp(lt / 2)), lerp(1.0, 1.08, clamp(lt / 2)), t, { hand: 5, seed: 20, sx, sy });
  M.aunty(ctx, t, { shout: K.shoutW - 0.1 });
}, { capY: () => 1760 });
// 11. Every announcer does it. — POV: him ahead, arms opening; You open your arms. — your sleeves swing wide; Rule two, broken.
shot('every', K.every, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 2));
  L4.cam(ctx, 540, lerp(1000, 900, k), lerp(1.05, 1.25, k), t, { hand: 4, seed: 21 });
  M.hall(ctx, t, { rows: false, him: HIM({ h: 1000, open: 0.8 * k, grin: 1 }) });
}, {});
shot('open', K.open, (ctx, t, lt) => {
  const k = clamp((t - K.open) / (K.openW + 0.6 - K.open));
  L4.cam(ctx, 540, 900, 1.25, t, { hand: 4, seed: 22 });
  M.hall(ctx, t, { rows: false, him: HIM({ h: 1000, open: 1, grin: 1 }) });
  M.myArms(ctx, t, k);
}, { capY: () => 1420 });
shot('broken', K.broken, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.broken) / 1.4));
  const [sx, sy] = shake(t, K.brokenW, 9, 0.4);
  L4.cam(ctx, 540, lerp(900, 760, k), lerp(1.25, 1.6, k), t, { hand: 4, seed: 23, sx, sy });
  M.hall(ctx, t, { rows: false, him: HIM({ h: 1000, open: 1, grin: 1 }) });
  M.myArms(ctx, t, 1);
  pulse(ctx, t, K.brokenW, 0.35);
}, { capY: () => 1420 });
// 12. The lights go out. — the bulb strings pop one by one
shot('out', K.out, (ctx, t, lt) => {
  const l = 1 - E.in(clamp((t - K.outW) / 0.35));
  L4.cam(ctx, 540, 1000, 1.0, t, { hand: 3, seed: 24 });
  M.hall(ctx, t, { him: HIM({ h: 1000, open: 1, grin: 1, eyeGlow: 1 - l }), stare: true, light: l, popAt: K.outW - 0.15 });
}, {});
// 13. In the dark, — his face close, eyes glowing; his arms go around you once. — a band of arm sweeps across the frame
shot('dark', K.dark, (ctx, t, lt) => {
  const n = clamp((t - K.aroundW + 0.2) / (K.onceW + 0.3 - K.aroundW + 0.2));
  const [sx, sy] = shake(t, K.onceW, 12, 0.4);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.12, clamp(lt / 3)), t, { hand: 5, seed: 25, sx, sy });
  M.wrapPOV(ctx, t, n);
  pulse(ctx, t, K.onceW, 0.3);
}, { capY: () => 1700 });
// 14. Then twice. — the second band, tighter; hard shake
shot('then', K.then, (ctx, t, lt) => {
  const n = 1 + clamp((t - K.then) / (K.twice2W + 0.25 - K.then));
  const [sx, sy] = shake(t, K.twice2W, 16, 0.5);
  L4.cam(ctx, 540, 960, 1.14, t, { hand: 6, seed: 26, sx, sy });
  M.wrapPOV(ctx, t, n, { faceS: 13 });
  pulse(ctx, t, K.twice2W + 0.1, 0.4);
}, { capY: () => 1700 });
// 15. The lights come back. — flash: the bright gate; you stand where he stood, his arm round you twice
const US = (t, o = {}) => ({ x: 600, y: 1320, h: 760, you: true, garland: true, fear: 0.6, drag: 0, open: 0, ...o });
shot('back', K.back, (ctx, t, lt) => {
  if (t < K.backW) { ctx.fillStyle = M.DARK; ctx.fillRect(-500, -500, 2080, 2920); return; }
  L4.cam(ctx, 540, 1000, lerp(0.95, 1.0, clamp((t - K.backW) / 0.8)), t, { hand: 4, seed: 27 });
  M.hall(ctx, t, { him: HIM({ x: 420, h: 960, wrap: { x: 600, y: 900, r: 105, turns: 2 }, grin: 1 }), clap: true,
    after: () => { M.uncle(ctx, 600, 1320, 760, t, US(t)); M.uncle(ctx, 420, 1300, 960, t, { wrap: { x: 600, y: 900, r: 105, turns: 2 }, armsOnly: true }); } });
  flash(ctx, t, K.backW, 0.85, 0.3);
}, {});
// 16. Everyone is clapping. — the families clap; You're wearing his garland. — your face, his marigold + rupee mala on you
shot('clap', K.clap, (ctx, t, lt) => {
  L4.cam(ctx, lerp(440, 640, E.inOut(clamp(lt / 1.4))), 1150, 1.3, t, { hand: 5, seed: 28 });
  M.venue(ctx, t, 1, {}); M.families(ctx, t, 1, { clap: true, stare: true });
}, {});
shot('garl', K.garl, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.6));
  L4.cam(ctx, 560, lerp(1060, 1000, k), lerp(1.0, 1.08, k), t, { hand: 4, seed: 29 });
  Wd8.myFace(ctx, t, { fear: 0.85, look: 0.4, rim: '#ffd0e0', light: 1, bg0: '#ffb0d0', bg1: '#c01060', garland: true, behind: pinkBg });
  pulse(ctx, t, K.garlW, 0.3);
}, { capY: () => 1640 });
// 17. Now you're his family. (TWIST) — the two of you, close, under the gate: his arm round you twice, his grin, your scared face
shot('fam17', K.fam17, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.fam17) / 1.8));
  const [sx, sy] = shake(t, K.famW, 10, 0.4);
  L4.cam(ctx, 520, lerp(760, 700, k), lerp(1.6, 1.75, k), t, { hand: 4, seed: 30, sx, sy });
  M.hall(ctx, t, { rows: false, him: HIM({ x: 420, h: 960, wrap: { x: 600, y: 900, r: 105, turns: 2 }, grin: 1, tilt: 0.12 }),
    after: () => { M.uncle(ctx, 600, 1320, 760, t, US(t, { fear: 1 })); M.uncle(ctx, 420, 1300, 960, t, { wrap: { x: 600, y: 900, r: 105, turns: 2 }, armsOnly: true }); } });
  flash(ctx, t, K.fam17, 0.45, 0.25); pulse(ctx, t, K.famW, 0.32);
}, { capY: () => 1200 });
// 18. And your arms — low along the carpet: your white sleeves, your hands reaching the floor next to his
shot('arms', K.arms, (ctx, t, lt) => {
  const grow = E.outBack(clamp((t - K.touchW) / 0.6));
  L4.cam(ctx, 540, lerp(1000, 1040, clamp(lt / 2)), 1.0, t, { hand: 4, seed: 31 });
  M.hall(ctx, t, { clap: true, him: HIM({ x: 360, h: 960, open: 0, grin: 1 }),
    extra: () => M.uncle(ctx, 680, 1320, 760, t, US(t, { open: 0, drag: grow, fear: 1, garland: true, armLong: grow })) });
  pulse(ctx, t, K.groundW, 0.3);
}, {});
// 19. Which rule would you break? — hold on the two of you; A/B over the shot
shot('ask', K.ask, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(980, 900, clamp(lt / 3)), lerp(1.0, 1.15, clamp(lt / 3)), t, { hand: 4, seed: 32 });
  M.hall(ctx, t, { him: HIM({ x: 360, h: 960, open: 0, grin: 1 }), clap: true,
    extra: () => M.uncle(ctx, 680, 1320, 760, t, US(t, { drag: 1, fear: 1, armLong: 1 })) });
}, { capY: () => 1420 });
// loop: back to the frame-1 picture
shot('loop', K.loop, (ctx, t, lt) => {
  L4.cam(ctx, 540, 1000, 1.0, t, { hand: 4 });
  M.hall(ctx, t, { him: HIM({ open: 0 }) });
}, { captions: false });

function post(ctx, canvas, t, cur) {
  const dk = dark(t) || ['dark', 'then'].includes(cur.name) || (cur.name === 'back' && t < K.backW);
  L4.bloom(ctx, canvas, dk ? 0.22 : 0.3);
  L4.grade(ctx, dk ? '#3a1a6a' : '#ff9ab0', 0.05, dk ? 0.72 : 0.42);
  if (cur.meta.captions !== false) { const cy = (cur.meta.capY && cur.meta.capY(t - cur.start)) || 1530; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, cy - 190, 0, cy + 150); g.addColorStop(0, 'rgba(30,4,14,0)'); g.addColorStop(0.5, `rgba(30,4,14,${dk ? 0.3 : 0.45})`); g.addColorStop(1, 'rgba(30,4,14,0)'); ctx.fillStyle = g; ctx.fillRect(0, cy - 190, W, 340); ctx.restore(); }
  for (const [t0, dir] of [[K.drag, 1], [K.you, -1], [K.smaller, 1], [K.aunty, -1], [K.broken, 1], [K.clap, -1], [K.fam17, 1], [K.arms, -1]]) { const k = 1 - clamp((t - t0) / 0.14); if (t >= t0 && k > 0) L4.whip(ctx, canvas, k, dir); }
}
function overlay(ctx, t, cur) {
  if (t < 1.7) {
    const a = clamp(t / 0.15) * clamp((1.7 - t) / 0.15);
    ctx.save(); ctx.globalAlpha = 0.4 * a; const g = ctx.createLinearGradient(0, 1640, 0, 1880); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(40,6,20,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 1640, W, 240); ctx.restore();
    L4.title(ctx, 'His arms touched the ground.', 540, 1782, 64, '#fbf6ee', a, true);
  }
  if (t >= K.ask && t < K.loop) {
    const a = clamp((t - K.ask - 0.3) / 0.25) * clamp((K.loop - t) / 0.2);
    ctx.save(); ctx.globalAlpha = 0.75 * clamp((t - K.ask) / 0.3) * clamp((K.loop - t) / 0.2); const gb = ctx.createLinearGradient(0, 1300, 0, 1920); gb.addColorStop(0, 'rgba(24,2,12,0)'); gb.addColorStop(0.1, 'rgba(24,2,12,0.85)'); gb.addColorStop(1, 'rgba(24,2,12,0.95)'); ctx.fillStyle = gb; ctx.fillRect(0, 1300, W, 620); ctx.restore();
    L4.title(ctx, 'A · skip his hug', 540, 1590, 64, '#ffb84a', a);
    L4.title(ctx, 'B · open your arms', 540, 1685, 64, '#ff4a3d', a);
    L4.title(ctx, 'Just type A or B', 540, 1790, 40, '#fbf6ee', a * 0.85, true);
  }
}
function cover(ctx, t) {
  ctx.save(); L4.cam(ctx, 540, 1010, 0.94, 0, { hand: 0 });
  M.hall(ctx, 0.3, { him: HIM({ h: 900, open: 1, grin: 0.9 }) });
  ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  L4.bloom(ctx, ctx.canvas, 0.3); L4.grade(ctx, '#ff9ab0', 0.05, 0.45);
  const g = ctx.createLinearGradient(0, 1300, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.85)'); ctx.fillStyle = g; ctx.fillRect(0, 1300, W, 620);
  L4.title(ctx, 'His arms were', 540, 1530, 112, '#fbf6ee');
  L4.title(ctx, 'too long.', 540, 1655, 112, '#ff4a3d');
  L4.title(ctx, 'NIGHT SHIFT · the milni hug', 540, 1770, 44, '#ffb84a', 0.95, true);
  L4.grain(ctx, 0.5, 0.06);
}
return { look: 'v4', shots, K, post, overlay, cover, capY: 1530, hudState: () => ({}) };
};
