"""In This Town #22 "Here": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~2.5 s.
crayons.py = THE NEW KID (a far-too-tall pupil made of purple wax crayons, scribbled white-wax eyes, a crayon grin that breaks open, a HELLO name
sticker) on balloon.py's skeleton; the attendance register and Leo's phone chat are drawn live in cairo; people.py = the kid / the teacher / Leo;
engine25.py = camera, grain, captions. NEW in frame 1: the classroom (CLASS_b, made locally), not the #13-#21 living room."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from people import Face, Talker
from tree import affine, paste, prem
from sweep import comp
from crayons import Cray, sticker, fly_crayon, PURP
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



# ================= #22: HERE =================
def kk(n):
    return C["K"][n]


def thing():
    return need("thing", lambda: Cray(IMG))


def stand(f, M, t, key, grade=None, out=None, spot=None, cut_y=None, **k):
    """the creature standing at picture point (gx, gy) (its feet), ht = height in picture heights (feet to the top of its head);
    cut_y = screen y below which it is hidden (it sits behind a desk)"""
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


def handup(x, hipy, s, t, k=1.0, side=1):
    """an arm raised straight up from the shoulder: (elbow, hand, turn) in screen px; k 0..1 = how far up"""
    shx, shy = x + side * 150 * s, hipy - 400 * s
    down = (x + side * 260 * s, hipy + 230 * s)
    up = (shx + side * 170 * s + 6 * s * math.sin(t * 2), shy - 520 * s)
    ex, ey = shx + side * (110 + 110 * k) * s, shy + (300 - 520 * k) * s
    hx, hy = down[0] + (up[0] - down[0]) * k, down[1] + (up[1] - down[1]) * k
    return (ex, ey, hx, hy, math.pi * k * (1 if side > 0 else -1) * 0.98)


def front_mask(n, d0, soft_=0.03):
    """things in picture n nearer than depth d0 (0..1, white = near), in picture space (plate resolution)"""
    def mk():
        d = cv2.imread(os.path.join(MSK, n + "_d.png"), 0)
        d = cv2.resize(d, (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        return np.clip((d - d0) / soft_, 0, 1)
    return need(f"fm_{n}{d0}", mk)


def occlude(f, base, M, d0, n="CLASS"):
    m = warp(front_mask(n, d0), M, cv2.BORDER_CONSTANT)[..., None]
    return f * (1 - m) + base * m


def classm():
    return need("classm", lambda: morning(pic("CLASS")))


def class_bg(blur=12, grade="morn"):
    return need("cbg_" + str(blur) + grade, lambda: (morning if grade == "morn" else warm)(warp(soft("CLASS", blur), matrix(0.5, 0.62, 1.45))))


# ---------------- the attendance register (sheet units 1000 x 1800) ----------------
NAMES = ["Ava", "Ben", "Chloe", "Dev", "Ella", "Finn", "Grace", "Hugo", "Isla", "Jack", "Kai", "Leo", "Maya", "Noah", "Omar", "Priya",
         "Quinn", "Ruby", "Sofia", "Theo", "Uma", "Vic", "Will", "Zane"]
ROW0, ROWH = 330, 54
BLUEPEN = (0.10, 0.18, 0.55)


def rowy(i):
    return ROW0 + i * ROWH


def regcam(cx, cy, z, t, rot=-0.03, a=1.0):
    hx, hy = a * (5 * math.sin(t * 1.7) + 3 * math.sin(t * 3.9)), a * (4 * math.cos(t * 1.3) + 3 * math.sin(t * 3.1))
    return (cx, cy, z, rot + a * 0.004 * math.sin(t * 1.1), hx, hy)


def reg_xy(cm, x, y):
    cx, cy, z, rot, dx, dy = cm
    u, v = (x - cx) * z, (y - cy) * z
    return 540 + dx + u * math.cos(rot) - v * math.sin(rot), 960 + dy + u * math.sin(rot) + v * math.cos(rot)


def tick(c, x, y, sz, col, k=1.0, lw=6.0):
    """a hand tick: short stroke down, long stroke up; k = how much of it is drawn"""
    p = [(x - sz * 0.45, y - sz * 0.05), (x - sz * 0.1, y + sz * 0.35), (x + sz * 0.55, y - sz * 0.5)]
    c.set_source_rgba(*col, 1), c.set_line_width(lw), c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_line_join(cairo.LINE_JOIN_ROUND)
    k = max(0.0, min(1.0, k))
    if k <= 0:
        return
    c.move_to(*p[0])
    if k < 0.35:
        u = k / 0.35
        c.line_to(p[0][0] + (p[1][0] - p[0][0]) * u, p[0][1] + (p[1][1] - p[0][1]) * u)
    else:
        u = (k - 0.35) / 0.65
        c.line_to(*p[1]), c.line_to(p[1][0] + (p[2][0] - p[1][0]) * u, p[1][1] + (p[2][1] - p[1][1]) * u)
    c.stroke()


def scrawl(c, x0, y, w, k=1.0, col=PURP, lw=11.0, seed=3):
    """an illegible crayon scrawl like a name in joined-up writing, drawn left to right by k"""
    r = np.random.default_rng(seed)
    n = 60
    c.set_source_rgba(*col, 0.95), c.set_line_width(lw), c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.new_path()
    for j in range(int(n * max(0.0, min(1.0, k))) + 1):
        u = j / n
        q = u * 2 * math.pi * 7.5
        amp = 10 + 16 * abs(math.sin(u * 5.3 + seed)) + (22 if 0.18 < u < 0.24 or 0.61 < u < 0.66 else 0)
        xx_ = x0 + w * u - (8 + 10 * abs(math.sin(u * 3.1))) * math.sin(q) + r.normal(0, 3)
        yy_ = y - 6 + amp * math.cos(q) + r.normal(0, 3) + 8 * math.sin(u * 2.2)
        (c.line_to if j else c.move_to)(xx_, yy_)
    c.stroke()


def register(f, t, cm, ticks=(), crayon_tick=0.0, row25=None, k25=1.0, me_arrow=True, glow=None, out=None, dark=1.0):
    """the clipboard on a desk. ticks = list of (row, k) pen ticks (rows 0..23); crayon_tick = how much of the purple tick on MY row (23) is drawn;
    row25 = None | 'scrawl' | 'me' (my face printed + ME in crayon); out gets screen points of rows"""
    bg = need("regbg", lambda: warp(soft("CLASS", 16), matrix(0.78, 0.66, 2.4)) * np.array((0.80, 0.82, 0.86), np.float32))
    f = bg.copy() * dark
    o = {} if out is None else out

    def fn(c):
        cx, cy, z, rot, dx, dy = cm
        c.save(), c.translate(540 + dx, 960 + dy), c.rotate(rot), c.scale(z, z), c.translate(-cx, -cy)
        # the board
        c.new_path(), c.rectangle(-40 + 14, -60 + 22, 1080, 1960), c.set_source_rgba(0, 0, 0, 0.35), c.fill()
        gb = cairo.LinearGradient(0, -60, 1000, 1900)
        gb.add_color_stop_rgba(0, 0.55, 0.38, 0.22, 1), gb.add_color_stop_rgba(1, 0.42, 0.27, 0.15, 1)
        c.new_path(), c.rectangle(-40, -60, 1080, 1960), c.set_source(gb), c.fill()
        # the sheet
        c.new_path(), c.rectangle(0, 40, 1000, 1800), c.set_source_rgba(0.98, 0.98, 0.96, 1), c.fill()
        c.set_source_rgba(0.75, 0.82, 0.95, 1), c.set_line_width(2)
        for i in range(26):
            c.move_to(0, rowy(i) - ROWH / 2), c.line_to(1000, rowy(i) - ROWH / 2), c.stroke()
        c.set_source_rgba(0.95, 0.55, 0.55, 1), c.move_to(110, 40), c.line_to(110, 1840), c.stroke()
        c.move_to(800, ROW0 - ROWH / 2), c.line_to(800, rowy(25) - ROWH / 2), c.stroke()
        # the clip
        cg = cairo.LinearGradient(350, 0, 650, 0)
        cg.add_color_stop_rgba(0, 0.55, 0.57, 0.60, 1), cg.add_color_stop_rgba(0.5, 0.92, 0.93, 0.95, 1), cg.add_color_stop_rgba(1, 0.50, 0.52, 0.55, 1)
        c.new_path(), c.rectangle(330, -40, 340, 120), c.set_source(cg), c.fill_preserve(), c.set_source_rgba(0.2, 0.2, 0.22, 1), c.set_line_width(4), c.stroke()
        c.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(64), c.set_source_rgba(0.1, 0.1, 0.12, 1), c.move_to(60, 200), c.show_text("ATTENDANCE")
        c.set_font_size(36), c.set_source_rgba(0.35, 0.35, 0.4, 1), c.move_to(60, 255), c.show_text("FIRST DAY BACK")
        c.set_font_size(34), c.move_to(805, 255), c.show_text("HERE")
        for i, nm in enumerate(NAMES):
            y = rowy(i)
            c.set_font_size(32), c.set_source_rgba(0.45, 0.45, 0.5, 1), c.move_to(40, y + 11), c.show_text(str(i + 1))
            c.set_font_size(38), c.set_source_rgba(0.08, 0.08, 0.10, 1), c.move_to(140, y + 13), c.show_text(nm)
            o[i] = reg_xy(cm, 870, y)
        c.set_font_size(32), c.set_source_rgba(0.45, 0.45, 0.5, 1), c.move_to(40, rowy(24) + 11), c.show_text("25")
        o[24] = reg_xy(cm, 870, rowy(24))
        o["name25"] = reg_xy(cm, 330, rowy(24))
        if me_arrow:   # my row: a red pen arrow
            c.set_source_rgba(0.85, 0.1, 0.1, 1), c.set_line_width(6), c.set_line_cap(cairo.LINE_CAP_ROUND)
            y = rowy(23)
            c.move_to(560, y), c.line_to(330, y), c.move_to(370, y - 22), c.line_to(330, y), c.line_to(370, y + 22), c.stroke()
            c.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            c.set_font_size(60), c.move_to(580, y + 20), c.show_text("ME")
        for (i, k) in ticks:
            tick(c, 885, rowy(i), 40, BLUEPEN, k, 6)
        if crayon_tick > 0:
            tick(c, 885, rowy(23), 52, PURP, crayon_tick, 13)
        if row25 == "scrawl":
            scrawl(c, 150, rowy(24), 560, k25)
        elif row25 == "me":
            c.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            c.set_font_size(78)
            c.save(), c.rectangle(0, rowy(24) - 60, 150 + 600 * k25, 120), c.clip()
            c.move_to(330, rowy(24) + 26), c.text_path("ME"), c.set_source_rgba(*PURP, 1), c.set_line_width(3), c.stroke_preserve(), c.fill()
            c.restore()
        c.restore()
    f = over(f, layer(fn))
    if row25 == "me":   # my school photo stapled on row 25
        x, y = reg_xy(cm, 220, rowy(24) - 4)
        f = photo(f, x, y, 150 * cm[2], -0.08 + cm[3])
    return f


def photo(f, x, y, sz, ang, k=1.0):
    """my face as a little school photo (white border), stapled to the register"""
    im = need("kidphoto", lambda: imread(IMG, "K_talk")[230:830, 130:640].astype(np.float32))
    w_ = sz
    h_ = sz * im.shape[0] / im.shape[1]
    s_ = w_ / im.shape[1]
    Mx = cv2.getRotationMatrix2D((im.shape[1] / 2, im.shape[0] / 2), -math.degrees(ang), s_)
    Mx[0, 2] += x - im.shape[1] / 2
    Mx[1, 2] += y - im.shape[0] / 2
    pad = np.full((int(im.shape[0] * 1.12), int(im.shape[1] * 1.12), 3), 250, np.float32)
    oy, ox = (pad.shape[0] - im.shape[0]) // 2, (pad.shape[1] - im.shape[1]) // 2
    pad[oy:oy + im.shape[0], ox:ox + im.shape[1]] = im
    Mp = cv2.getRotationMatrix2D((pad.shape[1] / 2, pad.shape[0] / 2), -math.degrees(ang), s_)
    Mp[0, 2] += x - pad.shape[1] / 2
    Mp[1, 2] += y - pad.shape[0] / 2
    vv = cv2.warpAffine(pad, Mp, (W, H))
    m = cv2.warpAffine(np.ones(pad.shape[:2], np.float32), Mp, (W, H))
    m = cv2.GaussianBlur(m, (0, 0), 1.0)[..., None] * k
    return f * (1 - m) + vv * m


# ---------------- Leo's phone chat ----------------
def chat(f, t, msgs, cx=540, cy=900, z=1.0, tilt=0.0, dark=0.0):
    """a phone held up over the blurred classroom: Leo's chat; msgs = [(text, appear_time, red)]"""
    f = class_bg(14).copy() * (0.85 - 0.35 * dark)

    def fn(c):
        c.save(), c.translate(cx, cy), c.rotate(tilt), c.scale(z, z)
        bw, bh, r = 700, 1300, 80
        c.new_path()
        c.arc(-bw / 2 + r, -bh / 2 + r, r, math.pi, 1.5 * math.pi), c.arc(bw / 2 - r, -bh / 2 + r, r, 1.5 * math.pi, 0)
        c.arc(bw / 2 - r, bh / 2 - r, r, 0, 0.5 * math.pi), c.arc(-bw / 2 + r, bh / 2 - r, r, 0.5 * math.pi, math.pi), c.close_path()
        c.set_source_rgba(0, 0, 0, 0.4), c.save(), c.translate(16, 24), c.fill_preserve(), c.restore()
        c.set_source_rgba(0.06, 0.06, 0.07, 1), c.fill()
        sw_, sh_ = 640, 1230
        c.new_path(), c.rectangle(-sw_ / 2, -sh_ / 2, sw_, sh_), c.set_source_rgba(0.95 - 0.4 * dark, 0.95 - 0.4 * dark, 0.97 - 0.4 * dark, 1), c.fill()
        c.new_path(), c.rectangle(-sw_ / 2, -sh_ / 2, sw_, 170), c.set_source_rgba(0.88 - 0.3 * dark, 0.88 - 0.3 * dark, 0.91 - 0.3 * dark, 1), c.fill()
        c.new_path(), c.arc(-sw_ / 2 + 90, -sh_ / 2 + 95, 46, 0, 2 * math.pi), c.set_source_rgba(0.35, 0.65, 0.35, 1), c.fill()
        c.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(52), c.set_source_rgba(1, 1, 1, 1)
        e = c.text_extents("L")
        c.move_to(-sw_ / 2 + 90 - e[4] / 2 - e[0], -sh_ / 2 + 95 + e[3] / 2), c.show_text("L")
        c.set_font_size(50), c.set_source_rgba(0.08, 0.08, 0.1, 1), c.move_to(-sw_ / 2 + 160, -sh_ / 2 + 112), c.show_text("Leo")
        c.rectangle(-60, -sh_ / 2 + 10, 120, 28), c.set_source_rgba(0, 0, 0, 1), c.fill()
        y = -sh_ / 2 + 280
        for txt, t0, red in msgs:
            a = t - t0
            if a < 0:
                continue
            k = back(min(1.0, a / 0.14))
            c.set_font_size(78 if red else 60)
            lines_ = txt.split("\n")
            wmax = max(c.text_extents(l)[4] for l in lines_)
            bh_ = 44 + (88 if red else 72) * len(lines_)
            x0 = -sw_ / 2 + 36
            c.save(), c.translate(x0, y + bh_ / 2), c.scale(k, k), c.translate(-x0, -(y + bh_ / 2))
            rr = 36
            c.new_path()
            c.arc(x0 + rr, y + rr, rr, math.pi, 1.5 * math.pi), c.arc(x0 + wmax + 60 - rr, y + rr, rr, 1.5 * math.pi, 0)
            c.arc(x0 + wmax + 60 - rr, y + bh_ - rr, rr, 0, 0.5 * math.pi), c.line_to(x0, y + bh_), c.close_path()
            c.set_source_rgba(*((0.86, 0.12, 0.14) if red else (0.80, 0.81, 0.85)), 1), c.fill()
            c.set_source_rgba(*((1, 1, 1) if red else (0.06, 0.06, 0.08)), 1)
            for j, l in enumerate(lines_):
                c.move_to(x0 + 30, y + (96 if red else 80) + (88 if red else 72) * j), c.show_text(l)
            c.restore()
            y += bh_ + 34
        c.restore()
    f = over(f, layer(fn))
    return f


