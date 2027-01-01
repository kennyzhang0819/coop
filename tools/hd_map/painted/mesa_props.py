"""What desert people and giants have left on the mesa: python3.13 tools/hd_map/painted/mesa_props.py -> art3d/hd/painted_props_mesa/.
As foundry_props.py: `things`, and `lit`, what glows on them. low_*: under 0.35, for one walks over them; cloth_*: blows in the wind.
What stands together: mesa_groups.py. Sizes go to mesa_props.json: [x0, y0, x1, y1, height], y to the south."""
import math
import random
import sys

import crisp
import parts
from parts import ball
from sculpt import Matrix, kit

kit.target("painted_props_mesa")
# top, body, under, edge. The land is pale sand and red rock, so these are darker than the sand and cooler than the rock
PAINTS = {
    "wood": ("#96735a", "#6f5146", "#3a3048", "#bd9a78"), "pale": ("#b3946c", "#876b50", "#473a50", "#d4b88c"),
    "stone": ("#b09c82", "#84726a", "#4a4260", "#d3c2a2"), "sunk": ("#b78f5c", "#8d6748", "#4c3a54", "#d8b680"),
    "clay": ("#a9694c", "#7e4a3e", "#43304c", "#cc9170"), "buff": ("#bb9a78", "#8f7060", "#4b3e58", "#dabf98"),
    "indigo": ("#566a88", "#3c4b6b", "#28304f", "#8396ab"), "teal": ("#5b9a93", "#3e7376", "#28445c", "#8fc2b5"),
    "cream": ("#e3d4b0", "#bfae90", "#6f6276", "#f2e8cc"), "rust": ("#a05f45", "#77443a", "#3e2c48", "#c48a68"),
    "ochre": ("#b18a50", "#886644", "#473750", "#d0ae78"), "bone": ("#ebe0c4", "#c9bb9e", "#75697c", "#f8f0da"),
    "bronze": ("#739080", "#50695f", "#2a3c4c", "#a2bba4"), "brass": ("#ab8a54", "#80633f", "#44364a", "#ceb27c"),
    "dark": ("#4b4652", "#332f40", "#1f1f32", "#6f6874"), "rope": ("#a8926c", "#7f6a50", "#42394c", "#c8b68c"),
    "straw": ("#b3955c", "#8a6e48", "#473b4e", "#d2b981"), "leather": ("#8a5f48", "#65433a", "#372a42", "#b08668"),
    "leaf": ("#7f9f66", "#567a5a", "#2c4c58", "#a9bf84"), "leaf_rib": ("#9db57a", "#6f9064", "#365a5c", "#c3d198"),
    "bloom": ("#dd9a78", "#c2745e", "#6e4258", "#efc09c"), "fruit": ("#c08148", "#9a5c3c", "#4e3148", "#daa570"),
    "date": ("#6e4a42", "#523638", "#302438", "#94695a"), "water": ("#4f8288", "#3a666f", "#263f56", "#7fb0ac"),
    "glow": ("#ffc25a", "#ff9a3a", "#ff7a2a", "#ffe29a"), "ember": ("#e0602c", "#d0522a", "#a03c28", "#f08a40")}
crisp.GRAIN.update({"indigo": -1, "teal": -1, "cream": -1, "rust": -1, "ochre": -1, "clay": -0.6, "straw": 0.5, "bone": -0.8, "stone": -0.5, "sunk": -0.4, "leaf": -0.5})
crisp.PAINTED = {"bronze": 0.45, "dark": 0.0}


class Thing(parts.Thing):
    skins = list(PAINTS)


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


# --- large ---

def tent():
    """A round tent of cloth in two colours, its mouth open: one sees the rug, and a light cushion on it. Ropes to pegs, a ball on its pole."""
    t = Thing()
    n = 12
    rim = lambda i, q: (math.cos((i + 0.5) * math.tau / n) * q, math.sin((i + 0.5) * math.tau / n) * q)
    t.limb("dark", [(0, 0, 0.0), (0, 0, 0.02)], 1.50, 24)
    for i in range(n):
        paint = "indigo" if i % 2 else "cream"
        a, b, c = rim(i, 1), rim(i + 1, 1), ((rim(i, 1)[0] + rim(i + 1, 1)[0]) / 2, (rim(i, 1)[1] + rim(i + 1, 1)[1]) / 2)
        ring = lambda q, z: [(p[0] * q, p[1] * q, z) for p in (a, b)]
        t.hull(paint, [(x, y, z - g) for g in (0, 0.05) for x, y, z in ring(1.84, 1.34) + ring(0.84, 1.92)])
        t.hull(paint, [(x, y, z - g) for g in (0, 0.05) for x, y, z in ring(0.84, 1.92) + ring(0.06, 2.92)])
        t.hull("teal", [(x * k, y * k, z) for k in (1, 0.975) for x, y, z in ring(1.86, 1.37) + ring(1.88, 1.17) + [(c[0] * 1.88, c[1] * 1.88, 1.02)]])
        t.hull("ochre", [(x * k, y * k, z) for k in (1.012, 1.0) for x, y, z in ring(1.87, 1.33) + ring(1.875, 1.27)])
        ang = math.degrees((i + 1) * math.tau / n) % 360
        if abs(ang - 270) > 40:
            t.hull("cream" if i % 2 else "indigo", [(x, y, z) for q in (1.52, 1.46) for z in (0.0, 1.4) for x, y, _ in ring(q, 0)])
            t.hull("teal", [(x, y, z) for q in (1.545, 1.50) for z in (0.16, 0.34) for x, y, _ in ring(q, 0)])
    for s in (-1, 1):  # its mouth, tied back
        t.limb("cream", [(s * 0.86, -1.30, 1.34), (s * 0.84, -1.36, 0.95), (s * 0.98, -1.34, 0.62), (s * 0.90, -1.40, 0.04)], [0.15, 0.12, 0.07, 0.15], 8)
        t.ring("ochre", (s * 0.98, -1.34, 0.62), 0.085, 0.03, "z", 10)
    t.limb("wood", [(0, 0, 2.8), (0, 0, 3.12)], 0.055, 8)
    ball(t, "brass", (0, 0, 3.20), 0.115, 1.0, 10)
    for i in range(6):
        a = math.radians(30 + 60 * i)
        if i == 4:
            continue
        x, y = math.cos(a), math.sin(a)
        t.limb("rope", [(x * 1.80, y * 1.80, 1.32), (x * 2.28, y * 2.28, 0.06)], 0.022, 5)
        t.limb("wood", [(x * 2.24, y * 2.24, 0.0), (x * 2.32, y * 2.32, 0.20)], [0.03, 0.05], 6)
    t.at(0, -1.25, 0.0)
    rug(t, 0.55, 0.72, 0.02, "rust", "cream", "indigo", 1)
    t.at(-0.1, -0.72, 0.16, 20)
    t.hull("ochre", [(x, y, z) for x, y, z in ((-0.30, -0.22, 0), (0.30, -0.22, 0), (-0.30, 0.22, 0), (0.30, 0.22, 0), (-0.2, -0.14, 0.10), (0.2, -0.14, 0.10), (-0.2, 0.14, 0.10), (0.2, 0.14, 0.10), (-0.2, 0, -0.1), (0.2, 0, -0.1))])
    return t


