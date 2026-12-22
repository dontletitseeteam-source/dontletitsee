"""In This Town #14 "Out by the Curb": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~2.5 s.
curb.py = the one on the curb, curb_trees() = the twelve put-out trees laid along the street in code (the count is always right), people.py = the kid / Mom,
engine25.py = camera, grain, captions."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from people import Face
from tree import affine, paste, prem
from curb import Curb

C, A = {}, {}
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get("IMGDIR", os.path.join(HERE, "img"))
MSK = os.environ.get("MASKDIR", os.path.join(HERE, "masks"))
FPS_ = 30
DAY = (1.02, 1.02, 1.04)


def need(k, fn):
    if k not in A:
        A[k] = fn()
    return A[k]


def pic(n):
    return need("p_" + n, lambda: load(IMG, n))


def soft(n, s=14):
    return need(f"b_{n}{s}", lambda: cv2.GaussianBlur(pic(n), (0, 0), s))


def who(n, kind=Face):
    return need("f_" + n, lambda: kind(imread(IMG, n), cv2.imread(os.path.join(MSK, n + ".png"), 0), C["SP"][n]))


def thing():
    return need("thing", lambda: Curb(IMG))


def cam(cx, cy, zz, t, a=1.0, seed=0.0, dx=0.0, dy=0.0):
    s = seed
    hx, hy = a * (6 * math.sin(t * 1.7 + s) + 3 * math.sin(t * 3.9 + s * 2)), a * (5 * math.cos(t * 1.3 + s) + 3 * math.sin(t * 3.1 + s))
    cx, cy = clampc(cx, cy, zz * 0.985)
    return matrix(cx, cy, zz, a * 0.35 * math.sin(t * 1.1 + s), hx + dx, hy + dy)


def at(M, x, y):
    return M[0, 0] * x * SW + M[0, 1] * y * SH + M[0, 2], M[1, 0] * x * SW + M[1, 1] * y * SH + M[1, 2], math.hypot(M[0, 0], M[0, 1])


def st(t, n=12):
    return math.floor(t * n + 1e-6) / n


def pulse(t, ts, up=0.16, hold=0.10, down=0.22):
    v = 0.0
    for a in ts:
        u = t - a
        if 0 <= u < up + hold + down:
            v = max(v, ease(u / up) if u < up else 1.0 if u < up + hold else 1 - ease((u - up - hold) / down))
    return v


def shadow(f, x, y, rx, ry, a=0.45, col=(60, 50, 56)):
    x0, x1, y0, y1 = int(max(0, x - 3 * rx)), int(min(W, x + 3 * rx)), int(max(0, y - 3 * ry)), int(min(H, y + 3 * ry))
    if x1 <= x0 or y1 <= y0:
        return f
    g = np.exp(-((xx[y0:y1, x0:x1] - x) / rx) ** 2 - ((yy[y0:y1, x0:x1] - y) / ry) ** 2)[..., None] * a
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - g) + np.array(col, np.float32) * g
    return f


def sat(f, k=1.15, g=1.0, mul=(1, 1, 1)):
    q = np.clip(f / 255, 0, 1) ** g
    lum = q.mean(2, keepdims=True)
    return 255 * np.clip((lum + (q - lum) * k) * np.array(mul, np.float32), 0, 1)


def draw(f, fn):
    a = np.zeros((H, W, 4), np.uint8)
    sf = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    fn(cairo.Context(sf))
    sf.flush()
    ys, xs = np.where(a[..., 3] > 0)
    if len(ys) == 0:
        return f
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    q = a[y0:y1, x0:x1].astype(np.float32)
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - q[..., 3:] / 255) + q[..., :3]
    return f


def blinkt(t, every=2.3):
    u = (t + 0.7) % every
    return max(0.0, 1 - abs(u - 0.08) / 0.08) if u < 0.16 else 0.0


def punch(t, t0, a=0.10, d=0.16):
    return a * (1 - ease((t - t0) / d)) if t >= t0 else 0.0


def white(f, a):
    return f + (255 - f) * float(np.clip(a, 0, 1))


def flashv(t, t0, peak=1.0, d=0.22):
    return peak * (1 - ease((t - t0) / d)) if t >= t0 else 0.0


def kid(f, X, Y, s, t, ang=0.0, grade=(1, 1, 1), talk=True, **k):
    m = float(C["mouth"][min(len(C["mouth"]) - 1, int(t * FPS_))]) if talk else 0.0
    k.setdefault("mouth", m), k.setdefault("lid", blinkt(t))
    return who("K_talk").draw(f, X + 5 * math.sin(t * 1.9), Y + 4 * math.sin(t * 2.3) - 9 * m, s, ang + 0.016 * math.sin(t * 1.6) + 0.02 * m * math.sin(t * 5), np.array(grade, np.float32), **k)


# ---------------- cut-outs: the family, the trees, the truck
class Cut:
    def __init__(self, n, sharp=0.45):
        im, m = imread(IMG, n), cv2.imread(os.path.join(MSK, n + ".png"), 0)
        ys, xs = np.where(m > 60)
        x0, x1, y0, y1 = max(0, xs.min() - 6), min(m.shape[1], xs.max() + 6), max(0, ys.min() - 6), min(m.shape[0], ys.max() + 3)
        im = np.clip(im.astype(np.float32) + sharp * (im - cv2.GaussianBlur(im.astype(np.float32), (0, 0), 1.4)), 0, 255)
        self.q = prem(np.dstack([im[y0:y1, x0:x1], m[y0:y1, x0:x1].astype(np.float32)]))
        self.h, self.w = self.q.shape[:2]
        low = m[y0 + int(0.93 * self.h):y1, x0:x1].astype(np.float32).sum(0)
        self.fx = float((low * np.arange(self.w)).sum() / max(1.0, low.sum()))

    def draw(self, f, x, y, h, lean=0.0, grade=DAY, sy=1.0, alpha=1.0, flip=False, px=None, py=None):
        """the foot point (or (px, py) in source px) lands on (x, y); h = height on screen"""
        s = h / self.h
        sx = -s if flip else s
        return paste(f, self.q, affine(sx, s * sy, lean, self.fx if px is None else px, self.h - 4 if py is None else py, x, y), alpha, np.array(grade, np.float32))


def cut(n):
    return need("c_" + n, lambda: Cut(n))


def big(f, M, gx, gy, ht, sh=0.45, **k):
    """the thing standing on the picture point (gx, gy), ht in picture heights"""
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    if sh:
        f = shadow(f, x + 0.02 * h, y, 0.10 * h, 0.012 * h, sh)
    o = k.pop("out", {})
    return thing().draw(f, x, y, h, out=o, **k), o


def curb_trees(f, M, grade=DAY, which="all", out=None, front=False, cy=None):
    """the twelve put-out trees (spots.json 'trees': gx, gy, ht, rot, pic, flip, sy); front=True: only those nearer than cy"""
    for i, (gx, gy, ht, rot, n, fl, sy) in enumerate(C["SP"]["trees"]):
        if cy is not None and ((gy > cy) != front):
            continue
        x, y, z = at(M, gx, gy)
        h = ht * SH * z
        c = cut(n)
        f = shadow(f, x, y + 0.01 * h, 0.5 * h * abs(math.sin(rot)) + 0.15 * h, 0.06 * h, 0.35)
        f = c.draw(f, x, y, h, rot, grade, sy, flip=bool(fl), px=c.w * 0.5, py=c.h * (0.5 if abs(rot) > 0.8 else 0.97))
        if out is not None:
            out[i] = (x, y - (0.15 if abs(rot) > 0.8 else 0.7) * h * sy)
    return f


def dusk(f):
    return sat(f, *C["SP"]["dusk"])


def night(f, k=1.0):
    """night grade that keeps the lit windows: dark blue, bright things stay"""
    lum = f.mean(2, keepdims=True)
    lit = np.clip((lum - 150) / 70, 0, 1)
    dk = f * np.array((0.80, 0.55, 0.42), np.float32) * 0.80
    out = dk * (1 - lit) + f * np.array((0.55, 0.80, 1.05), np.float32) * lit
    return f * (1 - k) + out * k


def morning(f):
    return sat(f, *C["SP"]["morn"])


def street(t, cx, cy, zz, seed=0.0, a=1.0, n="ST_dusk", b=0):
    M = cam(cx, cy, zz, t, a, seed)
    return warp(soft(n, b) if b else pic(n), M), M


# ================ the shots ================
def s_hook(t):
    P = C["SP"]
    K = C["CURBW"]
    cx, cy, z = P["hook"]
    z += 0.05 * ease(t / 3.0)
    u = ease((t - K) / 0.14) if t >= K else 0.0
    if u:
        c2 = P["hook2"]
        z, cx, cy = z + (c2[2] - z) * u + 0.10 * (t - K), cx + (c2[0] - cx) * u, cy + (c2[1] - cy) * u
    f, M = street(t, cx, cy, z)
    t2 = st(t)
    cyv = P["c_hook"][1]
    f = curb_trees(f, M, cy=cyv, front=False)
    tilt = 0.30 * back((t2 - C["STAR0"]) / 0.25) * (1 - ease((t2 - 2.2) / 0.4)) if t2 > C["STAR0"] else 0.0
    f, o = big(f, M, *P["c_hook"], star_ang=tilt, lean=0.012 * math.sin(t2 * 2), breath=0.5 + 0.5 * math.sin(t2 * 2.6), t=t, eyes=0.6 * pulse(t, [K + 0.05], 0.06, 0.4, 0.2))
    f = curb_trees(f, M, cy=cyv, front=True)
    f = dusk(f)
    if t < K + 0.10:
        k_ = P["kid"]
        f = kid(f, k_[0] - 1000 * ease((t - K + 0.02) / 0.12), k_[1], k_[2], t, wide=0.4)
    return f


def calendar(c, x, y, s, day, rot=0.0, peel=0.0):
    """a tear-off calendar page"""
    c.save(), c.translate(x, y), c.rotate(rot), c.scale(s, s)
    for lw, col in ((14, (0, 0, 0)), (0, (0.97, 0.96, 0.93))):
        c.rectangle(-170, -200, 340, 400)
        c.set_source_rgb(*col)
        if lw:
            c.set_line_width(lw), c.stroke()
        else:
            c.fill()
    c.rectangle(-170, -200, 340, 110), c.set_source_rgb(0.85, 0.12, 0.14), c.fill()
    c.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(58), c.set_source_rgb(1, 1, 1)
    e = c.text_extents("DEC")
    c.move_to(-e[4] / 2 - e[0], -125), c.show_text("DEC")
    c.set_font_size(230), c.set_source_rgb(0.08, 0.08, 0.10)
    e = c.text_extents(day)
    c.move_to(-e[4] / 2 - e[0], 150), c.show_text(day)
    c.restore()


def s_mom(t):
    """Mom takes ours down the day after Christmas"""
    T, P = C["T"], C["SP"]
    v = t - T["mom"]
    m = P["lr_tree"]
    f = warp(pic("LR"), cam(m[0], m[1], m[2] + 0.06 * v, t, 0.8, 2.0))
    f = sat(f, 1.12, 0.92)
    X, Y, s = P["mom"]
    s *= 1 + 0.03 * v
    f = who("M_smile").draw(f, X + 30 * (1 - back(min(1, (v + 0.06) / 0.25))), Y, s, 0.02 * math.sin(t * 1.7), np.array(DAY, np.float32), mouth=0.6, rest=0.6, lid=blinkt(t, 1.9), wide=0.3)
    return f


def s_drag(t):
    """so I dragged it out"""
    T, P = C["T"], C["SP"]
    v = t - C["DRAG0"]
    gx = P["drag"][0] - 0.07 * v
    f, M = street(t, gx + 0.08 - 0.02 * v, 0.80, 1.45, 3.0, n="ST_dusk")
    f = dusk(f)
    x, y, z = at(M, gx, P["drag"][1])
    h = P["drag"][2] * SH * z
    step = abs(math.sin(v * 7.5))
    tx, ty, _ = at(M, gx, P["drag"][1])
    tx, ty = tx + 0.62 * h, ty - 0.22 * h
    f = shadow(f, tx, ty + 0.2 * h, 0.55 * h, 0.05 * h, 0.35)
    f = cut("XT_a").draw(f, tx, ty, h * 1.25, 1.36 + 0.03 * math.sin(v * 7.5), DAY, 1.0, px=cut("XT_a").w * 0.5, py=cut("XT_a").h * 0.5)
    f = shadow(f, x, y, 0.22 * h, 0.03 * h, 0.4)
    f = cut("K_full").draw(f, x, y - 10 * step, h, 0.16 + 0.03 * step, DAY)
    return f


def s_houses(t, n="ST_dusk", key="houses", out_key="_hn", times=None, empty=False):
    P = C["SP"]
    T = C["T"]
    v = t - T[key]
    zz = P["wide"][2] + 0.04 * v
    f, M = street(t, P["wide"][0], P["wide"][1], zz, 1.0, 0.6, n=n)
    if not empty:
        cyv = P["c_hook"][1]
        f = curb_trees(f, M, cy=cyv, front=False)
        f, _ = big(f, M, *P["c_hook"], t=t, breath=0.5 + 0.5 * math.sin(t * 2.6))
        f = curb_trees(f, M, cy=cyv, front=True)
    C[out_key] = [at(M, gx, gy)[:2] for gx, gy in P["houses" if n == "ST_dusk" else "houses_m"]]
    return dusk(f) if n == "ST_dusk" else morning(f)


def s_thirteen(t):
    """last night, there were thirteen trees: night, along the curb"""
    P = C["SP"]
    v = t - C["TH0"]
    cx, cy, z = P["dolly"]
    k = ease(v / 2.2)
    f, M = street(t, cx + 0.06 * k, cy - 0.06 * k, z + 0.35 * k, 4.0, 0.5)
    o = {}
    cyv = P["c_hook"][1]
    f = curb_trees(f, M, cy=cyv, front=False, out=o)
    T13 = C["T13"]
    f, oo = big(f, M, *P["c_hook"], t=t, grade=(0.55, 0.55, 0.62), eyes=pulse(t, [T13 + 0.05], 0.05, 0.35, 0.15), breath=0.4 * math.sin(t * 2))
    f = curb_trees(f, M, cy=cyv, front=True, out=o)
    C["_tn"] = [o[i] for i in sorted(o)]
    ex_ = (oo["eyes"][0][0] + oo["eyes"][1][0]) / 2, (oo["eyes"][0][1] + oo["eyes"][1][1]) / 2
    C["_t13c"] = (ex_[0], ex_[1] + 60 * oo["s"], oo["s"])
    return night(f)


def s_one(t):
    """this morning, there was one; the garbage truck drives right past it"""
    P = C["SP"]
    T = C["T"]
    v = t - T["one"]
    cx, cy, z = P["morn"]
    ONE = C["ONE"]
    z = z + 0.03 * v + punch(t, ONE, 0.06)
    f, M = street(t, cx, cy, z, 5.0, 0.6, n="ST_morn")
    TR = C["TRK"]
    u = (t - TR + 0.35) / 0.95
    look = 0.0
    if u > 0:
        look = -0.35 * math.sin(math.pi * min(1, u))
    f, o = big(f, M, *P["c_morn"], t=t, star_ang=look, breath=0.5 + 0.5 * math.sin(t * 2.6))
    C["_one"] = (o["apex"][0], (o["apex"][1] + o["base"][1]) / 2, o["s"])
    if 0 < u < 1:
        tr = cut("TRUCK")
        h = 900
        x = -900 + 2900 * u
        y = P["truck_y"]
        s_ = h / tr.h
        lay = cv2.warpAffine(tr.q, affine(-s_, s_, 0.0, tr.fx, tr.h - 4, x, y), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        lay = cv2.blur(lay, (71, 1))  # motion blur on the truck only
        al = lay[..., 3:] / 255
        f = f * (1 - al) + lay[..., :3]
    return morning(f)


def s_tinsel(t):
    """it was wearing everybody's tinsel. and our star."""
    T = C["T"]
    v = t - T["tinsel"]
    f = need("mornsoft", lambda: morning(warp(soft("ST_morn", 18), matrix(0.6, 0.42, 1.5)))).copy()
    h = 4600
    SW_ = C["STARW"]
    k = ease((t - T["tinsel"]) / max(0.5, SW_ - T["tinsel"] - 0.05))
    fy = -1500 + 2250 * k if t < SW_ else 1610 + 30 * (t - SW_)
    hh = h if t < SW_ else 6400
    x, y = thing().feet_for(540 + 8 * math.sin(t * 1.3), fy, hh)
    o = {}
    f = thing().draw(f, x, y, hh, out=o, t=t, breath=0.5 + 0.5 * math.sin(t * 2.6), star_ang=0.05 * math.sin(t * 2), grade=(1.04, 1.04, 1.06))
    C["_star"] = o["star"], o["s"]
    return sat(f, 1.10, 0.95)


