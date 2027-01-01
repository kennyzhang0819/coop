"""What people who work in the foundry leave standing and lying: python3.13 tools/hd_map/painted/foundry_props.py -> art3d/hd/painted_props/.
Two sets for all of it, so that a region costs two draws however much stands there: `things`, and `lit`, what glows on them, by the same names.
Every part has a paint of its own. Small things stay under 0.35, for one walks over them. Metres; a front looks at the camera (-y)."""
import math
import random
import sys

import brush
import sculpt
from brush import plain
from sculpt import Matrix, Nodes, Vector, bmesh, bpy, hewn, kit, lin
from sculpt import hull as hull_
from sculpt import limb as limb_

kit.target("painted_props")
brush.EVEN = True
# top, body, under, edge: duller and darker than any unit
PAINTS = {
    "wood": ("#8d745f", "#68534a", "#33344a", "#b0967a"), "pale": ("#a8906f", "#80694f", "#413c4c", "#c9b48e"),
    "iron": ("#77817f", "#4a555b", "#212e45", "#a9b4ac"), "dark": ("#4c565c", "#323b46", "#1b2538", "#77838a"),
    "rust": ("#8a6456", "#694640", "#312f45", "#ad8570"), "brass": ("#a98a55", "#7d6340", "#43354a", "#cdb27c"),
    "copper": ("#8e6a55", "#694a42", "#33304a", "#b58d72"), "cloth": ("#7c8370", "#59635a", "#2a3748", "#a0a68e"),
    "sack": ("#938a72", "#6e6658", "#37394a", "#b5ab90"), "coal": ("#454c55", "#2b323d", "#182134", "#77838d"),
    "bronze": ("#7b9486", "#55706a", "#26394c", "#a3b8a4"), "stone": ("#8f9390", "#697073", "#333f57", "#b3b6ac"),
    "rope": ("#a1906d", "#786950", "#3c3a4a", "#c2b18a"), "cream": ("#bdb396", "#958b74", "#4b4a58", "#d6cdb0"),
    "crust": ("#a87f54", "#7f5b40", "#433547", "#caa272"), "glass": ("#5f7f74", "#3f5c58", "#1e3144", "#9fc0ae"),
    "water": ("#54707a", "#3c5560", "#223448", "#7f9aa0"), "glow": ("#ffc25a", "#ff9a3a", "#ff7a2a", "#ffe29a")}
SKINS = list(PAINTS)


class Thing:
    """Shapes, each in its paint."""

    def __init__(self):
        self.parts = []
        self.m = Matrix()

    def _add(self, paint, make):
        bm = bmesh.new()
        make(bm)
        bm.transform(self.m)
        self.parts.append((SKINS.index(paint), bm))

    def box(self, paint, x0, x1, y0, y1, z0, z1):
        self._add(paint, lambda bm: hull_(bm, [Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]))

    def hull(self, paint, pts):
        self._add(paint, lambda bm: hull_(bm, [Vector(p) for p in pts]))

    def limb(self, paint, path, radii, sides=9):
        q = radii if isinstance(radii, (list, tuple)) else [radii] * len(path)
        self._add(paint, lambda bm: limb_(bm, [Vector(p) for p in path], q, sides))

    def hewn(self, paint, r, *a):
        self._add(paint, lambda bm: hewn(bm, r, *a))

    def ring(self, paint, at, q, t, axis="z", n=18, sides=7):
        x, y, z = at
        c = [(math.cos(i * math.tau / n) * q, math.sin(i * math.tau / n) * q) for i in range(n + 1)]
        self.limb(paint, [{"z": (x + a, y + b, z), "x": (x, y + a, z + b), "y": (x + a, y, z + b)}[axis] for a, b in c], t, sides)

    def solid(self, paint, top, x0, x1, y0, y1, n=(36, 28)):
        """All that lies under a height: top(x, y)."""
        def make(bm):
            at = lambda i, k: (x0 + (x1 - x0) * i / n[0], y0 + (y1 - y0) * k / n[1])
            up = [[bm.verts.new((*at(i, k), max(0.02, top(*at(i, k))))) for k in range(n[1] + 1)] for i in range(n[0] + 1)]
            low = [[bm.verts.new((*at(i, k), -0.08)) for k in range(n[1] + 1)] for i in range(n[0] + 1)]
            for i in range(n[0]):
                for k in range(n[1]):
                    bm.faces.new((up[i][k], up[i + 1][k], up[i + 1][k + 1], up[i][k + 1]))
                    bm.faces.new((low[i][k], low[i][k + 1], low[i + 1][k + 1], low[i + 1][k]))
            for a, b in [((i, 0), (i + 1, 0)) for i in range(n[0])] + [((i + 1, n[1]), (i, n[1])) for i in range(n[0])] + [((0, k + 1), (0, k)) for k in range(n[1])] + [((n[0], k), (n[0], k + 1)) for k in range(n[1])]:
                bm.faces.new((low[a[0]][a[1]], low[b[0]][b[1]], up[b[0]][b[1]], up[a[0]][a[1]]))
        self._add(paint, make)

    def at(self, x=0.0, y=0.0, z=0.0, turn=0.0, tip=0.0, lean=0.0, size=1.0):
        """What is added from now on stands here. tip: over its front; lean: over its side."""
        self.m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tip), 4, "X") @ Matrix.Rotation(math.radians(lean), 4, "Y") @ Matrix.Scale(size, 4)
        return self


