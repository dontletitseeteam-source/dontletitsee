"""Paint tree forty-one: the generated tree (T_tall) is cut out, stretched a little, and gets two long bark legs in red rubber boots (cairo, round shading).
  python3 paint_tree.py <draft_dir> <out_dir>   -> T41.png (for the img2img blend, 1088x1920) + T41_body/legL/legR masks + tree.json (joints)"""
import json, math, os, sys
import cairocffi as cairo
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CW, CH = 1088, 1920
k_ = lambda c, f: tuple(min(1.0, max(0.0, v * f)) for v in c)
BARK, RED_ = (0.42, 0.27, 0.16), (0.86, 0.09, 0.09)
J = dict(hip=[544, 1180], hipL=[470, 1170], hipR=[618, 1170], kneeL=[452, 1470], kneeR=[636, 1470], face=[544, 560, 74], ground=1868)


def cutout(im):
    """tree on a flat backdrop -> alpha: what differs from the smooth background"""
    h, w = im.shape[:2]
    lab = cv2.cvtColor(im, cv2.COLOR_BGR2LAB).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w - 0.5, yy / h - 0.5
    edge = (xx < 0.10 * w) | (xx > 0.90 * w) | (yy < 0.03 * h)
    B = np.stack([np.ones_like(u), u, v, u * u, v * v, u * v], -1)
    co, *_ = np.linalg.lstsq(B[edge][::9], lab[edge][::9], rcond=None)
    d = np.abs(lab - B @ co)
    dist = d[..., 0] * 0.6 + d[..., 1] * 1.6 + d[..., 2] * 1.6
    m = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
    m[dist > 22] = cv2.GC_PR_FGD
    m[dist > 48] = cv2.GC_FGD
    m[edge & (dist < 30)] = cv2.GC_BGD
    return m, dist


def bark_leg(c, pts, w, seed):
    """a thin bark-covered leg: tube shading, long cracks, two knots, a knee like a burl"""
    r = np.random.default_rng(seed)
    (x0, y0), (x1, y1), (x2, y2) = pts
    c.set_line_cap(cairo.LINE_CAP_ROUND), c.set_line_join(cairo.LINE_JOIN_ROUND)

    def path(dx=0.0):
        c.move_to(x0 + dx, y0), c.curve_to(x0 + dx, y0 + (y1 - y0) * 0.5, x1 + dx, y1 - (y1 - y0) * 0.3, x1 + dx, y1)
        c.curve_to(x1 + dx, y1 + (y2 - y1) * 0.3, x2 + dx, y2 - (y2 - y1) * 0.4, x2 + dx, y2)

    for f, ww, dx in ((0.34, 1.0, 0), (0.70, 0.86, -0.03), (1.0, 0.62, -0.08), (1.28, 0.30, -0.16), (1.5, 0.10, -0.2)):
        path(dx * w), c.set_source_rgb(*k_(BARK, f)), c.set_line_width(w * ww), c.stroke()
    for _ in range(46):
        t = r.uniform(0.02, 0.98)
        y = y0 + (y2 - y0) * t
        u = (y - y0) / (y1 - y0) if y < y1 else (y - y1) / (y2 - y1)
        xc = x0 + (x1 - x0) * u if y < y1 else x1 + (x2 - x1) * u
        dx, L = r.uniform(-0.42, 0.42) * w, r.uniform(18, 70)
        c.move_to(xc + dx, y), c.curve_to(xc + dx + r.uniform(-4, 4), y + L * 0.3, xc + dx + r.uniform(-4, 4), y + L * 0.7, xc + dx + r.uniform(-3, 3), y + L)
        c.set_source_rgba(0.10, 0.06, 0.03, 0.75), c.set_line_width(r.uniform(1.5, 4.0)), c.stroke()
    c.save(), c.translate(x1, y1), c.scale(1.0, 1.15)  # the knee
    g = cairo.RadialGradient(-w * 0.22, -w * 0.25, w * 0.05, 0, 0, w * 0.74)
    for s, f in ((0, 1.6), (0.5, 1.0), (1, 0.36)):
        g.add_color_stop_rgb(s, *k_(BARK, f))
    c.set_source(g), c.arc(0, 0, w * 0.70, 0, 2 * math.pi), c.fill()
    for q, e0, e1 in ((0.12, 0.0, 6.28), (0.26, 0.9, 4.4), (0.40, 2.2, 6.0), (0.52, -0.6, 1.9)):
        c.save(), c.rotate(0.5), c.scale(1.0, 0.72), c.arc(w * 0.06, 0, w * q, e0, e1), c.restore(), c.set_source_rgba(0.12, 0.07, 0.03, 0.75), c.set_line_width(3), c.stroke()
    c.restore()


