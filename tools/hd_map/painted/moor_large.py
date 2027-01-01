"""The moor's large things: statues, the turtle, the sleeping builder, and what islands are made for: a burnt mill, an abbey, a shepherd's
hut, a wreck, graves. Baked by moor_props.py, which says where each goes. What stands together: moor_groups.py."""
import math

from moor_props import box, round_foot, start
from parts import ball, barrel, belt, board, emblem, plant, rock, sack, turned, wheel
from sculpt import Matrix


# --- farm and craft ---

def fence(seed, whole):
    t, r = start(seed)
    for i, x in enumerate((-1.2, 0.0, 1.2)):
        l = 0 if whole or i else 0.35
        t.limb("bark", [(x, 0, 0), (x + l * 0.5, -l, 0.97)], [0.095, 0.075], 7)
        t.limb("pale", [(x + l * 0.5, -l, 0.97), (x + l * 0.5, -l, 0.985)], 0.055, 7)
    for z in (0.38, 0.74):
        if whole or z < 0.5:
            board(t, r, "old" if z < 0.5 else "wood", (0, -0.09, z), (2.7, 0.06, 0.15), 0, r.uniform(-0.03, 0.03))
        else:
            board(t, r, "wood", (0.62, -0.09, z), (1.46, 0.06, 0.15), 0, 0.02)
            board(t, r, "old", (-0.85, -0.45, 0.06), (1.3, 0.15, 0.06), 0.16, 0, True)
        for x in (0.0, 1.2):
            t.limb("iron", [(x, -0.11, z), (x, -0.135, z)], 0.022, 5)
    plant(t, r, "leaf", 1.2, -0.12, 1.0, 6)
    plant(t, r, "leaf", -1.15, 0.05, 0.9, 5)
    if whole:
        t.hull("teal", [(0.45 + x, -0.13 + y, z) for x, z in ((-0.14, 0.83), (0.14, 0.82), (-0.11, 0.42), (0.06, 0.34), (0.13, 0.46)) for y in (-0.012, 0.012)])
    return t


def stump():
    """To split wood on: an axe in it, logs about it."""
    t, r = start(14)
    for i in range(6):
        a = i * 1.047 + 0.2
        t.limb("bark", [(math.cos(a) * 0.25, math.sin(a) * 0.25, 0.22), (math.cos(a) * 0.62, math.sin(a) * 0.60, 0.10), (math.cos(a + 0.2) * 1.05, math.sin(a + 0.2) * 0.98, -0.04)], [0.19, 0.12, 0.03], 7)
    t.limb("bark", [(0, 0, 0), (0, 0, 0.25), (0, 0, 0.60)], [0.54, 0.44, 0.41], 12)
    t.limb("pale", [(0, 0, 0.60), (0, 0, 0.62)], 0.355, 12)
    for q in (0.25, 0.14):
        t.ring("wood", (0, 0, 0.62), q, 0.011, "z", 13, 4)
    t.at(0.06, -0.04, 0.66, -25, 0, 38)
    t.limb("wood", [(0, 0, 0.0), (0, 0, 0.72)], [0.036, 0.042], 7)
    t.hull("iron", [(x, y, z) for x, z, d in ((-0.05, 0.10, 0.045), (-0.05, -0.06, 0.045), (0.05, 0.10, 0.045), (0.05, -0.06, 0.045), (-0.24, 0.16, 0.008), (-0.24, -0.12, 0.008)) for y in (-d, d)])
    t.at()
    for x, y, a in ((0.80, -0.55, 30), (-0.75, -0.62, -40), (0.66, 0.62, 100)):
        t.m = Matrix.Translation((x, y, 0.10)) @ Matrix.Rotation(math.radians(a), 4, "Z")
        t.hull("bark", [(u, v, w) for u in (-0.24, 0.24) for v, w in ((-0.12, -0.10), (0.10, -0.10), (0.13, 0.02), (-0.10, 0.06))])
        t.hull("pale", [(u, v, w) for u in (-0.245, 0.245) for v, w in ((-0.09, 0.0), (0.12, 0.03), (-0.09, 0.075), (0.02, 0.10))])
    t.at()
    return t


def logs():
    """Stacked between stakes, their cut ends pale; a saw left leaning."""
    t, r = start(15)
    for z, n in ((0.20, 4), (0.53, 3), (0.86, 2)):
        for i in range(n):
            y, x, q = (i - (n - 1) / 2) * 0.39, r.uniform(-0.08, 0.08), r.uniform(0.175, 0.195)
            t.limb("bark", [(-1.02 + x, y, z), (1.02 + x, y, z)], [q, q * 0.95], 9)
            for s in (-1, 1):
                t.limb("pale", [(s * 1.01 + x, y, z), (s * 1.04 + x, y, z)], q * 0.84, 9)
                t.ring("wood", (s * 1.04 + x, y, z), q * 0.46, 0.010, "x", 9, 4)
    for x in (-0.6, 0.6):
        for s in (-1, 1):
            t.limb("wood", [(x, s * 0.82, 0), (x, s * 0.80, 0.92)], [0.055, 0.045], 6)
        t.limb("rope", [(x, -0.80, 0.84), (x, -0.25, 1.075), (x, 0.25, 1.075), (x, 0.80, 0.84)], 0.022, 5)
    t.hull("iron", [(x, y, z) for x, z in ((-0.42, 0.30), (0.45, 0.42), (-0.40, 0.14), (0.47, 0.20)) for y in (-0.885 + 0.10 * z, -0.87 + 0.10 * z)])
    for s, z in ((-0.50, 0.24), (0.55, 0.33)):
        t.ring("wood", (s, -0.86, z), 0.075, 0.025, "y", 9, 5)
    return t


def hives():
    """Two straw hives on a bench, a smoker, a jar of honey."""
    t, r = start(23)
    for i in range(2):
        t.box("wood", -0.94, 0.94, -0.30 + 0.31 * i, -0.01 + 0.31 * i, 0.42, 0.50)
    for x in (-0.78, 0.78):
        t.box("bark", x - 0.06, x + 0.06, -0.26, 0.26, 0, 0.42)
    for x, s in ((-0.50, 1.0), (0.38, 0.84)):
        for i in range(6):
            q = (0.325, 0.345, 0.335, 0.29, 0.215, 0.12)[i] * s
            t.ring("straw", (x, 0, 0.55 + 0.118 * i * s), q * 0.84, 0.068 * s, "z", 13, 6)
        t.limb("straw", [(x, 0, 0.5), (x, 0, 0.5 + 0.60 * s), (x, 0, 0.5 + 0.76 * s)], [0.30 * s, 0.22 * s, 0.04], 11)
        t.limb("dark", [(x, -0.28 * s, 0.585), (x, -0.375 * s, 0.585)], 0.062 * s, 8)
        t.hull("pale", [(x + u, v, z) for u in (-0.09, 0.09) for v in (-0.46 * s, -0.30 * s) for z in (0.50, 0.522)])
        t.hull("teal" if s == 1 else "rust", [(x + u, v, 0.5 + 0.70 * s + w) for u, v, w in ((-0.17, -0.17, 0.0), (0.17, -0.17, 0.0), (-0.17, 0.17, 0.0), (0.17, 0.17, 0.0), (-0.08, -0.08, 0.10), (0.08, 0.08, 0.10), (0.08, -0.08, 0.10), (-0.08, 0.08, 0.10))])
    turned(t, "pumpkin", ((0, 0.05), (0.10, 0.06), (0.13, 0.04)), 0.82, -0.12, 0.50, 8)
    t.limb("canvas", [(0.82, -0.12, 0.62), (0.82, -0.12, 0.65)], 0.055, 8)
    return t


def hay():
    """A stook as high as a man, a fork in it, a wreath on its tip."""
    t, r = start(24)
    rows = ((0, 0.84), (0.38, 0.93), (0.80, 0.84), (1.18, 0.60), (1.50, 0.32), (1.76, 0.10))
    turned(t, "straw", rows, n=13)
    for k, (h, q, l) in enumerate(((0.52, 0.93, 0.40), (0.98, 0.77, 0.36), (1.36, 0.47, 0.30))):
        for i in range(13 - 2 * k):
            a = (i + 0.5 * k) * math.tau / (13 - 2 * k)
            c, s = math.cos(a), math.sin(a)
            w = math.pi / (13 - 2 * k) * 0.8 * q
            t.hull("straw", [(c * p - s * v, s * p + c * v, z) for p, v, z in ((q - 0.10, -w, h + 0.10), (q - 0.10, w, h + 0.10), (q + 0.05, -w * 0.85, h - l * 0.5), (q + 0.05, w * 0.85, h - l * 0.5), (q + 0.10, r.uniform(-0.05, 0.05), h - l))])
    t.ring("rope", (0, 0, 1.20), 0.60, 0.030, "z", 14, 5)
    t.limb("bark", [(0, 0, 1.6), (0.02, 0, 2.0)], 0.04, 6)
    t.ring("leaf", (0, 0, 1.80), 0.13, 0.045, "z", 10, 5)
    t.limb("pale", [(0.94, -0.50, 0.03), (0.52, -0.38, 1.46)], 0.032, 6)
    for s in (-0.11, 0, 0.11):
        t.limb("iron", [(0.52 + s * 0.3, -0.38, 1.46), (0.48 + s, -0.37, 1.58), (0.42 + s * 1.1, -0.35, 1.86)], [0.02, 0.02, 0.008], 5)
    return t


