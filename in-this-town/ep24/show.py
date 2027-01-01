"""In This Town #24 "The Eleventh String": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~2.5 s.
lights.py = THE ELEVENTH STRING (a far-too-tall somebody wound in old Christmas light strings, a face of bulbs) on balloon.py's skeleton, drawn twice
at night (the body, then its glow twin over black + a bloom) so it can shine, twinkle and go out in a wave; live light strings (lstring/coil) drawn in
cairo along any curve: the roof lines, ten coils on the snow and the eleventh, the string that goes up into the dark, the string that wraps the kid.
people.py = the kid and Dad; engine25.py = camera, grain, captions. NEW frame-1 layout: an outdoor yard in golden sun, the people stand IN the scene
(full-body, small), no talking portrait front-left (the #17-#21 opener skipped 56-57% on #19/#20)."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from people import Face, Talker
from tree import affine, paste, prem
from lights import Lights, lstring, coil, bulb, CYC

C, A = {}, {}
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.environ.get("IMGDIR", os.path.join(HERE, "img"))
MSK = os.environ.get("MASKDIR", os.path.join(HERE, "masks"))
FPS_ = 30
DAY = (1.02, 1.02, 1.04)
NIGHTP = (0.66, 0.50, 0.44)     # BGR: people at dusk
NIGHT_IT = (0.26, 0.26, 0.34)   # BGR: the creature's body at night (its bulbs glow on top)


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


def fz(f, z=1.0, sx=0.0, sy=0.0, rot=0.0):
    """zoom/shake an already-rendered frame about its centre"""
    M = cv2.getRotationMatrix2D((W / 2, H / 2), rot, z)
    M[0, 2] += sx
    M[1, 2] += sy
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def cam(cx, cy, zz, t, a=1.0, seed=0.0, dx=0.0, dy=0.0, clamp=True):
    s = seed
    hx, hy = a * (6 * math.sin(t * 1.7 + s) + 3 * math.sin(t * 3.9 + s * 2)), a * (5 * math.cos(t * 1.3 + s) + 3 * math.sin(t * 3.1 + s))
    if clamp:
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


def layer2(fn):
    """two full-frame cairo drawings at once: fn(c, g) -> (the drawing, the glow) as premultiplied float BGRA"""
    a, b = np.zeros((H, W, 4), np.uint8), np.zeros((H, W, 4), np.uint8)
    sa = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    sb = cairo.ImageSurface.create_for_data(memoryview(b.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    fn(cairo.Context(sa), cairo.Context(sb))
    sa.flush(), sb.flush()
    return a.astype(np.float32), b.astype(np.float32)


def over(f, L, mask=None):
    al = L[..., 3:] / 255
    col = L[..., :3]
    if mask is not None:
        al, col = al * mask[..., None], col * mask[..., None]
    return f * (1 - al) + col


def bloom(gl, k1=0.9, k2=0.8):
    sm = cv2.resize(gl, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b = cv2.GaussianBlur(sm, (0, 0), 2.5) * k1 + cv2.GaussianBlur(sm, (0, 0), 9) * k2
    return cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)


def lit_strings(f, fn, gk=0.0):
    """light strings drawn by fn(c, g) over the frame; gk > 0 adds their glow and a bloom"""
    L, G = layer2(fn)
    f = over(f, L)
    if gk > 0:
        g3 = G[..., :3]
        f = f + g3 * gk * 0.45 + bloom(g3) * gk
    return f


def twinkle(t, lo=0.58):
    gh, gw = H // 10 + 1, W // 10 + 1
    ph = need("twph", lambda: np.random.default_rng(7).uniform(0, 6.28, (gh, gw)).astype(np.float32))
    sp = need("twsp", lambda: np.random.default_rng(8).uniform(2.5, 7.0, (gh, gw)).astype(np.float32))
    v = lo + (1 - lo) * (0.5 + 0.5 * np.sin(t * sp + ph))
    return cv2.resize(v, (W, H), interpolation=cv2.INTER_NEAREST)


def blinkt(t, every=2.3):
    u = (t + 0.7) % every
    return max(0.0, 1 - abs(u - 0.08) / 0.08) if u < 0.16 else 0.0


def punch(t, t0, a=0.10, d=0.16):
    return a * (1 - ease((t - t0) / d)) if t >= t0 else 0.0


def breathe(t):
    return 0.5 + 0.5 * math.sin(t * 2.6)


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


def people(f, M, key, grade=DAY, t=0.0, out=None, spots=None):
    for i, (n, (gx, gy, ht)) in enumerate((spots or C["SP"][key]).items()):
        x, y, zz = at(M, gx, gy)
        h = ht * SH * zz
        f = shadow(f, x, y, 0.20 * h, 0.025 * h, 0.4)
        f = cut(n).draw(f, x, y, h, 0.004 * math.sin(t * 2 + len(n)), grade)
        if out is not None:
            out[n] = (x, y, h)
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


def kk(n):
    return C["K"][n]


# ================= #24: THE ELEVENTH STRING =================
def thing():
    return need("thing", lambda: Lights(IMG, "LITES"))


def thingg():
    return need("thingg", lambda: Lights(IMG, "LITESG"))


def itdraw(f, X, Y, h, t, night=0.0, glow=None, wave=None, mask=None, out=None, tw=0.58, **k):
    """the creature, feet at screen (X, Y), h tall; night 0..1.6 darkens its body; glow = how bright its bulbs shine (default by night);
    wave = an (H, W) 0..1 map that switches bulbs off where it is 0"""
    g = thing()
    k.setdefault("hat", False)
    k.setdefault("breath", breathe(t))
    it0 = C["SP"]["itg"]
    G = tuple(max(0.04, a + (b - a) * night) for a, b in zip(it0, NIGHT_IT))
    o = {} if out is None else out
    k2 = dict(k)
    f = g.draw(f, X, Y, h, grade=G, out=o, t=t, mask=mask, **k)
    gk = (0.22 + 0.95 * min(1.0, night)) if glow is None else glow
    if gk > 0.01:
        gl = thingg().draw(np.zeros((H, W, 3), np.float32), X, Y, h, grade=None, t=t, mask=mask, **k2)
        gl = gl * twinkle(t, tw)[..., None]
        if wave is not None:
            gl = gl * wave[..., None]
        f = f + gl * gk * 0.50 + bloom(gl) * gk
    o["X"], o["Y"], o["h"] = X, Y, h
    return f, o


def eye_pts(o):
    g = thing()
    Mh = o["Mh"]
    return [tuple(Mh @ np.float32([*g.src("head", e), 1])) for e in g.J["head"]["eyes"]], o["hs"]


def eyeglow(f, o, k=1.0, col=(1.0, 0.86, 0.55)):
    """a warm glow round each of its eye bulbs (added)"""
    pts, hs = eye_pts(o)

    def fn(c):
        for x, y in pts:
            r = 190 * hs
            gr = cairo.RadialGradient(x, y, 0, x, y, r)
            gr.add_color_stop_rgba(0, col[0], col[1], col[2], 0.55 * k), gr.add_color_stop_rgba(0.3, col[0], col[1] * 0.8, col[2] * 0.5, 0.25 * k), gr.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
            c.new_path(), c.arc(x, y, r, 0, 2 * math.pi), c.set_source(gr), c.fill()
    return f + layer(fn)[..., :3]


def feet(M, spot):
    gx, gy, ht = spot
    x, y, z = at(M, gx, gy)
    return x, y, ht * SH * z


def yardp():
    return need("yardp", lambda: sat(pic(C["SP"]["plate"]), *C["SP"]["gold"]))


def nightg(f, k=1.0):
    """night grade that keeps lit things (windows, lamps): dark blue, bright things stay warm"""
    lum = f.mean(2, keepdims=True)
    lit = np.clip((lum - 190) / 45, 0, 1)
    dk = f * np.array((0.82, 0.56, 0.42), np.float32) * 0.50
    out = dk * (1 - lit) + f * np.array((0.62, 0.86, 1.05), np.float32) * lit
    return f * (1 - k) + out * k


def duskp():
    return need("duskp", lambda: nightg(sat(pic("DUSK" if has("DUSK") else "YARD"), *C["SP"]["duskg"]), 0.9))


def darkp(k=1.0):
    return need(f"darkp{k}", lambda: duskp() * np.array((1.0, 0.86, 0.78), np.float32) * (1 - 0.55 * k))


def front_mask(n, d0, soft_=0.025):
    """things in picture n nearer than depth d0 (0..1, white = near), in picture space"""
    def mk():
        d = cv2.imread(os.path.join(MSK, n + "_d.png"), 0)
        d = cv2.resize(d, (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        return np.clip((d - d0) / soft_, 0, 1)
    return need(f"fm_{n}{d0}", mk)


def occlude(f, base, M, d0, n):
    m = warp(front_mask(n, d0), M, cv2.BORDER_CONSTANT)[..., None]
    return f * (1 - m) + base * m


def eaves(f, M, t, lit=1.0, gk=0.2, n=None, tw=0.0):
    """light strings along the roof lines (picture fractions in spots 'eaves'); n = how many of them"""
    E = C["SP"]["eaves"][:n] if n is not None else C["SP"]["eaves"]
    z = math.hypot(M[0, 0], M[0, 1])

    def fn(c, g):
        for i, line in enumerate(E):
            pts = [at(M, x, y)[:2] for x, y in line]
            lstring(c, pts, 17 * z, 15 * z, 2.6 * z, i, lit, g, t, tw, seed=i)
    return lit_strings(f, fn, gk)


# ---------------- the shots ----------------
def s_hook(t):
    """frame 1: the bright yard in golden afternoon sun, lights on the roof; THE ELEVENTH STRING stands whole and centred on the lawn, a body
    of coloured bulbs; Dad and the kid stand in the yard in front of it (small, full-body); punch to its head on 'dark'"""
    P = C["SP"]
    cx, cy, z = P["hook"]
    z += 0.04 * ease(t / 3.0)
    Kt = kk("DARKW")
    u = ease((t - Kt) / 0.14) if t >= Kt else 0.0
    if u:
        c2 = P["hook2"]
        z, cx, cy = z + (c2[2] - z) * u + 0.05 * (t - Kt), cx + (c2[0] - cx) * u, cy + (c2[1] - cy) * u
    M = cam(cx, cy, z, t, 0.6, 0.0)
    f = warp(yardp(), M)
    f = eaves(f, M, t, 1.0, 0.25, tw=0.3)
    eyes = 0.1 + 0.9 * ease((t - kk("EYE0")) / 0.15)
    X, Y, h = feet(M, P["c_hook"])
    f = shadow(f, X, Y, 0.16 * h, 0.018 * h, 0.35)
    f, o = itdraw(f, X, Y, h, t, 0.0, P["dayglow"], eyes=eyes, look_at=1.0, look=(0.0, 0.25), lean=0.01 * math.sin(t * 1.3), mouth=0.0,
                  head_ang=0.06 * math.sin(t * 1.1))
    f = people(f, M, "fam_hook", DAY, t)
    return sat(f, *P["hookg"])


def pine_helix(M, P, t, rise=1.0):
    """points of a light string wound round the left pine (a cone), bottom to top"""
    ax, ay, bw, by = P["pine"]
    pts = []
    n = 260
    for i in range(n):
        u = i / (n - 1)
        if u > rise:
            break
        y = by + (ay - by) * u
        r = bw * (1 - u) * 0.95
        a = u * 7.5 * 2 * math.pi
        pts.append(at(M, ax + r * math.sin(a), y + 0.012 * math.cos(a))[:2])
    return pts


def s_stakes(t):
    """because in the dark, you can't see what they're wrapped around: close on the snowy pine wound in a light string (unlit in the sun); on
    'wrapped' its bulbs blink on and two big bulbs open inside the branches: eyes"""
    P = C["SP"]
    v = t - C["T"]["stakes"]
    cx, cy, z = P["pinecam"]
    M = cam(cx, cy, z + 0.05 * v, t, 0.5, 2.0)
    f = warp(yardp(), M)
    on = ease((t - kk("WRAP")) / 0.25) if t >= kk("WRAP") - 0.05 else 0.0
    pts = pine_helix(M, P, t)
    zz = math.hypot(M[0, 0], M[0, 1])

    def fn(c, g):
        lstring(c, pts, 26 * zz, 22 * zz, 3.2 * zz, 0, 0.15 + 0.85 * on, g, t, 0.25 * on, seed=3)
    f = lit_strings(f, fn, 0.55 * on)
    if on > 0:
        ex, ey = P["pine_eyes"]
        e = ease((t - kk("WRAP") - 0.2) / 0.12)
        for dx in (-0.034, 0.034):
            x, y, _ = at(M, ex + dx, ey)
            f = over(f, layer(lambda c: globe(c, x, y, 24 * zz, e, (0.0, 0.2))))
            f = f + layer(lambda c: halo(c, x, y, 110 * zz, 0.6 * e))[..., :3]
    f = sat(f, *C["SP"]["pineg"])
    return fz(f, 1.0 + punch(t, kk("WRAP"), 0.04))


def globe(c, x, y, r, lit, look=(0.0, 0.0)):
    """one big globe bulb eye: green socket ring, glass (grey when unlit, hot white when lit), a black filament pupil"""
    c.new_path(), c.arc(x, y, r * 1.2, 0, 2 * math.pi), c.set_source_rgba(0, 0, 0, 0.7), c.fill()
    c.new_path(), c.arc(x, y, r * 1.07, 0, 2 * math.pi), c.set_source_rgba(0.10, 0.30, 0.12, 1), c.fill()
    gr = cairo.RadialGradient(x - r * 0.25, y - r * 0.3, r * 0.05, x, y, r)
    if lit > 0.02:
        gr.add_color_stop_rgba(0, 1, 1, 1, 1), gr.add_color_stop_rgba(0.45, 1.0, 0.95, 0.70, 1), gr.add_color_stop_rgba(1, 0.55 + 0.45 * lit, 0.30 + 0.3 * lit, 0.05, 1)
    else:
        gr.add_color_stop_rgba(0, 0.55, 0.58, 0.62, 1), gr.add_color_stop_rgba(1, 0.16, 0.18, 0.20, 1)
    c.new_path(), c.arc(x, y, r, 0, 2 * math.pi), c.set_source(gr), c.fill()
    if lit > 0.02:
        c.new_path(), c.arc(x + look[0] * r * 0.5, y + look[1] * r * 0.5, r * 0.22, 0, 2 * math.pi), c.set_source_rgba(0.03, 0.03, 0.03, lit), c.fill()
    c.new_path(), c.arc(x - r * 0.38, y - r * 0.42, r * 0.15, 0, 2 * math.pi), c.set_source_rgba(1, 1, 1, 0.75), c.fill()


def halo(c, x, y, r, a, col=(1.0, 0.85, 0.5)):
    gr = cairo.RadialGradient(x, y, 0, x, y, r)
    gr.add_color_stop_rgba(0, col[0], col[1], col[2], a), gr.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    c.new_path(), c.arc(x, y, r, 0, 2 * math.pi), c.set_source(gr), c.fill()


COILS = [(150, 560, 118), (403, 555, 120), (660, 555, 120), (920, 560, 118),
         (210, 880, 132), (540, 875, 134), (870, 880, 132),
         (200, 1195, 142), (540, 1190, 144), (880, 1195, 142)]
C11 = (540, 1480, 150)


def snow_bg(k=1.0, dusk=0.0):
    f = need("snowbg", lambda: cv2.GaussianBlur(warp(yardp(), matrix(0.5, 0.86, 2.0)), (0, 0), 5))
    if dusk > 0:
        f = f * (1 - dusk) + f * np.array((0.80, 0.55, 0.45), np.float32) * 0.5 * dusk
    return f * k


def s_count(t):
    """Dad puts up ten strings of lights every year: ten coils pop onto the snow one by one (a counter runs 1..10); this year we took down
    eleven: an eleventh coil drops in front, ringed red"""
    v = t - C["T"]["count"]
    f = snow_bg().copy()
    n = sum(1 for x in kk("NUMS") if t >= x)
    C["_count"] = n + (1 if t >= kk("ELEVEN") else 0)

    def fn(c, g):
        for i, (x, y, r) in enumerate(COILS):
            a = t - kk("NUMS")[i]
            if a < 0:
                continue
            k = back(min(1.0, a / 0.14))
            c.save(), c.translate(x, y), c.scale(k, k), c.translate(-x, -y)
            c.new_path(), c.save(), c.translate(x, y + r * 0.2), c.scale(1, 0.35), c.arc(0, 0, r * 1.15, 0, 2 * math.pi), c.restore()
            c.set_source_rgba(0.2, 0.25, 0.35, 0.25), c.fill()
            lstring(c, coil(x, y, r, 3.2, 0.50, i * 0.7), 27, 24, 3.8, i, 0.55, None, t, 0, seed=i)
            c.restore()
        if t >= kk("ELEVEN") - 0.05:
            a = t - kk("ELEVEN") + 0.05
            k = back(min(1.0, a / 0.16))
            x, y, r = C11
            yy_ = y - 260 * (1 - min(1.0, a / 0.16))
            c.new_path(), c.save(), c.translate(x, y + r * 0.2), c.scale(1, 0.35), c.arc(0, 0, r * 1.15 * k, 0, 2 * math.pi), c.restore()
            c.set_source_rgba(0.2, 0.25, 0.35, 0.3), c.fill()
            lstring(c, coil(x, yy_, r * k, 3.4, 0.50, 1.3), 30, 27, 4.0, 2, 0.55, None, t, 0, seed=11)
    f = lit_strings(f, fn, 0.0)
    return fz(f, 1.0 + 0.03 * v + punch(t, kk("ELEVEN"), 0.05))


def plug(c, x, y, s, ang=0.0):
    """a green two-prong plug lying on the snow, cord end at (x, y)"""
    c.save(), c.translate(x, y), c.rotate(ang)
    c.new_path(), c.rectangle(0, -14 * s, 70 * s, 28 * s)
    gr = cairo.LinearGradient(0, -14 * s, 0, 14 * s)
    gr.add_color_stop_rgba(0, 0.18, 0.42, 0.18, 1), gr.add_color_stop_rgba(0.4, 0.10, 0.28, 0.11, 1), gr.add_color_stop_rgba(1, 0.04, 0.12, 0.05, 1)
    c.set_source(gr), c.fill()
    for dy in (-7, 7):
        c.new_path(), c.rectangle(70 * s, (dy - 2.5) * s, 30 * s, 5 * s), c.set_source_rgba(0.78, 0.78, 0.74, 1), c.fill()
    c.restore()


def big_coil(t, on, dusk, tw=0.0):
    """close on the eleventh coil: its tail end runs out to a plug lying loose in the snow"""
    f = snow_bg(1.0 - 0.15 * dusk, dusk).copy()
    f = fz(f, 1.35)
    pts = coil(520, 960, 430, 2.6, 0.45, 0.4, 320)
    tail = [pts[-1]] + [(pts[-1][0] + 60 + 60 * j, pts[-1][1] + 90 + 55 * j + 20 * math.sin(j)) for j in range(1, 7)]

    def fn(c, g):
        c.new_path(), c.save(), c.translate(520, 1040), c.scale(1, 0.4), c.arc(0, 0, 400, 0, 2 * math.pi), c.restore()
        c.set_source_rgba(0.15, 0.2, 0.3, 0.25), c.fill()
        lstring(c, pts + tail[1:], 52, 46, 7.0, 0, on, g, t, tw, seed=11)
        x, y = tail[-1]
        plug(c, x, y, 2.1, 0.55)
    return lit_strings(f, fn, 0.9 * on if isinstance(on, float) else 0.9), tail[-1]


def s_plug(t):
    """the last one wasn't plugged in: close on the eleventh coil; its plug lies loose in the snow (NOT PLUGGED IN); the sun going down"""
    v = t - C["T"]["plug"]
    d = C["T"]["on"] - C["T"]["plug"]
    f, pp = big_coil(t, 0.2, 0.6 * ease(v / max(0.5, d)))
    C["_plug"] = pp
    return fz(f, 1.0 + 0.04 * v + punch(t, kk("PLUG"), 0.04))


