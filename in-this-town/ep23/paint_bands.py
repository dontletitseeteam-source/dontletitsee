"""Paint OUR thing for In This Town #23, THE LAST RUNNER, in parts laid out like #18's balloon sheet (BAL.json geometry), so balloon.py's puppet
skeleton moves it. Our own design: a far-too-tall runner wound head to foot in stretchy NEON-LIME exercise bands (lime and acid green, a few hot-orange
ones), overlapping like bandages (each band's lower edge lies over the band below it and casts a shadow), fine ribbing along every band; a red
sweatband round its forehead and red wristbands; white running shoes with thick orange soles (no stripes, no logo: not any brand); a paper race bib
on its chest is drawn live in runner.py (number 10, the last treadmill). Its face is drawn live too (runner.py). A saturated colour no earlier
creature had and the bright gym does not have (12-29 / 12-30 rule). Painted band by band in cairo from a dome normal per part (no img2img blend).
Not any known character or product.
  python3 paint_bands.py <img_dir>   (reads BAL_parts.png + BAL.json + BAL_paint.png, writes BANDS.png, BANDS_parts.png, BANDS.json, BANDS_check.jpg)"""
import json, math, os, sys
import cairocffi as cairo
import cv2
import numpy as np

D = sys.argv[1]
lab0 = cv2.imread(os.path.join(D, "BAL_parts.png"), 0)
paint0 = cv2.imread(os.path.join(D, "BAL_paint.png"))
J = json.load(open(os.path.join(D, "BAL.json")))
Hp, Wp = lab0.shape
rng = np.random.default_rng(23)
BG = np.array((118, 112, 108), np.float32)
out = np.zeros((Hp, Wp, 3), np.float32) + BG
lab = np.zeros((Hp, Wp), np.uint8)
L = np.array([-0.45, -0.62, 0.64])
L /= np.linalg.norm(L)
# RGB band colours: neon lime most of it, then acid green, neon green, a few hot orange
PAL = [((0.56, 0.96, 0.08), 0.46), ((0.78, 1.00, 0.10), 0.18), ((0.22, 0.90, 0.24), 0.18), ((1.00, 0.44, 0.04), 0.12), ((0.40, 0.86, 0.06), 0.06)]
PW = np.array([w for _, w in PAL])
PW /= PW.sum()
RED = (0.92, 0.10, 0.12)


def cmask(fn):
    s = cairo.ImageSurface(cairo.FORMAT_A8, Wp, Hp)
    c = cairo.Context(s)
    fn(c)
    c.fill()
    s.flush()
    return (np.frombuffer(s.get_data(), np.uint8).reshape(Hp, s.get_stride())[:, :Wp] > 127).astype(np.uint8)


def torso_path(c):
    """an athlete's trunk: wide square shoulders, a narrow waist, hips"""
    c.move_to(140, 505)
    c.line_to(400, 505)
    c.curve_to(440, 505, 458, 535, 456, 590)
    c.curve_to(452, 700, 392, 790, 372, 870)
    c.curve_to(368, 920, 392, 950, 392, 985)
    c.curve_to(330, 1000, 210, 1000, 148, 985)
    c.curve_to(148, 950, 172, 920, 168, 870)
    c.curve_to(148, 790, 88, 700, 84, 590)
    c.curve_to(82, 535, 100, 505, 140, 505)
    c.close_path()


def head_path(c):
    """a long egg of a head, wider at the top"""
    c.save(), c.translate(760, 362), c.scale(150, 190)
    c.move_to(0, -1)
    c.curve_to(0.62, -1, 1.0, -0.62, 1.0, -0.05)
    c.curve_to(1.0, 0.55, 0.62, 1.0, 0.0, 1.0)
    c.curve_to(-0.62, 1.0, -1.0, 0.55, -1.0, -0.05)
    c.curve_to(-1.0, -0.62, -0.62, -1, 0, -1)
    c.close_path(), c.restore()


MASK = {1: cmask(torso_path), 2: cmask(head_path),
        3: cv2.dilate((lab0 == 3).astype(np.uint8), np.ones((7, 7), np.uint8)),
        4: cv2.dilate((lab0 == 4).astype(np.uint8), np.ones((5, 5), np.uint8)),
        5: cv2.dilate((lab0 == 5).astype(np.uint8), np.ones((9, 9), np.uint8))}


def dome(m):
    d = cv2.distanceTransform((m > 0).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)
    R = max(4.0, float(np.percentile(d[m > 0], 99)))
    h = np.sqrt(np.clip(1 - (1 - np.clip(d / R, 0, 1)) ** 2, 0, 1)) * R
    h = cv2.GaussianBlur(h, (0, 0), 3)
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n


