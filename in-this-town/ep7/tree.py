"""Tree forty-one (In This Town #7): a Christmas tree too tall for its row, on two long bark legs in red rubber boots. Painted + blended once (paint_tree.py), then
taken apart: the bulbs are switched one by one, the legs have hips and knees (walk, tap, run), its eyes and its mouth of bulbs are drawn live."""
import math, os
import cairocffi as cairo
import cv2
import numpy as np

W, H = 1080, 1920


def affine(sx, sy, ang, px, py, X, Y):
    """source pixel (px,py) lands on screen (X,Y), turned by ang (radians), scaled"""
    c, s = math.cos(ang), math.sin(ang)
    return np.float32([[c * sx, -s * sy, X - c * sx * px + s * sy * py], [s * sx, c * sy, Y - s * sx * px - c * sy * py]])


def paste(f, rgba, M, alpha=1.0, gain=None):
    """premultiplied float rgba (alpha 0..255) over f; only the touched box is computed"""
    h, w = rgba.shape[:2]
    c = (M @ np.float32([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]]).T).T
    x0, y0 = max(0, int(c[:, 0].min()) - 2), max(0, int(c[:, 1].min()) - 2)
    x1, y1 = min(W, int(c[:, 0].max()) + 3), min(H, int(c[:, 1].max()) + 3)
    if x1 <= x0 or y1 <= y0:
        return f
    M2 = M.copy()
    M2[:, 2] -= (x0, y0)
    sc = math.sqrt(abs(M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0]))
    o = cv2.warpAffine(rgba, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_AREA if sc < 0.5 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = o[..., 3:] / 255 * alpha
    col = o[..., :3] * alpha
    if gain is not None:
        col = np.minimum(col * gain, 255 * a)
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - a) + col
    return f


def prem(q):
    q = q.astype(np.float32)
    q[..., :3] *= q[..., 3:] / 255
    return q


