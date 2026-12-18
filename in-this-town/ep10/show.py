"""In This Town #10 "Sing Back": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~2.5 s.
tall.py = the tall caroler (puppet), people.py = the kid who talks to us, engine25.py = camera, grain, captions."""
import json, math, os, subprocess
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from people import Face
from tree import affine, paste, prem
from tall import Tall

C, A = {}, {}
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get("IMGDIR", os.path.join(HERE, "img"))
MSK = os.environ.get("MASKDIR", os.path.join(HERE, "masks"))
FPS_ = 30
PORCH = (0.80, 0.93, 1.10)  # BGR warm porch light on the puppet


def need(k, fn):
    if k not in A:
        A[k] = fn()
    return A[k]


def pic(n):
    return need("p_" + n, lambda: load(IMG, n))


def soft(n, s=14):
    return need(f"b_{n}{s}", lambda: cv2.GaussianBlur(pic(n), (0, 0), s))


def who(n):
    return need("f_" + n, lambda: Face(imread(IMG, n), cv2.imread(os.path.join(MSK, n + ".png"), 0), C["SP"][n]))


def tall():
    return need("tall", lambda: Tall(IMG, "TALL"))


class Group:
    """carolers cut out of a generated picture: feet = bottom centre of the cut-out; xr keeps only part of the row"""

    def __init__(self, img, m, xr=(0.0, 1.0)):
        ys, xs = np.where(m > 20)
        x0, x1 = xs.min(), xs.max()
        a0, a1 = int(x0 + (x1 - x0) * xr[0]), int(x0 + (x1 - x0) * xr[1])
        m = m.copy()
        m[:, :max(0, a0)] = 0
        m[:, a1:] = 0
        ys, xs = np.where(m > 20)
        self.x0, self.y0, self.x1, self.y1 = xs.min() - 4, ys.min() - 4, xs.max() + 4, ys.max() + 4
        self.q = prem(np.dstack([img, m])[self.y0:self.y1, self.x0:self.x1])
        self.fx, self.fy = (self.x1 - self.x0) / 2, (self.y1 - self.y0) - 6
        self.h = self.y1 - self.y0

    def draw(self, f, X, Y, h, ang=0.0, grade=None, alpha=1.0, sx=1.0):
        s = h / self.h
        return paste(f, self.q, affine(s * sx, s, ang, self.fx, self.fy, X, Y), alpha, None if grade is None else np.array(grade, np.float32))


def group(n, xr=(0.0, 1.0)):
    return need(f"g_{n}{xr}", lambda: Group(imread(IMG, n), cv2.imread(os.path.join(MSK, n + ".png"), 0), xr))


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


def shadow(f, x, y, rx, ry, a=0.45, col=(40, 34, 40)):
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


def kid(f, X, Y, s, t, ang=0.0, grade=(1, 1, 1), talk=True, **k):
    m = float(C["mouth"][min(len(C["mouth"]) - 1, int(t * FPS_))]) if talk else 0.0
    k.setdefault("mouth", m), k.setdefault("lid", blinkt(t))
    return who("K_talk").draw(f, X + 5 * math.sin(t * 1.9), Y + 4 * math.sin(t * 2.3) - 9 * k["mouth"], s, ang + 0.016 * math.sin(t * 1.6) + 0.02 * k["mouth"] * math.sin(t * 5),
                              np.array(grade, np.float32), **k)


def punch(t, t0, a=0.10, d=0.16):
    return a * (1 - ease((t - t0) / d)) if t >= t0 else 0.0


def singw(t):
    """how wide the carolers sing now (0 = silent)"""
    i = min(len(C["sing"]) - 1, max(0, int(t * FPS_)))
    return float(C["sing"][i])


def night(f, k=None):
    P = C["SP"]
    return sat(f, *(k or P["night"]))


# ---------------- the porch, looking out: the row ----------------
def row(t, cx, cy, zz, seed=0.0, a=1.0, members=("A", "B"), tk=None, kidk=None, plate="P_street", blur=0, grade=None):
    """tk = dict for the tall one (None = not there); kidk = (gx, gy, s, extra) for the kid in the row"""
    P = C["SP"]["row"]
    M = cam(cx, cy, zz, t, a, seed)
    f = warp(soft(plate, blur) if blur else pic(plate), M)
    sway = lambda ph: 0.025 * math.sin(t * 2 * math.pi * 0.58 + ph) * (0.3 + 0.7 * min(1, singw(t)))
    if tk is not None:
        gx, gy, ht = P["T"]
        X, Y, z = at(M, gx, gy)
        f = shadow(f, X + 20 * z, Y, 260 * z, 30 * z, 0.5)
        k = dict(sway=sway(1.0) * 0.6, mouth=0.28 * singw(t), grade=PORCH)
        k.update(tk)
        out = {}
        f = tall().draw(f, X, Y, ht * SH * z, out=out, **k)
        C["_tall"] = out
    for nm in members:
        key, xr = (nm, (0.0, 1.0)) if nm in ("A", "B") else ("A", (0.0, 0.64)) if nm == "A2" else ("B", (0.0, 1.0))
        gx, gy, ht = P[nm]
        X, Y, z = at(M, gx, gy)
        g = group("CAR_" + key, xr)
        f = shadow(f, X, Y, 0.30 * g.q.shape[1] * ht * SH * z / g.h, 26 * z, 0.45)
        f = g.draw(f, X, Y, ht * SH * z, sway(len(nm) * 1.3 + gx * 5), grade=P.get("cgrade"))
    if kidk is not None:
        gx, gy, s, ex = kidk
        X, Y, z = at(M, gx, gy)
        f = kid(f, X, Y, s * z, t, **ex)
    return f, M


