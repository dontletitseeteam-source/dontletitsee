"""IN THIS TOWN #24 - 'The Eleventh String'. 1080x1920, 30 fps, ~43 s. 0 credits.

New in #24 (01-02 review): a new place AND a new first-frame layout (an outdoor snowy front yard in golden afternoon sun; the kid and Dad stand in the
yard as small full-body people, no talking portrait front-left), THE ELEVENTH STRING: a far-too-tall somebody wound head to foot in old Christmas
light strings (paint_lights.py paints it string by string in #18's balloon layout; lights.py adds its live face of bulbs), a glow twin so it can shine
in the dark, twinkle and go out in a wave; live light strings laid along any curve (coils on the snow, the string that goes up into the dark, the
string that wraps the kid). Seasonal: 01-05 = Twelfth Night, the day the lights come down. Voices: the kid (Chatterbox), Dad (Kokoro am_michael).
The score is our trap beat with "Deck the Halls" (the Welsh "Nos Galan" melody, 16th century: public domain) on our music box.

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
ORDER = [("rule", "C1_0", 0.22), ("stakes", "C1_1", 0.30), ("count", "C2_0", 0.16), ("eleven", "C2_1", 0.30), ("plug", "C3_0", 0.18),
         ("on", "C3_1", 0.34), ("dark", "C4_0", 0.14), ("five", "C4_1", 0.22), ("H1", None, 0.12), ("pull", "C5_0", 0.12), ("back", "C5_1", 0.14),
         ("H2", None, 0.16), ("up", "C6_0", 0.22), ("said", "C6_1", 0.26), ("relax", "C7_0", 0.28), ("HUSS", None, 0.22), ("wasnt", "C7_1", 0.16),
         ("what", "C8_0", 0.24), ("want", "C8_1", 0.30), ("now", "C9_0", 0.18), ("me", "C9_1", 0.45), ("D", "D1_0", 0.25), ("END", None, 0.0)]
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
ff(os.path.join(EP1, "huss_adam_raw.mp3"), D + "pant.wav", "asetrate=44100*1.22,aresample=44100,atempo=1.9,highpass=f=200,volume=0.8")
HZ, hzs = chop(rd(D + "huss.wav"), [0, 1, 2, 0, 1, 2], 0.08)
PA, pas = chop(rd(D + "pant.wav"), [0, 1, 2], 0.20)
SN, sns = chop(rd(D + "snore.wav"), [0, 1, 2], 0.14)
z = lambda sec: np.zeros(int(sec * SR), np.float32)
LINES = json.load(open(VO + "lines.json"))
T, END, parts, t = {}, {}, [z(0.06)], 0.06
for id_, f, gap in ORDER:
    T[id_] = t
    if id_ == "HUSS":
        sig = HZ
    elif id_ == "H1":
        sig = PA * 0.85
    elif id_ == "H2":
        sig = SN * 0.95
    elif f:
        ff(VO + f"L_{f}.mp3" if os.path.exists(VO + f"L_{f}.mp3") else VO + f"L_{f}.wav", D + "l.wav")
        sig = rd(D + "l.wav")
        if id_ in ("D",):
            sig = sig / (np.sqrt(np.mean(sig[np.abs(sig) > 0.02] ** 2)) + 1e-6) * 0.20
    else:
        sig = z(0.0)
    parts += [sig, z(gap)]
    END[id_] = t + len(sig) / SR
    t += len(sig) / SR + int(gap * SR) / SR
HUSS = [T["HUSS"] + s for s in hzs]
B1 = [T["H1"] + s for s in pas]
B2 = [T["H2"] + s for s in sns]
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
def mouth_of(ids):
    mm = np.zeros(int(TOTAL * FPS) + 2)
    for id_ in ids:
        a0, a1 = int(T[id_] * SR), int(END[id_] * SR)
        e = np.sqrt(np.convolve(voice[a0:a1] ** 2, np.ones(1764) / 1764, "same"))
        e = np.clip(e / (np.percentile(e, 92) + 1e-6), 0, 1) ** 0.8
        for i in range(int(T[id_] * FPS), int(END[id_] * FPS) + 1):
            q = int(i / FPS * SR) - a0
            if 0 <= q < len(e):
                mm[i] = e[q]
    return np.convolve(mm, [0.25, 0.5, 0.25], "same")


dmouth = mouth_of(("D",))         # Dad's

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

# "Twinkle, Twinkle" ("Ah! vous dirai-je, maman", French 1761: public domain) as a music box, in sixteenths (C major)
C4, D4, E4, F4, G4, A4 = 261.63, 293.66, 329.63, 349.23, 392.0, 440.0
WEN = [(0, C4), (4, C4), (8, G4), (12, G4), (16, A4), (20, A4), (24, G4), (32, F4), (36, F4), (40, E4), (44, E4), (48, D4), (52, D4), (56, C4),
       (64, G4), (68, G4), (72, F4), (76, F4), (80, E4), (84, E4), (88, D4), (96, G4), (100, G4), (104, F4), (108, F4), (112, E4), (116, E4), (120, D4)]
WEN_LEN = 128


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


# ---------------- new sounds for #15 ----------------
def thump(g=1.0, seed=0, f=95):
    """a hollow cardboard box hits the floor"""
    q = ex(0.4)
    return ((np.sin(2 * np.pi * (f - 25 * q) * q) * np.exp(-q * 16) + 0.5 * bp(nz(0.4, 960 + seed), 150, 1600) * np.exp(-q * 30)) * g).astype(np.float32)


def flapsnd(g=0.5, seed=0):
    """cardboard flaps: a dry papery flop"""
    q = ex(0.22)
    return ((bp(nz(0.22, 970 + seed), 250, 3500) * np.exp(-q * 22) * 0.8 + 0.5 * np.sin(2 * np.pi * 140 * q) * np.exp(-q * 35)) * g).astype(np.float32)


def tok(g=0.5, seed=0):
    """a paper-tube foot on concrete"""
    return knock(g, 420 + 30 * (seed % 3), 980 + seed)


def scrape(sec, g=0.5, seed=0):
    """a box pushed over the floor"""
    q = ex(sec)
    r = np.random.default_rng(800 + seed)
    gate = np.repeat(r.uniform(0.3, 1.0, len(q) // 400 + 1), 400)[:len(q)]
    return (bp(nz(sec, 800 + seed)[:len(q)], 200, 2500) * gate * np.minimum(1, q / 0.05) * np.minimum(1, (q[-1] - q) / 0.08) * g).astype(np.float32)


def creak(sec=0.45, g=0.5, f0=95, f1=70, seed=0):
    """cardboard bending"""
    q = ex(sec)
    ph = np.cumsum(f0 + (f1 - f0) * q / sec + 6 * np.sin(2 * np.pi * 23 * q)) / SR
    saw = 2 * (ph % 1) - 1
    return (bp(saw.astype(np.float32), 120, 2400) * np.sin(np.pi * q / sec) * g * 0.6).astype(np.float32)


def scratch(sec=0.5, g=0.4, seed=0):
    """a marker squeaks on cardboard"""
    q = ex(sec)
    f = 1900 + 700 * np.sin(2 * np.pi * 5 * q + seed)
    ph = np.cumsum(f) / SR
    return ((np.sin(2 * np.pi * ph) * 0.25 + bp(nz(sec, 880 + seed)[:len(q)], 2500, 8000) * 0.5) * np.abs(np.sin(2 * np.pi * 3 * q)) * g).astype(np.float32)


def marker(sec=0.25, g=0.5, seed=0):
    """a felt marker squeaking a stroke on paper"""
    q = ex(sec)
    f = 2300 + 500 * np.sin(2 * np.pi * 7 * q + seed)
    ph = np.cumsum(f) / SR
    return ((np.sin(2 * np.pi * ph) * 0.20 + bp(nz(sec, 1710 + seed)[:len(q)], 2000, 9000) * 0.5) * np.sin(np.pi * q / q[-1]) * g).astype(np.float32)



# ---------------- new sounds for #18 ----------------
def squeak(sec=0.35, g=0.4, f0=520, f1=760, seed=0):
    """rubber on rubber: a balloon twisted or rubbed"""
    q = ex(sec)
    r = np.random.default_rng(1800 + seed)
    f = f0 + (f1 - f0) * (q / sec) + 60 * np.sin(2 * np.pi * 31 * q + seed)
    ph = np.cumsum(f) / SR
    gate = np.repeat(r.uniform(0.3, 1.0, len(q) // 300 + 1), 300)[:len(q)]
    tone = np.sin(2 * np.pi * ph) + 0.5 * np.sin(4 * np.pi * ph) + 0.25 * np.sin(6 * np.pi * ph)
    return (tone * gate * np.sin(np.pi * q / sec) ** 0.7 * g * 0.35).astype(np.float32)


def blowsnd(sec=0.5, g=0.5, seed=0):
    """breath blown into a balloon: a soft filtered rush"""
    q = ex(sec)
    return (bp(nz(sec, 1810 + seed)[:len(q)], 300, 3000) * np.sin(np.pi * q / sec) ** 1.5 * g * 0.5).astype(np.float32)


def inhale(sec=1.4, g=0.8, seed=0):
    """a long breath pulled in, rising"""
    q = ex(sec)
    x = nz(sec, 1820 + seed)[:len(q)]
    out = np.zeros(len(q), np.float32)
    for k, (lo, hi) in enumerate(((200, 900), (600, 2200), (1500, 5000))):
        out += bp(x, lo, hi) * ((q / sec) ** (1.5 + k)).astype(np.float32)
    return (out * np.minimum(1, (sec - q) / 0.04) * g * 0.6).astype(np.float32)


def popsnd(g=1.0, seed=0):
    """a balloon pops: a sharp crack and a low thump"""
    q = ex(0.5)
    crack = bp(nz(0.5, 1830 + seed), 800, 12000) * np.exp(-q * 40)
    thump = np.sin(2 * np.pi * (90 - 40 * q) * q) * np.exp(-q * 18)
    return ((1.3 * crack + 0.9 * thump) * g).astype(np.float32)


def snap(g=0.8, seed=0):
    """plastic cracks"""
    q = ex(0.25)
    return ((bp(nz(0.25, 1840 + seed), 1500, 9000) * np.exp(-q * 35) + 0.5 * np.sin(2 * np.pi * 900 * q) * np.exp(-q * 60)) * g).astype(np.float32)


def bobble(g=0.3, seed=0):
    """a balloon bumps the ceiling: a soft rubbery boink"""
    q = ex(0.3)
    return (np.sin(2 * np.pi * (300 + 120 * np.exp(-q * 30)) * q) * np.exp(-q * 14) * g).astype(np.float32)


def creakr(sec=0.5, g=0.4, seed=0):
    """stretched rubber creaks as it moves"""
    a, b = squeak(sec, g, 180, 140, seed), squeak(sec * 0.8, g * 0.5, 260, 300, seed + 7)
    a[:len(b)] += b
    return a


# ---------------- new sounds for #19 ----------------
def tock(g=0.5, hi=True, seed=0):
    """a clock's escapement: a dry wooden tick (hi) or tock"""
    q = ex(0.06)
    f = 2600 if hi else 1700
    return ((np.sin(2 * np.pi * f * q) * np.exp(-q * 140) + 0.6 * bp(nz(0.06, 1900 + seed), 1500, 8000) * np.exp(-q * 200)
             + 0.4 * np.sin(2 * np.pi * 420 * q) * np.exp(-q * 90)) * g).astype(np.float32)


