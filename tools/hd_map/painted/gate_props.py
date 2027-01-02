"""What people live in at the last gate: python3.13 tools/hd_map/painted/gate_props.py [things|lit] -> art3d/hd/painted_gate/things.*, lit.*
and gate_props.json, how large each is. Houses of the village and the town, a chapel, a windmill, what stands on a market; of each house
what is left of it when it has burnt (`<name>_ruin`, the same foot). `lit` has by the same names what shines in them after dark.
Shapes: parts.py; paints as the moor's. A front looks at the camera (-y)."""
import math
import sys

import crisp
import moor_props as M
from moor_props import PAINTS, box, shingled, start
from parts import ball, barrel, belt, board, emblem, plant, rock, sack, turned, wheel
from sculpt import Matrix, kit

kit.target("painted_gate")
PAINTS = M.PAINTS
PAINTS.update({"tile": ("#c07a58", "#93543f", "#4a3044", "#e2a47e"), "tile_b": ("#ab6a4e", "#824a3b", "#43304a", "#d2946f"), "plaster": ("#e4d6b4", "#bda98a", "#6a6070", "#f4e9ca"),
               "plaster_b": ("#d3c19a", "#a89274", "#5e5468", "#ead9b2"), "char": ("#47404a", "#2f2a38", "#191a28", "#6b6068"), "glow": ("#ffd27a", "#f0a040", "#b06028", "#fff0b8"),
               "thatch": ("#c4aa70", "#967d50", "#4f4450", "#e6cd90"), "thatch_b": ("#b9a068", "#8b754b", "#494252", "#d2bb80"), "crop": ("#c9b050", "#94833c", "#46503f", "#ecd984"), "soil": ("#a5875c", "#7f6646", "#4c4044", "#c4a678"), "green": ("#7fa850", "#527d48", "#2b4c4c", "#abca72")})
M.Thing.skins = list(PAINTS)
crisp.GRAIN.update({"soil": -0.5, "tile": -0.6, "tile_b": -0.6, "plaster": -0.7, "plaster_b": -0.7, "char": 0.8, "thatch": 1.0, "thatch_b": 1.0, "crop": 0.5, "green": -0.5})
crisp.MOSSY.update({"thatch": 0.35, "thatch_b": 0.5, "tile": 0.15, "tile_b": 0.3})


def roof(t, r, x0, x1, half, low, high, rows, n, paints, sag=0.0, thick=0.07, gap=lambda k, i, s: False):
    """A roof along x: rows of tiles, each its own, wide at their lower edge. paints: one of them at random."""
    out = half / rows
    for s in (-1, 1):
        for k in range(rows):
            for i in range(n + (k % 2)):
                a = max(0.0, (i - 0.5 * (k % 2)) / n)
                b = min(1.0, (i + 1 - 0.5 * (k % 2)) / n)
                if b - a < 0.02 or gap(k, i, s):
                    continue
                q0, q1 = k / rows, (k + 1.22) / rows + r.uniform(-0.02, 0.03)
                up = lambda q, u: high - (high - low) * q - sag * math.sin(u * math.pi) * (1 - 0.5 * q)
                xa, xb = x0 + (x1 - x0) * a + 0.010, x0 + (x1 - x0) * b - 0.010
                lift = r.uniform(0, 0.025)
                t.hull(r.choice(paints), [(x, s * half * q, up(q, u) + o) for x, u in ((xa, a), (xb, b)) for q, o in ((q0, 0.0), (q0, thick * 0.6), (q1, lift + 0.01), (q1, lift + thick + 0.02))])


def thatched(t, r, x0, x1, half, low, high, paints=("thatch", "thatch", "thatch", "thatch_b")):
    """Thick straw in three layers, torn along their edges, a laid ridge with crossed rods."""
    up = lambda q: high - (high - low) * (q ** 1.12)
    for s in (-1, 1):
        for k in range(3):
            n = 15 + 2 * k
            for i in range(n):  # sheaves side by side, round at their ends
                m, w = x0 + (x1 - x0) * (i + 0.5) / n, (x1 - x0) / n * 0.62
                q0, q1 = k / 3.0, (k + 1.10) / 3.0 + r.uniform(-0.03, 0.06)
                round_ = 0.12 * (abs(2 * (i + 0.5) / n - 1) ** 4)
                h = 0.15 + 0.02 * k + r.uniform(-0.01, 0.025)
                d = r.uniform(-0.05, 0.05)
                t.hull(r.choice(paints), [(m + d * (q - q0) * 3 + u * w, s * half * q, up(q) - round_ + o) for u, q, o in ((-1, q0, 0), (1, q0, 0), (-0.8, q0, h), (0.8, q0, h), (-1, q1 - 0.07, 0.02), (1, q1 - 0.07, 0.02), (-0.7, q1 - 0.08, h + 0.02), (0.7, q1 - 0.08, h + 0.02), (-0.45, q1, 0.0), (0.45, q1, 0.0), (-0.3, q1 - 0.01, h * 0.7), (0.3, q1 - 0.01, h * 0.7))])
    n = 7
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n - 0.02, x0 + (x1 - x0) * (i + 1) / n + 0.02
        t.hull("thatch_b" if i % 2 else "straw", [(x, y, high + z) for x in (a, b) for y, z in ((-0.46, -0.20), (-0.44, 0.0), (0, 0.27), (0.44, 0.0), (0.46, -0.20), (0, 0.02))])
    for s in (-1, 1):
        t.limb("bark", [(x0, s * 0.34, high + 0.10), (x1, s * 0.34, high + 0.10)], 0.028, 5)
        for i in range(8):
            x = x0 + (x1 - x0) * (i + 0.5) / 8
            d = 0.15 if i % 2 else -0.15
            t.limb("bark", [(x - d, s * 0.16, high + 0.215), (x + d, s * 0.42, high + 0.04)], 0.022, 4)


def window(t, x, z, w=0.50, h=0.62, y=0.0, shut=None, box_=False):
    """In a front at y; shut: the paint of its shutters."""
    t.box("dark", x - w / 2, x + w / 2, y - 0.03, y + 0.04, z, z + h)
    for a, b, c, d in ((-w / 2 - 0.05, -w / 2 + 0.02, 0, h), (w / 2 - 0.02, w / 2 + 0.05, 0, h), (-w / 2 - 0.07, w / 2 + 0.07, h - 0.01, h + 0.08), (-w / 2 - 0.09, w / 2 + 0.09, -0.08, 0.01), (-0.02, 0.02, 0, h), (-w / 2, w / 2, h / 2 - 0.02, h / 2 + 0.02)):
        t.box("wood", x + a, x + b, y - 0.075, y, z + c, z + d)
    if shut:
        for s in (-1, 1):
            t.hull(shut, [(x + s * u, y - v, z + k) for u, v in ((w / 2 + 0.05, 0.03), (w / 2 + 0.05, 0.07), (w / 2 + 0.33, 0.10), (w / 2 + 0.33, 0.14)) for k in (-0.01, h + 0.01)])
    if box_:
        t.box("old", x - w / 2 - 0.08, x + w / 2 + 0.08, y - 0.26, y - 0.06, z - 0.22, z - 0.05)
        for i in range(5):
            ball(t, ("leaf", "bloom", "leaf", "apple", "leaf")[i], (x - w / 2 + w * i / 4, y - 0.17, z + 0.01), 0.085, 0.9, 7)


