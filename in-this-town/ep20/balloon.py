"""THE FIFTH BALLOON (In This Town #18) as a puppet: paint_balloon.py painted it in parts (glossy black latex, shaded from real normals), this file puts
them together every frame.
- torso: five round black balloons (ME written on each in silver marker, in code, so it stays sharp);
- arms and legs: the one long twisted balloon laid bone by bone, a pinched bulb at every joint; hands of long thin finger balloons; balloon feet;
- head: the big round black balloon tied off at the bottom; its face is drawn live in silver marker (eyes that look round, a grin), ME on its forehead;
  breath swells it; mouth 0..1 opens the marker grin into a real round hole with a rubber lip (it breathes IN);
- a black-and-gold party hat; Bal.party() draws an ordinary party balloon (gold/black/red, a name in marker, a string, or a printed face)."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from tree import affine
from sweep import crop, paste4, comp

W, H = 1080, 1920


def surf_rgba(s, w, h):
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w].astype(np.float32)


def marker_text(img, txt, x, y, size, rot=0.0, col=(0.86, 0.88, 0.92), squash=1.0, alpha=0.95):
    """silver paint-marker writing on the painted sheet (BGR uint8/float), Caveat bold"""
    h, w = img.shape[:2]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(s)
    c.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    e = c.text_extents(txt)
    c.translate(x, y), c.rotate(rot), c.scale(1.0, squash)
    c.move_to(-e[4] / 2 - e[0], e[3] / 2 - (e[3] + e[1]))
    c.text_path(txt)
    c.set_source_rgba(0.05, 0.05, 0.06, 0.35 * alpha), c.set_line_width(size * 0.06), c.stroke_preserve()
    c.set_source_rgba(col[2], col[1], col[0], alpha), c.fill()
    a = surf_rgba(s, w, h)
    al = a[..., 3:] / 255
    return np.clip(img.astype(np.float32) * (1 - al) + a[..., :3], 0, 255)


class Bal:
    def __init__(self, d, stem="BAL", kidface=None):
        img = cv2.imread(os.path.join(d, stem + ".png"))
        if img is None:
            img = cv2.imread(os.path.join(d, stem + "_paint.png"))
        lab = cv2.imread(os.path.join(d, stem + "_parts.png"), 0)
        self.J = J = json.load(open(os.path.join(d, stem + ".json")))
        if img.shape[:2] != lab.shape[:2]:
            img = cv2.resize(img, (lab.shape[1], lab.shape[0]), interpolation=cv2.INTER_AREA)
        img = img.astype(np.float32)
        for x, y, k in J["torso"]["me"]:                     # every balloon on it says ME
            img = marker_text(img, "ME", x, y, 92 * k, -0.12 + 0.05 * (x % 3))
        hx, hy = J["head"]["me"]
        img = marker_text(img, "ME", hx, hy - 22, 92, -0.06)
        sx, sy0, sy1 = J["seg"]["x"], J["seg"]["y0"], J["seg"]["y1"]
        img = marker_text(img, "ME", sx, (sy0 + sy1) / 2, 50, -1.5708)
        img = np.clip(img, 0, 255).astype(np.uint8)
        sm = lambda k: np.clip(cv2.GaussianBlur(cv2.erode((lab == k).astype(np.float32), np.ones((3, 3), np.uint8)), (0, 0), 0.9), 0, 1)
        self.P = {n: crop(img, sm(k)) for k, n in ((1, "torso"), (2, "head"), (3, "seg"), (4, "hand"), (5, "foot"), (6, "gold"), (7, "black"), (8, "hat"))}
        T = J["torso"]
        self.LEG = 330.0        # thigh = shin, sheet px
        self.ARM = 300.0
        self.NK = 70.0
        self.Lg = 2 * self.LEG + 36
        self.Hhead = J["head"]["knot"][1] - J["head"]["top"][1]
        self.Htot = self.Lg + (T["hip"][1] - T["neck"][1]) + self.NK + self.Hhead
        self.kidface = kidface
        self.cache = {}

    def src(self, n, p):
        q, x0, y0 = self.P[n]
        return p[0] - x0, p[1] - y0

    def _g(self, n, G):
        q = self.P[n][0]
        if G is None:
            return q
        k = (n, tuple(np.round(G, 3)))
        if k not in self.cache:
            self.cache[k] = np.concatenate([np.minimum(q[..., :3] * G, q[..., 3:]), q[..., 3:]], 2)
        return self.cache[k]

    def seg(self, L, p0, p1, s, w=1.0, G=None):
        """the long twisted balloon from p0 to p1 (screen), s = sheet->screen scale"""
        S = self.J["seg"]
        p0, p1 = np.float32(p0), np.float32(p1)
        d = p1 - p0
        Lb = float(np.hypot(*d)) + 1e-3
        ang = math.atan2(-d[0], d[1])
        sx, sy = self.src("seg", (S["x"], S["y0"]))
        paste4(L, self._g("seg", G), affine(s * w, Lb / (S["y1"] - S["y0"]), ang, sx, sy, p0[0], p0[1]))
        return ang

    def bulb(self, L, p, s, ang=0.0, G=None, k=1.0):
        """a pinched twist between two segments"""
        S = self.J["seg"]
        sx, sy = self.src("seg", (S["x"], (S["y0"] + S["y1"]) / 2))
        paste4(L, self._g("seg", G), affine(s * 1.15 * k, s * 70 / (S["y1"] - S["y0"]) * k, ang, sx, sy, p[0], p[1]))

    def sprite(self, L, n, p_src, X, Y, sx, sy, ang, G=None):
        paste4(L, self._g(n, G), affine(sx, sy, ang, *self.src(n, p_src), X, Y))

    def face(self, L, Mh, hs, look_at=1.0, look=(0.0, 0.0), eyes=1.0, mouth=0.0, grin=1.0, t=0.0, G=None, wide=0.0):
        """silver-marker eyes and grin on the head balloon; mouth > 0: the grin opens into a round hole with a rubber lip"""
        Jh = self.J["head"]
        g = (1.0, 1.0, 1.0) if G is None else (float(G[2]), float(G[1]), float(G[0]))
        P = lambda p: Mh @ np.float32([*self.src("head", p), 1])
        ang = math.atan2(Mh[1, 0], Mh[0, 0])
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        silver = (0.90 * g[0], 0.91 * g[1], 0.94 * g[2])
        lw = 9 * hs
        mo = max(0.0, min(1.3, mouth))
        for i, e in enumerate(Jh["eyes"]):
            ex, ey = P(e)
            r = (30 + 10 * wide + 8 * mo) * hs * (1.0 if i == 0 else 0.88)
            c.save(), c.translate(ex, ey), c.rotate(ang)
            c.scale(1.0, 1.12)
            if eyes > 0.02:   # the white of a marker-drawn eye, a wobbly ring
                c.new_path()
                for j in range(25):
                    q = 2 * math.pi * j / 24
                    rr = r * (1 + 0.05 * math.sin(q * 3 + i))
                    (c.line_to if j else c.move_to)(rr * math.cos(q), rr * math.sin(q) * max(0.08, eyes))
                c.close_path()
                c.set_source_rgba(*silver, 0.25), c.fill_preserve()
                c.set_source_rgba(*silver, 1), c.set_line_width(lw), c.stroke()
                rngd = ((-0.6, -0.3), (0.55, 0.45))[i]
                dx = rngd[0] * (1 - look_at) + look[0] * look_at + 0.06 * math.sin(t * 5 + i)
                dy = rngd[1] * (1 - look_at) + look[1] * look_at
                pr = r * (0.20 - 0.08 * wide)
                c.arc(dx * r * 0.45, dy * r * 0.45 * max(0.1, eyes), pr * max(0.2, eyes), 0, 2 * math.pi)
                c.set_source_rgba(*silver, 1), c.fill()
            else:
                c.move_to(-r, 0), c.line_to(r, 0), c.set_source_rgba(*silver, 1), c.set_line_width(lw), c.stroke()
            c.restore()
            sg = -1 if i == 0 else 1   # a slanted marker brow: angry, inner end low
            c.save(), c.translate(ex, ey), c.rotate(ang)
            c.move_to(sg * 1.25 * r, -1.55 * r - 6 * hs * wide), c.line_to(-sg * 0.85 * r, -0.95 * r - 10 * hs * wide)
            c.set_source_rgba(*silver, 1), c.set_line_width(lw * 1.1), c.set_line_cap(cairo.LINE_CAP_ROUND), c.stroke()
            c.restore()
        mx, my = P(Jh["mouth"])
        c.save(), c.translate(mx, my), c.rotate(ang)
        if mo > 0.02:   # a round hole in the balloon, a rubber lip, dark inside: it breathes in
            rx, ry = (40 + 70 * mo) * hs, (16 + 78 * mo) * hs
            hg = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
            hg.add_color_stop_rgba(0, 0.0, 0.0, 0.0, 1), hg.add_color_stop_rgba(0.8, 0.07, 0.03, 0.05, 1), hg.add_color_stop_rgba(1, 0.20, 0.13, 0.16, 1)
            c.save(), c.scale(1, ry / rx), c.arc(0, 0, rx, 0, 2 * math.pi), c.restore()
            c.set_source(hg), c.fill()
            c.save(), c.scale(1, ry / rx), c.arc(0, 0, rx, 0, 2 * math.pi), c.restore()
            c.set_source_rgba(0.30 * g[0], 0.24 * g[1], 0.28 * g[2], 1), c.set_line_width(13 * hs), c.stroke()
            c.save(), c.scale(1, ry / rx), c.arc(0, 0, rx * 0.98, math.pi * 1.1, math.pi * 1.6), c.restore()
            c.set_source_rgba(0.85, 0.85, 0.9, 0.55), c.set_line_width(4 * hs), c.stroke()
            # the marker grin, stretched round the hole
            c.save(), c.scale(1, ry / rx), c.arc(0, 0, rx * 1.18, math.pi * 0.15, math.pi * 0.85), c.restore()
            c.set_source_rgba(*silver, 0.9), c.set_line_width(lw), c.stroke()
        else:
            Wm = 132 * hs * (0.9 + 0.1 * grin)       # a far too wide stitched grin, ear to ear
            up = lambda x: -26 * hs + 22 * hs * grin * (1 - (x / Wm) ** 2)
            lo = lambda x: -26 * hs + (34 + 52 * grin) * hs * (1 - (x / Wm) ** 2)
            c.set_source_rgba(*silver, 1), c.set_line_width(lw), c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_line_join(cairo.LINE_JOIN_ROUND)
            for fn in (up, lo):
                c.new_path()
                for j in range(31):
                    x = -Wm + 2 * Wm * j / 30
                    (c.line_to if j else c.move_to)(x, fn(x))
                c.stroke()
            for j in range(1, 10):    # the teeth: marker lines between the lips
                x = -Wm + 2 * Wm * j / 10
                c.move_to(x, up(x)), c.line_to(x * 1.02, lo(x)), c.set_line_width(lw * 0.7), c.stroke()
        c.restore()
        a = surf_rgba(s, W, H)
        al = a[..., 3:] / 255
        L[:] = L * (1 - al) + a

    def draw(self, f, X, Y, h, lean=0.0, head_ang=0.0, breath=0.0, armL=None, armR=None, legs=None, look_at=1.0, look=(0.0, 0.0), eyes=1.0,
             mouth=0.0, grin=1.0, wide=0.0, grade=None, alpha=1.0, mask=None, out=None, t=0.0, head_scale=1.0, swell=0.0, hat=True, body=True, legs_on=True):
        """standing: feet at screen (X, Y); h = height on screen from the feet to the top of the head balloon (not the hat).
        legs = ((kneeLx, kneeLy, footLx, footLy), (...R)); armL/armR = (elbow x, y, hand x, y[, turn])"""
        J, T = self.J, self.J["torso"]
        s = h / self.Htot
        G = None if grade is None else np.array(grade, np.float32)
        L = np.zeros((H, W, 4), np.float32)
        hip = np.array([X, Y - self.Lg * s])
        Mt = affine(s * (1 + 0.010 * breath), s * (1 + 0.014 * breath), lean, *self.src("torso", T["hip"]), hip[0], hip[1])
        tp = lambda p: Mt @ np.float32([*self.src("torso", p), 1])
        if legs_on:
            for i, hp in enumerate(T["hips"]):
                P = tp(hp)
                sg = -1 if i == 0 else 1
                if legs:
                    kx, ky, fx_, fy_ = legs[i]
                else:
                    kx, ky, fx_, fy_ = P[0] + sg * 22 * s, (P[1] + Y) / 2, P[0] + sg * 46 * s, Y - 34 * s
                a1 = self.seg(L, P, (kx, ky), s, 1.0, G)
                a2 = self.seg(L, (kx, ky), (fx_, fy_), s, 0.95, G)
                self.bulb(L, (kx, ky), s, (a1 + a2) / 2, G)
                self.sprite(L, "foot", J["foot"]["ankle"], fx_ + sg * 8 * s, fy_ - 6 * s, s * 0.9 * sg, s * 0.9, 0.0, G)
        sh = [tp(p) for p in T["shoulders"]] if "shoulders" in T else [tp(p) for p in T["sh"]]
        hands = []
        arms = []
        for i, a in ((0, armL), (1, armR)):
            sg = -1 if i == 0 else 1
            if not a:
                a = (sh[i][0] + sg * 46 * s, sh[i][1] + self.ARM * s, sh[i][0] + sg * 70 * s, sh[i][1] + 2 * self.ARM * s)
            arms.append((i, a))
        for i, a in arms:   # arms behind the torso
            a1 = self.seg(L, sh[i], (a[0], a[1]), s, 0.9, G)
            a2 = self.seg(L, (a[0], a[1]), (a[2], a[3]), s, 0.85, G)
            self.bulb(L, (a[0], a[1]), s, (a1 + a2) / 2, G, 0.9)
            turn = a[4] if len(a) > 4 else 0.0
            self.sprite(L, "hand", J["hand"]["wrist"], a[2], a[3], s * 0.85 * (-1 if i == 0 else 1), s * 0.85, a2 + turn, G)
            hands.append((float(a[2]), float(a[3])))
        if body:
            paste4(L, self._g("torso", G), Mt)
            for p in sh:
                self.bulb(L, p, s, 1.5708, G, 1.1)
        n0 = tp(T["neck"])
        up = np.float32([math.sin(lean + 0.5 * head_ang), -math.cos(lean + 0.5 * head_ang)])
        nk = n0 + up * self.NK * s
        self.seg(L, n0 + up * 10 * s, nk, s, 0.8, G)
        hs = s * head_scale * (1 + 0.05 * breath + swell)
        Mh = affine(hs, hs * (1 + 0.02 * breath), lean + head_ang, *self.src("head", J["head"]["knot"]), nk[0], nk[1])
        paste4(L, self._g("head", G), Mh)
        self.face(L, Mh, hs, look_at, look, eyes, mouth, grin, t, G, wide)
        Ph = lambda p: Mh @ np.float32([*self.src("head", p), 1])
        top = Ph(J["head"]["top"])
        if hat:
            Jt = J["hat"]
            self.sprite(L, "hat", Jt["base"], top[0] + 70 * hs * math.cos(lean + head_ang), top[1] + 34 * hs, hs * 0.75, hs * 0.75, lean + head_ang + 0.38, G)
        if out is not None:
            out.update(s=s, hs=hs, hip=tuple(hip), sh=[tuple(p) for p in sh], hands=hands, neck=tuple(nk), head=tuple(Ph(J["head"]["c"])),
                       top=(float(top[0]), float(top[1])), chest=tuple(tp(T["chest"])), mouth=tuple(Ph(J["head"]["mouth"])), Mh=Mh)
        return comp(f, L, mask, None, alpha)

    def feet_for_head(self, hx, hy, h):
        """feet that put the centre of the head balloon on screen (hx, hy) when standing straight"""
        s = h / self.Htot
        Jh, T = self.J["head"], self.J["torso"]
        d = (Jh["knot"][1] - Jh["c"][1]) * s + self.NK * s + (T["hip"][1] - T["neck"][1]) * s + self.Lg * s
        return hx, hy + d

    # ---------------- ordinary party balloons ----------------
    def party(self, L, x, y, r, kind="gold", name=None, t=0.0, string=None, G=None, face=None, tilt=0.0, name_col=None, alpha=1.0):
        """one party balloon, centre (x, y), radius r px on screen; kind gold|black|red; name in marker; string = (x_end, y_end) or None"""
        Jg = self.J["gold"]
        n = "black" if kind == "black" else "gold"
        q = self._g(n, G)
        if kind == "red":
            k = ("red", None if G is None else tuple(np.round(G, 3)))
            if k not in self.cache:
                b = q[..., :3]
                lum = b.mean(2, keepdims=True)
                self.cache[k] = np.concatenate([np.minimum(np.clip(lum * np.array((0.42, 0.42, 1.65), np.float32) + (b - lum) * 0.2, 0, 255), q[..., 3:]), q[..., 3:]], 2)
            q = self.cache[k]
        s = r / Jg["r"]
        cx, cy = self.src(n, self.J[n]["c"])
        M = affine(s, s, tilt, cx, cy, x, y)
        knot = M @ np.float32([*self.src(n, self.J[n]["knot"]), 1])
        if string is not None:   # a curly ribbon string, drawn first
            def st(c):
                c.set_source_rgba(0.92, 0.82, 0.55, 0.9 * alpha) if kind != "black" else c.set_source_rgba(0.78, 0.78, 0.82, 0.9 * alpha)
                c.set_line_width(max(1.5, 3.2 * s))
                x0, y0 = knot
                x1, y1 = string
                c.move_to(x0, y0)
                for j in range(1, 13):
                    u = j / 12
                    c.line_to(x0 + (x1 - x0) * u + 12 * s * math.sin(u * 18 + t * 2), y0 + (y1 - y0) * u)
                c.stroke()
            sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            st(cairo.Context(sf))
            a = surf_rgba(sf, W, H)
            L[:] = L * (1 - a[..., 3:] / 255) + a
        if alpha < 1:
            q = q * alpha
        paste4(L, q, M)
        if face is not None:   # a printed photo on the balloon: bulged, faded, with the gloss back on top
            fh, fw = face.shape[:2]
            R = int(r * 1.5)
            u = np.linspace(-1, 1, R)
            gx, gy = np.meshgrid(u, u)
            rr = np.sqrt(gx ** 2 + gy ** 2)
            k = np.where(rr < 1, np.arcsin(np.clip(rr, 0, 0.999)) / (np.pi / 2) / np.maximum(rr, 1e-4), 1)
            mx = ((gx * k * 0.5 + 0.5) * (fw - 1)).astype(np.float32)
            my = ((gy * k * 0.5 + 0.5) * (fh - 1)).astype(np.float32)
            im = cv2.remap(face.astype(np.float32), mx, my, cv2.INTER_LINEAR)
            lum = im.mean(2, keepdims=True)
            im = (lum + (im - lum) * 0.8) * 0.92
            al = np.clip((1 - rr) * R * 0.5, 0, 1) * 0.9
            sh_ = np.clip(1.15 - 0.6 * np.clip(gx + gy * 1.2, -1, 1) * 0.5 - 0.25 * rr ** 2, 0.5, 1.2)
            im = np.clip(im * sh_[..., None], 0, 255)
            spot = np.exp(-(((gx + 0.42) / 0.16) ** 2 + ((gy + 0.48) / 0.12) ** 2))
            im = im * (1 - spot[..., None]) + 255 * spot[..., None]
            x0, y0 = int(x - R / 2), int(y - R / 2 - 0.05 * r)
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + R), min(H, y0 + R)
            if xb > xa and yb > ya:
                sl = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
                A = al[sl][..., None] * alpha
                L[ya:yb, xa:xb, :3] = L[ya:yb, xa:xb, :3] * (1 - A) + im[sl] * A
                L[ya:yb, xa:xb, 3:] = np.maximum(L[ya:yb, xa:xb, 3:], A * 255)
        if name:
            def wr(c):
                c.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
                fs = r * (0.78 if len(name) <= 2 else 0.62 if len(name) == 3 else 0.5)
                c.set_font_size(fs)
                e = c.text_extents(name)
                c.translate(x, y + (r * 0.55 if face is not None else 0.05 * r)), c.rotate(tilt - 0.08)
                c.move_to(-e[4] / 2 - e[0], e[3] / 2 - (e[3] + e[1]))
                c.text_path(name)
                col = name_col or ((0.92, 0.93, 0.96) if kind == "black" else (0.10, 0.08, 0.08))
                c.set_source_rgba(*col, alpha), c.fill()
            sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            wr(cairo.Context(sf))
            a = surf_rgba(sf, W, H)
            L[:] = L * (1 - a[..., 3:] / 255) + a
        return knot
