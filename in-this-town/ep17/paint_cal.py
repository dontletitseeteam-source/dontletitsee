"""Paint OUR thing for In This Town #17, THE THIRTY-SECOND, on a plain backdrop, in parts that are far apart, so one img2img blend gives pieces that
move on their own (cal.py). Our own design: a far-too-tall, thin figure in a long coat of torn-off calendar pages (yellowed and grey, red header strips,
a faint grid on each, dark gaps between them); no head: on a rolled-paper neck sits a tear-off desk calendar pad (a thick block of pages with a dark red
card back and two silver binder rings on top); the front page (numbers, the eyes in the binder holes, the mouth) is drawn live by the code. Arms and legs
of rolled paper, long paper fingers, crumpled-paper feet. Not any known character.
  python3 paint_cal.py <dir> -> CAL_paint.png + CAL_parts.png (1 body, 2 pad, 3 tube, 4 hand, 5 foot) + CAL.json"""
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
LINING = np.array((40, 38, 42), np.float32)
PAPER = np.array((196, 222, 232), np.float32)     # BGR warm cream
REDC = np.array((48, 48, 178), np.float32)
CARD = np.array((40, 36, 120), np.float32)        # dark red card back
SILV = np.array((206, 204, 200), np.float32)
rng = np.random.default_rng(17)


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


# ---------------- 1: the body: a long coat of calendar pages, a rolled-paper neck
CX, SHY, HEM = 330, 560, 1520                     # centre line, shoulder line, hem
NECK = (CX, 410)


def coat_half(y):
    u = (y - SHY) / (HEM - SHY)
    return 150 + 70 * u + 40 * math.sin(u * math.pi) * 0.3


outline = [(CX - 60, SHY - 70), (CX + 60, SHY - 70), (CX + 150, SHY - 10)]
for y in range(SHY, HEM + 1, 40):
    outline.append((CX + coat_half(y), y))
outline += [(CX + 120, HEM + 40), (CX + 40, HEM + 10), (CX - 40, HEM + 30), (CX - 120, HEM + 20)]
for y in range(HEM, SHY - 1, -40):
    outline.append((CX - coat_half(y), y))
outline.append((CX - 150, SHY - 10))
coat = cmask(poly(outline))
img = fill(img, coat, LINING, 90, spec=0.04, amb=0.40, tex=0.06, seed=1)
lam_coat, _ = shade(coat, 160, spec=0.0, amb=0.55)
pages_layer = np.zeros((Hp, Wp, 4), np.float32)
PAGES = []


def page_path(c, x, y, w, h, rot, seed):
    r = np.random.default_rng(seed)
    c.save(), c.translate(x, y), c.rotate(rot)
    # a torn bottom edge, a straight top edge (torn off at the perforation: small teeth)
    c.move_to(-w / 2, -h / 2)
    for i in range(9):
        c.line_to(-w / 2 + w * (i + 0.5) / 9, -h / 2 + (3 if i % 2 else 0))
    c.line_to(w / 2, -h / 2)
    c.line_to(w / 2 + r.uniform(-3, 3), h / 2 - r.uniform(0, 10))
    n = 7
    for i in range(n):
        c.line_to(w / 2 - w * (i + 1) / n, h / 2 + r.uniform(-9, 9))
    c.close_path()
    c.restore()