def door(t, x, y=0.0, w=0.66, h=1.34, paint="teal", step_=True):
    t.box("dark", x - w / 2, x + w / 2, y - 0.02, y + 0.03, 0.05, h)
    for i in range(4):
        t.box(paint, x - w / 2 + w * i / 4 + 0.006, x - w / 2 + w * (i + 1) / 4 - 0.006, y - 0.06, y, 0.06, h)
    for z in (0.34, 1.02):
        t.box("iron", x - w / 2, x + w * 0.28, y - 0.085, y - 0.05, z, z + 0.06)
    ball(t, "copper", (x + w * 0.32, y - 0.10, h * 0.5), 0.045, 1.0, 7)
    for s in (-1, 1):
        t.box("bark", x + s * (w / 2 + 0.06) - 0.065, x + s * (w / 2 + 0.06) + 0.065, y - 0.10, y + 0.02, 0, h + 0.05)
    t.box("bark", x - w / 2 - 0.17, x + w / 2 + 0.17, y - 0.12, y + 0.02, h, h + 0.14)
    if step_:
        t.box("stone", x - w / 2 - 0.16, x + w / 2 + 0.16, y - 0.48, y - 0.04, 0, 0.10)


def framed(t, r, w, d, z0, z1, paint="plaster", posts=4, cross=True):
    """Walls of plaster between timbers, w wide and d deep."""
    t.box(paint, -w / 2, w / 2, -d / 2, d / 2, z0, z1)
    q = 0.075
    for s in (-1, 1):
        for i in range(posts + 1):
            x = -w / 2 + w * i / posts
            t.box("bark", x - q, x + q, min(s * (d / 2 - 0.02), s * (d / 2 + 0.05)), max(s * (d / 2 - 0.02), s * (d / 2 + 0.05)), z0, z1)
        for z in (z0 + 0.06, z1 - 0.07):
            t.box("bark", -w / 2 - 0.05, w / 2 + 0.05, min(s * (d / 2 - 0.02), s * (d / 2 + 0.06)), max(s * (d / 2 - 0.02), s * (d / 2 + 0.06)), z - q, z + q)
            t.box("bark", min(s * (w / 2 - 0.02), s * (w / 2 + 0.06)), max(s * (w / 2 - 0.02), s * (w / 2 + 0.06)), -d / 2, d / 2, z - q, z + q)
        for y in (-d / 2, -d / 6, d / 6, d / 2):
            t.box("bark", min(s * (w / 2 - 0.02), s * (w / 2 + 0.05)), max(s * (w / 2 - 0.02), s * (w / 2 + 0.05)), y - q, y + q, z0, z1)
        if cross:
            for k in (0, posts - 1):
                x = -w / 2 + w * k / posts
                e = w / posts
                a, b = ((x, z0 + 0.1), (x + e, z1 - 0.1)) if k == 0 else ((x, z1 - 0.1), (x + e, z0 + 0.1))
                t.limb("bark", [(a[0], s * (d / 2 + 0.01), a[1]), (b[0], s * (d / 2 + 0.01), b[1])], 0.06, 4)


def gable(t, w, d, z, high, paint="plaster", planks=False):
    """The two triangles under a roof along x."""
    for s in (-1, 1):
        t.hull(paint, [(s * w / 2 + o, y, h) for o in (-0.05 * s, 0.0) for y, h in ((-d / 2, z), (d / 2, z), (0, high))])
        t.limb("bark", [(s * (w / 2 + 0.02), 0, z), (s * (w / 2 + 0.02), 0, high - 0.05)], 0.06, 4)
        for y in (-1, 1):
            t.limb("bark", [(s * (w / 2 + 0.02), y * d * 0.25, z), (s * (w / 2 + 0.02), 0, z + (high - z) * 0.5)], 0.05, 4)


def footing(t, r, w, d, h=0.34):
    """A course of stones the house stands on."""
    for s in (-1, 1):
        n = max(3, round(w / 0.72))
        for i in range(n):
            t.hewn("stone" if r.random() > 0.25 else "slate", r, (-w / 2 + w * (i + 0.5) / n, s * d / 2, h / 2), (w / n - 0.015, 0.24, h + r.uniform(-0.03, 0.05)), 0, 0.01, 0.25, 0.04)
        n = max(3, round(d / 0.72))
        for i in range(n):
            t.hewn("stone" if r.random() > 0.25 else "slate", r, (s * w / 2, -d / 2 + d * (i + 0.5) / n, h / 2), (0.24, d / n - 0.015, h + r.uniform(-0.03, 0.05)), 0, 0.01, 0.25, 0.04)


def chimney(t, r, x, y, z0, z1, s=0.30, pot=True):
    z = z0
    k = 0
    while z < z1:
        for i in range(4):
            a = i * math.pi / 2 + 0.785 * 0
            c, e = round(math.cos(a)), round(math.sin(a))
            t.hewn("stone" if r.random() > 0.3 else "slate", r, (x + c * s * 0.5 + (0.06 if k % 2 else -0.06) * abs(e), y + e * s * 0.5, z + 0.13), (s if c else s * 1.15, s * 1.15 if c else s, 0.25), 0, 0.01, 0.25, 0.04)
        z += 0.25
        k += 1
    t.box("slate", x - s - 0.02, x + s + 0.02, y - s - 0.02, y + s + 0.02, z, z + 0.09)
    t.box("dark", x - s * 0.5, x + s * 0.5, y - s * 0.5, y + s * 0.5, z + 0.08, z + 0.10)
    if pot:
        turned(t, "clay", ((0, 0.16), (0.10, 0.13), (0.30, 0.12), (0.36, 0.16)), x, y, z + 0.09, 9)


def cottage():
    """Thatch down to the eyebrows over white walls; herbs by the door, wood stacked at its side."""
    t, r = start(201)
    w, d = 4.1, 2.9
    footing(t, r, w, d)
    framed(t, r, w, d, 0.28, 1.62)
    gable(t, w, d, 1.58, 3.25)
    thatched(t, r, -w / 2 - 0.42, w / 2 + 0.42, d / 2 + 0.52, 1.30, 3.28)
    f = -d / 2 - 0.045
    door(t, -0.52, f, 0.66, 1.34, "teal")
    window(t, 0.55, 0.72, y=f, shut="teal", box_=True)
    window(t, 1.50, 0.72, 0.42, y=f)
    chimney(t, r, 1.25, 0.55, 2.3, 3.75)
    for k in range(3):  # wood against its side
        for i in range(5 - k):
            t.limb("bark", [(-w / 2 - 0.62, -0.62 + 0.27 * i + 0.13 * k, 0.15 + 0.23 * k), (-w / 2 - 0.12, -0.62 + 0.27 * i + 0.13 * k, 0.15 + 0.23 * k)], 0.125, 7)
            t.limb("pale", [(-w / 2 - 0.635, -0.62 + 0.27 * i + 0.13 * k, 0.15 + 0.23 * k), (-w / 2 - 0.62, -0.62 + 0.27 * i + 0.13 * k, 0.15 + 0.23 * k)], 0.095, 7)
    barrel(t, "old", "iron", 2.28, -1.25, 0.70, 0.28, 10, None)
    for x, y in ((-1.6, -1.72), (1.05, -1.75), (2.45, 0.6), (0.1, -1.72)):
        plant(t, r, "leaf", x, y, 1.5, 8)
    return t