# ---------------- the shots ----------------
def it_hook(f, M, t, key="c_hook", up=1.0, **k):
    g = thing()
    gx, gy, ht = C["SP"][key]
    x, y, z = at(M, gx, gy)
    s = ht * SH * z / g.Htot
    hipy = y - g.Lg * s
    k.setdefault("armR", handup(x, hipy, s, t, up, 1))
    return stand(f, M, t, key, **k)


def s_hook(t):
    """frame 1: the bright classroom (mint walls, warm wood, sunlight), THE NEW KID stands whole in the centre aisle with its hand up; the kid in
    front talking; punch to its head on 'friend'"""
    P = C["SP"]
    cx, cy, z = P["hook"]
    z += 0.04 * ease(t / 3.0)
    Kt = kk("FRIEND")
    u = ease((t - Kt) / 0.14) if t >= Kt else 0.0
    if u:
        c2 = P["hook2"]
        z, cx, cy = z + (c2[2] - z) * u + 0.05 * (t - Kt), cx + (c2[0] - cx) * u, cy + (c2[1] - cy) * u
    M = cam(cx, cy, z, t, 0.6, 0.0)
    f = warp(classm(), M)
    eyes = 0.1 + 0.9 * ease((t - kk("EYE0")) / 0.15)
    wave_ = 1.0 - 0.06 * math.sin(t * 5)
    f, o = it_hook(f, M, t, "c_hook", wave_, eyes=eyes, look_at=1.0, look=(0.0, 0.25), lean=0.01 * math.sin(t * 1.3), mouth=0.0,
                   head_ang=0.06 * math.sin(t * 1.1))
    f = sat(f, *P["hookg"])
    if t < Kt + 0.10:
        k_ = P["kid"]
        f = kid(f, k_[0] - 1000 * ease((t - Kt + 0.02) / 0.12), k_[1], k_[2], t, wide=0.4)
    return f


