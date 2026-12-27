"""In This Town #19 "Minus One": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~2.5 s.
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
from clockhead import Clock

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
        g = Clock(IMG)
        k = imread(IMG, "K_talk")
        g.set_face(k[250:800, 120:640])
        g.kidface = k[250:800, 120:640]
        return g
    return need("thing", mk)


def bal():
    return need("bal", lambda: Bal(IMG))


def clockt(t):
    """its hands: 11:55 creeping, the red second hand ticking (backwards after "counts back")"""
    back = t >= C.get("BACK", 1e9)
    s_ = math.floor(t * 2) / 2
    sec = (45 - 2 * s_) % 60 if back else (2 * s_) % 60
    return (55.0 + 0.02 * t, 58.0 - (0.3 * t if back else 0.0)), sec


def fz(f, z=1.0, sx=0.0, sy=0.0):
    """zoom/shake an already-rendered frame about its centre"""
    M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
    M[0, 2] += sx
    M[1, 2] += sy
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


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
    """the creature standing at picture point (gx, gy) (its feet), ht = height in picture heights (feet to the top of its head)"""
    gx, gy, ht = C["SP"][key]
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    g = thing()
    s = h / g.Htot
    o = {} if out is None else out
    k.setdefault("breath", breathe(t))
    hd, sc = clockt(t)
    k.setdefault("hands", hd), k.setdefault("sec", sc)
    hipy = y - g.Lg * s
    sw = 18 * s * math.sin(t * 1.4)
    k.setdefault("armL", (x - 230 * s, hipy - 250 * s, x - 260 * s + sw, hipy + 230 * s))
    k.setdefault("armR", (x + 230 * s, hipy - 250 * s, x + 260 * s - sw, hipy + 230 * s))
    f = shadow(f, x, y, 0.16 * h, 0.018 * h, 0.35)
    f = g.draw(f, x, y, h, grade=grade, out=o, t=t, **k)
    return f, o


DECOR = [(0.06, 0.20, 0.046, "gold"), (0.13, 0.14, 0.040, "black"), (0.03, 0.11, 0.036, "gold"), (0.18, 0.22, 0.034, "gold"),
         (0.94, 0.19, 0.046, "gold"), (0.87, 0.13, 0.040, "black"), (0.97, 0.10, 0.036, "gold"), (0.82, 0.23, 0.034, "gold")]


def decor(f, M, t, grade=None, alpha=1.0, pull=None):
    """party balloons bobbing up near the beams, strings hanging down; pull = (x, y, k): they lean towards a point (it breathes in)"""
    g = bal()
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
    g = bal()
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



# ---------------- the TV (drawn in code) ----------------
def tv(c, x0, y0, w, h, t, mode, num=None, glitch=0.0):
    """a flat TV: black bezel, a dark-blue New Year's broadcast; mode 'live' | 'count' | 'hny'"""
    c.rectangle(x0 - 26, y0 - 26, w + 52, h + 52), c.set_source_rgb(0.04, 0.04, 0.05), c.fill()
    c.rectangle(x0 - 26, y0 - 26, w + 52, h + 52), c.set_source_rgba(0.5, 0.5, 0.55, 0.5), c.set_line_width(3), c.stroke()
    g = cairo.LinearGradient(0, y0, 0, y0 + h)
    g.add_color_stop_rgb(0, 0.05, 0.08, 0.25), g.add_color_stop_rgb(1, 0.10, 0.03, 0.20)
    c.rectangle(x0, y0, w, h), c.set_source(g), c.fill()
    c.save(), c.rectangle(x0, y0, w, h), c.clip()
    r = np.random.default_rng(3)
    for j in range(60):   # city lights at the bottom
        bx, by = x0 + r.uniform(0, w), y0 + h - r.uniform(0, h * 0.25)
        c.rectangle(bx, by, r.uniform(4, 14), r.uniform(4, 14)), c.set_source_rgba(1, 0.85, 0.5, 0.5 + 0.4 * math.sin(t * 3 + j)), c.fill()
    if mode == "hny":
        for j in range(5):   # fireworks
            ph = (t * 0.9 + j * 0.37) % 1.0
            fx, fy = x0 + w * (0.15 + 0.18 * j), y0 + h * (0.22 + 0.12 * (j % 2))
            col = ((1, 0.8, 0.3), (1, 0.35, 0.35), (0.5, 0.8, 1), (1, 1, 1), (0.9, 0.5, 1))[j]
            for k in range(16):
                a = 2 * math.pi * k / 16
                rr = w * 0.13 * ease(ph)
                c.arc(fx + rr * math.cos(a), fy + rr * math.sin(a) + 30 * ph * ph, max(1.5, 7 * (1 - ph)), 0, 2 * math.pi)
                c.set_source_rgba(*col, 1 - ph), c.fill()
    c.restore()
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(h * 0.07)
    c.rectangle(x0, y0 + h * 0.05, w * 0.62, h * 0.11), c.set_source_rgb(0.85, 0.1, 0.1), c.fill()
    c.move_to(x0 + w * 0.03, y0 + h * 0.135), c.set_source_rgb(1, 1, 1), c.show_text("NEW YEAR'S EVE  LIVE")
    if mode == "count" and num is not None:
        c.set_font_size(h * 0.62)
        e = c.text_extents(str(num))
        c.move_to(x0 + w / 2 - e[2] / 2 - e[0], y0 + h * 0.58 - e[3] / 2 - e[1])
        c.text_path(str(num)), c.set_source_rgb(1, 0.95, 0.85), c.fill()
    if mode == "live":
        c.set_font_size(h * 0.18)
        txt = "00:00:0%d" % max(0, int(9 - (t * 2) % 9))
        e = c.text_extents(txt)
        c.move_to(x0 + w / 2 - e[2] / 2 - e[0], y0 + h * 0.55), c.set_source_rgb(1, 0.95, 0.85), c.show_text(txt)
    if mode == "hny":
        for line, yy_, sz in (("HAPPY NEW YEAR", 0.52, 0.13), ("2027", 0.75, 0.22)):
            c.set_font_size(h * sz)
            e = c.text_extents(line)
            c.move_to(x0 + w / 2 - e[2] / 2 - e[0] + glitch * 40 * math.sin(t * 90), y0 + h * yy_)
            c.set_source_rgb(1, 0.85, 0.3), c.show_text(line)
    if glitch > 0:
        for j in range(8):
            yy0 = y0 + h * ((t * 7.3 + j * 0.13) % 1.0)
            c.rectangle(x0, yy0, w, h * 0.03), c.set_source_rgba(0.9, 0.1, 0.1, 0.6 * glitch), c.fill()