def cart():
    """A caravan cart: a house on four wheels with a striped round roof; its side is let down for a counter with wares."""
    t, r = Thing(), random.Random(3)
    for x in (-0.92, 0.92):
        t.limb("wood", [(x, -0.74, 0.50), (x, 0.74, 0.50)], 0.06, 8)
        for s in (-1, 1):
            t.ring("wood", (x, s * 0.80, 0.50), 0.45, 0.060, "y", 20)
            t.limb("brass", [(x, s * 0.72, 0.50), (x, s * 0.90, 0.50)], 0.11, 10)
            for k in range(4):
                a = k * math.pi / 4 + 0.2
                t.limb("pale", [(x + math.cos(a) * 0.44 * q, s * 0.80, 0.50 + math.sin(a) * 0.44 * q) for q in (-1, 1)], 0.032, 6)
    t.box("wood", -1.50, 1.50, -0.66, 0.66, 0.66, 0.80)
    t.box("dark", -1.32, 1.32, -0.54, 0.54, 0.80, 1.90)
    for i in range(12):  # the back's boards, and the ends'
        x = -1.38 + 0.23 * i
        t.box("teal", x + 0.008, x + 0.222, 0.54, 0.61, 0.80, 1.92)
        if x < -0.72 or x > 0.66:
            t.box("teal", x + 0.008, x + 0.222, -0.61, -0.54, 0.80, 1.92)
    for s in (-1, 1):
        for i in range(5):
            y = -0.59 + 0.236 * i
            t.box("teal", min(s * 1.32, s * 1.39), max(s * 1.32, s * 1.39), y + 0.008, y + 0.228, 0.80, 2.05)
        for y in (-0.60, 0.60):
            t.box("ochre", s * 1.37 - 0.06, s * 1.37 + 0.06, y - 0.06, y + 0.06, 0.74, 2.0)
    for s in (-1, 1):
        t.box("ochre", s * 0.70 - 0.05, s * 0.70 + 0.05, -0.66, -0.56, 0.80, 1.92)
    t.box("ochre", -1.42, 1.42, -0.66, -0.56, 1.86, 1.97)
    m = 7
    for i in range(m):  # the roof, stripe by stripe
        x0, x1 = -1.60 + 3.2 * i / m, -1.60 + 3.2 * (i + 1) / m
        for k in range(6):
            a, b = math.radians(8 + k * 164 / 6), math.radians(8 + (k + 1) * 164 / 6)
            t.hull("indigo" if i % 2 else "cream", [(x, math.cos(c) * 0.86 * q, 1.84 + math.sin(c) * 0.66 * q) for x in (x0, x1) for c in (a, b) for q in (1, 0.93)])
        t.hull("rust", [(x, -0.86 + y, z) for x, z in ((x0, 1.94), (x1, 1.94), (x0, 1.82), (x1, 1.82), ((x0 + x1) / 2, 1.70)) for y in (0, 0.025)])
    t.box("pale", -0.68, 0.68, -1.04, -0.56, 1.14, 1.20)  # the counter
    for s in (-1, 1):
        t.limb("rope", [(s * 0.62, -0.60, 1.80), (s * 0.62, -1.01, 1.20)], 0.016, 5)
    for x, h, q, p in ((-0.48, 0.30, 0.12, "clay"), (-0.20, 0.22, 0.10, "teal"), (0.44, 0.32, 0.11, "buff")):
        turned(t, p, ((0, q * 0.6), (h * 0.35, q), (h * 0.7, q * 0.7), (h * 0.85, q * 0.45), (h, q * 0.6)), x, -0.82, 1.20, 9)
    for i in range(5):
        ball(t, "fruit", (0.05 + 0.10 * (i % 3) + 0.05 * (i // 3), -0.90 + 0.09 * (i // 3), 1.255), 0.055, 1.0, 7)
    t.limb("brass", [(-1.46, -0.72, 1.60), (-1.46, -0.72, 1.84)], [0.09, 0.07], 8)
    t.limb("dark", [(-1.46, -0.72, 1.84), (-1.46, -0.72, 1.90)], [0.10, 0.03], 8)
    for i in range(3):  # steps at its back door
        t.box("wood", -1.84 - 0.13 * i, -1.60 - 0.13 * i, -0.28, 0.28, 0.52 - 0.18 * i, 0.58 - 0.18 * i)
    for s in (-1, 1):
        t.limb("wood", [(1.40, s * 0.34, 0.66), (2.25, s * 0.20, 0.08)], 0.05, 7)
    t.limb("wood", [(2.18, -0.30, 0.12), (2.18, 0.30, 0.12)], 0.045, 7)
    return t


def cart_lit():
    t = Thing()
    t.limb("glow", [(-1.46, -0.72, 1.62), (-1.46, -0.72, 1.83)], [0.10, 0.08], 6)
    return t


def skull():
    """A giant's skull, sunk to the cheek in the sand, a bronze band with a blue stone still round its brow. Somebody has leaned a ladder on it."""
    t, r = Thing(), random.Random(7)
    t.at(0, 0.10, 0.90, -10, -40)
    rows = [(-0.55, 0.92), (-0.25, 1.16), (0.15, 1.30), (0.55, 1.30), (0.95, 1.10), (1.25, 0.78), (1.42, 0.38)]
    t.limb("bone", [(0, 0.25 + 0.06 * i, z) for i, (z, _) in enumerate(rows)], [q for _, q in rows], 16, 1.0)
    t.hull("bone", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((1.02, -0.78, 0.22), (1.10, -0.60, 0.02), (0.40, -1.10, 0.16), (1.00, -0.62, 0.42), (0.36, -1.08, 0.36))])  # the brow
    for s in (-1, 1):
        t.limb("dark", [(s * 0.47, -0.55, -0.16), (s * 0.49, -1.09, -0.20)], [0.30, 0.335], 11)
        t.ring("bone", (s * 0.49, -1.05, -0.20), 0.36, 0.085, "y", 16)
        t.hull("bone", [(s * x, y, z) for x, y, z in ((0.62, -0.98, -0.52), (1.06, -0.66, -0.34), (1.14, -0.30, -0.30), (0.98, -0.42, -0.62), (0.56, -0.86, -0.74), (0.72, -1.05, -0.62))])  # cheek
    t.hull("bone", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.14, -1.18, 0.14), (0.20, -1.12, -0.30), (0.12, -1.30, -0.22))])  # the nose
    for s in (-1, 1):
        t.hull("dark", [(s * x, y, z) for x, z in ((0.03, -0.34), (0.15, -0.62), (0.03, -0.60)) for y in (-1.16, -0.8)])
    t.hull("bone", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.60, -0.95, -0.50), (0.56, -0.98, -0.92), (0.34, -1.10, -0.92), (0.32, -1.10, -0.60), (0.62, -0.1, -0.5), (0.58, -0.1, -0.92))])
    for i in range(8):
        a = (i - 3.5) / 3.5
        if i == 5:
            continue
        x, y = a * 0.50, -1.13 + 0.16 * a * a
        t.hull("cream", [(x + u * 0.062, y + v, z) for u in (-1, 1) for v in (-0.05, 0.08) for z in (-0.86, -1.10)] + [(x, y - 0.065, -0.98)])
    band = [(0, 0.34, 0.40), (0, 0.36, 0.62)]
    t.limb("bronze", band, [1.335, 1.325], 20)
    t.hull("brass", [(x, -1.02 + y, 0.52 + z) for x, z in ((-0.22, 0), (0.22, 0), (0, 0.28), (0, -0.26)) for y in (0.0, -0.05)])
    ball(t, "teal", (0, -1.06, 0.52), 0.12, 1.0, 10)
    t.at(1.38, -0.55, 0, 26, -24)
    for s in (-1, 1):
        t.limb("pale", [(s * 0.20, 0, 0), (s * 0.17, 0, 2.10)], 0.040, 6)
    for i in range(6):
        t.limb("wood", [(-0.23, 0, 0.25 + 0.32 * i), (0.23, 0, 0.25 + 0.32 * i)], 0.030, 6)
    t.at()
    for i in range(7):
        a = r.uniform(3.4, 6.0)
        t.hewn("clay", r, (math.cos(a) * 1.55, math.sin(a) * 1.35, 0.07), (0.34, 0.28, 0.22), r.uniform(0, 3), 0.2, 0.7, 0.15)
    return t


