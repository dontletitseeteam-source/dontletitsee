"""THE FIFTH NOTE (In This Town #21) as a puppet: paint_notes.py painted its parts (neon sticky notes, note by note) in #18's balloon layout, so
balloon.Bal's skeleton (seg / bulb / draw) moves it. This file adds its live face:
- two canary-yellow sticky notes for eyes (their bottoms lift as it breathes), a black-marker eye on each: a ring, a pin pupil that looks round, an
  angry brow;
- a black-marker grin across the blue notes; mouth 0..1 tears it open: a ragged dark hole with white torn-paper edges and paper teeth."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from balloon import Bal, surf_rgba, W, H
from sweep import crop
from pads import snote, marker_eye, YEL, INK


class Note(Bal):
    def __init__(self, d, stem="NOTE"):
        img = cv2.imread(os.path.join(d, stem + ".png"))
        lab = cv2.imread(os.path.join(d, stem + "_parts.png"), 0)
        self.J = J = json.load(open(os.path.join(d, stem + ".json")))
        sm = lambda k: np.clip(cv2.GaussianBlur(cv2.erode((lab == k).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 0.9), 0, 1)
        self.P = {n: crop(img, sm(k)) for k, n in ((1, "torso"), (2, "head"), (3, "seg"), (4, "hand"), (5, "foot"), (6, "gold"), (7, "black"), (8, "hat"))}
        T = J["torso"]
        self.LEG, self.ARM, self.NK = 330.0, 300.0, 50.0
        self.Lg = 2 * self.LEG + 36
        self.Hhead = J["head"]["knot"][1] - J["head"]["top"][1]
        self.Htot = self.Lg + (T["hip"][1] - T["neck"][1]) + self.NK + self.Hhead
        self.kidface = None
        self.cache = {}
        rs = np.random.default_rng(5)
        self.tear = [(rs.uniform(0.75, 1.25), rs.uniform(-0.25, 0.25)) for _ in range(28)]

    def face(self, L, Mh, hs, look_at=1.0, look=(0.0, 0.0), eyes=1.0, mouth=0.0, grin=1.0, t=0.0, G=None, wide=0.0):
        Jh = self.J["head"]
        g = (1.0, 1.0, 1.0) if G is None else (float(G[2]), float(G[1]), float(G[0]))
        P = lambda p: Mh @ np.float32([*self.src("head", p), 1])
        ang = math.atan2(Mh[1, 0], Mh[0, 0])
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        c.set_line_join(cairo.LINE_JOIN_ROUND), c.set_line_cap(cairo.LINE_CAP_ROUND)
        ink = tuple(INK[i] * g[i] for i in range(3))
        # ---- the mouth: a marker grin, or torn open
        mx, my = P(Jh["mouth"])
        mo = max(0.0, min(1.2, mouth))
        c.save(), c.translate(mx, my + 14 * hs), c.rotate(ang)
        Wm = 128 * hs * (0.9 + 0.1 * grin)
        if mo > 0.03:
            rx, ry = Wm * (0.75 + 0.25 * mo), (14 + 86 * mo) * hs
            n = len(self.tear)
            pts = []
            for j in range(n):   # a ragged ellipse
                q = 2 * math.pi * j / n
                k, d = self.tear[j]
                rr = 1 + 0.10 * (k - 1) + 0.04 * math.sin(t * 9 + j)
                pts.append((rx * rr * math.cos(q + d * 0.08), ry * rr * math.sin(q + d * 0.08)))
            c.new_path()
            for j, p in enumerate(pts):
                (c.line_to if j else c.move_to)(*p)
            c.close_path()
            c.set_source_rgba(0.96 * g[0], 0.97 * g[1], 0.99 * g[2], 1), c.set_line_width(16 * hs), c.stroke_preserve()   # torn white paper core
            hg = cairo.RadialGradient(0, 0, 0, 0, 0, max(rx, ry))
            hg.add_color_stop_rgba(0, 0.0, 0.0, 0.0, 1), hg.add_color_stop_rgba(0.75, 0.10 * g[0], 0.02, 0.05 * g[2], 1), hg.add_color_stop_rgba(1, 0.22 * g[0], 0.05, 0.10 * g[2], 1)
            c.set_source(hg), c.fill()
            for row, sg in ((0, 1), (1, -1)):   # paper teeth: torn white shreds pointing in
                m_ = 8
                for j in range(m_):
                    u0, u1 = -0.82 + 1.64 * j / m_, -0.82 + 1.64 * (j + 1) / m_
                    um = (u0 + u1) / 2
                    yb = -sg * ry * math.sqrt(max(0.0, 1 - um * um)) * 0.92
                    tip = yb + sg * (20 + 12 * (j % 2) + 14 * mo) * hs
                    c.move_to(u0 * rx, -sg * ry * math.sqrt(max(0.0, 1 - u0 * u0)) * 0.92), c.line_to(um * rx + 3 * hs * math.sin(j * 3.1), tip)
                    c.line_to(u1 * rx, -sg * ry * math.sqrt(max(0.0, 1 - u1 * u1)) * 0.92), c.close_path()
                    c.set_source_rgba(0.97 * g[0], 0.96 * g[1], 0.92 * g[2], 1), c.fill()
            # the marker grin stretched round the hole
            c.save(), c.scale(1, ry / rx), c.arc(0, 0, rx * 1.16, math.pi * 0.12, math.pi * 0.88), c.restore()
            c.set_source_rgba(*ink, 1), c.set_line_width(10 * hs), c.stroke()
        else:
            up = lambda x: -26 * hs + 20 * hs * grin * (1 - (x / Wm) ** 2)
            lo = lambda x: -26 * hs + (34 + 50 * grin) * hs * (1 - (x / Wm) ** 2)
            c.set_source_rgba(0.98 * g[0], 0.98 * g[1], 0.96 * g[2], 0.85)   # the marker grin filled pale (the white paper torn a little)
            c.new_path()
            for j in range(31):
                x = -Wm + 2 * Wm * j / 30
                (c.line_to if j else c.move_to)(x, up(x))
            for j in range(30, -1, -1):
                x = -Wm + 2 * Wm * j / 30
                c.line_to(x, lo(x))
            c.close_path(), c.fill()
            c.set_source_rgba(*ink, 1), c.set_line_width(10 * hs)
            for fn in (up, lo):
                c.new_path()
                for j in range(31):
                    x = -Wm + 2 * Wm * j / 30
                    (c.line_to if j else c.move_to)(x, fn(x))
                c.stroke()
            for j in range(1, 10):
                x = -Wm + 2 * Wm * j / 10
                c.move_to(x, up(x)), c.line_to(x * 1.02, lo(x)), c.set_line_width(7 * hs), c.stroke()
        c.restore()
        # ---- the eyes: two yellow notes, a marker eye on each
        br = 0.5 + 0.5 * math.sin(t * 2.6)
        for i, e in enumerate(Jh["eyes"]):
            ex, ey = P(e)
            sg = -1 if i == 0 else 1
            sz = 128 * hs * (1 + 0.04 * wide)
            na = ang + sg * 0.10 + 0.03 * math.sin(t * 1.7 + i)
            snote(c, ex, ey - 4 * hs, sz, na, tuple(YEL[j] * g[j] for j in range(3)), lift=0.10 + 0.10 * br, curl=0.16, side=-sg, b=1.0)
            rngd = ((-0.5, -0.2), (0.45, 0.35))[i]
            dx = rngd[0] * (1 - look_at) + look[0] * look_at + 0.05 * math.sin(t * 5 + i)
            dy = rngd[1] * (1 - look_at) + look[1] * look_at
            marker_eye(c, ex, ey + 4 * hs, 34 * hs, na, max(0.0, min(1.0, eyes)), (dx, dy), wide, side=sg, lw=8 * hs, ink=ink)
        a = surf_rgba(s, W, H)
        al = a[..., 3:] / 255
        L[:] = L * (1 - al) + a
