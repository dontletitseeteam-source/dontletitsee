"""Paint OUR thing for In This Town #21, THE FIFTH NOTE, in parts laid out like #18's balloon sheet (BAL.json geometry), so balloon.py's puppet
skeleton moves it. Our own design: a far-too-tall person made entirely of overlapping NEON STICKY NOTES (mostly electric blue, a few neon pink,
lime and yellow ones), shingled like scales so every note's free bottom edge lies on top and curls; a coat-shaped trunk, a squarish head, long
paper limbs, long fingers of small notes; a yellow note on its chest that says 5 in black marker. Its face is drawn live in notes.py (two yellow
notes with marker eyes, a marker grin that tears open). A saturated colour the warm living room does not have (12-29 review). Not any known character.
Painted note by note in cairo from a dome normal per part (no img2img blend: shapes stay exact).
  python3 paint_notes.py <img_dir>   (reads BAL_parts.png + BAL.json + BAL_paint.png, writes NOTE.png, NOTE_parts.png, NOTE.json)"""
import json, math, os, sys
import cairocffi as cairo
import cv2
import numpy as np

D = sys.argv[1]
lab0 = cv2.imread(os.path.join(D, "BAL_parts.png"), 0)
paint0 = cv2.imread(os.path.join(D, "BAL_paint.png"))
J = json.load(open(os.path.join(D, "BAL.json")))
Hp, Wp = lab0.shape
rng = np.random.default_rng(21)
BG = np.array((118, 112, 108), np.float32)
out = np.zeros((Hp, Wp, 3), np.float32) + BG
lab = np.zeros((Hp, Wp), np.uint8)
L = np.array([-0.45, -0.62, 0.64])
L /= np.linalg.norm(L)
# RGB: electric blue (3 shades) most of it, then neon pink, lime, canary yellow
PAL = [((0.10, 0.65, 0.97), 0.30), ((0.02, 0.55, 0.93), 0.24), ((0.25, 0.73, 1.00), 0.14), ((0.06, 0.46, 0.86), 0.08),
       ((1.00, 0.27, 0.66), 0.09), ((0.66, 0.92, 0.16), 0.08), ((1.00, 0.92, 0.35), 0.07)]
PW = np.array([w for _, w in PAL])
PW /= PW.sum()
INK = (0.06, 0.08, 0.20)


def cmask(fn):
    s = cairo.ImageSurface(cairo.FORMAT_A8, Wp, Hp)
    c = cairo.Context(s)
    fn(c)
    c.fill()
    s.flush()
    return (np.frombuffer(s.get_data(), np.uint8).reshape(Hp, s.get_stride())[:, :Wp] > 127).astype(np.uint8)


def rrect(c, x0, y0, x1, y1, r):
    c.new_path()
    c.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi), c.arc(x1 - r, y0 + r, r, 1.5 * math.pi, 0)
    c.arc(x1 - r, y1 - r, r, 0, 0.5 * math.pi), c.arc(x0 + r, y1 - r, r, 0.5 * math.pi, math.pi), c.close_path()


def torso_path(c):
    """a coat-like trunk: broad square shoulders, a slight waist, hips; inside the balloon torso's box"""
    c.move_to(150, 505)
    c.line_to(390, 505)
    c.curve_to(430, 505, 452, 530, 452, 585)
    c.line_to(440, 700)
    c.curve_to(420, 780, 372, 820, 372, 870)
    c.line_to(384, 990)
    c.curve_to(330, 1012, 210, 1012, 156, 990)
    c.line_to(168, 870)
    c.curve_to(168, 820, 120, 780, 100, 700)
    c.line_to(88, 585)
    c.curve_to(88, 530, 110, 505, 150, 505)
    c.close_path()


