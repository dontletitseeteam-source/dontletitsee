import cv2
import numpy as np
import show as S
from engine25 import *


def make(D, C):
    """the cover: the yard at dusk, the four flat on the snow, THE STANDER standing alone in the middle with its eyes alive"""
    S.C.update(C)
    SP = S.C["SP"]
    M = S.fixed(SP["coverc"])
    us = {n: 1.0 for n in S.ROW}
    o = {}
    f = S.yard(1.0, M, us, dict(head_ang=0.10, eyes=1.0, mouth=0.85, look=(0.0, 0.25), armL=0.16, armR=-0.16, breath=0.6), out=o)

    def cw(c):
        S.ui.live(c, 0.0, 42000, title="DEX UNPLUGS THE STREET")
        text(c, "ONE DIDN'T GO DOWN.", W / 2, 1390, 120, RED)
        text(c, "IN THIS TOWN #12", W / 2, 1530, 80, WHT)
    cv2.imwrite(D + "cover.jpg", onframe(post(S.lens(np.clip(f, 0, 255).astype(np.float32)), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
