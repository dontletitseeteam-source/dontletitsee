"""In This Town #16 "Seconds": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~2.5 s.
guest.py = THE FIFTH PLATE, plates are drawn in code and pies cut from one picture (the count is always right, one slice is cut out in code),
people.py = the kid / Mom, engine25.py = camera, grain, captions. Things nearer than the head of the table (the table, candles, chandelier) are put back
over the creature from a depth map, so it really sits at the far end."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from people import Face
from tree import affine, paste, prem
from guest import Guest

C, A = {}, {}
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get("IMGDIR", os.path.join(HERE, "img"))
MSK = os.environ.get("MASKDIR", os.path.join(HERE, "masks"))
FPS_ = 30
DAY = (1.02, 1.02, 1.04)
NIGHTG = (0.70, 0.54, 0.48)   # BGR: blue night
FRIDGEG = (1.0, 0.86, 0.74)   # cold fridge light (BGR gains)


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
    return need("thing", lambda: Guest(IMG))


def cam(cx, cy, zz, t, a=1.0, seed=0.0, dx=0.0, dy=0.0):
    s = seed
    hx, hy = a * (6 * math.sin(t * 1.7 + s) + 3 * math.sin(t * 3.9 + s * 2)), a * (5 * math.cos(t * 1.3 + s) + 3 * math.sin(t * 3.1 + s))
    cx, cy = clampc(cx, cy, zz * 0.985)
    return matrix(cx, cy, zz, a * 0.35 * math.sin(t * 1.1 + s), hx + dx, hy + dy)


def at(M, x, y):
    return M[0, 0] * x * SW + M[0, 1] * y * SH + M[0, 2], M[1, 0] * x * SW + M[1, 1] * y * SH + M[1, 2], math.hypot(M[0, 0], M[0, 1])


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


def breathe(t):
    return 0.5 + 0.5 * math.sin(t * 2.6)


def warm(f):
    return sat(f, *C["SP"]["warm"])


def morning(f):
    return sat(f, *C["SP"]["morn"])


def night(f, k=1.0):
    """night grade that keeps lit things (candles, windows): dark blue, bright things stay warm"""
    lum = f.mean(2, keepdims=True)
    lit = np.clip((lum - 185) / 50, 0, 1)
    dk = f * np.array((0.80, 0.55, 0.42), np.float32) * 0.55
    out = dk * (1 - lit) + f * np.array((0.70, 0.85, 1.0), np.float32) * lit
    return f * (1 - k) + out * k


def kid(f, X, Y, s, t, ang=0.0, grade=(1, 1, 1), talk=True, **k):
    m = float(C["mouth"][min(len(C["mouth"]) - 1, int(t * FPS_))]) if talk else 0.0
    k.setdefault("mouth", m), k.setdefault("lid", blinkt(t))
    return who("K_talk").draw(f, X + 5 * math.sin(t * 1.9), Y + 4 * math.sin(t * 2.3) - 9 * m, s, ang + 0.016 * math.sin(t * 1.6) + 0.02 * m * math.sin(t * 5), np.array(grade, np.float32), **k)


# ---------------- cut-outs ----------------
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
        return paste(f, self.q, affine(-s if flip else s, s * sy, lean, self.fx if px is None else px, self.h - 4 if py is None else py, x, y), alpha, np.array(grade, np.float32))


def cut(n):
    return need("c_" + n, lambda: Cut(n))


def people(f, M, key, grade=DAY, t=0.0, out=None):
    for i, (n, (gx, gy, ht)) in enumerate(C["SP"][key].items()):
        x, y, zz = at(M, gx, gy)
        h = ht * SH * zz
        f = shadow(f, x, y, 0.20 * h, 0.025 * h, 0.4)
        f = cut(n).draw(f, x, y, h, 0.004 * math.sin(t * 2 + len(n)), grade)
        if out is not None:
            out[n] = (x, y - h - 50)
    return f


# ---------------- the table: depth occlusion, plates, the pie ----------------
def front_mask(n, d0):
    """things in picture n nearer than depth d0 (0..1, white = near), in picture space"""
    def mk():
        d = cv2.imread(os.path.join(MSK, n + "_d.png"), 0)
        d = cv2.resize(d, (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        ramp = np.clip((np.arange(SH, dtype=np.float32)[:, None] / SH - C["SP"]["occ_y"]) / 0.02, 0, 1)   # the chandeliers stay behind it
        return np.clip((d - d0) / 0.035, 0, 1) * ramp
    return need(f"fm_{n}{d0}", mk)


def occlude(f, base, M, n="DIN"):
    """put back everything nearer than the head of the table over what was drawn on base"""
    m = warp(front_mask(n, C["SP"]["d_head"]), M, cv2.BORDER_CONSTANT)[..., None]
    return f * (1 - m) + base * m


def plate_rgba(r):
    """a white dinner plate with a gold rim, seen from straight above, radius r (screen px), premultiplied rgba"""
    def mk():
        R = int(r * 1.12) + 4
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2 * R, 2 * R)
        c = cairo.Context(s)
        sh = cairo.RadialGradient(R + r * 0.06, R + r * 0.08, r * 0.8, R + r * 0.06, R + r * 0.08, r * 1.10)
        sh.add_color_stop_rgba(0, 0, 0, 0, 0.45), sh.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.arc(R + r * 0.06, R + r * 0.08, r * 1.10, 0, 2 * math.pi), c.set_source(sh), c.fill()
        g = cairo.RadialGradient(R - r * 0.3, R - r * 0.35, r * 0.1, R, R, r)
        g.add_color_stop_rgba(0, 1, 1, 1, 1), g.add_color_stop_rgba(0.8, 0.93, 0.93, 0.95, 1), g.add_color_stop_rgba(1, 0.80, 0.80, 0.84, 1)
        c.arc(R, R, r, 0, 2 * math.pi), c.set_source(g), c.fill()
        c.arc(R, R, r * 0.93, 0, 2 * math.pi), c.set_source_rgba(0.80, 0.62, 0.22, 0.95), c.set_line_width(max(2, r * 0.025)), c.stroke()
        w = cairo.RadialGradient(R + r * 0.1, R + r * 0.12, r * 0.3, R, R, r * 0.64)
        w.add_color_stop_rgba(0, 0.97, 0.97, 0.98, 1), w.add_color_stop_rgba(1, 0.86, 0.86, 0.90, 1)
        c.arc(R, R, r * 0.64, 0, 2 * math.pi), c.set_source(w), c.fill()
        c.arc(R, R, r * 0.64, 0, 2 * math.pi), c.set_source_rgba(0.6, 0.6, 0.66, 0.4), c.set_line_width(max(1.5, r * 0.012)), c.stroke()
        s.flush()
        a = np.frombuffer(s.get_data(), np.uint8).reshape(2 * R, s.get_stride() // 4, 4)[:, :2 * R].astype(np.float32)
        return a  # cairo gives premultiplied BGRA already
    return need(f"plate{int(r)}", mk)


def put(f, q, x, y, s=1.0, ang=0.0, gain=None):
    h, w = q.shape[:2]
    return paste(f, q, affine(s, s, ang, w / 2, h / 2, x, y), 1.0, None if gain is None else np.array(gain, np.float32))


class Pie:
    """the pie cut from its plain backdrop; one slice (a wedge) can be lifted out, leaving the plate showing"""
    def __init__(self):
        im = imread(IMG, "PIE").astype(np.float32)
        m = cv2.imread(os.path.join(MSK, "PIE.png"), 0).astype(np.float32) / 255
        P = C["SP"]["pie"]  # cx, cy, r of the pie crust (in its own pixels), wedge start angle
        cx, cy, r = P[0], P[1], P[2]
        x0, y0, x1, y1 = int(cx - r * 1.5), int(cy - r * 1.5), int(cx + r * 1.5), int(cy + r * 1.5)
        x0, y0 = max(0, x0), max(0, y0)
        self.im, self.m = im[y0:y1, x0:x1], m[y0:y1, x0:x1]
        self.cx, self.cy, self.r = cx - x0, cy - y0, r
        a0 = P[3]
        h, w = self.m.shape
        Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
        ang = (np.arctan2(Y - self.cy, X - self.cx) - a0) % (2 * math.pi)
        rad = np.hypot(X - self.cx, Y - self.cy)
        wedge = ((ang < math.pi / 4) & (rad < r * 1.02)).astype(np.float32)
        self.wedge = cv2.GaussianBlur(wedge, (0, 0), 1.0)
        self.a0 = a0
        # the plate under the slice: sampled plate white, with crumbs and a dark cut edge
        plate = np.zeros_like(self.im) + np.array(P[4], np.float32)
        rng = np.random.default_rng(16)
        crumbs = (rng.random((h, w)) > 0.992).astype(np.float32)
        crumbs = cv2.GaussianBlur(cv2.dilate(crumbs, np.ones((3, 3), np.uint8)), (0, 0), 1.0)[..., None]
        plate = plate * (1 - 0.5 * crumbs) + np.array((60, 120, 170), np.float32) * 0.5 * crumbs
        edge = np.clip(1 - np.abs(cv2.GaussianBlur(wedge, (0, 0), 3.0) - 0.5) * 4, 0, 1)[..., None] * (rad < r)[..., None]
        self.gone = self.im * (1 - self.wedge[..., None]) + plate * self.wedge[..., None]
        self.gone = self.gone * (1 - 0.35 * edge)
        self.q_full = prem(np.dstack([self.im, self.m * 255]))
        self.q_gone = prem(np.dstack([self.gone, self.m * 255]))
        self.q_slice = prem(np.dstack([self.im, self.wedge * self.m * 255]))

    def draw(self, f, x, y, rr, ang=0.0, gone=False, lift=0.0, grade=None, sy=1.0):
        """pie centre on screen (x, y), crust radius rr on screen; lift moves the slice away (0..1+)"""
        s = rr / self.r
        g = None if grade is None else np.array(grade, np.float32)
        if gone or lift > 0:
            f = paste(f, self.q_gone, affine(s, s * sy, ang, self.cx, self.cy, x, y), 1.0, g)
        else:
            f = paste(f, self.q_full, affine(s, s * sy, ang, self.cx, self.cy, x, y), 1.0, g)
        if lift > 0 and not gone:
            a = self.a0 + math.pi / 8 + ang
            d = lift * rr * 1.6
            f = shadow(f, x + math.cos(a) * d + 12, y + math.sin(a) * d * sy + 18, rr * 0.35, rr * 0.25 * sy, 0.35 * min(1, lift * 3))
            f = paste(f, self.q_slice, affine(s * (1 + 0.12 * min(1, lift * 2)), s * sy * (1 + 0.12 * min(1, lift * 2)), ang + 0.3 * lift, self.cx, self.cy,
                                              x + math.cos(a) * d, y + math.sin(a) * d * sy - 30 * min(1, lift * 2)), 1.0, g)
        return f


def pie():
    return need("pie", Pie)


def table_top(t, cam_, grade=None, plates=5, pie_at=None, pie_gone=False, out=None, appear=None, sixth=1.0):
    """the table from straight above with our plates (count exact). appear = per-plate scale 0..1"""
    P = C["SP"]
    M = cam(*cam_, t, 0.4, 3.0)
    f = warp(pic("TOP"), M)
    pts = P["plates"][:plates]
    for j, (gx, gy) in enumerate(pts):
        k = 1.0 if appear is None else appear[j]
        if k <= 0:
            continue
        x, y, z = at(M, gx, gy)
        if j == 5 and sixth < 1:
            x, y = x + (1 - sixth) * 0, y - (1 - ease(sixth)) * 700
        r = P["plate_r"] * SW * z
        f = put(f, plate_rgba(r), x, y, (0.6 + 0.4 * back(k)) if k < 1 else 1.0)
        if out is not None:
            out[j] = (x, y, r)
        if pie_at == j:
            f = pie().draw(f, x, y, r * 0.78, P["pie_ang"], gone=pie_gone)
    if grade == "night":
        f = night(f)
    elif grade == "dim":
        f = sat(f, 1.0, 1.0) * np.array((0.86, 0.72, 0.66), np.float32)
    elif grade == "fridge":
        f = f * np.array(FRIDGEG, np.float32) * 0.72
    elif grade == "morn":
        f = morning(f)
    else:
        f = warm(f)
    return f, M


def hand(f, x, y, ang, s, hold=None, flip=False, grade=None):
    """one white glove (wrist at x, y, fingers pointing along ang) holding a fork or a knife"""
    g = thing()
    L = np.zeros((H, W, 4), np.float32)
    G = None if grade is None else np.array(grade, np.float32)
    if hold:
        g.sprite(L, hold, g.J[hold]["grip"], x - math.sin(ang) * 230 * s * 0.62, y + math.cos(ang) * 230 * s * 0.62, s * 0.78, s * 0.78, ang + (0.5 if flip else -0.5), G)
    g.sprite(L, "glove", g.J["glove"]["wrist"], x, y, s * 0.62 * (-1 if flip else 1), s * 0.62, ang, G)
    a = L[..., 3:] / 255
    return f * (1 - a) + L[..., :3]


def seated(f, M, t, gx, gy, ht, grade=None, out=None, arms="table", **k):
    """the creature sitting at the head of the table: hips at picture point (gx, gy), ht = standing height in picture heights"""
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    g = thing()
    s = h / g.Htot
    o = {} if out is None else out
    if arms == "table":   # elbows on the table (hidden by it), fists up holding the fork and the knife upright
        k.setdefault("armL", (x - 290 * s, y + 60 * s, x - 215 * s, y - 250 * s, "fork", 1.45, -1.45))
        k.setdefault("armR", (x + 290 * s, y + 60 * s, x + 215 * s, y - 250 * s, "knife", -1.45, 1.45))
    f = g.draw(f, x, y, h, sit=True, grade=grade, out=o, t=t, **k)
    return f, o


# ================ the shots ================
def s_hook(t):
    P = C["SP"]
    cx, cy, z = P["hook"]
    z += 0.04 * ease(t / 3.0)
    K = C["LEFT"]
    u = ease((t - K) / 0.14) if t >= K else 0.0
    if u:
        c2 = P["hook2"]
        z, cx, cy = z + (c2[2] - z) * u + 0.06 * (t - K), cx + (c2[0] - cx) * u, cy + (c2[1] - cy) * u
    M = cam(cx, cy, z, t, 0.6, 0.0)
    base = warp(pic("DIN"), M)
    lid = 0.22 * pulse(t, [C["EYE0"]], 0.10, 0.45, 0.30)
    f, o = seated(base.copy(), M, t, *P["c_head"], lid=lid, look_at=1.0, breath=breathe(t), lean=0.01 * math.sin(t * 1.3))
    f = occlude(f, base, M)
    f = sat(f, *C["SP"]["hookg"])   # brighter, more colourful than warm(): frame 1 must pass hookcheck (V >= 130, S >= 100)
    if t < K + 0.10:
        k_ = P["kid"]
        f = kid(f, k_[0] - 1000 * ease((t - K + 0.02) / 0.12), k_[1], k_[2], t, wide=0.4)
    return f


def s_stakes(t):
    """after midnight, they're somebody else's: close on it; its glove pulls the pie to its place"""
    P = C["SP"]
    v = t - C["T"]["stakes"]
    cx, cy, z = P["stakecam"]
    M = cam(cx, cy - 0.01 * v, z + 0.05 * v, t, 0.5, 1.0)
    base = warp(pic("DIN"), M)
    k = ease((t - C["PULL"]) / 0.6)
    gx, gy, ht = P["c_head"]
    x, y, zz = at(M, gx, gy)
    s = ht * SH * zz / thing().Htot
    px = x + (360 - 300 * k) * s
    py = y - 10 * s
    py = y + 40 * s
    f, o = seated(base.copy(), M, t, gx, gy, ht, lid=0.16 * k + 0.10 * pulse(t, [C["PULL"] + 0.3], 0.1, 0.3, 0.3), look_at=1.0, breath=breathe(t),
                  armR=(x + 330 * s, y + 80 * s, px + 150 * s, py - 30 * s, None, -1.9))
    f = occlude(f, base, M)
    q = plate_rgba(170 * s)
    f = put(f, cv2.resize(q, (q.shape[1], max(2, int(q.shape[0] * 0.42))), interpolation=cv2.INTER_AREA), px, py + 6 * s)
    f = pie().draw(f, px, py, 130 * s, P["pie_ang"], sy=0.42, grade=(0.95, 0.97, 1.0))
    f = hand(f, px + 150 * s, py - 20 * s, -1.9, s * 0.8, None, False)
    return warm(f)


def s_four(t):
    """there's four of us"""
    P = C["SP"]
    v = t - C["T"]["five"]
    f = need("dinsoft", lambda: warm(warp(soft("DIN", 12), matrix(0.5, 0.62, 1.25)))).copy()
    M = matrix(0.5, 0.62, 1.25 + 0.04 * v)
    f = warp(soft("DIN", 12), M)
    o = {}
    f = people(f, M, "fam", t=t, out=o)
    C["_fam"] = [o[n] for n in P["fam"]]
    return warm(f)


