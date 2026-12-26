"""Paint OUR thing for In This Town #18, THE FIFTH BALLOON, on a plain backdrop, in parts that lie far apart, so one img2img blend gives pieces that move
on their own (balloon.py). Our own design: a far-too-tall figure twisted out of glossy BLACK party balloons, like a balloon-artist's figure gone wrong: a
torso of five round balloons, arms and legs of long thin twisted balloons with pinched joints, hands of long thin finger-balloons, a big round black head
balloon tied off at the bottom, a black-and-gold striped party hat. The face (silver-marker eyes, a grin) and every "ME" are drawn by the code later.
Also two ordinary party balloons (gold, and a small black one) for the props. Not any known character, no clown.
  python3 paint_balloon.py <dir> -> BAL_paint.png + BAL_parts.png (1 torso, 2 head, 3 seg, 4 hand, 5 foot, 6 gold, 7 black, 8 hat) + BAL.json"""
import json, math, os, sys
import cairocffi as cairo
import cv2
import numpy as np

Wp, Hp = 1088, 1920
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
yy, xx = np.mgrid[0:Hp, 0:Wp].astype(np.float32)
BG = np.array((118, 112, 108), np.float32)   # BGR plain grey studio backdrop
img = np.zeros((Hp, Wp, 3), np.float32) + BG
img *= (1.08 - 0.16 * (yy / Hp))[..., None]
lab = np.zeros((Hp, Wp), np.uint8)
J = {}
Lv = np.array([-0.45, -0.62, 0.64], np.float32)
Lv /= np.linalg.norm(Lv)
Hv = Lv + np.array([0, 0, 1.0], np.float32)
Hv /= np.linalg.norm(Hv)
BLACK = np.array((40, 32, 44), np.float32)    # BGR, a little purple
GOLD = np.array((48, 168, 226), np.float32)
RIM = np.array((150, 120, 100), np.float32)   # cool blue rim on the black latex


def shade_n(nx, ny, nz, a, base, gloss=1.0, rim=0.35, amb=0.30, warm=False):
    """latex balloon shading from a normal map: diffuse + a tight window highlight + a broad sheen + a rim"""
    dif = np.clip(nx * Lv[0] + ny * Lv[1] + nz * Lv[2], 0, 1)
    h = np.clip(nx * Hv[0] + ny * Hv[1] + nz * Hv[2], 0, 1)
    sp = (h ** 70) * 1.15 * gloss + (h ** 9) * 0.22 * gloss
    rm = np.clip(1 - nz, 0, 1) ** 3 * rim
    spc = np.array((220, 235, 255), np.float32) if warm else np.array((255, 248, 245), np.float32)
    c = base * (amb + (1 - amb) * dif)[..., None] + spc * sp[..., None] + RIM * rm[..., None]
    return np.clip(c, 0, 255), a


