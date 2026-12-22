"""THE ONE ON THE CURB (In This Town #14) as a puppet: paint_curb.py painted it in seven parts, localgen.py blended them once, this file takes them apart again.
- coat: the cone of branches; it breathes, its dead bulbs light up one by one (no cord), two bulbs near the top are its eyes; it opens in two like a coat
  (the halves swing out from the star) to show the inside: a dark hollow stacked with cut trunks;
- star: our crooked gold star on top, it tilts like a head;
- legs: two long thin bark legs with roots; arms: a strip of bark laid along a curve; a grey hand with long twig fingers."""
import json, math, os
import cv2
import numpy as np
from tree import affine
from sweep import crop, paste4, comp

W, H = 1080, 1920
COLS = [(60, 190, 255), (70, 70, 255), (90, 235, 90), (255, 170, 70), (200, 120, 255)]  # BGR: warm, red, green, blue, pink


class Curb:
    def __init__(self, d, stem="CURB"):
        img = cv2.imread(os.path.join(d, stem + ".png"))
        lab = cv2.imread(os.path.join(d, stem + "_parts.png"), 0)
        self.J = J = json.load(open(os.path.join(d, stem + ".json")))
        bgc = np.median(np.concatenate([img[5:60, 5:60].reshape(-1, 3), img[5:60, -60:-5].reshape(-1, 3), img[-60:-5, 5:60].reshape(-1, 3)]), 0)
        dist = np.linalg.norm(img.astype(np.float32) - bgc, axis=2)
        real = np.clip((dist - 14) / 20, 0, 1)  # branch tips, roots and fingers keep their own outline, not the label's
        sm = lambda k: np.clip(cv2.GaussianBlur(cv2.erode((lab == k).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 1.0), 0, 1) * (real if k in (1, 4, 5, 7) else 1.0)
        self.P = {n: crop(img, sm(k)) for k, n in ((1, "coat"), (2, "star"), (3, "inside"), (4, "legL"), (5, "legR"), (6, "strip"), (7, "hand"))}
        Cj = J["coat"]
        q, x0, y0 = self.P["coat"]
        ax = Cj["apex"][0] - x0
        h, w = q.shape[:2]
        gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
        jag = ax + 14 * np.sin(gy / 23.0) + 9 * np.sin(gy / 7.0 + 1.0)  # the seam where it opens
        k = np.clip((gx - jag) / 3 + 0.5, 0, 1)[..., None]
        self.halves = (q * (1 - k), q * k)
        hp = Cj["hips"]
        self.hipc = ((hp[0][0] + hp[1][0]) / 2, (hp[0][1] + hp[1][1]) / 2)
        self.Lg = J["legL"]["foot"][1] - J["legL"]["hip"][1]
        self.Lb = self.hipc[1] - Cj["apex"][1]
        self.Ls = J["star"]["foot"][1] - (J["star"]["c"][1] - 92) - 40
        self.Htot = self.Lg + self.Lb + self.Ls
        r = np.random.default_rng(4)
        self.order = r.permutation(len(Cj["bulbs"]))
        sq, sx0, sy0 = self.P["strip"]
        S = J["strip"]
        self.slx, self.sly0, self.sly1 = S["x"] - sx0, S["y0"] - sy0, S["y1"] - sy0

    def src(self, n, p):
        q, x0, y0 = self.P[n]
        return p[0] - x0, p[1] - y0

    def coat_img(self, q, lit, eyes, grade, t, red=0.0):
        """the coat with its bulbs lit (lit 0..1 = how many), eyes 0..1; grade darkens the branches, not the lights"""
        q = q.copy()
        if grade is not None:
            q[..., :3] *= np.array(grade, np.float32)
        Cj = self.J["coat"]
        _, x0, y0 = self.P["coat"]
        n = int(round(lit * len(Cj["bulbs"])))
        if n <= 0 and eyes <= 0:
            return q
        h, w = q.shape[:2]
        sc = 4
        g = np.zeros((h // sc + 1, w // sc + 1, 3), np.float32)
        core = np.zeros_like(g)
        for i in self.order[:n]:
            x, y, c = Cj["bulbs"][i]
            fl = 0.85 + 0.15 * math.sin(t * 9 + i * 1.7)
            col = np.array(COLS[c], np.float32) * fl
            if red:
                col = col * (1 - red) + np.array((60, 60, 255), np.float32) * red
            cv2.circle(g, (int((x - x0) / sc), int((y + 6 - y0) / sc)), 6, col.tolist(), -1, cv2.LINE_AA)
            cv2.circle(core, (int((x - x0) / sc), int((y + 6 - y0) / sc)), 2, (255, 255, 255), -1, cv2.LINE_AA)
        if eyes > 0:
            for ex, ey in Cj["eyes"]:
                cv2.ellipse(g, (int((ex - x0) / sc), int((ey - y0) / sc)), (9, 6), 0, 0, 360, (90, 110, 255), -1, cv2.LINE_AA)
                cv2.ellipse(core, (int((ex - x0) / sc), int((ey - y0) / sc)), (5, 3), 0, 0, 360, (230, 240, 255), -1, cv2.LINE_AA)
        big = cv2.resize(cv2.GaussianBlur(g, (0, 0), 3.0), (w, h), interpolation=cv2.INTER_LINEAR)
        cr = cv2.resize(cv2.GaussianBlur(core, (0, 0), 0.8), (w, h), interpolation=cv2.INTER_LINEAR)
        if eyes > 0:  # eyes are added separately so they can be on while bulbs are off
            pass
        a = q[..., 3:] / 255
        add = big * 1.25 + cr * 0.9
        q[..., :3] = np.minimum(q[..., :3] + add * a * (eyes if n == 0 else 1.0), 255 * a)
        return q

    def arm(self, L, pts, s, w=1.0):
        """the bark strip along a smooth curve through pts (screen); returns the angle at the end"""
        P = np.array(pts, np.float32)
        if len(P) == 3:
            u = np.linspace(0, 1, 40)[:, None]
            c1 = 2 * P[1] - 0.5 * (P[0] + P[2])
            C_ = (1 - u) ** 2 * P[0] + 2 * u * (1 - u) * c1 + u * u * P[2]
        else:
            C_ = P
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]
        Ltot = float(d[-1])
        q = self.P["strip"][0]
        Lsrc = self.sly1 - self.sly0
        n = max(6, int(Ltot / (22 * s))) if L is not None else 0
        kv = Ltot / Lsrc
        hs = Lsrc / max(n, 1)
        for i in range(n):
            v0 = self.sly0 + i * hs
            y0, y1 = int(max(0, v0 - hs * 0.45)), int(min(q.shape[0], v0 + hs * 1.45))
            mid = (i + 0.5) / n * Ltot
            x, y = np.interp(mid, d, C_[:, 0]), np.interp(mid, d, C_[:, 1])
            a, b = min(Ltot, mid + 14 * s), max(0, mid - 14 * s)
            dx, dy = np.interp(a, d, C_[:, 0]) - np.interp(b, d, C_[:, 0]), np.interp(a, d, C_[:, 1]) - np.interp(b, d, C_[:, 1])
            ang = math.atan2(-dx, dy)
            paste4(L, q[y0:y1], affine(s * w * (1 - 0.35 * i / n), kv, ang, self.slx, (v0 + hs / 2) - y0, x, y))
        dx, dy = C_[-1] - C_[-4]
        return math.atan2(-dx, dy)

    def draw(self, f, X, Y, h, lean=0.0, star_ang=0.0, open_=0.0, lit=0.0, eyes=0.0, breath=0.0, hipL=0.0, hipR=0.0, armL=None, armR=None, grade=None,
             alpha=1.0, mask=None, out=None, parts=("legs", "inside", "coat", "star", "arms"), t=0.0, stretch=1.0, thin=1.0, red=0.0, hand_k=1.0):
        """feet on screen (X, Y), h = height on screen (feet to star tip). armL/armR = (elbow x, y, hand x, y[, hand scale, hand turn])"""
        J, Cj = self.J, self.J["coat"]
        s = h / self.Htot
        G = None if grade is None else np.array(grade, np.float32)
        L = np.zeros((H, W, 4), np.float32)
        hipC = np.array([X, Y - self.Lg * s * stretch])
        bx, by = s * thin * (1 + 0.045 * breath), s * (1 + 0.02 * breath)
        Mb = affine(bx, by, lean, *self.src("coat", self.hipc), hipC[0], hipC[1])
        bp = lambda p: Mb @ np.float32([*self.src("coat", p), 1])
        gr = lambda q: q if G is None else np.concatenate([q[..., :3] * G, q[..., 3:]], 2)
        if "legs" in parts:
            for n, ang, hp in (("legL", hipL, Cj["hips"][0]), ("legR", hipR, Cj["hips"][1])):
                P = bp(hp)
                paste4(L, gr(self.P[n][0]), affine(s * thin, s * stretch, ang + lean * 0.3, *self.src(n, J[n]["hip"]), P[0], P[1]))
        apex = bp(Cj["apex"])
        if "inside" in parts and open_ > 0.02:
            ib = J["inside"]["box"]
            iw, ih = ib[2] - ib[0], ib[3] - ib[1]
            cw = Cj["hw"] * 1.25 * bx
            top = bp((Cj["apex"][0], Cj["apex"][1] + 150))
            Mi = affine(cw / iw, (self.hipc[1] - Cj["apex"][1] - 120) * by / ih, lean, *self.src("inside", J["inside"]["top"]), top[0], top[1])
            paste4(L, gr(self.P["inside"][0]), Mi)
            if out is not None:
                out["inside"] = (Mi @ np.float32([iw / 2, ih * 0.45, 1])).tolist()
        if "coat" in parts:
            if open_ <= 0.02:
                paste4(L, self.coat_img(self.P["coat"][0], lit, eyes, grade, t, red), Mb)
            else:
                ax, ay = self.src("coat", Cj["apex"])
                for k, sgn in ((0, -1), (1, 1)):
                    q = self.coat_img(self.halves[k], lit, eyes if k == 0 else eyes, grade, t, red)
                    a_ = sgn * 0.46 * open_
                    Mh = affine(bx * (1 - 0.15 * open_), by, lean + a_, ax, ay, apex[0], apex[1])
                    paste4(L, q, Mh)
        if "star" in parts:
            sf = J["star"]["foot"]
            paste4(L, gr(self.P["star"][0]), affine(s * 1.05, s * 1.05, lean + star_ang, *self.src("star", sf), apex[0] + 0 * s, apex[1] + 58 * s))
        sh = [bp(p) for p in Cj["shoulders"]]
        for i, a in ((0, armL), (1, armR)):
            if a and ("arms" in parts or "hands" in parts):
                ang = self.arm(L if "arms" in parts else None, [sh[i], (a[0], a[1]), (a[2], a[3])], s * 1.1)
                hk = (a[4] if len(a) > 4 else 1.0) * hand_k
                flip = -1 if i == 0 else 1
                Mh = affine(s * hk * flip, s * hk, ang + (a[5] if len(a) > 5 else 0.0), *self.src("hand", J["hand"]["wrist"]), a[2], a[3])
                paste4(L, gr(self.P["hand"][0]), Mh)
        if out is not None:
            out["apex"], out["s"] = tuple(apex), s
            out["eyes"] = [tuple(bp(e)) for e in Cj["eyes"]]
            out["base"] = tuple(bp(Cj["base"]))
            out["sh"] = [tuple(p) for p in sh]
            out["star"] = (float(apex[0]), float(apex[1] - 120 * s))
        return comp(f, L, mask, None, alpha)

    def feet_for(self, fx, fy, h, lean=0.0, stretch=1.0):
        """feet position that puts the eyes' middle on screen (fx, fy)"""
        s = h / self.Htot
        Cj = self.J["coat"]
        ey = Cj["eyes"][0][1]
        up = np.array([math.sin(lean), -math.cos(lean)])
        d = up * ((self.hipc[1] - ey) * s) + np.array([0, -self.Lg * s * stretch])
        return fx - d[0], fy - d[1]
