"""Paint OUR thing for In This Town #22, THE NEW KID, in parts laid out like #18's balloon sheet (BAL.json geometry), so balloon.py's puppet
skeleton moves it. Our own design: a far-too-tall pupil made entirely of WAX CRAYONS, mostly purple and violet with some magenta and hot pink,
packed side by side in staggered tiers like scales (every tier's sharpened tips lie over the tier below), paper wrappers with thin dark bands
(no brand, no words), a head crowned with upward crayon tips, long limbs of crayons laid along the bone, hands whose fingers are single crayons
with the tips as fingertips (it writes with them). Its face is drawn live in crayons.py (scribbled white-wax eyes, a black-crayon zigzag grin
that breaks open into a hole ringed with broken crayon stubs). A saturated colour the warm classroom does not have (12-29 / 12-31 reviews).
Painted crayon by crayon in cairo from a dome normal per part (no img2img blend: shapes stay exact). Not any known character or product.
  python3 paint_crayons.py <img_dir>   (reads BAL_parts.png + BAL.json + BAL_paint.png, writes CRAY.png, CRAY_parts.png, CRAY.json)"""
import json, math, os, sys
import cairocffi as cairo
import cv2
import numpy as np

D = sys.argv[1]
lab0 = cv2.imread(os.path.join(D, "BAL_parts.png"), 0)
paint0 = cv2.imread(os.path.join(D, "BAL_paint.png"))
J = json.load(open(os.path.join(D, "BAL.json")))
Hp, Wp = lab0.shape
rng = np.random.default_rng(22)
BG = np.array((118, 112, 108), np.float32)
out = np.zeros((Hp, Wp, 3), np.float32) + BG
lab = np.zeros((Hp, Wp), np.uint8)
L = np.array([-0.45, -0.62, 0.64])
L /= np.linalg.norm(L)
# RGB wax colours: purple / violet most of it, then magenta, hot pink, one blue-violet
PAL = [((0.50, 0.16, 0.86), 0.30), ((0.40, 0.10, 0.72), 0.22), ((0.62, 0.28, 0.95), 0.16), ((0.30, 0.08, 0.58), 0.08),
       ((0.90, 0.12, 0.66), 0.12), ((1.00, 0.36, 0.74), 0.06), ((0.30, 0.24, 0.92), 0.06)]
PW = np.array([w for _, w in PAL])
PW /= PW.sum()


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
    """a long smock-like trunk: square shoulders, straight sides, a ragged hem of tips (added by the tiers)"""
    c.move_to(150, 505)
    c.line_to(390, 505)
    c.curve_to(430, 505, 452, 530, 452, 585)
    c.line_to(446, 720)
    c.curve_to(436, 800, 400, 840, 396, 890)
    c.line_to(396, 985)
    c.curve_to(330, 1000, 210, 1000, 144, 985)
    c.line_to(144, 890)
    c.curve_to(140, 840, 104, 800, 94, 720)
    c.line_to(88, 585)
    c.curve_to(88, 530, 110, 505, 150, 505)
    c.close_path()


def head_path(c):
    """a tall rounded box of a head (the crown of tips is added on top)"""
    rrect(c, 612, 200, 908, 552, 80)


