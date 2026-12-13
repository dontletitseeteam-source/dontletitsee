"""Kokoro (local, 0 credits) voice for In This Town #5 + word timings.
Usage: python3 gen_vo.py <kokoro_dir> <out_dir> [voice]
Whisper models (Hugging Face) were blocked in the 12-14 session, so word timings come from the synthesis itself: each line is
made on its own (exact line start/end), words inside a line are spread by length (letters + 2) after the speed-up."""
import json, subprocess, sys
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

KD, OUT = sys.argv[1], sys.argv[2]
VOICE = sys.argv[3] if len(sys.argv) > 3 else "am_michael"
SPEED = 1.06 * 1.18  # asetrate 1.06 (pitch+tempo) then atempo 1.18: time shrinks by 1/(1.06*1.18)
SEGS = {
    "A": [("In this town, if a snowman asks for half,", 0.12), ("you give it half.", 0.5),
          ("I won five hundred bucks with mine.", 0.3), ("It wanted two fifty.", 0.4),
          ("I said no.", 0.15), ("It's snow.", 0.55),
          ("That night, every snowman on my street turned around.", 0.3), ("Facing my house.", 0.5),
          ("Then something tall stood at my window.", 0.45), ("Breathing.", 0.0)],
    "B": [("So I paid.", 0.2), ("Two fifty, on the porch.", 0.5), ("By morning, the yard was empty.", 0.3),
          ("The money was still there.", 0.45), ("It never wanted the money.", 0.35), ("It wanted half the bed.", 0.6),
          ("Anyway... I sleep on the left now.", 0.0)],
}
k = Kokoro(KD + "/kokoro-v1.0.onnx", KD + "/voices-v1.0.bin")
for name, lines in SEGS.items():
    parts, words, t = [], [], 0.0
    for text, gap in lines:
        a, sr = k.create(text, voice=VOICE, speed=1.0, lang="en-us")
        a = np.asarray(a, np.float32)
        idx = np.nonzero(np.abs(a) > 0.01)[0]
        a = a[max(0, idx[0] - 240):idx[-1] + 1200]
        dur = len(a) / sr
        ws = text.replace("...", "... ").split()
        wt = np.array([len(w.strip(".,?!")) + 2 for w in ws], float)
        edges = np.concatenate([[0], np.cumsum(wt)]) / wt.sum() * (dur - 0.06) + 0.02
        for i, w in enumerate(ws):
            words.append([round((t + edges[i]) / SPEED, 3), round((t + edges[i + 1]) / SPEED, 3), w])
        parts += [a, np.zeros(int(gap * sr), np.float32)]
        t += dur + gap
    raw = np.concatenate(parts)
    sf.write(f"{OUT}/seg{name}_raw.wav", raw, sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/seg{name}_raw.wav", "-af",
                    f"asetrate={sr}*1.06,aresample=44100,atempo=1.18", "-ar", "44100", "-ac", "1",
                    f"{OUT}/seg{name}.wav"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/seg{name}.wav", "-b:a", "128k", f"{OUT}/seg{name}.mp3"], check=True)
    json.dump(words, open(f"{OUT}/seg{name}_words.json", "w"))
    print(name, round(len(raw) / sr / SPEED, 2), "s", len(words), "words")
