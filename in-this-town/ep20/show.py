"""In This Town #20 "The Extra Second": the pictures. Every shot is keyed to the spoken lines (T[...]); no picture stays longer than ~2.5 s.
tinsel.py = THE EXTRA SECOND (a far-too-tall party guest of hot-magenta tinsel, gold star glasses, a party blower in its teeth) on balloon.py's skeleton;
the MIDNIGHT VIDEO (a selfie video at the family's New Year's hug) is composed live (`vscene`) and shown full screen with a REC overlay or inside a phone
drawn in code (`phone`), so the thing can move closer in the footage every time it is watched; people.py = the kid / Mom; engine25.py = camera, grain,
captions. The living room, couch, hallway and family pictures are #13-#19's."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from people import Face
from tree import affine, paste, prem
from sweep import comp
from balloon import Bal
from tinsel import Tin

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


def bal():
    return need("bal", lambda: Bal(IMG))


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




# ================= #20: THE EXTRA SECOND =================
def thing():
    return need("thing", lambda: Tin(IMG))


def stand(f, M, t, key, grade=None, out=None, spot=None, **k):
    """the creature standing at picture point (gx, gy) (its feet), ht = height in picture heights (feet to the top of its head)"""
    gx, gy, ht = spot or C["SP"][key]
    x, y, z = at(M, gx, gy)
    h = ht * SH * z
    g = thing()
    s = h / g.Htot
    o = {} if out is None else out
    k.setdefault("breath", breathe(t))
    hipy = y - g.Lg * s
    sw = 18 * s * math.sin(t * 1.4)
    k.setdefault("armL", (x - 230 * s, hipy - 250 * s, x - 260 * s + sw, hipy + 230 * s))
    k.setdefault("armR", (x + 230 * s, hipy - 250 * s, x + 260 * s - sw, hipy + 230 * s))
    f = shadow(f, x, y, 0.16 * h, 0.018 * h, 0.35)
    f = g.draw(f, x, y, h, grade=grade, out=o, t=t, **k)
    o["s"], o["x"], o["y"] = s, x, y
    return f, o


def conf(t, t0=0.0, n=60, seed=11, a=0.95):
    def fn(cc):
        r = np.random.default_rng(seed)
        for j in range(n):
            x = r.uniform(0, W) + 40 * math.sin(t * 2 + j)
            y = (r.uniform(-H, 0) + (t - t0) * r.uniform(500, 900)) % (H + 100) - 50
            cc.save(), cc.translate(x, y), cc.rotate(t * 5 + j)
            cc.rectangle(-10, -5, 20, 10)
            col = ((0.98, 0.80, 0.25), (1.0, 0.15, 0.62), (0.95, 0.95, 0.97))[j % 3]
            cc.set_source_rgba(*col, a), cc.fill(), cc.restore()
    return layer(fn)


def party(f):
    """the midnight look: lamps on, a little darker and warmer than day"""
    return sat(f, 1.12, 1.08, (0.86, 0.88, 0.98))


def vscene(t, stage, zoom=None, look=(0.0, 0.0), look_at=0.0, eyes=1.0, mouth=0.0, head_ang=0.0, kidwide=0.0, out=None, frozen=None):
    """the MIDNIGHT VIDEO: a selfie at the family's New Year's hug in the living room. stage 0: just us; 1: it, far back by the window; 2: behind the
    couch; 3: right behind me, its hand on my shoulder; 4: its face, close; 5: it holds the phone where I was, I am far back. zoom = (cx, cy, z) camera."""
    P = C["SP"]
    tt = t if frozen is None else frozen
    cx, cy, z = zoom or P["vcam"]
    M = cam(cx, cy, z, tt, 0.9, 8.0)
    f = party(warp(pic("LRD"), M))
    f = decor(f, M, tt)
    o = {} if out is None else out
    kw = dict(look=look, look_at=look_at, eyes=eyes, mouth=mouth, head_ang=head_ang, grade=P["itg"])
    if stage in (1, 2):
        f, oo = stand(f, M, tt, "v%d" % stage, **kw)
        o["it"] = oo
    pp = {}
    f = people(f, M, "vfam", t=tt, out=pp)
    o["fam"] = [pp[n] for n in P["vfam"]]
    if stage == 5:   # me, small and pale, far back where it stood; it holds the phone
        bx, by, bh = P["vback"]
        x, y, zz = at(M, bx, by)
        f = cut("K_full").draw(f, x, y, bh * SH * zz, 0.0, (0.78, 0.80, 0.92))
        o["me"] = (x, y - bh * SH * zz * 0.85)
    if stage in (3, 4):
        g = thing()
        gx, gy, ht = P["v3"] if stage == 3 else P["v4"]
        x, y, zz = at(M, gx, gy)
        h = ht * SH * zz
        s = h / g.Htot
        sh = P["selfie"]
        kw2 = dict(kw)
        if stage == 3:   # its right hand comes down on my shoulder
            kw2["armL"] = (sh[0] - 330, sh[1] - 900, sh[0] - 140, sh[1] - 330)
        f, oo = stand(f, M, tt, None, spot=(gx, gy, ht), **kw2)
        o["it"] = oo
    if stage != 5:
        X, Y, s = P["selfie"]
        f = who("K_talk").draw(f, X + 6 * math.sin(tt * 1.3), Y + 5 * math.sin(tt * 1.7), s, -0.05, np.array((1.0, 0.98, 1.0), np.float32),
                               mouth=0.12 + 0.3 * kidwide, lid=blinkt(tt, 3.1) * (1 - kidwide), wide=kidwide)
        o["kid"] = (X - 40, Y - 760 * s)
        if stage == 3:   # the hand again on top of my shoulder
            g = thing()
            oo = o["it"]
            hx, hy = oo["hands"][0]
            L = np.zeros((H, W, 4), np.float32)
            g.sprite(L, "hand", g.J["hand"]["wrist"], hx, hy, -oo["s"] * 0.85, oo["s"] * 0.85, 0.5)
            f = comp(f, L, None, None, 1.0)
    else:
        g = thing()
        hx, hy = P["v5h"]
        h = P["v5ht"]
        fx, fy = g.feet_for_head(hx, hy, h)
        f = g.draw(f, fx, fy, h, grade=P["itg"], t=tt, breath=breathe(tt), look_at=1.0, look=(0.0, 0.1), eyes=1.0, mouth=0.0, lean=-0.06,
                   armL=(fx - 400, fy - 1500, fx - 520, fy - 2100))
        o["it"] = {"head": (hx, hy)}
    f = over(f, conf(tt, 0.0, 40, 5, 0.8))
    return f


def rec(c, t, secs, live=False, alpha=1.0):
    """the phone camera's REC overlay: corner brackets, a blinking red dot, a timecode"""
    c.set_source_rgba(1, 1, 1, 0.85 * alpha), c.set_line_width(7)
    for x, y, dx, dy in ((70, 260, 1, 1), (W - 70, 260, -1, 1), (70, 1560, 1, -1), (W - 70, 1560, -1, -1)):
        c.move_to(x, y + dy * 90), c.line_to(x, y), c.line_to(x + dx * 90, y), c.stroke()
    if (t * 2) % 2 < 1.3:
        c.arc(118, 330, 19, 0, 2 * math.pi), c.set_source_rgba(1, 0.12, 0.12, alpha), c.fill()
    c.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(46)
    c.move_to(150, 347), c.set_source_rgba(1, 1, 1, alpha), c.show_text("REC")
    tc = "LIVE" if live else "00:00:%02d" % int(secs)
    e = c.text_extents(tc)
    c.move_to(W - 110 - e[4], 347)
    c.set_source_rgba(*((1, 0.2, 0.2) if live else (1, 1, 1)), alpha), c.show_text(tc)