def s_stakes(t):
    """because then, something answers for you: the register, my row; a long purple crayon hand comes in and ticks MY box"""
    v = t - C["T"]["stakes"]
    cm = regcam(500, rowy(19), 1.0 + 0.05 * v, t)
    k = (t - kk("TICK") + 0.15) / 0.35
    f = register(f=None, t=t, cm=cm, ticks=[(i, 1.0) for i in range(11)], crayon_tick=max(0.0, k))
    g = thing()
    if t >= kk("TICK") - 0.45:   # the hand: fingertips at the tick
        q = ease((t - kk("TICK") + 0.45) / 0.3)
        x, y = reg_xy(cm, 885, rowy(23))
        kx = 52 * cm[2] * (-0.45 + min(1.0, max(0.0, k)) * 1.0)
        L = np.zeros((H, W, 4), np.float32)
        Gr = np.array(C["SP"]["itg"], np.float32)
        hs = 1.45
        tipx, tipy = x + kx + 10, y + 10
        ang = 0.30
        wx, wy = tipx + 376 * hs * math.sin(ang), tipy - 376 * hs * math.cos(ang) - 700 * (1 - q)
        el = (wx + 330, wy - 380)
        a1 = g.seg(L, (wx + 420, -400), el, hs, 0.95, Gr)
        a2 = g.seg(L, el, (wx, wy), hs, 0.9, Gr)
        g.bulb(L, el, hs, (a1 + a2) / 2, Gr, 0.9)
        g.sprite(L, "hand", g.J["hand"]["wrist"], wx, wy, hs, hs, ang, Gr)
        f = comp(f, L, None, None, 1.0)
    return fz(f, 1.0 + punch(t, kk("TICK") + 0.1, 0.04))


