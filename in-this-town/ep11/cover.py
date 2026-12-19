import cv2
import numpy as np
import show as S
from engine25 import *


def make(D, C):
    S.C.update(C)
    SP = S.C["SP"]
    M = S.matrix(*S.clampc(SP["nightc"][0], SP["nightc"][1], SP["nightc"][2]), SP["nightc"][2])
    f = S.warp(S.room(0.0, 0.0), M)
    gx, gy, ht = SP["stand"]
    o = {}
    f = S.sweep_at(f, M, gx, gy, ht, 1.0, lean=0.05, head_ang=0.12, eyes=1.0, armL=-0.15, armR=0.25, stretch=1.25, grade=(1.0, 1.0, 1.06), out=o)
    f = S.nightg(f, M, 1.0, 0.75)
    f = S.ember_glow(f, o, 1.0)

    def cw(c):
        S.ui.live(c, 0.0, 42000, title="PIP'S COOKIE CAM")
        text(c, "STILL HUNGRY.", W / 2, 1390, 150, RED)
        text(c, "IN THIS TOWN #11", W / 2, 1530, 80, WHT)
    cv2.imwrite(D + "cover.jpg", onframe(post(S.lens(np.clip(f, 0, 255).astype(np.float32)), 1), cw), [cv2.IMWRITE_JPEG_QUALITY, 92])
