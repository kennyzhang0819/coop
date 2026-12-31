"""The old temple: great worn blocks with carved bands, and the bones of something huge. python3.13 tools/hd_mesa/temple.py [set ...]
twall_* and tpost hang from z = 0, the top of the high ground, down to the low; all else stands on z = 0."""
import sys

import numpy as np

import sculpt as S
from sculpt import box, capsule, carve, fbm, hexes, mix, noise, smax, smin, step, turned

BLOCK = [hexes(q) for q in ("#a78a69", "#94775a", "#b19673", "#8b6d55", "#9f7d5e")]


def breaks(seed, k, size):
    """Where course k is parted, from -12 to 12 m."""
    r = np.random.default_rng(seed * 131 + k + 500)
    p, out = -12.0 - r.random() * size, []
    while p < 13:
        out.append(p)
        p += size * r.uniform(0.62, 1.4)
    return np.array(out)


def blocks(x, y, z, seed, high=0.5, wide=1.0):
    """Masonry in all three ways: the distance to the nearest joint one sees, and which block."""
    zz = z + (noise(x, y, 0 * z, 0.5, seed) - 0.5) * 0.05
    k = np.floor(zz / high).astype(int)
    ez = np.minimum(zz - k * high, (k + 1) * high - zz)
    ex, ey = np.full(x.shape, 9.0, np.float32), np.full(x.shape, 9.0, np.float32)
    who = np.zeros(x.shape, int)
    for c in np.unique(k):
        on = k == c
        for a, e, s in ((x, ex, 0), (y, ey, 40)):
            b = breaks(seed + s, c, wide * (1.0 if s == 0 else 1.15))
            i = np.searchsorted(b, a[on]) - 1
            i = np.clip(i, 0, len(b) - 2)
            e[on] = np.minimum(a[on] - b[i], b[i + 1] - a[on])
            who[on] = who[on] * 37 + i
        who[on] = who[on] * 53 + c + 900
    return ex, ey, ez, who


def luck(who, seed):
    return np.random.default_rng(seed + 5).random(4096)[np.abs(who) % 4096]


def dressed(d, x, y, z, seed, facing="y", high=0.5, wide=1.0, worn=1.0):
    """Gives a smooth form its joints, uneven blocks, chipped corners and the wear of sand from below."""
    ex, ey, ez, who = blocks(x, y, z, seed, high, wide)
    e = ez
    if "y" in facing:
        e = np.minimum(e, ex)
    if "x" in facing:
        e = np.minimum(e, ey)
    l = luck(who, seed)
    d = d + 0.055 * step(0.06, 0.0, e) + (l - 0.5) * 0.075 + 0.03 * step(0.14, 0.02, e)
    chip = step(0.60, 0.72, fbm(x, y, z, 1.7, 200 + seed)) * step(0.30, 0.04, e)
    d = d + chip * 0.13 * worn
    d = d + step(0.93, 0.95, l) * 0.12 * worn  # a stone gone
    return d + (fbm(x, y, z, 2.6, 210 + seed) - 0.5) * 0.07 * worn + (noise(x, y, z, 11.0, 214 + seed) - 0.5) * 0.012


def carving(u, v, kind):
    """1 where cut in. u runs along the band in metres, v from 0 to 1 up it."""
    if kind == "fret":
        p = u / 0.62 % 1
        o = ((np.abs(v - 0.88) < 0.07) | (np.abs(v - 0.12) < 0.07) | ((np.abs(p - 0.08) < 0.07) & (v > 0.1)) | ((np.abs(p - 0.62) < 0.07) & (v < 0.66) & (v > 0.3)) | ((np.abs(v - 0.62) < 0.07) & (p > 0.3) & (p < 0.68)) | ((np.abs(p - 0.34) < 0.07) & (v > 0.32) & (v < 0.66)))
    elif kind == "suns":
        p = (u / 0.9 % 1 - 0.5) * 1.8
        q = (v - 0.5) * 1.9
        r, a = np.hypot(p, q), np.arctan2(q, p)
        o = (np.abs(r - 0.42) < 0.07) | (r < 0.16) | ((r > 0.54) & (r < 0.86) & (np.abs((a / 6.2832 * 12) % 1 - 0.5) < 0.2))
    elif kind == "wedges":
        p = np.abs(u / 0.5 % 1 - 0.5) * 2
        o = (np.abs(p - v) < 0.13) | (np.abs(p - v + 0.42) < 0.09) | (v < 0.06) | (v > 0.95)
    else:  # signs, one to a panel
        n = np.floor(u / 0.55).astype(int)
        p = (u / 0.55 % 1 - 0.5) * 2
        q = (v - 0.5) * 2
        r = np.hypot(p, q)
        a = [(np.abs(r - 0.5) < 0.1) | ((np.abs(p) < 0.09) & (q < -0.1)), (np.abs(np.abs(p) + np.abs(q) - 0.62) < 0.12) | (r < 0.14), ((np.abs(p) < 0.55) & (np.abs((q * 2.2) % 1 - 0.5) < 0.18) & (np.abs(q) < 0.7)),
             (np.abs(p - 0.35 * np.sin(q * 4)) < 0.11) & (np.abs(q) < 0.75), ((np.abs(q - 0.55 + np.abs(p)) < 0.13) | (np.abs(q + 0.1 + 0 * p) < 0.09)) & (np.abs(p) < 0.6)]
        o = np.choose((n * 7 + 3) % 5, a) | (np.abs(np.abs(p) - 0.94) < 0.05)
    return o.astype(np.float32)


