"""The mesa's old works, plants and stones, sharp: python3.13 tools/hd_map/painted/mesa_built.py [old|sun|cloth|temple|tombs|relics|stones|palms|
dry|cactus] -> art3d/hd/painted_mesa/. Measures come from mesa_stones.py; here each part has a paint of its own, and things get what makes
one know them: glazed bands, carved suns, inlaid eyes."""
import math
import random
import sys

import crisp
import mesa_stones as ms
import parts
from mesa_props import PAINTS as PROPS
from parts import ball, belt, plant, rock, split, teeth, turned
from sculpt import kit

kit.target("painted_mesa")
PAINTS = {**PROPS, "cut": ("#ecd2a4", "#c59d78", "#6b5a80", "#fae6c0"), "cut_dark": ("#d9b98e", "#ad8768", "#5d4f76", "#efd4ab"), "tomb": ("#e6bb90", "#bb8362", "#563c5c", "#f8dab0"),
          "bed": ("#c27450", "#964836", "#4c3454", "#e6ae84"), "gilt": ("#dab064", "#ab7a42", "#5c4058", "#f2d596"), "thorn": ("#c9a584", "#90705a", "#48506a", "#ead0a6"), "palm": ("#a98a62", "#7a604a", "#423a52", "#cdae82")}
crisp.GRAIN.update({"cut": -0.6, "cut_dark": -0.6, "tomb": -0.5, "bed": -0.4, "gilt": -0.6, "thorn": 0.7, "palm": 0.8, "leaf_rib": -0.5})
crisp.PAINTED = {"bronze": 0.45}


class Thing(parts.Thing):
    skins = list(PAINTS)


CUT = ("cut", "cut", "cut", "cut_dark")


def start(seed):
    return Thing(), random.Random(seed)


def sunny(t, paint, at, q, deep=0.04, rays=10, axis="y"):
    """The old ones' sign: a sun with an eye."""
    x, y, z = at
    on = (lambda u, v, o: (x + u, y - o, z + v)) if axis == "y" else (lambda u, v, o: (x + u, y + v, z + o))
    for i in range(rays):
        a = i * math.tau / rays
        c, s = math.cos(a), math.sin(a)
        t.hull(paint, [on((c * k - s * w) * q, (s * k + c * w) * q, o) for k, w in ((0.58, -0.13), (0.58, 0.13), (1.0, 0)) for o in (-0.02, deep)])
    t.limb(paint, [on(0, 0, -0.02), on(0, 0, deep)], q * 0.48, 14)
    t.hull("teal", [on(math.cos(k * math.tau / 10) * q * 0.33, math.sin(k * math.tau / 10) * q * 0.19, o) for k in range(10) for o in (0.0, deep * 1.5)])
    t.limb("dark", [on(0, 0, 0), on(0, 0, deep * 2.0)], q * 0.11, 8)


def glazed(t, r, x0, x1, y, z, h, n, out=0.035, back=0.05):
    """A band of glazed bricks on a face that looks to the camera, one or two gone."""
    for i in range(n):
        if r.random() < 0.14:
            continue
        a, b = x0 + (x1 - x0) * i / n + 0.008, x0 + (x1 - x0) * (i + 1) / n - 0.008
        t.box("teal" if i % 2 else "indigo", a, b, y - out, y + back, z, z + h)


def pylon(whole):
    t, r = start(1 if whole else 2)
    bm = ms.pylon(1) if whole else ms.pylon(2, whole=False)
    split(t, "cut", bm, (CUT, r))
    sunny(t, "cut_dark", (0, -0.78, 1.72), 0.42, 0.06)
    for s in (-1, 1):
        t.box("teal", min(s * 0.52, s * 0.70), max(s * 0.52, s * 0.70), -0.80, -0.70, 0.62, 1.10)
    glazed(t, r, -0.98, 0.98, -1.05, 0.22, 0.20, 9)
    if whole:
        glazed(t, r, -0.88, 0.88, -0.90, 4.98, 0.17, 8, 0.10, 0.12)
    for i in range(3):
        rock(t, r, "cut_dark", (-1.2 + 1.15 * i, -1.10 + 0.08 * i, 0), (0.42, 0.36, 0.30), i, 12)
    return t


