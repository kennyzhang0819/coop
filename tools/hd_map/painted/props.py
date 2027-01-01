"""Things people left on the moor, all in one picture: python3.13 tools/hd_map/painted/props.py -> art3d/hd/painted/props.*, and props.json,
how large each is, by which plan.py knows where it may stand. Each part has a material of MADE_OF. A piece looks to -y (the camera),
stands on z = 0, metres. What hangs and blows is a piece of its own, `cloth_*`: view/hd_painted/builder.gd lets it move.
For another map: a file like this with its own pieces; kit of shapes: `Work`."""
import contextlib
import json
import math
import os
import random

import brush
from brush import plain, sculpt
from sculpt import Vector, bmesh, hewn, hull, limb

# top, body, under, edge, moss, its light. Duller than units; no crimson, gold or violet, which are owners'
MADE_OF = {
    "wood": ("#a68a66", "#7d6650", "#4b4356", "#cdb489", None, None),
    "old": ("#9a927e", "#736d64", "#474a5c", "#c0b89e", "#64793f", "#8f9c50"),
    "iron": ("#87919a", "#59646f", "#3a4356", "#bcc6c9", None, None),
    "rope": ("#bfa878", "#96805a", "#5c5059", "#dbc896", None, None),
    "teal": ("#6f968c", "#4d7676", "#34505f", "#a5c2b2", None, None),
    "canvas": ("#bdb396", "#958c78", "#5f6074", "#dcd3b6", None, None),
    "clay": ("#a87c60", "#85604d", "#544555", "#c99f7e", None, None),
    "stone": ("#a39c87", "#7d7a73", "#555a6e", "#cabfa2", "#5f8244", "#8ba351"),
    "moss": ("#8aa050", "#62824a", "#3a5c50", "#acbd66", None, None),
    "skin": ("#8b8f74", "#66705f", "#3f5058", "#b3b38f", "#5f8244", "#8ba351"),
    "shell": ("#958760", "#6f6a4e", "#3f4a50", "#b9ab7c", "#5f8244", "#8ba351"),
    "dark": ("#4a4650", "#3a3845", "#2a2c3a", "#5d5960", None, None),
}
NAMES = list(MADE_OF)


class Work:
    """One piece in the making."""

    def __init__(self, seed):
        self.r, self.bm, self.m = random.Random(seed), bmesh.new(), 0

    @contextlib.contextmanager
    def of(self, name):
        n, was = len(self.bm.faces), self.m
        self.m = NAMES.index(name)
        yield self
        self.bm.faces.ensure_lookup_table()
        for f in self.bm.faces[n:]:
            f.material_index = self.m
        self.m = was

    def box(self, at, size, turn=0.0, lean=0.0, cut=0.15, wear=0.04):
        hewn(self.bm, self.r, at, size, turn, lean, cut, wear)

    def rod(self, a, b, q, q1=None, sides=8):
        limb(self.bm, [Vector(a), Vector(b)], [q, q if q1 is None else q1], sides)

    def line(self, pts, radii, sides=8):
        limb(self.bm, [Vector(p) for p in pts], radii if isinstance(radii, (list, tuple)) else [radii] * len(pts), sides)

    def turned(self, at, rows, sides=14):
        """A thing of the lathe: rows of (height, radius)."""
        limb(self.bm, [Vector(at) + Vector((0, 0, z)) for z, _ in rows], [q for _, q in rows], sides)

    def ball(self, at, size, turn=0.0, low=-1.0):
        pts = []
        for i in range(6):
            b = -math.pi / 2 + math.pi * i / 5
            for j in range(10):
                a = j * 0.628
                x, y, z = math.cos(b) * math.cos(a) * size[0], math.cos(b) * math.sin(a) * size[1], max(low, math.sin(b)) * size[2]
                pts.append(Vector(at) + Vector((x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn), z)))
        hull(self.bm, pts)

    def ring(self, at, q, thick, flat=False, n=14, gone=()):
        """A hoop or a wheel's rim: upright, facing the camera, or lying."""
        for i in range(n):
            if i not in gone:
                a, b = i / n * 2 * math.pi, (i + 1.1) / n * 2 * math.pi
                p = [(math.cos(k) * q, 0, math.sin(k) * q) if not flat else (math.cos(k) * q, math.sin(k) * q, 0) for k in (a, b)]
                self.rod(Vector(at) + Vector(p[0]), Vector(at) + Vector(p[1]), thick, sides=6)


def barrel(w, x, y, h=0.95, q=0.36, z0=0.0):
    with w.of("wood"):
        w.turned((x, y, z0), [(0, q * 0.78), (h * 0.25, q * 0.97), (h * 0.5, q), (h * 0.75, q * 0.97), (h, q * 0.78)])
    with w.of("iron"):
        for z in (0.13, 0.34, 0.66, 0.87):
            k = q * (1.055 - 0.9 * (z - 0.5) ** 2)
            w.turned((x, y, z0 + (z - 0.035) * h), [(0, k), (0.07 * h, k)])


def crate(w, x, y, s, turn=0.0, z0=0.0, shut=True):
    c, d = math.cos(turn), math.sin(turn)
    at = lambda u, v, z: (x + u * c - v * d, y + u * d + v * c, z0 + z)
    with w.of("wood"):
        if shut:
            w.box(at(0, 0, s * 0.48), (s * 0.94, s * 0.94, s * 0.94), turn)
        else:
            for u, v, a, b in ((0, -0.46, 1, 0.08), (0, 0.46, 1, 0.08), (-0.46, 0, 0.08, 1), (0.46, 0, 0.08, 1), ):
                w.box(at(u * s, v * s, s * 0.42), (a * s, b * s, s * 0.84), turn)
            w.box(at(0, 0, 0.08), (s * 0.9, s * 0.9, 0.12), turn)
    with w.of("old"):
        for u in (-0.44, 0.44):
            for v in (-0.49, 0.49):
                w.box(at(u * s, v * s, s * 0.48), (s * 0.15, s * 0.10, s), turn)
        for z in (0.10, 0.88):
            for v in (-0.49, 0.49):
                w.box(at(0, v * s, z * s), (s, s * 0.09, s * 0.14), turn)
                w.box(at(v * s, 0, z * s), (s * 0.09, s, s * 0.14), turn)


def sack(w, x, y, s=1.0, cloth="canvas"):
    with w.of(cloth):
        w.turned((x, y, 0), [(0, 0.26 * s), (0.10 * s, 0.34 * s), (0.34 * s, 0.30 * s), (0.50 * s, 0.13 * s), (0.56 * s, 0.10 * s), (0.66 * s, 0.17 * s)], 10)
    with w.of("rope"):
        w.turned((x, y, 0.50 * s), [(0, 0.145 * s), (0.06 * s, 0.145 * s)], 10)


