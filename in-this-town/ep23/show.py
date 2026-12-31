"""In This Town #23 "The Last Treadmill": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~2.5 s.
runner.py = THE LAST RUNNER (a far-too-tall runner wound in neon-lime exercise bands, a red sweatband, a paper race bib "10", a grin of clenched teeth
that opens to pant) on balloon.py's skeleton; the treadmill console, the gym app and the MISSING poster are drawn live in cairo; people.py = the kid
and Dad; engine25.py = camera, grain, captions. NEW in frame 1: a bright gym (GYM, made locally) with normal people, not the #13-#21 living room."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from people import Face, Talker
from tree import affine, paste, prem
from sweep import comp
from runner import Runner, bib
from pads import INK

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


def who(n, kind=None):
    kind = kind or (Talker if "lips" in C["SP"][n] else Face)
    def mk():
        im = imread(IMG, n)
        m = cv2.imread(os.path.join(MSK, n + ".png"), 0)
        if m is None:
            m = np.full(im.shape[:2], 255, np.uint8)
        return kind(im, m, C["SP"][n])
    return need("f_" + n, mk)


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
            if k in ("M", "M1", "D", "V"):
                txt = "“" + txt + "”"
            h = any(w.lower().strip(".,?!…'s") in HOT for _, _, w, _ in g)
            text(c, txt, W / 2, C["SP"]["capy"].get(k, 1700), 104 if len(txt) < 15 else 86, (RED if k in REDK else YEL) if h or k in ("M", "M1", "D") else WHT,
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



# ================= #23: THE LAST TREADMILL =================
def kk(n):
    return C["K"][n]


def thing():
    return need("thing", lambda: Runner(IMG))


def stand(f, M, t, key, grade=None, out=None, spot=None, cut_y=None, run=0.0, **k):
    """the creature standing at picture point (gx, gy) (its feet), ht = height in picture heights; run > 0 swings its arms and legs (jogging)"""
    gx, gy, ht = spot or C["SP"][key]
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    g = thing()
    s = h / g.Htot
    o = {} if out is None else out
    k.setdefault("breath", breathe(t))
    k.setdefault("hat", False)
    if grade is None:
        grade = C["SP"]["itg"]
    hipy = y - g.Lg * s
    sw = 18 * s * math.sin(t * 1.4)
    if run > 0:
        ph = t * 2 * math.pi * 1.45
        a_, b_ = math.sin(ph), math.sin(ph + math.pi)
        y -= 14 * s * abs(math.sin(ph)) * run
        hipy = y - g.Lg * s
        k.setdefault("armL", (x - 200 * s - 60 * s * a_ * run, hipy - 330 * s, x - 150 * s - 160 * s * a_ * run, hipy - 120 * s))
        k.setdefault("armR", (x + 200 * s - 60 * s * b_ * run, hipy - 330 * s, x + 150 * s - 160 * s * b_ * run, hipy - 120 * s))
        k.setdefault("legs", ((x - 40 * s + 90 * s * a_ * run, hipy + 300 * s - 40 * s * max(0, a_) * run, x - 50 * s + 60 * s * a_ * run, y - 34 * s - 60 * s * max(0, a_) * run),
                              (x + 40 * s + 90 * s * b_ * run, hipy + 300 * s - 40 * s * max(0, b_) * run, x + 50 * s + 60 * s * b_ * run, y - 34 * s - 60 * s * max(0, b_) * run)))
    k.setdefault("armL", (x - 230 * s, hipy - 250 * s, x - 260 * s + sw, hipy + 230 * s))
    k.setdefault("armR", (x + 230 * s, hipy - 250 * s, x + 260 * s - sw, hipy + 230 * s))
    mask = None
    if cut_y is not None:
        mask = np.clip((cut_y - yy) / 3.0, 0, 1).astype(np.float32)
    else:
        f = shadow(f, x, y, 0.16 * h, 0.018 * h, 0.35)
    f = g.draw(f, x, y, h, grade=grade, out=o, t=t, mask=mask, **k)
    o["s"], o["x"], o["y"] = s, x, y
    return f, o


def standh(f, hx, hy, h, t, **k):
    """the creature placed by where its head centre lands on screen"""
    g = thing()
    fx, fy = g.feet_for_head(hx, hy, h)
    s = h / g.Htot
    hipy = fy - g.Lg * s
    k.setdefault("armL", (fx - 230 * s, hipy - 250 * s, fx - 260 * s, hipy + 230 * s))
    k.setdefault("armR", (fx + 230 * s, hipy - 250 * s, fx + 260 * s, hipy + 230 * s))
    k.setdefault("hat", False)
    k.setdefault("breath", breathe(t))
    o = k.pop("out", {})
    return g.draw(f, fx, fy, h, grade=C["SP"]["itg"], t=t, out=o, **k), o


def bibon(f, o, num="10", glow=0.0, alpha=1.0):
    x, y, s = thing().tag_at(o)
    return over(f, layer(lambda cc: bib(cc, x, y, s, num, glow=glow, alpha=alpha)))


def front_mask(n, d0, soft_=0.03):
    """things in picture n nearer than depth d0 (0..1, white = near), in picture space (plate resolution)"""
    def mk():
        d = cv2.imread(os.path.join(MSK, n + "_d.png"), 0)
        d = cv2.resize(d, (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        return np.clip((d - d0) / soft_, 0, 1)
    return need(f"fm_{n}{d0}", mk)


def occlude(f, base, M, d0, n):
    m = warp(front_mask(n, d0), M, cv2.BORDER_CONSTANT)[..., None]
    return f * (1 - m) + base * m


def gymm():
    return need("gymm", lambda: morning(pic(C["SP"]["plate"])))


def gym_bg(blur=12, k=1.0):
    return need("gbg_" + str(blur), lambda: morning(warp(soft("GYM", blur), matrix(0.45, 0.55, 1.5)))) * k


def photo(f, x, y, sz, ang, k=1.0, n="LK", box=None):
    """a face as a little photo with a white border"""
    def mk():
        im = imread(IMG, n).astype(np.float32)
        b = box or C["SP"]["photobox"][n]
        return im[b[1]:b[3], b[0]:b[2]]
    im = need("photo_" + n, mk)
    s_ = sz / im.shape[1]
    pad = np.full((int(im.shape[0] * 1.10), int(im.shape[1] * 1.10), 3), 248, np.float32)
    oy, ox = (pad.shape[0] - im.shape[0]) // 2, (pad.shape[1] - im.shape[1]) // 2
    pad[oy:oy + im.shape[0], ox:ox + im.shape[1]] = im
    Mp = cv2.getRotationMatrix2D((pad.shape[1] / 2, pad.shape[0] / 2), -math.degrees(ang), s_)
    Mp[0, 2] += x - pad.shape[1] / 2
    Mp[1, 2] += y - pad.shape[0] / 2
    vv = cv2.warpAffine(pad, Mp, (W, H))
    m = cv2.warpAffine(np.ones(pad.shape[:2], np.float32), Mp, (W, H))
    m = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None] * k
    return f * (1 - m) + vv * m


def rrect(c, x0, y0, w, h, r):
    c.new_path()
    c.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi), c.arc(x0 + w - r, y0 + r, r, 1.5 * math.pi, 0)
    c.arc(x0 + w - r, y0 + h - r, r, 0, 0.5 * math.pi), c.arc(x0 + r, y0 + h - r, r, 0.5 * math.pi, math.pi), c.close_path()


def ctext(c, txt, x, y, size, col, font="Inter Display", bold=True, align=0.5):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    e = c.text_extents(txt)
    c.move_to(x - e[4] * align - e[0], y - e[1] - e[3] / 2)
    c.set_source_rgba(*col), c.show_text(txt)
    return e


# ---------------- the treadmill console (drawn live) ----------------
AMBER = (1.0, 0.62, 0.10, 1)


def console(t, speed=6.0, tm="10:00", stop=0.0, deny=0.0, z=1.0, dark=0.0, on=1.0, glow_red=0.0, rot=0.0, cy=900):
    f = np.clip(sat(gym_bg(16, 1.06 - 0.5 * dark), 1.9, 0.85) * np.array((0.80, 0.96, 1.12), np.float32), 0, 255)   # warm morning sun

    def fn(c):
        c.save(), c.translate(540, cy), c.rotate(rot + 0.004 * math.sin(t * 1.3)), c.scale(z, z), c.translate(-540, -cy)
        for sx in (-1, 1):   # the handrails
            g_ = cairo.LinearGradient(540 + sx * 520 - 40, 0, 540 + sx * 520 + 40, 0)
            g_.add_color_stop_rgba(0, 0.35, 0.36, 0.38, 1), g_.add_color_stop_rgba(0.5, 0.80, 0.81, 0.83, 1), g_.add_color_stop_rgba(1, 0.30, 0.31, 0.33, 1)
            c.new_path(), c.move_to(540 + sx * 470, cy + 140), c.line_to(540 + sx * 560, cy + 1100), c.line_to(540 + sx * 640, cy + 1100), c.line_to(540 + sx * 540, cy + 120), c.close_path()
            c.set_source(g_), c.fill()
        rrect(c, 70 + 14, cy - 330 + 26, 940, 680, 70), c.set_source_rgba(0, 0, 0, 0.45), c.fill()
        g_ = cairo.LinearGradient(0, cy - 330, 0, cy + 350)   # light silver-white plastic (a dark console put a dark beat at 2.5 s)
        g_.add_color_stop_rgba(0, 0.95, 0.96, 0.97, 1), g_.add_color_stop_rgba(0.12, 0.88, 0.89, 0.91, 1), g_.add_color_stop_rgba(1, 0.70, 0.71, 0.74, 1)
        rrect(c, 70, cy - 330, 940, 680, 70), c.set_source(g_), c.fill_preserve()
        c.set_source_rgba(0.55, 0.56, 0.60, 1), c.set_line_width(5), c.stroke()
        # the screen
        rrect(c, 150, cy - 270, 780, 330, 26), c.set_source_rgba(0.02, 0.025, 0.03, 1), c.fill_preserve()
        if glow_red > 0:
            c.set_source_rgba(0.95, 0.08, 0.08, glow_red), c.set_line_width(14), c.stroke()
        else:
            c.set_source_rgba(0.2, 0.2, 0.22, 1), c.set_line_width(4), c.stroke()
        if on > 0:
            col = AMBER if glow_red < 0.5 else (1.0, 0.18, 0.12, 1)
            ctext(c, "TREADMILL 10", 540, cy - 230, 36, (0.55, 0.57, 0.62, on))
            ctext(c, "SPEED", 330, cy - 160, 34, (0.55, 0.57, 0.62, on))
            ctext(c, "TIME", 750, cy - 160, 34, (0.55, 0.57, 0.62, on))
            for gl, a_ in ((8, 0.18), (0, 1.0)):
                c.save()
                ctext(c, f"{speed:.1f}", 330, cy - 40, 150, (col[0], col[1], col[2], a_ * on))
                ctext(c, tm, 750, cy - 40, 120, (col[0], col[1], col[2], a_ * on))
                c.restore()
        # buttons: - , STOP, +
        for bx, lab_ in ((240, "-"), (840, "+")):
            rrect(c, bx - 70, cy + 120, 140, 120, 22), c.set_source_rgba(0.20, 0.62, 0.95, 1), c.fill_preserve()
            c.set_source_rgba(0.10, 0.35, 0.60, 1), c.set_line_width(3), c.stroke()
            ctext(c, lab_, bx, cy + 178, 90, (1, 1, 1, 1))
        press = 10 * stop
        c.new_path(), c.arc(540, cy + 190 + 12, 112, 0, 2 * math.pi), c.set_source_rgba(0, 0, 0, 0.5), c.fill()
        c.new_path(), c.arc(540, cy + 190, 112, 0, 2 * math.pi), c.set_source_rgba(1.0, 0.82, 0.10, 1), c.fill()
        rg = cairo.RadialGradient(510, cy + 150 + press, 10, 540, cy + 190 + press, 100)
        b_ = 1.0 + 0.4 * deny
        rg.add_color_stop_rgba(0, min(1, 1.0 * b_), min(1, 0.45 * b_), min(1, 0.42 * b_), 1), rg.add_color_stop_rgba(1, 0.62, 0.04, 0.05, 1)
        c.new_path(), c.arc(540, cy + 190 + press, 96, 0, 2 * math.pi), c.set_source(rg), c.fill()
        ctext(c, "STOP", 540, cy + 192 + press, 52, (1, 1, 1, 1))
        if deny > 0:   # a red ring flashes round the button: it does nothing
            c.new_path(), c.arc(540, cy + 190, 140 + 30 * (1 - deny), 0, 2 * math.pi), c.set_source_rgba(1, 0.1, 0.1, deny), c.set_line_width(12), c.stroke()
        # the safety key on its red cord
        c.new_path(), c.move_to(700, cy + 300), c.curve_to(740, cy + 420, 650, cy + 520, 700, cy + 700), c.set_source_rgba(0.85, 0.1, 0.1, 1), c.set_line_width(12), c.stroke()
        rrect(c, 668, cy + 270, 64, 60, 12), c.set_source_rgba(0.9, 0.15, 0.12, 1), c.fill()
        c.restore()
    return over(f, layer(fn))


# ---------------- the gym app on a phone ----------------
def phone(f, t, draw_screen, cx=540, cy=920, z=1.0, tilt=0.0, dark=0.0):
    def fn(c):
        c.save(), c.translate(cx, cy), c.rotate(tilt + 0.006 * math.sin(t * 1.7)), c.scale(z, z)
        bw, bh, r = 720, 1340, 80
        rrect(c, -bw / 2 + 16, -bh / 2 + 24, bw, bh, r), c.set_source_rgba(0, 0, 0, 0.4), c.fill()
        rrect(c, -bw / 2, -bh / 2, bw, bh, r), c.set_source_rgba(0.06, 0.06, 0.07, 1), c.fill()
        sw_, sh_ = 660, 1270
        c.new_path(), c.rectangle(-sw_ / 2, -sh_ / 2, sw_, sh_), c.set_source_rgba(0.95 - 0.5 * dark, 0.96 - 0.5 * dark, 0.97 - 0.5 * dark, 1), c.fill()
        c.save(), c.rectangle(-sw_ / 2, -sh_ / 2, sw_, sh_), c.clip()
        draw_screen(c, sw_, sh_)
        c.restore()
        c.rectangle(-60, -sh_ / 2 + 10, 120, 28), c.set_source_rgba(0, 0, 0, 1), c.fill()
        c.restore()
    return over(f, layer(fn))


def gymapp(t, tiles=(), running=(), checkins=None, check_col=(0.86, 0.12, 0.14), check_t=0.0, z=1.0, dark=0.0, hi=None):
    """tiles = list of (number, appear time); running = set of numbers shown RUNNING (green); checkins = the number at the bottom"""
    f = gym_bg(14, 0.85 - 0.35 * dark).copy()

    def scr(c, sw_, sh_):
        x0, y0 = -sw_ / 2, -sh_ / 2
        c.new_path(), c.rectangle(x0, y0, sw_, 170), c.set_source_rgba(0.12, 0.13, 0.15, 1), c.fill()
        c.new_path(), c.arc(x0 + 80, y0 + 100, 34, 0, 2 * math.pi), c.set_source_rgba(0.56, 0.96, 0.08, 1), c.fill()
        ctext(c, "TOWN GYM", x0 + 140, y0 + 100, 50, (1, 1, 1, 1), align=0.0)
        ctext(c, "TREADMILLS", x0 + 40, y0 + 230, 40, (0.35, 0.36, 0.40, 1), align=0.0)
        for (num, t0) in tiles:
            a = t - t0
            if a < 0:
                continue
            k = back(min(1.0, a / 0.12))
            i = num - 1
            col_, row_ = i % 2, i // 2
            tx, ty = x0 + 30 + col_ * 305, y0 + 270 + row_ * 150
            c.save(), c.translate(tx + 140, ty + 62), c.scale(k, k), c.translate(-(tx + 140), -(ty + 62))
            on = num in running
            rrect(c, tx, ty, 290, 128, 22)
            c.set_source_rgba(*((0.20, 0.78, 0.30) if on else (0.84, 0.85, 0.88)), 1), c.fill_preserve()
            if hi == num:
                c.set_source_rgba(0.95, 0.1, 0.1, 1), c.set_line_width(10), c.stroke()
            else:
                c.new_path()
            ctext(c, str(num), tx + 62, ty + 64, 74, (1, 1, 1, 1) if on else (0.25, 0.26, 0.30, 1))
            ctext(c, "RUNNING" if on else "FREE", tx + 200, ty + 64, 34, (1, 1, 1, 1) if on else (0.40, 0.41, 0.45, 1))
            c.restore()
        if checkins is not None and t >= check_t:
            k = back(min(1.0, (t - check_t) / 0.14))
            ctext(c, "CHECK-INS TODAY", 0, y0 + 1080, 40, (0.35, 0.36, 0.40, 1))
            c.save(), c.translate(0, y0 + 1180), c.scale(k, k)
            ctext(c, str(checkins), 0, 0, 150, (*check_col, 1))
            c.restore()
    return phone(f, t, scr, z=z, dark=dark)


# ---------------- the MISSING poster ----------------
def poster(t, who_="LK", z=1.0, cy=960, ring=0.0, ring_k=0.0, dark=0.0, name="?", date="FIRST MONDAY OF 2026"):
    def mk():
        r_ = np.random.default_rng(3)
        b = np.zeros((H, W, 3), np.float32) + np.array((60, 110, 165), np.float32)
        n_ = cv2.GaussianBlur(r_.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.6)
        b *= (1 + 0.22 * n_)[..., None]
        for _ in range(900):
            x, y = int(r_.uniform(0, W)), int(r_.uniform(0, H))
            cv2.circle(b, (x, y), int(r_.uniform(1, 4)), (30, 70, 110), -1)
        return b
    f = need("cork", mk).copy() * (1 - 0.45 * dark)
    pw, ph = 760, 1040
    o = {}

    def fn(c):
        c.save(), c.translate(540, cy), c.rotate(-0.03), c.scale(z, z)
        c.new_path(), c.rectangle(-pw / 2 + 14, -ph / 2 + 22, pw, ph), c.set_source_rgba(0, 0, 0, 0.4), c.fill()
        c.new_path(), c.rectangle(-pw / 2, -ph / 2, pw, ph), c.set_source_rgba(0.97, 0.96, 0.92, 1), c.fill()
        ctext(c, "MISSING", 0, -ph / 2 + 110, 150, (0.82, 0.08, 0.10, 1))
        c.new_path(), c.rectangle(-210, -ph / 2 + 205, 420, 470), c.set_source_rgba(0.85, 0.85, 0.85, 1), c.fill()
        ctext(c, "LAST SEEN ON", 0, ph / 2 - 270, 52, (0.10, 0.10, 0.12, 1))
        ctext(c, "TREADMILL 10", 0, ph / 2 - 190, 86, (0.10, 0.10, 0.12, 1))
        ctext(c, date, 0, ph / 2 - 100, 44, (0.30, 0.30, 0.34, 1))
        for px in (-pw / 2 + 50, pw / 2 - 50):   # pins
            c.new_path(), c.arc(px, -ph / 2 + 40, 20, 0, 2 * math.pi), c.set_source_rgba(0.9, 0.12, 0.12, 1), c.fill()
            c.new_path(), c.arc(px - 6, -ph / 2 + 34, 6, 0, 2 * math.pi), c.set_source_rgba(1, 1, 1, 0.7), c.fill()
        c.restore()
    f = over(f, layer(fn))
    ca, sa = math.cos(-0.03), math.sin(-0.03)
    P = lambda x, y: (540 + z * (x * ca - y * sa), cy + z * (x * sa + y * ca))
    px_, py_ = P(0, -ph / 2 + 440)
    f = photo(f, px_, py_, 400 * z, -0.03, 1.0, who_)
    o["line"] = P(0, ph / 2 - 190)
    if ring > 0:
        f = over(f, layer(lambda c: ring_(c, o["line"][0], o["line"][1], 330 * z, ring, ring_k)))
    return f


# ---------------- the shots ----------------
def it_gym(f, M, t, key, **k):
    return stand(f, M, t, key, **k)


def s_hook(t):
    """frame 1: the bright gym, normal people on the treadmills, THE LAST RUNNER stands whole and centred, lime against the warm wood; the kid in
    front talking; punch to its head on 'treadmill'"""
    P = C["SP"]
    cx, cy, z = P["hook"]
    z += 0.04 * ease(t / 3.0)
    Kt = kk("TREAD")
    u = ease((t - Kt) / 0.14) if t >= Kt else 0.0
    if u:
        c2 = P["hook2"]
        z, cx, cy = z + (c2[2] - z) * u + 0.05 * (t - Kt), cx + (c2[0] - cx) * u, cy + (c2[1] - cy) * u
    M = cam(cx, cy, z, t, 0.6, 0.0)
    f = warp(gymm(), M)
    f = people(f, M, "fam_hook", DAY, t)
    eyes = 0.1 + 0.9 * ease((t - kk("EYE0")) / 0.15)
    f, o = it_gym(f, M, t, "c_hook", eyes=eyes, look_at=1.0, look=(0.0, 0.25), lean=0.01 * math.sin(t * 1.3), mouth=0.0,
                  head_ang=0.06 * math.sin(t * 1.1))
    f = bibon(f, o)
    f = sat(f, *P["hookg"])
    if t < Kt + 0.10:
        k_ = P["kid"]
        f = kid(f, k_[0] - 1000 * ease((t - Kt + 0.02) / 0.12), k_[1], k_[2], t, wide=0.4)
    return f


def speed_at(t, t0, v0=6.0, rate=1.6):
    return v0 + max(0.0, t - t0) * rate


def s_stakes(t):
    """because once you start (the screen comes on), you can't stop (the STOP button is pressed: nothing; the speed keeps climbing)"""
    v = t - C["T"]["stakes"]
    on = ease((t - kk("START")) / 0.12) if t >= kk("START") - 0.1 else 0.0
    sp = speed_at(t, kk("START"), 4.0, 2.2)
    st = pulse(t, [kk("STOPW")], 0.05, 0.12, 0.2)
    dn = pulse(t, [kk("STOPW") + 0.08], 0.05, 0.2, 0.35)
    f = console(t, sp, "00:%02d" % int(max(0, t - kk("START")) * 3), st, dn, 1.0 + 0.05 * v, on=on, glow_red=dn)
    return fz(f, 1.0 + punch(t, kk("STOPW"), 0.05))


