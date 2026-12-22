"""Paint OUR thing for In This Town #14, THE ONE ON THE CURB, on a plain backdrop, in parts that are far apart, so one img2img blend gives pieces that move on
their own (curb.py). Our own design: a tall cone of dry fir branches in twelve different greens (twelve put-out trees) held together by tinsel of every colour and
mismatched ornaments, a dead string of bulbs, a crooked gold star; under the branches a dark hollow stacked with cut trunks like ribs; two long thin bark legs that
end in roots; long grey twig fingers. Not any known character.
  python3 paint_curb.py <dir> -> CURB.png + CURB_parts.png (1 coat, 2 star, 3 inside, 4 legL, 5 legR, 6 bark strip, 7 hand) + CURB.json"""
import json, math, os, sys
import cairocffi as cairo
import cv2
import numpy as np
from paintlib import cmask, shade, ell, poly, Wp, Hp

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
BG = (96, 88, 80)
R = np.random.default_rng(14)
img = np.zeros((Hp, Wp, 3), np.float32) + np.array(BG, np.float32)
lab = np.zeros((Hp, Wp), np.uint8)
J = {}


def tex(img, m, col, R_, spec=0.10, amb=0.40, flat=0.0):
    lam, sp = shade(m, R_, spec=spec, amb=amb, flat=flat)
    c = col * lam[..., None] + 255 * sp[..., None]
    a = np.clip(m, 0, 1)[..., None]
    return img * (1 - a) + np.clip(c, 0, 255) * a


