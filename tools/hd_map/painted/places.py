"""What makes the places of the painted moor: python3.13 tools/hd_map/painted/places.py [old|abbey|bloom|timber|temple|elder|hamlet|giants].
All stand at z = 0 and look to y < 0, which is the viewer. Bridge piers stand 1.1 deep in water."""
import math
import random
import sys

import brush
from brush import BARK, HEWN, WOOD, plain, sculpt, worn
from sculpt import Vector, bmesh, hewn, hull, limb


def box(bm, r, x0, x1, y0, y1, z0, z1, turn=0.0, lean=0.015, wear=0.06, cut=0.35):
    hewn(bm, r, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), turn, lean, cut, wear)


def prism(bm, pts, z0, z1, inset=0.10):
    """A block over a flat outline, its upper edge worn."""
    mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    small = [(mx + (x - mx) * (1 - inset), my + (y - my) * (1 - inset)) for x, y in pts]
    hull(bm, [Vector((x, y, z)) for x, y in pts for z in (z0, z1 - 0.14)] + [Vector((x, y, z1)) for x, y in small])


def voussoirs(bm, r, centre, q, thick, deep, a0, a1, n, y=0.0):
    for i in range(n):
        a, b = a0 + (a1 - a0) * (i + 0.03) / n, a0 + (a1 - a0) * (i + 0.97) / n
        o, k = q + thick + r.uniform(-0.06, 0.06), q + r.uniform(-0.03, 0.03)
        d = deep / 2 * r.uniform(0.95, 1.08)
        pts = []
        for e in (-1, 1):
            for s, t, u in ((o - 0.07, a, d), (o - 0.07, b, d), (k + 0.05, a, d), (k + 0.05, b, d), (o, a + 0.02 * (a1 > a0), d - 0.09), (o, b, d - 0.09)):
                pts.append(Vector((centre[0] + math.cos(t) * s, y + e * u, centre[1] + math.sin(t) * s)))
        hull(bm, pts)


def pier(seed, left, right, tall=2.2):
    """Of a bridge that fell: a long foot with a nose against the stream, and what is left of the arches on its sides."""
    r = random.Random(seed)
    bm = bmesh.new()
    nose = lambda l, w: [(-w, -l), (0, -l - w * 0.9), (w, -l), (w, l), (0, l + w * 0.9), (-w, l)]
    prism(bm, nose(1.55, 1.15), -1.4, 0.30)
    prism(bm, nose(1.35, 0.95), 0.26, 0.95)
    for z0, z1 in ((0.92, 1.55), (1.52, tall)):
        box(bm, r, -0.90, 0.02, -1.30, 1.30, z0, z1)
        box(bm, r, -0.02, 0.90, -1.28, 1.32, z0, z1)
    for side, n in ((-1, left), (1, right)):
        for i in range(n):
            x0 = 0.85 + i * 0.52
            lift = 0.10 + 0.30 * i - 0.05 * i * i
            box(bm, r, *(sorted((side * x0, side * (x0 + 0.56)))), -1.20, 1.20, tall - 0.75 + lift, tall + 0.05 + lift * 0.45, r.gauss(0, 0.02))
    if left + right > 2:
        box(bm, r, -0.9, 0.55, -1.34, -1.02, tall, tall + 0.42)
        box(bm, r, -0.3, 0.95, 1.02, 1.32, tall, tall + 0.36)
    return bm


