import cv2
import numpy as np
import show as S
from engine25 import *


def make(D, C):
    S.C.update(C)
    P = C["SP"]
    M = S.matrix(*S.clampc(0.53, 0.53, 0.98), 0.98)
    f = S.warp(S.pic("LR2"), M)
    f = S.allbox(f, M, which=(0, 1))
    th = S.thing()
    th.tear = dict(open_=1.25, look=(-0.35, 0.35), lid=0.0, pupil=0.7)
    f, _ = S.stand(f, M, th, *P["thing"], nod=-0.022, lean=-0.03)
    th.tear = None
    f = S.allbox(f, M, which=(2, 3))
    f = S.day(f)
    f = S.kid(f, P["kid"][0], P["kid"][1], P["kid"][2], 1.0, talk=False, mouth=0.55, lid=0.0, wide=0.6)

    def cw(c):
        text(c, "DON'T OPEN IT.", W / 2, 1400, 150, RED)
        text(c, "IN THIS TOWN #9", W / 2, 1540, 80, WHT)
    cv2.imwrite(D + "cover.jpg", onframe(post(np.clip(f, 0, 255).astype(np.float32), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