def cairo_rgba(fn):
    """draw with cairo on a transparent canvas -> premultiplied BGRA float"""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)
    c = cairo.Context(s)
    fn(c)
    s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(Hp, s.get_stride() // 4, 4)[:, :Wp].astype(np.float32)
    return a


def over(img, a):
    al = a[..., 3:] / 255
    return img * (1 - al) + a[..., :3]


# ---------------- 1: the coat, a cone of branches
AX, AY, BY, HW = 380, 150, 1250, 330           # apex, base y, half width at the base
cone = cmask(poly([(AX, AY - 10), (AX + 40, AY + 60), (AX + HW, BY - 40), (AX + HW - 30, BY + 10), (AX - HW + 30, BY + 10), (AX - HW, BY - 40), (AX - 40, AY + 60)]))
# twelve trees: a patch of its own green each (Voronoi of 12 points inside the cone)
pts = []
while len(pts) < 12:
    x, y = R.uniform(AX - HW, AX + HW), R.uniform(AY + 60, BY)
    if abs(x - AX) < (y - AY) / (BY - AY) * HW * 0.92:
        pts.append((x, y))
GREENS = [(52, 96, 40), (60, 112, 62), (40, 84, 52), (58, 104, 86), (44, 92, 70), (70, 118, 72), (48, 80, 96), (56, 100, 50), (46, 88, 60), (64, 108, 92), (42, 76, 66), (54, 98, 78)]  # BGR
d2 = np.stack([(xx - px) ** 2 + (yy - py) ** 2 for px, py in pts])
own = np.argmin(d2, 0)
base = np.zeros((Hp, Wp, 3), np.float32)
for k in range(12):
    base[own == k] = GREENS[k]
img = img * (1 - cone[..., None]) + base * 0.32 * cone[..., None]


def sprig(c, x, y, ang, L, col, dark):
    """one drooping branch with needles"""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    ex, ey = x + L * math.cos(ang), y + L * math.sin(ang) + 0.18 * L
    c.set_source_rgba(*dark, 0.9), c.set_line_width(3.2)
    c.move_to(x, y), c.curve_to(x + 0.4 * (ex - x), y + 0.2 * (ey - y), x + 0.75 * (ex - x), y + 0.6 * (ey - y), ex, ey), c.stroke()
    n = int(L / 4)
    for i in range(n):
        u = i / n
        px, py = x + (ex - x) * u, y + (ey - y) * u * (0.4 + 0.6 * u)
        for sd in (-1, 1):
            a2 = ang + sd * (0.9 + R.uniform(-0.25, 0.25)) + 0.35
            ln = R.uniform(9, 17) * (1.15 - 0.4 * u)
            sh = R.uniform(0.75, 1.25)
            c.set_source_rgba(min(1, col[2] / 255 * sh), min(1, col[1] / 255 * sh), min(1, col[0] / 255 * sh), 0.95)
            c.set_line_width(R.uniform(1.6, 2.6))
            c.move_to(px, py), c.line_to(px + ln * math.cos(a2), py + ln * math.sin(a2)), c.stroke()


def branches(c):
    tiers = 9
    for ti in range(tiers):
        v = (ti + 0.6) / tiers
        ty = AY + 40 + (BY - AY - 40) * v
        w = HW * (0.12 + 0.88 * v)
        n = int(16 + 46 * v)
        for j in range(n):
            u = (j + R.uniform(-0.3, 0.3)) / max(1, n - 1)
            x = AX + (u - 0.5) * 2 * w * 0.92
            y = ty + R.uniform(-30, 20) - 26 * (1 - abs(u - 0.5) * 2)
            k = int(own[int(min(Hp - 1, max(0, y))), int(min(Wp - 1, max(0, x)))])
            col = np.array(GREENS[k], np.float32) * R.uniform(0.85, 1.35)
            if k in (3, 9, 6, 11):  # four of them are going brown
                col = col * 0.45 + np.array((40, 92, 128), np.float32) * 0.55
            side = (u - 0.5) * 2
            ang = math.pi / 2 - side * 1.25 + R.uniform(-0.25, 0.25)
            sprig(c, x, y, ang, R.uniform(60, 110) * (0.6 + 0.6 * v), col, (0.16, 0.13, 0.10))


img = over(img, cairo_rgba(branches))
coat = np.clip(cv2.GaussianBlur(cv2.dilate(cone, np.ones((25, 25), np.uint8)), (0, 0), 3), 0, 1)
# soft round shading of the whole cone
lam, _ = shade(cone, 260, amb=0.55, spec=0.0)
img = img * (1 - cone[..., None]) + img * (0.45 + 0.75 * lam[..., None]) * cone[..., None]


def garland(c, p0, p1, sag, col, w=22, seed=0):
    """fuzzy tinsel along a sagging curve"""
    r = np.random.default_rng(100 + seed)
    for i in range(int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * 1.6)):
        u = i / (math.hypot(p1[0] - p0[0], p1[1] - p0[1]) * 1.6)
        x = p0[0] + (p1[0] - p0[0]) * u
        y = p0[1] + (p1[1] - p0[1]) * u + sag * 4 * u * (1 - u)
        a = r.uniform(0, math.pi)
        L = r.uniform(6, w)
        b = r.uniform(0.55, 1.35)
        c.set_source_rgba(min(1, col[0] * b), min(1, col[1] * b), min(1, col[2] * b), 0.9)
        c.set_line_width(r.uniform(1.2, 2.4))
        c.move_to(x - L * math.cos(a) / 2, y - L * math.sin(a) / 2), c.line_to(x + L * math.cos(a) / 2, y + L * math.sin(a) / 2), c.stroke()
        if r.random() < 0.05:  # sparkle
            c.set_source_rgba(1, 1, 1, 0.95), c.arc(x + r.uniform(-6, 6), y + r.uniform(-6, 6), r.uniform(1.5, 3.2), 0, 7), c.fill()


TINSEL = [((0.85, 0.86, 0.90), 300, 60), ((0.98, 0.78, 0.22), 430, 80), ((0.92, 0.16, 0.20), 560, 90), ((0.20, 0.45, 0.98), 700, 100),
          ((0.30, 0.85, 0.40), 840, 110), ((0.98, 0.45, 0.80), 980, 120), ((0.85, 0.86, 0.90), 1110, 120)]  # RGB


