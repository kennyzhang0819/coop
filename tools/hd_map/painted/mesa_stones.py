"""Sandstone of the painted mesa, in beds, and what people once put there: python3.13 tools/hd_map/painted/mesa_stones.py
[rocks|stones|old|sun|fire|cloth|palms|dry|cactus] -> art3d/hd/painted_mesa/. Names and measures as in stones.py."""
import math
import random
import sys

import brush
from brush import BARK, plain, sculpt
from sculpt import Vector, bmesh, hewn, hull, limb

sculpt.kit.target("painted_mesa")
BEDS = ("#dd9a68", "#b3573c", "#3c5f7a", "#f8d29a", None, None)
CUT = ("#f0d9ab", "#d2a67a", "#74608a", "#fdefc8", None, None)


def worn(v, n):
    return 0.07 * sculpt.noise.noise(v * 0.9) + 0.018 * sculpt.noise.noise(Vector((v.x * 0.7, v.y * 0.7, v.z * 5.0)))


def slab(bm, r, at, w, d, t, turn=0.0):
    """A bed as wind leaves it: no corner, its rim drawn in above and below."""
    n = 13
    pts = []
    grow = [r.uniform(0.90, 1.06) for _ in range(n)]
    for i in range(n):
        a = i * 6.28319 / n + r.uniform(-0.1, 0.1)
        x, y = math.cos(a), math.sin(a)
        k = (abs(x) ** 3.6 + abs(y) ** 3.6) ** (-1 / 3.6) * grow[i]
        for z, q in ((-0.5, 0.90), (-0.18, 1.0), (0.22, 1.0), (0.5, 0.91)):
            pts.append(Vector((at[0] + (x * math.cos(turn) - y * math.sin(turn)) * k * q * w / 2, at[1] + (x * math.sin(turn) + y * math.cos(turn)) * k * q * d / 2, at[2] + z * t)))
    hull(bm, pts)


def beds(seed, w, h, lean, deep=1.5, thick=(0.55, 1.05)):
    """Layers that lie on each other, hard ones standing out over soft ones, all rounded by wind and sand."""
    r = random.Random(seed)
    bm = bmesh.new()
    z, i = -0.25, r.randrange(2)
    while z < h - 0.05:
        t = r.uniform(*thick) * (1.15 if i % 2 else 0.62)
        t = h - z if h - z - t < 0.25 else t
        k = max(0.0, (z + t / 2) / h)
        front = -lean * (1 - k) + (0.0 if i % 2 else 0.20) + r.uniform(-0.09, 0.09)
        m = 1 if w < 2.4 or r.random() < 0.7 else 2
        cut = 0.5 + r.uniform(-0.25, 0.25)
        for a, b in ([(0, 1)] if m == 1 else [(0, cut), (cut, 1)]):
            o = r.uniform(-0.10, 0.10) if m == 2 else 0.0
            slab(bm, r, ((a + b) / 2 * w - w / 2, front + o + deep / 2, z + t / 2), (b - a) * w * 1.10, deep, t * 1.14, r.gauss(0, 0.06))
        z += t
        i += 1
    hull(bm, [Vector((x * w * 0.47, y, q)) for x in (-1, 1) for y, q in ((0.35, -0.2), (deep, -0.2), (0.40, h - 0.30), (deep, h - 0.22))])
    return bm


def rocks():
    brush.BANDS = "#d08a4c"
    brush.HIGH = [0.1, 1.6]
    brush.TOP = [0.42, 0.62]
    sculpt.SOFT = 5
    made = [(f"block_{n}", beds(s, w, 2.04, 1.35, 1.4), 460, worn, 0.05) for n, s, w in (("a", 1, 2.6), ("b", 2, 3.0), ("c", 3, 2.8), ("d", 4, 2.5), ("e", 5, 3.1))]
    made += [(f"wall_{n}", beds(s, 3.6, h, lean, 1.9), t, worn, 0.06) for n, s, h, lean, t in (("a", 11, 3.0, 0.7, 560), ("b", 12, 3.8, 0.8, 620), ("c", 13, 2.4, 0.6, 500), ("d", 14, 5.4, 1.0, 760))]
    made += [(f"bank_{n}", beds(s, 2.4, 1.72, 0.55, 1.2, (0.35, 0.6)), 360, worn, 0.05) for n, s in (("a", 21), ("b", 22), ("c", 23))]
    sculpt.bake("rocks", made, BEDS, 2048, 8, 0.16)


