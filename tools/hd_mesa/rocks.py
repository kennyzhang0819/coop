"""The mesa's own rock: beds of sandstone, worn. python3.13 tools/hd_mesa/rocks.py [cliffs stones ...]
cliff_* and ledge_* have their face to the camera (-y). A ledge hangs from z = 0, its top, 2 m down; a cliff stands on z = 0."""
import sys

import numpy as np

import sculpt as S
from sculpt import bed_colour, box, capsule, carve, fbm, jut, noise, smax, smin, step


def cliff(name, seed, w, h, tris, deep=2.9, lean=0.06, zero=0.0, foot=-0.35, steps=0.62, under=0.35, fine=None):
    """Ledges step back as they rise, so that a camera from above sees their tops. `zero`: the height its beds are read at."""
    r = np.random.default_rng(seed)
    backs = np.cumsum(r.uniform(0.0, 1.0, len(S.BEDS)) * (np.array([b[2] for b in S.BEDS]) < 0.3) * steps)

    def field(x, y, z):
        k, _, _, _ = S.bed_of(x, y, z + zero)
        k0 = int(np.searchsorted(S._LOW, zero) - 1)
        k1 = int(np.searchsorted(S._LOW, zero + h) - 1)
        whole = max(backs[max(k1, 0)] - backs[max(k0, 0)], 1e-3)  # never so far back that a thin fin is left on top
        face = np.clip((backs[k] - backs[max(k0, 0)]) / whole, 0, 1) * min(steps * h * 0.45, 1.0) + lean * np.maximum(z, 0)
        face = face + (fbm(x + seed * 9, 0 * y, z * 0.12, 0.55, 70 + seed) - 0.5) * 1.1
        face = face + 0.75 * (np.abs(x) / (w / 2 + 0.25)) ** 6 + under * step(0.75, 0.1, z - foot * 0.2)
        d = face - y
        top = z - h - (fbm(x + seed, y, 0, 0.9, 80 + seed) - 0.5) * 0.35 + 0.55 * np.maximum(y - 1.0, 0) + 0.9 * step(0.62, 1.05, np.abs(x) / (w / 2)) * step(0.4, 1.3, y)
        return smax(d * 0.9 - jut(x, y, z + zero, seed), top, 0.10) + 0 * box(x, y, z, 0, 0, 0, 1, 1, 1)

    def colour(p, n):
        return bed_colour(p + np.array([0, 0, zero]), n, seed)
    return carve(name, field, (-w / 2 - 0.3, -1.0, foot), (w / 2 + 0.3, deep, h + 0.5), colour, tris, ("back", "foot"), fine)


CAP = next(b[1] for b in S.BEDS if b[2] > 0.7 and b[1] - b[0] > 1.1 and b[1] > 2)  # the top of a massive bed


def ledge(name, seed, tris, w=3.7, broken=0.0):
    """The edge of high ground: a hard cap over a worn foot. Its top is level with the ground behind it."""
    def field(x, y, z):
        run = (noise(x + seed * 5, 0 * y, 0 * z, 0.8, 90 + seed) - 0.5) * 0.24
        cap = step(-0.72, -0.55, z)  # overhangs what is below
        face = 0.02 + run - 0.14 * cap + 0.10 * step(-0.5, -1.2, z) * step(-2.1, -1.4, z) - 0.10 * step(-1.7, -2.05, z)
        if broken:
            face = face + broken * step(0.55, 0.75, noise(x + seed, 0 * y, z * 0.8, 1.1, 95 + seed)) * step(-0.1, -0.5, -np.abs(z + 0.3))
        d = (face - y) * 0.95 - jut(x, y, z * 0.8 + CAP - 0.06, seed, 0.7)
        t = z + 0.03 - (fbm(x, y, 0, 1.6, 97 + seed) - 0.5) * 0.10
        return smax(d, t, 0.07)
    return carve(name, field, (-w / 2, -0.75, -2.35), (w / 2, 0.75, 0.25), lambda p, n: bed_colour(p + np.array([0, 0, CAP - 0.06]), n, seed), tris, ("back", "foot"))


