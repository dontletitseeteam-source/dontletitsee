"""Word times for every finished line (whisper, aligned to the script; evenly spread when it hears something else). Usage: python3 vo_words.py <lines_dir> <audio_dir>"""
import difflib, json, os, subprocess, sys
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel
from vo_pick_norm import toks
src, dst = sys.argv[1].rstrip("/") + "/", sys.argv[2].rstrip("/") + "/"
os.makedirs(dst, exist_ok=True)
W = WhisperModel("base.en", device="cpu", compute_type="int8")
R = json.load(open(src + "lines.json"))
R["D1"]["text"], R["D2"]["text"], R["D3"]["text"], R["D4"]["text"] = "Bro. Forty-one has legs.", "Do not flip the camera.", "You said you don't own a tree.", "Forty-two has a hat."
for k, v in R.items():
    a, sr = sf.read(src + f"L_{k}.wav", dtype="float32")
    b = np.interp(np.arange(0, len(a) + sr * 0.4, sr / 16000), np.arange(len(a)), a, right=0).astype(np.float32)
    ww = [(w.start, w.end, w.word.strip()) for s in W.transcribe(b, word_timestamps=True, language="en", beam_size=5)[0] for w in s.words]
    h = []
    for s, e, w in ww:
        t = toks(w)
        h += [(s + (e - s) * i / len(t), s + (e - s) * (i + 1) / len(t), x) for i, x in enumerate(t)]
    sw = v["text"].split()
    tk = [(x, i) for i, w in enumerate(sw) for x in toks(w)]
    tim = {}
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [x for *_, x in h], [x for x, _ in tk], autojunk=False).get_opcodes():
        if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
            for d in range(j2 - j1):
                i = tk[j1 + d][1]
                tim[i] = (min(tim.get(i, (9, 0))[0], h[i1 + d][0]), max(tim.get(i, (9, 0))[1], h[i1 + d][1]))
    L, n = v["dur"], len(sw)
    cl = np.cumsum([0] + [len(w) + 1 for w in sw]) / sum(len(w) + 1 for w in sw) * L
    words = []
    for i, w in enumerate(sw):
        s, e = tim.get(i, (cl[i], cl[i + 1]))
        s = max(s, words[-1][0] + 0.06 if words else 0.0)
        words.append([round(float(min(s, L - 0.05)), 3), round(float(min(max(e, s + 0.08), L)), 3), w])
    words[0][0] = min(words[0][0], 0.12)
    v["words"] = words
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src + f"L_{k}.wav", "-b:a", "192k", dst + f"L_{k}.mp3"], check=True)
    print(k, words)
json.dump(R, open(dst + "lines.json", "w"), indent=1)
