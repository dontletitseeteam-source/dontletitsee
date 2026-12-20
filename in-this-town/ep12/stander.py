"""THE STANDER (In This Town #12) as a puppet + the four ordinary yard inflatables as sprites that deflate.
paint_stander.py painted both sheets in parts, localgen.py blended each once (img2img 0.38), this file takes them apart again.
The Stander: legs swing from the hips, the body bends and BREATHES (it swells a little on each huss), arms swing from the shoulders, the head tilts on the
neck; the painted eyes come alive (glossy, a moving glint, they grow) and the painted smile opens into a mouth wider than its face (rings of teeth)."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from tree import affine
from sweep import crop, paste4, comp

W, H = 1080, 1920
PADH = 460  # room below the face for a mouth bigger than the face


class Stander:
    def __init__(self, d, stem="STANDER"):
        img = cv2.imread(os.path.join(d, stem + ".png"))
        lab = cv2.imread(os.path.join(d, stem + "_parts.png"), 0)
        self.J = J = json.load(open(os.path.join(d, stem + ".json")))
        sm = lambda k: np.clip(cv2.GaussianBlur(cv2.erode((lab == k).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 1.0), 0, 1)
        self.P = {}
        for k, n in ((2, "body"), (3, "legL"), (4, "legR"), (5, "armL"), (6, "armR")):
            self.P[n] = crop(img, sm(k))
        q, hx, hy = crop(img, sm(1), 6)
        hh, hw = q.shape[:2]
        self.head = np.zeros((hh + PADH, hw + 2 * 160, 4), np.float32)
        self.head[:hh, 160:160 + hw] = q
        self.hox, self.hoy = hx - 160, hy
        Hd = J["head"]
        o = lambda p: (p[0] - self.hox, p[1] - self.hoy)
        self.hneck, self.hc, self.hr = o(Hd["neck"]), o(Hd["c"]), Hd["r"]
        self.eyes = [(*o(e[:2]), e[2], e[3]) for e in Hd["eyes"]]
        self.mouthp = o(Hd["mouth"][:2])
        self.mw = Hd["mouth"][2]
        self.Lg = J["legL"]["foot"][1] - J["legL"]["hip"][1]
        hips = J["body"]["hips"]
        self.hipc = ((hips[0][0] + hips[1][0]) / 2, (hips[0][1] + hips[1][1]) / 2)
        self.Lb = self.hipc[1] - J["body"]["neck"][1]
        self.Lh = Hd["neck"][1] - Hd["top"][1]
        self.Htot = self.Lg + self.Lb + self.Lh

    def src(self, n, p):
        q, x0, y0 = self.P[n]
        return p[0] - x0, p[1] - y0

    def face(self, eyes=0.0, mouth=0.0, look=(0.0, 0.0), t=0.0, bow=0.0):
        q = self.head
        if eyes < 0.02 and mouth < 0.02 and bow < 0.02:
            return q
        q = q.copy()
        h, w = q.shape[:2]
        bgra = np.zeros((h, w, 4), np.uint8)
        s = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
        c = cairo.Context(s)
        if mouth > 0.02:  # the painted smile opens: a dark crescent that grows past the face, rings of small vinyl-white teeth
            mx, my = self.mouthp
            rx = self.mw * (0.95 + 0.25 * min(mouth, 1.0) + 1.1 * max(0.0, mouth - 1.0))
            ry = 8 + 70 * min(mouth, 1.0) + 190 * max(0.0, mouth - 1.0)
            cy = my - 6 + ry * 0.40
            c.save(), c.translate(mx, cy), c.scale(rx, ry), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()
            g = cairo.RadialGradient(mx, cy - ry * 0.2, 1, mx, cy, max(rx, ry))
            g.add_color_stop_rgba(0, 0.02, 0.0, 0.0, 1)
            g.add_color_stop_rgba(0.75, 0.10, 0.01, 0.02, 1)
            g.add_color_stop_rgba(1, 0.45, 0.05, 0.07, 1)
            c.set_source(g), c.fill_preserve()
            c.set_source_rgba(0.62, 0.08, 0.10, 1), c.set_line_width(7 + 4 * min(mouth, 1)), c.stroke()
            if mouth > 0.45:
                for k in range(3):
                    rr_ = 0.88 - 0.19 * k
                    n = 30 - 5 * k
                    for i in range(n):
                        a = 2 * math.pi * i / n + k * 0.1
                        x, y = mx + math.cos(a) * rx * rr_, cy + math.sin(a) * ry * rr_
                        c.move_to(x - math.sin(a) * 6, y + math.cos(a) * 6)
                        c.line_to(x - math.cos(a) * (16 - 3 * k), y - math.sin(a) * (20 - 4 * k))
                        c.line_to(x + math.sin(a) * 6, y - math.cos(a) * 6)
                        c.close_path()
                        c.set_source_rgba(0.93, 0.93, 0.90, min(1, (mouth - 0.45) * 2.5) * (0.97 - 0.22 * k))
                        c.fill()
        if eyes > 0.02:  # the painted eyes come alive: bigger, glossy, a glint that moves and a thin red ring
            for ex, ey, rx, ry in self.eyes:
                k = 1 + 0.45 * eyes
                c.save(), c.translate(ex, ey), c.scale(rx * k, ry * k), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()
                c.set_source_rgba(0.03, 0.02, 0.03, min(1, eyes * 1.5)), c.fill()
                c.save(), c.translate(ex, ey), c.scale(rx * k * 0.55, ry * k * 0.55), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()
                c.set_source_rgba(0.75, 0.05, 0.05, 0.55 * eyes), c.set_line_width(0.12), c.stroke()
                gx, gy = ex + look[0] * rx * 0.45 - rx * 0.2, ey + look[1] * ry * 0.35 - ry * 0.25
                g = cairo.RadialGradient(gx, gy, 0, gx, gy, rx * 0.5)
                g.add_color_stop_rgba(0, 1, 1, 1, eyes)
                g.add_color_stop_rgba(0.45, 1, 1, 1, 0.9 * eyes)
                g.add_color_stop_rgba(1, 1, 1, 1, 0)
                c.arc(gx, gy, rx * 0.5, 0, 2 * math.pi), c.set_source(g), c.fill()
        if bow > 0.02:  # a big red gift bow on top of its cap (Christmas morning)
            bx, by = self.hc[0] + 40, self.hc[1] - self.hr * 1.25
            for sd in (-1, 1):
                c.save(), c.translate(bx + sd * 70, by), c.rotate(sd * 0.35), c.scale(80, 46), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()
                c.set_source_rgba(0.80, 0.06, 0.10, bow), c.fill_preserve()
                c.set_source_rgba(0.45, 0.02, 0.05, bow), c.set_line_width(5), c.stroke()
            for sd in (-1, 1):
                c.move_to(bx, by + 10), c.line_to(bx + sd * 60, by + 120), c.line_to(bx + sd * 24, by + 118), c.close_path()
                c.set_source_rgba(0.75, 0.05, 0.09, bow), c.fill()
            c.arc(bx, by, 30, 0, 2 * math.pi), c.set_source_rgba(0.9, 0.12, 0.15, bow), c.fill()
            c.arc(bx - 8, by - 10, 9, 0, 2 * math.pi), c.set_source_rgba(1, 0.7, 0.7, 0.6 * bow), c.fill()
        s.flush()
        a = bgra[..., 3:].astype(np.float32) / 255
        col = bgra[..., :3].astype(np.float32)
        q[..., 3:] = np.maximum(q[..., 3:], a * 255) if (mouth > 0.9 or bow > 0.02) else q[..., 3:]
        inside = np.ones_like(a) if (mouth > 0.9 or bow > 0.02) else q[..., 3:] / 255
        q[..., :3] = q[..., :3] * (1 - a * inside) + col * inside
        return q

    def head_at(self, X, Y, h, lean=0.0, head_ang=0.0, stretch=1.0, thin=1.0):
        J = self.J
        s = h / self.Htot
        hipC = (X, Y - self.Lg * s * stretch)
        sx, sy = self.src("body", self.hipc)
        Mb = affine(s * thin, s, lean, sx, sy, hipC[0], hipC[1])
        N = Mb @ np.float32([*self.src("body", J["body"]["neck"]), 1])
        Mh = affine(s, s, lean + head_ang, self.hneck[0], self.hneck[1], N[0], N[1] + 10 * s)
        return Mh @ np.float32([self.hc[0], self.hc[1], 1])

    def feet_for(self, fx, fy, h, **k):
        hx, hy = self.head_at(0.0, 0.0, h, **k)
        return fx - hx, fy - hy

    def draw(self, f, X, Y, h, t=0.0, lean=0.0, hipL=0.0, hipR=0.0, armL=0.0, armR=0.0, head_ang=0.0, eyes=0.0, mouth=0.0, look=(0.0, 0.0), stretch=1.0,
             breath=0.0, bow=0.0, parts=("legL", "legR", "body", "armL", "armR", "head"), mask=None, grade=None, alpha=1.0, out=None, thin=1.0):
        """feet on screen (X, Y), h = height on screen. breath 0..1 swells the body (it breathes; it is not blown up)."""
        J = self.J
        s = h / self.Htot
        L = np.zeros((H, W, 4), np.float32)
        hipC = np.array([X, Y - self.Lg * s * stretch])
        bx = s * thin * (1 + 0.10 * breath)
        by = s * (1 + 0.035 * breath)
        Mb = affine(bx, by, lean, self.src("body", self.hipc)[0], self.src("body", self.hipc)[1], hipC[0], hipC[1])
        bp = lambda p: Mb @ np.float32([*self.src("body", p), 1])
        for n, ang, hp in (("legL", hipL, J["body"]["hips"][0]), ("legR", hipR, J["body"]["hips"][1])):
            if n in parts:
                sx, sy = self.src(n, J[n]["hip"])
                P = bp(hp)
                paste4(L, self.P[n][0], affine(s * thin, s * stretch, ang, sx, sy, P[0], P[1]))
        if "body" in parts:
            paste4(L, self.P["body"][0], Mb)
        for n, ang, sp in (("armL", armL, J["body"]["shoulders"][0]), ("armR", armR, J["body"]["shoulders"][1])):
            if n in parts:
                sx, sy = self.src(n, J[n]["shoulder"])
                P = bp(sp)
                paste4(L, self.P[n][0], affine(s * thin, s, lean + ang, sx, sy, P[0], P[1]))
        N = bp(J["body"]["neck"])
        Mh = affine(s, s, lean + head_ang, self.hneck[0], self.hneck[1], N[0], N[1] + 10 * s)
        if "head" in parts:
            paste4(L, self.face(eyes, mouth, look, t, bow), Mh)
        if out is not None:
            out["head"] = tuple(Mh @ np.float32([self.hc[0], self.hc[1], 1]))
            out["mouth"] = tuple(Mh @ np.float32([self.mouthp[0], self.mouthp[1], 1]))
            out["eyes"] = [tuple(Mh @ np.float32([e[0], e[1], 1])) for e in self.eyes]
            out["s"] = s
            out["top"] = tuple(Mh @ np.float32([J["head"]["top"][0] - self.hox, J["head"]["top"][1] - self.hoy, 1]))
            out["hip"] = tuple(hipC)
            out["feet"] = [tuple(bp(J["body"]["hips"][i])) for i in (0, 1)]
        return comp(f, L, mask, grade, alpha)


class Infl:
    """the four ordinary inflatables: draw(f, name, X, Y, h, u) with u = 0 standing .. 1 flat on the ground (sags, leans, folds)"""
    NAMES = ("snowman", "reindeer", "penguin", "ginger")

    def __init__(self, d, stem="INFL"):
        img = cv2.imread(os.path.join(d, stem + ".png"))
        lab = cv2.imread(os.path.join(d, stem + "_parts.png"), 0)
        self.J = json.load(open(os.path.join(d, stem + ".json")))
        self.S = {}
        for k, n in enumerate(self.NAMES, 1):
            m = np.clip(cv2.GaussianBlur(cv2.erode((lab == k).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 1.0), 0, 1)
            q, x0, y0 = crop(img, m)
            b = self.J[n]["base"]
            self.S[n] = (q, b[0] - x0, b[1] - y0, self.J[n]["base"][1] - self.J[n]["top"][1])
        self._fold = {}

    def folds(self, n, shape):
        if n not in self._fold:
            h, w = shape
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            r = np.random.default_rng(len(n))
            f = np.zeros((h, w), np.float32)
            for _ in range(9):
                a, ph, fr = r.uniform(-0.6, 0.6), r.uniform(0, 6.28), r.uniform(0.025, 0.06)
                f += np.sin((xx * math.cos(a) + yy * math.sin(a)) * fr + ph)
            self._fold[n] = np.clip(f / 3, -1, 1)
        return self._fold[n]

    def draw(self, f, n, X, Y, h, u=0.0, t=0.0, lean=0.0, grade=None, alpha=1.0, wob=0.0):
        q, bx, by, hh = self.S[n]
        if u > 0.01:  # folds darken as the air goes out
            q = q.copy()
            fo = self.folds(n, q.shape[:2])
            k = 0.55 * min(1.0, u * 1.4)
            q[..., :3] *= (1 - k * np.clip(fo, 0, 1) * 0.6 - 0.12 * k)[..., None]
        s = h / hh
        sy = s * (1 - 0.84 * u ** 0.9)
        sx = s * (1 + 0.30 * u)
        ang = lean + (0.28 * u * (1 if n in ("snowman", "penguin") else -1)) * math.sin(min(1, u * 1.2) * math.pi * 0.9) + wob * math.sin(t * 9) * (1 - u)
        f = f.copy() if f.flags.writeable is False else f
        from tree import paste
        return paste(f, q, affine(sx, sy, ang, bx, by, X, Y), alpha, None if grade is None else np.array(grade, np.float32))