def surf(s):
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(Hp, s.get_stride() // 4, 4)[:, :Wp].astype(np.float32)


def band(c, x0, x1, y, bw, col, tilt, sag, ribs=True):
    """one stretchy band across x0..x1, centre line at y (+ sag at the middle, + tilt), bw tall: a shadow under its lower edge, the band shaded
    as a flattened tube across its height, fine ribbing along it, a darker lower lip"""
    r, g, b = col
    n = 24
    xs = [x0 + (x1 - x0) * j / n for j in range(n + 1)]
    cx = (x0 + x1) / 2
    hw = max(1.0, (x1 - x0) / 2)
    yc = lambda x: y + tilt * (x - cx) + sag * (1 - ((x - cx) / hw) ** 2)

    def strip(dy0, dy1):
        c.new_path()
        for j, x in enumerate(xs):
            (c.line_to if j else c.move_to)(x, yc(x) + dy0)
        for x in xs[::-1]:
            c.line_to(x, yc(x) + dy1)
        c.close_path()
    strip(bw * 0.30, bw * 0.62)                                  # the shadow it casts on the band below
    c.set_source_rgba(0, 0, 0, 0.30), c.fill()
    strip(-bw / 2, bw / 2)
    gr = cairo.LinearGradient(0, y - bw / 2, 0, y + bw / 2)
    for u, m in ((0.0, 0.70), (0.16, 1.05), (0.34, 1.18), (0.55, 1.0), (0.82, 0.74), (1.0, 0.52)):
        gr.add_color_stop_rgba(u, min(1, r * m), min(1, g * m), min(1, b * m), 1)
    c.set_source(gr), c.fill()
    if ribs:                                                     # ribbing: thin lines along the band
        c.set_line_width(max(0.8, bw * 0.035))
        for k in range(1, 5):
            dy = -bw / 2 + bw * k / 5
            c.new_path()
            for j, x in enumerate(xs):
                (c.line_to if j else c.move_to)(x, yc(x) + dy)
            c.set_source_rgba(r * 0.55, g * 0.55, b * 0.55, 0.22), c.stroke()
    c.new_path()                                                 # the lower lip of the band
    for j, x in enumerate(xs):
        (c.line_to if j else c.move_to)(x, yc(x) + bw / 2 - 1)
    c.set_source_rgba(r * 0.30, g * 0.30, b * 0.30, 0.65), c.set_line_width(max(1.2, bw * 0.06)), c.stroke()
    c.new_path()                                                 # a shine near the top
    for j, x in enumerate(xs):
        (c.line_to if j else c.move_to)(x, yc(x) - bw * 0.22)
    c.set_source_rgba(1, 1, 1, 0.16), c.set_line_width(max(1.0, bw * 0.08)), c.stroke()


def part(k, bw, step, tiltsd=0.05, sag=6.0, grow=6, clip=None, extra=None):
    """bands wound over the part mask, bw tall every step px, drawn from the bottom up so each band's lower edge lies over the band below"""
    global out
    m = MASK[k]
    n = dome(m)
    shade = np.clip(0.48 + 0.66 * np.clip((n * L).sum(2), 0, 1), 0, 1.15)
    rim = np.clip(1 - n[..., 2], 0, 1) ** 1.5
    ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)
    c = cairo.Context(s)
    c.set_line_join(cairo.LINE_JOIN_ROUND), c.set_line_cap(cairo.LINE_CAP_ROUND)
    rows = []
    yy = y0 - bw * 0.3
    while yy < y1 + bw:
        rows.append(yy)
        yy += step * rng.uniform(0.9, 1.08)
    last = None
    for y in rows[::-1]:
        ci = rng.choice(len(PAL), p=PW)
        while ci == last and ci == 3:
            ci = rng.choice(len(PAL), p=PW)
        last = ci
        band(c, x0 - 30, x1 + 30, y, bw * rng.uniform(0.92, 1.08), PAL[ci][0], rng.normal(0, tiltsd), sag * rng.uniform(0.6, 1.3))
    if extra:
        extra(c, x0, x1, y0, y1)
    a = surf(s)
    # dome shading on top of the bands' own shading (premultiplied: scale the colour only)
    a[..., :3] *= (shade * (1 - 0.28 * rim))[..., None]
    if clip is not None:
        cm = cv2.GaussianBlur(cv2.dilate((lab0 == k).astype(np.uint8), np.ones((2 * clip + 1,) * 2, np.uint8)).astype(np.float32), (0, 0), 1.0)
    else:
        cm = cv2.GaussianBlur(cv2.dilate(m, np.ones((2 * grow + 1,) * 2, np.uint8)).astype(np.float32), (0, 0), 1.0)
    a = a * cm[..., None]
    al = a[..., 3:] / 255
    out = out * (1 - al) + a[..., :3]
    lab[(al[..., 0] > 0.55) & (cv2.dilate(m, np.ones((2 * grow + 3,) * 2, np.uint8)) > 0)] = k
    print("part", k, "bands", len(rows), flush=True)


