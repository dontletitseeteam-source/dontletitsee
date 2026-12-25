"""In This Town #17 "The Thirty-Second": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~2.5 s.
cal.py = THE THIRTY-SECOND (its front page drawn live), the wall calendar is drawn in code (December 2026 starts on a Tuesday: 31 days, then one more
square, the 32nd, in the Friday column), people.py = the kid / Mom / Dad, engine25.py = camera, grain, captions."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from people import Face
from tree import affine, paste, prem
from cal import Cal

C, A = {}, {}
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get("IMGDIR", os.path.join(HERE, "img"))
MSK = os.environ.get("MASKDIR", os.path.join(HERE, "masks"))
FPS_ = 30
DAY = (1.02, 1.02, 1.04)
NIGHTG = (0.66, 0.52, 0.46)   # BGR: blue night


def need(k, fn):
    if k not in A:
        A[k] = fn()
    return A[k]


def pic(n):
    return need("p_" + n, lambda: load(IMG, n))


def soft(n, s=14):
    return need(f"b_{n}{s}", lambda: cv2.GaussianBlur(pic(n), (0, 0), s))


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
        return Cal(IMG, kidface=k[270:760, 140:620])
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
    """the creature standing at picture point (gx, gy) (its feet), ht = height in picture heights"""
    gx, gy, ht = C["SP"][key]
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    g = thing()
    s = h / g.Htot
    o = {} if out is None else out
    hipy = y - g.Lg * s
    k.setdefault("armL", (x - 260 * s, hipy - 520 * s + 10 * s * math.sin(t * 1.4), x - 300 * s, hipy - 60 * s, -0.1))
    k.setdefault("armR", (x + 260 * s, hipy - 520 * s + 10 * s * math.sin(t * 1.2 + 1), x + 300 * s, hipy - 40 * s, 0.1))
    k.setdefault("breath", breathe(t))
    f = shadow(f, x, y, 0.16 * h, 0.018 * h, 0.35)
    f = g.draw(f, x, y, h, grade=grade, out=o, t=t, **k)
    return f, o


# ---------------- the wall calendar (drawn in code) ----------------
def calendar(c, cx, cy, z, t, upto=31, extra=False, xamt=0.0, ring=0.0, ring32=True, pops=None, dark=1.0, bulge=0.0, wob=0.0):
    """December 2026 hanging on a nail. Centre of the sheet at (cx, cy), z = scale (1 = 640 px wide)."""
    c.save()
    c.translate(cx, cy)
    c.rotate(0.012 * math.sin(t * 0.9) + wob)
    c.scale(z * (1 + 0.03 * bulge), z * (1 + 0.05 * bulge))
    Wc, Hc = 640, 900
    d = dark
    # string and nail
    c.set_source_rgba(0.25 * d, 0.2 * d, 0.15 * d, 1), c.set_line_width(4)
    c.move_to(-120, -Hc / 2 + 10), c.line_to(0, -Hc / 2 - 70), c.line_to(120, -Hc / 2 + 10), c.stroke()
    c.arc(0, -Hc / 2 - 72, 9, 0, 2 * math.pi), c.set_source_rgba(0.55 * d, 0.5 * d, 0.42 * d, 1), c.fill()
    # shadow + sheet
    c.rectangle(-Wc / 2 + 14, -Hc / 2 + 18, Wc, Hc), c.set_source_rgba(0, 0, 0, 0.30), c.fill()
    g = cairo.LinearGradient(-Wc / 2, -Hc / 2, Wc / 2, Hc / 2)
    g.add_color_stop_rgba(0, 0.99 * d, 0.97 * d, 0.92 * d, 1), g.add_color_stop_rgba(1, 0.90 * d, 0.86 * d, 0.79 * d, 1)
    c.rectangle(-Wc / 2, -Hc / 2, Wc, Hc), c.set_source(g), c.fill()
    # header: a red band with DECEMBER, a little holly
    c.rectangle(-Wc / 2, -Hc / 2, Wc, 200), c.set_source_rgba(0.72 * d, 0.12 * d, 0.12 * d, 1), c.fill()
    c.select_font_face("DejaVu Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(92)
    e = c.text_extents("DECEMBER")
    c.move_to(-e[4] / 2 - e[0], -Hc / 2 + 125), c.set_source_rgba(1 * d, 0.95 * d, 0.88 * d, 1), c.show_text("DECEMBER")
    c.set_font_size(34)
    e = c.text_extents("2026")
    c.move_to(-e[4] / 2 - e[0], -Hc / 2 + 178), c.show_text("2026")
    for sx_ in (-1, 1):
        for k in range(3):
            c.arc(sx_ * 255 + 16 * (k - 1), -Hc / 2 + 60 + (k % 2) * 12, 11, 0, 2 * math.pi)
            c.set_source_rgba(0.9 * d, 0.1 * d, 0.1 * d, 1) if k == 1 else c.set_source_rgba(0.1 * d, 0.45 * d, 0.15 * d, 1)
            c.fill()
    # weekday row
    cw, ch = (Wc - 40) / 7, 108
    x0, y0 = -Wc / 2 + 20, -Hc / 2 + 220
    c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(26)
    for i, wd in enumerate("SMTWTFS"):
        e = c.text_extents(wd)
        c.move_to(x0 + cw * (i + 0.5) - e[4] / 2 - e[0], y0 + 34), c.set_source_rgba(0.45 * d, 0.40 * d, 0.36 * d, 1), c.show_text(wd)
    y0 += 54
    # grid: Dec 1 2026 is a Tuesday (column 2)
    cells = {}
    for n in range(1, 33):
        k = n + 1
        col, row = k % 7, k // 7
        cells[n] = (x0 + cw * col, y0 + ch * row)
    c.set_line_width(2)
    for n in range(1, 33):
        if n > upto and not (n == 32 and extra):
            continue
        x, y = cells[n]
        a = 1.0
        sc = 1.0
        if pops is not None:
            u = t - pops[n - 1] if n <= len(pops) else t - pops[-1]
            if u < 0:
                continue
            sc = 0.5 + 0.6 * min(1, u / 0.07) - 0.1 * min(1, max(0, u - 0.07) / 0.1)
        c.rectangle(x + 3, y + 3, cw - 6, ch - 6)
        c.set_source_rgba(0.55 * d, 0.50 * d, 0.45 * d, 0.6 * a), c.stroke()
        c.save(), c.translate(x + 12, y + 12), c.scale(sc, sc)
        c.set_font_size(36 if n < 32 else 40)
        red = (n == 25) or n == 32
        c.move_to(0, 32), c.set_source_rgba((0.72 if red else 0.20) * d, (0.10 if red else 0.18) * d, (0.10 if red else 0.16) * d, a), c.show_text(str(n))
        c.restore()
        if n == 25:
            c.arc(x + cw * 0.68, y + ch * 0.66, 13, 0, 2 * math.pi), c.set_source_rgba(0.15 * d, 0.5 * d, 0.2 * d, 1), c.fill()
    out = {}
    x, y = cells[32]
    out["c32"] = (x + cw / 2, y + ch / 2, cw, ch)
    x, y = cells[31]
    out["c31"] = (x + cw / 2, y + ch / 2, cw, ch)
    if extra and xamt > 0:   # Mom's red marker X, stroke by stroke
        x, y = cells[32]
        c.set_source_rgba(0.85 * d, 0.06, 0.06, 0.95), c.set_line_width(14), c.set_line_cap(cairo.LINE_CAP_ROUND)
        a1 = min(1, xamt * 2)
        c.move_to(x + 10, y + 10), c.line_to(x + 10 + (cw - 20) * a1, y + 10 + (ch - 20) * a1), c.stroke()
        if xamt > 0.5:
            a2 = min(1, (xamt - 0.5) * 2)
            c.move_to(x + cw - 10, y + 10), c.line_to(x + cw - 10 - (cw - 20) * a2, y + 10 + (ch - 20) * a2), c.stroke()
    if ring > 0 and extra and ring32:
        x, y = cells[32]
        ring_(c, x + cw / 2, y + ch / 2, cw * 0.8, 1.0, ring)
    c.restore()
    # back to screen space for the cells we need
    for k_, (px, py, pw, ph) in list(out.items()):
        ang = 0.012 * math.sin(t * 0.9) + wob
        sx_, sy_ = z * (1 + 0.03 * bulge), z * (1 + 0.05 * bulge)
        X, Y = px * sx_, py * sy_
        out[k_] = (cx + X * math.cos(ang) - Y * math.sin(ang), cy + X * math.sin(ang) + Y * math.cos(ang), pw * sx_, ph * sy_)
    return out


def ring_(c, x, y, r, a, k=1.0, lw0=26, lw1=15):
    c.save(), c.translate(x, y), c.rotate(-0.4)
    for lw, col in ((lw0, (0, 0, 0, 0.6 * a)), (lw1, (1, 0.15, 0.15, a))):
        c.new_path()
        n = 40
        for i in range(int(n * min(1, k)) + 1):
            q = 2 * math.pi * i / n * 1.06
            rr = r * (1 + 0.05 * math.sin(q * 2 + 1))
            (c.line_to if i else c.move_to)(rr * math.cos(q), rr * 0.95 * math.sin(q))
        c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_source_rgba(*col), c.set_line_width(lw), c.stroke()
    c.restore()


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


def calshot(t, cam_, grade="warm", **k):
    """the calendar on the wall plate; returns frame + the cell positions on screen"""
    P = C["SP"]
    f, M = wall(t, cam_, grade)
    gx, gy, cz = P["calpos"]
    x, y, z = at(M, gx, gy)
    d = {"night": 0.42, "dim": 0.72, "morn": 1.0}.get(grade, 1.0)
    o = {}
    L = layer(lambda c: o.update(calendar(c, x, y, cz * z / BASE, t, dark=d, **k)))
    f = over(f, L)
    return f, o, M, (x, y, cz * z / BASE)


# ================ the shots ================
def s_hook(t):
    """frame 1: the bright living room, IT stands centred between the trees, taller than both; the kid in front talking"""
    P = C["SP"]
    cx, cy, z = P["hook"]
    z += 0.04 * ease(t / 3.0)
    K = C["DAYW"]
    u = ease((t - K) / 0.14) if t >= K else 0.0
    if u:
        c2 = P["hook2"]
        z, cx, cy = z + (c2[2] - z) * u + 0.05 * (t - K), cx + (c2[0] - cx) * u, cy + (c2[1] - cy) * u
    M = cam(cx, cy, z, t, 0.6, 0.0)
    f = warp(pic("LR"), M)
    eyes = 0.3 + 0.7 * ease((t - C["EYE0"]) / 0.15)
    f, o = stand(f, M, t, "c_hook", eyes=eyes, look_at=1.0, lean=0.01 * math.sin(t * 1.3))
    f = sat(f, *P["hookg"])
    if t < K + 0.10:
        k_ = P["kid"]
        f = kid(f, k_[0] - 1000 * ease((t - K + 0.02) / 0.12), k_[1], k_[2], t, wide=0.4)
    return f


def s_stakes(t):
    """something answers: close on its pad, the top page flips over on its rings: 32 again"""
    P = C["SP"]
    v = t - C["T"]["stakes"]
    cx, cy, z = P["stakecam"]
    M = cam(cx, cy - 0.006 * v, z + 0.06 * v, t, 0.5, 1.0)
    f = warp(soft("LR", 6), M)
    fl = ease((t - C["ANS"]) / 0.45)
    f, o = stand(f, M, t, "c_hook", flip=fl if fl < 1 else 0.0, kind="32", under="32", look_at=1.0, eyes=1.0)
    return warm(f)


def s_days(t):
    """December has thirty-one days: the wall calendar, 1..31 pop in; our calendar has thirty-two: one more square, red ring"""
    P = C["SP"]
    v = t - C["T"]["days"]
    cam_ = list(P["calcam"])
    cam_[2] += 0.03 * v + punch(t, C["N32"], 0.06)
    if t >= C["T"]["ours"] - 0.06:   # push towards the bottom row
        k = ease((t - C["T"]["ours"]) / 0.6)
        c2 = P["calcam32"]
        cam_ = [cam_[0] + (c2[0] - cam_[0]) * k, cam_[1] + (c2[1] - cam_[1]) * k, cam_[2] + (c2[2] - cam_[2]) * k]
    f, o, M, _ = calshot(t, cam_, "warm", upto=31, extra=t >= C["N32"], ring=(t - C["N32"]) / 0.25, pops=C["POPS"] + [C["N32"]])
    return f


def s_dad(t):
    """Dad says it's a misprint: his big easy smile"""
    P = C["SP"]
    v = t - C["T"]["misprint"]
    f = need("lrsoft", lambda: warm(warp(soft("LR", 12), matrix(0.5, 0.5, 1.3)))).copy()
    X, Y, s = P["dadface"]
    return who("D_smile").draw(f, X, Y + 6 * math.sin(t * 3), s * (1.06 + 0.04 * v), 0.03 * math.sin(t * 2.2), np.array(DAY, np.float32), mouth=0.0, rest=1.0,
                               lid=blinkt(t, 1.7), wide=0.0)


