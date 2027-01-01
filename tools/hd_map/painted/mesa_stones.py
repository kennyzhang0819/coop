"""Sandstone of the painted mesa, in beds, and what people once put there: python3.13 tools/hd_map/painted/mesa_stones.py
[rocks|stones|old|sun|cloth|palms|dry|cactus|temple|tombs|dark|relics] -> art3d/hd/painted_mesa/. Names and measures as in stones.py."""
import math
import random
import sys

import brush
from brush import BARK, plain, sculpt
from sculpt import Vector, bmesh, hewn, hull, limb

sculpt.kit.target("painted_mesa")
brush.EVEN = True
BEDS = ("#c8754c", "#9a4532", "#4d3454", "#efbd88", None, None)
CUT = ("#f0d9ab", "#d2a67a", "#74608a", "#fdefc8", None, None)


BREAKS = (0.0, 1.25, 2.04, 3.25, 4.1, 5.4)  # every cliff parts at these heights, so that beds run on from piece to piece


def worn(v, n):
    """Broken, not rubbed: a little uneven, a crack here and there."""
    return 0.025 * sculpt.noise.noise(v * 0.9) - 0.055 * max(0, 1 - abs(sculpt.noise.noise(v * 0.62 + Vector((3, 8, 1)))) * 22)


def beds(seed, w, h, lean, deep=1.5, split=0.35):
    """Large slabs on each other, each a step back from the one below, their fronts broken square."""
    r = random.Random(seed)
    bm = bmesh.new()
    at = [z for z in BREAKS if z < h - 0.3] + [h]
    n = len(at) - 1
    for i, (a, b) in enumerate(zip(at, at[1:])):
        k = i / max(1, n - 1) if n > 1 else 1.0
        front = -lean * (1 - k) + r.uniform(-0.12, 0.08)
        low = a - (0.25 if i == 0 else 0.03)
        cuts = [0, 1] if r.random() > split else [0, 0.5 + r.uniform(-0.18, 0.18), 1]
        for p, q in zip(cuts, cuts[1:]):
            o = r.uniform(-0.16, 0.10) if len(cuts) > 2 else 0.0
            hewn(bm, r, ((p + q) / 2 * w - w / 2, front + o + deep / 2, (low + b) / 2), ((q - p) * w * 1.05, deep, b - low), r.gauss(0, 0.05), 0.014, 0.6, 0.075)
    hull(bm, [Vector((x * w * 0.47, y, q)) for x in (-1, 1) for y, q in ((0.35, -0.2), (deep, -0.2), (0.40, h - 0.30), (deep, h - 0.22))])
    return bm


def long_bed(seed, w, h, lean, deep):
    """Two or three pieces grown into one: each bed has its own length, and breaks at a place of its own."""
    r = random.Random(seed)
    bm = bmesh.new()
    at = [z for z in BREAKS if z < h - 0.3] + [h]
    for i, (a, b) in enumerate(zip(at, at[1:])):
        k = i / max(1, len(at) - 2)
        low = a - (0.25 if i == 0 else 0.03)
        cut = r.uniform(0.30, 0.70)
        for p, q in ((0, cut), (cut, 1)):
            front = -lean * (1 - k) + r.uniform(-0.22, 0.14)
            hewn(bm, r, ((p + q) / 2 * w - w / 2, front + deep / 2, (low + b) / 2), ((q - p) * w * 1.04, deep, b - low), r.gauss(0, 0.02), 0.01, 0.6, 0.045)
    x = r.uniform(-0.2, 0.2) * w  # a slab that came off the top and lies on it
    hewn(bm, r, (x, 0.75, h + 0.12), (w * 0.30, 0.95, 0.30), 0.35, 0.03, 0.7, 0.08)
    hull(bm, [Vector((x * w * 0.47, y, q)) for x in (-1, 1) for y, q in ((0.35, -0.2), (deep, -0.2), (0.40, h - 0.30), (deep, h - 0.22))])
    return bm


def needle(seed):
    """It stands in the abyss, its head in the sun: 7 m, its foot is never seen."""
    r = random.Random(seed)
    bm = bmesh.new()
    z, w = 0.0, 3.4
    for t in (1.5, 1.2, 1.5, 0.9, 1.3, 0.7):
        hewn(bm, r, (r.uniform(-0.15, 0.15), r.uniform(-0.1, 0.1), z + t / 2), (w, w * 0.85, t * 1.05), r.gauss(0, 0.12), 0.02, 0.6, 0.07)
        z += t
        w *= r.choice((0.72, 0.90, 1.06))
    return bm


