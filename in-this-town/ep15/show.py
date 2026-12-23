"""In This Town #15 "Just in Case": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~2.5 s.
boxer.py = the fifth box, boxes() = the four normal boxes laid on the garage floor in code (the count is always right), people.py = the kid / Mom / Dad,
engine25.py = camera, grain, captions."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from people import Face
from tree import affine, paste, prem
from boxer import Boxer

C, A = {}, {}
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get("IMGDIR", os.path.join(HERE, "img"))
MSK = os.environ.get("MASKDIR", os.path.join(HERE, "masks"))
FPS_ = 30
DAY = (1.02, 1.02, 1.04)
NIGHTG = (0.55, 0.55, 0.66)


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
    return need("thing", lambda: Boxer(IMG))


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


def shadow(f, x, y, rx, ry, a=0.45, col=(40, 44, 56)):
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


def kid(f, X, Y, s, t, ang=0.0, grade=(1, 1, 1), talk=True, **k):
    m = float(C["mouth"][min(len(C["mouth"]) - 1, int(t * FPS_))]) if talk else 0.0
    k.setdefault("mouth", m), k.setdefault("lid", blinkt(t))
    return who("K_talk").draw(f, X + 5 * math.sin(t * 1.9), Y + 4 * math.sin(t * 2.3) - 9 * m, s, ang + 0.016 * math.sin(t * 1.6) + 0.02 * m * math.sin(t * 5), np.array(grade, np.float32), **k)


# ---------------- cut-outs: the family, the boxes ----------------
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
        s = h / self.h
        sx = -s if flip else s
        return paste(f, self.q, affine(sx, s * sy, lean, self.fx if px is None else px, self.h - 4 if py is None else py, x, y), alpha, np.array(grade, np.float32))


def cut(n):
    return need("c_" + n, lambda: Cut(n))


def big(f, M, gx, gy, ht, sh=0.45, **k):
    """the fifth box standing on the picture point (gx, gy), ht in picture heights"""
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    if sh:
        f = shadow(f, x + 0.02 * h, y, 0.16 * h, 0.018 * h, sh)
    o = k.pop("out", {})
    return thing().draw(f, x, y, h, out=o, **k), o


def boxes(f, M, key="boxes", grade=DAY, out=None, front=None, cy=None, taped=False):
    """the normal boxes (spots key: gx, gy, ht, pic, flip); front: None = all, True/False = only nearer/farther than cy"""
    for i, (gx, gy, ht, n, fl, sy) in enumerate(C["SP"][key]):
        if front is not None and ((gy > cy) != front):
            continue
        x, y, z = at(M, gx, gy)
        h = ht * SH * z
        c = cut(n)
        f = shadow(f, x, y, 0.62 * h, 0.07 * h, 0.40)
        f = c.draw(f, x, y, h, 0.0, grade, sy=sy, flip=bool(fl), px=c.w * 0.5)
        if out is not None:
            out[i] = (x, y - h * sy - 40)
    return f


def people(f, M, key, grade=DAY, t=0.0, out=None):
    for i, (n, (gx, gy, ht)) in enumerate(C["SP"][key].items()):
        x, y, zz = at(M, gx, gy)
        h = ht * SH * zz
        f = shadow(f, x, y, 0.20 * h, 0.025 * h, 0.4)
        f = cut(n).draw(f, x, y, h, 0.004 * math.sin(t * 2 + len(n)), grade)
        if out is not None:
            out[n] = (x, y - h - 50)
    return f


def night(f, k=1.0):
    """night grade that keeps the lit string lights: dark blue, bright things stay"""
    lum = f.mean(2, keepdims=True)
    lit = np.clip((lum - 170) / 60, 0, 1)
    dk = f * np.array((0.80, 0.55, 0.42), np.float32) * 0.62
    out = dk * (1 - lit) + f * np.array((0.55, 0.80, 1.05), np.float32) * lit
    return f * (1 - k) + out * k


def warm(f):
    return sat(f, *C["SP"]["warm"])


def morning(f):
    return sat(f, *C["SP"]["morn"])


def garage(t, cx, cy, zz, seed=0.0, a=1.0, b=0):
    M = cam(cx, cy, zz, t, a, seed)
    return warp(soft("GAR", b) if b else pic("GAR"), M), M


def gar_night():
    return need("garn", lambda: night(pic("GAR"), 1.0))


def breathe(t):
    return 0.5 + 0.5 * math.sin(t * 2.6)


def tape_x(f, o, k=1.0, grade=(1, 1, 1)):
    """two strips of packing tape across its shut flaps, an X"""
    A_, B_, C_, D_ = [np.float32(p) for p in o["open"]]
    g = np.array(grade, np.float32) / 255

    def fn(c):
        for p0, p1 in ((A_ + (B_ - A_) * 0.15, C_ + (D_ - C_) * 0.15), (B_ + (A_ - B_) * 0.15, D_ + (C_ - D_) * 0.15)):
            p1 = p0 + (p1 - p0) * min(1.0, k)
            d = p1 - p0
            n = np.float32([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-6) * 30 * o["s"]
            c.move_to(*(p0 + n)), c.line_to(*(p1 + n)), c.line_to(*(p1 - n)), c.line_to(*(p0 - n)), c.close_path()
            c.set_source_rgba(0.93 * g[2] * 255, 0.84 * g[1] * 255, 0.62 * g[0] * 255, 0.75), c.fill()
        # down the front edge too
        f0 = (A_ + B_) / 2
        hw_ = 34 * o["s"]
        c.move_to(f0[0] - hw_, f0[1] - 4), c.line_to(f0[0] + hw_, f0[1] - 4), c.line_to(f0[0] + hw_, f0[1] + 230 * o["s"] * min(1, k)), c.line_to(f0[0] - hw_, f0[1] + 230 * o["s"] * min(1, k)), c.close_path()
        c.set_source_rgba(0.93 * g[2] * 255, 0.84 * g[1] * 255, 0.62 * g[0] * 255, 0.6), c.fill()
    return draw(f.astype(np.float32), fn)


def dad_eyes(f, o, t, look=0.0, lid=0.0, grade=(1, 1, 1)):
    """Dad's eyes look out of the hand-hold slots"""
    sp = C["SP"]["D_smile"]
    im = need("dsrc", lambda: imread(IMG, "D_smile").astype(np.float32))
    s = o["s"]
    sw, sh_ = 112 * s, 40 * s
    for (sx, sy), (ex, ey, rx, ry) in zip(o["slots"], sp["eyes"]):
        cw, ch = int(rx * 2.6), int(ry * 1.9)
        x0, y0 = int(ex - cw / 2 + look * rx * 0.5), int(ey - ch / 2)
        crop_ = im[max(0, y0):y0 + ch, max(0, x0):x0 + cw]
        if crop_.size == 0:
            continue
        ww, hh = max(2, int(sw * 0.98)), max(2, int(sh_ * 0.98 * (1 - 0.92 * lid)))
        e = cv2.resize(crop_, (ww, hh), interpolation=cv2.INTER_AREA) * np.array(grade, np.float32)
        m = np.zeros((int(sh_) + 2, int(sw) + 2), np.float32)
        r = int(sh_ / 2)
        cv2.rectangle(m, (r, 0), (int(sw) - r, int(sh_)), 1.0, -1)
        cv2.circle(m, (r, r), r, 1.0, -1), cv2.circle(m, (int(sw) - r, r), r, 1.0, -1)
        m = cv2.GaussianBlur(m, (0, 0), 1.5)
        X0, Y0 = int(sx - sw / 2), int(sy - sh_ / 2)
        cy0 = Y0 + (m.shape[0] - hh) // 2
        if X0 < 0 or Y0 < 0 or X0 + m.shape[1] > W or Y0 + m.shape[0] > H:
            continue
        reg = f[Y0:Y0 + m.shape[0], X0:X0 + m.shape[1]]
        reg[:] = reg * (1 - m[..., None] * 0.95) + np.array((8, 6, 6), np.float32) * m[..., None] * 0.95   # dark slot first
        sub = f[cy0:cy0 + hh, X0 + 1:X0 + 1 + ww]
        mm = m[cy0 - Y0:cy0 - Y0 + hh, 1:1 + ww][..., None]
        vig = np.clip(1.2 - 1.3 * (np.abs(np.linspace(-1, 1, hh))[:, None] ** 2), 0.2, 1)[..., None]
        sub[:] = sub * (1 - mm) + e[:sub.shape[0], :sub.shape[1]] * vig[:sub.shape[0]] * mm
    return f


