"""Paint OUR thing for In This Town #24, THE ELEVENTH STRING, in parts laid out like #18's balloon sheet (BAL.json geometry), so balloon.py's
puppet skeleton moves it. Our own design: a far-too-tall somebody wound head to foot in old-fashioned Christmas light strings: dark green wire wound
round and round a body you never see (charcoal-black in the gaps between the strings: "you can't see what they're wrapped around"), big cone
bulbs every few centimetres in the classic cycle red, green, blue, amber, pink (the order real strings repeat), each bulb glass-shaded with a hot
core and a glint. A saturated, many-coloured body that reads at a glance as "a person made of Christmas lights", and a colour the snowy yard does not
have (12-29 / 12-30 rule). Painted string by string in cairo from a dome normal per part (no img2img blend). Its face (two big globe bulbs for
eyes, a grin of small white bulbs) is drawn live in lights.py. Not any known character or product.

Also writes a GLOW twin (LITESG): the same bulbs only, brighter and a little larger, on black, in the same layout. show.py draws the twin in the same
pose over black and adds it (with a screen-space bloom) so the thing can glow in the dark, twinkle, or go out in a wave.
  python3 paint_lights.py <img_dir>   (reads BAL_parts.png + BAL.json + BAL_paint.png; writes LITES.png/_parts.png/.json, LITESG.*, LITES_check.jpg)"""
import json, math, os, shutil, sys
import cairocffi as cairo
import cv2
import numpy as np

D = sys.argv[1]
lab0 = cv2.imread(os.path.join(D, "BAL_parts.png"), 0)
paint0 = cv2.imread(os.path.join(D, "BAL_paint.png"))
J = json.load(open(os.path.join(D, "BAL.json")))
Hp, Wp = lab0.shape
rng = np.random.default_rng(24)
BG = np.array((118, 112, 108), np.float32)
out = np.zeros((Hp, Wp, 3), np.float32) + BG
glow = np.zeros((Hp, Wp, 3), np.float32)
lab = np.zeros((Hp, Wp), np.uint8)
L = np.array([-0.45, -0.62, 0.64])
L /= np.linalg.norm(L)
# the classic cycle of an old light string (RGB)
CYC = [(1.00, 0.10, 0.08), (0.08, 0.92, 0.22), (0.12, 0.38, 1.00), (1.00, 0.70, 0.06), (1.00, 0.18, 0.62)]
WIRE = (0.07, 0.20, 0.08)
BODY = (0.055, 0.06, 0.07)


def cmask(fn):
    s = cairo.ImageSurface(cairo.FORMAT_A8, Wp, Hp)
    c = cairo.Context(s)
    fn(c)
    c.fill()
    s.flush()
    return (np.frombuffer(s.get_data(), np.uint8).reshape(Hp, s.get_stride())[:, :Wp] > 127).astype(np.uint8)


def torso_path(c):
    """a long, stooped trunk: wide bony shoulders, a narrow waist, hips"""
    c.move_to(140, 505)
    c.line_to(400, 505)
    c.curve_to(445, 505, 462, 540, 458, 595)
    c.curve_to(452, 700, 396, 790, 376, 870)
    c.curve_to(370, 920, 394, 950, 394, 985)
    c.curve_to(330, 1000, 210, 1000, 146, 985)
    c.curve_to(146, 950, 170, 920, 164, 870)
    c.curve_to(144, 790, 88, 700, 82, 595)
    c.curve_to(78, 540, 95, 505, 140, 505)
    c.close_path()


def head_path(c):
    """a big round head, a little taller than wide"""
    c.save(), c.translate(760, 350), c.scale(160, 190)
    c.move_to(0, -1)
    c.curve_to(0.60, -1, 1.0, -0.60, 1.0, -0.02)
    c.curve_to(1.0, 0.58, 0.60, 1.0, 0.0, 1.0)
    c.curve_to(-0.60, 1.0, -1.0, 0.58, -1.0, -0.02)
    c.curve_to(-1.0, -0.60, -0.60, -1, 0, -1)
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


