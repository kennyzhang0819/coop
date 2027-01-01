"""What people who work in the foundry leave standing and lying: python3.13 tools/hd_map/painted/foundry_props.py -> art3d/hd/painted_props/.
Two sets for all of it, so that a region costs two draws however much stands there: `things`, and `lit`, what glows on them, by the same names.
Every part has a paint of its own. low_*: under 0.35, for one walks over them; cloth_*: blows in the wind. Metres; a front looks at the
camera (-y). What stands together: foundry_groups.py. Sizes go to foundry_props.json: [x0, y0, x1, y1, height], y to the south."""
import json
import math
import os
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
    "sack": ("#a89a76", "#7d705a", "#3a3b4c", "#c8bb98"), "coal": ("#454c55", "#2b323d", "#182134", "#77838d"),
    "bronze": ("#839a86", "#5b7469", "#2a3c4a", "#b0c2a8"), "stone": ("#8f9390", "#697073", "#333f57", "#b3b6ac"),
    "rope": ("#a1906d", "#786950", "#3c3a4a", "#c2b18a"), "cream": ("#bdb396", "#958b74", "#4b4a58", "#d6cdb0"),
    "crust": ("#a87f54", "#7f5b40", "#433547", "#caa272"), "glass": ("#5f7f74", "#3f5c58", "#1e3144", "#9fc0ae"),
    "blue": ("#748690", "#4e616d", "#26344a", "#aebcbd"), "green": ("#7a9385", "#526e64", "#263d48", "#a9bfae"),
    "pale_bronze": ("#b4c4aa", "#8ba391", "#3a5259", "#d3dcc2"), "ochre": ("#a08458", "#765e44", "#3b364a", "#c4a878"), "red": ("#9a5f48", "#744536", "#352c42", "#bd8464"), "bone": ("#bfb394", "#938a75", "#474a5c", "#dcd2b2"),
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

    def limb(self, paint, path, radii, sides=9, flat=1.0):
        q = radii if isinstance(radii, (list, tuple)) else [radii] * len(path)
        self._add(paint, lambda bm: limb_(bm, [Vector(p) for p in path], q, sides, flat))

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
            up = [[bm.verts.new((*at(i, k), (lambda h: h if h > 0.035 else -0.07)(top(*at(i, k))))) for k in range(n[1] + 1)] for i in range(n[0] + 1)]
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
    t.limb("iron", [(0, 0, z + 0.245), (0, 0, z + 0.28), (0, 0, z + 0.32)], [0.085, 0.075, 0.03], 10)
    for k in range(4):
        u, v = math.cos(k * 1.571 + 0.785) * 0.125, math.sin(k * 1.571 + 0.785) * 0.125
        t.limb("brass", [(u, v, z + 0.05), (u, v, z + 0.18), (u * 0.5, v * 0.5, z + 0.26)], 0.016, 5)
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
        t.limb("glow", [(0, 0, z) for z in (0.06, 0.10, 0.18, 0.25)], [0.085, 0.118, 0.115, 0.075], 10)
    return t


def bucket(t, x, y, a=0.0, over=False, full=None):
    t.at(x, y, 0.158 if over else 0, a, 0, 97 if over else 0, 0.82 if over else 1.0)
    z = -0.15 if over else 0
    t.limb("iron", [(0, 0, z), (0, 0, z + 0.27)], [0.145, 0.20], 14)
    for h, q in ((0.05, 0.158), (0.265, 0.205)):
        t.ring("dark", (0, 0, z + h), q, 0.020, "z", 16, 5)
    t.limb(full or "dark", [(0, 0, z + 0.20), (0, 0, z + 0.278)], 0.165, 14)
    if over:
        t.limb("iron", [(-0.20 * math.cos(k * 0.349), -0.20 * math.sin(k * 0.349) * 1.0, z + 0.285 + 0.05 * math.sin(k * 0.349)) for k in range(10)], 0.014, 5)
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


# --- large and middle, for islands: seen from all sides ---

def ball(t, paint, at, q, flat=1.0, n=12):
    x, y, z = at
    t.limb(paint, [(x, y, z + q * flat * math.sin(a)) for a in [-1.5 + 3.0 * i / 8 for i in range(9)]], [q * math.cos(-1.5 + 3.0 * i / 8) for i in range(9)], n)