# ================ the shots ================
def s_hook(t):
    P = C["SP"]
    K = C["BOXW"]
    cx, cy, z = P["hook"]
    z += 0.04 * ease(t / 3.0)
    u = ease((t - K) / 0.14) if t >= K else 0.0
    if u:
        c2 = P["hook2"]
        z, cx, cy = z + (c2[2] - z) * u + 0.08 * (t - K), cx + (c2[0] - cx) * u, cy + (c2[1] - cy) * u
    f, M = garage(t, cx, cy, z)
    t2 = st(t)
    cyv = P["c_hook"][1]
    f = boxes(f, M, "boxes", front=False, cy=cyv)
    f, o = big(f, M, *P["c_hook"], flap=0.05 + 0.18 * breathe(t2) + 0.35 * pulse(t, [C["EYE0"]], 0.08, 0.25, 0.3), lean=0.012 * math.sin(t2 * 2), breath=breathe(t2), t=t,
               eyes=pulse(t, [C["EYE0"], K + 0.05], 0.06, 0.5, 0.25), look=(0.4 * math.sin(t * 1.3), 0))
    f = boxes(f, M, "boxes", front=True, cy=cyv)
    f = warm(f)
    if t < K + 0.10:
        k_ = P["kid"]
        f = kid(f, k_[0] - 1000 * ease((t - K + 0.02) / 0.12), k_[1], k_[2], t, wide=0.4)
    return f


