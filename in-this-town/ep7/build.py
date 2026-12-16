"""IN THIS TOWN #7 - 'Forty-One Has Legs' (package P9 IRL STREAM). 1080x1920, 30 fps, ~42 s. 0 credits.

New in #7: a live stream. Milo TALKS (his jaw moves with the voice, he blinks, he holds the phone), a live chat and a donation robot interrupt him, and the
thing is a Christmas tree whose bulbs are switched one by one by the engine and whose legs walk and run (stream.py, tree.py).

Usage:  python3 build.py <work_dir> audio|test|full|cover|video [times]
work_dir: L_<chunk>_<i>.wav + lines.json (vo_pick.py); pictures in IMGDIR (default ./img), masks in ./masks."""
import json, math, os, subprocess, sys, wave
import numpy as np

W, H, FPS, SR = 1080, 1920, 30, 44100
HERE = os.path.dirname(os.path.abspath(__file__))
EP1 = os.path.join(HERE, "..", "ep1")
LIB = os.path.join(HERE, "..", "..", "floor-0", "audio")
D = sys.argv[1].rstrip("/") + "/"
VO = os.environ.get("VODIR", os.path.join(HERE, "audio")).rstrip("/") + "/"
sys.path.insert(0, HERE)


def rd(path):
    w = wave.open(path)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a.reshape(-1, w.getnchannels()).mean(1)


def ff(src, dst, af=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src] + (["-af", af] if af else [])
    subprocess.run(cmd + ["-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", dst], check=True)


# ---------------- the timeline: (id, file, gap after) ----------------
ORDER = [("rule", "C1_0", 0.16), ("extra", "C1_1", 0.30), ("sochat", "C2_0", 0.06), ("were", "C2_1", 0.22), ("sign", "C2_2", 0.24), ("need", "C3_0", 0.12), ("own", "C3_1", 0.34),
         ("n38", "C4_0", 0.16), ("n39", "C4_1", 0.16), ("n40", "C4_2", 0.42), ("n41", "C4_3", 0.62), ("d1", "D1", 0.50),
         ("ha", "C5_0", 0.10), ("good", "C5_1", 0.34), ("wait", "C6_0", 0.34), ("where", "C6_1", 0.48), ("d2", "D2", 0.36), ("yeah", "C7_0", 0.10), ("flip", "C7_1", 0.34),
         ("HUSS", None, 0.10), ("okay", "C8_0", 0.16), ("home", "C8_1", 0.14), ("lock", "C8_2", 0.40), ("guys", "C9_0", 0.12), ("typing", "C9_1", 0.42), ("d3", "D3", 0.72), ("chat", "C10_0", 2.55),
         ("DAWN", None, 1.50), ("d4", "D4", 0.0)]
TAIL = 2.35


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


ff(os.path.join(EP1, "huss_adam_raw.mp3"), D + "huss.wav", "asetrate=44100*0.80,aresample=44100,atempo=2.0,atempo=1.45,aecho=0.8:0.6:45|110:0.35|0.18")
ff(os.path.join(EP1, "huss_adam_raw.mp3"), D + "snore.wav", "asetrate=44100*0.62,aresample=44100,atempo=1.5,aecho=0.8:0.5:60:0.25,lowpass=f=3000")
HZ, hzs = chop(rd(D + "huss.wav"), [0, 1, 2, 0, 1, 2], 0.08)
SN, sns = chop(rd(D + "snore.wav"), [0, 1, 2], 0.22)
z = lambda sec: np.zeros(int(sec * SR), np.float32)
LINES = json.load(open(VO + "lines.json"))
T, END, parts, t = {}, {}, [z(0.10)], 0.10
for id_, f, gap in ORDER:
    T[id_] = t
    if id_ == "HUSS":
        sig = HZ
    elif f:
        ff(VO + f"L_{f}.mp3" if os.path.exists(VO + f"L_{f}.mp3") else VO + f"L_{f}.wav", D + "l.wav")
        sig = rd(D + "l.wav")
        sig = sig * {"chat": 0.62, "wait": 0.85, "where": 0.8}.get(id_, 1.0) * (1.05 if id_[0] == "d" and id_[1:].isdigit() else 1.0)
    else:
        sig = z(0.0)
    parts += [sig, z(gap)]
    END[id_] = t + len(sig) / SR
    t += len(sig) / SR + int(gap * SR) / SR
