"""In This Town #8 "Forty-Two Has a Hat": the pictures. Forty-two (Milo, now a small tree in his hat and yellow boots) goes live from the lot the morning after.
Re-uses the #7 pictures and puppets (../ep7: stream.py = S, tree.py, ui.py). Every shot(t) is keyed to the spoken lines (T[...])."""
import json, math, os, subprocess, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(1, os.path.join(HERE, "..", "ep7"))
import stream as S
import ui
from engine25 import *
from tree import affine, paste, prem

C = S.C
FPS_ = 30
MG = (1.12, 1.16, 1.18)  # forty-one in the morning
TITLE = "MILO IS STILL OUTSIDE"


def mouth(t):
    return float(C["mouth"][min(len(C["mouth"]) - 1, max(0, int(t * FPS_)))])


def mcam(c, t, a=0.9, **k):
    return S.cam(c[0], c[1], c[2], t, a, 4.0, **k)


def morn(M):
    """the morning lot, more colour than #7's (hookcheck S was 65 with the plain grade; the soft target is 100)"""
    f = S.morning(S.warp(S.pic("M_morn"), M))
    lum = f.mean(2, keepdims=True)
    return np.clip(lum + (f - lum) * 1.45, 0, 255) * np.array([0.97, 1.0, 1.03], np.float32)


def big(f, M, t, gx=0.70, gy=0.76, ht=0.56, **k):
    k.setdefault("eyes", 0.0)
    k.setdefault("lean", 0.06)
    return S.forty_one(f, M, gx, gy, ht, t, grade=MG, shadow=0.35, glow=0, twinkle=k.pop("tw", 0.2), **k)


def little(f, M, gx, gy, ht, t, mo=0.0, eyes=1.0, look=(0, 0.1), lid=None, hop=0.0, sv=0.0, on=None, tw=0.3, hat_off=0.0):
    """tree forty-two: small, new, his hat and his yellow boots; it talks with its bulb mouth"""
    tr = S.tree()
    x, y, z = S.at(M, gx, gy)
    s = ht * SH * z / (1868 - 330)
    f = S.ground_shadow(f, x, y - 4 * s, 260 * s, 30 * s, 0.35 * (1 - 0.5 * min(1, hop / 60)))
    y = y - hop * s * 4

    def yellow():
        o = {}
        for sd, parts in tr.legs.items():
            o[sd] = []
            for q, a, b in parts:
                q = q.copy()
                r, g, bl = q[..., 2], q[..., 1], q[..., 0]
                m = np.clip((r - g * 1.6) / 40, 0, 1)[..., None]
                q[..., :3] = q[..., :3] * (1 - m) + np.dstack([bl * 0.35, r * 0.74, r * 1.0]) * m
                o[sd].append((q, a, b))
        return o
    keep, tr.legs = tr.legs, S.need("ylegs", yellow)
    sy = 0.74
    if lid is None:
        lid = S.blinkt(t * 1.3, 1.1)
    f = tr.draw(f, x + sv, y - (1868 - 1180) * s, s, t, squash=sy, twinkle=tw, grade=np.array((1.14, 1.16, 1.16), np.float32), lean=sv * 0.004, eyes=eyes, mouth=mo, look=look, lid=lid, on=on)
    tr.legs = keep
    h = S.need("hat", lambda: prem(cv2.imread(os.path.join(S.MSK, "hat.png"), -1)))
    hh, hw = h.shape[:2]
    k = C["SP"]["hat"][2] * s
    top = y - (1868 - 1180) * s - (1180 - 40) * s * sy
    return paste(f, h, affine(k, k, 0.10 + sv * 0.01 + 0.25 * hat_off, hw * 0.5, hh * 0.40, x + sv + C["SP"]["hat"][0] * s, top + C["SP"]["hat"][1] * s - hat_off * 90 * s), 1.0, np.array((1.1, 1.1, 1.1), np.float32))


G42 = (0.40, 0.835, 0.32)  # where forty-two stands (nearer the phone than in #7)
Q0 = (0.56, 0.60, 1.0)    # the whole lot: both trees
Q1 = (0.41, 0.665, 1.34)   # forty-two close
Q2 = (0.46, 0.64, 1.22)
QU = (0.41, 0.63, 1.30)   # standing height, looking down at him (somebody picked the phone up)


