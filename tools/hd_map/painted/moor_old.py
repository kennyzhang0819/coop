"""The moor's old places: what the old road's builders left in the water and on the moor, the mill, the woodcutter's hut, the oldest tree,
mushrooms. Baked by moor_props.py, which says where each goes; names and the ground each takes up are kept for the plans."""
import math

from moor_props import shingled, start
from parts import ball, board, emblem, plant, rock
from sculpt import Matrix

TAU = math.tau


def prism(t, paint, pts, z0, z1, edge=0.10):
    """A block over a flat outline, its upper edge cut."""
    mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    t.hull(paint, [(x, y, z) for x, y in pts for z in (z0, z1 - edge)] + [(mx + (x - mx) * (1 - edge), my + (y - my) * (1 - edge), z1) for x, y in pts])


def wedge(t, paint, q0, q1, a, b, y0, y1, at=(0, 0), cut=0.05):
    """A stone of an arch in the plane of x and z."""
    pts = []
    for e, y in ((0, y0), (1, y1)):
        for q in (q0, q1):
            for k in (a, (a + b) / 2, b):
                pts.append((at[0] + math.cos(k) * q, y, at[1] + math.sin(k) * q))
    c = [sum(p[i] for p in pts) / len(pts) for i in range(3)]
    small = [tuple(c[i] + (p[i] - c[i]) * (1 - (0 if i == 1 else cut * 1.4)) for i in range(3)) for p in pts]
    t.hull(paint, [(p[0], c[1] + (p[1] - c[1]) * (1 - cut * 1.6), p[2]) for p in pts] + small)


def block(t, r, x0, x1, y0, y1, z0, z1, paint=None, turn=0.0):
    t.hewn(paint or ("stone" if r.random() > 0.2 else "slate"), r, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), turn, 0.006, 0.3, 0.04)


def spiral(t, paint, at, q, turns=2.0, w=0.022, flip=1):
    """Cut by those who were here before the builders."""
    x, y, z = at
    n = int(turns * 9)
    t.limb(paint, [(x + flip * math.cos(k * TAU / 9) * q * (k + 1) / (n + 1), y, z + math.sin(k * TAU / 9) * q * (k + 1) / (n + 1)) for k in range(n + 1)], w, 4)


def menhir(seed, h, w, lean):
    """A standing stone of few planes, a spiral on its face, worn smooth where people lay their hand."""
    t, r = start(seed)
    rows = []
    for z, k in ((-0.3, 1.0), (h * 0.35, 1.06), (h * 0.76, 0.86), (h, 0.44)):
        rows += [(math.cos(a) * w * k * r.uniform(0.92, 1.06) + lean * z, math.sin(a) * w * 0.62 * k, z + math.cos(a) * 0.14 * (z > h * 0.9)) for a in [i * TAU / 7 + 0.22 for i in range(7)]]
    t.hull("stone", rows)
    y = -w * 0.62
    spiral(t, "dark", (lean * h * 0.58, y * 0.97, h * 0.56), w * 0.44, 2.2, 0.020)
    for k in range(3):
        t.limb("dark", [(lean * h * 0.3 - w * 0.34, y * 1.0, h * (0.30 - 0.055 * k)), (lean * h * 0.3, y * 1.03, h * (0.27 - 0.055 * k)), (lean * h * 0.3 + w * 0.34, y * 1.0, h * (0.30 - 0.055 * k))], 0.015, 4)
    for i in range(3):
        a = 2.6 + i * 1.5
        rock(t, r, "stone", (math.cos(a) * w * 1.05, math.sin(a) * w * 0.85, 0), (0.34, 0.28, 0.28), a, 11)
    plant(t, r, "leaf", w * 0.75, -w * 0.55, 1.0, 5)
    return t


def pier(seed, left, right, tall=2.2):
    """Of a bridge that fell: a long foot with a nose against the stream, courses of stone, the stumps of its arches, a piece of its rail."""
    t, r = start(seed)
    nose = lambda l, w: [(-w, -l), (0, -l - w * 0.9), (w, -l), (w, l), (0, l + w * 0.9), (-w, l)]
    prism(t, "slate", nose(1.55, 1.15), -1.4, 0.28, 0.08)
    prism(t, "stone", nose(1.35, 0.95), 0.24, 0.62, 0.05)
    prism(t, "stone", nose(1.33, 0.94), 0.62, 0.98, 0.10)
    k, z = 0, 0.96
    while z < tall - 0.05:
        h = min(0.42, tall - z)
        cuts = (-1.30, -0.45, 0.42, 1.32) if k % 2 else (-1.30, -0.02, 1.32)
        for y0, y1 in zip(cuts, cuts[1:]):
            for x0, x1 in ((-0.90, 0.0), (0.0, 0.90)):
                block(t, r, x0 + 0.008, x1 - 0.008, y0 + 0.008, y1 - 0.008, z, z + h - 0.012)
        z += h
        k += 1
    emblem(t, "slate", (0, -1.32, (0.98 + tall) / 2), 0.34, 0.06)
    for side, n in ((-1, left), (1, right)):
        for i in range(n):  # what is left of an arch, stone by stone
            x0 = 0.90 + i * 0.52
            lift = 0.10 + 0.30 * i - 0.05 * i * i
            for y0, y1 in ((-1.20, -0.42), (-0.40, 0.38), (0.40, 1.20)):
                if i == n - 1 and n > 1 and y0 > 0:
                    continue
                block(t, r, *sorted((side * (x0 + 0.01), side * (x0 + 0.52))), y0, y1, tall - 0.72 + lift, tall + 0.04 + lift * 0.45)
    if left + right > 2:  # its rail
        for y, x0, x1 in ((-1.16, -0.90, 0.60), (1.18, -0.30, 0.96)):
            n = round((x1 - x0) / 0.42)
            for i in range(n):
                t.limb("stone", [(x0 + 0.2 + 0.42 * i, y, tall), (x0 + 0.2 + 0.42 * i, y, tall + 0.14), (x0 + 0.2 + 0.42 * i, y, tall + 0.27)], [0.09, 0.115, 0.08], 7)
            block(t, r, x0, x1, y - 0.16, y + 0.16, tall + 0.26, tall + 0.41, "stone")
        plant(t, r, "leaf", 0.30, 0.20, 0.9, 5)
    rows = ((-0.55, -1.98), (0.72, -1.60)) if seed % 2 else ((-0.80, -1.55), (0.50, 1.96))
    for x, y in rows:
        was = t.m.copy()
        t.m = was @ Matrix.Translation((x, y, 0.20))
        plant(t, r, "leaf", 0, 0, 1.1, 6)
        t.m = was
    return t


