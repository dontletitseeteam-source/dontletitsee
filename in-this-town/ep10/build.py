"""IN THIS TOWN #10 - 'Sing Back'. 1080x1920, 30 fps, ~41 s. 0 credits.

New in #10: the thing is a puppet caroler whose neck is a scarf of any length (tall.py) and whose mouth is drawn live; a synthesized choir of our own
(formant 'aah' voices) sings "God Rest Ye Merry, Gentlemen" (traditional, 18th c., public domain) and stops dead when the door opens; Mom and Dad sing
back through the door; the dog howls; our trap beat with the same carol as a music box.

Usage:  python3 build.py <work_dir> audio|test|full|cover|video [times]"""
import json, math, os, subprocess, sys, wave
import numpy as np

W, H, FPS, SR = 1080, 1920, 30, 44100
HERE = os.path.dirname(os.path.abspath(__file__))
EP1 = os.path.join(HERE, "..", "ep1")
LIB = os.path.join(HERE, "..", "..", "floor-0", "audio")
D = sys.argv[1].rstrip("/") + "/"
os.makedirs(D, exist_ok=True)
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
ORDER = [("rule", "C1_0", 0.16), ("back", "C1_1", 0.40), ("more", "C2_0", 0.14), ("KNOCK", None, 0.66), ("six", "C2_1", 0.34),
         ("tall", "C3_0", 0.06), ("H1", None, 0.18), ("mom", "C3_1", 0.30), ("dog", "C4_0", 0.06), ("HOWL", None, 0.95), ("nosing", "C4_1", 0.42),
         ("open", "C5_0", 0.30), ("good", "C5_1", 0.10), ("STOP", None, 1.05), ("stopped", "C6_0", 0.24), ("wider", "C6_1", 0.10), ("HUSS", None, 0.14),
         ("others", "C7_0", 0.16), ("cry", "C7_1", 0.42), ("choir", "C8_0", 0.16), ("mouth", "C8_1", 0.45), ("seven", "C9_0", 0.30), ("next", "C9_1", 0.0)]
TAIL = 3.1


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
ff(os.path.join(EP1, "huss_adam_raw.mp3"), D + "slow.wav", "asetrate=44100*0.62,aresample=44100,atempo=1.6,aecho=0.8:0.5:70:0.3,lowpass=f=3000")
HZ, hzs = chop(rd(D + "huss.wav"), [0, 1, 2, 0, 1, 2], 0.08)
SN, sns = chop(rd(D + "slow.wav"), [0, 1, 2], 0.16)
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
    else:
        sig = z(0.0)
    parts += [sig, z(gap)]
    END[id_] = t + len(sig) / SR
    t += len(sig) / SR + int(gap * SR) / SR
HUSS = [T["HUSS"] + s for s in hzs]
B1 = [T["H1"] + s for s in sns]
BT = [END["next"] + 1.05 + s for s in sns[:2]]  # at the peephole
parts.append(z(TAIL))
voice = np.concatenate(parts)
for t_ in BT:
    i_ = int(t_ * SR)
    seg = SN[int(sns[0] * SR):int((sns[1] if len(sns) > 1 else sns[0] + 0.5) * SR)]
    voice[i_:i_ + len(seg)] += seg[:max(0, len(voice) - i_)] * 0.8
with wave.open(D + "voice_in.wav", "wb") as w_:
    w_.setnchannels(1), w_.setsampwidth(2), w_.setframerate(SR)
    w_.writeframes((np.clip(voice, -1, 1) * 32000).astype(np.int16).tobytes())
ff(D + "voice_in.wav", D + "voice_c.wav", "highpass=f=70,acompressor=threshold=-26dB:ratio=3:attack=3:release=90:makeup=2.5,alimiter=limit=0.5:attack=1:release=40:level=disabled")
vc = rd(D + "voice_c.wav")
voice = np.pad(vc, (0, max(0, len(voice) - len(vc))))[:len(voice)] * 1.45
TOTAL = len(voice) / SR
W2 = []
for id_, f, gap in ORDER:
    if f:
        for s, e, w in LINES[f]["words"]:
            W2.append((T[id_] + s, T[id_] + e, w, id_))