def cottage_b():
    """Of stone to the eaves, its roof old shingles that sag, a lean-to at the side with a cart's wheel against it."""
    t, r = start(202)
    w, d = 3.9, 3.0
    for k in range(4):
        z = 0.44 * k
        for s in (-1, 1):
            for i in range(6 + k % 2):
                a, b = max(0, (i - 0.5 * (k % 2)) / 6), min(1, (i + 1 - 0.5 * (k % 2)) / 6)
                t.hewn("stone" if r.random() > 0.25 else "slate", r, (-w / 2 + w * (a + b) / 2, s * d / 2, z + 0.22), (w * (b - a) - 0.015, 0.34, 0.43), 0, 0.01, 0.25, 0.04)
            for i in range(4):
                t.hewn("stone" if r.random() > 0.25 else "slate", r, (s * w / 2, -d / 2 + d * (i + 0.5) / 4, z + 0.22), (0.34, d / 4 - 0.015, 0.43), 0, 0.01, 0.25, 0.04)
    t.box("dark", -w / 2 + 0.1, w / 2 - 0.1, -d / 2 + 0.1, d / 2 - 0.1, 0, 1.7)
    gable(t, w + 0.1, d, 1.70, 3.15, "old")
    roof(t, r, -w / 2 - 0.35, w / 2 + 0.35, d / 2 + 0.45, 1.52, 3.28, 6, 9, ("old", "old", "old", "old", "slate", "bark"), 0.14)
    t.limb("bark", [(-w / 2 - 0.42, 0, 3.33), (0, 0, 3.22), (w / 2 + 0.42, 0, 3.33)], 0.085, 7)
    f = -d / 2 - 0.20
    door(t, 0.78, f, 0.68, 1.36, "rust")
    window(t, -0.35, 0.72, y=f, shut="rust", box_=True)
    window(t, -1.32, 0.74, 0.40, 0.5, y=f)
    chimney(t, r, -1.25, 0.5, 2.1, 3.7)
    for y in (-0.9, 0.9):  # the lean-to
        t.limb("bark", [(w / 2 + 1.05, y, 0), (w / 2 + 1.05, y, 1.05)], 0.07, 6)
    for i in range(6):
        y = -1.15 + 0.40 * i
        t.hull(("old", "pale", "old")[i % 3], [(x, v, z + o) for x, z in ((w / 2 + 0.05, 1.62), (w / 2 + 1.30, 1.02)) for v in (y, y + 0.385) for o in (0, 0.06)])
    wheel(t, (w / 2 + 0.55, -1.02, 0.46), 0.46, "wood", "iron", "y", (), 7, 14)
    sack(t, r, "canvas", "rope", w / 2 + 0.62, 0.15, 0.85)
    sack(t, r, "canvas", "rope", w / 2 + 0.66, 0.72, 0.75)
    for x, y in ((-1.8, -1.95), (0.15, -1.9), (1.5, -1.95)):
        plant(t, r, "leaf", x, y, 1.5, 8)
    return t


def town(seed, w, d, tiles, wall, shutters, doors, shop=False):
    """A house of the town: stone below, an upper floor that stands out over it, tiles."""
    t, r = start(seed)
    for s in (-1, 1):
        for k in range(3):
            n = round(w / 0.62)
            for i in range(n + k % 2):
                a, b = max(0, (i - 0.5 * (k % 2)) / n), min(1, (i + 1 - 0.5 * (k % 2)) / n)
                t.hewn("stone" if r.random() > 0.25 else "slate", r, (-w / 2 + w * (a + b) / 2, s * d / 2, 0.24 + 0.47 * k), (w * (b - a) - 0.015, 0.30, 0.46), 0, 0.008, 0.25, 0.035)
            for i in range(4):
                t.hewn("stone" if r.random() > 0.25 else "slate", r, (s * w / 2, -d / 2 + d * (i + 0.5) / 4, 0.24 + 0.47 * k), (0.30, d / 4 - 0.015, 0.46), 0, 0.008, 0.25, 0.035)
    t.box("dark", -w / 2 + 0.1, w / 2 - 0.1, -d / 2 + 0.1, d / 2 - 0.1, 0, 1.4)
    for i in range(7):  # the ends of its beams
        x = -w / 2 + 0.1 + (w - 0.2) * i / 6
        t.box("bark", x - 0.07, x + 0.07, -d / 2 - 0.36, -d / 2, 1.28, 1.44)
    framed(t, r, w + 0.30, d + 0.42, 1.42, 2.62, wall, 5)
    gable(t, w + 0.30, d + 0.42, 2.60, 4.05, wall)
    roof(t, r, -w / 2 - 0.45, w / 2 + 0.45, d / 2 + 0.55, 2.42, 4.20, 7, 10, tiles, 0.05)
    for i in range(9):
        x = -w / 2 - 0.45 + (w + 0.9) * i / 9
        t.hull(tiles[0], [(u, y, 4.20 + z) for u in (x + 0.01, x + (w + 0.9) / 9 + 0.03) for y, z in ((-0.13, -0.02), (-0.09, 0.09), (0.09, 0.09), (0.13, -0.02))])
    f, g = -d / 2 - 0.17, -d / 2 - 0.27
    door(t, -w * 0.26 if shop else 0.0, f, 0.70, 1.22, doors)
    window(t, w * 0.30, 0.52, 0.56, 0.56, f, shutters if not shop else None)
    if not shop:
        window(t, -w * 0.32, 0.52, 0.50, 0.56, f, None)
    for i, x in enumerate((-w * 0.33, 0.0, w * 0.33)):
        window(t, x, 1.72, 0.46, 0.60, g, shutters if i != 1 else None, i == 1)
    chimney(t, r, (-1 if seed % 2 else 1) * w * 0.30, 0.45, 3.1, 4.75)
    # a dormer on the front
    x = (1 if seed % 2 else -1) * w * 0.18
    t.box(wall, x - 0.36, x + 0.36, -d / 2 * 0.72, -0.4, 2.9, 3.52)
    t.box("dark", x - 0.18, x + 0.18, -d / 2 * 0.72 - 0.02, -d / 2 * 0.72 + 0.02, 3.02, 3.42)
    for a, b, c, e in ((-0.22, -0.16, 2.98, 3.46), (0.16, 0.22, 2.98, 3.46), (-0.24, 0.24, 2.94, 3.01), (-0.24, 0.24, 3.42, 3.49)):
        t.box("bark", x + a, x + b, -d / 2 * 0.72 - 0.05, -d / 2 * 0.72, c, e)
    for s in (-1, 1):
        for i in range(3):
            y = -d / 2 * 0.72 - 0.16 + 0.42 * i
            t.hull(tiles[i % len(tiles)], [(x + s * u, v, z + o) for v in (y, y + 0.44) for u, z in ((0.0, 3.92), (0.52, 3.46)) for o in (0, 0.07)])
    if shop:  # a counter under striped cloth, a sign over the street
        for i in range(8):
            a = -0.25 + 0.235 * i
            t.hull("canvas" if i % 2 else shutters, [(u, v, z + o) for u in (a, a + 0.232) for v, z in ((f - 0.02, 1.36), (f - 0.92, 0.98)) for o in (0, 0.035)])
        for u in (-0.20, 1.58):
            t.limb("wood", [(u, f - 0.86, 0), (u, f - 0.86, 1.0)], 0.035, 5)
        t.box("wood", -0.1, 1.5, f - 0.62, f - 0.12, 0.42, 0.50)
        for i in range(6):
            ball(t, ("apple", "bread", "pumpkin")[i % 3], (0.05 + 0.27 * i, f - 0.38 - 0.08 * (i % 2), 0.57), 0.10, 0.8, 8)
        t.limb("iron", [(-w * 0.48, g, 2.35), (-w * 0.48, g - 0.62, 2.35)], 0.025, 5)
        t.box("old", -w * 0.48 - 0.03, -w * 0.48 + 0.03, g - 0.58, g - 0.12, 1.86, 2.28)
    for x, y in ((-w / 2, -d / 2 - 0.3), (w / 2 + 0.1, 0.3)):
        plant(t, r, "leaf", x, y, 1.3, 7)
    return t


