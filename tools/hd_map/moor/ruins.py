"""What people left on the moor, in stone: python3.13 tools/hd_map/moor/ruins.py [walls|abbey]. wall_* hold up high ground, 3 m wide and
2 m high, faces to the camera; quay_* the edge of water, their top at 1.75; the rest stands free on z = 0."""
import math
import random
import sys

import sculpt
from sculpt import HEWN, Matrix, Vector, bmesh, bpy, hewn, limb, masonry, smooth_stone

import kit


def put(bm, other, at=(0, 0, 0), turn=0.0, tip=0.0):
    other.transform(Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tip), 4, "Y"))
    me = bpy.data.meshes.new("t")
    other.to_mesh(me)
    other.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    return bm


def course(bm, r, x0, x1, z, t, y, deep, l=(0.45, 0.95), out=0.03, skip=None, gap=0.075):
    x = x0
    while x < x1 - 0.05:
        w = r.uniform(*l)
        if x1 - x - w < l[0] * 0.6:
            w = x1 - x
        c = x + w / 2
        if skip is None or not skip(c, z + t / 2, w):
            hewn(bm, r, (c, y + r.uniform(-out, out), z + t / 2), (w - gap, deep, t - gap), r.gauss(0, 0.012), 0.012, 0.18, 0.045)
        x += w


def face(seed, w, h, low=-0.3, deep=0.7, batter=0.06, skip=None, y=0.35, t=(0.26, 0.44), top=None, core=True, l=(0.45, 0.95)):
    """A wall of hewn blocks; `top(x)` is where it is broken off."""
    r = random.Random(seed)
    bm = bmesh.new()
    z = low
    off = lambda c, q, w_: (skip is not None and skip(c, q, w_)) or (top is not None and q > top(c))
    while z < h - 0.1:
        k = min(r.uniform(*t), h - z)
        if h - z - k < 0.14:
            k = h - z
        course(bm, r, -w / 2, w / 2, z, k, y + batter * max(0, z), deep, l, skip=off)
        z += k
    if core:
        n = max(2, round(w / 0.5))
        for i in range(n):  # what one sees through the joints
            x = -w / 2 + (i + 0.5) * w / n
            hh = min(h, top(x) if top else h) - 0.12
            if skip is None or not any(skip(x, q, 0.5) for q in (0.5, 1.0, 1.5, 2.5, 3.5)):
                hewn(bm, r, (x, y + 0.05 + batter * hh / 2, (hh + low) / 2), (w / n + 0.05, deep - 0.12, hh - low), 0, 0, 0, 0)
    return bm


def cope(bm, seed, w, z, y=0.32, deep=0.85, t=0.2):
    r = random.Random(seed)
    x = -w / 2
    while x < w / 2 - 0.1:  # slabs, some gone, some slid
        l = min(r.uniform(0.45, 1.05), w / 2 - x)
        if r.random() > 0.24:
            hewn(bm, r, (x + l / 2, y + r.uniform(-0.09, 0.07), z + t / 2 + r.uniform(-0.03, 0.05)), (l - 0.06, deep * r.uniform(0.75, 1.0), t * r.uniform(0.8, 1.25)), r.gauss(0, 0.09), 0.07, 0.75, 0.13)
        else:
            hewn(bm, r, (x + l * 0.4, y + 0.1, z + 0.02), (l * 0.5, deep * 0.45, t), r.random() * 3, 0.2, 0.9, 0.2)
        x += l
    return bm