def s_night(t):
    """that night, its lights came on"""
    T, P = C["T"], C["SP"]
    v = t - T["night"]
    cx, cy, z = P["nightcam"]
    f, M = street(t, cx, cy, z + 0.04 * v, 6.0, 0.5)
    L0, L1 = C["LITE"], T["H1"] + 0.15
    lit = min(1.0, max(0.0, (t - L0) / (L1 - L0)))
    br = pulse(t, C["B1"], 0.12, 0.05, 0.30)
    cyv = P["c_hook"][1]
    f = curb_trees(f, M, cy=cyv, front=False, grade=(0.8, 0.8, 0.8))
    f, o = big(f, M, *P["c_hook"], t=t, lit=lit, eyes=1.0 if t > T["H1"] else 0.0, breath=0.3 + 1.2 * br, grade=(0.62, 0.62, 0.70), sh=0.2)
    f = curb_trees(f, M, cy=cyv, front=True, grade=(0.8, 0.8, 0.8))
    C["_nb"] = o
    return night(f, 0.92)


def s_cord(t):
    """it doesn't have a cord: its roots in the snow"""
    T = C["T"]
    v = t - T["cord"]
    f = need("cordbg", lambda: night(warp(soft("ST_dusk", 10), matrix(0.75, 0.80, 1.9)))).copy()
    h = 3300 * (1 + 0.04 * v + punch(t, C["NOCORD"], 0.05))
    o = {}
    f = shadow(f, 540, 1500, 380, 40, 0.5)
    f = thing().draw(f, 540, 1520, h, out=o, t=t, lit=1.0, eyes=1.0, breath=0.4 + 0.4 * math.sin(t * 3), grade=(0.66, 0.66, 0.74), hipL=0.03 * math.sin(t * 2), hipR=-0.03 * math.sin(t * 2.3))
    C["_cord"] = o
    return f


