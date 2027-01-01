"""What people have left on the moor: python3.13 tools/hd_map/painted/moor_props.py -> art3d/hd/painted/props.*, and props.json, how large
each is, by which scenes.py and the plans know where it may stand. One picture for all of it, sharp as units (crisp.py, shapes: parts.py).
low_*: under 0.35, for one walks over them; cloth_*: blows in the wind. Fires and lamps burn by painted/lit/wick, put there by scenes.py.
Kept for the plans: names, and about the ground each takes up."""
import math
import random
import sys

import crisp
import parts
from parts import ball, barrel, belt, board, emblem, plant, rock, rug, sack, teeth, turned, wheel
from sculpt import Matrix, kit

kit.target("painted")
# top, body, under, edge. The land is deep green and teal: wood and clay warm, cloth cool or pale, stone between them
PAINTS = {
    "wood": ("#b08860", "#80604a", "#3e3446", "#d6b084"), "pale": ("#c8a878", "#977a58", "#4a3e4c", "#e6cc9c"),
    "old": ("#a39c8c", "#777068", "#41425a", "#c9c2ac"), "bark": ("#8f7458", "#675044", "#352f44", "#b5977a"),
    "iron": ("#8296a0", "#50626e", "#263248", "#b6c6ca"), "copper": ("#6fa396", "#477872", "#26455a", "#a4ccba"),
    "stone": ("#aaa694", "#7c7c78", "#434c64", "#d0cbb4"), "slate": ("#7f8c94", "#586672", "#303c56", "#abb6b8"),
    "rope": ("#c0a87a", "#927a58", "#4a4050", "#dcc79a"), "straw": ("#cfae62", "#a07f48", "#4f4450", "#ead08c"),
    "teal": ("#5aa09a", "#3b757a", "#25425c", "#93cbbc"), "canvas": ("#e6d8b0", "#beab8a", "#655c6c", "#f6ecca"),
    "rust": ("#b5694a", "#86473a", "#402c46", "#d8946c"), "blue": ("#6282a4", "#42597f", "#293454", "#93aec2"),
    "clay": ("#bd7a56", "#8c5442", "#45324a", "#e0a47c"), "glaze": ("#4f8c8c", "#35666e", "#223c54", "#88bcb0"),
    "leaf": ("#86ab58", "#557f4c", "#2c4e50", "#b2cc7c"), "moss": ("#7f9c50", "#547246", "#2e4c4a", "#a3ba66"), "leaf_moss": ("#98ae5c", "#6a884c", "#37564c", "#bccb78"),
    "skin": ("#8c9a78", "#627260", "#344c54", "#b4bf96"), "shell": ("#a08a5c", "#74644a", "#3c4450", "#c8b484"),
    "dark": ("#4c4854", "#353344", "#20223a", "#6e6a76"), "bone": ("#e0d6b8", "#b8ac92", "#625c70", "#f2ead0"),
    "bread": ("#d09a58", "#a06e42", "#50384a", "#ebc084"), "apple": ("#b8b04c", "#a86a40", "#4a3a48", "#d8d078"),
    "pumpkin": ("#d08a44", "#a86238", "#50364a", "#eab06c"), "bloom": ("#e2c9c0", "#c09aa0", "#6a5878", "#f6e6d8"),
    "earth": ("#6e5c4c", "#50443e", "#2a2c3e", "#8c7860"), "water": ("#4b7c88", "#345c6c", "#203850", "#7cacac")}
crisp.GRAIN.update({"old": 1.0, "bark": 0.8, "canvas": -1, "teal": -1, "rust": -1, "blue": -1, "clay": -0.6, "stone": -0.5, "slate": -0.5, "straw": 0.7, "moss": 0.25, "leaf_moss": 0.25,
                    "skin": -0.5, "shell": 0.3, "leaf": -0.5, "bread": -0.5, "earth": -0.5})
crisp.PAINTED = {"iron": 0.45, "copper": 0.15}
crisp.MOSSY = {"stone": 0.95, "old": 0.45, "bark": 0.6, "slate": 0.7, "skin": 0.9, "shell": 0.8}


class Thing(parts.Thing):
    skins = list(PAINTS)


def start(seed):
    return Thing(), random.Random(seed)


def round_foot(t, r, q, n=5, size=0.34):
    """Stones about a pole."""
    for i in range(n):
        a = i * math.tau / n + r.uniform(-0.2, 0.2)
        rock(t, r, "stone", (math.cos(a) * q, math.sin(a) * q * 0.9, 0), (size * r.uniform(0.85, 1.15), size * 0.85, size * r.uniform(0.7, 1.0)), a, 11)


def box(t, r, x, y, s, turn=0, z=0.0, shut=True):
    """A crate of boards between posts."""
    was = t.m.copy()
    t.m = was @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    w = s / 2
    t.box("dark", -w + 0.05, w - 0.05, -w + 0.05, w - 0.05, 0.02, s * (0.9 if shut else 0.35))
    for i in range(3):
        a, b = s * i / 3 + 0.015, s * (i + 1) / 3 - 0.015
        for k in (-1, 1):
            t.box("wood", -w, w, min(k * (w - 0.05), k * w), max(k * (w - 0.05), k * w), a, b)
            t.box("wood", min(k * (w - 0.05), k * w), max(k * (w - 0.05), k * w), -w, w, a, b)
        if shut:
            u = -w + s * i / 3
            t.box("wood", u + 0.012, u + s / 3 - 0.012, -w, w, s - 0.05, s + r.uniform(-0.004, 0.014))
    for u in (-w, w):
        for v in (-w, w):
            t.box("pale", u - 0.055, u + 0.055, v - 0.055, v + 0.055, 0, s + 0.02)
    for k in (-1, 1):
        t.hull("pale", [(u + q, k * (w + o), v) for u, v in ((-w + 0.1, 0.08), (w - 0.1, s - 0.1)) for q in (-0.055, 0.055) for o in (-0.01, 0.025)])
    t.m = was


JUG = ((0, 0.14), (0.05, 0.20), (0.24, 0.31), (0.46, 0.31), (0.64, 0.17), (0.72, 0.13), (0.82, 0.14), (0.87, 0.18))


def jug(t, x, y, s, paint="clay", mark="canvas", kind=0):
    was = t.m.copy()
    t.m = was @ Matrix.Translation((x, y, 0)) @ Matrix.Scale(s, 4)
    turned(t, paint, JUG, n=12)
    if kind != 1:
        belt(t, mark, JUG, 0.34, 0.46, n=12)
    if kind == 0:
        teeth(t, paint, JUG, 0.345, 0.455, 8, 0.024)
    if kind == 1:
        belt(t, mark, JUG, 0.02, 0.22, n=12)
    t.limb("dark", [(0, 0, 0.865), (0, 0, 0.88)], 0.135, 10)
    t.m = was


# --- on every road: few triangles, for dozens of them stand on a map ---

def lamp_post():
    """Iron on a stone foot; its glass is open, the flame is painted/lit/wick at 2.28."""
    t, r = start(38)
    t.hewn("stone", r, (0, 0, 0.10), (0.62, 0.62, 0.30), 0.2, 0, 0.35, 0.05)
    t.limb("iron", [(0, 0, 0.2), (0, 0, 0.34), (0, 0, 0.46), (0, 0, 2.20)], [0.17, 0.15, 0.075, 0.050], 8)
    for z in (0.95, 1.95):
        t.limb("copper", [(0, 0, z - 0.04), (0, 0, z + 0.04)], 0.085, 8)
    t.limb("iron", [(0, 0, 2.16), (0, 0, 2.24), (0, 0, 2.29)], [0.07, 0.22, 0.25], 6)
    for i in range(6):
        a = i * math.tau / 6
        t.limb("iron", [(math.cos(a) * 0.225, math.sin(a) * 0.225, 2.26), (math.cos(a) * 0.235, math.sin(a) * 0.235, 2.74)], 0.022, 4)
    t.limb("copper", [(0, 0, 2.72), (0, 0, 2.78), (0, 0, 2.94), (0, 0, 3.02)], [0.32, 0.29, 0.10, 0.045], 6)
    t.ring("iron", (0, 0, 3.07), 0.065, 0.018, "y", 9, 4)
    t.hull("teal", [(0.05 + x, -0.05 + y, z) for x, z in ((0, 1.92), (0.10, 1.90), (0.16, 1.46), (0.05, 1.52)) for y in (0, 0.025)])
    return t


