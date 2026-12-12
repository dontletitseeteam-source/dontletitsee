"""Paint the snowman's head (with its red hat) BEHIND a window: only where the picture shows glass (blue night sky, snow,
the moon), inside a box, so the frames, curtains, lamps and people stay in front. Then dim it to the scene's light.
Usage: python3 behind_glass.py <in.png> <out.png> <cx> <cy> <r> <x0> <y0> <x1> <y1> <dim_b> <dim_g> <dim_r> [hat] [mode]
mode 'night' (glass = blue or bright pixels) or 'day' (glass = bright, low-saturation pixels: snow and sky)"""
import subprocess
import sys

import cv2
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
cx, cy, r, x0, y0, x1, y1, db, dg, dr = (float(x) for x in sys.argv[3:13])
hat = sys.argv[13] if len(sys.argv) > 13 else "1"
mode = sys.argv[14] if len(sys.argv) > 14 else "night"
tmp = dst + ".paint.png"
subprocess.run([sys.executable, "paint_snowman.py", src, tmp, "head", str(cx), str(cy), str(r), "0.0", hat], check=True)
a = cv2.imread(src).astype(np.float32)
p = cv2.imread(tmp).astype(np.float32)
h, w = a.shape[:2]
box = np.zeros((h, w), np.float32)
box[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 1
hsv = cv2.cvtColor(a.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
if mode == "night":
    glass = ((a[..., 0] - a[..., 2]) > 18) | (a.min(axis=2) > 150)
else:
    glass = (hsv[..., 2] > 95) & (hsv[..., 1] < 70)  # sky, snow, bare branches; not hair (dark) or the wood frame (saturated)
glass = cv2.morphologyEx(glass.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(np.float32)
m = cv2.GaussianBlur(box * glass, (0, 0), 1.2)[..., None]
if mode == "night":  # moonlight: colours drain (the red hat goes maroon-grey)
    grey = p.mean(axis=2, keepdims=True)
    p = p * 0.45 + grey * 0.55
painted = p * np.array([db, dg, dr], np.float32)
out = a * (1 - m) + painted * m
cv2.imwrite(dst, np.clip(out, 0, 255).astype(np.uint8))