MASK = {1: cmask(torso_path), 2: cmask(lambda c: rrect(c, 598, 150, 922, 552, 92)),
        3: cv2.dilate((lab0 == 3).astype(np.uint8), np.ones((9, 9), np.uint8)),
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


def note(c, x, y, sz, ang, col, b, curl=0.22, side=1, scrib=0.0, word=None, wsize=None):
    """one sticky note centred at (x, y): a drop shadow, the paper (a little darker under the glue strip), one bottom corner lifted and curled
    (its pale back showing), a thin edge; optional pen scribbles or a word in black marker"""
    h = sz / 2
    cr = curl * sz
    c.save(), c.translate(x, y), c.rotate(ang)
    # the outline with the curled corner cut off
    pts = [(-h, -h), (h, -h)]
    if side > 0:
        pts += [(h, h - cr), (h - cr, h), (-h, h)]
    else:
        pts += [(h, h), (-h + cr, h), (-h, h - cr)]
    for k, (dx, dy, a) in enumerate(((3.0, 7.0, 0.20), (1.5, 3.5, 0.18))):   # soft-ish shadow onto whatever is under it
        c.new_path()
        for i, (px, py) in enumerate(pts):
            (c.line_to if i else c.move_to)(px * 1.02 + dx, py * 1.02 + dy)
        c.close_path(), c.set_source_rgba(0, 0, 0, a), c.fill()
    r, g, bl = [min(1.0, v * b) for v in col]
    gr = cairo.LinearGradient(0, -h, 0, h)
    gr.add_color_stop_rgba(0.0, r * 0.90, g * 0.90, bl * 0.90, 1)
    gr.add_color_stop_rgba(0.22, r * 0.97, g * 0.97, bl * 0.97, 1)
    gr.add_color_stop_rgba(1.0, min(1, r * 1.06), min(1, g * 1.06), min(1, bl * 1.06), 1)
    c.new_path()
    for i, (px, py) in enumerate(pts):
        (c.line_to if i else c.move_to)(px, py)
    c.close_path(), c.set_source(gr), c.fill_preserve()
    c.set_source_rgba(r * 0.55, g * 0.55, bl * 0.55, 0.45), c.set_line_width(max(1.0, sz * 0.018)), c.stroke()
    if scrib > 0:   # pen handwriting: a few wobbly lines
        c.set_source_rgba(*INK, 0.55 * scrib), c.set_line_width(max(1.2, sz * 0.035)), c.set_line_cap(cairo.LINE_CAP_ROUND)
        nl = int(rng.integers(2, 4))
        for j in range(nl):
            yy = -h * 0.45 + j * sz * 0.26
            x0, x1 = -h * 0.7, h * (0.7 - 0.35 * rng.random()) - (cr * 0.6 if j == nl - 1 else 0)
            c.move_to(x0, yy)
            nseg = 8
            for q in range(1, nseg + 1):
                u = q / nseg
                c.line_to(x0 + (x1 - x0) * u, yy + sz * 0.035 * math.sin(u * 17 + j * 2 + x))
            c.stroke()
    if word:
        c.select_font_face("Caveat", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(wsize or sz * 0.6)
        e = c.text_extents(word)
        c.move_to(-e[4] / 2 - e[0], e[3] / 2 - (e[3] + e[1]) - sz * 0.02)
        c.text_path(word)
        c.set_source_rgba(0.04, 0.04, 0.06, 0.95), c.fill()
    # the curled corner: its pale back, folded over, with a little shadow line
    if side > 0:
        a0, a1, tip = (h, h - cr), (h - cr, h), (h - cr * 0.95, h - cr * 0.95)
    else:
        a0, a1, tip = (-h, h - cr), (-h + cr, h), (-h + cr * 0.95, h - cr * 0.95)
    c.new_path(), c.move_to(*a0), c.line_to(*a1), c.line_to(tip[0] + 2, tip[1] + 4), c.close_path(), c.set_source_rgba(0, 0, 0, 0.22), c.fill()
    c.new_path(), c.move_to(*a0), c.line_to(*a1), c.line_to(*tip), c.close_path()
    pb = [min(1.0, 0.55 * v * b + 0.45 * b) for v in col]
    gb = cairo.LinearGradient(*a0, *tip)
    gb.add_color_stop_rgba(0, pb[0] * 0.92, pb[1] * 0.92, pb[2] * 0.92, 1), gb.add_color_stop_rgba(1, min(1, pb[0] * 1.08), min(1, pb[1] * 1.08), min(1, pb[2] * 1.08), 1)
    c.set_source(gb), c.fill_preserve()
    c.set_source_rgba(r * 0.5, g * 0.5, bl * 0.5, 0.4), c.set_line_width(max(1.0, sz * 0.014)), c.stroke()
    c.restore()


def surf(s):
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(Hp, s.get_stride() // 4, 4)[:, :Wp].astype(np.float32)


def part(k, size, spacing, angsd=0.30, grow=14, scrib=0.35, extra=(), clip=None):
    global out
    m = MASK[k]
    n = dome(m)
    shade = np.clip(0.50 + 0.62 * np.clip((n * L).sum(2), 0, 1), 0, 1.12)
    rim = np.clip(1 - n[..., 2], 0, 1) ** 1.5
    er = cv2.erode(m, np.ones((int(size[0] * 0.35) | 1,) * 2, np.uint8))
    if er.sum() < 50:
        er = m
    ys, xs = np.nonzero(er)
    area = float(m.sum())
    N = int(area / spacing ** 2 * 1.15)
    idx = rng.choice(len(xs), N, replace=True)
    P = [(float(xs[j]) + rng.normal(0, 2), float(ys[j]) + rng.normal(0, 2)) for j in idx]
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)
    c = cairo.Context(s)
    c.set_line_join(cairo.LINE_JOIN_ROUND)

    def put(pts):
        for x, y in sorted(pts, key=lambda p: -p[1] + rng.normal(0, size[0] * 0.25)):   # bottom first: upper notes overlap lower ones' glue strip
            yi, xi = int(min(Hp - 1, max(0, y))), int(min(Wp - 1, max(0, x)))
            col = PAL[rng.choice(len(PAL), p=PW)][0]
            b = float(shade[yi, xi]) * rng.uniform(0.90, 1.06) * (1 - 0.28 * rim[yi, xi])
            note(c, x, y, rng.uniform(*size), rng.normal(0, angsd), col, b, rng.uniform(0.14, 0.30), 1 if rng.random() < 0.6 else -1,
                 scrib if rng.random() < 0.45 else 0.0)

    put(P)
    for _ in range(3):   # fill the holes the random scatter left inside the part
        a = surf(s)[..., 3]
        hole = (m > 0) & (a < 200)
        hy, hx = np.nonzero(cv2.erode(hole.astype(np.uint8), np.ones((5, 5), np.uint8)))
        if len(hx) < 30:
            break
        pick = rng.choice(len(hx), max(1, int(len(hx) / (spacing ** 2) * 1.6)), replace=True)
        put([(float(hx[j]), float(hy[j])) for j in pick])
    for (x, y, sz, ang, col, word, ws) in extra:   # notes placed by hand, on top
        note(c, x, y, sz, ang, col, float(shade[int(y), int(x)]) * 1.02, 0.2, 1, 0.0, word, ws)
    a = surf(s)
    if clip is not None:   # cut the notes to the part's own outline (thin fingers stay fingers)
        cm = cv2.GaussianBlur(cv2.dilate((lab0 == k).astype(np.uint8), np.ones((2 * clip + 1,) * 2, np.uint8)).astype(np.float32), (0, 0), 1.0)
        a = a * cm[..., None]
    al = a[..., 3:] / 255
    out = out * (1 - al) + a[..., :3]
    lab[(al[..., 0] > 0.55) & (cv2.dilate(m, np.ones((2 * grow + 1,) * 2, np.uint8)) > 0)] = k
    print("part", k, "notes", N, flush=True)


YEL = (1.00, 0.92, 0.35)
part(1, (66, 92), 44, extra=[(270, 655, 118, -0.10, YEL, "5", 104)])
part(2, (64, 88), 44, scrib=0.25)
part(3, (52, 64), 30, angsd=0.35, grow=12)
part(4, (18, 26), 11, angsd=0.25, grow=6, scrib=0.0, clip=4)
part(5, (40, 54), 26, grow=10, scrib=0.0)
for k in (6, 7, 8):   # the party balloons and hat stay as #18 painted them (unused)
    mm = lab0 == k
    out[mm] = paint0[mm]
    lab[mm] = k
cv2.imwrite(os.path.join(D, "NOTE.png"), np.clip(out, 0, 255).astype(np.uint8))
cv2.imwrite(os.path.join(D, "NOTE_parts.png"), lab)
J2 = json.loads(json.dumps(J))
J2["torso"]["me"] = []
J2["torso"]["five"] = [270, 655]
json.dump(J2, open(os.path.join(D, "NOTE.json"), "w"), indent=1)
cv2.imwrite(os.path.join(D, "NOTE_check.jpg"), cv2.resize(np.clip(out, 0, 255).astype(np.uint8), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
print("ok")
