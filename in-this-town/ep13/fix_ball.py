"""The green glass of the ornament is dyed red (it has to be the red ball on the tree); its glass area becomes the mask for the reflection.  python3 fix_ball.py <in.png>"""
import sys
import cv2
import numpy as np
im = cv2.imread(sys.argv[1]).astype(np.float32)
h, w = im.shape[:2]
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
cx, cy, r = 0.524 * w, 0.6016 * h, 0.300 * w
rr = np.hypot(xx - cx, (yy - cy) * 0.985) / r
b, g, r_ = im[..., 0], im[..., 1], im[..., 2]
glass = ((rr < 0.985) & ((g > r_ + 4) | ((yy > cy + 0.35 * r) & (rr < 0.97)) | ((yy > 0.585 * h) & (rr < 0.9)))).astype(np.uint8)
glass = cv2.morphologyEx(cv2.morphologyEx(glass, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(glass)
glass = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.float32)
a = cv2.GaussianBlur(glass, (0, 0), 1.0)
lum = np.maximum(g, im.mean(2))
k = lum / 120.0
hi = np.clip((im.min(2) - 90) / 110, 0, 1)
red = np.dstack([30 * k + 200 * hi, 24 * k + 200 * hi, 60 + 150 * np.clip(k, 0, 1.3) + 60 * hi])
capm = ((rr > 0.9) & (rr < 1.35) & (yy < cy - 0.8 * r) & (g > r_ + 6)).astype(np.float32)  # the green rim under the gold cap
A_ = np.maximum(a, cv2.GaussianBlur(capm, (0, 0), 1.0))[..., None]
out = im * (1 - A_) + np.clip(red, 0, 255) * A_
cv2.imwrite("img/BALL.jpg", np.clip(out, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
cv2.imwrite("masks/BALL.png", (a * 255).astype(np.uint8))