def lr_night():
    return need("lrn", lambda: night(pic("LRD"), 1.0))


def s_window(t):
    """at our window, looking at our empty corner; then the kid"""
    T, P = C["T"], C["SP"]
    v = t - C["WIN0"]
    if t >= C["LOOK"]:
        k_ = P["kwin"]
        f = warp(pic("K_win"), cam(k_[0], k_[1], k_[2] + 0.12 * (t - C["LOOK"]) + punch(t, C["LOOK"], 0.12), t, 1.0, 7.0))
        return sat(f, 1.12, 0.92)
    cx, cy, z = P["win"]
    M = cam(cx, cy, z + 0.05 * v, t, 0.6, 8.0)
    bg = warp(lr_night(), M)
    out_ = warp(need("outnight", lambda: night(pic("ST_dusk"), 1.0)), cam(0.6, 0.45, 1.3, t, 0.4, 9.0))
    wm = warp(need("winm", lambda: loadm(MSK, "LRD_win")), M)
    f = bg * (1 - wm[..., None]) + out_ * wm[..., None]
    wx, wy, wh = P["win_thing"]
    X, Y, zz = at(M, wx, wy)
    lay = out_.copy()
    lay = thing().draw(lay, X, Y, wh * SH * zz, t=t, lit=1.0, eyes=1.0, lean=-0.10 - 0.06 * ease(v / 1.5), star_ang=-0.25, breath=0.5 + 0.5 * math.sin(t * 2.4), grade=(0.5, 0.5, 0.6),
                         armR=None)
    f = f * (1 - wm[..., None]) + lay * wm[..., None]
    # its lights fall into the dark room
    g = np.exp(-((xx - X) / 520) ** 2 - ((yy - Y + 500) / 700) ** 2)[..., None]
    f = f + g * np.array((30, 40, 70), np.float32) * (0.8 + 0.2 * math.sin(t * 9))
    return f


