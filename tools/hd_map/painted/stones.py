"""Rock and turf of the painted moor: python3.13 tools/hd_map/painted/stones.py [rocks|turf]. block_* step down from high ground
over the gap before it (top edge at y = 0, foot 1.6 m before it, 2 m high); wall_* rise behind; bank_* hold the water back, their
top at 1.6; lip_* is turf that hangs over an edge at z = 0."""
import math
import random
import sys

import brush
from brush import ROCK, TURF, plain, sculpt, worn
from sculpt import Vector, bmesh, hewn


def chunks(seed, w, h, rows, lean, deep=1.3, out=None):
    """A few great blocks, no two alike, in rows that step back."""
    r = random.Random(seed)
    bm = bmesh.new()
    out = lean if out is None else out
    z = -0.25
    for i, t in enumerate(rows):
        t = t * h / sum(rows) + (0.25 if i == 0 else 0)
        n = r.choice((2, 2, 3)) if w > 2 else 1
        cuts = sorted([0, 1] + [(j + r.uniform(-0.22, 0.22)) / n for j in range(1, n)])
        for a, b in zip(cuts, cuts[1:]):
            l = (b - a) * w
            k = i / max(1, len(rows) - 1)
            front = lean * k - out + r.uniform(-0.16, 0.16)
            top = z + t + (r.uniform(-0.18, 0.12) if i < len(rows) - 1 else r.uniform(-0.07, 0.0))
            hewn(bm, r, ((a + b) / 2 * w - w / 2, front + deep / 2, (z + top) / 2), (l * 1.05, deep, (top - z) * 1.04), r.gauss(0, 0.10), 0.05, 0.75, 0.13)
        z += t
    return bm


def round_stone(seed, flat=0.75, long=1.0):
    r = random.Random(seed)
    bm = bmesh.new()
    hewn(bm, r, (0, 0, flat * 0.34), (1.35 * long, 1.15, flat), r.random(), 0.08, 1.0, 0.17)
    hewn(bm, r, (0.62 * long, -0.28, 0.13), (0.62, 0.55, 0.42), r.random() * 3, 0.15, 1.0, 0.18)
    return bm


def lip(seed, w=2.3):
    """Tongues of turf over an edge, in two rows."""
    r = random.Random(seed)
    bm = bmesh.new()
    for row, (y, drop, n) in enumerate(((0.0, 0.80, 5), (-0.06, 0.42, 6))):
        for i in range(n):
            x = -w / 2 + (i + 0.5 + r.uniform(-0.3, 0.3)) * w / n
            l = drop * r.uniform(0.45, 1.25)
            s = w / n * r.uniform(0.60, 0.92)
            f = r.uniform(0.0, 0.24)
            pts = []
            for py, pz, k, th in ((0.80, -0.16, 0.9, 0.08), (0.24, 0.02, 1.0, 0.11), (-0.06 - f, 0.0, 0.96, 0.13), (-0.20 - f, -l * 0.45, 0.80, 0.11), (-0.21 - f, -l, 0.24, 0.06)):
                pts.append((py + y, pz, k * s, th))
            for a, b in zip(pts, pts[1:]):
                hullpts = []
                for py, pz, k, th in (a, b):
                    for q in range(8):
                        o = q * math.pi / 4
                        hullpts.append(Vector((x + math.cos(o) * k, py + math.sin(o) * th * (0.3 if pz > 0 else 1), pz + math.sin(o) * th * (1 if pz >= 0 else 0.35))))
                sculpt.hull(bm, hullpts)
    return bm


def rocks():
    R = random.Random(2)
    made = [(f"block_{n}", chunks(s, 2.7, 1.98, rows, 1.45), 430, worn, 0.05) for n, s, rows in zip("abcde", (1, 2, 3, 4, 5), ((1.1, 0.9), (0.8, 1.2), (0.7, 0.6, 0.7), (1.3, 0.7), (0.9, 0.5, 0.6)))]
    made += [(f"wall_{n}", chunks(s, 3.6, h, rows, 0.7, 1.9), 560, worn, 0.06) for n, s, h, rows in (("a", 11, 3.0, (1.2, 1, 0.8)), ("b", 12, 3.8, (1.3, 1.1, 1)), ("c", 13, 2.4, (1.2, 1)), ("d", 14, 5.4, (1.5, 1.3, 1.1, 1)))]
    made += [(f"bank_{n}", chunks(s, 2.5, 1.58, (1,), 0.3, 1.0), 260, worn, 0.05) for n, s in zip("abc", (21, 22, 23))]
    made += [("stone_a", round_stone(31), 170, worn), ("stone_b", round_stone(32, 1.0), 180, worn), ("stone_c", round_stone(33, 0.5, 1.4), 170, worn)]
    sculpt.bake("rocks", made, ROCK, 2048, 8, 0.16)


def turf():
    sculpt.bake("turf", [(f"lip_{n}", lip(s), 420, plain, 0.03) for n, s in zip("abc", (1, 2, 3))], TURF, 1024, 8, 0.10)


for s in sys.argv[1:] or ("rocks", "turf"):
    sculpt.begin()
    globals()[s]()