class Tree:
    """files in d: tree_body.png, tree_legL.png, tree_legR.png (BGRA, one common canvas), tree.json = joints"""

    def __init__(self, d, J, seed=4, groups=26):
        self.J = J
        rd = lambda n: cv2.imread(os.path.join(d, n), -1)
        b = rd("tree_body.png")
        ys, xs = np.where(b[..., 3] > 4)
        self.ox, self.oy = max(0, xs.min() - 4), max(0, ys.min() - 4)
        b = b[self.oy:ys.max() + 4, self.ox:xs.max() + 4]
        rgb = b[..., :3].astype(np.float32)
        h, w = b.shape[:2]
        glow, spots, wire = np.zeros((h, w, 3), np.float32), np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.uint8)
        COLS = [(60, 190, 255), (70, 70, 255), (90, 235, 90), (255, 170, 70), (60, 190, 255)]  # BGR: warm, red, green, blue, warm
        off = np.zeros((h, w), np.float32)
        pts = [(x - self.ox, y - self.oy, c) for x, y, c in J["bulbs"]]
        for (xa, ya, _), (xb, yb, _) in zip(pts, pts[1:]):
            if abs(ya - yb) < 60:
                cv2.ellipse(wire, (int((xa + xb) / 2), int((ya + yb) / 2) - 4), (int(abs(xb - xa) / 2) + 1, 12), math.degrees(math.atan2(yb - ya, xb - xa)), 0, 180, 255, 2, cv2.LINE_AA)
        for x, y, c in pts:
            col = np.array(COLS[c], np.float32)
            R = 70
            x0, x1, y0, y1 = int(max(0, x - R)), int(min(w, x + R)), int(max(0, y - R)), int(min(h, y + R))
            gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            d2 = (gx - x) ** 2 + (gy - y) ** 2
            glow[y0:y1, x0:x1] += (np.exp(-d2 / (2 * 22.0 ** 2)) * 0.55 + np.exp(-d2 / (2 * 8.0 ** 2)) * 0.7)[..., None] * col
            core = np.clip(1.15 - ((gx - x) / 5.5) ** 2 - ((gy - y) / 8.0) ** 2, 0, 1)
            spots[y0:y1, x0:x1] = np.maximum(spots[y0:y1, x0:x1], core[..., None] * (col * 0.35 + 165))
            off[y0:y1, x0:x1] = np.maximum(off[y0:y1, x0:x1], np.clip(1.15 - ((gx - x) / 5.0) ** 2 - ((gy - y) / 7.5) ** 2, 0, 1))
        wr = wire.astype(np.float32)[..., None] / 255
        base = rgb * (1 - 0.55 * wr)
        lit = np.clip(base * 1.30 + 6 + glow * (0.35 + base / 255 * 1.3), 0, 255)
        lit = np.maximum(lit, spots)
        lum = rgb.mean(2, keepdims=True)
        dk = np.clip(base, 0, 200) * 0.30 + lum * 0.05
        dk = dk * (1 - off[..., None]) + np.array([52, 46, 40], np.float32) * off[..., None]
        dk *= np.array([1.25, 0.95, 0.78], np.float32)  # cold
        star = (np.mgrid[0:h, 0:w][0] < 0.075 * h)
        self.lit, self.dark = prem(np.dstack([lit, b[..., 3]])), prem(np.dstack([dk, b[..., 3]]))
        r = np.random.default_rng(seed)
        cen = np.stack([r.uniform(0.05 * w, 0.95 * w, groups), (np.arange(groups) + 0.5) / groups * h], 1)  # which group of bulbs lights which part
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        near = np.stack([((xx - cx) / (0.42 * w)) ** 2 + ((yy - cy) / (0.10 * h)) ** 2 for cx, cy in cen], -1)
        self.grp = np.argmin(near, -1).astype(np.int32)
        self.groups, self.cen = groups, cen
        self.legs = {}
        for s in "LR":
            q = prem(rd(f"tree_leg{s}.png"))
            kx, ky = J["knee" + s]
            up, lo = q.copy(), q.copy()
            hh = q.shape[0]
            ramp = np.clip((np.arange(hh) - ky) / 14.0, -1, 1)
            up *= np.clip(0.5 - ramp, 0, 1)[:, None, None]
            lo *= np.clip(ramp + 1.5, 0, 1)[:, None, None]
            self.legs[s] = (self._crop(up), self._crop(lo))

    @staticmethod
    def _crop(q):
        ys, xs = np.where(q[..., 3] > 2)
        x0, y0 = max(0, xs.min() - 3), max(0, ys.min() - 3)
        return q[y0:ys.max() + 4, x0:xs.max() + 4].copy(), x0, y0

    def body(self, on=None, twinkle=0.0, t=0.0):
        """on = per group brightness 0..1"""
        on = np.ones(self.groups, np.float32) if on is None else np.asarray(on, np.float32)
        if twinkle:
            on = on * (1 - twinkle * (0.5 + 0.5 * np.sin(t * 5.0 + np.arange(self.groups) * 2.4)) ** 3)
        m = cv2.GaussianBlur(on[self.grp], (0, 0), 9)[..., None]
        return self.dark * (1 - m) + self.lit * m

    def draw(self, f, x, y, s, t=0.0, lean=0.0, hipL=0.0, kneeL=0.0, hipR=0.0, kneeR=0.0, on=None, twinkle=0.35, grade=None, eyes=0.0, mouth=0.0, look=(0, 0), squash=1.0, legs=True, alpha=1.0, lid=0.0):
        """(x, y) = where the hips (under the branches) are on screen, s = scale of the painted canvas. Angles in radians, knee bends backwards"""
        J = self.J
        hx, hy = J["hip"]
        if legs:
            for sd, hp, kn in (("R", hipR, kneeR), ("L", hipL, kneeL)):
                (up, ux, uy), (lo, lx, ly) = self.legs[sd]
                jx, jy = J["hip" + sd]
                kx, ky = J["knee" + sd]
                c, sn = math.cos(lean), math.sin(lean)
                X = x + ((jx - hx) * c - (jy - hy) * sn) * s
                Y = y + ((jx - hx) * sn + (jy - hy) * c) * s
                a = hp
                KX, KY = X + (math.cos(a) * (kx - jx) - math.sin(a) * (ky - jy)) * s, Y + (math.sin(a) * (kx - jx) + math.cos(a) * (ky - jy)) * s
                f = paste(f, lo, affine(s, s, a + kn, kx - lx, ky - ly, KX, KY), alpha, grade)
                f = paste(f, up, affine(s, s, a, jx - ux, jy - uy, X, Y), alpha, grade)
        b = self.body(on, twinkle, t)
        if eyes > 0 or mouth > 0:
            b = self._face(b, eyes, mouth, look, t, lid)
        return paste(f, b, affine(s, s * squash, lean, hx - self.ox, hy - self.oy, x, y), alpha, grade)

    def _face(self, b, eyes, mouth, look, t, lid=0.0):
        J = self.J
        fx, fy, r = J["face"][0] - self.ox, J["face"][1] - self.oy, J["face"][2]
        x0, x1, y0, y1 = int(max(0, fx - 2.4 * r)), int(min(b.shape[1], fx + 2.4 * r)), int(max(0, fy - 2 * r)), int(min(b.shape[0], fy + 3.2 * r))
        roi = np.ascontiguousarray(b[y0:y1, x0:x1].clip(0, 255).astype(np.uint8))
        h, w = roi.shape[:2]
        sf = cairo.ImageSurface.create_for_data(memoryview(roi.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
        c = cairo.Context(sf)
        c.set_operator(cairo.OPERATOR_ATOP)
        cx, cy = fx - x0, fy - y0
        lx, ly = look[0] * r, look[1] * r

        def blob(x, y, rx, ry, col, a0, hard=0.55):
            c.save()
            c.translate(x, y), c.scale(rx, ry)
            g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
            g.add_color_stop_rgba(0, *col, a0), g.add_color_stop_rgba(hard, *col, a0), g.add_color_stop_rgba(1, *col, 0)
            c.set_source(g), c.arc(0, 0, 1, 0, 2 * math.pi), c.fill()
            c.restore()

        e = min(1.0, max(eyes, mouth))
        for sd in (-1, 1):
            blob(cx + sd * 0.62 * r, cy, 0.62 * r, 0.56 * r, (0.01, 0.02, 0.01), 0.97 * e, 0.6)
        if mouth > 0:
            my, mw, mh = cy + 1.45 * r, 1.45 * r, (0.18 + 0.75 * mouth) * r
            blob(cx, my, mw * 1.12, mh * 1.22, (0.01, 0.015, 0.01), 0.98 * min(1, mouth * 3), 0.80)
            N = 8
            for row, sg in ((0, -1), (1, 1)):  # bulbs for teeth
                for i in range(N):
                    u = -1 + 2 * (i + 0.5) / N
                    tx, ty = cx + u * mw * 0.84, my + sg * mh * 0.80 * math.sqrt(max(0.0, 1 - (u * 0.9) ** 2))
                    col = ((1, 0.80, 0.30), (1, 0.28, 0.20), (0.45, 1, 0.45), (0.45, 0.75, 1))[(i + row) % 4]
                    blob(tx, ty, 0.30 * r, 0.32 * r, col, 0.40 * min(1, mouth * 3), 0.0)
                    blob(tx, ty, 0.125 * r, 0.17 * r, tuple(min(1, v * 0.6 + 0.4) for v in col), min(1, mouth * 3), 0.75)
        if eyes > 0:
            for sd in (-1, 1):
                ex_, ey_ = cx + sd * 0.62 * r + lx, cy + ly
                blob(ex_, ey_, 0.55 * r, 0.55 * r, (1, 0.93, 0.72), 0.55 * eyes, 0.0)
                blob(ex_, ey_, 0.23 * r, 0.23 * r * max(0.06, 1 - lid), (1, 0.99, 0.94), eyes, 0.75)
        sf.flush()
        b = b.copy()
        b[y0:y1, x0:x1] = roi
        return b


def run_pose(ph):
    """legs of a run, ph in steps (one boot lands on every whole number)"""
    a = ph * math.pi
    hl, hr = 0.62 * math.sin(a), 0.62 * math.sin(a + math.pi)
    kl, kr = 0.12 + 1.15 * max(0.0, math.cos(a)) ** 1.2, 0.12 + 1.15 * max(0.0, math.cos(a + math.pi)) ** 1.2
    return dict(hipL=-hl, kneeL=kl, hipR=-hr, kneeR=kr), 26 * abs(math.sin(a))
