"""In This Town #21 "The Fifth Note": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~2.5 s.
notes.py = THE FIFTH NOTE (a far-too-tall person made of electric-blue sticky notes, yellow-note eyes, a marker grin that tears open) on balloon.py's
skeleton; pads.py = sticky notes drawn live (the family's resolutions on the fridge, the notes that land on Dad and on me, the fifth one);
people.py = the kid / Mom / Dad; engine25.py = camera, grain, captions. The living room and family pictures are #13-#20's; the kitchen is new (KIT)."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from people import Face
from tree import affine, paste, prem
from sweep import comp
from notes import Note
from pads import snote, marker_eye, YEL, BLUE, PINK, LIME, ORNG, INK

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




# ================= #21: THE FIFTH NOTE =================
def kk(n):
    return C["K"][n]


def thing():
    return need("thing", lambda: Note(IMG))


def stand(f, M, t, key, grade=None, out=None, spot=None, **k):
    """the creature standing at picture point (gx, gy) (its feet), ht = height in picture heights (feet to the top of its head)"""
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
    f = shadow(f, x, y, 0.16 * h, 0.018 * h, 0.35)
    f = g.draw(f, x, y, h, grade=grade, out=o, t=t, **k)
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


# ---------------- the fridge and its notes ----------------
FAM = [("DAD", "DAD:\nMORE TIME\nW/ FAMILY", YEL, -0.06), ("MOM", "MOM:\nLESS\nCLUTTER", PINK, 0.05), ("SIS", "SIS:\nGET A\nPUPPY", LIME, 0.04),
       ("ME", "ME:\nBE\nBRAVER", ORNG, -0.05)]
FIFTH_TXT = "JOIN A\nFAMILY"


def kitm():
    return need("kitm", lambda: morning(pic("KIT")))


def door_pt(M, u, v):
    """a point on the fridge door: u, v in 0..1 of the door rectangle (picture fractions in SP['door'])"""
    x0, y0, x1, y1 = C["SP"]["door"]
    return at(M, x0 + (x1 - x0) * u, y0 + (y1 - y0) * v)


def kidnote(f, x, y, sz, ang, k=1.0):
    """the kid's face printed on a sticky note (the end: I'm the fifth note)"""
    im = need("kidcrop", lambda: imread(IMG, "K_talk")[250:830, 140:620].astype(np.float32))
    lum = im.mean(2, keepdims=True)
    q = np.clip((lum + (im - lum) * 0.85) / 255 * 1.18 + 0.04, 0, 1)
    paper = np.array(YEL[::-1], np.float32) ** 0.45
    q = np.clip(q * paper * 255, 0, 255)
    inner = sz * 0.80
    s = inner / q.shape[1]
    Mx = cv2.getRotationMatrix2D((q.shape[1] / 2, q.shape[0] / 2), -math.degrees(ang), s)
    Mx[0, 2] += x - q.shape[1] / 2
    Mx[1, 2] += y - q.shape[0] / 2 - sz * 0.06
    vv = cv2.warpAffine(q, Mx, (W, H))
    m = cv2.warpAffine(np.ones(q.shape[:2], np.float32), Mx, (W, H))
    m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None] * 0.92 * k
    return f * (1 - m) + vv * m


def fridge(t, cz, n=4, appear=None, fifth=None, lift5=0.0, reveal5=1.0, eye5=0.0, look5=(0.0, 0.0), out=None, grade=None, extra=None):
    """the fridge door with the family's notes. cz = (cx, cy, z, shake amount, seed); n = how many family notes; appear = their slap-on times;
    fifth = None | 'fold' | 'text' | 'eye' | 'me'; lift5 = how far the fifth note's bottom is lifted (it breathes); out gets screen points"""
    P = C["SP"]
    cx, cy, z = cz[:3]
    M = cam(cx, cy, z, t, cz[3] if len(cz) > 3 else 0.4, cz[4] if len(cz) > 4 else 4.0)
    f = warp(kitm(), M)
    if grade == "night":
        f = night(f, 0.85)
    elif grade == "dim":
        f = f * np.array((0.70, 0.66, 0.66), np.float32)
    x0, y0, x1, y1 = P["door"]
    _, _, zz = at(M, 0.5, 0.5)
    dw = (x1 - x0) * SW * zz
    sz = P["notesz"] * dw
    o = {} if out is None else out
    me = None

    def fn(c):
        nonlocal me
        for j, (nm, txt, col, ang) in enumerate(FAM[:n]):
            u, v = P["notes"][j]
            x, y, _ = door_pt(M, u, v)
            k = 1.0
            if appear is not None:
                a = t - appear[j]
                if a < 0:
                    continue
                k = back(min(1.0, a / 0.12))
            o[nm] = (x, y)
            snote(c, x, y, sz * (1.25 - 0.25 * k), ang, col, txt, lift=0.05 + 0.04 * math.sin(t * 1.3 + j), alpha=min(1.0, k * 1.5), seed=j)
        if fifth:
            u, v = P["notes"][4]
            x, y, _ = door_pt(M, u, v)
            o["5"] = (x, y)
            if fifth == "me":
                me = (x, y)
                snote(c, x, y, sz, 0.03, YEL, None, lift=0.06)
            else:
                txt = FIFTH_TXT if fifth == "text" else None
                snote(c, x, y, sz, 0.02 + 0.02 * math.sin(t * 1.1), BLUE, txt, lift=lift5, curl=0.20, reveal=reveal5, tcol=(0.02, 0.02, 0.08))
                if fifth == "eye":   # the writing is gone; one marker eye opens in the middle of the note and looks at us
                    marker_eye(c, x + sz * 0.01, y - sz * 0.02, sz * 0.24, 0.02, max(0.0, eye5), look5, 0.2, side=1, lw=sz * 0.045, brow=True)
        if extra:
            extra(c, M, sz)
    f = over(f, layer(fn))
    if me is not None:
        f = kidnote(f, me[0], me[1] - sz * 0.02, sz, 0.03)

        def wr(c):
            c.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            c.set_font_size(sz * 0.24)
            e = c.text_extents("ME")
            c.move_to(me[0] - e[4] / 2, me[1] + sz * 0.42), c.text_path("ME"), c.set_source_rgba(*INK, 0.95), c.fill()
        f = over(f, layer(wr))
    o["sz"], o["M"] = sz, M
    return f


