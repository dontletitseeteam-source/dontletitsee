"""NIGHT SHIFT — sound mix for one part:  python mix.py <part>

Assembles the re-spaced voiceover from p<part>/timeline.json, lays every SFX
cue on the key times exported by render.js (p<part>/keys.json), rides the
underscore and room tone (ducked under the voice), and writes
p<part>/out/mix.wav at -14 LUFS.
"""
import json, subprocess, pathlib, sys, wave
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
PART = int(sys.argv[1]) if len(sys.argv) > 1 else 1
PD = ROOT / f"p{PART}"
A = ROOT / "audio"          # shared SFX + scores
SR = 48000
T = json.load(open(PD / "timeline.json"))
K = json.load(open(PD / "keys.json"))
DUR = T["duration"]
N = int(DUR * SR) + SR
OUT = PD / "out"; OUT.mkdir(exist_ok=True)


def load(path, filt=None, mono=False):
    path = pathlib.Path(path)
    if not path.is_absolute(): path = A / path
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)]
    if filt: cmd += ["-af", filt]
    cmd += ["-f", "f32le", "-ac", "1" if mono else "2", "-ar", str(SR), "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
    return x.copy() if mono else x.reshape(-1, 2).copy()


def db(g): return 10 ** (g / 20)


def fade(x, fi=0.005, fo=0.02):
    a = int(fi * SR); b = int(fo * SR)
    if a: x[:a] *= np.linspace(0, 1, a)[:, None]
    if b: x[-b:] *= np.linspace(1, 0, b)[:, None]
    return x


sfx = np.zeros((N, 2), np.float32)


def place(x, t, gain=0.0, fi=0.003, fo=0.03, maxlen=None, buf=None):
    buf = sfx if buf is None else buf
    x = x.copy()
    if maxlen: x = x[: max(1, int(maxlen * SR))]
    x = fade(x, fi, min(fo, len(x) / SR / 2)) * db(gain)
    i = int(round(t * SR))
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x))
    if j > i: buf[i:j] += x[: j - i]


def wwav(path, data, ch):
    d = np.clip(data, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((d * 32767).astype(np.int16).tobytes())


def automation(points):
    ts = np.array([p[0] for p in points]); gs = np.array([p[1] for p in points])
    return db(np.interp(np.arange(N) / SR, ts, gs)).astype(np.float32)[:, None]


def bed(name, filt=None):
    x = load(name, filt)
    return np.tile(x, (int(np.ceil(N / len(x))) + 1, 1))[:N]


def peak_time(x):
    return float(np.argmax(np.abs(x).max(1))) / SR


# ---------------- voice ----------------
NOVOICE = T.get("novoice", False) or not (PD / "audio" / "vo_fast.wav").exists()
if NOVOICE:
    vo = np.zeros(N, np.float32); vo2 = np.stack([vo, vo], 1); duck = np.zeros(N, np.float32); duck_gain = np.ones((N, 1), np.float32)
else:
    vo_src = load(PD / "audio" / "vo_fast.wav", "highpass=f=75,lowpass=f=15000", mono=True)
    vo = np.zeros(N, np.float32)
    for L in T["lines"]:
        a, b = int(L["src_start"] * SR), int(L["src_end"] * SR)
        seg = vo_src[a:b].copy()
        f = int(0.006 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f * 3:] *= np.linspace(1, 0, f * 3)
        i = int(L["start"] * SR); vo[i:i + len(seg)] += seg
    wwav(OUT / "vo_edit_raw.wav", vo, 1)
    proc = subprocess.run(["ffmpeg", "-v", "error", "-i", str(OUT / "vo_edit_raw.wav"), "-af",
                           "acompressor=threshold=-24dB:ratio=3:attack=8:release=120:makeup=2,"
                           "equalizer=f=180:t=q:w=1:g=2,equalizer=f=3500:t=q:w=1.2:g=2.5,"
                           "loudnorm=I=-17:TP=-2:LRA=9",
                           "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True)
    vo = np.frombuffer(proc.stdout, np.float32).copy()
    vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
    vo2 = np.stack([vo, vo], 1)
    env = np.convolve(np.abs(vo), np.ones(int(0.03 * SR)) / int(0.03 * SR), mode="same")
    step = 480; e_ds = env[::step]; out = np.zeros_like(e_ds); cur = 0
    for i, v in enumerate(e_ds):
        cur = v if v > cur else cur * 0.93; out[i] = cur
    duck = np.clip(np.interp(np.arange(N), np.arange(len(out)) * step, out) / 0.05, 0, 1)
    duck_gain = db(-6 * duck).astype(np.float32)[:, None]

# ---------------- shared sounds ----------------
ding = load("ding.mp3"); ding_far = load("ding.mp3", "lowpass=f=1800,aecho=0.8:0.6:90|170:0.35|0.2")
boom = load("boom.mp3"); door_open = load("door_open.mp3"); slam = load("door_slam.mp3")
buzz = load("buzz.mp3"); tick = load("tick.mp3"); shutter = load("shutter.mp3"); stinger = load("stinger.mp3")
riser = load("riser.mp3"); motor = load("motor.mp3"); motor_down = load("motor.mp3", "areverse,lowpass=f=900")
heartbeat = load("heartbeat.mp3"); whisper = load("whisper.mp3")
tick_soft = load("tick.mp3", "lowpass=f=2500,volume=0.6")


def noise_burst(dur, lo, hi, seed=0, attack=0.01):
    """filtered noise burst (page flick / paper)"""
    rng = np.random.default_rng(seed)
    n = int(dur * SR); x = rng.standard_normal(n).astype(np.float32)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); X[(f < lo) | (f > hi)] = 0
    x = np.fft.irfft(X, n).astype(np.float32)
    env = np.minimum(1, np.arange(n) / (attack * SR)) * np.exp(-np.linspace(0, 6, n))
    x = x * env; x /= (np.abs(x).max() + 1e-9)
    return np.stack([x, x], 1)


def part1():
    """NIGHT SHIFT Ep.1 — the all-night pharmacy."""
    lights_off = load("lights_off.mp3"); door = load("door_open.mp3", "lowpass=f=2500")
    breath = load("whisper.mp3", "lowpass=f=900,asetrate=48000*0.8,aresample=48000")
    paper = noise_burst(0.6, 800, 5000, 41, 0.03) * 0.5
    slide = noise_burst(0.9, 600, 4000, 43, 0.15) * 0.45
    pen = noise_burst(0.5, 1500, 6000, 31, 0.02) * 0.4
    frost = noise_burst(1.6, 3000, 12000, 77, 0.4) * 0.35
    pills = noise_burst(0.12, 2500, 9000, 13, 0.002) * 0.5
    drip = load("tick.mp3", "lowpass=f=1800,asetrate=48000*0.7,aresample=48000")
    m1 = np.pad(load("music_p3.mp3"), ((0, N), (0, 0)))[:N] * automation([
        (0, -16), (K["feet"], -15), (K["me"], -19), (K["r1"], -18), (K["sorry"], -16), (K["slip"], -15),
        (K["diedW"], -11), (K["rule2"], -16), (K["frostW"], -13), (K["pills"], -15), (K["whyW"], -11),
        (K["lean"], -15), (K["dieW"], -40), (K["goneW"], -16), (K["earlyW"], -12), (K["tray"], -15), (K["nameW"], -10),
        (K["choice"], -15), (DUR - 1.2, -15), (DUR, -40)])
    hum = bed("hum.mp3", "highpass=f=200,lowpass=f=3000") * automation([(0, -22), (K["dieW"], -22), (K["dieW"] + 0.1, -60), (K["goneW"] - 0.25, -60), (K["goneW"], -20), (DUR, -24)])
    place(boom, 0.05, -13, fo=0.8, maxlen=2.0)
    place(stinger, 0.0, -15, fo=0.5, maxlen=1.2)
    for i in range(6): place(drip, 0.6 + i * 0.62, -20, maxlen=0.2)
    place(stinger, K["toeW"] - 0.03, -11, fo=0.5, maxlen=1.2); place(boom, K["toeW"], -11, fo=0.6, maxlen=1.6)
    place(ding_far, K["me"] + 0.1, -18, fo=0.6, maxlen=1.6)
    place(paper, K["lastW"] - 0.1, -13)
    for k in ("r1", "r2", "r3"): place(tick, K[k] + 0.02, -13)
    place(boom, K["neverW"], -14, fo=0.6, maxlen=1.6)
    place(breath, K["sorry"] + 0.1, -15, fi=0.2, fo=0.5, maxlen=1.8)
    place(pen, K["leftW"] - 0.2, -14)
    place(slide, K["slidesW"] - 0.05, -12)
    place(frost, K["freezeW"] - 0.2, -15, fi=0.3, fo=0.6)
    place(pen, K["thomasW"] - 0.1, -14)
    place(paper, K["paper"] + 0.05, -13)
    place(riser, K["diedW"] - 0.06 - len(riser) / SR, -21, fi=1.2, fo=0.004)
    place(stinger, K["diedW"] - 0.03, -10, fo=0.5, maxlen=1.4); place(boom, K["diedW"], -9, fo=0.6, maxlen=2.0)
    place(heartbeat, K["askW"], -14, fi=0.1, fo=0.4, maxlen=K["frostW"] - K["askW"])
    place(boom, K["moveW"], -13, fo=0.6, maxlen=1.6)
    place(frost * 1.4, K["frostW"] - 0.1, -12, fi=0.2, fo=0.8)
    for i in range(14): place(pills, K["pills"] + 0.15 + i * 0.17 + (i % 3) * 0.02, -16 + (i % 2) * 2)
    place(heartbeat, K["shakeW"] - 0.3, -12, fi=0.1, fo=0.3, maxlen=K["ask"] - K["shakeW"] + 0.6)
    place(riser, K["whyW"] - 0.06 - len(riser) / SR, -19, fi=1.5, fo=0.004)
    place(stinger, K["whyW"] - 0.03, -10, fo=0.5, maxlen=1.4)
    place(buzz, K["coldQ"] + 0.1, -16, maxlen=0.8, fo=0.3)
    place(breath, K["lean"] + 0.2, -12, fi=0.2, fo=0.5, maxlen=2.2)
    place(frost, K["keepW"] - 0.2, -14, fi=0.3, fo=0.6)
    place(stinger, K["downW"] - 0.03, -9, fo=0.5, maxlen=1.4); place(boom, K["downW"], -8, fo=0.6, maxlen=2.2)
    place(lights_off, K["dieW"] - 0.05, -10, maxlen=1.2, fo=0.3)
    place(buzz, K["goneW"] - 0.28, -14, maxlen=0.6, fo=0.2)
    place(door, K["goneW"] + 0.2, -16, fo=0.6, maxlen=1.6)
    place(paper, K["sig"] + 0.05, -14)
    place(stinger, K["earlyW"] - 0.03, -11, fo=0.5, maxlen=1.2); place(boom, K["earlyW"], -10, fo=0.6, maxlen=1.8)
    place(paper, K["tomW"] - 0.1, -14)
    place(riser, K["nameW"] - 0.06 - len(riser) / SR, -18, fi=1.5, fo=0.004)
    place(stinger, K["nameW"] - 0.03, -8, fo=0.5, maxlen=1.4); place(boom, K["nameW"], -7, fo=0.8, maxlen=2.4)
    place(boom, K["choice"] - 0.1, -17, fo=0.8, maxlen=2.5)
    place(tick, K["optA"], -12); place(tick, K["optB"], -12)
    place(tick, K["ctaA"], -14); place(tick, K["ctaB"], -14)
    return m1, hum


def part2():
    """NIGHT SHIFT Ep.2 — the sleeper train."""
    lights_off = load("lights_off.mp3")
    breath = load("whisper.mp3", "lowpass=f=900,asetrate=48000*0.8,aresample=48000")
    paper = noise_burst(0.6, 800, 5000, 41, 0.03) * 0.5
    pen = noise_burst(0.5, 1500, 6000, 31, 0.02) * 0.4
    click = noise_burst(0.05, 2500, 9000, 13, 0.001) * 0.7
    clack = noise_burst(0.12, 80, 900, 5, 0.002)
    # the train: low rumble bed + rail clacks (two per 1.1 s), muffled in the night, sharp in the tunnel
    rng = np.random.default_rng(9); x = rng.standard_normal(N).astype(np.float32)
    X_ = np.fft.rfft(x); f = np.fft.rfftfreq(N, 1 / SR); X_[(f < 30) | (f > 240)] = 0
    x = np.fft.irfft(X_, N).astype(np.float32); x /= (np.abs(x).max() + 1e-9)
    x *= (0.85 + 0.15 * np.sin(np.arange(N) / SR * 2 * np.pi * 0.9)).astype(np.float32)
    rb = np.stack([x, x], 1) * db(-14)
    t0 = 0.3
    while t0 < DUR:
        place(clack, t0, -16, buf=rb); place(clack, t0 + 0.16, -19, buf=rb); t0 += 1.1
    rb = rb * automation([(0, 0), (K["rule2"], 0), (K["rule2"] + 0.6, -3), (K["tunnelW"] - 0.3, -3), (K["tunnelW"], 3),
                          (K["dieW"], 3), (K["backW"], 0), (K["choice"], -2), (DUR - 1, -2), (DUR, -40)])
    m1 = np.pad(load("music_p3.mp3"), ((0, N), (0, 0)))[:N] * automation([
        (0, -16), (K["arms"], -15), (K["me"], -19), (K["r1"], -18), (K["last"], -16), (K["station"], -16),
        (K["s73W"], -11), (K["chart"], -16), (K["rule2"], -16), (K["above"], -14), (K["n73W"], -11), (K["rule3"], -15),
        (K["upW"], -11), (K["man"], -12), (K["smile"], -13), (K["dieW"], -40), (K["backW"], -16), (K["chart2"], -15),
        (K["nameW"], -11), (K["sittingW"], -10), (K["choice"], -15), (DUR - 1.2, -15), (DUR, -40)])
    place(boom, 0.05, -13, fo=0.8, maxlen=2.0)
    place(stinger, 0.0, -15, fo=0.5, maxlen=1.2)
    for i in range(9): place(click, K["youW"] + i * 0.06, -10)
    place(stinger, K["c73W"] - 0.03, -11, fo=0.5, maxlen=1.2); place(boom, K["c73W"], -11, fo=0.6, maxlen=1.6)
    place(breath, K["arms"] + 0.1, -14, fi=0.2, fo=0.5, maxlen=1.8)
    place(boom, K["armsW"], -14, fo=0.6, maxlen=1.6)
    place(ding_far, K["me"] + 0.1, -18, fo=0.6, maxlen=1.6)
    place(paper, K["lastW"] - 0.1, -13)
    for k in ("r1", "r2", "r3"): place(tick, K[k] + 0.02, -13)
    place(boom, K["neverW"], -14, fo=0.6, maxlen=1.6)
    place(pen, K["noW"] - 0.6, -14); place(breath, K["last"] + 0.1, -15, fi=0.2, fo=0.5, maxlen=1.8)
    place(load("buzz.mp3", "lowpass=f=1200"), K["station"], -18, maxlen=1.2, fo=0.4)
    for i in range(33): place(click, K["countW"] + i * 0.03, -12)
    place(riser, K["s73W"] - 0.06 - len(riser) / SR, -21, fi=1.2, fo=0.004)
    place(stinger, K["s73W"] - 0.03, -10, fo=0.5, maxlen=1.4); place(boom, K["s73W"], -9, fo=0.6, maxlen=2.0)
    place(paper, K["chart"] + 0.05, -13)
    place(lights_off, K["rule2"] + 0.05, -18, maxlen=0.8, fo=0.3)
    place(heartbeat, K["rule2"] + 0.4, -15, fi=0.1, fo=0.4, maxlen=K["above"] - K["rule2"])
    place(breath, K["aboveW"], -12, fi=0.2, fo=0.5, maxlen=2.2)
    place(click, K["n71"], -6); place(click, K["n72"], -6); place(click, K["n73W"], -4)
    place(riser, K["n73W"] - 0.06 - len(riser) / SR, -19, fi=1.5, fo=0.004)
    place(stinger, K["n73W"] - 0.03, -10, fo=0.5, maxlen=1.4); place(boom, K["n73W"], -9, fo=0.6, maxlen=2.0)
    place(heartbeat, K["rule3"], -13, fi=0.1, fo=0.3, maxlen=K["man"] - K["rule3"])
    place(riser, K["upW"] - 0.06 - len(riser) / SR, -18, fi=1.5, fo=0.004)
    place(stinger, K["upW"] - 0.03, -9, fo=0.5, maxlen=1.4); place(boom, K["upW"], -8, fo=0.8, maxlen=2.2)
    place(load("stretch.mp3"), K["hangsW"], -15, fo=0.5, maxlen=1.6)
    place(breath, K["face"] + 0.1, -13, fi=0.2, fo=0.5, maxlen=2.0)
    place(load("smile_stinger.mp3"), K["smilesW"] - 0.05, -10, fo=0.5, maxlen=1.6)
    place(stinger, K["yourselfW"] - 0.03, -9, fo=0.5, maxlen=1.4); place(boom, K["yourselfW"], -8, fo=0.8, maxlen=2.2)
    place(lights_off, K["dieW"] - 0.05, -10, maxlen=1.2, fo=0.3)
    place(buzz, K["backW"] - 0.2, -14, maxlen=0.6, fo=0.2)
    place(boom, K["goneW"], -14, fo=0.6, maxlen=1.6)
    place(pen, K["lineW"] - 0.2, -13); place(pen, K["b73W"] - 0.1, -13)
    place(stinger, K["nameW"] - 0.03, -10, fo=0.5, maxlen=1.2); place(boom, K["nameW"], -10, fo=0.6, maxlen=1.8)
    place(riser, K["sittingW"] - 0.06 - len(riser) / SR, -18, fi=1.5, fo=0.004)
    place(stinger, K["sittingW"] - 0.03, -8, fo=0.5, maxlen=1.4); place(boom, K["sittingW"], -7, fo=0.8, maxlen=2.4)
    place(boom, K["choice"] - 0.1, -17, fo=0.8, maxlen=2.5)
    place(tick, K["optA"], -12); place(tick, K["optB"], -12)
    place(tick, K["ctaA"], -14); place(tick, K["ctaB"], -14)
    return m1, rb


def part3():
    """NIGHT SHIFT Ep.3 — the last delivery (seven fingers behind the door chain)."""
    lights_off = load("lights_off.mp3"); slam = load("door_slam_wood.mp3"); creak = load("door_creak.mp3")
    breath = load("whisper.mp3", "lowpass=f=900,asetrate=48000*0.8,aresample=48000")
    sent = load("sent.mp3"); button = load("button.mp3")
    rattle = noise_burst(0.35, 1800, 9000, 21, 0.002) * 0.6       # chain links
    bagr = noise_burst(0.5, 700, 5000, 23, 0.02) * 0.5             # paper bag rustle
    pop = noise_burst(0.06, 2000, 8000, 11, 0.001) * 0.7           # count pops
    # the night street: wind + far traffic (synth), hum loop very low
    rng = np.random.default_rng(3); x = rng.standard_normal(N).astype(np.float32)
    X_ = np.fft.rfft(x); f = np.fft.rfftfreq(N, 1 / SR); X_[(f < 60) | (f > 700)] = 0
    x = np.fft.irfft(X_, N).astype(np.float32); x /= (np.abs(x).max() + 1e-9)
    x *= (0.7 + 0.3 * np.sin(np.arange(N) / SR * 2 * np.pi * 0.07)).astype(np.float32)
    rb = np.stack([x, x], 1) * db(-16) + bed("hum.mp3", "lowpass=f=400") * db(-24)
    rb = rb * automation([(0, 0), (K["msgW"], -4), (K["order"], -4), (K["house"], 0), (K["outW"], 0), (K["outW"] + 0.1, -6),
                          (K["choice"], -4), (DUR - 1, -4), (DUR, -40)])
    # score: music_p2 looped with a 2 s crossfade (episode is longer than the 60 s cue)
    mu = load("music_p2.mp3"); xf = int(2 * SR)
    ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    loop = np.pad(loop, ((0, max(0, N - len(loop))), (0, 0)))[:N]
    m1 = loop * automation([
        (0, -16), (K["seven"], -14), (K["me"], -19), (K["r1"], -18), (K["last"], -16), (K["order"], -16),
        (K["yestW"], -13), (K["house"], -16), (K["whisper"], -15), (K["hand"], -14), (K["knucklesW"], -12),
        (K["rule3"], -15), (K["n7"], -10), (K["face"], -12), (K["smilingW"], -10), (K["take"], -14), (K["shutsW"], -12),
        (K["outW"], -40), (K["buzz"], -18), (K["phone21W"], -11), (K["tmr"], -14), (K["yoursW"], -10),
        (K["choice"], -15), (DUR - 1.2, -15), (DUR, -40)])
    place(boom, 0.05, -13, fo=0.8, maxlen=2.0)
    place(stinger, 0.0, -15, fo=0.5, maxlen=1.2)
    place(rattle, K["chainW"] - 0.05, -12)
    place(load("stretch.mp3"), K["handW"], -17, fo=0.4, maxlen=1.4)
    place(stinger, K["sevenW"] - 0.03, -11, fo=0.5, maxlen=1.2); place(boom, K["sevenW"], -11, fo=0.6, maxlen=1.6)
    place(breath, K["seven"] + 0.1, -15, fi=0.2, fo=0.5, maxlen=1.6)
    place(motor, K["me"], -24, fi=0.3, fo=0.6, maxlen=2.0)
    place(sent, K["msgW"] - 0.05, -14)
    for k in ("r1", "r2", "r3"): place(tick, K[k] + 0.02, -13)
    place(breath, K["last"] + 0.1, -15, fi=0.2, fo=0.5, maxlen=1.8)
    place(stinger, K["notW"] - 0.03, -12, fo=0.5, maxlen=1.2); place(boom, K["notW"], -13, fo=0.6, maxlen=1.6)
    place(ding, K["order"] + 0.02, -12, fo=0.4, maxlen=1.0)
    place(button, K["acceptW"], -10)
    place(riser, K["yestW"] - 0.06 - len(riser) / SR, -22, fi=1.2, fo=0.004)
    place(boom, K["yestW"], -12, fo=0.6, maxlen=1.8)
    place(load("buzz.mp3", "lowpass=f=1500"), K["litW"] - 0.1, -18, maxlen=0.8, fo=0.3)
    place(creak, K["opensW"] - 0.1, -12, fo=0.4, maxlen=1.6)
    place(rattle, K["chain10W"], -9); place(boom, K["chain10W"], -14, fo=0.6, maxlen=1.6)
    place(bagr, K["stepW"] - 0.25, -12)
    place(breath, K["whisperW"] - 0.1, -10, fi=0.1, fo=0.5, maxlen=2.4)
    place(heartbeat, K["whisper"] + 0.3, -15, fi=0.1, fo=0.4, maxlen=K["hand"] - K["whisper"])
    place(bagr, K["liftW"], -13); place(rattle, K["chain13W"], -11)
    place(load("stretch.mp3"), K["slidesW"] - 0.2, -12, fo=0.5, maxlen=1.8)
    place(stinger, K["greyW"] - 0.03, -12, fo=0.5, maxlen=1.2); place(boom, K["knucklesW"], -12, fo=0.6, maxlen=1.6)
    place(heartbeat, K["rule3"], -13, fi=0.1, fo=0.3, maxlen=K["face"] - K["rule3"])
    for i in range(4): place(pop, K["countW"] + 0.2 + i * 0.15, -12)
    place(pop, K["n5"], -8); place(pop, K["n6"], -6)
    place(riser, K["n7"] - 0.06 - len(riser) / SR, -19, fi=1.5, fo=0.004)
    place(stinger, K["n7"] - 0.03, -9, fo=0.5, maxlen=1.4); place(boom, K["n7"], -8, fo=0.8, maxlen=2.2)
    place(rattle, K["faceW"], -12); place(breath, K["face"] + 0.1, -12, fi=0.2, fo=0.5, maxlen=2.0)
    place(load("smile_stinger.mp3"), K["smilingW"] - 0.05, -9, fo=0.5, maxlen=1.6)
    place(bagr, K["takeW"], -11)
    place(stinger, K["seeW"] - 0.03, -11, fo=0.5, maxlen=1.2)
    place(slam, K["shutsW"] - 0.05, -7, fo=0.4, maxlen=1.6); place(boom, K["shutsW"], -10, fo=0.6, maxlen=1.8)
    place(lights_off, K["outW"] - 0.05, -10, maxlen=1.2, fo=0.3)
    vib = noise_burst(0.5, 60, 220, 17, 0.01) * 0.9
    place(vib, K["buzzW"] - 0.1, -8); place(vib, K["buzzW"] + 0.35, -10)
    place(ding, K["deliveredW"], -14, fo=0.4, maxlen=1.0)
    place(riser, K["phone21W"] - 0.06 - len(riser) / SR, -19, fi=1.5, fo=0.004)
    place(stinger, K["phone21W"] - 0.03, -9, fo=0.5, maxlen=1.4); place(boom, K["phone21W"], -9, fo=0.8, maxlen=2.0)
    place(breath, K["tmr"] + 0.1, -13, fi=0.2, fo=0.5, maxlen=2.0)
    place(stinger, K["yoursW"] - 0.03, -8, fo=0.5, maxlen=1.4); place(boom, K["yoursW"], -7, fo=0.8, maxlen=2.4)
    place(boom, K["choice"] - 0.1, -17, fo=0.8, maxlen=2.5)
    place(tick, K["optA"], -12); place(tick, K["optB"], -12)
    place(tick, K["ctaA"], -14); place(tick, K["ctaB"], -14)
    return m1, rb


def part4():
    """NIGHT SHIFT Ep.4 — the petrol pump (the white car whose passengers all face backwards)."""
    lights_off = load("lights_off.mp3"); slam = load("door_slam.mp3")
    breath = load("whisper.mp3", "lowpass=f=900,asetrate=48000*0.8,aresample=48000")
    button = load("button.mp3")
    clunk = noise_burst(0.12, 300, 3000, 31, 0.001) * 0.9           # nozzle clunk / pump click
    pour = noise_burst(1.0, 400, 3500, 33, 0.05) * 0.35               # fuel pouring (looped under the meter)
    # the highway at night: low wind + canopy hum (synth) + hum loop very low
    rng = np.random.default_rng(4); x = rng.standard_normal(N).astype(np.float32)
    X_ = np.fft.rfft(x); f = np.fft.rfftfreq(N, 1 / SR); X_[(f < 50) | (f > 600)] = 0
    x = np.fft.irfft(X_, N).astype(np.float32); x /= (np.abs(x).max() + 1e-9)
    x *= (0.7 + 0.3 * np.sin(np.arange(N) / SR * 2 * np.pi * 0.05)).astype(np.float32)
    tone = (0.5 * np.sin(np.arange(N) / SR * 2 * np.pi * 100) + 0.25 * np.sin(np.arange(N) / SR * 2 * np.pi * 200)).astype(np.float32)
    rb = np.stack([x, x], 1) * db(-16) + np.stack([tone, tone], 1) * db(-40) + bed("hum.mp3", "lowpass=f=400") * db(-24)
    rb = rb * automation([(0, 0), (K["noteW"], -4), (K["fill"], 0), (K["faces"], -2), (K["full"], -2), (K["choice"], -4), (DUR - 1, -4), (DUR, -40)])
    mu = load("music_p2.mp3"); xf = int(2 * SR)
    ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    loop = np.pad(loop, ((0, max(0, N - len(loop))), (0, 0)))[:N]
    m1 = loop * automation([
        (0, -16), (K["back"], -14), (K["me"], -19), (K["r1"], -18), (K["last"], -16), (K["fill"], -16),
        (K["l80"], -13), (K["stare"], -15), (K["rule2"], -15), (K["faceW"], -11), (K["middle"], -13),
        (K["mouths"], -16), (K["rule3"], -15), (K["plateW"], -12), (K["numberW"], -10), (K["full"], -15),
        (K["empty"], -13), (K["goneW"], -11), (K["newline"], -15), (K["backW"], -10),
        (K["choice"], -15), (DUR - 1.2, -15), (DUR, -40)])
    place(boom, 0.05, -13, fo=0.8, maxlen=2.0)
    place(stinger, 0.0, -15, fo=0.5, maxlen=1.2)
    place(motor, 0.0, -18, fi=0.05, fo=0.8, maxlen=K["inW"] + 0.6)
    place(stinger, K["driverW"] - 0.03, -12, fo=0.5, maxlen=1.2)
    place(stinger, K["backwardsW"] - 0.03, -11, fo=0.5, maxlen=1.2); place(boom, K["backwardsW"], -11, fo=0.6, maxlen=1.6)
    place(breath, K["back"] + 0.1, -15, fi=0.2, fo=0.5, maxlen=1.6)
    place(load("shutter.mp3"), K["noteW"] - 0.05, -16)
    for k in ("r1", "r2", "r3"): place(tick, K[k] + 0.02, -13)
    place(breath, K["last"] + 0.1, -15, fi=0.2, fo=0.5, maxlen=1.8)
    place(stinger, K["meW"] - 0.03, -12, fo=0.5, maxlen=1.2); place(boom, K["meW"], -13, fo=0.6, maxlen=1.6)
    place(clunk, K["fillW"], -10)
    tpour = K["fillW"] + 0.1
    while tpour < K["stare"] - 0.3:
        place(pour, tpour, -17, fi=0.1, fo=0.1); tpour += 0.9
    for i in range(int((K["stare"] - K["meterW"]) / 0.12)): place(tick, K["meterW"] + i * 0.12, -24, maxlen=0.05)
    place(riser, K["l80"] - 0.06 - len(riser) / SR, -21, fi=1.2, fo=0.004)
    place(boom, K["l80"], -12, fo=0.6, maxlen=1.8)
    place(breath, K["stare"] + 0.1, -12, fi=0.2, fo=0.5, maxlen=1.8)
    place(clunk, K["jamsW"] - 0.05, -8); place(clunk, K["jamsW"] + 0.15, -10)
    place(heartbeat, K["stepW"], -15, fi=0.1, fo=0.3, maxlen=K["faces"] - K["stepW"] + 0.2)
    place(riser, K["faceW"] - 0.06 - len(riser) / SR, -18, fi=1.5, fo=0.004)
    place(stinger, K["faceW"] - 0.03, -8, fo=0.5, maxlen=1.4); place(boom, K["faceW"], -8, fo=0.8, maxlen=2.2)
    place(load("smile_stinger.mp3"), K["youW"] - 0.05, -11, fo=0.5, maxlen=1.6)
    place(stinger, K["attW"] - 0.03, -12, fo=0.5, maxlen=1.2)
    place(breath, K["mouthsW"] - 0.1, -10, fi=0.1, fo=0.5, maxlen=2.0)
    place(heartbeat, K["rule3"], -13, fi=0.1, fo=0.3, maxlen=K["bike"] - K["rule3"])
    place(stinger, K["plateW"] - 0.03, -10, fo=0.5, maxlen=1.2); place(boom, K["plateW"], -11, fo=0.6, maxlen=1.6)
    place(riser, K["numberW"] - 0.06 - len(riser) / SR, -19, fi=1.5, fo=0.004)
    place(stinger, K["numberW"] - 0.03, -8, fo=0.5, maxlen=1.4); place(boom, K["numberW"], -7, fo=0.8, maxlen=2.4)
    place(clunk, K["clicksW"] - 0.02, -6); place(ding, K["clicksW"] + 0.05, -16, fo=0.4, maxlen=0.8)
    place(motor, K["carGo"] - 0.1, -14, fi=0.1, fo=1.0, maxlen=2.4)
    place(breath, K["empty"] + 0.1, -12, fi=0.2, fo=0.5, maxlen=2.0)
    place(stinger, K["waitingW"] - 0.03, -10, fo=0.5, maxlen=1.2)
    place(riser, K["goneW"] - 0.06 - len(riser) / SR, -20, fi=1.5, fo=0.004)
    place(boom, K["goneW"], -9, fo=0.8, maxlen=2.0)
    place(load("typing.mp3"), K["handW"] - 0.3, -18, fo=0.3, maxlen=1.4)
    place(breath, K["imW"] - 0.1, -11, fi=0.1, fo=0.5, maxlen=1.6)
    place(stinger, K["backW"] - 0.03, -8, fo=0.5, maxlen=1.4); place(boom, K["backW"], -7, fo=0.8, maxlen=2.4)
    place(boom, K["choice"] - 0.1, -17, fo=0.8, maxlen=2.5)
    place(tick, K["optA"], -12); place(tick, K["optB"], -12)
    place(tick, K["ctaA"], -14); place(tick, K["ctaB"], -14)
    return m1, rb


def part5():
    """NIGHT SHIFT Ep.5 — the school night watchman (the girl who swings without moving her legs)."""
    breath = load("whisper.mp3", "lowpass=f=900,asetrate=48000*0.8,aresample=48000")
    t_ = np.arange(int(3.0 * SR)) / SR
    # a brass school bell stroke (inharmonic partials, long decay)
    bl = sum(a * np.sin(2 * np.pi * f * t_) * np.exp(-t_ * d) for f, a, d in [(620, 1.0, 1.6), (1480, 0.5, 2.4), (2210, 0.3, 3.2), (3130, 0.18, 4.5), (311, 0.35, 1.2)])
    bl = (bl / np.abs(bl).max()).astype(np.float32); bell_hit = np.stack([bl, bl], 1)
    # a chain/swing creak: a short pitched squeal sweeping down
    tc = np.arange(int(0.45 * SR)) / SR
    fq = 900 - 500 * tc / 0.45
    cr = np.sin(2 * np.pi * np.cumsum(fq) / SR) * np.sin(np.pi * tc / 0.45) ** 2 * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 38 * tc)))
    cr = (cr / np.abs(cr).max()).astype(np.float32); creak = np.stack([cr, cr], 1)
    # bed: night wind + crickets (synth) + hum very low
    rng = np.random.default_rng(5); x = rng.standard_normal(N).astype(np.float32)
    X_ = np.fft.rfft(x); f = np.fft.rfftfreq(N, 1 / SR); X_[(f < 60) | (f > 500)] = 0
    x = np.fft.irfft(X_, N).astype(np.float32); x /= (np.abs(x).max() + 1e-9)
    tt = np.arange(N) / SR
    cri = (np.sin(2 * np.pi * 4300 * tt) * (np.sin(2 * np.pi * 28 * tt) > 0.3) * (np.sin(2 * np.pi * 0.9 * tt) > 0)).astype(np.float32)
    rb = np.stack([x, x], 1) * db(-16) + np.stack([cri, cri * 0.8], 1) * db(-42) + bed("hum.mp3", "lowpass=f=400") * db(-26)
    rb = rb * automation([(0, 0), (K["threeW"], -4), (K["rule1"], 0), (K["top"], -3), (K["stopsW"], 0), (K["reg"], -4), (K["andW"], 0), (K["choice"], -4), (DUR - 1, -4), (DUR, -40)])
    mu = load("music_p3.mp3"); xf = int(2 * SR)
    ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    loop = loop[:N]
    m1 = loop * automation([
        (0, -16), (K["legs"], -14), (K["me"], -19), (K["r1"], -18), (K["last"], -16), (K["rule1"], -17),
        (K["thirteenW"], -13), (K["creak"], -16), (K["rule2"], -16), (K["higher"], -14), (K["faceW"], -10),
        (K["voice"], -15), (K["rule3"], -14), (K["presentW"], -10), (K["stops"], -16), (K["reg"], -16),
        (K["nineteenW"], -12), (K["yourW"], -11), (K["movingW"], -10), (K["choice"], -15), (DUR - 1.2, -15), (DUR, -40)])
    place(boom, 0.05, -13, fo=0.8, maxlen=2.0)
    place(stinger, 0.0, -15, fo=0.5, maxlen=1.2)
    # her swing creaks at each end of its arc (period 2*pi/2.3)
    tt0 = np.pi / 2 / 2.3
    for tc0 in np.arange(tt0, K["me"], np.pi / 2.3): place(creak, tc0, -22, fo=0.08)
    place(stinger, K["neverW"] - 0.03, -11, fo=0.5, maxlen=1.2); place(boom, K["neverW"], -12, fo=0.6, maxlen=1.6)
    place(breath, K["legs"] + 0.1, -15, fi=0.2, fo=0.5, maxlen=1.4)
    place(noise_burst(0.35, 800, 6000, 51, 0.02) * 0.6, K["threeW"] - 0.05, -14)
    for k in ("r1", "r2", "r3"): place(tick, K[k] + 0.02, -13)
    place(breath, K["last"] + 0.1, -15, fi=0.2, fo=0.5, maxlen=1.8)
    place(stinger, K["presW"] - 0.03, -12, fo=0.5, maxlen=1.2); place(boom, K["presW"], -13, fo=0.6, maxlen=1.6)
    # the 13 bell strokes (rings -> Thirteen); the first and the last louder
    for i in range(13):
        tb = K["ringsW"] + (K["thirteenW"] + 0.15 - K["ringsW"]) * i / 12
        place(bell_hit, tb, -15 if i in (0, 12) else -20, fo=0.4, maxlen=1.6 if i < 12 else 3.0)
    place(boom, K["thirteenW"] + 0.15, -12, fo=0.8, maxlen=2.0)
    for tc0 in np.arange(K["swingW"], K["stopsW"], np.pi / 2.3):
        g = -14 if K["higher"] <= tc0 < K["top"] else -18
        if K["top"] <= tc0 < K["stops"]: continue
        place(creak, tc0, g, fo=0.08)
    place(breath, K["creak"] + 0.1, -12, fi=0.2, fo=0.5, maxlen=1.8)
    place(heartbeat, K["rule2"], -15, fi=0.1, fo=0.3, maxlen=K["top"] - K["rule2"])
    place(riser, K["faceW"] - 0.06 - len(riser) / SR, -17, fi=1.5, fo=0.004)
    place(creak, K["topW"] - 0.1, -10, fo=0.1)
    place(stinger, K["faceW"] - 0.03, -7, fo=0.5, maxlen=1.4); place(boom, K["faceW"], -7, fo=0.8, maxlen=2.4)
    place(load("smile_stinger.mp3"), K["winW"] - 0.05, -11, fo=0.5, maxlen=1.6)
    place(breath, K["voiceW"] - 0.1, -10, fi=0.1, fo=0.5, maxlen=2.4)
    place(noise_burst(0.3, 800, 6000, 52, 0.02) * 0.6, K["every"], -15)
    place(heartbeat, K["rule3"], -13, fi=0.1, fo=0.3, maxlen=K["say"] - K["rule3"] + 0.6)
    place(stinger, K["nameW"] - 0.03, -9, fo=0.5, maxlen=1.2); place(boom, K["nameW"], -10, fo=0.6, maxlen=1.6)
    place(riser, K["presentW"] - 0.06 - len(riser) / SR, -18, fi=1.5, fo=0.004)
    place(stinger, K["presentW"] - 0.03, -7, fo=0.5, maxlen=1.4); place(boom, K["presentW"], -7, fo=0.8, maxlen=2.4)
    place(bell_hit, K["stopsW"], -14, fo=0.6, maxlen=2.5)
    place(noise_burst(0.35, 800, 6000, 53, 0.02) * 0.6, K["reg"], -14)
    place(stinger, K["nineteenW"] - 0.03, -10, fo=0.5, maxlen=1.2); place(boom, K["nineteenW"], -11, fo=0.6, maxlen=1.6)
    place(breath, K["below"] + 0.05, -11, fi=0.1, fo=0.5, maxlen=1.4)
    place(stinger, K["yourW"] - 0.03, -8, fo=0.5, maxlen=1.4); place(boom, K["yourW"], -8, fo=0.8, maxlen=2.0)
    place(noise_burst(0.15, 1500, 7000, 54, 0.005) * 0.7, K["tick2W"], -12)
    for tc0 in np.arange(K["andW"] + 0.5, K["choice"] + 1.5, np.pi / 2.3): place(creak, tc0, -13, fo=0.08)
    place(riser, K["movingW"] - 0.06 - len(riser) / SR, -19, fi=1.5, fo=0.004)
    place(stinger, K["movingW"] - 0.03, -8, fo=0.5, maxlen=1.4); place(boom, K["movingW"], -7, fo=0.8, maxlen=2.4)
    place(boom, K["choice"] - 0.1, -17, fo=0.8, maxlen=2.5)
    place(tick, K["optA"], -12); place(tick, K["optB"], -12)
    place(tick, K["ctaA"], -14); place(tick, K["ctaB"], -14)
    return m1, rb


