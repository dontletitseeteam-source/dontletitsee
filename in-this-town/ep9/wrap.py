"""The wrapped ones (In This Town #9): the two blended white-paper figures (img/W_two, img/W_head + masks) are tinted and printed in code, so the same pictures give
the blue thing, Dad, Mom, the sister and the kid. They bend, hop, turn their heads and breathe (the paper is sucked in where the mouth is); the blue one
gets a torn hole with a live eye, and long dark arms."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from tree import affine, paste, prem

HERE = os.path.dirname(os.path.abspath(__file__))


def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (4, 2, 0)], np.float32) / 255


# paper colour, print, print colour, ribbon colour
LOOK = {"thing": ("2f7fe0", "stars", "f4f7ff", "ffc21a"), "dad": ("e2322e", "stripes", "fff2e2", "2fae62"), "mom": ("2ea860", "dots", "f9f2da", "ff5a4a"),
        "kid": ("ffc02e", "check", "ff8a1e", "e2322e"), "sis": ("ff7fb6", "dots", "fff4fa", "8a5cf0")}


def print_(kind, X, Y, S):
    """printed pattern, 0..1; X, Y in figure heights"""
    if kind == "dots":
        p = 0.032
        a, b = X / p, Y / p
        a = a + 0.5 * (np.floor(b) % 2)
        d = np.hypot(a - np.floor(a) - 0.5, b - np.floor(b) - 0.5) * p
        return np.clip((0.0072 - d) * S + 0.5, 0, 1)
    if kind == "stripes":
        p = 0.034
        a = (X * 0.80 + Y * 0.60) / p
        return np.clip((0.24 - np.abs(a - np.floor(a) - 0.5)) * p * S + 0.5, 0, 1)
    if kind == "check":
        p = 0.030
        a, b = X / p, Y / p
        return 0.5 * np.clip((0.25 - np.abs(a - np.floor(a) - 0.5)) * p * S + 0.5, 0, 1) + 0.5 * np.clip((0.25 - np.abs(b - np.floor(b) - 0.5)) * p * S + 0.5, 0, 1)
    p = 0.046  # stars
    a, b = X / p, Y / p
    a = a + 0.5 * (np.floor(b) % 2)
    i, j = np.floor(a), np.floor(b)
    u, w = a - i - 0.5, b - j - 0.5
    th = np.arctan2(w, u) + 1.7 * np.sin(i * 12.9 + j * 78.2)
    R = 0.30 * (0.55 + 0.45 * np.abs(2 * ((th * 5 / (2 * math.pi)) % 1) - 1) ** 1.2)
    return np.clip((R - np.hypot(u, w)) * p * S + 0.5, 0, 1)


def tint(img, rib, look, cx, top, S):
    paper, kind, ink, ribc = LOOK[look]
    h, w = rib.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    L = img.astype(np.float32).mean(2) / 255
    hw = 0.13
    X = np.arcsin(np.clip((xx - cx) / S / hw, -0.97, 0.97)) * hw  # the print runs around the body
    g = cv2.GaussianBlur(L, (0, 0), max(1.5, S / 260))
    gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    k = min(1.0, 1400 / S) * 0.035
    m = print_(kind, X + np.clip(gx, -.4, .4) * k, (yy - top) / S + np.clip(gy, -.4, .4) * k, S)[..., None]
    base = hexc(paper) * (1 - m) + hexc(ink) * m
    base = base * (1 - rib[..., None]) + hexc(ribc) * rib[..., None]
    Lp = np.clip((L - 0.10) / 0.72, 0, 1.25)[..., None]
    hi = np.clip(L - 0.80, 0, 1)[..., None] * 1.5
    col = base * (0.10 + 0.98 * Lp ** 1.15) + hi * (0.35 + 0.65 * base)
    return np.clip(col * 255, 0, 255)


class Wrapped:
    """one full figure; feet at (0, 0), height 1 = S source pixels"""

    def __init__(self, look, which="A", img=None, mask=None, J=None):
        d = os.environ.get("IMGDIR", os.path.join(HERE, "img"))
        img = cv2.imread(os.path.join(d, "W_two.png" if os.path.exists(os.path.join(d, "W_two.png")) else "W_two.jpg")) if img is None else img
        mask = cv2.imread(os.path.join(HERE, "masks", "W_two_mask.png")) if mask is None else mask
        J = json.load(open(os.path.join(HERE, "masks", "W_two.json"))) if J is None else J
        x0, x1 = (0, 545) if which == "A" else (545, 1088)
        j = J[which]
        al, rb = mask[:, x0:x1, 2].astype(np.float32) / 255, mask[:, x0:x1, 1].astype(np.float32) / 255
        self.cx, self.top, self.S = j["cx"] - x0, j["top"], j["S"]
        col = tint(img[:, x0:x1], rb, look, self.cx, self.top, self.S)
        self.q = prem(np.dstack([col, np.clip(cv2.erode(al, np.ones((3, 3))) * 255, 0, 255)]))
        P = 330 if look == "thing" else 70  # room to lean over
        self.q, self.cx = np.pad(self.q, ((0, 0), (P, P), (0, 0))), self.cx + P
        self.h, self.w = self.q.shape[:2]
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        self.v = (self.yy - self.top) / self.S

    def pose(self, lean=0.0, sway=0.0, nod=0.0, suck=0.0, puff=0.0, stretch=1.0, thin=1.0):
        """lean / sway = sideways push of the top (figure heights, quadratic / s-shaped); nod = head only; suck 0..1 = the mouth paper goes in; puff = chest"""
        S, v = self.S, self.v
        up = np.clip(1 - v, 0, 1.2)
        dx = (lean * up ** 2 + sway * np.sin(up * math.pi) + nod * np.clip((0.17 - v) / 0.10, 0, 1.4)) * S
        X, Y = self.xx - dx, self.yy
        if puff:
            g = np.exp(-((v - 0.30) / 0.13) ** 2)
            X = self.cx + (X - self.cx) / (1 + puff * g)
        mx, my = self.cx, self.top + 0.098 * S
        if suck:
            rx, ry = 0.040 * S, 0.030 * S
            u, w = (X - mx) / rx, (Y - my) / ry
            g = np.exp(-(u * u + w * w))
            X, Y = X + (X - mx) * 0.9 * suck * g, Y + (Y - my) * 0.9 * suck * g
        o = cv2.remap(self.q, X.astype(np.float32), Y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        if suck:
            x = self.xx - dx
            u, w = (x - mx) / (0.026 * S), (self.yy - my) / (0.017 * S)
            d = np.exp(-(u * u + w * w) ** 1.3)
            rim = np.exp(-(((np.sqrt(u * u + w * w) - 1.35) / 0.30) ** 2)) * np.clip(w + 0.2, 0, 1)
            an = np.arctan2(w, u)
            rays = (0.5 + 0.5 * np.cos(an * 11)) * np.exp(-((np.sqrt(u * u + w * w) - 1.5) / 0.7) ** 2)
            k = (1 - 0.80 * suck * d) * (1 - 0.30 * suck * rays) + 0.22 * suck * rim
            o[..., :3] = np.minimum(o[..., :3] * k[..., None], o[..., 3:])
        return o

    def draw(self, f, X, Y, ht, ang=0.0, flip=False, grade=None, alpha=1.0, sx=1.0, **k):
        """feet on screen point (X, Y), ht = height in screen pixels"""
        s = ht / self.S
        return paste(f, self.pose(**k), affine(-s * sx if flip else s * sx, s, ang, self.cx, self.top + self.S, X, Y), alpha, None if grade is None else np.array(grade, np.float32))

    def head(self, X, Y, ht, ang=0.0, y=0.075, flip=False, lean=0.0, sway=0.0, nod=0.0, **_):
        """where a point of the head (y in figure heights from the top) is on screen"""
        up = 1 - y
        dx = lean * up ** 2 + sway * math.sin(up * math.pi) + nod * max(0.0, min(1.4, (0.17 - y) / 0.10))
        px, py = (-dx if flip else dx) * ht, -(1 - y) * ht
        c, s = math.cos(ang), math.sin(ang)
        return X + c * px - s * py, Y + s * px + c * py


# ---------------- the torn one ----------------
_R = np.random.default_rng(12)
_N = 46
_JAG = 0.90 + 0.16 * np.interp(np.arange(_N) / _N * 11, np.arange(12), np.append(_R.uniform(-1, 1, 11), 0)) + _R.uniform(-0.10, 0.10, _N) * (np.arange(_N) % 2)
_JAG2 = _JAG + 0.05 + np.abs(0.17 * np.interp(np.arange(_N) / _N * 9, np.arange(10), np.append(_R.uniform(-0.3, 1, 9), 0.2))) + _R.uniform(0, 0.05, _N)
_VEIN = [(_R.uniform(0, 2 * math.pi), _R.uniform(0.45, 0.75), _R.uniform(-0.5, 0.5)) for _ in range(13)]


def ragged(c, x, y, r, jag, open_=1.0, ry=0.92):
    n = len(jag)
    for i in range(n):
        an = 2 * math.pi * i / n + 0.25
        p = (x + math.cos(an) * r * jag[i] * 1.12 * (0.35 + 0.65 * open_), y + math.sin(an) * r * jag[i] * ry * open_)
        (c.line_to if i else c.move_to)(*p)
    c.close_path()


def hole(c, x, y, r, open_=1.0, lid=0.0, look=(0.0, 0.0), pupil=1.0, eye=True, ry=0.92):
    """a ragged hole in the paper with an eye behind it (cairo context c, centre x, y, size r)"""
    if open_ <= 0.01:
        return
    c.save()
    c.set_line_join(cairo.LINE_JOIN_MITER)
    for k in range(4):  # soft shadow of the lifted edge
        ragged(c, x + 0.03 * r, y + 0.07 * r, r, _JAG2, open_, ry)
        c.set_source_rgba(0, 0, 0, 0.13), c.set_line_width(r * (0.30 - 0.07 * k)), c.stroke()
    ragged(c, x, y, r, _JAG2, open_, ry)
    g = cairo.LinearGradient(x, y - r, x, y + r)
    g.add_color_stop_rgb(0, 0.80, 0.79, 0.80), g.add_color_stop_rgb(1, 0.99, 0.98, 0.96)
    c.set_source(g), c.fill()
    ragged(c, x, y, r, _JAG, open_, ry)
    c.set_source_rgb(0.022, 0.016, 0.020), c.fill()
    if not eye:
        c.restore()
        return
    ragged(c, x, y, r, _JAG, open_, ry)
    c.clip()
    c.save()
    c.translate(x, y), c.scale(r, r)
    h = max(0.03, 1 - lid)
    g = cairo.RadialGradient(0, 0.1, 0.2, 0, 0, 1.15)
    g.add_color_stop_rgba(0, 0.30, 0.22, 0.24, 1), g.add_color_stop_rgba(0.72, 0.15, 0.10, 0.12, 1), g.add_color_stop_rgba(1, 0.02, 0.015, 0.02, 1)
    c.set_source(g), c.paint()
    c.save()
    c.move_to(-0.80, 0.02)  # almond of the lids
    c.curve_to(-0.45, -0.78 * h, 0.42, -0.80 * h, 0.82, -0.02)
    c.curve_to(0.45, 0.66 * h, -0.42, 0.68 * h, -0.80, 0.02)
    c.close_path()
    c.set_source_rgb(0.10, 0.06, 0.07), c.set_line_width(0.10), c.stroke_preserve()
    c.clip()
    g = cairo.RadialGradient(-0.1, -0.1, 0.1, 0, 0, 0.90)
    for a, col in ((0, (0.99, 0.97, 0.90)), (0.62, (0.95, 0.90, 0.78)), (1, (0.66, 0.42, 0.36))):
        g.add_color_stop_rgb(a, *col)
    c.set_source(g), c.paint()
    for an, r0, b in _VEIN:
        c.move_to(0.86 * math.cos(an), 0.86 * math.sin(an))
        c.curve_to(0.75 * math.cos(an + 0.15), 0.75 * math.sin(an + 0.15), (r0 + 0.1) * math.cos(an + b * 0.3), (r0 + 0.1) * math.sin(an + b * 0.3), r0 * math.cos(an + b * 0.4), r0 * math.sin(an + b * 0.4))
        c.set_source_rgba(0.78, 0.12, 0.10, 0.45), c.set_line_width(0.016), c.stroke()
    ix, iy = look[0] * 0.40, look[1] * 0.26
    g = cairo.RadialGradient(ix, iy, 0.05, ix, iy, 0.31)
    g.add_color_stop_rgb(0, 0.20, 0.07, 0.02), g.add_color_stop_rgb(0.55, 0.80, 0.42, 0.06), g.add_color_stop_rgb(0.85, 0.62, 0.22, 0.03), g.add_color_stop_rgb(1, 0.12, 0.05, 0.03)
    c.set_source(g), c.arc(ix, iy, 0.31, 0, 2 * math.pi), c.fill()
    c.set_source_rgb(0.01, 0.005, 0.01), c.arc(ix, iy, 0.15 * pupil, 0, 2 * math.pi), c.fill()
    c.set_source_rgba(1, 1, 1, 0.95), c.arc(ix - 0.10, iy - 0.13, 0.055, 0, 2 * math.pi), c.fill()
    c.set_source_rgba(0, 0, 0, 0.45), c.move_to(-1, -0.9), c.curve_to(-0.4, -0.50 * h, 0.4, -0.52 * h, 1, -0.9), c.close_path(), c.fill()  # shadow of the paper
    c.restore()
    c.restore()
    g = cairo.LinearGradient(x, y - r, x, y + 0.3 * r)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.85), g.add_color_stop_rgba(0.45, 0, 0, 0, 0.28), g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g), c.paint()
    c.restore()


def oncanvas(q, x0, y0, x1, y1, fn):
    """draw with cairo on a box of a premultiplied float picture (only where the picture is)"""
    x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(q.shape[1], int(x1)), min(q.shape[0], int(y1))
    roi = np.ascontiguousarray(np.clip(q[y0:y1, x0:x1], 0, 255).astype(np.uint8))
    h, w = roi.shape[:2]
    sf = cairo.ImageSurface.create_for_data(memoryview(roi.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
    c = cairo.Context(sf)
    c.set_operator(cairo.OPERATOR_ATOP)
    c.translate(-x0, -y0)
    fn(c)
    sf.flush()
    q = q.copy()
    q[y0:y1, x0:x1] = roi
    return q


EYEPOS = (0.030, 0.066)


class Torn:
    """mixin: the blue one with its hole. Set .tear = dict(open_, lid, look, pupil) before drawing"""
    tear = None

    def pose(self, **k):
        if not self.tear:
            return super().pose(**k)
        keep, S = self.q, self.S
        x, y, r = self.cx + EYEPOS[0] * S, self.top + EYEPOS[1] * S, 0.026 * S
        self.q = oncanvas(self.q, x - 2 * r, y - 2 * r, x + 2 * r, y + 2 * r, lambda c: hole(c, x, y, r, **self.tear))
        o = super().pose(**k)
        self.q = keep
        return o


class Thing(Torn, Wrapped):
    pass


class Head(Torn, Wrapped):
    """head and shoulders, big (img/W_head)"""

    def __init__(self, look):
        d = os.environ.get("IMGDIR", os.path.join(HERE, "img"))
        img = cv2.imread(os.path.join(d, "W_head.png" if os.path.exists(os.path.join(d, "W_head.png")) else "W_head.jpg"))
        mask, J = cv2.imread(os.path.join(HERE, "masks", "W_head_mask.png")), json.load(open(os.path.join(HERE, "masks", "W_head.json")))["A"]
        self.cx, self.top, self.S = J["cx"], J["top"], J["S"]
        col = tint(img, mask[..., 1].astype(np.float32) / 255, look, self.cx, self.top, self.S)
        self.q = prem(np.dstack([col, np.clip(cv2.erode(mask[..., 2], np.ones((3, 3))), 0, 255)]))
        self.h, self.w = mask.shape[:2]
        self.yy, self.xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        self.v = (self.yy - self.top) / self.S

    def put(self, f, X, Y, s, ang=0.0, grade=None, flip=False, y=0.085, **k):
        """the middle of its face on screen (X, Y), s = screen pixels per picture pixel"""
        return paste(f, self.pose(**k), affine(-s if flip else s, s, ang, self.cx, self.top + y * self.S, X, Y), 1.0, None if grade is None else np.array(grade, np.float32))


def limb(f, pts, w0, w1, base=(20, 15, 18), lit=(92, 74, 78), alpha=1.0):
    """a long dark arm or finger on the float frame f: tapered, rounded, lit from above. pts = joints"""
    n = len(pts) - 1
    P = np.array(pts, np.float32)
    ws = [w0 + (w1 - w0) * i / n for i in range(n + 1)]
    m_ = max(ws) / 2 + 4
    x0, y0 = np.maximum(0, np.floor(P.min(0) - m_)).astype(int)
    x1, y1 = np.minimum((f.shape[1], f.shape[0]), np.ceil(P.max(0) + m_)).astype(int)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return f
    hh = np.zeros((y1 - y0, x1 - x0), np.float32)  # height of the rounded limb
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    for (a, b), wa, wb in zip(zip(P, P[1:]), ws, ws[1:]):
        d = b - a
        L2 = float(d @ d) + 1e-6
        t = np.clip(((gx - a[0]) * d[0] + (gy - a[1]) * d[1]) / L2, 0, 1)
        r = (wa + (wb - wa) * t) / 2
        e2 = (gx - a[0] - t * d[0]) ** 2 + (gy - a[1] - t * d[1]) ** 2
        hh = np.maximum(hh, np.sqrt(np.clip(r * r - e2, 0, None)))
    al = np.clip(hh / 3.0, 0, 1)[..., None] * alpha
    nx, ny = cv2.Sobel(hh, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(hh, cv2.CV_32F, 0, 1, ksize=3) / 8
    nz = 1 / np.sqrt(nx * nx + ny * ny + 1)
    dif = np.clip((nx * 0.45 + ny * 0.62 + 0.45) * nz, 0, 1) ** 2.2
    rim = np.clip(1 - nz, 0, 1) ** 2 * np.clip(0.4 - nx * nz, 0, 1) * 0.5
    col = np.array(base, np.float32) + np.array(lit, np.float32) * (dif + rim)[..., None]
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - al) + col * al
    return f


def hand(f, x, y, an, L, spread=0.22, curl=0.25, w=None, side=1, grow=1.0):
    """long fingers from the wrist (x, y), pointing along an; grow > 1 = the tips are closer to us"""
    w = w or L * 0.088
    px, py = x + math.cos(an) * L * 0.30, y + math.sin(an) * L * 0.30
    a = an - side * 1.05
    p1 = (x + math.cos(a) * L * 0.26, y + math.sin(a) * L * 0.26)
    p2 = (p1[0] + math.cos(a + side * 0.45) * L * 0.26, p1[1] + math.sin(a + side * 0.45) * L * 0.26)
    f = limb(f, [(x, y), p1, p2], w * 1.2, w * 0.42 * grow)
    for i in (0, 3, 1, 2):
        a = an + (i - 1.5) * spread
        l = L * (0.80, 0.98, 0.94, 0.70)[i]
        bx, by = px + math.cos(an + math.pi / 2) * (i - 1.5) * w * 0.86, py + math.sin(an + math.pi / 2) * (i - 1.5) * w * 0.86
        q1 = (bx + math.cos(a) * l * 0.46, by + math.sin(a) * l * 0.46)
        a2 = a + curl * side * (0.6 if i in (1, 2) else 1.0)
        q2 = (q1[0] + math.cos(a2) * l * 0.36, q1[1] + math.sin(a2) * l * 0.36)
        a3 = a2 + curl * side
        q3 = (q2[0] + math.cos(a3) * l * 0.30, q2[1] + math.sin(a3) * l * 0.30)
        f = limb(f, [(x + (bx - x) * 0.3, y + (by - y) * 0.3), (bx, by), q1, q2, q3], w * 1.05, w * 0.34 * grow)
    return limb(f, [(x - math.cos(an) * L * 0.05, y - math.sin(an) * L * 0.05), ((x + px) / 2, (y + py) / 2), (x + (px - x) * 0.92, y + (py - y) * 0.92)], w * 1.7, w * 3.3)
