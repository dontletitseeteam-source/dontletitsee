"""IN THIS TOWN #1 - 'Replaced' (AI-illustrated, Adam sped up, long huss). 1080x1920."""
import json
import math
import subprocess
import wave

import cairocffi as cairo
import cv2
import numpy as np

W, H, FPS, SR = 1080, 1920, 30, 44100
D = "/home/claude/itt1/"


def rd(path):
    w = wave.open(path)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a


def ff(src, dst, af):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", af, "-ar", str(SR), "-ac", "1", dst], check=True)


# ---------------- audio assembly ----------------
vo = rd(D + "vo2.wav")
words = json.load(open(D + "words2.json"))
ff(D + "huss.wav", D + "huss_me.wav", "asetrate=44100*1.06,aresample=44100,atempo=2.0,atempo=1.6")
ff(D + "huss.wav", D + "huss_it.wav", "asetrate=44100*0.82,aresample=44100,atempo=2.0,atempo=1.45,aecho=0.8:0.6:40|90:0.3|0.15")
hm, hi = rd(D + "huss_me.wav"), rd(D + "huss_it.wav")


def chop_huss(a):
    """keep the 3 voiced parts, 0.22 s gaps"""
    env = np.convolve(np.abs(a), np.ones(882) / 882, "same")
    on = env > 0.02
    segs, s = [], None
    for i, v in enumerate(on):
        if v and s is None:
            s = i
        if not v and s is not None:
            if i - s > SR * 0.08:
                segs.append((s, i))
            s = None
    if s is not None:
        segs.append((s, len(a)))
    segs = (segs[:3]) * 2
    out, starts = [], []
    gap = np.zeros(int(0.07 * SR), np.float32)
    t = 0
    for a0, a1 in segs:
        starts.append(t / SR)
        piece = a[max(0, a0 - 200):a1 + 250].copy()
        piece[:300] *= np.linspace(0, 1, 300)
        out += [piece, gap]
        t += len(piece) + len(gap)
    return np.concatenate(out), starts


H1, h1s = chop_huss(hm)
H2, h2s = chop_huss(hi)
A_END, B0, B_END, C0 = 12.32, 13.98, 19.84, 21.46
pad = np.zeros(int(0.12 * SR), np.float32)
pieces = [vo[:int(A_END * SR)], pad, H1, vo[int(B0 * SR):int(B_END * SR)], pad, H2, vo[int(C0 * SR):]]
voice = np.concatenate(pieces)
offB = A_END + 0.12 + len(H1) / SR - B0
offC = A_END + 0.12 + len(H1) / SR + (B_END - B0) + 0.12 + len(H2) / SR - C0
HUSS1 = [A_END + 0.12 + s for s in h1s]
HUSS2 = [A_END + 0.12 + len(H1) / SR + (B_END - B0) + 0.12 + s for s in h2s]
W2 = []
for s, e, w in words:
    if s < A_END:
        W2.append((s, e, w))
    elif B0 - 0.1 <= s < B_END:
        W2.append((s + offB, e + offB, w))
    elif s >= C0 - 0.05:
        W2.append((s + offC, e + offC, w))
VO_END = len(voice) / SR
TOTAL = VO_END + 1.6


def wt(word, nth=1):
    k = 0
    for s, e, w in W2:
        if w.lower().strip(".,?!…").startswith(word.lower()):
            k += 1
            if k == nth:
                return s
    raise KeyError(word)


T_THATS = wt("That's")
T_EVERYONE2 = wt("Everyone", 2)
T_TILL = wt("till")
T_TONIGHT = wt("Tonight")
T_WASNT = wt("That", 2)
T_NOW = wt("Now")
T_AND = wt("and", 1) if False else [s for s, e, w in W2 if w.lower().startswith("and")][-1]

# music: dark trap/phonk bed (original)
n = int(TOTAL * SR)
mus = np.zeros(n, np.float32)


def add(buf, sig, at, g=1.0):
    a = int(at * SR)
    if a >= len(buf) or a < 0:
        return
    m = min(len(sig), len(buf) - a)
    buf[a:a + m] += g * sig[:m]


