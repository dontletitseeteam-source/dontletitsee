"""In This Town #18 "Just Air": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~2.5 s.
balloon.py = THE FIFTH BALLOON (a too-tall figure twisted out of black balloons, its face drawn live in silver marker) + the party balloons (names written in
code, so every count is exact); people.py = the kid / Mom / Dad; engine25.py = camera, grain, captions. The living room, wall, hallway and family pictures
are #13-#17's; the New Year's balloons in the room are drawn on top."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from people import Face
from tree import affine, paste, prem
from sweep import comp
from balloon import Bal

C, A = {}, {}
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get("IMGDIR", os.path.join(HERE, "img"))
MSK = os.environ.get("MASKDIR", os.path.join(HERE, "masks"))
FPS_ = 30
DAY = (1.02, 1.02, 1.04)
NIGHTG = (0.62, 0.50, 0.46)   # BGR: blue night


def need(k, fn):
    if k not in A:
        A[k] = fn()
    return A[k]


def pic(n):
    return need("p_" + n, lambda: load(IMG, n))


def soft(n, s=14):
    return need(f"b_{n}{s}", lambda: cv2.GaussianBlur(pic(n), (0, 0), s))


def has(n):
    return imread(IMG, n) is not None


def who(n, kind=Face):
    def mk():
        im = imread(IMG, n)
        m = cv2.imread(os.path.join(MSK, n + ".png"), 0)
        if m is None:
            m = np.full(im.shape[:2], 255, np.uint8)
        return kind(im, m, C["SP"][n])
    return need("f_" + n, mk)


def thing():
    def mk():
        k = imread(IMG, "K_talk")
        return Bal(IMG, kidface=k[250:800, 120:640])
    return need("thing", mk)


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


def layer(fn):
    """a full-frame cairo drawing as premultiplied float BGRA"""
    a = np.zeros((H, W, 4), np.uint8)
    sf = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    fn(cairo.Context(sf))
    sf.flush()
    return a.astype(np.float32)


def over(f, L, mask=None):
    al = L[..., 3:] / 255
    col = L[..., :3]
    if mask is not None:
        al, col = al * mask[..., None], col * mask[..., None]
    return f * (1 - al) + col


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
    """night grade that keeps lit things (lamps, tree lights): dark blue, bright things stay warm"""
    lum = f.mean(2, keepdims=True)
    lit = np.clip((lum - 195) / 45, 0, 1)
    dk = f * np.array((0.80, 0.55, 0.42), np.float32) * 0.52
    out = dk * (1 - lit) + f * np.array((0.70, 0.85, 1.0), np.float32) * lit
    return f * (1 - k) + out * k


def kid(f, X, Y, s, t, ang=0.0, grade=(1, 1, 1), talk=True, **k):
    m = float(C["mouth"][min(len(C["mouth"]) - 1, int(t * FPS_))]) if talk else 0.0
    k.setdefault("mouth", m), k.setdefault("lid", blinkt(t))
    return who("K_talk").draw(f, X + 5 * math.sin(t * 1.9), Y + 4 * math.sin(t * 2.3) - 9 * m, s, ang + 0.016 * math.sin(t * 1.6) + 0.02 * m * math.sin(t * 5), np.array(grade, np.float32), **k)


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

    def draw(self, f, x, y, h, lean=0.0, grade=DAY, sy=1.0, alpha=1.0, flip=False):
        s = h / self.h
        return paste(f, self.q, affine(-s if flip else s, s * sy, lean, self.fx, self.h - 4, x, y), alpha, np.array(grade, np.float32))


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


def stand(f, M, t, key, grade=None, out=None, **k):
    """the creature standing at picture point (gx, gy) (its feet), ht = height in picture heights (feet to the top of its head balloon)"""
    gx, gy, ht = C["SP"][key]
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    g = thing()
    s = h / g.Htot
    o = {} if out is None else out
    k.setdefault("breath", breathe(t))
    f = shadow(f, x, y, 0.16 * h, 0.018 * h, 0.35)
    f = g.draw(f, x, y, h, grade=grade, out=o, t=t, **k)
    return f, o


# ---------------- New Year's balloons in the living room (drawn on top of #13's room) ----------------
DECOR = [(0.06, 0.20, 0.046, "gold"), (0.13, 0.14, 0.040, "black"), (0.03, 0.11, 0.036, "gold"), (0.18, 0.22, 0.034, "gold"),
         (0.94, 0.19, 0.046, "gold"), (0.87, 0.13, 0.040, "black"), (0.97, 0.10, 0.036, "gold"), (0.82, 0.23, 0.034, "gold")]


def decor(f, M, t, grade=None, alpha=1.0, pull=None):
    """party balloons bobbing up near the beams, strings hanging down; pull = (x, y, k): they lean towards a point (it breathes in)"""
    g = thing()
    L = np.zeros((H, W, 4), np.float32)
    strings = []
    for j, (gx, gy, r, kind) in enumerate(DECOR):
        x, y, z = at(M, gx, gy)
        x += 6 * math.sin(t * 1.3 + j)
        y += 5 * math.sin(t * 1.7 + j * 2)
        if pull is not None:
            px, py, k = pull
            x, y = x + (px - x) * 0.25 * k, y + (py - y) * 0.25 * k
        rr = r * SW * z
        kn = g.party(L, x, y, rr, kind, None, t, None, None if grade is None else np.array(grade, np.float32), tilt=0.1 * math.sin(t + j))
        strings.append((kn, rr))
    f = comp(f, L, None, None, alpha)

    def st(c):
        c.set_line_width(2.5)
        for j, (kn, rr) in enumerate(strings):
            c.set_source_rgba(0.95 * (grade[2] if grade else 1), 0.85 * (grade[1] if grade else 1), 0.6 * (grade[0] if grade else 1), 0.8 * alpha)
            c.move_to(*kn)
            for i in range(1, 9):
                c.line_to(kn[0] + 7 * math.sin(i * 1.7 + t * 2 + j), kn[1] + rr * 0.35 * i)
            c.stroke()
    return over(f, layer(st))


# ---------------- the balloons on the wall ----------------
def wall(t, cam_, grade="warm", seed=2.0, a=0.4):
    M = cam(*cam_, t, a, seed)
    f = warp(pic("WALL"), M)
    if grade == "night":
        f = night(f)
    elif grade == "morn":
        f = morning(f)
    elif grade == "dim":
        f = sat(f, 0.95, 1.05) * np.array((0.80, 0.70, 0.66), np.float32)
    else:
        f = warm(f)
    return f, M


def bunch(f, M, t, items, grade=None, out=None, tie=(0.40, 0.80)):
    """items = [(gx, gy, r (picture widths), kind, name, appear_t, scale, extra)] -> balloons on the wall, strings down to a tie point"""
    g = thing()
    G = None if grade is None else np.array(grade, np.float32)
    L = np.zeros((H, W, 4), np.float32)
    tx, ty, _ = at(M, *tie)
    sl = []
    for j, it in enumerate(items):
        gx, gy, r, kind, name, t0, sc = it[:7]
        ex = it[7] if len(it) > 7 else {}
        u = (t - t0) / 0.18 if t0 is not None else 1.0
        if u <= 0:
            continue
        x, y, z = at(M, gx, gy)
        x += 5 * math.sin(t * 1.2 + j * 1.9) + ex.get("dx", 0.0)
        y += 6 * math.sin(t * 1.5 + j) + ex.get("dy", 0.0)
        rr = r * SW * z * sc * (0.6 + 0.4 * back(u)) * (1 + ex.get("swell", 0.0))
        nm = name if (ex.get("name_t") is None or t >= ex["name_t"]) else None
        kn = g.party(L, x, y, rr, kind, nm, t, None, G, tilt=0.06 * math.sin(t * 0.9 + j), face=ex.get("face"))
        sl.append((kn, kind))
        if out is not None:
            out[j] = (x, y, rr)
    f = comp(f, L)

    def st(c):
        c.set_line_width(2.6)
        for kn, kind in sl:
            c.set_source_rgba(0.95, 0.86, 0.62, 0.85) if kind != "black" else c.set_source_rgba(0.75, 0.75, 0.80, 0.85)
            c.move_to(*kn)
            for i in range(1, 11):
                u = i / 10
                c.line_to(kn[0] + (tx - kn[0]) * u + 8 * math.sin(u * 14 + t * 2), kn[1] + (ty - kn[1]) * u)
            c.stroke()
    return over(f, layer(st))


ROW = [(0.24, 0.40), (0.38, 0.36), (0.52, 0.40), (0.66, 0.36), (0.80, 0.40)]
NAMES = ["MOM", "DAD", "SIS", "ME"]


def ring_(c, x, y, r, a, k=1.0, lw0=26, lw1=15, col=(1, 0.15, 0.15)):
    c.save(), c.translate(x, y), c.rotate(-0.4)
    for lw, cc in ((lw0, (0, 0, 0, 0.6 * a)), (lw1, (*col, a))):
        c.new_path()
        n = 40
        for i in range(int(n * min(1, k)) + 1):
            q = 2 * math.pi * i / n * 1.06
            rr = r * (1 + 0.05 * math.sin(q * 2 + 1))
            (c.line_to if i else c.move_to)(rr * math.cos(q), rr * 0.95 * math.sin(q))
        c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_source_rgba(*cc), c.set_line_width(lw), c.stroke()
    c.restore()


def mist(f, x0, y0, x1, y1, t, k=1.0, n=26, seed=0, col=(235, 240, 248)):
    """breath pulled in a stream from (x0, y0) to (x1, y1): soft white wisps"""
    r = np.random.default_rng(seed)
    L = np.zeros((H, W), np.float32)
    for j in range(n):
        ph = (t * 1.6 + r.uniform(0, 1)) % 1.0
        u = ph
        x = x0 + (x1 - x0) * u + r.uniform(-1, 1) * 90 * (1 - u) * k
        y = y0 + (y1 - y0) * u + r.uniform(-1, 1) * 90 * (1 - u) * k + 30 * math.sin(u * 9 + j)
        rad = (34 * (1 - u) + 8) * (0.7 + 0.6 * r.uniform())
        a = math.sin(math.pi * u) * 0.55 * k
        cv2.circle(L, (int(x), int(y)), int(rad), a, -1, cv2.LINE_AA)
    L = cv2.GaussianBlur(L, (0, 0), 14)[..., None]
    return f * (1 - L) + np.array(col, np.float32) * L


# ================ the shots ================
def s_hook(t):
    """frame 1: the bright living room (New Year's balloons up), IT stands centred, whole, taller than the trees; the kid in front talking"""
    P = C["SP"]
    cx, cy, z = P["hook"]
    z += 0.04 * ease(t / 3.0)
    K = C["MOUTHW"]
    u = ease((t - K) / 0.14) if t >= K else 0.0
    if u:
        c2 = P["hook2"]
        z, cx, cy = z + (c2[2] - z) * u + 0.05 * (t - K), cx + (c2[0] - cx) * u, cy + (c2[1] - cy) * u
    M = cam(cx, cy, z, t, 0.6, 0.0)
    f = warp(pic("LR"), M)
    f = decor(f, M, t)
    eyes = 0.15 + 0.85 * ease((t - C["EYE0"]) / 0.15)
    f, o = stand(f, M, t, "c_hook", eyes=eyes, look_at=1.0, lean=0.01 * math.sin(t * 1.3), grin=0.6 + 0.4 * ease((t - C["EYE0"]) / 0.4), grade=(1.25, 1.22, 1.2))
    f = sat(f, *P["hookg"])
    if t < K + 0.10:
        k_ = P["kid"]
        f = kid(f, k_[0] - 1000 * ease((t - K + 0.02) / 0.12), k_[1], k_[2], t, wide=0.4)
    return f


def s_stakes(t):
    """it keeps your breath: close on its head balloon; on "keeps" it breathes in: the head swells, the grin stretches"""
    P = C["SP"]
    v = t - C["T"]["stakes"]
    cx, cy, z = P["stakecam"]
    M = cam(cx, cy - 0.004 * v, z + 0.05 * v, t, 0.5, 1.0)
    f = warp(soft("LR", 6), M)
    f = decor(f, M, t, alpha=0.8)
    k = ease((t - C["KEEPS"]) / 0.5)
    f, o = stand(f, M, t, "c_hook", look_at=1.0, eyes=1.0, breath=0.5 + 1.5 * k, swell=0.10 * k, grin=1.0 + 0.4 * k, wide=0.4 * k, grade=(1.25, 1.22, 1.2))
    return sat(f, 1.15, 0.68)


def s_four(t):
    """there's four of us: the family in the living room, 1 2 3 4"""
    P = C["SP"]
    v = t - C["T"]["four"]
    M = cam(0.5, 0.62, 1.18 + 0.04 * v, t, 0.4, 3.0)
    f = warp(pic("LRD"), M)
    f = decor(f, M, t)
    o = {}
    f = people(f, M, "fam4", t=t, out=o)
    C["_fam"] = [o[n] for n in P["fam4"]]
    return warm(f)


def names_items(t, five=False, swell5=0.0, eyes5=0.0):
    it = []
    for j, n in enumerate(NAMES):
        gx, gy = ROW[j] if five else (0.27 + 0.153 * j, 0.40 - 0.04 * (j % 2))
        t0 = None if five or t is None else C["INS"][j]
        it.append((gx, gy, 0.068 if five else 0.074, "gold", n, t0, 1.0, {"name_t": None if five else C["NMS"][j]}))
    if five:
        gx, gy = ROW[4]
        it.append((gx, gy, 0.068, "black", "ME", None, 1.0, {"swell": swell5}))
    return it


def s_names(t):
    """so Mom gets four balloons, with our names on: four gold balloons float in on the wall, then MOM, DAD, SIS, ME are written on them"""
    P = C["SP"]
    v = t - C["T"]["names"]
    cam_ = list(P["wallcam"])
    cam_[2] += 0.03 * v
    f, M = wall(t, cam_, "warm")
    return bunch(f, M, t, names_items(t))


def s_pump(t):
    """the pump broke: the cracked pump on the table (or the kid, annoyed)"""
    P = C["SP"]
    v = t - C["T"]["pump"]
    if has("PUMP"):
        M = cam(0.5, 0.52, 1.10 + 0.05 * v + punch(t, C["BROKE"], 0.08), t, 0.5, 4.0)
        f = warp(pic("PUMP"), M)
        sx, sy = shake(t, 10 * math.exp(-max(0, t - C["BROKE"]) / 0.15)) if t >= C["BROKE"] else (0, 0)
        return warm(warp(f, matrix(0.5, 0.5, 1.0, 0, sx, sy)) if t >= C["BROKE"] else f)
    f = need("lrblur", lambda: cv2.GaussianBlur(warm(pic("LR")), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.15, t, 0.4, 2.0))
    k_ = P["kidface"]
    return kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t)