def phone(f, t, vid, secs, total, live=False, z=1.0, tilt=0.0, cx=540, cy=930, glitch=0.0, knob=None):
    """a phone held up in front of us, the midnight video playing on it: progress bar, the time, the video's length (or LIVE)"""
    sw, sh = int(640 * z), int(1138 * z)
    v = cv2.resize(vid, (sw, sh), interpolation=cv2.INTER_AREA)
    if glitch > 0:
        r = np.random.default_rng(int(t * 30))
        for _ in range(int(6 * glitch)):
            y0 = int(r.uniform(0, sh - 40))
            v[y0:y0 + 30] = np.roll(v[y0:y0 + 30], int(r.uniform(-60, 60)), 1)
        v[..., 2] = np.clip(v[..., 2] * (1 + 0.4 * glitch), 0, 255)
    Mx = cv2.getRotationMatrix2D((sw / 2, sh / 2), -math.degrees(tilt), 1.0)
    Mx[0, 2] += cx - sw / 2
    Mx[1, 2] += cy - sh / 2
    vv = cv2.warpAffine(v, Mx, (W, H))
    m = cv2.warpAffine(np.ones((sh, sw), np.float32), Mx, (W, H))[..., None]
    f = f * (1 - m) + vv * m

    def ui(c):
        c.save(), c.translate(cx, cy), c.rotate(tilt)
        bw, bh, r = sw + 44 * z, sh + 60 * z, 70 * z
        c.new_path()
        c.arc(-bw / 2 + r, -bh / 2 + r, r, math.pi, 1.5 * math.pi), c.arc(bw / 2 - r, -bh / 2 + r, r, 1.5 * math.pi, 0)
        c.arc(bw / 2 - r, bh / 2 - r, r, 0, 0.5 * math.pi), c.arc(-bw / 2 + r, bh / 2 - r, r, 0.5 * math.pi, math.pi), c.close_path()
        c.rectangle(sw / 2, -sh / 2, -sw, sh)   # the screen is a hole in the body
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        c.set_source_rgba(0.06, 0.06, 0.07, 1), c.fill_preserve()
        c.set_source_rgba(0.35, 0.35, 0.38, 1), c.set_line_width(5 * z), c.stroke()
        c.set_fill_rule(cairo.FILL_RULE_WINDING)
        c.rectangle(-60 * z, -sh / 2 + 10 * z, 120 * z, 26 * z), c.set_source_rgba(0, 0, 0, 1), c.fill()     # the camera notch
        # the player: a dark band, progress bar, times
        y0 = sh / 2 - 150 * z
        g = cairo.LinearGradient(0, y0 - 60 * z, 0, sh / 2)
        g.add_color_stop_rgba(0, 0, 0, 0, 0), g.add_color_stop_rgba(1, 0, 0, 0, 0.75)
        c.rectangle(-sw / 2, y0 - 60 * z, sw, sh / 2 - y0 + 60 * z), c.set_source(g), c.fill()
        x0, x1 = -sw / 2 + 40 * z, sw / 2 - 40 * z
        u = min(1.0, secs / max(total, 1e-3)) if knob is None else knob
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgba(1, 1, 1, 0.45), c.set_line_width(10 * z), c.move_to(x0, y0), c.line_to(x1, y0), c.stroke()
        c.set_source_rgba(1, 0.15, 0.2, 1), c.move_to(x0, y0), c.line_to(x0 + (x1 - x0) * u, y0), c.stroke()
        c.arc(x0 + (x1 - x0) * u, y0, 18 * z, 0, 2 * math.pi), c.fill()
        c.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(44 * z)
        c.move_to(x0, y0 + 70 * z), c.set_source_rgba(1, 1, 1, 1), c.show_text("0:%02d" % int(secs))
        if live:
            tx = "● LIVE"
            c.set_source_rgba(1, 0.2, 0.2, 1)
        else:
            tx = "0:%02d" % int(total)
            c.set_source_rgba(1, 1, 1, 1)
        e = c.text_extents(tx)
        c.move_to(x1 - e[4], y0 + 70 * z), c.show_text(tx)
        c.set_font_size(34 * z)
        c.move_to(x0, -sh / 2 + 80 * z), c.set_source_rgba(1, 1, 1, 0.9), c.show_text("midnight.mp4")
        c.restore()
    return over(f, layer(ui))