def lot(t, c, mo=None, big_k=None, lit=None, **lk):
    M = mcam(c, t)
    f = morn(M)
    if big_k is not False:
        f = big(f, M, t, **(big_k or {}))
    if lit is not False:
        f = little(f, M, *G42, t, mo=mouth(t) if mo is None else mo, **lk)
    return S.snowfall(f, t, 0.2, 8), M


def rot(f, a, zz=1.0, dy=0.0, cx=0.5, cy=0.5):
    """the whole phone picture turned by a (radians): the phone lies on its side"""
    if abs(a) < 1e-3 and zz == 1.0 and dy == 0:
        return f
    M = cv2.getRotationMatrix2D((W * cx, H * cy), math.degrees(a), zz)
    M[1, 2] += dy
    return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)


FALL = -1.42  # how far the phone tips


def fallen(f, t, k=1.0):
    """lying in the snow: tipped, low, a crust of snow over one side of the lens"""
    f = rot(f, FALL * k, 1.0 + 0.22 * k, 60 * k, 0.5 - 0.06 * k)
    if k > 0.5:
        m = S.need("crust", lambda: np.clip(1.0 - (xx / W) * 2.9 + 0.12 * np.sin(yy / 37) + 0.08 * np.sin(yy / 13 + 1), 0, 1)[..., None].astype(np.float32))
        b = S.blur(f, 30)
        f = f * (1 - m * 0.9) + (b * 0.55 + 255 * 0.45) * m * 0.9
    return f