def s_on(t):
    """but it was still on: the same coil at dusk; its bulbs switch on one after another down the string (STILL ON)"""
    v = t - C["T"]["on"]
    ons = kk("ONS")
    t0, t1 = ons[0], ons[-1] + 0.2
    lit = lambda u: 0.2 + 0.8 * ease((t - (t0 + (t1 - t0) * u)) / 0.08)
    f, pp = big_coil(t, lit, 0.9, 0.15)
    C["_plug"] = pp
    return fz(f, 1.04 + 0.04 * v + punch(t, kk("STILL"), 0.05))


def s_dark(t):
    """it was already dark. Dad said, five minutes: the yard at dusk, the roof lights on, Dad and me on the snow (punch to Dad on 'five')"""
    P = C["SP"]
    v = t - C["T"]["dark"]
    cx, cy, z = P["darkcam"]
    if t >= kk("FIVE"):
        u = ease((t - kk("FIVE")) / 0.15)
        c2 = P["darkcam2"]
        cx, cy, z = cx + (c2[0] - cx) * u, cy + (c2[1] - cy) * u, z + (c2[2] - z) * u
    M = cam(cx, cy, z + 0.03 * v, t, 0.5, 3.0)
    f = warp(duskp(), M)
    f = eaves(f, M, t, 1.0, 0.8, tw=0.2)
    return people(f, M, "fam_dark", NIGHTP, t)


