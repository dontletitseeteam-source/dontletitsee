"""THE NEW KID (In This Town #22) as a puppet: paint_crayons.py painted its parts (purple wax crayons, crayon by crayon) in #18's balloon layout,
so balloon.Bal's skeleton (seg / bulb / draw) moves it. This file adds its live face and its name sticker:
- two eyes scribbled in thick white wax (a child's drawing of an eye), a black-crayon ring, a pin pupil that looks round, an angry crayon brow;
- a black-crayon zigzag grin across the crayons; mouth 0..1 breaks it open: a dark hole ringed with broken cream crayon stubs for teeth;
- a "HELLO my name is" sticker on its chest (our own plain design, no brand), the name written in purple crayon: "???" or "ME"."""
import math
import cairocffi as cairo
import numpy as np
from balloon import Bal, surf_rgba, W, H
from notes import Note

INK = (0.05, 0.04, 0.07)
WAX = (0.97, 0.96, 0.93)
PURP = (0.45, 0.12, 0.80)


def scrib_loop(c, rx, ry, seed, n=3, wob=0.08):
    """a few overlapping wobbly loops, like a crayon going round and round"""
    for k in range(n):
        c.new_path()
        ph = seed * 1.7 + k * 2.1
        for j in range(41):
            q = 2 * math.pi * j / 40 * 1.08 + ph
            rr = 1 + wob * math.sin(q * 3 + k) + 0.05 * k
            (c.line_to if j else c.move_to)(rx * rr * math.cos(q), ry * rr * math.sin(q))
        c.stroke()