def s_blew(t):
    """so I blew mine up myself: the kid blows up his balloon, it grows with every breath"""
    P = C["SP"]
    v = t - C["T"]["blew"]
    g = thing()
    k = sum(ease((t - p) / 0.35) for p in C["PUFFS"]) / len(C["PUFFS"])
    if has("BLOW"):
        M = cam(0.5, 0.48, 1.06 + 0.04 * v, t, 0.4, 5.0)
        f = warp(pic("BLOW"), M)
        bx, by, br = P["blowballoon"]
        x, y, z = at(M, bx, by)
        L = np.zeros((H, W, 4), np.float32)
        r = br * SW * z * (0.85 + 0.45 * k)
        g.party(L, x + (r - br * SW * z) * 0.6, y - (r - br * SW * z) * 0.9, r, "gold", "ME" if k > 0.6 else None, t, tilt=-0.5)
        return warm(comp(f, L, None, None, min(1.0, 0.0 + 1.0)) if P.get("blowover", 0) else f)
    f = need("lrblur", lambda: cv2.GaussianBlur(warm(pic("LR")), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.15, t, 0.4, 2.0))
    k_ = P["kidface"]
    f = kid(f, k_[0], k_[1], k_[2] * 1.04, t, talk=False, mouth=0.0, wide=0.2 + 0.4 * k)
    L = np.zeros((H, W, 4), np.float32)
    mx, my = P["blowmouth"]
    r = 50 + 250 * k
    g.party(L, mx + 10 * math.sin(t * 2), my + 26 + r * 1.12, r, "gold", None, t, tilt=3.1416 + 0.06 * math.sin(t * 2))
    return comp(f, L)