def door():
    """Into the barrow: two great uprights with spirals, a lintel, the round stone with the wheel rolled half aside, two steps."""
    t, r = start(4)
    for s in (-1, 1):
        t.hull("stone", [(s * x, y, z) for x, y, z in ((0.84, -0.10, -0.2), (1.75, -0.06, -0.2), (0.86, 1.1, -0.2), (1.72, 1.1, -0.2), (0.82, -0.12, 1.1), (1.80, -0.14, 1.0), (0.90, -0.06, 2.02), (1.66, -0.04, 2.02), (0.9, 1.0, 2.02), (1.62, 1.0, 2.02))])
        spiral(t, "dark", (s * 1.30, -0.165, 1.42), 0.27, 2.2, 0.024, s)
        spiral(t, "dark", (s * 1.30, -0.150, 0.72), 0.22, 2.0, 0.022, -s)
    t.hull("stone", [(x, y, z) for x, y, z in ((-2.02, -0.24, 2.0), (2.08, -0.26, 2.0), (-2.0, 1.1, 2.0), (2.05, 1.1, 2.0), (-1.84, -0.28, 2.42), (1.92, -0.28, 2.46), (-1.5, -0.12, 2.62), (1.6, -0.14, 2.64), (-1.6, 0.95, 2.60), (1.62, 0.95, 2.60))])
    for i in range(5):
        t.hull("dark", [(-0.96 + 0.48 * i + x, -0.275 + y, 2.22 + z) for x, z in ((-0.15, -0.10), (0, 0.14), (0.15, -0.10)) for y in (-0.015, 0.05)])
    t.box("dark", -0.9, 0.9, 0.62, 0.80, 0.0, 2.02)
    disc = lambda q, y: [(0.74 + math.cos(a) * q, y, 0.95 + math.sin(a) * q) for a in [i * TAU / 18 for i in range(18)]]
    t.hull("stone", disc(0.86, -0.42) + disc(0.94, -0.34) + disc(0.94, -0.14))
    emblem(t, "slate", (0.74, -0.42, 0.95), 0.66, 0.06)
    block(t, r, -1.9, -0.02, -1.05, 0.0, -0.2, 0.20)
    block(t, r, 0.0, 1.9, -1.02, 0.0, -0.2, 0.19)
    for i in range(3):
        block(t, r, -2.25 + 1.5 * i, -0.77 + 1.5 * i, -1.78, -1.04, -0.2, 0.08)
    for x, y, q in ((-2.05, -0.5, 0.55), (2.10, -0.6, 0.50), (-1.6, -1.2, 0.3)):
        rock(t, r, "stone", (x, y, 0.0), (q, q * 0.85, q * 0.8), x, 13)
    for x, y in ((-1.95, -0.95), (1.75, -1.15), (-0.45, 0.25)):
        plant(t, r, "leaf", x, y, 1.4, 7)
    was = t.m.copy()
    for x in (-1.4, 0.2, 1.3):  # grass hangs over the lintel
        t.m = was @ Matrix.Translation((x, 0.1, 2.56))
        plant(t, r, "leaf", 0, 0, 1.2, 7)
    t.m = was
    return t


def mill():
    """The tower of a windmill: round courses of stone, a door with a stair, two windows with blue shutters, ivy. Its cap and wings: `sails`."""
    t, r = start(8)
    face = -math.pi / 2
    for i in range(8):
        q0, q1 = 2.0 - i * 0.075, 1.94 - i * 0.075
        n, z = 12, i * 0.53
        for j in range(n):
            a, b = TAU * (j + 0.5 * (i % 2) + 0.012) / n + 0.13, TAU * (j + 0.5 * (i % 2) + 0.988) / n + 0.13
            mid = (a + b) / 2
            away = lambda w: abs((mid - w + math.pi) % TAU - math.pi)
            if i < 4 and away(face) < 0.30 or i == 5 and (away(face + 0.55) < 0.24 or away(face - 1.1) < 0.24):
                continue
            o = r.uniform(-0.03, 0.04)
            t.hull("stone" if r.random() > 0.2 else "slate", [(math.cos(k) * (q + o), math.sin(k) * (q + o), h) for k in (a, mid, b) for q, h in ((q0, z), (q1, z + 0.52), (q0 - 0.4, z), (q1 - 0.4, z + 0.52))])
    t.limb("dark", [(0, 0, 0), (0, 0, 4.2)], [1.62, 1.18], 14)
    for a0, z in ((face + 0.55, 2.68), (face - 1.1, 2.68)):
        c, s = math.cos(a0), math.sin(a0)
        on = lambda q, u, h: (c * q - s * u, s * q + c * u, z + h)
        t.hull("blue", [on(q, u, h) for q in (1.50, 1.56) for u in (-0.27, 0.27) for h in (0.04, 0.50)])
        for k in (-1, 1):
            t.hull("teal", [on(q, k * u, h) for q, u in ((1.66, 0.29), (1.70, 0.29), (1.72, 0.58), (1.76, 0.58)) for h in (0.02, 0.52)])
        t.hull("pale", [on(q, u, h) for q in (1.55, 1.84) for u in (-0.36, 0.36) for h in (-0.05, 0.03)])
    for i in range(4):  # the door
        x = -0.44 + 0.22 * i
        t.box("wood", x + 0.006, x + 0.214, -1.90, -1.80, 0.16, 1.72 + 0.16 * math.sin((i + 0.5) / 4 * math.pi))
    for z in (0.55, 1.35):
        t.box("iron", -0.44, 0.36, -1.925, -1.88, z - 0.04, z + 0.04)
    t.limb("copper", [(0.30, -1.90, 0.95), (0.30, -1.97, 0.95)], 0.045, 7)
    for s in (-1, 1):
        t.hull("slate", [(s * x, y, z) for x, z in ((0.45, 0.0), (0.68, 0.0), (0.45, 1.66), (0.68, 1.60)) for y in (-2.04, -1.75)])
        t.hull("slate", [(s * x, y, z) for x, z in ((0.45, 1.60), (0.70, 1.56), (0.0, 1.92), (0.0, 2.14)) for y in (-2.02, -1.70)])
    for i in range(2):
        block(t, r, -0.75 - 0.15 * i, 0.75 + 0.15 * i, -2.25 - 0.28 * i, -1.85, 0.0, 0.18 - 0.09 * i, "stone")
    for a0, top in ((face + 1.15, 3.1), (face - 0.62, 2.3)):  # ivy
        pts = [(math.cos(a0 + 0.07 * math.sin(k * 1.4)) * (2.04 - 0.14 * top * k / 6), math.sin(a0 + 0.07 * math.sin(k * 1.4)) * (2.04 - 0.14 * top * k / 6), top * k / 6) for k in range(7)]
        t.limb("bark", pts, [0.05, 0.045, 0.04, 0.035, 0.03, 0.025, 0.012], 5)
        for k in range(1, 14):
            h = top * k / 13.5
            b = a0 + 0.07 * math.sin(h / top * 8.4) + (0.11 if k % 2 else -0.11)
            q = 2.05 - 0.14 * h
            c, s = math.cos(b), math.sin(b)
            t.hull("leaf", [(c * (q + o) - s * u, s * (q + o) + c * u, h + v) for o, u, v in ((0, -0.12, 0.05), (0, 0.12, 0.05), (0.03, 0, -0.17), (0, 0, 0.12), (0.10, 0, 0.0))])
    for a, q in ((face - 0.95, 0.5), (face + 0.75, 0.42), (0.3, 0.5)):
        rock(t, r, "stone", (math.cos(a) * 2.1, math.sin(a) * 2.1, 0), (q, q * 0.85, q * 0.8), a, 13)
        plant(t, r, "leaf", math.cos(a + 0.2) * 2.15, math.sin(a + 0.2) * 2.15, 1.3, 7)
    return t


