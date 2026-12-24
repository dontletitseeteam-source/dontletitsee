# "Deck the Halls" (Welsh tune, 16th century: public domain) as a music box, in sixteenths (G major)
G4, A4, B4, C5, D5, FS4 = 392.0, 440.0, 493.88, 523.25, 587.33, 369.99
WEN = [(0, D5), (6, C5), (8, B4), (12, A4), (16, G4), (20, A4), (24, B4), (28, G4), (32, A4), (34, B4), (36, C5), (38, A4), (40, B4), (46, A4), (48, G4),
       (52, FS4), (56, G4)]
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


# ---------------- new sounds for #16 ----------------
def tink(g=0.6, f=3100, seed=0):
    """a fork on a china plate: a bright ring with two partials"""
    q = ex(0.6)
    return ((np.sin(2 * np.pi * f * q) * np.exp(-q * 9) + 0.6 * np.sin(2 * np.pi * f * 2.71 * q) * np.exp(-q * 14) + 0.3 * np.sin(2 * np.pi * f * 0.51 * q) * np.exp(-q * 7)
             + 0.4 * bp(nz(0.6, 1600 + seed), 3000, 11000) * np.exp(-q * 160)) * g).astype(np.float32)


def clatter(g=0.7, seed=0):
    """a plate set down on a table"""
    q = ex(0.35)
    return ((np.sin(2 * np.pi * 1180 * q) * np.exp(-q * 30) * 0.5 + np.sin(2 * np.pi * 180 * q) * np.exp(-q * 25) + 0.5 * bp(nz(0.35, 1610 + seed), 800, 6000) * np.exp(-q * 45)) * g).astype(np.float32)


def lidring(g=0.6, seed=0):
    """the silver lid lifted off the platter: a long metal shimmer"""
    q = ex(1.6)
    s = sum(np.sin(2 * np.pi * f0 * q + seed) * np.exp(-q * d0) for f0, d0 in ((1240, 2.2), (1873, 3.0), (2610, 4.1), (3390, 5.5), (707, 1.8)))
    return (s * 0.25 * np.minimum(1, q / 0.01) * g).astype(np.float32)


def hum(sec, g=0.06):
    """the fridge motor"""
    q = ex(sec)
    return ((np.sin(2 * np.pi * 60 * q) + 0.5 * np.sin(2 * np.pi * 120 * q) + 0.2 * np.sin(2 * np.pi * 180 * q)) * np.minimum(1, q / 0.3) * np.minimum(1, (q[-1] - q) / 0.3) * g).astype(np.float32)


def fridgeopen(g=0.7):
    """the seal peels open, the light buzzes on"""
    q = ex(0.5)
    peel = bp(nz(0.5, 1620), 200, 3000) * np.exp(-q * 18) * 0.6
    thunk = np.sin(2 * np.pi * (110 - 40 * q) * q) * np.exp(-q * 20)
    return ((peel + thunk) * g).astype(np.float32)