class Cray(Note):
    def __init__(self, d, stem="CRAY"):
        Note.__init__(self, d, stem)
        rs = np.random.default_rng(22)
        self.stubs = [(rs.uniform(0.8, 1.2), rs.uniform(-0.2, 0.2), rs.uniform(-0.3, 0.3)) for _ in range(24)]

    def face(self, L, Mh, hs, look_at=1.0, look=(0.0, 0.0), eyes=1.0, mouth=0.0, grin=1.0, t=0.0, G=None, wide=0.0):
        Jh = self.J["head"]
        g = (1.0, 1.0, 1.0) if G is None else (float(G[2]), float(G[1]), float(G[0]))
        P = lambda p: Mh @ np.float32([*self.src("head", p), 1])
        ang = math.atan2(Mh[1, 0], Mh[0, 0])
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        c.set_line_join(cairo.LINE_JOIN_ROUND), c.set_line_cap(cairo.LINE_CAP_ROUND)
        ink = tuple(INK[i] * g[i] for i in range(3))
        wax = tuple(WAX[i] * g[i] for i in range(3))
        # ---- the mouth: a zigzag crayon grin, or broken open
        mx, my = P(Jh["mouth"])
        mo = max(0.0, min(1.25, mouth))
        c.save(), c.translate(mx, my + 20 * hs), c.rotate(ang)
        Wm = 118 * hs * (0.9 + 0.1 * grin)
        if mo > 0.03:
            rx, ry = Wm * (0.78 + 0.22 * mo), (16 + 92 * mo) * hs
            n = len(self.stubs)
            c.new_path()
            for j in range(n):
                q = 2 * math.pi * j / n
                k, d, _ = self.stubs[j]
                rr = 1 + 0.07 * (k - 1) + 0.03 * math.sin(t * 9 + j)
                (c.line_to if j else c.move_to)(rx * rr * math.cos(q + d * 0.08), ry * rr * math.sin(q + d * 0.08))
            c.close_path()
            hg = cairo.RadialGradient(0, 0, 0, 0, 0, max(rx, ry))
            hg.add_color_stop_rgba(0, 0.0, 0.0, 0.0, 1), hg.add_color_stop_rgba(0.75, 0.10 * g[0], 0.02, 0.10 * g[2], 1), hg.add_color_stop_rgba(1, 0.24 * g[0], 0.06, 0.26 * g[2], 1)
            c.set_source(hg), c.fill_preserve()
            c.set_source_rgba(*ink, 1), c.set_line_width(12 * hs), c.stroke()
            for row, sg in ((0, 1), (1, -1)):   # broken crayon stubs pointing in: teeth
                m_ = 7
                for j in range(m_):
                    um = -0.78 + 1.56 * (j + 0.5) / m_
                    yb = -sg * ry * math.sqrt(max(0.0, 1 - um * um)) * 0.95
                    k, d, a = self.stubs[j + 7 * row]
                    lnt = (26 + 20 * k + 16 * mo) * hs
                    wd = 2 * rx / m_ * 0.62
                    c.save(), c.translate(um * rx, yb), c.rotate(a * 0.4)
                    c.new_path(), c.move_to(-wd / 2, 0), c.line_to(wd / 2, 0), c.line_to(wd * 0.38, sg * lnt), c.line_to(wd * 0.05, sg * (lnt + 6 * hs)),
                    c.line_to(-wd * 0.32, sg * lnt * 0.9), c.close_path()
                    c.set_source_rgba(0.96 * g[0], 0.92 * g[1], 0.82 * g[2], 1), c.fill_preserve()
                    c.set_source_rgba(*ink, 0.8), c.set_line_width(3.5 * hs), c.stroke()
                    c.restore()
        else:
            up = lambda x: -28 * hs + 18 * hs * grin * (1 - (x / Wm) ** 2)
            lo = lambda x: -28 * hs + (36 + 50 * grin) * hs * (1 - (x / Wm) ** 2)
            c.new_path()
            for j in range(31):
                x = -Wm + 2 * Wm * j / 30
                (c.line_to if j else c.move_to)(x, up(x))
            for j in range(30, -1, -1):
                x = -Wm + 2 * Wm * j / 30
                c.line_to(x, lo(x))
            c.close_path(), c.set_source_rgba(*wax, 0.92), c.fill()
            c.set_source_rgba(*ink, 1), c.set_line_width(11 * hs)
            for fn in (up, lo):
                c.new_path()
                for j in range(31):
                    x = -Wm + 2 * Wm * j / 30
                    (c.line_to if j else c.move_to)(x + 1.5 * hs * math.sin(j * 2.3), fn(x))
                c.stroke()
            c.new_path()   # zigzag teeth between the lips
            nz = 11
            for j in range(nz + 1):
                x = -Wm * 0.92 + 1.84 * Wm * j / nz
                (c.line_to if j else c.move_to)(x, up(x) if j % 2 == 0 else lo(x))
            c.set_line_width(7 * hs), c.stroke()
        c.restore()
        # ---- the eyes: scribbled white wax, black ring, pin pupil, angry brow
        for i, e in enumerate(Jh["eyes"]):
            ex, ey = P(e)
            sg = -1 if i == 0 else 1
            r = (44 + 8 * wide) * hs * (1.0 if i == 0 else 0.92)
            op = max(0.0, min(1.0, eyes))
            c.save(), c.translate(ex, ey), c.rotate(ang)
            if op > 0.04:
                c.save(), c.scale(1.0, max(0.06, op))
                c.new_path(), c.arc(0, 0, r * 1.02, 0, 2 * math.pi), c.set_source_rgba(*wax, 0.96), c.fill()
                c.set_source_rgba(*wax, 0.9), c.set_line_width(9 * hs)
                scrib_loop(c, r * 0.75, r * 0.75, i, 2, 0.12)
                c.set_source_rgba(*ink, 1), c.set_line_width(7 * hs)
                scrib_loop(c, r * 1.04, r * 1.04, i + 3, 2, 0.05)
                rngd = ((-0.55, -0.25), (0.5, 0.4))[i]
                dx = rngd[0] * (1 - look_at) + look[0] * look_at + 0.05 * math.sin(t * 5 + i)
                dy = rngd[1] * (1 - look_at) + look[1] * look_at
                pr = r * (0.26 - 0.10 * wide)
                c.new_path(), c.arc(dx * r * 0.48, dy * r * 0.48, pr, 0, 2 * math.pi), c.set_source_rgba(*ink, 1), c.fill()
                c.new_path(), c.arc(dx * r * 0.48 - pr * 0.35, dy * r * 0.48 - pr * 0.35, pr * 0.28, 0, 2 * math.pi), c.set_source_rgba(1, 1, 1, 0.9), c.fill()
                c.restore()
            else:
                c.new_path(), c.move_to(-r, 0), c.line_to(r, 0), c.set_source_rgba(*ink, 1), c.set_line_width(9 * hs), c.stroke()
            c.new_path()   # the brow: a thick slanted crayon stroke, inner end low (angry), scribbled twice
            for k in range(2):
                c.move_to(sg * 1.25 * r, -1.30 * r - 8 * hs * wide + k * 4 * hs), c.line_to(-sg * 0.80 * r, -0.80 * r - 10 * hs * wide + k * 5 * hs)
            c.set_source_rgba(*ink, 1), c.set_line_width(14 * hs), c.stroke()
            c.restore()
        a = surf_rgba(s, W, H)
        al = a[..., 3:] / 255
        L[:] = L * (1 - al) + a

    def tag_at(self, o):
        """screen position + scale of the name sticker from a draw()'s out dict (lean ignored: it is small)"""
        T = self.J["torso"]
        hx, hy = o["hip"]
        s = o["s"]
        return hx + (T["five"][0] - T["hip"][0]) * s, hy + (T["five"][1] - T["hip"][1]) * s, s


