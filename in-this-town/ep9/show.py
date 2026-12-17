"""In This Town #9 "The Last Present": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~3 s.
wrap.py = the wrapped ones, people.py = the kid who talks to us, engine25.py = camera, grain, captions."""
import json, math, os, subprocess
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from people import Face
from tree import affine, paste, prem
from wrap import Wrapped, Thing, Head, limb, hand, hole, EYEPOS

C, A = {}, {}
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get("IMGDIR", os.path.join(HERE, "img"))
MSK = os.environ.get("MASKDIR", os.path.join(HERE, "masks"))
FPS_ = 30
DAY, NITE, LAMP = (1.02, 1.02, 1.04), (0.70, 0.60, 0.56), (0.80, 0.93, 1.06)  # BGR light on the paper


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


def thing():
    return need("thing", lambda: Thing("thing", "A"))


def head(look="thing"):
    return need("head_" + look, lambda: Head(look))


def fam(n):
    return need("w_" + n, lambda: Wrapped(*{"dad": ("dad", "A"), "mom": ("mom", "B"), "kid": ("kid", "A"), "sis": ("sis", "B")}[n]))


def cam(cx, cy, zz, t, a=1.0, seed=0.0, dx=0.0, dy=0.0):
    s = seed
    hx, hy = a * (6 * math.sin(t * 1.7 + s) + 3 * math.sin(t * 3.9 + s * 2)), a * (5 * math.cos(t * 1.3 + s) + 3 * math.sin(t * 3.1 + s))
    cx, cy = clampc(cx, cy, zz * 0.985)
    return matrix(cx, cy, zz, a * 0.35 * math.sin(t * 1.1 + s), hx + dx, hy + dy)


def at(M, x, y):
    return M[0, 0] * x * SW + M[0, 1] * y * SH + M[0, 2], M[1, 0] * x * SW + M[1, 1] * y * SH + M[1, 2], math.hypot(M[0, 0], M[0, 1])


def st(t, n=12):
    """stop motion: the paper ones move on 12 pictures a second"""
    return math.floor(t * n + 1e-6) / n


def pulse(t, ts, up=0.16, hold=0.10, down=0.22):
    """breath curve 0..1 at each time"""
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


def stand(f, M, fig, gx, gy, ht, grade=DAY, sh=0.5, hop=0.0, **k):
    """feet on the picture point (gx, gy), ht in picture heights"""
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    if sh:
        f = shadow(f, x + 0.04 * h, y, 0.19 * h, 0.022 * h, sh)
        f = shadow(f, x, y - 0.004 * h, 0.095 * h, 0.012 * h, min(0.9, sh * 1.5))
    return fig.draw(f, x, y - hop * h, h, grade=grade, **k), (x, y, h)


def sat(f, k=1.15, g=1.0, mul=(1, 1, 1)):
    q = np.clip(f / 255, 0, 1) ** g
    lum = q.mean(2, keepdims=True)
    return 255 * np.clip((lum + (q - lum) * k) * np.array(mul, np.float32), 0, 1)


def draw(f, fn):
    """cairo on top of a float frame, with alpha"""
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
    return who("K_talk").draw(f, X + 5 * math.sin(t * 1.9), Y + 4 * math.sin(t * 2.3) - 9 * m, s, ang + 0.016 * math.sin(t * 1.6) + 0.02 * m * math.sin(t * 5), np.array(grade, np.float32), **k)


def boxes():
    """the four normal presents (cut_boxes.py)"""
    return need("boxes", lambda: [(prem(q), q.shape[1], q.shape[0]) for q in (cv2.imread(os.path.join(MSK, f"box{i}.png"), -1) for i in range(4))])


def box(f, M, i, gx, gy, w, hop=0.0, squash=1.0, grade=DAY):
    q, bw, bh = boxes()[i]
    x, y, z = at(M, gx, gy)
    s = w * SW * z / bw
    f = shadow(f, x + 0.1 * s * bw, y - 4, 0.55 * s * bw, 0.07 * s * bw, 0.45 * max(0.2, 1 - hop * 4))
    return paste(f, q, affine(s, s * squash, 0, bw / 2, bh - 3, X=x, Y=y - hop * SH * z), 1.0, np.array(grade, np.float32))


def punch(t, t0, a=0.10, d=0.16):
    """quick zoom-in that settles"""
    return a * (1 - ease((t - t0) / d)) if t >= t0 else 0.0


# ---------------- the room by day ----------------
def room(t, cx, cy, zz, seed=0.0, a=1.0):
    M = cam(cx, cy, zz, t, a, seed)
    return warp(pic("LR2"), M), M


def day(f):
    return sat(f, *C["SP"]["day"])


def allbox(f, M, hops=(0, 0, 0, 0), which=(0, 1, 2, 3)):
    for i in which:
        gx, gy, w = C["SP"]["boxpos"][i]
        f = box(f, M, i, gx, gy, w, hops[i])
    return f


def s_hook(t):
    T, P = C["T"], C["SP"]
    v, t2 = t, st(t)
    z = 0.90 + 0.05 * ease(v / 2.0)
    open_ = C["word"]("rule", 6)
    cx, cy = 0.5, 0.52
    if t >= open_ - 0.04:  # "open": snap to the thing
        u = ease((t - open_ + 0.04) / 0.14)
        z, cx, cy = z + (1.36 - z) * u + 0.05 * (t - open_), 0.5 + (P["thing"][0] - 0.5) * 0.8 * u, 0.52 - 0.10 * u
    f, M = room(t, cx, cy, z, a=1.0)
    f = allbox(f, M, which=(0, 1))
    nod = -0.020 * back((t2 - C["TILT"][0]) / 0.25) if t2 >= C["TILT"][0] else 0.0
    if t2 >= C["TILT"][1]:
        nod += 0.020 * back((t2 - C["TILT"][1]) / 0.2)
    f, _ = stand(f, M, thing(), *P["thing"], nod=nod, lean=0.010 * math.sin(t2 * 2.0) - (0.03 if nod < 0 else 0.0) * ease((t2 - 0.42) / 0.3), suck=0.75 * pulse(t2, [0.5, 1.35, 2.2, 3.0, 3.8]), puff=0.03 * math.sin(t2 * 7))
    f = allbox(f, M, which=(2, 3))
    f = day(f)
    if t < open_ + 0.06:
        dx = 900 * ease((t - open_ + 0.06) / 0.12)
        f = kid(f, P["kid"][0] - dx, P["kid"][1], P["kid"][2], t, wide=0.5)
    return f