def jib():
    """A crane that one man turns: a mast on a stone foot, a jib of two beams, a winch, a cabin in worn blue. Its hook is a piece of its own."""
    t, r = Thing(), random.Random(5)
    for i in range(9):
        a = i * math.tau / 9
        t.hewn("stone", r, (math.cos(a) * 0.82, math.sin(a) * 0.82, 0.20), (0.62, 0.60, 0.46), a, 0.02, 0.4, 0.06)
    t.limb("stone", [(0, 0, 0), (0, 0, 0.36)], 0.80, 14)
    t.limb("iron", [(0, 0, 0.34), (0, 0, 0.52)], 0.74, 18)
    for i in range(12):
        a = i * math.tau / 12
        t.box("rust", math.cos(a) * 0.76 - 0.07, math.cos(a) * 0.76 + 0.07, math.sin(a) * 0.76 - 0.07, math.sin(a) * 0.76 + 0.07, 0.35, 0.50)
    t.at(0, 0, 0, -28)
    t.box("blue", -0.62, 0.34, -0.44, 0.44, 0.52, 0.66)
    t.hull("blue", [(x, y, z) for x, z in ((-0.95, 0.62), (-0.30, 0.62), (-0.95, 1.52), (-0.36, 1.62)) for y in (-0.40, 0.40)])      # the cabin
    t.hull("rust", [(x, y, z) for x, z in ((-1.06, 1.52), (-0.26, 1.64), (-1.06, 1.62), (-0.26, 1.74)) for y in (-0.50, 0.50)])
    for s in (-1, 1):
        t.box("bone", -0.82, -0.44, min(s * 0.40, s * 0.44), max(s * 0.40, s * 0.44), 1.02, 1.42)
        t.box("dark", -0.77, -0.49, min(s * 0.42, s * 0.46), max(s * 0.42, s * 0.46), 1.07, 1.37)
        t.hull("blue", [(x, s * 0.20 + y, z) for x, z in ((-0.06, 0.62), (0.20, 0.62), (0.02, 2.55), (0.12, 2.55)) for y in (-0.06, 0.06)])   # the mast's two cheeks
        t.hull("blue", [(x, s * (0.20 - 0.10 * k) + y, z) for x, z, k in ((0.10, 0.98, 0), (0.22, 0.86, 0), (2.18, 2.82, 1), (2.28, 2.70, 1)) for y in (-0.055, 0.055)])        # the jib
        t.limb("iron", [(0.08, s * 0.17, 2.52), (2.20, s * 0.10, 2.78)], 0.038, 6)
        t.limb("iron", [(0.06, s * 0.17, 2.50), (-0.86, s * 0.30, 1.62)], 0.038, 6)
    for k in (0.28, 0.52, 0.76):
        t.box("rust", 0.16 + 2.07 * k - 0.05, 0.16 + 2.07 * k + 0.05, -0.20, 0.20, 0.92 + 1.84 * k - 0.05, 0.92 + 1.84 * k + 0.05)
    t.limb("brass", [(2.22, -0.13, 2.77), (2.22, 0.13, 2.77)], 0.17, 14)
    t.limb("brass", [(0.07, -0.25, 2.54), (0.07, 0.25, 2.54)], 0.13, 12)
    t.limb("wood", [(0.34, -0.30, 0.90), (0.34, 0.30, 0.90)], 0.17, 12)          # the winch and its wheel
    t.ring("iron", (0.34, -0.40, 0.90), 0.27, 0.035, "y", 16)
    for k in range(2):
        t.limb("iron", [(0.34 + math.cos(k * 1.571) * 0.25 * q, -0.40, 0.90 + math.sin(k * 1.571) * 0.25 * q) for q in (-1, 1)], 0.026, 5)
    t.limb("rope", [(0.40, 0, 1.04), (2.14, 0, 2.90)], 0.024, 5)
    return t


def jib_hook():
    """Its top is where it swings."""
    t = Thing()
    t.limb("rope", [(0, 0, 0.0), (0, 0, -0.95)], 0.026, 5)
    t.limb("brass", [(0, -0.07, -1.02), (0, 0.07, -1.02)], 0.15, 12)
    t.limb("iron", [(0, 0, -1.08), (0, 0, -1.26), (0.11, 0, -1.40), (0.05, 0, -1.55), (-0.11, 0, -1.54), (-0.17, 0, -1.40)], [0.05, 0.06, 0.065, 0.065, 0.05, 0.02], 8)
    return t


