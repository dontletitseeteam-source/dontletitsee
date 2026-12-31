"""THE LAST RUNNER (In This Town #23) as a puppet: paint_bands.py painted its parts (neon-lime exercise bands wound like bandages, a red sweatband,
red wristbands, white running shoes) in #18's balloon layout, so balloon.Bal's skeleton (seg / bulb / draw) moves it. This file adds:
- its live face: two round white eyes set deep between the bands (a dark socket ring, a pin pupil that looks round, a glint), thick slanted
  black-band brows (angry), a grin of clenched white teeth between two bands; mouth 0..1 opens it into a panting hole (it breathes: HUSS),
  band-edge lips, two rows of teeth; sweat drops roll down from the sweatband;
- a paper race bib pinned on its chest (our own plain design, no brand): RUNNER on an orange strip and a big number (10 = the last treadmill)."""
import math
import cairocffi as cairo
import numpy as np
from balloon import Bal, surf_rgba, W, H
from notes import Note

INK = (0.04, 0.05, 0.04)
WHITE = (0.98, 0.98, 0.96)
LIME = (0.56, 0.96, 0.08)


class Runner(Note):
    def __init__(self, d, stem="BANDS"):
        Note.__init__(self, d, stem)
        rs = np.random.default_rng(23)
        self.drops = [(rs.uniform(-0.8, 0.8), rs.uniform(0, 1), rs.uniform(0.7, 1.3)) for _ in range(5)]

    def face(self, L, Mh, hs, look_at=1.0, look=(0.0, 0.0), eyes=1.0, mouth=0.0, grin=1.0, t=0.0, G=None, wide=0.0):
        Jh = self.J["head"]
        g = (1.0, 1.0, 1.0) if G is None else (float(G[2]), float(G[1]), float(G[0]))
        P = lambda p: Mh @ np.float32([*self.src("head", p), 1])
        ang = math.atan2(Mh[1, 0], Mh[0, 0])
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        c.set_line_join(cairo.LINE_JOIN_ROUND), c.set_line_cap(cairo.LINE_CAP_ROUND)
        ink = tuple(INK[i] * g[i] for i in range(3))
        wh = tuple(WHITE[i] * g[i] for i in range(3))
        lime = tuple(LIME[i] * g[i] for i in range(3))
        # ---- the mouth
        mx, my = P(Jh["mouth"])
        mo = max(0.0, min(1.3, mouth))
        c.save(), c.translate(mx, my), c.rotate(ang)
        Wm = 112 * hs * (0.9 + 0.1 * grin)
        if mo > 0.03:      # a panting hole: dark inside, band-edge lips, teeth top and bottom
            rx, ry = Wm * (0.70 + 0.25 * mo), (18 + 84 * mo) * hs
            c.new_path(), c.save(), c.scale(1, ry / rx), c.arc(0, 0, rx, 0, 2 * math.pi), c.restore()
            hg = cairo.RadialGradient(0, 0, 0, 0, 0, max(rx, ry))
            hg.add_color_stop_rgba(0, 0.0, 0.0, 0.0, 1), hg.add_color_stop_rgba(0.7, 0.16 * g[0], 0.02, 0.04 * g[2], 1), hg.add_color_stop_rgba(1, 0.36 * g[0], 0.06, 0.08 * g[2], 1)
            c.set_source(hg), c.fill()
            for sg in (1, -1):    # teeth: a row of white blocks along the top and the bottom of the hole
                m_ = 8
                for j in range(m_):
                    um = -0.8 + 1.6 * (j + 0.5) / m_
                    yb = -sg * ry * math.sqrt(max(0.0, 1 - um * um)) * 0.96
                    tw, th = 2 * rx / m_ * 0.78, (16 + 10 * mo) * hs * (1 - 0.4 * abs(um))
                    c.new_path()
                    y_a, y_b = (yb, yb + sg * th)
                    c.move_to(um * rx - tw / 2, y_a), c.line_to(um * rx + tw / 2, y_a), c.line_to(um * rx + tw * 0.42, y_b), c.line_to(um * rx - tw * 0.42, y_b), c.close_path()
                    c.set_source_rgba(*wh, 1), c.fill_preserve()
                    c.set_source_rgba(*ink, 0.55), c.set_line_width(2.5 * hs), c.stroke()
            c.new_path(), c.save(), c.scale(1, ry / rx), c.arc(0, 0, rx, 0, 2 * math.pi), c.restore()
            c.set_source_rgba(*lime, 1), c.set_line_width(16 * hs), c.stroke()
            c.new_path(), c.save(), c.scale(1, ry / rx), c.arc(0, 0, rx + 8 * hs, 0, 2 * math.pi), c.restore()
            c.set_source_rgba(0, 0, 0, 0.45), c.set_line_width(4 * hs), c.stroke()
        else:              # a far too wide grin of clenched teeth between two bands
            up = lambda x: -22 * hs + 14 * hs * grin * (1 - (x / Wm) ** 2)
            lo = lambda x: -22 * hs + (30 + 40 * grin) * hs * (1 - (x / Wm) ** 2)
            c.new_path()
            for j in range(31):
                x = -Wm + 2 * Wm * j / 30
                (c.line_to if j else c.move_to)(x, up(x))
            for j in range(30, -1, -1):
                x = -Wm + 2 * Wm * j / 30
                c.line_to(x, lo(x))
            c.close_path(), c.set_source_rgba(0.08, 0.02, 0.03, 1), c.fill_preserve()
            c.save(), c.clip()
            nt = 12
            for j in range(nt):
                x = -Wm + 2 * Wm * (j + 0.5) / nt
                tw = 2 * Wm / nt * 0.86
                c.new_path(), c.rectangle(x - tw / 2, up(x) + 2 * hs, tw, (lo(x) - up(x)) * 0.47), c.set_source_rgba(*wh, 1), c.fill()
                c.new_path(), c.rectangle(x - tw / 2, up(x) + (lo(x) - up(x)) * 0.53, tw, (lo(x) - up(x)) * 0.47), c.set_source_rgba(wh[0] * 0.92, wh[1] * 0.92, wh[2] * 0.9, 1), c.fill()
            c.restore()
            for fn in (up, lo):
                c.new_path()
                for j in range(31):
                    x = -Wm + 2 * Wm * j / 30
                    (c.line_to if j else c.move_to)(x, fn(x))
                c.set_source_rgba(*lime, 1), c.set_line_width(12 * hs), c.stroke()
                c.new_path()
                for j in range(31):
                    x = -Wm + 2 * Wm * j / 30
                    (c.line_to if j else c.move_to)(x, fn(x) + 6 * hs)
                c.set_source_rgba(0, 0, 0, 0.35), c.set_line_width(3 * hs), c.stroke()
        c.restore()
        # ---- the eyes: deep sockets between the bands, round white eyes, pin pupils, angry brows
        for i, e in enumerate(Jh["eyes"]):
            ex, ey = P(e)
            sg = -1 if i == 0 else 1
            r = (42 + 9 * wide) * hs * (1.0 if i == 0 else 0.94)
            op = max(0.0, min(1.0, eyes))
            c.save(), c.translate(ex, ey), c.rotate(ang)
            c.new_path(), c.save(), c.scale(1.18, 1.05), c.arc(0, 0, r * 1.12, 0, 2 * math.pi), c.restore()
            sk = cairo.RadialGradient(0, 0, r * 0.6, 0, 0, r * 1.35)
            sk.add_color_stop_rgba(0, 0.02, 0.06, 0.0, 0.95), sk.add_color_stop_rgba(1, 0.05, 0.20, 0.0, 0.0)
            c.set_source(sk), c.fill()
            if op > 0.04:
                c.save(), c.scale(1.0, max(0.06, op))
                eg = cairo.RadialGradient(-r * 0.3, -r * 0.35, r * 0.1, 0, 0, r)
                eg.add_color_stop_rgba(0, *wh, 1), eg.add_color_stop_rgba(0.75, wh[0] * 0.93, wh[1] * 0.93, wh[2] * 0.9, 1), eg.add_color_stop_rgba(1, wh[0] * 0.7, wh[1] * 0.72, wh[2] * 0.68, 1)
                c.new_path(), c.arc(0, 0, r, 0, 2 * math.pi), c.set_source(eg), c.fill()
                rngd = ((-0.55, -0.25), (0.5, 0.4))[i]
                dx = rngd[0] * (1 - look_at) + look[0] * look_at + 0.05 * math.sin(t * 5 + i)
                dy = rngd[1] * (1 - look_at) + look[1] * look_at
                pr = r * (0.24 - 0.10 * wide)
                c.new_path(), c.arc(dx * r * 0.5, dy * r * 0.5, pr, 0, 2 * math.pi), c.set_source_rgba(*ink, 1), c.fill()
                c.new_path(), c.arc(dx * r * 0.5 - pr * 0.35, dy * r * 0.5 - pr * 0.35, pr * 0.3, 0, 2 * math.pi), c.set_source_rgba(1, 1, 1, 0.95), c.fill()
                c.restore()
                c.new_path(), c.save(), c.scale(1.0, max(0.06, op)), c.arc(0, 0, r, 0, 2 * math.pi), c.restore()
                c.set_source_rgba(*ink, 0.9), c.set_line_width(5 * hs), c.stroke()
            else:
                c.new_path(), c.move_to(-r, 0), c.line_to(r, 0), c.set_source_rgba(*ink, 1), c.set_line_width(9 * hs), c.stroke()
            # the brow: a black band, slanted, inner end low
            c.new_path()
            c.move_to(sg * 1.35 * r, -1.30 * r - 8 * hs * wide), c.line_to(-sg * 0.85 * r, -0.78 * r - 10 * hs * wide)
            c.set_source_rgba(*ink, 1), c.set_line_width(20 * hs), c.stroke()
            c.restore()
        # ---- sweat drops rolling down from the sweatband
        for k, (u, ph, sp) in enumerate(self.drops):
            q = (t * 0.45 * sp + ph) % 1.0
            dx_, dy_ = u * 120 * hs, (-110 + 300 * q) * hs
            x_, y_ = P(Jh["mouth"])[0] + dx_ * math.cos(ang) - dy_ * math.sin(ang), P(Jh["eyes"][0])[1] - 60 * hs + dx_ * math.sin(ang) + dy_ * math.cos(ang)
            a_ = 0.85 * min(1, q / 0.1) * min(1, (1 - q) / 0.2)
            rr = (7 + 3 * sp) * hs
            c.new_path(), c.move_to(x_, y_ - rr * 2.2), c.curve_to(x_ + rr * 0.3, y_ - rr, x_ + rr, y_ - rr * 0.2, x_ + rr, y_ + rr * 0.3)
            c.arc(x_, y_ + rr * 0.3, rr, 0, math.pi), c.curve_to(x_ - rr, y_ - rr * 0.2, x_ - rr * 0.3, y_ - rr, x_, y_ - rr * 2.2), c.close_path()
            c.set_source_rgba(0.75 * g[0], 0.92 * g[1], 1.0 * g[2], 0.55 * a_), c.fill_preserve()
            c.set_source_rgba(1, 1, 1, 0.8 * a_), c.set_line_width(1.5 * hs), c.stroke()
        a = surf_rgba(s, W, H)
        al = a[..., 3:] / 255
        L[:] = L * (1 - al) + a

    def tag_at(self, o):
        """screen position + scale of the race bib from a draw()'s out dict"""
        T = self.J["torso"]
        hx, hy = o["hip"]
        s = o["s"]
        return hx + (T["five"][0] - T["hip"][0]) * s, hy + (T["five"][1] - T["hip"][1]) * s, s


