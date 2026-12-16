"""IN THIS TOWN #6 - 'Don't Move It Back'. 1080x1920, 30 fps, ~43 s. 0 credits.

New in #6: a PUPPET. Our shelf doll is painted part by part (paint_doll.py), blended into the generated rooms, and then moves: head, arms and
legs turn on their joints and its painted face is drawn live (eyes follow things, blink, the mouth changes). The basement door really opens
(perspective warp of the generated door over the dark room behind it).

Usage:  python3 build.py <work_dir> test|video|cover [times]
work_dir: segA/B.wav + segA/B_words.json; pictures in IMGDIR (default ./img), masks in ./masks, depth maps in ./depth."""
import difflib, json, math, os, subprocess, sys, wave
import cairocffi as cairo
import cv2
import numpy as np

W, H, FPS, SR = 1080, 1920, 30, 44100
HERE = os.path.dirname(os.path.abspath(__file__))
EP1 = os.path.join(HERE, "..", "ep1")
LIB = os.path.join(HERE, "..", "..", "floor-0", "audio")
D = sys.argv[1].rstrip("/") + "/"
IMGDIR, MASKDIR, DEPDIR = (os.environ.get(a, os.path.join(HERE, b)) for a, b in (("IMGDIR", "img"), ("MASKDIR", "masks"), ("DEPDIR", "depth")))
sys.path.insert(0, HERE)

SCRIPT = {
    "A": "In this town, the doll on the shelf moves every night. You never move it back. Ours came with the house. "
         "First night, it was on the stairs. I put it back. It's a toy. Second night, it was in the hall. And it was taller. "
         "I put it back. Third night, it was at the basement door. Arms out. Like a goalie. It was shaking. So I taped it to the shelf. "
         "Three a.m., I heard the basement door open.",
    "B": "It was never coming for me. It was holding the door shut. Every single night. I ripped off the tape. I said sorry. To a doll. "
         "It pointed at the door. My turn. Anyway... I hold the door now. Every night. Mom keeps moving me back.",
}


def rd(path):
    w = wave.open(path)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a.reshape(-1, w.getnchannels()).mean(1)


def ff(src, dst, af=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src] + (["-af", af] if af else [])
    subprocess.run(cmd + ["-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", dst], check=True)


NUM = {"3": ["three"], "3am": ["three", "a.m."], "3:00": ["three"], "am": ["a.m."], "2nd": ["second"], "1st": ["first"], "3rd": ["third"]}


def norm(w):
    return w.lower().strip(".,?!…'\"").replace("’", "'")


def align(ww, sw):
    """whisper tokens -> script words (difflib); numbers spelled out, missed words squeezed between their neighbours"""
    ex = []
    for s0, e0, w in ww:
        parts = NUM.get(norm(w), [w])
        d = (e0 - s0) / len(parts)
        ex += [[s0 + i * d, s0 + (i + 1) * d, p_] for i, p_ in enumerate(parts)]
    a_, b_ = [norm(w) for _, _, w in ex], [norm(w) for w in sw]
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
    for j in range(len(sw)):
        if tim[j] is None:
            prv = tim[j - 1][1] if j and tim[j - 1] else 0.0
            nxt = next((tim[q][0] for q in range(j + 1, len(sw)) if tim[q]), prv + 0.3)
            tim[j] = (prv, prv + max(0.05, (nxt - prv) * 0.9))
    return [(tim[j][0], tim[j][1], sw[j]) for j in range(len(sw))]


# ---------------- voice assembly ----------------
SEG, WORDS = {}, {}
for k in "AB":
    ff(D + f"seg{k}.wav", D + f"seg{k}_44.wav")
    SEG[k] = rd(D + f"seg{k}_44.wav")
    WORDS[k] = align(json.load(open(D + f"seg{k}_words.json")), SCRIPT[k].split())
ff(os.path.join(EP1, "huss_adam_raw.mp3"), D + "huss.wav", "asetrate=44100*0.80,aresample=44100,atempo=2.0,atempo=1.45,aecho=0.8:0.6:45|110:0.35|0.18")
ff(os.path.join(EP1, "huss_adam_raw.mp3"), D + "snore.wav", "asetrate=44100*0.62,aresample=44100,atempo=1.5,aecho=0.8:0.5:60:0.25,lowpass=f=3000")