def s_dont(t):
    T, P = C["T"], C["SP"]
    v = t - T["dont"]
    f = need("lrnsoft", lambda: cv2.GaussianBlur(lr_night(), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.1, t, 0.5, 3.0))
    X, Y, s = P["mom"]
    sh = 2.5 * math.sin(t * 41)
    f = who("M_smile").draw(f, X + sh, Y, s * (1.04 + 0.04 * v), 0.01 * math.sin(t * 1.8), np.array((0.62, 0.66, 0.86), np.float32), mouth=0.25, rest=0.25, lid=blinkt(t, 1.4), wide=0.8)
    g = np.exp(-((xx - 900) / 420) ** 2 - ((yy - 500) / 600) ** 2)[..., None]  # its lights from the window
    return f + g * np.array((40, 60, 110), np.float32) * (0.7 + 0.3 * math.sin(t * 8))


def s_ask(t):
    """it didn't ask: the front door, then three flashes of it coming in, closer each time"""
    T, P = C["T"], C["SP"]
    DR = C["DOOR"]
    if t < DR:
        v = t - T["ask"]
        sx, sy = shake(t, 6 * pulse(t, [T["ask"] + 0.15, T["ask"] + 0.45], 0.03, 0.03, 0.12))
        f = warp(need("halln", lambda: night(pic("HALL"), 0.75)), cam(0.5, 0.5, 1.15 + 0.08 * v, t, 0.4, 2.0, sx, sy))
        return f
    H_ = C["HUSS"]
    i = 0 if t < H_[2] - 0.01 else 1 if t < H_[4] - 0.01 else 2
    t0 = DR if i == 0 else H_[2 * i]
    v = t - t0
    bri = 0.25 + 0.95 * math.exp(-max(0, v) / 0.25)
    fl = 0.5 + 0.5 * math.sin(t * 38)
    o = {}
    if i == 0:
        Mh = cam(0.5, 0.5, 1.2, t, 0.4, 2.0)
        f = warp(need("hallopen", lambda: night(pic("HALL"), 0.85)), Mh)
        d = P["door"]  # x0, y0, x1, y1 of the door in the picture
        q = [at(Mh, d[0], d[1])[:2], at(Mh, d[2], d[1])[:2], at(Mh, d[2], d[3])[:2], at(Mh, d[0], d[3])[:2]]
        q = np.float32(q)
        hole = np.zeros((H, W), np.float32)
        cv2.fillPoly(hole, [q.astype(np.int32)], 1.0, cv2.LINE_AA)
        out_ = warp(need("outnight", lambda: night(pic("ST_dusk"), 1.0)), cam(0.66, 0.40, 1.6, t, 0.4, 9.0))
        X, Y = (q[0][0] + q[1][0]) / 2, q[2][1] + 40
        h = (q[2][1] - q[0][1]) * 1.45 * (1 + 0.10 * v)
        out_ = thing().draw(out_, X, Y + 0.25 * h, h, t=t, lit=1.0, eyes=1.0, red=fl * 0.6, lean=0.0, star_ang=0.2, breath=fl, out=o, grade=(0.6, 0.6, 0.7),
                            armL=(X - 0.5 * (q[1][0] - q[0][0]), Y - 0.3 * h, X - 0.62 * (q[1][0] - q[0][0]), Y - 0.12 * h, 1.0, 0.3), armR=(X + 0.5 * (q[1][0] - q[0][0]), Y - 0.3 * h, X + 0.62 * (q[1][0] - q[0][0]), Y - 0.12 * h, 1.0, -0.3))
        f = f * (1 - hole[..., None]) + out_ * hole[..., None]
        th = min(1.45, 1.45 * ease(v / 0.16))  # the door swings in at us, on its left hinge
        x0, y0, x1, y1 = q[0][0], q[0][1], q[1][0], q[2][1]
        wd = (x1 - x0)
        xr = x0 + wd * math.cos(th)
        grow = 1 + 0.45 * math.sin(th)
        cy_ = (y0 + y1) / 2
        dst = np.float32([[x0, y0], [xr, cy_ - (cy_ - y0) * grow], [xr, cy_ + (y1 - cy_) * grow], [x0, y1]])
        src = np.float32([[d[0] * SW, d[1] * SH], [d[2] * SW, d[1] * SH], [d[2] * SW, d[3] * SH], [d[0] * SW, d[3] * SH]])
        Hm = cv2.getPerspectiveTransform(src, dst)
        hall = need("hallopen", lambda: night(pic("HALL"), 0.85))
        dm = need("doorm", lambda: np.dstack([hall, np.zeros(hall.shape[:2], np.float32)]))
        dm = dm.copy()
        dm[int(d[1] * SH):int(d[3] * SH), int(d[0] * SW):int(d[2] * SW), 3] = 1.0
        dw = cv2.warpPerspective(dm, Hm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        a = dw[..., 3:] * (0.75 + 0.25 * math.cos(th))
        f = f * (1 - dw[..., 3:]) + dw[..., :3] * a
    else:
        f = need("halldk", lambda: cv2.GaussianBlur(warp(night(pic("HALL"), 1.0), matrix(0.5, 0.5, 1.3)), (0, 0), 14) * 0.6).copy()
        h = (3800, 7000)[i - 1] * (1 + 0.25 * v)
        sx, sy = shake(t, 12)
        X, Y = thing().feet_for(540 + sx, (820, 760)[i - 1] + sy, h)
        f = thing().draw(f, X, Y, h, t=t, lit=1.0, eyes=1.0, red=0.4 + 0.6 * fl, lean=0.03 * math.sin(t * 30), breath=fl, out=o, grade=(0.6, 0.6, 0.7),
                         armL=(60, 1000, 160, 1500, 1.3, 0.3) if i == 2 else None, armR=(1020, 1000, 920, 1500, 1.3, -0.3) if i == 2 else None)
    f = sat(f, 1.1, 0.95)
    return np.clip(f * bri, 0, 255) + 50 * math.exp(-max(0, v) / 0.05)


def s_eating(t):
    """it wasn't eating the trees. it was wearing them."""
    T, P = C["T"], C["SP"]
    v = t - T["eating"]
    OP = C["OPEN"]
    cx, cy, z = P["eat"]
    z = z + 0.05 * v + (0.25 * ease((t - OP) / 0.35) if t > OP else 0)
    f = warp(lr_night(), cam(cx, cy, z, t, 0.5, 4.0))
    M = cam(cx, cy, z, t, 0.5, 4.0)
    sx, sy = shake(t, 10 * pulse(t, [OP], 0.05, 0.2, 0.4))
    gx, gy, ht = P["eat_thing"]
    X, Y, zz = at(M, gx, gy)
    op = ease((t - OP) / 0.35) if t > OP else 0.0
    f = shadow(f, X, Y, 0.12 * ht * SH * zz, 0.015 * ht * SH * zz, 0.5)
    f = thing().draw(f, X + sx, Y + sy, ht * SH * zz, t=t, lit=1.0, eyes=1.0, open_=op, red=0.5 * op, breath=0.5 + 0.5 * math.sin(t * 3), star_ang=0.05 * math.sin(t * 2), grade=(0.66, 0.66, 0.76),
                     armL=(X - 330 * zz, Y - 1100 * zz, X - 420 * zz, Y - 700 * zz, 1.0, 0.2) if op > 0 else None, armR=(X + 330 * zz, Y - 1100 * zz, X + 420 * zz, Y - 700 * zz, 1.0, -0.2) if op > 0 else None)
    g = np.exp(-((xx - X) / 600) ** 2 - ((yy - Y + 600) / 800) ** 2)[..., None]
    f = f + g * np.array((25, 35, 70), np.float32) * (1 + op)
    return f * (1 - 0.15 * op) * np.array([1 - 0.1 * op, 1 - 0.05 * op, 1 + 0.12 * op], np.float32)


def room_day(t, cx, cy, zz, seed=0.0, a=0.6):
    M = cam(cx, cy, zz, t, a, seed)
    return warp(pic("LRD"), M), M


def s_corner(t):
    """and one tree. in our corner."""
    T, P = C["T"], C["SP"]
    v = t - C["ONE2"]
    cx, cy, z = P["corner"]
    f, M = room_day(t, cx, cy, z + 0.05 * v, 2.0)
    o = {}
    f, o = big(f, M, *P["corner_thing"], t=t, lit=1.0, lean=P["corner_lean"], star_ang=-0.35, breath=0.5 + 0.5 * math.sin(t * 2.4), thin=0.95)
    for n, (gx, gy, ht) in P["fam_corner"].items():
        x, y, zz = at(M, gx, gy)
        h = ht * SH * zz
        f = shadow(f, x, y, 0.2 * h, 0.025 * h, 0.4)
        f = cut(n).draw(f, x, y, h, 0.004 * math.sin(t * 2 + len(n)))
    C["_corner"] = (o["apex"][0], (o["apex"][1] + o["base"][1]) / 2, o["s"])
    return sat(f, *C["SP"]["day"])


def garland(c, pts, col, w=26, seed=0, n=500):
    r = np.random.default_rng(seed)
    P = np.array(pts, np.float32)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for i in range(n):
        s = r.uniform(0, d[-1])
        x, y = np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1])
        a = r.uniform(0, math.pi)
        L = r.uniform(8, w)
        b = r.uniform(0.6, 1.3)
        c.set_source_rgba(min(1, col[0] * b), min(1, col[1] * b), min(1, col[2] * b), 0.95)
        c.set_line_width(r.uniform(2.0, 3.5))
        c.move_to(x - L * math.cos(a) / 2, y - L * math.sin(a) / 2), c.line_to(x + L * math.cos(a) / 2, y + L * math.sin(a) / 2), c.stroke()
        if r.random() < 0.06:
            c.set_source_rgba(1, 1, 1, 1), c.arc(x, y, r.uniform(2, 4.5), 0, 7), c.fill()