def word(id_, i=0):
    return [s for s, _, _, k in W2 if k == id_][i]


mouth = np.zeros(int(TOTAL * FPS) + 2)
for id_, f, gap in ORDER:
    if f:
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
cho = np.zeros(n, np.float32)  # the carolers (formant-filtered at the end)
fam = np.zeros(n, np.float32)  # Mom and Dad
low = np.zeros(n, np.float32)  # the tall one, an octave down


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
E3, B2 = 164.81, 123.47
BASS = [E3 / 2, E3 / 2, 196.0 / 2, B2 / 2]


def sub(f, dur):
    q = ex(dur)
    return (np.sin(2 * np.pi * f * q) * np.minimum(1, q / 0.01) * np.exp(-q * 1.2) * 0.5).astype(np.float32)


def beat(t0, t1, gain=1.0, sparse=False):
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
        k += 1
        t += s16


# "God Rest Ye Merry, Gentlemen" (traditional English carol, 18th c.: public domain), E minor, one quarter = 0.43 s
E4, Fs4, G4, A4, B4, C5, D4, B3 = 329.63, 369.99, 392.0, 440.0, 493.88, 523.25, 293.66, 246.94
GR = [(E4, 1), (E4, 1), (B4, 1), (B4, 1), (A4, 1), (G4, 1), (Fs4, 1), (E4, 1), (D4, 1), (E4, 1), (Fs4, 1), (G4, 1), (A4, 1), (B4, 3)]
HARM = {E4: B3, B4: G4, A4: Fs4, G4: E4, Fs4: D4, D4: B3, C5: A4}  # a third/sixth below
Q = 0.43
NOTES = []  # (start, dur) of every sung note, for the tall one's mouth


def voice_(buf, f, t0, dur, g, seed, det=0.0, vib=5.4):
    q = ex(dur + 0.18)
    r = np.random.default_rng(seed)
    ph = r.uniform(0, 6.28)
    fm = f * 2 ** (det / 1200) * (1 + 0.0065 * np.sin(2 * np.pi * (vib + r.uniform(-0.4, 0.4)) * q + ph) * np.minimum(1, q / 0.25))
    phase = 2 * np.pi * np.cumsum(fm) / SR
    s = sum(np.sin(k * phase) / k ** 1.15 for k in range(1, 16) if k * f < 6000)
    env = np.minimum(1, q / 0.07) * np.clip((dur + 0.18 - q) / 0.18, 0, 1)
    add(buf, (s * env * g).astype(np.float32), t0)


def sing(t0, t1, g=1.0, buf=None, notes=GR, q=Q, harm=True, seed=0, start=0, log=True, wob=0.0):
    """the carol from note `start`, cut off at t1 (a hard stop: the last note ends there)"""
    buf = cho if buf is None else buf
    t, k = t0, start
    while t < t1:
        f, d = notes[k % len(notes)]
        dur = min(d * q * 0.94, t1 - t)
        if dur > 0.05:
            for j, det in enumerate((-9, 0, 8)):
                voice_(buf, f * (1 + wob * math.sin(k * 1.7)), t, dur, 0.33 * g, seed + k * 7 + j, det)
                if harm:
                    voice_(buf, HARM.get(f, f) * (1 + wob * math.cos(k * 1.3)), t, dur, 0.2 * g, seed + k * 7 + j + 50, det + 3)
            if log:
                NOTES.append((t, dur))
        t += d * q
        k += 1
    return k


def formant(x, F, bw=(110, 140, 200), gains=(1.0, 0.55, 0.25)):
    f_, fr = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / SR)
    h = sum(g * np.exp(-((fr - c) / b) ** 2) for c, b, g in zip(F, bw, gains)) + 0.04
    return np.fft.irfft(f_ * h, len(x)).astype(np.float32)


def lowpass(x, fc):
    f_, fr = np.fft.rfft(x), np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(f_ / np.sqrt(1 + (fr / fc) ** 4), len(x)).astype(np.float32)


