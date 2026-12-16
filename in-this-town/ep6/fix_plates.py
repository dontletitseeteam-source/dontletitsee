"""Small repairs on the generated plates before the doll is painted in. Usage: python3 fix_plates.py <draft> <depth> <plates>"""
import os, shutil, sys
import cv2
import numpy as np
dr, dp, out = [a.rstrip("/") + "/" for a in sys.argv[1:4]]
os.makedirs(out, exist_ok=True)
for f in os.listdir(dr):
    if f.endswith(".png"):
        shutil.copy(dr + f, out + f)


def redden(im, box, lo=33, hi=90):
    """the model coloured part of the hoodie green: turn it into the hoodie's red"""
    h, w = im.shape[:2]
    hs = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
    m = ((hs[..., 0] > lo) & (hs[..., 0] < hi) & (hs[..., 1] > 60)).astype(np.uint8)
    b = np.zeros_like(m)
    b[int(box[1] * h):int(box[3] * h), int(box[0] * w):int(box[2] * w)] = 1
    m = cv2.morphologyEx(m * b, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    a = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)[..., None]
    r = hs.copy()
    r[..., 0], r[..., 1], r[..., 2] = 3, np.clip(hs[..., 1] * 1.02, 165, 200), np.clip(hs[..., 2] * 1.55, 0, 222)
    r = cv2.cvtColor(r.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    return (im * (1 - a) + r * a).clip(0, 255).astype(np.uint8)


# the hook: red hood, and the kid a step to the left so the shelf has room
im = redden(cv2.imread(dr + "H_bg.png"), (0.28, 0.29, 0.62, 0.47))
h, w = im.shape[:2]
d = cv2.imread(dp + "H_bg.png", 0).astype(np.float32) / 255
X, Y = np.meshgrid(np.arange(w) / w, np.arange(h) / h)
body = (d > 0.42) & (Y < 0.86) & (X > 0.19) & (X < 0.70)
shoes = (im.max(2) < 118) & (Y >= 0.855) & (Y < 0.94) & (X > 0.32) & (X < 0.69)
m = cv2.morphologyEx((body | shoes).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
m = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 1500]).astype(np.uint8)
a = cv2.GaussianBlur(cv2.erode(m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)
hole = cv2.dilate(m, np.ones((23, 23), np.uint8)) > 0
hole |= (Y > 0.86) & (Y < 0.955) & (X > 0.28) & (X < 0.71)
f = im.astype(np.float32).copy()
x1 = int(0.71 * w)
for y in range(h):
    xs = np.where(hole[y])[0]
    if not len(xs):
        continue
    if y < 0.856 * h:  # plain wall: the colour right of him, row by row
        f[y, hole[y]] = f[y, xs[-1] + 1:xs[-1] + 9].mean(0)
    else:              # carpet: mirror the free right side
        src = x1 + (x1 - xs)
        src = np.where(src < w, src, x1 + (src - x1) % (w - x1))
        f[y, xs] = im[y, src]
hb = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 2)[..., None]
hb = hb * (Y < 0.856)[..., None]
f = f * (1 - hb) + (cv2.GaussianBlur(f, (0, 0), 5) + np.random.default_rng(2).normal(0, 4, f.shape)) * hb
S, CX, NX, FY = 0.88, 0.445, 0.315, 0.925
M = np.float32([[S, 0, (NX - CX * S) * w], [0, S, (FY - FY * S) * h]])
k, ka = cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_AREA).astype(np.float32), cv2.warpAffine(a, M, (w, h))[..., None]
sh = cv2.GaussianBlur(cv2.warpAffine(a, M + np.float32([[0, 0, -10], [0, 0, 6]]), (w, h)), (0, 0), 10)[..., None] * (Y > 0.84)[..., None] * 0.5
f = f * (1 - sh)
cv2.imwrite(out + "H_bg.png", (f * (1 - ka) + k * ka).clip(0, 255).astype(np.uint8))
cv2.imwrite(out + "H_kidmask.png", (ka[..., 0] * 255).astype(np.uint8))


