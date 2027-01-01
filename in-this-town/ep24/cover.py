import cv2
import numpy as np
import show as S
from engine25 import *


def make(D, C):
    """frame 1 at its best: the bright golden yard, THE ELEVENTH STRING standing whole in the middle, eyes lit, the roof lights on; Dad in the
    yard (no kid: his face would sit under the words)"""
    S.C.update(C)
    P = C["SP"]
    cx, cy, z = P["hook"]
    M = S.matrix(*S.clampc(cx, cy, z), z)
    f = S.warp(S.yardp(), M)
    f = S.eaves(f, M, 1.0, 1.0, 0.25, tw=0.3)
    X, Y, h = S.feet(M, P["c_hook"])
    f = S.shadow(f, X, Y, 0.16 * h, 0.018 * h, 0.35)
    f, o = S.itdraw(f, X, Y, h, 1.0, 0.0, P["dayglow"], eyes=1.0, look_at=1.0, look=(0.0, 0.25), mouth=0.0)
    f = S.people(f, M, "fam_hook", S.DAY, 1.0, spots={"D_full": P["fam_hook"]["D_full"]})
    f = S.sat(f, *P["hookg"])

    def cw(c):
        text(c, "NEVER TAKE THE LIGHTS", W / 2, 1440, 96, WHT)
        text(c, "DOWN AFTER DARK", W / 2, 1570, 110, RED)
        text(c, "IN THIS TOWN #24", W / 2, 1710, 76, YEL)
    cv2.imwrite(D + "cover.jpg", onframe(post(np.clip(f, 0, 255).astype(np.float32), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