def s_filled(t):
    """empty boxes get filled: close on its top, the flaps lift"""
    P = C["SP"]
    v = t - C["T"]["filled"]
    f = need("garsoft", lambda: warm(warp(soft("GAR", 12), matrix(0.5, 0.55, 1.5)))).copy()
    h = 2400 * (1 + 0.04 * v)
    fx, fy = thing().feet_for(540, 700 + 20 * v, h)
    k = ease((t - C["FILL"] + 0.1) / 0.5)
    f = thing().draw(f, fx, fy, h, t=t, flap=0.10 + 0.95 * k + 0.08 * math.sin(t * 5), eyes=0.6 + 0.4 * k, look=(-0.3, 0.2), breath=breathe(t), grade=(1.03, 1.03, 1.05))
    return f


def s_dad(t):
    """Dad keeps every box. Just in case."""
    P = C["SP"]
    v = t - C["T"]["dad"]
    cx, cy, z = P["dadcam"]
    f, M = garage(t, cx + 0.02 * v, cy, z + 0.05 * v, 2.0, 0.7)
    gx, gy, ht = P["stack0"]
    x, y, zz = at(M, gx, gy)
    f = shadow(f, x, y, 0.4 * ht * SH * zz, 0.05 * ht * SH * zz, 0.45)
    yb = y
    for j, (n, w_, fl) in enumerate(P["stack"]):
        c = cut(n)
        h = w_ * ht * SH * zz
        f = c.draw(f, x + (12 if j % 2 else -10) * zz, yb, h, 0.02 * ((j % 3) - 1), DAY, flip=bool(fl), px=c.w * 0.5)
        yb -= h * 0.93
    C["_stack"] = (x, yb)
    f = people(f, M, "dadpos", t=t)
    return warm(f)


def s_four(t):
    """there's four of us. we got four big presents."""
    P = C["SP"]
    v = t - C["T"]["four"]
    cx, cy, z = P["famcam"]
    f, M = garage(t, cx, cy, z + 0.04 * v, 3.0, 0.6)
    o = {}
    f = people(f, M, "fam", t=t, out=o)
    C["_fam"] = [o[n] for n in P["fam"]]
    return warm(f)


def s_row(t, key, v0, five=False, cam_=None, taped=False, morning_=False):
    P = C["SP"]
    v = t - v0
    cx, cy, z = cam_ or P["rowcam"]
    f, M = garage(t, cx, cy, z, 4.0, 0.6)
    o = {}
    f = boxes(f, M, "row", out=o)
    C["_row"] = [o[i] for i in sorted(o)]
    if five:
        oo = {}
        sit = taped
        gx, gy, ht = P["c_row"]
        f, oo = big(f, M, gx, gy, ht, t=t, flap=0.0 if sit else 0.08 + 0.12 * breathe(t), sit=sit,
                    eyes=0.0 if sit else pulse(t, [C["FIVE"]], 0.05, 0.4, 0.3), breath=0.0 if sit else breathe(t), out={})
        if sit:
            f = tape_x(f, oo)
        C["_five"] = oo
    return morning(f) if morning_ else warm(f)


def s_boxes4(t):
    return s_row(t, "row", C["T"]["boxes4"], cam_=C["SP"]["rowcam4"])


def s_five(t):
    P = C["SP"]
    v = t - C["T"]["five"]
    a, b = P["fivecam0"], P["fivecam1"]
    k = ease((t - C["FIVE"] + 0.35) / 0.3)
    cam_ = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k + punch(t, C["FIVE"], 0.05)]
    return s_row(t, "row", C["T"]["five"], five=True, cam_=cam_, morning_=True)


