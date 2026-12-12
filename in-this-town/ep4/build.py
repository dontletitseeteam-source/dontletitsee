"""IN THIS TOWN #4 - 'Snow Day'. 1080x1920, 30 fps.

0 credits: pictures made locally on the cloud CPU (localgen.py: DreamShaper XL Lightning, openrail++), a local Kokoro voice
(gen_vo.py, am_michael, sped up like #1-#3) and the paid #1 Adam huss take, pitched down = the snowman breathing on the glass.
New in #4 (after the 12-13 review: #1 died at second 3 on a dark, empty frame 1): a BRIGHT daylight frame 1 with the wrong body
whole and centred (a snowman taller than the house), frost growing on the window with every huss, breath fog on the glass,
a "$500" prize sticker, a pull-out reveal (base -> smile -> towering over the house), light snowfall in the day shots.

Usage:  python3 build.py <work_dir> test|video|cover [times]
work_dir holds segA.wav segB.wav (gen_vo.py), segA_words.json segB_words.json (whisper_words.py); pictures in IMGDIR (default ./img).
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
IMGDIR = os.environ.get("IMGDIR", os.path.join(HERE, "img"))

SCRIPT = {
    "A": "In this town, you never build a snowman taller than you. Because they don't stay in the yard. But the biggest "
         "snowman won five hundred bucks. So I got a ladder. Ten feet. Coal eyes. Coal smile. That night, I woke up at three. My room "
         "was dark. Something tall was blocking the window. Breathing.",
    "B": "By morning, it was back in the yard. Same smile. Just... taller than the house. Anyway, I won the five hundred "
         "bucks. It wants half.",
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


def merge_tokens(ww):
    """whisper splits o'clock into o + 'clock: glue tokens that start with an apostrophe to the previous word"""
    out = []
    for s, e, w in ww:
        if out and w.startswith("'"):
            out[-1] = [out[-1][0], e, out[-1][2] + w]
        else:
            out.append([s, e, w])
    return out


NUM = {"500": ["five", "hundred"], "10": ["ten"], "3": ["three"]}


def norm(w):
    return w.lower().strip(".,?!…'\"").replace("’", "'")


def align(ww, sw):
    """map whisper tokens onto the script words (difflib): numbers are spelled out ("500" -> five hundred, time split
    evenly), whisper's extra/hallucinated tokens are dropped, mis-heard words ("cold" for "coal") take the heard timing"""
    ex = []
    for s0, e0, w in ww:
        parts = NUM.get(norm(w).rstrip("."), None)
        if parts:
            d = (e0 - s0) / len(parts)
            ex += [[s0 + i * d, s0 + (i + 1) * d, p_] for i, p_ in enumerate(parts)]
        else:
            ex.append([s0, e0, w])
    import difflib
    a_ = [norm(w) for _, _, w in ex]
    b_ = [norm(w) for w in sw]
    tim = [None] * len(sw)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a_, b_, autojunk=False).get_opcodes():
        if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
            for d in range(j2 - j1):
                tim[j1 + d] = (ex[i1 + d][0], ex[i1 + d][1])
        elif op == "replace":
            s0, e0 = ex[i1][0], ex[i2 - 1][1]
            d = (e0 - s0) / (j2 - j1)
            for q in range(j2 - j1):
                tim[j1 + q] = (s0 + q * d, s0 + (q + 1) * d)
    for j in range(len(sw)):  # words whisper missed: squeeze between the neighbours
        if tim[j] is None:
            prv = tim[j - 1][1] if j > 0 and tim[j - 1] else 0.0
            nxt = next((tim[q][0] for q in range(j + 1, len(sw)) if tim[q]), prv + 0.3)
            tim[j] = (prv, prv + max(0.05, (nxt - prv) * 0.9))
    bad = [(sw[j], a_) for j in range(len(sw)) if tim[j] is None]
    assert not bad, bad
    return [(tim[j][0], tim[j][1], sw[j]) for j in range(len(sw))]


# ---------------- audio assembly ----------------
SEG, WORDS = {}, {}
for k in "AB":
    ff(D + f"seg{k}.wav", D + f"seg{k}_44.wav")
    SEG[k] = rd(D + f"seg{k}_44.wav")
    ww = merge_tokens(json.load(open(D + f"seg{k}_words.json")))
    sw = SCRIPT[k].replace("... ", "...").replace("...", "... ").split()
    WORDS[k] = align(ww, sw)  # script spelling + punctuation, whisper timing

ff(os.path.join(EP1, "huss_adam_raw.mp3"), D + "huss.wav")
ff(D + "huss.wav", D + "huss_it.wav",
   "asetrate=44100*0.80,aresample=44100,atempo=2.0,atempo=1.45,aecho=0.8:0.6:45|110:0.35|0.18")
