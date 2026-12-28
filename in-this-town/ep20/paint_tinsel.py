"""Paint OUR thing for In This Town #20, THE EXTRA SECOND, in parts laid out exactly like #18's balloon sheet (BAL.json geometry), so balloon.py's
puppet moves it. Our own design: a far-too-tall party guest made of shaggy HOT-MAGENTA tinsel garland: a tinsel torso, long tinsel arms and legs, long
tinsel fingers, a round tinsel head (its face is drawn live in tinsel.py: gold star party glasses with glowing eyes, a paper party blower for a mouth),
the black-and-gold party hat. A saturated colour the warm living room does not have (12-29 review). Not any known character.
Painted strand by strand from a dome normal per part (no img2img blend: shapes stay exact).
  python3 paint_tinsel.py <img_dir>   (reads BAL_parts.png + BAL.json + BAL_paint.png, writes TIN.png, TIN_parts.png, TIN.json)"""
import json, math, os, sys
import cairocffi as cairo
import cv2
import numpy as np

D = sys.argv[1]
lab0 = cv2.imread(os.path.join(D, "BAL_parts.png"), 0)
paint0 = cv2.imread(os.path.join(D, "BAL_paint.png"))
J = json.load(open(os.path.join(D, "BAL.json")))
Hp, Wp = lab0.shape
rng = np.random.default_rng(20)
BG = np.array((118, 112, 108), np.float32)
out = np.zeros((Hp, Wp, 3), np.float32) + BG
lab = np.zeros((Hp, Wp), np.uint8)
L = np.array([-0.45, -0.62, 0.64])
L /= np.linalg.norm(L)
# hot magenta / pink tinsel (RGB), a few lighter and deeper strands, rare gold glints
PAL = [(1.00, 0.10, 0.62), (0.95, 0.05, 0.55), (1.00, 0.30, 0.72), (0.85, 0.02, 0.45), (1.00, 0.45, 0.80)]


def dome(m):
    """normals of a soft dome over a part mask (distance transform)"""
    d = cv2.distanceTransform((m > 0).astype(np.uint8), cv2.DIST_L2, 5).astype(np.float32)
    R = max(4.0, float(np.percentile(d[m > 0], 99)))
    h = np.sqrt(np.clip(1 - (1 - np.clip(d / R, 0, 1)) ** 2, 0, 1)) * R
    h = cv2.GaussianBlur(h, (0, 0), 3)
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n


def tinsel(k, dens=0.085, length=(16, 34), hang=0.75, lw=(1.6, 2.6), grow=10):
    """fill part k with tinsel strands rooted inside it; returns the strands' alpha"""
    m = (lab0 == k).astype(np.uint8)
    if m.sum() == 0:
        return
    n = dome(m)
    shade = np.clip(0.32 + 0.68 * np.clip((n * L).sum(2), 0, 1), 0, 1.15)
    rim = np.clip(1 - n[..., 2], 0, 1) ** 2
    ys, xs = np.nonzero(cv2.erode(m, np.ones((5, 5), np.uint8)))
    N = int(len(xs) * dens)
    idx = rng.choice(len(xs), N, replace=True)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)
    c = cairo.Context(s)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    # strands drawn back to front: the lower half of the dome first so the lit top lies over it
    order = np.argsort(n[ys[idx], xs[idx], 2] + rng.random(N) * 0.4)
    for j in idx[order]:
        x, y = float(xs[j]), float(ys[j])
        nx, ny = n[ys[j], xs[j], 0], n[ys[j], xs[j], 1]
        # strands point outward along the surface, drooping down
        ang = math.atan2(ny + hang, nx) + rng.normal(0, 0.45)
        Ls = rng.uniform(*length) * (0.6 + 0.8 * (1 - n[ys[j], xs[j], 2]))
        col = PAL[rng.integers(len(PAL))]
        b = float(shade[ys[j], xs[j]]) * rng.uniform(0.72, 1.12)
        spark = rng.random() < 0.06
        if rng.random() < 0.015:
            col = (1.0, 0.80, 0.25)   # a stray gold strand
        r, g, bl = [min(1.0, v * b) for v in col]
        if spark:
            r, g, bl = 1.0, min(1.0, 0.75 + 0.25 * g), min(1.0, 0.85 + 0.15 * bl)
        rr = rim[ys[j], xs[j]] * 0.35
        c.set_source_rgba(min(1, r + rr * 0.3), min(1, g + rr * 0.5), min(1, bl + rr * 0.7), 1.0)
        c.set_line_width(rng.uniform(*lw))
        x1, y1 = x + Ls * math.cos(ang), y + Ls * math.sin(ang)
        cx_, cy_ = (x + x1) / 2 + rng.normal(0, 3), (y + y1) / 2 + rng.normal(0, 3)
        c.move_to(x, y), c.curve_to(cx_, cy_, cx_, cy_, x1, y1), c.stroke()
    s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(Hp, s.get_stride() // 4, 4)[:, :Wp].astype(np.float32)
    al = a[..., 3:] / 255
    core = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2)[..., None] * 0.9
    # a deep magenta core under the strands so it never reads as see-through
    base = np.array((0.30, 0.02, 0.42), np.float32)[::-1] * 255 * shade[..., None]
    global out
    base = np.array((110, 8, 150), np.float32)   # BGR deep magenta
    out = out * (1 - core) + base * shade[..., None] * core
    out = out * (1 - al) + a[..., :3]
    grown = cv2.dilate(m, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8))
    lab[(np.maximum(al[..., 0], core[..., 0]) > 0.35) & (grown > 0)] = k


for k, dens, ln, hang, gr in ((1, 0.060, (18, 40), 0.8, 26), (2, 0.070, (14, 30), 0.6, 22), (3, 0.075, (14, 28), 0.5, 18),
                              (4, 0.080, (10, 20), 0.3, 12), (5, 0.070, (10, 22), 0.4, 14)):
    tinsel(k, dens, ln, hang, grow=gr)
    print("part", k, flush=True)
# the hat and the two props stay as #18 painted them
for k in (6, 7, 8):
    m = lab0 == k
    out[m] = paint0[m]
    lab[m] = k
cv2.imwrite(os.path.join(D, "TIN.png"), np.clip(out, 0, 255).astype(np.uint8))
cv2.imwrite(os.path.join(D, "TIN_parts.png"), lab)
J2 = json.loads(json.dumps(J))
J2["torso"]["me"] = []
json.dump(J2, open(os.path.join(D, "TIN.json"), "w"), indent=1)
cv2.imwrite(os.path.join(D, "TIN_check.jpg"), cv2.resize(np.clip(out, 0, 255).astype(np.uint8), None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
print("ok")