def door(seed):
    """Into the barrow: two great uprights, a lintel, the round stone rolled half aside, two steps."""
    r = random.Random(seed)
    bm = bmesh.new()
    box(bm, r, -1.75, -0.82, -0.10, 1.10, -0.2, 2.05, 0.03, 0.02, 0.10)
    box(bm, r, 0.82, 1.75, -0.10, 1.10, -0.2, 2.00, -0.04, 0.02, 0.10)
    box(bm, r, -2.05, 2.10, -0.28, 1.15, 1.98, 2.62, 0.01, 0.01, 0.10)
    box(bm, r, -0.95, 0.95, 0.85, 1.20, -0.2, 2.05)
    hull(bm, [Vector((0.72 + math.cos(a) * q, y, 0.92 + math.sin(a) * q)) for a in [i * 0.3927 for i in range(16)] for y, q in ((-0.42, 0.86), (-0.34, 0.95), (-0.14, 0.95))])
    for q in (0.30, 0.62):  # rings cut into it
        pts = [Vector((0.72 + math.cos(a) * q, -0.44, 0.92 + math.sin(a) * q)) for a in [i * 0.3927 for i in range(17)]]
        limb(bm, pts, [0.055] * 17, 6)
    box(bm, r, -1.9, 1.9, -1.05, 0.0, -0.2, 0.20)
    box(bm, r, -2.3, 2.2, -1.80, -0.9, -0.2, 0.08)
    return bm


def menhir(seed, h, w, lean):
    r = random.Random(seed)
    bm = bmesh.new()
    pts = []
    for z, k in ((-0.3, 1.0), (h * 0.35, 1.05), (h * 0.75, 0.86), (h, 0.46)):
        for i in range(7):
            a = i * 0.898 + r.uniform(-0.15, 0.15)
            pts.append(Vector((math.cos(a) * w * k * r.uniform(0.9, 1.08) + lean * z, math.sin(a) * w * 0.66 * k, z + math.cos(a) * 0.16 * (z > h * 0.9))))
    hull(bm, pts)
    return bm


def arch(seed, broken=False):
    """Pointed, two bays tall, on clustered piers."""
    r = random.Random(seed)
    bm = bmesh.new()
    h, half = 2.9, 1.55
    for side in (-1, 1):
        top = h if not (broken and side > 0) else 1.5
        x = side * (half + 0.42)
        box(bm, r, x - 0.68, x + 0.68, -0.68, 0.68, -0.3, 0.42)
        z = 0.36
        while z < top - 0.1:
            t = min(r.uniform(0.60, 0.80), top - z)
            box(bm, r, x - 0.44, x + 0.44, -0.46, 0.46, z, z + t * 1.02, r.uniform(-0.02, 0.02))
            z += t
        if top == h:
            box(bm, r, x - 0.60, x + 0.60, -0.58, 0.58, h - 0.02, h + 0.30)
    q = half * 1.75
    b = math.acos((q - half) / q)
    voussoirs(bm, r, (q - half, h + 0.25), q, 0.62, 0.86, math.pi, math.pi - b * (1.0 if not broken else 0.66), 6 if not broken else 4)
    if not broken:
        voussoirs(bm, r, (half - q, h + 0.25), q, 0.62, 0.86, 0.0, b, 6)
        box(bm, r, -0.34, 0.34, -0.50, 0.50, h + 0.25 + q * math.sin(b) - 0.05, h + 0.25 + q * math.sin(b) + 0.72)
    return bm


def tower(seed):
    """Its corner still stands, the rest went down like stairs."""
    r = random.Random(seed)
    bm = bmesh.new()
    a = 2.05
    box(bm, r, -a - 0.25, a + 0.25, -a - 0.25, a + 0.25, -0.3, 0.45, 0, 0, 0.03)
    t = 0.80
    for i in range(7):
        z = 0.42 + i * t
        for side in range(4):
            for j in range(4):
                u = -a + (j + 0.5) * a / 2 + (0.25 if i % 2 else -0.25) * (0 < j < 3)
                x, y = ((u, -a), (a, u), (-u, a), (-a, -u))[side]
                high = 5.4 - 1.35 * max(0, (x + a) / 2) - 0.55 * max(0, (a - y) / 2) + r.uniform(-0.35, 0.35)
                if z > high or (side == 0 and j in (1, 2) and i < 2 and abs(u) < 0.9) or (side == 0 and i in (3, 4) and j == 1):
                    continue
                l, d = a / 2 * 1.04, 0.62
                size = (l, d, t * 1.03) if side % 2 == 0 else (d, l, t * 1.03)
                hewn(bm, r, (x, y, z + t / 2), size, r.uniform(-0.02, 0.02), 0.01, 0.3, 0.05)
    box(bm, r, -1.1, 1.1, -a - 0.38, -a + 0.3, 2.0, 2.45)  # over the door
    return bm