def crate(t, r, w, d, h, wood="wood"):
    """Boards between posts, its foot at z = 0."""
    t.box(wood, -w + 0.04, w - 0.04, -d + 0.04, d - 0.04, 0.03, h - 0.03)
    n = max(3, round(h / 0.22))
    for i in range(n):
        z0, z1 = h * i / n + 0.015, h * (i + 1) / n - 0.015
        for s in (-1, 1):
            t.box(wood, -w, w, min(s * (d - 0.06), s * d), max(s * (d - 0.06), s * d), z0, z1)
            t.box(wood, min(s * (w - 0.06), s * w), max(s * (w - 0.06), s * w), -d, d, z0, z1)
    m = max(3, round(w * 2 / 0.26))
    for i in range(m):
        x = -w + 2 * w * i / m
        t.box(wood, x + 0.015, x + 2 * w / m - 0.015, -d, d, h - 0.07, h + r.uniform(-0.005, 0.015))
    for x in (-w, w):
        for y in (-d, d):
            t.box("pale", x - 0.07, x + 0.07, y - 0.07, y + 0.07, 0, h + 0.03)
    for s in (-1, 1):
        t.hull("pale", [(x + q, s * (d + 0.03), z) for x, z in ((-w + 0.1, 0.08), (w - 0.1, h - 0.1)) for q in (-0.07, 0.07)] + [(x + q, s * (d - 0.02), z) for x, z in ((-w + 0.1, 0.08), (w - 0.1, h - 0.1)) for q in (-0.07, 0.07)])


# --- middle ---

def drum():
    """A cable drum on its rims, a length of it run off over the floor."""
    t, r = Thing(), random.Random(4)
    for s in (-1, 1):
        for i in range(7):  # its rims, of planks
            z0, z1 = 0.02 + 0.27 * i, 0.02 + 0.27 * (i + 1) - 0.02
            wide = lambda z: math.sqrt(max(0.02, 0.95 ** 2 - (z - 0.95) ** 2))
            t.hull("wood", [(s * 0.62 + q, k * wide(z), z) for q in (-0.065, 0.065) for k in (-1, 1) for z in (z0, (z0 + z1) / 2, z1)])
        t.ring("iron", (s * 0.62, 0, 0.95), 0.94, 0.055, "x", 26)
        t.limb("iron", [(s * 0.66, 0, 0.95), (s * 0.78, 0, 0.95)], 0.20, 12)
        for a in range(6):
            t.limb("iron", [(s * 0.67, math.cos(a * 1.047) * 0.40, 0.95 + math.sin(a * 1.047) * 0.40), (s * 0.72, math.cos(a * 1.047) * 0.40, 0.95 + math.sin(a * 1.047) * 0.40)], 0.05, 6)
        t.hull("pale", [(s * 0.62 + q, y, z) for q in (-0.12, 0.12) for y, z in ((-0.95, 0.0), (-0.42, 0.0), (-0.60, 0.22))])
    t.limb("dark", [(-0.6, 0, 0.95), (0.6, 0, 0.95)], 0.60, 18)
    for i in range(7):
        t.ring("copper", (-0.47 + 0.157 * i, 0, 0.95), 0.66 + 0.02 * (i % 2), 0.090, "x", 24)
    path = [(0.32, -0.55, 0.50), (0.36, -0.80, 0.12), (0.62, -1.15, 0.08), (1.15, -1.25, 0.08), (1.42, -0.95, 0.08), (1.25, -0.62, 0.08), (0.98, -0.80, 0.08), (1.10, -1.05, 0.16)]
    t.limb("copper", path, 0.085, 8)
    return t


