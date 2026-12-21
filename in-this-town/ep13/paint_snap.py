"""Paint OUR thing for In This Town #13, THE ONE WHO TAKES THE PHOTO, on a plain backdrop, in parts that are far apart, so one img2img blend gives pieces that
move on their own (snap.py). Our own design: a knitted purple Christmas jumper with gold and cream bands, a tall rolled collar and sleeves that go on for ever,
thin charcoal legs in red tartan house slippers, a smooth blank head (no eyes, no mouth: the code tapes bits of old photos on it), long pale fingers and an old
boxy mint-green instant camera (no brand). Not any known character.
  python3 paint_snap.py <dir> -> SNAP.png + SNAP_parts.png (1 head, 2 body, 3 legL, 4 legR, 5 sleeve strip, 6 camera + fingers, 7 open hand) + SNAP.json"""
import json, math, os, sys
import cairocffi as cairo
import cv2
import numpy as np
import paintlib as PL
from paintlib import cmask, shade, ell, poly, Wp, Hp

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
BG = (96, 88, 80)
SKIN = np.array((206, 212, 222), np.float32)  # BGR, pale, a bit warm
PUR, PUR2 = np.array((206, 58, 156), np.float32), np.array((138, 28, 98), np.float32)
GOLD, CREAM, PINK = np.array((40, 178, 246), np.float32), np.array((214, 230, 240), np.float32), np.array((150, 70, 232), np.float32)
CHAR = np.array((74, 58, 50), np.float32)
MINT, MINTD = np.array((168, 206, 132), np.float32), np.array((120, 150, 88), np.float32)

img = np.zeros((Hp, Wp, 3), np.float32) + np.array(BG, np.float32)
lab = np.zeros((Hp, Wp), np.uint8)
J = {}


def tex(img, m, col, R, spec=0.10, amb=0.40, flat=0.0):
    lam, sp = shade(m, R, spec=spec, amb=amb, flat=flat)
    c = col * lam[..., None] + 255 * sp[..., None]
    a = np.clip(m, 0, 1)[..., None]
    return img * (1 - a) + np.clip(c, 0, 255) * a


def stroke(pts, w, cap=cairo.LINE_CAP_ROUND):
    def f(c):
        c.set_line_width(w), c.set_line_cap(cap), c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.stroke()
    return f


def knit(x0, y0, bands, st=15.0, period=None):
    """colour map of a knitted cloth: V stitches + horizontal bands. bands = [(v0, v1, kind)] measured from y0 (repeats with period)"""
    v = yy - y0
    if period:
        v = np.mod(v, period)
    c = np.zeros((Hp, Wp, 3), np.float32) + PUR
    u = xx - x0
    for v0, v1, kind in bands:
        b = np.clip((v - v0) / 2 + 0.5, 0, 1) * np.clip((v1 - v) / 2 + 0.5, 0, 1)
        if kind == "gold":
            col = GOLD
        elif kind == "cream":
            col = CREAM
        elif kind == "zig":  # cream zigzag on gold
            z_ = np.abs(np.mod(u, 48) - 24) / 24 * (v1 - v0 - 22) + v0 + 11
            k = np.clip((9 - np.abs(v - z_)) / 2 + 0.5, 0, 1)[..., None]
            col = GOLD * (1 - k) + PUR2 * k
        elif kind == "dia":  # cream diamonds (snow) on purple
            d = np.abs(np.mod(u + 36, 72) - 36) / 30 + np.abs(v - (v0 + v1) / 2) / ((v1 - v0) / 2 - 4)
            k = np.clip((1 - d) * 14 + 0.5, 0, 1) * np.clip((d - 0.35) * 14 + 0.5, 0, 1)
            k = k[..., None]
            col = PUR * (1 - k) + CREAM * k
        elif kind == "pink":
            col = PINK
        c = c * (1 - b[..., None]) + col * b[..., None]
    # stitches: small V's
    p = np.mod(u, st) / st
    q = np.mod(yy + np.abs(p - 0.5) * st * 1.1, st * 0.72) / (st * 0.72)
    s = 0.80 + 0.26 * np.sin(np.pi * q) * (0.55 + 0.45 * np.sin(np.pi * np.mod(2 * p, 1)))
    return c * s[..., None]