hi = rd(D + "huss_it.wav")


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
    gap = np.zeros(int(0.08 * SR), np.float32)
    t = 0
    for a0, a1 in segs:
        starts.append(t / SR)
        piece = a[max(0, a0 - 200):a1 + 900].copy()  # keep the echo tail
        piece[:300] *= np.linspace(0, 1, 300)
        piece[-600:] *= np.linspace(1, 0, 600)
        out += [piece, gap]
        t += len(piece) + len(gap)
    return np.concatenate(out), starts


HZ, hzs = chop_huss(hi)


def z(sec):
    return np.zeros(int(sec * SR), np.float32)


order = [("A", SEG["A"]), ("pad", z(0.45)), ("HZ", HZ), ("pad", z(0.12)), ("B", SEG["B"])]
OFF, t = {}, 0.0
for name, sig in order:
    OFF.setdefault(name, t)
    t += len(sig) / SR
voice = np.concatenate([s for _, s in order])
HUSS = [OFF["HZ"] + s for s in hzs]
W2 = []
for k in "AB":
    W2 += [(s + OFF[k], e + OFF[k], w) for s, e, w in WORDS[k]]
VO_END = len(voice) / SR
TOTAL = VO_END + 1.9


def wt(word, nth=1, end=False):
    k = 0
    for s, e, w in W2:
        if w.lower().strip(".,?!…").rstrip(".") == word.lower():
            k += 1
            if k == nth:
                return e if end else s
    raise KeyError(word)


T_TALLER = wt("taller")
T_BECAUSE = wt("Because")
T_YARD = wt("yard")
T_BUT = wt("But")
T_FIVE = wt("five")
T_SO = wt("So")
T_TEN = wt("Ten")
T_COAL = wt("Coal")
T_COAL2 = wt("Coal", 2)
T_THAT = wt("That")
T_THREE = wt("three")
T_MY = wt("My")
T_DARK = wt("dark")
T_SOMETHING = wt("Something")
T_BREATH = wt("Breathing")
T_BY = wt("By")
T_SAME = wt("Same")
T_JUST = wt("Just")
T_TALLER2 = wt("taller", 2)
T_HOUSE = wt("house")
T_ANYWAY = wt("Anyway")
T_WANTS = wt("wants")
T_HALF = wt("half")

# ---------------- music (original) ----------------
n = int(TOTAL * SR)
mus = np.zeros(n, np.float32)
rng_a = np.random.default_rng(11)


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
k808 = (np.sin(2 * np.pi * (43 * tt + 90 * (1 - np.exp(-tt * 22)) / 22)) * np.exp(-tt * 3.0)).astype(np.float32)
k808 = np.tanh(2.2 * k808) * 0.9
ts = np.arange(int(0.25 * SR)) / SR
snare = (bp(rng_a.standard_normal(len(ts)).astype(np.float32), 1200, 7000) * np.exp(-ts * 16)
         + 0.4 * np.sin(2 * np.pi * 190 * ts) * np.exp(-ts * 25)).astype(np.float32)
# sleigh bells: a cluster of tiny high jingles
tj = np.arange(int(0.12 * SR)) / SR
jingle = np.zeros(len(tj), np.float32)
for f0, d0 in ((5200, 0.0), (6100, 0.006), (7300, 0.011), (4700, 0.017)):
    jj = np.sin(2 * np.pi * f0 * tj) * np.exp(-np.maximum(tj - d0, 0) * 55) * (tj >= d0)
    jingle += jj.astype(np.float32)
jingle = (jingle * 0.35 + bp(rng_a.standard_normal(len(tj)).astype(np.float32), 6000, 14000) * np.exp(-tj * 70) * 0.5).astype(np.float32)
tb = np.arange(int(0.8 * SR)) / SR


def mbox(f, dec=4.0):
    """music-box tine: bright partials, quick decay, slight detune (creepy)"""
    s = (np.sin(2 * np.pi * f * tb) + 0.35 * np.sin(2 * np.pi * f * 3.01 * tb) * np.exp(-tb * 9)
         + 0.18 * np.sin(2 * np.pi * f * 5.43 * tb) * np.exp(-tb * 16) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tb))
    return (s * np.exp(-tb * dec) * 0.32).astype(np.float32)


BPM = 140
s16 = 60 / BPM / 4
Bb, A_, G_, F_, D_ = 466.16, 440.0, 392.0, 349.23, 293.66
# 'Shchedryk' (Leontovych, 1916, public domain): the 4-note bell figure, in 3-beat cells laid over 4/4 (12 x 16ths)
CELL = {0: Bb, 4: A_, 6: Bb, 8: G_}
CELL_LOW = {0: G_, 4: F_, 6: G_, 8: D_}
BASS = [G_ / 4, G_ / 4, (Bb / 4), (F_ / 4)]


def sub(f, dur):
    tq = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * tq) * np.minimum(1, tq / 0.01) * np.exp(-tq * 1.2) * 0.5).astype(np.float32)