def wheel(w, at, q, flat=False, gone=()):
    with w.of("wood"):
        w.ring(at, q * 0.88, 0.065, flat, 12, gone)
        for i in range(6):
            a = i * 1.047 + 0.3
            p = (math.cos(a) * q * 0.86, 0, math.sin(a) * q * 0.86) if not flat else (math.cos(a) * q * 0.86, math.sin(a) * q * 0.86, 0)
            if i not in gone:
                w.rod(at, Vector(at) + Vector(p), 0.045, sides=6)
    with w.of("iron"):
        w.ring(at, q, 0.045, flat, 14, gone)
        d = Vector((0, 0.12, 0)) if not flat else Vector((0, 0, 0.10))
        w.rod(Vector(at) - d, Vector(at) + d, 0.12, sides=10)


def roof(w, x0, x1, y, z, deep, drop, n, mat="old"):
    """Boards on both sides of a ridge along x."""
    with w.of(mat):
        for s in (-1, 1):
            for i in range(n):
                a, b = x0 + (x1 - x0) * i / n + 0.015, x0 + (x1 - x0) * (i + 1) / n - 0.015
                l = w.r.uniform(0.94, 1.08)
                hull(w.bm, [Vector((x, y + s * q * l, z - drop * q / deep * l + t)) for x in (a, b) for q in (0.0, deep) for t in (0, 0.09)])


def well():
    w = Work(1)
    with w.of("stone"):
        for k in range(2):
            for i in range(9):
                a = (i + 0.5 * k) / 9 * 6.283
                w.box((math.cos(a) * 0.86, math.sin(a) * 0.86, 0.22 + 0.42 * k), (0.40, 0.62, 0.46), a, 0.03, 0.4, 0.10)
    with w.of("dark"):
        w.turned((0, 0, 0.0), [(0, 0.62), (0.46, 0.62)])
    with w.of("wood"):
        for s in (-1, 1):
            w.rod((s * 0.98, 0, 0.1), (s * 0.92, 0, 2.20), 0.095)
        w.rod((-1.12, 0, 1.55), (1.25, 0, 1.55), 0.075)
        w.rod((1.25, 0, 1.55), (1.25, -0.30, 1.43), 0.05)
    with w.of("rope"):
        w.rod((-0.25, 0, 1.55), (0.25, 0, 1.55), 0.13)
        w.rod((0.08, -0.08, 1.5), (0.08, -0.14, 1.10), 0.035, sides=6)
    with w.of("old"):
        w.turned((0.08, -0.14, 0.80), [(0, 0.16), (0.32, 0.21)], 10)
    roof(w, -1.25, 1.25, 0, 2.52, 0.85, 0.62, 6)
    return w.bm


def barrels():
    w = Work(2)
    barrel(w, -0.42, 0.20)
    barrel(w, 0.38, 0.34, 0.9)
    barrel(w, 0.02, -0.40, 0.78, 0.31)
    return w.bm


def barrel_lies():
    w = Work(3)
    with w.of("wood"):
        w.line([(x, 0, 0.36) for x in (-0.48, -0.24, 0, 0.24, 0.48)], [0.28, 0.345, 0.36, 0.345, 0.28], 14)
    with w.of("iron"):
        for x in (-0.36, -0.15, 0.15, 0.36):
            w.rod((x - 0.03, 0, 0.36), (x + 0.03, 0, 0.36), 0.375 - 0.3 * x * x, sides=14)
    with w.of("wood"):
        w.rod((0.3, -0.38, 0.05), (0.62, -0.5, 0.05), 0.05)
    return w.bm


def crates():
    w = Work(4)
    crate(w, -0.45, 0.10, 0.86, 0.08)
    crate(w, 0.50, 0.18, 0.74, -0.2)
    crate(w, -0.34, 0.14, 0.60, 0.35, 0.88)
    sack(w, 0.10, -0.55, 0.85)
    return w.bm


def crate_open():
    w = Work(5)
    crate(w, 0, 0, 0.80, 0.12, 0, False)
    with w.of("rope"):
        w.ball((0, 0, 0.56), (0.36, 0.36, 0.16))
    with w.of("clay"):
        for x, y in ((-0.14, -0.08), (0.14, 0.06)):
            w.turned((x, y, 0.52), [(0, 0.07), (0.12, 0.15), (0.24, 0.13), (0.30, 0.07), (0.36, 0.09)], 10)
    with w.of("old"):
        w.box((0.62, -0.30, 0.06), (0.80, 0.72, 0.10), 0.5)
    return w.bm


def sacks():
    w = Work(6)
    sack(w, -0.34, 0.1, 1.05)
    sack(w, 0.34, 0.16, 0.95, "rope")
    sack(w, 0.04, -0.34, 0.80)
    return w.bm


def pots():
    w = Work(7)
    with w.of("clay"):
        for x, y, s in ((-0.38, 0.1, 1.15), (0.32, 0.24, 0.9), (0.05, -0.34, 0.66)):
            w.turned((x, y, 0), [(0, 0.16 * s), (0.20 * s, 0.33 * s), (0.44 * s, 0.34 * s), (0.66 * s, 0.17 * s), (0.72 * s, 0.15 * s), (0.82 * s, 0.22 * s)], 14)
    with w.of("canvas"):
        w.turned((-0.38, 0.1, 0.92), [(0, 0.24), (0.07, 0.10)], 10)
    return w.bm


def sherds():
    w = Work(8)
    with w.of("clay"):
        for i in range(7):
            a = w.r.uniform(0, 6.28)
            q = w.r.uniform(0.15, 0.62)
            w.box((math.cos(a) * q, math.sin(a) * q, 0.05), (0.26, 0.20, 0.07), a, 0.25, 0.9, 0.1)
        w.line([(-0.1, 0, 0.14), (0.14, 0.05, 0.14), (0.25, 0.07, 0.14)], [0.15, 0.17, 0.10], 10)
    return w.bm


def signpost():
    w = Work(9)
    with w.of("wood"):
        w.line([(0, 0, -0.1), (0.05, 0, 1.2), (-0.02, 0, 2.5)], [0.14, 0.11, 0.09])
    with w.of("old"):
        for z, s, l, t in ((2.15, 1, 1.15, 0.05), (1.72, -1, 1.0, -0.08), (1.32, 1, 0.8, 0.10)):
            p = [(-0.25, -0.16), (-0.25, 0.16), (l - 0.25, 0.16), (l, 0.0), (l - 0.25, -0.16)]
            hull(w.bm, [Vector((s * u, y, z + v + u * t)) for u, v in p for y in (-0.19, -0.11)])
    with w.of("stone"):
        for i in range(5):
            a = i * 1.257
            w.box((math.cos(a) * 0.28, math.sin(a) * 0.25, 0.10), (0.34, 0.28, 0.28), a, 0.1, 0.9, 0.16)
    return w.bm