def draw_pages(c):
    rows = []
    y = HEM - 60
    while y > SHY - 20:
        rows.append(y)
        y -= 92
    k = 0
    for ry_ in rows:                      # bottom rows first, upper rows overlap them like feathers
        half = coat_half(max(SHY, ry_))
        n = max(3, int(2 * half / 92))
        for i in range(n + 1):
            x = CX - half + 20 + (2 * half - 40) * i / n + rng.uniform(-10, 10)
            w, h = rng.uniform(96, 122), rng.uniform(118, 140)
            rot = rng.uniform(-0.22, 0.22)
            yv = ry_ + rng.uniform(-8, 8)
            tone = rng.uniform(0.55, 0.92)
            grey = rng.uniform(0, 1) < 0.35
            col = (np.array((0.80, 0.82, 0.84)) if grey else np.array((0.78, 0.87, 0.92))) * tone  # BGR
            # shadow
            page_path(c, x + 6, yv + 9, w, h, rot, 100 + k)
            c.set_source_rgba(0, 0, 0, 0.45), c.fill()
            page_path(c, x, yv, w, h, rot, 100 + k)
            g = cairo.LinearGradient(x - w / 2, yv - h / 2, x + w / 2, yv + h / 2)
            g.add_color_stop_rgba(0, col[2] * 1.05, col[1] * 1.05, col[0] * 1.05, 1)
            g.add_color_stop_rgba(1, col[2] * 0.82, col[1] * 0.82, col[0] * 0.82, 1)
            c.set_source(g), c.fill()
            # red header strip + faint grid
            c.save(), c.translate(x, yv), c.rotate(rot)
            c.rectangle(-w / 2 + 2, -h / 2 + 4, w - 4, 20), c.set_source_rgba(0.72 * tone, 0.16, 0.14, 0.95), c.fill()
            c.set_source_rgba(0.35, 0.33, 0.30, 0.35), c.set_line_width(1.5)
            for gx in range(1, 4):
                c.move_to(-w / 2 + w * gx / 4, -h / 2 + 30), c.line_to(-w / 2 + w * gx / 4, h / 2 - 10), c.stroke()
            for gy in range(1, 4):
                yy_ = -h / 2 + 30 + (h - 40) * gy / 4
                c.move_to(-w / 2 + 4, yy_), c.line_to(w / 2 - 4, yy_), c.stroke()
            c.restore()
            PAGES.append([round(x, 1), round(yv, 1), round(w, 1), round(h, 1), round(rot, 3), round(float(tone), 2)])
            k += 1


pa = cairo_rgba(lambda c: (c.rectangle(0, 0, Wp, Hp), c.clip(), draw_pages(c)))
cm = cv2.GaussianBlur(coat, (0, 0), 1.0)[..., None]
pa = pa * cm
img = img * (1 - pa[..., 3:] / 255) + pa[..., :3] * (0.42 + 0.55 * lam_coat[..., None])
# the neck: a rolled-paper tube with a spiral seam
neck = cmask(poly([(CX - 30, NECK[1]), (CX + 30, NECK[1]), (CX + 38, SHY - 50), (CX - 38, SHY - 50)]))
img = fill(img, neck, PAPER * 0.92, 30, spec=0.12, amb=0.5, tex=0.04, seed=2)


def seam(c):
    c.set_source_rgba(0.35, 0.30, 0.25, 0.55), c.set_line_width(3)
    for k in range(5):
        y0 = NECK[1] + 25 * k
        c.move_to(CX - 32, y0 + 14), c.curve_to(CX - 10, y0 + 4, CX + 10, y0 - 4, CX + 34, y0 - 10), c.stroke()


img = over(img, cairo_rgba(seam))
# a collar of curled pages round the neck
for sg in (-1, 1):
    col_ = cmask(poly([(CX + sg * 30, SHY - 60), (CX + sg * 120, SHY - 40), (CX + sg * 150, SHY + 10), (CX + sg * 40, SHY - 10)]))
    img = fill(img, col_, PAPER * 0.85, 24, spec=0.1, amb=0.5)
bodym = np.clip(coat + neck, 0, 1)
for sg in (-1, 1):
    bodym = np.maximum(bodym, cmask(poly([(CX + sg * 30, SHY - 60), (CX + sg * 120, SHY - 40), (CX + sg * 150, SHY + 10), (CX + sg * 40, SHY - 10)])))
lab[bodym > 0.5] = 1
J["body"] = dict(neck=[CX, NECK[1] + 6], hip=[CX, HEM - 40], hips=[[CX - 70, HEM - 40], [CX + 70, HEM - 40]],
                 shoulders=[[CX - 150, SHY + 20], [CX + 150, SHY + 20]], chest=[CX, SHY + 200], top=[CX, NECK[1]], pages=PAGES)

# ---------------- 2: the head: a tear-off desk calendar pad with binder rings
PX0, PY0, PW, PH = 700, 330, 270, 320            # the front face
DEP = 46                                          # the block's thickness seen on the right and the bottom
front = cmask(poly([(PX0, PY0), (PX0 + PW, PY0), (PX0 + PW, PY0 + PH), (PX0, PY0 + PH)]))
side = cmask(poly([(PX0 + PW, PY0), (PX0 + PW + DEP, PY0 + DEP * 0.6), (PX0 + PW + DEP, PY0 + PH + DEP * 0.6), (PX0 + PW, PY0 + PH)]))
bot = cmask(poly([(PX0, PY0 + PH), (PX0 + PW, PY0 + PH), (PX0 + PW + DEP, PY0 + PH + DEP * 0.6), (PX0 + DEP, PY0 + PH + DEP * 0.6)]))
back = cmask(poly([(PX0 + 8, PY0 - 6), (PX0 + PW + DEP, PY0 + DEP * 0.6 - 10), (PX0 + PW + DEP + 6, PY0 + PH + DEP * 0.6 + 8),
                   (PX0 + DEP, PY0 + PH + DEP * 0.6 + 10)]))