def tvroom(t, cam_=(0.5, 0.5, 1.15), dark=0.55):
    f = need("lrtv", lambda: cv2.GaussianBlur(night(pic("LR"), 0.8), (0, 0), 10))
    f = warp(f, cam(*cam_, t, 0.4, 2.0)) * dark
    return f


# ================ the shots ================
def s_hook(t):
    """frame 1: the bright living room (New Year's balloons up), IT stands centred, whole, taller than the trees; the kid in front talking"""
    P = C["SP"]
    cx, cy, z = P["hook"]
    z += 0.04 * ease(t / 3.0)
    K = C["LOUD"]
    u = ease((t - K) / 0.14) if t >= K else 0.0
    if u:
        c2 = P["hook2"]
        z, cx, cy = z + (c2[2] - z) * u + 0.05 * (t - K), cx + (c2[0] - cx) * u, cy + (c2[1] - cy) * u
    M = cam(cx, cy, z, t, 0.6, 0.0)
    f = warp(pic("LR"), M)
    f = decor(f, M, t)
    eyes = 0.1 + 0.9 * ease((t - C["EYE0"]) / 0.15)
    f, o = stand(f, M, t, "c_hook", eyes=eyes, look_at=1.0, lean=0.01 * math.sin(t * 1.3), grade=P["itg"])
    f = sat(f, *P["hookg"])
    if t < K + 0.10:
        k_ = P["kid"]
        f = kid(f, k_[0] - 1000 * ease((t - K + 0.02) / 0.12), k_[1], k_[2], t, wide=0.4)
    return f


