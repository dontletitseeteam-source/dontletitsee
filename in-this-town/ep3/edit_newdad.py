"""Reveal frame prep: paint the model's ordinary man into our thing (long smooth blank white face, grey skin) before an
img2img pass that blends it in. python3 edit_newdad.py in.png out.png cx cy ax ay"""
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]).astype(np.float32)
cx, cy, ax, ay = (int(v) for v in sys.argv[3:7])
h, w = im.shape[:2]
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
d = ((xx - cx) / ax) ** 2 + ((yy - cy) / ay) ** 2
m = np.clip((1.0 - d) / 0.08, 0, 1)[..., None]
shade = 205 + 35 * np.clip(1 - ((xx - cx + 0.35 * ax) / ax) ** 2 - ((yy - cy + 0.3 * ay) / ay) ** 2, 0, 1)  # soft top-left light
face = np.dstack([shade + 4, shade, shade - 4])
im = im * (1 - m) + face * m
# grey the visible skin (hands) a little: warm skin tones -> cold grey
b, g, r = im[..., 0], im[..., 1], im[..., 2]
skin = np.clip(((r - b) - 25) / 40, 0, 1) * np.clip((r - 90) / 60, 0, 1) * (yy > cy + ay)
skin = cv2.GaussianBlur(skin, (0, 0), 3)[..., None]
grey = im.mean(axis=2, keepdims=True) * np.array([1.02, 1.0, 0.97])
im = im * (1 - 0.7 * skin) + grey * 0.7 * skin
cv2.imwrite(sys.argv[2], np.clip(im, 0, 255).astype(np.uint8))