def roomsoft(grade="warm"):
    def mk():
        q = cv2.GaussianBlur(pic("LR"), (0, 0), 16)
        return warm(q) * 0.78 if grade == "warm" else morning(q) * 0.8 if grade == "morn" else night(q)
    return need("rs_" + grade, mk)


# ---------------- the shots ----------------
def s_hook(t):
    """frame 1: the bright living room (New Year's balloons up), IT stands centred, whole, magenta; the kid in front talking"""
    P = C["SP"]
    cx, cy, z = P["hook"]
    z += 0.04 * ease(t / 3.0)
    K = C["BACKW"]
    u = ease((t - K) / 0.14) if t >= K else 0.0
    if u:
        c2 = P["hook2"]
        z, cx, cy = z + (c2[2] - z) * u + 0.05 * (t - K), cx + (c2[0] - cx) * u, cy + (c2[1] - cy) * u
    M = cam(cx, cy, z, t, 0.6, 0.0)
    f = warp(pic("LR"), M)
    f = decor(f, M, t)
    eyes = 0.1 + 0.9 * ease((t - C["EYE0"]) / 0.15)
    f, o = stand(f, M, t, "c_hook", eyes=eyes, look_at=1.0, look=(0.0, 0.25), lean=0.01 * math.sin(t * 1.3), grade=P["itg"],
                 mouth=0.0, head_ang=0.06 * math.sin(t * 1.1))
    f = sat(f, *P["hookg"])
    if t < K + 0.10:
        k_ = P["kid"]
        f = kid(f, k_[0] - 1000 * ease((t - K + 0.02) / 0.12), k_[1], k_[2], t, wide=0.4)
    return f


