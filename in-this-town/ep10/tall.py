"""The tall caroler (In This Town #10) as a puppet: paint_tall.py painted it in three parts, localgen.py blended it once, this file takes it apart again.
body (coat, book, gloves) / a neck made of scarf rings laid along a curve (any length, it can bend down into a doorway) / a head whose eyes and mouth are
drawn live (shut and singing -> open, tiny pupils -> the mouth opens wider than the face)."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from tree import affine, paste, prem

PAD = 360  # room below/around the head for a mouth bigger than the face


def crop(img, m, pad=8):
    ys, xs = np.where(m > 0.02)
    x0, y0, x1, y1 = max(0, xs.min() - pad), max(0, ys.min() - pad), min(img.shape[1], xs.max() + pad), min(img.shape[0], ys.max() + pad)
    q = np.dstack([img[y0:y1, x0:x1], (m[y0:y1, x0:x1] * 255)]).astype(np.float32)
    return q, x0, y0


class Tall:
    def __init__(self, d, stem="tall"):
        img = cv2.imread(os.path.join(d, stem + ".png"))
        P = cv2.imread(os.path.join(d, stem + "_parts.png")).astype(np.float32) / 255
        self.J = json.load(open(os.path.join(d, stem + ".json")))
        sm = lambda a: np.clip(cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (0, 0), 1.0), 0, 1)
        hb, rg, bd = sm(P[..., 2]), sm(P[..., 1]), sm(P[..., 0])
        # body
        self.body, bx, by = crop(img, bd)
        self.bneck = (self.J["body"]["neck"][0] - bx, self.J["body"]["neck"][1] - by)
        self.bfeet = (self.J["body"]["feet"][0] - bx, self.J["body"]["feet"][1] - by)
        self.body = prem(self.body)
        # one ring (the upper one)
        r = self.J["ring"]
        rm = rg.copy()
        rm[int(r["c"][1] + r["ry"] + 6):] = 0
        self.ring, rx, ry = crop(img, rm, 4)
        self.ring = prem(self.ring)
        self.rc = (r["c"][0] - rx, r["c"][1] - ry)
        self.rh = 2 * r["ry"]
        # head on a padded canvas
        q, hx, hy = crop(img, hb, 8)
        hh, hw = q.shape[:2]
        self.head = np.zeros((hh + PAD, hw + 2 * PAD // 2, 4), np.float32)
        self.head[:hh, PAD // 2:PAD // 2 + hw] = q
        ox, oy = hx - PAD // 2, hy
        H_ = self.J["head"]
        self.hneck = (H_["neck"][0] - ox, H_["neck"][1] - oy)
        self.hc = (H_["c"][0] - ox, H_["c"][1] - oy)
        self.hr = H_["r"]
        self.eyes = [(x - ox, y - oy + 10, rx_, ry_) for x, y, rx_, ry_ in H_["eyes"]]
        self.mouthp = (H_["mouth"][0] - ox, H_["mouth"][1] - oy - 8)
        skin = img[H_["c"][1] + 20:H_["c"][1] + 40, H_["c"][0] - 10:H_["c"][0] + 10].reshape(-1, 3).mean(0)
        self.skin = skin / 255
        # face mask (to keep the mouth inside the face when small)
        self.facem = np.zeros(self.head.shape[:2], np.float32)
        cv2.ellipse(self.facem, (int(self.hc[0]), int(self.hc[1])), (int(self.hr * 0.98), int(self.hr * 1.06)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        self.Hb = self.bfeet[1] - self.bneck[1]
        self.Hh = self.hneck[1] - (H_["top"][1] - oy)
        self.Ln = 250.0

    def face(self, mouth=0.0, eyes=0.0, look=(0.0, 0.0), pupil=1.0, tears=0.0):
        """returns the head rgba (premultiplied) with live eyes and mouth. mouth: 0 shut, 0.3 singing, 1 face-size, 2 bigger than the face"""
        q = self.head.copy()
        h, w = q.shape[:2]
        if mouth < 0.02 and eyes < 0.02:
            return prem(q)
        bgra = np.zeros((h, w, 4), np.uint8)
        s = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
        c = cairo.Context(s)
        sk = (self.skin[2], self.skin[1], self.skin[0])
        if eyes > 0.02:
            for ex, ey, rx, ry in self.eyes:
                c.save()
                c.translate(ex, ey)
                c.scale(rx * 1.25, ry * 1.25 * (0.25 + 0.75 * eyes))
                c.arc(0, 0, 1, 0, 2 * math.pi)
                c.restore()
                c.set_source_rgba(0.97, 0.96, 0.93, min(1, eyes * 2))
                c.fill_preserve()
                c.set_source_rgba(0.12, 0.08, 0.10, min(1, eyes * 2))
                c.set_line_width(4)
                c.stroke()
                pr = 6.5 * pupil
                c.arc(ex + look[0] * rx * 0.55, ey + look[1] * ry * 0.45, pr, 0, 2 * math.pi)
                c.set_source_rgba(0.02, 0.02, 0.03, min(1, eyes * 2))
                c.fill()
        if mouth > 0.02:
            mx, my = self.mouthp
            rx = 20 + 52 * min(mouth, 1.0) + 70 * max(0.0, mouth - 1.0)
            ry = 12 + 92 * min(mouth, 1.0) + 150 * max(0.0, mouth - 1.0)
            cy = my + ry * 0.55
            c.save()
            c.translate(mx, cy)
            c.scale(rx, ry)
            c.arc(0, 0, 1, 0, 2 * math.pi)
            c.restore()
            g = cairo.RadialGradient(mx, cy - ry * 0.2, 1, mx, cy, max(rx, ry))
            g.add_color_stop_rgba(0, 0.0, 0.0, 0.0, 1)
            g.add_color_stop_rgba(0.75, 0.05, 0.0, 0.02, 1)
            g.add_color_stop_rgba(1, 0.35, 0.05, 0.10, 1)
            c.set_source(g)
            c.fill_preserve()
            c.set_source_rgba(0.42, 0.16, 0.22, 1)
            c.set_line_width(5 + 4 * min(mouth, 1))
            c.stroke()
            if mouth > 0.9:  # rings of tiny teeth far inside
                for k in range(2):
                    rr = 0.62 - 0.22 * k
                    for i in range(22):
                        a = 2 * math.pi * i / 22 + k * 0.14
                        x, y = mx + math.cos(a) * rx * rr, cy + math.sin(a) * ry * rr
                        c.move_to(x, y)
                        c.line_to(x - math.cos(a) * 9, y - math.sin(a) * 12)
                        c.set_source_rgba(0.86, 0.84, 0.78, min(1, (mouth - 0.9) * 3) * (0.9 - 0.3 * k))
                        c.set_line_width(4 - k)
                        c.stroke()
        if tears > 0.02:
            for ex, ey, rx, ry in self.eyes:
                c.move_to(ex, ey + ry)
                c.line_to(ex + 3, ey + ry + 140 * tears)
                c.set_source_rgba(0.85, 0.93, 1.0, 0.7)
                c.set_line_width(7)
                c.stroke()
        s.flush()
        a = bgra[..., 3:].astype(np.float32) / 255
        if mouth > 1.0:  # outside the face the mouth needs its own alpha
            q[..., 3:] = np.maximum(q[..., 3:], a * 255)
        q[..., :3] = q[..., :3] * (1 - a) + bgra[..., :3].astype(np.float32) * (q[..., 3:] / 255)
        return prem(q) if False else np.dstack([q[..., :3] * q[..., 3:] / 255, q[..., 3:]])

    def draw(self, f, X, Y, h, grade=None, sway=0.0, neck=1.0, bend=(0.0, 0.0), hang=0.0, head_ang=0.0, head_k=1.0, alpha=1.0,
             mouth=0.0, eyes=0.0, look=(0.0, 0.0), pupil=1.0, body=True, out=None, thin=0.80, follow=0.5):
        """feet on screen (X, Y), h = height on screen at neck=1. bend = extra screen offset of the head (dx, dy); hang tilts the head (radians)."""
        s = h / (self.Hb + self.Ln + self.Hh)
        g = None if grade is None else np.array(grade, np.float32)
        Mb = affine(s * thin, s, sway, self.bfeet[0], self.bfeet[1], X, Y)
        nx, ny = Mb @ np.float32([self.bneck[0], self.bneck[1], 1])
        if body:
            f = paste(f, self.body, Mb, alpha, g)
        # neck curve: from the collar straight up (tilted with the body), then to where the head is
        L = self.Ln * neck * s
        up = np.array([math.sin(sway), -math.cos(sway)])
        p0 = np.array([nx, ny]) + up * 6 * s
        p2 = p0 + up * L + np.array(bend)
        p1 = p0 + up * L * 0.7
        n_ = max(2, int(L / (self.rh * 0.62 * s)) + 2)
        for i in range(n_):  # bottom ring first
            u = i / (n_ - 1)
            p = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * p1 + u * u * p2
            d = 2 * (1 - u) * (p1 - p0) + 2 * u * (p2 - p1)
            ang = math.atan2(d[0], -d[1]) if np.linalg.norm(d) > 1e-3 else sway
            f = paste(f, self.ring, affine(s * 0.98 * max(thin, 0.86), s * 0.98, ang, self.rc[0], self.rc[1], p[0], p[1]), alpha, g)
        d = 2 * (p2 - p1)
        tang = math.atan2(d[0], -d[1]) if np.linalg.norm(d) > 1e-3 else sway
        hq = self.face(mouth, eyes, look, pupil)
        Mh = affine(s * head_k, s * head_k, tang * follow + head_ang + hang, self.hneck[0], self.hneck[1], p2[0], p2[1] + 8 * s)
        f = paste(f, hq, Mh, alpha, g)
        if out is not None:
            out["head"] = tuple(Mh @ np.float32([self.hc[0], self.hc[1], 1]))
            out["mouth"] = tuple(Mh @ np.float32([self.mouthp[0], self.mouthp[1], 1]))
            out["s"] = s * head_k
            out["neck"] = (nx, ny)
            out["top"] = tuple(Mh @ np.float32([self.hc[0], self.hc[1] - self.hr * 2.1, 1]))
        return f
