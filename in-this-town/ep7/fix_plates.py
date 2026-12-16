"""Repairs on the generated plates. Usage: python3 fix_plates.py <work_dir>
S_sign: the model wrote its own letters on the board: every row of wood is rebuilt from the clean boards left and right of them."""
import os, sys
import cv2
import numpy as np
w = sys.argv[1].rstrip("/") + "/"
HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
im = cv2.imread(w + "draft/S_sign.png").astype(np.float32)
h, wd = im.shape[:2]
x0, x1, y0, y1 = int(0.345 * wd), int(0.69 * wd), int(0.348 * h), int(0.452 * h)
L, R = int(0.225 * wd), int(0.785 * wd)
left, right = im[y0:y1, L:x0], im[y0:y1, x1:R]
n = x1 - x0
tl = np.hstack([left[:, ::-1], left, left[:, ::-1], left])[:, :n]
tr = np.hstack([right, right[:, ::-1], right, right[:, ::-1], right, right[:, ::-1]])[:, -n:]
u = np.linspace(0, 1, n)[None, :, None]
fill = tl * (1 - u) + tr * u
fill += (np.random.default_rng(2).normal(0, 2.2, fill.shape[:2]))[..., None]
m = np.zeros((h, wd), np.float32)
m[y0 + 3:y1 - 3, x0 + 5:x1 - 5] = 1
m = cv2.GaussianBlur(m, (0, 0), 3)[y0:y1, x0:x1, None]
im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - m) + fill * m
cv2.imwrite(HERE + "img/S_sign.jpg", im.clip(0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
print("S_sign ok")
