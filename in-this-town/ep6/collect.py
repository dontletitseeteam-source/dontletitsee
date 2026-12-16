"""Gather the final pictures, part masks and depth maps for build.py. Usage: python3 collect.py <work> <dst>   (work has draft/ plates/ paint/ hi/ depth/)"""
import glob, json, os, shutil, sys
import cv2
import numpy as np
w, dst = sys.argv[1].rstrip("/") + "/", sys.argv[2].rstrip("/") + "/"
for d in ("img", "masks", "depth"):
    os.makedirs(dst + d, exist_ok=True)
Q = [cv2.IMWRITE_JPEG_QUALITY, 93]
SC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "scenes.json")))
KEEP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "keep.json")))  # faces the blend changed: put the first one back
for k, sp in SC.items():
    if not os.path.exists(w + f"paint/{k}.png"):
        continue
    done = os.path.exists(w + f"hi/{k}.png")
    im = cv2.imread(w + (f"hi/{k}.png" if done else f"paint/{k}.png"))
    if done:
        for x, y, rx, ry in KEEP.get(k, []):
            o = cv2.resize(cv2.imread(w + f"paint/{k}.png"), im.shape[1::-1], interpolation=cv2.INTER_LANCZOS4)
            m = np.zeros(im.shape[:2], np.float32)
            h_, w_ = m.shape
            cv2.ellipse(m, (int(x * w_), int(y * h_)), (int(rx * w_), int(ry * h_)), 0, 0, 360, 1, -1)
            m = cv2.GaussianBlur(m, (0, 0), w_ * 0.008)[..., None]
            im = (im * (1 - m) + o * m).astype(np.uint8)
    cv2.imwrite(dst + f"img/{k}.jpg", im, Q)
    print(k, "final" if done else "PAINT ONLY")
    if sp.get("dolls"):
        cv2.imwrite(dst + f"img/{k}_bg.jpg", cv2.imread(w + f"paint/{k}_bg.png"), Q)
        for f in glob.glob(w + f"paint/{k}_*.png"):
            n = os.path.basename(f)
            if not n.endswith(("_bg.png", "_doll.png")):
                shutil.copy(f, dst + "masks/" + n)
if os.path.exists(w + "plates/M_mom.png"):
    cv2.imwrite(dst + "img/M_bg.jpg", cv2.imread(w + "draft/M_bg.png"), Q)
    cv2.imwrite(dst + "depth/M_bg.png", cv2.imread(w + "depth/M_bg.png", 0))
cv2.imwrite(dst + "img/BD_bg.jpg", cv2.imread(w + "plates/BD_bg.png"), Q)
shutil.copy(w + "plates/claws.png", dst + "masks/claws.png")
for k in ("K_toy", "K_tape", "K_scared", "K_sorry", "K_bed"):
    p = next((q for q in (w + f"plates/{k}.png", w + f"draft/{k}.png") if os.path.exists(q)), None)
    if p:
        cv2.imwrite(dst + f"img/{k}.jpg", cv2.imread(p), Q)
        if os.path.exists(w + f"depth/{k}.png"):
            cv2.imwrite(dst + f"depth/{k}.png", cv2.imread(w + f"depth/{k}.png", 0))
