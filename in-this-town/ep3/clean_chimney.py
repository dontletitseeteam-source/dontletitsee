"""G_chimney2: paint out the model's stick 'fingers' (they read as tubes), keep the blank face in the flue, shade it.
python3 clean_chimney.py in.png out.png"""
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]); h, w = im.shape[:2]
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
face = ((xx - 0.505 * w) / (0.165 * w)) ** 2 + ((yy - 0.41 * h) / (0.165 * h)) ** 2 < 1.15
bright = (im.max(axis=2) > 110) & ~face
mask = cv2.dilate(bright.astype(np.uint8) * 255, np.ones((11, 11), np.uint8))
out = cv2.inpaint(im, mask, 15, cv2.INPAINT_TELEA).astype(np.float32)
# shade the face: light from below (the fireplace side), darker crown
g = np.clip(0.55 + 0.55 * (yy - 0.26 * h) / (0.30 * h), 0.5, 1.05)[..., None]
fm = cv2.GaussianBlur(face.astype(np.float32), (0, 0), 3)[..., None]
out = out * (1 - fm) + out * g * fm
cv2.imwrite(sys.argv[2], np.clip(out, 0, 255).astype(np.uint8))