def s_count(t):
    """there's twenty-four of us in class: the register scrolls down, a blue tick lands on every row, a big counter runs 1..24"""
    v = t - C["T"]["count"]
    d = C["END"]["count"] - C["T"]["count"]
    yc = rowy(2) + (rowy(21) - rowy(2)) * ease(min(1.0, v / max(0.3, d)))
    cm = regcam(470, yc, 1.18, t)
    n = sum(1 for x in kk("NUMS") if t >= x)
    ticks = [(i, min(1.0, (t - kk("NUMS")[i]) / 0.08)) for i in range(n)]
    C["_count"] = n
    return register(None, t, cm, ticks=ticks, crayon_tick=1.0)


def face_shot(n, sp, t, mouth, scale=1.0, grade=DAY, wide=0.0, lid=None, bob=0.0, dark=1.0, rest=0.25):
    f = class_bg(12).copy() * dark
    X, Y, s = C["SP"][sp]
    m = float(mouth[min(len(mouth) - 1, int(t * FPS_))]) if mouth is not None else 0.0
    return who(n).draw(f, X, Y - bob * abs(math.sin(t * 7)), s * scale, 0.012 * math.sin(t * 1.8), np.array(grade, np.float32), mouth=max(rest, m * 1.1),
                       rest=rest, lid=blinkt(t, 2.2) if lid is None else lid, wide=wide)