def ribs():
    """His ribs: one walks under them as under a gate. Travellers have tied cloths and a lamp to them."""
    t, r = Thing(), random.Random(9)
    for i in range(8):
        x = -1.85 + 0.53 * i
        z = 0.14 + 0.05 * math.sin(i)
        t.limb("bone", [(x - 0.17, 0.05 * math.sin(i * 2), z), (x + 0.17, 0.05 * math.sin(i * 2), z + 0.02)], 0.25, 9)
        t.hull("bone", [(x + u, v, w) for u in (-0.07, 0.07) for v, w in ((-0.10, 0.3), (0.10, 0.3), (0, 0.62))])
    for i in range(6):
        x = -1.55 + 0.60 * i
        big = 1.0 - 0.055 * abs(i - 2.2) ** 1.6
        for s in (-1, 1):
            path = [(0, 0.16, 0.16), (-0.04, 0.72, 0.28), (-0.06, 1.28, 0.95), (-0.04, 1.38, 1.75), (0.02, 1.08, 2.50), (0.08, 0.56, 2.90)]
            q = [0.16, 0.155, 0.150, 0.130, 0.105, 0.035]
            if (i, s) == (4, -1):  # broken off
                path, q = path[:3] + [(-0.05, 1.37, 1.35)], q[:3] + [0.11]
            if (i, s) == (1, 1):
                path, q = path[:4] + [(-0.02, 1.30, 2.05)], q[:4] + [0.10]
            t.limb("bone", [(x + a, s * y * big, z * big) for a, y, z in path], q, 9)
    for i, s, k, p in ((0, -1, 1.55, "teal"), (2, -1, 1.25, "rust"), (3, 1, 1.9, "indigo"), (5, -1, 1.5, "ochre")):
        x = -1.55 + 0.60 * i
        big = 1.0 - 0.055 * abs(i - 2.2) ** 1.6
        y = s * 1.36 * big
        t.limb(p, [(x - 0.06, y, k - 0.10), (x - 0.05, y, k + 0.10)], 0.165, 9)
        for u in (-0.05, 0.06):
            t.hull(p, [(x + u + a, y + s * 0.15 + b * s, z) for a, z in ((-0.05, k + 0.02), (0.05, k + 0.02), (-0.09 + u, k - 0.58), (0.07 + u, k - 0.50)) for b in (0, 0.03)])
    return t


def idol():
    """A sun of stone with a sleeper's face, fallen from its foot on its back; rays broken off, blue glaze in its rim."""
    t, r = Thing(), random.Random(12)
    t.at(-0.25, 1.30, 0, 6)
    for z0, z1, q in ((0, 0.26, 0.98), (0.26, 0.46, 0.80), (0.46, 0.98, 0.58)):
        t.box("stone", -q, q, -q * 0.62, q * 0.62, z0, z1)
    t.hull("stone", [(x, y, z) for x, z in ((-0.5, 0.98), (0.5, 0.98), (-0.44, 1.34), (-0.05, 1.18), (0.34, 1.06)) for y in (-0.30, 0.30)])
    for i in range(6):
        t.box("teal", -0.52 + 0.175 * i, -0.38 + 0.175 * i, -0.385, -0.34, 0.60, 0.84)
    t.at(0.22, -0.42, 0.50, 14, -62)  # face to -y, now to the sky
    oval = lambda q, y: [(math.cos(k * math.tau / 20) * q, y, math.sin(k * math.tau / 20) * q) for k in range(20)]
    t.hull("sunk", oval(1.16, 0.16) + oval(1.16, -0.10) + oval(1.08, -0.16))
    for k in range(20):
        a, b = (k + 0.08) * math.tau / 20, (k + 0.92) * math.tau / 20
        t.hull("teal" if k % 2 else "cream", [(math.cos(c) * q, y, math.sin(c) * q) for c in (a, b) for q in (0.86, 1.04) for y in (-0.12, -0.19)])
    for k in range(12):
        if k in (2, 9, 10):
            continue
        a = k * math.tau / 12
        w = 0.235 if k % 2 else 0.19
        long = 1.66 if k % 2 == 0 else 1.46
        t.hull("sunk", [(math.cos(a + s * w) * 1.10, y, math.sin(a + s * w) * 1.10) for s in (-1, 1) for y in (-0.10, 0.12)] + [(math.cos(a) * long, y, math.sin(a) * long) for y in (-0.02, 0.06)])
    t.hull("sunk", oval(0.80, -0.10) + oval(0.72, -0.26) + oval(0.45, -0.33))  # the face
    for s in (-1, 1):
        t.hull("sunk", [(s * x, y, z) for x, z in ((0.07, 0.30), (0.10, 0.20), (0.56, 0.26), (0.34, 0.42)) for y in (-0.22, -0.42)])
        t.limb("dark", [(s * x, -0.345 + 0.05 * (x > 0.5), z) for x, z in ((0.15, 0.10), (0.24, 0.045), (0.36, 0.035), (0.50, 0.11))], [0.016, 0.032, 0.032, 0.016], 6)
        ball(t, "rust", (s * 0.47, -0.275, -0.16), 0.13, 0.9, 10)
    t.hull("sunk", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.05, -0.30, 0.30), (0.13, -0.30, -0.14), (0.07, -0.50, -0.10))])
    t.limb("dark", [(x, -0.33, z) for x, z in ((-0.26, -0.30), (-0.12, -0.38), (0.12, -0.38), (0.26, -0.30))], [0.014, 0.032, 0.032, 0.014], 6)
    t.at()
    for x, y, a, q in ((-1.72, -0.55, 40, 0.9), (-1.35, -1.50, 200, 0.8), (1.80, -1.20, -60, 0.8)):  # rays that broke off
        t.at(x, y, 0.07, a, 8, 0, q)
        t.hull("sunk", [(u, v, w) for u, v in ((-0.26, 0), (0.26, 0), (0.04, 0.66)) for w in (-0.1, 0.13)])
    t.at()
    for i in range(8):
        t.hewn("stone", r, (r.uniform(-1.6, 1.6), r.uniform(0.0, 0.55) + (0.5 if i % 2 else -1.9), 0.06), (0.28, 0.24, 0.20), r.uniform(0, 3), 0.3, 0.7, 0.2)
    return t


