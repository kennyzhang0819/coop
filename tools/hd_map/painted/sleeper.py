"""The last of the old road's builders, asleep by the moor's crossroads with his lamp still lit, and what travellers left at his feet:
python3.13 tools/hd_map/painted/sleeper.py [sleeper|lit|wares]. He looks to -y, his feet reach to y = -2.9, he is 4.7 m high."""
import math
import random
import sys

import brush
from brush import HEWN, WOOD, plain, sculpt, worn
from sculpt import Vector, bmesh, hewn, hull, limb

LAMP = Vector((0, -1.30, 1.18))


def leaf(bm, at, turn, h, w, lean=0.25):
    """A blade of his crown, as in the wheel on the floors."""
    c, s = math.cos(turn), math.sin(turn)
    pts = []
    for q, k in ((0, 0.35), (0.35, 1.0), (0.7, 0.7), (1.0, 0.05)):
        for x in (-1, 1):
            for y in (-0.07, 0.07):
                u, v = x * k * w / 2, y * (1.3 - q) - lean * q * h
                pts.append(Vector((at[0] + u * c - v * s, at[1] + u * s + v * c, at[2] + q * h)))
    hull(bm, pts)


def giant():
    r = random.Random(5)
    bm = bmesh.new()
    b = lambda at, size, turn=0.0, lean=0.03: hewn(bm, r, at, size, turn, lean, 0.45, 0.10)
    b((0, 0.6, 0.5), (2.9, 1.9, 1.2))
    b((0, 0.8, 1.85), (2.5, 1.6, 2.0))
    b((0, 0.08, 2.10), (1.8, 0.5, 1.15), 0, 0.10)
    for s in (-1, 1):
        b((s * 1.50, 0.55, 2.62), (1.15, 1.25, 1.0), s * 0.1)
        b((s * 1.66, 0.02, 1.78), (0.74, 0.86, 1.25), s * 0.1)
        b((s * 1.20, -0.72, 1.16), (0.66, 1.25, 0.58), s * -0.75)
        b((s * 0.50, -1.22, 1.06), (0.50, 0.62, 0.42), s * -0.3)
        for i in range(3):  # fingers about the bowl
            b((s * (0.36 - 0.03 * i), -1.42 + 0.17 * i, 1.18), (0.34, 0.14, 0.20), s * 0.2)
        b((s * 0.86, -0.95, 0.58), (0.92, 1.75, 0.82), s * 0.12)
        b((s * 1.02, -2.05, 0.46), (0.80, 0.82, 1.00), s * 0.1)
        b((s * 1.10, -2.52, 0.20), (0.86, 0.95, 0.46), s * 0.15)
        b((s * 0.46, -0.62, 3.28), (0.50, 0.34, 0.40), s * 0.3)  # cheek
        hull(bm, [Vector((s * x, y, z)) for x, y, z in ((0.14, -0.74, 3.55), (0.62, -0.62, 3.50), (0.16, -0.84, 3.42), (0.60, -0.70, 3.38), (0.38, -0.86, 3.44), (0.38, -0.5, 3.6), (0.38, -0.5, 3.35))])  # a lid, shut
        hull(bm, [Vector((s * x, y, z)) for x, y, z in ((0.02, -0.92, 3.74), (0.80, -0.62, 3.86), (0.02, -0.92, 3.56), (0.80, -0.62, 3.62), (0.04, -0.4, 3.9), (0.80, -0.3, 3.95), (0.4, -0.90, 3.72))])  # brow
    b((0, 0.05, 3.52), (1.52, 1.15, 1.42), 0, 0.02)
    hull(bm, [Vector(p) for p in ((-0.10, -0.80, 3.70), (0.10, -0.80, 3.70), (-0.21, -0.86, 3.20), (0.21, -0.86, 3.20), (0, -1.10, 3.24), (0, -0.92, 3.68), (-0.15, -0.5, 3.2), (0.15, -0.5, 3.2))])  # nose
    for i, x in enumerate((-0.52, -0.27, 0.0, 0.27, 0.52)):  # his beard, in plaits
        l = 1.25 - 1.1 * abs(x)
        limb(bm, [Vector((x, -0.66, 3.10)), Vector((x * 1.05, -0.90, 2.90 - l * 0.25)), Vector((x * 0.95, -0.82, 2.95 - l * 0.7)), Vector((x * 0.8, -0.72, 2.95 - l))], [0.13, 0.17, 0.15, 0.06], 8)
    for i in range(7):
        a = -math.pi / 2 + (i - 3) * 0.48
        leaf(bm, (math.cos(a) * 0.66, 0.02 + math.sin(a) * 0.52, 4.08), a + math.pi / 2, (0.95, 0.80, 0.62)[abs(i - 3) % 3] if i != 5 else 0.28, 0.46, -0.18)
    for z, q in ((-0.34, 0.22), (-0.14, 0.44)):  # his bowl
        hull(bm, [LAMP + Vector((math.cos(a) * q * k, math.sin(a) * q * k, z + d)) for a in [i * 0.524 for i in range(12)] for d, k in ((0, 0.85), (0.18, 1.0))])
    return bm


def flame():
    bm = bmesh.new()
    limb(bm, [LAMP + Vector((x, 0, z)) for x, z in ((0, -0.02), (0, 0.10), (0.02, 0.32), (-0.02, 0.56), (0.03, 0.84))], [0.24, 0.30, 0.24, 0.13, 0.01], 12)
    return bm


def wares():
    """Two barrels, a chest, a sack and a wheel."""
    r = random.Random(3)
    bm = bmesh.new()
    for x, y, h in ((-0.55, 0.15, 0.95), (0.15, 0.40, 0.85)):
        limb(bm, [Vector((x, y, z * h)) for z in (0.0, 0.25, 0.5, 0.75, 1.0)], [0.27, 0.34, 0.36, 0.34, 0.27], 12)
        for z in (0.16, 0.36, 0.66, 0.86):
            limb(bm, [Vector((x, y, (z - 0.03) * h)), Vector((x, y, (z + 0.03) * h))], [0.375 - 0.28 * abs(z - 0.5) ** 1.5] * 2, 14)
    hewn(bm, r, (0.85, -0.05, 0.27), (0.85, 0.58, 0.55), 0.35, 0, 0.1, 0.04)
    for d in (-0.26, 0.26):
        hewn(bm, r, (0.85 + d * math.cos(0.35), -0.05 + d * math.sin(0.35), 0.28), (0.09, 0.64, 0.61), 0.35, 0, 0, 0.02)
    limb(bm, [Vector((-0.15, -0.45, z)) for z in (0.0, 0.14, 0.34, 0.46, 0.54)], [0.24, 0.31, 0.24, 0.09, 0.15], 10)
    return bm


def sleeper():
    brush.HIGH, sculpt.SOFT = [0.0, 2.6], 4
    sculpt.bake("sleeper", [("giant", giant(), 3400, worn, 0.035)], HEWN, 2048, 8, 0.12)


def lit():
    brush.HIGH, sculpt.SOFT = [], 2
    sculpt.bake("lit", [("flame", flame(), 160, plain, 0.022)], ("#ffe9a8", "#ffc25e", "#ff9a3c", "#fff3cc", None, None), 256, 8, 0.05)


def wares_():
    brush.HIGH, sculpt.SOFT = [], 2
    sculpt.bake("wares", [("heap", wares(), 1300, plain, 0.022)], WOOD, 1024, 8, 0.06)


if __name__ == "__main__":
    for s in sys.argv[1:] or ("sleeper", "lit", "wares"):
        sculpt.begin()
        {"sleeper": sleeper, "lit": lit, "wares": wares_}[s]()
