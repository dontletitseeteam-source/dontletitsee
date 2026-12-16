"""Puppet layer (new in In This Town #6): the blended doll is taken apart along the painted parts, so its head, arms and legs turn on their joints,
and its painted face is drawn live (gaze, blink, mouth). Also: a door that really opens, the thing's fingers."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from engine25 import *
from paint_doll import features

PARTS = ["armL", "armR", "legL", "legR", "body", "kerchief", "head"]


class Puppet:
    def __init__(self, key, spec, imgd, maskd):
        """img/<key>.jpg = blended picture, img/<key>_bg.jpg = the room without the doll, masks/<key>_<part>.png = painted part + alpha"""
        self.spec = s = spec[key]["dolls"][0]
        im, bg = load(imgd, key), load(imgd, key + "_bg")
        self.parts, al, col = [], {}, {}
        for n in s.get("order", PARTS) + [f"tape{i}" for i in range(len(s.get("tape", [])))]:
            p = os.path.join(maskd, f"{key}_{n}.png")
            if not os.path.exists(p):
                continue
            q = cv2.resize(cv2.imread(p, -1), (SW, SH), interpolation=cv2.INTER_CUBIC).astype(np.float32)
            al[n], col[n] = np.clip(q[..., 3] / 255, 0, 1), q[..., :3]
            self.parts.append(n)
        cover = np.zeros((SH, SW), np.float32)
        own = {n: c.copy() for n, c in col.items()}
        self.layers = {}
        for n in reversed(self.parts):  # visible pixels from the blended picture, hidden ones from the painting
            hid = cv2.GaussianBlur(cv2.dilate(cover, np.ones((5, 5), np.uint8)), (0, 0), 1.5)[..., None]
            vis = (al[n] > 0.95) & (hid[..., 0] < 0.02)
            if vis.any() and not n.startswith("tape"):  # hidden parts come from the painting: give them the blended picture's colours
                pb, pc = im[vis], col[n][vis]
                col[n] = np.clip((col[n] - pc.mean(0)) * np.clip(pb.std(0) / (pc.std(0) + 1e-3), 0.5, 1.5) + pb.mean(0), 0, 255)
            src = im * (1 - hid) + col[n] * hid
            if s.get("own"):  # the blend changed this doll's face: use the painting
                src = own[n]
            if n.startswith("tape"):  # the blend turned the tape into smooth pipes: keep the painted strip
                src = own[n]
            if n == "head" and not s.get("back"):
                src = self._clean(src, s, al[n], hid[..., 0])
            self.layers[n] = Layer(src, al[n])
            cover = np.maximum(cover, al[n])
        near = np.clip(cv2.GaussianBlur(cv2.dilate(cover, np.ones((31, 31), np.uint8)), (0, 0), 12) * 1.6, 0, 1)
        sx, sy, sb, sa = s.get("shadow", [0.02, 0.012, 0.02, 0.45])
        shm = cv2.GaussianBlur(np.roll(cover, (int(sy * SH), int(sx * SW)), (0, 1)), (0, 0), sb * SW)
        near = np.maximum(near, np.clip(shm * 8, 0, 1))[..., None]  # the doll and its painted shadow: both come off the wall
        ring = (near[..., 0] > 0.02) & (near[..., 0] < 0.25)        # match the plate's colour to the blended picture around them
        gain = (im[ring].mean(0) + 1) / (bg[ring].mean(0) + 1) if ring.any() else 1.0
        self.base = im * (1 - near) + np.clip(bg * np.clip(gain, 0.85, 1.18), 0, 255) * near
        self.shadow = Layer(np.zeros((SH, SW, 3), np.float32), np.clip(shm * sa, 0, 1))
        f = os.path.join(maskd, key + "_front.png")
        self.front = None
        if os.path.exists(f) and cv2.imread(f, 0).max() > 30:
            self.front = Layer(self.base, loadm(maskd, key + "_front"))
        self.J = {"head": (s["head"][0], s["head"][1] + s["head"][2] * SW / SH), "armL": s.get("armL", [[0, 0]])[0], "armR": s.get("armR", [[0, 0]])[0],
                  "legL": s.get("legL", [[0, 0]])[0], "legR": s.get("legR", [[0, 0]])[0]}

    def _clean(self, src, s, al, hid):
        """take the blended eyes, cheeks and mouth off the wood; they are drawn live instead"""
        x, y, r = s["head"][0] * SW, s["head"][1] * SH, s["head"][2] * SW
        m = np.zeros((SH, SW), np.uint8)
        fx, fy = s.get("face", {}).get("look", (0, 0))
        c, sn = math.cos(s.get("tilt", 0)), math.sin(s.get("tilt", 0))
        for dx, dy, rx, ry in ((-0.34, -0.05, 0.22, 0.34), (0.34, -0.05, 0.22, 0.34), (0, 0.44, 0.48, 0.24), (-0.50, 0.26, 0.17, 0.17), (0.50, 0.26, 0.17, 0.17), (0, 0.22, 0.12, 0.12)):
            u, v = (dx + fx) * r, (dy + fy) * r
            cv2.ellipse(m, (int(x + c * u - sn * v), int(y + sn * u + c * v)), (int(rx * r), int(ry * r)), math.degrees(s.get("tilt", 0)), 0, 360, 255, -1)
        m[hid > 0.02] = 255  # under a shoulder
        y0, y1, x0, x1 = max(0, int(y - 1.2 * r)), min(SH, int(y + 1.2 * r)), max(0, int(x - 1.2 * r)), min(SW, int(x + 1.2 * r))
        roi = src[y0:y1, x0:x1].clip(0, 255).astype(np.uint8)
        yy_, xx_ = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        u, v = (xx_ - x) / r, (yy_ - y) / r
        ins = (al[y0:y1, x0:x1] > 0.97) & (u * u + (v / 1.08) ** 2 < 0.90)
        lum = cv2.GaussianBlur(roi, (0, 0), 2).mean(2)
        th, _ = cv2.threshold(lum[ins].astype(np.uint8).reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        hair = cv2.dilate(((lum < th) & (v < 0.25)).astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
        ok = ins & ~hair & (m[y0:y1, x0:x1] == 0)
        B = np.stack([np.ones_like(u), u, v, u * u, u * v, v * v, u ** 3, v ** 3, u * u * v, u * v * v], -1)  # smooth shading of a wooden ball
        co, *_ = np.linalg.lstsq(B[ok][::7], roi[ok][::7].astype(np.float32), rcond=None)
        f = B @ co
        bad = (np.abs(roi - f).max(2) > 42) & ~hair & (v > 0.25)  # scarf or sleeve colour that bled into the wood
        m[y0:y1, x0:x1][cv2.dilate(bad.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0] = 255
        gr = cv2.GaussianBlur(np.random.default_rng(1).normal(0, 1, f.shape[:2]).astype(np.float32), (0, 0), sigmaX=1.2, sigmaY=22)  # vertical wood grain
        f = np.clip(f + (gr / (gr.std() + 1e-6) * 2.6)[..., None], 0, 255)
        a = cv2.GaussianBlur(m[y0:y1, x0:x1].astype(np.float32) / 255, (0, 0), 4)[..., None]
        src = src.copy()
        src[y0:y1, x0:x1] = roi * (1 - a) + (f + np.random.default_rng(1).normal(0, 2.0, f.shape)) * a
        return src

    def draw(self, cx, cy, zz, rot=0.0, dx=0.0, dy=0.0, pose=None, face=None, dark=1.0, skip=(), base=None, par=1.03, off=(0, 0), move=None, size=None, alpha=1.0, sh=1.0, under=None):
        """pose = {part: spin in radians}; face = keyword arguments of features(); par = how much nearer than the wall the doll is;
        move = {part: (dx, dy)} in picture pixels (SW x SH); size = {part: (sx, sy, pivot)}"""
        cx, cy = clampc(cx, cy, zz)
        f = warp(self.base if base is None else base, matrix(cx, cy, zz, rot, dx, dy))
        c2, y2, z2 = 0.5 + (cx - 0.5) * par, 0.5 + (cy - 0.5) * par, 1 + (zz - 1) * par
        pose = pose or {}
        if under is not None:  # something between the wall and the doll
            f = under(f, matrix(cx, cy, zz, rot, dx, dy))
        if sh > 0:
            f = self.shadow.draw(f, c2, y2, z2, rot, dx + off[0], dy + off[1], alpha=alpha * sh)
        over = self.spec.get("infront", [])
        for n in [p for p in self.parts if p not in over] + (["#front"] if self.front else []) + [p for p in self.parts if p in over]:
            if n in skip:
                continue
            if n == "#front":
                f = self.front.draw(f, 0.5 + (cx - 0.5) * 1.06, 0.5 + (cy - 0.5) * 1.04, 1 + (zz - 1) * 1.05, rot, dx, dy)
                continue
            L = self.layers[n]
            if n == "head" and not self.spec.get("back"):
                L = self._faced(face or {})
            mx, my = (move or {}).get(n, (0, 0))
            sx, sy, pv = (size or {}).get(n, (1.0, 1.0, self.J.get(n)))
            k = z2 * BASE
            f = L.draw(f, c2, y2, z2, rot, dx + off[0] + mx * k, dy + off[1] + my * k, spin=pose.get(n, 0.0), sx=sx, sy=sy, pivot=pv, alpha=alpha)
        if dark != 1.0:
            f = f * dark
        return f

    def _faced(self, face):
        L, s = self.layers["head"], self.spec
        u8 = L.rgba.clip(0, 255).astype(np.uint8)
        u8 = np.ascontiguousarray(u8)
        h, w = u8.shape[:2]
        sf = cairo.ImageSurface.create_for_data(memoryview(u8.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
        c = cairo.Context(sf)
        x, y, r = s["head"][0] * SW - L.x0, s["head"][1] * SH - L.y0, s["head"][2] * SW
        c.translate(x, y), c.rotate(s.get("tilt", 0.0)), c.translate(-x, -y)
        c.set_operator(cairo.OPERATOR_ATOP)
        fc = dict(s.get("face", {}))
        fc.update(face)
        features(c, x, y, r, **fc)
        sf.flush()
        N = Layer.__new__(Layer)
        N.__dict__.update(L.__dict__)
        N.rgba = u8.astype(np.float32)
        return N


def blink(t, seed=0.0, every=2.3):
    """0..1 eyelid"""
    u = (t + seed) % every
    return max(0.0, 1 - abs(u - 0.07) / 0.07) if u < 0.14 else 0.0


def door_leaf(f, pic_, box, ang, M, shade_=0.55):
    """the generated door (box x0,y0,x1,y1 normalized, hinged on its left side) turned by ang into the dark, over f; M = source -> screen matrix"""
    x0, y0, x1, y1 = box[0] * SW, box[1] * SH, box[2] * SW, box[3] * SH
    wd, hd = x1 - x0, y1 - y0
    c, s = math.cos(ang), math.sin(ang)
    k = 1 / (1 + 0.55 * s)  # the free edge swings away from us
    xe = x0 + wd * c * k
    ym = y0 + hd * 0.48
    dst = np.float32([[x0, y0], [xe, ym + (y0 - ym) * k], [xe, ym + (y1 - ym) * k], [x0, y1]])
    P = cv2.getPerspectiveTransform(np.float32([[0, 0], [wd, 0], [wd, hd], [0, hd]]), dst)
    P = np.vstack([M, [0, 0, 1]]) @ P
    leaf = pic_[int(y0):int(y1), int(x0):int(x1)]
    g = np.linspace(1.0, 1 - 0.5 * s, leaf.shape[1], dtype=np.float32)[None, :, None] * (1 - shade_ * s)
    o = cv2.warpPerspective(np.dstack([leaf * g, np.full(leaf.shape[:2], 255, np.float32)]), P, (W, H), flags=cv2.INTER_LINEAR)
    a = o[..., 3:] / 255
    return f * (1 - a) + o[..., :3]