def stones():
    from stones import round_stone, scree
    brush.BANDS, brush.HIGH = "#d08a4c", []
    sculpt.bake("stones", [("stone_a", round_stone(31), 170, worn), ("stone_b", round_stone(32, 1.0), 180, worn), ("stone_c", round_stone(33, 0.5, 1.4), 170, worn),
        ("scree_a", scree(41, 8), 420, worn, 0.035), ("scree_b", scree(42, 6), 340, worn, 0.035), ("scree_c", scree(43, 10), 480, worn, 0.035)], BEDS, 1024, 8, 0.12)


def pylon(seed, h=4.6, whole=True):
    """A gate post of the old ones: it narrows upwards, a groove round it where the cloth is tied, a stepped head."""
    r = random.Random(seed)
    bm = bmesh.new()
    hewn(bm, r, (0, 0, 0.18), (2.3, 2.1, 0.75), 0, 0.01, 0.4, 0.06)
    z, w = 0.5, 1.62
    while z < (h if whole else h * 0.55):
        t = r.uniform(0.62, 0.85)
        for s in (-1, 1):
            hewn(bm, r, (s * w * 0.25, r.uniform(-0.03, 0.03), z + t / 2), (w * 0.52, w * 0.92, t * 1.03), r.uniform(-0.02, 0.02), 0.01, 0.35, 0.06)
        z += t
        w -= 0.075
    if whole:
        for k, (a, t) in enumerate(((1.30, 0.30), (1.62, 0.34), (1.05, 0.32))):
            hewn(bm, r, (0, 0, z + t / 2), (w * a, w * a * 0.95, t * 1.05), 0, 0.01, 0.3, 0.06)
            z += t
    return bm


def cap(post):
    """Gold on a post's head, and a collar of it lower down."""
    top = max(v.co.z for v in post.verts)
    bm = bmesh.new()
    hull(bm, [Vector((x * 0.62, y * 0.58, top - 0.05)) for x in (-1, 1) for y in (-1, 1)] + [Vector((x * 0.50, y * 0.46, top + 0.18)) for x in (-1, 1) for y in (-1, 1)] + [Vector((0, 0, top + 0.75))])
    return bm


def sun_disc(seed):
    """It stood over a gate once: a ring of rays about an eye, a third of it gone, leaning in the sand."""
    r = random.Random(seed)
    bm = bmesh.new()
    face = lambda q, a0, a1, y0, y1, k0=0.0: [Vector((math.cos(a) * s, y, math.sin(a) * s)) for a in (a0, (a0 + a1) / 2, a1) for s in (k0, q) for y in (y0, y1)]
    for i in range(12):
        a0, a1 = i * 0.5236 + 0.02, (i + 1) * 0.5236 - 0.02
        if i in (0, 1, 2):
            continue
        hull(bm, face(1.35, a0, a1, -0.20, 0.25, 0.60))
        mid = (a0 + a1) / 2
        hull(bm, [Vector((math.cos(a) * s, y, math.sin(a) * s)) for a, s in ((a0 + 0.07, 1.30), (a1 - 0.07, 1.30), (mid, 2.05 if i % 2 else 1.75)) for y in (-0.10, 0.20)])
    hull(bm, [Vector((math.cos(i * 0.3927) * s, y, math.sin(i * 0.3927) * s)) for i in range(16) for s, y in ((0.74, 0.22), (0.74, -0.16), (0.52, -0.30))])
    hull(bm, [Vector((math.cos(i * 0.5236) * s, y, math.sin(i * 0.5236) * s * 0.6)) for i in range(12) for s, y in ((0.34, -0.28), (0.20, -0.44))])
    return bm


def jar(seed, s):
    bm = bmesh.new()
    limb(bm, [Vector((0, 0, z * s)) for z in (0, 0.12, 0.42, 0.72, 0.86, 0.98)], [q * s for q in (0.20, 0.32, 0.46, 0.36, 0.20, 0.27)], 12)
    return bm


