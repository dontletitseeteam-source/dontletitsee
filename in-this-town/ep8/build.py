"""IN THIS TOWN #8 - 'Forty-Two Has a Hat' (package P9 IRL STREAM #2). 1080x1920, 30 fps, ~44 s. 0 credits.

Built from the #7 pictures, masks and tree puppet (../ep7: stream.py, tree.py, ui.py, people.py), because this run could not reach the picture model.
New in #8: the TREE talks (forty-two = Milo, its bulb mouth moves with the voice), the phone falls over and is picked up again, a shared clip,
the camera flips by itself, and needles grow over the screen at the end (show.py).

Usage:  python3 build.py <work_dir> audio|test|full|cover|video [times]
work_dir: scratch; voice = audio/L_<key>.mp3 + lines.json (vo8.py); pictures in IMGDIR (default ./img), masks in ./masks."""
import json, math, os, subprocess, sys, wave
import numpy as np

W, H, FPS, SR = 1080, 1920, 30, 44100
HERE = os.path.dirname(os.path.abspath(__file__))
EP1 = os.path.join(HERE, "..", "ep1")
LIB = os.path.join(HERE, "..", "..", "floor-0", "audio")
D = sys.argv[1].rstrip("/") + "/"
VO = os.environ.get("VODIR", os.path.join(HERE, "audio")).rstrip("/") + "/"
EP7 = os.path.join(HERE, "..", "ep7")
sys.path.insert(0, HERE)
sys.path.insert(1, EP7)


def rd(path):
    w = wave.open(path)
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return a.reshape(-1, w.getnchannels()).mean(1)


def ff(src, dst, af=None):
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", src] + (["-af", af] if af else [])
    subprocess.run(cmd + ["-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", dst], check=True)


# ---------------- the timeline: (id, file, gap after) ----------------
ORDER = [("rule", "L1", 0.20), ("used", "L2", 0.42), ("hi", "L3", 0.30), ("d1", "D1", 0.36), ("yeah", "L4", 0.14), ("extra", "L5", 0.20), ("back", "L6", 0.55),
         ("good", "L7", 0.12), ("bad", "L8", 0.50), ("okay", "L9", 0.14), ("blink", "L10", 0.10), ("PRINTS", None, 2.30), ("hello", "L11", 0.14), ("took", "L12", 0.36),
         ("d2", "D2", 0.10), ("ROOM", None, 1.70), ("wait", "L13", 0.30), ("hi2", "L14", 0.10), ("SIL", None, 1.05), ("HUSS", None, 0.20), ("d3", "D3", 0.0)]
TAIL = 2.30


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
HZ, hzs = chop(rd(D + "huss.wav"), [0, 1, 2, 0, 1, 2], 0.08)
z = lambda sec: np.zeros(int(sec * SR), np.float32)
LINES = json.load(open(VO + "lines.json"))
SILENT = {"PRINTS": 0.0, "ROOM": 0.0, "SIL": 0.0}
T, END, parts, t = {}, {}, [z(0.10)], 0.10
for id_, f, gap in ORDER:
    T[id_] = t
    if id_ == "HUSS":
        sig = HZ
    elif f:
        ff(VO + f"L_{f}.mp3" if os.path.exists(VO + f"L_{f}.mp3") else VO + f"L_{f}.wav", D + "l.wav")
        sig = rd(D + "l.wav") * (1.05 if f[0] == "D" else 1.0)
    else:
        sig = z(0.0)
    parts += [sig, z(gap)]
    END[id_] = t + len(sig) / SR
    t += len(sig) / SR + int(gap * SR) / SR
HUSS = [T["HUSS"] + s for s in hzs]
parts.append(z(TAIL))
voice = np.concatenate(parts)
with wave.open(D + "voice_in.wav", "wb") as w_:
    w_.setnchannels(1), w_.setsampwidth(2), w_.setframerate(SR)
    w_.writeframes((np.clip(voice, -1, 1) * 32000).astype(np.int16).tobytes())
ff(D + "voice_in.wav", D + "voice_c.wav", "highpass=f=70,acompressor=threshold=-26dB:ratio=3:attack=3:release=90:makeup=2.5,alimiter=limit=0.5:attack=1:release=40:level=disabled")
vc = rd(D + "voice_c.wav")
voice = np.pad(vc, (0, max(0, len(voice) - len(vc))))[:len(voice)] * 1.45
TOTAL = len(voice) / SR
W2 = []  # words with times (lines.json "words": phrase starts exact, words spread by syllables)
for id_, f, gap in ORDER:
    if f:
        for s, e, w in LINES[f]["words"]:
            W2.append((T[id_] + s, T[id_] + e, w, id_))


def word(id_, i=0):
    return [s for s, _, _, k in W2 if k == id_][i]


# how far forty-two's mouth is open (0..1) at 30 fps, from his own lines only
mouth = np.zeros(int(TOTAL * FPS) + 2)
for id_, f, gap in ORDER:
    if f and f[0] == "L":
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


# 1) morning: birds, the tree song, the beat; forty-two talks
beat(0.0, T["back"] - 0.1, 0.9, box=False)
tune(0.02, T["back"] - 0.2, 0.30)
r_ = np.random.default_rng(5)
for j in range(6):
    q = ex(0.11)
    f0 = r_.uniform(2600, 3800)
    add(mus, (np.sin(2 * np.pi * (f0 * q + 2500 * q * q)) * np.sin(np.pi * q / 0.11) ** 2).astype(np.float32), 0.3 + 0.41 * j + r_.uniform(0, 0.1), 0.08)