def s_five(t):
    """this morning, there were five balloons: the wall in morning light, 1..5, the fifth is black"""
    P = C["SP"]
    v = t - C["T"]["five"]
    cam_ = list(P["wallcam"])
    cam_[2] += 0.03 * v + punch(t, C["FIVE"], 0.06)
    f, M = wall(t, cam_, "morn")
    o = {}
    f = bunch(f, M, t, names_items(None, True, 0.04 * breathe(t)), out=o)
    C["_five"] = o
    return f


def s_two(t):
    """two of them said ME: closer on the two ME balloons, side by side"""
    P = C["SP"]
    v = t - C["T"]["two"]
    cam_ = list(P["twocam"])
    cam_[2] += 0.04 * v
    f, M = wall(t, cam_, "morn")
    o = {}
    f = bunch(f, M, t, names_items(None, True, 0.05 * breathe(t)), out=o)
    C["_two"] = o
    return f


def s_breath(t):
    """and the new one was breathing: very close on the black ME balloon: it swells and shrinks"""
    P = C["SP"]
    v = t - C["T"]["breath"]
    cam_ = list(P["blackcam"])
    cam_[2] += 0.05 * v
    f, M = wall(t, cam_, "dim")
    sw = 0.10 * (0.5 + 0.5 * math.sin((t - C["T"]["breath"]) * 5.5 - 1.5))
    return bunch(f, M, t, names_items(None, True, sw))