def beat(buf, t0, t1, gain=1.0, sparse=False, box=True, drums=True, low=False):
    k = 0
    t = t0
    while t < t1:
        i = k % 32
        if drums:
            if i in (0, 10, 16, 22, 27) and not (sparse and i in (10, 27)):
                add(buf, k808, t, 0.8 * gain)
            if i in (8, 24):
                add(buf, snare, t, 0.42 * gain)
            if not sparse and i % 2 == 0:
                add(buf, jingle, t, 0.20 * gain)
            if i == 0:
                add(buf, sub(BASS[(k // 32) % 4], 1.6), t, 0.35 * gain)
        if box:
            c = k % 12
            nf = (CELL_LOW if low else CELL).get(c)
            if nf:
                add(buf, mbox(nf), t, 0.30 * gain)
                if not low and (k // 12) % 2 == 1:
                    add(buf, mbox(nf * 2), t, 0.10 * gain)
        k += 1
        t += s16


def wind(dur, g=1.0, seed=0):
    """winter wind: band-passed noise with a slow swell"""
    m = int(dur * SR)
    r = np.random.default_rng(40 + seed)
    w = bp(r.standard_normal(m).astype(np.float32), 250, 1400)
    tw = np.arange(m) / SR
    sw = 0.55 + 0.45 * np.sin(2 * np.pi * 0.23 * tw + seed) * np.sin(2 * np.pi * 0.07 * tw + 1.3)
    return (w * sw * 0.06 * g).astype(np.float32)


def crunch(g=1.0, seed=0):
    """one heavy footstep in snow: low thud + crunchy grit"""
    r = np.random.default_rng(70 + seed)
    L = int(0.32 * SR)
    tq = np.arange(L) / SR
    grit = bp(r.standard_normal(L).astype(np.float32), 900, 5000) * (r.random(L) > 0.55) * np.exp(-tq * 9)
    thud = np.sin(2 * np.pi * 55 * tq) * np.exp(-tq * 14)
    return ((0.5 * grit + 0.8 * thud) * g).astype(np.float32)


def frost(g=1.0, seed=0):
    """ice crackle: dense tiny high clicks, like glass freezing"""
    r = np.random.default_rng(90 + seed)
    L = int(0.45 * SR)
    out = np.zeros(L, np.float32)
    for _ in range(60):
        p_ = int(r.uniform(0, L - 300))
        cl = r.standard_normal(80).astype(np.float32) * np.exp(-np.arange(80) / 12).astype(np.float32)
        out[p_:p_ + 80] += cl * r.uniform(0.05, 0.25)
    return bp(out, 3000, 12000) * g


# day: the beat + Shchedryk music box (our sound since #3) + sleigh-bell hats, wind under it
beat(mus, 0.0, T_THAT, 1.0)
add(mus, wind(T_THAT + 0.5, 1.0, 1), 0.0, 0.8)
# a cash-register style ding on "five hundred bucks" (two bell tines)
add(mus, mbox(1318.5, 6), T_FIVE, 0.9)
add(mus, mbox(1760.0, 6), T_FIVE + 0.09, 0.7)
# "That night": the beat falls away, the box alone and low
k = 0
t_m = T_THAT
while t_m < T_DARK:
    nf = CELL_LOW.get(k % 12)
    if nf:
        add(mus, mbox(nf * 0.996, 3.0), t_m, 0.26)
    k += 1
    t_m += s16 * 1.2
# "My room was dark.": tape-stop + low thump (the streetlight is gone)
seg = mus[int((T_DARK - 0.5) * SR):int(T_DARK * SR)].copy()
mus[int((T_DARK - 0.5) * SR):] = 0
rate = np.linspace(1.0, 0.05, int(0.9 * SR))
pos = np.cumsum(rate)
pos = pos[pos < len(seg) - 1]
tape = np.interp(pos, np.arange(len(seg)), seg).astype(np.float32) * np.linspace(1, 0, len(pos))
add(mus, tape, T_DARK - 0.5, 1.0)
tz = np.arange(int(0.6 * SR)) / SR
add(mus, (np.sin(2 * np.pi * 48 * tz) * np.exp(-tz * 6) * 0.6).astype(np.float32), T_DARK, 0.7)
# the window: a dark drone, wind outside, heavy steps in the snow coming closer, then ice crackle on every huss
t_dr0 = T_DARK + 0.1
td = np.arange(int((T_BY - t_dr0 + 0.2) * SR)) / SR
drone = (0.10 * np.sin(2 * np.pi * 49 * td) + 0.05 * np.sin(2 * np.pi * 73.4 * td)) * np.minimum(1, td / 0.8)
add(mus, drone.astype(np.float32), t_dr0)
add(mus, wind(T_BY - t_dr0, 1.3, 2), t_dr0)
for j in range(4):
    add(mus, crunch(0.55 + 0.15 * j, j), T_DARK + 0.25 + j * 0.42)
for j, t_ in enumerate(HUSS):  # the glass freezes a little more on every breath
    add(mus, frost(0.8, j), t_ + 0.05)
# morning: the box alone, slow, a little detuned
k = 0
t_m = T_BY
while t_m < T_JUST - 0.1:
    nf = CELL.get(k % 12)
    if nf:
        add(mus, mbox(nf * 0.997, 3.0), t_m, 0.22)
    k += 1
    t_m += s16 * 1.35
add(mus, wind(T_ANYWAY - T_BY, 0.8, 3), T_BY)
# reveal on "taller than the house": hit + reverse swell before it
add(mus, k808, T_TALLER2, 1.5)
add(mus, bp(rng_a.standard_normal(int(0.6 * SR)).astype(np.float32), 200, 6000) * np.exp(-np.arange(int(0.6 * SR)) / SR * 5).astype(np.float32), T_TALLER2, 0.6)
sw_ = np.arange(int(1.0 * SR)) / SR
add(mus, (bp(rng_a.standard_normal(len(sw_)).astype(np.float32), 500, 8000) * ((sw_ / sw_[-1]) ** 3).astype(np.float32)), T_TALLER2 - 1.0, 0.35)
beat(mus, T_ANYWAY, TOTAL, 0.85, sparse=True)

vbuf = np.zeros(n, np.float32)
add(vbuf, voice, 0.0, 1.0)
venv = np.convolve(np.abs(vbuf), np.ones(int(0.05 * SR)) / int(0.05 * SR), "same")
venv = np.convolve(venv, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")  # smooth attack/release
duck = 1.0 - 0.45 * np.clip(venv / 0.03, 0, 1)  # music ~5 dB under the words, back up in the gaps
mix = mus * 0.55 * duck
add(mix, voice, 0.0, 1.0)
for t_ in HUSS:  # low hits under each huss at the window
    add(mix, k808, t_, 0.25)
mix /= np.max(np.abs(mix)) * 1.08
pcm = (np.clip(mix, -1, 1) * 32000).astype(np.int16)
with wave.open(D + "mix.wav", "wb") as w_:
    w_.setnchannels(1)
    w_.setsampwidth(2)
    w_.setframerate(SR)
    w_.writeframes(pcm.tobytes())

# ---------------- pictures ----------------
SW, SH = 1296, 2304
KEYS = json.load(open(os.path.join(HERE, "shots.json")))  # role -> image file stem
SP = json.load(open(os.path.join(HERE, "spots.json")))  # where things are in each picture (normalized), set after looking


def load(stem):
    pth = os.path.join(IMGDIR, stem + ".png")
    im = cv2.imread(pth if os.path.exists(pth) else os.path.join(IMGDIR, stem + ".jpg"))
    im = cv2.resize(im, (SW, SH), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    bl = cv2.GaussianBlur(im, (0, 0), 1.6)
    return np.clip(im + 0.55 * (im - bl), 0, 255)  # light unsharp after the upscale


IM = {r: load(s) for r, s in KEYS.items()}
yy_s, xx_s = np.mgrid[0:SH, 0:SW].astype(np.float32)


def smooth(x, a, b):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


NIGHT = np.array([1.12, 0.92, 0.80], np.float32)  # BGR: colder
rng_n = np.random.default_rng(5)
NOISE = [cv2.resize(rng_n.random((12, 7)).astype(np.float32), (SW, SH), interpolation=cv2.INTER_CUBIC)[..., None]
         for _ in range(8)]


def make_frost():
    """screen-space frost on the glass: branching ice ferns growing in from the frame edges + a milky film"""
    r = np.random.default_rng(21)
    veins = np.zeros((H, W), np.float32)

    def fern(x, y, ang, L, depth):
        if depth == 0 or L < 6:
            return
        x2, y2 = x + L * math.cos(ang), y + L * math.sin(ang)
        cv2.line(veins, (int(x), int(y)), (int(x2), int(y2)), 0.35 + 0.2 * depth, 1, cv2.LINE_AA)
        for f_ in (0.35, 0.65, 1.0):
            bx, by = x + (x2 - x) * f_, y + (y2 - y) * f_
            for sgn in (-1, 1):
                if r.random() < 0.8:
                    fern(bx, by, ang + sgn * r.uniform(0.7, 1.1), L * r.uniform(0.3, 0.45), depth - 1)

    for _ in range(170):
        side = r.integers(4)
        if side == 0:
            x, y, ang = r.uniform(0, W), 0, math.pi / 2
        elif side == 1:
            x, y, ang = r.uniform(0, W), H, -math.pi / 2
        elif side == 2:
            x, y, ang = 0, r.uniform(0, H), 0.0
        else:
            x, y, ang = W, r.uniform(0, H), math.pi
        fern(x, y, ang + r.uniform(-0.6, 0.6), r.uniform(120, 380), 3)
    veins = np.clip(cv2.GaussianBlur(veins, (0, 0), 0.8) * 1.6, 0, 1)
    film = cv2.GaussianBlur(r.random((H, W)).astype(np.float32), (0, 0), 3) * 0.5 + 0.5
    ex = np.abs(xx - W / 2) / (W / 2)
    ey = np.abs(yy - H / 2) / (H / 2)
    edge = np.maximum(ex, ey * 0.92)  # 0 centre .. 1 edge
    return veins, film, edge


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def cam(img, cx, cy, zz, rot=0.0):
    """centre (cx,cy) in normalized source coords, zoom zz (1 = 1080 px shows 83% of the source width)"""
    s = zz * W / (SW * 0.8333)
    hw, hh = W / 2 / s, H / 2 / s  # keep the view inside the picture (no mirrored edges)
    cx = min(max(cx * SW, hw), SW - hw) / SW if hw < SW / 2 else 0.5
    cy = min(max(cy * SH, hh), SH - hh) / SH if hh < SH / 2 else 0.5
    M = cv2.getRotationMatrix2D((cx * SW, cy * SH), rot, s)
    M[0, 2] += W / 2 - cx * SW
    M[1, 2] += H / 2 - cy * SH
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


rng = np.random.default_rng(3)
GRAIN = [cv2.resize(rng.normal(0, 7, (H // 3, W // 3)).astype(np.float32), (W, H)) for _ in range(6)]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.12 - 0.5 * (((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2), 0.6, 1.0)  # lighter than #3: the day shots must stay bright
VIG3 = cv2.merge([VIG, VIG, VIG])
FLAKES = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 6), rng.uniform(70, 160), rng.uniform(0, 6.28)) for _ in range(120)]
FV, FF, FE = make_frost()


def particles(f, t, pts, col, alpha, wind=25):
    for x0, y0, r, v, ph in pts:
        x = (x0 + wind * t + 14 * math.sin(t * 1.3 + ph)) % W
        y = (y0 + v * t) % H
        rr = int(r)
        cv2.circle(f, (int(x), int(y)), rr, col, -1, lineType=cv2.LINE_AA)
    return f


def eyelids(f, c):
    """POV blink: dark lids close from top and bottom, c = 0 open .. 1 shut"""
    if c <= 0.001:
        return f
    lid = np.zeros((H, W), np.float32)
    k = c * H / 2 * 1.08
    xs = np.arange(W)
    curve = 140 * (1 - ((xs - W / 2) / (W / 2)) ** 2)
    top = (k + curve * c).astype(int)
    bot = (H - k - curve * c).astype(int)
    for x in range(0, W, 4):
        lid[:max(0, top[x]), x:x + 4] = 1
        lid[min(H, bot[x]):, x:x + 4] = 1
    lid = cv2.GaussianBlur(lid, (0, 0), 25)[..., None]
    return f * (1 - lid) + np.array([8, 6, 10], np.float32) * lid


def shake(t, amp):
    return (amp * (math.sin(t * 37.1) + 0.6 * math.sin(t * 61.7)), amp * (math.cos(t * 41.3) + 0.5 * math.sin(t * 53.9)))



CAM_NOW = {}


def to_screen(px, py, cx, cy, zz):
    """where a point of the picture (normalized) lands on screen for cam(cx, cy, zz) (same clamping as cam)"""
    s_ = zz * W / (SW * 0.8333)
    hw, hh = W / 2 / s_, H / 2 / s_
    cx = min(max(cx * SW, hw), SW - hw) / SW if hw < SW / 2 else 0.5
    cy = min(max(cy * SH, hh), SH - hh) / SH if hh < SH / 2 else 0.5
    return (px - cx) * SW * s_ + W / 2, (py - cy) * SH * s_ + H / 2, s_


def lerp2(a, b, u):
    return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u


def frosted(f, amt, t):
    """frost closes in from the frame edges as amt goes 0 -> 1, the veins sparkle a little"""
    if amt <= 0.001:
        return f
    reach = 1.0 - 0.5 * amt  # where the frost front is (1 = only the very edge); the face stays visible
    m = smooth(FE + 0.10 * (FF - 0.75) + 0.12 * FV, reach - 0.14, reach + 0.04)[..., None]
    sp = 0.85 + 0.15 * math.sin(t * 17)
    milk = cv2.GaussianBlur(f, (0, 0), 6) * 0.55 + np.array([235, 228, 220], np.float32) * 0.45
    out = f * (1 - 0.7 * m) + milk * 0.7 * m
    return np.clip(out + (FV[..., None] * np.clip(m * 1.6, 0, 1) * 85 * sp), 0, 255)


def fog(f, cx, cy, a):
    """the breath on the glass: a soft white bloom"""
    if a <= 0.01:
        return f
    g = np.exp(-(((xx - cx * W) / (W * 0.22)) ** 2 + ((yy - cy * H) / (H * 0.10)) ** 2))[..., None] * a
    return f * (1 - 0.6 * g) + np.array([238, 236, 232], np.float32) * 0.6 * g


def shot(t):
    pulse = 0.0
    for ht in HUSS:
        if 0 <= t - ht < 0.2:
            pulse = max(pulse, (1 - (t - ht) / 0.2) * 0.06)
    snow = False
    if t < T_BECAUSE:  # HOOK: the whole snowman, taller than the house, bright; push in, snap on "taller"
        u = t / T_BECAUSE
        cx, cy = lerp2(SP["hook_start"], SP["hook_end"], ease(u))
        zz = 1.0 + 0.22 * ease(u) + (0.14 * ease((t - T_TALLER) / 0.12) if t >= T_TALLER else 0)
        f = cam(IM["giant"], cx, cy, zz)
        CAM_NOW["hook"] = (cx, cy, zz)
        snow = True
    elif t < T_BUT:  # "Because they don't stay in the yard." every snowman on the street faces one house
        u = (t - T_BECAUSE) / (T_BUT - T_BECAUSE)
        cx, cy = lerp2(SP["street_start"], SP["street_end"], ease(u))
        f = cam(IM["street"], cx, cy, 1.15 + 0.35 * ease(u))
        snow = True
    elif t < T_SO:  # "But the biggest snowman won five hundred bucks."
        u = (t - T_BUT) / (T_SO - T_BUT)
        cx, cy = SP["ladder_wide"]
        f = cam(IM["ladder"], cx, cy, 1.0 + 0.12 * ease(u))
        snow = True
    elif t < T_TEN:  # "So I got a ladder." tilt up the ladder to the kid
        u = (t - T_SO) / (T_TEN - T_SO)
        cx, cy = lerp2(SP["ladder_low"], SP["ladder_kid"], ease(u))
        f = cam(IM["ladder"], cx, cy, 1.55)
        snow = True
    elif t < T_COAL:  # "Ten feet." punch on the head
        u = (t - T_TEN) / (T_COAL - T_TEN)
        dx, dy = shake(t, 6 * max(0, 1 - u * 3))
        cx, cy = SP["ladder_head"]
        f = cam(IM["ladder"], cx + dx / SW, cy + dy / SH, 1.75 + 0.1 * ease(u))
        snow = True
    elif t < T_COAL2:  # "Coal eyes." on the eyes
        u = (t - T_COAL) / (T_COAL2 - T_COAL)
        cx, cy = SP["ladder_eyes"]
        f = cam(IM["ladder"], cx, cy, 2.4 + 0.15 * ease(u))
    elif t < T_THAT:  # "Coal smile." tighter on the coal
        u = (t - T_COAL2) / (T_THAT - T_COAL2)
        cx, cy = SP["ladder_smile"]
        f = cam(IM["ladder"], cx, cy, 2.5 + 0.2 * ease(u))
    elif t < T_MY:  # "That night, I woke up at three." the kid awake in bed
        u = (t - T_THAT) / (T_MY - T_THAT)
        cx, cy = SP["bed_face"]
        f = cam(IM["bed"], cx, cy + 0.03 * (1 - ease(u)), 1.3 + 0.35 * ease(u))
    elif t < T_SOMETHING:  # "My room was dark." the light drains, look toward the window
        u = (t - T_MY) / (T_SOMETHING - T_MY)
        cx, cy = lerp2(SP["bed_face"], SP["bed_look"], ease(u))
        f = cam(IM["bed"] if t < T_DARK else IM["bedb"], cx, cy, 1.65 - 0.2 * ease(u))  # the moon goes: something is there
        f = f * (1 - 0.5 * ease((t - T_DARK) / 0.25)) * NIGHT ** ease((t - T_DARK) / 0.25)
    elif t < HUSS[0]:  # "Something tall was blocking the window. Breathing."
        u = (t - T_SOMETHING) / (HUSS[0] - T_SOMETHING)
        cx, cy = lerp2(SP["win_start"], SP["win_face"], ease(u))
        f = cam(IM["win"], cx, cy, 1.0 + 0.18 * ease(u))
    elif t < T_BY:  # huss x6: snap closer on each, the glass frosts over, the breath blooms
        k = sum(1 for h in HUSS if t >= h)
        cx, cy = SP["win_face"]
        dx, dy = shake(t, 5)
        f = cam(IM["win"], cx + dx / SW, cy + dy / SH, 1.18 + 0.07 * k + pulse * 3)
        last = max(h for h in HUSS if t >= h)
        f = fog(f, SP["fog"][0], SP["fog"][1], 0.9 * math.exp(-(t - last) * 2.2))
        f = frosted(f, min(1, (k - 1 + min(1, (t - last) / 0.25)) / 6), t)
    elif t < T_SAME:  # "By morning, it was back in the yard." daylight, the base in the yard (the height still hidden)
        u = (t - T_BY) / (T_SAME - T_BY)
        cx, cy = lerp2(SP["g2_base"], SP["g2_base2"], ease(u))
        f = cam(IM["giant2"], cx, cy, 1.7 - 0.1 * ease(u))
        snow = True
    elif t < T_JUST:  # "Same smile." the face
        u = (t - T_SAME) / (T_JUST - T_SAME)
        cx, cy = SP["g2_face"]
        f = cam(IM["giant2"], cx, cy, 2.2 + 0.15 * ease(u))
        snow = True
    elif t < T_ANYWAY:  # "Just... taller than the house." REVEAL: pull out to the whole tower over the house
        u = ease((t - T_JUST) / max(0.2, T_TALLER2 + 0.25 - T_JUST))
        cx, cy = lerp2(SP["g2_face"], SP["g2_wide"], u)
        dx, dy = shake(t, 10 * max(0, 1 - (t - T_TALLER2) / 0.6)) if t >= T_TALLER2 else (0, 0)
        f = cam(IM["giant2"], cx + dx / SW, cy + dy / SH, 2.2 - 1.2 * u)
        snow = True
    elif t < T_WANTS:  # "Anyway, I won the five hundred bucks."
        u = (t - T_ANYWAY) / (T_WANTS - T_ANYWAY)
        cx, cy = SP["cash_kid"]
        f = cam(IM["cash"], cx, cy, 1.15 + 0.1 * ease(u))
    else:  # "It wants half." push to the thing in the window, held for the end card
        u = (t - T_WANTS) / max(0.1, TOTAL - 1.0 - T_WANTS)
        cx, cy = lerp2(SP["cash_kid"], SP["cash_head"], ease(min(1, u * 1.6)))
        f = cam(IM["cash"], cx, cy, 1.25 + 0.55 * ease(min(1, u * 1.6)))
    if snow:
        f = particles(f, t, FLAKES, (250, 250, 252), 1.0)
    if T_TALLER2 <= t < T_TALLER2 + 0.07 or T_BY <= t < T_BY + 0.05:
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
HOT = {"taller", "yard.", "bucks.", "ladder.", "smile.", "three.", "dark.", "window.", "breathing.", "house.", "half."}


def draw_text(ctx, txt, cx, cy, size, fill, scale=1.0, alpha=1.0, stroke=0.17):
    ctx.save()
    ctx.select_font_face("Inter Display", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    ext = ctx.text_extents(txt)
    if ext[4] * scale > W - 80:  # never wider than the frame
        scale = (W - 80) / ext[4]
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


def sticker(ctx, cx, cy, sc):
    """gold prize badge: '1ST PLACE / $500'"""
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(-0.16)
    ctx.scale(sc, sc)
    n_ = 16
    ctx.move_to(150, 0)
    for i in range(1, 2 * n_ + 1):
        r = 150 if i % 2 == 0 else 128
        ang = math.pi * i / n_
        ctx.line_to(r * math.cos(ang), r * math.sin(ang))
    ctx.close_path()
    ctx.set_source_rgb(0, 0, 0)
    ctx.set_line_width(14)
    ctx.stroke_preserve()
    ctx.set_source_rgb(1, 0.78, 0.1)
    ctx.fill()
    ctx.restore()
    draw_text(ctx, "1ST PLACE", cx, cy - 46, 40, (1, 1, 1), scale=sc, stroke=0.2)
    draw_text(ctx, "$500", cx, cy + 22, 92, (1, 1, 1), scale=sc, stroke=0.2)


POPS = [(-250, -330, 150), (230, -120, 120), (-170, 140, 170), (260, 300, 135), (-40, -520, 110), (40, 40, 190)]
CAP_Y = int(os.environ.get("CAP_Y", "1260"))


def captions(f, t):
    bgra = cv2.cvtColor(f, cv2.COLOR_BGR2BGRA)
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    ctx = cairo.Context(surf)
    if t < 2.4:  # series tag
        a = min(1, t / 0.15) * min(1, (2.4 - t) / 0.2)
        draw_text(ctx, "IN THIS TOWN #4", W / 2, 1610, 70, (1, 0.85, 0.1), alpha=a)  # below the captions: the head is up top
    for k, ht in enumerate(HUSS):  # outside the glass: the pops pile up
        a = t - ht
        if 0 <= a < 0.9 and t < T_BY + 0.1:
            dx, dy, sz = POPS[k % len(POPS)]
            sc = 0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15)
            jx = math.sin(t * 90 + k) * 8
            al = 1.0 if a < 0.6 else (0.9 - a) / 0.3
            draw_text(ctx, "HUSS", W / 2 + dx + jx, 900 + dy, sz, (1, 0.15, 0.15), scale=sc, alpha=max(0, al))
    in_huss = HUSS[0] <= t < T_BY - 0.05
    if not in_huss and t < VO_END + 0.15:
        for gi, g in enumerate(GROUPS):
            nxt = GROUPS[gi + 1][0][0] - 0.03 if gi + 1 < len(GROUPS) else 1e9
            if g[0][0] - 0.03 <= t < min(nxt, g[-1][1] + 0.6):  # hold through short pauses, no blank flicker
                txt = " ".join(w for _, _, w in g).upper().replace("...", "…")
                hot = any(w.lower() in HOT for _, _, w in g)
                pop = min(1, (t - g[0][0] + 0.03) / 0.08)
                col = (1, 0.85, 0.1) if hot else (1, 1, 1)
                if T_DARK <= t < T_BY or T_JUST <= t < T_ANYWAY or t >= T_WANTS:
                    col = (1, 0.2, 0.2)
                draw_text(ctx, txt, W / 2, CAP_Y, 92 if len(txt) < 16 else 78, col, scale=0.8 + 0.2 * pop)
                break
    if 0.25 <= t < T_BECAUSE and "hook" in CAM_NOW:  # meme red circle on the head, in the first second
        hx, hy, hr = SP["hook_head"]
        sx, sy, s_ = to_screen(hx, hy, *CAM_NOW["hook"])
        a = min(1, (t - 0.25) / 0.12)
        rad = hr * SW * s_ * 1.45 * (0.8 + 0.2 * a)
        ctx.save()
        ctx.set_line_width(22)
        ctx.set_source_rgba(0, 0, 0, a)
        ctx.arc(sx, sy, rad, 0, 2 * math.pi * a)
        ctx.stroke()
        ctx.set_line_width(13)
        ctx.set_source_rgba(1, 0.12, 0.12, a)
        ctx.arc(sx, sy, rad, 0, 2 * math.pi * a)
        ctx.stroke()
        ctx.restore()
    if T_FIVE <= t < T_SO + 0.35:  # the prize sticker
        a = t - T_FIVE
        sc = 0.5 + 0.62 * min(1, a / 0.08) - 0.12 * min(1, max(0, a - 0.08) / 0.12)
        sticker(ctx, W * 0.74, 560, sc)
    if t >= VO_END + 0.2:
        a = min(1, (t - VO_END - 0.2) / 0.25)
        draw_text(ctx, "PART 2?", W / 2, CAP_Y + 30, 150, (1, 0.85, 0.1), scale=0.7 + 0.3 * a, alpha=a)
        draw_text(ctx, "IN THIS TOWN #4", W / 2, CAP_Y + 180, 64, (1, 1, 1), alpha=a)
    surf.flush()
    return cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR)


def frame(i):
    t = i / FPS
    return captions(post(shot(t), i), t)


if __name__ == "__main__":
    mode = sys.argv[2] if len(sys.argv) > 2 else "test"
    info = {"TOTAL": round(TOTAL, 2), "VO_END": round(VO_END, 2), "HUSS": [round(x, 2) for x in HUSS],
            "DARK": round(T_DARK, 2), "TALLER2": round(T_TALLER2, 2)}
    print(json.dumps(info))
    json.dump([[round(s, 3), round(e, 3), w] for s, e, w in W2], open(D + "words_final.json", "w"))
    if mode == "test":
        ts = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else \
            [0.0, 0.5, 1.2, T_TALLER + 0.2, T_BECAUSE + 0.3, T_YARD, T_BUT + 0.3, T_FIVE + 0.3, T_SO + 0.3, T_TEN + 0.2,
             T_COAL + 0.2, T_COAL2 + 0.2, T_THAT + 0.3, T_THREE, T_DARK + 0.4, T_SOMETHING + 0.4, T_BREATH + 0.1, HUSS[1] + 0.05,
             HUSS[3] + 0.1, HUSS[5] + 0.2, T_BY + 0.3, T_SAME + 0.3, T_JUST + 0.2, T_TALLER2 + 0.3, T_HOUSE + 0.3,
             T_ANYWAY + 0.4, T_WANTS + 0.2, T_HALF + 0.3, VO_END + 0.8]
        tiles = [cv2.resize(frame(int(x * FPS)), (270, 480)) for x in ts]
        while len(tiles) % 8:
            tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]
        cv2.imwrite(D + "test.jpg", np.vstack(rows))
        print("times", [round(x, 2) for x in ts])
    elif mode == "cover":  # poster frame: the snowman taller than the house, the hook in 4 words
        cx, cy = SP["cover"]
        f = post(cam(IM["giant"], cx, cy, 1.0), 1)
        bgra = cv2.cvtColor(f, cv2.COLOR_BGR2BGRA)
        surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
        ctx = cairo.Context(surf)
        cy_ = int(os.environ.get("COVER_Y", "1250"))  # inside the 3:4 grid crop (y 240-1680); the face stays clear up top
        draw_text(ctx, "TALLER THAN THE HOUSE.", W / 2, cy_, 96, (1, 0.2, 0.2))
        draw_text(ctx, "IN THIS TOWN #4", W / 2, cy_ + 140, 84, (1, 1, 1))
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