def bush_string(M, t, pull=0.0, taut=0.0):
    """the string in BUSH: from the tree's branches down to the kid's hand (it jerks as he pulls), and from his hand down to a pile on the
    snow; taut = 1 snaps the tree end up-right out of the picture"""
    P = C["SP"]
    hx, hy = P["bush_hand"]
    bx, by = P["bush_end"]
    tx, ty = P["bush_taut"]
    jerk = 0.012 * math.sin(t * 9) * (1 - taut)
    up, n = [], 40
    for i in range(n):
        u = i / (n - 1)
        x0, y0 = bx + (hx - bx) * u, by + (hy - by) * u + 0.06 * math.sin(math.pi * u) * (1 - taut) + jerk * u
        x1, y1 = tx + (hx - tx) * u, ty + (hy - ty) * u
        up.append(at(M, x0 + (x1 - x0) * taut, y0 + (y1 - y0) * taut)[:2])
    px, py = P["bush_pile"]
    down = [at(M, hx + (px - hx) * u + 0.02 * math.sin(u * 9), hy + (py - hy) * u)[:2] for u in np.linspace(0, 1, 16)]
    pile = [at(M, x / SW, y / SH)[:2] for x, y in coil(px * SW, py * SH, 0.07 * SW, 2.5, 0.35, 0.5, 120)]
    return up, down + pile[::-1]


