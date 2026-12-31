"""What stands about on the land nobody walks on, and what is laid where they do: python3.13 tools/hd_map/props.py [set ...]
Two sheets: `works` (what is large) and `yard` (what is small or near)."""
import math
import random
import sys

import kit
from kit import Piece, bake, lancet
from walls import _side, arch, panel

S = math.sin
C = math.cos
R = math.radians


def lattice(p, a, b, w0, w1, n, mat="iron", t=0.09):
    """A mast of four legs from height a to b."""
    for i in range(n):
        z0, z1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        r0, r1 = (w0 + (w1 - w0) * i / n) / 2, (w0 + (w1 - w0) * (i + 1) / n) / 2
        q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for k in range(4):
            (x, y), (u, v) = q[k], q[(k + 1) % 4]
            p.beam((x * r0, y * r0, z0), (x * r1, y * r1, z1), t, mat)
            p.beam((x * r1, y * r1, z1), (u * r1, v * r1, z1), t * 0.6, mat)
            m = i % 2
            p.beam(((x if m else u) * r0, (y if m else v) * r0, z0), ((u if m else x) * r1, (v if m else y) * r1, z1), t * 0.55, mat)


def truss(p, a, b, w, n, mat="ochre", t=0.08):
    """A boom from a to b, three-sided, flat on top."""
    from mathutils import Vector
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    s = d.cross(Vector((0, 0, 1))).normalized() * w / 2
    u = s.cross(d).normalized() * w * 0.8
    for i in range(n):
        f, g = i / n, (i + 1) / n
        k0, k1 = a.lerp(b, f), a.lerp(b, g)
        for e in (s, -s):
            p.beam(k0 + e, k1 + e, t, mat)
            p.beam(k0 + e, (k0 + k1) / 2 - u, t * 0.6, mat)
            p.beam((k0 + k1) / 2 - u, k1 + e, t * 0.6, mat)
        p.beam(k0 + s, k0 - s, t * 0.7, mat)
        p.beam((k0 + k1) / 2 - u if i == 0 else a.lerp(b, f - 0.5 / n) - u, (k0 + k1) / 2 - u, t, mat)


# --- works ---

def tank():
    p = Piece("tank")
    p.lathe([(1.75, 0), (1.75, 0.35), (1.6, 0.42)], (0, 0, 0), "stone", 20)
    p.lathe([(1.45, 0.4), (1.45, 3.4), (1.30, 3.75), (0.85, 4.05), (0.3, 4.15), (0.0, 4.17)], (0, 0, 0), "bone", 24)
    for z in (0.75, 1.75, 2.75, 3.38):
        p.lathe([(1.45, z - 0.06), (1.52, z - 0.05), (1.52, z + 0.05), (1.45, z + 0.06)], (0, 0, 0), "iron", 24)
    p.lathe([(1.465, 2.0), (1.465, 2.5)], (0, 0, 0), "oxide", 24)
    for i in range(8):
        a = i * 45 + 10
        p.box((0.16, 0.12, 3.0), (S(R(a)) * 1.5, -C(R(a)) * 1.5, 0.4), "iron", (0, 0, a), 0.02)
    for s in (-0.17, 0.17):
        p.box((0.05, 0.05, 3.5), (0.5 + s, -1.62, 0.3), "steel", (0, 0, 0), 0)
    for i in range(11):
        p.box((0.34, 0.04, 0.04), (0.5, -1.62, 0.5 + i * 0.3), "steel", bevel=0)
    p.pipe([(0, 0, 4.05), (0, 0, 4.5), (-1.95, 0, 4.5), (-1.95, 0, 0)], 0.15, "steel", 10)
    p.lathe([(0.26, 0), (0.26, 0.18), (0.1, 0.24), (0, 0.25)], (0.7, 0.3, 3.95), "brass", 12)
    p.box((0.3, 0.12, 0.42), (-0.7, -1.36, 1.0), "dark", (0, 0, -27), 0.02)
    p.box((0.12, 0.05, 0.14), (-0.735, -1.43, 1.2), "teal", (0, 0, -27), 0)
    return p


def tank_low():
    p = Piece("tank_low")  # a lying boiler on saddles
    for x in (-1.3, 0, 1.3):
        _side(p, [(-0.95, 0), (-0.75, 1.0), (0.75, 1.0), (0.95, 0)], x, 0.3, "stone", 0.04, 0)
    p.lathe([(0, -2.25), (0.45, -2.2), (0.8, -2.0), (0.95, -1.7), (0.95, 1.7), (0.8, 2.0), (0.45, 2.2), (0, 2.25)], (0, 0, 1.35), "oxide", 22, (0, 90, 0))
    for x in (-1.55, -0.65, 0.65, 1.55):
        p.lathe([(0.95, -0.06), (1.01, -0.05), (1.01, 0.05), (0.95, 0.06)], (x, 0, 1.35), "iron", 22, (0, 90, 0))
    p.lathe([(0.36, 0), (0.36, 0.35), (0.24, 0.5), (0, 0.54)], (-0.3, 0, 2.22), "brass", 14)
    p.pipe([(0.9, 0, 2.2), (0.9, 0, 2.7), (0.9, 1.3, 2.7), (0.9, 1.3, 0)], 0.12, "steel", 8)
    p.pipe([(-0.95, -0.92, 1.35), (-0.95, -1.25, 1.35), (-0.95, -1.25, 0)], 0.09, "brass", 8)
    p.box((2.9, 0.5, 0.05), (0, 0.0, 2.36), "iron", bevel=0) if False else None
    p.lathe([(0.2, 0), (0.2, 0.05)], (2.22, 0, 1.35), "bone", 12, (0, 90, 0))
    return p


