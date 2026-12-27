"""SPARE TECHNIQUE (built 2026-12-28 for a #19 that another creator session queued first; not posted). A puppet: a far-too-tall party guest in a black tailcoat (#16's painted and blended body, its platter and stem cut
off, the bow tie turned gold, a gold sash written in code) whose head is a MIRROR BALL rendered live, tile by tile:
- every mirror tile is flat-shaded from its own normal (the room's lamps and windows reflected, random tiles flash = it glitters),
  dark grout between the tiles, a soft rim;
- its face is made of MISSING tiles: angry eyes with white pin pupils and an ear-to-ear grin that can open (mouth 0..1);
- face="10".."0","-1" turns the tiles into a dot-matrix countdown (dark holes in a lit room, glowing red in the dark);
- kid > 0 puts the kid's face in every mirror;
- yaw / pitch / roll turn the head (the face follows), spots() throws the ball's light dots around the room.
Not any known character.
Use: copy it into an episode folder next to guest.py, tree.py, sweep.py and img/GUEST* (from ep16 or ep19); Disco(img_dir, kidface=crop).draw(...)."""
import json, math, os
import cairocffi as cairo
import cv2
import numpy as np
from tree import affine
from sweep import crop, paste4, comp
from guest import Guest

W, H = 1080, 1920
NLAT, NLON = 23, 46
DLAT = math.pi / NLAT
FONT = {
    "0": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "-": ["000", "000", "000", "111", "000", "000", "000"],
}
_RNG = np.random.default_rng(19)
TR = _RNG.random((NLAT, 64)).astype(np.float32)        # each tile's own silver
TP = _RNG.random((NLAT, 64)).astype(np.float32) * 6.283  # each tile's flash phase
TF = (_RNG.random((NLAT, 64)) > 0.78).astype(np.float32)  # tiles that flash
NB = np.array([max(4, int(round(NLON * math.cos(-math.pi / 2 + (b + 0.5) * DLAT)))) for b in range(NLAT)])


def face_tiles(face, eyes=1.0, mouth=0.0):
    """{(row, col): kind} in head-frame tiles; row 0 = the band on the equator (+ = up), col 0 = the front; kind 1 = hole, 2 = mouth inside"""
    T = {}
    if face == "grin":
        for sg in (-1, 1):
            rows = [1, 2, 3] if eyes > 0.66 else [1, 2] if eyes > 0.33 else [1]
            for r in rows:
                for c in (2, 3, 4):
                    if r == 3 and c == 2:
                        continue   # angry: the inner top corner stays
                    T[(r, sg * c)] = 1
            T[(4, sg * 4)] = 1 if eyes > 0.66 else 0   # the brow's outer end
        for c in range(-6, 7):
            base = -3 if abs(c) <= 3 else -2 if abs(c) <= 5 else -1
            T[(base, c)] = 1
            if abs(c) <= 5 and mouth < 0.2:
                T[(base - 1, c)] = 1 if c % 2 else 0   # a row of gaps: teeth
            for k in range(1, 1 + int(round(mouth * 4))):
                T[(base - k, c)] = 2 if abs(c) < 6 - k // 2 else 1
        return {k: v for k, v in T.items() if v}
    # digits
    glyphs = [FONT[ch] for ch in face if ch in FONT]
    wid = sum(len(g[0]) for g in glyphs) + len(glyphs) - 1
    c0 = -(wid // 2)
    for g in glyphs:
        for i, row in enumerate(g):
            for j, ch in enumerate(row):
                if ch == "1":
                    T[(3 - i, c0 + j)] = 1
        c0 += len(g[0]) + 1
    return T


def rot(yaw, pitch, roll):
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], np.float32)
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]], np.float32)
    Rz = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]], np.float32)
    return Rz @ Ry @ Rx   # head frame -> view


