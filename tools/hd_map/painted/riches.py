"""What one comes for: ore, the seep oil is pumped from, and what lies about a camp of wild ones. python3.13
tools/hd_map/painted/riches.py [ore|seep|wild]. Ore covers two cells by one, a seep three by three; all of a camp is lower than
a soldier, since it lies on ground one walks on."""
import math
import random
import sys

import brush
from brush import LEAF, BARK, ROCK, plain, sculpt, worn
from sculpt import Vector, bmesh, hewn, hull, limb


def crystal(bm, r, at, way, l, q):
    """Six sides, a slanting point: few faces, each large enough to be seen from above."""
    way = Vector(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    t = r.random()
    ring = lambda h, k: [Vector(at) + way * h + (u * math.cos(t + i * 1.047) + v * math.sin(t + i * 1.047)) * q * k for i in range(6)]
    tip = Vector(at) + way * l + (u * r.uniform(-0.3, 0.3) + v * r.uniform(-0.3, 0.3)) * q
    hull(bm, ring(-0.25, 0.72) + ring(l * 0.66, 1.0) + [tip])


def heap(seed, big, small):
    r = random.Random(seed)
    bm = bmesh.new()
    for x, y, dx, dy, l, q in big:
        crystal(bm, r, (x, y, 0), (dx, dy, 1), l, q)
    for i in range(small):
        a = i * 2.4 + r.random()
        x, y = math.cos(a) * r.uniform(0.45, 0.85), math.sin(a) * r.uniform(0.25, 0.42)
        crystal(bm, r, (x, y, 0), (x * 0.9, y * 0.9, 1), r.uniform(0.35, 0.62), r.uniform(0.11, 0.16))
    return bm


def ore():
    brush.TOP[:] = [0.35, 0.60]
    brush.PALE = [1.05, 1.75, "#d9fbe6"]
    brush.HIGH = [0.0, 0.8]
    sculpt.SOFT = 1
    made = [("ore_a", heap(1, [(-0.42, 0.05, -0.35, 0.05, 1.45, 0.27), (0.20, 0.08, 0.12, 0.10, 1.80, 0.31), (0.62, -0.10, 0.55, -0.15, 1.05, 0.22)], 3), 330, plain, 0.026),
        ("ore_b", heap(2, [(-0.15, 0.05, -0.12, 0.10, 1.70, 0.32), (0.50, 0.0, 0.40, 0.0, 1.30, 0.25), (-0.66, -0.08, -0.60, -0.1, 0.95, 0.21)], 4), 330, plain, 0.026),
        ("ore_c", heap(3, [(0.0, 0.10, 0.10, 0.18, 1.35, 0.28), (-0.52, 0.0, -0.30, -0.05, 1.60, 0.28), (0.60, 0.05, 0.50, 0.05, 1.45, 0.24)], 3), 330, plain, 0.026),
        ("ore_d", heap(4, [(0.36, 0.06, 0.25, 0.05, 1.75, 0.33), (-0.34, 0.08, -0.45, 0.10, 1.15, 0.25)], 5), 330, plain, 0.026)]
    sculpt.bake("ore", made, ("#8fe6d3", "#3fb0b2", "#3a5f9c", "#d6fff0", None, None), 1024, 8, 0.06)


def seep():
    r = random.Random(7)
    brush.HIGH = [0.0, 0.5]
    lips = []
    for seed in (1, 2):
        bm = bmesh.new()
        r = random.Random(seed)
        for i in range(11):
            a = 6.28319 * (i + r.uniform(-0.2, 0.2)) / 11
            q, s = r.uniform(1.08, 1.30), r.uniform(0.50, 0.78)
            hewn(bm, r, (math.cos(a) * q, math.sin(a) * q, 0.08), (s * 1.15, s * 0.9, r.uniform(0.45, 0.85)), a + 1.57, 0.28, 0.8, 0.16)
        lips.append((f"lip_{'ab'[seed - 1]}", bm, 620, worn, 0.035))
    sculpt.bake("seep", lips, ("#8f8272", "#6a6468", "#433f58", "#b8a88c", None, None), 1024, 8, 0.10)
    sculpt.begin()
    brush.HIGH = []
    bm = bmesh.new()
    hull(bm, [Vector((math.cos(i * 0.3927) * 1.18, math.sin(i * 0.3927) * 1.18, z)) for i in range(16) for z in (-0.1, 0.10)])
    for x, y, q in ((-0.35, 0.2, 0.26), (0.4, -0.25, 0.34), (0.2, 0.5, 0.17)):  # where it wells up
        hull(bm, [Vector((x + math.cos(i * 0.524) * q * k, y + math.sin(i * 0.524) * q * k, z)) for i in range(12) for k, z in ((1.0, 0.08), (0.7, 0.15), (0.25, 0.18))])
    sculpt.bake("oil", [("pool", bm, 260, plain, 0.03)], ("#4b3b56", "#33283f", "#201a2c", "#c39a72", None, None), 512, 8, 0.05)


def ribs(seed):
    """Of something large that lies half in the ground."""
    r = random.Random(seed)
    bm = bmesh.new()
    limb(bm, [Vector((-1.5, 0, 0.12)), Vector((-0.5, 0.05, 0.22)), Vector((0.7, 0, 0.18)), Vector((1.7, -0.15, 0.02))], [0.17, 0.21, 0.20, 0.09], 8)
    for i in range(4):  # few and thick: thin ones are lines from above
        x = -1.05 + i * 0.64
        h = (0.66, 0.88, 0.86, 0.60)[i]
        for s in (-1, 1):
            if (i, s) in ((3, 1),):
                continue
            limb(bm, [Vector((x, 0.03 * s, 0.20)), Vector((x - 0.05, s * h * 0.62, h * 0.80)), Vector((x - 0.02, s * h * 0.95, h * 0.55)), Vector((x + 0.08, s * h * 0.80, -0.08))], [0.15, 0.16, 0.14, 0.10], 7)
    return bm


def skull(seed):
    """Horned, it looks at whoever comes."""
    bm = bmesh.new()
    hull(bm, [Vector(p) for p in ((-0.34, 0.15, 0.40), (0.34, 0.15, 0.40), (-0.30, 0.45, 0.10), (0.30, 0.45, 0.10), (-0.36, -0.10, 0.30), (0.36, -0.10, 0.30), (-0.16, -0.78, 0.10), (0.16, -0.78, 0.10), (-0.14, -0.74, 0.24), (0.14, -0.74, 0.24), (0, 0.10, 0.52), (-0.20, -0.2, 0.0), (0.20, -0.2, 0.0))])
    for s in (-1, 1):
        limb(bm, [Vector((s * 0.26, 0.18, 0.36)), Vector((s * 0.72, 0.30, 0.46)), Vector((s * 1.02, 0.02, 0.62)), Vector((s * 1.05, -0.35, 0.78))], [0.18, 0.16, 0.12, 0.04], 7)
        limb(bm, [Vector((s * 0.13, -0.05, 0.50)), Vector((s * 0.33, -0.08, 0.44))], [0.07, 0.07], 6)
    return bm


def bones(seed):
    r = random.Random(seed)
    bm = bmesh.new()
    for x, y, t, l in ((0, 0, 0.4, 1.25), (0.25, 0.45, 2.3, 0.95)):
        d = Vector((math.cos(t), math.sin(t), 0)) * l / 2
        c = Vector((x, y, 0.09))
        limb(bm, [c - d, c, c + d], [0.14, 0.105, 0.14], 7)
        for e in (-1, 1):
            for s in (-1, 1):
                o = c + d * e + Vector((-d.y, d.x, 0)).normalized() * 0.13 * s
                hull(bm, [o + Vector((math.cos(k * 1.05) * 0.16, math.sin(k * 1.05) * 0.16, z)) for k in range(6) for z in (-0.10, 0.12)])
    return bm


def totem(seed):
    """A hexer's mark: a crooked stake, a small skull, two cross sticks with rags."""
    bm = bmesh.new()
    limb(bm, [Vector((0, 0, -0.2)), Vector((0.05, 0, 0.35)), Vector((-0.02, 0, 0.74))], [0.085, 0.07, 0.06], 6)
    hull(bm, [Vector((x, y, z)) for x, y, z in ((-0.13, 0.08, 0.74), (0.13, 0.08, 0.74), (-0.15, -0.03, 0.86), (0.15, -0.03, 0.86), (0, 0, 0.97), (-0.07, -0.20, 0.72), (0.07, -0.20, 0.72), (0, 0.12, 0.90))])
    for z, w in ((0.58, 0.34), (0.38, 0.24)):
        limb(bm, [Vector((-w, -0.02, z - 0.05)), Vector((w, 0.02, z + 0.04))], [0.045, 0.04], 5)
        for s in (-1, 1):
            hull(bm, [Vector((s * w * 0.9 + a, y, z + b)) for a in (-0.06, 0.06) for y in (-0.02, 0.02) for b in (0.02, -0.26 - 0.05 * s)])
    return bm


def nest(seed):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(46):
        a, q = r.random() * 6.28, r.uniform(1.0, 1.4)
        c = Vector((math.cos(a) * q, math.sin(a) * q, r.uniform(0.04, 0.32)))
        t = a + 1.57 + r.gauss(0, 0.35)
        d = Vector((math.cos(t), math.sin(t), r.gauss(0, 0.16))) * r.uniform(0.4, 0.75)
        limb(bm, [c - d, c + Vector((0, 0, 0.05)), c + d], [0.05, 0.065, 0.03], 5)
    return bm


def wild():
    sculpt.SOFT = 2
    sculpt.bake("bones", [("ribs", ribs(1), 620, plain, 0.024), ("skull", skull(2), 380, plain, 0.024), ("bones", bones(3), 260, plain, 0.020), ("totem", totem(4), 320, plain, 0.016)], ("#dccfae", "#b3a58c", "#6d6680", "#efe5c8", None, None), 1024, 8, 0.06)
    sculpt.begin()
    sculpt.bake("nest", [("nest", nest(5), 900, plain, 0.026)], BARK, 1024, 8, 0.08)


def cattails(seed, n):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        a, d = r.random() * 6.28, r.uniform(0.05, 0.38)
        c = Vector((math.cos(a), math.sin(a), 0))
        h = r.uniform(1.05, 1.4)
        if i % 2:  # a leaf
            limb(bm, [c * d, c * (d + 0.10) + Vector((0, 0, h * 0.5)), c * (d + r.uniform(0.3, 0.5)) + Vector((0, 0, h * 0.72))], [0.06, 0.065, 0.015], 5)
        else:
            top = c * (d + 0.08) + Vector((0, 0, h))
            limb(bm, [c * d, top], [0.035, 0.03], 5)
            limb(bm, [top - Vector((0, 0, 0.34)), top - Vector((0, 0, 0.28)), top - Vector((0, 0, 0.06)), top], [0.05, 0.095, 0.095, 0.04], 7)
    return bm


def bog():
    """Cattails for the Hexer's wet ground."""
    sculpt.SOFT = 1
    brush.PALE = [0.95, 1.05, "#7b4a2e"]
    sculpt.bake("bog", [("cattail_a", cattails(1, 10), 420, plain, 0.02), ("cattail_b", cattails(2, 7), 320, plain, 0.02)], LEAF, 512, 8, 0.05)
    brush.PALE = []


def cushion(seed, n, wide):
    """Low leaves, and flowers that stand a hand above them: nothing over 0.32."""
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        a, d = i * 2.4, wide * math.sqrt((i + 0.5) / n)
        c = Vector((math.cos(a) * d, math.sin(a) * d * 0.8, 0))
        for k in range(3):  # leaves
            b = a + k * 2.1 + r.uniform(-0.4, 0.4)
            e = Vector((math.cos(b), math.sin(b), 0))
            hull(bm, [c + Vector((0, 0, 0.02)), c + e * 0.14 + Vector((-e.y * 0.07, e.x * 0.07, 0.10)), c + e * 0.14 + Vector((e.y * 0.07, -e.x * 0.07, 0.10)), c + e * 0.27 + Vector((0, 0, 0.07)), c + e * 0.14 + Vector((0, 0, 0.04))])
        if i % 3 != 2:  # a flower: five broad petals
            h = Vector((r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05), r.uniform(0.24, 0.28)))
            limb(bm, [c, c + h], [0.018, 0.015], 4)
            for k in range(5):
                b = k * 1.257 + a
                e = Vector((math.cos(b), math.sin(b), 0))
                hull(bm, [c + h + e * q + Vector((-e.y * s * w, e.x * s * w, z)) for q, w, z in ((0.01, 0.02, 0), (0.08, 0.05, 0.02), (0.13, 0.03, 0.015)) for s in (-1, 1)] + [c + h + e * 0.08 - Vector((0, 0, 0.02))])
    return bm


def posies():
    """Flowers for the meadow in two colours."""
    for name, tone in (("posies", "#f3e6b4"), ("bells", "#e39a9a")):
        sculpt.begin()
        sculpt.SOFT = 0
        brush.PALE = [0.235, 0.255, tone]
        sculpt.bake(name, [("bed_a", cushion(1, 17, 0.95), 900, plain, 0.016), ("bed_b", cushion(2, 10, 0.6), 560, plain, 0.016)], LEAF, 512, 8, 0.04)
    brush.PALE = []


for s in sys.argv[1:] or ("ore", "seep", "wild", "bog", "posies"):
    sculpt.begin()
    globals()[s]()