def totem():
    """Three beasts on one another, cut from a trunk and painted: a toad, a jackal, a bird with its wings spread."""
    t, r = Thing(), random.Random(5)
    stone_ring(t, r, "stone", 0.72, 0.22, 7, 0.34)
    t.limb("wood", [(0, 0, 0), (0, 0, 3.0)], [0.40, 0.34], 10)
    # the toad
    t.hull("teal", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.58, -0.46, 0.20), (0.62, 0.34, 0.20), (0.56, -0.56, 0.56), (0.60, 0.36, 0.84), (0.46, -0.40, 0.96), (0.44, 0.30, 1.00))])
    t.hull("cream", [(s * x, y, z) for s in (-1, 1) for x, z in ((0.52, 0.50), (0.50, 0.60), (0.20, 0.44)) for y in (-0.60, -0.50)])
    for s in (-1, 1):
        ball(t, "ochre", (s * 0.34, -0.44, 0.98), 0.17, 1.0, 10)
        ball(t, "dark", (s * 0.35, -0.57, 1.01), 0.075, 1.0, 8)
        t.hull("teal", [(s * x, y, z) for x, y, z in ((0.50, -0.50, 0.18), (0.82, -0.62, 0.18), (0.66, -0.30, 0.18), (0.56, -0.44, 0.46), (0.74, -0.52, 0.28))])
    # the jackal
    t.hull("ochre", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.42, -0.34, 1.10), (0.44, 0.32, 1.10), (0.44, -0.40, 1.66), (0.42, 0.30, 1.78), (0.30, -0.38, 1.80))])
    t.hull("ochre", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.20, -0.36, 1.18), (0.22, -0.36, 1.52), (0.11, -0.86, 1.20), (0.11, -0.84, 1.34))])
    t.hull("dark", [(s * 0.08, y, z) for s in (-1, 1) for y, z in ((-0.92, 1.28), (-0.92, 1.36), (-0.78, 1.38), (-0.80, 1.28))])
    for s in (-1, 1):
        t.hull("rust", [(s * x, y, z) for x, z in ((0.20, 1.74), (0.50, 1.70), (0.48, 2.20)) for y in (-0.26, -0.12)])
        t.hull("dark", [(s * x, -0.39 + y, z) for x, z in ((0.16, 1.56), (0.36, 1.66), (0.34, 1.52)) for y in (-0.03, 0.05)])
    # the bird
    t.hull("indigo", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.36, -0.30, 2.10), (0.38, 0.30, 2.10), (0.38, -0.34, 2.70), (0.38, 0.30, 2.80), (0.22, -0.22, 3.02), (0.22, 0.22, 3.05))])
    t.hull("ochre", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.14, -0.30, 2.74), (0.15, -0.30, 2.50), (0.02, -0.82, 2.38), (0.07, -0.60, 2.66))])
    for s in (-1, 1):
        t.limb("cream", [(s * 0.22, -0.28, 2.74), (s * 0.24, -0.36, 2.75)], 0.12, 10)
        t.limb("dark", [(s * 0.23, -0.34, 2.74), (s * 0.245, -0.39, 2.75)], 0.055, 8)
        for k, (p, l, z) in enumerate((("indigo", 1.34, 2.74), ("teal", 1.16, 2.52), ("cream", 0.94, 2.32))):
            t.hull(p, [(s * x, y, h) for x, h in ((0.30, z - 0.16), (0.30, z + 0.10), (l, z + 0.20 - 0.03 * k), (l + 0.06, z - 0.03), (l - 0.16, z - 0.14)) for y in (0.02 - 0.05 * k, 0.09 - 0.05 * k)])
        t.hull("rust", [(s * x, y, z) for x, z in ((0.06, 2.98), (0.16, 2.98), (0.20 - 0.1 * s, 3.36)) for y in (-0.06, 0.10)])
    return t


def axe():
    """A giant's axe, where he let it fall: its head half in the ground, its haft as a mast. People bring bowls to it."""
    t, r = Thing(), random.Random(15)
    t.at(-0.25, 0.25, 0.46, 0, 0, 17)
    t.limb("wood", [(0, 0, -0.5), (0, 0, 1.4), (0.03, 0, 3.10)], [0.15, 0.13, 0.15], 10)
    for i in range(7):
        t.limb("leather", [(0.01 * i / 3, 0, 1.55 + 0.165 * i), (0.01 * i / 3, 0, 1.70 + 0.165 * i)], [0.170, 0.158], 10)
    t.limb("bronze", [(0.03, 0, 3.02), (0.03, 0, 3.22)], [0.19, 0.21], 10)
    edge = [(1.16, 0.80), (1.34, 0.42), (1.38, 0.0), (1.30, -0.50)]
    for s in (-1, 1):  # two blades
        t.hull("bronze", [(s * x, y, z) for x, z, d in ((0.10, 0.34, 0.15), (0.10, -0.26, 0.15), (0.72, 0.46, 0.08), (0.72, -0.34, 0.08)) for y in (-d, d)])
        for (x0, z0), (x1, z1) in zip(edge, edge[1:]):
            t.hull("bronze", [(s * x, y, z) for x, z, d in ((0.70, 0.46 * z0 / 0.8 if z0 > 0 else 0.34 * z0 / 0.5, 0.085), (0.70, 0.46 * z1 / 0.8 if z1 > 0 else 0.34 * z1 / 0.5, 0.085), (x0, z0, 0.02), (x1, z1, 0.02)) for y in (-d, d)])
        t.hull("teal", [(s * x, y, z) for x, z in ((0.34, 0.24), (0.34, -0.18), (0.62, 0.03)) for y in (-0.15, 0.15)])
    t.box("brass", -0.20, 0.20, -0.19, 0.19, -0.30, 0.38)
    for z, p in ((2.86, "rust"), (1.42, "teal")):
        t.limb(p, [(0.02, 0, z - 0.06), (0.02, 0, z + 0.07)], 0.19, 10)
        for a in (-0.10, 0.06):
            t.hull(p, [(a + q, -0.17 - y, w) for q, w in ((-0.05, z), (0.05, z), (-0.10 + a, z - 0.62), (0.05 + a, z - 0.56)) for y in (0, 0.03)])
    t.at()
    for i in range(9):
        a = i * 0.72
        t.hewn("clay" if i % 3 else "stone", r, (math.cos(a) * 1.15 - 0.1, math.sin(a) * 0.62 + 0.1, 0.07), (0.40, 0.32, 0.26), r.uniform(0, 3), 0.2, 0.6, 0.15)
    for x, y, p, q in ((0.35, -0.85, "teal", 0.20), (-0.20, -0.98, "buff", 0.17)):
        rows = ((0, q * 0.5), (0.05, q * 0.8), (0.16, q))
        turned(t, p, rows, x, y, 0, 11)
        turned(t, "fruit" if p == "teal" else "date", ((0.10, q * 0.7), (0.20, q * 0.55)), x, y, 0, 8)
    return t


# --- middle ---

def awning():
    """A trader's roof: a striped cloth that sags between four poles; under it bolts of cloth and melons on a low board."""
    t = Thing()
    high = lambda x, y: 1.72 + 0.34 * (y + 0.85) / 1.7 - 0.16 * math.sin(math.pi * (x + 1.3) / 2.6) * math.sin(math.pi * (y + 0.85) / 1.7)
    for x in (-1.24, 1.24):
        for y in (-0.80, 0.80):
            t.limb("wood", [(x * 1.06, y * 1.10, 0), (x, y, high(x, y) + 0.16)], 0.048, 7)
    m = 7
    cloth = lambda x, up: lambda u, v: (x(u), 0.87 - 1.74 * v, high(x(u), 0.87 - 1.74 * v) + up)
    t.sheet("cream", cloth(lambda u: -1.32 + 2.64 * u, 0), (m, 6), 0.04, (0, 0, 1))
    for i in range(m):
        p = "teal" if i % 2 == 0 else "cream"
        x0, x1 = -1.32 + 2.64 * i / m, -1.32 + 2.64 * (i + 1) / m
        if i % 2 == 0:
            t.sheet(p, cloth(lambda u: x0 + (x1 - x0) * u, 0.014), (1, 6), 0.03, (0, 0, 1))
        z = high((x0 + x1) / 2, -0.85)
        t.hull(p, [(x, -0.89 + y, w) for x, w in ((x0, high(x0, -0.85) + 0.02), (x1, high(x1, -0.85) + 0.02), (x0, z - 0.13), (x1, z - 0.13), ((x0 + x1) / 2, z - 0.25)) for y in (0, 0.03)])
    t.box("pale", -1.00, 1.00, -0.62, 0.20, 0.34, 0.41)
    for x in (-0.85, 0.85):
        t.box("wood", x - 0.06, x + 0.06, -0.55, 0.14, 0, 0.35)
    for i, p in enumerate(("indigo", "rust", "ochre", "cream")):
        t.limb(p, [(-0.72 + 0.20 * i, -0.58, 0.50), (-0.72 + 0.20 * i, 0.12, 0.50)], 0.095, 10)
    t.limb("teal", [(-0.60, -0.55, 0.67), (-0.60, 0.10, 0.67)], 0.095, 10)
    for x, y, z in ((0.30, -0.40, 0.53), (0.58, -0.36, 0.53), (0.42, -0.12, 0.53), (0.45, -0.32, 0.71)):
        ball(t, "leaf", (x, y, z), 0.14, 0.92, 10)
    return t


JAR = ((0, 0.16), (0.10, 0.25), (0.42, 0.40), (0.74, 0.38), (0.98, 0.22), (1.08, 0.15), (1.20, 0.155), (1.26, 0.20))
POT = ((0, 0.20), (0.08, 0.28), (0.30, 0.40), (0.52, 0.37), (0.66, 0.25), (0.70, 0.27))