def fence(seed, whole):
    w = Work(seed)
    with w.of("old"):
        for i, x in enumerate((-1.2, 0.0, 1.2)):
            l = 0 if whole or i else 0.35
            w.line([(x, 0, -0.1), (x + l * 0.5, -l, 0.95)], [0.10, 0.075])
        for z in (0.38, 0.74):
            if whole or z < 0.5:
                w.rod((-1.35, -0.07, z + w.r.uniform(-0.05, 0.05)), (1.35, -0.07, z + w.r.uniform(-0.05, 0.05)), 0.065)
            else:
                w.rod((-0.1, -0.07, z), (1.35, -0.05, z + 0.03), 0.065)
                w.rod((-1.5, -0.55, 0.08), (-0.25, -0.35, 0.10), 0.06)
    return w.bm


def handcart():
    w = Work(12)
    with w.of("wood"):
        for i in range(5):
            w.box((-0.64 + 0.32 * i, 0, 0.72), (0.30, 1.15, 0.09), 0)
        for s in (-1, 1):
            w.box((0, s * 0.58, 0.95), (1.62, 0.08, 0.36), 0)
            w.rod((0.7, s * 0.42, 0.70), (1.95, s * 0.36, 0.14), 0.055)
        w.box((-0.80, 0, 0.95), (0.08, 1.15, 0.36))
    wheel(w, (-0.1, -0.72, 0.52), 0.52)
    wheel(w, (-0.1, 0.72, 0.52), 0.52)
    with w.of("rope"):
        w.ball((-0.15, 0, 1.02), (0.58, 0.46, 0.34))
    with w.of("canvas"):
        w.ball((-0.45, -0.1, 1.15), (0.28, 0.30, 0.30))
    return w.bm


def wheel_lies():
    w = Work(13)
    wheel(w, (0, 0, 0.09), 0.60, True, (3, 4))
    return w.bm


def stump():
    w = Work(14)
    with w.of("old"):
        w.turned((0, 0, -0.1), [(0, 0.62), (0.25, 0.46), (0.62, 0.42)], 12)
        for i in range(6):
            a = i * 1.047 + 0.2
            w.line([(math.cos(a) * 0.3, math.sin(a) * 0.3, 0.22), (math.cos(a) * 0.75, math.sin(a) * 0.72, 0.06), (math.cos(a + 0.2) * 1.15, math.sin(a + 0.2) * 1.05, -0.08)], [0.20, 0.13, 0.05])
    with w.of("rope"):
        w.turned((0, 0, 0.50), [(0, 0.37), (0.05, 0.36)], 12)
    with w.of("wood"):
        w.rod((0.05, -0.02, 0.60), (0.62, -0.30, 1.15), 0.045)
    with w.of("iron"):
        hull(w.bm, [Vector(p) for p in ((-0.10, -0.06, 0.52), (-0.02, 0.06, 0.50), (0.18, -0.10, 0.84), (0.26, 0.02, 0.80), (0.00, -0.16, 0.72), (0.08, 0.10, 0.60))])
    return w.bm


def logs():
    w = Work(15)
    with w.of("old"):
        for z, n in ((0.20, 4), (0.53, 3), (0.86, 2)):
            for i in range(n):
                y = (i - (n - 1) / 2) * 0.39
                x = w.r.uniform(-0.12, 0.12)
                w.rod((-1.0 + x, y, z), (1.0 + x, y, z), 0.195, sides=9)
    with w.of("rope"):
        for z, n in ((0.20, 4), (0.53, 3), (0.86, 2)):
            for i in range(n):
                for s in (-1, 1):
                    w.rod((s * 1.0, (i - (n - 1) / 2) * 0.39, z), (s * 1.14, (i - (n - 1) / 2) * 0.39, z), 0.15, sides=9)
    with w.of("wood"):
        for x in (-0.6, 0.6):
            for s in (-1, 1):
                w.rod((x, s * 0.84, 0), (x, s * 0.84, 0.72), 0.055)
    return w.bm


def stall():
    """A trader's table under poles; its awning is `cloth_awning`."""
    w = Work(16)
    with w.of("wood"):
        for x in (-1.25, 1.25):
            for y, h in ((-0.75, 1.95), (0.75, 2.35)):
                w.rod((x, y, 0), (x, y, h), 0.07)
        w.rod((-1.3, 0.75, 2.32), (1.3, 0.75, 2.32), 0.05)
        w.rod((-1.3, -0.75, 1.92), (1.3, -0.75, 1.92), 0.05)
        for i in range(3):
            w.box((0, -0.30 + 0.28 * i, 0.84), (2.2, 0.26, 0.08))
        for x in (-0.9, 0.9):
            w.box((x, 0, 0.42), (0.12, 0.7, 0.8))
    with w.of("clay"):
        for x, s in ((-0.8, 0.5), (-0.45, 0.38)):
            w.turned((x, 0, 0.88), [(0, 0.16 * s), (0.24 * s, 0.34 * s), (0.5 * s, 0.30 * s), (0.7 * s, 0.16 * s), (0.8 * s, 0.22 * s)], 12)
    with w.of("moss"):
        for x, y in ((0.35, -0.2), (0.58, -0.05), (0.40, 0.12), (0.72, -0.22)):
            w.ball((x, y, 1.0), (0.14, 0.14, 0.13))
    with w.of("iron"):
        w.turned((0.95, 0.1, 0.88), [(0, 0.10), (0.05, 0.10), (0.06, 0.03), (0.34, 0.03), (0.36, 0.08)], 10)
    sack(w, 0.55, 0.62, 0.9)
    return w.bm


def awning():
    w = Work(17)
    n = 9
    for i in range(n):
        with w.of("teal" if i % 2 else "canvas"):
            a, b = -1.45 + 2.9 * i / n, -1.45 + 2.9 * (i + 1) / n
            hull(w.bm, [Vector((x, y, z + t)) for x in (a, b) for y, z in ((0.85, 2.42), (0.0, 2.10), (-0.95, 1.92)) for t in (0, 0.05)])
            hull(w.bm, [Vector(p) for x in (a, b) for p in ((x, -0.93, 1.96), (x, -0.99, 1.94))] + [Vector(((a + b) / 2, y, 1.62)) for y in (-0.96, -1.0)])
    return w.bm


