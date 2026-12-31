import cv2
import numpy as np
import show as S
from engine25 import *


def make(D, C):
    """frame 1 at its best: the bright gym, THE LAST RUNNER standing whole in the middle, bib 10, eyes on us; Dad by the treadmills (no kid: his face would sit under the words)"""
    S.C.update(C)
    P = C["SP"]
    cx, cy, z = P["hook"]
    M = S.matrix(*S.clampc(cx, cy, z), z)
    f = S.warp(S.gymm(), M)
    f = S.people(f, M, "fam_hook", S.DAY, 1.0)
    f, o = S.it_gym(f, M, 1.0, "c_hook", eyes=1.0, look_at=1.0, look=(0.0, 0.25), mouth=0.0)
    f = S.bibon(f, o)
    f = S.sat(f, *P["hookg"])

    def cw(c):
        text(c, "NEVER RUN ON", W / 2, 1440, 116, WHT)
        text(c, "THE LAST TREADMILL", W / 2, 1580, 96, RED)
        text(c, "IN THIS TOWN #23", W / 2, 1720, 76, YEL)
    cv2.imwrite(D + "cover.jpg", onframe(post(np.clip(f, 0, 255).astype(np.float32), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
