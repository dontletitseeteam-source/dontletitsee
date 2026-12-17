"""Dad's picture: the model printed a second face on his hoodie and gave him a ball of wool. The face goes (plain cloth), the wool becomes a pair of striped socks.
python3 fix_dad.py <t2i dir> -> <t2i dir>/D_socks_fixed.png, img/D_socks.jpg"""
import math, os, sys
import cairocffi as cairo
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(sys.argv[1] + "/D_socks.png")
h, w = im.shape[:2]
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
rg = np.random.default_rng(2)
# 1) plain green cloth over the printed face
m = np.zeros((h, w), np.uint8)
cv2.ellipse(m, (415, 622), (118, 134), 0, 0, 360, 255, -1)
s = 8
small = cv2.resize(im, (w // s, h // s), interpolation=cv2.INTER_AREA)
ms = cv2.dilate(cv2.resize(m, (w // s, h // s)), np.ones((3, 3), np.uint8))
f = cv2.resize(cv2.inpaint(small, (ms > 10).astype(np.uint8), 12, cv2.INPAINT_NS), (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32)
f = cv2.GaussianBlur(f, (0, 0), 32)
knit = cv2.GaussianBlur(rg.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 0.9) * 7 + 2.0 * np.sin(xx * 1.9) * np.sin(yy * 1.5)
f = f + knit[..., None] * np.array([0.6, 1.0, 0.7], np.float32)
a = cv2.GaussianBlur(m, (0, 0), 5).astype(np.float32)[..., None] / 255
o = im * (1 - a) + f * a
# 2) the socks, held by their cuffs
K = 3
sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * K, h * K)
c = cairo.Context(sf)
c.scale(K, K)


def sock(x, y, an, sc, seed):
    c.save()
    c.translate(x, y), c.rotate(an), c.scale(sc, sc)

    def path():
        c.move_to(-40, 0)
        c.curve_to(-42, 70, -38, 140, -34, 190)
        c.curve_to(-36, 250, 0, 262, 40, 258)
        c.curve_to(90, 262, 132, 250, 134, 214)
        c.curve_to(136, 178, 92, 174, 62, 168)
        c.curve_to(40, 160, 42, 90, 42, 0)
        c.close_path()
    path()
    c.save()
    c.clip()
    g = cairo.LinearGradient(-42, 0, 60, 0)
    c.set_source_rgb(0.88, 0.16, 0.14), c.paint()
    for i in range(9):
        c.rectangle(-60, 34 + i * 34, 120 if i < 5 else 90, 15), c.set_source_rgb(0.97, 0.94, 0.86), c.fill()
    for i in range(3):
        c.save(), c.translate(72 + i * 26, 215), c.rotate(0.25), c.rectangle(-6, -70, 12, 140), c.set_source_rgb(0.97, 0.94, 0.86), c.fill(), c.restore()
    c.arc(134, 216, 34, 0, 7), c.set_source_rgb(0.10, 0.45, 0.26), c.fill()
    c.arc(-30, 232, 34, 0, 7), c.set_source_rgb(0.10, 0.45, 0.26), c.fill()
    c.rectangle(-60, -5, 120, 30), c.set_source_rgb(0.10, 0.45, 0.26), c.fill()
    for p, col, al in ((0, 0, 0.45), (0.25, 1, 0.14), (0.6, 0, 0.0), (1, 0, 0.42)):
        g.add_color_stop_rgba(p, col, col, col, al)
    c.set_source(g), c.paint()
    g = cairo.LinearGradient(0, 160, 0, 262)
    g.add_color_stop_rgba(0, 0, 0, 0, 0), g.add_color_stop_rgba(1, 0, 0, 0, 0.40)
    c.set_source(g), c.paint()
    c.restore()
    path()
    c.set_source_rgba(0.10, 0.03, 0.03, 0.5), c.set_line_width(2.5), c.stroke()
    c.restore()


sock(440, 800, -0.10, 1.16, 1)
sock(372, 792, 0.12, 1.16, 2)
sf.flush()
q = cv2.resize(np.ndarray((h * K, w * K, 4), np.uint8, buffer=sf.get_data()), (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
wool = cv2.GaussianBlur(rg.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.0) * 8 + 5 * np.sin(yy * 1.7)
q[..., :3] += (wool * q[..., 3] / 255)[..., None]
hs = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
skin = ((hs[..., 0] < 16) & (hs[..., 1] > 60) & (hs[..., 2] > 120)).astype(np.uint8)
z = np.zeros((h, w), np.uint8)
cv2.fillPoly(z, [np.array([(265, 880), (300, 845), (345, 832), (352, 880), (392, 893), (405, 905), (418, 893), (460, 878), (470, 835), (520, 850), (535, 890), (525, 940), (430, 975), (350, 975), (270, 930)])], 1)
fg = cv2.morphologyEx(skin & z, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)).astype(np.float32)
fg = cv2.GaussianBlur(cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), (0, 0), 1.0)
al = np.clip(q[..., 3] / 255, 0, 1) * (1 - fg)
sh = cv2.GaussianBlur(al, (0, 0), 10)
o = o * (1 - 0.40 * np.clip(np.roll(sh, 8, 0) - al, 0, 1) * (1 - fg))[..., None]
o = np.clip(o * (1 - al[..., None]) + np.clip(q[..., :3], 0, 255) * (1 - fg[..., None]), 0, 255).astype(np.uint8)
cv2.imwrite(sys.argv[1] + "/../D_fixed.png", o)
cv2.imwrite(HERE + "/img/D_socks.jpg", o, [cv2.IMWRITE_JPEG_QUALITY, 94])
