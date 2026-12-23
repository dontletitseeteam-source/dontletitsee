"""Paint OUR thing for In This Town #15, THE FIFTH BOX, on a plain backdrop, in parts that are far apart, so one img2img blend gives pieces that move on
their own (boxer.py). Our own design: a brown cardboard moving box far taller than a man (front and right side face), clear packing tape across it, two
hand-hold slots near the top that are its eyes (dark, something glints inside), two top flaps that lift when it breathes and open like a mouth; long thin
legs and arms made of wrapping-paper tubes; hands of torn cardboard strips with long flat fingers. Not any known character (no face cut into it).
  python3 paint_box.py <dir> -> BOX.png + BOX_parts.png (1 body, 2 flapL, 3 flapR, 4 tube, 5 hand) + BOX.json"""
import json, math, os, sys
import cairocffi as cairo
import cv2
import numpy as np
from paintlib import cmask, shade, ell, poly, Wp, Hp

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
BG = (96, 88, 80)
R = np.random.default_rng(15)
img = np.zeros((Hp, Wp, 3), np.float32) + np.array(BG, np.float32)
lab = np.zeros((Hp, Wp), np.uint8)
J = {}
KRAFT = np.array((92, 142, 196), np.float32)  # BGR: brown kraft board
KRAFT_D = np.array((64, 104, 150), np.float32)


def tex(img, m, col, R_, spec=0.06, amb=0.55, flat=3.0):
    lam, sp = shade(m, R_, spec=spec, amb=amb, flat=flat)
    c = col * lam[..., None] + 255 * sp[..., None]
    a = np.clip(m, 0, 1)[..., None]
    return img * (1 - a) + np.clip(c, 0, 255) * a


