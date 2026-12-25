"""THE SWEEP (In This Town #11) as a puppet: paint_sweep.py painted it in six parts, localgen.py blended it once, this file takes it apart again.
Legs swing from the hips (and can be stretched longer), the coat bends at the hips, the arms swing from the shoulders, the head tilts on the neck, the
ember eyes and the mouth are drawn live (shut -> embers -> a mouth wider than the face). draw() renders into its own layer so it can be clipped
(the legs inside the fireplace)."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from tree import affine

W, H = 1080, 1920
PADH = 420  # room below the face for a mouth bigger than the face


def crop(img, m, pad=6):
    ys, xs = np.where(m > 0.02)
    x0, y0, x1, y1 = max(0, xs.min() - pad), max(0, ys.min() - pad), min(img.shape[1], xs.max() + pad), min(img.shape[0], ys.max() + pad)
    q = np.dstack([img[y0:y1, x0:x1].astype(np.float32), m[y0:y1, x0:x1] * 255])
    q[..., :3] *= q[..., 3:] / 255
    return q, x0, y0


def paste4(L, rgba, M):
    """premultiplied rgba onto the premultiplied layer L (h, w, 4)"""
    h, w = rgba.shape[:2]
    c = (M @ np.float32([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]]).T).T
    x0, y0 = max(0, int(c[:, 0].min()) - 2), max(0, int(c[:, 1].min()) - 2)
    x1, y1 = min(W, int(c[:, 0].max()) + 3), min(H, int(c[:, 1].max()) + 3)
    if x1 <= x0 or y1 <= y0:
        return
    M2 = M.copy()
    M2[:, 2] -= (x0, y0)
    sc = math.sqrt(abs(M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]))
    o = cv2.warpAffine(rgba, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if sc < 0.5 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = o[..., 3:] / 255
    L[y0:y1, x0:x1] = L[y0:y1, x0:x1] * (1 - a) + o


def comp(f, L, mask=None, grade=None, alpha=1.0):
    """the layer over the frame; mask (H, W) 0..1 hides parts of it"""
    a = L[..., 3:] / 255 * alpha
    col = L[..., :3] * alpha
    if mask is not None:
        a = a * mask[..., None]
        col = col * mask[..., None]
    if grade is not None:
        col = np.minimum(col * np.array(grade, np.float32), 255 * a)
    return f * (1 - a) + col


class Sweep:
    def __init__(self, d, stem="SWEEP"):
        img = cv2.imread(os.path.join(d, stem + ".png"))
        lab = cv2.imread(os.path.join(d, stem + "_parts.png"), 0)
        self.J = J = json.load(open(os.path.join(d, stem + ".json")))
        sm = lambda k: np.clip(cv2.GaussianBlur(cv2.erode((lab == k).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 1.0), 0, 1)
        self.P = {}
        for k, n in ((2, "body"), (3, "legL"), (4, "legR"), (5, "armL"), (6, "armR")):
            q, x0, y0 = crop(img, sm(k))
            self.P[n] = (q, x0, y0)
        q, hx, hy = crop(img, sm(1), 6)
        hh, hw = q.shape[:2]
        self.head = np.zeros((hh + PADH, hw + 2 * 120, 4), np.float32)
        self.head[:hh, 120:120 + hw] = q
        self.hox, self.hoy = hx - 120, hy
        Hd = J["head"]
        o = lambda p: (p[0] - self.hox, p[1] - self.hoy)
        self.hneck, self.hc, self.hr = o(Hd["neck"]), o(Hd["c"]), Hd["r"]
        self.eyes = [(*o(e[:2]), e[2], e[3]) for e in Hd["eyes"]]
        self.mouthp = o(Hd["mouth"][:2])
        self.Lg = J["legL"]["foot"][1] - J["legL"]["hip"][1]
        hips = J["body"]["hips"]
        self.hipc = ((hips[0][0] + hips[1][0]) / 2, (hips[0][1] + hips[1][1]) / 2)
        self.Lb = self.hipc[1] - J["body"]["neck"][1]
        self.Lh = Hd["neck"][1] - Hd["top"][1]
        self.Htot = self.Lg + self.Lb + self.Lh

    def src(self, n, p):
        q, x0, y0 = self.P[n]
        return p[0] - x0, p[1] - y0

    def face(self, eyes=0.0, mouth=0.0, look=(0.0, 0.0), t=0.0):
        q = self.head
        if eyes < 0.02 and mouth < 0.02:
            return q
        q = q.copy()
        h, w = q.shape[:2]
        bgra = np.zeros((h, w, 4), np.uint8)
        s = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
        c = cairo.Context(s)
        if mouth > 0.02:
            mx, my = self.mouthp
            rx = 16 + 48 * min(mouth, 1.0) + 80 * max(0.0, mouth - 1.0)
            ry = 6 + 80 * min(mouth, 1.0) + 170 * max(0.0, mouth - 1.0)
            cy = my + ry * 0.45
            c.save(), c.translate(mx, cy), c.scale(rx, ry), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()
            g = cairo.RadialGradient(mx, cy - ry * 0.2, 1, mx, cy, max(rx, ry))
            g.add_color_stop_rgba(0, 0.0, 0.0, 0.0, 1)
            g.add_color_stop_rgba(0.7, 0.03, 0.01, 0.01, 1)
            g.add_color_stop_rgba(1, 0.25, 0.08, 0.04, 1)
            c.set_source(g), c.fill_preserve()
            c.set_source_rgba(0.10, 0.08, 0.08, 1), c.set_line_width(4 + 4 * min(mouth, 1)), c.stroke()
            if mouth > 0.6:  # rings of small soot-grey teeth, and an ember glow far down the throat
                for k in range(3):
                    rr_ = 0.86 - 0.2 * k
                    n = 26 - 4 * k
                    for i in range(n):
                        a = 2 * math.pi * i / n + k * 0.12
                        x, y = mx + math.cos(a) * rx * rr_, cy + math.sin(a) * ry * rr_
                        c.move_to(x - math.sin(a) * 5, y + math.cos(a) * 5)
                        c.line_to(x - math.cos(a) * (14 - 3 * k), y - math.sin(a) * (18 - 4 * k))
                        c.line_to(x + math.sin(a) * 5, y - math.cos(a) * 5)
                        c.close_path()
                        c.set_source_rgba(0.82, 0.80, 0.74, min(1, (mouth - 0.6) * 2.5) * (0.95 - 0.25 * k))
                        c.fill()
                g = cairo.RadialGradient(mx, cy + ry * 0.1, 1, mx, cy + ry * 0.1, ry * 0.45)
                g.add_color_stop_rgba(0, 1.0, 0.45, 0.10, 0.85 * min(1, mouth - 0.6))
                g.add_color_stop_rgba(1, 1.0, 0.25, 0.05, 0.0)
                c.save(), c.translate(0, 0), c.arc(mx, cy + ry * 0.1, ry * 0.45, 0, 2 * math.pi), c.set_source(g), c.fill(), c.restore()
        if eyes > 0.02:  # embers deep in the sockets
            fl = 0.85 + 0.15 * math.sin(t * 23) * math.sin(t * 7.1)
            for ex, ey, rx, ry in self.eyes:
                x, y = ex + look[0] * rx * 0.35, ey + look[1] * ry * 0.3
                g = cairo.RadialGradient(x, y, 0, x, y, rx * 1.1)
                g.add_color_stop_rgba(0, 1.0, 0.95, 0.75, eyes * fl)
                g.add_color_stop_rgba(0.18, 1.0, 0.55, 0.12, eyes * fl)
                g.add_color_stop_rgba(0.55, 0.85, 0.18, 0.04, 0.55 * eyes * fl)
                g.add_color_stop_rgba(1, 0.5, 0.05, 0.0, 0.0)
                c.arc(x, y, rx * 1.1, 0, 2 * math.pi), c.set_source(g), c.fill()
        s.flush()
        a = bgra[..., 3:].astype(np.float32) / 255
        col = bgra[..., :3].astype(np.float32)  # cairo gives premultiplied colour
        if mouth > 0.9:
            q[..., 3:] = np.maximum(q[..., 3:], a * 255)
            q[..., :3] = q[..., :3] * (1 - a) + col
        else:
            inside = q[..., 3:] / 255
            q[..., :3] = q[..., :3] * (1 - a * inside) + col * inside
        return q

    def head_at(self, X, Y, h, lean=0.0, head_ang=0.0, stretch=1.0, thin=1.0):
        """where the face centre lands on screen for this pose (no drawing)"""
        J = self.J
        s = h / self.Htot
        hipC = (X, Y - self.Lg * s * stretch)
        sx, sy = self.src("body", self.hipc)
        Mb = affine(s * thin, s, lean, sx, sy, hipC[0], hipC[1])
        N = Mb @ np.float32([*self.src("body", J["body"]["neck"]), 1])
        Mh = affine(s, s, lean + head_ang, self.hneck[0], self.hneck[1], N[0], N[1] + 10 * s)
        return Mh @ np.float32([self.hc[0], self.hc[1], 1])

    def feet_for(self, fx, fy, h, **k):
        """feet position that puts the face centre on screen (fx, fy)"""
        hx, hy = self.head_at(0.0, 0.0, h, **k)
        return fx - hx, fy - hy

    def draw(self, f, X, Y, h, t=0.0, lean=0.0, hipL=0.0, hipR=0.0, armL=0.0, armR=0.0, head_ang=0.0, eyes=0.0, mouth=0.0, look=(0.0, 0.0), stretch=1.0,
             parts=("legL", "legR", "body", "armL", "armR", "head"), mask=None, grade=None, alpha=1.0, out=None, thin=1.0):
        """feet (between the boots) on screen (X, Y), h = height on screen with stretch 1. Angles in radians (+ = clockwise on screen)."""
        J = self.J
        s = h / self.Htot
        L = np.zeros((H, W, 4), np.float32)
        hipC = np.array([X, Y - self.Lg * s * stretch])
        Mb = affine(s * thin, s, lean, self.src("body", self.hipc)[0], self.src("body", self.hipc)[1], hipC[0], hipC[1])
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
            paste4(L, self.face(eyes, mouth, look, t), Mh)
        if out is not None:
            out["head"] = tuple(Mh @ np.float32([self.hc[0], self.hc[1], 1]))
            out["mouth"] = tuple(Mh @ np.float32([self.mouthp[0], self.mouthp[1], 1]))
            out["eyes"] = [tuple(Mh @ np.float32([e[0], e[1], 1])) for e in self.eyes]
            out["s"] = s
            out["top"] = tuple(Mh @ np.float32([J["head"]["top"][0] - self.hox, J["head"]["top"][1] - self.hoy, 1]))
            out["hip"] = tuple(hipC)
        return comp(f, L, mask, grade, alpha)