def plain(im, box, thr=14):
    """take a print off the hoodie: odd-coloured pixels inside the box are filled from the red cloth around them"""
    h, w = im.shape[:2]
    x0, y0, x1, y1 = int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)
    roi = im[y0:y1, x0:x1]
    lab = cv2.cvtColor(roi, cv2.COLOR_BGR2LAB).astype(np.float32)
    smooth = cv2.medianBlur(roi, 5)
    ls = cv2.cvtColor(smooth, cv2.COLOR_BGR2LAB).astype(np.float32)
    ref = np.median(lab.reshape(-1, 3), 0)
    odd = ((np.abs(lab[..., 1] - ref[1]) > thr) | (np.abs(lab[..., 2] - ref[2]) > thr)).astype(np.uint8)
    odd |= (np.abs(lab[..., 0] - cv2.GaussianBlur(ls[..., 0], (0, 0), 14)) > 16).astype(np.uint8)
    m = cv2.dilate(odd, np.ones((13, 13), np.uint8))
    k = 4
    sm = cv2.resize(roi, None, fx=1 / k, fy=1 / k, interpolation=cv2.INTER_AREA)
    f = cv2.inpaint(sm, (cv2.resize(m * 255, sm.shape[1::-1]) > 10).astype(np.uint8), 5, cv2.INPAINT_TELEA)
    f = cv2.GaussianBlur(cv2.resize(f, roi.shape[1::-1], interpolation=cv2.INTER_CUBIC).astype(np.float32), (0, 0), 5)
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3)[..., None]
    im = im.copy()
    im[y0:y1, x0:x1] = (roi * (1 - a) + (f + np.random.default_rng(4).normal(0, 2.2, roi.shape[:2])[..., None]) * a).clip(0, 255).astype(np.uint8)
    return im


if os.path.exists(dr + "K_tape.png"):  # a Christmas tree printed on the hoodie: rows filled from the cloth on both sides, glitter by a median
    im = cv2.imread(dr + "K_tape.png")
    h, w = im.shape[:2]
    q = lambda x, y: (int(x * w), int(y * h))
    cloth = np.zeros((h, w), np.uint8)
    cv2.fillPoly(cloth, [np.array([q(.345, .46), q(.46, .455), q(.46, .545), q(.478, .47), q(.535, .47), q(.557, .575), q(.578, .575), q(.578, .455), q(.655, .46), q(.665, .62), q(.66, .70), q(.60, .735), q(.41, .735), q(.36, .68)])], 1)
    tree = np.zeros((h, w), np.uint8)
    cv2.fillPoly(tree, [np.array([q(.485, .478), q(.522, .478), q(.60, .70), q(.60, .725), q(.40, .725), q(.40, .70)])], 1)
    hs = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    roll = (hs[..., 1] < 140) & (np.mgrid[0:h, 0:w][0] > .70 * h)
    tree[(np.mgrid[0:h, 0:w][0] > .708 * h)] = 0
    med = cv2.medianBlur(cv2.medianBlur(im, 31), 31).astype(np.float32)
    f = im.astype(np.float32)
    for y in range(h):
        xs = np.where(tree[y])[0]
        if len(xs):
            l, r = med[y, max(0, xs[0] - 26):xs[0] - 8].mean(0), med[y, xs[-1] + 8:xs[-1] + 26].mean(0)
            u = np.linspace(0, 1, len(xs))[:, None]
            f[y, xs] = l * (1 - u) + r * u
    ta = cv2.GaussianBlur(tree.astype(np.float32), (0, 0), 4)[..., None]
    f = im * (1 - ta) + cv2.GaussianBlur(f, (0, 0), 6) * ta
    sp = (np.abs(im.astype(np.float32) - med).max(2) > 16) & (cloth > 0) & (tree == 0)
    sa = cv2.GaussianBlur(cv2.dilate(sp.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32) * cloth, (0, 0), 1.2)[..., None]
    f = f * (1 - sa) + med * sa
    f += np.random.default_rng(4).normal(0, 2.2, (h, w))[..., None] * np.maximum(ta, sa)
    cv2.imwrite(out + "K_tape.png", f.clip(0, 255).astype(np.uint8))
