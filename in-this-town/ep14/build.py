"""IN THIS TOWN #14 - 'Out by the Curb'. 1080x1920, 30 fps, ~44 s. 0 credits.

New in #14: THE ONE ON THE CURB, a puppet made of twelve put-out trees (paint_curb.py -> one img2img blend -> curb.py): its dead bulbs light up with no cord, two of
them are its eyes, its coat of branches opens in two to show the trunks inside; twelve put-out trees laid along a real street plate in code (the count is always
right); the score is our trap beat with "Good King Wenceslas" (the St Stephen's Day carol for December 26: words 1853, tune 1582, public domain).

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
ORDER = [("rule", "C1_0", 0.30), ("mom", "C2_0", 0.14), ("drag", "C2_1", 0.34), ("houses", "C3_0", 0.16), ("thirteen", "C3_1", 0.50),
         ("one", "C4_0", 0.62), ("tinsel", "C4_1", 0.42), ("night", "C5_0", 0.10), ("H1", None, 0.16), ("cord", "C5_1", 0.42),
         ("window", "C6_0", 0.20), ("dont", "C6_1", 0.26), ("ask", "C7_0", 0.14), ("HUSS", None, 0.16), ("eating", "C7_1", 0.12), ("wearing", "C7_2", 0.55),
         ("houses2", "C8_0", 0.22), ("corner", "C8_1", 0.26), ("M", "M1_0", 0.26), ("down", "C8_2", 0.30), ("END", None, 0.0)]
TAIL = 2.7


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
    elif id_ == "H1":
        sig = SN * 0.95
    elif f:
        ff(VO + f"L_{f}.mp3" if os.path.exists(VO + f"L_{f}.mp3") else VO + f"L_{f}.wav", D + "l.wav")
        sig = rd(D + "l.wav")
        if id_ == "M":
            sig = sig / (np.sqrt(np.mean(sig[np.abs(sig) > 0.02] ** 2)) + 1e-6) * 0.20
        if id_ == "V":  # the bigger one: far down, with a second voice an octave below
            ff(D + "l.wav", D + "v.wav", "asetrate=44100*0.70,aresample=44100,aecho=0.8:0.5:90|190:0.22|0.10,bass=g=5:f=110,highshelf=f=2500:g=4")
            ff(D + "l.wav", D + "v2.wav", "asetrate=44100*0.50,aresample=44100,atempo=1.40,lowpass=f=2400")
            a_, b_ = rd(D + "v.wav"), rd(D + "v2.wav")
            b_ = np.pad(b_, (0, max(0, len(a_) - len(b_))))[:len(a_)]
            sig = a_ + 0.18 * b_
            sig = sig / (np.sqrt(np.mean(sig[np.abs(sig) > 0.02] ** 2)) + 1e-6) * 0.26
    else:
        sig = z(0.0)
    parts += [sig, z(gap)]
    END[id_] = t + len(sig) / SR
    t += len(sig) / SR + int(gap * SR) / SR
HUSS = [T["HUSS"] + s for s in hzs]
B1 = [T["H1"] + s for s in sns]
parts.append(z(TAIL))
voice = np.concatenate(parts)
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
mmouth = np.zeros(int(TOTAL * FPS) + 2)  # Mom's
a0, a1 = int(T["M"] * SR), int(END["M"] * SR)
e = np.sqrt(np.convolve(voice[a0:a1] ** 2, np.ones(1764) / 1764, "same"))
e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** 0.8
for i in range(int(T["M"] * FPS), int(END["M"] * FPS) + 1):
    q = int(i / FPS * SR) - a0
    if 0 <= q < len(e):
        mmouth[i] = e[q]
mmouth = np.convolve(mmouth, [0.25, 0.5, 0.25], "same")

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
BASS = [73.42, 73.42, 98.0, 55.0]  # D D G A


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

# "Good King Wenceslas" (tune "Tempus adest floridum", Piae Cantiones 1582; words J. M. Neale 1853: public domain) as a music box, in sixteenths
G4, A4, B4, C5, D5, D4, E4, Fs4 = 392.0, 440.0, 493.88, 523.25, 587.33, 293.66, 329.63, 369.99
_P1 = [(0, G4), (4, G4), (8, G4), (12, A4), (16, G4), (20, G4), (24, D4), (32, E4), (36, D4), (40, E4), (44, Fs4), (48, G4), (56, G4)]
_P3 = [(0, D5), (4, C5), (8, B4), (12, A4), (16, B4), (20, A4), (24, G4), (32, E4), (36, D4), (40, E4), (44, Fs4), (48, G4), (56, G4)]
_P4 = [(0, D4), (4, D4), (8, E4), (12, Fs4), (16, G4), (20, G4), (24, A4), (32, D5), (36, C5), (40, B4), (44, A4), (48, G4), (52, C5), (56, G4)]
WEN = _P1 + [(p + 64, f) for p, f in _P1] + [(p + 128, f) for p, f in _P3] + [(p + 192, f) for p, f in _P4]
WEN_LEN = 256


def tune(t0, t1, g=0.3, step_=None, det=1.0, dec=4.0, oct2=True, start=0):
    st, k = step_ or s16, 0
    while True:
        for p, f in WEN:
            if k == 0 and p < start:
                continue
            t_ = t0 + (k * WEN_LEN + p - start) * st
            if t_ >= t1:
                return
            add(mus, mbox(f * 2 * det, dec), t_, g)
            if oct2:
                add(mus, mbox(f * det, dec), t_, g * 0.45)
        k += 1


def click(g=1.0, seed=0, f=2600):
    """one small dry camera click"""
    q = ex(0.03)
    return ((bp(nz(0.03, 700 + seed), 1500, 9000) * np.exp(-q * 260) + 0.4 * np.sin(2 * np.pi * f * q) * np.exp(-q * 300)) * g).astype(np.float32)


def shutter(g=1.0, seed=0):
    """clack - clack: the mirror goes up, the shutter comes down"""
    out = np.zeros(int(0.30 * SR), np.float32)
    for at_, k in ((0.0, 1.0), (0.075, 0.8), (0.088, 0.5)):
        c_ = click(1.6 * k, seed + int(at_ * 1000), 1700)
        i = int(at_ * SR)
        out[i:i + len(c_)] += c_
        kn = knock(0.35 * k, 310, seed)[:int(0.12 * SR)]
        out[i:i + len(kn)] += kn
    return out * g


def flashpop(g=1.0, seed=0):
    q = ex(0.5)
    return ((bp(nz(0.5, 720 + seed), 700, 12000) * np.exp(-q * 13) * 0.55 + np.sin(2 * np.pi * (70 - 30 * q) * q) * np.exp(-q * 11) * 0.9) * g).astype(np.float32)


def whine(sec=1.0, g=0.10, f0=2200, f1=8200):
    """the flash charges up"""
    q = ex(sec)
    ph = np.cumsum(f0 + (f1 - f0) * (q / sec) ** 0.6) / SR
    return ((np.sin(2 * np.pi * ph) + 0.4 * np.sin(4.02 * np.pi * ph)) * np.minimum(1, q / 0.1) * (0.35 + 0.65 * q / sec) * np.minimum(1, (sec - q) / 0.01) * g).astype(np.float32)


def motor(sec=0.6, g=0.25, seed=0):
    """the print comes out"""
    q = ex(sec)
    gate = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 38 * q))
    return ((np.sin(2 * np.pi * 118 * q) + 0.5 * np.sin(2 * np.pi * 354 * q) + 0.7 * bp(nz(sec, 740 + seed)[:len(q)], 600, 4200)) * gate * np.minimum(1, q / 0.03) * np.minimum(1, (sec - q) / 0.05) * g).astype(np.float32)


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


# ---------------- new sounds for #14 ----------------
def scrape(sec, g=0.5, seed=0):
    """a tree dragged over snow: needles and grit"""
    q = ex(sec)
    r = np.random.default_rng(800 + seed)
    gate = np.repeat(r.uniform(0.3, 1.0, len(q) // 400 + 1), 400)[:len(q)]
    step = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 1.6 * q))
    return (bp(nz(sec, 800 + seed)[:len(q)], 500, 5000) * gate * step * np.minimum(1, q / 0.05) * np.minimum(1, (q[-1] - q) / 0.08) * g).astype(np.float32)


def rustle(sec=0.5, g=0.5, seed=0):
    """branches shiver"""
    return crinkle(sec, g, 900 + seed, 260) * 0.8 + bp(nz(sec, 910 + seed), 300, 2500)[:int(sec * SR)] * 0.10 * g * np.sin(np.pi * ex(sec) / sec).astype(np.float32)


def creak(sec=0.45, g=0.5, f0=95, f1=70, seed=0):
    """old wood bending"""
    q = ex(sec)
    ph = np.cumsum(f0 + (f1 - f0) * q / sec + 6 * np.sin(2 * np.pi * 23 * q)) / SR
    saw = 2 * (ph % 1) - 1
    return (bp(saw.astype(np.float32), 120, 2400) * np.sin(np.pi * q / sec) * g * 0.6).astype(np.float32)


def engine(sec, g=0.5):
    """a truck goes by and does not stop (doppler)"""
    q = ex(sec)
    pos = (q / sec - 0.5) * 2
    dop = 1.0 - 0.10 * np.tanh(pos * 2.5)
    ph = np.cumsum(46 * dop) / SR
    body = np.sin(2 * np.pi * ph) + 0.5 * np.sin(4 * np.pi * ph) + 0.3 * np.sign(np.sin(2 * np.pi * ph * 0.5))
    rum = bp(nz(sec, 870), 60, 900)[:len(q)] * 0.5
    amp = 1 / (0.25 + pos ** 2)
    return ((body * 0.4 + rum) * amp / 4 * g).astype(np.float32)


def scratch(sec=0.5, g=0.4, seed=0):
    """twig nails on glass"""
    q = ex(sec)
    f = 2600 + 900 * np.sin(2 * np.pi * 3 * q + seed)
    ph = np.cumsum(f) / SR
    return ((np.sin(2 * np.pi * ph) * 0.3 + bp(nz(sec, 880 + seed)[:len(q)], 3000, 9000) * 0.5) * np.sin(np.pi * q / sec) ** 0.5 * g).astype(np.float32)


# ---------------- the story in sound ----------------
w = word
STAR0 = 0.42                    # its star tilts in frame 1
CURBW = w("rule", 11) - 0.02    # "curb": punch in
STAMP = w("mom", 5) - 0.03      # "day": DEC 26
DRAG0 = T["drag"] - 0.06
HN = [T["houses"] + 0.10 + j * (END["houses"] - T["houses"] - 0.15) / 12 for j in range(12)]
TH0 = T["thirteen"] - 0.06
TN = [TH0 + 0.20 + 0.075 * j for j in range(12)]
T13 = w("thirteen", 4) - 0.02   # "thirteen"
ONE = w("one", 4) - 0.02        # "one."
TRK = END["one"] + 0.02         # the truck goes by
STARW = w("tinsel", 6) - 0.03   # "our star"
LITE = w("night", 3) - 0.05     # "lights": the bulbs come on
NOCORD = w("cord", 4) - 0.02
WIN0 = T["window"] - 0.06
LOOK = w("window", 5) - 0.04    # "looking": the kid
DOOR = END["ask"] + 0.04        # the door bursts
OPEN = w("wearing", 2) - 0.04   # "wearing": the coat opens
HN2 = [T["houses2"] + 0.06 + j * (w("houses2", 5) - T["houses2"] - 0.10) / 12 for j in range(12)]
ONE2 = w("houses2", 8) - 0.04   # "one tree"
CORN = T["corner"] - 0.06
TINS = T["M"] - 0.30            # it drapes the tinsel
BOW = w("down", 3) - 0.04       # "this one": it bends its star down to us
EC = T["END"] + 0.15            # end card

beat(0.0, T["mom"] - 0.02, 1.0, box=False)
tune(0.02, T["mom"] - 0.08, 0.30)
add(mus, wind(T["houses"], 0.5, 1), 0.0)
add(mus, rustle(0.45, 0.8, 1), STAR0 - 0.05)
add(mus, creak(0.4, 0.55, 110, 80, 1), STAR0)
add(mus, whoosh(0.18, 0.4, 3), CURBW - 0.08)
hit(CURBW, 0.6)
# Mom: DEC 26
beat(T["mom"] - 0.02, T["houses"] - 0.05, 0.85, sparse=True, box=False)
tune(T["mom"], T["houses"] - 0.1, 0.22, start=64)
add(mus, ripsnd(0.25, 0.7, 2), STAMP - 0.25)
add(mus, knock(1.1, 120, 3), STAMP)
hit(STAMP, 0.7)
# I dragged it out
add(mus, scrape(END["drag"] - DRAG0 + 0.2, 0.55, 1), DRAG0)
for j in range(3):
    add(mus, crunch(0.7, 10 + j), DRAG0 + 0.12 + 0.36 * j)
# twelve houses
for j, t_ in enumerate(HN):
    pop(t_, 440 * 2 ** (j / 12), 0.45)
# thirteen trees: night
recstop(TH0 + 0.02, 0.5)
drone(TH0, ONE - 0.10, 49, 0.12)
add(mus, wind(ONE - TH0, 0.7, 3), TH0)
for j, t_ in enumerate(TN):
    pop(t_, 330 * 2 ** (j / 12), 0.38)
hit(T13, 1.1)
add(mus, mbox(277.18, 2.2), T13 + 0.02, 0.65)
add(mus, rustle(0.4, 0.7, 4), T13 + 0.15)
# this morning: one
beat(T["one"] - 0.04, T["night"] - 0.08, 0.95, box=False)
tune(T["one"], T["night"] - 0.10, 0.28, start=128)
ding(ONE, 0.7)
hit(ONE, 0.5)
add(mus, engine(1.4, 0.8), TRK - 0.45)
add(mus, whoosh(0.5, 0.5, 9), TRK)
add(mus, creak(0.35, 0.45, 120, 90, 2), TRK + 0.55)
for j in range(4):  # sparkle on the tinsel
    add(mus, jingle, T["tinsel"] + 0.2 + 0.32 * j, 0.6)
hit(STARW, 0.7)
add(mus, mbox(1174.66, 3.0), STARW, 0.5)
# that night: its lights came on (no cord)
recstop(T["night"] - 0.02, 0.5)
drone(T["night"], WIN0, 46, 0.14)
NB = 12
for j in range(NB):
    t_ = LITE + j * (T["H1"] - LITE + 0.15) / NB
    add(mus, zap(0.35, j), t_)
    add(mus, mbox(880 * 2 ** ((j % 5) / 12), 5.0), t_, 0.10)
for j, t_ in enumerate(B1):
    add(mus, k808, t_, 0.55)
    add(mus, rustle(0.30, 0.9, 20 + j), t_)
hit(NOCORD, 0.9)
add(mus, knock(1.0, 140, 30), NOCORD + 0.02)
# at our window
tune(WIN0, T["ask"] - 0.05, 0.12, s16 * 2.2, 0.972, 2.6, False)
ticks(WIN0, T["ask"] - 0.05, 0.10)
add(mus, scratch(0.7, 0.30, 1), WIN0 + 0.30)
add(mus, scratch(0.6, 0.30, 2), WIN0 + 1.40)
hit(LOOK, 0.5)
add(mus, swell(0.6, 0.25), T["ask"] - 0.55)
# it didn't ask: the door
add(mus, slam(1.4, 1), DOOR)
add(mus, rattle(0.9, 2), DOOR + 0.05)
hit(DOOR, 1.2)
add(mus, rustle(0.6, 1.0, 40), DOOR + 0.05)
for t_ in HUSS:
    add(mus, k808, t_, 0.30)
    add(mus, rustle(0.18, 0.7, int(t_ * 10)), t_)
    add(mus, zap(0.25, int(t_ * 7)), t_)
# it was wearing them
drone(T["eating"] - 0.05, T["houses2"] - 0.05, 43.65, 0.17)
add(mus, creak(0.9, 0.7, 80, 55, 5), OPEN - 0.05)
add(mus, whoosh(0.6, 0.6, 11), OPEN - 0.10)
hit(OPEN, 1.3)
add(mus, mbox(233.08, 1.8), OPEN + 0.02, 0.6)
# twelve houses, one tree
beat(T["houses2"] - 0.02, T["M"] - 0.05, 0.9, box=False)
tune(T["houses2"], T["M"] - 0.10, 0.26, s16 * 1.15, start=0)
for j, t_ in enumerate(HN2):
    pop(t_, 440 * 2 ** (j / 12), 0.40)
hit(ONE2, 0.9)
pop(ONE2, 370, 0.6)
add(mus, mbox(370, 2.0), ONE2, 0.6)
# It's perfect!
for j in range(5):
    add(mus, jingle, TINS + 0.06 * j, 0.5)
add(mus, crinkle(0.4, 0.5, 60, 300), TINS)
# Mom's not taking this one down
tune(T["down"] - 0.1, TOTAL - 0.1, 0.12, s16 * 2.4, 0.965, 2.4, False)
add(mus, creak(0.7, 0.6, 90, 60, 7), BOW)
add(mus, rustle(0.5, 0.8, 50), BOW)
recstop(T["END"] + 0.02, 0.6)
hit(EC, 1.0)
add(mus, mbox(277.18, 2.4), EC + 0.02, 0.5)
drone(EC, TOTAL - 0.1, 46, 0.10)
add(mus, wind(TOTAL - EC, 0.4, 7), EC)

vbuf = np.zeros(n, np.float32)
add(vbuf, voice, 0.0)
env = np.convolve(np.abs(vbuf), np.ones(int(0.05 * SR)) / int(0.05 * SR), "same")
env = np.convolve(env, np.ones(int(0.15 * SR)) / int(0.15 * SR), "same")
duckv = np.ones(n, np.float32)
# (no deep voice to duck in #14)
mix = mus * 0.50 * (1.0 - 0.62 * np.clip(env / 0.040, 0, 1)) * duckv
add(mix, voice, 0.0)
for t_ in HUSS:
    add(mix, k808, t_, 0.25)
mix[-int(0.12 * SR):] *= np.linspace(1, 0, int(0.12 * SR))
mix /= np.max(np.abs(mix)) * 1.08
with wave.open(D + "mix_raw.wav", "wb") as w_:
    w_.setnchannels(1), w_.setsampwidth(2), w_.setframerate(SR)
    w_.writeframes((np.clip(mix, -1, 1) * 32000).astype(np.int16).tobytes())
ff(D + "mix_raw.wav", D + "mix.wav", f"volume={os.environ.get('GAIN', '9.0')}dB,alimiter=limit=0.80:attack=2:release=60:level=disabled")

if __name__ == "__main__":
    mode = sys.argv[2] if len(sys.argv) > 2 else "audio"
    print({k: round(v, 2) for k, v in T.items()}, "TOTAL", round(TOTAL, 2), "HUSS", [round(x, 2) for x in HUSS])
    if mode != "audio":
        import show
        G = globals()
        show.run(sys.argv, {k: G[k] for k in ("T", "END", "HUSS", "B1", "W2", "TOTAL", "D", "mouth", "HERE", "word", "SR", "STAR0", "CURBW", "STAMP", "DRAG0", "HN", "TH0", "TN", "T13",
                                              "ONE", "TRK", "STARW", "LITE", "NOCORD", "WIN0", "LOOK", "DOOR", "OPEN", "HN2", "ONE2", "CORN", "TINS", "BOW", "EC")} | {"mmouth": mmouth})