def chop(a, idx, gap):
    env = np.convolve(np.abs(a), np.ones(882) / 882, "same")
    segs, s = [], None
    for i, v in enumerate(env > 0.02):
        if v and s is None:
            s = i
        if not v and s is not None:
            if i - s > SR * 0.08:
                segs.append((s, i))
            s = None
    if s is not None:
        segs.append((s, len(a)))
    out, starts, t = [], [], 0
    for q in idx:
        a0, a1 = segs[q % len(segs)]
        starts.append(t / SR)
        p = a[max(0, a0 - 200):a1 + 900].copy()
        p[:300] *= np.linspace(0, 1, 300)
        p[-600:] *= np.linspace(1, 0, 600)
        out += [p, np.zeros(int(gap * SR), np.float32)]
        t += len(p) + int(gap * SR)
    return np.concatenate(out), starts


HZ, hzs = chop(rd(D + "huss.wav"), [0, 1, 2, 0, 1, 2], 0.08)
SN, sns = chop(rd(D + "snore.wav"), [0, 1, 2], 0.16)
z = lambda sec: np.zeros(int(sec * SR), np.float32)
order = [("A", SEG["A"]), ("p1", z(0.35)), ("HZ", HZ), ("p2", z(0.15)), ("B", SEG["B"]), ("p3", z(0.15)), ("SN", SN * 1.0)]
OFF, t = {}, 0.0
for name, sig in order:
    OFF[name] = t
    t += len(sig) / SR
voice = np.concatenate([s for _, s in order])
with wave.open(D + "voice_in.wav", "wb") as w_:  # even, close voice (gentle compression + limiter) before the mix
    w_.setnchannels(1), w_.setsampwidth(2), w_.setframerate(SR)
    w_.writeframes((np.clip(voice, -1, 1) * 32000).astype(np.int16).tobytes())
ff(D + "voice_in.wav", D + "voice_c.wav", "highpass=f=70,acompressor=threshold=-26dB:ratio=3:attack=3:release=90:makeup=2.5,alimiter=limit=0.5:attack=1:release=40:level=disabled")
vc = rd(D + "voice_c.wav")
voice = np.pad(vc, (0, max(0, len(voice) - len(vc))))[:len(voice)] * 1.45
HUSS = [OFF["HZ"] + s for s in hzs]
SNORE = [OFF["SN"] + s for s in sns]
W2 = [(s + OFF[k], e + OFF[k], w) for k in "AB" for s, e, w in WORDS[k]]
VO_END = OFF["p3"]
TOTAL = len(voice) / SR + 0.75


def wt(word, nth=1):
    k = 0
    for s, e, w in W2:
        if norm(w) == word.lower():
            k += 1
            if k == nth:
                return s
    raise KeyError(word)


def at(phrase, i=0, end=False):
    """time of the i-th word of the first place where the phrase is spoken (end=True: when that word stops)"""
    p = phrase.lower().split()
    ws = [norm(w) for _, _, w in W2]
    for j in range(len(ws) - len(p) + 1):
        if ws[j:j + len(p)] == p:
            return W2[j + i][1 if end else 0]
    raise KeyError(phrase)


T = dict(doll=at("the doll"), moves=at("moves"), you=at("you never"), moveit=at("move it back"), ours=at("ours"), house=at("the house"),
         n1=at("first night"), stairs=at("the stairs"), put1=at("i put it back it's"), back1=at("put it back it's", 2), toy=at("it's a toy"), toyw=at("a toy", 1),
         n2=at("second night"), hall=at("the hall"), taller=at("and it was taller"), tallw=at("taller"), put2=at("i put it back third"),
         back2=at("put it back third", 2), n3=at("third night"), bdoor=at("at the basement"), arms=at("arms out"), goalie=at("like a goalie"), shaking=at("it was shaking"),
         tape=at("so i taped"), taped=at("taped"), shelf=at("to the shelf"), three=at("three a.m"), heard=at("i heard"), open=at("door open", 1),
         never=at("it was never"), me=at("for me"), hold=at("it was holding"), shut=at("shut"), single=at("every single"), rip=at("i ripped"), ripped=at("ripped"),
         sorry=at("i said"), sorryw=at("sorry"), todoll=at("to a doll"), point=at("it pointed"), pdoor=at("pointed at the door", 3), my=at("my turn"),
         any=at("anyway"), ihold=at("i hold"), every=at("every night mom"), mom=at("mom"), moving=at("moving me"), mback=at("moving me back", 2))