def tent():
    w = Work(18)
    with w.of("canvas"):
        for s in (-1, 1):
            for i in range(4):
                y0, y1 = -1.1 + 0.6 * i, -1.1 + 0.6 * (i + 1)
                sag = 0.05 * (i % 2)
                hull(w.bm, [Vector((s * x, y, z + t)) for y in (y0, y1) for x, z in ((0.0, 1.62 - sag), (0.62, 0.78 - sag), (1.12, 0.0)) for t in (0, 0.06)][:12])
        hull(w.bm, [Vector(p) for p in ((-1.05, 1.28, 0), (1.05, 1.28, 0), (0, 1.25, 1.6), (0, 1.34, 1.6), (-1.05, 1.36, 0), (1.05, 1.36, 0))])
    with w.of("teal"):
        for s in (-1, 1):
            hull(w.bm, [Vector((s * x, y, z + t)) for y in (-1.16, -0.98) for x, z in ((0.0, 1.64), (0.62, 0.82), (1.14, 0.02)) for t in (0, 0.08)])
    with w.of("wood"):
        w.rod((0, -1.25, 0), (0, -1.16, 1.85), 0.055)
        w.rod((0, 1.3, 1.5), (0, 1.32, 1.85), 0.05)
    with w.of("rope"):
        for s in (-1, 1):
            w.rod((0, -1.16, 1.68), (s * 0.55, -2.0, 0.02), 0.025, sides=5)
        w.box((0.05, -0.55, 0.08), (0.8, 1.3, 0.14), 0.05, 0, 0.3, 0.1)
    return w.bm


def net():
    """Hung to dry over poles, floats along its edge."""
    w = Work(19)
    with w.of("wood"):
        for x in (-1.3, 0.0, 1.3):
            w.rod((x, 0.05, 0), (x + 0.05, 0, 1.75 + 0.1 * (x == 0)), 0.07)
        w.rod((-1.45, 0, 1.62), (1.5, 0, 1.66), 0.05)
    with w.of("rope"):
        z = lambda x: 1.62 - 0.14 * abs(math.sin((x + 1.3) * 2.4))
        for i in range(10):
            x = -1.25 + 2.5 * i / 9
            w.line([(x, -0.03, z(x)), (x * 1.03, -0.16, 0.95), (x * 1.06, -0.34, 0.25)], 0.030, 5)
        for k in range(5):
            q = k / 4
            w.line([(-1.25 * (1 + 0.06 * q) + 2.5 * (1 + 0.06 * q) * j / 5, -0.03 - 0.31 * q, z(-1.25 + 0.5 * j) * (1 - q) + 0.25 * q - 0.05 * (j % 2)) for j in range(6)], 0.030, 5)
    with w.of("clay"):
        for i in range(6):
            w.ball((-1.3 + 0.52 * i, -0.36, 0.20), (0.10, 0.10, 0.10))
    return w.bm


def traps():
    """Baskets for eels, and oars against them."""
    w = Work(20)
    for x, y, s in ((-0.45, 0.1, 1.0), (0.30, 0.25, 0.85)):
        with w.of("rope"):
            w.turned((x, y, 0), [(0, 0.34 * s), (0.35 * s, 0.36 * s), (0.70 * s, 0.22 * s), (0.84 * s, 0.24 * s)], 12)
        with w.of("wood"):
            for z, q in ((0.08, 0.36), (0.36, 0.38), (0.64, 0.27)):
                w.turned((x, y, z * s), [(0, q * s), (0.05, q * s)], 12)
    with w.of("old"):
        for x in (0.75, 0.95):
            w.rod((x, -0.35, 0.05), (x - 0.35, 0.45, 2.0), 0.04, sides=6)
            hull(w.bm, [Vector((x + a, -0.35 + b, z)) for a in (-0.10, 0.10) for b, z in ((0, 0.0), (0.05, 0.03), (0.18, 0.5))])
    return w.bm


def campfire():
    """Embers in a ring of stones, a pot over it. The flame is painted/lit/wick."""
    w = Work(21)
    with w.of("stone"):
        for i in range(8):
            a = i * 0.785
            w.box((math.cos(a) * 0.52, math.sin(a) * 0.48, 0.10), (0.34, 0.26, 0.26), a, 0.1, 0.9, 0.16)
    with w.of("dark"):
        w.turned((0, 0, 0), [(0, 0.45), (0.08, 0.3)], 10)
        for i in range(4):
            a = i * 1.57 + 0.4
            w.rod((math.cos(a) * 0.40, math.sin(a) * 0.40, 0.08), (math.cos(a) * 0.05, math.sin(a) * 0.05, 0.30), 0.055)
    with w.of("wood"):
        for i in range(3):
            a = i * 2.094 + 0.5
            w.rod((math.cos(a) * 0.75, math.sin(a) * 0.70, 0), (-math.cos(a) * 0.06, -math.sin(a) * 0.06, 1.55), 0.04, sides=6)
    with w.of("iron"):
        w.rod((0, 0, 1.45), (0, 0, 0.95), 0.02, sides=5)
        w.turned((0, 0, 0.60), [(0, 0.14), (0.10, 0.25), (0.26, 0.26), (0.34, 0.20), (0.37, 0.24)], 12)
    return w.bm


def bench():
    """A log to sit on, a bedroll, a pack."""
    w = Work(22)
    with w.of("old"):
        w.rod((-0.85, 0.1, 0.20), (0.75, 0.0, 0.20), 0.20, sides=9)
    with w.of("teal"):
        w.rod((-0.35, -0.55, 0.16), (0.45, -0.60, 0.16), 0.16, sides=12)
    with w.of("rope"):
        for x in (-0.18, 0.28):
            w.rod((x - 0.03, -0.57, 0.16), (x + 0.03, -0.57, 0.16), 0.175, sides=12)
    with w.of("canvas"):
        w.ball((0.95, -0.35, 0.26), (0.27, 0.22, 0.30))
    return w.bm


def hives():
    w = Work(23)
    with w.of("wood"):
        w.box((0, 0, 0.46), (1.9, 0.62, 0.09))
        for x in (-0.8, 0.8):
            w.box((x, 0, 0.22), (0.12, 0.5, 0.44))
    for x, s in ((-0.52, 1.0), (0.42, 0.85)):
        with w.of("rope"):
            for i in range(5):
                q = (0.34, 0.35, 0.31, 0.23, 0.11)[i] * s
                w.turned((x, 0, 0.50 + 0.14 * i * s), [(0, q * 0.95), (0.07 * s, q), (0.15 * s, q * 0.93)], 12)
        with w.of("dark"):
            w.ball((x, -0.32 * s, 0.60), (0.09, 0.06, 0.08))
    return w.bm


