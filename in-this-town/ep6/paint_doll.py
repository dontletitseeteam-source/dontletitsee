"""OUR shelf doll (In This Town #6): a wooden peg doll, painted dark hair cap, two small oval eyes, a thin painted smile, teal striped romper,
mustard neckerchief, limbs far too long. Painted with cairo part by part (own alpha per part, so head, arms and legs can move later), then
blended into the generated room with img2img (localgen.py --hires, strength ~0.36). The design is ours: no pointed hat, no red suit.

  python3 paint_doll.py <plates_dir> <depth_dir> <out_dir> [keys]      specs: scenes.json next to this file
Coordinates: x normalized to the width, y to the height; radii and widths normalized to the width."""
import json, math, os, sys
import cairocffi as cairo
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WOOD, HAIR, TEAL, CREAM, MUST, SHOE = (0.93, 0.74, 0.50), (0.20, 0.11, 0.07), (0.07, 0.50, 0.50), (0.97, 0.90, 0.74), (0.96, 0.66, 0.10), (0.42, 0.20, 0.10)
UP = (1088, 1920)  # painted at the size of the final blend
k_ = lambda c, f: tuple(min(1.0, max(0.0, v * f)) for v in c)


def shade(ctx, x, y, r, col, sun=(-0.4, -0.5)):
    g = cairo.RadialGradient(x + sun[0] * r * 0.6, y + sun[1] * r * 0.6, r * 0.05, x, y, r * 1.1)
    g.add_color_stop_rgb(0, *k_(col, 1.16))
    g.add_color_stop_rgb(0.45, *col)
    g.add_color_stop_rgb(1, *k_(col, 0.50))
    ctx.set_source(g)


def path(ctx, pts):
    """smooth curve through the points"""
    ctx.move_to(*pts[0])
    if len(pts) == 2:
        ctx.line_to(*pts[1])
        return
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        ctx.curve_to(*c1, *c2, *p2)


def limb(ctx, pts, w):
    """striped sleeve / leg: dark edge, teal, cream rings (dashes), a light line along the lit side"""
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    path(ctx, pts), ctx.set_source_rgb(*k_(TEAL, 0.42)), ctx.set_line_width(w), ctx.stroke()
    path(ctx, pts), ctx.set_source_rgb(*TEAL), ctx.set_line_width(w * 0.86), ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    ctx.set_dash([w * 0.34, w * 0.62])
    path(ctx, pts), ctx.set_source_rgb(*k_(CREAM, 0.62)), ctx.set_line_width(w * 0.98), ctx.stroke()
    path(ctx, pts), ctx.set_source_rgb(*CREAM), ctx.set_line_width(w * 0.80), ctx.stroke()
    ctx.set_dash([])
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.save()
    ctx.translate(-w * 0.2, -w * 0.06)
    path(ctx, pts), ctx.set_source_rgba(1, 1, 1, 0.20), ctx.set_line_width(w * 0.22), ctx.stroke()
    ctx.restore()
    ctx.save()
    ctx.translate(w * 0.26, w * 0.08)
    path(ctx, pts), ctx.set_source_rgba(0, 0.03, 0.06, 0.22), ctx.set_line_width(w * 0.34), ctx.stroke()
    ctx.restore()


def hand(ctx, x, y, ang, w, spread=0.5, point=False):
    """wooden palm ball with four long peg fingers and a thumb, fingers along ang"""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    fl = w * 1.75
    for i, a in enumerate((-0.42, -0.14, 0.14, 0.42)):
        L = fl * (1.0 if i in (1, 2) else 0.86)
        if point:
            L = fl * 1.35 if i == 1 else fl * 0.45
        a2 = ang + a * (0.5 + 1.4 * spread) * (0.4 if point and i == 1 else 1)
        for col, ww in ((k_(WOOD, 0.45), 0.46), (WOOD, 0.34)):
            ctx.move_to(x, y)
            ctx.line_to(x + L * math.cos(a2), y + L * math.sin(a2))
            ctx.set_source_rgb(*col), ctx.set_line_width(w * ww), ctx.stroke()
    a2 = ang + 1.25
    for col, ww in ((k_(WOOD, 0.45), 0.46), (WOOD, 0.34)):
        ctx.move_to(x, y)
        ctx.line_to(x + fl * 0.6 * math.cos(a2), y + fl * 0.6 * math.sin(a2))
        ctx.set_source_rgb(*col), ctx.set_line_width(w * ww), ctx.stroke()
    ctx.arc(x, y, w * 0.62, 0, 2 * math.pi)
    shade(ctx, x, y, w * 0.62, WOOD), ctx.fill()


