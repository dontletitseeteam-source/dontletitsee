"""THE ONE WHO TAKES THE PHOTO (In This Town #13) as a puppet: paint_snap.py painted it in seven parts, localgen.py blended them once, this file takes them apart again.
- sleeves: one knitted strip laid along a curve in slices, so an arm can be any length and bend anywhere (round a camera, round somebody's shoulders);
- face: blank; scraps cut out of the family's photos are taped on (they flap on the tape when it breathes, and can fall off);
- camera: with its fingers, held up to the face or lowered; an open hand for the other poses."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from tree import affine
from sweep import crop, paste4, comp

W, H = 1080, 1920


def scrap(img, cx, cy, w, h, out_w, seed=0, border=9, tape=True):
    """a bit cut out of a paper photo by hand: white edge, a strip of tape on top. returns premultiplied rgba; the tape is at the top middle"""
    r = np.random.default_rng(seed)
    s = out_w / w
    pw, ph = int(out_w), int(h * s)
    pad = 34
    M = np.float32([[s, 0, pad - (cx - w / 2) * s], [0, s, pad - (cy - h / 2) * s]])
    q = cv2.warpAffine(img, M, (pw + 2 * pad, ph + 2 * pad), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    hh, ww = q.shape[:2]
    pts = []
    for k in range(9):  # scissors: a rough polygon
        a = 2 * math.pi * k / 9 + r.uniform(-0.14, 0.14)
        ca, sa = math.cos(a), math.sin(a)
        rad = 1.0 / max(abs(ca) ** 2.6 + abs(sa) ** 2.6, 1e-6) ** (1 / 2.6)
        pts.append((ww / 2 + ca * rad * pw / 2 * r.uniform(0.92, 1.04), hh / 2 + sa * rad * ph / 2 * r.uniform(0.92, 1.04)))
    P = (np.array(pts) * 16).astype(np.int32)
    m = np.zeros((hh, ww), np.uint8)
    cv2.fillPoly(m, [P], 255, cv2.LINE_AA, 4)
    outer = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * border + 1,) * 2)), (0, 0), 0.8).astype(np.float32) / 255
    inner = m.astype(np.float32)[..., None] / 255
    q = np.clip(128 + (q - 128) * 1.06 + 6, 0, 255)
    col = np.array((240, 246, 250), np.float32) * (1 - inner) + q * inner
    a = outer
    o = np.dstack([col * a[..., None], a * 255]).astype(np.float32)
    if tape:
        tw, th = min(84, pw * 0.5), 30
        t = np.zeros((hh, ww), np.float32)
        box = cv2.boxPoints(((ww / 2, hh / 2 - ph / 2 + 2), (tw, th), r.uniform(-7, 7)))
        cv2.fillPoly(t, [(box * 16).astype(np.int32)], 0.72, cv2.LINE_AA, 4)
        tc = np.array((176, 226, 240), np.float32)
        t = t[..., None]
        o[..., :3] = o[..., :3] * (1 - t) + tc * t
        o[..., 3:] = o[..., 3:] * (1 - t) + 255 * t
    return o, (ww / 2, hh / 2 - ph / 2 + 2)


class Snap:
    def __init__(self, d, scraps, stem="SNAP"):
        """scraps = {"eyeL": (rgba, tape point), "eyeR": ..., "smile": ...}"""
        img = cv2.imread(os.path.join(d, stem + ".png"))
        lab = cv2.imread(os.path.join(d, stem + "_parts.png"), 0)
        self.J = J = json.load(open(os.path.join(d, stem + ".json")))
        sm = lambda k: np.clip(cv2.GaussianBlur(cv2.erode((lab == k).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 1.0), 0, 1)
        self.P = {n: crop(img, sm(k)) for k, n in ((1, "head"), (2, "body"), (3, "legL"), (4, "legR"), (5, "sleeve"), (6, "cam"), (7, "hand"))}
        self.scr = scraps
        self.Lg = J["legL"]["foot"][1] - J["legL"]["hip"][1]
        hp = J["body"]["hips"]
        self.hipc = ((hp[0][0] + hp[1][0]) / 2, (hp[0][1] + hp[1][1]) / 2)
        self.Lb = self.hipc[1] - J["body"]["neck"][1]
        self.Hd = J["head"]
        self.Lh = self.Hd["neck"][1] - 70 - self.Hd["top"][1]
        self.Htot = self.Lg + self.Lb + self.Lh
        q, x0, y0 = self.P["sleeve"]
        S = J["sleeve"]
        self.slx, self.sly0, self.sly1 = S["x"] - x0, S["y0"] - y0, S["y1"] - y0
        self.face_cache = {}

    def src(self, n, p):
        q, x0, y0 = self.P[n]
        return p[0] - x0, p[1] - y0

    # ---------------- arms
    def arm(self, L, pts, s, w=1.0):
        """the knitted sleeve along a smooth curve through pts (screen), cuff at the end; s = puppet scale"""
        P = np.array(pts, np.float32)
        # quadratic through 3 points or a polyline smoothed
        if len(P) == 3:
            u = np.linspace(0, 1, 40)[:, None]
            c1 = 2 * P[1] - 0.5 * (P[0] + P[2])
            C_ = (1 - u) ** 2 * P[0] + 2 * u * (1 - u) * c1 + u * u * P[2]
        else:
            C_ = P
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]
        Ltot = float(d[-1])
        q = self.P["sleeve"][0]
        Lsrc = self.sly1 - self.sly0
        n = max(6, int(Ltot / (26 * s))) if L is not None else 0
        kv = Ltot / Lsrc  # screen px per source px along the arm
        hs = Lsrc / max(n, 1)
        for i in range(n):
            v0 = self.sly0 + i * hs
            y0, y1 = int(max(0, v0 - hs * 0.45)), int(min(q.shape[0], v0 + hs * 1.45))
            mid = (i + 0.5) / n * Ltot
            x, y = np.interp(mid, d, C_[:, 0]), np.interp(mid, d, C_[:, 1])
            a, b = min(Ltot, mid + 14 * s), max(0, mid - 14 * s)
            dx, dy = np.interp(a, d, C_[:, 0]) - np.interp(b, d, C_[:, 0]), np.interp(a, d, C_[:, 1]) - np.interp(b, d, C_[:, 1])
            ang = math.atan2(-dx, dy)
            paste4(L, q[y0:y1], affine(s * w, kv, ang, self.slx, (v0 + hs / 2) - y0, x, y))
        dx, dy = C_[-1] - C_[-4]
        return math.atan2(-dx, dy)

    # ---------------- head with its scraps
    def head(self, scr=1.0, flap=0.0, off=None, peel=None):
        """off = set of scraps that are gone; flap 0..1 lifts them on their tape"""
        q, x0, y0 = self.P["head"]
        q = q.copy()
        if scr <= 0:
            return q
        E, Mo = self.Hd["eyes"], self.Hd["mouth"]
        for k, (n, p, rot) in enumerate((("eyeL", E[0], -0.10), ("eyeR", E[1], 0.12), ("smile", Mo, -0.05))):
            if off and n in off:
                continue
            o, (tx, ty) = self.scr[n]
            fh = o.shape[0] - 2 * 34
            fl = flap * (1.0 if n == "smile" else 0.45)
            X, Y = p[0] - x0, p[1] - y0 - fh / 2
            M = affine(1.0 + 0.05 * fl, 1.0 - 0.42 * fl, rot + 0.10 * fl, tx, ty, X, Y)
            sh = np.zeros_like(o)
            sh[..., 3] = o[..., 3] * 0.35
            for src_, dx, dy in ((sh, 4 + 5 * fl, 7 + 16 * fl), (o, 0, 0)):
                M2 = M.copy()
                M2[:, 2] += (dx, dy)
                w_ = cv2.warpAffine(src_, M2, (q.shape[1], q.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
                a = w_[..., 3:] / 255
                q[..., :3] = q[..., :3] * (1 - a) + w_[..., :3]
                q[..., 3:] = np.maximum(q[..., 3:], w_[..., 3:]) if src_ is o else q[..., 3:]
        return q

    # ---------------- the whole thing
    def draw(self, f, X, Y, h, lean=0.0, head_ang=0.0, hipL=0.0, hipR=0.0, cam="face", camk=0.0, armL=None, armR=None, scr=1.0, flap=0.0, off=None, stretch=1.0,
             grade=None, alpha=1.0, mask=None, out=None, thin=0.92, parts=("legs", "body", "head", "arms"), breath=0.0, neck=0.35, cam_off=(0.0, 0.0)):
        """feet on screen (X, Y), h = height on screen. cam: "face" (held up, covers the face), "low" (lowered), None; camk 0..1 slides from face to low.
        armL/armR = (elbow x, y, hand x, y) on screen for a free arm with an open hand."""
        J = self.J
        s = h / self.Htot
        L = np.zeros((H, W, 4), np.float32)
        hipC = np.array([X, Y - self.Lg * s * stretch])
        bx, by = s * thin * (1 + 0.05 * breath), s * (1 + 0.012 * breath)
        Mb = affine(bx, by, lean, *self.src("body", self.hipc), hipC[0], hipC[1])
        bp = lambda p: Mb @ np.float32([*self.src("body", p), 1])
        if "legs" in parts:
            for n, ang, hp in (("legL", hipL, J["body"]["hips"][0]), ("legR", hipR, J["body"]["hips"][1])):
                P = bp(hp)
                paste4(L, self.P[n][0], affine(s * thin, s * stretch, ang, *self.src(n, J[n]["hip"]), P[0], P[1] + 4 * s))
        N = bp(J["body"]["neck"])
        up = np.array([math.sin(lean), -math.cos(lean)])
        N2 = N + up * neck * 100 * s
        Mh = affine(s, s, lean + head_ang, *self.src("head", (self.Hd["neck"][0], self.Hd["neck"][1] - 70)), N2[0], N2[1])
        hp = lambda p: Mh @ np.float32([*self.src("head", p), 1])
        if "head" in parts:
            paste4(L, self.head(scr, flap, off), Mh)
        if "body" in parts:
            paste4(L, self.P["body"][0], Mb)
        fc = hp(self.Hd["c"])
        sh = [bp(p) for p in J["body"]["shoulders"]]
        if "arms" in parts or "hands" in parts:
            if cam:
                k = camk if cam == "face" else 1.0
                pf = fc + np.array([0.0, 6 * s])
                pl = bp((J["body"]["neck"][0], J["body"]["neck"][1] + 420))
                c = pf * (1 - k) + pl * k + np.array(cam_off) * s
                ca = lean + head_ang * (1 - k)
                Mc = affine(s, s, ca, *self.src("cam", J["cam"]["c"]), c[0], c[1])
                ws = [Mc @ np.float32([*self.src("cam", p), 1]) for p in J["cam"]["wrists"]]
                for i, sd in ((0, -1), (1, 1)):
                    if (armL, armR)[i]:
                        continue
                    e = (sh[i] + ws[i]) / 2 + np.array([sd * (150 + 60 * k) * s, (150 - 40 * k) * s])
                    self.arm(L, [sh[i], e, ws[i] + np.array([sd * 4 * s, 10 * s])], s * 0.92)
                paste4(L, self.P["cam"][0], Mc)
                if out is not None:
                    out["lens"], out["flash"] = tuple(Mc @ np.float32([*self.src("cam", J["cam"]["lens"]), 1])), tuple(Mc @ np.float32([*self.src("cam", J["cam"]["flash"]), 1]))
            for i, a in ((0, armL), (1, armR)):
                if a:
                    ang = self.arm(L if "arms" in parts else None, [sh[i], (a[0], a[1]), (a[2], a[3])], s * 0.92)
                    hk = a[4] if len(a) > 4 else 1.0
                    flip = -1 if i == 0 else 1
                    M = affine(s * hk * flip, s * hk, ang + (a[5] if len(a) > 5 else 0.0), *self.src("hand", J["hand"]["wrist"]), a[2], a[3])
                    paste4(L, self.P["hand"][0], M)
        if out is not None:
            out["head"], out["s"], out["top"] = tuple(fc), s, tuple(hp(self.Hd["top"]))
            out["mouth"], out["eyes"] = tuple(hp(self.Hd["mouth"])), [tuple(hp(e)) for e in self.Hd["eyes"]]
            out["sh"] = [tuple(p) for p in sh]
        return comp(f, L, mask, grade, alpha)

    def feet_for(self, fx, fy, h, lean=0.0, stretch=1.0, neck=0.35, **k):
        """feet position that puts the face centre on screen (fx, fy)"""
        s = h / self.Htot
        up = np.array([math.sin(lean), -math.cos(lean)])
        d = up * ((self.Lb + self.Hd["neck"][1] - 70 - self.Hd["c"][1] + 100 * neck) * s) + np.array([0, -self.Lg * s * stretch])
        return fx - d[0], fy - d[1]