def tickback(t0, t1, g=0.35, step=0.5):
    """tock-tick, slightly wrong: a clock running backwards"""
    k, t = 0, t0
    while t < t1:
        add(mus, tock(g, k % 2 == 1, k), t)
        k, t = k + 1, t + step


def beep(g=0.5, f=880, sec=0.22):
    """the TV's countdown beep"""
    q = ex(sec)
    return ((np.sign(np.sin(2 * np.pi * f * q)) * 0.4 + np.sin(2 * np.pi * f * q)) * np.minimum(1, q / 0.005) * np.minimum(1, (sec - q) / 0.02) * g * 0.4).astype(np.float32)


def chime(at_, f=523.25, g=0.6, dec=1.6):
    """a deep clock chime (bell partials)"""
    q = ex(2.5)
    s_ = sum(a * np.sin(2 * np.pi * f * r * q) * np.exp(-q * dec * d) for r, a, d in ((0.5, 0.6, 0.6), (1.0, 1.0, 1.0), (1.19, 0.5, 1.4), (1.5, 0.35, 1.8), (2.0, 0.3, 2.2), (2.74, 0.2, 3.0)))
    add(mus, (s_ * 0.25 * g).astype(np.float32), at_)


def firework(g=0.5, seed=0):
    q = ex(0.9)
    crack = bp(nz(0.9, 1950 + seed), 900, 9000) * np.exp(-q * 7) * (np.random.default_rng(seed).random(len(q)) > 0.7)
    boom = np.sin(2 * np.pi * (70 - 25 * q) * q) * np.exp(-q * 6)
    return ((0.8 * boom + 0.6 * crack) * g).astype(np.float32)


