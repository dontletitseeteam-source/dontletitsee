"""Cut the boxes out of their plain grey backdrops by colour (the backdrop is sampled at the top corners and along the sides, row by row),
keep the biggest piece.  python3 prep15.py <gen_dir> <name,..>  -> img/<name>.jpg, masks/<name>.png + check sheet"""
import os, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
g = sys.argv[1].rstrip("/") + "/"
tiles = []
for n in sys.argv[2].split(","):
    im = cv2.imread(g + n + ".png")
    h, w = im.shape[:2]
    lab = cv2.cvtColor(cv2.GaussianBlur(im, (0, 0), 1.0), cv2.COLOR_BGR2LAB).astype(np.float32)
    e0, e1 = np.median(lab[:, 3:40], 1), np.median(lab[:, -40:-3], 1)  # backdrop per row from both sides (it has a gradient and a floor)
    u = (np.arange(w) / (w - 1))[None, :, None]
    bgm = e0[:, None] * (1 - u) + e1[:, None] * u
    d = lab - bgm
    dist = np.sqrt((d[..., 0] * 0.55) ** 2 + d[..., 1] ** 2 + d[..., 2] ** 2)
    a = np.clip((dist - 9) / 10, 0, 1)
    m = (a > 0.5).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    k, l_, st, _ = cv2.connectedComponentsWithStats(m)
    keep = np.zeros_like(m)
    big = 1 + int(np.argmax(st[1:, 4]))
    for i in range(1, k):
        if i == big or st[i, 4] > 0.02 * st[big, 4]:
            keep[l_ == i] = 1
    a = a * cv2.dilate(keep, np.ones((5, 5), np.uint8))
    if n.startswith(("XT", "BOX")):  # the floor shadow under the box: cut below the lowest root tip that differs in colour, not only in brightness
        ch = np.hypot(d[..., 1], d[..., 2])
        low = (ch < 5) & (np.arange(h)[:, None] > (0.70 if n.startswith("BOX") else 0.88) * h)
        a[low] = 0
    a = cv2.GaussianBlur(a, (0, 0), 0.7)
    cv2.imwrite(HERE + f"/img/{n}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 94])
    cv2.imwrite(HERE + f"/masks/{n}.png", (a * 255).astype(np.uint8))
    gg = np.full_like(im, (60, 200, 60))
    q = a[..., None]
    t = np.hstack([im, (im * q + gg * (1 - q)).astype(np.uint8)])
    tiles.append(cv2.resize(t, (int(t.shape[1] * 500 / t.shape[0]), 500), interpolation=cv2.INTER_AREA))
    print(n)
cv2.imwrite(g + "cuts.jpg", np.hstack(tiles))