def low_wall(seed, l=4.2):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(3):
        x = -l / 2
        while x < l / 2 - 0.2:
            w = min(r.uniform(0.7, 1.15), l / 2 - x)
            if i * 0.62 < 2.1 - 1.3 * (x + l / 2) / l + r.uniform(-0.35, 0.35):
                box(bm, r, x, x + w, -0.38, 0.38, -0.2 + i * 0.62, 0.45 + i * 0.62, r.uniform(-0.03, 0.03))
            x += w
    return bm


def boat(seed):
    bm = bmesh.new()
    n = 9
    rim = []
    for i in range(n):
        u = i / (n - 1) * 2 - 1
        w = 0.62 * (1 - abs(u) ** 2.4) + 0.05
        rim.append((u * 1.75, w, 0.42 + 0.26 * u * u))
    for (x0, w0, z0), (x1, w1, z1) in zip(rim, rim[1:]):
        for s in (-1, 1):
            hull(bm, [Vector(p) for p in ((x0, s * w0, z0), (x1, s * w1, z1), (x0, s * (w0 - 0.10), z0), (x1, s * (w1 - 0.10), z1), (x0 * 0.94, s * w0 * 0.55, -0.12), (x1 * 0.94, s * w1 * 0.55, -0.12), (x0 * 0.94, s * max(0, w0 * 0.55 - 0.10), -0.08), (x1 * 0.94, s * max(0, w1 * 0.55 - 0.10), -0.08))])
        hull(bm, [Vector((x * 0.94, s * w * 0.56, z)) for x, w in ((x0, w0), (x1, w1)) for s in (-1, 1) for z in (-0.14, -0.04)])
    for x in (-0.65, 0.55):
        hull(bm, [Vector((x + a, y, z)) for a in (-0.14, 0.14) for y in (-0.52, 0.52) for z in (0.24, 0.33)])
    limb(bm, [Vector((-0.9, -0.3, 0.42)), Vector((1.1, 0.35, 0.50))], [0.045, 0.045], 6)
    hull(bm, [Vector((1.1 + a, 0.35 + b, 0.50 + z)) for a in (0, 0.5) for b in (-0.10, 0.16) for z in (-0.03, 0.03)])
    return bm


def lantern(seed):
    """A bent post and a lamp."""
    bm = bmesh.new()
    limb(bm, [Vector((0, 0, -0.2)), Vector((0.04, 0, 1.1)), Vector((-0.02, 0, 2.05))], [0.13, 0.10, 0.09], 7)
    limb(bm, [Vector((-0.10, 0, 1.90)), Vector((0.40, 0, 2.08)), Vector((0.78, 0, 1.98))], [0.07, 0.06, 0.05], 6)
    for z, q in ((1.84, 0.10), (1.72, 0.24), (1.36, 0.19), (1.28, 0.10)):
        hull(bm, [Vector((0.74 + math.cos(a) * q, math.sin(a) * q, z + d)) for a in [i * 1.047 for i in range(6)] for d in (0, 0.07)])
    for i in range(4):
        a = i * 1.571 + 0.78
        limb(bm, [Vector((0.74 + math.cos(a) * 0.19, math.sin(a) * 0.19, 1.34)), Vector((0.74 + math.cos(a) * 0.21, math.sin(a) * 0.21, 1.74))], [0.035, 0.035], 5)
    hull(bm, [Vector((0.74 + math.cos(a) * 0.12, math.sin(a) * 0.12, z)) for a in [i * 1.047 for i in range(6)] for z in (1.38, 1.70)])
    return bm


