"""What lies on the moor's ground: 16 pictures on one sheet of 4 x 4, art3d/hd/moor_decals.webp and _n (normal x and y,
roughness): python3.13 tools/hd_moor/decals.py. Which is which: DECALS in view/hd_moor/builder.gd."""
import math

import numpy as np
from scipy import ndimage as nd

import ground
import textures as T
from textures import col, mix, step

M = 512
T.N, T.METRES = M, 3.0
ground.N, ground.METRES = M, 3.0
yy, xx = np.mgrid[-1:1:M * 1j, -1:1:M * 1j]
rad = np.hypot(xx, yy)


def out(c, a, h, rough=0.88):
    gy, gx = np.gradient(nd.gaussian_filter(h, 1.0) * M / 3.0)
    l = np.sqrt(gx * gx + gy * gy + 1)
    c = np.broadcast_to(c, (M, M, 3)) * (1 + 0.25 * (gx + gy) / l * 0.7)[..., None]
    a = a * step(1.0, 0.86, np.maximum(abs(xx), abs(yy)))
    return np.dstack([np.clip(c, 0, 1), np.clip(a, 0, 1)]), np.dstack([-gx / l * 0.5 + 0.5, gy / l * 0.5 + 0.5, np.broadcast_to(rough, (M, M))])


def puddle(seed, wide, long):
    t = T.Tile(seed)
    d = np.hypot(xx / wide, yy / long) + (t.noise(2, 16, 1.0) - 0.5) * 1.15
    water, mud = step(0.66, 0.50, d), step(1.0, 0.62, d) * step(1.0, 0.8, rad)
    c = mix(col("#4d4439"), col("#20262a"), water)
    return out(c, mud * 0.75 + water * 0.1, -step(0.95, 0.70, d) * 0.05, 0.8 - 0.72 * water)


def ruts():
    t = T.Tile(3)
    w = (t.noise(1, 5, 1.5) - 0.5) * 0.12
    k = sum(np.exp(-((yy + w - s * 0.42) / 0.075) ** 2) for s in (-1, 1))
    rim = sum(np.exp(-((np.abs(yy + w - s * 0.42) - 0.14) / 0.05) ** 2) for s in (-1, 1))
    n = t.noise(4, 60)
    fade = step(1.0, 0.55, abs(xx)) * step(0.15, 0.45, n + 0.2)
    c = mix(col("#40382f"), col("#85765f"), np.clip(rim - k, 0, 1))
    wet = step(0.80, 0.95, k) * step(0.55, 0.7, t.noise(2, 12))
    return out(mix(c, col("#23282b"), wet), np.clip(k * 0.85 + rim * 0.4, 0, 1) * fade, (rim * 0.02 - k * 0.05), 0.85 - 0.75 * wet)


def leaves(seed, tones, n=260):
    r = np.random.default_rng(seed)
    c, a, h = np.zeros((M, M, 3)) + col("#4a3f30"), np.zeros((M, M)), np.zeros((M, M))
    for i in range(n):
        d, q = 0.85 * r.random() ** 0.75, r.random() * 6.28
        x, y, l, o = d * math.cos(q), d * math.sin(q), r.uniform(0.03, 0.062), r.random() * 6.28
        u, v = (xx - x) * math.cos(o) + (yy - y) * math.sin(o), -(xx - x) * math.sin(o) + (yy - y) * math.cos(o)
        e = np.clip((0.5 * l * (1 - (u / l) ** 2) - np.abs(v)) / 0.005, 0, 1) * (np.abs(u) < l)
        s = np.clip((0.5 * l * (1 - ((u - 0.008) / l) ** 2) - np.abs(v - 0.010)) / 0.012, 0, 1) * (np.abs(u) < l)
        a = np.maximum(a, s * 0.45)
        c = mix(c, col("#1d1b17"), s * (1 - e) * 0.6)
        c = mix(c, col(tones[r.integers(len(tones))]) * r.uniform(0.75, 1.1), e)
        a, h = np.maximum(a, e), np.maximum(h, e * 0.01)
    return out(c, a, h)


