"""IN THIS TOWN #2 - 'The Better Son' (Part 2 of 'Replaced'). 1080x1920, 30 fps.

0 credits: the paid #1 pictures (in-this-town/ep1/img0*.jpg), the paid #1 Adam huss take, and a local Kokoro voice
(gen_vo.py, am_michael, sped up like #1). New in #2: a power cut done on the AI pictures (lit windows, the TV and the
monitor go dark in a wave), breath puffs at every door, scattered red HUSS pops, tape-stop on the beat.

Usage:  python3 build.py <work_dir> test|video
work_dir holds segA.wav segB.wav segC.wav (gen_vo.py) and segA_words.json ... (whisper word timings).
"""
import json
import math
import os
import subprocess
import sys
import wave

import cairocffi as cairo
import cv2
import numpy as np

W, H, FPS, SR = 1080, 1920, 30, 44100
HERE = os.path.dirname(os.path.abspath(__file__))
EP1 = os.path.join(HERE, "..", "ep1")
D = sys.argv[1].rstrip("/") + "/"

SCRIPT = {
    "A": "In this town, if you stop moving after midnight... you get replaced. I should know. I'm the one who replaced "
         "him. Now I live in his room. Gaming. All night. His mom says I'm a way better son. But every night, he runs "
         "past my window.",
    "B": "Waiting for me to stop. Tonight, the power went out. The whole town stopped moving.",
    "C": "He wasn't the only one waiting. Now I'm the one outside. And his mom wants the tall one back.",
}


def rd(path):
    w = wave.open(path)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    if w.getnchannels() == 2:
        a = a.reshape(-1, 2).mean(1)
    return a


def ff(src, dst, af=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src]
    if af:
        cmd += ["-af", af]
    subprocess.run(cmd + ["-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", dst], check=True)


# ---------------- audio assembly ----------------
SEG, WORDS = {}, {}
for k in "ABC":
    ff(D + f"seg{k}.wav", D + f"seg{k}_44.wav")
    SEG[k] = rd(D + f"seg{k}_44.wav")
    ww = json.load(open(D + f"seg{k}_words.json"))
    sw = SCRIPT[k].split()
    assert len(ww) == len(sw), (k, len(ww), len(sw), [w[2] for w in ww])
    WORDS[k] = [(s, e, t) for (s, e, _), t in zip(ww, sw)]  # script spelling + punctuation, whisper timing

ff(os.path.join(EP1, "huss_adam_raw.mp3"), D + "huss.wav")
ff(D + "huss.wav", D + "huss_me.wav", "asetrate=44100*1.06,aresample=44100,atempo=2.0,atempo=1.6")
ff(D + "huss.wav", D + "huss_it.wav",
   "asetrate=44100*0.82,aresample=44100,atempo=2.0,atempo=1.45,aecho=0.8:0.6:40|90:0.3|0.15")
hm, hi = rd(D + "huss_me.wav"), rd(D + "huss_it.wav")


def chop_huss(a):
    """the 3 voiced parts, twice (two fast triplets), 0.07 s gaps (the #1 v2 recipe)"""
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


def z(sec):
    return np.zeros(int(sec * SR), np.float32)


order = [("A", SEG["A"]), ("pad", z(0.10)), ("H1", H1), ("pad", z(0.10)), ("B", SEG["B"]), ("pad", z(0.12)),
         ("H2", H2), ("pad", z(0.14)), ("C", SEG["C"])]
OFF, t = {}, 0.0
for name, sig in order:
    OFF.setdefault(name, t)
    t += len(sig) / SR
voice = np.concatenate([s for _, s in order])
HUSS1 = [OFF["H1"] + s for s in h1s]
HUSS2 = [OFF["H2"] + s for s in h2s]
W2 = []
for k in "ABC":
    W2 += [(s + OFF[k], e + OFF[k], w) for s, e, w in WORDS[k]]
VO_END = len(voice) / SR
TOTAL = VO_END + 1.7


def wt(word, nth=1, end=False):
    k = 0
    for s, e, w in W2:
        if w.lower().strip(".,?!…").rstrip(".") == word.lower():
            k += 1
            if k == nth:
                return e if end else s
    raise KeyError(word)