def log(seed):
    r = random.Random(seed)
    bm = bmesh.new()
    limb(bm, [Vector((-2.2, 0, 0.05)), Vector((-0.6, 0.15, 0.22)), Vector((1.0, 0, 0.30)), Vector((2.1, -0.2, 0.15))], [0.42, 0.40, 0.33, 0.22], 10)
    for x, y, z, q in ((-0.4, 0.75, 0.85, 0.12), (0.9, -0.7, 0.70, 0.10), (1.5, 0.45, 0.95, 0.08)):
        limb(bm, [Vector((x - 0.3, 0.05, 0.25)), Vector((x, y * 0.6, z * 0.7)), Vector((x + 0.25, y, z))], [q * 1.3, q, q * 0.5], 7)
    for i in range(6):
        a = i * 1.047
        limb(bm, [Vector((-2.0, 0, 0.1)), Vector((-2.45, math.cos(a) * 0.45, 0.12 + math.sin(a) * 0.40)), Vector((-2.6, math.cos(a) * 0.95, 0.15 + math.sin(a) * 0.75))], [0.20, 0.13, 0.05], 6)
    return bm


def lilies(seed, n):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        a, d = i * 2.4 + r.random(), 0 if i == 0 else r.uniform(0.5, 1.1)
        c, s = Vector((math.cos(a) * d, math.sin(a) * d, 0.05)), r.uniform(0.20, 0.30)
        for ring, (m, up, k) in enumerate(((8, 0.35, 1.0), (6, 0.85, 0.72))):
            for j in range(m):
                b = j * 6.283 / m + ring * 0.4
                w = Vector((math.cos(b), math.sin(b), 0))
                side = Vector((-w.y, w.x, 0))
                tip = c + w * s * k + Vector((0, 0, s * up * k))
                mid = c + w * s * k * 0.55 + Vector((0, 0, s * up * k * 0.35))
                hull(bm, [c, c + Vector((0, 0, 0.05)), mid + side * s * 0.22, mid - side * s * 0.22, mid + Vector((0, 0, 0.04)), tip, tip + Vector((0, 0, 0.02))])
    return bm


def ring_steps(bm, r, q0, q1, z0, z1, n, gone=()):
    for i in range(n):
        if i in gone:
            continue
        a, b = 6.28319 * (i + 0.02) / n, 6.28319 * (i + 0.98) / n
        d = r.uniform(-0.05, 0.03)
        pts = [Vector((math.cos(t) * q, math.sin(t) * q, z)) for t in (a, (a + b) / 2, b) for q, z in ((q0, z0), (q1, z0), (q0, z1 + d), (q1 - 0.10, z1 + d), (q1, z1 + d - 0.10))]
        hull(bm, pts)


def rotunda(seed):
    """The temple in the lake: steps, a ring of columns, a third of its dome."""
    r = random.Random(seed)
    bm = bmesh.new()
    ring_steps(bm, r, 3.7, 4.9, -1.2, 0.25, 18, (3, 4, 12))
    ring_steps(bm, r, 2.9, 4.0, -1.2, 0.60, 16, (3,))
    hull(bm, [Vector((math.cos(i * 0.3927) * q, math.sin(i * 0.3927) * q, z)) for i in range(16) for q, z in ((3.05, -1.0), (3.05, 0.80), (2.95, 0.92))])
    n = 9
    for i in range(n):
        a = 6.28319 * i / n + 0.35
        c = Vector((math.cos(a) * 2.45, math.sin(a) * 2.45, 0))
        h = {5: 1.0, 6: 1.5, 7: 0.7, 4: 2.1}.get(i, 2.75)
        hewn(bm, r, c + Vector((0, 0, 1.02)), (0.86, 0.86, 0.34), a, 0.01, 0.3, 0.06)
        limb(bm, [c + Vector((0, 0, 1.1)), c + Vector((0, 0, 1.1 + h * 0.5)), c + Vector((0, 0, 1.1 + h))], [0.33, 0.32, 0.28], 9)
        if h > 2.7:
            hewn(bm, r, c + Vector((0, 0, 1.15 + h)), (0.84, 0.84, 0.26), a, 0.01, 0.2, 0.06)
    for i in range(-5, 14):  # what the standing ones carry
        a, b = 0.35 + 6.28319 * (i + 0.02) / (n * 4), 0.35 + 6.28319 * (i + 0.98) / (n * 4)
        if i < 13:
            hull(bm, [Vector((math.cos(t) * q, math.sin(t) * q, z)) for t in (a, b) for q in (2.05, 2.92) for z in (3.98, 4.50)])
        for k, (e0, e1) in enumerate(((0.0, 0.36), (0.36, 0.72), (0.72, 1.05))):
            if abs(i - 4) < 8 - k * 2.6 + r.uniform(-0.8, 0.8):
                hull(bm, [Vector((math.cos(t) * q * math.cos(e), math.sin(t) * q * math.cos(e), 4.48 + q * 0.72 * math.sin(e))) for t in (a, b) for e in (e0, e1) for q in (2.35, 2.72)])
    for x, y, t in ((-3.9, -2.3, 0.4), (-2.9, -4.3, 1.2), (3.6, -3.6, 2.2)):  # drums that fell
        d = Vector((math.cos(t), math.sin(t), 0.05))
        limb(bm, [Vector((x, y, 0.0)) - d * 0.55, Vector((x, y, 0.0)) + d * 0.55], [0.36, 0.34], 9)
    return bm