def stone_colour(p, n, seed, bands=(), high=0.5, wide=1.0):
    x, y, z = p.T
    ex, ey, ez, who = blocks(x, y, z, seed, high, wide)
    c = np.array(BLOCK)[np.abs(who * 7) % len(BLOCK)]
    c = mix(c, BLOCK[0], 0.75 * step(0.6, 0.9, n[:, 2]))  # from above no joints part them
    c = mix(c, hexes("#8a5b45"), step(0.86, 0.9, luck(who, seed + 1)) * 0.5)
    c = mix(c, hexes("#6e5648"), step(0.52, 0.78, fbm(x, y, z * 0.3, 1.2, 220 + seed)) * 0.5 * (np.abs(n[:, 2]) < 0.6))
    for z0, z1, kind, tone in bands:  # what is left of the paint in a carved band
        on = (z > z0) & (z < z1)
        u = np.where(np.abs(n[:, 1]) > np.abs(n[:, 0]), x, y)
        cut = carving(u, np.clip((z - z0) / (z1 - z0), 0, 1), kind) * on
        c = mix(c, hexes(tone), cut * 0.55 * step(0.25, 0.5, fbm(x, y, z, 1.5, 230 + seed)))
    return mix(c, hexes("#a87a52"), step(0.8, 0.0, z - p[:, 2].min()) * 0.25)


def banded(d, x, y, z, bands, facing):
    for z0, z1, kind, _ in bands:
        v = np.clip((z - z0) / (z1 - z0), 0, 1)
        on = step(z0 - 0.01, z0 + 0.02, z) * step(z1 + 0.01, z1 - 0.02, z)
        u = np.where(facing, x, y)
        d = d - 0.05 * on + 0.045 * carving(u, v, kind) * on
    return d


def wall(name, seed, tris, w=3.12, kind="fret", form="plain"):
    """Three metres of terrace wall."""
    tone = {"fret": "#7d4433", "suns": "#5f6a5c", "wedges": "#7a4a35", "signs": "#6b4238"}[kind]
    bands = [(-0.92, -0.52, kind, tone)] if form != "bare" else []

    def field(x, y, z):
        lean = 0.10 * (z + 2.0) * 0.5
        d = -(y + 0.02) + lean
        d = dressed(d, x, y, z, seed, "y", 0.46, 0.95)
        d = banded(d, x, y, z, bands, True)
        cope = box(x, y, z, 0, 0.30, -0.08, 9, 0.52, 0.21, 0.05)
        k = breaks(seed + 9, 1, 1.1)
        i = np.clip(np.searchsorted(k, x) - 1, 0, len(k) - 2)
        e = np.minimum(x - k[i], k[i + 1] - x)
        cope = cope + 0.07 * step(0.05, 0.0, e) + (luck(i + 70, seed) - 0.5) * 0.09 + (fbm(x, y, z, 2.2, 240 + seed) - 0.5) * 0.10
        if form == "broken":
            cope = np.maximum(cope, 0.5 - np.abs(x - 0.2) * 1.0)
            d = d + 0.5 * step(0.9, 0.3, np.abs(x - 0.2) + np.abs(z + 0.3) * 0.7)
        d = np.minimum(d, cope)
        plinth = box(x, y, z, 0, 0.32, -2.1, 9, 0.52, 0.30, 0.05)
        d = np.minimum(d, dressed(plinth, x, y, z, seed + 2, "y", 5, 1.3))
        if form == "pier":
            for s in (-1.05, 0.0, 1.05):
                d = np.minimum(d, dressed(box(x, y, z, s, 0.15, -1.1, 0.19, 0.32, 1.0, 0.04), x, y, z, seed + 3, "", 0.5, 9))
        if form == "niche":
            hole = np.maximum(np.hypot(np.maximum(np.abs(x) - 0.0, 0), np.maximum(z + 1.0, 0)) - 0.42, -(z + 1.72))
            d = np.maximum(d, -np.maximum(hole, y - 0.42))
            d = np.minimum(d, box(x, y, z, 0, 0.34, -1.35, 0.17, 0.13, 0.36, 0.09))
            d = np.minimum(d, np.sqrt(x ** 2 + (y - 0.30) ** 2 + (z + 0.88) ** 2) - 0.15)
        return smax(d, z - 0.10, 0.03)
    return carve(name, field, (-w / 2, -0.45, -2.35), (w / 2, 0.72, 0.25), lambda p, n: stone_colour(p, n, seed, bands, 0.46, 0.95), tris, ("back", "foot"), 0.022)