def bowl():
    t, r = start(4)
    split(t, "cut", ms.bowl(4), (("cut", "cut_dark"), r))
    t.ring("gilt", (0, 0, 1.0), 0.57, 0.035, "z", 18, 5)
    t.limb("dark", [(0, 0, 0.97), (0, 0, 1.012)], 0.53, 14)
    for k in range(8):
        a = k * math.tau / 8
        t.hull("teal", [(math.cos(a + u) * q, math.sin(a + u) * q, z) for u in (-0.16, 0.16) for q, z in ((0.49, 0.77), (0.56, 0.87), (0.45, 0.77), (0.5, 0.87))])
    return t


JAR = ((0, 0.20), (0.12, 0.32), (0.42, 0.46), (0.72, 0.36), (0.86, 0.20), (0.98, 0.27))


def jar(s, paint, mark, line):
    t, _ = start(5)
    t.at(0, 0, 0, 0, 0, 0, s)
    turned(t, paint, JAR, n=14)
    belt(t, mark, JAR, 0.34, 0.54, n=14)
    teeth(t, line, JAR, 0.35, 0.53, 9, 0.026)
    belt(t, line, JAR, 0.66, 0.71, n=14)
    t.limb("dark", [(0, 0, 0.975), (0, 0, 0.99)], 0.21, 12)
    for k in (-1, 1):
        t.limb(paint, [(k * 0.20, 0, 0.88), (k * 0.42, 0, 0.86), (k * 0.42, 0, 0.66)], 0.035, 6)
    return t


# --- gold ---

def disc():
    """A third of it is gone; an eye of blue glass in its middle."""
    t, r = start(3)
    split(t, "gilt", ms.sun_disc(3))
    for i in range(3, 12):
        a = (i + 0.5) * math.tau / 12
        t.hull("teal", [(math.cos(a + u) * q, y, math.sin(a + u) * q) for u, q in ((-0.10, 0.84), (0.10, 0.84), (-0.08, 1.12), (0.08, 1.12)) for y in (-0.235, -0.15)])
    t.hull("teal", [(math.cos(k * math.tau / 12) * 0.24, y, math.sin(k * math.tau / 12) * 0.14) for k in range(12) for y in (-0.475, -0.38)])
    t.limb("dark", [(0, -0.44, 0), (0, -0.505, 0)], 0.075, 9)
    t.ring("bronze", (0, -0.20, 0), 0.70, 0.045, "y", 20, 5)
    return t


def cap():
    t, _ = start(1)
    bm = ms.cap(ms.pylon(1))
    top = max(v.co.z for v in bm.verts) - 0.75
    split(t, "gilt", bm)
    for s in (-1, 1):
        t.hull("teal", [(s * 0.02 + x, y, top + z) for x, y, z in ((-0.13, -0.50, 0.05), (0.13, -0.50, 0.05), (0.0, -0.20, 0.46), (0, -0.16, 0.44), (-0.10, -0.40, 0.05), (0.10, -0.40, 0.05))]) if s > 0 else None
    return t


def bell():
    t, _ = start(2)
    rows = ((0, 0.74), (0.10, 0.70), (0.30, 0.58), (0.75, 0.47), (1.10, 0.34), (1.28, 0.12))
    turned(t, "gilt", rows, n=18)
    belt(t, "bronze", rows, 0.02, 0.09, 0.02, 18)
    belt(t, "bronze", rows, 0.84, 0.90, 0.02, 18)
    teeth(t, "teal", rows, 0.34, 0.62, 12, 0.024)
    t.limb("dark", [(0, 0, -0.005), (0, 0, 0.01)], 0.64, 16)
    t.ring("bronze", (0, 0, 1.42), 0.17, 0.055, "y", 12, 6)
    t.limb("bronze", [(0, 0, 0.3), (0, 0, -0.05), (0, 0, -0.22)], [0.06, 0.09, 0.16], 9)
    return t


