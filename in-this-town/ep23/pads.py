"""Sticky notes drawn live in cairo (In This Town #21): one note with a drop shadow, a darker glue strip, a curled corner, an optional bottom half
lifted towards us (lift 0..1: it breathes), and black-marker writing (Caveat). Colours are RGB 0..1."""
import math
import cairocffi as cairo

YEL = (1.00, 0.92, 0.35)
BLUE = (0.10, 0.65, 0.97)
PINK = (1.00, 0.27, 0.66)
LIME = (0.66, 0.92, 0.16)
ORNG = (1.00, 0.60, 0.20)
INK = (0.04, 0.04, 0.07)


def _poly(c, pts):
    c.new_path()
    for i, (px, py) in enumerate(pts):
        (c.line_to if i else c.move_to)(px, py)
    c.close_path()


def snote(c, x, y, sz, ang=0.0, col=YEL, txt=None, tsize=None, lift=0.0, curl=0.18, side=1, alpha=1.0, ink=INK, shadow=1.0, b=1.0,
          lines=0, seed=0, tcol=None, reveal=1.0):
    """a sticky note centred at (x, y), side sz px, rotated ang. lift: the lower half bends up (foreshortened, lighter), the curl grows with it."""
    h = sz / 2
    cr = curl * sz * (1 + 0.8 * lift)
    yb = h - lift * sz * 0.42            # where the lifted bottom edge appears
    c.save(), c.translate(x, y), c.rotate(ang)
    if side > 0:
        pts = [(-h, -h), (h, -h), (h, yb - cr), (h - cr, yb), (-h, yb)]
        a0, a1, tip = (h, yb - cr), (h - cr, yb), (h - cr * 0.95, yb - cr * 0.95)
    else:
        pts = [(-h, -h), (h, -h), (h, yb), (-h + cr, yb), (-h, yb - cr)]
        a0, a1, tip = (-h, yb - cr), (-h + cr, yb), (-h + cr * 0.95, yb - cr * 0.95)
    if shadow > 0:
        for dx, dy, a in ((sz * 0.03, sz * 0.07 + lift * sz * 0.10, 0.22), (sz * 0.015, sz * 0.035, 0.18)):
            _poly(c, [(px * 1.02 + dx, py * 1.02 + dy) for px, py in pts])
            c.set_source_rgba(0, 0, 0, a * alpha * shadow), c.fill()
    r, g, bl = [min(1.0, v * b) for v in col]
    gr = cairo.LinearGradient(0, -h, 0, yb)
    gr.add_color_stop_rgba(0.0, r * 0.90, g * 0.90, bl * 0.90, alpha)
    gr.add_color_stop_rgba(0.22, r * 0.97, g * 0.97, bl * 0.97, alpha)
    gr.add_color_stop_rgba(0.55, r, g, bl, alpha)
    gr.add_color_stop_rgba(1.0, min(1, r * (1.06 + 0.10 * lift)), min(1, g * (1.06 + 0.10 * lift)), min(1, bl * (1.06 + 0.10 * lift)), alpha)
    _poly(c, pts)
    c.set_source(gr), c.fill_preserve()
    c.set_source_rgba(r * 0.55, g * 0.55, bl * 0.55, 0.45 * alpha), c.set_line_width(max(1.0, sz * 0.012)), c.stroke()
    if lift > 0.02:   # the bend line where the note leaves the glue
        c.move_to(-h, -h + sz * 0.30), c.line_to(h, -h + sz * 0.30)
        c.set_source_rgba(0, 0, 0, 0.10 * lift * alpha), c.set_line_width(sz * 0.02), c.stroke()
    if lines:
        c.set_source_rgba(*ink, 0.5 * alpha), c.set_line_width(max(1.2, sz * 0.03)), c.set_line_cap(cairo.LINE_CAP_ROUND)
        for j in range(lines):
            yy = -h * 0.45 + j * sz * 0.24
            c.move_to(-h * 0.7, yy)
            for q in range(1, 9):
                u = q / 8
                c.line_to(-h * 0.7 + h * 1.3 * u, yy + sz * 0.03 * math.sin(u * 17 + j * 2 + seed))
            c.stroke()
    if txt:
        c.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        rows = txt.split("\n")
        fs = tsize or sz * (0.62 if len(rows) == 1 and len(rows[0]) <= 2 else 0.36 if len(rows) == 1 else 0.30)
        c.set_font_size(fs)
        mw = max(c.text_extents(r_)[4] for r_ in rows)
        if mw > 0.84 * sz:   # fit the writing inside the note
            fs *= 0.84 * sz / mw
            c.set_font_size(fs)
        if fs * 0.95 * len(rows) > 0.86 * sz:
            fs = 0.86 * sz / (0.95 * len(rows))
            c.set_font_size(fs)
        tot = fs * 0.95 * len(rows)
        sq = 1.0 - 0.42 * lift * 0.5
        for j, row in enumerate(rows):
            fr = max(0.0, min(1.0, reveal * len(rows) - j))   # rows are written one after another, left to right
            if fr <= 0:
                continue
            e = c.text_extents(row)
            yy = -tot / 2 + fs * 0.95 * (j + 0.5) - sz * 0.03
            c.save(), c.translate(0, yy * sq), c.scale(1, sq)
            if fr < 1:
                c.rectangle(-h, -fs * 1.2, (h - e[4] / 2) + e[4] * fr, fs * 2.4), c.clip()
            c.move_to(-e[4] / 2 - e[0], e[3] / 2 - (e[3] + e[1]))
            c.text_path(row)
            c.set_source_rgba(*(tcol or ink), 0.95 * alpha), c.fill()
            c.restore()
    # the curled corner: the pale back, folded over
    _poly(c, [a0, a1, (tip[0] + sz * 0.01, tip[1] + sz * 0.03)])
    c.set_source_rgba(0, 0, 0, 0.22 * alpha), c.fill()
    _poly(c, [a0, a1, tip])
    pb = [min(1.0, 0.55 * v * b + 0.45 * b) for v in col]
    gb = cairo.LinearGradient(*a0, *tip)
    gb.add_color_stop_rgba(0, pb[0] * 0.90, pb[1] * 0.90, pb[2] * 0.90, alpha), gb.add_color_stop_rgba(1, min(1, pb[0] * 1.08), min(1, pb[1] * 1.08), min(1, pb[2] * 1.08), alpha)
    c.set_source(gb), c.fill_preserve()
    c.set_source_rgba(r * 0.5, g * 0.5, bl * 0.5, 0.4 * alpha), c.set_line_width(max(1.0, sz * 0.012)), c.stroke()
    c.restore()