# ---------------- the shots ----------------
def s_hook(t):
    """frame 1: the bright living room, THE FIFTH NOTE stands centred, whole, electric blue; the kid in front talking; punch to its head on 'out loud'"""
    P = C["SP"]
    cx, cy, z = P["hook"]
    z += 0.04 * ease(t / 3.0)
    Kt = kk("LOUD")
    u = ease((t - Kt) / 0.14) if t >= Kt else 0.0
    if u:
        c2 = P["hook2"]
        z, cx, cy = z + (c2[2] - z) * u + 0.05 * (t - Kt), cx + (c2[0] - cx) * u, cy + (c2[1] - cy) * u
    M = cam(cx, cy, z, t, 0.6, 0.0)
    f = warp(pic("LR"), M)
    eyes = 0.1 + 0.9 * ease((t - kk("EYE0")) / 0.15)
    f, o = stand(f, M, t, "c_hook", eyes=eyes, look_at=1.0, look=(0.0, 0.25), lean=0.01 * math.sin(t * 1.3), mouth=0.0, head_ang=0.06 * math.sin(t * 1.1))
    f = sat(f, *P["hookg"])
    if t < Kt + 0.10:
        k_ = P["kid"]
        f = kid(f, k_[0] - 1000 * ease((t - Kt + 0.02) / 0.12), k_[1], k_[2], t, wide=0.4)
    return f


def s_stakes(t):
    """something writes it down (a note slaps onto the fridge and writes itself: NEW YEAR, NEW ME), and makes sure you keep it (a long blue
    sticky-note hand comes down and presses it flat)"""
    P = C["SP"]
    v = t - C["T"]["stakes"]
    cz = P["frcam"]
    k = back(min(1.0, max(0.0, v / 0.12)))
    rv = max(0.0, min(1.0, (t - kk("WRITE0")) / max(0.2, kk("WRITE1") - kk("WRITE0"))))

    def ex(c, M, sz):
        x, y, _ = door_pt(M, *P["notes"][4])
        snote(c, x, y, sz * 1.5 * (1.3 - 0.3 * k), -0.03, YEL, "NEW YEAR,\nNEW ME", lift=0.08, reveal=rv)
    f = fridge(t, (cz[0], cz[1], cz[2] + 0.03 * v), n=0, extra=ex)
    if t >= kk("KEEP") - 0.25:   # the hand presses it
        g = thing()
        L = np.zeros((H, W, 4), np.float32)
        q = ease((t - kk("KEEP") + 0.25) / 0.25)
        M = cam(cz[0], cz[1], cz[2] + 0.03 * v, t, 0.4, 4.0)
        x, y, _ = door_pt(M, *P["notes"][4])
        hx, hy = x + 30, -500 + (y + 40 + 500) * q
        el = (x + 300, hy - 520)
        a1 = g.seg(L, (x + 420, -500), el, 0.75, 0.95, np.array(P["itg"], np.float32))
        a2 = g.seg(L, el, (hx, hy), 0.75, 0.9, np.array(P["itg"], np.float32))
        g.bulb(L, el, 0.75, (a1 + a2) / 2, np.array(P["itg"], np.float32), 0.9)
        g.sprite(L, "hand", g.J["hand"]["wrist"], hx, hy - 260, 0.75, 0.75, 0.0, np.array(P["itg"], np.float32))
        f = comp(f, L, None, None, 1.0)
        sx, sy = shake(t, 7 * pulse(t, [kk("KEEP")], 0.04, 0.04, 0.3))
        f = fz(f, 1.0 + punch(t, kk("KEEP"), 0.04), sx, sy)
    return f