def shoe(ctx, x, y, ang, w):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(1.35, 0.85)
    ctx.arc(w * 0.28, 0, w * 0.72, 0, 2 * math.pi)
    ctx.restore()
    shade(ctx, x, y, w * 1.1, SHOE), ctx.fill()


def trunk(ctx, x, y0, y1, w0, w1, tilt=0.0):
    """body: neck at (x,y0), hips at (x + tilt, y1)"""
    x1 = x + tilt
    ctx.move_to(x - w0, y0)
    ctx.curve_to(x - w0 * 1.15, (y0 + y1) / 2, x1 - w1, (y0 + y1) / 2, x1 - w1, y1)
    ctx.curve_to(x1 - w1 * 0.6, y1 + w1 * 0.35, x1 + w1 * 0.6, y1 + w1 * 0.35, x1 + w1, y1)
    ctx.curve_to(x1 + w1, (y0 + y1) / 2, x + w0 * 1.15, (y0 + y1) / 2, x + w0, y0)
    ctx.close_path()
    p = ctx.copy_path()
    g = cairo.LinearGradient(x - w1, 0, x + w1, 0)
    for s, f in ((0, 0.85), (0.3, 1.12), (0.65, 0.95), (1, 0.45)):
        g.add_color_stop_rgb(s, *k_(TEAL, f))
    ctx.set_source(g)
    ctx.fill()
    ctx.save()
    ctx.append_path(p)
    ctx.clip()
    n = 5
    for i in range(n):
        yy = y0 + (y1 - y0) * (i + 0.55) / n
        ctx.move_to(x1 - w1 * 1.3, yy)
        ctx.curve_to(x1 - w1 * 0.4, yy + w1 * 0.16, x1 + w1 * 0.4, yy + w1 * 0.16, x1 + w1 * 1.3, yy)
        g = cairo.LinearGradient(x - w1, 0, x + w1, 0)
        for s, f in ((0, 0.8), (0.3, 1.0), (0.65, 0.9), (1, 0.5)):
            g.add_color_stop_rgb(s, *k_(CREAM, f))
        ctx.set_source(g)
        ctx.set_line_width((y1 - y0) / n * 0.42)
        ctx.stroke()
    ctx.restore()


def kerchief(ctx, x, y, r, knot=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, 0.42)
    ctx.arc(0, 0, r * 0.78, 0, 2 * math.pi)
    ctx.restore()
    shade(ctx, x, y, r * 0.8, MUST), ctx.fill()
    if not knot:
        return
    for s in (-1, 1):
        ctx.move_to(x, y + r * 0.12)
        ctx.line_to(x + s * r * 0.42, y + r * 0.78)
        ctx.line_to(x + s * r * 0.08, y + r * 0.66)
        ctx.close_path()
        ctx.set_source_rgb(*k_(MUST, 0.86)), ctx.fill()
    ctx.arc(x, y + r * 0.2, r * 0.16, 0, 2 * math.pi)
    shade(ctx, x, y + r * 0.2, r * 0.16, MUST), ctx.fill()