def town_a():
    return town(203, 4.0, 3.2, ("tile", "tile", "tile_b"), "plaster", "teal", "wood")


def town_b():
    return town(204, 4.3, 3.0, ("slate", "slate", "old"), "plaster_b", "rust", "teal", True)


def town_c():
    return town(205, 3.7, 3.4, ("tile_b", "tile", "tile_b", "rust"), "plaster", "glaze", "rust")


def barn():
    """Boards, a great door half open, hay under its roof."""
    t, r = start(206)
    w, d = 4.6, 3.6
    footing(t, r, w, d, 0.28)
    t.box("dark", -w / 2 + 0.12, w / 2 - 0.12, -d / 2 + 0.12, d / 2 - 0.12, 0, 1.9)
    for s in (-1, 1):
        for i in range(18):
            x = -w / 2 + w * i / 18
            if s < 0 and -0.95 < x + 0.12 < 0.95:
                continue
            t.box("rust" if r.random() > 0.18 else "old", x + 0.006, x + w / 18 - 0.006, min(s * d / 2, s * (d / 2 - 0.07)), max(s * d / 2, s * (d / 2 - 0.07)), 0.22, 1.98 + r.uniform(-0.04, 0.02))
        for i in range(13):
            y = -d / 2 + d * i / 13
            t.box("rust" if r.random() > 0.18 else "old", min(s * w / 2, s * (w / 2 - 0.07)), max(s * w / 2, s * (w / 2 - 0.07)), y + 0.006, y + d / 13 - 0.006, 0.22, 2.0 + 1.55 * (1 - abs((y + d / 26) / (d / 2))))
        for x in (-w / 2, w / 2):
            t.box("canvas", x - 0.08, x + 0.08, s * d / 2 - 0.08, s * d / 2 + 0.08, 0.1, 2.05)
    for s in (-1, 1):
        t.box("canvas", s * 0.98 - 0.07, s * 0.98 + 0.07, -d / 2 - 0.05, -d / 2 + 0.06, 0, 1.9)
    t.box("canvas", -1.08, 1.08, -d / 2 - 0.06, -d / 2 + 0.06, 1.82, 1.97)
    for hinge, turn in ((-0.92, 205), (0.92, -14)):  # its doors
        t.at(hinge, -d / 2 - 0.05, 0, turn if hinge < 0 else 180 + turn)
        for i in range(4):
            t.box("rust", 0.22 * i + 0.006, 0.22 * i + 0.214, -0.03, 0.03, 0.06, 1.78)
        for z in (0.16, 1.58):
            t.box("canvas", 0, 0.88, -0.055, 0.055, z, z + 0.12)
        t.limb("canvas", [(0.05, -0.04, 0.24), (0.83, -0.04, 1.60)], 0.045, 4)
        t.at()
    for i in range(7):
        ball(t, "straw", (-0.55 + 0.19 * i, -d / 2 + 0.25, 0.30 + 0.16 * (i % 3)), 0.33, 0.8, 8)
    roof(t, r, -w / 2 - 0.35, w / 2 + 0.35, d / 2 + 0.42, 1.86, 3.78, 6, 11, ("bark", "bark", "bark", "old", "bark", "wood"), 0.10)
    t.limb("bark", [(-w / 2 - 0.40, 0, 3.84), (w / 2 + 0.40, 0, 3.84)], 0.09, 7)
    for x, y in ((-2.3, -2.0), (1.6, -2.0), (2.5, 0.8)):
        plant(t, r, "leaf", x, y, 1.6, 8)
    return t


def chapel():
    """Of pale stone with a slate roof, its gable and door to the camera, a small belfry with a copper bell, a wheel window."""
    t, r = start(207)
    w, d = 4.4, 6.2  # along y
    m = lambda s, h: [(s * (w / 2), h)]
    for k in range(6):
        z = 0.46 * k
        n = 9
        for s in (-1, 1):
            for i in range(n + k % 2):
                a, b = max(0, (i - 0.5 * (k % 2)) / n), min(1, (i + 1 - 0.5 * (k % 2)) / n)
                y = -d / 2 + d * (a + b) / 2
                if 1 <= k <= 4 and any(abs(y - q) < 0.34 for q in (-1.9, 0.0, 1.9)):
                    continue
                t.hewn("stone" if r.random() > 0.2 else "bone", r, (s * w / 2, y, z + 0.23), (0.40, d * (b - a) - 0.015, 0.45), 0, 0.006, 0.25, 0.03)
    for s in (-1, 1):
        for y in (-1.9, 0.0, 1.9):
            t.box("glaze", min(s * (w / 2 - 0.05), s * (w / 2 + 0.06)), max(s * (w / 2 - 0.05), s * (w / 2 + 0.06)), y - 0.30, y + 0.30, 0.5, 2.25)
            t.box("slate", min(s * (w / 2), s * (w / 2 + 0.24)), max(s * (w / 2), s * (w / 2 + 0.24)), y - 0.36, y + 0.36, 0.40, 0.52)
            t.limb("slate", [(s * (w / 2 + 0.07), y, 0.5), (s * (w / 2 + 0.07), y, 2.25)], 0.03, 4)
        for y in (-0.95, 0.95, -d / 2 + 0.1, d / 2 - 0.1):  # buttresses
            t.hull("stone", [(s * (w / 2 + u), y + v, z) for v in (-0.20, 0.20) for u, z in ((0, 0), (0.55, 0), (0.50, 1.2), (0.12, 2.1), (0, 2.1))])
    t.box("dark", -w / 2 + 0.2, w / 2 - 0.2, -d / 2 + 0.25, d / 2 - 0.2, 0, 2.7)
    for y, front in ((-d / 2, True), (d / 2, False)):
        for k in range(12):
            z = 0.46 * k
            half = w / 2 + 0.1 if z < 2.7 else (w / 2 + 0.1) * (1 - (z - 2.7) / 2.9)
            if half < 0.25:
                break
            n = max(1, round(half * 2 / 0.72))
            for i in range(n + k % 2):
                a, b = max(0, (i - 0.5 * (k % 2)) / n), min(1, (i + 1 - 0.5 * (k % 2)) / n)
                x = -half + 2 * half * (a + b) / 2
                if front and ((z < 1.9 and abs(x) < 0.66) or (abs(z + 0.23 - 3.05) < 0.55 and abs(x) < 0.55)):
                    continue
                t.hewn("stone" if r.random() > 0.2 else "bone", r, (x, y, z + 0.23), (2 * half * (b - a) - 0.015, 0.42, 0.45), 0, 0.006, 0.25, 0.03)
    f = -d / 2 - 0.10
    door(t, 0, f, 1.10, 1.72, "rust")
    for i in range(7):  # an arch over it
        a, b = i * math.pi / 7, (i + 0.95) * math.pi / 7
        t.hull("slate", [(math.cos(q) * k, y, 1.62 + math.sin(q) * k * 0.72) for q in (a, b) for k in (0.70, 0.98) for y in (f - 0.16, f + 0.15)])
    t.limb("glaze", [(0, f - 0.03, 3.05), (0, f + 0.05, 3.05)], 0.52, 16)
    emblem(t, "slate", (0, f - 0.04, 3.05), 0.56, 0.06)
    t.m = Matrix.Rotation(math.radians(90), 4, "Z")
    roof(t, r, -d / 2 - 0.28, d / 2 + 0.28, w / 2 + 0.42, 2.52, 5.05, 8, 13, ("slate", "slate", "slate", "iron"), 0.0)
    t.limb("copper", [(-d / 2 - 0.3, 0, 5.12), (d / 2 + 0.3, 0, 5.12)], 0.08, 7)
    t.at()
    y0 = -d / 2 + 0.75  # the belfry sits astride the ridge
    for sx in (-1, 1):
        for sy in (-1, 1):
            t.box("bark", sx * 0.48 - 0.07, sx * 0.48 + 0.07, y0 + sy * 0.48 - 0.07, y0 + sy * 0.48 + 0.07, 4.4, 6.0)
    t.box("old", -0.58, 0.58, y0 - 0.58, y0 + 0.58, 4.45, 5.0)
    turned(t, "copper", ((0, 0.34), (0.06, 0.31), (0.28, 0.22), (0.46, 0.15), (0.52, 0.05)), 0, y0, 5.25, 12)
    for a in range(4):
        q = a * math.pi / 2
        c, e = math.cos(q), math.sin(q)
        for k in range(3):
            b0, b1 = 0.80 * (1 - k / 3.0) + 0.02, 0.80 * (1 - (k + 1) / 3.0)
            z0, z1 = 5.92 + 0.42 * k, 5.92 + 0.42 * (k + 1)
            t.hull("slate", [(c * b - e * v * b, y0 + e * b + c * v * b, z + o) for b, z in ((b0, z0), (b1, z1)) for v in (-1, 1) for o in (0, 0.05)])
    ball(t, "copper", (0, y0, 7.24), 0.09, 1.0, 8)
    emblem(t, "copper", (0, y0, 7.52), 0.20, 0.03)
    for x, y in ((-1.5, -3.35), (1.4, -3.4), (2.9, -0.4), (-2.9, 1.2)):
        plant(t, r, "leaf", x, y, 1.6, 8)
    return t