def s_four(t):
    P = C["SP"]
    v = t - C["T"]["four"]
    M = cam(0.5, 0.62, 1.18 + 0.04 * v, t, 0.4, 3.0)
    f = warp(pic("LRD"), M)
    o = {}
    f = people(f, M, "fam4", t=t, out=o)
    C["_fam"] = [o[n] for n in P["fam4"]]
    return warm(f)


def s_notes4(t):
    """four resolutions on the fridge: they slap on one by one"""
    P = C["SP"]
    v = t - C["T"]["notes4"]
    c = P["fridgecam"]
    return fridge(t, (c[0], c[1], c[2] + 0.04 * v), n=4, appear=kk("NOTES"))


def s_five(t):
    """this morning, there were five: the fifth note (blue, folded up) is there"""
    P = C["SP"]
    v = t - C["T"]["five"]
    c = P["fridgecam"]
    o = {}
    f = fridge(t, (c[0], c[1], c[2] + 0.06 + 0.04 * v), n=4, fifth="fold" if t >= kk("FIVEW") - 0.04 else None, lift5=0.85, out=o)
    C["_f5"] = o
    return fz(f, 1.0 + punch(t, kk("FIVEW"), 0.05))


def s_nobody(t):
    """nobody wrote the fifth one: close on it; it breathes (its folded bottom lifts and settles)"""
    P = C["SP"]
    v = t - C["T"]["nobody"]
    c = P["fivecam"]
    br = 0.5 + 0.5 * math.sin(v * 3.2 - 1.2)
    o = {}
    f = fridge(t, (c[0], c[1], c[2] + 0.06 * v), n=4, fifth="fold", lift5=0.62 + 0.30 * br, out=o)
    C["_fn"] = o
    return f


def face_bg(grade="morn"):
    return need("fbg_" + grade, lambda: (morning if grade == "morn" else warm)(warp(soft("LRD", 12), matrix(0.4, 0.62, 1.5))))


def s_dad(t):
    """Dad laughed, and read his out loud: Dad laughing"""
    P = C["SP"]
    v = t - C["T"]["dad"]
    f = face_bg().copy()
    X, Y, s = P["dadface"]
    lau = pulse(t, [kk("LAUGH") + 0.1 * j for j in range(3)], 0.06, 0.02, 0.10)
    return who("D_smile").draw(f, X, Y - 10 * lau, s * (1.04 + 0.04 * v), 0.03 * math.sin(t * 9) * (1 if v < 1.2 else 0), np.array(DAY, np.float32),
                               mouth=0.35 + 0.5 * lau, rest=0.3, lid=0.5 * lau + blinkt(t, 2.0) * (1 - lau), wide=0.0)


def s_D(t):
    """'More time with family!' - Dad reads it, his note big at the top"""
    P = C["SP"]
    v = t - C["T"]["D"]
    f = face_bg().copy()
    X, Y, s = P["dadface"]
    m = float(C["dmouth"][min(len(C["dmouth"]) - 1, int(t * FPS_))])
    f = who("D_smile").draw(f, X, Y, s * (1.08 + 0.04 * v), 0.012 * math.sin(t * 1.8), np.array(DAY, np.float32), mouth=max(0.3, m * 1.1), rest=0.3,
                            lid=blinkt(t, 2.6), wide=0.1)
    k = back(min(1.0, max(0.0, v / 0.15)))
    return over(f, layer(lambda c: snote(c, 800, 300, 330 * (1.2 - 0.2 * k), 0.08, YEL, "MORE TIME\nWITH\nFAMILY", lift=0.05, alpha=min(1, 1.5 * k))))