def tinsel(c):
    for i, (col, y, sag) in enumerate(TINSEL):
        w = HW * (y - AY) / (BY - AY)
        sgn = 1 if i % 2 else -1
        garland(c, (AX - w * 0.95, y - sgn * 40), (AX + w * 0.95, y + sgn * 40), sag, col, 24, i)


img = over(img, cairo_rgba(tinsel))
# mismatched ornaments (one of them cracked), each from another house
ORN = [(300, 380, 26, (40, 40, 210)), (470, 520, 30, (210, 140, 40)), (250, 640, 34, (60, 180, 230)), (520, 760, 28, (160, 60, 170)), (360, 820, 40, (50, 160, 60)),
       (180, 930, 30, (220, 220, 225)), (600, 980, 34, (40, 90, 230)), (420, 1060, 30, (120, 200, 240)), (250, 1150, 38, (30, 30, 180)), (560, 1170, 30, (200, 200, 60)),
       (400, 470, 22, (60, 200, 230)), (330, 1000, 24, (230, 120, 200))]
for i, (x, y, r, col) in enumerate(ORN):
    m = cmask(ell(x, y, r, r))
    img = tex(img, m, np.array(col, np.float32), r * 0.9, spec=0.6, amb=0.35)
    capm = cmask(poly([(x - r * 0.3, y - r - 10), (x + r * 0.3, y - r - 10), (x + r * 0.3, y - r + 4), (x - r * 0.3, y - r + 4)]))
    img = tex(img, capm, np.array((90, 170, 200), np.float32), 6, spec=0.5)
    if i == 4:  # cracked
        def crack(c, x=x, y=y, r=r):
            c.set_source_rgba(0.05, 0.05, 0.05, 0.9), c.set_line_width(2.5)
            c.move_to(x - r * 0.2, y - r * 0.8), c.line_to(x + r * 0.1, y - r * 0.2), c.line_to(x - r * 0.15, y + r * 0.2), c.line_to(x + r * 0.3, y + r * 0.7), c.stroke()
        img = over(img, cairo_rgba(crack))
# a dead string of bulbs (grey glass) on a dark wire: the code lights them
BULBS = []
for row, (y0, sag, n) in enumerate(((360, 50, 5), (520, 60, 7), (690, 70, 8), (860, 80, 9), (1030, 90, 10), (1190, 80, 10))):
    w = HW * (y0 - AY) / (BY - AY) * 0.9
    P = []
    for j in range(n):
        u = (j + 0.5) / n
        x = AX - w + 2 * w * u
        y = y0 + sag * 4 * u * (1 - u) + (row % 2) * 10
        P.append((x, y))
        BULBS.append([int(x), int(y), int((j + row) % 5)])

    def wire(c, P=P):
        c.set_source_rgba(0.08, 0.10, 0.08, 1), c.set_line_width(3)
        c.move_to(*P[0])
        for p in P[1:]:
            c.line_to(*p)
        c.stroke()
    img = over(img, cairo_rgba(wire))
for x, y, k in BULBS:
    m = cmask(ell(x, y + 6, 7, 11))
    img = tex(img, m, np.array((150, 156, 160), np.float32), 6, spec=0.7, amb=0.5)
# two hollows near the top where its eyes will light up
EYES = [[AX - 34, AY + 175], [AX + 34, AY + 175]]
for ex, ey in EYES:
    g = np.exp(-((xx - ex) / 26) ** 2 - ((yy - ey) / 20) ** 2)
    img = img * (1 - 0.75 * g[..., None])
lab[coat > 0.5] = 1
J["coat"] = dict(apex=[AX, AY], base=[AX, BY], hw=HW, hips=[[AX - 70, BY - 30], [AX + 70, BY - 30]], shoulders=[[AX - 160, 620], [AX + 160, 620]],
                 bulbs=BULBS, eyes=EYES, star=[AX, AY + 8])

# ---------------- 2: our star, gold, one point bent
SX, SY, SR = 900, 160, 92
def starpath(c):
    c.new_path()
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        r = SR if i % 2 == 0 else SR * 0.45
        if i == 2:
            r *= 0.82; a += 0.12  # the bent point
        (c.line_to if i else c.move_to)(SX + r * math.cos(a), SY + r * math.sin(a))
    c.close_path(), c.fill()