def temple():
    sculpt.bake("temple", [("rotunda", rotunda(1), 3600, worn, 0.05)], ("#c2b595", "#8f8b82", "#60607c", "#e6d8b4", "#6a8244", "#98aa52"), 2048, 8, 0.14)


def hollow(seed):
    """What is left of the oldest tree: a hollow stump one could live in, its roots over everything."""
    r = random.Random(seed)
    bm = bmesh.new()
    n = 19
    for i in range(n):  # a wall of wood, torn off in splinters
        a = 6.28319 * (i + r.uniform(-0.2, 0.2)) / n
        c, s = math.cos(a), math.sin(a)
        h = 2.3 - 0.35 * math.sin(a) + 0.45 * math.cos(a) + r.uniform(-0.25, 0.25)  # lower behind, where it would hide somebody
        front = abs((a - 4.9 + math.pi) % 6.28319 - math.pi)  # one can look in from the front
        if front < 0.55:
            h = 0.7 + front * 1.6
        limb(bm, [Vector((c * 2.0, s * 1.8, -0.3)), Vector((c * 1.58, s * 1.42, h * 0.35)), Vector((c * 1.40, s * 1.26, h * 0.75)), Vector((c * 1.44, s * 1.28, h)), Vector((c * 1.52, s * 1.34, h + r.uniform(0.25, 0.75)))], [0.62, 0.48, 0.40, 0.27, 0.03], 7)
    for i in range(15):
        a = 6.28319 * i / 15 + r.uniform(-0.15, 0.15)
        c, s = math.cos(a), math.sin(a)
        l = r.uniform(3.2, 7.2) * (0.42 + 0.58 * abs(c))  # the ground is longer than it is deep
        b = r.uniform(-0.9, 0.9)
        pts = []
        for k in range(7):
            u = k / 6
            q = 1.5 + (l - 1.0) * u
            z = 1.05 * (1 - u) ** 2.2 + (0.30 * math.sin(u * 7 + i) if 0 < k < 6 else 0) - 0.30 * u
            pts.append(Vector((c * q - s * b * u * u * 1.6, s * q + c * b * u * u * 0.7, z)))
        fat = [0.62 * (1 - 0.82 * k / 6) for k in range(7)]
        limb(bm, pts, fat, 8)
        side = Vector((-s, c, 0))
        for turn in (-1.15, -0.40, 0.35, 1.10):  # cords of bark along it
            way = turn + r.uniform(-0.12, 0.12)
            first, last = r.choice((0, 0, 1)), r.choice((4, 5, 6))
            limb(bm, [pts[k] + (side * math.sin(way + 0.10 * k) + Vector((0, 0, math.cos(way + 0.10 * k)))) * fat[k] * 0.93 for k in range(first, last + 1)], [(0.17 if first < k < last else 0.07) * (1 - 0.10 * k) for k in range(first, last + 1)], 6)
    limb(bm, [Vector((1.35, -0.1, 1.5)), Vector((2.3, -0.5, 2.1)), Vector((3.2, -0.9, 2.0))], [0.50, 0.34, 0.20], 8)  # the branch that lives
    for i in range(44):  # furrows: cords of bark that run from the rim into the roots
        a = 6.28319 * (i + r.uniform(-0.3, 0.3)) / 44
        if abs((a - 4.9 + math.pi) % 6.28319 - math.pi) < 0.5:
            continue
        c, s = math.cos(a), math.sin(a)
        b = a + r.uniform(-0.10, 0.10)
        limb(bm, [Vector((c * 2.45, s * 2.25, 0.10)), Vector((math.cos(b) * 2.06, math.sin(b) * 1.90, 0.75)), Vector((c * 1.82, s * 1.68, r.uniform(1.5, 2.0)))], [0.15, 0.12, 0.05], 5)
    return bm