def wrap(sec=0.5, g=0.5, seed=0):
    """plastic wrap pulled over a pie"""
    q = ex(sec)
    r = np.random.default_rng(1630 + seed)
    gate = np.repeat(r.uniform(0.2, 1.0, len(q) // 220 + 1), 220)[:len(q)]
    return (bp(nz(sec, 1630 + seed)[:len(q)], 1500, 12000) * gate * np.sin(np.pi * q / q[-1]) * g).astype(np.float32)


def beep(g=0.25):
    q = ex(0.09)
    return (np.sign(np.sin(2 * np.pi * 2350 * q)) * np.minimum(1, (q[-1] - q) / 0.01) * g).astype(np.float32)


def chair(sec=0.5, g=0.5, seed=0):
    """a chair pulled out on a wooden floor"""
    q = ex(sec)
    f = 140 + 60 * np.sin(2 * np.pi * 3 * q)
    ph = np.cumsum(f) / SR
    saw = 2 * (ph % 1) - 1
    return ((bp(saw.astype(np.float32), 100, 1800) * 0.5 + bp(nz(sec, 1640 + seed)[:len(q)], 300, 2500) * 0.3) * np.sin(np.pi * q / q[-1]) * g).astype(np.float32)


def squelch(g=0.5, seed=0):
    """wet eyeballs rolling round on a silver platter"""
    q = ex(0.25)
    f = 300 + 500 * np.exp(-q * 20)
    return ((np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-q * 18) * 0.6 + bp(nz(0.25, 1650 + seed), 400, 3000) * np.exp(-q * 25) * 0.4) * g).astype(np.float32)


def bite(g=0.5, seed=0):
    """a bite of pie crust"""
    q = ex(0.2)
    return (bp(nz(0.2, 1660 + seed), 800, 7000) * (np.random.default_rng(seed).random(len(q)) > 0.4) * np.exp(-q * 22) * g).astype(np.float32)


# ---------------- the story in sound ----------------
w = word
EYE0 = 0.42                      # the lid peeks up in frame 1
LEFT = w("rule", 7) - 0.03       # "leftovers": punch in
MID = w("rule", 9) - 0.03        # "midnight"
PULL = w("stakes", 3) - 0.04     # "somebody": its glove pulls the pie to its place
FAM = [w("five", 1) + 0.05 + 0.13 * j for j in range(4)]       # 1 2 3 4 over the family
BUT = w("five", 4) - 0.05        # "But": the table from above
PL = [BUT + 0.12 + (w("five", 8) - BUT - 0.12) * j / 4 for j in range(5)]  # five plates laid one by one, the 5th on "five"
FIVE = PL[4]
NOB = w("nobody", 4) - 0.03      # "fifth": the empty chair
FORIT = w("forit", 4) - 0.03     # "it.": Mom's note
CLK = w("night", 3) - 0.03       # "minute": 12:00 -> 12:01
HUNG = w("night", 6) - 0.04      # "I got hungry": the kitchen, the fridge open
SLICE = w("slice", 2) - 0.03     # "slice": one slice lifted out
FORK = w("fork", 4) - 0.02       # "fork"
TAPS = [FORK + 0.25 + 0.32 * j for j in range(5)]
SIT = w("sitting", 6) - 0.03     # "fifth"
TALL = w("taller", 4) - 0.03     # "fridge"
SHORT = w("short", 5) - 0.03     # "short"
NOEYE = w("eyes", 6) - 0.03      # "eyes."
LIFT = T["lid"] + 0.05           # the glove lifts the lid
LOOK = w("lid", 4) - 0.02        # "lid.": every eye looks at us
BLACK = END["HUSS"] - 0.02
SETP = w("place", 2) - 0.03      # "place": the sixth plate slides in
SIX = [T["six"] + 0.10 + 0.13 * j for j in range(6)]
IT = w("mine", 2) - 0.03         # "it."
ME = w("mine", 6) - 0.03         # "me."
EC = T["END"] + 0.15             # end card

beat(0.0, T["five"] - 0.02, 1.0, box=False)
tune(0.02, T["five"] - 0.08, 0.30)
add(mus, lidring(0.35, 1), EYE0 - 0.02)
add(mus, whoosh(0.18, 0.4, 3), LEFT - 0.08)
hit(LEFT, 0.6)
add(mus, mbox(1174.66, 3.0), MID, 0.35)
add(mus, clatter(0.5, 1), PULL)
add(mus, scrape(0.4, 0.35, 2), PULL - 0.05)
# four of us, five plates
beat(T["five"] - 0.02, T["night"] - 0.05, 0.85, sparse=True, box=False)
tune(T["five"], T["night"] - 0.1, 0.22, start=32)
for j, t_ in enumerate(FAM):
    pop(t_, 440 * 2 ** (j / 12), 0.45)
for j, t_ in enumerate(PL):
    add(mus, clatter(0.55 if j < 4 else 0.8, 10 + j), t_)
    pop(t_ + 0.02, 523 * 2 ** (j / 12), 0.35)
hit(FIVE, 0.9)
add(mus, mbox(277.18, 2.2), FIVE + 0.02, 0.55)
add(mus, chair(0.5, 0.35, 1), NOB - 0.3)
add(mus, mbox(233.08, 2.0), NOB, 0.45)
add(mus, wrap(0.5, 0.5, 1), T["forit"] + 0.05)
add(mus, fridgeopen(0.6), T["forit"] + 0.6)
hit(FORIT, 0.6)
# last night, 12:01
recstop(T["night"] - 0.02, 0.5)
drone(T["night"], T["dont"], 46, 0.13)
add(mus, hum(T["fork"] - T["night"], 0.05), T["night"])
add(mus, beep(0.22), CLK)
add(mus, fridgeopen(0.8), HUNG)
add(mus, crinkle(0.25, 0.4, 3), SLICE - 0.1)
add(mus, bite(0.5, 1), T["slice"] + 0.9)
for j, t_ in enumerate(B1):
    add(mus, k808, t_, 0.55)
    add(mus, squelch(0.3, j), t_ + 0.1)
# the fork
for j, t_ in enumerate(TAPS):
    add(mus, tink(0.55 - 0.05 * j, 3100, j), t_)
add(mus, chair(0.6, 0.4, 2), SIT - 0.4)
hit(SIT, 0.6)
ticks(SIT, T["dont"] - 0.05, 0.09)
add(mus, whoosh(0.4, 0.3, 7), TALL - 0.4)
hit(TALL, 0.7)
add(mus, mbox(233.08, 2.0), SHORT, 0.55)
hit(SHORT, 0.6)
# don't let it see you / it doesn't even have eyes / the lid
tune(T["dont"], T["HUSS"] - 0.05, 0.12, s16 * 2.4, 0.965, 2.4, False)
add(mus, swell(1.2, 0.25), T["HUSS"] - 1.2)
add(mus, lidring(0.8, 2), LIFT)
add(mus, squelch(0.6, 9), LOOK)
hit(LOOK, 0.9)
for t_ in HUSS:
    add(mus, k808, t_, 0.30)
    add(mus, squelch(0.4, int(t_ * 10)), t_)
add(mus, clatter(1.2, 40), BLACK)
add(mus, lidring(0.9, 3), BLACK + 0.02)
# it didn't eat me; it set a place for me
add(mus, chair(0.6, 0.5, 3), T["didnt"] + 0.3)
add(mus, scrape(0.4, 0.4, 5), SETP - 0.3)
add(mus, clatter(0.8, 50), SETP + 0.1)
add(mus, tink(0.35, 2600, 9), SETP + 0.35)
# now six plates
beat(T["six"] - 0.02, T["M"] - 0.05, 0.9, box=False)
tune(T["six"], T["M"] - 0.10, 0.26, s16 * 1.15, start=0)
for j, t_ in enumerate(SIX):
    add(mus, clatter(0.4, 60 + j), t_)
    pop(t_ + 0.02, 392 * 2 ** (j / 12), 0.4 if j < 5 else 0.6)
hit(IT, 0.5)
hit(ME, 0.9)
add(mus, mbox(233.08, 1.8), ME + 0.02, 0.6)
for j in range(4):
    add(mus, jingle, T["M"] + 0.06 * j, 0.4)
recstop(T["END"] + 0.02, 0.6)
hit(EC, 1.0)
add(mus, mbox(277.18, 2.4), EC + 0.02, 0.5)
add(mus, lidring(0.5, 4), EC + 0.6)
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
        show.run(sys.argv, {k: G[k] for k in ("T", "END", "HUSS", "B1", "W2", "TOTAL", "D", "mouth", "HERE", "word", "SR", "EYE0", "LEFT", "MID", "PULL", "FAM",
                                              "BUT", "PL", "FIVE", "NOB", "FORIT", "CLK", "HUNG", "SLICE", "FORK", "TAPS", "SIT", "TALL", "SHORT", "NOEYE",
                                              "LIFT", "LOOK", "BLACK", "SETP", "SIX", "IT", "ME", "EC")} | {"mmouth": mmouth})
