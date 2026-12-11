import json, sys
import soundfile as sf, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("base.en", device="cpu", compute_type="int8")
for path in sys.argv[1:]:
    if True:
        import subprocess
        a = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",path,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout, np.float32)
    segs, _ = m.transcribe(a, word_timestamps=True, language="en", beam_size=5)
    words = [(round(w.start,2), round(w.end,2), w.word.strip(), round(w.probability,2)) for s in segs for w in s.words]
    print(path, " ".join(w[2] for w in words))
    print("  low-prob:", [w for w in words if w[3] < 0.6])
    import os
    json.dump([[w[0], w[1], w[2]] for w in words], open(os.path.splitext(path)[0] + "_words.json", "w"))
