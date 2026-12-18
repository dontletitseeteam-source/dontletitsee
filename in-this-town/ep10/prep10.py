"""Pictures into img/ and the carolers' cut-outs into masks/.  python3 prep10.py <t2i dir> <depth dir> <name,..>
CAR_A, CAR_B: carolers on a plain backdrop -> masks/<n>.png (GrabCut seeded by depth, people.cut); everything else is copied as it is."""
import os, sys
import cv2
import numpy as np
from people import cut
HERE = os.path.dirname(os.path.abspath(__file__))
t, dd = sys.argv[1].rstrip("/") + "/", sys.argv[2].rstrip("/") + "/"
for n in sys.argv[3].split(","):
    im = cv2.imread(t + n + ".png")
    if n.startswith("CAR_"):
        d = cv2.imread(dd + n + ".png", 0)
        a = cut(im, d)
        cov = (a > 128).mean(1)
        y0 = a.shape[0]
        while y0 > a.shape[0] * 0.75 and cov[y0 - 1] > 0.75:  # the snowy ground strip under their boots
            y0 -= 1
        a[max(0, y0 - 6):] = 0
        lo = int(a.shape[0] * 0.89)  # bluish snow left between feet and under hems
        b, r_ = im[lo:, :, 0].astype(int), im[lo:, :, 2].astype(int)
        gnd = (b > r_ + 25) & (im[lo:].mean(2) > 70)
        a[lo:][gnd] = 0
        a = cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        cv2.imwrite(HERE + f"/masks/{n}.png", a)
        g = np.full_like(im, (60, 200, 60))
        q = a[..., None] / 255
        cv2.imwrite(f"/root/work/w10/cut_{n}.jpg", cv2.resize(np.hstack([im, (im * q + g * (1 - q)).astype(np.uint8), cv2.cvtColor(d, cv2.COLOR_GRAY2BGR)]), None, fx=0.5, fy=0.5))
    cv2.imwrite(HERE + f"/img/{n}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 94])
    print(n)