def bib(c, x, y, s, num="10", ang=0.04, alpha=1.0, glow=0.0):
    """a paper race bib ~190 x 150 sheet px centred at (x, y), scale s: four safety pins, RUNNER on an orange strip, a big black number"""
    w, h = 190 * s, 150 * s
    c.save(), c.translate(x, y), c.rotate(ang)
    c.new_path(), c.rectangle(-w / 2 + 5 * s, -h / 2 + 7 * s, w, h), c.set_source_rgba(0, 0, 0, 0.28 * alpha), c.fill()
    gr = cairo.LinearGradient(-w / 2, 0, w / 2, 0)
    gr.add_color_stop_rgba(0, 0.86, 0.86, 0.83, alpha), gr.add_color_stop_rgba(0.35, 0.99, 0.99, 0.97, alpha), gr.add_color_stop_rgba(1, 0.82, 0.82, 0.80, alpha)
    c.new_path(), c.rectangle(-w / 2, -h / 2, w, h), c.set_source(gr), c.fill()
    c.new_path(), c.rectangle(-w / 2, -h / 2, w, h * 0.26), c.set_source_rgba(1.0, 0.45, 0.05, alpha), c.fill()
    c.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(26 * s)
    e = c.text_extents("RUNNER")
    c.move_to(-e[4] / 2 - e[0], -h / 2 + h * 0.13 - e[1] / 2 - e[3] / 2 + e[3] / 2), c.set_source_rgba(1, 1, 1, alpha), c.show_text("RUNNER")
    c.set_font_size(96 * s)
    e = c.text_extents(num)
    c.move_to(-e[4] / 2 - e[0], h * 0.13 - e[1] / 2 - e[3] / 2 + e[3] / 2 + 6 * s)
    c.text_path(num)
    if glow:
        c.set_source_rgba(0.95, 0.1, 0.1, alpha * glow), c.set_line_width(10 * s), c.stroke_preserve()
    c.set_source_rgba(0.05, 0.05, 0.06, alpha), c.fill()
    for px, py in ((-0.42, -0.40), (0.42, -0.40), (-0.42, 0.42), (0.42, 0.42)):   # safety pins
        c.new_path(), c.move_to(px * w - 10 * s, py * h), c.line_to(px * w + 10 * s, py * h)
        c.set_source_rgba(0.75, 0.77, 0.80, alpha), c.set_line_width(4 * s), c.stroke()
        c.new_path(), c.arc(px * w - 10 * s, py * h, 3.5 * s, 0, 2 * math.pi), c.fill()
    c.restore()
