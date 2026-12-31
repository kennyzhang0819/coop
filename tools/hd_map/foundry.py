"""What only the map `foundry` needs: python3.13 tools/hd_map/foundry.py [walls2 steel halls lots]
walls2: more made cliffs and the bridges. steel: the works, large. lots: what stands about in the yards."""
import math
import random
import sys

import bpy  # before bmesh, which it brings
import bmesh

import kit
from kit import Piece, bake, lancet
from props import lattice, truss
from walls import DOWN, L, _side, arch, body, panel, rib

kit.material("oxide", ("#6b3a2e", "#4f2c27", 0.35, 0.7, "#a08a7a", 0.8, 0.45, 0.85, 0))
kit.material("ochre", ("#94702f", "#6f5223", 0.3, 0.65, "#c4b797", 0.9, 0.5, 0.85, 0))
kit.STAIN = ["#573a2c", "#77543d"]  # large sheets: rust that keeps back
R = math.radians
S = math.sin
C = math.cos


def ring(p, r, z, w=0.07, h=0.12, mat="iron", sides=20, at=(0, 0), out=0.0):
    p.lathe([(r - w, z - h), (r + w + out, z - h * 0.8), (r + w + out, z + h * 0.8), (r - w, z + h)], (at[0], at[1], 0), mat, sides, caps=False)


def ladder(p, x, y, z0, z1, turn=0):
    q = Piece("t")
    for s in (-0.16, 0.16):
        q.box((0.05, 0.05, z1 - z0), (s, 0, z0), "steel", bevel=0)
    for i in range(int((z1 - z0) / 0.3)):
        q.box((0.32, 0.04, 0.04), (0, 0, z0 + 0.15 + i * 0.3), "steel", bevel=0)
    p.add(q, (x, y, 0), turn)


# --- walls2 ---

def wall_gate():
    p = body(Piece("wall_gate"))
    for x in (-1.2, 1.2):
        rib(p, x, 0.34)
    p.box((1.95, 0.08, 1.35), (0, 0.04, -1.62), "blue", bevel=0.02)
    for i in range(6):
        p.box((1.9, 0.05, 0.05), (0, -0.02, -1.5 + i * 0.22), "iron", bevel=0.01)
    for i in range(6):
        p.box((0.2, 0.03, 0.16), (-0.8 + i * 0.32, -0.04, -1.6), "ochre" if i % 2 else "dark", (0, 0, 0), 0)
    p.box((2.1, 0.16, 0.14), (0, -0.02, -0.3), "ochre", bevel=0.03)
    p.box((0.3, 0.06, 0.1), (0, -0.12, -0.27), "amber", bevel=0)
    return p


def wall_boiler():
    p = body(Piece("wall_boiler"))
    panel(p, 0, 2.8, -1.58, -0.26, "dark")
    p.lathe([(0, -1.15), (0.3, -1.12), (0.46, -0.95), (0.46, 0.95), (0.3, 1.12), (0, 1.15)], (0, 0.08, -0.98), "oxide", 14, (0, 90, 0))
    for x in (-0.8, 0.0, 0.8):
        p.lathe([(0.45, -0.05), (0.50, -0.04), (0.50, 0.04), (0.45, 0.05)], (x, 0.08, -0.98), "iron", 14, (0, 90, 0), caps=False)
    p.pipe([(0.45, 0.0, -0.6), (0.45, -0.18, -0.36), (1.4, -0.18, -0.36)], 0.07, "brass", 8, False)
    p.lathe([(0.11, 0), (0.11, 0.05)], (-0.4, -0.4, -0.98), "bone", 10, (90, 0, 0))
    for x in (-1.3, 1.3):
        p.box((0.2, 0.3, 1.3), (x, 0.02, -1.6), "iron", bevel=0.03)
    return p


def wall_steam():
    p = body(Piece("wall_steam"))
    panel(p, 0, 2.8, -1.58, -0.26)
    for x in (-0.95, 0.0, 0.95):
        p.lathe([(0.27, 0), (0.27, 0.24), (0.2, 0.26), (0.19, 0.02)], (x, 0.05, -0.86), "steel", 14, (90, 0, 0), caps=False)
        p.lathe([(0.2, 0), (0, 0.001)], (x, 0.03, -0.86), "hollow", 14, (90, 0, 0))
        for k in (-0.1, 0, 0.1):
            p.box((0.38, 0.03, 0.03), (x, -0.16, -0.86 + k), "iron", bevel=0)
        p.box((0.5, 0.05, 0.1), (x, 0.02, -1.35), "ochre", bevel=0.01)
    return p


def wall_ladder():
    p = body(Piece("wall_ladder"))
    rib(p, -0.55, 0.26)
    rib(p, 1.3, 0.26)
    panel(p, 0.35, 1.3, -1.56, -0.3, "iron")
    panel(p, -1.1, 0.72, -1.56, -0.3, "oxide")
    ladder(p, 0.0, -0.1, DOWN, 0.3)
    p.box((0.6, 0.34, 0.06), (0.65, -0.12, -1.02), "steel", bevel=0.01)
    p.box((0.34, 0.14, 0.5), (0.78, 0.0, -0.9), "blue", bevel=0.03)
    p.box((0.12, 0.03, 0.08), (0.78, -0.08, -0.62), "teal", bevel=0)
    for k in range(3):
        p.pipe([(-1.5, 0.0, -0.42 - k * 0.09), (-0.9, -0.05, -0.55 - k * 0.1), (-0.35, 0.0, -0.42 - k * 0.09)], 0.03, "rubber", 6, False)
    return p


def wall_chute():
    """Slag runs down it."""
    p = body(Piece("wall_chute"))
    for x in (-0.75, 0.75):
        rib(p, x, 0.36, "dark")
    p.box((1.1, 0.1, 1.7), (0, 0.06, -2.0), "dark", bevel=0)
    _side(p, [(0.1, -0.3), (-0.34, -0.42), (-0.34, -0.52), (0.1, -0.44)], 0, 0.9, "iron", 0.02)
    p.box((0.5, 0.05, 1.5), (0, -0.0, -1.95), "ember", bevel=0)
    p.box((0.62, 0.34, 0.06), (0, -0.16, -0.40), "ember", (20, 0, 0), 0)
    for s in (-1, 1):
        panel(p, s * 1.2, 0.5, -1.56, -0.3)
        p.box((0.12, 0.12, 1.6), (s * 0.36, -0.02, -2.0), "stone", bevel=0.03)
    return p


def wall_broken():
    p = Piece("wall_broken")
    p.box((L, 0.5, 2.2), (0, 0.36, DOWN), "dark", bevel=0)
    r = random.Random(4)
    p.prism([(-1.5, DOWN), (-1.5, -1.62), (-0.2, -1.62), (0.1, -1.9), (1.5, -1.8), (1.5, DOWN)], 0.34, (0, 0.12, 0), "stone", bevel=0.04)
    for i in range(4):
        w = 0.75
        p.box((w - 0.03, 0.66, 0.2), (-1.125 + i * w, 0.56, -0.10 - (0.05 if i == 2 else 0)), "stone", (r.uniform(-5, 5), r.uniform(-4, 4), r.uniform(-4, 4)), 0.05)
    p.box((1.5, 0.3, 0.16), (-0.75, -0.02, 0.0), "iron", (0, 3, 0), 0.03)
    p.box((1.1, 0.26, 0.14), (0.95, -0.05, -0.18), "rust", (4, 12, 3), 0.03)
    for i in range(5):
        x = 0.1 + i * 0.22
        p.beam((x, 0.1, -1.8), (x + r.uniform(-0.1, 0.1), 0.0 - r.random() * 0.15, -0.5 - r.random() * 0.5), 0.05, "rust")
    for i in range(3):
        p.beam((0.0, 0.05, -1.5 + i * 0.4), (1.2, 0.0, -1.5 + i * 0.4), 0.045, "rust")
    panel(p, -0.95, 1.0, -1.56, -0.3)
    for i in range(11):
        s = r.uniform(0.14, 0.34)
        p.box((s, s, s * 0.8), (0.4 + r.uniform(-0.6, 0.8), -0.1 - r.random() * 0.22, DOWN + 0.32 + r.random() * 0.12), "stone", (r.uniform(-30, 30), r.uniform(-30, 30), r.random() * 90), 0.04)
    return p


