"""Cut Milo out of his plain backdrops, give him the same yellow jacket in every picture, cut his hat for tree forty-two.
  python3 prep_people.py <work_dir> <names,..>   (work_dir/draft, work_dir/depth) -> img/<name>.jpg, masks/<name>.png, masks/hat.png"""
import os, sys
import cv2
import numpy as np
from people import cut
HERE = os.path.dirname(os.path.abspath(__file__))
w = sys.argv[1].rstrip("/") + "/"
os.makedirs(HERE + "/img", exist_ok=True), os.makedirs(HERE + "/masks", exist_ok=True)


def jacket(im, y0):
    """blue leather, blue straps -> the same warm yellow cloth, shading kept"""
    f = im.astype(np.float32)
    h, wd = im.shape[:2]
    yy = np.mgrid[0:h, 0:wd][0]
    b, g, r = f[..., 0], f[..., 1], f[..., 2]
    xx = np.mgrid[0:h, 0:wd][1]
    neck = ((xx - 395) / 128.0) ** 2 + ((yy - (915 if y0 < 900 else 1005)) / 135.0) ** 2 < 1
    m = np.clip((b - r + 30) / 22, 0, 1) * np.clip((yy - y0) / 14, 0, 1) * (1 - neck)
    m = cv2.GaussianBlur(cv2.morphologyEx(m.astype(np.float32), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8)), (0, 0), 1.3)
    ok = m > 0.6
    lum = f.mean(2)
    ref = np.median(lum[ok]) if ok.any() else 90
    L = np.clip((lum / ref) ** 0.95, 0.10, 2.0)
    yel = np.dstack([np.clip(30 * L + 70 * np.clip(L - 1.2, 0, 1), 0, 255), np.clip(146 * L, 0, 250), np.clip(196 * L, 0, 255)])
    return np.clip(f * (1 - m[..., None]) + yel * m[..., None], 0, 255).astype(np.uint8)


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
    im, d = cv2.imread(w + f"draft/{n}.png"), cv2.imread(w + f"depth/{n}.png", 0)
    a = cut(im, d)
    if n == "C_talk":  # the hat alone: yellow wool above the hair
        hs = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
        yy = np.mgrid[0:im.shape[0], 0:im.shape[1]][0]
        m = ((hs[..., 0] > 12) & (hs[..., 0] < 32) & (hs[..., 1] > 120) & (hs[..., 2] > 60) & (a > 128) & (yy < 700)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        poly = np.array([[290, 0], [570, 0], [570, 130], [640, 240], [690, 440], [690, 700], [655, 690], [590, 500], [520, 380], [400, 330], [270, 350], [190, 450], [140, 560], [125, 680], [80, 660], [90, 420], [150, 260], [290, 130]], np.int32)
        m[(yy < 300) & (a > 100)] = 1
        pm = np.zeros_like(m)
        cv2.fillPoly(pm, [poly], 1)
        k, lab, st, _ = cv2.connectedComponentsWithStats(m * pm)
        m = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.float32)
        m = np.clip(cv2.GaussianBlur(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), (0, 0), 1.4), 0, 1) * (a / 255.0)
        ys, xs = np.where(m > 0.05)
        q = np.dstack([im, (m * 255).astype(np.uint8)])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        cv2.imwrite(HERE + "/masks/hat.png", q)
        print("hat", q.shape)
    if n == "C_scared":  # the picture cuts the top off his pom-pom: borrow the whole one
        o, oa = cv2.imread(w + "draft/C_talk.png"), cv2.imread(HERE + "/masks/C_talk.png", 0)
        P_ = 90
        im, a = np.vstack([np.zeros((P_, im.shape[1], 3), np.uint8), im]), np.vstack([np.zeros((P_, a.shape[1]), np.uint8), a])
        pq = np.dstack([o, oa])[0:118, 286:566].copy()
        pq = cv2.resize(pq, None, fx=1.22, fy=1.22, interpolation=cv2.INTER_CUBIC)
        pq[-26:, :, 3] = (pq[-26:, :, 3] * np.linspace(1, 0, 26)[:, None]).astype(np.uint8)
        y0, x0 = P_ + 62 - pq.shape[0], 395 - pq.shape[1] // 2
        al = pq[..., 3:].astype(np.float32) / 255
        R = im[y0:y0 + pq.shape[0], x0:x0 + pq.shape[1]]
        R[:] = (R * (1 - al) + pq[..., :3] * np.array([1.0, 0.98, 0.94]) * al).astype(np.uint8)
        a[y0:y0 + pq.shape[0], x0:x0 + pq.shape[1]] = np.maximum(a[y0:y0 + pq.shape[0], x0:x0 + pq.shape[1]], pq[..., 3])
        a[:P_, :][im[:P_].sum(2) < 12] = 0
    im = jacket(im, 850 if n != "C_scared" else 940)
    im, a = sleeve(im, a)
    cv2.imwrite(HERE + f"/img/{n}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 94])
    cv2.imwrite(HERE + f"/masks/{n}.png", a)
    print(n)
