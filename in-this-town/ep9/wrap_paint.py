"""Paint our gift-wrapped somebody (In This Town #9) in neutral white paper, to be blended by img2img and then tinted in code (wrap.py), so one picture gives
the blue thing, Dad, Mom, the sister and the kid. Everything is computed from a half-width profile, so it can be painted at any size.
  python3 wrap_paint.py two  out.png        two full figures (seeds A, B) side by side, 1088x1920
  python3 wrap_paint.py head out.png        head and shoulders of figure A, big
Also writes <out>_mask.png (R = figure, G = ribbon + bow, B = unused) and <out>.json (where eyes, mouth, neck are)."""
import json, math, sys
import cairocffi as cairo
import cv2
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree

# half widths in units of the figure height (y: 0 = top of the head, 1 = soles)
PROF = [(0.000, 0.030), (0.012, 0.052), (0.035, 0.068), (0.075, 0.074), (0.115, 0.066), (0.145, 0.054), (0.160, 0.050), (0.178, 0.060), (0.205, 0.112), (0.235, 0.128), (0.30, 0.126),
        (0.40, 0.122), (0.50, 0.120), (0.60, 0.112), (0.72, 0.096), (0.84, 0.076), (0.905, 0.062), (0.935, 0.066), (0.965, 0.094), (0.988, 0.102), (1.0, 0.094)]
HW = PchipInterpolator([a for a, _ in PROF], [b for _, b in PROF])
RIB = 0.021  # ribbon width


