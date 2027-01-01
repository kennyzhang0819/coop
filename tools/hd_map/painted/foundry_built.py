"""The foundry's walls and works, sharp: python3.13 tools/hd_map/painted/foundry_built.py [brick|stones] -> art3d/hd/painted_foundry/.
Measures come from foundry_stones.py, where each thing is told in layers: brick, iron, brass and what glows (still a set of its own, `lit`).
Here the first three are one set, `brick`, in which each part has a paint of its own, and each thing what makes one know it."""
import math
import random
import sys

import crisp
import foundry_stones as fs
import parts
from foundry_props import PAINTS as PROPS
from parts import rivet, rock, spokes, split
from sculpt import Matrix, kit

kit.target("painted_foundry")
PAINTS = {**PROPS, "brick": ("#a87562", "#85503f", "#33384f", "#cf9d84"), "burnt": ("#8d6258", "#6b443e", "#2c3049", "#b58a7a"), "pale_brick": ("#b98a70", "#956850", "#3d3c50", "#dcb094"),
          "steel": ("#8b9896", "#58676c", "#26344a", "#bccac2"), "roof": ("#6d8580", "#486062", "#22344a", "#9db6aa"), "gilt": ("#c89c58", "#98703f", "#4c3550", "#e8c88c"),
          "slag": ("#6d7a82", "#4b5a66", "#263449", "#9babae")}
crisp.GRAIN.update({"sail": -1, "brick": -0.7, "burnt": -0.7, "pale_brick": -0.7, "slag": -0.5})
crisp.PAINTED = {**crisp.PAINTED, "steel": 0.45, "roof": 0.6}


class Thing(parts.Thing):
    skins = list(PAINTS)


OF = {"brick": "brick", "iron": "steel", "brass": "gilt"}
# what has another paint than its layer
ELSE = {"engine": {"brick": "green", "iron": "dark"}, "wagon": {"brick": "red", "iron": "iron"}, "crate": {"brick": "blue", "iron": "iron"}, "tank": {"brass": "copper"}, "crane": {"iron": "blue", "brass": "ochre"},
        "crossing": {"brick": "wood"}, "rails": {"brick": "wood"}, "cart": {"brick": "red", "iron": "iron"}, "bars": {"iron": "rust"}, "coil": {"iron": "copper"}, "chain": {"iron": "iron"}, "slag": {"iron": "slag"},
        "hall": {"iron": "roof"}, "mould": {"iron": "iron"}, "ingots": {"iron": "iron"}, "signal": {"iron": "blue"}, "signal_arm": {"iron": "red"}}


def built(name, make):
    t, r = Thing(), random.Random(len(name) * 7)
    if name == "short":  # it stands in bends, where a brick more would lean over a cell one walks on
        t.m = Matrix.Diagonal((0.975, 0.955, 1.0, 1.0))
    for layer, paint in OF.items():
        bm = make(layer)
        if bm is None or not bm.verts:
            continue
        paint = ELSE.get(name, {}).get(layer, paint)
        split(t, paint, bm, (("brick", "brick", "brick", "burnt", "pale_brick"), r) if paint == "brick" else None)
    if name == "short":
        for part in list(t.parts):
            at = [v.co for v in part[1].verts]
            if min(c.z for c in at) > -0.1 and max(abs(c.x) for c in at) < 0.35:  # the bolts of its beam
                t.parts.remove(part)
            elif max(c.z for c in at) < -1.7:  # its plinth, no higher than a knee
                for c in at:
                    c.z = -2.38 + (c.z + 2.38) * 0.6
                    c.y *= 0.9
    if name in MORE:
        MORE[name](t, r)
    return t


# --- what makes one know it ---