def ball(L, cx, cy, R, t=0.0, yaw=0.0, pitch=0.0, roll=0.0, face="grin", eyes=1.0, mouth=0.0, glow=0.0, kid=0.0, kidtex=None, env="room", G=None,
         sparkle=1.0, out=None):
    """the mirror ball into the premultiplied layer L. env 'room' = warm lamps + window; 'night' = dark with a few cold glints.
    glow > 0: the face/digit tiles light up red (emissive) instead of being dark holes."""
    x0, x1, y0, y1 = int(max(0, cx - R - 2)), int(min(W, cx + R + 3)), int(max(0, cy - R - 2)), int(min(H, cy + R + 3))
    if x1 <= x0 or y1 <= y0 or R < 3:
        return
    yy_, xx_ = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    nx, ny = (xx_ - cx) / R, (yy_ - cy) / R
    r2 = nx * nx + ny * ny
    ins = r2 < 1.0
    if not ins.any():
        return
    nz = np.sqrt(np.clip(1 - r2, 0, 1))
    Rm = rot(yaw, pitch, roll)
    V = np.stack([nx, -ny, nz], -1)            # view space, y up
    Hh = V @ Rm                                  # head frame (Rm is orthonormal: inverse = transpose)
    lat = np.arcsin(np.clip(Hh[..., 1], -1, 1))
    lon = np.arctan2(Hh[..., 0], Hh[..., 2])
    b = np.clip(((lat + math.pi / 2) / DLAT).astype(np.int32), 0, NLAT - 1)
    nb = NB[b]
    dlon = 2 * math.pi / nb
    cf = lon / dlon + 0.5
    c = np.floor(cf).astype(np.int32)
    u = cf - c
    v = (lat + math.pi / 2) / DLAT - b
    latc = -math.pi / 2 + (b + 0.5) * DLAT
    lonc = c * dlon
    # the tile's own flat normal, back in view space
    tn = np.stack([np.cos(latc) * np.sin(lonc), np.sin(latc), np.cos(latc) * np.cos(lonc)], -1) @ Rm.T
    tz = np.clip(tn[..., 2], 0, 1)
    rx, ry, rz = 2 * tz * tn[..., 0], 2 * tz * tn[..., 1], 2 * tz * tn[..., 2] - 1   # reflected view ray
    ci = np.mod(c, nb) % 64
    rnd, ph, fl = TR[b, ci], TP[b, ci], TF[b, ci]
    if env == "room":
        base = 0.30 + 0.30 * rnd
        lamp = np.clip(-0.55 * rx + 0.55 * ry + 0.62 * rz, 0, 1) ** 30 * 1.6
        win = np.clip(0.62 * rx + 0.30 * ry + 0.72 * rz, 0, 1) ** 14 * 0.9
        up = np.clip(ry, 0, 1) * 0.35
        floor = np.clip(-ry, 0, 1)
        col = np.stack([base + 0.05 * floor + lamp * 0.55 + win * 1.0 + up * 0.9, base + 0.10 * floor + lamp * 0.82 + win * 0.95 + up * 0.85,
                        base + 0.30 * floor + lamp * 1.00 + win * 0.85 + up * 0.80], -1)   # BGR: warm lamp, cool window, red rug below
    else:
        base = 0.08 + 0.10 * rnd
        glint = np.clip(0.3 * rx + 0.5 * ry + 0.81 * rz, 0, 1) ** 40 * 1.3
        col = np.stack([base * 1.5 + glint * 1.0, base * 1.2 + glint * 0.95, base + glint * 0.85], -1)
    lam = 0.55 + 0.45 * np.clip(-0.35 * tn[..., 0] + 0.45 * tn[..., 1] + 0.82 * tn[..., 2], 0, 1)
    flash = fl * np.clip(np.sin(t * 2.3 + ph), 0, 1) ** 12 * 1.4 * sparkle
    col = col * lam[..., None] + flash[..., None] * np.array([0.95, 0.97, 1.0], np.float32)
    if kid > 0 and kidtex is not None:
        th, tw = kidtex.shape[:2]
        ki = kidtex[np.clip((1 - v) * th, 0, th - 1).astype(np.int32), np.clip(u * tw, 0, tw - 1).astype(np.int32)]
        col = col * (1 - kid * 0.75) + (ki[..., None] * np.array([0.92, 0.95, 1.0], np.float32)) * kid * (0.5 + 0.6 * lam[..., None])
    # grout
    gw = max(0.05, 1.1 / max(1.0, R * DLAT))
    gr = ((u < gw) | (u > 1 - gw) | (v < gw) | (v > 1 - gw)).astype(np.float32)
    col = col * (1 - 0.72 * gr[..., None])
    # the face: missing tiles (or lit ones)
    ft = face_tiles(face, eyes, mouth) if face else {}
    if ft:
        row = b - NLAT // 2
        key = np.full(b.shape, 0, np.int32)
        for (r_, c_), kd in ft.items():
            key[(row == r_) & (c == c_)] = kd
        hole = (key > 0) & (tn[..., 2] > 0.05)
        if glow > 0:
            em = np.array([0.20, 0.25, 1.15], np.float32) * glow + np.array([0.8, 0.8, 0.8], np.float32) * glow * 0.35
            col = np.where(hole[..., None], col * (1 - glow) + em * (1 - 0.5 * gr[..., None]), col)
        else:
            deep = np.where(key == 2, 1.0, 0.0)[..., None]
            hc = np.array([0.035, 0.03, 0.04], np.float32) * (1 - deep) + np.array([0.02, 0.02, 0.16], np.float32) * deep
            col = np.where(hole[..., None], hc + col * 0.05, col)
    shade = (0.50 + 0.50 * np.sqrt(nz))[..., None]
    col = np.clip(col * shade, 0, 1.6) * 255
    if G is not None:
        if glow > 0 and ft:
            col = np.where(hole[..., None], col * (0.5 + 0.5 * np.array(G, np.float32)), col * np.array(G, np.float32))
        else:
            col = col * np.array(G, np.float32)
    a = np.clip((1 - np.sqrt(r2)) * R * 1.2, 0, 1)[..., None]
    col = np.clip(col, 0, 255)
    sub = L[y0:y1, x0:x1]
    sub[..., :3] = sub[..., :3] * (1 - a) + col * a
    sub[..., 3:] = sub[..., 3:] * (1 - a) + 255 * a
    if out is not None:
        out["ball"] = (cx, cy, R)
        # where the eyes and the mouth are on screen (for pupils, breath, pointers)
        for nm, (r_, c_) in (("eyeL", (2, -3)), ("eyeR", (2, 3)), ("mouth", (-4, 0))):
            la, lo = -math.pi / 2 + (r_ + NLAT // 2 + 0.5) * DLAT, c_ * 2 * math.pi / NB[r_ + NLAT // 2]
            p = np.array([math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)], np.float32) @ Rm.T
            out[nm] = (cx + p[0] * R, cy - p[1] * R, float(p[2]))