def s_names(t):
    """on the first day back (the bell), the teacher read twenty-five names: the teacher reading"""
    v = t - C["T"]["names"]
    f = face_shot("T_talk", "tface", t, None, 1.04 + 0.04 * v, lid=0.55 + 0.1 * math.sin(t * 2), rest=0.22)
    return fz(f, 1.0 + punch(t, kk("N25"), 0.05))


def s_nobody(t):
    """nobody knew the last one: row 25, a purple crayon scrawl nobody can read"""
    v = t - C["T"]["nobody"]
    cm = regcam(440, rowy(23) + 10, 1.6 + 0.08 * v, t)
    o = {}
    f = register(None, t, cm, ticks=[(i, 1.0) for i in range(24)], crayon_tick=1.0, row25="scrawl", k25=min(1.0, 0.3 + v / 0.6), out=o, me_arrow=False)
    C["_nb"] = o
    return f


def s_leo(t):
    """and Leo, my best friend, was late again: his messages pop up"""
    v = t - C["T"]["leo"]
    return chat(None, t, [("running late again", kk("MSG1"), False), ("say HERE for me pls", kk("MSG2"), False)], z=1.0 + 0.03 * v)


def s_T1(t):
    v = t - C["T"]["T1"]
    return face_shot("T_talk", "tface", t, C["tmouth"], 1.08 + 0.04 * v, rest=0.22)


def s_said(t):
    """so I said, here: me, quick; a punch on 'here'"""
    v = t - C["T"]["said"]
    f = class_bg(12).copy()
    k_ = C["SP"]["kidface"]
    f = kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t, wide=0.1)
    return fz(f, 1.0 + punch(t, kk("HERE"), 0.05))


def s_T2(t):
    v = t - C["T"]["T2"]
    return face_shot("T_talk", "tface", t, C["tmouth"], 1.10 + 0.05 * v, wide=0.25, rest=0.22)


def it_seat(f, M, t, key="c_seat", up=0.0, **k):
    """the creature sitting behind a desk (hidden below the desk top), maybe with its hand up"""
    P = C["SP"]
    g = thing()
    gx, gy, ht = P[key]
    x, y, z = at(M, gx, gy)
    s = ht * SH * z / g.Htot
    hipy = y - g.Lg * s
    _, cut_y, _ = at(M, gx, P["desk_top"])
    if up > 0:   # the arm nearer the middle of the picture goes up
        k.setdefault("armL", handup(x, hipy, s, t, up, -1))
    k.setdefault("armL", (x - 200 * s, hipy - 160 * s, x - 120 * s, hipy + 20 * s))
    k.setdefault("armR", (x + 200 * s, hipy - 160 * s, x + 120 * s, hipy + 20 * s))
    k.setdefault("legs", ((x - 120 * s, hipy - 260 * s, x - 150 * s, y), (x + 120 * s, hipy - 260 * s, x + 150 * s, y)))
    return stand(f, M, t, key, cut_y=cut_y, **k)


def seat_cam(t, z_add=0.0, key="seatcam", a=0.4, seed=5.0):
    c = C["SP"][key]
    return cam(c[0], c[1], c[2] + z_add, t, a, seed)


def s_V(t):
    """'Here.' - from the back row: THE NEW KID sitting at a desk, its long arm straight up; in my voice"""
    v = t - C["T"]["V"]
    M = seat_cam(t, 0.04 * v, a=0.7, seed=6.0)
    base = warp(classm(), M)
    up = ease(v / 0.2)
    m = float(C["vmouth"][min(len(C["vmouth"]) - 1, int(t * FPS_))])
    f, o = it_seat(base.copy(), M, t, up=up, eyes=1.0, look_at=1.0, look=(0.0, 0.25), mouth=0.15 + 0.6 * m, grin=0.6)
    f = occlude(f, base, M, C["SP"]["d_seat"])
    f = f * np.array((0.92, 0.88, 0.88), np.float32)
    sx, sy = shake(t, 9 * pulse(t, [C["T"]["V"]], 0.04, 0.05, 0.35))
    return fz(f, 1.0 + punch(t, C["T"]["V"], 0.06), sx, sy)