# ---------------- 1. the rule ----------------
def s_hook(t):
    T, P, w = C["T"], C["SP"], C["word"]
    snap = w("rule", 10)  # "open": snap to the tall one
    z, cx, cy = 1.06 + 0.04 * ease(t / 2.0), 0.5, 0.62
    if t >= snap - 0.04:
        u = ease((t - snap + 0.04) / 0.16)
        z, cx, cy = z + (1.65 - z) * u + 0.06 * (t - snap), 0.5 + (P["row"]["T"][0] - 0.5) * u, 0.62 + (P["hookcy"] - 0.62) * u
    turn = ease((t - C["TILT"][0]) / 0.3)
    f, M = row(t, cx, cy, z, tk=dict(head_ang=-0.10 * turn + 0.02 * math.sin(t * 3), look=(0, 0)))
    f = night(f, P["hookgrade"])
    if t < snap + 0.06:
        dx = 900 * ease((t - snap + 0.06) / 0.14) if t > snap - 0.06 else 0
        f = kid(f, P["kid"][0] + dx, P["kid"][1], P["kid"][2], t, wide=0.4)
    return f


def face_close(t, s, X=540, Y=860, blur="P_street", eyes=0.0, mouth=None, look=(0, 0), hang=0.0, neck=0.5, grade=PORCH, bend=(0, 0), body=True, pupil=1.0):
    """the tall one close: scale s = head size multiplier"""
    f = warp(soft(blur, 10), cam(0.5, 0.35, 1.4, t, 1.0, 2.0))
    f = night(f)
    m = 0.28 * singw(t) if mouth is None else mouth
    h = 1900 * s
    return tall().draw(f, X, Y + h * 0.78, h, grade=grade, mouth=m, eyes=eyes, look=look, hang=hang, neck=neck, bend=bend, body=body, pupil=pupil, sway=0.012 * math.sin(t * 2.4), out=C.setdefault("_fc", {}))


def s_back(t):
    T = C["T"]
    v = t - T["back"]
    return face_close(t, 1.55 + 0.10 * v + punch(t, T["back"], 0.25), Y=520, eyes=0.0, mouth=0.25 + 0.30 * singw(t))


# ---------------- 2. one more every year (polaroids) ----------------
POLS = [("2023", ("B",)), ("2024", ("A",)), ("2025", ("A2", "B"))]


def polaroid(k):
    def mk():
        yr, mem = POLS[k]
        f, _ = row(1.3 + k, 0.5, 0.62, 1.04, a=0.0, members=mem, tk=dict(sway=0.0, mouth=0.3, head_ang=0.0))
        f = night(f, C["SP"]["polgrade"])
        f = cv2.resize(f, (560, 760), interpolation=cv2.INTER_AREA)
        card = np.full((900, 640, 3), (226, 236, 240), np.float32)
        card[40:800, 40:600] = f
        return card
    return need(f"pol{k}", mk)


def s_more(t):
    T = C["T"]
    f = warp(soft("DOOR", 16), cam(0.5, 0.5, 1.1, t, 0.6, 3.0))
    f = sat(f, 0.8, 1.0, (0.55, 0.55, 0.6))
    for k in range(3):
        t0 = C["POL"][k]
        if t < t0:
            continue
        u = back((t - t0) / 0.16)
        q = polaroid(k)
        ang = (-0.10, 0.07, -0.03)[k]
        X, Y = (330, 760, 540)[k], (600, 860, 1180)[k]
        s = 0.86 * (1.35 - 0.35 * u)
        f = shadow(f, X + 20, Y + 40, 330 * s, 420 * s, 0.35)
        f = paste(f, prem(np.dstack([q, np.full(q.shape[:2], 255, np.float32)])), affine(s, s, ang, 320, 450, X, Y), min(1, (t - t0) / 0.05))
    return f


# ---------------- 3. knock knock, six ----------------
def door_xy(M):
    D = C["SP"]["door"]
    (x0, y0, _), (x1, y1, _) = at(M, D[0], D[1]), at(M, D[2], D[3])
    return x0, y0, x1, y1