DADN = [(0.30, 0.66, -0.25, PINK), (0.72, 0.70, 0.22, BLUE), (0.50, 0.77, 0.05, LIME), (0.20, 0.79, -0.1, BLUE), (0.66, 0.43, 0.3, YEL), (0.36, 0.72, -0.12, BLUE)]


def s_couch(t):
    """he hasn't left the couch since: Dad's smile frozen, notes stuck all over him one by one, two long blue hands hold his shoulders"""
    P = C["SP"]
    v = t - C["T"]["couch"]
    f = face_bg().copy() * np.array((0.86, 0.84, 0.86), np.float32)
    X, Y, s = P["dadface"]
    f = who("D_smile").draw(f, X, Y + 20, s * 1.0, 0.0, np.array((0.95, 0.94, 0.95), np.float32), mouth=0.45, rest=0.3, lid=0.0, wide=0.6 + 0.2 * math.sin(t * 3))
    n = len(DADN)
    dur = C["END"]["couch"] - C["T"]["couch"]

    def fn(c):
        for j, (u, vv, ang, col) in enumerate(DADN):
            a = v - 0.1 - j * dur / n
            if a < 0:
                continue
            k = back(min(1.0, a / 0.10))
            snote(c, u * W, vv * H, 210 * (1.3 - 0.3 * k), ang, col, None, lift=0.06, lines=2, seed=j, alpha=min(1, 1.5 * k))
    f = over(f, layer(fn))
    if t >= kk("COUCHW") - 0.2:   # its hands come down on his shoulders
        g = thing()
        Gr = np.array(P["itg"], np.float32)
        L = np.zeros((H, W, 4), np.float32)
        q = ease((t - kk("COUCHW") + 0.2) / 0.25)
        for i, x in enumerate((185, 895)):
            sg = -1 if i == 0 else 1
            y = -600 + (1250 + 600) * q
            el = (x + sg * 140, y - 520)
            a1 = g.seg(L, (x + sg * 230, -500), el, 0.85, 1.0, Gr)
            a2 = g.seg(L, el, (x, y), 0.85, 0.95, Gr)
            g.bulb(L, el, 0.85, (a1 + a2) / 2, Gr, 0.95)
            g.sprite(L, "hand", g.J["hand"]["wrist"], x, y - 20, 0.85 * (1 if i == 0 else -1), 0.85, a2 + sg * 0.15, Gr)
        f = comp(f, L, None, None, 1.0)
        sx, sy = shake(t, 6 * pulse(t, [kk("COUCHW") + 0.05], 0.04, 0.04, 0.3))
        f = fz(f, 1.0 + punch(t, kk("COUCHW") + 0.05, 0.04), sx, sy)
    return f


def s_mom(t):
    P = C["SP"]
    v = t - C["T"]["mom"]
    f = face_bg().copy()
    X, Y, s = P["momface"]
    return who("M_smile").draw(f, X, Y, s * (1.03 + 0.04 * v), 0.01 * math.sin(t * 1.8), np.array(DAY, np.float32), mouth=0.25, rest=0.25, lid=blinkt(t, 1.8), wide=0.0)


def s_M1(t):
    """'Less clutter.' - Mom reads hers; her note at the top"""
    P = C["SP"]
    v = t - C["T"]["M1"]
    f = face_bg().copy()
    X, Y, s = P["momface"]
    m = float(C["mmouth"][min(len(C["mmouth"]) - 1, int(t * FPS_))])
    f = who("M_smile").draw(f, X, Y, s * (1.08 + 0.04 * v), 0.012 * math.sin(t * 1.8), np.array(DAY, np.float32), mouth=max(0.25, m * 1.1), rest=0.25, lid=0.0, wide=0.1)
    k = back(min(1.0, max(0.0, v / 0.15)))
    return over(f, layer(lambda c: snote(c, 810, 300, 320 * (1.2 - 0.2 * k), 0.08, PINK, "LESS\nCLUTTER", lift=0.05, alpha=min(1, 1.5 * k))))


KIDN = [(0.30, 0.71, -0.2), (0.72, 0.66, 0.25), (0.49, 0.25, -0.06)]   # chest, shoulder, forehead (screen fractions)


