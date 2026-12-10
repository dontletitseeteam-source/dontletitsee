"""Sample: P1 x P5 'In This Town #1' (GTA 6 + huss huss huss), blocky toy-town look, own beat, 0 credits."""
import math
import random

import cairocffi as cairo
import numpy as np

from common import FPS, H, SR, W, Video, bandpass, mux, new_ctx, text_outline, to_bgr, write_wav

random.seed(7)
TOTAL = 18.8
STOP_T = 10.2
REVEAL = 15.4
END_T = 17.4
GROUND = 1010  # feet line

STORY = [(0.2, 1.3, "In this town,"), (1.3, 2.7, "everybody got GTA 6."), (2.7, 4.0, "Nobody's gone outside"),
         (4.0, 5.2, "in three weeks."), (5.2, 6.5, "Except me."), (9.3, 10.5, "Last house. Round done."),
         (12.5, 13.5, "I stopped running."), (13.6, 15.3, "It didn't."), (15.4, 17.4, "So who's running behind me?")]
HUSS_ME = [6.6, 7.2, 7.8]
HUSS_IT = [10.6, 11.4, 12.2, 13.6, 14.8]
FOLLOW = [(10.6, 40, 0.55), (11.4, 75, 0.72), (12.2, 105, 0.9), (13.6, 135, 1.08), (14.8, 160, 1.25), (REVEAL, 190, 1.45)]

HOUSE_COLS = [(0.55, 0.85, 0.75), (0.95, 0.62, 0.70), (0.98, 0.85, 0.45), (0.55, 0.72, 0.95), (0.85, 0.65, 0.95),
              (0.95, 0.70, 0.45)]
HOUSES = []
x = -200
for k in range(16):
    w = random.choice([210, 230, 250])
    h = random.choice([300, 340, 380, 420])
    HOUSES.append((x, w, h, HOUSE_COLS[k % len(HOUSE_COLS)], [random.random() * 10 for _ in range(6)]))
    x += w + 40
STARS = [(random.random() * W, random.random() * 420, random.random()) for _ in range(60)]


def wx(t):
    """walker world x"""
    speed = 270
    if t < 9.0:
        return 300 + speed * t
    if t < STOP_T:
        u = (t - 9.0) / (STOP_T - 9.0)
        return 300 + speed * 9.0 + speed * (STOP_T - 9.0) * (u - u * u / 2)
    return wx(STOP_T - 1e-6)


def shade(c, k):
    return tuple(min(1, max(0, v * k)) for v in c)


def box(ctx, x, y, w, h, col, depth=26):
    """front face at (x,y,w,h) + top + right side, toy-block shading"""
    ctx.rectangle(x, y, w, h)
    ctx.set_source_rgb(*col)
    ctx.fill()
    ctx.move_to(x, y)
    ctx.line_to(x + depth, y - depth * 0.7)
    ctx.line_to(x + w + depth, y - depth * 0.7)
    ctx.line_to(x + w, y)
    ctx.close_path()
    ctx.set_source_rgb(*shade(col, 1.18))
    ctx.fill()
    ctx.move_to(x + w, y)
    ctx.line_to(x + w + depth, y - depth * 0.7)
    ctx.line_to(x + w + depth, y + h - depth * 0.7)
    ctx.line_to(x + w, y + h)
    ctx.close_path()
    ctx.set_source_rgb(*shade(col, 0.72))
    ctx.fill()


