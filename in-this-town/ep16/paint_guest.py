"""Paint OUR thing for In This Town #16, THE FIFTH PLATE, on a plain backdrop, in parts that are far apart, so one img2img blend gives pieces
that move on their own (guest.py). Our own design: a far-too-tall, thin dinner guest in a black tailcoat with a white shirt front, a red bow tie
and a white napkin tucked in at the collar; no head: on a short silver stem sits a round silver serving platter, covered by a polished silver
dome lid with a round knob, a crumpled gold paper party crown on top. Under the lid (drawn by the code) the platter is served full of eyes.
Long black sleeves, white gloves with long fingers, a silver fork and a silver knife. Not any known character.
  python3 paint_guest.py <dir> -> GUEST_paint.png + GUEST_parts.png (1 body, 2 dome, 3 sleeve, 4 glove, 5 fork, 6 knife, 7 shoe) + GUEST.json"""
import json, math, os, sys
import cairocffi as cairo
import cv2
import numpy as np
from paintlib import cmask, shade, ell, poly, Wp, Hp

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
BG = (96, 88, 80)
img = np.zeros((Hp, Wp, 3), np.float32) + np.array(BG, np.float32)
lab = np.zeros((Hp, Wp), np.uint8)
J = {}
BLACK = np.array((44, 36, 34), np.float32)
SATIN = np.array((66, 56, 54), np.float32)
WHITE = np.array((236, 240, 244), np.float32)
REDC = np.array((40, 40, 196), np.float32)
SILV = np.array((206, 204, 200), np.float32)
GOLD = np.array((60, 186, 236), np.float32)
rng = np.random.default_rng(16)


def fill(img, m, col, R_, spec=0.10, amb=0.42, flat=0.0, tex=0.0, seed=0):
    lam, sp = shade(m, R_, spec=spec, amb=amb, flat=flat)
    c = col * lam[..., None] + 255 * sp[..., None]
    if tex:
        n = cv2.GaussianBlur(np.random.default_rng(seed).normal(0, 1, (Hp, Wp)).astype(np.float32), (0, 0), 1.2)
        c = c * (1 + tex * n[..., None])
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


def metal(img, m, cx, top, bot, col=SILV, warm=True, spec=0.55):
    """polished silver: a fake room reflected in it (warm window band above, dark band, floor light below), round shading, hard highlights"""
    lam, sp = shade(m, 70, spec=spec, amb=0.50, flat=0.0)
    v = np.clip((yy - top) / max(1, bot - top), 0, 1)
    u = (xx - cx) / 220.0
    env = 0.95 - 0.55 * np.exp(-((v - 0.55) / 0.16) ** 2) + 0.25 * np.exp(-((v - 0.18) / 0.08) ** 2)
    env = env + 0.18 * np.sin(u * 3.1 + 0.6)
    tint = np.array((0.92, 0.98, 1.10) if warm else (1.0, 1.0, 1.0), np.float32)
    c = col * tint * (env * lam)[..., None] + 255 * sp[..., None] * 1.2
    a = np.clip(m, 0, 1)[..., None]
    return img * (1 - a) + np.clip(c, 0, 255) * a


# ---------------- 1: the body: tailcoat torso, shirt front, bow tie, napkin; a short silver stem and the round platter on top
PX, PY, PRX, PRY = 330, 420, 200, 58           # the platter (seen a little from above)
SHY = 600                                       # shoulder line
torso = cmask(poly([(PX - 210, SHY + 40), (PX - 170, SHY - 10), (PX - 60, SHY - 40), (PX + 60, SHY - 40), (PX + 170, SHY - 10), (PX + 210, SHY + 40),
                    (PX + 190, 860), (PX + 130, 1080), (PX + 140, 1250), (PX + 175, 1420), (PX + 60, 1400), (PX, 1240),
                    (PX - 60, 1400), (PX - 175, 1420), (PX - 140, 1250), (PX - 130, 1080), (PX - 190, 860)]))
