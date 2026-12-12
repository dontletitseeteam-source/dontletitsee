"""Paint OUR snowman onto a generated picture, then blend it with img2img (localgen.py --hires, strength ~0.4).
The model's own snowmen come out as a famous film character or with a top hat + blue eyes; this design is ours and stays the
same in every shot: three snowballs, two coal eyes, a carrot nose, a too-wide smile of coal stones, long bare stick arms.

  python3 paint_snowman.py <in.png> <out.png> body <cx> <base_y> <height> [arms_up] [n_balls] [sun_x]   (normalized, full snowman)
  python3 paint_snowman.py <in.png> <out.png> head <cx> <cy> <r> [tilt]               (head only, e.g. in a window) [hat 0/1]
"""
import math
import sys

import cairocffi as cairo
import cv2
import numpy as np


def ball(ctx, x, y, r, sun=(-0.45, -0.55), ambient=(0.80, 0.86, 0.95)):
    g = cairo.RadialGradient(x + sun[0] * r * 0.5, y + sun[1] * r * 0.5, r * 0.05, x - sun[0] * r * 0.15, y - sun[1] * r * 0.15, r * 1.08)
    g.add_color_stop_rgb(0.0, 1.0, 1.0, 1.0)
    g.add_color_stop_rgb(0.35, 0.97, 0.98, 1.0)
    g.add_color_stop_rgb(0.75, *[0.5 * (c + 0.93) for c in ambient])
    g.add_color_stop_rgb(1.0, *[c * 0.72 for c in ambient])
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source(g)
    ctx.fill()
    ctx.save()  # contact shadow under the ball above: a soft dark crescent near the top
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.clip()
    g2 = cairo.RadialGradient(x, y - r * 1.05, r * 0.2, x, y - r * 1.05, r * 0.75)
    g2.add_color_stop_rgba(0.0, *[c * 0.6 for c in ambient], 0.55)
    g2.add_color_stop_rgba(1.0, *[c * 0.6 for c in ambient], 0.0)
    ctx.set_source(g2)
    ctx.paint()
    ctx.restore()


def coal(ctx, x, y, r, sq=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, sq)
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgb(0.05, 0.05, 0.06)
    ctx.fill()
    ctx.arc(x - r * 0.3, y - r * 0.35, r * 0.25, 0, 2 * math.pi)  # a tiny highlight
    ctx.set_source_rgba(1, 1, 1, 0.35)
    ctx.fill()


def face(ctx, x, y, r, tilt=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(tilt)
    coal(ctx, -0.36 * r, -0.18 * r, 0.11 * r, 1.15)  # eyes: small, too far apart, no brows
    coal(ctx, 0.36 * r, -0.18 * r, 0.11 * r, 1.15)
    ctx.move_to(-0.06 * r, 0.02 * r)  # carrot, pointing a little down
    ctx.line_to(0.07 * r, 0.0 * r)
    ctx.line_to(0.02 * r, 0.42 * r)
    ctx.close_path()
    ctx.set_source_rgb(0.95, 0.45, 0.08)
    ctx.fill()
    n = 13  # the smile: too wide, almost ear to ear
    for i in range(n):
        a = math.pi * (0.10 + 0.80 * i / (n - 1))
        coal(ctx, -0.72 * r * math.cos(a), 0.18 * r + 0.42 * r * math.sin(a), 0.06 * r)
    ctx.restore()


RED = (0.86, 0.17, 0.11)


def knit(ctx, x0, y0, x1, y1):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    g.add_color_stop_rgb(0, *[min(1, c * 1.15) for c in RED])
    g.add_color_stop_rgb(1, *[c * 0.6 for c in RED])
    ctx.set_source(g)


def beanie(ctx, x, y, r):
    """the red knit hat he gave it (same as the ladder shot)"""
    ctx.save()
    ctx.translate(x, y - 0.55 * r)
    ctx.scale(1, 0.85)
    ctx.arc(0, 0, 0.93 * r, math.pi, 2 * math.pi)
    ctx.close_path()
    ctx.restore()
    knit(ctx, x - r, y - 1.4 * r, x + r, y - 0.4 * r)
    ctx.fill()
    ctx.rectangle(x - 0.98 * r, y - 0.62 * r, 1.96 * r, 0.3 * r)  # folded brim
    knit(ctx, x - r, y - 0.62 * r, x + r, y - 0.3 * r)
    ctx.fill()
    ctx.arc(x, y - 1.42 * r, 0.22 * r, 0, 2 * math.pi)  # pompom
    knit(ctx, x - 0.2 * r, y - 1.6 * r, x + 0.2 * r, y - 1.25 * r)
    ctx.fill()


def scarf(ctx, x, y, r):
    """red scarf at the neck (y = where the head meets the ball below), tail hanging on the left"""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, 0.32)
    ctx.arc(0, 0, 0.92 * r, 0, 2 * math.pi)
    ctx.restore()
    knit(ctx, x - r, y - 0.3 * r, x + r, y + 0.3 * r)
    ctx.fill()
    ctx.save()
    ctx.translate(x - 0.45 * r, y + 0.1 * r)
    ctx.rotate(0.12)
    ctx.rectangle(-0.17 * r, 0, 0.34 * r, 1.25 * r)
    ctx.restore()
    knit(ctx, x - 0.6 * r, y, x - 0.3 * r, y + 1.3 * r)
    ctx.fill()


