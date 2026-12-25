# "Jingle Bells" (James Lord Pierpont, 1857: public domain), the chorus as a music box, in sixteenths (G major)
G4, A4, B4, C5, D5 = 392.0, 440.0, 493.88, 523.25, 587.33
WEN = [(0, B4), (2, B4), (4, B4), (8, B4), (10, B4), (12, B4), (16, B4), (18, D5), (20, G4), (23, A4), (24, B4), (32, C5), (34, C5), (36, C5), (39, C5),
       (40, C5), (42, B4), (44, B4), (46, B4), (47, B4), (48, B4), (50, A4), (52, A4), (54, B4), (56, A4), (60, D5)]
WEN_LEN = 64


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


def drone(t0, t1, f=49.0, g=0.12):
    td = ex(t1 - t0)
    add(mus, ((g * np.sin(2 * np.pi * f * td) + 0.55 * g * np.sin(2 * np.pi * f * 1.059 * td)) * np.minimum(1, td / 0.4) * np.minimum(1, (td[-1] - td) / 0.15)).astype(np.float32), t0)


def pop(at_, f=520, g=0.5):
    q = ex(0.10)
    add(mus, (np.sin(2 * np.pi * (f + 500 * np.exp(-q * 60)) * q) * np.exp(-q * 38)).astype(np.float32), at_, g)


# ---------------- new sounds for #17 ----------------
def flip(g=0.6, seed=0):
    """a calendar page turned over on its rings: a dry flap + a soft tick of the rings"""
    q = ex(0.32)
    flap = bp(nz(0.32, 1700 + seed), 500, 6000) * np.exp(-((q - 0.10) / 0.05) ** 2) * 0.9
    tick = np.sin(2 * np.pi * 2900 * q) * np.exp(-q * 60) * 0.25
    thump = np.sin(2 * np.pi * (140 - 60 * q) * q) * np.exp(-np.maximum(q - 0.12, 0) * 30) * (q > 0.12) * 0.4
    return ((flap + tick + thump) * g).astype(np.float32)


def marker(sec=0.25, g=0.5, seed=0):
    """a felt marker squeaking a stroke on paper"""
    q = ex(sec)
    f = 2300 + 500 * np.sin(2 * np.pi * 7 * q + seed)
    ph = np.cumsum(f) / SR
    return ((np.sin(2 * np.pi * ph) * 0.20 + bp(nz(sec, 1710 + seed)[:len(q)], 2000, 9000) * 0.5) * np.sin(np.pi * q / q[-1]) * g).astype(np.float32)


def rustle(sec=0.6, g=0.5, seed=0):
    """paper moving behind paper"""
    return crinkle(sec, g, 1720 + seed, 260)


def tear(sec=0.7, g=0.8, seed=0):
    """paper torn slowly from the inside"""
    return paperrip(sec, g, 1730 + seed)


def flutter(sec=1.2, g=0.4, seed=0):
    """loose pages flying"""
    q = ex(sec)
    r = np.random.default_rng(1740 + seed)
    out = np.zeros(len(q), np.float32)
    for _ in range(int(sec * 9)):
        a = int(r.uniform(0, len(q) - SR * 0.2))
        out[a:a + int(SR * 0.2)] += flip(r.uniform(0.2, 0.5), int(r.integers(0, 99)))[:int(SR * 0.2)]
    return out * g


# ---------------- the story in sound ----------------
w = word
EYE0 = 0.42                      # its eyes glint in the binder holes
DAYW = w("rule", 7) - 0.03       # "day": punch in
ANS = w("stakes", 1) - 0.05      # "answers": the top page flips
POPS = [T["days"] + 0.05 + (END["days"] - T["days"] - 0.10) * j / 31 for j in range(31)]   # 1..31 pop in
N32 = w("ours", 3) - 0.03        # "thirty-two": one more square
MIS = w("misprint", 4) - 0.03    # "misprint"
XM = w("crossed", 1) - 0.03      # "crossed": the marker X
GONE = w("gone", 5) - 0.03       # "gone."
NOB = w("week", 5) - 0.03        # "Nobody"
QS = [w("week", 6) + 0.12 * j for j in range(3)]   # a "?" over each of them
FORGOT = w("nap", 6) - 0.03      # "forgot": he wakes up
WHAT = w("asked", 3) - 0.03      # "What day is it?"
FING = B1[2] + 0.05              # paper fingers curl round the calendar
OUT = w("out", 1) - 0.03         # "came": the page tears from inside
DOOR = w("door", 5) - 0.03       # "door"
TALL = w("door", 3) - 0.03       # "taller"
KEEP = w("keeps", 1) - 0.03      # "keeps": pages fly to it
JUST = w("relax", 6) - 0.03      # "calendar."
ITS = w("relax", 3) - 0.03       # "It's just a calendar": cut to IT
TURN = w("page", 2) - 0.05       # "turned": the page flips
FACE = w("face", 1) - 0.03       # "face"
BLACK = END["HUSS"] - 0.02
AGAIN = w("again", 4) - 0.03     # "thirty-one"
ME = w("me", 2) - 0.03           # "the thirty-second"
P33 = T["END"] - 0.05            # its page turns to 33
EC = T["END"] + 0.15             # end card