def hammer():
    """A steam hammer that struck once too often: one leg has given way, the head hangs askew over its anvil."""
    t, r = Thing(), random.Random(9)
    for i in range(7):
        a = i * math.tau / 7 + 0.2
        t.hewn("stone", r, (math.cos(a) * 1.15, math.sin(a) * 0.80, 0.10), (0.95, 0.72, 0.34), a, 0.04, 0.5, 0.08)
    t.box("dark", -0.55, 0.55, -0.48, 0.48, 0.1, 0.55)                            # the anvil
    t.hull("iron", [(x * k, y * k, z) for k, z in ((0.50, 0.52), (0.40, 0.72), (0.52, 0.94)) for x in (-1, 1) for y in (-1, 1)])
    t.hull("rust", [(x, y, z) for x in (-0.16, 0.22) for y in (-0.30, 0.34) for z in (0.94, 1.06)])
    t.at(0, 0, 0, 0, 0, 9)
    for s in (-1, 1):                                                               # two bowed legs of one casting
        path = [(s * 1.22, 0, 0.12), (s * 1.10, 0, 1.0), (s * 0.82, 0, 1.85), (s * 0.46, 0, 2.45)]
        for (a, _, b), (c, _, d), w, v in zip(path, path[1:], (0.30, 0.24, 0.20), (0.24, 0.20, 0.20)):
            if s > 0 and b < 0.5:
                b, a = 0.62, 1.16                                                   # broken off above its foot
            t.hull("green", [(x + q * k, y * k2, z) for x, z, k in ((a, b, w), (c, d, v)) for q in (-1, 1) for y, k2 in ((-0.34, 1), (0.34, 1))])
    t.box("green", -0.70, 0.70, -0.40, 0.40, 2.32, 2.62)
    t.limb("green", [(0, 0, 2.55), (0, 0, 3.35)], 0.42, 18)                         # its cylinder
    for z in (2.68, 3.28):
        t.limb("brass", [(0, 0, z - 0.06), (0, 0, z + 0.06)], 0.49, 18)
    t.limb("iron", [(0, 0, 3.34), (0, 0, 3.52), (0, 0, 3.62)], [0.36, 0.30, 0.10], 14)
    t.limb("copper", [(0.40, 0.10, 3.05), (0.72, 0.14, 3.05), (0.84, 0.16, 2.90), (0.86, 0.16, 2.62)], 0.085, 9)
    t.limb("iron", [(0, 0, 2.40), (0, 0, 1.75)], 0.12, 10)
    t.hull("iron", [(x, y, z) for x in (-0.34, 0.34) for y in (-0.34, 0.34) for z in (1.42, 1.86)] + [(x, y, 1.30) for x in (-0.28, 0.28) for y in (-0.28, 0.28)])
    t.limb("brass", [(-0.52, -0.38, 2.75), (-0.66, -0.52, 2.30)], [0.03, 0.045], 6)
    t.at()
    t.hull("green", [(x, y, z) for x, z in ((1.05, 0.05), (1.62, 0.05), (1.14, 0.44), (1.50, 0.56)) for y in (-0.34, 0.34)])   # the foot that stayed
    t.at(1.55, -0.95, 0.16, 38, 0, 84)
    t.hull("green", [(x, y, z) for x in (-0.20, 0.20) for y in (-0.28, 0.28) for z in (-0.35, 0.40)])
    t.at()
    for i in range(7):
        t.hewn("rust", r, (1.15 + r.uniform(-0.5, 0.7), -0.55 + r.uniform(-0.45, 0.3), 0.05), (0.24, 0.20, 0.16), r.uniform(0, 3), 0.3, 0.8, 0.2)
    return t


def tub(t, paint, r, full=None):
    """A tipping wagon as miners push it, 1.5 long, its wheels at z = 0."""
    for s in (-1, 1):
        t.box("dark", -0.68, 0.68, s * 0.30 - 0.05, s * 0.30 + 0.05, 0.22, 0.34)
        for x in (-0.42, 0.42):
            t.limb("iron", [(x, s * 0.34, 0.19), (x, s * 0.46, 0.19)], 0.19, 14)
            t.limb("rust", [(x, s * 0.44, 0.19), (x, s * 0.50, 0.19)], 0.07, 8)
    low, high = [(x, y, 0.36) for x in (-0.42, 0.42) for y in (-0.22, 0.22)], [(x, y, 1.02) for x in (-0.72, 0.72) for y in (-0.48, 0.48)]
    for s in (-1, 1):                                                               # four sides and a floor, so that it is hollow
        t.hull(paint, [p for p in low + high if p[1] * s > 0] + [(x * 0.92, y - s * 0.07, z) for x, y, z in low + high if y * s > 0])
        t.hull(paint, [p for p in low + high if p[0] * s > 0] + [(x - s * 0.07, y * 0.92, z) for x, y, z in low + high if x * s > 0])
        t.box("iron", -0.78, 0.78, min(s * 0.45, s * 0.55), max(s * 0.45, s * 0.55), 0.98, 1.08)
        t.box("iron", min(s * 0.68, s * 0.78), max(s * 0.68, s * 0.78), -0.55, 0.55, 0.98, 1.08)
        for x in (-0.34, 0.34):
            t.hull("iron", [(x * k + q, s * y, z) for k, y, z in ((0.9, 0.22, 0.34), (1.1, 0.50, 1.0)) for q in (-0.045, 0.045)] + [(x * k + q, s * (y + 0.035), z) for k, y, z in ((0.9, 0.22, 0.34), (1.1, 0.50, 1.0)) for q in (-0.045, 0.045)])
    t.box(paint, -0.42, 0.42, -0.22, 0.22, 0.33, 0.42)
    if full:
        t.box(full, -0.54, 0.54, -0.34, 0.34, 0.5, 0.86)
        for i in range(14):
            t.hewn(full, r, (r.uniform(-0.48, 0.48), r.uniform(-0.28, 0.28), 0.90 + r.uniform(0, 0.10)), (0.30, 0.26, 0.22), r.uniform(0, 3), 0.3, 0.8, 0.2)