def chimney():
    p = Piece("chimney")
    p.lathe([(1.5, 0), (1.5, 0.9), (1.3, 1.1), (1.15, 1.2)], (0, 0, 0), "stone", 8, spin=R(22.5))
    p.lathe([(1.0, 1.1), (0.78, 4.2), (0.62, 8.2), (0.80, 8.5), (0.80, 8.9), (0.60, 8.95), (0.52, 8.5)], (0, 0, 0), "rust", 16)
    for z, r in ((2.0, 0.98), (4.2, 0.82), (6.2, 0.75)):
        p.lathe([(r - 0.05, z - 0.13), (r + 0.05, z - 0.1), (r + 0.05, z + 0.1), (r - 0.05, z + 0.13)], (0, 0, 0), "iron", 16)
    p.lathe([(0.7, 7.1), (0.72, 7.6)], (0, 0, 0), "bone", 16)
    p.lathe([(0.54, 8.6), (0, 8.61)], (0, 0, 0), "ember", 16)
    for a in (0, 90, 180, 270):
        x, y = S(R(a)), -C(R(a))
        p.beam((x * 1.45, y * 1.45, 0.8), (x * 0.86, y * 0.86, 3.6), 0.26, "stone", bevel=0.03)
        p.box((0.5, 0.1, 0.55), (x * 1.38, y * 1.38, 0.15), "ember" if a == 0 else "dark", (0, 0, a), 0)
    for i in range(18):
        p.box((0.34, 0.04, 0.04), (0, -1.05 + i * 0.022, 1.6 + i * 0.36), "steel", bevel=0)
    return p


def crane():
    p = Piece("crane")
    p.box((2.4, 2.4, 0.5), (0, 0, 0), "stone", bevel=0.08)
    p.box((1.7, 1.7, 0.3), (0, 0, 0.5), "iron", bevel=0.05)
    lattice(p, 0.7, 4.6, 1.3, 1.0, 4, "ochre", 0.13)
    p.lathe([(0.85, 4.6), (0.85, 4.85)], (0, 0, 0), "dark", 16)
    p.box((1.5, 1.4, 1.0), (0.3, 0, 4.85), "ochre", bevel=0.08)
    p.box((1.05, 0.05, 0.5), (0.3, -0.71, 5.2), "hollow", bevel=0)
    p.box((0.04, 1.0, 0.5), (1.06, 0, 5.2), "amber", bevel=0)
    truss(p, (-0.6, 0, 5.6), (-3.4, 0, 5.5), 0.7, 3)
    p.box((1.0, 1.3, 0.8), (-3.1, 0, 4.85), "stone", bevel=0.08)
    truss(p, (1.0, 0, 5.5), (8.2, 0, 7.4), 0.8, 9)
    lattice_top = (0.1, 0, 7.6)
    for y in (-0.4, 0.4):
        p.beam((-0.3, y, 5.8), lattice_top, 0.12, "ochre")
        p.beam((0.9, y, 5.8), lattice_top, 0.12, "ochre")
    p.rod(lattice_top, (7.6, 0, 7.4), 0.025, "dark", 4)
    p.rod(lattice_top, (4.0, 0, 6.4), 0.025, "dark", 4)
    p.rod(lattice_top, (-3.3, 0, 5.6), 0.025, "dark", 4)
    p.rod((7.6, 0, 7.1), (7.6, 0, 3.6), 0.03, "dark", 4)
    p.box((0.35, 0.25, 0.4), (7.6, 0, 3.3), "ochre", bevel=0.04)
    p.lathe([(0.16, 0), (0.2, 0.05), (0.16, 0.1)], (7.6, 0, 3.05), "steel", 8, (90, 0, 0))
    p.box((0.14, 0.14, 0.12), lattice_top, "ember", bevel=0)
    return p


def pylon():
    p = Piece("pylon")
    for x in (-0.8, 0.8):
        for y in (-0.8, 0.8):
            p.box((0.5, 0.5, 0.4), (x, y, -0.1), "stone", bevel=0.05)
    lattice(p, 0.2, 6.4, 1.6, 0.45, 6, "iron", 0.12)
    p.box((0.45, 0.45, 0.5), (0, 0, 6.4), "iron", bevel=0.04)
    for z, w in ((5.0, 1.7), (6.2, 1.25)):
        for s in (-1, 1):
            p.beam((0, 0, z + 0.35), (s * w, 0, z), 0.10, "iron")
            p.beam((0, 0, z - 0.1), (s * w, 0, z), 0.10, "iron")
            p.lathe([(0.05, -0.45), (0.12, -0.42), (0.05, -0.36), (0.12, -0.30), (0.05, -0.24), (0.12, -0.18), (0.05, -0.1), (0.05, 0)], (s * w, 0, z), "bone", 8)
    p.lathe([(0.10, 6.9), (0.03, 7.7), (0, 7.75)], (0, 0, 0), "brass", 8)
    p.box((0.13, 0.13, 0.13), (0, 0, 6.95), "ember", bevel=0)
    return p