def s_crossed(t):
    """Mom crossed it out: close on the 32, the red marker X drawn stroke by stroke"""
    P = C["SP"]
    v = t - C["T"]["crossed"]
    cam_ = list(P["calcam32"])
    cam_[2] += 0.25 + 0.04 * v
    xa = ease((t - C["XM"]) / 0.55)
    f, o, M, _ = calshot(t, cam_, "warm", upto=31, extra=True, xamt=xa)
    return f


def s_gone(t):
    """this morning, the X was gone: morning light, the square clean again"""
    P = C["SP"]
    v = t - C["T"]["gone"]
    cam_ = list(P["calcam32"])
    cam_[2] += 0.30 + 0.08 * v + punch(t, C["GONE"], 0.06)
    f, o, M, _ = calshot(t, cam_, "morn", upto=31, extra=True, ring=(t - C["GONE"]) / 0.25)
    return f


def s_week(t):
    """it's the week after Christmas. Nobody knows what day it is: the family in the living room, a ? over each head"""
    P = C["SP"]
    v = t - C["T"]["week"]
    M = cam(0.5, 0.62, 1.18 + 0.04 * v, t, 0.4, 3.0)
    f = warp(pic("LRD"), M)
    o = {}
    f = people(f, M, "fam", t=t, out=o)
    C["_fam"] = [o[n] for n in P["fam"]]
    return warm(f)