T["single"] = max(T["single"], T["shut"] + 0.72)
# ---------------- music + effects (all original / synthesized) ----------------
n = int(TOTAL * SR)
mus = np.zeros(n, np.float32)
rg = np.random.default_rng(11)


def add(buf, sig, at, g=1.0):
    a = int(at * SR)
    if 0 <= a < len(buf):
        m = min(len(sig), len(buf) - a)
        buf[a:a + m] += g * sig[:m]


def bp(x, lo, hi):
    f, fr = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(f * ((fr >= lo) & (fr <= hi)), len(x)).astype(np.float32)


def nz(sec, seed=0):
    return np.random.default_rng(seed).standard_normal(int(sec * SR)).astype(np.float32)


def ex(sec):
    return np.arange(int(sec * SR)) / SR


tt = ex(0.9)
k808 = np.tanh(2.2 * (np.sin(2 * np.pi * (43 * tt + 90 * (1 - np.exp(-tt * 22)) / 22)) * np.exp(-tt * 3.0))).astype(np.float32) * 0.9
ts = ex(0.25)
snare = (bp(nz(0.25, 1), 1200, 7000) * np.exp(-ts * 16) + 0.4 * np.sin(2 * np.pi * 190 * ts) * np.exp(-ts * 25)).astype(np.float32)
tj = ex(0.12)
jingle = sum(np.sin(2 * np.pi * f0 * tj) * np.exp(-np.maximum(tj - d0, 0) * 55) * (tj >= d0)
             for f0, d0 in ((5200, 0.0), (6100, 0.006), (7300, 0.011), (4700, 0.017))) * 0.35
jingle = (jingle + bp(nz(0.12, 2), 6000, 14000) * np.exp(-tj * 70) * 0.5).astype(np.float32)
tb = ex(0.8)


def mbox(f, dec=4.0):
    s = (np.sin(2 * np.pi * f * tb) + 0.35 * np.sin(2 * np.pi * f * 3.01 * tb) * np.exp(-tb * 9)
         + 0.18 * np.sin(2 * np.pi * f * 5.43 * tb) * np.exp(-tb * 16) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tb))
    return (s * np.exp(-tb * dec) * 0.32).astype(np.float32)


s16 = 60 / 140 / 4
Bb, A_, G_, F_, D_ = 466.16, 440.0, 392.0, 349.23, 293.66
CELL, CELL_LOW = {0: Bb, 4: A_, 6: Bb, 8: G_}, {0: G_, 4: F_, 6: G_, 8: D_}  # "Shchedryk" bell figure (1916, public domain)
BASS = [G_ / 4, G_ / 4, Bb / 4, F_ / 4]


def sub(f, dur):
    q = ex(dur)
    return (np.sin(2 * np.pi * f * q) * np.minimum(1, q / 0.01) * np.exp(-q * 1.2) * 0.5).astype(np.float32)


