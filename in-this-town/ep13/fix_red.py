"""The hero wears a red hoodie: the blue cloth of K_full is dyed red in code (jeans stay blue).  python3 fix_red.py <in.png> <out.png>"""
import sys
import cv2
import numpy as np
im = cv2.imread(sys.argv[1]).astype(np.float32)
h, w = im.shape[:2]
hsv = cv2.cvtColor(im / 255, cv2.COLOR_BGR2HSV)
H, S, V = hsv[..., 0], hsv[..., 1], hsv[..., 2]
yy, xx = np.mgrid[0:h, 0:w]
m = ((H > 185) & (H < 245) & (S > 0.18) & (yy > 0.17 * h) & (yy < 0.592 * h) & (xx > 0.25 * w) & (xx < 0.72 * w)).astype(np.uint8)
m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = np.zeros_like(m)
for i in range(1, n):
    if st[i, 4] > 1500:
        keep[lab == i] = 1
a = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.0)[..., None]
lum = im.mean(2)
k = lum / 165.0
red = np.dstack([48 * k, 44 * k, 205 * k]) + 26 * np.clip(k - 0.9, 0, 1)[..., None]
out = im * (1 - a) + np.clip(red, 0, 255) * a
cv2.imwrite(sys.argv[2], np.clip(out, 0, 255).astype(np.uint8))