def s_stakes(t):
    """every time you watch it, it gets one second longer: the phone, the midnight video playing; on "second" 0:10 -> 0:11"""
    v = t - C["T"]["stakes"]
    f = warp(roomsoft(), cam(0.5, 0.5, 1.1, t, 0.4, 1.0))
    sec = C["SECW"]
    tot = 10 if t < sec else 11
    pos = min(tot, 8.5 + 1.5 * v / max(0.1, sec - C["T"]["stakes"]))
    vid = vscene(t, 0)
    return phone(f, t, vid, pos, tot, z=1.0 + 0.04 * v + punch(t, sec, 0.05), tilt=-0.03 + 0.01 * math.sin(t * 1.4))


def s_four(t):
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
    """at midnight, I filmed us hugging. Ten seconds.: the selfie video full screen, REC, the timecode runs to 10 on "Ten" """
    v = t - C["T"]["hug"]
    f = vscene(t, 0)
    sx, sy = shake(t, 3)
    return fz(f, 1.0 + 0.02 * v, sx, sy)


def hugsecs(t):
    t0, t1 = C["T"]["hug"], C["TENS"]
    return min(10, max(0, (t - t0) / max(0.1, t1 - t0) * 10))


def couch(t, z, grade="morn", glow=0.5, seed=2.0, cy=0.42):
    M = cam(0.5, cy, z, t, 0.35, seed)
    f = warp(pic("COUCH"), M)
    f = morning(f) if grade == "morn" else night(f, 0.8)
    g = np.exp(-(((xx - 520) / 380) ** 2 + ((yy - 1050) / 520) ** 2))[..., None] * glow   # the phone's blue light on him
    return f * (1 - 0.35 * g) + np.array((255, 220, 190), np.float32) * 0.35 * g, M


def s_watch(t):
    v = t - C["T"]["watch"]
    f, _ = couch(t, 1.08 + 0.05 * v)
    return f


def s_eleven(t):
    """eleven seconds: the phone: 0:11"""
    v = t - C["T"]["eleven"]
    f = warp(roomsoft("morn"), cam(0.5, 0.5, 1.1, t, 0.4, 1.5))
    vid = vscene(t, 1, frozen=C["T"]["eleven"])
    return phone(f, t, vid, min(11, 10 + 3 * v), 11, z=1.05 + 0.06 * v + punch(t, C["T"]["eleven"], 0.05))


def s_five(t):
    """and in the extra second, there were five of us: the video full screen, frozen on the 11th second; 1 2 3 4 ... 5, far back by the window"""
    P = C["SP"]
    v = t - C["T"]["five"]
    o = {}
    k = ease((t - C["FIVE"]) / 0.35)
    c0, c1 = P["vcam"], P["fivecam"]
    zc = [c0[i] + (c1[i] - c0[i]) * k for i in range(3)]
    f = vscene(t, 1, zoom=zc, out=o, frozen=C["T"]["five"] + 0.02 * v)
    C["_v5"] = o
    return f


def s_again(t):
    v = t - C["T"]["again"]
    f, _ = couch(t, 1.30 + 0.06 * v, cy=0.36, glow=0.7)
    return f


def s_twelve(t):
    """twelve: the video again: it is behind the couch now, bigger"""
    v = t - C["T"]["twelve"]
    f = vscene(t, 2, zoom=(0.62, 0.55, 1.25 + 0.05 * v), look_at=0.4)
    return fz(f, 1.0 + punch(t, C["T"]["twelve"], 0.05))


def s_snore(t):
    """the slow huss: close on its head in the video, breathing, the eyes open on the third"""
    P = C["SP"]
    v = t - C["T"]["H1"]
    eyes = 0.12 + 0.88 * ease((t - C["EYES1"]) / 0.12)
    c = P["snorecam"]
    k = pulse(t, C["B1"], 0.12, 0.05, 0.35)
    f = vscene(t, 2, zoom=(c[0], c[1], c[2] + 0.05 * v + 0.05 * k), eyes=eyes, look_at=1.0, look=(0.0, 0.3))
    return f


def s_couch(t):
    """it was right behind the couch: the video, medium, a red arrow"""
    v = t - C["T"]["couch"]
    o = {}
    f = vscene(t, 2, zoom=(0.66, 0.6, 1.4 + 0.04 * v), look_at=1.0, look=(0.0, 0.3), out=o)
    C["_vc"] = o
    return f