def foundry():
    """A hall of the works, its long side to the camera."""
    p = Piece("foundry")
    w, d, h = 11.0, 5.0, 4.6
    p.box((w + 0.8, d + 0.8, 0.9), (0, 0, -0.1), "stone", bevel=0.12)
    p.box((w, d, h), (0, 0, 0.6), "dark", bevel=0)
    f = -d / 2
    for i in range(6):
        x = -w / 2 + i * w / 5
        prof = [(0.1, 0.7), (-0.75, 0.7), (-0.72, 2.3), (-0.42, 2.7), (-0.40, 4.3), (-0.12, 4.9), (0.1, 5.0)]
        _side(p, prof, x, 0.46, "stone", 0.04, f)
        p.lathe([(0.24, 0), (0.24, 0.25), (0.0, 1.05)], (x, f - 0.1, 5.0), "iron", 4, spin=R(45))
    for i in range(5):
        x = -w / 2 + (i + 0.5) * w / 5
        q = Piece("t")
        arch(q, 0, 1.25, 2.9, 0, "ember" if i in (1, 3) else ("hollow" if i != 2 else "amber"))
        p.add(q, (x, f - 0.1, 1.5))
        p.box((1.55, 0.14, 0.34), (x, f - 0.02, 4.55), "oxide", bevel=0.03)
        p.box((1.55, 0.2, 0.5), (x, f - 0.05, 0.9), "iron", bevel=0.04)
    for s in (-1, 1):  # its ends
        for k in (-1, 1):
            p.box((0.3, 1.9, 3.4), (s * w / 2, k * 1.2, 1.0), "iron", bevel=0.05)
    n = 5  # a roof in saw teeth, glass to the left
    for i in range(n):
        x0 = -w / 2 + i * w / n
        t = w / n
        p.prism([(x0, 5.15), (x0, 6.35), (x0 + 0.16, 6.42), (x0 + t, 5.25), (x0 + t, 5.15)], d + 0.3, (0, d / 2 + 0.15, 0), "rust" if i % 2 else "oxide", bevel=0.0)
        for k in range(5):
            p.beam((x0 + 0.16, -2.2 + k * 1.1, 6.44), (x0 + t, -2.2 + k * 1.1, 5.28), 0.07, "iron")
        p.box((0.06, d - 0.4, 0.75), (x0 - 0.02, 0, 5.4), "amber" if i in (1, 2, 4) else "hollow", bevel=0)
        for k in range(6):
            p.box((0.1, 0.07, 0.85), (x0 - 0.03, -2.1 + k * 0.84, 5.35), "iron", bevel=0)
    p.pipe([(-w / 2 - 0.4, f - 0.55, 0.5), (-w / 2 - 0.4, f - 0.55, 3.4), (-w / 2 + 2.6, f - 0.55, 3.4) if False else (-w / 2 - 0.4, 0, 3.4)], 0.22, "steel", 10)
    return p


def cooler():
    """A great fan lying in a drum; its blades turn by themselves (`rotor`)."""
    p = Piece("cooler")
    p.box((4.0, 4.0, 0.5), (0, 0, -0.1), "stone", bevel=0.1)
    p.lathe([(1.85, 0.4), (1.7, 0.9), (1.75, 1.6), (1.9, 1.75), (1.9, 1.95), (1.62, 1.95), (1.55, 1.5), (1.55, 0.8)], (0, 0, 0), "iron", 24, caps=False)
    p.lathe([(1.56, 0.85), (0, 0.86)], (0, 0, 0), "hollow", 24)
    p.lathe([(1.79, 1.15), (1.79, 1.4)], (0, 0, 0), "ochre", 24, caps=False)
    for a in range(0, 180, 60):
        p.box((3.3, 0.1, 0.1), (0, 0, 1.8), "steel", (0, 0, a), 0)
    for i in range(8):
        a = i * 45 + 22
        p.box((0.2, 0.3, 1.2), (S(R(a)) * 1.85, -C(R(a)) * 1.85, 0.35), "stone", (0, 0, a), 0.03, (1, 0.5))
    p.box((0.7, 0.5, 0.8), (1.6, -1.6, 0.35), "blue", bevel=0.05)
    p.box((0.3, 0.05, 0.12), (1.6, -1.87, 0.85), "teal", bevel=0)
    return p


def rotor():
    p = Piece("rotor")
    p.lathe([(0.3, -0.1), (0.3, 0.12), (0.12, 0.2), (0, 0.21)], (0, 0, 0), "brass", 12)
    for i in range(6):
        a = R(i * 60)
        p.box((1.18, 0.42, 0.04), (C(a) * 0.85, S(a) * 0.85, 0), "steel", (24, 0, i * 60), 0.0)
    return p