def coils():
    """Two drums lying on their sides, one on the other, lower: what stands behind is still seen."""
    t = Thing()
    for z, x, y, a in ((0.0, 0, 0, 0), (0.62, 0.10, 0.06, 25)):
        t.at(x, y, z, a)
        for h in (0.05, 0.52):
            t.limb("wood", [(0, 0, h - 0.05), (0, 0, h + 0.05)], 0.80, 20)
            t.ring("iron", (0, 0, h), 0.80, 0.045, "z", 24)
            for s in (-0.5, 0, 0.5):
                t.box("pale", s - 0.10, s + 0.10, -0.60, 0.60, h - 0.07, h + 0.075)
        for k in range(3):
            t.ring("copper" if z else "dark", (0, 0, 0.16 + 0.125 * k), 0.60, 0.085, "z", 24)
        t.limb("dark", [(0, 0, 0.1), (0, 0, 0.64)], 0.16, 10)
    return t


def draped(boxes, edge=0.34):
    """The height of a cloth over boxes (x, y, half w, half d, height): it falls from their edges in folds."""
    def top(x, y):
        h = 0.0
        for bx, by, w, d, z in boxes:
            q = math.hypot(max(0, abs(x - bx) - w), max(0, abs(y - by) - d))
            a = math.atan2(y - by, x - bx)
            fold = 1 + 0.30 * math.sin(a * 11 + bx * 7)
            fall = max(0.0, 1 - q / (edge * fold * (0.6 + 0.5 * z)))
            h = max(h, z * fall ** 0.62 + 0.045 * (q > 0))
        return h + 0.012 * math.sin(x * 9) * math.sin(y * 8)
    return top


def covered():
    """Crates under a cloth that is roped down; where it is thrown back one sees them."""
    t, r = Thing(), random.Random(8)
    for x, y, z, w, d, h, a in ((-0.80, 0.30, 0, 0.62, 0.55, 0.86, 2), (0.55, 0.35, 0, 0.66, 0.58, 0.92, -3), (-0.10, 0.36, 0.92, 0.58, 0.50, 0.66, 4), (-1.02, -0.72, 0, 0.46, 0.42, 0.62, 12)):
        t.at(x, y, z, a)
        crate(t, r, w, d, h)
    t.at()
    boxes = [(0.20, 0.38, 1.02, 0.66, 1.00), (-0.06, 0.38, 0.64, 0.58, 1.66)]
    f = draped(boxes)
    t.solid("cloth", lambda x, y: f(x, y) if x > -0.98 - 0.10 * math.sin(y * 9) else 0.0, -1.1, 1.75, -0.85, 1.55, (57, 48))
    for x0, lean in ((0.05, 0.10), (0.62, -0.08)):  # two ropes over it, pegged to the floor
        t.limb("rope", [(x0 + lean * y, y, f(x0 + lean * y, y) + 0.025) for y in [-0.78 + 0.085 * i for i in range(27)]], 0.040, 6)
        t.limb("iron", [(x0 - 0.08, -0.84, 0), (x0 - 0.08, -0.80, 0.14)], [0.05, 0.07], 6)
    return t


