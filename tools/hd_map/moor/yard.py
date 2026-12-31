"""Small built things of the moor, wood and iron: python3.13 tools/hd_map/moor/yard.py. Lamps shine where their glass is."""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import kit
from kit import Piece, bake

kit.target("moor")
kit.MATERIALS.update({
    "wood": ("#5a5046", "#3f3a33", 0.0, 0.85, "#9a8f7c", 0.7, 0.0, 0.9, 0),
    "stone": ("#5d6064", "#4a4d50", 0.0, 0.88, "#a7a99f", 0.7, 0.0, 0.9, 0),
    "iron": ("#3a3f45", "#2a2e33", 0.6, 0.55, "#8b949a", 0.8, 0.5, 0.8, 0),
    "bone": ("#8d8468", "#6f6750", 0.0, 0.9, "#b8ad8c", 0.6, 0.0, 0.9, 0),  # rope, sacking
    "amber": ("#ffb866", "#ff9a3c", 0.0, 0.4, "#ffe2b0", 0.4, 0.0, 0.0, 1),
})


def lamp(p, x, y, z):
    """Hangs with its ring at z."""
    p.lathe([(0.02, 0), (0.05, -0.05), (0.15, -0.13), (0.17, -0.17)], (x, y, z), "iron", 6)
    p.lathe([(0.115, -0.44), (0.125, -0.17)], (x, y, z), "amber", 6)
    for i in range(6):
        a = i * 1.0472
        p.rod((x + math.cos(a) * 0.13, y + math.sin(a) * 0.13, z - 0.46), (x + math.cos(a) * 0.145, y + math.sin(a) * 0.145, z - 0.16), 0.014, "iron", 4)
    p.lathe([(0.0, -0.54), (0.07, -0.50), (0.15, -0.46), (0.15, -0.43)], (x, y, z), "iron", 6)


def lantern():
    p = Piece("lantern")
    p.box((0.5, 0.5, 0.22), (0, 0, -0.05), "stone", (0, 0, 8), 0.05)
    p.rod((0, 0, 0.1), (0.06, 0, 1.3), 0.075, "wood", 7, 0.065)
    p.rod((0.06, 0, 1.25), (0.0, 0, 2.55), 0.066, "wood", 7, 0.05)
    p.rod((-0.12, 0, 2.38), (0.78, 0, 2.46), 0.042, "wood", 6)
    p.rod((0.01, 0, 1.95), (0.45, 0, 2.40), 0.032, "wood", 6)
    for z in (0.95, 2.30):
        p.lathe([(0.085, 0), (0.085, 0.07)], (0.03, 0, z), "iron", 8)
    p.rod((0.68, 0, 2.45), (0.68, 0, 2.27), 0.012, "iron", 4)
    lamp(p, 0.68, 0, 2.28)
    return p


def lantern_low():  # set down on a stone
    p = Piece("lantern_low")
    p.box((0.6, 0.5, 0.3), (0, 0, -0.06), "stone", (3, -2, 20), 0.06)
    lamp(p, 0, 0, 0.78)
    p.pipe([(-0.12, 0, 0.62), (-0.10, 0, 0.88), (0.10, 0, 0.88), (0.12, 0, 0.62)], 0.012, "iron", 5, False)
    return p


def planks():  # two metres of a walk over wet ground; its top is at 0.10
    p, r = Piece("planks"), random.Random(4)
    for y in (-0.52, 0.52):
        p.rod((-1.05, y, -0.02), (1.05, y + 0.02, -0.02), 0.07, "wood", 6)
    for i in range(7):
        x = -0.86 + i * 0.287
        if i == 4:
            p.box((0.24, 0.8, 0.05), (x, -0.32, 0.04), "wood", (0, 2, 3), 0.012)
            continue
        p.box((0.25, 1.5 + r.uniform(-0.14, 0.14), 0.055), (x, r.uniform(-0.05, 0.05), 0.04), "wood", (0, r.uniform(-2, 2), r.uniform(-3, 3)), 0.014)
    return p