img = fill(img, torso, BLACK, 90, spec=0.06, amb=0.40, tex=0.05, seed=1)
# satin lapels
for sg in (-1, 1):
    lap = cmask(poly([(PX + sg * 50, SHY - 34), (PX + sg * 150, SHY - 6), (PX + sg * 120, 760), (PX + sg * 72, 980), (PX + sg * 34, 980), (PX + sg * 30, SHY + 40)]))
    img = fill(img, lap, SATIN, 30, spec=0.35, amb=0.45)
# white shirt front (a bib) with three studs
bib = cmask(poly([(PX - 42, SHY - 30), (PX + 42, SHY - 30), (PX + 50, 820), (PX + 30, 980), (PX - 30, 980), (PX - 50, 820)]))
img = fill(img, bib, WHITE, 40, spec=0.08, amb=0.62)
for yv in (840, 900, 955):
    img = fill(img, cmask(ell(PX, yv, 9, 9)), BLACK, 8, spec=0.5)
# the white napkin tucked in at the collar: a big folded triangle with a red stripe
nap = cmask(poly([(PX - 115, SHY - 20), (PX + 115, SHY - 20), (PX + 10, 820), (PX - 5, 820)]))
img = fill(img, nap, WHITE * 0.98, 60, spec=0.05, amb=0.60, tex=0.03, seed=3)
def napline(c):
    c.set_source_rgba(0.75, 0.12, 0.12, 0.9), c.set_line_width(12)
    c.move_to(PX - 92, SHY - 4), c.line_to(PX + 92, SHY - 4), c.stroke()
    c.set_source_rgba(0.55, 0.55, 0.6, 0.55), c.set_line_width(3)
    for dx in (-60, -20, 25, 65):   # cloth folds
        c.move_to(PX + dx, SHY + 10), c.curve_to(PX + dx * 0.6, SHY + 90, PX + dx * 0.3, SHY + 160, PX + dx * 0.1, 800), c.stroke()
img = over(img, cairo_rgba(napline))
# wing collar + red bow tie (above the napkin)
col_ = cmask(poly([(PX - 40, SHY - 58), (PX + 40, SHY - 58), (PX + 52, SHY - 24), (PX - 52, SHY - 24)]))
img = fill(img, col_, WHITE, 14, spec=0.1, amb=0.6)
for sg in (-1, 1):
    bw = cmask(poly([(PX, SHY - 40), (PX + sg * 62, SHY - 66), (PX + sg * 70, SHY - 12), (PX, SHY - 36)]))
    img = fill(img, bw, REDC, 18, spec=0.25, amb=0.5)
img = fill(img, cmask(ell(PX, SHY - 39, 17, 15)), REDC * 0.9, 12, spec=0.3)
# a white pocket square
img = fill(img, cmask(poly([(PX - 175, 720), (PX - 115, 712), (PX - 120, 738), (PX - 170, 744)])), WHITE, 6, spec=0.1, amb=0.6)
# the stem
stem = cmask(poly([(PX - 26, PY + 30), (PX + 26, PY + 30), (PX + 34, SHY - 56), (PX - 34, SHY - 56)]))
img = metal(img, stem, PX, PY, SHY, spec=0.5)
# the platter: rim + well, seen from above
plat = cmask(ell(PX, PY, PRX, PRY))
img = metal(img, plat, PX, PY - PRY, PY + PRY, spec=0.6)
well = cmask(ell(PX, PY - 2, PRX * 0.80, PRY * 0.74))
img = metal(img, well, PX, PY - PRY, PY + PRY, col=SILV * 0.86, spec=0.35)
def rimline(c):
    c.save(), c.translate(PX, PY), c.scale(PRX, PRY)
    c.arc(0, 0, 1.0, 0, 2 * math.pi), c.restore()
    c.set_source_rgba(0.25, 0.24, 0.24, 0.8), c.set_line_width(3), c.stroke()
    c.save(), c.translate(PX, PY + 6), c.scale(PRX, PRY)
    c.arc(0, 0, 1.0, 0.15, math.pi - 0.15), c.restore()
    c.set_source_rgba(0.12, 0.12, 0.13, 0.7), c.set_line_width(8), c.stroke()   # the platter's thickness, under the rim
