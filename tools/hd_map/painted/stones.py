"""Rock and turf of the painted moor: python3.13 tools/hd_map/painted/stones.py [rocks|stones|turf]. block_* step down from high ground
over the gap before it (top edge at y = 0, foot 1.6 m before it, 2 m high); wall_* rise behind; bank_* hold the water back, their
top at 1.6; lip_* is turf that hangs over an edge at z = 0."""
import math
import random
import sys

import brush
from brush import ROCK, TURF, plain, sculpt, worn
from sculpt import Vector, bmesh, hewn


def chunks(seed, w, h, rows, lean, deep=1.3, n=None):
    """One to three great blocks, no two as wide, some leaning, in rows that step back."""
    r = random.Random(seed)
    bm = bmesh.new()
    z = -0.25
    for i, t in enumerate(rows):
        t = t * h / sum(rows) + (0.25 if i == 0 else 0)
        m = n or r.choice((1, 2, 2))
        cuts = sorted([0, 1] + [(j + r.uniform(-0.24, 0.24)) / m for j in range(1, m)])
        for a, b in zip(cuts, cuts[1:]):
            l = (b - a) * w
            k = i / max(1, len(rows) - 1)
            front = lean * k - lean + r.uniform(-0.16, 0.04)
            top = z + t + (r.uniform(-0.20, 0.10) if i < len(rows) - 1 else r.uniform(-0.12, 0.05))
            hewn(bm, r, ((a + b) / 2 * w - w / 2, front + deep / 2, (z + top) / 2), (l * 1.06, deep, (top - z) * 1.04), r.gauss(0, 0.13), 0.09, 0.7, 0.13)
        z += t
    sculpt.hull(bm, [Vector((x * w * 0.47, y, q)) for x in (-1, 1) for y, q in ((0.30 - lean * 0.2, -0.2), (deep, -0.2), (0.35, h - 0.30), (deep, h - 0.22))])  # so that no gap is a hole
    return bm


def scree(seed, n):
    """Stones that fell, the great ones by the cliff (y > 0), the small ones far."""
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        k = i / (n - 1)
        s = 0.95 - 0.68 * k
        hewn(bm, r, (r.uniform(-1.0, 1.0) * (0.5 + 0.6 * k), 0.45 - 1.25 * k, s * 0.20), (s * 1.15, s, s * 0.8), r.random() * 3, 0.25, 0.9, 0.17)
    return bm


def round_stone(seed, flat=0.75, long=1.0):
    r = random.Random(seed)
    bm = bmesh.new()
    hewn(bm, r, (0, 0, flat * 0.34), (1.35 * long, 1.15, flat), r.random(), 0.08, 1.0, 0.17)
    hewn(bm, r, (0.62 * long, -0.28, 0.13), (0.62, 0.55, 0.42), r.random() * 3, 0.15, 1.0, 0.18)
    return bm


def lip(seed, w=2.3):
    """The torn edge of the meadow: blades in tufts that hang over, each tuft with its longest in the middle."""
    r = random.Random(seed)
    bm = bmesh.new()
    x = -w / 2 - 0.05
    while x < w / 2:
        wide = r.uniform(0.28, 0.62)
        long = r.uniform(0.22, 0.85)
        out = r.uniform(0.02, 0.26)
        n = max(3, int(wide / 0.085))
        for i in range(n):
            u = (i + 0.5) / n * 2 - 1
            l = long * (1 - 0.65 * u * u) * r.uniform(0.75, 1.1)
            bx, side, s = x + wide * (u + 1) / 2, u * 0.16 + r.uniform(-0.05, 0.05), r.uniform(0.075, 0.115)
            b0 = r.uniform(0.28, 0.62)
            f = out * (1 - 0.5 * u * u)
            path = ((b0, -0.07, 0.35, -0.5), (0.14, 0.03, 1.0, 0), (-0.06 - f, 0.0, 1.0, 0.3), (-0.17 - f, -l * 0.45, 0.72, 0.7), (-0.18 - f, -l, 0.12, 1.0))
            for p, q in zip(path, path[1:]):
                pts = []
                for py, pz, k, d in (p, q):
                    for cx, cz in ((-1, 0), (1, 0), (0, 0.045), (0, -0.03)):
                        pts.append(Vector((bx + side * d + cx * s * k, py - cz * (pz < -0.02), pz + cz * (pz >= -0.02))))
                sculpt.hull(bm, pts)
        x += wide + r.uniform(0.10, 0.75)  # bare rock between the tufts
    return bm


def rocks():
    brush.HIGH = [0.1, 1.5]  # cool and dark at the foot
    made = [(f"block_{n}", chunks(s, w, 2.06, rows, 1.35, 1.35, m), 430, worn, 0.05) for n, s, w, rows, m in (("a", 1, 2.6, (1,), 1), ("b", 2, 3.0, (1.3, 0.8), 2), ("c", 3, 2.8, (1,), 2), ("d", 4, 2.5, (0.9, 1.3), 1), ("e", 5, 3.1, (1,), 3))]
    made += [(f"wall_{n}", chunks(s, 3.6, h, rows, 0.7, 1.9), 560, worn, 0.06) for n, s, h, rows in (("a", 11, 3.0, (1.5, 1)), ("b", 12, 3.8, (1.6, 1.2)), ("c", 13, 2.4, (1,)), ("d", 14, 5.4, (1.9, 1.5, 1.1)))]
    made += [(f"bank_{n}", chunks(s, 2.5, 1.58, (1,), 0.3, 1.0), 260, worn, 0.05) for n, s in zip("abc", (21, 22, 23))]
    sculpt.bake("rocks", made, ROCK, 2048, 8, 0.16)


def stones():
    brush.HIGH = []
    made = [("stone_a", round_stone(31), 170, worn), ("stone_b", round_stone(32, 1.0), 180, worn), ("stone_c", round_stone(33, 0.5, 1.4), 170, worn)]
    made += [("scree_a", scree(41, 8), 420, worn, 0.035), ("scree_b", scree(42, 6), 340, worn, 0.035), ("scree_c", scree(43, 10), 480, worn, 0.035)]
    sculpt.bake("stones", made, ROCK, 1024, 8, 0.12)


def turf():
    brush.HIGH = []
    sculpt.SOFT = 2
    sculpt.bake("turf", [(f"lip_{n}", lip(s), 560, plain, 0.024) for n, s in zip("abcd", (1, 2, 3, 4))], TURF, 1024, 8, 0.06)


if __name__ == "__main__":
    for s in sys.argv[1:] or ("rocks", "stones", "turf"):
        sculpt.begin()
        globals()[s]()
