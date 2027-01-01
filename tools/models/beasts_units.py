"""The Beasts' units but the first three (beasts.py). What each is known by is in the line above it."""
from beasts_kit import *


def flap(t, bones, size, turns=1, phase=0.0, sweep=0.0, base=0.0):
    """Wings that beat together: up for the left is a positive turn about x."""
    d = {}
    for i, b in enumerate(bones):
        a = base + size * wave(t, turns, phase - 0.08 * i)
        w = sweep * wave(t, turns, phase - 0.25)
        d[b + ".L"], d[b + ".R"] = (a, 0, w), (-a, 0, -w)
    return d


# A fat fly: a banded rust belly that hangs, a dark chest, two red eyes as big as the head, one pair of broad pale wings, thin legs dangling. The team's: the shield on the chest.
def blowfly():
    m = Model("blowfly", "beasts", ground=False)
    m.bone("body", (0.1, 0, 0.85))
    m.bone("belly", (-0.12, 0, 0.8), "body")
    m.bone("head", (0.42, 0, 0.86), "body")
    m.bone("wing.L", (0.12, 0.16, 1.1), "body")
    m.bone("legsF.L", (0.25, 0.12, 0.62), "body")
    m.bone("legsB.L", (0.0, 0.14, 0.6), "body")
    path = [(-0.02, 0.84, 0.22), (-0.16, 0.83, 0.36), (-0.36, 0.77, 0.44), (-0.58, 0.67, 0.45), (-0.8, 0.54, 0.39), (-0.98, 0.41, 0.26), (-1.1, 0.31, 0.1)]
    for i in range(6):
        (x0, z0, r0), (x1, z1, r1) = path[i], path[i + 1]
        a, b = Vector((x0, 0, z0)), Vector((x1, 0, z1))
        r = max(r1, r0 * 0.92)
        q = tube([a, a.lerp(b, 0.1), a.lerp(b, 0.86), a.lerp(b, 1.1)], [r0 * 0.94, r0 * 1.05, r * 1.07, r1 * 0.94], 14, "b_rust", smooth=32)
        q.paint = lambda p, n: ("b_flesh" if n.z < -0.45 else ("b_tan" if n.z > 0.75 else "b_rust"), 0.03)
        m.add(q, bone="belly")
        if i:
            m.add(tube([a.lerp(b, -0.1), a.lerp(b, 0.13)], [r0 * 1.07, r0 * 1.075], 14, "b_chitin", smooth=32), bone="belly")
    for i, (x, z, r) in enumerate(((-0.36, 1.18, 0.05), (-0.6, 1.08, 0.055), (-0.82, 0.9, 0.05))):
        for s in (1, -1):
            m.add(horn([(x, 0.12 * s, z), (x - 0.06, 0.14 * s, z + 0.09), (x - 0.16, 0.15 * s, z + 0.13)], r * 0.7, "b_chitin", 5), bone="belly")
    m.add(ell((0.17, 0, 0.88), (0.33, 0.3, 0.29), "b_chitin", 12, 8).set(lift=0.04), bone="body")
    # The shield, with bristles round it.
    m.add(hull([(0.38, 0.1, 1.06), (0.36, 0.22, 0.98), (0.12, 0.29, 1.03), (0.12, 0.16, 1.2), (-0.12, 0.2, 1.1), (-0.2, 0.0, 1.14), (-0.08, 0.1, 1.2), (0.4, 0.0, 1.1), (0.2, 0.0, 1.23), (0.14, 0.27, 0.93)], bevel=0.022, both=True).team(), bone="body")
    for k in range(10):
        a = math.radians(36 * k + 18)
        m.add(horn([(0.08 + 0.26 * math.cos(a), 0.25 * math.sin(a), 1.06), (0.05 + 0.34 * math.cos(a), 0.34 * math.sin(a), 1.16), (-0.02 + 0.38 * math.cos(a), 0.38 * math.sin(a), 1.25)], 0.022, "ink", 4), bone="body")
    m.add(ell((0.5, 0, 0.84), (0.17, 0.17, 0.18), "b_chitin", 10, 7).set(lift=0.05), bone="head")
    for s in (1, -1):
        m.add(ell((0.55, 0.16 * s, 0.93), (0.18, 0.13, 0.19), n=12, rings=9, smooth=70).glow("#ffa070", "#a8140c", (0.68, 0.24 * s, 1.08), 0.27), bone="head")
        m.add(tube([(0.68, 0.04 * s, 0.98), (0.76, 0.06 * s, 1.04), (0.84, 0.08 * s, 1.0)], [0.018, 0.022, 0.006], 5, "b_chitin"), bone="head")
    m.add(tube([(0.6, 0, 0.76), (0.7, 0, 0.66), (0.74, 0, 0.56)], [0.06, 0.045, 0.06], 7, "b_slate"), bone="head")
    wg = wing((0.12, 0.14, 1.12), (-0.62, 0.98, 1.42), 0.2, 0.26, "b_wing_pale", (8, 4), 0.06, 0.022)
    m.add(both(wg.set(noise=0.02, lift=-0.05), *veins((0.12, 0.14, 1.12), (-0.62, 0.98, 1.42), 0.2, 0.26, "b_wart", 0.015, 4, 0.07, 6)), bone="wing.L")
    for b, x, d in (("legsF.L", 0.3, 0.06), ("legsF.L", 0.18, 0.02), ("legsB.L", 0.05, -0.05)):
        m.add(both(*limb(b, [(x, 0.14, 0.66), (x + d, 0.32, 0.5), (x + d * 1.5, 0.3, 0.24), (x + d * 2.4 - 0.04, 0.34, 0.08)], [0.04, 0.032, 0.024, 0], "b_chitin", "b_chitin", 5)))
    m.add(both(*limb("legsB.L", [(-0.08, 0.14, 0.62), (-0.14, 0.3, 0.42), (-0.2, 0.26, 0.18), (-0.28, 0.3, 0.02)], [0.04, 0.032, 0.024, 0], "b_chitin", "b_chitin", 5)))
    m.info["air"] = True

    def idle(t):
        b = wave(t)
        return {**flap(t, ("wing",), 13, 8, 0, 5, -3), "body": dict(p=(0, 0, 0.04 * b)), "belly": dict(r=(0, 4 * wave(t, 1, -0.15), 0), s=1 + 0.02 * wave(t, 1, 0.2)), "head": (0, 3 * wave(t, 1, 0.2), 9 * wave(t, 1, 0.4)), "legsF.L": (4 * b, 6 * b, 0), "legsF.R": (-4 * b, 6 * b, 0), "legsB.L": (4 * b, 8 * wave(t, 1, 0.2), 0), "legsB.R": (-4 * b, 8 * wave(t, 1, 0.2), 0)}

    def walk(t):
        b = wave(t)
        return {**flap(t, ("wing",), 17, 8, 0, 8), "body": dict(p=(0, 0, 0.03 * b), r=(2 * b, 7, 0)), "belly": (0, -9 + 4 * wave(t, 1, -0.15), 4 * b), "head": (0, -5, 0), "legsF.L": (0, 18 + 5 * b, 0), "legsF.R": (0, 18 + 5 * b, 0), "legsB.L": (0, 24 + 6 * b, 0), "legsB.R": (0, 24 + 6 * b, 0)}

    def attack(t):   # it has no weapon: a start of fright
        k = curve(t, (0, 0), (0.3, 1), (1, 0))
        return {**flap(t, ("wing",), 20, 4, 0, 8), "body": dict(p=(-0.06 * k, 0, 0.07 * k), r=(0, -12 * k, 0)), "belly": (0, -14 * k, 0)}

    def death(t):
        k = t * t
        return {"body": dict(p=(0.1 * t, 0, -0.35 * k), r=(150 * k, 20 * t, 40 * t)), "belly": dict(r=(0, -24 * k, 0), s=1 - 0.15 * k), "wing.L": (40 * k, 0, 40 * k), "wing.R": (30 * k, 0, 20 * k), "legsF.L": (-40 * k, 0, 0), "legsF.R": (40 * k, 0, 0), "legsB.L": (-30 * k, 0, 0), "legsB.R": (30 * k, 0, 0)}
    m.clip("idle", 2.4, idle, True)
    m.clip("walk", 2.0, walk, True)
    m.clip("attack", 0.7, attack, hit=0.2)
    m.clip("death", 1.0, death)
    m.build()


