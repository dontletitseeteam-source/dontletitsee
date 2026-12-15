"""Street shot before they turn: the final 'faces' picture with eyes, smiles, noses and buttons painted out (so only the turn changes).
Usage: python3 back_heads.py <S_face.png> <out.jpg> <empty street plate>"""
import sys
import cv2
import numpy as np
im = cv2.imread(sys.argv[1])
h, w = im.shape[:2]
H = [(0.5, 0.651, 0.019), (0.36, 0.629, 0.029), (0.66, 0.629, 0.029), (0.17, 0.565, 0.061), (0.86, 0.554, 0.068)]
out = im.copy()
for x, y, r in H:
    R = r * w
    cx, cy = x * w, y * h
    rm = R * 0.74 / 0.56
    circles = [(cx, cy + R * 0.06, R * 0.90), (cx, cy + rm + 0.8 * R, rm * 0.86)]
    for q, (a, b, rad) in enumerate(circles):
        x0, x1, y0, y1 = int(a - rad * 1.2), int(a + rad * 1.2), int(b - rad * 1.2), int(b + rad * 1.2)
        x0, y0 = max(0, x0), max(0, y0)
        p = out[y0:y1, x0:x1]
        yy, xx = np.mgrid[0:p.shape[0], 0:p.shape[1]]
        d = np.hypot(xx + x0 - a, yy + y0 - b)
        inside = d < rad
        if q:
            inside &= np.abs(xx + x0 - a) < rad * 0.3
        g = p.astype(np.float32).mean(2)
        med = np.median(g[inside])
        orange = (p[..., 2].astype(int) - p[..., 0] > 12)
        m = (inside & ((g < med * 0.80) | orange)).astype(np.uint8)
        k = max(3, int(rad * 0.10)) | 1
        m = cv2.dilate(m, np.ones((k, k), np.uint8))
        s = cv2.inpaint(p, m, max(3, int(rad * 0.12)), cv2.INPAINT_TELEA)
        s = np.where(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.5)[..., None] > 0.05,
                     cv2.GaussianBlur(s, (0, 0), max(1.0, rad * 0.06)) + np.random.default_rng(1).normal(0, 2.0, p.shape), s)
        out[y0:y1, x0:x1] = np.clip(s, 0, 255).astype(np.uint8)
plate = cv2.resize(cv2.imread(sys.argv[3]), (w, h), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
# the three far ones wear hats the model added: cover head + hat with a clean snowball (copied from the near right one)
bx, by, br = H[4][0] * w, H[4][1] * h, H[4][2] * w * 1.06
ball = out[int(by - br * 1.15):int(by + br * 1.15), int(bx - br * 1.15):int(bx + br * 1.15)].copy()
for x, y, r in H[:3]:
    R, cx, cy = r * w, x * w, y * h
    m = np.zeros((h, w), np.uint8)
    cv2.rectangle(m, (int(cx - R * 2.0), int(cy - R * 2.4)), (int(cx + R * 2.0), int(cy - R * 0.2)), 1, -1)
    cv2.circle(m, (int(cx), int(cy)), int(R * 1.3), 1, -1)
    ma = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 4)[..., None]
    out = np.clip(out * (1 - ma) + plate * ma, 0, 255).astype(np.uint8)  # the empty street behind the hat
    S = int(R * 1.22 * 1.15 * 2)
    b = cv2.resize(ball, (S, S), interpolation=cv2.INTER_AREA).astype(np.float32)
    yy, xx = np.mgrid[0:S, 0:S] - S / 2 + 0.5
    a = np.clip((R * 1.04 - np.hypot(xx, yy)) / 1.5 + 0.5, 0, 1)[..., None]
    t = out[int(cy + R * 2.0):int(cy + R * 2.6), int(cx - R * .5):int(cx + R * .5)].reshape(-1, 3).mean(0) / ball[ball.shape[0] // 3:-ball.shape[0] // 3, ball.shape[1] // 3:-ball.shape[1] // 3].reshape(-1, 3).mean(0)
    oy, ox = int(cy - S / 2), int(cx - S / 2)
    out[oy:oy + S, ox:ox + S] = np.clip(out[oy:oy + S, ox:ox + S] * (1 - a) + b * t * a, 0, 255).astype(np.uint8)
cv2.imwrite(sys.argv[2], out, [cv2.IMWRITE_JPEG_QUALITY, 93])
