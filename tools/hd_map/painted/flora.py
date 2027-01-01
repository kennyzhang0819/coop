"""What grows and the ruin of the painted moor: python3.13 tools/hd_map/painted/flora.py [trees|green|caps|ruin|wood].
Trunks here, their crowns under the same names in leaves.py."""
import math
import random
import sys

import brush
from brush import BARK, CAP, HEWN, LEAF, WOOD, plain, sculpt, worn
from sculpt import Vector, bmesh, hewn, hull, limb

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


def leaf(bm, at, along, out, l, w, t):
    """One broad leaf of the brush: a flat drop, its tip lifted off."""
    side = along.cross(out).normalized()
    pts = []
    for k, wide, lift in ((-0.5, 0.35, -0.06), (-0.15, 0.95, 0.02), (0.15, 1.0, 0.06), (0.5, 0.12, 0.09)):
        for q in range(6):
            a = q * math.pi / 3
            pts.append(at + along * (k * l) + side * (math.cos(a) * wide * w / 2) + out * (lift + math.sin(a) * t / 2 * (0.5 + wide / 2)))
    hull(bm, pts)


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


def fallen(seed):
    """A pillar on its side, in drums that rolled apart, and its foot."""
    r = random.Random(seed)
    bm = bmesh.new()
    hewn(bm, r, (-1.9, 0, 0.18), (1.15, 1.15, 0.55), 0.1, 0.04, 0.5, 0.08)
    x = -1.15
    for l, y, t in ((0.95, 0.0, 0.02), (1.05, 0.06, -0.06), (0.8, 0.22, 0.22)):
        d = Vector((math.cos(t), math.sin(t), 0))
        c = Vector((x + l / 2, y, 0.34))
        limb(bm, [c - d * l / 2, c - d * (l / 2 - 0.09), c + d * (l / 2 - 0.09), c + d * l / 2], [0.37, 0.45, 0.45, 0.37], 10)
        x += l + 0.10
    hewn(bm, r, (x + 0.25, 0.75, 0.16), (0.7, 0.55, 0.45), 0.6, 0.2, 0.9, 0.15)
    return bm


def shrine(seed):
    """By the wayside: a niche under two leaning roof stones, a bowl before it. It looks to y < 0."""
    r = random.Random(seed)
    bm = bmesh.new()
    hewn(bm, r, (0, 0, 0.06), (1.9, 1.5, 0.45), 0.02, 0.02, 0.5, 0.06)
    hewn(bm, r, (0, 0.05, 0.40), (1.4, 1.05, 0.35), -0.03, 0.01, 0.4, 0.06)
    for x in (-0.48, 0.48):
        hewn(bm, r, (x, 0.05, 0.98), (0.30, 0.85, 0.95), 0, 0.02, 0.3, 0.06)
    hewn(bm, r, (0, 0.42, 0.98), (1.0, 0.24, 0.95), 0, 0.01, 0.2, 0.05)
    hewn(bm, r, (0, 0.02, 1.50), (1.45, 1.05, 0.22), 0, 0.01, 0.3, 0.06)
    for s in (-1, 1):  # the roof
        hull(bm, [Vector((s * x, y, z)) for y in (-0.72, 0.66) for x, z in ((-0.05, 2.12), (-0.05, 2.30), (1.02, 1.52), (1.06, 1.70))])
    hewn(bm, r, (0, -0.02, 2.30), (0.34, 1.5, 0.22), 0, 0.01, 0.3, 0.08)
    limb(bm, [Vector((0, -0.30, 0.55)), Vector((0, -0.30, 0.68)), Vector((0, -0.30, 0.76))], [0.13, 0.24, 0.27], 10)
    return bm


def wheel(bm, at, way, up, q=0.52):
    side = way.cross(up)
    pts = [at + (way * math.cos(a) + up * math.sin(a)) * q for a in [i * 0.5236 for i in range(13)]]
    for a, b in zip(pts, pts[1:]):
        limb(bm, [a, b], [0.075, 0.075], 6)
    for i in range(3):
        d = way * math.cos(i * 1.047) + up * math.sin(i * 1.047)
        limb(bm, [at - d * q, at + d * q], [0.05, 0.05], 5)
    limb(bm, [at - side * 0.12, at + side * 0.12], [0.13, 0.13], 8)