def s_snore(t):
    """slow huss x3 in the dark: the black balloon swells on every breath; on the third its silver-marker eyes open on it"""
    P = C["SP"]
    v = t - C["T"]["H1"]
    B = C["B1"]
    cam_ = list(P["blackcam"])
    cam_[2] += 0.10 + 0.04 * v
    f, M = wall(t, cam_, "night")
    bl = pulse(t, B, 0.12, 0.10, 0.40)
    o = {}
    f = bunch(f, M, t, names_items(None, True, 0.22 * bl), grade=NIGHTG, out=o)
    k = ease((t - C["EYES1"]) / 0.25)
    if k > 0 and 4 in o:
        x, y, r = o[4]

        def eyes(c):
            for sg in (-1, 1):
                ex, ey, er = x + sg * r * 0.34, y - r * 0.56, r * 0.17
                c.save(), c.translate(ex, ey), c.scale(1, max(0.08, k))
                c.arc(0, 0, er, 0, 2 * math.pi), c.set_source_rgba(0.9, 0.91, 0.95, 0.25), c.fill_preserve()
                c.set_source_rgba(0.9, 0.91, 0.95, 1), c.set_line_width(r * 0.06), c.stroke()
                c.arc(0, 0, er * 0.22, 0, 2 * math.pi), c.fill()
                c.restore()
                c.move_to(ex + sg * er * 1.3, ey - er * 1.6), c.line_to(ex - sg * er * 0.9, ey - er * 1.0)
                c.set_line_width(r * 0.06), c.set_line_cap(cairo.LINE_CAP_ROUND), c.stroke()
        f = over(f, layer(eyes))
    return f


def s_like(t):
    """just like me: the kid, in the dark, breathing hard"""
    P = C["SP"]
    v = t - C["T"]["like"]
    f = need("lrnblur", lambda: cv2.GaussianBlur(night(pic("LR")), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.2, t, 0.5, 2.0))
    k_ = P["kidface"]
    return kid(f, k_[0], k_[1] + 8 * math.sin(t * 9), k_[2] * (1.04 + 0.04 * v), t, grade=(0.80, 0.72, 0.74), wide=0.5)


def s_door(t):
    """that night, it was taller than the door: the hallway at night, it stands by the door, tilt up from the DOOR line to its head"""
    P = C["SP"]
    v = t - C["T"]["door"]
    k = ease(v / 1.0)
    cx, cy, z = P["doorcam"]
    M = cam(cx, cy - P["tilt"] * k, z, t, 0.4, 5.0)
    f = warp(need("halln", lambda: night(pic("HALL"))), M)
    o = {}
    f, o = stand(f, M, t, "c_door", grade=NIGHTG, out=o, look_at=1.0, lean=-0.02, eyes=1.0)
    dx, dy, _ = at(M, *P["doortop"])
    C["_dtop"] = (dx, dy)
    C["_ttop"] = o.get("top")
    return f


def s_every(t):
    """every balloon on it said ME: the camera climbs its body in the dark hallway, ME, ME, ME"""
    P = C["SP"]
    v = t - C["T"]["every"]
    k = ease(v / 1.6)
    cx, cy, z = P["everycam"]
    M = cam(cx, cy - P["everytilt"] * k, z, t, 0.3, 6.0)
    f = warp(need("halln", lambda: night(pic("HALL"))), M)
    o = {}
    f, o = stand(f, M, t, "c_door", grade=(0.78, 0.70, 0.70), out=o, look_at=1.0, eyes=1.0, lean=-0.02)
    C["_every"] = o
    # a torch beam on it
    x, y = o["chest"]
    g = np.exp(-(((xx - x) / 330) ** 2 + ((yy - y + 200 * k) / 520) ** 2))[..., None]
    return f * (0.72 + 0.5 * g)


def s_dont(t):
    P = C["SP"]
    v = t - C["T"]["dont"]
    f = need("lrblur_n", lambda: cv2.GaussianBlur(night(pic("LR")), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.1, t, 0.5, 3.0))
    X, Y, s = P["momface"]
    return who("M_smile").draw(f, X + 2.0 * math.sin(t * 41), Y, s * (1.04 + 0.04 * v), 0.01 * math.sin(t * 1.8), np.array((0.86, 0.70, 0.62), np.float32),
                               mouth=0.2, rest=0.2, lid=blinkt(t, 1.4), wide=0.8)