def s_onme(t):
    """then the notes started showing up on me: CLUTTER, CLUTTER, CLUTTER - the last one on my forehead"""
    P = C["SP"]
    v = t - C["T"]["onme"]
    f = face_bg().copy()
    k_ = P["kidface"]
    n = sum(1 for s_ in kk("SLAPS") if t >= s_ - 0.02)
    f = kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t, grade=(1.0, 0.98, 0.98), wide=0.2 + 0.25 * n)

    def fn(c):
        for j, (u, vv, ang) in enumerate(KIDN):
            a = t - kk("SLAPS")[j]
            if a < 0:
                continue
            k = back(min(1.0, a / 0.10))
            snote(c, u * W, vv * H, (230 if j < 2 else 250) * (1.4 - 0.4 * k), ang, PINK, "CLUTTER", lift=0.05, alpha=min(1, 1.6 * k))
    f = over(f, layer(fn))
    sx, sy = shake(t, 8 * pulse(t, kk("SLAPS"), 0.03, 0.03, 0.25))
    return fz(f, 1.0 + 0.03 * pulse(t, kk("SLAPS"), 0.03, 0.03, 0.25), sx, sy)


def s_read(t):
    """so I read the fifth one: close on it; it unfolds"""
    P = C["SP"]
    v = t - C["T"]["read"]
    c = P["fivecam"]
    d = C["END"]["read"] - C["T"]["read"]
    return fridge(t, (c[0], c[1], c[2] + 0.12 + 0.06 * v), n=4, fifth="fold", lift5=0.92 - 0.55 * ease(v / max(0.3, d)))


def s_snore(t):
    """the slow huss: very close on the fifth note; its bottom lifts with every breath; on the third, the writing comes through: JOIN A FAMILY"""
    P = C["SP"]
    v = t - C["T"]["H1"]
    c = P["fivecam"]
    k = pulse(t, C["B1"], 0.16, 0.05, 0.40)
    rv = ease((t - kk("EYES1") + 0.05) / 0.35)
    f = fridge(t, (c[0], c[1], c[2] + 0.30 + 0.05 * v + 0.04 * k), n=4, fifth="text", lift5=0.30 + 0.45 * k, reveal5=rv, grade="dim")
    return f


def s_V(t):
    """'Join a family.' - the thing's voice; the note, closer, its writing dark, the room going cold"""
    P = C["SP"]
    v = t - C["T"]["V"]
    c = P["fivecam"]
    f = fridge(t, (c[0], c[1], c[2] + 0.45 + 0.10 * v, 0.7, 6.0), n=4, fifth="text", lift5=0.25 + 0.08 * math.sin(t * 6), grade="dim")
    sx, sy = shake(t, 4)
    return fz(f, 1.0 + punch(t, C["T"]["V"], 0.05), sx, sy)


def s_behind(t):
    """it was right behind me (me, its head over my shoulder) / taller than the fridge (the kitchen: FRIDGE line, IT line)"""
    P = C["SP"]
    v = t - C["T"]["behind"]
    if t < kk("TALL") - 0.04:
        f = face_bg().copy() * np.array((0.82, 0.80, 0.84), np.float32)
        f, _ = standh(f, 730 + 10 * math.sin(t * 1.3), 580 + 40 * ease(v / 1.2), 2500, t, eyes=1.0, look_at=1.0, look=(-0.4, 0.45), mouth=0.15, lean=-0.10,
                      head_ang=-0.12)
        k_ = P["kidface"]
        f = kid(f, k_[0] - 250, k_[1] + 150, k_[2] * 0.92, t, grade=(0.95, 0.93, 0.95), wide=0.9)
        return fz(f, 1.0 + 0.04 * v)
    u = t - kk("TALL")
    cx, cy, z = P["tallcam"]
    k = ease(u / 0.9)
    M = cam(cx, cy - P["tilt"] * k, z, t, 0.4, 5.0)
    f = warp(kitm(), M)
    o = {}
    f, o = stand(f, M, t, "c_tall", out=o, look_at=1.0, look=(0.0, 0.3), lean=-0.02, eyes=1.0)
    fx, fy, _ = at(M, *P["fridgetop"])
    C["_ftop"] = (fx, fy)
    C["_ttop"] = o.get("top")
    return f


def s_dont(t):
    P = C["SP"]
    v = t - C["T"]["dont"]
    f = face_bg().copy() * np.array((0.92, 0.90, 0.92), np.float32)
    X, Y, s = P["momface"]
    return who("M_smile").draw(f, X + 2.0 * math.sin(t * 41), Y, s * (1.04 + 0.04 * v), 0.01 * math.sin(t * 1.8), np.array((0.92, 0.86, 0.84), np.float32),
                               mouth=0.2, rest=0.2, lid=blinkt(t, 1.4), wide=0.8)