def part6():
    """NIGHT SHIFT Ep.6 — the cinema projectionist (the man whose face is a screen). v2: real silences before the reveals."""
    T6 = {L["id"]: L for L in T["lines"]}
    gaps = [(T6[i - 1]["end"], T6[i]["start"]) for i in (8, 11, 12, 15, 16, 19)]   # the deliberate pauses
    breath = load("whisper.mp3", "lowpass=f=900,asetrate=48000*0.8,aresample=48000")
    tt = np.arange(N) / SR
    # projector clatter: 24 fps shutter clicks (filtered noise ticks) + a low motor, from PLAY on
    rng = np.random.default_rng(6); clk = np.zeros(N, np.float32)
    ck = (rng.standard_normal(int(0.012 * SR)) * np.exp(-np.linspace(0, 6, int(0.012 * SR)))).astype(np.float32)
    for tc in np.arange(K["playW"] + 0.2, DUR, 1 / 24):
        i = int(tc * SR); clk[i:i + len(ck)] += ck * (0.7 + 0.3 * rng.random())
    C_ = np.fft.rfft(clk); f = np.fft.rfftfreq(N, 1 / SR); C_[(f < 900) | (f > 5000)] = 0
    clk = np.fft.irfft(C_, N).astype(np.float32); clk /= (np.abs(clk).max() + 1e-9)
    proj = np.stack([clk, clk * 0.9], 1) * db(-24) + bed("motor.mp3", "lowpass=f=500") * db(-13) * (tt >= K["playW"] + 0.1)[:, None].astype(np.float32)
    # room tone: hall hum
    rb = bed("hum.mp3", "lowpass=f=300") * db(-6) + proj
    pts = [(0, 0), (K["me"], 0), (K["playW"], 0), (K["film"], -2), (K["hand"], 0), (K["poster"], -3), (K["choice"], -4), (DUR - 1, -4), (DUR, -40)]
    rb = rb * automation(pts)
    mu = load("music.mp3"); xf = int(2 * SR)
    ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    loop = loop[:N]
    mp = [(0, -16), (K["face"], -13), (K["me"], -19), (K["rules"], -18), (K["play"], -17), (K["film"], -16), (K["jacket"], -15),
          (K["isyou"], -12), (K["shape"], -14), (K["empty"], -13), (K["rule1"], -15), (K["hand"], -14), (K["rule2"], -13),
          (K["scale"], -11), (K["poster"], -10), (K["twist"], -14), (K["you2W"], -10), (K["choice"], -15), (DUR - 1.2, -15), (DUR, -40)]
    # carve the silences: music + beds drop out across each pause, back in with the sting
    for a, b in gaps:
        mp += [(a - 0.05, None), (a + 0.12, -45), (b - 0.02, -45)]
    mp = sorted(mp, key=lambda p: p[0])
    # resolve None = keep previous level
    out = []; last = -16
    for tpt, g in mp:
        if g is None: g = last
        out.append((tpt, g)); last = g if g > -40 else last
    m1 = loop * automation(out)
    sil = np.ones((N, 1), np.float32)
    for a, b in gaps:
        sil *= 1 - (automation([(0, -100), (a + 0.02, -100), (a + 0.15, 0), (b - 0.05, 0), (b + 0.02, -100), (DUR + 1, -100)]) * 0.9)
    rb = rb * sil
    place(boom, 0.05, -13, fo=0.8, maxlen=2.0); place(stinger, 0.0, -15, fo=0.5, maxlen=1.2)
    place(load("tv.mp3", "highpass=f=400"), 0.0, -26, fo=0.5, maxlen=K["face"])
    place(stinger, K["screenW"] - 0.03, -10, fo=0.5, maxlen=1.2); place(boom, K["screenW"], -11, fo=0.6, maxlen=1.6)
    place(load("tv.mp3", "highpass=f=400"), K["face"], -20, fi=0.05, fo=0.3, maxlen=1.6)
    place(load("stairs.mp3"), K["me"] + 0.05, -20, fo=0.3, maxlen=1.6)
    place(noise_burst(0.35, 800, 6000, 61, 0.02) * 0.6, K["rules"], -14)
    for k in ("r1", "r2"): place(tick, K[k] + 0.02, -13)
    place(load("button.mp3"), K["playW"] - 0.02, -10, maxlen=0.6)
    place(motor, K["playW"] + 0.05, -16, fi=0.2, fo=0.5, maxlen=1.6)
    place(riser, K["film"] - 0.06 - len(riser) / SR, -24, fi=1.0, fo=0.004)
    place(boom, K["film"], -15, fo=0.8, maxlen=2.0)
    place(stinger, K["jacketW"] - 0.03, -12, fo=0.5, maxlen=1.2)
    place(breath, K["waveW"], -16, fi=0.1, fo=0.4, maxlen=1.2)
    place(stinger, K["wavesW"] - 0.03, -11, fo=0.4, maxlen=0.9); place(boom, K["wavesW"], -12, fo=0.5, maxlen=1.0)
    place(stinger, K["isyou"] + 0.02, -9, fo=0.5, maxlen=1.4); place(boom, K["youW"], -10, fo=0.8, maxlen=2.0)
    place(heartbeat, K["isyou"], -16, fi=0.1, fo=0.3, maxlen=K["shape"] - K["isyou"] - 0.6)
    place(stinger, K["shape"], -11, fo=0.5, maxlen=1.2)
    place(riser, K["behind2W"] - 0.06 - len(riser) / SR, -18, fi=1.2, fo=0.004)
    place(stinger, K["behind2W"] - 0.03, -8, fo=0.5, maxlen=1.4); place(boom, K["behind2W"], -9, fo=0.8, maxlen=2.0)
    place(load("lights_off.mp3"), K["emptyW"] - 0.05, -14, maxlen=1.0)
    place(heartbeat, K["rule1"], -14, fi=0.1, fo=0.3, maxlen=K["hand"] - K["rule1"] - 0.6)
    place(breath, K["hand"] + 0.05, -10, fi=0.1, fo=0.5, maxlen=1.6)
    place(stinger, K["shoulderW"] - 0.03, -8, fo=0.4, maxlen=0.9); place(boom, K["shoulderW"], -9, fo=0.5, maxlen=1.0)
    place(stinger, K["rule2"] + 0.02, -12, fo=0.5, maxlen=1.0)
    place(riser, K["look2W"] - 0.06 - len(riser) / SR, -18, fi=1.2, fo=0.004)
    place(stinger, K["look2W"] - 0.03, -7, fo=0.5, maxlen=1.4); place(boom, K["look2W"], -7, fo=0.8, maxlen=2.4)
    place(load("stretch.mp3"), K["bendsW"], -14, fo=0.4, maxlen=1.8)
    place(boom, K["twiceW"], -11, fo=0.6, maxlen=1.6)
    place(load("tv.mp3", "highpass=f=400"), K["poster"], -18, fi=0.05, fo=0.3, maxlen=1.2)
    place(load("smile_stinger.mp3"), K["youreW"] - 0.05, -9, fo=0.5, maxlen=1.3)
    place(stinger, K["youreW"] - 0.03, -7, fo=0.5, maxlen=1.2); place(boom, K["youreW"], -7, fo=0.6, maxlen=1.5)
    place(stinger, K["twist"] + 0.02, -12, fo=0.5, maxlen=1.2)
    place(breath, K["he2W"] - 0.1, -11, fi=0.1, fo=0.5, maxlen=1.6)
    place(riser, K["you2W"] - 0.06 - len(riser) / SR, -19, fi=1.5, fo=0.004)
    place(stinger, K["you2W"] - 0.03, -7, fo=0.5, maxlen=1.4); place(boom, K["you2W"], -7, fo=0.8, maxlen=2.4)
    place(boom, K["choice"] - 0.1, -17, fo=0.8, maxlen=2.5)
    place(tick, K["optA"], -12); place(tick, K["optB"], -12)
    place(tick, K["ctaA"], -14); place(tick, K["ctaB"], -14)
    return m1, rb


def part7():
    """NIGHT SHIFT Ep.7 — the highway toll booth (the Backwards Man). v2: real silences before the reveals."""
    T7 = {L["id"]: L for L in T["lines"]}
    gaps = [(T7[i - 1]["end"], T7[i]["start"]) for i in (10, 13, 16, 17, 18)]   # the deliberate pauses
    breath = load("whisper.mp3", "lowpass=f=900,asetrate=48000*0.8,aresample=48000")
    tt = np.arange(N) / SR
    # the truck's diesel idle (low motor, slow throb) + the plaza hum + distant highway wind
    throb = (0.75 + 0.25 * np.sin(2 * np.pi * 7.5 * tt)).astype(np.float32)[:, None]
    idle = bed("motor.mp3", "lowpass=f=220,asetrate=48000*0.7,aresample=48000") * db(-9) * throb
    rng = np.random.default_rng(77); wn = rng.standard_normal(N).astype(np.float32)
    WX = np.fft.rfft(wn); fw = np.fft.rfftfreq(N, 1 / SR); WX[(fw < 80) | (fw > 600)] = 0
    wn = np.fft.irfft(WX, N).astype(np.float32); wn /= (np.abs(wn).max() + 1e-9)
    wind = np.stack([wn, wn], 1) * db(-30)
    rb = bed("hum.mp3", "lowpass=f=300") * db(-10) + idle + wind
    pts = [(0, 0), (K["still"], 0), (K["moveW"], 2), (K["door"], 0), (K["poster"], -4), (K["mirror"], -6), (K["choice"], -6), (DUR - 1, -6), (DUR, -40)]
    rb = rb * automation(pts)
    mu = load("music.mp3"); xf = int(2 * SR)
    ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    loop = loop[:N]
    mp = [(0, -16), (K["drv"], -13), (K["me"], -19), (K["rules"], -18), (K["hands"], -16), (K["pay"], -15), (K["rule1"], -17),
          (K["still"], -15), (K["walk"], -13), (K["poster"], -10), (K["scale"], -12), (K["tap"], -13), (K["rule2"], -12),
          (K["mirror"], -10), (K["vest"], -13), (K["turn"], -10), (K["choice"], -15), (DUR - 1.2, -15), (DUR, -40)]
    for a, b in gaps:
        mp += [(a - 0.05, None), (a + 0.12, -45), (b - 0.02, -45)]
    mp = sorted(mp, key=lambda p: p[0])
    out = []; last = -16
    for tpt, g in mp:
        if g is None: g = last
        out.append((tpt, g)); last = g if g > -40 else last
    m1 = loop * automation(out)
    sil = np.ones((N, 1), np.float32)
    for a, b in gaps:
        sil *= 1 - (automation([(0, -100), (a + 0.02, -100), (a + 0.15, 0), (b - 0.05, 0), (b + 0.02, -100), (DUR + 1, -100)]) * 0.8)
    rb = rb * sil
    place(boom, 0.05, -13, fo=0.8, maxlen=2.0); place(stinger, 0.0, -15, fo=0.5, maxlen=1.2)
    place(load("buzz.mp3", "lowpass=f=1200"), K["truckW"], -24, fo=0.4, maxlen=0.8)   # air brakes hiss stand-in
    place(noise_burst(0.6, 1500, 7000, 71, 0.01) * 0.7, K["truckW"] + 0.1, -16)
    place(stinger, K["backW"] - 0.03, -9, fo=0.5, maxlen=1.2); place(boom, K["backW"], -10, fo=0.6, maxlen=1.6)
    place(door_open, K["me"] + 0.05, -20, fo=0.3, maxlen=1.0)
    place(noise_burst(0.35, 800, 6000, 61, 0.02) * 0.6, K["rules"], -14)
    for k in ("r1", "r2"): place(tick, K[k] + 0.02, -13)
    place(stinger, K["faceW"] - 0.03, -13, fo=0.4, maxlen=0.9)
    place(breath, K["roadW"] - 0.2, -16, fi=0.1, fo=0.4, maxlen=1.2)
    place(load("door_creak.mp3"), K["paysW"] - 0.1, -16, fo=0.3, maxlen=1.0)   # the elbow bending the wrong way
    place(load("sent.mp3", "highpass=f=1500"), K["aroundW"] - 0.2, -18, maxlen=0.6)   # coins
    place(boom, K["aroundW"], -13, fo=0.5, maxlen=1.2)
    place(load("button.mp3"), K["lift2W"] - 0.02, -10, maxlen=0.6)
    place(motor, K["barrierW"] - 0.1, -15, fi=0.05, fo=0.3, maxlen=1.1)
    place(ding, K["barrierW"] + 0.3, -22, maxlen=0.8)
    place(heartbeat, K["still"], -15, fi=0.1, fo=0.3, maxlen=K["door"] - K["still"] - 0.1)
    place(door_open, K["opensW"] - 0.1, -11, fo=0.3, maxlen=1.4)
    place(load("stairs.mp3"), K["climbW"], -15, fo=0.3, maxlen=1.0)
    for i in range(5): place(load("stairs.mp3", "lowpass=f=900"), K["walksW"] + i * 0.36, -20, maxlen=0.25)
    place(riser, K["bwW"] - 0.06 - len(riser) / SR, -18, fi=1.0, fo=0.004)
    place(stinger, K["bwW"] - 0.03, -8, fo=0.5, maxlen=1.4); place(boom, K["bwW"], -9, fo=0.8, maxlen=2.0)
    place(breath, K["poster"] + 0.05, -11, fi=0.1, fo=0.5, maxlen=1.6)
    place(load("smile_stinger.mp3"), K["seeW"] - 0.05, -10, fo=0.5, maxlen=1.3)
    place(boom, K["youW"], -9, fo=0.8, maxlen=2.0)
    place(load("stretch.mp3"), K["tallerW"], -14, fo=0.4, maxlen=1.6)
    place(boom, K["booth2W"], -12, fo=0.6, maxlen=1.4)
    for i in range(3): place(load("door_slam_wood.mp3", "highpass=f=700"), K["tapsW"] + i * 0.34, -14, maxlen=0.22)
    place(stinger, K["mirror2W"] - 0.03, -12, fo=0.4, maxlen=0.9)
    place(stinger, K["rule2"] + 0.02, -12, fo=0.5, maxlen=1.0)
    place(riser, K["look2W"] - 0.06 - len(riser) / SR, -18, fi=1.2, fo=0.004)
    place(stinger, K["look2W"] - 0.03, -8, fo=0.5, maxlen=1.2); place(boom, K["look2W"], -8, fo=0.8, maxlen=2.0)
    place(load("stretch.mp3", "asetrate=48000*0.8,aresample=48000"), K["turningW"] - 0.2, -11, fo=0.5, maxlen=1.8)  # the neck twisting
    place(stinger, K["aroundW2"] - 0.03, -7, fo=0.5, maxlen=1.4); place(boom, K["aroundW2"], -7, fo=0.8, maxlen=2.4)
    place(stinger, K["vest"] + 0.02, -13, fo=0.5, maxlen=1.0)
    place(boom, K["manW"], -10, fo=0.6, maxlen=1.6)
    place(riser, K["turnW"] - 0.06 - len(riser) / SR, -19, fi=1.2, fo=0.004)
    place(load("lights_off.mp3"), K["turn"] + 0.1, -15, maxlen=1.0)
    place(stinger, K["turnW"] - 0.03, -7, fo=0.5, maxlen=1.4); place(boom, K["turnW"], -7, fo=0.8, maxlen=2.4)
    place(boom, K["choice"] - 0.1, -17, fo=0.8, maxlen=2.5)
    place(tick, K["optA"], -12); place(tick, K["optB"], -12)
    place(tick, K["ctaA"], -14); place(tick, K["ctaB"], -14)
    return m1, rb


def part8():
    """NIGHT SHIFT Ep.8 — the wedding hall (the bride with the sewn veil). v4: synth dhol + harmonium drone for the band
    that plays by itself, clapping in unison, pen scratch, stitches snapping; carved silences before the reveals."""
    T8 = {L["id"]: L for L in T["lines"]}
    gaps = [(T8[i - 1]["end"], T8[i]["start"]) for i in (7, 10, 17, 19, 20)]
    tt = np.arange(N) / SR
    rng = np.random.default_rng(88)
    # room: hall hum + a faint dead-wedding murmur (crowd, far, lowpassed) while the lights are on
    lit = automation([(0, 0), (K["lightsW"] - 0.05, 0), (K["lightsW"] + 0.05, -60), (K["on"] - 0.02, -60), (K["on"] + 0.05, 0), (DUR, 0)])
    hum = bed("hum.mp3", "lowpass=f=320") * db(-11)
    murmur = bed("crowd.mp3", "lowpass=f=700,aecho=0.8:0.7:120|260:0.4|0.3") * db(-27)
    mur_gate = automation([(0, 0), (K["sw"], -6), (K["lightsW"], -60), (K["on"], -60), (K["on"] + 0.02, -60), (DUR, -60)])
    rb = hum * lit + murmur * mur_gate
    # harmonium drone (detuned saw-ish chord) + dhol (pitch-dropping thumps): the band that plays itself
    def saw(f): return 2 * ((tt * f) % 1) - 1
    drone = (saw(146.8) + saw(147.6) + 0.7 * saw(220.0) + 0.6 * saw(174.6)).astype(np.float32)
    D_ = np.fft.rfft(drone); fq = np.fft.rfftfreq(N, 1 / SR); D_[fq > 1400] *= 0.05; D_[fq > 3000] = 0
    drone = np.fft.irfft(D_, N).astype(np.float32); drone /= np.abs(drone).max() + 1e-9
    wob = (0.8 + 0.2 * np.sin(2 * np.pi * 0.83 * tt)).astype(np.float32)
    band = np.stack([drone * wob, drone * wob], 1)
    band_gate = automation([(0, -80), (K["playW"] - 0.45, -80), (K["playW"] - 0.3, -14), (K["on"] - 0.05, -12), (K["on"], -26),
                            (K["everyW"], -30), (K["guest"], -34), (K["stand"], -30), (K["walk"], -24), (K["pull"], -80), (K["book"], -30),
                            (K["sign"], -26), (K["notW"], -80), (K["married"], -16), (K["open"] - 0.1, -80), (DUR, -80)])
    m1 = band * band_gate
    def thump(f0=95, dur=0.42):
        n = int(dur * SR); x = np.arange(n) / SR; f = f0 * (1 + 0.6 * np.exp(-x * 30))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 9); y[:200] += rng.standard_normal(200) * 0.3
        return np.stack([y, y], 1).astype(np.float32)
    dh, slap = thump(), thump(180, 0.18)
    t0 = K["playW"] - 0.35
    while t0 < K["on"] - 0.1:
        place(dh, t0, -8); place(slap, t0 + 0.21, -14); place(slap, t0 + 0.31, -17); t0 += 1 / 1.2
    # wedding dhol returns, slow, under the married shot
    t0 = K["married"]
    while t0 < K["open"] - 0.3:
        place(dh, t0, -12); t0 += 0.75
    # music: the shared horror score, low, carved out in the pauses
    mu = load("music.mp3"); xf = int(2 * SR)
    ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    loop = loop[:N]
    mp = [(0, -16), (K["veil"], -15), (K["me"], -20), (K["note"], -19), (K["sw"], -20), (K["bandW"], -40), (K["on"], -16),
          (K["guest"], -14), (K["stand"], -12), (K["scale"], -11), (K["walk"], -11), (K["pull"], -12), (K["book"], -13),
          (K["clap"], -14), (K["sign"], -12), (K["notW"], -14), (K["married"], -12), (K["open"], -9), (K["ask"], -12), (DUR - 1, -14), (DUR, -40)]
    for a, b in gaps:
        mp += [(a - 0.05, None), (a + 0.12, -45), (b - 0.02, -45)]
    mp = sorted(mp, key=lambda p: p[0]); out = []; last = -16
    for tpt, g in mp:
        if g is None: g = last
        out.append((tpt, g)); last = g if g > -40 else last
    m1 = m1 + loop * automation(out)
    sil = np.ones((N, 1), np.float32)
    for a, b in gaps:
        sil *= 1 - (automation([(0, -100), (a + 0.02, -100), (a + 0.15, 0), (b - 0.05, 0), (b + 0.02, -100), (DUR + 1, -100)]) * 0.8)
    rb = rb * sil
    # ---- cues
    place(boom, 0.05, -13, fo=0.8, maxlen=2.0); place(stinger, 0.0, -15, fo=0.5, maxlen=1.2)
    place(load("stretch.mp3"), 0.25, -16, fo=0.4, maxlen=1.0)                       # her head jerking over
    place(stinger, K["brideW"] - 0.03, -13, fo=0.4, maxlen=1.0)
    place(whisper, K["veil"], -18, fi=0.2, fo=0.5, maxlen=1.8); place(boom, K["sewnW"], -11, fo=0.6, maxlen=1.6)
    place(door_open, K["me"] + 0.05, -19, fo=0.3, maxlen=1.0)
    for i in range(4): place(load("stairs.mp3", "lowpass=f=900"), K["me"] + 0.2 + i * 0.38, -22, maxlen=0.25)
    place(noise_burst(0.35, 800, 6000, 81, 0.02) * 0.6, K["note"], -15)               # paper
    place(tick, K["oneW"], -14); place(tick, K["twoW"], -14)
    place(stinger, K["r1"] + 0.05, -16, fo=0.4, maxlen=0.8)
    for i in range(6): place(load("button.mp3"), K["offW"] + (K["lightsW"] - K["offW"]) * i / 6, -15, maxlen=0.3)
    place(load("lights_off.mp3"), K["lightsW"], -10, maxlen=1.2)
    place(boom, K["bandW"] + 0.2, -14, fo=0.6, maxlen=1.4)
    place(load("lights_off.mp3", "areverse"), K["on"] - 0.25, -16, maxlen=0.3)
    place(stinger, K["on"] - 0.02, -8, fo=0.5, maxlen=1.2); place(boom, K["on"], -9, fo=0.8, maxlen=2.0)
    place(riser, K["lookW"] - 0.06 - len(riser) / SR, -19, fi=1.0, fo=0.004)
    for i in range(8): place(load("door_creak.mp3", "highpass=f=900"), K["guest"] + 0.35 + i * 0.1, -26, maxlen=0.25)  # chairs creak as they turn
    place(stinger, K["face"], -8, fo=0.5, maxlen=1.3); place(boom, K["face"] + 0.03, -9, fo=0.8, maxlen=2.0)
    place(heartbeat, K["face"] + 0.3, -16, fi=0.1, fo=0.3, maxlen=K["stand"] - K["face"] - 0.4)
    place(load("stretch.mp3", "asetrate=48000*0.75,aresample=48000"), K["standsW"] - 0.1, -10, fo=0.5, maxlen=2.0)
    place(boom, K["standsW"] + 0.9, -11, fo=0.6, maxlen=1.6)
    place(noise_burst(0.8, 300, 3000, 82, 0.05) * 0.5, K["mariW"] - 0.2, -18)          # marigold strings rustle
    place(load("smile_stinger.mp3"), K["mariW"], -12, fo=0.5, maxlen=1.3)
    for i in range(4): place(load("stairs.mp3", "lowpass=f=700"), K["walksW"] + i * 0.42, -18, maxlen=0.3)
    for i in range(10): place(noise_burst(0.05, 2000, 6000, 90 + i, 0.002) * 0.5, K["walksW"] + i * 0.15, -24)  # anklets
    place(whisper, K["puts"], -12, fi=0.1, fo=0.5, maxlen=1.6)
    place(stinger, K["veilW"] - 0.03, -10, fo=0.5, maxlen=1.0)
    place(noise_burst(0.3, 400, 5000, 83, 0.005) * 0.9, K["awayW"] - 0.15, -10); place(boom, K["awayW"] - 0.1, -10, fo=0.6, maxlen=1.4)
    place(ding_far, K["rule1"] + 0.3, -24, maxlen=1.0)
    place(noise_burst(0.45, 600, 5000, 84, 0.03) * 0.6, K["book"] + 0.2, -16)          # pages
    place(stinger, K["bookW"] - 0.03, -14, fo=0.4, maxlen=0.9)
    # clapping in unison, slow, matching the picture (2.2 claps / s)
    t0 = K["clapW"] - 0.5 + 0.227
    while t0 < K["notW"] - 0.2:
        for v in range(6): place(noise_burst(0.09, 900, 4500, 100 + v + int(t0 * 10), 0.002) * 0.5, t0 + v * 0.008, -13 - v)
        t0 += 1 / 2.2
    for i in range(12): place(noise_burst(0.12, 2500, 9000, 120 + i, 0.01) * 0.5, K["signW"] - 0.05 + i * 0.11, -22)  # pen scratch
    place(riser, K["regW"] - 0.06 - len(riser) / SR, -18, fi=1.2, fo=0.004)
    place(stinger, K["regW"] - 0.03, -7, fo=0.5, maxlen=1.4); place(boom, K["regW"], -7, fo=0.8, maxlen=2.4)
    place(load("smile_stinger.mp3"), K["marriedW"] - 0.05, -10, fo=0.5, maxlen=1.3); place(boom, K["marriedW"], -10, fo=0.6, maxlen=1.6)
    for i in range(11): place(load("tick.mp3", "highpass=f=2500"), K["openW"] + 0.1 + (1 - (10 - i) / 11) * 2.0 * 0.8, -12, maxlen=0.2)   # stitches snapping
    place(load("stretch.mp3", "asetrate=48000*0.9,aresample=48000"), K["openW"] + 0.2, -10, fo=0.6, maxlen=2.2)
    place(stinger, K["openW"] + 0.9, -7, fo=0.5, maxlen=1.4); place(boom, K["openW"] + 0.9, -7, fo=0.8, maxlen=2.4)
    place(whisper, K["ask"] + 0.5, -14, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -14, fo=0.6, maxlen=1.0)
    return m1, rb


