"""Paint OUR too-tall yard thing, THE STANDER (In This Town #12), and four ordinary yard inflatables, on plain backdrops, in parts that are far apart,
so one img2img blend per sheet gives pieces that move on their own (stander.py).
THE STANDER (our own design): it is dressed like a cheap Christmas yard inflatable: glossy white vinyl skin with seams, red candy-cane spiral stripes on
a long thin body, a floppy striped stocking cap, two painted black oval eyes and a painted red smile (the code turns them into real eyes and a real mouth),
very long thin arms with puffy mitten hands, thin striped legs with round puffy feet, and NO fan and NO cord. Not any known character.
The four normal ones (generic, our own): a snowman (top hat, carrot nose, red scarf), a reindeer (brown, tan antlers, BLACK nose), a penguin (green
scarf), a gingerbread man (icing, red bow tie); each sits on a black fan base.
  python3 paint_stander.py <dir>  -> dir/STANDER.png + _parts.png (1 head, 2 body, 3 legL, 4 legR, 5 armL, 6 armR) + .json (joints)
                                     dir/INFL.png + _parts.png (1 snowman, 2 reindeer, 3 penguin, 4 ginger) + .json (base points)"""
import json, math, os, sys
import cairocffi as cairo
import cv2
import numpy as np
import paintlib as PL
from paintlib import cmask, shade, layer, ell, poly, Wp, Hp, BG

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
WHITE = (236, 238, 241)
RED = (44, 40, 206)
SEAM = (168, 168, 176)


def backdrop():
    img = np.zeros((Hp, Wp, 3), np.float32) + np.array(BG, np.float32)
    return img + cv2.GaussianBlur(PL.rng.normal(0, 3, (Hp, Wp)).astype(np.float32), (0, 0), 6)[..., None]


def stroke(pts, w, cap=True):
    def f(c):
        c.set_line_width(w)
        c.set_line_cap(cairo.LINE_CAP_ROUND if cap else cairo.LINE_CAP_BUTT)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.stroke()
    return f


def tex_layer(img, m, colmap, R, spec=0.30, flat=0.0):
    """like paintlib.layer, but the colour varies per pixel (stripes); glossy vinyl"""
    lam, sp = shade(m, R, spec=spec, flat=flat)
    c = colmap * lam[..., None] + 255 * sp[..., None]
    a = np.clip(m, 0, 1)[..., None]
    return img * (1 - a) + np.clip(c, 0, 255) * a


def stripes(ang, period, width, x0=0, y0=0):
    yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
    u = ((xx - x0) * math.cos(ang) + (yy - y0) * math.sin(ang)) % period
    s = np.clip((width - np.abs(u - period / 2)) / 2.0 + 0.5, 0, 1)  # soft-edged band
    return s


def candy(m, ang, period, width, x0=0, y0=0):
    s = stripes(ang, period, width, x0, y0)[..., None]
    return np.array(WHITE, np.float32) * (1 - s) + np.array(RED, np.float32) * s


def seam(img, m, pts, w=3, a=0.45):
    q = cmask(stroke(pts, w)) * m
    q = cv2.GaussianBlur(q, (0, 0), 0.8)
    return img * (1 - a * q[..., None]) + np.array(SEAM, np.float32) * a * q[..., None]


# ================= THE STANDER =================
img = backdrop()
lab = np.zeros((Hp, Wp), np.uint8)
SP = {}
# ---- HEAD (label 1): round vinyl head at (250, 400), floppy striped stocking cap leaning right
HX, HY, HR = 250, 430, 120
face = cmask(ell(HX, HY, HR, HR * 1.08))
img = tex_layer(img, face, np.zeros((Hp, Wp, 3), np.float32) + np.array(WHITE, np.float32), HR * 0.95, spec=0.35)
for dx in (-60, 0, 60):  # vinyl seams
    img = seam(img, face, [(HX + dx * 0.5, HY - HR), (HX + dx, HY), (HX + dx * 0.5, HY + HR)], 3, 0.30)
cap = cmask(lambda c: (c.move_to(HX - HR * 1.02, HY - 40), c.curve_to(HX - 90, HY - 260, HX + 120, HY - 330, HX + 250, HY - 250),
                       c.curve_to(HX + 290, HY - 225, HX + 300, HY - 190, HX + 270, HY - 175), c.curve_to(HX + 170, HY - 220, HX + 90, HY - 160, HX + HR * 1.02, HY - 40),
                       c.close_path(), c.fill()))