def jars():
    """Three jars: a tall one with two ears, a round one under a cloth, one that fell and lost its rim. Painted belts of teal and cream."""
    t = Thing()
    t.at(-0.42, 0.25)
    turned(t, "clay", JAR, n=14)
    belt(t, "cream", JAR, 0.56, 0.78, n=14)
    teeth(t, "indigo", JAR, 0.57, 0.77, 9, 0.026)
    belt(t, "teal", JAR, 0.84, 0.92, n=14)
    t.limb("dark", [(0, 0, 1.25), (0, 0, 1.268)], 0.155, 12)
    for s in (-1, 1):
        t.limb("clay", [(s * 0.14, 0, 1.14), (s * 0.34, 0, 1.16), (s * 0.38, 0, 0.98), (s * 0.28, 0, 0.84)], 0.035, 7)
    t.at(0.46, 0.10, 0, 0, 0, 0, 1.1)
    turned(t, "buff", POT, n=14)
    belt(t, "teal", POT, 0.24, 0.40, n=14)
    teeth(t, "cream", POT, 0.25, 0.39, 10, 0.024, False)
    t.limb("cream", [(0, 0, 0.60), (0, 0, 0.72), (0, 0, 0.76)], [0.315, 0.24, 0.16], 10)
    t.ring("rope", (0, 0, 0.68), 0.262, 0.024, "z", 14)
    t.at(0.06, -0.38, 0.27, 236, 0, 74, 0.80)
    fallen = JAR[:5] + ((1.02, 0.20),)
    turned(t, "clay", fallen, n=12)
    belt(t, "teal", fallen, 0.50, 0.66, n=12)
    t.limb("dark", [(0, 0, 1.0), (0, 0, 1.03)], 0.165, 10)
    t.at()
    for x, y, a in ((0.66, -0.66, 20), (0.80, -0.44, 80), (0.52, -0.85, 140)):
        t.at(x, y, 0.02, a, 14)
        t.hull("clay", [(u, v, w) for u, v in ((-0.11, -0.07), (0.10, -0.09), (0.02, 0.11)) for w in (0, 0.035)])
    return t


def loom():
    """An upright loom: half a rug is done, and its pattern climbs; a stool before it, balls of wool in a basket."""
    t = Thing()
    for s in (-1, 1):
        t.limb("wood", [(s * 1.02, 0.25, 0), (s * 1.00, 0.34, 2.15)], [0.085, 0.07], 8)
        t.limb("wood", [(s * 1.02, 0.95, 0), (s * 1.00, 0.36, 1.75)], 0.05, 7)
        t.box("wood", s * 1.02 - 0.10, s * 1.02 + 0.10, 0.05, 1.05, 0, 0.09)
    for z, q in ((0.30, 0.085), (1.95, 0.085)):
        t.limb("pale", [(-1.18, 0.25 + 0.04 * z, z), (1.18, 0.25 + 0.04 * z, z)], q, 9)
    back = lambda z: 0.17 + 0.04 * z
    for i in range(17):
        x = -0.80 + 0.1 * i
        t.hull("cream", [(x + u, back(z) + y, z) for u in (-0.014, 0.014) for z in (0.3, 1.96) for y in (0.0, 0.022)])
    done = 1.28
    slab = lambda p, pts, out: t.hull(p, [(x, back(z) + y, z) for x, z in pts for y in (-out, 0.02)])
    slab("rust", ((-0.84, 0.34), (0.84, 0.34), (-0.84, done - 0.06), (0.30, done + 0.03), (0.84, done - 0.02)), 0.030)
    for z0, z1, p in ((0.40, 0.48, "cream"), (0.52, 0.56, "indigo"), (1.04, 1.08, "indigo"), (1.11, 1.19, "cream")):
        slab(p, ((-0.84, z0), (0.84, z0), (-0.84, z1), (0.84, z1)), 0.042)
    for i in range(3):
        x = -0.55 + 0.55 * i
        for q, p, o in ((1.0, "cream", 0.042), (0.72, "teal", 0.052), (0.36, "ochre", 0.062)):
            slab(p, ((x - 0.25 * q, 0.80), (x + 0.25 * q, 0.80), (x, 0.80 + 0.21 * q), (x, 0.80 - 0.21 * q)), o)
    t.limb("pale", [(-0.95, back(1.45) - 0.05, 1.45), (0.95, back(1.45) - 0.05, 1.45)], 0.032, 7)
    t.limb("teal", [(0.05, back(1.33) - 0.05, 1.33), (0.38, back(1.33) - 0.05, 1.33)], [0.045, 0.045], 8)
    t.box("pale", -0.42, 0.26, -0.72, -0.34, 0.36, 0.43)
    for x in (-0.34, 0.18):
        for y in (-0.66, -0.40):
            t.limb("wood", [(x * 1.1, y, 0), (x, y, 0.37)], 0.034, 6)
    basket = ((0, 0.20), (0.16, 0.27), (0.26, 0.28))
    t.at(0.80, -0.52)
    turned(t, "straw", basket, n=12)
    t.ring("pale", (0, 0, 0.26), 0.28, 0.035, "z", 16)
    for x, y, p in ((-0.10, -0.06, "teal"), (0.10, -0.05, "cream"), (0.0, 0.11, "indigo")):
        ball(t, p, (x, y, 0.32), 0.115, 1.0, 9)
    return t


def well():
    """A well of hewn stones with glazed tiles between, a winch with a crank, its bucket on the rim, a small roof of palm boards."""
    t, r = Thing(), random.Random(21)
    for i in range(11):
        a = i * math.tau / 11
        t.hewn("stone", r, (math.cos(a) * 0.80, math.sin(a) * 0.80, 0.26), (0.32, 0.47, 0.54), a, 0.02, 0.3, 0.05)
        t.hewn("buff", r, (math.cos(a + 0.28) * 0.81, math.sin(a + 0.28) * 0.81, 0.60), (0.38, 0.48, 0.17), a + 0.28, 0.02, 0.3, 0.05)
        b = a + 0.285
        t.hull("teal", [(math.cos(b + u) * q, math.sin(b + u) * q, z) for u in (-0.10, 0.10) for q in (0.90, 0.985) for z in (0.22, 0.40)])
    t.limb("water", [(0, 0, 0.20), (0, 0, 0.34)], 0.70, 18)
    for s in (-1, 1):
        t.box("wood", s * 0.98 - 0.075, s * 0.98 + 0.075, -0.08, 0.08, 0.0, 2.05)
        t.limb("wood", [(s * 0.98, 0.0, 1.45), (s * 0.98, -0.34, 2.02)], 0.04, 6)
        t.limb("wood", [(s * 0.98, 0.0, 1.45), (s * 0.98, 0.34, 2.02)], 0.04, 6)
    t.limb("pale", [(-1.06, 0, 1.34), (1.20, 0, 1.34)], 0.085, 10)
    for i in range(6):
        t.ring("rope", (-0.24 + 0.07 * i, 0, 1.34), 0.10, 0.036, "x", 12)
    t.limb("wood", [(1.20, 0, 1.34), (1.20, -0.30, 1.18)], 0.036, 6)
    t.limb("wood", [(1.16, -0.30, 1.18), (1.42, -0.30, 1.18)], 0.042, 7)
    t.limb("rope", [(0.05, -0.10, 1.30), (0.22, -0.50, 1.06)], 0.018, 5)
    for s in (-1, 1):  # the roof's boards
        for i in range(8):
            x = -1.24 + 0.31 * i
            l = 0.44 + r.uniform(-0.05, 0.05)
            t.hull("straw" if (i + s) % 3 else "pale", [(x + u, s * y, z) for u in (0.012, 0.298) for y, z in ((0.0, 2.30), (0.0, 2.36), (l, 2.02), (l, 2.08))])
    t.limb("wood", [(-1.30, 0, 2.36), (1.30, 0, 2.36)], 0.055, 8)
    t.at(0.22, -0.72, 0.69)
    bucket = ((0, 0.13), (0.28, 0.18))
    turned(t, "wood", bucket, n=10)
    for h in (0.07, 0.21):
        belt(t, "bronze", bucket, h - 0.02, h + 0.02, 0.01, 10)
    t.limb("water", [(0, 0, 0.27), (0, 0, 0.29)], 0.145, 10)
    t.limb("bronze", [(-0.17, 0, 0.26), (-0.12, 0.02, 0.44), (0, 0.03, 0.50), (0.12, 0.02, 0.44), (0.17, 0, 0.26)], 0.016, 5)
    return t