def eye():
    t, _ = start(3)
    split(t, "gilt", ms.eye())
    t.hull("teal", [(math.cos(k * math.tau / 12) * 0.20, y, math.sin(k * math.tau / 12) * 0.11) for k in range(12) for y in (-0.385, -0.28)])
    t.limb("dark", [(0, -0.36, 0), (0, -0.41, 0)], 0.060, 8)
    return t


# --- cloth and glaze ---

def band():
    t, _ = start(4)
    got = {}
    real = ms.sculpt.bake
    ms.sculpt.bake = lambda _, made, *a: got.update({m[0]: m[1] for m in made})
    try:
        ms.cloth()
    finally:
        ms.sculpt.bake = real
    split(t, "teal", got["band"])
    for x, l in ((-0.38, 1.9), (0.02, 2.4), (0.40, 1.6)):
        for k in (0.78, 0.88):
            z = 3.1 - l * k
            y = -0.93 - 0.07 * 5 * k
            t.hull("cream", [(x + 0.10 * math.sin(k * 5 * 1.3 + x * 5) + u, y - 0.045 + d, z + v) for u in (-0.145, 0.145) for d in (0, 0.025) for v in (-0.035, 0.035)])
    t.limb("cream", [(0, -0.72, 3.16), (0, -0.92, 3.10)], 0.16, 8)
    return t


def banner():
    """A long cloth that hangs down a wall from z = 0, the sun on it, its end torn."""
    t, _ = start(5)
    t.limb("wood", [(-0.80, -0.06, 0), (0.80, -0.06, 0)], 0.055, 8)
    for s in (-1, 1):
        ball(t, "gilt", (s * 0.84, -0.06, 0), 0.085, 1.0, 8)
    ends = (1.9, 2.25, 2.1, 2.4, 1.8, 2.15, 1.95)
    low = lambda u: (lambda k: ends[min(5, int(k))] * (1 - k % 1) + ends[min(6, int(k) + 1)] * (k % 1))(min(5.999, u * 6))
    spot = lambda u, z, o: (-0.60 + 1.2 * u, -0.10 - 0.05 * math.sin(z * 2.2 + u * 9) - o, -z)
    t.sheet("teal", lambda u, v: spot(u, low(u) * v, 0), (12, 6), 0.035)
    for a in (0.03, 0.89):
        t.sheet("cream", lambda u, v: spot(a + 0.08 * u, 0.04 + 1.72 * v, 0.014), (1, 6), 0.026)
    for z in (0.28, 1.55):
        t.sheet("indigo", lambda u, v: spot(0.12 + 0.76 * u, z + 0.12 * v, 0.014), (8, 1), 0.026)
    sunny(t, "ochre", (0, -0.14, -0.92), 0.34, 0.05, 10)
    return t


def frieze():
    t, r = start(3)
    split(t, "teal", ms.frieze(), (("teal", "teal", "indigo"), r))
    for i in range(6):
        if i != 4:
            x = -1.0 + 0.4 * i
            t.hull("cream", [(x + u, y, v) for u, v in ((-0.11, 0), (0.11, 0), (0, 0.13), (0, -0.13)) for y in (-0.125, -0.08)])
    return t


# --- built ---