def pier():  # posts of a landing stage, three metres into the water, its boards at 0.10
    p, r = Piece("stage"), random.Random(5)
    for x in (-1.35, 0.0, 1.35):
        for y in (-0.8, 0.8):
            p.rod((x, y, -2.2), (x + r.uniform(-0.06, 0.06), y, 0.45 + r.uniform(0, 0.3)), 0.085, "wood", 7)
            p.lathe([(0.10, 0), (0.10, 0.12)], (x, y, 0.16), "bone", 8)
        p.rod((x, -0.95, -0.05), (x, 0.95, -0.05), 0.06, "wood", 6)
    for i in range(11):
        p.box((0.255, 1.55 + r.uniform(-0.1, 0.1), 0.055), (-1.43 + i * 0.286, r.uniform(-0.04, 0.04), 0.04), "wood", (0, r.uniform(-2, 2), r.uniform(-2, 2)), 0.014)
    return p


def boat():
    p = Piece("boat")
    n = 9
    ribs = []
    for i in range(n):
        u = i / (n - 1) * 2 - 1
        w = 0.62 * (1 - abs(u) ** 2.6) + 0.03
        ribs.append((u * 1.75, w, 0.42 + 0.22 * abs(u) ** 2))
    for s in (-1, 1):
        for a, b in zip(ribs, ribs[1:]):
            for k0, k1, z0, z1 in ((0.55, 0.85, 0.0, 0.5), (0.85, 1.0, 0.5, 1.0)):
                p.prism([(0, 0), (1, 0), (1, 1), (0, 1)], 0.01, (0, -50, 0), "wood") if False else None
                q = [(a[0], s * a[1] * k0, a[2] * z0), (b[0], s * b[1] * k0, b[2] * z0), (b[0], s * b[1] * k1, b[2] * z1), (a[0], s * a[1] * k1, a[2] * z1)]
                bm = kit.bmesh.new()
                v = [bm.verts.new(c) for c in q] + [bm.verts.new((c[0], c[1] - s * 0.05, c[2] + 0.02)) for c in q]
                for f in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
                    bm.faces.new([v[j] for j in f])
                p._take(bm, "wood", (0, 0, 0), (0, 0, 0), 0)
            p.beam((a[0], s * a[1], a[2]), (b[0], s * b[1], b[2]), 0.07, "wood")
    p.box((3.0, 0.62, 0.05), (0, 0, 0.0), "wood", bevel=0.0, slim=(1, 1.2))
    for x in (-0.8, 0.1, 0.95):
        p.box((0.24, 1.1, 0.05), (x, 0, 0.30), "wood", bevel=0.01)
    p.rod((-1.1, 0.35, 0.38), (1.4, -0.75, 0.62), 0.028, "wood", 6)
    p.box((0.5, 0.16, 0.03), (1.55, -0.82, 0.63), "wood", (0, -5, -24), 0.0)
    p.lathe([(0.2, 0), (0.24, 0.05), (0.2, 0.1), (0.1, 0.1)], (-1.1, 0, 0.04), "bone", 10)
    return p


def fence():
    p, r = Piece("fence"), random.Random(6)
    for x in (-1.0, 0.0, 1.0):
        p.rod((x, 0, -0.2), (x + r.uniform(-0.1, 0.1), r.uniform(-0.1, 0.1), 0.95 + r.uniform(-0.1, 0.12)), 0.062, "wood", 6, 0.05)
    p.rod((-1.15, -0.05, 0.72), (0.3, -0.06, 0.66), 0.042, "wood", 6)
    p.rod((-0.2, -0.06, 0.70), (1.2, -0.05, 0.60), 0.042, "wood", 6)
    p.rod((-1.1, -0.05, 0.36), (1.15, -0.06, 0.30), 0.040, "wood", 6)
    return p


def rails():  # iron palings of a graveyard, 2 m
    p = Piece("palings")
    p.box((2.0, 0.24, 0.24), (0, 0, -0.04), "stone", bevel=0.03)
    for z in (0.32, 0.92):
        p.box((2.0, 0.035, 0.045), (0, 0, z), "iron", bevel=0)
    for i in range(9):
        x = -0.88 + i * 0.22
        t = 0 if i != 6 else 14
        p.rod((x, 0, 0.18), (x + math.sin(math.radians(t)) * 0.9, 0, 1.12), 0.017, "iron", 4)
        p.lathe([(0.0, -0.02), (0.035, 0.03), (0.0, 0.13)], (x + math.sin(math.radians(t)) * 0.9, 0, 1.1), "iron", 4)
    return p


