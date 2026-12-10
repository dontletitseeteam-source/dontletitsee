import math
import subprocess
import wave

import cairocffi as cairo
import numpy as np

W, H, FPS = 720, 1280, 30
SR = 44100


def new_ctx():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    return surf, cairo.Context(surf)


def to_bgr(surf):
    surf.flush()
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(H, surf.get_stride() // 4, 4)[:, :W, :3]
    return np.ascontiguousarray(a)


def text_outline(ctx, txt, cx, cy, size, fill=(1, 1, 1), stroke=(0, 0, 0), lw=None, weight=cairo.FONT_WEIGHT_BOLD,
                 family="Inter Display", alpha=1.0, scale=1.0, maxw=660):
    ctx.save()
    ctx.select_font_face(family, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    # wrap
    words, lines, cur = txt.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if ctx.text_extents(t)[4] > maxw and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = t
    lines.append(cur)
    lh = size * 1.12
    y0 = cy - lh * (len(lines) - 1) / 2
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    ctx.translate(-cx, -cy)
    for i, ln in enumerate(lines):
        ext = ctx.text_extents(ln)
        x = cx - ext[4] / 2 - ext[0]
        y = y0 + i * lh + size * 0.35
        ctx.move_to(x, y)
        ctx.text_path(ln)
        if stroke is not None:
            ctx.set_source_rgba(*stroke, alpha)
            ctx.set_line_width(lw if lw else size * 0.16)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.stroke_preserve()
        ctx.set_source_rgba(*fill, alpha)
        ctx.fill()
    ctx.restore()


class Video:
    def __init__(self, path):
        self.p = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
             "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", path],
            stdin=subprocess.PIPE)

    def add(self, frame):
        self.p.stdin.write(frame.tobytes())

    def close(self):
        self.p.stdin.close()
        self.p.wait()


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    pcm = (x * 32000).astype(np.int16)
    if pcm.ndim == 1:
        pcm = np.stack([pcm, pcm], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def bandpass(x, lo, hi):
    n = len(x)
    f = np.fft.rfft(x)
    fr = np.fft.rfftfreq(n, 1 / SR)
    m = ((fr >= lo) & (fr <= hi)).astype(float)
    return np.fft.irfft(f * m, n)


def mux(video, audio, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-i", audio, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", out], check=True)