img = tex_layer(img, cap, candy(cap, 0.9, 70, 18, HX, HY), 60, spec=0.25)
brim = cmask(lambda c: (c.save(), c.translate(HX, HY - 52), c.rotate(-0.06), c.scale(HR * 1.10, 34), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore(), c.fill()))
img = tex_layer(img, brim, np.zeros((Hp, Wp, 3), np.float32) + np.array((228, 230, 234), np.float32), 26, spec=0.2)
pom = cmask(ell(HX + 282, HY - 178, 34, 34))
img = layer(img, pom, (232, 234, 238), 30, tex=0.12, spec=0.1)
# painted eyes (black ovals with a printed white glint) and a painted red smile: flat print on the vinyl
EY = HY + 8
eyes = []
for sx in (-1, 1):
    e = cmask(ell(HX + sx * 44, EY, 17, 25))
    img = img * (1 - e[..., None]) + np.array((22, 22, 26), np.float32) * e[..., None]
    g = cmask(ell(HX + sx * 44 - 5, EY - 9, 5, 7))
    img = img * (1 - g[..., None]) + np.array((235, 235, 240), np.float32) * g[..., None]
    eyes.append([HX + sx * 44, EY, 17, 25])
sm = cmask(lambda c: (c.set_line_width(12), c.set_line_cap(cairo.LINE_CAP_ROUND), c.move_to(HX - 80, HY + 48), c.curve_to(HX - 40, HY + 100, HX + 40, HY + 100, HX + 80, HY + 48), c.stroke()))
img = img * (1 - sm[..., None]) + np.array((36, 34, 196), np.float32) * sm[..., None]
for sx in (-1, 1):  # round cheek blush printed
    ch = cv2.GaussianBlur(cmask(ell(HX + sx * 78, HY + 44, 22, 14)), (0, 0), 6) * face
    img = img * (1 - 0.35 * ch[..., None]) + np.array((150, 150, 240), np.float32) * 0.35 * ch[..., None]
head_m = np.clip(face + cap + brim + pom, 0, 1)
lab[head_m > 0.5] = 1
SP["head"] = dict(c=[HX, HY], r=HR, eyes=eyes, mouth=[HX, HY + 74, 80, 24], neck=[HX, HY + int(HR * 1.08) - 6], top=[HX, HY - 330])

# ---- BODY (label 2): long thin capsule, x 790, y 130 .. 980, spiral stripes, a puffy white collar ring
BX, BT, BB = 790, 150, 980
body = cmask(lambda c: (c.move_to(BX - 96, BT + 60), c.curve_to(BX - 120, BT + 300, BX - 128, BT + 600, BX - 120, BB - 70),
                        c.curve_to(BX - 112, BB + 6, BX + 112, BB + 6, BX + 120, BB - 70), c.curve_to(BX + 128, BT + 600, BX + 120, BT + 300, BX + 96, BT + 60),
                        c.curve_to(BX + 80, BT - 6, BX - 80, BT - 6, BX - 96, BT + 60), c.close_path(), c.fill()))
img = tex_layer(img, body, candy(body, -0.55, 150, 34, BX, BT), 110, spec=0.32)
img = seam(img, body, [(BX - 4, BT + 20), (BX + 6, BB - 20)], 3, 0.25)
collar = cmask(lambda c: (c.save(), c.translate(BX, BT + 40), c.scale(118, 40), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore(), c.fill()))
img = tex_layer(img, collar, np.zeros((Hp, Wp, 3), np.float32) + np.array((230, 232, 236), np.float32), 34, spec=0.25)
for k, by in enumerate((BT + 230, BT + 380, BT + 530)):  # three printed green buttons
    b = cmask(ell(BX, by, 16, 16))
    img = layer(img, b, (60, 150, 40), 12, spec=0.5)
body_m = np.clip(body + collar, 0, 1)
lab[(body_m > 0.5) & (lab == 0)] = 2
SP["body"] = dict(neck=[BX, BT + 14], hips=[[BX - 62, BB - 40], [BX + 62, BB - 40]], shoulders=[[BX - 104, BT + 96], [BX + 104, BT + 96]], hem=[BX, BB])

