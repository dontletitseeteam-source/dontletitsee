"""Breakfast picture: Dad's red hoodie -> dark green (the red one is the kid's), near people + table = masks/F_pan.png, so the wrapped one can stand behind them (and in front of
the stranger the model added).   python3 fix_pan.py <t2i dir> <depth dir>"""
import os, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
im, d = cv2.imread(sys.argv[1] + "/F_pan.png"), cv2.imread(sys.argv[2] + "/F_pan.png", 0).astype(np.float32)
h, w = d.shape
yy, xx = np.mgrid[0:h, 0:w]
a = np.clip((d - 50) / 10, 0, 1)
a[yy < 400] = 0
a = np.clip(cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3))), (0, 0), 0.9), 0, 1)
hs = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
red = (((hs[..., 0] < 7) | (hs[..., 0] > 168)) & (hs[..., 1] > 120)).astype(np.uint8)
z = np.zeros((h, w), np.uint8)
cv2.fillPoly(z, [np.array([(0, 560), (110, 590), (150, 655), (235, 745), (330, 690), (340, 880), (385, 925), (372, 975), (330, 985), (300, 930), (120, 945), (120, 1025), (0, 1045)])], 1)
cv2.fillPoly(z, [np.array([(285, 690), (352, 680), (356, 780), (235, 770), (150, 700), (100, 640), (110, 590), (150, 655), (200, 715)])], 1)
m = cv2.morphologyEx(red * z, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)).astype(np.float32)
m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]
L = hs[..., 2:] / 255
g = np.concatenate([L * 92, L * 150, L * 74], 2)
im = np.clip(im * (1 - m) + g * m, 0, 255).astype(np.uint8)
# the stranger in grey goes: a tall wooden cupboard instead (the cupboard door above him, mirrored downwards)
f = im.astype(np.float32)
far = ((d > 24) & (d < 56) & (xx > 498) & (yy > 180) & (yy < 1020) & (a < 0.5)).astype(np.uint8)
far = cv2.dilate(cv2.morphologyEx(far, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), np.ones((15, 15), np.uint8)).astype(np.float32)
far[:, :500] = 0
cup = f.copy()
src, n = f[70:180].copy(), 110
for y in range(180, h):
    k = (y - 180) % (2 * n)
    cup[y, 566:] = src[n - 1 - k if k < n else k - n, 566:] * (1 - 0.25 * min(1, (y - 180) / 700))
cup[180:, 500:566] = np.array([38, 46, 58], np.float32) * (0.75 + 0.25 * np.cos((xx[180:, 500:566] - 500) / 21.0))[..., None]
for y, t_ in ((470, 10), (760, 12)):  # two door gaps
    cup[y:y + t_, 566:] *= 0.45
cup = cv2.GaussianBlur(cup, (0, 0), 1.6)
fm = cv2.GaussianBlur(far, (0, 0), 1.5)[..., None] * (1 - a[..., None])
im = np.clip(f * (1 - fm) + cup * fm, 0, 255).astype(np.uint8)
cv2.imwrite(HERE + "/img/F_pan.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 94])
cv2.imwrite(HERE + "/masks/F_pan.png", (a * 255).astype(np.uint8))
