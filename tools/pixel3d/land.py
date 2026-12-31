#!/usr/bin/env python3
"""Ground and rock of the pixel look, few tones a material: python3 tools/pixel3d/land.py  (seconds; needs numpy and Pillow)
Writes art3d/pixel3d/<map>.webp, eight squares of 128 texels below each other: low, high,
patch, pad, rock, wall, and what bridges are made of, their deck and their sides.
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


def panels(rng, colours, rows=(18, 30), rust=0.5):
    """Riveted plates in courses, with a girder now and then."""
    c = ramp(colours)
    t = np.full((N, N), 2.4)
    y = 0
    stain = noise(rng, 9) * 0.7 + noise(rng, 24) * 0.5
    while y < N:
        h = int(rng.integers(*rows))
        h = N - y if N - y - h < rows[0] else h
        x = int(rng.integers(0, 20))
        end = x + N
        while x < end:
            w = min(int(rng.integers(20, 44)), end - x)
            w = end - x if end - x - w < 12 else w
            xs = np.arange(x, x + w) % N
            t[y:y + h, xs] = 2.3 + rng.uniform(-0.6, 0.6)
            t[y, xs] += 1.2
            t[y:y + h, xs[0]] += 0.9
            t[y + h - 1, xs] = 0.2
            t[y:y + h, xs[-1]] = 0.2
            for ry in (y + 3, y + h - 4):
                for q in xs[3:-2:6]:
                    t[ry, q] += 1.3
                    t[ry + 1, q] -= 1.0
            x += w
        y += h
    t -= (stain > np.quantile(stain, 1 - rust * 0.5)) * 0.8
    drip = (noise(rng, 40).mean(0, keepdims=True) > 0.52) * (noise(rng, 5) > 0.5)  # what has run down
    t -= drip * 0.6
    return np.dstack([c[np.clip(t, 0, len(c) - 1).astype(int)], np.full((N, N), 255)]).astype(np.uint8)


def girders(colours, size=32):
    """The side of a steel bridge: crossed beams before the dark."""
    c = ramp(colours)
    y, x = np.mgrid[0:N, 0:N]
    fx, fy = x % size, y % size
    t = np.zeros((N, N))
    for d in (np.abs(fx - fy), np.abs(size - 1 - fx - fy)):
        t = np.where(d < 2.5, np.where(d < 1, 3.2, 2.2), t)
    t = np.where((fx < 4) | (fy < 5), 2.6, t)
    t = np.where((fx == 0) | (fy == 0), 3.6, t)
    t = np.where((fx == 3) | (fy == 4), 1.0, t)
    t = np.where((fy == 2) & (fx % 6 == 3), 4.0, t)
    return np.dstack([c[np.clip(t, 0, len(c) - 1).astype(int)], np.full((N, N), 255)]).astype(np.uint8)


def deck(rng, colours, wide=16, tall=32):
    """Tread plates."""
    t = Tile(rng, colours, 2.2, 0.35)
    y, x = np.mgrid[0:N, 0:N]
    t.t += ((x + y * 2) % 8 == 0) * 0.8 + ((x - y * 2) % 8 == 4) * 0.8
    luck = rng.random((16, 16))[y // tall, x // wide]
    t.t += (luck - 0.5) * 0.9
    t.t = np.where((x % wide == 0) | (y % tall == 0), 0.3, t.t)
    t.t = np.where((x % wide == 1) | (y % tall == 1), t.t + 0.7, t.t)
    t.h[:] = 0.9
    return t.done()


def drystone(rng, colours, courses=9):
    """Flat stones laid in courses, moss between them."""
    c = ramp(colours)
    t = np.zeros((N, N))
    ys = np.sort(rng.choice(np.arange(6, N - 5), courses * 2, replace=False))
    ys = [0] + [int(v) for i, v in enumerate(ys) if i == 0 or v - ys[i - 1] > 4] + [N]
    for a, b in zip(ys, ys[1:]):
        x = int(rng.integers(0, 16))
        end = x + N
        while x < end:
            w = min(int(rng.integers(8, 26)), end - x)
            w = end - x if end - x - w < 7 else w
            xs = np.arange(x, x + w)
            tone = rng.uniform(-0.7, 0.7)
            for i, q in enumerate(xs):
                for y in range(a, b):
                    fy, fx = (y - a) / max(1, b - a - 1), i / max(1, w - 1)
                    corner = min(i, w - 1 - i) + min(y - a, b - 1 - y) < 1
                    t[y, q % N] = 0 if corner or y == b - 1 or i == w - 1 else 2.7 + tone + (0.9 if fy < 0.25 else (-0.9 if fy > 0.72 else 0)) - fx * 0.5
            x += w
    t += (noise(rng, 26) - 0.5) * 1.2
    return np.dstack([c[np.clip(t, 0, len(c) - 1).astype(int)], np.full((N, N), 255)]).astype(np.uint8)


def strata(rng):
    """Beds of many colours, each worn in its own way."""
    a = beds(rng, "2a1119 4c1f22 74332a 9b4f36 c07549 e3a56c").astype(float)
    y = (np.arange(N)[:, None] + (noise(rng, 6) - 0.5) * 9) % N
    for lo, hi, tint in ((14, 30, (1.18, 1.16, 1.12)), (44, 52, (0.78, 0.72, 0.86)), (70, 92, (1.12, 0.92, 0.80)), (100, 110, (1.28, 1.25, 1.12))):
        a[..., :3] = np.where(((y > lo) & (y < hi))[..., None], a[..., :3] * tint, a[..., :3])
    return np.clip(a, 0, 255).astype(np.uint8)


def main():
    os.makedirs(OUT, exist_ok=True)
    for name in ("trains", "nights", "bell", "foundry", "moor", "mesa"):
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
        elif name == "foundry":  # oil and cinders, concrete, plates
            sheet = [Tile(rng, "1d1a24 2e2a33 423b42 57504f 736962", 2.1, 0.45).grain(0.05, 0.8).stones(22, 1.2, 2.4, 0.2).done(),
                Tile(rng, "2d2c36 484853 62626b 7c7b7f 9c9891", 2.3, 0.4).grain(0.03, 0.8).cracks(20).done(),
                Tile(rng, "1a161c 2f2325 4a3230 684536 8a6143", 1.9, 0.7).grain(0.12, 0.9).stones(50, 1.1, 2.2, 0.2).done(),
                slabs(rng, "23222c 42434e 5c5e69 777982 989a9c", 32, True),
                Tile(rng, "1c1a24 302d3a 454250 5e5a66 7e7a80", 2.2, 0.6).cracks(16, 1.0).stones(20, 1.4, 3).done(),
                panels(rng, "131218 26242e 3d3a45 57525c 776c6c a08d80"), deck(rng, "24242e 3e404c 575b68 747a86 9aa2aa"), girders("0c0b12 241c22 46302e 6e4638 9a6a48 c49a70")]
        elif name == "moor":  # peat and heather, pale grass, black water
            sheet = [Tile(rng, "141d26 1f3033 2f463e 45604a 688259", 2.1, 0.55).grain(0.03, 0.8).blades(110).done(),
                Tile(rng, "1d2b31 30463f 4a654c 6b875a 94a86e", 2.2, 0.5).grain(0.03, 0.8).blades(130, 5).stones(8, 1.4, 2.6).done(),
                Tile(rng, "1f1a2a 33283e 4a3a52 675069 8e6f86", 2.0, 0.7).grain(0.06, 0.8).blades(70, 3).done(),
                slabs(rng, "1a232c 32414b 4a5e66 667c80 8b9f9b", 16, True),
                Tile(rng, "141f27 233538 364e47 516b55 789070", 2.0, 0.7).blades(60).stones(18, 1.6, 3.4).done(),
                drystone(rng, "0b131b 1a2a32 2e4349 48615f 6d857a 9cb09c"), slabs(rng, "151d26 2d3b45 465962 62777b 879a97", 12, True), drystone(rng, "0a1118 17242d 2a3c44 42575a 63797a 8ea19c", 14)]
        elif name == "mesa":  # sand, pale stone, a dry river
            sheet = [Tile(rng, "5a2c26 844831 ab683f c98a53 e4b579", 2.4, 0.4).grain(0.04, 0.8).stones(14, 1.2, 2.2, 0.4).done(),
                Tile(rng, "6a3c30 96603f bd8655 d8aa73 f0d09c", 2.4, 0.45).grain(0.03, 0.8).cracks(18).done(),
                Tile(rng, "4c2424 743a2d 9a5639 bb784a d9a068", 2.2, 0.6).grain(0.07, 0.9).cracks(34, 0.9).stones(16, 1.2, 2.4).done(),
                slabs(rng, "4a2c30 7c5444 a47b58 c6a070 e4c795", 16, True),
                Tile(rng, "43202a 6e3430 95513b b97348 dca066", 2.4, 0.7).cracks(16, 1.0).stones(14, 1.5, 3).done(),
                strata(rng), slabs(rng, "4a2c30 74503f 9a7352 bd976a dcbd8c", 16, True), beds(rng, "2a1119 4c2524 743d2e 9b5b3c c08150 e3ad72")]
        else:  # red desert, beds of sandstone
            sheet = [Tile(rng, "4a2424 74402f 95583c b1744c cf9c68", 2.4, 0.45).grain(0.04, 0.8).stones(18, 1.2, 2.4, 0.4).done(),
                Tile(rng, "50282a 824634 a7653f c78a53 e2b578", 2.5, 0.5).grain(0.03, 0.8).cracks(26).done(),
                Tile(rng, "3c1c22 652f2a 834533 a0603f bd8452", 1.9, 0.9).grain(0.08, 0.9).cracks(44, 1.0).stones(20, 1.2, 2.4).done(),
                slabs(rng, "3e2530 6d4840 92684f b48a64 d5b286", 16, True),
                Tile(rng, "3b1a20 662c28 8b4432 ad6340 d08d58", 2.4, 0.8).cracks(20, 1.1).grain(0.03, 0.8).done(),
                beds(rng, "2a1119 4c1f22 74332a 9b4f36 c07549 e3a56c")]
        if len(sheet) == 6:  # bridges of the old maps are the land itself
            sheet += [sheet[3], sheet[5]]
        Image.fromarray(np.concatenate(sheet)).save(f"{OUT}/{name}.webp", lossless=True, exact=True)
        print(name)


if __name__ == "__main__":
    main()