# ---- LEGS (3, 4): thin striped tubes, round puffy white feet
for name, LX, li, sx in (("legL", 640, 3, -1), ("legR", 940, 4, 1)):
    LT, LB = 1040, 1790
    tube = cmask(poly([(LX - 44, LT), (LX + 44, LT), (LX + 36, LB - 30), (LX - 36, LB - 30)]))
    img = tex_layer(img, tube, candy(tube, 0.0 + 1.5708, 90, 22, LX, LT), 40, spec=0.3)
    foot = cmask(ell(LX + sx * 22, LB + 20, 74, 46))
    img = tex_layer(img, foot, np.zeros((Hp, Wp, 3), np.float32) + np.array(WHITE, np.float32), 40, spec=0.3)
    img = seam(img, foot, [(LX + sx * 22 - 70, LB + 20), (LX + sx * 22 + 70, LB + 20)], 2, 0.25)
    m = np.clip(tube + foot, 0, 1)
    lab[(m > 0.5) & (lab == 0)] = li
    SP[name] = dict(hip=[LX, LT + 8], foot=[LX, LB + 60])

# ---- ARMS (5, 6): very long thin striped tubes, puffy white mitten hands
for name, AX, li, sx in (("armL", 110, 5, -1), ("armR", 440, 6, 1)):
    AT, AE = 700, 1560
    tube = cmask(poly([(AX - 38, AT), (AX + 38, AT), (AX + 30, AE), (AX - 30, AE)]))
    img = tex_layer(img, tube, candy(tube, 1.5708, 84, 20, AX, AT), 34, spec=0.3)
    cuff = cmask(lambda c, AX=AX, AE=AE: (c.save(), c.translate(AX, AE), c.scale(46, 22), c.arc(0, 0, 1, 0, 2 * math.pi), c.restore(), c.fill()))
    img = tex_layer(img, cuff, np.zeros((Hp, Wp, 3), np.float32) + np.array((228, 230, 234), np.float32), 18, spec=0.2)
    hand = np.clip(cmask(ell(AX, AE + 92, 52, 80)) + cmask(ell(AX - sx * 46, AE + 70, 22, 38)), 0, 1)
    img = tex_layer(img, hand, np.zeros((Hp, Wp, 3), np.float32) + np.array(WHITE, np.float32), 40, spec=0.32)
    m = np.clip(tube + cuff + hand, 0, 1)
    lab[(m > 0.5) & (lab == 0)] = li
    SP[name] = dict(shoulder=[AX, AT + 16], hand=[AX, AE + 90], tip=[AX, AE + 172])

cv2.imwrite(f"{OUT}/STANDER.png", np.clip(img, 0, 255).astype(np.uint8))
cv2.imwrite(f"{OUT}/STANDER_parts.png", lab)
json.dump(SP, open(f"{OUT}/STANDER.json", "w"), indent=1)

# ================= the four ordinary inflatables (2 x 2 on one sheet) =================
img = backdrop()
lab = np.zeros((Hp, Wp), np.uint8)
IJ = {}


def base(img, x, y):
    b = cmask(ell(x, y, 92, 26))
    return layer(img, b, (30, 30, 34), 22, spec=0.35, flat=0.4), b


def solid(col):
    return np.zeros((Hp, Wp, 3), np.float32) + np.array(col, np.float32)


# 1 snowman: cell x 0..544, y 0..960 -> base at (272, 900)
X0, Y0 = 272, 900
img, b = base(img, X0, Y0)
low = cmask(ell(X0, Y0 - 210, 190, 200))
up = cmask(ell(X0, Y0 - 500, 140, 140))
img = tex_layer(img, low, solid(WHITE), 160)
img = tex_layer(img, up, solid(WHITE), 120)
for by in (Y0 - 290, Y0 - 200, Y0 - 110):
    img = layer(img, cmask(ell(X0, by, 16, 16)), (30, 30, 34), 12, spec=0.4)