def arch_ring(bm, r, w, spring, y, deep, t=0.34, k=6, sharp=1.05, x0=0.0):
    """Voussoirs of a pointed arch."""
    rad = w * sharp
    for s in (-1, 1):
        cx = s * (w / 2 - rad)
        end = math.acos((rad - w / 2) / rad)
        for i in range(k):
            a = end * (i + 0.5) / k
            q = rad + t / 2
            at = (x0 + cx + s * math.cos(a) * q, y, spring + math.sin(a) * q)
            b = bmesh.new()
            hewn(b, r, (0, 0, 0), (t, deep, end * q / k - 0.03), 0, 0, 0.1, 0.03)
            b.transform(Matrix.Translation(at) @ Matrix.Rotation(-s * a, 4, "Y"))
            put(bm, b)
    top = spring + math.sqrt(rad * rad - (rad - w / 2) ** 2)
    hewn(bm, r, (x0, y - 0.03, top + t * 0.55), (0.26, deep + 0.06, t * 1.2), 0, 0, 0.2, 0.05)
    return top


def lancet_hole(x0, w, sill, spring, sharp=1.05):
    rad = w * sharp

    def f(x, z, wide):
        x = abs(x - x0)
        if z < sill or x > w / 2 + 0.05:
            return False
        if z < spring:
            return x < w / 2 + wide * 0.25
        return math.hypot(x + rad - w / 2, z - spring) < rad + 0.15
    return f


def wall_a():
    return cope(face(1, 3.0, 1.82), 1, 3.0, 1.82)


def wall_b():  # with a buttress
    bm = cope(face(2, 3.0, 1.82), 2, 3.0, 1.82)
    r = random.Random(2)
    for z, d in ((-0.3, 0.42), (0.2, 0.40), (0.62, 0.34), (1.0, 0.26), (1.32, 0.18)):
        hewn(bm, r, (0.1, -d / 2 + 0.12, z + 0.24), (0.62, d + 0.2, 0.46), 0.02, 0.01, 0.2, 0.05)
    return bm


def wall_c():  # a drain in a pointed arch
    r = random.Random(3)
    hole = lancet_hole(0, 0.95, -1, 0.55)
    bm = face(3, 3.0, 1.82, skip=hole)
    arch_ring(bm, r, 0.95, 0.55, 0.28, 0.75, 0.26, 4)
    hewn(bm, r, (0, 0.62, 0.7), (1.3, 0.3, 2.0), 0, 0, 0, 0)
    for x in (-0.24, 0, 0.24):
        limb(bm, [Vector((x, 0.30, -0.3)), Vector((x, 0.30, 1.15))], [0.045, 0.045], 7)
    return cope(bm, 3, 3.0, 1.82)


def wall_d():  # fallen in, earth and stones slid out
    r = random.Random(4)
    top = lambda x: 1.9 - 1.25 * max(0, 1 - abs(x - 0.2) / 0.95) + 0.1 * math.sin(x * 9)
    bm = face(4, 3.0, 2.0, top=top)
    for i in range(12):
        s = r.uniform(0.22, 0.46)
        hewn(bm, r, (0.2 + r.gauss(0, 0.45), r.uniform(-0.25, 0.4), s * 0.3 + 0.5 * r.random() * (i % 2)), (s * 1.5, s, s * 0.8), r.random() * 6, 0.35, 0.3, 0.08)
    for i in range(6):
        hewn(bm, r, (0.2 + r.gauss(0, 0.4), 0.7, 0.9 + 0.15 * i), (0.8, 0.8, 0.5), r.random() * 6, 0.2, 0.7, 0.2)
    return bm


def wall_short():
    return cope(face(5, 1.0, 1.82), 5, 1.0, 1.82)


def pier():  # at a bend
    r = random.Random(6)
    bm = bmesh.new()
    z = -0.3
    while z < 1.8:
        t = r.uniform(0.34, 0.46)
        w = 1.12 - 0.05 * z
        for sx in (-1, 1):
            hewn(bm, r, (sx * w / 4, 0.15, z + t / 2), (w / 2 - 0.03, w, t - 0.035), 0, 0.01, 0.2, 0.05)
        z += t
    hewn(bm, r, (0, 0.15, z + 0.09), (1.28, 1.28, 0.22), 0.02, 0.01, 0.2, 0.05)
    hewn(bm, r, (0, 0.15, z + 0.30), (0.86, 0.86, 0.24), 0.03, 0.01, 0.3, 0.12)
    return bm