def wagons():
    """Three tubs that nobody fetched: one stands full, one lies across it, one has spilled."""
    t, r = Thing(), random.Random(12)
    t.at(-0.45, 0.45, 0, 12)
    tub(t, "blue", r, "coal")
    t.at(-0.10, 0.42, 1.14, -24, 0, 9)
    tub(t, "red", r)
    t.at(0.55, -0.72, 0.50, -32, 97)
    tub(t, "ochre", r)
    t.at()
    for i in range(16):
        a, q = r.uniform(-2.2, -0.6), r.uniform(0.3, 1.0)
        t.hewn("coal", r, (0.30 + math.cos(a) * q, -0.95 + math.sin(a) * q * 0.55, 0.06), (0.26, 0.22, 0.20), r.uniform(0, 3), 0.3, 0.8, 0.2)
    return t


def founder():
    """The founder in green bronze, fallen off his plinth on his back: a bald head, a great moustache and beard, a long coat. His boots
    still stand up there, his hat has rolled to his side, and he still holds up his wheel."""
    t, r = Thing(), random.Random(14)
    t.at(-1.42, 0.62, 0, 8)
    for z0, z1, q in ((0, 0.24, 0.74), (0.24, 0.84, 0.55), (0.84, 1.02, 0.66)):
        t.box("stone", -q, q, -q, q, z0, z1)
    t.box("brass", -0.34, 0.34, -0.60, -0.53, 0.40, 0.68)
    for s in (-1, 1):
        t.limb("bronze", [(s * 0.22, -0.34, 1.08), (s * 0.22, -0.12, 1.12), (s * 0.22, 0.10, 1.12)], [0.11, 0.15, 0.15], 10)
        t.limb("bronze", [(s * 0.22, 0.05, 1.1), (s * 0.22, 0.05, 1.60 - 0.13 * s)], [0.15, 0.13], 10)
        t.limb("green", [(s * 0.22, 0.05, 1.36 - 0.13 * s), (s * 0.22, 0.05, 1.46 - 0.13 * s)], 0.165, 10)
    # lying, his head toward +x: what looks to -x here looks to the sky
    t.at(0.42, -0.18, 0.40, -20, 0, 84)
    oval = lambda z, a, b: [(math.cos(k * math.tau / 14) * a, math.sin(k * math.tau / 14) * b, z) for k in range(14)]
    for s in (-1, 1):
        t.limb("green", [(0.02, s * 0.20, -1.14), (0.0, s * 0.19, -0.60)], [0.13, 0.17], 10)
        t.hull("green", [(x, s * y, z) for x in (-0.26, 0.16) for y, z in ((0.04, -0.08), (0.34, -0.08), (0.13, -0.90), (0.52, -0.84))])      # the skirts of his coat
    t.hull("green", oval(-0.14, 0.25, 0.34) + oval(0.46, 0.32, 0.47) + oval(0.62, 0.26, 0.47) + oval(0.80, 0.14, 0.18))
    t.limb("dark", [(0, 0, -0.17), (0, 0, -0.03)], 0.355, 16)
    t.box("brass", -0.42, -0.32, -0.10, 0.10, -0.19, 0.0)
    for s in (-1, 1):                                                               # lapels
        t.hull("bronze", [(x, s * y, z) for x in (-0.39, -0.27) for y, z in ((0.03, 0.02), (0.13, 0.02), (0.12, 0.64), (0.36, 0.56), (0.30, 0.36))])
    for z in (0.10, 0.27):
        t.limb("brass", [(-0.33, 0.20, z), (-0.40, 0.20, z)], 0.045, 8)
    t.m = t.m @ Matrix.Translation((0, 0, 0.74)) @ Matrix.Scale(1.30, 4) @ Matrix.Translation((0, 0, -0.74))      # larger than life
    ball(t, "bronze", (0, 0, 1.12), 0.36, 1.08, 14)
    t.limb("bronze", [(-0.34, 0, 1.18), (-0.45, 0, 1.08)], [0.055, 0.085], 9)        # nose
    for s in (-1, 1):
        t.limb("dark", [(-0.24, s * 0.145, 1.20), (-0.345, s * 0.145, 1.20)], 0.078, 10)
        t.hull("pale_bronze", [(x, s * y, z) for x in (-0.37, -0.28) for y, z in ((0.05, 1.265), (0.05, 1.33), (0.25, 1.26), (0.24, 1.315))])      # brows
        t.limb("pale_bronze", [(-0.38, s * 0.02, 1.00), (-0.41, s * 0.15, 0.94), (-0.34, s * 0.30, 0.96), (-0.27, s * 0.40, 1.06)], [0.085, 0.100, 0.070, 0.020], 9)
        t.limb("pale_bronze", [(-0.10, s * 0.34, 1.02), (-0.06, s * 0.36, 1.22)], [0.07, 0.06], 8)      # what hair he had
    t.hull("pale_bronze", [(x, y, z) for x in (-0.38, -0.16) for y, z in ((-0.25, 0.94), (0.25, 0.94), (-0.24, 0.72), (0.24, 0.72), (0, 0.46))])      # beard
    t.at(0.42, -0.18, 0.40, -20, 0, 84)
    t.limb("green", [(0, 0.44, 0.62), (-0.10, 0.66, 0.26), (-0.36, 0.34, 0.10), (-0.40, 0.18, 0.14)], [0.16, 0.15, 0.12, 0.13], 10)     # one hand on his breast
    t.limb("green", [(0, -0.44, 0.62), (-0.04, -0.72, 0.90), (-0.10, -0.80, 1.30), (-0.14, -0.78, 1.44)], [0.16, 0.15, 0.12, 0.14], 10)   # the other holds the wheel
    for at in ((-0.42, 0.16, 0.15), (-0.15, -0.79, 1.46)):
        ball(t, "bronze", at, 0.16, 1.0, 10)
    t.ring("brass", (-0.16, -0.80, 1.60), 0.26, 0.070, "x", 20)
    for k in range(8):
        a = k * math.tau / 8
        y, z = -0.80 + math.cos(a) * 0.36, 1.60 + math.sin(a) * 0.36
        t.box("brass", -0.22, -0.10, y - 0.055, y + 0.055, z - 0.055, z + 0.055)
    for k in range(2):
        t.limb("brass", [(-0.16, -0.80 + math.cos(k * 1.571 + 0.4) * 0.24 * q, 1.60 + math.sin(k * 1.571 + 0.4) * 0.24 * q) for q in (-1, 1)], 0.035, 6)
    t.at(1.55, 1.02, 0.02, 0, -12, 10)                                              # his hat
    t.limb("bronze", [(0, 0, 0.02), (0, 0, 0.09)], 0.42, 18)
    t.limb("bronze", [(0, 0, 0.06), (0, 0, 0.56)], [0.27, 0.30], 16)
    t.limb("dark", [(0, 0, 0.11), (0, 0, 0.23)], 0.30, 16)
    t.at()
    for i in range(9):
        t.hewn("stone", r, (-0.75 + r.uniform(-0.4, 0.7), -0.55 + r.uniform(-0.45, 0.25), 0.05), (0.27, 0.23, 0.18), r.uniform(0, 3), 0.3, 0.8, 0.2)
    return t


