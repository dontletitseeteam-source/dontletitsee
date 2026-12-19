"""The live-stream screen (our own design, no platform's UI): LIVE pill, viewer count, chat, the donation banner, captions."""
import math
import cairocffi as cairo
from engine25 import text, W, H, YEL, RED, WHT

COL = [(1.0, 0.55, 0.75), (0.45, 0.85, 1.0), (0.62, 1.0, 0.55), (1.0, 0.78, 0.35), (0.80, 0.66, 1.0), (1.0, 0.60, 0.45)]
NAMES = {}


def rr(c, x, y, w, h, r):
    c.new_path()
    for a, ox, oy in ((0, x + w - r, y + h - r), (1, x + r, y + h - r), (2, x + r, y + r), (3, x + w - r, y + r)):
        c.arc(ox, oy, r, a * math.pi / 2, (a + 1) * math.pi / 2)
    c.close_path()


def font(c, size, bold=True, fam="Inter Display"):
    c.select_font_face(fam, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)


def label(c, s, x, y, col=(1, 1, 1), a=1.0):
    c.move_to(x, y)
    c.set_source_rgba(*col, a)
    c.show_text(s)


def live(c, t, viewers, live=True, title="MILO IS OUTSIDE"):
    x, y = 56, 196
    rr(c, x, y, 168, 70, 18)
    c.set_source_rgba(*((0.93, 0.10, 0.16) if live else (0.35, 0.35, 0.38)), 1), c.fill()
    font(c, 44)
    if live:
        c.arc(x + 30, y + 35, 10 + 2.0 * math.sin(t * 6), 0, 2 * math.pi), c.set_source_rgb(1, 1, 1), c.fill()
        label(c, "LIVE", x + 52, y + 51)
    else:
        label(c, "LIVE", x + 52, y + 51, a=0.4)
    s = f"{int(viewers):,}"
    e = c.text_extents(s)[4]
    rr(c, x + 182, y, e + 94, 70, 18), c.set_source_rgba(0, 0, 0, 0.52), c.fill()
    ex, ey = x + 218, y + 35  # an eye
    c.move_to(ex - 22, ey), c.curve_to(ex - 8, ey - 18, ex + 8, ey - 18, ex + 22, ey), c.curve_to(ex + 8, ey + 18, ex - 8, ey + 18, ex - 22, ey)
    c.set_source_rgb(1, 1, 1), c.set_line_width(5), c.stroke()
    c.arc(ex, ey, 6.5, 0, 2 * math.pi), c.fill()
    label(c, s, x + 256, y + 51)
    font(c, 34)
    c.move_to(x + 4, y + 116), c.text_path(title), c.set_source_rgba(0, 0, 0, 0.8), c.set_line_width(8), c.set_line_join(cairo.LINE_JOIN_ROUND), c.stroke_preserve()
    c.set_source_rgb(1, 1, 1), c.fill()


def chat(c, t, msgs, y0=1652, n=4, x=50):
    """msgs = [(time, name, text)]; the newest slides in at the bottom"""
    seen = [m for m in msgs if m[0] <= t]
    if not seen:
        return
    push = min(1.0, (t - seen[-1][0]) / 0.10)
    LH = 64
    for i, (t0, nm, tx) in enumerate(reversed(seen[-(n + 1):])):
        y = y0 - LH * (i - 1 + push) - LH
        a = 1.0 if i < n - 1 else max(0.0, (1 - push) if i == n else 1.0)
        if i == 0:
            a = push
        if a <= 0:
            continue
        font(c, 41)
        e1 = c.text_extents(nm)[4]
        hot = tx.isupper() and len(tx) > 2
        e2 = c.text_extents(tx)[4]
        rr(c, x, y, e1 + e2 + 52, LH - 8, 16), c.set_source_rgba(0, 0, 0, 0.50 * a), c.fill()
        if tx == "left":
            label(c, nm, x + 16, y + 42, (0.55, 0.55, 0.58), a)
            label(c, tx, x + e1 + 34, y + 42, (0.55, 0.55, 0.58), a)
            continue
        label(c, nm, x + 16, y + 42, COL[NAMES.get(nm, sum(map(ord, nm)) % 6)], a)
        label(c, tx, x + e1 + 34, y + 42, (1, 0.92, 0.35) if hot else (1, 1, 1), a)