def quay_a():
    return cope(face(7, 3.0, 1.6, low=-0.2), 7, 3.0, 1.55)


def quay_b():
    r = random.Random(8)
    bm = cope(face(8, 3.0, 1.6, low=-0.2, top=lambda x: 1.7 - 0.6 * max(0, 1 - abs(x + 0.7) / 0.6)), 8, 1.7, 1.55)
    hewn(bm, r, (0.9, -0.05, 1.05), (0.24, 0.3, 0.24), 0, 0, 0.1, 0.05)
    return bm


def footing(seed, long, gap=None):
    """What is left of a wall where one walks: a course or two, no higher than 0.3 m."""
    r = random.Random(seed)
    bm = bmesh.new()
    x = -long / 2
    while x < long / 2:
        l = r.uniform(0.32, 0.7)
        if gap is None or abs(x + l / 2 - gap) > 0.45:
            for y in (-0.19, 0.19):
                if r.random() < 0.86:
                    h = r.uniform(0.20, 0.31) if r.random() < 0.7 else 0.13
                    hewn(bm, r, (x + l / 2 + r.uniform(-0.04, 0.04), y + r.uniform(-0.05, 0.05), h / 2 - 0.1), (l * 0.9, 0.36, h + 0.18), r.gauss(0, 0.12), 0.03, 0.7, 0.12)
        x += l
    for i in range(int(long * 2)):
        s = r.uniform(0.12, 0.26)
        hewn(bm, r, (r.uniform(-long / 2, long / 2), r.choice((-1, 1)) * r.uniform(0.45, 1.0), s * 0.2), (s * 1.4, s, s * 0.8), r.random() * 6, 0.3, 0.6, 0.14)
    return bm


def rubble(seed, n, spread):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        s = r.uniform(0.18, 0.5)
        a, d = r.random() * 6.28, abs(r.gauss(0, spread * 0.5))
        hewn(bm, r, (math.cos(a) * d, math.sin(a) * d * 0.7, max(0, spread * 0.45 - d * 0.5) * r.random() + s * 0.22), (s * 1.6, s, s * 0.75), r.random() * 6, 0.3, 0.25, 0.07)
    return bm


# --- the abbey ---

def nave():
    """Six metres of its side wall, two windows, the top broken."""
    r = random.Random(11)
    a, b = lancet_hole(-1.5, 1.15, 1.3, 2.7), lancet_hole(1.5, 1.15, 1.3, 2.7)
    top = lambda x: 5.0 - 1.5 * max(0, (x + 0.2) / 3.0) ** 1.6 + 0.3 * math.sin(x * 5)
    bm = face(11, 6.0, 5.4, deep=0.75, skip=lambda x, z, w: a(x, z, w) or b(x, z, w), top=top, t=(0.32, 0.5), batter=0.0, l=(0.5, 1.1), core=False)
    for x in (-1.5, 1.5):
        arch_ring(bm, r, 1.15, 2.7, 0.33, 0.85, 0.26, 5, x0=x)
        hewn(bm, r, (x, 0.28, 1.25), (1.5, 0.95, 0.2), 0, 0, 0.1, 0.04)
    limb(bm, [Vector((-1.5, 0.35, 1.3)), Vector((-1.5, 0.35, 3.0)), Vector((-1.75, 0.35, 3.5))], [0.07, 0.06, 0.06], 7)
    limb(bm, [Vector((-1.5, 0.35, 2.9)), Vector((-1.25, 0.35, 3.5))], [0.06, 0.06], 7)
    for x in (-3.0, 0.0, 3.0):  # buttresses in steps
        h = min(4.2, top(x) - 0.4)
        z = -0.3
        while z < h:
            d = 1.0 if z < 1.5 else (0.75 if z < 2.8 else 0.5)
            hewn(bm, r, (x, 0.0 - d / 2 + 0.2, z + 0.24), (0.7, d + 0.3, 0.46), 0, 0.01, 0.2, 0.05)
            z += 0.48
    return bm


