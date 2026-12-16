"""In This Town #6 "Don't Move It Back": the pictures. Every shot(t) is keyed to the spoken words (T[...]). The doll is a puppet (puppet.py)."""
import json, math, os, subprocess
import cv2
import numpy as np
from engine25 import *
from puppet import Puppet, blink, door_leaf

C, A = {}, {}  # context from build.py, loaded pictures
HERE = os.path.dirname(os.path.abspath(__file__))
FPS_ = 30


def need(name, fn):
    if name not in A:
        A[name] = fn()
    return A[name]


def pic(stem):
    return need("p_" + stem, lambda: load(C["IMGDIR"], stem))


def dep(stem):
    def f():
        d = cv2.resize(imread(C["DEPDIR"], stem, 0), (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        return cv2.GaussianBlur(cv2.dilate(d, np.ones((9, 9), np.uint8)), (0, 0), 5)
    return need("d_" + stem, f)


def P(key):
    return need("u_" + key, lambda: Puppet(key, C["SC"], C["IMGDIR"], C["MASKDIR"]))


def still(stem, c, zz, px=0.0, py=0.0, d=(0, 0), d0=0.55):
    return depthcam(pic(stem), dep(stem), *c, zz, px=px, py=py, d0=d0, dx=d[0], dy=d[1])


CANDLE = np.exp(-(((xx - 230) / 520) ** 2 + ((yy - 1080) / 560) ** 2))[..., None]


def night(f, k=1.0, t=0.0):
    """the same room with the lights off: cold and dark, lit by the candles on the left"""
    g = f / 255
    lum = g.mean(2, keepdims=True)
    cold = (g * 0.55 + lum * 0.45) ** 1.25 * np.array([0.92, 0.66, 0.50], np.float32) * 0.92
    fl = 0.95 + 0.05 * math.sin(t * 13.0) * math.sin(t * 7.3)
    warm = (g * 0.8 + lum * 0.2) * np.array([0.50, 0.80, 1.08], np.float32)
    c = cold * (1 - 0.75 * CANDLE * fl) + warm * 0.95 * CANDLE * fl
    hot = np.clip((g[..., 2:] - 0.90) * 9, 0, 1) * np.clip((g[..., 2:] - g[..., :1] - 0.12) * 6, 0, 1) * np.clip((yy - 930) / 60, 0, 1)[..., None]
    return 255 * np.clip(g * (1 - k) + (c * (1 - hot) + g * hot) * k, 0, 1)


def sunny(f):
    """the opening: bright, warm, colourful (hookcheck: V >= 130, S >= 100)"""
    g = np.clip(f / 255, 0, 1) ** 0.72
    lum = g.mean(2, keepdims=True)
    return 255 * np.clip((lum + (g - lum) * (1.42 - 0.40 * np.clip((lum - 0.62) / 0.25, 0, 1))) * np.array([0.95, 1.01, 1.05], np.float32), 0, 1)


def step(t, hz=12):
    """stop-motion time: the doll moves in jerks"""
    return math.floor(t * hz) / hz


def thump(t, t0, a, dur=0.35):
    v = t - t0
    return shake(t, a * max(0.0, 1 - v / dur)) if v >= 0 else (0, 0)


def eyes(f, M, pts, r, a, t):
    """two pale eyes in the dark (picture coordinates), with a soft glow"""
    if a <= 0.01:
        return f
    for x, y in pts:
        sx = M[0, 0] * x * SW + M[0, 1] * y * SH + M[0, 2]
        sy = M[1, 0] * x * SW + M[1, 1] * y * SH + M[1, 2]
        rr = r * SW * math.hypot(M[0, 0], M[0, 1])
        d2 = ((xx - sx) / rr) ** 2 + ((yy - sy) / (rr * max(0.08, min(1, a * 1.3)))) ** 2
        core = np.clip((1.15 - np.sqrt(d2)) * 4, 0, 1)[..., None] * min(1, a * 2)
        glow = np.exp(-d2 * 0.16)[..., None] * 0.35 * a
        f = f * (1 - core) + np.array([235, 246, 250], np.float32) * core + np.array([190, 215, 225], np.float32) * glow * (1 - core)
    return f


def put_back(t, key, t0, tb):
    """"I put it back": the doll falls into its place on the shelf and lands on "back" """
    v = t - tb
    S = C["SP"][key]
    fall = min(1.0, max(0.0, (t - t0) / max(0.05, tb - t0)))
    off = (0, -1500 * (1 - fall ** 2)) if v < 0 else (0, 14 * math.sin(min(v, 0.3) * 21) * math.exp(-v * 9))
    d = thump(t, tb, 13)
    sw = 0.16 * math.sin(max(0, v) * 13) * math.exp(-max(0, v) * 4) if v > 0 else 0.1
    f = P(key).draw(*S["c"], S["z"] + 0.05 * max(0, v), 0, *d, pose={"legL": sw, "legR": -sw * 0.8, "armL": sw * 0.5, "armR": -sw * 0.5, "head": 0.3 * sw},
                    face=dict(look=(0, 0.02), lid=1.0 if 0 <= v < 0.10 else blink(t, 0.6), mouth="smile"), off=off)
    return night(f, 0.85, t)


def shot(t):
    T = C["T"]
    f = shot_(t)
    if t < T["ours"]:
        return sunny(f)
    if T["n1"] <= t < T["put1"] - 0.04 or T["n2"] <= t < T["put2"] - 0.04 or T["n3"] <= t < T["tape"] - 0.10 or T["open"] - 0.12 <= t < T["never"] - 0.04 \
            or T["hold"] - 0.06 <= t < T["rip"] - 0.04 or T["any"] - 0.06 <= t < T["mom"] - 0.08:
        return 255 * np.clip(f / 255, 0, 1) ** 0.84  # night, but readable on a phone
    return f


def shot_(t):
    T, HU, LA, S = C["T"], C["HUSS"], C["LAST"], C["SP"]
    if t < T["ours"]:  # ------------------------------------------------ the rule
        H_ = P("H")
        arm = back((t - 0.18) / 0.34)
        sway = 0.02 * math.sin(t * 2.1)
        pose = {"armL": -0.55 * (1 - arm) + 0.5 * sway, "legL": sway, "legR": -sway}
        d = thump(t, 0.42, 8)
        if t < T["doll"] - 0.04:
            look = (-0.28, 0.12) if t > 0.15 else (0.30, 0.0)
            return H_.draw(0.52, 0.45, 0.92 + 0.05 * t, 0, *d, pose=pose, sh=0.3 + 0.7 * min(1, max(0, arm)), face=dict(look=look, wide=1.05))
        if t < T["moves"] - 0.04:
            v = t - T["doll"]
            u = ease(v / 0.16)
            cx, cy = lerp((0.52, 0.45), S["hdoll"], u)
            return H_.draw(cx, cy, 1.0 + 0.42 * u + 0.05 * v, 0, *d, pose=pose, face=dict(look=(-0.28, 0.12), lid=blink(t, 1.7), wide=1.1))
        if t < T["you"] - 0.04:  # "moves every night": stop-motion jerks, the whole body
            v = t - T["moves"]
            q = step(t)
            j = lambda a, k: a * math.sin(q * k)
            pose = {"head": j(0.16, 9.1), "legL": j(0.10, 7.3), "legR": j(0.12, 8.7), "armR": j(0.20, 10.3), "armL": -0.10 + j(0.07, 11.9)}
            return H_.draw(*S["hfull"], 0.99 + 0.05 * v, 0, *thump(t, T["moves"], 9), pose=pose, face=dict(look=(-0.28 + j(0.10, 13), 0.10), wide=1.25))
        if t < T["moveit"] - 0.03:  # "You never": his face, the hand on his shoulder
            v = t - T["you"]
            return H_.draw(*S["hkid"], 2.05 + 0.10 * v, 0, *thump(t, T["you"], 6), pose={"armL": 0.0}, face=dict(look=(-0.28, 0.12)))
        v = t - T["moveit"]  # "move it back": it looks at US
        u = ease(v / 0.12)
        return H_.draw(*S["hface"], 2.1 + 0.16 * v, 0, pose={"head": 0.12 * u}, face=dict(look=(-0.28 + 0.26 * u, 0.12 - 0.08 * u), wide=1.1 + 0.9 * ease((v - 0.15) / 0.6), eye=1.0 + 0.22 * ease((v - 0.15) / 0.6)))
    if t < T["n1"]:  # "Ours came with the house."
        v = t - T["ours"]
        tl = 0.16 * ease((t - T["house"]) / 0.12)
        return P("SH1").draw(*S["SH1"]["c"], S["SH1"]["z"] - 0.1 + 0.14 * v, 0, pose={"head": tl}, face=dict(look=(0.0, 0.02), lid=blink(t - T["house"], 0.0, 9), wide=1.0))
    if t < T["put1"] - 0.04:  # NIGHT 1: the stairs
        v, L = t - T["n1"], T["put1"] - T["n1"]
        u = ease(v / L)
        cx, cy = lerp(S["ST"]["c0"], S["ST"]["c1"], u)
        tr = ease((t - T["stairs"]) / 0.15)
        return P("ST").draw(cx, cy, 1.0 + 0.95 * u, 0, pose={"head": -0.14 * tr, "legL": 0.05 * math.sin(step(t) * 9) * (1 - tr)},
                            face=dict(look=(0.25 - 0.25 * tr, 0.03), lid=blink(t, 0.3), wide=1.0))
    if t < T["toy"] - 0.04:
        return put_back(t, "SH1", T["put1"], T["back1"])
    if t < T["n2"]:  # "It's a toy."
        v = t - T["toy"]
        return still("K_toy", S["toy"], 1.22 + 0.16 * v, px=-20 + 44 * v)
    if t < T["put2"] - 0.04:  # NIGHT 2: the hall, and it grows
        v = t - T["n2"]
        g = 0.0
        for i in range(5):
            g += 0.2 * ease((t - (T["tallw"] - 0.06 + 0.075 * i)) / 0.05)
        spec = C["SC"]["HL"]["dolls"][0]
        foot = (spec["legL"][-1][0], spec["legL"][-1][1])
        ln = (foot[1] - spec["hips"][1]) * SH
        k = 0.85 * g
        mv = {n: (0, -k * ln) for n in ("armL", "armR", "body", "kerchief", "head")}
        sz = {"legL": (1.0, 1 + k, foot), "legR": (1.0, 1 + k, (spec["legR"][-1][0], spec["legR"][-1][1]))}
        sz.update({n: (1.0, 1 + 0.35 * k, spec[n][0]) for n in ("armL", "armR")})
        u = ease(v / (T["put2"] - T["n2"]))
        cx, cy = lerp(S["HL"]["c0"], S["HL"]["c1"], u)
        return P("HL").draw(cx, cy, 1.02 + 0.16 * u, 0, *thump(t, T["tallw"], 6), pose={"head": 0.05 * math.sin(step(t) * 5)}, move=mv, size=sz)
    if t < T["n3"]:
        return put_back(t, "SH2", T["put2"], T["back2"])
    if t < T["tape"] - 0.10:  # NIGHT 3: the basement door
        return goalie(t)
    if t < T["taped"] - 0.04:  # "So I"
        v = t - T["tape"]
        return still("K_tape", S["tape"], 1.15 + 0.22 * v, px=-18 + 50 * v)
    if t < T["three"] - 0.42:  # "taped it to the shelf": one strip after the other
        v = t - T["taped"]
        n = int(max(0, (v - 0.14) // 0.2 + 1))
        skip = [f"tape{i}" for i in range(n, 9)]
        sz = {f"tape{i}": (1 + 0.5 * max(0, 1 - (v - 0.14 - 0.2 * i) / 0.07),) * 2 + (S["SH3"]["tp"],) for i in range(3)}
        last = T["taped"] + 0.14 + 0.2 * min(2, max(0, n - 1))
        return P("SH3").draw(*S["SH3"]["c"], S["SH3"]["z"] + 0.07 * v, 0, *thump(t, last, 9, 0.2), skip=skip, size=sz,
                             face=dict(look=(0, 0.02), lid=1.0 if 0 <= t - last < 0.09 else 0.0, mouth="smile" if n < 3 else "flat"))
    if t < T["open"] - 0.12:  # "Three a.m., I heard the basement": its eyes go to the side first
        v = t - T["three"] + 0.42
        u = ease((t - T["heard"]) / 0.14)
        cx, cy = lerp(S["SH3"]["c"], S["SH3"]["f"], ease(v / 1.7))
        f = P("SH3").draw(cx, cy, S["SH3"]["z"] + 0.75 * ease(v / 1.7), 0, *(shake(t, 2.2) if u > 0 else (0, 0)), pose={"head": 0.0},
                          face=dict(look=(0.34 * u, 0.02), mouth="flat" if u < 0.5 else "o", wide=1.0 + 0.2 * u, lid=blink(t, 0.9)))
        return night(f, 1.0, t)
    if t < T["never"] - 0.04:  # the door opens; huss
        return opening(t)
    if t < T["hold"] - 0.06:  # "It was never coming for me."
        v = t - T["never"]
        return still("K_scared", S["scared"], 1.25 + 0.16 * v, px=-16 + 18 * v, d=(1.6 * math.sin(t * 43), 0))
    if t < T["rip"] - 0.04:  # "It was holding the door shut. Every single night."
        return holding(t)
    if t < T["sorry"] - 0.04:  # "I ripped off the tape."
        v = t - T["ripped"]
        mv, ps, skip = {}, {}, []
        for i in range(3):
            a = v - 0.10 * i
            if a > 0:
                s_ = (-1, 1, -1)[i]
                mv[f"tape{i}"], ps[f"tape{i}"] = (s_ * 2600 * a, -900 * a + 2600 * a * a), s_ * 5 * a
            if a > 0.55:
                skip.append(f"tape{i}")
        f = P("SH3").draw(*S["SH3"]["c"], S["SH3"]["z"] + 0.06 * max(0, v), 0, *thump(t, T["ripped"], 10), move=mv, pose=ps, skip=skip,
                          face=dict(look=(0.0, 0.02), mouth="o" if 0 < v < 0.35 else "flat", lid=1.0 if 0 <= v < 0.12 else 0.0))
        return night(f, 0.9, t)
    if t < T["todoll"] - 0.04:  # "I said sorry."
        v = t - T["sorry"]
        return lift(still("K_sorry", S["sorry"], 1.30 + 0.08 * v, px=14 - 22 * v))
    if t < T["point"] - 0.04:  # "To a doll." a long look, one slow blink
        v = t - T["todoll"]
        b = math.sin(min(1, max(0, (v - 0.42) / 0.30)) * math.pi)
        return night(P("SH2").draw(*S["SH2"]["f"], 1.75 + 0.05 * v, 0, pose={"head": 0.10 * ease((v - 0.2) / 0.5)}, face=dict(look=(0, 0.03), mouth="flat", wide=0.9, lid=b)), 0.75, t)
    if t < T["my"] - 0.05:  # "It pointed at the door."
        v = t - T["point"]
        u = back((step(t, 20) - T["point"] - 0.02) / 0.30)
        p_ = ease((t - T["pdoor"]) / 0.35)
        cx, cy = lerp(S["SH4"]["c"], S["SH4"]["h"], p_)
        return night(P("SH4").draw(cx, cy, S["SH4"]["z"] + 0.45 * p_, 0, pose={"armR": S["SH4"]["down"] * (1 - u)}, sh=min(1.0, max(0.0, u)), face=dict(look=(0.30 * u, 0.0), mouth="flat", lid=blink(t, 1.1))), 0.75, t)
    if t < T["any"] - 0.06:  # "My turn."
        v = t - T["my"]
        return still("K_scared", S["turn"], 2.0 + 0.14 * v, px=10 - 16 * v, d=thump(t, T["my"], 10))
    if t < T["mom"] - 0.08:  # "Anyway... I hold the door now. Every night."
        return my_turn(t)
    return mom(t)


def goalie(t):
    T, S = C["T"], C["SP"]
    v = t - T["n3"]
    if t < T["arms"] - 0.03:  # from the floor up its legs to the face
        u = ease(v / (T["arms"] - T["n3"] - 0.1))
        cx, cy = lerp(S["BD"]["c0"], S["BD"]["f"], u)
        return P("BD").draw(cx, cy, 1.9, 0, pose={"armL": S["BD"]["dnL"], "armR": S["BD"]["dnR"], "head": 0.05}, face=dict(look=(0.0, 0.05), lid=blink(t, 1.2)))
    a = back((t - T["arms"]) / 0.16)
    b = back((t - T["arms"] - 0.16) / 0.16)
    zz = 1.9 - 0.98 * ease((t - T["arms"]) / 0.14)
    cx, cy = lerp(S["BD"]["f"], S["BD"]["c"], ease((t - T["arms"]) / 0.14))
    off, face, d, pose = (0, 0), dict(look=(0, 0.05), wide=1.2), thump(t, T["arms"] + 0.1, 11), {}
    if t >= T["goalie"] - 0.05:  # side steps
        w = step(t, 15) - T["goalie"]
        off = (46 * math.sin(w * 11), -12 * abs(math.sin(w * 11)))
        pose = {"legL": 0.06 * math.sin(w * 11), "legR": 0.06 * math.sin(w * 11)}
        face = dict(look=(0.22 * math.sin(w * 11), 0.05), wide=1.2)
    if t >= T["shaking"] - 0.05:
        w = t - T["shaking"]
        zz, d = 0.92 + 0.75 * ease(w / 1.0), shake(t, 3.0 + 2.5 * w)
        cx, cy = lerp(S["BD"]["c"], S["BD"]["f"], ease(w / 1.0))
        off, pose = (3 * math.sin(t * 71), 0), {"armL": 0.015 * math.sin(t * 67), "armR": 0.015 * math.sin(t * 59), "head": 0.03 * math.sin(t * 47)}
        face = dict(look=(0.30 * ease(w / 0.25), -0.02), mouth="flat", wide=1.1, eye=1.15)
    pose = dict(pose, armL=S["BD"]["dnL"] * (1 - a) + pose.get("armL", 0), armR=S["BD"]["dnR"] * (1 - b) + pose.get("armR", 0))
    return P("BD").draw(cx, cy, zz, 0, *d, pose=pose, face=face, off=off)


def opening(t):
    """the basement door swings into the dark; every huss opens it more"""
    T, HU, S = C["T"], C["HUSS"], C["SP"]
    k = sum(1 for h in HU if t >= h)
    last = max([h for h in HU if t >= h], default=None)
    ang = 0.30 * ease((t - T["open"] + 0.10) / 0.5)
    for h in HU:
        ang += 0.15 * ease((t - h) / 0.12)
    zz = 1.02 + 0.10 * k + (0.06 * max(0, 1 - (t - last) / 0.2) if last else 0)
    cx, cy = clampc(*lerp(S["BDO"]["c"], S["BDO"]["f"], ease(k / 5)), zz)
    d = thump(t, last, 10, 0.3) if last else (0, 0)
    M = matrix(cx, cy, zz, 0, *d)
    f = warp(pic("BDO") if t >= HU[0] - 0.02 else need("bdo_clean", nohand), M)  # its hand only comes out with the first huss
    f = eyes(f, M, S["BDO"]["eyes"], S["BDO"]["r"], (ease((t - HU[0]) / 0.1) if t >= HU[0] else 0) * (1 - blink(t - HU[0], 1.2, 2.0)), t)
    return door_leaf(f, pic("BD_bg"), S["BDO"]["door"], ang, M)


def nohand():
    """the doorway before anything reaches out of it"""
    im = pic("BDO").copy()
    x0, y0, x1, y1 = int(0.7435 * SW), int(0.428 * SH), int(0.846 * SW), int(0.512 * SH)
    n = y1 - y0
    p = im[y0 - n:y0, x0:x1][::-1]  # the frame and the wall just above, mirrored
    a = np.zeros((SH, SW), np.float32)
    a[y0 + 6:y1 - 14, x0 + 2:x1 - 10] = 1
    a = cv2.GaussianBlur(a, (0, 0), 4)
    a[:, :x0] = 0
    a = a[y0:y1, x0:x1, None]
    im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - a) + p * a
    return im


def holding(t):
    """the same picture as NIGHT 3, now it makes sense: something hits the door from the inside"""
    T, S = C["T"], C["SP"]
    sl = [s for s in C["SLAM"] if t >= s]
    h = max(0.0, 1 - (t - sl[-1]) / 0.30) if sl else 0.0
    if t < T["shut"] - 0.05:
        v = t - T["hold"]
        c, zz = S["BD"]["c"], 0.93 + 0.05 * v
    elif t < T["single"] - 0.05:
        v = t - T["shut"]
        c, zz = lerp(S["BD"]["c"], S["BD"]["f"], ease(v / 0.12)), 1.0 + 0.8 * ease(v / 0.12)
    else:
        v = t - T["single"]
        c, zz = (S["BD"]["c"][0], 0.43), 1.14 - 0.14 * ease(v / 1.0)
        h = max(h, 0.35 * abs(math.sin(v * 9)))
    d = shake(t, 4 + 16 * h)
    cx, cy = clampc(*c, zz)
    g = min(1.0, (sum(1 for s in sl) + h) / 3.2) if t < T["rip"] else 0

    def under(f, M):  # the fingers come round the door, further with every hit
        L = need("claws", lambda: claws())
        o = cv2.warpAffine(L[0], M, (W, H), flags=cv2.INTER_LINEAR)
        o2 = cv2.warpAffine(L[1], M @ np.vstack([np.float32([[1, 0, (1 - g) * 190], [0, 1, 0]]), [0, 0, 1]]), (W, H), flags=cv2.INTER_LINEAR)
        o3 = cv2.warpAffine(L[2], M @ np.vstack([np.float32([[1, 0, 0], [0, 1, -(1 - g) * 190]]), [0, 0, 1]]), (W, H), flags=cv2.INTER_LINEAR)
        cl = o[..., None] if o.ndim == 2 else o[..., :1]
        for q in (o2, o3):
            a_ = q[..., 3:] / 255 * cl
            f = f * (1 - a_) + q[..., :3] * cl
        return f

    return P("BD").draw(cx, cy, zz, 0, *d, under=under, off=(8 * h * math.sin(t * 60), 10 * h),
                        pose={"armL": 0.03 * h, "armR": -0.03 * h, "head": 0.10 * h}, face=dict(look=(0.12 * math.sin(t * 5), 0.02), mouth="flat", wide=1.1 + 0.5 * h, eye=1.1, lid=0.92 * min(1, h * 1.6)))


def claws():
    """(door box mask, side fingers, top fingers): premultiplied, picture size"""
    q = cv2.resize(cv2.imread(os.path.join(C["MASKDIR"], "claws.png"), -1), (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    al = np.clip(q[..., 3:] / 255, 0, 1)
    full = np.dstack([q[..., :3] * al, al * 255])
    side, top = full.copy(), full.copy()
    side[:int(0.213 * SH), :int(0.64 * SW)] = 0
    side[:, :int(0.62 * SW)] = 0
    top[:, int(0.55 * SW):] = 0
    x0, y0, x1, y1 = C["SP"]["BDO"]["door"]
    b = box(x0, y0, x1, y1)
    return b[..., None], side, top


def box(x0, y0, x1, y1):
    m = np.zeros((SH, SW), np.float32)
    m[max(0, int(y0 * SH)):int(y1 * SH), max(0, int(x0 * SW)):int(x1 * SW)] = 1
    return cv2.GaussianBlur(m, (0, 0), 1)


def my_turn(t):
    T, S = C["T"], C["SP"]
    po = [p for p in C["POUND"] if t >= p]
    h = max(0.0, 1 - (t - po[-1]) / 0.28) if po else 0.0
    v = t - T["any"]
    if t < T["ihold"] - 0.05:
        c, zz = S["KD"]["f"], 1.75 + 0.1 * v
    elif t < T["every"] - 0.05:
        u = ease((t - T["ihold"]) / 0.18)
        c, zz = lerp(S["KD"]["f"], S["KD"]["c"], u), 1.85 - 0.85 * u + 0.04 * (t - T["ihold"])
    else:  # "Every night.": the doll has the night off
        u = ease((t - T["every"]) / 0.16)
        c, zz = lerp(S["KD"]["c"], S["KD"]["d"], u), 1.05 + 0.50 * u + 0.05 * (t - T["every"])
    d = shake(t, 1.2 + 11 * h)
    return P("KD").draw(*c, zz, 0, *d, pose={"head": 0.05 * math.sin(t * 1.8)}, face=dict(look=(0.0, 0.12), lid=1.0, mouth="smile", wide=0.9), par=1.0, off=(0, -8 * h))


def mom(t):
    T, LA, S = C["T"], C["LAST"], C["SP"]["MOM"]
    k = sum(1 for h in LA if t >= h)
    if t < T["moving"] - 0.05:  # tucked in again
        v = t - T["mom"]
        return still("K_bed", S["kid"], 1.12 + 0.12 * v, px=-14 + 20 * v)
    if t < LA[0] - 0.10:  # she walks off, job done
        v = t - T["moving"]
        cx, cy = lerp(S["c0"], S["c1"], ease(v / 1.0))
        cx, cy = clampc(cx, cy, 1.0)
        return lift(depthcam(pic("M_bg"), dep("M_bg"), cx, cy, 1.02 + 0.06 * v, px=8 - 10 * v, d0=0.3))
    if t < LA[0]:  # the hall light drops out for a blink
        return lift(warp(pic("M_bg"), matrix(*S["c1"], 1.08))) * (0.05 if t > LA[0] - 0.07 else 0.45)
    w = t - LA[0]
    u = ease(w / 0.22)
    cx, cy = lerp(S["c1"], S["eyes_c"], u)
    zz = 1.10 + 0.42 * u + 0.09 * k + 0.05 * w
    cx, cy = clampc(cx, cy, zz)
    d = thump(t, LA[k - 1], 8, 0.3)
    M = matrix(cx, cy, zz, 0, *d)
    f = lift(warp(pic("M"), M))
    return eyes(f, M, S["eyes"], S["r"], ease((w - 0.06) / 0.10) * (1 - blink(w, 0.0, 9) * (w > 0.3)), t)


def lift(f):
    return 255 * np.clip(f / 255, 0, 1) ** 0.80


# ---------------- words on screen ----------------
HOT = {"moves", "back.", "house.", "stairs.", "toy.", "hall.", "taller.", "door.", "out.", "goalie.", "shaking.", "shelf.", "open.", "me.", "shut.", "night.",
       "tape.", "sorry.", "doll.", "turn.", "now."}
POPS = [(-250, -330, 150), (230, -120, 120), (-170, 140, 170), (260, 300, 135), (-40, -520, 110), (40, 40, 190)]


def groups():
    g, cur = [], []
    for s, e, w in C["W2"]:
        cur.append((s, e, w))
        if w[-1] in ",.?!" and w.lower() != "a.m.," or len(cur) == 3 or w.lower() == "a.m.,":
            g.append(cur)
            cur = []
    return g + ([cur] if cur else [])


def pop(a, sc=1.0):
    return sc * (0.5 + 0.62 * min(1, a / 0.08) - 0.12 * min(1, max(0, a - 0.08) / 0.12))


def words(ctx, t):
    T = C["T"]
    capy = 1290
    if t < 2.2:
        text(ctx, "IN THIS TOWN #6", W / 2, 1620, 66, YEL, alpha=min(1, t / 0.15) * min(1, (2.2 - t) / 0.2))
    for k, nm in (("n1", "NIGHT 1"), ("n2", "NIGHT 2"), ("n3", "NIGHT 3")):
        a = t - T[k]
        if 0 <= a < 1.5:
            text(ctx, nm, W / 2, 300, 130, WHT if k != "n3" else RED, scale=0.8 + 0.2 * min(1, a / 0.07), alpha=min(1, (1.5 - a) / 0.25))
    for k, e_, n in (("back1", "toy", 1), ("back2", "n3", 2)):
        if T[k] <= t < T[e_] - 0.04:
            badge(ctx, 860, 330, pop(t - T[k], 1.1), "PUT BACK", f"x{n}")
    if T["single"] - 0.05 <= t < T["rip"] - 0.04:  # how long it has been doing this
        u = min(1.0, (t - T["single"] + 0.05) / 1.1)
        text(ctx, f"NIGHT {int(4 + 4012 * u ** 2.2):,}", W / 2, 1470, 120, WHT if u < 1 else RED, scale=1.0 + 0.12 * max(0, 1 - abs(t - T["single"] - 1.07) / 0.1))
    a = t - (T["three"] - 0.40)
    if 0 <= a and t < T["open"] - 0.12:
        text(ctx, "3:00 AM", W / 2, 300, 140, RED, scale=0.8 + 0.2 * min(1, a / 0.07), alpha=1.0 if (a % 1.0) < 0.75 else 0.35)
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.9 and t < T["never"] - 0.04:
            dx, dy, sz = POPS[k % 6]
            sc = 0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15)
            text(ctx, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=sc, alpha=1.0 if a < 0.6 else max(0, (0.9 - a) / 0.3))
    if T["sorryw"] - 0.04 <= t < T["todoll"] - 0.04:
        bubble(ctx, *C["SP"]["bub"], pop(t - T["sorryw"] + 0.04), "SORRY.", C["SP"]["bubt"], 120)
    for k, ht in enumerate(C["LAST"]):
        a = t - ht
        if 0 <= a < 1.6:
            text(ctx, "HUSS", (235, 850, 290)[k], (640, 800, 1010)[k], (115, 135, 165)[k], RED, scale=pop(a), alpha=min(1, (1.6 - a) / 0.3), rot=(-0.12, 0.10, 0.0)[k])
    in_huss = C["HUSS"][0] <= t < T["never"] - 0.05
    if not in_huss and t < C["VO_END"] + 0.1:
        G = need("groups", groups)
        for gi, g in enumerate(G):
            nxt = G[gi + 1][0][0] - 0.03 if gi + 1 < len(G) else 1e9
            if g[0][0] - 0.03 <= t < min(nxt, g[-1][1] + 0.6):
                txt = " ".join(w for _, _, w in g).upper().replace("...", "…")
                hot = any(w.lower() in HOT for _, _, w in g)
                s0 = g[0][0] + 0.02
                red = T["n3"] <= s0 < T["tape"] or T["three"] - 0.1 <= s0 < T["rip"] or T["my"] - 0.1 <= s0 < T["any"] - 0.1 or s0 >= T["mom"] - 0.1
                text(ctx, txt, W / 2, capy, 96 if len(txt) < 16 else 80, (RED if red else YEL) if hot else WHT, scale=0.8 + 0.2 * min(1, (t - g[0][0] + 0.03) / 0.08))
                break
    if t >= C["LAST"][1] + 0.25:
        a = min(1, (t - C["LAST"][1] - 0.25) / 0.2)
        text(ctx, "PART 2?", W / 2, 1510, 150, YEL, scale=0.7 + 0.3 * a, alpha=a)
        text(ctx, "IN THIS TOWN #6", W / 2, 1645, 64, WHT, alpha=a)


def frame(i):
    t = i / FPS_
    return onframe(post(shot(t), i), lambda c: words(c, t))


def run(argv, ctx):
    C.update(ctx)
    C["SP"] = json.load(open(os.path.join(HERE, "spots.json")))
    C["SC"] = json.load(open(os.path.join(HERE, "scenes.json")))
    T, D = C["T"], C["D"]
    mode = argv[2] if len(argv) > 2 else "test"
    print(json.dumps({k: round(v, 2) for k, v in T.items()}), "TOTAL", round(C["TOTAL"], 2))
    print("huss", [round(x, 2) for x in C["HUSS"]], "last", [round(x, 2) for x in C["LAST"]], "vo_end", round(C["VO_END"], 2))
    json.dump([[round(s, 3), round(e, 3), w] for s, e, w in C["W2"]], open(D + "words_final.json", "w"))
    if mode == "test":
        ts = [float(x) for x in argv[3].split(",")] if len(argv) > 3 else [i * 1.0 for i in range(int(C["TOTAL"]) + 1)]
        tiles = [cv2.resize(frame(int(x * FPS_)), (270, 480), interpolation=cv2.INTER_AREA) for x in ts]
        for q, x in zip(tiles, ts):
            cv2.putText(q, f"{x:.2f}", (4, 16), 0, 0.5, (0, 255, 0), 1)
        while len(tiles) % 8:
            tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(D + "test.jpg", np.vstack([np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]))
    elif mode == "full":
        cv2.imwrite(D + "full.jpg", np.hstack([cv2.resize(frame(int(float(x) * FPS_)), (720, 1280), interpolation=cv2.INTER_AREA) for x in argv[3].split(",")]))
    elif mode == "cover":
        f = post(sunny(P("H").draw(0.53, 0.45, 0.95, pose={}, face=dict(look=(-0.26, 0.12), wide=1.3))), 1)

        def cw(c):
            text(c, "DON'T MOVE IT.", W / 2, 1290, 124, RED)
            text(c, "IN THIS TOWN #6", W / 2, 1430, 80, WHT)
        cv2.imwrite(D + "cover.jpg", onframe(f, cw), [cv2.IMWRITE_JPEG_QUALITY, 90])
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS_), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", D + "video_noaudio.mp4"], stdin=subprocess.PIPE)
        for i in range(int(C["TOTAL"] * FPS_)):
            p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        p.wait()
        print("done", C["TOTAL"])