def draw_world(ctx, t, camx, zoom, zc):
    # sky (bright dusk, toy colours)
    g = cairo.LinearGradient(0, 0, 0, 900)
    g.add_color_stop_rgb(0, 0.20, 0.27, 0.58)
    g.add_color_stop_rgb(1, 0.62, 0.45, 0.66)
    ctx.set_source(g)
    ctx.paint()
    for sx, sy, b in STARS:
        ctx.arc(sx, sy, 1.5 + b, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 0.9, 0.5 + 0.4 * math.sin(t * 3 + b * 9))
        ctx.fill()
    ctx.arc(570, 180, 52, 0, 2 * math.pi)
    ctx.set_source_rgb(1, 0.96, 0.85)
    ctx.fill()
    ctx.save()
    ctx.translate(zc[0], zc[1])
    ctx.scale(zoom, zoom)
    ctx.translate(-zc[0], -zc[1])
    ctx.translate(-camx, 0)
    # ground
    ctx.rectangle(camx - 400, 900, W + 800, 90)
    ctx.set_source_rgb(0.80, 0.78, 0.82)
    ctx.fill()
    ctx.rectangle(camx - 400, 990, W + 800, 400)
    ctx.set_source_rgb(0.33, 0.33, 0.40)
    ctx.fill()
    for lx in range(int(camx // 120) * 120 - 240, int(camx) + W + 240, 120):
        ctx.rectangle(lx, 1150, 60, 12)
        ctx.set_source_rgb(0.95, 0.9, 0.6)
        ctx.fill()
    # houses
    for hx, hw, hh, col, ph in HOUSES:
        if hx + hw + 60 < camx - 300 or hx > camx + W + 300:
            continue
        box(ctx, hx, 900 - hh, hw, hh, col, depth=34)
        # roof slab
        box(ctx, hx - 10, 900 - hh - 26, hw + 20, 26, shade(col, 0.6), depth=34)
        # door
        ctx.rectangle(hx + hw / 2 - 26, 900 - 92, 52, 92)
        ctx.set_source_rgb(*shade(col, 0.45))
        ctx.fill()
        # windows: game-screen flicker
        k = 0
        for fy in (900 - hh + 50, 900 - hh + 160):
            if fy > 900 - 120:
                continue
            for fx in (hx + 28, hx + hw - 28 - 60):
                f = ph[k % 6]
                k += 1
                fl = 0.5 + 0.5 * math.sin(t * (9 + f) + f * 3) * math.sin(t * 2.3 + f)
                c = [(0.3, 0.95, 1.0), (1.0, 0.35, 0.85), (0.45, 0.55, 1.0)][int(t * 3 + f) % 3]
                ctx.rectangle(fx, fy, 60, 70)
                ctx.set_source_rgb(*[0.25 + 0.75 * v * (0.55 + 0.45 * fl) for v in c])
                ctx.fill()
                ctx.rectangle(fx, fy + 33, 60, 5)
                ctx.rectangle(fx + 28, fy, 5, 70)
                ctx.set_source_rgb(*shade(col, 0.5))
                ctx.fill()
    # street lamps
    for lx in range(int(camx // 420) * 420 - 420, int(camx) + W + 420, 420):
        gg = cairo.RadialGradient(lx + 30, 640, 10, lx + 30, 900, 330)
        gg.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.45)
        gg.add_color_stop_rgba(1, 1, 0.85, 0.5, 0)
        ctx.rectangle(lx - 330, 600, 720, 800)
        ctx.set_source(gg)
        ctx.fill()
        box(ctx, lx, 640, 12, 350, (0.25, 0.25, 0.3), depth=8)
        box(ctx, lx - 6, 620, 56, 22, (0.25, 0.25, 0.3), depth=10)
        ctx.rectangle(lx + 4, 642, 40, 10)
        ctx.set_source_rgb(1, 0.95, 0.7)
        ctx.fill()
    ctx.restore()


def draw_blocky(ctx, x, feet, s, t, jog, col_body, col_head, eyes=(0.05, 0.05, 0.05), cap=True, eye_scale=1.0,
                lathi=True, dark=False):
    ctx.save()
    ctx.translate(x, feet)
    ctx.scale(s, s)
    ph = t * 2 * math.pi * 1.7
    bob = -abs(math.sin(ph)) * 10 * jog
    sw = math.sin(ph) * 0.6 * jog
    # legs
    for side, a in ((-1, sw), (1, -sw)):
        ctx.save()
        ctx.translate(side * 24, -120 + bob)
        ctx.rotate(a)
        box(ctx, -20, 0, 40, 118, (0.10, 0.12, 0.28) if not dark else (0.06, 0.05, 0.08), depth=12)
        ctx.restore()
    # torso
    box(ctx, -56, -250 + bob, 112, 135, col_body, depth=18)
    if not dark:
        ctx.rectangle(-56, -140 + bob, 112, 14)
        ctx.set_source_rgb(0.25, 0.15, 0.08)
        ctx.fill()
    # arms
    for side, a in ((-1, -sw), (1, sw)):
        ctx.save()
        ctx.translate(side * 72, -244 + bob)
        ctx.rotate(a * 0.9)
        box(ctx, -15, 0, 30, 110, col_body if not dark else (0.08, 0.07, 0.1), depth=10)
        if side == 1 and lathi:
            ctx.rectangle(-5, 60, 10, 150)
            ctx.set_source_rgb(0.45, 0.28, 0.12)
            ctx.fill()
        ctx.restore()
    # head
    hb = -360 + bob
    box(ctx, -52, hb, 104, 104, col_head, depth=22)
    if cap:
        box(ctx, -58, hb - 26, 116, 30, (0.62, 0.56, 0.34), depth=22)
        ctx.rectangle(-66, hb + 2, 84, 10)
        ctx.set_source_rgb(0.35, 0.3, 0.18)
        ctx.fill()
    es = 14 * eye_scale
    for ex in (-26, 14):
        ctx.rectangle(ex, hb + 36, es, es)
        ctx.set_source_rgb(*eyes)
        ctx.fill()
    if not dark:
        ctx.rectangle(-30, hb + 68, 60, 12)
        ctx.set_source_rgb(0.08, 0.05, 0.04)
        ctx.fill()
    ctx.restore()


def huss_text(ctx, txt, x, y, age, size, fill=(1, 1, 1), shake=0.0):
    if age < 0 or age > 0.55:
        return
    sc = 0.4 + 0.75 * min(1, age / 0.08) - 0.15 * min(1, max(0, age - 0.08) / 0.2)
    a = 1 if age < 0.4 else max(0, 1 - (age - 0.4) / 0.15)
    text_outline(ctx, txt, x + random.uniform(-shake, shake), y, size, fill=fill, scale=sc, alpha=a)


def frame(t):
    surf, ctx = new_ctx()
    if t >= END_T:
        ctx.set_source_rgb(0, 0, 0)
        ctx.paint()
        text_outline(ctx, "IN THIS TOWN #1", W / 2, 560, 66)
        text_outline(ctx, "Follow for #2", W / 2, 660, 40, fill=(0.8, 0.8, 0.8))
        text_outline(ctx, "DON'T LET IT SEE", W / 2, 760, 30, fill=(0.9, 0.15, 0.15))
        return to_bgr(surf)
    x_w = wx(t)
    camx = x_w - 330 if t < STOP_T else wx(STOP_T) - 330 - 60 * min(1, (t - STOP_T) / 2)
    zoom = 1.0 if t < STOP_T else 1.0 + 0.12 * min(1, (t - STOP_T) / 5)
    if t >= REVEAL:
        zoom = 1.25
    shk = (random.uniform(-10, 10) if REVEAL <= t < REVEAL + 0.4 else 0)
    zc = (360, 900)
    draw_world(ctx, t, camx + shk, zoom, zc)
    ctx.save()
    ctx.translate(zc[0], zc[1])
    ctx.scale(zoom, zoom)
    ctx.translate(-zc[0], -zc[1])
    # follower (static between huss, snaps closer on each)
    cur = None
    for ft, fx, fs in FOLLOW:
        if t >= ft:
            cur = (fx, fs)
    if cur and t >= HUSS_IT[0]:
        fx, fs = cur
        bright = 0.9 if t >= REVEAL else 0.75
        draw_blocky(ctx, fx + shk, GROUND - 40 * (1.45 - fs), fs, t, 1.0, (0.05, 0.04, 0.07), (0.07, 0.06, 0.09),
                    eyes=(bright, bright, bright * 0.9), cap=False, lathi=False, dark=True)
    jog = 1.0 if t < 9.0 else max(0.0, 1 - (t - 9.0) / (STOP_T - 9.0))
    eye_scale = 1.0 if t < 10.9 else 1.6
    draw_blocky(ctx, 330 + shk, GROUND, 1.0, t, jog, (0.66, 0.60, 0.36), (0.86, 0.62, 0.44), eye_scale=eye_scale)
    # breath puffs while he huss-es
    for ht in HUSS_ME:
        age = t - ht
        if 0 <= age < 0.9:
            for k in range(3):
                r = 10 + 30 * age + k * 6
                ctx.arc(330 + 70 + 60 * age + k * 14, 655 - 50 * age - k * 10, r, 0, 2 * math.pi)
                ctx.set_source_rgba(1, 1, 1, max(0, 0.55 - 0.6 * age))
                ctx.fill()
    ctx.restore()
    # captions
    for a, b, txt in STORY:
        if a <= t < b:
            pop = min(1, (t - a) / 0.1)
            red = txt.startswith("So who") or txt == "It didn't."
            text_outline(ctx, txt, W / 2, 300, 62 if not red else 66, fill=(1, 1, 1) if not red else (1, 0.25, 0.25),
                         scale=0.8 + 0.2 * pop)
    for ht in HUSS_ME:
        huss_text(ctx, "huss", 470, 560, t - ht, 76, shake=2)
    for k, ht in enumerate(HUSS_IT):
        fx, fs = FOLLOW[k][1], FOLLOW[k][2]
        huss_text(ctx, "huss", 150 + fx * 0.5, 600 - 40 * k, t - ht, 44 + 8 * k, fill=(1, 0.22, 0.22), shake=3)
    if REVEAL <= t < REVEAL + 2 / FPS:
        ctx.set_source_rgb(1, 1, 1)
        ctx.paint()
    return to_bgr(surf)


def audio():
    n = int(TOTAL * SR)
    out = np.zeros(n)

    def add(sig, at, g=1.0):
        a = int(at * SR)
        if a >= n:
            return
        m = min(len(sig), n - a)
        out[a:a + m] += g * sig[:m]

    tt = np.arange(int(0.6 * SR)) / SR
    kick = np.sin(2 * np.pi * (45 * tt + 75 * (1 - np.exp(-tt * 18)) / 18)) * np.exp(-tt * 5.5)
    kick += 0.5 * np.tanh(3 * kick)
    tc = np.arange(int(0.14 * SR)) / SR

    def cowbell(f):
        s = np.sign(np.sin(2 * np.pi * f * tc)) + np.sign(np.sin(2 * np.pi * f * 1.48 * tc))
        return bandpass(s, 600, 6000) * np.exp(-tc * 22)
    th = np.arange(int(0.05 * SR)) / SR
    hat = bandpass(np.random.randn(len(th)), 7000, 16000) * np.exp(-th * 80)
    tcl = np.arange(int(0.2 * SR)) / SR
    clap = bandpass(np.random.randn(len(tcl)), 900, 5000) * np.exp(-tcl * 25)
    notes = [880, 880, 1046.5, 880, 659.3, 784, 880, 0]

    def beat(t0, t1, dbl=False):
        s16 = 0.15 if not dbl else 0.075
        k = 0
        tt0 = t0
        while tt0 < t1:
            idx = k % 16
            if idx in (0, 6, 10):
                add(kick, tt0, 0.9)
            if idx in (4, 12):
                add(clap, tt0, 0.5)
            if idx % 2 == 0:
                add(hat, tt0, 0.18)
            nf = notes[(k // 2) % 8]
            if idx % 2 == 0 and nf:
                add(cowbell(nf), tt0, 0.22)
            k += 1
            tt0 += s16

    beat(0.0, 9.0)
    beat(REVEAL, END_T)
    # tape-stop-ish tail: fade the last beat out
    a, b = int(8.6 * SR), int(9.0 * SR)
    out[a:b] *= np.linspace(1, 0, b - a)

    def breath(lo, hi, dur=0.3):
        tb = np.arange(int(dur * SR)) / SR
        env = np.minimum(1, tb / 0.015) * np.exp(-tb * 7)
        return (bandpass(np.random.randn(len(tb)), lo, hi) + 0.5 * bandpass(np.random.randn(len(tb)), 150, 500)) * env

    for ht in HUSS_ME:
        add(breath(500, 2600), ht, 1.4)
    for ht in (9.4, 9.85, 10.25):
        add(breath(500, 2400), ht, 0.8)
    for k, ht in enumerate(HUSS_IT):
        b_ = breath(300, 1800, 0.4)
        rev = np.convolve(b_, np.random.randn(int(0.25 * SR)) * np.exp(-np.arange(int(0.25 * SR)) / SR * 14))[: len(b_) + int(0.25 * SR)]
        rev /= np.max(np.abs(rev)) + 1e-9
        add(0.6 * rev, ht, 0.7 + 0.25 * k)
    # room tone in the quiet part + low drone that rises to the reveal
    tq = np.arange(int((REVEAL - 9.0) * SR)) / SR
    add(bandpass(np.random.randn(len(tq)), 40, 300) * 0.05 + 0.08 * (tq / tq[-1]) ** 2 * np.sin(2 * np.pi * 41 * tq), 9.0)
    # reveal slam
    add(kick, REVEAL, 1.6)
    add(cowbell(440) + cowbell(466), REVEAL, 0.6)
    out /= np.max(np.abs(out)) * 1.12
    return out


def main():
    vid = Video("/home/claude/samples/huss_v.mp4")
    for f in range(int(TOTAL * FPS)):
        vid.add(frame(f / FPS))
    vid.close()
    write_wav("/home/claude/samples/huss_a.wav", audio())
    mux("/home/claude/samples/huss_v.mp4", "/home/claude/samples/huss_a.wav", "/home/claude/samples/sample_huss.mp4")
    print("done")


if __name__ == "__main__":
    main()