def s_count(t):
    """there's ten treadmills: the gym app, ten tiles pop in, a counter runs 1..10"""
    v = t - C["T"]["count"]
    n = sum(1 for x in kk("NUMS") if t >= x)
    C["_count"] = n
    return gymapp(t, [(i + 1, kk("NUMS")[i]) for i in range(10)], z=1.0 + 0.03 * v)


def s_all(t):
    """on the first Monday, all ten were running: the gym full of people jogging (GYMP), the camera runs down the row; each treadmill beeps on"""
    P = C["SP"]
    v = t - C["T"]["all"]
    a, b = P["gympcam0"], P["gympcam1"]
    d = C["END"]["all"] - C["T"]["all"]
    u = ease(min(1.0, v / max(0.5, d)))
    ph = t * 2 * math.pi * 1.6
    M = cam(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, t, 0.5, 2.0, 0, -4 * abs(math.sin(ph)))
    C["_count"] = sum(1 for x in kk("RUNS") if t >= x)
    return morning(warp(pic("GYMP"), M))


def s_nine(t):
    """but only nine people came: CHECK-INS TODAY 9, in red"""
    v = t - C["T"]["nine"]
    C["_nine_y"] = 920 + 545 * (1.06 + 0.03 * v)
    return gymapp(t, [(i + 1, -9) for i in range(10)], set(range(1, 11)), 9, check_t=kk("NINE"), z=1.06 + 0.03 * v)


