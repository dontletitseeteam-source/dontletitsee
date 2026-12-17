"""IN THIS TOWN #9 - 'The Last Present'. 1080x1920, 30 fps, ~45 s. 0 credits.

New in #9: the thing is a gift-wrapped somebody (wrap_paint.py -> one img2img blend -> wrap.py tints and prints the paper), so one picture plays the thing AND the wrapped
family; the paper breathes; the hero talks to us; Grandma's tag is read by a second voice; the score is our trap beat with "Deck the Halls" (public domain) and
crumpling paper as hi-hats.

Usage:  python3 build.py <work_dir> audio|test|full|cover|video [times]
work_dir: scratch; voice lines in VODIR (default ./audio), pictures in IMGDIR (default ./img), masks in ./masks."""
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
ORDER = [("rule", "C1_0", 0.20), ("reason", "C1_1", 0.42), ("four", "C2_0", 0.22), ("five", "C2_1", 0.46),
         ("socks", "C3_0", 0.20), ("candle", "C3_1", 0.18), ("ham", "C3_2", 0.20), ("deo", "C3_3", 0.46),
         ("last", "C4_0", 0.26), ("breath", "C4_1", 0.08), ("H1", None, 0.22), ("leave", "C5_0", 0.18), ("pan", "C5_1", 0.50),
         ("peel", "C6_0", 0.20), ("one", "C6_1", 0.30), ("RIP", None, 1.15), ("tag", "C7_0", 0.14), ("gram", "C7_1", 0.40), ("G", "G1_0", 0.42),
         ("HUSS", None, 0.14), ("paper", "C8_0", 0.22), ("mom", "C8_1", 0.36), ("walk", "C9_0", 0.18), ("see", "C9_1", 0.04), ("H3", None, 0.30),
         ("us", "C10_0", 0.40), ("count", "C10_1", 0.0)]
TAIL = 3.0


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
ff(os.path.join(EP1, "huss_adam_raw.mp3"), D + "snore.wav", "asetrate=44100*0.66,aresample=44100,atempo=1.75,aecho=0.8:0.5:60:0.25,lowpass=f=3400")
HZ, hzs = chop(rd(D + "huss.wav"), [0, 1, 2, 0, 1, 2], 0.08)
SN, sns = chop(rd(D + "snore.wav"), [0, 1, 2], 0.14)
z = lambda sec: np.zeros(int(sec * SR), np.float32)
LINES = json.load(open(VO + "lines.json"))
T, END, parts, t = {}, {}, [z(0.06)], 0.06
for id_, f, gap in ORDER:
    T[id_] = t
    if id_ == "HUSS":
        sig = HZ
    elif id_ in ("H1", "H3"):
        sig = SN * 0.95
    elif f:
        ff(VO + f"L_{f}.mp3" if os.path.exists(VO + f"L_{f}.mp3") else VO + f"L_{f}.wav", D + "l.wav")
        sig = rd(D + "l.wav")
        if id_ == "G":
            sig = sig / (np.sqrt(np.mean(sig[np.abs(sig) > 0.02] ** 2)) + 1e-6) * 0.22
    else:
        sig = z(0.0)
    parts += [sig, z(gap)]
    END[id_] = t + len(sig) / SR
    t += len(sig) / SR + int(gap * SR) / SR
HUSS = [T["HUSS"] + s for s in hzs]
B1, B3 = [T["H1"] + s for s in sns], [T["H3"] + s for s in sns]
BT = [END["count"] + 0.62 + s for s in sns]  # the last breaths: one of them at the table
parts.append(z(TAIL))
voice = np.concatenate(parts)
i_ = int((END["count"] + 0.62) * SR)
voice[i_:i_ + len(SN)] += SN[:len(voice) - i_] * 0.75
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


# how far the kid's mouth is open (0..1) at 30 fps, from his own lines only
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

# "Deck the Halls" (Nos Galan, Welsh, 16th-18th c.: public domain) as a music box, in eighths
DK = [(0, 392.0), (3, 349.23), (4, 329.63), (6, 293.66), (8, 261.63), (10, 293.66), (12, 329.63), (14, 261.63), (16, 293.66), (17, 329.63), (18, 349.23), (19, 293.66), (20, 329.63), (23, 293.66),
      (24, 261.63), (26, 246.94), (28, 261.63)]
