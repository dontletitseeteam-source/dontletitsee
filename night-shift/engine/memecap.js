// MEME EDIT layer (P1/P5): bold white captions with a thick black outline (1-3 words, yellow key word, red threat word), pop-in,
// plus drawn stickers (no emoji font here, everything is drawn): red circle + arrow, a game pad, a "DAY 21" calendar, HUSS pops,
// a pause icon, a character name card, a skull, the A/B question card. No logos or UI from any real game.
const D = require('./draw');
const { W, H, clamp, lerp, E, hash } = D;

function caption(ctx, text, lt, o = {}) {
  const size = o.size || 96, cy = o.y || 1380, maxW = 940;
  const words = D.parseMarkup(text).map(w => ({ ...w, col: w.col === D.C.lime ? '#ffe14a' : w.col === D.C.red ? '#ff3b3b' : '#ffffff' }));
  ctx.save(); ctx.font = `${size}px Mont900`; ctx.textBaseline = 'middle';
  const space = size * 0.26, lines = []; let line = [], lw = 0;
  for (const w of words) {
    const ww = ctx.measureText(w.w).width; const add = (line.length && !w.join ? space : 0) + ww;
    if (line.length && lw + add > maxW && !w.join) { lines.push({ line, lw }); line = []; lw = 0; }
    line.push({ ...w, ww }); lw += (line.length > 1 && !w.join ? space : 0) + ww;
  }
  if (line.length) lines.push({ line, lw });
  const k = clamp(lt / 0.14), sc = lerp(1.35, 1, E.outBack(k)), rot = (o.rot ?? ((hash(text.length * 3.7) - 0.5) * 0.06)) * (1 - 0.5 * k);
  ctx.translate(540, cy); ctx.rotate(rot); ctx.scale(sc, sc); ctx.globalAlpha = clamp(lt / 0.04);
  const lh = size * 1.1, y0 = -((lines.length - 1) * lh) / 2;
  lines.forEach(({ line, lw }, li) => {
    let x = -lw / 2; const y = y0 + li * lh;
    line.forEach((w, i) => {
      if (i && !w.join) x += space;
      ctx.lineJoin = 'round'; ctx.miterLimit = 2;
      ctx.lineWidth = size * 0.22; ctx.strokeStyle = '#000000'; ctx.strokeText(w.w, x, y + size * 0.05);
      ctx.strokeText(w.w, x, y);
      ctx.fillStyle = w.col; ctx.fillText(w.w, x, y);
      x += w.ww;
    });
  });
  ctx.restore();
}

// hand-drawn red circle (draws on over 0.25 s) + arrow pointing at it from (ax, ay)
function circle(ctx, x, y, rx, ry, lt, o = {}) {
  const k = E.out(clamp(lt / 0.28)); if (k <= 0) return;
  ctx.save(); ctx.strokeStyle = o.col || '#ff2a2a'; ctx.lineWidth = o.w || 14; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.shadowColor = 'rgba(0,0,0,0.5)'; ctx.shadowBlur = 8;
  ctx.beginPath();
  const n = 48, end = Math.floor(n * 1.12 * k);
  for (let i = 0; i <= end; i++) {
    const a = -Math.PI * 0.7 + (i / n) * Math.PI * 2, wob = 1 + 0.05 * Math.sin(i * 0.7 + 1) + (i / n) * 0.06;
    const px = x + Math.cos(a) * rx * wob, py = y + Math.sin(a) * ry * wob;
    i ? ctx.lineTo(px, py) : ctx.moveTo(px, py);
  }
  ctx.stroke();
  if (o.ax != null) {
    const ka = E.out(clamp((lt - 0.2) / 0.22)); if (ka > 0) {
      const ex = lerp(o.ax, x + (o.ax - x) * 0.0 + (o.ax > x ? rx * 1.05 : -rx * 1.05), ka), ey = lerp(o.ay, y + (o.ay - y) * 0.25, ka);
      ctx.beginPath(); ctx.moveTo(o.ax, o.ay); ctx.lineTo(ex, ey); ctx.stroke();
      const an = Math.atan2(ey - o.ay, ex - o.ax);
      ctx.beginPath(); ctx.moveTo(ex, ey); ctx.lineTo(ex - Math.cos(an - 0.5) * 50, ey - Math.sin(an - 0.5) * 50);
      ctx.moveTo(ex, ey); ctx.lineTo(ex - Math.cos(an + 0.5) * 50, ey - Math.sin(an + 0.5) * 50); ctx.stroke();
    }
  }
  ctx.restore();
}

