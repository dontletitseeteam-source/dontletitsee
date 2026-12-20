"""In This Town #12 "Somewhere to Stand": the pictures. A Christmas Eve prank stream: Dex talks to us (people.py), the chat and the robot see it first
(ui.py). He unplugs the yard inflatables; they go flat one by one; THE STANDER does not (stander.py): it breathes, it has no cord, it comes for the phone.
At home it has found somewhere else to stand: next to the tree. Every shot(t) is keyed to the spoken lines (T[...]) and the events (EV[...])."""
import json, math, os, subprocess
import cv2
import numpy as np
from engine25 import *
from people import Talker
from stander import Stander, Infl
import ui

C, A = {}, {}
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get("IMGDIR", os.path.join(HERE, "img"))
MSK = os.environ.get("MASKDIR", os.path.join(HERE, "masks"))
FPS_ = 30


def need(k, fn):
    if k not in A:
        A[k] = fn()
    return A[k]


def pic(n):
    return need("p_" + n, lambda: load(IMG, n))


def who(n):
    return need("f_" + n, lambda: Talker(imread(IMG, n), cv2.imread(os.path.join(MSK, n + ".png"), 0), C["SP"][n]))


def st():
    return need("stander", lambda: Stander(IMG))


def inf():
    return need("infl", lambda: Infl(IMG))


def hand(t, a=1.0, seed=0.0):
    s = seed
    return (a * (9 * math.sin(t * 1.7 + s) + 5 * math.sin(t * 3.9 + s * 2) + 2 * math.sin(t * 9.1)), a * (8 * math.cos(t * 1.3 + s) + 5 * math.sin(t * 3.1 + s) + 2 * math.sin(t * 8.3)),
            a * (0.5 * math.sin(t * 1.1 + s) + 0.3 * math.sin(t * 2.7)))


def cam(cx, cy, zz, t, a=1.0, seed=0.0, dx=0.0, dy=0.0):
    hx, hy, r = hand(t, a, seed)
    cx, cy = clampc(cx, cy, zz * 0.985)
    return matrix(cx, cy, zz, r, hx + dx, hy + dy)


def fixed(c, dx=0.0, dy=0.0):
    return matrix(*clampc(c[0], c[1], c[2]), c[2], 0, dx, dy)


def at(M, x, y):
    return M[0, 0] * x * SW + M[0, 1] * y * SH + M[0, 2], M[1, 0] * x * SW + M[1, 1] * y * SH + M[1, 2], math.hypot(M[0, 0], M[0, 1])


def blinkt(t, every=2.3):
    u = (t + 0.9) % every
    return max(0.0, 1 - abs(u - 0.08) / 0.08) if u < 0.16 else 0.0


def blur(f, s):
    q = cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(q, (0, 0), s / 4), (W, H), interpolation=cv2.INTER_LINEAR)


