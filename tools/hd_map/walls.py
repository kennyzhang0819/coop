"""Made cliffs, 3 m a module, their edge at z = 0 and their face at y = 0 towards the camera: python3.13 tools/hd_map/walls.py
wall_*  2 m high; short 1 m wide; post_* stand at every bend; deep_* hang below a wall over a chasm."""
import math
import random

import kit
from kit import Piece, bake, lancet

L = 3.0
DOWN = -2.35


def body(p, l=L, foot=True, cope=True):
    x = l / 2
    p.box((l, 0.5, 2.2), (0, 0.36, DOWN), "dark", bevel=0)
    if foot:  # a plinth with a sloped top, in courses
        p.prism([(-x, DOWN), (-x, -1.62), (x, -1.62), (x, DOWN)], 0.34, (0, 0.12, 0), "stone", bevel=0.05)
        p.prism([(-x, DOWN), (-x, -1.88), (x, -1.88), (x, DOWN)], 0.20, (0, -0.2, 0), "stone", bevel=0.06)
    if cope:
        r = random.Random(int(l * 100) + len(p.name) * 7)
        n = max(1, round(l / 0.75))
        for i in range(n):  # slabs, none quite like the next
            w = l / n
            p.box((w - 0.03, 0.66, 0.20 + r.uniform(0, 0.03)), (-x + (i + 0.5) * w, 0.56, -0.10), "stone", (r.uniform(-1, 1), r.uniform(-0.6, 0.6), 0), 0.035)
        p.box((l, 1.0, 0.12), (0, 0.38, -0.12), "dark", bevel=0)
        # an iron channel, its cover plates riveted, then the lip
        p.box((l, 0.26, 0.13), (0, 0.10, 0.0), "iron", bevel=0.02)
        for i in range(max(1, round(l / 1.0))):
            c = -x + (i + 0.5) * l / max(1, round(l / 1.0))
            p.box((0.62, 0.18, 0.04), (c, 0.10, 0.125), "dark", bevel=0.015)
            p.rivets([(c - 0.4, 0.10, 0.13), (c + 0.4, 0.10, 0.13)], 0.03, way=(0, 0, 1))
        p.box((l, 0.17, 0.24), (0, -0.14, 0.0), "steel", bevel=0.035)
        p.box((l, 0.12, 0.10), (0, -0.20, -0.22), "iron", bevel=0.02)
        p.box((l, 0.05, 0.035), (0, -0.265, -0.155), "brass", bevel=0.0)
        for i in range(max(1, round(l / 1.5))):  # merlons, low
            c = -x + (i + 0.5) * l / max(1, round(l / 1.5))
            p.box((0.44, 0.24, 0.20), (c, -0.13, 0.2), "stone", bevel=0.04, slim=(0.85, 0.8))
            p.box((0.16, 0.04, 0.07), (c, -0.225, 0.08), "amber", bevel=0)
    return p


def rib(p, x, w=0.26, mat="iron"):
    """A flying buttress in small."""
    prof = [(0.0, -0.22), (-0.10, -0.24), (-0.16, -0.7), (-0.34, -1.25), (-0.36, -1.7), (0.0, -1.7)]
    p.prism([(y, z) for y, z in prof], w, (x + w / 2, 0.13, 0), mat, (0, 0, 90), 0.025) if False else _side(p, prof, x, w, mat)
    p.box((w * 0.45, 0.05, 0.5), (x, -0.045, -0.86), "dark", bevel=0.015)
    p.rivets([(x - w * 0.3, -0.03, -0.32), (x + w * 0.3, -0.03, -0.32)])


def _side(p, prof, x, w, mat, bevel=0.025, back=0.13):
    """A profile in y and z, w wide along x."""
    # prism has its outline in x, z and its depth to -y: turned by 90 about z, x becomes y
    p.prism([(y, z) for y, z in prof], w, (x - w / 2, back, 0), mat, (0, 0, 90), bevel)


def panel(p, x, w, z0, z1, mat="iron", y=0.10, deep=0.07):
    p.box((w, deep, z1 - z0), (x, y - deep / 2, z0), mat, bevel=0.03)
    k = 0.09
    p.rivets([(x + sx * (w / 2 - k), y - deep, z) for sx in (-1, 1) for z in (z0 + k, z1 - k)])