def wall_great():
    """One great lit window, for halls and gates."""
    p = body(Piece("wall_great"))
    for x in (-1.0, 1.0):
        rib(p, x, 0.4)
        p.lathe([(0.16, 0.2), (0.16, 0.34), (0, 0.8)], (x, -0.08, 0), "iron", 4, spin=R(45))
    q = Piece("t")
    arch(q, 0, 1.3, 1.34, -1.58, "ember")
    p.add(q)
    return p


def deep_c():
    """A furnace mouth; its glow falls into the chasm."""
    p = Piece("deep_c")
    p.box((L, 0.5, 5.2), (0, 0.5, -7.2), "dark", bevel=0)
    for x in (-1.5, 1.5):
        _side(p, [(0.2, -2.1), (-0.32, -2.1), (-0.46, -4.6), (-0.7, -5.4), (-0.7, -7.2), (0.2, -7.2)], x, 0.4, "stone", 0.04)
    p.box((L, 0.7, 0.24), (0, 0.10, -2.52), "stone", bevel=0.05)
    p.lathe([(0.95, 0), (0.95, 0.7), (0.72, 0.75), (0.70, 0.1)], (0, 0.3, -3.8), "rust", 18, (90, 0, 0), caps=False)
    p.lathe([(0.72, 0), (0, 0.001)], (0, 0.0, -3.8), "ember", 18, (90, 0, 0))
    p.box((0.8, 0.12, 2.9), (0, -0.44, -7.2), "ember", bevel=0)
    p.box((1.3, 0.6, 0.2), (0, -0.2, -4.7), "iron", bevel=0.04)
    return p


def deep_d():
    """A gallery on brackets, lamps under it."""
    p = Piece("deep_d")
    p.box((L, 0.5, 5.2), (0, 0.5, -7.2), "dark", bevel=0)
    for x in (-1.5, 1.5):
        _side(p, [(0.2, -2.1), (-0.32, -2.1), (-0.46, -4.6), (-0.7, -5.4), (-0.7, -7.2), (0.2, -7.2)], x, 0.4, "stone", 0.04)
    p.box((L, 0.7, 0.24), (0, 0.10, -2.52), "stone", bevel=0.05)
    p.box((L, 1.3, 0.1), (0, -0.5, -4.4), "steel", bevel=0)
    for x in (-1.0, 0.0, 1.0):
        p.beam((x, 0.2, -5.2), (x, -1.0, -4.45), 0.1, "iron")
        p.box((0.06, 0.06, 0.8), (x, -1.1, -4.3), "ochre", bevel=0)
    for z in (-3.5, -3.9):
        p.box((L, 0.06, 0.05), (0, -1.1, z), "ochre", bevel=0)
    for x in (-0.75, 0.75):
        p.box((0.7, 0.1, 1.2), (x, 0.2, -4.2), "oxide", bevel=0.02)
        p.box((0.2, 0.1, 0.1), (x, 0.12, -2.9), "amber", bevel=0)
    return p


def road(kind):
    """4 m of a road bridge along x, 14.5 wide: long plates, a gutter each side, kerbs outside the way, girders under it.
    plain, patched or torn; the painted lines run on from one to the next."""
    p = Piece("road_" + kind, len(kind))
    r = random.Random(len(kind) * 7)
    l, w = 4.0, 14.5
    p.box((l, w + 0.5, 0.3), (0, 0, -0.62), "hollow", bevel=0)
    lane = (w - 2.4) / 5
    for iy in range(5):
        y = -w / 2 + 1.2 + (iy + 0.5) * lane
        # joints fall elsewhere in every lane, so that they make no squares
        cuts = [-2.0, {0: -0.6, 1: 1.1, 2: -1.3, 3: 0.4, 4: 1.5}[iy], 2.0]
        for x0, x1 in zip(cuts, cuts[1:]):
            x, wide = (x0 + x1) / 2, x1 - x0
            if kind == "torn" and iy == 1 and x0 == -2.0:  # gone: the ribs under it show
                for q in range(7):
                    p.box((0.16, lane - 0.02, 0.14), (x0 + 0.22 + q * wide / 7, y, -0.18), "steel", bevel=0)
                p.box((1.1, lane - 0.3, 0.05), (x1 - 0.6, y + 0.1, -0.05), "iron", (4, -5, 6), 0.02)
                continue
            if (kind, iy) in (("patched", 3), ("plain", 1)) and wide > 1.5:  # something heavy came down here
                dented(p, (wide - 0.04, lane - 0.04, 0.05), (x, y, -0.05), [(-0.4, 0.3, 0.75, 0.10), (0.5, -0.5, 0.4, 0.06)] if kind == "patched" else [(0.3, 0.1, 0.6, 0.07)])
                continue
            p.box((wide - 0.04, lane - 0.04, 0.05), (x, y, -0.05), "iron", (0, 0, 0), 0.02)
            n = max(2, round(wide / 0.9))
            p.rivets([(x0 + 0.14 + (wide - 0.28) * q / (n - 1), y + s * (lane / 2 - 0.14), 0.0) for q in range(n) for s in (-1, 1)], 0.03, way=(0, 0, 1))
            if iy in (1, 3):  # where wheels go
                for q in range(int(wide / 0.3)):
                    p.box((0.08, lane - 0.7, 0.016), (x0 + 0.25 + q * 0.3, y, -0.008), "iron", bevel=0)
    if kind == "patched":
        for x, y, a, b, t, m in ((-0.8, 2.9, 1.5, 1.1, 8, "iron"), (1.0, -1.4, 1.1, 1.6, -5, "blue"), (0.6, 4.6, 0.8, 0.7, 20, "dark")):
            p.box((a, b, 0.025), (x, y, -0.002), m, (0, 0, t), 0.012)
            c, q = C(R(t)), S(R(t))
            p.rivets([(x + (sx * (a / 2 - 0.09)) * c - (sy * (b / 2 - 0.09)) * q, y + (sx * (a / 2 - 0.09)) * q + (sy * (b / 2 - 0.09)) * c, 0.022) for sx in (-1, 0, 1) for sy in (-1, 1)], 0.03, way=(0, 0, 1))
    for y in (-4.1, -2.9, 2.0, 3.2):  # where wheels have run for years
        p.feet.append((-2.2, y, 2.2, y, 0.0, 0.42))
    if kind == "patched":
        p.oil += [(-0.7, 0.6, 0.0, 0.95), (0.3, 1.3, 0.0, 0.3), (0.7, 1.7, 0.0, 0.16)]
    if kind == "torn":
        p.oil += [(1.2, 3.6, 0.0, 0.5)]
    for y, m in ((-w / 2 + 1.45, "ochre"), (w / 2 - 1.45, "ochre"), (-0.12, "bone"), (0.12, "bone")):  # paint, worn off here and there
        x = -2.0
        while x < 2.0:
            long = min(r.uniform(0.5, 1.7), 2.0 - x)
            p.box((long, 0.13 if m == "ochre" else 0.09, 0.012), (x + long / 2, y, -0.004), m, bevel=0)
            x += long + r.choice((0, 0, 0.07, 0.2))
    for s in (-1, 1):
        p.box((l, 1.0, 0.05), (0, s * (w / 2 - 0.62), -0.06), "dark", bevel=0)
        for q in range(9):
            p.box((0.1, 0.8, 0.04), (-1.78 + q * 0.445, s * (w / 2 - 0.62), -0.035), "iron", bevel=0)
        p.box((l, 0.5, 0.42), (0, s * (w / 2 + 0.28), -0.2), "stone", bevel=0.05)
        p.box((l, 0.14, 0.1), (0, s * (w / 2 + 0.28), 0.2), "steel", bevel=0.03)
        for q in range(4):
            p.box((0.5, 0.04, 0.14), (-1.5 + q, s * (w / 2 + 0.02), 0.02), "ochre" if q % 2 else "dark", bevel=0)
        p.box((0.6, 0.34, 0.5), (0, s * (w / 2 + 0.36), 0.0), "stone", bevel=0.05)
        p.box((0.24, 0.2, 0.12), (0, s * (w / 2 + 0.36), 0.5), "amber", bevel=0.0)
        p.box((l, 0.3, 0.25), (0, s * (w / 2 + 0.2), -2.4), "iron", bevel=0.03)
        for q in range(2):
            x = -l / 2 + q * l / 2
            p.beam((x, s * (w / 2 + 0.2), -2.3), (x + l / 4, s * (w / 2 + 0.2), -0.4), 0.2, "oxide")
            p.beam((x + l / 4, s * (w / 2 + 0.2), -0.4), (x + l / 2, s * (w / 2 + 0.2), -2.3), 0.2, "oxide")
    for x in (-1, 1):
        p.box((0.3, w, 0.4), (x, 0, -0.75), "iron", bevel=0)
    return p