def hay():
    w = Work(24)
    with w.of("rope"):
        w.turned((0, 0, 0), [(0, 0.85), (0.5, 0.95), (1.0, 0.72), (1.45, 0.34), (1.70, 0.08)], 14)
    with w.of("wood"):
        w.rod((0, 0, 1.4), (0, 0, 2.0), 0.05)
        w.rod((0.95, -0.5, 0.05), (0.50, -0.35, 1.5), 0.04, sides=6)
        for s in (-0.12, 0, 0.12):
            w.rod((0.47 + s, -0.34, 1.45), (0.42 + s * 1.2, -0.32, 1.85), 0.025, sides=5)
    return w.bm


def scarecrow():
    w = Work(25)
    with w.of("wood"):
        w.rod((0, 0, -0.1), (0.03, 0, 1.75), 0.06)
        w.rod((-0.85, 0, 1.38), (0.85, 0, 1.32), 0.05)
    with w.of("teal"):
        hull(w.bm, [Vector(p) for p in ((-0.34, -0.14, 1.45), (0.34, -0.14, 1.45), (-0.34, 0.14, 1.45), (0.34, 0.14, 1.45), (-0.42, -0.2, 0.62), (0.40, -0.2, 0.55), (-0.38, 0.2, 0.6), (0.40, 0.2, 0.62))])
        for s in (-1, 1):
            w.rod((s * 0.25, 0, 1.36), (s * 0.74, -0.02, 1.34), 0.12, 0.15)
    with w.of("canvas"):
        w.ball((0.02, -0.02, 1.72), (0.22, 0.20, 0.24))
    with w.of("rope"):
        w.turned((0.02, 0, 1.86), [(0, 0.40), (0.05, 0.38), (0.08, 0.20), (0.30, 0.13), (0.42, 0.03)], 12)
    return w.bm


def line():
    """Posts for a cloth line; the cloth is `cloth_line`."""
    w = Work(26)
    with w.of("wood"):
        for s in (-1, 1):
            w.rod((s * 1.6, 0, -0.1), (s * 1.62, 0, 1.9), 0.065)
            w.rod((s * 1.6 - 0.25, 0, 1.78), (s * 1.6 + 0.25, 0, 1.78), 0.045)
    with w.of("rope"):
        w.line([(-1.6, 0, 1.80), (-0.8, 0, 1.70), (0, 0, 1.66), (0.8, 0, 1.70), (1.6, 0, 1.80)], 0.025, 5)
    return w.bm


def washing():
    w = Work(27)
    for x, l, h, m in ((-1.0, 0.62, 0.95, "canvas"), (-0.18, 0.72, 0.72, "teal"), (0.68, 0.58, 1.05, "canvas")):
        with w.of(m):
            n = 4
            for i in range(n):
                a, b = x - l / 2 + l * i / n, x - l / 2 + l * (i + 1) / n
                hull(w.bm, [Vector((q, y + (0.05 if i % 2 else -0.05) * (z < 1.6), z)) for q in (a, b) for y in (-0.03, 0.03) for z in (1.72, 1.66 - h + 0.04 * (i % 2))])
    return w.bm


def banner():
    """A pole with the wheel of the old road's builders worked in iron; its cloth is `cloth_banner`."""
    w = Work(28)
    with w.of("wood"):
        w.rod((0, 0, -0.1), (0, 0, 3.0), 0.075)
        w.rod((-0.55, 0, 2.62), (0.55, 0, 2.62), 0.05)
    with w.of("iron"):
        w.ring((0, 0, 3.22), 0.20, 0.035, False, 10)
        w.rod((0, 0, 2.98), (0, 0, 3.10), 0.09)
    with w.of("stone"):
        for i in range(5):
            a = i * 1.257
            w.box((math.cos(a) * 0.25, math.sin(a) * 0.22, 0.10), (0.34, 0.28, 0.30), a, 0.1, 0.9, 0.16)
    return w.bm


def banner_cloth():
    w = Work(29)
    with w.of("teal"):
        for i in range(4):
            a, b = -0.48 + 0.24 * i, -0.24 + 0.24 * i
            z = 1.10 + 0.22 * (i in (0, 3)) + 0.1 * (i == 2)
            hull(w.bm, [Vector((x, -0.07 + y + (0.04 if i % 2 else -0.02) * (q < 2), q)) for x in (a, b) for y in (-0.025, 0.025) for q in (2.60, z)])
    with w.of("canvas"):
        w.ring((0, -0.14, 2.02), 0.24, 0.035, False, 10)
        w.ball((0, -0.14, 2.02), (0.08, 0.04, 0.08))
    return w.bm


def planks():
    w = Work(30)
    with w.of("old"):
        for i in range(5):
            w.box((w.r.uniform(-0.2, 0.2), -0.6 + 0.3 * i, 0.06 + 0.07 * (i % 2)), (w.r.uniform(1.4, 2.1), 0.26, 0.09), w.r.gauss(0, 0.14), 0.02)
    return w.bm


def bench_work():
    """A carpenter's: a table with a vice, a saw, shavings; tools on a rack behind."""
    w = Work(31)
    with w.of("wood"):
        for i in range(3):
            w.box((0, -0.25 + 0.25 * i, 0.86), (2.0, 0.24, 0.12))
        for x in (-0.85, 0.85):
            w.box((x, 0, 0.42), (0.16, 0.62, 0.84))
        for x in (-1.0, 1.0):
            w.rod((x, 0.62, 0), (x, 0.62, 1.95), 0.06)
        for z in (1.35, 1.85):
            w.box((0, 0.62, z), (2.1, 0.08, 0.14))
        w.rod((0.05, 0.54, 1.85), (0.05, 0.54, 1.20), 0.035, sides=6)
    with w.of("iron"):
        w.box((-0.72, -0.28, 1.0), (0.22, 0.32, 0.22))
        hull(w.bm, [Vector((x, y, z)) for y in (0.50, 0.54) for x, z in ((-0.75, 1.80), (-0.20, 1.72), (-0.22, 1.60), (-0.75, 1.48))])
        w.box((0.05, 0.52, 1.20), (0.34, 0.14, 0.18))
        w.rod((0.55, 0.54, 1.82), (0.62, 0.54, 1.25), 0.04, sides=6)
    with w.of("rope"):
        for i in range(6):
            w.box((w.r.uniform(-0.8, 0.9), w.r.uniform(-0.8, -0.3), 0.04), (0.2, 0.16, 0.06), w.r.uniform(0, 3), 0.2, 0.8, 0.1)
    return w.bm