def windmill():
    """A tower of white plaster on stone, its cap of boards; `mill_sails` turns at (0, -2.02, 5.35)."""
    t, r = start(208)
    for k in range(3):
        q = 2.05 - 0.07 * k
        n = 15
        for i in range(n):
            a = (i + 0.5 * (k % 2)) * math.tau / n
            if k < 3 and abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) < 0.20:
                continue
            t.hewn("stone" if r.random() > 0.25 else "slate", r, (math.cos(a) * q, math.sin(a) * q, 0.24 + 0.47 * k), (0.42, q * 6.1 / n, 0.46), a, 0.008, 0.25, 0.035)
    t.limb("plaster", [(0, 0, 1.3), (0, 0, 2.6), (0, 0, 3.9), (0, 0, 4.9)], [1.90, 1.68, 1.48, 1.36], 16)
    for z, q in ((1.45, 1.92), (3.05, 1.655), (4.72, 1.42)):
        t.limb("bark", [(0, 0, z - 0.07), (0, 0, z + 0.07)], [q, q - 0.01], 16)
    door(t, 0, -2.08, 0.80, 1.40, "teal")
    for a, z in ((-1.57, 2.25), (-0.75, 3.5), (-2.4, 3.45)):
        q = 1.90 - 0.165 * (z - 1.3) + 0.0
        t.at(math.cos(a) * q, math.sin(a) * q, 0, math.degrees(a) + 90)
        window(t, 0, z, 0.42, 0.52, 0.06)
        t.at()
    for k in range(5):  # the cap
        z0, z1 = 4.86 + 0.36 * k, 4.86 + 0.36 * (k + 1)
        b0, b1 = 1.62 * math.cos(k * 0.30), 1.62 * math.cos((k + 1) * 0.30)
        n = 14
        for i in range(n):
            a, b = i * math.tau / n + 0.012, (i + 1) * math.tau / n - 0.012
            t.hull(("rust", "rust", "old")[(i * 3 + k) % 3 if r.random() > 0.6 else 0], [(math.cos(u) * (q + o), math.sin(u) * (q + o), z + 0.3 * o) for u in (a, b) for q, z in ((b0 + 0.05, z0 - 0.07), (b1, z1)) for o in (0, 0.07)])
    ball(t, "copper", (0, 0, 6.72), 0.16, 1.1, 9)
    t.limb("bark", [(0, 0.6, 5.35), (0, -2.10, 5.35)], [0.20, 0.16], 9)
    t.limb("bark", [(0, 1.3, 5.3), (0, 3.0, 2.2), (0, 3.6, 0.2)], 0.10, 6)  # the tail pole that turns the cap
    t.at(1.9, -2.3, 0, -18)
    t.limb("stone", [(0, 0, 0), (0, 0, 0.24)], 0.58, 16)
    t.limb("dark", [(0, 0, 0.23), (0, 0, 0.25)], 0.12, 8)
    t.at()
    sack(t, r, "canvas", "rope", -1.55, -2.2, 0.9)
    sack(t, r, "canvas", "rope", -2.05, -1.85, 0.8)
    for x, y in ((-2.3, 0.3), (2.3, -0.6), (1.1, -2.35)):
        plant(t, r, "leaf", x, y, 1.6, 8)
    return t


def sails():
    """Four lattices with cloth, about y; the axle is the origin."""
    t, r = start(209)
    t.limb("iron", [(0, 0.10, 0), (0, -0.22, 0)], 0.22, 10)
    for k in range(4):
        t.m = Matrix.Rotation(k * math.pi / 2 + 0.35, 4, "Y")
        t.limb("bark", [(0, -0.08, 0), (0, -0.08, 3.35)], [0.085, 0.05], 6)
        for i in range(8):
            z = 0.75 + 0.36 * i
            t.limb("wood", [(-0.10, -0.08, z), (0.78, -0.02, z)], 0.024, 4)
        for x in (0.40, 0.78):
            t.limb("wood", [(x, -0.05, 0.72), (x, -0.05, 3.30)], 0.026, 4)
        if k != 2:
            t.sheet("canvas" if k % 2 else "teal", lambda u, v: (0.06 + 0.70 * u, -0.10 - 0.05 * math.sin(u * 3.1) * math.sin(v * 9), 3.25 - 2.45 * v), (3, 7), 0.025)
        else:
            t.sheet("canvas", lambda u, v: (0.06 + 0.70 * u, -0.10 - 0.05 * math.sin(u * 3.1), 2.1 - 1.3 * v - 0.25 * u), (3, 4), 0.025)
    t.at()
    return t


def fountain():
    """Of the old road's builders, older than the town: a basin with their wheel, a broken pillar that still runs."""
    t, r = start(210)
    t.limb("slate", [(0, 0, 0), (0, 0, 0.16)], 2.05, 20)
    for i in range(14):
        a = i * math.tau / 14
        t.hewn("stone" if i % 4 else "bone", r, (math.cos(a) * 1.68, math.sin(a) * 1.68, 0.42), (0.36, 0.74, 0.56), a, 0.01, 0.25, 0.04)
        t.hewn("slate", r, (math.cos(a + 0.22) * 1.68, math.sin(a + 0.22) * 1.68, 0.74), (0.48, 0.74, 0.12), a + 0.22, 0.0, 0.2, 0.03)
    t.limb("water", [(0, 0, 0.5), (0, 0, 0.58)], 1.52, 18)
    for q in (0.72, 1.12):
        t.ring("glaze", (0, 0, 0.58), q, 0.022, "z", 18, 4)
    turned(t, "stone", ((0, 0.52), (0.55, 0.46), (0.62, 0.36), (1.5, 0.28), (1.62, 0.36)), n=10)
    turned(t, "slate", ((0, 0.22), (0.10, 0.62), (0.22, 0.78), (0.28, 0.74)), 0, 0, 1.55, 14)
    t.limb("water", [(0, 0, 1.76), (0, 0, 1.80)], 0.66, 14)
    turned(t, "bone", ((0, 0.20), (0.5, 0.15), (0.62, 0.20)), 0, 0, 1.78, 8)
    emblem(t, "copper", (0, 0, 2.72), 0.36, 0.06)
    for a in range(4):
        q = a * math.pi / 2 + 0.785
        t.limb("water", [(math.cos(q) * 0.72, math.sin(q) * 0.72, 1.80), (math.cos(q) * 0.95, math.sin(q) * 0.95, 1.5), (math.cos(q) * 1.03, math.sin(q) * 1.03, 0.58)], [0.05, 0.045, 0.07], 5)
    return t