def s_stakes(t):
    """something counts back: close on its clock head; on "back" the red second hand and the hands run backwards, its mouth opens a crack"""
    P = C["SP"]
    v = t - C["T"]["stakes"]
    cx, cy, z = P["stakecam"]
    M = cam(cx, cy - 0.004 * v, z + 0.05 * v, t, 0.5, 1.0)
    f = warp(soft("LR", 6), M)
    f = decor(f, M, t, alpha=0.8)
    k = ease((t - C["BACK"]) / 0.3)
    sp = max(0.0, t - C["BACK"])
    hands = (55.0 - 40 * sp, 58.0 - 300 * sp) if k > 0 else (55.0, 58.0)
    f, o = stand(f, M, t, "c_hook", look_at=1.0, eyes=1.0, hands=hands, sec=(45 - 120 * sp) % 60, mouth=0.25 * k, grade=P["itg"])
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


def s_hug(t):
    """at midnight, Mom says we just hug. No countdown. (Mom, warm; a punch-in on "hug"; NO COUNTDOWN crossed out in red)"""
    P = C["SP"]
    v = t - C["T"]["hug"]
    f = need("lrblur", lambda: cv2.GaussianBlur(warm(pic("LR")), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.15, t, 0.4, 2.0))
    X, Y, s = P["momface"]
    m = 0.15 + 0.1 * math.sin(t * 9)
    hugt = C["word"]("hug", 6)
    return who("M_smile").draw(f, X, Y, s * (1.02 + 0.03 * v + punch(t, hugt, 0.06)), 0.012 * math.sin(t * 1.8), np.array(DAY, np.float32), mouth=m, rest=0.25,
                               lid=blinkt(t), wide=0.1)


def s_tv(t):
    """but the TV was on, and I forgot: the dark room lit by the TV (NEW YEAR'S EVE LIVE, the clock running), the kid in front, blue light on him"""
    P = C["SP"]
    v = t - C["T"]["tv"]
    f = tvroom(t)
    L = layer(lambda c: tv(c, 90, 330 - 20 * v, 900, 520, t, "live"))
    f = over(f, L)
    f = f + np.array((60, 30, 10), np.float32) * np.exp(-((yy - 600) / 700) ** 2)[..., None]
    k_ = P["kidface"]
    return kid(f, k_[0], k_[1] + 120, k_[2] * (0.95 + 0.03 * v), t, grade=(1.05, 0.85, 0.78), wide=0.2)


def s_count(t):
    """three. two. one.: the TV close, a huge number on each word; the kid's blue face below it, counting with it"""
    P = C["SP"]
    T = C["T"]
    n = 3 if t < T["two"] - 0.06 else 2 if t < T["one"] - 0.06 else 1
    t0 = (C["N3"], C["N2"], C["N1"])[3 - n]
    f = tvroom(t, (0.5, 0.45, 1.3), 0.45)
    zz = 1.0 + punch(t, t0, 0.10, 0.2) + 0.03 * (3 - n)
    L = layer(lambda c: (c.translate(540, 760), c.scale(zz, zz), c.translate(-540, -760), tv(c, 40, 380, 1000, 760, t, "count", n)))
    f = over(f, L)
    f = f + np.array((70, 35, 12), np.float32) * np.exp(-((yy - 760) / 600) ** 2)[..., None]
    k_ = P["kidface"]
    return kid(f, k_[0] + (-180, 180, 0)[3 - n], k_[1] + 330, k_[2] * 0.62, t, grade=(1.1, 0.85, 0.75), wide=0.3)


