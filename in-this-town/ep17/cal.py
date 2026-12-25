"""THE THIRTY-SECOND (In This Town #17) as a puppet: paint_cal.py painted it in five parts, localgen.py blended them once, this file takes them apart.
- body: the long coat of calendar pages (dates written on the pages in code after the blend, so they stay sharp) and the rolled-paper neck;
- pad: the tear-off desk calendar it has for a head; its FRONT PAGE is drawn live (page()): DEC + a big red number, or the kid's face printed on it,
  the eyes looking out of the two binder holes, a mouth torn into the page with paper teeth; flip 0..1 turns the top page over on the rings;
- arms and legs: the rolled-paper tube laid along a curve; paper hands with long pointed fingers; crumpled-paper feet."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from tree import affine
from sweep import crop, paste4, comp

W, H = 1080, 1920
DAYS = ["TUE 29", "SAT 12", "MON 28", "SUN 3", "WED 31", "FRI 19", "THU 8", "MON 14", "TUE 22", "SUN 27", "SAT 5", "WED 10", "FRI 2", "THU 16",
        "MON 7", "SUN 20", "TUE 1", "SAT 26", "WED 24", "FRI 9", "THU 30", "MON 21", "SUN 13", "TUE 15", "SAT 18", "WED 17", "FRI 11", "THU 23"]


def quad(L, rgba, dst):
    """premultiplied rgba (h, w, 4) warped onto the 4 screen points dst (TL, TR, BR, BL) of the premultiplied layer L"""
    h, w = rgba.shape[:2]
    d = np.float32(dst)
    x0, y0 = max(0, int(d[:, 0].min()) - 2), max(0, int(d[:, 1].min()) - 2)
    x1, y1 = min(W, int(d[:, 0].max()) + 3), min(H, int(d[:, 1].max()) + 3)
    if x1 <= x0 + 1 or y1 <= y0 + 1:
        return
    Mp = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), d - np.float32([x0, y0]))
    o = cv2.warpPerspective(rgba, Mp, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    a = o[..., 3:] / 255
    L[y0:y1, x0:x1] = L[y0:y1, x0:x1] * (1 - a) + o


def surf_rgba(s, w, h):
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w].astype(np.float32)


IRIS = [(0.55, 0.38, 0.18), (0.30, 0.50, 0.75)]


class Cal:
    def __init__(self, d, stem="CAL", kidface=None):
        img = cv2.imread(os.path.join(d, stem + ".png"))
        lab = cv2.imread(os.path.join(d, stem + "_parts.png"), 0)
        self.J = J = json.load(open(os.path.join(d, stem + ".json")))
        if img.shape[:2] != lab.shape[:2]:
            img = cv2.resize(img, (lab.shape[1], lab.shape[0]), interpolation=cv2.INTER_AREA)
        img = self._dates(img)
        bgc = np.median(np.concatenate([img[5:60, 5:60].reshape(-1, 3), img[-60:-5, 5:60].reshape(-1, 3)]), 0)
        real = np.clip((np.linalg.norm(img.astype(np.float32) - bgc, axis=2) - 14) / 20, 0, 1)
        sm = lambda k: np.clip(cv2.GaussianBlur(cv2.erode((lab == k).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 1.0), 0, 1) * (real if k >= 4 else 1.0)
        self.P = {n: crop(img, sm(k)) for k, n in ((1, "body"), (2, "pad"), (3, "tube"), (4, "hand"), (5, "foot"))}
        B = J["body"]
        self.Lg = 660.0
        self.NK = 150.0   # the rolled-paper neck above the coat
        self.Hb = B["hip"][1] - B["neck"][1] + self.NK + 420
        self.Htot = self.Lg + self.Hb
        q, tx0, ty0 = self.P["tube"]
        T = J["tube"]
        self.tlx, self.tly0, self.tly1 = T["x"] - tx0, T["y0"] - ty0, T["y1"] - ty0
        self.kidface = kidface   # BGR crop of the kid's face for the printed page
        self.cache = {}

    def _dates(self, img):
        """write a date on most coat pages (on the lower half of each page: the row above covers the top)"""
        h, w = img.shape[:2]
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        c = cairo.Context(s)
        rng = np.random.default_rng(3)
        for i, (x, y, pw, ph, rot, tone) in enumerate(self.J["body"]["pages"]):
            if rng.random() < 0.15:
                continue
            day, num = DAYS[i % len(DAYS)].split()
            c.save(), c.translate(x, y), c.rotate(rot)
            c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            red = rng.random() < 0.3
            c.set_source_rgba(0.62 if red else 0.16, 0.10 if red else 0.14, 0.10 if red else 0.13, 0.85)
            c.set_font_size(46)
            e = c.text_extents(num)
            c.move_to(-e[4] / 2 - e[0], ph * 0.30), c.show_text(num)
            c.set_font_size(18)
            e = c.text_extents(day)
            c.move_to(-e[4] / 2 - e[0], ph * 0.30 - 50), c.show_text(day)
            c.restore()
        a = surf_rgba(s, w, h)
        al = a[..., 3:] / 255
        return np.clip(img.astype(np.float32) * (1 - al) + a[..., :3], 0, 255).astype(np.uint8)

    def src(self, n, p):
        q, x0, y0 = self.P[n]
        return p[0] - x0, p[1] - y0

    def tube(self, L, pts, s, w=1.0, taper=0.12, G=None):
        P = np.array(pts, np.float32)
        u = np.linspace(0, 1, 40)[:, None]
        c1 = 2 * P[1] - 0.5 * (P[0] + P[2])
        C_ = (1 - u) ** 2 * P[0] + 2 * u * (1 - u) * c1 + u * u * P[2]
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]
        Ltot = float(d[-1])
        q = self.P["tube"][0]
        if G is not None:
            q = np.concatenate([np.minimum(q[..., :3] * G, q[..., 3:]), q[..., 3:]], 2)
        Lsrc = self.tly1 - self.tly0
        n = max(6, int(Ltot / (26 * s + 1e-6)))
        kv = Ltot / Lsrc
        hs = Lsrc / n
        for i in range(n):
            v0 = self.tly0 + i * hs
            y0, y1 = int(max(0, v0 - hs * 0.45)), int(min(q.shape[0], v0 + hs * 1.45))
            mid = (i + 0.5) / n * Ltot
            x, y = np.interp(mid, d, C_[:, 0]), np.interp(mid, d, C_[:, 1])
            a, b = min(Ltot, mid + 14 * s), max(0, mid - 14 * s)
            dx, dy = np.interp(a, d, C_[:, 0]) - np.interp(b, d, C_[:, 0]), np.interp(a, d, C_[:, 1]) - np.interp(b, d, C_[:, 1])
            paste4(L, q[y0:y1], affine(s * w * (1 - taper * i / n), kv, math.atan2(-dx, dy), self.tlx, (v0 + hs / 2) - y0, x, y))
        dx, dy = C_[-1] - C_[-4]
        return math.atan2(-dx, dy)

    def sprite(self, L, n, p_src, X, Y, sx, sy, ang, G):
        q = self.P[n][0]
        if G is not None:
            q = np.concatenate([np.minimum(q[..., :3] * G, q[..., 3:]), q[..., 3:]], 2)
        paste4(L, q, affine(sx, sy, ang, *self.src(n, p_src), X, Y))

    # ---------------- the front page ----------------
    def page(self, w, h, kind="32", look_at=1.0, look=(0.0, 0.0), eyes=1.0, mouth=0.0, t=0.0, back=False, G=None, shade=1.0):
        """one page of the pad, w x h px, premultiplied BGRA. kind: a number ('32', '33', '31') or 'kid' (his face printed on it) or 'blank'"""
        w, h = max(8, int(w)), max(8, int(h))
        g = (1.0, 1.0, 1.0) if G is None else (float(G[2]), float(G[1]), float(G[0]))
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        c = cairo.Context(s)
        k = w / 270.0
        pg = cairo.LinearGradient(0, 0, w, h)
        b = 0.93 * shade
        pg.add_color_stop_rgba(0, b * g[0], b * 0.95 * g[1], b * 0.86 * g[2], 1)
        pg.add_color_stop_rgba(1, b * 0.84 * g[0], b * 0.80 * g[1], b * 0.72 * g[2], 1)
        c.rectangle(0, 0, w, h), c.set_source(pg), c.fill()
        if back:
            c.set_source_rgba(0.5 * g[0], 0.45 * g[1], 0.4 * g[2], 0.25), c.set_line_width(2 * k)
            for i in range(1, 6):
                c.move_to(10 * k, h * i / 6), c.line_to(w - 10 * k, h * i / 6), c.stroke()
            return surf_rgba(s, w, h)
        # the red header with DEC
        c.rectangle(0, 4 * k, w, 54 * k), c.set_source_rgba(0.74 * g[0], 0.14 * g[1], 0.12 * g[2], 1), c.fill()
        c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(30 * k)
        e = c.text_extents("DEC")
        c.move_to(w / 2 - e[4] / 2 - e[0], 44 * k), c.set_source_rgba(1 * g[0], 0.95 * g[1], 0.9 * g[2], 1), c.show_text("DEC")
        # perforation at the top
        c.set_source_rgba(0.3, 0.25, 0.2, 0.6)
        for i in range(30):
            c.arc(w * (i + 0.5) / 30, 2.5 * k, 1.2 * k, 0, 2 * math.pi), c.fill()
        mo = max(0.0, min(1.2, mouth))
        cx, cy = w / 2, h * 0.60
        if kind == "kid" and self.kidface is not None:
            kf = self.kidface
            fw, fh = int(w * 0.74), int(h * 0.62)
            im = cv2.resize(kf, (fw, fh), interpolation=cv2.INTER_AREA).astype(np.float32)
            lum = im.mean(2, keepdims=True)
            im = (lum + (im - lum) * 0.55) * np.array((0.86, 0.92, 1.0), np.float32)    # printed: a little faded, warm paper
            dots = (np.indices((fh, fw)).sum(0) % 3 == 0)[..., None] * 0.06
            im = np.clip(im * (1 - dots), 0, 255)
            fs = cairo.ImageSurface(cairo.FORMAT_ARGB32, fw, fh)
            buf = np.frombuffer(fs.get_data(), np.uint8).reshape(fh, fs.get_stride() // 4, 4)
            buf[:, :fw, :3] = im.astype(np.uint8)
            buf[:, :fw, 3] = 255
            fs.mark_dirty()
            c.set_source_surface(fs, (w - fw) / 2, h * 0.27), c.paint_with_alpha(0.92)
            c.set_source_rgba(0.3, 0.25, 0.2, 0.7), c.set_line_width(3 * k), c.rectangle((w - fw) / 2, h * 0.27, fw, fh), c.stroke()
            c.set_font_size(46 * k)
            c.move_to(w - 70 * k, h * 0.26 - 6 * k), c.set_source_rgba(0.72 * g[0], 0.10 * g[1], 0.10 * g[2], 1), c.show_text("32")
        elif kind not in ("blank",):
            c.set_font_size(170 * k)
            e = c.text_extents(kind)
            tx, ty = w / 2 - e[4] / 2 - e[0], h * 0.80
            if mo > 0.02:   # the number tears in two with the mouth
                for sg in (-1, 1):
                    c.save(), c.rectangle(0 if sg < 0 else w / 2, 0, w / 2, h), c.clip()
                    c.move_to(tx + sg * mo * 60 * k, ty - mo * 20 * k), c.text_path(kind)
                    c.set_source_rgba(0.72 * g[0], 0.10 * g[1], 0.10 * g[2], 1), c.fill(), c.restore()
            else:
                c.move_to(tx, ty), c.text_path(kind), c.set_source_rgba(0.72 * g[0], 0.10 * g[1], 0.10 * g[2], 1), c.fill()
        if mo > 0.02:   # a torn mouth with paper teeth
            rx, ry = w * 0.40 * mo, h * 0.30 * mo
            n = 18
            pts = []
            for i in range(n):
                q = 2 * math.pi * i / n
                r_ = 1.0 + (0.10 if i % 2 else -0.06)
                pts.append((cx + rx * r_ * math.cos(q), cy + ry * r_ * math.sin(q)))
            c.move_to(*pts[0])
            for p in pts[1:]:
                c.line_to(*p)
            c.close_path()
            hg = cairo.RadialGradient(cx, cy, 0, cx, cy, rx)
            hg.add_color_stop_rgba(0, 0.30, 0.03, 0.03, 1), hg.add_color_stop_rgba(1, 0.03, 0.01, 0.01, 1)
            c.set_source(hg), c.fill()
            nt = 16
            for i in range(nt):
                q = 2 * math.pi * (i + 0.5) / nt
                px, py = cx + rx * math.cos(q), cy + ry * math.sin(q)
                tx, ty = cx + rx * 0.55 * math.cos(q), cy + ry * 0.55 * math.sin(q)
                nx, ny = -math.sin(q), math.cos(q)
                ww = 0.16 * rx
                c.move_to(px + nx * ww, py + ny * ww * ry / rx), c.line_to(tx, ty), c.line_to(px - nx * ww, py - ny * ww * ry / rx), c.close_path()
                c.set_source_rgba(0.93 * g[0], 0.89 * g[1], 0.78 * g[2], 1), c.fill_preserve()
                c.set_source_rgba(0.35, 0.3, 0.25, 1), c.set_line_width(1.2 * k), c.stroke()
        # the binder holes, with eyes looking out of them
        for i, hx in enumerate((70 * k, w - 70 * k)):
            hy, R = 30 * k, 19 * k * (1 + 0.25 * mo)
            c.arc(hx, hy, R * 1.12, 0, 2 * math.pi), c.set_source_rgba(0.05, 0.03, 0.03, 1), c.fill()
            if eyes > 0.02:
                er = R * 0.95 * eyes
                bg = cairo.RadialGradient(hx - er * 0.3, hy - er * 0.35, er * 0.1, hx, hy, er)
                bg.add_color_stop_rgba(0, 1.0 * g[0], 0.98 * g[1], 0.95 * g[2], 1), bg.add_color_stop_rgba(1, 0.62 * g[0], 0.50 * g[1], 0.48 * g[2], 1)
                c.arc(hx, hy, er, 0, 2 * math.pi), c.set_source(bg), c.fill()
                rngd = ((-0.8, -0.3), (0.7, 0.5))[i]
                dx = rngd[0] * (1 - look_at) + look[0] * look_at + 0.05 * math.sin(t * 7 + i)
                dy = rngd[1] * (1 - look_at) + look[1] * look_at
                ir = er * 0.55
                ix, iy = hx + dx * er * 0.42, hy + dy * er * 0.42
                col = IRIS[i]
                c.arc(ix, iy, ir, 0, 2 * math.pi), c.set_source_rgba(col[0] * g[0], col[1] * g[1], col[2] * g[2], 1), c.fill()
                c.arc(ix, iy, ir * 0.5, 0, 2 * math.pi), c.set_source_rgba(0.02, 0.02, 0.02, 1), c.fill()
                c.arc(ix - ir * 0.3, iy - ir * 0.35, max(1.0, ir * 0.22), 0, 2 * math.pi), c.set_source_rgba(1, 1, 1, 0.95), c.fill()
        return surf_rgba(s, w, h)

    def pad_quad(self, M):
        """the front face corners on screen for the pad affine M"""
        F = np.float32([[*self.src("pad", p), 1] for p in self.J["pad"]["face"]])
        return (M @ F.T).T

    def head(self, L, M, s, kind="32", under="32", flip=0.0, look_at=1.0, look=(0.0, 0.0), eyes=1.0, mouth=0.0, t=0.0, G=None, glint=0.0):
        """the pad sprite + its front page; flip 0..1 turns the top page (kind) over on the rings to show the next one (under)"""
        q = self.P["pad"][0]
        if G is not None:
            q = np.concatenate([np.minimum(q[..., :3] * G, q[..., 3:]), q[..., 3:]], 2)
        paste4(L, q, M)
        TL, TR, BR, BL = self.pad_quad(M)
        pw = float(np.linalg.norm(TR - TL))
        ph = float(np.linalg.norm(BL - TL))
        sc = 1.0
        if flip <= 0.001:
            quad(L, self.page(pw * sc, ph * sc, kind, look_at, look, eyes, mouth, t, G=G), [TL, TR, BR, BL])
            return
        quad(L, self.page(pw * sc, ph * sc, under, look_at, look, eyes, mouth, t, G=G), [TL, TR, BR, BL])
        u = min(1.0, flip)
        cth = math.cos(math.pi * u)
        wide = 1 + 0.30 * math.sin(math.pi * u)
        down = BL - TL
        mid_top = (TL + TR) / 2
        bl = TL + down * cth
        br = TR + down * cth
        bm = (bl + br) / 2
        bl, br = bm + (bl - bm) * wide, bm + (br - bm) * wide
        sh = 1 - 0.35 * math.sin(math.pi * u)
        if cth >= 0:
            quad(L, self.page(pw, ph, kind, look_at, look, eyes, 0.0, t, G=G, shade=sh), [TL, TR, br, bl])
        else:
            quad(L, self.page(pw, ph, kind, back=True, G=G, shade=sh * 0.9), [bl, br, TR, TL])

    def draw(self, f, X, Y, h, lean=0.0, head_ang=0.0, breath=0.0, sit=False, legs=None, armL=None, armR=None, kind="32", under=None, flip=0.0,
             look_at=1.0, look=(0.0, 0.0), eyes=1.0, mouth=0.0, grade=None, alpha=1.0, mask=None, out=None, t=0.0, body=True, head_scale=1.3, neck=1.0):
        """standing: feet at screen (X, Y). h = standing height on screen (feet to the top of the rings).
        legs = ((kneeLx, kneeLy, footLx, footLy), (...R)); armL/armR = (elbow x, y, hand x, y[, turn])"""
        J, B = self.J, self.J["body"]
        s = h / self.Htot
        G = None if grade is None else np.array(grade, np.float32)
        L = np.zeros((H, W, 4), np.float32)
        hip = np.array([X, Y - (0.0 if sit else self.Lg * s)])
        Mb = affine(s, s * (1 + 0.015 * breath), lean, *self.src("body", B["hip"]), hip[0], hip[1])
        bp = lambda p: Mb @ np.float32([*self.src("body", p), 1])
        if not sit:
            for i, hp in enumerate(B["hips"]):
                P = bp(hp)
                if legs:
                    kx, ky, fx_, fy_ = legs[i]
                    pts = [P, (kx, ky), (fx_, fy_)]
                else:
                    fx_, fy_ = P[0] + (-40 if i == 0 else 40) * s, Y
                    pts = [P, (P[0] + (-10 if i == 0 else 10) * s, (P[1] + Y) / 2), (fx_, fy_)]
                self.tube(L, pts, s, 1.1, 0.25, G)
                self.sprite(L, "foot", J["foot"]["ankle"], fx_ + (16 * s if i else -16 * s), fy_ - 4 * s, s * (1 if i else -1), s, 0.0, G)
        sh = [bp(p) for p in B["shoulders"]]
        # arms behind the coat edge first
        hands = []
        for i, a in ((0, armL), (1, armR)):
            if not a:
                continue
            ang = self.tube(L, [sh[i], (a[0], a[1]), (a[2], a[3])], s * 0.9, 0.95, 0.30, G)
            turn = a[4] if len(a) > 4 else 0.0
            flipx = -1 if i == 0 else 1
            self.sprite(L, "hand", J["hand"]["wrist"], a[2], a[3], s * 0.70 * flipx, s * 0.70, ang + turn, G)
            hands.append((a[2], a[3]))
        if body:
            q = self.P["body"][0]
            if G is not None:
                q = np.concatenate([np.minimum(q[..., :3] * G, q[..., 3:]), q[..., 3:]], 2)
            paste4(L, q, Mb)
        n0 = bp(B["neck"])
        up = np.float32([math.sin(lean + 0.5 * head_ang), -math.cos(lean + 0.5 * head_ang)])
        nk = n0 + up * self.NK * s * neck
        self.tube(L, [n0 + up * 20 * s, (n0 + nk) / 2 + np.float32([6 * s * math.sin(t * 1.3), 0]), nk], s * 0.8, 0.9, 0.05, G)
        hs = s * head_scale
        Mh = affine(hs, hs, lean + head_ang, *self.src("pad", J["pad"]["neck"]), nk[0], nk[1])
        self.head(L, Mh, hs, kind, under or kind, flip, look_at, look, eyes, mouth, t, G)
        TL, TR, BR, BL = self.pad_quad(Mh)
        if out is not None:
            out.update(s=s, hip=tuple(hip), sh=[tuple(p) for p in sh], hands=hands, neck=tuple(nk), face=[tuple(p) for p in (TL, TR, BR, BL)],
                       top=(float((TL[0] + TR[0]) / 2), float(min(TL[1], TR[1]) - 40 * hs)), chest=tuple(bp(B["chest"])))
        return comp(f, L, mask, None, alpha)

    def feet_for_face(self, fx, fy, h, lean=0.0):
        """feet position that puts the middle of the front page on screen (fx, fy) when standing"""
        s = h / self.Htot
        B, Pd = self.J["body"], self.J["pad"]
        fc = np.mean(np.float32(Pd["face"]), 0)
        dy_head = (Pd["neck"][1] - fc[1]) * s
        d = dy_head * 1.3 + self.NK * s + (B["hip"][1] - B["neck"][1]) * s + self.Lg * s
        return fx, fy + d
