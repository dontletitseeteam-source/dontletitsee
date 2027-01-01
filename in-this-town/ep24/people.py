"""Milo on a phone screen: one still picture that talks (the jaw moves with the voice), blinks, widens its eyes and bobs while he holds the phone."""
import json, math, os
import cv2
import numpy as np
from tree import affine, paste, prem


class Face:
    """img = BGR, mask = alpha; spot = dict(mouth=[mx, top, bottom, half width], chin=y, eyes=[[x, y, rx, ry], ...], neck=[x, y]) in source pixels"""

    def __init__(self, img, mask, spot):
        pad = 420  # the jacket goes on below the picture
        q = np.dstack([img, mask])
        k = spot.get("padk")
        if k:  # only cloth goes on below: the last k rows back and forth
            b = q[-k:]
            q = np.vstack([q] + [b[::-1] if i % 2 == 0 else b for i in range(pad // k + 1)])[:q.shape[0] + pad]
        else:
            q = np.vstack([q, q[-pad:][::-1]])
            q[-pad:, :, :3] = cv2.GaussianBlur(q[-pad:, :, :3], (0, 0), 5)
        self.q = prem(q)
        self.s = spot
        h, w = q.shape[:2]
        self.h, self.w = h, w
        self.yy, self.xx = np.mgrid[0:h, 0:w].astype(np.float32)

    def rig(self, mouth=0.0, lid=0.0, wide=0.0, rest=0.18, smile=0.0):
        """mouth 0..1 (1 = as open as in the picture, can go to 1.3), lid 0..1 closes the eyes, wide > 0 makes them bigger"""
        s = self.s
        mx, top, bot, hw = s["mouth"]
        o = rest + (s.get("max", 1.12) - rest) * min(1.15, max(0.0, mouth))
        hm, gone = bot - top, (1 - o) * (bot - top)
        y0, y1 = int(min(e[1] - 4 * e[3] for e in s["eyes"])), int(s["chin"] + 1.4 * hm + 60 + max(0.0, -gone) * 1.5)
        x0, x1 = int(max(0, min(mx - 2.4 * hw, min(e[0] - 3 * e[2] for e in s["eyes"])))), int(min(self.w, max(mx + 2.4 * hw, max(e[0] + 3 * e[2] for e in s["eyes"]))))
        y0, y1 = max(0, y0), min(self.h, y1)
        X, Y = self.xx[y0:y1, x0:x1].copy(), self.yy[y0:y1, x0:x1].copy()
        u = np.abs(X - mx) / hw
        wx = np.clip(1 - np.clip((u - 0.80) / 1.10, 0, 1), 0, 1)
        wx = wx * wx * (3 - 2 * wx)
        up = top + (bot - top) * 0.10 * 0  # upper lip line
        low = bot - hm * np.clip(u, 0, 1) ** 2 * 0.80  # inner edge of the lower lip
        d = gone * wx * (1 - 0.35 * np.clip(u, 0, 1) ** 2)
        edge = np.maximum(low - d, up + 1.0 - hm * 0.8 * np.clip(u, 0, 1) ** 2)
        Lc = s["chin"] - bot + 0.9 * hm + 40
        fade = np.clip(1 - np.clip(Y - edge - (s["chin"] - bot) * 0.55, 0, None) / (Lc * 0.75), 0, 1)
        soft = np.clip((Y - edge) / 3.0 + 0.5, 0, 1)
        Y2 = Y + d * fade * soft
        if gone < 0:  # wider than in the picture: the dark inside is stretched, the lower lip goes down
            utop = top + hm * s.get("teeth", 0.35) - hm * 0.8 * np.clip(u, 0, 1) ** 2
            inside = (Y > utop) & (Y < edge) & (u < 1.0)
            Y2 = np.where(inside, utop + (Y - utop) * np.clip((low - utop) / np.maximum(edge - utop, 1), 0, 1), Y2)
        if lid > 0 or wide:
            for ex, ey, rx, ry in s["eyes"]:
                v = (Y - ey) / ry
                if lid > 0:  # the upper lid slides down: the skin between brow and lid is stretched over the eye
                    U, B = ey - ry * (1.16 - 0.35 * np.clip(((X - ex) / rx) ** 2, 0, 1)), ey - 2.0 * ry
                    U2 = U + lid * 2.0 * ry * np.clip(1.25 - ((X - ex) / (rx * 1.12)) ** 2 * 1.25, 0, 1)
                    Y2 = np.where((Y > B) & (Y < U2), B + (Y - B) * (U - B) / (U2 - B), Y2)
                if wide:
                    g = np.exp(-(((X - ex) / (rx * 1.5)) ** 2 + (v / 1.7) ** 2))
                    Y2 -= (Y - ey) * 0.26 * wide * g
                    X -= (X - ex) * 0.12 * wide * g
        q = self.q.copy()
        o_ = cv2.remap(self.q, X, Y2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        if lid > 0.15:  # lashes on the edge of the lid
            X0, Y0 = self.xx[y0:y1, x0:x1], self.yy[y0:y1, x0:x1]
            for ex, ey, rx, ry in s["eyes"]:
                v = np.clip(((X0 - ex) / rx) ** 2, 0, 1)
                U2 = ey - ry * (1.0 - 0.45 * v) + lid * 1.75 * ry * np.clip(1.15 - 1.15 * v, 0, 1)
                a = np.exp(-((Y0 - U2) / (2.2 + 2.0 * (1 - v))) ** 2) * (np.abs(X0 - ex) < rx) * min(1, lid * 1.5) * 0.85
                o_[..., :3] = o_[..., :3] * (1 - a[..., None]) + np.array([24, 30, 46], np.float32) * a[..., None]
        q[y0:y1, x0:x1] = o_
        return q

    def draw(self, f, X, Y, s, ang=0.0, grade=None, alpha=1.0, **k):
        """the neck point lands on screen (X, Y)"""
        nx, ny = self.s["neck"]
        return paste(f, self.rig(**k), affine(s, s, ang, nx, ny, X, Y), alpha, grade)


def cut(img, depth=None, rect=None, it=5, bg=None):
    """person on a plain backdrop -> soft alpha (GrabCut seeded by the depth map)"""
    h, w = img.shape[:2]
    sm = cv2.resize(img, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    d = cv2.resize(depth, (w // 2, h // 2)).astype(np.float32) / 255
    m = np.full(d.shape, cv2.GC_PR_BGD, np.uint8)
    m[d > 0.45] = cv2.GC_PR_FGD
    m[d > 0.65] = cv2.GC_FGD
    m[d < 0.18] = cv2.GC_BGD
    cv2.grabCut(sm, m, None, np.zeros((1, 65)), np.zeros((1, 65)), it, cv2.GC_INIT_WITH_MASK)
    a = ((m == 1) | (m == 3)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)
    a = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    inv = 1 - a  # close pinholes, keep the gaps between curls
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv)
    for i in range(1, n):
        if st[i, 4] < 60:
            a[lab == i] = 1
    a = cv2.resize(a.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    a = cv2.erode(a, np.ones((3, 3), np.uint8))
    return np.clip(cv2.GaussianBlur(a, (0, 0), 1.2) * 255, 0, 255).astype(np.uint8)


class Talker(Face):
    """For a portrait with a CLOSED mouth (Pip, In This Town #11): the jaw drops (everything between the lips and the chin slides down) and a dark
    mouth opening with a hint of teeth is drawn between the lips. spot: lips=[mx, y, half width], chin=y, eyes=[...], neck=[x, y]."""

    def rig(self, mouth=0.0, lid=0.0, wide=0.0, smile=0.0, **k):
        s = self.s
        self.s = dict(s, mouth=[s["lips"][0], s["lips"][1] - 10, s["lips"][1] + 10, s["lips"][2]], max=1.0)
        q = Face.rig(self, mouth=0.0, lid=lid, wide=wide, rest=1.0)
        self.s = s
        mx, ly, hw = s["lips"]
        d = s.get("jaw", 34) * max(0.0, min(1.25, mouth))
        if d < 1.0:
            return q
        chin = s["chin"]
        y0, y1 = int(ly - 6), int(min(self.h, chin + (chin - ly) * 0.9 + 20))
        x0, x1 = int(max(0, mx - 2.4 * hw)), int(min(self.w, mx + 2.4 * hw))
        X, Y = self.xx[y0:y1, x0:x1], self.yy[y0:y1, x0:x1]
        u = np.abs(X - mx) / (hw * 1.9)
        wx = np.clip(1 - u, 0, 1) ** 1.5
        fall = np.clip((Y - ly) / 6.0, 0, 1) * np.clip(1 - (Y - chin) / ((chin - ly) * 0.9 + 1), 0, 1)
        Y2 = Y - d * wx * fall
        o = cv2.remap(q, X.astype(np.float32), Y2.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        q = q.copy()
        q[y0:y1, x0:x1] = o
        # the opening: a dark lens between the lips, a band of upper teeth
        r = d * 0.5
        a = np.zeros((y1 - y0, x1 - x0), np.float32)
        cx, cy = mx - x0, ly - y0 + r * 0.55
        w_ = hw * (0.62 + 0.12 * min(1, mouth))
        cv2.ellipse(a, (int(cx * 4), int(cy * 4)), (int(w_ * 4), int(max(1, r) * 4)), 0, 0, 360, 1.0, -1, cv2.LINE_AA, 2)
        a = cv2.GaussianBlur(a, (0, 0), 1.2)
        teeth = np.zeros_like(a)
        cv2.ellipse(teeth, (int(cx * 4), int((cy - r * 0.55) * 4)), (int(w_ * 0.78 * 4), int(max(1, r * 0.42) * 4)), 0, 0, 180, 1.0, -1, cv2.LINE_AA, 2)
        teeth = cv2.GaussianBlur(teeth, (0, 0), 1.0) * a
        al = q[y0:y1, x0:x1, 3:] / 255
        inner = np.array([38, 30, 70], np.float32) * (0.6 + 0.4 * np.clip((Y - ly) / (2 * r + 1), 0, 1))[..., None]
        col = inner * (1 - teeth[..., None]) + np.array([222, 230, 238], np.float32) * teeth[..., None]
        q[y0:y1, x0:x1, :3] = q[y0:y1, x0:x1, :3] * (1 - a[..., None]) + col * al * a[..., None]
        return q
