"""Cut the people out of their plain backdrops (Depth Anything + GrabCut, people.cut).  python3 prep13.py <work_dir> <name,..>  -> img/<name>.jpg, masks/<name>.png + check sheet"""
import os, sys
import cv2
import numpy as np
from people import cut
from prep_sleeve import sleeve
HERE = os.path.dirname(os.path.abspath(__file__))
w = sys.argv[1].rstrip("/") + "/"
tiles = []
for n in sys.argv[2].split(","):
    im, d = cv2.imread(w + f"t2i/{n}.png"), cv2.imread(w + f"depth/{n}.png", 0)
    a = cut(im, d)
    if n.endswith("_full"):  # the plain backdrop shows between legs and arms: take it out by colour (sampled at the top corners)
        bg = np.concatenate([im[20:200, 10:90].reshape(-1, 3), im[20:200, -90:-10].reshape(-1, 3)]).astype(np.float32)
        lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
        b0 = np.median(cv2.cvtColor(bg[None].astype(np.uint8), cv2.COLOR_BGR2LAB)[0].astype(np.float32), 0)
        dist = np.sqrt(((lab - b0) ** 2 * np.array([0.12, 1.0, 1.0])).sum(2))
        lo = int(im.shape[0] * 0.45)
        back = (dist < 7).astype(np.uint8)
        back[:lo] = 0
        back = cv2.morphologyEx(back, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n_, l_, st_, _ = cv2.connectedComponentsWithStats(back)
        for i in range(1, n_):
            if st_[i, 4] > 700:
                a[l_ == i] = 0
        h, wd = a.shape  # the strip of studio floor: compare every row with a floor model taken from its two ends
        L_ = cv2.GaussianBlur(lab, (0, 0), 1.0)
        e0, e1 = np.median(L_[:, 4:60], 1), np.median(L_[:, -60:-4], 1)
        u = (np.arange(wd) / (wd - 1))[None, :, None]
        d_ = L_ - (e0[:, None] * (1 - u) + e1[:, None] * u)
        ch = np.hypot(d_[..., 1], d_[..., 2])
        kill = ((ch < 6.5) & (d_[..., 0] > -62) & (d_[..., 0] < (14 if n == 'K_full' else 44)) & (np.arange(h)[:, None] > 0.84 * h)).astype(np.uint8)
        kill = cv2.morphologyEx(kill, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n_, l_, st_, _ = cv2.connectedComponentsWithStats(kill)
        for i in range(1, n_):
            if st_[i, 4] > (900 if n == 'K_full' else 260):
                a[l_ == i] = 0
        if n == "K_full":
            q_ = (ch[1190:1264, 330:430] < 7) & (d_[1190:1264, 330:430, 0] > 0)
            a[1190:1264, 330:430][q_] = 0
        n_, l_, st_, _ = cv2.connectedComponentsWithStats((a > 60).astype(np.uint8))
        a[l_ != 1 + int(np.argmax(st_[1:, 4]))] = 0
        a = cv2.GaussianBlur(a, (0, 0), 0.8)
    else:
        im, a = sleeve(im, a)
    cv2.imwrite(HERE + f"/img/{n}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 94])
    cv2.imwrite(HERE + f"/masks/{n}.png", a)
    g = np.full_like(im, (60, 200, 60))
    q = a[..., None] / 255
    t = np.hstack([im, (im * q + g * (1 - q)).astype(np.uint8)])
    tiles.append(cv2.resize(t, (int(t.shape[1] * 640 / t.shape[0]), 640), interpolation=cv2.INTER_AREA))
    print(n)
cv2.imwrite(w + "cuts.jpg", np.hstack(tiles))