def boot(c, x, y, w, side):
    """red rubber boot, shaft up to mid-shin, toe pointing outwards; y = the sole"""
    s = side
    hgt, sw, toe = w * 3.1, w * 0.80, w * 2.0
    c.move_to(x - sw, y - hgt)
    c.curve_to(x - sw * 0.95, y - hgt * 0.5, x - sw * 1.05, y - hgt * 0.25, x - sw * 1.0 - (toe - sw if s < 0 else 0), y - w * (0.75 if s < 0 else 0.1))
    if s < 0:
        c.curve_to(x - toe * 1.12, y - w * 0.55, x - toe * 1.10, y - w * 0.02, x - toe * 0.9, y)
    else:
        c.line_to(x - sw, y)
    if s > 0:
        c.line_to(x + toe * 0.9, y), c.curve_to(x + toe * 1.10, y - w * 0.02, x + toe * 1.12, y - w * 0.55, x + sw + (toe - sw), y - w * 0.75)
        c.curve_to(x + sw * 1.05, y - hgt * 0.25, x + sw * 0.95, y - hgt * 0.5, x + sw, y - hgt)
    else:
        c.line_to(x + sw, y), c.curve_to(x + sw * 1.05, y - hgt * 0.25, x + sw * 0.95, y - hgt * 0.5, x + sw, y - hgt)
    c.close_path()
    p = c.copy_path()
    g = cairo.LinearGradient(x - sw * 1.6, 0, x + sw * 1.5, 0)
    for q, f in ((0, 0.55), (0.30, 1.05), (0.42, 1.25), (0.6, 0.95), (1, 0.40)):
        g.add_color_stop_rgb(q, *k_(RED_, f))
    c.set_source(g), c.fill()
    c.save(), c.append_path(p), c.clip()
    c.rectangle(x - toe * 1.3, y - w * 0.22, toe * 2.6, w * 0.3), c.set_source_rgb(0.10, 0.05, 0.05), c.fill()  # sole
    c.move_to(x - sw * 0.42, y - hgt * 0.92), c.curve_to(x - sw * 0.40, y - hgt * 0.6, x - sw * 0.5, y - hgt * 0.4, x - sw * 0.45, y - hgt * 0.3)
    c.set_source_rgba(1, 0.85, 0.82, 0.75), c.set_line_width(w * 0.13), c.set_line_cap(cairo.LINE_CAP_ROUND), c.stroke()
    c.move_to(x + s * toe * 0.35, y - w * 0.72), c.curve_to(x + s * toe * 0.55, y - w * 0.74, x + s * toe * 0.72, y - w * 0.62, x + s * toe * 0.84, y - w * 0.45)
    c.set_source_rgba(1, 0.85, 0.82, 0.70), c.set_line_width(w * 0.12), c.stroke()
    for q in (0.45, 0.55):
        c.move_to(x - sw, y - hgt * q), c.curve_to(x - sw * 0.3, y - hgt * q + 8, x + sw * 0.3, y - hgt * q + 8, x + sw, y - hgt * q), c.set_source_rgba(0.35, 0.0, 0.02, 0.5), c.set_line_width(4), c.stroke()
    c.restore()
    c.save(), c.translate(x, y - hgt), c.scale(1, 0.30), c.arc(0, 0, sw * 1.06, 0, 2 * math.pi), c.restore(), c.set_source_rgb(*k_(RED_, 0.42)), c.fill()  # opening + rim
    c.save(), c.translate(x, y - hgt), c.scale(1, 0.30), c.arc(0, 0, sw * 1.04, 0, 2 * math.pi), c.restore(), c.set_source_rgb(*k_(RED_, 1.15)), c.set_line_width(7), c.stroke()


def layer(fn):
    a = np.zeros((CH, CW, 4), np.uint8)
    sf = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, CW, CH, CW * 4)
    fn(cairo.Context(sf))
    sf.flush()
    return a


def over(bg, q):
    a = q[..., 3:].astype(np.float32) / 255
    return bg * (1 - a) + q[..., :3]


