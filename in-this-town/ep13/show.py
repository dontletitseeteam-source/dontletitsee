"""In This Town #13 "Say Cheese": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~2.5 s.
snap.py = the one who takes the photo, photo() = every family photo, composed from one picture per person, people.py = the kid / Mom / Dad, engine25.py = camera, grain, captions."""
import json, math, os, subprocess
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from people import Face, Talker
from tree import affine, paste, prem
import snap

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
    def mk():
        P = C["SP"]["scraps"]
        S = {}
        for i, (k, (n, cx, cy, w, h, ow)) in enumerate(P.items()):
            S[k] = snap.scrap(imread(IMG, n), cx, cy, w, h, ow, 5 + i)
        return snap.Snap(IMG, S)
    return need("thing", mk)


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


def shadow(f, x, y, rx, ry, a=0.45, col=(36, 34, 44)):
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


# ---------------- the family, one picture per person
class Person:
    def __init__(self, n):
        im, m = imread(IMG, n), cv2.imread(os.path.join(MSK, n + ".png"), 0)
        ys, xs = np.where(m > 60)
        x0, x1, y0, y1 = max(0, xs.min() - 6), min(m.shape[1], xs.max() + 6), max(0, ys.min() - 6), min(m.shape[0], ys.max() + 3)
        im = np.clip(im.astype(np.float32) + 0.45 * (im - cv2.GaussianBlur(im.astype(np.float32), (0, 0), 1.4)), 0, 255)
        self.q = prem(np.dstack([im[y0:y1, x0:x1], m[y0:y1, x0:x1].astype(np.float32)]))
        self.h, self.w = self.q.shape[:2]
        low = m[y0 + int(0.93 * self.h):y1, x0:x1].astype(np.float32).sum(0)
        self.fx = float((low * np.arange(self.w)).sum() / max(1.0, low.sum()))
        self.o = (x0, y0)

    def draw(self, f, x, y, h, lean=0.0, grade=DAY, sy=1.0, alpha=1.0):
        s = h / self.h
        return paste(f, self.q, affine(s, s * sy, lean, self.fx, self.h - 4, x, y), alpha, np.array(grade, np.float32))

    def spot(self, p, x, y, h):
        """a source point (picture px) on screen"""
        s = h / self.h
        return x + (p[0] - self.o[0] - self.fx) * s, y + (p[1] - self.o[1] - self.h + 4) * s


def man(n):
    return need("m_" + n, lambda: Person(n))


def family(f, M, t=0.0, names=("D_full", "M_full", "S_full", "K_full"), pos=None, hop=0.0, grade=DAY, lean=0.0, out=None):
    P = pos or C["SP"]["family"]
    for i, n in enumerate(("D_full", "M_full", "S_full", "K_full")):
        if n not in names:
            continue
        gx, gy, ht = P[n]
        x, y, z = at(M, gx, gy)
        h = ht * SH * z
        hp = hop * h * 0.05 * abs(math.sin(t * 9 + i))
        f = shadow(f, x + 0.03 * h, y - 0.006 * h, 0.20 * h, 0.026 * h, 0.42)
        f = man(n).draw(f, x, y - hp, h, lean + 0.006 * math.sin(t * 1.7 + i * 2), grade, 1 + 0.003 * math.sin(t * 2.6 + i))
        if out is not None:
            out[n] = (x, y - h, h)
    return f


def big(f, M, gx, gy, ht, sh=0.5, grade=DAY, **k):
    """the thing standing on the picture point (gx, gy), ht in picture heights"""
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    if sh:
        f = shadow(f, x + 0.03 * h, y, 0.13 * h, 0.014 * h, sh)
        f = shadow(f, x, y - 0.004 * h, 0.09 * h, 0.009 * h, min(0.9, sh * 1.4))
    return thing().draw(f, x, y, h, grade=grade, **k), (x, y, h)


def room(t, cx, cy, zz, seed=0.0, a=1.0, b=0):
    M = cam(cx, cy, zz, t, a, seed)
    return warp(soft("LR", b) if b else pic("LR"), M), M


def day(f):
    return sat(f, *C["SP"]["day"])


def hug(M, P, s_h):
    """long arms round the shoulders of Dad and of the girl/kid: elbow and hand points on screen"""
    a = []
    for (ex, ey, hx, hy, hk, rot) in P:
        e, h_ = at(M, ex, ey), at(M, hx, hy)
        a.append((e[0], e[1], h_[0], h_[1], hk, rot))
    return a


