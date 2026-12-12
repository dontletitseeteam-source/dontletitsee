"""B_bed -> B_bed_blocked: the moonlit window filled by the snowman's head pressed to the glass (painted, only where the
glass is: blue pixels inside the window box, never over the kid's red hood). Usage: python3 bed_blocked.py <B_bed.png> <out.png>"""
import subprocess
import sys

import cv2
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
tmp = dst + ".paint.png"
subprocess.run([sys.executable, "paint_snowman.py", src, tmp, "head", "0.745", "0.20", "0.33", "0.06"], check=True)
a = cv2.imread(src).astype(np.float32)
p = cv2.imread(tmp).astype(np.float32)
h, w = a.shape[:2]
box = np.zeros((h, w), np.float32)
box[0:int(0.348 * h), int(0.565 * w):int(0.915 * w)] = 1
glass = (((a[..., 0] - a[..., 2]) > 25) | (a.min(axis=2) > 150)).astype(np.float32)  # BGR: blue sky / glass / the moon, not the red hood or the wood frame
m = cv2.GaussianBlur(box * glass, (0, 0), 1.5)[..., None]
night = p * np.array([0.62, 0.52, 0.46], np.float32)  # the head in moonlight, dim and cold
out = a * (1 - m) + night * m
cv2.imwrite(dst, np.clip(out, 0, 255).astype(np.uint8))