def hand():
    """Of a builder of stone, out of the ground."""
    w = Work(32)
    with w.of("stone"):
        w.box((0, 0.1, 0.45), (1.25, 0.95, 1.1), 0.1, 0.05, 0.5, 0.10)
        w.box((0, 0.05, 1.30), (1.45, 0.72, 0.95), 0.05, 0.03, 0.4, 0.10)
        for i, (x, h, b) in enumerate(((-0.54, 0.75, 0.10), (-0.18, 0.95, 0.0), (0.19, 0.60, 0.05), (0.54, 0.72, -0.05))):
            w.box((x, -0.02 - b, 1.95), (0.32, 0.40, 0.55), 0, 0.03, 0.3, 0.08)
            if i != 2:
                w.box((x + 0.02, -0.16 - b, 1.90 + h * 0.62), (0.28, 0.36, h * 0.55), 0, 0.10, 0.3, 0.08)
        w.box((0.92, -0.10, 1.25), (0.36, 0.42, 0.62), 0.1, 0.05, 0.3, 0.08)
        w.box((1.02, -0.22, 1.72), (0.30, 0.36, 0.45), 0.1, 0.08, 0.3, 0.08)
        for i in range(4):
            a = i * 1.6 + 0.5
            w.box((math.cos(a) * 1.0, math.sin(a) * 0.85, 0.12), (0.5, 0.4, 0.36), a, 0.2, 0.9, 0.16)
    return w.bm


def legs():
    """What is left standing of a statue: a plinth, two legs, a broken spear."""
    w = Work(33)
    with w.of("stone"):
        w.box((0, 0, 0.30), (2.2, 1.7, 0.62), 0, 0.01, 0.3, 0.05)
        w.box((0, 0, 0.76), (1.8, 1.35, 0.34), 0, 0.01, 0.3, 0.05)
        for s in (-1, 1):
            w.box((s * 0.42, -0.18, 1.06), (0.52, 0.85, 0.34), s * 0.1, 0.02, 0.3, 0.08)
            w.box((s * 0.42, 0.05, 1.65), (0.48, 0.52, 1.0), s * 0.05, 0.03, 0.3, 0.08)
            w.box((s * 0.40, 0.05, 2.25 - 0.1 * s), (0.56, 0.60, 0.6 + 0.25 * s), 0, 0.06, 0.8, 0.14)
        w.box((1.7, -0.5, 0.25), (0.8, 0.6, 0.55), 0.6, 0.25, 0.9, 0.15)
        w.ring((0, -0.90, 0.32), 0.18, 0.035, False, 10)
    with w.of("iron"):
        w.rod((-0.92, -0.25, 0.9), (-0.98, -0.25, 3.0), 0.06, sides=7)
    return w.bm


def torso():
    """And the rest of it, lying: breast, one arm, the head with its crown of leaves, half sunk."""
    w = Work(34)
    with w.of("stone"):
        w.box((0, 0.1, 0.55), (1.75, 1.2, 1.15), 0.15, 0.12, 0.4, 0.09)
        w.box((0.98, 0.25, 0.60), (0.62, 0.8, 0.75), 0.2, 0.1, 0.4, 0.09)
        w.box((1.35, -0.45, 0.35), (0.48, 1.0, 0.46), 0.5, 0.05, 0.3, 0.09)
        w.box((-1.75, -0.35, 0.50), (0.98, 0.92, 1.05), -0.35, 0.10, 0.3, 0.07)
        for s in (-1, 1):
            w.box((-1.90 + 0.24 * s, -0.84 - 0.08 * s, 0.66), (0.30, 0.16, 0.12), -0.35, 0, 0.2, 0.05)
        w.box((-1.92, -0.90, 0.42), (0.16, 0.22, 0.36), -0.35, 0, 0.2, 0.05)
        for i in range(5):
            a = -0.35 + (i - 2) * 0.28
            x, y = -1.72 + (i - 2) * 0.22, -0.36 - (i - 2) * 0.08
            hull(w.bm, [Vector((x + u, y + v, z)) for u, v, z in ((-0.14, -0.3, 0.95), (0.14, -0.3, 0.95), (-0.14, -0.1, 0.95), (0.14, -0.1, 0.95), (0, -0.32, 1.48 - 0.08 * abs(i - 2)))])
        w.box((-0.9, 0.9, 0.16), (0.6, 0.5, 0.42), 1.0, 0.2, 0.9, 0.15)
    return w.bm


def drums():
    w = Work(35)
    with w.of("stone"):
        w.turned((-0.7, 0.3, 0), [(0, 0.60), (0.1, 0.56), (0.95, 0.54), (1.02, 0.50)], 14)
        w.turned((-0.72, 0.28, 1.02), [(0, 0.52), (0.55, 0.50), (0.72, 0.30)], 12)
        w.line([(0.25, -0.35, 0.52), (1.25, -0.10, 0.50)], [0.53, 0.52], 14)
        w.box((0.9, 0.85, 0.2), (0.6, 0.5, 0.45), 0.5, 0.2, 0.9, 0.15)
    return w.bm


def milestone():
    w = Work(36)
    with w.of("stone"):
        hull(w.bm, [Vector((x * k, y * k, z)) for z, k in ((0, 1.0), (1.35, 0.82)) for x in (-0.40, 0.40) for y in (-0.24, 0.24)] + [Vector((0, y, 1.68)) for y in (-0.18, 0.18)])
        w.ring((0, -0.23, 1.02), 0.20, 0.035, False, 10)
        for i in range(8):
            a = i * 0.785
            w.rod((math.cos(a) * 0.05, -0.235, 1.02 + math.sin(a) * 0.05), (math.cos(a) * 0.16, -0.235, 1.02 + math.sin(a) * 0.16), 0.022, sides=5)
        w.box((0, 0, 0.08), (1.1, 0.75, 0.24), 0.05, 0.02, 0.4, 0.08)
    return w.bm