# ---------------- photos
def photo(kind):
    """a square family photo 1000x1000. kind: '2022'..'2025' = the four of them (from higher every year, a hole cut out), 'five' = with the thing, 'after' = the smile has gone"""
    def mk():
        SP = C["SP"]
        P = SP["photo"]
        five = kind in ("five", "after")
        cx, cy, zz = P["cam5"] if five else P["cam"]
        M = matrix(cx, cy, zz)
        f = warp(pic("LR"), M)
        o = {}
        if five:
            x, y, z = at(M, *P["thing5"][:2])
            arms = hug(M, P["hug"], 0)
            f, _ = big(f, M, *P["thing5"], cam=None, armL=arms[0], armR=arms[1], head_ang=P["head5"], lean=P["lean5"], off={"smile"} if kind == "after" else None, out=o, stretch=P["kneel"])
            ps = P["pos5"]
        else:
            ps = P["pos"]
        o2 = {}
        f = family(f, M, 0.3, pos=ps, out=o2)
        if five:  # the hands lie on their shoulders, in front of them
            f, _ = big(f, M, *P["thing5"], sh=0, cam=None, armL=arms[0], armR=arms[1], head_ang=P["head5"], lean=P["lean5"], stretch=P["kneel"], parts=("hands",))
        f = sat(f, *SP["flashg"])
        g = 1.10 - 0.42 * ((xx - 540) / 700) ** 2 - 0.42 * ((yy - P["y0"] - 540) / 760) ** 2  # lit by a flash: the edges fall off
        f = np.clip(f * g[..., None], 0, 255)
        hole = P["holes"].get(kind)
        if hole:
            n, px, py, rx, ry = hole
            gx, gy, ht = ps[n]
            x, y, z = at(M, gx, gy)
            hx, hy = man(n).spot((px, py), x, y, ht * SH * z)
            k = ht * SH * z / man(n).h

            def cutout(c):
                r = np.random.default_rng(len(n) + int(px))
                for grow, col in ((1.30, (0.97, 0.96, 0.92)), (1.0, (0.10, 0.07, 0.09))):
                    for i in range(9):
                        a_ = 2 * math.pi * i / 9
                        q = grow * (1 + 0.10 * math.sin(i * 2.3 + px))
                        (c.line_to if i else c.move_to)(hx + math.cos(a_) * rx * k * q, hy + math.sin(a_) * ry * k * q)
                    c.close_path(), c.set_source_rgb(*col), c.fill()
            f = draw(f.astype(np.float32), cutout)
        C["_ph_" + kind] = dict(o2, thing=o.get("top"))
        y0 = P["y0"]
        v = P["high"].get(kind, 0.0)
        d = 1000
        a_, b_ = 0.25 * v * W, 0.10 * v * W
        src = np.float32([[a_, y0 + b_], [W - a_, y0 + b_], [W, y0 + W + b_ * 1.5], [0, y0 + W + b_ * 1.5]])
        Hm = cv2.getPerspectiveTransform(src, np.float32([[0, 0], [d, 0], [d, d], [0, d]]))
        C["_phH_" + kind] = Hm
        return cv2.warpPerspective(f.astype(np.float32), Hm, (d, d), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return need("ph_" + kind, mk)


CW, CH_ = 1100, 1290


def card(kind, label=None):
    """the print: white card, square photo, the year by hand"""
    def mk():
        q = np.zeros((CH_, CW, 4), np.float32)
        r = np.random.default_rng(5)
        q[..., :3] = np.array((236, 243, 247), np.float32) + cv2.GaussianBlur(r.normal(0, 6, (CH_, CW)).astype(np.float32), (0, 0), 1.5)[..., None]
        q[..., 3] = 255
        q[50:1050, 50:1050, :3] = photo(kind)
        q[46:50, 46:1054, :3] *= 0.86
        q[50:1050, 46:50, :3] *= 0.86
        b = np.clip(q[..., :3], 0, 255).astype(np.uint8)
        if label:
            bb = np.dstack([b, np.full((CH_, CW), 255, np.uint8)]).copy()
            sf = cairo.ImageSurface.create_for_data(memoryview(bb.reshape(-1)), cairo.FORMAT_ARGB32, CW, CH_, CW * 4)
            c = cairo.Context(sf)
            c.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD), c.set_font_size(190)
            e = c.text_extents(label)
            c.move_to(CW / 2 - e[4] / 2, 1230), c.rotate(-0.02), c.set_source_rgb(0.12, 0.10, 0.34), c.show_text(label)
            sf.flush()
            b = bb[..., :3]
        q[..., :3] = b
        return q
    return need(f"card_{kind}_{label}", mk)


