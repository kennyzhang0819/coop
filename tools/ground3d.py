#!/usr/bin/env python3
"""Writes the tiling textures of the 3D land, art3d/ground/<map>_<layer>.webp (colour, height in alpha) and .._n.webp
(normal): python3 tools/ground3d.py [map]. Layers: low, high, patch, pad, rock, wall."""
import math, os, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art3d", "ground")
N = 512
Y, X = np.mgrid[0:N, 0:N] / N


def norm(a, lo=1, hi=99):
    a0, a1 = np.percentile(a, [lo, hi])
    return ((a - a0) / (a1 - a0)).clip(0, 1)


def fbm(rng, scale, power=1.8, sx=1.0, sy=1.0):
    """Noise that tiles: random waves, the longest `scale` to a side."""
    fy, fx = np.meshgrid(np.fft.fftfreq(N) * N / sy, np.fft.rfftfreq(N) * N / sx, indexing="ij")
    f = np.hypot(fx, fy)
    amp = np.where(f < scale, 0, (np.maximum(f, 1) / scale) ** -power)
    return norm(np.fft.irfft2(amp * np.exp(2j * math.pi * rng.random(f.shape)), s=(N, N)))


def cells(rng, n, m=None, warp=0.0, box=False):
    """Nearest and second nearest of n x m jittered points, and whose cell it is. Tiles."""
    m = m or n
    px, py = X.copy(), Y.copy()
    if warp:
        px = px + (fbm(rng, 4) - 0.5) * warp
        py = py + (fbm(rng, 4) - 0.5) * warp
    jx, jy = rng.random((m, n)), rng.random((m, n))
    gx, gy = np.floor(px * n).astype(int), np.floor(py * m).astype(int)
    d1 = np.full((N, N), 9.0); d2 = d1.copy(); who = np.zeros((N, N), int)
    for oy in range(-2, 3):
        for ox in range(-2, 3):
            cx, cy = gx + ox, gy + oy
            i, j = cx % n, cy % m
            dx = cx + 0.5 + (jx[j, i] - 0.5) * 0.85 - px * n
            dy = cy + 0.5 + (jy[j, i] - 0.5) * 0.85 - py * m
            d = np.maximum(abs(dx), abs(dy)) if box else np.hypot(dx, dy)
            new = d < d1
            d2 = np.where(new, d1, np.minimum(d2, d))
            who = np.where(new, j * n + i, who)
            d1 = np.where(new, d, d1)
    return d1, d2, who


def blur(a, r):
    fy, fx = np.meshgrid(np.fft.fftfreq(N), np.fft.rfftfreq(N), indexing="ij")
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (math.pi * r) ** 2 * (fx * fx + fy * fy)), s=(N, N))


def tone(v, cols):
    c = np.array([[int(k[i:i + 2], 16) for i in (0, 2, 4)] for k in cols], float)
    x = v.clip(0, 1) * (len(c) - 1)
    i = np.minimum(x.astype(int), len(c) - 2)
    return c[i] + (c[i + 1] - c[i]) * (x - i)[..., None]


def save(name, rgb, height, bump, shade=0.55):
    """Hollows are darkened, crests lit, the normal comes from the height."""
    os.makedirs(OUT, exist_ok=True)
    cav = (height - blur(height, 7)) * 2 + (height - blur(height, 2)) * 2
    rgb = rgb * (1 + cav * shade)[..., None]
    a = np.dstack([rgb.clip(0, 255), (height * 255).clip(1, 255)]).astype(np.uint8)
    Image.fromarray(a, "RGBA").save(f"{OUT}/{name}.webp", quality=82, method=4, exact=True)
    h = height * bump
    dx, dy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0)
    l = np.sqrt(dx * dx + dy * dy + 1)
    n = np.dstack([-dx / l, dy / l, 1 / l]) * 0.5 + 0.5
    Image.fromarray((n * 255).astype(np.uint8), "RGB").save(f"{OUT}/{name}_n.webp", quality=84, method=4)


def pebbles(rng, h, n, keep, tall):
    d1, d2, who = cells(rng, n)
    size = rng.random(n * n)[who]
    dome = np.sqrt((1 - (d1 / (0.16 + 0.26 * size)) ** 2).clip(0, 1)) * (rng.random(n * n)[who] < keep)
    return np.maximum(h, h * 0.6 + dome * tall * (0.5 + size * 0.5)), dome