DK_LEN = 32


def tune(t0, t1, g=0.3, step_=None, det=1.0, dec=4.0, oct2=True):
    st, k = step_ or s16 * 2, 0
    while True:
        for p, f in DK:
            t_ = t0 + (k * DK_LEN + p) * st
            if t_ >= t1:
                return
            add(mus, mbox(f * 2 * det, dec), t_, g)
            if oct2:
                add(mus, mbox(f * 4 * det, dec + 2), t_, g * 0.25)
        k += 1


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


def pop(at_, f=520, g=0.5):
    q = ex(0.10)
    add(mus, (np.sin(2 * np.pi * (f + 500 * np.exp(-q * 60)) * q) * np.exp(-q * 38)).astype(np.float32), at_, g)


def crinkle(sec=0.18, g=0.5, seed=0, dens=420):
    """gift paper: a burst of tiny dry snaps"""
    r = np.random.default_rng(400 + seed)
    out = np.zeros(int(sec * SR), np.float32)
    for _ in range(int(dens * sec)):
        p, L_ = int(r.uniform(0, max(1, len(out) - 260))), int(r.integers(20, 160))
        out[p:p + L_] += r.standard_normal(L_).astype(np.float32) * np.exp(-np.arange(L_) / (L_ * 0.25)).astype(np.float32) * r.pareto(2.2) * 0.35
    q = np.arange(len(out)) / len(out)
    return bp(np.clip(out, -1.5, 1.5), 1400, 11000) * (np.sin(np.pi * np.clip(q, 0, 1)) ** 0.5).astype(np.float32) * g


def breathe(at_, sec=0.40, g=0.6, seed=0):
    """paper sucked in, then blown out"""
    add(mus, crinkle(sec * 0.55, g, seed, 620), at_)
    add(mus, crinkle(sec * 0.5, g * 0.6, seed + 50, 300), at_ + sec * 0.6)