def line():
    """A washing line between two posts, a basket under it."""
    t = Thing()
    for s in (-1, 1):
        t.limb("wood", [(s * 1.18, 0, 0), (s * 1.24, 0, 2.35)], [0.09, 0.08], 8)
        t.limb("wood", [(s * 1.23, -0.24, 2.22), (s * 1.23, 0.24, 2.22)], 0.06, 7)
        t.hull("stone", [(s * 1.18 + x, y, z) for x in (-0.20, 0.20) for y in (-0.20, 0.20) for z in (0, 0.14)])
        t.limb("rope", [(s * 1.23, 0, 2.18), (s * 1.02, 0.50, 0.03)], 0.030, 5)
    t.limb("rope", [(-1.23 + 0.246 * i, -0.10, 2.22 - 0.16 * math.sin(math.pi * i / 10)) for i in range(11)], 0.034, 5)
    t.limb("sack", [(0.55, -0.42, 0), (0.55, -0.42, 0.26)], [0.24, 0.31], 14)
    t.ring("rope", (0.55, -0.42, 0.26), 0.31, 0.035, "z", 16)
    t.limb("cream", [(0.45, -0.42, 0.26), (0.60, -0.38, 0.33), (0.70, -0.46, 0.27)], [0.10, 0.14, 0.08], 9)
    return t