def leaf(f, M, op, base):
    """the front door swings open towards us, hinged on the left: the closed door's own picture, bent in perspective"""
    if op <= 0.001:
        return f
    x0, y0, x1, y1 = door_xy(M)
    th = op * 1.40
    xf = x0 + (x1 - x0) * math.cos(th) - (x1 - x0) * 0.32 * math.sin(th)
    grow = 1 + 0.20 * math.sin(th)
    yc, hh = (y0 + y1) / 2, (y1 - y0) / 2
    src = np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
    dst = np.float32([[x0, y0], [xf, yc - hh * grow], [xf, yc + hh * grow], [x0, y1]])
    if abs(xf - x0) < 3:
        return f
    P = cv2.getPerspectiveTransform(src, dst)
    tex = cv2.warpPerspective(base, P, (W, H), flags=cv2.INTER_LINEAR)
    m = np.zeros((H, W), np.float32)
    cv2.fillConvexPoly(m, dst.astype(np.int32), 1.0, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None]
    k = 0.55 + 0.45 * math.cos(th)
    return f * (1 - m) + tex * k * m


def doorway_mask(M):
    x0, y0, x1, y1 = door_xy(M)
    m = np.zeros((H, W), np.float32)
    cv2.rectangle(m, (int(x0), int(y0)), (int(x1), int(y1)), 1.0, -1)
    return cv2.GaussianBlur(m, (0, 0), 1.5), (x0, y0, x1, y1)


def hall(t, cx, cy, zz, a=1.0, seed=4.0):
    M = cam(cx, cy, zz, t, a, seed)
    return sat(warp(pic("H_door"), M), *C["SP"]["hall"]), M


def silhouette(t, X, Y, h, **k):
    """the tall one as a flat alpha (for its shadow)"""
    a = tall().draw(np.zeros((H, W, 3), np.float32), X, Y, h, **k)
    b = tall().draw(np.full((H, W, 3), 255.0, np.float32), X, Y, h, **k)
    return np.clip(1 - (b - a).mean(2) / 255, 0, 1)


def s_knock(t):
    """outside our door: its shadow comes over the wreath, three knocks"""
    T = C["T"]
    sh = sum(10 * math.exp(-(t - k) * 28) * math.sin((t - k) * 80) for k in C["KN"] if t >= k)
    v = t - T["KNOCK"]
    M = cam(0.5, 0.45, 1.12 + 0.05 * v + sum(punch(t, k, 0.035, 0.1) for k in C["KN"]), t, 0.6, 3.5, sh, 0)
    f = sat(warp(pic("DOOR"), M), *C["SP"]["outdoor"])
    a = need("knocksil", lambda: cv2.GaussianBlur(silhouette(0.0, 470, 2150, 2700, sway=0.04, mouth=0.0), (0, 0), 9))
    g = (0.70 + 0.22 * ease(v / 0.6)) * a
    return f * (1 - g[..., None]) + np.array((18, 12, 10), np.float32) * g[..., None]


def s_six(t):
    T, P = C["T"], C["SP"]
    f, M = row(t, 0.51, 0.62, 0.99 + 0.02 * (t - T["six"]) + 0.06 * back((t - C["SIX"][5]) / 0.16) * (t >= C["SIX"][5]), seed=2.0,
               tk=dict(head_ang=0.04 * math.sin(t * 2.2)))
    C["_heads6"] = M
    return night(f)


# ---------------- 4. taller than the porch ----------------
def s_tall(t):
    T, P = C["T"], C["SP"]
    porch = C["word"]("tall", 6)
    u = ease((t - T["tall"] + 0.05) / 1.15)
    f, M = row(t, P["row"]["T"][0], 0.80 - (0.80 - P["tallcy"]) * u, 1.55 - 0.25 * u, seed=3.0, members=(), tk=dict(head_ang=0.03 * math.sin(t * 1.8)))
    C["_tallM"] = M
    return night(f)


def s_h1(t):
    """it breathes in before the next note: the neck grows with every breath"""
    T, P = C["T"], C["SP"]
    g = 1.0
    for j, b in enumerate(C["B1"]):
        g += 0.22 * ease((t - b) / 0.35)
    f, M = row(t, P["row"]["T"][0], P["tallcy"] - 0.05 * (g - 1), 1.42 + 0.06 * (t - T["H1"]), seed=3.5, members=("A", "B"),
               tk=dict(neck=g, mouth=0.0, head_ang=0.05 * math.sin(t * 1.3), sway=0.0))
    return night(f, P["darker"])


# ---------------- 5. Mom, Dad, the dog, me ----------------
def s_mom(t):
    T = C["T"]
    dad = C["word"]("mom", 3)
    if t < dad - 0.04:  # Mom sings back, eyes shut, her mouth with the carol
        sc = 1.875 * (1.08 + 0.05 * (t - T["mom"]) + punch(t, T["mom"], 0.12))
        X, Y = 540 + (312 - 288) * sc + 6 * math.sin(t * 2.1), 960 + (700 - 512) * sc - 60 + 5 * math.sin(t * 1.7)
        f = np.zeros((H, W, 3), np.float32)
        m = 0.35 + 0.65 * max(0.0, singw(t) - 0.5) * 2
        f = who("M_sing").draw(f, X, Y, sc, 0.02 * math.sin(t * 2.6), np.array((1, 1, 1), np.float32), mouth=m, lid=blinkt(t, 1.7))
        return sat(f, *C["SP"]["warm"])
    M = cam(*C["SP"]["mom"][1], 1.45 + 0.06 * (t - dad) + punch(t, dad, 0.12), t, 1.0, 5.5)  # Dad
    return sat(warp(pic("F_sing"), M), *C["SP"]["warm"])