def saddles():
    """Two pack saddles on a beam, as if beasts of burden stood there: patterned blankets, bags, tassels, a rolled rug."""
    t = Thing()
    for s in (-1, 1):
        for k in (-1, 1):
            t.limb("wood", [(s * 1.15, k * 0.42, 0), (s * 1.15, -k * 0.10, 1.10)], 0.055, 7)
    t.limb("wood", [(-1.35, 0, 1.0), (1.35, 0, 1.0)], 0.11, 9)
    for n, (x, main, mark, bag) in enumerate(((-0.58, "indigo", "cream", "leather"), (0.58, "rust", "teal", "buff"))):
        over = lambda w, a, out: [(x + u, math.sin(a) * (0.26 + out), 1.0 + math.cos(a) * (0.26 + out)) for u in (-w, w)]
        for k in range(6):  # over the beam
            a, b = math.radians(-96 + 32 * k), math.radians(-96 + 32 * (k + 1))
            t.hull(main, over(0.44, a, 0) + over(0.44, b, 0) + over(0.44, a, -0.04) + over(0.44, b, -0.04))
        for s in (-1, 1):
            side = lambda p, u0, u1, z0, z1, o: t.hull(p, [(x + u, s * (0.255 + o + 0.10 * (1 - z)), z) for u in (u0, u1) for z in (z0, z1)] + [(x + u, s * (0.22 + 0.10 * (1 - z)), z) for u in (u0, u1) for z in (z0, z1)])
            side(main, -0.44, 0.44, 0.34, 1.0, 0)
            side(mark, -0.44, 0.44, 0.38, 0.47, 0.012)
            side("ochre", -0.44, 0.44, 0.50, 0.53, 0.012)
            for i in range(7):
                u = -0.40 + 0.133 * i
                t.hull("ochre", [(x + u + a, s * (0.325 + b), z) for a in (-0.028, 0.028) for b in (-0.012, 0.014) for z in (0.22, 0.35)])
            t.hull(bag, [(x + u * q, s * y, z) for u in (-1, 1) for q, y, z in ((0.22, 0.34, 0.92), (0.30, 0.36, 0.52), (0.24, 0.62, 0.56), (0.28, 0.56, 0.80), (0.20, 0.46, 0.94))])
            t.hull("leather" if n else "pale", [(x + u * q, s * y, z) for u in (-1, 1) for q, y, z in ((0.235, 0.33, 0.95), (0.25, 0.58, 0.86), (0.18, 0.635, 0.70), (0.22, 0.48, 0.97))])
            t.box("brass", x - 0.04, x + 0.04, min(s * 0.60, s * 0.66), max(s * 0.60, s * 0.66), 0.66, 0.74)
        for q in (-0.30, 0.30):  # its two horns
            t.hull("wood", [(x + q + u, s * y, z) for u in (-0.045, 0.045) for s in (-1, 1) for y, z in ((0.24, 1.18), (0.16, 1.18), (0.10, 1.46), (0.05, 1.46))])
            ball(t, "brass", (x + q, 0, 1.50), 0.065, 1.0, 8)
    t.limb("cream", [(-0.86, 0.02, 1.38), (-0.30, 0.02, 1.38)], 0.12, 11)
    for q in (-0.70, -0.46):
        t.limb("leather", [(q - 0.03, 0.02, 1.38), (q + 0.03, 0.02, 1.38)], 0.130, 11)
    return t


def cactus():
    """An old pillar cactus with two arms, a fat round one and a flat one beside it, all of them in flower."""
    t, r = Thing(), random.Random(6)

    def pillar(path, q, n=8):
        t.limb("leaf", path, [q * 0.92] * (len(path) - 1) + [q * 0.55], 10)
        ribs_ = []
        for k in range(n):
            a = k * math.tau / n
            pts = []
            for i, (x, y, z) in enumerate(path):
                p0, p1 = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
                d = [p1[j] - p0[j] for j in range(3)]
                l = math.sqrt(sum(c * c for c in d))
                d = [c / l for c in d]
                side = (d[2], 0, -d[0])  # the pillars bend in the plane of x and z
                f = (0.60 if i == len(path) - 1 else 1.0) * q * 0.90
                pts.append((x + side[0] * math.cos(a) * f, y + math.sin(a) * f, z + side[2] * math.cos(a) * f))
            ribs_.append(pts)
        for pts in ribs_:
            t.limb("leaf_rib", pts, q * 0.20, 4)

    def flower(x, y, z, q=0.10, paint="bloom"):
        for k in range(5):
            a = k * math.tau / 5
            t.hull(paint, [(x, y, z), (x + math.cos(a - 0.5) * q, y + math.sin(a - 0.45) * q, z + q * 0.45), (x + math.cos(a + 0.45) * q, y + math.sin(a + 0.45) * q, z + q * 0.45), (x + math.cos(a) * q * 1.5, y + math.sin(a) * q * 1.5, z + q * 0.62), (x, y, z + 0.05)])
        ball(t, "ochre", (x, y, z + q * 0.45), q * 0.42, 1.0, 7)
    pillar([(0, 0.20, 0), (0, 0.20, 0.9), (0.02, 0.20, 1.9), (0.02, 0.20, 2.62), (0.02, 0.20, 2.82)], 0.30)
    pillar([(0.12, 0.20, 1.05), (0.55, 0.20, 1.10), (0.74, 0.20, 1.34), (0.76, 0.20, 1.92), (0.76, 0.20, 2.06)], 0.185, 7)
    pillar([(-0.12, 0.20, 1.45), (-0.48, 0.20, 1.50), (-0.64, 0.20, 1.72), (-0.66, 0.20, 2.26), (-0.66, 0.20, 2.38)], 0.165, 7)
    flower(0.02, 0.20, 2.82, 0.13)
    flower(-0.14, 0.06, 2.76, 0.09)
    flower(0.76, 0.18, 2.07, 0.10)
    flower(-0.66, 0.18, 2.39, 0.09)
    ball(t, "leaf", (-0.62, -0.55, 0.28), 0.34, 0.92, 12)
    for k in range(11):
        a = k * math.tau / 11
        t.limb("leaf_rib", [(-0.62 + math.cos(a) * 0.345 * math.cos(e), -0.55 + math.sin(a) * 0.345 * math.cos(e), 0.28 + 0.325 * math.sin(e)) for e in (-0.6, 0.0, 0.5, 0.95, 1.3)], [0.03, 0.036, 0.034, 0.028, 0.018], 5)
    flower(-0.62, -0.55, 0.59, 0.11)
    for x, y, z, a, q in ((0.52, -0.58, 0.26, 10, 0.27), (0.74, -0.52, 0.58, 32, 0.20), (0.34, -0.50, 0.60, -24, 0.21), (0.50, -0.54, 0.84, 6, 0.15)):
        t.at(x, y, z, a * 0.4, 0, a)
        t.hull("leaf", [(math.cos(k * 0.5236) * q * w, v, math.sin(k * 0.5236) * q * 1.18 * w) for k in range(12) for w, v in ((1, 0), (0.86, 0.055), (0.86, -0.055))])
        for k in range(5):
            b = k * 1.257
            t.limb("cream", [(math.cos(b) * q * 0.5, -0.05, math.sin(b) * q * 0.6), (math.cos(b) * q * 0.5, -0.085, math.sin(b) * q * 0.6)], [0.018, 0.004], 5)
    t.at()
    flower(0.53, -0.56, 1.00, 0.08, "ochre")
    flower(0.86, -0.52, 0.80, 0.07, "ochre")
    for i in range(5):
        a = r.uniform(0, math.tau)
        t.hewn("clay", r, (math.cos(a) * 0.75, math.sin(a) * 0.55 - 0.1, 0.05), (0.26, 0.22, 0.17), r.uniform(0, 3), 0.2, 0.7, 0.15)
    return t