def sails():
    """The mill's cap of shingles and what is left of its wings: one whole, low at its side, one that hangs by a rope, two stumps."""
    t, r = start(11)
    n = 12
    for k, (q0, z0, q1, z1) in enumerate(((1.84, 4.12, 1.36, 4.72), (1.44, 4.66, 0.86, 5.24), (0.94, 5.18, 0.12, 5.80))):
        for i in range(n):
            a, b = (i + 0.5 * (k % 2) + 0.02) * TAU / n, (i + 0.5 * (k % 2) + 0.98) * TAU / n
            t.hull("old" if r.random() > 0.28 else "wood", [(math.cos(c) * q, math.sin(c) * q, z + o) for c in (a, b) for q, z in ((q0 + r.uniform(0, 0.05), z0), (q1, z1)) for o in (-0.07, 0.0)])
    ball(t, "copper", (0, 0, 5.86), 0.14, 1.2, 9)
    t.limb("wood", [(0, -0.5, 4.75), (0, -2.12, 4.75)], [0.20, 0.16], 9)
    t.limb("iron", [(0, -1.96, 4.75), (0, -2.20, 4.75)], [0.24, 0.20], 10)
    on = lambda a, q, w, y=0.0: (math.cos(a) * q - math.sin(a) * w, -2.05 + y, 4.75 + math.sin(a) * q + math.cos(a) * w)

    def wing(a, first, bars, side, cloth, torn=()):
        """Spar, bars and laths, from `first` out; side: where its lattice is."""
        end = first + (bars - 1) * 0.40
        t.limb("bark", [on(a, 0, 0), on(a, end + 0.12, 0)], [0.10, 0.06], 7)
        for k in range(bars):
            if k not in torn:
                t.limb("wood", [on(a, first + k * 0.40, -0.03 * side), on(a, first + k * 0.40, 0.80 * side)], 0.030, 5)
        for w in (0.42, 0.80):
            t.limb("wood", [on(a, first - 0.03, w * side), on(a, end + 0.04, w * side)], 0.030, 5)
        for k, low in cloth:
            q0, q1 = first + k * 0.40, first + (k + 1) * 0.40
            t.hull("rust" if k == 1 else "canvas", [on(a, q, w * side, y) for q, w in ((q0, 0.0), (q1, 0.0), (q0, 0.79), (q1, low)) for y in (0.030, 0.055)])
    # two of four, both low, so that nobody is hidden behind them
    wing(math.radians(197), 0.60, 6, 1, ((0, 0.79), (1, 0.79), (2, 0.40), (4, 0.79)))
    was = t.m.copy()  # the other has come off its hub and hangs by a rope
    t.m = was @ Matrix.Translation((0.95, -0.10, -0.55)) @ Matrix.Translation((0, 0, 4.75)) @ Matrix.Rotation(math.radians(8), 4, "Y") @ Matrix.Translation((0, 0, -4.75))
    wing(math.radians(-86), 0.35, 6, 1, ((0, 0.79), (1, 0.30)), (4,))
    t.m = was
    t.limb("rope", [(0.10, -2.16, 4.80), (0.55, -2.18, 4.40), (0.96, -2.18, 4.22)], 0.028, 5)
    for a, l in ((72, 0.85), (-36, 0.62)):
        a = math.radians(a)
        t.limb("bark", [on(a, 0, 0), on(a, l, 0)], [0.10, 0.08], 7)
        t.hull("pale", [on(a, l - 0.05, w, y) for w in (-0.07, 0.07) for y in (-0.06, 0.06)] + [on(a, l + 0.26, 0.04), on(a, l + 0.16, -0.04)])
    return t


# --- in the water, under the cliffs, by the ways ---

def gate():
    """A round gate of great wedges, the builders' petals on every third; its middle is at z = 0, so that half of it is under water."""
    t, r = start(1)
    n = 13
    for i in range(n):
        a, b = (i + 0.025) * TAU / n, (i + 0.975) * TAU / n
        o, q = 2.9 + r.uniform(-0.06, 0.08), 1.95 + r.uniform(-0.04, 0.04)
        if math.sin((a + b) / 2) < -0.55:
            continue
        d = 0.425 * (1.16 if i % 3 == 0 else 1.0)
        wedge(t, "slate" if i % 3 == 0 else "stone", q, o, a, b, -d, d)
        m = (a + b) / 2
        if i % 3 == 0:
            emblem(t, "stone", (math.cos(m) * 2.42, -d + 0.005, math.sin(m) * 2.42), 0.30, 0.045, "y", 6, False)
    return t