def s_voice(t):
    """it came from the back row (me, frozen) / in my voice (its face, close: it smiles with my word)"""
    v = t - C["T"]["voice"]
    if t < kk("MYV") - 0.04:
        f = class_bg(12).copy() * np.array((0.9, 0.88, 0.9), np.float32)
        k_ = C["SP"]["kidface"]
        return kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t, wide=0.8)
    u = t - kk("MYV")
    M = seat_cam(t, 0.9 + 0.1 * u, "facecam", 0.5, 7.0)
    base = warp(classm(), M) * np.array((0.86, 0.84, 0.86), np.float32)
    f, _ = it_seat(base.copy(), M, t, eyes=1.0, look_at=1.0, look=(0.0, 0.3), mouth=0.0, grin=1.0, head_ang=-0.05)
    return f


def s_snore(t):
    """the slow huss: close on it at its desk; it breathes (its whole body swells); on the third its eyes snap wide"""
    v = t - C["T"]["H1"]
    k = pulse(t, C["B1"], 0.16, 0.05, 0.40)
    M = seat_cam(t, 0.55 + 0.05 * v + 0.03 * k, "facecam", 0.3, 8.0)
    base = warp(classm(), M) * np.array((0.80, 0.78, 0.82), np.float32)
    e = 0.15 if t < kk("EYES1") else ease((t - kk("EYES1")) / 0.12)
    f, _ = it_seat(base.copy(), M, t, eyes=e, look_at=1.0, look=(0.0, 0.3), mouth=0.0, breath=k * 1.6, swell=0.04 * k, wide=0.5 * (e > 0.5))
    return f


def s_desk(t):
    """it was sitting at the last desk (the class: it sits among the empty desks) / taller than the windows (tilt up: WINDOWS line, IT line)"""
    P = C["SP"]
    v = t - C["T"]["desk"]
    cx, cy, z = P["deskcam"]
    k = ease((t - kk("DOORW") + 0.3) / 0.6) if t >= kk("DOORW") - 0.3 else 0.0
    M = cam(cx, cy - P["tilt"] * k, z + 0.03 * v, t, 0.4, 5.0)
    base = warp(classm(), M)
    o = {}
    f, o = it_seat(base.copy(), M, t, eyes=1.0, look_at=1.0, look=(0.0, 0.3), mouth=0.0, out=o)
    f = occlude(f, base, M, P["d_seat"])
    wx, wy, _ = at(M, *P["wintop"])
    C["_win"] = (wx, wy)
    C["_ttop"] = o.get("top")
    return f * np.array((0.95, 0.93, 0.95), np.float32)


def s_text(t):
    """Leo texted, don't let it see you: a third message, red"""
    v = t - C["T"]["text"]
    return chat(None, t, [("running late again", -9, False), ("say HERE for me pls", -9, False), ("DONT LET IT\nSEE YOU", kk("MSG3"), True)],
                z=1.04 + 0.03 * v, tilt=0.02 * math.sin(t * 11), dark=0.3)


def s_relax(t):
    """I said, relax. (me) It's just the new kid. (its head turns from the board to us, the eyes open)"""
    v = t - C["T"]["relax"]
    if t >= kk("JUST") - 0.04:
        u = t - kk("JUST")
        M = seat_cam(t, 0.75 + 0.08 * u, "facecam", 0.4, 9.0)
        base = warp(classm(), M) * np.array((0.78, 0.76, 0.80), np.float32)
        e = ease((u - 0.15) / 0.25)
        lk = -0.9 + 0.9 * ease(u / 0.35)
        f, _ = it_seat(base.copy(), M, t, eyes=max(0.1, e), look_at=1.0, look=(lk, 0.3 * e), mouth=0.0, head_ang=0.35 * (1 - ease(u / 0.35)))
        return f
    f = class_bg(12).copy()
    k_ = C["SP"]["kidface"]
    return kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t, wide=0.1)


FLY = [(-0.3, 0.2), (1.2, 0.35), (-0.2, 0.75), (1.25, 0.8), (0.1, -0.2), (0.9, 1.15)]
FCOL = [(0.50, 0.16, 0.86), (0.90, 0.12, 0.66), (0.40, 0.10, 0.72), (1.00, 0.36, 0.74), (0.62, 0.28, 0.95), (0.30, 0.24, 0.92)]