def part9():
    """NIGHT SHIFT S2 Ep.1 — the railway level crossing (the man who crawls the tracks). Synth crossing bell (electric, 18 Hz
    hammer) under red lamps, floodlight hum + night wind, knuckles and knees on the sleepers, barrier motor, winch creak,
    a child's whisper from the wrong mouth; carved silences before the reveals."""
    T9 = {L["id"]: L for L in T["lines"]}
    gaps = [(T9[i - 1]["end"], T9[i]["start"]) for i in (7, 10, 15, 17, 19, 20)]
    tt = np.arange(N) / SR
    rng = np.random.default_rng(99)
    # room: floodlight transformer hum + night wind (filtered noise, slow swell)
    hum = bed("hum.mp3", "lowpass=f=260") * db(-14)
    wn = rng.standard_normal(N).astype(np.float32)
    Wf = np.fft.rfft(wn); fq = np.fft.rfftfreq(N, 1 / SR); Wf[(fq < 120) | (fq > 900)] = 0
    wn = np.fft.irfft(Wf, N).astype(np.float32); wn /= np.abs(wn).max() + 1e-9
    wn *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * tt)).astype(np.float32)
    rb = hum + np.stack([wn, np.roll(wn, 900)], 1) * db(-24)
    # electric crossing bell: inharmonic partials struck at 18 Hz while it rings
    def bell(dur):
        n = int(dur * SR); x = np.arange(n) / SR; y = np.zeros(n, np.float32)
        for f, a in ((1180, 1.0), (2710, 0.6), (3990, 0.35), (5230, 0.2)):
            y += a * np.sin(2 * np.pi * f * x)
        env = np.exp(-((x * 18) % 1) * 7)
        y = y * env * np.minimum(1, x / 0.01); y /= np.abs(y).max() + 1e-9
        return np.stack([y, y], 1).astype(np.float32)
    ring_on = K["ringW"] - 0.45
    place(bell(K["lower"] - ring_on + 0.4), ring_on, -17, fo=0.3)
    place(bell(4.0) * 0.6, K["lower"] + 0.4, -27, fo=1.5)                      # keeps ringing, far, while the lamps flash
    place(bell(0.25), K["rings1W"], -24, fo=0.1)                                # the rule-1 shot: one tiny shiver
    # music bed (shared score), low, carved out in the pauses
    mu = load("music.mp3"); xf = int(2 * SR)
    ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    loop = loop[:N]
    mp = [(0, -15), (K["back"], -15), (K["me"], -21), (K["note"], -20), (K["r2"], -19), (K["ring"], -24), (K["kept"], -18),
          (K["noTrain"], -16), (K["him"], -13), (K["stand"], -11), (K["scale"], -10), (K["voice"], -16), (K["bro"], -13),
          (K["lift"], -11), (K["nobody"], -17), (K["lamp"], -14), (K["never"], -12), (K["gate"], -12), (K["side"], -9), (K["ask"], -11),
          (DUR - 1, -14), (DUR, -40)]
    for a, b in gaps:
        mp += [(a - 0.05, None), (a + 0.12, -45), (b - 0.02, -45)]
    mp = sorted(mp, key=lambda p: p[0]); out = []; last = -16
    for tpt, g in mp:
        if g is None: g = last
        out.append((tpt, g)); last = g if g > -40 else last
    m1 = loop * automation(out)
    sil = np.ones((N, 1), np.float32)
    for a, b in gaps:
        sil *= 1 - (automation([(0, -100), (a + 0.02, -100), (a + 0.15, 0), (b - 0.05, 0), (b + 0.02, -100), (DUR + 1, -100)]) * 0.75)
    rb = rb * sil
    # ---- cues
    knock = noise_burst(0.06, 300, 2500, 7, 0.002)
    def crawl(t0, t1, gain, rate=4.2 / np.pi):
        t = t0; i = 0
        while t < t1:
            place(knock * 0.8, t, gain - (i % 2) * 3); place(load("tick.mp3", "lowpass=f=1500"), t + 0.02, gain - 6, maxlen=0.12)
            t += 1 / rate; i += 1
    place(boom, 0.05, -13, fo=0.8, maxlen=2.0); place(stinger, 0.0, -15, fo=0.5, maxlen=1.2)
    place(bell(1.6) * 0.7, 0.0, -22, fo=0.6)                                    # frame 1: the lamps are flashing, the bell is dying away
    place(load("stretch.mp3"), 0.25, -15, fo=0.4, maxlen=1.0)                   # his head jerks
    crawl(0.3, K["me"] - 0.2, -17)
    place(stinger, K["foursW"] - 0.03, -12, fo=0.4, maxlen=1.0)
    place(load("stretch.mp3", "asetrate=48000*0.8,aresample=48000"), K["back"] + 0.1, -14, fo=0.5, maxlen=1.4)
    place(boom, K["wrongW"], -11, fo=0.6, maxlen=1.6)
    place(door_open, K["me"] + 0.05, -19, fo=0.3, maxlen=1.0)
    place(noise_burst(0.35, 800, 6000, 81, 0.02) * 0.6, K["note"], -15)
    place(load("door_creak.mp3", "lowpass=f=2200"), K["close1"] + 0.1, -18, maxlen=0.9)
    place(stinger, K["footW"] - 0.05, -17, fo=0.4, maxlen=0.8)
    place(motor, K["closeW"] - 0.05, -17, fo=0.4, maxlen=1.5); place(load("door_slam_wood.mp3"), K["closeW"] + 1.2, -14, maxlen=0.8)
    place(ding_far, K["kept"] + 0.3, -24, maxlen=1.0)
    place(riser, K["trainW"] + 0.2, -22, fi=0.6, fo=0.3, maxlen=1.2)
    crawl(K["him"] + 0.1, K["lamp9W"] - 0.05, -14, 1.9)
    place(stinger, K["himW"] - 0.03, -10, fo=0.4, maxlen=1.0)
    place(stinger, K["lamp9W"], -8, fo=0.5, maxlen=1.3); place(boom, K["lamp9W"] + 0.03, -9, fo=0.8, maxlen=2.0)
    place(heartbeat, K["lamp9W"] + 0.3, -16, fi=0.1, fo=0.3, maxlen=K["stand"] - K["lamp9W"] - 0.4)
    place(load("stretch.mp3", "asetrate=48000*0.7,aresample=48000"), K["standsW"] - 0.15, -9, fo=0.5, maxlen=2.2)
    for i in range(6): place(load("tick.mp3", "lowpass=f=1800"), K["standsW"] + i * 0.2, -16, maxlen=0.15)   # joints cracking
    place(boom, K["standsW"] + 1.0, -10, fo=0.6, maxlen=1.6)
    place(load("smile_stinger.mp3"), K["signalW"] - 0.05, -12, fo=0.5, maxlen=1.3)
    place(whisper, K["voice"] + 0.1, -15, fi=0.2, fo=0.5, maxlen=1.4)
    place(stinger, K["bhaiyaW"] - 0.05, -14, fo=0.4, maxlen=0.9)
    place(load("door_creak.mp3", "lowpass=f=1800"), K["open"] + 0.6, -17, maxlen=1.2)
    place(heartbeat, K["bro"], -15, fi=0.1, fo=0.3, maxlen=K["lift"] - K["bro"])
    place(motor, K["liftW"] - 0.05, -14, fo=0.4, maxlen=1.6)
    place(stinger, K["broken"], -8, fo=0.5, maxlen=1.2); place(boom, K["broken"] + 0.02, -8, fo=0.8, maxlen=2.0)
    place(load("buzz.mp3", "lowpass=f=3000"), K["nobody"] + 0.4, -20, maxlen=0.7)   # floodlight stutter
    place(noise_burst(0.5, 200, 1800, 85, 0.05) * 0.4, K["lamp"] + 0.1, -20)
    place(load("smile_stinger.mp3"), K["lampW"] - 0.05, -13, fo=0.5, maxlen=1.2)
    place(load("button.mp3"), K["trainW2"] - 0.1, -16, maxlen=0.3)              # signal clicks to red
    place(riser, K["openW"] - 0.06 - len(riser) / SR, -18, fi=1.2, fo=0.004)
    place(boom, K["openW"], -9, fo=0.8, maxlen=2.2)
    place(whisper, K["side"] + 0.2, -11, fi=0.1, fo=0.5, maxlen=1.6)
    place(stinger, K["sideW"] - 0.03, -6, fo=0.5, maxlen=1.4); place(boom, K["sideW"], -7, fo=0.8, maxlen=2.4)
    place(load("buzz.mp3", "lowpass=f=3000"), K["ask"] + 1.6, -20, maxlen=0.35)
    place(whisper, K["ask"] + 0.5, -15, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -14, fo=0.6, maxlen=1.0)
    return m1, rb


def part10():
    """NIGHT SHIFT S2 Ep.2 — the ATM booth (the woman bent backwards). Fluorescent tube buzz + the machine's fan hum, far
    traffic wash, ATM key beeps (synth 1.4 kHz), the man's footsteps and his running away, joint cracks in the arch, a
    CCTV hiss for the camera shots, carved silences before the mirror and the reveal."""
    T10 = {L["id"]: L for L in T["lines"]}
    gaps = [(T10[i - 1]["end"], T10[i]["start"]) for i in (6, 12, 14, 17, 18)]
    tt = np.arange(N) / SR
    rng = np.random.default_rng(1010)
    # room: tube hum (50 Hz + harmonics, slight buzz) + machine fan + far traffic wash
    tube = (np.sin(2 * np.pi * 100 * tt) * 0.5 + np.sin(2 * np.pi * 200 * tt) * 0.25 + np.sin(2 * np.pi * 300 * tt) * 0.12).astype(np.float32)
    tube *= (0.85 + 0.15 * np.sin(2 * np.pi * 0.3 * tt)).astype(np.float32)
    wn = rng.standard_normal(N).astype(np.float32)
    Wf = np.fft.rfft(wn); fq = np.fft.rfftfreq(N, 1 / SR); Wf[(fq < 80) | (fq > 600)] = 0
    wn = np.fft.irfft(Wf, N).astype(np.float32); wn /= np.abs(wn).max() + 1e-9
    wn *= (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * tt)).astype(np.float32)
    rb = bed("hum.mp3", "lowpass=f=400") * db(-16) + np.stack([tube, tube], 1) * db(-36) + np.stack([wn, np.roll(wn, 700)], 1) * db(-25)
    def beep(f=1400, d=0.09):
        n = int(d * SR); x = np.arange(n) / SR; y = np.sin(2 * np.pi * f * x) * np.minimum(1, (d - x) / 0.01) * np.minimum(1, x / 0.003)
        return np.stack([y, y], 1).astype(np.float32)
    def hiss(d):
        n = int(d * SR); x = rng.standard_normal(n).astype(np.float32)
        X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); X[(f < 1500) | (f > 9000)] = 0
        x = np.fft.irfft(X, n).astype(np.float32); x /= np.abs(x).max() + 1e-9
        return np.stack([x, x], 1)
    # music bed (shared score), carved out in the pauses
    mu = load("music.mp3"); xf = int(2 * SR)
    ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    loop = loop[:N]
    mp = [(0, -15), (K["bent"], -14), (K["me"], -21), (K["note"], -20), (K["clock"], -19), (K["man"], -18), (K["stop"], -16),
          (K["kept"], -19), (K["past"], -14), (K["types"], -16), (K["speaks"], -13), (K["look"], -12), (K["mirror11"], -10),
          (K["mirror"], -15), (K["behind"], -10), (K["down"], -14), (K["never"], -11), (K["ran"], -12), (K["still"], -9),
          (K["ask"], -11), (DUR - 1, -14), (DUR, -40)]
    for a, b in gaps:
        mp += [(a - 0.05, None), (a + 0.12, -45), (b - 0.02, -45)]
    mp = sorted(mp, key=lambda p: p[0]); out = []; last = -16
    for tpt, g in mp:
        if g is None: g = last
        out.append((tpt, g)); last = g if g > -40 else last
    m1 = loop * automation(out)
    sil = np.ones((N, 1), np.float32)
    for a, b in gaps:
        sil *= 1 - (automation([(0, -100), (a + 0.02, -100), (a + 0.15, 0), (b - 0.05, 0), (b + 0.02, -100), (DUR + 1, -100)]) * 0.75)
    rb = rb * sil
    # ---- cues
    step = noise_burst(0.07, 120, 1800, 31, 0.003)
    def steps(t0, t1, gain, rate):
        t = t0; i = 0
        while t < t1:
            place(step, t, gain - (i % 2) * 2); t += 1 / rate; i += 1
    place(boom, 0.05, -13, fo=0.8, maxlen=2.0); place(stinger, 0.0, -15, fo=0.5, maxlen=1.2)
    place(load("stretch.mp3"), 0.25, -15, fo=0.4, maxlen=1.0)                    # her head jerks
    for i in range(4): place(beep(), 0.5 + i * 0.32, -26)                         # keys being pressed
    place(stinger, K["backW"] - 0.03, -11, fo=0.4, maxlen=1.0)
    for i in range(5): place(load("tick.mp3", "lowpass=f=1800"), K["bent"] + 0.15 + i * 0.17, -17, maxlen=0.15)   # spine cracks
    place(boom, K["heelsW"], -11, fo=0.6, maxlen=1.6); place(whisper, K["heels"] + 0.2, -22, fi=0.2, fo=0.4, maxlen=1.2)
    place(noise_burst(0.35, 800, 6000, 81, 0.02) * 0.6, K["note"], -15)
    place(load("smile_stinger.mp3"), K["mirrorW"] - 0.05, -14, fo=0.5, maxlen=1.1)
    place(hiss(K["man"] - K["clock"]), K["clock"], -30, fo=0.1)
    steps(K["man"] + 0.1, K["man"] + 2.0, -20, 2.2)
    place(door_open, K["doorW"] - 0.05, -21, fo=0.3, maxlen=0.6)
    place(load("door_slam.mp3", "lowpass=f=2500"), K["stopW"] - 0.02, -16, maxlen=0.6)   # your palm on the glass
    place(ding_far, K["kept"] + 0.3, -24, maxlen=1.0)
    place(stinger, K["pastW"] + 0.1, -12, fo=0.4, maxlen=1.0)
    steps(K["runsW"] - 0.1, K["runsW"] + 1.6, -17, 6.5)
    t = K["types"] + 0.2; i = 0
    while t < K["money"]:
        place(beep(1400 + (i % 3) * 90), t, -24); t += 0.21 + (i % 2) * 0.07; i += 1
    place(beep(520, 0.4), K["noW"] - 0.05, -22)                                     # transaction cancelled
    place(whisper, K["speaks"] + 0.05, -15, fi=0.2, fo=0.5, maxlen=1.4)
    place(stinger, K["lookUpW"] - 0.05, -12, fo=0.4, maxlen=0.9)
    place(heartbeat, K["look"], -15, fi=0.1, fo=0.3, maxlen=K["mirror11"] - K["look"] + 0.2)
    place(stinger, K["broken"], -8, fo=0.5, maxlen=1.2); place(boom, K["broken"] + 0.02, -8, fo=0.8, maxlen=2.0)
    place(riser, K["behindW"] - 0.06 - len(riser) / SR, -18, fi=1.2, fo=0.004)
    place(load("stretch.mp3", "asetrate=48000*0.7,aresample=48000"), K["standW"] - 0.1, -11, fo=0.5, maxlen=2.0)
    place(stinger, K["behindW"] - 0.03, -6, fo=0.5, maxlen=1.4); place(boom, K["behindW"], -7, fo=0.8, maxlen=2.4)
    place(load("buzz.mp3", "lowpass=f=3000"), K["emptyW"] - 0.1, -19, maxlen=0.6)       # tubes stutter
    place(hiss(K["still"] - K["never"]), K["never"], -30, fo=0.1)
    for i in range(3): place(load("button.mp3"), K["allW"] - 0.3 + i * 0.55, -18, maxlen=0.25)   # the tape jumps back
    place(load("smile_stinger.mp3"), K["nightW"], -11, fo=0.5, maxlen=1.3)
    place(boom, K["ranW"], -10, fo=0.6, maxlen=1.6)
    place(whisper, K["still"] + 0.1, -11, fi=0.1, fo=0.5, maxlen=1.6)
    place(stinger, K["thereW"] - 0.03, -6, fo=0.5, maxlen=1.4); place(boom, K["thereW"], -7, fo=0.8, maxlen=2.4)
    place(load("buzz.mp3", "lowpass=f=3000"), K["ask"] + 1.6, -20, maxlen=0.35)
    place(whisper, K["ask"] + 0.5, -15, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -14, fo=0.6, maxlen=1.0)
    return m1, rb


def part11():
    """NIGHT SHIFT S2 Ep.3 — the last bus (the man hanging from the roof rail). Diesel engine drone + road rumble, tube hum,
    rail creak with the sway, the bell (ding) for each pull, air brakes, pneumatic doors, the bus driving away, carved
    silences before the reveal lines."""
    T11 = {L["id"]: L for L in T["lines"]}
    gaps = [(T11[i - 1]["end"], T11[i]["start"]) for i in (6, 12, 14, 18)]
    tt = np.arange(N) / SR
    rng = np.random.default_rng(1111)
    # engine: low diesel drone (38 Hz + harmonics, wobble) + road rumble noise; it stops at the brake and leaves at the end
    eng = (np.sin(2 * np.pi * 38 * tt) * 0.5 + np.sin(2 * np.pi * 76 * tt + 0.3) * 0.35 + np.sin(2 * np.pi * 114 * tt) * 0.15).astype(np.float32)
    eng *= (0.8 + 0.2 * np.sin(2 * np.pi * 1.3 * tt)).astype(np.float32)
    wn = rng.standard_normal(N).astype(np.float32)
    Wf = np.fft.rfft(wn); fq = np.fft.rfftfreq(N, 1 / SR); Wf[(fq < 40) | (fq > 400)] = 0
    wn = np.fft.irfft(Wf, N).astype(np.float32); wn /= np.abs(wn).max() + 1e-9
    run = automation([(0, 0), (K["stopsW"], 0), (K["stopsW"] + 1.2, -14), (K["close"] + 0.4, -14), (K["drive"], -4), (K["drive"] + 3, -10), (DUR, -22)])
    rb = (np.stack([eng, eng], 1) * db(-24) + np.stack([wn, np.roll(wn, 900)], 1) * db(-22)) * run + bed("hum.mp3", "lowpass=f=500") * db(-22)
    mu = load("music.mp3"); xf = int(2 * SR)
    ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    loop = loop[:N]
    mp = [(0, -15), (K["arms"], -14), (K["bus"], -20), (K["note"], -20), (K["r1"], -18), (K["clock"], -19), (K["walk"], -15),
          (K["fold"], -13), (K["kept"], -19), (K["print"], -15), (K["mother"], -13), (K["pull"], -12), (K["broken"], -9),
          (K["stops"], -15), (K["still"], -11), (K["route"], -13), (K["off"], -10), (K["close"], -13), (K["drive"], -11),
          (K["wave"], -9), (K["ask"], -11), (DUR - 1, -14), (DUR, -40)]
    for a, b in gaps:
        mp += [(a - 0.05, None), (a + 0.12, -45), (b - 0.02, -45)]
    mp = sorted(mp, key=lambda p: p[0]); out = []; last = -16
    for tpt, g in mp:
        if g is None: g = last
        out.append((tpt, g)); last = g if g > -40 else last
    m1 = loop * automation(out)
    sil = np.ones((N, 1), np.float32)
    for a, b in gaps:
        sil *= 1 - (automation([(0, -100), (a + 0.02, -100), (a + 0.15, 0), (b - 0.05, 0), (b + 0.02, -100), (DUR + 1, -100)]) * 0.6)
    rb = rb * sil
    creak = load("door_creak.mp3", "lowpass=f=2200")
    air = noise_burst(0.9, 600, 7000, 41, 0.01)
    step = noise_burst(0.07, 120, 1800, 31, 0.003)
    place(boom, 0.05, -13, fo=0.8, maxlen=2.0); place(stinger, 0.0, -15, fo=0.5, maxlen=1.2)
    place(creak, 0.25, -16, fo=0.4, maxlen=1.2)                                         # the rail creaks as he jerks
    for i in range(4): place(creak, 3.0 + i * 2.6, -26, fo=0.5, maxlen=1.0)              # sway creaks
    place(stinger, K["longW"] - 0.03, -11, fo=0.4, maxlen=1.0)
    for i in range(3): place(load("tick.mp3", "lowpass=f=1800"), K["arms"] + 0.3 + i * 0.3, -18, maxlen=0.15)   # joints
    place(boom, K["floorW"], -12, fo=0.6, maxlen=1.6); place(whisper, K["feet"] + 0.2, -23, fi=0.2, fo=0.4, maxlen=1.2)
    place(noise_burst(0.35, 800, 6000, 81, 0.02) * 0.6, K["note"] + 0.1, -16)          # tape / paper
    place(ding_far, K["twiceW"] - 0.02, -20, maxlen=0.8); place(ding_far, K["twiceW"] + 0.3, -20, maxlen=0.8)
    place(load("smile_stinger.mp3"), K["twiceW"] + 0.5, -15, fo=0.5, maxlen=1.0)
    place(load("button.mp3"), K["clock"] + 0.1, -20, maxlen=0.25)
    t = K["walk"] + 0.05; i = 0
    while t < K["ask1"]: place(step, t, -19 - (i % 2) * 2); t += 0.42; i += 1
    for i in range(4): place(load("tick.mp3", "lowpass=f=1500"), K["foldW"] - 0.1 + i * 0.22, -15, maxlen=0.15)   # the arm unfolds
    place(load("stretch.mp3"), K["fold"] + 0.4, -15, fo=0.4, maxlen=1.2)
    place(load("ding.mp3", "highpass=f=1500,volume=0.5"), K["dropW"] + 0.35, -18, maxlen=0.5)            # coin lands
    place(ding_far, K["kept"] + 0.4, -25, maxlen=1.0)
    place(load("typing.mp3", "highpass=f=900"), K["printW"], -18, maxlen=1.0)          # printer
    place(stinger, K["villageW"] - 0.03, -9, fo=0.5, maxlen=1.2); place(boom, K["villageW"], -10, fo=0.6, maxlen=1.8)
    place(load("ding.mp3"), K["pull1"] + 0.12, -13, maxlen=1.2)
    place(load("ding.mp3"), K["pull2"] + 0.08, -10, maxlen=1.5)
    place(heartbeat, K["pull"], -17, fi=0.1, fo=0.3, maxlen=K["broken"] - K["pull"])
    place(load("stretch.mp3", "asetrate=48000*0.7,aresample=48000"), K["brokenW"] - 0.3, -12, fo=0.4, maxlen=1.2)
    place(stinger, K["brokenW"] - 0.03, -7, fo=0.5, maxlen=1.3); place(boom, K["brokenW"], -8, fo=0.8, maxlen=2.2)
    place(air * 0.8, K["stopsW"] - 0.05, -14); place(load("descent.mp3", "lowpass=f=900"), K["stops"], -20, maxlen=1.4)
    place(air * 0.7, K["openW"] - 0.1, -16); place(door_open, K["openW"], -20, maxlen=0.8)
    place(riser, K["moveW"] - len(riser) / SR + 0.1, -19, fi=1.0, fo=0.004)
    place(boom, K["moveW"] + 0.05, -11, fo=0.7, maxlen=2.0)
    place(whisper, K["bells"] + 0.1, -16, fi=0.1, fo=0.5, maxlen=1.3)
    place(stinger, K["offW"] - 0.03, -7, fo=0.5, maxlen=1.4); place(boom, K["offW"], -8, fo=0.8, maxlen=2.4)
    for i in range(2): place(step, K["off"] + 0.2 + i * 0.3, -14)
    place(air * 0.8, K["closeW"] - 0.05, -14); place(slam, K["closeW"] + 0.35, -15, maxlen=0.8)
    place(motor, K["drive"], -16, fi=0.3, fo=1.5, maxlen=4.0)
    place(load("smile_stinger.mp3"), K["withW"], -10, fo=0.5, maxlen=1.3)
    place(stinger, K["wavesW"] - 0.03, -8, fo=0.5, maxlen=1.3); place(boom, K["wavesW"], -9, fo=0.8, maxlen=2.0)
    place(whisper, K["ask"] + 0.4, -15, fi=0.2, fo=0.5, maxlen=2.0)
    place(creak, K["ask"] + 1.3, -20, fo=0.5, maxlen=1.0)
    place(boom, K["loop"] - 0.05, -14, fo=0.6, maxlen=1.0)
    return m1, rb