def paperrip(sec=0.5, g=0.9, seed=0):
    q = ex(sec)
    r = np.random.default_rng(500 + seed)
    gate = np.repeat(r.uniform(0.1, 1.0, len(q) // 90 + 1) ** 1.6, 90)[:len(q)]
    return (bp(nz(sec, 500 + seed)[:len(q)], 700, 11000) * gate * (0.5 + 0.5 * np.sin(np.pi * q / q[-1])) * np.minimum(1, (q[-1] - q) / 0.02) * g).astype(np.float32)


def drone(t0, t1, f=49.0, g=0.12):
    td = ex(t1 - t0)
    add(mus, ((g * np.sin(2 * np.pi * f * td) + 0.55 * g * np.sin(2 * np.pi * f * 1.059 * td)) * np.minimum(1, td / 0.4) * np.minimum(1, (td[-1] - td) / 0.15)).astype(np.float32), t0)


# 1) the rule: bright beat + the carol; crumpling paper is the hi-hat
beat(0.0, T["socks"] - 0.10, 1.0, box=False)
tune(0.02, T["socks"] - 0.15, 0.30)
for j in range(int((T["last"] - 0.2) / (s16 * 4))):
    add(mus, crinkle(0.09, 0.50 if j % 2 else 0.32, j, 900), j * s16 * 4 + s16 * 2)
TILT = [0.42, T["rule"] + 1.75]
for j, t_ in enumerate(TILT):
    add(mus, crinkle(0.32, 0.9, 30 + j, 700), t_)
    add(mus, knock(0.5, 120, j), t_ + 0.05)
add(mus, whoosh(0.22, 0.35, 6), T["reason"] - 0.14)
hit(T["reason"], 0.7)
SUCK0 = [word("reason", 1), word("reason", 5)]
for j, t_ in enumerate(SUCK0):
    breathe(t_, 0.40, 0.8, j)
FOUR = [T["four"] - 0.11 + 0.19 * j for j in range(4)]
for j, t_ in enumerate(FOUR):
    pop(t_, (523, 587, 659, 784)[j], 0.55)
w5p = word("five", 2) + 0.02
FIVE = [T["five"] - 0.05 + (w5p - T["five"] + 0.05) * j / 4.4 for j in range(4)] + [w5p]
for j, t_ in enumerate(FIVE):
    pop(t_, (523, 587, 659, 784, 370)[j], 0.5)
hit(FIVE[4], 0.9)
add(mus, mbox(370, 2.4), FIVE[4], 0.6)  # the wrong note
# 2) four presents: rip + a note each, the carol's fa-la-la
OPEN = [T["socks"], T["candle"], T["ham"], T["deo"]]
for j, t_ in enumerate(OPEN):
    add(mus, paperrip(0.24, 0.9, j), t_ - 0.20)
    add(mus, k808, t_ - 0.02, 0.9)
    for i, f in enumerate(((523.25, 659.25), (587.33, 698.46), (659.25, 783.99), (293.66, 277.18))[j]):
        add(mus, mbox(f * 2, 4), t_ + 0.07 * i, 0.5)
beat(T["socks"] - 0.10, T["deo"] - 0.05, 0.8, sparse=True, box=False)
recstop(T["deo"] + 0.55, 0.6)
# 3) the last one: the music is gone, it breathes
hit(T["last"], 1.0)
drone(T["last"], T["leave"] - 0.05, 46, 0.13)
add(mus, swell(0.9, 0.35), word("last", 5) - 0.8)
hit(word("last", 6), 0.9)
for j, t_ in enumerate(B1):
    breathe(t_, 0.42, 1.0, 10 + j)
    add(mus, k808, t_, 0.35)
# 4) pancakes: silly beat; closer in every cut
beat(T["leave"], T["peel"] - 0.35, 0.8, box=False)
tune(T["leave"], T["peel"] - 0.4, 0.26)
CLOSE = [T["leave"], word("leave", 2), T["pan"], word("pan", 3)]
for j, t_ in enumerate(CLOSE[1:]):
    add(mus, crinkle(0.30, 0.8, 60 + j, 700), t_ - 0.02)
    add(mus, stomp(0.8 + 0.2 * j, j), t_)
recstop(T["peel"] - 0.36, 0.8)
# 5) that night: a clock, one piece of tape
ticks(T["peel"] - 0.1, T["RIP"], 0.12)
drone(T["peel"], T["tag"], 49, 0.10)
tune(T["peel"], T["RIP"] - 0.3, 0.12, s16 * 3.4, 0.972, 2.6, False)
tp = word("peel", 3)
add(mus, ripsnd(END["peel"] - tp - 0.1, 0.85, 1), tp)
RT = T["RIP"] - 0.16
add(mus, paperrip(0.42, 1.2, 9), RT)
hit(RT + 0.38, 0.9)
EYE = RT + 0.42
for j, dt in enumerate((0.36, 0.60)):  # it blinks, wetly
    q = ex(0.05)
    add(mus, (bp(nz(0.05, 600 + j), 500, 3000) * np.exp(-q * 60)).astype(np.float32), EYE + dt, 0.8)
# 6) the tag
boxline(T["tag"], T["HUSS"] - 0.5, CELL_LOW, 0.16, 1.6, 0.985)
add(mus, crinkle(0.2, 0.6, 70, 500), T["tag"] - 0.05)
add(mus, whoosh(0.20, 0.3, 12), T["G"] - 0.16)
add(mus, wind(END["G"] - T["G"] + 0.4, 0.5, 4), T["G"])
drone(T["G"], T["HUSS"], 43.6, 0.15)
add(mus, swell(0.7, 0.5), T["HUSS"] - 0.72)
# 7) it sees us, it tears itself out
hit(T["HUSS"] - 0.03, 1.2)
for j, t_ in enumerate(HUSS):
    add(mus, k808, t_, 0.3)
    add(mus, paperrip(0.17, 0.9, 20 + j), t_ + 0.02)
    add(mus, crinkle(0.18, 0.8, 80 + j, 900), t_)
add(mus, paperrip(0.5, 1.2, 33), T["paper"] - 0.42)
hit(T["paper"] - 0.30, 0.9)
# 8) so we are the ones in paper: the beat is back
beat(T["paper"] - 0.02, T["walk"] - 0.20, 0.95, box=False)
tune(T["paper"], T["walk"] - 0.25, 0.30)
WRAP = [word("paper", 2) - 0.02 + 0.16 * j for j in range(3)]
for j, t_ in enumerate(WRAP):
    add(mus, ripsnd(0.14, 0.9, 40 + j), t_)
    add(mus, crinkle(0.15, 0.9, 90 + j, 900), t_)
LINE = [T["paper"] + (word("paper", 6) - T["paper"]) + 0.0, ]
TAPE = [word("mom", 1) + 0.05, word("mom", 3) - 0.05, word("mom", 3) + 0.16]
for j, t_ in enumerate(TAPE):
    add(mus, ripsnd(0.16, 0.9, 50 + j), t_)
    add(mus, knock(0.5, 240, 9 + j), t_ + 0.14)
recstop(T["walk"] - 0.22, 0.8)
# 9) it walks round the table
drone(T["walk"], T["us"] - 0.1, 46, 0.14)
tune(T["walk"], T["us"] - 0.2, 0.13, s16 * 3.2, 0.972, 2.6, False)
STEPS = []
t_ = T["walk"] + 0.05
while t_ < T["see"] - 0.1:
    STEPS.append(t_)
    add(mus, stomp(0.9, 70 + len(STEPS)), t_)
    add(mus, crinkle(0.26, 0.7, 100 + len(STEPS), 600), t_ + 0.06)
    t_ += 0.50
for j, t_ in enumerate(B3):
    breathe(t_, 0.42, 1.0, 120 + j)
    add(mus, k808, t_, 0.4)
# 10) four of us. five.
US = [T["us"] + 0.04 + 0.19 * j for j in range(4)]
for j, t_ in enumerate(US):
    pop(t_, (523, 587, 659, 784)[j], 0.5)
DARK = (END["us"] + 0.06, T["count"] + 0.10)
add(mus, zap(0.9, 3), DARK[0])
add(mus, glitch(0.16, 0.7, 5), DARK[0] - 0.02)
add(mus, zap(0.7, 4), DARK[1])
w5 = word("count", 4)
C5 = [T["count"] + 0.12 + (w5 - T["count"] - 0.20) * j / 4 for j in range(4)] + [w5 + 0.02]
for j, t_ in enumerate(C5):
    pop(t_, (523, 587, 659, 784, 370)[j], 0.5)
hit(w5, 1.2)
add(mus, mbox(370, 2.0), w5, 0.7)
drone(w5, TOTAL - 0.1, 46, 0.13)
tune(END["count"] + 0.25, TOTAL - 0.15, 0.22, s16 * 2.2, 0.985, 3.0, False)
for j, t_ in enumerate(BT):
    breathe(t_, 0.42, 1.0, 140 + j)
ENDCUT = [END["count"] + 0.58, END["count"] + 1.12, END["count"] + 1.62]
for j, t_ in enumerate(ENDCUT):
    add(mus, whoosh(0.16, 0.35, 60 + j), t_ - 0.10)
    add(mus, k808, t_, 0.6)
for j in range(4):
    add(mus, knock(0.6, 420 - 20 * j, 80 + j), ENDCUT[2] + 0.12 + 0.07 * j)  # fingers on the table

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
ff(D + "mix_raw.wav", D + "mix.wav", f"volume={os.environ.get('GAIN', '7.4')}dB,alimiter=limit=0.80:attack=2:release=60:level=disabled")

if __name__ == "__main__":
    mode = sys.argv[2] if len(sys.argv) > 2 else "audio"
    print({k: round(v, 2) for k, v in T.items()}, "TOTAL", round(TOTAL, 2), "HUSS", [round(x, 2) for x in HUSS])
    if mode != "audio":
        import show
        show.run(sys.argv, dict(T=T, END=END, HUSS=HUSS, B1=B1, B3=B3, BT=BT, W2=W2, TOTAL=TOTAL, D=D, mouth=mouth, HERE=HERE, TILT=TILT, SUCK0=SUCK0, FOUR=FOUR, FIVE=FIVE, OPEN=OPEN,
                                CLOSE=CLOSE, EYE=EYE, RT=RT, WRAP=WRAP, TAPE=TAPE, STEPS=STEPS, US=US, DARK=DARK, C5=C5, ENDCUT=ENDCUT, word=word, SR=SR))