def s_nap(t):
    """I napped on the couch (eyes shut, dim) and forgot (awake, lost)"""
    P = C["SP"]
    v = t - C["T"]["nap"]
    awake = t >= C["FORGOT"]
    X, Y, s = P["couch"]
    f = np.zeros((H, W, 3), np.float32)
    zz = 1.0 + 0.05 * v + (0.12 if awake else 0.0) + punch(t, C["FORGOT"], 0.06)
    gr = np.array((1.0, 1.0, 1.0) if awake else (0.78, 0.74, 0.86), np.float32)
    f = who("COUCH").draw(f, X, Y, s * zz, 0.0, gr, lid=0.0 if awake else 1.0, wide=0.35 * pulse(t, [C["FORGOT"]], 0.1, 0.5, 0.3) if awake else 0.0)
    return sat(f, 1.05, 1.0)


def s_ask(t):
    """so I asked. What day is it?: the kid, evening light"""
    P = C["SP"]
    v = t - C["T"]["asked"]
    f = need("lrddim", lambda: cv2.GaussianBlur(warp(pic("LRD"), matrix(0.5, 0.5, 1.2)), (0, 0), 12) * np.array((0.70, 0.62, 0.62), np.float32))
    f = warp(f, cam(0.5, 0.5, 1.05, t, 0.4, 2.0))
    k_ = P["kidface"]
    return kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t, grade=(0.86, 0.80, 0.82), wide=0.15)