def s_relax(t):
    """I said, relax. (the kid, smug) It's just air. (IT in the dark living room: its head tilts, the grin widens, the eyes find us)"""
    P = C["SP"]
    v = t - C["T"]["relax"]
    if t >= C["JUST"] - 0.04:
        u = t - C["JUST"]
        c = P["keepcam"]
        M = cam(c[0], c[1] - 0.03, c[2] + 0.22 + 0.06 * u, t, 0.3, 4.0)
        f = warp(need("lrn", lambda: night(pic("LR"))), M)
        f = decor(f, M, t, NIGHTG)
        f, o = stand(f, M, t, "c_hook", grade=NIGHTG, look_at=ease(u / 0.5), eyes=1.0, head_ang=0.14 * ease(u / 0.8), grin=1.0 + 0.5 * ease(u / 0.6))
        return f
    f = need("lrblur_n", lambda: cv2.GaussianBlur(night(pic("LR")), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.2, t, 0.4, 2.0))
    k_ = P["kidface"]
    return kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t, grade=(0.92, 0.84, 0.82), wide=0.2)


def s_in(t):
    """then it breathed in: its grin opens into a round hole, the party balloons lean in, confetti and breath stream into it"""
    P = C["SP"]
    v = t - C["T"]["in"]
    c = P["incam"]
    k = ease((t - C["INHALE"]) / 0.5)
    M = cam(c[0], c[1] - 0.02 * k, c[2] + 0.10 * v + 0.45 * k, t, 0.3 + 0.6 * k, 7.0)
    f = warp(need("lrn", lambda: night(pic("LR"))), M)
    o = {}
    g = thing()
    Ht = C["SP"]["c_hook"]
    f, o = stand(f, M, t, "c_hook", grade=NIGHTG, out=o, look_at=1.0, eyes=1.0, mouth=0.9 * k, swell=0.12 * k, wide=0.6 * k,
                 armL=None, armR=None)
    mx, my = o["mouth"]
    if k > 0:
        f = mist(f, W * 0.5, H * 1.05, mx, my, t, k, 30, 3)

        def conf(cc):
            r = np.random.default_rng(5)
            for j in range(40):
                ph = (t * 1.3 + r.uniform(0, 1)) % 1.0
                sx_, sy_ = r.uniform(-200, W + 200), r.uniform(H * 0.3, H + 200)
                x, y = sx_ + (mx - sx_) * ease(ph), sy_ + (my - sy_) * ease(ph)
                cc.save(), cc.translate(x, y), cc.rotate(t * 8 + j)
                cc.rectangle(-9, -5, 18, 10)
                col = ((0.95, 0.78, 0.25), (0.85, 0.85, 0.9), (0.9, 0.3, 0.3))[j % 3]
                cc.set_source_rgba(*col, k * (1 - ph * 0.5)), cc.fill(), cc.restore()
        f = over(f, layer(conf))
    sx, sy = shake(t, 6 * k)
    return warp(f, matrix(0.5, 0.5, 1.0, 0, sx, sy)) if k > 0 else f


def s_attack(t):
    """fast huss x6: three flashes of its head face-on, the hole wide open, breath pouring in from the camera, closer each time"""
    H_ = C["HUSS"]
    if t >= C["BLACK"]:
        return np.zeros((H, W, 3), np.float32) + 4.0
    i = 0 if t < H_[2] - 0.01 else 1 if t < H_[4] - 0.01 else 2
    v = t - H_[2 * i]
    bri = 0.40 + 0.85 * math.exp(-max(0, v) / 0.25)
    f = need("lrndk", lambda: cv2.GaussianBlur(warp(night(pic("LR")), matrix(0.5, 0.40, 1.6)), (0, 0), 10) * 0.6).copy()
    sx, sy = shake(t, 12)
    g = thing()
    hs = (1.25, 1.75, 2.45)[i] * (1 + 0.18 * v)
    L = np.zeros((H, W, 4), np.float32)
    J = g.J["head"]
    Mh = affine(hs, hs, 0.05 * math.sin(t * 20), *g.src("head", J["c"]), 540 + sx, 860 + sy)
    paste4_(L, g._g("head", None), Mh)
    g.face(L, Mh, hs, 1.0, (0.0, 0.0), 1.0, (0.7, 1.0, 1.25)[i] + 0.08 * math.sin(t * 40), 1.0, t, None, 0.8)
    f = comp(f, L)
    mx, my = Mh @ np.float32([*g.src("head", J["mouth"]), 1])
    f = mist(f, W * 0.5, H * 1.1, mx, my, t * 2.5, 1.0, 36, 9 + i)
    f = sat(f, 1.1, 0.95)
    return np.clip(f * bri, 0, 255) + 50 * math.exp(-max(0, v) / 0.05)


def paste4_(L, q, M):
    from sweep import paste4
    paste4(L, q, M)


