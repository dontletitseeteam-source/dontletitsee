// BOX3D — a tiny software-3D renderer for the "blocky toy-town" look (v6 experiment lab, package P1 IN THIS TOWN).
// Everything is a box: flat Lambert light + coloured point lights, dark toon outline, hard shadows on the ground, distance fog.
// World: x right, y up, z forward. Camera {x,y,z,yaw,pitch,roll,fov} (fov = vertical degrees; yaw + = turn right, pitch + = look down).
// Boxes: { M (3x4 rigid transform), b: [x0,y0,z0,x1,y1,z1] local extents, col: '#rrggbb', emit: 0..1, decals: {pz|nz|px|nx|py: fn(F)},
//          shadow: bool, bias: depth bias, alpha }.  A decal fn gets F = { pt(u,v) -> [sx,sy], quad(u0,v0,u1,v1,col,a), poly(pts,col,a),
//          line(pts,col,w), s: approx px per local unit } with u right / v down as seen from outside the face.
const { createCanvas } = require('@napi-rs/canvas');
const W = 1080, H = 1920;

// ---------- matrices (3x4 rigid, row-major [r00 r01 r02 tx, r10 r11 r12 ty, r20 r21 r22 tz]) ----------
const I = () => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0];
function mul(A, B) {
  const R = new Array(12);
  for (let r = 0; r < 3; r++) {
    for (let c = 0; c < 3; c++) R[r * 4 + c] = A[r * 4] * B[c] + A[r * 4 + 1] * B[4 + c] + A[r * 4 + 2] * B[8 + c];
    R[r * 4 + 3] = A[r * 4] * B[3] + A[r * 4 + 1] * B[7] + A[r * 4 + 2] * B[11] + A[r * 4 + 3];
  }
  return R;
}
const T = (x, y, z) => [1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z];
const RY = a => { const c = Math.cos(a), s = Math.sin(a); return [c, 0, s, 0, 0, 1, 0, 0, -s, 0, c, 0]; };
const RX = a => { const c = Math.cos(a), s = Math.sin(a); return [1, 0, 0, 0, 0, c, -s, 0, 0, s, c, 0]; };
const RZ = a => { const c = Math.cos(a), s = Math.sin(a); return [c, -s, 0, 0, s, c, 0, 0, 0, 0, 1, 0]; };
const S = k => [k, 0, 0, 0, 0, k, 0, 0, 0, 0, k, 0];
const chain = (...ms) => ms.reduce((a, b) => mul(a, b), I());
const ap = (M, p) => [M[0] * p[0] + M[1] * p[1] + M[2] * p[2] + M[3], M[4] * p[0] + M[5] * p[1] + M[6] * p[2] + M[7], M[8] * p[0] + M[9] * p[1] + M[10] * p[2] + M[11]];
const apv = (M, p) => [M[0] * p[0] + M[1] * p[1] + M[2] * p[2], M[4] * p[0] + M[5] * p[1] + M[6] * p[2], M[8] * p[0] + M[9] * p[1] + M[10] * p[2]];
const norm = v => { const l = Math.hypot(v[0], v[1], v[2]) || 1; return [v[0] / l, v[1] / l, v[2] / l]; };
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// ---------- colour ----------
const hexc = c => { const n = parseInt(c.slice(1), 16); return [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255]; };
const css = (c, a = 1) => `rgba(${Math.round(Math.min(1, c[0]) * 255)},${Math.round(Math.min(1, c[1]) * 255)},${Math.round(Math.min(1, c[2]) * 255)},${a})`;
const lerp3 = (a, b, k) => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

// face uv -> local point (u right, v down as seen from outside)
const FACES = {
  pz: { n: [0, 0, 1], p: (b, u, v) => [b[3] - u * (b[3] - b[0]), b[4] - v * (b[4] - b[1]), b[5]] },
  nz: { n: [0, 0, -1], p: (b, u, v) => [b[0] + u * (b[3] - b[0]), b[4] - v * (b[4] - b[1]), b[2]] },
  px: { n: [1, 0, 0], p: (b, u, v) => [b[3], b[4] - v * (b[4] - b[1]), b[2] + u * (b[5] - b[2])] },
  nx: { n: [-1, 0, 0], p: (b, u, v) => [b[0], b[4] - v * (b[4] - b[1]), b[5] - u * (b[5] - b[2])] },
  py: { n: [0, 1, 0], p: (b, u, v) => [b[0] + u * (b[3] - b[0]), b[4], b[5] - v * (b[5] - b[2])] },
  ny: { n: [0, -1, 0], p: (b, u, v) => [b[0] + u * (b[3] - b[0]), b[1], b[2] + v * (b[5] - b[2])] },
};
const FKEYS = Object.keys(FACES);