def dented(p, size, at, dents, mat="iron", n=12):
    """A plate whose top gives way in places: (x, y, reach, how deep)."""
    b = bmesh.new()
    w, d, h = size
    top = []
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = (i / n - 0.5) * w, (j / n - 0.5) * d
            z = h - sum(q * math.exp(-((x - u) ** 2 + (y - v) ** 2) / (r * r) * 2.5) for u, v, r, q in dents)
            top.append(b.verts.new((x, y, z)))
    for i in range(n):
        for j in range(n):
            q = i * (n + 1) + j
            b.faces.new([top[q], top[q + n + 1], top[q + n + 2], top[q + 1]])
    rim = [i * (n + 1) for i in range(n + 1)] + [n * (n + 1) + j for j in range(1, n + 1)] + [i * (n + 1) + n for i in range(n - 1, -1, -1)] + [j for j in range(n - 1, 0, -1)]
    low = [b.verts.new((top[i].co.x, top[i].co.y, -0.1)) for i in rim]
    for i in range(len(rim)):
        j = (i + 1) % len(rim)
        b.faces.new([top[rim[i]], low[i], low[j], top[rim[j]]])
    b.faces.new(low)
    p._take(b, mat, at, (0, 0, 0), 0)


def road_pier():
    """Two towers of masonry with an arch between them."""
    p = Piece("road_pier")
    for s in (-1, 1):
        p.lathe([(1.9, -11), (1.7, -8.5), (1.35, -7.9), (1.2, -2.9), (1.5, -2.5), (1.5, -2.1)], (0, s * 5.2, 0), "stone", 8, spin=R(22.5))
        for z in (-7.4, -5.2, -3.4):
            p.lathe([(1.32, z), (1.32, z + 0.3)], (0, s * 5.2, 0), "iron", 8, spin=R(22.5), caps=False)
        p.box((0.14, 0.7, 1.3), (-1.24, s * 5.2, -5.0), "ember", bevel=0)
        p.box((0.14, 0.7, 1.3), (1.24, s * 5.2, -5.0), "ember", bevel=0)
    p.box((1.6, 12, 0.6), (0, 0, -2.6), "stone", bevel=0.08)
    p.box((0.7, 9, 0.5), (0, 0, -6.2), "iron", bevel=0.05)
    return p


def walk():
    """3 m of a catwalk along x, 6 wide: grating between beams, thin rails outside the way."""
    p = Piece("walk")
    l, w = 3.0, 6.2
    for y in (-2.4, -0.8, 0.8, 2.4):
        p.box((l, 0.14, 0.12), (0, y, -0.12), "iron", bevel=0.0)
    p.box((l, w, 0.03), (0, 0, -0.16), "hollow", bevel=0)
    for i in range(14):
        p.box((0.06, w - 0.3, 0.05), (-l / 2 + (i + 0.5) * l / 14, 0, -0.05), "steel", bevel=0)
    for y in (-1.6, 0, 1.6):
        p.box((l, 0.1, 0.045), (0, y, -0.04), "steel", bevel=0)
    p.box((l - 0.1, 1.2, 0.04), (0, 0, -0.03), "iron", bevel=0.012)
    for s in (-1, 1):
        y = s * (w / 2 + 0.05)
        p.box((l, 0.2, 0.36), (0, y, -0.3), "ochre", bevel=0.03)
        for x in (-1.0, 0.5):
            p.box((0.07, 0.07, 0.85), (x, y + s * 0.08, 0.0), "iron", bevel=0)
        for z in (0.45, 0.82):
            p.box((l, 0.05, 0.05), (0, y + s * 0.08, z), "ochre", bevel=0)
        p.beam((-1.5, y, -1.5), (0, y, -0.3), 0.1, "iron")
        p.beam((0, y, -0.3), (1.5, y, -1.5), 0.1, "iron")
        p.box((l, 0.12, 0.12), (0, y, -1.55), "iron", bevel=0)
    p.feet.append((-1.6, 0, 1.6, 0, 0.0, 0.5))
    return p


def main_pipe():
    """12 m of a great pipe across the chasm, along x."""
    p = Piece("main_pipe")
    p.lathe([(0.95, -6), (0.95, 6)], (0, 0, 0), "oxide", 18, (0, 90, 0), caps=False)
    for x in (-5.8, -3, 0, 3, 5.8):
        p.lathe([(0.95, -0.14), (1.12, -0.12), (1.12, 0.12), (0.95, 0.14)], (x, 0, 0), "iron", 18, (0, 90, 0), caps=False)
    p.pipe([(-6, -1.2, 0.5), (6, -1.2, 0.5)], 0.28, "steel", 10, False)
    p.pipe([(-6, -1.25, -0.2), (6, -1.25, -0.2)], 0.18, "brass", 8, False)
    for x in (-4.4, 1.5):
        p.box((0.2, 1.6, 0.2), (x, -0.8, 0.12), "iron", bevel=0.02)
    for x in (-4.4, -1.5, 1.5, 4.4):  # straps and an inspection cover each
        p.lathe([(0.95, -0.05), (0.99, -0.04), (0.99, 0.04), (0.95, 0.05)], (x, 0, 0), "steel", 18, (0, 90, 0), caps=False)
    p.box((1.0, 0.6, 0.1), (-1.5 - 1.5, 0, 0.93), "iron", bevel=0.02)
    p.prism([(-0.7, -0.45), (0.7, -0.45), (0.7, 0.45), (-0.7, 0.45)], 0.05, (3.6, 0, 1.02), "steel", (-90, 0, 6), 0.0)  # a patch
    p.box((11.6, 0.5, 0.06), (0, 0.5, 1.02), "steel", bevel=0)
    for x in range(-5, 6, 2):
        p.box((0.05, 0.05, 0.6), (x, 0.74, 1.05), "ochre", bevel=0)
    p.box((11.6, 0.05, 0.05), (0, 0.74, 1.62), "ochre", bevel=0)
    p.lathe([(0.3, 0.9), (0.3, 1.4), (0.42, 1.42), (0.42, 1.52), (0, 1.56)], (2.2, 0, 0), "ochre", 12)
    return p


# --- steel ---