def s_hny(t):
    """the TV said, Happy New Year: fireworks on the TV, confetti light, the room dark around it"""
    v = t - C["T"]["hny"]
    f = tvroom(t, (0.5, 0.45, 1.2), 0.5)
    k = ease((t - C["HNY"]) / 0.15)
    L = layer(lambda c: tv(c, 60, 420, 960, 640, t, "hny" if k > 0 else "count", 0))
    f = over(f, L)
    fl = 0.5 + 0.5 * math.sin(t * 13)
    f = f + np.array((40, 60, 90), np.float32) * fl * k * np.exp(-((yy - 740) / 800) ** 2)[..., None]
    sx, sy = shake(t, 4 * k)
    return fz(f, 1.0 + 0.03 * v, sx, sy)


def s_behind(t):
    """something behind me said...: the kid's face lit blue by the TV; behind him in the dark, the clock head glows, its eyes open"""
    P = C["SP"]
    v = t - C["T"]["behind"]
    c_ = P["behindcam"]
    M = cam(c_[0], c_[1], c_[2] + 0.04 * v, t, 0.3, 5.0)
    f = warp(need("lrn", lambda: night(pic("LR"))), M) * 0.75
    k = ease((t - C["BEHIND"]) / 0.4)
    f, o = stand(f, M, t, "c_behind", grade=(0.75, 0.68, 0.70), look_at=1.0, eyes=0.2 + 0.8 * k, glow=0.3 + 0.7 * k, red=0.5 * k)
    f = cv2.GaussianBlur(f, (0, 0), 3)
    k_ = P["kidface"]
    return kid(f, k_[0] - 200, k_[1] + 260, k_[2] * (0.80 + 0.03 * v), t, grade=(1.05, 0.82, 0.72), wide=0.5 + 0.4 * k, talk=True)


def headcam(t, key, z, seed=1.0, dark="lrn", grade=None, **k):
    """close on its head in the dark living room"""
    P = C["SP"]
    cx, cy = P["headxy"]
    M = cam(cx, cy, z, t, 0.4, seed)
    f = warp(need(dark, lambda: night(pic("LR"))), M)
    f, o = stand(f, M, t, key, grade=grade if grade is not None else NIGHTG, look_at=1.0, out={}, **k)
    return f, o


def s_minus(t):
    """minus one.: close on the clock in the dark: the minute hand clicks back one; a red -1 glows on the dial; its mouth moves"""
    v = t - C["MINUS"]
    m = 0.35 + 0.35 * abs(math.sin(v * 7)) if v < C["END"]["V"] - C["MINUS"] else 0.15
    back = 1.0 if v > 0.35 else 0.0
    f, o = headcam(t, "c_hook", 2.0 + 0.10 * v, 2.0, glow=0.5, eyes=1.0, mouth=m, red=0.6, hands=(0.0, 60.0 - back), sec=(60 - 6 * v) % 60,
                   num="-1" if v > 0.35 else None, num_a=min(1.0, (v - 0.35) / 0.1))
    sx, sy = shake(t, 5 * math.exp(-v / 0.2))
    return fz(f, 1.0, sx, sy)


def s_snore(t):
    """slow huss x3 in the dark: its dial breathes on every huss, the hands tick backwards; the eyes open on the third"""
    B = C["B1"]
    v = t - C["T"]["H1"]
    bl = pulse(t, B, 0.12, 0.10, 0.40)
    k = ease((t - C["EYES1"]) / 0.25)
    nb = sum(1 for b in B if t >= b)
    f, o = headcam(t, "c_hook", 1.75 + 0.04 * v + 0.05 * bl, 3.0, dark="lrndim", eyes=0.05 + 0.95 * k, head_k=1.0 + 0.04 * bl, hands=(0.0, 59.0 - nb),
                   sec=(60 - 5 * nb) % 60, glow=0.3 * bl, num="-1", num_a=0.35 + 0.5 * bl)
    return f * (0.75 + 0.25 * bl)