def brazier():
    """A bronze bowl of embers on three legs with lion's feet."""
    t, r = Thing(), random.Random(2)
    rows = ((0.72, 0.16), (0.80, 0.34), (0.96, 0.50), (1.10, 0.56), (1.16, 0.60))
    turned(t, "bronze", rows, n=16)
    belt(t, "brass", rows, 1.02, 1.17, 0.018, 16)
    t.limb("dark", [(0, 0, 1.12), (0, 0, 1.175)], 0.53, 16)
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        c, s = math.cos(a), math.sin(a)
        t.limb("bronze", [(c * 0.40, s * 0.40, 0.90), (c * 0.52, s * 0.52, 0.62), (c * 0.40, s * 0.40, 0.34), (c * 0.56, s * 0.56, 0.08)], [0.055, 0.060, 0.045, 0.060], 7)
        ball(t, "brass", (c * 0.58, s * 0.58, 0.075), 0.10, 0.8, 8)
    t.ring("bronze", (0, 0, 0.36), 0.38, 0.026, "z", 16)
    for i in range(13):
        a, q = i * 2.4, 0.10 + 0.032 * i
        t.hewn("dark", r, (math.cos(a) * q, math.sin(a) * q, 1.23 - 0.12 * q), (0.19, 0.17, 0.15), r.uniform(0, 3), 0.4, 0.8, 0.2)
    return t


def brazier_lit():
    t, r = Thing(), random.Random(8)
    t.limb("ember", [(0, 0, 1.16), (0, 0, 1.20), (0, 0, 1.24)], [0.50, 0.42, 0.2], 12)
    for i in range(5):
        a, q = i * 2.4 + 1, 0.12 + 0.07 * i
        t.hewn("glow", r, (math.cos(a) * q, math.sin(a) * q, 1.26 - 0.12 * q), (0.17, 0.15, 0.13), r.uniform(0, 3), 0.4, 0.8, 0.2)
    return t


def line():
    """Two poles with a rope, for rugs."""
    t, r = Thing(), random.Random(13)
    for s in (-1, 1):
        t.limb("wood", [(s * 1.40, 0, 0), (s * 1.34, 0, 2.30)], [0.085, 0.065], 8)
        ball(t, "teal", (s * 1.34, 0, 2.36), 0.095, 1.0, 9)
        t.limb("rope", [(s * 1.35, 0, 2.16), (s * 1.62, 0.50, 0.05)], 0.018, 5)
        for i in range(4):
            a = i * 1.571 + 0.5
            t.hewn("clay", r, (s * 1.40 + math.cos(a) * 0.17, math.sin(a) * 0.17, 0.08), (0.24, 0.22, 0.20), a, 0.1, 0.5, 0.1)
    t.limb("rope", [(-1.34 + 2.68 * i / 8, 0, 2.18 - 0.13 * math.sin(math.pi * i / 8)) for i in range(9)], 0.026, 6)
    return t


def cloth_rugs():
    """Two rugs and a long scarf over the rope. They blow."""
    t = Thing()
    top = lambda x: 2.20 - 0.13 * math.sin(math.pi * (x + 1.34) / 2.68)

    def hang(paint, x0, x1, z1, marks):
        def spot(x, z, o=0.0):
            down = min(1.0, max(0.0, (2.1 - z) / 1.4))
            return x, -0.06 + 0.055 * down * math.sin(x * 11) - o, z
        t.sheet(paint, lambda u, v: spot(x0 + (x1 - x0) * u, top(x0 + (x1 - x0) * u) * (1 - v) + z1 * v), (8, 4), 0.03)
        t.sheet(paint, lambda u, v: (lambda p: (p[0], 0.06, p[2]))(spot(x0 + (x1 - x0) * u, top(x0 + (x1 - x0) * u) * (1 - v) + (z1 + 0.5) * v)), (4, 2), 0.03)
        w = (x1 - x0) / 2
        for p, kind, z, h in marks:
            if kind == "band":
                t.sheet(p, lambda u, v: spot(x0 + 0.004 + (x1 - x0 - 0.008) * u, z + h * (0.5 - v), 0.012), (8, 1), 0.024)
            else:  # a diamond
                t.sheet(p, lambda u, v: spot((x0 + x1) / 2 + w * kind * (2 * u - 1), z + h * (0.5 - v) * max(0.03, 1 - abs(2 * u - 1)), 0.012 + 0.006 * (1 - kind)), (8, 1), 0.024)
        for i in range(round((x1 - x0) / 0.11)):
            x = x0 + 0.05 + 0.11 * i
            a, y, _ = spot(x, z1)
            t.hull("cream", [(x + q, y + b, z) for q in (-0.03, 0.03) for b in (-0.012, 0.012) for z in (z1 + 0.01, z1 - 0.11)])
    hang("rust", -1.16, -0.32, 0.72, (("cream", "band", 0.84, 0.09), ("indigo", "band", 0.95, 0.05), ("cream", "band", 1.92, 0.07), ("cream", 0.80, 1.42, 0.72), ("indigo", 0.56, 1.42, 0.50), ("ochre", 0.28, 1.42, 0.25)))
    hang("indigo", -0.16, 0.56, 0.92, (("ochre", "band", 1.04, 0.07), ("cream", "band", 1.14, 0.04), ("teal", "band", 1.24, 0.07), ("cream", 0.78, 1.60, 0.54), ("teal", 0.48, 1.60, 0.33)))
    hang("teal", 0.74, 1.10, 0.60, (("cream", "band", 0.74, 0.06), ("cream", "band", 0.86, 0.03)))
    return t


# --- small: none higher than 0.35 ---

def tea():
    """A rug with a tea set: a pot with a long spout on a round tray, four glasses, a plate of dates, two cushions."""
    t = Thing()
    rug(t, 1.02, 0.66, 0.0, "rust", "indigo", "cream", 3)
    t.at(0.05, 0.02, 0.05)
    t.limb("brass", [(0, 0, 0), (0, 0, 0.03)], [0.33, 0.35], 18)
    t.ring("brass", (0, 0, 0.035), 0.34, 0.016, "z", 18)
    pot = ((0, 0.065), (0.03, 0.10), (0.09, 0.115), (0.15, 0.07), (0.19, 0.045), (0.21, 0.055), (0.245, 0.012))
    turned(t, "teal", pot, -0.04, 0.04, 0.03, 12)
    belt_ = ((0.07, 0.125), (0.10, 0.125))
    turned(t, "cream", belt_, -0.04, 0.04, 0.03, 12)
    t.limb("teal", [(0.05, 0.03, 0.09), (0.13, 0.01, 0.13), (0.16, 0.0, 0.21), (0.20, -0.01, 0.225)], [0.030, 0.022, 0.016, 0.012], 6)
    t.limb("teal", [(-0.13, 0.05, 0.19), (-0.21, 0.06, 0.18), (-0.21, 0.06, 0.10), (-0.14, 0.05, 0.08)], 0.014, 5)
    for x, y in ((0.16, -0.17), (-0.02, -0.21), (-0.20, -0.14), (0.22, 0.14)):
        turned(t, "cream", ((0, 0.030), (0.07, 0.042)), x, y, 0.03, 8)
        t.limb("fruit", [(x, y, 0.095), (x, y, 0.104)], 0.034, 7)
    t.at(0.66, 0.20, 0.05)
    turned(t, "clay", ((0, 0.10), (0.035, 0.17)), n=12)
    for i in range(7):
        a = i * 2.4
        t.limb("date", [(math.cos(a) * 0.022 * i - 0.03, math.sin(a) * 0.022 * i, 0.05 + 0.012 * (i < 3)), (math.cos(a) * 0.022 * i + 0.04, math.sin(a) * 0.022 * i + 0.02, 0.05 + 0.012 * (i < 3))], 0.022, 5)
    for x, y, a, p, q in ((-0.72, 0.30, 18, "ochre", "teal"), (-0.66, -0.34, -24, "teal", "cream")):
        t.at(x, y, 0.13, a)
        t.hull(p, [(u * 0.25, v * 0.20, 0) for u in (-1, 1) for v in (-1, 1)] + [(u * 0.17, v * 0.13, w) for u in (-1, 1) for v in (-1, 1) for w in (-0.085, 0.085)])
        t.hull(q, [(u, v, w) for u, v in ((-0.12, 0), (0.12, 0), (0, 0.09), (0, -0.09)) for w in (0.08, 0.092)])
        for u in (-1, 1):
            for v in (-1, 1):
                ball(t, q, (u * 0.26, v * 0.21, 0), 0.030, 1.0, 6)
    return t