HUSS = [T["HUSS"] + s for s in hzs]
SNT = END["chat"] + 0.95  # the slow breathing in the dark
SNORE = [SNT + s for s in sns]
DAWN = T["DAWN"]
parts.append(z(TAIL))
voice = np.concatenate(parts)
add_at = int(SNT * SR)
voice[add_at:add_at + len(SN)] += SN[:len(voice) - add_at] * 0.9
with wave.open(D + "voice_in.wav", "wb") as w_:
    w_.setnchannels(1), w_.setsampwidth(2), w_.setframerate(SR)
    w_.writeframes((np.clip(voice, -1, 1) * 32000).astype(np.int16).tobytes())
ff(D + "voice_in.wav", D + "voice_c.wav", "highpass=f=70,acompressor=threshold=-26dB:ratio=3:attack=3:release=90:makeup=2.5,alimiter=limit=0.5:attack=1:release=40:level=disabled")
vc = rd(D + "voice_c.wav")
voice = np.pad(vc, (0, max(0, len(voice) - len(vc))))[:len(voice)] * 1.45
TOTAL = len(voice) / SR
W2 = []  # words with times: spread over each line by whisper (lines.json "words") or evenly
for id_, f, gap in ORDER:
    if f:
        for s, e, w in LINES[f]["words"]:
            W2.append((T[id_] + s, T[id_] + e, w, id_))


def word(id_, i=0):
    return [s for s, _, _, k in W2 if k == id_][i]


# how far Milo's mouth is open (0..1) at 30 fps, from his own lines only
mouth = np.zeros(int(TOTAL * FPS) + 2)
for id_, f, gap in ORDER:
    if f and f[0] == "C":
        a0, a1 = int(T[id_] * SR), int(END[id_] * SR)
        e = np.sqrt(np.convolve(voice[a0:a1] ** 2, np.ones(1764) / 1764, "same"))
        e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** 0.8
        for i in range(int(T[id_] * FPS), int(END[id_] * FPS) + 1):
            q = int(i / FPS * SR) - a0
            if 0 <= q < len(e):
                mouth[i] = max(mouth[i], e[q])
mouth = np.convolve(mouth, [0.25, 0.5, 0.25], "same")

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

# "O Tannenbaum" (folk tune, 16th c. / 1824: public domain) as a music box, 16ths of the beat: the trees' own song
TN = [(0, 261.63), (2, 349.23), (5, 349.23), (6, 349.23), (10, 392.0), (14, 440.0), (17, 440.0), (18, 440.0), (24, 440.0), (26, 392.0), (28, 440.0), (30, 466.16), (34, 329.63), (38, 392.0), (42, 349.23)]
TN_LEN = 48


def tune(t0, t1, g=0.3, step_=None, det=1.0, dec=4.0, oct2=True):
    st, k = step_ or s16, 0
    while True:
        for p, f in TN:
            t_ = t0 + (k * TN_LEN + p) * st
            if t_ >= t1:
                return
            add(mus, mbox(f * 2 * det, dec), t_, g)
            if oct2:
                add(mus, mbox(f * 4 * det, dec + 2), t_, g * 0.25)
        k += 1


def blip(at_, g=0.12, f=1250):
    """a chat message lands"""
    q = ex(0.06)
    add(mus, (np.sin(2 * np.pi * (f + 900 * q / 0.06) * q) * np.exp(-q * 60)).astype(np.float32), at_, g)


def alert(at_, g=0.75):
    """the donation sound: our own four-note bell run"""
    for i, f in enumerate((784.0, 987.8, 1174.7, 1568.0)):
        add(mus, mbox(f, 5), at_ + 0.055 * i, g * (0.7 + 0.1 * i))


def stomp(g=1.0, seed=0):
    """a heavy boot in snow"""
    q = ex(0.4)
    return ((1.2 * np.sin(2 * np.pi * (58 - 22 * q) * q) * np.exp(-q * 12)) * g).astype(np.float32) + np.pad(crunch(0.7 * g, seed), (0, max(0, len(q) - int(0.32 * SR))))[:len(q)]