def sweatband(c, x0, x1, yc_, h, sag=10.0):
    """a red terry sweatband with two thin white stripes"""
    band(c, x0 - 30, x1 + 30, yc_, h, RED, 0.0, sag, ribs=False)
    for dy in (-h * 0.30, h * 0.30):
        c.new_path()
        cx, hw = (x0 + x1) / 2, (x1 - x0) / 2 + 30
        for j in range(25):
            x = x0 - 30 + (x1 - x0 + 60) * j / 24
            (c.line_to if j else c.move_to)(x, yc_ + dy + sag * (1 - ((x - cx) / hw) ** 2))
        c.set_source_rgba(1, 1, 1, 0.92), c.set_line_width(h * 0.09), c.stroke()
    r_ = np.random.default_rng(5)                        # terry loops
    for _ in range(int((x1 - x0) * 0.7)):
        x = r_.uniform(x0, x1)
        y = yc_ + r_.uniform(-h * 0.45, h * 0.45)
        c.new_path(), c.arc(x, y, r_.uniform(1.0, 2.2), 0, 2 * math.pi), c.set_source_rgba(0.5, 0.02, 0.04, 0.35), c.fill()


part(1, 54, 44, sag=10)                                        # torso
part(2, 46, 38, sag=12, extra=lambda c, x0, x1, y0, y1: sweatband(c, x0, x1, 245, 52, 14))   # head + the red forehead sweatband
part(3, 30, 25, tiltsd=0.06, sag=3, grow=4)                  # limb: thin bands wound round the bone
part(4, 26, 21, tiltsd=0.08, sag=2, clip=3,
     extra=lambda c, x0, x1, y0, y1: sweatband(c, x0, x1, y0 + 34, 56, 4))   # hand: banded fingers + a red wristband


def shoe():
    """the foot as a white running shoe: shaded white upper, a thick orange sole, dark lace dots, a lime toe; no stripes, no logo"""
    global out
    m = MASK[5]
    n = dome(m)
    shade = np.clip(0.55 + 0.6 * np.clip((n * L).sum(2), 0, 1), 0, 1.12)
    ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    col = np.zeros((Hp, Wp, 3), np.float32)
    col[:] = (236, 238, 240)                                     # BGR white
    yv = np.arange(Hp)[:, None].repeat(Wp, 1).astype(np.float32)
    xv = np.arange(Wp)[None, :].repeat(Hp, 0).astype(np.float32)
    sole = yv > y1 - (y1 - y0) * 0.30
    col[sole] = (20, 105, 255)                                   # orange sole
    toe = (xv > x1 - (x1 - x0) * 0.22) & ~sole
    col[toe] = (25, 235, 140)                                    # lime toe cap
    col *= shade[..., None]
    cm = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)[..., None]
    out = out * (1 - cm) + col * cm
    for j in range(4):                                           # lace dots along the top
        lx = x0 + (x1 - x0) * (0.30 + 0.12 * j)
        ly = y0 + (y1 - y0) * 0.22 + 4 * j
        cv2.circle(out, (int(lx), int(ly)), 5, (40, 40, 45), -1, cv2.LINE_AA)
    cv2.line(out, (int(x0 + 6), int(y1 - (y1 - y0) * 0.30)), (int(x1 - 4), int(y1 - (y1 - y0) * 0.30)), (10, 60, 160), 3, cv2.LINE_AA)
    lab[(cm[..., 0] > 0.55)] = 5
    print("shoe", flush=True)


shoe()
for k in (6, 7, 8):   # the party balloons and hat stay as #18 painted them (unused)
    mm = lab0 == k
    out[mm] = paint0[mm]
    lab[mm] = k
cv2.imwrite(os.path.join(D, "BANDS.png"), np.clip(out, 0, 255).astype(np.uint8))
cv2.imwrite(os.path.join(D, "BANDS_parts.png"), lab)
J2 = json.loads(json.dumps(J))
J2["torso"]["me"] = []
J2["torso"]["five"] = [270, 700]     # the race bib on its chest
J2["head"]["top"] = [760, 172]
J2["head"]["eyes"] = [[696, 330], [824, 330]]
J2["head"]["mouth"] = [760, 440]
json.dump(J2, open(os.path.join(D, "BANDS.json"), "w"), indent=1)
cv2.imwrite(os.path.join(D, "BANDS_check.jpg"), cv2.resize(np.clip(out, 0, 255).astype(np.uint8), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
print("ok")
