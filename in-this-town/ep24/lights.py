"""THE ELEVENTH STRING (In This Town #24) as a puppet: paint_lights.py painted its parts (a body you never see, wound in old Christmas light strings,
big cone bulbs in the classic red-green-blue-amber-pink cycle) in #18's balloon layout, so balloon.Bal's skeleton (seg / bulb / draw) moves it.
This file adds:
- its live face: two big globe bulbs for eyes (unlit grey glass when shut; lit, a hot white core with an amber rim and a black filament pupil that
  looks round), brows of black wire with small red bulbs on them (angry), a far too wide grin: a dark gap with a row of small white bulbs for teeth;
  mouth 0..1 opens it into a dark hole with bulb teeth top and bottom and a wire lip;
- lstring(): a live light string along ANY curve (wire + bulbs, each bulb lit 0..1 by where it sits on the string), with an optional glow pass;
- coil(): a coiled string lying on the ground, in perspective."""
import math
import cairocffi as cairo
import numpy as np
from balloon import Bal, surf_rgba, W, H
from notes import Note
from sweep import paste4
from tree import affine

INK = (0.03, 0.04, 0.03)
WIRE = (0.07, 0.20, 0.08)
CYC = [(1.00, 0.10, 0.08), (0.08, 0.92, 0.22), (0.12, 0.38, 1.00), (1.00, 0.70, 0.06), (1.00, 0.18, 0.62)]
HOT = (1.0, 0.97, 0.86)


def bulb(c, x, y, ang, sz, col, lit=1.0, g=None, galpha=1.0):
    """one cone bulb hanging from a wire at (x, y), pointing along ang (0 = down), sz long; lit 0..1 (0 = dull dark glass); g = glow context"""
    r, gg, b = col
    q = lambda v, k: v * (0.28 + 0.72 * lit) * k + (1 - lit) * 0.10
    c.save(), c.translate(x, y), c.rotate(ang)
    w = sz * 0.36
    c.new_path(), c.rectangle(-w * 0.62, -sz * 0.08, w * 1.24, sz * 0.30)
    c.set_source_rgba(WIRE[0] * 1.4, WIRE[1] * 1.4, WIRE[2] * 1.4, 1), c.fill()
    c.new_path()
    c.move_to(-w, sz * 0.22)
    c.curve_to(-w * 1.05, sz * 0.55, -w * 0.45, sz * 0.92, 0, sz * 1.02)
    c.curve_to(w * 0.45, sz * 0.92, w * 1.05, sz * 0.55, w, sz * 0.22)
    c.close_path()
    gr = cairo.RadialGradient(-w * 0.15, sz * 0.52, sz * 0.03, 0, sz * 0.55, sz * 0.62)
    core = lit * 0.75
    gr.add_color_stop_rgba(0, min(1, q(r, 0.35) + core), min(1, q(gg, 0.35) + core * 0.96), min(1, q(b, 0.35) + core * 0.92), 1)
    gr.add_color_stop_rgba(0.35, min(1, q(r, 1.0) + 0.12 * lit), min(1, q(gg, 1.0) + 0.12 * lit), min(1, q(b, 1.0) + 0.12 * lit), 1)
    gr.add_color_stop_rgba(1, q(r, 0.55), q(gg, 0.55), q(b, 0.55), 1)
    c.set_source(gr), c.fill_preserve()
    c.set_source_rgba(r * 0.25, gg * 0.25, b * 0.25, 0.8), c.set_line_width(max(1.0, sz * 0.05)), c.stroke()
    c.new_path(), c.arc(-w * 0.42, sz * 0.40, sz * 0.09, 0, 2 * math.pi), c.set_source_rgba(1, 1, 1, 0.55 + 0.3 * lit), c.fill()
    c.restore()
    if g is not None and lit > 0.02:
        g.save(), g.translate(x, y), g.rotate(ang)
        gr2 = cairo.RadialGradient(0, sz * 0.55, 0, 0, sz * 0.55, sz * 0.66)
        gr2.add_color_stop_rgba(0, min(1, r * 0.5 + 0.6), min(1, gg * 0.5 + 0.6), min(1, b * 0.5 + 0.6), lit * galpha)
        gr2.add_color_stop_rgba(0.55, r, gg, b, lit * galpha)
        gr2.add_color_stop_rgba(1, r, gg, b, 0)
        g.new_path(), g.arc(0, sz * 0.55, sz * 0.66, 0, 2 * math.pi), g.set_source(gr2), g.fill()
        g.restore()