def crates_of(kind):
    """A table of the market: fruit, bread and cheese, or jars, under a small sail."""
    t, r = start(220 + kind)
    cloth = ("rust", "teal", "apple")[kind]
    for x in (-1.15, 1.15):
        for y, h in ((-0.55, 1.72), (0.65, 2.1)):
            t.limb("wood", [(x, y, 0), (x, y, h)], 0.045, 6)
    for i in range(9):
        a = -1.32 + 0.293 * i
        t.hull("canvas" if i % 2 else cloth, [(u, v, z + o) for u in (a, a + 0.290) for v, z in ((0.80, 2.18), (-0.85, 1.62)) for o in (0, 0.035)])
        t.hull("canvas" if i % 2 else cloth, [(u, -0.86 - v, z) for u, z in ((a, 1.64), (a + 0.290, 1.64), (a + 0.05, 1.42), (a + 0.24, 1.42), (a + 0.145, 1.37)) for v in (0, 0.03)])
    t.box("wood", -1.2, 1.2, -0.50, 0.30, 0.62, 0.70)
    t.sheet(cloth, lambda u, v: (-1.1 + 2.2 * u, -0.52 - 0.02 * math.sin(u * 22), 0.69 - 0.52 * v), (14, 2), 0.02)
    for i in range(4):
        x = -0.84 + 0.56 * i
        t.hull("pale", [(x + a, -0.10 + b, z) for a, b, z in ((-0.22, -0.26, 0.70), (0.22, -0.26, 0.70), (-0.22, 0.26, 0.70), (0.22, 0.26, 0.70), (-0.25, -0.30, 0.84), (0.25, -0.30, 0.84), (-0.25, 0.30, 0.90), (0.25, 0.30, 0.90))])
        for k in range(7):
            p = (("apple", "pumpkin", "leaf", "rust"), ("bread", "canvas", "bread", "straw"), ("clay", "glaze", "clay", "copper"))[kind][i]
            a = k * 1.05
            ball(t, p, (x + (math.cos(a) * 0.14 if k else 0), -0.10 + (math.sin(a) * 0.16 if k else 0), 0.92 + (0.06 if not k else 0)), 0.095, 0.9, 7)
    if kind == 0:
        barrel(t, "old", "iron", 1.5, -0.55, 0.72, 0.28, 10, "apple")
    elif kind == 1:
        sack(t, r, "canvas", "rope", -1.55, -0.45, 0.85)
    else:
        M.jug(t, 1.52, -0.45, 0.8)
    return t


def low_crops(kind):
    """A strip of field one walks through: wheat, cabbages, or stubble with sheaves."""
    t, r = start(230 + kind)
    for row in range(5):
        y = -1.28 + 0.64 * row
        t.hull("soil", [(x, y + v, z) for x in (-2.0, 2.0) for v, z in ((-0.24, -0.02), (-0.10, 0.07), (0.10, 0.07), (0.24, -0.02))])
        if kind == 0:
            for i in range(9):  # a stand of it, and the ears that reach out
                a, b, h = -2.0 + 0.444 * i, -2.0 + 0.444 * (i + 1) + 0.02, r.uniform(0.22, 0.27)
                t.hull("crop" if r.random() > 0.35 else "thatch", [(x, y + v, z) for x, e in ((a, -1), (b, 1)) for v, z in ((-0.21, 0.03), (0.21, 0.03))] + [(x, y + v + 0.03 * math.sin(x * 9), h + r.uniform(-0.03, 0.02)) for x in (a + 0.02, (a + b) / 2, b - 0.02) for v in (-0.17, 0.13)])
            for i in range(11):
                x = -1.88 + 0.37 * i + r.uniform(-0.06, 0.06)
                for k in range(2):
                    a = r.uniform(-0.5, 0.5)
                    u, v = x + r.uniform(-0.12, 0.12), y + r.uniform(-0.18, 0.14)
                    h = r.uniform(0.30, 0.345)
                    t.hull("crop" if r.random() > 0.2 else "straw", [(u - 0.016, v, 0.04), (u + 0.016, v, 0.04), (u + a * 0.10 - 0.055, v - 0.03, h * 0.72), (u + a * 0.10 + 0.055, v - 0.03, h * 0.72), (u + a * 0.16, v - 0.05, h), (u + a * 0.10, v + 0.02, h * 0.8)])
        elif kind == 1:
            for i in range(7):
                x = -1.75 + 0.58 * i + r.uniform(-0.05, 0.05)
                for k in range(4):
                    a = k * 1.57 + i
                    t.hull("green" if k % 2 else "leaf", [(x, y, 0.06), (x + math.cos(a - 0.6) * 0.17, y + math.sin(a - 0.6) * 0.17, 0.15), (x + math.cos(a + 0.6) * 0.17, y + math.sin(a + 0.6) * 0.17, 0.15), (x + math.cos(a) * 0.24, y + math.sin(a) * 0.24, 0.21), (x + math.cos(a) * 0.10, y + math.sin(a) * 0.10, 0.09)])
                ball(t, "green", (x, y, 0.15), 0.11, 0.9, 6)
        else:
            for i in range(20):
                x = -1.95 + 0.2 * i
                t.hull("straw", [(x - 0.02, y, 0.03), (x + 0.02, y, 0.03), (x + r.uniform(-0.03, 0.03), y + 0.02, 0.17), (x, y - 0.03, 0.14)])
    return t


