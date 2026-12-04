// NIGHT SHIFT S3 Ep 2 "The haldi morning" (IT WON'T WASH OFF YOU). NO-VOICE episode (ElevenLabs still payg on 2026-12-05,
// owner rule: no paid voice until the subscription is back): one serif sentence at a time (nv_timeline.py 18) over a dholak +
// harmonium haldi-song groove, women's 'ooh' pad, claps, bangles, morning birds. v5 recipe: a place everyone has been to (the
// haldi morning), its most familiar figure made wrong in outline (the cousin on the haldi stool whose head is upside down:
// chin on top, dupatta flaring up like a flame, jhumkas pointing at the sky), the place's own ritual as the trap (every cousin
// smears haldi on the cheeks), twist <= 5 words about "you" ("It won't wash off you." — your head is upside down now).
// Bright warm opening held until ~31 s; the dark beat is the yellow chadar dropping over you both (amber gloom, not black).
const D = require('./draw');
const Hd = require('./sets_haldi');
const Wd8 = require('./sets_wedding');
const L4 = require('./look4');
const { W, H, clamp, lerp, E, shake } = D;

module.exports = function build(TL) {
const Ln = id => TL.lines[id - 1];
const Wd = (id, k) => Ln(id).words[k].start;
const S0 = id => Ln(id).start - 0.04;
const C2 = id => Ln(id).captions[1].start - 0.04;
const END = TL.duration;
const PI = Math.PI;
const K = {
  cousin: S0(2), upside: C2(2), upsideW: Wd(2, 9), you: S0(3), r1: S0(4), r1act: Wd(4, 2), r2: S0(5), r2act: C2(5), finish: S0(6), kept: C2(6),
  smile: S0(7), above: C2(7), nobody: S0(8), which: C2(8), every: S0(9), smear: C2(9),
  drop: S0(10), dropW: Wd(10, 3), both: C2(10), under: S0(11), turn: C2(11), hands: S0(12), cover: C2(12), neck: S0(13), neckW: C2(13),
  lift: S0(14), liftW: Wd(14, 2), stool: S0(15), twist: S0(16), bowl: S0(17), yours: C2(17), ask: S0(18), loop: END - 0.72,
};
const dark = t => t >= K.dropW + 0.35 && t < K.liftW;
const shots = [];
const shot = (name, start, draw, meta) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.35, col = '255,245,215') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pulse = (ctx, t, t0, a = 0.35, k = 2.2) => { if (t < t0) return; const v = a * Math.exp(-(t - t0) * k); if (v < 0.01) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createRadialGradient(540, 960, 300, 540, 960, 1200); g.addColorStop(0, 'rgba(200,20,30,0)'); g.addColorStop(1, `rgba(200,20,30,${v})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); };
// her head snaps the last bit to upside down in the first half second (movement within 0.5 s)
const hookRot = t => PI - 0.75 * (1 - E.outBack(clamp((t - 0.12) / 0.38)));
// your yellow finger (tip at x,y)
const finger = (ctx, x, y, rot = -0.5, s = 1) => { ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s); ctx.fillStyle = '#f3ece2'; ctx.fillRect(-90, 420, 200, 900); ctx.fillStyle = '#9a6440'; ctx.fillRect(-60, 40, 140, 420); ctx.beginPath(); ctx.ellipse(10, 20, 80, 100, 0, 0, PI * 2); ctx.fill(); ctx.strokeStyle = '#9a6440'; ctx.lineCap = 'round'; ctx.lineWidth = 40; ctx.beginPath(); ctx.moveTo(-10, -40); ctx.lineTo(-20, -190); ctx.stroke(); ctx.fillStyle = Hd.PASTE; ctx.beginPath(); ctx.ellipse(-20, -195, 26, 34, 0, 0, PI * 2); ctx.fill(); ctx.restore(); };
const yard = (ctx, t, o = {}) => Hd.courtyard(ctx, t, { chadar: 0, ...o });
const yBg = (x) => { for (let i = 0; i < 30; i++) D.glow(x, D.hash(i * 3.1) * 1300 - 110, D.hash(i * 5.7) * 800 + 100, 30 + D.hash(i) * 40, 'rgba(255,240,180,A)', 0.45); };

// 1. HOOK: the bright courtyard, the cousin on the patla, her head snapping the last bit upside down, jhumkas swinging up.
shot('hook', 0, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1060, 1020, clamp(lt / 1.7)), lerp(1.1, 1.16, E.out(clamp(lt / 1.7))), t, { hand: 4 });
  yard(ctx, t, { rot: hookRot(t), swing: 2 });
}, {});
shot('closer', 1.7, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(960, 900, clamp(lt / 1.4)), lerp(1.45, 1.6, E.inOut(clamp(lt / 1.4))), t, { hand: 5, seed: 2 });
  yard(ctx, t, {});
}, {});
// 2. But the cousin on the haldi stool has her head upside down. — tilt from the stool and her yellow hands up to her head
shot('cousin', K.cousin, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / (K.upside - K.cousin + 0.4)));
  L4.cam(ctx, 540, lerp(1380, 860, k), lerp(1.5, 2.1, k), t, { hand: 4, seed: 3, rot: -0.02 });
  yard(ctx, t, {});
  pulse(ctx, t, K.upsideW, 0.25);
}, { capY: () => 1600 });
// 3. You carry the haldi bowl. — your face, bright yellow, the brass bowl in your hands
shot('you', K.you, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.0, 1.06, clamp(lt / 2)), t, { hand: 4, seed: 4 });
  Wd8.myFace(ctx, t, { fear: 0.05, look: 0.4, rim: '#fff0b0', light: 1, bg0: '#fff0c0', bg1: '#ff9d1c', behind: yBg });
  Hd.bowl(ctx, 560, lerp(1700, 1660, clamp(lt / 1.6)), 1.5, 1, t, true);
}, { capY: () => 1420 });
// 4. Rule one: haldi on every cheek. — the note, then the family's cheeks getting yellow one by one
shot('note1', K.r1, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'hBg', 0.08, (x) => { L4.cam(x, 540, 900, 1.3, t, { hand: 0 }); yard(x, t, {}); }, 1);
  L4.cam(ctx, 540, 950, lerp(1.0, 1.08, E.out(clamp(lt / 1.6))), t, { hand: 5, seed: 5, rot: -0.02 });
  Hd.note(ctx, t, { l1: K.r1 + 0.2, l2: 999 });
}, {});
shot('r1act', K.r1act, (ctx, t, lt) => {
  const k = clamp((t - K.r1act) / 2.4);
  L4.cam(ctx, 540, 1000, lerp(1.0, 1.06, k), t, { hand: 5, seed: 6 });
  const i = Math.min(3, Math.floor(k * 4)), F = [[300, 830], [800, 890], [380, 1310], [720, 1370]][i];
  Hd.cheeks(ctx, t, { k: k * 0.98, finger: [F[0] + Math.cos(t * 9) * 30, F[1] + Math.sin(t * 7) * 20] });
}, {});
// 5. Rule two: never touch her face. — note line 2; then HER face close, upside down, still
shot('note2', K.r2, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'hBg2', 0.08, (x) => { L4.cam(x, 540, 900, 1.3, t, { hand: 0 }); yard(x, t, {}); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.08, 1.14, E.out(clamp(lt / 1.6))), t, { hand: 5, seed: 7, rot: -0.02 });
  Hd.note(ctx, t, { l1: 0, l2: K.r2 + 0.15 });
}, {});
shot('r2act', K.r2act, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(900, 860, clamp(lt / 2)), lerp(1.0, 1.1, clamp(lt / 2.4)), t, { hand: 4, seed: 8, rot: 0.03 });
  Hd.herClose(ctx, t, { rot: PI, swing: 0.6 });
  pulse(ctx, t, K.r2act + 0.4, 0.22);
}, { capY: () => 1640 });
// 6. You do every cheek in the family. Rule one, kept. — the last cheeks; then the whole yellow courtyard laughing
shot('finish', K.finish, (ctx, t, lt) => {
  const k = clamp((t - K.finish) / 1.6);
  L4.cam(ctx, 540, 1000, lerp(1.06, 1.0, k), t, { hand: 5, seed: 9 });
  const F = k < 0.5 ? [380, 1310] : [720, 1370];
  Hd.cheeks(ctx, t, { k: lerp(0.55, 1.0, k), finger: [F[0] + Math.cos(t * 9) * 30, F[1] + Math.sin(t * 7) * 20] });
}, {});
shot('kept', K.kept, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1150, 1120, clamp(lt / 2)), lerp(1.0, 1.06, clamp(lt / 2)), t, { hand: 4, seed: 10 });
  yard(ctx, t, { look: 0, smile: true });
}, {});
// 7. But her smile hangs above her eyes. — her face close; the camera climbs from her eyes up to the smile on top
shot('smile', K.smile, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / (K.above - K.smile + 1.2)));
  L4.cam(ctx, 540, lerp(960, 700, k), lerp(1.35, 1.6, k), t, { hand: 4, seed: 11 });
  Hd.herClose(ctx, t, { rot: PI, grin: k * 0.6 });
  pulse(ctx, t, K.above + 0.15, 0.3);
}, { capY: () => 1640 });
// 8. And nobody remembers which cousin she is. — the family stops laughing and looks up at her; then your face
shot('nobody', K.nobody, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.nobody - 0.2) / 0.8));
  L4.cam(ctx, 540, lerp(1060, 1020, clamp(lt / 2.4)), lerp(1.25, 1.35, clamp(lt / 2.4)), t, { hand: 4, seed: 12, rot: 0.03 });
  yard(ctx, t, { look: 0, up: k, smile: k < 0.5 });
}, {});
shot('which', K.which, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.05, 1.12, clamp(lt / 1.8)), t, { hand: 4, seed: 13 });
  Wd8.myFace(ctx, t, { fear: 0.5, look: -0.5, rim: '#fff0b0', light: 1, bg0: '#ffcf3a', bg1: '#c26a0a', blink: (t - K.which) % 1.7 > 1.56, behind: yBg });
}, { capY: () => 1420 });
// 9. Every cousin does it. You smear her cheeks. — your yellow finger comes in; it smears her (upside-down) cheek, she grins
shot('every', K.every, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.every) / (K.smear - K.every)));
  L4.cam(ctx, 540, 900, lerp(1.0, 1.08, k), t, { hand: 4, seed: 14 });
  Hd.herClose(ctx, t, { rot: PI });
  finger(ctx, lerp(1100, 760, k), lerp(1500, 860, k), -0.6, 1.1);
}, { capY: () => 1640 });
shot('smear', K.smear, (ctx, t, lt) => {
  const k = clamp((t - K.smear) / 1.6);
  L4.cam(ctx, 600, lerp(860, 820, k), lerp(1.2, 1.5, E.out(k)), t, { hand: 4, seed: 15 });
  Hd.herClose(ctx, t, { rot: PI, grin: k });
  finger(ctx, 730 + Math.sin(t * 10) * 50, 860 + Math.cos(t * 8) * 30, -0.6, 1.1);
  pulse(ctx, t, K.smear + 0.6, 0.25);
}, { capY: () => 1640 });
// 10. The yellow chadar drops over you both. — wide; the cloth falls on "drops"; cut under it on "over you both"
shot('drop', K.drop, (ctx, t, lt) => {
  const k = clamp((t - K.dropW) / 0.45);
  const [sx, sy] = shake(t, K.dropW + 0.4, 14, 0.4);
  L4.cam(ctx, 540, lerp(1000, 1060, k), lerp(1.0, 1.1, k), t, { hand: 4, seed: 16, sx, sy });
  yard(ctx, t, { chadar: k, light: lerp(1, 0.45, k), up: 1, smile: false, look: 0 });
}, {});
shot('both', K.both, (ctx, t, lt) => {
  L4.cam(ctx, 540, 920, lerp(1.1, 1.18, clamp(lt / 2)), t, { hand: 4, seed: 17 });
  Hd.herClose(ctx, t, { rot: PI, amber: 0.55, glow: 0.35 });
}, { capY: () => 1640 });
// 11. Under it, her head turns the right way up. — in the amber gloom her head rotates, slowly, all the way round
shot('under', K.under, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.turn) / 1.9));
  const [sx, sy] = shake(t, K.turn + 1.9, 10, 0.4);
  L4.cam(ctx, 540, 900, lerp(1.18, 1.3, clamp(lt / 3.5)), t, { hand: 5, seed: 18, sx, sy });
  Hd.herClose(ctx, t, { rot: PI * (1 - k), amber: 0.55, glow: 0.4 + 0.3 * k, grin: k });
  pulse(ctx, t, K.turn + 1.9, 0.35);
}, { capY: () => 1640 });
// 12. Her yellow hands cover your face. — POV: two yellow palms come at the lens and smother it
shot('hands', K.hands, (ctx, t, lt) => {
  const k = clamp((t - K.hands) / (K.cover - K.hands + 1.0));
  const [sx, sy] = shake(t, K.cover + 0.6, 12, 0.5);
  L4.cam(ctx, 540, 960, 1.0, t, { hand: 7, seed: 19, sx, sy });
  Hd.hands(ctx, t, { k, cover: clamp((t - K.cover - 0.7) / 0.4) * 0.85 });
  pulse(ctx, t, K.cover + 0.6, 0.35);
}, {});
// 13. And your neck starts to turn. — your face in the gloom, yellow handprints on it, the whole head rotating
shot('neck', K.neck, (ctx, t, lt) => {
  const k = clamp((t - K.neckW) / 2.2);
  ctx.fillStyle = '#1a0c02'; ctx.fillRect(-1000, -1000, 3080, 3920);
  L4.cam(ctx, 560, 980, lerp(1.05, 1.15, clamp(lt / 3)), t, { hand: 6, seed: 20 });
  ctx.translate(560, 980); ctx.rotate(lerp(0.05, 0.25, clamp(lt / 1.5)) + E.in(k) * 1.6); ctx.translate(-560, -980);
  Wd8.myFace(ctx, t, { fear: 1, look: 0.6, rim: '#ffb040', light: 0.35, bg0: '#3a2206', bg1: '#140802', blink: false });
  ctx.save(); ctx.translate(560, 980); ctx.fillStyle = 'rgba(242,180,26,0.6)'; for (const [x, y, r] of [[-120, 60, 90], [170, 70, 80], [40, -160, 70]]) { ctx.beginPath(); ctx.ellipse(x, y, r, r * 0.7, 0.4, 0, PI * 2); ctx.fill(); } ctx.restore();
}, { capY: () => 1640 });
// 14. The chadar lifts. — black-amber, then bright: the cloth rises off the patla. YOU are sitting there
shot('lift', K.lift, (ctx, t, lt) => {
  if (t < K.liftW) { L4.cam(ctx, 540, 960, 1, t, { hand: 3 }); Hd.amberBg(ctx, t, 0.4); return; }
  const k = clamp((t - K.liftW) / 0.6);
  L4.cam(ctx, 540, 1020, lerp(1.12, 1.06, k), t, { hand: 4, seed: 21 });
  Hd.courtyard(ctx, t, { you: true, chadar: lerp(0.9, 0.5, k), up: 0.4, look: 0, smile: true });
  flash(ctx, t, K.liftW, 0.85, 0.3);
}, {});
// 15. You're sitting on the haldi stool. — push in: you, white kurta, handprints, YOUR head upside down, the family smearing you
shot('stool', K.stool, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 2.4));
  L4.cam(ctx, 540, lerp(1080, 920, k), lerp(1.2, 1.8, k), t, { hand: 4, seed: 22, rot: 0.03 });
  Hd.courtyard(ctx, t, { you: true, chadar: 0, look: 0, smile: true });
}, { capY: () => 1640 });
// 16. It won't wash off you. — your face close, upside down, yellow; water runs, your hands scrub, the yellow stays
shot('twist', K.twist, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(940, 900, E.out(clamp(lt / 2))), lerp(1.05, 1.18, E.out(clamp(lt / 2))), t, { hand: 4, seed: 23 });
  Hd.yourFace(ctx, t, { rot: PI, scrub: true });
  flash(ctx, t, K.twist, 0.6, 0.3); pulse(ctx, t, K.twist + 0.1, 0.3);
}, { capY: () => 1660 });
// 17. And she carries your bowl now. — she stands at the side, head the right way up, smiling, your brass bowl in her hands
shot('bowl', K.bowl, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.yours) / 1.4));
  L4.cam(ctx, lerp(780, 860, k), lerp(1150, 1130, k), lerp(1.25, 1.6, k), t, { hand: 4, seed: 24 });
  Hd.courtyard(ctx, t, { you: true, chadar: 0, stand: { x: 860, s: 1.0, grin: 0.5 + 0.5 * k }, look: 0.5, smile: true, bowl: false });
}, { capY: () => 1640 });
// 18. Which rule would you break? — her face, bright, right way up now, the smile widening, the head starting to tip again
shot('ask', K.ask, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(900, 880, clamp(lt / 4)), lerp(1.0, 1.1, clamp(lt / 4)), t, { hand: 4, seed: 25 });
  Hd.herClose(ctx, t, { rot: lerp(0, 0.5, E.in(clamp((lt - 0.8) / 2.4))), grin: E.inOut(clamp(lt / 2.5)) });
}, { capY: () => 1400 });
// loop: back to the frame-1 picture so the replay is seamless
shot('loop', K.loop, (ctx, t, lt) => {
  L4.cam(ctx, 540, 1060, 1.1, t, { hand: 4 });
  Hd.courtyard(ctx, t, { chadar: 0, rot: PI - 0.75 });
}, { captions: false });

function post(ctx, canvas, t, cur) {
  const dk = dark(t) || ['both', 'under', 'hands', 'neck'].includes(cur.name) || (cur.name === 'lift' && t < K.liftW);
  L4.bloom(ctx, canvas, dk ? 0.24 : 0.3);
  L4.grade(ctx, dk ? '#a86a10' : '#ffb03c', 0.05, dk ? 0.7 : 0.5);
  if (cur.meta.captions !== false) { const cy = (cur.meta.capY && cur.meta.capY(t - cur.start)) || 1530; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, cy - 190, 0, cy + 150); g.addColorStop(0, 'rgba(14,6,2,0)'); g.addColorStop(0.5, `rgba(14,6,2,${dk ? 0.3 : 0.45})`); g.addColorStop(1, 'rgba(14,6,2,0)'); ctx.fillStyle = g; ctx.fillRect(0, cy - 190, W, 340); ctx.restore(); }
  for (const [t0, dir] of [[K.both, 1], [K.hands, -1], [K.neck, 1], [K.liftW, 1], [K.twist, -1], [K.ask, 1]]) { const k = 1 - clamp((t - t0) / 0.14); if (t >= t0 && k > 0) L4.whip(ctx, canvas, k, dir); }
}
function overlay(ctx, t, cur) {
  if (t < 1.7) {
    const a = clamp(t / 0.15) * clamp((1.7 - t) / 0.15);
    ctx.save(); ctx.globalAlpha = 0.35 * a; const g = ctx.createLinearGradient(0, 120, 0, 360); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(30,12,2,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 120, W, 240); ctx.restore();
    L4.title(ctx, 'Her head was upside down.', 540, 262, 64, '#fbf6ee', a, true);
  }
  if (t >= K.ask && t < K.loop) {
    const a = clamp((t - K.ask - 0.3) / 0.25) * clamp((K.loop - t) / 0.2);
    ctx.save(); ctx.globalAlpha = 0.75 * clamp((t - K.ask) / 0.3) * clamp((K.loop - t) / 0.2); const gb = ctx.createLinearGradient(0, 1300, 0, 1920); gb.addColorStop(0, 'rgba(10,4,2,0)'); gb.addColorStop(0.1, 'rgba(10,4,2,0.85)'); gb.addColorStop(1, 'rgba(10,4,2,0.95)'); ctx.fillStyle = gb; ctx.fillRect(0, 1300, W, 620); ctx.restore();
    L4.title(ctx, 'A · skip her cheeks', 540, 1590, 66, '#ffb84a', a);
    L4.title(ctx, 'B · touch her face', 540, 1685, 66, '#ff4a3d', a);
    L4.title(ctx, 'Just type A or B', 540, 1790, 40, '#fbf6ee', a * 0.85, true);
  }
}
function cover(ctx, t) {
  ctx.save(); L4.cam(ctx, 540, 1000, 1.2, 0, { hand: 0 });
  Hd.courtyard(ctx, 3, { chadar: 0, rot: PI });
  ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  L4.bloom(ctx, ctx.canvas, 0.3); L4.grade(ctx, '#ffb03c', 0.05, 0.55);
  const g = ctx.createLinearGradient(0, 1300, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.85)'); ctx.fillStyle = g; ctx.fillRect(0, 1300, W, 620);
  L4.title(ctx, 'Her head was', 540, 1530, 112, '#fbf6ee');
  L4.title(ctx, 'upside down.', 540, 1655, 112, '#ff4a3d');
  L4.title(ctx, 'NIGHT SHIFT · the haldi morning', 540, 1770, 44, '#ffb84a', 0.95, true);
  L4.grain(ctx, 0.5, 0.06);
}
return { look: 'v4', shots, K, post, overlay, cover, capY: 1530, hudState: () => ({}) };
};