def s_door(t):
    P = C["SP"]
    v = t - C["T"]["door"]
    k = ease(v / 1.0)
    cx, cy, z = P["doorcam"]
    M = cam(cx, cy - P["tilt"] * k, z, t, 0.4, 5.0)
    f = warp(need("hallm", lambda: morning(pic("HALL"))), M)
    o = {}
    f, o = stand(f, M, t, "c_door", grade=P["itg"], out=o, look_at=1.0, look=(0.0, 0.3), lean=-0.02, eyes=1.0)
    dx, dy, _ = at(M, *P["doortop"])
    C["_dtop"] = (dx, dy)
    C["_ttop"] = o.get("top")
    return f


def s_dont(t):
    P = C["SP"]
    v = t - C["T"]["dont"]
    f = warp(roomsoft("morn"), cam(0.5, 0.5, 1.1, t, 0.5, 3.0))
    X, Y, s = P["momface"]
    return who("M_smile").draw(f, X + 2.0 * math.sin(t * 41), Y, s * (1.04 + 0.04 * v), 0.01 * math.sin(t * 1.8), np.array((0.92, 0.86, 0.84), np.float32),
                               mouth=0.2, rest=0.2, lid=blinkt(t, 1.4), wide=0.8)


def s_relax(t):
    """I said, relax. (the kid) It's just a video. (the phone: in the video its head turns to the camera)"""
    P = C["SP"]
    v = t - C["T"]["relax"]
    if t >= C["JUST"] - 0.04:
        u = t - C["JUST"]
        f = warp(roomsoft("morn"), cam(0.5, 0.5, 1.1, t, 0.4, 4.0))
        vid = vscene(t, 2, zoom=(0.66, 0.5, 1.6 + 0.08 * u), look_at=ease(u / 0.4), look=(0.0, 0.3), head_ang=0.2 * ease(u / 0.6))
        return phone(f, t, vid, 12, 12, z=1.08 + 0.05 * u)
    f = warp(roomsoft("morn"), cam(0.5, 0.5, 1.2, t, 0.4, 2.0))
    k_ = P["kidface"]
    return kid(f, k_[0], k_[1], k_[2] * (1.02 + 0.03 * v), t, grade=(1.0, 0.98, 0.98), wide=0.1)


def s_thirteen(t):
    """I watched it again. Thirteen.: the phone: 0:13, it is right behind me in the video"""
    v = t - C["T"]["thirteen"]
    th = C["THIRT"]
    f = warp(roomsoft("morn"), cam(0.5, 0.5, 1.1, t, 0.4, 6.0))
    if t < th:
        f, _ = couch(t, 1.18 + 0.05 * v, glow=0.8)
        return f
    vid = vscene(t, 3, look_at=1.0, look=(0.15, 0.4), kidwide=0.0)
    return phone(f, t, vid, 12.5 + (t - th), 13, z=1.06 + 0.06 * (t - th) + punch(t, th, 0.06))


def s_hand(t):
    """its hand was on my shoulder: the video full screen, close on the hand"""
    P = C["SP"]
    v = t - C["T"]["hand"]
    c = P["handcam"]
    f = vscene(t, 3, zoom=(c[0], c[1], c[2] + 0.06 * v), look_at=1.0, look=(0.1, 0.45), kidwide=0.0)
    return f


def arms_on(f, t, k, grade, shx=(430, 690), shy=980):
    """its long tinsel arms come down from above onto my shoulders (head and body out of frame)"""
    g = thing()
    s = 0.55
    hx = [shx[0], shx[1]]
    y = -900 + (shy + 900) * ease(k)
    L = np.zeros((H, W, 4), np.float32)
    for i, x in enumerate(hx):
        sg = -1 if i == 0 else 1
        p0 = (x + sg * 260, -400)
        el = (x + sg * 160, y - 420)
        a1 = g.seg(L, p0, el, s, 0.95)
        a2 = g.seg(L, el, (x, y), s, 0.9)
        g.bulb(L, el, s, (a1 + a2) / 2, None, 0.9)
        g.sprite(L, "hand", g.J["hand"]["wrist"], x, y, s * 0.95 * (1 if i == 0 else -1), s * 0.95, a2 + sg * 0.25)
    return comp(f, L, None, None, 1.0)


