"""In This Town #11 "Still Hungry": the pictures. A Christmas Eve cookie cam: Pip talks to us (people.py), the chat and the robot see the legs first (ui.py),
THE SWEEP comes down the chimney, will not eat the cookies, turns to the phone and comes to it while the viewer count falls (sweep.py).
Every shot(t) is keyed to the spoken lines (T[...]) and the night's events (EV[...])."""
import json, math, os, subprocess
import cv2
import numpy as np
from engine25 import *
from people import Face, Talker
from sweep import Sweep, comp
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


def sw():
    return need("sweep", lambda: Sweep(IMG))


def hand(t, a=1.0, seed=0.0):
    s = seed
    return (a * (9 * math.sin(t * 1.7 + s) + 5 * math.sin(t * 3.9 + s * 2) + 2 * math.sin(t * 9.1)), a * (8 * math.cos(t * 1.3 + s) + 5 * math.sin(t * 3.1 + s) + 2 * math.sin(t * 8.3)),
            a * (0.5 * math.sin(t * 1.1 + s) + 0.3 * math.sin(t * 2.7)))


def cam(cx, cy, zz, t, a=1.0, seed=0.0, dx=0.0, dy=0.0):
    hx, hy, r = hand(t, a, seed)
    cx, cy = clampc(cx, cy, zz * 0.985)
    return matrix(cx, cy, zz, r, hx + dx, hy + dy)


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