def s_plates(t):
    """but Mom always sets five plates: the table from above, five plates laid one by one; the fifth at the head"""
    P = C["SP"]
    v = t - C["BUT"]
    ap = [ease((t - p + 0.02) / 0.12) for p in C["PL"]]
    cam_ = list(P["topcam"])
    cam_[2] += 0.04 * v + punch(t, C["FIVE"], 0.05)
    o = {}
    f, M = table_top(t, cam_, None, 5, appear=ap, out=o)
    C["_plates"] = o
    return f


def s_nobody(t):
    """nobody sits at the fifth one: from above, push in on the empty fifth plate at the head of the table, the rest goes dark"""
    P = C["SP"]
    v = t - C["T"]["nobody"]
    a, b = P["topcam"], P["chaircam"]
    k = ease(v / 1.2)
    cam_ = [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]
    o = {}
    f, M = table_top(t, cam_, None, 5, out=o)
    x, y, r = o[4]
    g = np.exp(-(((xx - x) / (r * 2.4)) ** 2 + ((yy - y) / (r * 2.4)) ** 2))[..., None]
    return f * (0.35 + 0.65 * g + 0.0 * (1 - k))


def s_forit(t):
    """whatever's left is for it: the pie goes in the fridge with Mom's note"""
    P = C["SP"]
    v = t - C["T"]["forit"]
    cx, cy, z = P["fridgecam"]
    f = warp(pic("FRIDGE"), cam(cx, cy, z + 0.06 * v, t, 0.4, 4.0))
    return sat(f, 1.12, 0.98)


