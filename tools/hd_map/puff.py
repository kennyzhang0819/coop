"""Four soft puffs on a sheet, for the breath of oil wells: art3d/hd/puff.webp. python3.13 tools/hd_map/puff.py"""
import os

import numpy as np
from PIL import Image
from scipy import ndimage as nd

M = 512
y, x = (np.mgrid[0:M, 0:M] + 0.5) / M * 2 - 1
rad = np.hypot(x, y)
rng = np.random.default_rng(5)


def step(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(lo, hi=90, slope=1.0):
    f = np.fft.fftfreq(M) * M
    k = np.hypot(*np.meshgrid(f, f))
    k[0, 0] = 1
    n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((M, M))) * np.where((k >= lo) & (k <= hi), k ** -(slope + 1), 0)).real
    return np.clip(0.5 + n / n.std() * 0.2, 0, 1)


if __name__ == "__main__":
    p = np.zeros((512, 512, 4))
    for i in range(4):
        m = noise(2, 60, 1.3)
        s = np.clip(step(1.0, 0.1, rad + (noise(2, 24) - 0.5) * 0.7) * (0.35 + 0.9 * m) * step(1.0, 0.8, rad), 0, 1)
        lit = np.clip(0.6 - 6 * np.gradient(nd.gaussian_filter(s, 6))[0] * 6, 0.2, 1)
        p[i // 2 * 256:(i // 2 + 1) * 256, i % 2 * 256:(i % 2 + 1) * 256] = np.dstack([lit, lit, lit, s]).reshape(256, 2, 256, 2, 4).mean((1, 3))
    to = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "art3d", "hd", "puff.webp")
    Image.fromarray((np.clip(p, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(to, quality=88, method=4, exact=True)
