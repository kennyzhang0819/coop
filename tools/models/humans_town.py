"""The Humans' town. Every house carries the sign of its trade, far too big, where the camera sees it: on the roof or
leaning in front. Gates look at the camera (-y here)."""
import math

from humans import CYAN, WHITE, gem, ring
from humans_air import hoop
from humans_units import FIRE, HOT, block, plume, rod
from kit import *

ramp("stone", "#33343f #51535f #757883 #9a9da5 #cfd1d2")
ramp("brick", "#3a2420 #57372f #7a5044 #9a6c5a #c09882")
ramp("teal", "#0b3a48 #125a6a #1e8290 #48b3b4 #a8e8dc")
AMBER = "#ffb52e"


def oblong(cx, cy, x, y, z0, z1, r="stone", bevel=0.035, top=(1, 1)):
    return box(x, y, z1 - z0, r, bevel, top).move(cx, cy, z0)


def base(m, b, r="mech_dark", h=0.14, cut=0.3, step=True):
    a = b / 2 - 0.03
    for k, (s, z0, z1) in enumerate(((a, 0, h), (a - 0.12, h, h + 0.08)) if step else ((a, 0, h),)):
        c = cut
        o = [(-s, -s + c), (-s + c, -s), (s - c, -s), (s, -s + c), (s, s - c), (s - c, s), (-s + c, s), (-s, s - c)]
        m.add(slab(o, z1 - z0, r, 0.035, plane="xy").move(z=(z0 + z1) / 2).set(lift=0.06 * k), bone="root")
    return h + (0.08 if step else 0)


def tiles(cx, cy, x, y, z0, z1, rows=4, cols=6, r=None, seed=1):
    """A ridge roof along x: tiles in rows, no two of one tone; without a ramp they are the team's."""
    rnd = random.Random(seed)
    out = []
    for q in (1, -1):
        for i in range(rows):
            a, b = i / rows, (i + 1.18) / rows
            for k in range(cols + (i % 2)):
                u0 = -x / 2 + x * (k - 0.5 * (i % 2)) / cols
                u1 = min(x / 2, u0 + x / cols - 0.012)
                u0 = max(-x / 2, u0)
                ya, yb = q * (y / 2) * (1 - a), q * (y / 2) * (1 - min(1, b))
                za, zb = z0 + (z1 - z0) * a, z0 + (z1 - z0) * min(1, b)
                p = hull([(cx + u0, cy + ya, za + 0.045), (cx + u1, cy + ya, za + 0.045), (cx + u0, cy + yb, zb), (cx + u1, cy + yb, zb), (cx + u0, cy + ya, za - 0.03), (cx + u1, cy + ya, za - 0.03), (cx + u0, cy + yb, zb - 0.05), (cx + u1, cy + yb, zb - 0.05)], r or "white", 0)
                if not r:
                    p.team()
                out.append(p.set(lift=rnd.uniform(-0.14, 0.12)))
    return out


def gable(cx, cy, x, y, z0, z1, r):
    """The two ends under a ridge roof."""
    return hull([(cx + s * x / 2, cy + q * y / 2, z0) for s in (1, -1) for q in (1, -1)] + [(cx + s * x / 2, cy, z1) for s in (1, -1)], r, 0.02)


def window(at, w, h, hot="#fff0b0", cold=AMBER, turn=0, frame="gold"):
    """A lit pointed window in a wall that looks at the camera; turn in degrees for the other walls."""
    o = [(-w / 2, 0), (-w / 2, h * 0.65), (0, h), (w / 2, h * 0.65), (w / 2, 0)]
    f = slab([(x * 1.35, z * 1.16 - h * 0.08) for x, z in o], 0.05, frame, 0.01)
    g = slab(o, 0.075, bevel=0).glow(hot, cold, (0, 0, h * 0.5), h * 0.7)
    back = g.flat_glow
    out = []
    for p in (f, g):
        out.append(p.rot("z", turn).move(*at))
    m = np.array(Matrix.Rotation(math.radians(-turn), 3, "Z"))
    g.flat_glow = lambda q: back(m @ (np.array(q) - np.array(at)))
    return out


def barrel(at, r=0.2, h=0.46, turn=0, sign=True):
    out = [lathe([(0, r * 0.78), (h * 0.25, r * 0.97), (h * 0.5, r), (h * 0.75, r * 0.97), (h, r * 0.78), (h, r * 0.66), (h * 0.95, 0)], 10, "wood", axis="z", smooth=40).set(lift=0.06)]
    for z in (h * 0.2, h * 0.8):
        out.append(ring((0, 0, z), r * 1.02, h * 0.1, 10, "mech_pale", "z", r * 0.85))
    if sign:
        out += [block((0, -r * 1.0, h * 0.5), (0.035, 0.03, h * 0.34), bevel=0).glow("#8ff2ee"), block((0, -r * 1.0, h * 0.52), (h * 0.27, 0.03, 0.035), bevel=0).glow("#8ff2ee")]
    return [p.rot("z", turn).move(*at) for p in out]


