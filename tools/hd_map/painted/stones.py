"""The turf of the painted moor, python3.13 tools/hd_map/painted/stones.py: lip_* hangs over an edge at z = 0. Its rock is cliffs.py."""
import random
import sys

import brush
from brush import TURF, plain, sculpt
from sculpt import Vector, bmesh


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


def turf():
    brush.HIGH = []
    sculpt.SOFT = 2
    sculpt.bake("turf", [(f"lip_{n}", lip(s), 560, plain, 0.024) for n, s in zip("abcd", (1, 2, 3, 4))], TURF, 1024, 8, 0.06)


if __name__ == "__main__":
    for s in sys.argv[1:] or ("turf",):
        sculpt.begin()
        globals()[s]()