def s_arms(t):
    """then we all hugged. I counted the arms. There were ten.: the family in a tight hug at midnight; IT stands behind them, far taller;
    on "ten" its long black arms close round all four, white gloves meeting in front"""
    P = C["SP"]
    v = t - C["T"]["arms"]
    c_ = P["hugcam"]
    M = cam(c_[0], c_[1], c_[2] + 0.03 * v + punch(t, C["TEN"], 0.05), t, 0.4, 6.0)
    f = warp(need("lrdn", lambda: night(pic("LRD"), 0.55)), M)
    f = decor(f, M, t, (0.85, 0.80, 0.85))
    gx, gy, ht = P["c_hug"]
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    g = thing()
    s = h / g.Htot
    hipy = y - g.Lg * s
    k = ease((t - C["TEN"] + 0.25) / 0.35)
    look = ease((t - C["TEN"]) / 0.3)
    o = {}
    f, o = stand(f, M, t, "c_hug", grade=(0.80, 0.74, 0.76), out=o, look_at=look, eyes=0.2 + 0.8 * look, armL=None, armR=None)
    op = {}
    f = people(f, M, "hug4", grade=(0.95, 0.88, 0.85), t=t, out=op)
    C["_hug"] = [op[n] for n in P["hug4"]]
    if k > 0:   # its arms over them
        hx_ = [p[0] for p in C["_hug"]]
        hy_ = [p[1] for p in C["_hug"]]
        cxh, cyh = sum(hx_) / 4, sum(hy_) / 4 + 330
        sp_ = (max(hx_) - min(hx_)) / 2 + 150
        aL = (cxh - sp_ - 140 - 120 * (1 - k), cyh - 40 - 300 * (1 - k), cxh - 50 - (sp_ + 200) * (1 - k), cyh)
        aR = (cxh + sp_ + 140 + 120 * (1 - k), cyh - 40 - 300 * (1 - k), cxh + 50 + (sp_ + 200) * (1 - k), cyh)
        f = g.draw(f, x, y, h, grade=(0.80, 0.74, 0.76), t=t, armL=aL, armR=aR, arms_only=True)
        C["_gloves"] = ((aL[2], aL[3]), (aR[2], aR[3]))
    else:
        C["_gloves"] = None
    return f


def s_door(t):
    """it was taller than the door: the hallway at night, it stands by the door, tilt up from the DOOR line to its head"""
    P = C["SP"]
    v = t - C["T"]["door"]
    k = ease(v / 1.0)
    cx, cy, z = P["doorcam"]
    M = cam(cx, cy - P["tilt"] * k, z, t, 0.4, 5.0)
    f = warp(need("halln", lambda: night(pic("HALL"))), M)
    o = {}
    f, o = stand(f, M, t, "c_door", grade=NIGHTG, out=o, look_at=1.0, lean=-0.02, eyes=1.0, glow=0.3)
    dx, dy, _ = at(M, *P["doortop"])
    C["_dtop"] = (dx, dy)
    C["_ttop"] = o.get("top")
    return f


def s_clock(t):
    """its face was a clock, counting down: close on its head in the hallway, a torch on it, the hands spinning backwards"""
    P = C["SP"]
    v = t - C["T"]["clock"]
    cx, cy, z = P["clockcam"]
    M = cam(cx, cy, z + 0.06 * v, t, 0.3, 6.0)
    f = warp(need("halln", lambda: night(pic("HALL"))), M)
    sp = max(0.0, t - C["CLK"])
    o = {}
    f, o = stand(f, M, t, "c_door", grade=(0.85, 0.80, 0.80), out=o, look_at=1.0, eyes=1.0, lean=-0.02, hands=(50 - 10 * sp, 50 - 140 * sp),
                 sec=(30 - 3 * math.floor(v * 3)) % 60, glow=0.2)
    x, y, r = o["head"]
    g = np.exp(-(((xx - x) / 420) ** 2 + ((yy - y) / 420) ** 2))[..., None]
    return f * (0.6 + 0.6 * g)


def s_dont(t):
    P = C["SP"]
    v = t - C["T"]["dont"]
    f = need("lrblur_n", lambda: cv2.GaussianBlur(night(pic("LR")), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.1, t, 0.5, 3.0))
    X, Y, s = P["momface"]
    return who("M_smile").draw(f, X + 2.0 * math.sin(t * 41), Y, s * (1.04 + 0.04 * v), 0.01 * math.sin(t * 1.8), np.array((0.86, 0.70, 0.62), np.float32),
                               mouth=0.2, rest=0.2, lid=blinkt(t, 1.4), wide=0.8)


