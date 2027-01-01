"""The painted foundry's walls and what stands by them: python3.13 tools/hd_map/painted/foundry_stones.py [brick|iron|brass|lit|rocks|stones|growth]
-> art3d/hd/painted_foundry/. A wall is made in layers of one name, each a set with paint of its own: brick, iron, brass and what
glows. Measures of a wall: 3 wide, its top edge at z = 0, its face at y = 0, its foot at -2.35; deep_* hang from -2 to -7.2."""
import math
import random
import sys

import brush
from brush import plain, sculpt
from sculpt import Vector, bmesh, hewn, hull, limb

sculpt.kit.target("painted_foundry")
brush.EVEN = True
BRICK = ("#946a5e", "#7c4c44", "#2c3650", "#c0937c", None, None)
IRON = ("#7f8a88", "#4d5a60", "#22304a", "#b4bfb6", None, None)
BRASS = ("#e2b562", "#b07a38", "#5a3550", "#ffe3a0", None, None)
GLOW = ("#ffc25a", "#ff9a3a", "#ff7a2a", "#ffe29a", None, None)
SLAG = ("#66737c", "#465461", "#22324a", "#94a4a6", None, None)
WALLS = ("wall_plain", "wall_window", "wall_pipe", "wall_gate")


def box(bm, x0, x1, y0, y1, z0, z1):
    hull(bm, [Vector((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)])


def courses(bm, r, x0, x1, z0, z1, y=0.10, high=0.40, long=0.78, holes=()):
    """Large bricks in rows, none quite flush, left out where a hole (x, half its width, top) is."""
    n = max(1, round((z1 - z0) / high))
    for i in range(n):
        h = (z1 - z0) / n
        z = z0 + i * h
        x = x0 - (long / 2 if i % 2 else 0)
        while x < x1 - 0.02:
            a, b = max(x, x0), min(x + long, x1)
            if b - a > 0.05 and not any(a < q + w and b > q - w and z < t for q, w, t in holes):
                hewn(bm, r, ((a + b) / 2, y + 0.16 + r.uniform(-0.035, 0.03), z + h / 2), (b - a - 0.02, 0.36, h - 0.02), 0, 0.004, 0.25, 0.04)
            x += long


FURNACE = ((0.0, 2.25), (1.9, 2.15), (3.1, 1.75), (4.6, 1.30), (5.6, 1.12))  # height, half its width


def furnace(layer):
    """It stands on its foot, its mouth towards the camera; the gutter begins at y = -2.9."""
    r = random.Random(7)
    bm = bmesh.new()
    wide = lambda z: next(q0 + (q1 - q0) * (z - z0) / (z1 - z0) for (z0, q0), (z1, q1) in zip(FURNACE, FURNACE[1:]) if z <= z1)
    if layer == "brick":
        z = 0.0
        limb(bm, [Vector((0, 0, q)) for q, _ in FURNACE], [w - 0.28 for _, w in FURNACE], 16)
        while z < 5.3:
            n, q = 14 if z < 2.9 else 10, wide(min(5.5, z + 0.22))
            for i in range(n):
                a = (i + (0.5 if int(z / 0.44) % 2 else 0)) * 6.28319 / n
                if abs(math.sin((a + 1.5708) / 2)) < 0.24 and 0.3 < z < 2.0:
                    continue
                hewn(bm, r, (math.cos(a) * (q - 0.2), math.sin(a) * (q - 0.2), z + 0.22), (0.5, 6.2 * q / n, 0.42), a, 0.004, 0.25, 0.04)
            z += 0.44
        for s in (-1, 1):
            hewn(bm, r, (s * 2.9, 0.4, 0.9), (1.5, 2.2, 1.9), 0, 0.004, 0.25, 0.03)
    elif layer == "iron":
        for z in (0.35, 2.15, 3.3, 4.7):
            q = wide(z) + 0.09
            limb(bm, [Vector((0, 0, z - 0.11)), Vector((0, 0, z + 0.11))], [q, q], 18)
        limb(bm, [Vector((0, 0, z)) for z in (5.45, 5.75, 5.9)], [1.32, 1.40, 1.15], 16)
        for s in (-1, 1):
            box(bm, s * 0.95 - 0.16, s * 0.95 + 0.16, -2.5, -1.7, 0.0, 2.1)
            box(bm, s * 2.9 - 0.85, s * 2.9 + 0.85, -0.8, 1.6, 1.82, 2.05)
        box(bm, -1.15, 1.15, -2.55, -1.7, 2.0, 2.35)
        box(bm, -0.95, 0.95, -3.1, -2.1, -0.1, 0.22)
    elif layer == "brass":
        for s in (-1, 1):
            limb(bm, [Vector((s * 2.9, 0.4, 2.0)), Vector((s * 2.9, 0.4, 3.0)), Vector((s * 2.5, 0.3, 3.75)), Vector((s * 1.25, 0.1, 3.9))], [0.30, 0.30, 0.30, 0.30], 10)
            limb(bm, [Vector((s * 2.9, 0.4, 2.3)), Vector((s * 2.9, 0.4, 2.45))], [0.42, 0.42], 10)
        limb(bm, [Vector((0, -2.0, 2.75)), Vector((0, -2.35, 2.72))], [0.36, 0.34], 14)
    else:
        hull(bm, arch(0, 0.80, 0.1, 2.0, -2.2, -1.6))
        limb(bm, [Vector((0, 0, 5.7)), Vector((0, 0, 5.86))], [1.0, 0.9], 14)
        for s in (-1, 1):
            hull(bm, [Vector((s * 2.9 + q, y, z)) for q in (-0.42, 0.42) for y in (-0.76, -0.5) for z in (0.5, 1.2)])
    return bm


TEETH = ((-2.2, 0.0), (0.0, 2.2))  # a hall's roof in two rows, glass towards the camera


def hall(layer):
    """A works' hall, 10.4 wide, its front at y = -2.2, 3.7 high."""
    r = random.Random(4)
    bm = bmesh.new()
    windows = [(-4.0 + 2.0 * i, 0.52, 2.0) for i in range(5)]
    if layer == "brick":
        box(bm, -5.0, 5.0, -1.9, 2.1, 0, 2.5)
        courses(bm, r, -5.2, 5.2, 0.0, 2.5, -2.2, 0.42, 0.95, [(x, w, t) for x, w, t in windows])
        for s in (-1, 1):
            for i in range(5):
                for k in range(6):
                    hewn(bm, r, (s * 5.02, -1.75 + 0.86 * i, 0.21 + 0.42 * k), (0.4, 0.84, 0.40), 0, 0.004, 0.25, 0.04)
    elif layer == "iron":
        for a, b in TEETH:
            hull(bm, [Vector((x, y, z)) for x in (-5.35, 5.35) for y, z in ((a + 0.35, 3.62), (b + 0.05, 2.62), (a + 0.30, 3.45), (b + 0.05, 2.42))])
            box(bm, -5.35, 5.35, a - 0.12, a + 0.14, 2.42, 2.68)
            box(bm, -5.35, 5.35, a + 0.20, a + 0.48, 3.50, 3.74)
            for i in range(7):
                x = -5.1 + 1.7 * i
                box(bm, x - 0.06, x + 0.06, a - 0.02, a + 0.30, 2.6, 3.6)
            for s in (-1, 1):
                hull(bm, [Vector((s * 5.25 + q, y, z)) for q in (-0.08, 0.08) for y, z in ((a, 2.5), (b, 2.5), (a + 0.3, 3.6))])
        for x, w, t in windows:
            box(bm, x - 0.04, x + 0.04, -2.26, -2.0, 0.4, t)
            box(bm, x - w, x + w, -2.26, -2.0, 1.0, 1.08)
        for x in (-5.0, -3.0, -1.0, 1.0, 3.0, 5.0):
            box(bm, x - 0.15, x + 0.15, -2.42, -2.0, 0, 2.5)
    elif layer == "brass":
        limb(bm, [Vector((-5.3, -2.42, 2.24)), Vector((5.3, -2.42, 2.24))], [0.13, 0.13], 9)
        for x in (-2.6, 2.6):
            limb(bm, [Vector((x, 1.0, z)) for z in (2.9, 3.5, 3.62)], [0.34, 0.34, 0.46], 12)
    else:
        for x, w, t in windows:
            hull(bm, arch(x, w, 0.4, t, -2.12, -1.9))
        for a, b in TEETH:
            hull(bm, [Vector((x, y, z)) for x in (-5.15, 5.15) for y, z in ((a, 2.62), (a + 0.25, 3.52), (a + 0.3, 2.62))])
    return bm


def chimney(layer):
    r = random.Random(6)
    bm = bmesh.new()
    wide = lambda z: 1.75 - 0.075 * z
    if layer == "brick":
        limb(bm, [Vector((0, 0, z)) for z in (0, 9.4)], [wide(0) - 0.3, wide(9.4) - 0.3], 14)
        z = 0.0
        while z < 9.2:
            n = 11
            for i in range(n):
                a = (i + 0.5 * (int(z / 0.58) % 2)) * 6.28319 / n
                hewn(bm, r, (math.cos(a) * (wide(z) - 0.2), math.sin(a) * (wide(z) - 0.2), z + 0.28), (0.48, 6.15 * wide(z) / n, 0.56), a, 0.004, 0.25, 0.04)
            z += 0.58
        hewn(bm, r, (0, 0, 0.35), (4.3, 4.3, 0.9), 0, 0.003, 0.3, 0.04)
    elif layer == "iron":
        for z in (1.6, 4.2, 6.8, 9.0):
            limb(bm, [Vector((0, 0, z - 0.12)), Vector((0, 0, z + 0.12))], [wide(z) + 0.10] * 2, 18)
        limb(bm, [Vector((0, 0, z)) for z in (9.2, 9.5, 9.8)], [1.20, 1.42, 1.34], 16)
    elif layer == "brass":
        limb(bm, [Vector((1.95, -1.3, z)) for z in (0.6, 3.0)] + [Vector((1.5, -1.0, 3.7))], [0.24, 0.24, 0.24], 10)
    else:
        limb(bm, [Vector((0, 0, 9.62)), Vector((0, 0, 9.84))], [1.05, 1.0], 14)
        hull(bm, arch(0, 0.55, 0.9, 2.3, -1.78, -1.4))
    return bm


def crane(layer):
    """A gantry 11 wide over the yard, its crab half way along."""
    r = random.Random(2)
    bm = bmesh.new()
    if layer == "brick":
        for x in (-5.0, 5.0):
            for y in (-1.3, 1.3):
                hewn(bm, r, (x, y, 0.2), (1.1, 1.0, 0.6), 0, 0.01, 0.3, 0.04)
    elif layer == "iron":
        for x in (-5.0, 5.0):
            for y in (-1, 1):
                hull(bm, [Vector((x + a * w, y * q + b * w, z)) for a in (-1, 1) for b in (-1, 1) for z, q, w in ((0.3, 1.3, 0.22), (4.2, 0.62, 0.17))])
            box(bm, x - 0.16, x + 0.16, -1.1, 1.1, 1.5, 1.8)
        for y in (-0.62, 0.62):
            box(bm, -6.2, 6.2, y - 0.17, y + 0.17, 4.15, 4.6)
        for i in range(8):
            box(bm, -5.6 + 1.6 * i - 0.1, -5.6 + 1.6 * i + 0.1, -0.7, 0.7, 4.3, 4.5)
        box(bm, 0.72, 0.82, -0.08, 0.02, 2.5, 4.2)
        box(bm, 1.38, 1.48, -0.08, 0.02, 2.5, 4.2)
    elif layer == "brass":
        box(bm, 0.45, 1.75, -0.95, 0.95, 4.5, 5.0)
        limb(bm, [Vector((1.1, 0.0, z)) for z in (2.55, 2.3, 1.95)], [0.42, 0.36, 0.10], 10)
        box(bm, -3.9, -2.5, -1.35, -0.45, 3.1, 4.1)
    else:
        box(bm, -3.75, -2.65, -1.42, -1.3, 3.45, 3.95)
    return bm


def crate(layer):
    bm = bmesh.new()
    if layer == "brick":
        box(bm, -1.6, 1.6, -0.72, 0.72, 0.06, 1.30)
        for i in range(8):
            box(bm, -1.42 + 0.4 * i, -1.22 + 0.4 * i, -0.79, 0.79, 0.14, 1.36)
    elif layer == "iron":
        for x in (-1.6, 1.6):
            for y in (-0.72, 0.72):
                box(bm, x - 0.10, x + 0.10, y - 0.10, y + 0.10, 0, 1.42)
        for y in (-0.72, 0.72):
            box(bm, -1.6, 1.6, y - 0.09, y + 0.09, 1.28, 1.42)
            box(bm, -1.6, 1.6, y - 0.09, y + 0.09, 0, 0.14)
    else:
        return None
    return bm


def wheel(bm, at, q, thick=0.16):
    """Upright, its axle along y."""
    x, y, z = at
    limb(bm, [Vector((x, y - thick / 2, z)), Vector((x, y + thick / 2, z))], [q, q], 14)
    limb(bm, [Vector((x, y - thick * 0.9, z)), Vector((x, y - thick * 0.3, z))], [q * 0.3, q * 0.3], 8)


def engine(layer):
    """An old engine, 5.6 long, standing; the plan lays it on its side."""
    bm = bmesh.new()
    if layer == "brick":
        limb(bm, [Vector((x, 0, 1.45)) for x in (-0.9, 2.5)], [0.78, 0.78], 14)
        box(bm, -2.6, -0.9, -0.95, 0.95, 0.75, 2.5)
    elif layer == "iron":
        for x in (-0.3, 0.7, 1.7, 2.55):
            limb(bm, [Vector((x - 0.07, 0, 1.45)), Vector((x + 0.07, 0, 1.45))], [0.85, 0.85], 14)
        box(bm, -2.8, 2.8, -0.85, 0.85, 0.55, 0.80)
        box(bm, -2.8, -0.7, -1.1, 1.1, 2.45, 2.68)
        limb(bm, [Vector((2.0, 0, z)) for z in (2.1, 2.85, 3.05)], [0.24, 0.26, 0.40], 10)
        for s in (-1, 1):
            for x, q in ((-1.9, 0.62), (-0.5, 0.62), (0.9, 0.62), (2.1, 0.40)):
                wheel(bm, (x, s * 0.95, q), q)
        hull(bm, [Vector((x, y, z)) for x, y, z in ((2.8, -0.9, 0.75), (2.8, 0.9, 0.75), (3.5, 0, 0.1), (2.8, -0.9, 0.1), (2.8, 0.9, 0.1))])
    elif layer == "brass":
        limb(bm, [Vector((0.6, 0, z)) for z in (2.15, 2.5, 2.7)], [0.36, 0.34, 0.08], 12)
        limb(bm, [Vector((2.58, 0, 1.45)), Vector((2.74, 0, 1.45))], [0.55, 0.42], 14)
        for s in (-1, 1):
            box(bm, -1.9, 2.0, s * 1.08 - 0.05, s * 1.08 + 0.05, 0.56, 0.72)
    else:
        return None
    return bm


def wagon(layer):
    bm = bmesh.new()
    if layer == "brick":
        for s in (-1, 1):
            hull(bm, [Vector((x, s * y, z)) for x in (-1.7, 1.7) for y, z in ((0.62, 0.6), (0.72, 0.6), (0.98, 1.6), (1.08, 1.6))])
            hull(bm, [Vector((s * x, y, z)) for y in (-0.95, 0.95) for x, z in ((1.5, 0.6), (1.6, 0.6), (1.75, 1.6), (1.85, 1.6))])
        box(bm, -1.6, 1.6, -0.7, 0.7, 0.5, 0.68)
    elif layer == "iron":
        box(bm, -2.0, 2.0, -0.5, 0.5, 0.42, 0.56)
        for s in (-1, 1):
            for x in (-1.1, 1.1):
                wheel(bm, (x, s * 0.72, 0.36), 0.36)
            box(bm, -1.9, 1.9, s * 1.05 - 0.07, s * 1.05 + 0.07, 1.52, 1.68)
    else:
        return None
    return bm


def tank(layer):
    bm = bmesh.new()
    if layer == "brick":
        limb(bm, [Vector((0, 0, 0)), Vector((0, 0, 0.45))], [1.55, 1.45], 12)
    elif layer == "iron":
        for z in (0.9, 2.3):
            limb(bm, [Vector((0, 0, z - 0.09)), Vector((0, 0, z + 0.09))], [1.33, 1.33], 18)
    elif layer == "brass":
        limb(bm, [Vector((0, 0, z)) for z in (0.4, 2.45, 2.95, 3.15)], [1.25, 1.25, 0.80, 0.15], 18)
        limb(bm, [Vector((1.2, 0, 0.9)), Vector((2.2, 0, 0.9)), Vector((2.2, 0, 0.0))], [0.17, 0.17, 0.17], 9)
    else:
        return None
    return bm


def ingots(layer):
    r = random.Random(5)
    bm = bmesh.new()
    if layer == "brick":
        box(bm, -1.5, 1.5, -0.8, 0.8, -0.1, 0.10)
    elif layer == "iron":
        for s in (-1, 1):
            box(bm, -1.6, 1.6, s * 0.85 - 0.08, s * 0.85 + 0.08, -0.05, 0.28)
    elif layer == "lit":
        for k, n in ((0, 4), (1, 3)):
            for i in range(n):
                hewn(bm, r, (-1.08 + 0.72 * i + 0.36 * k, 0, 0.27 + 0.34 * k), (0.58, 1.35, 0.32), r.gauss(0, 0.03), 0.004, 0.3, 0.07)
    else:
        return None
    return bm


def ring(bm, q, t, z, n=18, x=0.0, y=0.0):
    limb(bm, [Vector((x + math.cos(i * 6.28319 / n) * q, y + math.sin(i * 6.28319 / n) * q, z)) for i in range(n + 1)], [t] * (n + 1), 7)


def low(name, layer):
    """What lies about on the floor: nothing is higher than 0.34, for one walks over it."""
    r = random.Random(len(name) + 3)
    bm = bmesh.new()
    if name == "mould":
        if layer == "brick":
            box(bm, -1.15, 1.15, -0.62, 0.62, -0.1, 0.10)
        elif layer == "iron":
            for y in (-0.62, -0.02, 0.58):
                box(bm, -1.2, 1.2, y - 0.02, y + 0.06, -0.05, 0.26)
            for x in (-1.2, 0.0, 1.14):
                box(bm, x - 0.02, x + 0.07, -0.64, 0.64, -0.05, 0.26)
        elif layer == "lit":
            box(bm, -1.1, -0.1, -0.52, -0.1, 0.0, 0.17)
            box(bm, 0.12, 1.08, 0.08, 0.5, 0.0, 0.17)
    elif name == "slag":
        if layer in ("iron", "lit"):
            for i in range(9 if layer == "iron" else 6):
                a, q = i * 2.4 + (0.6 if layer == "lit" else 0), 0.22 + 0.085 * i
                hewn(bm, r, (math.cos(a) * q, math.sin(a) * q * 0.8, 0.07), (0.80 - 0.05 * i, 0.68 - 0.04 * i, 0.38 - 0.02 * i) if layer == "iron" else (0.66, 0.50, 0.24), a, 0.1, 0.9, 0.18)
    elif name == "coil" and layer == "iron":
        for q in (0.34, 0.56, 0.78):
            ring(bm, q, 0.125, 0.125)
    elif name == "chain" and layer == "iron":
        for i in range(11):
            x = -1.5 + 0.3 * i
            y, a = 0.45 * math.sin(x * 2.0), math.atan(0.9 * math.cos(x * 2.0))
            n = 10
            pts = [Vector((math.cos(k * 6.28319 / n) * 0.21, math.sin(k * 6.28319 / n) * 0.11, 0)) for k in range(n + 1)]
            limb(bm, [Vector((x + p.x * math.cos(a) - p.y * math.sin(a) * (i % 2), y + p.x * math.sin(a) + p.y * math.cos(a) * (i % 2), 0.13 + (0 if i % 2 else p.y))) for p in pts], [0.045] * (n + 1), 6)
    elif name == "hook" and layer == "iron":
        limb(bm, [Vector((math.cos(a) * 0.48, math.sin(a) * 0.48, 0.15)) for a in [1.9 + 0.42 * i for i in range(11)]], [0.15, 0.155, 0.16, 0.16, 0.16, 0.155, 0.15, 0.13, 0.11, 0.08, 0.03], 9)
        limb(bm, [Vector((-0.16, 0.45, 0.15)), Vector((0.05, 0.85, 0.15)), Vector((0.05, 1.2, 0.15))], [0.15, 0.13, 0.13], 9)
        ring(bm, 0.22, 0.08, 0.14, 12, 0.05, 1.38)
    elif name == "gear" and layer == "iron":
        limb(bm, [Vector((0, 0, 0)), Vector((0, 0, 0.20))], [0.78, 0.78], 20)
        for i in range(12):
            a = i * 0.5236
            hull(bm, [Vector((math.cos(a + d) * q, math.sin(a + d) * q, z)) for q, d in ((0.72, -0.12), (0.72, 0.12), (1.0, -0.075), (1.0, 0.075)) for z in (0, 0.18)])
        limb(bm, [Vector((0, 0, 0.1)), Vector((0, 0, 0.32))], [0.24, 0.22], 12)
    elif name == "bars" and layer == "iron":
        for i, (y, z) in enumerate(((-0.3, 0.08), (-0.06, 0.08), (0.18, 0.08), (-0.18, 0.23), (0.06, 0.23))):
            box(bm, -1.5 + r.uniform(-0.2, 0.2), 1.5 + r.uniform(-0.2, 0.2), y - 0.09, y + 0.09, z - 0.08, z + 0.07)
    elif name == "cart":
        if layer == "brick":
            box(bm, -0.8, 0.8, -0.5, 0.5, 0.05, 0.14)
            for y in (-0.5, 0.5):
                hull(bm, [Vector((x, y * k, z)) for x in (-0.85, 0.85) for k, z in ((0.9, 0.1), (1.04, 0.1), (1.1, 0.32), (1.24, 0.32))])
        elif layer == "iron":
            for x in (-0.5, 0.5):
                box(bm, x - 0.06, x + 0.06, -0.66, 0.66, 0.10, 0.17)
            limb(bm, [Vector((0.8, y, 0.12)) for y in (-0.35,)] + [Vector((1.7, -0.45, 0.07))], [0.05, 0.05], 6)
            limb(bm, [Vector((0.8, 0.35, 0.12)), Vector((1.7, 0.25, 0.07))], [0.05, 0.05], 6)
            ring(bm, 0.34, 0.06, 0.08, 14, -1.5, 0.3)
            box(bm, -1.82, -1.18, 0.27, 0.33, 0.04, 0.11)
            box(bm, -1.53, -1.47, -0.02, 0.62, 0.04, 0.11)
    return bm if len(bm.verts) else None


def rails(layer):
    """Four metres of track along x: heads 0.72 from the middle and 0.29 up, as the trains stand on them (view/units3d.gd, RAILS)."""
    r = random.Random(3)
    bm = bmesh.new()
    if layer == "brick":
        for i in range(4):
            hewn(bm, r, (-1.5 + i, 0, 0.06), (0.46, 2.5, 0.20), r.gauss(0, 0.02), 0.004, 0.4, 0.05)
    elif layer == "iron":
        for s in (-1, 1):
            hull(bm, [Vector((x, s * 0.72 + y, z)) for x in (-2.01, 2.01) for y, z in ((-0.13, 0.13), (0.13, 0.13), (-0.13, 0.17), (0.13, 0.17))])
            hull(bm, [Vector((x, s * 0.72 + y, z)) for x in (-2.01, 2.01) for y, z in ((-0.06, 0.14), (0.06, 0.14), (-0.06, 0.285), (0.06, 0.285))])
    else:
        return None
    return bm


def crossing(layer):
    """Boards between and beside the rails, where a way goes over the track."""
    r = random.Random(4)
    bm = bmesh.new()
    if layer != "brick":
        return None
    for y, w in ((-1.16, 0.62), (-0.30, 0.50), (0.24, 0.50), (1.16, 0.62)):
        for i in range(2):
            hewn(bm, r, (-1.0 + 2.0 * i, y, 0.10), (1.96, w, 0.28), 0, 0.004, 0.3, 0.03)
    return bm


def portal(layer):
    """The mouth of a tunnel, towards the camera; the track comes out along -y. Room for a train 4.1 high. Its vault goes back 8 m."""
    r = random.Random(8)
    bm = bmesh.new()
    round_ = lambda q, n=14: [(math.cos(math.pi * i / n) * q, 2.0 + math.sin(math.pi * i / n) * q * 1.06) for i in range(n + 1)]
    if layer == "brick":
        for i in range(11):  # the arch, stone by stone
            a0, a1, out, y0 = math.pi * (i + 0.05) / 11, math.pi * (i + 0.95) / 11, 3.35 + 0.30 * (i == 5) + 0.10 * (i % 2), -0.30 - 0.08 * (i % 2)
            hull(bm, [Vector((math.cos(a) * q, y, 2.0 + math.sin(a) * q * 1.06)) for a in (a0, a1) for q in (2.28, out) for y in (y0, 1.2)])
        for s in (-1, 1):
            for k in range(4):
                hewn(bm, r, (s * 2.78, 0.45, 0.27 + 0.54 * k), (1.08, 1.5, 0.53), 0, 0.006, 0.3, 0.04)
            courses(bm, r, min(s * 3.2, s * 4.9), max(s * 3.2, s * 4.9), 0, 3.1, 0.35, 0.44, 0.95)
            hewn(bm, r, (s * 4.9, 0.5, 1.7), (1.0, 1.3, 3.5), 0, 0.004, 0.3, 0.04)
            box(bm, min(s * 2.45, s * 2.95), max(s * 2.45, s * 2.95), 1.1, 8.2, -0.1, 2.2)
    elif layer == "iron":
        ring_ = round_(2.95)
        for (a, b), (c, d) in zip(ring_, ring_[1:]):  # the vault
            hull(bm, [Vector((x * k, y, 2.0 + (z - 2.0) * k)) for x, z in ((a, b), (c, d)) for k in (1.0, 0.93) for y in (1.1, 8.2)])
        for y in (1.5, 3.7, 5.9, 8.0):
            big = round_(3.10)
            for (a, b), (c, d) in zip(big, big[1:]):
                hull(bm, [Vector((x * k, q, 2.0 + (z - 2.0) * k)) for x, z in ((a, b), (c, d)) for k in (1.0, 0.95) for q in (y - 0.16, y + 0.16)])
        for s in (-1, 1):
            box(bm, min(s * 3.2, s * 5.4), max(s * 3.2, s * 5.4), -0.25, 1.2, 3.08, 3.32)
    elif layer == "brass":
        limb(bm, [Vector((0, -0.28, 5.25)), Vector((0, -0.62, 5.25))], [0.44, 0.40], 14)
        for s in (-1, 1):
            limb(bm, [Vector((s * 4.9, 0.45, z)) for z in (3.4, 3.55, 4.15, 4.25, 4.5)], [0.30, 0.16, 0.16, 0.34, 0.06], 10)
    else:
        limb(bm, [Vector((0, -0.55, 5.25)), Vector((0, -0.70, 5.25))], [0.33, 0.28], 14)
        for s in (-1, 1):
            limb(bm, [Vector((s * 4.9, 0.45, z)) for z in (3.56, 3.68, 4.02, 4.14)], [0.16, 0.25, 0.25, 0.16], 10)
    return bm


def signal(layer):
    """A mast by the track; its arm and lens are pieces of their own, set by the view at (0, -0.12, 3.3)."""
    r = random.Random(9)
    bm = bmesh.new()
    if layer == "brick":
        hewn(bm, r, (0, 0, 0.2), (0.8, 0.8, 0.6), 0, 0.01, 0.3, 0.04)
    elif layer == "iron":
        hull(bm, [Vector((a * w, b * w, z)) for a in (-1, 1) for b in (-1, 1) for z, w in ((0.3, 0.15), (3.7, 0.09))])
        for i in range(6):
            box(bm, -0.24, 0.24, 0.10, 0.16, 0.7 + 0.42 * i, 0.76 + 0.42 * i)
    elif layer == "brass":
        limb(bm, [Vector((0, 0, z)) for z in (3.66, 3.78, 3.92, 4.02)], [0.13, 0.16, 0.10, 0.02], 10)
    else:
        return None
    return bm


def signal_arm(layer):
    """Level, to the right of its pivot, as when nothing comes."""
    bm = bmesh.new()
    if layer == "iron":
        hull(bm, [Vector((x, y, z)) for x, h in ((-0.35, 0.10), (1.55, 0.17)) for y in (-0.05, 0.03) for z in (-h, h)])
        limb(bm, [Vector((0, -0.10, 0)), Vector((0, 0.08, 0))], [0.17, 0.17], 12)
        return bm
    return None


def signal_lens(layer):
    bm = bmesh.new()
    if layer == "lit":
        limb(bm, [Vector((-0.02, y, -0.42)) for y in (0.02, -0.20, -0.27)], [0.24, 0.24, 0.12], 14)
        return bm
    return None


def creep(seed, layer):
    """A root of the Blight along +x, 5 to 6 m long, half in the ground, with side roots and pods by it. One steps over it."""
    r = random.Random(seed)
    bm = bmesh.new()

    def root(at, turn, l, q):
        pts, a = [Vector((at.x, at.y, 0.03))], turn
        n = 9
        for k in range(1, n):
            a += r.uniform(-0.42, 0.42) - (a - turn) * 0.35
            pts.append(pts[-1] + Vector((math.cos(a), math.sin(a), 0)) * l / (n - 1))
        for k, p in enumerate(pts):
            p.z = 0.03 - 0.10 * (k / (n - 1)) ** 2 * q / 0.28
        pts[0].z = -0.32  # out of the ground
        limb(bm, pts, [max(0.03, q * (1 - k / (n - 0.6)) ** 0.8 * r.uniform(0.9, 1.1)) for k in range(n)], 9)
        return pts

    if layer != "growth":
        return None
    main = root(Vector((0, 0, 0)), 0, r.uniform(5.0, 6.0), 0.27)
    for i in range(4):
        root(main[1 + i], (1 if i % 2 else -1) * r.uniform(0.6, 1.0), r.uniform(1.3, 2.3), 0.17 - 0.02 * i)
    for i in range(r.choice((2, 3))):
        p, s, side = main[2], r.uniform(0.14, 0.21), 1 if seed % 2 else -1
        x, y = p.x + r.uniform(-0.3, 0.9), p.y + side * (0.45 + 0.28 * i)
        limb(bm, [Vector((x, y, z * s)) for z in (-0.2, 0.2, 0.8, 1.25, 1.42)], [s * k for k in (0.7, 1.0, 0.95, 0.5, 0.12)], 10)
    return bm


def growth():
    sculpt.SOFT, brush.HIGH = 2, []
    sculpt.bake("growth", [(f"creep_{n}", creep(s, "growth"), 900, plain, 0.030, True) for n, s in (("a", 2), ("b", 5), ("c", 9))], ("#a78bc0", "#77609a", "#3a2f5c", "#cdb2e6", None, None), 1024, 8, 0.05)


LOW = {"mould": (30, 170, 0, 40), "slag": (0, 260, 0, 160), "coil": (0, 420), "chain": (0, 620), "hook": (0, 420), "gear": (0, 420), "bars": (0, 130), "cart": (110, 320)}
THINGS = {"furnace": (1500, 900, 500, 160), "hall": (1300, 900, 260, 260), "chimney": (1500, 700, 160, 120), "crane": (200, 900, 240, 30), "crate": (360, 260), "engine": (420, 1300, 300), "wagon": (260, 520), "tank": (120, 160, 420), "ingots": (60, 90, 0, 420), "rails": (200, 90), "crossing": (260, 0), "portal": (1300, 900, 300, 180), "signal": (40, 260, 90), "signal_arm": (0, 110), "signal_lens": (0, 0, 0, 90)}


def things(layer, made):
    """What stands by itself, each layer of it."""
    k = ("brick", "iron", "brass", "lit").index(layer)
    for name, tris in THINGS.items():
        bm = globals()[name](layer)
        if bm:
            made.append((name, bm, tris[k], plain, 0.045 if tris[0] > 1000 else (0.022 if name.startswith(("rails", "signal")) else 0.034), True))
    for name, tris in LOW.items():
        bm = low(name, layer)
        if bm:
            made.append((name, bm, tris[k], plain, 0.022, True))


def arch(x, w, z0, z1, y0, y1, n=6):
    """A pointed window's outline, as points."""
    top = z1 - w * 1.1
    side = [(1, z0), (1, top), (0.80, top + w * 0.50), (0.42, top + w * 0.88), (0, z1)]
    return [Vector((x + s * w * q, y, z)) for q, z in side for s in (-1, 1) for y in (y0, y1)]


WINDOWS = {"wall_window": ((-0.72, 0.34, -0.42), (0.72, 0.34, -0.42)), "wall_gate": ((0.0, 0.78, -0.50),)}


def brick():
    sculpt.SOFT, brush.HIGH = 1, [-2.3, -0.9]
    made = []
    for k, name in enumerate(WALLS + ("short", "post_plain", "post_lamp", "deep_a", "deep_b", "mouth")):
        r = random.Random(k + 3)
        bm = bmesh.new()
        if name.startswith("post"):
            hewn(bm, r, (0, 0.18, -1.95), (1.12, 1.12, 0.8), 0, 0.003, 0.3, 0.04)
            hewn(bm, r, (0, 0.18, -1.0), (0.84, 0.84, 1.5), 0, 0.003, 0.3, 0.03)
        elif name == "mouth":  # where iron comes out of the wall of the chasm: y = 0 is the wall's face
            for s in (-1, 1):
                hewn(bm, r, (s * 1.55, -0.55, -4.9), (0.95, 1.5, 4.8), 0, 0.004, 0.3, 0.04)
            for i in range(7):  # its vault, stone by stone
                a = math.pi * (i + 0.5) / 7
                hewn(bm, r, (math.cos(a) * 1.5, -0.6, -2.95 + math.sin(a) * 1.15), (0.78, 1.6, 0.62), 0, 0.01, 0.3, 0.04)
        elif name.startswith("deep"):
            holes = ((0.0, 0.75, -3.4),) if name == "deep_a" else ()
            box(bm, -1.68, 1.68, 0.35, 0.72, -7.2, -2.0)
            courses(bm, r, -1.68, 1.68, -7.2, -2.0, 0.08, 0.52, 0.95, holes)
            for x in (-1.45, 1.45):
                hewn(bm, r, (x, 0.05, -4.6), (0.5, 0.55, 5.2), 0, 0.002, 0.2, 0.03)
        else:
            w = 0.5 if name == "short" else 1.5
            holes = [(x, q + 0.02, t) for x, q, t in WINDOWS.get(name, ())]
            box(bm, -w, w, 0.38, 0.85, -2.35, -0.05)
            courses(bm, r, -w, w, -1.95, -0.10, 0.06, 0.37, 0.75, holes)
            hewn(bm, r, (0, 0.12, -2.15), (w * 2.01, 0.72, 0.46), 0, 0.002, 0.2, 0.03)
        made.append((name, bm, {"short": 260, "post_plain": 200, "post_lamp": 200}.get(name, 760), plain, 0.032, True))
    things("brick", made)
    sculpt.bake("brick", made, BRICK, 2048, 8, 0.07)


def rivets(bm, at, q=0.055):
    for x, y, z in at:
        hull(bm, [Vector((x + math.cos(a * 1.047) * q, y - d, z + math.sin(a * 1.047) * q)) for a in range(6) for d in (0, 0.05)])


def iron():
    sculpt.SOFT, brush.HIGH = 1, []
    made = []
    for name in WALLS + ("short", "post_plain", "post_lamp", "deep_a", "deep_b"):
        bm = bmesh.new()
        if name.startswith("post"):
            limb(bm, [Vector((0, 0.18, z)) for z in (-0.35, -0.22, 0.10, 0.16)], [0.56, 0.60, 0.60, 0.50], 8)
            if name == "post_lamp":
                limb(bm, [Vector((0, 0.18, z)) for z in (0.1, 0.55)], [0.16, 0.12], 8)
                limb(bm, [Vector((0, 0.18, z)) for z in (1.02, 1.10, 1.28)], [0.34, 0.30, 0.05], 8)
                for a in range(4):
                    x, y = math.cos(a * 1.571 + 0.785) * 0.25, math.sin(a * 1.571 + 0.785) * 0.25
                    box(bm, x - 0.035, x + 0.035, y + 0.145, y + 0.215, 0.5, 1.08)
            else:
                limb(bm, [Vector((0, 0.18, z)) for z in (0.1, 0.34, 0.46)], [0.36, 0.30, 0.10], 8)
        elif name.startswith("deep"):
            box(bm, -1.7, 1.7, -0.22, 0.4, -2.45, -2.12)
            rivets(bm, [(x, -0.22, -2.28) for x in (-1.2, -0.4, 0.4, 1.2)], 0.075)
        else:
            w = 0.5 if name == "short" else 1.5
            box(bm, -w, w, -0.18, 0.62, -0.10, 0.10)  # the cap one sees from above: one calm broad band
            box(bm, -w, w, -0.16, 0.10, -0.30, -0.08)
            rivets(bm, [(-w + 0.25 + 0.5 * i, -0.18, 0.0) for i in range(int(w * 4))], 0.045)
            if w > 1:
                for x in (-1.42, 1.42):
                    box(bm, x - 0.13, x + 0.13, -0.13, 0.3, -2.3, -0.2)
            for x, q, t in WINDOWS.get(name, ()):
                for s in (-1, 1):  # its frame
                    box(bm, x + s * (q + 0.05) - 0.06, x + s * (q + 0.05) + 0.06, -0.06, 0.3, -1.9, t - q * 0.9)
                hull(bm, [v + Vector((0, 0, 0.12)) for v in arch(x, q + 0.1, t - q * 0.9, t, -0.06, 0.3)[2:]] + [Vector((x + s * (q + 0.1), y, t - q * 0.75)) for s in (-1, 1) for y in (-0.06, 0.3)]) if name == "wall_plain" else None
                box(bm, x - 0.035, x + 0.035, 0.04, 0.2, -1.9, t)
                for z in (-1.35,) if name == "wall_window" else (-1.5, -1.05):
                    box(bm, x - q, x + q, 0.04, 0.2, z - 0.035, z + 0.035)
        made.append((name, bm, {"short": 160, "post_lamp": 360, "post_plain": 160}.get(name, 420), plain, 0.026, True))
    things("iron", made)
    sculpt.bake("iron", made, IRON, 2048, 8, 0.05)


def brass():
    sculpt.SOFT, brush.HIGH = 2, []
    made = []
    bm = bmesh.new()  # two pipes along the wall
    for z, q in ((-0.72, 0.15), (-1.22, 0.11)):
        limb(bm, [Vector((-1.5, -0.10, z)), Vector((1.5, -0.10, z))], [q, q], 10)
        for x in (-0.75, 0.75):
            limb(bm, [Vector((x - 0.07, -0.10, z)), Vector((x + 0.07, -0.10, z))], [q + 0.07, q + 0.07], 10)
    limb(bm, [Vector((0, -0.16, -0.97)), Vector((0, -0.30, -0.97))], [0.22, 0.20], 12)
    made.append(("wall_pipe", bm, 420, plain, 0.026, True))
    bm = bmesh.new()  # a line of brass over each window
    for x, q, t in WINDOWS["wall_window"]:
        box(bm, x - q - 0.12, x + q + 0.12, -0.10, 0.2, t + 0.02, t + 0.12)
    made.append(("wall_window", bm, 90, plain, 0.026, True))
    bm = bmesh.new()
    limb(bm, [Vector((0, 0.18, z)) for z in (0.98, 1.04)], [0.37, 0.37], 8)
    limb(bm, [Vector((0, 0.18, z)) for z in (0.50, 0.58)], [0.31, 0.27], 8)
    limb(bm, [Vector((0, 0.18, z)) for z in (1.26, 1.34, 1.42)], [0.07, 0.09, 0.02], 8)
    made.append(("post_lamp", bm, 200, plain, 0.022, True))
    things("brass", made)
    sculpt.bake("brass", made, BRASS, 1024, 8, 0.05)


def lit():
    sculpt.SOFT, brush.HIGH = 1, []
    made = []
    for name, all_ in WINDOWS.items():
        bm = bmesh.new()
        for x, q, t in all_:
            hull(bm, arch(x, q + 0.02, -1.95, t, 0.20, 0.45))
        made.append((name, bm, 60, plain, 0.03, True))
    bm = bmesh.new()
    limb(bm, [Vector((0, 0.18, z)) for z in (0.56, 0.66, 0.92, 1.0)], [0.16, 0.23, 0.23, 0.16], 10)
    made.append(("post_lamp", bm, 90, plain, 0.03, True))
    bm = bmesh.new()
    hull(bm, arch(0, 0.77, -7.2, -3.4, 0.28, 0.5))
    made.append(("deep_a", bm, 60, plain, 0.04, True))
    bm = bmesh.new()  # the iron that falls out of it
    path = [Vector((0, 0.5, -2.75)), Vector((0, -0.5, -2.85)), Vector((0, -1.15, -3.3)), Vector((0, -1.45, -4.2)), Vector((0, -1.55, -5.4))]
    for p, q in zip(path, path[1:]):
        hull(bm, [o + Vector((s * w, 0, d)) for o in (p, q) for s, w in ((-1, 0.95), (1, 0.95)) for d in (0, -0.25)] + [o + Vector((0, -0.12, 0.10)) for o in (p, q)])
    made.append(("mouth", bm, 120, plain, 0.03, True))
    things("lit", made)
    sculpt.bake("lit", made, GLOW, 512, 8, 0.05)


def rocks():
    from stones import chunks
    sculpt.SOFT, brush.HIGH = 4, [0.0, 1.5]
    rough = lambda v, n: 0.03 * sculpt.noise.noise(v * 0.9) - 0.05 * max(0, 1 - abs(sculpt.noise.noise(v * 1.1 + Vector((3, 8, 1)))) * 14)
    sculpt.bake("rocks", [(f"wall_{n}", chunks(s, 3.6, h, rows, 0.7, 1.9), 560, rough, 0.06) for n, s, h, rows in (("a", 11, 3.0, (1.5, 1)), ("b", 12, 3.8, (1.6, 1.2)), ("c", 13, 2.4, (1,)), ("d", 14, 5.4, (1.9, 1.5, 1.1)))], SLAG, 2048, 8, 0.16)


def stones():
    from stones import round_stone, scree
    sculpt.SOFT, brush.HIGH = 3, []
    sculpt.bake("stones", [("stone_a", round_stone(31), 170, plain), ("stone_b", round_stone(32, 1.0), 180, plain), ("stone_c", round_stone(33, 0.5, 1.4), 170, plain),
        ("scree_a", scree(41, 8), 420, plain, 0.035), ("scree_b", scree(42, 6), 340, plain, 0.035), ("scree_c", scree(43, 10), 480, plain, 0.035)], SLAG, 1024, 8, 0.12)


for s in sys.argv[1:] or ("brick", "iron", "brass", "lit", "rocks", "stones", "growth"):
    sculpt.begin()
    globals()[s]()