# ---------------- new sounds for #20 ----------------
def toot(sec=0.45, g=0.5, f0=330.0, seed=0):
    """a paper party horn: a buzzy reed tone that swells and wobbles"""
    tq = np.arange(int(sec * SR)) / SR
    f = f0 * (1 + 0.04 * np.sin(2 * np.pi * 7 * tq)) * (1 + 0.06 * np.minimum(tq / 0.08, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    sig = np.sign(np.sin(ph)) * 0.6 + np.sin(2 * ph) * 0.3 + np.sin(3 * ph) * 0.2
    env = np.minimum(tq / 0.03, 1) * np.minimum((sec - tq) / 0.08, 1)
    return (bp(sig * env, 250, 3500) * g).astype(np.float32)


def tinselsnd(sec=0.4, g=0.4, seed=0):
    return crinkle(sec, g, seed, 900)


def tap(g=0.5, seed=0):
    return click(g, seed, 3400)


# ---------------- new sounds for #21 ----------------
def slapsnd(g=0.6, seed=0):
    """a sticky note slapped onto something: a soft low thud and a dry paper tick"""
    q = ex(0.2)
    return ((0.8 * np.sin(2 * np.pi * (150 - 70 * q) * q) * np.exp(-q * 38) + 0.6 * bp(nz(0.2, 2100 + seed), 800, 7000) * np.exp(-q * 50)) * g).astype(np.float32)


def flutter(sec=0.5, g=0.4, seed=0):
    """many sticky notes lifting at once"""
    return crinkle(sec, g, 2200 + seed, 700)


# ---------------- new sounds for #22 ----------------
def waxsnd(sec=0.3, g=0.5, seed=0):
    """a wax crayon dragged over paper: a dry, grainy scratch that judders"""
    q = ex(sec)
    r = np.random.default_rng(2200 + seed)
    gate = np.repeat(r.uniform(0.25, 1.0, len(q) // 220 + 1), 220)[:len(q)]
    jud = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 14 * q + seed))
    return (bp(nz(sec, 2200 + seed)[:len(q)], 1200, 6500) * gate * jud * np.sin(np.pi * q / q[-1]) ** 0.6 * g * 0.7).astype(np.float32)


def bellring(sec=1.4, g=0.5):
    """an electric school bell: a hammer on a metal gong, ~22 strikes a second"""
    q = ex(sec)
    tone = sum(a_ * np.sin(2 * np.pi * f_ * q) for f_, a_ in ((1040, 1.0), (2280, 0.5), (3410, 0.3), (580, 0.35)))
    ham = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 11 * q))
    return (tone * ham * np.minimum(1, q / 0.01) * np.minimum(1, (sec - q) / 0.08) * g * 0.22).astype(np.float32)


