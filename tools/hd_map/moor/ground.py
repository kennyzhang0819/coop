"""Paints the ground of the moor: eight tiles of 6 m as art3d/hd/moor/ground_<name>.webp and _n.webp, as tools/hd_map/textures.py
does for the works. python3.13 tools/hd_map/moor/ground.py [name ...]"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import textures as T
T.target("moor")
from textures import N, METRES, Tile, blur, col, hollow, mix, step


def clump(r, size, blades, wide, long, spread=6.28, lean=0.0):
    """A tuft from above: strokes from its middle outwards. Alpha, tone (0 at the root, 1 at the tip), height."""
    s = 4
    a = Image.new("L", (size * s, size * s))
    t = Image.new("L", (size * s, size * s))
    da, dt = ImageDraw.Draw(a), ImageDraw.Draw(t)
    c = size * s / 2
    order = sorted(range(blades), key=lambda i: -r.random())
    for n, i in enumerate(order):
        w = spread * (i + r.random() * 0.8) / blades + lean
        l = c * long * r.uniform(0.55, 1.0) * 0.96
        bend = r.uniform(-0.5, 0.5)
        k = 7
        left, right, mid = [], [], []
        for j in range(k + 1):
            u = j / k
            q = w + bend * u * u
            x, y = c + math.cos(q) * l * u, c + math.sin(q) * l * u
            h = wide * c * (math.sin(math.pi * min(1, u * 0.80 + 0.2)) ** 0.8) * (1 - u * u * 0.6)
            nx, ny = -math.sin(q), math.cos(q)
            left.append((x + nx * h, y + ny * h))
            right.append((x - nx * h, y - ny * h))
            mid.append((x, y))
        own = r.uniform(0.75, 1.0)
        for j in range(k):
            v = int(255 * own * (0.18 + 0.82 * (j + 0.5) / k))
            poly = [left[j], left[j + 1], right[j + 1], right[j]]
            da.polygon(poly, 255)
            dt.polygon(poly, v)
            dt.polygon([left[j], left[j + 1], mid[j + 1], mid[j]], int(v * 0.78))
    f = lambda i: np.asarray(i.resize((size, size), Image.BOX)).astype(float) / 255
    a, t = f(a), f(t)
    return a, np.where(a > 0.01, t / np.maximum(a, 0.01), 0)


def scatter(t, r, kinds, count, where, h, tone, own, lift):
    """Lays tufts one over the other; `own` gets one number a tuft."""
    for _ in range(count):
        cy, cx = r.integers(0, N, 2)
        if where[cy, cx] < r.random():
            continue
        a, b = kinds[r.integers(len(kinds))]
        k = r.integers(4)
        a, b = np.rot90(a, k), np.rot90(b, k)
        n = a.shape[0]
        iy, ix = np.ix_((np.arange(n) + cy - n // 2) % N, (np.arange(n) + cx - n // 2) % N)
        q = np.clip(a, 0, 1)
        base = np.median(h[iy, ix]) * 0.5
        h[iy, ix] = h[iy, ix] * (1 - q) + q * (base + b * lift)
        tone[iy, ix] = tone[iy, ix] * (1 - q) + q * b
        own[iy, ix] = np.where(q > 0.5, r.random(), own[iy, ix])


def peat():  # trodden, dark, calm: most of what one walks on
    t = Tile(41)
    big, mid, fine = t.noise(2, 8), t.noise(6, 34, 1.3), t.noise(50, 400, 0.6)
    clods = t.noise(14, 80, 1.1)
    h = big * 0.06 + mid * 0.05 + clods * 0.022 + fine * 0.002
    s, tone = t.stones(420, 0.03, 0.16, squash=0.45, power=3.0, clear=0.05 + 0.95 * step(0.52, 0.75, t.noise(2, 10)))
    c = mix(col("#5c4c3a"), col("#7a664c"), step(0.25, 0.75, big * 0.5 + mid * 0.5))
    c = mix(c, col("#8a7354"), step(0.6, 0.9, clods) * 0.35)
    c = mix(c, col("#46392c"), step(0.42, 0.2, clods) * 0.4)
    c = mix(c, col("#565a40"), step(0.6, 0.85, t.noise(3, 30)) * 0.35)
    c = c * (0.95 + 0.10 * fine)[..., None]
    c = mix(c, c.mean((0, 1)) * (0.88 + 0.24 * big)[..., None], 0.55)  # calm: armies stand on it
    on = s > 0
    c = np.where(on[..., None], mix(col("#5a5a5a"), col("#7b7a74"), np.clip(tone, 0, 1)), c)
    T.save("peat", c, h + s * 0.6, 0.88 - 0.25 * step(0.45, 0.2, big * 0.5 + mid * 0.5), 1.0, 0.8)


def _sward(name, seed, tones, size, count, wide, bare):
    t = Tile(seed)
    r = t.r
    big, mid, fine = t.noise(2, 7), t.noise(5, 24), t.noise(50, 300, 0.5)
    kinds = [clump(r, int(r.uniform(*size)), r.integers(9, 14), wide, 1.0) for _ in range(18)]
    h, tone, own = big * 0.04, np.zeros((N, N)), np.zeros((N, N))
    scatter(t, r, kinds, count, np.clip(1.15 - bare * step(0.55, 0.8, mid), 0, 1), h, tone, own, 0.07)
    dark, body, light, dry = (col(x) for x in tones)
    c = mix(dark, body, step(0.0, 0.55, tone))
    c = mix(c, light, step(0.5, 1.0, tone) * (0.30 + 0.45 * big))
    c = mix(c, dry, (own > 0.8) * step(0.2, 0.7, tone) * 0.45)
    c = c * (0.9 + 0.2 * mid)[..., None]
    T.save(name, c, blur(h, 0.008), 0.9 + 0 * h, 0.75, 0.55)


def grass():
    _sward("grass", 42, ("#383d32", "#555a42", "#757853", "#7f7653"), (100, 190), 1500, 0.13, 0.0)


def heath():  # moss in soft cushions, faded heather between
    t = Tile(43)
    r = t.r
    big, mid, fine = t.noise(2, 8), t.noise(5, 22), t.noise(30, 200, 0.8)
    h, own = big * 0.05, np.zeros((N, N))
    for s in np.sort(0.08 + 0.62 * r.random(1100) ** 2.4)[::-1]:  # domes, each its own
        cy, cx = r.integers(0, N, 2)
        px = int(s / METRES * N) + 2
        yy, xx = np.mgrid[-px:px + 1, -px:px + 1] / N * METRES / s
        d = np.hypot(xx, yy * r.uniform(1.0, 1.35))
        iy, ix = np.ix_((np.arange(-px, px + 1) + cy) % N, (np.arange(-px, px + 1) + cx) % N)
        top = np.sqrt(np.clip(1 - d * d, 0, 1)) * s ** 0.7 * 0.24 + big[cy, cx] * 0.05
        on = (d < 1) & (top > h[iy, ix])
        h[iy, ix] = np.where(on, top, h[iy, ix])
        own[iy, ix] = np.where(on, r.random(), own[iy, ix])
    h = blur(h, 0.010) + fine * 0.010
    c = mix(col("#51563c"), col("#6e714b"), np.clip(own * 0.55 + big * 0.45, 0, 1))
    c = mix(c, col("#777a4a"), step(0.55, 0.9, fine) * 0.35)
    c = mix(c, mix(col("#4d3f46"), col("#7a6470"), fine), step(0.58, 0.72, mid) * (own > 0.3) * 0.7)
    T.save("heath", c * (0.92 + 0.14 * fine)[..., None], h, 0.92 + 0 * h, 0.7, 0.5)


def mud():  # soft, with water standing in it
    t = Tile(44)
    big, mid, fine = t.noise(2, 7, 1.4), t.noise(6, 40, 1.2), t.noise(50, 300, 0.6)
    lines = np.sin((t.y * 16 + t.x * 5 + (t.noise(2, 16, 1.2) - 0.5) * 5) * 6.2832) * 0.5 + 0.5
    h = big * 0.10 + mid * 0.04 + lines * 0.008 + fine * 0.001
    level = np.percentile(h, 22)
    wet = step(level + 0.012, level - 0.004, h)
    h = np.maximum(h, level)
    c = mix(col("#42372c"), col("#625039"), step(0.2, 0.8, big * 0.6 + mid * 0.4))
    c = mix(c, col("#6b6052"), step(0.7, 1, lines) * 0.22)
    c = mix(c, col("#2b3033"), wet * 0.85)
    T.save("mud", c, h, 0.62 - 0.50 * wet + 0.1 * fine, 1.0, 0.8)


def pebbles():  # a shore
    t = Tile(45)
    big = t.noise(2, 9)
    s, tone = t.stones(3400, 0.05, 0.34, squash=0.5, power=2.6)
    s = blur(s, 0.008)
    c = mix(col("#4b4e51"), col("#7c7e7a"), np.clip(tone, 0, 1) ** 1.2)
    c = mix(c, col("#6c6351"), (np.clip(tone * 7 % 1, 0, 1) > 0.7) * 0.6)
    c = mix(c, col("#5b653f"), step(0.5, 0.8, t.noise(3, 20)) * 0.35)
    c = np.where((s > 0.004)[..., None], c, col("#2c2b29"))
    T.save("pebbles", c * (0.85 + 0.25 * big)[..., None], s + big * 0.03, 0.72 - 0.15 * tone, 0.85, 0.85)


def rock():  # beds of wet slate from above, moss in the cracks
    t = Tile(46)
    h, tone = np.zeros((N, N)), np.zeros((N, N))
    edge = np.ones((N, N))
    for n, a in ((36, 0.6), (169, 0.25)):
        i, e, q = t.cells(n, 0.05, 0.35, 1.0)
        g = t.r.normal(size=(n, 2))[i] * [0.4, 1]
        up = t.r.random(n)[i]
        h += ((g * q).sum(-1) * 0.35 + up * 0.18 + np.clip(e * 1.6, 0, 0.10)) * a
        tone += up * a
        edge = np.minimum(edge, e / a)
    fine, big = t.noise(24, 300, 0.8), t.noise(2, 10)
    beds = np.floor((h * 28 + t.noise(2, 12) * 2)) / 28
    h = h * 0.45 + beds * 0.55 + fine * 0.005
    c = mix(col("#474c54"), col("#767a7e"), np.clip(tone * 1.15, 0, 1))
    c = mix(c, col("#6d665c"), step(0.55, 0.85, big) * 0.4)
    moss = step(0.10, 0.02, edge) * step(0.35, 0.6, t.noise(3, 24)) + step(0.62, 0.8, t.noise(2, 16)) * 0.8
    c = mix(c, mix(col("#46512f"), col("#69743f"), fine), np.clip(moss, 0, 1) * 0.8)
    T.save("rock", c * (0.88 + 0.2 * fine)[..., None], h, 0.62 + 0.25 * np.clip(moss, 0, 1), 0.8, 0.9)


def flags():  # an old floor of flagstones sunk in moss
    t = Tile(47)
    q = 12
    who, box, n = np.zeros((q, q), int) - 1, {}, 0
    for (w, l), want in (((4, 3), 3), ((3, 4), 3), ((3, 3), 4), ((3, 2), 7), ((2, 3), 7), ((2, 2), 12), ((2, 1), 12), ((1, 2), 12), ((1, 1), 200)):
        for _ in range(900):
            if want == 0:
                break
            gx, gy = t.r.integers(0, q, 2)
            cy, cx = np.arange(gy, gy + l) % q, np.arange(gx, gx + w) % q
            if (who[np.ix_(cy, cx)] >= 0).any():
                continue
            who[np.ix_(cy, cx)] = n
            box[n] = (gx, gy, w, l)
            n += 1
            want -= 1
    fx, fy = t.x * q, t.y * q
    i = who[fy.astype(int), fx.astype(int)]
    b = np.array([box[k] for k in range(n)])[i]
    u, v = (fx - b[..., 0]) % q * 0.5, (fy - b[..., 1]) % q * 0.5
    dx, dy = np.minimum(u, b[..., 2] * 0.5 - u), np.minimum(v, b[..., 3] * 0.5 - v)
    wob = (t.noise(6, 50) - 0.5) * 0.07
    e = np.minimum(np.minimum(dx, dy), (dx + dy - 0.13) * 0.7) + wob - 0.025
    k = t.r.random(n)[i]
    _, ce, _ = t.cells(36, 0.10, 0.2)
    crack = np.where((t.r.random(n) > 0.55)[i], 1 - step(0.0, 0.018, ce), 0)
    fine, big = t.noise(40, 300, 0.6), t.noise(2, 12)
    tilt = (t.r.normal(size=n)[i] * (u - b[..., 2] * 0.25) + t.r.normal(size=n)[i] * (v - b[..., 3] * 0.25)) * 0.014
    h = step(-0.01, 0.06, e) * 0.05 + k * 0.02 + tilt - crack * 0.03 + fine * 0.002
    gone = step(0.80, 0.90, k * 0.6 + big * 0.5)
    h = h - gone * 0.05
    c = mix(col("#54575d"), col("#74746f"), k * 0.65 + big * 0.35)
    c = mix(c, col("#6b6455"), (k * 7 % 1 > 0.7) * 0.5)
    c = c * (0.90 + 0.18 * fine)[..., None]
    joint = np.clip(1 - step(-0.012, 0.03, e) + crack * 0.6 + gone, 0, 1)
    creep = np.clip(joint + step(0.60, 0.80, t.noise(3, 40, 1.1)) * 0.75, 0, 1)
    tuft = np.clip(t.noise(20, 160, 0.8), 0, 1)
    c = mix(c, mix(col("#333b2c"), col("#5f6a3f"), tuft), creep)
    T.save("flags", c, h + creep * tuft * 0.018, 0.68 + 0.25 * creep, 1.0, 0.85)


def litter():  # leaves and twigs under old trees
    t = Tile(48)
    r = t.r
    big, fine = t.noise(2, 9), t.noise(40, 300, 0.6)
    h = big * 0.05
    c = mix(col("#3b342d"), col("#524639"), step(0.3, 0.7, big))
    tones = [col(x) for x in ("#6b5536", "#7a5f3c", "#5a4a34", "#72693f", "#5d3f2e", "#4c4a34")]
    for j in range(2600):
        twig = r.random() < 0.05
        l, w = (r.uniform(0.15, 0.45), 0.012) if twig else (r.uniform(0.045, 0.10), 0)
        px = int(l / METRES * N) + 2
        cy, cx = r.integers(0, N, 2)
        if big[cy, cx] + r.random() * 0.5 < 0.55:
            continue
        a = r.random() * 6.28
        yy, xx = np.mgrid[-px:px + 1, -px:px + 1] / N * METRES
        u, v = xx * np.cos(a) + yy * np.sin(a), -xx * np.sin(a) + yy * np.cos(a)
        d = np.minimum(l - np.abs(u), w - np.abs(v + 0.03 * np.sin(u * 14))) if twig else l * 0.48 * (1 - (u / l) ** 2) - np.abs(v)
        iy, ix = np.ix_((np.arange(-px, px + 1) + cy) % N, (np.arange(-px, px + 1) + cx) % N)
        on = np.clip(d / 0.006, 0, 1)
        tone = (col("#4a4038") if twig else tones[r.integers(len(tones))]) * r.uniform(0.75, 1.1) * (1 if twig else (1 - 0.3 * (np.abs(v) < 0.006))[..., None])
        c[iy, ix] = mix(c[iy, ix], tone, on)
        h[iy, ix] = np.maximum(h[iy, ix], on * (h[iy, ix] + 0.010))
    T.save("litter", c * (0.92 + 0.14 * fine)[..., None], h, 0.85 + 0 * h, 0.9, 0.8)


def clouds():  # four fields of soft noise: the night in the water, mist, shadows of clouds
    t = Tile(49)
    T.put("clouds", np.dstack([step(0.1, 0.9, t.noise(1, k, 2.0)) for k in (9, 14, 8, 24)])[::2, ::2], 92)


ALL = {f.__name__: f for f in (peat, grass, heath, mud, pebbles, rock, flags, litter, clouds)}


def run(n):
    ALL[n]()


if __name__ == "__main__":
    with Pool(4) as p:
        p.map(run, sys.argv[1:] or list(ALL), 1)
