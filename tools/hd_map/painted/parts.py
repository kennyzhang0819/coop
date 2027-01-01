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


def turned(t, paint, rows, x=0.0, y=0.0, z=0.0, n=12):
    """A thing off the wheel: (height, radius), from its foot."""
    t.limb(paint, [(x, y, z + h) for h, _ in rows], [q for _, q in rows], n)


def round_at(rows, h):
    for (a, p), (b, q) in zip(rows, rows[1:]):
        if a <= h <= b:
            return p + (q - p) * (h - a) / max(1e-6, b - a)
    return rows[-1][1]


def belt(t, paint, rows, a, b, out=0.014, n=12):
    """A painted belt round a pot."""
    hs = [a] + [h for h, _ in rows if a < h < b] + [b]
    t.limb(paint, [(0, 0, h) for h in hs], [round_at(rows, h) + out for h in hs], n)


def teeth(t, paint, rows, a, b, n=9, out=0.02, up=True):
    """Triangles round a pot."""
    for i in range(n):
        m = (i + 0.5) * math.tau / n
        w = math.pi / n * 0.80
        pts = [(m - w, a if up else b), (m + w, a if up else b), (m, b if up else a)]
        t.hull(paint, [(math.cos(k) * (round_at(rows, h) + o), math.sin(k) * (round_at(rows, h) + o), h) for k, h in pts for o in (-0.02, out)])


def rug(t, w, d, z, ground, border, mark, n=3, tassels=True):
    """A rug that lies, w and d half its sides, its pattern laid on."""
    t.box(ground, -w, w, -d, d, z, z + 0.034)
    e, h = 0.16 * d + 0.02, z + 0.034
    for s in (-1, 1):
        t.box(border, -w, w, min(s * d, s * (d - e)), max(s * d, s * (d - e)), h - 0.01, h + 0.010)
        t.box(border, min(s * w, s * (w - e)), max(s * w, s * (w - e)), -d, d, h - 0.01, h + 0.009)
        m = max(4, round(w * 2 / 0.28))
        for i in range(m):
            x = -w + (i + 0.5) * 2 * w / m
            t.hull(mark, [(x + q * w / m * 0.75, s * (d - 0.02 - k * (e - 0.05)), g) for q, k in ((-1, 0), (1, 0), (0, 1)) for g in (h, h + 0.018)])
        if tassels:
            for i in range(round(d * 2 / 0.13)):
                y = -d + 0.06 + i * 0.13
                t.hull("cream", [(s * (w + a), y + b, g) for a, b in ((-0.01, -0.03), (-0.01, 0.03), (0.10, -0.045), (0.10, 0.045)) for g in (z + 0.002, z + 0.022)])
    a = (w - e) / n
    for i in range(n):
        x = -(w - e) + a * (2 * i + 1)
        for q, paint, g in ((0.86, border, 0.010), (0.56, mark, 0.018), (0.26, ground, 0.026)):
            t.hull(paint, [(x + u * a * q, v * (d - e) * q * 0.92, k) for u, v in ((-1, 0), (1, 0), (0, -1), (0, 1)) for k in (h - 0.01, h + g)])


def stone_ring(t, r, paint, q, h, n, wide=0.30):
    for i in range(n):
        a = i * math.tau / n
        t.hewn(paint, r, (math.cos(a) * q, math.sin(a) * q, h / 2), (wide, q * 6.0 / n, h + r.uniform(-0.03, 0.04)), a, 0.03, 0.35, 0.05)


def rock(t, r, paint, at, size, turn=0.0, n=16, sunk=0.25):
    """A boulder of few clean planes. sunk: how much of it is under the ground."""
    c, s = math.cos(turn), math.sin(turn)
    pts = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = i * 2.39996 + r.uniform(-0.25, 0.25)
        q = math.sqrt(1 - z * z)
        v = [math.copysign(abs(k) ** 0.72, k) * r.uniform(0.86, 1.06) for k in (math.cos(a) * q, math.sin(a) * q, z)]
        x, y = v[0] * size[0] / 2, v[1] * size[1] / 2
        pts.append((at[0] + x * c - y * s, at[1] + x * s + y * c, max(-0.06, at[2] + (v[2] * 0.5 + 0.5 - sunk) * size[2])))
    t.hull(paint, pts)