def s_relax(t):
    """I said, relax. (the kid) It's just a sticky note. (the fifth note: a marker eye opens on it and looks at us)"""
    P = C["SP"]
    v = t - C["T"]["relax"]
    if t >= kk("JUST") - 0.04:
        u = t - kk("JUST")
        c = P["fivecam"]
        e = ease((u - 0.15) / 0.25)
        return fridge(t, (c[0], c[1], c[2] + 0.38 + 0.08 * u), n=4, fifth="eye", lift5=0.2, eye5=e, look5=(0.0, 0.2 * e), grade="dim")
    f = face_bg().copy()
    k_ = P["kidface"]
    return kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t, grade=(1.0, 0.98, 0.98), wide=0.1)


FLY = [(-0.3, 0.2, PINK), (1.2, 0.35, BLUE), (-0.2, 0.75, LIME), (1.25, 0.8, YEL), (0.1, -0.2, BLUE), (0.9, 1.15, PINK)]


def s_attack(t):
    """fast huss x6: the kitchen dark, its face comes at the camera on every huss, the grin tears wider; notes fly past us; black"""
    P = C["SP"]
    H_ = C["HUSS"]
    if t >= kk("BLACK"):
        return np.zeros((H, W, 3), np.float32)
    n = sum(1 for h in H_ if t >= h - 0.02)
    k = pulse(t, H_, 0.05, 0.04, 0.25)
    c = P["attackcam"]
    M = cam(c[0], c[1], c[2] + 0.04 * n, t, 0.8, 7.0)
    f = night(warp(kitm(), M), 0.7)
    hh = 2600 + 520 * n + 300 * k
    f, _ = standh(f, 540 + 8 * math.sin(t * 13), 760 + 40 * n, hh, t, eyes=1.0, look_at=1.0, look=(0.0, 0.1), mouth=min(1.2, 0.2 * n + 0.3 * k), wide=0.6,
                  lean=0.03 * math.sin(t * 7))

    def fn(cc):
        for j, h_ in enumerate(H_):
            a = t - h_
            if 0 <= a < 0.45:
                x0, y0, col = FLY[j % len(FLY)]
                q = a / 0.45
                x = (0.5 + (x0 - 0.5) * q) * W
                y = (0.5 + (y0 - 0.5) * q) * H
                snote(cc, x, y, 160 + 900 * q * q, (j - 2.5) * 0.4 + 3 * q, col, None, lift=0.3 * q, alpha=1.0)
    f = over(f, layer(fn))
    sx, sy = shake(t, 10 * k + 2 * n)
    return fz(f, 1.0 + 0.03 * k, sx, sy)