def pupils(L, o, R, eyes=1.0, a=1.0, G=None):
    """white pin pupils in the eye holes"""
    if eyes < 0.5:
        return
    s_ = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s_)
    g = (1, 1, 1) if G is None else (min(1, G[2] * 1.3), min(1, G[1] * 1.3), min(1, G[0] * 1.3))
    for k in ("eyeL", "eyeR"):
        x, y, z = o[k]
        if z < 0.2:
            continue
        r = R * 0.035
        gl = cairo.RadialGradient(x, y, 0, x, y, r * 4)
        gl.add_color_stop_rgba(0, *g, 0.5 * a), gl.add_color_stop_rgba(1, *g, 0)
        c.arc(x, y, r * 4, 0, 2 * math.pi), c.set_source(gl), c.fill()
        c.arc(x, y, r, 0, 2 * math.pi), c.set_source_rgba(*g, a), c.fill()
    s_.flush()
    q = np.frombuffer(s_.get_data(), np.uint8).reshape(H, s_.get_stride() // 4, 4)[:, :W].astype(np.float32)
    al = q[..., 3:] / 255
    L[:] = L * (1 - al) + q


def spots(f, t, k=1.0, n=70, seed=3, col=(235, 245, 255), cx=W / 2, cy=H * 0.35, size=1.0):
    """the ball's light dots swept around the room (a slow turn), soft white ellipses"""
    if k <= 0:
        return f
    r = np.random.default_rng(seed)
    Lm = np.zeros((H, W), np.float32)
    for j in range(n):
        az = r.uniform(0, 2 * math.pi) + t * 0.55
        el = r.uniform(-0.9, 0.9)
        x = cx + math.sin(az) * W * 0.9
        y = cy + el * H * 0.55 + 40 * math.sin(az * 2)
        ca = math.cos(az)
        if ca < 0.05:
            continue
        rad = (10 + 9 * r.uniform()) * size * (0.6 + 0.4 * ca)
        cv2.ellipse(Lm, (int(x), int(y)), (int(rad * 1.3), int(rad)), 0, 0, 360, float(0.85 * ca ** 0.5), -1, cv2.LINE_AA)
    Lm = cv2.GaussianBlur(Lm, (0, 0), 2.2)[..., None] * k
    return np.clip(f + Lm * np.array(col, np.float32) * 0.9, 0, 255)


class Disco(Guest):
    CUT = 548          # body sprite: nothing above this (source y) but the bow tie
    R = 212            # the ball's radius in source pixels

    def __init__(self, d, kidface=None):
        super().__init__(d, "GUEST")
        q, x0, y0 = self.P["body"]
        B = self.J["body"]
        hgt, wid = q.shape[:2]
        yy_, xx_ = np.mgrid[0:hgt, 0:wid]
        col = q[..., :3] / np.maximum(q[..., 3:] / 255, 1e-3)
        red = (col[..., 2] > 120) & (col[..., 2] > col[..., 1] * 1.6) & (col[..., 2] > col[..., 0] * 1.6) & (yy_ + y0 < 600) & (yy_ + y0 > 520)
        red = cv2.dilate(red.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (q[..., 3] > 10)
        # the bow tie turns gold
        lum = col.mean(2, keepdims=True) / 255
        gold = np.concatenate([lum * 60 + 10, lum * 170 + 40, lum * 230 + 30], 2)
        col = np.where(red[..., None], np.clip(gold, 0, 255), col)
        q = np.concatenate([col * q[..., 3:] / 255, q[..., 3:]], 2)
        bow = q.copy()
        bow[~red] = 0
        q[(yy_ + y0 < self.CUT) & ~red] = 0
        # soften the cut edge
        edge = np.clip((yy_ + y0 - self.CUT) / 6.0, 0, 1)[..., None]
        q = np.where(red[..., None], q, q * edge)
        q = self._sash(q, x0, y0)
        self.P["body"] = (q, x0, y0)
        self.P["bow"] = (bow, x0, y0)
        self.head_c = (B["platter"][0], self.CUT + 14 - self.R)     # ball centre (source)
        top = self.head_c[1] - self.R
        self.Hb = B["hip"][1] - top
        self.Htot = self.Lg + self.Hb
        self.kidtex = None
        if kidface is not None:
            g = cv2.cvtColor(kidface, cv2.COLOR_BGR2GRAY).astype(np.float32)
            g = cv2.resize(g, (40, 48), interpolation=cv2.INTER_AREA)
            self.kidtex = np.clip((g - g.min()) / (np.ptp(g) + 1e-6), 0, 1) ** 0.9

    def _sash(self, q, x0, y0):
        """a gold sash from the left shoulder to the right hip, HAPPY NEW YEAR written along it"""
        hgt, wid = q.shape[:2]
        a = np.zeros((hgt, wid, 4), np.uint8)
        sf = cairo.ImageSurface.create_for_data(memoryview(a.reshape(-1)), cairo.FORMAT_ARGB32, wid, hgt, wid * 4)
        c = cairo.Context(sf)
        c.translate(-x0, -y0)
        p0, p1 = (175, 640), (470, 1135)
        ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
        ln = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        c.translate(*p0), c.rotate(ang)
        gr = cairo.LinearGradient(0, -38, 0, 38)
        gr.add_color_stop_rgba(0, 0.55, 0.40, 0.10, 1), gr.add_color_stop_rgba(0.3, 0.98, 0.84, 0.42, 1), gr.add_color_stop_rgba(0.7, 0.85, 0.66, 0.22, 1)
        gr.add_color_stop_rgba(1, 0.45, 0.32, 0.08, 1)
        c.rectangle(-20, -38, ln + 40, 76), c.set_source(gr), c.fill()
        c.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(40)
        txt = "HAPPY NEW YEAR"
        e = c.text_extents(txt)
        c.move_to(ln / 2 - e[4] / 2 - e[0], 14), c.text_path(txt)
        c.set_source_rgba(0.08, 0.06, 0.05, 1), c.fill()
        sf.flush()
        s = a.astype(np.float32)
        # bgra premultiplied by cairo; only where the body is
        body_a = q[..., 3:] / 255
        sa = s[..., 3:] / 255 * body_a
        return np.concatenate([q[..., :3] * (1 - sa) + s[..., :3] * body_a, q[..., 3:]], 2)

    def draw(self, f, X, Y, h, lean=0.0, breath=0.0, legs=None, armL="down", armR="down", grade=None, alpha=1.0, mask=None, out=None, t=0.0,
             yaw=0.0, pitch=0.0, head_ang=0.0, face="grin", eyes=1.0, mouth=0.0, glow=0.0, kid=0.0, env="room", sparkle=1.0, swell=0.0, **_):
        """standing: feet at screen (X, Y), h = height on screen (feet to the top of the ball). armL/armR = (elbow x, y, hand x, y[, turn])."""
        J, B = self.J, self.J["body"]
        s = h / self.Htot
        G = None if grade is None else np.array(grade, np.float32)
        L = np.zeros((H, W, 4), np.float32)
        hip = np.array([X, Y - self.Lg * s])
        Mb = affine(s, s * (1 + 0.015 * breath), lean, *self.src("body", B["hip"]), hip[0], hip[1])
        bp = lambda p: Mb @ np.float32([*self.src("body", p), 1])
        for i, hp in enumerate(B["hips"]):
            P = bp(hp)
            if legs:
                kx, ky, fx_, fy_ = legs[i]
                pts = [P, (kx, ky), (fx_, fy_)]
            else:
                fx_, fy_ = P[0] + (-34 if i == 0 else 34) * s, Y
                pts = [P, (P[0] + (-8 if i == 0 else 8) * s, (P[1] + Y) / 2), (fx_, fy_)]
            self.tube(L, pts, s, 1.0, 0.10, G)
            self.sprite(L, "shoe", J["shoe"]["ankle"], fx_ + (20 * s if i else -20 * s), fy_ - 4 * s, s * (1 if i else -1), s, 0.0, G)
        q = self.P["body"][0]
        if G is not None:
            q = np.concatenate([np.minimum(q[..., :3] * G, q[..., 3:]), q[..., 3:]], 2)
        paste4(L, q, Mb)
        sh = [bp(p) for p in B["shoulders"]]
        hands = []
        if armL == "down":
            armL = (sh[0][0] - 40 * s, sh[0][1] + 330 * s, sh[0][0] - 30 * s + 12 * s * math.sin(t * 1.1), sh[0][1] + 690 * s)
        if armR == "down":
            armR = (sh[1][0] + 40 * s, sh[1][1] + 330 * s, sh[1][0] + 30 * s + 12 * s * math.sin(t * 1.3 + 1), sh[1][1] + 690 * s)
        for i, a in ((0, armL), (1, armR)):
            if not a:
                continue
            ang = self.tube(L, [sh[i], (a[0], a[1]), (a[2], a[3])], s * 0.92, 0.95, 0.15, G)
            turn = a[4] if len(a) > 4 else 0.0
            flip = -1 if i == 0 else 1
            self.sprite(L, "glove", J["glove"]["wrist"], a[2], a[3], s * 0.62 * flip, s * 0.62, ang + turn, G)
            hands.append((a[2], a[3]))
        hc = bp(self.head_c)
        R = self.R * s * (1 + swell)
        o = {}
        neck = bp((self.head_c[0], self.CUT))
        hcx = neck[0] + (hc[0] - neck[0]) * 1.0 + math.sin(head_ang) * R
        hcy = neck[1] - (neck[1] - hc[1]) * math.cos(head_ang) - R * swell
        ball(L, hcx, hcy, R, t, yaw, pitch, -(lean + head_ang), face, eyes, mouth, glow, kid, self.kidtex, env, G, sparkle, o)
        if face == "grin" and glow <= 0:
            pupils(L, o, R, eyes, 1.0, G)
        qb = self.P["bow"][0]
        if G is not None:
            qb = np.concatenate([np.minimum(qb[..., :3] * G, qb[..., 3:]), qb[..., 3:]], 2)
        paste4(L, qb, Mb)
        if out is not None:
            out.update(o)
            out.update(s=s, R=R, hands=hands, hip=tuple(hip), sh=[tuple(p) for p in sh], head=(hcx, hcy), top=(hcx, hcy - R),
                       chest=tuple(bp(B["chest"])), tie=tuple(bp(B["tie"])))
        return comp(f, L, mask, None, alpha)

    def head_only(self, L, cx, cy, R, t, **k):
        o = {}
        ball(L, cx, cy, R, t, k.get("yaw", 0.0), k.get("pitch", 0.0), k.get("roll", 0.0), k.get("face", "grin"), k.get("eyes", 1.0), k.get("mouth", 0.0),
             k.get("glow", 0.0), k.get("kid", 0.0), self.kidtex, k.get("env", "room"), k.get("G"), k.get("sparkle", 1.0), o)
        if k.get("face", "grin") == "grin" and k.get("glow", 0.0) <= 0:
            pupils(L, o, R, k.get("eyes", 1.0), 1.0, k.get("G"))
        return o