beat(0.0, T["misprint"] - 0.02, 1.0, box=False)
tune(0.02, T["misprint"] - 0.08, 0.30)
add(mus, flip(0.35, 1), EYE0 - 0.1)
add(mus, whoosh(0.18, 0.4, 3), DAYW - 0.08)
hit(DAYW, 0.6)
add(mus, flip(0.7, 2), ANS)
add(mus, mbox(1174.66, 3.0), ANS + 0.3, 0.35)
for j, t_ in enumerate(POPS):
    pop(t_, 440 * 2 ** ((j % 12) / 12), 0.22)
hit(N32, 0.9)
add(mus, mbox(277.18, 2.2), N32 + 0.02, 0.55)
# misprint, the X, gone
beat(T["misprint"] - 0.02, T["H1"] - 0.05, 0.85, sparse=True, box=False)
tune(T["misprint"], T["asked"] - 0.1, 0.22, start=32)
pop(MIS, 330, 0.45)
for j in range(2):
    add(mus, marker(0.22, 0.5, j), XM + 0.05 + 0.28 * j)
hit(GONE, 0.7)
add(mus, mbox(233.08, 2.0), GONE + 0.02, 0.5)
for j, t_ in enumerate(QS):
    pop(t_, 600 + 80 * j, 0.4)
add(mus, mbox(311.13, 2.0), FORGOT, 0.4)
recstop(T["asked"] - 0.02, 0.4)
add(mus, mbox(233.08, 2.4), WHAT, 0.45)
# the huss, the voice, it comes out
drone(T["H1"], T["dont"], 46, 0.14)
for j, t_ in enumerate(B1):
    add(mus, k808, t_, 0.55)
    add(mus, rustle(0.35, 0.4, j), t_ + 0.08)
add(mus, rustle(0.6, 0.5, 9), FING - 0.1)
ticks(T["V"], T["dont"] - 0.05, 0.08)
add(mus, swell(0.8, 0.2), T["V"] - 0.3)
add(mus, tear(0.9, 0.8, 1), OUT)
hit(OUT + 0.6, 0.6)
add(mus, creak(0.5, 0.4, 90, 70, 2), TALL - 0.2)
add(mus, whoosh(0.4, 0.3, 7), TALL - 0.3)
hit(DOOR, 0.7)
add(mus, flutter(1.6, 0.5, 1), KEEP - 0.1)
# don't let it see you / just a calendar / the page
tune(T["dont"], T["HUSS"] - 0.05, 0.12, s16 * 2.4, 0.965, 2.4, False)
add(mus, mbox(233.08, 2.0), JUST + 0.25, 0.4)
add(mus, swell(1.0, 0.25), T["HUSS"] - 1.0)
add(mus, flip(0.9, 5), TURN)
hit(FACE, 0.9)
for t_ in HUSS:
    add(mus, k808, t_, 0.30)
    add(mus, tear(0.25, 0.5, int(t_ * 10)), t_)
add(mus, tear(0.8, 1.1, 40), BLACK)
# 31 days again; I'm the 32nd
beat(T["again"] - 0.02, T["M"] - 0.05, 0.9, box=False)
tune(T["again"], T["M"] - 0.10, 0.26, s16 * 1.15, start=0)
pop(AGAIN, 523, 0.5)
hit(ME, 0.9)
add(mus, mbox(233.08, 1.8), ME + 0.02, 0.6)
for j in range(4):
    add(mus, jingle, T["M"] + 0.06 * j, 0.4)
add(mus, flip(0.9, 7), P33)
recstop(T["END"] + 0.02, 0.6)
hit(EC, 1.0)
add(mus, mbox(277.18, 2.4), EC + 0.02, 0.5)
drone(EC, TOTAL - 0.1, 46, 0.10)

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
    if mode != "audio":
        import show
        G = globals()
        show.run(sys.argv, {k: G[k] for k in ("T", "END", "HUSS", "B1", "W2", "TOTAL", "D", "mouth", "HERE", "word", "SR", "EYE0", "DAYW", "ANS", "POPS",
                                              "N32", "MIS", "XM", "GONE", "NOB", "QS", "FORGOT", "WHAT", "FING", "OUT", "DOOR", "TALL", "KEEP", "JUST", "ITS",
                                              "TURN", "FACE", "BLACK", "AGAIN", "ME", "P33", "EC")} | {"mmouth": mmouth})