def bp(x, lo, hi):
    f = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(f * ((fr >= lo) & (fr <= hi)), len(x)).astype(np.float32)


tt = np.arange(int(0.9 * SR)) / SR
k808 = (np.sin(2 * np.pi * (42 * tt + 90 * (1 - np.exp(-tt * 22)) / 22)) * np.exp(-tt * 3.2)).astype(np.float32)
k808 = np.tanh(2.2 * k808) * 0.9
th = np.arange(int(0.04 * SR)) / SR
hat = bp(np.random.randn(len(th)).astype(np.float32), 7000, 15000) * np.exp(-th * 90).astype(np.float32)
ts = np.arange(int(0.25 * SR)) / SR
snare = (bp(np.random.randn(len(ts)).astype(np.float32), 1200, 7000) * np.exp(-ts * 16) + 0.4 * np.sin(2 * np.pi * 190 * ts) * np.exp(-ts * 25)).astype(np.float32)
tb = np.arange(int(0.5 * SR)) / SR


def bell(f):
    return (np.sin(2 * np.pi * f * tb) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tb)) * np.exp(-tb * 5) * 0.5


BPM = 140
s16 = 60 / BPM / 4
melody = [311.1, 0, 293.7, 0, 233.1, 0, 261.6, 293.7, 311.1, 0, 349.2, 0, 293.7, 0, 0, 0]


def beat(t0, t1, gain=1.0, sparse=False):
    k = 0
    t = t0
    while t < t1:
        i = k % 32
        if i in (0, 10, 16, 22, 27) and not (sparse and i in (10, 27)):
            add(mus, k808, t, 0.8 * gain)
        if i in (8, 24):
            add(mus, snare, t, 0.45 * gain)
        if not sparse and (i % 2 == 0 or (i >= 28)):
            add(mus, hat, t, 0.12 * gain)
        nf = melody[k % 16]
        if nf and k % 2 == 0:
            add(mus, bell(nf), t, 0.16 * gain)
        k += 1
        t += s16


beat(0.0, T_TONIGHT - 0.1, 1.0)
# drone under the stop / second huss
td = np.arange(int((T_WASNT - T_TONIGHT + 0.2) * SR)) / SR
drone = (0.10 * np.sin(2 * np.pi * 46 * td) + 0.05 * np.sin(2 * np.pi * 69.3 * td)) * np.minimum(1, td / 1.5)
add(mus, drone.astype(np.float32) + bp(np.random.randn(len(td)).astype(np.float32), 60, 400) * 0.03, T_TONIGHT - 0.1)
# reveal hit + reverse swell
add(mus, k808, T_WASNT, 1.4)
add(mus, (bp(np.random.randn(int(0.6 * SR)).astype(np.float32), 200, 6000) * np.exp(-np.arange(int(0.6 * SR)) / SR * 5)), T_WASNT, 0.6)
sw = np.arange(int(1.0 * SR)) / SR
add(mus, (bp(np.random.randn(len(sw)).astype(np.float32), 500, 8000) * (sw / sw[-1]) ** 3), T_WASNT - 1.0, 0.35)
beat(T_NOW, TOTAL, 0.8, sparse=True)

mix = mus * 0.55
add(mix, voice, 0.0, 1.0)
for t in HUSS1:  # beat hits under each of his huss
    add(mix, k808, t, 0.35)
mix /= np.max(np.abs(mix)) * 1.08
pcm = (np.clip(mix, -1, 1) * 32000).astype(np.int16)
with wave.open(D + "mix.wav", "wb") as w_:
    w_.setnchannels(1)
    w_.setsampwidth(2)
    w_.setframerate(SR)
    w_.writeframes(pcm.tobytes())

# ---------------- pictures ----------------
IM = {k: cv2.imread(D + f"img0{k}.png") for k in (1, 2, 3, 5, 6, 7)}
IM = {k: cv2.resize(v, (1296, 2304), interpolation=cv2.INTER_AREA) for k, v in IM.items()}


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def cam(img, cx, cy, z, rot=0.0):
    """centre (cx,cy) in normalized source coords, zoom z (1 = fit width 1080 of 1296 source)"""
    sh, sw_ = img.shape[:2]
    s = z * W / (sw_ * 0.8333)
    M = cv2.getRotationMatrix2D((cx * sw_, cy * sh), rot, s)
    M[0, 2] += W / 2 - cx * sw_
    M[1, 2] += H / 2 - cy * sh
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