def mount():
    t, r = start(12)
    for x, y0, y1, z, h in ((6.2, -2.5, 2.5, -0.2, 1.3), (4.5, -1.7, 2.1, 1.1, 1.1), (2.9, -0.9, 1.7, 2.2, 1.0)):
        block = lambda a, b, c, d, paint=None: t.hewn(paint or r.choice(CUT), r, ((a + b) / 2, (c + d) / 2 + r.uniform(-0.02, 0.02), z + h / 2), (b - a - 0.02, d - c - 0.02, h + r.uniform(-0.02, 0.03)), 0, 0.003, 0.35, 0.045)
        t.box("cut_dark", -x + 0.3, x - 0.3, y0 + 0.3, y1 - 0.3, z, z + h - 0.05)
        for c, d in ((y0, y0 + 1.0), (y1 - 1.0, y1)):  # a row along the front and one behind, the sides between them
            n = round(2 * x / 1.9)
            cut = [-x + 2 * x * (i + (r.uniform(-0.16, 0.16) if 0 < i < n else 0)) / n for i in range(n + 1)]
            for a, b in zip(cut, cut[1:]):
                block(a, b, c, d)
        m = max(1, round((y1 - y0 - 2.0) / 1.5))
        for i in range(m):
            l = (y1 - y0 - 2.0) / m
            for a, b in ((-x, -x + 1.0), (x - 1.0, x)):
                block(a, b, y0 + 1.0 + l * i, y0 + 1.0 + l * (i + 1))
        n = max(1, round((2 * x - 2.0) / 1.6))  # its floor
        for i in range(n):
            l = (2 * x - 2.0) / n
            t.hewn(r.choice(CUT), r, (-x + 1.0 + l * (i + 0.5), (y0 + y1) / 2, z + h - 0.2), (l - 0.02, y1 - y0 - 2.02, 0.36), 0, 0.002, 0.2, 0.03)
    for i in range(8):
        z, y = 3.2 * (i + 1) / 8, -4.1 + i * 0.42
        t.hewn("cut" if i % 2 else "cut_dark", r, (0, (y + 0.3) / 2, z / 2), (2.86, 0.3 - y, z), 0, 0.002, 0.12, 0.02)
    for s in (-1, 1):  # its cheeks
        for y, z in ((-3.5, 0.75), (-2.5, 1.55), (-1.5, 2.5)):
            t.hewn("cut", r, (s * 1.75, y, z / 2 - 0.1), (0.62, 1.13, z + 0.2), 0, 0.005, 0.3, 0.04)
    for x, y, z, n in ((6.2, -2.5, 0.52, 11), (4.5, -1.7, 1.72, 8), (2.9, -0.9, 2.72, 4)):
        for s in (-1, 1):
            a, b = sorted((s * 2.15, s * (x - 0.15)))
            glazed(t, r, a, b, y - 0.02, z, 0.30, n, 0.05)
    for s in (-1, 1):
        for y, z in ((-4.08, 0.42), ):
            sunny(t, "gilt", (s * 1.72, y, z), 0.24, 0.05, 8)
    sunny(t, "cut_dark", (0, 0.35, 3.20), 0.95, 0.04, 12, "z")
    for x, y, q in ((-6.0, -2.75, 0.6), (5.7, -2.8, 0.7), (4.6, -2.85, 0.4), (-2.6, -2.9, 0.45)):
        rock(t, r, "cut_dark", (x, y, 0), (q, q * 0.8, q * 0.7), x, 13)
    return t


def gate():
    t, r = start(5)
    split(t, "cut", ms.gate(), (CUT, r))
    glazed(t, r, -1.95, 1.95, -0.50, 2.54, 0.24, 13, 0.05)
    sunny(t, "gilt", (0, -0.40, 3.10), 0.28, 0.06, 10)
    for s in (-1, 1):
        t.box("teal", min(s * 1.28, s * 1.62), max(s * 1.28, s * 1.62), -0.48, -0.38, 0.75, 1.20)
    return t