def s_pull(t):
    """HUSS HUSS HUSS (my own breath in the cold): me pulling the string off the bush, hand over hand; I pulled the last one off the bush"""
    P = C["SP"]
    v = t - C["T"]["H1"]
    k = pulse(t, C["B1"], 0.06, 0.04, 0.25)
    c = P["bushcam"]
    M = cam(c[0], c[1], c[2] + 0.03 * v + 0.015 * k, t, 0.4, 5.0, 0, -8 * k)
    f = warp(sat(pic("BUSH"), *P["bushg"]), M)
    zz = math.hypot(M[0, 0], M[0, 1])
    up, down = bush_string(M, t, 0.0, 0.0)

    def fn(c_, g):
        lstring(c_, down, 26 * zz, 22 * zz, 3.0 * zz, 3, 0.9, g, t, 0.2, seed=6)
        lstring(c_, up, 26 * zz, 22 * zz, 3.0 * zz, 1, 0.9, g, t, 0.2, seed=5)
    f = lit_strings(f, fn, 0.7)
    for j, b in enumerate(C["B1"]):   # breath clouds
        a = t - b
        if 0 <= a < 0.9:
            x, y, _ = at(M, *P["bush_mouth"])
            f = puffc(f, x + 60 * a + 20, y - 30 * a, 50 + 160 * a, 0.5 * (1 - a / 0.9))
    return f


