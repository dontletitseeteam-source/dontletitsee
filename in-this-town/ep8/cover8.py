"""Cover: the morning lot, forty-one whole behind, forty-two (Milo) in his hat, talking; the title in the 3:4 grid crop."""
import cv2
import numpy as np
import show as V
S = V.S
from engine25 import *


def make(D, C):
    V.C.update(C)
    M = S.matrix(*S.clampc(0.52, 0.60, 1.08), 1.0)
    f = V.morn(M)
    f = V.big(f, M, 1.3, eyes=1.0, look=(-0.3, 0.3), lean=-0.06)
    f = V.little(f, M, *V.G42, 1.0, mo=0.7, eyes=1.0, look=(0.0, 0.1), lid=0.0)
    f = S.snowfall(f, 1.0, 0.2, 8)

    def cw(c):
        S.ui.live(c, 0.0, 143000, True, V.TITLE)
        text(c, "THAT'S MILO.", W / 2, 1390, 150, RED)
        text(c, "IN THIS TOWN #8", W / 2, 1530, 80, WHT)
    cv2.imwrite(D + "cover.jpg", onframe(post(S.lens(np.clip(f, 0, 255).astype(np.float32)), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