def banner():
    """A pole with the builders' wheel in copper on top; its cloth is `cloth_banner`."""
    t, r = start(28)
    round_foot(t, r, 0.22)
    t.limb("wood", [(0, 0, 0), (0, 0, 3.0)], [0.085, 0.065], 8)
    t.limb("wood", [(-0.56, 0, 2.64), (0.56, 0, 2.64)], 0.045, 7)
    for s in (-1, 1):
        ball(t, "copper", (s * 0.58, 0, 2.64), 0.075, 1.0, 7)
        t.limb("rope", [(s * 0.50, 0, 2.66), (0, 0, 2.94)], 0.018, 4)
    t.limb("copper", [(0, 0, 2.94), (0, 0, 3.02)], 0.10, 8)
    emblem(t, "copper", (0, 0, 3.24), 0.20, 0.03)
    return t


def banner_cloth():
    """Teal, its border pale, the wheel on it, two tails."""
    t, _ = start(29)
    spot = lambda x, z, o: (x, -0.075 + 0.04 * (2.6 - z) * math.sin(x * 9 + 1) - o, z)
    low = lambda x: 1.20 - 0.30 * abs(x) / 0.46
    t.sheet("teal", lambda u, v: spot(-0.46 + 0.92 * u, 2.62 * (1 - v) + low(-0.46 + 0.92 * u) * v, 0), (8, 4), 0.03)
    for s in (-1, 1):
        t.sheet("canvas", lambda u, v: spot(s * (0.37 + 0.06 * u), 2.58 * (1 - v) + (low(0.40) + 0.03) * v, 0.012), (1, 4), 0.022)
    t.sheet("canvas", lambda u, v: spot(-0.43 + 0.86 * u, (low(-0.43 + 0.86 * u) + 0.13) * (1 - v) + (low(-0.43 + 0.86 * u) + 0.06) * v, 0.012), (8, 1), 0.022)
    emblem(t, "canvas", (0, -0.10, 2.05), 0.26, 0.03)
    return t


def sherds():
    """A great jar that broke: one half still stands, the rest about it."""
    t, r = start(8)
    for a0, a1, x, y, turn in ((-50, 130, -0.02, 0.10, 10), (20, 75, 0.14, -0.30, 200)):
        t.at(x, y, 0, turn)
        m = round((a1 - a0) / 26)
        for i in range(m):
            a, b = math.radians(a0 + (a1 - a0) * i / m), math.radians(a0 + (a1 - a0) * (i + 1) / m)
            top = 0.30 - 0.08 * ((i * 5) % 3)
            for p, z0, z1, o in (("clay", -0.02, top, 0), ("canvas", 0.07, 0.14, 0.012)):
                t.hull(p, [(math.cos(c) * (q + 0.22 * z), math.sin(c) * (q + 0.22 * z), z) for c in (a, b) for z in (z0, z1) for q in (0.20, 0.235 + o)])
    for i in range(5):
        a = i * 1.35 + 0.4
        q = r.uniform(0.38, 0.58)
        t.at(math.cos(a) * q, math.sin(a) * q - 0.05, 0.02, r.uniform(0, 360), r.uniform(-12, 12))
        t.hull("clay", [(u, v, w) for u, v in ((-0.12, -0.08), (0.11, -0.10), (0.03, 0.12)) for w in (0, 0.035)])
    return t


def wheel_lies():
    """Of a cart; a piece of its rim is gone."""
    t, r = start(13)
    wheel(t, (0, 0, 0.09), 0.62, "wood", "iron", "z", (3, 4, 5), 8, 16)
    plant(t, r, "leaf", 0.30, 0.52, 0.8, 5)
    return t


def planks():
    t, r = start(30)
    for i in range(5):
        y = -0.58 + 0.29 * i
        board(t, r, "old" if i % 2 else "wood", (r.uniform(-0.16, 0.16), y, 0.055 + 0.06 * (i % 2)), (r.uniform(1.5, 1.95), 0.25, 0.06), r.gauss(0, 0.10), 0, i in (1, 4))
        for x in (-0.62, 0.40):
            t.limb("iron", [(x, y, 0.07), (x, y, 0.125 + 0.06 * (i % 2))], 0.022, 5)
    return t


def milestone():
    """Of the old road, with its wheel; somebody has laid flowers there."""
    t, r = start(36)
    t.hewn("stone", r, (0, 0.02, 0.10), (1.04, 0.72, 0.28), 0.05, 0.02, 0.35, 0.05)
    t.hull("stone", [(x * k, y * k, z) for z, k in ((0.1, 1.0), (1.36, 0.84)) for x in (-0.38, 0.38) for y in (-0.20, 0.20)] + [(x, y, 1.66) for x in (-0.16, 0.13) for y in (-0.15, 0.15)])
    emblem(t, "stone", (0, -0.172, 1.12), 0.24, 0.04)
    for z in (0.62, 0.50):
        t.box("slate", -0.20, 0.20, -0.205, -0.17, z, z + 0.055)
    plant(t, r, "leaf", 0.38, -0.26, 0.9, 6)
    for i, p in enumerate(("bloom", "straw", "bloom")):
        t.limb("leaf", [(-0.30 + 0.10 * i, -0.34, 0.03), (-0.22 + 0.07 * i, -0.24, 0.24)], 0.012, 4)
        ball(t, p, (-0.32 + 0.10 * i, -0.36, 0.06), 0.055, 0.8, 6)
    return t


def barrels():
    """Three, one of them open and full of apples."""
    t, _ = start(2)
    barrel(t, "wood", "iron", -0.42, 0.20)
    barrel(t, "pale", "iron", 0.38, 0.34, 0.90, 0.35)
    barrel(t, "wood", "copper", 0.02, -0.38, 0.72, 0.31, 12, "apple")
    return t


def barrel_lies():
    """Run out long ago; its tap still drips."""
    t, r = start(3)
    t.m = Matrix.Translation((-0.48, 0, 0.36)) @ Matrix.Rotation(math.radians(90), 4, "Y")
    barrel(t, "wood", "iron", 0, 0, 0.96, 0.36)
    t.at()
    t.limb("copper", [(0.47, 0, 0.22), (0.60, 0, 0.22)], 0.035, 6)
    t.limb("copper", [(0.57, 0, 0.18), (0.57, 0, 0.31)], 0.024, 5)
    for x in (-0.28, 0.28):
        for s in (-1, 1):
            t.hull("pale", [(x + u, s * v, z) for u in (-0.06, 0.06) for v, z in ((0.14, 0.0), (0.36, 0.0), (0.33, 0.16))])
    return t


def crates():
    """Two and one on top, a sack against them."""
    t, r = start(4)
    box(t, r, -0.46, 0.14, 0.84, 5)
    box(t, r, 0.48, 0.20, 0.72, -11)
    box(t, r, -0.40, 0.16, 0.56, 20, 0.87)
    sack(t, r, "canvas", "rope", 0.16, -0.44, 0.88)
    t.hull("teal", [(0.48 + x, 0.20 + y, z) for x, y, z in ((-0.30, -0.42, 0.50), (0.05, -0.44, 0.36), (-0.34, 0.30, 0.765), (0.26, 0.24, 0.765), (-0.32, -0.38, 0.765), (0.22, -0.40, 0.765))])
    return t


def crate_open():
    """Two jugs in straw, its lid against it."""
    t, r = start(5)
    box(t, r, 0, 0, 0.80, 7, 0, False)
    t.limb("straw", [(0, 0, 0.50), (0, 0, 0.64), (0, 0, 0.70)], [0.40, 0.32, 0.15], 9)
    for i in range(7):
        a = i * 0.9
        t.hull("straw", [(math.cos(a) * 0.30 + u, math.sin(a) * 0.30 + v, z) for u, v, z in ((-0.03, 0, 0.6), (0.03, 0, 0.6), (math.cos(a) * 0.20, math.sin(a) * 0.20, 0.72 + 0.05 * (i % 2)), (0, 0.03, 0.66))])
    for x, y, s, p in ((-0.15, -0.06, 0.48, "clay"), (0.16, 0.08, 0.42, "glaze")):
        was = t.m.copy()
        t.m = was @ Matrix.Translation((0, 0, 0.52))
        jug(t, x, y, s, p, "canvas", 2)
        t.m = was
    t.at(0.76, -0.20, 0.02, 28)
    for i in range(3):
        t.box("wood", -0.36, 0.36, -0.36 + 0.24 * i, -0.13 + 0.24 * i, 0.0, 0.05)
    for x in (-0.24, 0.24):
        t.box("pale", x - 0.05, x + 0.05, -0.37, 0.36, 0.045, 0.085)
    t.at()
    return t


