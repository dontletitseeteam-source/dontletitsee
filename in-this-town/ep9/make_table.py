"""The dining room (generated, DT) + a long table in front, the whole width of the picture (the model only draws tables end-on): painted cream cloth, plates and candle cut from a
second generated room (DT2). Writes img/DT.jpg and masks/DT.png (the table = in front of the family).   python3 make_table.py <t2i dir>"""
import os, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
t = sys.argv[1] + "/"
K = 2
im = cv2.resize(cv2.imread(t + "DT.png"), None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
b = cv2.resize(cv2.imread(t + "DT2.png"), None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
H, W = im.shape[:2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.random.default_rng(4)
FAR, NEAR = 930 * K, 1022 * K
n = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.0)
weave = 2.2 * np.sin(xx * 1.6) * np.sin(yy * 1.6) + 3.0 * n
# the top: lit by the lamp, darker at the sides
lampx = np.exp(-((xx - W / 2) / (0.42 * W)) ** 2)
v = np.clip((yy - FAR) / (NEAR - FAR), 0, 1)
top = (0.70 + 0.36 * lampx) * (0.80 + 0.20 * v)
for k in range(26):  # soft creases
    x0, y0, an, L = r.uniform(0, W), r.uniform(FAR, NEAR), r.normal(0, 0.5), r.uniform(60, 260)
    a, c = (xx - x0) * np.cos(an) + (yy - y0) * np.sin(an) * 2.5, -(xx - x0) * np.sin(an) + (yy - y0) * np.cos(an) * 2.5
    top += 0.045 * np.exp(-(a / L) ** 2 - (c / 7) ** 2) * (-c / 7)
# the front: hanging folds
w2 = np.clip((yy - NEAR) / (H - NEAR), 0, 1)
ph = xx / (34.0 * K) + 0.8 * np.sin(xx / (120.0 * K)) + 0.25 * w2 * np.sin(xx / (21.0 * K))
fold = (0.5 + 0.5 * np.sin(ph * 2 * np.pi / 2.2)) ** 1.3
front = (0.50 + 0.34 * lampx) * (0.62 + 0.62 * fold * (0.25 + 0.75 * np.clip(w2 * 3, 0, 1)) + 0.22 * (1 - np.clip(w2 * 3, 0, 1))) * (1 - 0.22 * w2)
L = np.where(yy < NEAR, top, front)
edge = np.exp(-((yy - NEAR) / (2.5 * K)) ** 2) * (0.55 + 0.4 * lampx)
L = np.maximum(L, edge)
hem = np.exp(-((yy - (NEAR + 150 * K)) / (6 * K)) ** 2) * 0.10
cloth = np.dstack([L * 196, L * 226, L * 250]) * (1 - 0.0 * hem[..., None]) + weave[..., None]
red = ((np.abs(yy - (NEAR + 120 * K)) < 7 * K) | (np.abs(yy - (NEAR + 140 * K)) < 2 * K)).astype(np.float32)  # a red band
red = cv2.GaussianBlur(red, (0, 0), 1.0)[..., None]
cloth = cloth * (1 - red) + cloth * np.array([0.30, 0.30, 0.92], np.float32) * red
m = np.clip((yy - FAR) / 1.5 + 0.5, 0, 1)
out = np.clip(cloth, 0, 255)
mask = m.copy()


def put(sx0, sy0, sx1, sy1, alpha, X, Y, s, sq=1.0, flip=False, shade=True, gain=1.0):
    """source box of DT2 (768 units) -> stands with its bottom middle at X, Y (768 units)"""
    global out, mask
    q = b[sy0 * K:sy1 * K, sx0 * K:sx1 * K] * gain
    a = alpha
    if flip:
        q, a = q[:, ::-1], a[:, ::-1]
    w_, h_ = int(q.shape[1] * s), int(q.shape[0] * s * sq)
    q, a = cv2.resize(q, (w_, h_), interpolation=cv2.INTER_AREA), cv2.resize(a, (w_, h_), interpolation=cv2.INTER_AREA)
    x0, y0 = int(X * K - w_ / 2), int(Y * K - h_)
    if shade:
        g = np.exp(-((xx - X * K - 6) / (w_ * 0.52)) ** 2 - ((yy - Y * K + h_ * 0.35) / (h_ * 0.55)) ** 2) * (yy > FAR)
        out *= (1 - 0.40 * g)[..., None]
    X0, X1 = max(0, x0), min(W, x0 + w_)
    sl = (slice(y0, y0 + h_), slice(X0, X1))
    a_ = a[:, X0 - x0:X1 - x0][..., None]
    base = np.where(mask[sl][..., None] > 0.5, out[sl], im[sl])
    out[sl] = base * (1 - a_) + q[:, X0 - x0:X1 - x0] * a_
    mask[sl] = np.maximum(mask[sl], a_[..., 0])


def ell(w, h, cx, cy, rx, ry):
    y, x = np.mgrid[0:h * K, 0:w * K].astype(np.float32)
    return np.clip((1 - np.hypot((x / K - cx) / rx, (y / K - cy) / ry)) * rx * K * 0.7 + 0.5, 0, 1)


plate = ell(140, 64, 66, 29, 65.0, 28.5)  # plate at (228, 962)
for i, X in enumerate((80, 232, 384, 536, 688)):
    put(162, 933, 302, 997, plate, X, 1004, 0.92, 0.60, flip=i % 2 == 1, gain=1.04)
cy, cx = np.mgrid[0:100 * K, 0:50 * K].astype(np.float32) / K
can = np.clip((19.0 - np.abs(cx - 25)) * K * 0.6 + 0.5, 0, 1) * np.clip((cy - 6) * K * 0.6, 0, 1) * np.clip((93 - cy + 4 * (1 - ((cx - 25) / 19) ** 2) - 4) * K * 0.6, 0, 1)
for X in (186, 596):
    put(356, 863, 406, 963, can, X, 985, 0.82)
f = im * (1 - mask[..., None]) + out * mask[..., None]
# figures will hide the far side; a warm pool of light on the wall
f += np.exp(-((xx - W / 2) / (0.34 * W)) ** 2 - ((yy - 470 * K) / (330 * K)) ** 2)[..., None] * np.array([14, 34, 46], np.float32)
cv2.imwrite(HERE + "/img/DT.jpg", np.clip(f, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
cv2.imwrite(HERE + "/masks/DT.png", cv2.resize((mask * 255).astype(np.uint8), (768, 1344), interpolation=cv2.INTER_AREA))