def puffc(f, x, y, r, a):
    return f + layer(lambda c: halo(c, x, y, r, a, (0.85, 0.90, 1.0)))[..., :3] * 0.9


def s_back(t):
    """it pulled back: the string snaps taut up into the dark, out of my hands' reach; I'm jerked forward"""
    P = C["SP"]
    v = t - C["T"]["back"]
    yk = ease((t - kk("BACK")) / 0.08) if t >= kk("BACK") else 0.0
    c = P["bushcam"]
    M = cam(c[0] + 0.03 * yk, c[1], c[2] + 0.08 + 0.05 * v, t, 0.5, 5.0, 40 * yk, -20 * yk)
    f = warp(sat(pic("BUSH"), *P["bushg"]), M)
    zz = math.hypot(M[0, 0], M[0, 1])
    up, down = bush_string(M, t, 0.0, yk)

    def fn(c_, g):
        lstring(c_, down, 26 * zz, 22 * zz, 3.0 * zz, 3, 0.9, g, t, 0.2, seed=6)
        lstring(c_, up, 26 * zz, 22 * zz, 3.0 * zz, 1, 0.9, g, t, 0.2, seed=5)
    f = lit_strings(f, fn, 0.7)
    sx, sy = shake(t, 14 * pulse(t, [kk("BACK")], 0.03, 0.05, 0.3))
    return fz(f, 1.0 + punch(t, kk("BACK"), 0.06), sx, sy, -3 * yk)


def behind_house(f, M, t, spot, base=None, **k):
    """the creature standing behind the house (the house and trees in front, by depth), its long arms out, hands gripping the roof edges"""
    X, Y, h = feet(M, spot)
    b = f.copy() if base is None else base
    g = thing()
    s_ = h / g.Htot
    shy = Y - g.Lg * s_ - 400 * s_
    P = C["SP"]
    for side, key in ((-1, "armL"), (1, "armR")):
        hx, hy, _ = at(M, *P["grip"][0 if side < 0 else 1])
        k.setdefault(key, (X + side * 420 * s_, shy + 40 * s_ + 10 * math.sin(t * 1.3 + side), hx, hy, side * 0.4))
    f, o = itdraw(f, X, Y, h, t, **k)
    f = occlude(f, b, M, C["SP"]["d_dusk"], C["SP"]["dusk_d"])
    return f, o


def s_rise(t):
    """slow HUSS x3: the string runs up from the bush into the dark; its bulbs come on one by one, going up; the camera tilts up with them past
    the roof to a head of lights behind the house; its eyes come on with the third huss"""
    P = C["SP"]
    u = t - C["T"]["H2"]
    d = C["T"]["up"] - C["T"]["H2"]
    q = ease(u / max(0.5, 0.72 * d))
    a, b = P["risecam0"], P["risecam1"]
    M = cam(a[0], a[1] + (b[1] - a[1]) * q, a[2] + (b[2] - a[2]) * q, t, 0.4, 6.0, clamp=False)
    base = warp(darkp(0.4), M, cv2.BORDER_REFLECT)
    f = eaves(base.copy(), M, t, 1.0, 0.7, tw=0.2)
    e_on = ease((t - C["B2"][2]) / 0.12) if t >= C["B2"][2] else 0.0
    f, o = behind_house(f, M, t, P["c_behind"], base=f.copy(), night=1.0, glow=0.35 + 0.8 * q, eyes=e_on, look_at=1.0, look=(0.0, 0.4), mouth=0.0,
                        breath=1.5 * pulse(t, C["B2"], 0.16, 0.05, 0.4))
    # the string from the bush up to its hand, lighting up as it goes
    hx, hy = o["hands"][1]
    x0, y0, _ = at(M, *P["rise_from"])
    pts = [(x0 + (hx - x0) * j / 60 + 30 * math.sin(j * 0.3), y0 + (hy - y0) * j / 60) for j in range(61)]
    zz = math.hypot(M[0, 0], M[0, 1])

    def fn(c, g):
        lstring(c, pts, 30 * zz, 24 * zz, 3.2 * zz, 2, lambda uu: ease((q * 1.15 - uu) / 0.08), g, t, 0.1, seed=9)
    f = lit_strings(f, fn, 0.9)
    if e_on:
        f = eyeglow(f, o, e_on)
    return f


def s_up(t):
    """it went up and up (wide: the whole thing behind the house, glowing) / taller than the house (HOUSE line, IT line)"""
    P = C["SP"]
    v = t - C["T"]["up"]
    cx, cy, z = P["upcam"]
    M = cam(cx, cy, z + 0.02 * v, t, 0.4, 5.0, clamp=False)
    base = warp(darkp(0.4), M, cv2.BORDER_REFLECT)
    f = eaves(base.copy(), M, t, 1.0, 0.7, tw=0.2)
    f, o = behind_house(f, M, t, P["c_up"], base=f.copy(), night=1.0, glow=1.1, eyes=1.0, look_at=1.0, look=(0.0, 0.4), mouth=0.0)
    f = eyeglow(f, o, 0.8)
    rx, ry, _ = at(M, *P["roof_top"])
    C["_roof"] = (rx, ry)
    C["_ttop"] = o.get("top")
    return f