def doghead():
    """the dog's head as its own layer, so it can throw it back and howl"""
    def mk():
        im = pic("D_dog")
        hx, hy, rx, ry = C["SP"]["doghead"]
        m = np.zeros((SH, SW), np.float32)
        cv2.ellipse(m, (int(hx * SW), int(hy * SH)), (int(rx * SW), int(ry * SH)), 0, 0, 360, 1.0, -1)
        m = cv2.GaussianBlur(m, (0, 0), 6)
        A["nohead"] = hole_fill(im, m)
        return Layer(im, m)
    return need("doghead", mk)


def s_dog(t):
    T = C["T"]
    hw = T["HOWL"]
    P = C["SP"]
    z = 1.30 + 0.05 * (t - T["dog"]) + punch(t, T["dog"], 0.12) + 0.22 * ease((t - hw) / 0.6) * (t > hw)
    dx, dy = shake(t, 6 * ease((t - hw) / 0.2) * (t > hw))
    cx, cy = P["dog"][0]
    M = cam(cx, cy, z, t, 1.0, 6.0, dx, dy)
    if t > hw - 0.05:
        doghead()
        f = warp(A["nohead"], M)
        u = ease((t - hw + 0.05) / 0.25) * (1 - 0.15 * math.sin((t - hw) * 9))
    else:
        f = warp(pic("D_dog"), M)
    if t > hw - 0.05:
        hx, hy, rx, ry = P["doghead"]
        px, py = hx, hy + ry * 0.9
        L = doghead()
        pxs, pys = px * SW, py * SH
        c_, s_ = math.cos(-0.42 * u), math.sin(-0.42 * u)
        Ap = np.array([[1, 0, pxs], [0, 1, pys], [0, 0, 1.0]]) @ np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1.0]]) @ np.diag([1.0, 1.0 + 0.10 * u, 1.0]) @ np.array([[1, 0, -pxs], [0, 1, -pys], [0, 0, 1.0]])
        O = np.array([[1, 0, L.x0], [0, 1, L.y0], [0, 0, 1.0]])
        f = paste(f, L.rgba, (np.vstack([M, [0, 0, 1]]) @ Ap @ O)[:2].astype(np.float32))
    return sat(f, *P["warm"])


def s_nosing(t):
    T = C["T"]
    z = 1.12 + 0.04 * (t - T["nosing"]) + punch(t, C["SCR"], 0.15)
    M = cam(*C["SP"]["arms"], z, t, 0.8, 7.0)
    return sat(warp(pic("K_arms"), M), *C["SP"]["warm"])