def belt(f, M, t, quad, speed=1.0, a=1.0):
    """tread lines scrolling over the belt quad (picture fractions: far-left, far-right, near-right, near-left)"""
    pts = [at(M, x, y)[:2] for x, y in quad]

    def fn(c):
        c.set_line_width(3)
        n = 14
        off = (t * 2.2 * speed) % 1.0
        for j in range(n):
            u = (j + off) / n
            uu = u ** 1.6   # perspective: lines bunch up far away
            ax = pts[0][0] + (pts[3][0] - pts[0][0]) * uu
            ay = pts[0][1] + (pts[3][1] - pts[0][1]) * uu
            bx = pts[1][0] + (pts[2][0] - pts[1][0]) * uu
            by = pts[1][1] + (pts[2][1] - pts[1][1]) * uu
            c.move_to(ax, ay), c.line_to(bx, by)
            c.set_source_rgba(0.55, 0.56, 0.60, 0.55 * a * min(1, u * 3)), c.stroke()
    return over(f, layer(fn))


def s_itself(t):
    """the last one ran by itself: an empty treadmill, its belt moving, its screen lit"""
    P = C["SP"]
    v = t - C["T"]["itself"]
    cx, cy, z = P["empty"]
    M = cam(cx, cy, z + 0.06 * v, t, 0.5, 2.0)
    f = morning(warp(pic("EMPTY"), M))
    f = belt(f, M, t, P["belt"], 1.0)
    sx, sy, _ = at(M, *P["screen"])
    f = over(f, layer(lambda c: (c.arc(sx, sy, 60, 0, 2 * math.pi), c.set_source_rgba(1.0, 0.6, 0.1, 0.22 + 0.1 * math.sin(t * 9)), c.fill())))
    return f * np.array((0.96, 0.95, 0.97), np.float32)


