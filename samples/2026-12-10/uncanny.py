"""Sample: P7 UNCANNY TIERS - 'Chowkidar becoming uncanny' (original character, no narrator, 0 credits)."""
import math

import cairocffi as cairo
import cv2
import numpy as np

from common import FPS, H, SR, W, Video, bandpass, mux, new_ctx, text_outline, to_bgr, write_wav

PHASES = [
    "Mummy calls you from the kitchen",
    "but the kitchen light is off",
    "you can hear her bangles",
    "but Mummy went to Nani's this morning",
    "the voice says your full name",
    "it says it made your favourite",
    "Mummy is sitting right next to you",
    "she whispers: \"Beta... who's in the kitchen?\"",
]
PH = 2.6
END = 1.8
N = len(PHASES)
TOTAL = N * PH + END


def lerp(a, b, t):
    return a + (b - a) * t


def lerpc(c1, c2, t):
    return tuple(lerp(x, y, t) for x, y in zip(c1, c2))


def draw_face(ctx, p, t):
    cx, cy = 360, 650
    ctx.set_source_rgb(0, 0, 0)
    ctx.paint()
    skin = lerpc((0.83, 0.60, 0.42), (0.50, 0.46, 0.44), min(1, p * 1.15))
    khaki = lerpc((0.66, 0.60, 0.38), (0.22, 0.21, 0.18), p)
    # ears
    for sx in (-1, 1):
        ctx.save()
        ctx.translate(cx + sx * 198, cy + 20)
        ctx.scale(30, 46)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgb(*[c * 0.92 for c in skin])
        ctx.fill()
    # head
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(200, 238)
    ctx.arc(0, 0, 1, 0, 2 * math.pi)
    ctx.restore()
    g = cairo.RadialGradient(cx - 60, cy - 90, 40, cx, cy, 260)
    g.add_color_stop_rgb(0, *[min(1, c * 1.12) for c in skin])
    g.add_color_stop_rgb(1, *[c * 0.78 for c in skin])
    ctx.set_source(g)
    ctx.fill()
    # cap dome + brim + badge
    ctx.save()
    ctx.translate(cx, cy - 175)
    ctx.scale(215, 120)
    ctx.arc(0, 0, 1, math.pi, 2 * math.pi)
    ctx.restore()
    ctx.close_path()
    ctx.set_source_rgb(*khaki)
    ctx.fill()
    ctx.rectangle(cx - 222, cy - 190, 444, 34)
    ctx.set_source_rgb(*[c * 0.7 for c in khaki])
    ctx.fill()
    ctx.save()
    ctx.translate(cx + 10, cy - 150)
    ctx.scale(250, 26)
    ctx.arc(0, 0, 1, 0, math.pi)
    ctx.restore()
    ctx.set_source_rgb(*[c * 0.45 for c in khaki])
    ctx.fill()
    ctx.arc(cx, cy - 238, 24, 0, 2 * math.pi)
    ctx.set_source_rgb(*lerpc((0.95, 0.78, 0.25), (0.35, 0.3, 0.15), p))
    ctx.fill()
    # eye sockets (grow with fear)
    for ex in (cx - 78, cx + 78):
        ctx.save()
        ctx.translate(ex, cy - 8)
        ctx.scale(62 + 14 * p, 46 + 26 * p)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(0.05, 0.02, 0.02, min(0.85, 0.15 + 0.9 * p))
        ctx.fill()
    # eyes: whites -> black hollows with tiny white pupils
    white = lerpc((0.98, 0.98, 0.96), (0.02, 0.02, 0.02), max(0, (p - 0.45) / 0.4))
    jitter = (math.sin(t * 37) * 3 * p) if p > 0.5 else 0
    for ex in (cx - 78, cx + 78):
        ctx.save()
        ctx.translate(ex, cy - 8)
        ctx.scale(40, 26 + 18 * p)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgb(*white)
        ctx.fill()
        if p < 0.6:
            ctx.arc(ex + 4 + jitter, cy - 6, 15 * (1 - 0.55 * p), 0, 2 * math.pi)
            ctx.set_source_rgb(0.08, 0.05, 0.04)
            ctx.fill()
            ctx.arc(ex + 9, cy - 12, 4, 0, 2 * math.pi)
            ctx.set_source_rgb(1, 1, 1)
            ctx.fill()
        else:
            ctx.arc(ex + jitter, cy - 6, 4.5, 0, 2 * math.pi)
            ctx.set_source_rgb(0.95, 0.95, 0.9)
            ctx.fill()
    # eyebrows: relaxed -> worried
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(14)
    ctx.set_source_rgb(0.08, 0.05, 0.04)
    for sx in (-1, 1):
        inner = (cx + sx * 34, cy - 72 - 34 * p)
        outer = (cx + sx * 128, cy - 70 + 18 * p)
        ctx.move_to(*inner)
        ctx.curve_to(inner[0] + sx * 30, inner[1] - 20 + 10 * p, outer[0] - sx * 30, outer[1] - 20, *outer)
        ctx.stroke()
    # nose
    ctx.set_line_width(8)
    ctx.set_source_rgb(*[c * 0.6 for c in skin])
    ctx.move_to(cx - 6, cy + 10)
    ctx.curve_to(cx - 26, cy + 60, cx - 10, cy + 80, cx + 18, cy + 74)
    ctx.stroke()
    # mouth
    k = 1 - 2.3 * p
    my = cy + 150
    if p < 0.55:
        ctx.set_line_width(10)
        ctx.set_source_rgb(0.35, 0.08, 0.08)
        ctx.move_to(cx - 62, my)
        ctx.curve_to(cx - 25, my + 48 * k, cx + 25, my + 48 * k, cx + 62, my)
        ctx.stroke()
    else:
        o = (p - 0.55) / 0.45
        ctx.save()
        ctx.translate(cx, my + 12)
        ctx.scale(30 + 6 * o, 14 + 60 * o)
        ctx.arc(0, 0, 1, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgb(0.03, 0.0, 0.0)
        ctx.fill()
    # moustache
    ctx.set_source_rgb(0.07, 0.04, 0.03)
    for sx in (-1, 1):
        ctx.move_to(cx, cy + 92)
        ctx.curve_to(cx + sx * 40, cy + 70, cx + sx * 95, cy + 82, cx + sx * 112, cy + 112 + 20 * p)
        ctx.curve_to(cx + sx * 80, cy + 104, cx + sx * 40, cy + 112, cx, cy + 112)
        ctx.close_path()
        ctx.fill()
    # shadow from below
    g2 = cairo.LinearGradient(0, cy - 240, 0, cy + 260)
    g2.add_color_stop_rgba(0, 0, 0, 0, 0)
    g2.add_color_stop_rgba(1, 0, 0, 0, 0.5 * p)
    ctx.rectangle(0, 0, W, H)
    ctx.set_source(g2)
    ctx.fill()


# precomputed grids for post-processing
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = (1 - 0.9 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.5) / (H * 0.55)) ** 2)).clip(0, 1)
vig3 = cv2.merge([vig, vig, vig])