def post(name, seed, tris, tall=0.55):
    bands = [(-0.62, -0.22, "signs", "#7d4433")]

    def field(x, y, z):
        s = 0.50 + 0.05 * (-z) * 0.5
        d = box(x, y, z, 0, 0, -1.2, s, s, 1.5, 0.05)
        d = dressed(d, x, y, z, seed, "", 0.5, 9)
        d = banded(d, x, y, z, bands, np.abs(y) > np.abs(x))
        d = np.minimum(d, dressed(box(x, y, z, 0, 0, tall * 0.35, 0.60, 0.60, 0.12, 0.05), x, y, z, seed + 1, "", 9, 9))
        d = np.minimum(d, box(x, y, z, 0, 0, tall * 0.35 + 0.20, 0.45, 0.45, 0.13, 0.05))
        return np.minimum(d, box(x, y, z, 0, 0, -2.2, 0.64, 0.64, 0.3, 0.05))
    return carve(name, field, (-0.8, -0.8, -2.35), (0.8, 0.8, tall + 0.2), lambda p, n: stone_colour(p, n, seed, bands, 0.5, 9), tris, ("foot",), 0.022)


def column(name, seed, h, tris, broken=False, r=0.46):
    bands = [(h * 0.60, h * 0.60 + 0.42, "fret", "#7d4433")]

    def field(x, y, z):
        q, a = np.hypot(x, y), np.arctan2(y, x)
        k = np.floor(z / 0.85)
        drift = (np.random.default_rng(seed).random(64)[(k.astype(int) + 3) % 64] - 0.5) * 0.07
        q = np.hypot(x - drift, y + drift)
        flute = 0.028 * np.abs(np.sin(a * 8)) ** 0.5
        d = q - r * (1.0 - 0.02 * z) - flute + 0.05 + 0.04 * step(0.05, 0.0, np.minimum(z / 0.85 % 1, 1 - z / 0.85 % 1) * 0.85)
        if not broken:
            for z0, z1, kind, _ in bands:
                on = step(z0, z0 + 0.02, z) * step(z1, z1 - 0.02, z)
                d = d - on * (0.05 + flute) + 0.04 * on * carving(a * r, np.clip((z - z0) / (z1 - z0), 0, 1), kind)
            d = np.minimum(d, np.maximum(q - r * (1.05 + 0.45 * step(h - 0.75, h - 0.30, z)), np.abs(z - h + 0.5) - 0.25))
            d = np.minimum(d, box(x, y, z, 0, 0, h - 0.15, 0.74, 0.74, 0.15, 0.04))
        d = np.minimum(d, box(x, y, z, 0, 0, 0.12, 0.70, 0.70, 0.16, 0.05))
        d = np.minimum(d, np.hypot(np.maximum(q - 0.55, 0), np.abs(z - 0.36)) - 0.09)
        d = d + step(0.60, 0.74, fbm(x, y, z, 1.5, 200 + seed)) * 0.13 + (fbm(x, y, z, 3.0, 210 + seed) - 0.5) * 0.06
        top = h - (0.9 * (x * 0.8 + y * 0.4) + (fbm(x, y, 0 * z, 1.6, 9) - 0.5) * 1.0 if broken else 0)
        return smax(d, z - top, 0.04)
    return carve(name, field, (-0.95, -0.95, -0.2), (0.95, 0.95, h + 0.7), lambda p, n: stone_colour(p, n, seed, [] if broken else bands, 0.85, 9), tris, ("foot",), 0.028)


def drum(name, seed, l, tris):
    """A length of column, lying."""
    def field(x, y, z):
        q, a = np.hypot(y, z - 0.34), np.arctan2(z - 0.34, y)
        d = q - 0.46 - 0.028 * np.abs(np.sin(a * 8)) ** 0.5 + 0.05 + 0.04 * step(0.05, 0.0, np.minimum(x / 0.85 % 1, 1 - x / 0.85 % 1) * 0.85)
        d = smax(d, np.abs(x + 0.2 * y) - l / 2 + (fbm(0 * x, y, z, 2.0, seed) - 0.5) * 0.4, 0.05)
        return d + step(0.58, 0.72, fbm(x, y, z, 1.6, 200 + seed)) * 0.12 + (fbm(x, y, z, 3.0, 210 + seed) - 0.5) * 0.05
    return carve(name, field, (-l / 2 - 0.4, -0.7, -0.2), (l / 2 + 0.4, 0.7, 1.0), lambda p, n: stone_colour(np.c_[p[:, 2], p[:, 1], p[:, 0]], n, seed, [], 0.85, 9), tris, ("foot",), 0.025)


def obelisk(name, seed, h, tris):
    bands = [(0.75 + i * 0.62, 1.18 + i * 0.62, ("signs", "suns", "signs", "wedges", "signs", "fret")[i % 6], ("#7d4433", "#5f6a5c")[i % 2]) for i in range(int((h - 2.0) / 0.62))]

    def field(x, y, z):
        s = 0.62 - 0.27 * z / h
        d = np.maximum(np.maximum(np.abs(x), np.abs(y)) - s, (np.maximum(np.abs(x), np.abs(y)) - (h - z) * 0.62) * 0.8)
        d = banded(d, x, y, z, bands, np.abs(y) > np.abs(x))
        d = np.minimum(d, box(x, y, z, 0, 0, 0.2, 0.9, 0.9, 0.24, 0.06))
        d = np.minimum(d, box(x, y, z, 0, 0, 0.5, 0.75, 0.75, 0.14, 0.05))
        return d + step(0.62, 0.76, fbm(x, y, z, 1.3, 200 + seed)) * 0.13 + (fbm(x, y, z, 2.6, 210 + seed) - 0.5) * 0.05
    return carve(name, field, (-1.1, -1.1, -0.2), (1.1, 1.1, h + 0.2), lambda p, n: stone_colour(p, n, seed, bands, 9, 9), tris, ("foot",), 0.026)