def msg(g=0.5):
    """a phone message: two quick soft notes"""
    q = ex(0.12)
    a_ = np.sin(2 * np.pi * 1568 * q) * np.exp(-q * 30)
    b_ = np.sin(2 * np.pi * 2093 * q) * np.exp(-q * 30)
    return (np.concatenate([a_, b_]) * g * 0.5).astype(np.float32)


def chair(g=0.5, seed=0):
    """a chair or desk leg dragged on a wooden floor"""
    return creak(0.35, g, 140, 95, seed) + scrape(0.35, g * 0.6, seed)


# ---------------- new sounds for #23 ----------------
def belt_hum(sec, g=0.12, f0=96.0, rise=0.0):
    """a treadmill motor and its belt: a low electric whine (rising with the speed) and a soft rubber hiss"""
    q = ex(sec)
    f = f0 * (1 + rise * q / max(sec, 1e-3))
    ph = np.cumsum(f) / SR
    whine = np.sin(2 * np.pi * ph) + 0.4 * np.sin(4 * np.pi * ph) + 0.2 * np.sin(2 * np.pi * 7.1 * ph)
    hiss = bp(nz(sec, 2300)[:len(q)], 300, 2500) * (0.7 + 0.3 * np.sin(2 * np.pi * 2.9 * q))
    return ((0.5 * whine + 0.6 * hiss) * np.minimum(1, q / 0.15) * np.minimum(1, (sec - q) / 0.15) * g).astype(np.float32)