def snag(seed):
    r = random.Random(seed)
    bm = bmesh.new()
    limb(bm, [Vector((0, 0, -0.6)), Vector((0.15, 0, 1.2)), Vector((-0.1, 0.1, 2.5)), Vector((0.25, 0.1, 3.5))], [0.46, 0.36, 0.26, 0.10], 9)
    for i in range(6):
        a, z = r.random() * 6.28, r.uniform(1.0, 2.9)
        l = r.uniform(0.7, 1.5)
        d = Vector((math.cos(a), math.sin(a), 0))
        limb(bm, [Vector((0.05, 0.05, z)), d * l * 0.55 + Vector((0, 0, z + 0.25)), d * l + Vector((0, 0, z + r.uniform(0.3, 0.9)))], [0.14, 0.09, 0.03], 6)
    for i in range(6):
        a = i * 1.047
        limb(bm, [Vector((math.cos(a) * 0.3, math.sin(a) * 0.3, 0.3)), Vector((math.cos(a) * 1.0, math.sin(a) * 1.0, -0.4))], [0.26, 0.10], 6)
    return bm


def elder():
    brush.PALE = [2.3, 3.2, "#d8bd90"]
    sculpt.SOFT = 4
    sculpt.bake("snags", [("snag_a", snag(2), 480, plain, 0.035), ("snag_b", snag(5), 480, plain, 0.035)], BARK, 1024, 8, 0.12)
    sculpt.begin()
    brush.ROUND = True
    sculpt.SOFT = 2
    sculpt.bake("elder", [("hollow", hollow(1), 3600, plain, 0.045)], BARK, 2048, 8, 0.12)
    brush.ROUND, brush.PALE = False, []


def planks(seed, n):
    """A way of boards on posts, some gone."""
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        y = (i - n / 2) * 0.46
        if r.random() < 0.13:
            continue
        hewn(bm, r, (r.uniform(-0.10, 0.10), y, 0.30 + r.uniform(-0.03, 0.03)), (2.0 + r.uniform(-0.2, 0.25), 0.40, 0.12), r.gauss(0, 0.05), 0.03, 0.2, 0.05)
    for s in (-1, 1):
        limb(bm, [Vector((s * 0.72, -n * 0.23, 0.17)), Vector((s * 0.72, n * 0.22, 0.17))], [0.09, 0.09], 6)
        for i in range(0, n, 3):
            y = (i - n / 2) * 0.46
            limb(bm, [Vector((s * 0.90, y, -0.9)), Vector((s * (0.90 + r.uniform(-0.06, 0.10)), y, r.uniform(0.45, 0.85)))], [0.12, 0.11], 7)
    return bm


