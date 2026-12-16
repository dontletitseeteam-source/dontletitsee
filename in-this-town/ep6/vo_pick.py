"""Check every voice take with whisper (words right? clear?), keep the best per chunk, set the pauses, write segA/segB.wav + mp3.
Usage: python3 vo_pick.py <takes_dir> <out_dir> [force: A3=12,B5=11]"""
import difflib, glob, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
HERE = os.path.dirname(os.path.abspath(__file__))
CH = json.load(open(os.path.join(HERE, "vo_lines.json")))
src, out = sys.argv[1:3]
force = dict(x.split("=") for x in sys.argv[3].split(",")) if len(sys.argv) > 3 else {}
W = WhisperModel("small.en", device="cpu", compute_type="int8")
N = {"3": "three", "3am": "three a.m", "am": "a.m", "500": "five hundred", "$500": "five hundred bucks", "250": "two fifty", "$250": "two hundred fifty bucks", "2.50": "two fifty"}


def toks(s):
    o = []
    for w in s.lower().replace("...", " ").split():
        w = w.strip(".,?!'\"-…")
        o += N.get(w, w).split()
    return [w for w in o if w]


def hear(a, sr):
    b = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a).astype(np.float32)
    s, _ = W.transcribe(b, word_timestamps=True, language="en", beam_size=5)
    return [(w.start, w.end, w.word.strip(), w.probability) for q in s for w in q.words]


segs = {"A": [], "B": []}
for k, c in CH.items():
    text = " ".join(l for l, _ in c["lines"])
    best = None
    for f in sorted(glob.glob(f"{src}/{k}_*.wav")):
        a, sr = sf.read(f, dtype="float32")
        ww = hear(a, sr)
        r = difflib.SequenceMatcher(None, toks(text), toks(" ".join(w[2] for w in ww)), autojunk=False).ratio()
        p = float(np.mean([w[3] for w in ww])) if ww else 0
        sd = re.search(r"_(\d+)\.wav", f).group(1)
        score = r * 3 + p + (10 if force.get(k) == sd else 0)
        print(f"{k} seed {sd}: match {r:.2f} clear {p:.2f} {len(a)/sr:.2f}s | " + " ".join(w[2] for w in ww))
        if best is None or score > best[0]:
            best = (score, a, sr, ww, sd)
    _, a, sr, ww, sd = best
    print("  ->", k, sd)
    env = np.convolve(np.abs(a), np.ones(int(0.02 * sr)) / int(0.02 * sr), "same")
    cuts, n = [0], 0  # cut between the lines at the quietest spot near the sentence end
    heard = []
    for w in ww:
        heard += [(w[0], w[1], x) for x in toks(w[2])]
    for l, _ in c["lines"][:-1]:
        n += len(toks(l))
        i = min(n, len(heard) - 1)
        lo, hi = int(max(0, heard[i - 1][1] - 0.12) * sr), int((heard[i][0] + 0.12) * sr)
        cuts.append(lo + int(np.argmin(env[lo:hi])))
    cuts.append(len(a))
    for (l, gap), s, e in zip(c["lines"], cuts, cuts[1:]):
        p = a[s:e].copy()
        ix = np.nonzero(np.abs(p) > 0.015)[0]
        p = p[max(0, ix[0] - int(0.012 * sr)):min(len(p), ix[-1] + int(0.06 * sr))]
        p[:60] *= np.linspace(0, 1, 60)
        p[-400:] *= np.linspace(1, 0, 400)
        p = p / (np.sqrt(np.mean(p[np.abs(p) > 0.02] ** 2)) + 1e-6) * 0.12  # even loudness from line to line
        segs[k[0]] += [p, np.zeros(int(gap * sr), np.float32)]
for s, parts in segs.items():
    x = np.concatenate(parts)
    sf.write(f"{out}/seg{s}_raw.wav", np.clip(x, -1, 1), sr)
    af = f"asetrate={sr}*1.04,aresample=44100,atempo=1.06,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,highshelf=f=4500:g=3,alimiter=limit=0.9"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/seg{s}_raw.wav", "-af", af, "-ar", "44100", "-ac", "1", f"{out}/seg{s}.wav"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/seg{s}.wav", "-b:a", "160k", f"{out}/seg{s}.mp3"], check=True)
    a2, sr2 = sf.read(f"{out}/seg{s}.wav", dtype="float32")
    ww = hear(a2, sr2)
    json.dump([[round(float(w[0]), 2), round(float(w[1]), 2), w[2]] for w in ww], open(f"{out}/seg{s}_words.json", "w"))
    print(s, round(len(a2) / sr2, 2), "s:", " ".join(w[2] for w in ww))