def figure(Wp, Hp, cx, top, S, seed, bg):
    """S = figure height in pixels"""
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
    v, x = (yy - top) / S, (xx - cx) / S
    jy = np.linspace(-0.02, 1.02, 46)
    jl, jr = r.uniform(-0.0055, 0.0055, 46), r.uniform(-0.0055, 0.0055, 46)
    vv = np.clip(v, 0, 1)
    hw = HW(vv.ravel()).reshape(vv.shape).astype(np.float32)
    off = 0.006 * np.sin(vv * 7 + seed)  # not quite straight
    x = x - off
    hwL, hwR = hw + np.interp(v, jy, jl) * np.clip(hw / 0.08, 0.4, 1), hw + np.interp(v, jy, jr) * np.clip(hw / 0.08, 0.4, 1)
    u = np.where(x < 0, x / hwL, x / hwR)
    sd = np.minimum(hwL + x, hwR - x) * S
    body = np.clip(sd + 0.5, 0, 1) * (v > 0) * (v < 1)
    # relief: a rounded body, arms pressed to the sides, knees, a face under the paper
    nx = np.clip(u, -1, 1) * 0.93
    ny = np.zeros_like(nx)

    def bump(px, py, sx, sy, k):
        g = np.exp(-((x - px) / sx) ** 2 - ((v - py) / sy) ** 2) * k
        return -g * (x - px) / sx * 1.4, -g * (v - py) / sy * 1.4

    B = [(-0.088, 0.40, 0.022, 0.16, -0.9), (0.088, 0.40, 0.022, 0.16, -0.9), (0, 0.395, 0.035, 0.12, 0.25), (-0.045, 0.73, 0.03, 0.05, -0.6), (0.045, 0.73, 0.03, 0.05, -0.6), (0, 0.80, 0.010, 0.16, 0.8),
         (-0.028, 0.063, 0.016, 0.013, 1.1), (0.028, 0.063, 0.016, 0.013, 1.1), (0, 0.078, 0.010, 0.022, -0.9), (0, 0.112, 0.022, 0.008, 1.0), (0, 0.03, 0.05, 0.02, -0.3),
         (-0.05, 0.978, 0.04, 0.02, -0.8), (0.05, 0.978, 0.04, 0.02, -0.8), (0, 0.975, 0.008, 0.03, 1.0)]
    for b in B:
        a, c = bump(*b)
        nx, ny = nx - a, ny - c
    # crumpled paper: every crease is a straight line where the slope flips, strong near its middle, gone further away
    fx, fy, ed, fold = (np.zeros_like(nx) for _ in range(4))
    for _ in range(64):
        px, py, an = r.uniform(-0.13, 0.13), r.uniform(0, 1), r.uniform(0, math.pi)
        ln, am = r.uniform(0.035, 0.12), r.uniform(0.05, 0.17)
        c, s = math.cos(an), math.sin(an)
        a, b = (x - px) * c + (v - py) * s, -(x - px) * s + (v - py) * c
        w = np.exp(-(a / ln) ** 2 - (np.abs(b) / (ln * 0.45)) ** 1.5)
        sg = np.tanh(b * S / 1.5) * am * w
        fx, fy = fx - sg * -s, fy - sg * c
        ed += np.exp(-(b * S / 1.4) ** 2) * w * am * 6 * r.choice([1, 1, -0.7])
    for _ in range(34):  # paper pulled tight towards the ribbons
        yb = r.choice([0.160, 0.160, 0.525, 0.525, 0.895])
        sd_ = r.choice([-1, 1])
        px, an = r.uniform(-0.10, 0.10), sd_ * (math.pi / 2 + r.normal(0, 0.30))
        ln = r.uniform(0.03, 0.10)
        c, s = math.cos(an), math.sin(an)
        a, b = (x - px) * c + (v - yb) * s, -(x - px) * s + (v - yb) * c
        wd = 0.0016 + 0.035 * np.clip(a, 0, None)
        fold += np.where(a > 0, np.exp(-(a / ln) ** 2 - (b / wd) ** 2) * (-b / wd), 0) * r.uniform(0.5, 1.1)
    for _ in range(9):  # overlapping flaps: one clean edge with a shadow under it
        px, py, an = r.uniform(-0.08, 0.08), r.choice([0.24, 0.34, 0.45, 0.62, 0.70, 0.82]) + r.normal(0, 0.012), r.normal(0, 0.45) + r.choice([0, math.pi / 2], p=[0.7, 0.3])
        ln = r.uniform(0.05, 0.11)
        c, s = math.cos(an), math.sin(an)
        a, b = (x - px) * c + (v - py) * s, -(x - px) * s + (v - py) * c
        w = np.clip((ln - np.abs(a)) * S / 3, 0, 1)
        ed += w * (np.exp(-(b * S / 1.5) ** 2) * 1.6 - np.where(b > 0, np.exp(-b / 0.007), 0) * 2.6)
    k = max(0.6, S / 2400)
    nx2, ny2 = nx + cv2.GaussianBlur(fx, (0, 0), k), ny + cv2.GaussianBlur(fy, (0, 0), k) + fold * 0.5
    nz = np.sqrt(np.clip(1 - np.clip(u, -1, 1) ** 2 * 0.86, 0.05, 1))
    L = np.array([-0.46, -0.50, 0.73])
    nn = np.sqrt(nx2 ** 2 + ny2 ** 2 + nz ** 2)
    dif = np.clip((nx2 * L[0] + ny2 * L[1] + nz * L[2]) / nn, 0, 1)
    h = np.array([L[0], L[1], L[2] + 1]) / np.linalg.norm([L[0], L[1], L[2] + 1])
    sp = np.clip((nx2 * h[0] + ny2 * h[1] + nz * h[2]) / nn, 0, 1) ** 26
    lum = 0.30 + 0.72 * dif + 0.12 * sp + 0.08 * ed
    # ribbon: one down the front, three around it (neck, hips, ankles); satin: smooth, curved highlight
    bands = [(0.160, 0.017, 0.0), (0.525, RIB, 0.02), (0.895, 0.015, 0.0)]
    rib, rl = np.zeros_like(nx), np.zeros_like(nx)
    for yb, wb, sl in bands:
        dv = (v - yb - sl * x - 0.020 * (1 - np.clip(u, -1, 1) ** 2)) / wb
        m = np.clip((0.5 - np.abs(dv)) * wb * S + 0.5, 0, 1)
        rib, rl = np.maximum(rib, m), np.where(m > 0.5, 0.42 + 0.62 * np.exp(-((u + 0.35) / 0.35) ** 2) - 0.25 * np.abs(dv) ** 2 * 2, rl)
    dvx = (x - 0.004 * np.sin(v * 22)) / RIB
    m = np.clip((0.5 - np.abs(dvx)) * RIB * S + 0.5, 0, 1) * (v > 0.17) * (v < 0.90)
    rl = np.where((m > 0.5) & (rib < 0.5), 0.50 + 0.28 * np.sin(v * 26 + seed) * 0.5 + 0.2 * np.exp(-((dvx + 0.2) / 0.22) ** 2), rl)
    rib = np.maximum(rib, m)
    sh = cv2.GaussianBlur(rib, (0, 0), 5 * S / 1700)
    lum = lum * (1 - 0.35 * np.clip(sh - rib, 0, 1))
    lum = lum * (1 - rib) + rl * rib
    # sticky tape
    col = np.clip(lum, 0, 1.08)[..., None] * np.array([238, 240, 244], np.float32)
    for _ in range(7):
        py = r.choice([0.27, 0.33, 0.44, 0.58, 0.64, 0.77, 0.83]) + r.normal(0, 0.01)
        px, an = r.uniform(-0.09, 0.09), r.normal(0, 0.5)
        c, s = math.cos(an), math.sin(an)
        a, b = (x - px) * c + (v - py) * s, -(x - px) * s + (v - py) * c
        t = np.clip((0.030 - np.abs(a)) * S + 0.5, 0, 1) * np.clip((0.0085 - np.abs(b)) * S + 0.5, 0, 1)
        col = col * (1 - 0.30 * t[..., None]) + np.array([228, 238, 246], np.float32) * 0.30 * t[..., None] * (0.7 + 0.3 * dif[..., None])
    edge = np.clip(sd / (0.010 * S), 0, 1)[..., None]
    col = col * (0.62 + 0.38 * edge)
    img = bg * (1 - body[..., None]) + col * body[..., None]
    return img, body, rib * body, (cx + off[int(top + 0.07 * S), 0] * S)