def ruin(name, seed, w, h, tris, corner=False):
    """A wall that stands alone, stepped where its stones have gone."""
    bands = [(h * 0.55, h * 0.55 + 0.42, "suns", "#5f6a5c")]

    def field(x, y, z):
        d = box(x, y, z, 0, 0, h / 2 - 0.2, w / 2, 0.42, h / 2 + 0.2, 0.04)
        if corner:
            d = np.minimum(d, box(x, y, z, -w / 2 + 0.42, -w * 0.22, h / 2 - 0.2, 0.42, w * 0.30, h / 2 + 0.2, 0.04))
        d = dressed(d, x, y, z, seed, "xy" if corner else "y", 0.5, 1.0)
        d = banded(d, x, y, z, bands, np.abs(y) > 0.3)
        k, i = np.floor(z / 0.5), np.floor((x - 0.5 * (np.floor(z / 0.5) % 2)) / 0.9)
        left = h * (0.35 + 0.65 * step(w / 2, -w / 2, x if not corner else x + np.maximum(-y, 0) * 0.8)) + (np.random.default_rng(seed).random(97)[((k * 13 + i * 7).astype(int)) % 97] - 0.5) * 0.5
        d = smax(d, np.floor(z / 0.5) * 0.5 + 0.5 - left - 0.25, 0.03)
        return np.minimum(d, dressed(box(x, y, z, 0, 0, 0.1, w / 2 + 0.15, 0.6, 0.2, 0.05), x, y, z, seed + 3, "y", 9, 1.4))
    e = w / 2 + 0.3
    return carve(name, field, (-e, -(w * 0.55 if corner else 0.75), -0.2), (e, 0.75, h + 0.4), lambda p, n: stone_colour(p, n, seed, bands), tris, ("foot",), 0.03)


def rubble(name, seed, tris, n=9, e=1.3):
    r = np.random.default_rng(seed)
    all_ = []
    for i in range(n):
        a, d = r.random() * 6.28, r.random() ** 0.7 * e * 0.72
        s = r.uniform(0.22, 0.5) * (1.2 - d / e * 0.6)
        all_.append((np.cos(a) * d, np.sin(a) * d, s * 0.5 + max(0, 0.5 - d) * 0.6 * (i % 2), s * r.uniform(1, 1.6), s, s * 0.7, r.random() * 3, r.normal() * 0.35, r.normal() * 0.3))

    def field(x, y, z):
        d = np.full(x.shape, 9.0, np.float32)
        for cx, cy, cz, hx, hy, hz, a, b, c in all_:
            u, v = turned(x, y, a, cx, cy)
            u, w = turned(u, z - cz, b)
            v, w = turned(v, w, c)
            d = np.minimum(d, box(u, v, w, 0, 0, 0, hx * 0.6, hy * 0.6, hz * 0.6, 0.06))
        return d + step(0.6, 0.75, fbm(x, y, z, 2.2, 200 + seed)) * 0.09 + (fbm(x, y, z, 3.0, 210 + seed) - 0.5) * 0.06
    return carve(name, field, (-e, -e, -0.15), (e, e, 1.1), lambda p, n: stone_colour(p, n, seed, [], 0.6, 0.8), tris, ("foot",), 0.025)


def pylon(name, seed, tris):
    """One tower of the great gate: 4.4 x 3 m, 8 m high, its front to the camera."""
    bands = [(5.9, 6.5, "suns", "#7d4433"), (1.0, 1.5, "fret", "#7d4433"), (3.5, 4.0, "signs", "#5f6a5c")]

    def field(x, y, z):
        t = z / 8.0
        d = np.maximum(np.abs(x) - (2.2 - 0.50 * t), np.abs(y) - (1.5 - 0.42 * t))
        d = dressed(d, x, y, z, seed, "xy", 0.62, 1.35)
        d = banded(d, x, y, z, bands, np.abs(y) / 1.5 > np.abs(x) / 2.2)
        slot = np.maximum(np.abs(x) - 0.34, np.abs(z - 2.6) - 0.65)
        d = np.maximum(d, -np.maximum(slot, np.abs(y + 1.4) - 0.35))
        d = np.minimum(d, box(x, y, z, 0, 0, 7.45, 2.05, 1.42, 0.16, 0.06))
        d = np.minimum(d, dressed(box(x, y, z, 0, 0, 7.75, 1.80, 1.20, 0.24, 0.06), x, y, z, seed + 1, "xy", 9, 1.1))
        d = np.minimum(d, dressed(box(x, y, z, 0, 0, 0.18, 2.55, 1.85, 0.32, 0.06), x, y, z, seed + 2, "xy", 9, 1.3))
        return smax(d, z - 7.98 + 1.2 * step(0.4, 1.5, x * (1 if seed % 2 else -1) + (noise(x, y, 0 * z, 1.2, 3) - 0.5)), 0.05)
    return carve(name, field, (-2.8, -2.1, -0.2), (2.8, 2.1, 8.2), lambda p, n: stone_colour(p, n, seed, bands, 0.62, 1.35), tris, ("foot",), 0.045)