def part12():
    """NIGHT SHIFT S2 Ep 4 — the baraat band (NO VOICE). The music IS the story: a synth brass band (detuned saw horns
    on a bright pentatonic tune + dhol + tasha) that thins out as the light-carriers leave, one thin trumpet in the dark,
    silence when the sehra parts, the band back at full when the lights return, then the tune slowed and wrong."""
    tt = np.arange(N) / SR
    rng = np.random.default_rng(12)
    def saw(f): return 2 * ((np.cumsum(f) / SR) % 1) - 1
    # melody (scale degrees of D major-ish pentatonic, 8th notes at 132 bpm), one bar = 8 notes
    beat = 60 / 132 / 2
    tune = [0, 2, 4, 4, 5, 4, 2, 0, 2, 4, 7, 7, 5, 4, 2, 2, 0, 2, 4, 5, 7, 5, 4, 2, 4, 2, 0, -3, 0, 0, 0, 0]
    semis = {-3: -3, 0: 0, 2: 2, 4: 4, 5: 7, 7: 9}
    idx = (tt / beat).astype(int) % len(tune)
    f0 = 293.66 * 2 ** (np.vectorize(semis.get)(np.array(tune))[idx] / 12)
    def brass(f, detune):
        x = saw(f * (1 + detune)) + saw(f * (1 - detune)) + 0.5 * saw(f * 2)
        return x.astype(np.float32)
    def lowpass(x, fc):
        X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (fq / fc) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)
    env_note = (1 - 0.35 * ((tt % beat) / beat)).astype(np.float32)
    horns = lowpass(brass(f0, 0.004) * env_note, 2600); horns /= np.abs(horns).max() + 1e-9
    bassf = 73.4 * 2 ** (np.array([0, 0, 7, 7, 5, 5, 0, 0])[((tt / (beat * 4)).astype(int)) % 8] / 12)
    tuba = lowpass(saw(bassf).astype(np.float32) * (1 - 0.6 * ((tt % (beat * 2)) / (beat * 2))).astype(np.float32), 500); tuba /= np.abs(tuba).max() + 1e-9
    solo = lowpass(brass(f0 * 2, 0.0) * env_note, 1800); solo /= np.abs(solo).max() + 1e-9
    # wrong tune at the end: slowed to 0.84 and a semitone flat
    f_wrong = 293.66 * 0.94 * 2 ** (np.vectorize(semis.get)(np.array(tune))[((tt / (beat / 0.84)).astype(int)) % len(tune)] / 12)
    wrong = lowpass(brass(f_wrong, 0.012), 2000); wrong /= np.abs(wrong).max() + 1e-9
    st = lambda x: np.stack([x, x * 0.96], 1)
    off = -80
    band_g = automation([(0, -13), (K["you"], -15), (K["r1"], -17), (K["away"], -16), (K["darkW"] - 0.6, -22), (K["darkW"], off), (K["on"] - 0.02, off), (K["on"], -12),
                         (K["pov"], -14), (K["groomNow"] - 0.05, -14), (K["groomNow"], off), (DUR, off)])
    tuba_g = automation([(0, -17), (K["away"], -18), (K["darkW"] - 0.3, -26), (K["darkW"], off), (K["on"] - 0.02, off), (K["on"], -16), (K["groomNow"] - 0.05, -18), (K["groomNow"], off), (DUR, off)])
    solo_g = automation([(0, off), (K["play"], off), (K["play"] + 0.05, -20), (K["turn"] + 1.0, -24), (K["part"] - 0.1, off), (DUR, off)])
    wrong_g = automation([(0, off), (K["groomNow"] + 0.6, off), (K["groomNow"] + 1.2, -15), (K["trumpet"], -13), (DUR - 0.9, -14), (DUR - 0.5, off), (DUR, off)])
    m1 = st(horns) * band_g + st(tuba) * tuba_g + st(solo) * solo_g + st(wrong) * wrong_g
    # dhol + tasha (rolling snare) pattern
    def thump(f0=90, dur=0.4, g=1.0):
        n = int(dur * SR); x = np.arange(n) / SR; f = f0 * (1 + 0.7 * np.exp(-x * 30))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 9); y[:240] += rng.standard_normal(240) * 0.3
        return np.stack([y, y], 1).astype(np.float32) * g
    dh, slap = thump(), thump(190, 0.16)
    def tasha(): return noise_burst(0.07, 1500, 7000, int(rng.integers(1000)), 0.002) * 0.5
    segs = [(0.0, K["darkW"] - 0.2, 0), (K["on"], K["groomNow"] - 0.1, 0), (K["groomNow"] + 0.6, DUR - 0.8, 1)]
    for a, b, slow in segs:
        t0, sp = a, (beat * 2 / (0.84 if slow else 1))
        i = 0
        while t0 < b:
            fade_ = -6 if a == 0 and t0 > K["away"] else 0
            place(dh, t0, -9 + fade_ - 3 * slow); place(slap, t0 + sp * 0.5, -14 + fade_)
            if i % 2: place(slap, t0 + sp * 0.75, -17 + fade_)
            for k in range(4): place(tasha(), t0 + k * sp / 4, -22 + fade_ - (k % 2) * 3)
            t0 += sp; i += 1
    # room: crowd of the baraat (lit), night insects + far dogs (dark)
    lit = automation([(0, 0), (K["away"], -2), (K["darkW"] - 0.1, -8), (K["darkW"], -60), (K["on"] - 0.02, -60), (K["on"], 0), (K["groomNow"], -4), (DUR, -6)])
    crowd = bed("crowd.mp3", "highpass=f=200,lowpass=f=3500") * db(-17)
    dark = automation([(0, -60), (K["darkW"] - 0.05, -60), (K["darkW"] + 0.3, 0), (K["on"] - 0.02, 0), (K["on"], -60), (DUR, -60)])
    hum = bed("hum.mp3", "lowpass=f=250") * db(-17)
    crick = np.zeros((N, 2), np.float32)
    for i in range(int(DUR * 3)):
        place(noise_burst(0.035, 4000, 7000, 300 + i, 0.002) * 0.25, i / 3 + rng.random() * 0.1, -28, buf=crick)
    rb = crowd * lit + (hum + crick) * dark
    # horror score under it all, rising through the dark section
    mu = load("music.mp3"); xf = int(2 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    loop = loop[:N]
    m1 = m1 + loop * automation([(0, -30), (K["away"], -24), (K["darkW"], -15), (K["part"], -12), (K["arm"], -11), (K["take"], -10), (K["on"], -22),
                                   (K["groomNow"], -12), (K["ask"], -13), (DUR - 0.5, -20), (DUR, -40)])
    # ---- cues
    place(boom, 0.04, -12, fo=0.8, maxlen=2.0); place(stinger, 0.0, -14, fo=0.5, maxlen=1.2)
    place(load("stretch.mp3"), 0.25, -15, fo=0.4, maxlen=1.0)                      # his neck jerking over
    place(boom, 1.7, -15, fo=0.6, maxlen=1.2)
    place(stinger, K["tallW"] - 0.03, -12, fo=0.4, maxlen=1.0)
    place(noise_burst(0.35, 800, 6000, 81, 0.02) * 0.6, K["r1"], -14); place(tick, K["r1"] + 0.2, -16)
    place(noise_burst(0.3, 800, 6000, 82, 0.02) * 0.5, K["r2"], -15); place(tick, K["r2"] + 0.15, -16)
    place(stinger, K["r2act"] + 0.9, -14, fo=0.4, maxlen=0.9)
    for i in range(10):                                                               # lamps leaving: footsteps + a hum dropping out
        place(load("stairs.mp3", "lowpass=f=900"), K["away"] + 0.2 + i * 0.3, -21, maxlen=0.25)
    for i in range(6): place(load("button.mp3", "lowpass=f=2000"), K["away"] + 0.4 + i * (K["darkW"] - K["away"] - 0.4) / 6, -19, maxlen=0.3)
    place(load("lights_off.mp3"), K["darkW"] - 0.05, -9, maxlen=1.2); place(boom, K["darkW"], -12, fo=0.6, maxlen=1.6)
    place(heartbeat, K["kept"], -15, fi=0.1, fo=0.3, maxlen=K["turn"] - K["kept"])
    place(noise_burst(1.0, 300, 3000, 83, 0.1) * 0.5, K["turn"] + 0.3, -16)           # flower strands rustle as the head turns
    place(load("stretch.mp3", "asetrate=48000*0.8,aresample=48000"), K["turn"] + 0.3, -13, fo=0.5, maxlen=1.4)
    place(riser, K["noFace"] - 0.05 - len(riser) / SR, -17, fi=1.0, fo=0.004)
    place(noise_burst(0.8, 400, 4000, 84, 0.05) * 0.6, K["part"] + 0.3, -15)
    place(stinger, K["noFace"] - 0.02, -7, fo=0.5, maxlen=1.4); place(boom, K["noFace"], -7, fo=0.8, maxlen=2.4)
    place(load("stretch.mp3", "asetrate=48000*0.7,aresample=48000"), K["arm"] + 0.2, -10, fo=0.5, maxlen=2.0)
    for i in range(8): place(load("tick.mp3", "highpass=f=1500"), K["arm"] + 0.3 + i * 0.2, -20, maxlen=0.15)   # joints
    for i in range(7): place(noise_burst(0.22, 1200, 6000, 90 + i, 0.02) * 0.4, K["circle"] + i * (2 * np.pi / 5.2), -18)  # the note swishing round
    place(whisper, K["circle"] + 0.2, -16, fi=0.2, fo=0.5, maxlen=2.0)
    place(stinger, K["offer"] + 0.6, -11, fo=0.5, maxlen=1.0)
    place(noise_burst(0.25, 600, 5000, 85, 0.01) * 0.8, K["take"] + 0.3, -11); place(boom, K["take"] + 0.35, -10, fo=0.6, maxlen=1.6)
    place(load("lights_off.mp3", "areverse"), K["on"] - 0.25, -14, maxlen=0.3)
    place(stinger, K["on"] - 0.02, -9, fo=0.5, maxlen=1.2); place(boom, K["on"], -10, fo=0.8, maxlen=1.8)
    place(load("door_creak.mp3", "asetrate=48000*0.7,aresample=48000,lowpass=f=1200"), K["kneel"] + 0.1, -12, maxlen=1.4)   # the horse folding
    for i in range(6): place(noise_burst(0.05, 2500, 7000, 120 + i, 0.002) * 0.5, K["kneel"] + 0.2 + i * 0.12, -20)   # its ankle bells
    place(noise_burst(0.9, 300, 3000, 86, 0.05) * 0.7, K["pov"], -12)                # strands falling over your face
    place(load("smile_stinger.mp3"), K["pov"] + 0.5, -12, fo=0.5, maxlen=1.2)
    place(riser, K["groomNow"] - 0.05 - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(stinger, K["groomNow"] - 0.02, -6, fo=0.5, maxlen=1.4); place(boom, K["groomNow"], -6, fo=0.8, maxlen=2.4)
    place(load("smile_stinger.mp3"), K["trumpet"] + 0.2, -11, fo=0.5, maxlen=1.3)
    place(whisper, K["ask"] + 0.4, -15, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -13, fo=0.6, maxlen=1.0)
    return m1, rb


def part13():
    """NIGHT SHIFT S2 Ep 5 — the sleeper coach (NO VOICE). The train IS the score: rumble + paired rail clacks that keep the
    clock, warm coach room (fans, a snore, a far cough) while lit; on the tap everything drops to the clacks alone, the
    lights die with a relay clunk, a long scrape of legs sliding into the berth, a heavy drop when he climbs down, a pen
    scratch, then the lights back on to a wrong slow clack."""
    rng = np.random.default_rng(13)
    clack = noise_burst(0.12, 80, 900, 5, 0.002)
    x = rng.standard_normal(N).astype(np.float32)
    X_ = np.fft.rfft(x); f = np.fft.rfftfreq(N, 1 / SR); X_[(f < 30) | (f > 240)] = 0
    x = np.fft.irfft(X_, N).astype(np.float32); x /= (np.abs(x).max() + 1e-9)
    x *= (0.85 + 0.15 * np.sin(np.arange(N) / SR * 2 * np.pi * 0.9)).astype(np.float32)
    rb = np.stack([x, x], 1) * db(-13)
    t0, per = 0.25, 1.05
    while t0 < DUR:
        slow = t0 > K["twist"]
        place(clack, t0, -15, buf=rb); place(clack, t0 + 0.16, -18, buf=rb); t0 += per * (1.35 if slow else 1)
    rb = rb * automation([(0, 0), (K["tapW"], 0), (K["tapW"] + 0.3, 2), (K["outW"], 3), (K["on"], 3), (K["on"] + 0.1, 0), (DUR - 1, -1), (DUR, -40)])
    # warm coach room while lit: fan whirr (filtered noise with a 9 Hz flutter), snores
    flut = (0.8 + 0.2 * np.sin(np.arange(N) / SR * 2 * np.pi * 9)).astype(np.float32)[:, None]
    room = bed("hum.mp3", "highpass=f=180,lowpass=f=1600") * flut * db(-24)
    room = room * automation([(0, 0), (K["tapW"], 0), (K["outW"] - 0.05, 0), (K["outW"], -50), (K["on"] - 0.02, -50), (K["on"], 0), (DUR, 0)])
    snore = load("whisper.mp3", "lowpass=f=500,asetrate=48000*0.6,aresample=48000")
    for ts in (1.2, 5.0, 16.0): place(snore, ts, -24, fi=0.2, fo=0.5, maxlen=1.6, buf=room)
    rb = rb + room
    mu = load("music.mp3"); xf = int(2 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    m1 = loop[:N] * automation([(0, -22), (K["you"], -24), (K["reach"], -20), (K["empty"], -17), (K["wake"], -15), (K["tapW"], -40),
                                (K["outW"], -40), (K["outW"] + 0.4, -14), (K["climb"], -11), (K["tall"], -10), (K["writes"], -11), (K["on"], -40),
                                (K["on"] + 0.3, -18), (K["twist"], -11), (K["ask"], -13), (DUR - 0.5, -20), (DUR, -40)])
    paper = noise_burst(0.5, 800, 5000, 41, 0.03) * 0.5
    pen = noise_burst(0.35, 1500, 6000, 31, 0.02) * 0.4
    # ---- cues
    place(boom, 0.04, -12, fo=0.8, maxlen=2.0); place(stinger, 0.0, -14, fo=0.5, maxlen=1.2)
    for i in range(3): place(load("tick.mp3", "lowpass=f=1500"), 0.3 + i * 0.12, -18, maxlen=0.15)   # toes cracking
    place(boom, 1.7, -15, fo=0.6, maxlen=1.2)
    place(stinger, K["floorW"] - 0.03, -12, fo=0.4, maxlen=1.0)
    for i in range(6): place(load("stairs.mp3", "lowpass=f=1200"), K["you"] + 0.1 + i * 0.32, -22, maxlen=0.25)
    place(paper, K["r1"], -14); place(tick, K["r1"] + 0.15, -17)
    for i in range(4): place(pen, K["r1act"] + 0.2 + i * 0.5, -17)
    place(paper, K["r2"], -15); place(tick, K["r2"] + 0.1, -17)
    place(stinger, K["r2act"] + 0.4, -14, fo=0.4, maxlen=0.9)
    for i in range(5): place(pen, K["tick"] + 0.1 + i * 0.36, -17)
    for i in range(5): place(load("stairs.mp3", "lowpass=f=1200"), K["reach"] + 0.05 + i * 0.28, -21, maxlen=0.25)
    place(stinger, K["emptyW"] - 0.02, -11, fo=0.4, maxlen=1.0); place(boom, K["emptyW"], -13, fo=0.6, maxlen=1.4)
    for i in range(6): place(load("tick.mp3", "lowpass=f=1200"), K["toes"] + 0.05 + i * 0.25, -16, maxlen=0.12)   # toes on the floor
    place(heartbeat, K["wake"], -15, fi=0.1, fo=0.3, maxlen=K["tapW"] - K["wake"])
    for i in range(3): place(load("tick.mp3", "lowpass=f=900"), K["tapW"] + 0.2 + i * 0.22, -10, maxlen=0.15)       # tap tap tap
    place(boom, K["tapW"] + 0.25, -11, fo=0.6, maxlen=1.6)
    place(lights_off_s := load("lights_off.mp3"), K["outW"] - 0.05, -9, maxlen=1.2); place(boom, K["outW"], -12, fo=0.6, maxlen=1.6)
    place(load("stretch.mp3", "asetrate=48000*0.75,aresample=48000"), K["slide"] + 0.3, -11, fo=0.5, maxlen=2.2)
    place(noise_burst(1.8, 200, 2500, 88, 0.3) * 0.6, K["slide"] + 0.3, -15)              # cloth dragging up the berth edge
    place(riser, K["climb"] + 0.3 - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(door_slam_wood := load("door_slam_wood.mp3", "lowpass=f=700"), K["climb"] + 0.45, -8, maxlen=1.2)   # the drop
    place(boom, K["climb"] + 0.5, -8, fo=0.8, maxlen=2.0)
    place(load("stretch.mp3", "asetrate=48000*0.65,aresample=48000"), K["tall"] - 0.1, -11, fo=0.5, maxlen=1.6)
    place(stinger, K["tall"] - 0.02, -7, fo=0.5, maxlen=1.4)
    place(whisper, K["takes"] + 0.3, -15, fi=0.2, fo=0.5, maxlen=2.0); place(paper, K["takes"] + 1.2, -12)
    for i in range(6): place(pen, K["writes"] + 0.4 + i * 0.4, -12)
    place(stinger, K["yours"] - 0.02, -7, fo=0.5, maxlen=1.4); place(boom, K["yours"], -7, fo=0.8, maxlen=2.4)
    place(load("lights_off.mp3", "areverse"), K["on"] - 0.25, -14, maxlen=0.3)
    place(stinger, K["on"] - 0.02, -10, fo=0.5, maxlen=1.2); place(boom, K["on"], -11, fo=0.8, maxlen=1.6)
    place(load("smile_stinger.mp3"), K["lying"] + 0.4, -13, fo=0.5, maxlen=1.2)
    place(riser, K["twist"] - 0.05 - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(stinger, K["twist"] - 0.02, -6, fo=0.5, maxlen=1.4); place(boom, K["twist"], -6, fo=0.8, maxlen=2.4)
    for i in range(8): place(load("stairs.mp3", "lowpass=f=900"), K["coat"] + 0.3 + i * 0.6, -19, maxlen=0.3)   # his slow steps
    place(load("smile_stinger.mp3"), K["coat"] + 0.3, -12, fo=0.5, maxlen=1.3)
    place(whisper, K["ask"] + 0.4, -15, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -13, fo=0.6, maxlen=1.0)
    return m1, rb


def part14():
    """NIGHT SHIFT S2 Ep 6 — the exam hall (NO VOICE). The hall IS the score: fans, a wall clock ticking every second and forty
    pens scratching while lit; the electric bell rings (hammer at 22 Hz on brass partials), the pens stop, your steps; his pen
    alone keeps scratching; the lights die, bones crack as his back unfolds, then the lights back on to forty pens + one that
    scratches faster and faster (yours)."""
    rng = np.random.default_rng(14)
    tt = np.arange(N) / SR
    # forty pens: band-passed noise, amplitude-modulated by many slow random strokes
    x = rng.standard_normal(N).astype(np.float32)
    X_ = np.fft.rfft(x); f = np.fft.rfftfreq(N, 1 / SR); X_[(f < 2500) | (f > 7500)] = 0
    pens_raw = np.fft.irfft(X_, N).astype(np.float32); pens_raw /= (np.abs(pens_raw).max() + 1e-9)
    env = np.zeros(N, np.float32)
    for k in range(9):
        ph = rng.uniform(0, 6.28); fr = rng.uniform(5, 11)
        env += np.clip(np.sin(tt * fr + ph) * np.sin(tt * rng.uniform(0.3, 0.9) + ph), 0, None).astype(np.float32)
    pens = np.stack([pens_raw * env, pens_raw * env * 0.9], 1) / 3.0
    pens = pens * automation([(0, -14), (K["ring"], -14), (K["ring"] + 0.3, -60), (K["on"] - 0.02, -60), (K["on"], -14), (DUR - 0.5, -16), (DUR, -60)])
    # his pen alone (one stroke pattern), from the bell to the lift
    one = pens_raw * np.clip(np.sin(tt * 9.0), 0, None).astype(np.float32)
    hisp = np.stack([one, one], 1) * automation([(0, -60), (K["ring"] + 0.5, -60), (K["reach"], -22), (K["still"], -17), (K["liftW"], -17), (K["liftW"] + 0.3, -60), (DUR, -60)])
    # yours after the twist: faster and faster
    fast = pens_raw * np.clip(np.sin(tt * 2 * np.pi * (2.0 + np.clip(tt - K["twist"], 0, None) * 0.25)), 0, None).astype(np.float32)
    yourp = np.stack([fast, fast], 1) * automation([(0, -60), (K["twist"] - 0.05, -60), (K["twist"], -13), (DUR - 0.6, -13), (DUR, -60)])
    flut = (0.8 + 0.2 * np.sin(tt * 2 * np.pi * 7)).astype(np.float32)[:, None]
    room = bed("hum.mp3", "highpass=f=150,lowpass=f=1400") * flut * db(-22)
    room = room * automation([(0, 0), (K["outW"] - 0.05, 0), (K["outW"], -40), (K["on"] - 0.02, -40), (K["on"], 0), (DUR, 0)])
    rb = pens + hisp + yourp + room
    mu = load("music.mp3"); xf = int(2 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    m1 = loop[:N] * automation([(0, -22), (K["you"], -24), (K["reach"], -20), (K["still"], -18), (K["face"], -16), (K["liftW"], -40),
                                (K["outW"], -40), (K["outW"] + 0.4, -14), (K["unfold"], -11), (K["tall"], -10), (K["photo"], -11), (K["on"], -40),
                                (K["on"] + 0.3, -18), (K["twist"], -11), (K["ask"], -13), (DUR - 0.5, -20), (DUR, -40)])
    # electric school bell: hammer at 22 Hz on inharmonic brass partials
    bl = int(1.6 * SR); tb = np.arange(bl) / SR
    tone = sum(a * np.sin(2 * np.pi * fr * tb) for fr, a in ((1180, 1.0), (2710, 0.6), (4350, 0.35), (640, 0.4)))
    ham = (0.55 + 0.45 * np.abs(np.sin(np.pi * 22 * tb))) * np.minimum(1, (1.6 - tb) * 3)
    bellS = (tone * ham).astype(np.float32); bellS /= np.abs(bellS).max(); bellS = np.stack([bellS, bellS * 0.95], 1)
    paper = noise_burst(0.5, 800, 5000, 41, 0.03) * 0.5
    clock = load("tick.mp3", "highpass=f=1200")
    # ---- cues
    place(boom, 0.04, -12, fo=0.8, maxlen=2.0); place(stinger, 0.0, -14, fo=0.5, maxlen=1.2)
    for i in range(int(DUR)):
        if not (K["ring"] < i < K["ring"] + 1.5): place(clock, i + 0.5, -21 if (i + 0.5) < K["outW"] or (i + 0.5) > K["on"] else -16, maxlen=0.1)
    place(boom, 1.7, -15, fo=0.6, maxlen=1.2)
    place(stinger, K["tallW"] - 0.03, -12, fo=0.4, maxlen=1.0)
    place(load("stretch.mp3", "asetrate=48000*0.8,aresample=48000"), K["bench"] + 0.1, -16, fo=0.4, maxlen=1.2)
    for i in range(6): place(load("stairs.mp3", "lowpass=f=1200"), K["you"] + 0.1 + i * 0.32, -22, maxlen=0.25)
    place(paper, K["r1"], -14); place(tick, K["r1"] + 0.15, -17)
    place(paper, K["r2"], -15); place(tick, K["r2"] + 0.1, -17)
    place(stinger, K["r2act"] + 0.4, -14, fo=0.4, maxlen=0.9)
    place(bellS, K["ring"], -9)
    for i in range(7): place(paper, K["collect"] + 0.2 + i * 0.5, -18); place(load("stairs.mp3", "lowpass=f=1200"), K["collect"] + 0.1 + i * 0.5, -22, maxlen=0.25)
    place(stinger, K["down"] + 0.9, -12, fo=0.4, maxlen=1.0)
    place(stinger, K["noW"] - 0.02, -11, fo=0.4, maxlen=1.0); place(boom, K["noW"], -13, fo=0.6, maxlen=1.4)
    place(heartbeat, K["face"], -15, fi=0.1, fo=0.3, maxlen=K["liftW"] - K["face"])
    place(noise_burst(0.6, 300, 3000, 77, 0.05) * 0.6, K["liftW"], -14)
    place(boom, K["liftW"] + 0.2, -11, fo=0.6, maxlen=1.6)
    place(load("lights_off.mp3"), K["outW"] - 0.05, -9, maxlen=1.2); place(boom, K["outW"], -12, fo=0.6, maxlen=1.6)
    for i in range(7): place(load("tick.mp3", "lowpass=f=700,asetrate=48000*0.6,aresample=48000"), K["unfold"] + 0.35 + i * 0.2, -9, maxlen=0.2)   # vertebrae
    place(load("stretch.mp3", "asetrate=48000*0.7,aresample=48000"), K["unfold"] + 0.3, -11, fo=0.5, maxlen=1.8)
    place(riser, K["tall"] - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(stinger, K["tall"] - 0.02, -7, fo=0.5, maxlen=1.4); place(boom, K["tall"], -8, fo=0.8, maxlen=2.0)
    place(whisper, K["pen"] + 0.3, -15, fi=0.2, fo=0.5, maxlen=2.0)
    place(paper, K["photo"] + 0.5, -12)
    place(stinger, K["yours"] - 0.02, -7, fo=0.5, maxlen=1.4); place(boom, K["yours"], -7, fo=0.8, maxlen=2.4)
    place(load("lights_off.mp3", "areverse"), K["on"] - 0.25, -14, maxlen=0.3)
    place(stinger, K["on"] - 0.02, -10, fo=0.5, maxlen=1.2); place(boom, K["on"], -11, fo=0.8, maxlen=1.6)
    place(load("smile_stinger.mp3"), K["sitting"] + 0.4, -13, fo=0.5, maxlen=1.2)
    place(riser, K["twist"] - 0.05 - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(stinger, K["twist"] - 0.02, -6, fo=0.5, maxlen=1.4); place(boom, K["twist"], -6, fo=0.8, maxlen=2.4)
    for i in range(8): place(load("stairs.mp3", "lowpass=f=900"), K["badge"] + 0.3 + i * 0.6, -18, maxlen=0.3)
    place(load("smile_stinger.mp3"), K["badge"] + 0.3, -12, fo=0.5, maxlen=1.3)
    place(whisper, K["ask"] + 0.4, -15, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -13, fo=0.6, maxlen=1.0)
    return m1, rb


def part15():
    """NIGHT SHIFT S2 Ep 7 — the mela giant wheel (NO VOICE). The mela IS the score: crowd, a tinny loudspeaker tune (square
    tones through a horn band-pass, slightly wobbly), the wheel's motor + creak. Everyone leaves, the tune and crowd thin out;
    the neck creaks down; the bulbs die with a clunk, the wheel turns by itself (slowed creak loop); bulbs back on to the
    crowd + tune again, the tune now a semitone flat (wrong)."""
    tt = np.arange(N) / SR
    # loudspeaker tune: 8-note phrase on square-ish tones, 150 BPM, horn band-pass
    notes = [0, 4, 7, 9, 7, 4, 2, 4, 5, 9, 12, 9, 7, 5, 4, 2]
    beat = 0.4; base = 523.25
    flat = np.where(tt > K["onW"], 2 ** (-1 / 12), 1.0)
    idx = (tt / beat).astype(int) % len(notes)
    fr = base * 2 ** (np.array(notes)[idx] / 12) * flat * (1 + 0.004 * np.sin(tt * 2 * np.pi * 5))
    ph = np.cumsum(2 * np.pi * fr / SR)
    tone = np.tanh(np.sin(ph) * 3) * (0.6 + 0.4 * np.exp(-((tt % beat) / 0.12)))
    tune = tone.astype(np.float32)
    proc = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af",
                           "highpass=f=700,lowpass=f=3200,aecho=0.8:0.5:120:0.3", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                          input=tune.tobytes(), capture_output=True, check=True)
    tune = np.frombuffer(proc.stdout, np.float32).copy(); tune = np.pad(tune, (0, max(0, N - len(tune))))[:N]
    tune /= (np.abs(tune).max() + 1e-9); tune = np.stack([tune, tune * 0.92], 1)
    tune = tune * automation([(0, -24), (K["off"], -24), (K["stays"], -32), (K["neck"], -40), (K["neck"] + 1, -60), (K["onW"] - 0.02, -60), (K["onW"], -26), (DUR, -28)])
    crowdb = bed("crowd.mp3", "highpass=f=120") * automation([(0, -16), (K["off"], -16), (K["stays"], -34), (K["neck"], -60), (K["onW"] - 0.02, -60), (K["onW"], -17), (K["twist"], -22), (DUR, -20)])
    mot = bed("motor.mp3", "lowpass=f=900") * automation([(0, -26), (K["off"], -26), (K["off"] + 1, -60), (K["turns"], -60), (K["turns"] + 0.6, -20), (K["sits"], -24), (K["onW"], -26), (DUR, -26)])
    rb = tune + crowdb + mot
    mu = load("music.mp3"); xf = int(2 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    m1 = loop[:N] * automation([(0, -30), (K["you"], -30), (K["stays"], -20), (K["neck"], -17), (K["teeth"], -15), (K["takeW"], -40),
                                (K["outW"], -40), (K["outW"] + 0.4, -14), (K["turns"], -12), (K["wraps"], -10), (K["sits"], -11), (K["onW"], -40),
                                (K["onW"] + 0.3, -22), (K["twist"], -11), (K["ask"], -13), (DUR - 0.5, -20), (DUR, -40)])
    creak = load("door_creak.mp3", "asetrate=48000*0.7,aresample=48000")
    paper = noise_burst(0.35, 800, 5000, 51, 0.02) * 0.5
    # ---- cues
    place(boom, 0.04, -13, fo=0.8, maxlen=2.0); place(stinger, 0.0, -15, fo=0.5, maxlen=1.2)
    place(boom, 1.7, -15, fo=0.6, maxlen=1.2)
    place(creak, K["hang"] + 0.1, -14, fo=0.4, maxlen=1.6)
    place(stinger, K["groundW"] - 0.03, -12, fo=0.4, maxlen=1.0)
    place(load("button.mp3"), K["you"] + 0.4, -16)
    place(paper, K["r1"], -14); place(tick, K["r1"] + 0.15, -17)
    for i in range(3): place(paper, K["r1act"] + 0.2 + 0.61 + i * 1.11, -13)
    place(paper, K["r2"], -15); place(tick, K["r2"] + 0.1, -17)
    place(stinger, K["r2act"] + 0.5, -14, fo=0.4, maxlen=0.9)
    place(load("lock_denied.mp3"), K["off"] + 0.2, -18, maxlen=0.6)
    for i in range(6): place(load("stairs.mp3", "lowpass=f=1500"), K["off"] + 0.3 + i * 0.35, -22, maxlen=0.25)
    place(creak, K["stays"] + 0.3, -14, fo=0.5, maxlen=2.0); place(stinger, K["stays"] + 1.2, -13, fo=0.4, maxlen=1.0)
    place(load("stretch.mp3", "asetrate=48000*0.75,aresample=48000"), K["neck"] + 0.2, -13, fo=0.5, maxlen=2.0)
    place(creak, K["neck"] + 1.0, -15, fo=0.5, maxlen=1.6)
    place(stinger, K["boothW"] - 0.02, -10, fo=0.4, maxlen=1.2); place(boom, K["boothW"], -11, fo=0.6, maxlen=1.6)
    place(stinger, K["tkW"] - 0.02, -11, fo=0.4, maxlen=1.0); place(boom, K["tkW"], -13, fo=0.6, maxlen=1.4)
    place(heartbeat, K["every"], -15, fi=0.1, fo=0.3, maxlen=K["takeW"] - K["every"])
    place(paper, K["takeW"], -10); place(boom, K["takeW"] + 0.15, -11, fo=0.6, maxlen=1.6)
    place(load("lights_off.mp3"), K["outW"] - 0.05, -9, maxlen=1.2); place(boom, K["outW"], -12, fo=0.6, maxlen=1.6)
    for i in range(4): place(creak, K["turns"] + 0.3 + i * 1.0, -12, fo=0.3, maxlen=0.9)
    place(load("stretch.mp3", "asetrate=48000*0.6,aresample=48000"), K["wraps"] + 0.1, -10, fo=0.5, maxlen=2.0)
    place(riser, K["wraps"] - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(stinger, K["wraps"] - 0.02, -7, fo=0.5, maxlen=1.4); place(boom, K["wraps"], -8, fo=0.8, maxlen=2.0)
    place(whisper, K["lifts"] + 0.3, -14, fi=0.2, fo=0.5, maxlen=2.0)
    place(load("door_slam.mp3", "lowpass=f=2000"), K["sits"] + 0.3, -11, maxlen=1.0)
    place(stinger, K["seat"] - 0.02, -8, fo=0.5, maxlen=1.4); place(boom, K["seat"], -8, fo=0.8, maxlen=2.0)
    place(load("lights_off.mp3", "areverse"), K["onW"] - 0.25, -14, maxlen=0.3)
    place(stinger, K["onW"] - 0.02, -10, fo=0.5, maxlen=1.2); place(boom, K["onW"], -11, fo=0.8, maxlen=1.6)
    place(load("smile_stinger.mp3"), K["cabin"] + 0.8, -13, fo=0.5, maxlen=1.2)
    place(riser, K["twist"] - 0.05 - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(stinger, K["twist"] - 0.02, -6, fo=0.5, maxlen=1.4); place(boom, K["twist"], -6, fo=0.8, maxlen=2.4)
    place(paper, K["capW"] + 0.2, -14); place(load("smile_stinger.mp3"), K["capW"] + 0.3, -12, fo=0.5, maxlen=1.3)
    place(whisper, K["ask"] + 0.4, -15, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -13, fo=0.6, maxlen=1.0)
    return m1, rb


def part16():
    """NIGHT SHIFT S2 Ep 8 (season finale) — the wedding family photo (NO VOICE). The reception IS the score: a synth shehnai
    over a dhol groove + the crowd, flash charge whines and shutters at every photo. Lights out = the band and crowd cut;
    the flash fires by itself (whine, pop, shutter) as he bends closer. Lights back = the band again, slower and a
    semitone flat (wrong); the gallery twist on a stinger."""
    tt = np.arange(N) / SR
    rng = np.random.default_rng(16)
    TL = {L["id"]: L for L in T["lines"]}
    # shehnai: saw through a reed band-pass, vibrato, a phrase on a Bhairav-ish scale
    scale = [0, 1, 4, 5, 7, 8, 11, 12]
    phrase = [4, 5, 4, 3, 2, 3, 4, 7, 6, 5, 4, 3, 2, 1, 0, 0]
    wrong = tt > K["onW"]
    beat = np.where(wrong, 0.52, 0.42)
    pos = np.cumsum(1.0 / (beat * SR))
    idx = pos.astype(int) % len(phrase)
    base = 293.66 * np.where(wrong, 2 ** (-1 / 12), 1.0)
    fr = base * 2 ** (np.array(scale)[np.array(phrase)[idx]] / 12) * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * tt))
    ph = np.cumsum(fr / SR)
    reed = (2 * (ph % 1) - 1) + 0.5 * (2 * ((ph * 2) % 1) - 1)
    env = 0.55 + 0.45 * np.minimum(1, (pos % 1) / 0.08)
    sh = (reed * env).astype(np.float32)
    proc = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af",
                           "highpass=f=450,lowpass=f=3400,equalizer=f=1200:t=q:w=1:g=5,aecho=0.8:0.4:90:0.25", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                          input=sh.tobytes(), capture_output=True, check=True)
    sh = np.frombuffer(proc.stdout, np.float32).copy(); sh = np.pad(sh, (0, max(0, N - len(sh))))[:N]
    sh /= np.abs(sh).max() + 1e-9; sh = np.stack([sh * 0.95, sh], 1)
    # dhol: pitch-dropping thumps on the groove (ta . dha ta . dha)
    def thump(f0=95, dur=0.42):
        n = int(dur * SR); x = np.arange(n) / SR; f = f0 * (1 + 0.6 * np.exp(-x * 30))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 9); y[:200] += rng.standard_normal(200) * 0.3
        return np.stack([y, y], 1).astype(np.float32)
    dh, slap = thump(), thump(190, 0.16)
    dhol = np.zeros((N, 2), np.float32)
    t0 = 0.0
    while t0 < DUR:
        live = t0 < K["outW"] or t0 > K["onW"]
        if live:
            b = 0.52 if t0 > K["onW"] else 0.42
            for k, (x, g) in enumerate([(dh, 0), (slap, -6), (slap, -8), (dh, -3)]):
                place(x, t0 + k * b / 2, g, buf=dhol)
            t0 += 2 * b
        else:
            t0 += 0.1
    band_gate = automation([(0, -19), (K["you"], -21), (K["r1"], -25), (K["flash"], -24), (K["nobody"], -28), (K["uncle"], -32),
                            (K["outW"] - 0.02, -34), (K["outW"], -80), (K["onW"] - 0.02, -80), (K["onW"], -22), (K["twist"], -27), (K["ask"], -28), (DUR, -30)])
    m0 = (sh + dhol * db(-2)) * band_gate
    crowdb = bed("crowd.mp3", "highpass=f=120") * automation([(0, -20), (K["you"], -22), (K["nobody"], -26), (K["outW"] - 0.02, -28), (K["outW"], -70),
                                                              (K["onW"] - 0.02, -70), (K["onW"], -21), (K["twist"], -26), (DUR, -24)])
    hum = bed("hum.mp3", "lowpass=f=320") * automation([(0, -40), (K["outW"], -40), (K["outW"] + 0.05, -80), (K["onW"], -80), (K["onW"] + 0.05, -40), (DUR, -40)])
    rb = crowdb + hum
    mu = load("music.mp3"); xf = int(2 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    m1 = loop[:N] * automation([(0, -40), (K["cut"], -40), (K["cut"] + 0.4, -24), (K["nobody"], -20), (K["every"], -17), (K["uncle"], -15),
                                (K["outW"], -40), (K["fires"], -18), (K["closer"], -14), (K["lens"], -11), (K["take"], -12), (K["onW"], -40),
                                (K["behind"], -22), (K["twist"], -12), (K["vest"], -15), (K["ask"], -16), (DUR - 0.5, -22), (DUR, -40)])
    # camera: flash charge whine + pop + shutter
    def charge(dur=0.55):
        n = int(dur * SR); x = np.arange(n) / SR; f = 2500 + 7000 * (x / dur) ** 0.6
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, x / 0.05) * 0.5
        return np.stack([y, y], 1).astype(np.float32)
    ch = charge(); pop = noise_burst(0.12, 2000, 12000, 7, 0.002)
    def photo(t, g=0):
        place(ch, t - 0.55, -30 + g, fi=0.05, fo=0.01); place(pop, t, -16 + g); place(shutter, t + 0.01, -12 + g, maxlen=0.5)
    paper = noise_burst(0.35, 800, 5000, 51, 0.02) * 0.5
    # ---- cues
    place(boom, 0.04, -14, fo=0.8, maxlen=2.0); place(stinger, 0.3, -16, fo=0.5, maxlen=1.2)
    place(boom, 1.7, -16, fo=0.6, maxlen=1.2)
    place(stinger, K["tallerW"] - 0.03, -12, fo=0.4, maxlen=1.0)
    photo(K["you"] + 0.9, -2)
    place(paper, K["r1"], -14); place(tick, K["r1"] + 0.15, -17)
    for i in range(10): place(tick_soft, K["r1act"] + i * 0.16, -20)
    place(paper, K["r2"], -15); place(tick, K["r2"] + 0.1, -17)
    place(stinger, K["r2act"] + 0.6, -14, fo=0.4, maxlen=0.9)
    for i in range(5): place(load("stairs.mp3", "lowpass=f=1500"), K["step"] + 0.2 + i * 0.4, -22, maxlen=0.25)
    for i in range(10): place(tick_soft, K["kept"] + i * 0.08, -21)
    place(load("ding.mp3"), K["kept"] + 1.0, -20)
    photo(K["flash"] + 0.05, 2)
    place(stinger, K["cutW"] - 0.02, -10, fo=0.4, maxlen=1.2); place(boom, K["cutW"], -12, fo=0.6, maxlen=1.6)
    place(whisper, K["nobody"] + 0.5, -18, fi=0.2, fo=0.5, maxlen=1.8)
    place(stinger, K["who"] + 0.6, -14, fo=0.4, maxlen=1.0)
    place(heartbeat, K["every"], -16, fi=0.1, fo=0.3, maxlen=K["out"] - K["every"])
    place(load("stretch.mp3", "asetrate=48000*0.7,aresample=48000"), K["uncle"] + 1.2, -14, fo=0.5, maxlen=2.0)
    place(load("lights_off.mp3"), K["outW"] - 0.05, -9, maxlen=1.2); place(boom, K["outW"], -12, fo=0.6, maxlen=1.6)
    strobes = [K["f1"], K["f2"], K["closer"] + 0.25, TL[12]["words"][2]["start"], TL[12]["words"][4]["start"], K["lens"] + 0.1]
    for i, s in enumerate(strobes): photo(s, -1 + i * 0.8); place(boom, s, -16 + i, fo=0.5, maxlen=1.0)
    place(load("stretch.mp3", "asetrate=48000*0.6,aresample=48000"), K["closer"] + 0.4, -12, fo=0.5, maxlen=2.2)
    place(riser, K["lens"] + 0.1 - len(riser) / SR, -15, fi=1.0, fo=0.004)
    place(stinger, K["lens"] + 0.08, -7, fo=0.5, maxlen=1.4); place(boom, K["lens"] + 0.1, -8, fo=0.8, maxlen=2.0)
    place(load("smile_stinger.mp3"), K["lens"] + 0.9, -13, fo=0.5, maxlen=1.2)
    place(load("stretch.mp3"), K["take"] + 0.2, -15, fo=0.5, maxlen=1.2); place(load("button.mp3"), K["take"] + 1.4, -14)
    place(load("lights_off.mp3", "areverse"), K["onW"] - 0.25, -14, maxlen=0.3)
    place(stinger, K["onW"] - 0.02, -10, fo=0.5, maxlen=1.2); place(boom, K["onW"], -11, fo=0.8, maxlen=1.6)
    place(stinger, K["behind"] + 1.3, -10, fo=0.5, maxlen=1.2)
    place(riser, K["twist"] - 0.05 - len(riser) / SR, -16, fi=1.0, fo=0.004)
    photo(K["twist"], 0); place(stinger, K["twist"] - 0.02, -6, fo=0.5, maxlen=1.4); place(boom, K["twist"], -6, fo=0.8, maxlen=2.4)
    for i in range(8): place(tick_soft, K["twist"] + 0.2 + i * 0.15, -19)
    photo(K["vestW"] + 0.3, 0); place(load("smile_stinger.mp3"), K["vestW"] + 0.5, -12, fo=0.5, maxlen=1.3)
    photo(K["ask"] + 0.8, -3); photo(K["ask"] + 2.2, -5)
    place(whisper, K["ask"] + 0.4, -16, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -13, fo=0.6, maxlen=1.0)
    return m1 + m0, rb


def part17():
    """NIGHT SHIFT S3 Ep 1 — the mehndi night (NO VOICE). The sangeet IS the score: a dholak groove, a reedy harmonium tune on
    a Kafi-ish scale, the women's 'ooh' pad, clapping on the off-beats and bangles. Lights out = everything cuts; in the dark
    only crickets, the diya, and her bangles jingling nearer; the drag across the floor. Lights back = the groove slower and a
    semitone flat (wrong); the twist on a stinger."""
    tt = np.arange(N) / SR
    rng = np.random.default_rng(17)
    wrong = tt > K["onW"]
    def lowpass(x, fc):
        X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (fq / fc) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)
    # harmonium: two detuned pulse-ish saws + octave, phrase on a Kafi-ish scale, 8th notes
    scale = [0, 2, 3, 5, 7, 9, 10, 12, 14]
    phrase = [4, 4, 5, 4, 3, 2, 3, 4, 2, 1, 2, 3, 2, 1, 0, 0, 4, 5, 6, 7, 6, 5, 4, 4, 3, 2, 3, 4, 2, 1, 0, 0]
    beat = np.where(wrong, 0.31, 0.25)
    pos = np.cumsum(1.0 / (beat * SR)); idx = pos.astype(int) % len(phrase)
    base = 261.63 * np.where(wrong, 2 ** (-1 / 12), 1.0)
    fr = base * 2 ** (np.array(scale)[np.array(phrase)[idx]] / 12)
    ph1 = np.cumsum(fr * 1.003 / SR); ph2 = np.cumsum(fr * 0.997 / SR); ph3 = np.cumsum(fr * 2 / SR)
    harm = ((2 * (ph1 % 1) - 1) + (2 * (ph2 % 1) - 1) + 0.4 * np.sign(np.sin(2 * np.pi * ph3))).astype(np.float32)
    harm *= (0.6 + 0.4 * np.minimum(1, (pos % 1) / 0.06)).astype(np.float32)
    harm = lowpass(harm, 2200); harm /= np.abs(harm).max() + 1e-9
    drone_f = base * 0.5
    drone = lowpass((2 * ((np.cumsum(drone_f / SR)) % 1) - 1).astype(np.float32) + 0.6 * (2 * ((np.cumsum(drone_f * 1.5 / SR)) % 1) - 1).astype(np.float32), 900)
    drone /= np.abs(drone).max() + 1e-9
    # 'ooh' pad: women's voices, sine stacks with vibrato on the chord root/fifth/octave
    vib = 1 + 0.008 * np.sin(2 * np.pi * 5.2 * tt)
    pad = np.zeros(N, np.float32)
    for m, g in [(1, 1), (1.5, 0.6), (2, 0.5), (2.5, 0.25)]:
        pad += (g * np.sin(2 * np.pi * np.cumsum(base * m * vib / SR))).astype(np.float32)
    pad *= (0.7 + 0.3 * np.sin(2 * np.pi * tt / 4)).astype(np.float32); pad /= np.abs(pad).max() + 1e-9
    st = lambda x, w=0.96: np.stack([x, x * w], 1)
    # dholak + claps + bangles on the groove
    def thump(f0=110, dur=0.3):
        n = int(dur * SR); x = np.arange(n) / SR; f = f0 * (1 + 0.6 * np.exp(-x * 35))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 12); y[:200] += rng.standard_normal(200) * 0.3
        return np.stack([y, y], 1).astype(np.float32)
    dh, ta = thump(), thump(260, 0.12)
    clap = lambda sd: noise_burst(0.09, 900, 5000, sd, 0.002)
    bang = lambda sd: noise_burst(0.12, 5000, 11000, sd, 0.001) * 0.6
    groove = np.zeros((N, 2), np.float32)
    t0, i = 0.0, 0
    while t0 < DUR:
        live = t0 < K["outW"] - 0.05 or t0 > K["onW"]
        b = 0.31 if t0 > K["onW"] else 0.25
        if live:
            place(dh, t0, 0, buf=groove); place(ta, t0 + b, -5, buf=groove); place(ta, t0 + 1.5 * b, -8, buf=groove); place(dh, t0 + 2 * b, -3, buf=groove); place(ta, t0 + 3 * b, -6, buf=groove)
            place(clap(100 + i), t0 + b, -9, buf=groove); place(clap(300 + i), t0 + 3 * b, -9, buf=groove)
            if i % 2 == 0: place(bang(500 + i), t0 + 2 * b + 0.02, -14, buf=groove)
            t0 += 4 * b; i += 1
        else:
            t0 += 0.1
    off = -80
    g_band = automation([(0, -18), (K["you"], -20), (K["r1"], -23), (K["waiting"], -25), (K["nobody"], -28), (K["every"], -30),
                         (K["outW"] - 0.04, -31), (K["outW"], off), (K["onW"] - 0.02, off), (K["onW"], -21), (K["twist"], -27), (K["ask"], -28), (DUR, -30)])
    g_pad = automation([(0, -30), (K["waiting"], -28), (K["every"], -26), (K["outW"] - 0.04, -26), (K["outW"], off), (K["onW"], off), (K["onW"] + 0.05, -26), (DUR, -27)])
    m0 = (st(harm) + st(drone, 1.0) * db(-6) + groove * db(-1)) * g_band + st(pad, 0.9) * g_pad
    crowdb = bed("crowd.mp3", "highpass=f=150") * automation([(0, -22), (K["you"], -24), (K["nobody"], -26), (K["outW"] - 0.02, -28), (K["outW"], -70),
                                                              (K["onW"] - 0.02, -70), (K["onW"], -23), (K["twist"], -27), (DUR, -25)])
    dark = automation([(0, -80), (K["outW"], -80), (K["outW"] + 0.3, 0), (K["onW"] - 0.02, 0), (K["onW"], -80), (DUR, -80)])
    hum = bed("hum.mp3", "lowpass=f=260") * db(-22)
    crick = np.zeros((N, 2), np.float32)
    for j in range(int(DUR * 3)):
        place(noise_burst(0.035, 4000, 7000, 700 + j, 0.002) * 0.25, j / 3 + rng.random() * 0.1, -27, buf=crick)
    rb = crowdb + (hum + crick) * dark
    mu = load("music.mp3"); xf = int(2 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    m1 = loop[:N] * automation([(0, -40), (K["r2act"], -40), (K["r2act"] + 0.5, -28), (K["waiting"], -24), (K["nobody"], -20), (K["every"], -18), (K["hide"], -16),
                                (K["outW"], -40), (K["cone"], -17), (K["grip"], -13), (K["pull"], -11), (K["onW"], -40),
                                (K["beside"], -22), (K["twist"], -12), (K["hold"], -15), (K["ask"], -16), (DUR - 0.5, -22), (DUR, -40)])
    paper = noise_burst(0.35, 800, 5000, 71, 0.02) * 0.5
    scratch = lambda sd, d=0.5: noise_burst(d, 2500, 8000, sd, 0.05) * 0.35
    # ---- cues
    place(boom, 0.04, -14, fo=0.8, maxlen=2.0)
    place(load("stretch.mp3"), 0.2, -13, fo=0.4, maxlen=1.0)                                  # the arm swinging forward
    for j in range(5): place(bang(900 + j), 0.48 + j * 0.03, -10)                              # her bangles as the palm lands
    place(load("door_slam_wood.mp3", "lowpass=f=900"), 0.5, -18, maxlen=0.5)                    # palm slap on the cushion
    place(boom, 1.7, -16, fo=0.6, maxlen=1.2)
    place(stinger, K["acrossW"] - 0.03, -12, fo=0.4, maxlen=1.0)
    for j in range(4): place(load("tick.mp3", "highpass=f=1500"), K["across"] + 0.4 + j * 0.45, -20, maxlen=0.15)   # joints
    place(paper, K["r1"], -14); place(tick, K["r1"] + 0.15, -17)
    for j in range(5): place(scratch(60 + j, 0.35), K["r1act"] + j * 0.44, -19)
    place(paper, K["r2"], -15); place(tick, K["r2"] + 0.1, -17)
    place(stinger, K["r2act"] + 0.5, -14, fo=0.4, maxlen=0.9)
    for j in range(3): place(scratch(70 + j, 0.3), K["finish"] + j * 0.4, -20)
    place(load("ding.mp3"), K["kept"] + 0.6, -20)
    for j in range(6): place(bang(950 + j), K["waiting"] + 0.6 + j * 0.5, -17)                 # fingers flexing, bangles
    place(stinger, K["cushion"] + 0.15, -12, fo=0.4, maxlen=1.0)
    place(whisper, K["nobody"] + 0.4, -18, fi=0.2, fo=0.5, maxlen=1.8)
    place(stinger, K["whose"] + 0.5, -13, fo=0.4, maxlen=1.0)
    place(heartbeat, K["every"], -16, fi=0.1, fo=0.3, maxlen=K["out"] - K["every"])
    place(scratch(80, 1.6), K["every"] + 0.3, -18); place(scratch(81, 1.4), K["hide"] + 0.2, -16)
    place(load("lights_off.mp3"), K["outW"] - 0.05, -9, maxlen=1.2); place(boom, K["outW"], -12, fo=0.6, maxlen=1.6)
    place(scratch(82, 2.2), K["cone"] + 0.3, -13); place(scratch(83, 1.6), K["self"] + 0.1, -11)
    place(stinger, K["self"], -11, fo=0.4, maxlen=1.0)
    for j in range(10): place(bang(1000 + j), K["cone"] + 0.4 + j * 0.3, -24 + j * 0.9)     # her bangles, nearer
    place(load("stretch.mp3", "asetrate=48000*0.7,aresample=48000"), K["grip"] + 0.3, -12, fo=0.5, maxlen=1.8)
    place(stinger, K["wrist"] + 0.05, -8, fo=0.5, maxlen=1.2); place(boom, K["wrist"] + 0.1, -9, fo=0.6, maxlen=1.6)
    place(noise_burst(2.4, 150, 1500, 84, 0.3) * 0.9, K["pull"] + 0.1, -10, fo=0.4)            # dragged across the floor
    place(load("stretch.mp3", "asetrate=48000*0.6,aresample=48000"), K["pull"] + 0.2, -12, fo=0.5, maxlen=2.2)
    place(riser, K["across2"] + 0.9 - len(riser) / SR, -14, fi=1.0, fo=0.004)
    place(load("smile_stinger.mp3"), K["across2"] + 0.9, -9, fo=0.5, maxlen=1.2); place(boom, K["across2"] + 0.9, -9, fo=0.8, maxlen=1.8)
    place(load("lights_off.mp3", "areverse"), K["onW"] - 0.25, -14, maxlen=0.3)
    place(stinger, K["onW"] - 0.02, -10, fo=0.5, maxlen=1.2); place(boom, K["onW"], -11, fo=0.8, maxlen=1.6)
    for j in range(8): place(clap(1100 + j), K["beside"] + 0.3 + j * 0.31, -14)                 # everyone clapping for you
    place(stinger, K["back"] + 0.3, -12, fo=0.5, maxlen=1.0)
    place(riser, K["twist"] - 0.05 - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(stinger, K["twist"] - 0.02, -6, fo=0.5, maxlen=1.4); place(boom, K["twist"], -6, fo=0.8, maxlen=2.4)
    for j in range(6): place(bang(1200 + j), K["hold"] + 0.2 + j * 0.07, -12)
    place(load("smile_stinger.mp3"), K["letgo"] + 0.2, -12, fo=0.5, maxlen=1.3)
    place(whisper, K["ask"] + 0.4, -16, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -13, fo=0.6, maxlen=1.0)
    return m1 + m0, rb


def part18():
    """NIGHT SHIFT S3 Ep 2 — the haldi morning (NO VOICE). Same sangeet engine as part17 (dholak, harmonium, 'ooh' pad, claps,
    bangles) in a brighter key + morning birds. The chadar drop does NOT cut to silence: the band goes muffled (lowpassed, far) as
    if heard through cloth, with her breathing close; the lift brings it back slower and a semitone flat. Original notes: The sangeet IS the score: a dholak groove, a reedy harmonium tune on
    a Kafi-ish scale, the women's 'ooh' pad, clapping on the off-beats and bangles. Lights out = everything cuts; in the dark
    only crickets, the diya, and her bangles jingling nearer; the drag across the floor. Lights back = the groove slower and a
    semitone flat (wrong); the twist on a stinger."""
    tt = np.arange(N) / SR
    rng = np.random.default_rng(18)
    wrong = tt > K["liftW"]
    def lowpass(x, fc):
        X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (fq / fc) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)
    # harmonium: two detuned pulse-ish saws + octave, phrase on a Kafi-ish scale, 8th notes
    scale = [0, 2, 3, 5, 7, 9, 10, 12, 14]
    phrase = [4, 4, 5, 4, 3, 2, 3, 4, 2, 1, 2, 3, 2, 1, 0, 0, 4, 5, 6, 7, 6, 5, 4, 4, 3, 2, 3, 4, 2, 1, 0, 0]
    beat = np.where(wrong, 0.31, 0.25)
    pos = np.cumsum(1.0 / (beat * SR)); idx = pos.astype(int) % len(phrase)
    base = 293.66 * np.where(wrong, 2 ** (-1 / 12), 1.0)
    fr = base * 2 ** (np.array(scale)[np.array(phrase)[idx]] / 12)
    ph1 = np.cumsum(fr * 1.003 / SR); ph2 = np.cumsum(fr * 0.997 / SR); ph3 = np.cumsum(fr * 2 / SR)
    harm = ((2 * (ph1 % 1) - 1) + (2 * (ph2 % 1) - 1) + 0.4 * np.sign(np.sin(2 * np.pi * ph3))).astype(np.float32)
    harm *= (0.6 + 0.4 * np.minimum(1, (pos % 1) / 0.06)).astype(np.float32)
    harm = lowpass(harm, 2200); harm /= np.abs(harm).max() + 1e-9
    drone_f = base * 0.5
    drone = lowpass((2 * ((np.cumsum(drone_f / SR)) % 1) - 1).astype(np.float32) + 0.6 * (2 * ((np.cumsum(drone_f * 1.5 / SR)) % 1) - 1).astype(np.float32), 900)
    drone /= np.abs(drone).max() + 1e-9
    # 'ooh' pad: women's voices, sine stacks with vibrato on the chord root/fifth/octave
    vib = 1 + 0.008 * np.sin(2 * np.pi * 5.2 * tt)
    pad = np.zeros(N, np.float32)
    for m, g in [(1, 1), (1.5, 0.6), (2, 0.5), (2.5, 0.25)]:
        pad += (g * np.sin(2 * np.pi * np.cumsum(base * m * vib / SR))).astype(np.float32)
    pad *= (0.7 + 0.3 * np.sin(2 * np.pi * tt / 4)).astype(np.float32); pad /= np.abs(pad).max() + 1e-9
    st = lambda x, w=0.96: np.stack([x, x * w], 1)
    # dholak + claps + bangles on the groove
    def thump(f0=110, dur=0.3):
        n = int(dur * SR); x = np.arange(n) / SR; f = f0 * (1 + 0.6 * np.exp(-x * 35))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 12); y[:200] += rng.standard_normal(200) * 0.3
        return np.stack([y, y], 1).astype(np.float32)
    dh, ta = thump(), thump(260, 0.12)
    clap = lambda sd: noise_burst(0.09, 900, 5000, sd, 0.002)
    bang = lambda sd: noise_burst(0.12, 5000, 11000, sd, 0.001) * 0.6
    groove = np.zeros((N, 2), np.float32)
    t0, i = 0.0, 0
    while t0 < DUR:
        live = True
        b = 0.31 if t0 > K["liftW"] else 0.25
        if live:
            place(dh, t0, 0, buf=groove); place(ta, t0 + b, -5, buf=groove); place(ta, t0 + 1.5 * b, -8, buf=groove); place(dh, t0 + 2 * b, -3, buf=groove); place(ta, t0 + 3 * b, -6, buf=groove)
            place(clap(100 + i), t0 + b, -9, buf=groove); place(clap(300 + i), t0 + 3 * b, -9, buf=groove)
            if i % 2 == 0: place(bang(500 + i), t0 + 2 * b + 0.02, -14, buf=groove)
            t0 += 4 * b; i += 1
        else:
            t0 += 0.1
    off = -80
    g_band = automation([(0, -18), (K["you"], -20), (K["r1"], -23), (K["smile"], -25), (K["nobody"], -28), (K["every"], -30),
                         (K["dropW"] - 0.04, -31), (K["dropW"], off), (K["liftW"] - 0.02, off), (K["liftW"], -21), (K["twist"], -27), (K["ask"], -28), (DUR, -30)])
    g_pad = automation([(0, -30), (K["smile"], -28), (K["every"], -26), (K["dropW"] - 0.04, -26), (K["dropW"], off), (K["liftW"], off), (K["liftW"] + 0.05, -26), (DUR, -27)])
    m0 = (st(harm) + st(drone, 1.0) * db(-6) + groove * db(-1)) * g_band + st(pad, 0.9) * g_pad
    muff_src = st(lowpass(harm + drone * 0.5, 380)) + np.stack([lowpass(groove[:, 0], 300), lowpass(groove[:, 1], 300)], 1)
    m0 = m0 + muff_src * automation([(0, -80), (K["dropW"], -80), (K["dropW"] + 0.5, -24), (K["liftW"] - 0.05, -26), (K["liftW"], -80), (DUR, -80)])
    crowdb = bed("crowd.mp3", "highpass=f=150") * automation([(0, -22), (K["you"], -24), (K["nobody"], -26), (K["dropW"] - 0.02, -28), (K["dropW"], -70),
                                                              (K["liftW"] - 0.02, -70), (K["liftW"], -23), (K["twist"], -27), (DUR, -25)])
    dark = automation([(0, -80), (K["dropW"], -80), (K["dropW"] + 0.3, 0), (K["liftW"] - 0.02, 0), (K["liftW"], -80), (DUR, -80)])
    hum = bed("hum.mp3", "lowpass=f=260") * db(-22)
    crick = np.zeros((N, 2), np.float32)
    for j in range(int(DUR * 1.4)):
        n = int(0.09 * SR); x = np.arange(n) / SR; f = 3200 + 1400 * np.sin(2 * np.pi * (14 + rng.random() * 8) * x)
        y = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 30) * np.minimum(1, x / 0.004)).astype(np.float32)
        place(np.stack([y, y * 0.8], 1), j / 1.4 + rng.random() * 0.5, -30, buf=crick)
    breath = automation([(0, -80), (K["dropW"] + 0.4, -80), (K["dropW"] + 1.0, -4), (K["liftW"] - 0.05, -2), (K["liftW"], -80), (DUR, -80)])
    rb = crowdb + crick * automation([(0, 0), (K["dropW"], 0), (K["dropW"] + 0.3, -12), (K["liftW"], -12), (K["liftW"] + 0.2, 0), (DUR, 0)]) + hum * dark * db(-6) + bed("whisper.mp3", "lowpass=f=1200") * breath * db(-20)
    mu = load("music.mp3"); xf = int(2 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    m1 = loop[:N] * automation([(0, -40), (K["r2act"], -40), (K["r2act"] + 0.5, -28), (K["smile"], -24), (K["nobody"], -20), (K["every"], -18), (K["smear"], -16),
                                (K["dropW"], -30), (K["under"], -17), (K["hands"], -13), (K["neck"], -11), (K["liftW"], -40),
                                (K["stool"], -22), (K["twist"], -12), (K["bowl"], -15), (K["ask"], -16), (DUR - 0.5, -22), (DUR, -40)])
    paper = noise_burst(0.35, 800, 5000, 71, 0.02) * 0.5
    squish = lambda sd, d=0.3: noise_burst(d, 300, 2500, sd, 0.03) * 0.5
    # ---- cues
    place(boom, 0.04, -14, fo=0.8, maxlen=2.0)
    place(load("stretch.mp3", "asetrate=48000*1.3,aresample=48000"), 0.12, -12, fo=0.3, maxlen=0.6)        # her neck turning the last bit
    for j in range(2): place(load("tick.mp3", "highpass=f=1200"), 0.42 + j * 0.06, -12, maxlen=0.12)              # the crack
    for j in range(5): place(bang(900 + j), 0.5 + j * 0.04, -12)                                                   # jhumkas swinging
    place(boom, 1.7, -16, fo=0.6, maxlen=1.2)
    place(stinger, K["upsideW"] - 0.03, -12, fo=0.4, maxlen=1.0)
    place(paper, K["r1"], -14); place(tick, K["r1"] + 0.15, -17)
    for j in range(5): place(squish(60 + j), K["r1act"] + j * 0.5, -17)
    for j in range(3): place(clap(400 + j), K["r1act"] + 0.25 + j * 0.5, -16)                                       # family laughing/clapping
    place(paper, K["r2"], -15); place(tick, K["r2"] + 0.1, -17)
    place(stinger, K["r2act"] + 0.4, -14, fo=0.4, maxlen=0.9)
    for j in range(3): place(squish(70 + j), K["finish"] + j * 0.45, -18)
    place(load("ding.mp3"), K["kept"] + 0.6, -20)
    for j in range(6): place(clap(600 + j), K["kept"] + 0.2 + j * 0.3, -15)
    place(load("stretch.mp3", "asetrate=48000*0.8,aresample=48000"), K["smile"] + 0.4, -16, fo=0.5, maxlen=1.6)
    place(stinger, K["above"] + 0.1, -12, fo=0.4, maxlen=1.0)
    place(whisper, K["nobody"] + 0.4, -18, fi=0.2, fo=0.5, maxlen=1.8)
    place(stinger, K["which"] + 0.5, -13, fo=0.4, maxlen=1.0)
    place(heartbeat, K["every"], -16, fi=0.1, fo=0.3, maxlen=K["drop"] - K["every"])
    for j in range(4): place(squish(80 + j, 0.4), K["smear"] + 0.1 + j * 0.4, -13)
    place(load("smile_stinger.mp3"), K["smear"] + 1.2, -14, fo=0.5, maxlen=1.0)
    place(noise_burst(0.6, 200, 3000, 85, 0.05) * 0.9, K["dropW"] - 0.05, -9, fo=0.3)                             # cloth whoosh
    place(boom, K["dropW"] + 0.4, -10, fo=0.6, maxlen=1.6)
    place(load("stretch.mp3", "asetrate=48000*0.6,aresample=48000"), K["turn"] + 0.1, -10, fo=0.5, maxlen=2.0)     # her head turning round
    for j in range(5): place(load("tick.mp3", "highpass=f=1200"), K["turn"] + 0.3 + j * 0.33, -14, maxlen=0.12)
    place(stinger, K["turn"] + 1.9, -9, fo=0.5, maxlen=1.2); place(boom, K["turn"] + 1.9, -10, fo=0.6, maxlen=1.6)
    for j in range(6): place(bang(1000 + j), K["hands"] + 0.3 + j * 0.25, -18 + j)
    place(squish(90, 0.8), K["cover"] + 0.6, -8); place(stinger, K["cover"] + 0.6, -9, fo=0.5, maxlen=1.2)
    place(load("stretch.mp3", "asetrate=48000*0.55,aresample=48000"), K["neckW"], -9, fo=0.5, maxlen=2.4)
    for j in range(6): place(load("tick.mp3", "highpass=f=900"), K["neckW"] + 0.2 + j * 0.3, -12, maxlen=0.12)
    place(riser, K["liftW"] - len(riser) / SR, -14, fi=1.0, fo=0.004)
    place(noise_burst(0.5, 300, 4000, 86, 0.02) * 0.9, K["liftW"] - 0.1, -10, fo=0.3)
    place(stinger, K["liftW"] - 0.02, -10, fo=0.5, maxlen=1.2); place(boom, K["liftW"], -11, fo=0.8, maxlen=1.6)
    for j in range(8): place(clap(1100 + j), K["stool"] + 0.3 + j * 0.31, -14)                                      # everyone clapping for you
    for j in range(4): place(squish(95 + j), K["stool"] + 0.5 + j * 0.45, -16)
    place(riser, K["twist"] - 0.05 - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(stinger, K["twist"] - 0.02, -6, fo=0.5, maxlen=1.4); place(boom, K["twist"], -6, fo=0.8, maxlen=2.4)
    place(noise_burst(1.8, 600, 6000, 87, 0.05) * 0.6, K["twist"] + 0.1, -16, fo=0.5)                             # running water
    for j in range(6): place(bang(1200 + j), K["bowl"] + 0.2 + j * 0.07, -12)
    place(load("smile_stinger.mp3"), K["yours"] + 0.2, -12, fo=0.5, maxlen=1.3)
    place(whisper, K["ask"] + 0.4, -16, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -13, fo=0.6, maxlen=1.0)
    return m1 + m0, rb


def part19():
    """NIGHT SHIFT S3 Ep 3 — the sangeet dance floor (VOICED). The DJ track IS the score: 100 bpm four-on-the-floor kick under a
    dhol pattern, off-beat claps, a synth bass and a bright tumbi-like pluck lead, ducked under the voice. "You press play" starts
    the one last song (new hook, louder, a riser into it). Lights out = everything cuts: crickets of the lawn, the knee CLICKS coming
    closer, heartbeat. Lights back = the same last song, slower and a semitone flat, and it never ends (it loops under the A/B)."""
    tt = np.arange(N) / SR
    rng = np.random.default_rng(19)
    def lowpass(x, fc):
        X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (fq / fc) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)
    last = tt >= K["pressW"]; wrong = tt >= K["backW"]
    beat = np.where(wrong, 0.66, 0.6)
    pos = np.cumsum(1.0 / (beat * SR))                       # in beats
    base = 220.0 * np.where(wrong, 2 ** (-1 / 12), 1.0)
    scale = [0, 2, 4, 5, 7, 9, 11, 12, 14, 16]
    ph_a = [4, 4, 6, 4, 3, 2, 3, 4, 7, 6, 4, 4, 3, 2, 1, 0]
    ph_b = [7, 7, 9, 7, 6, 4, 6, 7, 9, 9, 7, 6, 4, 6, 4, 2]
    step = (pos * 2).astype(int) % 16                       # 8th notes
    notes = np.where(last, np.array(ph_b)[step], np.array(ph_a)[step])
    fr = base * 2 ** (np.array(scale)[notes] / 12)
    env8 = np.exp(-((pos * 2) % 1) * 4.5).astype(np.float32)
    phl = np.cumsum(fr / SR)
    lead = (np.sign(np.sin(2 * np.pi * phl)) * 0.5 + np.sin(2 * np.pi * 2 * phl) * 0.5).astype(np.float32) * env8
    lead = lowpass(lead, 3200); lead /= np.abs(lead).max() + 1e-9
    bass_f = base * 0.25 * 2 ** (np.array([0, 0, 5, 7])[(pos / 4).astype(int) % 4] / 12)
    bass = np.sin(2 * np.pi * np.cumsum(bass_f / SR)).astype(np.float32) * (0.6 + 0.4 * np.exp(-(pos % 1) * 3)).astype(np.float32)
    st = lambda x, w=0.96: np.stack([x, x * w], 1)
    def thump(f0=110, dur=0.3, dec=12):
        n = int(dur * SR); x = np.arange(n) / SR; f = f0 * (1 + 0.8 * np.exp(-x * 35))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * dec); y[:200] += rng.standard_normal(200) * 0.2
        return np.stack([y, y], 1).astype(np.float32)
    kick, dh, ta = thump(55, 0.35, 9), thump(120), thump(280, 0.12)
    clap = lambda sd: noise_burst(0.09, 900, 5000, sd, 0.002)
    hat = lambda sd: noise_burst(0.05, 6000, 12000, sd, 0.001) * 0.5
    groove = np.zeros((N, 2), np.float32)
    t0, i = 0.0, 0
    while t0 < DUR:
        b = 0.66 if t0 >= K["backW"] else 0.6
        place(kick, t0, -1, buf=groove); place(hat(700 + i), t0 + b / 2, -12, buf=groove)
        if i % 2: place(clap(100 + i), t0, -7, buf=groove)
        place(dh, t0 + b * 0.5, -5, buf=groove); place(ta, t0 + b * 0.75, -8, buf=groove)
        t0 += b; i += 1
    off = -80
    oW, bW = K["outW"] + 0.05, K["backW"]
    g_band = automation([(0, -16), (K["dj"], -19), (K["note1"], -21), (K["song"], -18), (K["taller"], -20), (K["nobody"], -23), (K["midnight"], -24),
                         (K["every"], -26), (K["pressW"] - 0.05, -27), (K["pressW"], -16), (K["broken"], -18), (oW - 0.02, -18), (oW, off),
                         (bW - 0.02, off), (bW, -18), (K["cant"], -19), (K["mixer"], -18), (K["ask"], -19), (DUR, -21)])
    m0 = (st(lead) * db(-4) + st(bass, 1.0) * db(-3) + groove) * g_band
    crowdb = bed("crowd.mp3", "highpass=f=150") * automation([(0, -21), (K["dj"], -24), (K["nobody"], -30), (K["aunties"], -20), (K["every"], -26),
                                                              (K["pressW"], -20), (K["broken"], -30), (oW, -70), (bW, -70), (bW + 0.05, -24), (DUR, -26)])
    crick = np.zeros((N, 2), np.float32)
    for j in range(int(DUR * 1.4)):
        n = int(0.09 * SR); x = np.arange(n) / SR; f = 3200 + 1400 * np.sin(2 * np.pi * (14 + rng.random() * 8) * x)
        y = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 30) * np.minimum(1, x / 0.004)).astype(np.float32)
        place(np.stack([y, y * 0.8], 1), j / 1.4 + rng.random() * 0.5, -30, buf=crick)
    dark = automation([(0, -80), (oW, -80), (oW + 0.4, 0), (bW - 0.02, 0), (bW, -80), (DUR, -80)])
    rb = crick * dark * db(4) + crowdb + bed("hum.mp3", "lowpass=f=260") * dark * db(-24)
    mu = load("music.mp3"); xf = int(2 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    m1 = loop[:N] * automation([(0, -40), (K["taller"], -40), (K["taller"] + 0.5, -28), (K["lights"], -24), (K["nobody"], -20), (K["every"], -18),
                                (K["pressW"], -30), (oW, -24), (K["dark"], -14), (K["grab"], -11), (bW, -40), (K["yours"], -24), (K["cant"], -13),
                                (K["mixer"], -15), (K["ask"], -16), (DUR - 0.5, -22), (DUR, -40)])
    click = lambda g: load("tick.mp3", "highpass=f=1400")
    # ---- cues
    place(boom, 0.04, -14, fo=0.8, maxlen=2.0)
    for j in range(2): place(load("tick.mp3", "highpass=f=1200"), 0.2 + j * 0.12, -10, maxlen=0.12)          # knees snapping backwards
    place(load("stretch.mp3", "asetrate=48000*1.3,aresample=48000"), 0.14, -14, fo=0.3, maxlen=0.6)
    place(stinger, K["bendW"] + 0.15, -11, fo=0.4, maxlen=1.0)
    for j in range(3): place(load("tick.mp3", "highpass=f=1200"), K["bendW"] + 0.12 + j * 0.07, -11, maxlen=0.12)
    place(noise_burst(0.35, 800, 6000, 81, 0.02) * 0.6, K["note1"] + 0.1, -16); place(tick, K["note1"] + 0.2, -18)
    place(noise_burst(0.35, 800, 6000, 82, 0.02) * 0.6, K["note2"] + 0.05, -16); place(tick, K["note2"] + 0.15, -18)
    place(load("sent.mp3"), K["lastW"] + 0.3, -18, maxlen=0.6)
    place(stinger, K["lastW"] + 0.35, -15, fo=0.4, maxlen=0.9)
    for j in range(6): place(clap(400 + j), K["kept"] + 0.2 + j * 0.3, -14)
    for j in range(4): place(load("tick.mp3", "highpass=f=1200"), K["taller"] + 0.4 + j * 0.6, -14, maxlen=0.12)   # each song, a click taller
    place(load("stretch.mp3", "asetrate=48000*0.8,aresample=48000"), K["tallW"] - 0.2, -12, fo=0.5, maxlen=1.4)
    place(stinger, K["tallW"] + 0.15, -10, fo=0.4, maxlen=1.0)
    place(load("buzz.mp3", "highpass=f=2000"), K["fairyW"] + 0.1, -22, maxlen=0.8)                            # bulbs fizz on his head
    place(whisper, K["nobody"] + 0.4, -18, fi=0.2, fo=0.5, maxlen=1.8)
    place(stinger, K["whose"] + 0.6, -13, fo=0.4, maxlen=1.0)
    place(load("sent.mp3"), K["midnight"] + 0.1, -16, maxlen=0.6); place(load("sent.mp3"), K["midnight"] + 0.45, -18, maxlen=0.6)
    for j in range(8): place(clap(800 + j), K["shoutW"] - 0.1 + j * 0.15, -15)
    place(heartbeat, K["every"], -16, fi=0.1, fo=0.3, maxlen=K["pressW"] - K["every"])
    place(riser, K["pressW"] - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(load("button.mp3"), K["pressW"], -10, maxlen=0.3)
    place(stinger, K["brokenW"] - 0.03, -8, fo=0.5, maxlen=1.3); place(boom, K["brokenW"], -9, fo=0.8, maxlen=2.0)
    place(load("lights_off.mp3"), oW - 0.05, -9, maxlen=1.2); place(boom, oW, -8, fo=0.8, maxlen=2.4)
    for j in range(9):                                                                                       # knees clicking closer
        tj = K["dark"] + 0.2 + j * 0.32
        if tj < K["grab"]: place(load("tick.mp3", "highpass=f=1000"), tj, -24 + j * 1.6, maxlen=0.12)
    place(stinger, K["clickW"] + 0.1, -11, fo=0.4, maxlen=1.0)
    place(heartbeat, K["dark"] + 0.3, -15, fi=0.2, fo=0.3, maxlen=K["backW"] - K["dark"] - 0.3)
    place(whisper, K["grab"] + 0.2, -15, fi=0.2, fo=0.5, maxlen=1.6)
    place(load("stretch.mp3", "asetrate=48000*0.6,aresample=48000"), K["liftW"] - 0.1, -9, fo=0.5, maxlen=1.8)
    place(stinger, K["liftW"] + 0.1, -9, fo=0.5, maxlen=1.2)
    place(riser, bW - len(riser) / SR, -15, fi=1.0, fo=0.004)
    place(stinger, bW - 0.02, -10, fo=0.5, maxlen=1.2); place(boom, bW, -10, fo=0.8, maxlen=1.6)
    for j in range(8): place(clap(1100 + j), K["middle"] + 0.2 + j * 0.33, -13)                                    # they clap for you
    for j in range(3): place(load("tick.mp3", "highpass=f=1200"), K["yourBendW"] + j * 0.07, -9, maxlen=0.12)
    place(stinger, K["yourBendW"] + 0.15, -9, fo=0.4, maxlen=1.1); place(boom, K["yourBendW"] + 0.1, -11, fo=0.6, maxlen=1.4)
    place(stinger, K["cantW"] - 0.02, -6, fo=0.5, maxlen=1.4); place(boom, K["cantW"], -6, fo=0.8, maxlen=2.4)
    place(load("smile_stinger.mp3"), K["playingW"], -12, fo=0.5, maxlen=1.3)
    place(whisper, K["ask"] + 0.4, -16, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -13, fo=0.6, maxlen=1.0)
    return m1 + m0, rb


def part20():
    """NIGHT SHIFT S3 Ep 4 — the wedding buffet line (VOICED). The wedding band outside the tent IS the score: an 80 bpm dhol
    (dagga + tilli) under a reedy shehnai-like lead with vibrato on a Bhairav-ish phrase, plus the buffet itself: steel ladles
    clinking on plates, chatter. "You add one more scoop" lands on a big steel clang. Lights out = the band and chatter cut: only
    crickets, the chafing-dish burners hissing and CHEWING coming closer. Lights back = the band slower and a semitone flat."""
    tt = np.arange(N) / SR
    rng = np.random.default_rng(20)
    def lowpass(x, fc):
        X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (fq / fc) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)
    wrong = tt >= K["backW"]
    beat = np.where(wrong, 0.84, 0.75)
    pos = np.cumsum(1.0 / (beat * SR))
    base = 293.66 * np.where(wrong, 2 ** (-1 / 12), 1.0)
    scale = [0, 1, 4, 5, 7, 8, 11, 12, 13]
    ph = [4, 5, 4, 3, 2, 3, 2, 1, 0, 1, 2, 3, 4, 4, 3, 2, 4, 6, 7, 6, 5, 4, 5, 4, 3, 2, 1, 2, 1, 0, 0, 0]
    step = (pos * 2).astype(int) % 32
    fr = base * 2 ** (np.array(scale)[np.array(ph)[step]] / 12) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * tt))
    env8 = (0.55 + 0.45 * np.exp(-((pos * 2) % 1) * 2.5)).astype(np.float32)
    phl = np.cumsum(fr / SR)
    lead = sum(np.sin(2 * np.pi * k * phl) / k ** 0.8 for k in range(1, 8)).astype(np.float32) * env8
    lead = lowpass(lead, 2600); lead /= np.abs(lead).max() + 1e-9
    drone = (np.sin(2 * np.pi * np.cumsum(base * 0.5 / SR)) + 0.5 * np.sin(2 * np.pi * np.cumsum(base * 0.75 / SR))).astype(np.float32) * 0.5
    st = lambda x, w=0.96: np.stack([x, x * w], 1)
    def thump(f0=110, dur=0.3, dec=12):
        n = int(dur * SR); x = np.arange(n) / SR; f = f0 * (1 + 0.8 * np.exp(-x * 35))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * dec); y[:200] += rng.standard_normal(200) * 0.2
        return np.stack([y, y], 1).astype(np.float32)
    dagga, tilli = thump(70, 0.4, 8), thump(300, 0.12, 20)
    def clink(sd, f0=None):
        f0 = f0 or 2400 + 1600 * np.random.default_rng(sd).random()
        n = int(0.5 * SR); x = np.arange(n) / SR
        y = sum(np.sin(2 * np.pi * f0 * r * x) * np.exp(-x * d) for r, d in [(1, 9), (2.76, 14), (5.4, 22)]) * 0.4
        return np.stack([y, y * 0.9], 1).astype(np.float32)
    groove = np.zeros((N, 2), np.float32)
    t0, i = 0.0, 0
    while t0 < DUR:
        b = 0.84 if t0 >= K["backW"] else 0.75
        place(dagga, t0, -2, buf=groove)
        place(tilli, t0 + b * 0.5, -8, buf=groove); place(tilli, t0 + b * 0.75, -11, buf=groove)
        if i % 4 == 3: place(dagga, t0 + b * 0.5, -6, buf=groove)
        t0 += b; i += 1
    clinks = np.zeros((N, 2), np.float32)
    for j in range(int(DUR * 1.2)): place(clink(300 + j), j / 1.2 + rng.random() * 0.6, -26 + rng.random() * 6, buf=clinks)
    oW, bW = K["outW"] + 0.05, K["backW"]
    off = -80
    g_band = automation([(0, -15), (K["you"], -19), (K["note1"], -21), (K["plate"], -18), (K["taller"], -20), (K["nobody"], -23), (K["midnight"], -24),
                         (K["server"], -26), (K["scoopW"], -26), (K["broken"], -18), (oW - 0.02, -18), (oW, off),
                         (bW - 0.02, off), (bW, -19), (K["his"], -21), (K["asking"], -19), (K["ask"], -20), (DUR, -22)])
    m0 = (st(lead) * db(-5) + st(drone, 1.0) * db(-12) + groove) * g_band
    crowdb = bed("crowd.mp3", "highpass=f=150") * automation([(0, -20), (K["you"], -24), (K["nobody"], -32), (K["aunty"], -20), (K["server"], -27),
                                                              (K["broken"], -32), (oW, -70), (bW, -70), (bW + 0.05, -30), (DUR, -32)])
    cl = clinks * automation([(0, 0), (K["nobody"], -8), (oW, -80), (bW, -80), (bW + 0.1, -6), (DUR, -6)])
    crick = np.zeros((N, 2), np.float32)
    for j in range(int(DUR * 1.4)):
        n = int(0.09 * SR); x = np.arange(n) / SR; f = 3200 + 1400 * np.sin(2 * np.pi * (14 + rng.random() * 8) * x)
        y = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 30) * np.minimum(1, x / 0.004)).astype(np.float32)
        place(np.stack([y, y * 0.8], 1), j / 1.4 + rng.random() * 0.5, -30, buf=crick)
    dark = automation([(0, -80), (oW, -80), (oW + 0.4, 0), (bW - 0.02, 0), (bW, -80), (DUR, -80)])
    hiss = noise_burst(DUR + 1, 3000, 9000, 77, 0.5)[:N] * 0.06
    if len(hiss) < N: hiss = np.concatenate([hiss, np.zeros((N - len(hiss), 2), np.float32)])
    rb = crick * dark * db(4) + crowdb + cl + hiss * dark * db(-8) + bed("hum.mp3", "lowpass=f=260") * dark * db(-24)
    mu = load("music.mp3"); xf = int(2 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    m1 = loop[:N] * automation([(0, -40), (K["taller"], -40), (K["taller"] + 0.5, -28), (K["roof"], -24), (K["nobody"], -20), (K["server"], -18),
                                (K["scoopW"], -30), (oW, -24), (K["dark"], -14), (K["grab"], -11), (bW, -40), (K["silver"], -24), (K["his"], -13),
                                (K["asking"], -15), (K["ask"], -16), (DUR - 0.5, -22), (DUR, -40)])
    def chew(sd):
        n = int(0.22 * SR); x = np.arange(n) / SR
        y = noise_burst(0.22, 150, 2200, sd, 0.01)[:, 0] * (0.6 + 0.4 * np.sin(2 * np.pi * 18 * x) ** 2)
        y += np.sin(2 * np.pi * 90 * x) * np.exp(-x * 25) * 0.6
        return np.stack([y, y * 0.85], 1).astype(np.float32)
    # ---- cues
    place(boom, 0.04, -14, fo=0.8, maxlen=2.0)
    place(clink(1, 2200), 0.12, -8); place(load("stretch.mp3", "asetrate=48000*0.9,aresample=48000"), 0.1, -15, fo=0.3, maxlen=0.6)
    place(noise_burst(0.4, 200, 1500, 5, 0.02) * 0.7, 0.28, -14)                                            # roof fabric thump
    place(stinger, K["tentW"] + 0.1, -11, fo=0.4, maxlen=1.0); place(noise_burst(0.5, 200, 1500, 6, 0.02) * 0.7, K["tentW"], -12)
    place(noise_burst(0.35, 800, 6000, 81, 0.02) * 0.6, K["note1"] + 0.1, -16); place(tick, K["note1"] + 0.2, -18)
    place(clink(11), K["r1act"] + 0.8, -12)
    place(noise_burst(0.35, 800, 6000, 82, 0.02) * 0.6, K["note2"] + 0.05, -16); place(tick, K["note2"] + 0.15, -18)
    place(stinger, K["secW"] + 0.25, -14, fo=0.4, maxlen=0.9)
    for j in range(6): place(clink(400 + j), K["plate"] + 0.42 + j * 0.7, -13)
    for j in range(4): place(noise_burst(0.3, 150, 1200, 90 + j, 0.02) * 0.7, K["taller"] + 0.4 + j * 0.45, -15)   # the roof strains, step by step
    place(load("stretch.mp3", "asetrate=48000*0.8,aresample=48000"), K["tallW"] - 0.2, -12, fo=0.5, maxlen=1.4)
    place(stinger, K["tallW"] + 0.15, -10, fo=0.4, maxlen=1.0)
    place(load("stretch.mp3", "asetrate=48000*0.6,aresample=48000"), K["pushW"] - 0.1, -13, fo=0.5, maxlen=1.2)
    place(whisper, K["nobody"] + 0.4, -18, fi=0.2, fo=0.5, maxlen=1.8)
    place(stinger, K["whose"] + 0.6, -13, fo=0.4, maxlen=1.0)
    place(load("sent.mp3"), K["midnight"] + 0.1, -16, maxlen=0.6); place(load("sent.mp3"), K["midnight"] + 0.45, -18, maxlen=0.6)
    for j in range(6): place(clink(800 + j, 3800), K["shoutW"] - 0.1 + j * 0.06, -20)                       # her bangles
    place(heartbeat, K["server"], -16, fi=0.1, fo=0.3, maxlen=K["scoopW"] - K["server"])
    place(riser, K["scoopW"] - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(clink(5, 1500), K["scoopW"] + 0.1, -5); place(clink(6, 900), K["scoopW"] + 0.12, -7)
    place(stinger, K["brokenW"] - 0.03, -8, fo=0.5, maxlen=1.3); place(boom, K["brokenW"], -9, fo=0.8, maxlen=2.0)
    place(load("lights_off.mp3"), oW - 0.05, -9, maxlen=1.2); place(boom, oW, -8, fo=0.8, maxlen=2.4)
    for j in range(10):                                                                                       # chewing, closer
        tj = K["dark"] + 0.15 + j * 0.3
        if tj < K["grab"] + 0.4: place(chew(500 + j), tj, -26 + j * 1.6)
    place(stinger, K["chewW"] + 0.1, -11, fo=0.4, maxlen=1.0)
    place(heartbeat, K["dark"] + 0.3, -15, fi=0.2, fo=0.3, maxlen=bW - K["dark"] - 0.3)
    place(whisper, K["grab"] + 0.2, -15, fi=0.2, fo=0.5, maxlen=1.6)
    place(load("stretch.mp3", "asetrate=48000*0.6,aresample=48000"), K["liftW"] - 0.1, -9, fo=0.5, maxlen=1.8)
    place(stinger, K["liftW"] + 0.1, -9, fo=0.5, maxlen=1.2)
    place(clink(7, 1200), K["liftW"] + 0.5, -10)                                                              # the ladle drops
    place(riser, bW - len(riser) / SR, -15, fi=1.0, fo=0.004)
    place(stinger, bW - 0.02, -10, fo=0.5, maxlen=1.2); place(boom, bW, -10, fo=0.8, maxlen=1.6)
    place(clink(8, 1800), K["silverW"] + 0.1, -9)
    place(stinger, K["hisW"] - 0.02, -6, fo=0.5, maxlen=1.4); place(boom, K["hisW"], -6, fo=0.8, maxlen=2.4)
    for j in range(4): place(chew(600 + j), K["hisW"] + 0.5 + j * 0.28, -14)
    place(load("smile_stinger.mp3"), K["askingW"], -12, fo=0.5, maxlen=1.3)
    place(clink(9, 2000), K["askingW"] + 0.5, -10)
    place(whisper, K["ask"] + 0.4, -16, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -13, fo=0.6, maxlen=1.0)
    return m1 + m0, rb


def part21():
    """NIGHT SHIFT S3 Ep 5 — the milni hug (VOICED). The baraat band at the gate IS the score: a 100 bpm dhol chaal (dagga +
    tilli) under a reedy shehnai-like lead on a Kafi-ish phrase, plus the milni itself: cheers, back-pats, garland rustles.
    Every hug of his lands on a low fabric squeeze + stretch creak. Lights out = band and crowd cut: crickets, the slow creak
    of his arms stretching round you, once, twice. Lights back = clapping, the band slower and a semitone flat."""
    tt = np.arange(N) / SR
    rng = np.random.default_rng(21)
    def lowpass(x, fc):
        X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (fq / fc) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)
    wrong = tt >= K["backW"]
    beat = np.where(wrong, 0.7, 0.6)
    pos = np.cumsum(1.0 / (beat * SR))
    base = 277.18 * np.where(wrong, 2 ** (-1 / 12), 1.0)
    scale = [0, 2, 3, 5, 7, 9, 10, 12, 14]
    ph = [0, 2, 3, 4, 3, 2, 3, 4, 5, 4, 3, 2, 1, 2, 0, 0, 4, 5, 7, 6, 5, 4, 5, 4, 3, 2, 3, 2, 1, 0, 0, 0]
    step = (pos * 2).astype(int) % 32
    fr = base * 2 ** (np.array(scale)[np.array(ph)[step]] / 12) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * tt))
    env8 = (0.55 + 0.45 * np.exp(-((pos * 2) % 1) * 2.5)).astype(np.float32)
    phl = np.cumsum(fr / SR)
    lead = sum(np.sin(2 * np.pi * k * phl) / k ** 0.8 for k in range(1, 8)).astype(np.float32) * env8
    lead = lowpass(lead, 2600); lead /= np.abs(lead).max() + 1e-9
    drone = (np.sin(2 * np.pi * np.cumsum(base * 0.5 / SR)) + 0.5 * np.sin(2 * np.pi * np.cumsum(base * 0.75 / SR))).astype(np.float32) * 0.5
    st = lambda x, w=0.96: np.stack([x, x * w], 1)
    def thump(f0=110, dur=0.3, dec=12):
        n = int(dur * SR); x = np.arange(n) / SR; f = f0 * (1 + 0.8 * np.exp(-x * 35))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * dec); y[:200] += rng.standard_normal(200) * 0.2
        return np.stack([y, y], 1).astype(np.float32)
    dagga, tilli = thump(70, 0.4, 8), thump(320, 0.12, 20)
    def clap(sd):
        return noise_burst(0.08, 900, 5000, sd, 0.002) * 0.9
    def pat(sd):                                   # a back-pat in a hug
        return noise_burst(0.12, 120, 900, sd, 0.003) * 0.8
    groove = np.zeros((N, 2), np.float32)
    t0, i = 0.0, 0
    while t0 < DUR:
        b = 0.7 if t0 >= K["backW"] else 0.6
        place(dagga, t0, -2, buf=groove); place(tilli, t0 + b * 0.5, -8, buf=groove); place(tilli, t0 + b * 0.75, -11, buf=groove)
        if i % 2 == 1: place(dagga, t0 + b * 0.25, -7, buf=groove)
        t0 += b; i += 1
    claps = np.zeros((N, 2), np.float32)
    for j in range(int(DUR * 6)): place(clap(900 + j), j / 6 + rng.random() * 0.1, -24 + rng.random() * 5, buf=claps)
    oW, bW = K["outW"] + 0.05, K["backW"]
    off = -80
    g_band = automation([(0, -15), (K["you"], -19), (K["note1"], -21), (K["pairs"], -18), (K["smaller"], -20), (K["nobody"], -23), (K["list"], -24),
                         (K["every"], -26), (K["openW"], -26), (K["broken"], -18), (oW - 0.02, -18), (oW, off),
                         (bW - 0.02, off), (bW, -19), (K["fam17"], -22), (K["arms"], -19), (K["ask"], -20), (DUR, -22)])
    m0 = (st(lead) * db(-5) + st(drone, 1.0) * db(-12) + groove) * g_band
    crowdb = bed("crowd.mp3", "highpass=f=150") * automation([(0, -19), (K["you"], -24), (K["nobody"], -32), (K["aunty"], -20), (K["every"], -27),
                                                              (K["broken"], -32), (oW, -70), (bW, -70), (bW + 0.05, -26), (DUR, -30)])
    cl = claps * automation([(0, -80), (bW, -80), (bW + 0.05, 0), (K["fam17"], -6), (K["arms"], -4), (DUR, -8)])
    crick = np.zeros((N, 2), np.float32)
    for j in range(int(DUR * 1.4)):
        n = int(0.09 * SR); x = np.arange(n) / SR; f = 3200 + 1400 * np.sin(2 * np.pi * (14 + rng.random() * 8) * x)
        y = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 30) * np.minimum(1, x / 0.004)).astype(np.float32)
        place(np.stack([y, y * 0.8], 1), j / 1.4 + rng.random() * 0.5, -30, buf=crick)
    dark = automation([(0, -80), (oW, -80), (oW + 0.4, 0), (bW - 0.02, 0), (bW, -80), (DUR, -80)])
    rb = crick * dark * db(4) + crowdb + cl + bed("hum.mp3", "lowpass=f=260") * dark * db(-24)
    mu = load("music.mp3"); xf = int(2 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    m1 = loop[:N] * automation([(0, -40), (K["smaller"], -40), (K["smaller"] + 0.5, -28), (K["twice"], -24), (K["nobody"], -20), (K["every"], -18),
                                (K["openW"], -30), (oW, -24), (K["dark"], -14), (K["then"], -11), (bW, -40), (K["garl"], -24), (K["fam17"], -13),
                                (K["arms"], -15), (K["ask"], -16), (DUR - 0.5, -22), (DUR, -40)])
    creak = lambda r: load("stretch.mp3", f"asetrate=48000*{r},aresample=48000")
    # ---- cues
    place(boom, 0.04, -14, fo=0.8, maxlen=2.0)
    place(creak(0.85), 0.1, -12, fo=0.3, maxlen=0.7); place(noise_burst(0.4, 200, 1500, 5, 0.02) * 0.7, 0.4, -14)       # arms swing open
    for j in range(4): place(pat(30 + j), K["pair"] + 0.3 + j * 0.18, -14)
    place(stinger, K["dragW"] + 0.1, -11, fo=0.4, maxlen=1.0)
    for j in range(5): place(noise_burst(0.35, 300, 3000, 40 + j, 0.05) * 0.6, K["drag"] + j * 0.3, -16)                  # dragging on the carpet
    place(load("button.mp3"), K["you"] + 0.15, -16, maxlen=0.4)                                                           # mic tap
    place(noise_burst(0.35, 800, 6000, 81, 0.02) * 0.6, K["note1"] + 0.1, -16); place(tick, K["note1"] + 0.2, -18)
    for j in range(3): place(pat(50 + j), K["r1act"] + 0.5 + j * 0.2, -14)
    place(noise_burst(0.35, 800, 6000, 82, 0.02) * 0.6, K["note2"] + 0.05, -16); place(tick, K["note2"] + 0.15, -18)
    place(stinger, K["hugW"] + 0.25, -14, fo=0.4, maxlen=0.9)
    for j in range(5): place(tick, K["pairs"] + 0.32 * (j + 1), -18)                                                     # names ticked
    place(creak(0.7), K["hugs6"], -12, fo=0.5, maxlen=1.2); place(stinger, K["smallW"] + 0.1, -10, fo=0.4, maxlen=1.0)
    place(creak(0.6), K["twice"] + 0.2, -12, fo=0.5, maxlen=1.6); place(noise_burst(0.5, 100, 800, 61, 0.05) * 0.8, K["twiceW"], -12)
    place(whisper, K["nobody"] + 0.4, -18, fi=0.2, fo=0.5, maxlen=1.8)
    place(stinger, K["whose"] + 0.6, -13, fo=0.4, maxlen=1.0)
    place(stinger, K["leftW"] + 0.1, -13, fo=0.4, maxlen=1.0)
    place(heartbeat, K["every"], -16, fi=0.1, fo=0.3, maxlen=K["openW"] - K["every"])
    place(riser, K["openW"] - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(stinger, K["brokenW"] - 0.03, -8, fo=0.5, maxlen=1.3); place(boom, K["brokenW"], -9, fo=0.8, maxlen=2.0)
    place(load("lights_off.mp3"), oW - 0.05, -9, maxlen=1.2); place(boom, oW, -8, fo=0.8, maxlen=2.4)
    place(heartbeat, K["dark"] + 0.2, -15, fi=0.2, fo=0.3, maxlen=bW - K["dark"] - 0.2)
    place(creak(0.55), K["aroundW"] - 0.2, -9, fo=0.5, maxlen=1.8); place(stinger, K["onceW"] + 0.05, -10, fo=0.4, maxlen=1.0)
    place(creak(0.45), K["then"], -8, fo=0.5, maxlen=1.4); place(noise_burst(0.6, 80, 600, 62, 0.02) * 0.9, K["twice2W"] + 0.1, -9)
    place(stinger, K["twice2W"] + 0.1, -8, fo=0.5, maxlen=1.2)
    place(riser, bW - len(riser) / SR, -15, fi=1.0, fo=0.004)
    place(stinger, bW - 0.02, -10, fo=0.5, maxlen=1.2); place(boom, bW, -10, fo=0.8, maxlen=1.6)
    place(stinger, K["famW"] - 0.02, -6, fo=0.5, maxlen=1.4); place(boom, K["famW"], -6, fo=0.8, maxlen=2.4)
    place(creak(0.6), K["touchW"], -11, fo=0.5, maxlen=1.4); place(noise_burst(0.35, 300, 3000, 70, 0.05) * 0.6, K["groundW"], -12)
    place(load("smile_stinger.mp3"), K["groundW"] + 0.2, -12, fo=0.5, maxlen=1.3)
    place(whisper, K["ask"] + 0.4, -16, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -13, fo=0.6, maxlen=1.0)
    return m1 + m0, rb


def part22():
    """NIGHT SHIFT S3 Ep 6 — the vidaai car (NO VOICE). The vidaai IS the score: a slow, sad shehnai-like lead on a
    Bhairavi-ish phrase (original notes) over a soft 70 bpm dholak and a harmonium drone, the family sobbing, rice pattering.
    Inside the car: the engine idling, palms slapping the glass, the roof creaking up as her veil rises. The mirror click, then
    the stinger on your face in the glass. Lights out = the band and crowd cut: crickets, the engine ticking, cloth sliding,
    the veil whoosh. Lights back = the same shehnai slower and a semitone flat (wrong), the family clapping and waving."""
    tt = np.arange(N) / SR
    rng = np.random.default_rng(22)
    def lowpass(x, fc):
        X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (fq / fc) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)
    oW, bW = K["outW"], K["backW"]
    wrong = tt >= bW
    beat = np.where(wrong, 1.0, 0.86)                       # one shehnai step per beat (slow), slower after the lights
    pos = np.cumsum(1.0 / (beat * SR))
    base = 293.66 * np.where(wrong, 2 ** (-1 / 12), 1.0)
    scale = [0, 1, 3, 5, 7, 8, 10, 12, 13, 15]              # Bhairavi-ish
    ph = [4, 5, 4, 3, 2, 3, 1, 0, 0, 2, 3, 4, 5, 6, 5, 4, 7, 6, 5, 4, 3, 4, 2, 1, 0, 1, 2, 3, 2, 1, 0, 0]
    step = (pos * 2).astype(int) % len(ph)
    glide = 1 + 0.012 * np.sin(2 * np.pi * 5.0 * tt) * np.minimum(1, (pos * 2 % 1) / 0.3)
    fr = base * 2 ** (np.array(scale)[np.array(ph)[step]] / 12) * glide
    p1 = np.cumsum(fr / SR)
    lead = (np.sin(2 * np.pi * p1) + 0.55 * np.sin(4 * np.pi * p1) + 0.35 * np.sin(6 * np.pi * p1) + 0.2 * np.sin(8 * np.pi * p1)).astype(np.float32)
    lead *= (0.55 + 0.45 * np.minimum(1, (pos * 2 % 1) / 0.12)).astype(np.float32)
    lead = lowpass(lead, 3200); lead /= np.abs(lead).max() + 1e-9
    dr = base * 0.5
    drone = lowpass((2 * (np.cumsum(dr / SR) % 1) - 1).astype(np.float32) + 0.6 * (2 * (np.cumsum(dr * 1.5 / SR) % 1) - 1).astype(np.float32), 800)
    drone /= np.abs(drone).max() + 1e-9
    st = lambda x, w=0.96: np.stack([x, x * w], 1)
    def thump(f0=100, dur=0.32):
        n = int(dur * SR); x = np.arange(n) / SR; f = f0 * (1 + 0.6 * np.exp(-x * 35))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 11); y[:200] += rng.standard_normal(200) * 0.3
        return np.stack([y, y], 1).astype(np.float32)
    dh, ta = thump(), thump(240, 0.12)
    groove = np.zeros((N, 2), np.float32)
    t0 = 0.0
    while t0 < DUR:
        b = 0.95 if t0 > bW else 0.86
        if not (oW < t0 < bW):
            place(dh, t0, -2, buf=groove); place(ta, t0 + b * 0.75, -8, buf=groove); place(dh, t0 + b, -5, buf=groove); place(ta, t0 + b * 1.5, -9, buf=groove)
        t0 += 2 * b
    off = -80
    g_band = automation([(0, -17), (K["you"], -20), (K["note1"], -23), (K["hands"], -22), (K["rising"], -26), (K["laneEnd"], -24), (K["every"], -28),
                         (K["look"], -30), (oW - 0.04, -31), (oW, off), (bW - 0.02, off), (bW, -21), (K["twist"], -25), (K["ask"], -27), (DUR, -30)])
    m0 = (st(lead) + st(drone, 1.0) * db(-7) + groove * db(-2)) * g_band
    crowdb = bed("crowd.mp3", "highpass=f=200,lowpass=f=3000") * automation([(0, -21), (K["you"], -24), (K["doli"], -30), (K["hands"], -24), (K["kept"], -27),
                                                                       (K["rising"], -34), (K["laneEnd"], -28), (K["tap"], -26), (K["every"], -32), (oW, -70), (bW - 0.02, -70), (bW, -24), (K["ask"], -28), (DUR, -28)])
    eng = np.zeros(N, np.float32)                           # the car engine idling (inside shots), low and rough
    ef = 32 + 2 * np.sin(2 * np.pi * 0.3 * tt)
    eng = (np.sign(np.sin(2 * np.pi * np.cumsum(ef / SR))) * 0.5 + rng.standard_normal(N) * 0.15).astype(np.float32)
    eng = lowpass(eng, 160)
    eng = st(eng / (np.abs(eng).max() + 1e-9)) * automation([(0, -80), (K["doli"], -80), (K["doli"] + 0.3, -26), (K["fold"], -34), (K["seat"], -26), (K["laneEnd"] + 1.4, -30),
                                                            (oW, -30), (oW + 0.5, -36), (bW, -30), (K["ask"], -28), (DUR, -40)])
    dark = automation([(0, -80), (oW + 0.2, -80), (oW + 0.6, 0), (bW - 0.02, 0), (bW, -80), (DUR, -80)])
    crick = np.zeros((N, 2), np.float32)
    for j in range(int(DUR * 1.4)):
        n = int(0.09 * SR); x = np.arange(n) / SR; f = 3200 + 1400 * np.sin(2 * np.pi * (14 + rng.random() * 8) * x)
        y = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 30) * np.minimum(1, x / 0.004)).astype(np.float32)
        place(np.stack([y, y * 0.8], 1), j / 1.4 + rng.random() * 0.5, -28, buf=crick)
    hum = bed("hum.mp3", "lowpass=f=260") * db(-22)
    # crowd.mp3 is near-silent (-57 dBFS), so the family's murmur + sobbing is synthesised: band-passed noise, slow random swells
    mn = rng.standard_normal(N).astype(np.float32); MX = np.fft.rfft(mn); fq = np.fft.rfftfreq(N, 1 / SR); MX[(fq < 250) | (fq > 2600)] = 0
    mn = np.fft.irfft(MX, N).astype(np.float32); mn /= np.abs(mn).max() + 1e-9
    sw = np.interp(tt, np.arange(0, DUR + 2, 0.35), rng.random(int((DUR + 2) / 0.35) + 1)).astype(np.float32)
    murmur = st(mn * (0.5 + 0.5 * sw)) * automation([(0, -24), (K["you"], -28), (K["doli"], -34), (K["hands"], -27), (K["kept"], -29), (K["rising"], -40),
                                                      (K["laneEnd"], -31), (K["tap"], -29), (K["every"], -38), (oW, -80), (bW - 0.02, -80), (bW, -30), (K["twist"], -27), (K["ask"], -31), (DUR, -32)])
    rb = murmur + crowdb + eng + crick * dark + hum * dark * db(-4)
    mu = load("music.mp3"); xf = int(2 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    m1 = loop[:N] * automation([(0, -40), (K["mirror"], -40), (K["mirror"] + 0.6, -28), (K["rising"], -22), (K["roof"], -18), (K["laneEnd"], -24), (K["every"], -20),
                                (K["look"], -16), (K["veilUp"], -14), (K["face"], -12), (oW, -30), (K["dark"], -16), (K["drop"], -12), (bW, -40),
                                (K["you16"], -20), (K["driving"], -14), (K["twist"], -12), (K["ask"], -16), (DUR - 0.5, -22), (DUR, -40)])
    sob = lambda sd, d=0.5: noise_burst(d, 500, 2400, sd, 0.04) * 0.5
    patter = lambda sd: noise_burst(0.05, 3000, 9000, sd, 0.001) * 0.5
    knock = lambda sd: noise_burst(0.12, 90, 900, sd, 0.002)
    creak = lambda r: load("stretch.mp3", f"asetrate=48000*{r},aresample=48000")
    paper = noise_burst(0.35, 800, 5000, 71, 0.02) * 0.5
    # ---- cues
    place(boom, 0.04, -14, fo=0.8, maxlen=2.0)
    for j in range(6): place(load("tick.mp3", "highpass=f=1500"), 0.1 + j * 0.05, -16 - j, maxlen=0.1)      # her chooda bangles as the arms fly up
    for j in range(40): place(patter(200 + j), 0.5 + j * 0.035 + rng.random() * 0.03, -14 - (j % 5))           # rice landing
    for j in range(3): place(sob(10 + j), 0.6 + j * 0.7, -18)
    place(boom, 1.7, -16, fo=0.6, maxlen=1.2)
    for j in range(25): place(patter(300 + j), K["cry"] + 0.2 + j * 0.05, -17 - (j % 4))
    for j in range(3): place(sob(20 + j, 0.7), K["cry"] + 0.1 + j * 0.55, -15)
    place(creak(0.7), K["scale"] + 0.2, -18, fo=0.5, maxlen=1.6)
    place(stinger, K["tallW"] - 0.03, -12, fo=0.4, maxlen=1.0)
    place(door_open, K["doli"] - 0.2, -18, maxlen=1.2)
    place(paper, K["note1"], -14); place(tick, K["note1"] + 0.15, -17)
    place(paper, K["note2"], -15); place(tick, K["note2"] + 0.1, -17)
    place(stinger, K["mirror"] + 0.8, -14, fo=0.4, maxlen=0.9)
    place(creak(0.55), K["fold"] + 0.3, -12, fo=0.5, maxlen=2.0)
    for j in range(4): place(load("tick.mp3", "highpass=f=900"), K["fold"] + 0.5 + j * 0.3, -14, maxlen=0.12)   # joints folding
    place(slam, K["seat"] - 0.1, -12, maxlen=1.0)
    for j in range(5):
        tk = K["knock"] + j * 0.32
        for r in range(3): place(knock(400 + j * 5 + r), tk + r * 0.9, -9 - r * 2)
    for j in range(4): place(sob(30 + j, 0.6), K["hands"] + 0.3 + j * 0.8, -16)
    place(load("ding.mp3"), K["kept"] + 0.6, -20)
    place(creak(0.5), K["rising"] + 0.3, -12, fo=0.6, maxlen=2.4)
    place(creak(0.42), K["roof"] + 0.1, -9, fo=0.6, maxlen=2.0); place(noise_burst(0.5, 60, 500, 51, 0.01) * 0.9, K["roofW"], -9)   # metal buckling
    place(stinger, K["roofW"] + 0.05, -10, fo=0.4, maxlen=1.2)
    for j in range(12): place(patter(500 + j), K["roofW"] + 0.2 + j * 0.06, -16)                                # flowers sliding off the roof
    place(noise_burst(0.8, 200, 1200, 52, 0.3) * 0.7, K["laneEnd"] + 1.0, -16, fo=0.5)                        # brakes
    for j in range(4): place(load("tick.mp3", "lowpass=f=1800"), K["tapW"] + j * 0.55, -8, maxlen=0.15)       # her tapping on the glass
    for j in range(3): place(sob(40 + j, 0.8), K["plead"] + 0.1 + j * 0.8, -14)
    place(heartbeat, K["every"], -15, fi=0.1, fo=0.3, maxlen=K["veilUp"] - K["every"])
    place(load("button.mp3"), K["lookW"] + 0.15, -10, maxlen=0.4)                                              # the mirror click
    place(riser, K["face"] + 0.3 - len(riser) / SR, -15, fi=1.0, fo=0.004)
    place(noise_burst(1.6, 1500, 6000, 53, 0.6) * 0.5, K["veilUp"] + 0.2, -20, fo=0.6)                        # silk sliding
    place(load("smile_stinger.mp3"), K["faceW"] - 0.05, -7, fo=0.5, maxlen=1.4); place(boom, K["faceW"], -8, fo=0.8, maxlen=2.0)
    place(load("lights_off.mp3"), oW - 0.05, -9, maxlen=1.2); place(boom, oW + 0.4, -8, fo=0.8, maxlen=2.4)
    place(heartbeat, K["dark"] + 0.1, -15, fi=0.2, fo=0.3, maxlen=bW - K["dark"] - 0.1)
    place(whisper, K["dark"] + 0.3, -15, fi=0.3, fo=0.5, maxlen=2.0)
    place(noise_burst(1.0, 200, 3500, 54, 0.1) * 0.9, K["drop"] + 0.1, -8, fo=0.4)                            # the veil whooshing down
    place(stinger, K["dropW"] + 0.05, -8, fo=0.5, maxlen=1.2)
    place(riser, bW - len(riser) / SR, -14, fi=1.0, fo=0.004)
    place(stinger, bW - 0.02, -10, fo=0.5, maxlen=1.2); place(boom, bW, -10, fo=0.8, maxlen=1.6)
    for j in range(10): place(patter(700 + j), K["you16"] + 0.4 + j * 0.12, -18)                             # rice trickling in your hands
    place(creak(0.6), K["driving"] + 0.2, -11, fo=0.5, maxlen=1.6); place(stinger, K["drivW"] + 0.05, -10, fo=0.4, maxlen=1.0)
    place(riser, K["twist"] - 0.05 - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(stinger, K["twist"] - 0.02, -6, fo=0.5, maxlen=1.4); place(boom, K["twist"], -6, fo=0.8, maxlen=2.4)
    clap = lambda sd: noise_burst(0.09, 900, 5000, sd, 0.002)
    for j in range(8): place(clap(800 + j), K["twist"] + 0.3 + j * 0.28, -16)                                 # the family waving you off
    place(whisper, K["ask"] + 0.4, -16, fi=0.2, fo=0.5, maxlen=2.0)
    place(boom, K["loop"] - 0.05, -13, fo=0.6, maxlen=1.0)
    return m1 + m0, rb


def part23():
    """NIGHT SHIFT S3 Ep 7 — the tent house at dawn (NO VOICE). Morning after the wedding: a lone shehnai on a Bhairav-ish phrase
    (the morning raga; original notes) over a soft harmonium drone, birds, the clack of plastic chairs, and HIS SNORE: a low
    rumbling saw-and-noise snore on every growth beat, each one followed by the creak of the neck stretching and the bulbs
    rattling. Crows burst off the roof. The pull: chair scrape, a body thump, then silence before the eyes open (smile stinger).
    The tent coming down = bamboo clatter + cloth whoosh; under the cloth = muffled heartbeat, the neck sliding round you.
    Cloth lifts = bright again, the same shehnai a semitone flat and slower (wrong)."""
    tt = np.arange(N) / SR
    rng = np.random.default_rng(23)
    def lowpass(x, fc):
        X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (fq / fc) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)
    cW, lW = K["cover"], K["liftW"]
    wrong = tt >= lW
    beat = np.where(wrong, 1.15, 0.95)
    pos = np.cumsum(1.0 / (beat * SR))
    base = 293.66 * np.where(wrong, 2 ** (-1 / 12), 1.0)
    scale = [0, 1, 4, 5, 7, 8, 11, 12, 13, 16]              # Bhairav-ish
    ph = [4, 4, 5, 4, 3, 2, 1, 1, 0, 0, 2, 3, 4, 5, 6, 7, 6, 5, 4, 3, 2, 3, 2, 1, 0, 0]
    step = (pos * 1.5).astype(int) % len(ph)
    glide = 1 + 0.014 * np.sin(2 * np.pi * 5.2 * tt) * np.minimum(1, (pos * 1.5 % 1) / 0.3)
    fr = base * 2 ** (np.array(scale)[np.array(ph)[step]] / 12) * glide
    p1 = np.cumsum(fr / SR)
    lead = (np.sin(2 * np.pi * p1) + 0.55 * np.sin(4 * np.pi * p1) + 0.35 * np.sin(6 * np.pi * p1) + 0.2 * np.sin(8 * np.pi * p1)).astype(np.float32)
    lead *= (0.5 + 0.5 * np.minimum(1, (pos * 1.5 % 1) / 0.15)).astype(np.float32)
    lead = lowpass(lead, 3000); lead /= np.abs(lead).max() + 1e-9
    dr = base * 0.5
    drone = lowpass((2 * (np.cumsum(dr / SR) % 1) - 1).astype(np.float32) + 0.6 * (2 * (np.cumsum(dr * 1.5 / SR) % 1) - 1).astype(np.float32), 700)
    drone /= np.abs(drone).max() + 1e-9
    st = lambda x, w=0.96: np.stack([x, x * w], 1)
    off = -80
    g_band = automation([(0, -17), (K["r1"], -21), (K["stack"], -19), (K["count"], -23), (K["missing"], -25), (K["one"], -29), (K["every"], -32),
                         (K["pullW"] - 0.05, -34), (K["pullW"], off), (lW - 0.02, off), (lW, -21), (K["twist"], -26), (K["vest"], -23), (K["ask"], -27), (DUR, -30)])
    m0 = (st(lead) + st(drone, 1.0) * db(-6)) * g_band
    # birds: short chirps (sine sweeps), only while it is bright and calm
    birds = np.zeros((N, 2), np.float32)
    for j in range(int(DUR * 2.2)):
        t0 = rng.random() * DUR; n = int((0.05 + rng.random() * 0.08) * SR); x = np.arange(n) / SR
        f = (2600 + rng.random() * 2200) * (1 + 0.35 * np.sin(2 * np.pi * (8 + rng.random() * 10) * x))
        y = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 26) * np.minimum(1, x / 0.004)).astype(np.float32)
        pan = rng.random(); place(np.stack([y * (1 - pan * 0.6), y * (0.4 + pan * 0.6)], 1), t0, -30 - rng.random() * 6, buf=birds)
    birds *= automation([(0, 0), (K["every"], -4), (K["pullW"], -80), (lW - 0.02, -80), (lW + 0.3, 0), (K["yourNeck"], -6), (DUR, -6)])
    hum = bed("hum.mp3", "lowpass=f=260") * db(-24)
    dark = automation([(0, -80), (cW, -80), (cW + 0.3, 0), (lW - 0.02, 0), (lW, -80), (DUR, -80)])
    mn = rng.standard_normal(N).astype(np.float32); MX = np.fft.rfft(mn); fq = np.fft.rfftfreq(N, 1 / SR); MX[(fq < 80) | (fq > 900)] = 0
    wind = np.fft.irfft(MX, N).astype(np.float32); wind /= np.abs(wind).max() + 1e-9
    sw = np.interp(tt, np.arange(0, DUR + 2, 1.3), rng.random(int((DUR + 2) / 1.3) + 1)).astype(np.float32)
    air = st(wind * (0.5 + 0.5 * sw)) * automation([(0, -30), (K["pullW"], -30), (K["pullW"] + 0.2, -40), (cW, -80), (lW, -30), (DUR, -30)])
    rb = birds + air + hum * dark * db(-2)
    mu = load("music.mp3"); xf = int(2 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    m1 = loop[:N] * automation([(0, -40), (K["missing"], -40), (K["missing"] + 0.6, -28), (K["one"], -22), (K["every"], -18), (K["pullW"], -14), (K["eyes"], -12),
                                (K["bend"], -10), (K["face"], -9), (cW, -24), (K["under"], -14), (K["wrap"], -10), (lW, -40), (K["youChair"], -22), (K["yourNeck"], -14),
                                (K["twist"], -11), (K["vest"], -20), (K["ask"], -16), (DUR - 0.5, -22), (DUR, -40)])
    # ---- sound makers
    def snore(dur=0.9, f0=70):
        n = int(dur * SR); x = np.arange(n) / SR
        f = f0 * (1 + 0.15 * np.sin(2 * np.pi * 1.2 * x / dur)); sawv = 2 * ((np.cumsum(f) / SR) % 1) - 1
        rat = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 28 * x))                       # the rattle of a snore
        y = (sawv * rat + rng.standard_normal(n) * 0.5).astype(np.float32)
        y = lowpass(y, 700) * (np.sin(np.pi * x / dur) ** 1.5).astype(np.float32); y /= np.abs(y).max() + 1e-9
        return np.stack([y, y * 0.95], 1)
    creak = lambda r: load("stretch.mp3", f"asetrate=48000*{r},aresample=48000")
    clack = lambda sd: noise_burst(0.08, 300, 3500, sd, 0.001)
    patter = lambda sd: noise_burst(0.05, 3000, 9000, sd, 0.001) * 0.5
    def caw(sd):
        n = int(0.32 * SR); x = np.arange(n) / SR; f = 520 + 180 * np.sin(2 * np.pi * 9 * x)
        y = (np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.6 + np.random.default_rng(sd).standard_normal(n) * 0.4).astype(np.float32)
        y = lowpass(y, 2200) * np.exp(-x * 5).astype(np.float32) * np.minimum(1, x / 0.01).astype(np.float32); y /= np.abs(y).max() + 1e-9
        return np.stack([y, y * 0.8], 1)
    whoosh = lambda sd, d=0.8: noise_burst(d, 200, 3500, sd, 0.15) * 0.9
    # ---- cues: his snores (each one grows the neck: snore, then the creak and the bulbs rattling)
    SN = [(0.15, -8, 1.0), (2.7, -16, 0.6), (K["snoreW"] + 0.1, -6, 1.0), (K["growW"], -4, 1.2), (K["twitch"] + 0.55, -12, 0.7), (K["higherW"], -4, 1.2), (K["sleeping"] + 0.6, -14, 0.7)]
    for ts, g, big in SN:
        place(snore(0.9 * big, 62 + 10 * big), ts - 0.55 * big, g, fi=0.05, fo=0.2)
        place(creak(0.55 + 0.1 * big), ts, g - 4, fo=0.5, maxlen=1.2 * big)
        for j in range(int(5 * big)): place(load("tick.mp3", "highpass=f=1800"), ts + 0.05 + j * 0.07, g - 10 - j, maxlen=0.1)     # bulbs rattling
    place(boom, 0.05, -14, fo=0.8, maxlen=2.0)
    place(stinger, K["growW"] + 0.02, -12, fo=0.4, maxlen=1.0)
    for j in range(6): place(caw(300 + j), K["growW"] + 0.1 + j * 0.22, -16 - (j % 3))
    for j in range(10): place(noise_burst(0.06, 150, 1200, 320 + j, 0.002) * 0.7, K["growW"] + 0.05 + j * 0.05, -16)            # wings
    place(whoosh(30, 0.5), K["r1"] + 0.05, -14)                                                                            # cover ripped off
    place(clack(31), K["stackW"] + 0.2, -6); place(clack(32), K["stackW"] + 0.26, -14)
    place(heartbeat, K["r2"] + 0.2, -22, fi=0.2, fo=0.3, maxlen=1.6)
    t0 = K["stack"] + 0.1
    while t0 < K["count"] - 0.1: place(clack(int(t0 * 100)), t0, -12 - rng.random() * 4); t0 += 0.35
    place(stinger, K["higherW"] + 0.02, -12, fo=0.4, maxlen=1.0)
    for j in range(10): place(noise_burst(0.07, 2000, 6000, 400 + j, 0.003) * 0.5, K["count"] + 0.05 + j * 0.08, -18)       # pencil strokes
    place(tick, K["num"], -14); place(load("ding.mp3", "lowpass=f=2500"), K["missing"] - 0.4, -18)
    place(heartbeat, K["one"], -16, fi=0.1, fo=0.3, maxlen=K["pullW"] - K["one"])
    for j in range(4): place(load("tick.mp3", "lowpass=f=900"), K["one"] + 0.2 + j * 0.42, -16, maxlen=0.12)                 # your footsteps
    place(creak(0.4), K["sleeping"] + 0.1, -14, fo=0.5, maxlen=1.4)                                                         # the chair straining
    place(noise_burst(0.35, 300, 2500, 41, 0.01) * 0.9, K["pullW"] - 0.02, -8)                                              # chair scrape
    place(load("door_slam_wood.mp3", "lowpass=f=900"), K["pullW"] + 0.12, -6, maxlen=0.8)                                  # he hits the floor
    place(creak(0.7), K["pullW"] + 0.2, -10, fo=0.4, maxlen=1.0)
    place(riser, K["eyesW"] - len(riser) / SR, -15, fi=1.0, fo=0.004)
    place(load("smile_stinger.mp3"), K["eyesW"] - 0.04, -6, fo=0.5, maxlen=1.4); place(boom, K["eyesW"], -8, fo=0.8, maxlen=2.0)
    place(creak(0.32), K["bend"] + 0.1, -8, fo=0.8, maxlen=2.2)
    place(noise_burst(0.9, 120, 700, 42, 0.3) * 0.8, K["faceW"] - 0.3, -16, fo=0.5)                                         # his breath on you
    place(stinger, K["faceW"], -7, fo=0.5, maxlen=1.2)
    for j in range(9): place(noise_burst(0.12, 150, 1500, 500 + j, 0.002), K["downW"] - 0.1 + j * 0.09 + rng.random() * 0.04, -8 - (j % 3))   # bamboo clatter
    place(whoosh(43, 1.0), K["downW"] + 0.05, -6, fo=0.4); place(boom, cW, -6, fo=0.8, maxlen=2.4)
    place(heartbeat, K["under"] + 0.1, -12, fi=0.2, fo=0.3, maxlen=lW - K["under"] - 0.1)
    place(whisper, K["under"] + 0.4, -16, fi=0.3, fo=0.5, maxlen=1.8)
    place(noise_burst(1.5, 300, 2500, 44, 0.4) * 0.8, K["wrap"] + 0.1, -12, fo=0.5)                                          # skin sliding over cloth
    place(creak(0.45), K["wrap"] + 0.2, -10, fo=0.5, maxlen=1.6); place(creak(0.4), K["wrapW"] + 0.2, -9, fo=0.5, maxlen=1.6)
    place(stinger, K["wrapW"] + 0.05, -8, fo=0.5, maxlen=1.2)
    place(riser, lW - len(riser) / SR, -14, fi=1.0, fo=0.004)
    place(whoosh(45, 0.7), lW - 0.1, -8); place(boom, lW, -10, fo=0.8, maxlen=1.6)
    place(creak(0.5), K["yourNeck"] + 0.3, -9, fo=0.6, maxlen=2.4); place(creak(0.42), K["yourNeck"] + 1.4, -9, fo=0.6, maxlen=2.0)
    place(riser, K["twist"] - 0.05 - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(stinger, K["twist"] - 0.02, -6, fo=0.5, maxlen=1.4); place(boom, K["twist"], -6, fo=0.8, maxlen=2.4)
    for j in range(5): place(caw(600 + j), K["twist"] + 0.3 + j * 0.3, -18)
    place(clack(61), K["vest"] + 0.85, -8); place(clack(62), K["vest"] + 0.9, -14)
    place(load("smile_stinger.mp3", "lowpass=f=3000"), K["vestW"] - 0.3, -14, fo=0.5, maxlen=1.0)
    place(whisper, K["ask"] + 0.4, -16, fi=0.2, fo=0.5, maxlen=2.0)
    place(snore(0.8, 70), K["ask"] + 1.0, -16, fi=0.05, fo=0.2)
    place(boom, K["loop"] - 0.05, -13, fo=0.6, maxlen=1.0)
    return m1 + m0, rb


def part24():
    """NIGHT SHIFT S3 Ep 8 (SEASON FINALE) — the wedding video (NO VOICE). The score is the TAPE: a wedding band as a camcorder
    recorded it (a shehnai-like lead on a Kafi-ish phrase, original notes, over a 92 bpm dhol), squeezed into VHS sound: band-passed,
    wobbling with wow and flutter, under tape hiss. Every tape switch = a burst of static and the VCR head clunk. In the studio the band
    comes from the CRT (thinner, quieter) under the tube light's hum; CUT and PAUSE are hard plastic clicks. FF = the band squealing at
    triple speed. PAUSE = the band stops dead: only the paused tape's buzz and the tube hum, a heartbeat; his neck creaks as his head turns.
    Power out = tube flicker clicks, the room hum dies, the CRT keeps whining; every step he takes = a frame-advance click and a thud.
    Power back = the same band, slower and a semitone flat (wrong), with you on the tape."""
    tt = np.arange(N) / SR
    rng = np.random.default_rng(24)
    def lowpass(x, fc):
        X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (fq / fc) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)
    def band(x, lo, hi):
        X = np.fft.rfft(x, axis=0); fq = np.fft.rfftfreq(len(x), 1 / SR); X[(fq < lo) | (fq > hi)] = 0; return np.fft.irfft(X, len(x), axis=0).astype(np.float32)
    pW, bW, oW, cW = K["pressW"], K["backW"], K["outW"], K["coverW"]
    wrong = tt >= bW
    wow = 1 + 0.005 * np.sin(2 * np.pi * 0.55 * tt) + 0.0015 * np.sin(2 * np.pi * 7.1 * tt)
    beat = np.where(wrong, 0.78, 0.652)                     # 92 bpm, slower after the power comes back
    pos = np.cumsum(1.0 / (beat * SR))
    base = 311.13 * np.where(wrong, 2 ** (-1 / 12), 1.0) * wow
    scale = [0, 2, 3, 5, 7, 9, 10, 12, 14, 15]              # Kafi-ish
    ph = [4, 4, 5, 6, 7, 6, 5, 4, 3, 4, 2, 1, 0, 1, 2, 4, 5, 4, 3, 2, 3, 1, 0, 0, 7, 8, 7, 6, 5, 4, 2, 1]
    step = (pos * 2).astype(int) % len(ph)
    glide = 1 + 0.013 * np.sin(2 * np.pi * 5.4 * tt) * np.minimum(1, (pos * 2 % 1) / 0.3)
    fr = base * 2 ** (np.array(scale)[np.array(ph)[step]] / 12) * glide
    p1 = np.cumsum(fr / SR)
    lead = (np.sin(2 * np.pi * p1) + 0.6 * np.sin(4 * np.pi * p1) + 0.4 * np.sin(6 * np.pi * p1) + 0.25 * np.sin(8 * np.pi * p1)).astype(np.float32)
    lead *= (0.55 + 0.45 * np.minimum(1, (pos * 2 % 1) / 0.12)).astype(np.float32)
    lead /= np.abs(lead).max() + 1e-9
    dr = base * 0.5
    drone = lowpass((2 * (np.cumsum(dr / SR) % 1) - 1).astype(np.float32) + 0.6 * (2 * (np.cumsum(dr * 1.5 / SR) % 1) - 1).astype(np.float32), 900)
    drone /= np.abs(drone).max() + 1e-9
    st = lambda x, w=0.96: np.stack([x, x * w], 1)
    def thump(f0=100, dur=0.3, dec=12):
        n = int(dur * SR); x = np.arange(n) / SR; f = f0 * (1 + 0.6 * np.exp(-x * 35))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * dec); y[:200] += rng.standard_normal(200) * 0.4
        return np.stack([y, y], 1).astype(np.float32)
    dh, ta = thump(), thump(260, 0.1, 20)
    groove = np.zeros((N, 2), np.float32)
    t0 = 0.0
    while t0 < DUR:
        b = 0.78 if t0 > bW else 0.652
        place(dh, t0, -2, buf=groove); place(ta, t0 + b * 0.5, -7, buf=groove); place(ta, t0 + b * 0.75, -9, buf=groove); place(dh, t0 + b, -4, buf=groove); place(ta, t0 + b * 1.5, -8, buf=groove)
        t0 += 2 * b
    hissn = rng.standard_normal((N, 2)).astype(np.float32)
    tapeband = band(st(lead) + st(drone, 1.0) * db(-7) + groove * db(-1), 320, 3600)
    tapeband /= np.abs(tapeband).max() + 1e-9
    tapeband = tapeband + band(hissn, 4000, 12000) * 0.05
    off = -80
    room = -7                                                  # heard from the CRT in the studio
    tons = K["tonight"] + 1.45
    g_tape = automation([(0, -14), (K["r1"] - 0.02, -14), (K["r1"], -14 + room), (K["r2"] - 0.02, -14 + room), (K["r2"], off), (K["every"] - 0.02, off), (K["every"], -14 + room),
                         (K["back1"] - 0.02, -14 + room), (K["back1"], -14), (K["tonight"] - 0.02, -15), (K["tonight"], off), (tons - 0.02, off), (tons, -15 + room), (K["cousin"] - 0.02, -15 + room),
                         (K["cousin"], -15), (K["aunty"] - 0.02, -15), (K["aunty"], -15 + room), (pW - 0.01, -16 + room), (pW, off), (bW - 0.02, off), (bW + 0.4, -17 + room),
                         (K["behind"] - 0.02, -17 + room), (K["behind"], -16), (K["edits"] - 0.02, -16), (K["edits"], -17 + room), (K["ask"] - 0.02, -17 + room), (K["ask"], -18), (DUR, -20)])
    m0 = tapeband * g_tape
    # FF: the same band at triple speed, squealing, plus the transport whirr
    ffl = np.sin(2 * np.pi * np.cumsum(fr * 3.1 / SR)).astype(np.float32) + 0.5 * np.sin(4 * np.pi * np.cumsum(fr * 3.1 / SR)).astype(np.float32)
    ffm = band(st(ffl), 600, 5000) * automation([(0, off), (K["r2"] - 0.01, off), (K["r2"] + 0.08, -22), (K["every"] - 0.08, -22), (K["every"], off), (DUR, off)])
    whirr = load("motor.mp3", "asetrate=48000*1.8,aresample=48000,highpass=f=300")
    # paused tape: a jittery low buzz (the frozen frame) from PAUSE to the power coming back
    pz = band(st(rng.standard_normal(N).astype(np.float32)), 90, 1300) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 30 * tt)))[:, None].astype(np.float32)
    pz = pz / (np.abs(pz).max() + 1e-9) * automation([(0, off), (pW, off), (pW + 0.05, -34), (oW, -34), (oW + 0.4, -30), (cW + 0.3, -28), (cW + 0.5, off), (DUR, off)])
    # the studio: tube light hum while it is on; CRT whine in the dark
    studio_on = automation([(0, off), (K["r1"] - 0.02, off), (K["r1"], 0), (K["r2"] - 0.02, 0), (K["r2"], -6), (K["back1"] - 0.02, -6), (K["back1"], off), (K["tonight"] - 0.02, off),
                            (K["tonight"], 0), (K["cousin"] - 0.02, 0), (K["cousin"], off), (K["aunty"] - 0.02, off), (K["aunty"], 0), (K["freeze"] - 0.02, 0), (K["freeze"], off),
                            (K["out"] - 0.02, off), (K["out"], 0), (oW, 0), (oW + 0.5, off), (bW - 0.02, off), (bW, 0), (K["behind"] - 0.02, 0), (K["behind"], off),
                            (K["edits"] - 0.02, off), (K["edits"], 0), (K["ask"] - 0.02, 0), (K["ask"], off), (DUR, off)])
    hum = bed("hum.mp3", "lowpass=f=320") * db(-21) * studio_on
    wh = st(np.sin(2 * np.pi * 7850 * tt).astype(np.float32) * 0.3 + lowpass(rng.standard_normal(N).astype(np.float32), 200) * 0.4)
    whine = wh * automation([(0, off), (oW + 0.3, off), (oW + 0.8, -36), (cW + 0.3, -32), (cW + 0.6, off), (DUR, off)])
    rb = hum + whine + pz + ffm
    mu = load("music.mp3"); xf = int(2 * SR); ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]
    loop = np.concatenate([mu[:-xf], mu[-xf:] * (1 - ramp) + mu[:xf] * ramp, mu[xf:]])
    while len(loop) < N: loop = np.concatenate([loop, loop])
    m1 = loop[:N] * automation([(0, -40), (K["closer"], -40), (K["closer"] + 0.5, -26), (K["tonight"], -30), (K["aunty"], -28), (K["fam"], -24), (pW, -18), (K["freeze"], -16),
                                (K["turnW"], -12), (oW, -12), (K["stays"], -11), (K["walks"], -9), (cW, -8), (cW + 0.6, -30), (bW - 0.1, -40), (bW, -24), (K["behind"], -16),
                                (K["twist"], -11), (K["edits"], -18), (K["chairW"], -12), (K["ask"], -16), (DUR - 0.5, -22), (DUR, -40)])
    # ---- sound makers
    def static(sd, d=0.18):
        x = band(np.random.default_rng(sd).standard_normal((int(d * SR), 2)).astype(np.float32), 300, 9000)
        return x / (np.abs(x).max() + 1e-9) * np.exp(-np.linspace(0, 3, len(x)))[:, None].astype(np.float32)
    head = load("door_slam_wood.mp3", "lowpass=f=700,highpass=f=80")              # the VCR head clunk
    def key(sd):                                                                   # a hard plastic key: click + body knock
        a = noise_burst(0.06, 200, 1200, sd + 1, 0.001) * 0.6; b = noise_burst(0.035, 1500, 7000, sd, 0.0005) * 0.9
        a[: len(b)] += b; return a
    creak = lambda r: load("stretch.mp3", f"asetrate=48000*{r},aresample=48000")
    # ---- cues
    place(boom, 0.05, -14, fo=0.8, maxlen=2.0)
    place(static(1, 0.14), 0.2, -14); place(load("smile_stinger.mp3", "lowpass=f=2500"), 0.24, -16, fo=0.5, maxlen=1.0)
    for i, ts in enumerate([K["same"], K["y96"], K["y04"], K["y19"]]): place(static(10 + i, 0.14), ts, -12); place(head, ts, -16, maxlen=0.3)
    place(creak(0.6), K["same"] + 1.1, -16, fo=0.4, maxlen=0.9)
    place(load("smile_stinger.mp3"), K["older"] + 0.7, -12, fo=0.5, maxlen=1.2)
    place(key(20), K["cutW"] - 0.02, -6); place(static(21, 0.2), K["r1scr"] + 0.2, -12)
    place(key(22), K["r2"] + 0.05, -10)
    place(whirr, K["r2"], -20, fi=0.1, fo=0.2, maxlen=K["every"] - K["r2"])
    place(stinger, K["r2W"], -14, fo=0.4, maxlen=0.9)
    place(key(23), K["cutA"] - 0.02, -6); place(static(24), K["back1"], -10); place(head, K["back1"], -16, maxlen=0.3)
    place(static(25), K["closer"], -10); place(riser, K["closerW"] - len(riser) / SR, -18, fi=1.0, fo=0.004)
    place(stinger, K["closerW"] + 0.02, -9, fo=0.4, maxlen=1.0); place(boom, K["closerW"], -10, fo=0.8, maxlen=2.0)
    place(load("motor.mp3", "lowpass=f=1200"), K["tonight"] + 0.25, -16, fi=0.05, fo=0.2, maxlen=1.2)              # tape loading
    place(head, K["tonight"] + 1.4, -8, maxlen=0.4); place(key(26), K["tonight"] + 1.42, -10)
    place(static(27), K["cousin"], -12)
    for j in range(6): place(load("tick.mp3", "highpass=f=2500"), K["pauseIt"] + 0.05 + j * 0.06, -16 - j)          # her bangles
    place(heartbeat, K["fam"] + 0.2, -16, fi=0.2, fo=0.3, maxlen=pW - K["fam"] - 0.2)
    place(key(28), pW - 0.02, -5); place(head, pW + 0.02, -12, maxlen=0.25)
    place(heartbeat, K["freeze"] + 0.2, -12, fi=0.1, fo=0.3, maxlen=K["turnW"] - K["freeze"])
    place(creak(0.38), K["turnW"], -6, fo=0.6, maxlen=1.6)
    place(riser, K["turnW"] + 0.4 - len(riser) / SR, -16, fi=1.0, fo=0.004)
    place(load("smile_stinger.mp3"), K["turnW"] + 0.38, -5, fo=0.5, maxlen=1.4); place(boom, K["turnW"] + 0.4, -7, fo=0.8, maxlen=2.2)
    for j in range(5): place(load("buzz.mp3", "highpass=f=400"), oW + j * 0.1, -14 - j * 2, maxlen=0.06)            # tube flicker
    place(load("lights_off.mp3"), oW + 0.45, -8, maxlen=1.2); place(boom, oW + 0.5, -10, fo=0.8, maxlen=2.0)
    place(whisper, K["stays"] + 0.5, -18, fi=0.3, fo=0.5, maxlen=1.8)
    for j, ts in enumerate([K["walkW"], K["walkW"] + 0.42, K["walkW"] + 0.84, K["walkW"] + 1.26, K["walkW"] + 1.68]):
        place(load("tick.mp3", "lowpass=f=3000"), ts, -10, maxlen=0.1)                                             # frame advance
        place(load("door_slam_wood.mp3", "lowpass=f=500"), ts + 0.02, -12 + j, maxlen=0.35)                         # his step
    place(riser, cW + 0.2 - len(riser) / SR, -13, fi=1.0, fo=0.004)
    place(stinger, cW + 0.2, -5, fo=0.5, maxlen=1.4); place(boom, cW + 0.22, -5, fo=0.8, maxlen=2.6)
    for j in range(3): place(load("button.mp3"), bW - 0.12 + j * 0.06, -12, maxlen=0.08)                              # tube starter clicks
    place(boom, bW, -9, fo=0.8, maxlen=1.8); place(load("buzz.mp3", "highpass=f=300"), bW, -18, maxlen=0.4)
    place(creak(0.9), bW + 0.3, -18, fo=0.5, maxlen=1.2)                                                              # the empty chair turning
    place(static(30), K["behind"], -12); place(whisper, K["behind"] + 0.4, -18, fi=0.2, fo=0.5, maxlen=1.6)
    place(riser, K["twist"] - len(riser) / SR, -15, fi=1.0, fo=0.004)
    place(static(31, 0.22), K["twist"], -8); place(stinger, K["twist"] + 0.12, -5, fo=0.5, maxlen=1.4); place(boom, K["twist"] + 0.15, -6, fo=0.8, maxlen=2.4)
    place(key(32), K["editW"] - 0.02, -6)
    place(creak(0.5), K["chairW"] - 0.15, -8, fo=0.5, maxlen=1.2)
    place(load("smile_stinger.mp3"), K["chairW"] + 0.25, -7, fo=0.5, maxlen=1.2)
    place(whisper, K["ask"] + 0.4, -16, fi=0.2, fo=0.5, maxlen=2.0)
    place(static(33, 0.14), K["loop"] - 0.02, -14); place(boom, K["loop"] - 0.05, -13, fo=0.6, maxlen=1.0)
    return m1 + m0, rb


