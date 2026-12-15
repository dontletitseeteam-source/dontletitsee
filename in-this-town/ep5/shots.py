"""In This Town #5 'Half': the pictures. Every shot(t) is keyed to the spoken words (T[...])."""
import json, math, os, subprocess
import cv2
import numpy as np
from engine25 import *

C, A = {}, {}  # context from build.py, loaded pictures
HERE = os.path.dirname(os.path.abspath(__file__))


def need(name, fn):
    if name not in A:
        A[name] = fn()
    return A[name]


def pic(stem):
    return need("p_" + stem, lambda: load(C["IMGDIR"], stem))


def dep(stem):
    def f():
        d = cv2.resize(imread(C["DEPDIR"], stem, 0), (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        return cv2.GaussianBlur(cv2.dilate(d, np.ones((9, 9), np.uint8)), (0, 0), 5)  # near edges grow a little: no torn outlines
    return need("d_" + stem, f)


def mask(stem, grow=0):
    return need(f"m_{stem}_{grow}", lambda: loadm(C["MASKDIR"], stem, grow))


def lay(key, img, *masks, grow=0):
    """cut-out of picture img under the union of masks"""
    def f():
        m = mask(masks[0], grow)
        for q in masks[1:]:
            m = np.maximum(m, mask(q, grow))
        return Layer(pic(img), m)
    return need("l_" + key, f)


def bgfill(key, stem, *masks):
    def f():
        b = load(C["IMGDIR"], stem)
        m = mask(masks[0])
        for q in masks[1:]:
            m = np.maximum(m, mask(q))
        return hole_fill(b, m)
    return need("b_" + key, f)


def hook(t, cx, cy, zz, bend=0.0, arm=0.0, nod=0.0, rot=0.0, dx=0.0, dy=0.0, kid=(0, 0)):
    """background / snowman / kid / arm on their own layers; the snowman leans (bend), nods, the arm comes in from the left (arm 0..1)"""
    cx, cy = clampc(cx, cy, zz)
    f = warp(bgfill("hook", "H_bg", "H_kid"), matrix(0.5 + (cx - 0.5) * 0.94, 0.5 + (cy - 0.5) * 0.94, 1 + (zz - 1) * 0.94 + 0.03, rot, dx, dy))
    f = lay("hsnow", "H_hook", "H_snow").draw(f, cx, cy, zz, rot, dx, dy, bend=bend, spin=nod, pivot=(0.26, 0.80))
    f = lay("hkid", "H_hook", "H_kid").draw(f, 0.5 + (cx - 0.5) * 1.06, 0.5 + (cy - 0.5) * 1.03, 1 + (zz - 1) * 1.05, rot, dx + kid[0], dy + kid[1])
    if arm > 0:
        wob = math.sin(t * 9) * 0.02
        f = lay("harm", "H_arm", "H_reach", grow=3).draw(f, 0.5 + (cx - 0.5) * 1.08, 0.5 + (cy - 0.5) * 1.04, 1 + (zz - 1) * 1.08, rot,
                                                         dx - (1 - arm) * 900 + bend * 0.5, dy + (1 - arm) * 160, spin=wob - (1 - arm) * 0.3, pivot=(0.2, 0.24))
    return f


def trio(t, key, bg, img, cx, cy, zz, bend=0.0, sdx=0.0, sdy=0.0, glass=False):
    """background / snowman / person in front, with a dolly difference between them"""
    cx, cy = clampc(cx, cy, zz)
    if glass:  # behind a window: the picture with the snowman, only inside the glass, may rise into view
        f = warp(pic(bg), matrix(cx, cy, zz))
        L = lay(key + "s", img, key + "_snow")
        o = L.draw(f, cx, cy, zz, 0, sdx, sdy)
        g = need(key + "g", lambda: cv2.merge([mask(key + "_snow")] * 3))
        m = warp(g, matrix(cx, cy, zz))
        f = f * (1 - m) + o * m
        return lay(key + "k", img, key + "_kid").draw(f, cx, cy, zz)
    f = warp(bgfill(key, bg, key + "_kid"), matrix(0.5 + (cx - 0.5) * 0.94, 0.5 + (cy - 0.5) * 0.94, 1 + (zz - 1) * 0.94 + 0.02))
    f = lay(key + "s", img, key + "_snow").draw(f, cx, cy, zz, 0, sdx, sdy, bend=bend)
    return lay(key + "k", img, key + "_kid").draw(f, 0.5 + (cx - 0.5) * 1.05, 0.5 + (cy - 0.5) * 1.02, 1 + (zz - 1) * 1.04)


SNAP = 0.10


def shot(t):
    T, HU, SNR = C["T"], C["HUSS"], C["SNORE"]
    S = C["SP"]
    fx = None
    if t < T["won"]:  # HOOK
        lean = 70 * ease(t / 1.6) + 10 * math.sin(t * 2.2)
        arm = back((t - 0.2) / 0.38)
        if t < T["half"] - 0.05:
            u = t / T["half"]
            f = hook(t, 0.46, 0.42, 0.93 + 0.13 * ease(u), lean, arm)
        elif t < T["you"] - 0.04:  # "half": down to the open hand and his face
            u = ease((t - T["half"] + 0.05) / SNAP)
            cx, cy = lerp((0.46, 0.42), S["hand"], u)
            f = hook(t, cx, cy, 1.06 + 0.49 * u + 0.05 * (t - T["half"]), lean, arm, kid=(4 * math.sin(t * 31), 0))
        elif t < T["half2"] - 0.03:  # "you give it": the face
            v = t - T["you"]
            f = hook(t, *S["hface"], 2.15 + 0.12 * v, lean, arm, nod=0.012 * math.sin(v * 7))
        else:  # "half." whole again, a thump
            v = t - T["half2"]
            d = shake(t, 9 * max(0, 1 - v / 0.35))
            f = hook(t, 0.47, 0.4167, 1.16 - 0.10 * ease(v / 0.15) + 0.04 * v, lean + 25, arm, dx=d[0], dy=d[1])
        return snowfall(f, t)
    if t < T["it"]:  # "I won five hundred bucks with mine. Biggest snowman on the street."
        v = t - T["won"]
        if t < T["biggest"] - 0.05:
            f = trio(t, "T", "T_bg", "T_cup", *S["cup"], 1.34 + 0.10 * ease(v / 1.8), sdx=-20 + 12 * v)
        else:  # pull out fast to the whole thing behind him
            w = t - T["biggest"] + 0.05
            u = ease(w / 0.22)
            cx, cy = lerp(S["cup"], S["cupwide"], u)
            f = trio(t, "T", "T_bg", "T_cup", cx, cy, 1.44 - 0.43 * u + 0.05 * w, bend=-30 + 60 * ease(w / 1.2))
        return snowfall(f, t)
    if t < T["no"]:  # "It wanted two fifty." at the kitchen window
        v = t - T["it"]
        u = ease((t - T["two"] + 0.1) / 0.16)
        cx, cy = lerp(S["twin"], S["twinface"], u)
        return trio(t, "TW", "TW_bg", "T_win", cx, cy, 1.15 + 0.06 * v + 0.55 * u, sdy=90 * (1 - back(v / 0.35)), glass=True)
    if t < T["n1"]:  # "I said no. It's snow."
        v = t - T["no"]
        if t < T["its"] - 0.04:
            f = depthcam(pic("N_no"), dep("N_no"), *S["no"], 1.06 + 0.10 * v, px=-22 + 45 * v, d0=0.6)
        else:
            w = t - T["its"]
            f = depthcam(pic("N_no"), dep("N_no"), *S["noface"], 1.75 + 0.09 * w, px=12 + 14 * w, d0=0.6)
        return f
    if t < T["n2"]:  # NIGHT 1: the street. They turn, one after the other; then one face, close.
        v = t - T["n1"]
        if t < T["facing"] - 0.04:
            cx, cy, zz = 0.5, 0.60, 0.86 + 0.06 * v / (T["facing"] - T["n1"])
            d = (0, 0)
        else:
            w = t - T["facing"] + 0.04
            cx, cy, zz = *S["st_face"], 2.05 + 0.14 * w
            d = shake(t, 7 * max(0, 1 - w / 0.3))
        cx, cy = clampc(cx, cy, zz)
        f = warp(pic("S_back"), matrix(cx, cy, zz, 0, *d))
        for i, tt in enumerate(C["TURN"]):
            a = t - tt
            if a < 0:
                continue
            j = S["turn_order"][i]
            L = need(f"turn{j}", lambda: Layer(pic("S_face"), mask("S_snow", 61) * box(*S["street_boxes"][j])))
            if a < 0.18:  # squash through the turn
                q = a / 0.18
                f = L.draw(f, cx, cy, zz, 0, d[0] + 9 * math.sin(q * 6.28), d[1], sx=0.55 + 0.45 * back(q), pivot=S["street_piv"][j], alpha=min(1, q * 2.2))
            else:
                f = L.draw(f, cx, cy, zz, 0, d[0], d[1])
        return f
    if t < T["n3"]:  # NIGHT 2: the yard from the window. In the dark they jump closer.
        v = t - T["n2"]
        st = [s for s in C["STEP"] if t >= s]
        k = len(st)
        zz = 0.88 + 0.04 * v + 0.07 * k
        cx, cy = clampc(0.5, 0.5 + 0.03 * k, zz)
        f = warp(pic("Y_bg"), matrix(cx, cy, zz))
        g = min(2, k)
        if True:  # the first ones already stand at the fence
            f = lay(f"crowd{g}", "Y_crowd", f"Y_snow{g}").draw(f, cx, cy, zz)
        if st and t - st[-1] < 0.09:  # the light goes out for a blink at every jump
            f = f * 0.06
        d = shake(t, 4 * k * max(0, 1 - (t - st[-1]) / 0.25)) if st else (0, 0)
        return np.roll(f, (int(d[1]), int(d[0])), (0, 1)) if k else f
    if t < T["breath"] - 0.03:  # NIGHT 3: from its feet up to the lit window
        v = t - T["n3"]
        L = T["breath"] - T["n3"]
        u = ease((v - 0.45) / (T["tall"] + 0.25 - T["n3"] - 0.45))
        cx, cy = lerp(S["ext_low"], S["ext_head"], u)
        w = ease((t - T["tall"] - 0.3) / 0.9)
        zz = 1.55 - 0.1 * u + 0.5 * w
        cx, cy = clampc(cx, cy, zz)
        f = warp(pic("W_bg"), matrix(0.5 + (cx - 0.5) * 0.95, 0.5 + (cy - 0.5) * 0.97, 1 + (zz - 1) * 0.94 + 0.02))
        f = lay("wsnow", "W_ext", "W_snow").draw(f, cx, cy, zz, bend=-40 + 55 * w + 5 * math.sin(v * 2.5))
        return snowfall(f, t, 0.5)
    if t < T["so"]:  # "Breathing." + huss x6 at the glass
        if t < HU[0]:
            v = t - T["breath"]
            f = inside(t, 1.0 + 0.08 * v, 0)
        else:
            k = sum(1 for h in HU if t >= h)
            last = max(h for h in HU if t >= h)
            a = t - last
            d = shake(t, 5)
            f = inside(t, 1.06 + 0.075 * k + 0.05 * max(0, 1 - a / 0.2), k, d, a)
        return f
    if t < T["by"]:  # "So I paid. Two hundred fifty bucks, on the porch. Plus a tip."
        v = t - T["so"]
        if t < T["two2"] - 0.05:
            f = depthcam(pic("P_money"), dep("P_money"), *S["money"], 2.0 - 0.10 * v, px=-20 + 40 * v, d0=0.6)
        elif t < T["plus"] - 0.03:
            w = t - T["two2"]
            f = depthcam(pic("P_money"), dep("P_money"), 0.5, 0.66 - 0.05 * ease(w / 1.9), 1.30 - 0.14 * ease(w / 1.9), px=26 - 26 * w, py=8 - 8 * w, d0=0.6)
        else:
            w = t - T["plus"]
            f = depthcam(pic("P_money"), dep("P_money"), *S["money"], 1.55 + 0.08 * w, px=-18 + 22 * w, d0=0.6)
        return snowfall(f, t, 0.6)
    if t < T["money"]:  # "By morning, the yard was empty."
        v = t - T["by"]
        cx, cy = lerp(S["trail0"], S["trail1"], ease(v / 1.9))
        f = depthcam(pic("D_trail"), dep("D_trail"), cx, cy, 1.25, px=0, py=18 - 22 * v, d0=0.5)
        return snowfall(f, t, 0.5)
    if t < T["door"]:  # "The money was still there."
        v = t - T["money"]
        f = depthcam(need("p_day", lambda: daylight(pic("P_money"))), dep("P_money"), *S["money"], 1.35 + 0.08 * v, px=-14 + 20 * v, d0=0.6)
        return f
    if t < T["snow"]:  # "The front door was open."
        v = t - T["door"]
        cx, cy = lerp(S["trail1"], S["door"], ease(v / 1.0))
        return depthcam(pic("D_trail"), dep("D_trail"), cx, cy, 1.4 + 1.1 * ease(v / 1.5), py=10 * v, d0=0.4)
    if t < T["never"]:  # "And there was snow on the stairs." climbing them
        v, L = t - T["snow"], T["never"] - T["snow"]
        u = v / L
        bob = 9 * abs(math.sin(v * 8.7))
        cx, cy = lerp(S["st0"], S["st1"], ease(u))
        f = depthcam(pic("R_stairs"), dep("R_stairs"), cx, cy, 1.15 + 0.45 * u, py=-20 + 50 * u, d0=0.4, dy=bob)
        return f * (1 - 0.35 * ease(u))
    if t < T["bedw"] - 0.02:  # "It never wanted the money. It wanted half the..." only his face, in bed
        v = t - T["never"]
        z2 = 0.18 * ease((t - T["bed"]) / 0.1) if t > T["bed"] else 0
        return bed(t, *S["bkid"], 2.0 + 0.10 * v + z2, kidonly=True)
    v = t - T["bedw"]
    if t < T["any"]:  # REVEAL "bed."
        if v < 0.06:
            return np.full((H, W, 3), 255, np.float32)
        u = ease((v - 0.06) / 0.16)
        cx, cy = lerp(S["bkid"], S["bwide"], u)
        d = shake(t, 12 * max(0, 1 - v / 0.5))
        return bed(t, cx, cy, 2.2 - 1.2 * u + 0.05 * v, d=d)
    if t < T["snores"]:  # "Anyway... I sleep on the left now."
        v = t - T["any"]
        cx, cy = lerp(S["bwide"], S["bkid2"], ease(v / 1.8))
        return bed(t, cx, cy, 1.05 + 0.4 * ease(v / 1.8))
    v = t - T["snores"]  # "It snores."
    k = [s for s in SNR if t >= s]
    u = ease(v / 0.14)
    cx, cy = lerp(S["bkid2"], S["bsnow"], u)
    f = bed(t, cx, cy, 1.45 + 0.1 * u + 0.05 * len(k), snore=(t - k[-1]) if k else None)
    if k:
        f = puff(f, S["snorept"][0], S["snorept"][1] - 90 * (t - k[-1]), 130 + 180 * (t - k[-1]), 0.85 * math.exp(-(t - k[-1]) * 3))
    return f


def box(x0, y0, x1, y1):
    m = np.zeros((SH, SW), np.float32)
    m[max(0, int(y0 * SH)):int(y1 * SH), max(0, int(x0 * SW)):int(x1 * SW)] = 1
    return cv2.GaussianBlur(m, (0, 0), 1)


def daylight(im):
    """the same porch in the morning: lift, cool the lamp, warm the snow"""
    g = im / 255
    lum = g.mean(2, keepdims=True)
    g = (g * 0.7 + lum * 0.3) ** 0.62
    return np.clip(g * np.array([1.08, 1.03, 0.98], np.float32) * 255, 0, 255)


def inside(t, zz, k, d=(0, 0), since=None):
    """his bedroom: the window wall / the head behind the glass / breath fog and frost on the glass / him in bed, in front"""
    S = C["SP"]
    cx, cy = clampc(*S["in_c"], zz)
    M = matrix(cx, cy, zz, 0, *d)
    f = warp(bgfill("in", "I_bg", "I_kid"), M)
    f = lay("ihead", "I_win", "I_snow").draw(f, cx, cy, zz, 0, d[0], d[1])
    if since is not None:
        g = warp(need("iglass", lambda: box(-0.1, -0.1, 0.695, 0.80)), M)
        f = puff(f, *S["fogpt"], 250 + 20 * k, 0.9 * math.exp(-since * 2.4))
        f = frosted(f, min(1, (k - 1 + min(1, since / 0.2)) / 6), t, g)
    q = 1 + (zz - 1) * 1.25
    return lay("ikid", "I_win", "I_kid").draw(f, 0.5 + (cx - 0.5) * 1.1, 0.5 + (cy - 0.5) * 1.05, q, 0, d[0] * 0.5, d[1] * 0.5)


def bed(t, cx, cy, zz, kidonly=False, d=(0, 0), snore=None):
    S = C["SP"]
    cx, cy = clampc(cx, cy, zz)
    f = warp(pic("B_bg" if kidonly else "B_two"), matrix(cx, cy, zz, 0, *d))
    if not kidonly:
        br = 0.012 * math.sin(t * 2.4)
        if snore is not None:
            br = 0.05 * math.exp(-snore * 3.2) * math.sin(min(snore, 0.5) * 6.28)
        f = lay("bsnow", "B_two", "B_snow").draw(f, cx, cy, zz, 0, *d, sx=1 + br, sy=1 + br, pivot=S["bsnow"])
    return 255 * np.clip(f / 255, 0, 1) ** 0.84  # morning: lifted


# ---------------- words on screen ----------------
HOT = {"half.", "half,", "bucks", "mine.", "fifty.", "no.", "snow.", "house.", "yard.", "window.", "breathing.", "tip.", "empty.", "there.", "open.",
       "stairs.", "bed.", "now.", "snores."}
POPS = [(-250, -330, 150), (230, -120, 120), (-170, 140, 170), (260, 300, 135), (-40, -520, 110), (40, 40, 190)]


def groups():
    g, cur = [], []
    for s, e, w in C["W2"]:
        cur.append((s, e, w))
        if w[-1] in ",.?!" or len(cur) == 3:
            g.append(cur)
            cur = []
    return g + ([cur] if cur else [])


def pop(a, sc=1.0):
    return sc * (0.5 + 0.62 * min(1, a / 0.08) - 0.12 * min(1, max(0, a - 0.08) / 0.12))


def words(ctx, t):
    T, S = C["T"], C["SP"]
    capy = 1290
    if t < 2.2:
        text(ctx, "IN THIS TOWN #5", W / 2, 1620, 66, YEL, alpha=min(1, t / 0.15) * min(1, (2.2 - t) / 0.2))
    if T["half"] - 0.05 <= t < T["you"] - 0.04:
        bubble(ctx, 330, 360, pop(t - T["half"] + 0.05), "HALF?", (215, 70), 130)
    if T["five"] <= t < T["it"]:
        badge(ctx, 880, 250, pop(t - T["five"], 1.0), "1ST PLACE", "$500")
    if T["two"] - 0.05 <= t < T["no"] - 0.02:
        bubble(ctx, 790, 250, pop(t - T["two"] + 0.05), "$250.", (752, 600), 140)
    for k, nm in (("n1", "NIGHT 1"), ("n2", "NIGHT 2"), ("n3", "NIGHT 3")):
        a = t - T[k]
        if 0 <= a < 1.7:
            text(ctx, nm, W / 2, 330, 130, WHT if k != "n3" else RED, scale=0.8 + 0.2 * min(1, a / 0.07), alpha=min(1, (1.7 - a) / 0.25))
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.9 and t < T["so"]:
            dx, dy, sz = POPS[k % 6]
            sc = 0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15)
            text(ctx, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=sc, alpha=1.0 if a < 0.6 else max(0, (0.9 - a) / 0.3))
    if T["two2"] <= t < T["by"]:
        badge(ctx, 800, 470, pop(t - T["two2"], 1.1), "PAID", "$250")
    if T["tip"] <= t < T["by"]:
        text(ctx, "+ $5 TIP", 800, 690, 84, YEL, scale=pop(t - T["tip"]), rot=-0.08)
    for k, ht in enumerate(C["SNORE"]):
        a = t - ht
        if 0 <= a < 1.6:
            x, y = S["snorept"]
            text(ctx, "huss", x + 30 + 105 * k + 30 * a, y - 40 - 175 * k - 110 * a, 100 + 14 * k, WHT, scale=pop(a), alpha=min(1, (1.6 - a) / 0.3), rot=-0.15)
    in_huss = C["HUSS"][0] <= t < T["so"] - 0.05
    if not in_huss and t < C["VO_END"] + 0.1:
        G = need("groups", groups)
        for gi, g in enumerate(G):
            nxt = G[gi + 1][0][0] - 0.03 if gi + 1 < len(G) else 1e9
            if g[0][0] - 0.03 <= t < min(nxt, g[-1][1] + 0.6):
                txt = " ".join(w for _, _, w in g).upper().replace("...", "…")
                hot = any(w.lower() in HOT for _, _, w in g)
                col = YEL if hot else WHT
                if T["turned"] <= t < T["so"] or T["snow"] <= t < T["any"]:
                    col = RED if hot else WHT
                text(ctx, txt, W / 2, capy, 96 if len(txt) < 16 else 80, col, scale=0.8 + 0.2 * min(1, (t - g[0][0] + 0.03) / 0.08))
                break
    if t >= C["VO_END"] + 0.35:
        a = min(1, (t - C["VO_END"] - 0.35) / 0.2)
        text(ctx, "PART 3?", W / 2, capy + 20, 150, YEL, scale=0.7 + 0.3 * a, alpha=a)
        text(ctx, "IN THIS TOWN #5", W / 2, capy + 165, 64, WHT, alpha=a)


def frame(i):
    t = i / FPS_
    return onframe(post(shot(t), i), lambda c: words(c, t))


FPS_ = 30


def run(argv, ctx):
    C.update(ctx)
    C["SP"] = json.load(open(os.path.join(HERE, "spots.json")))
    T, D = C["T"], C["D"]
    mode = argv[2] if len(argv) > 2 else "test"
    print(json.dumps({k: round(v, 2) for k, v in T.items()}), "TOTAL", round(C["TOTAL"], 2))
    json.dump([[round(s, 3), round(e, 3), w] for s, e, w in C["W2"]], open(D + "words_final.json", "w"))
    if mode == "test":
        ts = [float(x) for x in argv[3].split(",")] if len(argv) > 3 else [i * 1.0 for i in range(int(C["TOTAL"]) + 1)]
        tiles = [cv2.resize(frame(int(x * FPS_)), (270, 480), interpolation=cv2.INTER_AREA) for x in ts]
        for q, x in zip(tiles, ts):
            cv2.putText(q, f"{x:.2f}", (4, 16), 0, 0.5, (0, 255, 0), 1)
        while len(tiles) % 8:
            tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite(D + "test.jpg", np.vstack([np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]))
    elif mode == "full":  # full-size frames side by side, to look at edges
        cv2.imwrite(D + "full.jpg", np.hstack([cv2.resize(frame(int(float(x) * FPS_)), (720, 1280), interpolation=cv2.INTER_AREA) for x in argv[3].split(",")]))
    elif mode == "cover":
        t0 = float(argv[3]) if len(argv) > 3 else 1.2
        f = post(hook(t0, 0.46, 0.4167, 1.04, 70, 1.0), 1)

        def cw(c):
            text(c, "IT WANTS HALF.", W / 2, 1290, 124, RED)
            text(c, "IN THIS TOWN #5", W / 2, 1430, 80, WHT)
        cv2.imwrite(D + "cover.jpg", onframe(f, cw), [cv2.IMWRITE_JPEG_QUALITY, 90])
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS_), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", D + "video_noaudio.mp4"], stdin=subprocess.PIPE)
        for i in range(int(C["TOTAL"] * FPS_)):
            p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        p.wait()
        print("done", C["TOTAL"])
