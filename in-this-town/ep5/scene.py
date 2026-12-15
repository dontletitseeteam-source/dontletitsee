"""Scenes for In This Town #5: our own snowman painted as a separate LAYER on a generated plate (behind the kid, using the depth map),
so after the img2img blend (localgen.py --hires) the snowman, the kid and the background can move on their own (real 2.5D motion).

  python3 scene.py paint <plates_dir> <depth_dir> <out_dir> [keys]
     -> <key>.png (plate + snowmen, the img2img input), <key>_snow.png (alpha of the snowmen), <key>_kid.png (alpha of the person in front)
Specs live in scenes.json. Coordinates are normalized (0..1) to the picture width/height; radii to the width."""
import json, math, os, sys
import cairocffi as cairo
import cv2
import numpy as np
from paint_snowman import ball, beanie, coal, face, knit, scarf, texture

HERE = os.path.dirname(os.path.abspath(__file__))


def twig_hand(ctx, x0, y0, x1, y1, w, open_=1.0, bend=0.08, elbow=None):
    """one long bare stick arm from (x0,y0) to the hand at (x1,y1) with four crooked twig fingers, palm open"""
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    L = math.hypot(x1 - x0, y1 - y0)
    ang = math.atan2(y1 - y0, x1 - x0)
    if elbow:
        ang = math.atan2(y1 - elbow[1], x1 - elbow[0])
    mx, my = elbow if elbow else (x0 + (x1 - x0) * 0.55 - math.sin(ang) * L * bend, y0 + (y1 - y0) * 0.55 + math.cos(ang) * L * bend)
    for col, ww in (((0.16, 0.10, 0.06), w), ((0.36, 0.24, 0.15), w * 0.55)):
        ctx.set_source_rgb(*col)
        ctx.set_line_width(ww)
        ctx.move_to(x0, y0)
        ctx.line_to(mx, my)
        ctx.line_to(x1, y1)
        ctx.stroke()
        for k, a in enumerate((-0.85, -0.3, 0.2, 0.75)):
            fl = w * (4.2 + (1.2 if k in (1, 2) else 0))
            a2 = ang + a * open_
            kx, ky = x1 + fl * 0.55 * math.cos(a2), y1 + fl * 0.55 * math.sin(a2)
            ctx.set_line_width(ww * 0.55)
            ctx.move_to(x1, y1)
            ctx.line_to(kx, ky)
            ctx.line_to(kx + fl * 0.5 * math.cos(a2 - 0.45), ky + fl * 0.5 * math.sin(a2 - 0.45))
            ctx.stroke()
        bx, by = (x0 + mx) / 2, (y0 + my) / 2
        ctx.set_line_width(ww * 0.5)
        ctx.move_to(bx, by)
        ctx.line_to(bx + w * 2.2 * math.cos(ang - 0.9), by + w * 2.2 * math.sin(ang - 0.9))
        ctx.stroke()


