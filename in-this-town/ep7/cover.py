import cv2
import numpy as np
import stream as S
from engine25 import *


def make(D, C):
    S.C.update(C)
    M = S.matrix(*S.clampc(0.50, 0.5833, 1.0), 1.0)
    f = S.dusk(S.warp(S.pic("T_row"), M))
    f = S.forty_one(f, M, 0.64, 0.715, 0.53, 1.3, grade=S.TG, eyes=1.0, look=(-0.2, 0.1), twinkle=0.0, lean=-0.05)
    f = S.milo(f, "C_scared", 300, 1600, 0.86, 1.0, 0.0, S.LOT, talk=False, mouth=0.6, lid=0.0, wide=0.6)
    f = S.snowfall(f, 1.0, 0.45, 12)

    def cw(c):
        S.ui.live(c, 0.0, 41000)
        text(c, "41 HAS LEGS.", W / 2, 1390, 150, RED)
        text(c, "IN THIS TOWN #7", W / 2, 1530, 80, WHT)
    cv2.imwrite(D + "cover.jpg", onframe(post(S.lens(np.clip(f, 0, 255).astype(np.float32)), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