def lintel(name, seed, l, tris):
    bands = [(-0.35, 0.35, "suns", "#7d4433")]

    def field(x, y, z):
        d = box(x, y, z, 0, 0, 0, l / 2, 0.85, 0.55, 0.05)
        d = dressed(d, x, y, z, seed, "", 9, 2.0)
        d = banded(d, x, y, z, bands, np.abs(y) > 0.6)
        return np.minimum(d, box(x, y, z, 0, 0, 0.68, l / 2 + 0.1, 1.05, 0.16, 0.05))
    return carve(name, field, (-l / 2 - 0.3, -1.25, -0.75), (l / 2 + 0.3, 1.25, 1.0), lambda p, n: stone_colour(p, n, seed, bands, 9, 2.0), tris, (), 0.035)


def hall(name, seed, tris):
    """The temple's front: steps, six pillars, a dark door. 11 m wide, 6 m high."""
    bands = [(4.35, 4.95, "suns", "#7d4433"), (5.3, 5.62, "wedges", "#5f6a5c")]

    def field(x, y, z):
        d = np.full(x.shape, 9.0, np.float32)
        for i in range(4):
            d = np.minimum(d, dressed(box(x, y, z, 0, 0.8, 0.13 + i * 0.26, 5.7 - i * 0.18, 2.5 - i * 0.34, 0.14, 0.04), x, y, z, seed + i, "y", 9, 1.6))
        back = box(x, y, z, 0, 2.5, 2.9, 5.0, 1.1, 2.2, 0.05)
        back = dressed(back, x, y, z, seed + 7, "y", 0.6, 1.2)
        door = np.maximum(np.abs(x) - 0.95 + (z - 1) * 0.05, np.maximum(z - 3.5, -(z - 1.0)))
        back = np.maximum(back, -np.maximum(door, y - 2.4))
        d = np.minimum(d, back)
        for i in range(6):
            cx = (i - 2.5) * 1.72
            q = np.hypot(x - cx, y + 0.0)
            c = q - 0.40 + 0.03 * z / 4 - 0.025 * np.abs(np.sin(np.arctan2(y, x - cx) * 7)) ** 0.5
            c = np.maximum(c, np.abs(z - 2.5) - 1.8)
            if i == 4:
                c = np.maximum(c, z - 2.3 - (x - cx) * 0.8)
            d = np.minimum(d, c)
            if i != 4:
                d = np.minimum(d, box(x, y, z, cx, 0, 4.12, 0.55, 0.55, 0.14, 0.04))
            d = np.minimum(d, box(x, y, z, cx, 0, 1.15, 0.55, 0.55, 0.12, 0.04))
        top = box(x, y, z, 0, 1.55, 4.75, 5.2, 2.05, 0.52, 0.05)
        top = banded(dressed(top, x, y, z, seed + 5, "y", 9, 1.8), x, y, z, bands[:1], y < 0.2)
        roof = banded(dressed(box(x, y, z, 0, 1.6, 5.5, 5.5, 2.3, 0.26, 0.05), x, y, z, seed + 6, "y", 9, 1.5), x, y, z, bands[1:], y < 0)
        up = dressed(box(x, y, z, 0, 2.1, 6.0, 4.4, 1.6, 0.35, 0.05), x, y, z, seed + 8, "xy", 0.5, 1.1)
        gone = 1.25 - np.hypot(x - 4.9, z - 5.6) + (noise(x, y, z, 1.4, 4) - 0.5) * 0.9
        d = np.minimum(d, np.maximum(np.minimum(np.minimum(top, roof), up), gone))
        return d + step(0.62, 0.78, fbm(x, y, z, 1.1, 200)) * 0.12
    return carve(name, field, (-6.1, -2.1, -0.15), (6.1, 3.5, 6.5), lambda p, n: stone_colour(p, n, seed, bands, 0.6, 1.4), tris, ("foot", "back"), 0.05)


def terrace(name, seed, s, h, tris):
    """A square block of masonry with a leaning side; three on each other make a step pyramid."""
    bands = [(h - 0.62, h - 0.24, "wedges", "#7d4433")]

    def field(x, y, z):
        e = s - 0.22 * z
        d = np.maximum(np.abs(x), np.abs(y)) - e
        d = dressed(d, x, y, z, seed, "xy", 0.5, 1.15)
        d = banded(d, x, y, z, bands, np.abs(y) > np.abs(x))
        d = np.minimum(d, dressed(box(x, y, z, 0, 0, h - 0.06, s - 0.22 * h + 0.16, s - 0.22 * h + 0.16, 0.15, 0.04), x, y, z, seed + 1, "xy", 9, 1.3))
        stairs = np.maximum(np.abs(x) - 0.8, -y - (s + 0.95 - np.floor(z / 0.25) * 0.25 * 0.62))
        d = np.minimum(d, np.maximum(stairs, z - h + 0.02))
        return smax(d, z - h - 0.08, 0.03)
    e = s + 1.1
    return carve(name, field, (-e, -e, -0.2), (e, e, h + 0.3), lambda p, n: stone_colour(p, n, seed, bands, 0.5, 1.15), tris, ("foot",), 0.05)