def clock(f, t, txt, glow=1.0):
    def fn(c):
        c.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(330)
        e = c.text_extents(txt)
        x, y = W / 2 - e[4] / 2 - e[0], 1000
        for lw, a in ((60, 0.10), (34, 0.18), (16, 0.35)):
            c.move_to(x, y), c.text_path(txt), c.set_source_rgba(0.2, 1.0, 0.45, a * glow), c.set_line_width(lw), c.set_line_join(cairo.LINE_JOIN_ROUND), c.stroke()
        c.move_to(x, y), c.text_path(txt), c.set_source_rgba(0.75, 1.0, 0.8, glow), c.fill()
        c.set_font_size(70)
        c.move_to(W / 2 + e[4] / 2 - 120, y + 90), c.show_text("AM")
    return draw(f, fn)


def s_night(t):
    """last night, one minute after midnight: the oven clock 12:00 -> 12:01; I got hungry: the fridge open"""
    P = C["SP"]
    v = t - C["T"]["night"]
    if t < C["HUNG"]:
        f = need("kitdk", lambda: cv2.GaussianBlur(warp(pic("KIT"), matrix(*P["clockcam"])), (0, 0), 16) * 0.45).copy()
        f = warp(f, matrix(0.5 * SW / SW, 0.5, 1.0 + 0.04 * v)) if False else f
        return clock(f, t, "12:01" if t >= C["CLK"] else "12:00", 1.0 - 0.3 * (0.5 + 0.5 * math.sin(t * 50)) * pulse(t, [C["CLK"]], 0.02, 0.1, 0.1))
    cx, cy, z = P["kitcam"]
    f = warp(pic("KIT"), cam(cx, cy, z + 0.05 * (t - C["HUNG"]), t, 0.5, 5.0))
    return sat(f, 1.08, 0.98)


