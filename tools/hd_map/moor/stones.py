"""Rock of the moor: python3.13 tools/hd_map/moor/stones.py. step_* are the cliffs between low and high ground, 2 m; cliff_* what
rises behind; bank_* the edge of water, their top at z = 0; menhir_* stood up by people."""
import math
import random

import sculpt
from sculpt import bmesh, hewn, slate, smooth_stone, STONE


def beds(seed, w, h, deep, low=-0.4, lean=0.35, out=0.0, top_even=0.06, thin=(0.22, 0.6)):
    """Beds of slate, each a row of slabs that stick out by themselves; they step back as they rise."""
    r = random.Random(seed)
    bm = bmesh.new()
    z = low
    while z < h - 0.12:
        t = min(r.uniform(*thin), h - z)
        k = max(0, z / h)
        x = -w / 2 - r.uniform(0, 0.4)
        row = r.uniform(-0.10, 0.10)
        while x < w / 2:
            l = r.uniform(0.6, 1.7)
            edge = min(1, abs((x + l / 2) / (w / 2))) ** 3
            back = lean * k + 0.35 * edge + row + r.uniform(-0.13, 0.13) - out
            last = z + t > h - 0.15
            top = t * (1.12 if not last else 1.0 + r.uniform(-1, 1) * top_even)
            d = deep * (1.0 if not last else r.uniform(0.35, 1.0))
            if last and r.random() < 0.28:  # broken off
                x += l * 0.9
                continue
            hewn(bm, r, (x + l / 2, back + d / 2, z + top / 2), (l * 1.16, d, top), r.gauss(0, 0.09 if not last else 0.22), 0.035 if not last else 0.09, 0.4 if not last else 0.9, 0.10 if not last else 0.2)
            x += l * 0.9
        z += t * 0.92
    for i in range(3):
        s = r.uniform(0.25, 0.5)
        hewn(bm, r, (r.uniform(-w / 2 + 0.3, w / 2 - 0.3), r.uniform(-0.12, 0.1) - out, s * 0.15), (s * 1.5, s, s * 0.8), r.random() * 6, 0.3)
    return bm


def boulder(seed, flat=0.7, long=1.0):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(4):
        a, d = r.random() * 6.28, (0 if i == 0 else 0.40)
        s = 1.4 if i == 0 else r.uniform(0.55, 0.95)
        hewn(bm, r, (math.cos(a) * d * long, math.sin(a) * d, s * flat * 0.3), (s * long, s * 0.85, s * flat), r.random() * (6 if long == 1 else 0.4), 0.18)
    return bm


def menhir(seed, h, w, lean=0.05):
    r = random.Random(seed)
    bm = bmesh.new()
    pts = []
    for z, k in ((-0.4, 1.05), (h * 0.35, 1.0), (h * 0.8, 0.8), (h, 0.42)):
        for i in range(7):
            a = i * 0.8976 + r.uniform(-0.2, 0.2)
            pts.append((math.cos(a) * w * k * r.uniform(0.85, 1.05) + z * lean, math.sin(a) * w * 0.55 * k * r.uniform(0.85, 1.05), z + (r.uniform(-0.25, 0.2) if z == h else 0)))
    sculpt.hull(bm, pts)
    for i in range(3):
        a = i * 2.1 + r.random()
        hewn(bm, r, (math.cos(a) * w * 0.9, math.sin(a) * w * 0.65, 0.02), (0.5, 0.4, 0.3), a, 0.3)
    return bm


def dolmen():
    r = random.Random(4)
    bm = bmesh.new()
    for x, y, h in ((-1.1, 0, 1.7), (1.05, 0.1, 1.6), (0.1, 0.9, 1.65)):
        hewn(bm, r, (x, y, h / 2 - 0.2), (0.55, 0.9, h + 0.4), r.uniform(-0.3, 0.3), 0.06, 0.5, 0.12)
    hewn(bm, r, (0, 0.3, 1.85), (3.3, 2.1, 0.55), 0.08, 0.05, 0.7, 0.14)
    return bm


def vent():  # a mound of slate round a hole
    r = random.Random(5)
    bm = bmesh.new()
    for ring, (d, z, n, s) in enumerate(((1.12, 0.10, 11, 0.62), (0.94, 0.42, 9, 0.56), (0.80, 0.70, 8, 0.44))):
        for i in range(n):
            a = 6.283 * (i + 0.5 * ring) / n + r.uniform(-0.1, 0.1)
            hewn(bm, r, (math.cos(a) * d, math.sin(a) * d, z), (s, s * 1.25, 0.46 + 0.2 * r.random()), a, 0.14, 0.6, 0.12)
    return bm


def main():
    sculpt.begin()
    made = [(f"step_{n}", beds(s, 3.0, 2.0, 1.0, lean=0.30, out=0.10, thin=(0.2, 0.55)), 520, slate) for n, s in zip("abcdef", (3, 8, 14, 23, 31, 47))]
    # they step down over all of a gap: their top edge at y = 0, their foot 1.6 m before it
    made += [(f"ledge_{n}", beds(s, 3.0, 1.97, 1.5, low=-0.15, lean=1.6, out=1.6, thin=(0.2, 0.42), top_even=0.02), 620, slate) for n, s in zip("abcde", (71, 72, 73, 74, 75))]
    made += [("cliff_a", beds(5, 3.8, 3.0, 1.8), 800, slate), ("cliff_b", beds(6, 3.6, 3.6, 1.8), 850, slate), ("cliff_c", beds(7, 4.2, 2.5, 1.9), 760, slate), ("cliff_d", beds(12, 3.2, 4.2, 1.8, thin=(0.3, 0.9)), 900, slate),
             ("cliff_tall", beds(33, 4.6, 5.8, 2.2, thin=(0.35, 1.0), lean=0.6), 1200, slate, 0.045)]
    made += [(f"bank_{n}", beds(s, 2.8, 1.75, 1.0, low=-0.2, lean=0.45, out=0.05, thin=(0.22, 0.5)), 420, slate) for n, s in zip("abc", (61, 62, 63))]
    made += [("boulder_a", boulder(4), 300, slate), ("boulder_b", boulder(5, 0.9), 300, slate), ("boulder_c", boulder(9, 0.5, 1.5), 300, slate), ("slab", boulder(17, 0.28, 1.6), 240, slate),
             ("menhir_a", menhir(1, 3.0, 0.62), 380, smooth_stone), ("menhir_b", menhir(2, 2.4, 0.75, -0.08), 360, smooth_stone), ("menhir_c", menhir(3, 3.6, 0.55, 0.12), 400, smooth_stone), ("dolmen", dolmen(), 700, smooth_stone), ("vent", vent(), 700, slate)]
    sculpt.bake("rocks", made, STONE)


main()