def sacks():
    """Of flour, one of them open."""
    t, r = start(6)
    sack(t, r, "canvas", "rope", -0.32, 0.12, 1.02, -0.05)
    sack(t, r, "rope", "rust", 0.34, 0.18, 0.94, 0.08)
    t.limb("canvas", [(0.04, -0.34, z) for z in (0, 0.05, 0.18, 0.32, 0.40)], [0.24, 0.31, 0.33, 0.28, 0.31], 11)
    t.limb("bone", [(0.04, -0.34, 0.37), (0.04, -0.34, 0.42), (0.03, -0.33, 0.49)], [0.26, 0.20, 0.03], 10)
    t.limb("wood", [(0.10, -0.38, 0.44), (0.34, -0.52, 0.62)], [0.05, 0.022], 6)
    return t


def pots():
    """A great one, a glazed one and a small one; their marks were drawn by the same hand."""
    t, r = start(7)
    jug(t, -0.36, 0.10, 1.12)
    jug(t, 0.33, 0.24, 0.88, "glaze", "canvas", 2)
    jug(t, 0.06, -0.36, 0.64, "clay", "blue", 1)
    t.limb("canvas", [(-0.36, 0.10, 0.93), (-0.36, 0.10, 0.985), (-0.36, 0.10, 1.01)], [0.235, 0.20, 0.12], 11)
    t.ring("rope", (-0.36, 0.10, 0.965), 0.208, 0.022, "z", 12, 4)
    return t


def drums():
    """Of a fallen column: one stands, one lies, moss in their flutes."""
    t, r = start(35)

    def drum(q, h, cut=0.0):
        t.limb("stone", [(0, 0, 0), (0, 0, h - cut)], q, 16)
        for i in range(16):
            a = (i + 0.5) * math.tau / 16
            t.hull("stone", [(math.cos(a + u) * k, math.sin(a + u) * k, z) for u, k in ((-0.11, q * 0.97), (0.11, q * 0.97), (-0.055, q * 1.055), (0.055, q * 1.055)) for z in (0.07, h - cut - 0.07)])
        t.limb("slate", [(0, 0, h - cut), (0, 0, h - cut + 0.015)], q * 0.24, 8)
    t.at(-0.70, 0.30)
    drum(0.55, 1.0)
    t.at(-0.66, 0.26, 1.0, 12, 0, 4)
    drum(0.52, 0.52)
    t.at(-0.66, 0.26, 1.5, 12, 0, 4)
    for i in range(3):
        rock(t, r, "stone", (-0.16 + 0.17 * i, 0.05 - 0.1 * i, 0), (0.34, 0.5, 0.24), i, 11)
    t.m = Matrix.Translation((0.20, -0.42, 0.53)) @ Matrix.Rotation(math.radians(14), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "Y")
    drum(0.53, 1.02)
    t.at()
    rock(t, r, "stone", (0.95, 0.78, 0), (0.62, 0.5, 0.5), 0.5)
    rock(t, r, "stone", (1.18, 0.34, 0), (0.3, 0.26, 0.24), 1.5, 11)
    plant(t, r, "leaf", -0.02, -0.02, 1.2)
    plant(t, r, "leaf", -1.14, -0.10, 0.9, 5)
    return t


def handcart():
    """Loaded with hay, a pumpkin and a crate; it rests on its shafts."""
    t, r = start(12)
    for i in range(5):
        t.box("wood", -0.80 + 0.32 * i, -0.50 + 0.32 * i, -0.56, 0.56, 0.68, 0.75)
    for s in (-1, 1):
        for z in (0.78, 0.97):
            t.box("wood", -0.82, 0.82, min(s * 0.54, s * 0.60), max(s * 0.54, s * 0.60), z, z + 0.165)
        for x in (-0.72, 0.0, 0.72):
            t.box("pale", x - 0.045, x + 0.045, min(s * 0.59, s * 0.645), max(s * 0.59, s * 0.645), 0.66, 1.18)
        t.limb("wood", [(0.55, s * 0.42, 0.69), (1.30, s * 0.38, 0.42), (1.95, s * 0.34, 0.08)], [0.055, 0.05, 0.042], 7)
    for z in (0.78, 0.97):
        t.box("wood", -0.86, -0.80, -0.56, 0.56, z, z + 0.165)
    t.limb("iron", [(-0.1, -0.78, 0.52), (-0.1, 0.78, 0.52)], 0.05, 7)
    for s in (-1, 1):
        wheel(t, (-0.1, s * 0.72, 0.52), 0.52)
    t.limb("straw", [(-0.10, 0.02, 0.74), (-0.10, 0.02, 1.02), (-0.14, 0.02, 1.24), (-0.16, 0.02, 1.36)], [0.50, 0.53, 0.38, 0.12], 11)
    for i in range(9):
        a = i * 0.7
        k = 0.42
        t.hull("straw", [(-0.10 + math.cos(a) * k + u, math.sin(a) * k + v, z) for u, v, z in ((-0.05, 0, 1.04), (0.05, 0, 1.04), (0, 0.04, 1.12), (math.cos(a) * 0.20, math.sin(a) * 0.18, 1.02 + 0.10 * (i % 2)))])
    t.at(0.52, -0.22, 0.76)
    for k in range(7):
        a = k * math.tau / 7
        t.limb("pumpkin", [(math.cos(a) * q, math.sin(a) * q, z) for q, z in ((0.05, 0.02), (0.13, 0.08), (0.145, 0.17), (0.10, 0.26), (0.03, 0.27))], [0.06, 0.09, 0.095, 0.075, 0.03], 6)
    t.limb("leaf", [(0, 0, 0.26), (0.04, 0, 0.37)], [0.035, 0.022], 5)
    t.at()
    return t


def signpost():
    """Three ways, and a crow who has read them all."""
    t, r = start(9)
    round_foot(t, r, 0.27, 5, 0.36)
    t.limb("bark", [(0, 0, 0), (0.05, 0, 1.2), (-0.02, 0, 2.36)], [0.13, 0.105, 0.085], 8)
    for z, s, l, tip, p, mark in ((2.06, 1, 1.12, 0.05, "pale", 3), (1.66, -1, 0.98, -0.07, "wood", 2), (1.28, 1, 0.80, 0.10, "old", 2)):
        t.hull(p, [(s * u, y, z + v + u * tip) for u, v in ((-0.26, -0.14), (-0.22, 0.15), (l - 0.24, 0.14), (l, 0.0), (l - 0.24, -0.15)) for y in (-0.17, -0.11)])
        for i in range(mark):
            x = 0.06 + 0.20 * i
            t.hull("dark", [(s * (x + a), y, z + b + x * tip) for a, b in ((0, -0.05), (0.11, -0.05), (0.03, 0.06), (0.09, 0.045)) for y in (-0.19, -0.165)])
        t.limb("iron", [(0.01, -0.16, z), (0.01, -0.195, z)], 0.03, 6)
    t.at(-0.02, 0.0, 2.40, -24)
    t.hull("dark", [(x, s * y, z) for s in (-1, 1) for x, y, z in ((-0.20, 0.03, 0.06), (-0.05, 0.085, 0.06), (0.09, 0.075, 0.13), (0.13, 0.05, 0.22), (-0.06, 0.08, 0.19), (-0.02, 0.03, 0.02))])
    ball(t, "dark", (0.13, 0, 0.27), 0.085, 1.0, 8)
    t.hull("dark", [(x, s * y, z) for s in (-1, 1) for x, y, z in ((-0.15, 0.04, 0.12), (-0.18, 0.03, 0.08), (-0.40, 0.045, 0.03), (-0.40, 0.03, 0.05))])
    t.hull("straw", [(0.19, s * 0.03, z) for s in (-1, 1) for z in (0.24, 0.29)] + [(0.31, 0, 0.245)])
    for s in (-1, 1):
        t.limb("bone", [(0.16, s * 0.06, 0.295), (0.165, s * 0.082, 0.295)], 0.017, 5)
    t.at()
    return t