# ---------------- head (1): long smooth blank egg, faint eye hollows, a hint of a nose under the skin, small ears
HX, HY, RX, RY = 250, 330, 118, 158
ears = np.clip(cmask(ell(HX - RX + 2, HY + 12, 24, 40)) + cmask(ell(HX + RX - 2, HY + 12, 24, 40)), 0, 1)
img = tex(img, ears, SKIN * 0.94, 26)
neck = cmask(poly([(HX - 46, HY + 100), (HX + 46, HY + 100), (HX + 52, HY + 250), (HX - 52, HY + 250)]))
img = tex(img, neck, SKIN * 0.86, 52)
hd = cmask(poly([(HX, HY - RY), (HX + RX * 1.02, HY - RY), (HX + RX * 1.10, HY - 10), (HX + RX * 0.98, HY + 40), (HX + RX * 0.82, HY + 120), (HX + 50, HY + RY), (HX, HY + RY),
                 (HX - 50, HY + RY), (HX - RX * 0.82, HY + 120), (HX - RX * 0.98, HY + 40), (HX - RX * 1.10, HY - 10), (HX - RX * 1.02, HY - RY), (HX, HY - RY)], True))
img = tex(img, hd, SKIN, RX, spec=0.22)
for sx in (-1, 1):
    g = np.exp(-((xx - HX - sx * 46) / 30) ** 2 - ((yy - HY + 12) / 22) ** 2) * hd
    img = img * (1 - 0.20 * g[..., None])
g = np.exp(-((xx - HX - 9) / 9) ** 2 - ((yy - HY - 34) / 34) ** 2) * hd
img = img * (1 - 0.10 * g[..., None])
g = np.exp(-((xx - HX + 5) / 8) ** 2 - ((yy - HY - 30) / 34) ** 2) * hd
img = img + 12 * g[..., None]
hm = np.clip(hd + ears + neck, 0, 1)
lab[hm > 0.5] = 1
J["head"] = dict(c=[HX, HY], rx=RX, ry=RY, neck=[HX, HY + 200], top=[HX, HY - RY - 2], eyes=[[HX - 48, HY - 14], [HX + 48, HY - 14]], mouth=[HX, HY + 78])

# ---------------- body (2): the jumper
BX, BT, BB = 790, 110, 960
body = cmask(poly([(BX - 70, BT + 130), (BX - 110, BT + 142), (BX - 142, BT + 170), (BX - 146, BT + 230),
                   (BX - 150, BT + 420), (BX - 140, BT + 640), (BX - 142, BB - 30), (BX - 140, BB), (BX + 140, BB), (BX + 142, BB - 30),
                   (BX + 140, BT + 640), (BX + 150, BT + 420), (BX + 146, BT + 230), (BX + 142, BT + 170), (BX + 110, BT + 142), (BX + 70, BT + 130),
                   (BX + 30, BT + 120), (BX - 30, BT + 120), (BX - 70, BT + 130)], True))
cm = knit(BX, BT + 210, [(0, 16, "cream"), (28, 96, "zig"), (108, 124, "cream"), (190, 290, "dia"), (350, 366, "gold"), (380, 452, "zig"), (464, 480, "gold"), (540, 640, "dia")])
img = tex(img, body, cm, 120, spec=0.05, amb=0.50)
hem = cmask(poly([(BX - 146, BB - 56), (BX + 146, BB - 56), (BX + 138, BB + 8), (BX - 138, BB + 8)]))
rib = 0.80 + 0.22 * np.sin(2 * np.pi * (xx - BX) / 17)
img = tex(img, hem, (PUR2 * 1.25)[None, None] * rib[..., None], 40, spec=0.04)
coll = np.zeros((Hp, Wp), np.float32)
for k, (cy, rw) in enumerate(((BT + 124, 92), (BT + 82, 86), (BT + 42, 82))):  # a tall rolled collar
    r_ = cmask(ell(BX, cy, rw, 34))
    img = tex(img, r_, (GOLD if k == 1 else PUR * 1.05)[None, None] * rib[..., None], 30, spec=0.05)
    coll = np.maximum(coll, r_)
bm = np.clip(body + hem + coll, 0, 1)
lab[(bm > 0.5) & (lab == 0)] = 2
J["body"] = dict(neck=[BX, BT + 34], shoulders=[[BX - 118, BT + 190], [BX + 118, BT + 190]], hips=[[BX - 66, BB - 20], [BX + 66, BB - 20]], hem=[BX, BB])