def s_snore(t):
    """slow huss x3: the calendar in the dark rustles with each breath; on the third, paper fingers curl over its top edge from behind it"""
    P = C["SP"]
    v = t - C["T"]["H1"]
    B = C["B1"]
    cam_ = list(P["calcam"])
    cam_[2] += 0.05 + 0.03 * v
    bl = pulse(t, B, 0.10, 0.10, 0.35)
    f, M = wall(t, cam_, "night")
    gx, gy, cz = P["calpos"]
    x, y, z = at(M, gx, gy)
    zc = cz * z / BASE
    L = layer(lambda c: calendar(c, x, y, zc, t, dark=0.42, upto=31, extra=True, bulge=bl, wob=0.02 * bl * math.sin(t * 30)))
    f = over(f, L)
    k = ease((t - C["FING"]) / 0.45)
    if k > 0:
        g = thing()
        Lh = np.zeros((H, W, 4), np.float32)
        sc = zc * 0.55
        Lf = 526 * sc
        G = np.array(NIGHTG, np.float32) * 1.2
        ytop = y - 450 * zc
        for j, dx in enumerate((-190, 170)):   # two hands over the top edge, fingers pointing down: only what lies on the sheet shows
            g.sprite(Lh, "hand", g.J["hand"]["wrist"], x + dx * zc, ytop - Lf * (1 - 0.55 * k), sc * (1 if j else -1), sc, (0.06, -0.08)[j], G)
        for sg in (-1, 1):                      # and one round each side
            g.sprite(Lh, "hand", g.J["hand"]["wrist"], x + sg * (320 * zc + Lf * (1 - 0.35 * k)), y + 40 * zc, sc * (-sg), sc, sg * 1.57, G)
        f = over(f, Lh, np.clip(L[..., 3] / 255, 0, 1))
    return f