def s_mom2(t):
    """It's perfect! - it hangs tinsel round her neck"""
    T, P = C["T"], C["SP"]
    v = t - T["M"]
    f, _ = room_day(t, 0.55, 0.45, 1.5, 5.0)
    f = cv2.GaussianBlur(f, (0, 0), 10)
    X, Y, s = P["mom"]
    s = s * (1.12 + 0.05 * v)
    m = float(C["mmouth"][min(len(C["mmouth"]) - 1, int(t * FPS_))])
    f = who("M_smile").draw(f, X, Y, s, 0.012 * math.sin(t * 1.8), np.array(DAY, np.float32), mouth=max(0.55, m * 1.1), rest=0.5, lid=0.0, wide=0.6)
    k = ease((t - C["TINS"]) / 0.35)
    if k > 0:
        nx, ny = X, Y - 40 * s
        drop = 260 * (1 - k)
        pts = [(nx - 330 * s, ny - 120 * s - drop)] + [(nx + 320 * s * math.cos(a), ny - 80 * s + 150 * s * math.sin(a) - drop) for a in np.linspace(math.pi, 0, 9)] + [(nx + 330 * s, ny - 120 * s - drop)]
        f = draw(f.astype(np.float32), lambda c: garland(c, pts, (0.98, 0.78, 0.25), 32, 3, 700))
        # its grey twig hand lets go of the end
        L = np.zeros((H, W, 4), np.float32)
        th = thing()
        hx, hy = nx + 330 * s + 40, ny - 120 * s - drop - 30
        from sweep import paste4, comp
        paste4(L, th.P["hand"][0], affine(1.3, 1.3, 0.6, *th.src("hand", th.J["hand"]["wrist"]), hx + 290, hy - 425 - 200 * (1 - k)))
        f = comp(f, L, grade=(0.9, 0.9, 0.95))
    return sat(f, *C["SP"]["day"])