if os.path.exists(dr + "K_toy.png"):
    cv2.imwrite(out + "K_toy.png", plain(cv2.imread(dr + "K_toy.png"), (0.665, 0.665, 0.775, 0.755)))


if os.path.exists(dr + "K_bed.png"):
    cv2.imwrite(out + "K_bed.png", plain(cv2.imread(dr + "K_bed.png"), (0.70, 0.735, 0.79, 0.800)))
if os.path.exists(dp + "M_bg.png"):  # Mom's outline, so the thing can stand behind her
    im = cv2.imread(dr + "M_bg.png")
    h, w = im.shape[:2]
    d = cv2.imread(dp + "M_bg.png", 0).astype(np.float32) / 255
    X, Y = np.meshgrid(np.arange(w) / w, np.arange(h) / h)
    gc = np.full((h, w), cv2.GC_BGD, np.uint8)
    bx = (X > 0.385) & (X < 0.69) & (Y > 0.345) & (Y < 0.865)
    gc[bx] = cv2.GC_PR_BGD
    core = ((X > 0.49) & (X < 0.585) & (Y > 0.37) & (Y < 0.78)) | ((X > 0.46) & (X < 0.62) & (Y > 0.45) & (Y < 0.78))
    gc[bx & (d > 0.5 * d[int(0.6 * h), int(0.54 * w)] + 0.5 * d[int(0.6 * h), int(0.70 * w)])] = cv2.GC_PR_FGD
    gc[core] = cv2.GC_FGD
    cv2.grabCut(im, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
    m = ((gc == 1) | (gc == 3)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)))
    m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.float32)
    cv2.imwrite(out + "M_mom.png", (cv2.GaussianBlur(m, (0, 0), 1.0) * 255).astype(np.uint8))


if os.path.exists(dr + "K_sorry.png"):  # the model printed a second face on the hoodie: fill it with cloth, row by row
    im = cv2.imread(dr + "K_sorry.png")
    h, w = im.shape[:2]
    Y, X = np.mgrid[0:h, 0:w]
    X, Y = X / w, Y / h
    m = np.zeros((h, w), np.uint8)
    cv2.ellipse(m, (int(.508 * w), int(.588 * h)), (int(.235 * w), int(.128 * h)), 0, 0, 360, 1, -1)
    cv2.rectangle(m, (int(.48 * w), int(.65 * h)), (int(.62 * w), int(.775 * h)), 1, -1)
    m[(Y < .462)] = 0
    med = cv2.GaussianBlur(cv2.medianBlur(im, 15), (0, 0), 4).astype(np.float32)
    f = im.astype(np.float32)
    for y in range(h):
        xs = np.where(m[y])[0]
        if len(xs):
            l, r = med[y, max(0, xs[0] - 20):xs[0] - 6].mean(0), med[y, xs[-1] + 6:xs[-1] + 20].mean(0)
            u = np.linspace(0, 1, xs[-1] - xs[0] + 1)[:, None]
            c = l * (1 - u) + r * u
            f[y, xs] = c[xs - xs[0]] * (1.0 + 0.05 * np.sin(np.pi * u[xs - xs[0]]))
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 5)[..., None]
    f = im * (1 - a) + cv2.GaussianBlur(f, (0, 0), 7) * a + np.random.default_rng(6).normal(0, 2.0, (h, w))[..., None] * a
    cv2.imwrite(out + "K_sorry.png", f.clip(0, 255).astype(np.uint8))