def s_attack(t):
    """fast huss x6: it stands up out of the desk, the class goes dim, its face comes at the camera on every huss, the grin breaks open;
    crayons fly past us; black"""
    P = C["SP"]
    H_ = C["HUSS"]
    if t >= kk("BLACK"):
        return np.zeros((H, W, 3), np.float32)
    n = sum(1 for h in H_ if t >= h - 0.02)
    k = pulse(t, H_, 0.05, 0.04, 0.25)
    c = P["attackcam"]
    M = cam(c[0], c[1], c[2] + 0.04 * n, t, 0.8, 7.0)
    f = night(warp(classm(), M), 0.75)
    hh = 2600 + 520 * n + 300 * k
    f, _ = standh(f, 540 + 8 * math.sin(t * 13), 760 + 40 * n, hh, t, eyes=1.0, look_at=1.0, look=(0.0, 0.1), mouth=min(1.2, 0.2 * n + 0.3 * k), wide=0.6,
                  lean=0.03 * math.sin(t * 7))

    def fn(cc):
        for j, h_ in enumerate(H_):
            a = t - h_
            if 0 <= a < 0.45:
                x0, y0 = FLY[j % len(FLY)]
                q = a / 0.45
                x = (0.5 + (x0 - 0.5) * q) * W
                y = (0.5 + (y0 - 0.5) * q) * H
                fly_crayon(cc, x, y, 120 + 700 * q * q, 26 + 150 * q * q, (j - 2.5) * 0.5 + 4 * q, FCOL[j % 6])
    f = over(f, layer(fn))
    sx, sy = shake(t, 10 * k + 2 * n)
    return fz(f, 1.0 + 0.03 * k, sx, sy)


def it_close_sticker(t, name, reveal, z0, z1, d, eyes=0.05, mouth=0.0, grin=1.0, wide=0.0):
    """very close on the HELLO sticker on its chest in the dim classroom, the camera pulling back from z0 to z1 over d seconds"""
    P = C["SP"]
    v = t - C["T"]["kid"]
    c = P["allcam"]
    M = cam(c[0], c[1], c[2], t, 0.3, 8.0)
    f = night(warp(classm(), M), 0.85)
    o = {}
    f, o = it_hook(f, M, t, "c_all", 0.0, out=o, eyes=eyes, look_at=1.0, look=(0.0, 0.2), mouth=mouth, grin=grin, wide=wide)
    g = thing()
    x, y, s = g.tag_at(o)
    f = over(f, layer(lambda cc: sticker(cc, x, y, s, name, reveal=reveal)))
    return f, (x, y, s)