sm = cmask(starpath)
img = tex(img, sm, np.array((40, 180, 236), np.float32), 40, spec=0.6, amb=0.45)
stem = cmask(poly([(SX - 12, SY + 40), (SX + 12, SY + 40), (SX + 14, SY + 140), (SX - 14, SY + 140)]))
img = tex(img, stem, np.array((40, 150, 200), np.float32), 12, spec=0.4)
lab[(np.clip(sm + stem, 0, 1) > 0.5) & (lab == 0)] = 2
J["star"] = dict(c=[SX, SY], foot=[SX, SY + 136])

# ---------------- 3: the inside: a dark hollow stacked with cut trunks like ribs
IX0, IX1, IY0, IY1 = 770, 1040, 320, 980
ins = cmask(poly([((IX0 + IX1) / 2, IY0), (IX1, IY0 + 160), (IX1, IY1), (IX0, IY1), (IX0, IY0 + 160)]))
img = img * (1 - ins[..., None]) + np.array((22, 20, 26), np.float32) * ins[..., None]
spine = cmask(poly([((IX0 + IX1) / 2 - 16, IY0 + 40), ((IX0 + IX1) / 2 + 16, IY0 + 40), ((IX0 + IX1) / 2 + 20, IY1 - 10), ((IX0 + IX1) / 2 - 20, IY1 - 10)]))
img = tex(img, spine * ins, np.array((44, 70, 96), np.float32), 14, spec=0.05, amb=0.3)
for k in range(9):  # ribs: cut trunks across, cut ends pale
    y = IY0 + 150 + k * 88
    w = (IX1 - IX0) / 2 - 14
    cx = (IX0 + IX1) / 2
    rib = cmask(poly([(cx - w, y - 15), (cx + w, y - 15), (cx + w, y + 15), (cx - w, y + 15)]))
    barkc = np.array((40, 66, 92), np.float32) * (0.85 + 0.2 * np.sin(xx / 5.0 + k))[..., None]
    img = tex(img, rib * ins, barkc, 14, spec=0.04, amb=0.35)
    for sd in (-1, 1):
        endm = cmask(ell(cx + sd * w, y, 8, 15)) * ins
        img = tex(img, endm, np.array((120, 180, 214), np.float32), 8, spec=0.05, amb=0.5)
lab[(ins > 0.5) & (lab == 0)] = 3
J["inside"] = dict(top=[(IX0 + IX1) / 2, IY0], box=[IX0, IY0, IX1, IY1])


# ---------------- 4, 5: long thin bark legs that end in roots
def bark_leg(LX, LT, LB, w0, w1):
    m = cmask(poly([(LX - w0, LT), (LX + w0, LT), (LX + w1 + 4, LB - 60), (LX + w1, LB), (LX - w1, LB), (LX - w1 - 4, LB - 60)]))
    def roots(c):
        c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_source_rgba(0, 0, 0, 1)
        for j, (dx, L) in enumerate(((-1.0, 80), (-0.5, 100), (0.0, 70), (0.5, 105), (1.0, 85), (-0.8, 50), (0.8, 55))):
            c.set_line_width(14 - abs(dx) * 4)
            c.move_to(LX + dx * w1 * 0.6, LB - 30)
            c.curve_to(LX + dx * 40, LB + 10, LX + dx * L * 0.8, LB + 20, LX + dx * L, LB + 36 + j % 3 * 6)
            c.stroke()
    return np.clip(m + cmask(roots), 0, 1)


for n, li, LX in (("legL", 4, 450), ("legR", 5, 650)):
    LT, LB = 1320, 1820
    m = bark_leg(LX, LT, LB, 30, 22)
    bk = np.array((52, 78, 104), np.float32) * (0.80 + 0.25 * np.sin((xx - LX) / 4.0 + 1.7 * np.sin(yy / 37.0)))[..., None]
    img = tex(img, m, bk, 26, spec=0.03, amb=0.45)
    lab[(m > 0.5) & (lab == 0)] = li
    J[n] = dict(hip=[LX, LT + 8], foot=[LX, LB + 30])