def campfire():
    """Embers in a ring of stones, a stew over them. The flame is painted/lit/wick."""
    t, r = start(21)
    for i in range(8):
        a = i * 0.785
        rock(t, r, "stone", (math.cos(a) * 0.53, math.sin(a) * 0.50, 0), (0.33, 0.27, 0.30), a, 11)
    t.limb("earth", [(0, 0, 0), (0, 0, 0.07)], [0.46, 0.34], 11)
    for i in range(5):
        a = i * 1.257 + 0.4
        t.limb("dark" if i % 2 else "bark", [(math.cos(a) * 0.40, math.sin(a) * 0.40, 0.07), (math.cos(a) * 0.05, math.sin(a) * 0.05, 0.28)], [0.058, 0.045], 6)
    for i in range(3):
        a = i * 2.094 + 0.5
        t.limb("bark", [(math.cos(a) * 0.75, math.sin(a) * 0.70, 0), (-math.cos(a) * 0.07, -math.sin(a) * 0.07, 1.58)], [0.045, 0.032], 6)
    t.ring("rope", (0, 0, 1.47), 0.07, 0.028, "z", 9, 5)
    t.limb("iron", [(0, 0, 1.45), (0, 0, 1.05)], 0.016, 4)
    pot = ((0, 0.13), (0.06, 0.22), (0.18, 0.27), (0.28, 0.235), (0.32, 0.27))
    turned(t, "iron", pot, 0, 0, 0.62, 11)
    t.limb("bread", [(0, 0, 0.935), (0, 0, 0.95)], 0.225, 10)
    for i in range(4):
        ball(t, ("pumpkin", "leaf")[i % 2], (math.cos(i * 1.6) * 0.11, math.sin(i * 1.6) * 0.11, 0.95), 0.045, 0.8, 6)
    t.limb("iron", [(-0.26, 0, 0.92), (-0.17, 0, 1.03), (0, 0, 1.07), (0.17, 0, 1.03), (0.26, 0, 0.92)], 0.016, 4)
    t.limb("pale", [(0.08, -0.06, 0.92), (0.27, -0.20, 1.22)], 0.020, 5)
    return t


def tent():
    """A wanderer's: patched canvas over a ridge, its border teal, a bedroll and a lamp inside."""
    t, r = start(18)
    prof = ((0.0, 1.64), (0.56, 0.84), (1.10, 0.03))
    for s in (-1, 1):
        for i in range(4):
            y0, y1 = -1.02 + 0.58 * i, -1.02 + 0.58 * (i + 1)
            sag = lambda y: 0.07 * math.sin((y + 1.02) / 2.32 * math.pi)
            for (x0, z0), (x1, z1) in zip(prof, prof[1:]):
                t.hull("canvas", [(s * x, y, z - sag(y) * (z > 0.1) + o) for y in (y0, y1) for x, z in ((x0, z0), (x1, z1)) for o in (0, 0.045)])
        for y0, y1 in ((-1.10, -0.96),):
            for (x0, z0), (x1, z1) in zip(prof, prof[1:]):
                t.hull("teal", [(s * x, y, z + o) for y in (y0, y1) for x, z in ((x0, z0), (x1, z1)) for o in (-0.01, 0.062)])
        t.limb("canvas", [(s * 0.92, -1.06, 0.05), (s * 0.66, -1.10, 0.52), (s * 0.18, -1.08, 1.36)], [0.11, 0.065, 0.03], 7)  # its flap, tied back
        t.ring("rope", (s * 0.66, -1.10, 0.52), 0.068, 0.022, "z", 8, 4)
        t.limb("rope", [(0, -1.12, 1.70), (s * 0.60, -1.98, 0.05)], 0.018, 4)
        t.limb("wood", [(s * 0.58, -1.95, 0), (s * 0.64, -2.02, 0.15)], [0.02, 0.035], 5)
    t.hull("rust", [(0.30 + a, y, z + o) for a, z in ((0, 1.22 - 0.07), (0.30, 0.79 - 0.07)) for y in (0.0, 0.36) for o in (0.036, 0.060)])
    t.hull("blue", [(-0.66 - a, y, z + o) for a, z in ((0, 0.64), (0.22, 0.31)) for y in (0.5, 0.78) for o in (0.036, 0.066)])
    t.hull("canvas", [(x, y, z) for y in (1.28, 1.33) for x, z in ((-1.08, 0), (1.08, 0), (0, 1.64))])
    t.hull("dark", [(x, 1.24, z) for x, z in ((-1.0, 0.0), (1.0, 0.0), (0, 1.5))] + [(0, 1.27, 0.5)])
    t.limb("wood", [(0, -1.16, 0), (0, -1.12, 1.90)], 0.048, 7)
    t.limb("wood", [(0, 1.34, 0.6), (0, 1.34, 1.84)], 0.045, 7)
    rug(t, 0.56, 0.62, 0.0, "blue", "canvas", "teal", 1, False)
    t.limb("rust", [(-0.45, 0.30, 0.17), (0.45, 0.30, 0.17)], 0.15, 10)
    return t


def stall():
    """A trader's table under poles: a cheese, cabbages, glazed jugs, pans and herbs on the beam. Its awning is `cloth_awning`."""
    t, r = start(16)
    for x in (-1.25, 1.25):
        for y, h in ((-0.75, 1.95), (0.75, 2.37)):
            t.limb("wood", [(x, y, 0), (x, y, h)], [0.075, 0.06], 7)
    for y, z in ((0.75, 2.30), (-0.75, 1.89)):
        t.limb("wood", [(-1.32, y, z), (1.32, y, z)], 0.045, 7)
    for i in range(3):
        t.box("pale", -1.10, 1.10, -0.44 + 0.28 * i, -0.175 + 0.28 * i, 0.80, 0.865)
    for x in (-0.92, 0.92):
        t.box("wood", x - 0.06, x + 0.06, -0.38, 0.34, 0, 0.80)
    t.sheet("rust", lambda u, v: (-0.55 + 1.05 * u, -0.455 - 0.025 * math.sin(u * 18), 0.872 * (1 - v) + (0.50 + 0.05 * math.sin(u * 9)) * v), (10, 2), 0.025)
    t.box("rust", -0.55, 0.50, -0.46, 0.40, 0.860, 0.880)
    t.limb("straw", [(-0.28, -0.05, 0.88), (-0.28, -0.05, 1.05)], 0.235, 14)  # the cheese, a wedge cut out of it
    t.hull("dark", [(-0.28 + a, -0.05 + b, z) for a, b in ((0, 0), (0.05, -0.245), (0.20, -0.16)) for z in (0.95, 1.056)])
    t.hull("straw", [(0.06 + a, -0.26 + b, z) for a, b in ((0, 0), (0.22, 0.02), (0.18, 0.14)) for z in (0.88, 1.03)])
    for x, y in ((0.66, -0.26), (0.92, -0.12), (0.72, 0.06)):
        ball(t, "leaf", (x, y, 0.98), 0.125, 0.92, 9)
        for k in range(4):
            a = k * 1.571 + x * 7
            t.hull("moss", [(x + math.cos(a + u) * q, y + math.sin(a + u) * q, z) for u, q, z in ((-0.5, 0.11, 0.90), (0.5, 0.11, 0.90), (-0.5, 0.135, 1.00), (0.5, 0.135, 1.00), (0, 0.155, 1.05))])
    for x, s, p in ((-0.92, 0.44, "glaze"), (-0.70, 0.34, "clay")):
        was = t.m.copy()
        t.m = was @ Matrix.Translation((0, 0, 0.865))
        jug(t, x, 0.02, s, p, "canvas", 2)
        t.m = was
    for i, (x, p) in enumerate(((-0.8, "leaf"), (-0.5, "straw"), (0.35, "leaf"))):  # herbs to dry
        t.limb(p, [(x, 0.70, 2.24), (x, 0.69, 2.05), (x, 0.68, 1.78)], [0.025, 0.06, 0.13], 7)
    for x, q in ((0.72, 0.15), (1.00, 0.12)):
        t.limb("copper", [(x, 0.66, 1.92), (x, 0.73, 1.92)], [q, q * 0.9], 11)
        t.limb("iron", [(x, 0.70, 1.92 + q), (x, 0.72, 2.28)], 0.020, 5)
    sack(t, r, "canvas", "rope", 0.45, 0.62, 0.80)
    return t


def awning():
    """Of the stall: teal and cream, its edge cut in points, a patch on it."""
    t, _ = start(17)
    m = 9
    z = lambda x, y: 2.06 + 0.24 * y + 0.10 * y * y - 0.05 * math.sin((x + 1.45) / 2.9 * math.pi)
    lay = lambda x, up: lambda u, v: (x(u), 0.88 - 1.82 * v, z(x(u), 0.88 - 1.82 * v) + up)
    t.sheet("canvas", lay(lambda u: -1.45 + 2.9 * u, 0.02), (m, 5), 0.04, (0, 0, 1))
    for i in range(m):
        x0, x1 = -1.45 + 2.9 * i / m, -1.45 + 2.9 * (i + 1) / m
        p = "canvas" if i % 2 else "teal"
        if i % 2 == 0:
            t.sheet(p, lay(lambda u: x0 + (x1 - x0) * u, 0.034), (1, 5), 0.03, (0, 0, 1))
        h = z((x0 + x1) / 2, -0.94)
        t.hull(p, [(x, -0.945 - y, w) for x, w in ((x0, h + 0.05), (x1, h + 0.05), (x0, h - 0.10), (x1, h - 0.10), ((x0 + x1) / 2, h - 0.25)) for y in (0, 0.028)])
    t.sheet("rust", lambda u, v: (0.58 + 0.34 * u, 0.30 - 0.36 * v, z(0.58 + 0.34 * u, 0.30 - 0.36 * v) + 0.056), (2, 1), 0.02, (0, 0, 1))
    return t