def squeeze(f, s):
    s = max(0.02, s)
    return cv2.warpAffine(f, np.float32([[s, 0, W / 2 * (1 - s)], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_CONSTANT, borderValue=(8, 6, 6))


def torn(f, a, t):
    r = np.random.default_rng(int(t * 30))
    f = f.copy()
    for _ in range(int(10 + 16 * a)):
        y, h = int(r.uniform(0, H - 130)), int(r.uniform(14, 120))
        f[y:y + h] = np.roll(f[y:y + h], int(r.uniform(-260, 260) * a), 1)
        if r.random() < 0.4:
            f[y:y + h, :, int(r.integers(0, 3))] *= 0.25
    return f


# ---------------- the room: fire on / fire out, lights on / off / morning ----------------
def poly_mask(pts, blur_=2.0):
    m = np.zeros((SH, SW), np.float32)
    cv2.fillPoly(m, [np.int32([(x * SW, y * SH) for x, y in pts])], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), blur_) if blur_ else m


def cold(n="R_room", key="fire", opening=True):
    """a picture with the fire taken out of the fireplace (inpainted, then darkened to soot and ash)"""
    im = pic(n)
    m = poly_mask(C["SP"][key], 0)
    s = (SW // 2, SH // 2)
    sm = cv2.resize(np.clip(im, 0, 255).astype(np.uint8), s, interpolation=cv2.INTER_AREA)
    mk = (cv2.resize(cv2.dilate(m, np.ones((15, 15), np.uint8)), s) > 0.05).astype(np.uint8)
    fill = cv2.resize(cv2.inpaint(sm, mk, 9, cv2.INPAINT_TELEA), (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    lum = fill.mean(2, keepdims=True)
    fill = lum * 0.30 * np.array([1.0, 0.98, 0.96], np.float32)  # cold soot
    a = np.clip(cv2.GaussianBlur(cv2.dilate(m, np.ones((9, 9), np.uint8)), (0, 0), 6)[..., None] * 1.3, 0, 1)
    out = im * (1 - a) + fill * a
    if opening:  # the whole opening darker without the fire's light
        op = poly_mask(C["SP"]["open"], 3)[..., None]
        out = out * (1 - 0.55 * op)
    return out


def room_cold():
    return cold("R_room", "fire", True)


def with_plate(im, src):
    """the plate of cookies (cut from the close-up) set on the hearth of the room picture"""
    P = C["SP"]["platecut"]
    x0, y0, x1, y1 = int(P["box"][0] * SW), int(P["box"][1] * SH), int(P["box"][2] * SW), int(P["box"][3] * SH)
    q = src[y0:y1, x0:x1].copy()
    a = np.zeros(q.shape[:2], np.float32)
    for cx, cy, rx, ry in P["ells"]:
        cv2.ellipse(a, (int(cx * SW - x0), int(cy * SH - y0)), (int(rx * SW), int(ry * SH)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    a = cv2.GaussianBlur(a, (0, 0), 2.5)[..., None]
    k = P["w"] * SW / q.shape[1]
    q = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)[..., None]
    h, w = q.shape[:2]
    X, Y = int(P["at"][0] * SW - w / 2), int(P["at"][1] * SH - h)
    out = im.copy()
    sh = np.zeros(out.shape[:2], np.float32)  # a soft shadow under the plate
    cv2.ellipse(sh, (int(P["at"][0] * SW), int(P["at"][1] * SH - 4)), (int(w * 0.48), int(h * 0.16)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    sh = cv2.GaussianBlur(sh, (0, 0), 6)[..., None] * 0.45
    out = out * (1 - sh)
    R = out[Y:Y + h, X:X + w]
    out[Y:Y + h, X:X + w] = R * (1 - a) + q * a
    return out


def room(t, fire=1.0):
    """fire 1 = burning (flickering), 0 = cold; the plate of cookies is on the hearth in both"""
    hot = need("room_hot", lambda: with_plate(pic("R_room"), pic("R_plate")))
    if fire >= 0.999:
        return hot
    cld = need("room_cld", lambda: with_plate(room_cold(), need("pcold", plate_cold)))
    if fire <= 0.001:
        return cld
    return hot * fire + cld * (1 - fire)


def opening_screen(M):
    """the fireplace opening on screen (0..1): the legs are only seen inside it"""
    return cv2.warpAffine(need("openm", lambda: poly_mask(C["SP"]["open"], 1.5)), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def firelight(f, M, t, k=1.0):
    """the fire's flicker on the room (bright warm pulses)"""
    if k <= 0:
        return f
    x, y, z = at(M, *C["SP"]["firec"])
    fl = 0.75 + 0.25 * math.sin(t * 13) * math.sin(t * 5.3 + 1) + 0.1 * math.sin(t * 29)
    g = np.exp(-((xx - x) / (700 * z / BASE)) ** 2 - ((yy - y) / (800 * z / BASE)) ** 2)[..., None] * 0.16 * k * fl
    return f * (1 + g * np.array([0.35, 0.7, 1.2], np.float32))


def warm(f):
    """the lit room: bright and warm enough for frame 1 (hookcheck V >= 130, S >= 100)"""
    g = np.clip(f / 255, 0, 1) ** C["SP"]["warm"][0]
    lum = g.mean(2, keepdims=True)
    return 255 * np.clip((lum + (g - lum) * C["SP"]["warm"][1]) * np.array(C["SP"]["warm"][2], np.float32), 0, 1)


def nightg(f, M, t, k=1.0, tree=1.0):
    """lights off: blue moonlight, only the tree lights glow"""
    lum = f.mean(2, keepdims=True)
    g = (lum + (f - lum) * 0.55) * np.array([1.25, 0.82, 0.62], np.float32) * 0.42
    x, y, z = at(M, *C["SP"]["treec"])
    tw = 0.9 + 0.1 * math.sin(t * 3.3)
    glow = np.exp(-((xx - x) / (420 * z / BASE)) ** 2 - ((yy - y) / (700 * z / BASE)) ** 2)[..., None]
    g = g + f * glow * 0.55 * tree * tw * np.array([0.7, 0.9, 1.1], np.float32)
    return f * (1 - k) + g * k


def morning(f):
    g = np.clip(f / 255, 0, 1) ** C["SP"]["morng"][0]
    lum = g.mean(2, keepdims=True)
    return 255 * np.clip((lum + (g - lum) * C["SP"]["morng"][1]) * np.array(C["SP"]["morng"][2], np.float32) + 0.03, 0, 1)


def soot_fall(f, M, t, t0, dur, amt=1.0, puff=0.0):
    """black grains and dust falling down the flue into the fireplace"""
    if t < t0 or t > t0 + dur + 1.0:
        return f
    S = C["SP"]
    x0, y0, z = at(M, S["hang"][0], S["hang"][1])
    x1, y1, _ = at(M, S["hearth"][0], S["hearth"][1])
    r = np.random.default_rng(7)
    g = f.copy()
    for i in range(140):
        st = t0 + r.uniform(0, dur)
        u = (t - st) / 0.6
        if not 0 <= u <= 1:
            continue
        x = x0 + r.uniform(-1, 1) * 130 * z / BASE
        y = y0 + (y1 - y0) * u * u
        cv2.circle(g, (int(x), int(y)), max(1, int(r.uniform(1.5, 4) * z / BASE)), (18, 16, 16), -1, cv2.LINE_AA)
    if puff > 0:
        k = np.exp(-((xx - (x0 + x1) / 2) / (260 * z / BASE)) ** 2 - ((yy - y1) / (120 * z / BASE)) ** 2)[..., None] * puff
        g = g * (1 - 0.6 * k) + np.array([60, 58, 60], np.float32) * 0.6 * k
    return f * (1 - amt) + g * amt


# ---------------- THE SWEEP placed in the room ----------------
def legs_in_chimney(f, M, t, down=0.0, kick=1.0, grade=(1, 1, 1)):
    """only the legs, hanging down the flue into the opening; down 0 = boots just below the lintel, 1 = boots on the hearth"""
    S = C["SP"]
    xh, yh, z = at(M, *S["hang"])
    xf, yf, _ = at(M, *S["hearth"])
    sp = sw()
    hgt = S["ht"] * SH * z
    s = hgt / sp.Htot
    leglen = sp.Lg * s * S.get("stretch", 1.35)
    foot_y = yh + (S["dangle"] * (yf - yh)) + (yf - yh) * (1 - S["dangle"]) * down
    sw_ = kick * (0.10 * math.sin(t * 2.2) + 0.05 * math.sin(t * 5.1))
    m = opening_screen(M)
    return sp.draw(f, xh, foot_y, hgt, t, hipL=sw_, hipR=-sw_ * 0.8 + 0.03, stretch=S.get("stretch", 1.35), parts=("legL", "legR"), mask=m, grade=grade)


def sweep_at(f, M, gx, gy, ht, t, grade=(1, 1, 1), out=None, **k):
    x, y, z = at(M, gx, gy)
    return sw().draw(f, x, y, ht * SH * z, t, grade=grade, out=out, **k)


def ember_glow(f, o, a):
    """the embers light the soot around its eyes"""
    if a <= 0 or "eyes" not in o:
        return f
    for ex, ey in o["eyes"]:
        r = 90 * o["s"] / 0.5
        g = np.exp(-(((xx - ex) / r) ** 2 + ((yy - ey) / r) ** 2))[..., None] * 0.35 * a
        f = f + g * np.array([40, 120, 255], np.float32)
    return f


# ---------------- Pip ----------------
def pip(f, n, X, Y, s, t, ang=0.0, grade=(1, 1, 1), bob=1.0, talk=True, **k):
    m = float(C["mouth"][min(len(C["mouth"]) - 1, int(t * FPS_))]) if talk else 0.0
    k.setdefault("mouth", m)
    k.setdefault("lid", blinkt(t))
    b = bob * (5 * math.sin(t * 2.3) - 10 * m)
    return who(n).draw(f, X + bob * 6 * math.sin(t * 1.9), Y + b, s, ang + bob * (0.018 * math.sin(t * 1.6) + 0.02 * m * math.sin(t * 5)), np.array(grade, np.float32), **k)


def selfie(t, zz, px, py, ps, legs=None, bgb=0.0, name="P_pip", cxy=None, fire=1.0, grade=(1.0, 1.0, 1.0), pipk=None, **k):
    """Pip in front of the room; legs = dict for legs_in_chimney()"""
    S = C["SP"]
    c = cxy or S["selfc"]
    M = cam(c[0], c[1], zz, t, 1.0)
    f = room(t, fire)
    f = warp(f, M)
    f = firelight(f, M, t, fire)
    if legs is not None:
        f = legs_in_chimney(f, M, t, **legs)
    f = warm(f)
    if bgb:
        f = blur(f, bgb)
    if px is not None:
        f = pip(f, name, px, py, ps, t, grade=grade, **(pipk or {}), **k)
    return f


def shot(t):
    T, E, S, EV = C["T"], C["END"], C["SP"], C["EV"]
    if t < T["plate"] - 0.05:  # ---------------- the rule; the legs hang in the fire behind her
        p1 = ease((t - T["nobody"] + 0.04) / 0.12)
        zz = 1.0 + 0.03 * t / 3 + 0.08 * p1
        return selfie(t, zz, 280 - 30 * p1, 1480 + 50 * p1, 0.76 + 0.08 * p1, dict(down=0.0, kick=1.0 + 2.0 * (0.4 < t < 0.9)))
    if t < T["else"] - 0.04:  # the plate: "If the plate's still full in the morning,"
        v = t - T["plate"]
        M = cam(*S["platec"], 1.15 + 0.10 * v, t, 0.7)
        f = warm(firelight(warp(pic("R_plate"), M), M, t, 1.0))
        return f
    if t < T["d1"] - 0.30:  # "it ate something else." push in on the fireplace over her shoulder
        v = ease((t - T["else"] + 0.04) / 0.18)
        c = [a + (b - a) * v for a, b in zip(S["selfc"], S["firezoom"][:2])]
        return selfie(t, 1.10 + 0.25 * v, 260 - 120 * v, 1500 + 120 * v, 0.82 + 0.04 * v, dict(down=0.0, kick=1.4), cxy=c, bgb=0.0)
    if t < S_stock():  # the robot; we look at the legs; they yank up
        a = ease((t - T["d1"] + 0.30) / 0.30)
        c = [p + (q - p) * a for p, q in zip(S["selfc"], S["firezoom"][:2])]
        zz = 1.10 + (S["firezoom"][2] - 1.10) * a + 0.05 * max(0, t - T["d1"])
        M = cam(c[0], c[1], zz, t, 0.9)
        f = warp(room(t, 1.0), M)
        f = firelight(f, M, t)
        y = C["YANK"]
        up = ease((t - y) / 0.16)
        if up < 1:
            f = legs_in_chimney(f, M, t, down=-1.6 * up, kick=1.0 + (0.6 if t > T["d1"] + 1.0 else 0))
        f = soot_fall(f, M, t, y, 0.5, 1.0, puff=0.6 * max(0, 1 - abs(t - y - 0.45) / 0.4))
        f = warm(f)
        sp = 110 * math.sin(math.pi * min(1, max(0, (t - T["d1"] + 0.30) / 0.30)))
        if sp > 8:
            f = cv2.blur(f, (int(sp) | 1, 5))
        if a < 1:  # Pip's shoulder sliding out of frame
            f = pip(f, "P_pip", 140 - 700 * a, 1620 + 120 * a, 0.86, t, talk=False, mouth=0.1)
        return f
    if t < T["night"] - 0.05:  # "Those are stockings. Relax. So, I'm not watching. I'm going to bed. You're watching."
        p = ease((t - T["you"] + 0.04) / 0.10)
        q = ease((t - T["so"] + 0.04) / 0.12)
        f = selfie(t, 1.0 + 0.06 * q + 0.10 * p, 300 + 40 * q + 100 * p, 1490 + 30 * q + 150 * p, 0.78 + 0.08 * q + 0.30 * p, None, bgb=4 * p,
                   pipk=dict(smile=0.0), ang=-0.05 if t < T["so"] else 0.0)
        f = soot_fall(f, cam(*S["selfc"], 1.0, t), t, C["YANK"], 0.5, 0.6)
        return f
    if t < EV["off"]:  # "Goodnight, chat. Don't eat my cookies." she leans in, then leaves; the phone stays on the shelf
        lean = ease((t - T["night"]) / 0.25)
        gone = ease((t - E["dont"] - 0.05) / 0.35)
        f = selfie(t, 1.0, 320 + 60 * lean + 900 * gone, 1480 + 50 * lean, 0.84 + 0.14 * lean, None, talk=gone < 0.1)
        return f
    if t < EV["stand"] - 0.02:  # ---------------- midnight: lights off, soot, the fire dies, the legs come down
        M = fixed(S["nightc"])
        fire = max(0.0, 1 - ease((t - EV["fire"]) / 1.0))
        f = warp(room(t, fire), M)
        f = firelight(f, M, t, fire * 0.8)
        f = nightg(f, M, t, 1.0)
        down = ease((t - EV["legs"]) / (EV["floor"] - EV["legs"]))
        if t > EV["legs"]:
            f = legs_in_chimney(f, M, t, down=-1.2 + 2.2 * down, kick=0.15, grade=NG)
        f = soot_fall(f, M, t, EV["soot"], 1.2, 1.0, puff=0.8 * max(0, 1 - abs(t - EV["floor"] - 0.2) / 0.4))
        x, y, z = at(M, *S["firec"])
        if fire > 0:  # what is left of the fire glows a little through the dark
            f = f + np.exp(-((xx - x) / 160) ** 2 - ((yy - y) / 90) ** 2)[..., None] * np.array([20, 70, 200], np.float32) * fire * 0.5
        return f
    if t < EV["bend"]:  # it stands up out of the fireplace: the camera climbs from its boots to its face
        u = ease((t - EV["stand"]) / (EV["bend"] - EV["stand"] - 0.1))
        zz = S["tilt"][2]
        cy = S["tilt"][0] + (S["tilt"][1] - S["tilt"][0]) * u
        d = shake(t, 8 * max(0, 1 - (t - EV["stand"]) / 0.4))
        M = matrix(*clampc(S["stand"][0], cy, zz), zz, 0, d[0], d[1])
        f = nightg(warp(room(t, 0.0), M), M, t, 1.0)
        gx, gy, ht = S["stand"]
        o = {}
        f = sweep_at(f, M, gx, gy, ht, t, head_ang=0.22 + 0.04 * math.sin(t * 2), hipL=0.04, hipR=-0.04, armL=0.06, armR=-0.06, stretch=S["stretch_up"], grade=NG,
                     eyes=0.0, out=o)
        return f
    if t < T["d2"] - 0.05:  # wide: it bends down to the plate on the hearth and sniffs
        M = fixed(S["nightc"])
        f = nightg(warp(room(t, 0.0), M), M, t, 1.0)
        b = ease((t - EV["bend"]) / 0.55)
        sn = [q for q in C["SNORE"] if t >= q]
        sniff = 0.05 * math.sin(min(1, (t - sn[-1]) / 0.25) * math.pi) if sn else 0
        gx, gy, ht = S["stand"]
        f = sweep_at(f, M, gx, gy, ht, t, lean=S["bendang"] * b, head_ang=0.22 * (1 - b) - 0.55 * b + sniff * 3, hipL=0.04, hipR=-0.04 + 0.08 * b,
                     armL=0.06 + 0.25 * b, armR=-0.06 - 0.10 * b, stretch=S["stretch_up"], grade=NG)
        return f
    if t < T["TURN"]:  # "It's not eating the cookies." its face over the plate
        v = t - T["d2"]
        M = cam(*S["platec"], 1.25 + 0.05 * v, t, 0.3)
        f = nightg(warp(need("pcold", plate_cold), M), M, t, 1.0, tree=0.4)
        sp = sw()
        h = 3300
        X, Y = sp.feet_for(500, 930 + 25 * v, h, lean=0.0, head_ang=0.30, stretch=1.0)
        f = sp.draw(f, X, Y, h, t, head_ang=0.30 + 0.03 * math.sin(t * 2), parts=("armR", "head"), armR=0.75 - 0.05 * v, grade=NG)
        return f
    if t < T["HUSS"] - 0.04:  # it turns to the phone: embers; the count falls; then it walks to us in three steps
        e = ease((t - EV["turn"]) / 0.14)
        steps = [T["d3"] + 0.25, T["d3"] + 0.85, T["d3"] + 1.45]
        n = sum(1 for q in steps if t >= q)
        q = (n - 1 + ease((t - steps[n - 1]) / 0.28)) if n else 0.0
        push = 0.10 * ease((t - T["TURN"]) / 0.6) + 0.22 * q
        zz = S["nightc"][2] * (1 + push)
        M = matrix(*clampc(S["nightc"][0], S["nightc"][1] - 0.12 * min(1, push * 2), zz), zz)
        f = nightg(warp(room(t, 0.0), M), M, t, 1.0)
        if q > 0:
            f = blur(f, 3 * q)
        sp = sw()
        h = 1500 * (1 + 0.55 * q) * (1 + push * 0.5)
        hang = 0.28 * (1 - e) - 0.05 * e
        X, Y = sp.feet_for(560 - 20 * q, 820 + 40 * q, h, lean=S["bendang"] * 0.5 * (1 - e), head_ang=hang, stretch=S["stretch_up"])
        o = {}
        bob = 18 * math.sin(min(1, max(0, (t - steps[n - 1]) / 0.28)) * math.pi) if n else 0
        f = sp.draw(f, X, Y - bob, h, t, lean=S["bendang"] * 0.5 * (1 - e), head_ang=hang, eyes=e, armL=-0.12 - 0.25 * e, armR=0.12 + 0.35 * e, stretch=S["stretch_up"],
                    grade=NG, out=o, hipL=0.12 * math.sin(q * math.pi), hipR=-0.12 * math.sin(q * math.pi))
        f = ember_glow(f, o, e)
        return f
    if t < C["DAWN"] - 0.05:  # HUSS: its face, closer every breath, the mouth opens wider than the face
        HU = C["HUSS"]
        k = sum(1 for h_ in HU if t >= h_)
        last = max([h_ for h_ in HU if t >= h_], default=HU[0])
        d = shake(t, 16 * max(0, 1 - (t - last) / 0.3))
        zz = S["nightc"][2] * 2.0
        M = matrix(*clampc(S["nightc"][0], 0.40, zz), zz, 0, d[0], d[1])
        f = nightg(blur(warp(room(t, 0.0), M), 12), M, t, 1.0)
        sp = sw()
        h = 3600 * (1 + 0.10 * k + 0.15 * (t - HU[0]))
        mo = min(1.55, 0.26 * k + 0.30 * ease((t - last) / 0.1))
        X, Y = sp.feet_for(540 + d[0], 760 + d[1] - 40 * k, h, head_ang=0.04 * math.sin(t * 7), stretch=1.0)
        o = {}
        f = sp.draw(f, X, Y, h, t, head_ang=0.04 * math.sin(t * 7), eyes=1.0, mouth=mo, parts=("body", "armL", "armR", "head"), armL=0.45, armR=-0.45, out=o, grade=NG)
        f = ember_glow(f, o, 1.0)
        g = (t - (C["DAWN"] - 0.30)) / 0.25
        return torn(f, g, t) if g > 0 else f
    if t < T["morn"] - 0.50:  # connection lost, then a new morning
        return np.zeros((H, W, 3), np.float32) + 6
    # ---------------- morning ----------------
    if t < T["full"] - 0.05:
        p = ease((t - T["come"] + 0.04) / 0.12)
        f = mroom(t, 1.0 + 0.06 * p)
        return pip(f, "P_pip", 300 + 30 * p, 1490 + 30 * p, 0.80 + 0.06 * p, t, grade=(1.04, 1.03, 1.0))
    if t < T["wait"] - 0.05:  # the plate is still full
        v = t - T["full"]
        M = cam(*S["platec"], 1.15 + 0.08 * v, t, 0.6)
        return morning(warp(need("pcold", plate_cold), M))
    p = ease((t - T["one"] + 0.04) / 0.14)
    dropk = ease((t - C["DROP"]) / 0.14)
    f = mroom(t, 1.0 + 0.04 * p, legs=dropk)
    return pip(f, "P_pip", 250 - 10 * p, 1500 + 20 * p, 0.82 + 0.06 * p, t, grade=(1.04, 1.03, 1.0), wide=0.4 + 0.5 * p)


NG = (0.70, 0.78, 0.92)  # the thing in moonlight (the room is graded first, the thing after, so its face reads)


def fixed(c):
    """the phone set down on the shelf: no hand shake"""
    return matrix(*clampc(c[0], c[1], c[2]), c[2])


def plate_on_hearth(f, M):
    return f


def plate_cold():
    return cold("R_plate", "plate_fire", False)


def mroom(t, zz, legs=0.0):
    S = C["SP"]
    M = cam(S["selfc"][0], S["selfc"][1], zz, t, 1.0)
    f = warp(room(t, 0.0), M)
    if legs > 0:  # the legs drop back down behind her
        b = 0.12 * math.sin(min(1, (t - C["DROP"] - 0.14) / 0.5) * math.pi * 3) * max(0, 1 - (t - C["DROP"] - 0.14) / 0.6) if t > C["DROP"] + 0.14 else 0
        f = legs_in_chimney(f, M, t, down=-1.6 + 1.6 * legs + b, kick=0.6)
        f = soot_fall(f, M, t, C["DROP"] - 0.05, 0.4, 1.0, puff=0.7 * max(0, 1 - abs(t - C["DROP"] - 0.3) / 0.4))
    return morning(f)


# ---------------- words on screen ----------------
HOT = {"cookies", "watches", "eat", "full", "else", "legs", "chimney", "stockings", "watching", "bed", "goodnight", "cookies.", "count", "morning", "one"}
REDK = {"else", "d1", "you", "one", "d4"}
POPS = [(-270, -420, 150), (270, 400, 120), (-260, -480, 165), (250, 430, 140), (-250, -440, 150), (230, 420, 180)]


def viewers(t):
    T, E, EV = C["T"], C["END"], C["EV"]
    if t >= C["DAWN"] - 0.05:
        return 1
    ks = [(0, 1206), (T["d1"], 4810), (T["stock"], 6990), (T["night"], 12402), (EV["legs"], 19870), (EV["stand"], 33150), (T["d2"], 41998), (EV["turn"], 42000),
          (T["d3"], 18210), (T["HUSS"], 3307), (C["DAWN"] - 0.3, 1)]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if a <= t < b:
            return x + (y - x) * ((t - a) / (b - a)) ** (0.8 if y > x else 0.6)
    return ks[-1][1]


NM = ["cocoa_bean", "jinglejoe", "3amsnack", "mittens44", "grandpa_ray", "the_chimney"]


def messages():
    T, E, EV = C["T"], C["END"], C["EV"]
    m = [(0.05, "jinglejoe", "first"), (0.35, "cocoa_bean", "cozyyy"), (T["rule"] + 1.0, "3amsnack", "why are there boots in your fire"), (T["rule"] + 2.2, "mittens44", "PIP BEHIND YOU"),
         (T["nobody"] + 0.4, "grandpa_ray", "it moved"), (T["nobody"] + 1.2, "cocoa_bean", "LEGS??"), (T["plate"] + 0.3, "jinglejoe", "those cookies look good"), (T["else"] + 0.2, "3amsnack", "something ELSE?"),
         (T["else"] + 0.9, "mittens44", "LOOK UP"), (T["d1"] + 0.6, "grandpa_ray", "THE BOOTS"), (C["YANK"] + 0.15, "cocoa_bean", "THEY WENT UP"), (C["YANK"] + 0.5, "3amsnack", "bro"),
         (T["relax"] + 0.2, "mittens44", "those are NOT stockings"), (T["so"] + 0.4, "jinglejoe", "loophole queen"), (T["you"] + 0.2, "grandpa_ray", "no no no"), (T["you"] + 0.7, "cocoa_bean", "im not watching"),
         (T["night"] + 0.3, "3amsnack", "night pip"), (E["dont"] + 0.1, "mittens44", "dont go"), (EV["off"] + 0.3, "jinglejoe", "its dark"), (EV["soot"] + 0.3, "grandpa_ray", "listen"),
         (EV["fire"] + 0.4, "3amsnack", "the fire"), (EV["legs"] + 0.3, "cocoa_bean", "THE LEGS"), (EV["legs"] + 0.8, "mittens44", "PIP WAKE UP"), (EV["floor"] + 0.1, "jinglejoe", "ITS IN THE ROOM"),
         (EV["stand"] + 0.3, "grandpa_ray", "how tall is that"), (EV["stand"] + 0.8, "3amsnack", "PIP"), (EV["bend"] + 0.3, "cocoa_bean", "eat the cookies eat the cookies"),
         (EV["bend"] + 0.9, "mittens44", "why isnt it eating"), (T["d2"] + 0.6, "jinglejoe", "its looking at the camera")]
    for j, s in enumerate(C["LEFT"]):
        m.append((s, NM[j % 5], "left"))
    m += [(C["DAWN"] + 1.0, "pip", "good morning!!")]
    return sorted(m)


def words(ctx, t):
    T, E, EV = C["T"], C["END"], C["EV"]
    dead = C["DAWN"] - 0.05 <= t < T["morn"] - 0.50
    ui.live(ctx, t, viewers(t), not dead, title="PIP'S COOKIE CAM")
    if not dead:
        ui.chat(ctx, t, [m for m in need("msgs", messages) if (t < C["DAWN"] or m[0] >= C["DAWN"]) and m[1] != "pip"])
    if t < 2.4:
        text(ctx, "IN THIS TOWN #11", W / 2, 128, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, (2.4 - t) / 0.2))
    for k, wh, am, sp in (("d1", "mittens44", 5, False), ("d2", "cocoa_bean", 2, False), ("d3", "grandpa_ray", 10, False), ("d4", "the_chimney", 1, True)):
        w0 = [(s, w) for s, e, w, q in C["W2"] if q == k]
        t1 = E[k] + (0.42 if k != "d4" else 1.4)
        ui.banner(ctx, t, T[k] - 0.34, t1, wh, am, None, w0, spooky=sp)
    if EV["off"] <= t < T["d2"] - 0.05:  # the clock
        a = t - EV["off"]
        text(ctx, "12:00 AM", W / 2, 470, 120, WHT, scale=0.7 + 0.3 * min(1, a / 0.1), alpha=min(1, a / 0.1) * (1 if t < EV["stand"] else max(0, 1 - (t - EV["stand"]) / 0.2)))
    for k, ht in enumerate(C["SNORE"]):
        a = t - ht
        if 0 <= a < 0.8 and t < T["d2"] - 0.05:
            text(ctx, "HUSS", (330, 760, 560)[k], (760, 700, 600)[k], (110, 130, 150)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.08) - 0.12 * min(1, max(0, a - 0.08) / 0.12),
                 alpha=min(1, (0.8 - a) / 0.3), rot=(-0.12, 0.10, 0.0)[k])
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.8 and t < C["DAWN"] - 0.05:
            dx, dy, sz = POPS[k % 6]
            sc = 0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15)
            text(ctx, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=sc, alpha=1.0 if a < 0.5 else max(0, (0.8 - a) / 0.3))
    if T["full"] <= t < T["wait"] - 0.05:
        a = t - T["full"]
        text(ctx, "STILL FULL", W / 2, 470, 130, YEL, scale=0.5 + 0.62 * min(1, a / 0.08) - 0.12 * min(1, max(0, a - 0.08) / 0.12), rot=-0.05)
    if T["one"] - 0.1 <= t:  # the one viewer: you
        a = t - T["one"] + 0.1
        ui.ring(ctx, t, a)
    if not (T["HUSS"] <= t < T["morn"] - 0.5):
        ui.caption(ctx, t, [w for w in C["W2"] if w[3][0] != "d" or not w[3][1:].isdigit()], HOT, REDK)
    if dead:
        text(ctx, "CONNECTION LOST", W / 2, 900, 100, WHT)
    if t >= E["d4"] + 1.25:
        a = min(1, (t - E["d4"] - 1.25) / 0.2)
        text(ctx, "PART 2?", W / 2, 640, 170, YEL, scale=0.7 + 0.3 * a, alpha=a)


def S_stock():
    return C["T"]["stock"] - 0.05


def frame(i):
    t = i / FPS_
    f = shot(t)
    return onframe(post(lens(np.clip(f, 0, 255).astype(np.float32)), i), lambda c: words(c, t))


def run(argv, ctx):
    C.update(ctx)
    C["SP"] = json.load(open(os.path.join(HERE, "spots.json")))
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