def s_taller(t):
    """it was taller than Dad: tilt up from Dad to its eyes"""
    P = C["SP"]
    v = t - C["T"]["taller"]
    k = ease(v / 0.9)
    cx, cy, z = P["tallcam"]
    f, M = garage(t, cx, cy - 0.10 * k, z, 5.0, 0.5)
    gx, gy, ht = P["c_tall"]
    f, o = big(f, M, gx, gy, ht, t=t, flap=0.05 + 0.1 * breathe(t), eyes=0.3 + 0.7 * k, look=(-0.5, 0.4), breath=breathe(t))
    f = people(f, M, "dadtall", t=t)
    return morning(f)


def s_empty(t):
    """and it was empty: down into it"""
    v = t - C["T"]["empty"]
    f = need("garsoft2", lambda: morning(warp(soft("GAR", 16), matrix(0.5, 0.80, 1.7)))).copy()
    h = 2500 * (1 + 0.05 * v)
    fx, fy = thing().feet_for(520, 640, h)
    k = ease((t - C["EMP"] + 0.25) / 0.35)
    f = thing().draw(f, fx, fy + 120 * k, h, t=t, flap=1.15 + 0.12 * math.sin(t * 4), open_=0.15 + 0.35 * k, eyes=0.5, breath=breathe(t))
    return f


def s_said(t):
    """and it said, just in case. in Dad's writing."""
    v = t - C["T"]["said"]
    f = need("garsoft3", lambda: morning(warp(soft("GAR", 18), matrix(0.45, 0.6, 1.8)))).copy()
    h = 3300 * (1 + 0.04 * v)
    o = {}
    s_ = h / thing().Htot
    fx, fy = 470 - 60 * ease(v / 2.4), 900 + (460 + thing().Lg) * s_
    f = thing().draw(f, fx, fy, h, t=t, out=o, flap=0.05, eyes=0.4, look=(0.3, 0.6), breath=breathe(t))
    C["_write"] = o.get("write")
    return f


def s_remember(t):
    P = C["SP"]
    v = t - C["T"]["remember"]
    f = warp(soft("GAR", 10), cam(0.5, 0.5, 1.3, t, 0.4, 3.0))
    f = morning(f)
    X, Y, s = P["dadface"]
    sx_ = 3 * math.sin(t * 31) * pulse(t, [C["REM"]], 0.05, 0.3, 0.2)
    return who("D_smile").draw(f, X + sx_, Y, s * (1.04 + 0.04 * v), 0.02 * math.sin(t * 1.7), np.array(DAY, np.float32), mouth=0.05, rest=0.0, lid=blinkt(t, 1.6), wide=0.7)


def s_night(t):
    """that night, I heard tape: the kid in bed"""
    P = C["SP"]
    v = t - C["T"]["night"]
    k_ = P["kbed"]
    sx, sy = shake(t, 5 * pulse(t, [C["TAPE"], C["TAPE"] + 0.7], 0.03, 0.15, 0.2))
    f = warp(pic("K_bed"), cam(k_[0], k_[1], k_[2] + 0.10 * v + punch(t, C["TAPE"], 0.08), t, 0.6, 7.0, sx, sy))
    return sat(f, 1.08, 0.96)


def s_snore(t):
    """slow huss x3: the box breathes in the dark garage"""
    P = C["SP"]
    v = t - C["T"]["H1"]
    cx, cy, z = P["snorecam"]
    M = cam(cx, cy, z + 0.05 * v, t, 0.4, 6.0)
    f = warp(gar_night(), M)
    br = pulse(t, C["B1"], 0.14, 0.06, 0.35)
    cyv = P["c_hook"][1]
    f = boxes(f, M, "boxes", grade=NIGHTG, front=False, cy=cyv)
    f, o = big(f, M, *P["c_hook"], t=t, flap=0.1 + 0.85 * br, breath=0.3 + 1.5 * br, eyes=1.0, look=(0.6 * math.sin(t * 2), 0), grade=NIGHTG, sh=0.2)
    f = boxes(f, M, "boxes", grade=NIGHTG, front=True, cy=cyv)
    return f