def marker_eye(c, x, y, r, ang=0.0, eyes=1.0, look=(0.0, 0.0), wide=0.0, side=-1, lw=None, ink=INK, brow=True):
    """a black-marker eye: a wobbly ring, a pin pupil that looks round (look in -1..1, screen terms), an angry slanted brow; eyes 0 = shut (a line)"""
    lw = lw or r * 0.20
    c.save(), c.translate(x, y), c.rotate(ang)
    c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_line_join(cairo.LINE_JOIN_ROUND)
    rr = r * (1 + 0.18 * wide)
    if eyes > 0.08:
        c.new_path()
        for j in range(25):
            q = 2 * math.pi * j / 24
            k = rr * (1 + 0.05 * math.sin(q * 3 + side))
            (c.line_to if j else c.move_to)(k * math.cos(q), k * 1.08 * math.sin(q) * eyes)
        c.close_path()
        c.set_source_rgba(1, 1, 1, 0.55), c.fill_preserve()
        c.set_source_rgba(*ink, 1), c.set_line_width(lw), c.stroke()
        c.restore()
        px = x + look[0] * rr * 0.45
        py = y + look[1] * rr * 0.45 * eyes
        c.arc(px, py, rr * (0.30 - 0.12 * wide) * max(0.3, eyes), 0, 2 * math.pi)
        c.set_source_rgba(*ink, 1), c.fill()
        c.save(), c.translate(x, y), c.rotate(ang)
    else:
        c.move_to(-rr, 0), c.curve_to(-rr * 0.4, rr * 0.35, rr * 0.4, rr * 0.35, rr, 0)
        c.set_source_rgba(*ink, 1), c.set_line_width(lw), c.stroke()
    if brow:   # inner end low: angry
        c.move_to(side * 1.25 * rr, -1.45 * rr - 0.2 * rr * wide), c.line_to(-side * 0.95 * rr, -0.95 * rr - 0.25 * rr * wide)
        c.set_source_rgba(*ink, 1), c.set_line_width(lw * 1.35), c.stroke()
    c.restore()