def stones(seed, n, small, large, moss=0.4):
    t = T.Tile(seed)
    clear = step(0.95, 0.2, rad)
    s, tone = t.stones(n, small, large, squash=0.55, power=2.4, clear=clear)
    s = s * (rad < 0.93)
    on = step(0.0, 0.012, nd.gaussian_filter(s, 0.8))
    c = mix(col("#4f5356"), col("#73746d"), np.clip(tone, 0, 1))
    c = mix(c, col("#5d683c"), step(0.55, 0.75, t.noise(3, 40)) * moss)
    under = nd.gaussian_filter((s > 0).astype(float), 5)
    return out(mix(col("#2b2723"), c, on), np.maximum(on, under * 0.6), s, 0.75)


def flags(seed, keep):
    t = T.Tile(seed)
    r = np.random.default_rng(seed)
    c, a, h = np.zeros((M, M, 3)) + col("#3a3d2c"), np.zeros((M, M)), np.zeros((M, M))
    k = 5
    for j in range(k):
        x = -1.0 + r.uniform(0, 0.2)
        while x < 0.9:
            w, y = r.uniform(0.28, 0.5), -0.9 + (j + 0.5) * 1.8 / k
            cx = x + w / 2
            if math.hypot(cx, y) < 0.9 and r.random() < keep * (1.25 - math.hypot(cx, y) * 0.8):
                o = r.normal() * 0.07
                u, v = (xx - cx) * math.cos(o) + (yy - y) * math.sin(o), -(xx - cx) * math.sin(o) + (yy - y) * math.cos(o)
                e = np.minimum(w / 2 - 0.02 - np.abs(u), 0.9 / k - 0.02 - np.abs(v)) + (t.noise(3, 30) - 0.5) * 0.05
                e = np.minimum(e, (w / 2 + 0.9 / k - np.abs(u) - np.abs(v)) * 0.7 - 0.05)
                on = step(0, 0.012, e)
                c = mix(c, mix(col("#55585b"), col("#73736b"), r.random()) * (0.92 + 0.16 * t.noise(10, 80))[..., None], on)
                a = np.maximum(a, np.maximum(on, step(-0.06, 0, e) * 0.7))
                h = np.maximum(h, step(0, 0.03, e) * 0.04 + u * r.normal() * 0.02)
            x += w
    creep = step(0.60, 0.75, t.noise(2, 30, 1.2))
    return out(mix(c, col("#5a663a"), creep * 0.8), a, h + creep * a * 0.01, 0.75)


def moss(seed, tone, lit):
    t = T.Tile(seed)
    a = step(0.9, 0.35, rad + (t.noise(2, 30, 1.0) - 0.5) * 1.1)
    n = t.noise(12, 90, 1.0)
    return out(mix(col(tone), col(lit), n), a * step(0.1, 0.4, n + a * 0.5), a * 0.02 + n * 0.02, 0.92)


def roots():
    r = np.random.default_rng(8)
    d = np.full((M, M), 9.0)
    w = np.zeros((M, M))

    def go(x, y, q, l, k, depth):
        nonlocal d, w
        for i in range(int(l / 0.02)):
            q += r.normal() * 0.16
            x, y = x + math.cos(q) * 0.02, y + math.sin(q) * 0.02
            k *= 0.985
            w = np.maximum(w, np.clip(1 - ((xx - x) ** 2 + (yy - y) ** 2) / k ** 2, 0, 1))
            if depth and r.random() < 0.05:
                go(x, y, q + r.choice((-0.7, 0.7)), l * 0.5, k * 0.7, depth - 1)
    for i in range(7):
        go(0, 0, i * 0.9 + r.random() * 0.3, 0.85, 0.075, 1)
    e = np.sqrt(w)
    sh = nd.gaussian_filter((w > 0).astype(float), 7)
    return out(mix(col("#231f1b"), mix(col("#4d463e"), col("#80745f"), e), step(0.0, 0.25, w)), np.maximum(step(0, 0.15, w), sh * 0.7), e * 0.10)


