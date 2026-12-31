"""Trees of the moor, without what grows on them: python3.13 tools/hd_moor/trees.py. Where a branch ends is kept in
art3d/hd/moor_trees.json for plants.py, which hangs twigs and leaves there."""
import json
import math
import os
import random

import sculpt
from sculpt import BARK, Vector, bark, bmesh, limb

import kit

ends = {}


def grow(bm, r, tips, p, d, l, w, depth, bend, up, least=0.045):
    """One branch and what leaves it."""
    n = max(4, int(l / 0.32))
    path, rad = [p.copy()], [w]
    side = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 0.4))).normalized()
    for i in range(n):
        k = (i + 1) / n
        d = (d + side * bend * r.uniform(0.3, 1.0) + Vector((0, 0, up)) + Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))) * bend * 0.55).normalized()
        if r.random() < 0.35:
            side = -side
        p = p + d * (l / n)
        path.append(p.copy())
        rad.append(max(least * 0.8, w * (1 - 0.62 * k)))
    limb(bm, path, rad, 9 if w > 0.15 else 6)
    if depth == 0 or w * 0.4 < least:
        tips.append([*path[-1], *d, w])
        return
    kids = r.choice((3, 4)) if depth > 1 else 3
    for i in range(kids):
        j = len(path) - 1 if i == 0 else r.randrange(max(1, n // 2), n)
        a = r.random() * 6.28
        o = d.orthogonal().normalized()
        o.rotate(__import__("mathutils").Quaternion(d, a))
        q = (d * (0.75 if i == 0 else 0.35) + o * r.uniform(0.6, 1.0) + Vector((0, 0, 0.15))).normalized()
        grow(bm, r, tips, path[j], q, l * r.uniform(0.6, 0.9), rad[j] * (0.85 if i == 0 else 0.7), depth - 1, bend * 1.1, up * 0.6, least)


def flare(bm, r, w, n, reach):
    for i in range(n):
        a = i * 6.28 / n + r.uniform(-0.3, 0.3)
        l = reach * r.uniform(0.7, 1.15)
        c, s = math.cos(a), math.sin(a)
        b = r.uniform(-0.5, 0.5)
        path = [Vector((c * w * 0.35, s * w * 0.35, w * 1.7)), Vector((c * w * 0.85, s * w * 0.85, w * 0.75)), Vector((c * l * 0.55 - s * b * 0.2, s * l * 0.55 + c * b * 0.2, 0.12)), Vector((c * l - s * b * 0.5, s * l + c * b * 0.5, -0.12))]
        limb(bm, path, [w * 0.42, w * 0.40, w * 0.24, w * 0.12], 8)


def tree(name, seed, h, w, depth=3, bend=0.16, up=0.05, lean=(0, 0), reach=1.5):
    r = random.Random(seed)
    bm = bmesh.new()
    tips = []
    flare(bm, r, w, 6, reach)
    grow(bm, r, tips, Vector((0, 0, -0.1)), Vector((lean[0], lean[1], 1)).normalized(), h * 0.42, w, depth, bend, up)
    ends[name] = [[round(x, 3) for x in t] for t in tips]
    return bm


def stump():
    r = random.Random(5)
    bm = bmesh.new()
    flare(bm, r, 0.45, 6, 1.1)
    limb(bm, [Vector((0, 0, -0.1)), Vector((0.02, 0, 0.4)), Vector((0.05, 0, 0.75))], [0.52, 0.42, 0.40], 11)
    for a in range(5):
        limb(bm, [Vector((math.cos(a * 1.3) * 0.3, math.sin(a * 1.3) * 0.3, 0.6)), Vector((math.cos(a * 1.3) * 0.33, math.sin(a * 1.3) * 0.33, 0.85 + 0.35 * r.random()))], [0.13, 0.03], 6)
    return bm


def log():
    r = random.Random(6)
    bm = bmesh.new()
    path = [Vector((x, 0.12 * math.sin(x * 1.2), 0.24 + 0.05 * math.sin(x * 2))) for x in (-2.3, -1.4, -0.4, 0.6, 1.6, 2.3)]
    limb(bm, path, [0.40, 0.36, 0.33, 0.30, 0.26, 0.2], 11)
    for i, x in enumerate((-2.3, -2.25, -2.2, -2.3)):
        a = i * 1.57 + 0.4
        limb(bm, [Vector((x, 0, 0.24)), Vector((x - 0.35, math.cos(a) * 0.5, 0.3 + math.sin(a) * 0.45)), Vector((x - 0.5, math.cos(a) * 0.95, 0.35 + math.sin(a) * 0.8))], [0.2, 0.11, 0.045], 7)
    limb(bm, [Vector((0.8, 0, 0.3)), Vector((1.1, -0.35, 0.75)), Vector((1.5, -0.5, 1.15))], [0.14, 0.09, 0.045], 7)
    limb(bm, [Vector((1.7, 0, 0.3)), Vector((2.2, 0.4, 0.6)), Vector((2.8, 0.55, 0.7))], [0.12, 0.08, 0.04], 7)
    return bm


def roots(seed, w):
    """They come over the edge of a cliff, whose top is at 2 m, and feel their way down it."""
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(6):
        x = r.uniform(-w / 2, w / 2)
        p = [Vector((x * 0.5, 0.75, 2.02)), Vector((x * 0.7, 0.25, 2.10)), Vector((x * 0.85, -0.14, 1.85))]
        z = 1.85
        while z > r.uniform(0.0, 0.9):
            z -= 0.35
            x += r.uniform(-0.22, 0.22)
            p.append(Vector((x, -0.20 + 0.10 * (z / 2) + r.uniform(-0.05, 0.05), z)))
        q = r.uniform(0.07, 0.13)
        limb(bm, p, [q * (1.15 - 0.8 * i_ / (len(p) - 1)) for i_ in range(len(p))], 7)
    return bm


sculpt.begin()
made = [("dead_a", tree("dead_a", 3, 8.0, 0.62, 3, 0.17, 0.05, (0.15, 0), 1.9), 2300, bark), ("dead_b", tree("dead_b", 11, 6.6, 0.50, 3, 0.22, 0.04, (-0.25, 0.1), 1.5), 2000, bark), ("dead_c", tree("dead_c", 19, 4.8, 0.32, 2, 0.24, 0.04, (0.45, 0), 1.0), 1100, bark, 0.03),
        ("live_a", tree("live_a", 7, 6.4, 0.55, 3, 0.15, 0.02, (0.1, 0), 1.7), 1900, bark), ("live_b", tree("live_b", 15, 5.0, 0.42, 2, 0.18, 0.02, (-0.2, 0), 1.3), 1300, bark),
        ("stump", stump(), 420, bark), ("log", log(), 620, bark), ("roots_a", roots(8, 2.4), 620, bark, 0.026), ("roots_b", roots(9, 1.6), 560, bark, 0.026)]
sculpt.bake("moor_trees", made, BARK, reach=0.10)
json.dump(ends, open(os.path.join(kit.OUT, "moor_trees.json"), "w"))
