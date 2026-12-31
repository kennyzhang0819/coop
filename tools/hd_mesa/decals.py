"""What lies on the mesa's ground, laid out as tools/hd_map/decals.py's sheet, in its colours: art3d/hd/mesa/decals.webp, and
field.webp, soft tiling clouds for haze. python3.13 tools/hd_mesa/decals.py"""
import os
import sys

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hd_map"))
import decals as D
import textures as T
from decals import M, ang, noise, out, rad, x, y
from textures import col, mix, step


def warm(f, dark="#4a3427", light="#8c6d54"):
    c, n = f()
    l = c[..., :3].mean(-1)
    lo, hi = np.percentile(l[c[..., 3] > 0.1], (3, 97))
    c[..., :3] = mix(col(dark), col(light), np.clip((l - lo) / (hi - lo + 1e-6), 0, 1))
    return c, n


def crack(k):
    c, n = D.crack(k)
    c[..., :3] = col("#46301f")
    return c, n


def ruts():  # two wheels went here
    a = np.zeros((M, M))
    for s in (-0.42, 0.42):
        a = np.maximum(a, step(0.10, 0.05, np.abs(x - s - 0.03 * np.sin(y * 5)) + (noise(6, 40) - 0.5) * 0.06))
    a *= step(1.0, 0.5, np.abs(y)) * step(0.25, 0.55, noise(3, 20))
    return out(col("#5a4030"), a * 0.6, -a * 3)


def tracks():  # a herd's feet
    a = np.zeros((M, M))
    r = np.random.default_rng(4)
    for i in range(34):
        cx, cy = r.normal() * 0.3, r.uniform(-0.9, 0.9)
        for s in (-1, 1):
            a = np.maximum(a, step(1.0, 0.75, np.hypot((x - cx - s * 0.018) / 0.016, (y - cy) / 0.034)))
    return out(col("#5a4030"), a * 0.6, -a * 3)


def mosaic(ring):
    """A sun of small stones, much of it gone."""
    a8 = (ang / 6.2832 * 16) % 1
    c = np.zeros((M, M, 3)) + col("#8d785f")
    if ring:
        c = np.where(((rad > 0.80) & (rad < 0.90))[..., None], np.where((a8 < 0.5)[..., None], col("#3f7478"), col("#b39a78")), c)
        c = np.where((np.abs(rad - 0.76) < 0.025)[..., None], col("#4d4540"), c)
        ray = np.abs(a8 - 0.5) * 2
        c = np.where(((rad > 0.34) & (rad < 0.72) & (ray < 1.15 * (0.74 - rad) / 0.4))[..., None], np.where((((ang / 6.2832 * 16).astype(int)) % 2 == 0)[..., None], col("#a87c44"), col("#7d4433")), c)
        c = np.where((rad < 0.30)[..., None], col("#a87c44"), c)
        c = np.where((np.abs(rad - 0.30) < 0.03)[..., None], col("#4d4540"), c)
        c = np.where((rad < 0.12)[..., None], col("#3f7f7e"), c)
        shape = step(0.95, 0.93, rad)
    else:
        u = (x * 4) % 1
        c = np.where((np.abs(y) > 0.30)[..., None], col("#4d4540"), np.where((np.abs(u - 0.5) * 2 < 1 - (y + 0.3) / 0.6)[..., None], col("#7d4433"), col("#b39a78")))
        shape = step(0.38, 0.36, np.abs(y)) * step(0.97, 0.95, np.abs(x))
    k = 46
    j = np.maximum(np.abs((x * k / 2 + noise(8, 30) * 0.5) % 1 - 0.5), np.abs((y * k / 2 + noise(8, 30) * 0.5) % 1 - 0.5))
    c = c * (0.86 + 0.28 * noise(40, 200, 0.2))[..., None] * (1 - 0.35 * step(0.36, 0.46, j))[..., None]
    left = step(0.40, 0.50, noise(2, 26, 1.1))
    return out(c, shape * left * 0.88, shape * left * 1.5)


ALL = [lambda: crack(3), lambda: crack(5), lambda: D.stain("#4b3224", 0.5), lambda: D.stain("#6a3c2a", 0.5, 0.95),
       ruts, D.scorch, tracks, lambda: mosaic(True),
       lambda: D.sigil(), lambda: mosaic(False), lambda: D.dust("#a88460", 0.75), lambda: D.dust("#8e6a50", 0.6),
       lambda: warm(D.rubble), lambda: D.stain("#7d4433", 0.45), lambda: out(col("#1f1512"), step(1.0, 0.25, rad) * 0.6), lambda: crack(2)]
if __name__ == "__main__":
    T.target("mesa")
    a = np.zeros((2048, 2048, 4))
    b = np.full((2048, 2048, 4), 0.5)
    for i, f in enumerate(ALL):
        c, n = f()
        q = np.s_[i // 4 * M:(i // 4 + 1) * M, i % 4 * M:(i % 4 + 1) * M]
        a[q], b[q][..., :2] = c, n
    b[..., 3] = 1
    T.put("decals", a, 88)
    T.put("decals_n", b, 85)
    f = noise(1, 24, 1.1)
    T.put("field", np.dstack([f, f, f, f]), 85)