def sticker(c, x, y, s, name="???", ang=-0.06, reveal=1.0, alpha=1.0):
    """a 'HELLO my name is' sticker, ~190 x 130 sheet px, centred at (x, y), scale s; the name in purple crayon, written left to right by reveal"""
    w, h = 200 * s, 136 * s
    c.save(), c.translate(x, y), c.rotate(ang)
    rr = 14 * s
    c.new_path()
    c.arc(-w / 2 + rr, -h / 2 + rr, rr, math.pi, 1.5 * math.pi), c.arc(w / 2 - rr, -h / 2 + rr, rr, 1.5 * math.pi, 0)
    c.arc(w / 2 - rr, h / 2 - rr, rr, 0, 0.5 * math.pi), c.arc(-w / 2 + rr, h / 2 - rr, rr, 0.5 * math.pi, math.pi), c.close_path()
    c.set_source_rgba(0, 0, 0, 0.25 * alpha), c.fill_preserve()
    c.save(), c.translate(0, 0)
    c.set_source_rgba(0.97, 0.97, 0.95, alpha), c.fill()
    c.restore()
    c.rectangle(-w / 2, -h / 2 + rr * 0.0, w, h * 0.36)
    c.save()
    c.new_path()
    c.arc(-w / 2 + rr, -h / 2 + rr, rr, math.pi, 1.5 * math.pi), c.arc(w / 2 - rr, -h / 2 + rr, rr, 1.5 * math.pi, 0)
    c.line_to(w / 2, -h / 2 + h * 0.36), c.line_to(-w / 2, -h / 2 + h * 0.36), c.close_path()
    c.set_source_rgba(0.86, 0.12, 0.14, alpha), c.fill()
    c.restore()
    c.new_path()
    c.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(34 * s)
    e = c.text_extents("HELLO")
    c.move_to(-e[4] / 2 - e[0], -h / 2 + h * 0.19 + e[3] / 2 - (e[3] + e[1]) * 0.5 - 2 * s), c.set_source_rgba(1, 1, 1, alpha), c.show_text("HELLO")
    c.set_font_size(15 * s)
    e = c.text_extents("my name is")
    c.move_to(-e[4] / 2 - e[0], -h / 2 + h * 0.33), c.show_text("my name is")
    if name and reveal > 0:
        c.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(66 * s)
        e = c.text_extents(name)
        x0 = -e[4] / 2 - e[0]
        c.save()
        c.rectangle(-w / 2, -h / 2, w * 0.08 + (e[4] + w * 0.1) * reveal + (w - e[4]) / 2, h), c.clip()
        c.move_to(x0, h * 0.30), c.text_path(name)
        c.set_source_rgba(*PURP, alpha), c.set_line_width(2.5 * s), c.stroke_preserve(), c.fill()
        c.restore()
    c.restore()


def fly_crayon(c, x, y, ln, wd, ang, col=PURP, alpha=1.0):
    """one loose wax crayon (paper wrapper, sharpened tip), for crayons flying past the camera or lying on a desk"""
    r, g, b = col
    h = ln / 2
    tl = wd * 1.1
    c.save(), c.translate(x, y), c.rotate(ang)
    gr = cairo.LinearGradient(-wd / 2, 0, wd / 2, 0)
    for u, m in ((0.0, 0.55), (0.3, 1.12), (0.5, 1.0), (1.0, 0.45)):
        gr.add_color_stop_rgba(u, min(1, r * m), min(1, g * m), min(1, b * m), alpha)
    c.new_path(), c.move_to(-wd / 2, -h), c.line_to(wd / 2, -h), c.line_to(wd / 2, h - tl), c.line_to(wd * 0.1, h), c.line_to(-wd * 0.1, h),
    c.line_to(-wd / 2, h - tl), c.close_path(), c.set_source(gr), c.fill_preserve()
    c.set_source_rgba(r * 0.3, g * 0.3, b * 0.3, 0.6 * alpha), c.set_line_width(max(1.0, wd * 0.05)), c.stroke()
    c.set_source_rgba(r * 0.25, g * 0.25, b * 0.25, 0.85 * alpha), c.set_line_width(max(1.2, wd * 0.08))
    for yy in (-h + ln * 0.12, -h + ln * 0.2, h - tl - ln * 0.2, h - tl - ln * 0.12):
        c.move_to(-wd / 2, yy), c.line_to(wd / 2, yy), c.stroke()
    c.restore()
