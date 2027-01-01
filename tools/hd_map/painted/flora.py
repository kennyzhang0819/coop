"""What grows on the painted moor: python3.13 tools/hd_map/painted/flora.py [trees|green]. Mushrooms: moor_old.py.
Trunks here, their crowns under the same names in leaves.py."""
import math
import random
import sys

from brush import BARK, LEAF, plain, sculpt
from sculpt import Vector, bmesh, hull, limb

from leaves import FIRS, OAKS, WILLOWS


def oak(seed, h, w, clumps):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(6):  # roots
        a = i * 1.047 + r.uniform(-0.25, 0.25)
        c, s, l = math.cos(a), math.sin(a), w * r.uniform(2.3, 3.3)
        limb(bm, [Vector((c * w * 0.3, s * w * 0.3, w * 1.9)), Vector((c * w * 0.9, s * w * 0.9, w * 0.8)), Vector((c * l * 0.7, s * l * 0.7, 0.12)), Vector((c * l, s * l, -0.2))], [w * 0.5, w * 0.5, w * 0.33, w * 0.16], 8)
    bend = Vector((r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), 0))
    fork = Vector((bend.x * 0.4, bend.y * 0.4, h * 0.72))
    limb(bm, [Vector((0, 0, -0.2)), bend * 0.8 + Vector((0, 0, h * 0.34)), fork], [w * 1.05, w * 0.84, w * 0.80], 10)
    for x, y, z, q in clumps:
        to = Vector((x, y, z - q * 0.25))
        mid = fork.lerp(to, 0.5) + Vector((x * 0.16, y * 0.16, -0.22))
        limb(bm, [fork - Vector((0, 0, 0.25)), mid, to], [w * 0.52, w * 0.36, w * 0.16], 8)
    return bm


def pad(seed, n):
    """Leaves that lie on the water."""
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        a, d = i * 2.4 + r.random(), 0 if i == 0 else r.uniform(0.55, 0.95)
        s, cut = r.uniform(0.26, 0.48), r.random() * 6.28
        c = Vector((math.cos(a) * d, math.sin(a) * d, 0.02))
        for j in range(7):
            b = cut + 0.28 + j * 0.818
            hull(bm, [c + Vector((0, 0, z)) for z in (0, 0.05)] + [c + Vector((math.cos(b + k) * s, math.sin(b + k) * s, z)) for k in (0, 0.42, 0.84) for z in (0.0, 0.06)])
    return bm


def reeds(seed, n):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        a, d = r.random() * 6.28, r.uniform(0, 0.32)
        h, lean = r.uniform(0.7, 1.5), r.uniform(0.1, 0.45)
        c = Vector((math.cos(a), math.sin(a), 0))
        p = [c * d, c * (d + lean * 0.25) + Vector((0, 0, h * 0.55)), c * (d + lean) + Vector((0, 0, h))]
        limb(bm, p, [0.055, 0.06, 0.016], 5)
    return bm


def fir_trunk(h, w):
    bm = bmesh.new()
    for i in range(5):
        a = i * 1.257
        c, s = math.cos(a), math.sin(a)
        limb(bm, [Vector((0, 0, w * 2.2)), Vector((c * w * 0.9, s * w * 0.9, w * 0.7)), Vector((c * w * 2.4, s * w * 2.4, -0.15))], [w * 0.5, w * 0.45, w * 0.18], 8)
    limb(bm, [Vector((0, 0, -0.2)), Vector((0.05, 0, h * 0.4)), Vector((0, 0, h * 0.8))], [w, w * 0.8, w * 0.3], 9)
    return bm


def roots(seed):
    """Of a tree long gone: great arches out of the ground."""
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(5):
        a = -0.9 + i * 0.75 + r.uniform(-0.2, 0.2)
        c, s, l = math.cos(a), math.sin(a), r.uniform(1.5, 2.5)
        b = r.uniform(-0.5, 0.5)
        limb(bm, [Vector((0, 0, 0.1)), Vector((c * l * 0.3, s * l * 0.3, r.uniform(0.45, 0.75))), Vector((c * l * 0.65 - s * b, s * l * 0.65 + c * b, 0.25)), Vector((c * l - s * b * 1.6, s * l + c * b * 1.6, -0.2))], [0.34, 0.27, 0.19, 0.08], 9)
    limb(bm, [Vector((0, 0, -0.2)), Vector((0.05, 0.05, 0.45)), Vector((-0.1, 0.1, 0.85))], [0.60, 0.48, 0.38], 10)
    return bm


def trees():
    sculpt.SOFT = 4
    sculpt.bake("trees", [(n, oak(i + 3, h, w, q), 620, plain, 0.05) for i, (n, (h, w, _, q)) in enumerate({**OAKS, **WILLOWS}.items())] + [(n, fir_trunk(h, w), 260, plain, 0.04) for n, (h, w, _, _) in FIRS.items()] + [("roots_a", roots(5), 620, plain, 0.035), ("roots_b", roots(9), 620, plain, 0.035)], BARK, 1024, 8, 0.12)


def green():
    """What grows in and by the water."""
    sculpt.SOFT = 2
    sculpt.bake("green", [("pad_a", pad(5, 5), 200, plain, 0.022), ("pad_b", pad(6, 3), 130, plain, 0.022), ("reed_a", reeds(7, 11), 330, plain, 0.022), ("reed_b", reeds(8, 7), 220, plain, 0.022)], LEAF, 512, 8, 0.07)


if __name__ == "__main__":
    for s in sys.argv[1:] or ("trees", "green"):
        sculpt.begin()
        globals()[s]()