def ellipsoid(cx, cy, rx, ry, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    u = ((xx - cx) * c + (yy - cy) * s) / rx
    v = (-(xx - cx) * s + (yy - cy) * c) / ry
    d = np.sqrt(u * u + v * v)
    a = np.clip((1 - d) * min(rx, ry) + 0.5, 0, 1)
    nz = np.sqrt(np.clip(1 - d * d, 0, 1))
    nx0, ny0 = u * 0.9, v * 0.9
    nx, ny = nx0 * c - ny0 * s, nx0 * s + ny0 * c
    n = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    return nx / n, ny / n, nz / n, a


def capsule(x0, y0, x1, y1, r0, bulge=0.18):
    """a long twisted-balloon segment from (x0,y0) to (x1,y1), round section, fatter in the middle, rounded ends"""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    t = np.clip(((xx - x0) * ux + (yy - y0) * uy) / L, 0, 1)
    r = r0 * (1 - bulge + bulge * np.clip(np.sin(np.pi * t), 0, 1) ** 0.6)
    px, py = x0 + t * dx, y0 + t * dy
    ox, oy = xx - px, yy - py
    d = np.sqrt(ox * ox + oy * oy) / r
    a = np.clip((1 - d) * r + 0.5, 0, 1)
    nz = np.sqrt(np.clip(1 - d * d, 0, 1))
    nx, ny = ox / r, oy / r
    n = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    return nx / n, ny / n, nz / n, a


def put(img, sh, k, depth_mask=None):
    c, a = sh
    a = a if depth_mask is None else a * depth_mask
    lab[(a > 0.5)] = k
    return img * (1 - a[..., None]) + c * a[..., None]


def knot(img, x, y, w, k, down=True, col=BLACK):
    """the tied-off neck of a balloon: a small pinched cone + a lip"""
    sg = 1 if down else -1
    s = cairo.ImageSurface(cairo.FORMAT_A8, Wp, Hp)
    c = cairo.Context(s)
    c.move_to(x - w * 0.35, y), c.curve_to(x - w * 0.2, y + sg * w * 0.5, x - w * 0.15, y + sg * w * 0.7, x - w * 0.32, y + sg * w * 0.95)
    c.line_to(x + w * 0.32, y + sg * w * 0.95), c.curve_to(x + w * 0.15, y + sg * w * 0.7, x + w * 0.2, y + sg * w * 0.5, x + w * 0.35, y), c.close_path(), c.fill()
    s.flush()
    m = np.frombuffer(s.get_data(), np.uint8).reshape(Hp, s.get_stride())[:, :Wp].astype(np.float32) / 255
    nx, ny, nz, a = ellipsoid(x, y + sg * w * 0.6, w * 0.4, w * 0.55)
    c_, _ = shade_n(nx, ny, nz, a, col * 0.9, 0.6, 0.2)
    lab[(m > 0.5)] = k
    img = img * (1 - m[..., None]) + c_ * m[..., None]
    sh = shade_n(*ellipsoid(x, y + sg * w * 1.0, w * 0.42, w * 0.16), col, 0.7, 0.2)
    return put(img, sh, k)


# ---------------- 1: the torso: two chest balloons, a belly balloon, two hip balloons, pinched where they meet
CX = 270
J_t = dict(sh=[[CX - 150, 560], [CX + 150, 560]], neck=[CX, 488], hips=[[CX - 62, 960], [CX + 62, 960]], hip=[CX, 960], chest=[CX, 640],
           me=[[CX - 78, 610, 0.9], [CX + 78, 610, 0.9], [CX, 790, 0.85], [CX - 58, 918, 0.55], [CX + 58, 918, 0.55]])
for (x, y, rx, ry, rot) in ((CX - 62, 918, 66, 60, 0.2), (CX + 62, 918, 66, 60, -0.2), (CX, 790, 96, 104, 0.0), (CX - 80, 610, 100, 112, 0.25),
                            (CX + 80, 610, 100, 112, -0.25)):
    img = put(img, shade_n(*ellipsoid(x, y, rx, ry, rot), BLACK), 1)
for (x, y) in ((CX, 520), (CX, 700), (CX, 868)):   # pinch knots
    img = put(img, shade_n(*ellipsoid(x, y, 20, 14), BLACK * 0.8, 0.6, 0.2), 1)
J["torso"] = J_t

# ---------------- 2: the head: a big round black balloon tied off at the bottom (its knot is the neck)
HX, HY, HR = 760, 330, 168
img = put(img, shade_n(*ellipsoid(HX, HY, HR, HR * 1.08), BLACK, 1.0, 0.4), 2)
img = knot(img, HX, HY + HR * 1.08 - 6, 46, 2, True)
J["head"] = dict(c=[HX, HY], r=HR, ry=HR * 1.08, knot=[HX, HY + HR * 1.08 + 40], top=[HX, HY - HR * 1.08],
                 eyes=[[HX - 62, HY - 10], [HX + 62, HY - 10]], mouth=[HX, HY + 78], me=[HX, HY - 96])

# ---------------- 3: one long twisted-balloon segment (vertical): arms, legs and the neck are laid out of it
SX0, SY0, SY1, SR = 520, 700, 1180, 34
img = put(img, shade_n(*capsule(SX0, SY0, SX0, SY1, SR), BLACK, 1.0, 0.35), 3)
J["seg"] = dict(x=SX0, y0=SY0 + SR * 0.6, y1=SY1 - SR * 0.6, r=SR)

# ---------------- 4: a balloon hand: a round palm balloon and five long thin finger balloons (pointing down)
PX, PY = 840, 760
fingers = [(-46, 250, -0.32), (-18, 300, -0.10), (12, 310, 0.08), (40, 270, 0.26), (-60, 170, -0.75)]
for dx, ln, ang in fingers:
    x0, y0 = PX + dx * 0.6, PY + 30
    x1, y1 = x0 + math.sin(-ang) * -ln * 0.0 + math.sin(ang) * ln, y0 + math.cos(ang) * ln
    img = put(img, shade_n(*capsule(x0, y0, x1, y1, 15, 0.25), BLACK, 1.0, 0.3), 4)
img = put(img, shade_n(*ellipsoid(PX, PY, 58, 52), BLACK, 1.0, 0.35), 4)
J["hand"] = dict(wrist=[PX, PY - 46], tip=[PX, PY + 330])

# ---------------- 5: a foot: a short fat balloon lying on its side (toe to the right)
FX, FY = 620, 1500
img = put(img, shade_n(*capsule(FX - 70, FY, FX + 110, FY + 6, 44, 0.15), BLACK, 1.0, 0.3), 5)
J["foot"] = dict(ankle=[FX - 40, FY - 40], toe=[FX + 150, FY + 6])

# ---------------- 6: an ordinary gold party balloon, 7: a small black party balloon (both with their knots)
GX, GY, GR = 260, 1380, 118
img = put(img, shade_n(*ellipsoid(GX, GY, GR, GR * 1.15), GOLD, 0.9, 0.12, 0.34, warm=True), 6)
img = knot(img, GX, GY + GR * 1.15 - 5, 34, 6, True, GOLD)
J["gold"] = dict(c=[GX, GY], r=GR, ry=GR * 1.15, knot=[GX, GY + GR * 1.15 + 30])
BX, BY, BR = 900, 1420, 118
img = put(img, shade_n(*ellipsoid(BX, BY, BR, BR * 1.15), BLACK, 1.0, 0.4), 7)
img = knot(img, BX, BY + BR * 1.15 - 5, 34, 7, True)
J["black"] = dict(c=[BX, BY], r=BR, ry=BR * 1.15, knot=[BX, BY + BR * 1.15 + 30])

# ---------------- 8: a black-and-gold striped party hat with a gold pom-pom
TX, TY0, TY1, TW = 560, 1640, 1880, 92
s = cairo.ImageSurface(cairo.FORMAT_A8, Wp, Hp)
c = cairo.Context(s)
c.move_to(TX, TY0), c.line_to(TX + TW, TY1), c.curve_to(TX + TW * 0.5, TY1 + 18, TX - TW * 0.5, TY1 + 18, TX - TW, TY1), c.close_path(), c.fill()
s.flush()
cone = np.frombuffer(s.get_data(), np.uint8).reshape(Hp, s.get_stride())[:, :Wp].astype(np.float32) / 255
u = np.clip((xx - TX) / (TW * np.clip((yy - TY0) / (TY1 - TY0), 0.02, 1)), -1, 1)
nz = np.sqrt(np.clip(1 - u * u, 0, 1))
stripe = ((yy - TY0 + u * 30) % 60) < 30
base = np.where(stripe[..., None], GOLD, BLACK * 1.2)
hc, _ = shade_n(u * 0.95, np.zeros_like(u) - 0.25, nz, cone, 1.0, 0.7, 0.2, 0.38)
hc = np.clip(base * (0.38 + 0.62 * np.clip(u * Lv[0] - 0.25 * Lv[1] + nz * Lv[2], 0, 1))[..., None] + (hc - 0) * 0.35, 0, 255)
lab[cone > 0.5] = 8
img = img * (1 - cone[..., None]) + hc * cone[..., None]
img = put(img, shade_n(*ellipsoid(TX, TY0 - 6, 30, 28), GOLD, 0.5, 0.1, 0.4, warm=True), 8)
J["hat"] = dict(tip=[TX, TY0 - 30], base=[TX, TY1 + 6], w=TW * 2)

cv2.imwrite(f"{OUT}/BAL_paint.png", np.clip(img, 0, 255).astype(np.uint8))
cv2.imwrite(f"{OUT}/BAL_parts.png", lab)
json.dump(J, open(f"{OUT}/BAL.json", "w"), indent=1)
q = np.clip(img, 0, 255).astype(np.uint8)
cv2.imwrite(f"{OUT}/BAL_check.jpg", np.hstack([cv2.resize(q, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA),
                                              cv2.resize(cv2.applyColorMap((lab * 30).astype(np.uint8), cv2.COLORMAP_JET), None, fx=0.5, fy=0.5)]))
print("ok", [int((lab == k).sum()) for k in range(1, 9)])