def steps(t0, t1, g=0.35, rate=2.9, seed=0):
    """running shoes on a moving belt"""
    k, t = 0, t0
    while t < t1:
        add(mus, knock(g * (1.0 if k % 2 else 0.8), 85 + 10 * (k % 2), 2400 + seed + k), t)
        add(mus, bp(nz(0.06, 2500 + k)[:int(0.06 * SR)], 1500, 6000) * np.exp(-ex(0.06) * 60).astype(np.float32) * g * 0.4, t)
        k, t = k + 1, t + 1 / rate


def buzz(g=0.5, f=180, sec=0.28):
    """a console refusing: a flat low buzz"""
    q = ex(sec)
    return (np.sign(np.sin(2 * np.pi * f * q)) * 0.5 * np.minimum(1, q / 0.005) * np.minimum(1, (sec - q) / 0.02) * g * 0.35).astype(np.float32)


def twang(g=0.6, f=95, seed=0):
    """a stretched exercise band snapping back"""
    q = ex(0.5)
    ph = np.cumsum(f * (1 + 1.5 * np.exp(-q * 18))) / SR
    return ((np.sin(2 * np.pi * ph) * np.exp(-q * 7) + 0.6 * bp(nz(0.5, 2600 + seed), 600, 5000) * np.exp(-q * 40)) * g).astype(np.float32)


# "Frere Jacques" (French, 18th century: public domain) as a music box, in sixteenths (C major): a round that never ends
C4, D4, E4, F4, G4, A4, G3 = 261.63, 293.66, 329.63, 349.23, 392.0, 440.0, 196.0
FJ = [(0, C4), (4, D4), (8, E4), (12, C4), (16, C4), (20, D4), (24, E4), (28, C4), (32, E4), (36, F4), (40, G4), (48, E4), (52, F4), (56, G4),
      (64, G4), (66, A4), (68, G4), (70, F4), (72, E4), (76, C4), (80, G4), (82, A4), (84, G4), (86, F4), (88, E4), (92, C4),
      (96, C4), (100, G3), (104, C4), (112, C4), (116, G3), (120, C4)]