def beat(t0, t1, gain=1.0, sparse=False, low=False, box=True):
    k, t = 0, t0
    while t < t1:
        i = k % 32
        if i in (0, 10, 16, 22, 27) and not (sparse and i in (10, 27)):
            add(mus, k808, t, 0.8 * gain)
        if i in (8, 24):
            add(mus, snare, t, 0.42 * gain)
        if not sparse and i % 2 == 0:
            add(mus, jingle, t, 0.2 * gain)
        if i == 0:
            add(mus, sub(BASS[(k // 32) % 4], 1.6), t, 0.35 * gain)
        nf = (CELL_LOW if low else CELL).get(k % 12) if box else None
        if nf:
            add(mus, mbox(nf), t, 0.3 * gain)
            if not low and (k // 12) % 2 == 1:
                add(mus, mbox(nf * 2), t, 0.1 * gain)
        k += 1
        t += s16


def boxline(t0, t1, cell, g, stretch=1.3, det=0.997):
    k, t = 0, t0
    while t < t1:
        if cell.get(k % 12):
            add(mus, mbox(cell[k % 12] * det, 3.0), t, g)
        k += 1
        t += s16 * stretch


def wind(dur, g=1.0, seed=0):
    tw = ex(dur)
    sw = 0.55 + 0.45 * np.sin(2 * np.pi * 0.23 * tw + seed) * np.sin(2 * np.pi * 0.07 * tw + 1.3)
    return (bp(nz(dur, 40 + seed)[:len(tw)], 250, 1400) * sw * 0.06 * g).astype(np.float32)


def crunch(g=1.0, seed=0):
    tq = ex(0.32)
    r = np.random.default_rng(70 + seed)
    grit = bp(nz(0.32, 70 + seed), 900, 5000) * (r.random(len(tq)) > 0.55) * np.exp(-tq * 9)
    return ((0.5 * grit + 0.8 * np.sin(2 * np.pi * 55 * tq) * np.exp(-tq * 14)) * g).astype(np.float32)


def frost(g=1.0, seed=0):
    r = np.random.default_rng(90 + seed)
    out = np.zeros(int(0.45 * SR), np.float32)
    for _ in range(60):
        p = int(r.uniform(0, len(out) - 300))
        out[p:p + 80] += r.standard_normal(80).astype(np.float32) * np.exp(-np.arange(80) / 12).astype(np.float32) * r.uniform(0.05, 0.25)
    return bp(out, 3000, 12000) * g


def whoosh(sec=0.35, g=0.3, seed=5):
    q = ex(sec)
    return (bp(nz(sec, seed), 400, 6000) * np.sin(np.pi * q / sec) ** 2 * g).astype(np.float32)


def swell(sec, g):
    q = ex(sec)
    return (bp(nz(sec, 8), 400, 8000) * (q / q[-1]) ** 3 * g).astype(np.float32)


def hit(at, g=1.0):
    add(mus, k808, at, 1.4 * g)
    q = ex(0.6)
    add(mus, (bp(nz(0.6, 9), 200, 6000) * np.exp(-q * 5)).astype(np.float32), at, 0.5 * g)


def lib(name, at, g, t0=0.0, dur=None):
    ff(os.path.join(LIB, name), D + "lib.wav")
    a = rd(D + "lib.wav")
    a = a[int(t0 * SR):int((t0 + dur) * SR) if dur else None].copy()
    a[-400:] *= np.linspace(1, 0, min(400, len(a)))[-len(a[-400:]):]
    add(mus, a / (np.abs(a).max() + 1e-6), at, g)


def ding(at, g=0.9):
    add(mus, mbox(1318.5, 6), at, g)
    add(mus, mbox(1760.0, 6), at + 0.09, g * 0.8)


def knock(g=1.0, f=150, seed=0):
    """wood on wood: the doll lands on the shelf / something hits the door"""
    q = ex(0.35)
    return ((np.sin(2 * np.pi * f * q) * np.exp(-q * 26) + 0.6 * np.sin(2 * np.pi * f * 2.37 * q) * np.exp(-q * 40)
             + 0.5 * bp(nz(0.35, 120 + seed), 500, 3500) * np.exp(-q * 60)) * g).astype(np.float32)


def slam(g=1.0, seed=0):
    """a heavy body against a closed door"""
    q = ex(0.6)
    return ((1.1 * np.sin(2 * np.pi * (62 - 18 * q) * q) * np.exp(-q * 8) + 0.5 * np.sin(2 * np.pi * 171 * q) * np.exp(-q * 22)
             + 0.45 * bp(nz(0.6, 130 + seed), 120, 1800) * np.exp(-q * 18)) * g).astype(np.float32)


def rattle(g=1.0, seed=0):
    """door knob and hinges shaking after a hit"""
    out, r = np.zeros(int(0.5 * SR), np.float32), np.random.default_rng(140 + seed)
    for i in range(7):
        p = int((0.03 + i * 0.055 + r.uniform(0, 0.015)) * SR)
        q = ex(0.04)
        k = (np.sin(2 * np.pi * r.uniform(1900, 3100) * q) * np.exp(-q * 130) * (0.5 - 0.06 * i)).astype(np.float32)
        out[p:p + len(k)] += k[:max(0, len(out) - p)]
    return out * g


def ripsnd(sec=0.45, g=0.6, seed=0):
    """tape pulled off a roll"""
    q = ex(sec)
    r = np.random.default_rng(150 + seed)
    gate = np.repeat(r.uniform(0.2, 1.0, len(q) // 160 + 1), 160)[:len(q)]
    x = bp(nz(sec, 150 + seed)[:len(q)], 900 , 9000)
    return (x * gate * (0.35 + 0.65 * q / q[-1]) * np.minimum(1, (q[-1] - q) / 0.02) * g).astype(np.float32)


def recstop(at_, g=0.9):
    q = mus[int((at_ - 0.4) * SR):int(at_ * SR)].copy()
    rate = np.cumsum(np.linspace(1.0, 0.05, int(0.7 * SR)))
    rate = rate[rate < len(q) - 1]
    add(mus, (np.interp(rate, np.arange(len(q)), q) * np.linspace(1, 0, len(rate))).astype(np.float32), at_, g)


def ticks(t0, t1, g=0.16):
    k, t = 0, t0
    while t < t1:
        q = ex(0.05)
        add(mus, (np.sin(2 * np.pi * (2300 if k % 2 else 1800) * q) * np.exp(-q * 150)).astype(np.float32), t, g)
        k, t = k + 1, t + 0.5


# 1) the rule: beat + music box (a doll's own instrument), wooden joints clicking when it moves
beat(0.0, T["n1"] - 0.05, 1.0)
for j, t_ in enumerate((0.22, 0.34, T["moves"] - 0.02, T["moves"] + 0.12, T["moves"] + 0.26)):
    add(mus, knock(0.55, 520 + 60 * (j % 3), j), t_)
add(mus, whoosh(0.22, 0.25, 6), T["you"] - 0.24)
add(mus, knock(0.9, 170, 9), T["house"] - 0.02)
# 2) three nights
t_n = T["n1"]
add(mus, wind(T["three"] - t_n, 0.5, 2), t_n)
for k_ in ("n1", "n2", "n3"):
    hit(T[k_] - 0.02, 0.5)
boxline(T["n1"], T["put1"] - 0.05, CELL_LOW, 0.26)
beat(T["put1"], T["n2"] - 0.1, 0.8, sparse=True)
add(mus, knock(1.5, 150, 1), T["back1"])
add(mus, whoosh(0.25, 0.4, 7), T["back1"] - 0.2)
ding(T["toyw"], 0.5)
boxline(T["n2"], T["put2"] - 0.05, CELL_LOW, 0.26, 1.2, 0.985)
for j in range(5):
    add(mus, knock(0.5 + 0.06 * j, 430 - 30 * j, 20 + j), T["tallw"] - 0.06 + 0.075 * j)  # it grows: joints clicking
add(mus, swell(0.5, 0.25), T["tallw"] - 0.45)
beat(T["put2"], T["n3"] - 0.1, 0.8, sparse=True, low=True)
add(mus, knock(1.7, 120, 2), T["back2"])
add(mus, whoosh(0.25, 0.4, 8), T["back2"] - 0.2)
boxline(T["n3"], T["arms"], CELL_LOW, 0.26, 1.1, 0.97)
for j, t_ in enumerate((T["arms"], T["arms"] + 0.16)):
    add(mus, knock(1.1, 260 - 40 * j, 30 + j), t_)
hit(T["arms"], 0.7)
ding(T["goalie"], 0.6)
# 3) the tape: full beat, cocky; then it stops dead
beat(T["tape"] - 0.06, T["three"] - 0.55, 1.0)
add(mus, ripsnd(0.5, 0.8, 1), T["tape"] - 0.12)
for j in range(3):
    add(mus, ripsnd(0.16, 0.8, 2 + j), T["taped"] + 0.02 + 0.2 * j)
    add(mus, knock(0.7, 210, 40 + j), T["taped"] + 0.18 + 0.2 * j)
recstop(T["three"] - 0.55)
ticks(T["three"] - 0.35, T["open"])
td = ex(T["never"] - T["three"])
add(mus, ((0.11 * np.sin(2 * np.pi * 49 * td) + 0.06 * np.sin(2 * np.pi * 73.4 * td)) * np.minimum(1, td / 1.2)).astype(np.float32), T["three"])
try:
    lib("door_creak.mp3", T["open"] - 0.15, 0.6, 0.0, 1.8)
except Exception as e:
    print("no door sfx", e)
for j, t_ in enumerate(HUSS):
    add(mus, k808, t_, 0.25)
    if j in (0, 3):
        add(mus, knock(0.7, 110, 50 + j), t_ + 0.02)
# 4) the twist: it was holding the door
add(mus, swell(0.9, 0.35), T["shut"] - 0.95)
SLAM = [T["hold"] - 0.02, T["hold"] + 0.42, T["shut"]]
for j, t_ in enumerate(SLAM):
    add(mus, slam(1.2 + 0.25 * j, j), t_)
    add(mus, rattle(0.5, j), t_)
hit(T["shut"], 0.9)
boxline(T["never"], T["hold"] - 0.1, CELL, 0.2, 1.4)
# 5) sorry
add(mus, ripsnd(0.42, 1.0, 9), T["ripped"] - 0.02)
boxline(T["sorry"], T["point"] - 0.1, CELL, 0.24, 1.25)
for j in range(4):
    add(mus, knock(0.55, 500 - 35 * j, 60 + j), T["point"] + 0.05 + 0.07 * j)
add(mus, whoosh(0.3, 0.4, 9), T["point"] - 0.05)
hit(T["my"], 0.6)
# 6) his turn: the beat is back, the thing pounds on the door in time
t5 = T["any"] - 0.05
beat(t5, T["mom"] - 0.08, 0.9, sparse=True)
POUND = []
t_ = T["ihold"]
while t_ < T["mom"] - 0.25:
    POUND.append(t_)
    add(mus, slam(0.9, len(POUND)), t_)
    add(mus, rattle(0.4, len(POUND)), t_)
    t_ += 60 / 140 * 2
recstop(T["mom"] - 0.08, 0.8)
td = ex(TOTAL - T["mom"])
add(mus, (0.12 * np.sin(2 * np.pi * (46 + 4 * td / td[-1]) * td) * np.minimum(1, td / 0.5)).astype(np.float32), T["mom"])
try:
    lib("door_creak.mp3", T["mom"] - 0.02, 0.30, 0.0, 1.5)
except Exception as e:
    print("no door sfx", e)
hit(SNORE[0], 0.9)

vbuf = np.zeros(n, np.float32)
add(vbuf, voice, 0.0)
env = np.convolve(np.abs(vbuf), np.ones(int(0.05 * SR)) / int(0.05 * SR), "same")
env = np.convolve(env, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
mix = mus * 0.50 * (1.0 - 0.62 * np.clip(env / 0.040, 0, 1))
add(mix, voice, 0.0)
for t_ in HUSS:
    add(mix, k808, t_, 0.25)
mix /= np.max(np.abs(mix)) * 1.08
with wave.open(D + "mix_raw.wav", "wb") as w_:
    w_.setnchannels(1), w_.setsampwidth(2), w_.setframerate(SR)
    w_.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())


ff(D + "mix_raw.wav", D + "mix.wav", f"volume={os.environ.get('GAIN', '5.8')}dB,alimiter=limit=0.80:attack=2:release=60:level=disabled")  # -14 LUFS, peaks under -1 dB

if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "audio":
    print({k: round(v, 2) for k, v in T.items()}, "TOTAL", round(TOTAL, 2), "HUSS", [round(x, 2) for x in HUSS], "LAST", [round(x, 2) for x in SNORE])
elif __name__ == "__main__":
    import shots
    shots.run(sys.argv, dict(T=T, HUSS=HUSS, LAST=SNORE, SLAM=SLAM, POUND=POUND, W2=W2, VO_END=VO_END, TOTAL=TOTAL, D=D,
                             IMGDIR=IMGDIR, MASKDIR=MASKDIR, DEPDIR=DEPDIR))