def features(ctx, x, y, r, look=(0, 0), mouth="smile", wide=1.0, lid=0.0, eye=1.0):
    """the painted face (also drawn live, frame by frame, by the engine). look moves the whole face across the ball; lid 0..1 closes the eyes"""
    lx, ly = look[0] * r, look[1] * r
    sq = 1 - 0.35 * abs(look[0])
    for s in (-1, 1):  # faint round cheeks
        ctx.arc(x + lx + s * 0.50 * r * sq, y + ly + 0.26 * r, 0.13 * r, 0, 2 * math.pi)
        ctx.set_source_rgba(0.86, 0.34, 0.24, 0.30), ctx.fill()
    for s in (-1, 1):
        ex, ey = x + lx * 1.12 + s * 0.34 * r * sq, y + ly + 0.02 * r
        ctx.save()
        ctx.translate(ex, ey)
        ctx.scale(0.78 * sq * eye, max(0.07, 1.22 * (1 - lid)) * eye)
        ctx.arc(0, 0, 0.115 * r, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgb(0.04, 0.03, 0.04), ctx.fill()
        if lid < 0.5:
            ctx.arc(ex - 0.03 * r, ey - 0.055 * r, 0.026 * r, 0, 2 * math.pi)
            ctx.set_source_rgba(1, 1, 1, 0.85), ctx.fill()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgb(0.34, 0.10, 0.07)
    ctx.set_line_width(0.042 * r)
    mx, my = x + lx * 1.05, y + ly + 0.42 * r
    if mouth == "smile":
        ctx.move_to(mx - 0.30 * r * wide * sq, my - 0.05 * r * wide)
        ctx.curve_to(mx - 0.14 * r * wide, my + 0.13 * r * wide, mx + 0.14 * r * wide, my + 0.13 * r * wide, mx + 0.30 * r * wide * sq, my - 0.05 * r * wide)
        ctx.stroke()
    elif mouth == "flat":
        ctx.move_to(mx - 0.20 * r * wide, my + 0.02 * r), ctx.line_to(mx + 0.20 * r * wide, my + 0.02 * r), ctx.stroke()
    elif mouth == "frown":
        ctx.move_to(mx - 0.24 * r * wide, my + 0.10 * r)
        ctx.curve_to(mx - 0.1 * r, my - 0.07 * r, mx + 0.1 * r, my - 0.07 * r, mx + 0.24 * r * wide, my + 0.10 * r)
        ctx.stroke()
    elif mouth == "o":
        ctx.save()
        ctx.translate(mx, my + 0.05 * r), ctx.scale(0.75, 1.1), ctx.arc(0, 0, 0.12 * r * wide, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgb(0.12, 0.03, 0.03), ctx.fill()


def headball(ctx, x, y, r, face=None):
    ctx.save()
    ctx.translate(x, y), ctx.scale(1, 1.08), ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.restore()
    shade(ctx, x, y, r * 1.05, WOOD), ctx.fill()
    ctx.save()  # painted hair cap with a centre part
    ctx.translate(x, y), ctx.scale(1, 1.08), ctx.arc(0, 0, r * 1.004, 0, 2 * math.pi)
    ctx.restore()
    ctx.clip()
    ctx.move_to(x - r * 1.1, y + r * 0.10)
    ctx.curve_to(x - r * 0.92, y - r * 0.40, x - r * 0.45, y - r * 0.42, x, y - r * 0.72)
    ctx.curve_to(x + r * 0.45, y - r * 0.42, x + r * 0.92, y - r * 0.40, x + r * 1.1, y + r * 0.10)
    ctx.line_to(x + r * 1.1, y - r * 1.3)
    ctx.line_to(x - r * 1.1, y - r * 1.3)
    ctx.close_path()
    shade(ctx, x, y - r * 0.5, r * 1.1, HAIR), ctx.fill()
    ctx.set_line_width(r * 0.10)
    ctx.arc(x, y - r * 0.1, r * 0.80, math.pi * 1.16, math.pi * 1.42)
    ctx.set_source_rgba(1, 0.92, 0.85, 0.20), ctx.stroke()
    ctx.reset_clip()
    if face is not None:
        features(ctx, x, y, r, **face)


def tape(ctx, x0, y0, x1, y1, w):
    """a strip of duct tape: flat, shiny grey, woven threads, wrinkles, torn ends"""
    a, L = math.atan2(y1 - y0, x1 - x0), math.hypot(x1 - x0, y1 - y0)
    r = np.random.default_rng(int(x0 + y0))
    ctx.save()
    ctx.translate(x0, y0)
    ctx.rotate(a)
    ctx.move_to(0, -w / 2)
    for i in range(1, 9):
        ctx.line_to(L * i / 8, -w / 2 + r.uniform(-0.02, 0.02) * w)
    n = 12
    for i in range(1, n):
        ctx.line_to(L + r.uniform(-0.10, 0.12) * w, -w / 2 + w * i / n)
    for i in range(8, -1, -1):
        ctx.line_to(L * i / 8, w / 2 + r.uniform(-0.02, 0.02) * w)
    for i in range(1, n):
        ctx.line_to(r.uniform(-0.12, 0.10) * w, w / 2 - w * i / n)
    ctx.close_path()
    p = ctx.copy_path()
    g = cairo.LinearGradient(0, 0, L, 0)  # light slides along the strip where it bends over the arms and the body
    for s, v in ((0, 0.60), (0.14, 0.66), (0.24, 0.82), (0.33, 0.60), (0.47, 0.74), (0.60, 0.80), (0.70, 0.58), (0.80, 0.76), (0.90, 0.64), (1, 0.55)):
        g.add_color_stop_rgb(s, v, v * 1.01, v * 1.04)
    ctx.set_source(g), ctx.fill()
    ctx.append_path(p), ctx.clip()
    for i in range(int(L / (w * 0.055))):  # weave
        u = (i + 0.5) * w * 0.055
        ctx.move_to(u, -w / 2), ctx.line_to(u, w / 2), ctx.set_source_rgba(0, 0, 0, 0.07), ctx.set_line_width(w * 0.012), ctx.stroke()
    for i in range(14):
        v = -w / 2 + w * (i + 0.5) / 14
        ctx.move_to(0, v), ctx.line_to(L, v), ctx.set_source_rgba(0, 0, 0, 0.06), ctx.set_line_width(w * 0.012), ctx.stroke()
    for _ in range(16):  # wrinkles: a dark line with a bright one beside it
        u, sl, v0, v1 = r.uniform(0.04, 0.96) * L, r.uniform(-0.55, 0.55) * w, r.uniform(-0.5, 0.0) * w, r.uniform(0.05, 0.5) * w
        for off, col in ((0, (0.16, 0.17, 0.19, 0.42)), (w * 0.028, (1, 1, 1, 0.50))):
            ctx.move_to(u + off, v0)
            ctx.curve_to(u + off + sl * 0.3, v0 * 0.4, u + off + sl * 0.9, v1 * 0.4, u + off + sl, v1)
            ctx.set_source_rgba(*col), ctx.set_line_width(w * 0.022), ctx.stroke()
    ctx.restore()


def doll(h, w, s):
    """-> list of (part name, rgba premultiplied) back to front"""
    P = lambda p: (p[0] * w, p[1] * h)
    W1 = s["limb"] * w
    hx, hy, hr = s["head"][0] * w, s["head"][1] * h, s["head"][2] * w
    nx, ny = P(s.get("neck", (s["head"][0], (hy + hr * 1.0) / h)))
    hipx, hipy = P(s["hips"])
    bw = s.get("body", 1.0) * hr
    out = []

    def part(name, fn):
        a = np.zeros((h, w, 4), np.uint8)
        sf = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
        fn(cairo.Context(sf))
        sf.flush()
        out.append((name, a))

    def arm(side):
        def f(c):
            pts = [P(p) for p in s["arm" + side]]
            limb(c, pts, W1)
            a = math.atan2(pts[-1][1] - pts[-2][1], pts[-1][0] - pts[-2][0])
            hand(c, *pts[-1], a + s.get("hand" + side, 0.0), W1 * 0.95, s.get("spread", 0.5), s.get("point") == side)
        return f

    def leg(side):
        def f(c):
            pts = [P(p) for p in s["leg" + side]]
            limb(c, pts, W1 * 1.12)
            shoe(c, *pts[-1], s.get("foot" + side, 0.0 if side == "R" else math.pi), W1)
        return f

    def bod(c):
        trunk(c, nx, ny, hipy, bw * 0.42, bw * 0.62, hipx - nx)

    def hd(c):
        c.translate(hx, hy), c.rotate(s.get("tilt", 0.0)), c.translate(-hx, -hy)
        headball(c, hx, hy, hr, s.get("face", {}) if not s.get("back") else None)
        if s.get("back"):  # seen from behind: the hair cap covers the ball down to the neck
            c.arc(hx, hy, hr * 1.01, 0, 2 * math.pi), shade(c, hx, hy, hr * 1.05, HAIR), c.fill()

    fns = {"body": bod, "kerchief": lambda c: kerchief(c, nx, ny + hr * 0.04, hr * 0.80, not s.get("back")), "head": hd}
    for n in s.get("order", ["armL", "armR", "legL", "legR", "body", "kerchief", "head"]):
        if n in fns:
            part(n, fns[n])
        elif n in s:
            part(n, (arm if n.startswith("arm") else leg)(n[-1]))
    for i, a in enumerate(s.get("tape", [])):
        part(f"tape{i}", lambda c: tape(c, a[0] * w, a[1] * h, a[2] * w, a[3] * h, a[4] * w))
    return out


def claw(ctx, x, y, ang, w, L, rim, dark):
    """long thin fingers of the thing"""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND), ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    for col, f in ((rim, 1.0), (dark, 0.72)):
        for i, a in enumerate((-0.34, -0.10, 0.14, 0.40)):
            q = L * (1.0, 1.12, 1.05, 0.82)[i]
            kx, ky = x + 0.5 * q * math.cos(ang + a * 1.3), y + 0.5 * q * math.sin(ang + a * 1.3)
            ctx.move_to(x, y), ctx.line_to(kx, ky)
            ctx.line_to(kx + 0.55 * q * math.cos(ang + a * 0.4), ky + 0.55 * q * math.sin(ang + a * 0.4))
            ctx.set_source_rgb(*col), ctx.set_line_width(w * f * 0.55), ctx.stroke()
        ctx.arc(x, y, w * 0.6 * f, 0, 2 * math.pi), ctx.set_source_rgb(*col), ctx.fill()


def thing(ctx, w, h, s):
    """what lives in the basement: too tall, smooth, black; its eyes are drawn live by the engine"""
    rim, dark = tuple(s.get("rim", (0.20, 0.17, 0.16))), tuple(s.get("dark", (0.025, 0.022, 0.028)))
    P = lambda p: (p[0] * w, p[1] * h)
    lw = s["limb"] * w
    for col, gr in ((rim, 1.0), (dark, 0.0)):
        g = gr * 0.006 * w
        ctx.set_source_rgb(*col)
        pts = [P(p) for p in s["spine"]]  # neck .. hips .. floor
        path(ctx, pts), ctx.set_line_cap(cairo.LINE_CAP_ROUND), ctx.set_line_join(cairo.LINE_JOIN_ROUND), ctx.set_line_width(s["trunk"] * w + g), ctx.stroke()
        for a in s.get("arms", []):
            path(ctx, [P(p) for p in a["pts"]]), ctx.set_line_width(lw + g), ctx.stroke()
        x, y, r = s["head"][0] * w, s["head"][1] * h, s["head"][2] * w
        ctx.save(), ctx.translate(x, y), ctx.rotate(s.get("tilt", 0)), ctx.scale(1, 1.28), ctx.arc(0, 0, r + g, 0, 2 * math.pi), ctx.restore(), ctx.fill()
    for a in s.get("arms", []):
        claw(ctx, *P(a["pts"][-1]), a["ang"], lw * 0.85, a["L"] * w, rim, dark)


def flesh(m, edge=62, tint=(0.62, 0.80, 1.0), vol=0.030):
    """soft volume for the black things: wet-black skin, its edges catch the lamp light"""
    h, w = m.shape
    ds = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    n_ = np.clip(ds / (vol * w), 0, 1)
    lum = (9 + edge * (1 - n_) ** 2.4)[..., None] * np.array(tint, np.float32)
    return lum + (cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, (h, w)).astype(np.float32), (0, 0), 2.0) * 9 * (1 - n_) ** 1.5)[..., None]