FJ_LEN = 128


def tune(t0, t1, g=0.3, step_=None, det=1.0, dec=4.0, oct2=True, start=0):
    st, k = step_ or s16, 0
    while True:
        for p_, f_ in FJ:
            if k == 0 and p_ < start:
                continue
            t_ = t0 + (k * FJ_LEN + p_ - start) * st
            if t_ >= t1:
                return
            add(mus, mbox(f_ * 2 * det, dec), t_, g)
            if oct2:
                add(mus, mbox(f_ * det, dec), t_, g * 0.45)
        k += 1


# ---------------- new sounds for #24 ----------------
def tink(g=0.4, f=4200.0, seed=0):
    """two glass bulbs knocking together"""
    q = ex(0.15)
    return ((np.sin(2 * np.pi * f * q) * np.exp(-q * 45) + 0.5 * np.sin(2 * np.pi * f * 1.51 * q) * np.exp(-q * 60)
             + 0.3 * bp(nz(0.15, 2700 + seed), 3000, 10000) * np.exp(-q * 90)) * g).astype(np.float32)


def jangle(sec=0.5, g=0.4, seed=0):
    """a coil of light string dropped on the snow: many small glass tinks"""
    out, r = np.zeros(int(sec * SR), np.float32), np.random.default_rng(2710 + seed)
    for k in range(int(14 * sec) + 4):
        p = int(r.uniform(0, max(1, len(out) - int(0.15 * SR))))
        s_ = tink(r.uniform(0.15, 0.45), r.uniform(3200, 6200), seed + k)
        m_ = min(len(s_), len(out) - p)
        out[p:p + m_] += s_[:m_]
    return out * g


def elec(sec=0.6, g=0.3, seed=0):
    """mains hum with a crackle: a light string coming on"""
    q = ex(sec)
    hum = np.sin(2 * np.pi * 60 * q) + 0.5 * np.sin(2 * np.pi * 120 * q) + 0.3 * np.sin(2 * np.pi * 180 * q)
    r = np.random.default_rng(2720 + seed)
    cr = bp(nz(sec, 2720 + seed)[:len(q)], 2000, 9000) * (r.random(len(q)) > 0.985) * 3
    return ((0.4 * hum + cr) * np.minimum(1, q / 0.03) * np.minimum(1, (sec - q) / 0.08) * g).astype(np.float32)


def relay(g=0.6, seed=0):
    """a plug or switch: a dry clack and a low thunk"""
    return click(1.2 * g, 2730 + seed, 1500) + np.pad(knock(0.5 * g, 180, 2740 + seed), (0, 0))[:int(0.03 * SR)]


# "Deck the Halls" (the Welsh "Nos Galan", 16th century: public domain) as a music box, in sixteenths (C major)
C4, D4, E4, F4, G4, B3 = 261.63, 293.66, 329.63, 349.23, 392.0, 246.94
DH = [(0, G4), (6, F4), (8, E4), (12, D4), (16, C4), (20, D4), (24, E4), (28, C4),
      (32, D4), (34, E4), (36, F4), (38, D4), (40, E4), (46, D4), (48, C4), (52, B3), (56, C4)]
DH_LEN = 64


def tune(t0, t1, g=0.3, step_=None, det=1.0, dec=4.0, oct2=True, start=0):
    st, k = step_ or s16, 0
    while True:
        for p_, f_ in DH:
            if k == 0 and p_ < start:
                continue
            t_ = t0 + (k * DH_LEN + p_ - start) * st
            if t_ >= t1:
                return
            add(mus, mbox(f_ * 2 * det, dec), t_, g)
            if oct2:
                add(mus, mbox(f_ * det, dec), t_, g * 0.45)
        k += 1


