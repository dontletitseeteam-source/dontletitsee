"""Local (0 credits) voice for In This Town #5, version 2 (~42 s story). Lines are made one by one so the gaps are exact.
Usage: python3 gen_vo.py kokoro <kokoro_dir> <out_dir> [voice]      |      /root/cbx/bin/python gen_vo.py chatterbox - <out_dir> [exag] [cfg]
Then: python3 whisper_words.py <out_dir>/segA.wav <out_dir>/segB.wav"""
import subprocess, sys
import numpy as np
import soundfile as sf

ENGINE, KD, OUT = sys.argv[1:4]
SEGS = {
    "A": [("In this town, if a snowman asks for half, you give it half.", 0.35),
          ("I won five hundred bucks with mine.", 0.12), ("Biggest snowman on the street.", 0.35),
          ("It wanted two fifty.", 0.35), ("I said no.", 0.22), ("It's snow.", 0.55),
          ("First night, every snowman on my street turned around.", 0.25), ("Facing my house.", 0.50),
          ("Second night, they were in my yard.", 0.55),
          ("Third night, something tall stood at my window.", 0.40), ("Breathing.", 0.0)],
    "B": [("So I paid.", 0.22), ("Two hundred fifty bucks, on the porch.", 0.18), ("Plus a tip.", 0.55),
          ("By morning, the yard was empty.", 0.30), ("The money was still there.", 0.35),
          ("The front door was open.", 0.35), ("And there was snow on the stairs.", 0.60),
          ("It never wanted the money.", 0.40), ("It wanted half the bed.", 0.80),
          ("Anyway... I sleep on the left now.", 0.45), ("It snores.", 0.0)],
}
if ENGINE == "kokoro":
    from kokoro_onnx import Kokoro
    k = Kokoro(KD + "/kokoro-v1.0.onnx", KD + "/voices-v1.0.bin")
    voice = sys.argv[4] if len(sys.argv) > 4 else "am_michael"
    say = lambda t: k.create(t, voice=voice, speed=1.0, lang="en-us")
else:
    import torch
    from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_pretrained(device="cpu")
    ex = float(sys.argv[4]) if len(sys.argv) > 4 else 0.35
    cfg = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
    torch.manual_seed(int(sys.argv[6]) if len(sys.argv) > 6 else 7)
    say = lambda t: (m.generate(t, exaggeration=ex, cfg_weight=cfg, temperature=0.7).squeeze(0).numpy(), m.sr)
TEMPO = {"kokoro": "asetrate={sr}*1.06,aresample=44100,atempo=1.12", "chatterbox": "asetrate={sr}*1.03,aresample=44100,atempo=1.12"}[ENGINE]
for name, lines in SEGS.items():
    parts = []
    for i, (text, gap) in enumerate(lines):
        a, sr = say(text)
        a = np.asarray(a, np.float32)
        a = a / (np.abs(a).max() + 1e-6) * 0.8
        idx = np.nonzero(np.abs(a) > 0.012)[0]
        a = a[max(0, idx[0] - int(0.01 * sr)):idx[-1] + int(0.05 * sr)]
        print(name, i, round(len(a) / sr, 2), text, flush=True)
        parts += [a, np.zeros(int(gap * sr), np.float32)]
    sf.write(f"{OUT}/seg{name}_raw.wav", np.concatenate(parts), sr)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/seg{name}_raw.wav", "-af", TEMPO.format(sr=sr), "-ar", "44100", "-ac", "1",
                    f"{OUT}/seg{name}.wav"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}/seg{name}.wav", "-b:a", "128k", f"{OUT}/seg{name}.mp3"], check=True)