def wind(dur, g=1.0, seed=0):
    tw = ex(dur)
    sw = 0.55 + 0.45 * np.sin(2 * np.pi * 0.23 * tw + seed) * np.sin(2 * np.pi * 0.07 * tw + 1.3)
    return (bp(nz(dur, 40 + seed)[:len(tw)], 250, 1400) * sw * 0.06 * g).astype(np.float32)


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


def lib(name, at, g, t0=0.0, dur=None, buf=None):
    ff(os.path.join(LIB, name), D + "lib.wav")
    a = rd(D + "lib.wav")
    a = a[int(t0 * SR):int((t0 + dur) * SR) if dur else None].copy()
    a[-400:] *= np.linspace(1, 0, min(400, len(a)))[-len(a[-400:]):]
    add(mus if buf is None else buf, a / (np.abs(a).max() + 1e-6), at, g)


def knock(g=1.0, f=150, seed=0):
    q = ex(0.35)
    return ((np.sin(2 * np.pi * f * q) * np.exp(-q * 26) + 0.6 * np.sin(2 * np.pi * f * 2.37 * q) * np.exp(-q * 40)
             + 0.5 * bp(nz(0.35, 120 + seed), 500, 3500) * np.exp(-q * 60)) * g).astype(np.float32)


def recstop(at_, g=0.9, src=None):
    src = mus if src is None else src
    q = src[int((at_ - 0.4) * SR):int(at_ * SR)].copy()
    rate = np.cumsum(np.linspace(1.0, 0.05, int(0.7 * SR)))
    rate = rate[rate < len(q) - 1]
    add(mus, (np.interp(rate, np.arange(len(q)), q) * np.linspace(1, 0, len(rate))).astype(np.float32), at_, g)


def pop(at_, f=520, g=0.5):
    q = ex(0.10)
    add(mus, (np.sin(2 * np.pi * (f + 500 * np.exp(-q * 60)) * q) * np.exp(-q * 38)).astype(np.float32), at_, g)


def drone(t0, t1, f=49.0, g=0.12):
    td = ex(t1 - t0)
    add(mus, ((g * np.sin(2 * np.pi * f * td) + 0.55 * g * np.sin(2 * np.pi * f * 1.059 * td)) * np.minimum(1, td / 0.4) * np.minimum(1, (td[-1] - td) / 0.15)).astype(np.float32), t0)


def tune(t0, t1, g=0.3, q=Q / 2, det=1.0, dec=4.0):
    t, k = t0, 0
    while t < t1:
        f, d = GR[k % len(GR)]
        add(mus, mbox(f * 2 * det, dec), t, g)
        t += d * q
        k += 1


def howl(at_, dur=1.05, g=0.5):
    q = ex(dur)
    f0 = 470 + 300 * np.sin(np.pi * np.clip(q / dur * 1.1, 0, 1)) ** 0.7 - 90 * (q / dur) ** 3
    f0 = f0 * (1 + 0.012 * np.sin(2 * np.pi * 6.2 * q))
    ph = 2 * np.pi * np.cumsum(f0) / SR
    s = sum(np.sin(k * ph) / k ** 1.6 for k in range(1, 8))
    s = formant(s.astype(np.float32), (420, 950, 2400), (120, 160, 260), (1.0, 0.5, 0.2))
    add(mus, s * np.minimum(1, q / 0.12) * np.clip((dur - q) / 0.25, 0, 1) * g / (np.abs(s).max() + 1e-6), at_)


def thump(g=1.0):
    q = ex(0.3)
    return ((np.sin(2 * np.pi * (90 - 30 * q) * q) * np.exp(-q * 18) + 0.4 * bp(nz(0.3, 77), 200, 2000) * np.exp(-q * 30)) * g).astype(np.float32)


def creak(sec=0.6, g=0.4, seed=0):
    q = ex(sec)
    f0 = 180 + 60 * np.sin(2 * np.pi * 1.3 * q + seed)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    s = np.sign(np.sin(ph)) * (np.random.default_rng(seed).random(len(q)) > 0.3)
    return (bp(s.astype(np.float32), 300, 3000) * np.sin(np.pi * q / sec) * g).astype(np.float32)