def board(t, r, paint, at, size, turn=0.0, tip=0.0, jag=False):
    """A plank along x from its middle; jag: its far end is broken."""
    l, w, h = (v / 2 for v in size)
    c, s = math.cos(turn), math.sin(turn)
    ends = [(-l, -w), (-l, w), (l, -w), (l, w)] if not jag else [(-l, -w), (-l, w), (l * 0.72, -w), (l * 0.94, -w * 0.45), (l * 0.70, 0), (l, w * 0.5), (l * 0.80, w)]
    if not jag:
        t.hull(paint, [(at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z + x * tip) for x, y in ends for z in (-h, h)])
        return
    for a, b, e in ((-w, -w * 0.33, 0.95), (-w * 0.33, w * 0.33, 0.70), (w * 0.33, w, 1.0)):  # as three splinters
        m = (a + b) / 2
        t.hull(paint, [(at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z + x * tip) for x, y in ((-l, a), (-l, b), (l * e * 0.80, a), (l * e * 0.80, b), (l * e, m)) for z in (-h, h)])


STAVES = ((0, 0.78), (0.22, 0.95), (0.5, 1.0), (0.78, 0.95), (1.0, 0.78))


def barrel(t, wood, iron, x, y, h=0.95, q=0.36, n=12, open_=None):
    """Upright, its lid a little sunk; open_: the paint of what it holds."""
    rows = [(z * h, k * q) for z, k in STAVES]
    turned(t, wood, rows, x, y, 0, n)
    for z in (0.10, 0.34, 0.66, 0.90):
        a, b = z * h - 0.032, z * h + 0.032
        t.limb(iron, [(x, y, a), (x, y, b)], [round_at(rows, a) + 0.016, round_at(rows, b) + 0.016], n)
    t.limb("dark" if open_ else wood, [(x, y, h), (x, y, h + 0.012)], q * 0.66, n)
    if open_:
        for i in range(6):
            a = i * 1.05
            ball(t, open_, (x + math.cos(a) * q * 0.38, y + math.sin(a) * q * 0.38, h + 0.02), q * 0.24, 0.9, 7)
        ball(t, open_, (x, y, h + 0.07), q * 0.25, 0.9, 7)
    else:
        t.box("pale", x - q * 0.58, x + q * 0.58, y - 0.045, y + 0.045, h + 0.005, h + 0.028)


def sack(t, r, paint, tie, x, y, s=1.0, lean=0.0):
    """Tied at its neck, sitting on its own weight."""
    rows = ((0, 0.25), (0.05, 0.33), (0.17, 0.37), (0.34, 0.30), (0.46, 0.15), (0.52, 0.10), (0.60, 0.15), (0.67, 0.19), (0.61, 0.05))
    t.limb(paint, [(x + lean * z * z * s, y + 0.03 * math.sin(z * 9) * s, z * s) for z, _ in rows], [q * s for _, q in rows], 10)
    t.limb(tie, [(x + lean * 0.25 * s, y, 0.485 * s), (x + lean * 0.28 * s, y, 0.545 * s)], 0.125 * s, 8)


def wheel(t, at, q, wood="wood", iron="iron", axis="y", gone=(), spokes=8, n=16):
    """Rim, tyre, hub and spokes. gone: of n pieces of its rim, those which are broken off."""
    x, y, z = at
    on = {"y": lambda a, k, o=0: (x + math.cos(a) * k, y + o, z + math.sin(a) * k), "z": lambda a, k, o=0: (x + math.cos(a) * k, y + math.sin(a) * k, z + o), "x": lambda a, k, o=0: (x + o, y + math.cos(a) * k, z + math.sin(a) * k)}[axis]
    left = [i for i in range(n) if i not in gone]
    runs = [left] if not gone else [[i % n for i in range(max(gone) + 1, max(gone) + 1 + n - len(gone))]]
    for run in runs:
        arc = [i * math.tau / n for i in range(run[0], run[0] + len(run) + 1)]
        for paint, k, w in ((wood, 0.90, 0.055), (iron, 0.985, 0.036)):
            t.limb(paint, [on(a, q * k) for a in arc], w * (q / 0.55) ** 0.5, 6)
    for i in range(spokes):
        a = (i + 0.35) * math.tau / spokes
        if int(a / math.tau * n) % n in gone:
            t.limb(wood, [on(a, 0.05), on(a, q * 0.5)], [0.036, 0.016], 5)
        else:
            t.limb(wood, [on(a, 0.05), on(a, q * 0.86)], 0.032, 5)
    t.limb(wood, [on(0, 0, -0.085), on(0, 0, 0.085)], 0.105, 9)
    t.limb(iron, [on(0, 0, -0.10), on(0, 0, 0.10)], 0.050, 7)