def scarecrow():
    """With a pumpkin for a head, a patched coat and a hat; a crow sits on its arm."""
    t, r = start(25)
    t.limb("bark", [(0, 0, 0), (0.03, 0, 1.75)], 0.055, 7)
    t.limb("bark", [(-0.86, 0, 1.38), (0.86, 0, 1.32)], 0.042, 6)
    t.hull("blue", [(x, s * y, z) for s in (-1, 1) for x, y, z in ((-0.30, 0.13, 1.48), (0.30, 0.13, 1.47), (-0.27, 0.15, 1.05), (0.27, 0.15, 1.04))])
    for i in range(5):
        x = -0.34 + 0.17 * i
        t.hull("blue", [(x + u, s * (0.15 + v), z) for s in (-1, 1) for u, v, z in ((-0.085, 0, 1.10), (0.085, 0, 1.10), (-0.10, 0.05, 0.66 + 0.06 * (i % 2)), (0.09, 0.05, 0.58 + 0.07 * (i % 2)))])
    t.box("rust", 0.02, 0.20, -0.20, -0.14, 0.86, 1.04)
    t.limb("rope", [(-0.30, 0, 1.07), (0.30, 0, 1.06)], 0.165, 8)
    for s in (-1, 1):
        t.limb("blue", [(s * 0.24, 0, 1.40), (s * 0.70, -0.02, 1.34)], [0.115, 0.145], 8)
        for k in range(4):
            a = k * 1.57
            t.hull("straw", [(s * 0.68, math.cos(a) * 0.08 + u, 1.34 + math.sin(a) * 0.08) for u in (-0.025, 0.025)] + [(s * 0.88, math.cos(a) * 0.13, 1.30 + math.sin(a) * 0.12), (s * 0.68, math.cos(a) * 0.04, 1.34 + math.sin(a) * 0.04)])
    for k in range(8):
        a = k * math.tau / 8
        t.limb("pumpkin", [(0.02 + math.cos(a) * q, math.sin(a) * q - 0.01, 1.55 + z) for q, z in ((0.04, 0.0), (0.13, 0.06), (0.155, 0.17), (0.10, 0.28))], [0.05, 0.085, 0.09, 0.06], 6)
    for s in (-1, 1):
        t.hull("dark", [(0.02 + s * x, -0.255 + y, z) for x, z in ((0.04, 1.73), (0.14, 1.76), (0.12, 1.69)) for y in (0, 0.06)])
    t.hull("dark", [(0.02 + x, -0.25 + y, z) for x, z in ((-0.13, 1.66), (-0.05, 1.63), (0.05, 1.63), (0.13, 1.66), (0, 1.60)) for y in (0, 0.07)])
    t.limb("rope", [(0.02, 0, 1.86), (0.02, 0, 1.89)], [0.40, 0.37], 13)
    t.limb("rope", [(0.02, 0.01, 1.88), (0.03, 0.02, 2.10), (0.10, 0.05, 2.26)], [0.205, 0.13, 0.02], 10)
    t.limb("rust", [(0.02, 0.01, 1.89), (0.02, 0.01, 1.95)], 0.205, 10)
    t.at(-0.52, 0, 1.44, 200)
    t.hull("dark", [(x, s * y, z) for s in (-1, 1) for x, y, z in ((-0.16, 0.02, 0.04), (0.06, 0.06, 0.08), (0.10, 0.04, 0.18), (-0.04, 0.06, 0.15), (-0.32, 0.03, 0.0))])
    ball(t, "dark", (0.10, 0, 0.22), 0.068, 1.0, 7)
    t.hull("straw", [(0.15, s * 0.02, z) for s in (-1, 1) for z in (0.20, 0.24)] + [(0.24, 0, 0.20)])
    t.at()
    return t


def line():
    """Posts for a cloth line, a basket and pegs; the cloth is `cloth_line`."""
    t, r = start(26)
    for s in (-1, 1):
        t.limb("bark", [(s * 1.6, 0, 0), (s * 1.62, 0, 1.92)], [0.075, 0.055], 7)
        t.limb("wood", [(s * 1.61 - 0.24, 0, 1.79), (s * 1.61 + 0.24, 0, 1.79)], 0.038, 6)
        t.limb("wood", [(s * 1.61, 0, 1.45), (s * 1.61 + 0.18, 0, 1.78)], 0.026, 5)
    t.limb("rope", [(-1.6 + 0.4 * i, 0, 1.80 - 0.14 * math.sin(i / 8 * math.pi)) for i in range(9)], 0.018, 5)
    return t


def washing():
    """A shirt, a striped towel, a sheet with a patch."""
    t, _ = start(27)
    top = lambda x: 1.79 - 0.14 * math.sin((x + 1.6) / 3.2 * math.pi)

    def hang(p, x0, x1, z0, z1, o=0.0, thick=0.028, n=(12, 4)):
        def at(u, v):
            x = x0 + (x1 - x0) * u
            z = (top(x) if z0 is None else z0) * (1 - v) + z1 * v
            d = min(1.0, max(0.0, (1.72 - z) / 0.9))
            return x + (u - 0.5) * 0.06 * d, 0.055 * d * math.sin(x * 17) - o, z
        t.sheet(p, at, n, thick)
    hang("canvas", -1.30, -0.70, None, 0.78)
    for s, x in ((-1, -1.30), (1, -0.70)):
        t.hull("canvas", [(x - s * 0.08, y, top(x)) for y in (-0.04, 0.04)] + [(x + s * a, y, z) for a, z in ((0.20, 1.20), (0.05, 1.10), (-0.05, 1.45)) for y in (-0.04, 0.04)])
    t.hull("rust", [(x, y, z) for x, z in ((-1.14, 1.72), (-0.86, 1.72), (-1.0, 1.50)) for y in (-0.045, 0.045)])
    hang("teal", -0.54, 0.18, None, 1.02)
    for z in (1.10, 1.22):
        hang("canvas", -0.53, 0.17, z + 0.03, z - 0.03, 0.0, 0.050, (12, 1))
    hang("canvas", 0.34, 0.98, None, 0.66)
    hang("blue", 0.60, 0.82, 1.14, 0.92, 0.0, 0.050, (4, 2))
    return t


def workbench():
    """A carpenter's: a vice, a half-made chair leg, shavings; saw, hammer and square on the rack behind."""
    t, r = start(31)
    for i in range(3):
        t.box("pale", -1.0, 1.0, -0.37 + 0.25 * i, -0.13 + 0.25 * i, 0.80, 0.90)
    for x in (-0.84, 0.84):
        for y in (-0.28, 0.28):
            t.box("wood", x - 0.065, x + 0.065, y - 0.065, y + 0.065, 0, 0.80)
        t.limb("wood", [(x, 0.62, 0), (x * 1.18, 0.62, 1.95)], 0.055, 7)
    t.box("wood", -0.84, 0.84, -0.06, 0.06, 0.22, 0.30)
    for z in (1.30, 1.58, 1.84):
        t.box("old" if z < 1.5 else "wood", -1.05, 1.05, 0.60, 0.66, z - 0.12, z + 0.12)
    t.box("iron", -0.80, -0.58, -0.46, -0.36, 0.74, 0.96)
    t.box("iron", -0.80, -0.58, -0.58, -0.49, 0.74, 0.96)
    t.limb("iron", [(-0.69, -0.62, 0.84), (-0.69, -0.36, 0.84)], 0.03, 6)
    t.limb("wood", [(-0.80, -0.63, 0.84), (-0.58, -0.63, 0.84)], 0.022, 5)
    t.limb("bark", [(-0.15, -0.14, 0.95), (0.10, -0.10, 0.95), (0.22, -0.08, 0.95), (0.55, -0.02, 0.95)], [0.035, 0.05, 0.035, 0.05], 7)
    t.hull("iron", [(x, y, z) for x, z in ((-0.88, 1.78), (-0.30, 1.66), (-0.32, 1.54), (-0.88, 1.44)) for y in (0.565, 0.585)])
    t.ring("wood", (-0.90, 0.57, 1.61), 0.085, 0.03, "y", 9, 5)
    t.limb("pale", [(0.05, 0.56, 1.80), (0.05, 0.56, 1.22)], 0.028, 6)
    t.box("iron", -0.11, 0.21, 0.50, 0.61, 1.14, 1.27)
    for a, b in (((0.45, 1.80), (0.45, 1.30)), ((0.45, 1.33), (0.80, 1.33))):
        t.limb("copper", [(a[0], 0.57, a[1]), (b[0], 0.57, b[1])], 0.03, 4)
    for i in range(7):
        x, y = r.uniform(-0.8, 0.9), r.uniform(-0.85, -0.45)
        t.ring("pale", (x, y, 0.06), 0.055, 0.022, ("x", "y")[i % 2], 7, 4)
    return t


# --- of stone ---

def hand():
    """Of a builder of stone, out of the ground, open to the sky; flowers grow in its palm."""
    t, r = start(32)
    t.hull("stone", [(x, y, z) for x, y, z in ((-0.55, -0.32, -0.05), (0.52, -0.34, -0.05), (-0.52, 0.42, -0.05), (0.50, 0.42, -0.05), (-0.48, -0.26, 0.62), (0.44, -0.28, 0.62), (-0.46, 0.38, 0.62), (0.42, 0.38, 0.62))])
    t.hull("slate", [(x, y, z) for x in (-0.60, 0.57) for y in (-0.38, 0.47) for z in (0.34, 0.52)])
    emblem(t, "stone", (-0.01, -0.385, 0.43), 0.10, 0.03, "y", 6, False)
    t.hull("stone", [(x, y, z) for x, y, z in ((-0.50, -0.22, 0.60), (0.46, -0.24, 0.60), (-0.50, 0.34, 0.60), (0.46, 0.34, 0.60), (-0.76, -0.16, 1.15), (0.74, -0.18, 1.05), (-0.74, 0.34, 1.20), (0.74, 0.36, 1.15), (-0.70, 0.02, 1.62), (0.68, 0.02, 1.56), (-0.70, 0.36, 1.58), (0.68, 0.36, 1.52))])
    for i, (x, l, lean, curl) in enumerate(((-0.55, 0.78, -0.10, 0.30), (-0.19, 0.98, -0.03, 0.22), (0.18, 0.92, 0.03, 0.34), (0.53, 0.70, 0.12, 0.46))):
        p = [(x, 0.18, 1.52), (x + lean * 0.5, 0.20, 1.52 + l * 0.42), (x + lean, 0.14 - curl * 0.3, 1.52 + l * 0.80), (x + lean * 1.2, 0.02 - curl, 1.52 + l)]
        for a, b, q in ((0, 1, 0.185), (1, 2, 0.170), (2, 3, 0.150)):
            g = [p[a][k] + (p[b][k] - p[a][k]) * 0.06 for k in range(3)], [p[a][k] + (p[b][k] - p[a][k]) * 0.95 for k in range(3)]
            t.limb("stone", [g[0], [(u + v) / 2 for u, v in zip(*g)], g[1]], [q * 0.92, q, q * 0.88], 8)
    t.limb("stone", [(0.66, 0.05, 1.02), (0.94, -0.16, 1.22)], [0.22, 0.20], 8)
    t.limb("stone", [(0.95, -0.17, 1.24), (1.00, -0.34, 1.62)], [0.19, 0.14], 8)
    was = t.m.copy()
    for x, y, z in ((-0.36, -0.16, 1.00), (0.02, -0.18, 0.90), (0.34, -0.17, 1.08)):
        t.m = was @ Matrix.Translation((x, y, z))
        plant(t, r, "leaf", 0, 0, 0.9, 6)
        ball(t, "bloom", (0.02, -0.06, 0.26), 0.065, 0.8, 7)
    t.m = was
    for i in range(6):
        a = i * 1.05 + 0.4
        rock(t, r, "stone", (math.cos(a) * 0.86, math.sin(a) * 0.72, 0), (0.46, 0.38, 0.40), a, 13)
    plant(t, r, "leaf", -0.7, -0.62, 1.2, 7)
    return t


