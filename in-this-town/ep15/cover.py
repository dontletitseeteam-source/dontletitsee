import cv2
import numpy as np
import show as S
from engine25 import *


def make(D, C):
    """frame 1 at its best: four normal boxes on the garage floor, ONE far taller standing among them, its eyes glinting; the kid in front"""
    S.C.update(C)
    P = C["SP"]
    cx, cy, z = P["hook"]
    M = S.matrix(*S.clampc(cx, cy, z), z)
    f = S.warp(S.pic("GAR"), M)
    cyv = P["c_hook"][1]
    f = S.boxes(f, M, "boxes", front=False, cy=cyv)
    f, _ = S.big(f, M, *P["c_hook"], eyes=1.0, flap=0.45, t=1.0, look=(-0.4, 0.2))
    f = S.boxes(f, M, "boxes", front=True, cy=cyv)
    f = S.warm(f)
    k_ = P["kid"]
    f = S.kid(f, k_[0], k_[1] + 40, k_[2], 1.0, talk=False, mouth=0.55, lid=0.0, wide=0.6)

    def cw(c):
        text(c, "4 BOXES.", W / 2, 1330, 130, WHT)
        text(c, "THIS MORNING: 5.", W / 2, 1480, 130, RED)
        text(c, "IN THIS TOWN #15", W / 2, 1620, 76, YEL)
    cv2.imwrite(D + "cover.jpg", onframe(post(np.clip(f, 0, 255).astype(np.float32), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
