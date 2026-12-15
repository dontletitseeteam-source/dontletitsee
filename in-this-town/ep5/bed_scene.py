"""The reveal: move the kid to the left half of his bed and put the snowman under the blanket on the right half.
python3 bed_scene.py <plates/B_bed.png> <out_dir>  -> B_two.png (img2img input), B_two_snow.png (alpha), B_two_kid.png"""
import math, sys
import cairocffi as cairo
import cv2
import numpy as np
from paint_snowman import ball, beanie, coal, face, scarf, texture
from scene import twig_hand
im = cv2.imread(sys.argv[1])
out = sys.argv[2].rstrip("/") + "/"
h, w = im.shape[:2]
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
yy, xx = np.mgrid[0:h, 0:w]
red = ((hsv[..., 0] < 8) | (hsv[..., 0] > 172)) & (hsv[..., 1] > 120) & (hsv[..., 2] > 60) & (yy > 505) & (yy < 908) & (xx > 240) & (xx < 528)
hair = (im.max(2) < 62) & (((xx - 372) / 108.0) ** 2 + ((yy - 400) / 92.0) ** 2 < 1)
skin = (((xx - 378) / 72.0) ** 2 + ((yy - 468) / 66.0) ** 2 < 1)
neck = (xx > 340) & (xx < 452) & (yy > 500) & (yy < 640)
kid = (red | hair | skin | neck).astype(np.uint8)
kid = cv2.morphologyEx(kid, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(kid)
kid = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
cs, _ = cv2.findContours(kid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
cv2.drawContours(kid, cs, -1, 1, -1)
ka = cv2.GaussianBlur(kid.astype(np.float32), (0, 0), 1.0)
edge = 884 + 9 * np.sin(xx / 47.0) + 5 * np.sin(xx / 19.0 + 1) - 14 * np.exp(-((xx - 170) / 60.0) ** 2)  # the fold of the blanket over both of them
bl = np.clip((yy - edge) / 3.0, 0, 1).astype(np.float32)
DX = int(sys.argv[3]) if len(sys.argv) > 3 else -104
M = np.float32([[1, 0, DX], [0, 1, 6]])
kidim, ks = cv2.warpAffine(im, M, (w, h)), cv2.warpAffine(ka, M, (w, h)) * (1 - bl)
base = im.astype(np.float32)
hole = cv2.dilate(kid, np.ones((9, 9), np.uint8))
hole[899:] = 0
fill = cv2.inpaint(im, hole, 9, cv2.INPAINT_TELEA).astype(np.float32)
ha = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 2)[..., None]
base = base * (1 - ha) + fill * ha
layer = np.zeros((h, w, 4), np.uint8)
surf = cairo.ImageSurface.create_for_data(memoryview(layer.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
c = cairo.Context(surf)
amb, sun = (0.70, 0.76, 0.88), (0.35, -0.55)
X = 500
ball(c, X + 6, 925, 148, sun=sun, ambient=amb)
ball(c, X + 2, 722, 118, sun=sun, ambient=amb)
for k in range(3):
    coal(c, X - 2, 668 + k * 46, 8.5)
hx, hy, hr = X - 4, 508, 92
c.save(), c.translate(hx, hy), c.rotate(-0.10), c.translate(-hx, -hy)
ball(c, hx, hy, hr, sun=sun, ambient=amb)
c.save(), c.arc(hx, hy, hr, 0, 2 * math.pi), c.clip()
face(c, hx - hr * 0.12, hy, hr * 0.98)  # looking at him
c.restore()
scarf(c, hx, hy + hr * 0.93, hr * 1.05), beanie(c, hx, hy, hr), c.restore()
surf.flush()
al = layer[..., 3:].astype(np.float32) / 255 * (1 - bl[..., None])
col = np.clip(texture(layer[..., :3].astype(np.float32) / np.maximum(layer[..., 3:] / 255.0, 1e-3), al[..., 0]) * 0.93, 0, 255)
sh = cv2.GaussianBlur(np.roll(al[..., 0], (8, 10), (0, 1)), (0, 0), 14)[..., None] * 0.45 * (1 - bl[..., None] * 0.6)
res = base * (1 - sh)
res = res * (1 - al) + col * al
shk = cv2.GaussianBlur(np.roll(ks, (6, 8), (0, 1)), (0, 0), 9)[..., None] * 0.35
res = res * (1 - shk)
fold = np.clip(1 - np.abs(yy - edge - 2) / 12, 0, 1)[..., None] * ((xx > 130) & (xx < 660))[..., None] * 0.35  # soft shadow at the fold
res = res * (1 - ks[..., None]) + kidim * ks[..., None]
res = res * (1 - fold)
l2 = np.zeros((h, w, 4), np.uint8)  # its stick arm around him
s2 = cairo.ImageSurface.create_for_data(memoryview(l2.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
twig_hand(cairo.Context(s2), 440, 660, 262, 742, 13, 1.1, elbow=(352, 742))
s2.flush()
a2 = l2[..., 3:].astype(np.float32) / 255
res = res * (1 - cv2.GaussianBlur(np.roll(a2[..., 0], (7, 5), (0, 1)), (0, 0), 4)[..., None] * 0.4)
res = res * (1 - a2) + l2[..., :3].astype(np.float32) / np.maximum(a2, 1e-3) * a2
cv2.imwrite(out + "B_two.png", np.clip(res, 0, 255).astype(np.uint8))
cv2.imwrite(out + "B_two_snow.png", (al[..., 0] * (1 - ks) * 255).astype(np.uint8))
cv2.imwrite(out + "B_two_kid.png", (ks * 255).astype(np.uint8))