w = word
NUMS = [T["count"] + 0.05 + (END["count"] - T["count"] - 0.05) * j / 10 for j in range(10)]
ONS = [w("on", 3) + 0.06 * j for j in range(14)]
UPS = [T["H2"] + (T["up"] - T["H2"]) * j / 16 for j in range(16)]
OFFS = [w("wasnt", 1) + 0.05 * j for j in range(12)]
K = dict(EYE0=0.42, DARKW=w("rule", 10) - 0.03, WRAP=w("stakes", 9) - 0.03, NUMS=NUMS, ELEVEN=w("eleven", 5) - 0.03, PLUG=w("plug", 4) - 0.03,
         STILL=w("on", 3) - 0.03, ONS=ONS, FIVE=w("five", 2) - 0.03, BACK=w("back", 1) - 0.03, UPS=UPS, HOUSEW=w("up", 5) - 0.03,
         JUST=w("relax", 3) - 0.03, BLACK=END["HUSS"] - 0.02, WASNT=w("wasnt", 1) - 0.03, OFFS=OFFS, WRAP2=w("what", 5) - 0.03,
         YANK=w("want", 5) - 0.03, ELEV2=w("now", 2) - 0.03, ME=w("me", 5) - 0.03, EC=T["END"] + 0.15)
G_ = K
# ---------------- the story in sound ----------------
beat(0.0, T["plug"] - 0.02, 1.0, box=False)
tune(0.02, T["plug"] - 0.08, 0.30)
add(mus, tink(0.35, 5200, 1), G_["EYE0"] - 0.05)
add(mus, whoosh(0.18, 0.4, 3), G_["DARKW"] - 0.08)
hit(G_["DARKW"], 0.6)
add(mus, elec(0.5, 0.25, 1), G_["WRAP"])
for j in range(8):
    pop(G_["WRAP"] + 0.04 * j, 700 + 60 * j, 0.18)
for j, t_ in enumerate(NUMS):
    add(mus, jangle(0.25, 0.30, j), t_)
    pop(t_, 520 + 30 * j, 0.22)
add(mus, jangle(0.5, 0.5, 20), G_["ELEVEN"])
hit(G_["ELEVEN"], 0.8)
chime(G_["ELEVEN"] + 0.02, 261.63, 0.6, 0.9)
drone(T["plug"], T["H1"], 46, 0.12)
add(mus, relay(0.5, 1), G_["PLUG"])
add(mus, mbox(233.08, 2.0), G_["PLUG"] + 0.05, 0.35)
add(mus, elec(END["on"] - G_["STILL"] + 0.3, 0.35, 2), G_["STILL"])
for j, t_ in enumerate(ONS):
    pop(t_, 600 + 45 * j, 0.22)
hit(G_["STILL"] + 0.02, 0.7)
add(mus, wind(T["H1"] - T["dark"], 1.2, 1), T["dark"])
tune(T["dark"], T["H1"] - 0.1, 0.15, s16 * 1.5, 0.98, 2.6, False)
ding(G_["FIVE"] - 0.02, 0.35)
for j in range(3):
    add(mus, crunch(0.35, 10 + j), T["dark"] + 0.3 + 0.45 * j)
beat(T["H1"] - 0.05, T["pull"] - 0.05, 0.55, sparse=True, box=False)
for j, t_ in enumerate(B1):
    add(mus, jangle(0.18, 0.25, 40 + j), t_ + 0.05)
    add(mus, scrape(0.25, 0.25, 40 + j), t_ + 0.05)
add(mus, wind(T["H2"] - T["H1"], 1.0, 2), T["H1"])
for j in range(3):
    add(mus, jangle(0.2, 0.22, 60 + j), T["pull"] + 0.3 + 0.4 * j)
add(mus, twang(0.9, 70, 3), G_["BACK"])
hit(G_["BACK"], 0.9)
recstop(G_["BACK"] - 0.02, 0.5)
drone(T["H2"], T["up"], 41, 0.16)
for j, t_ in enumerate(B2):
    add(mus, k808, t_, 0.55)