def s_slice(t):
    """just one slice of pie: top-down in the fridge light, one slice lifted out; then the kid eating it"""
    P = C["SP"]
    v = t - C["T"]["slice"]
    if v > P["eat_at"]:
        return s_eat(t)
    f = need("topdk", lambda: warp(pic("TOP"), matrix(*P["piecam"])) * np.array(FRIDGEG, np.float32) * 0.5).copy()
    r = P["pie_big"]
    f = put(f, plate_rgba(r), 540, 880)
    k = ease((t - C["SLICE"]) / 0.5)
    f = pie().draw(f, 540, 880, r * 0.78, P["pie_ang"], lift=k)
    g = np.exp(-((xx - 540) / 700) ** 2 - ((yy - 700) / 900) ** 2)[..., None]
    return f * (0.55 + 0.6 * g) * np.array(FRIDGEG, np.float32)


def s_eat(t):
    P = C["SP"]
    v = t - C["T"]["slice"]
    cx, cy, z = P["eatcam"]
    f = warp(pic("K_fr"), cam(cx, cy, z + 0.06 * v, t, 0.5, 6.0))
    return sat(f, 1.05, 1.0)


def s_snore(t):
    """slow huss x3: the kid freezes in the fridge light; on the third, the dark dining room: the lid glints at the far end"""
    P = C["SP"]
    v = t - C["T"]["H1"]
    B = C["B1"]
    if t < B[2] - 0.04:
        cx, cy, z = P["eatcam"]
        fl = 1 - 0.25 * pulse(t, B[:2], 0.03, 0.1, 0.2)
        f = warp(pic("K_fr"), cam(cx, cy, z + 0.12 + 0.03 * v, t, 0.2, 6.0))
        return sat(f, 0.9, 1.05) * fl
    return s_dark(t, P["darkcam"], lid=0.0, glint=1.0)


