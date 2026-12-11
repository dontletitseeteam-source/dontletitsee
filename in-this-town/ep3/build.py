"""IN THIS TOWN #3 - 'Fire Watch' (Christmas). 1080x1920, 30 fps.

0 credits: pictures made locally on the cloud CPU (localgen.py: DreamShaper XL Lightning, openrail++), a local Kokoro voice
(gen_vo.py, am_michael, sped up like #1/#2) and the paid #1 Adam huss take, pitched down = the thing in the chimney.
New in #3: a Christmas setting (topical), living fire + twinkling lights done on the pictures, the fire dying on the
picture, falling snow and soot, an original trap beat with a music-box ostinato on the public-domain 'Shchedryk' (1916)
motif, sleigh-bell hats.

Usage:  python3 build.py <work_dir> test|video|cover [times]
work_dir holds segA.wav segB.wav (gen_vo.py), segA_words.json segB_words.json (whisper_words.py) and img/<key>.png.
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
IMGDIR = os.environ.get("IMGDIR", D + "img")

SCRIPT = {
    "A": "In this town, Christmas week, you keep the fire burning all night. Because what comes down the chimney... "
         "isn't Santa. It's taller. We take shifts. Last night, the four o'clock shift was mine. Easy. I'd just game "
         "till sunrise. Then my controller died. So I closed my eyes. One second. The fire went out.",
    "B": "Something was squeezing down the chimney. In the morning, Dad was gone. But we had a new one. Mom says he "
         "doesn't even need a ladder for the star.",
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


# ---------------- audio assembly ----------------
SEG, WORDS = {}, {}
for k in "AB":
    ff(D + f"seg{k}.wav", D + f"seg{k}_44.wav")
    SEG[k] = rd(D + f"seg{k}_44.wav")
    ww = merge_tokens(json.load(open(D + f"seg{k}_words.json")))
    sw = SCRIPT[k].replace("... ", "...").replace("...", "... ").split()
    assert len(ww) == len(sw), (k, len(ww), len(sw), [w[2] for w in ww])
    WORDS[k] = [(s, e, t) for (s, e, _), t in zip(ww, sw)]  # script spelling + punctuation, whisper timing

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


T_BECAUSE = wt("Because")
T_ISNT = wt("isn't")
T_TALLER = wt("It's")
T_WE = wt("We")
T_LAST = wt("Last")
T_EASY = wt("Easy")
T_THEN = wt("Then")
T_SO = wt("So")
T_ONE = wt("One")
T_FIRE = [w for w in W2 if w[2] == "The" and w[0] > wt("fire", 2) - 1.0][0][0]  # "The fire went out."
T_OUT = wt("out", 1)
T_SOMETHING = wt("Something")
T_MORNING = wt("In", 2)
T_GONE = wt("gone", 1, end=True)
T_BUT = wt("But")
T_NEW = wt("new")
T_MOM = wt("Mom")
T_LADDER = wt("ladder")
T_STAR = wt("star")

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


def crackle(dur, dens=40, g=1.0):
    """fire crackle: random pops + a soft roar"""
    m = int(dur * SR)
    out = bp(rng_a.standard_normal(m).astype(np.float32), 80, 700) * 0.05
    for _ in range(int(dur * dens)):
        p = int(rng_a.uniform(0, m - 2000))
        L = int(rng_a.uniform(60, 700))
        pop = rng_a.standard_normal(L).astype(np.float32) * np.exp(-np.arange(L) / (L / 4)).astype(np.float32)
        out[p:p + L] += pop * rng_a.uniform(0.05, 0.35)
    return out * g


# intro: muffled box + fire, beat from the first word (the hook needs energy, not a slow fade)
beat(mus, 0.0, T_OUT, 1.0)
add(mus, crackle(T_OUT + 0.3, 30), 0.0, 0.55)
# tape-stop on "went out" + the fire dying (hiss + low thump)
seg = mus[int((T_OUT - 0.5) * SR):int(T_OUT * SR)].copy()
mus[int((T_OUT - 0.5) * SR):] = 0
rate = np.linspace(1.0, 0.05, int(0.9 * SR))
pos = np.cumsum(rate)
pos = pos[pos < len(seg) - 1]
tape = np.interp(pos, np.arange(len(seg)), seg).astype(np.float32) * np.linspace(1, 0, len(pos))
add(mus, tape, T_OUT - 0.5, 1.0)
th_ = np.arange(int(1.4 * SR)) / SR
add(mus, (bp(rng_a.standard_normal(len(th_)).astype(np.float32), 2000, 9000) * np.exp(-th_ * 2.5) * 0.25).astype(np.float32), T_OUT, 0.7)
tz = np.arange(int(0.6 * SR)) / SR
add(mus, (np.sin(2 * np.pi * 48 * tz) * np.exp(-tz * 6) * 0.6).astype(np.float32), T_OUT, 0.7)
# the chimney: dark drone + brick scrapes under the huss and "something was squeezing down"
t_dr0 = T_OUT + 0.2
td = np.arange(int((T_MORNING - t_dr0 + 0.2) * SR)) / SR
drone = (0.10 * np.sin(2 * np.pi * 49 * td) + 0.05 * np.sin(2 * np.pi * 73.4 * td)) * np.minimum(1, td / 0.8)
add(mus, drone.astype(np.float32) + bp(rng_a.standard_normal(len(td)).astype(np.float32), 60, 400) * 0.03, t_dr0)
for j in range(7):
    ts_ = T_SOMETHING - 0.4 + j * 0.42
    L = int(0.35 * SR)
    scr = bp(rng_a.standard_normal(L).astype(np.float32), 300, 2500) * np.sin(np.linspace(0, np.pi, L)).astype(np.float32)
    add(mus, scr * (0.18 + 0.05 * (j % 2)), ts_)
for j in range(4):  # soot trickles
    add(mus, bp(rng_a.standard_normal(int(0.5 * SR)).astype(np.float32), 3000, 9000) * 0.04, T_SOMETHING + 0.2 + j * 0.5)
# morning: the box alone, slow and low (a wind-down)
k = 0
t_m = T_MORNING
while t_m < T_BUT - 0.1:
    nf = CELL_LOW.get(k % 12)
    if nf:
        add(mus, mbox(nf * 0.997, 3.0), t_m, 0.25)
    k += 1
    t_m += s16 * 1.35
# reveal: hit + reverse swell
add(mus, k808, T_BUT, 1.5)
add(mus, bp(rng_a.standard_normal(int(0.6 * SR)).astype(np.float32), 200, 6000) * np.exp(-np.arange(int(0.6 * SR)) / SR * 5).astype(np.float32), T_BUT, 0.6)
sw_ = np.arange(int(1.0 * SR)) / SR
add(mus, (bp(rng_a.standard_normal(len(sw_)).astype(np.float32), 500, 8000) * ((sw_ / sw_[-1]) ** 3).astype(np.float32)), T_BUT - 1.0, 0.35)
beat(mus, T_MOM, TOTAL, 0.85, sparse=True)

vbuf = np.zeros(n, np.float32)
add(vbuf, voice, 0.0, 1.0)
venv = np.convolve(np.abs(vbuf), np.ones(int(0.05 * SR)) / int(0.05 * SR), "same")
venv = np.convolve(venv, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")  # smooth attack/release
duck = 1.0 - 0.45 * np.clip(venv / 0.03, 0, 1)  # music ~5 dB under the words, back up in the gaps
mix = mus * 0.55 * duck
add(mix, voice, 0.0, 1.0)
for t_ in HUSS:  # low hits under each huss from the chimney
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


def fire_mask(img, blur=7):
    """bright warm pixels = flames / lamps (BGR)"""
    b, g, r = img[..., 0] / 255, img[..., 1] / 255, img[..., 2] / 255
    warm = smooth(r - b, 0.25, 0.6) * smooth(r, 0.6, 0.95)
    return cv2.GaussianBlur(warm, (0, 0), blur)[..., None]


def lights_mask(img):
    """small bright saturated points (Christmas bulbs, windows)"""
    v = img.max(axis=2) / 255.0
    s = (img.max(axis=2) - img.min(axis=2)) / (img.max(axis=2) + 1)
    m = smooth(v, 0.6, 0.9) * smooth(s, 0.35, 0.7)
    return cv2.GaussianBlur(m, (0, 0), 2)[..., None]


COLD = np.array([1.0, 0.86, 0.72], np.float32)  # BGR: colder, bluer darkness
mF = fire_mask(IM["fire"])
EMBER = np.array([30, 40, 150], np.float32)
mF2 = np.clip(cv2.GaussianBlur(mF, (0, 0), 6)[..., None] * 2.2, 0, 1)
DEADFIRE = IM["fire"] * COLD * 0.45 * (1 - 0.97 * mF2) + EMBER * 0.22 * mF2
mD = fire_mask(IM["game"])
mA = fire_mask(IM["awake"])
mM = fire_mask(IM["morn"], 9)  # the morning: whatever fire the picture has is out (cold ash grey)
mM = np.clip(cv2.GaussianBlur(mM, (0, 0), 8)[..., None] * 2.5, 0, 1)
IM["morn"] = IM["morn"] * (1 - 0.96 * mM) + np.array([38, 38, 40], np.float32) * mM
for (bx0, by0, bx1, by1) in SP.get("morn_dead", []):  # the stove / hearth openings: cold and dark
    box = np.zeros((SH, SW), np.float32)
    box[int(by0 * SH):int(by1 * SH), int(bx0 * SW):int(bx1 * SW)] = 1
    box = cv2.GaussianBlur(box, (0, 0), 14)[..., None]
    IM["morn"] = IM["morn"] * (1 - 0.85 * box) + np.array([30, 30, 33], np.float32) * 0.85 * box
mL = lights_mask(IM["new"])
IM["chim"] = np.where(IM["chim"] > 140, 140 + (IM["chim"] - 140) * 0.45, IM["chim"]) * np.array([1.04, 1.0, 0.96], np.float32)  # the face in the dark, not a lamp
rng_n = np.random.default_rng(5)
NOISE = [cv2.resize(rng_n.random((12, 7)).astype(np.float32), (SW, SH), interpolation=cv2.INTER_CUBIC)[..., None]
         for _ in range(8)]


def flicker(img, m, t, amt=0.22):
    """living fire: the warm area breathes with slow noise"""
    i = int(t * 9)
    u = t * 9 - i
    nz = NOISE[i % 8] * (1 - u) + NOISE[(i + 1) % 8] * u
    k = 1 + amt * (nz - 0.5) * 2 + 0.08 * math.sin(t * 23)
    return img * (1 + (k - 1) * m)


def twinkle(img, m, t):
    i = int(t * 3)
    nz = NOISE[i % 8]
    on = (nz > 0.5).astype(np.float32)
    return img * (1 - 0.45 * m * (1 - on))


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
VIG = np.clip(1.15 - 0.75 * (((xx - W / 2) / (W * 0.7)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2), 0.35, 1.0)
VIG3 = cv2.merge([VIG, VIG, VIG])
FLAKES = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 7), rng.uniform(60, 170), rng.uniform(0, 6.28)) for _ in range(150)]
SOOT = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 6), rng.uniform(250, 520), rng.uniform(0, 6.28)) for _ in range(110)]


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



def shot(t):
    pulse = 0.0
    for ht in HUSS:
        if 0 <= t - ht < 0.2:
            pulse = max(pulse, (1 - (t - ht) / 0.2) * 0.06)
    snow, soot = False, False
    if t < T_BECAUSE:  # hook: tight on the blank face under the Santa hat, pulling out to the sweater and the tree
        u = t / T_BECAUSE
        (x0, y0), (x1, y1) = SP["hook_start"], SP["hook_end"]
        f = cam(twinkle(IM["new"], mL, t), x0 + (x1 - x0) * ease(u), y0 + (y1 - y0) * ease(u), 1.6 - 0.5 * ease(u))
    elif t < T_ISNT:  # "Because what comes down the chimney..." tilt up from the fire to the flue
        u = (t - T_BECAUSE) / (T_ISNT - T_BECAUSE)
        fx, fy = SP["fire_mouth"]
        f = cam(flicker(IM["fire"], mF, t), fx, fy + 0.10 - 0.22 * ease(u), 1.25 + 0.2 * ease(u))
    elif t < T_TALLER:  # "isn't Santa." on the fire
        u = (t - T_ISNT) / (T_TALLER - T_ISNT)
        fx, fy = SP["fire_mouth"]
        f = cam(flicker(IM["fire"], mF, t), fx, fy, 1.9 + 0.2 * ease(u))
    elif t < T_WE:  # "It's taller." whip up the long thin legs
        u = (t - T_TALLER) / (T_WE - T_TALLER)
        (x0, y0), (x1, y1) = SP["legs_start"], SP["legs_end"]
        dx, dy = shake(t, 5 * max(0, 1 - u * 2))
        f = cam(IM["star"], x0 + (x1 - x0) * ease(u * 1.4) + dx / SW, y0 + (y1 - y0) * ease(u * 1.4) + dy / SH, 1.7 - 0.25 * ease(u))
    elif t < T_LAST:  # "We take shifts." the living room, fire alive
        u = (t - T_WE) / (T_LAST - T_WE)
        f = cam(flicker(IM["fire"], mF, t), 0.5, 0.52, 1.0 + 0.1 * ease(u))
    elif t < T_EASY:  # "Last night, the four o'clock shift was mine." the kid by the fire
        u = (t - T_LAST) / (T_EASY - T_LAST)
        kx, ky = SP["game_kid"]
        f = cam(flicker(IM["game"], mD, t), 0.5 + (kx - 0.5) * 0.5 * ease(u), 0.5 + (ky - 0.5) * 0.5 * ease(u), 1.0 + 0.3 * ease(u))
    elif t < T_THEN:  # "Easy. I'd just game till sunrise." on the couch, the face
        u = (t - T_EASY) / (T_THEN - T_EASY)
        kx, ky = SP["awake_face"]
        f = cam(flicker(IM["awake"], mA, t), kx, ky + 0.03 - 0.03 * ease(u), 1.7 + 0.25 * ease(u))
    elif t < T_SO:  # "Then my controller died." hands / controller, the screen light drops
        u = (t - T_THEN) / (T_SO - T_THEN)
        kx, ky = SP["awake_hands"]
        f = cam(flicker(IM["awake"], mA, t), kx, ky, 2.1 + 0.2 * ease(u))
        f = f * (1 - 0.35 * ease(u * 1.5))
    elif t < T_FIRE:  # "So I closed my eyes. One second." his POV on the fire, the eyelids close (heavy, twice)
        u = (t - T_SO) / (T_FIRE - T_SO)
        fx, fy = SP["fire_mouth"]
        f = cam(flicker(IM["fire"], mF, t), fx, fy + 0.04, 1.15 + 0.1 * ease(u))
        f = cv2.GaussianBlur(f, (0, 0), 1 + 5 * ease(u))
        close = 0.55 * ease(u / 0.35) * (1 - ease((u - 0.35) / 0.15)) + ease((u - 0.55) / 0.35)
        f = eyelids(f, close)
    elif t < HUSS[0]:  # "The fire went out." the eyes open on a dead fire
        u = (t - T_FIRE) / max(0.1, HUSS[0] - T_FIRE)
        fx, fy = SP["fire_mouth"]
        f = cam(DEADFIRE, fx, fy + 0.02, 1.25 + 0.15 * ease(u))
        f = eyelids(f, 1 - ease(u / 0.35))
    elif t < T_SOMETHING:  # huss x6: up the chimney, snap closer on each
        k = sum(1 for h in HUSS if t >= h)
        cx, cy = SP["chim_face"]
        dx, dy = shake(t, 5)
        f = cam(IM["chim"], 0.5 + (cx - 0.5) * k / 6 + dx / SW, 0.5 + (cy - 0.5) * k / 6 + dy / SH, 1.0 + 0.06 * k + pulse * 3)
        soot = True
    elif t < T_MORNING:  # "Something was squeezing down the chimney."
        u = (t - T_SOMETHING) / (T_MORNING - T_SOMETHING)
        cx, cy = SP["chim_face"]
        dx, dy = shake(t, 3)
        f = cam(IM["chim"], cx + dx / SW, cy + 0.04 + dy / SH, 1.36 + 0.3 * ease(u))
        soot = True
    elif t < T_BUT:  # "In the morning, Dad was gone." the ash footprints to the empty chair
        u = (t - T_MORNING) / (T_BUT - T_MORNING)
        (x0, y0), (x1, y1) = SP["morn_start"], SP["morn_end"]
        f = cam(IM["morn"], x0 + (x1 - x0) * ease(u), y0 + (y1 - y0) * ease(u), 1.35 + 0.15 * ease(u))
    elif t < T_MOM:  # "But we had a new one." REVEAL
        u = (t - T_BUT) / (T_MOM - T_BUT)
        nx, ny = SP["new_dad"]
        dx, dy = shake(t, 9 * max(0, 1 - u * 3))
        f = cam(IM["new"], 0.5 + (nx - 0.5) * 0.4 + dx / SW, 0.5 + (ny - 0.5) * 0.4 + dy / SH, 1.05 + 0.12 * ease(u))
    else:  # "Mom says he doesn't even need a ladder for the star." up to the star, held for the end card
        u = (t - T_MOM) / max(0.1, T_STAR - T_MOM)
        (x0, y0), (x1, y1) = SP["star_start"], SP["star_end"]
        f = cam(IM["star"], x0 + (x1 - x0) * ease(u), y0 + (y1 - y0) * ease(u), 1.15 + 0.1 * ease(u))
    if snow:
        f = particles(f, t, FLAKES, (245, 245, 250), 1.0)
    if soot:
        f = particles(f, t, SOOT, (40, 40, 45), 1.0, wind=0)
    if T_BUT <= t < T_BUT + 0.07:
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
HOT = {"night.", "santa.", "taller.", "mine.", "sunrise.", "died.", "second.", "out.", "chimney.", "gone.", "new", "one.",
       "ladder", "star."}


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


POPS = [(-250, -330, 150), (230, -120, 120), (-170, 140, 170), (260, 300, 135), (-40, -520, 110), (40, 40, 190)]
CAP_Y = int(os.environ.get("CAP_Y", "1260"))


def captions(f, t):
    bgra = cv2.cvtColor(f, cv2.COLOR_BGR2BGRA)
    surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
    ctx = cairo.Context(surf)
    if t < 2.4:  # series tag
        a = min(1, t / 0.15) * min(1, (2.4 - t) / 0.2)
        draw_text(ctx, "IN THIS TOWN #3", W / 2, 300, 70, (1, 0.85, 0.1), alpha=a)
    for k, ht in enumerate(HUSS):  # from the chimney: the pops pile up
        a = t - ht
        if 0 <= a < 0.9 and t < T_SOMETHING + 0.2:
            dx, dy, sz = POPS[k % len(POPS)]
            sc = 0.6 + 0.6 * min(1, a / 0.05) - 0.15 * min(1, max(0, a - 0.05) / 0.15)
            jx = math.sin(t * 90 + k) * 8
            al = 1.0 if a < 0.6 else (0.9 - a) / 0.3
            draw_text(ctx, "HUSS", W / 2 + dx + jx, 900 + dy, sz, (1, 0.15, 0.15), scale=sc, alpha=max(0, al))
    in_huss = HUSS[0] <= t < T_SOMETHING - 0.05
    if not in_huss and t < VO_END + 0.15:
        for gi, g in enumerate(GROUPS):
            nxt = GROUPS[gi + 1][0][0] - 0.03 if gi + 1 < len(GROUPS) else 1e9
            if g[0][0] - 0.03 <= t < min(nxt, g[-1][1] + 0.6):  # hold through short pauses, no blank flicker
                txt = " ".join(w for _, _, w in g).upper().replace("...", "…")
                hot = any(w.lower() in HOT for _, _, w in g)
                pop = min(1, (t - g[0][0] + 0.03) / 0.08)
                col = (1, 0.85, 0.1) if hot else (1, 1, 1)
                if T_OUT <= t < T_MORNING or T_BUT <= t < T_MOM:
                    col = (1, 0.2, 0.2)
                draw_text(ctx, txt, W / 2, CAP_Y, 92 if len(txt) < 16 else 78, col, scale=0.8 + 0.2 * pop)
                break
    if t >= VO_END + 0.2:
        a = min(1, (t - VO_END - 0.2) / 0.25)
        draw_text(ctx, "PART 2?", W / 2, CAP_Y + 30, 150, (1, 0.85, 0.1), scale=0.7 + 0.3 * a, alpha=a)
        draw_text(ctx, "IN THIS TOWN #3", W / 2, CAP_Y + 180, 64, (1, 1, 1), alpha=a)
    surf.flush()
    return cv2.cvtColor(bgra, cv2.COLOR_BGRA2BGR)


def frame(i):
    t = i / FPS
    return captions(post(shot(t), i), t)


if __name__ == "__main__":
    mode = sys.argv[2] if len(sys.argv) > 2 else "test"
    info = {"TOTAL": round(TOTAL, 2), "VO_END": round(VO_END, 2), "HUSS": [round(x, 2) for x in HUSS],
            "OUT": round(T_OUT, 2), "BUT": round(T_BUT, 2)}
    print(json.dumps(info))
    json.dump([[round(s, 3), round(e, 3), w] for s, e, w in W2], open(D + "words_final.json", "w"))
    if mode == "test":
        ts = [float(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else \
            [0.05, 0.6, 1.5, T_BECAUSE + 0.3, T_ISNT + 0.3, T_TALLER + 0.2, T_WE + 0.3, T_LAST + 0.5, T_EASY + 0.4,
             T_THEN + 0.3, T_SO + 0.3, T_ONE + 0.3, T_FIRE + 0.2, T_OUT + 0.5, HUSS[2] + 0.1, HUSS[5] + 0.1,
             T_SOMETHING + 0.6, T_MORNING + 0.4, T_GONE - 0.1, T_BUT + 0.2, T_NEW + 0.3, T_MOM + 0.4, T_LADDER + 0.2,
             VO_END + 0.8]
        tiles = [cv2.resize(frame(int(x * FPS)), (270, 480)) for x in ts]
        while len(tiles) % 8:
            tiles.append(np.zeros_like(tiles[0]))
        rows = [np.hstack(tiles[i:i + 8]) for i in range(0, len(tiles), 8)]
        cv2.imwrite(D + "test.jpg", np.vstack(rows))
        print("times", [round(x, 2) for x in ts])
    elif mode == "cover":  # poster frame: the house, the thing on the roof, the hook in 4 words
        x0, y0 = SP["hook_end"]
        f = post(cam(IM["new"], x0, y0 - 0.13, 1.2), 1)
        bgra = cv2.cvtColor(f, cv2.COLOR_BGR2BGRA)
        surf = cairo.ImageSurface.create_for_data(memoryview(bgra.reshape(-1)), cairo.FORMAT_ARGB32, W, H, W * 4)
        ctx = cairo.Context(surf)
        draw_text(ctx, "IN THIS TOWN #3", W / 2, 118, 90, (1, 1, 1))
        draw_text(ctx, "IT ISN'T SANTA.", W / 2, 1500, 112, (1, 0.2, 0.2))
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
