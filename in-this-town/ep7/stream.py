"""In This Town #7 "Forty-One Has Legs": the pictures. A live stream: Milo talks to us (people.py), the chat and the robot interrupt (ui.py), tree forty-one walks
(tree.py). Every shot(t) is keyed to the spoken lines (T[...])."""
import json, math, os, subprocess
import cv2
import numpy as np
from engine25 import *
from people import Face
from tree import Tree, affine, paste, prem, run_pose
import ui

C, A = {}, {}
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get("IMGDIR", os.path.join(HERE, "img"))
MSK = os.environ.get("MASKDIR", os.path.join(HERE, "masks"))
TH = 1868 - 40  # tree forty-one on its canvas, star to sole


def need(k, fn):
    if k not in A:
        A[k] = fn()
    return A[k]


def pic(n):
    return need("p_" + n, lambda: load(IMG, n))


def who(n):
    return need("f_" + n, lambda: Face(imread(IMG, n), cv2.imread(os.path.join(MSK, n + ".png"), 0), C["SP"][n]))


def tree():
    return need("tree", lambda: Tree(MSK, json.load(open(os.path.join(HERE, "tree.json")))))


def hand(t, a=1.0, seed=0.0):
    """a hand-held phone"""
    s = seed
    return (a * (9 * math.sin(t * 1.7 + s) + 5 * math.sin(t * 3.9 + s * 2) + 2 * math.sin(t * 9.1)), a * (8 * math.cos(t * 1.3 + s) + 5 * math.sin(t * 3.1 + s) + 2 * math.sin(t * 8.3)),
            a * (0.5 * math.sin(t * 1.1 + s) + 0.3 * math.sin(t * 2.7)))


def cam(cx, cy, zz, t, a=1.0, seed=0.0, dx=0.0, dy=0.0):
    hx, hy, r = hand(t, a, seed)
    cx, cy = clampc(cx, cy, zz * 0.985)
    return matrix(cx, cy, zz, r, hx + dx, hy + dy)


def at(M, x, y):
    return M[0, 0] * x * SW + M[0, 1] * y * SH + M[0, 2], M[1, 0] * x * SW + M[1, 1] * y * SH + M[1, 2], math.hypot(M[0, 0], M[0, 1])


def ground_shadow(f, x, y, rx, ry, a=0.45):
    x0, x1, y0, y1 = int(max(0, x - 3 * rx)), int(min(W, x + 3 * rx)), int(max(0, y - 3 * ry)), int(min(H, y + 3 * ry))
    if x1 <= x0 or y1 <= y0:
        return f
    g = np.exp(-((xx[y0:y1, x0:x1] - x) / rx) ** 2 - ((yy[y0:y1, x0:x1] - y) / ry) ** 2)[..., None] * a
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - g) + np.array([70, 34, 22], np.float32) * g
    return f


def light(f, x, y, r, col, a):
    """soft light of its bulbs on the snow and the air"""
    g = np.exp(-((xx - x) / r) ** 2 - ((yy - y) / (r * 1.1)) ** 2)[..., None] * a
    return f + np.array(col, np.float32) * g * (0.35 + f / 255)


def forty_one(f, M, gx, gy, ht, t, grade=(1, 1, 1), bounce=0.0, shadow=0.45, glow=0.30, **k):
    """stand it on the ground point (gx, gy) of the picture, ht = its height in picture heights"""
    x, y, z = at(M, gx, gy)
    s = ht * SH * z / TH
    if shadow:
        f = ground_shadow(f, x, y + 2 * s, 300 * s, 46 * s, shadow)
        for sd in (-1, 1):
            f = ground_shadow(f, x + sd * 125 * s, y - 2 * s, 120 * s, 20 * s, min(0.85, shadow * 1.5))
    if glow:
        f = light(f, x, y - 0.6 * ht * SH * z, 620 * s, (40, 110, 190), glow)
    return tree().draw(f, x, y - (1868 - 1180) * s - bounce * s, s, t, grade=np.array(grade, np.float32), **k)


def waddle(ph):
    """small side-to-side steps, ph in steps"""
    a = math.sin(ph * math.pi)
    up = abs(math.sin(ph * math.pi))
    return dict(lean=0.07 * a, hipL=-0.07 * a - 0.10 * max(0, a), kneeL=0.35 * max(0, a), hipR=-0.07 * a + 0.10 * max(0, -a), kneeR=-0.35 * max(0, -a)), 18 * up


def dusk(f, k=1.0):
    """the lot at blue hour: bright, warm, colourful enough for frame 1 (hookcheck V >= 130, S >= 100)"""
    g = np.clip(f / 255, 0, 1) ** C["SP"]["dusk"][0]
    lum = g.mean(2, keepdims=True)
    return 255 * np.clip((lum + (g - lum) * C["SP"]["dusk"][1]) * np.array(C["SP"]["dusk"][2], np.float32), 0, 1)


def lens(f, k=0.05):
    """wide front camera"""
    def mk():
        u, v = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
        q = 1 - k * (1 - (u * u + v * v) * 0.5)
        return ((u * q) * W / 2 + W / 2).astype(np.float32), ((v * q) * H / 2 + H / 2).astype(np.float32)
    mx, my = need(f"lens{k}", mk)
    return cv2.remap(f, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def blur(f, s):
    q = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / 4), (W, H), interpolation=cv2.INTER_LINEAR)