def put(f, q, x, y, s, rot=0.0, sh=0.5, light=1.0):
    """a card on the frame, with its shadow"""
    if sh:
        S = need("cardsh", lambda: np.dstack([np.zeros((CH_ // 8 + 16, CW // 8 + 16, 3), np.float32), cv2.GaussianBlur(np.pad(np.full((CH_ // 8, CW // 8), 255, np.float32), 8), (0, 0), 3)]))
        f = paste(f, S, affine(s * 8, s * 8, rot, CW / 16 + 8, CH_ / 16 + 8, x + 26 * s, y + 34 * s), sh)
    return paste(f, q, affine(s, s, rot, CW / 2, CH_ / 2, x, y), 1.0, None if light == 1.0 else np.array((light,) * 3, np.float32))


def on_card(kind, p, x, y, s, rot=0.0):
    """a point of the photo's scene (screen px of compose) -> screen, when the card sits at (x, y, s, rot)"""
    photo(kind)
    q = C["_phH_" + kind] @ np.array([p[0], p[1], 1.0])
    q = q[:2] / q[2] + 50
    M = affine(s, s, rot, CW / 2, CH_ / 2, x, y)
    return tuple(M @ np.float32([q[0], q[1], 1]))


def white(f, a):
    return f + (255 - f) * float(np.clip(a, 0, 1))


def flashv(t, t0, peak=1.0, d=0.22):
    return peak * (1 - ease((t - t0) / d)) if t >= t0 else 0.0


def glow(f, x, y, r, a):
    """the flash of its camera: a star of light at (x, y)"""
    if a <= 0.01:
        return f
    d2 = ((xx - x) ** 2 + (yy - y) ** 2) / r ** 2
    g = np.exp(-d2) + 0.6 * np.exp(-d2 / 14) + 0.7 * np.exp(-((yy - y) / (0.05 * r)) ** 2 - ((xx - x) / (3.4 * r)) ** 2) + 0.5 * np.exp(-((xx - x) / (0.05 * r)) ** 2 - ((yy - y) / (2.4 * r)) ** 2)
    return f + (255 - f) * np.clip(g * a, 0, 1)[..., None]


# ================ the shots ================
def s_hook(t):
    T, P = C["T"], C["SP"]
    K = C["SNAP"]
    z, cx, cy = P["hook"][2] + 0.04 * ease(t / 2.0), P["hook"][0], P["hook"][1]
    u = ease((t - K) / 0.14) if t >= K else 0.0
    if u:
        z, cx, cy = z + (P["hook2"][2] - z) * u + 0.06 * (t - K), cx + (P["hook2"][0] - cx) * u, cy + (P["hook2"][1] - cy) * u
    f, M = room(t, cx, cy, z)
    o = {}
    t2 = st(t)
    F0 = C["F0"]
    tilt = 0.16 * back((t2 - F0 - 0.35) / 0.25) if t2 > F0 + 0.35 else 0.0
    f, _ = big(f, M, *P["thing"], cam="face", head_ang=tilt - 0.10 * (1 if t2 > K + 0.35 else 0) * back((t2 - K - 0.35) / 0.2), lean=0.010 * math.sin(t2 * 2), breath=0.5 + 0.5 * math.sin(t2 * 3), out=o)
    f = family(f, M, t2, ("D_full", "M_full", "S_full"), pos=P["fam_hook"], hop=0.0)
    f = day(f) * 1.09
    f = glow(f, *o["flash"], 150 * at(M, 0, 0)[2] / BASE, 1.3 * flashv(t, F0, 1.0, 0.45))
    if t < K + 0.10:
        f = kid(f, P["kid"][0] - 1000 * ease((t - K + 0.02) / 0.12), P["kid"][1], P["kid"][2], t, wide=0.5)
    return white(f, 0.55 * flashv(t, F0, 1.0, 0.16))


def table(t, seed=0.0, dark=0.52):
    f = need(f"tbl{dark}", lambda: np.clip(warp(soft("LR", 26), matrix(0.5, 0.75, 1.5)) * np.array((0.80, 0.92, 1.05), np.float32) * dark, 0, 255))
    return f.copy()


NAMES = ("D_full", "M_full", "S_full", "K_full")


def s_four(t):
    T = C["T"]
    v = t - C["P1"]
    f = table(t)
    q = C["word"]("allin", 0)
    s = 0.92 + 0.02 * v + (0.05 * ease((t - q) / 0.2) if t > q else 0.0)
    x, y, rot = 540, 900 + 500 * (1 - back(min(1, v / 0.22))), -0.03 + 0.012 * math.sin(t * 1.3)
    f = put(f, card("2025", "2025"), x, y, s, rot, light=1.0)
    C["_n4"] = [on_card("2025", (C["_ph_2025"][n][0], C["_ph_2025"][n][1] - 26), x, y, s, rot) for n in NAMES]
    return white(f, flashv(t, C["P1"], 1.0, 0.30))


def s_q(t):
    """so who took it? the photo goes cold, we creep in on the camera's side"""
    v = t - C["QT"]
    f = table(t, dark=0.52)
    f = put(f, card("2025", "2025"), 540, 900, 1.09 + 0.10 * v, -0.03 + 0.05 * ease(v / 0.9))
    f = sat(f, 1 - 0.9 * ease(v / 0.12), 1.0 + 0.5 * ease(v / 0.12))
    return f


def s_timer(t):
    T = C["T"]
    v = t - T["timer"]
    f, _ = room(t, 0.45, 0.45, 1.35 + 0.05 * v, 2.0, b=12)
    d = C["SP"]["dad"]
    k = d[2] * (1 + 0.05 * v + punch(t, T["timer"] - 0.06, 0.2))
    lid = max(blinkt(t + 0.4, 0.8), 0.0)
    f = who("D_smile").draw(f, d[0] + 4 * math.sin(t * 23) * (v > 0.9), d[1], k, 0.02 * math.sin(t * 2.2), np.array(DAY, np.float32), mouth=C["SP"]["D_smile"].get("still", 0.9), rest=0.0, lid=lid, wide=0.5 * (v > 0.9))
    return day(f)


def s_camera(t):
    """that camera doesn't have a timer: it is held by somebody"""
    v = t - C["CAMT"]
    f, _ = room(t, 0.5, 0.40, 1.5 + 0.1 * v, 3.0, b=16)
    h = 5600 * (1 + 0.07 * v + punch(t, C["CAMT"], 0.25))
    x, y = thing().feet_for(540, 830, h)
    o = {}
    f = thing().draw(f, x, y, h, grade=DAY, cam="face", out=o, head_ang=0.02 * math.sin(t * 2), breath=0.0)
    return day(f)


YEARS = (("2022", "6 FT UP"), ("2023", "8 FT UP"), ("2024", "11 FT UP"))


def s_old(t):
    O = C["OLD"]
    if t < O[0]:
        n = C["SP"]["look"]
        return sat(warp(pic("K_look"), cam(n[0], n[1], n[2] + 0.10 * (t - C["T"]["old"]) + punch(t, C["T"]["old"] - 0.06, 0.15), t, 1.0, 7.0)), 1.15, 0.88)
    f = table(t, dark=0.46)
    J = [(0, 560, 900, 0.90, -0.05)] if t < O[1] else [(0, 330, 560, 0.62, -0.10)] if t < O[2] else [(0, 330, 560, 0.62, -0.10), (1, 740, 860, 0.68, 0.07)]
    if t < O[1]:
        J = [(0, 540, 900, 0.92, -0.05)]
        t0 = O[0]
    elif t < O[2]:
        J = [(1, 540, 900, 0.95, 0.04)]
        t0 = O[1]
    else:
        J = [(2, 540, 900, 0.98, -0.03)]
        t0 = O[2]
    i, x, y, s, rot = J[0]
    v = t - t0
    if i:  # the earlier one stays underneath
        j, x2, y2, s2, r2 = [(0, 540, 900, 0.92, -0.05), (1, 540, 900, 0.95, 0.04)][i - 1]
        f = put(f, card(*[YEARS[j][0]] * 2), x2 - 30, y2 + 20, s2, r2 - 0.05, light=0.72)
    k = 1 - ease(v / 0.13)
    f = put(f, card(*[YEARS[i][0]] * 2), x, y - 260 * k, s * (1 + 0.35 * k) + 0.05 * v, rot + 0.12 * k)
    C["_old"] = (i, t0)
    return f


def s_zoom(t):
    """this year: the print, the ornament in it"""
    Z, P = C["ZM"], C["SP"]
    f = table(t)
    ox, oy, r = P["orn"]
    m = matrix(*P["photo"]["cam"])
    X, Y, zz = at(m, ox, oy)
    s, x, y, rot = 0.98, 640, 900, 0.03
    if t >= Z[0]:
        k = 3.4 + 0.6 * (t - Z[0]) - punch(t, Z[0], 1.8, 0.12)
        px, py = on_card("2025", (X, Y), 0, 0, k, 0.0)
        f = put(f, card("2025", "2025"), 540 - px, 860 - py, k, 0.0, sh=0)
        q = cv2.resize(f, (W // 7, H // 7), interpolation=cv2.INTER_AREA)  # enlarged too far: soft
        f = f * 0.55 + 0.45 * cv2.resize(q, (W, H), interpolation=cv2.INTER_CUBIC)
        C["_orn"] = (540, 860, r * SW * zz * k * 0.93)
        return f
    s += 0.03 * (t - C["T"]["zoom"])
    f = put(f, card("2025", "2025"), x, y, s, rot)
    px, py = on_card("2025", (X, Y), x, y, s, rot)
    C["_orn"] = (px, py, r * SW * zz * s * 0.93 * 1.7)
    return f


def reflection(t, look):
    """what the ornament sees: the room behind the camera, four heads from behind, and the one who holds the camera"""
    M = cam(0.40, 0.52, 0.92, t, 0.4, 4.0)
    f = need("refl_bg", lambda: cv2.flip(warp(pic("LR"), matrix(0.60, 0.52, 0.92)), 1)).copy()
    kw = dict(cam="face", cam_off=(0, -96 * look), head_ang=0.10 * look * math.sin(t * 2.1), breath=0.5 + 0.5 * math.sin(t * 3))
    f = thing().draw(f, 540, 2230, 1900, grade=(1.05, 1.05, 1.05), **kw)
    for n, x, y, h in (("D_full", 215, 2150, 980), ("M_full", 420, 2120, 900), ("K_full", 700, 2120, 830), ("S_full", 880, 2130, 660)):  # their backs
        f = man(n).draw(f, x, y, h, 0.0, (0.10, 0.09, 0.10))
    return f


def s_ball(t):
    T, Z, B = C["T"], C["ZM"], C["B1"]
    bx, by, br = C["SP"]["ball"]
    S = [(Z[1], 1.02, 0.0), (Z[2], 1.45, 0.0), (B[0] - 0.02, 1.9, 0.0), (B[1] - 0.02, 2.5, 0.0), (B[2] - 0.02, 3.2, 0.0), (C["SMT"], 5.2, 1.0)]
    i = max(j for j in range(len(S)) if t >= S[j][0] or j == 0)
    t0, zz, look = S[i]
    zz *= 1 + 0.10 * (t - t0) - punch(t, t0, 0.18, 0.12)
    face = C["SP"]["ballface"]
    k = min(1.0, (zz - 1.0) / 1.6)
    cx, cy = bx + (face[0] - bx) * k, by + (face[1] - by) * k
    if look:
        cy = face[2]
    M = matrix(cx, cy, zz, 0.6 * math.sin(t * 1.2), 5 * math.sin(t * 1.9), 5 * math.cos(t * 1.4))
    f = warp(pic("BALL"), M)
    X, Y, z_ = at(M, bx, by)
    R = br * SW * z_
    r = reflection(t, look)
    u, v = (xx - X) / R, (yy - Y) / R
    rr = np.sqrt(u * u + v * v)
    # mirror ball: the middle is big, the edge squeezes the whole room
    g = np.clip(rr, 0, 0.995)
    k_ = 0.62 / np.sqrt(np.maximum(1 - 0.94 * g * g, 0.02))
    mx, my = 540 + u * k_ * 640, C["SP"]["ballc"] + v * k_ * 1020
    q = cv2.remap(r, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    q = np.clip(q * 1.12 + 6, 0, 255)
    lum = q.mean(2, keepdims=True)
    tint = lum * np.array((0.42, 0.38, 1.12), np.float32) * 0.52 + q * np.array((0.66, 0.60, 1.04), np.float32) * 0.52
    a = np.clip((1 - rr) / 0.10, 0, 1) ** 0.7 * np.clip((1.0 - rr) * R / 3, 0, 1)
    a = (a * (0.90 if not look else 0.94) * warp(need('ballm', lambda: loadm(MSK, 'BALL')), M))[..., None]
    hi = np.clip((f.mean(2, keepdims=True) - 178) / 60, 0, 1) * (0.8 if zz < 2.2 else 0.35)  # the ball's own shine stays on top
    f = f * (1 - a * (1 - hi)) + np.clip(tint, 0, 255) * a * (1 - hi)
    return sat(f, 1.12, 0.92)


def s_mom(t):
    """don't ask: long fingers on her shoulder"""
    T, P = C["T"], C["SP"]
    v = t - T["dont"]
    cut = T["M"] - 0.07
    f, _ = room(t, 0.55, 0.42, 1.4 + 0.05 * v, 5.0, b=14)
    X, Y, s = P["mom"]
    s = s * (1.0 + 0.04 * v) if t < cut else s * (1.26 + 0.10 * (t - cut) + punch(t, cut, 0.12))
    Y = Y if t < cut else Y + P["mom_dy"]
    t2 = st(t)
    m = float(C["mmouth"][min(len(C["mmouth"]) - 1, int(t * FPS_))])
    shiver = 2.5 * math.sin(t * 41) * (t > C["HAND"])
    hx, hy = X + P["momhand"][0] * s, Y + P["momhand"][1] * s
    u = back((t2 - C["HAND"] + 0.12) / 0.22)
    f = who("M_smile", Face).draw(f, X + shiver, Y, s, 0.012 * math.sin(t * 1.8), np.array(DAY, np.float32), mouth=max(0.25, m) if t >= cut else 0.3 + 0.0 * v, lid=blinkt(t, 1.6), wide=0.7 * (t > C["HAND"]), rest=P["M_smile"].get("rest", 0.3))
    if t2 > C["HAND"] - 0.12:
        sc = P["momhand"][2] * s
        L = np.zeros((H, W, 4), np.float32)
        th = thing()
        ang = th.arm(L, [(W + 260, hy - 700), (W + 60, hy - 330 * u), (hx + 60 * (1 - u), hy - 190 - 160 * (1 - u))], sc)
        Mh = affine(sc, sc, ang + P["momhand"][3], *th.src("hand", th.J["hand"]["wrist"]), hx + 60 * (1 - u), hy - 190 - 160 * (1 - u))
        snap.paste4(L, th.P["hand"][0], Mh)
        f = snap.comp(f, L, grade=DAY)
    k = ease((t - C["HAND"]) / 0.3)
    f = day(f)
    return f * (1 - 0.14 * k) * np.array([1 + 0.07 * k, 1.0, 1 - 0.05 * k], np.float32)


def s_asked(t):
    T = C["T"]
    v = t - T["asked"]
    f, _ = room(t, 0.50, 0.42, 1.35 + 0.06 * v, 6.0, b=12)
    k = 1.10 + 0.08 * v + punch(t, T["asked"] - 0.06, 0.2)
    f = kid(f, 540, 850 + 400 * k, k, t, wide=0.3)
    return day(f)


def cold(f, k):
    return f * (1 - 0.34 * k) * np.array([1 + 0.16 * k, 1.0, 1 - 0.10 * k], np.float32)


def s_low(t):
    """everything stops: the camera comes down, there is no face"""
    T, L0 = C["T"], C["LOW0"]
    t2 = st(t)
    if t < L0 - 0.02:  # three of them, frozen; it stands behind them
        P = C["SP"]
        f, M = room(t, P["hook"][0], P["hook"][1] - 0.02, P["hook"][2] + 0.10 + 0.1 * (t - T["LOW"]), a=0.6)
        f, _ = big(f, M, *P["thing"], cam="face")
        f = family(f, M, 0.0, ("D_full", "M_full", "S_full"), pos=P["fam_low"])
        return cold(day(f), 0.8)
    v = t - L0
    f, _ = room(t, 0.5, 0.40, 1.5 + 0.06 * v, 3.0, a=0.5, b=16)
    h = 5600 * (1 + 0.05 * v)
    x, y = thing().feet_for(540, 760, h)
    k = ease((t2 - L0) / 0.62)
    o = {}
    f = thing().draw(f, x, y, h, grade=DAY, cam="face", camk=k * 0.80, out=o, head_ang=0.13 * ease((t2 - L0 - 0.95) / 0.3), flap=0.35 * pulse(t2, [L0 + 1.05]))
    C["_face"] = o
    return cold(day(f), 0.75)


def s_huss(t):
    """dark; three flashes (two a second, never more), each time it is closer"""
    F = C["FL"]
    i = max(0, sum(t >= q - 0.01 for q in F) - 1)
    v = t - F[i]
    b = 0.07 + 1.05 * math.exp(-max(0, v) / 0.17)
    f, M = room(t, 0.5, 0.48, (0.95, 1.1, 1.5)[i], 6.0, b=(0, 6, 16)[i])
    t2 = st(t, 15)
    fl = 0.5 + 0.5 * math.sin(t * 38)
    o = {}
    if i == 0:
        f, _ = big(f, M, C["SP"]["thing"][0], C["SP"]["thing"][1] + 0.02, C["SP"]["thing"][2] * 1.05, cam=None, armL=(120, 900, 230, 1240), armR=(960, 900, 850, 1240), head_ang=0.22, flap=fl, out=o)
    elif i == 1:
        h = 3000 * (1 + 0.25 * v)
        x, y = thing().feet_for(540, 620, h)
        f = thing().draw(f, x, y, h, cam=None, armL=(-60, 900, 140, 1420, 1.0, 0.1), armR=(1140, 900, 940, 1420, 1.0, -0.1), head_ang=-0.20, flap=fl, out=o)
    else:
        h = 8200 * (1 + 0.30 * v)
        sx, sy = shake(t, 14)
        x, y = thing().feet_for(540 + sx, 800 + sy, h)
        f = thing().draw(f, x, y, h, cam=None, armL=(-420, 1800, 20 + 30 * fl, 1420 - 60 * v, 0.50, -1.15), armR=(1500, 1800, 1060 - 30 * fl, 1420 - 60 * v, 0.50, 1.15), head_ang=0.10 * math.sin(t * 31), flap=fl, out=o)
    C["_h"] = o
    f = sat(f, 1.1, 0.95)
    return np.clip(f * b * np.array([1.05, 1.0, 0.97], np.float32), 0, 255) + 40 * math.exp(-max(0, v) / 0.05)


def s_mad(t):
    """it only looks at its slippers"""
    T, P = C["T"], C["SP"]
    v = t - T["mad"]
    t2 = st(t)
    f, M = room(t, P["mad"][0], P["mad"][1], P["mad"][2] + 0.05 * v, 8.0)
    f, _ = big(f, M, P["thing"][0] + P["mad"][3], P["thing"][1], P["thing"][2], cam="low", head_ang=0.24 + 0.03 * math.sin(t2 * 3), lean=0.03, hipL=-0.05 + 0.05 * math.sin(t2 * 4), flap=0.25 * pulse(t2, [T["mad"] + 0.5]))
    f = day(f)
    return kid(f, P["kid2"][0], P["kid2"][1], P["kid2"][2], t, 0.03)


def s_never(t):
    S = C["STAMP"]
    f = table(t, dark=0.5)
    v = t - C["T"]["never"]
    for i, (yr, x, y, s, r) in enumerate((("2022", 350, 520, 0.56, -0.09), ("2023", 740, 830, 0.56, 0.07), ("2024", 370, 1130, 0.56, -0.04))):
        k = 1 - ease((t - C["T"]["never"] + 0.10 - 0.05 * i) / 0.14)
        f = put(f, card(yr, yr), x, y - 500 * k, s * (1 + 0.04 * v), r)
    return f


def s_now(t):
    """now it is in the photo: the print, closer on the four of them, then on the fifth"""
    v = t - C["P5"]
    f = table(t)
    cut, c5 = C["T"]["us"] - 0.07, C["C5"] - 0.03
    pp = C["_ph_five"] if "_ph_five" in C else (photo("five"), C["_ph_five"])[1]
    if t < cut:
        s = 0.93 + 0.03 * v
        x, y, rot = 540, 900 + 500 * (1 - back(min(1, v / 0.22))), 0.03
    elif t < c5:
        s, rot = 1.22 + 0.04 * (t - cut) + punch(t, cut, 0.06), -0.015
        x, y = 540, 1010
    else:
        s, rot = 2.05 + 0.10 * (t - c5) + punch(t, c5, 0.10), 0.0
        hx, hy = on_card("five", pp["thing"], 0, 0, s, rot)
        x, y = 540 - hx, 700 - hy
    f = put(f, card("five", "2025"), x, y, s, rot)
    C["_n5"] = [on_card("five", (pp[n][0], pp[n][1] - 24), x, y, s, rot) for n in NAMES] + [on_card("five", (pp["thing"][0] + 150, pp["thing"][1] + 50), x, y, s, rot)]
    return white(f, flashv(t, C["P5"], 1.0, 0.30))


def silhouette():
    """the shadow of a much bigger one with a camera"""
    def mk():
        z_ = np.zeros((H, W, 3), np.float32) + 255
        q = thing().draw(z_, 540, 3260, 3000, grade=(0, 0, 0), cam="face", scr=0.0, head_ang=0.05)
        return cv2.GaussianBlur(1 - q[..., 0] / 255, (0, 0), 7)
    return need("sil", mk)


def s_who(t):
    """the same picture, but live. something stands where the camera is"""
    T, P = C["T"], C["SP"]["photo"]
    v = t - T["who"]
    t2 = st(t)
    cx, cy, zz = P["live"]
    zz = zz * 1.0 + 0.03 * v
    cx, cy = clampc(cx, cy, zz * 0.985)
    M = matrix(cx, cy, zz, 0.2 * math.sin(t), 3 * math.sin(t * 1.7), 3 * math.cos(t * 1.3))
    f = warp(pic("LR"), M)
    S = C["SHD"]
    up = ease((t2 - S - 0.1) / 0.25)
    dr = C["DROP"]
    arms = hug(M, P["hug"], 0)
    jump = 0.006 * math.sin(t * 47) * up
    kw = dict(armL=arms[0], armR=arms[1], head_ang=P["head5"] * (1 - up) - 0.05 * up, lean=P["lean5"] + jump, off={"smile"} if t2 >= dr else None, neck=0.35 + 0.35 * up, stretch=P["kneel"])
    o = {}
    f, _ = big(f, M, *P["thing5"], cam=None, out=o, **kw)
    f = family(f, M, t2, pos=P["pos5"], lean=jump, hop=0.5 * pulse(t, [S + 0.05], 0.06, 0.05, 0.1))
    f, _ = big(f, M, *P["thing5"], sh=0, cam=None, parts=("hands",), **kw)
    f = day(f)
    if t2 >= dr:  # its paper smile falls down
        q, (tx, ty) = thing().scr["smile"]
        a = t - dr
        x, y = o["mouth"]
        f = paste(f, q, affine(o["s"] * (0.6 + 0.4 * abs(math.cos(a * 9))), o["s"], 0.5 * math.sin(a * 7), q.shape[1] / 2, q.shape[0] / 2, x + 60 * math.sin(a * 6), y + 260 * a + 500 * a * a), 1.0)
    if t > S:  # the shadow comes up over them
        u = ease((t - S) / 0.9)
        m = silhouette()
        Ms = np.float32([[1.0 + 0.15 * u, 0, -540 * 0.15 * u], [0, 1.0 + 0.15 * u, 1500 * (1 - u) - 150 * u]])
        sh = cv2.warpAffine(m, Ms, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if u > 0.99 else cv2.BORDER_CONSTANT)
        f = f * (1 - 0.56 * sh[..., None] * min(1, u * 1.5)) * (1 - 0.10 * u)
    return f


def s_v(t):
    """from down here: a bigger one"""
    T = C["T"]
    v = t - T["V"]
    f = need("dk", lambda: np.clip(cv2.GaussianBlur(warp(soft("LR", 10), matrix(0.5, 0.18, 1.7)), (0, 0), 6) * np.array((0.42, 0.34, 0.34), np.float32), 0, 255)).copy()
    h = 11500 * (1 + 0.10 * v)
    x, y = thing().feet_for(540, 900 - 40 * v, h)
    o = {}
    f = thing().draw(f, x, y, h, cam="face", scr=0.0, grade=(0.62, 0.52, 0.50), out=o, head_ang=0.03 * math.sin(t * 3), lean=0.0)
    lx, ly = o["lens"]
    s = o["s"]
    # five small people in the lens
    R = 50 * s
    q = need("lensp", lambda: cv2.resize(photo("after"), (420, 420), interpolation=cv2.INTER_AREA))
    M = affine(2.05 * R / 420, 2.05 * R / 420, 0.0, 210, 200, lx, ly)
    w_ = cv2.warpAffine(q, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = np.clip((R - np.sqrt((xx - lx) ** 2 + (yy - ly) ** 2)) / 10, 0, 1)[..., None] * 0.62
    f = f * (1 - a) + w_ * np.array((0.75, 0.62, 0.62), np.float32) * a
    pre = ease((t - T["END"] + 0.45) / 0.4)
    return glow(f, *o["flash"], 26 * s, 0.55 * pre)


def s_end(t):
    v = t - C["PF"]
    f = table(t)
    s = 0.90 + 0.015 * v
    f = put(f, card("after", "2025"), 540, 980 + 700 * (1 - back(min(1, max(0, v - 0.10) / 0.3))), s, -0.03)
    return white(f, flashv(t, C["PF"], 1.0, 0.40))


def shot(t):
    T = C["T"]
    if t >= C["PF"]:
        return s_end(t)
    for k, fn in (("V", s_v), ("who", s_who)):
        if t >= T[k] - 0.06:
            return fn(t)
    if t >= C["P5"]:
        return s_now(t)
    for k, fn in (("never", s_never), ("mad", s_mad), ("HUSS", s_huss), ("LOW", s_low), ("asked", s_asked), ("dont", s_mom)):
        if t >= T[k] - (0.06 if k != "HUSS" else 0.0):
            return fn(t)
    if t >= C["ZM"][1]:
        return s_ball(t)
    if t >= T["zoom"] - 0.06:
        return s_zoom(t)
    if t >= T["old"] - 0.06:
        return s_old(t)
    if t >= C["CAMT"]:
        return s_camera(t)
    if t >= T["timer"] - 0.06:
        return s_timer(t)
    if t >= C["QT"]:
        return s_q(t)
    if t >= C["P1"]:
        return s_four(t)
    return s_hook(t)


# ---------------- words on screen ----------------
HOT = {"photo", "ask", "took", "four", "timer", "old", "higher", "ornament", "zoomed", "asked", "mad", "never", "in", "five", "cheese"}
REDK = {"higher", "notimer", "smile", "five", "who", "V"}
POPS = [(-270, -420, 150), (270, 400, 120), (-260, -480, 165), (250, 430, 140), (-250, -740, 170), (200, 760, 210)]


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
            if k in ("M", "V"):
                txt = "“" + txt.replace(".", "").replace("!", "") + "”"
            h = any(w.lower().strip(".,?!…") in HOT for _, _, w, _ in g)
            text(c, txt, W / 2, C["SP"]["capy"].get(k, 1390), (104 if len(txt) < 15 else 86) * (1.25 if k == "V" else 1), (RED if k in REDK else YEL) if h or k in ("M", "V") else WHT, scale=0.8 + 0.2 * min(1, (t - g[0][0] + of(g)) / 0.08))
            break


def ring(c, x, y, r, a, k=1.0):
    """a red circle drawn by hand"""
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
    if t < C["P1"]:
        text(c, "IN THIS TOWN #13", W / 2, 150, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, max(0, (C["P1"] - t) / 0.15)))
    if C["P1"] <= t < C["QT"] and "_n4" in C:
        for i in range(4):
            x, y = C["_n4"][i]
            popt(c, str(i + 1), x, y - 40, 150, WHT if t < w("allin", 0) else YEL, t, C["FOUR"][i] if t < w("allin", 0) else w("allin", 0) + 0.05 * i)
        q = w("allin", 0)
    if C["QT"] <= t < T["timer"] - 0.06:
        popt(c, "SO WHO", W / 2, 760, 230, RED, t, C["QT"] + 0.02, -0.04)
        popt(c, "TOOK IT?", W / 2, 1000, 230, RED, t, C["QT"] + 0.22, -0.04)
    if T["timer"] - 0.06 <= t < C["CAMT"]:
        t0 = w("timer", 4)
        if t >= t0:
            B = C["SP"]["bub"]
            bubble(c, B[0], B[1], back((t - t0) / 0.15), "THE TIMER!", (B[2], B[3]), 118)
    if C["CAMT"] <= t < T["old"] - 0.06:
        popt(c, "NO TIMER", W / 2, 330, 190, RED, t, C["NOT"], -0.05)
    if C["OLD"][0] <= t < T["zoom"] - 0.06 and "_old" in C:
        i, t0 = C["_old"]
        tx = YEARS[i][1]
        popt(c, tx, W / 2, 235, (140, 160, 190)[i], (WHT, YEL, RED)[i], t, t0 + 0.12, -0.03)
        n = i + 1  # one arrow more every year
        for j in range(n):
            if t >= t0 + 0.16 + 0.06 * j:
                arrow(c, 950 - 95 * j, 1560, 950 - 95 * j, 1560 - (130 + 60 * i), (WHT, YEL, RED)[i])
    if T["zoom"] - 0.06 <= t < C["ZM"][1] and "_orn" in C:
        x, y, r = C["_orn"]
        if t < C["ZM"][0]:
            ring(c, x, y, max(70, r), 1.0, (t - T["zoom"] - 0.15) / 0.3 if t > T["zoom"] + 0.15 else 0)
        else:
            popt(c, "ZOOM", 300, 300, 150, YEL, t, C["ZM"][0], -0.08)
    if C["ZM"][1] <= t < C["B1"][0] - 0.05:
        popt(c, "ZOOM", 790, 340, 170, YEL, t, C["ZM"][1], 0.07)
        popt(c, "ZOOOOM", W / 2, 1500, 190, RED, t, C["ZM"][2], -0.03)
    for k, ht in enumerate(C["B1"]):
        a = t - ht
        if 0 <= a < 0.7 and t < T["smile"] - 0.06:
            px, py = ((260, 470), (820, 620), (300, 1250))[k]
            text(c, "HUSS", px, py, (130, 150, 185)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    if T["LOW"] <= t < T["HUSS"]:
        if t < C["LOW0"]:
            pass
        elif "_face" in C:
            o = C["_face"]
            L = C["LAB"]
            for i, (tx, p, x, y) in enumerate((("MOM'S EYE", o["eyes"][0], 285, 330), ("DAD'S EYE", o["eyes"][1], 795, 420), ("MY SMILE", o["mouth"], 300, 1330))):
                if t >= L[i]:
                    dx, dy = p[0] - x, p[1] - y
                    d = math.hypot(dx, dy)
                    e = 150 if i < 2 else 190
                    arrow(c, x + dx * 0.18, y + dy * 0.18 + (30 if i < 2 else -30), p[0] - dx / d * e, p[1] - dy / d * e)
                    popt(c, tx, x, y, 92 if i < 2 else 104, WHT if i < 2 else RED, t, L[i], (-0.05, 0.05, -0.03)[i])
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.6 and T["HUSS"] <= t < T["mad"] - 0.08:
            dx, dy, sz = POPS[k % 6]
            text(c, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15), alpha=1.0 if a < 0.4 else max(0, (0.6 - a) / 0.2))
    if T["never"] - 0.06 <= t < C["P5"]:
        for i, (x, y, r) in enumerate(((390, 470, -0.14), (720, 800, 0.10), (400, 1100, -0.10))):
            popt(c, "NOT IN IT", x, y, 104, RED, t, C["STAMP"][i], r)
    if T["us"] - 0.06 <= t < T["who"] - 0.06 and "_n5" in C:
        for i in range(4 if t < C["C5"] - 0.03 else 0):
            x, y = C["_n5"][i]
            popt(c, str(i + 1), x, y - 30, 130, WHT, t, C["US"][i])
        x, y = C["_n5"][4]
        popt(c, "5", min(930, x + 60), max(330, y), 300, RED, t, C["C5"])
    if t >= C["PF"] + 0.30:
        P = C["PF"]
        popt(c, "IS EVERYONE", W / 2, 215, 132, YEL, t, P + 0.32, -0.02)
        popt(c, "IN YOUR PHOTO?", W / 2, 350, 132, YEL, t, P + 0.42, -0.02)
        popt(c, "YES", 270, 1640, 170, WHT, t, P + 0.75, -0.06)
        popt(c, "NO", 810, 1640, 170, RED, t, P + 0.90, 0.06)
        if t > P + 1.1:
            text(c, "IN THIS TOWN #13", W / 2, 1800, 60, WHT, alpha=min(1, (t - P - 1.1) / 0.2))
    elif not (T["HUSS"] <= t < T["mad"] - 0.05) and not (C["QT"] <= t < T["timer"] - 0.06):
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
    elif mode == "prof":
        import time
        for x in argv[3].split(","):
            frame(int(float(x) * FPS_))
            a = time.time()
            for k in range(1, 4):
                frame(int(float(x) * FPS_) + k)
            print(x, round((time.time() - a) / 3, 2), "s per frame")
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