def engine(t, r):
    for s in (-1, 1):
        y = s * 0.95
        for x, q in ((-1.9, 0.62), (-0.5, 0.62), (0.9, 0.62), (2.1, 0.40)):
            t.ring("rust", (x, y - 0.06 * (s < 0) + 0.06 * (s > 0), q), q * 0.90, 0.045, "y", 18, 5)
            spokes(t, "red", (x, y + s * 0.10, q), q)
            t.limb("iron", [(x, y + s * 0.06, q), (x, y + s * 0.16, q)], 0.11, 9)
        t.limb("iron", [(-1.9, s * 1.14, 0.44), (0.9, s * 1.14, 0.44)], 0.045, 6)
        t.limb("dark", [(1.35, s * 1.02, 0.95), (2.15, s * 1.02, 0.95)], 0.17, 11)
        t.limb("brass", [(1.30, s * 1.02, 0.95), (1.37, s * 1.02, 0.95)], 0.19, 11)
        for x0 in (-2.35, -1.65):  # the cab's windows
            t.box("dark", x0, x0 + 0.48, min(s * 0.93, s * 0.965), max(s * 0.93, s * 0.965), 1.62, 2.20)
            for a, b, c, d in ((x0 - 0.05, x0 + 0.53, 1.56, 1.63), (x0 - 0.05, x0 + 0.53, 2.19, 2.26), (x0 - 0.05, x0, 1.6, 2.2), (x0 + 0.48, x0 + 0.53, 1.6, 2.2)):
                t.box("brass", a, b, min(s * 0.94, s * 0.985), max(s * 0.94, s * 0.985), c, d)
        rivet(t, "iron", [(-2.45 + 0.24 * i, s * 0.95, 1.38) for i in range(7)], 0.028, (0, s, 0))
        t.limb("brass", [(-0.85, s * 0.72, 1.95), (2.45, s * 0.72, 1.95)], 0.030, 6)
    for x in (-0.3, 0.7, 1.7):
        for k in range(7):
            a = math.pi * (k + 0.5) / 7
            rivet(t, "brass", [(x, math.cos(a) * 0.85, 1.45 + math.sin(a) * 0.85)], 0.028, (0, math.cos(a), math.sin(a)))
    for k in range(10):
        a = k * math.tau / 10
        rivet(t, "iron", [(2.60, math.cos(a) * 0.64, 1.45 + math.sin(a) * 0.64)], 0.035, (1, 0, 0), 0.05)
    t.limb("brass", [(2.0, 0, 3.02), (2.0, 0, 3.09)], 0.42, 12)
    t.limb("cream", [(2.45, 0, 2.42), (2.66, 0, 2.42)], [0.17, 0.20], 11)
    t.limb("dark", [(2.40, 0, 2.42), (2.48, 0, 2.42)], 0.22, 11)
    t.limb("brass", [(-0.35, 0, 2.2), (-0.35, 0, 2.42), (-0.35, 0, 2.50), (-0.35, 0, 2.62)], [0.06, 0.06, 0.13, 0.03], 8)
    for i in range(7):
        t.box("rust", 2.86, 3.28 - 0.10 * abs(i - 3), -0.72 + 0.24 * i - 0.03, -0.72 + 0.24 * i + 0.03, 0.10, 0.62 - 0.05 * abs(i - 3))


def wagon(t, r):
    for s in (-1, 1):
        for x in (-1.1, 1.1):
            t.limb("dark", [(x, s * 0.72 + s * 0.06, 0.36), (x, s * 0.72 + s * 0.14, 0.36)], 0.10, 9)
            spokes(t, "rust", (x, s * 0.72 + s * 0.09, 0.36), 0.36, 5, 0.03)
        for x in (-1.35, -0.45, 0.45, 1.35):  # ribs on its sides
            t.hull("iron", [(x + u, s * (y + o), z) for u in (-0.055, 0.055) for y, z in ((0.72, 0.62), (1.08, 1.58)) for o in (-0.02, 0.05)])
            rivet(t, "iron", [(x, s * 0.88, 0.94), (x, s * 1.01, 1.28)], 0.028, (0, s, 0), 0.06)
        t.hull("bone", [(x, s * y, z) for x in (-0.28, 0.28) for y, z in ((0.89, 0.98), (1.01, 1.30), (0.87, 0.98), (0.98, 1.30))])
    for s in (-1, 1):
        t.limb("iron", [(s * 2.0, -0.28, 0.5), (s * 2.14, -0.28, 0.5)], [0.05, 0.13], 8)
        t.limb("iron", [(s * 2.0, 0.28, 0.5), (s * 2.14, 0.28, 0.5)], [0.05, 0.13], 8)
        t.box("iron", min(s * 1.68, s * 1.92), max(s * 1.68, s * 1.92), -1.08, 1.08, 1.54, 1.66)
    for i in range(12):
        rock(t, r, "coal", (r.uniform(-1.3, 1.3), r.uniform(-0.55, 0.55), 0.66), (0.42, 0.36, 0.34), r.random() * 3, 11, 0.1)
    t.hull("coal", [(x, y, z) for x in (-1.5, 1.5) for y in (-0.72, 0.72) for z in (0.62, 0.78)])