def s_walk(t):
    """it was walking around the garage; looking for something to fill it: at the door"""
    P = C["SP"]
    if t >= C["LOOK"]:
        return s_door(t)
    v = t - C["T"]["walking"]
    cx, cy, z = P["walkcam"]
    M = cam(cx + 0.03 * v, cy, z, t, 0.5, 8.0)
    f = warp(gar_night(), M)
    f = boxes(f, M, "boxes", grade=NIGHTG)
    gx = P["walk"][0] + P["walk"][3] * v
    x, y, zz = at(M, gx, P["walk"][1])
    h = P["walk"][2] * SH * zz
    ph = v * 2 * math.pi / 0.64
    s = h / thing().Htot
    hipx = x
    legs = []
    for i, dx in enumerate((-95, 95)):
        sw_ = math.sin(ph + i * math.pi)
        fx_ = hipx + dx * s + 130 * s * sw_
        fy_ = y - max(0, math.cos(ph + i * math.pi)) * 60 * s
        legs.append((hipx + dx * s + 70 * s * sw_, y - 330 * s, fx_, fy_))
    f = shadow(f, x, y, 0.16 * h, 0.02 * h, 0.35)
    bob = abs(math.sin(ph)) * 20 * s
    f = thing().draw(f, x, y - bob, h, t=t, legs=legs, lean=0.04 * math.sin(ph), flap=0.15 + 0.15 * abs(math.sin(ph)), eyes=1.0, look=(0.8, 0), grade=NIGHTG,
                     armL=(x - 260 * s, y - 900 * s, x - 300 * s + 60 * s * math.sin(ph), y - 600 * s), armR=(x + 320 * s, y - 900 * s, x + 330 * s - 60 * s * math.sin(ph), y - 600 * s))
    return f