def loose(name, seed, size, tris, flat=0.7, parts=1):
    """A block that has fallen: cut by planes, its beds at a slant."""
    r = np.random.default_rng(seed)
    cuts = []
    for p in range(parts):
        a, d = r.random() * 6.28, 0.0 if p == 0 else 0.62
        k = 1.0 if p == 0 else r.uniform(0.45, 0.75)
        n = r.normal(size=(9, 3)) * [1, 1, 0.8]
        n /= np.linalg.norm(n, axis=1)[:, None]
        cuts.append((np.array([np.cos(a) * d, np.sin(a) * d, flat * 0.28 * k]) * size, n, r.uniform(0.78, 1.0, 9) * size * 0.62 * k))
    tilt = r.normal(size=2) * 0.35

    def field(x, y, z):
        out = None
        for at, n, l in cuts:
            q = [(x - at[0]), (y - at[1]), (z - at[2]) / flat]
            d = np.full(x.shape, -9.0, np.float32)
            for m, e in zip(n, l):
                d = smax(d, q[0] * m[0] + q[1] * m[1] + q[2] * m[2] - e, 0.05)
            d = smax(d, np.sqrt(q[0] ** 2 + q[1] ** 2 + q[2] ** 2) - l.max() * 1.32, 0.05)
            out = d if out is None else smin(out, d, 0.03)
        zz = z + x * tilt[0] + y * tilt[1] + seed
        return out * 0.8 - jut(x + seed * 2, y, zz % 6, seed, 0.15)
    e = size * 1.25
    return carve(name, field, (-e, -e, -0.25 * size), (e, e, size * max(1.1, flat * 1.35)), lambda p, n: bed_colour(np.c_[p[:, 0], p[:, 1], (p[:, 2] + p[:, 0] * tilt[0] + p[:, 1] * tilt[1] + seed) % 6], n, seed), tris, ("foot",), 0.022)


def hoodoo(name, seed, h, r0, tris, hat=1.0):
    """A pillar the wind has left, a hard cap on its head."""
    r = np.random.default_rng(seed)
    bend = r.normal(size=2) * 0.12

    def field(x, y, z):
        t = np.clip(z / h, 0, 1)
        rad = r0 * (1.25 - 0.85 * t + 0.5 * step(0.35, 0.0, t)) + hat * r0 * 0.75 * step(0.74, 0.80, t) * step(1.02, 0.93, t)
        q = np.hypot(x - bend[0] * z, (y - bend[1] * z) * 1.1)
        q = q * (1 + 0.16 * np.sin(np.arctan2(y, x) * 3 + seed))
        return smax((q - rad) * 0.8 - jut(x, y, z, seed, 0.85), z - h, 0.12)
    e = r0 * 2.4 + 0.4
    return carve(name, field, (-e, -e, -0.3), (e, e, h + 0.4), lambda p, n: bed_colour(p, n, seed), tris, ("foot",))


def arch(name, seed, span, h, thick, tris):
    def field(x, y, z):
        a = np.clip(np.arctan2(z * span / 2 / h, x), 0, np.pi)
        cx, cz = np.cos(a) * span / 2, np.sin(a) * h
        k = thick * (1.0 + 0.55 * np.abs(np.cos(a)) ** 3 - 0.12 * np.sin(a))
        d = np.hypot(np.hypot(x - cx, (y - 0.25 * np.sin(x)) * 1.0), z - cz) - k
        for s in (-1, 1):  # feet spread
            d = smin(d, np.hypot(x - s * (span / 2 + 0.25), y) * 0.85 - thick * 1.7 + np.maximum(z, 0) * 0.62, 0.4)
        return d * 0.85 - jut(x, y, z, seed, 0.72)
    e = span / 2 + thick * 2.6
    return carve(name, field, (-e, -thick * 2.4, -0.3), (e, thick * 2.4, h + thick * 1.8), lambda p, n: bed_colour(p, n, seed), tris, ("foot",), 0.036)