def gable():
    """The great window at the end of the nave."""
    r = random.Random(12)
    big = lancet_hole(0, 3.3, 1.7, 3.6)
    top = lambda x: min(8.6 - abs(x) * 1.35, 9) - (2.2 * max(0, (x - 0.9) / 2.8)) + 0.25 * math.sin(x * 6)
    bm = face(12, 7.4, 8.6, deep=0.9, skip=big, top=top, t=(0.36, 0.54), batter=0.0, l=(0.55, 1.2), core=False)
    crown = arch_ring(bm, r, 3.3, 3.6, 0.33, 1.05, 0.36, 8)
    hewn(bm, r, (0, 0.25, 1.62), (3.9, 1.2, 0.24), 0, 0, 0.1, 0.03)
    # tracery, half of it left
    for x, h in ((-0.82, 4.4), (0.0, 5.2), (0.82, 2.7)):
        limb(bm, [Vector((x, 0.33, 1.7)), Vector((x, 0.33, h))], [0.10, 0.09], 8)
    for x, sgn in ((-1.23, 1), (-0.41, 1), (0.41, 1)):
        for s in (-1, 1):
            if x > 0 and s > 0:
                continue
            limb(bm, [Vector((x + s * 0.41, 0.33, 3.5)), Vector((x + s * 0.34, 0.33, 3.95)), Vector((x, 0.33, 4.4))], [0.08, 0.075, 0.075], 7)
    ring = [Vector((-0.45 + 0.52 * math.cos(a * 0.6283), 0.33, 5.1 + 0.52 * math.sin(a * 0.6283))) for a in range(11)]
    limb(bm, ring, [0.075] * 11, 7)
    for x in (-3.5, 3.5):
        z = -0.3
        while z < (5.6 if x < 0 else 3.6):
            d = 1.5 if z < 2 else (1.1 if z < 3.8 else 0.8)
            hewn(bm, r, (x, 0.35 - d / 2 + 0.3, z + 0.25), (0.95, d + 0.5, 0.48), 0, 0.01, 0.2, 0.05)
            z += 0.5
    return bm


def gate():
    r = random.Random(13)
    bm = bmesh.new()
    for s in (-1, 1):
        z = -0.3
        while z < 2.5:
            t = r.uniform(0.34, 0.48)
            hewn(bm, r, (s * 1.55, 0, z + t / 2), (0.75 - 0.03 * z, 0.8, t - 0.03), 0, 0.012, 0.2, 0.05)
            z += t
        hewn(bm, r, (s * 1.5, 0, 2.62), (1.0, 1.0, 0.2), 0, 0, 0.1, 0.04)
    arch_ring(bm, r, 2.45, 2.72, 0, 0.72, 0.42, 6, 0.95)
    return bm


def column(h, broken):
    r = random.Random(int(h * 10))
    bm = bmesh.new()
    hewn(bm, r, (0, 0, 0.0), (1.25, 1.25, 0.5), 0, 0, 0.15, 0.03)
    z = 0.25
    while z < h:
        t = r.uniform(0.6, 0.85)
        limb(bm, [Vector((r.uniform(-0.02, 0.02), 0, z)), Vector((0, 0, z + 0.05)), Vector((0, 0, z + t - 0.09)), Vector((0, 0, z + t - 0.03))], [0.36, 0.41, 0.41, 0.36], 14)
        for a in range(4):
            q = a * 1.5708 + 0.785
            limb(bm, [Vector((math.cos(q) * 0.38, math.sin(q) * 0.38, z)), Vector((math.cos(q) * 0.38, math.sin(q) * 0.38, z + t - 0.03))], [0.12, 0.12], 8)
        z += t
    if broken:
        hewn(bm, r, (0.08, 0, z), (0.7, 0.75, 0.5), 0.4, 0.4, 0.9, 0.2)
    else:
        limb(bm, [Vector((0, 0, z - 0.02)), Vector((0, 0, z + 0.28))], [0.46, 0.72], 12)
        hewn(bm, r, (0.03, 0, z + 0.36), (1.25, 1.2, 0.26), 0.05, 0.03, 1.0, 0.16)
        for i in range(4):  # the springing of a vault that fell
            hewn(bm, r, (r.uniform(-0.3, 0.3), r.uniform(-0.25, 0.3), z + 0.55 + 0.1 * i), (0.5, 0.42, 0.34), r.random() * 6, 0.25, 0.8, 0.16)
    return bm