def resample(pts, step):
    """points every `step` px along the polyline, with their tangent angle and position u (0..1) along it"""
    p = np.float32(pts)
    d = np.hypot(*np.diff(p, axis=0).T)
    s = np.concatenate([[0], np.cumsum(d)])
    if s[-1] < 1e-3:
        return []
    o = []
    for v in np.arange(step * 0.5, s[-1], step):
        i = min(len(d) - 1, int(np.searchsorted(s, v) - 1))
        u = (v - s[i]) / max(d[i], 1e-6)
        x, y = p[i] + (p[i + 1] - p[i]) * u
        o.append((float(x), float(y), math.atan2(p[i + 1][1] - p[i][1], p[i + 1][0] - p[i][0]), v / s[-1]))
    return o


def lstring(c, pts, sp=30.0, sz=30.0, lw=5.0, phase=0, lit=1.0, g=None, t=0.0, tw=0.0, seed=0, hang=0.45, keep=None):
    """a light string along pts (screen): a twisted wire, a bulb every sp px. lit = a number or a function of u (0..1 along the string);
    tw = twinkle amount; keep(x, y) -> False hides a bulb (and its wire is still drawn)"""
    if len(pts) < 2:
        return
    c.set_line_join(cairo.LINE_JOIN_ROUND), c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.new_path()
    for j, (x, y) in enumerate(pts):
        (c.line_to if j else c.move_to)(x, y)
    c.set_source_rgba(0, 0, 0, 0.40), c.set_line_width(lw * 1.7), c.stroke_preserve()
    c.set_source_rgba(*WIRE, 1), c.set_line_width(lw), c.stroke()
    rs = np.random.default_rng(seed)
    for j, (x, y, a, u) in enumerate(resample(pts, sp)):
        if keep is not None and not keep(x, y):
            continue
        L = lit(u) if callable(lit) else lit
        if tw:
            L *= 1 - tw * (0.5 + 0.5 * math.sin(t * (5 + 3 * rs.random()) + rs.random() * 6.28))
        ang = a - math.pi / 2 + (hang if j % 2 else -hang) + rs.normal(0, 0.1)
        bulb(c, x, y, ang, sz * rs.uniform(0.92, 1.08), CYC[(j + phase) % len(CYC)], max(0.0, min(1.0, L)), g)


def coil(cx, cy, r, turns=4.0, flat=0.42, spin=0.0, n=220):
    """points of a coiled string lying on the ground (an outward spiral squashed for perspective), plus a tail end"""
    pts = []
    for i in range(n):
        u = i / (n - 1)
        a = spin + u * turns * 2 * math.pi
        rr = r * (0.55 + 0.45 * u)
        pts.append((cx + rr * math.cos(a), cy + rr * flat * math.sin(a)))
    return pts


