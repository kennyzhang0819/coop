"""The eight tiles of textures.py once more in the smooth look, to go with the models of tools/models: few tones a surface,
broad shapes with one light edge, no grain. Writes art3d/hd/smooth/: python3.13 tools/hd_map/textures_smooth.py [name ...]"""
import sys

import numpy as np

import textures as T
from textures import METRES, N, Tile, blur, col, mix, step


def save(name, c, h, rough=0.88, line=0.5, round_=0.02):
    """Light and shade by the slope of `h`, a light line where it turns down, a soft dark at its foot."""
    h = blur(h, round_ * 0.5)
    k = N / METRES / 2
    gy, gx = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k, (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k
    l = np.sqrt(gx * gx + gy * gy + 1)
    nx, ny = -gx / l, -gy / l
    lip = np.clip((h - blur(h, round_ * 1.6)) / 0.012, 0, 1)
    foot = np.clip((blur(h, round_ * 3) - h) / 0.03, 0, 1)
    c = c * (1 + line * 0.55 * lip)[..., None]
    c = mix(c, c * col("#8f8fb0"), foot * 0.75)
    c = c * (1 + 0.16 * np.clip(-nx * 0.7 - ny * 0.7, -1, 1))[..., None]
    c = np.dstack([blur(c[..., i], 0.006) for i in range(3)])
    lo, hi = np.percentile(h, 0.5), np.percentile(h, 99.5)
    T.put(f"smooth/ground_{name}", np.dstack([c, np.clip((h - lo) / (hi - lo + 1e-9), 0, 1)]), 90)
    T.put(f"smooth/ground_{name}_n", np.dstack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, np.full((N, N), rough), np.clip(1 - foot * 0.5, 0, 1)]), 90)
    print("smooth", name, (c.mean((0, 1)) * 255).astype(int))


def tones(n, cuts, soft=0.02):
    """Steps of a soft field: 0 to len(cuts)."""
    return sum(step(q - soft, q + soft, n) for q in cuts)


def dirt():
    t = Tile(21)
    n = blur(t.noise(2, 7, 1.6), 0.05)
    k = tones(n, (0.42, 0.62), 0.06)
    s, tone = t.stones(26, 0.09, 0.20, squash=0.7, power=1.5)
    c = mix(mix(col("#5a4e49"), col("#64564f"), np.clip(k, 0, 1)), col("#6e6058"), np.clip(k - 1, 0, 1))
    c = np.where((s > 0)[..., None], mix(col("#746863"), col("#8d807a"), np.clip(tone, 0, 1)), c)
    save("dirt", c, k * 0.006 + s * 0.7)


def gravel():
    t = Tile(22)
    s, tone = t.stones(620, 0.12, 0.27, squash=0.55, power=1.3)
    c = mix(col("#665f66"), col("#8b8284"), np.round(np.clip(tone, 0, 1) * 3) / 3)
    c = np.where((s > 0.004)[..., None], c, col("#494147"))
    save("gravel", c, s, line=0.35)


def crust():
    t = Tile(23)
    i, e, _ = t.cells(25, 0.015, 0.45)
    k = t.r.random(25)[i]
    gap = step(0.0, 0.07, e - 0.02)
    c = mix(col("#736359"), col("#837164"), np.round(k * 2) / 2)
    save("crust", mix(col("#52464a"), c, gap), gap * 0.05, round_=0.035)


def ash():
    t = Tile(24)
    k = tones(blur(t.noise(2, 6, 1.6), 0.08), (0.45, 0.62), 0.04)
    save("ash", mix(col("#4a444d"), col("#655c62"), k / 2), k * 0.008)


def rock():  # cut faces, each of one tone
    t = Tile(25)
    n = 49
    i, e, q = t.cells(n, 0.0, 0.3)
    g = t.r.normal(size=(n, 2)) * 0.16
    h = (g[i] * q).sum(-1) + t.r.random(n)[i] * 0.10 + np.clip(e, 0, 0.05) * 1.0
    c = mix(col("#5d5864"), col("#7f7883"), np.round(t.r.random(n)[i] * 3) / 3)
    save("rock", c, h, round_=0.03, line=0.6)


def plates():
    t = Tile(26)
    s = METRES / 4
    u, v = (t.x * 4 % 1) * s, (t.y * 4 % 1) * s
    gx, gy = (t.x * 4).astype(int), (t.y * 4).astype(int)
    kind = np.array([[0, 1, 0, 2], [3, 0, 1, 0], [0, 2, 0, 3], [1, 0, 3, 0]])[gy, gx]
    luck = t.r.random((4, 4))[gy, gx]

    def box(m, soft=0.035):
        return np.clip((np.minimum(np.minimum(u, s - u), np.minimum(v, s - v)) - m) / soft, 0, 1)
    h = box(0.02) * 0.05
    r = np.abs(u - s / 2) + np.abs(v - s / 2)
    h += np.where(kind == 0, box(0.2) * 0.022, 0)
    h += np.where(kind == 1, np.clip((0.5 - r) / 0.035, 0, 1) * 0.03 - np.clip((0.3 - r) / 0.035, 0, 1) * 0.03, 0)
    bars = np.clip((0.06 - np.abs((u / 0.22) % 1 - 0.5) * 0.22) / 0.02, 0, 1)
    h += np.where(kind == 2, box(0.2) * (bars - 1) * 0.06, 0)
    h -= np.where(kind == 3, np.clip((0.03 - np.abs(v - s / 2)) / 0.02, 0, 1) * 0.04, 0)
    c = mix(col("#565b69"), col("#6d7481"), np.round(luck * 2) / 2)
    c = mix(c, col("#33343f"), np.where(kind == 2, box(0.2) * (1 - bars), 0) * 0.9)
    save("plates", c, h, 0.75, 0.6)


def stone():
    T.stone(smooth=save)


def scrap():  # a few offcuts, lying about
    t = Tile(28)
    h = np.zeros((N, N))
    c = np.ones((N, N, 3)) * col("#4d423f")
    for j in range(44):
        w, l, a = t.r.uniform(0.06, 0.11), t.r.uniform(0.2, 0.42), t.r.random() * 6.28
        cx, cy = t.r.integers(0, N, 2)
        px = int(l / METRES * N * 1.2) + 4
        yy, xx = np.mgrid[-px:px + 1, -px:px + 1] / N * METRES
        d = np.minimum(l - np.abs(xx * np.cos(a) + yy * np.sin(a)), w - np.abs(-xx * np.sin(a) + yy * np.cos(a)))
        q = np.ix_((np.arange(-px, px + 1) + cy) % N, (np.arange(-px, px + 1) + cx) % N)
        on = d > 0
        h[q] = np.where(on, h[q].max() * 0.4 + np.clip(d / 0.03, 0, 1) * 0.04, h[q])
        c[q] = np.where(on[..., None], col(["#7d5140", "#6d7481", "#8b6a4c"][j % 3]), c[q])
    save("scrap", c, h)


ALL = [dirt, gravel, crust, ash, rock, plates, stone, scrap]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