def blast_furnace():
    p = Piece("blast_furnace")
    p.lathe([(3.4, 0), (3.4, 0.8), (3.1, 1.1)], (0, 0, 0), "stone", 16)
    p.lathe([(2.5, 1.0), (2.7, 2.4), (2.55, 3.0), (2.9, 4.6), (2.1, 8.2), (1.55, 9.0), (1.5, 9.8), (0.9, 10.4), (0, 10.5)], (0, 0, 0), "rust", 40)
    for z, r in ((1.6, 2.6), (3.0, 2.58), (4.6, 2.9), (6.0, 2.62), (7.4, 2.32), (9.0, 1.58)):
        ring(p, r, z, 0.09, 0.16, "iron", 40)
    p.lathe([(3.15, 3.35), (3.5, 3.5), (3.5, 3.95), (3.15, 4.1), (2.95, 3.7)], (0, 0, 0), "oxide", 40, caps=False)  # the blast main
    for i in range(12):
        a = R(i * 30)
        p.pipe([(C(a) * 3.3, S(a) * 3.3, 3.4), (C(a) * 3.2, S(a) * 3.2, 2.5), (C(a) * 2.55, S(a) * 2.55, 2.2)], 0.13, "steel", 6, False)
        p.box((0.3, 0.12, 0.3), (S(a) * 2.68, -C(a) * 2.68, 1.8), "ember", (0, 0, i * 30), 0)
    for i in range(8):
        a = R(i * 45 + 22)
        p.beam((C(a) * 3.0, S(a) * 3.0, 0.9), (C(a) * 2.95, S(a) * 2.95, 4.6), 0.34, "iron", bevel=0.04)
    for z, r in ((5.2, 3.4), (8.6, 2.7)):  # galleries
        p.lathe([(r - 0.9, z), (r, z), (r, z + 0.08), (r - 0.9, z + 0.08)], (0, 0, 0), "steel", 32, caps=False)
        ring(p, r - 0.02, z + 0.85, 0.03, 0.04, "ochre", 32)
        for i in range(16):
            a = R(i * 22.5)
            p.box((0.05, 0.05, 0.85), (C(a) * (r - 0.03), S(a) * (r - 0.03), z), "ochre", bevel=0)
    for s in (-1, 1):  # uptakes, meeting above, and the downcomer
        p.pipe([(s * 1.0, 0, 9.6), (s * 1.5, 0, 11.6), (0, 0, 13.0)], 0.38, "oxide", 18, False)
    p.pipe([(0, 0, 12.6), (0, 0, 13.2), (5.2, 1.0, 8.8), (5.2, 1.0, 0)], 0.5, "oxide", 18, False)
    p.lathe([(1.2, 0.2), (1.35, 4.6), (0.6, 6.0)], (5.2, 1.0, 0), "rust", 14)
    truss(p, (-8.6, 0.6, 0.4), (-0.9, 0.3, 10.6), 1.3, 9, "ochre", 0.14)  # the hoist
    p.box((1.0, 0.9, 0.8), (-5.2, 0.5, 5.0), "iron", (0, -53, 0), 0.05)
    lattice(p, 0, 5.6, 1.3, 1.1, 4, "iron", 0.13) if False else None
    p.box((1.6, 2.4, 0.5), (0, -3.6, 0.6), "stone", bevel=0.08)
    p.box((0.7, 3.4, 0.12), (0, -4.0, 1.06), "ember", (6, 0, 0), 0)
    for s in (-1, 1):
        p.box((0.24, 3.4, 0.34), (s * 0.5, -4.0, 1.0), "stone", (6, 0, 0), 0.04)
    ladder(p, 2.2, -2.3, 1.0, 5.2, 44)
    for z, r in ((2.0, 2.68), (3.9, 2.80), (5.6, 2.74), (6.6, 2.50)):  # courses of rivets
        p.rivets([(C(R(i * 9)) * r, S(R(i * 9)) * r, z) for i in range(40)], 0.045)
    for i in range(6):  # cooling pipes on the bosh, each with its tap
        a = R(200 + i * 28)
        p.pipe([(C(a) * 2.95, S(a) * 2.95, 1.1), (C(a) * 2.98, S(a) * 2.98, 3.2)], 0.07, "brass", 6, False)
        p.lathe([(0.17, -0.03), (0.17, 0.03)], (C(a) * 3.08, S(a) * 3.08, 2.0), "oxide", 8, (0, 90, math.degrees(a)))
    for a, z in ((250, 5.7), (300, 5.7), (275, 7.0)):  # doors one looks into the fire by
        p.box((0.16, 0.75, 0.75), (C(R(a)) * (3.95 - z * 0.215), S(R(a)) * (3.95 - z * 0.215), z), "iron", (0, -13, a), 0.04)
        p.box((0.06, 0.4, 0.4), (C(R(a)) * (4.05 - z * 0.215), S(R(a)) * (4.05 - z * 0.215), z + 0.17), "ember", (0, -13, a), 0)
    p.box((2.6, 1.3, 0.1), (-1.9, -3.3, 2.6), "steel", (0, 0, 0), 0.02)  # the stage of the tappers
    for x in (-3.1, -0.7):
        p.box((0.14, 0.14, 2.3), (x, -3.85, 0.3), "iron", bevel=0)
    p.box((2.6, 0.05, 0.06), (-1.9, -3.9, 3.5), "ochre", bevel=0)
    p.box((0.3, 0.3, 0.3), (0, 0, 13.4), "ember", bevel=0)
    return p


def stove():
    p = Piece("stove")
    p.lathe([(1.7, 0), (1.7, 0.7), (1.5, 0.9)], (0, 0, 0), "stone", 16)
    p.lathe([(1.3, 0.8), (1.3, 7.0), (1.5, 7.2), (1.5, 7.8), (1.25, 8.6), (0.7, 9.1), (0, 9.25)], (0, 0, 0), "bone", 30)
    for z in (1.6, 3.2, 4.8, 6.4):
        ring(p, 1.3, z, 0.06, 0.12, "iron", 30)
    p.lathe([(1.315, 5.2), (1.315, 5.9)], (0, 0, 0), "oxide", 30, caps=False)
    p.pipe([(0, -1.2, 1.4), (0, -2.1, 1.4), (0, -2.1, 0)], 0.3, "steel", 10)
    p.pipe([(1.2, 0, 6.8), (2.0, 0, 6.8), (2.0, 0, 0)], 0.24, "oxide", 10, False)
    ladder(p, -0.95, -1.1, 0.9, 7.2, -40)
    for z in (2.4, 4.0, 5.55, 6.9):
        p.rivets([(C(R(i * 15)) * 1.31, S(R(i * 15)) * 1.31, z) for i in range(24)], 0.04)
    p.lathe([(0.55, 0), (0.55, 0.16), (0.4, 0.22), (0, 0.24)], (0.62, -1.1, 2.4), "iron", 12, (90, 0, 28))  # the burner's door
    p.lathe([(0.2, 0), (0.2, 0.3)], (0.62, -1.1, 2.4), "ember", 8, (90, 0, 28))
    p.lathe([(0.4, -0.04), (0.4, 0.04), (0.3, 0.04), (0.3, -0.04), (0.4, -0.04)], (0, -2.52, 1.4), "ochre", 12, (90, 0, 0), caps=False)  # a hand wheel
    for a in (0, 60, 120):
        p.box((0.66, 0.05, 0.05), (0, -2.52, 1.4 - 0.025), "ochre", (0, a, 0), 0)
    p.lathe([(1.3, 7.85), (1.95, 7.85), (1.95, 7.93), (1.3, 7.93)], (0, 0, 0), "steel", 24, caps=False)
    ring(p, 1.92, 8.6, 0.03, 0.05, "ochre", 24)
    for i in range(10):
        p.box((0.04, 0.04, 0.7), (C(R(i * 36)) * 1.92, S(R(i * 36)) * 1.92, 7.9), "ochre", bevel=0)
    p.box((0.22, 0.22, 0.22), (0, 0, 9.25), "ember", bevel=0)
    return p


def cast_hall():
    """An open hall over channels of iron; its roof is half away, so that one sees in from above."""
    p = Piece("cast_hall")
    w, d = 14.0, 8.0
    p.box((w + 0.8, d + 0.8, 0.5), (0, 0, -0.1), "stone", bevel=0.1)
    for ix in range(5):
        for s in (-1, 1):
            x = -w / 2 + ix * w / 4
            p.box((0.5, 0.5, 4.6), (x, s * d / 2, 0.4), "iron", bevel=0.05)
            p.box((0.8, 0.8, 0.6), (x, s * d / 2, 0.3), "stone", bevel=0.06)
        x = -w / 2 + ix * w / 4
        p.beam((x, -d / 2, 5.0), (x, 0, 6.2), 0.3, "iron")
        p.beam((x, d / 2, 5.0), (x, 0, 6.2), 0.3, "iron")
    for s in (-1, 1):
        p.box((w + 0.5, 0.34, 0.4), (0, s * d / 2, 4.8), "ochre", bevel=0.04)
    for i in range(9):  # sheets on the far slope and a few on the near one
        for s in (1, -1):
            if s < 0 and i not in (0, 1, 7, 8):
                continue
            x = -w / 2 + 0.78 + i * 1.555
            if (i, s) == (6, 1):  # half a sheet, the rest hangs askew
                p.box((1.5, 1.7, 0.07), (x, 3.3, 5.24), "rust", (-16.7, 0, 0), 0.0)
                p.box((1.3, 1.5, 0.06), (x + 0.25, 1.3, 5.75), "oxide", (-9, 7, 24), 0.0)
                continue
            p.box((1.5, 4.25, 0.07), (x, s * 2.05, 5.62), "rust" if (i + (s > 0)) % 3 else "oxide", (-16.7 * s, 0, 0), 0.0)
            for k in range(5):
                p.box((0.07, 4.25, 0.05), (x - 0.6 + k * 0.3, s * 2.05, 5.68), "rust" if (i + (s > 0)) % 3 else "oxide", (-16.7 * s, 0, 0), 0.0)
    p.box((w, 0.7, 0.35), (0, 0, 6.1), "iron", bevel=0.05)
    for i in range(4):
        p.lathe([(0.34, 0), (0.34, 0.4), (0.52, 0.45), (0.08, 0.8), (0, 0.81)], (-5.2 + i * 3.5, 0, 6.4), "steel", 10)
    for x, y, a, b, m in ((-4.6, 2.6, 1.7, 1.2, "steel"), (1.9, 1.5, 1.3, 1.6, "iron"), (-6.0, -2.3, 1.4, 1.3, "blue"), (5.6, -1.6, 1.2, 1.5, "steel")):  # patches
        g = 1 if y > 0 else -1
        p.box((a, b, 0.05), (x, y, 6.23 - abs(y) * 0.3), m, (-16.7 * g, 0, 3 * g), 0.012)
    p.box((11.5, 0.7, 0.12), (0, 0.8, 0.42), "ember", bevel=0)  # the channels
    for i in range(5):
        p.box((0.5, 3.2, 0.12), (-4.8 + i * 2.4, -1.0, 0.42), "ember", bevel=0)
        for s in (-1, 1):
            p.box((0.2, 3.0, 0.3), (-4.8 + i * 2.4 + s * 0.38, -1.1, 0.4), "stone", bevel=0.03)
    for s in (-1, 1):
        p.box((11.9, 0.22, 0.3), (0, 0.8 + s * 0.5, 0.4), "stone", bevel=0.03)
    for i in range(6):
        p.box((1.3, 0.5, 0.3), (-5.6 + i * 2.2, -3.0, 0.42), "ember" if i in (1, 2, 4) else "dark", (0, 0, 4 * (i % 3 - 1)), 0.04)
    return p