class Lights(Note):
    def __init__(self, d, stem="LITES"):
        Note.__init__(self, d, stem)
        self.NK = 60.0
        self.Htot = self.Lg + (self.J["torso"]["hip"][1] - self.J["torso"]["neck"][1]) + self.NK + self.Hhead

    def bulb(self, L, p, s, ang=0.0, G=None, k=1.0):
        """a joint (knee, elbow, shoulder): a round knot of the wound string, not a squashed segment"""
        q = self._g("seg", G)
        h, w = q.shape[:2]
        y0 = (h - w) // 2
        paste4(L, q[y0:y0 + w], affine(s * 1.05 * k, s * 1.05 * k, ang, w / 2, w / 2, p[0], p[1]))

    def face(self, L, Mh, hs, look_at=1.0, look=(0.0, 0.0), eyes=1.0, mouth=0.0, grin=1.0, t=0.0, G=None, wide=0.0):
        Jh = self.J["head"]
        g = (1.0, 1.0, 1.0) if G is None else (float(G[2]), float(G[1]), float(G[0]))
        P = lambda p: Mh @ np.float32([*self.src("head", p), 1])
        ang = math.atan2(Mh[1, 0], Mh[0, 0])
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(s)
        c.set_line_join(cairo.LINE_JOIN_ROUND), c.set_line_cap(cairo.LINE_CAP_ROUND)
        G_ = lambda col: tuple(col[i] * g[i] for i in range(3))
        ink, wirec, hot = G_(INK), G_(WIRE), G_(HOT)
        # ---- the mouth
        mx, my = P(Jh["mouth"])
        mo = max(0.0, min(1.3, mouth))
        c.save(), c.translate(mx, my), c.rotate(ang)
        Wm = 122 * hs * (0.9 + 0.1 * grin)
        if mo > 0.03:      # a dark hole, a row of small lit bulbs along the top and the bottom, a wire lip
            rx, ry = Wm * (0.70 + 0.25 * mo), (18 + 86 * mo) * hs
            c.new_path(), c.save(), c.scale(1, ry / rx), c.arc(0, 0, rx, 0, 2 * math.pi), c.restore()
            hg = cairo.RadialGradient(0, 0, 0, 0, 0, max(rx, ry))
            hg.add_color_stop_rgba(0, 0.0, 0.0, 0.0, 1), hg.add_color_stop_rgba(0.75, 0.05, 0.04, 0.02, 1), hg.add_color_stop_rgba(1, 0.16 * g[0], 0.10 * g[1], 0.04 * g[2], 1)
            c.set_source(hg), c.fill()
            for sg in (1, -1):
                m_ = 9
                for j in range(m_):
                    um = -0.82 + 1.64 * (j + 0.5) / m_
                    yb = -sg * ry * math.sqrt(max(0.0, 1 - um * um)) * 0.95
                    bulb(c, um * rx, yb, 0.0 if sg > 0 else math.pi, (26 + 8 * mo) * hs * (1 - 0.35 * abs(um)), G_(HOT), 1.0)
            c.new_path(), c.save(), c.scale(1, ry / rx), c.arc(0, 0, rx, 0, 2 * math.pi), c.restore()
            c.set_source_rgba(*wirec, 1), c.set_line_width(12 * hs), c.stroke()
        else:              # a far too wide grin: a dark gap between two wires, small white bulbs for teeth
            up = lambda x: -20 * hs + 16 * hs * grin * (1 - (x / Wm) ** 2)
            lo = lambda x: -20 * hs + (30 + 44 * grin) * hs * (1 - (x / Wm) ** 2)
            c.new_path()
            for j in range(31):
                x = -Wm + 2 * Wm * j / 30
                (c.line_to if j else c.move_to)(x, up(x))
            for j in range(30, -1, -1):
                x = -Wm + 2 * Wm * j / 30
                c.line_to(x, lo(x))
            c.close_path(), c.set_source_rgba(0.02, 0.02, 0.015, 1), c.fill()
            nt = 11
            for j in range(nt):
                x = -Wm * 0.92 + 1.84 * Wm * (j + 0.5) / nt
                yt = up(x)
                bulb(c, x, yt, 0.0, (lo(x) - up(x)) * 0.62, G_(HOT), 1.0)
                bulb(c, x + Wm / nt, lo(x), math.pi, (lo(x) - up(x)) * 0.42, G_(HOT), 0.9)
            for fn in (up, lo):
                c.new_path()
                for j in range(31):
                    x = -Wm + 2 * Wm * j / 30
                    (c.line_to if j else c.move_to)(x, fn(x))
                c.set_source_rgba(*wirec, 1), c.set_line_width(10 * hs), c.stroke()
        c.restore()
        # ---- the eyes: big globe bulbs in green sockets; a black filament pupil; brows of wire with small red bulbs
        lit = max(0.0, min(1.0, eyes))
        for i, e in enumerate(Jh["eyes"]):
            ex, ey = P(e)
            sg = -1 if i == 0 else 1
            r = (50 + 10 * wide) * hs * (1.0 if i == 0 else 0.95)
            c.save(), c.translate(ex, ey), c.rotate(ang)
            c.new_path(), c.arc(0, 0, r * 1.22, 0, 2 * math.pi), c.set_source_rgba(0, 0, 0, 0.85), c.fill()                 # socket shadow
            c.new_path(), c.arc(0, 0, r * 1.08, 0, 2 * math.pi), c.set_source_rgba(*tuple(v * 1.5 for v in wirec), 1), c.fill()  # green socket ring
            eg = cairo.RadialGradient(-r * 0.25, -r * 0.3, r * 0.05, 0, 0, r)
            if lit > 0.02:
                eg.add_color_stop_rgba(0, 1.0 * g[0], 1.0 * g[1], 1.0 * g[2], 1)
                eg.add_color_stop_rgba(0.45, hot[0], hot[1] * (0.95 - 0.1 * (1 - lit)), hot[2] * 0.75, 1)
                eg.add_color_stop_rgba(1, (0.55 + 0.45 * lit) * g[0], (0.30 + 0.30 * lit) * g[1], 0.05 * g[2], 1)
            else:
                eg.add_color_stop_rgba(0, 0.55 * g[0], 0.58 * g[1], 0.62 * g[2], 1)
                eg.add_color_stop_rgba(1, 0.16 * g[0], 0.18 * g[1], 0.20 * g[2], 1)
            c.new_path(), c.arc(0, 0, r, 0, 2 * math.pi), c.set_source(eg), c.fill()
            rngd = ((-0.55, -0.25), (0.5, 0.4))[i]
            dx = rngd[0] * (1 - look_at) + look[0] * look_at + 0.05 * math.sin(t * 5 + i)
            dy = rngd[1] * (1 - look_at) + look[1] * look_at
            pr = r * (0.22 - 0.08 * wide)
            if lit > 0.02:
                c.new_path(), c.arc(dx * r * 0.5, dy * r * 0.5, pr, 0, 2 * math.pi), c.set_source_rgba(*ink, lit), c.fill()
                c.new_path(), c.move_to(dx * r * 0.5 - pr * 0.5, dy * r * 0.5 + pr * 1.6), c.line_to(dx * r * 0.5, dy * r * 0.5), c.line_to(dx * r * 0.5 + pr * 0.5, dy * r * 0.5 + pr * 1.6)
                c.set_source_rgba(*ink, 0.6 * lit), c.set_line_width(3 * hs), c.stroke()   # the filament's legs
            c.new_path(), c.arc(-r * 0.38, -r * 0.42, r * 0.16, 0, 2 * math.pi), c.set_source_rgba(1, 1, 1, 0.75), c.fill()
            # the brow: a thick black wire, slanted (inner end low), three small red bulbs hanging from it
            x0_, y0_, x1_, y1_ = sg * 1.40 * r, -1.35 * r - 8 * hs * wide, -sg * 0.80 * r, -0.80 * r - 10 * hs * wide
            c.new_path(), c.move_to(x0_, y0_), c.line_to(x1_, y1_)
            c.set_source_rgba(*ink, 1), c.set_line_width(20 * hs), c.stroke()
            for k in range(3):
                u = 0.2 + 0.3 * k
                bulb(c, x0_ + (x1_ - x0_) * u, y0_ + (y1_ - y0_) * u - 6 * hs, math.pi + 0.3 * (k - 1), 22 * hs, G_((1.0, 0.12, 0.08)), 0.5 + 0.5 * lit)
            c.restore()
        a = surf_rgba(s, W, H)
        al = a[..., 3:] / 255
        L[:] = L * (1 - al) + a