def s_felt(t):
    """and I felt it: me on the couch, a long magenta hand lands on my shoulder"""
    v = t - C["T"]["felt"]
    f, _ = couch(t, 1.22 + 0.04 * v, glow=0.6)
    k = ease((t - C["FELT"] + 0.25) / 0.3)
    g = thing()
    L = np.zeros((H, W, 4), np.float32)
    x, y = 700, -700 + (1010 + 700) * k
    el = (900, y - 520)
    a1 = g.seg(L, (1150, -300), el, 0.55, 0.95)
    a2 = g.seg(L, el, (x, y), 0.55, 0.9)
    g.bulb(L, el, 0.55, (a1 + a2) / 2, None, 0.9)
    g.sprite(L, "hand", g.J["hand"]["wrist"], x, y, -0.55, 0.55, a2 - 0.3)
    f = comp(f, L, None, None, 1.0)
    sx, sy = shake(t, 9 * pulse(t, [C["FELT"]], 0.05, 0.05, 0.4))
    return fz(f, 1.0 + punch(t, C["FELT"], 0.07), sx, sy)


def s_attack(t):
    """fast huss x6: the video, its face coming at the camera on every huss (0:14 .. 0:19), the blower unrolls at us; black"""
    P = C["SP"]
    H_ = C["HUSS"]
    if t >= C["BLACK"]:
        return np.zeros((H, W, 3), np.float32)
    n = sum(1 for h in H_ if t >= h - 0.02)
    k = pulse(t, H_, 0.05, 0.04, 0.25)
    c = P["attackcam"]
    z = c[2] + 0.22 * n + 0.10 * k
    f = vscene(t, 4, zoom=(c[0], c[1] - 0.012 * n, z), look_at=1.0, look=(0.0, 0.1), mouth=min(1.0, 0.18 * n + 0.3 * k), kidwide=1.0)
    sx, sy = shake(t, 10 * k + 2 * n)
    return fz(f, 1.0 + 0.03 * k, sx, sy)


def s_longer(t):
    """it wasn't getting longer: the phone, the length still climbing"""
    v = t - C["T"]["longer"]
    f = warp(roomsoft("night"), cam(0.5, 0.5, 1.1, t, 0.4, 7.0))
    vid = vscene(t, 3, look_at=1.0, look=(0.0, 0.3), kidwide=1.0)
    tot = 19 + int(v * 6)
    return phone(f, t, vid, tot - 0.3, tot, z=1.04 + 0.04 * v, glitch=0.3)


def s_catch(t):
    """it was catching up: the length turns into LIVE, the knob runs to the end, glitch"""
    v = t - C["T"]["catch"]
    f = warp(roomsoft("night"), cam(0.5, 0.5, 1.1, t, 0.4, 7.5))
    vid = vscene(t, 4, zoom=(0.66, 0.42, 2.3 + 0.2 * v), look_at=1.0, look=(0.0, 0.1), mouth=1.0, kidwide=1.0)
    live = t >= C["LIVE"]
    return phone(f, t, vid, 20 + v, 20 + v, live=live, z=1.10 + 0.08 * v + punch(t, C["LIVE"], 0.06), glitch=0.4 + 0.6 * pulse(t, [C["LIVE"]], 0.05, 0.1, 0.4))


def backview(t, out):
    """the last second of the video: me on the couch from behind, the phone in my hands, it standing right behind me (REC: LIVE)"""
    P = C["SP"]
    v = t - C["T"]["last"]
    if has("BACK"):
        M = cam(0.5, 0.5, 1.06 + 0.04 * v, t, 0.5, 9.0)
        f = night(warp(pic("BACK"), M), 0.75)
    else:
        M = cam(0.5, 0.5, 1.06 + 0.04 * v, t, 0.5, 9.0)
        f = night(warp(pic("LRD"), cam(0.86, 0.72, 1.6, t, 0.5, 9.0)), 0.85)
    g = np.exp(-(((xx - 540) / 300) ** 2 + ((yy - 1250) / 260) ** 2))[..., None]
    f = f * (0.55 + 0.6 * g)
    b = P["backit"]
    k = ease((t - C["LASTW"]) / 0.6)
    f, o = stand(f, M, t, None, spot=tuple(b), grade=(0.80, 0.85, 0.95), look_at=1.0, look=(0.0, 0.55), eyes=1.0,
                 armL=None, armR=None)
    if not has("BACK"):    # my hood from behind, in the phone's glow
        def hood(c):
            c.save(), c.translate(540, 1500)
            c.arc(0, -160, 190, math.pi, 2 * math.pi), c.line_to(260, 300), c.line_to(-260, 300), c.close_path()
            c.set_source_rgba(0.45, 0.06, 0.06, 1), c.fill()
            c.arc(0, -230, 120, math.pi * 1.05, math.pi * 1.95), c.set_source_rgba(0.04, 0.03, 0.03, 1), c.set_line_width(40), c.stroke()
            c.restore()
        f = over(f, layer(hood))
    out.update(o)
    return f


