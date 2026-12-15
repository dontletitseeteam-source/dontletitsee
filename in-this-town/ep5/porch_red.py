"""The generated porch was green; the same house is red in the morning shots. Recolour the walls only. python3 porch_red.py <plates_dir> <depth_dir>"""
import os, sys
import cv2, numpy as np
p = sys.argv[1] + "/P_money"
if not os.path.exists(p + "_raw.png"):
    cv2.imwrite(p + "_raw.png", cv2.imread(p + ".png"))
im = cv2.imread(p + "_raw.png").astype(np.float32)
d = cv2.imread(sys.argv[2] + "/P_money.png", 0).astype(np.float32) / 255
h, w = d.shape
yy, xx = np.mgrid[0:h, 0:w]
b, g, r = im[..., 0], im[..., 1], im[..., 2]
sm = lambda x, a, c: (lambda u: u * u * (3 - 2 * u))(np.clip((x - a) / (c - a), 0, 1))
m = sm(cv2.GaussianBlur(g - r, (0, 0), 2), -16, -2) * (1 - sm(cv2.GaussianBlur(b - g, (0, 0), 2), 2, 10)) * (yy < 0.735 * h)
m *= 1 - ((yy > 0.715 * h) & (xx > 0.28 * w)) * 1.0
m *= 1 - cv2.fillPoly(np.zeros((h, w), np.float32), [np.array([(0.78 * w, 0.2 * h), (w, 0.2 * h), (w, h), (0.78 * w, h)], np.int32)], 1)
lum = im.mean(2, keepdims=True)
m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.5)
m = (m * (1 - cv2.GaussianBlur(sm(cv2.dilate(lum[..., 0], np.ones((3, 3))), 95, 140).astype(np.float32), (0, 0), 0.8)))[..., None]  # snowflakes and lamps stay
red = lum * np.array([0.62, 0.55, 1.75], np.float32)
cv2.imwrite(p + ".png", np.clip(im * (1 - m) + red * m, 0, 255).astype(np.uint8))