def fallen():
    r = random.Random(15)
    bm = bmesh.new()
    x = -1.9
    for t in (0.8, 0.75, 0.9, 0.7):
        a = r.gauss(0, 0.13)
        limb(bm, [Vector((x, r.uniform(-0.06, 0.06), 0.30)), Vector((x + t * 0.92, a * t, 0.28))], [0.42, 0.42], 14)
        x += t + r.uniform(0.02, 0.25)
    return bm


# --- graves ---

def grave(seed, kind):
    r = random.Random(seed)
    bm = bmesh.new()
    if kind == "round":
        pts = [Vector((x, y, -0.3)) for x in (-0.36, 0.36) for y in (-0.09, 0.09)]
        for i in range(9):
            a = math.pi * i / 8
            pts += [Vector((math.cos(a) * 0.38, y, 0.72 + math.sin(a) * 0.38)) for y in (-0.08, 0.08)]
        sculpt.hull(bm, pts)
    elif kind == "gable":
        sculpt.hull(bm, [Vector((x, y, z)) for y in (-0.10, 0.10) for x, z in ((-0.33, -0.3), (0.33, -0.3), (0.30, 0.85), (-0.30, 0.85), (0, 1.25))])
        hewn(bm, r, (0, 0, 0.02), (0.95, 0.42, 0.24), 0, 0, 0.1, 0.04)
    elif kind == "wheel":  # a stone ring on a shaft
        hewn(bm, r, (0, 0, 0.45), (0.28, 0.2, 1.5), 0, 0, 0.1, 0.05)
        limb(bm, [Vector((0.36 * math.cos(a * 0.5236), 0, 1.36 + 0.36 * math.sin(a * 0.5236))) for a in range(13)], [0.095] * 13, 8)
        hewn(bm, r, (0, 0, 1.36), (0.16, 0.14, 0.7), 0, 0, 0, 0.03)
        hewn(bm, r, (0, 0, 0.05), (0.75, 0.5, 0.3), 0, 0, 0.1, 0.05)
    elif kind == "tomb":
        hewn(bm, r, (0, 0, 0.05), (2.3, 1.2, 0.3), 0, 0, 0.1, 0.02)
        hewn(bm, r, (0, 0, 0.48), (1.9, 0.85, 0.65), 0, 0, 0.05, 0.02)
        hewn(bm, r, (0.12, -0.06, 0.88), (2.15, 1.05, 0.2), 0.10, 0.03, 0.15, 0.03)
    bm.transform(Matrix.Rotation(r.gauss(0, 0.07), 4, "Y") @ Matrix.Rotation(r.gauss(0, 0.08), 4, "X"))
    return bm