def crate(t, r):
    for s in (-1, 1):
        rivet(t, "iron", [(x, s * 0.81, z) for x in (-1.6, 1.6) for z in (0.25, 0.55, 0.85, 1.15)], 0.032, (0, s, 0), 0.03)
    for x in (-1.42, -0.02):  # doors on its front
        t.box("sail", x + 0.02, x + 1.40, -0.86, -0.79, 0.20, 1.22)
    for x in (-0.25, 0.25):
        t.limb("iron", [(x, -0.90, 0.16), (x, -0.90, 1.28)], 0.030, 6)
        t.box("iron", x - 0.10, x + 0.10, -0.93, -0.86, 0.58, 0.66)
    t.box("bone", 0.62, 1.16, -0.875, -0.85, 0.74, 1.06)
    t.hull("red", [(0.89 + u, y, 0.90 + v) for u, v in ((-0.11, -0.10), (0.11, -0.10), (0, 0.11)) for y in (-0.89, -0.86)])
    for x in (-1.6, 1.6):
        for y in (-0.72, 0.72):
            t.box("rust", x - 0.13, x + 0.13, y - 0.13, y + 0.13, 1.36, 1.46)
    t.hull("rope", [(x, y, z) for x in (0.86, 0.96) for y in (-0.85, 0.85) for z in (1.37, 1.40)])


def tank(t, r):
    for z in (0.9, 2.3):
        for k in range(16):
            a = k * math.tau / 16
            rivet(t, "brass", [(math.cos(a) * 1.33, math.sin(a) * 1.33, z)], 0.035, (math.cos(a), math.sin(a), 0))
    for k in range(8):
        a = k * math.tau / 8 + 0.2
        t.limb("steel", [(math.cos(a) * 1.27, math.sin(a) * 1.27, 0.45), (math.cos(a) * 1.27, math.sin(a) * 1.27, 2.42), (math.cos(a) * 0.83, math.sin(a) * 0.83, 2.93)], 0.045, 5)
    t.limb("brass", [(0, 0, 3.08), (0, 0, 3.24)], [0.24, 0.20], 10)
    t.ring("red", (0, 0, 3.34), 0.24, 0.035, "z", 14, 5)
    for k in range(2):
        t.limb("red", [(math.cos(k * 1.57) * 0.22 * q, math.sin(k * 1.57) * 0.22 * q, 3.34) for q in (-1, 1)], 0.022, 5)
    t.limb("iron", [(0, 0, 3.2), (0, 0, 3.36)], 0.035, 6)
    t.limb("brass", [(0.25, -1.24, 1.66), (0.25, -1.36, 1.66)], 0.24, 14)
    t.limb("bone", [(0.25, -1.35, 1.66), (0.25, -1.375, 1.66)], 0.19, 14)
    t.limb("dark", [(0.25, -1.385, 1.66), (0.35, -1.385, 1.78)], 0.016, 4)
    t.limb("brass", [(1.58, 0, 0.9), (1.74, 0, 0.9)], 0.25, 10)
    t.ring("red", (1.66, -0.30, 0.9), 0.17, 0.028, "y", 12, 5)
    t.limb("iron", [(1.66, -0.32, 0.9), (1.66, 0, 0.9)], 0.03, 5)
    for s in (-1, 1):  # a ladder
        t.limb("iron", [(-0.55 + s * 0.15, -1.30, 0.0), (-0.55 + s * 0.15, -1.30, 2.5)], 0.025, 5)
    for i in range(8):
        t.limb("iron", [(-0.70, -1.30, 0.25 + 0.3 * i), (-0.40, -1.30, 0.25 + 0.3 * i)], 0.020, 5)