def rocks():
    brush.BANDS = "#7d3638"
    brush.HIGH = [0.0, 1.3]
    brush.TOP = [0.42, 0.62]
    sculpt.SOFT = 2
    made = [(f"block_{n}", beds(s, w, 2.04, 1.35, 1.4), 460, worn, 0.05) for n, s, w in (("a", 1, 2.6), ("b", 2, 3.0), ("c", 3, 2.8), ("d", 4, 2.5), ("e", 5, 3.1))]
    made += [(f"wall_{n}", beds(s, 3.6, h, lean, 1.9), t, worn, 0.06) for n, s, h, lean, t in (("a", 11, 3.0, 0.7, 560), ("b", 12, 3.8, 0.8, 620), ("c", 13, 2.4, 0.6, 500), ("d", 14, 5.4, 1.0, 760))]
    made += [("block_l", long_bed(51, 5.4, 2.04, 1.35, 1.4), 820, worn, 0.055), ("wall_l", long_bed(52, 6.6, 3.8, 0.8, 1.9), 1100, worn, 0.065)]
    made.append(("needle", needle(31), 1100, worn, 0.07))
    made += [(f"bank_{n}", beds(s, 2.4, 1.72, 0.55, 1.2), 360, worn, 0.05) for n, s in (("a", 21), ("b", 22), ("c", 23))]
    sculpt.bake("rocks", made, BEDS, 2048, 8, 0.16)


def stones():
    from stones import round_stone, scree
    brush.BANDS, brush.HIGH, sculpt.SOFT, brush.TOP = "", [], 2, [0.42, 0.62]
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


def bell():
    """It hangs with its rim at z = 0."""
    bm = bmesh.new()
    limb(bm, [Vector((0, 0, z)) for z in (0, 0.10, 0.30, 0.75, 1.10, 1.28)], [0.74, 0.70, 0.58, 0.47, 0.34, 0.12], 16)
    limb(bm, [Vector((0, 0, z)) for z in (0.34, 0.44)], [0.63, 0.61], 16)
    limb(bm, [Vector((0, 0, z)) for z in (1.2, 1.6)], [0.10, 0.10], 8)
    limb(bm, [Vector((0, 0, z)) for z in (0.3, -0.05, -0.22)], [0.07, 0.10, 0.17], 8)
    return bm


def eye():
    """The sign of the old ones, for a wall: a sun's eye with a few rays, its back at y = 0."""
    bm = bmesh.new()
    for i in range(8):
        a = i * 0.7854 + 0.39
        d, s = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
        hull(bm, [d * 0.50 + s * 0.15, d * 0.50 - s * 0.15, d * 0.86, d * 0.50 + s * 0.15 + Vector((0, -0.14, 0)), d * 0.50 - s * 0.15 + Vector((0, -0.14, 0)), d * 0.80 + Vector((0, -0.08, 0))])
    hull(bm, [Vector((math.cos(k * 0.3927) * q, y, math.sin(k * 0.3927) * q)) for k in range(16) for q, y in ((0.48, 0), (0.48, -0.16), (0.36, -0.22))])
    hull(bm, [Vector((math.cos(k * 0.5236) * q, y, math.sin(k * 0.5236) * q * 0.55)) for k in range(12) for q, y in ((0.30, -0.20), (0.16, -0.36))])
    return bm


def sun():
    """Gilded once; the gold holds where sand does not rub."""
    sculpt.SOFT = 3
    sculpt.bake("sun", [("disc", sun_disc(3), 1000, worn, 0.035), ("cap", cap(pylon(1)), 120, plain, 0.03), ("bell", bell(), 420, plain, 0.025), ("eye", eye(), 260, plain, 0.025)], ("#f2c766", "#d2913f", "#70487a", "#ffe9a6", None, None), 1024, 8, 0.10)


def banner():
    """A long cloth that hangs down a wall from z = 0, its end torn."""
    bm = bmesh.new()
    limb(bm, [Vector((-0.75, -0.06, 0)), Vector((0.75, -0.06, 0))], [0.09, 0.09], 7)
    for i in range(5):
        x = -0.48 + i * 0.24
        l = (1.9, 2.25, 2.1, 2.4, 1.8)[i]
        rows = [Vector((x, -0.10 - 0.05 * math.sin(k * 1.5 + i), -l * k / 5)) for k in range(6)]
        for p, q in zip(rows, rows[1:]):
            hull(bm, [o + Vector((s * 0.135, y, 0)) for o in (p, q) for s in (-1, 1) for y in (-0.03, 0.03)])
    return bm