def s_voice(t):
    """the thirty-second: close on the 32, the paper bulges with a breath, two eyes shine through it from behind; then closer, the paper splits a little"""
    P = C["SP"]
    v = t - C["T"]["V"]
    late = t >= (C["T"]["V"] + C["T"]["out"]) / 2
    cam_ = list(P["calcam32"])
    cam_[2] += (0.75 if late else 0.20) + 0.10 * v
    bl = 0.5 + 0.5 * math.sin(t * 9)
    f, o, M, _ = calshot(t, cam_, "night", upto=31, extra=True, bulge=0.4 * bl)
    x, y, cw, ch = o["c32"]
    k = ease(v / 0.4)
    for sg in (-1, 1):
        ex_, ey = x + sg * cw * 0.30, y - ch * 0.02
        r = cw * 0.13
        gl = np.exp(-(((xx - ex_) / (r * 2.2)) ** 2 + ((yy - ey) / (r * 1.5)) ** 2))[..., None] * k
        core = np.exp(-(((xx - ex_) / r) ** 2 + ((yy - ey) / (r * 0.7)) ** 2))[..., None] * k
        pup = np.exp(-(((xx - ex_ - sg * 2) / (r * 0.28)) ** 2 + ((yy - ey) / (r * 0.55)) ** 2))[..., None] * k
        f = f + gl * np.array((30, 120, 255), np.float32) * 0.9
        f = f * (1 - core) + core * np.array((150, 225, 255), np.float32)
        f = f * (1 - 0.9 * pup)
    if late:   # a split in the paper between them
        def crack(c):
            c.set_source_rgba(0.02, 0.01, 0.01, 0.95), c.set_line_width(max(3, cw * 0.03))
            c.move_to(x - cw * 0.05, y - ch * 0.45)
            for j in range(1, 7):
                c.line_to(x + (0.06 if j % 2 else -0.06) * cw, y - ch * 0.45 + ch * 0.9 * j / 6 * ease((t - (C["T"]["V"] + C["T"]["out"]) / 2) / 0.5))
            c.stroke()
        f = over(f, layer(crack))
    return f


def s_out(t):
    """it came out of the calendar: the page tears from the inside round the 32; its pad pushes out through the hole"""
    P = C["SP"]
    v = t - C["T"]["out"]
    cam_ = list(P["calcam32"])
    cam_[2] += 0.05 + 0.04 * v
    f0, M = wall(t, cam_, "night")
    gx, gy, cz = P["calpos"]
    x, y, z = at(M, gx, gy)
    zc = cz * z / BASE
    o = {}
    L = layer(lambda c: o.update(calendar(c, x, y, zc, t, dark=0.42, upto=31, extra=True)))
    hx, hy, cw, ch = o["c32"]
    k = ease((t - C["OUT"] + 0.15) / 0.9)
    r = (0.30 + 2.2 * k) * cw
    ang = np.arctan2(yy - hy, xx - hx)
    jag = 1 + 0.18 * np.sin(ang * 7 + 1.3) + 0.10 * np.sin(ang * 13 + 0.4)
    hole = np.clip((r * jag - np.hypot(xx - hx, (yy - hy) * 1.15)) / 3.0, 0, 1)
    f = f0 * (1 - hole[..., None] * 0.97)
    # its head pushing out of the hole, closer and closer
    g = thing()
    Lh = np.zeros((H, W, 4), np.float32)
    hs = (0.40 + 0.75 * k) * zc
    Mh = affine(hs, hs, 0.05 * math.sin(t * 2), *g.src("pad", np.mean(np.float32(g.J["pad"]["face"]), 0)), hx, hy + 20 * k)
    g.head(Lh, Mh, hs, "32", look_at=1.0, eyes=1.0, t=t, G=np.array((0.78, 0.74, 0.86), np.float32))
    f = over(f, Lh, hole)
    # torn paper edge: the calendar with the hole cut out, a light rim
    rim = np.clip(1 - np.abs(np.hypot(xx - hx, (yy - hy) * 1.15) - r * jag) / 5.0, 0, 1) * (k > 0.02)
    f = over(f, L, 1 - hole)
    f = f + rim[..., None] * np.array((150, 170, 180), np.float32) * 0.5 * (L[..., 3] > 0)[..., None]
    if k > 0.3:   # its paper fingers grip the torn edge
        Lf = np.zeros((H, W, 4), np.float32)
        s_ = zc * 0.5
        for sg in (-1, 1):
            g.sprite(Lf, "hand", g.J["hand"]["wrist"], hx + sg * r * 1.05, hy - 0.15 * r, s_ * (-sg), s_, -sg * 0.75, np.array((0.70, 0.66, 0.78), np.float32))
        f = over(f, Lf)
    return f


def s_door(t):
    """it was taller than the door: the hallway at night, it stands by the door, tilt up from the DOOR line to its rings"""
    P = C["SP"]
    v = t - C["T"]["door"]
    k = ease(v / 1.0)
    cx, cy, z = P["doorcam"]
    M = cam(cx, cy - P["tilt"] * k, z, t, 0.4, 5.0)
    f = warp(need("halln", lambda: night(pic("HALL"))), M)
    o = {}
    f, o = stand(f, M, t, "c_door", grade=NIGHTG, out=o, look_at=1.0, lean=-0.02)
    dx, dy, _ = at(M, *P["doortop"])
    C["_dtop"] = (dx, dy)
    C["_ttop"] = o.get("top")
    return f


