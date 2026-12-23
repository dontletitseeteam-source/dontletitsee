"""THE FIFTH BOX (In This Town #15) as a puppet: paint_box.py painted it in five parts, localgen.py blended them once, this file takes them apart again.
- body: a tall moving box (front + side face) with two hand-hold slots = its eyes (a glint moves inside them; at the end Dad's eyes look out of them);
  "JUST IN CASE" in Dad's marker on the front; the body leans, breathes, can tip towards the camera;
- flaps: two top flaps hinged on the left and right edges of the opening, warped in perspective: 0 = shut, lifting = breathing, > 1.6 = folded out (a mouth);
- mouth: when open the opening grows into a dark throat with a rim of packing-peanut teeth;
- legs and arms: a wrapping-paper tube laid along a curve; hands of torn cardboard."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from tree import affine
from sweep import crop, paste4, comp

W, H = 1080, 1920


def paste_quad(L, rgba, src, dst):
    """premultiplied rgba, source quad (4x2, its pixels) -> screen quad, perspective"""
    dst = np.float32(dst)
    x0, y0 = max(0, int(dst[:, 0].min()) - 2), max(0, int(dst[:, 1].min()) - 2)
    x1, y1 = min(W, int(dst[:, 0].max()) + 3), min(H, int(dst[:, 1].max()) + 3)
    if x1 <= x0 or y1 <= y0:
        return
    M = cv2.getPerspectiveTransform(np.float32(src), dst - np.float32([x0, y0]))
    o = cv2.warpPerspective(rgba, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = o[..., 3:] / 255
    L[y0:y1, x0:x1] = L[y0:y1, x0:x1] * (1 - a) + o


class Boxer:
    def __init__(self, d, stem="BOX", write="JUST IN CASE"):
        img = cv2.imread(os.path.join(d, stem + ".png"))
        lab = cv2.imread(os.path.join(d, stem + "_parts.png"), 0)
        self.J = J = json.load(open(os.path.join(d, stem + ".json")))
        bgc = np.median(np.concatenate([img[5:60, 5:60].reshape(-1, 3), img[-60:-5, 5:60].reshape(-1, 3)]), 0)
        dist = np.linalg.norm(img.astype(np.float32) - bgc, axis=2)
        real = np.clip((dist - 14) / 20, 0, 1)
        sm = lambda k: np.clip(cv2.GaussianBlur(cv2.erode((lab == k).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 1.0), 0, 1) * (real if k == 5 else 1.0)
        if write:
            img = self._write(img, write)
        self.P = {n: crop(img, sm(k)) for k, n in ((1, "body"), (2, "flapL"), (3, "flapR"), (4, "tube"), (5, "hand"))}
        B = J["body"]
        fx0, fy0, fx1, fy1 = B["front"]
        self.Lg = 640.0                      # leg length in sheet pixels (the tube is laid along a curve this long)
        self.Hb = fy1 - fy0 + B["sk"]
        self.Htot = self.Lg + self.Hb
        q, tx0, ty0 = self.P["tube"]
        T = J["tube"]
        self.tlx, self.tly0, self.tly1 = T["x"] - tx0, T["y0"] - ty0, T["y1"] - ty0
        # flap source quads (hinge edge first): the fold line is the bottom edge of the painted flap
        self.fq = {}
        for n in ("flapL", "flapR"):
            q, x0, y0 = self.P[n]
            hg = J[n]["hinge"]
            tip_y = J[n]["tip"][1] - y0
            self.fq[n] = np.float32([[hg[0][0] - x0, hg[0][1] - y0], [hg[1][0] - x0, hg[1][1] - y0], [hg[1][0] - x0, tip_y], [hg[0][0] - x0, tip_y]])

    def _write(self, img, txt):
        """Dad's marker on the front face (drawn before the parts are cut, so it bends and grades with the box)"""
        x0, y0, x1, y1 = self.J["body"]["write"]
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, img.shape[1], img.shape[0])
        c = cairo.Context(s)
        c.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        words = txt.split(" ")
        lines = [" ".join(words[:2]), " ".join(words[2:])] if len(words) > 2 else [txt]
        for i, ln in enumerate(lines):
            c.set_font_size(118)
            e = c.text_extents(ln)
            cx, cy = (x0 + x1) / 2, y0 + 60 + i * 112
            c.save(), c.translate(cx, cy), c.rotate(-0.06)
            c.move_to(-e[4] / 2 - e[0], 0), c.text_path(ln)
            c.set_source_rgba(0.06, 0.06, 0.08, 0.92), c.fill()
            c.restore()
        # an arrow: THIS WAY UP, the way Dad draws it
        c.set_source_rgba(0.06, 0.06, 0.08, 0.85), c.set_line_width(9), c.set_line_cap(cairo.LINE_CAP_ROUND)
        ax, ay = x1 - 30, y1 + 70
        c.move_to(ax, ay + 120), c.line_to(ax, ay), c.move_to(ax - 30, ay + 34), c.line_to(ax, ay), c.line_to(ax + 30, ay + 34), c.stroke()
        c.move_to(ax - 70, ay + 120), c.line_to(ax - 70, ay), c.move_to(ax - 100, ay + 34), c.line_to(ax - 70, ay), c.line_to(ax - 40, ay + 34), c.stroke()
        s.flush()
        a = np.frombuffer(s.get_data(), np.uint8).reshape(img.shape[0], s.get_stride() // 4, 4)[:, :img.shape[1]].astype(np.float32)
        al = a[..., 3:] / 255
        return np.clip(img * (1 - al) + a[..., :3], 0, 255).astype(np.uint8)

    def src(self, n, p):
        q, x0, y0 = self.P[n]
        return p[0] - x0, p[1] - y0

    def tube(self, L, pts, s, w=1.0, taper=0.15, grade=None):
        """the paper tube along a smooth curve through pts (screen); returns the angle at the end"""
        P = np.array(pts, np.float32)
        if len(P) == 3:
            u = np.linspace(0, 1, 40)[:, None]
            c1 = 2 * P[1] - 0.5 * (P[0] + P[2])
            C_ = (1 - u) ** 2 * P[0] + 2 * u * (1 - u) * c1 + u * u * P[2]
        else:
            C_ = P
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]
        Ltot = float(d[-1])
        q = self.P["tube"][0]
        if grade is not None:
            q = np.concatenate([q[..., :3] * np.array(grade, np.float32), q[..., 3:]], 2)
        Lsrc = self.tly1 - self.tly0
        n = max(6, int(Ltot / (26 * s)))
        kv = Ltot / Lsrc
        hs = Lsrc / n
        for i in range(n):
            v0 = self.tly0 + i * hs
            y0, y1 = int(max(0, v0 - hs * 0.45)), int(min(q.shape[0], v0 + hs * 1.45))
            mid = (i + 0.5) / n * Ltot
            x, y = np.interp(mid, d, C_[:, 0]), np.interp(mid, d, C_[:, 1])
            a, b = min(Ltot, mid + 14 * s), max(0, mid - 14 * s)
            dx, dy = np.interp(a, d, C_[:, 0]) - np.interp(b, d, C_[:, 0]), np.interp(a, d, C_[:, 1]) - np.interp(b, d, C_[:, 1])
            ang = math.atan2(-dx, dy)
            paste4(L, q[y0:y1], affine(s * w * (1 - taper * i / n), kv, ang, self.tlx, (v0 + hs / 2) - y0, x, y))
        dx, dy = C_[-1] - C_[-4]
        return math.atan2(-dx, dy)

    def mouth(self, L, A, B, C, D, open_, t, red=0.0):
        """the opening (front edge A-B, back edge D-C on screen) grows into a dark throat with packing-peanut teeth"""
        def f(c):
            gr = cairo.LinearGradient(0, min(A[1], B[1]), 0, min(C[1], D[1]))
            gr.add_color_stop_rgba(0, 0.02, 0.015, 0.02, 1)
            gr.add_color_stop_rgba(1, 0.10 + 0.25 * red, 0.04, 0.03, 1)
            c.move_to(*A), c.line_to(*B), c.line_to(*C), c.line_to(*D), c.close_path()
            c.set_source(gr), c.fill()
            r = np.random.default_rng(3)
            for edge, k in (((A, B), 1.0), ((D, C), 0.8), ((A, D), 0.9), ((B, C), 0.9)):
                P0, P1 = np.float32(edge[0]), np.float32(edge[1])
                Lp = float(np.linalg.norm(P1 - P0))
                n = max(4, int(Lp / 34))
                cen = (np.float32(A) + np.float32(B) + np.float32(C) + np.float32(D)) / 4
                for i in range(n):
                    p = P0 + (P1 - P0) * (i + 0.5) / n
                    inward = cen - p
                    inward /= (np.linalg.norm(inward) + 1e-6)
                    ln = (26 + 22 * r.random()) * k * min(1.0, open_)
                    tip = p + inward * ln
                    w_ = 13 + 4 * r.random()
                    nx, ny = -inward[1], inward[0]
                    c.move_to(p[0] + nx * w_, p[1] + ny * w_)
                    c.curve_to(tip[0] + nx * w_ * 0.6, tip[1] + ny * w_ * 0.6, tip[0] - nx * w_ * 0.6, tip[1] - ny * w_ * 0.6, p[0] - nx * w_, p[1] - ny * w_)
                    c.close_path()
                    c.set_source_rgba(0.95, 0.93, 0.86, 1), c.fill_preserve()
                    c.set_source_rgba(0.55, 0.50, 0.42, 1), c.set_line_width(2.5), c.stroke()
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        f(cairo.Context(s))
        s.flush()
        a = np.frombuffer(s.get_data(), np.uint8).reshape(H, s.get_stride() // 4, 4)[:, :W].astype(np.float32)
        al = a[..., 3:] / 255
        L[:] = L * (1 - al) + a

    def draw(self, f, X, Y, h, lean=0.0, flap=0.0, eyes=0.0, look=(0.0, 0.0), breath=0.0, open_=0.0, legs=None, armL=None, armR=None, grade=None,
             alpha=1.0, mask=None, out=None, t=0.0, red=0.0, legs_on=True, flapL=None, flapR=None, squash=1.0, sit=False):
        """feet on screen (X, Y), h = height on screen (feet to top rim). legs = ((kneeLx, kneeLy, footLx, footLy), (... R)) in screen px, else straight.
        armL/armR = (elbow x, y, hand x, y[, hand scale, hand turn])"""
        J, B = self.J, self.J["body"]
        s = h / self.Htot
        G = None if grade is None else np.array(grade, np.float32)
        gr = lambda q: q if G is None else np.concatenate([np.minimum(q[..., :3] * G, q[..., 3:]), q[..., 3:]], 2)
        L = np.zeros((H, W, 4), np.float32)
        bs = s * (1 + 0.02 * breath)
        fx0, fy0, fx1, fy1 = B["front"]
        foot = B["foot"]
        hip = np.array([X, Y - (0.0 if sit else self.Lg * s * squash)])
        if sit:
            legs_on = False
        Mb = affine(bs, bs * squash, lean, *self.src("body", foot), hip[0], hip[1])
        bp = lambda p: Mb @ np.float32([*self.src("body", p), 1])
        # legs first (behind the body)
        if legs_on:
            for i, hp in enumerate(B["hips"]):
                P = bp(hp)
                if legs:
                    kx, ky, fxp, fyp = legs[i]
                    pts = [P, (kx, ky), (fxp, fyp)]
                else:
                    pts = [P, (P[0], (P[1] + Y) / 2), (P[0] + (X - hip[0]) * 0.2, Y)]
                self.tube(L, pts, s, 1.0, 0.10, G)
        paste4(L, gr(self.P["body"][0]), Mb)
        # the opening: front edge A-B, back edge D-C
        sd, sk = B["sd"], B["sk"]
        A, Bp, Cp, D = bp((fx0, fy0)), bp((fx1, fy0)), bp((fx1 + sd, fy0 - sk)), bp((fx0 + sd, fy0 - sk))
        if open_ > 0.02:
            up = np.float32([math.sin(lean), -math.cos(lean)])
            grow = open_ * 360 * s
            C2, D2 = Cp + up * grow, D + up * grow
            self.mouth(L, A, Bp, C2, D2, open_, t, red)
            D_, C_ = D2, C2
        else:
            D_, C_ = D, Cp
        # flaps, hinged on the left edge (A-D) and the right edge (B-C)
        fl = flap if flapL is None else flapL
        fr = flap if flapR is None else flapR
        half = (fx1 - fx0) / 2 * bs
        up = np.float32([math.sin(lean), -math.cos(lean)])
        rt = np.float32([math.cos(lean), math.sin(lean)])
        for n, phi, h0, h1, sgn in (("flapL", fl, A, D_, 1), ("flapR", fr, Bp, C_, -1)):
            ph = phi * math.pi / 2
            v = rt * sgn * half * math.cos(ph) + up * half * math.sin(ph) * 0.95
            q = self.P[n][0]
            shade_k = 1.08 - 0.32 * min(1.0, abs(math.sin(ph)))
            q = np.concatenate([np.minimum(q[..., :3] * shade_k, q[..., 3:]), q[..., 3:]], 2)
            dst = [h0, h1, h1 + v, h0 + v]
            if sgn < 0:
                dst = [h0, h1, h1 + v, h0 + v]
            paste_quad(L, gr(q), self.fq[n] if sgn > 0 else self.fq[n][[1, 0, 3, 2]], dst)
        # arms + hands
        sh = [bp(p) for p in B["shoulders"]]
        for i, a in ((0, armL), (1, armR)):
            if a:
                ang = self.tube(L, [sh[i], (a[0], a[1]), (a[2], a[3])], s * 0.9, 0.9, 0.2, G)
                hk = (a[4] if len(a) > 4 else 1.0)
                flip = -1 if i == 0 else 1
                Mh = affine(s * hk * flip, s * hk, ang + (a[5] if len(a) > 5 else 0.0), *self.src("hand", J["hand"]["wrist"]), a[2], a[3])
                paste4(L, gr(self.P["hand"][0]), Mh)
        # the eyes: a glint in each slot
        slots = [bp(p) for p in B["slots"]]
        if eyes > 0:
            sc = max(1, int(round(s * 9)))
            for (x, y) in slots:
                gx, gy = x + look[0] * 26 * s, y + look[1] * 8 * s
                for rr, col, k in ((max(3, int(s * 26)), (90, 160, 255), 0.35), (max(2, int(s * 11)), (215, 240, 255), 1.0)):
                    gl = np.zeros_like(L)
                    cv2.circle(gl, (int(gx), int(gy)), rr, (*col, 255), -1, cv2.LINE_AA)
                    gl = cv2.GaussianBlur(gl, (0, 0), max(1.0, rr * 0.35))
                    ga = gl[..., 3:] / 255 * eyes * k
                    L[..., :3] = L[..., :3] * (1 - ga) + gl[..., :3] * ga
                    L[..., 3:] = np.maximum(L[..., 3:], 255 * ga)
        if out is not None:
            out["s"], out["slots"] = s, [tuple(p) for p in slots]
            out["top"] = tuple(bp(B["top"]))
            out["open"] = [tuple(A), tuple(Bp), tuple(Cp), tuple(D)]
            out["front"] = [tuple(A), tuple(Bp), tuple(bp((fx1, fy1))), tuple(bp((fx0, fy1)))]
            out["write"] = tuple(bp(((B["write"][0] + B["write"][2]) / 2, (B["write"][1] + B["write"][3]) / 2)))
            out["sh"] = [tuple(p) for p in sh]
            out["hip"] = tuple(hip)
        return comp(f, L, mask, None, alpha)

    def feet_for(self, fx, fy, h, lean=0.0):
        """feet position that puts the middle between the eyes on screen (fx, fy)"""
        s = h / self.Htot
        B = self.J["body"]
        ey = B["slots"][0][1]
        up = np.array([math.sin(lean), -math.cos(lean)])
        d = up * ((B["foot"][1] - ey) * s) + np.array([0, -self.Lg * s])
        return fx - d[0], fy - d[1]
