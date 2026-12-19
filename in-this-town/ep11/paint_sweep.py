"""Paint OUR too-tall chimney thing, THE SWEEP (In This Town #11), on a plain backdrop, in parts that are far apart, so one img2img blend gives a head with a
stovepipe hat, a coat, two long arms and two long legs that sweep.py moves on their own. Our own design: soot-black long coat with a high collar and brass
buttons, a crooked stovepipe hat with a dull red band, a pale cracked porcelain face smudged with soot, two deep dark eye sockets (the code lights embers in
them), NO mouth (the code draws it), long thin legs in charcoal trousers and buckled boots, long grey fingers. Not any known character.
  python3 paint_sweep.py out.png   -> out.png (1088x1920) + out_parts.png (label map: 1 head, 2 body, 3 legL, 4 legR, 5 armL, 6 armR) + out.json (joints)"""
import json, math, sys
import cairocffi as cairo
import cv2
import numpy as np
from paintlib import cmask, shade, layer, ell, poly, Wp, Hp, BG, rng

img = np.zeros((Hp, Wp, 3), np.float32) + np.array(BG, np.float32)
img += cv2.GaussianBlur(rng.normal(0, 3, (Hp, Wp)).astype(np.float32), (0, 0), 6)[..., None]
lab = np.zeros((Hp, Wp), np.uint8)
SP = {}
SOOT = (40, 38, 42)
COAT = (58, 54, 60)
CHAR = (66, 62, 66)
SKIN = (202, 208, 214)


def soot(img, m, amt=0.5, seed=0, scale=9):
    """sooty smudges inside mask m"""
    r = np.random.default_rng(100 + seed)
    n = cv2.GaussianBlur(r.normal(0, 1, (Hp, Wp)).astype(np.float32), (0, 0), scale)
    n = np.clip((n - 0.2) * 3.5, 0, 1) * m * amt
    return img * (1 - n[..., None]) + np.array(SOOT, np.float32) * n[..., None]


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


# ---------------- HEAD: face (300, 400), hat above ----------------
HX, HY, HR = 300, 400, 118
face = cmask(ell(HX, HY, HR, HR * 1.16))
img = layer(img, face, SKIN, HR * 0.9, tex=0.02, spec=0.20)
img = soot(img, face, 0.55, 1, 11)
# hairline cracks in the porcelain
for k, (a0, L) in enumerate(((0.3, 90), (2.4, 70), (4.2, 60))):
    pts = [(HX + 40 * math.cos(a0), HY - 30 + 40 * math.sin(a0))]
    for j in range(6):
        a0 += rng.uniform(-0.6, 0.6)
        pts.append((pts[-1][0] + L / 6 * math.cos(a0), pts[-1][1] + L / 6 * math.sin(a0)))
    cr = cmask(stroke(pts, 3)) * face
    img = img * (1 - 0.7 * cr[..., None]) + np.array((60, 60, 66), np.float32) * 0.7 * cr[..., None]
# deep eye sockets (embers are lit in code)
EY = HY - 18
for sx in (-1, 1):
    so = cmask(ell(HX + sx * 50, EY, 36, 30))
    so = cv2.GaussianBlur(so, (0, 0), 5) * face
    img = img * (1 - so[..., None]) + np.array((14, 12, 16), np.float32) * so[..., None]
# nose: a small soot smear, no mouth
nose = cmask(ell(HX, HY + 28, 12, 18))
img = layer(img, nose, (170, 176, 184), 10, spec=0.2)
# stovepipe hat, crooked, leaning right
hat = cmask(poly([(HX - 92, HY - 112), (HX - 112, HY - 380), (HX + 64, HY - 396), (HX + 98, HY - 112)]))
img = layer(img, hat, (46, 44, 48), 80, tex=0.06, flat=0.6, spec=0.25)
band = cmask(poly([(HX - 95, HY - 150), (HX - 99, HY - 196), (HX + 92, HY - 198), (HX + 96, HY - 150)])) * hat
img = layer(img, band, (34, 34, 120), 20, tex=0.05, flat=1.0)
brim = cmask(ell(HX, HY - 108, 168, 30))
img = layer(img, brim, (44, 42, 46), 26, spec=0.3)
img = soot(img, np.clip(hat + brim, 0, 1), 0.35, 2, 7)
head_m = np.clip(face + hat + brim, 0, 1)
lab[head_m > 0.5] = 1
SP["head"] = dict(c=[HX, HY], r=HR, eyes=[[HX - 50, EY, 36, 30], [HX + 50, EY, 36, 30]], mouth=[HX, HY + 72, 40, 26], neck=[HX, HY + int(HR * 1.16) - 8],
                  top=[HX, HY - 396])

# ---------------- BODY: coat, x 780, y 90 .. 960 ----------------
BX, BT, BB = 780, 120, 960
coat = cmask(lambda c: (c.move_to(BX - 120, BT + 30), c.curve_to(BX - 150, BT + 60, BX - 150, BT + 200, BX - 140, BT + 420),
                        c.line_to(BX - 190, BB), c.curve_to(BX - 60, BB + 25, BX + 60, BB + 25, BX + 190, BB),
                        c.line_to(BX + 140, BT + 420), c.curve_to(BX + 150, BT + 200, BX + 150, BT + 60, BX + 120, BT + 30), c.close_path(), c.fill()))
img = layer(img, coat, COAT, 120, tex=0.08, flat=0.45, spec=0.12)
for fx in (-110, -40, 50, 120):  # folds
    fl = cmask(stroke([(BX + fx * 0.5, BT + 430), (BX + fx * 0.8, BT + 650), (BX + fx * 1.1, BB - 20)], 12))
    fl = cv2.GaussianBlur(fl, (0, 0), 5) * coat
    img = img * (1 - 0.5 * fl[..., None]) + np.array(SOOT, np.float32) * 0.5 * fl[..., None]