def crane(t, r):
    for y in (-0.62, 0.62):  # lattice on its girders
        s = -1 if y < 0 else 1
        for i in range(14):
            x = -5.7 + 0.82 * i
            t.hull("steel", [(x + u + (0.62 if (z > 4.3) == (i % 2 == 0) else 0), y + s * d, z) for u in (-0.05, 0.05) for z in (4.21, 4.54) for d in (0.165, 0.205)])
        t.box("steel", -6.2, 6.2, y - 0.21, y + 0.21, 4.56, 4.64)
        for x in (-6.2, 6.2):
            t.box("red", x - 0.10, x + 0.10, y - 0.24, y + 0.24, 4.10, 4.68)
    for x in (-5.0, 5.0):
        for z0, z1 in ((0.55, 1.5), (1.8, 2.9), (2.9, 4.0)):
            w = lambda z: 1.3 - 0.68 * (z - 0.3) / 3.9
            for a in (-1, 1):
                t.limb("steel", [(x, a * w(z0), z0), (x, -a * w(z1), z1)], 0.045, 5)
        for y in (-1.3, 1.3):
            rivet(t, "iron", [(x + a, y - 0.52 * (1 if y < 0 else -1) * 0, 0.52) for a in (-0.38, 0.38)], 0.06, (0, 0, 1), 0.06)
    for i in range(6):  # stripes on the crab: mind your head
        x = 0.45 + 0.217 * i
        t.hull("dark" if i % 2 else "ochre", [(x + u + (0.10 if z > 4.7 else 0), y, z) for u in (0, 0.20) for y in (-0.985, -0.94) for z in (4.54, 4.96)])
    t.limb("iron", [(0.55, 0, 5.12), (1.65, 0, 5.12)], 0.20, 11)
    for i in range(5):
        t.ring("rope", (0.80 + 0.14 * i, 0, 5.12), 0.20, 0.035, "x", 12, 5)
    for x in (0.52, 1.68):
        t.hull("steel", [(x + u, y, z) for u in (-0.05, 0.05) for y, z in ((-0.3, 4.98), (0.3, 4.98), (-0.12, 5.25), (0.12, 5.25))])
    t.limb("iron", [(1.1, 0, 2.02), (1.1, 0, 1.78), (1.22, 0, 1.60), (1.12, 0, 1.44), (0.96, 0, 1.52)], [0.06, 0.07, 0.07, 0.055, 0.02], 7)
    for k in range(4):  # the cabin
        t.box("dark", -3.96, -2.44, -1.41, -0.39, 4.10, 4.18) if k == 0 else None
    t.box("blue", -3.92, -2.48, -1.37, -0.43, 3.08, 3.38)
    for x in (-3.9, -3.2, -2.5):
        t.box("steel", x - 0.05, x + 0.05, -1.45, -1.33, 3.38, 4.10)


def furnace(t, r):
    wide = lambda z: next(q0 + (q1 - q0) * (z - z0) / (z1 - z0) for (z0, q0), (z1, q1) in zip(fs.FURNACE, fs.FURNACE[1:]) if z <= z1)
    for z, n in ((0.35, 22), (2.15, 20), (3.3, 16), (4.7, 12)):
        t.limb("steel", [(0, 0, z - 0.13), (0, 0, z + 0.13)], wide(z) + 0.17, 22)
        for k in range(n):
            a = (k + 0.5) * math.tau / n
            q = wide(z) + 0.165
            rivet(t, "iron", [(math.cos(a) * q, math.sin(a) * q, z)], 0.045, (math.cos(a), math.sin(a), 0), 0.04)
    for k in range(8):
        a = k * math.tau / 8 + 0.39
        if math.sin(a) < -0.9:
            continue
        t.limb("steel", [(math.cos(a) * (wide(z) + 0.14), math.sin(a) * (wide(z) + 0.14), z) for z in (2.2, 3.1, 4.6, 5.4)], 0.08, 5)
    t.limb("bone", [(0, -2.34, 2.72), (0, -2.38, 2.72)], 0.28, 14)
    t.limb("dark", [(0, -2.39, 2.72), (-0.12, -2.39, 2.87)], 0.020, 4)
    for s in (-1, 1):
        rivet(t, "iron", [(s * 0.95, -2.5, z) for z in (0.3, 0.8, 1.3, 1.8)], 0.045, (0, -1, 0), 0.04)
        t.ring("red", (s * 2.9, -0.86, 1.52), 0.22, 0.035, "y", 13, 5)
        t.limb("iron", [(s * 2.9, -0.70, 1.52), (s * 2.9, -0.88, 1.52)], 0.04, 6)
        t.limb("gilt", [(s * 2.06, 0.22, 3.80), (s * 1.94, 0.20, 3.82)], 0.38, 11)
    rock(t, r, "slag", (1.35, -2.75, 0), (0.6, 0.5, 0.4), 1.0)
    rock(t, r, "slag", (-1.5, -2.7, 0), (0.45, 0.4, 0.32), 2.0, 12)