def sleeper_shell():
    """A moor turtle as large as a house, asleep so long that a wall was built on it."""
    w = Work(37)
    with w.of("skin"):
        w.ball((0, 0.2, 0.55), (2.5, 2.0, 0.75))
        w.ball((-2.55, -0.85, 0.42), (0.62, 0.52, 0.46), 0.4)  # the head, on the ground
        w.ball((-3.0, -1.02, 0.30), (0.36, 0.36, 0.28), 0.4)
        w.line([(-1.7, -0.4, 0.6), (-2.4, -0.8, 0.45)], [0.5, 0.42], 12)
        for x, y, a in ((-1.55, -1.45, 0.7), (1.55, -1.40, -0.5), (2.0, 1.4, 0.4)):
            w.ball((x, y, 0.28), (0.72, 0.50, 0.34), a)
            for i in (-1, 0, 1):
                w.ball((x - 0.50 * math.cos(a) + 0.16 * i, y - 0.45 + 0.05 * abs(i), 0.13), (0.13, 0.18, 0.13))
        w.line([(2.3, 0.2, 0.4), (2.9, -0.1, 0.2), (3.25, -0.45, 0.10)], [0.30, 0.18, 0.05])
    with w.of("dark"):
        hull(w.bm, [Vector(p) for p in ((-2.72, -1.32, 0.52), (-2.44, -1.36, 0.50), (-2.70, -1.30, 0.47), (-2.46, -1.33, 0.45), (-2.58, -1.0, 0.5))])
    with w.of("shell"):
        for k, (n, q, z, s) in enumerate(((11, 1.0, 0.78, 0.98), (7, 0.66, 1.38, 1.0), (3, 0.26, 1.78, 0.95))):
            for i in range(n):
                a = (i + 0.5 * k) / n * 6.283
                x, y = math.cos(a) * 2.35 * q, 0.2 + math.sin(a) * 1.9 * q
                out = Vector((math.cos(a) * 0.5 * (1 + (k < 1)), math.sin(a) * 0.5 * (1 + (k < 1)), 1.1 if k else 0.7)).normalized()
                side = Vector((-math.sin(a), math.cos(a), 0))
                up = out.cross(side)
                pts = []
                for j in range(6):
                    b = j * 1.047 + 0.52
                    for h, l in ((-0.45, 0.70), (0.02, 0.66), (0.20, 0.42)):
                        pts.append(Vector((x, y, z)) + side * math.cos(b) * l * s + up * math.sin(b) * l * s * 0.92 + out * h)
                hull(w.bm, pts)
    return w.bm


def lamp_post():
    """Iron, with a shade; its flame is painted/lit/wick at 2.33."""
    w = Work(38)
    with w.of("iron"):
        w.line([(0, 0, 0), (0, 0, 2.25)], [0.075, 0.055])
        w.turned((0, 0, 0.0), [(0, 0.22), (0.14, 0.18), (0.22, 0.09)], 10)
        w.turned((0, 0, 2.20), [(0, 0.06), (0.06, 0.24), (0.12, 0.24)], 10)
        w.turned((0, 0, 2.74), [(0, 0.17), (0.05, 0.16), (0.16, 0.07), (0.30, 0.03)], 10)
        for i in range(4):
            a = i * 1.571 + 0.78
            w.rod((math.cos(a) * 0.21, math.sin(a) * 0.21, 2.30), (math.cos(a) * 0.23, math.sin(a) * 0.23, 2.78), 0.028, sides=5)
    with w.of("stone"):
        w.box((0, 0, 0.06), (0.62, 0.62, 0.26), 0.2, 0, 0.3, 0.08)
    return w.bm


def jetty():
    """Out over the water to the camera; its deck 0.5 over the shore's level."""
    w = Work(39)
    with w.of("old"):
        for i in range(10):
            w.box((w.r.uniform(-0.05, 0.05), 1.7 - 0.36 * i, 0.10), (1.45 + w.r.uniform(-0.15, 0.1), 0.32, 0.10), w.r.gauss(0, 0.04), 0.01)
    with w.of("wood"):
        for y in (1.5, 0.2, -1.2):
            for s in (-1, 1):
                w.rod((s * 0.72, y, -1.2), (s * 0.72, y, 0.42 + 0.3 * (y < -1)), 0.09)
    with w.of("rope"):
        w.turned((0.72, -1.2, 0.45), [(0, 0.12), (0.10, 0.12)], 8)
        w.ring((-0.35, 0.9, 0.18), 0.22, 0.045, True, 10)
    return w.bm


# --- low_*: one steps over them, so they may lie where one walks (none over 0.35)

def low_face():
    """A builder's face in the grass."""
    w = Work(50)
    with w.of("stone"):
        w.ball((0, 0, 0.0), (0.98, 1.22, 0.24))
        for s in (-1, 1):
            w.box((s * 0.40, 0.34, 0.20), (0.62, 0.20, 0.14), s * -0.12)
            w.box((s * 0.40, 0.14, 0.21), (0.40, 0.14, 0.07), 0)
            w.box((s * 0.55, -0.34, 0.16), (0.40, 0.50, 0.14), s * 0.2)
        hull(w.bm, [Vector(p) for p in ((-0.10, 0.34, 0.24), (0.10, 0.34, 0.24), (-0.20, -0.22, 0.22), (0.20, -0.22, 0.22), (0, -0.20, 0.34), (0, 0.3, 0.29))])
        w.box((0, -0.52, 0.20), (0.62, 0.13, 0.10))
        for i in range(5):
            a = math.pi / 2 + (i - 2) * 0.36
            hull(w.bm, [Vector((math.cos(a) * q + math.cos(a + 1.57) * k, math.sin(a) * q * 1.15 + math.sin(a + 1.57) * k, z)) for q, k in ((0.85, -0.19), (0.85, 0.19), (1.1, -0.15), (1.1, 0.15), (1.5, 0)) for z in (0.0, 0.17)])
    return w.bm


def low_column():
    """Sunk to its upper side, in three pieces."""
    w = Work(51)
    with w.of("stone"):
        for x, y, l, a in ((-1.35, 0.1, 1.1, 0.05), (0.05, 0.0, 1.3, -0.08), (1.60, 0.28, 0.9, 0.35)):
            d = Vector((math.cos(a), math.sin(a), 0))
            n = Vector((-d.y, d.x, 0))
            hull(w.bm, [Vector((x, y, 0)) + d * u * l / 2 + n * math.cos(k) * 0.56 + Vector((0, 0, max(-0.1, math.sin(k) * 0.56 - 0.24))) for u in (-1, 1) for k in [i * 0.314 for i in range(11)]])
        for i in range(4):
            w.box((w.r.uniform(-1.8, 2.0), w.r.uniform(-0.9, -0.6), 0.06), (0.32, 0.26, 0.18), w.r.uniform(0, 3), 0.2, 0.9, 0.15)
    return w.bm


def low_picnic():
    """A blanket, a loaf, a jug, a lute nobody came back for."""
    w = Work(52)
    for i in range(5):
        with w.of("teal" if i % 2 else "canvas"):
            w.box((-0.88 + 0.44 * i, 0, 0.03), (0.45, 1.5, 0.06), 0, 0, 0, 0.01)
    with w.of("clay"):
        w.line([(-0.5, 0.25, 0.14), (-0.25, 0.28, 0.16), (-0.05, 0.30, 0.13)], [0.13, 0.14, 0.05], 10)
    with w.of("rope"):
        w.ball((-0.45, -0.28, 0.12), (0.22, 0.14, 0.11), 0.4)
    with w.of("wood"):
        w.ball((0.45, -0.12, 0.13), (0.30, 0.23, 0.13), 0.5)
        w.line([(0.55, -0.06, 0.18), (1.15, 0.27, 0.16)], 0.045, 6)
        w.box((1.22, 0.31, 0.16), (0.18, 0.14, 0.07), 0.5)
    return w.bm