def engine():
    """A dead locomotive, nose to +x, off its bogies."""
    p = Piece("engine")
    p.box((5.6, 1.7, 0.35), (0, 0, 0.75), "dark", bevel=0.05)
    p.lathe([(0, -1.0), (0.72, -0.98), (0.8, -0.9), (0.8, 2.3), (0.74, 2.42), (0.2, 2.55), (0, 2.56)], (0, 0, 1.75), "iron", 20, (0, 90, 0))
    for x in (-0.6, 0.35, 1.3, 2.2):
        p.lathe([(0.8, -0.06), (0.86, -0.05), (0.86, 0.05), (0.8, 0.06)], (x, 0, 1.75), "brass" if x > 2 else "oxide", 20, (0, 90, 0))
    p.lathe([(0.26, 0), (0.22, 0.5), (0.36, 0.72), (0.34, 0.8), (0.22, 0.78)], (1.8, 0, 2.45), "dark", 12)
    p.lathe([(0.34, 0), (0.34, 0.25), (0.2, 0.42), (0, 0.45)], (0.8, 0, 2.45), "brass", 12)
    p.box((1.6, 1.75, 1.75), (-1.85, 0, 1.1), "oxide", bevel=0.06)
    p.prism([(-2.85, 2.8), (-2.75, 3.02), (-0.95, 3.02), (-0.85, 2.8)], 2.1, (0, 1.05, 0), "iron", bevel=0.03)
    for y in (-0.9, 0.86):
        q = Piece("t")
        arch(q, 0, 0.55, 0.85, 0, "hollow", False, "brass")
        p.add(q, (-1.45, y, 1.75), 0 if y < 0 else 180)
        p.add(q, (-2.2, y, 1.75), 0 if y < 0 else 180)
    for x in (-2.1, -0.9, 0.3, 1.5):
        for y in (-0.86, 0.86):
            p.lathe([(0.52, -0.08), (0.52, 0.08), (0.42, 0.1), (0.40, 0.04), (0.14, 0.05), (0.12, 0.12), (0, 0.13)] if y > 0 else [(0.52, -0.08), (0.52, 0.08), (0.42, 0.1), (0.40, 0.04), (0.14, 0.05), (0.12, 0.12), (0, 0.13)], (x, y, 0.5), "steel", 14, (90 if y < 0 else -90, 0, 0))
    p.box((3.4, 0.08, 0.12), (-0.3, -1.03, 0.46), "steel", (0, 1, 0), 0.0)
    p.prism([(2.8, 0.2), (3.45, 0.15), (2.9, 0.95), (2.75, 0.95)], 1.7, (0, 0.85, 0), "ochre", bevel=0.02)
    p.lathe([(0.17, 0), (0.2, 0.18), (0.12, 0.18)], (2.4, 0, 2.55), "brass", 10, (0, 60, 0))
    p.pipe([(-0.9, -0.84, 2.0), (2.1, -0.84, 2.0)], 0.05, "brass", 6, False)
    return p


def gondola(name="wagon", mat="blue"):
    """An open wagon, its length along x."""
    p = Piece(name, 4)
    p.box((4.6, 1.6, 0.22), (0, 0, 0.72), "dark", bevel=0.03)
    for y in (-0.85, 0.85):
        p.box((4.5, 0.09, 1.05), (0, y, 0.9), mat, bevel=0.02)
        for i in range(7):
            p.box((0.13, 0.11, 1.12), (-2.15 + i * 0.717, y + (0.06 if y > 0 else -0.06), 0.85), mat, bevel=0.02)
        p.box((4.6, 0.2, 0.1), (0, y, 1.93), "iron", bevel=0.02)
    for x in (-2.25, 2.25):
        p.box((0.09, 1.7, 1.05), (x, 0, 0.9), mat, bevel=0.02)
        p.box((0.2, 1.8, 0.1), (x, 0, 1.93), "iron", bevel=0.02)
        p.lathe([(0.14, 0), (0.14, 0.05), (0.07, 0.06), (0.07, 0.3)], (x + (0.42 if x > 0 else -0.42), 0.5, 0.82), "steel", 8, (0, -90 if x > 0 else 90, 0))
        p.lathe([(0.14, 0), (0.14, 0.05), (0.07, 0.06), (0.07, 0.3)], (x + (0.42 if x > 0 else -0.42), -0.5, 0.82), "steel", 8, (0, -90 if x > 0 else 90, 0))
    p.box((4.4, 1.6, 0.02), (0, 0, 1.0), "rust", bevel=0)
    for x in (-1.6, -0.9, 0.9, 1.6):
        for y in (-0.72, 0.72):
            p.lathe([(0.36, -0.07), (0.36, 0.07), (0.1, 0.08), (0, 0.12)], (x, y, 0.38), "steel", 12, (90 if y < 0 else -90, 0, 0))
    r = random.Random(3)
    for i in range(26):  # a load of scrap
        x, y = r.uniform(-1.9, 1.9), r.uniform(-0.55, 0.55)
        p.box((r.uniform(0.3, 1.1), r.uniform(0.12, 0.4), r.uniform(0.05, 0.2)), (x, y, 1.0 + r.uniform(0.0, 0.85) * (1 - abs(x) / 2.6)), r.choice(["rust", "iron", "oxide", "steel", "ochre", "dark"]), (r.uniform(-35, 35), r.uniform(-35, 35), r.uniform(0, 180)), 0.015)
    return p


