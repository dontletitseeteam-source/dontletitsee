"""IN THIS TOWN #11 - 'Still Hungry' (package P9 IRL STREAM #3). 1080x1920, 30 fps, ~45 s. 0 credits.

A Christmas Eve cookie cam: Pip TALKS (her jaw moves with the voice, she blinks), the chat and the donation robot see the thing first, and the thing (THE SWEEP,
sweep.py) comes down the chimney on long legs, will not eat the cookies, and comes to the phone while the viewer count falls (show.py).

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
NIGHT_LEN = float(os.environ.get("NIGHT_LEN", "6.3"))
ORDER = [("rule", "C1_0", 0.14), ("nobody", "C1_1", 0.30), ("plate", "C2_0", 0.06), ("else", "C2_1", 0.42), ("d1", "D1", 0.62),
         ("stock", "C3_0", 0.06), ("relax", "C3_1", 0.26), ("so", "C4_0", 0.10), ("you", "C4_1", 0.30), ("night", "C5_0", 0.08), ("dont", "C5_1", 0.55),
         ("NIGHT", None, NIGHT_LEN), ("d2", "D2", 0.20), ("TURN", None, 0.95), ("d3", "D3", 0.12), ("HUSS", None, 0.10), ("DAWN", None, 1.05),
         ("morn", "C6_0", 0.06), ("come", "C6_1", 0.30), ("full", "C7_0", 0.40), ("wait", "C8_0", 0.14), ("one", "C8_1", 0.50), ("d4", "D4", 0.0)]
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
ff(os.path.join(EP1, "huss_adam_raw.mp3"), D + "snore.wav", "asetrate=44100*0.62,aresample=44100,atempo=1.5,aecho=0.8:0.5:60:0.25,lowpass=f=3000")
HZ, hzs = chop(rd(D + "huss.wav"), [0, 1, 2, 0, 1, 2], 0.08)
SN, sns = chop(rd(D + "snore.wav"), [0, 1, 2], 0.16)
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
        sig = sig * {"wait": 0.9, "one": 0.85}.get(id_, 1.0) * (1.05 if id_[0] == "d" and id_[1:].isdigit() else 1.0)
    else:
        sig = z(0.0)
    parts += [sig, z(gap)]
    END[id_] = t + len(sig) / SR
    t += len(sig) / SR + int(gap * SR) / SR
HUSS = [T["HUSS"] + s for s in hzs]
SNT = T["NIGHT"] + NIGHT_LEN - 1.75  # it sniffs the plate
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



# "Jingle Bells" (J. Pierpont, 1857: public domain) chorus as the stream's music box, 8ths of the beat; "Silent Night" (Gruber, 1818: public domain) at night
JB = [(0, 659.25), (2, 659.25), (4, 659.25), (8, 659.25), (10, 659.25), (12, 659.25), (16, 659.25), (18, 783.99), (20, 523.25), (23, 587.33), (24, 659.25)]
JB_LEN = 32
SN_ = [(0, 392.0, 3), (3, 440.0, 1), (4, 392.0, 2), (6, 329.63, 6), (12, 392.0, 3), (15, 440.0, 1), (16, 392.0, 2), (18, 329.63, 6),
       (24, 587.33, 4), (28, 587.33, 2), (30, 493.88, 6), (36, 523.25, 4), (40, 523.25, 2), (42, 392.0, 6)]


def jingle_tune(t0, t1, g=0.3):
    k = 0
    while True:
        for p, f in JB:
            t_ = t0 + (k * JB_LEN + p) * s16 * 2 / 2
            if t_ >= t1:
                return
            add(mus, mbox(f, 4.5), t_, g)
            add(mus, mbox(f * 2, 6.5), t_, g * 0.22)
        k += 1


def silent(t0, t1, g=0.25, step_=0.16, det=1.0, slow=0.0):
    """the music box winds down: each note a little later and flatter"""
    for p, f, d in SN_:
        t_ = t0 + p * step_ * (1 + slow * p / 40)
        if t_ >= t1:
            return
        add(mus, mbox(f * det * (1 - slow * 0.03 * p / 40), 2.4), t_, g)


def crackle(dur, g=1.0, seed=0):
    """a fire: soft roar + random pops"""
    r = np.random.default_rng(400 + seed)
    out = bp(nz(dur, 400 + seed), 80, 900) * 0.05
    for _ in range(int(dur * 14)):
        p = int(r.uniform(0, len(out) - 900))
        q = ex(0.02)
        out[p:p + len(q)] += (bp(nz(0.02, int(r.integers(0, 9999))), 1500, 9000) * np.exp(-q * 300) * r.uniform(0.1, 0.5)).astype(np.float32)
    return (out * g).astype(np.float32)


def sand(dur, g=1.0, seed=0):
    """soot trickling down the flue"""
    q = ex(dur)
    r = np.random.default_rng(500 + seed)
    gate = np.repeat(r.random(len(q) // 120 + 1) > 0.35, 120)[:len(q)]
    return (bp(nz(dur, 500 + seed)[:len(q)], 2500, 10000) * gate * np.sin(np.pi * q / dur) * 0.22 * g).astype(np.float32)


def click(g=0.8):
    q = ex(0.05)
    return ((bp(nz(0.05, 77), 1500, 8000) * np.exp(-q * 160) + 0.5 * np.sin(2 * np.pi * 900 * q) * np.exp(-q * 200)) * g).astype(np.float32)


def creak(g=0.8, seed=0, f0=90):
    """old joints unfolding: a slow pitch-wobbling rasp"""
    q = ex(0.7)
    ph = 2 * np.pi * np.cumsum(f0 + 25 * np.sin(q * 9 + seed)) / SR
    saw = (ph / np.pi) % 2 - 1
    return (bp(saw * np.sin(np.pi * q / 0.7) ** 2, 200, 3000) * 0.3 * g).astype(np.float32)


def crack(g=0.8, seed=0):
    out = np.zeros(int(0.35 * SR), np.float32)
    r = np.random.default_rng(600 + seed)
    for i in range(5):
        p = int(r.uniform(0, 0.3) * SR)
        q = ex(0.015)
        out[p:p + len(q)] += (bp(nz(0.015, 600 + seed * 7 + i), 1000, 7000) * np.exp(-q * 400)).astype(np.float32)
    return out * g


N0 = T["NIGHT"]
EV = dict(off=N0 + 0.05, soot=N0 + 0.40, fire=N0 + 0.85, legs=N0 + 1.45, floor=N0 + 2.85, stand=N0 + 3.30, bend=N0 + 4.30, turn=T["TURN"] + 0.12)
# 1) intro: bright beat + Jingle Bells music box, the fire crackles
beat(0.0, T["d1"] - 0.30, 1.0, box=False)
jingle_tune(0.02, T["d1"] - 0.30, 0.30)
add(mus, crackle(EV["fire"] + 0.8, 0.9, 1), 0.0)
for j, t_ in enumerate((0.55, T["nobody"] + 0.35, T["plate"] + 0.2)):  # boots knock on the bricks
    add(mus, knock(0.6, 120, j), t_)
add(mus, whoosh(0.25, 0.35, 6), T["plate"] - 0.16)
hit(T["else"] + 0.05, 0.7)
# 2) the robot; the camera swings to the fireplace; the legs yank up
recstop(T["d1"] - 0.28, 0.6)
alert(T["d1"] - 0.34)
add(mus, whoosh(0.35, 0.5, 9), T["d1"] + 0.25)
tdr = ex(T["stock"] - T["d1"])
add(mus, ((0.10 * np.sin(2 * np.pi * 49 * tdr) + 0.06 * np.sin(2 * np.pi * 51.9 * tdr)) * np.minimum(1, tdr / 0.3)).astype(np.float32), T["d1"])
YANK = END["d1"] + 0.18
add(mus, whoosh(0.30, 0.8, 11), YANK - 0.08)
add(mus, sand(0.8, 1.0, 1), YANK)
add(mus, knock(0.9, 140, 7), YANK + 0.10)
# 3) "Those are stockings. Relax." the beat comes back, light and smug
beat(T["stock"] - 0.04, T["night"] + 0.6, 0.8, sparse=True, box=False)
jingle_tune(T["stock"] - 0.04, T["night"] + 0.4, 0.22)
hit(T["you"] - 0.02, 0.6)
ding(END["dont"] - 0.1, 0.4)
# 4) midnight: the lights click off, Silent Night on the music box winding down, soot, the fire dies, the legs come down
add(mus, click(1.0), EV["off"])
silent(EV["off"] + 0.25, T["d2"] + 0.3, 0.22, 0.17, 1.0, 0.25)
add(mus, crackle(EV["fire"] + 0.9 - EV["off"], 0.5, 2) * np.linspace(1, 0, int((EV["fire"] + 0.9 - EV["off"]) * SR)).astype(np.float32), EV["off"])
add(mus, sand(1.4, 1.2, 2), EV["soot"])
add(mus, whoosh(0.9, 0.5, 12) , EV["fire"])
tdn = ex(T["HUSS"] - EV["legs"])
add(mus, ((0.12 * np.sin(2 * np.pi * 41 * tdn) + 0.07 * np.sin(2 * np.pi * 61.7 * tdn)) * np.minimum(1, tdn / 1.0)).astype(np.float32), EV["legs"])
for j in range(3):
    add(mus, creak(0.6, j, 80 + 12 * j), EV["legs"] + 0.42 * j)
for j in range(2):
    add(mus, stomp(1.2, 30 + j), EV["floor"] + 0.22 * j)
add(mus, crack(1.0, 1), EV["stand"])
add(mus, creak(0.9, 5, 60), EV["stand"] + 0.1)
add(mus, crack(0.8, 2), EV["stand"] + 0.45)
add(mus, swell(0.5, 0.35), EV["stand"] - 0.5)
hit(EV["stand"] + 0.02, 0.8)
add(mus, creak(0.7, 7, 70), EV["bend"])
# 5) it won't eat; it turns to the phone; the count falls
alert(T["d2"] - 0.34, 0.6)
add(mus, crack(0.9, 3), EV["turn"])
hit(EV["turn"] + 0.05, 0.9)
LEFT = [EV["turn"] + 0.2 + 0.075 * j for j in range(int((T["HUSS"] - EV["turn"] - 0.3) / 0.075))]
for j, t_ in enumerate(LEFT):
    blip(t_, 0.07, 700 - 8 * (j % 20))
alert(T["d3"] - 0.34, 0.6)
# 6) it comes to the phone
hit(T["HUSS"] - 0.04, 1.2)
RUN = []
for j, t_ in enumerate(HUSS):
    add(mus, stomp(1.3, 50 + j), t_ - 0.02)
    add(mus, k808, t_, 0.35)
    RUN.append(t_)
add(mus, glitch(0.30, 1.0, 1), T["DAWN"] - 0.10)
# 7) morning: birds, Jingle Bells on the box, no beat; one viewer
jingle_tune(T["DAWN"] + 0.55, TOTAL - 0.3, 0.26)
r_ = np.random.default_rng(5)
for j in range(7):
    q = ex(0.11)
    f0 = r_.uniform(2600, 3800)
    add(mus, (np.sin(2 * np.pi * (f0 * q + 2500 * q * q)) * np.sin(np.pi * q / 0.11) ** 2).astype(np.float32), T["DAWN"] + 0.6 + 0.23 * j + r_.uniform(0, 0.1), 0.10)
tdm = ex(TOTAL - T["wait"])
add(mus, ((0.10 * np.sin(2 * np.pi * 46 * tdm) + 0.05 * np.sin(2 * np.pi * 69.3 * tdm)) * np.minimum(1, tdm / 0.6)).astype(np.float32), T["wait"])
recstop(T["wait"] - 0.05, 0.4)
alert(T["d4"] - 0.34, 0.8)
DROP = END["d4"] + 0.30
hit(DROP, 1.0)
add(mus, sand(0.7, 1.2, 4), DROP - 0.1)
add(mus, knock(1.2, 110, 9), DROP + 0.04)
OFFS, SPAM, STEP0 = [], [], []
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
        import show
        show.run(sys.argv, dict(T=T, END=END, HUSS=HUSS, SNORE=SNORE, EV=EV, YANK=YANK, LEFT=LEFT, DROP=DROP, DAWN=DAWN, W2=W2, TOTAL=TOTAL, D=D, mouth=mouth, HERE=HERE))