def bow(img, mask, rib, cx, cy, s, seed=0):
    """big satin bow (cairo), white like the rest; cy = its knot"""
    Hp, Wp = mask.shape
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)
    c = cairo.Context(surf)
    c.translate(cx, cy)
    c.scale(s, s)
    r = np.random.default_rng(seed)

    def shape(pts, g0, g1, p0, p1):
        c.move_to(*pts[0])
        for a in pts[1:]:
            c.curve_to(*a)
        c.close_path()
        g = cairo.LinearGradient(*p0, *p1)
        g.add_color_stop_rgb(0, g0, g0, g0)
        g.add_color_stop_rgb(0.45, min(1, g1 * 1.05), min(1, g1 * 1.05), min(1, g1 * 1.05))
        g.add_color_stop_rgb(1, g0 * 0.8, g0 * 0.8, g0 * 0.8)
        c.set_source(g)
        c.fill_preserve()
        c.set_source_rgba(0.15, 0.15, 0.17, 0.75)
        c.set_line_width(2.2)
        c.stroke()

    for sx in (-1, 1):  # tails
        shape([(0, 0), (sx * 20, 20, sx * 74, 18, sx * 108, 62), (sx * 94, 62, sx * 86, 68, sx * 80, 82), (sx * 60, 52, sx * 20, 26, 0, 0)], 0.50, 0.86, (0, 0), (sx * 60, 90))
    for sx in (-1, 1):  # back loops
        shape([(0, 0), (sx * 10, -70, sx * 70, -118, sx * 92, -84), (sx * 104, -56, sx * 50, -10, 0, 0)], 0.48, 0.84, (0, 0), (sx * 90, -100))
    for sx in (-1, 1):  # front loops
        shape([(0, 0), (sx * 40, -58, sx * 132, -62, sx * 138, -8), (sx * 138, 44, sx * 44, 34, 0, 0)], 0.56, 0.98, (0, 0), (sx * 138, -10))
        shape([(sx * 12, -2), (sx * 46, -30, sx * 104, -36, sx * 112, -8), (sx * 108, 18, sx * 50, 16, sx * 12, -2)], 0.24, 0.40, (0, 0), (sx * 112, 0))
        for j in range(4):
            c.move_to(sx * 8, -4 + j * 2)
            c.curve_to(sx * 30, -24 + 12 * j, sx * 50, -34 + 16 * j, sx * 70, -36 + 18 * j)
            c.set_source_rgba(0.2, 0.2, 0.22, 0.35)
            c.set_line_width(1.6)
            c.stroke()
    shape([(-20, -16), (-8, -24, 8, -24, 20, -16), (26, 0, 24, 14, 16, 20), (4, 24, -6, 24, -16, 20), (-24, 10, -26, 0, -20, -16)], 0.55, 1.0, (-18, -18), (18, 20))
    a = np.ndarray((Hp, Wp, 4), np.uint8, buffer=surf.get_data()).astype(np.float32)
    al = a[..., 3:] / 255
    img[:] = img * (1 - al) + a[..., :3]
    mask[:] = np.maximum(mask, al[..., 0])
    rib[:] = np.maximum(rib, al[..., 0])


def studio(Wp, Hp):
    yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
    g = np.exp(-((xx / Wp - 0.5) / 0.6) ** 2 - ((yy / Hp - 0.45) / 0.6) ** 2)
    return (np.array([62, 56, 52], np.float32) + 30 * g[..., None])


def main(mode, out):
    Wp, Hp = 1088, 1920
    bg = studio(Wp, Hp)
    J = {}
    M, R = np.zeros((Hp, Wp), np.float32), np.zeros((Hp, Wp), np.float32)
    img = bg.copy()
    if mode == "two":
        for k, (cx, sd) in enumerate(((278, 5), (812, 9))):
            top, S = 230, 1600
            im, b, rb, hx = figure(Wp, Hp, cx, top, S, sd, img)
            g = np.zeros((Hp, Wp), np.float32)
            cv2.ellipse(g, (cx, top + S - 4), (int(0.15 * S), 22), 0, 0, 360, 1, -1)
            g = cv2.GaussianBlur(g, (0, 0), 12)[..., None] * 0.6
            img = img * (1 - g * (1 - b[..., None])) if k == 0 else img
            im2, b, rb, hx = figure(Wp, Hp, cx, top, S, sd, img * (1 - g))
            img, M, R = im2, np.maximum(M, b), np.maximum(R, rb)
            bow(img, M, R, hx, top - 0.004 * S, 1.12 if k == 0 else 1.02, sd)
            J["AB"[k]] = dict(cx=float(hx), top=top, S=S)
    else:
        top, S = 400, 4300
        img, M, R, hx = figure(Wp, Hp, 544, top, S, 5, img)
        bow(img, M, R, hx, top - 0.004 * S, 1.12 * 4300 / 1600, 5)
        J["A"] = dict(cx=float(hx), top=top, S=S)
    img = np.clip(img + np.random.default_rng(1).normal(0, 2.5, img.shape), 0, 255).astype(np.uint8)
    cv2.imwrite(out, img)
    cv2.imwrite(out.replace(".png", "_mask.png"), (np.dstack([np.zeros_like(M), R, M]) * 255).astype(np.uint8))
    json.dump(J, open(out.replace(".png", ".json"), "w"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