def bulb(c, x, y, ang, sz, col, g=None):
    """one cone bulb hanging from the wire at (x, y), pointing along ang (0 = straight down), sz = its length: a green socket, the glass cone
    shaded from a hot core to a deep rim, a glint. g = the glow context (a brighter, larger core only)"""
    r, gg, b = col
    c.save(), c.translate(x, y), c.rotate(ang)
    w = sz * 0.36
    c.new_path(), c.rectangle(-w * 0.62, -sz * 0.08, w * 1.24, sz * 0.30)        # the socket
    c.set_source_rgba(WIRE[0] * 1.4, WIRE[1] * 1.4, WIRE[2] * 1.4, 1), c.fill()
    c.new_path(), c.rectangle(-w * 0.62, -sz * 0.08, w * 0.35, sz * 0.30), c.set_source_rgba(1, 1, 1, 0.10), c.fill()
    c.new_path()                                                                   # the glass: a rounded cone, fat end at the socket
    c.move_to(-w, sz * 0.22)
    c.curve_to(-w * 1.05, sz * 0.55, -w * 0.45, sz * 0.92, 0, sz * 1.02)
    c.curve_to(w * 0.45, sz * 0.92, w * 1.05, sz * 0.55, w, sz * 0.22)
    c.close_path()
    gr = cairo.RadialGradient(-w * 0.15, sz * 0.52, sz * 0.03, 0, sz * 0.55, sz * 0.62)
    gr.add_color_stop_rgba(0, min(1, r * 0.35 + 0.75), min(1, gg * 0.35 + 0.72), min(1, b * 0.35 + 0.70), 1)
    gr.add_color_stop_rgba(0.35, min(1, r * 1.0 + 0.12), min(1, gg * 1.0 + 0.12), min(1, b * 1.0 + 0.12), 1)
    gr.add_color_stop_rgba(1, r * 0.55, gg * 0.55, b * 0.55, 1)
    c.set_source(gr), c.fill_preserve()
    c.set_source_rgba(r * 0.30, gg * 0.30, b * 0.30, 0.8), c.set_line_width(max(1.0, sz * 0.05)), c.stroke()
    c.new_path(), c.arc(-w * 0.42, sz * 0.40, sz * 0.09, 0, 2 * math.pi), c.set_source_rgba(1, 1, 1, 0.85), c.fill()   # glint
    c.restore()
    if g is not None:
        g.save(), g.translate(x, y), g.rotate(ang)
        gr2 = cairo.RadialGradient(0, sz * 0.55, 0, 0, sz * 0.55, sz * 0.62)
        gr2.add_color_stop_rgba(0, min(1, r * 0.5 + 0.6), min(1, gg * 0.5 + 0.6), min(1, b * 0.5 + 0.6), 1)
        gr2.add_color_stop_rgba(0.55, r, gg, b, 1)
        gr2.add_color_stop_rgba(1, r, gg, b, 0)
        g.new_path(), g.arc(0, sz * 0.55, sz * 0.62, 0, 2 * math.pi), g.set_source(gr2), g.fill()
        g.restore()


def wire(c, pts, lw):
    """a twisted two-strand wire along pts"""
    for k, (dl, a_) in enumerate(((0, 1.0), (lw * 0.28, 0.0))):
        c.new_path()
        for j, (x, y) in enumerate(pts):
            (c.line_to if j else c.move_to)(x, y + (dl * math.sin(j * 1.7) if k else 0))
        if k == 0:
            c.set_source_rgba(0, 0, 0, 0.45), c.set_line_width(lw * 1.7), c.stroke_preserve()
            c.set_source_rgba(*WIRE, 1), c.set_line_width(lw), c.stroke()
        else:
            c.set_source_rgba(WIRE[0] * 2.4, WIRE[1] * 2.4, WIRE[2] * 2.4, 0.55), c.set_line_width(lw * 0.35), c.stroke()


