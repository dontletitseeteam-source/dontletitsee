"""The img2img blend made real paper of our painting, but it smooths the face under the paper: put part of the painted face (eye hollows, nose, mouth) back, and the painted bow.
python3 mix_wrap.py <painted dir> <blended dir> <two|head>  -> img/W_<n>.jpg"""
import json, os, sys
import cv2
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
a, b, n = sys.argv[1:4]
p, q = cv2.imread(f"{a}/W_{n}.png").astype(np.float32), cv2.imread(f"{b}/W_{n}.png").astype(np.float32)
J = json.load(open(f"{a}/W_{n}.json"))
h, w = p.shape[:2]
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
m = np.zeros((h, w), np.float32)
for j in J.values():
    S = j["S"]
    u, v = (xx - j["cx"]) / S, (yy - j["top"]) / S
    m = np.maximum(m, 0.55 * np.exp(-(u / 0.055) ** 4 - ((v - 0.085) / 0.055) ** 4))
    m = np.maximum(m, 0.60 * np.clip((0.018 - v) / 0.015, 0, 1) * (np.abs(u) < 0.12))  # bow
m = cv2.GaussianBlur(m, (0, 0), 4)[..., None]
o = q * (1 - m) + p * 1.02 * m
cv2.imwrite(f"{HERE}/img/W_{n}.jpg", np.clip(o, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
