"""Take the blended tree apart again (body, left leg, right leg) for tree.py. Usage: python3 split_tree.py <work_dir>   (hi/T41.png or paint/T41.png)"""
import os, sys
import cv2
import numpy as np
w = sys.argv[1].rstrip("/") + "/"
HERE = os.path.dirname(os.path.abspath(__file__))
src = w + "hi/T41.png" if os.path.exists(w + "hi/T41.png") else w + "paint/T41.png"
im = cv2.imread(src).astype(np.float32)
P = cv2.imread(w + "paint/T41.png").astype(np.float32)
body = cv2.imread(w + "paint/T41_body.png", 0)
b = body.astype(np.float32) / 255
cv2.imwrite(HERE + "/masks/tree_body.png", np.dstack([im, body]).astype(np.uint8))
hid = cv2.GaussianBlur(cv2.dilate(b, np.ones((9, 9), np.uint8)), (0, 0), 3)[..., None]
for s in "LR":
    q = cv2.imread(w + f"paint/T41_leg{s}.png", -1).astype(np.float32)
    a = q[..., 3:] / 255
    own = np.where(a > 0.02, q[..., :3] / np.maximum(a, 0.02), 0)
    vis = (a[..., 0] > 0.95) & (hid[..., 0] < 0.02)
    col = own.copy()
    if vis.any():
        up = vis & (np.mgrid[0:im.shape[0], 0:im.shape[1]][0] < 1560)
        pb, pc = im[up], own[up]
        col = np.clip((own - pc.mean(0)) * np.clip(pb.std(0) / (pc.std(0) + 1e-3), 0.5, 1.5) + pb.mean(0), 0, 255)
    out = im * (1 - hid) + col * hid
    al = cv2.erode(q[..., 3], np.ones((3, 3), np.uint8))
    yy = np.mgrid[0:im.shape[0], 0:im.shape[1]][0]
    bark = np.clip((cv2.GaussianBlur(out, (0, 0), 1.0)[..., 2] - cv2.GaussianBlur(out, (0, 0), 1.0)[..., 0] + 2) / 10, 0, 1)  # the blend made the knees slimmer: drop the backdrop beside them
    ok = cv2.morphologyEx((bark > 0.5).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)).astype(np.float32)
    al = np.where(yy < 1600, al * np.clip(cv2.GaussianBlur(ok, (0, 0), 1.0) * 1.2 - 0.1, 0, 1), al)
    cv2.imwrite(HERE + f"/masks/tree_leg{s}.png", np.dstack([out, al]).clip(0, 255).astype(np.uint8))
print("from", src)