def low_arrows():
    """Bundles of arrows and a quiver dropped behind the wall."""
    t, r = start(241)
    for x, y, a in ((-0.7, 0.1, 12), (0.2, -0.25, -25), (0.75, 0.35, 48)):
        t.at(x, y, 0.09, a)
        for i in range(9):
            b, c = (i % 3 - 1) * 0.055, (i // 3) * 0.055
            t.limb("pale", [(-0.42, b, c), (0.40, b * 1.2, c)], 0.014, 4)
            t.hull("canvas" if i % 2 else "rust", [(-0.45, b + o, c + v) for o, v in ((-0.03, 0), (0.03, 0), (0, 0.035))] + [(-0.30, b, c)])
            t.hull("iron", [(0.40, b * 1.2 + o, c + v) for o, v in ((-0.02, 0), (0.02, 0), (0, 0.015))] + [(0.49, b * 1.2, c)])
        t.ring("rope", (0, 0, 0.055), 0.12, 0.022, "x", 9, 4)
        t.at()
    return t


def low_shields():
    """Three shields laid in the grass, a helmet, two spears."""
    t, r = start(242)
    for x, y, q, paint, m in ((-0.55, 0.15, 0.48, "rust", "canvas"), (0.42, 0.32, 0.44, "teal", "copper"), (0.1, -0.42, 0.42, "wood", "iron")):
        t.limb(paint, [(x, y, 0.04), (x, y, 0.10), (x, y, 0.15)], [q, q * 0.92, q * 0.35], 14)
        t.ring("iron", (x, y, 0.09), q * 0.96, 0.030, "z", 16, 5)
        emblem(t, m, (x, y, 0.13), q * 0.55, 0.03, "z", 6, False)
        ball(t, "iron", (x, y, 0.15), q * 0.17, 0.7, 8)
    for y, a in ((0.72, 4), (0.86, -3)):
        t.at(0.1, y, 0.05, a)
        t.limb("wood", [(-1.3, 0, 0), (1.1, 0, 0)], 0.028, 6)
        t.hull("iron", [(1.1, -0.06, 0), (1.1, 0.06, 0), (1.1, 0, 0.03), (1.42, 0, 0.01)])
        t.at()
    turned(t, "iron", ((0, 0.17), (0.10, 0.18), (0.20, 0.13), (0.26, 0.04)), 1.0, -0.35, 0.02, 11)
    t.limb("copper", [(1.0, -0.35, 0.03), (1.0, -0.35, 0.07)], 0.195, 11)
    return t


def low_straw():
    """Bedding of those who sleep behind the wall: straw, two blankets, a bundle."""
    t, r = start(243)
    for i in range(46):
        a, q = r.uniform(0, math.tau), math.sqrt(r.random())
        x, y, b = math.cos(a) * q * 1.3, math.sin(a) * q * 0.85, r.uniform(0, 3.1)
        t.hull("straw" if i % 3 else "thatch", [(x + math.cos(b) * s * 0.30 - math.sin(b) * v, y + math.sin(b) * s * 0.30 + math.cos(b) * v, z) for s in (-1, 1) for v in (-0.035, 0.035) for z in (0.01, 0.07 + 0.05 * (1 - q))])
    for x, a, paint, m in ((-0.55, 6, "rust", "canvas"), (0.50, -9, "teal", "canvas")):
        t.at(x, 0.0, 0.10, a)
        t.sheet(paint, lambda u, v: (-0.36 + 0.72 * u, 0.55 - 1.15 * v, 0.05 + 0.045 * math.sin(u * 7) * math.sin(v * 9) + 0.05 * math.sin(u * 3.14)), (6, 7), 0.04, (0, 0, 1))
        for k in (0.16, 0.84):
            t.sheet(m, lambda u, v: (-0.36 + 0.72 * u, 0.55 - 1.15 * (k + 0.05 * v), 0.085 + 0.045 * math.sin(u * 7) * math.sin((k + 0.05 * v) * 9) + 0.05 * math.sin(u * 3.14)), (6, 1), 0.02, (0, 0, 1))
        t.hull("canvas", [(u, v, z) for u in (-0.26, 0.26) for v, z in ((0.56, 0), (0.86, 0), (0.60, 0.13), (0.82, 0.13))])
        t.at()
    return t


def low_shot():
    """Stone balls for the guns in a frame, a ladle, a rammer."""
    t, r = start(244)
    for y in (-0.34, 0.34):
        t.box("wood", -0.62, 0.62, y - 0.05, y + 0.05, 0, 0.11)
    for x in (-0.62, 0.62):
        t.box("wood", x - 0.05, x + 0.05, -0.39, 0.39, 0, 0.11)
    for i in range(4):
        for k in range(2):
            ball(t, "slate" if (i + k) % 3 else "stone", (-0.43 + 0.29 * i, -0.15 + 0.29 * k, 0.145), 0.140, 1.0, 9)
    for y, a in ((0.66, 5), (-0.62, -4)):
        t.at(0, y, 0.05, a)
        t.limb("wood", [(-0.9, 0, 0), (0.8, 0, 0)], 0.03, 6)
        t.limb("canvas" if y > 0 else "iron", [(0.8, 0, 0), (1.05, 0, 0)], 0.085, 8)
        t.at()
    return t


def low_ladder():
    t, r = start(245)
    for y in (-0.24, 0.24):
        t.limb("wood", [(-1.5, y, 0.06), (1.5, y * 0.85, 0.06)], 0.045, 6)
    for i in range(8):
        x = -1.3 + 0.37 * i
        t.limb("pale", [(x, -0.25, 0.08), (x, 0.25, 0.08)], 0.030, 5)
    sack_ = lambda x, y: t.hull("canvas", [(x + a, y + b, z) for a, b, z in ((-0.26, -0.16, 0), (0.26, -0.16, 0), (-0.26, 0.16, 0), (0.26, 0.16, 0), (-0.2, -0.1, 0.16), (0.2, -0.1, 0.16), (-0.2, 0.1, 0.16), (0.2, 0.1, 0.16))])
    for x, y in ((0.3, 0.62), (0.85, 0.58), (0.55, 0.92)):
        sack_(x, y)
    return t


def low_stakes():
    """Sharpened stakes that lie before a gate, and one that fell over."""
    t, r = start(246)
    for i in range(6):
        x, a = -1.25 + 0.5 * i, r.uniform(60, 84) * (1 if i % 2 else -1)
        t.at(x, r.uniform(-0.15, 0.15), 0.09, a)
        t.limb("bark", [(-0.75, 0, 0), (0.45, 0, 0.03)], [0.085, 0.075], 7)
        t.limb("pale", [(0.45, 0, 0.03), (0.86, 0, 0.05)], [0.075, 0.008], 7)
        t.at()
    t.limb("bark", [(-1.5, 0.05, 0.20), (1.5, -0.05, 0.20)], 0.06, 6)
    for x in (-0.9, 0.1, 1.0):
        t.ring("rope", (x, 0, 0.19), 0.095, 0.022, "x", 8, 4)
    return t


def burnt(seed, w, d, tops, door_x=None, tower_=None, wall="stone"):
    """What is left of a house: its foot and corners, black beams, a chimney that still stands."""
    t, r = start(seed)
    n = round(w / 0.62)
    lick = seed * 1.7
    black = lambda u, k, top: 0.46 * k + 0.55 + 0.75 * math.sin(u * 1.9 + lick) + r.uniform(-0.15, 0.15) > max(1.0, top * 0.62)  # where the flames went up
    for s in (-1, 1):
        for i in range(n):
            x0_ = x = -w / 2 + w * (i + 0.5) / n
            high = tops[0 if s < 0 else 1][min(len(tops[0]) - 1, int((i + 0.5) / n * len(tops[0])))]
            for k in range(9):
                if 0.46 * k + 0.3 > high:
                    break
                t.hewn("char" if black(x0_, k, high) else wall, r, (x + r.uniform(-0.03, 0.03), s * d / 2, 0.23 + 0.46 * k), (w / n - 0.02, 0.34, 0.45), 0, 0.012, 0.3, 0.05)
        m = max(3, round(d / 0.66))
        for i in range(1, m - 1):
            x0_ = y = -d / 2 + d * (i + 0.5) / m
            high = tops[2 if s < 0 else 3][min(len(tops[2]) - 1, int((i + 0.5) / m * len(tops[2])))]
            for k in range(9):
                if 0.46 * k + 0.3 > high:
                    break
                t.hewn("char" if black(x0_, k, high) else wall, r, (s * w / 2, y, 0.23 + 0.46 * k), (0.34, d / m - 0.02, 0.45), 0, 0.012, 0.3, 0.05)
    t.hull("char", [(x, y, z) for x in (-w / 2, w / 2) for y in (-d / 2, d / 2) for z in (-0.02, 0.05)])
    for i in range(6):  # the roof's beams, fallen in
        x = -w * 0.40 + w * 0.8 * i / 5
        b = r.choice((-1, 1))
        t.limb("char", [(x, b * d * 0.44, r.uniform(1.0, 2.1)), (x + r.uniform(-0.5, 0.5), 0, r.uniform(0.5, 0.9)), (x + r.uniform(-0.9, 0.9), -b * d * 0.34, 0.12)], [0.10, 0.09, 0.05], 5)
    t.limb("char", [(-w * 0.46, 0.1, 1.9), (0.2, -0.15, 1.05), (w * 0.42, -0.3, 0.2)], [0.12, 0.11, 0.07], 6)
    for i in range(12):
        board(t, r, ("char", "char", "old", "bark")[i % 4], (r.uniform(-w * 0.42, w * 0.42), r.uniform(-d * 0.40, d * 0.40), 0.12 + 0.05 * (i % 3)), (r.uniform(0.7, 1.4), 0.19, 0.06), r.uniform(0, 3), 0, True)
    for i in range(9):
        a = r.uniform(0, math.tau)
        rock(t, r, wall if i % 2 else "char", (math.cos(a) * w * 0.52, math.sin(a) * d * 0.55, 0), (r.uniform(0.25, 0.5), r.uniform(0.25, 0.45), r.uniform(0.2, 0.34)), a)
    if tower_:
        chimney(t, r, *tower_, pot=False)
    return t


def cottage_ruin():
    return burnt(301, 4.1, 2.9, ((1.0, 0.4, 0.0, 0.5), (1.8, 1.4, 0.9, 1.9), (1.5, 1.9), (0.5, 1.5)), tower_=(1.25, 0.55, 0.0, 3.1))


def cottage_b_ruin():
    return burnt(302, 3.9, 3.0, ((1.4, 0.9, 0.0, 0.9), (2.1, 1.9, 1.3, 1.0), (1.4, 2.3), (0.9, 1.4)), tower_=(-1.25, 0.5, 0.0, 3.0))


def town_ruin():
    return burnt(303, 4.2, 3.2, ((1.4, 0.5, 0.0, 1.4), (2.8, 3.3, 2.3, 1.4), (1.9, 2.8), (0.9, 1.9)), tower_=(-1.25, 0.45, 0.0, 4.1))


def barn_ruin():
    return burnt(304, 4.6, 3.6, ((0.5, 0.0, 0.0, 0.5), (0.9, 0.5, 0.5, 0.9), (0.5, 0.9), (0.5, 0.5)), wall="old")


def chapel_ruin():
    return burnt(305, 4.6, 6.2, ((2.3, 1.4, 0.0, 1.9), (3.8, 4.2, 4.6, 3.2), (1.4, 2.3, 2.8, 3.2), (0.9, 1.9, 1.4, 2.8)))


def windmill_ruin():
    """The tower split open, one sail left in the ground before it."""
    t, r = start(306)
    for k in range(9):
        q = 2.05 - 0.07 * k
        n = 15
        for i in range(n):
            a = (i + 0.5 * (k % 2)) * math.tau / n
            high = 2.3 + 1.6 * math.sin(a - 0.3) + 0.4 * math.sin(a * 5)
            if 0.47 * k + 0.3 > high:
                continue
            t.hewn("char" if 0.47 * k + 0.5 * math.sin(a * 2 + 1) > 1.7 else "stone", r, (math.cos(a) * q, math.sin(a) * q, 0.24 + 0.47 * k), (0.42, q * 6.1 / n, 0.46), a, 0.012, 0.3, 0.05)
    t.limb("char", [(0, 0, -0.02), (0, 0, 0.06)], 1.85, 14)
    for a in range(6):
        t.limb("char", [(math.cos(a * 1.1) * 1.6, math.sin(a * 1.1) * 1.6, r.uniform(1.0, 2.6)), (math.cos(a * 1.1 + 2.5) * 0.9, math.sin(a * 1.1 + 2.5) * 0.9, 0.15)], [0.11, 0.07], 5)
    t.at(1.5, -2.3, 0.12, 24, -8)
    for x in (0.0, 0.42, 0.84):
        t.limb("bark" if x == 0 else "old", [(x, 0, 0), (x + 0.05, 1.9, 0.1)], 0.06, 5)
    for i in range(6):
        t.limb("char" if i > 3 else "old", [(-0.1, 0.2 + 0.3 * i, 0.05), (0.9, 0.2 + 0.3 * i, 0.08)], 0.03, 4)
    t.at()
    for i in range(9):
        a = r.uniform(3.4, 6.0)
        rock(t, r, "stone" if i % 2 else "char", (math.cos(a) * 2.6, math.sin(a) * 2.5, 0), (0.45, 0.4, 0.34), a)
    return t


def panes(*of):
    """Light behind windows, a hand before the dark of each: (x, z, w, h, y) as `window` was told."""
    t, _ = start(1)
    for x, z, w, h, y in of:
        for a in (-1, 1):
            for b in (0, 1):
                x0, z0 = x + (a - 1) * w / 4 + 0.022, z + b * h / 2 + 0.022
                t.box("glow", x0, x0 + w / 2 - 0.044, y - 0.036, y - 0.028, z0, z0 + h / 2 - 0.044)
    return t


def lit_town(seed, w, d, shop):
    f, g = -d / 2 - 0.17, -d / 2 - 0.27
    of = [(w * 0.30, 0.52, 0.56, 0.56, f)] + [(x, 1.72, 0.46, 0.60, g) for x in (-w * 0.33, 0.0, w * 0.33)]
    return panes(*(of if shop else of + [(-w * 0.32, 0.52, 0.50, 0.56, f)]))


def lit_chapel():
    t, _ = start(1)
    for s in (-1, 1):
        for y in (-1.9, 0.0, 1.9):
            t.box("glow", min(s * 2.265, s * 2.275), max(s * 2.265, s * 2.275), y - 0.26, y + 0.26, 0.56, 2.2)
    t.limb("glow", [(0, -3.245, 3.05), (0, -3.235, 3.05)], 0.50, 16)
    return t


THINGS = {"cottage": cottage, "cottage_b": cottage_b, "town_a": town_a, "town_b": town_b, "town_c": town_c, "barn": barn, "chapel": chapel, "windmill": windmill, "mill_sails": sails, "fountain": fountain,
          "market_a": lambda: crates_of(0), "market_b": lambda: crates_of(1), "market_c": lambda: crates_of(2), "low_wheat": lambda: low_crops(0), "low_cabbage": lambda: low_crops(1), "low_stubble": lambda: low_crops(2),
          "low_arrows": low_arrows, "low_shields": low_shields, "low_straw": low_straw, "low_shot": low_shot, "low_ladder": low_ladder, "low_stakes": low_stakes,
          "cottage_ruin": cottage_ruin, "cottage_b_ruin": cottage_b_ruin, "town_ruin": town_ruin, "barn_ruin": barn_ruin, "chapel_ruin": chapel_ruin, "windmill_ruin": windmill_ruin}
LIT = {"cottage": lambda: panes((0.55, 0.72, 0.50, 0.62, -1.495), (1.50, 0.72, 0.42, 0.62, -1.495)), "cottage_b": lambda: panes((-0.35, 0.72, 0.50, 0.62, -1.70), (-1.32, 0.74, 0.40, 0.5, -1.70)),
       "town_a": lambda: lit_town(203, 4.0, 3.2, False), "town_b": lambda: lit_town(204, 4.3, 3.0, True), "town_c": lambda: lit_town(205, 3.7, 3.4, False), "chapel": lit_chapel}


if __name__ == "__main__":
    for s in sys.argv[1:] or ("things", "lit"):
        all_ = THINGS if s == "things" else LIT
        crisp.bake_all(s, {n: (f, 0) for n, f in all_.items()}, PAINTS, 4096 if s == "things" else 128, "gate_props.json" if s == "things" else None, s == "things")