def part101():
    """IN THIS TOWN #1 (P1 x P5) - an ORIGINAL phonk / Jersey-club style beat at 140 bpm built here from synthesized parts (808 kick
    with a long sub tail, clap, hats, a detuned cowbell riff), with OUR OWN "huss" breaths (cut from this episode's voice take) chopped
    in as percussion. Intro: the cowbell riff muffled as if from behind the windows + chiptune bleeps (everyone gaming) + two sets of
    footsteps, his and a much heavier one in the same rhythm. The beat drops on the first HUSS, sinks when he stops, a record scratch
    freezes it on "didn't stop", it DROPS again on "behind me" with the giant's huss in sync, tape-stops on "paused", and comes back
    for the loop. No samples from any other creator or song."""
    rng = np.random.default_rng(101)
    BPM = 140.0; b = 60 / BPM; s16 = b / 4
    st = lambda x, w=0.94: np.stack([x, x * w], 1).astype(np.float32)
    def lowpass(x, fc):
        X = np.fft.rfft(x, axis=0); fq = np.fft.rfftfreq(len(x), 1 / SR); X *= (1 / (1 + (fq / fc) ** 4))[:, None]; return np.fft.irfft(X, len(x), axis=0).astype(np.float32)
    def kick(dur=0.62, f0=48, drive=2.2, click=0.35):
        n = int(dur * SR); x = np.arange(n) / SR; f = f0 * (1 + 4.5 * np.exp(-x * 45))
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 3.2); y = np.tanh(y * drive) / np.tanh(drive)
        y[:240] += rng.standard_normal(240) * click * np.linspace(1, 0, 240); return st(y, 1.0)
    def clap():
        n = int(0.32 * SR); x = np.arange(n) / SR; nz = noise_burst(0.32, 900, 7000, 7, 0.001)[:, 0]
        env = np.exp(-x * 22) + 0.6 * np.exp(-np.maximum(0, x - 0.011) * 30) * (x > 0.011) + 0.5 * np.exp(-np.maximum(0, x - 0.023) * 26) * (x > 0.023)
        return st(nz * env * 0.9, 0.9)
    def hat(op=False):
        n = int((0.25 if op else 0.06) * SR); nz = noise_burst(n / SR, 7000, 16000, 11 + op, 0.0005)[:, 0]
        return st(nz * np.exp(-np.arange(n) / SR * (12 if op else 70)) * 0.5, 0.8)
    def bell(semi, dur=0.32):
        f1 = 587.33 * 2 ** (semi / 12); f2 = f1 * 1.4835; n = int(dur * SR); x = np.arange(n) / SR
        y = (np.sign(np.sin(2 * np.pi * f1 * x)) + np.sign(np.sin(2 * np.pi * f2 * x * 1.003))) * 0.5
        y = y * (np.exp(-x * 14) * 0.85 + np.exp(-x * 3.5) * 0.15)
        return st(y.astype(np.float32), 0.97)
    def sub(semi, dur):
        n = int(dur * SR); x = np.arange(n) / SR; f = 38.9 * 2 ** (semi / 12)
        y = np.tanh(1.8 * np.sin(2 * np.pi * f * x)) * np.minimum(1, x / 0.005) * np.exp(-x * 1.4); return st(y, 1.0)
    vo_src = load(PD / "audio" / "vo_fast.wav", mono=True)
    def huss_s(i, pitch=1.0, cut=0.42):
        a = [8.391, 9.28, 10.08][i]; seg = vo_src[int(a * SR): int((a + cut) * SR)].copy()
        seg *= np.minimum(1, np.arange(len(seg)) / (0.004 * SR)) * np.exp(-np.arange(len(seg)) / SR * 5)
        x = st(seg, 1.0)
        if pitch != 1.0:
            n2 = int(len(seg) / pitch); xi = np.linspace(0, len(seg) - 1, n2); y = np.interp(xi, np.arange(len(seg)), seg).astype(np.float32); x = st(y, 1.0)
        return x / (np.abs(x).max() + 1e-9)
    riff = [(0, 0), (3, 0), (6, 3), (8, 0), (10, 5), (11, 3), (14, -2)]           # (16th step, semitone) - our own 1-bar riff
    riff2 = [(0, 0), (3, 0), (6, 3), (8, 7), (10, 5), (12, 3), (14, 2)]
    bass = [(0, 0, 6), (6, 0, 2), (8, 3, 3), (11, 3, 3), (14, -2, 2)]
    kicks = [0, 6, 8, 11, 14]; claps = [4, 12]
    def beat(t0, t1, grid0, buf_d, buf_m, hard=False, huss=True, muff=False):
        k = int(np.floor((t0 - grid0) / s16)); bar_i = 0
        while True:
            tt = grid0 + k * s16
            if tt >= t1: break
            if tt >= t0 - 1e-6:
                step = k % 16; bar = (k // 16)
                if not muff:
                    if step in kicks: place(kick(drive=3.2 if hard else 2.2), tt, -3 if hard else -5, buf=buf_d)
                    if step in claps: place(clap(), tt, -9, buf=buf_d)
                    if step % 2 == 0: place(hat(), tt, -19 + (3 if step % 4 == 2 else 0), buf=buf_d)
                    elif bar % 2 == 1 and step in (13, 15): place(hat(), tt, -22, buf=buf_d)
                    if step == 2 and bar % 4 == 3: place(hat(True), tt, -20, buf=buf_d)
                    for (sp, semi, ln) in bass:
                        if step == sp: place(sub(semi, ln * s16 + 0.05), tt, -6, buf=buf_d)
                    if huss and step in (7, 15): place(huss_s(bar % 3, 1.0, 0.3), tt - 0.03, -12, buf=buf_d)
                for (sp, semi) in (riff2 if bar % 4 == 3 else riff):
                    if step == sp: place(bell(semi), tt, -14 if not muff else -16, buf=buf_m)
            k += 1
    drums = np.zeros((N, 2), np.float32); bells = np.zeros((N, 2), np.float32)
    TS = K["stopped"] - 0.05
    beat(0.0, K["h1"], K["h1"], drums, bells, muff=True)                                    # intro: bells only (muffled)
    bells[: int(K["h1"] * SR)] = lowpass(bells[: int(K["h1"] * SR)], 900) * 1.4
    beat(K["h1"], TS + 0.45, K["h1"], drums, bells)
    secB = (drums + bells).copy()
    d2 = np.zeros((N, 2), np.float32); b2 = np.zeros((N, 2), np.float32)
    beat(K["behind"], K["paused"] + 0.4, K["behind"], d2, b2, hard=True, huss=False)
    for s in K["sync"]: place(huss_s(0, 1.0, 0.34), s - 0.03, -9, buf=d2); place(huss_s(1, 0.72, 0.42), s + 0.01, -10, buf=d2)
    secC = d2 + b2
    d3 = np.zeros((N, 2), np.float32); b3 = np.zeros((N, 2), np.float32)
    beat(K["outro"], DUR, K["outro"], d3, b3, hard=True)
    for s in K["endHuss"]: place(huss_s(2, 0.72, 0.42), s, -10, buf=d3)
    secD = d3 + b3
    # section B sinks when he stops: crossfade to a low-passed copy, then fade
    i0, i1 = int(TS * SR), int((TS + 0.9) * SR)
    lp = lowpass(secB[i0 - SR // 2: i1 + SR // 2], 380)[SR // 2: SR // 2 + (i1 - i0)]
    ramp = np.linspace(0, 1, i1 - i0, dtype=np.float32)[:, None]
    secB[i0:i1] = secB[i0:i1] * (1 - ramp) + lp * ramp * (1 - ramp)
    secB[i1:] = 0
    # section C tape-stops on "paused"
    p0 = int((K["paused"] - 0.02) * SR); L = int(0.42 * SR)
    seg = secC[p0: p0 + int(0.6 * SR)].copy(); rate = np.linspace(1, 0, L) ** 1.3; pos = np.cumsum(rate)
    ts = np.stack([np.interp(pos, np.arange(len(seg)), seg[:, c]) for c in (0, 1)], 1).astype(np.float32) * np.linspace(1, 0, L)[:, None] ** 0.5
    secC[p0:p0 + L] = ts; secC[p0 + L:] = 0
    music = (secB + secC + secD) * automation([(0, 2), (K["h1"] - 0.05, 2), (K["h1"], -15), (K["gap"], -15), (K["behind"] - 0.05, -15), (K["behind"], -14.5), (K["rhythm"] - 0.1, -14.5), (K["rhythm"], -15), (Ln_end9 := K["rhythm"] + 0.9, -15), (K["windows"] - 0.1, -11), (K["windows"], -15), (K["outro"] - 0.05, -15), (K["outro"], -9), (DUR, -9)])
    # ---- beds: night crickets + muffled chiptune from the windows (until the pause) + hum
    crick = np.zeros((N, 2), np.float32)
    for j in range(int(DUR * 1.3)):
        n = int(0.09 * SR); x = np.arange(n) / SR; f = 3300 + 1300 * np.sin(2 * np.pi * (14 + rng.random() * 8) * x)
        y = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 30) * np.minimum(1, x / 0.004)).astype(np.float32)
        place(np.stack([y, y * 0.7], 1), j / 1.3 + rng.random() * 0.5, -32, buf=crick)
    chip = np.zeros((N, 2), np.float32)
    tc = 0.0
    while tc < K["paused"]:
        n = int(0.07 * SR); x = np.arange(n) / SR; f = 220 * 2 ** (rng.integers(0, 24) / 12)
        y = np.sign(np.sin(2 * np.pi * f * x)) * np.exp(-x * 25) * 0.6
        place(np.stack([y, y * 0.6], 1).astype(np.float32), tc, -20, buf=chip); tc += 0.09 + rng.random() * 0.2
    chip = lowpass(chip, 1300)
    beds = crick + chip * automation([(0, 8), (K["h1"] - 0.1, 8), (K["h1"], -6), (K["looks"], 0), (K["tonight"], -8), (K["paused"], -8), (K["paused"] + 0.02, -80), (DUR, -80)]) \
        + bed("hum.mp3", "lowpass=f=220") * db(-30)
    # ---- footsteps: his (light) and the giant's (heavy, same rhythm) while running
    def thud(f0=70, dur=0.25, dec=18, nz=0.3, sd=0):
        n = int(dur * SR); x = np.arange(n) / SR; y = np.sin(2 * np.pi * f0 * x * (1 + np.exp(-x * 30))) * np.exp(-x * dec)
        y = y + noise_burst(dur, 300, 3000, sd, 0.002)[:, 0] * nz * np.exp(-x * 30); return st(y.astype(np.float32), 0.9)
    stepT = 1 / 2.5; tk = 0.12; j = 0
    while tk < TS:
        place(thud(120, 0.15, 30, 0.5, 200 + j), tk, -20)
        place(thud(42, 0.5, 7, 0.15, 300 + j), tk + 0.02, -12 if tk < K["h1"] else -16)
        tk += stepT; j += 1
    for s in K["sync"]: place(thud(40, 0.5, 7, 0.1, 400), s, -14)
    for s in [K["outro"] + 0.1 + i * stepT for i in range(6)]: place(thud(42, 0.5, 7, 0.15, 500), s, -13)
    # ---- cues
    place(boom, 0.0, -10, fo=0.8, maxlen=1.6)
    place(huss_s(1, 0.72, 0.42), 0.55, -16)                                              # the giant's breath under "In this town"
    place(load("sent.mp3"), K["gta"] + 0.05, -14, maxlen=0.5)                            # sticker pop
    place(noise_burst(0.25, 600, 4000, 21, 0.005) * 0.6, K["weeks"] + 0.15, -16)            # calendar pop
    place(load("button.mp3"), K["except"] + 0.36, -10, maxlen=0.2)                          # freeze-zoom hit
    place(load("sent.mp3"), K["chow"] - 0.1, -14, maxlen=0.5)                              # name card
    def whistle(dur=0.42, sd=0):
        n = int(dur * SR); x = np.arange(n) / SR; f = 2900 + 260 * np.sign(np.sin(2 * np.pi * 34 * x)) * 0.5 + 120 * np.sin(2 * np.pi * 34 * x)
        y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, x / 0.01) * np.minimum(1, (dur - x) / 0.04) * 0.6
        y = y + noise_burst(dur, 2500, 6000, sd, 0.01)[:, 0] * 0.1; return st(y.astype(np.float32), 0.9)
    place(whistle(0.5, 1), K["whistle"] - 0.05, -12)
    for i in range(3): place(whistle(0.22, 2 + i), K["doors"] + i * 0.34, -14)
    place(load("sent.mp3"), K["someone"] + 0.05, -16, maxlen=0.4)                          # red circle
    place(load("stretch.mp3", "asetrate=48000*0.7,aresample=48000"), K["looks"] + 0.2, -16, fo=0.4, maxlen=0.9)
    place(stinger, K["looks"] + 0.55, -15, fo=0.4, maxlen=0.9)
    # his panting after the stop, then held breath (silence) while the giant's breaths come from behind (pitched down, echo)
    for i, s in enumerate([TS + 0.25, TS + 0.7]): place(huss_s(i, 1.0, 0.36), s, -14)
    gb = lambda i: load(PD / "audio" / "vo_fast.wav", f"atrim={[8.391, 9.28, 10.08][i]}:{[8.391, 9.28, 10.08][i] + 0.45},asetrate=48000*0.74,aresample=48000,aecho=0.8:0.5:60|140:0.35|0.2,lowpass=f=2600")
    place(gb(0), K["gh"][0], -6, fo=0.2); place(gb(1), K["gh"][1], -5, fo=0.2)
    for s in (K["g1"] + 0.5, K["g2"] + 0.45): place(gb(2), s, -12, fo=0.2)
    place(heartbeat, K["gap"], -17, fi=0.2, fo=0.3, maxlen=K["didnt"] - K["gap"])
    # record scratch + freeze on "didn't stop"
    n = int(0.32 * SR); x = np.arange(n) / SR; fsw = 250 + 700 * np.sin(np.pi * x / 0.32) ** 2
    scr = np.sign(np.sin(2 * np.pi * np.cumsum(fsw) / SR)) * 0.4 + noise_burst(0.32, 800, 5000, 31, 0.002)[:, 0] * 0.6
    place(st((scr * np.exp(-x * 4)).astype(np.float32)), K["didnt"] - 0.02, -8)
    tone = st((np.sin(2 * np.pi * 6000 * np.arange(int(1.1 * SR)) / SR) * 0.08).astype(np.float32))
    place(tone, K["didnt"] + 0.25, -26, fi=0.3, fo=0.3)
    place(riser, K["behind"] - len(riser) / SR, -12, fi=0.8, fo=0.004)
    place(boom, K["behind"] - 0.02, -5, fo=0.8, maxlen=2.2); place(stinger, K["behind"], -8, fo=0.5, maxlen=1.2)
    # paused: a pause blip; hiding: curtains + door locks rolling towards us
    for i, f in enumerate((880, 660)):
        n = int(0.09 * SR); x = np.arange(n) / SR; y = np.sin(2 * np.pi * f * x) * np.exp(-x * 20); place(st(y.astype(np.float32)), K["paused"] + 0.05 + i * 0.09, -12)
    place(noise_burst(0.35, 1500, 8000, 41, 0.05) * 0.7, K["hidingW"] + 0.02, -12)
    for i in range(7): place(load("button.mp3"), K["hidingW"] + 0.3 + i * 0.09, -14 - i * 0.5, maxlen=0.12)
    place(heartbeat, K["and"], -14, fi=0.1, fo=0.2, maxlen=K["black"] - K["and"])
    place(load("stretch.mp3", "asetrate=48000*0.6,aresample=48000"), K["and"] + 0.1, -12, fo=0.4, maxlen=1.2)
    place(stinger, K["stopRun"], -9, fo=0.4, maxlen=1.0)
    place(boom, K["black"], -4, fo=0.9, maxlen=2.4); place(load("smile_stinger.mp3"), K["black"] + 0.05, -12, fo=0.5, maxlen=1.0)
    place(boom, K["loop"] + 0.1, -14, fo=0.4, maxlen=0.6)
    return music, beds