def cart(seed):
    """It lost a wheel and went no further."""
    r = random.Random(seed)
    bm = bmesh.new()
    t = 0.24  # how far it leans on the side without
    f = lambda x, y, z: Vector((x, y * math.cos(t) - z * math.sin(t), 0.52 + y * math.sin(t) + z * math.cos(t)))
    box = lambda x0, x1, y0, y1, z0, z1: hull(bm, [f(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])
    for i in range(4):
        y = -0.56 + i * 0.285
        box(-0.95 + r.uniform(-0.06, 0.06), 0.95 + r.uniform(-0.10, 0.06), y, y + 0.25, 0, 0.09)
    for y in (-0.60, 0.56):
        box(-0.92, 0.90, y, y + 0.07, 0.12, 0.30)
        box(-0.92, 0.55 if y < 0 else 0.90, y, y + 0.07, 0.36, 0.52)
        for x in (-0.8, 0.0, 0.75):
            box(x, x + 0.11, y - 0.02, y + 0.09, 0.0, 0.58)
    box(-0.98, -0.90, -0.56, 0.58, 0.10, 0.48)
    for y in (-0.36, 0.34):
        limb(bm, [f(0.8, y, -0.02), f(1.6, y * 0.9, -0.16), f(2.25, y * 0.8, -0.42)], [0.07, 0.06, 0.05], 6)
    wheel(bm, Vector((-0.1, 0.80, 0.52)), Vector((1, 0, 0)), Vector((0, 0, 1)))
    wheel(bm, Vector((0.35, -1.25, 0.08)), Vector((0.9, 0.4, 0)).normalized(), Vector((-0.4, 0.9, 0.12)).normalized())
    hewn(bm, r, (-0.45, 0.05, 0.86), (0.62, 0.62, 0.52), 0.3, 0.1, 0.9, 0.2)  # a sack left behind
    return bm


def trees():
    sculpt.SOFT = 4
    sculpt.bake("trees", [(n, oak(i + 3, h, w, q), 620, plain, 0.05) for i, (n, (h, w, _, q)) in enumerate({**OAKS, **WILLOWS}.items())] + [(n, fir_trunk(h, w), 260, plain, 0.04) for n, (h, w, _, _) in FIRS.items()] + [("roots_a", roots(5), 620, plain, 0.035), ("roots_b", roots(9), 620, plain, 0.035)], BARK, 1024, 8, 0.12)


def green():
    """What grows in and by the water."""
    sculpt.SOFT = 2
    sculpt.bake("green", [("pad_a", pad(5, 5), 200, plain, 0.022), ("pad_b", pad(6, 3), 130, plain, 0.022), ("reed_a", reeds(7, 11), 330, plain, 0.022), ("reed_b", reeds(8, 7), 220, plain, 0.022)], LEAF, 512, 8, 0.07)


def caps():
    brush.TOP[:] = [0.06, 0.22]
    sculpt.SOFT = 3
    sculpt.bake("caps", [("cap_a", mushrooms(1, 4, 0.75), 480, plain, 0.03), ("cap_b", mushrooms(2, 5, 0.5), 460, plain, 0.025), ("cap_c", mushrooms(3, 2, 1.0), 340, plain, 0.035)], CAP, 512, 8, 0.07)


def ruin():
    sculpt.bake("ruin", [("ring", ring(1), 1500, worn, 0.045), ("steps", steps(2), 500, worn, 0.045), ("pillar_a", pillar(3, 2.2), 420, worn, 0.045), ("pillar_b", pillar(4, 1.0), 300, worn, 0.045), ("fallen", fallen(6), 620, worn, 0.03), ("shrine", shrine(7), 700, worn, 0.03)], HEWN, 1024, 8, 0.12)


def wood():
    sculpt.SOFT = 1
    import sleeper
    sculpt.bake("wood", [("cart", cart(1), 1300, plain, 0.022), ("heap", sleeper.wares(), 1300, plain, 0.022)], WOOD, 1024, 8, 0.06)


if __name__ == "__main__":
    for s in sys.argv[1:] or ("trees", "green", "caps", "ruin", "wood"):
        sculpt.begin()
        globals()[s]()