def bridge():
    """3.5 m of a trestle that carries the rails along x: its deck at z = 0, its girder to the camera."""
    p = Piece("bridge")
    l = 3.5
    p.box((l, 3.2, 0.16), (0, 0, -0.17), "iron", bevel=0)
    for i in range(4):
        x = -l / 2 + (i + 0.5) * l / 4
        p.box((l / 4 - 0.04, 1.2, 0.03), (x, 0, -0.03), "dark" if i % 2 else "iron", bevel=0.012)
        for s in (-1, 1):
            p.box((l / 4 - 0.04, 0.42, 0.03), (x, s * 1.0, -0.03), "iron", bevel=0.012)
            p.box((l / 4 - 0.1, 0.12, 0.012), (x, s * 1.36, -0.008), "ochre" if i % 2 else "dark", bevel=0)
            p.rivets([(x + q * 0.36, s * 0.9, -0.002) for q in (-1, 1)], 0.028, way=(0, 0, 1))
        if i % 2:
            for k in range(7):
                p.box((l / 4 - 0.16, 0.05, 0.02), (x, -0.42 + k * 0.14, 0.0), "steel", bevel=0)
    for y in (-1.62, 1.62):
        p.box((l, 0.20, 0.16), (0, y, -0.08), "steel", bevel=0.03)
        p.box((l, 0.16, 0.16), (0, y, -0.5), "iron", bevel=0.0)
        p.box((l, 0.24, 0.2), (0, y, -2.0), "iron", bevel=0.02)
        for i in range(2):
            x = -l / 2 + i * l / 2
            p.beam((x, y, -1.9), (x + l / 4, y, -0.45), 0.15, "oxide")
            p.beam((x + l / 4, y, -0.45), (x + l / 2, y, -1.9), 0.15, "oxide")
            p.box((0.34, 0.26, 0.34), (x + l / 4, y, -0.62), "iron", bevel=0.03)
            p.box((0.14, 0.2, 1.6), (x + l / 4, y, -2.0), "iron", bevel=0)
    for x in (-l / 4, l / 4):
        p.box((0.2, 3.2, 0.2), (x, 0, -2.0), "iron", bevel=0)
    return p


def pier():
    p = Piece("pier")
    for y in (-1.5, 1.5):
        p.beam((0, y * 1.35, -9.5), (0, y, -2.0), 0.42, "stone", bevel=0.05)
    for z in (-3.4, -5.0, -6.8):
        p.beam((0, -1.7, z), (0, 1.7, z), 0.2, "iron")
    for a, b in ((-2.2, -3.4), (-3.6, -5.0), (-5.2, -6.8)):
        p.beam((0, -1.6, a), (0, 1.6, b), 0.12, "oxide")
        p.beam((0, 1.6, a), (0, -1.6, b), 0.12, "oxide")
    p.box((0.7, 3.8, 0.35), (0, 0, -2.4), "stone", bevel=0.06)
    p.box((1.3, 5.0, 1.2), (0, 0, -9.8), "stone", bevel=0.1)
    return p


# --- yard ---

def container(name, mat):
    p = Piece(name)
    p.box((3.2, 1.3, 1.3), (0, 0, 0.08), mat, bevel=0.03)
    for i in range(12):
        x = -1.38 + i * 0.251
        for y in (-0.66, 0.66):
            p.box((0.12, 0.07, 1.05), (x, y, 0.2), mat, bevel=0.018)
        p.box((0.12, 1.1, 0.05), (x, 0, 1.36), mat, bevel=0.015)
    for x in (-1.58, 1.58):
        for y in (-0.63, 0.63):
            p.box((0.14, 0.14, 1.46), (x, y, 0), "iron", bevel=0.02)
    for y in (-0.63, 0.63):
        for z in (0.0, 1.36):
            p.box((3.1, 0.12, 0.12), (0, y, z), "iron", bevel=0.02)
    for y in (-0.3, 0.3):
        p.rod((1.64, y, 0.15), (1.64, y, 1.3), 0.03, "steel", 6)
        p.box((0.04, 0.24, 0.05), (1.67, y, 0.7), "steel", bevel=0)
    p.box((0.9, 0.02, 0.34), (-0.5, -0.705, 0.62), "bone", bevel=0)
    return p


def crates():
    p = Piece("crates")
    r = random.Random(5)
    for x, y, z, s, t, m in ((0, 0, 0, 0.8, 8, "wood"), (0.9, 0.1, 0, 0.7, -12, "iron"), (0.3, 0.05, 0.8, 0.6, 30, "wood"), (-0.75, -0.35, 0, 0.5, 20, "ochre"), (0.75, -0.65, 0, 0.42, 40, "wood")):
        q = Piece("t")
        q.box((s, s, s), (0, 0, 0), m, bevel=0.015)
        k = s / 2
        f = "iron" if m != "iron" else "dark"
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            q.box((0.09, 0.09, s + 0.03), (a * (k - 0.02), b * (k - 0.02), -0.005), f, bevel=0.015)
        for h in (0, s - 0.06):
            for a in (-1, 1):
                q.box((s, 0.08, 0.07), (0, a * (k - 0.01), h), f, bevel=0.012)
                q.box((0.08, s, 0.07), (a * (k - 0.01), 0, h), f, bevel=0.012)
        p.add(q, (x, y, z), t)
    return p