def tower(ctx, w, h, s):
    """a stack of snowballs, optionally leaning: s = {cx, base, height, n, lean, back, tilt, sunx, hat, scarf, arms:[[hx,hy]..], ambient}"""
    n = int(s.get("n", 5))
    base, height = s["base"] * h, s["height"] * h
    cx = s["cx"] * w
    sun = (s.get("sunx", -0.45), -0.55)
    amb = tuple(s.get("ambient", (0.80, 0.86, 0.95)))
    if n <= 3:
        fac, lap = [1.0, 0.74, 0.56][:n], [0.78, 0.80]
    else:
        fac, lap = [1.0 - 0.1 * i for i in range(n)], [0.84] * (n - 1)
    tot = fac[0] + sum(fac[i] + fac[i + 1] * lap[i] for i in range(n - 1)) + fac[-1]
    r0 = height / tot
    rs = [f * r0 for f in fac]
    ys = [base - rs[0]]
    for i in range(1, n):
        ys.append(ys[-1] - rs[i - 1] - rs[i] * lap[i - 1])
    lean = s.get("lean", 0.0) * w
    xs = [cx + lean * ((base - y) / height) ** 2 for y in ys]
    if s.get("shadow", 1):
        ctx.save()
        ctx.translate(cx - sun[0] * r0 * 0.5, base - r0 * 0.04)
        ctx.scale(1, 0.18)
        ctx.arc(0, 0, r0 * 1.25, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(0.30, 0.38, 0.58, 0.40)
        ctx.fill()
    am = max(0, n - 2)
    back = s.get("back", 0)
    arms = s.get("arms", [])
    front = []
    for a in arms:
        ax, ay = a[0] * w, a[1] * h
        side = 1 if ax > xs[am] else -1
        p = (xs[am] + side * rs[am] * 0.75, ys[am] - rs[am] * 0.1, ax, ay, r0 * s.get("armw", 0.085), a[2] if len(a) > 2 else 1.0)
        if len(a) > 3 and a[3]:
            front.append(p)  # in front of the body
        else:
            twig_hand(ctx, *p)
    for i in range(n - 1):
        ball(ctx, xs[i], ys[i], rs[i], sun=sun, ambient=amb)
        if i == am and not back:
            for k in range(3):
                coal(ctx, xs[i], ys[i] - rs[i] * 0.45 + k * rs[i] * 0.42, rs[i] * 0.08)
    hx, hy, hr = xs[-1], ys[-1], rs[-1]
    ball(ctx, hx, hy, hr, sun=sun, ambient=amb)
    tilt = s.get("tilt", 0.0)
    ctx.save()
    ctx.translate(hx, hy)
    ctx.rotate(tilt)
    ctx.translate(-hx, -hy)
    if not back:
        lx, ly = s.get("look", [0.0, 0.0])  # turns the face toward something (shifts it across the ball)
        ctx.save()
        ctx.arc(hx, hy, hr, 0, 2 * math.pi)
        ctx.clip()
        face(ctx, hx + lx * hr, hy + ly * hr, hr * 0.98)
        ctx.restore()
    if s.get("scarf", 1):
        scarf(ctx, hx, hy + hr * 0.93, hr * 1.05)
    if s.get("hat", 1):
        beanie(ctx, hx, hy, hr)
    ctx.restore()
    for p in front:
        twig_hand(ctx, *p)
    return hx / w, hy / h, hr / w


def head(ctx, w, h, s):
    x, y, r = s["cx"] * w, s["cy"] * h, s["r"] * w
    amb = tuple(s.get("ambient", (0.62, 0.70, 0.85)))
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(s.get("tilt", 0.0))
    ctx.translate(-x, -y)
    if s.get("body"):  # the next ball under the head
        ball(ctx, x, y + r * 1.75, r * 1.15, sun=(-0.2, -0.6), ambient=amb)
    ball(ctx, x, y, r, sun=(s.get("sunx", -0.2), -0.6), ambient=amb)
    lx, ly = s.get("look", [0.0, 0.0])
    ctx.save()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.clip()
    face(ctx, x + lx * r, y + ly * r, r * 0.98)
    ctx.restore()
    if s.get("scarf", 0):
        scarf(ctx, x, y + r * 0.93, r * 1.05)
    if s.get("hat", 1):
        beanie(ctx, x, y, r)
    ctx.restore()
    for a in s.get("arms", []):
        twig_hand(ctx, a[0] * w, a[1] * h, a[2] * w, a[3] * h, r * 0.10, a[4] if len(a) > 4 else 1.0)


def paint(key, sp, plates, depthd, out):
    src = sp.get("plate", key)
    im = cv2.imread(f"{plates}/{src}.png")
    if sp.get("flip"):
        im = im[:, ::-1].copy()
    if sp.get("gamma"):  # lift a too-dark night plate
        im = (255 * (im.astype(np.float32) / 255) ** sp["gamma"] * np.array(sp.get("tint", [1, 1, 1]), np.float32)).clip(0, 255).astype(np.uint8)
    for x0, y0, x1, y1, k in sp.get("dim", []):  # switch off windows (boxes), k = what is left of the light
        bx = np.zeros(im.shape[:2], np.float32)
        bx[int(y0 * im.shape[0]):int(y1 * im.shape[0]), int(x0 * im.shape[1]):int(x1 * im.shape[1])] = 1
        warm = np.clip((im[..., 2].astype(np.float32) - im[..., 0] - 20) / 40, 0, 1)
        m_ = cv2.GaussianBlur(cv2.dilate(bx * warm, np.ones((7, 7), np.uint8)), (0, 0), 2)[..., None]
        dark = im.astype(np.float32).mean(2, keepdims=True) * np.array([0.55, 0.42, 0.36], np.float32) * k
        im = (im * (1 - m_) + dark * m_).clip(0, 255).astype(np.uint8)
    cv2.imwrite(f"{out}/{key}_bg.png", im)
    h, w = im.shape[:2]
    layer = np.zeros((h, w, 4), np.uint8)
    surf = cairo.ImageSurface.create_for_data(memoryview(layer.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
    ctx = cairo.Context(surf)
    heads, groups, gi = [], sp.get("groups", []), 0
    for j, s in enumerate(sp.get("towers", [])):
        heads.append([round(v, 3) for v in tower(ctx, w, h, s)])
        if groups and j + 1 == groups[gi]:  # cumulative alpha after each group (a crowd that comes closer in jumps)
            surf.flush()
            cv2.imwrite(f"{out}/{key}_snow{gi}.png", layer[..., 3])
            gi = min(gi + 1, len(groups) - 1)
    for s in sp.get("heads", []):
        head(ctx, w, h, s)
    surf.flush()
    al = layer[..., 3:].astype(np.float32) / 255
    col = layer[..., :3].astype(np.float32) / np.maximum(al, 1e-3)  # un-premultiply
    g = sp.get("grade", [1, 1, 1])
    if sp.get("drain", 0):
        grey = col.mean(2, keepdims=True)
        col = col * (1 - sp["drain"]) + grey * sp["drain"]
    col = texture(np.clip(col, 0, 255), al[..., 0]) * np.array(g, np.float32)
    kid = np.zeros((h, w), np.float32)
    if "near" in sp:  # everything nearer than this depth stays in front of the snowman
        d = cv2.imread(f"{depthd}/{src}.png", 0).astype(np.float32) / 255
        if sp.get("flip"):
            d = d[:, ::-1].copy()
        kid = np.clip((d - sp["near"]) / 0.04 + 0.5, 0, 1)
        x0, y0, x1, y1 = sp.get("kidbox", [0, 0, 1, 1])
        box = np.zeros_like(kid)
        box[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 1
        kid = kid * box
        if "near2" in sp:  # a second, lower threshold inside a box (e.g. the back of the hood)
            t2, x0, y0, x1, y1 = sp["near2"]
            b2 = np.zeros_like(kid)
            b2[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 1
            kid = np.maximum(kid, np.clip((d - t2) / 0.04 + 0.5, 0, 1) * b2)
        kid = cv2.GaussianBlur(kid, (0, 0), 0.8)
    if "glass" in sp:  # only seen through the window panes (bluish / bright pixels inside the box)
        x0, y0, x1, y1 = sp["glass"]
        box = np.zeros((h, w), np.float32)
        box[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = 1
        a = im.astype(np.float32)
        gl = ((a[..., 0] - a[..., 2]) > sp.get("glass_t", 18)) | (a.min(2) > 150)
        if sp.get("glass_mode") == "day":  # pale snow and sky, not the orange wood
            hs = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
            gl = (hs[..., 2] > 60) & ~((hs[..., 0] > 4) & (hs[..., 0] < 28) & (hs[..., 1] > sp.get("glass_t", 60)))
        gl = cv2.morphologyEx(gl.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(np.float32)
        al = al * cv2.GaussianBlur(box * gl, (0, 0), 1.2)[..., None]
    al = al * (1 - kid[..., None])
    res = im * (1 - al) + col * al
    if sp.get("reach"):  # an arm that reaches in front of the person (own layer, so it can move)
        l2 = np.zeros((h, w, 4), np.uint8)
        sf2 = cairo.ImageSurface.create_for_data(memoryview(l2.reshape(-1)), cairo.FORMAT_ARGB32, w, h, w * 4)
        c2 = cairo.Context(sf2)
        for a in sp["reach"]:
            twig_hand(c2, a[0] * w, a[1] * h, a[4] * w, a[5] * h, a[6] * w, a[7], elbow=(a[2] * w, a[3] * h))  # shoulder, elbow, hand, width, open
        sf2.flush()
        a2 = l2[..., 3:].astype(np.float32) / 255
        c_2 = l2[..., :3].astype(np.float32) / np.maximum(a2, 1e-3) * np.array(g, np.float32)
        sh = cv2.GaussianBlur(np.roll(a2[..., 0], (int(h * .006), int(w * .012)), (0, 1)), (0, 0), w * .006)[..., None] * 0.35
        res = res * (1 - sh)
        res = res * (1 - a2) + c_2 * a2
        cv2.imwrite(f"{out}/{key}_reach.png", (a2[..., 0] * 255).astype(np.uint8))
    cv2.imwrite(f"{out}/{key}.png", np.clip(res, 0, 255).astype(np.uint8))
    cv2.imwrite(f"{out}/{key}_snow.png", (al[..., 0] * 255).astype(np.uint8))
    cv2.imwrite(f"{out}/{key}_kid.png", (kid * 255).astype(np.uint8))
    if heads:
        print(key, "heads", heads)


if __name__ == "__main__":
    plates, depthd, out = sys.argv[2:5]
    os.makedirs(out, exist_ok=True)
    spec = json.load(open(os.path.join(HERE, "scenes.json")))
    only = sys.argv[5].split(",") if len(sys.argv) > 5 else None
    for k, sp in spec.items():
        if only and k not in only:
            continue
        if os.path.exists(f"{plates}/{sp.get('plate', k)}.png"):
            paint(k, sp, plates, depthd, out)
