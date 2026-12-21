"""Take the last grey slabs of studio floor out from under the shoes (low colour, mid grey, bottom 7% of the cut-out).  python3 fix_feet.py name,name"""
import sys
import cv2
import numpy as np
for n in sys.argv[1].split(","):
    im, a = cv2.imread(f"img/{n}.jpg"), cv2.imread(f"masks/{n}.png", 0)
    ys = np.where(a.max(1) > 60)[0]
    y0 = int(ys.max() - 0.075 * (ys.max() - ys.min()))
    sat = im.max(2).astype(int) - im.min(2)
    lum = im.mean(2)
    grey = (sat < 30) & (lum > 55) & (lum < 215)
    if n == "K_full":  # keep the white soles and laces
        grey &= lum < 175
    g = np.zeros_like(a)
    g[y0:] = grey[y0:].astype(np.uint8) * 255
    g = cv2.morphologyEx(g, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    a = np.where(g > 0, 0, a).astype(np.uint8)
    a = cv2.GaussianBlur(a, (0, 0), 0.7)
    cv2.imwrite(f"masks/{n}.png", a)
    print(n, y0)