def s_relax(t):
    """I said, relax. (the kid, smug) It's just a clock. (IT in the dark living room: its head tilts, the eyes find us)"""
    P = C["SP"]
    v = t - C["T"]["relax"]
    if t >= C["JUST"] - 0.04:
        u = t - C["JUST"]
        c = P["keepcam"]
        M = cam(c[0], c[1] - 0.03, c[2] + 0.22 + 0.06 * u, t, 0.3, 4.0)
        f = warp(need("lrn", lambda: night(pic("LR"))), M)
        f = decor(f, M, t, NIGHTG)
        f, o = stand(f, M, t, "c_hook", grade=NIGHTG, look_at=ease(u / 0.5), eyes=1.0, head_ang=0.16 * ease(u / 0.8), glow=0.25)
        return f
    f = need("lrblur_n", lambda: cv2.GaussianBlur(night(pic("LR")), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.2, t, 0.4, 2.0))
    k_ = P["kidface"]
    return kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t, grade=(0.92, 0.84, 0.82), wide=0.2)


def s_look(t):
    """then it looked at me, and started at ten.: its head snaps to the camera, closer; on "ten" a red 10 lights on its dial, the mouth opens"""
    v = t - C["T"]["look"]
    lk = ease((t - C["LOOK"]) / 0.12)
    k10 = ease((t - C["TENL"]) / 0.12)
    f, o = headcam(t, "c_hook", 1.6 + 0.12 * v + 0.35 * lk, 7.0, eyes=1.0, head_ang=0.16 * (1 - lk), glow=0.2 + 0.4 * k10, red=k10, mouth=0.4 * k10,
                   hands=(50.0, 0.0), sec=0.0, num="10" if k10 > 0 else None, num_a=k10)
    sx, sy = shake(t, 7 * k10)
    return fz(f, 1.0, sx, sy)


def paste4_(L, q, M):
    from sweep import paste4
    paste4(L, q, M)


def s_attack(t):
    """fast huss x6: its clock head face-on, closer on every huss, counting 6 5 4 3 2 1 in red; the mouth wide; black"""
    H_ = C["HUSS"]
    if t >= C["BLACK"]:
        return np.zeros((H, W, 3), np.float32) + 4.0
    i = max(j for j in range(6) if t >= H_[j] - 0.01) if t >= H_[0] - 0.01 else 0
    v = t - H_[i]
    bri = 0.45 + 0.8 * math.exp(-max(0, v) / 0.25)
    f = need("lrndk", lambda: cv2.GaussianBlur(warp(night(pic("LR")), matrix(0.5, 0.40, 1.6)), (0, 0), 10) * 0.6).copy()
    sx, sy = shake(t, 12)
    g = thing()
    R = (300, 340, 390, 450, 520, 610)[i] * (1 + 0.10 * v)
    L = np.zeros((H, W, 4), np.float32)
    g.dial(L, 540 + sx, 880 + sy, R, (0.0, 0.0), (60 - 10 * i) % 60, 1.0, (0, 0), 1.0, 0.5 + 0.12 * i, t, None, True, 0.06 * math.sin(t * 20), str(6 - i), 1.0,
           0.0, 0.5, 0.8)
    f = comp(f, L)
    return np.clip(f * bri, 0, 255) + 50 * math.exp(-max(0, v) / 0.05)


def s_newyear(t):
    """it wasn't counting to the new year: the TV in the dark, HAPPY NEW YEAR 2027; on "new year" it glitches red"""
    v = t - C["T"]["newyear"]
    f = tvroom(t, (0.5, 0.45, 1.2), 0.4)
    gl = ease((t - C["NEWY"]) / 0.1)
    L = layer(lambda c: tv(c, 60, 470, 960, 640, t, "hny", None, gl))
    f = over(f, L)
    return fz(f, 1.02 + 0.04 * v)