def steps():
    """What is left of its landing."""
    t, r = start(2)
    for x, y, z, l, w, h in ((-1.5, 0.2, 0.2, 1.48, 1.5, 0.7), (0.05, 0.1, 0.24, 1.45, 1.6, 0.75), (1.55, 0.3, 0.14, 1.4, 1.3, 0.7), (-0.8, -1.15, 0.0, 1.5, 1.0, 0.6), (0.85, -1.2, -0.03, 1.6, 1.05, 0.6)):
        t.hewn("stone" if x != 0.05 else "slate", r, (x, y, z), (l, w, h), r.gauss(0, 0.04), 0.02, 0.45, 0.06)
    emblem(t, "stone", (0.05, 0.1, 0.615), 0.50, 0.035, "z")
    for x, y, z in ((-0.72, -0.62, 0.28), (0.85, -0.58, 0.28), (2.0, -0.75, 0.2)):
        t.at(x, y, z)
        plant(t, r, "leaf", 0, 0, 1.2, 6)
    t.at()
    return t


def pillar(seed, h):
    t, r = start(seed)
    t.hewn("stone", r, (0, 0, 0.12), (1.35, 1.35, 0.5), 0.05, 0.01, 0.4, 0.06)
    z, k = 0.34, 0
    while z < h - 0.3:
        l = r.uniform(0.55, 0.75)
        t.hewn("slate" if k % 3 == 1 else "stone", r, (r.uniform(-0.04, 0.04), r.uniform(-0.04, 0.04), z + l / 2), (0.95, 0.95, l - 0.012), r.uniform(-0.09, 0.09), 0.01, 0.45, 0.06)
        if k == 1:
            emblem(t, "stone", (0, -0.475, z + l / 2), 0.24, 0.04, "y", 6)
        z += l
        k += 1
    for i in range(3):
        rock(t, r, "stone", (-0.15 + 0.2 * i, 0.1 - 0.12 * i, z - 0.02), (0.38, 0.34, 0.24), i, 11, 0.1)
    plant(t, r, "leaf", 0.62, -0.45, 1.2, 6)
    return t


