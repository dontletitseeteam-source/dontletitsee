import cv2
import numpy as np
import show as S
from engine25 import *


def make(D, C):
    """frame 1 at its best: the bright living room, THE THIRTY-SECOND standing centred with 32 on its page and its eyes in the binder holes; the kid in front"""
    S.C.update(C)
    P = C["SP"]
    cx, cy, z = P["hook"]
    M = S.matrix(*S.clampc(cx, cy, z), z)
    f = S.warp(S.pic("LR"), M)
    f, o = S.stand(f, M, 1.0, "c_hook", eyes=1.0, look_at=1.0)
    f = S.sat(f, *P["hookg"])
    k_ = P["kid"]
    f = S.kid(f, k_[0], k_[1] + 40, k_[2], 1.0, talk=False, mouth=0.55, lid=0.0, wide=0.6)

    def cw(c):
        text(c, "31 DAYS.", W / 2, 1330, 130, WHT)
        text(c, "OURS HAS 32.", W / 2, 1480, 124, RED)
        text(c, "IN THIS TOWN #17", W / 2, 1620, 76, YEL)
    cv2.imwrite(D + "cover.jpg", onframe(post(np.clip(f, 0, 255).astype(np.float32), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