def barrels():
    p = Piece("barrels")
    for x, y, m, lie in ((0, 0, "oxide", 0), (0.62, 0.12, "blue", 0), (0.25, 0.55, "oxide", 0), (-0.55, -0.35, "ochre", 1)):
        t = (0, 0, 0) if not lie else (90, 0, 35)
        z = 0 if not lie else 0.27
        p.lathe([(0.25, 0), (0.27, 0.03), (0.27, 0.26), (0.29, 0.29), (0.27, 0.32), (0.27, 0.55), (0.29, 0.58), (0.27, 0.61), (0.27, 0.83), (0.25, 0.86), (0.22, 0.82), (0, 0.821)], (x, y, z), m, 14, t)
    return p


def spool():
    p = Piece("spool")
    for x in (-0.42, 0.42):
        p.lathe([(0.8, -0.05), (0.8, 0.05)], (x, 0, 0.8), "wood", 18, (0, 90, 0))
        p.lathe([(0.2, -0.08), (0.2, 0.08)], (x, 0, 0.8), "iron", 10, (0, 90, 0))
    p.lathe([(0.56, -0.38), (0.58, -0.3), (0.56, -0.2), (0.58, -0.1), (0.56, 0), (0.58, 0.1), (0.56, 0.2), (0.58, 0.3), (0.56, 0.38)], (0, 0, 0.8), "rubber", 18, (0, 90, 0))
    p.pipe([(0.1, -0.5, 1.05), (0.12, -0.95, 0.35), (0.15, -1.25, 0.06), (0.6, -1.6, 0.05), (1.2, -1.35, 0.05)], 0.05, "rubber", 6, False)
    return p


def pipeline():
    p = Piece("pipeline")  # 4 m along x
    p.pipe([(-2, 0, 0.75), (2, 0, 0.75)], 0.32, "oxide", 14, False)
    p.pipe([(-2, 0.5, 0.55), (2, 0.5, 0.55)], 0.15, "steel", 10, False)
    for x in (-1.98, 0):
        p.lathe([(0.41, -0.07), (0.41, 0.07)], (x, 0, 0.75), "iron", 14, (0, 90, 0))
    for x in (-1, 1):
        _side(p, [(-0.45, 0), (-0.36, 0.55), (0.75, 0.55), (0.85, 0)], x, 0.2, "stone", 0.03, 0)
        p.lathe([(0.36, -0.05), (0.36, 0.05)], (x, 0, 0.75), "steel", 14, (0, 90, 0))
    return p


def pipe_end():
    p = Piece("pipe_end")  # down into the ground
    p.pipe([(-1, 0, 0.75), (0.35, 0, 0.75), (0.35, 0, -0.3)], 0.32, "oxide", 14, False)
    p.pipe([(-1, 0.5, 0.55), (0.1, 0.5, 0.55), (0.1, 0.5, -0.3)], 0.15, "steel", 10, False)
    p.lathe([(0.62, 0), (0.62, 0.14), (0.45, 0.2), (0.33, 0.2)], (0.35, 0, 0), "stone", 14)
    p.lathe([(0.41, -0.07), (0.41, 0.07)], (-0.4, 0, 0.75), "iron", 14, (0, 90, 0))
    p.rod((-0.4, 0, 1.0), (-0.4, 0, 1.35), 0.05, "steel")
    p.lathe([(0.26, 0), (0.26, 0.05), (0.18, 0.05)], (-0.4, 0, 1.33), "ochre", 12)
    return p


def lamp():
    p = Piece("lamp")
    p.lathe([(0.32, 0), (0.30, 0.22), (0.16, 0.34), (0.10, 0.36)], (0, 0, -0.05), "stone", 8, spin=R(22.5))
    p.lathe([(0.075, 0.2), (0.055, 2.5)], (0, 0, 0), "iron", 8)
    p.lathe([(0.10, 1.15), (0.10, 1.25)], (0, 0, 0), "brass", 8)
    p.pipe([(0, 0, 2.4), (0, 0, 2.85), (0, -0.62, 2.85), (0, -0.62, 2.62)], 0.04, "iron", 6, False)
    p.lathe([(0.0, 0.0), (0.12, 0.02), (0.15, 0.22), (0.13, 0.24)], (0, -0.62, 2.34), "amber", 8)
    p.lathe([(0.24, 0.0), (0.18, 0.08), (0.04, 0.2), (0, 0.3)], (0, -0.62, 2.55), "iron", 8)
    return p


def signal():
    p = Piece("signal")
    p.box((0.5, 0.5, 0.25), (0, 0, -0.05), "stone", bevel=0.04)
    p.rod((0, 0, 0.1), (0, 0, 3.0), 0.06, "iron")
    p.box((0.42, 0.14, 0.95), (0, -0.05, 2.1), "dark", bevel=0.04)
    for z, m in ((2.75, "ember"), (2.45, "hollow"), (2.2, "hollow")):
        p.lathe([(0.12, 0), (0.12, 0.12), (0.1, 0.12), (0.09, 0.02), (0, 0.02)], (0, -0.12, z), "iron", 10, (90, 0, 0))
        p.lathe([(0.085, 0), (0, 0.03)], (0, -0.145, z), m, 10, (90, 0, 0))
    p.box((0.5, 0.04, 0.34), (0, -0.04, 1.35), "bone", bevel=0.01)
    return p


