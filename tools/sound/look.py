"""A sheet of spectra: time to the right, 40 Hz to 12 kHz upward, bright is loud; the white line is how loud it is."""
import os, wave
import numpy as np
from PIL import Image, ImageDraw

W, H, COLS = 300, 130, 6


def read(path):
    with wave.open(path) as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768, w.getframerate()


def one(x, rate, wide=W, high=H, seconds=None):
    n = 2048
    x = np.concatenate([np.zeros(n // 2), x, np.zeros(n)])
    at = np.linspace(0, len(x) - n - 1, wide).astype(int)
    sp = np.abs(np.fft.rfft(np.stack([x[i:i + n] * np.hanning(n) for i in at]), axis=1))
    f = np.geomspace(40, 12000, high)
    i = np.clip((f / rate * n).astype(int), 1, sp.shape[1] - 1)
    db = np.clip((20 * np.log10(sp[:, i] + 1e-6) + 20) / 65, 0, 1).T[::-1]
    im = np.stack([np.clip(db * 2.2, 0, 1), np.clip(db * 2 - 0.5, 0, 1), np.clip(0.25 + db * 0.6 - np.clip(db * 2 - 1, 0, 1) * 0.5, 0, 1) * (db > 0.02)], -1)
    pic = Image.fromarray((im * 255).astype(np.uint8))
    d = ImageDraw.Draw(pic)
    level = [20 * np.log10(np.sqrt(np.mean(x[j:j + n // 2] ** 2)) + 1e-6) for j in at]
    d.line([(k, high - 1 - np.clip((v + 55) / 55, 0, 1) * (high - 2)) for k, v in enumerate(level)], fill=(255, 255, 255))
    for hz in (100, 1000, 5000):
        y = high - 1 - int(np.searchsorted(f, hz))
        d.line([(0, y), (5, y)], fill=(120, 255, 120))
    return pic


def sheet(folder, names, out):
    os.makedirs(out, exist_ok=True)
    for page in range(0, len(names), COLS * 7):
        some = names[page:page + COLS * 7]
        im = Image.new("RGB", (COLS * (W + 6), -(-len(some) // COLS) * (H + 20)), (30, 30, 30))
        d = ImageDraw.Draw(im)
        for k, n in enumerate(some):
            x, rate = read(os.path.join(folder, n + ".wav"))
            at = (k % COLS * (W + 6), k // COLS * (H + 20))
            im.paste(one(x, rate), (at[0], at[1] + 14))
            d.text((at[0] + 2, at[1] + 1), "%s  %.2f s" % (n, len(x) / rate), fill=(255, 255, 255))
        im.save(os.path.join(out, "sounds_%d.png" % (page // (COLS * 7))))
