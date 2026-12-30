"""IN THIS TOWN #22 - 'Here'. 1080x1920, 30 fps, ~44 s. 0 credits.

New in #22: a NEW place in frame 1 (a bright classroom on the first day back; the living room of #13-#21 is retired as the opener), roll call as
the trap (24 of us, 25 names), THE NEW KID: a far-too-tall pupil made of purple wax crayons (paint_crayons.py paints it crayon by crayon in #18's
balloon layout; crayons.py adds its live face and a HELLO name sticker). Voices: the kid (Chatterbox), the teacher (Kokoro af_sarah), Leo (Kokoro
am_puck); the thing answers "Here." in the KID'S OWN voice (his "here" re-pitched).
The score is our trap beat with "Twinkle, Twinkle" ("Ah! vous dirai-je, maman", French, 1761: public domain) on our music box.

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
ORDER = [("rule", "C1_0", 0.22), ("stakes", "C1_1", 0.30), ("count", "C2_0", 0.14), ("names", "C2_1", 0.28), ("nobody", "C3_0", 0.22),
         ("leo", "C3_1", 0.26), ("T1", "T1_0", 0.24), ("said", "C4_0", 0.30), ("T2", "T2_0", 0.38), ("V", "V", 0.42), ("voice", "C4_1", 0.26),
         ("H1", None, 0.10), ("desk", "C5_0", 0.10), ("door", "C5_1", 0.30), ("text", "C6_0", 0.20), ("relax", "C6_1", 0.28), ("HUSS", None, 0.22),
         ("kid", "C7_0", 0.12), ("me", "C7_1", 0.36), ("still", "C8_0", 0.18), ("num", "C8_1", 0.45), ("L", "L1_0", 0.25), ("END", None, 0.0)]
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
    elif f == "V":   # the thing answers in MY voice: the kid's own "here" from C4_0, a little lower, doubled an octave down, echo
        ws_ = LINES["C4_0"]["words"]
        ff(VO + "L_C4_0.mp3" if os.path.exists(VO + "L_C4_0.mp3") else VO + "L_C4_0.wav", D + "l.wav")
        a_ = rd(D + "l.wav")
        h0, h1 = ws_[-1][0], ws_[-1][1]
        seg_ = a_[max(0, int((h0 - 0.03) * SR)):int((h1 + 0.12) * SR)].copy()
        seg_[:200] *= np.linspace(0, 1, 200)
        seg_[-800:] *= np.linspace(1, 0, 800)
        with wave.open(D + "h.wav", "wb") as w_:
            w_.setnchannels(1), w_.setsampwidth(2), w_.setframerate(SR)
            w_.writeframes((np.clip(seg_, -1, 1) * 32000).astype(np.int16).tobytes())
        ff(D + "h.wav", D + "v.wav", "apad=pad_dur=0.6,asetrate=44100*0.90,aresample=44100,atempo=0.92,aecho=0.8:0.55:70|160:0.30|0.15,bass=g=4:f=120")
        ff(D + "h.wav", D + "v2.wav", "apad=pad_dur=0.6,asetrate=44100*0.52,aresample=44100,atempo=1.3,lowpass=f=2200")
        a_, b_ = rd(D + "v.wav"), rd(D + "v2.wav")
        b_ = np.pad(b_, (0, max(0, len(a_) - len(b_))))[:len(a_)]
        sig = a_ + 0.12 * b_
        sig = sig / (np.sqrt(np.mean(sig[np.abs(sig) > 0.02] ** 2)) + 1e-6) * 0.22
        ix = np.nonzero(np.abs(sig) > 0.01)[0]
        sig = sig[:ix[-1] + int(0.05 * SR)] if len(ix) else sig
    elif f:
        ff(VO + f"L_{f}.mp3" if os.path.exists(VO + f"L_{f}.mp3") else VO + f"L_{f}.wav", D + "l.wav")
        sig = rd(D + "l.wav")
        if id_ in ("T1", "T2", "L"):
            sig = sig / (np.sqrt(np.mean(sig[np.abs(sig) > 0.02] ** 2)) + 1e-6) * 0.20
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
    if f == "V":
        W2.append((T[id_] + 0.02, END[id_], "Here.", id_))
    elif f:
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


tmouth = mouth_of(("T1", "T2"))   # the teacher's
lmouth = mouth_of(("L",))         # Leo's
vmouth = mouth_of(("V",))         # its "Here."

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


w = word
NUMS = [T["count"] + 0.05 + (END["count"] - T["count"] - 0.05) * j / 24 for j in range(24)]
STILLS = [T["still"] + 0.05 + (END["still"] - T["still"] - 0.05) * j / 24 for j in range(24)]
K = dict(EYE0=0.42, HANDUP=w("rule", 5) - 0.05, FRIEND=w("rule", 10) - 0.03, TICK=w("stakes", 3) - 0.03, NUMS=NUMS, BELL=T["names"] - 0.05,
         N25=w("names", 8) - 0.03, Q25=T["nobody"] + 0.45, MSG1=w("leo", 1) - 0.03, MSG2=w("leo", 6) - 0.03, HERE=w("said", 3) - 0.03,
         MYV=w("voice", 6) - 0.03, EYES1=B1[2] + 0.05, DOORW=w("door", 3) - 0.03, MSG3=w("text", 2) - 0.03, JUST=w("relax", 3) - 0.03,
         BLACK=END["HUSS"] - 0.02, MEW=w("me", 4) - 0.03, STILLS=STILLS, NUMW=w("num", 3) - 0.03, EC=T["END"] + 0.15)
G_ = K
# ---------------- the story in sound ----------------
beat(0.0, T["nobody"] - 0.02, 1.0, box=False)
tune(0.02, T["nobody"] - 0.08, 0.30)
add(mus, waxsnd(0.30, 0.35, 1), G_["EYE0"] - 0.05)
add(mus, chair(0.45, 1), G_["HANDUP"])
add(mus, whoosh(0.18, 0.4, 3), G_["FRIEND"] - 0.08)
hit(G_["FRIEND"], 0.6)
add(mus, waxsnd(0.45, 0.6, 2), G_["TICK"])
hit(G_["TICK"] + 0.05, 0.4)
for j, t_ in enumerate(NUMS):
    add(mus, tok(0.25, j), t_)
add(mus, bellring(1.3, 0.55), G_["BELL"])
pop(G_["N25"], 660, 0.4)
hit(G_["N25"], 0.8)
chime(G_["N25"] + 0.02, 261.63, 0.6, 0.9)
drone(T["nobody"], T["T1"], 46, 0.13)
add(mus, waxsnd(0.6, 0.4, 3), T["nobody"] + 0.05)
add(mus, msg(0.6), G_["MSG1"])
add(mus, msg(0.6), G_["MSG2"])
tune(T["leo"], T["V"] - 0.1, 0.14, s16 * 1.5, 0.98, 2.6, False)
ding(T["T1"] - 0.02, 0.35)
ding(T["T2"] - 0.02, 0.35)
recstop(T["V"] - 0.02, 0.6)
hit(T["V"], 1.0)
add(mus, chair(0.5, 4), T["V"] + 0.1)
drone(T["V"], T["desk"], 41, 0.16)
add(mus, mbox(233.08, 2.0), G_["MYV"], 0.45)
for j, t_ in enumerate(B1):
    add(mus, k808, t_, 0.55)
    add(mus, creak(0.4, 0.25, 110, 85, 10 + j), t_ + 0.05)
add(mus, mbox(233.08, 2.0), G_["EYES1"], 0.4)
hit(T["desk"], 0.6)
add(mus, whoosh(0.4, 0.3, 7), G_["DOORW"] - 0.3)
hit(G_["DOORW"], 0.8)
add(mus, msg(0.6), G_["MSG3"])
tune(T["text"], G_["JUST"] - 0.05, 0.12, s16 * 2.4, 0.965, 2.4, False)
add(mus, creak(0.5, 0.4, 120, 70, 22), G_["JUST"] + 0.1)
add(mus, mbox(233.08, 2.0), G_["JUST"] + 0.25, 0.45)
drone(G_["JUST"], T["HUSS"], 44, 0.14)
for j, t_ in enumerate(HUSS):
    add(mus, k808, t_, 0.30)
    add(mus, rattle(0.5, 50 + j), t_)
    add(mus, whoosh(0.15, 0.25, 60 + j), t_ - 0.05)
    if j % 2 == 0:
        add(mus, chair(0.5, 70 + j), t_ + 0.03)
hit(G_["BLACK"], 0.8)
drone(T["kid"], T["still"], 41, 0.16)
add(mus, swell(G_["MEW"] - T["kid"], 0.25), T["kid"])
add(mus, waxsnd(0.5, 0.7, 80), G_["MEW"] - 0.35)
hit(G_["MEW"], 1.0)
for j, t_ in enumerate(STILLS):
    add(mus, tok(0.22, 100 + j), t_)
hit(G_["NUMW"], 0.9)
add(mus, waxsnd(0.4, 0.6, 90), G_["NUMW"] - 0.2)
add(mus, mbox(233.08, 1.8), G_["NUMW"] + 0.02, 0.6)
recstop(T["L"] - 0.05, 0.5)
add(mus, chair(0.4, 95), T["L"] - 0.25)
beat(T["L"] - 0.02, T["END"] - 0.05, 0.8, box=False)
hit(G_["EC"], 1.0)
add(mus, bellring(1.0, 0.35), G_["EC"] + 0.2)
drone(G_["EC"], TOTAL - 0.1, 46, 0.10)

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
    print({k: (round(v, 2) if not isinstance(v, list) else [round(x, 2) for x in v]) for k, v in K.items()}, "B1", [round(x, 2) for x in B1])
    if mode != "audio":
        import show
        G = globals()
        show.run(sys.argv, {k: G[k] for k in ("T", "END", "HUSS", "B1", "W2", "TOTAL", "D", "mouth", "tmouth", "lmouth", "vmouth", "HERE", "word", "SR", "K") })