def low_rope():
    w = Work(53)
    with w.of("rope"):
        for z, q in ((0.06, 0.46), (0.15, 0.40), (0.06, 0.27)):
            w.ring((0, 0, z), q, 0.065, True, 16)
        w.line([(0.44, 0.1, 0.06), (0.85, -0.15, 0.05), (1.15, 0.15, 0.05), (1.55, 0.0, 0.05)], 0.055, 6)
    with w.of("iron"):
        w.rod((-0.75, -0.55, 0.06), (-0.05, -0.75, 0.06), 0.045)
        w.line([(-0.95, -0.30, 0.06), (-0.80, -0.53, 0.07), (-0.90, -0.80, 0.06)], [0.03, 0.07, 0.03], 6)
    return w.bm


def low_tools():
    """A spade, a pick, a sieve: somebody was digging here."""
    w = Work(54)
    with w.of("wood"):
        w.rod((-0.9, 0.15, 0.07), (0.35, 0.35, 0.07), 0.045)
        w.rod((-0.6, -0.55, 0.07), (0.55, -0.20, 0.10), 0.045)
        w.ring((0.95, 0.25, 0.08), 0.36, 0.07, True, 14)
    with w.of("iron"):
        hull(w.bm, [Vector((-0.9 + a, 0.14 + b, z)) for a, b in ((0, -0.16), (0, 0.18), (-0.36, -0.15), (-0.42, 0.10), (-0.52, -0.04)) for z in (0.04, 0.09)])
        w.line([(0.48, -0.62, 0.05), (0.60, -0.20, 0.13), (0.52, 0.16, 0.05)], [0.02, 0.07, 0.02], 7)
    with w.of("rope"):
        w.turned((0.95, 0.25, 0.03), [(0, 0.33), (0.04, 0.33)], 12)
    with w.of("dark"):
        w.ball((0.0, 0.85, 0.0), (0.72, 0.36, 0.20))
        w.ball((-0.5, 0.95, 0.0), (0.35, 0.28, 0.14))
    return w.bm


def low_roots():
    w = Work(55)
    with w.of("old"):
        for i in range(8):
            a, l = i * 0.785 + w.r.uniform(-0.3, 0.3), w.r.uniform(1.1, 2.0)
            p = [Vector((0, 0, 0.10))]
            for k in range(1, 6):
                a += w.r.uniform(-0.4, 0.4)
                p.append(p[-1] + Vector((math.cos(a) * l / 5, math.sin(a) * l / 5, (0.05, 0.02, -0.03, -0.05, -0.08)[k - 1])))
            w.line(p, [0.19, 0.16, 0.13, 0.10, 0.07, 0.03])
        w.turned((0, 0, 0), [(0, 0.5), (0.22, 0.40), (0.30, 0.34)], 11)
    with w.of("rope"):
        w.turned((0, 0, 0.26), [(0, 0.33), (0.06, 0.31)], 11)
    return w.bm


def low_cloth():
    """A banner that fell, with its pole."""
    w = Work(56)
    with w.of("wood"):
        w.rod((-1.5, 0.35, 0.06), (1.3, 0.55, 0.06), 0.055)
    with w.of("teal"):
        for i in range(5):
            z = 0.05 + 0.06 * (i % 2)
            hull(w.bm, [Vector((-0.9 + 0.3 * (i + u) + 0.12 * v * (i % 2), 0.45 - v * (1.1 + 0.22 * (i % 3)), z + t)) for u in (0, 1.05) for v in (0, 1) for t in (0, 0.05)])
    with w.of("canvas"):
        w.ring((-0.15, -0.12, 0.17), 0.24, 0.035, True, 12)
    return w.bm


LOWS = [("low_face", low_face, 520), ("low_column", low_column, 360), ("low_picnic", low_picnic, 420), ("low_rope", low_rope, 420), ("low_tools", low_tools, 420), ("low_roots", low_roots, 480), ("low_cloth", low_cloth, 220)]
ALL = [("well", well, 900), ("barrels", barrels, 700), ("barrel_lies", barrel_lies, 340), ("crates", crates, 700), ("crate_open", crate_open, 560), ("sacks", sacks, 420), ("pots", pots, 460), ("sherds", sherds, 200),
       ("signpost", signpost, 380), ("fence_a", lambda: fence(10, True), 260), ("fence_b", lambda: fence(11, False), 240), ("handcart", handcart, 1000), ("wheel_lies", wheel_lies, 320), ("stump", stump, 460), ("logs", logs, 560),
       ("stall", stall, 900), ("cloth_awning", awning, 420), ("tent", tent, 560), ("net", net, 1100), ("traps", traps, 520), ("campfire", campfire, 620), ("bench", bench, 340), ("hives", hives, 560), ("hay", hay, 320),
       ("scarecrow", scarecrow, 480), ("line", line, 240), ("cloth_line", washing, 200), ("banner", banner, 380), ("cloth_banner", banner_cloth, 240), ("planks", planks, 200), ("workbench", bench_work, 620),
       ("hand", hand, 800), ("legs", legs, 760), ("torso", torso, 900), ("drums", drums, 520), ("milestone", milestone, 420), ("turtle", sleeper_shell, 2400), ("lamp_post", lamp_post, 460), ("jetty", jetty, 520)]


def sizes(path, made):
    """Of each: [x0, y0, x1, y1, height], its y towards the south, as the map has it."""
    out = {}
    for name, bm in made:
        v = [q.co for q in bm.verts]
        out[name] = [round(float(q), 2) for q in (min(p.x for p in v), -max(p.y for p in v), max(p.x for p in v), -min(p.y for p in v), max(p.z for p in v))]
    json.dump(out, open(path, "w"), indent=0)


def bake(set_name, all_, made_of, size=2048):
    brush.HIGH, brush.EVEN, sculpt.SOFT = [], True, 1
    made = [(n, f(), t) for n, f, t in all_]
    sizes(os.path.join(os.path.dirname(os.path.abspath(__file__)), set_name + ".json"), [(n, b) for n, b, _ in made])
    sculpt.bake(set_name, [(n, b, t, plain, 0.045 if n in ("turtle", "hand", "legs", "torso", "drums", "low_face", "low_column") else 0.024, True) for n, b, t in made], list(made_of.values()), size, 8, 0.06)


if __name__ == "__main__":
    sculpt.begin()
    bake("props", ALL + LOWS, MADE_OF)