def slim(m, k):
    """Everything drawn in to the middle."""
    for p in m.parts:
        p.scale(1, k, 1)
    m.bones = {n: ((x, y * k, z), up) for n, ((x, y, z), up) in m.bones.items()}


def bat_wing(root, wrist, tips, back, inner, z=0.0, sag=0.05, ramp_="b_flesh", thick=0.02):
    """A skin between fingers: from the wrist to each tip, scalloped between them, then to `back` on the body."""
    w = Vector(wrist)
    ends = [Vector(p) for p in tips] + [Vector(back)]
    rows = []
    for i, e in enumerate(ends):
        rows.append([w.lerp(e, k) + Vector((0, 0, sag * math.sin(math.pi * k))) for k in (0.0, 0.35, 0.7, 1.0)])
        if i < len(ends) - 1:
            f = ends[i + 1]
            mid = (e + f) / 2
            rows.append([w.lerp(w + (mid - w) * 0.76, k) - Vector((0, 0, sag * math.sin(math.pi * k))) for k in (0.0, 0.35, 0.7, 1.0)])
    parts = []
    hub = [r[0] + (Vector(root) - w) * 0.02 * i for i, r in enumerate(rows)]   # no two points in one place
    rows = [[h] + r[1:] for h, r in zip(hub, rows)]
    p = sheet(rows, ramp_, thick, 25)
    parts.append(p)
    q = sheet([[Vector(root), Vector(root).lerp(w, 0.5), w], [Vector(inner), (Vector(back) + w) / 2 * 0.5 + Vector(inner) * 0.5, w + (Vector(back) - w) * 0.03], [Vector(inner) + (Vector(back) - Vector(inner)) * 0.6, Vector(back).lerp(w, 0.3), w + (Vector(back) - w) * 0.06], ], ramp_, thick, 25)
    return parts, q


