"""What props are built of: shapes that each keep a paint of their own, for crisp.py. Metres; a front looks at the camera (-y)."""
import math

from sculpt import Matrix, Vector, bmesh, hewn
from sculpt import hull as hull_
from sculpt import limb as limb_


class Thing:
    """Shapes, each in its paint. A set's own Thing names its paints in `skins`."""
    skins = []

    def __init__(self):
        self.parts = []
        self.m = Matrix()

    def _add(self, paint, make):
        bm = bmesh.new()
        make(bm)
        bm.transform(self.m)
        self.parts.append((self.skins.index(paint), bm))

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
        n, sides = max(8, n * 4 // 5), min(sides, 5 if t < 0.05 else 6)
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

    def sheet(self, paint, at, n=(14, 5), thick=0.03, out=(0, 1, 0)):
        """A cloth that hangs: at(u, v) -> (x, y, z), u along the line, v downwards, both 0 to 1. out: which way it is thick."""
        def make(bm):
            a, b = ([[bm.verts.new(Vector(at(i / n[0], k / n[1])) + Vector(out) * d) for k in range(n[1] + 1)] for i in range(n[0] + 1)] for d in (-thick / 2, thick / 2))
            rim = [(i, 0) for i in range(n[0])] + [(n[0], k) for k in range(n[1])] + [(i, n[1]) for i in range(n[0], 0, -1)] + [(0, k) for k in range(n[1], 0, -1)]
            for i in range(n[0]):
                for k in range(n[1]):
                    for g in (a, b):
                        bm.faces.new((g[i][k], g[i + 1][k], g[i + 1][k + 1], g[i][k + 1]))
            for (i, k), (j, l) in zip(rim, rim[1:] + rim[:1]):
                bm.faces.new((a[i][k], a[j][l], b[j][l], b[i][k]))
        self._add(paint, make)

    def at(self, x=0.0, y=0.0, z=0.0, turn=0.0, tip=0.0, lean=0.0, size=1.0):
        """What is added from now on stands here. tip: over its front; lean: over its side."""
        self.m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tip), 4, "X") @ Matrix.Rotation(math.radians(lean), 4, "Y") @ Matrix.Scale(size, 4)
        return self


def ball(t, paint, at, q, flat=1.0, n=12):
    x, y, z = at
    t.limb(paint, [(x, y, z + q * flat * math.sin(a)) for a in [-1.5 + 3.0 * i / 8 for i in range(9)]], [q * math.cos(-1.5 + 3.0 * i / 8) for i in range(9)], n)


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