def s_dark(t, cam_, lid=0.0, glint=0.0, look_at=1.0, **k):
    P = C["SP"]
    M = cam(*cam_, t, 0.3, 7.0)
    base = need("dinn", lambda: night(pic("DIN")))
    b = warp(base, M)
    f, o = seated(b.copy(), M, t, *P["c_head"], lid=lid, look_at=look_at, grade=NIGHTG, breath=breathe(t), **k)
    f = occlude(f, b, M)
    if glint and o.get("top"):
        x, y = o["top"][0] + 40 * o["s"], o["top"][1] + 120 * o["s"]
        g = np.exp(-(((xx - x) / 14) ** 2 + ((yy - y) / 14) ** 2))[..., None] * glint * (0.6 + 0.4 * math.sin(t * 9))
        f = f + g * 255
    return f


def s_fork(t):
    """then I heard a fork, tapping on a plate: close, in the dark, a gloved hand taps a fork on the plate's rim"""
    P = C["SP"]
    v = t - C["T"]["fork"]
    f = need("dinndk", lambda: cv2.GaussianBlur(warp(night(pic("DIN")), matrix(0.5, 0.45, 2.0)), (0, 0), 14)).copy()
    r = 400
    px, py = 540, 1300
    q = plate_rgba(r)
    sq = cv2.resize(q, (q.shape[1], int(q.shape[0] * 0.40)), interpolation=cv2.INTER_AREA)
    f = put(f, sq, px, py)
    f = pie().draw(f, px + 20, py - 6, r * 0.62, P["pie_ang"], sy=0.40, gone=True, grade=(0.62, 0.62, 0.78))
    tp = pulse(t, C["TAPS"], 0.05, 0.02, 0.12)
    ang = 0.55 - 0.10 * tp
    hx, hy = 820 - 30 * tp, 800 + 90 * tp
    f = hand(f, hx, hy, ang, 1.7, "fork", True, (0.86, 0.74, 0.70))
    return f * (0.85 + 0.15 * math.sin(t * 3))


def s_sitting(t):
    """somebody was sitting at the fifth one: the dark dining room, slow push in"""
    P = C["SP"]
    v = t - C["T"]["sitting"]
    c = P["sitcam"]
    return s_dark(t, (c[0], c[1], c[2] + 0.12 * v), lid=0.0, glint=0.6)


def s_taller(t):
    """it was taller than the fridge: it stands by the open fridge, tilt up from the fridge top to its lid"""
    P = C["SP"]
    v = t - C["T"]["taller"]
    k = ease(v / 1.0)
    cx, cy, z = P["tallcam"]
    M = cam(cx, cy - P["tilt"] * k, z, t, 0.4, 5.0)
    f = warp(need("kitn", lambda: pic("KIT") * 0.85), M)
    gx, gy, ht = P["c_tall"]
    x, y, zz = at(M, gx, gy)
    h = ht * SH * zz
    g = thing()
    s = h / g.Htot
    hipy = y - g.Lg * s
    o = {}
    f = g.draw(f, x, y, h, grade=(0.78, 0.84, 0.98), breath=breathe(t), lean=-0.02, out=o, t=t,
               armL=(x - 300 * s, hipy - 450 * s, x - 330 * s, hipy - 80 * s, "fork", 0.0), armR=(x + 300 * s, hipy - 450 * s, x + 340 * s, hipy - 60 * s, "knife", 0.0))
    fx, fy, _ = at(M, *P["fridgetop"])
    C["_ftop"] = (fx, fy)
    C["_ttop"] = o.get("top")
    return f


def s_short(t):
    """and its pie was one slice short: its plate at the head of the table, the pie with the gap"""
    P = C["SP"]
    v = t - C["T"]["short"]
    cam_ = list(P["shortcam"])
    cam_[2] += 0.06 * v + punch(t, C["SHORT"], 0.06)
    o = {}
    f, M = table_top(t, cam_, "dim", 5, pie_at=4, pie_gone=True, out=o)
    x, y, r = o[4]
    C["_gap"] = (x, y, r)
    s = r / 140
    f = hand(f, x - r * 1.30, y - r * 0.6, 0.35, s * 0.55, "fork", True, (0.80, 0.70, 0.66))
    f = hand(f, x + r * 1.30, y - r * 0.6, -0.35, s * 0.55, "knife", False, (0.80, 0.70, 0.66))
    g = np.exp(-(((xx - x) / (r * 2.6)) ** 2 + ((yy - y) / (r * 2.6)) ** 2))[..., None]
    return f * (0.45 + 0.75 * g)


