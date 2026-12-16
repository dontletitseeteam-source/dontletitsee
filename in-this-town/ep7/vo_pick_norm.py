"""whisper spelling -> script spelling"""
N = {"38": "thirty-eight", "39": "thirty-nine", "40": "forty", "41": "forty one", "42": "forty-two", "1": "one"}


def toks(s):
    o = []
    for w in s.lower().replace("...", " ").split():
        w = w.strip(".,?!'\"-…")
        o += N.get(w, w).replace("-", " ").split()
    return [w for w in o if w]
