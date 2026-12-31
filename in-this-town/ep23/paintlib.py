"""Shared painting helpers (from ep10/paint_tall.py): masks, puffy round shading, layers."""
import json, math, sys
import cairocffi as cairo
import cv2
import numpy as np

Wp, Hp = 1088, 1920
BG = (88, 74, 62)  # BGR dark slate blue
rng = np.random.default_rng(7)
L = np.array([-0.45, -0.62, 0.64])
L /= np.linalg.norm(L)


def cmask(fn):
    s = cairo.ImageSurface(cairo.FORMAT_A8, Wp, Hp)
    c = cairo.Context(s)
    c.set_source_rgba(0, 0, 0, 1)
    fn(c)
    s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(Hp, s.get_stride())[:, :Wp].astype(np.float32) / 255
    return a


def shade(m, R, k=1.0, amb=0.36, spec=0.18, flat=0.0):
    """puffy round shading from the distance to the edge of a mask"""
    dt = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    h = np.sqrt(np.clip(dt / R, 0, 1))
    h = cv2.GaussianBlur(h, (0, 0), max(1.0, R * 0.08))
    gy, gx = np.gradient(h * R * k)
    n = np.dstack([-gx, -gy, np.ones_like(gx) * (1 + flat)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    lam = np.clip(n @ L, 0, 1)
    hv = (L + np.array([0, 0, 1.0]))
    hv /= np.linalg.norm(hv)
    sp = np.clip(n @ hv, 0, 1) ** 24 * spec
    return amb + (1 - amb) * lam, sp


def layer(img, m, col, R, tex=0.0, **k):
    lam, sp = shade(m, R, **k)
    c = np.array(col, np.float32)[None, None, :] * lam[..., None] + 255 * sp[..., None]
    if tex:
        n = cv2.GaussianBlur(rng.normal(0, 1, (Hp, Wp)).astype(np.float32), (0, 0), 1.1)
        c = c * (1 + tex * n[..., None])
    a = np.clip(m, 0, 1)[..., None]
    return img * (1 - a) + np.clip(c, 0, 255) * a


def ell(cx, cy, rx, ry):
    def f(c):
        c.save(); c.translate(cx, cy); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    return f


def poly(pts, curve=False):
    def f(c):
        c.move_to(*pts[0])
        if curve:
            for i in range(1, len(pts) - 2, 3):
                c.curve_to(*pts[i], *pts[i + 1], *pts[i + 2])
        else:
            for p in pts[1:]:
                c.line_to(*p)
        c.close_path(); c.fill()
    return f


