"""Paint OUR tall caroler (In This Town #10) on a plain backdrop, in parts that are far apart, so one img2img blend gives a head, scarf rings for a neck of any
length, and a body with a songbook. Our own design: a pale round porcelain face with rosy cheeks and its eyes shut (singing), a red knitted hat with a white
fur rim and pom-pom, a red-and-cream striped scarf, a long bottle-green coat with a cream fur collar and gold buttons, black gloves, a red songbook.
No mouth is painted: the code draws it, so it can sing, stop, and open wider.
  python3 paint_tall.py out.png      -> out.png (1088x1920) + out_parts.png (R = head, G = ring, B = body) + out.json (spots)"""
import json, math, sys
import cairocffi as cairo
import cv2
import numpy as np

Wp, Hp = 1088, 1920
BG = (88, 74, 62)  # BGR dark slate blue
rng = np.random.default_rng(7)
L = np.array([-0.45, -0.62, 0.64])
L /= np.linalg.norm(L)


def cmask(fn):
    s = cairo.ImageSurface(cairo.FORMAT_A8, Wp, Hp)
    c = cairo.Context(s)
    c.set_source_rgba(0, 0, 0, 1)
    fn(c)
    s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(Hp, s.get_stride())[:, :Wp].astype(np.float32) / 255
    return a