def shingled(t, r, x0, x1, y, z, deep, drop, rows, n, paint="old", ridge="wood"):
    """A small roof along x, of shingles in rows."""
    for s in (-1, 1):
        for k in range(rows):
            q0, q1 = deep * k / rows, deep * (k + 1.25) / rows
            for i in range(n):
                off = 0.5 * (k % 2)
                a, b = x0 + (x1 - x0) * (i - off) / n + 0.008, x0 + (x1 - x0) * (i + 1 - off) / n - 0.008
                a, b = max(a, x0), min(b, x1)
                if k % 2 and i == n - 1:
                    b = x0 + (x1 - x0) * (i + 1 - off) / n - 0.008
                if b - a < 0.05:
                    continue
                l = r.uniform(-0.035, 0.035)
                t.hull(paint if r.random() > 0.22 else "pale", [(x, y + s * q, z - drop * q / deep + o) for x in (a, b) for q, o in ((q0, 0.0), (q0, 0.035), (q1 + l, 0.02), (q1 + l, 0.075))])
            if k % 2:
                a = x0 + (x1 - x0) * (n - 0.5) / n + 0.008
                t.hull(paint, [(x, y + s * q, z - drop * q / deep + o) for x in (a, x1) for q, o in ((q0, 0.0), (q0, 0.035), (q1, 0.02), (q1, 0.075))])
    t.limb(ridge, [(x0 - 0.06, y, z + 0.03), (x1 + 0.06, y, z + 0.03)], 0.065, 7)


def well():
    """Two courses of stone with a wheel cut into its front, a winch, a bucket on the rim, a small shingled roof."""
    t, r = start(1)
    for k, (n, h) in enumerate(((9, 0.44), (10, 0.34))):
        for i in range(n):
            a = (i + 0.5 * k) / n * math.tau
            t.hewn("stone", r, (math.cos(a) * 0.84, math.sin(a) * 0.84, 0.20 + 0.40 * k), (0.36, 5.1 / n, h), a, 0.02, 0.35, 0.05)
    t.limb("dark", [(0, 0, 0.1), (0, 0, 0.42)], 0.68, 14)
    t.limb("water", [(0, 0, 0.40), (0, 0, 0.44)], 0.66, 14)
    emblem(t, "slate", (0, -1.02, 0.34), 0.24, 0.05)
    for s in (-1, 1):
        t.box("wood", s * 0.98 - 0.075, s * 0.98 + 0.075, -0.08, 0.08, 0.1, 2.10)
        for k in (-1, 1):
            t.limb("wood", [(s * 0.98, 0, 1.62), (s * 0.98, k * 0.40, 2.10)], 0.038, 5)
    t.limb("pale", [(-1.08, 0, 1.45), (1.22, 0, 1.45)], 0.07, 9)
    for i in range(6):
        t.ring("rope", (-0.22 + 0.07 * i, 0, 1.45), 0.088, 0.035, "x", 10, 5)
    t.limb("iron", [(1.20, 0, 1.45), (1.20, -0.28, 1.32), (1.32, -0.28, 1.32)], 0.030, 6)
    t.limb("rope", [(0.05, -0.08, 1.42), (0.34, -0.62, 1.20)], 0.018, 4)
    t.at(0.34, -0.72, 0.78)
    turned(t, "wood", ((0, 0.13), (0.27, 0.175)), n=10)
    for h in (0.06, 0.20):
        belt(t, "iron", ((0, 0.13), (0.27, 0.175)), h - 0.02, h + 0.02, 0.01, 10)
    t.limb("water", [(0, 0, 0.26), (0, 0, 0.28)], 0.14, 9)
    t.limb("iron", [(-0.17, 0, 0.25), (-0.11, 0.02, 0.41), (0, 0.03, 0.46), (0.11, 0.02, 0.41), (0.17, 0, 0.25)], 0.014, 4)
    t.at()
    shingled(t, r, -1.24, 1.24, 0, 2.52, 0.62, 0.50, 3, 7)
    for a in (0.5, 2.4, 4.0):
        plant(t, r, "leaf", math.cos(a) * 1.02, math.sin(a) * 1.0, 1.0, 5)
    return t


def bench():
    """A log to sit on, a bedroll, a pack with a cup hanging on it."""
    t, r = start(22)
    t.limb("bark", [(-0.85, 0.1, 0.20), (0.75, 0.0, 0.20)], [0.205, 0.19], 10)
    for s, x, y in ((-1, -0.85, 0.1), (1, 0.75, 0.0)):
        t.limb("pale", [(x, y, 0.20), (x + s * 0.02, y, 0.20)], 0.165, 10)
        t.limb("wood", [(x + s * 0.02, y, 0.20), (x + s * 0.03, y, 0.20)], 0.085, 8)
    t.limb("bark", [(0.15, 0.10, 0.28), (0.22, 0.24, 0.50)], [0.06, 0.04], 6)
    t.limb("blue", [(-0.37, -0.55, 0.16), (0.43, -0.60, 0.16)], 0.155, 11)
    t.limb("canvas", [(0.43, -0.60, 0.16), (0.44, -0.60, 0.16)], 0.10, 9)
    for x in (-0.18, 0.24):
        t.limb("rope", [(x - 0.03, -0.565, 0.16), (x + 0.03, -0.57, 0.16)], 0.168, 11)
    t.hull("rust", [(0.95 + x, -0.35 + y, z) for x, y, z in ((-0.24, -0.16, 0), (0.24, -0.16, 0), (-0.24, 0.16, 0), (0.24, 0.16, 0), (-0.26, -0.19, 0.24), (0.26, -0.19, 0.24), (-0.20, 0.14, 0.44), (0.20, 0.14, 0.44), (-0.18, -0.12, 0.46), (0.18, -0.12, 0.46))])
    t.hull("canvas", [(0.95 + x, -0.35 + y, z) for x, y, z in ((-0.21, -0.215, 0.26), (0.21, -0.215, 0.26), (-0.20, -0.13, 0.49), (0.20, -0.13, 0.49), (-0.19, 0.14, 0.47), (0.19, 0.14, 0.47), (-0.2, -0.18, 0.26), (0.2, -0.18, 0.26))])
    t.box("copper", 0.92, 0.98, -0.585, -0.56, 0.24, 0.31)
    turned(t, "copper", ((0, 0.045), (0.10, 0.06)), 1.17, -0.52, 0.10, 8)
    return t


def jetty():
    """Out over the water to the camera; its deck 0.15 over the shore. A coil of rope, a small lamp nobody lit."""
    t, r = start(39)
    for i in range(10):
        y = 1.70 - 0.36 * i
        board(t, r, "old" if i % 3 else "wood", (r.uniform(-0.04, 0.04), y, 0.10), (1.46 + r.uniform(-0.14, 0.10), 0.325, 0.075), r.gauss(0, 0.03), 0, i == 6)
        for s in (-1, 1):
            t.limb("iron", [(s * 0.52, y, 0.13), (s * 0.52, y, 0.15)], 0.022, 5)
    for s in (-1, 1):
        t.box("bark", s * 0.52 - 0.06, s * 0.52 + 0.06, -1.75, 1.85, -0.06, 0.065)
        for y in (1.5, 0.2, -1.25):
            t.limb("bark", [(s * 0.74, y, -1.2), (s * 0.73, y, 0.42 + 0.28 * (y < -1))], [0.10, 0.085], 8)
            t.ring("rope", (s * 0.735, y, 0.26), 0.095, 0.022, "z", 9, 4)
    for k in range(3):
        t.ring("rope", (-0.30, 0.85, 0.165 + 0.045 * k), 0.20 - 0.02 * k, 0.030, "z", 13, 5)
    return t


