import cv2
import numpy as np
import show as S
from engine25 import *


def make(D, C):
    """frame 1 at its best: the bright classroom, THE NEW KID standing whole in the centre aisle with its hand up, eyes on us; the kid in front"""
    S.C.update(C)
    P = C["SP"]
    cx, cy, z = P["hook"]
    M = S.matrix(*S.clampc(cx, cy, z), z)
    f = S.warp(S.classm(), M)
    f, o = S.it_hook(f, M, 1.0, "c_hook", 1.0, eyes=1.0, look_at=1.0, look=(0.0, 0.25), mouth=0.0)
    f = S.sat(f, *P["hookg"])
    k_ = P["kid"]
    f = S.kid(f, k_[0], k_[1] + 40, k_[2], 1.0, talk=False, mouth=0.55, lid=0.0, wide=0.6)

    def cw(c):
        text(c, "NEVER ANSWER", W / 2, 1330, 116, WHT)
        text(c, "ROLL CALL FOR A FRIEND", W / 2, 1470, 92, RED)
        text(c, "IN THIS TOWN #22", W / 2, 1610, 76, YEL)
    cv2.imwrite(D + "cover.jpg", onframe(post(np.clip(f, 0, 255).astype(np.float32), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