def cloth_line():
    """What hangs on it: a striped shirt, overalls in worn blue, a towel. It blows."""
    t = Thing()
    top = lambda x: 2.22 - 0.16 * math.sin(math.pi * (x + 1.23) / 2.46)

    def sheet(paint, x0, x1, z1, flare=0.0):
        n = 4
        for i in range(n):                                                          # hung in folds
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            k = 0.05 * (-1) ** i
            m = (x0 + x1) / 2
            t.hull(paint, [(x + (x - m) * flare * q, -0.10 + y + d * q * 1.6, z) for x, d in ((a, -k), (b, k)) for y in (-0.030, 0.030) for z, q in ((top(x), 0.3), (z1, 1.0))])
    sheet("bone", -1.06, -0.34, 1.02, 0.12)
    for z in (1.16, 1.42, 1.68):
        t.hull("red", [(x, y, z + q) for x in (-1.10, -0.30) for y in (-0.19, 0.0) for q in (-0.055, 0.055)])
    for s, x in ((-1, -1.06), (1, -0.34)):
        t.hull("bone", [(x - s * 0.08, y, top(x)) for y in (-0.16, -0.04)] + [(x + s * a, y, z) for a, z in ((0.20, 1.42), (0.04, 1.32), (-0.05, 1.66)) for y in (-0.16, -0.04)])
    sheet("blue", -0.22, 0.38, 1.20)
    for x in (-0.24, 0.10):
        t.hull("blue", [(x + q, -0.10 + y, z) for q in (0, 0.28) for y in (-0.065, 0.065) for z in (0.50, 1.30)])
    t.box("ochre", -0.08, 0.24, -0.20, -0.10, 1.52, 1.80)
    sheet("green", 0.52, 1.10, 1.14, 0.05)
    for z in (1.22, 1.36):
        t.hull("cream", [(x, y, z + q) for x in (0.49, 1.13) for y in (-0.20, 0.0) for q in (-0.035, 0.035)])
    return t


def boiler():
    """It lies on two saddles: copper gone green, bands, a fire door, a dome, a valve with a red wheel. Steam comes at STEAM."""
    t = Thing()
    for x in (-0.72, 0.62):
        t.hull("stone", [(x + q, y, z) for q in (-0.15, 0.15) for y, z in ((-0.62, 0), (0.62, 0), (-0.52, 0.42), (0.52, 0.42))])
    t.limb("green", [(-1.18, 0, 0.92), (-1.10, 0, 0.92), (1.05, 0, 0.92), (1.20, 0, 0.92), (1.27, 0, 0.92)], [0.50, 0.62, 0.62, 0.50, 0.15], 20)
    for x in (-1.0, -0.36, 0.30, 0.96):
        t.limb("iron", [(x - 0.05, 0, 0.92), (x + 0.05, 0, 0.92)], 0.665, 20)
    t.limb("iron", [(-1.16, 0, 0.90), (-1.25, 0, 0.90)], [0.44, 0.42], 16)
    t.box("dark", -1.33, -1.22, -0.24, 0.24, 0.66, 1.06)
    t.limb("brass", [(-1.34, 0.15, 0.80), (-1.34, 0.15, 0.94)], 0.030, 6)
    t.limb("brass", [(-0.34, 0, 1.48), (-0.34, 0, 1.72), (-0.34, 0, 1.84)], [0.27, 0.25, 0.08], 14)
    t.limb("rust", [(-0.86, 0, 1.45), (-0.86, 0, 2.28)], [0.17, 0.15], 12)
    t.limb("iron", [(-0.86, 0, 2.24), (-0.86, 0, 2.38)], 0.21, 12)
    t.limb("copper", [(0.55, 0, 1.45), (0.55, 0, 1.78), (0.62, -0.10, 1.92), (0.74, -0.30, 1.92), (0.80, -0.56, 1.88), (0.80, -0.80, 1.70), (0.80, -0.82, 0.05)], 0.085, 9)
    t.limb("brass", [(0.80, -0.82, 0.92), (0.80, -0.82, 1.14)], 0.15, 10)
    t.limb("brass", [(0.80, -0.82, 1.03), (0.80, -1.02, 1.03)], 0.05, 7)
    t.ring("red", (0.80, -1.03, 1.03), 0.20, 0.036, "y", 16)
    for k in range(2):
        t.limb("red", [(0.80 + math.cos(k * 1.571 + 0.4) * 0.19 * q, -1.03, 1.03 + math.sin(k * 1.571 + 0.4) * 0.19 * q) for q in (-1, 1)], 0.026, 5)
    t.limb("brass", [(0.10, -0.50, 1.36), (0.10, -0.62, 1.46)], 0.17, 14)
    t.limb("bone", [(0.10, -0.60, 1.445), (0.10, -0.635, 1.474)], 0.13, 14)
    return t