class Scene {
  constructor() { this.boxes = []; this.flats = []; this.lights = []; this.sprites = []; this.lines = []; }
  box(M, b, col, o = {}) { const B = { M, b, col, ...o }; this.boxes.push(B); return B; }
  // flat ground polygon (world points), drawn first in list order
  flat(pts, col, o = {}) { this.flats.push({ pts, col, ...o }); }
  light(pos, col, int = 1, rad = 6) { this.lights.push({ pos, col: typeof col === 'string' ? hexc(col) : col, int, rad }); }
  glow(pos, col, r, a = 0.6) { this.sprites.push({ pos, col, r, a }); }
  wire(pts, col = '#141626', w = 3) { this.lines.push({ pts, col, w }); }
}

class Renderer {
  constructor() {
    this.amb = [0.42, 0.45, 0.62]; this.sun = norm([-0.45, 0.8, -0.35]); this.sunCol = [0.55, 0.58, 0.75];
    this.fogCol = [0.45, 0.42, 0.85]; this.fog0 = 40; this.fog1 = 140; this.outline = 0.5; this.lineW = 3;
    this.shadowDir = norm([0.5, -1, 0.3]); this.shadowA = 0.32; this.shadowCol = '#1a1440';
    this.sh = createCanvas(W, H); this.shx = this.sh.getContext('2d'); this.lights = []; this.lightK = 1.0;
  }
  setCam(c) {
    this.c = c; this.f = (H / 2) / Math.tan((c.fov || 55) * Math.PI / 360);
    this.cy = Math.cos(c.yaw || 0); this.sy = Math.sin(c.yaw || 0); this.cp = Math.cos(c.pitch || 0); this.sp = Math.sin(c.pitch || 0);
    this.cr = Math.cos(c.roll || 0); this.sr = Math.sin(c.roll || 0);
  }
  view(p) { // world -> camera space [x,y,z]
    const c = this.c; const dx = p[0] - c.x, dy = p[1] - c.y, dz = p[2] - c.z;
    const x1 = dx * this.cy - dz * this.sy, z1 = dx * this.sy + dz * this.cy;
    const y2 = dy * this.cp + z1 * this.sp, z2 = -dy * this.sp + z1 * this.cp;
    return [x1 * this.cr + y2 * this.sr, -x1 * this.sr + y2 * this.cr, z2];
  }
  proj(v) { return [W / 2 + this.f * v[0] / v[2], H / 2 - this.f * v[1] / v[2]]; }
  P(p) { const v = this.view(p); return v[2] > 0.05 ? this.proj(v) : null; }
  dirToScreen(d) { // a direction at infinity (sky objects)
    const c = this.c; const x1 = d[0] * this.cy - d[2] * this.sy, z1 = d[0] * this.sy + d[2] * this.cy;
    const y2 = d[1] * this.cp + z1 * this.sp, z2 = -d[1] * this.sp + z1 * this.cp;
    const x3 = x1 * this.cr + y2 * this.sr, y3 = -x1 * this.sr + y2 * this.cr;
    return z2 > 0.01 ? [W / 2 + this.f * x3 / z2, H / 2 - this.f * y3 / z2] : null;
  }
  clipPoly(vs) { // near-plane clip in camera space, returns screen points
    const N = 0.06, out = [];
    for (let i = 0; i < vs.length; i++) {
      const a = vs[i], b = vs[(i + 1) % vs.length];
      const ia = a[2] > N, ib = b[2] > N;
      if (ia) out.push(a);
      if (ia !== ib) { const k = (N - a[2]) / (b[2] - a[2]); out.push([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, N]); }
    }
    return out.map(v => this.proj(v));
  }
  shade(base, n, p, emit = 0, nol = false) {
    let c = [base[0] * this.amb[0], base[1] * this.amb[1], base[2] * this.amb[2]];
    const l = Math.max(0, dot(n, this.sun));
    c = [c[0] + base[0] * this.sunCol[0] * l, c[1] + base[1] * this.sunCol[1] * l, c[2] + base[2] * this.sunCol[2] * l];
    if (!nol) for (const L of this.lights) {
      const d = [L.pos[0] - p[0], L.pos[1] - p[1], L.pos[2] - p[2]]; const dd = Math.hypot(d[0], d[1], d[2]);
      if (dd > L.rad * 3) continue;
      const k = Math.max(0, dot(n, [d[0] / dd, d[1] / dd, d[2] / dd])) * L.int / (1 + (dd * dd) / (L.rad * L.rad));
      c[0] += base[0] * L.col[0] * k * this.lightK + L.col[0] * k * 0.05; c[1] += base[1] * L.col[1] * k * this.lightK + L.col[1] * k * 0.05; c[2] += base[2] * L.col[2] * k * this.lightK + L.col[2] * k * 0.05;
    }
    if (emit) c = lerp3(c, base, emit);
    const dist = Math.hypot(p[0] - this.c.x, p[1] - this.c.y, p[2] - this.c.z);
    const fk = Math.max(0, Math.min(1, (dist - this.fog0) / (this.fog1 - this.fog0)));
    return fk > 0 ? lerp3(c, this.fogCol, fk * 0.85) : c;
  }
  polyPath(ctx, pts) { ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]); ctx.closePath(); }
  render(ctx, sc, cam) {
    this.setCam(cam); this.lights = sc.lights;
    const camP = [cam.x, cam.y, cam.z];
    // flats (ground)
    for (const F of sc.flats) {
      const vs = F.pts.map(p => this.view(p)); const pts = this.clipPoly(vs); if (pts.length < 3) continue;
      const cx = F.pts.reduce((a, p) => [a[0] + p[0] / F.pts.length, a[1] + p[1] / F.pts.length, a[2] + p[2] / F.pts.length], [0, 0, 0]);
      const near = F.lit === false ? cx : [Math.min(Math.max(cam.x, Math.min(...F.pts.map(p => p[0]))), Math.max(...F.pts.map(p => p[0]))), cx[1], Math.min(Math.max(cam.z + 6, Math.min(...F.pts.map(p => p[2]))), Math.max(...F.pts.map(p => p[2])))];
      const col = F.raw ? hexc(F.col) : this.shade(hexc(F.col), [0, 1, 0], near, F.emit || 0, true);
      ctx.fillStyle = css(col, F.a ?? 1); this.polyPath(ctx, pts); ctx.fill();
      if (F.draw) F.draw(ctx, this);
    }
    // shadows -> offscreen, composited once
    const sx = this.shx; sx.setTransform(1, 0, 0, 1, 0, 0); sx.clearRect(0, 0, W, H); sx.fillStyle = this.shadowCol; let anyS = false;
    const d = this.shadowDir;
    for (const B of sc.boxes) {
      if (!B.shadow) continue;
      const b = B.b; const g = [];
      for (const X of [b[0], b[3]]) for (const Y of [b[1], b[4]]) for (const Z of [b[2], b[5]]) {
        const w = ap(B.M, [X, Y, Z]); const k = w[1] / -d[1]; g.push([w[0] + d[0] * k, 0.01, w[2] + d[2] * k]);
      }
      const hull = hull2(g); const pts = this.clipPoly(hull.map(p => this.view(p))); if (pts.length < 3) continue;
      this.polyPath(sx, pts); sx.fill(); anyS = true;
    }
    if (anyS) { ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = this.shadowA; ctx.drawImage(this.sh, 0, 0); ctx.restore(); }
    // boxes: painter's sort by distance to camera of the box centre (+ bias)
    const items = [];
    for (const B of sc.boxes) {
      const b = B.b; const c = ap(B.M, [(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2]);
      const v = this.view(c); if (v[2] < -Math.max(b[3] - b[0], b[4] - b[1], b[5] - b[2]) * 2) continue;
      items.push({ B, d: Math.hypot(c[0] - camP[0], c[1] - camP[1], c[2] - camP[2]) + (B.bias || 0) });
    }
    for (const L of sc.lines) for (let i = 0; i + 1 < L.pts.length; i++) {
      const a = L.pts[i], c = L.pts[i + 1], m = [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2, (a[2] + c[2]) / 2];
      items.push({ seg: [a, c], L, d: Math.hypot(m[0] - camP[0], m[1] - camP[1], m[2] - camP[2]) - 0.3 });
    }
    items.sort((a, b) => b.d - a.d);
    ctx.lineCap = 'round';
    for (const it of items) {
      if (!it.seg) { this.drawBox(ctx, it.B, camP); continue; }
      const va = this.view(it.seg[0]), vc = this.view(it.seg[1]); if (va[2] < 0.06 && vc[2] < 0.06) continue;
      const N = 0.06; let A = va, C = vc;
      if (A[2] < N) { const k = (N - A[2]) / (C[2] - A[2]); A = [A[0] + (C[0] - A[0]) * k, A[1] + (C[1] - A[1]) * k, N]; }
      if (C[2] < N) { const k = (N - C[2]) / (A[2] - C[2]); C = [C[0] + (A[0] - C[0]) * k, C[1] + (A[1] - C[1]) * k, N]; }
      const sa = this.proj(A), sc2 = this.proj(C);
      ctx.strokeStyle = it.L.col; ctx.lineWidth = it.L.w; ctx.beginPath(); ctx.moveTo(sa[0], sa[1]); ctx.lineTo(sc2[0], sc2[1]); ctx.stroke();
    }
    // glow sprites (additive)
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (const G of sc.sprites) {
      const v = this.view(G.pos); if (v[2] < 0.3) continue; const s = this.proj(v); const r = this.f * G.r / v[2];
      if (r < 1 || s[0] < -r || s[0] > W + r || s[1] < -r || s[1] > H + r) continue;
      const g = ctx.createRadialGradient(s[0], s[1], 0, s[0], s[1], r); g.addColorStop(0, css(G.col, G.a)); g.addColorStop(0.35, css(G.col, G.a * 0.35)); g.addColorStop(1, css(G.col, 0));
      ctx.fillStyle = g; ctx.fillRect(s[0] - r, s[1] - r, r * 2, r * 2);
    }
    ctx.restore();
  }
  drawBox(ctx, B, camP) {
    const b = B.b, M = B.M;
    for (const k of FKEYS) {
      const F = FACES[k];
      const n = norm(apv(M, F.n));
      const cL = F.p(b, 0.5, 0.5); const cW = ap(M, cL);
      if (dot(n, [camP[0] - cW[0], camP[1] - cW[1], camP[2] - cW[2]]) <= 0) continue;
      const corners = [F.p(b, 0, 0), F.p(b, 1, 0), F.p(b, 1, 1), F.p(b, 0, 1)].map(p => this.view(ap(M, p)));
      const pts = this.clipPoly(corners); if (pts.length < 3) continue;
      const fc = B.faceCol && B.faceCol[k] ? B.faceCol[k] : B.col;
      const col = this.shade(hexc(fc), n, cW, B.emit || 0);
      ctx.globalAlpha = B.alpha ?? 1;
      ctx.fillStyle = css(col); this.polyPath(ctx, pts); ctx.fill();
      if (this.outline > 0 && !B.noLine) { ctx.strokeStyle = css([col[0] * this.outline, col[1] * this.outline, col[2] * this.outline]); ctx.lineWidth = this.lineW; ctx.lineJoin = 'round'; ctx.stroke(); }
      const dec = B.decals && B.decals[k];
      if (dec && corners.every(v => v[2] > 0.06)) {
        const sp = corners.map(v => this.proj(v));
        const pt = (u, v) => { const a = [sp[0][0] + (sp[1][0] - sp[0][0]) * u, sp[0][1] + (sp[1][1] - sp[0][1]) * u], c = [sp[3][0] + (sp[2][0] - sp[3][0]) * u, sp[3][1] + (sp[2][1] - sp[3][1]) * u]; return [a[0] + (c[0] - a[0]) * v, a[1] + (c[1] - a[1]) * v]; };
        const self = this;
        const lit = (cc, e = 0) => css(self.shade(hexc(cc), n, cW, e));
        const Fd = {
          pt, n, lit, ctx,
          s: Math.hypot(sp[1][0] - sp[0][0], sp[1][1] - sp[0][1]),
          quad(u0, v0, u1, v1, cc, a = 1, e = 0) { ctx.globalAlpha = a * (B.alpha ?? 1); ctx.fillStyle = e >= 1 ? cc : lit(cc, e); const q = [pt(u0, v0), pt(u1, v0), pt(u1, v1), pt(u0, v1)]; self.polyPath(ctx, q); ctx.fill(); ctx.globalAlpha = B.alpha ?? 1; },
          poly(P, cc, a = 1, e = 0) { ctx.globalAlpha = a * (B.alpha ?? 1); ctx.fillStyle = e >= 1 ? cc : lit(cc, e); self.polyPath(ctx, P.map(([u, v]) => pt(u, v))); ctx.fill(); ctx.globalAlpha = B.alpha ?? 1; },
          line(P, cc, w = 2) { ctx.strokeStyle = cc; ctx.lineWidth = w; ctx.beginPath(); P.forEach(([u, v], i) => { const q = pt(u, v); i ? ctx.lineTo(q[0], q[1]) : ctx.moveTo(q[0], q[1]); }); ctx.stroke(); },
        };
        ctx.save(); this.polyPath(ctx, pts); ctx.clip(); dec(Fd); ctx.restore();
      }
      ctx.globalAlpha = 1;
    }
  }
}

function hull2(P) { // convex hull in xz (ground plane points)
  const p = P.slice().sort((a, b) => a[0] - b[0] || a[2] - b[2]);
  const cr = (o, a, b) => (a[0] - o[0]) * (b[2] - o[2]) - (a[2] - o[2]) * (b[0] - o[0]);
  const lo = [], up = [];
  for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (let i = p.length - 1; i >= 0; i--) { const q = p[i]; while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  up.pop(); lo.pop(); return lo.concat(up);
}

module.exports = { Scene, Renderer, I, T, RY, RX, RZ, S, mul, chain, ap, apv, norm, dot, hexc, css, lerp3 };
