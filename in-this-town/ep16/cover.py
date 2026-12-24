import cv2
import numpy as np
import show as S
from engine25 import *


def make(D, C):
    """frame 1 at its best: the set table, the tall guest at the head with its lid lifted a crack (eyes peeking), fork and knife up; the kid in front"""
    S.C.update(C)
    P = C["SP"]
    cx, cy, z = P["hook"]
    M = S.matrix(*S.clampc(cx, cy, z), z)
    base = S.warp(S.pic("DIN"), M)
    f, o = S.seated(base.copy(), M, 1.0, *P["c_head"], lid=0.22, look_at=1.0, breath=0.5)
    f = S.occlude(f, base, M)
    f = S.sat(f, *P["hookg"])
    k_ = P["kid"]
    f = S.kid(f, k_[0], k_[1] + 40, k_[2], 1.0, talk=False, mouth=0.55, lid=0.0, wide=0.6)

    def cw(c):
        text(c, "4 OF US.", W / 2, 1330, 130, WHT)
        text(c, "5 PLATES.", W / 2, 1480, 130, RED)
        text(c, "IN THIS TOWN #16", W / 2, 1620, 76, YEL)
    cv2.imwrite(D + "cover.jpg", onframe(post(np.clip(f, 0, 255).astype(np.float32), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