def zoomblur(f, a, cx=0.5, cy=0.45, n=5):
    o = f.copy()
    for i in range(1, n):
        s = 1 + a * i / n
        o += cv2.warpAffine(f, np.float32([[s, 0, cx * W * (1 - s)], [0, s, cy * H * (1 - s)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return o / n


def milo(f, n, X, Y, s, t, ang=0.0, grade=(1, 1, 1), bob=1.0, talk=True, **k):
    m = float(C["mouth"][min(len(C["mouth"]) - 1, int(t * FPS_))]) if talk else 0.0
    k.setdefault("mouth", m)
    k.setdefault("lid", blinkt(t))
    b = bob * (5 * math.sin(t * 2.3) - 10 * m)
    return who(n).draw(f, X + bob * 6 * math.sin(t * 1.9), Y + b, s, ang + bob * (0.018 * math.sin(t * 1.6) + 0.02 * m * math.sin(t * 5)), np.array(grade, np.float32), **k)


def blinkt(t, every=2.1):
    u = (t + 0.9) % every
    return max(0.0, 1 - abs(u - 0.08) / 0.08) if u < 0.16 else 0.0


FPS_ = 30
LOT = (1.06, 1.04, 1.06)
TG = (1.16, 1.12, 1.10)  # forty-one in the lot


def selfie(t, zz, mx, my, ms, tr=None, name="C_talk", bgb=0.0, ang=0.0, over_=None, **k):
    """Milo in front of the lot; tr = dict for forty_one()"""
    M = cam(*C["SP"]["path"], zz, t, 1.0)
    f = dusk(warp(pic("T_row"), M))
    if tr:
        f = forty_one(f, M, t=t, grade=TG, **tr)
    if bgb:
        f = blur(f, bgb)
    if over_:
        f = over_(f)
    f = milo(f, name, mx, my, ms, t, ang, LOT, **k)
    return snowfall(f, t, 0.45, 12)


def shot(t):
    T, E, SP = C["T"], C["END"], C["SP"]
    if t < T["sochat"] - 0.05:  # ---------------------------------------- the rule: it walks up the path behind him
        st = C["STEP0"]
        pos = SP["walk"]
        i = sum(1 for s in st if t >= s)
        u = ease((t - st[i - 1]) / 0.38) if i else 0.0
        g0, g1 = pos[max(0, i - 1)], pos[i]
        gx, gy, ht = (a + (b - a) * u for a, b in zip(g0, g1)) if i else g0
        wd, bo = waddle(i + u if i else 0.0) if 0 < u < 1 else ({}, 0.0)
        wd["lean"] = wd.get("lean", 0.0) - (0.10 * ease((t - st[2] - 0.35) / 0.5))
        push = 0.04 * t / 3 + 0.05 * ease((t - T["extra"]) / 0.15)
        return selfie(t, 1.0 + push, 285, 1500, 0.80 + push, dict(gx=gx, gy=gy, ht=ht, bounce=bo, eyes=0.0 if t < st[2] + 0.4 else 1.0, look=(-0.15, 0.1), **wd), wide=0.5 * ease((t - T["extra"]) / 0.1))
    if t < T["sign"] - 0.05:  # "So, chat! We're counting the trees!"
        v = t - T["sochat"]
        p = ease((t - T["were"] + 0.04) / 0.10)
        return selfie(t, 1.35 + 0.3 * p, 560, 1700 + 60 * p, 1.30 + 0.42 * p + 0.04 * v, dict(gx=0.60, gy=0.72, ht=0.60, lean=-0.10, eyes=1.0, look=(-0.2, 0.1)), bgb=9, wide=0.7, ang=0.05 * math.sin(t * 7))
    if t < T["need"] - 0.05:  # the sign
        v = t - T["sign"]
        return dusk(sign(t, 1.25 + 0.16 * v, "40"))
    if t < T["n38"] - 0.18:  # "I just need one. I don't even own a tree."
        v = t - T["need"]
        p = ease((t - T["own"] + 0.04) / 0.10)
        return selfie(t, 1.5, 520 + 40 * p, 1690, 1.22 + 0.22 * p + 0.03 * v, None, bgb=8, ang=-0.04, wide=0.0)
    if t < T["ha"] - 0.06:
        return count(t)
    if t < T["wait"] - 0.12:  # "Ha! Legs. Good one, chat." it tiptoes off behind him
        v = t - T["ha"]
        ph = max(0.0, (t - T["ha"] - 0.30) * 5.0)
        wd, bo = waddle(ph)
        return selfie(t, 1.04, 330, 1520, 0.92, dict(gx=0.60 + 0.062 * ph, gy=0.725, ht=0.62, bounce=bo, eyes=1.0, look=(-0.3 + 0.5 * min(1, v), 0.1), **wd), ang=0.04 * math.sin(t * 9))
    if t < E["flip"] + 0.16:
        return gap(t)
    if t < T["okay"] - 0.22:
        return chase(t)
    if t < C["DAWN"] - 0.02:
        return home(t)
    return dawn(t)


def brackets(f, x, y, r, a, col=(60, 225, 255)):
    """the phone's focus square"""
    if a <= 0:
        return f
    g = f.copy()
    L = int(r * 0.36)
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = (int(x + sx * r), int(y + sy * r * 1.35))
            cv2.line(g, p, (p[0] - sx * L, p[1]), col, 7, cv2.LINE_AA)
            cv2.line(g, p, (p[0], p[1] - sy * L), col, 7, cv2.LINE_AA)
    return f * (1 - a) + g * a


def count(t):
    """rear camera: thirty-eight, thirty-nine, forty ... forty-one"""
    T, S = C["T"], C["SP"]
    ks = ["n38", "n39", "n40"]
    stops = S["count"]
    if t < T["n41"] - 0.34:
        i = sum(1 for k in ks if t >= T[k] - 0.18) - 1
        t0 = T[ks[i]] - 0.18
        a, b = stops[max(0, i - 1)] if i else (S["path"][0], S["path"][1], 1.0), stops[i]
        u = ease((t - t0) / 0.20)
        c = [p + (q - p) * u for p, q in zip(a, b)]
        M = cam(c[0], c[1], c[2] + 0.12 * max(0, t - T[ks[i]]), t, 0.8)
        f = dusk(warp(pic("T_row"), M))
        sp = 120 * math.sin(math.pi * min(1, max(0, (t - t0) / 0.20)))
        if sp > 8:
            f = cv2.blur(f, (int(sp) | 1, 5))
        f = brackets(f, 540, 860, 330 - 60 * ease((t - T[ks[i]]) / 0.1), min(1, max(0, (t - T[ks[i]] + 0.02) / 0.06)))
        return snowfall(f, t, 0.5, 12)
    # the camera swings on and lands on one more; the robot speaks: the camera goes down, and down
    t0 = T["n41"] - 0.34
    u = ease((t - t0) / 0.30)
    a, b, d = stops[2], S["c41"], S["legs41"]
    dn = ease((t - T["d1"] - 0.05) / 1.05)
    c = [p + (q - p) * u for p, q in zip(a, b)]
    c = [p + (q - p) * dn for p, q in zip(c, d)]
    M = cam(c[0], c[1], c[2], t, 0.7 + 0.6 * dn, dy=0)
    f = dusk(warp(pic("T_row"), M))
    tap = max(0.0, math.sin((t - T["d1"] - 1.17) / 0.26 * math.pi)) if T["d1"] + 1.17 <= t < T["d1"] + 1.72 else 0.0
    g41 = S["g41"]
    f = forty_one(f, M, *g41, t, grade=TG, eyes=0.0, hipR=-0.16 * tap, kneeR=0.0, bounce=0.0, twinkle=0.5)
    sp = 130 * math.sin(math.pi * min(1, max(0, (t - t0) / 0.30)))
    if sp > 8:
        f = cv2.blur(f, (int(sp) | 1, 5))
    x, y, z = at(M, g41[0], g41[1] - 0.62 * g41[2])
    f = brackets(f, 540, 860, 270, (min(1, max(0, (t - T["n41"] - 0.1) / 0.06)) * (1 - dn)) * (1 if (t * 6) % 1 < 0.6 else 0.25), (60, 60, 255))
    return snowfall(f, t, 0.5, 12)


def prints(M, f, k=1.0):
    """two boot prints where it stood, then a trail that comes towards us"""
    for i, (px, py, s) in enumerate(C["SP"]["prints"]):
        a = min(1.0, max(0.0, k - i * 0.5))
        if a <= 0:
            continue
        x, y, z = at(M, px, py)
        u = 30 * s * z
        m = np.zeros((H, W), np.float32)
        for cx, cy, rx, ry in ((0, -0.75, 0.62, 0.42), (0, 0.10, 0.78, 0.62)):  # heel far, sole near: it walks to us
            cv2.ellipse(m, (int((x + cx * u) * 8), int((y + cy * u) * 8)), (max(8, int(rx * u * 8)), max(8, int(ry * u * 8))), 0, 0, 360, 1, -1, cv2.LINE_AA, 3)
        m = cv2.GaussianBlur(m, (0, 0), 1.2 + 0.02 * u)
        rim = np.clip(np.roll(m, int(0.16 * u) + 1, 0) - m, 0, 1)[..., None] * 0.55 * a
        m = m[..., None]
        sh = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        f = f * (1 - 0.72 * m * a) + np.array([128, 66, 52], np.float32) * 0.72 * m * a
        f = f * (1 - rim) + np.array([255, 240, 232], np.float32) * rim
    return f


def gap(t):
    """"Wait. Where'd it go?" the row has a gap, and prints that come this way; "I'm flipping the camera." """
    T, S, E = C["T"], C["SP"], C["END"]
    c0, c1 = S["c41"], S["gapend"]
    u = ease((t - T["wait"] + 0.12) / 0.16)
    v = ease((t - T["where"] - 0.3) / (E["flip"] - T["where"] - 0.2))
    if t < T["where"]:
        c = list(C["SP"]["legs41"])
        c = [p + (q - p) * u for p, q in zip(c0, c)]
    else:
        c = [p + (q - p) * v for p, q in zip(S["legs41"], c1)]
    j = math.sin((t - T["wait"]) * 3.1) * 0.03 * (1 - v)
    M = cam(c[0] + j, c[1], c[2], t, 1.5)
    f = warp(pic("T_row"), M)
    f = prints(M, f, 1.0 + (t - T["where"]) * 2.4 if t > T["where"] else 1.0)
    f = dusk(f)
    w = (t - T["d2"] - 0.35) / (E["flip"] - T["d2"] - 0.35)
    if w > 0:  # something tall stands behind the phone: its shadow grows over the prints
        q = step_(w * 4.0)
        tr = tree()
        a = need("shade", lambda: np.dstack([np.zeros(tr.lit.shape[:2] + (3,), np.float32), cv2.GaussianBlur(tr.lit[..., 3], (0, 0), 5)]))
        h, wd = a.shape[:2]
        top = 1980 - 1010 * q
        f = paste(f, a, affine(1.55, 1.05, 0.03 * math.sin(t * 2), wd / 2, 0, 600 + 14 * math.sin(t * 2.3), top), 0.50)
    f = snowfall(f, t, 0.5, 12)
    x = (t - E["flip"] - 0.02) / 0.14
    if x > 0:  # the flip
        f = squeeze(f, 1 - ease(x))
    return f


def step_(u):
    """0..1 in four lurches (one per boot step), u in steps"""
    i = math.floor(min(u, 3.999))
    return min(1.0, (i + ease((u - i) / 0.45)) / 4)


def squeeze(f, s):
    s = max(0.02, s)
    return cv2.warpAffine(f, np.float32([[s, 0, W / 2 * (1 - s)], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=(8, 6, 6))


def chase(t):
    """right behind him; then both run"""
    T, HU, S, E = C["T"], C["HUSS"], C["SP"], C["END"]
    t0 = E["flip"] + 0.16
    if t < HU[2] - 0.06:  # face to face
        v = t - t0
        k = sum(1 for h in HU if t >= h)
        last = max([h for h in HU if t >= h], default=None)
        d = shake(t, 12 * max(0, 1 - (t - last) / 0.3)) if last else (0, 0)
        M = cam(*S["path"], 1.15, t, 1.2, dx=d[0], dy=d[1])
        f = blur(dusk(warp(pic("T_row"), M)), 10)
        op = min(1.0, 0.15 + 0.45 * k)
        sc = 1.50 + 0.10 * k + 0.15 * v
        f = light(f, 700, 700, 620, (40, 120, 200), 0.35)
        f = tree().draw(f, 650 + d[0], 560 + (1180 - 560) * sc + d[1], sc, t, lean=-0.10 + 0.02 * math.sin(t * 9), eyes=1.0, mouth=op * ease((t - HU[0] + 0.10) / 0.12), look=(-0.12, 0.12), grade=np.array((1.15, 1.12, 1.12), np.float32), twinkle=0.6, legs=False)
        n, mw = ("C_talk", 0.0) if t < HU[0] + 0.30 else ("C_nerv", 1.0)
        f = milo(f, n, 300 + d[0], 1560 + d[1], 0.92 if n == "C_talk" else 0.98, t, 0.0, LOT, talk=False, mouth=0.10 if n == "C_talk" else 0.8, lid=0.0, wide=0.0 if n == "C_talk" else 0.6)
        x = (t - t0) / 0.14
        return squeeze(f, ease(x)) if x < 1 else f
    v = t - HU[2] + 0.06
    ph = v / (2 * 60 / 140 / 4)
    P, bo = run_pose(ph)
    jx, jy = 26 * math.sin(ph * math.pi * 0.5), 34 * abs(math.sin(ph * math.pi * 0.5))
    M = cam(S["path"][0], S["path"][1], 1.12 + 0.05 * math.sin(ph), t, 2.4, dx=jx, dy=-jy * 0.7)
    L = T["okay"] - 0.22 - HU[2]
    q = (v / L) ** 1.6
    f = zoomblur(dusk(warp(pic("T_row"), M)), 0.06 + 0.05 * q, 0.56, 0.5)
    f = forty_one(f, M, 0.665, 0.70 + 0.10 * q, 0.44 + 0.15 * q, t, bounce=bo * 1.6, eyes=1.0, mouth=0.85 + 0.15 * math.sin(t * 20), look=(-0.1, 0.1), lean=0.10 * math.sin(ph * math.pi), twinkle=0.8, glow=0.4, grade=TG, **P)
    f = milo(f, "C_nerv", 330 - jx * 1.4, 1580 + jy, 1.0, t, 0.06 * math.sin(ph * math.pi * 0.5), LOT, talk=False, mouth=0.75 + 0.3 * math.sin(t * 13), lid=0.0, wide=0.6)
    f = snowfall(f, t * 5, 0.8, 30)
    g = (t - (T["okay"] - 0.42)) / 0.2
    return torn(f, g, t) if g > 0 else f


def torn(f, a, t):
    """the connection breaks up"""
    r = np.random.default_rng(int(t * 30))
    f = f.copy()
    for _ in range(int(10 + 16 * a)):
        y, h = int(r.uniform(0, H - 130)), int(r.uniform(14, 120))
        f[y:y + h] = np.roll(f[y:y + h], int(r.uniform(-260, 260) * a), 1)
        if r.random() < 0.4:
            f[y:y + h, :, int(r.integers(0, 3))] *= 0.25
    return f


def home(t):
    T, S, E, SN = C["T"], C["SP"], C["END"], C["SNORE"]
    tr = tree()
    R = S["room"]
    on = np.ones(tr.groups, np.float32)
    if t >= C["OFFS"][0]:
        order = np.argsort(tr.cen[:, 1])  # from the star down
        dn = sum(1 for o in C["OFFS"] if t >= o) / len(C["OFFS"])
        on[order[:int(math.ceil(dn * tr.groups))]] = 0
    lum = float(on.mean())
    close = ease((t - E["d3"] + 0.75) / 0.5)  # the camera finds the boots
    back_ = ease((t - T["chat"] + 0.05) / 0.12)
    k = sum(1 for s in SN if t >= s)
    if t < T["d3"] + 0.55 or t >= T["chat"] - 0.06:
        if t < T["chat"] - 0.06:
            p1, p2 = ease((t - T["guys"] + 0.04) / 0.12), ease((t - T["typing"] - 0.48) / 0.12)  # a new frame every second: the chat pulls us to the corner
            M = cam(R["c"][0] + 0.02 * p1 + 0.03 * p2, R["c"][1] + 0.01 * p2, 1.03 + 0.13 * p1 + 0.16 * p2, t, 1.0, 2.0)
        else:
            M = cam(*R["c"], 1.10 + 0.07 * k, t, 0.7, 2.0)
        f = roomlit(warp(pic("H_room"), M), t)
        gx, gy, ht = R["tree"]
        sway = 0.0
        if k:  # every breath: one step nearer
            q = k - 1 + ease((t - SN[k - 1]) / 0.16)
            gx, gy, ht = gx + (R["near"][0] - gx) * q / 3, gy + (R["near"][1] - gy) * q / 3, ht + (R["near"][2] - ht) * q / 3
            sway = 0.05 * (-1) ** k
        e = 1.0 if t >= T["d3"] + 0.9 else 0.0
        f = forty_one(f, M, gx, gy, ht, t, grade=(0.92, 0.98, 1.06), eyes=e, mouth=0.0 if not k else min(1.0, 0.34 * k), look=(-0.3 + 0.2 * k, 0.1), lean=R["lean"] + sway, on=on, twinkle=0.35 * lum, shadow=0.55, glow=0.34 * lum, lid=blinkt(t, 1.7) if k else 0)
        dark = 1 - lum
        if dark > 0:
            f = f * (1 - 0.72 * dark) * np.array([1 + 0.15 * dark, 1.0, 1 - 0.12 * dark], np.float32)
            if e:  # its eyes stay bright
                x, y, z = at(M, gx, gy)
                s = ht * SH * z / TH
                f = tree_eyes(f, x, y - (1868 - 1180) * s, s, R["lean"] + sway, t, dark, k)
        if t < T["d3"] + 0.25:
            n, kw = "C_talk", {}
            if t < T["home"] - 0.1:
                n = "C_nerv"
        else:
            n, kw = "C_nerv", dict(wide=0.5)
        gr = (0.80 * (1 - 0.55 * dark) + 0.10 * dark, 0.90 * (1 - 0.62 * dark), 1.04 * (1 - 0.70 * dark))
        gr = tuple(max(0.16, g_) for g_ in gr)
        x = 300 + 30 * math.sin(t * 0.8)
        zp = 0.0 if t >= T["d3"] + 0.25 else 0.11 * ease((t - T["guys"] + 0.04) / 0.12) + 0.10 * ease((t - T["typing"] - 0.48) / 0.12)
        f = milo(f, n, x - 320 * zp, 1540 + 180 * zp, 0.96 + zp, t, 0.0, gr, **kw)
        if n == "C_nerv" and k:
            pass
    else:  # what the chat saw
        z0 = ease((t - T["d3"] - 0.55) / 0.10)
        c = [p + (q - p) * close for p, q in zip(R["zoom0"], R["zoom1"])]
        M = cam(c[0], c[1], c[2] * (0.9 + 0.1 * z0), t, 1.2, 2.0)
        f = roomlit(warp(pic("H_room"), M), t)
        f = forty_one(f, M, *R["tree"], t, grade=(0.95, 1.0, 1.06), eyes=0.0, lean=R["lean"], shadow=0.6, glow=0.30, hipR=-0.10 * max(0, math.sin((t - E["d3"]) * 12)) * (t > E["d3"]))
    g = (t - (C["DAWN"] - 0.22)) / 0.2
    if g > 0:
        f = torn(f, g, t) * (1 - 0.9 * max(0, g - 0.6) / 0.4)
    g = 1 - (t - (T["okay"] - 0.22)) / 0.2
    return torn(f, g, t) if g > 0 else f


def tree_eyes(f, x, y, s, lean, t, a, k):
    J = tree().J
    c, sn = math.cos(lean), math.sin(lean)
    r = J["face"][2] * s
    for sd in (-1, 1):
        dx, dy = (J["face"][0] + sd * 0.62 * J["face"][2] - J["hip"][0]) * s, (J["face"][1] - J["hip"][1]) * s
        ex, ey = x + dx * c - dy * sn - 0.1 * r, y + dx * sn + dy * c + 0.1 * r
        d2 = ((xx - ex) / r) ** 2 + ((yy - ey) / r) ** 2
        f = f + (np.exp(-d2 / 0.9)[..., None] * 0.45 + np.exp(-d2 / 0.035)[..., None]) * np.array([170, 225, 250], np.float32) * a
    return f


def roomlit(f, t):
    g = np.clip(f / 255, 0, 1) ** C["SP"]["roomg"]
    lum = g.mean(2, keepdims=True)
    g = np.clip((lum + (g - lum) * 1.45) * np.array([0.90, 0.99, 1.10], np.float32), 0, 1)
    return 255 * g * (0.985 + 0.015 * math.sin(t * 11))


# ---------------- signs ----------------
GL = {"0": [[(0.5, 0), (0.9, 0.2), (0.92, 0.75), (0.5, 1), (0.1, 0.78), (0.08, 0.22), (0.5, 0)]], "4": [[(0.66, 0), (0.05, 0.64), (0.98, 0.62)], [(0.72, 0.28), (0.70, 1.0)]],
      "2": [[(0.10, 0.22), (0.42, 0.0), (0.88, 0.22), (0.62, 0.58), (0.08, 0.98), (0.95, 0.96)]], "T": [[(0, 0.02), (1, 0)], [(0.5, 0), (0.48, 1)]], "R": [[(0.1, 1), (0.12, 0), (0.75, 0.04), (0.85, 0.28), (0.6, 0.48), (0.15, 0.5)], [(0.45, 0.5), (0.95, 1)]],
      "E": [[(0.9, 0.02), (0.1, 0), (0.1, 1), (0.95, 0.98)], [(0.1, 0.5), (0.75, 0.48)]], "S": [[(0.9, 0.12), (0.5, 0), (0.12, 0.22), (0.5, 0.48), (0.9, 0.74), (0.5, 1), (0.08, 0.86)]],
      "D": [[(0.12, 0), (0.1, 1), (0.6, 0.94), (0.92, 0.5), (0.6, 0.05), (0.08, 0.02)]], "O": [[(0.5, 0), (0.95, 0.45), (0.5, 1), (0.05, 0.5), (0.5, 0)]], "N": [[(0.1, 1), (0.1, 0), (0.88, 1), (0.9, 0)]], "'": [[(0.5, 0), (0.4, 0.25)]],
      "C": [[(0.92, 0.15), (0.5, 0), (0.08, 0.5), (0.5, 1), (0.95, 0.85)]], "U": [[(0.08, 0), (0.1, 0.75), (0.5, 1), (0.9, 0.75), (0.92, 0)]], "H": [[(0.1, 0), (0.12, 1)], [(0.9, 0), (0.88, 1)], [(0.1, 0.5), (0.9, 0.48)]], "M": [[(0.02, 1), (0.1, 0), (0.5, 0.6), (0.9, 0), (0.98, 1)]]}


def paintword(ctx, s, x, y, w, h, lw, col, seed=0, gap_=0.28):
    """brush letters on wood"""
    from paint_tree import cairo
    r = np.random.default_rng(seed)
    n = len(s)
    cw = w / (n + gap_ * (n - 1))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND), ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for i, ch in enumerate(s):
        X = x + i * cw * (1 + gap_)
        for st in GL.get(ch, []):
            p = [(X + u * cw + r.uniform(-2, 2), y + v * h + r.uniform(-3, 3)) for u, v in st]
            for k, (cc, al) in enumerate(((col, 0.95), (tuple(min(1, c * 1.25 + 0.05) for c in col), 0.35))):
                ctx.move_to(*p[0])
                if ch in "0OSC2UD" and len(p) > 3:
                    for a in range(len(p) - 1):
                        q0, q1, q2, q3 = p[max(0, a - 1)], p[a], p[a + 1], p[min(len(p) - 1, a + 2)]
                        ctx.curve_to(q1[0] + (q2[0] - q0[0]) / 6, q1[1] + (q2[1] - q0[1]) / 6, q2[0] - (q3[0] - q1[0]) / 6, q2[1] - (q3[1] - q1[1]) / 6, *q2)
                else:
                    for q in p[1:]:
                        ctx.line_to(*q)
                ctx.set_source_rgba(*col if k == 0 else cc, al), ctx.set_line_width(lw * (1 if k == 0 else 0.35)), ctx.stroke()


def board(kind):
    """the sign picture with its paint: kind "40" or "42" """
    from paint_tree import cairo
    S = C["SP"]["sign"]
    im = pic("S_sign").copy()
    x0, y0, x1, y1 = S["box"][0] * SW, S["box"][1] * SH, S["box"][2] * SW, S["box"][3] * SH
    a = np.zeros((SH, SW, 4), np.uint8)
    sf = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, SW, SH, SW * 4)
    c = cairo.Context(sf)
    c.translate((x0 + x1) / 2, (y0 + y1) / 2), c.rotate(S.get("rot", 0)), c.translate(-(x0 + x1) / 2, -(y0 + y1) / 2)
    w, h = x1 - x0, y1 - y0
    WHT_ = (0.97, 0.95, 0.90)
    paintword(c, "40", x0 + w * 0.06, y0 + h * 0.10, w * 0.25, h * 0.50, h * 0.095, WHT_, 1)
    paintword(c, "TREES", x0 + w * 0.43, y0 + h * 0.14, w * 0.50, h * 0.44, h * 0.080, WHT_, 2)
    paintword(c, "DON'T COUNT THEM", x0 + w * 0.08, y0 + h * 0.74, w * 0.84, h * 0.15, h * 0.034, (1.0, 0.36, 0.26), 3, 0.35)
    if kind == "42":
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x0 + w * 0.175, y0 + h * 0.66), c.line_to(x0 + w * 0.33, y0 + h * 0.02), c.set_source_rgb(0.95, 0.10, 0.08), c.set_line_width(h * 0.075), c.stroke()
        paintword(c, "2", x0 + w * 0.315, y0 + h * 0.16, w * 0.095, h * 0.46, h * 0.090, (0.95, 0.10, 0.08), 6)
    sf.flush()
    al = a[..., 3:].astype(np.float32) / 255
    wood = im / (cv2.GaussianBlur(im, (0, 0), 9) + 1)  # keep the grain of the board
    return im * (1 - al * 0.93) + a[..., :3].astype(np.float32) * np.clip(wood, 0.6, 1.25) * 0.93


def sign(t, zz, kind):
    S = C["SP"]["sign"]
    M = cam(*S["c"], zz, t, 1.0)
    return warp(need("board" + kind, lambda: board(kind)), M)


def morning(f):
    g = np.clip(f / 255, 0, 1) ** C["SP"]["morng"]
    return 255 * np.clip(g * np.array([0.96, 1.0, 1.05], np.float32), 0, 1)


def dawn(t):
    """42"""
    T, S, E = C["T"], C["SP"], C["END"]
    if t < T["d4"] - 0.42:
        v = t - C["DAWN"]
        f = sign(t, 1.30 + 0.14 * v, "42")
        lum = f.mean(2, keepdims=True)  # the same board in the morning sun
        g = np.clip((lum + (f - lum) * 1.25) / 255, 0, 1) ** 0.52
        sky = np.clip((lum - 60) / 90, 0, 1)
        return 255 * np.clip(g * (np.array([0.80, 1.02, 1.22], np.float32) * (1 - sky) + np.array([0.98, 1.10, 1.22], np.float32) * sky) + 0.03, 0, 1)
    Q = S["morn"]
    v = t - T["d4"] + 0.42
    hat = C["hatw"]
    z = ease((t - hat + 0.05) / 0.14)
    out = ease((t - E["d4"] - 0.55) / 0.5)
    c = [a + (b - a) * (z - out * 0.75) for a, b in zip(Q["c0"], Q["c1"])]
    M = cam(c[0], c[1], c[2] + 0.03 * v, t, 0.9, 4.0)
    f = morning(warp(pic("M_morn"), M))
    f = forty_one(f, M, *Q["big"], t, grade=(1.12, 1.16, 1.18), eyes=0.0, lean=0.06, shadow=0.35, glow=0, twinkle=0.2, hipR=0.0)
    if t > E["d4"] + 0.6:
        pass
    sv = 5 * math.sin(t * 48) * (1 if E["d4"] < t < E["d4"] + 0.7 else 0.15)
    f = little(f, M, *Q["small"], t, sv)
    return snowfall(f, t, 0.2, 8)


def little(f, M, gx, gy, ht, t, sv):
    """tree forty-two: small, new, with his hat and his yellow boots"""
    tr = tree()
    x, y, z = at(M, gx, gy)
    s = ht * SH * z / (1868 - 330)
    f = ground_shadow(f, x, y - 4 * s, 260 * s, 30 * s, 0.35)

    def yellow():
        o = {}
        for sd, parts in tr.legs.items():
            o[sd] = []
            for q, a, b in parts:
                q = q.copy()
                r, g, bl = q[..., 2], q[..., 1], q[..., 0]
                m = np.clip((r - g * 1.6) / 40, 0, 1)[..., None]
                yl = np.dstack([bl * 0.35, r * 0.74, r * 1.0])
                q[..., :3] = q[..., :3] * (1 - m) + yl * m
                o[sd].append((q, a, b))
        return o
    keep, tr.legs = tr.legs, need("ylegs", yellow)
    sy = 0.74
    f = tr.draw(f, x + sv, y - (1868 - 1180) * s * 1.0, s, t, squash=sy, twinkle=0.3, grade=np.array((1.14, 1.16, 1.16), np.float32), lean=sv * 0.004, eyes=0.85 if C["END"]["d4"] + 0.1 < t else 0.0, look=(0, 0.1), lid=blinkt(t * 1.3, 1.1))
    tr.legs = keep
    h = need("hat", lambda: prem(cv2.imread(os.path.join(MSK, "hat.png"), -1)))
    hh, hw = h.shape[:2]
    k = C["SP"]["hat"][2] * s
    top = y - (1868 - 1180) * s - (1180 - 40) * s * sy
    return paste(f, h, affine(k, k, 0.10 + sv * 0.01, hw * 0.5, hh * 0.40, x + sv + C["SP"]["hat"][0] * s, top + C["SP"]["hat"][1] * s), 1.0, np.array((1.1, 1.1, 1.1), np.float32))


# ---------------- words on screen ----------------
HOT = {"dark", "back", "chat", "trees", "forty", "tree", "thirty-eight", "thirty-nine", "one", "legs", "go", "camera", "home", "locked", "guys", "typing"}
REDK = {"extra", "n41", "where", "flip", "typing", "chat"}
POPS = [(-270, -420, 150), (270, 400, 120), (-260, -480, 165), (250, 430, 140), (-250, -440, 150), (230, 420, 180)]


def viewers(t):
    T = C["T"]
    ks = [(0, 1204), (T["sign"], 2890), (T["n41"], 8311), (T["d1"] + 1.5, 14200), (T["HUSS"], 26400), (T["okay"], 30875), (T["d3"], 37960), (C["DAWN"], 41000), (T["d4"], 41999), (T["d4"] + 1.6, 42000)]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if a <= t < b:
            return x + (y - x) * ((t - a) / (b - a)) ** 0.8
    return ks[-1][1]


def messages():
    T, E = C["T"], C["END"]
    m = [(0.02, "legday99", "first"), (0.30, "mossy_sock", "nice trees"), (T["rule"] + 1.10, "gravyboat", "why is that one so tall"), (T["rule"] + 2.0, "2amtoast", "did it just move"), (T["extra"] + 0.55, "mossy_sock", "IT MOVED"),
         (T["extra"] + 1.5, "legday99", "it's a tree lol"), (T["sochat"] + 0.25, "nana_jo", "do NOT count them"), (T["were"] + 0.7, "2amtoast", "DONT"), (T["sign"] + 0.45, "nana_jo", "it says don't"), (T["need"] + 0.4, "nana_jo", "go home milo"),
         (T["own"] + 0.75, "legday99", "zero trees lol"), (T["n38"] + 0.1, "legday99", "38"), (T["n39"] + 0.1, "legday99", "39"), (T["n40"] + 0.1, "gravyboat", "40. ok stop"), (T["n41"] + 0.45, "2amtoast", "FORTY ONE??"),
         (T["d1"] + 1.15, "mossy_sock", "BOOTS"), (T["d1"] + 1.5, "legday99", "who wears the boots"), (T["ha"] + 0.5, "mossy_sock", "ITS LEAVING"), (T["good"] + 0.35, "gravyboat", "TURN AROUND"), (T["wait"] + 0.1, "2amtoast", "bro"),
         (T["where"] + 0.35, "mossy_sock", "look at the prints"), (T["d2"] + 0.2, "nana_jo", "DONT FLIP IT"), (T["d2"] + 0.8, "2amtoast", "DONT"), (T["yeah"] + 0.1, "gravyboat", "NO NO NO"), (T["flip"] + 0.4, "mossy_sock", "MILO NO")]
    for j, h in enumerate(C["HUSS"]):
        m.append((h + 0.12, ("2amtoast", "gravyboat", "mossy_sock", "nana_jo", "legday99", "2amtoast")[j], ("RUN", "RUN", "RUN RUN RUN", "RUUUUN", "ok NOT a prop", "FASTER")[j]))
    m += [(T["okay"] + 0.15, "nana_jo", "you're alive"), (T["home"] + 0.2, "gravyboat", "wait")]
    for j, s in enumerate(C["SPAM"]):
        m.append((s, ("gravyboat", "2amtoast", "mossy_sock", "legday99", "nana_jo")[j % 5], ("tree", "TREE", "TREE", "tree tree tree", "THE TREE", "TREE TREE")[(j * 7) % 6]))
    m += [(E["d3"] + 0.15, "2amtoast", "BEHIND YOU"), (T["chat"] + 0.1, "nana_jo", "don't breathe"), (C["DAWN"] + 0.25, "legday99", "good morning??"), (C["DAWN"] + 0.65, "gravyboat", "why 42"),
          (T["d4"] + 1.0, "mossy_sock", "IS THAT HIS HAT"), (E["d4"] + 0.35, "nana_jo", "milo?"), (E["d4"] + 1.0, "2amtoast", "IT BLINKED")]
    return sorted(m)


def words(ctx, t):
    T, E = C["T"], C["END"]
    dead = C["DAWN"] - 0.16 <= t < C["DAWN"]
    ui.live(ctx, t, viewers(t), not dead)
    if not dead:
        ui.chat(ctx, t, [m for m in need("msgs", messages) if t < C["DAWN"] or m[0] >= C["DAWN"]])  # a new connection starts with an empty chat
    if t < 2.4:
        text(ctx, "IN THIS TOWN #7", W / 2, 128, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, (2.4 - t) / 0.2))
    for k, wh, am, sp in (("d1", "gravyboat", 3, False), ("d2", "nana_jo", 5, False), ("d3", "mossy_sock", 2, False), ("d4", "forty_one", 41, True)):
        w0 = [(s, w) for s, e, w, q in C["W2"] if q == k]
        t1 = E[k] + (0.42 if k != "d4" else 0.80)
        if k == "d1":
            t1 = E[k] + 0.40
        ui.banner(ctx, t, T[k] - 0.34, t1, wh, am, None, w0, spooky=sp)
    for k, n in (("n38", "38"), ("n39", "39"), ("n40", "40"), ("n41", "41?")):
        nx = {"n38": "n39", "n39": "n40", "n40": "n41", "n41": "d1"}[k]
        a = t - T[k] + 0.02
        if 0 <= a and t < T[nx] - (0.36 if k in ("n40", "n41") else 0.16):
            text(ctx, n, W / 2, 470, 260, RED if k == "n41" else WHT, scale=0.7 + 0.42 * min(1, a / 0.06) - 0.12 * min(1, max(0, a - 0.06) / 0.1))
    if T["own"] + 0.45 <= t < T["n38"] - 0.18:
        a = t - T["own"] - 0.45
        sc = 0.5 + 0.62 * min(1, a / 0.08) - 0.12 * min(1, max(0, a - 0.08) / 0.12)
        text(ctx, "TREES AT HOME: 0", W / 2, 420, 92, YEL, scale=sc, rot=-0.05)
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.8 and t < T["okay"] - 0.2:
            dx, dy, sz = POPS[k % 6]
            sc = 0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15)
            text(ctx, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=sc, alpha=1.0 if a < 0.5 else max(0, (0.8 - a) / 0.3))
    for k, ht in enumerate(C["SNORE"]):
        a = t - ht
        if 0 <= a < 1.0 and t < C["DAWN"] - 0.16:
            text(ctx, "HUSS", (300, 800, 770)[k], (520, 800, 1150)[k], (115, 135, 165)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.08) - 0.12 * min(1, max(0, a - 0.08) / 0.12), alpha=min(1, (1.0 - a) / 0.3), rot=(-0.12, 0.10, 0.0)[k])
    if not (T["HUSS"] <= t < T["okay"] - 0.05):
        ui.caption(ctx, t, [w for w in C["W2"] if w[3][0] != "d" or not w[3][1:].isdigit()], HOT, REDK)
    if dead:
        text(ctx, "CONNECTION LOST", W / 2, 900, 100, WHT)
    if t >= E["d4"] + 1.05:
        a = min(1, (t - E["d4"] - 1.05) / 0.2)
        text(ctx, "PART 2?", W / 2, 430, 170, YEL, scale=0.7 + 0.3 * a, alpha=a)


def frame(i):
    t = i / FPS_
    f = shot(t)
    if C["DAWN"] - 0.16 <= t < C["DAWN"]:
        f = f * 0.05
    return onframe(post(lens(np.clip(f, 0, 255).astype(np.float32)), i), lambda c: words(c, t))


def run(argv, ctx):
    C.update(ctx)
    C["SP"] = json.load(open(os.path.join(HERE, "spots.json")))
    C["hatw"] = [s for s, e, w, k in C["W2"] if k == "d4"][-1]
    D = C["D"]
    mode = argv[2]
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
        for i in range(n * k // m, n * (k + 1) // m):  # "0of2" and "1of2" run side by side
            p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        p.wait()
        print("done", C["TOTAL"])