def guardian(name, seed, tris):
    """A seated giant with a bell for a crown, its hands on its knees, its face worn away. 5.4 m."""
    def field(x, y, z):
        a = np.abs(x)
        d = box(x, y, z, 0, 0.35, 0.55, 1.35, 1.35, 0.6, 0.06)
        d = np.minimum(d, box(x, y, z, 0, 0.95, 1.9, 1.25, 0.45, 1.0, 0.06))
        d = np.minimum(d, box(x, y, z, 0, -1.15, 0.12, 1.2, 0.75, 0.22, 0.05))
        body = box(x, y, z, 0, 0.38, 2.15, 0.78 + 0.16 * step(1.6, 3.0, z), 0.42, 1.05, 0.22)
        body = smin(body, capsule(a, y, z, (0.45, 0.2, 1.42), (0.48, -1.0, 1.38), 0.34, 0.30), 0.10)
        body = smin(body, capsule(a, y, z, (0.48, -0.98, 1.25), (0.50, -0.95, 0.35), 0.29, 0.25), 0.08)
        body = smin(body, box(a, y, z, 0.50, -1.18, 0.36, 0.22, 0.42, 0.13, 0.08), 0.05)
        body = smin(body, capsule(a, y, z, (0.98, 0.35, 2.95), (1.02, 0.15, 2.0), 0.27, 0.22), 0.08)
        body = smin(body, capsule(a, y, z, (1.02, 0.15, 2.0), (0.62, -0.75, 1.72), 0.22, 0.17), 0.06)
        body = smin(body, box(a, y, z, 0.56, -0.98, 1.70, 0.19, 0.28, 0.07, 0.05), 0.04)
        d = smin(d, body, 0.05)
        q = np.hypot(x / 0.95, (y - 0.30))
        head = np.sqrt((x / 0.44) ** 2 + ((y - 0.18) / 0.48) ** 2 + ((z - 3.72) / 0.56) ** 2) - 1
        d = smin(d, head * 0.42, 0.06)
        d = np.minimum(d, box(x, y, z, 0, -0.30, 3.70, 0.07, 0.08, 0.17, 0.04))
        d = np.minimum(d, box(a, y, z, 0.18, -0.24, 3.95, 0.16, 0.10, 0.04, 0.03))
        crown = np.maximum(q - (0.42 + 0.52 * np.clip((4.85 - z) / 0.95, 0, 1) ** 2.2), np.abs(z - 4.42) - 0.46)
        d = np.minimum(d, np.maximum(crown, -(np.hypot(x, y - 0.3) - 0.3 + (z - 3.96) * 9)))
        d = np.minimum(d, np.hypot(q - 0.92, z - 3.98) - 0.09)
        d = np.minimum(d, np.sqrt(x ** 2 + (y - 0.3) ** 2 + (z - 5.0) ** 2) - 0.17)
        d = np.minimum(d, box(a, y, z, 0.62, 0.45, 3.35, 0.16, 0.22, 0.62, 0.05))
        disc = np.maximum(np.hypot(x, z - 2.62) - 0.32, np.abs(y + 0.12) - 0.09)
        d = np.minimum(d, disc)
        d = d + 0.035 * step(0.03, 0.0, np.abs((z + 0.1) % 0.92 - 0.02))
        gone = 0.62 - np.sqrt((x - 1.05) ** 2 + (y - 0.2) ** 2 + (z - 2.6) ** 2) + (noise(x, y, z, 2, 6) - 0.5) * 0.4  # an arm is lost
        d = smax(d, gone, 0.05)
        return d + step(0.60, 0.74, fbm(x, y, z, 1.4, 200 + seed)) * 0.09 + (fbm(x, y, z, 2.8, 210 + seed) - 0.5) * 0.06
    return carve(name, field, (-1.6, -2.1, -0.15), (1.6, 1.8, 5.4), lambda p, n: stone_colour(p, n, seed, [], 0.92, 9), tris, ("foot",), 0.03)


