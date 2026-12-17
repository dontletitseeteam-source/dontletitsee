"""In This Town #8 voices, 0 credits: Kokoro (local, Apache-2.0). Forty-two (Milo) = am_puck through the #7 Milo chain; robot = bm_lewis through the #7 small speaker.
No whisper this run (Hugging Face unreachable): every phrase is spoken on its own, so its start is exact; words inside a phrase are spread by syllables.
Usage: python3 vo8.py <kokoro_dir> <out_dir> [voice=am_puck] [speed=1.0]"""
import json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(sys.argv[1] + "/kokoro-v1.0.onnx", sys.argv[1] + "/voices-v1.0.bin")
out = sys.argv[2].rstrip("/"); os.makedirs(out, exist_ok=True)
MV = sys.argv[3] if len(sys.argv) > 3 else "am_puck"
SPD = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
AFM = "asetrate={sr}*1.03,aresample=44100,atempo=1.0,highpass=f=90,acompressor=threshold=-22dB:ratio=3.5:attack=4:release=80:makeup=2,highshelf=f=4500:g=3,alimiter=limit=0.9"
AFR = ("aresample=44100,highpass=f=260,lowpass=f=5200,acompressor=threshold=-22dB:ratio=4:attack=2:release=60:makeup=3,aecho=0.9:0.35:12:0.18,alimiter=limit=0.9")
L = json.load(open(os.path.join(HERE, "vo_lines.json")))


def syl(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    n = len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and not w.endswith("le") and len(w) > 3 else 0)
    return max(1, n)


PAUSE = {",": 0.13, ".": 0.24, "!": 0.22, "?": 0.24}


def phrases(text):
    """'Bro. You're a tree.' -> [('Bro.', 0.24), ("You're a tree.", 0)]"""
    ps = [p.strip() for p in re.findall(r"[^,.!?]+[,.!?]*", text) if p.strip()]
    return [(p, PAUSE.get(p[-1], 0.1) if i < len(ps) - 1 else 0.0) for i, p in enumerate(ps)]


res = {}
for key, (who, text) in L.items():
    voice, lang, af = (MV, "en-us", AFM) if who == "M" else ("bm_lewis", "en-gb", AFR)
    sr, chunks, words, t = 24000, [], [], 0.0
    for p, gap in phrases(text):
        a, sr = k.create(p, voice=voice, speed=SPD if who == "M" else 1.0, lang=lang)
        ix = np.nonzero(np.abs(a) > 0.01)[0]
        a = a[max(0, ix[0] - int(0.010 * sr)):ix[-1] + int(0.04 * sr)]
        ws = p.split()
        wts = np.array([syl(w) + 0.35 for w in ws], float)
        c = np.concatenate([[0], np.cumsum(wts)]) / wts.sum()
        d = len(a) / sr
        for j, w in enumerate(ws):
            words.append([t + d * c[j], t + d * c[j + 1], w])
        chunks += [a, np.zeros(int(gap * sr), np.float32)]
        t += d + int(gap * sr) / sr
    a = np.concatenate(chunks)
    if who == "M":
        a = a / (np.sqrt(np.mean(a[np.abs(a) > 0.02] ** 2)) + 1e-6) * 0.12
    sf.write(f"{out}/raw.wav", np.clip(a, -1, 1), sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{out}/raw.wav", "-af", af.format(sr=sr), "-ar", "44100", "-ac", "1", f"{out}/L_{key}.wav"], check=True)
    q, s2 = sf.read(f"{out}/L_{key}.wav", dtype="float32")
    sc = (len(q) / s2) / t  # the filter chain changes the tempo: scale the times with it
    w = [[round(float(x * sc), 3), round(float(y * sc), 3), z] for x, y, z in words]
    res[key] = dict(text=text, who=who, voice=voice, dur=round(len(q) / s2, 3), words=w)
    print(key, res[key]["dur"], " ".join(f"{z}@{x}" for x, y, z in w))
json.dump(res, open(f"{out}/lines.json", "w"), indent=1)
print("total speech", round(sum(v["dur"] for v in res.values()), 2))