def s_dad(t):
    """I came with Dad: Dad and me in the gym, by the treadmills"""
    P = C["SP"]
    v = t - C["T"]["dad"]
    cx, cy, z = P["dadcam"]
    M = cam(cx, cy, z + 0.04 * v, t, 0.5, 3.0)
    f = warp(gymm(), M)
    return people(f, M, "fam", DAY, t)


def s_free(t):
    """only the last one was free: down the row to the last treadmill: an arrow, FREE"""
    P = C["SP"]
    v = t - C["T"]["free"]
    a, b = P["freecam0"], P["freecam1"]
    u = ease(min(1.0, v / 0.8))
    M = cam(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, t, 0.4, 4.0)
    f = warp(gymm(), M)
    fx, fy, _ = at(M, *P["free_pt"])
    C["_free"] = (fx, fy)
    return f


def runner_shot(t, cz=0.0, dark=0.0, it=None, bob=1.0, key="runcam", grade=None, bibk=0.0):
    """the kid jogging on the treadmill (RUN): bob with his steps; it = dict for the creature behind him (head x/y in picture, height)"""
    P = C["SP"]
    c = P[key]
    ph = t * 2 * math.pi * 1.45
    M = cam(c[0], c[1], c[2] + cz, t, 0.3, 6.0, 0, -10 * abs(math.sin(ph)) * bob)
    base = warp(morning(pic("RUN")), M)
    f = base.copy()
    if it is not None:
        hx, hy, z = at(M, it["x"], it["y"])
        f, o = standh(f, hx, hy, it["h"] * SH * z, t, **it.get("k", {}))
        f = occlude(f, base, M, P["d_run"], "RUN")
    if dark:
        f = night(f, dark)
    if grade is not None:
        f = f * np.array(grade, np.float32)
    return f