def cart():
    p, r = Piece("cart"), random.Random(7)
    for i in range(5):
        p.box((1.9, 0.20, 0.05), (0, -0.44 + i * 0.22, 0.62), "wood", (0, 9, r.uniform(-1, 1)), 0.01)
    for s in (-1, 1):
        p.box((1.9, 0.05, 0.28), (0, s * 0.54, 0.66), "wood", (0, 9, 0), 0.01)
        p.rod((-0.7, s * 0.4, 0.52), (-2.1, s * 0.34, 0.18), 0.04, "wood", 6)
    for s, x, tip in ((1, 0.15, 0), (-1, 0.5, 78)):
        y = s * 0.68 if tip == 0 else -1.15
        z = 0.52 if tip == 0 else 0.12
        turn = (90, 0, 0) if tip == 0 else (8, 0, 0)
        p.lathe([(0.50, -0.03), (0.50, 0.04), (0.42, 0.04), (0.42, -0.03), (0.50, -0.03)], (x, y, z), "wood", 16, turn, caps=False)
        p.lathe([(0.52, -0.02), (0.52, 0.03)], (x, y, z), "iron", 16, turn, caps=False)
        p.lathe([(0.09, -0.08), (0.09, 0.08)], (x, y, z), "iron", 8, turn)
        for i in range(8):
            a = i * 0.7854
            q = (math.cos(a) * 0.44, 0, math.sin(a) * 0.44) if tip == 0 else (math.cos(a) * 0.44, math.sin(a) * 0.44, math.sin(a) * 0.06)
            p.rod((x, y, z), (x + q[0], y + q[1], z + q[2]), 0.026, "wood", 5)
    p.lathe([(0.24, 0), (0.30, 0.18), (0.24, 0.36), (0.1, 0.44)], (0.35, 0.1, 0.62), "bone", 9)
    p.lathe([(0.22, 0), (0.28, 0.15), (0.2, 0.30), (0.08, 0.36)], (-0.2, -0.2, 0.70), "bone", 9)
    return p


def brazier():
    p = Piece("brazier")
    for i in range(3):
        a = i * 2.094
        p.rod((math.cos(a) * 0.36, math.sin(a) * 0.36, 0), (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.75), 0.028, "iron", 5)
    p.lathe([(0.10, 0.66), (0.30, 0.82), (0.36, 1.02), (0.31, 1.02), (0.26, 0.90)], (0, 0, 0), "iron", 10, caps=False)
    p.lathe([(0.29, 0.93), (0.15, 1.02), (0.0, 1.06)], (0, 0, 0), "amber", 10)
    for i in range(5):
        a = i * 1.257
        p.rod((math.cos(a) * 0.24, math.sin(a) * 0.24, 0.92), (-math.cos(a) * 0.1, -math.sin(a) * 0.1, 1.14), 0.045, "wood", 5)
    return p


def bell():  # the abbey's, fallen
    p = Piece("bell")
    p.lathe([(0.0, 1.02), (0.22, 1.0), (0.34, 0.90), (0.40, 0.55), (0.50, 0.22), (0.66, 0.04), (0.66, 0.0), (0.56, 0.02)], (0, 0, 0), "brass", 18, (0, 0, 0))
    for z, r in ((0.16, 0.565), (0.66, 0.40)):
        p.lathe([(r, 0), (r + 0.015, 0.02), (r, 0.05)], (0, 0, z), "brass", 18, caps=False)
    p.pipe([(-0.12, 0, 0.98), (-0.12, 0, 1.2), (0.12, 0, 1.2), (0.12, 0, 0.98)], 0.045, "iron", 6, False)
    p.bm.transform(kit.Matrix.Rotation(math.radians(24), 4, "Y"))
    p.bm.transform(kit.Matrix.Translation((0, 0, -0.10)))
    return p