def signalbox():
    """A hut for one man who throws the points: boards in worn blue, a window on every side, a lamp under its eaves, levers before it."""
    t, r = Thing(), random.Random(16)
    for x in (-0.66, 0.66):
        for y in (-0.56, 0.56):
            t.box("wood", x - 0.10, x + 0.10, y - 0.10, y + 0.10, 0, 0.5)
    t.box("wood", -0.92, 0.92, -0.86, 0.80, 0.42, 0.55)
    t.box("dark", -0.66, 0.66, -0.56, 0.56, 0.5, 1.95)
    for s in (-1, 1):
        for i in range(8):
            x0 = -0.74 + 0.185 * i
            t.box("blue", x0 + 0.012, x0 + 0.173, min(s * 0.56, s * 0.63), max(s * 0.56, s * 0.63), 0.55, 1.18 + r.uniform(-0.01, 0.01))
        for i in range(7):
            y0 = -0.63 + 0.18 * i
            t.box("blue", min(s * 0.66, s * 0.74), max(s * 0.66, s * 0.74), y0 + 0.012, y0 + 0.168, 0.55, 1.18 + r.uniform(-0.01, 0.01))
        t.box("bone", -0.78, 0.78, min(s * 0.58, s * 0.68), max(s * 0.58, s * 0.68), 1.15, 1.25)
        t.box("bone", min(s * 0.68, s * 0.79), max(s * 0.68, s * 0.79), -0.68, 0.68, 1.15, 1.25)
        for x in (-0.70, 0.0, 0.70):
            t.box("bone", x - 0.05, x + 0.05, min(s * 0.57, s * 0.66), max(s * 0.57, s * 0.66), 1.2, 1.95)
        for y in (-0.58, 0.0, 0.58):
            t.box("bone", min(s * 0.67, s * 0.77), max(s * 0.67, s * 0.77), y - 0.05, y + 0.05, 1.2, 1.95)
        t.hull("rust", [(x, s * y, z) for x in (-1.02, 1.02) for y, z in ((0.92, 1.88), (0.92, 1.97), (-0.03, 2.42), (-0.03, 2.54))])
        for x in (-0.68, 0, 0.68):
            t.hull("red", [(x + q, s * y, z) for q in (-0.05, 0.05) for y, z in ((0.93, 1.96), (0.93, 2.01), (-0.03, 2.53), (-0.03, 2.58))])
        t.hull("bone", [(s * 0.70 + q, y, z) for q in (-0.05, 0.05) for y, z in ((-0.62, 1.92), (0.62, 1.92), (0, 2.38))])
    t.limb("iron", [(0.50, 0.40, 2.05), (0.50, 0.40, 2.86)], 0.09, 9)
    t.limb("iron", [(0.50, 0.40, 2.80), (0.50, 0.40, 2.92)], 0.14, 9)
    for i, a in enumerate((-16, 14, -12)):
        x = -0.60 + 0.24 * i
        t.limb("iron", [(x, -0.78, 0.5), (x, -0.78 + 0.5 * math.sin(math.radians(a)), 0.5 + 0.55)], 0.032, 6)
        t.limb(("red", "bone", "green")[i], [(x, -0.78 + 0.5 * math.sin(math.radians(a)), 1.0), (x, -0.78 + 0.6 * math.sin(math.radians(a)), 1.18)], 0.048, 7)
    for i in range(3):
        t.box("wood", 0.34, 0.82, -1.18 + 0.12 * i, -0.90 + 0.05 * i, 0.10 + 0.14 * i, 0.16 + 0.14 * i)
    return t


def signalbox_lit():
    t = Thing()
    for s in (-1, 1):
        t.box("glow", -0.64, 0.64, min(s * 0.555, s * 0.585), max(s * 0.555, s * 0.585), 1.27, 1.86)
        t.box("glow", min(s * 0.655, s * 0.685), max(s * 0.655, s * 0.685), -0.52, 0.52, 1.27, 1.86)
    return t


