"""Finish the generated plates: LR2 (a cloth skirt over the little gifts the model put under the trees: the story counts exactly five presents) -> img/LR2.jpg, and the same
room at night (moonlight + glowing tree lights) -> img/LR2n.jpg.   python3 fix_plates.py <t2i dir>"""
import math, os, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1].rstrip("/") + "/"
K = 2  # work at 2x


def skirt(im, cx, cy, rx, ry, h, col, trim, seed):
    """a round velvet cloth around the trunk: (cx, cy) middle of its front edge ellipse, h = how high it climbs to the trunk"""
    H, W = im.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, r = (xx - cx) / rx, np.random.default_rng(seed)
    wav = 1 + 0.030 * np.sin(u * 17 + seed) + 0.02 * np.sin(u * 31 + 1)
    edge = cy + ry * np.sqrt(np.clip(1 - u * u, 0, 1)) * wav
    top = cy - h * np.clip(1 - np.abs(u) ** 1.15, 0, 1) ** 0.85 - ry * 0.25 * np.sqrt(np.clip(1 - u * u, 0, 1))
    m = ((yy > top) & (yy < edge) & (np.abs(u) < 1)).astype(np.float32)
    m = cv2.GaussianBlur(m, (0, 0), 1.3)
    v = np.clip((yy - top) / np.maximum(edge - top, 1), 0, 1)
    fold = 0.5 + 0.5 * np.sin(u * 15 + 2.2 * np.sin(u * 5 + seed)) * (0.35 + 0.65 * v)
    sh = (0.42 + 0.40 * fold) * (1.05 - 0.35 * u) * (0.55 + 0.45 * v)
    tr = np.clip((v - 0.80) / 0.05, 0, 1)
    c = np.array(col, np.float32) * (1 - tr[..., None]) + np.array(trim, np.float32) * tr[..., None]
    n = cv2.GaussianBlur(r.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 1.2) * (4 + 12 * tr)
    cloth = c * sh[..., None] * (1 + 0.35 * tr[..., None]) + n[..., None]
    g = cv2.GaussianBlur(m, (0, 0), 14)
    g = np.roll(g, 10, 0)
    im = im * (1 - 0.40 * np.clip(g - m, 0, 1))[..., None]
    return im * (1 - m[..., None]) + np.clip(cloth, 0, 255) * m[..., None]


im = cv2.resize(cv2.imread(src + "LR2.png"), None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
im = skirt(im, 598 * K, 915 * K, 112 * K, 30 * K, 46 * K, (58, 44, 196), (214, 226, 236), 3)
im = skirt(im, 318 * K, 958 * K, 152 * K, 42 * K, 66 * K, (58, 44, 196), (214, 226, 236), 8)
os.makedirs(HERE + "/img", exist_ok=True)
cv2.imwrite(HERE + "/img/LR2.jpg", np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])

# night: the sun patches become moonlight, the bulbs glow
g = np.clip(im / 255, 0, 1)
lum = g.mean(2, keepdims=True)
n = (0.45 * g + 0.55 * lum) ** 1.55 * np.array([0.92, 0.58, 0.36], np.float32) * 0.95
H, W = im.shape[:2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
glow, core = np.zeros_like(im), np.zeros_like(im)
r = np.random.default_rng(6)
COL = [(40, 170, 255), (60, 70, 255), (90, 240, 110), (255, 150, 70), (60, 200, 255)]
for cx, top, bot, w in ((314, 330, 880, 140), (620, 370, 850, 132)):
    for i in range(74):
        v = (i + r.uniform(0, 1)) / 74
        y = (top + (bot - top) * v) * K
        x = (cx + w * v * math.sin(i * 2.39996 + r.uniform(-.4, .4)) * 0.96) * K
        c = np.array(COL[i % 5], np.float32) / 255
        R = 90
        x0, x1, y0, y1 = int(max(0, x - R)), int(min(W, x + R)), int(max(0, y - R)), int(min(H, y + R))
        d = (xx[y0:y1, x0:x1] - x) ** 2 + (yy[y0:y1, x0:x1] - y) ** 2
        glow[y0:y1, x0:x1] += (np.exp(-d / (2 * 30.0 ** 2)) * 0.30 + np.exp(-d / (2 * 10.0 ** 2)) * 0.55)[..., None] * c
        core[y0:y1, x0:x1] = np.maximum(core[y0:y1, x0:x1], np.clip(1.4 - d / 22.0, 0, 1)[..., None] * (0.35 * c + 0.65))
warm = np.exp(-((xx / K - 450) / 300) ** 2 - ((yy / K - 800) / 330) ** 2)[..., None] * np.array([0.02, 0.07, 0.15], np.float32)
n = np.maximum(n + glow * (0.25 + 1.2 * g) + warm * (0.4 + g), core)
cv2.imwrite(HERE + "/img/LR2n.jpg", np.clip(n * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
cv2.imwrite("/root/work/w9/s.jpg", cv2.resize(np.hstack([im, n * 255]).clip(0, 255).astype(np.uint8), None, fx=.42, fy=.42, interpolation=cv2.INTER_AREA))