img = soot(img, coat, 0.45, 3, 14)
for by in range(BT + 150, BB - 120, 105):  # brass buttons, two rows
    for sx in (-1, 1):
        b = cmask(ell(BX + sx * 38, by, 13, 13))
        img = layer(img, b, (60, 150, 200), 10, spec=0.6)
collar = cmask(poly([(BX - 128, BT + 40), (BX - 96, BT - 40), (BX, BT + 20), (BX + 96, BT - 40), (BX + 128, BT + 40), (BX, BT + 150)]))
img = layer(img, collar, (50, 48, 54), 40, tex=0.06, flat=0.6)
body_m = np.clip(coat + collar, 0, 1)
lab[(body_m > 0.5) & (lab == 0)] = 2
SP["body"] = dict(neck=[BX, BT + 8], hips=[[BX - 70, BB - 20], [BX + 70, BB - 20]], shoulders=[[BX - 130, BT + 70], [BX + 130, BT + 70]], hem=[BX, BB + 10])

# ---------------- LEGS: x 600 and 930, y 1010 .. 1890 ----------------
legs = {}
for name, LX, li in (("legL", 640, 3), ("legR", 920, 4)):
    LT, LB = 1010, 1820
    tr = cmask(poly([(LX - 40, LT), (LX + 40, LT), (LX + 30, LB - 40), (LX - 30, LB - 40)]))
    img = layer(img, tr, CHAR, 36, tex=0.07, flat=0.3)
    crease = cmask(stroke([(LX + 4, LT + 40), (LX + 2, LB - 60)], 5)) * tr
    img = img * (1 - 0.4 * crease[..., None]) + np.array(SOOT, np.float32) * 0.4 * crease[..., None]
    img = soot(img, tr, 0.35, li, 10)
    sx = -1 if name == "legL" else 1
    boot = np.clip(cmask(poly([(LX - 36, LB - 70), (LX + 36, LB - 70), (LX + 38, LB + 20), (LX - 38, LB + 20)])) + cmask(ell(LX + sx * 34, LB + 14, 78, 30)), 0, 1)
    img = layer(img, boot, (34, 32, 34), 30, spec=0.35, flat=0.3)
    buckle = cmask(lambda c, LX=LX: (c.set_line_width(7), c.rectangle(LX - 20, LB - 52, 40, 26), c.stroke()))
    img = img * (1 - buckle[..., None]) + np.array((70, 160, 205), np.float32) * buckle[..., None]
    m = np.clip(tr + boot, 0, 1)
    lab[(m > 0.5) & (lab == 0)] = li
    legs[name] = dict(hip=[LX, LT + 6], foot=[LX, LB + 38])
SP.update(legs)

# ---------------- ARMS: x 110 and 470, y 640 .. 1880 (sleeve + long grey fingers) ----------------
for name, AX, li, sx in (("armL", 120, 5, -1), ("armR", 470, 6, 1)):
    AT, AE = 640, 1450
    sl = cmask(poly([(AX - 44, AT), (AX + 44, AT), (AX + 36, AE), (AX - 36, AE)]))
    img = layer(img, sl, COAT, 40, tex=0.08, flat=0.35)
    img = soot(img, sl, 0.45, li, 10)
    cuff = cmask(poly([(AX - 40, AE - 50), (AX + 40, AE - 50), (AX + 38, AE + 4), (AX - 38, AE + 4)]))
    img = layer(img, cuff, (50, 48, 54), 22, flat=0.8)
    palm = cmask(ell(AX, AE + 50, 36, 52))
    img = layer(img, palm, (176, 180, 186), 32, spec=0.15)
    fing = np.zeros((Hp, Wp), np.float32)
    for k, (dx, L, w) in enumerate(((-28, 200, 19), (-10, 245, 20), (9, 255, 20), (27, 215, 18))):
        x0, y0 = AX + dx, AE + 82
        ang = dx / 28 * 0.10
        pts = [(x0, y0), (x0 + math.sin(ang) * L * 0.45, y0 + L * 0.45), (x0 + math.sin(ang) * L * 0.9 + sx * 10, y0 + L * 0.8), (x0 + math.sin(ang) * L + sx * 22, y0 + L)]
        fing = np.maximum(fing, cmask(stroke(pts, w)))
    th = [(AX - sx * 30, AE + 60), (AX - sx * 52, AE + 120), (AX - sx * 58, AE + 180)]
    fing = np.maximum(fing, cmask(stroke(th, 20)))
    img = layer(img, fing, (170, 174, 182), 10, spec=0.25)
    for k in range(4):
        kn = cmask(lambda c, k=k: [(c.set_line_width(3), c.move_to(AX - 40 + k * 2, AE + 150 + j * 70), c.line_to(AX + 40, AE + 150 + j * 70), c.stroke()) for j in range(2)]) * fing
        img = img * (1 - 0.35 * kn[..., None]) + np.array((90, 92, 98), np.float32) * 0.35 * kn[..., None]
    for k in range(5):  # dark knuckle joints
        pass
    img = soot(img, np.clip(palm + fing, 0, 1), 0.35, li + 10, 6)
    m = np.clip(sl + cuff + palm + fing, 0, 1)
    lab[(m > 0.5) & (lab == 0)] = li
    SP[name] = dict(shoulder=[AX, AT + 20], hand=[AX, AE + 50], tip=[AX, AE + 80 + 300])

out = sys.argv[1]
cv2.imwrite(out, np.clip(img, 0, 255).astype(np.uint8))
cv2.imwrite(out.replace(".png", "_parts.png"), lab)
json.dump(SP, open(out.replace(".png", ".json"), "w"), indent=1)
print("ok", out)