def s_run(t):
    """the kid jogging: HUSS, HUSS, HUSS (his own breath)"""
    v = t - C["T"]["H1"]
    k = pulse(t, C["B1"], 0.06, 0.04, 0.25)
    return fz(runner_shot(t, 0.04 * v + 0.02 * k), 1.0 + 0.01 * k)


def s_stop(t):
    """ten minutes in (TIME 10:00), I tried to stop: the STOP button, pressed twice: nothing; the speed goes up"""
    v = t - C["T"]["stop"]
    st = pulse(t, [kk("TRY"), kk("TRY") + 0.35], 0.05, 0.10, 0.18)
    dn = pulse(t, [kk("TRY") + 0.08, kk("TRY") + 0.43], 0.05, 0.15, 0.3)
    sp = 8.0 + 0.5 * sum(1 for x in (kk("TRY") + 0.1, kk("TRY") + 0.45) if t >= x)
    f = console(t, sp, "10:%02d" % int(max(0, v) * 2), st, dn, 1.12 + 0.04 * v, glow_red=dn, cy=880)
    return fz(f, 1.0 + punch(t, kk("TRY"), 0.04))


def s_kept(t):
    """but the huss kept going: him, stopped breathing, frozen; then the slow HUSS behind him (H2): its head rises behind his shoulder"""
    P = C["SP"]
    v = t - C["T"]["kept"]
    if t < C["T"]["H2"] - 0.05:
        return runner_shot(t, 0.10 + 0.05 * v, bob=0.3, grade=(0.93, 0.92, 0.95))
    u = t - C["T"]["H2"]
    k = pulse(t, C["B2"], 0.16, 0.05, 0.40)
    r = P["run_it"]
    rise = ease(u / 1.4)
    it = dict(x=r[0], y=r[1] + 0.10 * (1 - rise), h=r[2] * (1 + 0.03 * k), k=dict(eyes=0.15 + 0.85 * ease((t - C["B2"][2]) / 0.12) if t >= C["B2"][2] else 0.15,
              look_at=1.0, look=(-0.5, 0.2), mouth=0.6 * k, breath=k * 1.5, swell=0.03 * k))
    return runner_shot(t, 0.14 + 0.04 * u, 0.25, it, bob=0.3)