def skyp(k=0.6):
    """the night sky over the roof, filling the frame (for the close-ups of its face)"""
    def mk():
        top = darkp(k)[: int(SH * 0.44)]
        return cv2.GaussianBlur(cv2.resize(top, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 4)
    return need(f"skyp{k}", mk)


def face_it(t, z_add=0.0, dx=0.0, dy=0.0):
    """feet + height that put its head centre at spots 'facehead' (screen), zoomed by z_add"""
    hx, hy, h = C["SP"]["facehead"]
    h = h * (1 + z_add)
    fx, fy = thing().feet_for_head(hx + dx + 6 * math.sin(t * 1.3), hy + dy + 5 * math.sin(t * 1.7), h)
    return fx, fy, h


def s_said(t):
    """Dad said, don't let it see you: close on its face of lights against the night sky; its eye bulbs dark; its bulbs breathing"""
    v = t - C["T"]["said"]
    br = breathe(t)
    f, o = itdraw(skyp(0.6).copy(), *face_it(t, 0.05 * v), t, night=1.0, glow=0.75 + 0.35 * br, eyes=0.0, look_at=1.0, mouth=0.0, breath=br * 1.4)
    return f


def s_relax(t):
    """I said, relax. (me, at dusk) It's just lights. (its eyes come on, white-hot; its head turns to us)"""
    P = C["SP"]
    v = t - C["T"]["relax"]
    if t >= kk("JUST") - 0.04:
        u = t - kk("JUST")
        e = ease((u - 0.15) / 0.2)
        lk = -0.9 + 0.9 * ease(u / 0.35)
        f, o = itdraw(skyp(0.7).copy(), *face_it(t, 0.10 + 0.08 * u), t, night=1.0, glow=0.9 + 0.4 * e, eyes=max(0.0, e), look_at=1.0, look=(lk, 0.3 * e),
                      mouth=0.0, head_ang=0.35 * (1 - ease(u / 0.35)))
        return eyeglow(f, o, e) if e > 0 else f
    f = cv2.GaussianBlur(darkp(0.2), (0, 0), 8)
    f = warp(f, matrix(0.5, 0.55, 1.3))
    k_ = P["kidface"]
    f = kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t, grade=NIGHTP, wide=0.2)
    # coloured light on his face from the strings
    return f + layer(lambda c: halo(c, 300, 760, 520, 0.18, (1.0, 0.25, 0.2)))[..., :3] + layer(lambda c: halo(c, 820, 900, 520, 0.16, (0.2, 0.5, 1.0)))[..., :3]


SPRAY = [(-0.3, 0.2), (1.2, 0.35), (-0.2, 0.75), (1.25, 0.8), (0.1, -0.2), (0.9, 1.15)]


def s_attack(t):
    """fast huss x6: its face comes at the camera on every huss, its lights strobe, the grin opens; black"""
    P = C["SP"]
    H_ = C["HUSS"]
    if t >= kk("BLACK"):
        return np.zeros((H, W, 3), np.float32)
    n = sum(1 for h in H_ if t >= h - 0.02)
    k = pulse(t, H_, 0.05, 0.04, 0.25)
    f = darkp(1.0).copy()
    f = warp(f, matrix(0.5, 0.3, 1.2))
    g = thing()
    hh = 2600 + 520 * n + 300 * k
    fx, fy = g.feet_for_head(540 + 8 * math.sin(t * 13), 760 + 40 * n, hh)
    f, o = itdraw(f, fx, fy, hh, t, night=1.0, glow=0.6 + 1.2 * k, eyes=1.0, look_at=1.0, look=(0.0, 0.1), mouth=min(1.25, 0.25 + 0.15 * n + 0.4 * k),
                  wide=0.6, lean=0.03 * math.sin(t * 7))
    f = eyeglow(f, o, 1.0)
    sx, sy = shake(t, 10 * k + 2 * n)
    return fz(f, 1.0 + 0.03 * k, sx, sy)


def wave_mask(y0):
    """bulbs above screen row y0 are out"""
    return np.clip((yy - y0) / 40.0, 0, 1).astype(np.float32)


def s_wasnt(t):
    """it wasn't just lights: wide, the whole thing glowing behind the house; its lights go out in a wave from the head down, until only its
    two eyes are left in the dark"""
    P = C["SP"]
    v = t - C["T"]["wasnt"]
    cx, cy, z = P["upcam"]
    M = cam(cx, cy, z + 0.02 * v, t, 0.4, 5.5, clamp=False)
    base = warp(darkp(0.8), M, cv2.BORDER_REFLECT)
    off = (t - kk("WASNT")) / 0.55 if t >= kk("WASNT") else 0.0
    wy = -200 + 2400 * ease(off)
    f = eaves(base.copy(), M, t, 1.0 - 0.6 * ease(off), 0.6, tw=0.2)
    f, o = behind_house(f, M, t, P["c_up"], base=f.copy(), night=1.0 + 0.4 * ease(off), glow=1.1, wave=wave_mask(wy) if off > 0 else None, eyes=1.0,
                        look_at=1.0, look=(0.0, 0.4), mouth=0.0)
    return eyeglow(f, o, 1.0)


def s_what(t):
    """it was what they were wrapped around: close, in the dark: only its eyes and its grin of little white bulbs; on 'wrapped' the grin
    stretches wider and the eyes go wide"""
    v = t - C["T"]["what"]
    w_ = ease((t - kk("WRAP2")) / 0.2) if t >= kk("WRAP2") else 0.0
    f = skyp(1.0) * 0.6
    f, o = itdraw(f, *face_it(t, -0.25 + 0.06 * v, 0, 120), t, night=1.55, glow=0.0, eyes=1.0, look_at=1.0, look=(0.0, 0.3), mouth=0.0,
                  grin=1.0 + 0.8 * w_, wide=0.9 * w_)
    return fz(eyeglow(f, o, 1.0 + 0.3 * w_), 1.0 + punch(t, kk("WRAP2"), 0.05))