def hut(seed):
    """A woodcutter's: log walls, a steep roof of boards, his wood beside it."""
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(6):
        z = 0.15 + i * 0.30
        for y in (-1.25, 1.25):
            if y < 0 and i < 5:
                limb(bm, [Vector((-1.85, y, z)), Vector((-0.45, y, z))], [0.17, 0.16], 7)
                limb(bm, [Vector((0.45, y, z)), Vector((1.85, y, z))], [0.17, 0.16], 7)
            else:
                limb(bm, [Vector((-1.85, y, z)), Vector((1.85, y, z))], [0.17, 0.16], 7)
        for x in (-1.6, 1.6):
            limb(bm, [Vector((x, -1.5, z + 0.12)), Vector((x, 1.5, z + 0.12))], [0.16, 0.17], 7)
    hull(bm, [Vector((x, 0.95, z)) for x in (-1.5, 1.5) for z in (0, 1.9)] + [Vector((x, 1.15, z)) for x in (-1.5, 1.5) for z in (0, 1.9)])
    for s in (-1, 1):
        for i in range(7):
            x = -2.1 + i * 0.62
            d = r.uniform(-0.10, 0.10)
            hull(bm, [Vector((x + a, s * y, z + t)) for a in (0, 0.60) for y, z in ((0.0, 3.25), (1.95 + d, 1.62)) for t in (0, 0.13)])
    limb(bm, [Vector((-2.2, 0, 3.32)), Vector((2.3, 0, 3.30))], [0.14, 0.13], 7)
    for i, (x, z) in enumerate(((0, 0.2), (0.42, 0.2), (0.84, 0.2), (0.21, 0.54), (0.63, 0.54), (0.42, 0.88))):
        limb(bm, [Vector((2.75 + x, -1.1, z)), Vector((2.75 + x, 0.7 + r.uniform(-0.1, 0.1), z))], [0.21, 0.21], 8)
    return bm


def sails(seed):
    """Cap and wings of the mill; its tower is in `old`."""
    r = random.Random(seed)
    bm = bmesh.new()
    hull(bm, [Vector((math.cos(i * 0.628) * q, math.sin(i * 0.628) * q, z)) for i in range(10) for q, z in ((1.75, 4.2), (1.68, 4.42), (0.30, 5.7))])
    limb(bm, [Vector((0, -0.6, 4.75)), Vector((0, -2.15, 4.75))], [0.20, 0.17], 8)
    for i in range(4):
        a = 0.5 + i * 1.571
        d, s = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
        l = (3.1, 3.0, 1.5, 2.9)[i]
        o = Vector((0, -2.05, 4.75))
        limb(bm, [o, o + d * l], [0.11, 0.07], 6)
        for k in range(int(l / 0.5)):
            if r.random() < 0.85:
                q = o + d * (0.65 + k * 0.5)
                if 0.65 + k * 0.5 < l:
                    limb(bm, [q, q + s * 0.78], [0.045, 0.04], 5)
        limb(bm, [o + d * 0.6 + s * 0.76, o + d * (l - 0.1) + s * 0.76], [0.05, 0.05], 5)
    return bm


def mill(seed):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(6):
        q0, q1 = 2.0 - i * 0.10, 1.94 - i * 0.10
        n = 9
        for j in range(n):
            a, b = 6.28319 * (j + 0.5 * (i % 2) + 0.01) / n, 6.28319 * (j + 0.5 * (i % 2) + 0.99) / n
            mid = (a + b) / 2 % 6.283
            if i < 2 and abs(mid - 4.71) < 0.35:
                continue
            o = r.uniform(-0.04, 0.05)
            hull(bm, [Vector((math.cos(t) * (q + o), math.sin(t) * (q + o), z)) for t in (a, (a + b) / 2, b) for q, z in ((q0, i * 0.72), (q1, i * 0.72 + 0.72), (q0 - 0.5, i * 0.72), (q1 - 0.5, i * 0.72 + 0.72))])
    hull(bm, [Vector((math.cos(i * 0.628) * 1.2, math.sin(i * 0.628) * 1.2, z)) for i in range(10) for z in (0, 4.2)])
    return bm


def hamlet():
    sculpt.SOFT = 2
    sculpt.bake("hamlet", [("hut", hut(1), 1800, plain, 0.032), ("sails", sails(2), 1100, plain, 0.030), ("planks_a", planks(3, 11), 700, plain, 0.028), ("planks_b", planks(4, 7), 480, plain, 0.028)], WOOD, 2048, 8, 0.08)