// sticker frame: white rounded card with a black border, popped in with a wobble
function pop(ctx, x, y, lt, s, rot, fn) {
  const k = clamp(lt / 0.18); if (k <= 0) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot + Math.sin(lt * 7) * 0.03); const sc = s * lerp(0.3, 1, E.outBack(k)); ctx.scale(sc, sc);
  ctx.shadowColor = 'rgba(0,0,0,0.45)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 8;
  fn(ctx); ctx.restore();
}
function card(ctx, w, h, col = '#ffffff') { D.rrect(ctx, -w / 2, -h / 2, w, h, 26); ctx.fillStyle = col; ctx.fill(); ctx.shadowColor = 'transparent'; ctx.lineWidth = 8; ctx.strokeStyle = '#000'; ctx.stroke(); }

function pad(ctx, x, y, lt, s = 1, rot = -0.12) {       // a generic game pad
  pop(ctx, x, y, lt, s, rot, c => {
    c.beginPath(); c.moveTo(-150, -50); c.quadraticCurveTo(0, -85, 150, -50); c.quadraticCurveTo(210, 60, 160, 95); c.quadraticCurveTo(110, 120, 70, 40);
    c.lineTo(-70, 40); c.quadraticCurveTo(-110, 120, -160, 95); c.quadraticCurveTo(-210, 60, -150, -50); c.closePath();
    c.fillStyle = '#2b2c3a'; c.fill(); c.shadowColor = 'transparent'; c.lineWidth = 8; c.strokeStyle = '#000'; c.stroke();
    c.fillStyle = '#e8e8f0'; c.fillRect(-112, -12, 60, 18); c.fillRect(-91, -33, 18, 60);
    [[85, -25, '#ff4a6a'], [115, 0, '#4ad0ff'], [85, 25, '#7be05a'], [55, 0, '#ffd04a']].forEach(([bx, by, bc]) => { c.beginPath(); c.arc(bx, by, 13, 0, 7); c.fillStyle = bc; c.fill(); });
  });
}
function calendar(ctx, x, y, lt, txt = 'DAY 21', s = 1) {
  pop(ctx, x, y, lt, s, 0.1, c => {
    card(c, 300, 260); c.fillStyle = '#ff3b3b'; D.rrect(c, -150, -130, 300, 80, 26); c.fill(); c.fillRect(-150, -80, 300, 30);
    c.lineWidth = 8; c.strokeStyle = '#000'; D.rrect(c, -150, -130, 300, 260, 26); c.stroke();
    c.fillStyle = '#fff'; c.font = '44px Mont900'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(txt.split(' ')[0], 0, -88);
    c.fillStyle = '#111'; c.font = '120px Mont900'; c.fillText(txt.split(' ')[1] || '', 0, 40);
  });
}
function word(ctx, x, y, lt, txt, o = {}) {          // a comic onomatopoeia ("HUSS")
  const k = clamp(lt / 0.12); if (k <= 0 || lt > (o.life || 0.9)) return;
  const fade = clamp(((o.life || 0.9) - lt) / 0.25);
  ctx.save(); ctx.translate(x, y - lt * (o.rise ?? 60)); ctx.rotate(o.rot || -0.12); const sc = (o.s || 1) * lerp(0.4, 1, E.outBack(k)); ctx.scale(sc, sc);
  ctx.globalAlpha = fade; ctx.font = `${o.size || 110}px Mont900`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.lineWidth = 26; ctx.strokeStyle = '#000'; ctx.strokeText(txt, 0, 0); ctx.fillStyle = o.col || '#ffffff'; ctx.fillText(txt, 0, 0);
  ctx.restore();
}
function pauseIcon(ctx, x, y, lt, s = 1) {
  pop(ctx, x, y, lt, s, 0, c => {
    c.beginPath(); c.arc(0, 0, 120, 0, 7); c.fillStyle = 'rgba(255,255,255,0.92)'; c.fill(); c.shadowColor = 'transparent'; c.lineWidth = 8; c.strokeStyle = '#000'; c.stroke();
    c.fillStyle = '#111'; c.fillRect(-48, -55, 32, 110); c.fillRect(16, -55, 32, 110);
  });
}
function nameCard(ctx, x, y, lt, name, sub, bar) {      // a character-intro card (our own design)
  pop(ctx, x, y, lt, 1, -0.05, c => {
    c.fillStyle = '#ffe14a'; c.beginPath(); c.moveTo(-330, -70); c.lineTo(330, -90); c.lineTo(310, 70); c.lineTo(-345, 80); c.closePath(); c.fill();
    c.shadowColor = 'transparent'; c.lineWidth = 8; c.strokeStyle = '#000'; c.stroke();
    c.fillStyle = '#111'; c.font = '64px Mont900'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(name, 0, -18);
    c.font = '30px Mono700'; c.fillText(sub, -40, 42);
    c.fillStyle = '#111'; c.fillRect(150, 30, 150, 26); c.fillStyle = '#3ad66a'; c.fillRect(154, 34, 142 * (bar ?? 1), 18);
  });
}
function skull(ctx, x, y, lt, s = 1) {
  pop(ctx, x, y, lt, s, -0.15, c => {
    c.fillStyle = '#f4f1ea'; c.beginPath(); c.arc(0, -20, 95, Math.PI * 0.85, Math.PI * 2.15); c.lineTo(55, 90); c.lineTo(-55, 90); c.closePath(); c.fill();
    c.shadowColor = 'transparent'; c.lineWidth = 8; c.strokeStyle = '#000'; c.stroke();
    c.fillStyle = '#111'; c.beginPath(); c.ellipse(-36, -10, 26, 30, 0, 0, 7); c.ellipse(36, -10, 26, 30, 0, 0, 7); c.fill();
    c.beginPath(); c.moveTo(0, 30); c.lineTo(-12, 52); c.lineTo(12, 52); c.closePath(); c.fill();
    for (const tx of [-30, -10, 10, 30]) c.fillRect(tx - 3, 70, 6, 22);
  });
}
function abCard(ctx, lt, q, a, b, y = 330) {
  pop(ctx, 540, y, lt, 1, -0.03, c => {
    card(c, 900, 300);
    c.fillStyle = '#111'; c.font = '58px Mont900'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(q, 0, -78);
    [[-215, 'A', a, '#3ad66a'], [215, 'B', b, '#ff3b3b']].forEach(([bx, L, txt, col]) => {
      c.fillStyle = col; D.rrect(c, bx - 195, 0, 390, 100, 22); c.fill(); c.lineWidth = 6; c.strokeStyle = '#000'; c.stroke();
      c.fillStyle = '#fff'; c.font = '50px Mont900'; c.lineWidth = 10; c.strokeStyle = '#000'; c.strokeText(`${L}) ${txt}`, bx, 52); c.fillText(`${L}) ${txt}`, bx, 52);
    });
  });
}
// freeze-frame flash border + slight desaturation tint, for record-scratch beats
function freezeFx(ctx, lt) {
  ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
  const a = Math.max(0, 0.6 - lt * 2.5); if (a > 0) { ctx.fillStyle = `rgba(255,255,255,${a})`; ctx.fillRect(0, 0, W, H); }
  ctx.globalCompositeOperation = 'saturation'; ctx.fillStyle = 'rgba(128,128,128,0.55)'; ctx.fillRect(0, 0, W, H);
  ctx.globalCompositeOperation = 'source-over'; ctx.lineWidth = 22; ctx.strokeStyle = '#ffffff'; ctx.strokeRect(11, 11, W - 22, H - 22);
  ctx.restore();
}

module.exports = { caption, circle, pad, calendar, word, pauseIcon, nameCard, skull, abCard, freezeFx, pop, card };