def face(name, seed, tris):
    """The head of another, fallen and half in the sand."""
    def field(x, y, z):
        u, w = turned(x, z - 0.55, 0.42)
        v, w = turned(y, w, -0.55)
        d = (np.sqrt((u / 1.0) ** 2 + (v / 1.05) ** 2 + (w / 1.25) ** 2) - 1) * 0.95
        a = np.abs(u)
        d = np.minimum(d, box(u, v, w, 0, -1.05, -0.05, 0.15, 0.20, 0.40, 0.09))
        d = smin(d, box(a, v, w, 0.42, -0.90, 0.42, 0.36, 0.20, 0.09, 0.06), 0.05)
        d = smax(d, -(np.sqrt(((a - 0.42) / 0.26) ** 2 + ((v + 1.0) / 0.3) ** 2 + ((w - 0.18) / 0.15) ** 2) - 1) * 0.15, 0.04)
        d = np.minimum(d, box(a, v, w, 0.42, -0.86, 0.17, 0.20, 0.07, 0.07, 0.06))
        d = smin(d, box(u, v, w, 0, -0.98, -0.62, 0.34, 0.12, 0.07, 0.05), 0.05)
        d = smax(d, -box(u, v, w, 0, -1.12, -0.62, 0.36, 0.12, 0.022, 0.02), 0.02)
        crown = np.maximum(np.hypot(u, v) - 1.28 + 0.35 * np.clip(w - 0.75, 0, 2), np.abs(w - 1.12) - 0.36)
        d = np.minimum(d, crown + 0.04 * (np.abs(np.sin(np.arctan2(v, u) * 9)) < 0.35))
        d = np.minimum(d, box(a, v, w, 1.02, 0.05, 0.0, 0.14, 0.34, 0.75, 0.06))
        d = smax(d, 0.7 - np.sqrt((u - 0.9) ** 2 + (v + 0.2) ** 2 + (w - 1.3) ** 2) + (noise(x, y, z, 2, 3) - 0.5) * 0.4, 0.05)
        return d + step(0.60, 0.74, fbm(x, y, z, 1.3, 200 + seed)) * 0.09 + (fbm(x, y, z, 2.8, 210 + seed) - 0.5) * 0.05
    return carve(name, field, (-2.1, -2.0, -0.15), (2.1, 2.0, 2.6), lambda p, n: stone_colour(p, n, seed, [], 9, 9), tris, ("foot",), 0.028)


# --- bones ---

def bone_colour(p, n, seed=0):
    x, y, z = p.T
    c = mix(hexes("#c0a988"), hexes("#a08565"), fbm(x, y, z, 1.4, 300))
    c = mix(c, hexes("#7d6149"), step(0.55, 0.75, fbm(x, y, z, 3.0, 310)) * 0.6)
    return mix(c, hexes("#8d6a4c"), step(0.7, 0.0, z) * 0.45)


def worn_bone(d, x, y, z):
    return d + (fbm(x, y, z, 3.5, 320) - 0.5) * 0.05 + 0.03 * step(0.06, 0.0, np.abs(noise(x * 0.5, y, z, 2.2, 325) - 0.5))


def ribs(name, tris):
    """Six pairs, half fallen, over a spine: 7 m long."""
    r = np.random.default_rng(3)

    def field(x, y, z):
        d = np.full(x.shape, 9.0, np.float32)
        for i in range(9):  # vertebrae
            cx = (i - 4) * 0.82
            d = np.minimum(d, np.sqrt(((x - cx) / 0.24) ** 2 + (y / 0.27) ** 2 + ((z - 0.20) / 0.25) ** 2) * 0.24 - 0.24)
            d = smin(d, box(x, y, z, cx + 0.05, 0, 0.62, 0.10, 0.07, 0.34, 0.05), 0.06)
        for i in range(6):
            cx = (i - 2.5) * 1.02
            tall = 2.5 * (1 - 0.11 * (i - 2) ** 2 * 0.7)
            for s in (-1, 1):
                if (i, s) in ((4, 1), (1, -1)):
                    continue
                cut = 1.0 if (i, s) not in ((2, 1), (5, -1)) else 0.55
                last = None
                for k in range(8):
                    a = k / 7 * 2.45 * cut
                    p = (cx + 0.20 * np.sin(a) + 0.12 * a * 0.4, s * tall * 0.66 * np.sin(a) ** 0.85 if a > 0 else 0, 0.3 + tall * 0.55 * (1 - np.cos(a)))
                    if last is not None:
                        d = smin(d, capsule(x, y, z, last, p, 0.20 - 0.013 * k, 0.187 - 0.013 * k), 0.03)
                    last = p
        return worn_bone(d, x, y, z)
    return carve(name, field, (-4.0, -2.0, -0.1), (4.0, 2.0, 3.6), bone_colour, tris, ("foot",), 0.042)