def dirt(rng, cols, crack=0.0, stones=0.25, stone="8a8078"):
    big, fine = fbm(rng, 2, 1.7), fbm(rng, 18, 1.1)
    h = big * 0.4 + fine * 0.2 + 0.1
    v = big * 0.6 + fine * 0.4
    if crack:
        d1, d2, who = cells(rng, 7, warp=0.09)
        c2 = cells(rng, 15, warp=0.06)
        lines = np.maximum((1 - (d2 - d1) / 0.07).clip(0, 1), 0.6 * (1 - (c2[1] - c2[0]) / 0.09).clip(0, 1) * (big > 0.45))
        h = h - lines * crack * 0.35 + 0.1 * rng.random(49)[who] * crack
        v = v - lines * crack * 0.6 + (rng.random(49)[who] - 0.5) * 0.18 * crack
    h, dome = pebbles(rng, h, 26, stones * 0.45, 0.7)
    h, d2 = pebbles(rng, h, 60, stones * 0.6, 0.5)
    rgb = tone(v, cols)
    s = np.array([int(stone[i:i + 2], 16) for i in (0, 2, 4)])
    m = np.maximum(dome > 0.05, d2 > 0.05)[..., None] * 0.4
    return rgb * (1 - m) + s * (0.65 + fine[..., None] * 0.45) * m, h.clip(0, 1)


def grass(rng, cols, soil, blades=26000, long=15, bare=0.25):
    S = N
    big = fbm(rng, 2, 1.8)
    base, h0 = dirt(rng, soil, stones=0.1)
    col, hi = Image.fromarray(base.clip(0, 255).astype(np.uint8), "RGB"), Image.fromarray((h0 * 90).astype(np.uint8), "L")
    dc, dh = ImageDraw.Draw(col), ImageDraw.Draw(hi)
    lean = fbm(rng, 2, 2.0) * 6.3
    pal = [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in cols]
    for k in range(blades):
        x, y = rng.integers(0, S, 2)
        if big[y, x] < bare * rng.uniform(0.6, 1.4):
            continue
        t = k / blades
        a = lean[y, x] + rng.normal() * 0.7
        l = long * rng.uniform(0.5, 1.1)
        ex, ey = x + math.cos(a) * l, y + math.sin(a) * l
        c = np.array(pal[min(len(pal) - 1, int((t * 0.75 + rng.random() * 0.35) * len(pal)))]) * rng.uniform(0.85, 1.12)
        g = int(70 + t * 130 + rng.random() * 40)
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                if -20 < x + ox < S + 20 and -20 < y + oy < S + 20:
                    dc.line([x + ox, y + oy, ex + ox, ey + oy], fill=tuple(int(q) for q in c.clip(0, 255)), width=2)
                    dh.line([x + ox, y + oy, ex + ox, ey + oy], fill=g, width=2)
    return np.asarray(col, float), np.asarray(hi, float) / 255