def coalheap():
    """Coal tipped in a heap, a barrow run up against it, a shovel left standing in it."""
    t, r = Thing(), random.Random(18)
    f = lambda x, y: max(0.0, 0.92 * (1 - math.hypot(x / 1.25, y / 1.05) ** 1.25) + 0.05 * math.sin(x * 7 + 2) * math.sin(y * 8))
    t.solid("coal", f, -1.25, 1.25, -1.1, 1.1, (36, 32))
    for i in range(46):
        a, q = r.uniform(0, math.tau), r.uniform(0.05, 1.08)
        x, y = math.cos(a) * q * 1.25, math.sin(a) * q * 1.05
        t.hewn("coal", r, (x, y, f(x, y) + 0.05), (0.34, 0.30, 0.25), r.uniform(0, 3), 0.35, 0.8, 0.2)
    t.limb("pale", [(0.30, 0.10, 0.72), (0.44, 0.22, 1.62)], 0.042, 7)
    t.limb("pale", [(0.33, 0.25, 1.62), (0.55, 0.20, 1.64)], 0.042, 7)
    t.at(-0.95, -0.98, 0, 24)
    t.hull("red", [(x, y, z) for x, y, z in ((-0.42, -0.24, 0.34), (-0.42, 0.24, 0.34), (0.40, -0.22, 0.28), (0.40, 0.22, 0.28), (-0.50, -0.36, 0.68), (-0.50, 0.36, 0.68), (0.66, -0.34, 0.66), (0.66, 0.34, 0.66))])
    t.box("coal", -0.38, 0.50, -0.27, 0.27, 0.6, 0.72)
    for i in range(6):
        t.hewn("coal", r, (r.uniform(-0.3, 0.45), r.uniform(-0.2, 0.2), 0.74), (0.24, 0.22, 0.18), r.uniform(0, 3), 0.3, 0.8, 0.2)
    for s in (-1, 1):
        t.limb("wood", [(0.72, s * 0.12, 0.24), (-0.3, s * 0.26, 0.32), (-1.05, s * 0.32, 0.46)], 0.045, 7)
        t.limb("wood", [(-0.30, s * 0.26, 0.32), (-0.36, s * 0.27, 0.0)], 0.045, 7)
    t.limb("iron", [(0.80, -0.06, 0.23), (0.80, 0.06, 0.23)], 0.23, 16)
    return t


# name: (make, triangles, voxel)
THINGS = {"drum": (drum, 620, 0.026), "coils": (coils, 640, 0.024), "covered": (covered, 760, 0.030), "heap": (heap, 480, 0.026), "rack": (rack, 820, 0.022),
    "low_lunch": (lunch, 300, 0.014), "low_lanterns": (lanterns, 220, 0.012), "low_buckets": (buckets, 280, 0.014), "low_wheels": (wheels, 360, 0.016),
    "jib": (jib, 1100, 0.026), "jib_hook": (jib_hook, 140, 0.018), "hammer": (hammer, 1000, 0.030), "wagons": (wagons, 1100, 0.026), "founder": (founder, 1300, 0.024), "line": (line, 260, 0.018), "cloth_line": (cloth_line, 320, 0.018),
    "boiler": (boiler, 800, 0.024), "signalbox": (signalbox, 1000, 0.026), "coalheap": (coalheap, 620, 0.030)}
LIT = {"low_lanterns": (lanterns_lit, 60, 0.014), "signalbox": (signalbox_lit, 40, 0.024)}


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


def join(obs, *_):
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
    made, sizes = [], {}
    for n, (make, tris, voxel) in all_.items():
        bm, form = melt(make())
        _forms.append(form)
        p = form[0]
        sizes[n] = [round(float(q), 2) for q in (min(v.x for v in p), -max(v.y for v in p), max(v.x for v in p), -min(v.y for v in p), max(v.z for v in p))]
        made.append((n, bm, tris, plain, voxel, True))
    if name == "things":
        for n, q in sizes.items():
            if n.startswith("low_") and q[4] > 0.35:
                raise SystemExit("%s is %.2f high: one walks there" % (n, q[4]))
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "foundry_props.json"), "w") as f:
            f.write("{\n" + ",\n".join(json.dumps(n) + ": " + json.dumps(q) for n, q in sizes.items()) + "\n}\n")
    sculpt.bake(name, made, PAINTS["iron"] + (None, None), size, 8, 0.05)


if __name__ == "__main__":
    for s in sys.argv[1:] or ("things", "lit"):
        bake(s, THINGS if s == "things" else LIT, 2048 if s == "things" else 128)