T_SHOULD = wt("I", 1)  # "I should know"
T_IM = wt("I'm", 1)
T_NOW1 = wt("Now", 1)
T_GAMING = wt("Gaming")
T_HIS = wt("His", 2)
T_WAY = wt("way")
T_BUT = wt("But")
T_WAITING = wt("Waiting")
T_TONIGHT = wt("Tonight")
T_OUT = wt("out")
T_WHOLE = wt("The", 3)
T_STOPPED = wt("stopped")
T_WASNT = wt("He", 2)
T_NOW2 = wt("Now", 2)
T_AND = wt("And")
T_TALL = wt("tall")

# ---------------- music (original; the #1 beat, cut by the power) ----------------
n = int(TOTAL * SR)
mus = np.zeros(n, np.float32)
rng_a = np.random.default_rng(7)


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
hat = bp(rng_a.standard_normal(len(th)).astype(np.float32), 7000, 15000) * np.exp(-th * 90).astype(np.float32)
ts = np.arange(int(0.25 * SR)) / SR
snare = (bp(rng_a.standard_normal(len(ts)).astype(np.float32), 1200, 7000) * np.exp(-ts * 16)
         + 0.4 * np.sin(2 * np.pi * 190 * ts) * np.exp(-ts * 25)).astype(np.float32)
tb = np.arange(int(0.5 * SR)) / SR


def bell(f):
    return ((np.sin(2 * np.pi * f * tb) + 0.4 * np.sin(2 * np.pi * f * 2.76 * tb)) * np.exp(-tb * 5) * 0.5).astype(np.float32)


BPM = 140
s16 = 60 / BPM / 4
# same bell motif as #1, answered a step lower in the second bar (the "other side" of the story)
melody = [311.1, 0, 293.7, 0, 233.1, 0, 261.6, 293.7, 311.1, 0, 349.2, 0, 293.7, 0, 0, 0,
          311.1, 0, 293.7, 0, 233.1, 0, 207.7, 233.1, 261.6, 0, 233.1, 0, 196.0, 0, 0, 0]


def beat(buf, t0, t1, gain=1.0, sparse=False):
    k = 0
    t = t0
    while t < t1:
        i = k % 32
        if i in (0, 10, 16, 22, 27) and not (sparse and i in (10, 27)):
            add(buf, k808, t, 0.8 * gain)
        if i in (8, 24):
            add(buf, snare, t, 0.45 * gain)
        if not sparse and (i % 2 == 0 or (i >= 28)):
            add(buf, hat, t, 0.12 * gain)
        nf = melody[k % 32]
        if nf and k % 2 == 0:
            add(buf, bell(nf), t, 0.16 * gain)
        k += 1
        t += s16


beat(mus, 0.0, T_OUT, 1.0)
# tape-stop: the last 0.5 s before the power dies, slowed to a halt
seg = mus[int((T_OUT - 0.5) * SR):int(T_OUT * SR)].copy()
mus[int((T_OUT - 0.5) * SR):] = 0
rate = np.linspace(1.0, 0.05, int(0.9 * SR))
pos = np.cumsum(rate)
pos = pos[pos < len(seg) - 1]
tape = np.interp(pos, np.arange(len(seg)), seg).astype(np.float32) * np.linspace(1, 0, len(pos))
add(mus, tape, T_OUT - 0.5, 1.0)
# electrical thunk + hum dying
tz = np.arange(int(0.6 * SR)) / SR
add(mus, (np.sin(2 * np.pi * 50 * tz) * np.exp(-tz * 5) * 0.5 + bp(rng_a.standard_normal(len(tz)).astype(np.float32),
                                                                     80, 900) * np.exp(-tz * 30) * 0.8).astype(np.float32), T_OUT, 0.8)
# dark drone under the dead town and the second huss
td = np.arange(int((T_NOW2 - T_OUT + 0.4) * SR)) / SR
drone = (0.10 * np.sin(2 * np.pi * 46 * td) + 0.05 * np.sin(2 * np.pi * 69.3 * td)) * np.minimum(1, td / 1.2)
add(mus, drone.astype(np.float32) + bp(rng_a.standard_normal(len(td)).astype(np.float32), 60, 400) * 0.03, T_OUT + 0.2)
# reveal hit + reverse swell
add(mus, k808, T_WASNT, 1.4)
add(mus, bp(rng_a.standard_normal(int(0.6 * SR)).astype(np.float32), 200, 6000) * np.exp(-np.arange(int(0.6 * SR)) / SR * 5).astype(np.float32), T_WASNT, 0.6)
sw = np.arange(int(1.0 * SR)) / SR
add(mus, (bp(rng_a.standard_normal(len(sw)).astype(np.float32), 500, 8000) * ((sw / sw[-1]) ** 3).astype(np.float32)), T_WASNT - 1.0, 0.35)
beat(mus, T_NOW2, TOTAL, 0.8, sparse=True)

