"""IN THIS TOWN #5 - 'Half'. 1080x1920, 30 fps, ~43 s. 0 credits.

New in #5 (after the 12-16 review: no reel under 15 s average watch ever got reach): ~43 s instead of 28-30 s with a new event every 3-5 s
(three nights), and REAL layers instead of flat zooms: the snowman, the kid, the stick arm and the background are separate (scene.py +
depth.py), so the snowman leans in, turns around, gets closer and breathes; single pictures move in 2.5D with their depth map.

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
    "A": "In this town, if a snowman asks for half, you give it half. I won five hundred bucks with mine. Biggest snowman on the street. "
         "It wanted two fifty. I said no. It's snow. First night, every snowman on my street turned around. Facing my house. "
         "Second night, they were in my yard. Third night, something tall stood at my window. Breathing.",
    "B": "So I paid. Two hundred fifty bucks, on the porch. Plus a tip. By morning, the yard was empty. The money was still there. "
         "The front door was open. And there was snow on the stairs. It never wanted the money. It wanted half the bed. "
         "Anyway... I sleep on the left now. It snores.",
}


def rd(path):
    w = wave.open(path)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a.reshape(-1, w.getnchannels()).mean(1)


def ff(src, dst, af=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src] + (["-af", af] if af else [])
    subprocess.run(cmd + ["-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", dst], check=True)


NUM = {"500": ["five", "hundred"], "250": ["two", "fifty"], "$250": ["two", "hundred", "fifty", "bucks"], "2.50": ["two", "fifty"]}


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
order = [("A", SEG["A"]), ("p1", z(0.35)), ("HZ", HZ), ("p2", z(0.15)), ("B", SEG["B"]), ("p3", z(0.15)), ("SN", SN * 0.8)]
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
TOTAL = len(voice) / SR + 0.55


def wt(word, nth=1):
    k = 0
    for s, e, w in W2:
        if norm(w) == word.lower():
            k += 1
            if k == nth:
                return s
    raise KeyError(word)


T = dict(half=wt("half"), you=wt("you"), half2=wt("half", 2), won=wt("I"), five=wt("five"), biggest=wt("biggest"), it=wt("it", 2),
         two=wt("two"), no=wt("I", 2), noo=wt("no"), its=wt("it's"), n1=wt("first"), turned=wt("turned"), facing=wt("facing"), n2=wt("second"),
         yard=wt("yard"), n3=wt("third"), tall=wt("tall"), breath=wt("breathing"), so=wt("so"), two2=wt("two", 2), plus=wt("plus"), tip=wt("tip"),
         by=wt("by"), money=wt("the", 4), still=wt("still"), door=wt("the", 5), open=wt("open"), snow=wt("and"), stairs=wt("stairs"),
         never=wt("it", 3), bed=wt("it", 4), bedw=wt("bed"), any=wt("anyway"), left=wt("left"), snores=wt("it", 5))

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


T["dayend"] = T["n1"]
beat(0.0, T["its"], 1.0)
add(mus, wind(T["n1"], 0.8, 1), 0.0)
add(mus, whoosh(0.4, 0.5, 6), 0.25)                  # the arm reaches in
add(mus, crunch(0.9, 1), 0.55)
ding(T["five"])
add(mus, whoosh(0.3, 0.4, 7), T["biggest"] - 0.12)
ding(T["two"], 0.6)
# "It's snow." record-stop, then silence before the nights
q = mus[int((T["its"] - 0.4) * SR):int(T["its"] * SR)].copy()
rate = np.cumsum(np.linspace(1.0, 0.05, int(0.7 * SR)))
rate = rate[rate < len(q) - 1]
add(mus, (np.interp(rate, np.arange(len(q)), q) * np.linspace(1, 0, len(rate))).astype(np.float32), T["its"], 0.9)
# nights: wind, a low music box, a slow heart-like 808; every night one layer more
t_n = T["n1"]
add(mus, wind(T["so"] - t_n, 1.3, 2), t_n)
boxline(t_n, T["tall"], CELL_LOW, 0.24)
td = ex(T["so"] - T["n2"])
add(mus, ((0.09 * np.sin(2 * np.pi * 49 * td) + 0.05 * np.sin(2 * np.pi * 73.4 * td)) * np.minimum(1, td / 0.8)).astype(np.float32), T["n2"])
for k_ in ("n1", "n2", "n3"):
    hit(T[k_] - 0.02, 0.55)
TURN = [T["turned"] - 0.10 + 0.17 * i for i in range(5)]
for i, t_ in enumerate(TURN):                         # each snowman turns with a crunch
    add(mus, crunch(0.9 + 0.1 * i, 10 + i), t_)
STEP = [T["yard"] - 0.05, T["yard"] + 0.30, T["yard"] + 0.62]
for i, t_ in enumerate(STEP):                         # the crowd jumps closer in the dark
    add(mus, crunch(1.3, 20 + i), t_)
    add(mus, k808, t_, 0.5 + 0.25 * i)
for j in range(3):
    add(mus, crunch(0.8, 30 + j), T["n3"] + 0.35 + j * 0.5)
for j, t_ in enumerate(HUSS):
    add(mus, frost(0.8, j), t_ + 0.05)
# he pays: the beat tries to come back, small and nervous
beat(T["so"], T["by"] - 0.15, 0.55, sparse=True, low=True)
ding(T["two2"], 0.8)
ding(T["tip"], 0.5)
# morning: birdless, box alone; the door; the stairs
add(mus, wind(T["never"] - T["by"], 0.7, 3), T["by"])
boxline(T["by"], T["door"] - 0.1, CELL, 0.2, 1.35)
try:
    lib("door_creak.mp3", T["door"] - 0.05, 0.35, 0.0, 1.6)
except Exception as e:
    print("no door sfx", e)
for j in range(4):                                   # wet snow steps going up
    add(mus, crunch(0.55 + 0.1 * j, 40 + j), T["snow"] + 0.1 + j * 0.36, 0.9)
td = ex(T["bed"] - T["snow"])
add(mus, (0.10 * np.sin(2 * np.pi * (46 + 5 * td / td[-1]) * td) * np.minimum(1, td / 0.6)).astype(np.float32), T["snow"])
add(mus, swell(1.0, 0.35), T["bedw"] - 1.0)
hit(T["bedw"], 1.0)                                  # REVEAL
ding(T["bedw"] + 0.02, 0.4)
beat(T["any"] - 0.05, TOTAL, 0.8, sparse=True)

vbuf = np.zeros(n, np.float32)
add(vbuf, voice, 0.0)
env = np.convolve(np.abs(vbuf), np.ones(int(0.05 * SR)) / int(0.05 * SR), "same")
env = np.convolve(env, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
mix = mus * 0.50 * (1.0 - 0.5 * np.clip(env / 0.045, 0, 1))
add(mix, voice, 0.0)
for t_ in HUSS:
    add(mix, k808, t_, 0.25)
mix /= np.max(np.abs(mix)) * 1.08
with wave.open(D + "mix_raw.wav", "wb") as w_:
    w_.setnchannels(1), w_.setsampwidth(2), w_.setframerate(SR)
    w_.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())


ff(D + "mix_raw.wav", D + "mix.wav", f"volume={os.environ.get('GAIN', '5.4')}dB,alimiter=limit=0.80:attack=2:release=60:level=disabled")  # -14 LUFS, peaks under -1 dB

if __name__ == "__main__":
    import shots
    shots.run(sys.argv, dict(T=T, HUSS=HUSS, SNORE=SNORE, TURN=TURN, STEP=STEP, W2=W2, VO_END=VO_END, TOTAL=TOTAL, D=D,
                             IMGDIR=IMGDIR, MASKDIR=MASKDIR, DEPDIR=DEPDIR))