def net():
    """Hung to dry over poles, floats along its edge."""
    t, r = start(19)
    for x in (-1.3, 0.0, 1.3):
        t.limb("bark", [(x, 0.05, 0), (x + 0.04, 0, 1.78 + 0.08 * (x == 0))], [0.075, 0.055], 7)
    t.limb("wood", [(-1.46, 0, 1.64), (1.5, 0, 1.67)], 0.045, 7)
    top = lambda x: 1.63 - 0.16 * abs(math.sin((x + 1.3) * 2.416))
    spot = lambda u, v: (-1.24 + 2.48 * u + (u - 0.5) * 0.16 * v, -0.04 - 0.34 * v ** 1.4 - 0.05 * math.sin(u * 15) * v, top(-1.24 + 2.48 * u) * (1 - v) + 0.24 * v)
    for i in range(13):
        for d in (-1, 1):
            a = i / 12
            pts = [spot(min(1, max(0, a + d * 0.30 * v)), v) for v in (0, 0.33, 0.66, 1.0) if -0.05 < a + d * 0.30 * v < 1.05]
            if len(pts) > 1:
                t.limb("rope", pts, 0.014, 4)
    for v in (0.0, 1.0):
        t.limb("rope", [spot(u / 10, v) for u in range(11)], 0.024, 5)
    for i in range(6):
        x, y, z = spot((i + 0.5) / 6, 1.0)
        ball(t, ("rust", "canvas")[i % 2], (x, y, z), 0.085, 1.0, 8)
    return t


def traps():
    """Baskets for eels, and oars against them."""
    t, r = start(20)
    for x, y, s in ((-0.45, 0.10, 1.0), (0.28, 0.25, 0.84)):
        rows = ((0, 0.33 * s), (0.34 * s, 0.36 * s), (0.66 * s, 0.24 * s), (0.72 * s, 0.17 * s), (0.84 * s, 0.24 * s))
        t.limb("dark", [(x, y, h) for h, _ in rows], [q * 0.90 for _, q in rows], 9)
        for k in range(10):
            a = k * math.tau / 10
            t.limb("straw", [(x + math.cos(a) * q, y + math.sin(a) * q, h) for h, q in rows], 0.024, 4)
        for h in (0.05, 0.25, 0.45, 0.63):
            t.ring("rope", (x, y, h * s), round_(rows, h * s) + 0.008, 0.026, "z", 13, 4)
    for x, k in ((0.72, 0.30), (0.96, 0.34)):
        t.limb("pale", [(x, -0.30, 0.42), (x - k, 0.45, 2.02)], 0.032, 6)
        t.hull("teal" if x < 0.9 else "rust", [(x + a * (1 if z > 0.1 else 0.8) - k * 0.2 * z, -0.42 + 0.30 * z + b, z) for a in (-0.085, 0.085) for z in (0.0, 0.42) for b in (-0.018, 0.018)])
    return t


def round_(rows, h):
    return parts.round_at(rows, h)


# --- low_*: one steps over them ---

def low_face():
    """A builder's face in the grass, asleep: brow, lids, nose and lips in clear planes, his crown of petals about it."""
    t, r = start(50)
    oval = lambda a, b, z, n=18: [(math.cos(k * math.tau / n) * a, math.sin(k * math.tau / n) * b - 0.05, z) for k in range(n)]
    t.hull("stone", oval(0.96, 1.20, -0.05) + oval(0.94, 1.18, 0.10) + oval(0.72, 0.92, 0.20))
    for s in (-1, 1):
        t.hull("stone", [(s * x, y, z) for x, y, z in ((0.07, 0.42, 0.18), (0.07, 0.30, 0.27), (0.42, 0.50, 0.26), (0.72, 0.30, 0.20), (0.66, 0.26, 0.15), (0.40, 0.62, 0.17), (0.40, 0.34, 0.15))])  # brow
        t.hull("stone", [(s * x, y, z) for x, y, z in ((0.17, 0.13, 0.17), (0.38, 0.28, 0.20), (0.62, 0.14, 0.17), (0.38, 0.10, 0.27), (0.38, 0.00, 0.20))])  # a shut lid
        t.limb("dark", [(s * x, y, z) for x, y, z in ((0.17, 0.09, 0.205), (0.30, 0.00, 0.225), (0.46, 0.00, 0.225), (0.62, 0.10, 0.195))], [0.012, 0.022, 0.022, 0.012], 5)
        t.hull("stone", [(s * x, y, z) for x, y, z in ((0.30, -0.20, 0.17), (0.60, -0.10, 0.18), (0.74, -0.30, 0.14), (0.48, -0.56, 0.17), (0.50, -0.28, 0.25))])  # cheek
    t.hull("stone", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.07, 0.36, 0.22), (0.17, -0.26, 0.19), (0.07, -0.28, 0.33), (0.05, 0.20, 0.30))])
    t.hull("stone", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.10, -0.46, 0.25), (0.30, -0.52, 0.18), (0.05, -0.41, 0.18), (0.16, -0.54, 0.22))])
    t.hull("stone", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.11, -0.60, 0.25), (0.25, -0.57, 0.18), (0.10, -0.70, 0.18))])
    t.limb("dark", [(-0.27, -0.535, 0.20), (0, -0.555, 0.225), (0.27, -0.535, 0.20)], [0.010, 0.020, 0.010], 5)
    for i in range(7):
        a = math.pi / 2 + (i - 3) * 0.34
        if i == 5:
            continue
        on = lambda q, k, z: (math.cos(a) * q * 0.94 - math.sin(a) * k, math.sin(a) * q * 1.16 + math.cos(a) * k - 0.05, z)
        t.hull("stone", [on(q, k, z) for q, k in ((0.92, -0.13), (0.92, 0.13), (1.18, -0.16), (1.18, 0.16), (1.46, 0)) for z in (-0.02, 0.13)] + [on(1.1, 0, 0.19)])
    for x, y in ((0.95, -0.55), (-0.90, -0.72), (-1.0, 0.5)):
        plant(t, r, "leaf", x * 0.95, y, 0.9, 5)
    return t


def low_column():
    """Sunk to its upper side, in three pieces, moss in its flutes."""
    t, r = start(51)
    for x, y, l, a in ((-1.35, 0.1, 1.08, 0.05), (0.05, 0.0, 1.30, -0.08), (1.60, 0.28, 0.88, 0.35)):
        t.m = Matrix.Translation((x, y, -0.25)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "Y")
        t.limb("stone", [(0, 0, -l / 2), (0, 0, l / 2)], 0.53, 18)
        for i in range(18):
            b = (i + 0.5) * math.tau / 18
            if math.cos(b) < -0.35:
                t.hull("stone", [(math.cos(b + u) * k, math.sin(b + u) * k, z) for u, k in ((-0.10, 0.515), (0.10, 0.515), (-0.05, 0.565), (0.05, 0.565)) for z in (-l / 2 + 0.06, l / 2 - 0.06)])
    t.at()
    for i in range(5):
        rock(t, r, "stone", (-1.7 + 0.85 * i, r.uniform(-0.82, -0.62), 0), (0.32, 0.26, 0.22), r.uniform(0, 3), 11)
    for x, y in ((-0.72, 0.42), (0.80, -0.38), (1.1, 0.5), (-1.9, -0.3)):
        plant(t, r, "leaf", x, y, 1.0, 6)
    return t


def low_picnic():
    """A blanket in squares, a loaf, a jug, apples, and a lute nobody came back for."""
    t, r = start(52)
    t.box("canvas", -1.08, 1.08, -0.74, 0.74, 0, 0.05)
    for i in range(6):
        for k in range(4):
            if (i + k) % 2 == 0:
                x, y = -1.08 + 0.36 * i, -0.74 + 0.37 * k
                t.box("rust" if k % 2 else "teal", x + 0.01, x + 0.35, y + 0.01, y + 0.36, 0.04, 0.060)
    t.limb("bread", [(-0.66, 0.24, 0.12), (-0.58, 0.25, 0.13), (-0.30, 0.29, 0.14), (-0.22, 0.30, 0.13)], [0.05, 0.10, 0.10, 0.05], 9)
    for i in range(3):
        t.hull("canvas", [(-0.54 + 0.10 * i + a, 0.26 + b, z) for a, b, z in ((0, -0.07, 0.21), (0.03, -0.07, 0.21), (0.03, 0.07, 0.215), (0.06, 0.07, 0.215), (0.02, 0, 0.245), (0.05, 0, 0.245))])
    t.at(-0.52, -0.34, 0.03, 30, 0, 0, 0.32)
    jug(t, 0, 0, 1.0, "glaze", "canvas", 2)
    t.at()
    for x, y in ((-0.12, -0.42), (0.02, -0.30), (-0.14, -0.22)):
        ball(t, "apple", (x, y, 0.09), 0.065, 0.95, 8)
    t.at(0.50, -0.06, 0.04, 30)  # the lute
    oval = lambda a, b, z: [(math.cos(k * math.tau / 14) * a * (1 - 0.18 * math.cos(k * math.tau / 14)), math.sin(k * math.tau / 14) * b, z) for k in range(14)]
    t.hull("wood", oval(0.31, 0.22, 0.13) + oval(0.27, 0.19, 0.03) + oval(0.15, 0.1, -0.01))
    t.hull("pale", oval(0.295, 0.205, 0.145) + oval(0.295, 0.205, 0.12))
    t.limb("dark", [(0.03, 0, 0.14), (0.03, 0, 0.152)], 0.06, 10)
    t.box("bark", -0.20, -0.15, -0.08, 0.08, 0.14, 0.165)
    t.hull("bark", [(x, y, z) for x, w in ((0.20, 0.035), (0.80, 0.026)) for y in (-w, w) for z in (0.12, 0.17)])
    t.hull("bark", [(0.80 + a, b, z) for a, b in ((0, -0.05), (0, 0.05), (0.18, -0.035), (0.18, 0.035)) for z in (0.09, 0.15)])
    for s in (-0.018, 0.018):
        t.limb("bone", [(-0.17, s, 0.172), (0.82, s, 0.178)], 0.006, 4)
    return t