def cairo_rgba(fn):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)
    c = cairo.Context(s)
    fn(c)
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(Hp, s.get_stride() // 4, 4)[:, :Wp].astype(np.float32)


def over(img, a):
    al = a[..., 3:] / 255
    return img * (1 - al) + a[..., :3]


def board(img, m, col, seed, R_=60):
    """flat cardboard: soft edge shading, fibre noise, a few scuffs"""
    r = np.random.default_rng(seed)
    n = cv2.GaussianBlur(r.normal(0, 1, (Hp, Wp)).astype(np.float32), (0, 0), 1.3)
    fib = cv2.GaussianBlur(r.normal(0, 1, (Hp, Wp)).astype(np.float32), (0, 0), sigmaX=0.8, sigmaY=9)  # long fibres
    c = col * (1 + 0.05 * n[..., None] + 0.04 * fib[..., None])
    lam, _ = shade(m, R_, spec=0.0, amb=0.62, flat=3.0)
    c = c * (0.55 + 0.5 * lam[..., None])
    a = np.clip(m, 0, 1)[..., None]
    return img * (1 - a) + np.clip(c, 0, 255) * a


def tape(c, pts, w, alpha=0.55):
    """clear packing tape: a pale glossy band with a bright streak and torn ends"""
    (x0, y0), (x1, y1) = pts
    L = math.hypot(x1 - x0, y1 - y0)
    a = math.atan2(y1 - y0, x1 - x0)
    c.save(), c.translate(x0, y0), c.rotate(a)
    c.move_to(0, -w / 2)
    for i in range(7):
        c.line_to(-6 if i % 2 else 0, -w / 2 + w * i / 6)
    c.line_to(L, w / 2)
    for i in range(7):
        c.line_to(L + (6 if i % 2 else 0), w / 2 - w * i / 6)
    c.close_path()
    c.set_source_rgba(0.93, 0.84, 0.62, alpha), c.fill()
    c.rectangle(4, -w * 0.28, L - 8, w * 0.12), c.set_source_rgba(1, 1, 0.95, 0.55), c.fill()
    c.restore()


# ---------------- 1: the body, a tall box seen from a little to the left: front face + right side face
FX0, FX1, FY0, FY1 = 110, 530, 300, 1240      # front face
SD = 120                                      # side face depth (x), it rises by SK
SK = 70
front = cmask(poly([(FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1)]))
side = cmask(poly([(FX1, FY0), (FX1 + SD, FY0 - SK), (FX1 + SD, FY1 - SK), (FX1, FY1)]))
img = board(img, front, KRAFT, 1, 80)
img = board(img, side, KRAFT_D, 2, 50)
# dents and creases
def creases(c):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for (x0, y0, x1, y1, a) in ((150, 860, 300, 905, 0.25), (380, 640, 505, 610, 0.2), (200, 1120, 260, 1180, 0.22), (560, 520, 620, 760, 0.18)):
        c.set_source_rgba(0.18, 0.11, 0.05, a), c.set_line_width(5)
        c.move_to(x0, y0), c.curve_to((x0 + x1) / 2, y0 - 12, (x0 + x1) / 2 + 8, y1 + 10, x1, y1), c.stroke()
        c.set_source_rgba(1, 0.92, 0.78, a * 0.8), c.set_line_width(3)
        c.move_to(x0, y0 + 5), c.curve_to((x0 + x1) / 2, y0 - 7, (x0 + x1) / 2 + 8, y1 + 15, x1, y1 + 5), c.stroke()
    # the corner edge between the faces
    c.set_source_rgba(0.10, 0.06, 0.03, 0.55), c.set_line_width(4)
    c.move_to(FX1, FY0), c.line_to(FX1, FY1), c.stroke()
    c.set_source_rgba(1, 0.9, 0.75, 0.35), c.set_line_width(3)
    c.move_to(FX1 - 4, FY0 + 4), c.line_to(FX1 - 4, FY1 - 4), c.stroke()
img = over(img, cairo_rgba(creases))
# the top rim of the opening (seen a little from above): a thin dark strip of the inside, the corrugated cut edge
rim = cmask(poly([(FX0, FY0), (FX0 + SD, FY0 - SK), (FX1 + SD, FY0 - SK), (FX1, FY0)]))
img = img * (1 - rim[..., None]) + np.array((24, 30, 40), np.float32) * rim[..., None]
def flutes(c):
    c.set_source_rgba(0.95, 0.82, 0.62, 0.95), c.set_line_width(7)
    c.move_to(FX0, FY0), c.line_to(FX1, FY0), c.line_to(FX1 + SD, FY0 - SK), c.stroke()
    c.set_source_rgba(0.45, 0.30, 0.16, 0.9), c.set_line_width(2)
    for x in range(FX0 + 4, FX1, 9):  # the wavy layer inside the cut edge
        c.move_to(x, FY0 - 3), c.curve_to(x + 2, FY0 + 2, x + 6, FY0 + 2, x + 8, FY0 - 3), c.stroke()
img = over(img, cairo_rgba(flutes))
# two hand-hold slots near the top: its eyes
SLOTS = [[FX0 + 120, FY0 + 150], [FX1 - 120, FY0 + 150]]
for sx, sy in SLOTS:
    def slot(c, sx=sx, sy=sy):
        w, h, r = 120, 46, 22
        c.new_path()
        c.arc(sx - w / 2 + r, sy, r, math.pi / 2, 3 * math.pi / 2), c.arc(sx + w / 2 - r, sy, r, -math.pi / 2, math.pi / 2), c.close_path()
        c.set_source_rgba(0.04, 0.03, 0.03, 1), c.fill_preserve()
        c.set_source_rgba(0.98, 0.86, 0.66, 0.9), c.set_line_width(5), c.stroke()   # the pale cut edge
        c.arc(sx - w / 2 + r, sy + 3, r - 4, math.pi / 2, math.pi), c.set_source_rgba(0.3, 0.2, 0.1, 0.7), c.set_line_width(3), c.stroke()
    img = over(img, cairo_rgba(slot))
# packing tape: across the top edge and down the middle, one band around the waist
def tapes(c):
    tape(c, ((FX0 + 30, 1150), (FX0 + 190, 1105)), 54, 0.40)   # a torn old strip low on the front
    tape(c, ((FX0 - 4, 990), (FX1 + 4, 1000)), 64, 0.45)
    tape(c, ((FX1, 1000), (FX1 + SD + 3, 1000 - SK + 6)), 60, 0.35)
img = over(img, cairo_rgba(tapes))
lab[(np.clip(front + side + rim, 0, 1) > 0.5)] = 1
J["body"] = dict(front=[FX0, FY0, FX1, FY1], sd=SD, sk=SK, slots=SLOTS, hips=[[FX0 + 120, FY1 - 10], [FX1 - 100, FY1 - 10]],
                 shoulders=[[FX0 + 10, FY0 + 330], [FX1 + 60, FY0 + 300]], top=[(FX0 + FX1 + SD) / 2, FY0 - SK / 2], foot=[(FX0 + FX1) / 2, FY1],
                 write=[FX0 + 40, 700, FX1 - 40, 860])

# ---------------- 2, 3: the two top flaps (painted flat; the code hinges them on the top front corners)
FLW, FLH = 200, 190
for n, li, x0 in (("flapL", 2, 600), ("flapR", 3, 840)):
    y0 = 160
    m = cmask(poly([(x0, y0 + FLH), (x0 + FLW, y0 + FLH), (x0 + FLW - 10, y0 + 12), (x0 + 10, y0)]))
    img = board(img, m, KRAFT * 0.96, 3 + li, 40)
    def edge(c, x0=x0, y0=y0):
        c.set_source_rgba(0.95, 0.82, 0.62, 0.9), c.set_line_width(6)
        c.move_to(x0 + 10, y0), c.line_to(x0 + FLW - 10, y0 + 12), c.stroke()
        c.set_source_rgba(0.12, 0.07, 0.03, 0.5), c.set_line_width(4)
        c.move_to(x0, y0 + FLH - 2), c.line_to(x0 + FLW, y0 + FLH - 2), c.stroke()   # the fold line
    img = over(img, cairo_rgba(edge))
    if li == 2:
        img = over(img, cairo_rgba(lambda c: tape(c, ((x0 + FLW - 40, y0 + 8), (x0 + FLW - 40, y0 + FLH)), 60, 0.5)))
    lab[(m > 0.5) & (lab == 0)] = li
    J[n] = dict(hinge=[[x0, y0 + FLH], [x0 + FLW, y0 + FLH]], tip=[x0 + FLW / 2, y0])

# ---------------- 4: a wrapping-paper tube for legs and arms (laid along a curve by the code)
TX, T0, T1, TW = 760, 560, 1840, 30
tm = cmask(poly([(TX - TW, T0), (TX + TW, T0), (TX + TW, T1), (TX - TW, T1)]))
lam, sp = shade(tm, TW, spec=0.12, amb=0.45, flat=0.0)
tcol = np.array((110, 160, 205), np.float32) * (0.92 + 0.08 * np.sin((yy - (xx - TX) * 1.2) / 6.0))[..., None]   # spiral wound paper
c_ = tcol * lam[..., None] + 255 * sp[..., None]
img = img * (1 - tm[..., None]) + np.clip(c_, 0, 255) * tm[..., None]
def seam(c):
    c.rectangle(TX - TW, T0, 2 * TW, T1 - T0), c.clip()
    c.set_source_rgba(0.35, 0.22, 0.10, 0.65), c.set_line_width(3)
    for y in range(T0 - 60, T1 + 60, 70):
        c.move_to(TX - TW, y + 50), c.line_to(TX + TW, y), c.stroke()
    c.reset_clip()
    for y in (T0 + 4, T1 - 4):   # pale cut rims
        c.set_source_rgba(0.95, 0.85, 0.66, 0.9), c.set_line_width(6), c.move_to(TX - TW, y), c.line_to(TX + TW, y), c.stroke()
img = over(img, cairo_rgba(seam))
lab[(tm > 0.5) & (lab == 0)] = 4
J["tube"] = dict(x=TX, y0=T0 + 8, y1=T1 - 8, w=TW)

# ---------------- 5: a hand of torn cardboard: a square palm, four long flat fingers, a thumb
HX0, HY0 = 960, 640
def strip(img, pts, w0, w1, col, seed):
    n = 14 * (len(pts) - 1)
    P = np.array(pts, np.float32)
    u = np.linspace(0, len(P) - 1, n)
    X, Y = np.interp(u, range(len(P)), P[:, 0]), np.interp(u, range(len(P)), P[:, 1])
    def f(c):
        for i in range(n - 1):
            r = w0 + (w1 - w0) * i / n
            c.move_to(X[i] - r, Y[i]), c.line_to(X[i] + r, Y[i]), c.line_to(X[i + 1] + r, Y[i + 1] + 2), c.line_to(X[i + 1] - r, Y[i + 1] + 2), c.close_path(), c.fill()
        r = w1
        c.move_to(X[-1] - r, Y[-1]), c.line_to(X[-1] + r * 0.3, Y[-1] + 14), c.line_to(X[-1] + r, Y[-1]), c.close_path(), c.fill()   # torn tip
    m = np.clip(cmask(f), 0, 1)
    d = cv2.dilate(m, np.ones((7, 7), np.uint8))
    img = img * (1 - 0.35 * np.clip(cv2.GaussianBlur(d, (0, 0), 3) - m, 0, 1)[..., None])
    return board(img, m, col, seed, 14), m
pm = cmask(poly([(HX0 - 50, HY0), (HX0 + 50, HY0), (HX0 + 60, HY0 + 120), (HX0 - 60, HY0 + 120)]))
img = board(img, pm, KRAFT, 30, 30)
allm = pm.copy()
for i, (dx, ln, spr) in enumerate(((-45, 300, -30), (-15, 360, -10), (15, 350, 10), (45, 290, 30))):
    img, m = strip(img, [(HX0 + dx, HY0 + 100), (HX0 + dx + spr * 0.5, HY0 + 100 + ln * 0.5), (HX0 + dx + spr, HY0 + 100 + ln)], 14, 9, KRAFT * (0.92 + 0.04 * i), 40 + i)
    allm = np.maximum(allm, m)
img, m = strip(img, [(HX0 - 56, HY0 + 50), (HX0 - 110, HY0 + 130), (HX0 - 130, HY0 + 230)], 13, 8, KRAFT * 0.9, 50)
allm = np.maximum(allm, m)
lab[(allm > 0.5) & (lab == 0)] = 5
J["hand"] = dict(wrist=[HX0, HY0 + 6], tip=[HX0, HY0 + 460])

cv2.imwrite(f"{OUT}/BOX_paint.png", np.clip(img, 0, 255).astype(np.uint8))
cv2.imwrite(f"{OUT}/BOX_parts.png", lab)
json.dump(J, open(f"{OUT}/BOX.json", "w"), indent=1)
q = np.clip(img, 0, 255).astype(np.uint8)
cv2.imwrite(f"{OUT}/BOX_check.jpg", np.hstack([cv2.resize(q, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), cv2.resize(cv2.applyColorMap(lab * 50, cv2.COLORMAP_JET), None, fx=0.5, fy=0.5)]))
print("ok", [int((lab == k).sum()) for k in range(1, 6)])
