"""The kid at night: plain cloth over the picture the model printed on his hoodie.   python3 fix_night.py <t2i dir>"""
import os, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(sys.argv[1] + "/K_night.png")
h, w = im.shape[:2]
m = np.zeros((h, w), np.uint8)
cv2.fillPoly(m, [np.array([(285, 440), (318, 420), (330, 416), (372, 416), (440, 440), (452, 560), (446, 780), (462, 930), (262, 932), (262, 700), (268, 520)])], 255)
keep = np.zeros_like(m)
cv2.line(keep, (325, 415), (321, 520), 255, 12), cv2.line(keep, (375, 415), (368, 520), 255, 12)
s = 8
small = cv2.resize(im, (w // s, h // s), interpolation=cv2.INTER_AREA)
ms = cv2.dilate(cv2.resize(m, (w // s, h // s)), np.ones((3, 3), np.uint8))
f = cv2.resize(cv2.inpaint(small, (ms > 10).astype(np.uint8), 10, cv2.INPAINT_NS), (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32)
n = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 0.9) * 5
f = cv2.GaussianBlur(f, (0, 0), 34) + n[..., None] * np.array([0.3, 0.3, 1.0], np.float32)
a = np.clip(cv2.GaussianBlur(m, (0, 0), 5).astype(np.float32) - cv2.GaussianBlur(keep, (0, 0), 1.5), 0, 255)[..., None] / 255
o = np.clip(im * (1 - a) + f * a, 0, 255).astype(np.uint8)
cv2.imwrite(HERE + "/img/K_night.jpg", o, [cv2.IMWRITE_JPEG_QUALITY, 94])