def sob(at_, g=0.4, seed=0):
    """a choked breath in, from a crying singer"""
    for j in range(3):
        q = ex(0.09)
        add(mus, (bp(nz(0.09, 800 + seed * 5 + j), 600, 4000) * np.sin(np.pi * q / 0.09) * g).astype(np.float32), at_ + j * 0.11)


# 1) the rule: beat + the carolers outside (muffled), the tall one an octave down a hair late
beat(0.0, T["tall"] - 0.10, 1.0)
k_ = sing(0.05, T["KNOCK"] + 0.02, 1.0)
sing(0.05 + 0.10, T["KNOCK"] + 0.02, 0.9, low, [(f / 2, d) for f, d in GR], harm=False, seed=300, log=False)
TILT = [0.42]
add(mus, whoosh(0.22, 0.35, 6), T["back"] - 0.14)
hit(T["back"], 0.6)
# polaroids: a shutter for each year
POL = [T["more"] + 0.05, T["more"] + 0.50, T["more"] + 0.95]
for j, t_ in enumerate(POL):
    lib("shutter.mp3", t_, 0.45)
    pop(t_ + 0.02, (523, 587, 659)[j], 0.4)
# 2) knock knock knock, then six
KN = [T["KNOCK"] + 0.04 + 0.19 * j for j in range(3)]
for j, t_ in enumerate(KN):
    add(mus, knock(1.0, 140, j), t_)
SIX = [T["six"] + 0.05 + (word("six", 3) - T["six"]) * j / 5.5 for j in range(5)] + [word("six", 3) + 0.02]
for j, t_ in enumerate(SIX):
    pop(t_, (523, 587, 659, 698, 784, 370)[j], 0.45)
add(mus, mbox(370, 2.4), SIX[5], 0.6)
sing(T["six"], T["tall"] - 0.05, 0.8, start=k_)
# 3) taller than the porch: the music drops, it breathes in
hit(T["tall"], 1.0)
add(mus, creak(0.7, 0.35, 1), T["tall"] + 0.1)
drone(T["tall"], T["mom"] - 0.05, 41.2, 0.14)
add(mus, swell(0.6, 0.3), word("tall", 4) - 0.6)
hit(word("tall", 6), 0.8)
# 4) Mom and Dad sing back (call: carolers, answer: family), the dog howls
beat(T["mom"] - 0.02, T["nosing"] + 0.25, 0.85, sparse=True)
call = sing(T["mom"] - 0.02, T["dog"] - 0.05, 0.9, fam, start=0, seed=400, harm=False)
sing(T["mom"] - 0.02, T["dog"] - 0.05, 0.35, start=0, log=False)
sing(T["dog"] - 0.05, T["HOWL"], 0.7, start=call)
howl(T["HOWL"] + 0.02, 1.0, 0.55)
SCR = word("nosing", 0)
recstop(SCR - 0.02, 0.9)
# 5) he opens the door: wind, the singing is right there (no wall), then STOPS
lib("door_creak.mp3", T["open"] + 0.15, 0.55)
add(mus, wind(END["good"] - T["open"] + 1.4, 1.0, 2), T["open"] + 0.3)
OPEN_ = word("open", 3)
STOP_ = T["STOP"] + 0.05
k2 = sing(OPEN_ + 0.15, STOP_, 1.15, start=6, seed=60)
sing(OPEN_ + 0.25, STOP_, 1.1, low, [(f / 2, d) for f, d in GR], harm=False, seed=360, start=6, log=False)
add(mus, thump(0.9), STOP_ + 0.12)  # the songbook shuts
CRK = [STOP_ + 0.35 + 0.16 * j for j in range(4)]  # the neck coming down, ring by ring
for j, t_ in enumerate(CRK):
    add(mus, creak(0.14, 0.25, 10 + j), t_)
drone(STOP_ + 0.3, T["HUSS"], 38.9, 0.16)
lib("heartbeat.mp3", T["stopped"] - 0.1, 0.35, 0.0, 1.6)
add(mus, swell(0.9, 0.5), T["HUSS"] - 0.92)
# 6) wider: HUSS x6
hit(T["HUSS"] - 0.03, 1.2)
for j, t_ in enumerate(HUSS):
    add(mus, k808, t_, 0.3)
    add(mus, whoosh(0.14, 0.25, 30 + j), t_)