# ---------------- legs (3, 4): thin charcoal trousers, red tartan slippers with a cream pompom
for n, li, LX, sd in (("legL", 3, 640, -1), ("legR", 4, 930, 1)):
    LT, LB = 1030, 1800
    leg = cmask(poly([(LX - 44, LT), (LX + 44, LT), (LX + 34, LB - 20), (LX - 34, LB - 20)]))
    img = tex(img, leg, CHAR * (0.92 + 0.08 * np.sin(2 * np.pi * (xx - LX) / 13))[..., None], 40, spec=0.03, amb=0.5)
    sl = cmask(ell(LX + sd * 20, LB + 10, 84, 46))
    t1, t2 = np.mod(xx - LX, 34) < 12, np.mod(yy - LB, 30) < 11
    tart = np.zeros((Hp, Wp, 3), np.float32) + np.array((44, 36, 200), np.float32)
    tart[t1] *= 0.62
    tart[t2] *= 0.62
    thin = (np.abs(np.mod(xx - LX, 34) - 24) < 2) | (np.abs(np.mod(yy - LB, 30) - 21) < 2)
    tart[thin] = (60, 190, 240)
    img = tex(img, sl, tart, 44, spec=0.05)
    cuff = cmask(ell(LX, LB - 28, 50, 20))
    img = tex(img, cuff, CREAM * 1.0, 18, spec=0.03)
    pom = cmask(ell(LX + sd * 34, LB - 12, 22, 21))
    img = tex(img, pom, CREAM * 1.02, 20, spec=0.03)
    m = np.clip(leg + sl + cuff + pom, 0, 1)
    lab[(m > 0.5) & (lab == 0)] = li
    J[n] = dict(hip=[LX, LT + 10], foot=[LX, LB + 54])

# ---------------- a strip of sleeve (5): laid along a curve by the code
SX, S0, S1, SW_ = 110, 640, 1640, 54
st_ = np.clip(cmask(poly([(SX - SW_, S0 + 52), (SX + SW_, S0 + 52), (SX + SW_ - 6, S1), (SX - SW_ + 6, S1)])) + cmask(ell(SX, S0 + 54, SW_, 54)), 0, 1)
cs = knit(SX, S0, [(40, 54, "cream"), (64, 118, "zig"), (128, 142, "cream"), (200, 270, "dia")], st=13.5, period=320)
img = tex(img, st_, cs, 54, spec=0.05, amb=0.50)
cf = cmask(poly([(SX - SW_ - 2, S1 - 30), (SX + SW_ + 2, S1 - 30), (SX + SW_ - 4, S1 + 60), (SX - SW_ + 4, S1 + 60)]))
img = tex(img, cf, GOLD[None, None] * (0.78 + 0.24 * np.sin(2 * np.pi * (xx - SX) / 14))[..., None], 40, spec=0.05)
m = np.clip(st_ + cf, 0, 1)
lab[(m > 0.5) & (lab == 0)] = 5
J["sleeve"] = dict(x=SX, y0=S0 + 6, y1=S1 + 56, w=SW_)


def finger(img, pts, w0, w1, col=SKIN):
    """a long bony finger: tapered, with swollen joints"""
    m = np.zeros((Hp, Wp), np.float32)
    n = 14 * (len(pts) - 1)
    P = np.array(pts, np.float32)
    u = np.linspace(0, len(P) - 1, n)
    X, Y = np.interp(u, range(len(P)), P[:, 0]), np.interp(u, range(len(P)), P[:, 1])
    X, Y = np.convolve(np.pad(X, 4, "edge"), np.ones(9) / 9, "valid"), np.convolve(np.pad(Y, 4, "edge"), np.ones(9) / 9, "valid")
    def f(c):
        for i in range(n):
            r = w0 + (w1 - w0) * i / n
            r *= 1 + 0.16 * max(0, 1 - min(abs(u[i] - k) for k in range(1, len(P) - 1)) / 0.22) if len(P) > 2 else 1
            c.arc(float(X[i]), float(Y[i]), float(r), 0, 7), c.fill()
    m = np.clip(cmask(f), 0, 1)
    d = cv2.dilate(m, np.ones((7, 7), np.uint8))  # a soft dark edge so that the fingers read one by one
    img = img * (1 - 0.35 * np.clip(cv2.GaussianBlur(d, (0, 0), 3) - m, 0, 1)[..., None])
    return tex(img, m, col, w0 * 1.1, spec=0.12, amb=0.5), m


# ---------------- the camera with its fingers (6)
CX, CY = 400, 900
cam = np.zeros((Hp, Wp), np.float32)
def rr(x, y, w, h, r):
    def f(c):
        c.new_path()
        for a, (ox, oy) in zip(range(4), ((x + w - r, y + h - r), (x + r, y + h - r), (x + r, y + r), (x + w - r, y + r))):
            c.arc(ox, oy, r, a * math.pi / 2, (a + 1) * math.pi / 2)
        c.close_path(), c.fill()
    return f
