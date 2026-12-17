"""The bottle in his hands becomes a stick of deodorant (painted, our own no-name label).   python3 fix_deo.py <t2i dir>"""
import os, sys
import cairocffi as cairo
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(sys.argv[1] + "/K_deo.png")
m = np.zeros(im.shape[:2], np.uint8)
cv2.fillPoly(m, [np.array([(378, 762), (400, 756), (428, 768), (426, 840), (400, 852), (380, 828)])], 255)
im = cv2.inpaint(im, m, 7, cv2.INPAINT_TELEA)  # a loose piece under his chin
h, w = im.shape[:2]
K = 4
a = np.zeros((h, w * 1, 4), np.uint8)
big = np.zeros((h * 1, w, 4), np.uint8)
sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * 2, h * 2)
c = cairo.Context(sf)
c.scale(2, 2)
x0, x1, y0, y1 = 270, 380, 985, 1262


def rr(x, y, ww, hh, r):
    c.new_path()
    for (cx, cy), q in zip(((x + ww - r, y + r), (x + ww - r, y + hh - r), (x + r, y + hh - r), (x + r, y + r)), (-1.5708, 0, 1.5708, 3.1416)):
        c.arc(cx, cy, r, q, q + 1.5708)
    c.close_path()


def grad(cols):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for p, q in cols:
        g.add_color_stop_rgb(p, *q)
    c.set_source(g)


rr(x0 + 3, y0, x1 - x0 - 6, 130, 34)  # cap
grad([(0, (0.62, 0.62, 0.64)), (0.28, (1, 1, 1)), (0.62, (0.90, 0.90, 0.92)), (1, (0.50, 0.49, 0.52))]), c.fill()
rr(x0, 1078, x1 - x0, y1 - 1078, 7)  # body
grad([(0, (0.10, 0.36, 0.62)), (0.25, (0.30, 0.66, 0.94)), (0.6, (0.16, 0.50, 0.82)), (1, (0.05, 0.22, 0.42))]), c.fill()
c.rectangle(x0 + 3, 1072, x1 - x0 - 6, 6), c.set_source_rgba(0, 0, 0, 0.30), c.fill()
c.rectangle(x0 + 1, 1098, x1 - x0 - 2, 62)
grad([(0, (0.80, 0.80, 0.80)), (0.3, (1, 1, 1)), (1, (0.66, 0.66, 0.68))]), c.fill()
c.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
for t, s, y in (("DEODORANT", 16.5, 1126), ("not sorry", 15, 1148)):
    c.set_font_size(s)
    e = c.text_extents(t)
    c.move_to((x0 + x1) / 2 - e[4] / 2, y), c.set_source_rgb(0.08, 0.16, 0.34), c.show_text(t)
sf.flush()
q = np.ndarray((h * 2, w * 2, 4), np.uint8, buffer=sf.get_data())
q = cv2.resize(q, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
hs = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
yy, xx = np.mgrid[0:h, 0:w]
skin = ((hs[..., 0] > 5) & (hs[..., 0] < 20) & (hs[..., 1] > 75) & (hs[..., 2] > 70)).astype(np.uint8)
z = np.zeros((h, w), np.uint8)
cv2.fillPoly(z, [np.array([(240, 1214), (256, 1204), (280, 1203), (306, 1208), (330, 1224), (346, 1216), (371, 1203), (372, 1176), (386, 1172), (430, 1185), (430, 1344), (240, 1344)])], 1)
fg = cv2.GaussianBlur(cv2.morphologyEx(z, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.2)
al = q[..., 3] / 255 * (1 - fg)
sh = cv2.GaussianBlur(al, (0, 0), 9)
o = im * (1 - 0.35 * np.roll(sh, 6, 1) * (1 - al) * (1 - fg))[..., None]
o = o * (1 - al[..., None]) + q[..., :3] * (1 - fg[..., None])
cv2.imwrite(HERE + "/img/K_deo.jpg", np.clip(o, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94])
cv2.imwrite("/root/work/w9/s.jpg", np.hstack([np.clip(o, 0, 255).astype(np.uint8), cv2.resize(np.clip(o, 0, 255).astype(np.uint8)[940:1344, 160:520], (1198, 1344))]))