def wrap_helix(x, y, h, t0, t, turns=6.0):
    """a string wound round a standing person (feet x, y; h tall) from the feet up; only the front of each turn; grows from t0"""
    k = ease((t - t0) / 0.5)
    pts, segs = [], []
    n = 240
    for i in range(n):
        u = i / (n - 1)
        if u > k:
            break
        a = u * turns * 2 * math.pi
        px = x + 0.20 * h * math.sin(a) * (0.9 - 0.2 * u)
        py = y - h * 0.05 - u * h * 0.86 + 0.03 * h * math.cos(a)
        if math.cos(a) > -0.15:
            pts.append((px, py))
        elif pts:
            segs.append(pts)
            pts = []
    if pts:
        segs.append(pts)
    return segs


def s_want(t):
    """and it wanted its string back: me in the dark yard; the string whips round me from my feet up, its bulbs flaring; I'm lifted off the snow"""
    P = C["SP"]
    v = t - C["T"]["want"]
    c = P["wantcam"]
    M = cam(c[0], c[1], c[2] + 0.04 * v, t, 0.5, 7.0)
    f = warp(darkp(0.6), M)
    f = eaves(f, M, t, 1.0, 0.6, tw=0.2)
    gx, gy, ht = P["kid_want"]
    lift = ease((t - kk("YANK") - 0.1) / 0.6) if t >= kk("YANK") else 0.0
    x, y, zz = at(M, gx, gy)
    h = ht * SH * zz
    y -= 260 * lift
    f = shadow(f, x, y + 260 * lift, 0.2 * h, 0.02 * h, 0.4 * (1 - lift))
    f = cut("K_full").draw(f, x, y, h, 0.02 * math.sin(t * 9) * lift, NIGHTP)
    segs = wrap_helix(x, y, h, kk("YANK") - 0.35, t)

    def fn(c_, g):
        for j, s_ in enumerate(segs):
            lstring(c_, s_, 24, 21, 3.2, j, 1.0, g, t, 0.15, seed=20 + j)
        # the string's other end goes up out of the picture
        if segs:
            x1, y1 = segs[-1][-1]
            lstring(c_, [(x1, y1), (x1 + 80, y1 - 500), (x1 + 120, -60)], 26, 22, 3.2, 3, 1.0, g, t, 0.15, seed=30)
    f = lit_strings(f, fn, 0.9)
    f = f + layer(lambda c_: halo(c_, x, y - h * 0.5, h * 0.7, 0.25 * min(1.0, 2 * ease((t - kk("YANK") + 0.35) / 0.5)), (1.0, 0.6, 0.4)))[..., :3]
    sx, sy = shake(t, 10 * pulse(t, [kk("YANK")], 0.03, 0.05, 0.3))
    return fz(f, 1.0 + punch(t, kk("YANK"), 0.05), sx, sy)


def s_now(t):
    """now there's eleven strings on our house: the house at night, every roof line lit, and on the porch roof a small glowing bundle of string in
    the shape of a kid (counter 11)"""
    P = C["SP"]
    v = t - C["T"]["now"]
    cx, cy, z = P["nowcam"]
    M = cam(cx, cy, z + 0.03 * v, t, 0.4, 8.0)
    f = warp(darkp(0.5), M)
    f = eaves(f, M, t, 1.0, 0.9, tw=0.25)
    gx, gy, ht = P["kid_roof"]
    x, y, zz = at(M, gx, gy)
    h = ht * SH * zz
    f = cut("K_full").draw(f, x, y, h, 0.0, (0.30, 0.26, 0.26))
    segs = wrap_helix(x, y, h, -9, t, 7.0)

    def fn(c_, g):
        for j, s_ in enumerate(segs):
            lstring(c_, s_, 9 * zz, 8 * zz, 1.4 * zz, j, 1.0, g, t, 0.3, seed=40 + j)
    f = lit_strings(f, fn, 1.0)
    C["_kroof"] = (x, y - h * 0.5)
    return f


def s_me(t):
    """and one of them is me: close on me at night, wound in a lit string across my chest and shoulders, coloured light on my face"""
    P = C["SP"]
    v = t - C["T"]["me"]
    f = cv2.GaussianBlur(darkp(0.8), (0, 0), 10)
    f = warp(f, matrix(0.5, 0.3, 1.4))
    k_ = P["kidface"]
    X, Y, s = k_[0], k_[1], k_[2] * (1.04 + 0.03 * v)
    f = kid(f, X, Y, s, t, grade=(0.55, 0.45, 0.45), wide=0.5)
    f = f + layer(lambda c: halo(c, 260, 900, 480, 0.30, (1.0, 0.2, 0.15)))[..., :3] + layer(lambda c: halo(c, 840, 1000, 480, 0.26, (0.2, 0.5, 1.0)))[..., :3] \
        + layer(lambda c: halo(c, 540, 1500, 600, 0.22, (0.2, 1.0, 0.35)))[..., :3]
    lines = P["me_strings"]

    def fn(c, g):
        for j, line in enumerate(lines):
            pts = [(x + 10 * math.sin(t * 2 + j + i), y + 6 * math.sin(t * 2.3 + i)) for i, (x, y) in enumerate(line)]
            lstring(c, pts, 60, 52, 7.0, j * 2, 1.0, g, t, 0.25, seed=50 + j)
    f = lit_strings(f, fn, 0.9)
    return fz(f, 1.0 + punch(t, kk("ME"), 0.05))


def s_D(t):
    """'Leave that one up all year, champ!' - Dad at dusk, grinning, the porch light on him"""
    v = t - C["T"]["D"]
    f = cv2.GaussianBlur(duskp(), (0, 0), 10)
    f = warp(f, matrix(0.5, 0.5, 1.2))
    X, Y, s = C["SP"]["dadface"]
    m = float(C["dmouth"][min(len(C["dmouth"]) - 1, int(t * FPS_))])
    f = who("D_smile").draw(f, X, Y, s * (1.06 + 0.04 * v), 0.012 * math.sin(t * 1.8), np.array((0.85, 0.85, 0.92), np.float32), mouth=max(0.3, m * 1.1), rest=0.3,
                            lid=blinkt(t, 2.2), wide=0.0)
    return f + layer(lambda c: halo(c, 760, 700, 700, 0.18, (1.0, 0.75, 0.4)))[..., :3]