hit(T["others"] - 0.08, 0.7)
# 7) the others: crying, in tune (slow, wobbly), sobs between
k3 = sing(T["others"], T["choir"] - 0.1, 0.65, q=Q * 1.25, start=0, seed=500, wob=0.012)
for j, t_ in enumerate((word("cry", 2) + 0.05, END["cry"] + 0.12)):
    sob(t_, 0.35, j)
tune(T["others"], T["choir"] - 0.2, 0.12, Q * 0.625, 0.97, 2.6)
# 8) now I'm in the choir: the beat is back; his mouth moves, no sound
beat(T["choir"] - 0.02, T["seven"] - 0.05, 0.9)
sing(T["choir"], T["seven"] - 0.05, 0.85, start=0, seed=600)
sing(T["choir"] + 0.1, T["seven"] - 0.05, 0.8, low, [(f / 2, d) for f, d in GR], harm=False, seed=660, log=False)
# 9) seven: count, then at your door
SEV = [T["seven"] + 0.04 + (word("seven", 2) - T["seven"]) * j / 6.5 for j in range(6)] + [word("seven", 2) + 0.02]
for j, t_ in enumerate(SEV):
    pop(t_, (523, 587, 659, 698, 784, 880, 988)[j], 0.4)
hit(SEV[6], 0.8)
drone(T["next"], TOTAL - 0.1, 41.2, 0.13)
sing(T["next"] + 0.1, TOTAL - 1.2, 0.75, start=0, seed=700)
KN2 = [END["next"] + 0.30 + 0.19 * j for j in range(3)]
for j, t_ in enumerate(KN2):
    add(mus, knock(1.1, 120, 20 + j), t_)
ENDCUT = [END["next"] + 0.95]

# the choirs: formant 'aah' for the carolers, brighter 'eh' for the family, dark 'oh' for the tall one; outside = muffled until the door opens
c_ah = formant(cho, (760, 1150, 2600))
c_fam = formant(fam, (600, 1700, 2600))
c_low = formant(low, (450, 800, 2300))
muff = (np.arange(n) / SR < OPEN_).astype(np.float32)
muff = np.convolve(muff, np.ones(4410) / 4410, "same")
outside = c_ah + 1.1 * c_low
outside = lowpass(outside, 1400) * muff + outside * (1 - muff)
choir = outside * 0.9 + lowpass(c_fam, 3500) * 0.8
choir = choir / (np.abs(choir).max() + 1e-6) * 0.42
mus += choir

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
ff(D + "mix_raw.wav", D + "mix.wav", f"volume={os.environ.get('GAIN', '5.2')}dB,alimiter=limit=0.80:attack=2:release=60:level=disabled")
sing_env = np.zeros(int(TOTAL * FPS) + 2)  # how wide the tall one sings, per frame
for s, d in NOTES:
    for i in range(int(s * FPS), int((s + d) * FPS) + 1):
        if i < len(sing_env):
            u = (i / FPS - s) / max(d, 0.05)
            sing_env[i] = max(sing_env[i], 0.55 + 0.45 * math.sin(math.pi * min(1, max(0, u))))

if __name__ == "__main__":
    mode = sys.argv[2] if len(sys.argv) > 2 else "audio"
    print({k: round(v, 2) for k, v in T.items()}, "TOTAL", round(TOTAL, 2), "HUSS", [round(x, 2) for x in HUSS])
    if mode != "audio":
        import show
        show.run(sys.argv, dict(T=T, END=END, HUSS=HUSS, B1=B1, BT=BT, W2=W2, TOTAL=TOTAL, D=D, mouth=mouth, sing=sing_env, HERE=HERE, TILT=TILT, POL=POL, KN=KN,
                                SIX=SIX, SCR=SCR, OPEN_=OPEN_, STOP_=STOP_, CRK=CRK, SEV=SEV, KN2=KN2, ENDCUT=ENDCUT, word=word, SR=SR))