def column(seed, h):
    t, r = start(seed)
    t.hewn("cut", r, (0, 0, 0.15), (1.25, 1.25, 0.5), 0, 0.006, 0.35, 0.05)
    t.limb("cut_dark", [(0, 0, 0.38), (0, 0, 0.50)], [0.56, 0.50], 14)
    z = 0.48
    while z < h:
        l = r.uniform(0.6, 0.85)
        o = (r.uniform(-0.02, 0.02), r.uniform(-0.02, 0.02))
        t.limb("cut", [(o[0], o[1], z), (o[0], o[1], z + l - 0.01)], 0.415, 14)
        for k in range(12):
            a = k * math.tau / 12
            t.hull("cut", [(o[0] + math.cos(a + u) * q, o[1] + math.sin(a + u) * q, v) for u, q in ((-0.13, 0.395), (0.13, 0.395), (0, 0.455)) for v in (z + 0.04, z + l - 0.05)])
        z += l
    t.limb("teal", [(0, 0, 0.98), (0, 0, 1.10)], 0.462, 14)
    rock(t, r, "cut_dark", (0.05, 0, z - 0.04), (0.55, 0.5, 0.28), 0.5, 12, 0.1)
    rock(t, r, "cut_dark", (0.72, -0.55, 0), (0.42, 0.36, 0.34), 1.4, 12)
    return t


def altar():
    t, r = start(8)
    split(t, "cut", ms.altar(), (CUT, r))
    sunny(t, "gilt", (0, 0, 0.285), 0.60, 0.035, 12, "z")
    for i in range(9):
        if i in (2, 6):
            continue
        a = i * 0.698 + 0.349
        t.hull("teal", [(math.cos(a + u) * q, math.sin(a + u) * q, z) for u, q in ((-0.12, 1.16), (0.12, 1.16), (-0.10, 1.36), (0.10, 1.36)) for z in (0.1, 0.262)])
    return t


def front(seed, w, h, posts):
    t, r = start(seed)
    split(t, "tomb", ms.front(seed, w, h, posts), (("tomb", "tomb", "tomb", "cut_dark"), r))
    y = -0.80 if posts else -0.60
    glazed(t, r, -w * 0.48, w * 0.48, y - 0.02, h * 0.80 - 0.10, 0.20, round(w * 2.6), 0.045)
    sunny(t, "gilt", (0, -0.39, h * 0.80 + 0.46), 0.25, 0.05, 10)
    for s in (-1, 1):
        x = s * (w / 2 - 0.45)
        t.hull("rust", [(x + u, yy, z) for u in (-0.20, 0.20) for yy in (-0.285, -0.2) for z in (h * 0.34, h * 0.60)])
        t.limb("cream", [(x, -0.28, h * 0.53), (x, -0.315, h * 0.53)], 0.085, 9)
        t.hull("cream", [(x + u, yy, z) for u, z in ((-0.10, h * 0.50), (0.10, h * 0.50), (-0.13, h * 0.37), (0.13, h * 0.37)) for yy in (-0.31, -0.25)])
        if posts:
            for z in (0.42, h * 0.66):
                t.limb("teal", [(s * 0.95, -0.35, z), (s * 0.95, -0.35, z + 0.14)], 0.265, 11)
    for i in range(2):
        rock(t, r, "bed", ((-1) ** i * w * 0.46, -0.85, 0), (0.6, 0.5, 0.45), i, 13)
    return t