def arch(p, x, w, h, z, glow="hollow", bars=True, frame="iron"):
    o = lancet(w, h)
    i = [(a * 0.72, 0.03 + b * 0.86) for a, b in o]
    p.prism([(a, z + b) for a, b in o], 0.16, (x, 0.14, 0), frame, bevel=0.0, holes=[(a, z + b) for a, b in i])
    p.prism([(a, z + b) for a, b in i], 0.02, (x, 0.115, 0), glow)
    if bars:
        p.box((0.035, 0.05, h * 0.82), (x, 0.07, z + 0.02), "dark", bevel=0)
        for k in (0.25, 0.5):
            p.box((w * 0.7, 0.05, 0.035), (x, 0.07, z + h * k), "dark", bevel=0)
    p.box((w * 1.12, 0.22, 0.09), (x, 0.03, z - 0.07), frame, bevel=0.02)


def wall_panels():
    p = body(Piece("wall_panels"))
    for x in (-0.75, 0.75):
        rib(p, x)
    panel(p, -1.2, 0.56, -1.55, -0.95)
    panel(p, -1.2, 0.56, -0.9, -0.3, "oxide")
    panel(p, 0.0, 1.1, -1.55, -0.72)
    panel(p, 0.0, 1.1, -0.66, -0.3, "dark")
    for i in range(6):  # louvres
        p.box((0.92, 0.07, 0.05), (0, 0.02, -1.45 + i * 0.12), "dark", (25, 0, 0), 0.01)
    panel(p, 1.2, 0.56, -1.55, -0.3, "iron")
    p.box((0.34, 0.05, 0.12), (1.2, 0.02, -0.62), "ochre", bevel=0.01)
    return p


def wall_arches():
    p = body(Piece("wall_arches"))
    for x in (-1.5, -0.5, 0.5, 1.5):
        if abs(x) < 1:
            rib(p, x, 0.2)
    for x in (-1.0, 0.0, 1.0):
        arch(p, x, 0.62, 1.22, -1.52, "ember" if x == 0.0 else "hollow")
        p.box((0.76, 0.05, 0.12), (x, 0.08, -0.36), "oxide", bevel=0.015)
    return p


def wall_pipes():
    p = body(Piece("wall_pipes"))
    panel(p, -0.72, 1.4, -1.55, -0.3, "dark")
    panel(p, 0.72, 1.4, -1.55, -0.3, "dark")
    p.pipe([(-1.5, -0.16, -0.62), (1.5, -0.16, -0.62)], 0.15, "oxide", 12, False)
    p.pipe([(-1.5, -0.10, -0.98), (0.35, -0.10, -0.98), (0.35, -0.10, -1.9)], 0.10, "steel", 10, False)
    p.pipe([(-1.5, -0.08, -1.24), (-0.55, -0.08, -1.24), (-0.55, -0.12, -2.0)], 0.07, "brass", 8, False)
    for x in (-1.05, 0.0, 1.05):  # clamps and flanges
        p.rod((x - 0.05, -0.16, -0.62), (x + 0.05, -0.16, -0.62), 0.2, "steel", 12)
        p.box((0.12, 0.3, 0.12), (x, 0.0, -0.86), "iron", bevel=0.02)
    p.rod((0.95, -0.16, -0.62), (0.95, -0.42, -0.62), 0.06, "steel")
    p.lathe([(0.19, 0), (0.19, 0.05)], (0.95, -0.40, -0.62), "ochre", 10, (90, 0, 0))
    p.lathe([(0.13, 0), (0.13, 0.04), (0.0, 0.06)], (0.72, -0.10, -1.25), "bone", 12, (90, 0, 0))
    p.box((0.32, 0.16, 0.42), (1.05, 0.02, -1.5), "iron", bevel=0.03)
    p.box((0.10, 0.02, 0.05), (1.05, -0.07, -1.24), "teal", bevel=0)
    return p