def s_end(t):
    P = C["SP"]
    v = t - C["T"]["END"]
    cx, cy, z = P["endcam"]
    M = cam(cx, cy, z + 0.02 * v, t, 0.3, 1.0)
    f = warp(darkp(0.5), M)
    f = eaves(f, M, t, 1.0, 0.8, tw=0.3)
    X, Y, h = feet(M, P["c_end"])
    f, o = itdraw(f, X, Y, h, t, night=1.0, glow=1.0, eyes=1.0, look_at=1.0, look=(0.0, 0.3), mouth=0.3 + 0.3 * abs(math.sin(t * 4.5)))
    f = eyeglow(f, o, 0.9)
    return f * 0.72


ORDER_SHOTS = (("D", s_D), ("me", s_me), ("now", s_now), ("want", s_want), ("what", s_what), ("wasnt", s_wasnt), ("HUSS", s_attack), ("relax", s_relax),
               ("said", s_said), ("up", s_up), ("H2", s_rise), ("back", s_back), ("H1", s_pull), ("five", s_dark), ("dark", s_dark), ("on", s_on),
               ("plug", s_plug), ("eleven", s_count), ("count", s_count), ("stakes", s_stakes))


def shot(t):
    T = C["T"]
    if t >= T["END"] - 0.06:
        return s_end(t)
    for k, fn in ORDER_SHOTS:
        if t >= T[k] - 0.06:
            if k == "pull" or k == "H1":
                return s_pull(t)
            return fn(t)
    return s_hook(t)


# ---------------- words on screen ----------------
HOT = {"never", "lights", "dark.", "dark,", "dark", "wrapped", "ten", "eleven.", "eleven", "last", "plugged", "on.", "five", "pulled", "back.", "up",
       "taller", "house.", "see", "lights.", "wasn't", "string", "me.", "champ!", "year,"}
REDK = {"on", "back", "up", "said", "wasnt", "what", "want", "me"}


def words(c, t):
    T = C["T"]
    nocap = False
    if t < T["stakes"] - 0.06:
        text(c, "IN THIS TOWN #24", W / 2, 150, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, max(0, (T["stakes"] - 0.06 - t) / 0.15)))
    if T["count"] - 0.06 <= t < T["plug"] - 0.06 and C.get("_count"):
        n = C["_count"]
        text(c, str(n), 900, 300, 200 if n < 11 else 250, YEL if n < 11 else RED, scale=1.0 + 0.15 * (n == 11))
        if t >= kk("ELEVEN") + 0.15:
            ring_(c, C11[0], C11[1], 175, 1.0, (t - kk("ELEVEN") - 0.15) / 0.25)
    if T["plug"] - 0.06 <= t < T["on"] - 0.06 and t >= kk("PLUG"):
        popt(c, "NOT PLUGGED IN", W / 2, 330, 104, YEL, t, kk("PLUG"), -0.04)
    if T["on"] - 0.06 <= t < T["dark"] - 0.06 and t >= kk("STILL"):
        popt(c, "STILL ON", W / 2, 330, 150, RED, t, kk("STILL"), 0.04)
    if T["five"] - 0.06 <= t < T["H1"] - 0.06 and t >= kk("FIVE"):
        popt(c, "5:00 PM", 830, 300, 96, WHT, t, kk("FIVE"), 0.05)
    for k, ht in enumerate(C["B1"]):
        a = t - ht
        if 0 <= a < 0.6 and T["H1"] - 0.06 <= t < T["pull"] - 0.06:
            px, py = ((260, 520), (830, 600), (320, 1240))[k]
            text(c, "HUSS", px, py, (120, 135, 150)[k], WHT, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.6 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    for k, ht in enumerate(C["B2"]):
        a = t - ht
        if 0 <= a < 0.7 and T["H2"] - 0.06 <= t < T["up"] - 0.06:
            px, py = ((820, 1100), (240, 1250), (790, 1450))[k]
            text(c, "HUSS", px, py, (130, 150, 185)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(0.12, -0.10, 0.04)[k])
    if T["up"] - 0.06 <= t < T["said"] - 0.06 and t >= kk("HOUSEW") + 0.2 and C.get("_roof"):
        rx, ry = C["_roof"]
        if 0 < ry < H:
            c.set_source_rgba(1, 0.2, 0.2, 0.95), c.set_line_width(9), c.set_dash([30, 18])
            c.move_to(rx - 300, ry), c.line_to(rx + 300, ry), c.stroke(), c.set_dash([])
            text(c, "HOUSE", rx - 160, ry + 60, 66, RED)
        if t >= kk("HOUSEW") + 0.4 and C.get("_ttop"):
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
    if T["now"] - 0.06 <= t < T["me"] - 0.06 and t >= kk("ELEV2"):
        popt(c, "11", 880, 300, 240, RED, t, kk("ELEV2"), 0.05)
    if t >= kk("EC") + 0.10:
        P_ = kk("EC")
        popt(c, "WOULD YOU TAKE THEM", W / 2, 215, 100, YEL, t, P_ + 0.12, -0.02)
        popt(c, "DOWN AFTER DARK?", W / 2, 345, 100, YEL, t, P_ + 0.22, -0.02)
        popt(c, "YES", 270, 1640, 170, WHT, t, P_ + 0.55, -0.06)
        popt(c, "NO", 810, 1640, 170, RED, t, P_ + 0.70, 0.06)
        if t > P_ + 0.9:
            text(c, "IN THIS TOWN #24", W / 2, 1800, 60, WHT, alpha=min(1, (t - P_ - 0.9) / 0.2))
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