def bowl(seed):
    r = random.Random(seed)
    bm = bmesh.new()
    hewn(bm, r, (0, 0, 0.12), (0.85, 0.85, 0.5), 0, 0.01, 0.4, 0.06)
    limb(bm, [Vector((0, 0, z)) for z in (0.3, 0.62, 0.72, 0.92, 1.0)], [0.22, 0.19, 0.42, 0.60, 0.58], 12)
    return bm


def old():
    sculpt.SOFT = 3
    brush.BANDS = ""
    sculpt.bake("old", [("pylon", pylon(1), 900, worn, 0.045), ("pylon_b", pylon(2, whole=False), 620, worn, 0.045), ("bowl", bowl(4), 260, plain, 0.03),
        ("jar_a", jar(5, 1.0), 200, plain, 0.03), ("jar_b", jar(6, 0.7), 170, plain, 0.025)], CUT, 2048, 8, 0.10)


def sun():
    """Gilded once; the gold holds where sand does not rub."""
    sculpt.SOFT = 3
    sculpt.bake("sun", [("disc", sun_disc(3), 1000, worn, 0.035), ("cap", cap(pylon(1)), 120, plain, 0.03)], ("#f2c766", "#d2913f", "#70487a", "#ffe9a6", None, None), 1024, 8, 0.10)


def fire():
    """Flames as one body, for the bowls."""
    sculpt.SOFT = 9
    r = random.Random(9)
    bm = bmesh.new()
    for x, y, h, q in ((0, 0, 1.25, 0.34), (0.24, -0.10, 0.75, 0.24)):
        a = r.uniform(-1, 1)
        limb(bm, [Vector((x + 0.10 * math.sin(k * 1.7 + a) * k / 3, y, 0.92 + h * 1.25 * k / 5)) for k in range(6)], [q * s for s in (0.8, 1.1, 0.95, 0.62, 0.30, 0.05)], 8)
    brush.HIGH = []
    sculpt.bake("fire", [("fire", bm, 700, plain, 0.025)], ("#ffcf5e", "#ff9d34", "#ff7c26", "#fff0b0", None, None), 512, 8, 0.05)


def cloth():
    """Bands round the posts, their ends in the wind; an awning."""
    sculpt.SOFT = 2
    r = random.Random(4)
    band = bmesh.new()
    for z, w in ((3.05, 1.50), (3.32, 1.46)):
        pts = [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]
        for (a, b), (c, d) in zip(pts, pts[1:]):
            limb(band, [Vector((a * w / 2, b * w * 0.47, z)), Vector((c * w / 2, d * w * 0.47, z + 0.02))], [0.16, 0.16], 6, 0.6)
    for x, l in ((-0.38, 1.9), (0.02, 2.4), (0.40, 1.6)):
        path = [Vector((x + 0.10 * math.sin(k * 1.3 + x * 5), -0.93 - 0.07 * k, 3.1 - l * k / 5)) for k in range(6)]
        for p, q in zip(path, path[1:]):
            hull(band, [o + Vector((s * 0.15, y, 0)) for o in (p, q) for s in (-1, 1) for y in (-0.03, 0.03)])
    sculpt.bake("cloth", [("band", band, 620, plain, 0.03)], ("#62b9ac", "#3d8f92", "#3c4f86", "#a8dccb", None, None), 1024, 8, 0.06)


def palms():
    """Trunks; their fronds are `palm_*` of leaves.py."""
    made = []
    for n, h, lean in (("palm_a", 4.3, 0.7), ("palm_b", 3.2, -0.5)):
        r = random.Random(h)
        bm = bmesh.new()
        k = 9
        path = [Vector((lean * (i / k) ** 1.8, 0.12 * math.sin(i), h * i / k - 0.2)) for i in range(k + 1)]
        limb(bm, path, [0.36 - 0.016 * i for i in range(k + 1)], 9)
        for i in range(1, k + 1):  # rings of old stalks
            p = path[i]
            limb(bm, [p - Vector((0, 0, 0.16)), p + Vector((0, 0, 0.05))], [0.30 - 0.014 * i, 0.44 - 0.016 * i], 9)
        for i in range(6):
            a = i * 1.047
            limb(bm, [Vector((math.cos(a) * 0.2, math.sin(a) * 0.2, 0.25)), Vector((math.cos(a) * 0.75, math.sin(a) * 0.75, -0.2))], [0.22, 0.08], 6)
        made.append((n, bm, 520, plain, 0.035))
    sculpt.bake("palms", made, BARK, 1024, 8, 0.08)