scarf = cmask(poly([(X0 - 140, Y0 - 395), (X0 + 140, Y0 - 395), (X0 + 130, Y0 - 350), (X0 - 130, Y0 - 350)])) + cmask(poly([(X0 + 60, Y0 - 370), (X0 + 120, Y0 - 370), (X0 + 130, Y0 - 230), (X0 + 70, Y0 - 230)]))
img = tex_layer(img, np.clip(scarf, 0, 1), solid((40, 40, 200)), 30, spec=0.2)
hat = cmask(poly([(X0 - 90, Y0 - 620), (X0 - 80, Y0 - 800), (X0 + 80, Y0 - 800), (X0 + 90, Y0 - 620)]))
hbr = cmask(ell(X0, Y0 - 620, 140, 26))
img = tex_layer(img, hat, solid((34, 32, 36)), 60, spec=0.3)
img = tex_layer(img, hbr, solid((34, 32, 36)), 20, spec=0.3)
band = cmask(poly([(X0 - 88, Y0 - 650), (X0 + 88, Y0 - 650), (X0 + 87, Y0 - 690), (X0 - 87, Y0 - 690)]))
img = img * (1 - band[..., None]) + np.array((40, 40, 190), np.float32) * band[..., None]
for sx in (-1, 1):
    img = layer(img, cmask(ell(X0 + sx * 45, Y0 - 530, 14, 16)), (28, 28, 30), 10, spec=0.4)
nose = cmask(poly([(X0 - 2, Y0 - 518), (X0 - 2, Y0 - 482), (X0 + 115, Y0 - 492)]))
img = tex_layer(img, nose, solid((40, 130, 240)), 12, spec=0.3)
m = np.clip(low + up + scarf + hat + hbr + nose + b, 0, 1)
lab[m > 0.5] = 1
IJ["snowman"] = dict(base=[X0, Y0 + 10], top=[X0, Y0 - 800], face=[X0, Y0 - 520])

# 2 reindeer: cell x 544..1088, y 0..960 -> base at (816, 900)
X0, Y0 = 816, 900
img, b = base(img, X0, Y0)
BRN, TAN = (60, 98, 150), (130, 175, 215)
torso = cmask(ell(X0, Y0 - 240, 150, 230))
img = tex_layer(img, torso, solid(BRN), 140)
belly = cmask(ell(X0, Y0 - 210, 90, 160))
img = tex_layer(img, belly, solid(TAN), 80)
hd = cmask(ell(X0, Y0 - 560, 115, 105))
snout = cmask(ell(X0, Y0 - 500, 70, 52))
img = tex_layer(img, hd, solid(BRN), 100)
img = tex_layer(img, snout, solid(TAN), 50)
img = layer(img, cmask(ell(X0, Y0 - 520, 26, 20)), (26, 24, 28), 18, spec=0.5)  # black nose
for sx in (-1, 1):
    img = layer(img, cmask(ell(X0 + sx * 46, Y0 - 590, 14, 18)), (26, 26, 30), 10, spec=0.4)
    ear = cmask(ell(X0 + sx * 120, Y0 - 620, 46, 22))
    img = tex_layer(img, ear, solid(BRN), 20)
    ant = cmask(stroke([(X0 + sx * 50, Y0 - 650), (X0 + sx * 80, Y0 - 760), (X0 + sx * 70, Y0 - 860)], 26)) + cmask(stroke([(X0 + sx * 78, Y0 - 750), (X0 + sx * 150, Y0 - 800)], 22))
    img = tex_layer(img, np.clip(ant, 0, 1), solid(TAN), 14)
    torso = np.clip(torso + ear + ant, 0, 1)
m = np.clip(torso + hd + snout + b, 0, 1)
lab[(m > 0.5) & (lab == 0)] = 2
IJ["reindeer"] = dict(base=[X0, Y0 + 10], top=[X0, Y0 - 870], face=[X0, Y0 - 560])

# 3 penguin: cell x 0..544, y 960..1920 -> base at (272, 1860)
X0, Y0 = 272, 1860
img, b = base(img, X0, Y0)
bd = cmask(ell(X0, Y0 - 330, 170, 320))
img = tex_layer(img, bd, solid((36, 34, 40)), 150, spec=0.35)
bl = cmask(ell(X0, Y0 - 290, 115, 250))
img = tex_layer(img, bl, solid((236, 236, 240)), 100)
for sx in (-1, 1):
    img = layer(img, cmask(ell(X0 + sx * 40, Y0 - 520, 15, 18)), (24, 24, 28), 10, spec=0.4)
    img = tex_layer(img, cmask(ell(X0 + sx * 70, Y0 - 10, 62, 22)), solid((40, 150, 245)), 18)