# What hatches in the den: a pale ringed grub, a brown head, small bone jaws. The team's: a stripe down the back.
def maggot():
    m = Model("maggot", "beasts")
    xs = (0.2, 0.06, -0.08, -0.22, -0.35)
    rs = (0.115, 0.145, 0.15, 0.13, 0.09)
    for i, x in enumerate(xs):
        m.bone(f"ring{i}", (x, 0, 0.1))
    m.bone("head", (0.28, 0, 0.12), "ring0")
    m.bone("jaw.L", (0.4, 0.04, 0.08), "head")
    for i, (x, r) in enumerate(zip(xs, rs)):
        z = r * 0.92
        q = tube([(x + 0.09, 0, z * 0.95), (x + 0.06, 0, z), (x, 0, z), (x - 0.06, 0, z), (x - 0.095, 0, z * 0.95)], [(r * 0.72, r * 0.68), (r * 0.98, r * 0.9), (r * 1.08, r * 1.0), (r * 0.98, r * 0.9), (r * 0.7, r * 0.66)], 14, "b_grub", smooth=50)
        q.v[:, 2] = np.maximum(q.v[:, 2], 0)
        m.add(q.set(lift=-0.07 + 0.05 * (i % 2)), bone=f"ring{i}")
        t = r * 0.42
        m.add(hull([(x + 0.045, t, z + r * 0.93), (x - 0.045, t, z + r * 0.93), (x + 0.055, 0, z + r * 1.0), (x - 0.06, 0, z + r * 1.02), (x + 0.02, t * 0.7, z + r * 1.1), (x - 0.03, t * 0.7, z + r * 1.12), (x + 0.03, t, z + r * 0.7), (x - 0.03, t, z + r * 0.7)], bevel=0.01, both=True).team(), bone=f"ring{i}")
        for s in (1, -1):
            m.add(rock((x, r * 1.03 * s, z * 0.95), (0.018, 0.014, 0.018), i, "b_rust", 0, 7), bone=f"ring{i}")
            m.add(horn([(x + 0.01, r * 0.75 * s, 0.05), (x + 0.02, r * 1.05 * s, 0.03), (x + 0.03, r * 1.12 * s, 0.0)], 0.026, "b_tan", 5), bone=f"ring{i}")
    m.add(hull([(0.27, 0.085, 0.06), (0.27, 0.09, 0.16), (0.3, 0.04, 0.225), (0.4, 0.07, 0.16), (0.41, 0.06, 0.06), (0.44, 0.02, 0.13)], "b_rust", 0.014, both=True).set(lift=0.03), bone="head")
    m.add(both(eye((0.385, 0.066, 0.155), (0.03, 0.026), (0.8, 1, 0.6))), bone="head")
    m.add(both(horn([(0.41, 0.045, 0.08), (0.49, 0.06, 0.07), (0.53, 0.015, 0.05)], 0.026, n=6)), bone="jaw.L")
    m.add(horn([(-0.4, 0, 0.1), (-0.46, 0, 0.15), (-0.47, 0, 0.21)], 0.035, "b_rust", 6), bone="ring4")
    slim(m, 1.08)
    m.info["stride"] = 0.16

    def crawl(t, a):
        d = {f"ring{i}": dict(p=(a * 0.25 * wave(t, 1, 0.17 * i), 0, a * 0.3 * (1 + wave(t, 1, 0.17 * i + 0.25))), s=1 + 0.35 * a * wave(t, 1, 0.17 * i)) for i in range(5)}
        return d

    def idle(t):
        d = crawl(t, 0.09)
        d.update({"head": (0, 6 * wave(t, 1, 0.2), 16 * wave(t, 1, 0.4)), "jaw.L": (0, 0, 12 * max(0, wave(t, 3))), "jaw.R": (0, 0, -12 * max(0, wave(t, 3)))})
        return d

    def attack(t):
        k = curve(t, (0, 0), (0.3, 1), (1, 0))
        return {"ring0": dict(p=(0.05 * k, 0, 0.05 * k), r=(0, -16 * k, 0)), "jaw.L": (0, 0, 36 * k), "jaw.R": (0, 0, -36 * k)}

    def death(t):
        k = curve(t, (0, 0), (0.8, 1))
        return {**{f"ring{i}": dict(s=(1 + 0.1 * k, 1 + 0.2 * k, 1 - 0.65 * k), r=(0, 0, 10 * k * (i - 2))) for i in range(5)}, "head": (30 * k, 10 * k, 0)}
    m.clip("idle", 2.0, idle, True)
    m.clip("walk", 0.8, lambda t: {**crawl(t, 0.17), "head": (0, 0, 8 * wave(t))}, True)
    m.clip("attack", 0.5, attack, hit=0.15)
    m.clip("death", 0.7, death)
    m.build()


UNITS = (blowfly, 
         maggot, pack_alpha)
