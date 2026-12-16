"""Check every take with whisper, keep the best per chunk, cut it into lines, speed it up a little. Writes <out>/L_<chunk>_<i>.wav (44.1 kHz) + lines.json with word times.
Usage: python3 vo_pick.py <takes_dir> <out_dir> [force: C3=12,C5=11]"""
import difflib, glob, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
CH = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "vo_lines.json")))
src, out = sys.argv[1:3]
force = dict(x.split("=") for x in sys.argv[3].split(",")) if len(sys.argv) > 3 else {}
W = WhisperModel("small.en", device="cpu", compute_type="int8")
N = {"38": "thirty-eight", "39": "thirty-nine", "40": "forty", "41": "forty one", "42": "forty-two", "1": "one"}
AF = "asetrate={sr}*1.03,aresample=44100,atempo={tempo},highpass=f=90,acompressor=threshold=-22dB:ratio=3.5:attack=4:release=80:makeup=2,highshelf=f=4500:g=3,alimiter=limit=0.9"


def toks(s):
    o = []
    for w in s.lower().replace("...", " ").split():
        w = w.strip(".,?!'\"-…")
        o += N.get(w, w).replace("-", " ").split()
    return [w for w in o if w]


def hear(a, sr):
    b = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a).astype(np.float32)
    s, _ = W.transcribe(b, word_timestamps=True, language="en", beam_size=5)
    return [(w.start, w.end, w.word.strip(), w.probability) for q in s for w in q.words]


res = {}
for k, c in CH.items():
    text, best = " ".join(c["lines"]), None
    for f in sorted(glob.glob(f"{src}/{k}_*.wav")):
        a, sr = sf.read(f, dtype="float32")
        ww = hear(a, sr)
        r = difflib.SequenceMatcher(None, toks(text), toks(" ".join(w[2] for w in ww)), autojunk=False).ratio()
        p = float(np.mean([w[3] for w in ww])) if ww else 0
        sd = re.search(r"_(\d+)\.wav", f).group(1)
        score = r * 3 + p + (10 if force.get(k) == sd else 0)
        print(f"{k} {sd}: match {r:.2f} clear {p:.2f} {len(a)/sr:.2f}s | " + " ".join(w[2] for w in ww))
        if best is None or score > best[0]:
            best = (score, a, sr, ww, sd)
    _, a, sr, ww, sd = best
    env = np.convolve(np.abs(a), np.ones(int(0.02 * sr)) / int(0.02 * sr), "same")
    heard = []
    for w in ww:
        tk = toks(w[2])
        for i, x in enumerate(tk):
            d = (w[1] - w[0]) / len(tk)
            heard.append((w[0] + i * d, w[0] + (i + 1) * d, x))
    cuts, n = [0], 0
    for l in c["lines"][:-1]:
        n += len(toks(l))
        i = min(n, len(heard) - 1)
        lo, hi = int(max(0, heard[i - 1][1] - 0.15) * sr), int((heard[i][0] + 0.15) * sr)
        cuts.append(lo + int(np.argmin(env[lo:hi])) if hi > lo else lo)
    cuts.append(len(a))
    for i, (l, s, e) in enumerate(zip(c["lines"], cuts, cuts[1:])):
        p = a[s:e].copy()
        ix = np.nonzero(np.abs(p) > 0.015)[0]
        p = p[max(0, ix[0] - int(0.012 * sr)):min(len(p), ix[-1] + int(0.06 * sr))]
        p[:60] *= np.linspace(0, 1, 60)
        p[-400:] *= np.linspace(1, 0, 400)
        p = p / (np.sqrt(np.mean(p[np.abs(p) > 0.02] ** 2)) + 1e-6) * 0.12
        raw, dst = f"{out}/raw.wav", f"{out}/L_{k}_{i}.wav"
        sf.write(raw, np.clip(p, -1, 1), sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", AF.format(sr=sr, tempo=c.get("tempo", 1.08)), "-ar", "44100", "-ac", "1", dst], check=True)
        q, s2 = sf.read(dst, dtype="float32")
        res[f"{k}_{i}"] = dict(text=l, seed=sd, dur=round(len(q) / s2, 3))
for d in ("D1", "D2", "D3", "D4"):
    if os.path.exists(f"{src}/{d}.wav"):
        a, sr = sf.read(f"{src}/{d}.wav", dtype="float32")
        ix = np.nonzero(np.abs(a) > 0.01)[0]
        sf.write(f"{out}/raw.wav", a[max(0, ix[0] - 200):ix[-1] + 1500], sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/raw.wav", "-af", "aresample=44100,highpass=f=260,lowpass=f=5200,acompressor=threshold=-22dB:ratio=4:attack=2:release=60:makeup=3,"
                        "aecho=0.9:0.35:12:0.18,alimiter=limit=0.9", "-ar", "44100", "-ac", "1", f"{out}/L_{d}.wav"], check=True)
        q, s2 = sf.read(f"{out}/L_{d}.wav", dtype="float32")
        print(d, round(len(q) / s2, 2), " ".join(w[2] for w in hear(q, s2)))
        res[d] = dict(text="", dur=round(len(q) / s2, 3))
json.dump(res, open(f"{out}/lines.json", "w"), indent=1)
print({k: v["dur"] for k, v in res.items()})