if __name__ == "__main__":
    src, out = sys.argv[1].rstrip("/") + "/", sys.argv[2].rstrip("/") + "/"
    cfg = json.load(open(os.path.join(HERE, "tree_cfg.json")))
    im = cv2.imread(src + "T_tall.png")
    m, dist = cutout(im)
    x0, y0, x1, y1 = [int(v * s) for v, s in zip(cfg["box"], (im.shape[1], im.shape[0]) * 2)]
    keep = np.zeros_like(m)
    keep[y0:y1, x0:x1] = 1
    m[keep == 0] = cv2.GC_BGD
    cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    a = ((m == 1) | (m == 3)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)
    a = (lab == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(1 - a)
    for i in range(1, n):
        if st[i, 4] < 250:
            a[lab == i] = 1
    lo = np.arange(im.shape[0])[:, None] > 0.78 * im.shape[0]  # backdrop seen between the lowest needles: it is blue, the needles are not
    a[lo & (im[..., 0].astype(int) > im[..., 1].astype(int) + 2) & (im[..., 2] < 120)] = 0
    ys, xs = np.where(a)
    bx0, bx1, by0, by1 = xs.min(), xs.max(), ys.min(), ys.max()
    tw, th = cfg["size"]  # on the canvas
    M = np.float32([[tw / (bx1 - bx0), 0, J["hip"][0] - tw / 2 - bx0 * tw / (bx1 - bx0)], [0, th / (by1 - by0), cfg["top"] - by0 * th / (by1 - by0)]])
    body = cv2.warpAffine(im, M, (CW, CH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    al = np.clip(cv2.GaussianBlur(cv2.warpAffine(a.astype(np.float32), M, (CW, CH), flags=cv2.INTER_CUBIC), (0, 0), 1.4), 0, 1)
    al = np.clip((al - 0.35) / 0.5, 0, 1)
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)  # a plain dusk backdrop with snow below
    bg = np.array([120, 84, 58], np.float32) * (1.15 - 0.45 * (yy / CH))[..., None]
    sn = np.clip((yy - 1700) / 90, 0, 1)[..., None]
    bg = bg * (1 - sn) + np.array([214, 190, 178], np.float32) * sn
    shd = np.exp(-(((xx - 544) / 330) ** 2 + ((yy - J["ground"] + 6) / 34) ** 2))[..., None]
    bg *= 1 - 0.5 * shd
    P = bg
    W1 = 46
    for s, sd in ((1, "R"), (-1, "L")):
        hp, kn = J["hip" + sd], J["knee" + sd]
        ft = [kn[0] - s * 6, J["ground"]]
        q = layer(lambda c: (bark_leg(c, [hp, kn, (ft[0], ft[1] - 150)], W1, 3 + s), boot(c, ft[0], ft[1], 62, s)))
        cv2.imwrite(out + f"T41_leg{sd}.png", q)
        P = over(P, q)
        J["foot" + sd] = ft
    sh = np.clip(cv2.GaussianBlur(np.roll(al, 46, 0), (0, 0), 22) - al, 0, 1)[..., None] * 0.55  # the branches throw a shadow on the legs
    P = P * (1 - sh) * (1 - al[..., None]) + body.astype(np.float32) * al[..., None]
    cv2.imwrite(out + "T41.png", np.clip(P, 0, 255).astype(np.uint8))
    cv2.imwrite(out + "T41_body.png", (al * 255).astype(np.uint8))
    r, bulbs = np.random.default_rng(8), []  # the string of lights: zigzag round the cone; switched live by tree.py
    rows = 13
    for i in range(rows):
        y_ = cfg["top"] + th * (0.115 + 0.83 * i / (rows - 1))
        xs_ = np.where(al[int(y_)] > 0.6)[0]
        if len(xs_) < 10:
            continue
        a_, b_ = xs_.min(), xs_.max()
        nb = max(2, int(round((b_ - a_) / 62)))
        for j in range(nb):
            u = (j + 0.5) / nb
            x_ = a_ + (b_ - a_) * u + r.uniform(-6, 6)
            yb = y_ + 34 * math.sin(math.pi * u) + (u - 0.5) * (44 if i % 2 else -44) + r.uniform(-5, 5)
            bulbs.append([round(float(x_), 1), round(float(yb), 1), int(r.integers(0, 5))])
    J["bulbs"] = bulbs
    print(len(bulbs), "bulbs")
    json.dump(J, open(os.path.join(HERE, "tree.json"), "w"))