def butte(name, seed, rx, ry, h, tris):
    """A small table mountain, to stand alone or crown a height."""
    def field(x, y, z):
        q = (np.hypot(x / rx, y / ry) - 1) * min(rx, ry)
        q = q + (fbm(x, y, z * 0.1, 0.5, 70 + seed) - 0.5) * 2.0
        k, _, _, _ = S.bed_of(x, y, z)
        skirt = 0.95 * step(0.42, 0.0, z / h)
        return smax((q + z * 0.16 - skirt) * 0.85 - jut(x, y, z, seed, 1.0), z - h - (fbm(x, y, 0, 0.8, 5) - 0.5) * 0.4, 0.1)
    return carve(name, field, (-rx - 1.5, -ry - 1.5, -0.3), (rx + 1.5, ry + 1.5, h + 0.4), lambda p, n: bed_colour(p, n, seed), tris, ("foot",), 0.05)


def chasm(name, seed, tris, w=3.8, h=11.0):
    """A canyon's wall, hung from z = 0 down."""
    return _hung(cliff(name, seed, w, h, tris, deep=2.2, lean=0.03, zero=-h, foot=0.0, steps=0.10, under=0.0, fine=0.045), h)


def _hung(pair, h):
    for o in pair:
        o.data.transform(S.kit.Matrix.Translation((0, 0, -h)))
    return pair


SETS = {
    "cliffs": lambda: [
        cliff("cliff_a", 1, 3.6, 3.0, 640), cliff("cliff_b", 2, 3.6, 3.6, 700), cliff("cliff_c", 3, 3.8, 2.3, 560), cliff("cliff_d", 4, 3.4, 4.3, 780), cliff("cliff_e", 5, 4.2, 3.2, 700),
        cliff("cliff_tall_a", 6, 4.8, 6.0, 1150, 3.3), cliff("cliff_tall_b", 7, 4.6, 7.2, 1250, 3.3),
        chasm("chasm_a", 8, 950), chasm("chasm_b", 9, 950), chasm("chasm_c", 10, 950)],
    "ledges": lambda: [ledge("ledge_a", 1, 700), ledge("ledge_b", 2, 700), ledge("ledge_c", 3, 700, broken=0.3), ledge("ledge_d", 4, 700), ledge("ledge_e", 5, 700, broken=0.35), ledge("ledge_short", 6, 360, 1.7),
        loose("knuckle_a", 31, 1.0, 420, 1.5), loose("knuckle_b", 32, 1.0, 420, 1.35, 2)],
    "stones": lambda: [
        loose("boulder_a", 11, 1.0, 252, 0.75), loose("boulder_b", 12, 1.0, 276, 0.9, 2), loose("boulder_c", 13, 1.0, 228, 0.55), loose("boulder_d", 14, 1.0, 288, 0.7, 3), loose("slab_a", 15, 1.2, 300, 0.46), loose("slab_b", 16, 1.2, 340, 0.5, 2),
        hoodoo("hoodoo_a", 1, 4.6, 0.62, 1000), hoodoo("hoodoo_b", 2, 3.4, 0.52, 850), hoodoo("hoodoo_c", 3, 5.8, 0.8, 1200, 0.8),
        arch("arch_a", 4, 5.0, 3.9, 0.62, 1900), arch("arch_b", 5, 7.6, 5.4, 0.85, 2400), butte("butte_a", 6, 3.2, 2.6, 5.4, 2200), butte("butte_b", 7, 2.3, 2.6, 4.0, 1700)],
}
if __name__ == "__main__":
    for n in sys.argv[1:] or SETS:
        S.begin()
        S.finish(n, SETS[n]())