def pour_stand():
    """Two posts that carry a ladle at 3.6 m, a hearth to its right that it is emptied into."""
    p = Piece("pour_stand")
    p.box((5.2, 3.4, 0.3), (0.5, 0, -0.1), "stone", bevel=0.06)
    for s in (-1, 1):
        _side(p, [(-0.5, 0.2), (-0.22, 3.9), (0.22, 3.9), (0.5, 0.2)], 0, 0.36, "iron", 0.04, 0) if False else p.prism([(-0.8, 0.2), (-0.26, 3.9), (0.26, 3.9), (0.8, 0.2)], 0.36, (0, s * 1.42 + 0.18, 0), "iron", bevel=0.04)
        p.lathe([(0.34, -0.24), (0.34, 0.24)], (0, s * 1.42, 3.6), "steel", 12, (90, 0, 0))
        p.beam((-0.55, s * 1.42, 0.3), (0.3, s * 1.42, 2.6), 0.12, "ochre")
    p.box((0.7, 0.8, 0.9), (-1.5, -0.9, 0.2), "blue", bevel=0.05)  # its winch
    p.lathe([(0.3, -0.35), (0.3, 0.35)], (-1.5, 0.3, 0.8), "steel", 12, (90, 0, 0))
    p.box((0.2, 0.05, 0.12), (-1.5, -1.32, 0.85), "amber", bevel=0)
    for s in (-1, 1):
        p.box((2.4, 0.3, 0.75), (1.75, s * 0.95, 0.2), "stone", bevel=0.05)
        p.box((0.3, 2.2, 0.75), (1.75 + s * 1.15, 0, 0.2), "stone", bevel=0.05)
    p.box((2.1, 1.7, 0.45), (1.75, 0, 0.2), "ember", bevel=0)
    return p


def pour_ladle():
    """Turns about its middle; its lip is to the right, at (1.1, 0.62)."""
    p = Piece("pour_ladle")
    p.lathe([(0.72, -0.95), (0.95, 0.45), (1.05, 0.5), (1.05, 0.65), (0.88, 0.65), (0.84, 0.2)], (0, 0, 0), "rust", 24, caps=False)
    p.lathe([(0, -0.96), (0.72, -0.95)], (0, 0, 0), "rust", 24, caps=False)
    p.lathe([(0.85, 0.32), (0, 0.33)], (0, 0, 0), "ember", 24)
    for z in (-0.5, 0.1):
        ring(p, 0.86 + z * 0.16, z, 0.05, 0.1, "iron", 24)
    p.box((0.5, 0.5, 0.14), (1.05, 0, 0.5), "iron", (0, 12, 0), 0.03)
    for s in (-1, 1):
        p.lathe([(0.16, -0.22), (0.16, 0.22)], (0, s * 1.08, 0), "steel", 10, (90, 0, 0))
    return p


def gantry():
    """A crane on two legs over a yard, its bridge along x, 13 m; the trolley is a piece of its own."""
    p = Piece("gantry")
    for x in (-6, 6):
        for y in (-2.4, 2.4):
            p.beam((x, y, 0.5), (x, y * 0.35, 6.4), 0.42, "ochre", bevel=0.05)
            p.box((1.0, 1.3, 0.55), (x, y, 0.0), "iron", bevel=0.06)
            for k in (-0.36, 0.36):
                p.lathe([(0.26, -0.12), (0.26, 0.12)], (x, y + k, 0.24), "steel", 10, (0, 90, 0))
        p.box((0.3, 4.4, 0.3), (x, 0, 1.3), "ochre", bevel=0.03)
        p.beam((x, -2.2, 1.6), (x, 1.1, 5.0), 0.16, "ochre")
        p.beam((x, 2.2, 1.6), (x, -1.1, 5.0), 0.16, "ochre")
    for y in (-0.9, 0.9):
        p.box((15.4, 0.4, 0.75), (0, y, 6.3), "ochre", bevel=0.05)
        p.box((15.4, 0.14, 0.1), (0, y, 7.05), "steel", bevel=0)
        for i in range(10):
            p.box((0.5, 0.42, 0.2), (-6.9 + i * 1.53, y, 6.55), "dark", (0, 0, 0), 0) if i % 2 == 0 else None
    for x in (-7.4, 7.4):
        p.box((0.4, 2.3, 0.7), (x, 0, 6.3), "iron", bevel=0.04)
    p.box((1.3, 1.2, 1.2), (4.2, -1.8, 5.2), "ochre", bevel=0.08)
    p.box((1.1, 0.06, 0.6), (4.2, -2.41, 5.6), "amber", bevel=0)
    ladder(p, 6.0, -2.9, 0.3, 5.2)
    for x in (-5, 5):
        p.box((0.4, 0.2, 0.2), (x, -1.2, 6.1), "amber", bevel=0)
    return p


def trolley():
    """Runs on a gantry; z = 0 is the top of its rails."""
    p = Piece("trolley")
    p.box((1.8, 2.3, 0.45), (0, 0, 0.1), "iron", bevel=0.05)
    p.lathe([(0.35, -0.7), (0.35, 0.7)], (0, 0, 0.8), "steel", 14, (90, 0, 0))
    p.box((0.7, 0.6, 0.6), (0.7, 0.6, 0.5), "blue", bevel=0.05)
    return p


def hook():
    """Hangs from a trolley; z = 0 is the top of what it holds. The ropes are drawn by view/hd/air.gd."""
    p = Piece("hook")
    p.box((0.5, 1.0, 0.45), (0, 0, 0.3), "ochre", bevel=0.05)
    p.lathe([(0.2, -0.3), (0.2, 0.3)], (0, 0, 0.75), "steel", 10, (90, 0, 0))
    p.box((2.6, 1.2, 0.2), (0, 0, 0.06), "ochre", bevel=0.04)
    for x in (-1.2, 1.2):
        for y in (-0.5, 0.5):
            p.box((0.14, 0.14, 0.3), (x, y, -0.16), "dark", bevel=0.02)
    return p


def great_stack():
    p = Piece("great_stack")
    p.box((8.4, 8.4, 1.0), (0, 0, -0.1), "stone", bevel=0.14)
    p.lathe([(3.9, 0.8), (3.7, 3.0), (3.9, 3.2), (3.9, 3.7), (3.3, 4.1)], (0, 0, 0), "stone", 8, spin=R(22.5))
    p.lathe([(2.7, 4.0), (2.2, 9.5), (1.8, 16.2), (2.15, 16.8), (2.15, 17.6), (1.75, 17.7), (1.6, 17.0)], (0, 0, 0), "rust", 20)
    for z, r in ((5.6, 2.55), (7.6, 2.37), (9.6, 2.2), (11.6, 2.08), (13.6, 1.96), (15.4, 1.85)):
        ring(p, r, z, 0.1, 0.2, "iron", 20)
    p.lathe([(2.02, 12.2), (1.97, 13.2)], (0, 0, 0), "bone", 20, caps=False)
    p.lathe([(1.7, 17.2), (0, 17.21)], (0, 0, 0), "ember", 20)
    for i in range(4):
        a = i * 90
        x, y = S(R(a)), -C(R(a))
        q = Piece("t")
        arch(q, 0, 1.5, 2.2, 0, "ember")
        p.add(q, (x * 3.5, y * 3.5, 0.9), a)
        b = R(a + 45)
        p.beam((C(b) * 5.0, S(b) * 5.0, 0.4), (C(b) * 2.7, S(b) * 2.7, 7.2), 0.6, "stone", bevel=0.06)
        p.lathe([(0.5, 0), (0.5, 0.5), (0, 1.9)], (C(b) * 5.0, S(b) * 5.0, 1.0), "iron", 4, spin=R(45))
        p.box((0.3, 0.12, 0.3), (x * 2.2, y * 2.2, 16.95), "ember", (0, 0, a), 0)
    ladder(p, 0, -2.75, 4.0, 9.6)
    return p


