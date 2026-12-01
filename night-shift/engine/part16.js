// NIGHT SHIFT S2 Ep 8 (SEASON FINALE) "The wedding family photo" (YOU'RE IN EVERY PHOTO NOW). NO-VOICE episode (ElevenLabs
// still payg on 2026-12-02, owner rule: no paid voice until the renewal): one serif sentence at a time (nv_timeline.py 16)
// over a synth shehnai + dhol reception band, crowd, flash whine and shutter. v5 recipe: a wedding (best two reels ever are
// the wedding bride and the baraat), its most familiar ritual = the family photo on the stage, its familiar figure = the
// relative behind the couple, wrong in outline (so tall his head is above the backdrop, long arms on the couple's
// shoulders). The trap is the photographer's own line: "Uncle, bend down a little." Twist: "You're in every photo now."
// Bright warm opening held until 33 s (ANALYTICS: no dark beat inside the first 6 s).
const D = require('./draw');
const X = require('./sets_photo');
const Wd8 = require('./sets_wedding');
const L4 = require('./look4');
const { W, H, clamp, lerp, E, shake } = D;
const { HIM } = X;

module.exports = function build(TL) {
const Ln = id => TL.lines[id - 1];
const Wd = (id, k) => Ln(id).words[k].start;
const S0 = id => Ln(id).start - 0.04;
const C2 = id => Ln(id).captions[1].start - 0.04;
const END = TL.duration;
const K = {
  taller: C2(2), tallerW: Wd(2, 8), you: S0(3), r1: S0(4), r1act: Wd(4, 3), r2: S0(5), r2act: C2(5), step: S0(6), kept: C2(6),
  flash: S0(7), cut: C2(7), cutW: Wd(7, 7), nobody: S0(8), who: C2(8), every: S0(9), uncle: C2(9),
  out: S0(10), outW: Wd(10, 3), fires: S0(11), f1: Wd(11, 1), f2: Wd(11, 3), closer: S0(12), lens: S0(13), take: S0(14),
  on: S0(15), onW: Wd(15, 3), behind: S0(16), twist: S0(17), vest: S0(18), vestW: C2(18), ask: S0(19), loop: END - 0.72,
};
// flash strobes in the dark (his approach): the camera fires by itself
const STROBES = [K.f1, K.f2, K.closer + 0.25, Wd(12, 2), Wd(12, 4), K.lens + 0.1];
const light = t => (t < K.outW ? 1 : t < K.onW ? 0.1 : 1);
const strobe = t => { let v = 0; for (const s of STROBES) if (t >= s) v = Math.max(v, Math.exp(-(t - s) * 5)); return v; };
const shots = [];
const shot = (name, start, draw, meta) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.35, col = '255,250,240') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pulse = (ctx, t, t0, a = 0.35, k = 2.2) => { if (t < t0) return; const v = a * Math.exp(-(t - t0) * k); if (v < 0.01) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createRadialGradient(540, 960, 300, 540, 960, 1200); g.addColorStop(0, 'rgba(200,20,30,0)'); g.addColorStop(1, `rgba(200,20,30,${v})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const [HX, HY] = X.headPos();
const stage = (ctx, t, o = {}) => X.stage(ctx, t, { light: light(t), ...o });
// the LCD framing that keeps the family in and cuts his head off at the neck
const lcdFamily = (t, o = {}) => X.lcdStage(540, 570, 0.95, (x) => stage(x, t, o));

// 1. HOOK: the bright stage, the whole family; behind the couple a man so tall his head is above the backdrop. Head jerks at 0.3 s.
shot('hook', 0, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(590, 570, clamp(lt / 1.7)), lerp(1.36, 1.42, E.out(clamp(lt / 1.7))), t, { hand: 4 });
  stage(ctx, t, { tilt: E.outBack(clamp((t - 0.25) / 0.3)) * 0.18 });
}, {});
shot('closer', 1.7, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(540, 520, clamp(lt / 1.4)), lerp(1.75, 1.9, E.inOut(clamp(lt / 1.4))), t, { hand: 5, seed: 2 });
  stage(ctx, t, { tilt: 0.18 });
}, {});
// 2. But the man behind the couple is taller than the backdrop. — tilt up from the couple's shoulders (his hands) to his head
shot('tall', S0(2), (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 2.4));
  L4.cam(ctx, 540, lerp(780, 330, k), lerp(3.0, 2.5, k), t, { hand: 4, seed: 3, rot: -0.04 });
  stage(ctx, t, { tilt: 0.18 - 0.1 * k });
  pulse(ctx, t, K.tallerW, 0.25);
}, {});
// 3. You are the wedding photographer. — you from behind in the aisle, camera up, the stage ahead
shot('you', K.you, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1080, 1040, clamp(lt / 2)), lerp(1.05, 1.1, clamp(lt / 2)), t, { hand: 5, seed: 4 });
  stage(ctx, t, { inAisle: { row: 8, draw: (x) => X.photographer(x, 560, 2050, 860, 1, t, { flash: Math.exp(-Math.max(0, t - K.you - 0.9) * 6) * (t > K.you + 0.9 ? 1 : 0) }) } });
  flash(ctx, t, K.you + 0.9, 0.45, 0.3);
}, {});
// 4. Rule one: fit everyone in the family photo. — the note, then the LCD with every face boxed
shot('note1', K.r1, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'nBg', 0.08, (x) => { L4.cam(x, 540, 700, 1.3, t, { hand: 0 }); stage(x, t, {}); }, 1);
  L4.cam(ctx, 540, 950, lerp(1.0, 1.08, E.out(clamp(lt / 1.6))), t, { hand: 5, seed: 5, rot: -0.02 });
  X.note(ctx, t, { l1: K.r1 + 0.2, l2: 999 });
}, {});
shot('r1act', K.r1act, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'rBg', 0.08, (x) => { L4.cam(x, 540, 900, 1.6, t, { hand: 0 }); stage(x, t, {}); }, 1);
  L4.cam(ctx, 540, 1000, lerp(1.0, 1.05, clamp(lt / 2)), t, { hand: 5, seed: 6 });
  const n = Math.floor(clamp((t - K.r1act) / 1.6) * 10);
  const boxes = X.FAM.slice(0, n).map(f => { const z = 0.95, bx = (f.x - 540) * z + 380, by = (X.STAGE_FEET - f.h * 0.92 - 570) * z + 253; return [bx - 22, by - 22, 44, '#7dff7a']; });
  X.camBack(ctx, t, { screen: lcdFamily(t), boxes });
}, { capY: () => 1700 });
// 5. Rule two: never tell anyone to bend down. — note line 2, then his smiling head far above the backdrop, close
shot('note2', K.r2, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'nBg2', 0.08, (x) => { L4.cam(x, 540, 700, 1.3, t, { hand: 0 }); stage(x, t, {}); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.08, 1.14, E.out(clamp(lt / 1.6))), t, { hand: 5, seed: 7, rot: -0.02 });
  X.note(ctx, t, { l1: 0, l2: K.r2 + 0.15 });
}, {});
shot('r2act', K.r2act, (ctx, t, lt) => {
  L4.cam(ctx, HX, lerp(HY + 40, HY + 20, clamp(lt / 2)), lerp(5.2, 5.6, clamp(lt / 2.4)), t, { hand: 4, seed: 8, rot: 0.03 });
  stage(ctx, t, { tilt: 0.08 * Math.sin(t * 0.8) });
  pulse(ctx, t, K.r2act + 0.7, 0.22);
}, {});
// 6. You step back till they all fit. Rule one, kept. — you walking backwards down the aisle; then the LCD, all ten boxed
shot('step', K.step, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 2.2));
  L4.cam(ctx, 540, lerp(1000, 1060, k), lerp(1.25, 1.0, k), t, { hand: 5, seed: 9 });
  stage(ctx, t, { inAisle: { row: 8, draw: (x) => X.photographer(x, 560, lerp(1800, 2100, k), lerp(700, 900, k), 1, t) } });
}, {});
shot('kept', K.kept, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'kBg', 0.08, (x) => { L4.cam(x, 540, 900, 1.6, t, { hand: 0 }); stage(x, t, {}); }, 1);
  L4.cam(ctx, 540, 1000, lerp(1.0, 1.04, clamp(lt / 2)), t, { hand: 4, seed: 10 });
  const boxes = X.FAM.map(f => { const z = 0.95, bx = (f.x - 540) * z + 380, by = (X.STAGE_FEET - f.h * 0.92 - 570) * z + 253; return [bx - 22, by - 22, 44, '#7dff7a']; });
  X.camBack(ctx, t, { screen: lcdFamily(t), boxes, uiB: '[ 0412 ]  ALL IN' });
}, { capY: () => 1700 });
// 7. Flash. On your screen, his head is cut off. — flash pop, the photo on the LCD; push in to the top edge: a neck, no head
shot('flash', K.flash, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.cut) / 1.4));
  L4.blurLayer(ctx, 'fBg', 0.08, (x) => { L4.cam(x, 540, 900, 1.6, t, { hand: 0 }); stage(x, t, {}); }, 1);
  L4.cam(ctx, lerp(540, 520, k), lerp(1000, 800, k), lerp(1.0, 2.4, k), t, { hand: 4, seed: 11 });
  const boxes = t > K.cut ? [[380 - 40, -10, 80, '#ff4a3d']] : null;
  X.camBack(ctx, t, { screen: lcdFamily(t, { smile: true }), boxes, uiB: '[ 0413 ]', flashIcon: true });
  flash(ctx, t, K.flash + 0.05, 0.95, 0.4);
  pulse(ctx, t, K.cutW, 0.35);
}, { capY: () => 1700 });
// 8. And nobody in the family knows who he is. — the family turn and look up at him; then your face
shot('nobody', K.nobody, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.nobody - 0.3) / 1.0));
  L4.cam(ctx, 540, lerp(700, 640, clamp(lt / 2.4)), lerp(2.2, 2.35, clamp(lt / 2.4)), t, { hand: 4, seed: 12, rot: 0.03 });
  stage(ctx, t, { up: k, look: 0, famTilt: k * 0.5, smile: k < 0.5, tilt: 0.12 });
}, {});
shot('who', K.who, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.05, 1.12, clamp(lt / 1.8)), t, { hand: 4, seed: 13 });
  Wd8.myFace(ctx, t, { fear: 0.45, look: 0.5, rim: '#ffc890', light: 1, bg0: '#4a1512', bg1: '#1a0806', blink: (t - K.who) % 1.7 > 1.56 });
}, {});
// 9. Every photographer says it. "Uncle, bend down a little." — LCD with the headless man boxed in red; then up at him, he starts to bend
shot('every', K.every, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'eBg', 0.08, (x) => { L4.cam(x, 540, 900, 1.6, t, { hand: 0 }); stage(x, t, {}); }, 1);
  L4.cam(ctx, 540, 1000, lerp(1.0, 1.06, clamp(lt / 2)), t, { hand: 5, seed: 14 });
  X.camBack(ctx, t, { screen: lcdFamily(t), boxes: [[380 - 40, -10, 80, '#ff4a3d']] });
}, { capY: () => 1700 });
shot('uncle', K.uncle, (ctx, t, lt) => {
  const b = E.inOut(clamp((t - K.uncle - 1.2) / 2.0));
  L4.cam(ctx, 540, lerp(520, 470, clamp(lt / 3)), lerp(1.9, 2.1, clamp(lt / 3)), t, { hand: 4, seed: 15, rot: -0.05 });
  stage(ctx, t, { tilt: 0.12 + b * 0.5 });
}, {});
// 10. The lights go out. — wide; the chandeliers die on "out"
shot('out', K.out, (ctx, t, lt) => {
  L4.cam(ctx, 540, 640, lerp(1.3, 1.36, clamp(lt / 2)), t, { hand: 3, seed: 16 });
  stage(ctx, t, { tilt: 0.6 });
}, {});
// 11. Your flash fires by itself. — dark stage from your spot; each strobe shows the family frozen, his place behind them EMPTY
shot('fires', K.fires, (ctx, t, lt) => {
  L4.cam(ctx, 540, 700, 1.4, t, { hand: 3, seed: 17 });
  stage(ctx, t, { him: false, flashLight: strobe(t), smile: true });
}, {});
// 12. Every flash, he bends closer. — black, then each strobe: his bowed head on a long neck, nearer each time
shot('closer2', K.closer, (ctx, t, lt) => {
  ctx.fillStyle = '#03060a'; ctx.fillRect(-300, -300, 1680, 2520);
  L4.cam(ctx, 540, 960, 1.0, t, { hand: 4, seed: 18 });
  const n = STROBES.filter(s => s <= t && s >= K.closer).length;
  const st = strobe(t);
  const kk = [0.05, 0.3, 0.55, 0.75][Math.min(3, n)];
  ctx.save(); ctx.globalAlpha = 0.25 + 0.75 * st; X.headDown(ctx, t, { k: kk, flash: st, dx: [0, 40, -30, 10][Math.min(3, n)] }); ctx.restore();
}, {});
// 13. His face stops at your lens. — through the lens ring, his grin fills the glass
shot('lens', K.lens, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.lens + 0.1, 14, 0.4);
  ctx.fillStyle = '#03060a'; ctx.fillRect(-300, -300, 1680, 2520);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.08, clamp(lt / 2.4)), t, { hand: 3, seed: 19, sx, sy });
  X.headDown(ctx, t, { k: 1, flash: 0.35 + 0.65 * strobe(t), rot: 0.06 });
  X.lensRing(ctx, 1);
  pulse(ctx, t, K.lens + 0.1, 0.4, 1.6);
}, { capY: () => 1700 });
// 14. His long hands take your camera.
shot('take', K.take, (ctx, t, lt) => {
  L4.cam(ctx, 540, 960, lerp(1.0, 1.06, clamp(lt / 2.2)), t, { hand: 4, seed: 20 });
  X.takeCam(ctx, t, { k: clamp((t - K.take) / 2.0) });
}, {});
// 15. The lights come back on. — smash to the bright stage, family smiling; the camera low on the family
shot('on', K.on, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(820, 800, clamp(lt / 2)), lerp(1.9, 2.0, clamp(lt / 2)), t, { hand: 4, seed: 21 });
  stage(ctx, t, { you: true, h: 860, smile: true });
  flash(ctx, t, K.onW, 0.85, 0.3);
}, {});
// 16. You're standing behind the couple. — tilt up the khaki vest to YOUR face above the backdrop
shot('behind', K.behind, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.8));
  L4.cam(ctx, 540, lerp(640, 260, k), lerp(2.6, 3.2, k), t, { hand: 4, seed: 22, rot: 0.04 });
  stage(ctx, t, { you: true, h: 860, smile: true });
}, {});
// 17. You're in every photo now. — the LCD gallery fills: you behind the couple in every frame
shot('twist', K.twist, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'gBg', 0.08, (x) => { L4.cam(x, 540, 900, 1.6, t, { hand: 0 }); stage(x, t, { you: true, h: 860 }); }, 1);
  L4.cam(ctx, 540, 1000, lerp(1.0, 1.1, E.out(clamp(lt / 2))), t, { hand: 4, seed: 23 });
  X.camBack(ctx, t, { screen: (c, sw, sh) => X.gallery(c, sw, sh, t, { k: clamp((t - K.twist) / 1.3) }), uiL: 'PLAYBACK', uiB: '[ 1 / 9,999 ]' });
  flash(ctx, t, K.twist, 0.6, 0.3); pulse(ctx, t, K.twist + 0.1, 0.3);
}, { capY: () => 1700 });
// 18-19. He takes the photos in your vest. Which rule would you break? — from the stage: him in the aisle in your vest, your camera, flash
shot('vest', K.vest, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 6));
  L4.cam(ctx, lerp(540, 560, k), lerp(820, 760, k), lerp(1.0, 1.12, k), t, { hand: 5, seed: 24, rot: lerp(0.04, 0.07, k) });
  const bg = ctx.createLinearGradient(0, 0, 0, 1920); bg.addColorStop(0, '#5e1d16'); bg.addColorStop(0.55, '#3a1410'); bg.addColorStop(1, '#1c0a08'); ctx.fillStyle = bg; ctx.fillRect(-300, -300, 1680, 2520);
  for (let i = 0; i < 40; i++) D.glow(ctx, D.hash(i * 3.1) * 1300 - 110, D.hash(i * 5.7) * 900 + 100, 30 + D.hash(i) * 50, 'rgba(255,196,120,A)', 0.35 + 0.2 * Math.sin(t * 2 + i));
  for (let j = 0; j < 4; j++) for (let c = 0; c < 8; c++) { const y = 1350 + j * 140, x = 60 + c * 135 + (j % 2) * 40; ctx.fillStyle = '#e8dccb'; D.rrect(ctx, x, y, 90, 110, 14); ctx.fill(); ctx.fillStyle = '#c98f2c'; ctx.fillRect(x, y + 40, 90, 14); }
  X.tall(ctx, 560, 2050, 1900, t, { vest: true, hands: 'camera', cam: false, tilt: -0.08 + 0.05 * Math.sin(t * 0.9) });
  const fl = [K.vestW + 0.3, K.ask + 0.8, K.ask + 2.2].reduce((v, s) => t >= s ? Math.max(v, Math.exp(-(t - s) * 6)) : v, 0);
  D.glow(ctx, 560, 2050 - 19 * 71, 300 * fl + 1, 'rgba(240,248,255,A)', fl);
  flash(ctx, t, K.vestW + 0.3, 0.5, 0.25);
  pulse(ctx, t, K.vest + 0.2, 0.25);
}, { capY: (lt) => (lt + K.vest >= K.ask ? 1400 : 1640) });
// loop: back to the frame-1 picture so the replay is seamless
shot('loop', K.loop, (ctx, t, lt) => {
  L4.cam(ctx, 540, 590, 1.36, t, { hand: 4 });
  X.stage(ctx, t, { light: 1 });
}, { captions: false });

function post(ctx, canvas, t, cur) {
  const lt = light(t);
  L4.bloom(ctx, canvas, lt > 0.5 ? 0.3 : 0.22);
  L4.grade(ctx, lt > 0.5 ? '#ff9a3c' : '#3c7aa8', 0.05, ['lens', 'closer2'].includes(cur.name) ? 0.7 : 0.5);
  if (lt > 0.5 && cur.meta.captions !== false) { const cy = (cur.meta.capY && cur.meta.capY(t - cur.start)) || 1530; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, cy - 190, 0, cy + 150); g.addColorStop(0, 'rgba(14,5,6,0)'); g.addColorStop(0.5, 'rgba(14,5,6,0.42)'); g.addColorStop(1, 'rgba(14,5,6,0)'); ctx.fillStyle = g; ctx.fillRect(0, cy - 190, W, 340); ctx.restore(); }
  for (const [t0, dir] of [[K.out, 1], [K.lens, -1], [K.on, 1], [K.twist, -1], [K.vest, 1]]) { const k = 1 - clamp((t - t0) / 0.14); if (t >= t0 && k > 0) L4.whip(ctx, canvas, k, dir); }
}
function overlay(ctx, t, cur) {
  if (t < 1.7) {
    const a = clamp(t / 0.15) * clamp((1.7 - t) / 0.15);
    ctx.save(); ctx.globalAlpha = 0.35 * a; const g = ctx.createLinearGradient(0, 120, 0, 360); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(20,6,4,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 120, W, 240); ctx.restore();
    L4.title(ctx, 'Too tall for the family photo.', 540, 262, 64, '#fbf6ee', a, true);
  }
  if (t >= K.ask && t < K.loop) {
    const a = clamp((t - K.ask - 0.3) / 0.25) * clamp((K.loop - t) / 0.2);
    ctx.save(); ctx.globalAlpha = 0.75 * clamp((t - K.ask) / 0.3) * clamp((K.loop - t) / 0.2); const gb = ctx.createLinearGradient(0, 1300, 0, 1920); gb.addColorStop(0, 'rgba(10,4,4,0)'); gb.addColorStop(0.1, 'rgba(10,4,4,0.85)'); gb.addColorStop(1, 'rgba(10,4,4,0.95)'); ctx.fillStyle = gb; ctx.fillRect(0, 1300, W, 620); ctx.restore();
    L4.title(ctx, 'A · leave him out', 540, 1590, 66, '#ffb84a', a);
    L4.title(ctx, 'B · tell him to bend', 540, 1685, 66, '#ff4a3d', a);
    L4.title(ctx, 'Just type A or B', 540, 1790, 40, '#fbf6ee', a * 0.85, true);
  }
}
function cover(ctx, t) {
  ctx.save(); L4.cam(ctx, 540, 640, 1.34, 0, { hand: 0 });
  X.stage(ctx, 3, { light: 1, tilt: 0.16 });
  ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  L4.bloom(ctx, ctx.canvas, 0.32); L4.grade(ctx, '#ff9a3c', 0.05, 0.55);
  const g = ctx.createLinearGradient(0, 1300, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.85)'); ctx.fillStyle = g; ctx.fillRect(0, 1300, W, 620);
  L4.title(ctx, 'Too tall for', 540, 1530, 112, '#fbf6ee');
  L4.title(ctx, 'the family photo.', 540, 1655, 112, '#ff4a3d');
  L4.title(ctx, 'NIGHT SHIFT · season finale', 540, 1770, 44, '#ffb84a', 0.95, true);
  L4.grain(ctx, 0.5, 0.06);
}
return { look: 'v4', shots, K, post, overlay, cover, capY: 1530, hudState: () => ({}) };
};