img = over(img, cairo_rgba(rimline))
bodym = np.clip(torso + stem + plat + cv2.dilate(col_, np.ones((5, 5), np.uint8)) + nap, 0, 1)
lab[bodym > 0.5] = 1
J["body"] = dict(platter=[PX, PY, PRX, PRY], hip=[PX, 1250], hips=[[PX - 80, 1250], [PX + 80, 1250]], shoulders=[[PX - 185, SHY + 10], [PX + 185, SHY + 10]],
                 top=[PX, PY - PRY], tie=[PX, SHY - 39], chest=[PX, 820], waist=[PX, 1080])

# ---------------- 2: the dome lid, with a knob and a crooked paper crown
DX, DB, DRX, DH = 830, 520, 200, 250            # rim centre (DX, DB), half width, height
dome = cmask(lambda c: (c.save(), c.translate(DX, DB), c.scale(DRX, DH), c.arc(0, 0, 1, math.pi, 2 * math.pi), c.restore(),
                        c.save(), c.translate(DX, DB), c.scale(DRX, PRY * 0.9), c.arc(0, 0, 1, 0, math.pi), c.restore(), c.fill()))
img = metal(img, dome, DX, DB - DH, DB + 30, spec=0.7)
lip = np.clip(cmask(ell(DX, DB, DRX + 8, PRY * 0.95)) - cmask(ell(DX, DB - 8, DRX - 4, PRY * 0.78)), 0, 1)
img = metal(img, lip, DX, DB - 40, DB + 50, spec=0.6)
def domehl(c):
    c.set_source_rgba(1, 1, 1, 0.75), c.set_line_width(14), c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.save(), c.translate(DX, DB), c.scale(DRX * 0.78, DH * 0.80)
    c.arc(0, 0, 1, math.pi * 1.14, math.pi * 1.38), c.restore(), c.stroke()
    c.set_source_rgba(1, 1, 1, 0.45), c.set_line_width(6)
    c.save(), c.translate(DX, DB), c.scale(DRX * 0.62, DH * 0.62)
    c.arc(0, 0, 1, math.pi * 1.62, math.pi * 1.78), c.restore(), c.stroke()
    # a tiny warm window reflected on the right
    c.set_source_rgba(1, 0.86, 0.55, 0.55)
    c.rectangle(DX + 70, DB - 175, 26, 40), c.fill(), c.rectangle(DX + 100, DB - 172, 22, 38), c.fill()
img = over(img, cairo_rgba(domehl))
knob = cmask(ell(DX, DB - DH - 10, 34, 26))
kstem = cmask(poly([(DX - 14, DB - DH + 10), (DX + 14, DB - DH + 10), (DX + 10, DB - DH - 8), (DX - 10, DB - DH - 8)]))
img = metal(img, np.clip(knob + kstem, 0, 1), DX, DB - DH - 40, DB - DH + 10, spec=0.8)
# the paper crown: a crumpled gold band with zigzag points, tilted, round the knob
CRX, CRY, CRT = DX - 6, DB - DH + 8, -0.14
def crownpath(c):
    c.save(), c.translate(CRX, CRY), c.rotate(CRT)
    pts = []
    n = 9
    for i in range(n + 1):
        x = -120 + 240 * i / n
        pts.append((x, -70 if i % 2 == 0 else -18))
    c.move_to(-128, 26)
    for x, y in pts:
        c.line_to(x + rng.uniform(-4, 4), y + rng.uniform(-6, 6))
    c.line_to(128, 26), c.curve_to(60, 46, -60, 46, -128, 26), c.close_path()
    c.restore()