def rails():
    """3 m of track along x, its bed at z = 0."""
    p = Piece("rails")
    r = random.Random(9)
    for i in range(5):
        x = -1.2 + i * 0.6
        p.box((0.26, 2.3, 0.11), (x + r.uniform(-0.02, 0.02), r.uniform(-0.04, 0.04), 0.0), "wood", (0, 0, r.uniform(-1.5, 1.5)), 0.02)
        for y in (-0.72, 0.72):
            p.box((0.2, 0.3, 0.03), (x, y, 0.11), "rust", bevel=0.0)
            for q in (-0.11, 0.11):
                p.box((0.06, 0.05, 0.04), (x, y + q, 0.14), "iron", bevel=0)
    for y in (-0.72, 0.72):
        p.box((3.0, 0.15, 0.03), (0, y, 0.13), "rust", bevel=0)
        p.box((3.0, 0.04, 0.08), (0, y, 0.15), "rust", bevel=0)
        p.box((3.0, 0.10, 0.045), (0, y, 0.22), "polish", bevel=0.015)
    return p


def buffer():
    p = Piece("buffer")
    for y in (-0.72, 0.72):
        p.beam((0.9, y, 0.1), (0, y, 1.1), 0.16, "oxide", bevel=0.02)
        p.box((0.2, 0.2, 1.25), (0, y, 0), "oxide", bevel=0.03)
        p.lathe([(0.2, 0), (0.2, 0.08), (0.08, 0.1), (0.08, 0.3)], (-0.4, y, 0.95), "steel", 10, (0, 90, 0))
    p.box((0.22, 2.2, 0.36), (0, 0, 0.8), "ochre", bevel=0.03)
    for i in range(4):
        p.box((0.235, 0.22, 0.37), (0, -0.82 + i * 0.55, 0.797), "dark", bevel=0)
    return p


def scrapheap(seed):
    p = Piece("heap_%s" % "ab"[seed], seed + 3)
    r = random.Random(seed * 5 + 2)
    p.lathe([(1.5, -0.1), (1.05, 0.4), (0.5, 0.75), (0, 0.85)], (0, 0, 0), "rust", 10, scale=(1.15, 0.85))
    for i in range(52):
        a, d = r.random() * 6.28, r.random() ** 0.6
        x, y, z = C(a) * d * 1.6, S(a) * d * 1.2, 0.85 * (1 - d) ** 0.8
        k = r.random()
        t = (r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(0, 360))
        m = r.choice(["rust", "iron", "oxide", "steel", "dark", "blue", "ochre", "rust"])
        if k < 0.55:
            p.box((r.uniform(0.3, 0.9), r.uniform(0.15, 0.5), r.uniform(0.04, 0.12)), (x, y, z), m, t, 0.012)
        elif k < 0.7:
            p.lathe([(0.28, 0), (0.28, 0.12), (0.2, 0.12), (0.2, 0.0)], (x, y, z), m, 10, t)
        elif k < 0.85:
            p.lathe([(0.09, 0), (0.09, r.uniform(0.6, 1.3))], (x, y, z - 0.2), m, 8, t)
        else:
            p.beam((x, y, z - 0.1), (x + r.uniform(-0.8, 0.8), y + r.uniform(-0.6, 0.6), z + r.uniform(0.1, 0.8)), 0.09, m)
    return p


def girders():
    p = Piece("girders")
    r = random.Random(8)
    for i, (x, y, z, t, k) in enumerate(((0, 0, 0, 12, 0), (0.2, 0.5, 0, 4, 0), (0.1, 0.25, 0.32, 24, 3), (-0.3, -0.5, 0.0, -20, 0))):
        for h in (0, 0.24):
            p.box((3.2 - i * 0.3, 0.26, 0.045), (x, y, z + h), "rust" if i % 2 else "oxide", (0, k, t), 0.008)
        p.box((3.2 - i * 0.3, 0.05, 0.22), (x, y, z + 0.03), "rust" if i % 2 else "oxide", (0, k, t), 0)
    return p


def dead_tree(seed):
    p = Piece("tree_%s" % "ab"[seed], seed)
    r = random.Random(seed + 40)
    from mathutils import Vector

    def grow(a, d, l, w, n):
        b = a + d * l * 0.5 + Vector((r.gauss(0, 1), r.gauss(0, 1), 0)) * 0.10 * l
        c = b + (d + Vector((r.gauss(0, 0.25), r.gauss(0, 0.25), 0.1))).normalized() * l * 0.5
        p.rod(a, b, w, "wood", 6 if n < 2 else 4, w * 0.8)
        p.rod(b, c, w * 0.8, "wood", 6 if n < 2 else 4, w * 0.55)
        if n < 4:
            for i in range(2 + (n == 0)):
                s = (d + Vector((r.gauss(0, 0.75), r.gauss(0, 0.75), r.uniform(-0.1, 0.4)))).normalized()
                grow(c if i < 2 else b, s, l * r.uniform(0.6, 0.8), w * 0.52, n + 1)
    grow(Vector((0, 0, -0.2)), Vector((r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), 1)).normalized(), 1.25, 0.17, 0)
    for i in range(4):
        a = i * 1.6 + r.random()
        p.rod((0, 0, 0.18), (C(a) * 0.5, S(a) * 0.5, -0.08), 0.1, "wood", 5, 0.04)
    return p