def thorn(seed, h):
    """Dry since long: a bent trunk, few thick arms, all swept one way by the wind."""
    r = random.Random(seed)
    bm = bmesh.new()
    trunk = [Vector((0.10 * k * k / 4, 0.10 * math.sin(k * 1.4 + seed), h * k / 5 - 0.15)) for k in range(6)]
    limb(bm, trunk, [0.25, 0.20, 0.17, 0.14, 0.10, 0.05], 8)
    for i in range(5):
        p = trunk[2 + i % 3]
        a = i * 1.257 + r.uniform(-0.3, 0.3)
        d = Vector((math.cos(a) + 0.55, math.sin(a) * 0.9, 0)) * h * 0.30
        q = p + d * 0.55 + Vector((0, 0, 0.26 * h * 0.5))
        e = p + d + Vector((0, 0, 0.26 * h * r.uniform(0.7, 1.1)))
        limb(bm, [p, q, e], [0.11, 0.085, 0.035], 7)
        for s in (-1, 1):
            limb(bm, [q, q + Vector((d.x * 0.35 - d.y * 0.45 * s, d.y * 0.35 + d.x * 0.45 * s, 0.20 * h * 0.5))], [0.065, 0.022], 6)
    for i in range(4):
        a = i * 1.571 + 0.4
        limb(bm, [Vector((0, 0, 0.18)), Vector((math.cos(a) * 0.55, math.sin(a) * 0.55, -0.12))], [0.17, 0.06], 6)
    return bm


def dry():
    sculpt.SOFT = 4
    sculpt.bake("dry", [("thorn_a", thorn(3, 2.6), 760, plain, 0.028), ("thorn_b", thorn(8, 1.9), 640, plain, 0.026)], ("#c9a584", "#8f6a58", "#46506c", "#ecd0a2", None, None), 1024, 8, 0.07)


def ribbed(bm, path, radii, n=9):
    """A fleshy column with deep furrows, round at its end."""
    rows = []
    for p, q in zip(path, radii):
        rows.append([bm.verts.new(p + Vector((math.cos(k * 3.14159 / n), math.sin(k * 3.14159 / n), 0)) * q * (1.0 if k % 2 else 0.78)) for k in range(n * 2)])
    for a, b in zip(rows, rows[1:]):
        for k in range(n * 2):
            bm.faces.new([a[k], a[(k + 1) % (n * 2)], b[(k + 1) % (n * 2)], b[k]])
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])


def cactus():
    sculpt.SOFT = 2
    made = []
    for name, h, arms in (("cactus_a", 2.5, ((0.9, 1, 1.0), (1.3, -1, 0.7))), ("cactus_b", 1.6, ((0.6, -1, 0.6),))):
        bm = bmesh.new()
        up = lambda x, y, z0, z1, q: ribbed(bm, [Vector((x, y, z0 + (z1 - z0) * k)) for k in (0, 0.3, 0.7, 0.88, 0.97, 1.0)], [q * s for s in (0.88, 1.0, 1.0, 0.85, 0.5, 0.18)])
        up(0, 0, -0.15, h, 0.33)
        for z, s, l in arms:
            limb(bm, [Vector((0, 0, z)), Vector((s * 0.45, 0, z + 0.02)), Vector((s * 0.66, 0, z + 0.25))], [0.19, 0.20, 0.20], 9)
            up(s * 0.66, 0, z + 0.1, z + 0.1 + l, 0.23)
        made.append((name, bm, 640, plain, 0.026))
    bm = bmesh.new()
    for x, y, q in ((0, 0, 0.46), (0.68, 0.18, 0.33), (0.25, -0.58, 0.28)):
        ribbed(bm, [Vector((x, y, q * z)) for z in (-0.2, 0.3, 0.8, 1.2, 1.45, 1.52)], [q * s for s in (0.75, 1.0, 1.0, 0.78, 0.42, 0.15)])
    made.append(("barrel", bm, 560, plain, 0.024))
    sculpt.bake("cactus", made, ("#9dbb6c", "#5f9168", "#2c5f6c", "#d3e097", None, None), 1024, 8, 0.07)


for s in sys.argv[1:] or ("rocks", "stones", "old", "sun", "fire", "cloth", "palms", "dry", "cactus"):
    sculpt.begin()
    globals()[s]()
