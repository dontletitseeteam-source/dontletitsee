"""Replace a generated snowman's face with OUR face (coal eyes, carrot, too-wide coal smile): inpaint the old features
(dark + orange pixels inside the head box), then paint ours. Usage: python3 reface.py <in.png> <out.png> <cx> <cy> <r>
(normalized head centre and radius as a fraction of the width)."""
import sys

import cairocffi as cairo
import cv2
import numpy as np

from paint_snowman import face

src, dst = sys.argv[1], sys.argv[2]
cx, cy, rr = (float(x) for x in sys.argv[3:6])
im = cv2.imread(src)
h, w = im.shape[:2]
X, Y, R = cx * w, cy * h, rr * w
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
yy, xx = np.mgrid[0:h, 0:w]
inside = ((xx - X) ** 2 + (yy - Y) ** 2) < (R * 0.92) ** 2
old = inside & ((hsv[..., 2] < 150) | ((hsv[..., 0] < 25) & (hsv[..., 1] > 90)))  # coal, mouth, carrot
mask = cv2.dilate(old.astype(np.uint8) * 255, np.ones((7, 7), np.uint8))
clean = cv2.inpaint(im, mask, 9, cv2.INPAINT_TELEA)
clean = np.where(mask[..., None] > 0, cv2.GaussianBlur(clean, (0, 0), 3), clean)
bgra = cv2.cvtColor(clean, cv2.COLOR_BGR2BGRA)
surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
ctx = cairo.Context(surf)
face(ctx, X, Y, R)
surf.flush()
cv2.imwrite(dst, cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR))
