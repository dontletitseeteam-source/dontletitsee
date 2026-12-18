import cv2
import numpy as np
import show as S
from engine25 import *


def make(D, C):
    S.C.update(C)
    P = C["SP"]
    f, M = S.row(1.0, 0.5, 0.60, 1.08, a=0.0, tk=dict(sway=0.0, mouth=0.9, eyes=1.0, look=(0.0, 0.25), pupil=0.8, head_ang=-0.08))
    f = S.night(f, P["hookgrade"])
    f = S.kid(f, P["kid"][0] + 30, P["kid"][1] + 190, P["kid"][2], 1.0, talk=False, mouth=0.55, lid=0.0, wide=0.6)

    def cw(c):
        text(c, "DON'T OPEN THE DOOR.", W / 2, 1270, 120, RED)
        text(c, "IN THIS TOWN #10", W / 2, 1395, 80, WHT)
    cv2.imwrite(D + "cover.jpg", onframe(post(np.clip(f, 0, 255).astype(np.float32), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