def plates(rng, cols, dirty, n=4, rust=None):
    """Steel or stone slabs in a grid, some halved, with a groove between and bolts in the corners."""
    h = np.zeros((N, N)); v = np.zeros((N, N))
    s = N // n
    todo = []
    for j in range(n):
        for i in range(n):
            k = rng.random()
            x, y = i * s, j * s
            if k < 0.3: todo += [(x, y, s // 2, s), (x + s // 2, y, s // 2, s)]
            elif k < 0.6: todo += [(x, y, s, s // 2), (x, y + s // 2, s, s // 2)]
            elif k < 0.72: todo += [(x + a * s // 2, y + b * s // 2, s // 2, s // 2) for a in (0, 1) for b in (0, 1)]
            else: todo.append((x, y, s, s))
    py, px = np.mgrid[0:N, 0:N]
    for x, y, a, b in todo:
        q = (slice(y, y + b), slice(x, x + a))
        e = np.minimum(np.minimum(px[q] - x, x + a - 1 - px[q]), np.minimum(py[q] - y, y + b - 1 - py[q]))
        lift = rng.uniform(0.62, 0.78)
        h[q] = lift * ((e - 0.7) / 3).clip(0, 1)
        v[q] = rng.uniform(0.3, 0.75)
        if min(a, b) > 50:
            inner = (e > 13) & (e < 16)
            h[q] = np.where(inner, h[q] - 0.16, h[q])
        for bx in (x + 9, x + a - 10):
            for by in (y + 9, y + b - 10):
                r = np.hypot(px[q] - bx, py[q] - by)
                h[q] = np.where(r < 2.6, lift + 0.2 * np.sqrt((1 - (r / 2.6) ** 2).clip(0, 1)), h[q])
    big, fine = fbm(rng, 2, 1.6), fbm(rng, 24, 0.9)
    scr = fbm(rng, 6, 1.1, sx=5, sy=1)
    h = h * (0.94 + fine * 0.06) - (scr > 0.86) * 0.04
    rgb = tone(v * 0.7 + fine * 0.25 + scr * 0.1, cols)
    if rust:
        m = ((fbm(rng, 5, 1.3) - 0.68) * 4).clip(0, 0.55)[..., None]
        rgb = rgb * (1 - m) + tone(fine, rust) * m
    m = (((big - 0.5) * 3 + (0.35 - h) * 2.2).clip(0, 1) * 0.9)[..., None]
    rgb = rgb * (1 - m) + tone(fine, dirty) * m
    return rgb, h.clip(0, 1)


def flags(rng, cols, joint, n=6):
    """Old paving of uneven stones."""
    d1, d2, who = cells(rng, n, box=True, warp=0.03)
    e = ((d2 - d1) / 0.16).clip(0, 1)
    fine, big = fbm(rng, 16, 1.1), fbm(rng, 2)
    tilt = rng.random(n * n)[who]
    gone = rng.random(n * n)[who] < 0.08
    h = np.where(gone, 0.15 + fine * 0.15, e ** 0.6 * (0.55 + tilt * 0.25) + fine * 0.12)
    d = cells(rng, 5, warp=0.12)
    h -= ((1 - (d[1] - d[0]) / 0.035).clip(0, 1)) * 0.2 * (e > 0.9)
    rgb = tone(tilt * 0.55 + fine * 0.35 + big * 0.1, cols)
    m = (np.maximum(1 - e * 1.6, gone * 0.9) + (big - 0.75).clip(0, 1) * 2).clip(0, 1)[..., None]
    return rgb * (1 - m) + tone(fine, joint) * m, h.clip(0, 1)


def crag(rng, cols, n=5):
    """Broken rock, seen from above."""
    h = fbm(rng, 3, 1.5) * 0.3
    for k, s in ((n, 0.4), (n * 2 + 1, 0.2), (n * 5, 0.1)):
        d1, d2, who = cells(rng, k, warp=0.12)
        a = rng.random(k * k)[who] * 6.3
        slope = np.cos(a) * d1 * np.sign(np.sin(a * 7)) * 0.5 + rng.random(k * k)[who]
        h += s * (slope * 0.7 - (1 - (d2 - d1) / 0.12).clip(0, 1) * 0.16)
    h = norm(h)
    return tone(h * 0.6 + fbm(rng, 4) * 0.4, cols), h


def wall(rng, cols, kind):
    """A cliff's face; up is up. Blocks stand in columns, beds lie in layers."""
    fine = fbm(rng, 14, 1.1)
    if kind == "beds":
        wob = (fbm(rng, 2, 2.2) - 0.5) * 0.09
        t = (Y + wob) % 1
        lines = np.sort(rng.random(15)); lines = np.concatenate([lines - 1, lines, lines + 1])
        i = np.searchsorted(lines, t)
        d = np.minimum(t - lines[i - 1], lines[i] - t)
        tint, out = rng.random(16)[i % 15], rng.random(16)[(i + 3) % 15]
        d1, d2, who = cells(rng, 7, 5, warp=0.08)
        split = (1 - (d2 - d1) / 0.05).clip(0, 1)
        h = (0.35 + out * 0.4) * (d / 0.012).clip(0, 1) ** 0.5 - split * 0.25 + fine * 0.2
        v = tint * 0.6 + fine * 0.3 - split * 0.15
    elif kind == "columns":
        # split slate: tall slabs, each leaning its own way, chipped in beds
        d1, d2, who = cells(rng, 7, 3, warp=0.05)
        a, b, who2 = cells(rng, 11, 17, warp=0.06)
        e = ((d2 - d1) / 0.07).clip(0, 1)
        lean = (rng.random(21)[who] - 0.5) * 2
        out, chip = rng.random(21)[who], rng.random(187)[who2]
        side = (X * 7 % 1 - 0.5) * lean
        grain = fbm(rng, 5, 1.2, sx=1, sy=6)
        h = out * 0.5 + side * 0.3 + chip * 0.16 + fine * 0.1 + grain * 0.12 - (1 - e) * 0.22 - (1 - ((b - a) / 0.06).clip(0, 1)) * 0.05
        v = out * 0.35 + chip * 0.2 + grain * 0.3 + fine * 0.15 + side * 0.25
    else:
        n, m = 6, 6
        d1, d2, who = cells(rng, n, m, warp=0.07)
        e = ((d2 - d1) / 0.13).clip(0, 1) ** 0.6
        a, b, who2 = cells(rng, n * 3, m * 3, warp=0.03)
        e2 = ((b - a) / 0.1).clip(0, 1)
        out = rng.random(n * m)[who]
        h = e * (0.45 + out * 0.4) + e2 * 0.07 * rng.random(n * m * 9)[who2] + fine * 0.12
        v = out * 0.4 + e * 0.2 + fine * 0.4
    return tone(v, cols), norm(h, 0.5, 99.5)


SETS = {
    "trains": lambda r: {
        "low": (*dirt(r, ["3a322f", "4d423a", "605246", "716252"], 0.55, 0.35, "7a6c5e"), 8, 0.4),
        "high": (*dirt(r, ["47474a", "5f5f60", "777572", "8e8a83"], 0.9, 0.2, "8c857a"), 9, 0.45),
        "patch": (*dirt(r, ["2c2a2e", "3f3b3e", "504a4b", "615a58"], 0, 0.75, "77706f"), 12),
        "pad": (*plates(r, ["4c525c", "646c77", "7d8690", "98a0a6"], ["40383a", "5a4e48"], 8, ["503628", "74503a"]), 11),
        "rock": (*crag(r, ["2b2932", "3f3d48", "55525d", "6d6972"]), 12),
        "wall": (*wall(r, ["2e2c35", "46444f", "615e69", "817d84"], "columns"), 13)},
    "nights": lambda r: {
        "low": (*grass(r, ["24332b", "2f4231", "3e5138", "506243"], ["2e2a22", "40392d", "524838"], 26000, 13, 0.2), 7),
        "high": (*grass(r, ["324a30", "435e38", "577243", "6f8750"], ["3a3426", "4e4533", "615540"], 30000, 15, 0.12), 7),
        "patch": (*dirt(r, ["2b251d", "41382b", "56493a", "6a5b48"], 0.3, 0.4, "6e726c"), 9),
        "pad": (*flags(r, ["566064", "6d7779", "868f8e", "a0a7a2"], ["34402a", "4c5a36"], 6), 12),
        "rock": (*crag(r, ["252d28", "37423a", "4c574b", "687061"]), 12),
        "wall": (*wall(r, ["272c2a", "3a413e", "525953", "70766b"], "boulders"), 14)},
    "bell": lambda r: {
        "low": (*dirt(r, ["74553a", "8d6a48", "a47f58", "b8946c"], 0.25, 0.2, "a5805e"), 7),
        "high": (*dirt(r, ["8f7555", "a98c67", "bfa37c", "d0b791"], 1.0, 0.12, "bfa07a"), 10),
        "patch": (*dirt(r, ["573d2c", "6e4f39", "85644a", "9a785a"], 0, 0.7, "8f7358"), 12),
        "pad": (*flags(r, ["8a7a62", "a59378", "bfad90", "d6c6a8"], ["7a5a3a", "94704a"], 5), 12),
        "rock": (*crag(r, ["5c4031", "7a5540", "966d52", "b08a6b"]), 12),
        "wall": (*wall(r, ["5a392c", "7c4f3a", "9b6a4c", "bd9068"], "beds"), 14)},
}



def waves(rng):
    h = fbm(rng, 5, 2.6)
    return np.repeat(h[..., None] * 255, 3, 2), h, 14


def one(k):
    if k == 0:
        save("water", *waves(np.random.default_rng(9)))
    name = list(SETS)[k]
    for layer, v in SETS[name](np.random.default_rng(40 + k)).items():
        save(f"{name}_{layer}", *v)


if __name__ == "__main__":
    with Pool() as pool:
        pool.map(one, [k for k, name in enumerate(SETS) if len(sys.argv) < 2 or sys.argv[1] == name])
