"""Cut-outs and masks from the generated pictures.  python3 prep.py <t2i dir> <depth dir> <what,..>
K_talk, D_socks: person -> masks/<n>.png (GrabCut seeded by depth) ; F_pan: family + table = near -> masks/F_pan.png ; DT: table + everything under its edge -> masks/DT.png"""
import os, sys
import cv2
import numpy as np
from people import cut
HERE = os.path.dirname(os.path.abspath(__file__))
def sleeve(im, a):
    """the picture cuts his arms off at the edge: round the shoulders and shade the sleeves so they end like sleeves"""
    h, wd = a.shape
    yy, xx = np.mgrid[0:h, 0:wd].astype(np.float32)
    f, al = im.astype(np.float32), a.astype(np.float32)
    for side in (0, 1):
        col = a[:, 52 if side == 0 else wd - 53] > 100  # where the rounding starts: on the shoulder line itself
        ys = np.where(col & (np.arange(h) > 0.6 * h))[0]
        if len(ys) < 50:
            continue
        y0 = ys.min()
        d = xx if side == 0 else wd - 1 - xx
        v = np.clip((yy - y0) / 150.0, 0, 1)
        lim = 46 * (1 - np.sqrt(np.clip(1 - (1 - v) ** 2, 0, 1))) + 5 + 7 * np.sin((yy - y0) / 60.0) * np.clip((yy - y0 - 100) / 150, 0, 1)
        lim = np.where(yy < y0 - 2, 52, lim)
        al *= np.clip((d - lim) / 2.5 + 0.5, 0, 1)
        sh = 1 - 0.55 * np.exp(-np.clip(d - lim, 0, None) / 26.0) * (yy > y0 - 20)
        f *= sh[..., None]
    return f.clip(0, 255).astype(np.uint8), al.clip(0, 255).astype(np.uint8)


t, dd = sys.argv[1].rstrip("/") + "/", sys.argv[2].rstrip("/") + "/"
for n in sys.argv[3].split(","):
    im, d = cv2.imread(t + n + ".png"), cv2.imread(dd + n + ".png", 0)
    if n in ("K_talk", "D_socks", "F_pan"):
        a = cut(im, d)
    if n == "K_talk":
        im, a = sleeve(im, a)
    cv2.imwrite(HERE + f"/img/{n}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 94])
    cv2.imwrite(HERE + f"/masks/{n}.png", a)
    g = np.full_like(im, (60, 200, 60))
    q = a[..., None] / 255
    cv2.imwrite(f"/root/work/w9/cut_{n}.jpg", np.hstack([im, (im * q + g * (1 - q)).astype(np.uint8), cv2.cvtColor(d, cv2.COLOR_GRAY2BGR)]))
    print(n)
