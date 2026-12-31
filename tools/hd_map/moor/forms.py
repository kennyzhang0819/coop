"""Large forms on open ground, four on a sheet of 2 x 2, each some 8 m: art3d/hd/moor/forms.webp and _n, as decals.py's.
python3.13 tools/hd_map/moor/forms.py. 0 a sunken lane, 1 a dry ditch with a bank, 2 ploughed long ago, 3 a ring somebody dug."""
import numpy as np
from scipy import ndimage as nd

import decals as D  # sets the size of a picture
import textures as T
from textures import col, mix, step

M = 1024
D.M = T.N = D.ground.N = M
T.METRES = D.ground.METRES = 8.0
yy, xx = np.mgrid[-1:1:M * 1j, -1:1:M * 1j]


def out(c, a, h, rough=0.88):
    gy, gx = np.gradient(nd.gaussian_filter(h, 2.0) * M / 8.0)
    l = np.sqrt(gx * gx + gy * gy + 1)
    c = np.broadcast_to(c, (M, M, 3)) * np.clip(1 + 0.55 * (gx * 0.75 + gy * 0.65) / l, 0.5, 1.5)[..., None]
    edge = step(1.0, 0.72, np.maximum(abs(xx), abs(yy)))
    return np.dstack([np.clip(c, 0, 1), np.clip(a * edge, 0, 1)]), np.dstack([-gx / l * 0.5 + 0.5, gy / l * 0.5 + 0.5, np.broadcast_to(rough, (M, M))])


def lane():
    t = T.Tile(31)
    w = 0.10 * np.sin(xx * 2.4) + (t.noise(1, 8, 1.4) - 0.5) * 0.10
    d = np.abs(yy - w)
    n, big = t.noise(8, 80), t.noise(2, 16)
    bed = step(0.36, 0.27, d + (n - 0.5) * 0.05)
    bank = np.exp(-((d - 0.42) / 0.085) ** 2)
    rut = sum(np.exp(-((yy - w - s * 0.13 + (big - 0.5) * 0.05) / 0.028) ** 2) for s in (-1, 1))
    h = bank * 0.22 - bed * 0.16 - rut * 0.07 + n * 0.02
    c = mix(mix(col("#51573a"), col("#737349"), n), mix(col("#4d4032"), col("#6b5942"), big), bed)
    c = mix(c, col("#2c2822"), step(0.5, 0.95, rut) * 0.7)
    return out(c, np.clip(bed * 0.92 + bank * 0.8, 0, 1), h)


def ditch():
    t = T.Tile(32)
    w = 0.16 * np.sin(xx * 1.9 + 1) + (t.noise(1, 9, 1.4) - 0.5) * 0.12
    d = yy - w
    n, big = t.noise(8, 80), t.noise(2, 14)
    cut = step(0.17, 0.05, np.abs(d) + (n - 0.5) * 0.04)
    bank = np.exp(-((d + 0.30) / 0.10) ** 2)
    h = bank * 0.30 - cut * 0.30 + n * 0.02
    c = mix(mix(col("#565a3c"), col("#7a764c"), n), mix(col("#2f2a22"), col("#4b4032"), big), cut)
    wet = step(0.75, 1.0, cut) * step(0.45, 0.6, big)
    return out(mix(c, col("#20272a"), wet), np.clip(cut + bank * 0.85, 0, 1), h, 0.88 - 0.7 * wet)


def furrows():
    t = T.Tile(33)
    n, big = t.noise(8, 90), t.noise(1, 10)
    k = (np.sin((yy + 0.05 * np.sin(xx * 2.2) + (big - 0.5) * 0.03) * 34) * 0.5 + 0.5) ** 1.3
    where = step(0.95, 0.70, np.abs(xx) + (big - 0.5) * 0.3) * step(0.90, 0.74, np.abs(yy) + (big - 0.5) * 0.25)
    c = mix(mix(col("#46392b"), col("#64523b"), n), mix(col("#5b5b3b"), col("#777248"), n), step(0.35, 0.9, k) * step(0.30, 0.55, big))
    return out(c, where * (0.55 + 0.35 * k), k * 0.13 + n * 0.02)


def ring():
    t = T.Tile(34)
    r = np.hypot(xx, yy) + (t.noise(1, 8, 1.4) - 0.5) * 0.08
    n, big = t.noise(8, 80), t.noise(2, 14)
    bank, cut = np.exp(-((r - 0.70) / 0.065) ** 2), np.exp(-((r - 0.54) / 0.055) ** 2)
    door = step(0.10, 0.22, np.abs(xx + 0.1) + (yy < 0) * 1.0)
    bank, cut = bank * door, cut * door
    c = mix(mix(col("#565a3c"), col("#7a764c"), n), mix(col("#352e25"), col("#54483a"), big), step(0.2, 0.7, cut))
    return out(c, np.clip(bank * 0.85 + cut * 0.9 + step(0.5, 0.3, r) * 0.18, 0, 1), bank * 0.30 - cut * 0.24 + n * 0.02)


if __name__ == "__main__":
    a, b = np.zeros((M * 2, M * 2, 4)), np.full((M * 2, M * 2, 4), 0.5)
    for i, f in enumerate((lane, ditch, furrows, ring)):
        c, n = f()
        q = np.s_[i // 2 * M:(i // 2 + 1) * M, i % 2 * M:(i % 2 + 1) * M]
        a[q], b[q][..., :3] = c, n
    b[..., 3] = 1
    T.put("forms", a, 88)
    T.put("forms_n", b, 85)