def shot(t):
    T, E, Wd = C["T"], C["END"], C["W"]
    if t < T["hi"] - 0.05:  # the rule; "it used to be somebody" -> a flash of last night
        sb = Wd["somebody"]
        if sb - 0.04 <= t < sb + 0.75:
            return flash(t, sb)
        u = ease(t / 3.0)
        c = [a + (b - a) * u * 0.55 for a, b in zip(Q0, Q2)]
        return lot(t, c, look=(0.0, 0.1), hop=14 * max(0, math.sin(t * 9)) * (t < 0.7))[0]
    if t < T["yeah"] + 0.62:  # "What's up, chat! It's me. Milo." / robot: "Bro. You're a tree."
        hp = 30 * max(0.0, math.sin((t - Wd["chat"]) * 9)) if Wd["chat"] <= t < Wd["chat"] + 0.7 else 0.0
        d1 = T["d1"] <= t < T["yeah"]
        z = 0.06 * ease((t - Wd["milo"] + 0.03) / 0.1)
        c = (Q1[0], Q1[1] - 0.02 * z, Q1[2] + z + 0.025 * (t - T["hi"]))
        return lot(t, c, hop=hp, look=(0.0, 0.45) if d1 else (0.0, 0.1), sv=6 * math.sin(t * 20) * (hp > 0))[0]
    if t < T["back"] - 0.04:  # last night's sign: forty ... one extra
        kind = "42" if t >= Wd["extra"] - 0.03 else "40"
        v = t - T["yeah"]
        f = S.sign(t, 1.28 + 0.06 * v + (0.12 if kind == "42" else 0), kind)
        lum = f.mean(2, keepdims=True)
        g = np.clip((lum + (f - lum) * 1.25) / 255, 0, 1) ** 0.52
        f = 255 * np.clip(g * np.array([0.98, 1.10, 1.22], np.float32) + 0.03, 0, 1)
        if kind == "42" and t < Wd["extra"] + 0.12:
            f = S.torn(f, 0.4, t)
        return f
    if t < T["good"] - 0.05:  # "And it counted me back.": the big one bends down over him
        u = ease((t - T["back"]) / 0.9)
        st = [T["back"] + 0.05, Wd["back"]]
        last = max([x for x in st if t >= x], default=None)
        d = shake(t, 14 * max(0, 1 - (t - last) / 0.3)) if last else (0, 0)
        c = (Q2[0] + 0.05 * u, Q2[1] - 0.02 * u, Q2[2] + 0.1 * u)
        return lot(t, c, mo=mouth(t), big_k=dict(gx=0.70 - 0.16 * u, gy=0.76 + 0.03 * u, ht=0.56 + 0.06 * u, lean=0.06 - 0.30 * u, eyes=1.0 * (u > 0.3), look=(-0.35, 0.35)),
                   look=(0.25, -0.1), lid=0.0) [0] if not last else S.cv2.warpAffine(lot(t, c, big_k=dict(gx=0.70 - 0.16 * u, gy=0.76 + 0.03 * u, ht=0.56 + 0.06 * u, lean=0.06 - 0.30 * u, eyes=1.0 * (u > 0.3), look=(-0.35, 0.35)),
                   look=(0.25, -0.1), lid=0.0)[0], np.float32([[1, 0, d[0]], [0, 1, d[1]]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    if t < C["TIP"]:  # "Good news, I can still stream. Bad news, no hands."
        return lot(t, (Q1[0], Q1[1], Q1[2] + 0.03 * (t - T["good"])))[0]
    if t < T["wait"] - 0.05:
        k = min(1.0, ease((t - C["TIP"]) / 0.30))
        if t < T["d2"] - 0.05 or t >= T["wait"] - 0.05:
            return phone_down(t, k)
        return clip(t)
    if t < T["hi2"] - 0.05:  # "Wait. Somebody picked up my phone.": up off the snow, into a hand
        u = ease((t - T["wait"] - 0.35) / 0.75)
        c = [a + (b - a) * u for a, b in zip(Q1, QU)]
        f, M = lot(t, c, look=(0.0, 0.1 - 0.5 * u), big_k=False)
        f = fallen(f, t, 1 - u)
        d = S.hand(t * 2.2, 2.5 * (1 - u) + 1.0)
        return cv2.warpAffine(f, np.float32([[1, 0, d[0]], [0, 1, d[1]]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    if t < C["FLIP"]:  # "Hi. Did you say hello?" ... the silence
        v = t - T["hi2"]
        c = (QU[0], QU[1] + 0.02 * v, QU[2] + 0.06 * v + 0.12 * ease((t - T["SIL"]) / 1.0))
        on = None
        if t >= T["SIL"]:
            r = np.random.default_rng(int(t * 12))
            on = (r.random(S.tree().groups) > 0.45 * min(1, (t - T["SIL"]) / 0.4)).astype(np.float32)
        f, M = lot(t, c, look=(0.0, -0.4), big_k=False, lid=0.0 if t >= T["SIL"] else None, on=on)
        f = cv2.warpAffine(f, np.float32([[1, 0, S.hand(t)[0]], [0, 1, S.hand(t)[1]]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        x = (t - C["FLIP"] + 0.14) / 0.14
        return S.squeeze(f, 1 - ease(x)) if x > 0 else f
    return behind(t)


def phone_down(t, k):
    T, Wd = C["T"], C["W"]
    gone = ease((t - Wd["forty-one"]) / 0.9) if t >= Wd["forty-one"] else 0.0
    bk = dict(gx=0.70 + 0.10 * gone, gy=0.76 - 0.45 * gone, ht=0.56, lean=0.06 + 0.5 * gone)
    blink = t >= Wd["blink"] - 0.05 and t < T["hello"] - 0.05
    f, M = lot(t, Q1 if k < 1 else (Q1[0] + 0.02, Q1[1] + 0.03, Q1[2]), big_k=bk if gone < 0.99 else False, lid=1.0 if blink or (T["PRINTS"] <= t < T["hello"]) else None,
               look=(0.4, 0.1) if t >= Wd["forty-one"] else (0.0, 0.1))
    if k < 1:
        f = S.zoomblur(f, 0.08 * math.sin(math.pi * k), 0.5, 0.6)
    f = fallen(f, t, k)
    if T["PRINTS"] <= t < T["hello"]:  # somebody walks past the phone: their shadow, snow kicked up
        u = (t - T["PRINTS"]) / (T["hello"] - T["PRINTS"])
        x = -500 + 2100 * u
        sh = np.exp(-((xx - x) / 330) ** 2 - ((yy - 1100) / 1400) ** 4)[..., None]
        f = f * (1 - 0.62 * sh)
        for j, s in enumerate(C["STEPS"]):
            a = t - s
            if 0 <= a < 0.5:
                f = S.puff(f, x - 120 + 60 * j % 2, 1650 + 40 * (j % 2), 120 + 300 * a, 0.5 * (1 - a / 0.5))
    if k >= 1:
        f = cv2.warpAffine(f, np.float32([[1, 0, 3 * math.sin(t * 2)], [0, 1, 2 * math.sin(t * 1.3)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return S.snowfall(f, t, 0.15, 8)


def clip(t):
    """a clip somebody in the chat shares: forty-one in a living room; its lights go out, two eyes stay on"""
    T, Wd = C["T"], C["W"]
    tr = S.tree()
    R = C["SP"]["room"]
    on = np.ones(tr.groups, np.float32)
    if t >= C["OFFS"][0]:
        order = np.argsort(tr.cen[:, 1])
        dn = sum(1 for o in C["OFFS"] if t >= o) / len(C["OFFS"])
        on[order[:int(math.ceil(dn * tr.groups))]] = 0
    lum = float(on.mean())
    v = t - T["d2"]
    M = S.cam(R["c"][0], R["c"][1] + 0.02, 1.06 + 0.05 * v, t, 0.7, 2.0)
    f = S.roomlit(S.warp(S.pic("H_room"), M), t)
    gx, gy, ht = R["tree"]
    e = 1.0 if t >= Wd["rooms"] - 0.1 else 0.0
    f = S.forty_one(f, M, gx, gy, ht, t, grade=(0.92, 0.98, 1.06), eyes=e, look=(-0.3, 0.1), lean=R["lean"], on=on, twinkle=0.35 * lum, shadow=0.55, glow=0.34 * lum)
    dark = 1 - lum
    if dark > 0:
        f = f * (1 - 0.75 * dark) * np.array([1 + 0.15 * dark, 1.0, 1 - 0.12 * dark], np.float32)
        x, y, z = S.at(M, gx, gy)
        s = ht * SH * z / S.TH
        f = S.tree_eyes(f, x, y - (1868 - 1180) * s, s, R["lean"], t, dark, 1)
    f = f * 0.97
    x = (t - T["d2"] + 0.05) / 0.12
    return S.squeeze(f, ease(x)) if x < 1 else f


def behind(t):
    """the camera flipped by itself: forty-one, right behind you"""
    T, HU, E = C["T"], C["HUSS"], C["END"]
    t0 = C["FLIP"]
    v = t - t0
    k = sum(1 for h in HU if t >= h)
    last = max([h for h in HU if t >= h], default=None)
    d = shake(t, 14 * max(0, 1 - (t - last) / 0.3)) if last else (0, 0)
    M = mcam((0.62, 0.55, 1.2), t, 1.2, dx=d[0], dy=d[1])
    f = S.blur(morn(M), 10)
    op = min(1.0, 0.15 + 0.17 * k) if t < T["d3"] else 0.7 + 0.1 * math.sin(t * 3)
    back_ = ease((t - T["d3"]) / 1.2) if t >= T["d3"] else 0.0
    sc = 1.35 + 0.08 * k + 0.10 * min(v, 2.2) - 0.30 * back_
    f = S.light(f, 600, 760, 640, (40, 120, 200), 0.35)
    f = S.tree().draw(f, 560 + d[0], 520 + (1180 - 520) * sc + d[1], sc, t, lean=-0.06 + 0.02 * math.sin(t * 9), eyes=1.0, mouth=op * ease((t - HU[0] + 0.10) / 0.12), look=(0.0, 0.05),
                      grade=np.array((1.15, 1.14, 1.14), np.float32), twinkle=0.6, legs=False)
    g = (t - C["W2"][-1][0]) if t >= T["d3"] else -1
    if g > 0:
        f = needles(f, min(1.0, g / 1.4), t)
    x = (t - t0) / 0.14
    return S.squeeze(f, ease(x)) if x < 1 else f


def needles(f, a, t):
    """the phone in YOUR hand turns: needles grow in from the edges, a few bulbs light among them"""
    def mk():
        r = np.random.default_rng(8)
        L = []
        for _ in range(520):
            side = r.integers(0, 4)
            p = r.uniform(0, 1)
            x0, y0 = [(p * W, H + 10), (-10, p * H), (W + 10, p * H), (p * W, -10)][side]
            if side == 3 and r.random() < 0.7:
                continue
            ang = [(-math.pi / 2), 0.0, math.pi, math.pi / 2][side] + r.uniform(-0.7, 0.7)
            L.append((x0, y0, ang, r.uniform(0.3, 1.0), r.uniform(0, 0.6), r.integers(0, 3)))
        return L
    g = np.zeros((H, W, 4), np.float32)
    cols = [(40, 120, 30), (60, 150, 45), (30, 95, 25)]
    for x0, y0, ang, ln, dl, ci in S.need("needles", mk):
        q = max(0.0, min(1.0, (a - dl) / 0.4))
        if q <= 0:
            continue
        L = (90 + 520 * ln * (1 - abs(math.cos(ang)) * 0.3)) * q
        x1, y1 = x0 + math.cos(ang) * L, y0 + math.sin(ang) * L
        cv2.line(g, (int(x0), int(y0)), (int(x1), int(y1)), (*cols[ci], 1.0), 9, cv2.LINE_AA)
        if ln > 0.85 and q > 0.8:
            b = 0.5 + 0.5 * math.sin(t * 6 + x0)
            cv2.circle(g, (int(x1), int(y1)), 15, ((60, 60, 255), (60, 220, 255), (255, 200, 80))[ci] + (1.0,), -1, cv2.LINE_AA)
    al = g[..., 3:]
    return f * (1 - al) + g[..., :3] * al


def flash(t, t0):
    """last night, from his own stream: the boy who was here"""
    v = t - t0
    f = S.selfie(t, 1.1 + 0.08 * v, 300, 1560, 0.9 + 0.08 * v, None, name="C_talk", bgb=3)
    lum = f.mean(2, keepdims=True)
    f = lum + (f - lum) * 0.35
    f = f * np.array([0.92, 0.98, 1.10], np.float32)
    return S.torn(f, 0.5 if v < 0.10 else 0.08, t)


def words(ctx, t):
    T, E = C["T"], C["END"]
    ui.live(ctx, t, viewers(t), True, TITLE)
    ui.chat(ctx, t, S.need("msgs8", messages))
    if t < 2.4:
        text(ctx, "IN THIS TOWN #8", W / 2, 128, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, (2.4 - t) / 0.2))
    sb = C["W"]["somebody"]
    if sb - 0.04 <= t < sb + 0.75:
        text(ctx, "LAST NIGHT", W / 2, 470, 110, WHT, rot=-0.04)
    for k, wh, am, sp in (("d1", "gravyboat", 3, False), ("d2", "2amtoast", 5, False), ("d3", "forty_one", 41, True)):
        w0 = [(s, w) for s, e, w, q in C["W2"] if q == k]
        ui.banner(ctx, t, T[k] - 0.34, E[k] + (0.42 if k != "d3" else 1.6), wh, am, None, w0, spooky=sp)
    if T["d2"] - 0.05 <= t < T["wait"] - 0.05:
        ui.font(ctx, 38)
        ctx.set_source_rgba(0.08, 0.08, 0.1, 0.78), ui.rr(ctx, 40, 1170, 560, 64, 32), ctx.fill()
        ui.label(ctx, "2amtoast shared a clip", 70, 1214)
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.8 and t < T["d3"]:
            dx, dy, sz = S.POPS[k % 6]
            sc = 0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15)
            text(ctx, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=sc, alpha=1.0 if a < 0.5 else max(0, (0.8 - a) / 0.3))
    if not (T["HUSS"] - 0.2 <= t < T["d3"]):
        ui.caption(ctx, t, [w for w in C["W2"] if w[3][0] != "d"], HOT, REDK)
    if t >= C["TOTAL"] - 1.6:
        a = min(1, (t - C["TOTAL"] + 1.6) / 0.2)
        text(ctx, "PART 3?", W / 2, 1150, 170, YEL, scale=0.7 + 0.3 * a, alpha=a)


HOT = {"hat,": 1, "hello.": 1, "somebody.": 1, "chat!": 1, "milo.": 1, "trees.": 1, "extra.": 1, "back.": 1, "stream.": 1, "hands.": 1, "normal.": 1, "blink.": 1, "forty-one": 1, "home.": 1, "phone.": 1, "hello?": 1}
HOT = {k.strip(",.!?").lower() for k in HOT}
REDK = {"back", "hi2", "took"}


def viewers(t):
    T = C["T"]
    ks = [(0, 42000), (T["hi"], 44100), (T["d1"], 51800), (T["back"], 60200), (T["PRINTS"], 71500), (T["ROOM"], 83000), (T["hi2"], 96500), (T["HUSS"], 99800), (T["d3"] + 1.5, 143000)]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if a <= t < b:
            return x + (y - x) * ((t - a) / (b - a)) ** 0.8
    return ks[-1][1]


def messages():
    T, E = C["T"], C["END"]
    m = [(0.05, "legday99", "wait its live again"), (0.45, "mossy_sock", "IS THAT HIS HAT"), (T["used"] + 0.2, "nana_jo", "hello tree"), (T["used"] + 0.9, "gravyboat", "hello??"),
         (T["hi"] + 0.6, "2amtoast", "MILO??"), (T["hi"] + 1.6, "legday99", "no way"), (T["hi"] + 2.4, "mossy_sock", "bro is a tree"), (T["yeah"] + 0.4, "nana_jo", "i TOLD you"),
         (T["extra"] + 0.4, "gravyboat", "41 lol"), (T["back"] + 0.3, "2amtoast", "BEHIND YOU"), (T["back"] + 1.0, "mossy_sock", "its so big"), (T["good"] + 0.5, "legday99", "W stream"),
         (T["bad"] + 0.7, "nana_jo", "NO HANDS"), (C["TIP"] + 0.3, "gravyboat", "phone fell"), (T["okay"] + 0.6, "2amtoast", "who is that"), (T["blink"] + 0.3, "mossy_sock", "SAY HELLO"),
         (T["PRINTS"] + 0.5, "nana_jo", "say hello say hello"), (T["PRINTS"] + 1.3, "legday99", "theyre not saying it"), (T["PRINTS"] + 2.0, "gravyboat", "rude"),
         (T["took"] + 0.6, "2amtoast", "NOOOO"), (T["took"] + 1.1, "mossy_sock", "they took 41??"), (T["ROOM"] + 0.4, "nana_jo", "lights"), (T["ROOM"] + 1.0, "legday99", "it blinked"),
         (T["wait"] + 0.5, "gravyboat", "who has the phone"), (T["wait"] + 1.5, "2amtoast", "hi?")]
    for j, s in enumerate(C["SPAM"]):
        m.append((s, ("nana_jo", "legday99", "mossy_sock", "gravyboat", "2amtoast")[j % 5], ("HELLO", "say hello", "HELLO HELLO", "SAY IT", "hello!!", "HELLO")[(j * 5) % 6]))
    m += [(C["FLIP"] + 0.05, "nana_jo", "BEHIND YOU"), (T["d3"] + 0.3, "legday99", "43??"), (E["d3"] + 0.3, "mossy_sock", "who is 43"), (E["d3"] + 0.9, "gravyboat", "im holding my phone")]
    return sorted(m)


def frame(i):
    t = i / FPS_
    f = shot(t)
    return onframe(post(S.lens(np.clip(f, 0, 255).astype(np.float32)), i), lambda c: words(c, t))


def run(argv, ctx):
    C.update(ctx)
    C["SP"] = json.load(open(os.path.join(S.HERE, "spots.json")))
    C["W"] = {}
    for s, e, w, k in C["W2"]:
        C["W"].setdefault(w.strip(",.!?").lower(), s)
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
        import cover8
        cover8.make(D, C)
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS_), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", D + f"video_{argv[3] if len(argv) > 3 else 'all'}.mp4"], stdin=subprocess.PIPE)
        n, (k, m) = int(C["TOTAL"] * FPS_), [int(x) for x in (argv[3] if len(argv) > 3 else "0of1").split("of")]
        for i in range(n * k // m, n * (k + 1) // m):
            p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        p.wait()
        print("done", C["TOTAL"])
