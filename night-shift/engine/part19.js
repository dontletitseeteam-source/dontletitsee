// NIGHT SHIFT S3 Ep 3 "The sangeet dance floor" (NOW YOU CAN'T STOP DANCING). VOICED (ElevenLabs subscription back 2026-12-06:
// eleven_v4, Jack). v5 recipe: a place everyone has been to (the sangeet), its most familiar figure made wrong in outline (the
// dancer in the middle of the floor whose knees bend BACKWARDS and who dances taller every song), the place's own ritual as the
// trap (the aunties' "one last song!" — every DJ plays it), twist <= 5 words about "you" ("Now you can't stop dancing." — your
// knees bend backwards and he is at your mixer). Bright pink-gold hall + LED floor held until the lights go out at ~35 s.
const D = require('./draw');
const Sg = require('./sets_sangeet');
const Wd8 = require('./sets_wedding');
const L4 = require('./look4');
const { W, H, clamp, lerp, E, shake, inv } = D;

module.exports = function build(TL) {
const Ln = id => TL.lines[id - 1];
const Wd = (id, k) => Ln(id).words[k].start;
const S0 = id => Ln(id).start - 0.04;
const C2 = id => Ln(id).captions[1].start - 0.04;
const END = TL.duration;
const K = {
  crowd: Wd(1, 2) - 0.04, one: Wd(1, 5) - 0.04, knees: Wd(1, 8) - 0.04, bendW: Wd(1, 9),
  dj: S0(2), note1: S0(3), r1act: Wd(3, 2) - 0.04, note2: S0(4), r2act: Wd(4, 2) - 0.04, lastW: Wd(4, 4),
  song: S0(5), play: C2(5), kept: Wd(5, 7) - 0.04, taller: S0(6), tallW: Wd(6, 5), lights: S0(7), fairyW: Wd(7, 5),
  nobody: S0(8), whose: C2(8), midnight: S0(9), aunties: Wd(9, 1) - 0.04, shoutW: Wd(9, 4),
  every: S0(10), press: C2(10), pressW: Wd(10, 6), broken: Wd(10, 7) - 0.04, brokenW: Wd(10, 9),
  out: S0(11), outW: Wd(11, 2), dark: S0(12), clickW: Wd(12, 7), grab: S0(13), handsW: Wd(13, 1), liftW: Wd(13, 3),
  back: S0(14), backW: Wd(14, 2), middle: S0(15), middleW: Wd(15, 3), yours: S0(16), yourBendW: Wd(16, 2),
  cant: S0(17), cantW: Wd(17, 3), mixer: S0(18), playingW: Wd(18, 5), ask: S0(19), loop: END - 0.72,
};
const dark = t => t >= K.outW + 0.3 && t < K.backW;
const shots = [];
const shot = (name, start, draw, meta) => shots.push({ name, start, draw, meta });
const flash = (ctx, t, t0, a = 0.7, d = 0.35, col = '255,240,250') => { if (t < t0 || t > t0 + d) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = `rgba(${col},${a * (1 - (t - t0) / d)})`; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const pulse = (ctx, t, t0, a = 0.35, k = 2.2) => { if (t < t0) return; const v = a * Math.exp(-(t - t0) * k); if (v < 0.01) return; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createRadialGradient(540, 960, 300, 540, 960, 1200); g.addColorStop(0, 'rgba(200,20,30,0)'); g.addColorStop(1, `rgba(200,20,30,${v})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore(); };
const beatZ = (t, a = 0.012) => 1 + a * Sg.beatK(t);
const pinkBg = (x) => { for (let i = 0; i < 26; i++) D.glow(x, D.hash(i * 3.1) * 1300 - 110, D.hash(i * 5.7) * 900 + 60, 34 + D.hash(i) * 40, 'rgba(255,230,170,A)', 0.5); };
// knees snap backwards within the first half second (movement within 0.5 s)
const hookRev = t => E.outBack(clamp((t - 0.12) / 0.35));
const HIM = (o = {}) => ({ x: 540, y: 1520, h: 1000, ...o });
// your hand pressing the play button (POV)
const pressHand = (ctx, x, y) => { ctx.save(); ctx.translate(x, y); ctx.rotate(-0.35); ctx.fillStyle = '#f2ede4'; ctx.fillRect(-90, 380, 200, 900); ctx.fillStyle = '#9a6440'; ctx.beginPath(); ctx.ellipse(10, 230, 95, 130, 0, 0, Math.PI * 2); ctx.fill(); ctx.strokeStyle = '#9a6440'; ctx.lineCap = 'round'; ctx.lineWidth = 42; ctx.beginPath(); ctx.moveTo(-10, 150); ctx.lineTo(-10, 0); ctx.stroke(); for (const f of [40, 80]) { ctx.beginPath(); ctx.moveTo(f, 170); ctx.lineTo(f + 10, 260); ctx.stroke(); } ctx.restore(); };

// 1. HOOK: the bright sangeet floor, the dancer in the middle, his knees snapping backwards on the first beat.
shot('hook', 0, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1040, 1000, clamp(lt / 1.7)), lerp(1.0, 1.07, E.out(clamp(lt / 1.7))) * beatZ(t), t, { hand: 4 });
  Sg.floor(ctx, t, { him: HIM({ rev: hookRev(t) }) });
}, {});
// Everyone is dancing. — wider, sideways dolly over the crowd; he is in the middle of them
shot('crowd', K.crowd, (ctx, t, lt) => {
  L4.cam(ctx, lerp(440, 640, E.inOut(clamp(lt / 1.8))), 1080, 0.98 * beatZ(t), t, { hand: 5, seed: 2 });
  Sg.floor(ctx, t, { him: HIM() });
}, {});
// But one dancer's — push in on him
shot('one', K.one, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.2));
  L4.cam(ctx, 540, lerp(1000, 1080, k), lerp(1.1, 1.55, k), t, { hand: 4, seed: 3 });
  Sg.floor(ctx, t, { him: HIM() });
}, {});
// knees bend backwards. — floor level: his legs, the knees snap the wrong way on "bend"
shot('knees', K.knees, (ctx, t, lt) => {
  const r = E.outBack(clamp((t - K.bendW) / 0.3));
  const [sx, sy] = shake(t, K.bendW + 0.2, 12, 0.35);
  L4.cam(ctx, 540, 960, lerp(1.02, 1.08, clamp(lt / 1.8)), t, { hand: 4, seed: 4, sx, sy });
  Sg.legs(ctx, t, { who: 'him', rev: lerp(0.1, 1, r) });
  pulse(ctx, t, K.bendW + 0.2, 0.3);
}, {});
// 2. You're the DJ. — your face, headphones on, the hall glowing pink behind you
shot('dj', K.dj, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.0, 1.06, clamp(lt / 1.6)) * beatZ(t, 0.008), t, { hand: 4, seed: 5 });
  Wd8.myFace(ctx, t, { fear: 0.05, look: 0.3, rim: '#ffd0f0', light: 1, bg0: '#ffc0dc', bg1: '#d8307a', behind: pinkBg });
  Sg.headphones(ctx, 1);
}, { capY: () => 1420 });
// 3. Rule one: play every request. — the sticky note on the console
shot('note1', K.note1, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'sgN1', 0.08, (x) => { L4.cam(x, 540, 1000, 1.3, t, { hand: 0 }); Sg.floor(x, t, { him: HIM() }); }, 1);
  L4.cam(ctx, 540, 950, lerp(1.0, 1.08, E.out(clamp(lt / 1.6))), t, { hand: 5, seed: 6, rot: -0.02 });
  Sg.note(ctx, t, { l1: K.note1 + 0.2, l2: 999 });
}, {});
shot('r1act', K.r1act, (ctx, t, lt) => {
  const k = clamp((t - K.r1act) / 1.6);
  L4.cam(ctx, 560, 1300, lerp(1.0, 1.1, k), t, { hand: 4, seed: 7 });
  Sg.console_(ctx, t, { fader: Math.sin(t * 3) * 0.5 + 0.5, phone: { reqs: ['play kala chashma', 'bhangra pls!!', 'dhol jageero da', 'something punjabi'] } });
  Sg.myHands(ctx, t, {});
}, { capY: () => 960 });
// Rule two: never play one last song. — note line 2, then the phone: a red request
shot('note2', K.note2, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'sgN2', 0.08, (x) => { L4.cam(x, 540, 1000, 1.3, t, { hand: 0 }); Sg.floor(x, t, { him: HIM() }); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.08, 1.14, E.out(clamp(lt / 1.6))), t, { hand: 5, seed: 8, rot: -0.02 });
  Sg.note(ctx, t, { l1: 0, l2: K.note2 + 0.15 });
}, {});
shot('r2act', K.r2act, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'sgR2', 0.08, (x) => { L4.cam(x, 560, 1300, 1.0, t, { hand: 0 }); Sg.console_(x, t, { phone: false }); }, 1);
  L4.cam(ctx, 540, 960, lerp(1.0, 1.1, clamp(lt / 1.6)), t, { hand: 4, seed: 9 });
  const n = 2 + (t > K.lastW ? 1 : 0);
  Sg.phone(ctx, t, { x: 540, y: 800, s: 2.6, rot: -0.06, time: '9:12', reqs: ['bhangra pls!!', 'dhol jageero da', 'ONE LAST SONG'].slice(0, n), redFrom: 2 });
  pulse(ctx, t, K.lastW + 0.3, 0.25);
}, { capY: () => 1640 });
// 5. Song after song, you play every request. Rule one, kept. — the floor going, colours cutting on the beat
shot('song', K.song, (ctx, t, lt) => {
  L4.cam(ctx, lerp(600, 480, clamp(lt / 1.4)), 1060, 1.02 * beatZ(t, 0.02), t, { hand: 6, seed: 10, rot: Math.sin(t * 1.5) * 0.02 });
  Sg.floor(ctx, t, { him: HIM({ h: 1040 }) });
}, {});
shot('play', K.play, (ctx, t, lt) => {
  L4.cam(ctx, 560, 1300, lerp(1.05, 1.12, clamp(lt / 1.8)), t, { hand: 4, seed: 11 });
  Sg.console_(ctx, t, { fader: (Math.floor(t / Sg.BEAT) % 2) * 0.8, phone: { time: '10:47', reqs: ['dhol jageero da', 'something punjabi', 'london thumakda', 'one more!!'] } });
  Sg.myHands(ctx, t, {});
}, { capY: () => 960 });
shot('kept', K.kept, (ctx, t, lt) => {
  L4.cam(ctx, 540, 1060, lerp(1.0, 0.96, clamp(lt / 1.6)) * beatZ(t, 0.02), t, { hand: 5, seed: 12 });
  Sg.floor(ctx, t, { him: HIM({ h: 1080 }), clap: true });
}, {});
// 6. But every song, he dances taller. — locked wide; he grows in jerks on the beat, snap on "taller"
shot('taller', K.taller, (ctx, t, lt) => {
  const grow = Math.floor(clamp((t - K.taller) / (K.tallW + 0.3 - K.taller)) * 4) / 4;
  const h = lerp(1080, 1330, E.outBack(clamp((t - K.tallW - 0.1) / 0.3)) * 0.5 + grow * 0.5);
  const [sx, sy] = shake(t, K.tallW + 0.2, 10, 0.35);
  L4.cam(ctx, 540, 1000, 0.94, t, { hand: 3, seed: 13, sx, sy });
  Sg.floor(ctx, t, { him: HIM({ h, y: 1540 }) });
  pulse(ctx, t, K.tallW + 0.25, 0.28);
}, {});
// 7. His head is in the fairy lights now. — tilt up to his head among the bulbs
shot('lights', K.lights, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.6));
  L4.cam(ctx, 540, lerp(1150, 900, k), lerp(1.0, 1.08, k), t, { hand: 4, seed: 14, rot: 0.03 });
  Sg.headLights(ctx, t, { grin: 0.5 + 0.4 * k });
  pulse(ctx, t, K.fairyW + 0.2, 0.25);
}, { capY: () => 1640 });
// 8. And nobody knows whose side he's from. — the crowd stops and stares; then your face
shot('nobody', K.nobody, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1060, 1000, clamp(lt / 1.8)), lerp(0.98, 1.06, clamp(lt / 1.8)), t, { hand: 4, seed: 15 });
  Sg.floor(ctx, t, { him: HIM({ h: 1360, y: 1540 }), stare: true });
}, {});
shot('whose', K.whose, (ctx, t, lt) => {
  L4.cam(ctx, 560, 960, lerp(1.05, 1.12, clamp(lt / 1.8)), t, { hand: 4, seed: 16 });
  Wd8.myFace(ctx, t, { fear: 0.55, look: -0.5, rim: '#ffd0f0', light: 1, bg0: '#ffb0d0', bg1: '#b02068', blink: (t - K.whose) % 1.7 > 1.56, behind: pinkBg });
  Sg.headphones(ctx, 1);
}, { capY: () => 1420 });
// 9. Midnight. — the phone on the console: 12:00 (the only time in the episode). The aunties shout: one last song!
shot('midnight', K.midnight, (ctx, t, lt) => {
  L4.blurLayer(ctx, 'sgM', 0.08, (x) => { L4.cam(x, 560, 1300, 1.0, t, { hand: 0 }); Sg.console_(x, t, { phone: false }); }, 1);
  L4.cam(ctx, 540, 900, lerp(1.0, 1.08, E.out(clamp(lt / 1.0))), t, { hand: 4, seed: 17 });
  Sg.phone(ctx, t, { x: 540, y: 820, s: 2.6, rot: 0.04, time: '12:00', reqs: ['ONE LAST SONG', 'ONE LAST SONG!!', 'ONE LAST SONG'], redFrom: 0 });
}, { capY: () => 1640 });
shot('aunties', K.aunties, (ctx, t, lt) => {
  const [sx, sy] = shake(t, K.shoutW, 9, 0.5);
  L4.cam(ctx, 540, lerp(1060, 1020, clamp(lt / 2)), lerp(1.0, 1.08, clamp(lt / 2)), t, { hand: 5, seed: 18, sx, sy });
  Sg.aunties(ctx, t, { shout: K.shoutW - 0.1 });
}, { capY: () => 1700 });
// 10. Every DJ does it. You press play. Rule two, broken.
shot('every', K.every, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.every) / (K.pressW - K.every)));
  L4.cam(ctx, 540, lerp(1360, 1480, k), lerp(1.1, 1.5, k), t, { hand: 4, seed: 19 });
  Sg.console_(ctx, t, { phone: { time: '12:00', reqs: ['ONE LAST SONG', 'ONE LAST SONG!!'], redFrom: 0 } });
  pressHand(ctx, lerp(900, 545, k), lerp(1950, 1560, k));
}, { capY: () => 1000 });
shot('press', K.press, (ctx, t, lt) => {
  const p = clamp((t - K.pressW) / 0.15);
  const [sx, sy] = shake(t, K.pressW, 8, 0.3);
  L4.cam(ctx, 540, 1540, 1.6, t, { hand: 3, seed: 20, sx, sy });
  Sg.console_(ctx, t, { play: p, phone: false });
  pressHand(ctx, 545, 1560 + p * 10);
  flash(ctx, t, K.pressW, 0.55, 0.3, '200,255,220');
}, { capY: () => 1150 });
shot('broken', K.broken, (ctx, t, lt) => {
  const k = E.inOut(clamp((t - K.brokenW) / 0.5));
  L4.cam(ctx, 540, lerp(1000, 900, k), lerp(1.0, 1.25, k), t, { hand: 4, seed: 21 });
  Sg.floor(ctx, t, { him: HIM({ h: 1360, y: 1540, grin: 0.5 + 0.5 * k, tilt: -0.2 * k }), stare: true });
  pulse(ctx, t, K.brokenW, 0.35);
}, {});
// 11. The lights go out. — the fairy lights pop out string by string, the floor dies
shot('out', K.out, (ctx, t, lt) => {
  const l = 1 - E.in(clamp((t - K.outW) / 0.35));
  L4.cam(ctx, 540, 1000, 1.0, t, { hand: 3, seed: 22 });
  Sg.floor(ctx, t, { him: HIM({ h: 1360, y: 1540, grin: 1 }), stare: true, light: l, popAt: K.outW - 0.15, glow: 0.1 });
}, {});
// 12. In the dark, you hear his knees click closer. — only the floor's last glow; his backwards knees coming at you
shot('dark', K.dark, (ctx, t, lt) => {
  const k = clamp((t - K.dark) / (K.grab - K.dark));
  const [sx, sy] = shake(t, K.clickW, 12, 0.4);
  L4.cam(ctx, 540, lerp(1000, 1150, k), lerp(1.0, 1.5, E.in(k)), t, { hand: 5, seed: 23, sx, sy });
  Sg.floor(ctx, t, { him: HIM({ h: lerp(1360, 1500, k), y: lerp(1540, 1800, k), lt: 0.12, arms: 'reach', grin: 1 }), light: 0, glow: 0.14 + 0.08 * Sg.beatK(t * 2), crowd: 0, slow: true });
  pulse(ctx, t, K.clickW, 0.3);
}, {});
// 13. Cold hands lift yours off the mixer. — POV down at the console in the dark; grey hands close on your wrists, lift
shot('grab', K.grab, (ctx, t, lt) => {
  const g = clamp((t - K.handsW) / 0.5), lift = E.inOut(clamp((t - K.liftW) / 0.9));
  const [sx, sy] = shake(t, K.liftW, 10, 0.5);
  L4.cam(ctx, 560, 1300, 1.0, t, { hand: 5, seed: 24, sx, sy });
  Sg.console_(ctx, t, { light: 0.12, phone: false });
  Sg.myHands(ctx, t, { grab: g, lift });
  pulse(ctx, t, K.liftW + 0.2, 0.3);
}, { capY: () => 900 });
// 14. The lights come back. — flash to bright: the crowd in a ring, someone dancing in the middle
shot('back', K.back, (ctx, t, lt) => {
  if (t < K.backW) { ctx.fillStyle = '#0c040c'; ctx.fillRect(-500, -500, 2080, 2920); return; }
  L4.cam(ctx, 540, 1040, lerp(0.95, 1.0, clamp((t - K.backW) / 0.8)), t, { hand: 4, seed: 25 });
  Sg.floor(ctx, t, { you: { h: 760, y: 1520, rev: 0 }, clap: true, slow: true });
  flash(ctx, t, K.backW, 0.85, 0.3);
}, {});
// 15. You're in the middle of the floor. — push in: it's YOU, white kurta, dancing
shot('middle', K.middle, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 1.6));
  L4.cam(ctx, 540, lerp(1100, 1060, k), lerp(1.05, 1.45, k), t, { hand: 4, seed: 26 });
  Sg.floor(ctx, t, { you: { h: 760, y: 1520, rev: 0 }, clap: true, slow: true });
}, {});
// 16. Your knees bend backwards. — your legs, white pyjama, the knees snap the wrong way
shot('yours', K.yours, (ctx, t, lt) => {
  const r = E.outBack(clamp((t - K.yourBendW) / 0.3));
  const [sx, sy] = shake(t, K.yourBendW + 0.2, 12, 0.35);
  L4.cam(ctx, 540, 960, lerp(1.02, 1.08, clamp(lt / 1.6)), t, { hand: 4, seed: 27, sx, sy });
  Sg.legs(ctx, t, { who: 'you', rev: lerp(0, 1, r) });
  pulse(ctx, t, K.yourBendW + 0.2, 0.3);
}, {});
// 17. Now you can't stop dancing. — your face, terrified, bouncing on the beat
shot('cant', K.cant, (ctx, t, lt) => {
  const b = Sg.beatK(t);
  L4.cam(ctx, 560, 960 - b * 30, lerp(1.05, 1.15, clamp(lt / 1.8)), t, { hand: 6, seed: 28, rot: Math.sin(t / Sg.BEAT * Math.PI) * 0.05 });
  Wd8.myFace(ctx, t, { fear: 1, look: Math.sin(t * 3) * 0.6, rim: '#ffd0f0', light: 1, bg0: '#ff9ac8', bg1: '#8a1a5a', behind: pinkBg });
  flash(ctx, t, K.cant, 0.5, 0.25); pulse(ctx, t, K.cantW, 0.3);
}, { capY: () => 1420 });
// 18. And he's at the mixer, playing one last song. — the booth from the floor: him folded over your decks, grinning
shot('mixer', K.mixer, (ctx, t, lt) => {
  const k = E.inOut(clamp(lt / 2.5));
  L4.cam(ctx, 540, lerp(1150, 1000, k), lerp(0.95, 1.1, k), t, { hand: 4, seed: 29 });
  Sg.boothFront(ctx, t, { play: t > K.playingW ? Sg.beatK(t) : 0, grin: 0.7 + 0.3 * k });
}, { capY: () => 1800 });
// 19. Which rule would you break? — hold on him at the decks; A/B over the shot
shot('ask', K.ask, (ctx, t, lt) => {
  L4.cam(ctx, 540, lerp(1000, 900, clamp(lt / 3)), lerp(1.1, 1.3, clamp(lt / 3)), t, { hand: 4, seed: 30 });
  Sg.boothFront(ctx, t, { play: Sg.beatK(t), grin: 1 });
}, { capY: () => 1420 });
// loop: back to the frame-1 picture so the replay is seamless
shot('loop', K.loop, (ctx, t, lt) => {
  L4.cam(ctx, 540, 1040, 1.0, t, { hand: 4 });
  Sg.floor(ctx, t, { him: HIM({ rev: 0.1 }) });
}, { captions: false });

function post(ctx, canvas, t, cur) {
  const dk = dark(t) || ['dark', 'grab'].includes(cur.name) || (cur.name === 'back' && t < K.backW);
  L4.bloom(ctx, canvas, dk ? 0.22 : 0.3);
  L4.grade(ctx, dk ? '#5a1a6a' : '#ff8ac0', 0.05, dk ? 0.72 : 0.45);
  if (cur.meta.captions !== false) { const cy = (cur.meta.capY && cur.meta.capY(t - cur.start)) || 1530; ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); const g = ctx.createLinearGradient(0, cy - 190, 0, cy + 150); g.addColorStop(0, 'rgba(20,4,14,0)'); g.addColorStop(0.5, `rgba(20,4,14,${dk ? 0.3 : 0.45})`); g.addColorStop(1, 'rgba(20,4,14,0)'); ctx.fillStyle = g; ctx.fillRect(0, cy - 190, W, 340); ctx.restore(); }
  for (const [t0, dir] of [[K.knees, 1], [K.dj, -1], [K.lights, 1], [K.aunties, -1], [K.broken, 1], [K.yours, -1], [K.cant, 1], [K.mixer, -1]]) { const k = 1 - clamp((t - t0) / 0.14); if (t >= t0 && k > 0) L4.whip(ctx, canvas, k, dir); }
}
function overlay(ctx, t, cur) {
  if (t < 1.7) {
    const a = clamp(t / 0.15) * clamp((1.7 - t) / 0.15);
    ctx.save(); ctx.globalAlpha = 0.35 * a; const g = ctx.createLinearGradient(0, 120, 0, 360); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, 'rgba(40,6,24,1)'); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.fillRect(0, 120, W, 240); ctx.restore();
    L4.title(ctx, 'His knees bent backwards.', 540, 262, 64, '#fbf6ee', a, true);
  }
  if (t >= K.ask && t < K.loop) {
    const a = clamp((t - K.ask - 0.3) / 0.25) * clamp((K.loop - t) / 0.2);
    ctx.save(); ctx.globalAlpha = 0.75 * clamp((t - K.ask) / 0.3) * clamp((K.loop - t) / 0.2); const gb = ctx.createLinearGradient(0, 1300, 0, 1920); gb.addColorStop(0, 'rgba(14,2,10,0)'); gb.addColorStop(0.1, 'rgba(14,2,10,0.85)'); gb.addColorStop(1, 'rgba(14,2,10,0.95)'); ctx.fillStyle = gb; ctx.fillRect(0, 1300, W, 620); ctx.restore();
    L4.title(ctx, 'A · refuse a request', 540, 1590, 66, '#ffb84a', a);
    L4.title(ctx, 'B · play one last song', 540, 1685, 66, '#ff4a3d', a);
    L4.title(ctx, 'Just type A or B', 540, 1790, 40, '#fbf6ee', a * 0.85, true);
  }
}
function cover(ctx, t) {
  ctx.save(); L4.cam(ctx, 540, 1000, 1.08, 0, { hand: 0 });
  Sg.floor(ctx, 0.3, { him: HIM({ h: 1120, y: 1500, rev: 1, grin: 0.9 }) });
  ctx.restore(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  L4.bloom(ctx, ctx.canvas, 0.3); L4.grade(ctx, '#ff8ac0', 0.05, 0.5);
  const g = ctx.createLinearGradient(0, 1300, 0, 1920); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,0.85)'); ctx.fillStyle = g; ctx.fillRect(0, 1300, W, 620);
  L4.title(ctx, 'His knees bent', 540, 1530, 112, '#fbf6ee');
  L4.title(ctx, 'backwards.', 540, 1655, 112, '#ff4a3d');
  L4.title(ctx, 'NIGHT SHIFT · the sangeet dance floor', 540, 1770, 44, '#ffb84a', 0.95, true);
  L4.grain(ctx, 0.5, 0.06);
}
return { look: 'v4', shots, K, post, overlay, cover, capY: 1530, hudState: () => ({}) };
};