# ---------------- 6. he opens the door ----------------
def outside_tall(f, M, t, op, k):
    """the porch at night seen through the open doorway: the house across the street, two carolers, and the tall one, whose head is above the door"""
    P = C["SP"]
    m, (x0, y0, x1, y1) = doorway_mask(M)
    g = f.copy()
    bw, bh = x1 - x0, y1 - y0
    S_ = max(bw / (SW * 0.55), bh / (SH * 0.55))
    Mo = np.float32([[S_, 0, (x0 + x1) / 2 - S_ * SW * 0.5], [0, S_, (y0 + y1) / 2 - S_ * SH * 0.55]])
    out = cv2.warpAffine(soft("P_street", 6), Mo, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    g = sat(out, 1.1, 1.05, (0.75, 0.75, 0.82))
    gx, gy, ht = P["doortall"]
    for nm, (ax, ay, ah) in (("A", P["doorA"]), ("B", P["doorB"])):
        Xa, Ya, za = at(M, ax, ay)
        g = group("CAR_" + nm).draw(g, Xa, Ya, ah * SH * za, 0.02 * math.sin(t * 3.6 + ax * 9), grade=P["row"].get("cgrade"))
    X, Y, z = at(M, gx, gy)
    kk = dict(grade=PORCH, mouth=0.28 * singw(t), sway=0.008 * math.sin(t * 2.2))
    kk.update(k)
    o = {}
    g = tall().draw(g, X, Y, ht * SH * z, out=o, **kk)
    C["_door"] = o
    g = snowfall(g, t, 0.5)
    return f * (1 - m[..., None]) + g * m[..., None]


def s_open(t):
    T = C["T"]
    op = ease((t - C["OPEN_"] + 0.05) / 0.45)
    D = C["SP"]["door"]
    base, M = hall(t, 0.5, (D[1] + D[3]) / 2, 1.05 + 0.08 * (t - T["open"]) + punch(t, C["OPEN_"], 0.08))
    f = outside_tall(base, M, t, op, {}) if op > 0 else base
    return leaf(f, M, op, base) if op < 1 else f


def s_good(t):
    """tilt up the coat and the scarf: the head is somewhere above the door"""
    T = C["T"]
    D = C["SP"]["door"]
    u = ease((t - T["good"]) / 1.2)
    f, M = hall(t, 0.5, D[3] - 0.10 - (D[3] - D[1] - 0.12) * u, 1.75, 0.8, 4.5)
    return outside_tall(f, M, t, 1.0, dict(neck=1.6))


def s_stop(t):
    """the song stops dead; its head comes down into the doorway, upside down"""
    T, S = C["T"], C["STOP_"]
    D = C["SP"]["door"]
    u = ease((t - S - 0.30) / 0.65)
    sh = shake(t, 6 * math.exp(-max(0, t - S - 0.12) * 8) * (t > S + 0.12))
    f, M = hall(t, 0.5, (D[1] + D[3]) / 2 - 0.02, 1.30 + 0.06 * (t - S), 0.5, 4.5)
    M[0, 2] += sh[0]
    M[1, 2] += sh[1]
    X, Y, z = at(M, 0.5, D[1])
    return outside_tall(f, M, t, 1.0, dict(neck=1.6, mouth=0.0, bend=(30 * z, (1 - u) * -300 * z + u * 600 * z), hang=-3.0, follow=0.0, sway=0.0))


def s_stopped(t):
    T = C["T"]
    v = t - T["stopped"]
    opn = C["word"]("stopped", 3)
    e = ease((t - opn) / 0.10)
    return face_close(t, 1.45 + 0.06 * v + punch(t, opn, 0.18), Y=640, blur="H_door", eyes=e, mouth=0.0, look=(0.0, 0.1), hang=-0.18 + 0.05 * math.sin(t * 2), neck=0.2, body=False, pupil=0.8)


def s_wider(t):
    T, w = C["T"], C["word"]
    m1, m2 = w("wider", 3), w("wider", 4)  # "mouth", "Wider"
    mo = 0.05 + 0.55 * ease((t - m1) / 0.35) + 0.85 * ease((t - m2) / 0.30)
    s = 1.55 + 0.10 * (t - T["wider"]) + 0.35 * ease((t - m2) / 0.4) + punch(t, m2, 0.2)
    return face_close(t, s, Y=600 - 80 * ease((t - m2) / 0.4), blur="H_door", eyes=1.0, mouth=mo, look=(0.0, 0.25), hang=-0.18, neck=0.2, body=False, pupil=0.7)


def s_huss(t):
    T = C["T"]
    H_ = C["HUSS"]
    k = sum(1 for h in H_ if t >= h)
    lunge = sum(punch(t, h, 0.25, 0.12) for h in H_)
    mo = 1.55 + 0.16 * k + 0.25 * pulse(t, H_, 0.05, 0.05, 0.15)
    dx, dy = shake(t, 10)
    f = face_close(t, 2.0 + 0.12 * k + lunge, X=540 + dx, Y=560 + dy, blur="H_door", eyes=1.0, mouth=mo, look=(0.0, 0.3), hang=-0.18 + 0.06 * math.sin(t * 9), neck=0.2, body=False, pupil=0.6)
    fl = 1.0 if (t - T["HUSS"]) % 0.18 < 0.05 else 0.0
    f = f * (1 - 0.25 * fl)
    if t > C["T"]["others"] - 0.20:
        f = f + (255 - f) * ease((t - C["T"]["others"] + 0.20) / 0.12)
    return f


# ---------------- 7. the others: crying, in tune ----------------
def tears(f, M, t, pts):
    def fn(c):
        for j, (x, y) in enumerate(pts):
            X, Y, z = at(M, x, y)
            L = (120 + 40 * math.sin(t * 2 + j)) * z * (0.6 + 0.4 * ((t * 1.3 + j * 0.37) % 1))
            g = cairo.LinearGradient(X, Y, X, Y + L)
            g.add_color_stop_rgba(0, 0.9, 0.96, 1.0, 0.85)
            g.add_color_stop_rgba(1, 0.9, 0.96, 1.0, 0.0)
            c.move_to(X - 5 * z, Y)
            c.curve_to(X - 8 * z, Y + L * 0.5, X + 2 * z, Y + L * 0.8, X, Y + L)
            c.curve_to(X + 6 * z, Y + L * 0.7, X + 7 * z, Y + L * 0.4, X + 5 * z, Y)
            c.close_path()
            c.set_source(g)
            c.fill()
    return draw(f, fn)


def s_others(t):
    T = C["T"]
    M = cam(*C["SP"]["cry"][0], 1.10 + 0.05 * (t - T["others"]), t, 0.8, 8.0)
    f = sat(warp(pic("C_cry"), M), *C["SP"]["warm"])
    return tears(f, M, t, C["SP"]["tears"])


def s_cry(t):
    T = C["T"]
    tune_ = C["word"]("cry", 3)
    if t < tune_ - 0.04:
        M = cam(*C["SP"]["cry"][1], 1.55 + 0.06 * (t - T["cry"]) + punch(t, T["cry"], 0.12), t, 0.8, 8.5)
    else:
        M = cam(*C["SP"]["cry"][2], 1.60 + 0.06 * (t - tune_) + punch(t, tune_, 0.12), t, 0.8, 9.0)
    f = sat(warp(pic("C_cry"), M), *C["SP"]["warm"])
    return tears(f, M, t, C["SP"]["tears"])


# ---------------- 8. now I'm in the choir ----------------
def s_choir(t):
    T = C["T"]
    M = cam(*C["SP"]["scarf"], 1.12 + 0.07 * (t - T["choir"]) + punch(t, T["choir"], 0.12), t, 0.8, 10.0)
    return sat(warp(pic("K_scarf"), M), *C["SP"]["warm"])


def fake(t):
    """his mouth moves with the carol, no sound"""
    return 0.15 + 0.75 * max(0.0, singw(t) - 0.5) * 2


def s_mouth(t):
    T, P = C["T"], C["SP"]
    v = t - T["mouth"]
    gx, gy, s = P["rowkid"]
    f, M = row(t, P["mouthc"][0], P["mouthc"][1], P["mouthc"][2] + 0.04 * v, seed=11.0, members=("A", "B"),
               tk=dict(neck=1.15, bend=(0, 520), follow=0.0, head_k=1.15, mouth=0.28 * singw(t), head_ang=0.06 * math.sin(t * 2)),
               kidk=(gx, gy, s, dict(talk=False, mouth=fake(t), lid=0.25, wide=0.0)))
    return night(f)


def s_seven(t):
    T, P = C["T"], C["SP"]
    gx, gy, s = P["rowkid"]
    f, M = row(t, 0.5, 0.62, 1.04 + 0.02 * (t - T["seven"]) + 0.06 * back((t - C["SEV"][6]) / 0.16) * (t >= C["SEV"][6]), seed=12.0, members=("A", "B"),
               tk=dict(neck=1.15, bend=(0, 520), follow=0.0, head_k=1.15, mouth=0.28 * singw(t), head_ang=0.06 * math.sin(t * 2)),
               kidk=(gx, gy, s, dict(talk=False, mouth=fake(t), lid=0.25)))
    C["_heads7"] = M
    return night(f)


# ---------------- 9. next stop, your house: the peephole ----------------
def fisheye():
    def mk():
        r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (W / 2)) ** 2)
        k = 1 + 0.55 * r ** 2
        mx = (W / 2 + (xx - W / 2) / k * 1.25).astype(np.float32)
        my = (H / 2 + (yy - H / 2) / k * 1.25).astype(np.float32)
        circ = np.clip((0.47 * W - np.hypot(xx - W / 2, yy - H * 0.47)) / 14, 0, 1)
        return mx, my, circ
    return need("fish", mk)