crown = cmask(lambda c: (crownpath(c), c.fill()))
img = fill(img, crown, GOLD, 22, spec=0.30, amb=0.55, flat=1.0, tex=0.06, seed=5)
def creases(c):
    c.save(), c.translate(CRX, CRY), c.rotate(CRT)
    c.set_line_width(3)
    for x in (-90, -40, 15, 70, 105):
        c.set_source_rgba(0.45, 0.30, 0.05, 0.6)
        c.move_to(x, -30), c.line_to(x + rng.uniform(-10, 10), 34), c.stroke()
    c.restore()
img = over(img, cairo_rgba(creases))
domem = np.clip(dome + lip + knob + kstem + crown, 0, 1)
lab[(domem > 0.5) & (lab == 0)] = 2
J["dome"] = dict(rim=[DX, DB], rx=DRX, h=DH, top=[DX, DB - DH - 70], back=[DX, DB - PRY * 0.5])

# ---------------- 3: a black sleeve (laid along a curve by the code for arms and legs)
TX, T0, T1, TW = 610, 760, 1880, 34
tm = cmask(poly([(TX - TW, T0), (TX + TW, T0), (TX + TW, T1), (TX - TW, T1)]))
lam, sp = shade(tm, TW, spec=0.10, amb=0.40, flat=0.0)
fold = 0.90 + 0.10 * np.sin((yy - (xx - TX) * 0.8) / 23.0)
c_ = BLACK * (fold * lam)[..., None] + 255 * sp[..., None]
img = img * (1 - tm[..., None]) + np.clip(c_, 0, 255) * tm[..., None]
lab[(tm > 0.5) & (lab == 0)] = 3
J["tube"] = dict(x=TX, y0=T0 + 8, y1=T1 - 8, w=TW)

# ---------------- 4: a white glove with a cuff and long thin fingers (palm down, fingers pointing down the sheet)
HX0, HY0 = 960, 700
cuff = cmask(poly([(HX0 - 52, HY0 - 70), (HX0 + 52, HY0 - 70), (HX0 + 50, HY0 + 6), (HX0 - 50, HY0 + 6)]))
img = fill(img, cuff, WHITE, 20, spec=0.12, amb=0.6)
palm = cmask(poly([(HX0 - 50, HY0), (HX0 + 50, HY0), (HX0 + 58, HY0 + 120), (HX0 - 58, HY0 + 120)]))
img = fill(img, palm, WHITE * 0.97, 34, spec=0.10, amb=0.55, tex=0.03, seed=7)
allm = np.clip(cuff + palm, 0, 1)
def finger(img, pts, w0, w1, seed):
    P = np.array(pts, np.float32)
    n = 30
    u = np.linspace(0, len(P) - 1, n)
    X, Y = np.interp(u, range(len(P)), P[:, 0]), np.interp(u, range(len(P)), P[:, 1])
    def f(c):
        for i in range(n - 1):
            r = w0 + (w1 - w0) * i / n
            c.move_to(X[i] - r, Y[i]), c.line_to(X[i] + r, Y[i]), c.line_to(X[i + 1] + r, Y[i + 1] + 2), c.line_to(X[i + 1] - r, Y[i + 1] + 2), c.close_path(), c.fill()
        c.arc(X[-1], Y[-1], w1, 0, 2 * math.pi), c.fill()
    m = np.clip(cmask(f), 0, 1)
    return fill(img, m, WHITE * 0.96, w0 * 1.2, spec=0.12, amb=0.55), m
for i, (dx, ln, spr) in enumerate(((-40, 300, -26), (-13, 360, -8), (14, 350, 8), (40, 290, 24))):
    img, m = finger(img, [(HX0 + dx, HY0 + 100), (HX0 + dx + spr * 0.5, HY0 + 100 + ln * 0.5), (HX0 + dx + spr, HY0 + 100 + ln)], 15, 11, 40 + i)
    allm = np.maximum(allm, m)
