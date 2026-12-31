"""Paints the mesa's ground: eight tiles of 9 m as art3d/hd/mesa/ground_<name>.webp and ..._n.webp, laid out as those of
tools/hd_map/textures.py, whose brushes it uses. python3.13 tools/hd_mesa/textures.py [name ...]
Broad and calm: nothing below 5 cm in colour, or it crawls under units (docs/art-units.md)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hd_map"))
import textures as T
from textures import Tile, blur, col, mix, step

T.target("mesa")
T.METRES = 9.0
N = T.N


def save(name, c, h, rough, depth=1.0, paint=1.0):
    T.save(name, c, h, rough, depth, paint)


def shift(c, t, cool="#5f5a5e", warm="#a5714a", k=0.25):
    """Leans patches of a colour to cool or warm, as broad strokes do."""
    return mix(mix(c, col(cool), step(0.45, 0.1, t) * k), col(warm), step(0.55, 0.9, t) * k)


def pan():  # wind-swept hard sand: most of what one walks on
    t = Tile(41)
    big, mid = t.noise(2, 7, 1.2), t.noise(6, 30, 1.0)
    fine = t.noise(30, 120, 0.8)
    crust = step(0.52, 0.60, big * 0.5 + mid * 0.5)  # a thin skin, broken away in places
    h = crust * 0.011 + mid * 0.05 + fine * 0.006
    s, tone = t.stones(420, 0.03, 0.17, squash=0.55, power=3.2, clear=0.03 + 0.97 * step(0.58, 0.8, t.noise(3, 10)))
    c = mix(col("#7a5c46"), col("#8a6a50"), step(0.25, 0.75, big))
    c = mix(c, col("#8f7057"), crust * 0.42)
    c = shift(c, mid)
    c = c * (0.95 + 0.10 * fine)[..., None]
    on = s > 0.004
    c = np.where(on[..., None], mix(col("#6d5140"), col("#97795f"), np.clip(tone, 0, 1)), c)
    save("pan", c, h + s * 0.7, 0.95 - 0.05 * on, 1.0, 0.8)


def ripple():  # blown sand
    t = Tile(42)
    big = t.noise(2, 6, 1.4)
    w = (t.noise(2, 9, 1.6) - 0.5) * 2.6
    ph = (t.y * 26 + t.x * 7 + w) * 6.2832
    r = np.sin(ph + 0.55 * np.sin(ph))  # steep on one side
    amp = 0.25 + 0.75 * step(0.3, 0.65, t.noise(2, 8, 1.2))
    h = big * 0.10 + (r * 0.5 + 0.5) * 0.020 * amp + t.noise(40, 160, 0.6) * 0.002
    c = mix(col("#93704f"), col("#a27f5b"), step(0.2, 0.8, big))
    c = mix(c, col("#80603f"), (1 - (r * 0.5 + 0.5)) ** 1.5 * amp * 0.45)
    c = shift(c, t.noise(2, 12), "#7a6656", "#b0804f", 0.2)
    save("ripple", c, h, 0.96 + 0 * h, 1.0, 0.55)


def clay():  # a dried pool: plates curling at their rims
    t = Tile(43)
    i, e, q = t.cells(196, 0.045, 0.35)
    k = t.r.random(196)
    big, fine = t.noise(2, 9, 1.2), t.noise(30, 140, 0.7)
    sand = step(0.52, 0.72, t.noise(2, 8, 1.2))  # blown into the cracks
    gap = step(0.004, 0.045, e + (fine - 0.5) * 0.02)
    curl = np.exp(-((e - 0.06) / 0.05) ** 2) * 0.016
    tilt = np.stack([t.r.normal(size=196), t.r.normal(size=196)], -1)[i]
    h = gap * 0.05 + curl + (tilt * q).sum(-1) * 0.02 + big * 0.03
    c = mix(col("#7d6552"), col("#937860"), k[i] * 0.6 + big * 0.4)
    c = mix(c, col("#a68a6c"), np.clip(curl / 0.016, 0, 1) * 0.35)
    c = mix(col("#4b372b"), c, 0.15 + 0.85 * gap)
    c = mix(c, col("#92704f"), sand * (0.35 + 0.6 * (1 - gap)))
    h = np.maximum(h, sand * (0.055 + big * 0.02))
    save("clay", c, h, 0.93 + 0 * h, 1.0, 0.8)


def gravel():  # desert pavement: flat stones fitted by the wind
    t = Tile(44)
    big = t.noise(2, 8, 1.2)
    s, tone = t.stones(2600, 0.05, 0.27, squash=0.42, power=2.6)
    bed = step(0.40, 0.62, big)
    h = s * (0.5 + 0.5 * bed) + (1 - bed) * 0.03
    c = mix(col("#6c5547"), col("#94785f"), np.clip(tone, 0, 1) ** 1.2)
    odd = np.clip(tone * 7 % 1, 0, 1)
    c = mix(c, col("#7c4a37"), (odd > 0.80) * 0.6)
    c = mix(c, col("#6f6660"), (odd < 0.16) * 0.6)
    sand = mix(col("#80614a"), col("#8f6f54"), big)
    c = np.where(((s > 0.006) & (h > 0.012 + (1 - bed) * 0.03))[..., None], c, sand)
    save("gravel", c, h, 0.92 - 0.04 * tone, 1.0, 0.75)


def rock():  # bared sandstone: beds cut at a slant, so they run as contours
    t = Tile(45)
    big, fine = t.noise(2, 6, 1.5), t.noise(20, 160, 0.8)
    f = t.y * 6 + big * 3.4 + (t.noise(4, 22, 1.3) - 0.5) * 1.5  # six beds to a tile, so that it closes
    i, u = np.floor(f), f % 1
    lip = step(0.0, 0.16, u) * step(1.0, 0.90, u)
    tones = np.array([0.15, 0.7, 0.4, 0.95, 0.25, 0.6])[i.astype(int) % 6]
    _, ce, _ = t.cells(36, 0.10, 0.2)
    crack = 1 - step(0.0, 0.035, ce)
    h = (step(0, 0.25, u) + (1 - u) * 0.5) * 0.05 + fine * 0.010 - crack * 0.028
    c = mix(col("#805b48"), col("#99765b"), tones)
    c = mix(c, col("#6c4438"), (tones * 5 % 1 > 0.75) * 0.5)
    c = mix(c, col("#5a392d"), (1 - lip) * 0.28)
    c = mix(c, col("#5a3d31"), crack * 0.40)
    c = c * (0.93 + 0.14 * fine)[..., None]
    save("rock", c, h, 0.90 + 0.05 * fine, 1.0, 0.85)


def court():  # the temple's floor: great flags, some cut with a sign, sand lying over them
    t = Tile(46)
    q = 12  # a flag is so many times 0.75 m
    who = np.zeros((q, q), int) - 1
    box, n = {}, 0
    for (w, l), want in (((3, 3), 3), ((3, 2), 5), ((2, 3), 5), ((2, 2), 11), ((2, 1), 12), ((1, 2), 12), ((1, 1), 200)):
        for _ in range(900):
            if want == 0:
                break
            gx, gy = t.r.integers(0, q, 2)
            cy, cx = np.arange(gy, gy + l) % q, np.arange(gx, gx + w) % q
            if (who[np.ix_(cy, cx)] >= 0).any():
                continue
            who[np.ix_(cy, cx)] = n
            box[n] = (gx, gy, w, l)
            n, want = n + 1, want - 1
    s = T.METRES / q
    fx, fy = t.x * q, t.y * q
    i = who[fy.astype(int), fx.astype(int)]
    b = np.array([box[k] for k in range(n)])[i]
    u, v = (fx - b[..., 0]) % q * s, (fy - b[..., 1]) % q * s
    W, L = b[..., 2] * s, b[..., 3] * s
    wob = (t.noise(8, 60, 1.0) - 0.5) * 0.07
    e = np.minimum(np.minimum(u, W - u), np.minimum(v, L - v)) + wob
    e = np.minimum(e, (np.minimum(u, W - u) + np.minimum(v, L - v) - 0.13) * 0.7)
    k = t.r.random(n)[i]
    _, ce, _ = t.cells(36, 0.12, 0.2)
    crack = np.where((t.r.random(n) > 0.55)[i], 1 - step(0.0, 0.025, ce), 0)
    fine, big = t.noise(24, 160, 0.7), t.noise(2, 8, 1.3)
    x, y = u - W / 2, v - L / 2
    r = np.hypot(x, y)
    m = np.minimum(W, L) / 2
    a = np.arctan2(y, x)
    sign = np.zeros_like(r)
    pick = (t.r.random(n) > 0.45)[i] & (b[..., 2] == b[..., 3]) & (b[..., 2] > 1)
    for f in (0.76, 0.42):
        sign = np.maximum(sign, step(0.030, 0.012, np.abs(r - m * f)))
    rays = step(0.10, 0.04, np.abs((a / 6.2832 * 8) % 1 - 0.5) * r) * (r > m * 0.47) * (r < m * 0.70)
    sign = np.where(pick, np.maximum(sign, rays), 0)
    square = (b[..., 2] >= 2) & (b[..., 3] >= 2) & ~pick
    sign = np.where(square, step(0.030, 0.012, np.abs(np.minimum(np.minimum(u, W - u), np.minimum(v, L - v)) - 0.20)), sign)
    sign *= step(0.75, 0.5, t.noise(4, 30, 1.0))
    h = step(0.004, 0.06, e) * 0.06 + k * 0.02 - crack * 0.03 + fine * 0.004 - sign * 0.018
    c = mix(col("#85705a"), col("#9d866b"), k * 0.65 + big * 0.35)
    c = mix(c, col("#86634c"), (k * 7 % 1 > 0.74) * 0.55)
    c = mix(col("#5d493b"), c, step(0.0, 0.045, e) * (1 - crack * 0.6))
    c = mix(c, col("#5f4a3b"), sign * 0.55)
    c = shift(c, t.noise(2, 12, 1.2), "#6d6560", "#a07450", 0.3)
    c = c * (0.95 + 0.10 * fine)[..., None]
    save("court", c, h, 0.86 + 0.06 * fine, 1.0, 0.85)


def bed():  # the dry river: silt combed by water, round stones in bars
    t = Tile(47)
    big = t.noise(2, 7, 1.3)
    flow = np.sin((t.x * 5 + t.y * 11 + (t.noise(2, 8, 1.4) - 0.5) * 3) * 6.2832) * 0.5 + 0.5
    bar = step(0.50, 0.68, t.noise(2, 9, 1.3))
    h = np.zeros((N, N))
    tone = np.zeros((N, N)) - 1
    for s in np.sort(0.05 + 0.25 * t.r.random(1500) ** 3.0)[::-1]:  # pebbles, not hewn
        cx, cy = t.r.integers(0, N, 2)
        if bar[cy, cx] < t.r.random() * 0.9 + 0.05:
            continue
        px = int(s / T.METRES * N * 1.15) + 2
        yy, xx = np.mgrid[-px:px + 1, -px:px + 1] / N * T.METRES / s
        a = t.r.random() * 6.28
        p, q = xx * np.cos(a) + yy * np.sin(a), (-xx * np.sin(a) + yy * np.cos(a)) / t.r.uniform(0.6, 0.95)
        dome = np.sqrt(np.clip(1 - (np.abs(p) ** 2.4 + np.abs(q) ** 2.4), 0, 1)) * s * 0.42
        ix = np.ix_((np.arange(-px, px + 1) + cy) % N, (np.arange(-px, px + 1) + cx) % N)
        on = dome > np.maximum(h[ix], 0.004)
        h[ix] = np.where(on, dome, h[ix])
        tone[ix] = np.where(on, t.r.random(), tone[ix])
    c = mix(col("#6f5d4f"), col("#86705d"), step(0.2, 0.8, flow * 0.5 + big * 0.5))
    stone = mix(col("#6a5f59"), col("#9a8877"), np.clip(tone, 0, 1))
    stone = mix(stone, col("#80523f"), ((tone * 9 % 1) > 0.8) * 0.6)
    c = np.where((tone >= 0)[..., None], stone, c)
    save("bed", c, h + flow * 0.014 + big * 0.05, 0.90 - 0.08 * (tone >= 0), 1.0, 0.8)


def red():  # iron-red earth, crumbly, with roots of dry scrub
    t = Tile(48)
    big, mid, fine = t.noise(2, 7, 1.3), t.noise(8, 36, 0.9), t.noise(30, 120, 0.8)
    clod = step(0.5, 0.75, mid)
    h = big * 0.06 + clod * 0.03 + fine * 0.007
    s, tone = t.stones(500, 0.03, 0.2, squash=0.6, power=3, clear=0.05 + 0.95 * step(0.55, 0.8, t.noise(3, 12)))
    c = mix(col("#6c4c3e"), col("#7f5b49"), step(0.2, 0.8, big))
    c = mix(c, col("#8b684f"), clod * 0.5)
    c = c * (0.94 + 0.12 * fine)[..., None]
    on = s > 0.004
    c = np.where(on[..., None], mix(col("#5d3c31"), col("#8f654c"), np.clip(tone, 0, 1)), c)
    save("red", c, h + s * 0.7, 0.95 + 0 * h, 1.0, 0.8)


ALL = [pan, ripple, clay, gravel, rock, court, bed, red]
if __name__ == "__main__":
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
            f()