def s_last(t):
    """the last second was me, (the video: me from behind, it behind me) from behind. (real: its hands land on my shoulders; dark)"""
    if t < C["BEHINDW"] - 0.04:
        o = {}
        return backview(t, o)
    u = t - C["BEHINDW"]
    f, _ = couch(t, 1.25 + 0.05 * u, "night", 0.9, 3.0)
    f = arms_on(f, t, (u + 0.15) / 0.35, None, (330, 760), 980)
    sx, sy = shake(t, 8 * pulse(t, [C["BEHINDW"] + 0.2], 0.05, 0.05, 0.4))
    return fz(f, 1.0 + punch(t, C["BEHINDW"] + 0.2, 0.07), sx, sy) * (1 - 0.6 * ease((u - 0.6) / 0.4))


def s_extra(t):
    """now I'm the extra second: the video again: IT holds the phone in my place, the family hugs behind it, I am far back by the window"""
    v = t - C["T"]["extra"]
    o = {}
    P = C["SP"]
    k = ease((t - C["EXTRAW"]) / 0.4)
    c0, c1 = P["vcam"], P["extracam"]
    zc = [c0[i] + (c1[i] - c0[i]) * k for i in range(3)]
    f = vscene(t, 5, zoom=zc, out=o)
    C["_vx"] = o
    return f


def s_mom2(t):
    """Aww! Send me that one! - Mom, morning, her phone, confetti"""
    P = C["SP"]
    v = t - C["T"]["M"]
    f = need("lrdsoft", lambda: morning(warp(soft("LRD", 10), matrix(0.5, 0.6, 1.4)))).copy()
    X, Y, s = P["momface"]
    m = float(C["mmouth"][min(len(C["mmouth"]) - 1, int(t * FPS_))])
    f = who("M_smile").draw(f, X, Y, s * (1.10 + 0.05 * v), 0.012 * math.sin(t * 1.8), np.array(DAY, np.float32), mouth=max(0.25, m * 1.1), rest=0.25, lid=0.0,
                            wide=0.3)
    return over(f, conf(t, C["T"]["M"]))


def s_end(t):
    P = C["SP"]
    v = t - C["T"]["END"]
    c = P["endcam"]
    M = cam(c[0], c[1], c[2] + 0.02 * v, t, 0.3, 1.0)
    f = warp(pic("LR"), M)
    f = decor(f, M, t)
    f, o = stand(f, M, t, "c_end", look_at=1.0, look=(0.0, 0.3), eyes=1.0, grade=P["itg"], mouth=0.6 + 0.4 * math.sin(t * 3))
    return warm(f) * 0.62