def legs():
    """What is left standing of a statue: a plinth with the wheel, two greaved legs, a broken spear."""
    t, r = start(33)
    t.hewn("stone", r, (0, 0, 0.28), (2.16, 1.66, 0.62), 0, 0.005, 0.25, 0.04)
    t.hewn("stone", r, (0, 0, 0.72), (1.80, 1.32, 0.34), 0, 0.005, 0.25, 0.04)
    emblem(t, "stone", (0, -0.83, 0.32), 0.24, 0.05)
    for s in (-1, 1):
        t.box("slate", s * 0.72 - 0.16, s * 0.72 + 0.16, -0.86, -0.80, 0.22, 0.40)
        h = 2.05 - 0.28 * s
        t.hull("stone", [(s * 0.42 + x, y, z) for x, y, z in ((-0.22, -0.56, 0.88), (0.22, -0.56, 0.88), (-0.24, 0.28, 0.88), (0.24, 0.28, 0.88), (-0.17, -0.48, 1.06), (0.17, -0.48, 1.06), (-0.22, 0.24, 1.30), (0.22, 0.24, 1.30), (-0.20, -0.18, 1.30), (0.20, -0.18, 1.30))])  # boot
        t.limb("stone", [(s * 0.42, 0.04, 1.20), (s * 0.42, 0.06, 1.55), (s * 0.41, 0.02, 1.86)], [0.235, 0.275, 0.215], 10)
        t.hull("slate", [(s * 0.42 + x, y, z) for x, y, z in ((-0.15, -0.20, 1.24), (0.15, -0.20, 1.24), (-0.20, -0.22, 1.66), (0.20, -0.22, 1.66), (0, -0.31, 1.45), (0, -0.25, 1.92))])  # greave
        t.limb("stone", [(s * 0.41, 0.02, 1.84), (s * 0.40, 0.04, 2.02), (s * 0.39, 0.05, h + 0.38)], [0.24, 0.27, 0.30], 10)
        t.hull("stone", [(s * 0.39 + math.cos(k) * 0.28, 0.05 + math.sin(k) * 0.28, h + 0.36) for k in range(6)] + [(s * 0.39 + 0.10 * s, 0.10, h + 0.60), (s * 0.39 - 0.08, 0.16, h + 0.52)])
    t.limb("bark", [(-0.94, -0.30, 0.88), (-0.97, -0.30, 2.82)], 0.050, 7)
    t.hull("bark", [(-0.97 + x, -0.30 + y, z) for x, y, z in ((-0.045, 0, 2.80), (0.045, 0, 2.80), (0, 0.04, 2.80), (0, -0.04, 2.80), (0.03, 0, 3.0))])
    t.limb("copper", [(-0.945, -0.30, 1.9), (-0.95, -0.30, 2.04)], 0.068, 8)
    rock(t, r, "stone", (1.72, -0.50, 0), (0.80, 0.62, 0.62), 0.6)
    rock(t, r, "stone", (1.40, -0.72, 0), (0.34, 0.30, 0.28), 1.6, 11)
    plant(t, r, "leaf", -1.12, -0.55, 1.2, 7)
    return t


def torso():
    """And the rest of it, lying: breastplate with the wheel, an arm, the head with its crown of petals, asleep in the grass."""
    t, r = start(34)
    t.at(0.10, 0.18, 0.30, 8, 0, 0)
    # on its back: local z is up, x from the neck (-) to the waist (+)
    t.hull("stone", [(x, s * y, z) for s in (-1, 1) for x, y, z in ((-0.78, 0.62, -0.34), (0.72, 0.50, -0.34), (-0.86, 0.66, 0.16), (0.74, 0.50, 0.12), (-0.70, 0.46, 0.52), (-0.10, 0.50, 0.60), (0.64, 0.32, 0.34))])
    t.hull("slate", [(x, s * y, z) for s in (-1, 1) for x, y, z in ((-0.72, 0.42, 0.50), (-0.10, 0.46, 0.60), (0.52, 0.30, 0.42), (-0.60, 0.30, 0.62), (-0.12, 0.34, 0.69), (0.40, 0.20, 0.50))])
    emblem(t, "stone", (-0.26, 0.0, 0.66), 0.27, 0.05, "z")
    for i in range(4):
        t.box("slate", 0.76 + 0.13 * i, 0.86 + 0.13 * i, -0.46 + 0.03 * i, 0.46 - 0.03 * i, -0.30, 0.20 - 0.05 * i)
    for s in (-1, 1):
        ball(t, "stone", (-0.60, s * 0.76, 0.12), 0.34, 0.92, 11)
        t.ring("slate", (-0.60, s * 0.76, 0.16), 0.33, 0.045, "z", 14, 5)
    t.limb("stone", [(-0.52, -0.84, 0.06), (0.10, -1.02, 0.02), (0.38, -0.98, 0.04)], [0.235, 0.215, 0.19], 9)
    t.limb("slate", [(0.44, -0.97, 0.04), (0.84, -0.84, 0.0)], [0.225, 0.19], 9)
    t.hull("stone", [(x, y, z) for x, y in ((0.86, -0.98), (1.16, -0.92), (1.20, -0.68), (0.88, -0.66)) for z in (-0.20, 0.13)])
    for i in range(4):
        t.limb("stone", [(1.14, -0.95 + 0.085 * i, 0.02), (1.36, -0.95 + 0.09 * i, 0.05), (1.44, -0.93 + 0.09 * i, -0.08)], 0.046, 6)
    t.at(-1.70, -0.34, 0.40, -32, 0, 0)  # the head: face up, chin towards the breast
    oval = lambda a, b, z, n=16: [(math.cos(k * math.tau / n) * a, math.sin(k * math.tau / n) * b, z) for k in range(n)]
    t.hull("stone", oval(0.46, 0.54, -0.42) + oval(0.56, 0.62, -0.05) + oval(0.44, 0.52, 0.24) + oval(0.20, 0.28, 0.34))
    for s in (-1, 1):
        t.hull("stone", [(s * x, y, z) for x, y, z in ((0.05, 0.20, 0.30), (0.05, 0.10, 0.44), (0.24, 0.24, 0.42), (0.42, 0.10, 0.26), (0.24, 0.32, 0.26), (0.24, 0.10, 0.28))])
        t.hull("stone", [(s * x, y, z) for x, y, z in ((0.10, 0.02, 0.32), (0.22, 0.10, 0.34), (0.37, 0.03, 0.27), (0.22, -0.05, 0.33), (0.22, 0.02, 0.40))])
        t.limb("dark", [(s * 0.10, 0.0, 0.345), (s * 0.18, -0.055, 0.36), (s * 0.28, -0.055, 0.345), (s * 0.37, 0.01, 0.30)], [0.007, 0.014, 0.014, 0.007], 4)
    t.hull("stone", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.04, 0.16, 0.36), (0.10, -0.20, 0.32), (0.045, -0.20, 0.50), (0.03, 0.08, 0.46))])
    t.hull("stone", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.06, -0.30, 0.37), (0.17, -0.34, 0.28), (0.03, -0.27, 0.30), (0.08, -0.42, 0.34))])
    t.limb("dark", [(-0.15, -0.335, 0.315), (0, -0.35, 0.365), (0.15, -0.335, 0.315)], [0.006, 0.013, 0.006], 4)
    for i in range(7):  # his crown
        a = math.pi / 2 + (i - 3) * 0.40
        if i == 1:
            continue
        on = lambda q, k, z: (math.cos(a) * q - math.sin(a) * k, math.sin(a) * q * 1.08 + math.cos(a) * k, z)
        t.hull("stone", [on(q, k, z) for q, k in ((0.50, -0.10), (0.50, 0.10), (0.66, -0.12), (0.66, 0.12)) for z in (-0.20, 0.08)] + [on(0.95, 0, -0.10), on(0.95, 0, 0.0)])
    t.at()
    for x, y, q in ((-0.92, 0.94, 0.55), (1.52, 0.55, 0.42), (-2.15, 0.45, 0.35)):
        rock(t, r, "stone", (x, y, 0), (q, q * 0.85, q * 0.8), x, 13)
    for x, y in ((-0.95, -0.55), (1.35, 0.05), (-2.2, -0.85)):
        plant(t, r, "leaf", x, y, 1.2, 7)
    return t