FLY = [(-0.9, 0.2, 0.0), (0.8, -0.1, 0.12), (-0.6, 0.6, 0.25), (0.9, 0.5, 0.33), (-1.0, -0.3, 0.45), (0.7, 0.9, 0.52), (-0.8, 1.0, 0.64), (1.0, 0.0, 0.72),
       (-0.5, -0.6, 0.84), (0.6, -0.5, 0.95)]
FLYD = ["MON 28", "WED 31", "SAT 12", "FRI 9", "SUN 3", "TUE 15", "THU 30", "SAT 5", "MON 14", "WED 24"]


def s_keeps(t):
    """it keeps every day this town forgets: the living room at night, loose pages fly to it and stick to its coat"""
    P = C["SP"]
    v = t - C["T"]["keeps"]
    c = P["keepcam"]
    M = cam(c[0], c[1], c[2] + 0.04 * v, t, 0.4, 6.0)
    f = warp(need("lrn", lambda: night(pic("LR"))), M)
    o = {}
    f, o = stand(f, M, t, "c_hook", grade=NIGHTG, out=o, look_at=1.0, eyes=1.0)
    s = o["s"]
    hx, hy = o["chest"]

    def pages(cc):
        for j, (ax, ay, d0) in enumerate(FLY):
            u = (t - C["KEEP"] - d0) / 0.9
            if u < 0:
                continue
            u = min(1.0, u)
            e = ease(u)
            sx_, sy_ = W / 2 + ax * 700, H * 0.45 + ay * 700
            tx, ty = hx + (j % 3 - 1) * 120 * s, hy + (j // 3 - 1) * 160 * s
            px, py = sx_ + (tx - sx_) * e, sy_ + (ty - sy_) * e - math.sin(math.pi * e) * 120
            rot = (1 - e) * (3 + j) + 0.15 * math.sin(j)
            sc = (1.0 - 0.6 * e) * 1.0
            cc.save(), cc.translate(px, py), cc.rotate(rot), cc.scale(sc, sc)
            cc.rectangle(-70, -90, 140, 180), cc.set_source_rgba(0.55, 0.55, 0.62, 1), cc.fill()
            cc.rectangle(-70, -90, 140, 28), cc.set_source_rgba(0.42, 0.10, 0.12, 1), cc.fill()
            day, num = FLYD[j].split()
            cc.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            cc.set_font_size(24), cc.set_source_rgba(0.85, 0.85, 0.9, 1)
            e_ = cc.text_extents(day)
            cc.move_to(-e_[4] / 2 - e_[0], -68), cc.show_text(day)
            cc.set_font_size(78), cc.set_source_rgba(0.12, 0.12, 0.16, 1)
            e_ = cc.text_extents(num)
            cc.move_to(-e_[4] / 2 - e_[0], 50), cc.show_text(num)
            cc.restore()
    return over(f, layer(pages))


def s_dont(t):
    P = C["SP"]
    v = t - C["T"]["dont"]
    f = need("lrblur", lambda: cv2.GaussianBlur(night(pic("LR")), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.1, t, 0.5, 3.0))
    X, Y, s = P["momface"]
    return who("M_smile").draw(f, X + 2.0 * math.sin(t * 41), Y, s * (1.04 + 0.04 * v), 0.01 * math.sin(t * 1.8), np.array((0.86, 0.70, 0.62), np.float32),
                               mouth=0.2, rest=0.2, lid=blinkt(t, 1.4), wide=0.8)


def s_relax(t):
    """I said, relax. (the kid, smug) It's just a calendar. (IT in the dark living room, its head tilting, the eyes in the binder holes on us)"""
    P = C["SP"]
    v = t - C["T"]["relax"]
    if t >= C["ITS"] - 0.04:
        u = t - C["ITS"]
        c = P["keepcam"]
        M = cam(c[0], c[1] - 0.04, c[2] + 0.25 + 0.06 * u, t, 0.3, 4.0)
        f = warp(need("lrn", lambda: night(pic("LR"))), M)
        f, o = stand(f, M, t, "c_hook", grade=NIGHTG, look_at=ease(u / 0.5), eyes=1.0, head_ang=0.12 * ease(u / 0.8))
        return f
    f = need("lrblur", lambda: cv2.GaussianBlur(night(pic("LR")), (0, 0), 12))
    f = warp(f, cam(0.5, 0.5, 1.2, t, 0.4, 2.0))
    k_ = P["kidface"]
    return kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t, grade=(0.92, 0.84, 0.82), wide=0.2)