# --- what lies where one walks: nothing over 0.32 m ---

def stump_low():
    p, r = Piece("stump_low"), random.Random(11)
    p.lathe([(0.46, -0.1), (0.38, 0.05), (0.33, 0.18), (0.34, 0.25), (0.27, 0.27), (0.0, 0.25)], (0, 0, 0), "wood", 11, scale=(1, 0.88))
    for i in range(6):
        a = i * 1.05 + r.random() * 0.4
        p.rod((math.cos(a) * 0.28, math.sin(a) * 0.25, 0.10), (math.cos(a) * r.uniform(0.6, 0.85), math.sin(a) * r.uniform(0.55, 0.75), -0.06), 0.11, "wood", 6, 0.04)
    for i in range(5):
        a = r.random() * 6.28
        p.box((0.16, 0.06, 0.03), (math.cos(a) * 0.8, math.sin(a) * 0.7, 0), "wood", (r.uniform(-15, 15), 0, r.random() * 360), 0.01)
    return p


def sheaves():
    p, r = Piece("sheaves"), random.Random(12)
    for x, y, t in ((-0.35, 0.18, 8), (0.42, -0.2, -24), (0.05, -0.62, 3)):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        for i in range(16):
            a, d = r.random() * 6.28, 0.11 * r.random() ** 0.5
            u, v = math.cos(a) * d, 0.13 + math.sin(a) * d
            k = r.uniform(0.75, 1.0)
            w = r.uniform(1.0, 1.7)
            p.rod((x - c * 0.62 * k - s * u, y - s * 0.62 * k + c * u, v), (x + c * 0.70 * k - s * u * w, y + s * 0.70 * k + c * u * w, max(0.02, 0.10 + (v - 0.10) * w)), 0.028, "bone", 4, 0.012)
        p.rod((x - c * 0.04, y - s * 0.04, 0.13), (x + c * 0.04, y + s * 0.04, 0.13), 0.135, "wood", 9)
    return p


def sunk_cart():
    p, r = Piece("sunk_cart"), random.Random(13)
    for i in range(5):
        p.box((1.7 - 0.12 * i, 0.20, 0.05), (0, -0.44 + i * 0.22, 0.06 + 0.03 * i), "wood", (3, 5, r.uniform(-2, 2)), 0.01)
    p.box((1.8, 0.05, 0.2), (0, 0.56, 0.05), "wood", (0, 5, 0), 0.01)
    p.rod((-0.8, 0.3, 0.08), (-2.0, 0.5, 0.02), 0.045, "wood", 6)
    p.lathe([(0.46, -0.03), (0.46, 0.05), (0.38, 0.05), (0.38, -0.03), (0.46, -0.03)], (0.55, -0.98, 0.08), "wood", 16, (7, 4, 0), caps=False)
    p.lathe([(0.08, -0.06), (0.08, 0.1)], (0.55, -0.98, 0.08), "iron", 8, (7, 4, 0))
    for i in range(8):
        a = i * 0.7854
        if i != 3:
            p.rod((0.55, -0.98, 0.1), (0.55 + math.cos(a) * 0.4, -0.98 + math.sin(a) * 0.4, 0.09), 0.025, "wood", 5)
    return p


def firewood():
    p, r = Piece("firewood"), random.Random(14)
    for row, n in ((0, 5), (1, 3)):
        for i in range(n):
            y = (i - (n - 1) / 2) * 0.17
            p.rod((-0.42 + r.uniform(-0.06, 0.06), y, 0.075 + row * 0.135), (0.42 + r.uniform(-0.06, 0.06), y + r.uniform(-0.03, 0.03), 0.075 + row * 0.135), 0.078, "wood", 7)
    p.rod((0.6, -0.5, 0.05), (1.1, -0.2, 0.06), 0.07, "wood", 7)
    return p


bake("yard", [stump_low(), sheaves(), sunk_cart(), firewood(), lantern(), lantern_low(), planks(), pier(), boat(), fence(), rails(), cart(), brazier(), bell()], 2048 if not kit.QUICK else 2048)
