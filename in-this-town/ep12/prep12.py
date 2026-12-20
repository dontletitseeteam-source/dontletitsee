"""Cut Pip out of her plain backdrop (Depth Anything + GrabCut, people.cut) and round her shoulders where the picture cuts them off.
  python3 prep11.py <work_dir> <names,..>   (work_dir/draft/<name>.png, work_dir/depth/<name>.png) -> img/<name>.jpg, masks/<name>.png"""
import os, sys
import cv2
import numpy as np
from people import cut
HERE = os.path.dirname(os.path.abspath(__file__))
w = sys.argv[1].rstrip("/") + "/"
os.makedirs(HERE + "/img", exist_ok=True), os.makedirs(HERE + "/masks", exist_ok=True)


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


for n in sys.argv[2].split(","):
    src = n.split("=")[0]
    dst = n.split("=")[-1]
    im, d = cv2.imread(w + f"draft/{src}.png"), cv2.imread(w + f"depth/{src}.png", 0)
    a = cut(im, d)
    im, a = sleeve(im, a)
    cv2.imwrite(HERE + f"/img/{dst}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 94])
    cv2.imwrite(HERE + f"/masks/{dst}.png", a)
    print(n)