def baskets():
    """Three flat baskets from the market: oranges, dates, flour with a scoop."""
    t, r = Thing(), random.Random(17)
    for x, y, q, what in ((-0.42, 0.06, 0.32, "fruit"), (0.28, 0.20, 0.27, "date"), (0.16, -0.36, 0.24, "cream")):
        t.at(x, y)
        rows = ((0, q * 0.78), (0.10, q * 0.96), (0.19, q))
        turned(t, "straw", rows, n=14)
        belt(t, "teal" if what != "date" else "rust", rows, 0.06, 0.11, 0.010, 14)
        t.ring("pale", (0, 0, 0.19), q, 0.026, "z", 18)
        if what == "fruit":
            for k, n, h in ((0.17, 6, 0.20), (0.0, 1, 0.235)):
                for i in range(n):
                    ball(t, "fruit", (math.cos(i * math.tau / n) * k, math.sin(i * math.tau / n) * k, h), 0.085, 1.0, 8)
        elif what == "date":
            t.limb("date", [(0, 0, 0.16), (0, 0, 0.22), (0, 0, 0.25)], [q * 0.9, q * 0.62, q * 0.2], 11)
            for i in range(12):
                a, k = i * 2.4, 0.016 * i
                t.limb("date", [(math.cos(a) * k - 0.03, math.sin(a) * k, 0.25 - 0.20 * k), (math.cos(a) * k + 0.03, math.sin(a) * k + 0.02, 0.25 - 0.20 * k)], 0.026, 5)
        else:
            t.limb("cream", [(0, 0, 0.15), (0, 0, 0.20), (0, 0, 0.27)], [q * 0.9, q * 0.66, 0.02], 12)
            t.limb("wood", [(0.02, -0.05, 0.25), (0.17, -0.13, 0.31)], [0.045, 0.018], 7)
    t.at()
    for x, y in ((-0.72, -0.34), (-0.52, -0.46)):
        ball(t, "fruit", (x, y, 0.08), 0.085, 1.0, 8)
    return t


def bones():
    """An ox's skull with long horns, two ribs and a thigh bone, half under the sand."""
    t, r = Thing(), random.Random(19)
    t.at(-0.20, 0.05, 0.05, -16, -74, 0, 0.86)
    t.hull("bone", [(s * x, y, z) for s in (-1, 1) for x, y, z in ((0.17, -0.06, 0.20), (0.19, -0.04, 0.02), (0.08, -0.08, -0.36), (0.14, 0.06, 0.20), (0.07, 0.04, -0.36), (0.10, -0.14, 0.14), (0.07, -0.12, -0.20))])
    for s in (-1, 1):
        t.limb("dark", [(s * 0.13, -0.07, 0.05), (s * 0.155, -0.125, 0.05)], 0.050, 8)
        t.limb("dark", [(s * 0.035, -0.09, -0.30), (s * 0.04, -0.118, -0.31)], 0.022, 6)
        t.limb("cream", [(s * 0.12, 0.0, 0.18), (s * 0.34, -0.02, 0.24), (s * 0.52, -0.05, 0.40), (s * 0.54, -0.08, 0.58)], [0.055, 0.050, 0.034, 0.008], 7)
    t.at(0.55, -0.20, 0.02, 30)
    for i in range(3):
        t.limb("bone", [(0.17 * i - 0.15, -0.22, -0.02), (0.17 * i - 0.17, -0.20, 0.16), (0.17 * i - 0.14, -0.04, 0.27), (0.17 * i - 0.10, 0.13, 0.26)], [0.034, 0.036, 0.032, 0.012], 6)
    t.at(0.10, -0.52, 0.06, -12)
    t.limb("bone", [(-0.26, 0, 0), (-0.20, 0, 0), (0.20, 0, 0), (0.26, 0, 0)], [0.05, 0.036, 0.036, 0.05], 7)
    for s in (-1, 1):
        for k in (-1, 1):
            ball(t, "bone", (s * 0.27, k * 0.045, 0), 0.055, 1.0, 7)
    return t


def sherds():
    """A great painted bowl in pieces, and tiles of blue glaze."""
    t, r = Thing(), random.Random(23)
    for a0, a1, x, y, turn, tip in ((-60, 70, 0, 0, 0, 0), (100, 160, -0.30, 0.10, 20, 0), (200, 250, 0.52, -0.22, 130, 0)):
        t.at(x, y, 0, turn)
        m = max(2, round((a1 - a0) / 26))
        for i in range(m):
            a, b = math.radians(a0 + (a1 - a0) * i / m), math.radians(a0 + (a1 - a0) * (i + 1) / m)
            top = 0.27 - 0.07 * ((i * 5) % 3)
            for p, z0, z1, o in (("clay", -0.02, top, 0), ("cream", 0.09, 0.16, 0.012)):
                t.hull(p, [(math.cos(c) * (q + 0.16 * z), math.sin(c) * (q + 0.16 * z), z) for c in (a, b) for z in (z0, z1) for q in (0.34 - 0.04, 0.34 + o)])
    for i in range(7):
        t.at(r.uniform(-0.75, 0.75), r.uniform(-0.62, -0.28), 0.015, r.uniform(0, 90), r.uniform(-9, 9))
        q = r.uniform(0.08, 0.12)
        t.box("teal" if i % 3 else "indigo", -q, q, -q, q, 0, 0.045)
        t.hull("cream", [(u * q * 0.6, v * q * 0.6, w) for u, v in ((-1, 0), (1, 0), (0, 1), (0, -1)) for w in (0.03, 0.054)])
    return t


# name: (make, triangles of a cloth or a heap in it)
THINGS = {"tent": (tent, 0), "cart": (cart, 0), "skull": (skull, 0), "ribs": (ribs, 0), "idol": (idol, 0), "totem": (totem, 0), "axe": (axe, 0),
    "awning": (awning, 0), "jars": (jars, 0), "loom": (loom, 0), "well": (well, 0), "saddles": (saddles, 0), "cactus": (cactus, 0), "brazier": (brazier, 0),
    "line": (line, 0), "cloth_rugs": (cloth_rugs, 0), "low_tea": (tea, 0), "low_baskets": (baskets, 0), "low_bones": (bones, 0), "low_sherds": (sherds, 0)}
LIT = {"cart": (cart_lit, 0), "brazier": (brazier_lit, 0)}

if __name__ == "__main__":
    for s in sys.argv[1:] or ("things", "lit"):
        crisp.bake_all(s, THINGS if s == "things" else LIT, PAINTS, 4096 if s == "things" else 128, "mesa_props.json" if s == "things" else None)