beak = cmask(poly([(X0 - 34, Y0 - 480), (X0 + 34, Y0 - 480), (X0, Y0 - 430)]))
img = tex_layer(img, beak, solid((40, 150, 245)), 14)
sc = cmask(poly([(X0 - 150, Y0 - 420), (X0 + 150, Y0 - 420), (X0 + 140, Y0 - 380), (X0 - 140, Y0 - 380)]))
img = tex_layer(img, sc, solid((70, 150, 40)), 22, spec=0.2)
m = np.clip(bd + bl + beak + sc + b, 0, 1)
lab[(m > 0.5) & (lab == 0)] = 3
IJ["penguin"] = dict(base=[X0, Y0 + 10], top=[X0, Y0 - 650], face=[X0, Y0 - 500])

# 4 gingerbread man: cell x 544..1088, y 960..1920 -> base at (816, 1860)
X0, Y0 = 816, 1860
img, b = base(img, X0, Y0)
GB = (56, 108, 176)
g = np.clip(cmask(ell(X0, Y0 - 600, 110, 104)) + cmask(ell(X0, Y0 - 330, 140, 200))
            + cmask(stroke([(X0 - 110, Y0 - 430), (X0 - 210, Y0 - 330)], 74)) + cmask(stroke([(X0 + 110, Y0 - 430), (X0 + 210, Y0 - 330)], 74))
            + cmask(stroke([(X0 - 70, Y0 - 200), (X0 - 100, Y0 - 50)], 84)) + cmask(stroke([(X0 + 70, Y0 - 200), (X0 + 100, Y0 - 50)], 84)), 0, 1)
img = tex_layer(img, g, solid(GB), 90)
ice = np.zeros((Hp, Wp), np.float32)
for (xa, ya), (xb, yb) in (((X0 - 225, Y0 - 350), (X0 - 175, Y0 - 300)), ((X0 + 175, Y0 - 300), (X0 + 225, Y0 - 350)), ((X0 - 130, Y0 - 70), (X0 - 70, Y0 - 70)), ((X0 + 70, Y0 - 70), (X0 + 130, Y0 - 70))):
    n = 5
    pts = [(xa + (xb - xa) * i / n + (12 if i % 2 else -12) * (1 if ya == yb else 0), ya + (yb - ya) * i / n + (12 if i % 2 else -12) * (0 if ya == yb else 1)) for i in range(n + 1)]
    ice = np.maximum(ice, cmask(stroke(pts, 9)))
img = img * (1 - ice[..., None] * g[..., None]) + np.array((240, 242, 246), np.float32) * ice[..., None] * g[..., None]
for sx in (-1, 1):
    img = img * (1 - cmask(ell(X0 + sx * 38, Y0 - 615, 14, 16))[..., None]) + np.array((240, 242, 246), np.float32) * cmask(ell(X0 + sx * 38, Y0 - 615, 14, 16))[..., None]
grin = cmask(lambda c: (c.set_line_width(9), c.set_line_cap(cairo.LINE_CAP_ROUND), c.move_to(X0 - 44, Y0 - 575), c.curve_to(X0 - 20, Y0 - 545, X0 + 20, Y0 - 545, X0 + 44, Y0 - 575), c.stroke()))
img = img * (1 - grin[..., None]) + np.array((240, 242, 246), np.float32) * grin[..., None]
bow = np.clip(cmask(poly([(X0, Y0 - 485), (X0 - 70, Y0 - 520), (X0 - 70, Y0 - 450)])) + cmask(poly([(X0, Y0 - 485), (X0 + 70, Y0 - 520), (X0 + 70, Y0 - 450)])), 0, 1)
img = tex_layer(img, bow, solid((40, 40, 205)), 16, spec=0.25)
for by in (Y0 - 380, Y0 - 300):
    img = layer(img, cmask(ell(X0, by, 18, 18)), (60, 170, 60), 12, spec=0.4)
m = np.clip(g + bow + b, 0, 1)
lab[(m > 0.5) & (lab == 0)] = 4
IJ["ginger"] = dict(base=[X0, Y0 + 10], top=[X0, Y0 - 705], face=[X0, Y0 - 600])

cv2.imwrite(f"{OUT}/INFL.png", np.clip(img, 0, 255).astype(np.uint8))
cv2.imwrite(f"{OUT}/INFL_parts.png", lab)
json.dump(IJ, open(f"{OUT}/INFL.json", "w"), indent=1)
print("ok")