def s_want(t):
    """it didn't want a balloon: at night its long balloon fingers hold the kid's gold ME balloon by the string... and pop it"""
    P = C["SP"]
    v = t - C["T"]["want"]
    c = P["wantcam"]
    M = cam(c[0], c[1], c[2] + 0.05 * v, t, 0.4, 2.5)
    f = warp(need("lrnsoft", lambda: cv2.GaussianBlur(night(pic("LR")), (0, 0), 7)), M)
    g = thing()
    popped = t >= C["POPB"]
    L = np.zeros((H, W, 4), np.float32)
    bx, by, br = P["wantballoon"]
    x, y = bx * W, by * H
    if not popped:
        sq = 0.08 * ease((t - C["POPB"] + 0.35) / 0.35)
        g.party(L, x, y, br * (1 - sq), "gold", "ME", t, string=(x + 30, H + 50), G=np.array(NIGHTG, np.float32) * 1.25, tilt=0.1 * math.sin(t))
    # its hand closing on it from the right
    hk = ease(v / 0.6)
    s_ = 1.3
    g.sprite(L, "hand", g.J["hand"]["wrist"], x + br + 420 - 90 * hk, y + 10 * math.sin(t * 3), s_, s_, 1.57 + 0.1 * math.sin(t * 2), np.array(NIGHTG, np.float32) * 1.3)
    f = comp(f, L)
    if popped:
        u = t - C["POPB"]

        def shreds(cc):
            r = np.random.default_rng(8)
            for j in range(16):
                a = r.uniform(0, 2 * math.pi)
                d = (60 + 600 * min(1, u / 0.5) ** 0.5) * r.uniform(0.5, 1.0)
                px, py = x + math.cos(a) * d, y + math.sin(a) * d + 400 * u * u
                cc.save(), cc.translate(px, py), cc.rotate(a + u * 6)
                cc.move_to(-16, -6), cc.curve_to(-4, -14, 6, 10, 18, 2), cc.line_to(12, 10), cc.curve_to(2, 16, -8, 4, -16, 6), cc.close_path()
                cc.set_source_rgba(0.62, 0.50, 0.22, max(0, 1 - u / 1.2)), cc.fill(), cc.restore()
        f = over(f, layer(shreds))
        f = f + 160 * math.exp(-u / 0.06)
    return f


def s_rest(t):
    """it wanted the rest of my breath: the kid, grey, his breath pulled out of his mouth in a white stream"""
    P = C["SP"]
    v = t - C["T"]["rest"]
    f = need("lrnblur", lambda: cv2.GaussianBlur(night(pic("LR")), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.2, t, 0.5, 2.0))
    k_ = P["kidface"]
    f = kid(f, k_[0], k_[1], k_[2] * (1.05 + 0.05 * v), t, grade=(0.70, 0.68, 0.72), wide=0.9)
    mx, my = P["kidmouth"]
    k = ease((t - C["REST"]) / 0.4)
    f = mist(f, mx, my, W + 300, my - 500, t, 0.6 + 0.8 * k, 26, 4)
    return mist(f, mx, my, W + 200, my - 300, t * 1.3 + 0.4, 0.4 + 0.6 * k, 18, 6)


def s_again(t):
    """now there's four of us again: morning, the family in a row... and IT where the kid stood, bent down, 1 2 3 4"""
    P = C["SP"]
    v = t - C["T"]["again"]
    c = P["mecam"]
    M = cam(c[0], c[1], c[2] + 0.04 * v, t, 0.4, 9.0)
    f = warp(pic("LRD"), M)
    f = decor(f, M, t)
    o = {}
    gx, gy, ht = P["c_me"]
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    g = thing()
    s = h / g.Htot
    sh_x = x
    f, o = stand(f, M, t, "c_me", out=o, look_at=1.0, eyes=1.0, lean=-0.10, head_ang=-0.18,
                 armL=(x - 120 * s, y - g.Lg * s - 140 * s, x - 260 * s, y - g.Lg * s + 40 * s, 0.0))
    op = {}
    f = people(f, M, "fam3", t=t, out=op)
    C["_fam3"] = [op[n] for n in P["fam3"]] + [o["top"]]
    C["_itpos"] = o
    return morning(f)


def s_string(t):
    """and I'm the one on the string: closer: its fingers hold a string; on it floats a red balloon with the kid's face printed on it"""
    P = C["SP"]
    v = t - C["T"]["string"]
    c = P["strcam"]
    M = cam(c[0], c[1], c[2] + 0.05 * v + punch(t, C["STR"], 0.05), t, 0.4, 3.0)
    f = warp(pic("LRD"), M)
    f = decor(f, M, t)
    g = thing()
    o = {}
    gx, gy, ht = P["c_me"]
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    s = h / g.Htot
    hand = (x - 300 * s, y - g.Lg * s - 40 * s)
    f, o = stand(f, M, t, "c_me", out=o, look_at=1.0, eyes=1.0, lean=-0.10, head_ang=-0.18,
                 armL=(x - 160 * s, y - g.Lg * s - 260 * s, hand[0], hand[1], 0.3))
    L = np.zeros((H, W, 4), np.float32)
    bx, by = hand[0] - 120 * s + 10 * math.sin(t * 1.4), hand[1] - 760 * s + 8 * math.sin(t * 1.9)
    r = 210 * s
    kf = g.kidface
    g.party(L, bx, by, r, "red", None, t, string=(hand[0], hand[1] - 40 * s), face=kf, tilt=0.08 * math.sin(t * 1.2))
    f = comp(f, L)
    C["_kb"] = (bx, by, r)
    return morning(f)