rng = np.random.default_rng(3)
GRAIN = [cv2.resize(rng.normal(0, 7, (H // 3, W // 3)).astype(np.float32), (W, H)) for _ in range(6)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.15 - 0.75 * (((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2), 0.35, 1.0)
VIG3 = cv2.merge([VIG, VIG, VIG])


def shake(t, amp):
    return (amp * (math.sin(t * 37.1) + 0.6 * math.sin(t * 61.7)), amp * (math.cos(t * 41.3) + 0.5 * math.sin(t * 53.9)))


def shot(t):
    """returns frame for time t (no captions)"""
    pulse = 0.0
    for ht in HUSS1:
        if 0 <= t - ht < 0.2:
            pulse = max(pulse, (1 - (t - ht) / 0.2) * 0.06)
    if t < T_THATS:  # town
        u = t / T_THATS
        f = cam(IM[1], 0.5, 0.52 - 0.04 * u, 1.0 + 0.12 * ease(u))
    elif t < T_EVERYONE2:  # family
        u = (t - T_THATS) / (T_EVERYONE2 - T_THATS)
        dx, dy = shake(t, 3 if t > wt("Thumbs") else 0)
        f = cam(IM[3], 0.5 + dx / 1296, 0.47 + dy / 2304, 1.05 + 0.25 * ease(u))
    elif t < HUSS1[0]:  # jog, punch-in on "me"
        u = (t - T_EVERYONE2) / (HUSS1[0] - T_EVERYONE2)
        punch = 0.08 if t > wt("me") else 0
        dx, dy = shake(t, 4)
        f = cam(IM[2], 0.5 + dx / 1296, 0.42 + dy / 2304, 1.05 + punch + 0.1 * ease(u))
    elif t < T_TILL:  # huss x3 on the jog shot, zoom pulses
        dx, dy = shake(t, 6)
        f = cam(IM[2], 0.5 + dx / 1296, 0.36 + dy / 2304, 1.35 + pulse * 3)
    elif t < T_TONIGHT:  # till sunrise: wide town pull-back
        u = (t - T_TILL) / (T_TONIGHT - T_TILL)
        f = cam(IM[1], 0.5, 0.5, 1.25 - 0.2 * ease(u))
    elif t < HUSS2[0]:  # stopped: tight on the hood, slow breathe
        u = (t - T_TONIGHT) / (HUSS2[0] - T_TONIGHT)
        f = cam(IM[5], 0.3, 0.58, 1.55 - 0.08 * ease(u))
    elif t < T_WASNT:  # creepy huss: pull out to reveal, then snap closer on each huss
        k = sum(1 for h in HUSS2 if t >= h)
        u = (t - HUSS2[0]) / 0.5
        base = 1.47 - 0.45 * ease(u)
        z = base + 0.25 * (k - 1)
        cy = 0.6 - 0.12 * ease(u) - 0.03 * (k - 1)
        f = cam(IM[5], 0.6, cy, max(1.0, z))
    elif t < T_NOW:  # reveal
        u = (t - T_WASNT) / (T_NOW - T_WASNT)
        dx, dy = shake(t, 14 * max(0, 1 - u * 2))
        f = cam(IM[6], 0.5 + dx / 1296, 0.45 + dy / 2304, 1.1 + 0.12 * ease(u))
    else:  # room window
        u = (t - T_NOW) / (TOTAL - T_NOW)
        f = cam(IM[7], 0.5, 0.3, 1.05 + 0.45 * ease(u))
    if T_WASNT <= t < T_WASNT + 0.07:
        f = np.full_like(f, 255)
    return f


def post(f, i):
    f = f.astype(np.float32)
    f = f * VIG3 + GRAIN[i % 6][..., None]
    return np.clip(f, 0, 255).astype(np.uint8)


# ---------------- captions ----------------
GROUPS = []
cur = []
for s, e, w in W2:
    cur.append((s, e, w))
    if w[-1] in ",.?!" or len(cur) == 3:
        GROUPS.append(cur)
        cur = []
if cur:
    GROUPS.append(cur)
HOT = {"replaced.", "me.", "console.", "night.", "me.", "son.", "taller", "better"}


def draw_text(ctx, txt, cx, cy, size, fill, scale=1.0, alpha=1.0, stroke=0.17):
    ctx.save()
    ctx.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    ext = ctx.text_extents(txt)
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    x, y = -ext[4] / 2 - ext[0], size * 0.36
    ctx.move_to(x + 5, y + 7)
    ctx.text_path(txt)
    ctx.set_source_rgba(0, 0, 0, 0.55 * alpha)
    ctx.fill()
    ctx.move_to(x, y)
    ctx.text_path(txt)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_line_width(size * stroke)
    ctx.set_source_rgba(0, 0, 0, alpha)
    ctx.stroke_preserve()
    ctx.set_source_rgba(*fill, alpha)
    ctx.fill()
    ctx.restore()


def captions(f, t):
    bgra = cv2.cvtColor(f, cv2.COLOR_BGR2BGRA)
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    ctx = cairo.Context(surf)
    def latest(lst, dur):
        best = None
        for k, h in enumerate(lst):
            if 0 <= t - h < dur:
                best = (k, h)
        return [best] if best else []
    for k, ht in latest(HUSS1, 0.45):
        a = t - ht
        if True:
            sc = 0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15)
            draw_text(ctx, "HUSS", W / 2 + (-140 if k % 2 else 140), 800 + 60 * (k % 3), 140, (1, 1, 1), scale=sc)
    for k, ht in latest(HUSS2, 0.45):
        a = t - ht
        if True:
            sc = 0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15)
            jx = math.sin(t * 90) * 8
            draw_text(ctx, "HUSS", W / 2 + jx + (-140 if k % 2 else 140), 800 + 60 * (k % 3), 130 + 10 * k, (1, 0.15, 0.15), scale=sc)
    in_huss = any(0 <= t - h < 0.45 for h in HUSS1 + HUSS2)
    if not in_huss:
        for g in GROUPS:
            if g[0][0] - 0.03 <= t < g[-1][1] + 0.12:
                txt = " ".join(w for _, _, w in g).upper()
                if txt.lower().startswith("huss"):
                    break
                hot = any(w.lower() in HOT for _, _, w in g)
                pop = min(1, (t - g[0][0] + 0.03) / 0.08)
                col = (1, 0.85, 0.1) if hot else (1, 1, 1)
                if t >= T_WASNT and t < T_NOW:
                    col = (1, 0.2, 0.2)
                draw_text(ctx, txt, W / 2, 1260, 92 if len(txt) < 16 else 78, col, scale=0.8 + 0.2 * pop)
                break
    if t >= VO_END + 0.2:
        a = min(1, (t - VO_END - 0.2) / 0.25)
        draw_text(ctx, "PART 2?", W / 2, 860, 150, (1, 0.85, 0.1), scale=0.7 + 0.3 * a, alpha=a)
        draw_text(ctx, "IN THIS TOWN #1", W / 2, 1010, 64, (1, 1, 1), alpha=a)
    surf.flush()
    return cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR)


def frame(i):
    t = i / FPS
    return captions(post(shot(t), i), t)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        ts = [0.8, 5.0, 9.6, HUSS1[1] + 0.1, T_TONIGHT + 0.5, HUSS2[2] + 0.1, T_WASNT + 0.4, TOTAL - 0.5]
        cv2.imwrite(D + "test.jpg", np.hstack([cv2.resize(frame(int(x * FPS)), (270, 480)) for x in ts]))
        print("TOTAL", round(TOTAL, 2), "HUSS1", [round(x, 2) for x in HUSS1], "HUSS2", [round(x, 2) for x in HUSS2],
              "WASNT", round(T_WASNT, 2))
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r",
                              str(FPS), "-i", "-", "-i", D + "mix.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                              "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                              D + "in-this-town-1.mp4"], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * FPS)):
            p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        p.wait()
        print("done", TOTAL)