def hall(t, r):
    for a, b in fs.TEETH:
        for i in range(13):  # seams of the roof
            x = -4.95 + 0.825 * i
            t.hull("steel", [(x + u, y, z + o) for u in (-0.035, 0.035) for y, z in ((a + 0.42, 3.60), (b + 0.03, 2.63)) for o in (0, 0.045)])
        rivet(t, "steel", [(-5.1 + 0.85 * i, a - 0.12, 2.55) for i in range(13)], 0.045, (0, -1, 0), 0.035)
    for x in (-5.0, -3.0, -1.0, 1.0, 3.0, 5.0):
        t.box("steel", x - 0.20, x + 0.20, -2.47, -2.0, 0, 0.28)
        t.box("steel", x - 0.20, x + 0.20, -2.47, -2.0, 2.02, 2.14)
        rivet(t, "iron", [(x, -2.42, z) for z in (0.6, 1.1, 1.6)], 0.045, (0, -1, 0), 0.035)
    for x in (-3.9, 0.0, 3.9):
        t.limb("gilt", [(x - 0.06, -2.42, 2.24), (x + 0.06, -2.42, 2.24)], 0.19, 9)
    for x in (-2.6, 2.6):
        t.limb("dark", [(x, 1.0, 3.62), (x, 1.0, 3.66)], 0.34, 11)
    for x, w, top in [(-4.0 + 2.0 * i, 0.52, 2.0) for i in range(5)]:
        t.box("pale_brick", x - w - 0.10, x + w + 0.10, -2.36, -2.1, 0.28, 0.40)
    t.at(4.55, -2.62, 0)
    t.limb("wood", [(0, 0, 0), (0, 0, 0.62)], 0.24, 11)
    for z in (0.12, 0.48):
        t.limb("iron", [(0, 0, z - 0.03), (0, 0, z + 0.03)], 0.255, 11)
    t.at()


def chimney(t, r):
    wide = lambda z: 1.75 - 0.075 * z
    for z in (1.6, 4.2, 6.8, 9.0):
        t.limb("steel", [(0, 0, z - 0.14), (0, 0, z + 0.14)], wide(z) + 0.15, 20)
        for k in range(14):
            a = k * math.tau / 14
            q = wide(z) + 0.145
            rivet(t, "iron", [(math.cos(a) * q, math.sin(a) * q, z)], 0.045, (math.cos(a), math.sin(a), 0), 0.04)
    for s in (-1, 1):  # a ladder up its side
        t.limb("iron", [(-1.15 + s * 0.17, -1.55 + s * 0.13, 0.8), (-0.78 + s * 0.15, -1.06 + s * 0.11, 9.2)], 0.035, 5)
    for i in range(20):
        k = i / 19
        x, y, z = -1.15 + 0.37 * k, -1.55 + 0.49 * k, 0.9 + 8.1 * k
        t.limb("iron", [(x - 0.17, y - 0.13, z), (x + 0.17, y + 0.13, z)], 0.026, 5)
    for a, z in ((-1.9, 3.1), (-0.6, 5.6), (-2.3, 7.7)):  # plates over its cracks
        c, s = math.cos(a), math.sin(a)
        q = wide(z) + 0.06
        t.hull("rust", [(c * (q + o) - s * u, s * (q + o) + c * u, z + v) for o in (-0.1, 0.03) for u in (-0.34, 0.34) for v in (-0.30, 0.30)])
        rivet(t, "iron", [(c * (q + 0.03) - s * u, s * (q + 0.03) + c * u, z + v) for u in (-0.26, 0.26) for v in (-0.22, 0.22)], 0.04, (c, s, 0), 0.03)
    for s in (-1, 1):
        t.limb("gilt", [(1.95, -1.3, 1.2 + s * 0.5), (1.95, -1.3, 1.32 + s * 0.5)], 0.32, 10)


def portal(t, r):
    from parts import emblem
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        rivet(t, "iron", [(math.cos(a) * 2.95, -0.42, 2.0 + math.sin(a) * 2.95 * 1.06)], 0.09, (0, -1, 0), 0.06)
    for s in (-1, 1):
        t.box("gilt", min(s * 3.5, s * 4.3), max(s * 3.5, s * 4.3), -0.10, 0.0, 1.55, 2.35)
        emblem(t, "dark", (s * 3.9, -0.10, 1.95), 0.32, 0.04)
        t.box("steel", min(s * 4.35, s * 5.45), max(s * 4.35, s * 5.45), -0.22, 1.2, 0.0, 0.30)


