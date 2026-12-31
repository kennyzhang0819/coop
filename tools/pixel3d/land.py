#!/usr/bin/env python3
"""Ground and rock of the pixel look, few tones a material: python3 tools/pixel3d/land.py  (seconds; needs numpy and Pillow)
Writes art3d/pixel3d/<map>.webp, six squares of 128 texels below each other: low, high, patch, pad, rock, wall.
Alpha is how high a texel lies: where two materials meet the higher one wins."""
import os, zlib
import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "art3d", "pixel3d")
N = 128


def ramp(s):
    return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in s.split()], float)


def noise(rng, k):
    """Smooth noise that repeats after N, about k waves to a side."""
    g = rng.random((k, k))
    t = np.arange(N) * k / N
    i = t.astype(int)
    f = t - i
    f = f * f * (3 - 2 * f)
    a = g[i][:, i] * (1 - f) + g[i][:, (i + 1) % k] * f
    b = g[(i + 1) % k][:, i] * (1 - f) + g[(i + 1) % k][:, (i + 1) % k] * f
    return a * (1 - f[:, None]) + b * f[:, None]


def even(a):
    """Ranks from 0 to 1, so that a share of the texels is the share asked for."""
    return np.argsort(np.argsort(a.ravel())).reshape(a.shape) / a.size


def cells(rng, many, squash=1.0):
    """Tiles of nearest points: which one, how far from the border to the next, offset from its middle."""
    p = rng.random((many, 2)) * N
    y, x = np.mgrid[0:N, 0:N]
    dx = (x[..., None] - p[:, 0] + N / 2) % N - N / 2
    dy = ((y[..., None] - p[:, 1] + N / 2) % N - N / 2) * squash
    d = np.hypot(dx, dy)
    o = np.argsort(d, -1)
    a, b = o[..., 0], o[..., 1]
    da, db = np.take_along_axis(d, o[..., :1], -1)[..., 0], np.take_along_axis(d, o[..., 1:2], -1)[..., 0]
    return a, db - da, np.take_along_axis(dx, o[..., :1], -1)[..., 0], np.take_along_axis(dy, o[..., :1], -1)[..., 0], da


class Tile:
    def __init__(self, rng, colours, base=1.6, soft=0.9):
        self.rng, self.c = rng, ramp(colours)
        broad = even(noise(rng, 5) + 0.6 * noise(rng, 11) + 0.3 * noise(rng, 26))
        self.t = base + (broad - 0.5) * 2 * soft
        self.h = broad * 0.4

    def grain(self, share, by):
        r = self.rng.random((N, N))
        self.t += np.where(r < share, -by, 0) + np.where(r > 1 - share, by, 0)
        return self

    def stones(self, many, small, big, tone=0.0, colours=None):
        y, x = np.mgrid[0:N, 0:N]
        for _ in range(many):
            cx, cy, r = *self.rng.random(2) * N, self.rng.uniform(small, big)
            dx = ((x - cx + N / 2) % N - N / 2) / r
            dy = ((y - cy + N / 2) % N - N / 2) / (r * 0.75)
            a = self.rng.uniform(0, 3)
            d = np.maximum(np.abs(dx * np.cos(a) + dy * np.sin(a)), np.hypot(dx, dy) * 0.93)
            on = d < 1
            self.t = np.where(on, 2.6 + tone + (-dx - dy) * 0.95, self.t)
            under = (np.roll(on, 1, 0) | np.roll(on, (1, 1), (0, 1))) & ~on
            self.t = np.where(under, 0.0, self.t)
            self.h = np.where(on, 0.75, self.h)
        return self

    def blades(self, many, tall=4, by=1.4):
        for _ in range(many):
            x, y = self.rng.integers(0, N, 2)
            for k in range(3):
                bx, l = x + k * 2 - 2, tall - abs(k - 1) - self.rng.integers(0, 2)
                for j in range(max(l, 1)):
                    lean = (k - 1) * (j > 1)
                    self.t[(y - j) % N, (bx + lean) % N] = 2.0 + by * j / tall + self.rng.random() * 0.4
                    self.h[(y - j) % N, (bx + lean) % N] = 0.8
                self.t[(y + 1) % N, bx % N] = 0.7
        return self

    def cracks(self, many, width=0.9, to=0.0):
        a, edge, *_ = cells(self.rng, many)
        wob = noise(self.rng, 16) * 2.2
        on = (edge < width + wob * 0.4) & (noise(self.rng, 6) > 0.42)
        self.t = np.where(on, to, np.where(np.roll(on, 1, 0) & ~on, self.t + 0.7, self.t))
        self.h = np.where(on, 0.1, self.h)
        return self

    def done(self):
        i = np.clip(np.floor(self.t), 0, len(self.c) - 1).astype(int)
        return np.dstack([self.c[i], np.clip(self.h, 0, 1) * 255]).astype(np.uint8)