def spotted(seed, n, size):
    """Broad hats with a brim that curls and warts in rings."""
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        a = i * 2.2 + r.uniform(-0.4, 0.4)
        d = 0 if i == 0 else size * r.uniform(0.85, 1.25)
        s = size * (1 if i == 0 else r.uniform(0.35, 0.62))
        c = Vector((math.cos(a) * d, math.sin(a) * d, 0))
        top = c + Vector((math.cos(a) * 0.12 * s, math.sin(a) * 0.12 * s, s * r.uniform(0.75, 1.05)))
        limb(bm, [c - Vector((0, 0, 0.3)), c.lerp(top, 0.5), top], [s * 0.24, s * 0.16, s * 0.14], 9)
        hull(bm, [top + Vector((math.cos(j * 0.5236) * q * s, math.sin(j * 0.5236) * q * s, z * s)) for j in range(12) for z, q in ((-0.10, 0.70), (0.0, 0.78), (0.14, 0.68), (0.26, 0.40), (0.31, 0.14))])
        for ring, (q, z, m) in enumerate(((0.0, 0.31, 1), (0.34, 0.27, 5), (0.58, 0.17, 8))):
            for j in range(m):
                b = j * 6.28319 / m + ring + r.uniform(-0.25, 0.25)
                e = s * r.uniform(0.07, 0.12)
                o = top + Vector((math.cos(b) * q * s, math.sin(b) * q * s, z * s))
                hull(bm, [o + Vector((math.cos(k * 1.047) * e, math.sin(k * 1.047) * e, y)) for k in range(6) for y in (-0.05, 0.05 * s + 0.02)])
    return bm


def giants():
    """Mushrooms as tall as an archer."""
    brush.TOP[:] = [0.06, 0.22]
    sculpt.SOFT = 5
    sculpt.bake("giants", [("cap_d", spotted(4, 4, 1.45), 820, plain, 0.05), ("cap_e", spotted(5, 3, 1.15), 640, plain, 0.045)], ("#b9857a", "#d3c5a4", "#77688a", "#f0dfbf", None, None), 1024, 8, 0.10)


def old():
    sculpt.bake("old", [("pier_a", pier(1, 3, 2), 900, worn, 0.045), ("pier_b", pier(2, 1, 4), 900, worn, 0.045), ("pier_c", pier(3, 0, 0, 1.5), 600, worn, 0.045), ("door", door(4), 1100, worn, 0.035),
        ("menhir_a", menhir(5, 2.6, 0.62, 0.05), 180, worn, 0.045), ("menhir_b", menhir(6, 1.9, 0.72, -0.10), 170, worn, 0.045), ("menhir_c", menhir(7, 3.1, 0.55, 0.02), 190, worn, 0.045), ("mill", mill(8), 900, worn, 0.05)], HEWN, 2048, 8, 0.12)


def abbey():
    sculpt.bake("abbey", [("arch", arch(1), 1100, worn, 0.045), ("arch_b", arch(2, True), 750, worn, 0.045), ("tower", tower(3), 1900, worn, 0.05), ("low_a", low_wall(4), 520, worn, 0.045), ("low_b", low_wall(5, 3.0), 400, worn, 0.045)], HEWN, 2048, 8, 0.12)


def bloom():
    sculpt.SOFT = 1
    sculpt.bake("bloom", [("lily_a", lilies(1, 4), 420, plain, 0.016), ("lily_b", lilies(2, 2), 240, plain, 0.016)], ("#f2ecd8", "#d8c3cc", "#8f7f9c", "#fff8e6", None, None), 512, 8, 0.05)


def timber():
    sculpt.SOFT = 1
    sculpt.bake("timber", [("boat", boat(1), 700, plain, 0.022), ("lantern", lantern(2), 520, plain, 0.018), ("log", log(3), 620, plain, 0.03)], WOOD, 1024, 8, 0.06)


for s in sys.argv[1:] or ("old", "abbey", "bloom", "timber", "temple", "elder", "hamlet", "giants"):
    sculpt.begin()
    globals()[s]()