def shade(m, R, k=1.0, amb=0.36, spec=0.18, flat=0.0):
    """puffy round shading from the distance to the edge of a mask"""
    dt = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    h = np.sqrt(np.clip(dt / R, 0, 1))
    h = cv2.GaussianBlur(h, (0, 0), max(1.0, R * 0.08))
    gy, gx = np.gradient(h * R * k)
    n = np.dstack([-gx, -gy, np.ones_like(gx) * (1 + flat)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    lam = np.clip(n @ L, 0, 1)
    hv = (L + np.array([0, 0, 1.0]))
    hv /= np.linalg.norm(hv)
    sp = np.clip(n @ hv, 0, 1) ** 24 * spec
    return amb + (1 - amb) * lam, sp


def layer(img, m, col, R, tex=0.0, **k):
    lam, sp = shade(m, R, **k)
    c = np.array(col, np.float32)[None, None, :] * lam[..., None] + 255 * sp[..., None]
    if tex:
        n = cv2.GaussianBlur(rng.normal(0, 1, (Hp, Wp)).astype(np.float32), (0, 0), 1.1)
        c = c * (1 + tex * n[..., None])
    a = np.clip(m, 0, 1)[..., None]
    return img * (1 - a) + np.clip(c, 0, 255) * a


def ell(cx, cy, rx, ry):
    def f(c):
        c.save(); c.translate(cx, cy); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    return f


def poly(pts, curve=False):
    def f(c):
        c.move_to(*pts[0])
        if curve:
            for i in range(1, len(pts) - 2, 3):
                c.curve_to(*pts[i], *pts[i + 1], *pts[i + 2])
        else:
            for p in pts[1:]:
                c.line_to(*p)
        c.close_path(); c.fill()
    return f


img = np.zeros((Hp, Wp, 3), np.float32) + np.array(BG, np.float32)
img += cv2.GaussianBlur(rng.normal(0, 3, (Hp, Wp)).astype(np.float32), (0, 0), 6)[..., None]
parts = np.zeros((Hp, Wp, 3), np.float32)
SP = {}

# ---------------- HEAD (centre 544, 360) ----------------
HX, HY, HR = 544, 380, 150
face = cmask(ell(HX, HY, HR, HR * 1.08))
SKIN = (196, 205, 226)
img = layer(img, face, SKIN, HR * 0.9, tex=0.015, spec=0.22)
# rosy cheeks
for sx in (-1, 1):
    g = np.exp(-(((np.arange(Wp)[None, :] - (HX + sx * 78)) / 46.0) ** 2 + ((np.arange(Hp)[:, None] - (HY + 42)) / 30.0) ** 2))
    img = img * (1 - 0.42 * g[..., None] * face[..., None]) + np.array((120, 118, 214), np.float32) * 0.42 * g[..., None] * face[..., None]
# nose: a small round bump
nose = cmask(ell(HX, HY + 14, 18, 15))
img = layer(img, nose, (178, 186, 222), 14, spec=0.3)
# hat: red knitted dome + white fur rim + pom-pom
hat = cmask(poly([(HX - 158, HY - 58), (HX - 160, HY - 190), (HX - 60, HY - 250), (HX + 60, HY - 250), (HX + 160, HY - 190), (HX + 158, HY - 58)])) * 0
hat = cmask(lambda c: (c.move_to(HX - 160, HY - 60), c.curve_to(HX - 175, HY - 190, HX - 90, HY - 262, HX, HY - 262),
                       c.curve_to(HX + 90, HY - 262, HX + 175, HY - 190, HX + 160, HY - 60), c.close_path(), c.fill()))
img = layer(img, hat, (40, 36, 178), 110, tex=0.10)
# knit ribs on the hat
for i in range(-6, 7):
    x0 = HX + i * 24
    rib = cmask(lambda c, x0=x0: (c.set_line_width(5), c.move_to(x0, HY - 70), c.curve_to(x0 + i * 2, HY - 150, x0 + i * 6, HY - 210, HX + i * 9, HY - 255), c.stroke()))
    img = img * (1 - 0.25 * (rib * hat)[..., None]) + np.array((20, 18, 110), np.float32) * 0.25 * (rib * hat)[..., None]
rim = cmask(lambda c: (c.set_line_width(46), c.set_line_cap(cairo.LINE_CAP_ROUND), c.move_to(HX - 168, HY - 58), c.curve_to(HX - 60, HY - 88, HX + 60, HY - 88, HX + 168, HY - 58), c.stroke()))
img = layer(img, rim, (226, 236, 242), 22, tex=0.16)
pom = cmask(ell(HX + 6, HY - 282, 50, 46))
img = layer(img, pom, (230, 238, 244), 46, tex=0.20)
# shut eyes, singing: two dark arcs with lashes
for sx in (-1, 1):
    ex = HX + sx * 58
    eye = cmask(lambda c, ex=ex: (c.set_line_width(8), c.set_line_cap(cairo.LINE_CAP_ROUND), c.arc(ex, HY - 18, 34, math.pi * 0.15, math.pi * 0.85), c.stroke()))
    img = img * (1 - eye[..., None]) + np.array((40, 34, 44), np.float32) * eye[..., None]
    brow = cmask(lambda c, ex=ex: (c.set_line_width(7), c.set_line_cap(cairo.LINE_CAP_ROUND), c.arc(ex, HY - 26, 52, math.pi * 1.25, math.pi * 1.75), c.stroke()))
    img = img * (1 - 0.7 * brow[..., None]) + np.array((60, 70, 100), np.float32) * 0.7 * brow[..., None]
head_m = np.clip(face + hat + rim + pom, 0, 1)
parts[..., 2] = head_m
SP["head"] = dict(c=[HX, HY], r=HR, eyes=[[HX - 58, HY - 4, 34, 24], [HX + 58, HY - 4, 34, 24]], mouth=[HX, HY + 92, 44, 30], neck=[HX, HY + HR * 1.08 - 10], top=[HX, HY - 330])

# ---------------- SCARF RINGS (the neck), at y 640..800 ----------------
RY = [690, 760]
ring_m = np.zeros((Hp, Wp), np.float32)
for j, ry in enumerate(RY):
    r = cmask(ell(HX, ry, 96, 40))
    stripes = cmask(lambda c, ry=ry: [(c.rectangle(HX - 110 + q * 38, ry - 50, 16, 100), c.fill()) for q in range(7)])
    col = np.where((stripes * r)[..., None] > 0.5, np.array((200, 222, 236), np.float32), np.array((40, 40, 186), np.float32))
    lam, sp = shade(r, 38, tex=0) if False else shade(r, 38)
    c = col * lam[..., None] + 255 * sp[..., None]
    c = c * (1 + 0.10 * cv2.GaussianBlur(rng.normal(0, 1, (Hp, Wp)).astype(np.float32), (0, 0), 1.0)[..., None])
    img = img * (1 - r[..., None]) + np.clip(c, 0, 255) * r[..., None]
    ring_m = np.maximum(ring_m, r)
parts[..., 1] = ring_m
SP["ring"] = dict(c=[HX, RY[0]], rx=96, ry=40, box=[HX - 110, RY[0] - 52, HX + 110, RY[0] + 52])

# ---------------- BODY (top 880 .. 1900) ----------------
BT, BB = 900, 1880
coat = cmask(lambda c: (c.move_to(HX - 150, BT), c.curve_to(HX - 205, BT + 40, HX - 210, BT + 300, HX - 215, BT + 600),
                        c.line_to(HX - 250, BB - 60), c.curve_to(HX - 120, BB - 30, HX + 120, BB - 30, HX + 250, BB - 60),
                        c.line_to(HX + 215, BT + 600), c.curve_to(HX + 210, BT + 300, HX + 205, BT + 40, HX + 150, BT), c.close_path(), c.fill()))
GREEN = (58, 92, 40)
img = layer(img, coat, GREEN, 150, tex=0.07, flat=0.4)
# coat fold lines
for fx in (-120, -40, 60, 140):
    fl = cmask(lambda c, fx=fx: (c.set_line_width(10), c.move_to(HX + fx * 0.6, BT + 520), c.curve_to(HX + fx * 0.8, BT + 700, HX + fx * 1.05, BT + 850, HX + fx * 1.2, BB - 50), c.stroke()))
    fl = cv2.GaussianBlur(fl, (0, 0), 4) * coat
    img = img * (1 - 0.45 * fl[..., None]) + np.array((22, 40, 16), np.float32) * 0.45 * fl[..., None]
# buttons
for by in range(BT + 160, BB - 200, 120):
    for sx in (-1, 1):
        b = cmask(ell(HX + sx * 46, by, 15, 15))
        img = layer(img, b, (60, 170, 220), 12, spec=0.6)
# hem fur
hem = cmask(lambda c: (c.set_line_width(40), c.move_to(HX - 250, BB - 62), c.curve_to(HX - 120, BB - 32, HX + 120, BB - 32, HX + 250, BB - 62), c.stroke()))
img = layer(img, hem, (214, 226, 234), 20, tex=0.18)
# boots
for sx in (-1, 1):
    bt = cmask(ell(HX + sx * 70, BB - 18, 62, 26))
    img = layer(img, bt, (34, 30, 30), 24, spec=0.25)
# sleeves come down from the shoulders and bend to the chest
for sx in (-1, 1):
    sl = cmask(lambda c, sx=sx: (c.set_line_width(92), c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_line_join(cairo.LINE_JOIN_ROUND),
                                 c.move_to(HX + sx * 168, BT + 60), c.curve_to(HX + sx * 215, BT + 260, HX + sx * 210, BT + 430, HX + sx * 150, BT + 470),
                                 c.line_to(HX + sx * 70, BT + 380), c.stroke()))
    img = layer(img, sl, (50, 84, 34), 46, tex=0.07)
    cuff = cmask(ell(HX + sx * 82, BT + 392, 52, 44))
    img = layer(img, cuff, (214, 226, 234), 38, tex=0.18)
# songbook: open, red covers, cream pages, held at the chest
book = cmask(poly([(HX - 150, BT + 250), (HX, BT + 280), (HX + 150, BT + 250), (HX + 140, BT + 420), (HX, BT + 445), (HX - 140, BT + 420)]))
img = layer(img, book, (40, 40, 170), 60, flat=1.5)
pages = cmask(poly([(HX - 132, BT + 258), (HX, BT + 286), (HX + 132, BT + 258), (HX + 124, BT + 408), (HX, BT + 432), (HX - 124, BT + 408)]))
img = layer(img, pages, (206, 230, 240), 50, flat=2.0)
for q in range(9):  # lines of notes on the pages
    for sx in (-1, 1):
        ln = cmask(lambda c, q=q, sx=sx: (c.set_line_width(4), c.move_to(HX + sx * 20, BT + 300 + q * 13 + (0 if sx > 0 else 0)), c.line_to(HX + sx * 112, BT + 290 + q * 13), c.stroke()))
        img = img * (1 - 0.55 * ln[..., None]) + np.array((70, 70, 80), np.float32) * 0.55 * ln[..., None]
# gloves holding the book
for sx in (-1, 1):
    gl = cmask(ell(HX + sx * 112, BT + 360, 40, 52))
    img = layer(img, gl, (36, 34, 36), 36, spec=0.35)
# fur collar (on top of everything at the shoulders)
collar = cmask(lambda c: (c.move_to(HX - 175, BT + 10), c.curve_to(HX - 120, BT - 40, HX + 120, BT - 40, HX + 175, BT + 10),
                          c.curve_to(HX + 150, BT + 120, HX + 60, BT + 170, HX, BT + 180), c.curve_to(HX - 60, BT + 170, HX - 150, BT + 120, HX - 175, BT + 10), c.close_path(), c.fill()))
img = layer(img, collar, (206, 220, 230), 60, tex=0.22)
# the scarf ends hang over the collar
for sx, ln in ((-1, 215), (1, 185)):
    se = cmask(poly([(HX + sx * 30, BT - 20), (HX + sx * 90, BT - 10), (HX + sx * 96, BT + ln), (HX + sx * 40, BT + ln + 6)]))
    st = cmask(lambda c, sx=sx: [(c.rectangle(HX - 120, BT + q * 46, 240, 20), c.fill()) for q in range(8)])
    col = np.where((st * se)[..., None] > 0.5, np.array((200, 222, 236), np.float32), np.array((40, 40, 186), np.float32))
    lam, sp = shade(se, 28)
    img = img * (1 - se[..., None]) + np.clip(col * lam[..., None] + 255 * sp[..., None], 0, 255) * se[..., None]
    coat = np.maximum(coat, se)
body_m = np.clip(coat + collar + hem, 0, 1)
for k in range(2):
    body_m = np.maximum(body_m, cmask(ell(HX + (k * 2 - 1) * 70, BB - 18, 62, 26)))
parts[..., 0] = body_m
SP["body"] = dict(neck=[HX, BT - 6], feet=[HX, BB + 6], book=[HX, BT + 350], shoulders=[[HX - 170, BT + 40], [HX + 170, BT + 40]])

out = sys.argv[1]
cv2.imwrite(out, np.clip(img, 0, 255).astype(np.uint8))
cv2.imwrite(out.replace(".png", "_parts.png"), (np.clip(parts, 0, 1) * 255).astype(np.uint8))
json.dump(SP, open(out.replace(".png", ".json"), "w"), indent=1)
print("ok", out)
