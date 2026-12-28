import cv2
import numpy as np
import show as S
from engine25 import *


def make(D, C):
    """frame 1 at its best: the bright living room with the New Year's balloons, THE EXTRA SECOND standing centred, eyes on us, its blower out; the kid in front"""
    S.C.update(C)
    P = C["SP"]
    cx, cy, z = P["hook"]
    M = S.matrix(*S.clampc(cx, cy, z), z)
    f = S.warp(S.pic("LR"), M)
    f = S.decor(f, M, 1.0)
    f, o = S.stand(f, M, 1.0, "c_hook", eyes=1.0, look_at=1.0, look=(0.0, 0.25), grade=P["itg"], mouth=0.8)
    f = S.sat(f, *P["hookg"])
    k_ = P["kid"]
    f = S.kid(f, k_[0], k_[1] + 40, k_[2], 1.0, talk=False, mouth=0.55, lid=0.0, wide=0.6)

    def cw(c):
        text(c, "NEVER WATCH YOUR", W / 2, 1330, 108, WHT)
        text(c, "MIDNIGHT VIDEO BACK", W / 2, 1470, 104, RED)
        text(c, "IN THIS TOWN #20", W / 2, 1610, 76, YEL)
    cv2.imwrite(D + "cover.jpg", onframe(post(np.clip(f, 0, 255).astype(np.float32), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