img, m = finger(img, [(HX0 - 54, HY0 + 50), (HX0 - 105, HY0 + 120), (HX0 - 125, HY0 + 210)], 14, 11, 50)
allm = np.maximum(allm, m)
def knuckles(c):
    c.set_source_rgba(0.55, 0.57, 0.62, 0.6), c.set_line_width(3)
    for dx in (-40, -13, 14, 40):
        c.move_to(HX0 + dx - 10, HY0 + 96), c.curve_to(HX0 + dx - 3, HY0 + 102, HX0 + dx + 3, HY0 + 102, HX0 + dx + 10, HY0 + 96), c.stroke()
img = over(img, cairo_rgba(knuckles))
lab[(allm > 0.5) & (lab == 0)] = 4
J["glove"] = dict(wrist=[HX0, HY0 - 40], tip=[HX0, HY0 + 460])

# ---------------- 5, 6: a silver fork and a silver knife (vertical, handle up)
FKX, FK0, FK1 = 820, 1180, 1720
fork = cmask(lambda c: (c.rectangle(FKX - 13, FK0, 26, 300), c.fill(), c.save(), c.translate(FKX, FK0), c.scale(18, 40), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore(), c.fill(),
                        c.move_to(FKX - 12, FK0 + 300), c.curve_to(FKX - 36, FK0 + 350, FKX - 40, FK0 + 380, FKX - 40, FK0 + 400), c.line_to(FKX + 40, FK0 + 400),
                        c.curve_to(FKX + 40, FK0 + 380, FKX + 36, FK0 + 350, FKX + 12, FK0 + 300), c.close_path(), c.fill(),
                        [(c.rectangle(FKX - 40 + 23 * i, FK0 + 396, 11, 150), c.fill()) for i in range(4)]))
img = metal(img, fork, FKX, FK0, FK1, spec=0.6, warm=False)
lab[(fork > 0.5) & (lab == 0)] = 5
J["fork"] = dict(grip=[FKX, FK0 + 120], tip=[FKX, FK0 + 540])
KNX, KN0 = 1010, 1180
knife = cmask(lambda c: (c.rectangle(KNX - 14, KN0, 28, 270), c.fill(), c.save(), c.translate(KNX, KN0), c.scale(18, 30), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore(), c.fill(),
                         c.move_to(KNX - 18, KN0 + 270), c.line_to(KNX + 20, KN0 + 270), c.line_to(KNX + 22, KN0 + 560), c.curve_to(KNX + 10, KN0 + 600, KNX - 8, KN0 + 600, KNX - 18, KN0 + 590),
                         c.close_path(), c.fill()))
img = metal(img, knife, KNX, KN0, KN0 + 600, spec=0.65, warm=False)
lab[(knife > 0.5) & (lab == 0)] = 6
J["knife"] = dict(grip=[KNX, KN0 + 110], tip=[KNX, KN0 + 590])

# ---------------- 7: a shiny black shoe (side view, toe to the right)
SX, SY = 220, 1700
shoe = cmask(lambda c: (c.move_to(SX - 70, SY - 60), c.line_to(SX + 10, SY - 64), c.curve_to(SX + 90, SY - 50, SX + 170, SY - 30, SX + 180, SY),
                        c.line_to(SX - 74, SY), c.close_path(), c.fill()))
img = fill(img, shoe, BLACK * 0.8, 26, spec=0.6, amb=0.35)
lab[(shoe > 0.5) & (lab == 0)] = 7
J["shoe"] = dict(ankle=[SX - 20, SY - 58], toe=[SX + 180, SY])

cv2.imwrite(f"{OUT}/GUEST_paint.png", np.clip(img, 0, 255).astype(np.uint8))
cv2.imwrite(f"{OUT}/GUEST_parts.png", lab)
json.dump(J, open(f"{OUT}/GUEST.json", "w"), indent=1)
q = np.clip(img, 0, 255).astype(np.uint8)
cv2.imwrite(f"{OUT}/GUEST_check.jpg", np.hstack([cv2.resize(q, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA),
                                                cv2.resize(cv2.applyColorMap(lab * 36, cv2.COLORMAP_JET), None, fx=0.5, fy=0.5)]))
print("ok", [int((lab == k).sum()) for k in range(1, 8)])