def s_down(t):
    """Mom's not taking this one down: it bends its star down to us"""
    T, P = C["T"], C["SP"]
    v = t - T["down"]
    B = C["BOW"]
    cx, cy, z = P["corner"]
    k = ease((t - B) / 0.5) if t > B else 0.0
    f, M = room_day(t, cx, cy - 0.03 * k, z + 0.08 + 0.35 * k + 0.04 * v, 3.0)
    f, o = big(f, M, *P["corner_thing"], t=t, lit=1.0, eyes=k, lean=P["corner_lean"] + 0.10 * k, star_ang=-0.35 + 0.6 * k, breath=0.5 + 0.5 * math.sin(t * 2.4), thin=0.95, red=0.3 * k)
    for n, (gx, gy, ht) in P["fam_down"].items():
        x, y, zz = at(M, gx, gy)
        h = ht * SH * zz
        f = shadow(f, x, y, 0.2 * h, 0.025 * h, 0.4)
        f = cut(n).draw(f, x, y, h, 0.003 * math.sin(t * 2 + len(n)))
        if n == "M_full":
            gp = P["mom_neck"]
            pts = [(x + (gp[0] + 80 * math.cos(a)) * h / 1000, y + (gp[1] + 34 * math.sin(a)) * h / 1000) for a in np.linspace(math.pi, 0, 9)]
            f = draw(f.astype(np.float32), lambda c: garland(c, pts, (0.98, 0.78, 0.25), 18, 4, 320))
    return sat(f, *C["SP"]["day"]) * (1 - 0.25 * k)


def s_end(t):
    v = t - C["EC"]
    P = C["SP"]
    cx, cy, z = P["corner"]
    f, M = room_day(t, cx, cy - 0.03, z + 0.43 + 0.02 * v, 3.0, 0.3)
    f, o = big(f, M, *P["corner_thing"], t=t, lit=1.0, eyes=1.0, lean=P["corner_lean"] + 0.10, star_ang=0.25, breath=0.5 + 0.5 * math.sin(t * 2.4), thin=0.95, red=0.3)
    return sat(f, *C["SP"]["day"]) * 0.55