def s_kid(t):
    """it wasn't the new kid: very close on its sticker: HELLO my name is ???"""
    v = t - C["T"]["kid"]
    d = C["END"]["kid"] - C["T"]["kid"] + 0.12
    f, (x, y, s) = it_close_sticker(t, "???", 1.0, 3.0, 2.2, d)
    z = 3.0 - 0.8 * ease(v / d)
    Mz = cv2.getRotationMatrix2D((x, y), 0, z)
    Mz[0, 2] += W / 2 - x
    Mz[1, 2] += H * 0.45 - y
    return cv2.warpAffine(f, Mz, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def s_me(t):
    """it was the new me: the sticker writes itself ME, then pull back to the whole thing: eyes open, the grin breaks open"""
    v = t - C["T"]["me"]
    a = t - kk("MEW")
    rv = ease((t - kk("MEW") + 0.35) / 0.35)
    e = ease(a / 0.15) if a > 0 else 0.05
    f, (x, y, s) = it_close_sticker(t, "ME" if rv > 0 else "???", rv if rv > 0 else 1.0, 2.2, 1.0, 0.5, eyes=max(0.05, e), mouth=0.6 * e, wide=0.4 * e)
    if a < 0:
        z = 2.2
    else:
        z = 2.2 - 1.2 * ease(a / 0.45)
    Mz = cv2.getRotationMatrix2D((x, y), 0, z)
    Mz[0, 2] += (W / 2 - x) * (z - 1) / 1.2
    Mz[1, 2] += (H * 0.45 - y) * (z - 1) / 1.2
    f = cv2.warpAffine(f, Mz, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    sx, sy = shake(t, 6 * pulse(t, [kk("MEW")], 0.04, 0.05, 0.4))
    return fz(f, 1.0 + punch(t, kk("MEW"), 0.05), sx, sy)


def s_still(t):
    """now there's still twenty-four of us: the register again, every row ticked, the counter back at 24 (row 25 empty)"""
    v = t - C["T"]["still"]
    d = C["END"]["still"] - C["T"]["still"]
    yc = rowy(4) + (rowy(22) - rowy(4)) * ease(min(1.0, v / max(0.3, d)))
    cm = regcam(470, yc, 1.18, t, 0.03)
    n = sum(1 for x in kk("STILLS") if t >= x)
    C["_count"] = n
    return register(None, t, cm, ticks=[(i, min(1.0, (t - kk("STILLS")[i]) / 0.08)) for i in range(min(n, 23))], crayon_tick=1.0 if n >= 24 else 0.0,
                    me_arrow=False)


def s_num(t):
    """and I'm number twenty-five: row 25 - my school photo stapled on, ME in purple crayon, ringed"""
    v = t - C["T"]["num"]
    cm = regcam(440, rowy(23) + 10, 1.6 + 0.08 * v, t)
    o = {}
    f = register(None, t, cm, ticks=[(i, 1.0) for i in range(23)], crayon_tick=1.0, me_arrow=False,
                 row25="me" if t >= kk("NUMW") - 0.25 else "scrawl", k25=min(1.0, max(0.0, (t - kk("NUMW") + 0.25) / 0.3)), out=o)
    C["_num"] = o
    return fz(f, 1.0 + punch(t, kk("NUMW"), 0.05))


def s_L(t):
    """'Yo, did anyone say here for me?' - Leo, out of breath, just in"""
    v = t - C["T"]["L"]
    return face_shot("L_talk", "lface", t, C["lmouth"], 1.06 + 0.05 * v, bob=10, rest=0.3)


def s_end(t):
    P = C["SP"]
    v = t - C["T"]["END"]
    c = P["endcam"]
    M = cam(c[0], c[1], c[2] + 0.02 * v, t, 0.3, 1.0)
    f = warp(classm(), M)
    f, o = it_hook(f, M, t, "c_end", 1.0 - 0.06 * math.sin(t * 5), look_at=1.0, look=(0.0, 0.3), eyes=1.0, mouth=0.5 + 0.3 * math.sin(t * 3))
    return f * 0.62


ORDER_SHOTS = (("L", s_L), ("num", s_num), ("still", s_still), ("me", s_me), ("kid", s_kid), ("HUSS", s_attack), ("relax", s_relax),
               ("text", s_text), ("desk", s_desk), ("H1", s_snore), ("voice", s_voice), ("V", s_V), ("T2", s_T2), ("said", s_said), ("T1", s_T1),
               ("leo", s_leo), ("nobody", s_nobody), ("names", s_names), ("count", s_count), ("stakes", s_stakes))


def shot(t):
    T = C["T"]
    if t >= T["END"] - 0.06:
        return s_end(t)
    for k, fn in ORDER_SHOTS:
        if t >= T[k] - 0.06:
            return fn(t)
    return s_hook(t)


# ---------------- words on screen ----------------
HOT = {"never", "answer", "roll", "call", "friend", "friend.", "answers", "twenty-four", "twenty-five", "names", "nobody", "last", "late",
       "here", "here.", "back", "voice", "desk", "taller", "windows", "see", "new", "kid", "me", "me.", "still", "number", "leo"}
REDK = {"nobody", "V", "voice", "desk", "door", "text", "kid", "me", "num"}


def words(c, t):
    T = C["T"]
    nocap = False
    if t < T["stakes"] - 0.06:
        text(c, "IN THIS TOWN #22", W / 2, 150, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, max(0, (T["stakes"] - 0.06 - t) / 0.15)))
    if (T["count"] - 0.06 <= t < T["names"] - 0.06 or T["still"] - 0.06 <= t < T["num"] - 0.06) and C.get("_count"):
        n = C["_count"]
        text(c, str(n), 880, 250, 200 if n < 24 else 240, YEL if n < 24 else RED, scale=1.0 + 0.15 * (n == 24))
    if T["names"] - 0.06 <= t < T["nobody"] - 0.06 and t >= kk("N25"):
        popt(c, "25 NAMES", W / 2, 360, 150, RED, t, kk("N25"), -0.05)
    if T["nobody"] - 0.06 <= t < T["leo"] - 0.06 and C.get("_nb"):
        x, y = C["_nb"]["name25"]
        if t >= kk("Q25"):
            ring_(c, x + 90, y - 20, 300, 1.0, (t - kk("Q25")) / 0.25)
            popt(c, "?", min(W - 120, x + 380), y - 250, 230, RED, t, kk("Q25") + 0.15, 0.1)
    for k, ht in enumerate(C["B1"]):
        a = t - ht
        if 0 <= a < 0.7 and T["H1"] - 0.06 <= t < T["desk"] - 0.06:
            px, py = ((210, 520), (870, 600), (290, 1240))[k]
            text(c, "HUSS", px, py, (130, 150, 185)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    if T["desk"] - 0.06 <= t < T["text"] - 0.06 and t >= kk("DOORW") - 0.1 and C.get("_win"):
        wx, wy = C["_win"]
        if 0 < wy < H:
            c.set_source_rgba(1, 0.2, 0.2, 0.95), c.set_line_width(9), c.set_dash([30, 18])
            c.move_to(wx - 260, wy), c.line_to(wx + 260, wy), c.stroke(), c.set_dash([])
            text(c, "WINDOWS", wx - 120, wy - 50, 66, RED)
        if t >= kk("DOORW") + 0.15 and C.get("_ttop"):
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
    if kk("BLACK") <= t < T["kid"] - 0.06:
        nocap = True
    if T["num"] - 0.06 <= t < T["L"] - 0.06 and C.get("_num") and t >= kk("NUMW") + 0.25:
        x, y = C["_num"]["name25"]
        ring_(c, x - 40, y, 300, 1.0, (t - kk("NUMW") - 0.25) / 0.25)
    if t >= kk("EC") + 0.10:
        P_ = kk("EC")
        popt(c, "DO YOU SAY HERE", W / 2, 215, 108, YEL, t, P_ + 0.12, -0.02)
        popt(c, "FOR YOUR FRIENDS?", W / 2, 345, 100, YEL, t, P_ + 0.22, -0.02)
        popt(c, "YES", 270, 1640, 170, WHT, t, P_ + 0.55, -0.06)
        popt(c, "NO", 810, 1640, 170, RED, t, P_ + 0.70, 0.06)
        if t > P_ + 0.9:
            text(c, "IN THIS TOWN #22", W / 2, 1800, 60, WHT, alpha=min(1, (t - P_ - 0.9) / 0.2))
    elif not (T["HUSS"] <= t < T["kid"] - 0.05) and not nocap:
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