def frieze():
    """Glazed bricks along a wall, 2.4 long, some gone. Its back is at y = 0."""
    r = random.Random(3)
    bm = bmesh.new()
    for i in range(6):
        if i != 4:
            hewn(bm, r, (-1.0 + i * 0.4, -0.02, 0.0), (0.37, 0.16, 0.40), 0, 0.01, 0.3, 0.04)
    for i in range(3):
        hewn(bm, r, (-0.8 + i * 0.8, -0.02, 0.31), (0.77, 0.14, 0.16), 0, 0.005, 0.3, 0.03)
    return bm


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
    sculpt.bake("cloth", [("band", band, 620, plain, 0.03), ("banner", banner(), 420, plain, 0.03), ("frieze", frieze(), 300, plain, 0.022)], ("#62b9ac", "#3d8f92", "#3c4f86", "#a8dccb", None, None), 1024, 8, 0.06)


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


def course(bm, r, x0, x1, y0, y1, z, t, along):
    """A row of cut blocks round a platform's edge, its middle filled."""
    hull(bm, [Vector((x, y, q)) for x in (x0 + 0.2, x1 - 0.2) for y in (y0 + 0.2, y1 - 0.2) for q in (z, z + t - 0.02)])
    for y in (y0 + 0.5, y1 - 0.5):
        n = max(1, round((x1 - x0) / along))
        cut = [x0 + (x1 - x0) * (i + (r.uniform(-0.18, 0.18) if 0 < i < n else 0)) / n for i in range(n + 1)]
        for a, b in zip(cut, cut[1:]):
            hewn(bm, r, ((a + b) / 2, y + r.uniform(-0.04, 0.04), z + t / 2), ((b - a) * 1.02, 1.0, t * r.uniform(0.98, 1.05)), 0, 0.006, 0.4, 0.05)
    for x in (x0 + 0.5, x1 - 0.5):
        n = max(1, round((y1 - y0) / along))
        for i in range(n):
            d = (y1 - y0) / n
            hewn(bm, r, (x + r.uniform(-0.04, 0.04), y0 + d * (i + 0.5), z + t / 2), (1.0, d * 1.02, t * r.uniform(0.98, 1.05)), 0, 0.006, 0.4, 0.05)


def mount():
    """Three steps of cut stone with a stair down the front. Its foot is 12.4 wide; the stair comes to y = -4.2."""
    r = random.Random(12)
    bm = bmesh.new()
    for x, y0, y1, z, t in ((6.2, -2.5, 2.5, -0.2, 1.3), (4.5, -1.7, 2.1, 1.1, 1.1), (2.9, -0.9, 1.7, 2.2, 1.0)):
        course(bm, r, -x, x, y0, y1, z, t, 1.9)
    for i in range(8):
        z = 3.2 * (i + 1) / 8
        y = -4.1 + i * 0.42
        hewn(bm, r, (r.uniform(-0.03, 0.03), (y + 0.6) / 2, z / 2), (2.9, 0.6 - y, z), 0, 0.004, 0.3, 0.03)
    for s in (-1, 1):  # its cheeks
        for y, z in ((-3.5, 0.75), (-2.5, 1.55), (-1.5, 2.5)):
            hewn(bm, r, (s * 1.72, y, z / 2 - 0.1), (0.62, 1.15, z + 0.2), 0, 0.01, 0.4, 0.05)
    return bm


def gate():
    """Two posts and a lintel, for the bell between them."""
    r = random.Random(5)
    bm = bmesh.new()
    for s in (-1, 1):
        for z, t, w in ((0, 0.5, 1.15), (0.5, 0.95, 0.86), (1.45, 0.95, 0.80)):
            hewn(bm, r, (s * 1.45, 0, z + t / 2), (w, w, t * 1.04), 0, 0.01, 0.4, 0.05)
    hewn(bm, r, (0, 0, 2.66), (4.3, 1.0, 0.55), 0, 0.01, 0.4, 0.05)
    hewn(bm, r, (0, 0, 3.10), (3.3, 0.8, 0.42), 0, 0.01, 0.4, 0.05)
    return bm