MASK = {1: cmask(torso_path), 2: cmask(head_path),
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


def crayon(c, x, y, ln, wd, ang, col, b, tip_dir=1, worn=0.0, wrap=True):
    """one wax crayon centred at (x, y), length ln, width wd, axis at angle ang (0 = pointing down the sheet when tip_dir = 1).
    A drop shadow, the wax body shaded as a cylinder, a paper wrapper (paler, two thin dark bands at each end and a wavy band in the
    middle), a sharpened cone at the tip end (a little worn flat), a flat back end."""
    r, g, bl = [min(1.0, v * b) for v in col]
    h = ln / 2
    tl = wd * (1.15 - 0.4 * worn)            # tip length
    c.save(), c.translate(x, y), c.rotate(ang)
    if tip_dir < 0:
        c.scale(1, -1)
    hw = wd / 2
    body0, body1 = -h, h - tl
    # shadow
    c.new_path(), c.rectangle(-hw + 4, body0 + 6, wd, body1 - body0), c.set_source_rgba(0, 0, 0, 0.22), c.fill()
    c.new_path(), c.move_to(-hw + 4, body1 + 6), c.line_to(hw + 4, body1 + 6), c.line_to(wd * 0.14 + 4, h + 6), c.line_to(-wd * 0.14 + 4, h + 6)
    c.close_path(), c.set_source_rgba(0, 0, 0, 0.18), c.fill()

    def cyl(k0, k1, sat=1.0, lift=0.0):
        gr = cairo.LinearGradient(-hw, 0, hw, 0)
        for u, m in ((0.0, 0.55), (0.18, 0.92), (0.32, 1.12), (0.45, 1.0), (0.80, 0.70), (1.0, 0.45)):
            cr, cg, cb = [min(1.0, (lift + (1 - lift) * v * sat + (1 - sat) * 0.5) * m) for v in (r, g, bl)]
            gr.add_color_stop_rgba(u, cr, cg, cb, 1)
        c.new_path(), c.rectangle(-hw, k0, wd, k1 - k0), c.set_source(gr), c.fill()

    cyl(body0, body1)                                   # bare wax under and beyond the wrapper
    if wrap:
        w0, w1 = body0 + (body1 - body0) * 0.10, body1 - (body1 - body0) * 0.10
        cyl(w0, w1, 0.80, 0.18)                         # the paper wrapper: paler, a bit duller
        c.set_source_rgba(r * 0.25, g * 0.25, bl * 0.25, 0.85)
        lw = max(1.2, wd * 0.07)
        for yy in (w0 + wd * 0.18, w0 + wd * 0.36, w1 - wd * 0.36, w1 - wd * 0.18):
            c.new_path(), c.move_to(-hw, yy), c.line_to(hw, yy), c.set_line_width(lw), c.stroke()
        c.new_path()                                    # a wavy band
        my = (w0 + w1) / 2
        for j in range(13):
            u = j / 12
            (c.line_to if j else c.move_to)(-hw + wd * u, my + wd * 0.14 * math.sin(u * 2 * math.pi * 1.5))
        c.set_line_width(max(1.5, wd * 0.12)), c.stroke()
        c.new_path(), c.move_to(-hw, w0), c.line_to(hw, w0), c.move_to(-hw, w1), c.line_to(hw, w1)
        c.set_source_rgba(r * 0.4, g * 0.4, bl * 0.4, 0.6), c.set_line_width(max(1.0, wd * 0.04)), c.stroke()
    # the sharpened tip: a cone, shaded, worn a little flat at the point
    ft = wd * (0.10 + 0.22 * worn)
    gr = cairo.LinearGradient(-hw, 0, hw, 0)
    for u, m in ((0.0, 0.55), (0.25, 1.08), (0.40, 1.22), (0.55, 1.0), (1.0, 0.45)):
        gr.add_color_stop_rgba(u, min(1, r * m), min(1, g * m), min(1, bl * m), 1)
    c.new_path(), c.move_to(-hw, body1), c.line_to(hw, body1), c.line_to(ft, h), c.line_to(-ft, h), c.close_path()
    c.set_source(gr), c.fill()
    c.new_path(), c.move_to(-hw * 0.55, body1 + tl * 0.15), c.line_to(-ft * 0.6, h - tl * 0.1)  # the shine on the cone
    c.set_source_rgba(1, 1, 1, 0.30), c.set_line_width(max(1.0, wd * 0.08)), c.stroke()
    # the flat back end
    c.new_path(), c.rectangle(-hw, body0, wd, max(1.5, wd * 0.08)), c.set_source_rgba(r * 0.45, g * 0.45, bl * 0.45, 0.9), c.fill()
    # outline
    c.new_path(), c.move_to(-hw, body0), c.line_to(-hw, body1), c.line_to(-ft, h), c.line_to(ft, h), c.line_to(hw, body1), c.line_to(hw, body0)
    c.close_path(), c.set_source_rgba(r * 0.3, g * 0.3, bl * 0.3, 0.55), c.set_line_width(max(1.0, wd * 0.05)), c.stroke()
    c.restore()


def surf(s):
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(Hp, s.get_stride() // 4, 4)[:, :Wp].astype(np.float32)


def part(k, ln, wd, tier, angsd=0.06, grow=14, tip_dir=1, clip=None, crown=0, base_ang=0.0):
    """tiers of crayons over the part mask: rows tier px apart, crayons ~wd apart; drawn bottom row first when the tips point down, so each
    row's tips lie over the row below (scales); crown > 0 adds a row of tips sticking up above the part (the head)"""
    global out
    m = MASK[k]
    n = dome(m)
    shade = np.clip(0.50 + 0.62 * np.clip((n * L).sum(2), 0, 1), 0, 1.12)
    rim = np.clip(1 - n[..., 2], 0, 1) ** 1.5
    ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)
    c = cairo.Context(s)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    rows = []
    yy = y0 + ln * 0.35 - (ln * 0.25 if tip_dir < 0 else 0)
    j = 0
    while yy < y1 + ln * 0.2:
        off = (j % 2) * wd * 0.5
        xx = x0 - wd + off
        row = []
        while xx < x1 + wd:
            xi, yi = int(np.clip(xx, 0, Wp - 1)), int(np.clip(yy, 0, Hp - 1))
            if m[yi, xi] or m[int(np.clip(yy + ln * 0.3, 0, Hp - 1)), xi] or m[int(np.clip(yy - ln * 0.3, 0, Hp - 1)), xi]:
                row.append((xx + rng.normal(0, wd * 0.08), yy + rng.normal(0, ln * 0.05)))
            xx += wd * rng.uniform(0.86, 0.98)
        rows.append(row)
        yy += tier
        j += 1
    order = rows[::-1] if tip_dir > 0 else rows
    for row in order:
        for (x, y) in row:
            yi, xi = int(min(Hp - 1, max(0, y))), int(min(Wp - 1, max(0, x)))
            col = PAL[rng.choice(len(PAL), p=PW)][0]
            b = float(shade[yi, xi]) * rng.uniform(0.92, 1.06) * (1 - 0.25 * rim[yi, xi])
            crayon(c, x, y, ln * rng.uniform(0.92, 1.06), wd * rng.uniform(0.92, 1.04), base_ang + rng.normal(0, angsd), col, b, tip_dir,
                   rng.uniform(0, 0.8))
    a = surf(s)
    if clip is not None:   # cut to the part's own outline (thin fingers stay fingers)
        cm = cv2.GaussianBlur(cv2.dilate((lab0 == k).astype(np.uint8), np.ones((2 * clip + 1,) * 2, np.uint8)).astype(np.float32), (0, 0), 1.0)
    else:
        cm = cv2.GaussianBlur(cv2.dilate(m, np.ones((2 * grow + 1,) * 2, np.uint8)).astype(np.float32), (0, 0), 1.0)
    a = a * cm[..., None]
    if crown:   # a crown of sharpened tips sticking up out of the top of the head, drawn over the clipped tiers
        s2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)
        c2 = cairo.Context(s2)
        xx = x0 + wd * 0.6
        while xx < x1 - wd * 0.6:
            u = (xx - x0) / max(1, x1 - x0)
            ytop = y0 + 75 * (2 * u - 1) ** 6        # follow the rounded corners down a little
            col = PAL[rng.choice(len(PAL), p=PW)][0]
            crayon(c2, xx + rng.normal(0, 3), ytop + crown * 0.18 + rng.normal(0, 8), crown, wd, math.pi + (u - 0.5) * 0.6 + rng.normal(0, 0.05),
                   col, 1.02, 1, rng.uniform(0, 0.5))
            xx += wd * rng.uniform(0.9, 1.0)
        b2 = surf(s2)
        al2 = b2[..., 3:] / 255
        a = a * (1 - al2) + b2
    al = a[..., 3:] / 255
    out = out * (1 - al) + a[..., :3]
    pad = grow if crown == 0 else int(crown * 1.2)
    reg = cv2.dilate(m, np.ones((2 * pad + 1,) * 2, np.uint8)) > 0
    lab[(al[..., 0] > 0.55) & reg] = k
    print("part", k, "rows", len(rows), flush=True)