ORDER_SHOTS = (("M", s_mom2), ("extra", s_extra), ("last", s_last), ("catch", s_catch), ("longer", s_longer), ("HUSS", s_attack), ("felt", s_felt),
               ("hand", s_hand), ("thirteen", s_thirteen), ("relax", s_relax), ("dont", s_dont), ("door", s_door), ("couch", s_couch), ("H1", s_snore),
               ("twelve", s_twelve), ("again", s_again), ("five", s_five), ("eleven", s_eleven), ("watch", s_watch), ("hug", s_hug), ("four", s_four),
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
HOT = {"never", "watch", "midnight", "video", "back", "back.", "second", "longer", "four", "filmed", "ten", "eleven", "extra", "five", "again", "twelve",
       "behind", "couch", "taller", "door", "see", "thirteen", "hand", "shoulder", "felt", "catching", "me", "me,"}
REDK = {"five", "twelve", "couch", "door", "thirteen", "hand", "felt", "catch", "last", "extra", "M"}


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
            if k == "M":
                txt = "“" + txt + "”"
            h = any(w.lower().strip(".,?!…'s") in HOT for _, _, w, _ in g)
            text(c, txt, W / 2, C["SP"]["capy"].get(k, 1700), 104 if len(txt) < 15 else 86, (RED if k in REDK else YEL) if h or k == "M" else WHT,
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
        text(c, "IN THIS TOWN #20", W / 2, 150, 62, YEL, alpha=min(1, t / 0.12 + 0.3) * min(1, max(0, (T["stakes"] - 0.06 - t) / 0.15)))
    if T["stakes"] - 0.06 <= t < T["four"] - 0.06 and t >= C["SECW"]:
        popt(c, "+1 SECOND", W / 2, 330, 110, RED, t, C["SECW"], -0.04)
    if T["four"] - 0.06 <= t < T["hug"] - 0.06 and "_fam" in C:
        for j, (x, y) in enumerate(C["_fam"]):
            popt(c, str(j + 1), x, max(240, y), 150, WHT, t, C["FOURS"][j], (-0.1, 0.08, -0.05, 0.1)[j])
    # the REC overlay on every full-screen piece of the midnight video
    if T["hug"] - 0.06 <= t < T["watch"] - 0.06:
        rec(c, t, hugsecs(t))
    if T["five"] - 0.06 <= t < T["again"] - 0.06:
        rec(c, t, 11)
    if T["twelve"] - 0.06 <= t < T["door"] - 0.06:
        rec(c, t, 12)
    if T["hand"] - 0.06 <= t < T["felt"] - 0.06:
        rec(c, t, 13)
    if T["HUSS"] - 0.06 <= t < C["BLACK"]:
        n = sum(1 for h in C["HUSS"] if t >= h - 0.02)
        rec(c, t, 13 + n)
    if T["last"] - 0.06 <= t < C["BEHINDW"] - 0.04:
        rec(c, t, 20, live=True)
    if T["extra"] - 0.06 <= t < T["M"] - 0.06:
        rec(c, t, 21)
    if T["five"] - 0.06 <= t < T["again"] - 0.06 and C.get("_v5"):
        o = C["_v5"]
        pts = list(o["fam"]) + [o["kid"]]
        for j, (x, y) in enumerate(pts):
            popt(c, str(j + 1), x, max(260, y), 140, WHT, t, C["FIVES"][j], (-0.1, 0.08, -0.05, 0.1)[j])
        if t >= C["FIVE"] and "it" in o:
            hx, hy = o["it"]["head"][:2]
            ring_(c, hx, hy + 40, 150, 1.0, (t - C["FIVE"]) / 0.25)
            popt(c, "5", hx, max(250, hy - 210), 190, RED, t, C["FIVE"], 0.06)
    for k, ht in enumerate(C["B1"]):
        a = t - ht
        if 0 <= a < 0.7 and T["H1"] - 0.06 <= t < T["couch"] - 0.06:
            px, py = ((210, 520), (870, 600), (290, 1240))[k]
            text(c, "HUSS", px, py, (130, 150, 185)[k], RED, scale=0.5 + 0.62 * min(1, a / 0.07) - 0.12 * min(1, max(0, a - 0.07) / 0.12), alpha=min(1, (0.7 - a) / 0.25), rot=(-0.12, 0.10, -0.04)[k])
    if T["couch"] - 0.06 <= t < T["door"] - 0.06 and C.get("_vc") and t >= C["COUCHW"]:
        o = C["_vc"]
        hx, hy = o["it"]["head"][:2]
        popt(c, "COUCH", 250, 520, 100, RED, t, C["COUCHW"], -0.05)
        if t >= C["COUCHW"] + 0.1:
            arrow(c, 330, 600, hx - 120, hy + 60)
    if T["door"] - 0.06 <= t < T["dont"] - 0.06 and C.get("_dtop"):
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
    if C["BLACK"] <= t < T["longer"] - 0.06:
        nocap = True
    if T["extra"] - 0.06 <= t < T["M"] - 0.06 and C.get("_vx") and t >= C["EXTRAW"] + 0.1:
        o = C["_vx"]
        x, y = o["me"]
        popt(c, "ME", x, max(260, y - 170), 150, RED, t, C["EXTRAW"] + 0.1, 0.05)
        ring_(c, x, y + 120, 120, 1.0, (t - C["EXTRAW"] - 0.1) / 0.25)
    if t >= C["EC"] + 0.10:
        P_ = C["EC"]
        popt(c, "DO YOU WATCH", W / 2, 215, 112, YEL, t, P_ + 0.12, -0.02)
        popt(c, "YOUR VIDEOS BACK?", W / 2, 345, 100, YEL, t, P_ + 0.22, -0.02)
        popt(c, "YES", 270, 1640, 170, WHT, t, P_ + 0.55, -0.06)
        popt(c, "NO", 810, 1640, 170, RED, t, P_ + 0.70, 0.06)
        if t > P_ + 0.9:
            text(c, "IN THIS TOWN #20", W / 2, 1800, 60, WHT, alpha=min(1, (t - P_ - 0.9) / 0.2))
    elif not (T["HUSS"] <= t < T["longer"] - 0.05) and not nocap:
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