def ruin(m, main, loose=(), deep=1.5, tilt=5, seconds=1.6, gone=()):
    """A house falls in on itself: the walls sink, what is loose flies off and rolls."""
    def fn(t):
        k = curve(t, (0.1, 0), (1, 1)) ** 1.3
        d = {main: dict(p=(0, 0, -deep * k), r=(tilt * k, -tilt * 0.8 * k, 3 * k))}
        for i, b in enumerate(loose):
            at, _ = m.bones[b]
            a = math.atan2(at[1], at[0]) if abs(at[0]) + abs(at[1]) > 0.2 else 1.1 + 2.2 * i
            f = curve(t, (0, 0), (0.75, 1))
            up = 0.6 * math.sin(math.pi * min(1, f))
            d[b] = dict(p=(0.35 * math.cos(a) * f, 0.35 * math.sin(a) * f, up - at[2] * 0.9 * f - 0.4 * max(0, t - 0.75) * 4), r=(-55 * math.sin(a) * f, 55 * math.cos(a) * f, 20 * f), s=1 - 0.4 * f)
        for b in gone:
            d[b] = dict(s=max(0.01, 1 - 1.6 * t))
        return d
    m.clip("death", seconds, fn)


def cellar():
    m = Model("cellar", "humans")
    m.bone("house", (0, 0, 0))
    m.bone("lock", (0, -0.42, 0.62), "house")
    z = base(m, 2, "stone", 0.1, 0.22)
    # A vaulted lid of oak in the ground, iron bands, a tarpaulin in the team's colour.
    lid = tube([(-0.72, 0, z - 0.1), (0.72, 0, z - 0.1)], [(0.5, 0.5)] * 2, 12, "wood", smooth=25)
    lid.warp(lambda x, y, q: (x, y, max(q, z - 0.02)))
    m.add(lid.set(lift=0.02), bone="house")
    for x in (-0.66, -0.3, 0.3, 0.66):
        b = tube([(x - 0.045, 0, z - 0.1), (x + 0.045, 0, z - 0.1)], [(0.53, 0.53)] * 2, 12, "mech_pale", smooth=25).warp(lambda x, y, q: (x, y, max(q, z - 0.02)))
        m.add(b, bone="house")
    t = tube([(-0.24, 0, z - 0.1), (0.24, 0, z - 0.1)], [(0.55, 0.545)] * 2, 12, smooth=25).warp(lambda x, y, q: (x, y, max(q, z + 0.12 + 0.04 * math.sin(x * 25))))
    m.add(t.team(), bone="house")
    m.add(both(oblong(0, 0.53, 1.62, 0.12, z - 0.02, z + 0.1, "stone")), bone="house")
    m.add(block((0, -0.56, 0.5), (0.24, 0.12, 0.22), "gold", 0.03), tube([(-0.075, -0.56, 0.6), (-0.07, -0.56, 0.7), (0, -0.56, 0.75), (0.07, -0.56, 0.7), (0.075, -0.56, 0.6)], [0.025] * 5, 5, "mech_pale"), block((0, -0.625, 0.49), (0.04, 0.02, 0.09), "ink", 0), bone="lock")
    # Barrels round it.
    for i, (x, y, k) in enumerate(((-0.72, -0.72, 1.0), (0.72, -0.72, 1.0), (-0.74, 0.72, 1.12), (0.74, 0.72, 1.12), (0, 0.78, 1.3))):
        m.add(barrel((x, y, z), 0.19 * min(k, 1.1), 0.48 * k), bone="house")
    m.clip("idle", 2.0, lambda t: {"lock": (4 * wave(t), 0, 3 * wave(t, 1, 0.2))}, True)
    ruin(m, "house", (), 0.9, 4, 1.2)
    m.build()


    m.build()


