"""#19: every voice from Kokoro (local, Apache-2.0); Hugging Face was blocked this session (no Chatterbox, no whisper).
Word times: Kokoro is deterministic, so each word's end = the length of the line's prefix up to it, scaled to the full line.
python3 vo_kokoro.py <kokoro_dir> <out_dir>   -> L_<chunk>_<i>.wav/.mp3 + lines.json"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
HERE = os.path.dirname(os.path.abspath(__file__))
CH = json.load(open(os.path.join(HERE, "vo_lines.json")))
kd, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
K = Kokoro(kd + "/kokoro-v1.0.onnx", kd + "/voices-v1.0.bin")
VO = {"K": ("am_puck", 1.02, 1.13), "M": ("af_bella", 0.95, 1.0), "V": ("bm_fable", 0.80, 1.0)}   # voice, speed, pitch factor
AF = "asetrate=24000*{p},aresample=44100,atempo={t},highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=2,highshelf=f=4500:g=3,alimiter=limit=0.9"


def syn(text, v, sp):
    a, sr = K.create(text, voice=v, speed=sp, lang="en-us")
    ix = np.nonzero(np.abs(a) > 0.01)[0]
    return a[max(0, ix[0] - 240):ix[-1] + 600] if len(ix) else a


res = {}
for k, (who, lines) in CH.items():
    v, sp, p = VO[who]
    for i, l in enumerate(lines):
        a = syn(l, v, sp)
        sw = l.split()
        ends = [len(syn(" ".join(sw[:j + 1]), v, sp)) for j in range(len(sw) - 1)] + [len(a)]
        ends = np.minimum(np.array(ends, float) * len(a) / ends[-1], len(a)) / 24000
        L = len(a) / 24000
        a = a / (np.sqrt(np.mean(a[np.abs(a) > 0.02] ** 2)) + 1e-6) * 0.12
        sf.write(out + "/raw.wav", np.clip(a, -1, 1), 24000)
        dst = f"{out}/L_{k}_{i}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + "/raw.wav", "-af", AF.format(p=p, t=round(1 / p, 4)), "-ar", "44100", "-ac", "1", dst], check=True)
        q, _ = sf.read(dst, dtype="float32")
        s = L / (len(q) / 44100)  # time scale after pitch/tempo (~1)
        st = [0.0] + list(ends[:-1])
        w = [[round(max(0.0, st[j] / s - 0.02), 3), round(ends[j] / s, 3), sw[j]] for j in range(len(sw))]
        res[f"{k}_{i}"] = dict(text=l, who=v, dur=round(len(q) / 44100, 3), words=w)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dst, "-b:a", "192k", f"{out}/L_{k}_{i}.mp3"], check=True)
        print(k, i, v, round(len(q) / 44100, 2), [x[0] for x in w])
json.dump(res, open(f"{out}/lines.json", "w"), indent=1)
print("speech", round(sum(v["dur"] for v in res.values()), 2))
