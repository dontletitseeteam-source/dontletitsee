import cv2
import numpy as np
import show as S
from engine25 import *


def make(D, C):
    """the thing with its camera, whole, taller than the tree, behind the kid"""
    S.C.update(C)
    P = C["SP"]
    M = S.matrix(*S.clampc(*P["cover"][:3]), P["cover"][2])
    f = S.warp(S.pic("LR"), M)
    f, _ = S.big(f, M, *P["thing"], cam="low", head_ang=0.10, armL=None)
    f = S.family(f, M, 0.0, ("D_full", "M_full", "S_full"), pos=P["fam_hook"])
    f = S.day(f)
    f = S.kid(f, P["kid"][0], P["kid"][1] + 60, P["kid"][2], 1.0, talk=False, mouth=0.55, lid=0.0, wide=0.6)

    def cw(c):
        text(c, "WHO TOOK IT?", W / 2, 1400, 150, RED)
        text(c, "IN THIS TOWN #13", W / 2, 1540, 80, WHT)
    cv2.imwrite(D + "cover.jpg", onframe(post(np.clip(f, 0, 255).astype(np.float32), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