def grip(ctx, w, h, fingers, wd):
    """fingers curled round a door edge: each = (x0, y0, x1, y1) from the edge to the tip, normalized"""
    ctx.set_source_rgb(0, 0, 0)
    for x0, y0, x1, y1 in fingers:
        dx, dy = (x1 - x0) * w, (y1 - y0) * h
        L = math.hypot(dx, dy)
        nx, ny = (dy / L, -dx / L) if dx < -abs(dy) else (-dy / L, dx / L)
        if dx < -abs(dy):
            nx, ny = 0.0, -1.0
        cx, cy = x0 * w + dx * 0.5 + nx * L * 0.20, y0 * h + dy * 0.5 + ny * L * 0.20
        for i in range(60):  # tapering, bent finger, a little thicker at the two joints, pointed nail
            u = i / 59
            X = (1 - u) ** 2 * x0 * w + 2 * u * (1 - u) * cx + u * u * x1 * w
            Y = (1 - u) ** 2 * y0 * h + 2 * u * (1 - u) * cy + u * u * y1 * h
            r = wd * w * 0.5 * (1.05 - 0.55 * u ** 1.6 + 0.16 * math.exp(-((u - 0.34) / 0.07) ** 2) + 0.12 * math.exp(-((u - 0.68) / 0.06) ** 2)) * (1 - max(0, (u - 0.88) / 0.12) * 0.75)
            ctx.arc(X, Y, r, 0, 2 * math.pi), ctx.fill()


