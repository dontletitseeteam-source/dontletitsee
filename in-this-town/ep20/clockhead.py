"""THE LAST GUEST (In This Town #19): a far-too-tall party guest in a black tailcoat, white shirt front, red bow tie and white gloves (#16's painted
tailcoat body, guest.py) whose head is a round brass WALL CLOCK, drawn live here in cairo:
- a cream dial with black numbers 1-12, minute ticks, a brass rim with a glass shine, a gold-and-black New Year's party hat;
- hour and minute hands (angles in clock minutes: 0 = 12 o'clock), a thin red second hand that can run backwards;
- two eyes cut into the dial (dark holes with pin-point pupils that find the camera), angry brows = two tilted ticks over them;
- mouth > 0: the dial splits along the 9-3 line into a dark hole with a ring of brass teeth;
- face = an image (BGR) shown trapped behind the glass, greyed (the kid at the end); num = a big red number on the dial (the countdown).
Not any known character."""
import math
import cairocffi as cairo
import numpy as np
from guest import Guest
from tree import affine
from sweep import comp

W, H = 1080, 1920


def _surf_np(s_):
    s_.flush()
    return np.frombuffer(s_.get_data(), np.uint8).reshape(H, s_.get_stride() // 4, 4)[:, :W].astype(np.float32)


class Clock(Guest):
    def __init__(self, d):
        super().__init__(d, "GUEST")
        self.kidface = None
        self._face_surf = None

    def set_face(self, bgr):
        """the kid's face for the end (shown behind the glass, grey)"""
        import cv2
        q = cv2.resize(bgr, (256, 256), interpolation=cv2.INTER_AREA)
        g = q.mean(2, keepdims=True)
        q = np.clip(g * 0.55 + q * 0.45, 0, 255) * np.array((0.95, 0.93, 0.90))
        a = np.dstack([q[..., 0], q[..., 1], q[..., 2], np.full((256, 256), 255.0)]).astype(np.uint8)
        a = np.ascontiguousarray(a)
        self._face_np = a
        self._face_surf = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, 256, 256, 256 * 4)

    def dial(self, L, cx, cy, R, hands=(55.0, 59.0), sec=None, eyes=1.0, look=(0.0, 0.0), look_at=1.0, mouth=0.0, t=0.0, G=None, hat=True,
             ang=0.0, num=None, num_a=1.0, face=0.0, glow=0.0, red=0.0, brows=1.0):
        """the clock head centred at (cx, cy), radius R, tilted by ang (radians)"""
        g = (1.0, 1.0, 1.0) if G is None else (float(G[2]), float(G[1]), float(G[0]))
        s_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s_)
        c.translate(cx, cy), c.rotate(ang)
        rgb = lambda r_, g_, b_: (r_ * g[0], g_ * g[1], b_ * g[2])
        # shadow under the head
        c.arc(R * 0.04, R * 0.07, R * 1.05, 0, 2 * math.pi), c.set_source_rgba(0, 0, 0, 0.35), c.fill()
        # brass rim
        gr = cairo.LinearGradient(-R, -R, R, R)
        gr.add_color_stop_rgb(0, *rgb(0.98, 0.84, 0.45)), gr.add_color_stop_rgb(0.45, *rgb(0.72, 0.52, 0.18)), gr.add_color_stop_rgb(1, *rgb(0.35, 0.22, 0.07))
        c.arc(0, 0, R, 0, 2 * math.pi), c.set_source(gr), c.fill()
        c.arc(0, 0, R * 0.90, 0, 2 * math.pi), c.set_source_rgb(*rgb(0.30, 0.19, 0.06)), c.fill()
        # dial
        dg = cairo.RadialGradient(-R * 0.25, -R * 0.3, R * 0.05, 0, 0, R * 0.88)
        lift = 1.0 + 0.6 * glow
        dg.add_color_stop_rgb(0, *rgb(min(1, 0.99 * lift), min(1, 0.96 * lift), min(1, 0.86 * lift)))
        dg.add_color_stop_rgb(1, *rgb(0.80, 0.74, 0.60))
        c.arc(0, 0, R * 0.86, 0, 2 * math.pi), c.set_source(dg), c.fill()
        if face > 0.01 and self._face_surf is not None:   # the kid behind the glass
            c.save(), c.arc(0, 0, R * 0.80, 0, 2 * math.pi), c.clip()
            sc = R * 1.7 / 256
            c.translate(-R * 0.85, -R * 0.92), c.scale(sc, sc)
            c.set_source_surface(self._face_surf, 0, 0), c.paint_with_alpha(face)
            c.restore()
        # ticks + numbers
        for i in range(60):
            a = 2 * math.pi * i / 60
            r0 = R * (0.74 if i % 5 == 0 else 0.79)
            c.move_to(r0 * math.sin(a), -r0 * math.cos(a)), c.line_to(R * 0.83 * math.sin(a), -R * 0.83 * math.cos(a))
            c.set_line_width(R * (0.025 if i % 5 == 0 else 0.010)), c.set_source_rgba(*rgb(0.08, 0.07, 0.06), 0.9), c.stroke()
        c.select_font_face("DejaVu Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(R * 0.17)
        for n in range(1, 13):
            a = 2 * math.pi * n / 12
            x, y = R * 0.62 * math.sin(a), -R * 0.62 * math.cos(a)
            e = c.text_extents(str(n))
            c.move_to(x - e[2] / 2 - e[0], y - e[3] / 2 - e[1])
            c.set_source_rgba(*rgb(0.10, 0.08, 0.07), 0.95), c.show_text(str(n))
        # mouth: the dial splits open along 9-3
        mo = max(0.0, min(1.2, mouth))
        if mo > 0.02:
            mh = R * 0.42 * mo
            c.save()
            c.move_to(-R * 0.70, R * 0.18)
            c.curve_to(-R * 0.35, R * 0.18 - mh, R * 0.35, R * 0.18 - mh, R * 0.70, R * 0.18)
            c.curve_to(R * 0.35, R * 0.18 + mh * 1.1, -R * 0.35, R * 0.18 + mh * 1.1, -R * 0.70, R * 0.18)
            c.close_path()
            hg = cairo.RadialGradient(0, R * 0.18, 0, 0, R * 0.18, R * 0.7)
            hg.add_color_stop_rgba(0, 0.30 + 0.4 * red, 0.03, 0.03, 1), hg.add_color_stop_rgba(1, 0.02, 0.01, 0.01, 1)
            c.set_source(hg), c.fill_preserve()
            c.clip()
            n = 14
            for i in range(n):   # brass teeth, top and bottom
                u = (i + 0.5) / n
                x = -R * 0.68 + u * R * 1.36
                ytop = R * 0.18 - mh * 0.75 * math.sin(math.pi * u)
                ybot = R * 0.18 + mh * 0.82 * math.sin(math.pi * u)
                w_ = R * 0.05
                for y0, d in ((ytop - 4, 1), (ybot + 4, -1)):
                    c.move_to(x - w_, y0), c.line_to(x, y0 + d * R * 0.13), c.line_to(x + w_, y0), c.close_path()
                    c.set_source_rgb(*rgb(0.93, 0.88, 0.72)), c.fill()
            c.restore()
        # eyes: dark holes in the dial, pin pupils
        if eyes > 0.02:
            for sg in (-1, 1):
                ex, ey = sg * R * 0.30, -R * 0.20
                er = R * 0.13
                c.save(), c.translate(ex, ey), c.scale(1, max(0.06, eyes))
                c.arc(0, 0, er, 0, 2 * math.pi), c.restore()
                c.set_source_rgba(0.03, 0.02, 0.02, 1), c.fill()
                dx = look[0] * look_at + 0.15 * math.sin(t * 1.7 + sg) * (1 - look_at)
                dy = look[1] * look_at
                if eyes > 0.4:
                    c.arc(ex + dx * er * 0.4, ey + dy * er * 0.4, er * 0.26, 0, 2 * math.pi)
                    c.set_source_rgba(1.0, 0.92 - 0.6 * red, 0.75 - 0.6 * red, 1), c.fill()
                if brows > 0:   # angry brows: two thick black strokes slanting down to the middle
                    c.move_to(ex + sg * er * 1.5, ey - er * 1.75), c.line_to(ex - sg * er * 0.9, ey - er * 1.05)
                    c.set_line_width(R * 0.06), c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_source_rgba(*rgb(0.05, 0.04, 0.04), brows), c.stroke()
        # the big red number (the countdown)
        if num is not None and num_a > 0:
            c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
            c.set_font_size(R * (0.55 if len(str(num)) < 2 else 0.45))
            e = c.text_extents(str(num))
            c.move_to(-e[2] / 2 - e[0], R * 0.46 - e[3] / 2 - e[1])
            c.text_path(str(num))
            c.set_source_rgba(0, 0, 0, num_a), c.set_line_width(R * 0.05), c.stroke_preserve()
            c.set_source_rgba(0.95, 0.12, 0.10, num_a), c.fill()
        # hands
        hh, mm = hands
        for a_m, ln, wd in ((hh, 0.40, 0.055), (mm, 0.66, 0.035)):
            a = 2 * math.pi * a_m / 60
            c.move_to(-R * 0.08 * math.sin(a), R * 0.08 * math.cos(a)), c.line_to(R * ln * math.sin(a), -R * ln * math.cos(a))
            c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_line_width(R * wd), c.set_source_rgb(*rgb(0.06, 0.05, 0.05)), c.stroke()
        if sec is not None:
            a = 2 * math.pi * sec / 60
            c.move_to(-R * 0.14 * math.sin(a), R * 0.14 * math.cos(a)), c.line_to(R * 0.76 * math.sin(a), -R * 0.76 * math.cos(a))
            c.set_line_width(R * 0.014), c.set_source_rgb(*rgb(0.85, 0.10, 0.08)), c.stroke()
        c.arc(0, 0, R * 0.045, 0, 2 * math.pi), c.set_source_rgb(*rgb(0.70, 0.52, 0.20)), c.fill()
        # glass shine
        sh = cairo.LinearGradient(-R, -R, R * 0.2, R * 0.3)
        sh.add_color_stop_rgba(0, 1, 1, 1, 0.38), sh.add_color_stop_rgba(0.5, 1, 1, 1, 0.05), sh.add_color_stop_rgba(1, 1, 1, 1, 0.0)
        c.save(), c.arc(0, 0, R * 0.86, 0, 2 * math.pi), c.clip()
        c.move_to(-R, -R * 0.2), c.curve_to(-R * 0.5, -R * 0.75, R * 0.2, -R * 0.95, R * 0.6, -R), c.line_to(-R, -R), c.close_path()
        c.set_source(sh), c.fill(), c.restore()
        # party hat, tilted on top
        if hat:
            c.save(), c.translate(R * 0.30, -R * 0.86), c.rotate(0.38)
            hw, hh_ = R * 0.42, R * 0.95
            c.move_to(-hw, 0), c.line_to(0, -hh_), c.line_to(hw, 0), c.close_path()
            c.set_source_rgb(*rgb(0.08, 0.07, 0.08)), c.fill_preserve()
            c.save(), c.clip()
            for k in range(-4, 6):   # gold stripes
                c.move_to(-hw * 1.5 + k * hw * 0.42, 0), c.line_to(-hw * 1.5 + k * hw * 0.42 + hw * 0.18, 0), c.line_to(k * hw * 0.42 + hw * 0.4, -hh_ * 1.2),
                c.line_to(k * hw * 0.42 + hw * 0.22, -hh_ * 1.2), c.close_path()
                c.set_source_rgb(*rgb(0.95, 0.76, 0.28)), c.fill()
            c.restore()
            c.arc(0, -hh_, R * 0.09, 0, 2 * math.pi), c.set_source_rgb(*rgb(0.98, 0.85, 0.40)), c.fill()
            c.save(), c.scale(1, 0.3), c.arc(0, 0, hw * 1.02, 0, 2 * math.pi), c.restore()
            c.set_source_rgb(*rgb(0.95, 0.78, 0.30)), c.set_line_width(R * 0.05), c.stroke()
            c.restore()
        a = _surf_np(s_)
        al = a[..., 3:] / 255
        L[:] = L * (1 - al) + a
        return (float(cx), float(cy))

    def draw(self, f, X, Y, h, lean=0.0, look_at=1.0, look=(0.0, 0.0), mouth=0.0, breath=0.0, sit=False, legs=None, armL=None, armR=None,
             grade=None, alpha=1.0, mask=None, out=None, t=0.0, red=0.0, hands=(55.0, 59.0), sec=None, eyes=1.0, head_ang=0.0, num=None, num_a=1.0,
             face=0.0, glow=0.0, hat=True, head_k=1.0, arms_only=False, brows=1.0, **_):
        """guest.py's body (no dome, no plate) + the clock head over the platter"""
        o = {} if out is None else out
        L = self._layer(X, Y, h, lean, breath, sit, legs, armL, armR, grade, o, arms_only)
        if arms_only:
            return comp(f, L, mask, None, alpha)
        px, py, rx, ry = o["platter"]
        s = o["s"]
        R = 250 * s * head_k
        up = np.float32([math.sin(lean), -math.cos(lean)])
        hc = np.float32([px, py]) + up * (R * 0.72)
        G = None if grade is None else np.array(grade, np.float32)
        self.dial(L, hc[0], hc[1], R, hands, sec, eyes, look, look_at, mouth, t, G, hat, lean + head_ang, num, num_a, face, glow, red, brows)
        o.update(head=(float(hc[0]), float(hc[1]), float(R)), top=(float(hc[0]), float(hc[1] - R * 1.9)), mouth=(float(hc[0]), float(hc[1] + R * 0.18)))
        return comp(f, L, mask, None, alpha)

    def _layer(self, X, Y, h, lean, breath, sit, legs, armL, armR, grade, o, arms_only=False):
        """the tailcoat body, legs, arms and gloves on a transparent premultiplied layer (guest.py's draw without its head)"""
        from sweep import paste4
        J, B = self.J, self.J["body"]
        s = h / self.Htot
        G = None if grade is None else np.array(grade, np.float32)
        L = np.zeros((H, W, 4), np.float32)
        hip = np.array([X, Y - (0.0 if sit else self.Lg * s)])
        Mb = affine(s, s * (1 + 0.015 * breath), lean, *self.src("body", B["hip"]), hip[0], hip[1])
        bp = lambda p: Mb @ np.float32([*self.src("body", p), 1])
        if not sit and not arms_only:
            for i, hp in enumerate(B["hips"]):
                P = bp(hp)
                if legs:
                    kx, ky, fx_, fy_ = legs[i]
                    pts = [P, (kx, ky), (fx_, fy_)]
                else:
                    fx_, fy_ = P[0] + (-30 if i == 0 else 30) * s, Y
                    pts = [P, (P[0], (P[1] + Y) / 2), (fx_, fy_)]
                self.tube(L, pts, s, 1.0, 0.10, G)
                self.sprite(L, "shoe", J["shoe"]["ankle"], fx_ + (20 * s if i else -20 * s), fy_ - 4 * s, s * (1 if i else -1), s, 0.0, G)
        if not arms_only:
            q = self.P["body"][0]
            if G is not None:
                q = np.concatenate([np.minimum(q[..., :3] * G, q[..., 3:]), q[..., 3:]], 2)
            paste4(L, q, Mb)
        sh = [bp(p) for p in B["shoulders"]]
        px, py, prx, pry = B["platter"]
        pc = bp((px, py))
        hands = [(a[2], a[3]) for a in (armL, armR) if a]
        o.update(s=s, platter=(float(pc[0]), float(pc[1]), prx * s, pry * s), hip=tuple(hip), sh=[tuple(p) for p in sh], hands=hands,
                 tie=tuple(bp(B["tie"])), chest=tuple(bp(B["chest"])))
        for i, a in ((0, armL), (1, armR)):
            if not a:
                continue
            ang = self.tube(L, [sh[i], (a[0], a[1]), (a[2], a[3])], s * 0.92, 0.95, 0.15, G)
            turn = a[5] if len(a) > 5 else 0.0
            flip = -1 if i == 0 else 1
            self.sprite(L, "glove", J["glove"]["wrist"], a[2], a[3], s * 0.62 * flip, s * 0.62, ang + turn, G)
        return L