def slabs(rng, colours, size, wear):
    t = Tile(rng, colours, 2.4, 0.5).grain(0.05, 0.8)
    y, x = np.mgrid[0:N, 0:N]
    row = y // size
    gx = (x + (row % 2) * size // 2)
    luck = rng.random((64, 64))[row, (gx // size) % (N // size)]
    t.t += (luck - 0.5) * 1.3
    fx, fy = gx % size, y % size
    t.t = np.where((fx == 1) | (fy == 1), t.t + 0.9, t.t)
    t.t = np.where((fx == size - 1) | (fy == size - 1), t.t - 0.8, t.t)
    t.t = np.where((fx == 0) | (fy == 0), 0.2, t.t)
    t.h[:] = 0.55 + luck * 0.35
    t.cracks(20, 0.5, 0.6 if wear else 1.4)
    t.h = 0.5 + luck * 0.4
    return t.done()


def columns(rng, colours):
    c = ramp(colours)
    t = np.zeros((N, N))
    x = 0
    widths = []
    while x < N:
        w = int(rng.integers(7, 15))
        w = N - x if N - x - w < 6 else w
        widths.append((x, w))
        x += w
    for x, w in widths:
        tone = rng.uniform(-0.5, 0.5)
        fx = np.arange(w) / (w - 1)
        prof = np.where(fx < 0.3, 3.5, np.where(fx < 0.68, 2.5, 1.5)) + tone
        t[:, x:x + w] = prof
        t[:, x + w - 1] = 0
        y = int(rng.integers(0, 20))
        while y < N:
            t[y, x:x + w - 1] = 0.3
            t[(y + 1) % N, x:x + w - 1] += 1.1
            t[(y - 1) % N, x + w // 2:x + w - 1] -= 0.7
            y += int(rng.integers(14, 34))
    t += (noise(rng, 24) - 0.5) * 1.3
    return np.dstack([c[np.clip(t, 0, len(c) - 1).astype(int)], np.full((N, N), 255)]).astype(np.uint8)


def boulders(rng, colours):
    c = ramp(colours)
    a, edge, dx, dy, d = cells(rng, 40, 1.35)
    r = d + edge / 2 + 1
    tone = rng.uniform(-0.4, 0.4, 40)[a]
    t = 2.6 + tone + (-dx * 0.6 - dy * 1.1) / r * 1.9 + (noise(rng, 26) - 0.5) * 1.5
    t = np.where(edge < 1.9, 0, np.where(edge < 3.2, np.minimum(t, 1.4), t))
    return np.dstack([c[np.clip(t, 0, len(c) - 1).astype(int)], np.full((N, N), 255)]).astype(np.uint8)


def beds(rng, colours):
    c = ramp(colours)
    t = np.zeros((N, N))
    wob = (noise(rng, 7) - 0.5) * 7 + (noise(rng, 20) - 0.5) * 3
    y0 = 0
    at = (np.arange(N)[:, None] + wob) % N
    while y0 < N:
        h = int(rng.integers(6, 17))
        h = N - y0 if N - y0 - h < 6 else h
        on = (at >= y0) & (at < y0 + h)
        f = (at - y0) / h
        t = np.where(on, 2.4 + rng.uniform(-0.7, 0.9) + np.where(f < 0.24, 1.2, np.where(f > 0.72, -1.1, 0)), t)
        t = np.where(on & (at > y0 + h - 1.2), 0, t)
        for _ in range(int(rng.integers(2, 6))):
            x = int(rng.integers(0, N))
            col = on & (np.abs((np.arange(N)[None, :] - x + wob * 0.6 + N / 2) % N - N / 2) < 0.8)
            t = np.where(col, 0.4, np.where(np.roll(col, 1, 1) & on, t + 0.6, t))
        y0 += h
    t += (noise(rng, 26) - 0.5) * 1.1
    return np.dstack([c[np.clip(t, 0, len(c) - 1).astype(int)], np.full((N, N), 255)]).astype(np.uint8)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name in ("trains", "nights", "bell"):
        rng = np.random.default_rng(zlib.crc32(name.encode()))
        if name == "trains":  # rust earth, basalt, freight yards
            sheet = [Tile(rng, "2c1c22 4a2d2a 63402f 7b5238 976a48", 1.9, 0.45).grain(0.05, 0.9).stones(26, 1.6, 3.2, 0.2).done(),
                Tile(rng, "2f2832 4d434b 6b5e64 877779 a99891", 1.9, 0.5).grain(0.05, 0.9).cracks(30).stones(16, 1.5, 3).done(),
                Tile(rng, "231c24 362d35 493e45 5d5056 776668").grain(0.12, 0.9).stones(70, 1.1, 2.4, 0.2).done(),
                slabs(rng, "221f2a 3d3b48 545361 6d6c78 8d8b92", 16, True),
                Tile(rng, "1e1a26 332e3e 484355 5f596c 827b8a", 2.4, 0.8).cracks(22, 1.1).grain(0.03, 0.8).done(),
                columns(rng, "15121d 262233 3b364b 554f66 756e84 9c94a3")]
        elif name == "nights":  # wet meadow, stone, moor
            sheet = [Tile(rng, "12262a 1c3a34 2a503c 3d6a44 5c8a50", 1.9, 0.5).grain(0.03, 0.8).blades(120).done(),
                Tile(rng, "1a2c30 2a453f 41634c 5d825a 84a56b", 2.0, 0.5).grain(0.03, 0.8).blades(80).stones(12, 1.4, 2.6).done(),
                Tile(rng, "1f2226 30343a 444a4c 5a605c 787c70").grain(0.08, 0.9).stones(44, 1.3, 2.9, 0.2).done(),
                slabs(rng, "18222c 2e3d49 445663 5e727c 869898", 16, True),
                Tile(rng, "12222a 1d3839 2b4f47 3f6a55 648a68", 2.0, 0.9).grain(0.03, 0.8).blades(60).cracks(14, 0.8).done(),
                boulders(rng, "0d161f 192a35 2b414c 446068 658386 94aca4")]
        else:  # red desert, beds of sandstone
            sheet = [Tile(rng, "4a2424 74402f 95583c b1744c cf9c68", 2.4, 0.45).grain(0.04, 0.8).stones(18, 1.2, 2.4, 0.4).done(),
                Tile(rng, "50282a 824634 a7653f c78a53 e2b578", 2.5, 0.5).grain(0.03, 0.8).cracks(26).done(),
                Tile(rng, "3c1c22 652f2a 834533 a0603f bd8452", 1.9, 0.9).grain(0.08, 0.9).cracks(44, 1.0).stones(20, 1.2, 2.4).done(),
                slabs(rng, "3e2530 6d4840 92684f b48a64 d5b286", 16, True),
                Tile(rng, "3b1a20 662c28 8b4432 ad6340 d08d58", 2.4, 0.8).cracks(20, 1.1).grain(0.03, 0.8).done(),
                beds(rng, "2a1119 4c1f22 74332a 9b4f36 c07549 e3a56c")]
        Image.fromarray(np.concatenate(sheet)).save(f"{OUT}/{name}.webp", lossless=True, exact=True)
        print(name)


if __name__ == "__main__":
    main()
