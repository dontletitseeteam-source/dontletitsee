"""Small 2.5D engine for still pictures (In This Town #5 on): layered dolly shots (background / snowman / person / arm move on their own),
depth-map parallax for single pictures, bending and breathing of a layer, plus the captions, pops and stickers of the series."""
import math, os
import cairocffi as cairo
import cv2
import numpy as np

W, H = 1080, 1920
SW, SH = 1296, 2304
BASE = W / (SW * 0.8333)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
_r = np.random.default_rng(3)
GRAIN = [cv2.resize(_r.normal(0, 4.5, (H // 3, W // 3)).astype(np.float32), (W, H)) for _ in range(6)]
VIG = np.clip(1.12 - 0.5 * (((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2), 0.6, 1.0)[..., None]
FLAKES = [(_r.uniform(0, W), _r.uniform(0, H), _r.uniform(2, 7), _r.uniform(80, 190), _r.uniform(0, 6.28)) for _ in range(110)]


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def back(x):
    """ease out with a little overshoot"""
    x = min(1.0, max(0.0, x))
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def lerp(a, b, u):
    return tuple(p + (q - p) * u for p, q in zip(a, b))


def sharpen(im, k=0.5):
    return np.clip(im + k * (im - cv2.GaussianBlur(im, (0, 0), 1.6)), 0, 255)


def imread(d, stem, flag=1):
    for e in (".png", ".jpg"):
        p = os.path.join(d, stem + e)
        if os.path.exists(p):
            return cv2.imread(p, flag)
    return None


def load(d, stem):
    return sharpen(cv2.resize(imread(d, stem), (SW, SH), interpolation=cv2.INTER_LANCZOS4).astype(np.float32))


def loadm(d, stem, grow=0):
    m = imread(d, stem, 0)
    if m is None:
        return None
    m = cv2.resize(m, (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    if grow:
        m = cv2.dilate(m, np.ones((grow, grow), np.uint8))
    return np.clip(cv2.GaussianBlur(m, (0, 0), 1.2), 0, 1)


def hole_fill(im, m):
    """background behind a person/arm: inpaint small, scale up, blend in (only a few pixels ever show)"""
    s = (SW // 4, SH // 4)
    sm = cv2.resize(im, s, interpolation=cv2.INTER_AREA).astype(np.uint8)
    mk = (cv2.dilate(cv2.resize(m, s), np.ones((9, 9), np.uint8)) > 0.02).astype(np.uint8)
    f = cv2.resize(cv2.inpaint(sm, mk, 7, cv2.INPAINT_TELEA), (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    a = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((13, 13), np.uint8)), (0, 0), 3), 0, 1)[..., None]
    return im * (1 - a) + f * a


def matrix(cx, cy, zz, rot=0.0, dx=0.0, dy=0.0):
    s = zz * BASE
    M = cv2.getRotationMatrix2D((cx * SW, cy * SH), rot, s)
    M[0, 2] += W / 2 - cx * SW + dx
    M[1, 2] += H / 2 - cy * SH + dy
    return M


def clampc(cx, cy, zz):
    s = zz * BASE
    hw, hh = W / 2 / s / SW, H / 2 / s / SH
    return (min(max(cx, hw), 1 - hw) if hw < 0.5 else 0.5), (min(max(cy, hh), 1 - hh) if hh < 0.5 else 0.5)


def warp(im, M, border=cv2.BORDER_REPLICATE):
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=border)


def flat(im, cx, cy, zz, rot=0.0, dx=0.0, dy=0.0):
    cx, cy = clampc(cx, cy, zz)
    return warp(im, matrix(cx, cy, zz, rot, dx, dy))


def depthcam(im, dep, cx, cy, zz, px=0.0, py=0.0, d0=0.5, rot=0.0, dx=0.0, dy=0.0):
    """2.5D: near things slide by (px,py) screen pixels more than far things (dep 0 far .. 1 near)"""
    cx, cy = clampc(cx, cy, zz)
    M = matrix(cx, cy, zz, rot, dx, dy)
    if abs(px) + abs(py) < 0.5:
        return warp(im, M)
    d = warp(dep, M) - d0
    Mi = cv2.invertAffineTransform(M)
    X, Y = xx - d * px, yy - d * py
    mx = np.clip(Mi[0, 0] * X + Mi[0, 1] * Y + Mi[0, 2], 0, SW - 1)
    my = np.clip(Mi[1, 0] * X + Mi[1, 1] * Y + Mi[1, 2], 0, SH - 1)
    return cv2.remap(im, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR)


class Layer:
    """a cut-out (picture + alpha) kept only on its bounding box"""

    def __init__(self, im, m):
        ys, xs = np.where(m > 0.01)
        p = 60
        self.x0, self.x1 = max(0, xs.min() - p), min(SW, xs.max() + p)
        self.y0, self.y1 = max(0, ys.min() - p), min(SH, ys.max() + p)
        a = m[self.y0:self.y1, self.x0:self.x1]
        self.rgba = np.dstack([im[self.y0:self.y1, self.x0:self.x1] * a[..., None], a * 255]).astype(np.float32)  # premultiplied
        h, w = a.shape
        self.gy, self.gx = np.mgrid[0:h, 0:w].astype(np.float32)

    def draw(self, f, cx, cy, zz, rot=0.0, dx=0.0, dy=0.0, bend=0.0, sx=1.0, sy=1.0, pivot=None, alpha=1.0, spin=0.0):
        """bend = sideways push of the top (source px, quadratic from the base); sx/sy/spin around pivot (source-normalized)"""
        src = self.rgba
        if bend:
            h = src.shape[0]
            u = np.clip((h - self.gy) / h, 0, 1) ** 2
            src = cv2.remap(src, self.gx - bend * u, self.gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        M = np.vstack([matrix(cx, cy, zz, rot, dx, dy), [0, 0, 1]])
        A = np.eye(3)
        if pivot and (sx != 1 or sy != 1 or spin):
            px, py = pivot[0] * SW, pivot[1] * SH
            c, s = math.cos(spin), math.sin(spin)
            A = np.array([[1, 0, px], [0, 1, py], [0, 0, 1.0]]) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]) @ \
                np.diag([sx, sy, 1.0]) @ np.array([[1, 0, -px], [0, 1, -py], [0, 0, 1.0]])
        O = np.array([[1, 0, self.x0], [0, 1, self.y0], [0, 0, 1.0]])
        o = cv2.warpAffine(src, (M @ A @ O)[:2], (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        a = o[..., 3:] / 255 * alpha
        return f * (1 - a) + o[..., :3] * alpha


def snowfall(f, t, k=1.0, wind=25):
    for x0, y0, r, v, ph in FLAKES[:int(len(FLAKES) * k)]:
        cv2.circle(f, (int((x0 + wind * t + 14 * math.sin(t * 1.3 + ph)) % W), int((y0 + v * t) % H)), int(r), (250, 248, 246), -1, cv2.LINE_AA)
    return f


def puff(f, x, y, r, a):
    """breath: a soft white cloud at a screen point"""
    if a <= 0.01:
        return f
    g = np.exp(-(((xx - x) / (r * 1.3)) ** 2 + ((yy - y) / r) ** 2))[..., None] * a
    return f * (1 - 0.65 * g) + np.array([242, 240, 236], np.float32) * 0.65 * g


def make_frost():
    r = np.random.default_rng(21)
    veins = np.zeros((H, W), np.float32)

    def fern(x, y, ang, L, depth):
        if depth == 0 or L < 6:
            return
        x2, y2 = x + L * math.cos(ang), y + L * math.sin(ang)
        cv2.line(veins, (int(x), int(y)), (int(x2), int(y2)), 0.35 + 0.2 * depth, 1, cv2.LINE_AA)
        for f_ in (0.35, 0.65, 1.0):
            for sgn in (-1, 1):
                if r.random() < 0.8:
                    fern(x + (x2 - x) * f_, y + (y2 - y) * f_, ang + sgn * r.uniform(0.7, 1.1), L * r.uniform(0.3, 0.45), depth - 1)

    for _ in range(170):
        side = r.integers(4)
        x, y, ang = ((r.uniform(0, W), 0, math.pi / 2), (r.uniform(0, W), H, -math.pi / 2), (0, r.uniform(0, H), 0.0), (W, r.uniform(0, H), math.pi))[side]
        fern(x, y, ang + r.uniform(-0.6, 0.6), r.uniform(120, 380), 3)
    veins = np.clip(cv2.GaussianBlur(veins, (0, 0), 0.8) * 1.6, 0, 1)
    film = cv2.GaussianBlur(r.random((H, W)).astype(np.float32), (0, 0), 3) * 0.5 + 0.5
    return veins, film, np.maximum(np.abs(xx - W / 2) / (W / 2), np.abs(yy - H / 2) / (H / 2) * 0.92)


FROST = None


def frosted(f, amt, t, where=None):
    global FROST
    if amt <= 0.001:
        return f
    FROST = FROST or make_frost()
    FV, FF, FE = FROST
    reach = 1.0 - 0.5 * amt
    u = np.clip((FE + 0.10 * (FF - 0.75) + 0.12 * FV - (reach - 0.14)) / 0.18, 0, 1)
    m = (u * u * (3 - 2 * u))[..., None]
    if where is not None:  # only on the glass
        m = m * where[..., None]
    milk = cv2.GaussianBlur(f, (0, 0), 6) * 0.55 + np.array([235, 228, 220], np.float32) * 0.45
    out = f * (1 - 0.7 * m) + milk * 0.7 * m
    return np.clip(out + FV[..., None] * np.clip(m * 1.6, 0, 1) * 26 * (0.85 + 0.15 * math.sin(t * 17)), 0, 255)


def shake(t, a):
    return a * (math.sin(t * 37.1) + 0.6 * math.sin(t * 61.7)), a * (math.cos(t * 41.3) + 0.5 * math.sin(t * 53.9))


def post(f, i):
    return np.clip(f * VIG + GRAIN[i % 6][..., None], 0, 255).astype(np.uint8)


# ---------------- text ----------------
YEL, RED, WHT = (1, 0.85, 0.1), (1, 0.2, 0.2), (1, 1, 1)


def text(ctx, txt, cx, cy, size, fill, scale=1.0, alpha=1.0, stroke=0.17, rot=0.0):
    ctx.save()
    ctx.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    ext = ctx.text_extents(txt)
    if ext[4] * scale > W - 80:
        scale = (W - 80) / ext[4]
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    ctx.scale(scale, scale)
    x, y = -ext[4] / 2 - ext[0], size * 0.36
    ctx.move_to(x + 5, y + 7)
    ctx.text_path(txt)
    ctx.set_source_rgba(0, 0, 0, 0.55 * alpha)
    ctx.fill()
    ctx.move_to(x, y)
    ctx.text_path(txt)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_width(size * stroke)
    ctx.set_source_rgba(0, 0, 0, alpha)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*fill, alpha)
    ctx.fill()
    ctx.restore()


def badge(ctx, cx, cy, sc, small, big, rot=-0.16):
    """gold prize badge"""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(rot)
    ctx.scale(sc, sc)
    ctx.move_to(150, 0)
    for i in range(1, 33):
        r, a = (150 if i % 2 == 0 else 128), math.pi * i / 16
        ctx.line_to(r * math.cos(a), r * math.sin(a))
    ctx.close_path()
    ctx.set_source_rgb(0, 0, 0)
    ctx.set_line_width(14)
    ctx.stroke_preserve()
    ctx.set_source_rgb(1, 0.78, 0.1)
    ctx.fill()
    ctx.restore()
    text(ctx, small, cx, cy - 46 * sc, 40, WHT, scale=sc, stroke=0.2)
    text(ctx, big, cx, cy + 22 * sc, 92 if len(big) < 5 else 76, WHT, scale=sc, stroke=0.2)


def bubble(ctx, cx, cy, sc, txt, tail, size=120, fill=(0.05, 0.05, 0.06)):
    """white speech bubble with a tail pointing at (tail x, y)"""
    ctx.save()
    ctx.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    ext = ctx.text_extents(txt)
    bw, bh = ext[4] / 2 + 50, size * 0.78
    ctx.translate(cx, cy)
    ctx.scale(sc, sc)
    tx, ty = (tail[0] - cx) / max(sc, 0.2), (tail[1] - cy) / max(sc, 0.2)
    b, L, r = math.atan2(ty, tx), math.hypot(tx, ty), bh * 0.8
    for lw, col in ((20, (0, 0, 0)), (0, (1, 1, 1))):  # outline of both shapes first, then both fills: no line between bubble and tail
        ctx.set_source_rgb(*col)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_width(lw or 1)
        for part in (0, 1):
            ctx.new_path()
            if part == 0:
                for a, (ox, oy) in zip((0, 1, 2, 3), ((bw - r, bh - r), (-bw + r, bh - r), (-bw + r, -bh + r), (bw - r, -bh + r))):
                    ctx.arc(ox, oy, r, a * math.pi / 2, (a + 1) * math.pi / 2)
            else:
                ctx.move_to(46 * math.cos(b + math.pi / 2), 46 * math.sin(b + math.pi / 2))
                ctx.line_to(L * math.cos(b), L * math.sin(b))
                ctx.line_to(46 * math.cos(b - math.pi / 2), 46 * math.sin(b - math.pi / 2))
            ctx.close_path()
            if lw:
                ctx.stroke_preserve()
            ctx.fill()
    ctx.move_to(-ext[4] / 2 - ext[0], size * 0.36)
    ctx.set_source_rgb(*fill)
    ctx.show_text(txt)
    ctx.restore()


def onframe(f, fn):
    bgra = cv2.cvtColor(f, cv2.COLOR_BGR2BGRA)
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    fn(cairo.Context(surf))
    surf.flush()
    return cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR)