def part(k, step, sp, sz, lw, tiltsd=0.05, sag=6.0, grow=6, clip=None, phase=0):
    """light strings wound over the part mask, one every `step` px (rows), a bulb every `sp` px along each, bulbs `sz` long"""
    global out, glow
    m = MASK[k]
    n = dome(m)
    shade = np.clip(0.42 + 0.72 * np.clip((n * L).sum(2), 0, 1), 0, 1.15)
    rim = np.clip(1 - n[..., 2], 0, 1) ** 1.5
    ys, xs = np.nonzero(m)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    # the body underneath: nearly black, shaded
    base = np.zeros((Hp, Wp, 3), np.float32) + np.array(BODY[::-1], np.float32) * 255
    base = base * (0.6 + 0.8 * shade[..., None])
    sw_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)     # wires
    sb_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)     # bulbs
    sg_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, Wp, Hp)     # glow twin
    cw, cb, cg = cairo.Context(sw_), cairo.Context(sb_), cairo.Context(sg_)
    for c in (cw, cb, cg):
        c.set_line_join(cairo.LINE_JOIN_ROUND), c.set_line_cap(cairo.LINE_CAP_ROUND)
    rows, yy = [], y0 - step * 0.2
    while yy < y1 + step * 0.6:
        rows.append(yy)
        yy += step * rng.uniform(0.92, 1.06)
    nb = 0
    dm = cv2.dilate(m, np.ones((9, 9), np.uint8))
    for ri, y in enumerate(rows):
        cx, hw = (x0 + x1) / 2, max(1.0, (x1 - x0) / 2 + 30)
        tilt, sg = rng.normal(0, tiltsd), sag * rng.uniform(0.6, 1.3)
        yc = lambda x: y + tilt * (x - cx) + sg * (1 - ((x - cx) / hw) ** 2)
        xs_ = np.linspace(x0 - 30, x1 + 30, 40)
        wire(cw, [(x, yc(x)) for x in xs_], lw)
        off = rng.uniform(0, sp)
        j = 0
        x = x0 - 30 + off
        while x < x1 + 30:
            yb = yc(x)
            if 0 <= int(yb) < Hp and 0 <= int(x) < Wp and dm[int(yb), int(x)]:
                col = CYC[(ri * 2 + j + phase) % len(CYC)]
                a = (0.42 if j % 2 else -0.42) + rng.normal(0, 0.12)
                bulb(cb, x, yb, a, sz * rng.uniform(0.92, 1.08), col, cg)
                nb += 1
            j += 1
            x += sp * rng.uniform(0.9, 1.1)
    aw, ab, ag = surf(sw_), surf(sb_), surf(sg_)
    aw[..., :3] *= (shade * (1 - 0.25 * rim))[..., None]
    ab[..., :3] *= np.clip(0.80 + 0.25 * shade, 0, 1.05)[..., None]
    if clip is not None:
        cm = cv2.GaussianBlur(cv2.dilate((lab0 == k).astype(np.uint8), np.ones((2 * clip + 1,) * 2, np.uint8)).astype(np.float32), (0, 0), 1.0)
    else:
        cm = cv2.GaussianBlur(cv2.dilate(m, np.ones((2 * grow + 1,) * 2, np.uint8)).astype(np.float32), (0, 0), 1.0)
    bm = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2)[..., None]
    out = out * (1 - bm) + base * bm
    for a in (aw, ab):
        a *= cm[..., None]
        al = a[..., 3:] / 255
        out = out * (1 - al) + a[..., :3]
    ag *= cm[..., None]
    glow = np.maximum(glow, ag[..., :3])
    lab[((bm[..., 0] > 0.5) | ((ab[..., 3] + aw[..., 3]) > 140)) & (cv2.dilate(m, np.ones((2 * grow + 3,) * 2, np.uint8)) > 0)] = k
    print("part", k, "strings", len(rows), "bulbs", nb, flush=True)


part(1, 30, 27, 30, 5.0, sag=10, phase=0)                  # torso
part(2, 30, 27, 30, 5.0, sag=14, phase=2)                  # head
part(3, 24, 22, 24, 4.0, tiltsd=0.08, sag=3, grow=4, phase=1)   # limb segment: tight coils round the bone
part(4, 22, 20, 21, 3.6, tiltsd=0.10, sag=2, clip=3, phase=3)   # hand: wound fingers
part(5, 22, 20, 22, 3.6, tiltsd=0.05, sag=2, grow=3, phase=4)   # foot
for k in (6, 7, 8):   # the party balloons and hat stay as #18 painted them (unused)
    mm = lab0 == k
    out[mm] = paint0[mm]
    lab[mm] = k
cv2.imwrite(os.path.join(D, "LITES.png"), np.clip(out, 0, 255).astype(np.uint8))
cv2.imwrite(os.path.join(D, "LITES_parts.png"), lab)
gb = np.clip(glow, 0, 255).astype(np.uint8)
for k in (6, 7, 8):
    gb[lab == k] = 0
cv2.imwrite(os.path.join(D, "LITESG.png"), gb)
cv2.imwrite(os.path.join(D, "LITESG_parts.png"), lab)
J2 = json.loads(json.dumps(J))
J2["torso"]["me"] = []
J2["head"]["top"] = [760, 160]
J2["head"]["eyes"] = [[692, 318], [828, 318]]
J2["head"]["mouth"] = [760, 440]
for st in ("LITES", "LITESG"):
    json.dump(J2, open(os.path.join(D, st + ".json"), "w"), indent=1)
chk = np.hstack([np.clip(out, 0, 255), np.clip(glow, 0, 255)]).astype(np.uint8)
cv2.imwrite(os.path.join(D, "LITES_check.jpg"), cv2.resize(chk, None, fx=0.4, fy=0.4, interpolation=cv2.INTER_AREA))
print("ok")