def turtle():
    """A moor turtle as large as a house, asleep; its shell in plates, mossy, its eye a shut line, a lantern somebody hung on its tail."""
    t, r = start(37)
    ball(t, "skin", (0, 0.2, 0.40), 2.15, 0.42, 20)
    t.limb("skin", [(-1.6, -0.35, 0.50), (-2.15, -0.66, 0.52), (-2.62, -0.88, 0.46), (-3.02, -1.04, 0.34), (-3.24, -1.12, 0.27)], [0.50, 0.42, 0.50, 0.36, 0.14], 12)  # neck and head
    t.limb("bone", [(-3.05, -1.16, 0.20), (-3.33, -1.18, 0.20)], [0.24, 0.10], 9)
    for s in (-1, 1):  # lids, the near one is seen
        c = (-2.66 - 0.10 * s, -0.90 + s * 0.36, 0.66)
        ball(t, "skin", c, 0.16, 0.9, 9)
        t.limb("dark", [(c[0] + 0.14, c[1] + s * 0.06 - 0.06, c[2] - 0.02), (c[0], c[1] - 0.15, c[2] - 0.05), (c[0] - 0.14, c[1] - 0.10, c[2] - 0.02)], [0.010, 0.022, 0.010], 5)
    t.limb("dark", [(-3.28, -1.30, 0.28), (-3.05, -1.38, 0.24), (-2.80, -1.32, 0.28), (-2.62, -1.24, 0.38)], [0.014, 0.022, 0.018, 0.008], 5)
    for x, y, a in ((-1.55, -1.45, 200), (1.55, -1.40, -28), (2.0, 1.40, 24), (-1.5, 1.6, 150)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        t.limb("skin", [(x - c * 0.5, y - s * 0.5, 0.42), (x, y, 0.33), (x + c * 0.42, y + s * 0.42, 0.20)], [0.48, 0.46, 0.34], 10)
        for i in (-1, 0, 1):
            b = math.radians(a + 34 * i)
            t.hull("bone", [(x + math.cos(b) * q - math.sin(b) * k, y + math.sin(b) * q + math.cos(b) * k, z) for q, k, z in ((0.58, -0.08, 0.02), (0.58, 0.08, 0.02), (0.60, 0, 0.20), (0.86, 0, 0.02))])
    t.limb("skin", [(2.0, 0.2, 0.42), (2.55, 0.05, 0.28), (2.95, -0.15, 0.20), (3.25, -0.45, 0.10)], [0.32, 0.22, 0.13, 0.03], 9)
    t.limb("shell", [(0, 0.2, 0.50), (0, 0.2, 0.66), (0, 0.2, 1.10), (0, 0.2, 1.50), (0, 0.2, 1.78)], [2.28, 2.34, 2.02, 1.40, 0.62], 20, 0.82)
    for k, (n, q, z, size) in enumerate(((11, 1.0, 0.86, 1.0), (7, 0.64, 1.40, 1.0), (1, 0.0, 1.84, 1.15))):
        for i in range(n):
            a = (i + 0.5 * k) / n * math.tau
            x, y = math.cos(a) * 2.22 * q, 0.2 + math.sin(a) * 1.84 * q
            o = [math.cos(a) * (0.95, 0.48, 0.0)[k], math.sin(a) * (0.95, 0.48, 0.0)[k], (0.62, 1.0, 1.0)[k]]
            l = math.sqrt(sum(v * v for v in o))
            o = [v / l for v in o]
            side = (-math.sin(a), math.cos(a), 0.0)
            up = (o[1] * side[2] - o[2] * side[1], o[2] * side[0] - o[0] * side[2], o[0] * side[1] - o[1] * side[0])
            for paint, rings in (("shell", ((-0.20, 0.66), (0.04, 0.63), (0.15, 0.46))), ("bark", ((0.10, 0.34), (0.19, 0.30)))):
                t.hull(paint, [tuple(c + side[m] * math.cos(j * 1.047 + 0.52) * w * size * (0.96 if k == 0 else 0.90) + up[m] * math.sin(j * 1.047 + 0.52) * w * size * 0.86 + o[m] * h for m, c in enumerate((x, y, z))) for j in range(6) for h, w in rings])
    for x, y, z, q in ((-0.9, -0.6, 1.66, 1.3), (1.3, 0.2, 1.36, 1.4), (0.3, 0.9, 1.70, 1.3)):
        t.at(x, y, z - 0.06)
        plant(t, r, "leaf", 0, 0, q, 8)
    t.at()
    t.limb("iron", [(3.0, -0.22, 0.30), (3.05, -0.25, 0.42)], 0.02, 5)
    return t


def giant():
    """The last of the old road's builders, asleep by his lamp: a large round head thrown back, lids shut, a beard of moss down to his lap,
    both hands about the bowl. He looks to -y; the flame is painted/lit/flame at (0, -1.30, 1.18)."""
    t, r = start(5)
    t.limb("stone", [(0, 0.60, -0.05), (0, 0.62, 0.50), (0, 0.66, 1.40), (0, 0.62, 2.30), (0, 0.50, 2.95)], [1.45, 1.62, 1.50, 1.34, 0.80], 16, 0.84)
    for s in (-1, 1):
        ball(t, "stone", (s * 1.28, 0.48, 2.52), 0.70, 0.96, 13)
        t.limb("slate", [(s * 1.16, 0.44, 3.02), (s * 1.66, 0.40, 2.92), (s * 2.02, 0.36, 2.48)], [0.42, 0.44, 0.30], 9)  # his shoulder stones
        t.limb("stone", [(s * 1.52, 0.30, 2.30), (s * 1.78, -0.18, 1.72), (s * 1.62, -0.52, 1.40)], [0.46, 0.42, 0.40], 11)
        t.limb("stone", [(s * 1.62, -0.52, 1.38), (s * 1.16, -0.98, 1.16), (s * 0.74, -1.20, 1.02)], [0.41, 0.38, 0.30], 11)
        t.limb("slate", [(s * 1.18, -0.96, 1.17), (s * 0.92, -1.11, 1.09)], [0.415, 0.375], 11)  # a cuff
        t.limb("stone", [(s * 0.80, -1.16, 1.02), (s * 0.58, -1.30, 0.92)], [0.31, 0.27], 9)  # palm
        for i in range(4):  # fingers that come up round the bowl
            a = math.radians(-90 + s * (76 - 21 * i))
            c, d = math.cos(a), math.sin(a)
            t.limb("stone", [(c * 0.46, -1.30 + d * 0.46, 0.78), (c * 0.64, -1.30 + d * 0.64, 0.96), (c * 0.60, -1.30 + d * 0.60, 1.16), (c * 0.46, -1.30 + d * 0.46, 1.24)], [0.105, 0.115, 0.105, 0.085], 7)
        a = math.radians(-90 + s * 104)
        t.limb("stone", [(s * 0.72, -1.14, 1.16), (math.cos(a) * 0.60, -1.30 + math.sin(a) * 0.60, 1.26), (math.cos(a + s * 0.2) * 0.40, -1.30 + math.sin(a + s * 0.2) * 0.40, 1.25)], [0.13, 0.115, 0.09], 7)
        t.limb("stone", [(s * 0.72, 0.10, 0.52), (s * 1.45, -0.60, 0.58), (s * 1.92, -1.16, 0.50)], [0.62, 0.58, 0.50], 12)  # thigh
        t.limb("stone", [(s * 1.90, -1.18, 0.48), (s * 1.20, -1.86, 0.40), (s * 0.44, -2.20, 0.32)], [0.48, 0.42, 0.34], 11)  # shin
        t.hull("slate", [(s * (0.10 + x), y, z) for x, y, z in ((0.46, -1.96, -0.03), (0.50, -2.52, -0.03), (-0.34, -2.20, -0.03), (-0.28, -2.72, -0.03), (0.40, -2.02, 0.56), (0.42, -2.42, 0.52), (-0.26, -2.30, 0.36), (-0.22, -2.66, 0.28))])
    for z0, z1, q0, q1 in ((0.74, 0.92, 0.24, 0.44), (0.92, 1.12, 0.44, 0.50)):
        t.limb("copper", [(0, -1.30, z0), (0, -1.30, z1)], [q0, q1], 14)
    t.ring("copper", (0, -1.30, 1.12), 0.49, 0.045, "z", 18, 6)
    t.limb("dark", [(0, -1.30, 1.10), (0, -1.30, 1.125)], 0.46, 14)
    # the head, thrown back: one looks him in the face from above
    t.at(0, 0.02, 3.42, 4, 0, 0)
    t.m = t.m @ Matrix.Rotation(math.radians(-34), 4, "X")
    ball(t, "stone", (0, 0, 0.12), 0.96, 0.98, 18)
    t.limb("stone", [(0, -0.10, -0.45), (0, -0.20, -0.72)], [0.80, 0.55], 14)
    for s in (-1, 1):
        ball(t, "stone", (s * 0.44, -0.72, -0.22), 0.29, 0.92, 11)  # cheek
        t.hull("stone", [(s * x, y, z) for x, y, z in ((0.05, -0.92, 0.46), (0.06, -1.04, 0.30), (0.40, -0.98, 0.44), (0.72, -0.70, 0.30), (0.74, -0.62, 0.42), (0.38, -0.82, 0.60), (0.40, -0.80, 0.26))])  # brow
        ball(t, "stone", (s * 0.37, -0.76, 0.12), 0.215, 0.82, 12)  # the lid
        t.limb("dark", [(s * x, y, z) for x, y, z in ((0.18, -0.925, 0.055), (0.28, -0.965, 0.005), (0.44, -0.950, 0.005), (0.56, -0.850, 0.065))], [0.014, 0.030, 0.030, 0.014], 6)
        t.limb("moss", [(s * 0.10, -1.00, 0.50), (s * 0.42, -0.98, 0.56), (s * 0.78, -0.72, 0.44), (s * 0.88, -0.66, 0.26)], [0.07, 0.125, 0.10, 0.03], 7)  # bushy
        t.limb("stone", [(s * 0.90, 0.02, 0.20), (s * 1.04, -0.02, 0.12), (s * 0.98, -0.06, -0.14)], [0.16, 0.19, 0.10], 8)  # ear
        t.limb("moss", [(s * 0.06, -1.10, -0.34), (s * 0.34, -1.06, -0.40), (s * 0.62, -0.88, -0.52), (s * 0.74, -0.80, -0.78)], [0.12, 0.165, 0.13, 0.03], 8)  # moustache
    t.limb("stone", [(0, -0.90, 0.28), (0, -1.06, 0.06), (0, -1.15, -0.13)], [0.10, 0.15, 0.20], 10)  # nose
    for s in (-1, 1):
        ball(t, "stone", (s * 0.155, -1.06, -0.15), 0.115, 0.9, 8)
    t.hull("dark", [(x, y, z) for x, z in ((-0.15, -0.53), (0.15, -0.53), (0.10, -0.62), (-0.10, -0.62)) for y in (-0.98, -0.80)])
    for i in range(7):  # the builders' petals stand about his head
        a = math.radians(90 + (i - 3) * 33)
        if i == 5:
            continue
        on = lambda q, k, y: (math.cos(a) * q - math.sin(a) * k, y, 0.12 + math.sin(a) * q + math.cos(a) * k)
        t.hull("slate", [on(q, k, y) for q, k in ((0.84, -0.20), (0.84, 0.20), (1.10, -0.25), (1.10, 0.25)) for y in (0.02, 0.26)] + [on(1.56, 0, 0.20), on(1.56, 0, 0.30)])
    t.at()
    for i, x in enumerate((-0.62, -0.40, -0.18, 0.05, 0.27, 0.48, 0.66)):  # his beard, lock by lock, down into his lap
        l = 1.0 - 0.75 * abs(x)
        t.limb("moss", [(x * 0.95, -0.62, 3.00), (x * 1.10, -1.02, 2.66), (x * 1.12 + 0.05 * math.sin(i * 2), -1.16, 2.30 - 0.2 * l), (x * 0.95, -1.08, 2.02 - 0.45 * l), (x * 0.80 + 0.06 * math.cos(i * 3), -1.02, 1.78 - 0.62 * l)], [0.20, 0.235, 0.215, 0.16, 0.03], 8)
    for x, z, l in ((-0.50, 2.86, 0.62), (-0.24, 2.80, 0.95), (0.04, 2.84, 0.72), (0.30, 2.78, 1.02), (0.55, 2.88, 0.60)):  # and shorter ones over them
        t.limb("leaf_moss", [(x, -0.98, z + 0.10), (x * 1.05, -1.22, z - l * 0.35), (x + 0.05, -1.27, z - l * 0.75), (x * 0.9 - 0.04, -1.18, z - l * 1.15)], [0.12, 0.165, 0.125, 0.015], 7)
    for x, y, z in ((-0.35, -1.42, 2.30), (0.28, -1.38, 1.98), (0.10, -1.45, 2.46)):
        ball(t, "bloom", (x, y, z), 0.065, 0.8, 7)
    t.at(1.55, 0.34, 3.18)  # a nest on his shoulder
    for k in range(3):
        t.ring("bark", (0, 0, 0.05 + 0.06 * k), 0.24 + 0.02 * k, 0.050, "z", 12, 5)
    for k in range(3):
        ball(t, "glaze", (math.cos(k * 2.1) * 0.08, math.sin(k * 2.1) * 0.08, 0.14), 0.075, 1.2, 7)
    for x, y, z, q in ((-1.62, 0.36, 3.10, 1.5), (-1.95, -0.80, 0.0, 1.3), (1.9, 0.5, 0.0, 1.5), (1.0, -2.62, 0.0, 1.1)):
        t.at(x, y, z)
        plant(t, r, "leaf", 0, 0, q, 8)
    t.at()
    for i in range(6):
        a = math.radians(-160 + 64 * i)
        rock(t, r, "stone", (math.cos(a) * 2.25, 0.1 + math.sin(a) * 1.9, 0), (0.55, 0.45, 0.45), a, 13)
    return t


# --- of wood and water ---

def strakes(t, paint, l, w, h, seg=6, rows=4, gone=lambda i, k, s: False, thick=0.045):
    """A boat's skin, board by board, its keel at z = 0, its bow to -x."""
    def at(u, v, s, o=0.0):
        half = w / 2 * (1 - abs(u) ** 2.6)
        keel, top = h * 0.30 * abs(u) ** 4, h * (1 + 0.34 * abs(u) ** 2.2)
        a = v * math.pi / 2
        return (u * l / 2, s * max(0.02, half * math.sin(a) ** 0.75 - o), keel + (top - keel) * (1 - math.cos(a)) ** 0.85 + o * 0.6)
    for s in (-1, 1):
        for i in range(seg):
            for k in range(rows):
                if gone(i, k, s):
                    continue
                u0, u1, v0, v1 = -1 + 2 * i / seg, -1 + 2 * (i + 1) / seg, 0.12 + 0.88 * k / rows, 0.12 + 0.88 * (k + 1.12) / rows
                t.hull(paint if (k + i) % 3 else ("old" if paint != "old" else "wood"), [at(u, min(v, 1.02), s, o) for u in (u0 + 0.004, u1 - 0.004) for v in (v0, v1) for o in (0, thick)])
    return at


def boat():
    """A rowing boat with oars across it, teal at its rim."""
    t, r = start(41)
    at = strakes(t, "wood", 3.4, 1.42, 0.58, 6, 3)
    for s in (-1, 1):
        t.limb("teal", [at(-1 + 2 * i / 10, 1.0, s, 0.02) for i in range(11)], 0.040, 5)
    t.box("bark", -1.5, 1.5, -0.045, 0.045, -0.06, 0.10)
    t.hull("old", [(x, y, 0.16) for x, y in ((-1.15, -0.2), (-1.15, 0.2), (1.15, -0.2), (1.15, 0.2), (0, 0.45), (0, -0.45))] + [(x, 0, 0.12) for x in (-1.1, 1.1)])
    for x in (-0.72, 0.10, 0.90):
        half = 0.68 * (1 - abs(x / 1.7) ** 2.6)
        t.box("pale", x - 0.13, x + 0.13, -half, half, 0.42, 0.47)
    for s, a in ((-1, 7), (1, -5)):
        t.at(0.05, s * 0.24, 0.52, a)
        t.limb("pale", [(-1.25, 0, 0), (0.85, 0, 0.02)], 0.027, 6)
        t.hull("rust", [(x, y, z) for x, w in ((0.80, 0.03), (1.00, 0.09), (1.35, 0.08)) for y in (-w, w) for z in (0.0, 0.04)])
    t.at()
    t.ring("rope", (-1.10, 0, 0.44), 0.14, 0.03, "z", 11, 5)
    return t


def lantern():
    """On a crooked branch, over the water."""
    t, r = start(42)
    t.limb("bark", [(0, 0, -0.2), (0.04, 0, 0.9), (0.02, 0, 1.66), (0.26, 0, 2.02), (0.70, 0, 2.08), (0.86, 0, 2.0)], [0.085, 0.07, 0.06, 0.05, 0.04, 0.02], 7)
    round_foot(t, r, 0.14, 4, 0.22)
    t.limb("iron", [(0.80, 0, 2.02), (0.80, 0, 1.86)], 0.012, 4)
    t.limb("copper", [(0.80, 0, 1.76), (0.80, 0, 1.84), (0.80, 0, 1.88)], [0.17, 0.10, 0.03], 6)
    t.limb("copper", [(0.80, 0, 1.42), (0.80, 0, 1.47)], [0.13, 0.15], 6)
    for i in range(6):
        a = i * math.tau / 6
        t.limb("iron", [(0.80 + math.cos(a) * 0.125, math.sin(a) * 0.125, 1.46), (0.80 + math.cos(a) * 0.125, math.sin(a) * 0.125, 1.77)], 0.013, 4)
    return t


def log():
    """A trunk that fell, broken at one end, mushrooms on it."""
    t, r = start(43)
    t.limb("bark", [(-2.1, 0.05, 0.34), (-0.9, -0.06, 0.38), (0.5, 0.08, 0.40), (1.7, 0.0, 0.36)], [0.34, 0.39, 0.38, 0.33], 11)
    t.limb("pale", [(1.69, 0, 0.36), (1.73, 0, 0.36)], 0.275, 11)
    for q in (0.19, 0.10):
        t.ring("wood", (1.735, 0, 0.36), q, 0.011, "x", 11, 4)
    for i in range(6):
        a = i * math.tau / 6
        t.hull("pale", [(-2.06, 0.05 + math.cos(a + k) * 0.27, 0.34 + math.sin(a + k) * 0.27) for k in (-0.4, 0.4)] + [(-2.06, 0.05 + math.cos(a) * 0.05, 0.34 + math.sin(a) * 0.05), (-2.28 - 0.22 * r.random(), 0.05 + math.cos(a) * 0.2, 0.34 + math.sin(a) * 0.2)])
    t.limb("bark", [(0.3, 0.1, 0.62), (0.55, 0.34, 0.92), (0.62, 0.62, 0.98)], [0.15, 0.10, 0.05], 7)
    t.limb("bark", [(-0.8, -0.2, 0.45), (-1.0, -0.58, 0.60), (-1.25, -0.80, 0.52)], [0.13, 0.085, 0.03], 7)
    for x, y, z, q in ((-0.35, -0.34, 0.46, 0.16), (-0.12, -0.36, 0.38, 0.12), (0.10, -0.33, 0.50, 0.14), (1.1, -0.30, 0.46, 0.13)):
        t.limb("rust", [(x, y, z), (x, y, z + 0.03), (x, y, z + 0.08)], [q, q * 0.85, q * 0.3], 9)
        t.limb("bone", [(x, y, z - 0.012), (x, y, z + 0.002)], q * 0.93, 9)
    plant(t, r, "leaf", 0.9, -0.42, 1.2, 7)
    plant(t, r, "leaf", -1.6, -0.45, 1.0, 6)
    return t


def wreck():
    """A river barge that ran aground long ago: its ribs bare on one side, a mast broken short, crates still in it. Its sail is `cloth_sail`."""
    t, r = start(44)
    t.at(0, 0.1, -0.20, 0, -13, 0)
    hole = lambda i, k, s: (s < 0 and i in (3, 4, 5) and k > (0 if i == 4 else 1)) or (s < 0 and i == 2 and k == 3) or (s > 0 and i == 6 and k > 1) or (i == 7 and k > 2)
    at = strakes(t, "wood", 7.0, 2.9, 1.25, 8, 4, hole, 0.06)
    for i in range(9):
        u = -0.84 + 0.21 * i
        for s in (-1, 1):
            t.limb("bark", [at(u, v, s, 0.10) for v in (0.05, 0.35, 0.65, 0.9, 1.06 + 0.06 * ((i * 3) % 4))], [0.085, 0.085, 0.08, 0.07, 0.05], 6)
    t.limb("bark", [(-3.52, 0, 1.95), (-3.42, 0, 1.25), (-3.05, 0, 0.45), (-2.2, 0, 0.0), (2.4, 0, 0.0), (3.3, 0, 0.55), (3.45, 0, 1.5)], [0.10, 0.13, 0.14, 0.13, 0.13, 0.13, 0.10], 7)
    t.limb("copper", [(-3.54, 0, 1.90), (-3.60, 0, 2.05), (-3.78, 0, 2.10), (-3.84, 0, 1.96), (-3.72, 0, 1.90)], [0.11, 0.10, 0.09, 0.075, 0.05], 7)  # its curled prow
    for s in (-1, 1):
        run = [at(-1 + 0.1 * i, 1.0, s, 0.03) for i in range(0, 21) if s > 0 or i < 9]
        t.limb("teal", run, 0.055, 6)
    for i in range(5):
        x = -2.05 + 0.42 * i
        board(t, r, "old", (x, 0.05, 0.56), (0.38, 1.9, 0.07), 0, 0)
    t.limb("bark", [(-0.35, 0, 0.1), (-0.28, 0, 2.55)], [0.15, 0.12], 9)
    for k in range(4):
        a = k * 1.57
        t.hull("pale", [(-0.28 + math.cos(a + b) * 0.10, math.sin(a + b) * 0.10, 2.52) for b in (-0.6, 0.6)] + [(-0.28, 0, 2.5), (-0.28 + math.cos(a) * 0.09, math.sin(a) * 0.09, 2.72 + 0.12 * (k % 3))])
    t.limb("bark", [(-0.20, -0.16, 2.0), (1.9, -0.9, 1.05)], [0.075, 0.055], 7)
    t.ring("rope", (-0.30, 0, 1.95), 0.15, 0.035, "z", 11, 5)
    box(t, r, -1.55, 0.28, 0.66, 14, 0.60)
    barrel(t, "wood", "iron", -2.25, -0.10, 0.1, 0.01, 6)
    t.at(1.3, 0.2, 0.52, 20)
    sack(t, r, "canvas", "rope", 0, 0, 0.9)
    t.at()
    for x, y, a in ((0.9, -1.9, 0.3), (2.0, -1.6, -0.5), (0.2, -1.65, 1.0)):
        board(t, r, "old", (x, y, 0.05), (1.25, 0.24, 0.06), a, 0, True)
    for x, y, q in ((-3.3, -0.75, 0.8), (3.1, 0.9, 0.9), (-2.4, -1.25, 0.5), (2.9, -0.7, 0.45)):
        rock(t, r, "stone", (x, y, 0), (q, q * 0.85, q * 0.8), x)
    for x, y in ((-1.4, -1.35), (1.6, -1.1), (-3.0, 0.9), (0.4, 1.5)):
        plant(t, r, "leaf", x, y, 1.5, 8)
    return t


def sail():
    """Torn, over the yard of the wreck; it still moves."""
    t, _ = start(45)
    a, b = (-0.05, -0.15, 1.95), (1.80, -0.80, 1.16)
    edge = (0.95, 0.70, 1.0, 0.55, 0.85, 0.45, 0.72, 0.38, 0.5)
    def at(u, v):
        k = u * 8
        i = min(7, int(k))
        l = (edge[i] * (1 - (k - i)) + edge[i + 1] * (k - i)) * v
        return (a[0] + (b[0] - a[0]) * u - 0.10 * l, a[1] + (b[1] - a[1]) * u - 0.18 * l - 0.06 * math.sin(u * 14) * v, a[2] + (b[2] - a[2]) * u + 0.06 - l * (0.98 - 0.25 * u))
    t.sheet("canvas", at, (16, 4), 0.03)
    t.sheet("teal", lambda u, v: (lambda p: (p[0], p[1] - 0.016, p[2]))(at(u, 0.30 + 0.16 * v)), (16, 1), 0.024)
    return t


def hut():
    """A shepherd's hut on wheels: round tin roof, teal boards, a stair, a chimney; a crook leans at its door and fleeces hang on its side."""
    t, r = start(46)
    for x in (-1.05, 1.05):
        t.limb("iron", [(x, -0.92, 0.40), (x, 0.92, 0.40)], 0.05, 7)
        for s in (-1, 1):
            wheel(t, (x, s * 0.90, 0.40), 0.40, "wood", "iron", "y", (), 6, 14)
    t.box("bark", -1.62, 1.62, -0.80, 0.80, 0.52, 0.68)
    t.box("dark", -1.48, 1.48, -0.70, 0.70, 0.66, 2.02)
    for s in (-1, 1):
        for i in range(14):
            x = -1.54 + 0.22 * i
            if s < 0 and 0.32 < x + 0.11 < 1.02:
                continue  # the door
            t.box("teal", x + 0.008, x + 0.212, min(s * 0.70, s * 0.765), max(s * 0.70, s * 0.765), 0.66, 2.0)
        for i in range(7):
            y = -0.76 + 0.218 * i
            t.box("teal", min(s * 1.48, s * 1.55), max(s * 1.48, s * 1.55), y + 0.006, y + 0.212, 0.66, 2.0 + 0.50 * math.sqrt(max(0, 1 - ((y + 0.109) / 0.80) ** 2)))
        for x in (-1.52, 1.52):
            t.box("canvas", x - 0.055, x + 0.055, min(s * 0.72, s * 0.80), max(s * 0.72, s * 0.80), 0.66, 2.04)
    t.box("wood", 0.34, 1.0, -0.745, -0.70, 0.68, 1.94)
    for x in (0.34, 0.97):
        t.box("canvas", x - 0.03, x + 0.06, -0.79, -0.72, 0.66, 1.98)
    t.limb("copper", [(0.88, -0.75, 1.30), (0.88, -0.79, 1.30)], 0.035, 7)
    t.box("canvas", -0.98, -0.28, -0.80, -0.75, 1.20, 1.74)
    t.box("blue", -0.92, -0.34, -0.815, -0.78, 1.26, 1.68)
    for a, b in ((-0.655, 0), (0, 1.455)):
        t.box("canvas", *((-0.655, -0.605) if b == 0 else (-0.93, -0.33)), -0.83, -0.80, *((1.25, 1.69) if b == 0 else (1.445, 1.495)))
    t.box("wood", -1.0, -0.26, -0.95, -0.77, 1.10, 1.17)
    for i in range(5):
        ball(t, ("bloom", "rust")[i % 2], (-0.90 + 0.13 * i, -0.87, 1.26), 0.055, 0.9, 6)
        ball(t, "leaf", (-0.84 + 0.13 * i, -0.86, 1.20), 0.07, 0.8, 6)
    m = 9
    for i in range(m):  # the roof, sheet by sheet
        x0, x1 = -1.78 + 3.56 * i / m, -1.78 + 3.56 * (i + 1) / m
        for k in range(6):
            a, b = math.radians(6 + 28 * k), math.radians(6 + 28 * (k + 1))
            t.hull("copper" if (i * 5 + k) % 7 else "rust", [(x, math.cos(c) * 0.96 * q, 1.94 + math.sin(c) * 0.64 * q) for x in (x0 + 0.005, x1 - 0.005) for c in (a, b) for q in (1, 0.94)])
        t.limb("copper", [(x0, math.cos(math.radians(6 + 28 * k)) * 0.965, 1.94 + math.sin(math.radians(6 + 28 * k)) * 0.645) for k in range(7)], 0.022, 4)
    t.limb("iron", [(-0.95, 0.25, 2.4), (-0.95, 0.25, 3.10)], 0.085, 8)
    t.limb("iron", [(-0.95, 0.25, 3.16), (-0.95, 0.25, 3.26)], [0.17, 0.03], 8)
    for i in range(3):
        t.box("wood", 0.36, 0.98, -1.02 - 0.20 * i, -0.84 - 0.20 * i, 0.44 - 0.17 * i, 0.50 - 0.17 * i)
    for x in (0.40, 0.94):
        t.hull("bark", [(x + u, y, z) for u in (-0.03, 0.03) for y, z in ((-0.80, 0.55), (-0.80, 0.42), (-1.44, 0.10), (-1.44, 0.0))])
    t.limb("pale", [(1.28, -1.02, 0.02), (1.24, -0.84, 1.70), (1.20, -0.83, 1.94), (1.08, -0.84, 2.00), (1.02, -0.85, 1.88)], [0.028, 0.026, 0.026, 0.024, 0.02], 6)
    t.limb("bark", [(-1.6, 0, 0.58), (-2.5, 0, 0.10)], 0.055, 7)
    t.limb("bark", [(-2.45, -0.3, 0.13), (-2.45, 0.3, 0.13)], 0.045, 6)
    return t


def trough():
    """Hollowed from a trunk, full; three fleeces on a rail behind it and shears."""
    t, r = start(47)
    t.hull("bark", [(x * k, y * k, z) for z, k in ((0.05, 0.88), (0.46, 1.0)) for x in (-0.95, 0.95) for y in (-0.26, 0.26)])
    t.hull("water", [(x, y, 0.47) for x in (-0.82, 0.82) for y in (-0.17, 0.17)] + [(0, 0, 0.44)])
    for s in (-1, 1):
        t.box("wood", -0.96, 0.96, min(s * 0.18, s * 0.27), max(s * 0.18, s * 0.27), 0.42, 0.53)
        t.box("wood", min(s * 0.83, s * 0.96), max(s * 0.83, s * 0.96), -0.2, 0.2, 0.42, 0.53)
        t.limb("bark", [(s * 1.1, 0.72, 0), (s * 1.1, 0.70, 1.12)], [0.07, 0.055], 7)
    t.limb("wood", [(-1.25, 0.70, 1.02), (1.25, 0.70, 1.02)], 0.045, 7)
    for x, p in ((-0.66, "canvas"), (0.02, "bone"), (0.68, "canvas")):
        for s in (-1, 1):
            for k in range(2):
                for i in range(2):
                    rock(t, r, p, (x - 0.13 + 0.26 * i, 0.70 + s * (0.085 + 0.02 * k), 0.80 - 0.21 * k - 0.04 * (i % 2)), (0.31, 0.24, 0.30), i, 14, 0)
        for i in range(2):
            rock(t, r, p, (x - 0.13 + 0.26 * i, 0.70, 0.95), (0.30, 0.28, 0.24), i, 14, 0)
    return t


def mill():
    """A water mill that burnt: two walls of stone stand, the gable is black, charred beams lie across; the millstone lies before its door.
    Its wheel is a piece of its own, `mill_wheel`, and hangs at the right side."""
    t, r = start(48)

    def wall(x0, y0, x1, y1, tops, hole=None, black=lambda k: k > 3):
        """Courses of stone from one point to another; tops: how high at each stone along it."""
        l = math.hypot(x1 - x0, y1 - y0)
        a = math.atan2(y1 - y0, x1 - x0)
        n = max(2, round(l / 0.78))
        high = lambda q: tops[min(len(tops) - 1, int(q * len(tops)))]
        for k in range(12):
            z = 0.46 * k
            off = 0.5 * (k % 2)
            for i in range(n + (1 if off else 0)):
                u0, u1 = max(0, (i - off) / n), min(1, (i + 1 - off) / n)
                m = (u0 + u1) / 2
                if z + 0.30 > high(m) or u1 - u0 < 0.02 or (hole and hole(m * l, z + 0.23)):
                    continue
                t.hewn("dark" if black(k) and r.random() < 0.75 else ("stone" if r.random() > 0.2 else "slate"), r, (x0 + (x1 - x0) * m, y0 + (y1 - y0) * m, z + 0.23), ((u1 - u0) * l - 0.02, 0.50 + r.uniform(-0.04, 0.05), 0.45), a, 0.006, 0.25, 0.03)
    wall(-2.5, 1.9, 2.5, 1.9, (4.6, 5.1, 5.6, 5.0, 4.0, 3.2), lambda u, z: 2.0 < u < 3.0 and 1.5 < z < 2.9)
    wall(2.5, 1.7, 2.5, -1.7, (3.2, 3.0, 2.7, 2.2), lambda u, z: 1.2 < u < 2.1 and 0.9 < z < 1.9)
    wall(-2.5, 1.7, -2.5, -1.7, (4.0, 2.9, 1.9, 1.0), None, lambda k: k > 4)
    wall(-2.5, -1.9, 2.5, -1.9, (1.0, 0.55, 0.0, 0.0, 0.95, 1.9), None, lambda k: False)
    t.hull("earth", [(x, y, z) for x in (-2.3, 2.3) for y in (-1.8, 1.7) for z in (-0.02, 0.05)])
    for a, b, q in (((-2.3, 1.7, 3.9), (0.4, -1.5, 0.15), 0.13), ((-0.6, 1.8, 4.4), (1.7, -0.9, 0.12), 0.13), ((2.4, 0.9, 2.8), (-1.6, -0.5, 0.15), 0.12), ((-2.3, 0.2, 1.8), (1.9, 1.2, 1.2), 0.11)):
        t.limb("dark", [a, [(u + v) / 2 for u, v in zip(a, b)], b], [q, q, q * 0.7], 6)
    for i in range(7):
        board(t, r, "dark" if i % 3 else "old", (r.uniform(-1.6, 1.6), r.uniform(-1.2, 1.1), 0.10 + 0.05 * (i % 3)), (r.uniform(0.9, 1.6), 0.24, 0.06), r.uniform(0, 3), 0, True)
    for x, y, z in ((-0.5, 0.9, 0.1), (0.9, 0.2, 0.12)):  # the gear that turned the stones
        t.limb("bark", [(x, y, z), (x, y, z + 0.12)], 0.5 if x < 0 else 0.34, 16)
    for k in range(12):
        a = k * math.tau / 12
        t.box("bark", -0.5 + math.cos(a) * 0.55 - 0.05, -0.5 + math.cos(a) * 0.55 + 0.05, 0.9 + math.sin(a) * 0.55 - 0.05, 0.9 + math.sin(a) * 0.55 + 0.05, 0.1, 0.24)
    t.at(-0.35, -2.55, 0.0, 10)  # the millstone
    t.limb("stone", [(0, 0, 0), (0, 0, 0.26)], 0.72, 18)
    t.limb("dark", [(0, 0, 0.25), (0, 0, 0.27)], 0.15, 8)
    for k in range(8):
        a = k * math.tau / 8
        t.hull("slate", [(math.cos(a + u) * q, math.sin(a + u) * q, z) for u, q in ((0, 0.20), (0.16, 0.64), (0.26, 0.60)) for z in (0.25, 0.275)])
    t.at()
    t.limb("bark", [(2.3, 0.0, 1.45), (3.55, 0.0, 1.45)], 0.15, 9)  # the axle
    for s in (-1, 1):
        t.hull("bark", [(3.62 + u, s * y, z) for u in (-0.08, 0.08) for y, z in ((0.55, 0.0), (0.38, 0.0), (0.06, 1.38), (0.18, 1.38))])
    for x, y, q in ((-2.9, -2.1, 0.7), (2.9, -2.2, 0.6), (-1.9, -2.5, 0.45), (1.5, -2.5, 0.5), (-3.0, 0.9, 0.55)):
        rock(t, r, "stone", (x, y, 0), (q, q * 0.9, q * 0.8), x)
    for x, y in ((-2.1, -2.3), (0.9, -2.2), (2.75, 1.0), (-2.95, 0.1), (1.9, -1.4)):
        plant(t, r, "leaf", x, y, 1.6, 8)
    return t


def mill_wheel():
    """About its own middle, which hangs at 1.45; it can turn about x."""
    t, r = start(49)
    for s in (-1, 1):
        t.ring("wood", (s * 0.34, 0, 0), 1.38, 0.075, "x", 22, 6)
        t.ring("iron", (s * 0.34, 0, 0), 0.84, 0.040, "x", 18, 5)
        for k in range(4):
            a = k * math.pi / 4
            t.limb("bark", [(s * 0.34, math.cos(a) * q, math.sin(a) * q) for q in (-1.36, 1.36)], 0.060, 6)
    for k in range(12):
        a = k * math.tau / 12
        c, d = math.cos(a), math.sin(a)
        if k == 4:
            continue
        t.hull("old" if k % 3 else "wood", [(s * 0.42, c * q - d * o, d * q + c * o) for s in (-1, 1) for q, o in ((1.22, 0.0), (1.56, 0.10), (1.22, 0.05), (1.56, 0.15))])
    t.limb("bark", [(-0.5, 0, 0), (0.5, 0, 0)], 0.20, 10)
    for x in (-0.44, 0.44):
        t.limb("iron", [(x - 0.03, 0, 0), (x + 0.03, 0, 0)], 0.225, 10)
    return t


def grave(seed):
    """Three of them: a slab with the wheel, a cross of stone that leans, a low one with a lamp and flowers."""
    t, r = start(seed)
    for i, x in enumerate((-0.28, 0.28)):
        rock(t, r, "stone", (x * 1.6, -0.02, 0), (0.42, 0.40, 0.26), i * 1.3, 12)
    if seed == 60:
        t.at(0, 0, 0, 3, -5)
        t.hull("stone", [(x, y, z) for x, z in ((-0.40, 0), (0.40, 0), (-0.42, 1.10), (0.42, 1.10), (-0.28, 1.40), (0.28, 1.40), (0, 1.52)) for y in (-0.11, 0.11)])
        emblem(t, "stone", (0, -0.11, 0.98), 0.27, 0.04)
        for z in (0.52, 0.40):
            t.box("slate", -0.24, 0.24, -0.135, -0.10, z, z + 0.05)
    elif seed == 61:
        t.at(0, 0, 0, -6, -4, 9)
        t.hull("stone", [(x, y, z) for x, z in ((-0.17, 0), (0.17, 0), (-0.12, 1.62), (0.12, 1.62)) for y in (-0.10, 0.10)])
        t.hull("stone", [(x, y, z) for x in (-0.48, 0.48) for z in (1.06, 1.30) for y in (-0.095, 0.095)])
        t.ring("stone", (0, 0, 1.18), 0.32, 0.075, "y", 16, 5)
    else:
        t.at(0, 0, 0, 4, -14)
        t.hull("slate", [(x, y, z) for x, z in ((-0.46, 0), (0.46, 0), (-0.46, 0.58), (0.46, 0.66), (0.10, 0.86), (-0.22, 0.80)) for y in (-0.12, 0.12)])
        t.limb("dark", [(0.05, -0.125, 0.70), (0.10, -0.13, 0.45), (-0.02, -0.13, 0.28), (0.04, -0.13, 0.10)], 0.013, 4)
        t.at()
        t.limb("copper", [(0.30, -0.34, 0), (0.30, -0.34, 0.05)], 0.10, 8)
        t.limb("bone", [(0.30, -0.34, 0.05), (0.30, -0.34, 0.20)], 0.05, 7)
    t.at()
    plant(t, r, "leaf", -0.42, -0.20, 1.1, 7)
    plant(t, r, "leaf", 0.50, -0.12, 0.9, 5)
    for i in range(3):
        ball(t, "bloom", (-0.20 + 0.13 * i, -0.28 - 0.04 * (i % 2), 0.07), 0.06, 0.8, 6)
    return t


def cairn():
    """Stones laid on one another for somebody, and the roots of a great tree that has grown over them and was felled by a storm."""
    t, r = start(63)
    for k, (n, q, z, size) in enumerate(((9, 1.35, 0.0, 0.95), (7, 0.92, 0.45, 0.85), (5, 0.52, 0.90, 0.72), (1, 0.0, 1.32, 0.80))):
        for i in range(n):
            a = (i + 0.4 * k) * math.tau / n
            rock(t, r, "stone" if (i + k) % 4 else "slate", (math.cos(a) * q, math.sin(a) * q, z), (size, size * 0.85, size * 0.72), a + 1.2, 14, 0.1)
    for a0, l in ((-2.5, 2.3), (-1.75, 1.9), (-0.9, 2.4), (-0.2, 2.1), (0.7, 1.9), (2.4, 2.1), (3.1, 2.3)):
        a = a0
        p = [(math.cos(a) * 0.20, 0.25 + math.sin(a) * 0.20, 2.05)]
        for q, z in ((0.55, 1.80), (0.95, 1.28), (1.38, 0.78), (1.75, 0.30), (l, 0.04)):
            a += r.uniform(-0.16, 0.16)
            p.append((math.cos(a) * q, 0.15 + math.sin(a) * q * 0.92, z))
        t.limb("bark", p, [0.24, 0.20, 0.17, 0.14, 0.11, 0.03], 8)
    t.limb("bark", [(0, 0.25, 1.75), (0.02, 0.30, 2.30), (-0.05, 0.36, 2.75)], [0.52, 0.42, 0.40], 11)
    for k in range(7):
        a = k * math.tau / 7
        h = r.uniform(0.10, 0.55)
        t.hull("pale", [(-0.05 + math.cos(a + b) * 0.33, 0.36 + math.sin(a + b) * 0.33, 2.70) for b in (-0.42, 0.42)] + [(-0.05 + math.cos(a) * 0.08, 0.36 + math.sin(a) * 0.08, 2.72), (-0.05 + math.cos(a) * 0.27, 0.36 + math.sin(a) * 0.27, 2.78 + h)])
    t.hull("teal", [(x, y, z) for x, z in ((0.56, 1.70), (0.72, 1.62), (0.84, 0.98), (0.66, 1.10)) for y in (-0.62, -0.59)])
    for x, y, q in ((1.5, -1.2, 1.3), (-1.5, -1.0, 1.4), (0.2, -1.6, 1.1), (1.7, 0.7, 1.2)):
        plant(t, r, "leaf", x, y, q, 8)
    for x, y, s in ((-0.95, -1.42, 1.0), (-0.70, -1.56, 0.7), (1.05, -1.38, 0.85)):
        t.limb("bone", [(x, y, 0), (x, y, 0.20 * s)], 0.05 * s, 7)
        t.limb("rust", [(x, y, 0.17 * s), (x, y, 0.25 * s), (x, y, 0.33 * s)], [0.19 * s, 0.15 * s, 0.03 * s], 10)
    return t


def rail():
    """Three metres of a bridge's side, along x: a plinth, four fat balusters, a worn coping."""
    t, r = start(64)
    for i in range(3):
        t.hewn("stone", r, (-1.0 + i, 0, 0.12), (0.98, 0.46, 0.26), 0, 0.006, 0.25, 0.03)
        t.hewn("stone", r, (-1.0 + i, 0, 0.98), (0.985, 0.50, 0.22), 0, 0.008, 0.3, 0.035)
    for i in range(5):
        x = -1.2 + 0.6 * i
        if i == 3:
            t.limb("stone", [(x, 0, 0.24), (x, 0, 0.42)], [0.13, 0.15], 9)
            continue
        t.limb("stone", [(x, 0, 0.24), (x, 0, 0.34), (x, 0, 0.50), (x, 0, 0.72), (x, 0, 0.88)], [0.12, 0.16, 0.18, 0.11, 0.13], 9)
    return t


def post():
    """Of a bridge's end: a square pillar with the wheel on it and a stone bud on top."""
    t, r = start(65)
    for z, w, h in ((0.14, 0.80, 0.30), (0.52, 0.62, 0.50), (0.99, 0.62, 0.48), (1.34, 0.78, 0.20)):
        t.hewn("stone", r, (0, 0, z), (w, w, h), 0, 0.006, 0.25, 0.03)
    emblem(t, "stone", (0, -0.31, 0.78), 0.22, 0.045)
    for k in range(6):
        a = k * math.tau / 6
        c, s = math.cos(a), math.sin(a)
        t.hull("stone", [(c * q - s * w, s * q + c * w, z) for q, w, z in ((0.10, -0.08, 1.42), (0.10, 0.08, 1.42), (0.26, -0.11, 1.56), (0.26, 0.11, 1.56), (0.20, 0, 1.86), (0.05, 0, 1.70))])
    ball(t, "slate", (0, 0, 1.62), 0.14, 1.3, 8)
    plant(t, r, "leaf", 0.42, -0.36, 1.2, 7)
    return t


# --- the abbey, in the places and sizes of its old set ---

def masonry(t, r, x0, x1, tops, hole=lambda x, z: False, deep=0.9, course=0.55, wide=0.95):
    """A wall along x, stone by stone; tops(x): how high."""
    n = max(1, round((x1 - x0) / wide))
    k, z = 0, -0.1
    while z < 7:
        off = 0.5 * (k % 2)
        for i in range(n + (1 if off else 0)):
            a, b = x0 + (x1 - x0) * max(0, i - off) / n, x0 + (x1 - x0) * min(n, i + 1 - off) / n
            m = (a + b) / 2
            if b - a > 0.05 and z + course * 0.7 < tops(m) and not hole(m, z + course / 2):
                t.hewn("stone" if r.random() > 0.18 else "slate", r, (m, r.uniform(-0.02, 0.02), z + course / 2), (b - a - 0.015, deep * r.uniform(0.94, 1.05), course - 0.01), 0, 0.005, 0.25, 0.035)
        z += course
        k += 1


def arch(high, seed):
    """A bay of the nave: two piers, a pointed arch with a ring of petals in it, torn off above."""
    t, r = start(seed)
    spring, half = 2.9, 1.25
    edge = lambda z: half if z < spring else (half * math.sqrt(max(0, 1 - ((z - spring) / 2.0) ** 2)))
    masonry(t, r, -2.55, 2.55, lambda x: high - 0.9 * abs(math.sin(x * 2.3 + seed)) - (0.9 if x * (1 if seed % 2 else -1) > 1.4 else 0), lambda x, z: abs(x) < edge(z) + 0.05, 1.05)
    for s in (-1, 1):
        t.limb("slate", [(s * 1.28, -0.52, 0.0), (s * 1.28, -0.52, 0.22)], 0.26, 10)
        t.limb("slate", [(s * 1.28, -0.52, 0.2), (s * 1.28, -0.52, 2.72)], 0.15, 9)
        t.limb("slate", [(s * 1.28, -0.52, 2.70), (s * 1.28, -0.52, 2.84), (s * 1.28, -0.52, 2.95)], [0.17, 0.26, 0.29], 10)
        m = 6
        for i in range(m):  # the arch itself
            if high < 6 and i > (3 if s < 0 else 1):
                continue  # the lower one has lost its crown
            a, b = i / m, (i + 0.94) / m
            pt = lambda q, k: (s * (half + k) * math.cos(q * math.pi / 2), spring + (2.0 + k) * math.sin(q * math.pi / 2))
            t.hull("slate", [(x, y, z) for q in (a, b) for k in (-0.06, 0.36) for x, z in (pt(q, k),) for y in (-0.62, 0.50)])
        for z in (-0.02,):
            rock(t, r, "stone", (s * 2.2, -0.85, z), (0.7, 0.55, 0.5), s + seed)
        plant(t, r, "leaf", s * 1.75, -0.70, 1.6, 8)
    if high > 6:
        emblem(t, "stone", (0, -0.20, 4.10), 0.62, 0.14)
    rock(t, r, "stone", (0.35, -0.60, 0), (0.55, 0.45, 0.42), 1.0)
    return t


def low_wall(w, seed):
    t, r = start(seed)
    masonry(t, r, -w, w, lambda x: 1.75 - 0.75 * abs(math.sin(x * 1.7 + seed)), lambda x, z: False, 0.75, 0.48, 0.85)
    for i in range(4):
        rock(t, r, "stone", (r.uniform(-w, w), -0.6 - 0.15 * (i % 2), 0), (0.45, 0.38, 0.35), i)
    plant(t, r, "leaf", -w * 0.6, -0.45, 1.5, 8)
    plant(t, r, "leaf", w * 0.5, -0.50, 1.3, 7)
    return t


def tower():
    """Of the abbey: four walls that broke off slantwise, a stair inside, a bell that still hangs on one beam, ivy."""
    t, r = start(72)
    high = lambda x, y: 4.7 + 0.55 * y - 0.75 * x + 0.30 * math.sin(x * 5 + y * 3)
    window = lambda u, z: abs(u) < 0.42 and 2.2 < z < 3.9
    door = lambda u, z: abs(u) < 0.62 and z < 2.1
    for turn, hole in ((0, door), (90, window), (180, window), (270, window)):
        t.at(0, 0, 0, turn)
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        k, z = 0, -0.1
        while z < 6.4:
            off = 0.5 * (k % 2)
            for i in range(5):
                a, b = max(-2.25, -2.25 + 0.90 * (i + off)), min(2.25, -2.25 + 0.90 * (i + 1 + off))
                m = (a + b) / 2
                if k % 2 == 0 and i == 4 or b - a < 0.1:
                    a, b = (a, 1.72)
                    m = (a + b) / 2
                if b - a > 0.1 and z + 0.38 < high(m * c + 1.95 * s, m * s - 1.95 * c) and not hole(m, z + 0.27):
                    t.hewn("stone" if r.random() > 0.18 else "slate", r, (m, -1.95, z + 0.27), (b - a - 0.015, 0.62, 0.53), 0, 0.005, 0.25, 0.035)
            z += 0.54
            k += 1
    t.at()
    for s in (-1, 1):
        t.hull("slate", [(s * x, y, z) for x, z in ((0.62, 1.55), (0.90, 1.55), (0.05, 2.45), (0.05, 2.10)) for y in (-2.34, -2.0)])
        t.box("slate", min(s * 0.62, s * 0.84), max(s * 0.62, s * 0.84), -2.33, -2.0, 0, 1.58)
    t.limb("dark", [(0, 0, 0), (0, 0, 0.06)], 1.72, 14)
    for i in range(11):
        a = math.radians(-40 + 27 * i)
        t.hull("slate", [(math.cos(a + u) * q, math.sin(a + u) * q, z) for u in (0, 0.52) for q in (0.55, 1.70) for z in (0.30 * i, 0.30 * i + 0.28)])
    t.limb("bark", [(-1.9, 0.5, 4.55), (1.5, 0.9, 4.25)], 0.12, 7)
    t.at(-0.45, 0.66, 3.72)
    turned(t, "copper", ((0, 0.42), (0.06, 0.40), (0.28, 0.28), (0.50, 0.22), (0.62, 0.08)), n=14)
    belt(t, "copper", ((0, 0.42), (0.28, 0.28)), 0.08, 0.14, 0.02, 14)
    t.limb("iron", [(0, 0, 0.6), (0, 0, 0.78)], 0.04, 5)
    t.at()
    for x0, z1, k in ((-1.9, 4.2, 1), (-1.55, 3.0, -1), (1.7, 2.2, 1)):  # ivy up its front
        pts = [(x0 + 0.16 * math.sin(i * 1.3) * k, -2.30, z1 * i / 6) for i in range(7)]
        t.limb("bark", pts, [0.05, 0.045, 0.04, 0.035, 0.03, 0.025, 0.015], 5)
        for i in range(1, 15):
            q = i / 14 * 6
            j = min(5, int(q))
            x = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * (q - j) + 0.20 * (-1) ** i
            z = z1 * q / 6
            t.hull("leaf", [(x + u, y, z + v) for u, v, y in ((-0.13, 0.05, -2.30), (0.13, 0.05, -2.30), (0, -0.17, -2.34), (0, 0.13, -2.30), (0, 0.0, -2.41))])
    for x, y, q in ((-2.1, -2.65, 0.8), (1.9, -2.6, 0.95), (1.2, -2.85, 0.45), (2.7, -1.5, 0.6), (-2.75, 0.4, 0.6)):
        rock(t, r, "stone", (x, y, 0), (q, q * 0.85, q * 0.75), x)
    for x, y in ((-1.1, -2.5), (2.55, -2.2), (-2.6, -1.4)):
        plant(t, r, "leaf", x, y, 1.7, 8)
    return t


REST = {"fence_a": lambda: fence(10, True), "fence_b": lambda: fence(11, False), "stump": stump, "logs": logs, "hives": hives, "hay": hay, "scarecrow": scarecrow, "line": line, "cloth_line": washing,
        "workbench": workbench, "hand": hand, "legs": legs, "torso": torso, "turtle": turtle,
        "trough": trough, "grave_a": lambda: grave(60), "grave_b": lambda: grave(61), "grave_c": lambda: grave(62),
        "bridge_rail": rail, "bridge_post": post}
LARGE = {"wreck": wreck, "cloth_sail": sail, "hut": hut, "mill": mill, "mill_wheel": mill_wheel, "cairn": cairn}
TIMBER = {"boat": boat, "lantern": lantern, "log": log}
ABBEY = {"arch": lambda: arch(6.3, 71), "arch_b": lambda: arch(4.9, 74), "low_a": lambda: low_wall(2.1, 75), "low_b": lambda: low_wall(1.5, 76), "tower": tower}
SLEEPER = {"giant": giant}