def hand_part(wd, k=4):
    """the hand: one long crayon per column, its tip at the lowest point of the hand mask in that column (the fingertips), its back end at
    the wrist; clipped to the hand's outline so the fingers stay fingers"""
    global out
    m0 = (lab0 == k).astype(np.uint8)
    m = MASK[k]
    ys, xs = np.nonzero(m0)
    x0, x1, y0 = xs.min(), xs.max(), ys.min()
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)
    c = cairo.Context(s)
    xx = x0 + wd * 0.3
    while xx < x1:
        col_ = m0[:, int(min(Wp - 1, xx))]
        yb = np.nonzero(col_)[0]
        if len(yb):
            ybot = float(yb.max())
            ln = ybot - y0 + 30
            col = PAL[rng.choice(len(PAL), p=PW)][0]
            crayon(c, xx, ybot - ln / 2 + 4, ln, wd, rng.normal(0, 0.01), col, rng.uniform(0.9, 1.05), 1, rng.uniform(0, 0.4))
        xx += wd * 0.92
    a = surf(s)
    cm = cv2.GaussianBlur(cv2.dilate(m0, np.ones((11, 11), np.uint8)).astype(np.float32), (0, 0), 1.0)
    a = a * cm[..., None]
    al = a[..., 3:] / 255
    out = out * (1 - al) + a[..., :3]
    lab[(al[..., 0] > 0.55) & (cv2.dilate(m, np.ones((13, 13), np.uint8)) > 0)] = k
    print("hand", flush=True)


part(1, 120, 30, 70, grow=16)                         # torso: tiers of tips pointing down, like scales
part(2, 110, 28, 66, crown=120)                       # head: tiers + a crown of tips up top
part(3, 150, 34, 92, angsd=0.03, grow=10)             # limb: crayons along the bone
hand_part(26)                                           # hand: fingers = one long crayon each, tips at the fingertips
part(5, 90, 26, 60, grow=10, base_ang=-1.45)          # foot: crayons lying toe-wards
for k in (6, 7, 8):   # the party balloons and hat stay as #18 painted them (unused)
    mm = lab0 == k
    out[mm] = paint0[mm]
    lab[mm] = k
cv2.imwrite(os.path.join(D, "CRAY.png"), np.clip(out, 0, 255).astype(np.uint8))
cv2.imwrite(os.path.join(D, "CRAY_parts.png"), lab)
J2 = json.loads(json.dumps(J))
J2["torso"]["me"] = []
J2["torso"]["five"] = [270, 690]     # the HELLO name sticker on its chest
J2["head"]["top"] = [760, 200]
json.dump(J2, open(os.path.join(D, "CRAY.json"), "w"), indent=1)
cv2.imwrite(os.path.join(D, "CRAY_check.jpg"), cv2.resize(np.clip(out, 0, 255).astype(np.uint8), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
print("ok")