def signal(t, r):
    for s in (-1, 1):
        t.limb("iron", [(s * 0.24, 0.13, 0.55), (s * 0.24, 0.13, 3.0)], 0.022, 5)
    for z0, z1 in ((0.9, 1.5), (2.0, 2.6)):
        t.hull("bone", [(x * w, y * w, z) for x in (-1, 1) for y in (-1, 1) for z, w in ((z0, 0.155 - 0.0176 * (z0 - 0.3) + 0.012), (z1, 0.155 - 0.0176 * (z1 - 0.3) + 0.012))])


def signal_arm(t, r):
    t.hull("bone", [(x, y, z) for x in (0.95, 1.20) for y in (-0.062, -0.045) for z in (-0.145, 0.145)])
    t.limb("brass", [(0, -0.10, 0), (0, -0.13, 0)], 0.08, 9)


def cart(t, r):
    rivet(t, "iron", [(x, y, 0.145) for x in (-0.6, 0.6) for y in (-0.3, 0.3)], 0.035, (0, 0, 1), 0.02)


def gear(t, r):
    for i in range(6):
        a = i * math.tau / 6
        t.hull("iron", [(math.cos(a) * q - math.sin(a) * u, math.sin(a) * q + math.cos(a) * u, z) for q, u in ((0.20, -0.07), (0.20, 0.07), (0.70, -0.05), (0.70, 0.05)) for z in (0.1, 0.25)])
    t.ring("iron", (0, 0, 0.2), 0.72, 0.05, "z", 20, 5)
    t.limb("rust", [(0, 0, 0.3), (0, 0, 0.33)], 0.11, 8)


def crossing(t, r):
    rivet(t, "iron", [(x, y, 0.24) for x in (-1.75, -0.25, 0.25, 1.75) for y in (-1.3, -1.0, -0.3, 0.24, 1.0, 1.3)], 0.035, (0, 0, 1), 0.02)


def rails(t, r):
    for i in range(4):
        for s in (-1, 1):
            rivet(t, "iron", [(-1.5 + i + a, s * 0.72 + b, 0.165) for a, b in ((-0.1, 0.10), (0.1, -0.10))], 0.032, (0, 0, 1), 0.035)


MORE = {"engine": engine, "wagon": wagon, "crate": crate, "tank": tank, "crane": crane, "furnace": furnace, "hall": hall, "chimney": chimney, "portal": portal, "signal": signal, "signal_arm": signal_arm, "cart": cart, "gear": gear,
        "crossing": crossing, "rails": rails}


def layers():
    """Each thing of the old sets, as (name, layer -> mesh), caught before it is baked."""
    got = {}
    real = fs.sculpt.bake
    try:
        for layer in OF:
            fs.sculpt.bake = lambda _, made, *a, layer=layer: [got.setdefault(m[0], {}).__setitem__(layer, m[1]) for m in made]
            getattr(fs, layer)()
    finally:
        fs.sculpt.bake = real
    return got


def lone(seed, flat, long):
    t, r = Thing(), random.Random(seed)
    rock(t, r, "slag", (0, 0, 0), (1.35 * long, 1.15, flat * 1.3), r.random(), 20, 0.28)
    rock(t, r, "slag", (0.66 * long, -0.30, 0), (0.55, 0.48, 0.42), r.random() * 3, 13)
    return t


def scree(seed, n):
    t, r = Thing(), random.Random(seed)
    for i in range(n):
        k = i / (n - 1)
        q = 0.95 - 0.68 * k
        rock(t, r, "slag" if i % 4 else "burnt", (r.uniform(-1.0, 1.0) * (0.5 + 0.6 * k), 0.45 - 1.25 * k, 0), (q * 1.2, q, q * 0.95), r.random() * 3, 15 if k < 0.5 else 11)
    return t


STONES = {"stone_a": lambda: lone(31, 0.75, 1.0), "stone_b": lambda: lone(32, 1.0, 1.0), "stone_c": lambda: lone(33, 0.5, 1.4), "scree_a": lambda: scree(41, 8), "scree_b": lambda: scree(42, 6), "scree_c": lambda: scree(43, 10)}

if __name__ == "__main__":
    for what in sys.argv[1:] or ("brick", "stones"):
        if what == "brick":
            got = layers()
            crisp.DEEP.update({n: -9.0 for n in got if n.startswith(("wall_", "short", "post_", "deep_", "mouth", "signal_"))})
            crisp.bake_all("brick", {n: (lambda n=n, m=m: built(n, m.get), 0) for n, m in got.items()}, PAINTS, 4096, None, True)
        else:
            crisp.bake_all("stones", {n: (f, 0) for n, f in STONES.items()}, PAINTS, 512, None, True)