def s_reason(t):
    T = C["T"]
    v, t2 = t - T["reason"], st(t)
    cut = C["word"]("reason", 3)
    if t < cut:
        f = warp(soft("LR2"), cam(0.55, 0.40, 1.5 + 0.1 * v, t, 1.0, 1.0))
        f = head().put(f, 540, 760, 1.22 + 0.10 * v + punch(t, T["reason"], 0.25), 0.02 * math.sin(t2 * 2), DAY, suck=pulse(t2, C["SUCK0"][:1]), nod=0.004 * math.sin(t2 * 5))
        return day(f)
    u = ease((t - cut) / 0.75)  # up along the tape, from the feet to the bow
    f = warp(soft("LR2", 8), cam(0.55, 0.60 - 0.22 * u, 1.55, t, 1.0, 1.0))
    h = 3300
    f = thing().draw(f, 540, 1560 + (h - 1560 + 560) * u, h, 0.0, grade=DAY, suck=pulse(t2, C["SUCK0"][1:]))
    return day(f)


FACES = ["D_socks", "M_candle", "G_ham", "K_deo"]


def s_four(t):
    T = C["T"]
    f = np.full((H, W, 3), (46, 40, 190), np.float32)
    for i, n in enumerate(FACES):
        u = (t - C["FOUR"][i]) / 0.12
        if u <= 0:
            continue
        k = back(u)
        x0, y0 = (i % 2) * W // 2, (i // 2) * H // 2
        cx, cy, z = C["SP"]["face"][n]
        M = matrix(cx, cy, z * (1 + 0.05 * (t - T["four"])) * (1.25 - 0.25 * k))
        M[0, 2] += x0 - W / 4
        M[1, 2] += y0 - H / 4
        q = cv2.warpAffine(pic(n), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        f[y0 + 5:y0 + H // 2 - 5, x0 + 5:x0 + W // 2 - 5] = q[y0 + 5:y0 + H // 2 - 5, x0 + 5:x0 + W // 2 - 5]
    return sat(f, 1.2, 0.9)


def s_five(t):
    T, P, F = C["T"], C["SP"], C["FIVE"]
    f, M = room(t, 0.5, 0.56 - 0.02 * ease((t - F[4]) / 0.3), 0.90 + 0.02 * (t - T["five"]) + 0.07 * back((t - F[4]) / 0.16) * (t >= F[4]), 2.0)
    hops = [0.035 * max(0, math.sin(min(1, max(0, (t - F[i]) / 0.22)) * math.pi)) for i in range(4)]
    f = allbox(f, M, hops, (0, 1))
    t2 = st(t)
    hop = 0.035 * max(0, math.sin(min(1, max(0, (t2 - F[4]) / 0.25)) * math.pi))
    f, (x, y, h) = stand(f, M, thing(), *P["thing"], hop=hop, nod=0.018 * ease((t2 - F[4] - 0.15) / 0.2), suck=pulse(t2, [F[4] + 0.45]))
    f = allbox(f, M, hops, (2, 3))
    C["_m5"] = [(at(M, P["boxpos"][i][0], 0)[0], at(M, 0, P["boxpos"][i][1])[1] - 0.50 * P["boxpos"][i][2] * SW * at(M, 0, 0)[2]) for i in range(4)] + [(min(955, x + 0.235 * h), y - 0.88 * h)]
    return day(f)


def s_open(t):
    i = max([0] + [j for j in range(4) if t >= C["OPEN"][j] - 0.10])
    n, t0 = FACES[i], C["OPEN"][i] - 0.10
    cx, cy, z = C["SP"]["full"][n]
    v = t - t0
    M = cam(cx, cy, z + 0.07 * v + punch(t, t0, 0.22, 0.14), t, 1.0, i)
    f = sat(warp(pic(n), M), *C["SP"]["opg"])
    if i == 3 and v > 0.75:
        f = sat(f, 1.0 - 0.75 * ease((v - 0.75) / 0.2), 1.0)
    else:  # scraps of paper fly
        r = np.random.default_rng(40 + i)
        cols = [(50, 60, 230), (80, 170, 60), (180, 120, 255), (40, 190, 255)]
        for k in range(16):
            a, sp = r.uniform(-2.6, -0.5), r.uniform(500, 1500)
            x, y = 540 + math.cos(a) * sp * v + r.uniform(-120, 120), 1250 + math.sin(a) * sp * v + 1500 * v * v
            rr, an = r.uniform(18, 46), r.uniform(0, 6) + v * r.uniform(-9, 9)
            p = np.array([[math.cos(an + q) * rr * r.uniform(0.7, 1.2), math.sin(an + q) * rr * 0.6] for q in (0, 1.6, 3.0, 4.6)]) + (x, y)
            cv2.fillPoly(f, [p.astype(np.int32)], cols[(k + i) % 4], cv2.LINE_AA)
    return f


def s_last(t):
    T, P = C["T"], C["SP"]
    tall = C["word"]("last", 4)
    u = ease((t - tall + 0.10) / 0.55)
    t2 = st(t)
    zz = 1.42 - 0.50 * u + 0.02 * (t - T["last"])
    f, M = room(t, 0.5 + 0.06 * (1 - u), 0.70 - 0.20 * u, zz, 3.0)
    f, (x, y, h) = stand(f, M, thing(), P["thing"][0] + 0.02, P["thing"][1], P["thing"][2] * 1.06, nod=-0.02 * ease((t2 - tall - 0.5) / 0.3), lean=-0.025 * ease((t2 - tall - 0.4) / 0.4))
    f = day(f)
    q = need("dadcut", lambda: prem(np.dstack([imread(IMG, "D_socks"), cv2.imread(os.path.join(MSK, "D_socks.png"), 0)])))
    s, px, py, tx, ty = P["dad"]
    f = paste(f, q, affine(s, s, 0.01 * math.sin(t * 2), px, py, tx - 40 * (1 - u), ty + 60 * (1 - u)), 1.0)
    C["_last"] = (x, y - h * 1.0, u)
    return f


def s_breath(t):
    T = C["T"]
    t2, v = st(t), t - T["breath"]
    S = C["B1"]
    s = 1.05 + 0.08 * v + punch(t, T["breath"], 0.2)
    for j, b in enumerate(S):
        if t >= b - 0.03:
            s = (1.45, 1.9, 2.35)[j] + 0.25 * (t - b)
    f = warp(soft("LR2"), cam(0.55, 0.40, 1.6, t, 1.0, 1.0))
    f = day(f)
    k = ease(v / 0.8)
    f = f * (1 - 0.30 * k) * np.array([1 + 0.12 * k, 1, 1 - 0.14 * k], np.float32)
    g = [a + (b - a) * k for a, b in zip(DAY, (0.96, 0.86, 0.84))]
    return head().put(f, 540, 800, s, 0.015 * math.sin(t2 * 2), g, y=0.085 + 0.012 * ease((s - 1.2) / 1.0), suck=max(pulse(t2, [C["word"]("breath", 3)] + S[:2], 0.14, 0.10, 0.20), pulse(t2, S[2:], 0.16, 0.38, 0.14)), nod=0.003 * math.sin(t2 * 23) * k)


def s_pan(t):
    """breakfast: it stands behind them, closer in every cut"""
    P, K = C["SP"]["pan"], C["CLOSE"]
    i = max([0] + [j for j in range(4) if t >= K[j] - 0.02])
    x, y, ht, ang, nod = P["it"][i]
    t2 = st(t)
    cx, cy, z = P["c"][i]
    M = cam(cx, cy, z + 0.05 * (t - K[i]) + punch(t, K[i], 0.06), t, 1.0, 5.0)
    f = warp(pic("F_pan"), M)
    X, Y, zz = at(M, x, y)
    f = thing().draw(f, X, Y, ht * SH * zz, ang, grade=P["grade"], nod=nod, lean=0.006 * math.sin(t2 * 3), suck=pulse(t2, [K[i] + 0.25, K[i] + 0.85]))
    m = need("panm", lambda: loadm(MSK, "F_pan"))
    a = warp(m, M)[..., None]
    f = f * (1 - a) + warp(pic("F_pan"), M) * a
    return sat(f, *C["SP"]["opg"])


# ---------------- that night ----------------
def nroom(t, cx, cy, zz, seed=0.0, a=1.0, b=0):
    M = cam(cx, cy, zz, t, a, seed)
    return warp(soft("LR2n", b) if b else pic("LR2n"), M), M


def nite(f):
    """moon from the left, the tree's warm lights from the right, the rest falls away"""
    g = need("nl", lambda: np.dstack([0.62 + 0.62 * np.exp(-((xx - 180) / 420) ** 2 - ((yy - 640) / 620) ** 2) + c_ * np.exp(-((xx - 960) / 330) ** 2 - ((yy - 760) / 520) ** 2) for c_ in (0.02, 0.28, 0.70)]).astype(np.float32))
    return sat(f * g, *C["SP"]["nite"])


def tapestrip(f, x, y, s, an, peel):
    """a strip of sticky tape on its forehead, peeled from the right"""
    def fn(c):
        c.translate(x, y), c.rotate(an)
        L, w = 230 * s, 62 * s
        cut = L * (1 - peel)
        for (x0, x1, up) in ((0, cut, 0), (cut, cut + (L - cut) * 0.72, 1)):
            if x1 - x0 < 2:
                continue
            k = 0.95 * (x1 - x0)
            c.move_to(x0, -w / 2)
            if up:
                c.curve_to(x0 + k * 0.5, -w / 2 - k * 0.1, x0 + k * 0.8, -w / 2 - k * 0.5, x0 + k * 0.75, -w / 2 - k * 1.0)
                c.line_to(x0 + k * 0.75 + w * 0.35, w / 2 - k * 1.0)
                c.curve_to(x0 + k * 0.85 + w * 0.3, w / 2 - k * 0.4, x0 + k * 0.5, w / 2 - k * 0.05, x0, w / 2)
            else:
                c.line_to(x1, -w / 2), c.line_to(x1, w / 2), c.line_to(x0, w / 2)
            c.close_path()
            c.set_source_rgba(0.86, 0.90, 0.93, 0.62 if up else 0.40), c.fill_preserve()
            c.set_source_rgba(1, 1, 1, 0.75), c.set_line_width(3 * s), c.stroke()
    return draw(f, fn)


def s_peel(t):
    T = C["T"]
    t2 = st(t)
    c1 = C["word"]("peel", 2) - 0.04
    if t < c1:
        f, M = nroom(t, 0.5, 0.54, 0.92 + 0.05 * (t - T["peel"]), 6.0)
        f, _ = stand(f, M, thing(), *C["SP"]["thing"], grade=NITE, sh=0.6, nod=0.006 * math.sin(t2 * 2), suck=0.8 * pulse(t2, [T["peel"] + 0.2]))
        return nite(f)
    if t < T["one"] - 0.04:
        f, _ = nroom(t, 0.55, 0.42, 1.5, 6.0, b=14)
        pe = min(1.0, max(0.0, (t - C["word"]("peel", 3)) / (C["END"]["peel"] - C["word"]("peel", 3) - 0.05)))
        s = 1.35 + 0.12 * (t - c1)
        f = head().put(f, 540, 820, s, 0.0, NITE, nod=0.002 * math.sin(t2 * 20))
        hx, hy = 540 + (EYEPOS[0] - 0.026) * 4300 * s, 820 + (EYEPOS[1] - 0.085) * 4300 * s
        f = nite(f)
        return tapestrip(f, hx, hy, s, -0.10, pe)
    M = cam(*C["SP"]["full"]["K_night"], t, 1.0, 7.0)
    M2 = cam(C["SP"]["full"]["K_night"][0], C["SP"]["full"]["K_night"][1], C["SP"]["full"]["K_night"][2] + 0.10 * (t - T["one"]) + punch(t, T["one"] - 0.04, 0.15), t, 1.0, 7.0)
    return sat(warp(pic("K_night"), M2), 1.15, 0.80)


def eyeat(t):
    """where its eye looks, lids, pupil over the whole story"""
    T, E = C["T"], C["EYE"]
    if t < T["tag"]:
        v = t - E
        lk = (-0.8, 0.1) if v < 0.42 else (0.85, -0.1) if v < 0.66 else (0.0, 0.05)
        lid = max(0.0, 1 - v / 0.14) if v < 0.36 else max(0.0, 1 - abs(v - 0.42) / 0.06) if v < 0.5 else max(0.0, 1 - abs(v - 0.66) / 0.06)
        return dict(look=lk, lid=min(1, lid), pupil=1.35 if v < 0.72 else 0.8)
    if t < T["HUSS"]:
        v = t - C["END"]["G"]
        if v < 0.06:
            return dict(look=(0.75 * math.sin(t * 2.1), 0.35 * math.sin(t * 1.3)), lid=blinkt(t, 1.7), pupil=1.4)
        return dict(look=(0.0, 0.25), lid=0.0, pupil=1.4 - 0.8 * ease((v - 0.06) / 0.2))
    return dict(look=(0.0, 0.0), lid=0.0, pupil=0.55)


def s_rip(t):
    T = C["T"]
    t2 = st(t)
    f, _ = nroom(t, 0.55, 0.42, 1.5, 6.0, b=14)
    v = t - C["RT"]
    op = ease((t - C["RT"] - 0.10) / 0.30)
    H_ = head()
    H_.tear = dict(open_=op, **eyeat(t2)) if op > 0 else None
    s = 1.55 + 0.35 * ease((t - C["EYE"]) / 1.0)
    dx, dy = shake(t, 10 * max(0, 1 - abs(v - 0.3) / 0.3))
    f = H_.put(f, 540 - 60 + dx, 840 + dy, s, 0.0, NITE, nod=0.003 * math.sin(t2 * 17))
    H_.tear = None
    return nite(f)


# ---------------- the tag ----------------
def tagshape(c, w, h):
    c.move_to(-w / 2 + h * 0.28, -h / 2), c.line_to(w / 2, -h / 2), c.line_to(w / 2, h / 2), c.line_to(-w / 2 + h * 0.28, h / 2), c.line_to(-w / 2, h * 0.18), c.line_to(-w / 2, -h * 0.18), c.close_path()


def tag(f, x, y, s, an, sx, lines, t):
    """a paper tag; lines = [(text, size, dy, colour, time it starts)], handwriting font"""
    w, h = 900, 520

    def fn(c):
        c.translate(x, y), c.rotate(an), c.scale(s * max(0.02, abs(sx)), s)
        c.save(), c.translate(16, 22), tagshape(c, w, h), c.set_source_rgba(0, 0, 0, 0.35), c.fill(), c.restore()
        tagshape(c, w, h)
        g = cairo.LinearGradient(-w / 2, -h / 2, w / 2, h / 2)
        g.add_color_stop_rgb(0, 0.99, 0.95, 0.85), g.add_color_stop_rgb(1, 0.90, 0.80, 0.63)
        c.set_source(g), c.fill_preserve()
        c.set_source_rgb(0.62, 0.10, 0.10), c.set_line_width(5), c.stroke()
        c.save(), c.scale(0.955, 0.92), tagshape(c, w, h), c.set_source_rgba(0.75, 0.14, 0.12, 0.85), c.set_line_width(4), c.set_dash([16, 11]), c.stroke(), c.restore()
        c.set_source_rgb(0.75, 0.55, 0.12), c.arc(-w / 2 + 62, 0, 25, 0, 7), c.fill()
        c.set_source_rgb(0.10, 0.07, 0.10), c.arc(-w / 2 + 62, 0, 15, 0, 7), c.fill()
        c.select_font_face(C["SP"]["hand"], cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        for tx, sz, dy, col, t0 in lines:
            c.set_font_size(sz)
            e = c.text_extents(tx)
            k = min(1.0, (w - 190) / e[4])
            u = ease((t - t0) / 0.10) if t0 is not None else 1.0
            if u <= 0:
                continue
            c.save(), c.translate(48, dy), c.rotate(-0.02), c.scale(k, k)
            c.move_to(-e[4] / 2 - e[0], 0), c.set_source_rgba(*col, u), c.text_path(tx), c.fill_preserve(), c.set_line_width(1.6), c.stroke()
            c.restore()
    return draw(f, fn)


def string(f, x0, y0, x1, y1):
    def fn(c):
        for lw, col in ((16, (0.35, 0.22, 0.02)), (10, (0.98, 0.74, 0.10))):
            c.move_to(x0, y0), c.curve_to(x0 - 40, (y0 + y1) / 2, x1 - 60, y1 - 60, x1, y1), c.set_source_rgb(*col), c.set_line_width(lw), c.stroke()
    return draw(f, fn)


INK = (0.12, 0.10, 0.34)


def s_tag(t):
    """four cuts: the tag comes up / closer: from Grandma / the other side / the eye behind it, searching"""
    T, w = C["T"], C["word"]
    t2 = st(t)
    c2, c3, c4 = T["gram"] - 0.04, T["G"] - 0.10, w("G", 4) - 0.03
    ph = 0 if t < c2 else 1 if t < c3 else 2 if t < c4 else 3
    t0 = (T["tag"], c2, c3, c4)[ph]
    v = t - t0
    u = ease((t - T["tag"]) / 0.5)
    f, _ = nroom(t, 0.55, 0.42, 1.5, 6.0, b=14)
    H_ = head()
    H_.tear = dict(open_=1.0, **eyeat(t2))
    hs, hx, hy = ((1.05 + 0.10 * u, 540, 640 - 90 * u), (1.30, 560, 470), (1.12, 520, 610), (2.05, 540 - EYEPOS[0] * 4300 * 2.05, 600 - (EYEPOS[1] - 0.085) * 4300 * 2.05))[ph]
    hs += 0.05 * v
    f = H_.put(f, hx, hy, hs, 0.01 * math.sin(t2 * 2), NITE, nod=0.003 * math.sin(t2 * 3), suck=0.7 * pulse(t2, [T["gram"] + 0.5, T["G"] + 1.0]))
    H_.tear = None
    f = nite(f)
    k = (u, 1.0, 1.0, 0.0)[ph]  # the face behind is soft while we read, sharp in the last cut
    if k > 0.02:
        q = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 0.3 + 2.4 * k), (W, H))
        f = f * (1 - k) + q * k
    an = (-0.05, 0.04, -0.04, 0.03)[ph] + 0.04 * math.sin(t * 2.4)
    ty = (1180 + 220 * (1 - u), 1010, 1120, 1480)[ph]
    s = ((0.62 + 0.46 * u), 1.30, 1.16, 0.98)[ph] + 0.05 * v + punch(t, t0, 0.10) * (ph > 0)
    if ph < 3:
        f = string(f, 470, (820 - 60 * u, 560, 720)[ph], 540 - 380 * s, ty)
    if ph < 2:
        lines, sx = [("from:", 92, -70, INK, None), ("Grandma", 190, 110, (0.70, 0.08, 0.10), None)], 1 - ease((t - c3 + 0.10) / 0.10)
    else:
        lines = [("It can't see you", 112, -92, INK, w("G", 0)), ("through the paper.", 112, 34, (0.70, 0.08, 0.10), w("G", 4)), ("love, Grandma", 80, 158, INK, w("G", 7))]
        sx = ease((t - c3) / 0.10) if ph == 2 else 1.0
    return tag(f, 540 + 8 * math.sin(t * 1.9), ty, s, an, sx, lines, t)


# ---------------- it gets out ----------------
def burst(f, t, t0):
    """two dark arms out of the paper, at us"""
    u = back((t - t0) / 0.20)
    j = 12 * math.sin(t * 50)
    f = draw(f, lambda c: [hole(c, 540 + sd * 270, 1180, 135 * min(1, u + 0.3), eye=False, ry=1.15) for sd in (-1, 1)])
    for sd in (-1, 1):
        hx, hy = 540 + sd * (250 + 90 * u) + j, 1180 + 400 * u
        f = limb(f, [(540 + sd * 270, 1180), (540 + sd * (270 + 170 * u), 1200 + 190 * u), (hx, hy)], 62, 80)
        f = hand(f, hx, hy, -math.pi / 2 - sd * 0.10 + 0.05 * math.sin(t * 23 + sd), 620 * u + 80, spread=0.26, curl=0.20, side=sd, grow=1.35)
    return f


def s_huss(t):
    T, Z = C["T"], C["HUSS"]
    t2 = st(t, 15)
    H_ = head()
    if t < Z[2] - 0.03:
        f, _ = nroom(t, 0.55, 0.42, 1.8, 6.0, b=14)
        k = 0 if t < Z[1] - 0.03 else 1
        s = (3.1, 4.6)[k] + 0.6 * (t - Z[k])
        H_.tear = dict(open_=1.0 + 0.12 * k, **eyeat(t))
        sx, sy = shake(t, 9)
        f = H_.put(f, 540 - EYEPOS[0] * 4300 * s + sx, 830 - (EYEPOS[1] - 0.085) * 4300 * s + sy, s, 0.0, NITE)
        H_.tear = None
        return nite(f)
    if t < Z[4] - 0.03:
        sx, sy = shake(t, 8)
        v = t - Z[2]
        f, _ = nroom(t, 0.55, 0.42, 1.5 + 0.2 * v, 8.0, b=14)
        k = 1.36 + 0.55 * v + punch(t, Z[2] - 0.03, 0.25)
        f = kid(f, 540 + sx, 850 + 400 * k + sy, k, t, 0.02 * math.sin(t * 29), (0.84, 0.86, 0.92), talk=False, mouth=0.98 + 0.10 * math.sin(t * 40), lid=0.0, wide=1.0)
        return nite(f)
    v = t - Z[4]
    sx, sy = shake(t, 16)
    f, _ = nroom(t, 0.55, 0.45, 1.2 + 0.5 * v, 6.0, b=8)
    H_.tear = dict(open_=1.25, **eyeat(t))
    f = H_.put(f, 540 + sx, 560 + sy, 1.22 + 0.8 * v, 0.05 * math.sin(t * 31), NITE, suck=1.0 if int(t * 12) % 2 else 0.3)
    H_.tear = None
    f = nite(f)
    f = burst(f, t, Z[4] - 0.02)
    r = np.random.default_rng(77)  # blue paper everywhere
    for k in range(34):
        a, sp, rr = r.uniform(0, 6.28), r.uniform(300, 1500), r.uniform(16, 60)
        an = r.uniform(0, 6) + v * r.uniform(-12, 12)
        x, y = 540 + math.cos(a) * sp * v * 1.6, 1000 + math.sin(a) * sp * v * 1.6 + 600 * v * v
        p = np.array([[math.cos(an + q) * rr * r.uniform(0.7, 1.3), math.sin(an + q) * rr * 0.6] for q in (0, 1.5, 3.1, 4.5)]) + (x, y)
        cv2.fillPoly(f, [p.astype(np.int32)], (205, 112, 40) if k % 4 else (235, 232, 226), cv2.LINE_AA)
    return f


# ---------------- so we are the ones in paper ----------------
LINEUP = [("dad", 0.205, 0.800, 0.540, False), ("mom", 0.415, 0.808, 0.480, True), ("kid", 0.605, 0.815, 0.430, False), ("sis", 0.775, 0.820, 0.335, True)]


def lineup(f, M, t2, t0s, peek=None, grade=DAY):
    for i, (n, gx, gy, ht, fl) in enumerate(LINEUP):
        u = back((t2 - t0s[i]) / 0.18)
        if t2 < t0s[i]:
            continue
        sway = 0.012 * math.sin(t2 * 3 + i * 1.7)
        f, _ = stand(f, M, fam(n), gx, gy, ht * (0.55 + 0.45 * u), grade, lean=sway, flip=fl, hop=0.02 * abs(math.sin(t2 * 5 + i)), suck=0.5 * pulse(t2, [t0s[i] + 0.5 + 0.13 * i]))
    return f


def s_paper(t):
    T, w = C["T"], C["word"]
    t2 = st(t)
    inpaper = w("paper", 5)
    if t < inpaper - 0.02:  # his head sticks out, they wrap him from below
        f = day(warp(soft("LR2", 10), cam(0.52, 0.45, 1.25 + 0.05 * (t - T["paper"]), t, 1.0, 9.0)))
        v = t - T["paper"] + 0.06
        k = 1.0 + 0.04 * v
        y0 = 1190 + 1000 * (1 - ease(v / 0.42))  # the paper comes up to his chin
        f = kid(f, 540, 1262, 1.04 * k, t, wide=0.4)
        fig = fam("kid")
        o = fig.pose(lean=0.004 * math.sin(t2 * 6))
        o = o * np.clip((fig.v - 0.150 + 0.004 * np.sin(fig.xx / 9.0)) * fig.S / 2.5, 0, 1)[..., None]
        sc = 3000 * k / fig.S
        return paste(f, o, affine(sc, sc, 0.010 * math.sin(t2 * 4), fig.cx, fig.top + 0.16 * fig.S, 540, y0), 1.0, np.array(DAY, np.float32) * 1.05)
    f, M = room(t, 0.5, 0.60, 0.93 + 0.05 * (t - inpaper) + punch(t, inpaper - 0.02, 0.12), 9.0)
    f = lineup(f, M, t2, [inpaper - 0.12 + 0.12 * i for i in range(4)])
    return day(f)


def s_mom(t):
    T, w = C["T"], C["word"]
    cut = w("mom", 3) - 0.04
    if t < cut:
        n = C["SP"]["full"]["M_tape"]
        return sat(warp(pic("M_tape"), cam(n[0], n[1], n[2] + 0.12 * (t - T["mom"]) + punch(t, T["mom"], 0.15), t, 1.0, 10.0)), *C["SP"]["opg"])
    f, M = room(t, 0.60, 0.68, 1.50 - 0.18 * ease((t - cut) / 0.6), 9.0)
    f = lineup(f, M, st(t), [0] * 4)
    f = day(f)
    for j, t0 in enumerate(C["TAPE"][1:]):
        if t >= t0:
            x, y, z = at(M, (0.605, 0.775)[j], (0.665, 0.715)[j])
            f = tapestrip(f, x - 110, y, 1.0, (-0.25, 0.2)[j], 0.0)
    return f


# ---------------- the table ----------------
SEAT = [("dad", False), ("mom", True), ("kid", False), ("sis", True), ("dad", True)]


def table(t, cx, cy, zz, sits, it=None, seed=0.0, dark=0.0, sucks=None, a=1.0, nods=None):
    """plate -> the thing (it walks between the wall and the chairs) -> the wrapped family -> the table again. sits = [(seat, gx, ht)]"""
    P = C["SP"]["table"]
    M = cam(cx, cy, zz, t, a, seed)
    f = warp(pic("DT"), M)
    t2 = st(t)
    if it:
        gx, ht, ang, kw = it
        X, Y, z = at(M, gx, P["floor"])
        th = thing()
        th.tear = dict(open_=1.1, **kw.pop("eye"))
        f = th.draw(f, X, Y, ht * SH * z, ang, grade=(0.70, 0.76, 0.86), **kw)
        th.tear = None
    for i, (k, gx, ht) in enumerate(sits):
        n, fl = SEAT[k]
        X, Y, z = at(M, gx, P["floor"])
        s = sucks.get(i, 0.0) if sucks else 0.0
        f = shadow(f, X + 14 * z, Y - 0.62 * ht * SH * z, 0.15 * ht * SH * z, 0.30 * ht * SH * z, 0.28, (20, 24, 30))
        f = fam(n).draw(f, X, Y, ht * SH * z, 0.006 * math.sin(t2 * 2 + i), grade=LAMP, flip=fl, suck=s, nod=0.002 * math.sin(t2 * 1.7 + i * 2) + (nods or {}).get(i, 0.0), sx=1.04)
    m = need("tabm", lambda: loadm(MSK, "DT"))
    al = warp(m, M)[..., None]
    f = f * (1 - al) + warp(pic("DT"), M) * al
    f = sat(f, *C["SP"]["tab"])
    if dark:
        f = f * (1 - 0.97 * dark)
    return f, M


def s_walk(t):
    T, P = C["T"], C["SP"]["table"]
    S = P["four"]
    u = (t - T["walk"]) / (T["see"] - T["walk"])
    t2 = st(t)
    gx = -0.02 + 0.80 * (st(u * 4, 3) / 4)
    ph = (t2 - T["walk"]) / 0.5
    ang = 0.05 * math.sin(ph * math.pi)
    look = dict(look=(math.sin(t2 * 4) * 0.9, 0.5), lid=blinkt(t2, 1.3), pupil=1.3)
    f, M = table(t, 0.42 + 0.16 * u, 0.50, 1.02 + 0.05 * u, S, (gx, P["ht"], ang, dict(eye=look, nod=0.012 * math.sin(ph * 2), lean=0.02)), 11.0)
    return f


def s_see(t):
    """it bends down to him: nose to paper"""
    T, P = C["T"], C["SP"]["table"]
    S = P["four"]
    t2 = st(t)
    u = ease((t2 - T["see"]) / 0.5)
    gx, ht = S[2][1], S[2][2]
    look = dict(look=(0.9 * math.sin(t2 * 5), 0.55), lid=blinkt(t2, 0.9), pupil=1.5)
    kk = pulse(t2, C["B3"])
    f, M = table(t, gx - 0.03, P["see"][1], P["see"][2] + 0.05 * (t - T["see"]), S, (gx - 0.235, P["ht"] * (1.0 - 0.02 * u), 0.20 * u + 0.012 * kk, dict(eye=look, lean=0.09 * u, nod=0.045 * u, suck=kk)), 12.0, sucks={2: 0.0})
    return f


def s_us(t):
    T, P = C["T"], C["SP"]["table"]
    u = t - T["us"]
    f, _ = table(t, 0.5, 0.52, 0.90 + 0.03 * u, P["four"], None, 13.0)
    return f


def hook_fingers(f, M, t, t0):
    """dark fingers curl over the edge of the table"""
    P = C["SP"]["table"]
    X, Y, z = at(M, P["five"][P["guilty"]][1] + 0.005, P["edge"])
    for i in range(4):
        u = back((st(t) - t0 - 0.07 * i) / 0.14)
        if st(t) < t0 + 0.07 * i:
            continue
        x = X + (i - 1.5) * 34 * z
        f = limb(f, [(x, Y + 4 * z), (x + (i - 1.5) * 3, Y + (12 + 22 * u) * z), (x + (i - 1.5) * 9, Y + (14 + (74 - 8 * abs(i - 1.2)) * u) * z)], 27 * z, 14 * z)
    return f


def s_count(t):
    T, P, E = C["T"], C["SP"]["table"], C["END"]
    a, b = C["DARK"]
    dark = 1.0 if t < b else (0.75 if (t - b) % 0.09 < 0.045 and t < b + 0.2 else 0.0)
    v = t - T["count"]
    w5 = C["word"]("count", 4)
    z = 0.885 + 0.02 * v + punch(t, w5, 0.05)
    cx, cy, (L0, R0, W0) = 0.5, 0.52, C["ENDCUT"]
    if L0 <= t < R0:  # a look at the left one (it breathes), a look at the right one, and back
        z, cx, cy = 1.95 + 0.25 * (t - L0) + punch(t, L0, 0.25), 0.16, 0.545
    elif R0 <= t < W0:
        z, cx, cy = 1.95 + 0.25 * (t - R0) + punch(t, R0, 0.25), 0.84, 0.545
    elif t >= W0:
        z = 0.91 + 0.03 * (t - W0) + punch(t, W0, 0.05)
    f, M = table(t, cx, cy, z, P["five"], None, 13.0, dark, sucks={P["guilty"]: 0.9 * pulse(st(t), C["BT"])},
                 nods={P["guilty"]: 0.030 * back((st(t) - C["ENDCUT"][2] - 0.35) / 0.2)} if st(t) > C["ENDCUT"][2] + 0.35 else None)
    return hook_fingers(f, M, t, C["ENDCUT"][2] + 0.10)


def shot(t):
    T, w = C["T"], C["word"]
    for k, fn in (("count", s_count), ("us", s_us), ("see", s_see), ("walk", s_walk), ("mom", s_mom), ("paper", s_paper), ("HUSS", s_huss), ("tag", s_tag)):
        t0 = C["DARK"][0] if k == "count" else T[k] - 0.06
        if t >= t0:
            return fn(t)
    if t >= C["RT"]:
        return s_rip(t)
    for k, fn in (("peel", s_peel), ("leave", s_pan), ("breath", s_breath), ("last", s_last)):
        if t >= T[k] - 0.06:
            return fn(t)
    if t >= C["OPEN"][0] - 0.10:
        return s_open(t)
    for k, fn in (("five", s_five), ("four", s_four), ("reason", s_reason)):
        if t >= T[k] - 0.06:
            return fn(t)
    return s_hook(t)


# ---------------- words on screen ----------------
HOT = {"present", "reason", "four", "five", "socks", "candle", "hamster", "deodorant", "dad", "breathing", "pancakes", "tape", "one", "tag", "grandma", "paper", "corners", "table", "us"}
REDK = {"last", "breath", "gram", "see", "count", "walk"}
POPS = [(-270, -420, 150), (270, 400, 120), (-260, -480, 165), (250, 430, 140), (-250, -440, 150), (230, 420, 180)]
LEFTN = ["4 LEFT", "3 LEFT", "2 LEFT", "1 LEFT"]


def popt(ctx, txt, x, y, size, col, t, t0, rot=0.0, d=0.07):
    a = t - t0
    if a < 0:
        return
    text(ctx, txt, x, y, size, col, scale=0.5 + 0.65 * min(1, a / d) - 0.15 * min(1, max(0, a - d) / 0.1), rot=rot)


def caption(c, t):
    T = C["T"]
    G, cur = [], []
    for s, e, w, k in C["W2"]:
        if k == "G":
            continue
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
        of = lambda q: 0.10 if q[0][3] in ("socks", "candle", "ham", "deo") else 0.06 if q[0][0] - T[q[0][3]] < 0.12 else 0.03  # with the cut
        nxt = G[gi + 1][0][0] - of(G[gi + 1]) if gi + 1 < len(G) else 1e9
        if g[0][0] - of(g) <= t < min(nxt, g[-1][1] + 0.45):
            txt = " ".join(w for _, _, w, _ in g).upper()
            h = any(w.lower().strip(".,?!…") in HOT for _, _, w, _ in g)
            text(c, txt, W / 2, C["SP"]["capy"].get(g[0][3], 1390), 104 if len(txt) < 15 else 86, (RED if g[0][3] in REDK else YEL) if h else WHT, scale=0.8 + 0.2 * min(1, (t - g[0][0] + of(g)) / 0.08))
            break


def line(c, x0, x1, y, col, a=1.0):
    for lw, cc in ((22, (0, 0, 0)), (11, col)):
        c.move_to(x0, y), c.line_to(x1, y), c.set_source_rgba(*cc, a), c.set_line_width(lw), c.set_line_cap(cairo.LINE_CAP_ROUND), c.stroke()


def words(c, t):
    T, E, w = C["T"], C["END"], C["word"]
    te = T["reason"] - 0.07
    if t < te:
        text(c, "IN THIS TOWN #9", W / 2, 150, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, (te - t) / 0.15))
    if T["four"] - 0.06 <= t < T["five"] - 0.06:
        for i in range(4):
            popt(c, str(i + 1), (i % 2) * W / 2 + 95, (i // 2) * H / 2 + (120 if i < 2 else 165), 150, WHT, t, C["FOUR"][i])
    if T["five"] - 0.06 <= t < C["OPEN"][0] - 0.10 and "_m5" in C:
        for i in range(4):
            popt(c, str(i + 1), *C["_m5"][i], 130, WHT, t, C["FIVE"][i])
        popt(c, "5", *C["_m5"][4], 260, RED, t, C["FIVE"][4])
    for i in range(4):
        t1 = C["OPEN"][i + 1] - 0.10 if i < 3 else T["last"] - 0.06
        if C["OPEN"][i] + 0.10 <= t < t1:
            popt(c, LEFTN[i], W / 2, 205, 165, RED if i == 3 else WHT, t, C["OPEN"][i] + 0.10, -0.04)
    if T["last"] - 0.06 <= t < T["breath"] - 0.06 and "_last" in C:
        x, y, u = C["_last"]
        dy = C["SP"]["dadline"]
        t0 = w("last", 5) - 0.02
        if t >= t0:
            k = ease((t - t0) / 0.15)
            line(c, 60, 60 + 420 * k, dy, WHT)
            popt(c, "DAD", 190, dy - 70, 92, WHT, t, t0 + 0.05)
            t3 = t0 + 0.42
            if t >= t3:
                k = ease((t - t3) / 0.15)
                line(c, W - 50 - 350 * k, W - 50, max(210, y), RED)
                popt(c, "NOT DAD", W - 225, max(210, y) - 66, 84, RED, t, t3 + 0.05)
    for ks, t1 in (("B1", T["leave"] - 0.06), ("B3", T["us"] - 0.06), ("BT", 1e9)):
        for k, ht in enumerate(C[ks]):
            a = t - ht
            if 0 <= a < 0.7 and t < t1:
                if ks == "BT":
                    continue
                px, py = ((300, 430), (800, 560), (760, 1120))[k] if ks == "B1" else ((250, 560), (300, 760), (790, 250))[k]
                text(c, "HUSS", px, py, (120, 140, 175)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.6 and t < T["paper"] - 0.08:
            dx, dy, sz = POPS[k % 6]
            text(c, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15), alpha=1.0 if a < 0.4 else max(0, (0.6 - a) / 0.2))
    if t >= T["us"] - 0.06:
        P5, P4 = C["SP"]["n5"], C["SP"]["n4"]
        if t < C["DARK"][0]:
            for i in range(4):
                popt(c, str(i + 1), *P4[i], 130, WHT, t, C["US"][i])
        elif t < E["count"] + 0.30:
            for i in range(5):
                if t >= C["DARK"][1]:
                    popt(c, str(i + 1), *P5[i], 130 if i < 4 else 190, RED if i == 4 else WHT, t, C["C5"][i])
        else:
            L0, R0, W0 = C["ENDCUT"]
            popt(c, "WHICH ONE IS DAD?", W / 2, 320, 110, YEL, t, E["count"] + 0.30)
            if L0 <= t < R0:
                popt(c, "LEFT?", W / 2, 1400, 210, WHT, t, L0, -0.04)
            elif R0 <= t < W0:
                popt(c, "RIGHT?", W / 2, 1400, 210, WHT, t, R0, 0.04)
            elif t >= W0:
                popt(c, "LEFT", 150, P5[0][1] - 20, 100, WHT, t, W0, -0.06)
                popt(c, "RIGHT", W - 165, P5[4][1] - 20, 100, WHT, t, W0 + 0.08, 0.06)
                text(c, "IN THIS TOWN #9", W / 2, 1560, 64, WHT, alpha=min(1, (t - W0) / 0.2))
    if not (T["HUSS"] <= t < T["paper"] - 0.05) and t < E["count"] + 0.30:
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
        for i in range(n * k // m, n * (k + 1) // m):  # "0of2" and "1of2" run side by side, each in its own work dir
            p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        p.wait()
        print("done", C["TOTAL"])