def column(seed, h):
    r = random.Random(seed)
    bm = bmesh.new()
    hewn(bm, r, (0, 0, 0.15), (1.25, 1.25, 0.5), 0, 0.01, 0.4, 0.06)
    z = 0.38
    while z < h:
        t = r.uniform(0.6, 0.9)
        limb(bm, [Vector((r.uniform(-0.03, 0.03), 0, z)), Vector((0, r.uniform(-0.03, 0.03), z + t))], [0.44, 0.43], 10)
        z += t
    return bm


def temple():
    brush.BANDS, brush.HIGH, brush.TOP, sculpt.SOFT = "", [], [0.70, 0.98], 2
    sculpt.bake("temple", [("mount", mount(), 3600, worn, 0.06), ("gate", gate(), 700, worn, 0.045), ("column_a", column(1, 2.6), 380, worn, 0.04), ("column_b", column(2, 1.3), 300, worn, 0.04), ("altar", altar(), 420, worn, 0.035)], CUT, 2048, 8, 0.12)


def altar():
    """Sunk in the sand to its rim: one may walk over it."""
    r = random.Random(8)
    bm = bmesh.new()
    for i in range(9):
        a0, a1 = i * 0.698 + 0.03, (i + 1) * 0.698 - 0.03
        if i in (2, 6):
            continue
        t = 0.20 + r.uniform(-0.05, 0.04)
        hull(bm, [Vector((math.cos(a) * q, math.sin(a) * q, z)) for a in (a0, (a0 + a1) / 2, a1) for q in (0.95, 1.55) for z in (-0.2, t)])
    hull(bm, [Vector((math.cos(k * 0.785) * 0.82, math.sin(k * 0.785) * 0.82, z)) for k in range(8) for z in (-0.2, 0.26)])
    hull(bm, [Vector((math.cos(k * 0.785) * q, math.sin(k * 0.785) * q * 0.6, z)) for k in range(8) for q, z in ((0.42, 0.24), (0.30, 0.32))])
    return bm


def relic(name):
    """What sand has half covered: nothing stands higher than 0.34."""
    r = random.Random(len(name))
    bm = bmesh.new()
    if name == "drum":  # of a column, on its side, sunk to a third
        for x, t in ((-0.75, 0.12), (0.45, -0.20)):
            limb(bm, [Vector((x - 0.42, t, -0.10)), Vector((x + 0.42, t + 0.06, -0.12))], [0.43, 0.42], 12)
    elif name == "tiles":
        for i in range(4):
            a, q = i * 1.7, 0.45 + 0.22 * i
            hewn(bm, r, (math.cos(a) * q, math.sin(a) * q * 0.75, 0.0), (r.uniform(0.95, 1.25), r.uniform(0.7, 0.9), 0.26), r.uniform(-0.3, 0.3), 0.10, 0.6, 0.06)
    else:  # jars: a belly and some shards
        limb(bm, [Vector((x, 0, 0.02)) for x in (-0.42, -0.30, 0.0, 0.25, 0.34, 0.44)], [0.12, 0.24, 0.31, 0.22, 0.13, 0.17], 12)
        for i in range(5):
            hewn(bm, r, (0.75 + 0.2 * (i % 3), -0.4 + 0.25 * i, 0.05), (0.30, 0.22, 0.10), i, 0.3, 0.6, 0.1)
    return bm


def relics():
    brush.BANDS, brush.HIGH, brush.TOP, sculpt.SOFT = "", [], [0.60, 0.90], 2
    sculpt.bake("relics", [(n, relic(n), 260, worn, 0.03) for n in ("drum", "tiles", "jars")], CUT, 1024, 8, 0.08)