def paint_thing(key, sp, plates, out):
    im = cv2.resize(cv2.imread(f"{plates}/{sp['plate']}.png"), UP, interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    h, w = im.shape[:2]
    X, Y = np.meshgrid(np.arange(w) / w, np.arange(h) / h)
    clip = np.ones((h, w), np.float32)
    if sp.get("door"):  # the open doorway: black, a little less black near the floor
        x0, y0, x1, y1 = sp["door"]
        bx = cv2.GaussianBlur(((X > x0) & (X < x1) & (Y > y0) & (Y < y1)).astype(np.float32), (0, 0), 1.2)[..., None]
        deep = np.array([16, 13, 12], np.float32) * (0.5 + 1.1 * np.clip((Y - y0) / (y1 - y0), 0, 1) ** 3)[..., None]
        im = im * (1 - bx) + deep * bx
        clip = bx[..., 0]
    if sp.get("frontmask"):
        clip = clip * (1 - cv2.resize(cv2.imread(f"{plates}/{sp['frontmask']}.png", 0), UP, interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255)
    for s in sp["things"]:
        a = np.zeros((h, w, 4), np.uint8)
        sf = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
        thing(cairo.Context(sf), w, h, s)
        sf.flush()
        m = a[..., 3].astype(np.float32) / 255
        c = clip if not s.get("over") else np.maximum(clip, ((X > s["over"][0]) & (X < s["over"][2]) & (Y > s["over"][1]) & (Y < s["over"][3])).astype(np.float32))
        m = m * c
        lum = flesh(m, s.get("edge", 62), s.get("tint", [0.62, 0.80, 1.0]))
        if s.get("fade"):  # its lower body melts into the dark
            y0, y1 = s["fade"]
            m = m * (1 - np.clip((Y - y0) / (y1 - y0), 0, 1) * (X < s.get("fadex", 1.0)))
        m = cv2.GaussianBlur(m, (0, 0), 0.9)[..., None]
        sh = cv2.GaussianBlur(np.roll(m[..., 0], 8, 0), (0, 0), 8)[..., None] * 0.4
        im = im * (1 - sh * (1 - m)) * (1 - m) + np.clip(lum, 0, 255) * m
    if sp.get("grips"):  # its fingers on somebody in front of it
        a = np.zeros((h, w, 4), np.uint8)
        sf = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
        for g in sp["grips"]:
            grip(cairo.Context(sf), w, h, g, sp.get("gripw", 0.02))
        sf.flush()
        m = cv2.GaussianBlur(a[..., 3].astype(np.float32) / 255, (0, 0), 0.8)[..., None]
        sh = cv2.GaussianBlur(np.roll(m[..., 0], 5, 0), (0, 0), 4)[..., None] * 0.5
        im = im * (1 - sh * (1 - m)) * (1 - m) + np.clip(flesh(m[..., 0], 46, (0.6, 0.78, 1.0), 0.010), 0, 255) * m
    cv2.imwrite(f"{out}/{key}.png", im.clip(0, 255).astype(np.uint8))
    print("painted", key)


def volume(m, w, lit=(-0.45, -0.62), amt=1.0, flat=0.35):
    """round, solid-looking parts: a height field from the distance to the edge, lit from the upper left (arms become tubes, the body a barrel)"""
    b = (m > 0.5).astype(np.uint8)
    ds = cv2.distanceTransform(b, cv2.DIST_L2, 5)
    k = int(0.045 * w) | 1
    half = cv2.GaussianBlur(cv2.dilate(ds, np.ones((k, k), np.uint8)), (0, 0), 0.010 * w) + 1e-3
    n = np.clip(ds / half, 0, 1)
    z = cv2.GaussianBlur(np.sqrt(np.clip(1 - (1 - n) ** 2, 0, 1)) * half, (0, 0), 1.6)
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3, scale=1 / 8), cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3, scale=1 / 8)
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    lz = math.sqrt(max(0.05, 1 - lit[0] ** 2 - lit[1] ** 2))
    dif = np.clip((-gx * lit[0] * -1 - gy * lit[1] * -1) * -1 * nz + nz * lz, 0, 1)
    dif = dif / max(1e-3, float(np.median(dif[b > 0])) if b.any() else 1)
    sh = np.clip(flat + (1 - flat) * dif, 0.30, 1.32)
    spec = np.clip(dif - 1.25, 0, 1) * 70
    return (1 + (sh - 1) * amt)[..., None], (spec * amt)[..., None]