def s_dont(t):
    P = C["SP"]
    v = t - C["T"]["dont"]
    f = need("dinblur", lambda: cv2.GaussianBlur(night(pic("DIN")), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.1, t, 0.5, 3.0))
    X, Y, s = P["momface"]
    return who("M_smile").draw(f, X + 2.0 * math.sin(t * 41), Y, s * (1.04 + 0.04 * v), 0.01 * math.sin(t * 1.8), np.array((0.86, 0.70, 0.62), np.float32),
                               mouth=0.2, rest=0.2, lid=blinkt(t, 1.4), wide=0.8)


def s_eyes(t):
    """I said, it doesn't even have eyes: the kid, smug, in the fridge light"""
    P = C["SP"]
    v = t - C["T"]["eyes"]
    f = need("kitsoft", lambda: cv2.GaussianBlur(pic("KIT"), (0, 0), 14) * 0.8)
    f = warp(f, cam(0.5, 0.5, 1.2, t, 0.4, 2.0))
    k_ = P["kidface"]
    return kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t, grade=(1.0, 0.94, 0.88), wide=0.2 + 0.8 * pulse(t, [C["NOEYE"] + 0.25], 0.1, 1.0, 0.2))


def s_lid(t):
    """then it lifted its lid: close on its head, a glove lifts the dome; every eye on the platter rolls to look at us"""
    P = C["SP"]
    v = t - C["T"]["lid"]
    k = ease((t - C["LIFT"]) / 1.0)
    la = ease((t - C["LOOK"]) / 0.12)
    c = P["lidcam"]
    M = cam(c[0], c[1], c[2] + 0.10 * v, t, 0.3, 8.0)
    base = need("dinn", lambda: night(pic("DIN")))
    b = warp(base, M)
    gx, gy, ht = P["c_head"]
    x, y, zz = at(M, gx, gy)
    g = thing()
    s = ht * SH * zz / g.Htot
    o = {}
    _, o0 = seated(np.zeros((8, 8, 3), np.float32), M, t, gx, gy, ht, out={}, lid=0.0, dome=False, body=False, eyes=False) if False else (None, None)
    f, o = seated(b.copy(), M, t, gx, gy, ht, lid=k, look_at=la, grade=(0.84, 0.72, 0.68), breath=breathe(t), out=o,
                  armR=(x + 360 * s, y - 1000 * s, x + 250 * s - 200 * s * k, y - 1180 * s - 240 * s * k, None, 3.1))
    f = occlude(f, b, M)
    return f


def s_attack(t):
    """fast huss x6: three flashes of the platter face-on, full of eyes, a mouth opening wider; closer each time"""
    H_ = C["HUSS"]
    if t >= C["BLACK"]:
        return np.zeros((H, W, 3), np.float32) + 4.0
    i = 0 if t < H_[2] - 0.01 else 1 if t < H_[4] - 0.01 else 2
    v = t - H_[2 * i]
    bri = 0.35 + 0.85 * math.exp(-max(0, v) / 0.25)
    fl = 0.5 + 0.5 * math.sin(t * 38)
    f = need("dinndk2", lambda: cv2.GaussianBlur(warp(night(pic("DIN")), matrix(0.5, 0.40, 1.6)), (0, 0), 10) * 0.6).copy()
    sx, sy = shake(t, 12)
    rx = (330, 470, 640)[i] * (1 + 0.20 * v)
    L = np.zeros((H, W, 4), np.float32)
    thing().plate(L, 540 + sx, 900 + sy, rx, rx * (0.62, 0.72, 0.80)[i], 1.0, (0.0, 0.0), (0.45, 0.8, 1.1)[i] + 0.1 * fl, t, True, 0.4 + 0.5 * fl, wide=1.25)
    a = L[..., 3:] / 255
    f = f * (1 - a) + L[..., :3]
    f = sat(f, 1.1, 0.95)
    return np.clip(f * bri, 0, 255) + 50 * math.exp(-max(0, v) / 0.05)


def s_didnt(t):
    """it didn't eat me: the kid, alive, shaking, in the dark"""
    P = C["SP"]
    v = t - C["T"]["didnt"]
    f = need("dinblur", lambda: cv2.GaussianBlur(night(pic("DIN")), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.15, t, 0.5, 3.0))
    k_ = P["kidface"]
    sh = 2.5 * math.sin(t * 43)
    return kid(f, k_[0] + sh, k_[1], k_[2] * (1.0 + 0.03 * v), t, grade=(0.92, 0.76, 0.70), wide=0.9)


def s_place(t):
    """it set a place for me: from above at night, its glove slides a sixth plate in next to its own"""
    P = C["SP"]
    k = ease((t - C["SETP"] + 0.5) / 0.6)
    o = {}
    f, M = table_top(t, P["placecam"], "dim", 6, pie_at=4, pie_gone=True, out=o, sixth=k)
    if 5 in o:
        x, y, r = o[5]
        f = hand(f, x + r * 0.2, y - r * 1.05, 0.0, r / 230, None, False, (0.80, 0.70, 0.66))
    return f


def s_six(t):
    """now Mom sets six plates"""
    P = C["SP"]
    v = t - C["T"]["six"]
    ap = [ease((t - p + 0.02) / 0.10) for p in C["SIX"]]
    cam_ = list(P["topcam"])
    cam_[2] += 0.03 * v
    o = {}
    f, M = table_top(t, cam_, "morn", 6, appear=ap, out=o)
    C["_plates"] = o
    return f