def skull(name, tris):
    """Long-jawed and horned, 3 m, its snout to -y."""
    def field(x, y, z):
        a = np.abs(x)
        d = (np.sqrt((x / 0.72) ** 2 + ((y - 0.75) / 0.85) ** 2 + ((z - 0.72) / 0.62) ** 2) - 1) * 0.6
        d = smin(d, box(x, y, z, 0, -0.75, 0.50, 0.42 + 0.14 * np.clip(y + 1.6, 0, 2) * 0.5, 1.15, 0.30 + 0.12 * np.clip(y + 1.6, 0, 2) * 0.5, 0.14), 0.22)
        d = smin(d, capsule(a, y, z, (0.46, 0.15, 0.98), (0.30, -1.0, 0.72), 0.15, 0.10), 0.08)
        d = smax(d, -(np.sqrt(((a - 0.60) / 0.27) ** 2 + ((y - 0.22) / 0.30) ** 2 + ((z - 0.72) / 0.22) ** 2) - 1) * 0.24, 0.05)
        d = smax(d, -(np.sqrt(((a - 0.17) / 0.10) ** 2 + ((y + 1.62) / 0.25) ** 2 + ((z - 0.74) / 0.14) ** 2) - 1) * 0.1, 0.04)
        d = smax(d, -(np.sqrt(((a - 0.52) / 0.2) ** 2 + ((y + 0.35) / 0.42) ** 2 + ((z - 0.50) / 0.11) ** 2) - 1) * 0.12, 0.04)
        last = (0.55, 0.85, 1.1)
        for k, p in enumerate([(1.05, 1.0, 1.35), (1.45, 0.75, 1.55), (1.68, 0.30, 1.55), (1.72, -0.15, 1.38), (1.62, -0.5, 1.2)]):
            d = smin(d, capsule(a, y, z, last, p, 0.22 - 0.036 * k, 0.19 - 0.036 * k), 0.05)
            last = p
        for k in range(6):
            d = np.minimum(d, capsule(a, y, z, (0.36, -1.7 + k * 0.27, 0.30), (0.38, -1.7 + k * 0.27, 0.02), 0.075, 0.02))
        return worn_bone(d, x, y, z)
    return carve(name, field, (-2.0, -2.1, -0.1), (2.0, 1.8, 2.0), bone_colour, tris, ("foot",), 0.032)


def spine(name, tris):
    def field(x, y, z):
        d = np.full(x.shape, 9.0, np.float32)
        for i in range(8):
            cx, cy, s = (i - 3.5) * 0.62, 0.30 * np.sin(i * 0.7), 1.0 - 0.09 * i
            d = np.minimum(d, (np.sqrt(((x - cx) / 0.28) ** 2 + ((y - cy) / 0.30) ** 2 + ((z - 0.16 * s) / 0.28) ** 2) - s) * 0.28)
            d = smin(d, capsule(x, y, z, (cx, cy, 0.2), (cx + 0.16, cy, 0.2 + 0.52 * s), 0.08, 0.05), 0.04)
            for t in (-1, 1):
                d = smin(d, capsule(x, y, z, (cx, cy, 0.18), (cx + 0.08, cy + t * 0.55 * s, 0.16), 0.08, 0.05), 0.04)
        return worn_bone(d, x, y, z)
    return carve(name, field, (-2.7, -1.1, -0.1), (2.7, 1.1, 1.0), bone_colour, tris, ("foot",), 0.028)


def tusk(name, tris):
    def field(x, y, z):
        d, last = np.full(x.shape, 9.0, np.float32), (-1.3, 0, -0.1)
        for k, p in enumerate([(-1.0, 0.0, 0.7), (-0.45, 0.05, 1.35), (0.3, 0.1, 1.7), (1.05, 0.1, 1.68), (1.6, 0.05, 1.35)]):
            d = smin(d, capsule(x, y, z, last, p, 0.27 - 0.045 * k, 0.225 - 0.045 * k), 0.03)
            last = p
        return worn_bone(d, x, y, z)
    return carve(name, field, (-1.8, -0.5, -0.1), (1.9, 0.6, 2.1), bone_colour, tris, ("foot",), 0.026)


SETS = {
    "mesa_walls": (lambda: [wall("twall_plain", 1, 620, kind="fret"), wall("twall_suns", 2, 620, kind="suns"), wall("twall_pier", 3, 760, kind="wedges", form="pier"), wall("twall_niche", 4, 760, kind="signs", form="niche"),
        wall("twall_broken", 5, 700, kind="fret", form="broken"), wall("twall_bare", 6, 560, form="bare"), wall("twall_short", 7, 300, 1.12, kind="fret"), post("tpost", 8, 460),
        column("column", 1, 4.6, 900), column("column_broken", 2, 2.3, 620, True), drum("drum_a", 3, 1.7, 420), drum("drum_b", 4, 0.9, 320), rubble("rubble_a", 5, 620), rubble("rubble_b", 6, 480, 6, 1.0)]),
    "mesa_temple": (lambda: [ruin("ruin_a", 1, 4.2, 2.7, 1100), ruin("ruin_b", 2, 3.0, 2.0, 800), ruin("ruin_corner", 3, 3.6, 2.6, 1300, True), obelisk("obelisk", 4, 5.6, 1000),
        pylon("pylon_a", 5, 1900), pylon("pylon_b", 6, 1900), lintel("lintel", 7, 6.6, 800), hall("hall", 8, 4600), terrace("terrace", 9, 3.0, 1.9, 1900), guardian("guardian", 10, 2600), face("face", 11, 1500)]),
    "mesa_bones": (lambda: [ribs("ribs", 2600), skull("skull", 1700), spine("spine", 1000), tusk("tusk", 420)]),
}
if __name__ == "__main__":
    for n in sys.argv[1:] or SETS:
        S.begin()
        S.finish(n, SETS[n](), 1024 if n == "mesa_bones" else 2048, "#e2c9a2" if n != "mesa_bones" else "#e0d2b4")