def banner(c, t, t0, t1, who, amount, line, w0, y=330, spooky=False):
    """the donation alert: drops in, the robot reads the line, the words type out with it (w0 = [(start, word)])"""
    a = t - t0
    if a < 0 or t > t1 + 0.28:
        return
    u = min(1.0, a / 0.16)
    drop = (1 - (1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2)) * -420
    if t > t1:
        drop = -420 * ((t - t1) / 0.28) ** 2
    c.save()
    c.translate(0, drop)
    bx, bw, bh = 60, W - 120, 250
    rr(c, bx + 6, y + 12, bw, bh, 34), c.set_source_rgba(0, 0, 0, 0.35), c.fill()
    rr(c, bx, y, bw, bh, 34)
    g = cairo.LinearGradient(bx, y, bx + bw, y + bh)
    for s, col in (((0, (0.10, 0.10, 0.12)), (1, (0.02, 0.02, 0.03))) if spooky else ((0, (0.43, 0.20, 0.93)), (1, (0.20, 0.36, 0.98)))):
        g.add_color_stop_rgb(s, *col)
    c.set_source(g), c.fill()
    wob = 0.10 * math.sin(t * 9) * max(0, 1 - a / 1.2)  # a cookie as the alert's picture
    c.save()
    c.translate(bx + 108, y + 128), c.rotate(wob)
    c.arc(0, 0, 70, 0, 2 * math.pi)
    c.set_source_rgb(*((0.86, 0.58, 0.30) if not spooky else (0.10, 0.09, 0.09))), c.fill()
    c.arc(0, 0, 70, 0, 2 * math.pi), c.set_source_rgb(*((0.62, 0.38, 0.17) if not spooky else (0.25, 0.22, 0.22))), c.set_line_width(6), c.stroke()
    if spooky:
        for s_ in (-1, 1):
            c.arc(s_ * 22, -10, 9, 0, 2 * math.pi), c.set_source_rgb(1.0, 0.55, 0.12), c.fill()
        c.move_to(-26, 26), c.curve_to(-10, 40, 10, 40, 26, 26), c.set_source_rgb(1.0, 0.55, 0.12), c.set_line_width(5), c.stroke()
    else:
        for cx_, cy_, r_ in ((-30, -22, 11), (18, -34, 9), (28, 8, 12), (-8, 18, 10), (-36, 22, 8), (8, -6, 7), (34, 38, 7)):
            c.arc(cx_, cy_, r_, 0, 2 * math.pi), c.set_source_rgb(0.30, 0.16, 0.08), c.fill()
    c.restore()
    font(c, 42)
    label(c, f"{who} sent ${amount}", bx + 212, y + 66, (1, 0.86, 0.30))
    said = [w for s, w in w0 if t >= s - 0.04]
    size = 74
    font(c, size)
    lines, cur = [], ""
    for w in [w for _, w in w0]:
        q = (cur + " " + w).strip()
        if c.text_extents(q)[4] > bw - 250 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = q
    lines.append(cur)
    k = 0
    for i, ln in enumerate(lines):
        x = bx + 212
        for w in ln.split():
            if k < len(said):
                label(c, w, x, y + (150 if len(lines) == 1 else 138) + i * 80)
            x += c.text_extents(w + " ")[4] if w else 0
            k += 1
    c.restore()


def caption(c, t, W2, hot, red, y=1330):
    g, cur, G = [], [], []
    for s, e, w, k in W2:
        if cur and (k != cur[-1][3]):
            G.append(cur)
            cur = []
        cur.append((s, e, w, k))
        if w[-1] in ",.?!…" or len(cur) == 3:
            G.append(cur)
            cur = []
    if cur:
        G.append(cur)
    for gi, g in enumerate(G):
        nxt = G[gi + 1][0][0] - 0.03 if gi + 1 < len(G) else 1e9
        if g[0][0] - 0.03 <= t < min(nxt, g[-1][1] + 0.5):
            txt = " ".join(w for _, _, w, _ in g).upper().replace("...", "…")
            h = any(w.lower().strip(".,?!…") in hot for _, _, w, _ in g)
            col = (RED if g[0][3] in red else YEL) if h else WHT
            text(c, txt, W / 2, y, 100 if len(txt) < 15 else 82, col, scale=0.8 + 0.2 * min(1, (t - g[0][0] + 0.03) / 0.08))
            break


def ring(c, t, a, x=56, y=196):
    """the viewer count is 1: a red ring around it, then THAT'S YOU"""
    font(c, 44)
    e = c.text_extents("1")[4]
    cx, cy = x + 182 + (e + 94) / 2, y + 35
    k = min(1.0, a / 0.2)
    r = 70 + 8 * math.sin(t * 9)
    c.save(), c.translate(cx, cy), c.scale(1.6, 1.0), c.arc(0, 0, r * (1.6 - 0.6 * k), 0, 2 * math.pi), c.restore()
    c.set_source_rgba(0.95, 0.12, 0.12, k), c.set_line_width(9), c.stroke()
    if a > 0.55:
        b = min(1.0, (a - 0.55) / 0.12)
        font(c, 58)
        s = "THAT'S YOU"
        c.move_to(cx + 100, cy), c.line_to(cx + 74, cy), c.set_source_rgba(1.0, 0.22, 0.2, b), c.set_line_width(7), c.stroke()
        c.move_to(cx + 112, cy + 22), c.text_path(s)
        c.set_source_rgba(0, 0, 0, b), c.set_line_width(12), c.set_line_join(cairo.LINE_JOIN_ROUND), c.stroke_preserve()
        c.set_source_rgba(1.0, 0.22, 0.2, b), c.fill()