def bones():
    r = np.random.default_rng(9)
    f = np.zeros((M, M))

    def bone(x, y, o, l, k):
        nonlocal f
        u, v = (xx - x) * math.cos(o) + (yy - y) * math.sin(o), -(xx - x) * math.sin(o) + (yy - y) * math.cos(o)
        f = np.maximum(f, np.sqrt(np.clip(1 - (v / (k * (0.7 + 0.5 * (np.abs(u) / l) ** 4))) ** 2, 0, 1)) * (np.abs(u) < l))
    for i in range(7):  # ribs
        x = -0.35 + i * 0.105
        for s in (-1, 1):
            for j in range(9):
                q = j / 8 * 1.5
                px, py = x + 0.07 * math.sin(q), s * (0.05 + 0.27 * math.sin(q))
                f = np.maximum(f, np.sqrt(np.clip(1 - ((xx - px) ** 2 + (yy - py) ** 2) / 0.026 ** 2, 0, 1)))
    bone(0.0, 0, 0, 0.46, 0.035)
    f = np.maximum(f, np.sqrt(np.clip(1 - ((xx - 0.62) / 0.17) ** 2 - (yy / 0.12) ** 2, 0, 1)))
    f = np.where(((xx - 0.68) ** 2 + (np.abs(yy) - 0.055) ** 2) < 0.032 ** 2, 0, f)
    for x, y, o in ((-0.55, 0.3, 0.6), (-0.6, -0.25, -0.4), (0.15, 0.52, 0.2)):
        bone(x, y, o, 0.17, 0.028)
    sh = nd.gaussian_filter((f > 0).astype(float), 5)
    return out(mix(col("#29251f"), mix(col("#7d745f"), col("#b5aa8d"), f), step(0, 0.3, f)), np.maximum(step(0, 0.2, f), sh * 0.6), f * 0.05)


def sigil():  # an old ring cut in the floor
    t = T.Tile(10)
    line = lambda d, w: step(w, w * 0.4, np.abs(d))
    a = np.maximum(line(rad - 0.86, 0.03), line(rad - 0.66, 0.02))
    q = np.arctan2(yy, xx)
    for i in range(12):
        o = i * math.pi / 6
        u, v = xx * math.cos(o) + yy * math.sin(o), -xx * math.sin(o) + yy * math.cos(o)
        a = np.maximum(a, line(v, 0.018) * (u > 0.67) * (u < 0.85))
    for i in range(6):  # a rose of circles
        o = i * math.pi / 3
        a = np.maximum(a, line(np.hypot(xx - 0.33 * math.cos(o), yy - 0.33 * math.sin(o)) - 0.33, 0.018) * (rad < 0.655))
    a = a * step(0.25, 0.5, t.noise(3, 40))
    return out(col("#272b2b"), a * 0.85, -a * 0.03)


def shade():
    return out(col("#0c1012"), step(1.0, 0.2, rad) * 0.7, rad * 0)


def cuttings():  # where peat was cut: trenches with water, turfs stacked beside
    t = T.Tile(21)
    r = np.random.default_rng(21)
    w = (t.noise(2, 16, 1.2) - 0.5) * 0.10
    c, a, h = np.zeros((M, M, 3)) + col("#4c4238"), np.zeros((M, M)), np.zeros((M, M))
    rough = np.full((M, M), 0.88)
    for y, x0, x1 in ((-0.62, -0.75, 0.62), (0.02, -0.55, 0.80), (0.62, -0.80, 0.45)):
        e = np.minimum(0.15 - np.abs(yy + w - y), np.minimum(xx + w - x0, x1 - xx - w))
        c = mix(c, col("#7c6d57"), step(-0.09, -0.02, e) * (1 - step(-0.02, 0.0, e)))
        c = mix(c, col("#2c2620"), step(-0.01, 0.02, e))
        wet = step(0.055, 0.085, e + (t.noise(3, 20) - 0.5) * 0.06)
        c, rough = mix(c, col("#20272a"), wet), rough - wet * 0.72
        a, h = np.maximum(a, step(-0.12, -0.02, e)), h - step(-0.02, 0.03, e) * 0.10
        for i in range(9):  # turfs
            bx, by = x0 + 0.1 + i * 0.13 + r.normal() * 0.01, y - 0.26 + r.normal() * 0.015
            q = np.minimum(0.055 - np.abs(xx - bx), 0.045 - np.abs(yy - by))
            on = step(0, 0.012, q)
            c = mix(c, mix(col("#4f4335"), col("#75654c"), r.random()), on)
            a, h = np.maximum(a, np.maximum(on, step(-0.03, 0, q) * 0.6)), np.maximum(h, on * 0.05)
    return out(c, a, h, rough)