def s_mine(t):
    """one for it, and one for me: morning, it sits at the head of the table, the kid beside it, its glove on his shoulder"""
    P = C["SP"]
    v = t - C["T"]["mine"]
    c = P["minecam"]
    M = cam(c[0], c[1], c[2] + 0.04 * v, t, 0.4, 9.0)
    base = warp(pic("DIN"), M)
    f = base.copy()
    gx, gy, ht = P["c_head"]
    x, y, zz = at(M, gx, gy)
    g = thing()
    s = ht * SH * zz / g.Htot
    kx, ky, kh = P["kidbeside"]
    X, Y, z2 = at(M, kx, ky)
    kh_ = kh * SH * z2
    f = shadow(f, X, Y, 0.2 * kh_, 0.03 * kh_, 0.35)
    f = cut("K_full").draw(f, X, Y, kh_, 0.0, (0.86, 0.90, 1.02))
    o = {}
    f, o = seated(f, M, t, gx, gy, ht, lid=0.0, breath=breathe(t), out=o,
                  armR=(x + 420 * s, y - 900 * s, X + 25 * s, Y - kh_ * 0.70, None, -0.25))
    f = occlude(f, base, M)
    C["_it"] = o.get("top")
    C["_me"] = (X, Y - kh_ - 30)
    return morning(f)


def s_mom2(t):
    """who's hungry? - Mom, big smile"""
    P = C["SP"]
    v = t - C["T"]["M"]
    f = need("dinsoft5", lambda: morning(warp(soft("DIN", 10), matrix(0.5, 0.75, 1.5)))).copy()
    X, Y, s = P["momface"]
    m = float(C["mmouth"][min(len(C["mmouth"]) - 1, int(t * FPS_))])
    return who("M_smile").draw(f, X, Y, s * (1.10 + 0.05 * v), 0.012 * math.sin(t * 1.8), np.array(DAY, np.float32), mouth=max(0.55, m * 1.1), rest=0.5, lid=0.0, wide=0.6)


def s_end(t):
    P = C["SP"]
    v = t - C["EC"]
    c = P["endcam"]
    M = cam(c[0], c[1], c[2] + 0.02 * v, t, 0.3, 1.0)
    base = warp(pic("DIN"), M)
    gx, gy, ht = P["c_head"]
    lid = 0.30 + 0.05 * math.sin(t * 2)
    f, o = seated(base.copy(), M, t, gx, gy, ht, lid=lid, look_at=1.0, breath=breathe(t))
    f = occlude(f, base, M)
    return warm(f) * 0.62


def shot(t):
    T = C["T"]
    if t >= C["EC"]:
        return s_end(t)
    for k, fn in (("M", s_mom2), ("mine", s_mine), ("six", s_six), ("place", s_place), ("didnt", s_didnt), ("HUSS", s_attack), ("lid", s_lid),
                  ("eyes", s_eyes), ("dont", s_dont), ("short", s_short), ("taller", s_taller), ("sitting", s_sitting), ("fork", s_fork), ("H1", s_snore),
                  ("slice", s_slice), ("night", s_night), ("forit", s_forit), ("nobody", s_nobody)):
        if t >= T[k] - 0.06:
            return fn(t)
    if t >= C["BUT"] - 0.04:
        return s_plates(t)
    if t >= T["five"] - 0.06:
        return s_four(t)
    if t >= T["stakes"] - 0.06:
        return s_stakes(t)
    return s_hook(t)


# ---------------- words on screen ----------------
HOT = {"never", "leftovers", "midnight", "somebody", "four", "five", "fifth", "nobody", "it", "hungry", "slice", "fork", "sitting", "taller", "short",
       "see", "eyes", "lid", "eat", "place", "six", "me", "M"}
REDK = {"stakes", "sitting", "short", "lid", "place", "mine", "M"}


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
                txt = "“" + txt.replace(".", "").replace("!", "").replace("?", "") + "?”"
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


def note(c, x, y, txt, rot, a):
    """Mom's yellow sticky note in her handwriting"""
    c.save(), c.translate(x, y), c.rotate(rot), c.scale(a * 1.3, a * 1.3)
    c.rectangle(-150 + 8, -110 + 10, 300, 220), c.set_source_rgba(0, 0, 0, 0.35), c.fill()
    c.rectangle(-150, -110, 300, 220), c.set_source_rgb(1.0, 0.90, 0.35), c.fill()
    c.rectangle(-150, -110, 300, 40), c.set_source_rgba(0.9, 0.78, 0.2, 0.8), c.fill()
    c.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(118)
    e = c.text_extents(txt)
    c.move_to(-e[4] / 2 - e[0], 60), c.set_source_rgb(0.75, 0.08, 0.08), c.show_text(txt)
    c.restore()