def shot(t):
    T = C["T"]
    if t >= C["EC"]:
        return s_end(t)
    if t >= T["down"] - 0.06:
        return s_down(t)
    if t >= T["M"] - 0.06:
        return s_mom2(t)
    if t >= C["ONE2"]:
        return s_corner(t)
    if t >= T["houses2"] - 0.06:
        return s_houses(t, "ST_morn", "houses2", "_hn2", empty=True)
    if t >= T["eating"] - 0.06:
        return s_eating(t)
    if t >= T["ask"] - 0.06:
        return s_ask(t)
    if t >= T["dont"] - 0.06:
        return s_dont(t)
    if t >= C["WIN0"]:
        return s_window(t)
    if t >= T["cord"] - 0.06:
        return s_cord(t)
    if t >= T["night"] - 0.06:
        return s_night(t)
    if t >= T["tinsel"] - 0.06:
        return s_tinsel(t)
    if t >= T["one"] - 0.06:
        return s_one(t)
    if t >= C["TH0"]:
        return s_thirteen(t)
    if t >= T["houses"] - 0.06:
        return s_houses(t)
    if t >= C["DRAG0"]:
        return s_drag(t)
    if t >= T["mom"] - 0.06:
        return s_mom(t)
    return s_hook(t)


# ---------------- words on screen ----------------
HOT = {"curb", "never", "christmas", "dragged", "twelve", "thirteen", "one", "tinsel", "star", "lights", "cord", "window", "corner", "ask", "eating", "wearing", "tree", "perfect", "down"}
REDK = {"thirteen", "cord", "ask", "wearing", "down", "M"}


def popt(ctx, txt, x, y, size, col, t, t0, rot=0.0, d=0.07):
    a = t - t0
    if a < 0:
        return
    text(ctx, txt, x, y, size, col, scale=0.5 + 0.65 * min(1, a / d) - 0.15 * min(1, max(0, a - d) / 0.1), rot=rot)


def caption(c, t):
    T = C["T"]
    G, cur = [], []
    for s, e, w, k in C["W2"]:
        if cur and k != cur[-1][3]:
            G.append(cur)
            cur = []
        cur.append((s, e, w, k))
        if w[-1] in ",.?!…" or len(cur) == 3:
            G.append(cur)
            cur = []
    if cur:
        G.append(cur)
    for gi, g in enumerate(G):
        of = lambda q: 0.06 if q[0][0] - T[q[0][3]] < 0.12 else 0.03
        nxt = G[gi + 1][0][0] - of(G[gi + 1]) if gi + 1 < len(G) else 1e9
        if g[0][0] - of(g) <= t < min(nxt, g[-1][1] + 0.45):
            txt = " ".join(w for _, _, w, _ in g).upper()
            k = g[0][3]
            if k == "M":
                txt = "“" + txt.replace(".", "").replace("!", "") + "!”"
            h = any(w.lower().strip(".,?!…") in HOT for _, _, w, _ in g)
            text(c, txt, W / 2, C["SP"]["capy"].get(k, 1390), 104 if len(txt) < 15 else 86, (RED if k in REDK else YEL) if h or k == "M" else WHT, scale=0.8 + 0.2 * min(1, (t - g[0][0] + of(g)) / 0.08))
            break


def ring(c, x, y, r, a, k=1.0):
    c.save(), c.translate(x, y), c.rotate(-0.4)
    for lw, col in ((26, (0, 0, 0, 0.6 * a)), (15, (1, 0.15, 0.15, a))):
        c.new_path()
        n = 40
        for i in range(int(n * min(1, k)) + 1):
            q = 2 * math.pi * i / n * 1.06
            rr = r * (1 + 0.05 * math.sin(q * 2 + 1))
            (c.line_to if i else c.move_to)(rr * math.cos(q), rr * 0.95 * math.sin(q))
        c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_source_rgba(*col), c.set_line_width(lw), c.stroke()
    c.restore()


def arrow(c, x0, y0, x1, y1, col=RED, w=14):
    a = math.atan2(y1 - y0, x1 - x0)
    for lw, cc in ((w + 12, (0, 0, 0)), (w, col)):
        c.set_source_rgb(*cc), c.set_line_width(lw), c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(x0, y0), c.line_to(x1, y1), c.stroke()
        c.move_to(x1 - 46 * math.cos(a - 0.6), y1 - 46 * math.sin(a - 0.6)), c.line_to(x1, y1), c.line_to(x1 - 46 * math.cos(a + 0.6), y1 - 46 * math.sin(a + 0.6)), c.stroke()