def head():
    """A sleeper's face as tall as a house, cut from the rock above the tombs; bands of glaze on his cloth, gold on his brow."""
    t, r = start(3)
    split(t, "tomb", ms.head(3))
    for s in (-1, 1):
        t.limb("dark", [(s * x, y, z) for x, y, z in ((0.27, -0.44, 1.91), (0.44, -0.515, 1.83), (0.72, -0.50, 1.83), (0.90, -0.38, 1.91))], [0.02, 0.04, 0.04, 0.02], 5)
        for k in range(5):  # stripes on his cloth
            z = 1.15 + 0.34 * k
            t.hull("teal" if k % 2 else "indigo", [(s * x, y, z + o) for x, y in ((1.30, 0.10 + 0.02 * k), (1.765, 0.50), (1.74, 0.72)) for o in (0, 0.15)])
    glazed(t, r, -1.38, 1.38, -0.41, 3.42, 0.26, 9, 0.05)
    sunny(t, "gilt", (0, -0.44, 3.56), 0.34, 0.09, 10)
    t.hull("tomb", [(x, y, z) for x, y, z in ((-0.20, -0.52, 0.42), (0.20, -0.52, 0.42), (-0.14, -0.66, -0.15), (0.14, -0.66, -0.15), (-0.14, -0.40, -0.15), (0.14, -0.40, -0.15))])
    for k in range(3):
        t.box("indigo", -0.20, 0.20, -0.69, -0.45, 0.24 - 0.16 * k, 0.30 - 0.16 * k)
    t.limb("dark", [(-0.46, -0.50, 0.875), (0, -0.635, 0.875), (0.46, -0.50, 0.875)], [0.015, 0.028, 0.015], 4)
    return t


def relic(name):
    t, r = start(len(name))
    if name == "drum":
        for x, y in ((-0.75, 0.12), (0.45, -0.20)):
            from sculpt import Matrix
            t.m = Matrix.Translation((x, y, -0.155)) @ Matrix.Rotation(math.radians(90), 4, "Y")
            t.limb("cut", [(0, 0, -0.42), (0, 0, 0.42)], 0.40, 14)
            for k in range(12):
                a = k * math.tau / 12
                if math.cos(a) < 0.1:
                    t.hull("cut", [(math.cos(a + u) * q, math.sin(a + u) * q, z) for u, q in ((-0.13, 0.385), (0.13, 0.385), (0, 0.44)) for z in (-0.36, 0.36)])
        t.at()
        for i in range(4):
            rock(t, r, "cut_dark", (-1.05 + 0.6 * i, -0.55 + 0.1 * (i % 2), 0), (0.26, 0.22, 0.18), i, 11)
    elif name == "tiles":
        for i in range(4):
            a, q = i * 1.7, 0.45 + 0.22 * i
            x, y, k = math.cos(a) * q, math.sin(a) * q * 0.75, r.uniform(-0.3, 0.3)
            t.hewn("cut" if i % 2 else "cut_dark", r, (x, y, 0.0), (r.uniform(0.95, 1.2), r.uniform(0.7, 0.88), 0.24), k, 0.05, 0.5, 0.05)
            if i in (0, 3):
                sunny(t, "teal" if i else "gilt", (x, y, 0.125), 0.26, 0.025, 8, "z")
    else:
        t.at(0, 0, -0.02, 0, 0, 86)
        rows = ((-0.44, 0.12), (-0.30, 0.24), (0.0, 0.31), (0.25, 0.22), (0.34, 0.13), (0.44, 0.17))
        t.limb("clay", [(0, 0, h) for h, _ in rows], [q for _, q in rows], 13)
        belt(t, "cream", rows, -0.12, 0.10, 0.014, 13)
        belt(t, "teal", rows, 0.16, 0.21, 0.014, 13)
        t.limb("dark", [(0, 0, 0.435), (0, 0, 0.45)], 0.13, 11)
        t.at()
        for i in range(5):
            x, y = 0.75 + 0.2 * (i % 3), -0.4 + 0.25 * i
            t.at(x, y, 0.02, i * 70, r.uniform(-12, 12))
            t.hull("clay" if i % 2 else "buff", [(u, v, w) for u, v in ((-0.14, -0.09), (0.13, -0.11), (0.03, 0.13)) for w in (0, 0.04)])
        t.at()
    return t


# --- what grows, what fell ---