def s_page(t):
    """then it turned the page. My face was on it.: close on its pad, the page turns over and shows the kid's face"""
    P = C["SP"]
    v = t - C["T"]["page"]
    c = P["pagecam"]
    M = cam(c[0], c[1], c[2] + 0.08 * v + punch(t, C["FACE"], 0.06), t, 0.3, 8.0)
    f = warp(need("lrnsoft", lambda: cv2.GaussianBlur(night(pic("LR")), (0, 0), 8)), M)
    fl = ease((t - C["TURN"]) / 0.6)
    kind = "kid" if fl >= 1 else "32"
    f, o = stand(f, M, t, "c_hook", grade=(0.86, 0.80, 0.86), flip=fl if 0 < fl < 1 else 0.0, kind=kind, under="kid", look_at=1.0, eyes=1.0)
    return f


def s_attack(t):
    """fast huss x6: three flashes of its pad face-on, the page tearing open into a mouth with paper teeth, closer each time"""
    H_ = C["HUSS"]
    if t >= C["BLACK"]:
        return np.zeros((H, W, 3), np.float32) + 4.0
    i = 0 if t < H_[2] - 0.01 else 1 if t < H_[4] - 0.01 else 2
    v = t - H_[2 * i]
    bri = 0.35 + 0.85 * math.exp(-max(0, v) / 0.25)
    fl = 0.5 + 0.5 * math.sin(t * 38)
    f = need("lrndk", lambda: cv2.GaussianBlur(warp(night(pic("LR")), matrix(0.5, 0.40, 1.6)), (0, 0), 10) * 0.6).copy()
    sx, sy = shake(t, 12)
    g = thing()
    L = np.zeros((H, W, 4), np.float32)
    hs = (1.6, 2.3, 3.2)[i] * (1 + 0.20 * v)
    Mh = affine(hs, hs, 0.04 * math.sin(t * 20), *g.src("pad", np.mean(np.float32(g.J["pad"]["face"]), 0)), 540 + sx, 900 + sy)
    g.head(L, Mh, hs, "kid", look_at=1.0, eyes=1.0, mouth=(0.45, 0.8, 1.1)[i] + 0.1 * fl, t=t)
    f = over(f, L)
    f = sat(f, 1.1, 0.95)
    return np.clip(f * bri, 0, 255) + 50 * math.exp(-max(0, v) / 0.05)


def s_again(t):
    """now December has thirty-one days again: morning, the calendar with 31 days and no extra square"""
    P = C["SP"]
    v = t - C["T"]["again"]
    cam_ = list(P["calcam"])
    cam_[2] += 0.04 * v
    f, o, M, _ = calshot(t, cam_, "morn", upto=31, extra=False)
    C["_c31"] = o.get("c31")
    return f


def s_me(t):
    """and I'm the thirty-second: morning, the family in a row; behind them IT, its page = the kid's face"""
    P = C["SP"]
    v = t - C["T"]["me"]
    c = P["mecam"]
    M = cam(c[0], c[1], c[2] + 0.04 * v, t, 0.4, 9.0)
    f = warp(pic("LRD"), M)
    o = {}
    f, o = stand(f, M, t, "c_me", out=o, kind="kid", look_at=1.0, eyes=1.0)
    f = people(f, M, "fam3", t=t)
    C["_page"] = o.get("face")
    return morning(f)


def s_mom2(t):
    """wait. What day is it? - Mom, morning"""
    P = C["SP"]
    v = t - C["T"]["M"]
    f = need("lrdsoft", lambda: morning(warp(soft("LRD", 10), matrix(0.5, 0.6, 1.4)))).copy()
    X, Y, s = P["momface"]
    m = float(C["mmouth"][min(len(C["mmouth"]) - 1, int(t * FPS_))])
    return who("M_smile").draw(f, X, Y, s * (1.10 + 0.05 * v), 0.012 * math.sin(t * 1.8), np.array(DAY, np.float32), mouth=max(0.25, m * 1.1), rest=0.25, lid=0.0,
                               wide=0.3)


def s_end(t):
    P = C["SP"]
    v = t - C["T"]["END"]
    c = P["endcam"]
    M = cam(c[0], c[1], c[2] + 0.02 * v, t, 0.3, 1.0)
    f = warp(pic("LR"), M)
    fl = ease((t - C["P33"]) / 0.5)
    f, o = stand(f, M, t, "c_hook", flip=fl if 0 < fl < 1 else 0.0, kind="33" if fl >= 1 else "kid", under="33", look_at=1.0, eyes=1.0)
    return warm(f) * 0.62


