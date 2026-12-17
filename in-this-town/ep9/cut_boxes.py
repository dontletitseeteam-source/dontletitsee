"""Two whole gift boxes out of the generated stack -> four different presents (recoloured, mirrored): masks/box0..3.png.   python3 cut_boxes.py <GB.png>"""
import os, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(sys.argv[1])
hs = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
H, S, V = hs[..., 0], hs[..., 1], hs[..., 2]
gold, green, pink = (H > 8) & (H < 30) & (S > 70), (H > 62) & (H < 88) & (S > 70), ((H > 165) | (H < 4)) & (S > 60)


def cut(poly, keep, fill):
    m = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array(poly, np.int32)], 1)
    k = (m & keep.astype(np.uint8)).astype(np.uint8)
    k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    f = np.zeros_like(k)
    cv2.fillPoly(f, [np.array(fill, np.int32)], 1)
    k |= f
    n, lab, st, _ = cv2.connectedComponentsWithStats(k)
    k = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.float32)
    k = np.clip(cv2.GaussianBlur(cv2.erode(k, np.ones((3, 3))), (0, 0), 1.0), 0, 1)
    ys, xs = np.where(k > 0.02)
    return np.dstack([im, (k * 255).astype(np.uint8)])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


yy = np.mgrid[0:im.shape[0], 0:im.shape[1]][0]
A = cut([(150, 170), (520, 170), (520, 360), (500, 497), (368, 499), (300, 506), (196, 518), (150, 400)], (green | gold) & (yy < 330), [(195, 335), (300, 292), (500, 303), (498, 352), (494, 489), (370, 495), (301, 503), (203, 511), (199, 378), (190, 380)])
B = cut([(342, 890), (378, 890), (375, 800), (640, 800), (640, 905), (662, 905), (662, 995), (652, 1000), (652, 1215), (382, 1222), (345, 1170)], gold & (yy < 905), [(346, 905), (385, 903), (655, 918), (654, 988), (647, 1207), (388, 1214), (355, 1164), (354, 985)])


def tone(q, mask_h, hue, sat=1.0, val=1.0):
    """only the cardboard changes colour, the gold ribbon stays"""
    h = cv2.cvtColor(q[..., :3], cv2.COLOR_BGR2HSV).astype(np.float32)
    g = ((h[..., 0] > 8) & (h[..., 0] < 32) & (h[..., 1] > 60)).astype(np.float32)
    g = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    g[:int(0.30 * g.shape[0])] = 1
    g = cv2.GaussianBlur(g, (0, 0), 1.0)[..., None]
    n = h.copy()
    n[..., 0], n[..., 1], n[..., 2] = hue, np.clip(n[..., 1] * sat, 0, 255), np.clip(n[..., 2] * val, 0, 255)
    n = cv2.cvtColor(n.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    o = q.copy()
    o[..., :3] = (q[..., :3] * g + n * (1 - g)).clip(0, 255).astype(np.uint8)
    return o


out = [tone(A, 0, 178, 1.15, 1.15), tone(B, 0, 74, 1.5, 0.80)[:, ::-1], B, tone(A, 0, 135, 0.75, 1.15)[:, ::-1]]
for i, q in enumerate(out):
    cv2.imwrite(HERE + f"/masks/box{i}.png", q)
h = max(q.shape[0] for q in out)
sh = np.full((h + 20, sum(q.shape[1] + 20 for q in out), 3), 200, np.uint8)
x = 10
for q in out:
    a = q[..., 3:] / 255
    sh[10 + h - q.shape[0]:10 + h, x:x + q.shape[1]] = (sh[10 + h - q.shape[0]:10 + h, x:x + q.shape[1]] * (1 - a) + q[..., :3] * a).astype(np.uint8)
    x += q.shape[1] + 20
cv2.imwrite("/root/work/w9/s.jpg", sh)