def palm(h, lean):
    """A trunk ringed by the stumps of old leaves, dates under its crown; the fronds are `palm_*` of leaves.py."""
    t, r = start(int(h * 10))
    k = 11
    path = [(lean * (i / k) ** 1.8, 0.12 * math.sin(i * 9 / k), h * i / k - 0.2) for i in range(k + 1)]
    t.limb("palm", path, [0.34 - 0.012 * i for i in range(k + 1)], 9)
    for i in range(1, k + 1):
        x, y, z = path[i]
        for j in range(7):
            a = (j + 0.5 * (i % 2)) * math.tau / 7
            q = 0.33 - 0.012 * i
            c, s = math.cos(a), math.sin(a)
            t.hull("palm", [(x + c * o - s * u, y + s * o + c * u, z + v) for o, u, v in ((q - 0.06, -0.13, -0.24), (q - 0.06, 0.13, -0.24), (q + 0.11, -0.07, 0.04), (q + 0.11, 0.07, 0.04), (q - 0.04, 0, 0.03))])
    for i in range(6):
        a = i * 1.047
        t.limb("palm", [(math.cos(a) * 0.2, math.sin(a) * 0.2, 0.25), (math.cos(a) * 0.72, math.sin(a) * 0.72, -0.15)], [0.20, 0.06], 6)
    x, y, z = path[-1]
    for s in (-1, 1):
        t.limb("ochre", [(x, y, z), (x + s * 0.28, y - 0.22, z + 0.05), (x + s * 0.36, y - 0.34, z - 0.18)], 0.03, 5)
        for i in range(8):
            ball(t, "fruit", (x + s * 0.36 + r.uniform(-0.10, 0.10), y - 0.34 + r.uniform(-0.09, 0.09), z - 0.22 - 0.045 * i), 0.065, 1.1, 6)
    return t


def thorn(seed, h):
    t, r = start(seed)
    split(t, "thorn", ms.thorn(seed, h))
    for i in range(3):
        rock(t, r, "bed", (math.cos(i * 2.2) * 0.55, math.sin(i * 2.2) * 0.45, 0), (0.30, 0.26, 0.22), i, 11)
    plant(t, r, "thorn", -0.35, -0.35, 1.1, 7)
    return t


def fleshy(t, path, q, n=9):
    """A column with ribs in a paler green, thorns on them, its top round."""
    last = len(path) - 1
    k = lambda i: (0.92, 1.0, 1.0, 0.85, 0.5, 0.18)[i] if last == 5 else 1.0
    t.limb("leaf", path, [q * 0.86 * k(i) for i in range(last + 1)], 10)
    for j in range(n):
        a = j * math.tau / n
        t.limb("leaf_rib", [(x + math.cos(a) * q * 0.86 * k(i), y + math.sin(a) * q * 0.86 * k(i), z) for i, (x, y, z) in enumerate(path)], q * 0.17, 4)


def bloom(t, x, y, z, q):
    for k in range(5):
        a = k * math.tau / 5
        c, s = math.cos(a), math.sin(a)
        t.hull("bloom", [(x, y, z), (x + c * q - s * q * 0.5, y + s * q + c * q * 0.5, z + q * 0.45), (x + c * q + s * q * 0.5, y + s * q - c * q * 0.5, z + q * 0.45), (x + c * q * 1.5, y + s * q * 1.5, z + q * 0.6), (x, y, z + 0.05)])
    ball(t, "ochre", (x, y, z + q * 0.45), q * 0.42, 1.0, 6)


def cactus(h, arms):
    t, r = start(int(h * 10))
    up = lambda x, y, z0, z1, q, n: fleshy(t, [(x, y, z0 + (z1 - z0) * k) for k in (0, 0.3, 0.7, 0.88, 0.97, 1.0)], q, n)
    up(0, 0, -0.15, h, 0.33, 10)
    bloom(t, 0.03, -0.05, h - 0.03, 0.10)
    for z, s, l in arms:
        fleshy(t, [(0, 0, z), (s * 0.45, 0, z + 0.02), (s * 0.66, 0, z + 0.25)], 0.21, 0)
        up(s * 0.66, 0, z + 0.1, z + 0.1 + l, 0.23, 8)
        bloom(t, s * 0.66, -0.03, z + 0.07 + l, 0.085)
    for i in range(3):
        rock(t, r, "bed", (math.cos(i * 2.1 + 0.5) * 0.48, math.sin(i * 2.1 + 0.5) * 0.42, 0), (0.26, 0.22, 0.2), i, 11)
    return t