def shed(n):
    p = Piece("shed_%s" % "ab"[n], n)
    w, d, h = ((8.0, 4.4, 2.6), (6.0, 4.0, 3.4))[n]
    p.box((w + 0.5, d + 0.5, 0.4), (0, 0, -0.1), "stone", bevel=0.08)
    p.box((w, d, h), (0, 0, 0.2), "dark" if n else "iron", bevel=0)
    f = -d / 2
    for i in range(5):
        x = -w / 2 + i * w / 4
        p.box((0.34, 0.3, h), (x, f, 0.2), "stone", bevel=0.04)
    for i in range(4):
        x = -w / 2 + (i + 0.5) * w / 4
        if (i + n) % 3 == 0:
            p.box((w / 4 - 0.6, 0.12, h - 0.8), (x, f - 0.02, 0.3), "blue" if n else "ochre", bevel=0.03)
            for k in range(5):
                p.box((w / 4 - 0.7, 0.06, 0.05), (x, f - 0.09, 0.6 + k * 0.34), "iron", bevel=0)
        else:
            q = Piece("t")
            arch(q, 0, 0.8, 1.5, 0, "amber" if (i + n) % 3 == 1 else "hollow")
            p.add(q, (x, f - 0.06, 0.9))
    top = h + 0.2
    if n == 0:  # a barrel roof
        o = [(-w / 2 - 0.2, top)] + [(-(w / 2 + 0.2) * C(R(a)), top + 1.3 * S(R(a))) for a in range(15, 180, 15)] + [(w / 2 + 0.2, top)]
        p.prism([(x, z) for x, z in o], d + 0.5, (0, d / 2 + 0.25, 0), "oxide")
        for a in range(15, 180, 30):
            p.box((0.12, d + 0.6, 0.12), (-(w / 2 + 0.2) * C(R(a)), 0, top + 1.3 * S(R(a)) - 0.03), "iron", bevel=0)
        for k in range(25):  # ribs of the sheets
            a = R(8 + k * 6.8)
            p.box((0.06, d + 0.5, 0.06), (-(w / 2 + 0.2) * C(a), 0, top + 1.3 * S(a) - 0.035), "oxide", bevel=0)
        for a, y, m in ((55, 0.9, "steel"), (118, -1.0, "iron"), (140, 1.0, "blue")):
            p.box((1.2, 1.1, 0.05), (-(w / 2 + 0.2) * C(R(a)), y, top + 1.3 * S(R(a)) + 0.02), m, (0, 18 if a < 90 else (-14 if a < 130 else -22), 3), 0.012) if False else p.box((1.2, 1.1, 0.05), (-(w / 2 + 0.2) * C(R(a)), y, top + 1.3 * S(R(a)) + 0.03), m, (0, -math.degrees(math.atan2(1.3 * C(R(a)), (w / 2 + 0.2) * S(R(a)))), 3), 0.012)
        p.box((1.0, 0.9, 0.1), (0.1, -1.1, top + 1.3), "iron", bevel=0.02)  # a hatch, open
        p.box((0.8, 0.7, 0.02), (0.1, -1.1, top + 1.41), "hollow", bevel=0)
        p.box((0.95, 0.06, 0.85), (0.1, -0.68, top + 1.4), "oxide", (-18, 0, 0), 0.015)
        for x in (-1.6, 1.6):
            p.lathe([(0.42, 0), (0.42, 0.5), (0.62, 0.55), (0.1, 0.95), (0, 0.96)], (x, 0, top + 1.1), "steel", 12)
    else:  # two pitches
        _side(p, [(-d / 2 - 0.3, top - 0.1), (0, top + 1.5), (d / 2 + 0.3, top - 0.1)], 0, w + 0.5, "rust", 0.0, 0)
        for i in range(7):
            x = -w / 2 + i * w / 6
            p.beam((x, -d / 2 - 0.3, top), (x, 0, top + 1.55), 0.1, "iron")
            p.beam((x, d / 2 + 0.3, top), (x, 0, top + 1.55), 0.1, "iron")
        for k in range(22):
            x = -w / 2 - 0.1 + k * (w + 0.2) / 21
            for q in (-1, 1):
                p.beam((x, q * (d / 2 + 0.3), top - 0.08), (x, 0, top + 1.52), 0.07, "rust")
        p.box((1.8, 1.0, 0.9), (0.6, 0, top + 1.0), "iron", bevel=0.05)
        p.box((1.6, 0.05, 0.5), (0.6, -0.52, top + 1.2), "amber", bevel=0)
    return p


def silos():
    p = Piece("silos")
    p.box((7.4, 3.0, 0.5), (0, 0, -0.1), "stone", bevel=0.1)
    for i in range(3):
        x = -2.3 + i * 2.3
        for a in (45, 135, 225, 315):
            p.box((0.2, 0.2, 1.6), (x + C(R(a)) * 0.8, S(R(a)) * 0.8, 0.3), "iron", bevel=0.02)
        p.lathe([(0.3, 0.9), (1.0, 1.9), (1.0, 5.4), (0.6, 5.9), (0.2, 6.05), (0, 6.06)], (x, 0, 0), "bone" if i != 1 else "oxide", 16)
        for z in (2.4, 3.8, 5.2):
            ring(p, 1.0, z, 0.05, 0.1, "iron", 16, (x, 0))
        p.box((0.5, 0.5, 0.5), (x, 0, 0.4), "ochre", bevel=0.04)
    p.box((7.2, 0.7, 0.1), (0, 0, 6.1), "steel", bevel=0)
    for s in (-1, 1):
        p.box((7.2, 0.05, 0.05), (0, s * 0.35, 6.8), "ochre", bevel=0)
        for i in range(6):
            p.box((0.05, 0.05, 0.7), (-3.5 + i * 1.4, s * 0.35, 6.15), "ochre", bevel=0)
    ladder(p, 3.45, -0.6, 0.3, 6.1)
    return p


def gasometer():
    p = Piece("gasometer")
    p.lathe([(3.6, 0), (3.6, 0.8), (3.4, 1.0)], (0, 0, 0), "stone", 36)
    p.lathe([(3.1, 0.9), (3.1, 3.9), (2.8, 4.4), (1.6, 4.9), (0, 5.05)], (0, 0, 0), "blue", 36)
    for z in (1.6, 2.7, 3.7):
        ring(p, 3.1, z, 0.05, 0.1, "iron", 36)
    for i in range(10):
        a = R(i * 36)
        p.box((0.2, 0.3, 5.6), (S(a) * 3.45, -C(a) * 3.45, 0.7), "iron", (0, 0, i * 36), 0.03)
    for z in (3.4, 6.2):
        ring(p, 3.45, z, 0.07, 0.12, "iron", 10)
    p.lathe([(0.4, 5.0), (0.4, 5.3), (0, 5.35)], (0, 0, 0), "brass", 12)
    for z in (2.15, 3.2):
        p.rivets([(C(R(q * 9)) * 3.11, S(R(q * 9)) * 3.11, z) for q in range(40)], 0.045)
    for q in range(12):  # seams of the dome
        a = R(q * 30 + 15)
        p.beam((C(a) * 2.8, S(a) * 2.8, 4.42), (C(a) * 1.6, S(a) * 1.6, 4.92), 0.07, "iron")
        p.beam((C(a) * 1.6, S(a) * 1.6, 4.92), (C(a) * 0.4, S(a) * 0.4, 5.06), 0.07, "iron")
    for q in range(10):  # stays between its posts
        a, b = R(q * 36 - 90), R(q * 36 - 54)
        p.beam((C(a) * 3.45, S(a) * 3.45, 3.5), (C(b) * 3.45, S(b) * 3.45, 6.2), 0.07, "steel")
    p.pipe([(1.2, -4.3, 0), (1.2, -4.3, 1.7), (0.95, -2.9, 1.7)], 0.3, "oxide", 10)
    p.lathe([(0.45, -0.05), (0.45, 0.05), (0.34, 0.05), (0.34, -0.05), (0.45, -0.05)], (1.2, -4.75, 1.1), "ochre", 12, (90, 0, 0), caps=False)
    p.box((0.8, 0.8, 0.07), (-1.6, -2.1, 4.52), "steel", (17, 0, 10), 0.01)  # patches
    p.box((0.05, 1.3, 1.0), (-2.62, -1.70, 1.75), "bone", (0, 0, 33), 0.01)
    ladder(p, 0, -3.18, 0.9, 4.3, -30)
    return p


