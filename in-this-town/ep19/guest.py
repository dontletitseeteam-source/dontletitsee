"""THE FIFTH PLATE (In This Town #16) as a puppet: paint_guest.py painted it in seven parts, localgen.py blended them once, this file takes them
apart again.
- body: the tailcoat torso with its napkin and bow tie, a silver stem and the round platter on top (its 'head'); it breathes, leans, sits or stands;
- dome: the silver lid over the platter; lid 0 = shut, 1 = lifted off and tilted back on its left edge (a hand can hold the knob);
- under the lid the platter is served full of eyeballs (drawn live: they roll from every direction to look at the camera, look_at 0..1);
  mouth > 0 opens a dark hole with a ring of teeth in the middle of the platter (the eyes pushed to the rim);
- arms and legs: the black sleeve laid along a curve; white gloves; a fork and a knife; shiny shoes."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from tree import affine
from sweep import crop, paste4, comp

W, H = 1080, 1920
IRIS = [(0.30, 0.55, 0.85), (0.25, 0.45, 0.20), (0.55, 0.38, 0.18), (0.20, 0.50, 0.75), (0.45, 0.60, 0.25), (0.40, 0.27, 0.15),
        (0.62, 0.48, 0.20), (0.28, 0.40, 0.65), (0.50, 0.35, 0.22), (0.35, 0.58, 0.40), (0.58, 0.30, 0.16), (0.30, 0.48, 0.80), (0.42, 0.52, 0.28)]
# eyeballs on the platter: (u, v) in the unit disc (v = -1 back, +1 front), radius as a share of the platter's half width
EYES = [(-0.55, -0.45, 0.17), (-0.05, -0.62, 0.18), (0.48, -0.40, 0.17), (-0.80, 0.05, 0.15), (-0.30, -0.08, 0.20), (0.22, -0.10, 0.19),
        (0.72, 0.08, 0.16), (-0.58, 0.48, 0.17), (-0.02, 0.36, 0.21), (0.52, 0.50, 0.17), (-0.26, 0.80, 0.14), (0.28, 0.82, 0.14), (0.02, -0.25, 0.13)]


class Guest:
    def __init__(self, d, stem="GUEST"):
        img = cv2.imread(os.path.join(d, stem + ".png"))
        lab = cv2.imread(os.path.join(d, stem + "_parts.png"), 0)
        self.J = J = json.load(open(os.path.join(d, stem + ".json")))
        if img.shape[:2] != lab.shape[:2]:
            img = cv2.resize(img, (lab.shape[1], lab.shape[0]), interpolation=cv2.INTER_AREA)
        bgc = np.median(np.concatenate([img[5:60, 5:60].reshape(-1, 3), img[-60:-5, 5:60].reshape(-1, 3)]), 0)
        real = np.clip((np.linalg.norm(img.astype(np.float32) - bgc, axis=2) - 14) / 20, 0, 1)   # small parts: what the blend really drew
        sm = lambda k: np.clip(cv2.GaussianBlur(cv2.erode((lab == k).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 1.0), 0, 1) * (real if k >= 4 else 1.0)
        self.P = {n: crop(img, sm(k)) for k, n in ((1, "body"), (2, "dome"), (3, "tube"), (4, "glove"), (5, "fork"), (6, "knife"), (7, "shoe"))}
        B = J["body"]
        self.Lg = 900.0
        self.Hb = B["hip"][1] - (B["platter"][1] - J["dome"]["h"] - 90)
        self.Htot = self.Lg + self.Hb
        q, tx0, ty0 = self.P["tube"]
        T = J["tube"]
        self.tlx, self.tly0, self.tly1 = T["x"] - tx0, T["y0"] - ty0, T["y1"] - ty0

    def src(self, n, p):
        q, x0, y0 = self.P[n]
        return p[0] - x0, p[1] - y0

    def tube(self, L, pts, s, w=1.0, taper=0.12, G=None):
        P = np.array(pts, np.float32)
        u = np.linspace(0, 1, 40)[:, None]
        c1 = 2 * P[1] - 0.5 * (P[0] + P[2])
        C_ = (1 - u) ** 2 * P[0] + 2 * u * (1 - u) * c1 + u * u * P[2]
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]
        Ltot = float(d[-1])
        q = self.P["tube"][0]
        if G is not None:
            q = np.concatenate([np.minimum(q[..., :3] * G, q[..., 3:]), q[..., 3:]], 2)
        Lsrc = self.tly1 - self.tly0
        n = max(6, int(Ltot / (26 * s + 1e-6)))
        kv = Ltot / Lsrc
        hs = Lsrc / n
        for i in range(n):
            v0 = self.tly0 + i * hs
            y0, y1 = int(max(0, v0 - hs * 0.45)), int(min(q.shape[0], v0 + hs * 1.45))
            mid = (i + 0.5) / n * Ltot
            x, y = np.interp(mid, d, C_[:, 0]), np.interp(mid, d, C_[:, 1])
            a, b = min(Ltot, mid + 14 * s), max(0, mid - 14 * s)
            dx, dy = np.interp(a, d, C_[:, 0]) - np.interp(b, d, C_[:, 0]), np.interp(a, d, C_[:, 1]) - np.interp(b, d, C_[:, 1])
            paste4(L, q[y0:y1], affine(s * w * (1 - taper * i / n), kv, math.atan2(-dx, dy), self.tlx, (v0 + hs / 2) - y0, x, y))
        dx, dy = C_[-1] - C_[-4]
        return math.atan2(-dx, dy)

    def sprite(self, L, n, p_src, X, Y, sx, sy, ang, G):
        q = self.P[n][0]
        if G is not None:
            q = np.concatenate([np.minimum(q[..., :3] * G, q[..., 3:]), q[..., 3:]], 2)
        paste4(L, q, affine(sx, sy, ang, *self.src(n, p_src), X, Y))

    def plate(self, L, cx, cy, rx, ry, look_at=1.0, look=(0.0, 0.0), mouth=0.0, t=0.0, disc=False, red=0.0, G=None, n_eyes=13, wide=1.0):
        """the platter's food: eyeballs (and a mouth). disc=True also draws the silver platter itself (for close-ups that tilt it)."""
        g = (1.0, 1.0, 1.0) if G is None else (float(G[2]), float(G[1]), float(G[0]))
        s_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s_)
        if disc:
            c.save(), c.translate(cx, cy + ry * 0.10), c.scale(rx * 1.02, ry * 1.02), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()
            c.set_source_rgba(0.12 * g[0], 0.12 * g[1], 0.13 * g[2], 1), c.fill()
            gr = cairo.RadialGradient(cx - rx * 0.3, cy - ry * 0.4, rx * 0.05, cx, cy, rx * 1.05)
            gr.add_color_stop_rgba(0, 0.95 * g[0], 0.95 * g[1], 0.96 * g[2], 1)
            gr.add_color_stop_rgba(0.55, 0.62 * g[0], 0.62 * g[1], 0.64 * g[2], 1)
            gr.add_color_stop_rgba(0.85, 0.80 * g[0], 0.80 * g[1], 0.82 * g[2], 1)
            gr.add_color_stop_rgba(1.0, 0.40 * g[0], 0.40 * g[1], 0.42 * g[2], 1)
            c.save(), c.translate(cx, cy), c.scale(rx, ry), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()
            c.set_source(gr), c.fill()
            c.save(), c.translate(cx, cy), c.scale(rx * 0.80, ry * 0.78), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()
            c.set_source_rgba(0.25 * g[0], 0.25 * g[1], 0.27 * g[2], 0.35), c.set_line_width(max(2, rx * 0.02)), c.stroke()
        # the well darkens (a shadow the lid leaves)
        c.save(), c.translate(cx, cy), c.scale(rx * 0.80, ry * 0.74), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()
        sh = cairo.RadialGradient(cx, cy, 0, cx, cy, rx * 0.8)
        sh.add_color_stop_rgba(0, 0.05, 0.03, 0.03, 0.55), sh.add_color_stop_rgba(1, 0.05, 0.03, 0.03, 0.15)
        c.set_source(sh), c.fill()
        mo = max(0.0, min(1.2, mouth))
        if mo > 0.02:   # a dark hole in the middle with a ring of teeth
            mr_x, mr_y = rx * 0.48 * mo, ry * 0.46 * mo
            c.save(), c.translate(cx, cy), c.scale(mr_x, mr_y), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()
            hg = cairo.RadialGradient(cx, cy, 0, cx, cy, mr_x)
            hg.add_color_stop_rgba(0, 0.25 + 0.4 * red, 0.03, 0.03, 1), hg.add_color_stop_rgba(1, 0.02, 0.01, 0.01, 1)
            c.set_source(hg), c.fill()
            n = 22
            for i in range(n):
                q = 2 * math.pi * (i + 0.5) / n
                px, py = cx + mr_x * math.cos(q), cy + mr_y * math.sin(q)
                tx, ty = cx + mr_x * 0.62 * math.cos(q), cy + mr_y * 0.62 * math.sin(q)
                nx, ny = -math.sin(q), math.cos(q)
                w_ = 0.13 * mr_x
                c.move_to(px + nx * w_, py + ny * w_ * ry / rx), c.line_to(tx, ty), c.line_to(px - nx * w_, py - ny * w_ * ry / rx), c.close_path()
                c.set_source_rgba(0.96 * g[0], 0.94 * g[1], 0.86 * g[2], 1), c.fill_preserve()
                c.set_source_rgba(0.4, 0.35, 0.3, 1), c.set_line_width(1.5), c.stroke()
        order = sorted(range(min(n_eyes, len(EYES))), key=lambda i: EYES[i][1])
        rng = np.random.default_rng(5)
        dirs = [(rng.uniform(-1, 1), rng.uniform(-1, 0.3)) for _ in EYES]
        for i in order:
            u, v, r = EYES[i]
            if mo > 0.02:   # pushed out to the rim by the mouth
                k = 1 + 0.55 * mo * max(0.0, 1 - math.hypot(u, v))
                dd = math.hypot(u, v) + 1e-6
                u, v = u / dd * min(0.92, dd * k + 0.45 * mo), v / dd * min(0.92, dd * k + 0.45 * mo)
                r *= 1 - 0.25 * mo
            ex, ey = cx + u * rx * 0.74, cy + v * ry * 0.70
            R = r * rx * wide
            ey -= R * 0.55
            jig = 0.06 * math.sin(t * 7 + i * 1.7)
            dx = dirs[i][0] * (1 - look_at) + look[0] * look_at + jig
            dy = dirs[i][1] * (1 - look_at) + look[1] * look_at
            dl = math.hypot(dx, dy)
            if dl > 1:
                dx, dy = dx / dl, dy / dl
            # ball
            bg = cairo.RadialGradient(ex - R * 0.35, ey - R * 0.4, R * 0.1, ex, ey, R)
            bg.add_color_stop_rgba(0, 1.0 * g[0], 0.99 * g[1], 0.97 * g[2], 1)
            bg.add_color_stop_rgba(0.7, 0.90 * g[0], 0.86 * g[1], 0.82 * g[2], 1)
            bg.add_color_stop_rgba(1, 0.55 * g[0], 0.45 * g[1], 0.45 * g[2], 1)
            c.arc(ex, ey, R, 0, 2 * math.pi), c.set_source(bg), c.fill()
            # veins
            c.set_line_width(max(1, R * 0.03))
            for k in range(4):
                a0 = k * 1.6 + i
                c.move_to(ex + R * 0.95 * math.cos(a0), ey + R * 0.95 * math.sin(a0))
                c.curve_to(ex + R * 0.75 * math.cos(a0 + 0.2), ey + R * 0.75 * math.sin(a0 + 0.2), ex + R * 0.6 * math.cos(a0 - 0.15), ey + R * 0.6 * math.sin(a0 - 0.15),
                           ex + R * 0.5 * math.cos(a0 + 0.1), ey + R * 0.5 * math.sin(a0 + 0.1))
                c.set_source_rgba(0.85 * g[0], 0.20 * g[1], 0.20 * g[2], 0.55), c.stroke()
            # iris + pupil, squashed towards the edge when it looks away
            ir = R * 0.52
            ix, iy = ex + dx * R * 0.48, ey + dy * R * 0.48
            sq = max(0.45, 1 - 0.55 * math.hypot(dx, dy))
            ang = math.atan2(dy, dx)
            col = IRIS[i % len(IRIS)]
            c.save(), c.translate(ix, iy), c.rotate(ang), c.scale(sq, 1), c.arc(0, 0, ir, 0, 2 * math.pi), c.restore()
            c.set_source_rgba(col[0] * g[0], col[1] * g[1], col[2] * g[2], 1), c.fill()
            c.save(), c.translate(ix, iy), c.rotate(ang), c.scale(sq, 1), c.arc(0, 0, ir * 0.5, 0, 2 * math.pi), c.restore()
            c.set_source_rgba(0.02, 0.02, 0.02, 1), c.fill()
            c.arc(ix - ir * 0.3, iy - ir * 0.35, max(1.0, ir * 0.18), 0, 2 * math.pi), c.set_source_rgba(1, 1, 1, 0.9), c.fill()
        s_.flush()
        a = np.frombuffer(s_.get_data(), np.uint8).reshape(H, s_.get_stride() // 4, 4)[:, :W].astype(np.float32)
        al = a[..., 3:] / 255
        L[:] = L * (1 - al) + a

    def draw(self, f, X, Y, h, lean=0.0, lid=0.0, look_at=1.0, look=(0.0, 0.0), mouth=0.0, breath=0.0, sit=False, legs=None, armL=None, armR=None,
             grade=None, alpha=1.0, mask=None, out=None, t=0.0, red=0.0, dome=True, body=True, crown=True, eyes=True):
        """standing: feet at screen (X, Y); sit=True: the hips at (X, Y), no legs. h = standing height on screen (feet to crown).
        legs = ((kneeLx, kneeLy, footLx, footLy), (...R)); armL/armR = (elbow x, y, hand x, y[, hold 'fork'|'knife'|None, turn])"""
        J, B = self.J, self.J["body"]
        s = h / self.Htot
        G = None if grade is None else np.array(grade, np.float32)
        L = np.zeros((H, W, 4), np.float32)
        hip = np.array([X, Y - (0.0 if sit else self.Lg * s)])
        Mb = affine(s, s * (1 + 0.015 * breath), lean, *self.src("body", B["hip"]), hip[0], hip[1])
        bp = lambda p: Mb @ np.float32([*self.src("body", p), 1])
        if not sit:
            for i, hp in enumerate(B["hips"]):
                P = bp(hp)
                if legs:
                    kx, ky, fx_, fy_ = legs[i]
                    pts = [P, (kx, ky), (fx_, fy_)]
                else:
                    fx_, fy_ = P[0] + (-30 if i == 0 else 30) * s, Y
                    pts = [P, (P[0], (P[1] + Y) / 2), (fx_, fy_)]
                self.tube(L, pts, s, 1.0, 0.10, G)
                self.sprite(L, "shoe", J["shoe"]["ankle"], fx_ + (20 * s if i else -20 * s), fy_ - 4 * s, s * (1 if i else -1), s, 0.0, G)
        if body:
            q = self.P["body"][0]
            if G is not None:
                q = np.concatenate([np.minimum(q[..., :3] * G, q[..., 3:]), q[..., 3:]], 2)
            paste4(L, q, Mb)
        sh = [bp(p) for p in B["shoulders"]]
        hands = []
        for i, a in ((0, armL), (1, armR)):
            if not a:
                continue
            ang = self.tube(L, [sh[i], (a[0], a[1]), (a[2], a[3])], s * 0.92, 0.95, 0.15, G)
            hold = a[4] if len(a) > 4 else None
            turn = a[5] if len(a) > 5 else 0.0
            if hold:
                gp = J[hold]["grip"]
                ut = a[6] if len(a) > 6 else (0.5 if i == 0 else -0.5)
                self.sprite(L, hold, gp, a[2] + 0.0, a[3] + 0.0, s * 0.78, s * 0.78, ang + turn + ut, G)
            flip = -1 if i == 0 else 1
            self.sprite(L, "glove", J["glove"]["wrist"], a[2], a[3], s * 0.62 * flip, s * 0.62, ang + turn, G)
            hands.append((a[2], a[3]))
        # the head: platter (in the body sprite), the food on it, the lid
        px, py, prx, pry = B["platter"]
        pc = bp((px, py))
        rx, ry = prx * s, pry * s
        if lid > 0.03 and eyes:
            self.plate(L, pc[0], pc[1], rx, ry, look_at, look, mouth, t, False, red, G)
        if dome:
            D = J["dome"]
            up = np.float32([math.sin(lean), -math.cos(lean)])
            lift = lid * D["h"] * 0.75 * s
            side = -lid * D["rx"] * 0.55 * s
            dc = pc + up * lift + np.float32([side, 0])
            q = self.P["dome"][0]
            if G is not None:
                q = np.concatenate([np.minimum(q[..., :3] * G, q[..., 3:]), q[..., 3:]], 2)
            paste4(L, q, affine(s, s, lean - 0.55 * lid, *self.src("dome", D["rim"]), dc[0], dc[1]))
        if out is not None:
            out.update(s=s, platter=(float(pc[0]), float(pc[1]), rx, ry), hands=hands, hip=tuple(hip), sh=[tuple(p) for p in sh],
                       top=tuple(bp((px, py - D["h"] - 80)) if dome else bp((px, py))), tie=tuple(bp(B["tie"])), chest=tuple(bp(B["chest"])))
        return comp(f, L, mask, None, alpha)

    def feet_for(self, fx, fy, h, lean=0.0):
        """feet position that puts the middle of the platter on screen (fx, fy) when standing"""
        s = h / self.Htot
        B = self.J["body"]
        d = (B["hip"][1] - B["platter"][1]) * s + self.Lg * s
        return fx - math.sin(lean) * (B["hip"][1] - B["platter"][1]) * s, fy + d

    def hip_for(self, fx, fy, h, lean=0.0):
        """sitting: hip position that puts the middle of the platter on screen (fx, fy)"""
        s = h / self.Htot
        B = self.J["body"]
        d = (B["hip"][1] - B["platter"][1]) * s
        return fx - math.sin(lean) * d, fy + d