def tuft(seed):
    """Dry growth of a few broad leaves; single blades clash with units."""
    p = Piece("tuft_%s" % "ab"[seed], seed)
    r = random.Random(seed + 11)
    for i in range(8 + seed * 2):
        a, l = i * 2.4 + r.random() * 0.5, r.uniform(0.26, 0.46)
        x, y = C(a), S(a)
        w = 0.055
        from mathutils import Vector
        root, mid, tip = Vector((x * 0.04, y * 0.04, -0.03)), Vector((x * l * 0.45, y * l * 0.45, l * 0.75)), Vector((x * l * 1.05, y * l * 1.05, l * 0.72))
        side = Vector((-y, x, 0)) * w
        import bmesh
        b = bmesh.new()
        q = [b.verts.new(v) for v in (root - side * 0.5, root + side * 0.5, mid + side, tip, mid - side, mid + Vector((0, 0, 0.03)), root + Vector((0, 0, -0.02)), mid - Vector((0, 0, 0.03)))]
        for f in ((0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5), (1, 0, 7), (2, 1, 7), (3, 2, 7), (4, 3, 7), (0, 4, 7)):
            b.faces.new([q[k] for k in f])
        b.verts.remove(q[6])
        p._take(b, "leaf", (0, 0, 0), (0, 0, 0), 0)
    return p


def antenna():
    p = Piece("antenna")
    p.box((1.1, 1.1, 0.7), (0, 0, 0), "blue", bevel=0.06)
    p.box((0.7, 0.05, 0.3), (0, -0.55, 0.2), "dark", bevel=0.01)
    p.box((0.2, 0.05, 0.08), (0.1, -0.57, 0.34), "teal", bevel=0)
    p.rod((0, 0, 0.6), (0, 0, 2.0), 0.09, "iron")
    p.lathe([(0.0, 0.0), (0.4, 0.06), (0.75, 0.24), (0.95, 0.48), (0.90, 0.48), (0.7, 0.28), (0, 0.06)], (0.12, -0.12, 1.9), "steel", 18, (40, 0, 35))
    q = Piece("t")
    for i in range(12):
        a = R(i * 30)
        q.beam((C(a) * 0.12, S(a) * 0.12, 0.13), (C(a) * 0.88, S(a) * 0.88, 0.49), 0.055, "dark")
    for r_, z in ((0.45, 0.16), (0.72, 0.32)):
        q.lathe([(r_, z), (r_ + 0.05, z + 0.02), (r_ + 0.03, z + 0.05), (r_, z + 0.04)], (0, 0, 0), "dark", 18)
    from mathutils import Matrix, Vector
    q.bm.transform(Matrix.Translation(Vector((0.12, -0.12, 1.9))) @ Matrix.Rotation(R(35), 4, "Z") @ Matrix.Rotation(R(40), 4, "X"))
    p.add(q)
    p.rod((0.12, -0.12, 1.95), (0.52, -0.62, 2.55), 0.03, "steel", 6)
    p.lathe([(0.07, 0), (0.07, 0.1), (0, 0.12)], (0.5, -0.6, 2.5), "ember", 8)
    return p


def collar():
    """The works on a vent: an iron ring with three clamps, set in rock (which the view lays round it)."""
    p = Piece("collar")
    r = random.Random(12)
    p.lathe([(1.25, -0.1), (1.12, 0.22), (0.95, 0.30), (0.80, 0.34)], (0, 0, 0), "stone", 18, caps=False)
    p.lathe([(0.72, 0.1), (0.76, 0.42), (0.80, 0.5), (0.80, 0.62), (0.62, 0.66), (0.56, 0.6), (0.54, 0.15)], (0, 0, 0), "iron", 18, caps=False)
    p.lathe([(0.57, 0.42), (0.0, 0.43)], (0, 0, 0), "teal", 18)
    for i in range(3):
        a = R(i * 120 + 30)
        p.box((0.8, 0.26, 0.2), (C(a) * 1.0, S(a) * 1.0, 0.45), "ochre", (0, 18, i * 120 + 30), 0.03)
        p.box((0.24, 0.34, 0.55), (C(a) * 1.32, S(a) * 1.32, -0.05), "iron", (0, 0, i * 120 + 30), 0.03)
        p.box((0.1, 0.2, 0.06), (C(a) * 0.86, S(a) * 0.86, 0.72), "teal", (0, 0, i * 120 + 30), 0.0)
    return p


SETS = {
    "works": lambda: [tank(), tank_low(), chimney(), crane(), pylon(), foundry(), cooler(), rotor(), engine(), gondola(), bridge(), pier()],
    "yard": lambda: [container("box_oxide", "oxide"), container("box_blue", "blue"), crates(), barrels(), spool(), pipeline(), pipe_end(), lamp(), signal(), rails(), buffer(), scrapheap(0), scrapheap(1), girders(), dead_tree(0), dead_tree(1), tuft(0), tuft(1), antenna(), collar()],
}
if __name__ == "__main__":
    kit.WEAR = True
    for n in sys.argv[1:] or SETS:
        bake(n, SETS[n]())