def wall_fan():
    p = body(Piece("wall_fan"))
    for x in (-1.12, 1.12):
        rib(p, x, 0.3)
    panel(p, 0, 1.8, -1.58, -0.28, "dark")
    p.lathe([(0.62, 0), (0.62, 0.14), (0.52, 0.16), (0.50, 0.02)], (0, 0.06, -0.93), "iron", 20, (90, 0, 0))
    p.lathe([(0.51, 0), (0.0, 0.001)], (0, 0.05, -0.93), "hollow", 20, (90, 0, 0))
    for i in range(6):
        a = i * 60
        p.box((0.16, 0.03, 0.40), (math.sin(math.radians(a)) * 0.09, 0.0, -0.93 + math.cos(math.radians(a)) * 0.09), "steel", (0, a, 0) if False else (18, a, 0), 0.0, (1.7, 1))
    p.lathe([(0.12, 0), (0.12, 0.09), (0.05, 0.13)], (0, 0.03, -0.93), "brass", 12, (90, 0, 0))
    for a in (45, 135, 225, 315):
        s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
        p.lathe([(0.05, 0), (0.05, 0.05)], (s * 0.74, 0.03, -0.93 + c * 0.6), "steel", 6, (90, 0, 0))
    return p


def wall_plain():
    p = body(Piece("wall_plain"))
    rib(p, 0, 0.34)
    for s in (-1, 1):
        panel(p, s * 0.86, 1.2, -1.56, -1.0)
        panel(p, s * 0.86, 1.2, -0.94, -0.3, "dark" if s > 0 else "iron")
        p.beam((s * 0.35, 0.02, -1.5), (s * 1.38, 0.02, -0.36), 0.09, "iron", 0.06, 0.012)
    p.box((0.16, 0.08, 0.2), (0.0, -0.05, -0.56), "dark", bevel=0.02)
    p.box((0.10, 0.04, 0.13), (0.0, -0.10, -0.53), "amber", bevel=0.0)
    return p


def short():
    p = body(Piece("short"), 1.0)
    panel(p, 0, 0.86, -1.56, -0.86)
    panel(p, 0, 0.86, -0.8, -0.3, "dark")
    return p


def S_(a):
    return math.sin(math.radians(a))


def C_(a):
    return math.cos(math.radians(a))


def post(name, lamp):
    """Eight-sided, so it takes a bend of any angle."""
    p = Piece(name)
    s = math.pi / 8
    p.lathe([(0.66, DOWN), (0.66, -1.86), (0.56, -1.74), (0.52, -1.66), (0.46, -1.55)], (0, 0.18, 0), "stone", 8, spin=s)
    p.lathe([(0.43, -1.6), (0.40, -0.45), (0.50, -0.30), (0.50, -0.05)], (0, 0.18, 0), "iron", 8, spin=s)
    p.lathe([(0.47, -1.02), (0.47, -0.90)], (0, 0.18, 0), "brass", 8, spin=s)
    p.lathe([(0.58, -0.05), (0.58, 0.20), (0.50, 0.28), (0.40, 0.28)], (0, 0.18, 0), "stone", 8, spin=s)
    p.lathe([(0.42, 0.26), (0.42, 0.34), (0.36, 0.38), (0.24, 0.38)], (0, 0.18, 0), "iron", 8, spin=s)
    p.lathe([(0.60, 0.04), (0.60, 0.10)], (0, 0.18, 0), "brass", 8, spin=s)
    p.rivets([(S_(a) * 0.38, 0.18 + C_(a) * 0.38, 0.35) for a in range(0, 360, 45)], 0.035, way=(0, 0, 1))
    for a in range(0, 360, 90):
        q, r = math.sin(math.radians(a)), -math.cos(math.radians(a))
        p.box((0.22, 0.12, 0.5), (q * 0.40, 0.18 + r * 0.40, -0.82), "dark", (0, 0, a), 0.02)
        if lamp:
            p.box((0.12, 0.05, 0.36), (q * 0.46, 0.18 + r * 0.46, -0.75), "amber", (0, 0, a), 0.0)
    if lamp:
        p.lathe([(0.24, 0.36), (0.20, 0.44), (0.10, 0.50), (0.12, 0.60), (0.03, 0.88), (0, 0.90)], (0, 0.18, 0), "brass", 8, spin=s)
    else:
        p.lathe([(0.22, 0.36), (0.22, 0.43), (0.0, 0.50)], (0, 0.18, 0), "iron", 8, spin=s)
    return p