def s_one(t):
    """it wasn't one note: very close on the 5 on its chest, in the dark living room, the camera starts to pull back"""
    P = C["SP"]
    v = t - C["T"]["one"]
    c = P["allcam"]
    g = thing()
    M = cam(c[0], c[1], c[2], t, 0.3, 8.0)
    f = night(warp(pic("LR"), M), 0.9)
    o = {}
    f, o = stand(f, M, t, "c_all", out=o, eyes=0.05, look_at=1.0, look=(0.0, 0.2), mouth=0.0)
    T_ = g.J["torso"]
    hx, hy = o["hip"]
    s = o["s"]
    fx_, fy_ = hx + (T_["five"][0] - T_["hip"][0]) * s, hy + (T_["five"][1] - T_["hip"][1]) * s
    d = C["END"]["one"] - C["T"]["one"] + 0.12
    z = 3.4 - 1.2 * ease(v / d)
    Mz = cv2.getRotationMatrix2D((fx_, fy_), 0, z)
    Mz[0, 2] += W / 2 - fx_
    Mz[1, 2] += H * 0.45 - fy_
    return cv2.warpAffine(f, Mz, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def s_all(t):
    """it was all of them: pull back to the whole thing in the dark living room; on 'all' every note on it lifts at once, its eyes open, the grin tears"""
    P = C["SP"]
    v = t - C["T"]["all"]
    c = P["allcam"]
    M = cam(c[0], c[1], c[2] + 0.02 * v, t, 0.3, 8.0)
    f = night(warp(pic("LR"), M), 0.9)
    a = t - kk("ALLW")
    e = ease(a / 0.15) if a > 0 else 0.05
    o = {}
    f, o = stand(f, M, t, "c_all", out=o, eyes=max(0.05, e), look_at=1.0, look=(0.0, 0.25), mouth=0.7 * e, wide=0.4 * e)
    if a > 0:   # the notes all over it lift and flutter
        rs = np.random.default_rng(3)
        hx, hy = o["hip"]
        s = o["s"]

        def fn(cc):
            for j in range(46):
                px = hx + rs.uniform(-150, 150) * s
                py = hy + rs.uniform(-470, 640) * s
                col = (BLUE, BLUE, BLUE, PINK, LIME, YEL)[j % 6]
                lf = 0.3 + 0.6 * abs(math.sin(t * 9 + j))
                snote(cc, px, py, 58 * s * 1.6, rs.normal(0, 0.4), col, None, lift=lf * min(1, a / 0.2), shadow=0.6)
        f = over(f, layer(fn))
    sx, sy = shake(t, 6 * pulse(t, [kk("ALLW")], 0.04, 0.05, 0.4))
    zf = 1.0 + 0.6 * (1 - ease(v / 0.5)) if v < 0.5 else 1.0
    return fz(f, zf + punch(t, kk("ALLW"), 0.05), sx, sy)


def s_still(t):
    """now there's still four of us: Dad, Mom, my sister... and it, in my place (1 2 3 4)"""
    P = C["SP"]
    v = t - C["T"]["still"]
    M = cam(0.53, 0.60, 0.97 + 0.03 * v, t, 0.4, 3.0)
    f = warp(pic("LRD"), M)
    o = {}
    f = people(f, M, "fam3", t=t, out=o)
    oo = {}
    f, oo = stand(f, M, t, "c_still", out=oo, eyes=1.0, look_at=1.0, look=(0.0, 0.3), mouth=0.0, grin=1.0)
    C["_still"] = [o[n] for n in P["fam3"]] + [(oo["head"][0], oo["top"][1] - 40)]
    return morning(f)


def s_fifth(t):
    """and I'm the fifth note: the fridge, the fifth note is me now (my face on it, ME)"""
    P = C["SP"]
    v = t - C["T"]["fifth"]
    c0, c1 = P["fridgecam"], P["fivecam"]
    k = ease((t - kk("FIFTHW")) / 0.4)
    cz = [c0[i] + (c1[i] + (0.12 if i == 2 else 0) - c0[i]) * k for i in range(3)]
    o = {}
    f = fridge(t, cz, n=4, fifth="me" if t >= kk("FIFTHW") - 0.04 else "fold", lift5=0.85, out=o)
    C["_fx"] = o
    return f


def s_mom2(t):
    """'Aww. At least somebody's sticking to theirs.' - Mom, morning, smiling"""
    P = C["SP"]
    v = t - C["T"]["M"]
    f = face_bg().copy()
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
    f, o = stand(f, M, t, "c_end", look_at=1.0, look=(0.0, 0.3), eyes=1.0, mouth=0.5 + 0.3 * math.sin(t * 3))
    return warm(f) * 0.62


ORDER_SHOTS = (("M", s_mom2), ("fifth", s_fifth), ("still", s_still), ("all", s_all), ("one", s_one), ("HUSS", s_attack), ("relax", s_relax),
               ("dont", s_dont), ("behind", s_behind), ("V", s_V), ("H1", s_snore), ("read", s_read), ("onme", s_onme), ("M1", s_M1), ("mom", s_mom),
               ("couch", s_couch), ("D", s_D), ("dad", s_dad), ("nobody", s_nobody), ("five", s_five), ("notes4", s_notes4), ("four", s_four),
               ("stakes", s_stakes))


def shot(t):
    T = C["T"]
    if t >= T["END"] - 0.06:
        return s_end(t)
    for k, fn in ORDER_SHOTS:
        if t >= T[k] - 0.06:
            return fn(t)
    return s_hook(t)


# ---------------- words on screen ----------------
HOT = {"never", "say", "resolution", "loud", "loud.", "writes", "keep", "four", "fridge", "fridge.", "five", "five.", "nobody", "fifth", "couch",
       "clutter", "notes", "me", "me.", "join", "family", "behind", "taller", "see", "sticky", "note", "all", "still"}
REDK = {"five", "nobody", "couch", "onme", "read", "V", "behind", "dont", "one", "all", "fifth"}


def words(c, t):
    T = C["T"]
    nocap = False
    if t < T["stakes"] - 0.06:
        text(c, "IN THIS TOWN #21", W / 2, 150, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, max(0, (T["stakes"] - 0.06 - t) / 0.15)))
    if T["four"] - 0.06 <= t < T["notes4"] - 0.06 and "_fam" in C:
        for j, (x, y) in enumerate(C["_fam"]):
            popt(c, str(j + 1), x, max(240, y), 150, WHT, t, C["K"]["FOURS"][j], (-0.1, 0.08, -0.05, 0.1)[j])
    if T["five"] - 0.06 <= t < T["nobody"] - 0.06 and C.get("_f5") and t >= kk("FIVEW") and "5" in C["_f5"]:
        x, y = C["_f5"]["5"]
        sz = C["_f5"]["sz"]
        ring_(c, x, y, sz * 0.78, 1.0, (t - kk("FIVEW")) / 0.25)
        popt(c, "5", min(W - 120, x + sz * 0.95), y - sz * 0.6, 190, RED, t, kk("FIVEW"), 0.06)
    if T["nobody"] - 0.06 <= t < T["dad"] - 0.06 and C.get("_fn") and "5" in C["_fn"]:
        x, y = C["_fn"]["5"]
        popt(c, "?", min(W - 130, x + C["_fn"]["sz"] * 0.85), y - C["_fn"]["sz"] * 0.5, 230, RED, t, T["nobody"] + 0.5, 0.1)
    for k, ht in enumerate(C["B1"]):
        a = t - ht
        if 0 <= a < 0.7 and T["H1"] - 0.06 <= t < T["V"] - 0.06:
            px, py = ((210, 520), (870, 600), (290, 1240))[k]
            text(c, "HUSS", px, py, (130, 150, 185)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    if T["behind"] - 0.06 <= t < T["dont"] - 0.06 and t >= kk("TALL") and C.get("_ftop"):
        fx, fy = C["_ftop"]
        if 0 < fy < H:
            c.set_source_rgba(1, 0.2, 0.2, 0.95), c.set_line_width(9), c.set_dash([30, 18])
            c.move_to(fx - 230, fy), c.line_to(fx + 230, fy), c.stroke(), c.set_dash([])
            text(c, "FRIDGE", fx - 120, fy - 50, 70, RED)
        if t >= kk("FRIDGEW") and C.get("_ttop"):
            x, y = C["_ttop"]
            if 0 < y < H:
                c.set_source_rgba(1, 0.85, 0.1, 0.95), c.set_line_width(9), c.set_dash([30, 18])
                c.move_to(x - 240, y), c.line_to(x + 240, y), c.stroke(), c.set_dash([])
                text(c, "IT", min(W - 90, x + 300), y, 90, YEL)
    POPS = [(-270, -420, 150), (270, 400, 120), (-260, -480, 165), (250, 430, 140), (-250, -740, 170), (200, 760, 210)]
    for k, ht in enumerate(C["HUSS"]):
        a = t - ht
        if 0 <= a < 0.6 and T["HUSS"] <= t < kk("BLACK"):
            dx, dy, sz = POPS[k % 6]
            text(c, "HUSS", W / 2 + dx + math.sin(t * 90 + k) * 8, 900 + dy, sz, RED, scale=0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15), alpha=1.0 if a < 0.4 else max(0, (0.6 - a) / 0.2))
    if kk("BLACK") <= t < T["one"] - 0.06:
        nocap = True
    if T["still"] - 0.06 <= t < T["fifth"] - 0.06 and C.get("_still"):
        for j, (x, y) in enumerate(C["_still"]):
            popt(c, str(j + 1), x, max(240, y), 150 if j < 3 else 170, WHT if j < 3 else RED, t, kk("STILLS")[j], (-0.1, 0.08, -0.05, 0.1)[j])
    if T["fifth"] - 0.06 <= t < T["M"] - 0.06 and C.get("_fx") and t >= kk("FIFTHW") + 0.3 and "5" in C["_fx"]:
        x, y = C["_fx"]["5"]
        sz = C["_fx"]["sz"]
        ring_(c, x, y, sz * 0.80, 1.0, (t - kk("FIFTHW") - 0.3) / 0.25)
    if t >= kk("EC") + 0.10:
        P_ = kk("EC")
        popt(c, "DID YOU SAY", W / 2, 215, 112, YEL, t, P_ + 0.12, -0.02)
        popt(c, "YOURS OUT LOUD?", W / 2, 345, 104, YEL, t, P_ + 0.22, -0.02)
        popt(c, "YES", 270, 1640, 170, WHT, t, P_ + 0.55, -0.06)
        popt(c, "NO", 810, 1640, 170, RED, t, P_ + 0.70, 0.06)
        if t > P_ + 0.9:
            text(c, "IN THIS TOWN #21", W / 2, 1800, 60, WHT, alpha=min(1, (t - P_ - 0.9) / 0.2))
    elif not (T["HUSS"] <= t < T["one"] - 0.05) and not nocap:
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