def s_behind(t):
    """it was right behind me (wide: the whole thing behind him) / taller than the mirror (the gym, tilt up: MIRROR line, IT line)"""
    P = C["SP"]
    if t < kk("MIRW") - 0.05:
        r = P["run_it2"]
        it = dict(x=r[0], y=r[1], h=r[2], k=dict(eyes=1.0, look_at=1.0, look=(-0.6, 0.25), mouth=0.0))
        return runner_shot(t, -0.06, 0.2, it, bob=0.4)
    v = t - kk("MIRW")
    cx, cy, z = P["tallcam"]
    k = ease(v / 0.5)
    M = cam(cx, cy - P["tilt"] * k, z, t, 0.4, 5.0)
    f = warp(gymm(), M)
    f, o = it_gym(f, M, t, "c_tall", eyes=1.0, look_at=1.0, look=(0.0, 0.3), mouth=0.0)
    f = bibon(f, o)
    wx, wy, _ = at(M, *P["mirror"])
    C["_win"] = (wx, wy)
    C["_ttop"] = o.get("top")
    return f * np.array((0.95, 0.93, 0.95), np.float32)


def face_cam(t, z_add=0.0, a=0.4, seed=8.0):
    c = C["SP"]["facecam"]
    return cam(c[0], c[1], c[2] + z_add, t, a, seed)


def s_said(t):
    """Dad said, don't let it see you: close on its face in the gym, eyes shut, breathing, sweat running down"""
    v = t - C["T"]["said"]
    M = face_cam(t, 0.05 * v)
    f = warp(gymm(), M) * np.array((0.86, 0.84, 0.88), np.float32)
    f, o = it_gym(f, M, t, "c_face", eyes=0.0, look_at=1.0, mouth=0.0, breath=breathe(t) * 1.4)
    return f


def s_relax(t):
    """I said, relax. (me) It's just a gym guy. (its eyes open, its head turns to us)"""
    v = t - C["T"]["relax"]
    if t >= kk("JUST") - 0.04:
        u = t - kk("JUST")
        M = face_cam(t, 0.08 + 0.08 * u, 0.4, 9.0)
        f = warp(gymm(), M) * np.array((0.80, 0.78, 0.82), np.float32)
        e = ease((u - 0.15) / 0.25)
        lk = -0.9 + 0.9 * ease(u / 0.35)
        f, _ = it_gym(f, M, t, "c_face", eyes=max(0.0, e), look_at=1.0, look=(lk, 0.3 * e), mouth=0.0, head_ang=0.35 * (1 - ease(u / 0.35)))
        return f
    f = gym_bg(12).copy()
    k_ = C["SP"]["kidface"]
    return kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t, wide=0.1)


SPRAY = [(-0.3, 0.2), (1.2, 0.35), (-0.2, 0.75), (1.25, 0.8), (0.1, -0.2), (0.9, 1.15)]


def s_attack(t):
    """fast huss x6: the gym goes dim, its face comes at the camera on every huss, panting wider, sweat flying past us; black"""
    P = C["SP"]
    H_ = C["HUSS"]
    if t >= kk("BLACK"):
        return np.zeros((H, W, 3), np.float32)
    n = sum(1 for h in H_ if t >= h - 0.02)
    k = pulse(t, H_, 0.05, 0.04, 0.25)
    c = P["attackcam"]
    M = cam(c[0], c[1], c[2] + 0.04 * n, t, 0.8, 7.0)
    f = night(warp(gymm(), M), 0.75)
    hh = 2600 + 520 * n + 300 * k
    f, _ = standh(f, 540 + 8 * math.sin(t * 13), 760 + 40 * n, hh, t, eyes=1.0, look_at=1.0, look=(0.0, 0.1), mouth=min(1.25, 0.25 + 0.15 * n + 0.4 * k), wide=0.6,
                  lean=0.03 * math.sin(t * 7))

    def fn(cc):
        for j, h_ in enumerate(H_):
            a = t - h_
            if 0 <= a < 0.45:
                x0, y0 = SPRAY[j % len(SPRAY)]
                q = a / 0.45
                for d in range(5):
                    x = (0.5 + (x0 - 0.5 + 0.08 * (d - 2)) * q) * W
                    y = (0.42 + (y0 - 0.42 + 0.05 * (d % 3)) * q) * H
                    rr = 8 + 60 * q * q
                    cc.new_path(), cc.arc(x, y, rr, 0, 2 * math.pi), cc.set_source_rgba(0.80, 0.93, 1.0, 0.55 * (1 - q)), cc.fill()
    f = over(f, layer(fn))
    sx, sy = shake(t, 10 * k + 2 * n)
    return fz(f, 1.0 + 0.03 * k, sx, sy)