def s_mom2(t):
    """happy New Year, sweetie! - Mom, morning, confetti"""
    P = C["SP"]
    v = t - C["T"]["M"]
    f = need("lrdsoft", lambda: morning(warp(soft("LRD", 10), matrix(0.5, 0.6, 1.4)))).copy()
    X, Y, s = P["momface"]
    m = float(C["mmouth"][min(len(C["mmouth"]) - 1, int(t * FPS_))])
    f = who("M_smile").draw(f, X, Y, s * (1.10 + 0.05 * v), 0.012 * math.sin(t * 1.8), np.array(DAY, np.float32), mouth=max(0.25, m * 1.1), rest=0.25, lid=0.0,
                            wide=0.3)

    def conf(cc):
        r = np.random.default_rng(11)
        for j in range(60):
            x = r.uniform(0, W) + 40 * math.sin(t * 2 + j)
            y = (r.uniform(-H, 0) + (t - C["T"]["M"]) * r.uniform(500, 900)) % (H + 100) - 50
            cc.save(), cc.translate(x, y), cc.rotate(t * 5 + j)
            cc.rectangle(-10, -5, 20, 10)
            col = ((0.98, 0.80, 0.25), (0.15, 0.13, 0.16), (0.95, 0.95, 0.97))[j % 3]
            cc.set_source_rgba(*col, 0.95), cc.fill(), cc.restore()
    return over(f, layer(conf))


def s_end(t):
    P = C["SP"]
    v = t - C["T"]["END"]
    c = P["endcam"]
    M = cam(c[0], c[1], c[2] + 0.02 * v, t, 0.3, 1.0)
    f = warp(pic("LR"), M)
    f = decor(f, M, t)
    g = thing()
    o = {}
    gx, gy, ht = P["c_hook"]
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    s = h / g.Htot
    hand = (x + 330 * s, y - g.Lg * s - 60 * s)
    f, o = stand(f, M, t, "c_hook", out=o, look_at=1.0, eyes=1.0, armR=(x + 200 * s, y - g.Lg * s - 260 * s, hand[0], hand[1], -0.3))
    L = np.zeros((H, W, 4), np.float32)
    bx, by = hand[0] + 30 * s + 10 * math.sin(t * 1.4), hand[1] - 640 * s
    g.party(L, bx, by, 190 * s, "red", None, t, string=(hand[0], hand[1] - 40 * s), face=g.kidface)
    f = comp(f, L)
    return warm(f) * 0.62


def shot(t):
    T = C["T"]
    if t >= T["END"] - 0.06:
        return s_end(t)
    for k, fn in (("M", s_mom2), ("string", s_string), ("again", s_again), ("rest", s_rest), ("want", s_want), ("HUSS", s_attack), ("in", s_in),
                  ("relax", s_relax), ("dont", s_dont), ("every", s_every), ("door", s_door), ("like", s_like), ("H1", s_snore), ("breath", s_breath),
                  ("two", s_two), ("five", s_five), ("blew", s_blew), ("pump", s_pump), ("names", s_names), ("four", s_four), ("stakes", s_stakes)):
        if t >= T[k] - 0.06:
            return fn(t)
    return s_hook(t)


# ---------------- words on screen ----------------
HOT = {"never", "balloon", "mouth", "breath", "keeps", "four", "names", "pump", "broke", "myself", "five", "me", "breathing", "taller", "door", "every",
       "see", "air", "breathed", "want", "rest", "again", "string", "M"}
REDK = {"stakes", "two", "breath", "like", "door", "every", "in", "rest", "string", "M"}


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
    G2 = []
    for g in G:
        if G2 and len(g) == 1 and g[0][2][-1] in "?.!" and len(g[0][2]) <= 3 and len(G2[-1]) <= 3 and G2[-1][-1][3] == g[0][3] and G2[-1][-1][2][-1] not in ",.?!":
            G2[-1] = G2[-1] + g
        else:
            G2.append(g)
    G = G2
    for gi, g in enumerate(G):
        of = lambda q: 0.06 if q[0][0] - T[q[0][3]] < 0.12 else 0.03
        nxt = G[gi + 1][0][0] - of(G[gi + 1]) if gi + 1 < len(G) else 1e9
        if g[0][0] - of(g) <= t < min(nxt, g[-1][1] + 0.45):
            txt = " ".join(w for _, _, w, _ in g).upper()
            k = g[0][3]
            if k in ("M", "V"):
                txt = "“" + txt + "”"
            h = any(w.lower().strip(".,?!…'s") in HOT for _, _, w, _ in g)
            text(c, txt, W / 2, C["SP"]["capy"].get(k, 1700), 104 if len(txt) < 15 else 86, (RED if k in REDK else YEL) if h or k in ("M", "V") else WHT,
                 scale=0.8 + 0.2 * min(1, (t - g[0][0] + of(g)) / 0.08))
            break


def popt(ctx, txt, x, y, size, col, t, t0, rot=0.0, d=0.07):
    a = t - t0
    if a < 0:
        return
    text(ctx, txt, x, y, size, col, scale=0.5 + 0.65 * min(1, a / d) - 0.15 * min(1, max(0, a - d) / 0.1), rot=rot)


def arrow(c, x0, y0, x1, y1, col=RED, w=14):
    a = math.atan2(y1 - y0, x1 - x0)
    for lw, cc in ((w + 12, (0, 0, 0)), (w, col)):
        c.set_source_rgb(*cc), c.set_line_width(lw), c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(x0, y0), c.line_to(x1, y1), c.stroke()
        c.move_to(x1 - 46 * math.cos(a - 0.6), y1 - 46 * math.sin(a - 0.6)), c.line_to(x1, y1), c.line_to(x1 - 46 * math.cos(a + 0.6), y1 - 46 * math.sin(a + 0.6)), c.stroke()