def shot(t):
    T = C["T"]
    if t >= T["END"] - 0.06:
        return s_end(t)
    for k, fn in (("M", s_mom2), ("me", s_me), ("again", s_again), ("HUSS", s_attack), ("page", s_page), ("relax", s_relax), ("dont", s_dont),
                  ("keeps", s_keeps), ("door", s_door), ("out", s_out), ("V", s_voice), ("H1", s_snore), ("asked", s_ask), ("nap", s_nap),
                  ("week", s_week), ("gone", s_gone), ("crossed", s_crossed), ("misprint", s_dad), ("days", s_days), ("stakes", s_stakes)):
        if t >= T[k] - 0.06:
            return fn(t)
    return s_hook(t)


# ---------------- words on screen ----------------
HOT = {"never", "day", "answers", "thirty-one", "thirty-two", "misprint", "crossed", "gone", "nobody", "forgot", "asked", "thirty-second", "calendar",
       "taller", "door", "forgets", "see", "page", "face", "again", "M"}
REDK = {"stakes", "ours", "gone", "V", "out", "door", "page", "face", "me", "M"}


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
        text(c, "IN THIS TOWN #17", W / 2, 150, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, max(0, (T["stakes"] - 0.06 - t) / 0.15)))
    if T["misprint"] - 0.06 <= t < T["crossed"] - 0.06 and t >= C["MIS"]:
        popt(c, "MISPRINT?", W / 2, 330, 130, YEL, t, C["MIS"], -0.05)
    if T["week"] - 0.06 <= t < T["nap"] - 0.06 and "_fam" in C:
        for j, (x, y) in enumerate(C["_fam"]):
            popt(c, "?", x, max(240, y), 170, RED if j == 1 else WHT, t, C["QS"][j], (-0.1, 0.08, -0.05)[j % 3])
    if T["nap"] - 0.06 <= t < T["asked"] - 0.06:
        if t < C["FORGOT"]:
            for j in range(3):
                a = (t - T["nap"] - 0.2 * j) % 1.2
                text(c, "z", 700 + 60 * j + 20 * math.sin(t * 3 + j), 520 - 80 * j - 60 * a, 80 + 30 * j, WHT, alpha=max(0, 1 - a / 1.2))
        else:
            for j in range(3):
                popt(c, "?", 300 + 230 * j, 360 - 50 * (j % 2), 150, YEL, t, C["FORGOT"] + 0.08 * j, (-0.12, 0.05, 0.12)[j])
    for k, ht in enumerate(C["B1"]):
        a = t - ht
        if 0 <= a < 0.7 and T["H1"] - 0.06 <= t < T["V"] - 0.06:
            px, py = ((210, 330), (870, 400), (290, 1240))[k]
            text(c, "HUSS", px, py, (130, 150, 185)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    if T["door"] - 0.06 <= t < T["keeps"] - 0.06 and C.get("_dtop"):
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
    if C["BLACK"] <= t < T["again"] - 0.06:
        nocap = True
    if T["again"] - 0.06 <= t < T["me"] - 0.06 and C.get("_c31") and t >= C["AGAIN"]:
        x, y, cw, ch = C["_c31"]
        ring_(c, x, y, cw * 0.8, 1.0, (t - C["AGAIN"]) / 0.25)
    if T["me"] - 0.06 <= t < T["M"] - 0.06 and t >= C["ME"] and C.get("_page"):
        TL, TR, BR, BL = C["_page"]
        x, y = (TR[0] + BR[0]) / 2, (TR[1] + BR[1]) / 2
        popt(c, "ME", min(960, x + 230), max(240, y - 80), 130, RED, t, C["ME"], 0.05)
        if t >= C["ME"] + 0.08:
            arrow(c, min(960, x + 230) - 60, max(240, y - 80) + 50, x + 20, y, RED)
    if t >= C["EC"] + 0.10:
        P_ = C["EC"]
        popt(c, "DO YOU KNOW", W / 2, 215, 110, YEL, t, P_ + 0.12, -0.02)
        popt(c, "WHAT DAY IT IS?", W / 2, 345, 110, YEL, t, P_ + 0.22, -0.02)
        popt(c, "YES", 270, 1640, 170, WHT, t, P_ + 0.55, -0.06)
        popt(c, "NO", 810, 1640, 170, RED, t, P_ + 0.70, 0.06)
        if t > P_ + 0.9:
            text(c, "IN THIS TOWN #17", W / 2, 1800, 60, WHT, alpha=min(1, (t - P_ - 0.9) / 0.2))
    elif not (T["HUSS"] <= t < T["again"] - 0.05) and not nocap:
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