def s_wasnt(t):
    """it wasn't a gym guy: very close on its race bib, 10, in the dim gym"""
    P = C["SP"]
    v = t - C["T"]["wasnt"]
    d = C["END"]["wasnt"] - C["T"]["wasnt"] + 0.12
    c = P["allcam"]
    M = cam(c[0], c[1], c[2], t, 0.3, 8.0)
    f = night(warp(gymm(), M), 0.85)
    f, o = it_gym(f, M, t, "c_all", eyes=0.05, look_at=1.0, look=(0.0, 0.2), mouth=0.0)
    f = bibon(f, o, glow=0.6)
    x, y, s = thing().tag_at(o)
    z = 3.0 - 0.8 * ease(v / d)
    Mz = cv2.getRotationMatrix2D((x, y), 0, z)
    Mz[0, 2] += W / 2 - x
    Mz[1, 2] += H * 0.45 - y
    return cv2.warpAffine(f, Mz, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def s_last(t):
    """it was the last kid who got on: the MISSING poster on the gym's board: a boy in a lime hoodie, last seen on treadmill 10, a year ago"""
    v = t - C["T"]["last"]
    rk = (t - kk("LASTKID")) / 0.25 if t >= kk("LASTKID") else 0.0
    return fz(poster(t, "LK", 1.0 + 0.05 * v, ring=1.0 if rk > 0 else 0.0, ring_k=rk), 1.0 + punch(t, kk("LASTKID"), 0.04))


def s_off(t):
    """it got off (it steps down and walks out past the treadmills) / I couldn't (me, still running, faster)"""
    P = C["SP"]
    if t < kk("COULD") - 0.05:
        v = t - C["T"]["off"]
        c = P["offcam"]
        M = cam(c[0], c[1], c[2], t, 0.4, 4.0)
        f = warp(gymm(), M) * np.array((0.92, 0.90, 0.94), np.float32)
        a, b = P["off0"], P["off1"]
        u = ease(min(1.0, v / 1.0))
        spot = (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u)
        f, o = it_gym(f, M, t, None, spot=spot, run=0.8, eyes=1.0, look_at=1.0, look=(0.6, 0.2), mouth=0.0)
        return bibon(f, o)
    v = t - kk("COULD")
    return runner_shot(t * 1.4, 0.12 + 0.05 * v, 0.15, bob=1.3)


def s_now(t):
    """now there's nine people again: the app: CHECK-INS TODAY 9, green this time; tile 10 still RUNNING"""
    v = t - C["T"]["now"]
    return gymapp(t, [(i + 1, -9) for i in range(10)], set(range(1, 11)), 9, check_col=(0.15, 0.65, 0.25), check_t=C["T"]["now"] + 0.15, z=1.04 + 0.03 * v, hi=10)


def s_num(t):
    """and I'm the one who can't stop: me on treadmill 10 at night, the gym empty and dark, the console glowing, bib 10 on my hoodie"""
    P = C["SP"]
    v = t - C["T"]["num"]
    f = runner_shot(t, 0.0 + 0.04 * v, 0.80, bob=1.0, key="numcam")
    bx, by, bs = P["kidbib"]
    M = cam(*P["numcam"], t, 0.3, 6.0)
    x, y, z = at(M, bx, by)
    k = ease((t - kk("CANT") + 0.1) / 0.2) if t >= kk("CANT") - 0.1 else 0.0
    if k > 0:
        f = over(f, layer(lambda c: bib(c, x, y, bs * z * (1.6 - 0.6 * k), "10", ang=-0.08, alpha=k)))
    return fz(f, 1.0 + punch(t, kk("CANT"), 0.05))


def s_D(t):
    """'Proud of you, champ. You never miss a day!' - Dad, grinning"""
    v = t - C["T"]["D"]
    f = gym_bg(12).copy()
    X, Y, s = C["SP"]["dadface"]
    m = float(C["dmouth"][min(len(C["dmouth"]) - 1, int(t * FPS_))])
    return who("D_smile").draw(f, X, Y, s * (1.06 + 0.04 * v), 0.012 * math.sin(t * 1.8), np.array(DAY, np.float32), mouth=max(0.3, m * 1.1), rest=0.3,
                               lid=blinkt(t, 2.2), wide=0.0)


def s_end(t):
    P = C["SP"]
    v = t - C["T"]["END"]
    c = P["endcam"]
    M = cam(c[0], c[1], c[2] + 0.02 * v, t, 0.3, 1.0)
    f = warp(gymm(), M)
    f, o = it_gym(f, M, t, "c_end", look_at=1.0, look=(0.0, 0.3), eyes=1.0, mouth=0.4 + 0.4 * abs(math.sin(t * 4.5)), run=0.6)
    f = bibon(f, o)
    return f * 0.62


ORDER_SHOTS = (("D", s_D), ("num", s_num), ("now", s_now), ("off", s_off), ("last", s_last), ("wasnt", s_wasnt), ("HUSS", s_attack), ("relax", s_relax),
               ("said", s_said), ("behind", s_behind), ("kept", s_kept), ("stop", s_stop), ("H1", s_run), ("free", s_free), ("dad", s_dad),
               ("itself", s_itself), ("nine", s_nine), ("all", s_all), ("count", s_count), ("stakes", s_stakes))


def shot(t):
    T = C["T"]
    if t >= T["END"] - 0.06:
        return s_end(t)
    for k, fn in ORDER_SHOTS:
        if t >= T[k] - 0.06:
            return fn(t)
    return s_hook(t)


# ---------------- words on screen ----------------
HOT = {"never", "last", "treadmill.", "treadmill", "stop.", "stop", "ten", "running.", "nine", "itself.", "free.", "huss", "behind", "taller", "mirror.",
       "see", "gym", "guy.", "kid", "off.", "couldn't.", "again.", "can't", "champ.", "day!"}
REDK = {"itself", "kept", "behind", "said", "wasnt", "last", "off", "num"}


def words(c, t):
    T = C["T"]
    nocap = False
    if t < T["stakes"] - 0.06:
        text(c, "IN THIS TOWN #23", W / 2, 150, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, max(0, (T["stakes"] - 0.06 - t) / 0.15)))
    if T["count"] - 0.06 <= t < T["nine"] - 0.06 and C.get("_count"):
        n = C["_count"]
        text(c, str(n), 880, 250 if t < T["all"] - 0.06 else 250, 200 if n < 10 else 240, YEL if n < 10 else RED, scale=1.0 + 0.15 * (n == 10))
    if T["nine"] - 0.06 <= t < T["itself"] - 0.06 and t >= kk("NINE") + 0.15:
        ring_(c, 540, C.get("_nine_y", 1465), 190, 1.0, (t - kk("NINE") - 0.15) / 0.25)
    if T["itself"] - 0.06 <= t < T["dad"] - 0.06 and t >= kk("ITSELF"):
        popt(c, "NOBODY ON IT", W / 2, 330, 110, RED, t, kk("ITSELF"), -0.04)
    if T["free"] - 0.06 <= t < T["H1"] - 0.06 and C.get("_free") and t >= kk("FREEW") - 0.1:
        fx, fy = C["_free"]
        arrow(c, fx + 230, fy - 330, fx + 40, fy - 60, (0.3, 0.95, 0.3))
        popt(c, "FREE", min(W - 170, fx + 300), fy - 400, 130, (0.3, 0.95, 0.3), t, kk("FREEW"), 0.06)
    for k, ht in enumerate(C["B1"]):
        a = t - ht
        if 0 <= a < 0.6 and T["H1"] - 0.06 <= t < T["stop"] - 0.06:
            px, py = ((230, 520), (850, 600), (300, 1240))[k]
            text(c, "HUSS", px, py, (120, 135, 150)[k], WHT, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.6 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    for k, ht in enumerate(C["B2"]):
        a = t - ht
        if 0 <= a < 0.7 and T["H2"] - 0.06 <= t < T["behind"] - 0.06:
            px, py = ((820, 480), (240, 620), (790, 1200))[k]
            text(c, "HUSS", px, py, (130, 150, 185)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(0.12, -0.10, 0.04)[k])
    if T["behind"] - 0.06 <= t < T["said"] - 0.06 and t >= kk("MIRW") + 0.25 and C.get("_win"):
        wx, wy = C["_win"]
        if 0 < wy < H:
            c.set_source_rgba(1, 0.2, 0.2, 0.95), c.set_line_width(9), c.set_dash([30, 18])
            c.move_to(wx - 260, wy), c.line_to(wx + 260, wy), c.stroke(), c.set_dash([])
            text(c, "MIRROR", wx - 110, wy - 50, 66, RED)
        if t >= kk("MIRW") + 0.4 and C.get("_ttop"):
            x, y = C["_ttop"]
            if 0 < y < H:
                c.set_source_rgba(1, 0.85, 0.1, 0.95), c.set_line_width(9), c.set_dash([30, 18])
                c.move_to(x - 240, y), c.line_to(x + 240, y), c.stroke(), c.set_dash([])
                text(c, "IT", min(W - 90, x + 290), y, 90, YEL)
    POPS = [(-270, -420, 150), (270, 400, 120), (-260, -480, 165), (250, 430, 140), (-250, -740, 170), (200, 760, 210)]
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.6 and T["HUSS"] <= t < kk("BLACK"):
            dx, dy, sz = POPS[k % 6]
            text(c, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15), alpha=1.0 if a < 0.4 else max(0, (0.6 - a) / 0.2))
    if kk("BLACK") <= t < T["wasnt"] - 0.06:
        nocap = True
    if t >= kk("EC") + 0.10:
        P_ = kk("EC")
        popt(c, "WOULD YOU GET ON", W / 2, 215, 104, YEL, t, P_ + 0.12, -0.02)
        popt(c, "THE LAST TREADMILL?", W / 2, 345, 96, YEL, t, P_ + 0.22, -0.02)
        popt(c, "YES", 270, 1640, 170, WHT, t, P_ + 0.55, -0.06)
        popt(c, "NO", 810, 1640, 170, RED, t, P_ + 0.70, 0.06)
        if t > P_ + 0.9:
            text(c, "IN THIS TOWN #23", W / 2, 1800, 60, WHT, alpha=min(1, (t - P_ - 0.9) / 0.2))
    elif not (T["HUSS"] <= t < T["wasnt"] - 0.05) and not nocap:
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