def round_ones():
    t, _ = start(9)
    for x, y, q in ((0, 0, 0.46), (0.68, 0.18, 0.33), (0.25, -0.58, 0.28)):
        fleshy(t, [(x, y, q * z) for z in (-0.2, 0.3, 0.8, 1.2, 1.45, 1.52)], q, 11 if q > 0.4 else 9)
        bloom(t, x, y, q * 1.47, q * 0.26)
    return t


def lone(seed, flat, long):
    t, r = start(seed)
    t.hewn("bed", r, (0, 0, flat * 0.34), (1.35 * long, 1.15, flat), r.random(), 0.08, 0.8, 0.12)
    t.hewn("bed", r, (0.62 * long, -0.28, 0.13), (0.62, 0.55, 0.42), r.random() * 3, 0.12, 0.8, 0.14)
    return t


def scree(seed, n):
    t, r = start(seed)
    t.at(size=0.88)
    for i in range(n):
        k = i / (n - 1)
        q = 0.95 - 0.68 * k
        t.hewn("bed", r, (r.uniform(-1.0, 1.0) * (0.5 + 0.6 * k), 0.45 - 1.25 * k, q * 0.20), (q * 1.15, q, q * 0.8), r.random() * 3, 0.22, 0.7, 0.13)
    return t


SETS = {
    "old": ({"pylon": lambda: pylon(True), "pylon_b": lambda: pylon(False), "bowl": bowl, "jar_a": lambda: jar(1.0, "clay", "cream", "teal"), "jar_b": lambda: jar(0.7, "buff", "indigo", "cream")}, 1024),
    "sun": ({"disc": disc, "cap": cap, "bell": bell, "eye": eye}, 512),
    "cloth": ({"band": band, "banner": banner, "frieze": frieze}, 512),
    "temple": ({"mount": mount, "gate": gate, "column_a": lambda: column(1, 2.6), "column_b": lambda: column(2, 1.3), "altar": altar}, 2048),
    "tombs": ({"front_a": lambda: front(1, 4.2, 3.6, True), "front_b": lambda: front(2, 3.0, 2.9, False), "head": head}, 2048),
    "relics": ({n: (lambda n=n: relic(n)) for n in ("drum", "tiles", "jars")}, 512),
    "stones": ({"stone_a": lambda: lone(31, 0.75, 1.0), "stone_b": lambda: lone(32, 1.0, 1.0), "stone_c": lambda: lone(33, 0.5, 1.4), "scree_a": lambda: scree(41, 8), "scree_b": lambda: scree(42, 6), "scree_c": lambda: scree(43, 10)}, 512),
    "palms": ({"palm_a": lambda: palm(4.3, 0.7), "palm_b": lambda: palm(3.2, -0.5)}, 1024),
    "dry": ({"thorn_a": lambda: thorn(3, 2.6), "thorn_b": lambda: thorn(8, 1.9)}, 512),
    "cactus": ({"cactus_a": lambda: cactus(2.5, ((0.9, 1, 1.0), (1.3, -1, 0.7))), "cactus_b": lambda: cactus(1.6, ((0.6, -1, 0.6),)), "barrel": round_ones}, 512)}

if __name__ == "__main__":
    crisp.DEEP.update({"banner": -9.0, "frieze": -9.0, "disc": -0.1, "eye": -9.0, "bell": -9.0})
    for what in sys.argv[1:] or SETS:
        all_, size = SETS[what]
        crisp.bake_all(what, {n: (f, 0) for n, f in all_.items()}, PAINTS, size, None, True)