# --- lots ---

def pipe_rack():
    """6 m of pipes on frames, along x."""
    p = Piece("pipe_rack")
    for x in (-1.5, 1.5):
        for y in (-0.8, 0.8):
            p.box((0.2, 0.2, 2.5), (x, y, 0), "iron", bevel=0.02)
        for z in (1.3, 2.3):
            p.box((0.2, 2.1, 0.18), (x, 0, z), "iron", bevel=0.02)
        p.beam((x, -0.8, 0.2), (x, 0.8, 1.3), 0.09, "iron")
    for y, r, m, z in ((-0.6, 0.27, "oxide", 2.48), (0.05, 0.2, "steel", 2.48), (0.62, 0.26, "bone", 2.48), (-0.45, 0.17, "brass", 1.48), (0.35, 0.3, "rust", 1.48)):
        p.pipe([(-3, y, z + r), (3, y, z + r)], r, m, 10, False)
        for x in (-2.9, 0):
            p.lathe([(r, -0.06), (r * 1.25, -0.05), (r * 1.25, 0.05), (r, 0.06)], (x, y, z + r), "iron", 10, (0, 90, 0), caps=False)
    return p


def rack_end():
    p = Piece("rack_end")
    for y, r, m, z in ((-0.6, 0.27, "oxide", 2.48), (0.05, 0.2, "steel", 2.48), (0.62, 0.26, "bone", 2.48), (-0.45, 0.17, "brass", 1.48), (0.35, 0.3, "rust", 1.48)):
        x = -1.6 + (y + 1) * 0.8
        p.pipe([(-3, y, z + r), (x, y, z + r), (x, y, 0.1)], r, m, 10, False)
        p.lathe([(r * 1.9, 0), (r * 1.9, 0.15), (r * 1.1, 0.2)], (x, y, 0), "stone", 10)
    return p