def s_me(t):
    """it was counting to me: close on its dial in the dark, both hands straight up, a red 0; on "me" the kid's face fades in behind the glass"""
    v = t - C["T"]["me"]
    k = ease((t - C["MEW"] + 0.1) / 0.35)
    f, o = headcam(t, "c_hook", 2.3 + 0.10 * v, 8.0, eyes=1.0 - k, brows=1.0, face=k, hands=(0.0, 0.0), sec=0.0, num="0", num_a=1.0 - 0.5 * k, glow=0.3)
    return f


def s_again(t):
    """now there's four of us again: morning, the family in a row... and IT where the kid stood, its head tilted down, 1 2 3 4"""
    P = C["SP"]
    v = t - C["T"]["again"]
    c = P["mecam"]
    M = cam(c[0], c[1], c[2] + 0.04 * v, t, 0.4, 9.0)
    f = warp(pic("LRD"), M)
    f = decor(f, M, t)
    o = {}
    f, o = stand(f, M, t, "c_me", out=o, look_at=1.0, eyes=1.0, lean=-0.06, head_ang=-0.18, hands=(0.0, 59.0), sec=0.0, face=0.0)
    op = {}
    f = people(f, M, "fam3", t=t, out=op)
    C["_fam3"] = [op[n] for n in P["fam3"]] + [o["top"]]
    return morning(f)


def s_minusme(t):
    """I'm the minus one.: closer on its head in the morning: the kid's face trapped behind the glass, the hands at one minute to twelve; -1 in red"""
    P = C["SP"]
    v = t - C["T"]["minus"]
    c = P["minuscam"]
    M = cam(c[0], c[1], c[2] + 0.05 * v + punch(t, C["MIN1"], 0.05), t, 0.4, 3.0)
    f = warp(pic("LRD"), M)
    f = decor(f, M, t)
    k = ease((t - C["MIN1"]) / 0.15)
    o = {}
    f, o = stand(f, M, t, "c_me", out=o, look_at=1.0, eyes=0.0, brows=0.0, lean=-0.06, head_ang=-0.18, hands=(0.0, 59.0), sec=(60 - 2 * v) % 60, face=1.0,
                 num="-1" if k > 0 else None, num_a=k)
    C["_minus"] = o["head"]
    return morning(f)


def s_mom2(t):
    """Okay! Who wants to count? - Mom, morning, confetti"""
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
    f, o = stand(f, M, t, "c_end", look_at=1.0, eyes=1.0, grade=P["itg"], face=0.6, num="-1", num_a=0.8, hands=(0.0, 59.0))
    return warm(f) * 0.62


def shot(t):
    T = C["T"]
    if t >= T["END"] - 0.06:
        return s_end(t)
    for k, fn in (("M", s_mom2), ("minus", s_minusme), ("again", s_again), ("me", s_me), ("newyear", s_newyear), ("HUSS", s_attack), ("look", s_look),
                  ("relax", s_relax), ("dont", s_dont), ("clock", s_clock), ("door", s_door), ("arms", s_arms), ("H1", s_snore), ("V", s_minus),
                  ("behind", s_behind), ("hny", s_hny), ("three", s_count), ("tv", s_tv), ("hug", s_hug), ("four", s_four), ("stakes", s_stakes)):
        if t >= T[k] - 0.06:
            return fn(t)
    return s_hook(t)


# ---------------- words on screen ----------------
HOT = {"never", "count", "loud", "loud.", "counts", "back", "four", "hug", "countdown", "tv", "forgot", "three", "two", "one", "happy", "behind", "minus",
       "arms", "ten", "taller", "door", "clock", "see", "looked", "counting", "me", "again"}