def s_door(t):
    """the inside door opens a crack: two glints in the dark gap"""
    P = C["SP"]
    v = t - C["LOOK"]
    Mh = cam(0.5, 0.5, 1.2 + 0.05 * v, t, 0.4, 2.0)
    hall = need("halln", lambda: night(pic("HALL"), 0.9))
    f = warp(hall, Mh)
    d = P["door"]
    q = np.float32([at(Mh, d[0], d[1])[:2], at(Mh, d[2], d[1])[:2], at(Mh, d[2], d[3])[:2], at(Mh, d[0], d[3])[:2]])
    hole = np.zeros((H, W), np.float32)
    cv2.fillPoly(hole, [q.astype(np.int32)], 1.0, cv2.LINE_AA)
    dark = np.zeros((H, W, 3), np.float32) + np.array((14, 10, 10), np.float32)
    hh = (q[2][1] - q[0][1]) * 1.35
    s_ = hh / thing().Htot
    X, Y = thing().feet_for(q[1][0] - 0.10 * (q[1][0] - q[0][0]) - 88 * s_, q[0][1] + 0.30 * (q[2][1] - q[0][1]), hh, lean=-0.05)
    dark = thing().draw(dark, X, Y, hh, t=t, eyes=1.0, look=(-0.7, 0.1), flap=0.1, grade=(0.26, 0.26, 0.33), lean=-0.05)
    f = f * (1 - hole[..., None]) + dark * hole[..., None]
    th = min(0.95, 0.95 * ease(v / 0.7))   # the door swings in a crack, on its left hinge
    x0, y0, x1, y1 = q[0][0], q[0][1], q[1][0], q[2][1]
    wd = (x1 - x0)
    xr = x0 + wd * math.cos(th)
    grow = 1 + 0.22 * math.sin(th)
    cy_ = (y0 + y1) / 2
    dst = np.float32([[x0, y0], [xr, cy_ - (cy_ - y0) * grow], [xr, cy_ + (y1 - cy_) * grow], [x0, y1]])
    src = np.float32([[d[0] * SW, d[1] * SH], [d[2] * SW, d[1] * SH], [d[2] * SW, d[3] * SH], [d[0] * SW, d[3] * SH]])
    Hm = cv2.getPerspectiveTransform(src, dst)
    dm = need("doorm", lambda: np.dstack([hall, np.zeros(hall.shape[:2], np.float32)])).copy()
    dm[int(d[1] * SH):int(d[3] * SH), int(d[0] * SW):int(d[2] * SW), 3] = 1.0
    dw = cv2.warpPerspective(dm, Hm, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    f = f * (1 - dw[..., 3:]) + dw[..., :3] * dw[..., 3:] * (0.85 + 0.15 * math.cos(th))
    return f


def s_dont(t):
    P = C["SP"]
    v = t - C["T"]["dont"]
    f = need("halldk", lambda: cv2.GaussianBlur(night(pic("HALL"), 1.0), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.1, t, 0.5, 3.0))
    X, Y, s = P["momface"]
    sh = 2.0 * math.sin(t * 41)
    return who("M_smile").draw(f, X + sh, Y, s * (1.04 + 0.04 * v), 0.01 * math.sin(t * 1.8), np.array((0.62, 0.66, 0.86), np.float32), mouth=0.2, rest=0.2, lid=blinkt(t, 1.4), wide=0.8)


def s_relax(t):
    """Dad said, relax: his grin; 'flatten': Dad in the dark garage, it rises behind him"""
    P = C["SP"]
    v = t - C["T"]["relax"]
    if t < C["FLAT"]:
        f = need("garnsoft", lambda: cv2.GaussianBlur(gar_night(), (0, 0), 12))
        f = warp(f, cam(0.5, 0.5, 1.2, t, 0.5, 4.0))
        X, Y, s = P["dadface"]
        return who("D_smile").draw(f, X, Y, s * (1.02 + 0.03 * v), 0.02 * math.sin(t * 1.5), np.array((0.72, 0.74, 0.92), np.float32), mouth=0.9, rest=0.9, lid=blinkt(t, 2.0), smile=0.3)
    u = t - C["FLAT"]
    cx, cy, z = P["relaxcam"]
    M = cam(cx, cy, z + 0.06 * u, t, 0.6, 5.0)
    f = warp(gar_night(), M)
    gx, gy, ht = P["c_relax"]
    k = ease(u / 0.8)
    f, o = big(f, M, gx, gy, ht * (0.70 + 0.30 * k), t=t, flap=0.1 + 1.0 * k, eyes=k, look=(0.6, 0.5), grade=NIGHTG, sh=0.0, legs_on=k > 0.3,
               armL=None, armR=None)
    x, y, zz = at(M, *P["dadrelax"][:2])
    h = P["dadrelax"][2] * SH * zz
    f = cut("D_full").draw(f, x, y, h, 0.0, (0.80, 0.80, 0.95))
    g = np.exp(-((xx - x - 0.12 * h) / (0.25 * h)) ** 2 - ((yy - y + 0.45 * h) / (0.30 * h)) ** 2)[..., None]   # his flashlight
    return f + g * np.array((60, 80, 90), np.float32)


def s_attack(t):
    """fast huss x6: three flashes of it coming at us, mouth open, closer each time; then it comes down over us"""
    H_ = C["HUSS"]
    if t >= C["BLACK"]:
        return np.zeros((H, W, 3), np.float32) + 4.0
    i = 0 if t < H_[2] - 0.01 else 1 if t < H_[4] - 0.01 else 2
    t0 = H_[2 * i]
    v = t - t0
    bri = 0.30 + 0.90 * math.exp(-max(0, v) / 0.25)
    fl = 0.5 + 0.5 * math.sin(t * 38)
    f = need("garndk", lambda: cv2.GaussianBlur(warp(gar_night(), matrix(0.5, 0.55, 1.4)), (0, 0), 10) * 0.7).copy()
    h = (2600, 4000, 6800)[i] * (1 + 0.22 * v)
    sx, sy = shake(t, 12)
    ex = (1250, 1400, 1700)[i]
    X, Y = thing().feet_for(540 + sx, ex + sy, h)
    s = h / thing().Htot
    f = thing().draw(f, X, Y, h, t=t, flap=1.7 + 0.3 * fl, open_=(0.55, 0.8, 1.0)[i], eyes=1.0, red=0.4 + 0.5 * fl, breath=fl, grade=(0.7, 0.66, 0.72),
                     armL=(540 - 520 * s * 2.2, ex + 200 * s, 540 - 650 * s * 2.2 - 40 * fl, ex - 300 * s, 1.2, 0.5), armR=(540 + 520 * s * 2.2, ex + 200 * s, 540 + 650 * s * 2.2 + 40 * fl, ex - 300 * s, 1.2, -0.5))
    f = sat(f, 1.1, 0.95)
    return np.clip(f * bri, 0, 255) + 50 * math.exp(-max(0, v) / 0.05)


def s_still(t):
    return s_row(t, "row", C["T"]["still"], five=True, cam_=C["SP"]["stillcam"], taped=True, morning_=True)


def s_three(t):
    P = C["SP"]
    v = t - C["T"]["three"]
    cx, cy, z = P["famcam"]
    f, M = garage(t, cx, cy, z + 0.03 * v, 3.0, 0.6)
    o = {}
    f = people(f, M, "fam3", t=t, out=o)
    C["_fam3"] = [o[n] for n in P["fam3"]]
    gx, gy, _ = P["fam"]["D_full"]
    C["_dadspot"] = at(M, gx, gy)[:2]
    return morning(f)


def s_heavy(t):
    """the fifth one's heavy now: Dad's eyes in the slots"""
    v = t - C["T"]["heavy"]
    f = need("garsoft4", lambda: morning(warp(soft("GAR", 16), matrix(0.5, 0.85, 1.7)))).copy()
    h = 5600 * (1 + 0.04 * v)
    o = {}
    fx, fy = thing().feet_for(540, 620, h * 0.62)
    f = thing().draw(f, fx, fy, h * 0.62, t=t, out=o, flap=0.0, legs_on=False, eyes=0.0, lean=0.012 * math.sin(t * 9) * pulse(t, [C["HEAVY"]], 0.05, 0.3, 0.3))
    f = tape_x(f, o)
    k = ease((t - C["HEAVY"] + 0.05) / 0.15)
    if k > 0:
        f = dad_eyes(f, o, t, look=0.6 * math.sin(t * 1.7), lid=blinkt(t, 1.3) * k + (1 - k))
    return f


def s_keeping(t):
    """Mom says we're keeping it: she pats it"""
    P = C["SP"]
    v = t - C["T"]["keeping"]
    cx, cy, z = P["keepcam"]
    f, M = garage(t, cx, cy, z + 0.04 * v, 2.0, 0.5)
    gx, gy, ht = P["c_keep"]
    f, o = big(f, M, gx, gy, ht, t=t, flap=0.0, sit=True, eyes=0.0, out={})
    f = tape_x(f, o)
    f = dad_eyes(f, o, t, look=-0.8, lid=blinkt(t, 1.1))
    f = people(f, M, "keep", t=t)
    return morning(f)


def s_mom2(t):
    """Just in case! - Mom, big smile"""
    P = C["SP"]
    v = t - C["T"]["M"]
    f = need("garsoft5", lambda: morning(warp(soft("GAR", 10), matrix(0.5, 0.75, 1.5)))).copy()
    X, Y, s = P["momface"]
    m = float(C["mmouth"][min(len(C["mmouth"]) - 1, int(t * FPS_))])
    return who("M_smile").draw(f, X, Y, s * (1.10 + 0.05 * v), 0.012 * math.sin(t * 1.8), np.array(DAY, np.float32), mouth=max(0.55, m * 1.1), rest=0.5, lid=0.0, wide=0.6)


def s_end(t):
    v = t - C["EC"]
    f = need("garsoft4", lambda: morning(warp(soft("GAR", 16), matrix(0.5, 0.85, 1.7)))).copy()
    h = 5600 * (1.04 + 0.02 * v)
    o = {}
    fx, fy = thing().feet_for(540, 600, h * 0.42)
    f = thing().draw(f, fx, fy, h * 0.42, t=t, out=o, flap=0.0, legs_on=False, eyes=0.0)
    f = tape_x(f, o)
    f = dad_eyes(f, o, t, look=0.8 * math.sin(t * 0.9), lid=blinkt(t, 1.7))
    return f * 0.62


def shot(t):
    T = C["T"]
    if t >= C["EC"]:
        return s_end(t)
    for k, fn in (("M", s_mom2), ("keeping", s_keeping), ("heavy", s_heavy), ("three", s_three), ("still", s_still), ("HUSS", s_attack), ("relax", s_relax),
                  ("dont", s_dont), ("walking", s_walk), ("H1", s_snore), ("night", s_night), ("remember", s_remember), ("said", s_said), ("empty", s_empty),
                  ("taller", s_taller), ("five", s_five), ("boxes4", s_boxes4), ("four", s_four), ("dad", s_dad), ("filled", s_filled)):
        if t >= T[k] - 0.06:
            return fn(t)
    return s_hook(t)


# ---------------- words on screen ----------------
HOT = {"never", "empty", "filled", "every", "case", "four", "five", "taller", "writing", "remember", "tape", "fill", "see", "flatten", "still", "three", "heavy", "keeping", "M"}
REDK = {"filled", "five", "empty", "remember", "fill", "see", "three", "heavy", "M"}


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
            h = any(w.lower().strip(".,?!…'s") in HOT for _, _, w, _ in g)
            text(c, txt, W / 2, C["SP"]["capy"].get(k, 1500), 104 if len(txt) < 15 else 86, (RED if k in REDK else YEL) if h or k == "M" else WHT, scale=0.8 + 0.2 * min(1, (t - g[0][0] + of(g)) / 0.08))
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
    T = C["T"]
    nocap = False
    if t < T["filled"] - 0.06:
        text(c, "IN THIS TOWN #15", W / 2, 150, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, max(0, (T["filled"] - 0.06 - t) / 0.15)))
    if T["dad"] - 0.06 <= t < T["four"] - 0.06 and t >= C["JIC"] and "_stack" in C:
        x, y = C["_stack"]
        popt(c, "JUST IN CASE", max(330, min(750, x + 40)), max(330, y - 60), 96, YEL, t, C["JIC"], -0.06)
    if T["four"] - 0.06 <= t < T["boxes4"] - 0.06 and "_fam" in C:
        for j, (x, y) in enumerate(C["_fam"]):
            popt(c, str(j + 1), x, max(240, y), 120, WHT, t, C["FAM"][j])
    if T["boxes4"] - 0.06 <= t < T["five"] - 0.06 and "_row" in C:
        for j, (x, y) in enumerate(C["_row"][:4]):
            popt(c, str(j + 1), x, max(240, y), 130, WHT, t, C["BX4"][j])
    if T["five"] - 0.06 <= t < T["taller"] - 0.06 and "_row" in C:
        for j, (x, y) in enumerate(C["_row"][:4]):
            popt(c, str(j + 1), x, max(240, y), 110, WHT, t, C["B5"][j])
        if t >= C["FIVE"] and "_five" in C and C["_five"]:
            x, y = C["_five"]["slots"][0]
            x = (C["_five"]["slots"][0][0] + C["_five"]["slots"][1][0]) / 2
            r = max(140, 560 * C["_five"]["s"])
            ring(c, x, y + 330 * C["_five"]["s"], r, 1.0, (t - C["FIVE"]) / 0.25)
            popt(c, "5", min(930, x + r * 0.75), max(260, y - r - 30), 240, RED, t, C["FIVE"], -0.05)
    if T["said"] - 0.06 <= t < T["remember"] - 0.06 and t >= C["WRIT"]:
        popt(c, "DAD'S WRITING", W / 2, 360, 120, RED, t, C["WRIT"], -0.04)
    if T["remember"] - 0.06 <= t < T["night"] - 0.06 and t >= C["REM"]:
        popt(c, "?", 880, 520, 300, RED, t, C["REM"], 0.12)
    if T["night"] - 0.06 <= t < T["H1"] - 0.06:
        for j, (dx, dy, rot) in enumerate(((-200, 520, -0.12), (210, 760, 0.10))):
            a = t - (C["TAPE"] + 0.7 * j)
            if 0 <= a < 0.8:
                text(c, "SKRRRT", W / 2 + dx, dy, 150, YEL, scale=0.5 + 0.62 * min(1, a / 0.07), rot=rot, alpha=min(1, (0.8 - a) / 0.25))
    for k, ht in enumerate(C["B1"]):
        a = t - ht
        if 0 <= a < 0.7 and T["H1"] - 0.06 <= t < T["walking"] - 0.06:
            px, py = ((250, 520), (830, 640), (290, 1240))[k]
            text(c, "HUSS", px, py, (130, 150, 185)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    POPS = [(-270, -420, 150), (270, 400, 120), (-260, -480, 165), (250, 430, 140), (-250, -740, 170), (200, 760, 210)]
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.6 and T["HUSS"] <= t < C["BLACK"]:
            dx, dy, sz = POPS[k % 6]
            text(c, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15), alpha=1.0 if a < 0.4 else max(0, (0.6 - a) / 0.2))
    if C["BLACK"] <= t < T["still"] - 0.06:
        popt(c, "SKRRRT", W / 2, H / 2, 190, YEL, t, C["BLACK"] + 0.06, -0.08)
        nocap = True
    if T["still"] - 0.06 <= t < T["three"] - 0.06 and "_row" in C:
        pts = list(C["_row"][:4])
        if C.get("_five"):
            fv = C["_five"]
            pts.append((fv["top"][0], fv["top"][1] - 60))
        for j, (x, y) in enumerate(pts):
            popt(c, str(j + 1), x, max(240, y), 120, RED if j == 4 else WHT, t, C["ST5"][j])
    if T["three"] - 0.06 <= t < T["heavy"] - 0.06 and "_fam3" in C:
        for j, (x, y) in enumerate(C["_fam3"]):
            popt(c, str(j + 1), x, max(240, y), 120, WHT, t, C["THR"][j])
        if t > C["THR"][-1] + 0.35 and "_dadspot" in C:
            x, y = C["_dadspot"]
            popt(c, "?", min(960, x), y - 420, 260, RED, t, C["THR"][-1] + 0.35)
    if t >= C["EC"] + 0.10:
        P = C["EC"]
        popt(c, "DO YOU KEEP", W / 2, 215, 132, YEL, t, P + 0.12, -0.02)
        popt(c, "THE BOXES?", W / 2, 350, 132, YEL, t, P + 0.22, -0.02)
        popt(c, "YES", 270, 1640, 170, WHT, t, P + 0.55, -0.06)
        popt(c, "NO", 810, 1640, 170, RED, t, P + 0.70, 0.06)
        if t > P + 0.9:
            text(c, "IN THIS TOWN #15", W / 2, 1800, 60, WHT, alpha=min(1, (t - P - 0.9) / 0.2))
    elif not (T["HUSS"] <= t < T["still"] - 0.05) and not nocap:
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