def zap(g=0.5, seed=0):
    """a bulb goes out"""
    q = ex(0.09)
    return ((bp(nz(0.09, 200 + seed), 2500, 9000) * np.exp(-q * 70) + 0.5 * np.sin(2 * np.pi * 3100 * q) * np.exp(-q * 120)) * g).astype(np.float32)


def glitch(sec, g=0.5, seed=0):
    r = np.random.default_rng(300 + seed)
    x = nz(sec, 300 + seed)
    gate = np.repeat((r.random(len(x) // 700 + 1) > 0.5) * r.uniform(0.3, 1, len(x) // 700 + 1), 700)[:len(x)]
    return (np.round(x * 3) / 3 * gate * g * 0.4).astype(np.float32)


# 1) the rule: bright beat + the tree song; the thing takes one step closer behind him
beat(0.0, T["n38"] - 0.12, 1.0, box=False)
tune(0.02, T["n38"] - 0.2, 0.30)
STEP0 = [0.62, T["extra"] + 0.35, T["extra"] + 1.35]
for j, t_ in enumerate(STEP0):
    add(mus, stomp(0.75 + 0.1 * j, j), t_)
add(mus, whoosh(0.22, 0.3, 6), T["sochat"] - 0.14)
hit(T["were"], 0.5)
add(mus, knock(1.0, 190, 3), T["sign"] - 0.02)
ding(T["own"] + 0.5, 0.5)
# 2) counting: whip pans, a camera click per tree, then everything stops on forty-one
recstop(T["n38"] - 0.10, 0.5)
for j, k_ in enumerate(("n38", "n39", "n40")):
    add(mus, whoosh(0.24, 0.5, 20 + j), T[k_] - 0.16)
    add(mus, k808, T[k_], 0.8)
    add(mus, mbox((523.25, 587.33, 659.25)[j], 6), T[k_], 0.5)
add(mus, whoosh(0.4, 0.6, 24), T["n41"] - 0.30)
add(mus, mbox(698.46 * 0.944, 2.2), T["n41"], 0.6)  # the wrong note
tdr = ex(T["ha"] - T["n41"])
add(mus, ((0.12 * np.sin(2 * np.pi * 49 * tdr) + 0.07 * np.sin(2 * np.pi * 51.9 * tdr)) * np.minimum(1, tdr / 0.3)).astype(np.float32), T["n41"])
add(mus, wind(T["HUSS"] - T["n41"], 0.6, 2), T["n41"])
alert(T["d1"] - 0.34)
for j in range(2):
    add(mus, stomp(0.8, 5 + j), T["d1"] + 1.30 + 0.26 * j)  # it taps its boots
# 3) "Good one, chat." the beat is back for a second, then the gap in the row
beat(T["ha"] - 0.05, T["wait"] - 0.1, 0.85, box=False)
recstop(T["wait"] - 0.10, 0.8)
tune(T["wait"], T["flip"] - 0.2, 0.16, s16 * 1.5, 0.972, 2.6, False)
hit(T["where"], 0.6)
alert(T["d2"] - 0.34)
for j in range(4):  # boots behind the phone, its shadow grows with every one
    add(mus, stomp(0.75 + 0.15 * j, 60 + j), T["d2"] + 0.35 + (END["flip"] - T["d2"] - 0.35) * j / 4)
    add(mus, jingle, T["d2"] + 0.42 + (END["flip"] - T["d2"] - 0.35) * j / 4, 0.25)
add(mus, whoosh(0.5, 0.7, 30), END["flip"] + 0.02)
# 4) it runs: stomps on every huss
hit(T["HUSS"] - 0.04, 1.1)
RUN = []
t_ = T["HUSS"] - 0.02
while t_ < T["okay"] - 0.25:
    RUN.append(t_)
    add(mus, stomp(1.2, 10 + len(RUN)), t_)
    add(mus, jingle, t_ + 0.05, 0.6)
    t_ += s16 * 2
for j, t_ in enumerate(HUSS):
    add(mus, k808, t_, 0.3)
add(mus, glitch(0.22, 0.9, 1), T["okay"] - 0.26)
# 5) home: quiet, safe, a clock; the chat goes mad
try:
    lib("door_slam_wood.mp3", T["okay"] - 0.06, 0.7, 0.0, 0.9)
except Exception as e:
    print("no door sfx", e)
tune(T["okay"] + 0.2, T["d3"] - 0.4, 0.15, s16 * 1.35, 1.0, 3.2, False)
ticks(T["okay"] + 0.4, T["d3"] - 0.4, 0.10)
SPAM = [T["lock"] + 0.25 + 0.11 * j * (1 - 0.018 * j) for j in range(30)]
SPAM = [s for s in SPAM if s < T["d3"] - 0.40]
for j, t_ in enumerate(SPAM):
    blip(t_, 0.10, 1150 + 90 * (j % 4))
for j, t_ in enumerate((T["rule"] + 0.9, T["extra"] + 0.1, T["extra"] + 1.0, T["were"] + 0.5, T["sign"] + 0.5, T["own"] + 0.2, T["wait"] + 0.2, T["where"] + 0.25)):
    blip(t_, 0.08)
alert(T["d3"] - 0.34)
hit(END["d3"] + 0.02, 0.8)
# 6) its lights go out one by one; two stay on
td = ex(DAWN - END["d3"])
add(mus, ((0.12 * np.sin(2 * np.pi * 46 * td) + 0.06 * np.sin(2 * np.pi * 69.3 * td)) * np.minimum(1, td / 0.6)).astype(np.float32), END["d3"])
OFFS = [END["chat"] + 0.10 + 0.075 * j for j in range(11)]
for j, t_ in enumerate(OFFS):
    add(mus, zap(0.7, j), t_)
for j, t_ in enumerate(SNORE):
    add(mus, stomp(1.0, 40 + j), t_ + 0.04)
add(mus, swell(0.6, 0.5), DAWN - 0.80)
add(mus, glitch(0.20, 1.0, 2), DAWN - 0.20)
# 7) morning: birds, the tree song, sweet; one more tree
beat(DAWN + 0.02, TOTAL - 0.2, 0.75, sparse=True, box=False)
tune(DAWN + 0.02, TOTAL - 0.3, 0.32)
r_ = np.random.default_rng(5)
for j in range(7):
    q = ex(0.11)
    f0 = r_.uniform(2600, 3800)
    add(mus, (np.sin(2 * np.pi * (f0 * q + 2500 * q * q)) * np.sin(np.pi * q / 0.11) ** 2).astype(np.float32), DAWN + 0.1 + 0.23 * j + r_.uniform(0, 0.1), 0.10)
add(mus, knock(1.2, 170, 8), DAWN + 0.30)
alert(T["d4"] - 0.34)
hit(word("d4", -1), 0.7)
for j in range(3):
    add(mus, jingle, END["d4"] + 0.15 + 0.16 * j, 0.8)  # the small one shivers

vbuf = np.zeros(n, np.float32)
add(vbuf, voice, 0.0)
env = np.convolve(np.abs(vbuf), np.ones(int(0.05 * SR)) / int(0.05 * SR), "same")
env = np.convolve(env, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
mix = mus * 0.50 * (1.0 - 0.62 * np.clip(env / 0.040, 0, 1))
add(mix, voice, 0.0)
for t_ in HUSS:
    add(mix, k808, t_, 0.25)
mix[-int(0.12 * SR):] *= np.linspace(1, 0, int(0.12 * SR))
mix /= np.max(np.abs(mix)) * 1.08
with wave.open(D + "mix_raw.wav", "wb") as w_:
    w_.setnchannels(1), w_.setsampwidth(2), w_.setframerate(SR)
    w_.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())
ff(D + "mix_raw.wav", D + "mix.wav", f"volume={os.environ.get('GAIN', '5.8')}dB,alimiter=limit=0.80:attack=2:release=60:level=disabled")

if __name__ == "__main__":
    mode = sys.argv[2] if len(sys.argv) > 2 else "audio"
    print({k: round(v, 2) for k, v in T.items()}, "TOTAL", round(TOTAL, 2), "HUSS", [round(x, 2) for x in HUSS], "SNORE", [round(x, 2) for x in SNORE])
    if mode != "audio":
        import stream
        stream.run(sys.argv, dict(T=T, END=END, HUSS=HUSS, SNORE=SNORE, RUN=RUN, OFFS=OFFS, SPAM=SPAM, STEP0=STEP0, DAWN=DAWN, W2=W2, TOTAL=TOTAL, D=D, mouth=mouth, HERE=HERE))
