// NIGHT SHIFT S3 Ep 4 "The wedding buffet line" (YOU'RE ON HIS PLATE NOW). VOICED (eleven_v4, Jack). v5 recipe: a place everyone
// has queued at (the shaadi buffet under the shamiana), its most familiar figure made wrong in outline (the last guest in line:
// a thin man in a Nehru jacket TALLER THAN THE TENT, his head pushing the roof up, one arm too long, holding his plate out), the
// place's own ritual as the trap (an aunty's "give him more!" — every server adds one more scoop), twist <= 5 words about "you"
// ("You're on his plate now."). ANALYTICS 12-07: ONE whole wrong body, big and centred, from frame 1 (the mehndi's thin arm
// skipped 33.9%). Bright saffron tent held until the lights go out at ~35 s.
const D = require('./draw');
const B = require('./sets_buffet');
const Sg = require('./sets_sangeet');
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
  every: Wd(1, 2) - 0.04, last: Wd(1, 5) - 0.04, tallerA: Wd(1, 11) - 0.04, tentW: Wd(1, 15),
  you: S0(2), note1: S0(3), r1act: Wd(3, 2) - 0.04, note2: S0(4), r2act: Wd(4, 2) - 0.04, secW: Wd(4, 5),
  plate: S0(5), serveW: Wd(5, 4), kept: Wd(5, 7) - 0.04, taller: S0(6), tallW: Wd(6, 6), roof: S0(7), pushW: Wd(7, 2),
  nobody: S0(8), whose: C2(8), midnight: S0(9), aunty: Wd(9, 1) - 0.04, shoutW: Wd(9, 4),
  server: S0(10), add: C2(10), scoopW: Wd(10, 8), broken: Wd(10, 9) - 0.04, brokenW: Wd(10, 11),
  out: S0(11), outW: Wd(11, 3), dark: S0(12), chewW: Wd(12, 5), grab: S0(13), handW: Wd(13, 2), liftW: Wd(13, 3),
  back: S0(14), backW: Wd(14, 3), silver: S0(15), silverW: Wd(15, 4), his: S0(16), hisW: Wd(16, 2),
  asking: S0(17), askingW: Wd(17, 2), ask: S0(18), loop: END - 0.72,
};
const dark = t => t >= K.outW + 0.3 && t < K.backW;
const shots = [];
const shot = (name, start, draw, meta) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.35, col = '255,244,220') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pulse = (ctx, t, t0, a = 0.35, k = 2.2) => { if (t < t0) return; const v = a * Math.exp(-(t - t0) * k); if (v < 0.01) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createRadialGradient(540, 960, 300, 540, 960, 1200); g.addColorStop(0, 'rgba(200,20,30,0)'); g.addColorStop(1, `rgba(200,20,30,${v})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const warmBg = (x) => { for (let i = 0; i < 26; i++) D.glow(x, D.hash(i * 3.1) * 1300 - 110, D.hash(i * 5.7) * 900 + 60, 34 + D.hash(i) * 40, 'rgba(255,226,150,A)', 0.5); };
// frame 1: he swings his plate out over the line towards you within half a second, and his head bumps the roof up
const hookArm = t => E.outBack(clamp((t - 0.1) / 0.4));
const HIM = (o = {}) => ({ x: 540, y: 1250, h: 1020, ...o });
const outPlate = k => ({ x: lerp(700, 620, k), y: lerp(760, 1060, k) });

// 1. HOOK: the bright buffet tent from behind the counter; the last guest in line towers over everyone, plate held out
shot('hook', 0, (ctx, t, lt) => {
  const k = hookArm(t);
  L4.cam(ctx, 540, lerp(1000, 970, clamp(lt / 1.7)), lerp(1.0, 1.06, E.out(clamp(lt / 1.7))), t, { hand: 4 });
  B.hall(ctx, t, { him: HIM({ plate: outPlate(k), grin: 0.6, food: 0 }), bulge: 0.75 + 0.25 * E.outBack(clamp((t - 0.25) / 0.3)) });
}, {});
// Everyone wants seconds. — sideways dolly along the line, plates being filled
shot('every', K.every, (ctx, t, lt) => {
  L4.cam(ctx, lerp(420, 660, E.inOut(clamp(lt / 1.6))), 1150, 1.25, t, { hand: 5, seed: 2 });
  B.hall(ctx, t, { him: HIM({ plate: outPlate(1), food: 0 }) });
}, {});
// But the last guest in line — push in along the queue to him
shot('last', K.last, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.4));
  L4.cam(ctx, 540, lerp(1050, 820, k), lerp(1.05, 1.45, k), t, { hand: 4, seed: 3 });
  B.hall(ctx, t, { him: HIM({ plate: outPlate(1), food: 0, grin: 0.7 }) });
}, {});
// is taller than the tent. — tilt up to his head in the roof; the fabric jumps on "tent"
shot('tallerA', K.tallerA, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.0));
  const [sx, sy] = shake(t, K.tentW, 10, 0.35);
  L4.cam(ctx, 540, lerp(980, 900, k), lerp(1.0, 1.06, k), t, { hand: 4, seed: 4, sx, sy });
  B.headRoof(ctx, t, { bulge: 0.7 + 0.3 * E.outBack(clamp((t - K.tentW) / 0.3)), grin: 0.7 });
  pulse(ctx, t, K.tentW + 0.15, 0.3);
}, { capY: () => 1640 });
// 2. You serve the food. — your face, white catering cap, steam and bulbs behind you
shot('you', K.you, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.0, 1.06, clamp(lt / 1.4)), t, { hand: 4, seed: 5 });
  Wd8.myFace(ctx, t, { fear: 0.05, look: 0.3, rim: '#ffe0a0', light: 1, bg0: '#ffd890', bg1: '#d8481c', behind: warmBg });
  B.cap(ctx, 1);
}, { capY: () => 1420 });
// 3. Rule one. — the menu card; No guest leaves hungry. — a ladle of dal onto a guest's plate
shot('note1', K.note1, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'bfN1', 0.08, (x) => { L4.cam(x, 540, 1100, 1.3, t, { hand: 0 }); B.hall(x, t, { him: HIM() }); }, 1);
  L4.cam(ctx, 540, 950, lerp(1.0, 1.08, E.out(clamp(lt / 1.4))), t, { hand: 5, seed: 6, rot: -0.02 });
  B.note(ctx, t, { l1: K.note1 + 0.2, l2: 999 });
}, {});
shot('r1act', K.r1act, (ctx, t, lt) => {
  L4.cam(ctx, 540, 960, lerp(1.0, 1.06, clamp(lt / 1.4)), t, { hand: 4, seed: 7 });
  B.serve(ctx, t, { scoop: (t - K.r1act) / 0.9, food: 0.3 + 0.5 * clamp((t - K.r1act - 0.8) / 0.4) });
}, { capY: () => 1420 });
// Rule two. Never give him seconds. — card line 2, then HIS plate: grey fingers, wiped clean, held out
shot('note2', K.note2, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'bfN2', 0.08, (x) => { L4.cam(x, 540, 1100, 1.3, t, { hand: 0 }); B.hall(x, t, { him: HIM() }); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.08, 1.14, E.out(clamp(lt / 1.4))), t, { hand: 5, seed: 8, rot: -0.02 });
  B.note(ctx, t, { l1: 0, l2: K.note2 + 0.15 });
}, {});
shot('r2act', K.r2act, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.secW, 8, 0.3);
  L4.cam(ctx, 540, 940, lerp(1.0, 1.1, clamp(lt / 1.6)), t, { hand: 4, seed: 9, sx, sy });
  B.serve(ctx, t, { his: true, scoop: 0, food: 0 });
  pulse(ctx, t, K.secW + 0.2, 0.3);
}, { capY: () => 1420 });
// 5. Plate after plate, you serve every guest. Rule one, kept. — fast scoops, then the wide tent
shot('plate', K.plate, (ctx, t, lt) => {
  const c = ((t - K.plate) / 0.7) % 1;
  L4.cam(ctx, 540 + Math.sin(t * 2) * 20, 960, 1.04, t, { hand: 5, seed: 10 });
  B.serve(ctx, t, { scoop: c < 0.6 ? c / 0.6 : 1 - (c - 0.6) / 0.4, food: 0.6 });
}, { capY: () => 1420 });
shot('serve', K.serveW - 0.04, (ctx, t, lt) => {
  L4.cam(ctx, lerp(600, 480, clamp(lt / 1.4)), 1100, 1.12, t, { hand: 5, seed: 11 });
  B.hall(ctx, t, { him: HIM({ plate: outPlate(1), food: 0 }) });
}, {});
shot('kept', K.kept, (ctx, t, lt) => {
  L4.cam(ctx, 540, 1000, lerp(1.04, 0.98, clamp(lt / 1.4)), t, { hand: 5, seed: 12 });
  B.hall(ctx, t, { him: HIM({ plate: outPlate(1), food: 0, h: 1060, grin: 0.6 }) });
}, {});
// 6. But every plate, he comes back taller. — locked wide; he grows in jerks, snap on "taller"; the roof strains
shot('taller', K.taller, (ctx, t, lt) => {
  const grow = Math.floor(clamp((t - K.taller) / (K.tallW + 0.3 - K.taller)) * 4) / 4;
  const h = lerp(1060, 1200, E.outBack(clamp((t - K.tallW - 0.1) / 0.3)) * 0.5 + grow * 0.5);
  const [sx, sy] = shake(t, K.tallW + 0.2, 10, 0.35);
  L4.cam(ctx, 540, 1040, 0.9, t, { hand: 3, seed: 13, sx, sy });
  B.hall(ctx, t, { him: HIM({ h, y: 1250, plate: outPlate(1), food: 0, grin: 0.7, stoop: clamp((h - 1060) / 140) * 0.4 }), bulge: 0.8 + 0.2 * grow });
  pulse(ctx, t, K.tallW + 0.25, 0.28);
}, {});
// 7. His head pushes up the tent roof now. — close: his head in the stretched shamiana, bulbs swinging
shot('roof', K.roof, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.6)), p = E.outBack(clamp((t - K.pushW) / 0.35));
  const [sx, sy] = shake(t, K.pushW, 9, 0.4);
  L4.cam(ctx, 540, lerp(1050, 950, k), lerp(1.0, 1.1, k), t, { hand: 4, seed: 14, rot: 0.03, sx, sy });
  B.headRoof(ctx, t, { bulge: 1, grin: 0.6 + 0.3 * k, tilt: 0.25 + 0.15 * p });
  pulse(ctx, t, K.pushW + 0.2, 0.25);
}, { capY: () => 1640 });
// 8. And nobody knows whose guest he is. — the line turns to look up at him; then your face
shot('nobody', K.nobody, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1060, 1000, clamp(lt / 1.4)), lerp(0.98, 1.06, clamp(lt / 1.4)), t, { hand: 4, seed: 15 });
  B.hall(ctx, t, { him: HIM({ h: 1200, plate: outPlate(1), food: 0, grin: 0.8, stoop: 0.4 }), stare: true, bulge: 1 });
}, {});
shot('whose', K.whose, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.05, 1.12, clamp(lt / 1.6)), t, { hand: 4, seed: 16 });
  Wd8.myFace(ctx, t, { fear: 0.55, look: -0.5, rim: '#ffe0a0', light: 1, bg0: '#ffc070', bg1: '#b0201c', blink: (t - K.whose) % 1.7 > 1.56, behind: warmBg });
  B.cap(ctx, 1);
}, { capY: () => 1420 });
// 9. Midnight. — your phone on the counter: 12:00 (the only time in the episode). An aunty shouts: give him more!
shot('midnight', K.midnight, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'bfM', 0.08, (x) => { L4.cam(x, 540, 1500, 1.3, t, { hand: 0 }); B.hall(x, t, { him: HIM({ h: 1200 }) }); }, 1);
  L4.cam(ctx, 540, 900, lerp(1.0, 1.08, E.out(clamp(lt / 1.0))), t, { hand: 4, seed: 17 });
  Sg.phone(ctx, t, { x: 540, y: 820, s: 2.6, rot: 0.04, time: '12:00', reqs: ['caterer: pack up', 'all guests fed?', '1 guest left'], redFrom: 2 });
}, { capY: () => 1640 });
shot('aunty', K.aunty, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.shoutW, 9, 0.5);
  L4.cam(ctx, 540, lerp(1060, 1020, clamp(lt / 2)), lerp(1.0, 1.08, clamp(lt / 2)), t, { hand: 5, seed: 18, sx, sy });
  B.aunty(ctx, t, { shout: K.shoutW - 0.1 });
}, { capY: () => 1760 });
// 10. Every server does it. — his empty plate held out again; You add one more scoop. — ladle tips; Rule two, broken.
shot('server', K.server, (ctx, t, lt) => {
  const k = clamp((t - K.server) / (K.scoopW - K.server));
  L4.cam(ctx, 540, 960, lerp(1.0, 1.12, k), t, { hand: 4, seed: 19 });
  B.serve(ctx, t, { his: true, scoop: k * 0.85, food: 0 });
}, { capY: () => 1420 });
shot('add', K.add, (ctx, t, lt) => {
  const p = E.inOut(clamp((t - K.add) / (K.scoopW + 0.1 - K.add)));
  const [sx, sy] = shake(t, K.scoopW + 0.1, 8, 0.3);
  L4.cam(ctx, 560, 900, lerp(1.2, 1.4, p), t, { hand: 3, seed: 20, sx, sy });
  B.serve(ctx, t, { his: true, scoop: lerp(0.85, 1, p), food: clamp((t - K.scoopW) / 0.3) });
  flash(ctx, t, K.scoopW + 0.1, 0.35, 0.3);
}, { capY: () => 1420 });
shot('broken', K.broken, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.brokenW) / 0.5));
  L4.cam(ctx, 540, lerp(1000, 760, k), lerp(1.0, 1.3, k), t, { hand: 4, seed: 21 });
  B.hall(ctx, t, { him: HIM({ h: 1200, plate: outPlate(1), food: 1, grin: 0.5 + 0.5 * k, chew: k, stoop: 0.4 }), stare: true, bulge: 1 });
  pulse(ctx, t, K.brokenW, 0.35);
}, {});
// 11. The lights go out. — the bulb strings pop out one by one; only the blue burners under the dishes remain
shot('out', K.out, (ctx, t, lt) => {
  const l = 1 - E.in(clamp((t - K.outW) / 0.35));
  L4.cam(ctx, 540, 1000, 1.0, t, { hand: 3, seed: 22 });
  B.hall(ctx, t, { him: HIM({ h: 1200, plate: outPlate(1), food: 1, grin: 1, chew: 1, stoop: 0.4 }), stare: true, light: l, popAt: K.outW - 0.15, bulge: 1 });
}, {});
// 12. In the dark, you hear chewing come closer. — the burners' blue glow; his grin bending down towards the counter
shot('dark', K.dark, (ctx, t, lt) => {
  const k = clamp((t - K.dark) / (K.grab - K.dark));
  const [sx, sy] = shake(t, K.chewW, 12, 0.4);
  L4.cam(ctx, 540, lerp(1000, 1100, k), lerp(1.0, 1.45, E.in(k)), t, { hand: 5, seed: 23, sx, sy });
  B.hall(ctx, t, { him: HIM({ h: lerp(1200, 1500, k), y: lerp(1250, 1500, k), lt: 0.16, food: 0, plate: outPlate(1), grin: 1, chew: 1, stoop: 0.6 }), light: 0, line: false, bulge: 1 });
  pulse(ctx, t, K.chewW, 0.3);
}, {});
// 13. A long hand lifts you over the counter. — POV: fingers too long wrap round you; the counter drops away below
shot('grab', K.grab, (ctx, t, lt) => {
  const g = clamp((t - K.handW) / 0.5), up = clamp((t - K.liftW) / 1.0);
  const [sx, sy] = shake(t, K.liftW, 10, 0.5);
  L4.cam(ctx, 540, 960, 1.0, t, { hand: 5, seed: 24, sx, sy });
  B.lift(ctx, t, { grab: g, lift: up });
  pulse(ctx, t, K.liftW + 0.2, 0.3);
}, { capY: () => 1700 });
// 14. The lights come back. — flash to the bright tent: the line gone, him alone at the counter holding his plate up
shot('back', K.back, (ctx, t, lt) => {
  if (t < K.backW) { ctx.fillStyle = '#0c0406'; ctx.fillRect(-500, -500, 2080, 2920); return; }
  L4.cam(ctx, 540, 1000, lerp(0.95, 1.0, clamp((t - K.backW) / 0.8)), t, { hand: 4, seed: 25 });
  B.hall(ctx, t, { him: HIM({ h: 1200, plate: { x: 650, y: 760 }, plateS: 1.3, food: 0.6, you: { wake: 1 }, grin: 0.9, stoop: 0.3 }), line: false, bulge: 1 });
  flash(ctx, t, K.backW, 0.85, 0.3);
}, {});
// 15. You're lying on a silver plate. — top view: you on the thali among the katoris and puris, his fingers on the rim
shot('silver', K.silver, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.8));
  L4.cam(ctx, 540, lerp(1000, 980, k), lerp(1.25, 1.0, k), t, { hand: 4, seed: 26, rot: lerp(0.06, 0, k) });
  B.plateTop(ctx, t, { look: Math.sin(t * 3) * 0.8 });
}, { capY: () => 1660 });
// 16. You're on his plate now. — his face looming down over the plate, the mouth opening (TWIST)
shot('his', K.his, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.his) / 1.8));
  const [sx, sy] = shake(t, K.hisW, 10, 0.4);
  L4.cam(ctx, 540, lerp(900, 820, k), lerp(1.0, 1.12, k), t, { hand: 4, seed: 27, sx, sy });
  B.faceDown(ctx, t, { grin: 1, chew: clamp((t - K.hisW) / 0.6) });
  flash(ctx, t, K.his, 0.45, 0.25); pulse(ctx, t, K.hisW, 0.32);
}, { capY: () => 1740 });
// 17. And he's asking for seconds. — he holds the plate (with you on it) out over the counter to the next server: the viewer
shot('asking', K.asking, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 2.0));
  L4.cam(ctx, 540, lerp(1050, 980, k), lerp(0.98, 1.08, k), t, { hand: 4, seed: 28 });
  B.hall(ctx, t, { him: HIM({ h: 1120, y: 1300, plate: { x: 560, y: lerp(900, 1180, E.out(clamp((t - K.askingW) / 0.6))) }, plateS: 1.5, food: 0, you: { wake: 1 }, grin: 1, stoop: 0.5 }), line: false, bulge: 1 });
}, { capY: () => 1760 });
// 18. Which rule would you break? — hold on him and the plate; A/B over the shot
shot('ask', K.ask, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(980, 900, clamp(lt / 3)), lerp(1.08, 1.25, clamp(lt / 3)), t, { hand: 4, seed: 30 });
  B.hall(ctx, t, { him: HIM({ h: 1120, y: 1300, plate: { x: 560, y: 1180 }, plateS: 1.5, food: 0, you: { wake: 1 }, grin: 1, stoop: 0.5 }), line: false, bulge: 1 });
}, { capY: () => 1420 });
// loop: back to the frame-1 picture so the replay is seamless
shot('loop', K.loop, (ctx, t, lt) => {
  L4.cam(ctx, 540, 1000, 1.0, t, { hand: 4 });
  B.hall(ctx, t, { him: HIM({ plate: outPlate(0), grin: 0.6, food: 0 }), bulge: 0.75 });
}, { captions: false });

function post(ctx, canvas, t, cur) {
  const dk = dark(t) || ['dark', 'grab'].includes(cur.name) || (cur.name === 'back' && t < K.backW);
  L4.bloom(ctx, canvas, dk ? 0.22 : 0.3);
  L4.grade(ctx, dk ? '#1a2a6a' : '#ffb060', 0.05, dk ? 0.72 : 0.42);
  if (cur.meta.captions !== false) { const cy = (cur.meta.capY && cur.meta.capY(t - cur.start)) || 1530; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, cy - 190, 0, cy + 150); g.addColorStop(0, 'rgba(24,6,4,0)'); g.addColorStop(0.5, `rgba(24,6,4,${dk ? 0.3 : 0.45})`); g.addColorStop(1, 'rgba(24,6,4,0)'); ctx.fillStyle = g; ctx.fillRect(0, cy - 190, W, 340); ctx.restore(); }
  for (const [t0, dir] of [[K.tallerA, 1], [K.you, -1], [K.roof, 1], [K.aunty, -1], [K.broken, 1], [K.silver, -1], [K.his, 1], [K.asking, -1]]) { const k = 1 - clamp((t - t0) / 0.14); if (t >= t0 && k > 0) L4.whip(ctx, canvas, k, dir); }
}
function overlay(ctx, t, cur) {
  if (t < 1.7) {
    const a = clamp(t / 0.15) * clamp((1.7 - t) / 0.15);
    ctx.save(); ctx.globalAlpha = 0.4 * a; const g = ctx.createLinearGradient(0, 1640, 0, 1880); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(40,8,6,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 1640, W, 240); ctx.restore();
    L4.title(ctx, 'He was taller than the tent.', 540, 1782, 64, '#fbf6ee', a, true);
  }
  if (t >= K.ask && t < K.loop) {
    const a = clamp((t - K.ask - 0.3) / 0.25) * clamp((K.loop - t) / 0.2);
    ctx.save(); ctx.globalAlpha = 0.75 * clamp((t - K.ask) / 0.3) * clamp((K.loop - t) / 0.2); const gb = ctx.createLinearGradient(0, 1300, 0, 1920); gb.addColorStop(0, 'rgba(20,4,2,0)'); gb.addColorStop(0.1, 'rgba(20,4,2,0.85)'); gb.addColorStop(1, 'rgba(20,4,2,0.95)'); ctx.fillStyle = gb; ctx.fillRect(0, 1300, W, 620); ctx.restore();
    L4.title(ctx, 'A · let him leave hungry', 540, 1590, 64, '#ffb84a', a);
    L4.title(ctx, 'B · give him seconds', 540, 1685, 64, '#ff4a3d', a);
    L4.title(ctx, 'Just type A or B', 540, 1790, 40, '#fbf6ee', a * 0.85, true);
  }
}
function cover(ctx, t) {
  ctx.save(); L4.cam(ctx, 540, 1010, 0.94, 0, { hand: 0 });
  B.hall(ctx, 0.3, { him: HIM({ h: 1060, y: 1250, plate: outPlate(1), food: 0, grin: 0.9 }), bulge: 1 });
  ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  L4.bloom(ctx, ctx.canvas, 0.3); L4.grade(ctx, '#ffb060', 0.05, 0.45);
  const g = ctx.createLinearGradient(0, 1300, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.85)'); ctx.fillStyle = g; ctx.fillRect(0, 1300, W, 620);
  L4.title(ctx, 'He was taller', 540, 1530, 112, '#fbf6ee');
  L4.title(ctx, 'than the tent.', 540, 1655, 112, '#ff4a3d');
  L4.title(ctx, 'NIGHT SHIFT · the wedding buffet line', 540, 1770, 44, '#ffb84a', 0.95, true);
  L4.grain(ctx, 0.5, 0.06);
}
return { look: 'v4', shots, K, post, overlay, cover, capY: 1530, hudState: () => ({}) };
};
