"""Whisper checks every take, the best one per chunk is kept, cut into lines, sped up a little; word times are aligned to the script.
Writes <out>/L_<chunk>_<i>.wav (44.1 kHz) + .mp3 and lines.json.   python3 vo_make.py <takes_dir> <out_dir> [force: C3=12,C5=11] [grandma voice]"""
import difflib, glob, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
HERE = os.path.dirname(os.path.abspath(__file__))
CH = json.load(open(os.path.join(HERE, "vo_lines.json")))
src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
force = dict(x.split("=") for x in sys.argv[3].split(",") if "=" in x) if len(sys.argv) > 3 else {}
GVS = dict(x.split("=") for x in sys.argv[4].split(",")) if len(sys.argv) > 4 else {"M": "af_bella", "V": "bm_george"}
W = WhisperModel("small.en", device="cpu", compute_type="int8")
AF = "asetrate={sr}*1.04,aresample=44100,atempo={tempo},highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,highshelf=f=4500:g=3,alimiter=limit=0.9"
N = {"4": "four", "5": "five", "1": "one", "10": "ten", "11": "eleven", "gonna": "going to"}


def toks(s):
    o = []
    for w in s.lower().replace("...", " ").replace("-", " ").split():
        w = w.strip(".,?!'\"…")
        o += N.get(w, w).split()
    return [w for w in o if w]


def hear(a, sr):
    b = np.interp(np.arange(0, len(a) + sr * 0.4, sr / 16000), np.arange(len(a)), a, right=0).astype(np.float32)
    s, _ = W.transcribe(b, word_timestamps=True, language="en", beam_size=5)
    h = []
    for q in s:
        for w in q.words:
            t = toks(w.word)
            h += [(w.start + (w.end - w.start) * i / len(t), w.start + (w.end - w.start) * (i + 1) / len(t), x, w.probability) for i, x in enumerate(t)]
    return h


def words(text, a, sr):
    h, sw, L = hear(a, sr), text.split(), len(a) / sr
    tk = [(x, i) for i, w in enumerate(sw) for x in toks(w)]
    tim = {}
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [x[2] for x in h], [x for x, _ in tk], autojunk=False).get_opcodes():
        if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
            for d in range(j2 - j1):
                i = tk[j1 + d][1]
                tim[i] = (min(tim.get(i, (9, 0))[0], h[i1 + d][0]), max(tim.get(i, (9, 0))[1], h[i1 + d][1]))
    cl = np.cumsum([0] + [len(w) + 1 for w in sw]) / sum(len(w) + 1 for w in sw) * L
    r = []
    for i, w in enumerate(sw):
        s, e = tim.get(i, (cl[i], cl[i + 1]))
        s = max(s, r[-1][0] + 0.06 if r else 0.0)
        r.append([round(float(min(s, L - 0.05)), 3), round(float(min(max(e, s + 0.08), L)), 3), w])
    r[0][0] = min(r[0][0], 0.10)
    return r, " ".join(x[2] for x in h)


res = {}
for k, (who, lines) in CH.items():
    if who != "K":
        GV = GVS[who]
        a, sr = sf.read(f"{src}/{k}_{GV}.wav", dtype="float32")
        sf.write(f"{out}/L_{k}_0.wav", a, sr)
        w, heard = words(lines[0], a, sr)
        res[f"{k}_0"] = dict(text=lines[0], who=GV, dur=round(len(a) / sr, 3), words=w)
        print(k, GV, "|", heard)
        continue
    text, best = " ".join(lines), None
    for f in sorted(glob.glob(f"{src}/{k}_*.wav")):
        a, sr = sf.read(f, dtype="float32")
        h = hear(a, sr)
        r = difflib.SequenceMatcher(None, toks(text), [x[2] for x in h], autojunk=False).ratio()
        p = float(np.mean([x[3] for x in h])) if h else 0
        sd = re.search(r"_(\d+)\.wav", f).group(1)
        score = r * 3 + p + (10 if force.get(k) == sd else 0)
        print(f"{k} {sd}: match {r:.2f} clear {p:.2f} {len(a)/sr:.2f}s | " + " ".join(x[2] for x in h), flush=True)
        if best is None or score > best[0]:
            best = (score, a, sr, h, sd)
    _, a, sr, h, sd = best
    env = np.convolve(np.abs(a), np.ones(int(0.02 * sr)) / int(0.02 * sr), "same")
    cuts, n = [0], 0
    for l in lines[:-1]:
        n += len(toks(l))
        i = min(n, len(h) - 1)
        lo, hi = int(max(0, h[i - 1][1] - 0.15) * sr), int((h[i][0] + 0.15) * sr)
        cuts.append(lo + int(np.argmin(env[lo:hi])) if hi > lo else lo)
    cuts.append(len(a))
    for i, (l, s, e) in enumerate(zip(lines, cuts, cuts[1:])):
        p = a[s:e].copy()
        ix = np.nonzero(np.abs(p) > 0.015)[0]
        p = p[max(0, ix[0] - int(0.012 * sr)):min(len(p), ix[-1] + int(0.06 * sr))]
        p[:60] *= np.linspace(0, 1, 60)
        p[-400:] *= np.linspace(1, 0, 400)
        p = p / (np.sqrt(np.mean(p[np.abs(p) > 0.02] ** 2)) + 1e-6) * 0.12
        raw, dst = f"{out}/raw.wav", f"{out}/L_{k}_{i}.wav"
        sf.write(raw, np.clip(p, -1, 1), sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", AF.format(sr=sr, tempo=float(os.environ.get("TEMPO", "1.06"))), "-ar", "44100", "-ac", "1", dst], check=True)
        q, s2 = sf.read(dst, dtype="float32")
        w, heard = words(l, q, s2)
        res[f"{k}_{i}"] = dict(text=l, who="kid", seed=sd, dur=round(len(q) / s2, 3), words=w)
        print("   ", k, i, sd, round(len(q) / s2, 2), heard)
for k in res:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/L_{k}.wav", "-b:a", "192k", f"{out}/L_{k}.mp3"], check=True)
json.dump(res, open(f"{out}/lines.json", "w"), indent=1)
print("speech", round(sum(v["dur"] for v in res.values()), 2))