# ---------------- 6: a strip of bark for the arms (laid along a curve by the code)
BX_, B0, B1, BW_ = 150, 1320, 1860, 26
st_ = cmask(poly([(BX_ - BW_, B0), (BX_ + BW_, B0), (BX_ + BW_ - 6, B1), (BX_ - BW_ + 6, B1)]))
bk = np.array((60, 84, 106), np.float32) * (0.80 + 0.25 * np.sin((xx - BX_) / 3.5 + 1.5 * np.sin(yy / 23.0)))[..., None]
img = tex(img, st_, bk, 24, spec=0.03, amb=0.45)
lab[(st_ > 0.5) & (lab == 0)] = 6
J["strip"] = dict(x=BX_, y0=B0 + 4, y1=B1 - 4, w=BW_)


# ---------------- 7: a grey hand with long twig fingers
def twig(img, pts, w0, w1, col):
    n = 14 * (len(pts) - 1)
    P = np.array(pts, np.float32)
    u = np.linspace(0, len(P) - 1, n)
    X, Y = np.interp(u, range(len(P)), P[:, 0]), np.interp(u, range(len(P)), P[:, 1])

    def f(c):
        for i in range(n):
            r = w0 + (w1 - w0) * i / n
            c.arc(float(X[i]), float(Y[i]), float(r), 0, 7), c.fill()
    m = np.clip(cmask(f), 0, 1)
    d = cv2.dilate(m, np.ones((7, 7), np.uint8))
    img = img * (1 - 0.35 * np.clip(cv2.GaussianBlur(d, (0, 0), 3) - m, 0, 1)[..., None])
    return tex(img, m, col, w0 * 1.1, spec=0.06, amb=0.5), m


HX0, HY0 = 900, 1180
GREY = np.array((150, 156, 160), np.float32)
pm = cmask(poly([(HX0 - 30, HY0), (HX0 + 30, HY0), (HX0 + 52, HY0 + 90), (HX0 + 40, HY0 + 140), (HX0 - 40, HY0 + 140), (HX0 - 52, HY0 + 90)]))
img = tex(img, pm, GREY * 0.95, 40, spec=0.06, amb=0.5)
allm = pm.copy()
for i, (dx, ln, sp) in enumerate(((-38, 300, -40), (-13, 380, -14), (13, 370, 12), (38, 300, 40))):
    img, m = twig(img, [(HX0 + dx, HY0 + 110), (HX0 + dx + sp * 0.4, HY0 + 110 + ln * 0.35), (HX0 + dx + sp * 0.8 + 6, HY0 + 110 + ln * 0.7), (HX0 + dx + sp * 1.1, HY0 + 110 + ln)], 13, 5, GREY)
    allm = np.maximum(allm, m)
img, m = twig(img, [(HX0 - 44, HY0 + 50), (HX0 - 100, HY0 + 120), (HX0 - 120, HY0 + 230)], 12, 5, GREY)
allm = np.maximum(allm, m)
lab[(allm > 0.5) & (lab == 0)] = 7
J["hand"] = dict(wrist=[HX0, HY0 + 6], tip=[HX0, HY0 + 490])

cv2.imwrite(f"{OUT}/CURB.png", np.clip(img, 0, 255).astype(np.uint8))
cv2.imwrite(f"{OUT}/CURB_parts.png", lab)
json.dump(J, open(f"{OUT}/CURB.json", "w"), indent=1)
q = np.clip(img, 0, 255).astype(np.uint8)
cv2.imwrite(f"{OUT}/CURB_check.jpg", np.hstack([cv2.resize(q, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), cv2.resize(cv2.applyColorMap(lab * 32, cv2.COLORMAP_JET), None, fx=0.5, fy=0.5)]))
print("ok", [int((lab == k).sum()) for k in range(1, 8)])
