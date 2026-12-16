"""KD: the kid (cut out of K_door) holding the SAME basement door the doll held (BD plate), black fingers coming round its edge.
Usage: python3 kid_door.py <work>"""
import sys
import cairocffi as cairo
import cv2
import numpy as np
from paint_doll import flesh, grip
w_ = sys.argv[1].rstrip("/") + "/"
im, bg = cv2.imread(w_ + "draft/K_door.png"), cv2.imread(w_ + "plates/BD_bg.png")
d = cv2.imread(w_ + "depth/K_door.png", 0).astype(np.float32) / 255
h, w = im.shape[:2]
X, Y = np.meshgrid(np.arange(w) / w, np.arange(h) / h)
gc = np.full((h, w), cv2.GC_BGD, np.uint8)
box = (X > 0.16) & (X < 0.83) & (Y > 0.135) & (Y < 0.985)
hs = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
red = ((hs[..., 0] < 6) | (hs[..., 0] > 174)) & (hs[..., 1] > 150) & (hs[..., 2] > 60)
gc[box] = cv2.GC_PR_BGD
gc[box & (d > np.quantile(d[(red & box)], 0.06) - 0.02) & (Y < 0.87)] = cv2.GC_PR_FGD
gc[box & red] = cv2.GC_FGD
far = box & (d < np.quantile(d[(red & box)], 0.03) - 0.05) & (Y < 0.87) & ~red
shoes = (Y > 0.885) & (Y < 0.978) & (((X > 0.285) & (X < 0.495)) | ((X > 0.57) & (X < 0.685)))
gc[shoes & (hs[..., 2] > 70) & ((hs[..., 1] < 70) | red)] = cv2.GC_FGD
cv2.grabCut(im, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
m = ((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)).astype(np.uint8)
m[far] = 0
low = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
m[Y > 0.87] = low[Y > 0.87]
cl = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
tor = (Y > 0.24) & (Y < 0.62) & (X > 0.37) & (X < 0.62)
m[tor] = cl[tor]
ff = m.copy()
cv2.floodFill(ff, None, (0, 0), 2)  # holes inside him (an eye!) belong to him
m[(ff == 0) & (Y < 0.40)] = 1
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
cv2.imwrite(w_ + "kid_cut.png", np.where(m[..., None] > 0, im, 128).astype(np.uint8))
a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.9)
S, CX, NX, FY, NY = 0.80, 0.50, 0.50, 0.97, 0.925
M = np.float32([[S, 0, (NX - CX * S) * w], [0, S, (NY - FY * S) * h]])
k, ka = cv2.warpAffine(im, M, (w, h), flags=cv2.INTER_AREA).astype(np.float32), cv2.warpAffine(a, M, (w, h))
f = bg.astype(np.float32)
lay = np.zeros((h, w, 4), np.uint8)  # fingers round the knob side and over the top of the door
sf = cairo.ImageSurface.create_for_data(memoryview(lay.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
c = cairo.Context(sf)
grip(c, w, h, [(0.760, 0.236, 0.640, 0.232), (0.760, 0.262, 0.622, 0.262), (0.760, 0.288, 0.628, 0.294), (0.760, 0.314, 0.650, 0.326)], 0.030)
grip(c, w, h, [(0.330, 0.128, 0.322, 0.190), (0.372, 0.128, 0.370, 0.203), (0.414, 0.128, 0.418, 0.200), (0.456, 0.128, 0.468, 0.184)], 0.030)
sf.flush()
ca = lay[..., 3:].astype(np.float32) / 255
sk = flesh(ca[..., 0], 74, (0.55, 0.76, 1.0), 0.014)
x0, y0, x1, y1 = 0.2905, 0.146, 0.738, 0.874
inside = ((X > x0) & (X < x1) & (Y > y0) & (Y < y1)).astype(np.float32)[..., None]
ca = ca * inside
cv2.imwrite(w_ + "plates/claws.png", np.dstack([np.clip(sk, 0, 255), ca * 255]).astype(np.uint8))
sh = cv2.GaussianBlur(np.roll(ca[..., 0], (6, -4), (0, 1)), (0, 0), 5)[..., None] * 0.5
f = f * (1 - sh) * (1 - ca) + sk * ca
sh = cv2.GaussianBlur(np.roll(ka, (14, 12), (0, 1)), (0, 0), 14)[..., None] * 0.5
f = f * (1 - sh) * (1 - ka[..., None]) + k * np.array([0.86, 0.95, 1.04], np.float32) * ka[..., None]
cv2.imwrite(w_ + "plates/KD_bg.png", f.clip(0, 255).astype(np.uint8))