music, beds = {1: part1, 2: part2, 3: part3, 4: part4, 5: part5, 6: part6, 7: part7, 8: part8, 9: part9, 10: part10, 11: part11, 12: part12, 13: part13, 14: part14, 15: part15, 16: part16, 17: part17, 18: part18, 19: part19, 20: part20, 21: part21, 22: part22, 23: part23, 24: part24, 101: part101}[PART]()
if PART in (3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24): sfx *= db(-1.2)
music = music * duck_gain
beds = beds * duck_gain
sfx = sfx * db(-5 * duck).astype(np.float32)[:, None]  # keep SFX >= 8 dB under the voice
if PART == 22 and not NOVOICE:  # voiced rebuild of S3 Ep 6 (2026-12-10): the hits were mixed for the no-voice cut; pull them under the voice
    L14 = T["lines"][13]
    sfx = sfx * automation([(0, -4), (L14["start"] - 0.1, -4), (L14["start"], -9), (L14["end"], -9), (L14["end"] + 0.1, -4), (DUR, -4)])
mix = vo2 + music + beds + sfx
np.save(str(OUT / "stems.npy"), np.stack([vo2[:, 0], music[:, 0], beds[:, 0], sfx[:, 0]]))
peak = float(np.max(np.abs(mix)))
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix = mix[: int(DUR * SR)]
wwav(OUT / "mix_pre.wav", mix, 2)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / "mix_pre.wav"), "-af",
                "loudnorm=I=-14:TP=-1.2:LRA=11", "-ar", str(SR), str(OUT / "mix.wav")], check=True)
print(f"part {PART} mix written; pre-limit peak {peak:.3f}")
