"""What grows and the ruin of the painted moor: python3.13 tools/hd_map/painted/flora.py [trees|crowns|green|caps|ruin].
oak_* (bark) and crown_* (leaves) stand on the same spot; the clumps of each crown are kept in art3d/hd/painted/crowns.json, from
which ground.py paints their shade."""
import json
import math
import os
import random
import sys

import brush
from brush import BARK, CAP, CROWN, HEWN, LEAF, plain, sculpt, worn
from sculpt import Vector, bmesh, hewn, hull, limb

# trunk: height, width; clumps: x, y, z, radius
OAKS = {
    "a": (3.0, 0.52, [(0.0, 0.1, 5.0, 1.45), (1.55, 0.5, 4.3, 1.15), (-1.45, 0.7, 4.4, 1.2), (0.5, -1.35, 4.1, 1.15), (-1.1, -1.0, 3.8, 1.0), (0.4, 1.6, 4.3, 1.05)]),
    "b": (2.6, 0.46, [(0.5, 0.2, 4.6, 1.35), (-1.1, 0.3, 4.0, 1.15), (1.6, -0.7, 3.7, 1.0), (-0.1, -1.2, 3.7, 1.05), (0.9, 1.4, 3.9, 0.95)]),
    "c": (3.4, 0.60, [(0.2, 0.0, 5.6, 1.5), (1.8, 0.2, 4.7, 1.25), (-1.6, 0.3, 4.9, 1.3), (-0.5, 1.7, 4.9, 1.2), (0.9, -1.5, 4.4, 1.15), (-1.0, -1.4, 4.2, 1.1), (1.5, 1.6, 4.2, 0.95)]),
}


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


def leaf(bm, at, along, out, l, w, t):
    """One broad leaf of the brush: a flat drop, its tip lifted off."""
    side = along.cross(out).normalized()
    pts = []
    for k, wide, lift in ((-0.5, 0.35, -0.06), (-0.15, 0.95, 0.02), (0.15, 1.0, 0.06), (0.5, 0.12, 0.09)):
        for q in range(6):
            a = q * math.pi / 3
            pts.append(at + along * (k * l) + side * (math.cos(a) * wide * w / 2) + out * (lift + math.sin(a) * t / 2 * (0.5 + wide / 2)))
    hull(bm, pts)


def clump(bm, r, c, q, size=1.0, low=-0.45):
    pts = []
    n = 24
    for i in range(n):  # the dark heart
        z = 1 - 2 * (i + 0.5) / n
        a = i * 2.39996
        s = math.sqrt(1 - z * z)
        pts.append(c + Vector((math.cos(a) * s, math.sin(a) * s, z * 0.84)) * q * 0.95)
    hull(bm, pts)
    n = int(7.2 * (q / size) ** 2 * 7)
    for i in range(n):
        z = 1 - (1 - low) * (i + 0.5) / n
        a = i * 2.39996 + r.uniform(-0.25, 0.25)
        s = math.sqrt(max(0, 1 - z * z))
        out = Vector((math.cos(a) * s, math.sin(a) * s, z)).normalized()
        down = Vector((0, 0, -1)) + Vector((r.uniform(-0.5, 0.5), r.uniform(-0.5, 0.5), 0)) + out * 0.25
        along = (down - out * down.dot(out))
        along = along.normalized() if along.length > 0.05 else out.orthogonal().normalized()
        at = c + Vector((out.x, out.y, out.z * 0.84)) * q * r.uniform(0.94, 1.04)
        leaf(bm, at, along, out, size * r.uniform(0.50, 0.74), size * r.uniform(0.34, 0.48), 0.13 * size)


def crown(seed, clumps):
    r = random.Random(seed)
    bm = bmesh.new()
    for x, y, z, q in clumps:
        clump(bm, r, Vector((x, y, z)), q)
    return bm


def bush(seed, n=4):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        a = i * 6.28 / n + r.uniform(-0.3, 0.3)
        d = 0.0 if i == 0 else 0.55
        clump(bm, r, Vector((math.cos(a) * d, math.sin(a) * d, 0.28 if i else 0.42)), r.uniform(0.42, 0.58), 0.62, -0.1)
    return bm


def fern(seed, n, l):
    """Great arched fronds, each of broad fingers."""
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        a = i * 6.28 / n + r.uniform(-0.25, 0.25)
        way, q = Vector((math.cos(a), math.sin(a), 0)), l * r.uniform(0.75, 1.1)
        rise = r.uniform(0.55, 0.85)
        spine = [way * (q * k) + Vector((0, 0, q * (rise * k * 2.0 - (rise * 2.0 - 0.10) * k * k))) for k in [j / 9 for j in range(10)]]
        limb(bm, spine, [0.035 * (1 - 0.6 * j / 9) + 0.012 for j in range(10)], 6)
        across = way.cross(Vector((0, 0, 1)))
        for j in range(2, 10):
            t = (spine[j] - spine[j - 1]).normalized()
            up = across.cross(t).normalized()
            up = up if up.z > 0 else -up
            w = q * 0.34 * math.sin(math.pi * (0.16 + 0.80 * j / 10)) ** 0.8
            for side in (-1, 1):
                d = (across * side + t * 0.55 - Vector((0, 0, 0.22))).normalized()
                leaf(bm, spine[j] + d * w * 0.5, d, up, w * 1.1, q * 0.125, 0.045)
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