REDK = {"stakes", "behind", "V", "ten", "door", "clock", "look", "me", "minus", "M", "three", "two", "one"}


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
    nocap = False
    if t < T["stakes"] - 0.06:
        text(c, "IN THIS TOWN #19", W / 2, 150, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, max(0, (T["stakes"] - 0.06 - t) / 0.15)))
    if T["four"] - 0.06 <= t < T["hug"] - 0.06 and "_fam" in C:
        for j, (x, y) in enumerate(C["_fam"]):
            popt(c, str(j + 1), x, max(240, y), 150, WHT, t, C["FOURS"][j], (-0.1, 0.08, -0.05, 0.1)[j])
    if T["hug"] - 0.06 <= t < T["tv"] - 0.06 and t >= C["NOCD"]:
        popt(c, "NO COUNTDOWN", W / 2, 400, 110, WHT, t, C["NOCD"], -0.04)
        k = min(1, (t - C["NOCD"] - 0.25) / 0.15)
        if k > 0:
            for lw, cc in ((34, (0, 0, 0)), (20, RED)):
                c.set_source_rgb(*cc), c.set_line_width(lw), c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.move_to(150, 470), c.line_to(150 + 780 * k, 470 - 140 * k), c.stroke()
    if T["V"] - 0.06 <= t < T["H1"] - 0.06:
        nocap = False
    for k, ht in enumerate(C["B1"]):
        a = t - ht
        if 0 <= a < 0.7 and T["H1"] - 0.06 <= t < T["arms"] - 0.06:
            px, py = ((210, 330), (870, 400), (290, 1240))[k]
            text(c, "HUSS", px, py, (130, 150, 185)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    if T["arms"] - 0.06 <= t < T["door"] - 0.06 and C.get("_hug"):
        hs = C["_hug"]
        for j in range(4):
            x, y = hs[j]
            popt(c, str(2 * (j + 1)), x, max(260, y), 120, WHT, t, C["ARMP"][j], (-0.1, 0.08, -0.05, 0.1)[j])
        if t >= C["TEN"] and C.get("_gloves"):
            (x0, y0), (x1, y1) = C["_gloves"]
            ring_(c, (x0 + x1) / 2, (y0 + y1) / 2, 170, 1.0, (t - C["TEN"]) / 0.25)
            popt(c, "10", W / 2, 300, 230, RED, t, C["TEN"], 0.06)
    if T["door"] - 0.06 <= t < T["clock"] - 0.06 and C.get("_dtop"):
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
    if C["BLACK"] <= t < T["newyear"] - 0.06:
        nocap = True
    if T["again"] - 0.06 <= t < T["minus"] - 0.06 and C.get("_fam3"):
        for j, (x, y) in enumerate(C["_fam3"]):
            popt(c, str(j + 1), x, max(240, y - (60 if j == 3 else 0)), 150 if j < 3 else 175, RED if j == 3 else WHT, t, C["AGAINP"][j], (-0.1, 0.08, -0.05, 0.1)[j])
    if T["minus"] - 0.06 <= t < T["M"] - 0.06 and C.get("_minus") and t >= C["MIN1"] + 0.1:
        x, y, r = C["_minus"]
        tx_ = 220 if x > W / 2 else W - 220
        popt(c, "ME", tx_, max(260, y - r * 1.2), 150, RED, t, C["MIN1"] + 0.1, 0.05)
        if t >= C["MIN1"] + 0.2:
            arrow(c, tx_ + (60 if tx_ < x else -60), max(260, y - r * 1.2) + 70, x + (-r * 0.7 if tx_ < x else r * 0.7), y - r * 0.2, RED)
    if t >= C["EC"] + 0.10:
        P_ = C["EC"]
        popt(c, "DO YOU COUNT", W / 2, 215, 112, YEL, t, P_ + 0.12, -0.02)
        popt(c, "DOWN OUT LOUD?", W / 2, 345, 108, YEL, t, P_ + 0.22, -0.02)
        popt(c, "YES", 270, 1640, 170, WHT, t, P_ + 0.55, -0.06)
        popt(c, "NO", 810, 1640, 170, RED, t, P_ + 0.70, 0.06)
        if t > P_ + 0.9:
            text(c, "IN THIS TOWN #19", W / 2, 1800, 60, WHT, alpha=min(1, (t - P_ - 0.9) / 0.2))
    elif not (T["HUSS"] <= t < T["newyear"] - 0.05) and not nocap:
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