def front(seed, w, h, posts):
    """A tomb's front, cut from the cliff: a dark door between posts under steps of stone. Its back is at y = 0.9."""
    r = random.Random(seed)
    bm = bmesh.new()
    hull(bm, [Vector((x * w / 2, y, z)) for x in (-1, 1) for y in (0.55, 1.1) for z in (-0.2, h)])
    for s in (-1, 1):
        hewn(bm, r, (s * (w / 2 - 0.45), 0.3, h * 0.41), (0.9, 1.1, h * 0.86), 0, 0.008, 0.4, 0.05)
        if posts:
            limb(bm, [Vector((s * 0.95, -0.35, z)) for z in (0.25, 1.2, h * 0.72)], [0.24, 0.21, 0.19], 10)
            hewn(bm, r, (s * 0.95, -0.35, 0.1), (0.7, 0.7, 0.45), 0, 0.01, 0.3, 0.05)
    hewn(bm, r, (0, 0.05, h * 0.80), (w * 1.02, 1.7 if posts else 1.3, 0.50), 0, 0.006, 0.4, 0.04)
    hewn(bm, r, (0, 0.22, h * 0.80 + 0.45), (w * 0.72, 1.2, 0.46), 0, 0.006, 0.4, 0.04)
    hewn(bm, r, (0, 0.35, h * 0.80 + 0.86), (w * 0.40, 1.0, 0.42), 0, 0.006, 0.4, 0.04)
    for i in range(2):
        hewn(bm, r, (0, -0.55 - 0.4 * i, 0.16 - 0.10 * i), (w * (0.7 + 0.12 * i), 0.9, 0.4 - 0.1 * i), 0, 0.006, 0.3, 0.04)
    return bm


def head(seed):
    """A sleeper's face as tall as a house, cut from the rock above the tombs."""
    r = random.Random(seed)
    bm = bmesh.new()
    hull(bm, [Vector(p) for s in (-1, 1) for p in ((s * 1.25, 0.9, 0.2), (s * 1.45, 0.9, 2.6), (s * 1.1, 0.9, 3.5), (s * 0.55, -0.35, 0.05), (s * 1.05, -0.1, 1.0), (s * 1.15, -0.2, 2.5), (s * 0.85, 0.0, 3.3))])
    hull(bm, [Vector(p) for s in (-1, 1) for p in ((s * 1.15, -0.1, 2.35), (s * 0.95, -0.55, 2.42), (s * 0.12, -0.62, 2.28), (s * 1.0, -0.4, 2.72), (s * 0.15, -0.5, 2.72))])  # brow
    hull(bm, [Vector(p) for p in ((-0.14, -0.4, 2.4), (0.14, -0.4, 2.4), (-0.30, -0.45, 1.35), (0.30, -0.45, 1.35), (0, -0.95, 1.42), (0, -0.66, 2.3))])
    for s in (-1, 1):  # closed lids
        hull(bm, [Vector((s * 0.58 + math.cos(k * 0.785) * 0.34, -0.30 - 0.22 * (q == 0), 1.95 + math.sin(k * 0.785) * 0.18 * q)) for k in range(8) for q in (0, 1)])
        hull(bm, [Vector((s * x, y, z)) for x, y, z in ((1.25, 0.9, 1.1), (1.75, 0.7, 1.0), (1.7, 0.5, 2.7), (1.25, 0.2, 2.9), (1.3, 0.1, 1.1))])
    for z, t in ((0.98, 0.15), (0.77, 0.17)):
        hull(bm, [Vector((x, y, z + q)) for x, y in ((-0.48, -0.35), (0.48, -0.35), (-0.25, -0.62), (0.25, -0.62)) for q in (-t / 2, t / 2)])
    hewn(bm, r, (0, 0.35, 3.55), (2.9, 1.5, 0.55), 0, 0.01, 0.4, 0.05)
    hewn(bm, r, (0, 0.45, 4.0), (2.0, 1.2, 0.5), 0, 0.01, 0.4, 0.05)
    return bm


def tombs():
    brush.BANDS, brush.HIGH, brush.TOP, sculpt.SOFT = "", [], [0.60, 0.90], 2
    sculpt.bake("tombs", [("front_a", front(1, 4.2, 3.6, True), 1200, worn, 0.045), ("front_b", front(2, 3.0, 2.9, False), 760, worn, 0.045), ("head", head(3), 1300, worn, 0.045)],
        ("#ecc296", "#c58a66", "#583c5e", "#fbe0b4", None, None), 2048, 8, 0.12)


def dark():
    """What one sees in a door: nothing. 1 wide, 1 high."""
    bm = bmesh.new()
    hull(bm, [Vector((x, y, z)) for x in (-0.5, 0.5) for y in (0, 0.2) for z in (-0.05, 1)])
    sculpt.SOFT, brush.HIGH = 0, [0.0, 0.9]
    sculpt.bake("dark", [("door", bm, 12, plain, 0.03)], ("#3a2748", "#3a2748", "#2a1e3c", "#3a2748", None, None), 256, 4, 0.05)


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


for s in sys.argv[1:] or ("rocks", "stones", "old", "sun", "cloth", "palms", "dry", "cactus", "temple", "tombs", "dark", "relics"):
    sculpt.begin()
    globals()[s]()
