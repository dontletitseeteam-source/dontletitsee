"""THE EXTRA SECOND (In This Town #20) as a puppet: paint_tinsel.py painted its parts (hot-magenta tinsel, strand by strand) in #18's balloon layout, so
balloon.Bal's skeleton (seg / bulb / draw) moves it. This file adds its live face:
- gold glitter STAR party glasses (tilted inward: angry), dark lenses, a glowing white eye in each with a pin pupil that looks round;
- a dark grin with sharp teeth under them, a striped paper PARTY BLOWER clamped in the teeth: mouth 0..1 unrolls it (a toot), 0 = rolled up."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from balloon import Bal, surf_rgba, W, H
from sweep import crop


class Tin(Bal):
    def __init__(self, d, stem="TIN"):
        img = cv2.imread(os.path.join(d, stem + ".png"))
        lab = cv2.imread(os.path.join(d, stem + "_parts.png"), 0)
        self.J = J = json.load(open(os.path.join(d, stem + ".json")))
        sm = lambda k: np.clip(cv2.GaussianBlur(cv2.erode((lab == k).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 0.9), 0, 1)
        self.P = {n: crop(img, sm(k)) for k, n in ((1, "torso"), (2, "head"), (3, "seg"), (4, "hand"), (5, "foot"), (6, "gold"), (7, "black"), (8, "hat"))}
        T = J["torso"]
        self.LEG, self.ARM, self.NK = 330.0, 300.0, 60.0
        self.Lg = 2 * self.LEG + 36
        self.Hhead = J["head"]["knot"][1] - J["head"]["top"][1]
        self.Htot = self.Lg + (T["hip"][1] - T["neck"][1]) + self.NK + self.Hhead
        self.kidface = None
        self.cache = {}

    def face(self, L, Mh, hs, look_at=1.0, look=(0.0, 0.0), eyes=1.0, mouth=0.0, grin=1.0, t=0.0, G=None, wide=0.0):
        Jh = self.J["head"]
        g = (1.0, 1.0, 1.0) if G is None else (float(G[2]), float(G[1]), float(G[0]))
        P = lambda p: Mh @ np.float32([*self.src("head", p), 1])
        ang = math.atan2(Mh[1, 0], Mh[0, 0])
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        c.set_line_join(cairo.LINE_JOIN_ROUND), c.set_line_cap(cairo.LINE_CAP_ROUND)
        # ---- the grin + the party blower (under the glasses)
        mx, my = P(Jh["mouth"])
        c.save(), c.translate(mx, my + 6 * hs), c.rotate(ang)
        Wm = 120 * hs * (0.85 + 0.15 * grin)
        hgt = (30 + 26 * grin + 30 * min(1.0, mouth)) * hs
        c.move_to(-Wm, -12 * hs)
        c.curve_to(-Wm * 0.5, 6 * hs, Wm * 0.5, 6 * hs, Wm, -12 * hs)
        c.curve_to(Wm * 0.6, hgt, -Wm * 0.6, hgt, -Wm, -12 * hs)
        c.close_path()
        c.set_source_rgba(0.06 * g[0], 0.0, 0.04 * g[2], 1), c.fill()
        for row, sg in ((0, 1), (1, -1)):   # sharp white teeth, top and bottom rows
            n = 9
            for j in range(n):
                x0 = -Wm * 0.86 + 2 * Wm * 0.86 * j / n
                x1 = x0 + 2 * Wm * 0.86 / n
                xm = (x0 + x1) / 2
                yb = (-4 * hs if row == 0 else hgt * 0.72 - 4 * hs) - 6 * hs * (1 - (xm / Wm) ** 2) * (0 if row else -1)
                tip = yb + sg * (16 + 6 * (j % 2)) * hs
                c.move_to(x0, yb), c.line_to(xm, tip), c.line_to(x1, yb), c.close_path()
                c.set_source_rgba(0.97 * g[0], 0.95 * g[1], 0.90 * g[2], 1), c.fill()
        # the blower: a short striped mouthpiece in the teeth, then the paper tube, rolled (0) or unrolled (1) out to its right and down
        u = max(0.0, min(1.0, mouth))
        bx, by = 18 * hs, 14 * hs
        c.save(), c.translate(bx, by)
        c.rectangle(-8 * hs, -9 * hs, 44 * hs, 18 * hs)
        c.set_source_rgba(0.95 * g[0], 0.80 * g[1], 0.20 * g[2], 1), c.fill()
        Lt = (40 + 330 * u) * hs                       # straight part of the paper
        R0 = 26 * hs * (1 - u) + 4 * hs                # the coil left at its tip
        wpap = 30 * hs
        ang2 = 0.35 + 0.5 * (1 - u) + 0.08 * math.sin(t * 7) * u
        c.save(), c.translate(36 * hs, 0), c.rotate(ang2)
        nstr = 9
        for j in range(nstr):                          # magenta and gold stripes across the paper
            x0, x1 = Lt * j / nstr, Lt * (j + 1) / nstr
            c.rectangle(x0, -wpap / 2 * (1 - 0.25 * j / nstr), x1 - x0 + 0.5, wpap * (1 - 0.25 * j / nstr))
            c.set_source_rgba(*((1.0 * g[0], 0.12 * g[1], 0.6 * g[2]) if j % 2 == 0 else (1.0 * g[0], 0.82 * g[1], 0.25 * g[2])), 1), c.fill()
        c.translate(Lt, -R0)                           # the rolled-up rest: a spiral
        c.new_path()
        for k in range(60):
            q = k / 59 * 2.6 * math.pi
            rr = R0 * (1 - k / 75)
            (c.line_to if k else c.move_to)(rr * math.sin(q), R0 - rr * math.cos(q))
        c.set_source_rgba(1.0 * g[0], 0.15 * g[1], 0.62 * g[2], 1), c.set_line_width(wpap * 0.8), c.stroke_preserve()
        c.set_source_rgba(1.0 * g[0], 0.82 * g[1], 0.25 * g[2], 1), c.set_line_width(wpap * 0.25), c.stroke()
        c.restore(), c.restore(), c.restore()
        # ---- the star glasses
        e0, e1 = P(Jh["eyes"][0]), P(Jh["eyes"][1])
        R = 74 * hs * (1 + 0.06 * wide)
        c.save()
        c.move_to(*e0), c.line_to(*e1)
        c.set_source_rgba(0.20 * g[0], 0.14 * g[1], 0.05 * g[2], 1), c.set_line_width(16 * hs), c.stroke()
        c.restore()
        for i, (ex, ey) in enumerate((e0, e1)):
            sg = -1 if i == 0 else 1
            c.save(), c.translate(ex, ey), c.rotate(ang + sg * 0.28)   # tilted inward: angry
            c.new_path()
            for j in range(11):
                q = -math.pi / 2 + j * math.pi / 5
                rr = R if j % 2 == 0 else R * 0.50
                (c.line_to if j else c.move_to)(rr * math.cos(q), rr * math.sin(q))
            c.close_path()
            gr = cairo.LinearGradient(-R, -R, R, R)
            gr.add_color_stop_rgba(0, 1.0 * g[0], 0.92 * g[1], 0.45 * g[2], 1)
            gr.add_color_stop_rgba(0.5, 0.95 * g[0], 0.70 * g[1], 0.12 * g[2], 1)
            gr.add_color_stop_rgba(1, 0.62 * g[0], 0.40 * g[1], 0.05 * g[2], 1)
            c.set_source(gr), c.fill_preserve()
            c.set_source_rgba(0.25 * g[0], 0.15 * g[1], 0.03 * g[2], 1), c.set_line_width(5 * hs), c.stroke()
            rs = np.random.default_rng(7 + i)               # glitter
            for _ in range(26):
                a_, r_ = rs.uniform(0, 2 * math.pi), R * 0.8 * math.sqrt(rs.uniform())
                tw = 0.5 + 0.5 * math.sin(t * 9 + rs.uniform(0, 6))
                c.arc(r_ * math.cos(a_), r_ * math.sin(a_), (1.5 + 2.5 * tw) * hs, 0, 2 * math.pi)
                c.set_source_rgba(1, 1, 0.9, 0.5 + 0.5 * tw), c.fill()
            # the dark lens and the eye
            lr = R * 0.40
            c.arc(0, 0, lr, 0, 2 * math.pi), c.set_source_rgba(0.04, 0.02, 0.05, 1), c.fill()
            op = max(0.06, min(1.0, eyes))
            c.save(), c.scale(1, op)
            gl = cairo.RadialGradient(0, 0, 0, 0, 0, lr * 0.72)
            gl.add_color_stop_rgba(0, 1, 1, 1, 1), gl.add_color_stop_rgba(0.75, 1, 0.97, 0.95, 1), gl.add_color_stop_rgba(1, 1, 0.6, 0.85, 0.0)
            c.arc(0, 0, lr * 0.66, 0, 2 * math.pi), c.set_source(gl), c.fill()
            c.restore()
            c.restore()
            if eyes > 0.1:   # the pin pupil, unrotated so "look" is in screen terms
                rngd = ((-0.5, -0.2), (0.45, 0.35))[i]
                dx = rngd[0] * (1 - look_at) + look[0] * look_at + 0.05 * math.sin(t * 5 + i)
                dy = rngd[1] * (1 - look_at) + look[1] * look_at
                pr = lr * (0.17 - 0.06 * wide)
                c.arc(ex + dx * lr * 0.32, ey + dy * lr * 0.32 * op, pr, 0, 2 * math.pi)
                c.set_source_rgba(0.02, 0.0, 0.02, 1), c.fill()
        a = surf_rgba(s, W, H)
        al = a[..., 3:] / 255
        L[:] = L * (1 - al) + a