def heap():
    """Sacks beside a small crate, a cloth half over them."""
    t, r = Thing(), random.Random(11)
    t.at(0.55, 0.25, 0, -8)
    crate(t, r, 0.56, 0.48, 0.70)
    t.at()
    for x, y, z, a, l in ((-0.55, 0.20, 0.17, 10, 0.44), (-0.50, -0.28, 0.17, -14, 0.42), (-0.52, 0.0, 0.46, 78, 0.40)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        t.limb("sack", [(x + c * l * q, y + s * l * q, z + 0.03 * abs(q)) for q in (-1.15, -0.95, -0.5, 0, 0.5, 0.95, 1.15)], [0.07, 0.12, 0.21, 0.23, 0.21, 0.12, 0.07], 11)
        t.limb("rope", [(x + c * l * 1.0, y + s * l * 1.0, z + 0.03), (x + c * l * 1.06, y + s * l * 1.06, z + 0.03)], 0.125, 9)
    f = draped([(0.55, 0.25, 0.60, 0.52, 0.76)], 0.26)
    t.solid("cloth", lambda x, y: f(x, y) if y > 0.05 + 0.10 * math.sin(x * 8) else 0.0, -0.35, 1.45, -0.05, 1.10, (40, 28))
    return t


def rack():
    """A tool rack that leans back: hammer, spanner, tongs, shovel and saw; below it a shelf with boxes."""
    t = Thing()
    t.at(0, 0.10, 0, 0, -24)
    for s in (-1, 1):
        t.box("wood", s * 1.20 - 0.09, s * 1.20 + 0.09, -0.08, 0.08, 0.0, 1.95)
    for z in (0.58, 1.06, 1.74):
        t.box("wood", -1.28, 1.28, -0.05, 0.06, z - 0.09, z + 0.09)
    for i in range(6):
        t.box("pale", -1.12 + 0.385 * i, -0.80 + 0.385 * i, 0.03, 0.09, 0.52, 1.80)
    # a great hammer
    t.limb("pale", [(-0.95, -0.14, 0.72), (-0.95, -0.14, 1.62)], 0.048, 7)
    t.box("iron", -1.16, -0.74, -0.27, -0.03, 1.48, 1.72)
    # a spanner
    t.hull("iron", [(-0.48 + s * 0.065, y, z) for s in (-1, 1) for y in (-0.16, -0.08) for z in (0.86, 1.46)])
    for z, k in ((1.58, 1), (0.78, -1)):
        for s in (-1, 1):
            t.hull("iron", [(-0.48 + s * a, y, z + k * b) for a, b in ((0.03, -0.14), (0.19, -0.10), (0.20, 0.10), (0.10, 0.14), (0.085, -0.02)) for y in (-0.18, -0.06)])
    # tongs
    for s in (-1, 1):
        t.limb("dark", [(0.0 + s * 0.16, -0.12, 0.66), (0.0 + s * 0.10, -0.12, 1.05), (0.0 - s * 0.01, -0.12, 1.30), (0.0 - s * 0.15, -0.12, 1.50), (0.0 - s * 0.03, -0.12, 1.72)], 0.042, 6)
    # a shovel
    t.limb("pale", [(0.47, -0.12, 0.98), (0.47, -0.12, 1.78)], 0.042, 7)
    t.hull("iron", [(0.47 + x, y, z) for x, z in ((-0.17, 1.06), (0.17, 1.06), (-0.17, 0.72), (0.17, 0.72), (0, 0.56)) for y in (-0.16, -0.10)])
    t.limb("pale", [(0.36, -0.12, 1.80), (0.58, -0.12, 1.80)], 0.042, 7)
    # a saw
    t.hull("iron", [(x, y, z) for x, z in ((0.84, 0.74), (1.10, 0.74), (0.92, 1.50), (1.06, 1.50)) for y in (-0.13, -0.08)])
    t.ring("wood", (0.98, -0.11, 1.62), 0.11, 0.045, "y", 12)
    t.at()
    t.box("wood", -1.30, 1.30, -0.52, 0.22, 0.28, 0.38)
    for s in (-1, 1):
        t.box("wood", s * 1.18 - 0.08, s * 1.18 + 0.08, -0.48, 0.10, 0, 0.30)
    t.box("rust", -1.10, -0.50, -0.44, -0.08, 0.38, 0.62)
    t.box("brass", -0.86, -0.74, -0.47, -0.42, 0.48, 0.58)
    t.limb("brass", [(-0.18, -0.28, 0.38), (-0.18, -0.28, 0.66), (-0.18, -0.28, 0.70), (-0.06, -0.38, 0.78)], [0.15, 0.13, 0.06, 0.03], 10)  # an oil can
    for i in range(3):
        t.ring("iron", (0.36 + 0.04 * i, -0.24, 0.43 + 0.085 * i), 0.19, 0.045, "z", 14)
    t.box("pale", 0.72, 1.12, -0.42, -0.06, 0.38, 0.56)
    return t


# --- small: none higher than 0.35 ---

def lunch():
    """Somebody's meal on a low crate: a loaf with a slice off, cheese, a mug, a bottle that fell over."""
    t, r = Thing(), random.Random(3)
    for i in range(4):
        t.box("wood", -0.55, 0.55, -0.40 + 0.205 * i, -0.215 + 0.205 * i, 0.10, 0.155)
    for x in (-0.45, 0.45):
        t.box("pale", x - 0.06, x + 0.06, -0.39, 0.40, 0, 0.11)
    t.hull("cream", [(x, y, z) for x, y in ((-0.44, -0.30), (0.16, -0.36), (0.24, 0.20), (-0.36, 0.26)) for z in (0.15, 0.172)])
    t.limb("crust", [(-0.30, -0.02, 0.245), (-0.24, -0.01, 0.25), (-0.06, 0.03, 0.255), (0.06, 0.06, 0.245)], [0.05, 0.085, 0.092, 0.085], 9)
    t.limb("cream", [(0.055, 0.058, 0.245), (0.075, 0.062, 0.245)], 0.078, 9)
    t.limb("crust", [(0.13, -0.12, 0.185), (0.15, -0.16, 0.19)], 0.075, 9)
    t.hull("brass", [(-0.28, -0.24, 0.17), (-0.02, -0.28, 0.17), (-0.10, -0.12, 0.17), (-0.28, -0.24, 0.27), (-0.02, -0.28, 0.27), (-0.10, -0.12, 0.27)])
    t.limb("iron", [(0.40, 0.22, 0.155), (0.40, 0.22, 0.32)], [0.085, 0.085], 10)
    t.ring("iron", (0.50, 0.22, 0.24), 0.05, 0.018, "y", 10, 5)
    t.limb("glass", [(0.72, -0.34, 0.085), (0.92, -0.10, 0.085), (0.97, -0.04, 0.085), (1.05, 0.055, 0.085)], [0.085, 0.085, 0.04, 0.035], 9)
    t.limb("glass", [(0.34, -0.22, 0.155), (0.34, -0.22, 0.26), (0.34, -0.22, 0.29), (0.34, -0.22, 0.345)], [0.062, 0.062, 0.03, 0.028], 9)
    return t


def lamp(t, x, y, a=0.0, lying=False, size=1.0):
    """A miner's lamp, 0.34 high."""
    t.at(x, y, 0.15 * size if lying else 0, a, 0, 84 if lying else 0, size)
    z = -0.17 if lying else 0
    t.limb("iron", [(0, 0, z), (0, 0, z + 0.05), (0, 0, z + 0.07)], [0.13, 0.13, 0.10], 10)
    t.limb("iron", [(0, 0, z + 0.235), (0, 0, z + 0.27), (0, 0, z + 0.32)], [0.13, 0.12, 0.03], 10)
    for k in range(4):
        u, v = math.cos(k * 1.571 + 0.785) * 0.105, math.sin(k * 1.571 + 0.785) * 0.105
        t.limb("brass", [(u, v, z + 0.05), (u, v, z + 0.25)], 0.016, 5)
    return t


def lanterns():
    t = Thing()
    lamp(t, -0.22, 0.05)
    lamp(t, 0.24, -0.12, 30, False, 0.86)
    t.at()
    t.ring("brass", (-0.22, -0.20, 0.035), 0.10, 0.018, "z", 12, 5)
    return t


def lanterns_lit():
    t = Thing()
    for x, y, s in ((-0.22, 0.05, 1.0), (0.24, -0.12, 0.86)):
        t.at(x, y, 0, 0, 0, 0, s)
        t.limb("glow", [(0, 0, z) for z in (0.06, 0.10, 0.19, 0.245)], [0.07, 0.092, 0.092, 0.07], 10)
    return t


def bucket(t, x, y, a=0.0, over=False, full=None):
    t.at(x, y, 0.19 if over else 0, a, 0, 97 if over else 0)
    z = -0.15 if over else 0
    t.limb("iron", [(0, 0, z), (0, 0, z + 0.27)], [0.145, 0.20], 14)
    for h, q in ((0.05, 0.158), (0.265, 0.205)):
        t.ring("dark", (0, 0, z + h), q, 0.020, "z", 16, 5)
    t.limb(full or "dark", [(0, 0, z + 0.20), (0, 0, z + 0.278)], 0.165, 14)
    if over:
        t.limb("iron", [(-0.20 * math.cos(k * 0.349), -0.20 * math.sin(k * 0.349) * 1.0, z + 0.30 + 0.10 * math.sin(k * 0.349)) for k in range(10)], 0.014, 5)
    return t


def buckets():
    t, r = Thing(), random.Random(6)
    bucket(t, -0.34, 0.10, 0, False, "water")
    bucket(t, 0.30, -0.06, -35, True)
    t.at()
    for i in range(9):  # what ran out of it
        a, q = r.uniform(-1.1, 0.0), r.uniform(0.34, 0.66)
        t.hewn("coal", r, (0.30 + math.cos(a) * q, -0.06 + math.sin(a) * q, 0.03), (0.13, 0.11, 0.10), r.uniform(0, 3), 0.2, 0.8, 0.2)
    return t


def wheels():
    """Spare wheels thrown on one another."""
    t = Thing()
    for x, y, z, a, tip, lean, q in ((0, 0, 0.065, 10, 0, 0, 0.56), (0.24, 0.13, 0.19, 40, 4, -3, 0.50), (-0.72, -0.34, 0.06, 0, 0, 0, 0.40)):
        t.at(x, y, z, a, tip, lean)
        t.ring("iron", (0, 0, 0), q, 0.062, "z", 22)
        t.ring("rust", (0, 0, 0), q - 0.085, 0.045, "z", 20)
        t.limb("iron", [(0, 0, -0.06), (0, 0, 0.085)], 0.115, 10)
        for k in range(6):
            c, s = math.cos(k * 1.047), math.sin(k * 1.047)
            t.limb("rust", [(c * 0.08, s * 0.08, 0), (c * (q - 0.07), s * (q - 0.07), 0)], 0.038, 6)
    return t


# name: (make, triangles, voxel)
THINGS = {"drum": (drum, 620, 0.026), "coils": (coils, 420, 0.026), "covered": (covered, 760, 0.030), "heap": (heap, 480, 0.026), "rack": (rack, 820, 0.022),
    "lunch": (lunch, 300, 0.014), "lanterns": (lanterns, 220, 0.012), "buckets": (buckets, 280, 0.014), "wheels": (wheels, 360, 0.016)}
LIT = {"lanterns": (lanterns_lit, 60, 0.014)}


def melt(t):
    """Its parts as one, and as triangles which know their paint (merged, faces do not keep their order)."""
    all_, points, tris, skins = bmesh.new(), [], [], []
    for k, bm in t.parts:
        me = bpy.data.meshes.new("p")
        bm.to_mesh(me)
        bm.free()
        n = len(points)
        points += [v.co.copy() for v in me.vertices]
        for f in me.polygons:
            v = [n + q for q in f.vertices]
            tris += [(v[0], v[j], v[j + 1]) for j in range(1, len(v) - 1)]
            skins += [k] * (len(v) - 2)
        all_.from_mesh(me)
        bpy.data.meshes.remove(me)
    return all_, (points, tris, skins)


_join = sculpt.join
_forms = []  # of the set that is baked now: (points, triangles, skins)


def join(obs):
    """The fine mesh has lost whose face is whose: each point asks the nearest face of what it was made from."""
    from mathutils.bvhtree import BVHTree
    import numpy as np
    fine = obs[0].name.endswith("_high")
    sizes = [len(o.data.vertices) for o in obs]
    o = _join(obs)
    if fine:
        n = len(o.data.vertices)
        co = np.empty(n * 3, np.float32)
        o.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        skin, i = np.zeros(n, int), 0
        for k, ((vs, fs, skins), m) in enumerate(zip(_forms, sizes)):
            tree = BVHTree.FromPolygons(vs, fs, all_triangles=True)
            for j in range(i, i + m):
                f = tree.find_nearest(Vector((co[j][0] - kit.SPREAD * k, co[j][1], co[j][2])))[2]
                skin[j] = skins[f]
            i += m
        for q, name in enumerate(("top", "body", "under", "edge")):
            tones = np.array([tuple(lin(PAINTS[s][q]))[:3] + (1.0,) for s in SKINS], np.float32)
            a = o.data.attributes.new("t_" + name, "FLOAT_COLOR", "POINT")
            a.data.foreach_set("color", tones[skin].ravel())
    return o


def paint(mat, spec, what):
    """brush.paint's light, with the tones of each part."""
    if what != "colour":
        return brush.paint(mat, spec, what)
    k = Nodes(mat)
    out, e = k.n("OutputMaterial"), k.n("Emission")
    k.put(e.outputs[0], out.inputs[0])
    tone = {}
    for name in ("top", "body", "under", "edge"):
        a = k.n("Attribute")
        a.attribute_name = "t_" + name
        tone[name] = a.outputs["Color"]
    g, z = k.n("NewGeometry"), k.n("SeparateXYZ")
    k.put(g.outputs["Normal"], z.inputs[0])
    up = k.math("ADD", z.outputs[2], k.math("MULTIPLY", k.noise(2.6, 1.5, (0.7, 0.7, 1.8)), 0.55))
    c = k.mix(tone["under"], tone["body"], k.range(up, -0.28, 0.12))
    c = k.mix(c, tone["top"], k.range(up, *brush.TOP))
    c = k.mix(c, k.mix(lin("#dcdbe2"), lin("#fffaf0"), k.range(k.noise(1.1, 1.0), 0.20, 0.80)), 1.0, "MULTIPLY")
    c = k.mix(c, tone["edge"], k.math("MULTIPLY", k.range(g.outputs["Pointiness"], 0.520, 0.545), 0.70))
    shade = k.math("MULTIPLY", k.range(k.ao(0.35), 0.15, 0.95, 0.38, 1.0), k.range(k.ao(1.4), 0.1, 0.9, 0.62, 1.0))
    m = k.n("CombineColor")
    for i in range(3):
        k.put(k.math("POWER", shade, (1.25, 1.1, 0.72)[i]), m.inputs[i])
    k.put(k.mix(c, m.outputs[0], 1.0, "MULTIPLY"), e.inputs[0])


sculpt.join, sculpt.paint = join, paint


def bake(name, all_, size):
    sculpt.begin()
    sculpt.SOFT, brush.HIGH = 1, []
    _forms.clear()
    made = []
    for n, (make, tris, voxel) in all_.items():
        bm, form = melt(make())
        _forms.append(form)
        made.append((n, bm, tris, plain, voxel, True))
    sculpt.bake(name, made, PAINTS["iron"] + (None, None), size, 8, 0.05)


if __name__ == "__main__":
    for s in sys.argv[1:] or ("things", "lit"):
        bake(s, THINGS if s == "things" else LIT, 2048 if s == "things" else 128)