def words(c, t):
    T = C["T"]
    P = C["SP"]
    nocap = False
    if t < T["stakes"] - 0.06:
        text(c, "IN THIS TOWN #16", W / 2, 150, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, max(0, (T["stakes"] - 0.06 - t) / 0.15)))
    if T["five"] - 0.06 <= t < C["BUT"] - 0.04 and "_fam" in C:
        for j, (x, y) in enumerate(C["_fam"]):
            popt(c, str(j + 1), x, max(240, y), 120, WHT, t, C["FAM"][j])
    if C["BUT"] - 0.04 <= t < T["nobody"] - 0.06 and "_plates" in C:
        for j in range(5):
            if j in C["_plates"]:
                x, y, r = C["_plates"][j]
                popt(c, str(j + 1), x, y, 120 if j < 4 else 170, RED if j == 4 else WHT, t, C["PL"][j] + 0.05)
        if t >= C["FIVE"] and 4 in C["_plates"]:
            x, y, r = C["_plates"][4]
            ring(c, x, y, r * 1.25, 1.0, (t - C["FIVE"]) / 0.25)
    if T["forit"] - 0.06 <= t < T["night"] - 0.06 and t >= C["FORIT"]:
        x, y = P["notexy"]
        note(c, x, y, "FOR IT", -0.08, min(1, 0.5 + (t - C["FORIT"]) / 0.12))
    for k, ht in enumerate(C["B1"]):
        a = t - ht
        if 0 <= a < 0.7 and T["H1"] - 0.06 <= t < T["fork"] - 0.06:
            px, py = ((210, 330), (870, 400), (290, 1240))[k]
            text(c, "HUSS", px, py, (130, 150, 185)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    if T["fork"] - 0.06 <= t < T["sitting"] - 0.06:
        for j, tp in enumerate(C["TAPS"]):
            a = t - tp
            if 0 <= a < 0.5:
                text(c, "TINK", (300, 780, 330, 760, 540)[j], (520, 460, 700, 680, 420)[j], 110, WHT, scale=0.5 + 0.6 * min(1, a / 0.05), alpha=min(1, (0.5 - a) / 0.2), rot=(-0.1, 0.1, -0.06, 0.08, 0)[j])
    if T["taller"] - 0.06 <= t < T["short"] - 0.06 and C.get("_ftop"):
        fx, fy = C["_ftop"]
        if 0 < fy < H:
            c.set_source_rgba(1, 0.2, 0.2, 0.95), c.set_line_width(9), c.set_dash([30, 18])
            c.move_to(fx - 240, fy), c.line_to(fx + 240, fy), c.stroke(), c.set_dash([])
            text(c, "FRIDGE", fx - 120, fy - 50, 70, RED)
        if t >= C["TALL"] and C.get("_ttop"):
            x, y = C["_ttop"]
            if 0 < y < H:
                c.set_source_rgba(1, 0.85, 0.1, 0.95), c.set_line_width(9), c.set_dash([30, 18])
                c.move_to(x - 240, y), c.line_to(x + 240, y), c.stroke(), c.set_dash([])
                text(c, "IT", x + 300, y, 90, YEL)
    if T["short"] - 0.06 <= t < T["dont"] - 0.06 and t >= C["SHORT"] and C.get("_gap"):
        x, y, r = C["_gap"]
        ring(c, x, y, r * 1.15, 1.0, (t - C["SHORT"]) / 0.25)
        popt(c, "1 SLICE SHORT", W / 2, max(260, y - r * 1.6), 110, RED, t, C["SHORT"], -0.04)
    POPS = [(-270, -420, 150), (270, 400, 120), (-260, -480, 165), (250, 430, 140), (-250, -740, 170), (200, 760, 210)]
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.6 and T["HUSS"] <= t < C["BLACK"]:
            dx, dy, sz = POPS[k % 6]
            text(c, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15), alpha=1.0 if a < 0.4 else max(0, (0.6 - a) / 0.2))
    if C["BLACK"] <= t < T["didnt"] - 0.06:
        nocap = True
    if T["six"] - 0.06 <= t < T["mine"] - 0.06 and "_plates" in C:
        for j in range(6):
            if j in C["_plates"]:
                x, y, r = C["_plates"][j]
                popt(c, str(j + 1), x, y, 120 if j < 5 else 170, RED if j == 5 else WHT, t, C["SIX"][j] + 0.05)
    if T["mine"] - 0.06 <= t < T["M"] - 0.06:
        if t >= C["IT"] and C.get("_it"):
            x, y = C["_it"]
            popt(c, "IT", min(940, x + 260), max(220, y + 40), 120, YEL, t, C["IT"], 0.05)
            if t >= C["IT"] + 0.08:
                arrow(c, min(940, x + 220) - 60, max(220, y + 40) + 30, x + 90, y + 120, YEL)
        if t >= C["ME"] and C.get("_me"):
            x, y = C["_me"]
            popt(c, "ME", min(960, x + 230), max(260, y + 60), 130, RED, t, C["ME"], 0.05)
            if t >= C["ME"] + 0.08:
                arrow(c, min(960, x + 230) - 40, max(260, y + 60) + 60, x + 60, y + 150, RED)
    if t >= C["EC"] + 0.10:
        P_ = C["EC"]
        popt(c, "DO YOU EAT LEFTOVERS", W / 2, 215, 100, YEL, t, P_ + 0.12, -0.02)
        popt(c, "AFTER MIDNIGHT?", W / 2, 340, 116, YEL, t, P_ + 0.22, -0.02)
        popt(c, "YES", 270, 1640, 170, WHT, t, P_ + 0.55, -0.06)
        popt(c, "NO", 810, 1640, 170, RED, t, P_ + 0.70, 0.06)
        if t > P_ + 0.9:
            text(c, "IN THIS TOWN #16", W / 2, 1800, 60, WHT, alpha=min(1, (t - P_ - 0.9) / 0.2))
    elif not (T["HUSS"] <= t < T["didnt"] - 0.05) and not nocap:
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