def paint(key, sp, plates, depthd, out):
    if sp.get("things"):
        return paint_thing(key, sp, plates, out)
    src = sp.get("plate", key)
    im = cv2.imread(f"{plates}/{src}.png")
    if sp.get("crop"):  # x0, y0, x1, y1 of the plate, blown up (closer framing)
        h0, w0 = im.shape[:2]
        x0, y0, x1, y1 = sp["crop"]
        im = cv2.resize(im[int(y0 * h0):int(y1 * h0), int(x0 * w0):int(x1 * w0)], (w0, h0), interpolation=cv2.INTER_LANCZOS4)
    im = cv2.resize(im, UP, interpolation=cv2.INTER_LANCZOS4)
    if sp.get("gamma"):
        im = (255 * (im.astype(np.float32) / 255) ** sp["gamma"]).clip(0, 255).astype(np.uint8)
    cv2.imwrite(f"{out}/{key}_bg.png", im)
    h, w = im.shape[:2]
    res = im.astype(np.float32)
    front = np.zeros((h, w), np.float32)  # what stays in front of the doll (the kid, a railing): nearer than `near`, inside boxes
    if "near" in sp:
        d = cv2.imread(f"{depthd}/{src}.png", 0).astype(np.float32) / 255
        x0, y0, x1, y1 = sp.get("kidbox", [0, 0, 1, 1])
        bx = np.zeros_like(d)
        bx[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 1
        front = cv2.GaussianBlur(np.clip((d - sp["near"]) / 0.04 + 0.5, 0, 1) * bx, (0, 0), 0.8)
    if sp.get("frontmask"):
        front = cv2.resize(cv2.imread(f"{plates}/{sp['frontmask']}.png", 0), UP, interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
    g, dr = np.array(sp.get("grade", [1, 1, 1]), np.float32), sp.get("drain", 0)
    tot = np.zeros((h, w), np.float32)
    for s in sp["dolls"]:
        parts = doll(h, w, s)
        al = np.zeros((h, w), np.float32)
        for _, a in parts:
            al = np.maximum(al, a[..., 3].astype(np.float32) / 255)
        sx, sy, sb, sa = s.get("shadow", [0.02, 0.012, 0.02, 0.45])  # soft shadow on the wall / floor behind it
        sh = cv2.GaussianBlur(np.roll(al, (int(sy * h), int(sx * w)), (0, 1)), (0, 0), sb * w) * sa * (1 - front)
        res *= (1 - sh[..., None])
        for nm, a in parts:
            m = a[..., 3].astype(np.float32) / 255
            col = a[..., :3].astype(np.float32) / np.maximum(m, 1e-3)[..., None]
            if dr:
                col = col * (1 - dr) + col.mean(2, keepdims=True) * dr
            vs, vp = volume(m, w, tuple(sp.get("lit", (-0.45, -0.62))), 0.45 if nm == "head" else 0.0 if nm.startswith("tape") else 1.0)
            col = np.clip((col * vs + vp) * g, 0, 255)
            m = m * (1 - (front if nm not in s.get("infront", []) else 0))
            res = res * (1 - m[..., None]) + col * m[..., None]
            tot = np.maximum(tot, m)
            cv2.imwrite(f"{out}/{key}_{nm}.png", np.dstack([col, m * 255]).clip(0, 255).astype(np.uint8))  # painted colour + alpha
    nz = cv2.resize(np.random.default_rng(3).normal(0, 1, (h // 3, w // 3)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    res = res + (nz * 3 * tot)[..., None]
    cv2.imwrite(f"{out}/{key}.png", np.clip(res, 0, 255).astype(np.uint8))
    cv2.imwrite(f"{out}/{key}_doll.png", (tot * 255).astype(np.uint8))
    cv2.imwrite(f"{out}/{key}_front.png", (front * 255).astype(np.uint8))
    print("painted", key)


if __name__ == "__main__":
    plates, depthd, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    spec = json.load(open(os.path.join(HERE, "scenes.json")))
    only = sys.argv[4].split(",") if len(sys.argv) > 4 else None
    for k, sp in spec.items():
        if (not only or k in only) and os.path.exists(f"{plates}/{sp.get('plate', k)}.png"):
            paint(k, sp, plates, depthd, out)