def words(c, t):
    T = C["T"]
    P = C["SP"]
    nocap = False
    if t < T["stakes"] - 0.06:
        text(c, "IN THIS TOWN #18", W / 2, 150, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, max(0, (T["stakes"] - 0.06 - t) / 0.15)))
    if T["four"] - 0.06 <= t < T["names"] - 0.06 and "_fam" in C:
        for j, (x, y) in enumerate(C["_fam"]):
            popt(c, str(j + 1), x, max(240, y), 150, WHT, t, C["FOURS"][j], (-0.1, 0.08, -0.05, 0.1)[j])
    if T["pump"] - 0.06 <= t < T["blew"] - 0.06 and t >= C["BROKE"]:
        popt(c, "BROKE!", W / 2, 360, 150, RED, t, C["BROKE"], -0.06)
    if T["blew"] - 0.06 <= t < T["five"] - 0.06:
        for k, ht in enumerate(C["PUFFS"]):
            a = t - ht
            if 0 <= a < 0.5:
                text(c, "FFFF", (300, 780, 330)[k], (520, 470, 380)[k], 110, WHT, scale=0.6 + 0.5 * min(1, a / 0.06), alpha=min(1, (0.5 - a) / 0.2), rot=(-0.12, 0.1, -0.05)[k])
    if T["five"] - 0.06 <= t < T["two"] - 0.06 and C.get("_five"):
        for j in range(5):
            if j in C["_five"]:
                x, y, r = C["_five"][j]
                popt(c, str(j + 1), x, y - r * 1.55, 120, RED if j == 4 else WHT, t, C["FIVEP"][j], (-0.1, 0.08, -0.05, 0.1, -0.08)[j])
        if t >= C["FIVE"] and 4 in C["_five"]:
            x, y, r = C["_five"][4]
            ring_(c, x, y, r * 1.35, 1.0, (t - C["FIVE"]) / 0.25)
    if T["two"] - 0.06 <= t < T["breath"] - 0.06 and C.get("_two") and t >= C["TWO"]:
        for j in (3, 4):
            if j in C["_two"]:
                x, y, r = C["_two"][j]
                ring_(c, x, y, r * 1.30, 1.0, (t - C["TWO"] - 0.12 * (j - 3)) / 0.25)
    for k, ht in enumerate(C["B1"]):
        a = t - ht
        if 0 <= a < 0.7 and T["H1"] - 0.06 <= t < T["like"] - 0.06:
            px, py = ((210, 330), (870, 400), (290, 1240))[k]
            text(c, "HUSS", px, py, (130, 150, 185)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    if T["door"] - 0.06 <= t < T["every"] - 0.06 and C.get("_dtop"):
        fx, fy = C["_dtop"]
        if 0 < fy < H:
            c.set_source_rgba(1, 0.2, 0.2, 0.95), c.set_line_width(9), c.set_dash([30, 18])
            c.move_to(fx - 260, fy), c.line_to(fx + 260, fy), c.stroke(), c.set_dash([])
            text(c, "DOOR", fx - 150, fy - 50, 70, RED)
        if t >= C["DOOR"] and C.get("_ttop"):
            x, y = C["_ttop"]
            if 0 < y < H:
                c.set_source_rgba(1, 0.85, 0.1, 0.95), c.set_line_width(9), c.set_dash([30, 18])
                c.move_to(x - 240, y), c.line_to(x + 240, y), c.stroke(), c.set_dash([])
                text(c, "IT", min(W - 90, x + 300), y, 90, YEL)
    POPS = [(-270, -420, 150), (270, 400, 120), (-260, -480, 165), (250, 430, 140), (-250, -740, 170), (200, 760, 210)]
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.6 and T["HUSS"] <= t < C["BLACK"]:
            dx, dy, sz = POPS[k % 6]
            text(c, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15), alpha=1.0 if a < 0.4 else max(0, (0.6 - a) / 0.2))
    if C["BLACK"] <= t < T["want"] - 0.06:
        nocap = True
    if T["want"] - 0.06 <= t < T["rest"] - 0.06 and t >= C["POPB"]:
        popt(c, "POP!", W / 2, 520, 190, YEL, t, C["POPB"], 0.08)
    if T["again"] - 0.06 <= t < T["string"] - 0.06 and C.get("_fam3"):
        for j, (x, y) in enumerate(C["_fam3"]):
            popt(c, str(j + 1), x, max(240, y - (60 if j == 3 else 0)), 150 if j < 3 else 175, RED if j == 3 else WHT, t, C["AGAINP"][j], (-0.1, 0.08, -0.05, 0.1)[j])
    if T["string"] - 0.06 <= t < T["M"] - 0.06 and C.get("_kb") and t >= C["STR1"]:
        x, y, r = C["_kb"]
        ring_(c, x, y, r * 1.3, 1.0, (t - C["STR1"]) / 0.25)
        if t >= C["STR"]:
            popt(c, "ME", min(960, x + r + 160), max(240, y - r - 40), 140, RED, t, C["STR"], 0.05)
            if t >= C["STR"] + 0.08:
                arrow(c, min(960, x + r + 160) - 50, max(240, y - r - 40) + 60, x + r * 0.8, y - r * 0.4, RED)
    if t >= C["EC"] + 0.10:
        P_ = C["EC"]
        popt(c, "DO YOU BLOW UP", W / 2, 215, 108, YEL, t, P_ + 0.12, -0.02)
        popt(c, "BALLOONS BY MOUTH?", W / 2, 345, 100, YEL, t, P_ + 0.22, -0.02)
        popt(c, "YES", 270, 1640, 170, WHT, t, P_ + 0.55, -0.06)
        popt(c, "NO", 810, 1640, 170, RED, t, P_ + 0.70, 0.06)
        if t > P_ + 0.9:
            text(c, "IN THIS TOWN #18", W / 2, 1800, 60, WHT, alpha=min(1, (t - P_ - 0.9) / 0.2))
    elif not (T["HUSS"] <= t < T["want"] - 0.05) and not nocap:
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