def mourner():
    """A hooded figure leaning on a sword."""
    r = random.Random(16)
    bm = bmesh.new()
    hewn(bm, r, (0, 0, 0.2), (1.15, 1.15, 0.95), 0, 0, 0.1, 0.03)
    hewn(bm, r, (0, 0, 0.72), (0.92, 0.92, 0.16), 0, 0, 0.1, 0.03)
    limb(bm, [Vector((0, 0.03, 0.75)), Vector((0, 0.02, 1.2)), Vector((0, 0.02, 1.8)), Vector((0, 0.0, 2.15)), Vector((0, -0.03, 2.35))], [0.40, 0.33, 0.27, 0.31, 0.14], 12, 0.85)
    for a in range(9):  # folds
        q = a * 0.698
        limb(bm, [Vector((math.cos(q) * 0.38, math.sin(q) * 0.33, 0.75)), Vector((math.cos(q) * 0.25, math.sin(q) * 0.2, 1.75))], [0.07, 0.03], 6)
    limb(bm, [Vector((0, 0.02, 2.28)), Vector((0, -0.05, 2.48)), Vector((0, -0.04, 2.64)), Vector((0, 0.03, 2.76))], [0.17, 0.19, 0.16, 0.05], 10)
    for s in (-1, 1):
        limb(bm, [Vector((s * 0.30, 0, 2.12)), Vector((s * 0.36, -0.16, 1.82)), Vector((s * 0.06, -0.36, 1.66))], [0.12, 0.11, 0.07], 8)
    limb(bm, [Vector((0, -0.38, 0.76)), Vector((0, -0.38, 1.75))], [0.045, 0.055], 6)
    hewn(bm, r, (0, -0.38, 1.52), (0.42, 0.09, 0.09), 0, 0, 0, 0.02)
    return bm


def span():
    """Four metres of an old bridge's side: a low arch, its road and a parapet. The road is at z = 0, what is walked on lies behind."""
    r = random.Random(18)
    hole = lambda x, z, w: math.hypot(x / 1.45, (z + 2.2) / 1.5) < 1
    bm = face(18, 4.0, -0.25, low=-2.3, deep=0.6, skip=hole, batter=0, t=(0.26, 0.4), y=0.30, core=False)
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        b = bmesh.new()
        hewn(b, r, (0, 0, 0), (0.30, 0.72, 0.5), 0, 0, 0.1, 0.03)
        b.transform(Matrix.Translation((math.cos(a) * 1.6, 0.28, -2.2 + math.sin(a) * 1.65)) @ Matrix.Rotation(math.pi / 2 - a, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "Y"))
        put(bm, b)
    course(bm, r, -2, 2, -0.26, 0.2, 0.26, 0.85, (0.6, 1.0), 0.02)
    course(bm, r, -2, 2, -0.06, 0.34, 0.24, 0.42, (0.5, 0.9), 0.02)
    course(bm, r, -2, 2, 0.28, 0.18, 0.24, 0.54, (0.7, 1.1), 0.02)
    return bm


SETS = {
    "walls": lambda: [("wall_a", wall_a(), 560, masonry, 0.028), ("wall_b", wall_b(), 640, masonry, 0.028), ("wall_c", wall_c(), 720, masonry, 0.028), ("wall_d", wall_d(), 760, masonry, 0.028), ("short", wall_short(), 240, masonry, 0.028), ("pier", pier(), 420, masonry, 0.028),
                      ("quay_a", quay_a(), 480, masonry, 0.028), ("quay_b", quay_b(), 480, masonry, 0.028), ("rubble_a", rubble(21, 16, 1.0), 520, masonry), ("rubble_b", rubble(22, 9, 0.7), 320, masonry), ("footing_a", footing(41, 3.6), 520, masonry, 0.028), ("footing_b", footing(42, 3.0, 0.3), 460, masonry, 0.028), ("footing_c", footing(43, 1.8), 300, masonry, 0.028), ("span", span(), 900, masonry, 0.028),
                      ("grave_round", grave(1, "round"), 150, smooth_stone, 0.025), ("grave_gable", grave(2, "gable"), 170, smooth_stone, 0.025), ("grave_wheel", grave(3, "wheel"), 360, smooth_stone, 0.025), ("tomb", grave(4, "tomb"), 260, smooth_stone, 0.028), ("mourner", mourner(), 1000, smooth_stone, 0.022)],
    "abbey": lambda: [("nave", nave(), 2400, masonry, 0.045), ("gable", gable(), 3400, masonry, 0.05), ("gate", gate(), 1000, masonry), ("column", column(3.6, False), 800, masonry), ("column_broken", column(1.7, True), 560, masonry), ("column_fallen", fallen(), 520, masonry)],
}
for s in sys.argv[1:] or SETS:
    sculpt.begin()
    sculpt.bake(s, SETS[s](), HEWN)