def stick(ctx, x0, y0, x1, y1, w):
    ctx.set_source_rgb(0.30, 0.20, 0.12)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(w)
    mx, my = (x0 + x1) / 2 + (y1 - y0) * 0.05, (y0 + y1) / 2 - (x1 - x0) * 0.05
    ctx.move_to(x0, y0)
    ctx.curve_to(mx, my, mx, my, x1, y1)
    ctx.stroke()
    for f_ in (0.55, 0.8):  # twigs
        bx, by = x0 + (x1 - x0) * f_, y0 + (y1 - y0) * f_
        ang = math.atan2(y1 - y0, x1 - x0)
        for s in (-1, 1):
            ctx.set_line_width(w * 0.55)
            ctx.move_to(bx, by)
            L = math.hypot(x1 - x0, y1 - y0) * 0.16
            ctx.line_to(bx + L * math.cos(ang + s * 0.6), by + L * math.sin(ang + s * 0.6))
            ctx.stroke()


def body(ctx, cx, base, height, arms_up=0.0, n=3, sunx=-0.45):
    """n=3: the snowman he built. n=5: the same snowman the next morning, grown (too many balls, too tall)."""
    sun = (sunx, -0.55)
    if n == 3:
        fac = [1.0, 0.74, 0.56]
        lap = [0.78, 0.80]
    else:
        fac = [1.0 - 0.1 * i for i in range(n)]
        lap = [0.84] * (n - 1)
    # total height = r0 * (fac0 + sum(fac_i*lap + fac_{i+1}) ... ) solved numerically
    tot = fac[0] + sum(fac[i] + fac[i + 1] * lap[i] for i in range(n - 1)) + fac[-1]
    r0 = height / tot
    rs = [f * r0 for f in fac]
    ys = [base - rs[0]]
    for i in range(1, n):
        ys.append(ys[-1] - rs[i - 1] - rs[i] * lap[i - 1])
    ctx.save()  # contact shadow on the snow
    ctx.translate(cx - sunx * r0 * 0.5, base - r0 * 0.04)
    ctx.scale(1, 0.18)
    ctx.arc(0, 0, r0 * 1.25, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(0.45, 0.55, 0.75, 0.45)
    ctx.fill()
    am = n - 2  # arms from the ball under the head: long, bare, hanging a little forward
    ra, ya = rs[am], ys[am]
    stick(ctx, cx - ra * 0.7, ya - ra * 0.2, cx - ra * 2.8, ya + ra * (1.0 - 2.0 * arms_up), r0 * 0.07)
    stick(ctx, cx + ra * 0.7, ya - ra * 0.2, cx + ra * 2.8, ya + ra * (1.0 - 2.0 * arms_up), r0 * 0.07)
    for i in range(n - 1):
        ball(ctx, cx, ys[i], rs[i], sun=sun)
        if i == am:
            for k in range(3):
                coal(ctx, cx, ys[i] - rs[i] * 0.45 + k * rs[i] * 0.42, rs[i] * 0.08)
    ball(ctx, cx, ys[-1], rs[-1], sun=sun)
    face(ctx, cx, ys[-1], rs[-1])
    scarf(ctx, cx, ys[-1] + rs[-1] * 0.93, rs[-1] * 1.05)
    beanie(ctx, cx, ys[-1], rs[-1])
    return cx, ys[-1], rs[-1]


def texture(img, mask, seed=3):
    """snow grain inside the painted area so img2img has something to work with"""
    r = np.random.default_rng(seed)
    h, w = mask.shape
    nz = cv2.resize(r.normal(0, 1, (h // 4, w // 4)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    return np.clip(img + (nz * 7)[..., None] * mask[..., None], 0, 255)


def main():
    src, dst, mode = sys.argv[1], sys.argv[2], sys.argv[3]
    a = [float(x) for x in sys.argv[4:]]
    im = cv2.imread(src)
    h, w = im.shape[:2]
    bgra = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
    ctx = cairo.Context(surf)
    if mode == "body":
        hx, hy, hr = body(ctx, a[0] * w, a[1] * h, a[2] * h, a[3] if len(a) > 3 else 0.0, int(a[4]) if len(a) > 4 else 3,
                          a[5] if len(a) > 5 else -0.45)
        print("head", round(hx / w, 3), round(hy / h, 3), "r", round(hr / w, 3))
    else:
        r = a[2] * w
        ball(ctx, a[0] * w, a[1] * h, r, sun=(-0.2, -0.6), ambient=(0.62, 0.70, 0.85))
        face(ctx, a[0] * w, a[1] * h, r, a[3] if len(a) > 3 else 0.0)
        if len(a) > 4 and a[4] > 0:
            beanie(ctx, a[0] * w, a[1] * h, r)
    surf.flush()
    out = cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR).astype(np.float32)
    mask = (np.abs(out - im.astype(np.float32)).sum(2) > 6).astype(np.float32)
    cv2.imwrite(dst, texture(out, cv2.GaussianBlur(mask, (0, 0), 2)).astype(np.uint8))


if __name__ == "__main__":
    main()