def flatcar(load):
    p = Piece("flat_%s" % load)
    p.box((5.4, 1.7, 0.24), (0, 0, 0.75), "dark", bevel=0.03)
    p.box((5.5, 1.8, 0.08), (0, 0, 0.98), "wood", bevel=0)
    for x in (-1.9, -1.2, 1.2, 1.9):
        for y in (-0.72, 0.72):
            p.lathe([(0.36, -0.07), (0.36, 0.07), (0.1, 0.08), (0, 0.12)], (x, y, 0.38), "steel", 12, (90 if y < 0 else -90, 0, 0))
    for x in (-2.75, 2.75):
        for y in (-0.5, 0.5):
            p.lathe([(0.07, 0), (0.07, 0.25), (0.15, 0.26), (0.15, 0.32)], (x, y, 0.86), "steel", 8, (0, 90 if x > 0 else -90, 0))
    if load == "slabs":
        for i in range(5):
            p.box((1.9, 0.62, 0.24), (-1.3 + (i % 2) * 2.4, -0.36 + 0.72 * (i // 2 % 2), 1.06 + (0.26 if i == 4 else 0)), "ember" if i in (1, 4) else "rust", (0, 0, (i * 7) % 5 - 2), 0.03)
    elif load == "pipes":
        for i, (y, z) in enumerate(((-0.55, 1.3), (0, 1.3), (0.55, 1.3), (-0.28, 1.76), (0.28, 1.76))):
            p.lathe([(0.27, -2.5), (0.27, 2.5), (0.2, 2.5), (0.2, 2.2)], (0, y, z), "steel" if i % 2 else "oxide", 10, (0, 90, 0))
        for x in (-1.6, 1.6):
            p.box((0.1, 1.75, 0.08), (x, 0, 2.03), "iron", bevel=0)
            for y in (-0.88, 0.88):
                p.box((0.1, 0.08, 1.1), (x, y, 1.0), "iron", bevel=0)
    return p


def tanker():
    p = Piece("tanker")
    p.box((5.4, 1.5, 0.22), (0, 0, 0.75), "dark", bevel=0.03)
    p.lathe([(0, -2.55), (0.5, -2.5), (0.82, -2.25), (0.82, 2.25), (0.5, 2.5), (0, 2.55)], (0, 0, 1.75), "bone", 18, (0, 90, 0))
    for x in (-1.7, 0, 1.7):
        p.lathe([(0.82, -0.06), (0.88, -0.05), (0.88, 0.05), (0.82, 0.06)], (x, 0, 1.75), "iron", 18, (0, 90, 0), caps=False)
    p.lathe([(0.83, -0.5), (0.83, 0.5)], (-0.85, 0, 1.75), "oxide", 18, (0, 90, 0), caps=False)
    p.lathe([(0.32, 0), (0.32, 0.35), (0.4, 0.38), (0, 0.48)], (0.6, 0, 2.5), "steel", 12)
    p.box((3.4, 0.5, 0.06), (0.3, 0, 2.56), "steel", bevel=0)
    for x in (-1.9, -1.2, 1.2, 1.9):
        for y in (-0.72, 0.72):
            p.lathe([(0.36, -0.07), (0.36, 0.07), (0.1, 0.08), (0, 0.12)], (x, y, 0.38), "steel", 12, (90 if y < 0 else -90, 0, 0))
    ladder(p, 1.0, -0.95, 0.8, 2.5)
    return p


def transformer():
    p = Piece("transformer")
    p.box((2.6, 1.8, 0.3), (0, 0, -0.05), "stone", bevel=0.06)
    p.box((1.7, 1.0, 1.3), (0, 0, 0.25), "blue", bevel=0.05)
    for s in (-1, 1):
        for i in range(7):
            p.box((0.08, 0.4, 1.0), (-0.66 + i * 0.22, s * 0.68, 0.4), "iron", bevel=0.01)
    for x in (-0.55, 0, 0.55):
        p.lathe([(0.07, 0), (0.15, 0.06), (0.07, 0.12), (0.15, 0.2), (0.07, 0.26), (0.15, 0.34), (0.06, 0.42), (0.06, 0.7), (0, 0.72)], (x, 0, 1.55), "bone", 8)
    p.box((0.3, 0.05, 0.12), (0.5, -0.92, 0.9), "teal", bevel=0)
    return p


def floodlight():
    p = Piece("floodlight")
    p.box((0.9, 0.9, 0.35), (0, 0, -0.05), "stone", bevel=0.05)
    lattice(p, 0.2, 5.6, 0.6, 0.4, 7, "iron", 0.07)
    p.box((1.7, 0.2, 0.16), (0, 0, 5.6), "iron", bevel=0.02)
    for x in (-0.6, 0, 0.6):
        p.box((0.46, 0.3, 0.36), (x, -0.16, 5.72), "dark", (35, 0, 0), 0.04)
        p.box((0.38, 0.04, 0.28), (x, -0.34, 5.64), "amber", (35, 0, 0), 0)
    return p


def ingots():
    p = Piece("ingots")
    r = random.Random(3)
    for k in range(3):
        for i in range(4 - k):
            a = k % 2
            p.box((1.7, 0.36, 0.3) if not a else (0.36, 1.7, 0.3), ((0, -0.66 + i * 0.44, k * 0.31) if not a else (-0.44 + i * 0.44, 0, k * 0.31)), "ember" if (k, i) in ((2, 0), (1, 1), (2, 1)) else "rust", (0, 0, r.uniform(-3, 3)), 0.03)
    return p


def coal():
    """A heap poured from above: small coal, with the large lumps rolled to its foot."""
    p = Piece("coal", 2)
    r = random.Random(6)
    b = bmesh.new()
    bmesh.ops.create_grid(b, x_segments=22, y_segments=18, size=1.0)
    for v in b.verts:
        x, y = v.co.x, v.co.y
        d = min(1.0, math.hypot(x, y))
        v.co = (x * 2.6, y * 2.0, max(-0.12, 1.45 * (1 - d) ** 1.15 + 0.35 * math.exp(-((x - 0.45) ** 2 + (y + 0.25) ** 2) * 9) - 0.1 + r.uniform(-0.07, 0.07) * (1.2 - d)))
    p._take(b, "rubber", (0, 0, 0), (0, 0, 0), 0)
    for i in range(210):
        a, d = r.random() * 6.28, r.random() ** 0.55
        q = r.uniform(0.07, 0.16) + 0.13 * d * r.random()
        p.box((q * 1.3, q, q * 0.9), (C(a) * d * 2.4, S(a) * d * 1.85, 1.40 * (1 - d) ** 1.15 - 0.06), "rubber" if i % 4 else "dark", (r.random() * 90, r.random() * 90, r.random() * 90), 0)
    return p


def slag(n):
    """A heap of slag, still hot in its cracks."""
    import bmesh
    import bpy

    from rocks import block
    p = Piece("slag_%s" % "ab"[n], n)
    r = random.Random(n + 21)
    h = 1.35 + n * 0.3
    p.lathe([(1.9, -0.2), (1.55, h * 0.30), (0.9, h * 0.68), (0, h * 0.86)], (0, 0, 0), "ember", 14, scale=(1.15, 0.9))
    for i in range(52):
        a, d = i * 2.4, (i / 52) ** 0.55
        s = r.uniform(0.7, 1.15) * (1.1 - 0.35 * d)
        b = bmesh.new()
        block(b, r, (C(a) * d * 2.1, S(a) * d * 1.7, h * (1 - d ** 1.5) - 0.12), (s * 1.25, s, s * 0.75), r.random() * 6, 0.35)
        bmesh.ops.bevel(b, geom=[e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.4], offset=0.035, segments=1, affect="EDGES", clamp_overlap=True)
        for f in b.faces:
            f.material_index = kit.NAMES.index("dark" if i % 3 else "stone")
        me = bpy.data.meshes.new("t")
        b.to_mesh(me)
        b.free()
        p.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    return p


def water_tower():
    p = Piece("water_tower")
    for x in (-1.0, 1.0):
        for y in (-1.0, 1.0):
            p.box((0.5, 0.5, 0.3), (x * 1.2, y * 1.2, -0.05), "stone", bevel=0.05)
            p.beam((x * 1.2, y * 1.2, 0.2), (x * 0.9, y * 0.9, 4.2), 0.18, "iron")
    for z in (1.4, 2.8):
        k = 1.2 - z * 0.075
        for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
            p.beam((a[0] * k, a[1] * k, z), (b[0] * k, b[1] * k, z), 0.1, "iron")
            p.beam((a[0] * k, a[1] * k, z), (b[0] * (k - 0.1), b[1] * (k - 0.1), z + 1.4), 0.06, "iron")
    p.lathe([(1.5, 4.1), (1.6, 4.3), (1.6, 6.3), (1.75, 6.35), (0.3, 7.3), (0.12, 7.4), (0, 7.8)], (0, 0, 0), "wood", 16)
    for z in (4.6, 5.3, 6.0):
        ring(p, 1.6, z, 0.03, 0.06, "iron", 16)
    p.pipe([(0, 0, 4.2), (0, 0, 0)], 0.16, "steel", 8, False)
    ladder(p, 0, -1.72, 0.2, 6.3)
    return p


def rope():
    p = Piece("rope")
    p.box((0.07, 0.07, 1.0), (0, 0, -0.5), "dark", bevel=0)
    return p


def trestle():
    """4 m of a light railway through the chasm, along x; z = 0 is the top of its rails, it stands 7 m deep."""
    p = Piece("trestle")
    for y in (-0.55, 0.55):
        p.box((4.0, 0.12, 0.14), (0, y, -0.14), "polish", bevel=0)
        p.box((4.0, 0.22, 0.4), (0, y * 1.2, -0.66), "iron", bevel=0)
    for i in range(6):
        p.box((0.24, 1.9, 0.14), (-1.67 + i * 0.667, 0, -0.27), "wood", (0, 0, (i * 37 % 7) - 3), 0)
    for s in (-1, 1):
        p.beam((0, s * 0.6, -0.6), (0, s * 1.6, -7.4), 0.26, "oxide")
        p.beam((-2.0, s * 0.68, -0.6), (0, s * 0.95, -2.4), 0.13, "iron")
        p.beam((2.0, s * 0.68, -0.6), (0, s * 0.95, -2.4), 0.13, "iron")
    for z in (-2.6, -4.6):
        w = 0.6 + (-z - 0.6) / 6.8
        p.box((0.18, 2 * w, 0.16), (0, 0, z), "iron", bevel=0)
    p.beam((0, -0.92, -2.6), (0, 1.2, -4.6), 0.1, "iron")
    p.beam((0, 0.92, -2.6), (0, -1.2, -4.6), 0.1, "iron")
    return p


def cart():
    """A pot of slag on four wheels, 1.9 m long, along x."""
    p = Piece("cart")
    p.box((1.7, 0.95, 0.2), (0, 0, 0.32), "iron", bevel=0.03)
    for x in (-0.55, 0.55):
        for y in (-0.55, 0.55):
            p.lathe([(0.24, -0.06), (0.24, 0.06)], (x, y, 0.24), "steel", 10, (90, 0, 0))
    for s in (-1, 1):
        p.box((0.24, 0.3, 0.16), (s * 0.95, 0, 0.34), "dark", bevel=0.03)
        p.prism([(-0.3, 0.5), (-0.1, 1.05), (0.1, 1.05), (0.3, 0.5)], 0.1, (0, s * 0.62 + 0.05, 0), "ochre")
    p.lathe([(0.3, 0.52), (0.52, 0.66), (0.66, 1.25), (0.72, 1.27), (0.72, 1.36), (0.6, 1.36), (0.57, 1.24)], (0, 0, 0), "rust", 14, caps=False)
    p.lathe([(0.59, 1.26), (0.3, 1.31), (0, 1.29)], (0, 0, 0), "ember", 14)
    return p


def stoker():
    """An automaton of the works, 1.7 m high, looking along x: a boiler on two wheels that carries a glowing bar before it."""
    p = Piece("stoker")
    for s in (-1, 1):
        p.lathe([(0.42, -0.07), (0.42, 0.07)], (-0.05, s * 0.44, 0.42), "iron", 14, (90, 0, 0))
        p.lathe([(0.16, -0.1), (0.16, 0.1)], (-0.05, s * 0.46, 0.42), "brass", 8, (90, 0, 0))
        p.beam((0.1, s * 0.42, 1.12), (0.42, s * 0.46, 0.86), 0.12, "steel")
        p.beam((0.42, s * 0.46, 0.86), (0.8, s * 0.3, 0.92), 0.1, "steel")
        p.lathe([(0.17, -0.09), (0.17, 0.09)], (0.1, s * 0.42, 1.14), "ochre", 10, (90, 0, 0))
    p.lathe([(0.2, 0.3), (0.36, 0.44), (0.38, 1.1), (0.27, 1.3), (0, 1.36)], (0, 0, 0), "oxide", 14)
    for z in (0.6, 0.98):
        ring(p, 0.38, z, 0.03, 0.05, "iron", 14)
    p.box((0.34, 0.3, 0.26), (0.13, 0, 1.3), "iron", bevel=0.05)
    p.box((0.04, 0.2, 0.09), (0.31, 0, 1.38), "amber", bevel=0)
    p.pipe([(-0.24, 0.12, 1.15), (-0.34, 0.12, 1.3), (-0.34, 0.12, 1.8)], 0.07, "steel", 8, False)
    p.box((0.16, 1.5, 0.16), (0.84, 0, 0.88), "ember", bevel=0.02)
    return p


SETS = {
    "walls2": (lambda: [wall_gate(), wall_boiler(), wall_steam(), wall_ladder(), wall_chute(), wall_broken(), wall_great(), deep_c(), deep_d(), road("plain"), road("patched"), road("torn"), road_pier(), walk()], 2048),
    "steel": (lambda: [blast_furnace(), stove(), pour_stand(), pour_ladle(), trolley(), hook(), rope(), great_stack(), gasometer()], 2048),
    "halls": (lambda: [cast_hall(), gantry(), shed(0), shed(1), silos(), main_pipe()], 2048),
    "lots": (lambda: [pipe_rack(), rack_end(), flatcar("slabs"), flatcar("pipes"), tanker(), transformer(), floodlight(), ingots(), coal(), slag(0), slag(1), water_tower(), trestle(), cart(), stoker()], 2048),
}
if __name__ == "__main__":
    for n in sys.argv[1:] or SETS:
        kit.WEAR = True
        kit.SEAMS = 0.0 if n == "walls2" else 1.4
        bake(n, SETS[n][0](), SETS[n][1])