def drill_yard():
    m = Model("drill_yard", "humans")
    m.bone("house", (0, 0, 0))
    m.bone("dummy", (-0.42, 0.45, 0.6), "house")
    m.bone("cloth", (0.8, 1.02, 3.0), "house")
    z = base(m, 3, "stone", 0.16, 0.5)
    # A round yard of planks in a ring of stone: ships come down on it. The mark is the team's.
    m.add(lathe([(z - 0.02, 1.2), (z + 0.1, 1.2), (z + 0.1, 0)], 18, "wood", axis="z", smooth=20), lathe([(z, 1.32), (z + 0.24, 1.3), (z + 0.24, 1.14), (z, 1.14)], 18, "stone", axis="z", smooth=20, hoop=True).bevel(0.02, 45), bone="house")
    for i in range(7):
        y = -0.9 + 0.3 * i
        w = math.sqrt(1.12 ** 2 - y * y)
        m.add(oblong(0, y, 2 * w, 0.27, z + 0.08, z + 0.13, "leather" if i % 2 else "wood", 0).set(lift=-0.06 + 0.04 * (i % 3)), bone="house")
    m.add(hoop((0, -0.1, z + 0.15), 0.78, 0.035, "gold", 0.07, 18), bone="house")
    for q in (1, -1):
        m.add(slab([(0, -0.52), (0.5 * q, -0.06), (0.5 * q, 0.22), (0, -0.2)], 0.035, bevel=0, plane="xy").move(0, -0.02, z + 0.15).team(), slab([(0, -0.08), (0.36 * q, 0.24), (0.36 * q, 0.44), (0, 0.14)], 0.035, bevel=0, plane="xy").move(0, -0.02, z + 0.15).team(), bone="house")
    for i in range(14):
        a = 360 / 14 * i - 90
        if abs((a + 270) % 360 - 180) < 20:
            continue
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        hi = 0.62 if s > 0.2 else 0.0
        m.add(hull([(sx * 0.12, sy * 0.19, h) for sx in (1, -1) for sy in (1, -1) for h in (z, z + 0.46 + hi)], "stone", 0.03).rot("z", a).move(1.28 * c, 1.28 * s, 0).set(lift=0.04 * (i % 3) - 0.02), bone="house")
        if i % 2:
            m.add(lathe([(0, 0.07), (0.06, 0.08), (0.14, 0)], 7, axis="z").move(1.28 * c, 1.28 * s, z + 0.48 + hi).glow(HOT, AMBER, (1.28 * c, 1.28 * s, z + 0.6 + hi), 0.14), bone="house")
        else:
            m.add(lathe([(0, 0.15), (0.05, 0.16), (0.16, 0.08), (0.18, 0)], 7, "mech_pale", axis="z").move(1.28 * c, 1.28 * s, z + 0.44 + hi), bone="house")
    # A knight of straw, and a banner higher than anything about.
    x, y = -0.62, 0.72
    m.add(rod((x, y, z), (x, y, 1.0), 0.1, None, "wood", 7), rod((x - 0.62, y, 1.25), (x + 0.62, y, 1.25), 0.075, None, "leather", 7), hull([(x + sx * a, y + sy * b, h) for sx in (1, -1) for sy in (1, -1) for h, a, b in ((0.86, 0.17, 0.13), (1.3, 0.3, 0.19), (1.46, 0.16, 0.13))], "mech", 0.035), bone="dummy")
    m.add(lathe([(1.4, 0.19), (1.46, 0.22), (1.72, 0.21), (1.9, 0.12), (1.98, 0)], 8, "mech_pale", axis="z", turn=0.5).bevel(0.015, 45).move(x, y, 0), block((x, y - 0.21, 1.62), (0.3, 0.05, 0.045), "ink", 0), lathe([(1.95, 0.03), (2.02, 0.05), (2.1, 0)], 6, "gold", axis="z").move(x, y, 0),
          hull([(x + 0.34, y - 0.14, 1.5), (x + 0.82, y - 0.14, 1.5), (x + 0.34, y - 0.14, 1.16), (x + 0.82, y - 0.14, 1.16), (x + 0.58, y - 0.14, 0.78), (x + 0.58, y - 0.24, 1.3), (x + 0.58, y - 0.1, 1.2)], "gold", 0.02), hull([(x + 0.4, y - 0.18, 1.45), (x + 0.76, y - 0.18, 1.45), (x + 0.4, y - 0.18, 1.18), (x + 0.76, y - 0.18, 1.18), (x + 0.58, y - 0.18, 0.88), (x + 0.58, y - 0.29, 1.3), (x + 0.58, y - 0.1, 1.2)], bevel=0.012).team(), bone="dummy")
    m.add(rod((0.8, 1.1, z), (0.8, 1.1, 3.25), 0.07, 0.045, "mech_pale", 7), lathe([(0, 0.05), (0.06, 0.1), (0.14, 0.09), (0.3, 0)], 7, "gold", axis="z").move(0.8, 1.1, 3.22), rod((0.32, 1.04, 3.02), (1.28, 1.04, 3.02), 0.045, None, "gold", 6), bone="house")
    m.add(slab([(0.38, 3.0), (1.22, 3.0), (1.22, 1.75), (0.8, 2.0), (0.38, 1.75)], 0.04, bevel=0.01).move(0, 1.0, 0).team(), slab([(0.46, 2.42), (0.8, 2.66), (1.14, 2.42), (1.14, 2.26), (0.8, 2.5), (0.46, 2.26)], 0.06, "gold", 0.008).move(0, 1.0, 0), bone="cloth")
    m.clip("idle", 3.0, lambda t: {"cloth": (5 * wave(t, 2), 0, 2 * wave(t)), "dummy": (0, 0, 5 * wave(t))}, True)
    ruin(m, "house", ("dummy",), 1.0, 3)
    m.build()