def deep_a():
    """5 m further down: great arches on piers."""
    p = Piece("deep_a")
    p.box((L, 0.5, 5.2), (0, 0.5, -7.2), "dark", bevel=0)
    for x in (-1.5, 1.5):
        _side(p, [(0.2, -2.1), (-0.32, -2.1), (-0.46, -4.6), (-0.7, -5.4), (-0.7, -7.2), (0.2, -7.2)], x, 0.4, "stone", 0.04)
    o = lancet(2.4, 3.9)
    p.prism([(a, -6.6 + b) for a, b in o], 0.3, (0, 0.28, 0), "iron", holes=[(a * 0.84, -6.55 + b * 0.92) for a, b in o])
    p.prism([(a * 0.84, -6.55 + b * 0.92) for a, b in o], 0.02, (0, 0.24, 0), "hollow")
    for x in (-0.5, 0, 0.5):
        p.box((0.07, 0.07, 3.3), (x, 0.12, -6.5), "iron", bevel=0)
    for z in (-5.6, -4.6, -3.7):
        p.box((1.9, 0.07, 0.07), (0, 0.12, z), "iron", bevel=0)
    p.box((L, 0.7, 0.24), (0, 0.10, -2.52), "stone", bevel=0.05)
    p.box((0.5, 0.1, 0.12), (0, 0.0, -2.78), "ember", bevel=0)
    return p


def deep_b():
    """A drain and a fall of pipes."""
    p = Piece("deep_b")
    p.box((L, 0.5, 5.2), (0, 0.5, -7.2), "dark", bevel=0)
    for x in (-1.5, 1.5):
        _side(p, [(0.2, -2.1), (-0.32, -2.1), (-0.46, -4.6), (-0.7, -5.4), (-0.7, -7.2), (0.2, -7.2)], x, 0.4, "stone", 0.04)
    p.box((L, 0.7, 0.24), (0, 0.10, -2.52), "stone", bevel=0.05)
    p.lathe([(0.78, -0.1), (0.78, 0.55), (0.62, 0.55), (0.60, 0.1)], (-0.35, 0.28, -3.9), "oxide", 18, (90, 0, 0))
    p.lathe([(0.61, 0), (0, 0.001)], (-0.35, 0.1, -3.9), "hollow", 18, (90, 0, 0))
    p.pipe([(0.75, -0.1, -2.4), (0.75, -0.1, -7.2)], 0.17, "steel", 10, False)
    p.pipe([(1.08, -0.05, -2.4), (1.08, -0.05, -5.0), (0.2, -0.05, -5.6), (0.2, -0.05, -7.2)], 0.11, "brass", 8, False)
    for z in (-3.2, -4.6, -6.0):
        p.box((0.9, 0.4, 0.12), (0.8, 0.1, z), "iron", bevel=0.02)
    for i in range(3):
        panel(p, -0.6, 1.3, -7.0 + i * 0.66, -6.42 + i * 0.66, ("iron", "dark", "iron")[i], 0.27)
    return p


def deep_post():
    p = Piece("deep_post")
    s = math.pi / 8
    p.lathe([(1.0, -7.2), (0.95, -5.4), (0.74, -4.9), (0.66, -2.3)], (0, 0.18, 0), "stone", 8, spin=s)
    p.lathe([(0.80, -4.5), (0.80, -4.2)], (0, 0.18, 0), "iron", 8, spin=s)
    p.lathe([(0.76, -2.9), (0.76, -2.6)], (0, 0.18, 0), "iron", 8, spin=s)
    return p


if __name__ == "__main__":
    kit.WEAR = True
    bake("walls", [wall_panels(), wall_arches(), wall_pipes(), wall_fan(), wall_plain(), short(), post("post_lamp", True), post("post_plain", False), deep_a(), deep_b(), deep_post()])
