"""Small repairs on the generated plates (clone/paint), run once: python3 fix_plates.py <plates_dir>
W_int: the model put a second little face under the hood -> cloned out with the night sky. N_no: a would-be logo on the hoodie -> cloned out.
D_trail: the closed front door becomes an open one, dark inside, with a tall shape in a red hat just visible in the hallway."""
import sys
import cairocffi as cairo
import cv2
import numpy as np
from paint_snowman import ball, beanie, face, scarf
P = sys.argv[1].rstrip("/") + "/"


def clone(im, poly, dx, dy, feather=2.0):
    m = np.zeros(im.shape[:2], np.float32)
    cv2.fillPoly(m, [np.array(poly, np.int32)], 1)
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)), (0, 0), feather)[..., None]
    src = np.roll(im, (dy, dx), (0, 1)).astype(np.float32)
    return (im * (1 - m) + src * m).astype(np.uint8)


def once(name, fn):
    raw = cv2.imread(P + name + "_raw.png")
    if raw is None:
        raw = cv2.imread(P + name + ".png")
        cv2.imwrite(P + name + "_raw.png", raw)
    cv2.imwrite(P + name + ".png", fn(raw))


def wint(im):
    h, w = im.shape[:2]
    q = lambda x, y: (x / 2 + int(.25 * w), y / 2 + int(.25 * h))
    face_ = [q(*p) for p in ((118, 560), (178, 512), (186, 600), (212, 700), (238, 808), (226, 842), (186, 785), (150, 705), (146, 655), (158, 612), (126, 588))]
    return clone(im, face_, 52, -6, 1.6)


def nno(im):
    m = np.zeros(im.shape[:2], np.uint8)
    b = im[735:830, 412:494].astype(int)
    m[735:830, 412:494] = (b[..., 0] > 95).astype(np.uint8)  # the pale mark on the red cloth
    return cv2.inpaint(im, cv2.dilate(m, np.ones((9, 9), np.uint8)), 7, cv2.INPAINT_TELEA)


def door(im):
    x0, y0, x1, y1 = 387, 283, 469, 513
    S = 6
    w, h = (x1 - x0) * S, (y1 - y0) * S
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0, 0.03, 0.025, 0.03), g.add_color_stop_rgb(1, 0.10, 0.07, 0.06)
    c.set_source(g), c.paint()
    r = w * 0.26  # something tall, far back in the hallway
    cx, cy = w * 0.60, h * 0.30
    ball(c, cx, cy + r * 3.6, r * 1.35), ball(c, cx, cy + r * 1.7, r * 1.15), ball(c, cx, cy, r)
    face(c, cx, cy, r), scarf(c, cx, cy + r * 0.93, r * 1.05), beanie(c, cx, cy, r)
    c.set_source_rgba(0.03, 0.025, 0.04, 0.84), c.paint()
    c.move_to(0, 0), c.line_to(w * 0.30, h * 0.035), c.line_to(w * 0.30, h * 0.955), c.line_to(0, h), c.close_path()  # the door, swung inward
    g = cairo.LinearGradient(0, 0, w * 0.3, 0)
    g.add_color_stop_rgb(0, 0.38, 0.07, 0.09), g.add_color_stop_rgb(1, 0.22, 0.035, 0.05)
    c.set_source(g), c.fill()
    for a, b in ((0.08, 0.44), (0.52, 0.90)):  # its panels
        c.move_to(w * .06, h * a), c.line_to(w * .24, h * (a + .015)), c.line_to(w * .24, h * (b - .015)), c.line_to(w * .06, h * b), c.close_path()
        c.set_source_rgba(0, 0, 0, 0.35), c.set_line_width(5), c.stroke()
    rng = np.random.default_rng(4)  # snow dragged over the threshold
    for _ in range(60):
        c.arc(rng.uniform(w * .25, w), h - abs(rng.normal(0, h * .018)), rng.uniform(6, 26), 0, 6.3)
        c.set_source_rgba(0.86, 0.90, 0.97, 0.9), c.fill()
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(h, w, 4)[..., :3].astype(np.float32)
    a = cv2.resize(a, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    out = im.astype(np.float32)
    m = np.zeros(im.shape[:2], np.float32)
    m[y0:y1, x0:x1] = 1
    m = cv2.GaussianBlur(m, (0, 0), 0.8)[..., None]
    full = out.copy()
    full[y0:y1, x0:x1] = a + np.random.default_rng(1).normal(0, 2, a.shape)
    cv2.imwrite(P + "door_hi.png", np.frombuffer(surf.get_data(), np.uint8).reshape(h, w, 4)[..., :3])
    return np.clip(out * (1 - m) + full * m, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    once("W_int", wint), once("D_trail", door), once("N_no", nno)
