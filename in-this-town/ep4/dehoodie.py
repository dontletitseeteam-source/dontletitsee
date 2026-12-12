"""K_bg: remove the model's made-up print on the hoodie (white glyphs = a would-be logo): clone plain hoodie fabric from just
right of it (Poisson blend). Usage: python3 dehoodie.py <in.png> <out.png>"""
import sys

import cv2
import numpy as np

im = cv2.imread(sys.argv[1])
h, w = im.shape[:2]
y0, y1 = int(0.545 * h), int(0.67 * h)
x0, x1 = int(0.528 * w), int(0.60 * w)
sx = int(0.115 * w)  # source patch offset to the right (plain red fabric)
src = im.copy()
src[y0:y1, x0:x1] = im[y0:y1, x0 + sx:x1 + sx]
mask = np.zeros((h, w), np.uint8)
mask[y0:y1, x0:x1] = 255
out = cv2.seamlessClone(src, im, mask, ((x0 + x1) // 2, (y0 + y1) // 2), cv2.NORMAL_CLONE)
cv2.imwrite(sys.argv[2], out)
