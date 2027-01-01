"""The painted foundry's walls and what stands by them: python3.13 tools/hd_map/painted/foundry_stones.py [brick|iron|brass|lit|rocks|stones]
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
BRICK = ("#8d6a72", "#744c56", "#2f2a52", "#b48a86", None, None)
IRON = ("#7c8aa6", "#4c5876", "#23264a", "#a9b8d0", None, None)
BRASS = ("#e2b562", "#b07a38", "#5a3550", "#ffe3a0", None, None)
GLOW = ("#ffc25a", "#ff9a3a", "#ff7a2a", "#ffe29a", None, None)
SLAG = ("#6f7690", "#4e5272", "#292a50", "#97a0b8", None, None)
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


def arch(x, w, z0, z1, y0, y1, n=6):
    """A pointed window's outline, as points."""
    top = z1 - w * 1.1
    side = [(1, z0), (1, top), (0.80, top + w * 0.50), (0.42, top + w * 0.88), (0, z1)]
    return [Vector((x + s * w * q, y, z)) for q, z in side for s in (-1, 1) for y in (y0, y1)]


WINDOWS = {"wall_window": ((-0.72, 0.34, -0.42), (0.72, 0.34, -0.42)), "wall_gate": ((0.0, 0.78, -0.50),)}


def brick():
    sculpt.SOFT, brush.HIGH = 1, [-2.3, -0.9]
    made = []
    for k, name in enumerate(WALLS + ("short", "post_plain", "post_lamp", "deep_a", "deep_b")):
        r = random.Random(k + 3)
        bm = bmesh.new()
        if name.startswith("post"):
            hewn(bm, r, (0, 0.18, -1.95), (1.12, 1.12, 0.8), 0, 0.003, 0.3, 0.04)
            hewn(bm, r, (0, 0.18, -1.0), (0.84, 0.84, 1.5), 0, 0.003, 0.3, 0.03)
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
    made.append(("furnace", furnace("brick"), 1500, plain, 0.045, True))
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
    made.append(("furnace", furnace("iron"), 900, plain, 0.035, True))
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
    made.append(("furnace", furnace("brass"), 500, plain, 0.035, True))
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
    made.append(("furnace", furnace("lit"), 160, plain, 0.035, True))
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


for s in sys.argv[1:] or ("brick", "iron", "brass", "lit", "rocks", "stones"):
    sculpt.begin()
    globals()[s]()