def post(img, p, t, z):
    # slow push-in
    M = cv2.getRotationMatrix2D((W / 2, 650), 0, z)
    img = cv2.warpAffine(img, M, (W, H), borderValue=(0, 0, 0))
    A = 16 * p ** 2
    if A > 0.3:
        mx = xx + A * np.sin(yy / 41 + t * 2.1).astype(np.float32)
        my = yy + 0.6 * A * np.sin(xx / 57 + t * 1.4).astype(np.float32)
        img = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderValue=(0, 0, 0))
    gray = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    img = cv2.addWeighted(img, 1 - 0.85 * p, gray, 0.85 * p, 0)
    img = cv2.convertScaleAbs(img, alpha=1 + 0.35 * p, beta=-28 * p)
    if p > 0.6:  # red bleed on late tiers
        b, g, r = cv2.split(img)
        r = cv2.add(r, np.full_like(r, int(18 * p)))
        img = cv2.merge([b, g, r])
    noise = np.random.normal(0, 5 + 18 * p, (H // 2, W // 2)).astype(np.float32)
    noise = cv2.resize(noise, (W, H), interpolation=cv2.INTER_NEAREST)
    img = cv2.add(img.astype(np.float32), cv2.merge([noise, noise, noise]))
    img = cv2.multiply(img, vig3 * p + (1 - p) * 0.15 + (1 - 0.15) * (1 - p))
    return np.clip(img, 0, 255).astype(np.uint8)


def overlay_text(img, fn):
    bgra = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    ctx = cairo.Context(surf)
    fn(ctx)
    surf.flush()
    return cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR)


def main():
    vid = Video("/home/claude/samples/uncanny_v.mp4")
    nf = int(TOTAL * FPS)
    for f in range(nf):
        t = f / FPS
        i = min(N - 1, int(t // PH))
        lt = t - i * PH
        if t >= N * PH:  # end card
            surf, ctx = new_ctx()
            ctx.set_source_rgb(0, 0, 0)
            ctx.paint()
            text_outline(ctx, "Which phase got you?", W / 2, 560, 54)
            text_outline(ctx, "DON'T LET IT SEE", W / 2, 700, 34, fill=(0.85, 0.1, 0.1))
            vid.add(to_bgr(surf))
            continue
        p = i / (N - 1)
        surf, ctx = new_ctx()
        draw_face(ctx, p, t)
        img = to_bgr(surf)
        img = post(img, p, t, 1.0 + 0.05 * (lt / PH) + 0.02 * i)
        pop = min(1.0, lt / 0.18)

        def cap(c, i=i, pop=pop, p=p, t=t):
            jx = (math.sin(t * 53) * 3 * p) if p > 0.6 else 0
            text_outline(c, "Chowkidar becoming uncanny", W / 2 + jx, 120, 42)
            text_outline(c, f"Phase {i + 1}", W / 2, 205, 38, fill=(0.75, 0.75, 0.75))
            text_outline(c, PHASES[i], W / 2, 1060, 50, scale=0.85 + 0.15 * pop, maxw=640)

        img = overlay_text(img, cap)
        vid.add(img)
    vid.close()

    # audio: piano tier hits over a sinking drone
    n = int(TOTAL * SR)
    out = np.zeros(n)
    tt = np.arange(int(PH * SR)) / SR
    for i in range(N):
        p = i / (N - 1)
        root = 220 * 2 ** (-i / 12)
        iv = [0, 3, 7] if i < 3 else ([0, 3, 6] if i < 6 else [0, 1, 6, -12])
        s = np.zeros_like(tt)
        for semi in iv:
            f0 = root * 2 ** (semi / 12) * (1 + 0.006 * p * np.sin(2 * np.pi * 0.8 * tt))
            for h in range(1, 7):
                s += (1 / h ** 1.3) * np.sin(2 * np.pi * f0 * h * 1.0007 ** h * tt) * np.exp(-tt * (1.4 + 0.5 * h))
        s *= np.minimum(1, tt / 0.005) * (0.22 / len(iv) * 3)
        a = int(i * PH * SR)
        out[a:a + len(s)] += s[: max(0, min(len(s), n - a))]
    td = np.arange(int(N * PH * SR)) / SR
    pp = td / (N * PH)
    drone = (0.04 + 0.2 * pp) * np.sin(2 * np.pi * 55 * 2 ** (-pp / 2) * td)
    rumble = bandpass(np.random.randn(len(td)), 30, 160) * (0.02 + 0.25 * pp ** 2)
    out[: len(td)] += drone + rumble
    out /= np.max(np.abs(out)) * 1.15
    write_wav("/home/claude/samples/uncanny_a.wav", out)
    mux("/home/claude/samples/uncanny_v.mp4", "/home/claude/samples/uncanny_a.wav", "/home/claude/samples/sample_uncanny.mp4")
    print("done")


if __name__ == "__main__":
    main()