def fallen():
    """A pillar on its side, in drums that rolled apart, and its foot."""
    t, r = start(6)
    t.hewn("stone", r, (-1.9, 0, 0.18), (1.15, 1.15, 0.55), 0.1, 0.03, 0.4, 0.06)
    x = -1.15
    for l, y, a in ((0.95, 0.0, 0.02), (1.05, 0.06, -0.06), (0.8, 0.22, 0.22)):
        t.m = Matrix.Translation((x + l / 2, y, 0.36)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y")
        t.limb("stone", [(0, 0, -l / 2), (0, 0, l / 2)], 0.41, 14)
        for i in range(14):
            b = (i + 0.5) * TAU / 14
            if math.cos(b) < 0.5:
                t.hull("stone", [(math.cos(b + u) * k, math.sin(b + u) * k, z) for u, k in ((-0.12, 0.395), (0.12, 0.395), (-0.06, 0.445), (0.06, 0.445)) for z in (-l / 2 + 0.06, l / 2 - 0.06)])
        x += l + 0.10
    t.at()
    rock(t, r, "stone", (x + 0.25, 0.75, 0), (0.7, 0.55, 0.5), 0.6)
    plant(t, r, "leaf", -1.15, -0.45, 1.1, 6)
    plant(t, r, "leaf", 1.1, 0.62, 1.2, 6)
    return t


def shrine():
    """By the wayside: a niche under two leaning roof stones; in it a small builder holds his bowl, before it lie gifts."""
    t, r = start(7)
    t.hewn("stone", r, (0, 0, 0.06), (1.9, 1.5, 0.45), 0.02, 0.01, 0.4, 0.05)
    t.hewn("slate", r, (0, 0.05, 0.40), (1.4, 1.05, 0.35), -0.03, 0.01, 0.35, 0.05)
    for x in (-0.50, 0.50):
        t.hewn("stone", r, (x, 0.05, 0.98), (0.28, 0.85, 0.84), 0, 0.01, 0.3, 0.05)
    t.box("dark", -0.4, 0.4, 0.28, 0.5, 0.56, 1.42)
    t.hewn("stone", r, (0, 0.02, 1.50), (1.45, 1.05, 0.20), 0, 0.01, 0.3, 0.05)
    for s in (-1, 1):
        for k in range(3):  # the roof
            a, b = k / 3, (k + 1.12) / 3
            at = lambda q: (s * (0.02 + 1.04 * q), 2.22 - 0.60 * q)
            t.hull("slate" if k != 1 else "stone", [(at(q)[0], y, at(q)[1] + o) for q, o in ((a, 0.0), (a, 0.06), (b, 0.03), (b, 0.13)) for y in (-0.72, 0.66)])
    t.hull("stone", [(x, y, z) for x, z in ((-0.44, 1.60), (0.44, 1.60), (0, 2.14)) for y in (-0.50, 0.45)])
    emblem(t, "slate", (0, -0.50, 1.80), 0.20, 0.05)
    t.limb("slate", [(0, -0.76, 2.27), (0, 0.70, 2.27)], 0.10, 7)
    t.limb("stone", [(0, 0.10, 0.56), (0, 0.10, 0.74), (0, 0.08, 0.96)], [0.24, 0.22, 0.13], 9)
    ball(t, "stone", (0, 0.04, 1.09), 0.155, 1.0, 10)
    t.limb("moss", [(0, -0.08, 1.04), (0, -0.14, 0.92), (0, -0.13, 0.78)], [0.08, 0.10, 0.02], 7)
    for s in (-1, 1):
        t.limb("stone", [(s * 0.17, 0.06, 0.92), (s * 0.24, -0.06, 0.80), (s * 0.08, -0.16, 0.76)], [0.07, 0.06, 0.05], 6)
        t.limb("dark", [(s * 0.03, -0.105, 1.11), (s * 0.09, -0.095, 1.11)], 0.012, 4)
    t.limb("copper", [(0, -0.18, 0.70), (0, -0.18, 0.78)], [0.08, 0.13], 9)
    t.limb("copper", [(0, -0.38, 0.57), (0, -0.38, 0.64), (0, -0.38, 0.72)], [0.10, 0.20, 0.23], 11)
    t.limb("water", [(0, -0.38, 0.70), (0, -0.38, 0.715)], 0.20, 10)
    for x, y, p in ((-0.42, -0.58, "apple"), (-0.30, -0.64, "apple"), (0.44, -0.56, "bloom"), (0.52, -0.44, "bloom"), (0.35, -0.64, "straw")):
        ball(t, p, (x, y, 0.33), 0.06, 0.9, 7)
    plant(t, r, "leaf", -0.95, -0.55, 1.2, 7)
    plant(t, r, "leaf", 0.95, -0.35, 1.1, 6)
    return t


def rotunda():
    """The temple in the lake: two rings of steps, the wheel in its floor, a ring of fluted columns, a third of its dome, its ribs of copper."""
    t, r = start(1)

    def steps_(q0, q1, z0, z1, n, gone):
        for i in range(n):
            if i in gone:
                continue
            a, b = TAU * (i + 0.012) / n, TAU * (i + 0.988) / n
            d = r.uniform(-0.03, 0.02)
            t.hull("stone" if r.random() > 0.2 else "slate", [(math.cos(k) * q, math.sin(k) * q, z) for k in (a, (a + b) / 2, b) for q, z in ((q0, z0), (q1, z0), (q0, z1 + d), (q1 - 0.06, z1 + d), (q1, z1 + d - 0.07))])
    steps_(3.7, 4.9, -1.2, 0.25, 20, (3, 4, 13))
    steps_(2.9, 4.0, -1.2, 0.60, 18, (3,))
    for i in range(12):  # the floor, in twelve stones about the wheel
        a, b = TAU * (i + 0.02) / 12, TAU * (i + 0.98) / 12
        t.hull("stone" if i % 2 else "slate", [(math.cos(k) * q, math.sin(k) * q, z) for k in (a, (a + b) / 2, b) for q, z in ((1.22, 0.3), (3.02, 0.3), (1.22, 0.92), (2.97, 0.92), (3.02, 0.85))])
    t.limb("slate", [(0, 0, 0.3), (0, 0, 0.90)], 1.20, 20)
    emblem(t, "stone", (0, 0, 0.90), 1.12, 0.05, "z")
    n = 9
    for i in range(n):
        a = TAU * i / n + 0.35
        x, y = math.cos(a) * 2.45, math.sin(a) * 2.45
        h = {5: 1.0, 6: 1.5, 7: 0.7, 4: 2.1}.get(i, 2.75)
        t.hewn("stone", r, (x, y, 1.02), (0.84, 0.84, 0.28), a, 0.005, 0.25, 0.04)
        t.limb("stone", [(x, y, 1.14), (x, y, 1.22), (x, y, 1.26 + h * 0.5), (x, y, 1.12 + h)], [0.36, 0.30, 0.29, 0.26], 12)
        for k in range(10):
            b = k * TAU / 10
            t.hull("stone", [(x + math.cos(b + u) * q, y + math.sin(b + u) * q, z) for u, q in ((-0.13, 0.275), (0.13, 0.275), (0, 0.335)) for z in (1.30, 1.04 + h)])
        if h > 2.7:
            t.limb("slate", [(x, y, 1.10 + h), (x, y, 1.22 + h), (x, y, 1.30 + h)], [0.27, 0.40, 0.42], 10)
        else:
            rock(t, r, "stone", (x + 0.05, y, 1.06 + h), (0.42, 0.38, 0.3), i, 11, 0.3)
    for i in range(-5, 13):  # what the standing ones carry
        a, b = 0.35 + TAU * (i + 0.02) / (n * 4), 0.35 + TAU * (i + 0.98) / (n * 4)
        for p, q0, q1, z0, z1 in (("stone", 2.08, 2.86, 3.96, 4.28), ("slate", 2.02, 2.96, 4.28, 4.48)):
            t.hull(p, [(math.cos(k) * q, math.sin(k) * q, z) for k in (a, b) for q in (q0, q1) for z in (z0, z1)])
        for k, (e0, e1) in enumerate(((0.0, 0.34), (0.35, 0.70), (0.71, 1.05))):
            if abs(i - 4) < 8 - k * 2.6 + r.uniform(-0.8, 0.8):
                t.hull("stone" if r.random() > 0.25 else "slate", [(math.cos(c) * q * math.cos(e), math.sin(c) * q * math.cos(e), 4.48 + q * 0.72 * math.sin(e)) for c in (a, b) for e in (e0, e1) for q in (2.38, 2.72)])
        if i % 4 == 0 and abs(i - 4) < 7:
            last = 1.05 if abs(i - 4) < 3 else 0.68
            t.limb("copper", [(math.cos(a) * 2.76 * math.cos(e), math.sin(a) * 2.76 * math.cos(e), 4.48 + 2.76 * 0.72 * math.sin(e)) for e in (0, last / 3, last * 2 / 3, last)], 0.07, 6)
    for x, y, a in ((-3.9, -2.3, 0.4), (-2.9, -4.1, 1.2), (3.6, -3.5, 2.2)):  # drums that fell
        t.m = Matrix.Translation((x, y, 0.30 if x > 0 else 0.45)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y")
        t.limb("stone", [(0, 0, -0.5), (0, 0, 0.5)], 0.33, 12)
    t.at()
    for x, y, z in ((1.9, -3.0, 0.58), (-3.3, 0.7, 0.58), (3.9, 1.2, 0.24), (-1.2, -2.4, 0.90), (0.9, 2.2, 0.90), (-2.2, -3.9, 0.22)):
        t.at(x, y, z)
        plant(t, r, "leaf", 0, 0, 1.7, 8)
    t.at()
    return t


# --- wood ---

def way(seed, n):
    """A way of boards on posts, some gone; a rope along one side."""
    t, r = start(seed)
    for i in range(n):
        y = (i - n / 2) * 0.46
        if r.random() < 0.13:
            continue
        board(t, r, "old" if r.random() > 0.3 else "wood", (r.uniform(-0.08, 0.08), y, 0.30 + r.uniform(-0.015, 0.015)), (2.0 + r.uniform(-0.2, 0.2), 0.40, 0.08), r.gauss(0, 0.045), 0, r.random() < 0.18)
        for s in (-0.72, 0.72):
            t.limb("iron", [(s, y, 0.33), (s, y, 0.355)], 0.024, 5)
    tops = []
    for s in (-1, 1):
        t.limb("bark", [(s * 0.72, -n * 0.23, 0.17), (s * 0.72, n * 0.22, 0.17)], 0.085, 7)
        for i in range(0, n, 3):
            y, x, h = (i - n / 2) * 0.46, s * (0.90 + r.uniform(-0.03, 0.08)), r.uniform(0.55, 0.82)
            t.limb("bark", [(s * 0.90, y, -0.9), (x, y, h)], [0.115, 0.095], 8)
            t.limb("pale", [(x, y, h), (x, y, h + 0.012)], 0.075, 8)
            if s > 0:
                tops.append((x, y, h - 0.10))
    for a, b in zip(tops, tops[1:]):
        t.limb("rope", [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, min(a[2], b[2]) - 0.16), b], 0.022, 5)
    return t


def hut():
    """A woodcutter's: log walls, a steep roof of shingles with moss, a light in the window, his wood and his axe beside it."""
    t, r = start(9)
    for i in range(6):
        z = 0.15 + i * 0.30
        for y in (-1.25, 1.25):
            runs = ((-1.88, -0.48), (0.48, 1.88)) if y < 0 and i < 5 else ((-1.88, 1.88),)
            for a, b in runs:
                if y < 0 and i in (2, 3) and a > 0:
                    runs_ = ((a, 0.72), (1.38, b))
                else:
                    runs_ = ((a, b),)
                for c, d in runs_:
                    t.limb("bark", [(c, y, z), (d, y, z)], 0.16, 9)
                    for e, s in ((c, -1), (d, 1)):
                        t.limb("pale", [(e, y, z), (e + s * 0.015, y, z)], 0.125, 9)
        for x in (-1.6, 1.6):
            t.limb("bark", [(x, -1.50, z + 0.14), (x, 1.50, z + 0.14)], 0.155, 9)
            t.limb("pale", [(x, -1.515, z + 0.14), (x, -1.50, z + 0.14)], 0.12, 9)
    t.box("dark", -1.5, 1.5, -1.12, 1.12, 0, 1.9)
    for i in range(4):
        t.box("wood", -0.44 + 0.22 * i, -0.226 + 0.22 * i, -1.30, -1.22, 0.05, 1.58)
    for z in (0.45, 1.2):
        t.box("iron", -0.44, 0.30, -1.325, -1.29, z - 0.035, z + 0.035)
    t.box("bread", 0.76, 1.34, -1.20, -1.14, 0.64, 1.18)  # the window
    for a, b, c, d in ((0.70, 1.40, 0.58, 0.66), (0.70, 1.40, 1.16, 1.24), (0.70, 0.78, 0.6, 1.2), (1.32, 1.40, 0.6, 1.2), (1.02, 1.08, 0.6, 1.2)):
        t.box("canvas", a, b, -1.36, -1.20, c, d)
    for s in (-1, 1):  # the gables' boards
        for i in range(8):
            y = -1.28 + 0.32 * i
            t.box("old", min(s * 1.56, s * 1.66), max(s * 1.56, s * 1.66), y + 0.006, y + 0.314, 1.72, 3.22 - 0.84 * abs(y + 0.16))
    shingled(t, r, -2.12, 2.12, 0, 3.26, 1.95, 1.64, 6, 9)
    t.limb("bark", [(-2.2, 0, 3.36), (2.22, 0, 3.36)], 0.10, 8)
    block(t, r, 0.95, 1.55, 0.35, 0.85, 1.9, 3.35, "stone")
    block(t, r, 0.90, 1.60, 0.30, 0.90, 3.33, 3.50, "slate")
    for i, (x, z) in enumerate(((0, 0.2), (0.42, 0.2), (0.84, 0.2), (0.21, 0.54), (0.63, 0.54), (0.42, 0.88))):
        y1 = 0.7 + r.uniform(-0.08, 0.08)
        t.limb("bark", [(2.72 + x, -1.1, z), (2.72 + x, y1, z)], 0.20, 9)
        t.limb("pale", [(2.72 + x, -1.12, z), (2.72 + x, -1.1, z)], 0.165, 9)
        t.ring("wood", (2.72 + x, -1.12, z), 0.085, 0.010, "y", 9, 4)
    t.at(-1.15, -1.62, 0.0, 0, -14)
    t.limb("wood", [(0, 0, 0), (0, 0, 0.95)], 0.032, 6)
    t.hull("iron", [(x, y, z) for x, z, d in ((-0.04, 0.95, 0.04), (-0.04, 0.78, 0.04), (0.06, 0.95, 0.04), (0.06, 0.78, 0.04), (0.24, 1.0, 0.006), (0.24, 0.70, 0.006)) for y in (-d, d)])
    t.at()
    block(t, r, -0.62, 0.62, -1.95, -1.42, -0.05, 0.12, "stone")
    for x, y in ((-1.9, -1.55), (1.75, -1.6), (2.4, 1.0), (-2.05, 0.6)):
        plant(t, r, "leaf", x, y, 1.5, 8)
    return t


def snag(seed):
    """A tree that died standing: its bark gone in places, a hole an owl looks out of."""
    t, r = start(seed)
    t.limb("bark", [(0, 0, -0.6), (0.06, 0, 0.4), (0.15, 0, 1.2), (0.0, 0.05, 2.0), (-0.1, 0.1, 2.5)], [0.50, 0.40, 0.34, 0.29, 0.24], 10)
    t.limb("old", [(-0.1, 0.1, 2.45), (0.08, 0.1, 3.0), (0.25, 0.1, 3.5)], [0.215, 0.14, 0.02], 8)
    for i in range(6):
        a, z = i * 1.05 + r.uniform(-0.4, 0.4), r.uniform(1.1, 2.8)
        l = r.uniform(0.7, 1.15)
        c, s = math.cos(a), math.sin(a)
        mid = (c * l * 0.55, s * l * 0.55, z + 0.22)
        end = (c * l, s * l, z + r.uniform(0.35, 0.8))
        t.limb("bark" if i % 2 else "old", [(0.03, 0.05, z), mid, end], [0.13, 0.085, 0.02], 7)
        t.limb("old", [mid, (mid[0] + c * 0.2 - s * 0.22, mid[1] + s * 0.2 + c * 0.22, mid[2] - 0.02)], [0.05, 0.012], 5)
    for i in range(6):
        a = i * 1.047 + 0.2
        t.limb("bark", [(math.cos(a) * 0.28, math.sin(a) * 0.28, 0.34), (math.cos(a) * 0.68, math.sin(a) * 0.66, 0.02), (math.cos(a + 0.2) * 1.02, math.sin(a + 0.2) * 1.0, -0.35)], [0.22, 0.14, 0.05], 7)
    t.limb("dark", [(0.14, -0.27, 1.45), (0.14, -0.335, 1.45)], [0.17, 0.15], 9)
    t.ring("bark", (0.14, -0.315, 1.45), 0.18, 0.045, "y", 11, 5)
    if seed == 2:
        for s in (-1, 1):
            t.limb("pumpkin", [(0.14 + s * 0.06, -0.33, 1.48), (0.14 + s * 0.06, -0.350, 1.48)], 0.042, 7)
            t.limb("dark", [(0.14 + s * 0.06, -0.345, 1.48), (0.14 + s * 0.06, -0.360, 1.48)], 0.018, 6)
    for z, a in ((0.75, -1.2), (0.95, -0.9), (2.15, -2.0)):
        x, y = 0.1 + math.cos(a) * 0.36, math.sin(a) * 0.36
        t.limb("rust", [(x, y, z), (x, y, z + 0.03), (x, y, z + 0.07)], [0.15, 0.13, 0.05], 9)
    return t


def hollow():
    """What is left of the oldest tree: a hollow stump one could live in, its roots over everything; inside hangs a lamp, a door stands ajar."""
    t, r = start(1)
    n = 17
    for i in range(n):  # a wall of wood, torn off in splinters
        a = TAU * (i + r.uniform(-0.15, 0.15)) / n
        c, s = math.cos(a), math.sin(a)
        h = 2.3 - 0.35 * math.sin(a) + 0.45 * math.cos(a) + r.uniform(-0.25, 0.25)
        front = abs((a - 4.9 + math.pi) % TAU - math.pi)  # one can look in from the front
        if front < 0.55:
            h = 0.5 + front * 1.4
        t.limb("bark", [(c * 2.05, s * 1.85, -0.3), (c * 1.66, s * 1.50, h * 0.30), (c * 1.44, s * 1.30, h * 0.75), (c * 1.46, s * 1.30, h)], [0.62, 0.50, 0.40, 0.30], 8)
        t.hull("pale", [(c * q - s * u, s * q * 0.9 + c * u, z) for q, u, z in ((1.26, -0.20, h - 0.04), (1.26, 0.20, h - 0.04), (1.66, -0.20, h - 0.04), (1.66, 0.20, h - 0.04), (1.52, 0.02, h + r.uniform(0.35, 0.85)))])
    t.limb("dark", [(0, 0, 0.0), (0, 0, 0.08)], 1.45, 14)
    for i in range(15):
        a = TAU * i / 15 + r.uniform(-0.12, 0.12)
        c, s = math.cos(a), math.sin(a)
        l = r.uniform(3.2, 6.8) * (0.42 + 0.58 * abs(c))  # the ground is longer than it is deep
        b = r.uniform(-0.9, 0.9)
        pts = []
        for k in range(8):
            u = k / 7
            q = 1.5 + (l - 1.0) * u
            pts.append((c * q - s * b * u * u * 1.6, s * q + c * b * u * u * 0.7, 1.05 * (1 - u) ** 2.2 + (0.26 * math.sin(u * 7 + i) if 0 < k < 7 else 0) - 0.30 * u))
        fat = [0.60 * (1 - 0.86 * k / 7) for k in range(8)]
        t.limb("bark", pts, fat, 9)
        for w in (-0.75, 0.05, 0.80):  # cords of bark along it
            m = r.choice((6, 7, 8))
            t.limb("bark", [(p[0] - s * math.sin(w + 0.08 * k) * q * 0.95, p[1] + c * math.sin(w + 0.08 * k) * q * 0.95, p[2] + math.cos(w + 0.08 * k) * q * 0.95) for k, (p, q) in enumerate(zip(pts[:m], fat))], [0.10 * (1 - 0.11 * k) for k in range(m - 1)] + [0.01], 4)
        if i % 2:
            k = 4
            e = 0.8 if i % 4 == 1 else -0.8
            d = (math.cos(a + e), math.sin(a + e))
            t.limb("bark", [pts[k], (pts[k][0] + d[0] * 0.5, pts[k][1] + d[1] * 0.42, 0.12), (pts[k][0] + d[0] * 1.05, pts[k][1] + d[1] * 0.85, -0.12)], [fat[k] * 0.8, 0.15, 0.03], 7)
    t.limb("bark", [(1.35, -0.1, 1.5), (2.3, -0.5, 2.1), (3.2, -0.9, 2.0)], [0.50, 0.34, 0.20], 10)  # the branch that lives
    for i in range(34):  # furrows that run from the rim into the roots
        a = TAU * (i + r.uniform(-0.25, 0.25)) / 34
        if abs((a - 4.9 + math.pi) % TAU - math.pi) < 0.62:
            continue
        c, s = math.cos(a), math.sin(a)
        b = a + r.uniform(-0.10, 0.10)
        t.limb("bark", [(c * 2.56, s * 2.36, 0.06), (math.cos(b) * 2.13, math.sin(b) * 1.96, 0.75), (c * 1.86, s * 1.70, r.uniform(1.5, 2.0))], [0.13, 0.10, 0.03], 5)
    t.limb("bark", [(-1.2, 0.5, 1.75), (1.2, 0.3, 1.80)], 0.07, 6)
    t.limb("rope", [(0.05, 0.38, 1.78), (0.05, 0.36, 1.30)], 0.018, 4)
    t.limb("copper", [(0.05, 0.36, 1.22), (0.05, 0.36, 1.34)], [0.17, 0.05], 7)
    ball(t, "pumpkin", (0.05, 0.36, 1.10), 0.115, 1.1, 9)
    t.limb("copper", [(0.05, 0.36, 0.95), (0.05, 0.36, 1.0)], 0.12, 7)
    t.at(0.92, -1.62, 0.12, 62)
    for i in range(3):
        t.box("wood", 0.20 * i, 0.20 * i + 0.19, -0.04, 0.04, 0, 1.05 + 0.10 * math.sin((i + 0.5) / 3 * math.pi))
    for z in (0.25, 0.80):
        t.box("iron", 0, 0.58, -0.06, -0.035, z - 0.03, z + 0.03)
    t.at()
    for x, y, s in ((-2.5, -1.85, 1.3), (-2.15, -2.10, 0.85), (2.7, -1.7, 1.1), (3.0, -1.45, 0.75), (-0.75, -2.35, 0.8)):
        mushroom(t, r, x, y, 0.0, 0.34 * s)
    for x, y, q in ((-1.6, -2.35, 1.6), (1.9, -2.2, 1.6), (-3.2, 0.3, 1.5), (3.4, 0.6, 1.6)):
        plant(t, r, "leaf", x, y, q, 8)
    return t


def nest():
    """A ring of twigs as wide as a cart, three eggs in it, feathers and a bone."""
    t, r = start(5)
    for i in range(52):
        a, q = r.random() * TAU, r.uniform(1.0, 1.36)
        x, y, z = math.cos(a) * q, math.sin(a) * q, r.uniform(0.05, 0.34) * (1.2 - abs(q - 1.18))
        b = a + math.pi / 2 + r.gauss(0, 0.33)
        l = r.uniform(0.35, 0.62)
        dx, dy, dz = math.cos(b) * l, math.sin(b) * l, r.gauss(0, 0.05)
        t.limb(("bark", "bark", "old", "wood")[i % 4], [(x - dx, y - dy, max(0.03, z - dz)), (x, y, z + 0.05), (x + dx, y + dy, max(0.03, z + dz))], [0.030, 0.055, 0.018], 5)
    t.limb("straw", [(0, 0, 0.0), (0, 0, 0.09)], [1.02, 0.85], 14)
    for i, (x, y) in enumerate(((-0.22, 0.12), (0.26, 0.16), (0.02, -0.25))):
        t.at(x, y, 0.22, i * 50, 70, 0)
        ball(t, "glaze", (0, 0, 0), 0.19, 1.28, 11)
    t.at()
    for x, y, a in ((0.55, -0.45, 0.4), (-0.62, -0.30, 2.0), (0.95, 0.75, 1.2)):
        c, s = math.cos(a), math.sin(a)
        t.hull("canvas", [(x + c * u - s * v, y + s * u + c * v, z) for u, v in ((-0.26, 0), (-0.05, -0.07), (0.18, -0.05), (0.27, 0), (0.18, 0.05), (-0.05, 0.07)) for z in (0.13, 0.15)])
    return t


def mushroom(t, r, x, y, z, s, lean=0.14, cap="rust", spots=7):
    """Gills under a round hat, a skirt on its stalk, pale spots."""
    a = r.uniform(0, TAU)
    hx, hy = x + math.cos(a) * lean * s, y + math.sin(a) * lean * s
    top = z + s * 0.95
    t.limb("bone", [(x, y, z - 0.08), (x, y, z + 0.10 * s), ((x + hx) / 2, (y + hy) / 2, z + s * 0.5), (hx, hy, top)], [s * 0.20, s * 0.25, s * 0.165, s * 0.14], 9)
    t.limb("canvas", [((x + hx * 2) / 3, (y + hy * 2) / 3, z + s * 0.56), (hx, hy, z + s * 0.68)], [s * 0.27, s * 0.15], 9)
    t.limb("canvas", [(hx, hy, top - 0.07 * s), (hx, hy, top - 0.01 * s)], [s * 0.36, s * 0.60], 13)
    t.limb(cap, [(hx, hy, top - 0.03 * s), (hx, hy, top + 0.07 * s), (hx, hy, top + 0.24 * s), (hx, hy, top + 0.38 * s), (hx, hy, top + 0.45 * s)], [s * 0.64, s * 0.66, s * 0.54, s * 0.32, s * 0.08], 13)
    for i in range(spots):
        b = i * 2.4 + a
        q = (0.0, 0.34, 0.36, 0.35, 0.56, 0.57, 0.56, 0.57, 0.56)[i % 9]
        h = 0.44 - 1.05 * q * q
        e = s * r.uniform(0.07, 0.11)
        t.limb("canvas", [(hx + math.cos(b) * q * s * 0.93, hy + math.sin(b) * q * s * 0.93, top + h * s - 0.05 * s), (hx + math.cos(b) * q * s * 1.03, hy + math.sin(b) * q * s * 1.03, top + h * s + 0.045 * s)], [e, e * 0.7], 7)


def mushrooms(seed, n, size, cap="rust", near=(0.75, 1.1), small=(0.38, 0.66), spots=7):
    t, r = start(seed)
    for i in range(n):
        a = i * 2.4 + r.uniform(-0.4, 0.4)
        d = 0 if i == 0 else size * r.uniform(*near)
        mushroom(t, r, math.cos(a) * d, math.sin(a) * d, 0, size * (1 if i == 0 else r.uniform(*small)), 0.14, cap, spots if i == 0 else max(4, spots - 3))
    return t


OLD = {"pier_a": lambda: pier(1, 3, 2), "pier_b": lambda: pier(2, 1, 4), "pier_c": lambda: pier(3, 0, 0, 1.5), "door": door,
       "menhir_a": lambda: menhir(5, 2.6, 0.62, 0.05), "menhir_b": lambda: menhir(6, 1.9, 0.72, -0.10), "menhir_c": lambda: menhir(7, 3.1, 0.55, 0.02), "mill": mill}
RUIN = {"ring": gate, "steps": steps, "pillar_a": lambda: pillar(3, 2.2), "pillar_b": lambda: pillar(4, 1.0), "fallen": fallen, "shrine": shrine}
TEMPLE = {"rotunda": rotunda}
HAMLET = {"planks_a": lambda: way(6, 11), "planks_b": lambda: way(9, 7), "hut": hut, "sails": sails}
GIANTS = {"cap_d": lambda: mushrooms(4, 4, 1.25, "rust", (0.85, 1.2), (0.35, 0.62), 9), "cap_e": lambda: mushrooms(5, 3, 1.05, "rust", (0.85, 1.2), (0.35, 0.62), 9)}
CAPS = {"cap_a": lambda: mushrooms(1, 4, 0.75), "cap_b": lambda: mushrooms(2, 5, 0.5), "cap_c": lambda: mushrooms(3, 2, 1.0)}
ELDER = {"hollow": hollow}
SNAGS = {"snag_a": lambda: snag(2), "snag_b": lambda: snag(5)}
NEST = {"nest": nest}
DEEP = ("pier_a", "pier_b", "pier_c", "ring", "rotunda", "planks_a", "planks_b")  # they stand in water, or on ground that lies lower
