"""Gather the final pictures, masks and depth maps for build.py. Usage: python3 collect.py <work> <dst>   (work has draft/ paint/ hi/ depth/)"""
import os, sys
import cv2
import numpy as np
w, dst = sys.argv[1].rstrip("/") + "/", sys.argv[2].rstrip("/") + "/"
for d in ("img", "masks", "depth"):
    os.makedirs(dst + d, exist_ok=True)
first = lambda *a: next(p for p in a if os.path.exists(p))
I = {"H_bg": "draft/H_bg2", "Y_bg": "paint/Y_crowd_bg", "W_bg": "paint/W_ext_bg", "I_bg": "draft/W_int", "B_bg": "draft/B_bed", "N_no": "draft/N_no",
     "P_money": "draft/P_money", "D_trail": "draft/D_trail", "R_stairs": "draft/R_stairs", "T_bg": "draft/T_cup", "TW_bg": "draft/T_cup2"}
for k, s in I.items():
    cv2.imwrite(dst + f"img/{k}.jpg", cv2.imread(w + s + ".png"), [cv2.IMWRITE_JPEG_QUALITY, 93])
KEEP = {"H_hook": [(0.529, 0.452, 0.105, 0.062)]}
for k in ("H_hook", "H_arm", "S_back", "S_face", "Y_crowd", "W_ext", "I_win", "B_two", "T_cup", "T_win"):
    src = first(w + f"hi/{k}.png", w + f"paint/{k}.png")
    im = cv2.imread(src)
    for x, y, rx, ry in KEEP.get(k, []) if "/hi/" in src else []:  # the blend changed his expression: put the first face back
        o = cv2.resize(cv2.imread(w + f"paint/{k}.png"), im.shape[1::-1], interpolation=cv2.INTER_LANCZOS4)
        m = np.zeros(im.shape[:2], np.float32)
        h_, w_ = m.shape
        cv2.ellipse(m, (int(x * w_), int(y * h_)), (int(rx * w_), int(ry * h_)), 0, 0, 360, 1, -1)
        m = cv2.GaussianBlur(m, (0, 0), w_ * 0.008)[..., None]
        im = (im * (1 - m) + o * m).astype(np.uint8)
    cv2.imwrite(dst + f"img/{k}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 93])
    print(k, "final" if "/hi/" in src else "PAINT ONLY")
M = {"H_snow": "H_hook_snow", "H_kid": "H_hook_kid", "H_reach": "H_arm_reach", "S_snow": "S_face_snow", "Y_snow0": "Y_crowd_snow0", "Y_snow1": "Y_crowd_snow1",
     "Y_snow2": "Y_crowd_snow", "W_snow": "W_ext_snow", "I_snow": "I_win_snow", "I_kid": "I_win_kid", "B_snow": "B_two_snow", "B_kid": "B_two_kid",
     "T_snow": "T_cup_snow", "T_kid": "T_cup_kid", "TW_snow": "T_win_snow", "TW_kid": "T_win_kid"}
for k, s in M.items():
    cv2.imwrite(dst + f"masks/{k}.png", cv2.imread(w + f"paint/{s}.png", 0))
for k, s in {"N_no": "N_no", "P_money": "P_money", "D_trail": "D_trail", "R_stairs": "R_stairs"}.items():
    cv2.imwrite(dst + f"depth/{k}.png", cv2.imread(w + f"depth/{s}.png", 0))
import subprocess
if os.path.exists(w + "hi/S_face.png"):
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "back_heads.py"), w + "hi/S_face.png", dst + "img/S_back.jpg", w + "paint/S_back_bg.png"], check=True)