img = fill(img, back, CARD, 20, spec=0.15, amb=0.45)
img = fill(img, side, PAPER * 0.80, 18, spec=0.05, amb=0.55, flat=1.0)
img = fill(img, bot, PAPER * 0.70, 18, spec=0.05, amb=0.55, flat=1.0)
img = fill(img, front, PAPER, 60, spec=0.06, amb=0.70, flat=1.5, tex=0.03, seed=3)


def edges(c):
    c.set_line_width(1.2)
    for k in range(1, 16):     # page edges on the side and the bottom
        u = k / 16
        c.set_source_rgba(0.45, 0.40, 0.34, 0.55)
        c.move_to(PX0 + PW + DEP * u, PY0 + DEP * 0.6 * u), c.line_to(PX0 + PW + DEP * u, PY0 + PH + DEP * 0.6 * u), c.stroke()
        c.move_to(PX0 + DEP * u, PY0 + PH + DEP * 0.6 * u), c.line_to(PX0 + PW + DEP * u, PY0 + PH + DEP * 0.6 * u), c.stroke()
    c.rectangle(PX0, PY0 + 4, PW, 54), c.set_source_rgba(0.74, 0.14, 0.12, 0.95), c.fill()   # red header (redrawn live)


img = over(img, cairo_rgba(edges))
RINGS = [(PX0 + 70, PY0), (PX0 + PW - 70, PY0)]
ringm = np.zeros((Hp, Wp), np.float32)
for rx_, ry_ in RINGS:
    m = np.clip(cmask(ell(rx_, ry_ - 8, 30, 34)) - cmask(ell(rx_, ry_ - 8, 20, 24)), 0, 1)
    m = m * (yy < ry_ + 6)
    ringm = np.maximum(ringm, m)
lamr, spr = shade(ringm, 8, spec=0.8, amb=0.5)
img = img * (1 - ringm[..., None]) + np.clip(SILV * lamr[..., None] + 255 * spr[..., None] * 1.3, 0, 255) * ringm[..., None]
padm = np.clip(front + side + bot + back + ringm, 0, 1)
lab[(padm > 0.5) & (lab == 0)] = 2
J["pad"] = dict(face=[[PX0, PY0], [PX0 + PW, PY0], [PX0 + PW, PY0 + PH], [PX0, PY0 + PH]], neck=[PX0 + PW / 2 + DEP / 2, PY0 + PH + DEP * 0.6 + 4],
                rings=[list(r) for r in RINGS])

# ---------------- 3: a rolled-paper tube (laid along a curve by the code for arms and legs)
TX, T0, T1, TW = 610, 760, 1880, 30
tm = cmask(poly([(TX - TW, T0), (TX + TW, T0), (TX + TW, T1), (TX - TW, T1)]))
lam, sp = shade(tm, TW, spec=0.14, amb=0.42, flat=0.0)
spiral = 0.92 + 0.08 * np.sin((yy - (xx - TX) * 1.4) / 9.0)
seamline = (np.abs(((yy - (xx - TX) * 1.4) % 64) - 32) < 1.6).astype(np.float32) * 0.35
c_ = PAPER * 0.92 * ((spiral - seamline) * lam)[..., None] + 255 * sp[..., None]
img = img * (1 - tm[..., None]) + np.clip(c_, 0, 255) * tm[..., None]
lab[(tm > 0.5) & (lab == 0)] = 3
J["tube"] = dict(x=TX, y0=T0 + 8, y1=T1 - 8, w=TW)

# ---------------- 4: a paper hand: a torn cuff and long thin fingers of rolled paper (pointing down the sheet)
HX0, HY0 = 960, 760
cuff = cmask(poly([(HX0 - 44, HY0 - 60), (HX0 + 44, HY0 - 60), (HX0 + 52, HY0 + 6), (HX0 + 20, HY0 + 14), (HX0 - 10, HY0 + 2), (HX0 - 52, HY0 + 10)]))
img = fill(img, cuff, PAPER * 0.9, 18, spec=0.08, amb=0.55, tex=0.05, seed=6)
palm = cmask(poly([(HX0 - 46, HY0), (HX0 + 46, HY0), (HX0 + 52, HY0 + 110), (HX0 - 52, HY0 + 110)]))
img = fill(img, palm, PAPER * 0.95, 30, spec=0.08, amb=0.55, tex=0.04, seed=7)
allm = np.clip(cuff + palm, 0, 1)