add(mus, whoosh(0.3, 0.45, 3), word("used", 5) - 0.12)  # the rewind to last night
add(mus, glitch(0.25, 0.6, 3), word("used", 5) - 0.05)
add(mus, glitch(0.18, 0.6, 4), T["hi"] - 0.12)
for j in range(3):
    add(mus, jingle, word("hi", 2) + 0.12 * j, 0.6)  # he hops: his bells
alert(T["d1"] - 0.34)
hit(T["yeah"] + 0.75, 0.5)  # the sign
add(mus, knock(1.0, 190, 3), T["yeah"] + 0.72)
add(mus, mbox(698.46 * 0.944, 2.2), word("extra", 2), 0.6)  # the wrong note
# 2) "it counted me back": the big one leans in
recstop(T["back"] - 0.05, 0.6)
add(mus, stomp(1.1, 1), T["back"] + 0.05)
add(mus, stomp(1.2, 2), word("back", 4))
tdr = ex(T["good"] - T["back"])
add(mus, ((0.12 * np.sin(2 * np.pi * 49 * tdr) + 0.07 * np.sin(2 * np.pi * 51.9 * tdr)) * np.minimum(1, tdr / 0.3)).astype(np.float32), T["back"])
# 3) the phone falls over; somebody walks past it
beat(T["good"] - 0.05, T["bad"] + 0.9, 0.75, box=False)
TIP = word("bad", 3) + 0.10
add(mus, whoosh(0.3, 0.6, 7), TIP - 0.05)
add(mus, crunch(1.3, 3), TIP + 0.22)
add(mus, knock(0.6, 120, 4), TIP + 0.24)
add(mus, wind(T["hello"] - TIP, 0.8, 4), TIP + 0.2)
tune(TIP + 0.5, T["PRINTS"] - 0.1, 0.12, s16 * 1.5, 0.972, 2.6, False)
STEPS = [T["PRINTS"] + 0.15 + 0.42 * j for j in range(6)]
for j, t_ in enumerate(STEPS):
    add(mus, crunch(1.0 + 0.25 * min(j, 5 - j), 20 + j), t_)
    add(mus, stomp(0.35 + 0.1 * min(j, 5 - j), 30 + j), t_)
# 4) they took forty-one; the clip: a living room, the lights go out, two stay on
hit(word("took", 3), 0.55)
alert(T["d2"] - 0.34)
tune(T["d2"], T["ROOM"] + 0.3, 0.13, s16 * 1.35, 1.0, 3.2, False)
ticks(T["d2"] + 0.2, T["wait"] - 0.4, 0.09)
OFFS = [T["ROOM"] + 0.15 + 0.09 * j for j in range(11)]
for j, t_ in enumerate(OFFS):
    add(mus, zap(0.7, j), t_)
td = ex(T["wait"] - T["ROOM"])
add(mus, ((0.12 * np.sin(2 * np.pi * 46 * td) + 0.06 * np.sin(2 * np.pi * 69.3 * td)) * np.minimum(1, td / 0.6)).astype(np.float32), T["ROOM"])
add(mus, glitch(0.22, 0.9, 5), T["wait"] - 0.18)
# 5) somebody picks up the phone; "did you say hello?"; the camera flips by itself
add(mus, whoosh(0.5, 0.5, 9), T["wait"] + 0.55)
add(mus, crunch(0.8, 9), T["wait"] + 0.45)
add(mus, swell(T["HUSS"] - T["hi2"] + 0.1, 0.55), T["hi2"] - 0.05)
SPAM = [T["SIL"] + 0.05 + 0.085 * j for j in range(12)]
for j, t_ in enumerate(SPAM):
    blip(t_, 0.10, 1150 + 90 * (j % 4))
FLIP = T["HUSS"] - 0.16
add(mus, whoosh(0.4, 0.7, 30), FLIP - 0.1)
hit(T["HUSS"] - 0.04, 1.1)
for j, t_ in enumerate(HUSS):
    add(mus, k808, t_, 0.3)
    add(mus, jingle, t_ + 0.05, 0.6)
# 6) forty-three
alert(T["d3"] - 0.34, 0.6)
beat(T["d3"] + 0.02, TOTAL - 0.2, 0.7, sparse=True, box=False)
tune(T["d3"] + 0.02, TOTAL - 0.3, 0.26, det=0.972)
hit(word("d3", -1), 0.8)
for j in range(14):
    add(mus, frost(0.5, j), word("d3", -1) + 0.1 + 0.11 * j)  # needles growing
for j, t_ in enumerate((T["rule"] + 0.9, T["used"] + 0.3, T["hi"] + 0.5, T["hi"] + 1.4, T["yeah"] + 0.3, T["good"] + 0.3, T["okay"] + 0.3, T["hello"] + 0.2, T["wait"] + 0.3)):
    blip(t_, 0.08)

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
    print({k: round(v, 2) for k, v in T.items()}, "TOTAL", round(TOTAL, 2), "HUSS", [round(x, 2) for x in HUSS])
    if mode != "audio":
        import show
        show.run(sys.argv, dict(T=T, END=END, HUSS=HUSS, OFFS=OFFS, SPAM=SPAM, STEPS=STEPS, TIP=TIP, FLIP=FLIP, W2=W2, TOTAL=TOTAL, D=D, mouth=mouth, HERE=HERE))