def words(c, t):
    T, E, w = C["T"], C["END"], C["word"]
    if t < T["mom"] - 0.06:
        text(c, "IN THIS TOWN #14", W / 2, 150, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, max(0, (T["mom"] - 0.06 - t) / 0.15)))
    if T["mom"] - 0.06 <= t < C["DRAG0"]:
        S = C["STAMP"]
        x, y = C["SP"]["cal"]
        if t < S:
            calendar(c, x, y, 0.9 * back(min(1, (t - T["mom"] + 0.06) / 0.2)), "25", -0.06)
        else:
            a = t - S
            calendar(c, x, y, 0.9 + 0.12 * (1 - ease(a / 0.12)), "26", -0.06)
            if a < 0.45:  # yesterday's page flies off
                calendar(c, x + 900 * a, y - 300 * a + 900 * a * a, 0.9, "25", -0.06 + 3 * a)
    if T["houses"] - 0.06 <= t < C["TH0"] and "_hn" in C:
        for j, (x, y) in enumerate(C["_hn"]):
            popt(c, str(j + 1), x, y, (96 if j < 4 else 76 if j < 8 else 60), WHT, t, C["HN"][j])
    if C["TH0"] <= t < T["one"] - 0.06 and "_tn" in C:
        for j, (x, y) in enumerate(C["_tn"][:12]):
            popt(c, str(j + 1), x, y - 30, 84 if y > 1000 else 64, WHT, t, C["TN"][j])
        if t >= C["T13"]:
            x, y, s = C["_t13c"]
            ring(c, x, y, max(120, 300 * s), 1.0, (t - C["T13"]) / 0.25)
            popt(c, "13", min(900, x + 40), max(260, y - max(120, 300 * s) - 110), 210, RED, t, C["T13"], -0.05)
    if T["one"] - 0.06 <= t < T["tinsel"] - 0.06 and "_one" in C and t >= C["ONE"]:
        x, y, s = C["_one"]
        popt(c, "1", x - 260, y - 300, 260, RED, t, C["ONE"], -0.06)
    if T["tinsel"] - 0.06 <= t < C["STARW"] - 0.05:  # house numbers on the tinsel: everybody's
        for j, (lbl, x, y, d) in enumerate((("NO. 4", 250, 760, 0.25), ("NO. 9", 820, 980, 0.55), ("NO. 11", 300, 1240, 0.85))):
            t0 = T["tinsel"] + d
            if t >= t0:
                c.save(), c.translate(x, y + 260 * ease((t - T["tinsel"]) / 1.6)), c.rotate((-0.12, 0.10, -0.06)[j])
                c.rectangle(-95, -38, 190, 76), c.set_source_rgb(0.97, 0.95, 0.88), c.fill_preserve(), c.set_source_rgb(0, 0, 0), c.set_line_width(6), c.stroke()
                c.restore()
                text(c, lbl, x, y + 260 * ease((t - T["tinsel"]) / 1.6), 54, (0.85, 0.12, 0.12), stroke=0.0, rot=(-0.12, 0.10, -0.06)[j])
    if T["tinsel"] - 0.06 <= t < T["night"] - 0.06 and t >= C["STARW"] and "_star" in C:
        (x, y), s = C["_star"]
        arrow(c, x - 330, y + 420, x - 110, y + 120)
        popt(c, "OUR STAR", 360, y + 520, 140, RED, t, C["STARW"], -0.05)
    for k, ht in enumerate(C["B1"]):
        a = t - ht
        if 0 <= a < 0.7 and T["night"] - 0.06 <= t < T["cord"] - 0.06:
            px, py = ((250, 520), (830, 640), (290, 1240))[k]
            text(c, "HUSS", px, py, (130, 150, 185)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    if T["cord"] - 0.06 <= t < C["WIN0"] and t >= C["NOCORD"] and "_cord" in C:
        bx, by = C["_cord"]["base"]
        popt(c, "NO CORD", W / 2, 560, 200, RED, t, C["NOCORD"], -0.05)
    POPS = [(-270, -420, 150), (270, 400, 120), (-260, -480, 165), (250, 430, 140), (-250, -740, 170), (200, 760, 210)]
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.6 and T["HUSS"] <= t < T["eating"] - 0.08:
            dx, dy, sz = POPS[k % 6]
            text(c, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15), alpha=1.0 if a < 0.4 else max(0, (0.6 - a) / 0.2))
    if T["houses2"] - 0.06 <= t < C["ONE2"] and "_hn2" in C:
        for j, (x, y) in enumerate(C["_hn2"]):
            popt(c, str(j + 1), x, y, (96 if j < 4 else 76 if j < 8 else 60), WHT, t, C["HN2"][j])
    if C["ONE2"] <= t < T["M"] - 0.06 and "_corner" in C:
        x, y, s = C["_corner"]
        popt(c, "1", min(940, x + 330), y - 200, 260, RED, t, C["ONE2"], 0.06)
    if t >= C["EC"] + 0.10:
        P = C["EC"]
        popt(c, "IS YOUR TREE", W / 2, 215, 132, YEL, t, P + 0.12, -0.02)
        popt(c, "STILL UP?", W / 2, 350, 132, YEL, t, P + 0.22, -0.02)
        popt(c, "YES", 270, 1640, 170, WHT, t, P + 0.55, -0.06)
        popt(c, "NO", 810, 1640, 170, RED, t, P + 0.70, 0.06)
        if t > P + 0.9:
            text(c, "IN THIS TOWN #14", W / 2, 1800, 60, WHT, alpha=min(1, (t - P - 0.9) / 0.2))
    elif not (T["HUSS"] <= t < T["eating"] - 0.05):
        caption(c, t)


def frame(i):
    t = i / FPS_
    f = shot(t)
    return onframe(post(np.clip(f, 0, 255).astype(np.float32), i), lambda c: words(c, t))


def run(argv, ctx):
    C.update(ctx)
    C["SP"] = json.load(open(os.path.join(HERE, "spots.json")))
    D, mode = C["D"], argv[2]
    cv2.setNumThreads(1 if mode == "video" else 2)
    if mode == "test":
        ts = [float(x) for x in argv[3].split(",")] if len(argv) > 3 else [i * 1.0 for i in range(int(C["TOTAL"]) + 1)]
        tiles = [cv2.resize(frame(int(x * FPS_)), (270, 480), interpolation=cv2.INTER_AREA) for x in ts]
        for q, x in zip(tiles, ts):
            cv2.putText(q, f"{x:.2f}", (190, 16), 0, 0.5, (0, 255, 0), 1)
        while len(tiles) % 8:
            tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(D + "test.jpg", np.vstack([np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]))
    elif mode == "full":
        cv2.imwrite(D + "full.jpg", np.hstack([cv2.resize(frame(int(float(x) * FPS_)), (720, 1280), interpolation=cv2.INTER_AREA) for x in argv[3].split(",")]))
    elif mode == "cover":
        import cover
        cover.make(D, C)
    else:
        import subprocess
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS_), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", D + f"video_{argv[3] if len(argv) > 3 else 'all'}.mp4"], stdin=subprocess.PIPE)
        n, (k, m) = int(C["TOTAL"] * FPS_), [int(x) for x in (argv[3] if len(argv) > 3 else "0of1").split("of")]
        for i in range(n * k // m, n * (k + 1) // m):
            p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        p.wait()
        print("done", C["TOTAL"])