def s_next(t):
    T, P = C["T"], C["SP"]
    v = t - T["next"]
    E = C["ENDCUT"][0]
    lean = ease((t - E) / 0.8)
    gx, gy, s = P["rowkid"]
    f, M = row(t, 0.5, 0.55, 0.88 + 0.02 * v, seed=13.0, a=0.5, members=("A", "B"),
               tk=dict(neck=1.15, bend=(0, 300 + 160 * lean), follow=0.0, mouth=(0.28 * singw(t)) if t < E else 0.15 * lean, eyes=lean, look=(0, 0.25), head_k=1.0 + 1.5 * lean, head_ang=0.06 * math.sin(t * 2)),
               kidk=(gx, gy, s, dict(talk=False, mouth=fake(t), lid=0.25)))
    f = night(f)
    mx, my, circ = fisheye()
    g = cv2.remap(f, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    g = g * (0.55 + 0.45 * np.clip(1 - np.hypot(xx - W / 2, yy - H * 0.47) / (0.47 * W), 0, 1) ** 0.4)[..., None]
    door = np.array((24, 26, 52), np.float32)
    return g * circ[..., None] + door * (1 - circ[..., None])


def shot(t):
    T = C["T"]
    for k, fn in (("next", s_next), ("seven", s_seven), ("mouth", s_mouth), ("choir", s_choir), ("cry", s_cry), ("others", s_others), ("HUSS", s_huss),
                  ("wider", s_wider), ("stopped", s_stopped)):
        if t >= T[k] - 0.06:
            return fn(t)
    if t >= C["STOP_"] - 0.02:
        return s_stop(t)
    for k, fn in (("good", s_good), ("open", s_open), ("nosing", s_nosing), ("dog", s_dog), ("mom", s_mom), ("H1", s_h1), ("tall", s_tall), ("six", s_six),
                  ("KNOCK", s_knock), ("more", s_more), ("back", s_back)):
        if t >= T[k] - 0.06:
            return fn(t)
    return s_hook(t)


# ---------------- words on screen ----------------
HOT = {"carolers", "knock", "ten,", "door.", "back.", "more", "six.", "taller", "porch.", "mom", "dad", "dog", "birthday.", "door.", "good.", "choir.", "seven.", "house."}
REDK = {"tall", "stopped", "wider", "others", "cry", "next"}
POPS = [(-270, -420, 150), (270, 400, 120), (-260, -480, 165), (250, 430, 140), (-250, -440, 150), (230, 420, 180)]


def popt(ctx, txt, x, y, size, col, t, t0, rot=0.0, d=0.07, alpha=1.0):
    a = t - t0
    if a < 0:
        return
    text(ctx, txt, x, y, size, col, scale=0.5 + 0.65 * min(1, a / d) - 0.15 * min(1, max(0, a - d) / 0.1), rot=rot, alpha=alpha)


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
            h = any(w.lower() in HOT or w.lower().strip(".,?!…") in HOT for _, _, w, _ in g)
            red = g[0][3] in REDK
            text(c, txt, W / 2, C["SP"]["capy"].get(g[0][3], 1390), 104 if len(txt) < 15 else 86, RED if red and h else (YEL if h else (RED if red else WHT)),
                 scale=0.8 + 0.2 * min(1, (t - g[0][0] + of(g)) / 0.08))
            break


def line(c, x0, x1, y, col, a=1.0):
    for lw, cc in ((22, (0, 0, 0)), (11, col)):
        c.move_to(x0, y), c.line_to(x1, y), c.set_source_rgba(*cc, a), c.set_line_width(lw), c.set_line_cap(cairo.LINE_CAP_ROUND), c.stroke()


def hand(c, txt, x, y, size, rot=0.0, col=(0.15, 0.15, 0.2)):
    c.save()
    c.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    e = c.text_extents(txt)
    c.translate(x, y)
    c.rotate(rot)
    c.move_to(-e[4] / 2, size * 0.3)
    c.set_source_rgb(*col)
    c.show_text(txt)
    c.restore()


def note(c, x, y, size, alpha=1.0):
    """a music note drawn with shapes (the font has no note glyph): black outline first, then white"""
    if alpha <= 0.01:
        return
    k = size / 120

    def head():
        c.save(), c.translate(x - 18 * k, y + 30 * k), c.rotate(-0.4), c.scale(24 * k, 17 * k), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore()

    def stem():
        c.move_to(x + 2 * k, y + 26 * k), c.line_to(x + 2 * k, y - 50 * k)
        c.curve_to(x + 30 * k, y - 36 * k, x + 34 * k, y - 18 * k, x + 22 * k, y - 4 * k)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for col, grow in (((0, 0, 0), 10 * k), ((1, 1, 1), 0)):
        c.set_source_rgba(*col, alpha)
        head()
        c.set_line_width(grow if grow else 1)
        c.fill_preserve() if not grow else None
        if grow:
            c.stroke()
        else:
            c.new_path()
        stem()
        c.set_line_width(7 * k + grow)
        c.stroke()


def cake(c, x, y, s, t, t0):
    """a birthday cake sticker with a red cross"""
    a = t - t0
    if a < 0:
        return
    k = back(a / 0.14)
    c.save()
    c.translate(x, y)
    c.rotate(-0.12)
    c.scale(s * k, s * k)
    for lw, col in ((14, (0, 0, 0)), (0, None)):
        c.rectangle(-110, -10, 220, 110)
        if lw:
            c.set_line_width(lw), c.set_source_rgb(0, 0, 0), c.stroke()
        else:
            c.set_source_rgb(1.0, 0.62, 0.78), c.fill()
    c.rectangle(-110, -10, 220, 30), c.set_source_rgb(1, 1, 1), c.fill()
    for i in range(3):
        cx = -60 + 60 * i
        c.rectangle(cx - 8, -70, 16, 60), c.set_source_rgb(0.3, 0.7, 1.0), c.fill()
        c.arc(cx, -86, 12 + 2 * math.sin(t * 20 + i), 0, 2 * math.pi), c.set_source_rgb(1.0, 0.75, 0.1), c.fill()
    if a > 0.18:
        u = min(1, (a - 0.18) / 0.1)
        for (p0, p1) in (((-150, -130), (150, 140)), ((150, -130), (-150, 140))):
            c.move_to(*p0), c.line_to(p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)
            c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_line_width(46), c.set_source_rgb(0, 0, 0), c.stroke_preserve()
            c.set_line_width(28), c.set_source_rgb(1, 0.15, 0.15), c.stroke()
    c.restore()


def heads_row(M, P, n):
    """screen points over the heads of the row (for the counting numbers): A's three, B's two, then the tall one"""
    out = []
    for nm, fr in (("A", (0.18, 0.50, 0.82)), ("B", (0.28, 0.70))):
        gx, gy, ht = P["row"][nm]
        X, Y, z = at(M, gx, gy)
        g = group("CAR_" + nm)
        h = ht * SH * z
        wd = g.q.shape[1] * h / g.h
        out += [(X + (u - 0.5) * wd, Y - h * 1.02) for u in fr]
    hx, hy = C.get("_tall", {}).get("top", (W / 2, 300))[:2]
    out.append((hx, hy - 20))
    return out[:n] if n <= 6 else out


def words(c, t):
    T, E, w, P = C["T"], C["END"], C["word"], C["SP"]
    te = T["back"] - 0.07
    if t < te:
        text(c, "IN THIS TOWN #10", W / 2, 150, 62, YEL, alpha=min(1, (te - t) / 0.15))
    if T["more"] - 0.06 <= t < T["KNOCK"] - 0.06:
        for k in range(3):
            t0 = C["POL"][k]
            if t >= t0 + 0.05:
                X, Y = (330, 760, 540)[k], (600, 860, 1180)[k]
                ang = (-0.10, 0.07, -0.03)[k]
                s = 0.86
                cx, cy = X + (-math.sin(ang)) * 390 * s, Y + math.cos(ang) * 390 * s
                hand(c, f"{POLS[k][0]}: {3 + k}", cx, cy, 64, ang)
    if T["KNOCK"] - 0.06 <= t < T["six"] - 0.06:
        for j, k in enumerate(C["KN"]):
            popt(c, "KNOCK", W / 2 + (-260, 240, -60)[j], (560, 820, 1100)[j], 120, WHT, t, k, (-0.12, 0.10, -0.05)[j])
    if T["six"] - 0.06 <= t < T["tall"] - 0.06 and "_heads6" in C:
        pts = heads_row(C["_heads6"], P, 6)
        for j in range(6):
            popt(c, str(j + 1), *pts[j], 130 if j < 5 else 200, RED if j == 5 else WHT, t, C["SIX"][j])
    if T["tall"] - 0.06 <= t < T["H1"] - 0.06 and "_tallM" in C:
        t0 = w("tall", 6) - 0.02
        if t >= t0:
            X, Y, z = at(C["_tallM"], 0.5, P["porchy"])
            k = ease((t - t0) / 0.15)
            line(c, 40, 40 + 520 * k, Y, WHT)
            popt(c, "PORCH", 200, Y + 70, 92, WHT, t, t0 + 0.05)
    for k, ht in enumerate(C["B1"]):
        a = t - ht
        if 0 <= a < 0.7 and t < T["mom"] - 0.06:
            px, py = ((260, 520), (820, 640), (300, 1180))[k]
            text(c, "HUSS", px, py, (120, 140, 175)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    if T["mom"] - 0.06 <= t < T["dog"] - 0.06:
        for j in range(5):
            t0 = T["mom"] + 0.25 * j
            if t >= t0:
                a = t - t0
                note(c, (120, 960, 200, 880, 140)[j] + 30 * math.sin(a * 3 + j), (900, 820, 1200, 1120, 600)[j] - 260 * a, 120, alpha=max(0, 1 - a / 1.6))
    if T["HOWL"] <= t < T["nosing"] - 0.06:
        popt(c, "AWOOOO", W / 2, 520, 150, WHT, t, T["HOWL"] + 0.05, -0.06)
    if T["nosing"] - 0.06 <= t < T["open"] - 0.06:
        cake(c, 270, 1270, 0.9, t, w("nosing", 5) - 0.05)
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.6 and t < T["others"] - 0.08:
            dx, dy, sz = POPS[k % 6]
            text(c, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15), alpha=1.0 if a < 0.4 else max(0, (0.6 - a) / 0.2))
    if T["cry"] - 0.06 <= t < T["choir"] - 0.06 and t >= w("cry", 3) - 0.04:
        for j in range(3):
            a = t - w("cry", 3) - 0.15 * j
            if a > 0:
                note(c, 260 + 280 * j, 560 - 200 * a, 110, alpha=max(0, 1 - a / 1.4))
    if T["seven"] - 0.06 <= t < T["next"] - 0.06 and "_heads7" in C:
        gx_, gy_, s_ = P["rowkid"]
        kx, ky, kz = at(C["_heads7"], gx_, gy_)
        pts = heads_row(C["_heads7"], P, 6) + [(kx, ky - 900 * s_ * kz)]
        for j in range(7):
            popt(c, str(j + 1), *pts[j], 130 if j < 6 else 200, YEL if j == 6 else (RED if j == 5 else WHT), t, C["SEV"][j])
    if t >= T["next"] - 0.06:
        popt(c, "YOUR HOUSE", W / 2, 250, 120, YEL, t, w("next", 2) - 0.02)
        if t >= E["next"] + 0.25:
            for j, k in enumerate(C["KN2"]):
                popt(c, "KNOCK", W / 2 + (-250, 250, 0)[j], (430, 520, 610)[j], 110, WHT, t, k, (-0.1, 0.1, 0)[j], alpha=max(0.0, min(1.0, (k + 0.55 - t) / 0.15)))
        if t >= C["ENDCUT"][0] + 0.2:
            popt(c, "WOULD YOU SING BACK?", W / 2, 1420, 96, YEL, t, C["ENDCUT"][0] + 0.2)
            popt(c, "A) SING     B) OPEN", W / 2, 1540, 84, WHT, t, C["ENDCUT"][0] + 0.45)
            text(c, "IN THIS TOWN #10", W / 2, 1840, 56, WHT, alpha=min(1, (t - C["ENDCUT"][0] - 0.4) / 0.2) if t > C["ENDCUT"][0] + 0.4 else 0.0)
    if not (T["HUSS"] <= t < T["others"] - 0.05) and t < E["next"] + 0.3:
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
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS_), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", D + f"video_{argv[3] if len(argv) > 3 else 'all'}.mp4"], stdin=subprocess.PIPE)
        n, (k, m) = int(C["TOTAL"] * FPS_), [int(x) for x in (argv[3] if len(argv) > 3 else "0of1").split("of")]
        for i in range(n * k // m, n * (k + 1) // m):
            p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        p.wait()
        print("done", C["TOTAL"])