def low_rope():
    """A coil of rope and its anchor."""
    t, r = start(53)
    for z, q in ((0.055, 0.46), (0.145, 0.43), (0.055, 0.34), (0.145, 0.32), (0.055, 0.22)):
        t.ring("rope", (0, 0, z), q, 0.052, "z", 22, 6)
    t.limb("rope", [(0.43, 0.1, 0.06), (0.85, -0.15, 0.05), (1.15, 0.15, 0.05), (1.55, 0.0, 0.05)], 0.048, 6)
    t.limb("iron", [(0.05, -0.72, 0.06), (-0.78, -0.50, 0.06)], [0.042, 0.055], 7)
    t.limb("iron", [(-0.50, -0.12, 0.05), (-0.70, -0.24, 0.06), (-0.80, -0.49, 0.07), (-0.84, -0.76, 0.06), (-0.76, -0.96, 0.05)], [0.02, 0.050, 0.065, 0.050, 0.02], 7)
    for x, y, a in ((-0.52, -0.16, 30), (-0.77, -0.92, -50)):
        t.hull("iron", [(x + math.cos(math.radians(a + b)) * q, y + math.sin(math.radians(a + b)) * q, z) for b, q in ((0, 0.15), (120, 0.09), (240, 0.09)) for z in (0.03, 0.08)])
    t.limb("wood", [(-0.08, -0.90, 0.06), (0.02, -0.52, 0.06)], 0.035, 6)
    t.ring("iron", (0.12, -0.74, 0.06), 0.075, 0.020, "z", 10, 5)
    return t


def low_tools():
    """A spade, a pick, a sieve and a heap of earth: somebody was digging here, and found a tile with the wheel on it."""
    t, r = start(54)
    t.limb("pale", [(-0.86, 0.15, 0.07), (0.30, 0.34, 0.07)], 0.036, 7)
    t.at(0.30, 0.34, 0.07, 9.5)
    t.limb("pale", [(0.0, -0.10, 0), (0.0, 0.10, 0)], 0.034, 6)
    t.at(-0.86, 0.15, 0.06, 189.5)
    t.hull("iron", [(x, y, z) for x, y in ((0, -0.15), (0, 0.15), (0.30, -0.14), (0.30, 0.14), (0.45, 0)) for z in (0.0, 0.035)])
    t.at()
    t.limb("pale", [(-0.60, -0.55, 0.07), (0.55, -0.20, 0.09)], 0.038, 7)
    t.limb("iron", [(0.40, -0.66, 0.05), (0.56, -0.36, 0.11), (0.57, -0.14, 0.11), (0.46, 0.14, 0.05)], [0.012, 0.055, 0.055, 0.016], 6)
    t.ring("wood", (0.98, 0.28, 0.08), 0.35, 0.055, "z", 18, 6)
    t.limb("dark", [(0.98, 0.28, 0.02), (0.98, 0.28, 0.035)], 0.34, 14)
    for k in range(-3, 4):
        w = math.sqrt(0.34 ** 2 - (k * 0.095) ** 2)
        t.limb("rope", [(0.98 + k * 0.095, 0.28 - w, 0.055), (0.98 + k * 0.095, 0.28 + w, 0.055)], 0.011, 4)
        t.limb("rope", [(0.98 - w, 0.28 + k * 0.095, 0.060), (0.98 + w, 0.28 + k * 0.095, 0.060)], 0.011, 4)
    for x, y, a, b, h in ((0.0, 0.85, 1.45, 0.72, 0.24), (-0.55, 0.92, 0.72, 0.55, 0.17), (0.45, 0.72, 0.5, 0.4, 0.14)):
        rock(t, r, "earth", (x, y, 0), (a, b, h * 1.3), 0.1, 18)
    for i in range(7):
        rock(t, r, "earth" if i % 2 else "stone", (r.uniform(-0.8, 0.8), r.uniform(0.35, 0.60), 0), (0.15, 0.13, 0.13), i, 9)
    t.at(-0.98, -0.62, 0.02, 20)
    t.box("glaze", -0.22, 0.22, -0.22, 0.22, 0, 0.05)
    emblem(t, "canvas", (0, 0, 0.05), 0.19, 0.02, "z")
    return t


def low_roots():
    """A tree that was felled, its roots all about; a small door is cut into its foot."""
    t, r = start(55)
    for i in range(8):
        a, l = i * 0.785 + r.uniform(-0.25, 0.25), r.uniform(1.15, 1.85)
        p = [(math.cos(a) * 0.25, math.sin(a) * 0.25, 0.12)]
        for k in range(1, 6):
            a += r.uniform(-0.38, 0.38)
            p.append((p[-1][0] + math.cos(a) * l / 5, p[-1][1] + math.sin(a) * l / 5, (0.10, 0.06, 0.04, 0.0, -0.04)[k - 1]))
        t.limb("bark", p, [0.17, 0.14, 0.11, 0.085, 0.06, 0.02], 7)
        if i % 2:
            a += 0.8
            t.limb("bark", [p[3], (p[3][0] + math.cos(a) * 0.3, p[3][1] + math.sin(a) * 0.3, 0.02), (p[3][0] + math.cos(a + 0.3) * 0.55, p[3][1] + math.sin(a + 0.3) * 0.55, -0.03)], [0.06, 0.045, 0.012], 5)
    t.limb("bark", [(0, 0, 0), (0, 0, 0.18), (0, 0, 0.27)], [0.50, 0.42, 0.40], 13)
    t.limb("pale", [(0, 0, 0.27), (0, 0, 0.29)], 0.345, 13)
    for q in (0.24, 0.13):
        t.ring("wood", (0, 0, 0.29), q, 0.012, "z", 14, 4)
    for x, y, s in ((0.62, -0.55, 0.85), (0.78, -0.40, 0.6), (-0.70, 0.42, 0.7)):  # mushrooms
        t.limb("bone", [(x, y, 0), (x, y, 0.15 * s)], 0.04 * s, 6)
        t.limb("rust", [(x, y, 0.13 * s), (x, y, 0.19 * s), (x, y, 0.25 * s)], [0.15 * s, 0.12 * s, 0.03 * s], 9)
    plant(t, r, "leaf", -0.55, -0.5, 1.0, 6)
    return t


def low_cloth():
    """A banner that fell with its pole; the wheel on it still shows."""
    t, r = start(56)
    t.limb("wood", [(-1.5, 0.35, 0.06), (1.3, 0.55, 0.06)], 0.045, 7)
    ball(t, "copper", (-1.5, 0.35, 0.07), 0.085, 1.0, 8)
    lay = lambda x0, x1, y0, y1, o: lambda u, v: ((lambda x, y: (x + 0.10 * y, y, 0.075 + 0.035 * math.sin(x * 8 + y * 3) + o))(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v))
    t.sheet("teal", lay(-0.95, 0.62, 0.46, -0.86, 0), (12, 6), 0.03, (0, 0, 1))
    for x in (-0.90, 0.47):
        t.sheet("canvas", lay(x, x + 0.10, 0.44, -0.84, 0.014), (1, 6), 0.022, (0, 0, 1))
    t.sheet("canvas", lay(-0.9, 0.57, -0.70, -0.80, 0.014), (12, 1), 0.022, (0, 0, 1))
    emblem(t, "canvas", (-0.18, -0.16, 0.115), 0.34, 0.035, "z")
    for x, y in ((0.9, -0.5), (-1.1, -0.35)):
        plant(t, r, "leaf", x, y, 0.9, 5)
    return t


# --- sets of their own, for all three maps: painted/stones and painted/bones ---