def mushrooms(seed, n, size):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        a = i * 2.4 + r.uniform(-0.4, 0.4)
        d = 0 if i == 0 else size * r.uniform(0.75, 1.1)
        s = size * (1 if i == 0 else r.uniform(0.38, 0.66))
        c = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        top = c + Vector((math.cos(a) * 0.14 * s, math.sin(a) * 0.14 * s, s * 0.95))
        limb(bm, [c - Vector((0, 0, 0.1)), c.lerp(top, 0.5) + Vector((0, 0, 0)), top], [s * 0.25, s * 0.17, s * 0.15], 9)
        pts = []
        for z, q in ((-0.06, 0.60), (0.04, 0.66), (0.22, 0.56), (0.38, 0.32), (0.44, 0.10)):
            pts += [top + Vector((math.cos(j * 0.5236) * q * s, math.sin(j * 0.5236) * q * s, z * s)) for j in range(12)]
        hull(bm, pts)
    return bm


def ring(seed, out=2.9, thick=0.95, deep=0.85, gone=()):
    """A round gate of great wedges; it stands on y = 0, its middle at z = 0."""
    r = random.Random(seed)
    bm = bmesh.new()
    n = 13
    for i in range(n):
        if i in gone:
            continue
        a, b = (i + 0.035) * 6.28319 / n, (i + 0.965) * 6.28319 / n
        o, q = out + r.uniform(-0.10, 0.12), out - thick + r.uniform(-0.05, 0.05)
        y, d = r.uniform(-0.05, 0.05), deep / 2 * (1.18 if i % 3 == 0 else 1.0)
        pts = []
        for e in (-1, 1):
            m = 0.10
            for s, t, u in ((o - m, a + 0.02, d), (o - m, b - 0.02, d), (q + m, a + 0.03, d), (q + m, b - 0.03, d), (o, a + 0.05, d - m), (o, b - 0.05, d - m), (o * 1.01, (a + b) / 2, d - m), (q, a + 0.06, d - m), (q, b - 0.06, d - m)):
                pts.append(Vector((math.cos(t) * s, y + e * u, math.sin(t) * s)))
        hull(bm, pts)
    return bm


def steps(seed):
    """What is left of its landing."""
    r = random.Random(seed)
    bm = bmesh.new()
    for x, y, z, l, w, h in ((-1.5, 0.2, 0.2, 1.5, 1.5, 0.7), (0.05, 0.1, 0.24, 1.45, 1.6, 0.75), (1.55, 0.3, 0.14, 1.4, 1.3, 0.7), (-0.8, -1.15, 0.0, 1.5, 1.0, 0.6), (0.85, -1.2, -0.03, 1.6, 1.05, 0.6)):
        hewn(bm, r, (x, y, z), (l, w, h), r.gauss(0, 0.04), 0.03, 0.5, 0.07)
    return bm


def pillar(seed, h):
    r = random.Random(seed)
    bm = bmesh.new()
    hewn(bm, r, (0, 0, 0.12), (1.35, 1.35, 0.5), 0.05, 0.02, 0.5, 0.08)
    z = 0.3
    while z < h:
        t = r.uniform(0.6, 0.85)
        hewn(bm, r, (r.uniform(-0.05, 0.05), r.uniform(-0.05, 0.05), z + t / 2), (0.95, 0.95, t * 1.02), r.uniform(-0.12, 0.12), 0.02, 0.6, 0.10)
        z += t
    return bm


def trees():
    sculpt.bake("trees", [(f"oak_{n}", oak(i + 3, h, w, q), 620, plain, 0.05) for i, (n, (h, w, q)) in enumerate(OAKS.items())], BARK, 1024, 8, 0.12)


def crowns():
    brush.HIGH = [2.6, 5.6]
    json.dump({f"oak_{n}": [[x, -y, z, q] for x, y, z, q in v[2]] for n, v in OAKS.items()}, open(os.path.join(sculpt.kit.OUT, "crowns.json"), "w"))
    sculpt.SOFT = 4
    brush.BALLS = [(x + sculpt.kit.SPREAD * i, y, z, q) for i, v in enumerate(OAKS.values()) for x, y, z, q in v[2]]
    brush.TOP[:] = [0.52, 0.66]
    sculpt.bake("crowns", [(f"crown_{n}", crown(i, v[2]), 2600, plain, 0.055) for i, (n, v) in enumerate(OAKS.items())], CROWN, 2048, 6, 0.16)


def green():
    sculpt.SOFT = 2
    made = [("fern_a", fern(1, 9, 1.15), 900, plain, 0.022), ("fern_b", fern(2, 7, 0.9), 720, plain, 0.022), ("bush_a", bush(3), 520, plain, 0.03), ("bush_b", bush(4, 3), 420, plain, 0.03)]
    made += [("pad_a", pad(5, 5), 200, plain, 0.022), ("pad_b", pad(6, 3), 130, plain, 0.022), ("reed_a", reeds(7, 11), 330, plain, 0.022), ("reed_b", reeds(8, 7), 220, plain, 0.022)]
    sculpt.bake("green", made, LEAF, 1024, 8, 0.07)


def caps():
    brush.TOP[:] = [0.06, 0.22]
    sculpt.SOFT = 3
    sculpt.bake("caps", [("cap_a", mushrooms(1, 4, 0.75), 480, plain, 0.03), ("cap_b", mushrooms(2, 5, 0.5), 460, plain, 0.025), ("cap_c", mushrooms(3, 2, 1.0), 340, plain, 0.035)], CAP, 512, 8, 0.07)


def ruin():
    sculpt.bake("ruin", [("ring", ring(1), 1500, worn, 0.045), ("steps", steps(2), 500, worn, 0.045), ("pillar_a", pillar(3, 2.2), 420, worn, 0.045), ("pillar_b", pillar(4, 1.0), 300, worn, 0.045)], HEWN, 1024, 8, 0.12)


for s in sys.argv[1:] or ("trees", "crowns", "green", "caps", "ruin"):
    sculpt.begin()
    globals()[s]()