def foundation():  # what is left of a hut
    t = T.Tile(22)
    r = np.random.default_rng(22)
    c, a, h = np.zeros((M, M, 3)) + col("#352f29"), np.zeros((M, M)), np.zeros((M, M))
    inner = step(0.60, 0.50, np.maximum(abs(xx), abs(yy) * 1.25) + (t.noise(3, 20) - 0.5) * 0.1)
    c, a = mix(c, mix(col("#54493d"), col("#6d6151"), t.noise(3, 40)), inner), inner * 0.75
    spots = [(x, s * 0.54) for s in (-1, 1) for x in np.arange(-0.62, 0.7, 0.155)] + [(s * 0.66, y) for s in (-1, 1) for y in np.arange(-0.40, 0.45, 0.15)]
    spots += [(0.14 * math.cos(i * 0.9), 0.14 * math.sin(i * 0.9)) for i in range(7)] + [(r.uniform(-0.8, 0.8), r.uniform(-0.8, 0.8)) for i in range(9)]
    for i, (x, y) in enumerate(spots):
        if r.random() < 0.16 or (y > 0.4 and abs(x - 0.15) < 0.16):
            continue
        k = 0.6 if math.hypot(x, y) < 0.2 else r.uniform(0.85, 1.1)
        o = r.normal() * 0.15
        u, v = (xx - x) * math.cos(o) + (yy - y) * math.sin(o), -(xx - x) * math.sin(o) + (yy - y) * math.cos(o)
        q = np.minimum(np.minimum(0.075 * k - np.abs(u), 0.062 * k - np.abs(v)), (0.105 * k - np.abs(u) - np.abs(v)) * 0.7)
        on = step(0, 0.012, q)
        c = mix(c, mix(col("#54585a"), col("#77776f"), r.random()), on)
        c = mix(c, col("#5b6440"), on * (r.random() < 0.3) * 0.6)
        a, h = np.maximum(a, np.maximum(on, step(-0.05, 0, q) * 0.7)), np.maximum(h, step(0, 0.03, q) * 0.09)
    c = mix(c, col("#1d1a18"), step(0.10, 0.05, rad) * 0.8)
    return out(c, a, h, 0.82)


ALL = [lambda: puddle(1, 0.95, 0.75), lambda: puddle(2, 1.0, 0.5), ruts, lambda: leaves(4, ("#6b5a35", "#85703e", "#5d4a30", "#6d6a3a")), lambda: leaves(5, ("#7a4f34", "#8d6a3a", "#5a4634"), 170),
       lambda: stones(6, 130, 0.05, 0.22), lambda: stones(7, 46, 0.10, 0.46), lambda: flags(8, 0.95), lambda: flags(9, 0.6), lambda: moss(10, "#4a5136", "#6d7147"),
       cuttings, roots, bones, sigil, shade, foundation]
if __name__ == "__main__":
    a, b = np.zeros((M * 4, M * 4, 4)), np.full((M * 4, M * 4, 4), 0.5)
    for i, f in enumerate(ALL):
        c, n = f()
        q = np.s_[i // 4 * M:(i // 4 + 1) * M, i % 4 * M:(i % 4 + 1) * M]
        a[q], b[q][..., :3] = c, n
    b[..., 3] = 1
    T.put("moor_decals", a, 88)
    T.put("moor_decals_n", b, 85)