def emblem(t, paint, at, q, deep=0.03, axis="y", petals=8, ring=True):
    """The wheel of petals that the old road's builders cut into all they made. axis y: it looks to the camera."""
    x, y, z = at
    on = (lambda u, v, o: (x + u, y - o, z + v)) if axis == "y" else (lambda u, v, o: (x + u, y + v, z + o))
    for i in range(petals):
        a = i * math.tau / petals
        c, s = math.cos(a), math.sin(a)
        t.hull(paint, [on((k * c - w * s) * q, (k * s + w * c) * q, o) for k, w in ((0.20, 0), (0.48, -0.13), (0.48, 0.13), (0.76, 0)) for o in (-0.02, deep)])
    t.limb(paint, [on(0, 0, -0.02), on(0, 0, deep)], q * 0.14, 8)
    if ring:
        t.ring(paint, on(0, 0, 0), q * 0.93, deep * 0.9, axis, 18, 5)


def plant(t, r, paint, x, y, s=1.0, n=7):
    """A tuft of grass or leaves at a foot."""
    for i in range(n):
        a = i * math.tau / n + r.uniform(-0.3, 0.3)
        l, h = r.uniform(0.16, 0.26) * s, r.uniform(0.14, 0.30) * s
        c, d = math.cos(a), math.sin(a)
        w = 0.035 * s
        t.hull(paint, [(x - d * w, y + c * w, 0), (x + d * w, y - c * w, 0), (x + c * l * 0.5 - d * w * 1.3, y + d * l * 0.5 + c * w * 1.3, h * 0.8), (x + c * l * 0.5 + d * w * 1.3, y + d * l * 0.5 - c * w * 1.3, h * 0.8), (x + c * l, y + d * l, h * 0.75), (x + c * l * 0.45, y + d * l * 0.45, h * 0.66)])


def split(t, paint, bm, paints=None):
    """Shapes that stone scripts put into one mesh, each a part of its own again. paints: one of them at random for each, with r."""
    bm.faces.ensure_lookup_table()
    left = set(bm.faces)
    for f in list(bm.faces):
        if f not in left:
            continue
        left.discard(f)
        lot, todo = [f], [f]
        while todo:
            for e in todo.pop().edges:
                for g in e.link_faces:
                    if g in left:
                        left.discard(g)
                        lot.append(g)
                        todo.append(g)
        b, new = bmesh.new(), {}
        for g in lot:
            for v in g.verts:
                if v not in new:
                    new[v] = b.verts.new(v.co)
            b.faces.new([new[v] for v in g.verts])
        b.transform(t.m)
        t.parts.append((t.skins.index(paint if not paints else paints[1].choice(paints[0])), b))
    return t


def rivet(t, paint, pts, q=0.03, out=(0, -1, 0), high=0.025):
    """Heads of rivets at these places."""
    for p in pts:
        t.limb(paint, [p, tuple(a + b * high for a, b in zip(p, out))], [q, q * 0.7], 6)


def spokes(t, paint, at, q, n=6, w=0.03):
    """On a wheel that stands across y, towards the camera."""
    x, y, z = at
    for i in range(n):
        a = i * math.tau / n + 0.3
        t.hull(paint, [(x + math.cos(a) * k - math.sin(a) * u, y + d, z + math.sin(a) * k + math.cos(a) * u) for k, u in ((q * 0.25, -w), (q * 0.25, w), (q * 0.86, -w * 0.7), (q * 0.86, w * 0.7)) for d in (-0.03, 0.02)])