mix = mus * 0.55
add(mix, voice, 0.0, 1.0)
for t_ in HUSS1:  # beat hits under each of his huss
    add(mix, k808, t_, 0.35)
mix /= np.max(np.abs(mix)) * 1.08
pcm = (np.clip(mix, -1, 1) * 32000).astype(np.int16)
with wave.open(D + "mix.wav", "wb") as w_:
    w_.setnchannels(1)
    w_.setsampwidth(2)
    w_.setframerate(SR)
    w_.writeframes(pcm.tobytes())

# ---------------- pictures ----------------
SW, SH = 1296, 2304
IM = {k: cv2.resize(cv2.imread(os.path.join(EP1, f"img0{k}.jpg")), (SW, SH), interpolation=cv2.INTER_AREA).astype(np.float32)
      for k in (1, 2, 3, 5, 6, 7)}
yy_s, xx_s = np.mgrid[0:SH, 0:SW].astype(np.float32)


def smooth(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def light_mask(img, lo, hi, blur=9):
    v = img.max(axis=2) / 255.0
    m = smooth(v, lo, hi)
    return cv2.GaussianBlur(m, (0, 0), blur)[..., None]


COLD = np.array([1.0, 0.86, 0.74], np.float32)  # BGR: colder, bluer darkness
# 1: the town. Lights (windows, lamps, glows) below the skyline go out in a wave, far houses first.
m1 = light_mask(IM[1], 0.40, 0.72) * (yy_s > 0.27 * SH)[..., None]
DARK1 = IM[1] * COLD * 0.56 * (1 - 0.9 * m1)
dist = np.sqrt(((xx_s / SW - 0.5) * 1.0) ** 2 + ((yy_s / SH - 0.42) * 1.6) ** 2)
WAVE1 = (dist / dist.max())[..., None]  # 0 = vanishing point
# 7: his room window. Monitor + its reflection go dark.
m7 = light_mask(IM[7], 0.28, 0.6, 5)
DARK7 = IM[7] * COLD * 0.6 * (1 - 0.93 * m7)
# 3: the family. TV off, room black.
m3 = light_mask(IM[3], 0.55, 0.85, 7)
DARK3 = IM[3] * COLD * 0.46 * (1 - 0.85 * m3)


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def cam(img, cx, cy, zz, rot=0.0):
    """centre (cx,cy) in normalized source coords, zoom zz (1 = 1080 px shows 83% of the source width)"""
    s = zz * W / (SW * 0.8333)
    M = cv2.getRotationMatrix2D((cx * SW, cy * SH), rot, s)
    M[0, 2] += W / 2 - cx * SW
    M[1, 2] += H / 2 - cy * SH
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out


def to_out(sx, sy, cx, cy, zz):
    s = zz * W / (SW * 0.8333)
    return W / 2 + (sx - cx) * SW * s, H / 2 + (sy - cy) * SH * s, s


rng = np.random.default_rng(3)
GRAIN = [cv2.resize(rng.normal(0, 7, (H // 3, W // 3)).astype(np.float32), (W, H)) for _ in range(6)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.15 - 0.75 * (((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2), 0.35, 1.0)
VIG3 = cv2.merge([VIG, VIG, VIG])
PUFF = cv2.GaussianBlur(np.pad(np.ones((60, 60), np.float32), 50), (0, 0), 22)
PUFF /= PUFF.max()
# runners at every door of the dead town (source coords on img 1)
DOORS = [(0.06, 0.53), (0.94, 0.53), (0.20, 0.525), (0.80, 0.52), (0.30, 0.515), (0.70, 0.512), (0.38, 0.507),
         (0.63, 0.505), (0.46, 0.502), (0.56, 0.502)]


def shake(t, amp):
    return (amp * (math.sin(t * 37.1) + 0.6 * math.sin(t * 61.7)), amp * (math.cos(t * 41.3) + 0.5 * math.sin(t * 53.9)))


def puffs(f, t, t0, cx, cy, zz):
    """breath clouds blooming at the doors, one after another, looping"""
    for i, (sx, sy) in enumerate(DOORS):
        st = t0 + 0.12 * i
        if t < st:
            continue
        ph = ((t - st) % 0.75) / 0.75
        ox, oy, s = to_out(sx, sy - 0.012, cx, cy, zz)
        persp = 0.35 + 1.7 * abs(sx - 0.5)
        size = int((50 + 130 * ph) * s * persp + 10)
        p = cv2.resize(PUFF, (size * 2, size))  # a wide breath cloud
        a = (1 - ph) * 0.8 * min(1, (t - st) / 0.15)
        x0, y0 = int(ox - size + 18 * s * ph * (1 if sx > 0.5 else -1)), int(oy - size * 0.8 - 90 * ph * s * persp)
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + 2 * size), min(H, y0 + size)
        if xa >= xb or ya >= yb:
            continue
        pp = p[ya - y0:yb - y0, xa - x0:xb - x0][..., None] * a
        f[ya:yb, xa:xb] = f[ya:yb, xa:xb] * (1 - pp) + np.array([235, 225, 215], np.float32) * pp
    return f


def town_wave(t, t0, dur=0.9):
    """img 1 with the lights dying in a wave from the vanishing point outwards (toward us)"""
    u = (t - t0) / dur
    alpha = np.clip((u - WAVE1) / 0.12, 0, 1)
    return IM[1] * (1 - alpha) + DARK1 * alpha


def shot(t):
    pulse = 0.0
    for ht in HUSS1:
        if 0 <= t - ht < 0.2:
            pulse = max(pulse, (1 - (t - ht) / 0.2) * 0.06)
    if t < T_SHOULD:  # hook: the moment from #1, both of them in frame
        u = t / T_SHOULD
        f = cam(IM[6], 0.52, 0.45, 1.02 + 0.14 * ease(u))
    elif t < T_IM:  # "I should know." slide up to the tall one
        u = (t - T_SHOULD) / (T_IM - T_SHOULD)
        f = cam(IM[6], 0.52 + 0.14 * ease(u * 1.5), 0.45 - 0.13 * ease(u * 1.5), 1.16 + 0.6 * ease(u * 1.5))
    elif t < T_NOW1:  # "I'm the one who replaced him." on his blank face
        u = (t - T_IM) / (T_NOW1 - T_IM)
        dx, dy = shake(t, 3)
        f = cam(IM[6], 0.66 + dx / SW, 0.32 + dy / SH, 1.9 + 0.25 * ease(u))
    elif t < T_GAMING:  # "Now I live in his room." the window
        u = (t - T_NOW1) / (T_GAMING - T_NOW1)
        f = cam(IM[7], 0.5, 0.42 - 0.05 * ease(u), 1.05 + 0.5 * ease(u))
    elif t < T_HIS:  # "Gaming. All night." monitor flicker, tight
        u = (t - T_GAMING) / (T_HIS - T_GAMING)
        fl = 1.0 + 0.10 * math.sin(t * 31) * math.sin(t * 7.3)
        f = cam(IM[7] * (1 + (fl - 1) * m7), 0.5, 0.37, 2.0 + 0.25 * ease(u))
    elif t < T_WAY:  # "His mom says I'm a" the family
        u = (t - T_HIS) / (T_WAY - T_HIS)
        f = cam(IM[3], 0.47, 0.5, 1.15 + 0.15 * ease(u))
    elif t < T_BUT:  # "way better son." punch on mom
        u = (t - T_WAY) / (T_BUT - T_WAY)
        f = cam(IM[3], 0.39, 0.47, 2.3 + 0.15 * ease(u))
    elif t < HUSS1[0]:  # "But every night, he runs past my window." the street from above
        u = (t - T_BUT) / (HUSS1[0] - T_BUT)
        f = cam(IM[1], 0.5, 0.52 + 0.08 * ease(u), 1.0 + 0.55 * ease(u))
    elif t < T_WAITING:  # huss x6: him, running
        dx, dy = shake(t, 6)
        f = cam(IM[2], 0.5 + dx / SW, 0.36 + dy / SH, 1.35 + pulse * 3)
    elif t < T_TONIGHT:  # "Waiting for me to stop." his eyes
        u = (t - T_WAITING) / (T_TONIGHT - T_WAITING)
        f = cam(IM[2], 0.5, 0.265, 2.5 + 0.3 * ease(u))
        f = f * 0.85 + f.mean(axis=2, keepdims=True) * 0.15
    elif t < T_WHOLE:  # "Tonight, the power went out." window, then off with a flicker
        u = (t - T_TONIGHT) / (T_WHOLE - T_TONIGHT)
        src = IM[7]
        if t >= T_OUT:
            k = int((t - T_OUT) / 0.06)
            src = DARK7 if (k >= 5 or k % 2 == 0) else IM[7]
        dx, dy = shake(t, 5 if t >= T_OUT else 0)
        f = cam(src, 0.5 + dx / SW, 0.38 + dy / SH, 1.4 + 0.3 * ease(u))
    elif t < T_STOPPED:  # "The whole town" goes dark in a wave
        u = (t - T_WHOLE) / (T_STOPPED - T_WHOLE)
        f = cam(town_wave(t, T_WHOLE, max(0.5, T_STOPPED - T_WHOLE)), 0.5, 0.5, 1.12 + 0.06 * ease(u))
    elif t < HUSS2[0]:  # "stopped moving." the family frozen in the dark
        u = (t - T_STOPPED) / (HUSS2[0] - T_STOPPED)
        f = cam(DARK3, 0.47, 0.5, 1.3 + 0.08 * ease(u))
    elif t < T_WASNT:  # huss x6 from everywhere: snap closer down the dead street on each one
        k = sum(1 for h in HUSS2 if t >= h)
        dx, dy = shake(t, 4)
        f = cam(DARK1, 0.5 + dx / SW, 0.5 + dy / SH, 1.12 + 0.11 * (k - 1))
        f = puffs(f, t, HUSS2[0], 0.5 + dx / SW, 0.5 + dy / SH, 1.12 + 0.11 * (k - 1))
    elif t < T_NOW2:  # "He wasn't the only one waiting." breath at every door
        u = (t - T_WASNT) / (T_NOW2 - T_WASNT)
        dx, dy = shake(t, 10 * max(0, 1 - u * 3))
        zz = 1.15 + 0.1 * ease(u)
        f = cam(DARK1, 0.5 + dx / SW, 0.5 + dy / SH, zz)
        f = puffs(f, t, T_WASNT - 0.3, 0.5 + dx / SW, 0.5 + dy / SH, zz)
    elif t < T_AND:  # "Now I'm the one outside." the tall one, alone in the fog
        u = (t - T_NOW2) / (T_AND - T_NOW2)
        f = cam(IM[5], 0.68, 0.52, 2.0 - 0.25 * ease(u))
        f = f * 0.8 + f.mean(axis=2, keepdims=True) * 0.2
    else:  # "And his mom wants the tall one back." power is back, the real kid at his screen
        u = (t - T_AND) / max(0.1, TOTAL - T_AND)
        punch = 0.35 if t >= T_TALL else 0.0
        f = cam(IM[7], 0.5, 0.39, 1.25 + punch + 0.25 * ease(u))
    if T_WASNT <= t < T_WASNT + 0.07:
        f = np.full_like(f, 255)
    return f


def post(f, i):
    f = f * VIG3 + GRAIN[i % 6][..., None]
    return np.clip(f, 0, 255).astype(np.uint8)


# ---------------- captions ----------------
GROUPS, cur = [], []
for s, e, w in W2:
    cur.append((s, e, w))
    if w[-1] in ",.?!" or len(cur) == 3:
        GROUPS.append(cur)
        cur = []
if cur:
    GROUPS.append(cur)
HOT = {"replaced.", "him.", "know.", "night.", "son.", "window.", "stop.", "out.", "moving.", "outside.", "tall", "back."}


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


POPS2 = [(-250, -330, 150), (230, -120, 120), (-170, 140, 170), (260, 300, 135), (-40, -520, 110), (40, 40, 190)]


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

    if t < 2.6:  # part tag
        a = min(1, t / 0.15) * min(1, (2.6 - t) / 0.2)
        draw_text(ctx, "PART 2", W / 2, 300, 76, (1, 0.85, 0.1), alpha=a)
    for k, ht in latest(HUSS1, 0.45):
        a = t - ht
        sc = 0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15)
        draw_text(ctx, "HUSS", W / 2 + (-140 if k % 2 else 140), 800 + 60 * (k % 3), 140, (1, 1, 1), scale=sc)
    # second set: from everywhere, so the pops pile up instead of replacing each other
    for k, ht in enumerate(HUSS2):
        a = t - ht
        if 0 <= a < 0.9 and t < T_WASNT:
            dx, dy, sz = POPS2[k % len(POPS2)]
            sc = 0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15)
            jx = math.sin(t * 90 + k) * 8
            al = 1.0 if a < 0.6 else (0.9 - a) / 0.3
            draw_text(ctx, "HUSS", W / 2 + dx + jx, 900 + dy, sz, (1, 0.15, 0.15), scale=sc, alpha=max(0, al))
    in_huss = any(0 <= t - h < 0.45 for h in HUSS1) or (HUSS2[0] <= t < T_WASNT)
    if not in_huss:
        for gi, g in enumerate(GROUPS):
            nxt = GROUPS[gi + 1][0][0] - 0.03 if gi + 1 < len(GROUPS) else 1e9
            if g[0][0] - 0.03 <= t < min(nxt, g[-1][1] + 0.6):  # hold through short pauses, no blank flicker
                txt = " ".join(w for _, _, w in g).upper().replace("...", "…")
                hot = any(w.lower() in HOT for _, _, w in g)
                pop = min(1, (t - g[0][0] + 0.03) / 0.08)
                col = (1, 0.85, 0.1) if hot else (1, 1, 1)
                if T_OUT <= t < T_NOW2:
                    col = (1, 0.2, 0.2)
                draw_text(ctx, txt, W / 2, 1260, 92 if len(txt) < 16 else 78, col, scale=0.8 + 0.2 * pop)
                break
    if t >= VO_END + 0.2:
        a = min(1, (t - VO_END - 0.2) / 0.25)
        draw_text(ctx, "PART 3?", W / 2, 1290, 150, (1, 0.85, 0.1), scale=0.7 + 0.3 * a, alpha=a)
        draw_text(ctx, "IN THIS TOWN #2", W / 2, 1440, 64, (1, 1, 1), alpha=a)
    surf.flush()
    return cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR)


def frame(i):
    t = i / FPS
    return captions(post(shot(t), i), t)


if __name__ == "__main__":
    mode = sys.argv[2] if len(sys.argv) > 2 else "test"
    info = {"TOTAL": round(TOTAL, 2), "VO_END": round(VO_END, 2), "HUSS1": [round(x, 2) for x in HUSS1],
            "HUSS2": [round(x, 2) for x in HUSS2], "OUT": round(T_OUT, 2), "WASNT": round(T_WASNT, 2)}
    print(json.dumps(info))
    json.dump([[round(s, 3), round(e, 3), w] for s, e, w in W2], open(D + "words_final.json", "w"))
    if mode == "test":
        ts = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else \
            [0.05, 0.6, T_SHOULD + 0.3, T_IM + 0.4, T_NOW1 + 0.5, T_GAMING + 0.3, T_HIS + 0.3, T_WAY + 0.3,
             T_BUT + 0.8, HUSS1[1] + 0.1, T_WAITING + 0.3, T_OUT - 0.1, T_OUT + 0.5, T_WHOLE + 0.4, T_STOPPED + 0.2,
             HUSS2[3] + 0.1, T_WASNT + 0.3, T_WASNT + 1.0, T_NOW2 + 0.4, T_AND + 0.3, T_TALL + 0.2, VO_END + 0.8,
             TOTAL - 0.1, TOTAL - 0.04]
        tiles = [cv2.resize(frame(int(x * FPS)), (270, 480)) for x in ts]
        while len(tiles) % 8:
            tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]
        cv2.imwrite(D + "test.jpg", np.vstack(rows))
        print("times", [round(x, 2) for x in ts])
    elif mode == "cover":  # the poster frame: both of them, the tall one's blank face, the hook in 3 words
        f = post(cam(IM[6], 0.55, 0.42, 1.12), 1)
        bgra = cv2.cvtColor(f, cv2.COLOR_BGR2BGRA)
        surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
        ctx = cairo.Context(surf)
        draw_text(ctx, "IN THIS TOWN", W / 2, 250, 96, (1, 1, 1))
        draw_text(ctx, "PART 2", W / 2, 375, 120, (1, 0.85, 0.1))
        draw_text(ctx, "I REPLACED HIM.", W / 2, 1500, 112, (1, 0.2, 0.2))
        surf.flush()
        cv2.imwrite(D + "cover.jpg", cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r",
                              str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                              "-pix_fmt", "yuv420p", D + "video_noaudio.mp4"], stdin=subprocess.PIPE)
        for i in range(int(TOTAL * FPS)):
            p.stdin.write(frame(i).tobytes())
        p.stdin.close()
        p.wait()
        print("done", TOTAL)