def finger(img, pts, w0, w1):
    P = np.array(pts, np.float32)
    n = 30
    u = np.linspace(0, len(P) - 1, n)
    X, Y = np.interp(u, range(len(P)), P[:, 0]), np.interp(u, range(len(P)), P[:, 1])

    def f(c):
        for i in range(n - 1):
            r = w0 + (w1 - w0) * i / n
            c.move_to(X[i] - r, Y[i]), c.line_to(X[i] + r, Y[i]), c.line_to(X[i + 1] + r, Y[i + 1] + 2), c.line_to(X[i + 1] - r, Y[i + 1] + 2), c.close_path(), c.fill()
        c.move_to(X[-1] - w1, Y[-1]), c.line_to(X[-1], Y[-1] + w1 * 3.2), c.line_to(X[-1] + w1, Y[-1]), c.close_path(), c.fill()   # a pointed paper tip
    m = np.clip(cmask(f), 0, 1)
    return fill(img, m, PAPER * 0.93, w0 * 1.2, spec=0.10, amb=0.55), m


for i, (dx, ln, spr_) in enumerate(((-36, 330, -30), (-12, 400, -10), (12, 390, 10), (36, 320, 28))):
    img, m = finger(img, [(HX0 + dx, HY0 + 96), (HX0 + dx + spr_ * 0.5, HY0 + 96 + ln * 0.5), (HX0 + dx + spr_, HY0 + 96 + ln)], 12, 8)
    allm = np.maximum(allm, m)
img, m = finger(img, [(HX0 - 50, HY0 + 50), (HX0 - 100, HY0 + 120), (HX0 - 120, HY0 + 220)], 11, 8)
allm = np.maximum(allm, m)


def creases(c):
    c.set_source_rgba(0.40, 0.36, 0.30, 0.5), c.set_line_width(2)
    for dx in (-36, -12, 12, 36):
        for k in range(3):
            y0 = HY0 + 140 + k * 90
            c.move_to(HX0 + dx - 9, y0), c.line_to(HX0 + dx + 9, y0 + 4), c.stroke()


img = over(img, cairo_rgba(creases))
lab[(allm > 0.5) & (lab == 0)] = 4
J["hand"] = dict(wrist=[HX0, HY0 - 30], tip=[HX0, HY0 + 500])

# ---------------- 5: a crumpled-paper foot (side view, toe to the right)
SX, SY = 820, 1700
foot = cmask(lambda c: (c.move_to(SX - 60, SY - 70), c.line_to(SX + 10, SY - 60), c.curve_to(SX + 80, SY - 46, SX + 170, SY - 26, SX + 200, SY - 4),
                        c.line_to(SX + 150, SY + 4), c.line_to(SX - 70, SY), c.close_path(), c.fill()))
img = fill(img, foot, PAPER * 0.82, 26, spec=0.10, amb=0.45, tex=0.08, seed=9)


def crumple(c):
    c.set_source_rgba(0.35, 0.30, 0.25, 0.55), c.set_line_width(2.5)
    for k in range(7):
        x0 = SX - 40 + k * 30
        c.move_to(x0, SY - 55 + k * 4), c.line_to(x0 + 18, SY - 20), c.line_to(x0 + 6, SY - 2), c.stroke()


img = over(img, cairo_rgba(crumple))
lab[(foot > 0.5) & (lab == 0)] = 5
J["foot"] = dict(ankle=[SX - 20, SY - 64], toe=[SX + 200, SY])

cv2.imwrite(f"{OUT}/CAL_paint.png", np.clip(img, 0, 255).astype(np.uint8))
cv2.imwrite(f"{OUT}/CAL_parts.png", lab)
json.dump(J, open(f"{OUT}/CAL.json", "w"), indent=1)
q = np.clip(img, 0, 255).astype(np.uint8)
cv2.imwrite(f"{OUT}/CAL_check.jpg", np.hstack([cv2.resize(q, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA),
                                              cv2.resize(cv2.applyColorMap(lab * 50, cv2.COLORMAP_JET), None, fx=0.5, fy=0.5)]))
print("ok", [int((lab == k).sum()) for k in range(1, 6)], len(PAGES), "pages")