def lone(seed, flat, long):
    t, r = start(seed)
    rock(t, r, "stone", (0, 0, 0), (1.35 * long, 1.15, flat * 1.3), r.random(), 20, 0.28)
    rock(t, r, "stone", (0.66 * long, -0.30, 0), (0.55, 0.48, 0.42), r.random() * 3, 13)
    rock(t, r, "stone", (-0.50 * long, -0.52, 0), (0.28, 0.24, 0.20), r.random() * 3, 11)
    return t


def scree(seed, n):
    """Stones that fell, the great ones by the cliff (y > 0), the small ones far."""
    t, r = start(seed)
    for i in range(n):
        k = i / (n - 1)
        q = 0.95 - 0.68 * k
        rock(t, r, "stone", (r.uniform(-1.0, 1.0) * (0.5 + 0.6 * k), 0.45 - 1.25 * k, 0), (q * 1.2, q, q * 0.95), r.random() * 3, 15 if k < 0.5 else 11)
    return t


def ribs():
    """Of something large that lies half in the ground."""
    t, _ = start(1)
    spine = lambda x: (x, 0.04 * math.sin(x * 2), 0.20 - 0.10 * max(0, x - 0.9) ** 2)
    for i in range(8):
        x = -1.45 + 0.42 * i
        q = 0.17 - 0.010 * max(0, i - 3) ** 1.4
        a, b = spine(x - 0.13), spine(x + 0.13)
        t.limb("bone", [a, b], q, 8)
        t.hull("bone", [(x + u, v, z) for u in (-0.05, 0.05) for v, z in ((-0.07, a[2] + 0.05), (0.07, a[2] + 0.05), (0, a[2] + q + 0.13))])
    for i in range(5):
        x, h = -1.15 + i * 0.52, (0.62, 0.86, 0.94, 0.80, 0.55)[i]
        for s in (-1, 1):
            p = [(x, 0.05 * s, 0.22), (x - 0.05, s * h * 0.55, h * 0.78), (x - 0.03, s * h * 0.90, h * 0.66), (x + 0.03, s * h * 1.0, h * 0.25), (x + 0.08, s * h * 0.88, -0.06)]
            q = [0.085, 0.095, 0.095, 0.085, 0.06]
            if (i, s) in ((3, 1), (1, -1)):
                p, q = p[:3], [0.085, 0.095, 0.07]
            t.limb("bone", p, q, 7)
    return t


def skull():
    """Horned, it looks at whoever comes."""
    t, _ = start(2)
    t.hull("bone", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.30, 0.18, 0.40), (0.27, 0.45, 0.08), (0.36, -0.08, 0.28), (0.20, -0.42, 0.28), (0.14, 0.05, 0.50), (0.26, -0.2, 0.02))])
    t.hull("bone", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.21, -0.30, 0.30), (0.16, -0.78, 0.20), (0.18, -0.74, 0.04), (0.22, -0.25, 0.04), (0.06, -0.72, 0.27))])
    for s in (-1, 1):
        t.limb("dark", [(s * 0.215, -0.14, 0.34), (s * 0.255, -0.20, 0.39)], [0.105, 0.11], 9)
        t.limb("dark", [(s * 0.06, -0.72, 0.18), (s * 0.065, -0.80, 0.20)], 0.040, 7)
        t.hull("bone", [(s * x, y, z) for x, y, z in ((0.12, -0.10, 0.46), (0.36, -0.05, 0.42), (0.34, -0.16, 0.37), (0.13, -0.26, 0.42), (0.22, 0.0, 0.50))])
        t.limb("pale", [(s * 0.26, 0.18, 0.38), (s * 0.44, 0.26, 0.42)], [0.135, 0.125], 9)
        t.limb("old", [(s * 0.42, 0.25, 0.42), (s * 0.72, 0.30, 0.48), (s * 1.02, 0.04, 0.62), (s * 1.06, -0.34, 0.80)], [0.12, 0.105, 0.075, 0.012], 9)
    return t


def bones():
    """Two long ones, crossed, and a few that are left of a hand."""
    t, r = start(3)
    for x, y, a, l, z in ((0, 0, 0.4, 1.25, 0.10), (0.20, 0.42, 2.3, 0.98, 0.12)):
        c, d = math.cos(a), math.sin(a)
        on = lambda u, v: (x + c * u - d * v, y + d * u + c * v, z)
        t.limb("bone", [on(-l / 2, 0), on(-l * 0.36, 0), on(l * 0.36, 0), on(l / 2, 0)], [0.10, 0.065, 0.065, 0.10], 8)
        for e in (-1, 1):
            for k in (-1, 1):
                ball(t, "bone", on(e * l * 0.53, k * 0.075), 0.095, 0.95, 8)
    for i in range(4):
        rx, ry = -0.52 + 0.14 * i, -0.38 - 0.05 * (i % 2)
        t.limb("bone", [(rx, ry, 0.04), (rx + 0.02, ry + 0.17, 0.05)], [0.040, 0.030], 6)
    return t


def hexed():
    """A hexer's mark: a crooked stake, a small skull, two cross sticks with rags."""
    t, r = start(4)
    t.limb("bark", [(0, 0, 0), (0.06, 0, 0.35), (-0.02, 0, 0.76)], [0.075, 0.06, 0.045], 7)
    t.hull("bone", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.11, 0.08, 0.76), (0.135, -0.03, 0.87), (0.06, -0.02, 0.97), (0.055, -0.21, 0.74), (0.10, -0.06, 0.76), (0.06, -0.19, 0.80), (0.07, 0.12, 0.90))])
    for s in (-1, 1):
        t.limb("dark", [(s * 0.065, -0.07, 0.86), (s * 0.075, -0.115, 0.88)], 0.036, 7)
    for z, w in ((0.58, 0.34), (0.36, 0.25)):
        t.limb("wood", [(-w, -0.03, z - 0.05), (w, 0.02, z + 0.04)], [0.032, 0.028], 6)
        for s in (-1, 1):
            t.hull("rust" if z > 0.5 else "blue", [(s * w * 0.86 + a, y, z + b) for a, b in ((-0.055, 0.03), (0.055, 0.03), (-0.045, -0.20), (0.02, -0.30), (0.06, -0.18)) for y in (-0.045, -0.02)])
        t.ring("rope", (0.01, 0, z), 0.07, 0.020, "z", 9, 4)
    return t


STONES = {"stone_a": lambda: lone(31, 0.75, 1.0), "stone_b": lambda: lone(32, 1.0, 1.0), "stone_c": lambda: lone(33, 0.5, 1.4), "scree_a": lambda: scree(41, 8), "scree_b": lambda: scree(42, 6), "scree_c": lambda: scree(43, 10)}
BONES = {"ribs": ribs, "skull": skull, "bones": bones, "totem": hexed}

# name: (make, triangles of a cloth or a heap in it)
ALL = {"well": well, "barrels": barrels, "barrel_lies": barrel_lies, "crates": crates, "crate_open": crate_open, "sacks": sacks, "pots": pots, "sherds": sherds, "signpost": signpost,
       "handcart": handcart, "wheel_lies": wheel_lies, "stall": stall, "cloth_awning": awning, "tent": tent, "net": net, "traps": traps, "campfire": campfire, "bench": bench,
       "banner": banner, "cloth_banner": banner_cloth, "planks": planks, "drums": drums, "milestone": milestone, "lamp_post": lamp_post, "jetty": jetty,
       "low_face": low_face, "low_column": low_column, "low_picnic": low_picnic, "low_rope": low_rope, "low_tools": low_tools, "low_roots": low_roots, "low_cloth": low_cloth}


if __name__ == "__main__":
    import moor_large as large
    import moor_old as old
    crisp.DEEP.update({n: -0.9 for n in old.DEEP})
    SETS = {"props": ({**ALL, **large.REST}, 4096), "large": (large.LARGE, 2048), "stones": (STONES, 1024), "bones": (BONES, 1024), "timber": (large.TIMBER, 1024), "abbey": (large.ABBEY, 2048), "sleeper": (large.SLEEPER, 1024),
            "old": (old.OLD, 2048), "ruin": (old.RUIN, 1024), "temple": (old.TEMPLE, 2048), "hamlet": (old.HAMLET, 2048), "giants": (old.GIANTS, 512), "caps": (old.CAPS, 512),
            "elder": (old.ELDER, 2048), "snags": (old.SNAGS, 512), "nest": (old.NEST, 512)}
    for what in sys.argv[1:] or SETS:
        all_, size = SETS[what]
        crisp.bake_all(what, {n: (f, 0) for n, f in all_.items()}, PAINTS, size, what + ".json" if what in ("props", "large") else None, True)