top = cmask(rr(CX - 62, CY - 132, 124, 60, 16))
img = tex(img, top, MINTD * 1.05, 26, spec=0.18)
bodyc = cmask(rr(CX - 128, CY - 92, 256, 196, 26))
img = tex(img, bodyc, MINT, 40, spec=0.22, amb=0.5)
slot = cmask(rr(CX - 108, CY + 74, 216, 14, 5))
img = img * (1 - slot[..., None]) + np.array((30, 34, 30), np.float32) * slot[..., None]
band = cmask(rr(CX - 128, CY + 44, 256, 14, 3))
img = img * (1 - 0.9 * band[..., None]) + CREAM * 0.95 * 0.9 * band[..., None]
fl = cmask(rr(CX - 44, CY - 122, 88, 38, 8))
img = tex(img, fl, np.array((226, 236, 240), np.float32), 16, spec=0.5, amb=0.6)
for r, col, sp in ((76, (52, 52, 56), 0.35), (60, (150, 160, 164), 0.5), (50, (26, 24, 26), 0.3), (34, (70, 40, 44), 0.7), (18, (16, 12, 14), 0.9)):
    m = cmask(ell(CX, CY - 18, r, r))
    img = tex(img, m, np.array(col, np.float32), r * 0.5, spec=sp, amb=0.55)
g = cmask(ell(CX - 16, CY - 34, 10, 8))
img = img * (1 - 0.85 * g[..., None]) + 250 * 0.85 * g[..., None]
btn = cmask(ell(CX + 98, CY - 66, 15, 15))
img = tex(img, btn, np.array((46, 40, 214), np.float32), 14, spec=0.4)
cam = np.clip(top + bodyc, 0, 1)
fm = np.zeros((Hp, Wp), np.float32)
for sd in (-1, 1):
    for i in range(4):  # fingers come round the sides, over the front
        y0 = CY - 66 + 46 * i
        img, m = finger(img, [(CX + sd * 176, y0 + 18), (CX + sd * 150, y0 - 4), (CX + sd * 116, y0 + 4), (CX + sd * (82 - 5 * (i % 2)), y0 + 14)], 17, 12)
        fm = np.maximum(fm, m)
    pm = cmask(ell(CX + sd * 176, CY + 20, 26, 92))
    img = tex(img, pm * (1 - fm), SKIN * 0.9, 24, spec=0.08)
    fm = np.maximum(fm, pm)
m = np.clip(cam + fm, 0, 1)
lab[(m > 0.5) & (lab == 0)] = 6
J["cam"] = dict(c=[CX, CY], wrists=[[CX - 178, CY + 92], [CX + 178, CY + 92]], lens=[CX, CY - 18], flash=[CX, CY - 103], w=256)

# ---------------- an open hand hanging down (7), long fingers
X0, Y0 = 400, 1200
pm = cmask(poly([(X0 - 34, Y0), (X0 + 34, Y0), (X0 + 62, Y0 + 110), (X0 + 50, Y0 + 170), (X0 - 50, Y0 + 170), (X0 - 62, Y0 + 110)]))
allm = pm.copy()
img = tex(img, pm, SKIN, 44, spec=0.10, amb=0.5)
for i, (dx, ln, sp) in enumerate(((-44, 270, -26), (-15, 330, -8), (16, 322, 10), (45, 262, 30))):
    img, m = finger(img, [(X0 + dx, Y0 + 130), (X0 + dx + sp * 0.5, Y0 + 130 + ln * 0.40), (X0 + dx + sp, Y0 + 130 + ln * 0.75), (X0 + dx + sp * 1.2, Y0 + 130 + ln)], 19, 10)
    allm = np.maximum(allm, m)
img, m = finger(img, [(X0 - 50, Y0 + 60), (X0 - 104, Y0 + 130), (X0 - 116, Y0 + 220)], 18, 11)
allm = np.maximum(allm, m)
lab[(allm > 0.5) & (lab == 0)] = 7
J["hand"] = dict(wrist=[X0, Y0 + 6], tip=[X0, Y0 + 460])

cv2.imwrite(f"{OUT}/SNAP.png", np.clip(img, 0, 255).astype(np.uint8))
cv2.imwrite(f"{OUT}/SNAP_parts.png", lab)
json.dump(J, open(f"{OUT}/SNAP.json", "w"), indent=1)
q = np.clip(img, 0, 255).astype(np.uint8)
cv2.imwrite(f"{OUT}/SNAP_check.jpg", np.hstack([cv2.resize(q, None, fx=0.6, fy=0.6, interpolation=cv2.INTER_AREA), cv2.resize(cv2.applyColorMap(lab * 32, cv2.COLORMAP_JET), None, fx=0.6, fy=0.6)]))
print("ok", [int((lab == k).sum()) for k in range(1, 8)])