def lens(f, k=0.05):
    def mk():
        u, v = (xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)
        q = 1 - k * (1 - (u * u + v * v) * 0.5)
        return ((u * q) * W / 2 + W / 2).astype(np.float32), ((v * q) * H / 2 + H / 2).astype(np.float32)
    mx, my = need(f"lens{k}", mk)
    return cv2.remap(f, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def torn(f, a, t):
    r = np.random.default_rng(int(t * 30))
    f = f.copy()
    for _ in range(int(10 + 16 * a)):
        y, h = int(r.uniform(0, H - 130)), int(r.uniform(14, 120))
        f[y:y + h] = np.roll(f[y:y + h], int(r.uniform(-260, 260) * a), 1)
        if r.random() < 0.4:
            f[y:y + h, :, int(r.integers(0, 3))] *= 0.25
    return f


def grade(f, key):
    """gamma, saturation, colour gain from spots.json"""
    g_, s_, c_ = C["SP"][key]
    g = np.clip(f / 255, 0, 1) ** g_
    lum = g.mean(2, keepdims=True)
    return 255 * np.clip((lum + (g - lum) * s_) * np.array(c_, np.float32), 0, 1)


# ---------------- the yard: the row of inflatables and THE STANDER ----------------
ROW = ("snowman", "reindeer", "penguin", "ginger")


def defl(t):
    """how flat each of the four is (0 standing .. 1 flat)"""
    D = C["DEF"]
    return {n: ease((t - D[i] + 0.02) / 0.55) for i, n in enumerate(ROW)}


def cords(f, M, t, us, slack=0.0):
    """orange extension cords from each base to the left edge (towards the outlet)"""
    S = C["SP"]
    for i, n in enumerate(ROW):
        gx, gy, ht = S["row"][n]
        x, y, z = at(M, gx, gy)
        ex_, ey_, _ = at(M, S["outlet"][0], S["outlet"][1])
        pts = []
        for k in range(17):
            u = k / 16
            px = x + (ex_ - x) * u
            py = y + (ey_ - y) * u + math.sin(u * math.pi) * (30 + 18 * i + 40 * slack) * z / BASE + 6 * z / BASE
            pts.append((int(px), int(py)))
        cv2.polylines(f, [np.int32(pts)], False, (20, 20, 22), max(2, int(9 * z / BASE)), cv2.LINE_AA)
        cv2.polylines(f, [np.int32(pts)], False, (30, 120, 235), max(1, int(6 * z / BASE)), cv2.LINE_AA)
    return f


def row(f, M, t, us=None, show=ROW, gr=None):
    S = C["SP"]
    us = us or {}
    for n in show:
        gx, gy, ht = S["row"][n]
        x, y, z = at(M, gx, gy)
        u = us.get(n, 0.0)
        wob = 0.03 if u < 0.01 else 0.0
        f = inf().draw(f, n, x, y, ht * SH * z, u, t, lean=0.015 * math.sin(t * 1.3 + gx * 9), grade=gr, wob=wob)
    return f


def stander(f, M, t, gx=None, gy=None, ht=None, out=None, gr=None, **k):
    S = C["SP"]
    g0 = S["stander"]
    x, y, z = at(M, gx if gx is not None else g0[0], gy if gy is not None else g0[1])
    return st().draw(f, x, y, (ht or g0[2]) * SH * z, t, grade=gr, out=out, **k)


def shadow(f, M, gx, gy, w, a=0.35):
    x, y, z = at(M, gx, gy)
    m = np.zeros((H, W), np.float32)
    cv2.ellipse(m, (int(x), int(y)), (int(w * z / BASE), int(w * 0.22 * z / BASE)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 9)[..., None] * a
    return f * (1 - m)


def yard(t, M, us=None, sk=None, gr="dusk", show_row=ROW, cord=True, out=None, base=None):
    """the yard picture + cords + the four + THE STANDER (sk = its pose; None = not drawn)"""
    S = C["SP"]
    f = warp(base if base is not None else pic("Y_yard"), M)
    for n in show_row:
        gx, gy, ht = S["row"][n]
        f = shadow(f, M, gx, gy, 120 * ht / 0.2)
    if cord:
        f = cords(f, M, t, us or {}, 1.0 if (us and max(us.values()) > 0.5) else 0.0)
    f = row(f, M, t, us, show_row)
    if sk is not None:
        g0 = S["stander"]
        f = shadow(f, M, sk.get("gx", g0[0]), sk.get("gy", g0[1]), 150)
        f = stander(f, M, t, out=out, **sk)
    return grade(f, gr) if gr else f


def idle(t, k=1.0):
    """THE STANDER pretending to be an inflatable: a slow sway"""
    return dict(lean=0.012 * k * math.sin(t * 1.1), head_ang=0.02 * k * math.sin(t * 0.9 + 1), armL=0.03 * math.sin(t * 1.2), armR=-0.03 * math.sin(t * 1.2 + 0.5))


def breathe(t):
    sn = [q for q in C["SNORE"] if t >= q - 0.05]
    if not sn:
        return 0.0
    a = t - sn[-1] + 0.05
    return math.sin(min(1.0, a / 0.55) * math.pi) if a < 0.55 else 0.0


# ---------------- Dex ----------------
def dex(f, X, Y, s, t, ang=0.0, gr=(1, 1, 1), bob=1.0, talk=True, **k):
    m = float(C["mouth"][min(len(C["mouth"]) - 1, int(t * FPS_))]) if talk else 0.0
    k.setdefault("mouth", m)
    k.setdefault("lid", blinkt(t))
    b = bob * (5 * math.sin(t * 2.3) - 10 * m)
    return who("D_dex").draw(f, X + bob * 6 * math.sin(t * 1.9), Y + b, s, ang + bob * (0.018 * math.sin(t * 1.6) + 0.02 * m * math.sin(t * 5)), np.array(gr, np.float32), **k)


# ---------------- the living room ----------------
def room(t, M, sk=None, gr="eve", out=None):
    S = C["SP"]
    f = warp(pic("H_room"), M)
    if sk is not None:
        g0 = S["rstand"]
        sk = dict(sk)
        f = shadow(f, M, sk.get("gx", g0[0]), sk.get("gy", g0[1]), 110, 0.3)
        f = stander(f, M, t, gx=sk.pop("gx", g0[0]), gy=sk.pop("gy", g0[1]), ht=sk.pop("ht", g0[2]), out=out, gr=sk.pop("gr", None), **sk)
    return grade(f, gr) if gr else f


def treeglow(f, M, t, k=1.0):
    x, y, z = at(M, *C["SP"]["treec"])
    tw = 0.9 + 0.1 * math.sin(t * 3.3)
    g = np.exp(-((xx - x) / (420 * z / BASE)) ** 2 - ((yy - y) / (700 * z / BASE)) ** 2)[..., None]
    return f * (1 + g * 0.25 * k * tw * np.array([0.5, 0.8, 1.2], np.float32))



# ---------------- the outlet: the plugs come out ----------------
def plug_parts():
    """(empty-outlet plate, plugs+cords layer as premultiplied RGBA) in picture space: the orange plugs and every cord under them are cut by colour,
    the wall behind them inpainted, the empty socket pair copied from the upper pair"""
    S = C["SP"]["plug"]
    im = pic("Y_plug")
    x0, y0, x1, y1 = [int(v * d) for v, d in zip(S["box"], (SW, SH, SW, SH))]
    hsv = cv2.cvtColor(np.clip(im, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV)
    orange = (hsv[..., 0] >= 4) & (hsv[..., 0] <= 22) & (hsv[..., 1] > 120) & (hsv[..., 2] > 70)
    dark = (hsv[..., 2] < 95) | ((hsv[..., 1] < 40) & (hsv[..., 2] < 150))
    m = np.zeros(im.shape[:2], np.float32)
    box = np.zeros_like(m)
    box[y0:y1, x0:x1] = 1
    m[(orange | dark) & (box > 0)] = 1
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    lo = int(S["bulbs_y"] * SH)  # no bulbs: only the cords below the outlet's lower edge, and the plugs
    m[:int(S["plugs"][1] * SH)] = 0
    keep = np.zeros_like(m)
    px0, py0, px1, py1 = [int(v * d) for v, d in zip(S["plugs"], (SW, SH, SW, SH))]
    keep[py0:py1, px0:px1] = 1
    m = np.where(np.arange(SH)[:, None] < lo, m * keep, m)
    m = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)), (0, 0), 1.5), 0, 1)
    small = (SW // 2, SH // 2)
    sm = cv2.resize(np.clip(im, 0, 255).astype(np.uint8), small, interpolation=cv2.INTER_AREA)
    mk = (cv2.resize(cv2.dilate(m, np.ones((9, 9), np.uint8)), small) > 0.05).astype(np.uint8)
    fill = cv2.resize(cv2.inpaint(sm, mk, 7, cv2.INPAINT_TELEA), (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    plate = im * (1 - m[..., None]) + fill * m[..., None]
    ux0, uy0, ux1, uy1 = [int(v * d) for v, d in zip(S["upper"], (SW, SH, SW, SH))]
    dy = int(S["shift"] * SH)
    patch = plate[uy0:uy1, ux0:ux1].copy()
    a = np.ones(patch.shape[:2], np.float32)
    a = cv2.GaussianBlur(np.pad(a[6:-6, 6:-6], 6), (0, 0), 3)[..., None]
    plate[uy0 + dy:uy1 + dy, ux0:ux1] = plate[uy0 + dy:uy1 + dy, ux0:ux1] * (1 - a) + patch * a
    layer = np.dstack([im * m[..., None], m * 255]).astype(np.float32)
    return plate, layer


def outlet(t, M, pull=0.0):
    """pull 0 = plugged in, 1 = yanked out and gone down"""
    if pull <= 0:
        return grade(warp(pic("Y_plug"), M), "dusk")
    plate, layer = need("plugparts", plug_parts)
    f = warp(plate, M)
    dy = pull * 0.55 * SH
    M2 = M.copy()
    M2[1, 2] += dy * M[1, 1]
    o = cv2.warpAffine(layer, M2, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    if 0 < pull < 1:
        o = cv2.blur(o, (3, int(9 + 70 * math.sin(pull * math.pi)) | 1))
    a = o[..., 3:] / 255
    f = f * (1 - a) + o[..., :3]
    return grade(f, "dusk")

# ---------------- the shots ----------------
def shot(t):
    T, E, S, EV = C["T"], C["END"], C["SP"], C["EV"]
    if t < T["stand"] - 0.05:  # frame 1: the rule; the row behind Dex, the tall one tilts its head at 0.45 s
        pu = ease((t - C["W2"][8][0] + 0.03) / 0.10) if len(C["W2"]) > 8 else 0.0
        zz = 1.0 + 0.04 * t / 3 + 0.07 * pu
        M = cam(*S["selfc"], zz, t, 1.0)
        tilt = ease((t - 0.35) / 0.35)
        sk = dict(idle(t), head_ang=0.24 * tilt + 0.02 * math.sin(t))
        f = yard(t, M, None, sk)
        return dex(f, *S["dexpos"], t)
    if t < T["prank"] - 0.05:  # "They're not for us. They're so it has somewhere to stand." over his shoulder, push in on it
        v = ease((t - T["stand"]) / (E["stand"] - T["stand"] + 0.2))
        c = lerp(S["selfc"], S["standc"][:2], v)
        zz = 1.0 + (S["standc"][2] - 1.0) * v
        M = cam(c[0], c[1], zz, t, 0.8)
        f = yard(t, M, None, dict(idle(t), head_ang=0.24))
        if v < 0.6:
            f = dex(f, S["dexpos"][0] - 900 * v, S["dexpos"][1] + 200 * v, S["dexpos"][2], t, talk=True)
        return f
    if t < T["d1"] - 0.30:  # "Prank stream. I'm unplugging the whole street." Dex close, smug; the yard soft behind him
        p = ease((t - T["street"] + 0.04) / 0.12)
        M = cam(*S["selfc"], 1.05 + 0.05 * p, t, 1.0)
        f = blur(yard(t, M, None, dict(idle(t), head_ang=0.24)), 5 + 3 * p)
        X, Y, s = S["dexclose"]
        return dex(f, X + 20 * p, Y, s + 0.06 * p, t, smile=0.0, ang=-0.04)
    if t < T["story"] - 0.04:  # the robot: "Bro. Which one is it?" the whole row, still
        v = t - T["d1"] + 0.30
        M = cam(*S["widec"][:2], S["widec"][2] * (1 + 0.02 * v), t, 0.6)
        return yard(t, M, None, dict(idle(t), head_ang=0.24 - 0.05 * ease(v / 1.2)))
    if t < EV["unp"]:  # "It's a story, chat. Three, two, one." the outlet: a punch-in on every count
        v = t - T["story"]
        n = sum(1 for i in range(3) if t >= C["W3"][i])
        zz = S["plugc"][2] * (1 + 0.04 * v + 0.07 * n)
        d = shake(t, 6 * max(0, 1 - (t - (C["W3"][n - 1] if n else 0)) / 0.2)) if n else (0, 0)
        M = cam(S["plugc"][0], S["plugc"][1], zz, t, 0.6, dx=d[0], dy=d[1])
        return outlet(t, M, 0.0)
    if t < EV["unp"] + 0.40:  # yank: the plugs and cords fly down out of the sockets, the camera jerks
        a = (t - EV["unp"]) / 0.40
        d = shake(t, 22 * max(0, 1 - a))
        M = cam(S["plugc"][0], S["plugc"][1], S["plugc"][2] * (1.21 + 0.06 * a), t, 0.6, dx=d[0], dy=d[1])
        f = outlet(t, M, ease(a * 1.6))
        fl = max(0, 1 - a * 5) * 0.6
        return f * (1 - fl) + 255 * fl
    if t < T["one"] - 0.05:  # they go flat one by one, a punch on each
        us = defl(t)
        n = sum(1 for q in C["DEF"] if t >= q)
        last = C["DEF"][n - 1] if n else EV["unp"]
        d = shake(t, 5 * max(0, 1 - (t - last) / 0.25))
        zz = S["widec"][2] * (1 + 0.025 * n)
        M = cam(S["widec"][0], S["widec"][1], zz, t, 0.4, dx=d[0], dy=d[1])
        return yard(t, M, us, dict(idle(t, 0.5), head_ang=0.19))
    us = {n: 1.0 for n in ROW}
    if t < T["BREATH"]:  # "And one that doesn't go down." slow push to it, alone among the flat ones
        v = ease((t - T["one"]) / (T["BREATH"] - T["one"]))
        c = lerp(S["widec"], S["alonec"], v)
        M = cam(c[0], c[1], c[2], t, 0.3)
        return yard(t, M, us, dict(head_ang=0.19, lean=0.0))
    if t < T["d2"] - 0.05:  # it breathes: three slow huss; the body swells, breath fog from the painted smile
        v = t - T["BREATH"]
        M = cam(*S["breathc"][:2], S["breathc"][2] * (1 + 0.03 * v), t, 0.25)
        b = breathe(t)
        o = {}
        f = yard(t, M, us, dict(head_ang=0.19 + 0.03 * b, breath=b, armL=0.04 * b, armR=-0.04 * b), out=o)
        if "mouth" in o:
            sn = [q for q in C["SNORE"] if t >= q]
            if sn:
                a = t - sn[-1]
                f = puff(f, o["mouth"][0] + 20 + 60 * a, o["mouth"][1] - 10 - 50 * a, 70 + 110 * a, 0.55 * max(0, 1 - a / 0.8))
        return f
    if t < T["plug"] - 0.05:  # "That one doesn't have a cord." ground level: flat ones on their bases with cords, its two round feet with none
        v = t - T["d2"] + 0.05
        M = cam(*S["feetc"][:2], S["feetc"][2] * (1 + 0.03 * v), t, 0.3)
        return yard(t, M, us, dict(head_ang=0.19))
    if t < T["plug2"] - 0.04:  # "Plug them back in." Dex, scared, the yard behind
        M = cam(*S["selfc"], 1.08, t, 1.8, seed=2)
        f = yard(t, M, us, dict(head_ang=0.10, lean=0.0))
        f = grade(f, "dim")
        return dex(f, *S["dexscared"], t, wide=0.8, gr=(0.95, 0.95, 1.0), bob=1.6)
    if t < T["HUSS"] - 0.04:  # "Plug them back in!" -> its head turns to the phone, the painted eyes open; it steps out of the row
        e = ease((t - EV["turn"]) / 0.16)
        stp = [EV["step"], EV["step"] + 0.38]
        k = sum(1 for q in stp if t >= q)
        q = (k - 1 + ease((t - stp[k - 1]) / 0.25)) if k else 0.0
        zz = S["widec"][2] * (1 + 0.10 * q)
        M = cam(S["widec"][0], S["widec"][1] - 0.02 * q, zz, t, 0.7)
        g0 = S["stander"]
        sk = dict(gy=g0[1] + 0.03 * q, head_ang=0.19 * (1 - e) - 0.02 * e, eyes=e, look=(0.0, 0.3 * e), hipL=0.22 * math.sin(q * math.pi),
                  hipR=-0.22 * math.sin(q * math.pi), armL=0.08 + 0.30 * e, armR=-0.08 - 0.30 * e, mouth=0.25 * e)
        f = yard(t, M, us, sk)
        return grade(f, "dim")
    if t < C["DAWN"] - 0.05:  # HUSS x6: it runs at the phone, its face closer every breath, the smile opens wider than its face
        HU = C["HUSS"]
        k = sum(1 for h_ in HU if t >= h_)
        last = max([h_ for h_ in HU if t >= h_], default=HU[0])
        d = shake(t, 16 * max(0, 1 - (t - last) / 0.3))
        zz = S["widec"][2] * 1.8
        M = matrix(*clampc(S["widec"][0], 0.45, zz), zz, 0, d[0], d[1])
        f = grade(blur(yard(t, M, us, None, gr=None), 10), "dim")
        sp = st()
        h = 3000 * (1 + 0.12 * k + 0.15 * (t - HU[0]))
        mo = min(1.6, 0.27 * k + 0.30 * ease((t - last) / 0.1))
        X, Y = sp.feet_for(540 + d[0], 760 + d[1] - 30 * k, h, head_ang=0.04 * math.sin(t * 7))
        f = sp.draw(f, X, Y, h, t, head_ang=0.04 * math.sin(t * 7), eyes=1.0, mouth=mo, parts=("body", "armL", "armR", "head"), armL=0.5, armR=-0.5,
                    grade=np.array(S["thing_dim"], np.float32))
        g = (t - (C["DAWN"] - 0.30)) / 0.25
        return torn(f, g, t) if g > 0 else f
    if t < T["home"] - 0.30:  # connection lost
        return np.zeros((H, W, 3), np.float32) + 6
    # ---------------- home ----------------
    TR = np.array(S["thing_room"], np.float32)
    STILL = dict(head_ang=0.32, lean=-0.04, gr=TR)
    if t < T["hates"] - 0.04:  # home, door locked, relieved; it already stands beside the tree (the chat sees it, he does not)
        M = cam(*S["roomc"], 1.0 + 0.02 * (t - T["home"]), t, 1.0)
        f = treeglow(room(t, M, STILL), M, t)
        return dex(f, *S["dexroom"], t, gr=(1.02, 1.0, 0.98))
    if t < T["d3"] - 0.30:  # "No inflatables here. My mom hates them." Dex close; behind him, soft, the stripes
        M = cam(S["roomc"][0] + 0.06, S["roomc"][1], 1.15, t, 1.0)
        f = blur(treeglow(room(t, M, STILL), M, t), 6)
        X, Y, s = S["dexclose_r"]
        return dex(f, X, Y, s, t, gr=(1.02, 1.0, 0.98), smile=0.0)
    if t < T["typing"] - 0.04:  # the robot: "Then where is it going to stand?" over his shoulder: it, perfectly still
        v = t - T["d3"] + 0.30
        M = cam(*S["overc"][:2], S["overc"][2] * (1 + 0.025 * v), t, 0.6)
        f = treeglow(room(t, M, STILL), M, t)
        X, Y, s = S["dexover"]
        return dex(f, X, Y, s, t, talk=False, gr=(0.85, 0.85, 0.85))
    if t < T["REVEAL"]:  # "Chat? Why is everybody typing, next to the tree?" Dex close, confused, eyes widening
        q = ease((t - T["typing"]) / 1.6)
        M = cam(S["roomc"][0] + 0.06, S["roomc"][1], 1.15 + 0.05 * q, t, 1.2)
        f = blur(treeglow(room(t, M, STILL), M, t), 6)
        X, Y, s = S["dexclose_r"]
        return dex(f, X, Y + 10 * q, s + 0.05 * q, t, gr=(1.02, 1.0, 0.98), wide=0.7 * q)
    if t < T["MORN"] - 0.02:  # the camera leaves him and finds it: very still next to the tree, cap bent against the ceiling
        v = ease((t - T["REVEAL"]) / 1.3)
        c = lerp(S["roomc"] + [1.0], S["revealc"], v)
        zz = c[2] * (1 + 0.04 * max(0, t - T["REVEAL"] - 1.3))
        M = cam(c[0], c[1], zz, t, 0.5)
        f = room(t, M, dict(head_ang=0.32, lean=-0.04, gr=np.array(S["thing_room"], np.float32), eyes=0.35 * ease((t - E["found"] - 0.1) / 0.2)))
        f = treeglow(f, M, t)
        X, Y, s = S["dexroom"]
        if v < 0.7:
            f = dex(f, X - 700 * v, Y + 100 * v, s, t, talk=False, wide=0.9)
        return f
    if t < T["merry"] - 0.05:  # CHRISTMAS MORNING card
        return np.zeros((H, W, 3), np.float32) + np.array([18, 22, 40], np.float32)
    # Christmas morning: Dex in front, it next to the tree with a big red bow; then closer on it; at the end it turns its head to us
    turn = ease((t - C["LAST"]) / 0.35)
    pose = dict(head_ang=0.32 * (1 - turn) + 0.05 * turn, lean=-0.04, bow=1.0, gr=np.array(S["thing_morn"], np.float32), eyes=turn, mouth=0.45 * turn,
                look=(-0.4 * turn, 0.2 * turn))
    if t < T["deco"] - 0.04:
        M = cam(*S["mornc"], 1.0 + 0.03 * (t - T["merry"]), t, 0.8)
        f = room(t, M, pose, gr="morn")
        return dex(f, *S["dexmorn"], t, gr=(1.04, 1.03, 1.0), lid=0.45 if t > T["merry"] + 0.2 else blinkt(t))
    v = t - T["deco"]
    d = shake(t, 10 * max(0, 1 - (t - C["LAST"]) / 0.3)) if t > C["LAST"] else (0, 0)
    M = cam(*S["bowc"][:2], S["bowc"][2] * (1 + 0.02 * v + 0.10 * turn), t, 0.5, dx=d[0], dy=d[1])
    f = room(t, M, pose, gr="morn")
    X, Y, s = S["dexbow"]
    return dex(f, X, Y, s, t, gr=(1.04, 1.03, 1.0), lid=0.45)


# ---------------- words on screen ----------------
HOT = {"inflatables", "unplug", "stand", "stand.", "prank", "street", "story", "one", "down", "plug", "home", "locked", "hates", "tree", "tree?", "found", "decoration"}
REDK = {"one", "d2", "found", "deco", "d3"}
POPS = [(-270, -420, 150), (270, 400, 120), (-260, -480, 165), (250, 430, 140), (-250, -440, 150), (230, 420, 180)]
NM = ["snowday_sam", "kev_irl", "lilmittens", "frostbyte", "auntie_jo", "no_cord"]


def viewers(t):
    T, E, EV = C["T"], C["END"], C["EV"]
    ks = [(0, 2140), (T["prank"], 3900), (T["d1"], 8120), (EV["unp"], 15300), (T["one"], 29870), (T["d2"], 33010), (T["HUSS"], 41998), (C["DAWN"], 42000),
          (T["home"], 51200), (T["typing"], 64010), (T["REVEAL"], 88888), (T["merry"], 120400), (C["TOTAL"], 121003)]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if a <= t < b:
            return x + (y - x) * ((t - a) / max(0.01, b - a)) ** 0.8
    return ks[-1][1]


def messages():
    T, E, EV = C["T"], C["END"], C["EV"]
    W3 = C["W3"]
    m = [(0.05, "kev_irl", "first"), (0.45, "lilmittens", "who is the tall one"), (T["rule"] + 1.6, "snowday_sam", "it moved its head"), (T["stand"] + 0.3, "frostbyte", "IT MOVED"),
         (T["stand"] + 1.3, "auntie_jo", "dex dont"), (T["prank"] + 0.2, "kev_irl", "LMAOOO"), (T["street"] + 0.4, "lilmittens", "bro its christmas"),
         (T["d1"] + 0.7, "snowday_sam", "THE TALL ONE"), (T["d1"] + 1.3, "frostbyte", "obviously the tall one"), (T["story"] + 0.3, "auntie_jo", "DONT"),
         (W3[0] + 0.1, "kev_irl", "3"), (W3[1] + 0.1, "lilmittens", "2"), (W3[2] + 0.1, "snowday_sam", "1"), (C["DEF"][0] + 0.25, "frostbyte", "RIP snowman"),
         (C["DEF"][1] + 0.25, "kev_irl", "noooo"), (C["DEF"][2] + 0.25, "lilmittens", "the penguin"), (C["DEF"][3] + 0.25, "auntie_jo", "lmao"),
         (T["one"] + 0.4, "snowday_sam", "why is it still up"), (T["one"] + 1.0, "frostbyte", "ITS BREATHING"), (C["SNORE"][1] + 0.2, "kev_irl", "HUSS?"),
         (C["SNORE"][2] + 0.3, "lilmittens", "thats not air"), (T["d2"] + 0.8, "auntie_jo", "NO CORD"), (T["plug"] + 0.2, "snowday_sam", "RUN"),
         (T["plug2"] + 0.2, "frostbyte", "ITS LOOKING AT US"), (EV["turn"] + 0.3, "kev_irl", "DEX RUN"), (T["home"] + 0.4, "lilmittens", "u ok??"),
         (T["home"] + 1.1, "snowday_sam", "uhh"), (T["hates"] + 0.3, "frostbyte", "dex"), (T["hates"] + 0.9, "auntie_jo", "DEX"),
         (T["d3"] + 0.7, "kev_irl", "next to the tree"), (T["d3"] + 1.2, "lilmittens", "NEXT TO THE TREE"), (T["typing"] + 0.4, "snowday_sam", "NEXT TO THE TREE"),
         (T["typing"] + 0.9, "frostbyte", "NEXT TO THE TREE"), (T["typing"] + 1.4, "auntie_jo", "DONT TURN AROUND"), (T["REVEAL"] + 0.5, "kev_irl", "bro"),
         (T["merry"] + 0.3, "lilmittens", "merry christmas dex"), (T["merry"] + 1.2, "snowday_sam", "is that a bow"), (T["deco"] + 0.6, "frostbyte", "it looks so happy"),
         (C["LAST"] + 0.25, "no_cord", "merry christmas")]
    return sorted(m)


def words(ctx, t):
    T, E, EV = C["T"], C["END"], C["EV"]
    dead = C["DAWN"] - 0.05 <= t < T["home"] - 0.30
    card = T["MORN"] - 0.02 <= t < T["merry"] - 0.05
    if not card:
        ui.live(ctx, t, viewers(t), not dead, title="DEX UNPLUGS THE STREET" if t < C["DAWN"] else "DEX IS HOME")
    if not dead and not card:
        ui.chat(ctx, t, need("msgs", messages))
    if t < 2.4:
        text(ctx, "IN THIS TOWN #12", W / 2, 128, 62, YEL, alpha=min(1, (2.4 - t) / 0.2))
    for k, wh, am in (("d1", "kev_irl", 5), ("d2", "frostbyte", 2), ("d3", "auntie_jo", 10)):
        w0 = [(s, w) for s, e, w, q in C["W2"] if q == k]
        ui.banner(ctx, t, T[k] - 0.34, E[k] + 0.42, wh, am, None, w0)
    if C["W3"][0] - 0.05 <= t < EV["unp"] + 0.5:  # the countdown
        for i, s in enumerate(("3", "2", "1")):
            a = t - C["W3"][i]
            nxt = C["W3"][i + 1] if i < 2 else EV["unp"]
            if 0 <= a and t < nxt:
                text(ctx, s, W / 2, 700, 300, WHT, scale=0.6 + 0.5 * min(1, a / 0.07) - 0.1 * min(1, max(0, a - 0.07) / 0.1))
        a = t - EV["unp"]
        if 0 <= a < 0.5:
            text(ctx, "UNPLUGGED", W / 2, 700, 150, RED, scale=0.6 + 0.5 * min(1, a / 0.07), rot=-0.06)
    for k, ht in enumerate(C["SNORE"]):
        a = t - ht
        if 0 <= a < 0.8 and t < T["d2"] - 0.05:
            text(ctx, "HUSS", (300, 790, 830)[k], (1000, 820, 1080)[k], (110, 130, 150)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.08) - 0.12 * min(1, max(0, a - 0.08) / 0.12),
                 alpha=min(1, (0.8 - a) / 0.3), rot=(-0.12, 0.10, 0.0)[k])
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.8 and t < C["DAWN"] - 0.05:
            dx, dy, sz = POPS[k % 6]
            sc = 0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15)
            text(ctx, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=sc, alpha=1.0 if a < 0.5 else max(0, (0.8 - a) / 0.3))
    if T["d2"] + 0.2 <= t < T["plug"] - 0.05:  # NO CORD tag pointing at its feet
        a = t - T["d2"] - 0.2
        text(ctx, "NO CORD", C["SP"]["nocord"][0], C["SP"]["nocord"][1], 110, RED, scale=0.5 + 0.6 * min(1, a / 0.08), rot=-0.05)
    if card:
        a = t - T["MORN"]
        text(ctx, "CHRISTMAS MORNING", W / 2, 900, 96, WHT, alpha=min(1, a / 0.12))
    if not (T["HUSS"] <= t < T["home"] - 0.3) and not card:
        ui.caption(ctx, t, [w for w in C["W2"] if w[3][0] != "d" or not w[3][1:].isdigit()], HOT, REDK)
    if dead:
        text(ctx, "CONNECTION LOST", W / 2, 900, 100, WHT)
    if t >= C["LAST"] + 0.45:
        a = min(1, (t - C["LAST"] - 0.45) / 0.2)
        text(ctx, "DO YOU HAVE INFLATABLES?", W / 2, 560, 84, YEL, scale=0.7 + 0.3 * a, alpha=a)
        text(ctx, "YES / NO", W / 2, 680, 120, WHT, scale=0.7 + 0.3 * a, alpha=a)


def frame(i):
    t = i / FPS_
    f = shot(t)
    return onframe(post(lens(np.clip(f, 0, 255).astype(np.float32)), i), lambda c: words(c, t))


def run(argv, ctx):
    C.update(ctx)
    C["SP"] = json.load(open(os.path.join(HERE, "spots.json")))
    C["W3"] = [s for s, e, w, k in C["W2"] if k == "three"][:3]
    ui.NAMES.update({n: i for i, n in enumerate(NM)})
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
        for i in range(n * k // m, n * (k + 1) // m):
            p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        p.wait()
        print("done", C["TOTAL"])