for j, t_ in enumerate(UPS):
    pop(t_, 380 + 40 * j, 0.20)
add(mus, elec(T["up"] - T["H2"] + 0.2, 0.30, 3), T["H2"])
add(mus, mbox(233.08, 2.0), B2[2] + 0.05, 0.4)
hit(T["up"], 0.6)
add(mus, whoosh(0.4, 0.3, 7), G_["HOUSEW"] - 0.3)
hit(G_["HOUSEW"], 0.8)
add(mus, wind(T["relax"] - T["up"], 1.0, 3), T["up"])
tune(T["said"], G_["JUST"] - 0.05, 0.12, s16 * 2.4, 0.965, 2.4, False)
add(mus, elec(0.4, 0.4, 4), G_["JUST"] + 0.1)
add(mus, mbox(233.08, 2.0), G_["JUST"] + 0.25, 0.45)
drone(G_["JUST"], T["HUSS"], 44, 0.14)
for j, t_ in enumerate(HUSS):
    add(mus, k808, t_, 0.30)
    add(mus, elec(0.18, 0.35, 50 + j), t_)
    add(mus, whoosh(0.15, 0.25, 60 + j), t_ - 0.05)
hit(G_["BLACK"], 0.8)
for j, t_ in enumerate(OFFS):
    add(mus, zap(0.35, 70 + j), t_)
drone(T["wasnt"], T["want"], 41, 0.16)
add(mus, swell(T["what"] - T["wasnt"], 0.25), T["wasnt"])
hit(G_["WRAP2"], 0.9)
add(mus, mbox(233.08, 1.8), G_["WRAP2"] + 0.02, 0.6)
add(mus, jangle(0.6, 0.5, 80), G_["YANK"] - 0.1)
add(mus, whoosh(0.5, 0.45, 9), G_["YANK"] - 0.2)
hit(G_["YANK"], 0.9)
add(mus, elec(END["want"] - G_["YANK"] + 0.4, 0.3, 5), G_["YANK"])
ding(T["now"] + 0.15, 0.4)
add(mus, jangle(0.4, 0.3, 90), G_["ELEV2"])
hit(G_["ME"], 0.9)
add(mus, mbox(233.08, 1.8), G_["ME"] + 0.02, 0.6)
add(mus, elec(END["me"] - G_["ME"] + 0.4, 0.3, 6), G_["ME"])
recstop(T["D"] - 0.05, 0.5)
beat(T["D"] - 0.02, T["END"] - 0.05, 0.8, box=False)
tune(T["D"], T["END"] - 0.05, 0.22)
hit(G_["EC"], 1.0)
drone(G_["EC"], TOTAL - 0.1, 46, 0.10)
tune(G_["EC"], TOTAL - 0.2, 0.14, s16 * 1.8, 0.97, 2.4, False)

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
ff(D + "mix_raw.wav", D + "mix.wav", f"volume={os.environ.get('GAIN', '5.0')}dB,alimiter=limit=0.80:attack=2:release=60:level=disabled")

if __name__ == "__main__":
    mode = sys.argv[2] if len(sys.argv) > 2 else "audio"
    print({k: round(v, 2) for k, v in T.items()}, "TOTAL", round(TOTAL, 2), "HUSS", [round(x, 2) for x in HUSS])
    print({k: (round(v, 2) if not isinstance(v, list) else [round(x, 2) for x in v]) for k, v in K.items()}, "B1", [round(x, 2) for x in B1], "B2", [round(x, 2) for x in B2])
    if mode != "audio":
        import show
        G = globals()
        show.run(sys.argv, {k: G[k] for k in ("T", "END", "HUSS", "B1", "B2", "W2", "TOTAL", "D", "mouth", "dmouth", "HERE", "word", "SR", "K") })
