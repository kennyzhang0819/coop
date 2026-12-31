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


def banner(at, w, h, turn=0, sign=True):
    out = [slab([(-w / 2, 0), (w / 2, 0), (w / 2, -h * 0.8), (0, -h), (-w / 2, -h * 0.8)], 0.035, bevel=0.008).team()]
    if sign:
        out.append(slab([(0, -h * 0.2), (w * 0.22, -h * 0.42), (0, -h * 0.68), (-w * 0.22, -h * 0.42)], 0.05, "gold", 0.006))
    out.append(rod((-w * 0.62, 0, 0.0), (w * 0.62, 0, 0.0), 0.025, None, "gold", 5))
    return [p.rot("z", turn).move(*at) for p in out]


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


def oil_pump():
    m = Model("oil_pump", "humans")
    m.bone("house", (0, 0, 0))
    m.bone("piston", (0, -0.1, 1.5), "house")
    m.bone("lever", (0, 0.45, 1.75), "house")
    m.bone("steam", (0, 0.62, 2.45), "house")
    z = base(m, 3)
    # Two tanks of glass in cages, full of what it draws.
    for q in (1, -1):
        m.add(lathe([(z, 0.46), (z + 0.1, 0.5), (z + 0.16, 0.44), (1.3, 0.44), (1.36, 0.5), (1.46, 0.46), (1.6, 0.3), (1.64, 0)], 12, "mech", axis="z", smooth=30).bevel(0.02, 45).move(0.86 * q, -0.18, 0), bone="house")
        m.add(lathe([(z + 0.18, 0.462), (1.28, 0.462)], 12, "teal", axis="z", smooth=40).move(0.86 * q, -0.18, 0).set(lift=0.1), bone="house")
        m.add(lathe([(z + 0.24, 0.47), (0.86, 0.47)], 12, axis="z").move(0.86 * q, -0.18, 0).glow("#6fe6dc", "#12808e", (0.86 * q, -0.62, 0.9), 0.75), bone="house")
        for a in range(0, 360, 60):
            c, s = math.cos(math.radians(a + 30)), math.sin(math.radians(a + 30))
            m.add(block((0.86 * q + 0.48 * c, -0.18 + 0.48 * s, (z + 1.36) / 2), (0.08, 0.08, 1.36 - z), "mech_pale", 0.012), bone="house")
        m.add(lathe([(1.47, 0.44), (1.6, 0.32), (1.66, 0.3), (1.7, 0.16), (1.7, 0)], 12, axis="z", smooth=30).bevel(0.015, 45).move(0.86 * q, -0.18, 0).team(), bone="house")
        m.add(tube([(0.86 * q, 0.2, 0.5), (0.86 * q, 0.75, 0.5), (0.3 * q, 0.8, 0.8)], [0.12, 0.13, 0.12], 8, "mech_dark", smooth=35), bone="house")
    # The pump between them: a gold head that goes down and up, a chimney behind.
    m.add(hull([(0.3, -0.62, z), (0.3, 0.3, z), (0.26, -0.5, 0.95), (0.26, 0.25, 0.95)] + [(-0.3, -0.62, z), (-0.3, 0.3, z), (-0.26, -0.5, 0.95), (-0.26, 0.25, 0.95)], "mech", 0.04), oblong(0, -0.76, 1.9, 0.42, z, 0.44, "mech_dark"), bone="house")
    m.add(block((0, -0.76, 0.42), (1.66, 0.26, 0.09), bevel=0).glow("#5fd8d2", "#12808e", (0, -0.8, 0.45), 0.9), bone="house")
    m.add(rod((0, -0.12, 0.7), (0, -0.12, 1.75), 0.13, None, "mech_pale", 8), oblong(0, -0.12, 0.62, 0.6, 1.5, 1.86, "gold", 0.045), oblong(0, -0.12, 0.42, 0.4, 1.86, 2.0, "mech_dark", 0.03), bone="piston")
    for q in (1, -1):
        m.add(oblong(0.34 * q, 0.45, 0.14, 0.3, z, 1.86, "mech", 0.03, (0.8, 0.7)), bone="house")
    m.add(rod((-0.36, 0.45, 1.75), (0.36, 0.45, 1.75), 0.07, None, "gold", 8), hull([(0.09, 0.7, 1.68), (0.09, 0.7, 1.84), (0.08, -0.22, 1.98), (0.08, -0.22, 2.12), (-0.09, 0.7, 1.68), (-0.09, 0.7, 1.84), (-0.08, -0.22, 1.98), (-0.08, -0.22, 2.12), (0, 0.45, 1.98)], "mech_dark", 0.02).set(lift=0.15), bone="lever")
    m.add(lathe([(z, 0.36), (0.5, 0.3), (2.05, 0.24), (2.05, 0.36), (2.35, 0.36), (2.35, 0.24), (2.2, 0)], 10, "mech_pale", axis="z", smooth=30).bevel(0.025, 45).move(0, 1.0, 0), ring((0, 1.0, 1.5), 0.3, 0.12, 10, axis="z", hole=0.2), bone="house")
    m.add(rock((0, 1.0, 2.52), (0.2, 0.2, 0.18), 3, "white", 0, 12), bone="steam")
    for q in (1, -1):
        m.add(oblong(1.05 * q, 0.95, 0.55, 0.5, z, 0.72, "mech_dark"), oblong(1.05 * q, 0.95, 0.4, 0.36, 0.72, 0.8, "gold", 0.02), bone="house")

    def idle(t):
        k = curve(t, (0, 0), (0.4, 1), (0.55, 1), (1, 0))
        puff = (t + 0.45) % 1.0
        return {"piston": dict(p=(0, 0, -0.42 * k)), "lever": (17 * k, 0, 0), "steam": dict(p=(0.1 * puff, 0, 0.75 * puff), s=max(0.01, math.sin(math.pi * puff) * (0.5 + 1.1 * puff)))}
    m.clip("idle", 2.0, idle, True)
    ruin(m, "house", (), 1.9, 5, 1.6)
    m.build()


def archer_range():
    m = Model("archer_range", "humans")
    m.bone("house", (0, 0, 0))
    m.bone("target", (-0.35, -1.18, 0.95), "house")
    m.bone("flag", (1.12, 0.9, 2.75), "house")
    z = base(m, 3)
    m.add(oblong(0, 0.22, 2.5, 1.9, z, 1.3, "mech", 0.05, (0.97, 0.96)), oblong(0, 0.22, 2.66, 2.06, 1.3, 1.42, "gold", 0.03), bone="house")
    # A hipped roof of iron sheets, a long skylight in the team's colour.
    for i in range(6):
        x0, x1 = -1.3 + 2.6 * i / 6, -1.3 + 2.6 * (i + 1) / 6 - 0.02
        def hip(x, y):
            return (x * 0.72, 0.22 + y * 0.42, 2.12)
        m.add(hull([(x0, 0.22 + s, 1.42) for s in (-1.0, 1.0)] + [(x1, 0.22 + s, 1.42) for s in (-1.0, 1.0)] + [hip(x, s) for x in (x0, x1) for s in (-1.0, 1.0)], "mech_pale", 0.03).set(lift=-0.05 if i % 2 else 0.03), bone="house")
    m.add(oblong(0, 0.22, 1.5, 0.5, 2.1, 2.24, "gold", 0.03), hull([(sx * 0.7, 0.22 + sy * 0.2, 2.22) for sx in (1, -1) for sy in (1, -1)] + [(sx * 0.6, 0.22, 2.46) for sx in (1, -1)], bevel=0.02).team(), bone="house")
    # The target, taller than its door, leaning back so that one sees it from above.
    rings = [(0.86, "gold", False), (0.75, None, True), (0.55, "parchment", False), (0.38, None, True), (0.2, "gold", False)]
    tg = []
    for i, (r, c, t) in enumerate(rings):
        p = lathe([(0, r), (0.1 + 0.018 * i, r), (0.12 + 0.018 * i, r - 0.03), (0.12 + 0.018 * i, 0)], 18, c or "white", smooth=30).rot("z", -90)
        tg.append(p.team() if t else p)
    for dx, dz, l in ((-0.3, 0.42, 0.5), (0.42, -0.24, 0.42)):
        s = [rod((dx, -0.1, dz), (dx + 0.14, -0.1 - l, dz + 0.24), 0.028, None, "mech_dark", 5), lathe([(0, 0.02), (0.05, 0.1), (0.24, 0.1), (0.3, 0.02)], 4).aim((0.14, -l, 0.24)).move(dx + 0.1, -0.1 - l * 0.72, dz + 0.17).glow(WHITE, CYAN, (dx + 0.14, -0.1 - l, dz + 0.24), 0.3)]
        tg += s
    m.add([p.rot("x", -26).move(-0.4, -0.84, 0.98) for p in tg], bone="target")
    for q in (-1.0, 0.2):
        m.add(rod((q, -1.1, z), (q * 0.8 - 0.05, -0.7, 1.35), 0.05, None, "wood", 6), bone="house")
    # A rack of arrows at its side.
    m.add(oblong(0.98, -0.95, 0.72, 0.36, z, 0.62, "wood"), oblong(0.98, -0.95, 0.78, 0.42, 0.52, 0.62, "gold", 0.02), bone="house")
    for i in range(3):
        m.add(lathe([(0.55, 0.075), (0.95, 0.085), (0.95, 0.06), (1.0, 0)], 7, "leather", axis="z").move(0.74 + 0.24 * i, -0.95, 0), lathe([(0.92, 0.06), (1.2, 0.07), (1.32, 0)], 6, axis="z").move(0.74 + 0.24 * i, -0.95, 0).glow(WHITE, CYAN, (0.74 + 0.24 * i, -0.95, 1.3), 0.4), bone="house")
    for q in (1, -1):
        for y in (-0.2, 0.55):
            m.add(window((1.26 * q, y, 0.62), 0.24, 0.5, WHITE, CYAN, 90 * q), bone="house")
    m.add(rod((1.12, 0.9, 1.4), (1.12, 0.9, 2.95), 0.04, 0.03, "gold", 6), bone="house")
    m.add(slab([(1.12, 2.9), (0.78, 2.94), (0.38, 2.8), (0.52, 2.66), (0.36, 2.5), (0.78, 2.5), (1.12, 2.44)], 0.03, bevel=0).move(0, 0.9, 0).team(), bone="flag")
    m.clip("idle", 2.4, lambda t: {"flag": (0, 0, 13 * wave(t, 2)), "target": (0.6 * wave(t), 0, 0)}, True)
    ruin(m, "house", ("target",), 2.0)
    m.build()


def counting_house():
    m = Model("counting_house", "humans")
    m.bone("house", (0, 0, 0))
    m.bone("beam", (0, -0.95, 2.35), "house")
    m.bone("panL", (-0.92, -0.95, 2.35), "beam")
    m.bone("panR", (0.92, -0.95, 2.35), "beam")
    z = base(m, 3, "stone")
    m.add(oblong(0, 0.28, 2.36, 1.7, z, 1.5, "brick", 0.04), gable(0, 0.28, 2.3, 1.7, 1.5, 2.36, "brick"), bone="house")
    m.add(both(*[oblong(sx * 1.17, 0.28 + 0.83, 0.16, 0.16, z, 1.56, "wood", 0.025) for sx in (1, -1)]), oblong(0, 0.28, 2.46, 1.8, 1.42, 1.54, "wood", 0.025), bone="house")
    for q in (1, -1):
        m.add(oblong(1.17 * q, -0.55, 0.16, 0.16, z, 1.56, "wood", 0.025), bone="house")
    m.add(tiles(0, 0.28, 2.72, 2.2, 1.42, 2.46, 5, 6, seed=4), oblong(0, 0.28, 2.76, 0.14, 2.4, 2.54, "gold", 0.03), bone="house")
    m.add(oblong(0.75, 0.75, 0.3, 0.3, 2.0, 2.75, "brick", 0.03), oblong(0.75, 0.75, 0.38, 0.38, 2.68, 2.78, "stone", 0.025), bone="house")
    # Door and lit shop front.
    m.add(slab([(-0.24, 0), (-0.24, 0.74), (0, 0.92), (0.24, 0.74), (0.24, 0)], 0.1, "gold", 0.015).move(0, -0.6, z), slab([(-0.18, 0), (-0.18, 0.7), (0, 0.84), (0.18, 0.7), (0.18, 0)], 0.15, bevel=0).move(0, -0.6, z).team(), bone="house")
    for q in (1, -1):
        m.add(window((0.72 * q, -0.58, 0.55), 0.46, 0.6), bone="house")
        m.add(window((1.2 * q, 0.3, 0.6), 0.36, 0.6, turn=90 * q), bone="house")
        m.add(rock((0.62 * q, -0.98, z + 0.16), (0.2, 0.18, 0.2), 5 + q, "leather", 0.02, 12).set(lift=0.1), ring((0.62 * q, -0.98, z + 0.34), 0.08, 0.05, 6, axis="z", hole=0.03), bone="house")
        for i in range(3):
            m.add(oblong(1.02 * q, -0.98, 0.26, 0.16, z + 0.075 * i, z + 0.07 + 0.075 * i, "gold", 0.012), bone="house")
    # The scales: as high as the house, weighing bricks against iron.
    m.add(lathe([(z, 0.22), (z + 0.1, 0.24), (z + 0.2, 0.11), (1.2, 0.085), (1.3, 0.12), (1.4, 0.085), (2.45, 0.075)], 8, "gold", axis="z").move(0, -0.95, 0), bone="house")
    m.add(lathe([(-0.12, 0.1), (-0.09, 0.2), (0.09, 0.2), (0.12, 0.1)], 10, "gold", axis="y").move(0, -0.95, 2.35), gem((0, -1.1, 2.35), (0.05, 0.12, 0.12), (0, -1, 0), "#ffd0c0", "#ff3a3a"), bone="beam")
    m.add(tube([(-0.95, -0.95, 2.36), (-0.5, -0.95, 2.46), (0, -0.95, 2.42), (0.5, -0.95, 2.46), (0.95, -0.95, 2.36)], [0.05, 0.075, 0.095, 0.075, 0.05], 6, "gold"), lathe([(0, 0.09), (0.06, 0.1), (0.24, 0.0)], 7, "gold", axis="z").move(0, -0.95, 2.52), bone="beam")
    for q, n in ((-1, "panL"), (1, "panR")):
        x = 0.92 * q
        m.add(lathe([(-0.06, 0), (-0.02, 0.2), (0.06, 0.34), (0.1, 0.35), (0.1, 0.3), (0.04, 0)], 10, "gold", axis="z").move(x, -0.95, 1.36), bone=n)
        for a in (90, 210, 330):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            m.add(rod((x, -0.95, 2.34), (x + 0.32 * c, -0.95 + 0.32 * s, 1.45), 0.018, None, "gold", 4), bone=n)
    for x, y, h in ((-1.02, -1.02, 0), (-0.82, -0.9, 0), (-0.94, -0.94, 0.11)):
        m.add(block((x, y, 1.5 + h), (0.2, 0.13, 0.1), "mane", 0.012).set(lift=0.1), bone="panL")
    m.add(lathe([(0, 0.19), (0.05, 0.2), (0.22, 0.11), (0.24, 0.06), (0.32, 0.07), (0.34, 0)], 8, "mech_pale", axis="z").move(0.92, -0.95, 1.44), bone="panR")

    def idle(t):
        a = 7 * wave(t)
        return {"beam": (0, a, 0), "panL": (0, -a + 2 * wave(t, 1, 0.2), 0), "panR": (0, -a + 2 * wave(t, 1, 0.2), 0)}
    m.clip("idle", 4.0, idle, True)
    ruin(m, "house", ("beam",), 2.0)
    m.build()


def safehouse():
    m = Model("safehouse", "humans")
    m.bone("house", (0, 0, 0))
    m.bone("lock", (0, 0.0, 1.55), "house")
    z = base(m, 3, "stone", 0.16, 0.7)
    # Eight thick walls, stone below and iron-bound timber above, a slit in each.
    m.add(lathe([(z, 1.32), (0.62, 1.26)], 8, "stone", axis="z", turn=0.5, smooth=20).bevel(0.05), lathe([(0.6, 1.2), (1.12, 1.16)], 8, "brick", axis="z", turn=0.5, smooth=20).bevel(0.03), bone="house")
    for i in range(8):
        a = 45 * i
        r = 1.2 * math.cos(math.radians(22.5))
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        if i != 6:
            m.add(block((0, 0, 0.86), (0.07, 0.6, 0.24), "mech_dark", 0.015).rot("z", a).move(r * c, r * s, 0), block((0.03, 0, 0.86), (0.05, 0.42, 0.085), bevel=0).rot("z", a).move(r * c, r * s, 0).glow("#fff0b0", AMBER, (r * c, r * s, 0.86), 0.3), bone="house")
        c, s = math.cos(math.radians(a + 22.5)), math.sin(math.radians(a + 22.5))
        m.add(hull([(x, y, h) for h, w in ((z, 0.17), (1.14, 0.11)) for x in (-w, w) for y in (-w, w)], "mech_pale", 0.03).rot("z", a + 22.5).move(1.24 * c, 1.24 * s, 0).set(lift=-0.08), bone="house")
    # A roof like a shield in the team's colour, row on row.
    for k, (r0, z0, r1, z1) in enumerate(((1.44, 1.1, 0.98, 1.36), (1.08, 1.33, 0.62, 1.54), (0.7, 1.51, 0.3, 1.66))):
        for i in range(8):
            q = lambda r, a, h: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), h)
            a0, a1 = 45 * i + 23.2, 45 * i + 66.8
            m.add(hull([q(r0, a0, z0), q(r0, a1, z0), q(r0, a0, z0 + 0.07), q(r0, a1, z0 + 0.07), q(r1, a0, z1), q(r1, a1, z1), q(r1, a0, z1 + 0.05), q(r1, a1, z1 + 0.05)], bevel=0.016).team().set(lift=(0.06, -0.05)[(i + k) % 2]), bone="house")
    m.add(lathe([(1.6, 0.4), (1.74, 0.38), (1.78, 0.3)], 8, "gold", axis="z", turn=0.5).bevel(0.02), bone="house")
    # The padlock on top.
    m.add(hull([(sx * 0.4, sy * 0.2, 1.74) for sx in (1, -1) for sy in (1, -1)] + [(sx * 0.42, sy * 0.2, 2.24) for sx in (1, -1) for sy in (1, -1)] + [(sx * 0.3, sy * 0.24, 2.0) for sx in (1, -1) for sy in (1, -1)], "gold", 0.05), bone="lock")
    m.add(tube([(-0.25, 0, 2.2), (-0.26, 0, 2.5), (-0.16, 0, 2.7), (0, 0, 2.77), (0.16, 0, 2.7), (0.26, 0, 2.5), (0.25, 0, 2.2)], [0.085] * 7, 7, "mech_pale", up=(0, 1, 0)), bone="lock")
    m.add(lathe([(0, 0.09), (0.03, 0.09), (0.03, 0)], 8, "ink").rot("z", -90).move(0, -0.235, 2.06), block((0, -0.245, 1.95), (0.07, 0.04, 0.18), "ink", 0), bone="lock")
    # A strongroom door.
    y = -1.13
    m.add(block((0, y - 0.03, 0.66), (0.8, 0.3, 0.98), "gold", 0.04), block((0, y - 0.1, 0.63), (0.6, 0.26, 0.84), "mech", 0.02), block((0, y - 0.22, 0.88), (0.42, 0.08, 0.13), "mech_dark", 0.015), block((0, y - 0.24, 0.88), (0.3, 0.08, 0.05), bevel=0).glow("#fff0b0", AMBER, (0, y - 0.28, 0.88), 0.2),
          block((0, y - 0.23, 0.44), (0.6, 0.06, 0.07), "gold", 0.01), block((0.17, y - 0.25, 0.62), (0.06, 0.08, 0.2), "mech_pale", 0.012), bone="house")
    m.clip("idle", 3.0, lambda t: {"lock": (0, 0, 2.5 * wave(t))}, True)
    ruin(m, "house", ("lock",), 1.35, 4, 1.4)
    m.build()


def gun_locker():
    m = Model("gun_locker", "humans")
    m.bone("house", (0, 0, 0))
    m.bone("arms", (0, 0, 1.0), "house")
    z = base(m, 3)
    # A cabinet with its doors thrown open: a back wall, two wings, velvet steps in the team's colour.
    m.add(oblong(0, 1.05, 2.5, 0.5, z, 2.2, "mech_dark", 0.05), oblong(0, 1.05, 2.68, 0.66, 2.2, 2.34, "gold", 0.035), oblong(0, 1.05, 2.5, 0.5, 2.34, 2.46, "mech_pale", 0.04), bone="house")
    m.add(oblong(0, 0.76, 1.9, 0.1, 0.5, 2.1, "white", 0.02).team().set(lift=-0.12), bone="house")
    for i, (y, h) in enumerate(((0.45, 0.98), (-0.05, 0.7), (-0.55, 0.42))):
        m.add(oblong(0, y, 1.94, 0.54, z, h, "white", 0.03).team().set(lift=-0.05 * i), oblong(0, y - 0.255, 1.98, 0.05, h - 0.08, h + 0.02, "gold", 0.012), bone="house")
    for q in (1, -1):
        for y, h in ((1.0, 2.5), (0.2, 1.75), (-0.66, 1.1)):
            m.add(hull([(sx * w, sy * w, k) for k, w in ((z, 0.24), (h, 0.2)) for sx in (1, -1) for sy in (1, -1)], "mech", 0.035).move(1.16 * q, y, 0), bone="house")
            for k in (z + 0.16, h * 0.62, h - 0.06):
                m.add(oblong(1.16 * q, y, 0.52, 0.52, k, k + 0.1, "gold", 0.02), bone="house")
            m.add(lathe([(0, 0.2), (0.05, 0.22), (0.14, 0.12), (0.16, 0)], 8, "mech_pale", axis="z").move(1.16 * q, y, h), bone="house")
        m.add(oblong(1.18 * q, 0.6, 0.22, 0.7, z, 1.6, "mech_dark", 0.03), oblong(1.18 * q, -0.24, 0.22, 0.7, z, 0.98, "mech_dark", 0.03), bone="house")
    # What is kept there: an axe, a breastplate, a cannon, a row of shells.
    ax = [rod((0, 0, 0), (0, 0, 1.75), 0.06, None, "wood", 7), hull([(0.05, 0.05, 1.32), (0.05, 0.05, 1.56), (0.42, 0.02, 1.12), (0.46, 0.02, 1.44), (0.36, 0.02, 1.7), (0.52, 0.0, 1.4)], "mech_pale", 0.015, both=True), hull([(-0.05, 0.05, 1.34), (-0.05, 0.05, 1.56), (-0.34, 0.02, 1.24), (-0.34, 0.02, 1.62), (-0.42, 0, 1.44)], "mech_pale", 0.015, both=True),
          lathe([(1.72, 0.09), (1.8, 0.06), (2.02, 0)], 6, "mech_pale", axis="z"), ring((0, 0, 1.44), 0.11, 0.3, 7, axis="z", hole=0.05)]
    m.add([p.rot("x", -16).move(-0.62, 0.2, 0.7) for p in ax], bone="arms")
    plate = [hull([(0.14, -0.24, 0), (0.24, -0.1, 0), (0.24, 0.14, 0), (0.24, -0.3, 0.34), (0.36, -0.16, 0.5), (0.38, 0.12, 0.6), (0.2, -0.28, 0.56), (0.16, -0.2, 0.72), (0.12, 0.14, 0.76)] + [(-0.14, -0.24, 0), (-0.24, -0.1, 0), (-0.24, 0.14, 0), (-0.24, -0.3, 0.34), (-0.36, -0.16, 0.5), (-0.38, 0.12, 0.6), (-0.2, -0.28, 0.56), (-0.16, -0.2, 0.72), (-0.12, 0.14, 0.76)], "mech_pale", 0.035).set(lift=0.08),
             oblong(0, -0.02, 0.56, 0.5, -0.06, 0.05, "gold", 0.02), block((0, -0.31, 0.4), (0.09, 0.05, 0.4), "gold", 0.012), lathe([(0, 0.14), (0.05, 0.15), (0.07, 0.1)], 8, "gold", axis="z").move(0, 0.02, 0.74)]
    m.add([p.scale(1.15).move(0.3, 0.42, 1.05) for p in plate], bone="arms")
    gun = [lathe([(-0.55, 0), (-0.5, 0.12), (-0.42, 0.17), (0.3, 0.13), (0.3, 0.17), (0.5, 0.18), (0.52, 0.12), (0.4, 0)], 9, "mech"), ring((-0.2, 0, 0), 0.185, 0.08, 9, hole=0.1), ring((0.22, 0, 0), 0.165, 0.07, 9, hole=0.1)]
    m.add([p.rot("z", -12).move(0.3, -0.12, 0.88) for p in gun], bone="house")
    for i in range(6):
        m.add(lathe([(0, 0.075), (0.2, 0.075), (0.36, 0)], 7, "gold", axis="z").move(-0.75 + 0.3 * i, -0.6, 0.42), bone="house")
    m.add(lathe([(0, 0.12), (0.1, 0.16), (0.2, 0.1), (0.24, 0)], 8, axis="z").move(0, 1.05, 2.5).glow(HOT, AMBER, (0, 1.0, 2.7), 0.25), bone="house")
    m.clip("idle", 3.0, lambda t: {"arms": (0.8 * wave(t), 0, 0.8 * wave(t, 1, 0.3))}, True)
    ruin(m, "house", (), 2.1)
    m.build()


def guard_tower():
    m = Model("guard_tower", "humans")
    m.bone("house", (0, 0, 0))
    m.bone("head", (0, 0, 1.95), "house")
    m.bone("gun", (0, 0, 2.3), "head")
    m.bone("bow", (0.32, 0, 2.3), "gun")
    m.bone("bolt", (0.4, 0, 2.34), "gun")
    m.bone("tip", (0.95, 0, 2.3), "gun")
    m.bone("flag", (-0.42, 0, 2.95), "head")
    # A foot of rough stone, a waist with lit windows, a crown wider than the foot.
    for i in range(8):
        a = math.radians(45 * i + 22.5)
        m.add(rock((0.72 * math.cos(a), 0.72 * math.sin(a), 0.16), (0.3, 0.3, 0.22), i + 2, "stone", 0.03, 12).set(lift=-0.12), bone="house")
    m.add(lathe([(0, 0.8), (0.3, 0.68), (0.62, 0.52), (1.4, 0.44)], 8, "stone", axis="z", turn=0.5, smooth=20).bevel(0.03), bone="house")
    m.add(lathe([(0.6, 0.53), (0.62, 0.58), (0.78, 0.58), (0.8, 0.5)], 8, "wood", axis="z", turn=0.5, smooth=20), lathe([(1.36, 0.45), (1.6, 0.68), (1.66, 0.68)], 8, "wood", axis="z", turn=0.5, smooth=20).set(lift=-0.05),
          lathe([(1.64, 0.7), (1.7, 0.74), (1.76, 0.74)], 8, "gold", axis="z", turn=0.5), lathe([(1.74, 0.72), (1.92, 0.76), (1.92, 0.6), (1.9, 0)], 8, "stone", axis="z", turn=0.5, smooth=20).bevel(0.02), bone="house")
    for i in range(8):
        m.add(block((0.69, 0, 2.0), (0.14, 0.27, 0.2), "stone", 0.025, (0.8, 0.8)).rot("z", 45 * i).set(lift=0.1), bone="house")
    for a in (-90, 0, 90, 180):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(window((0.46 * c, 0.46 * s, 0.92), 0.16, 0.42, turn=a + 90), bone="house")
    m.add(slab([(-0.17, 0), (-0.17, 0.34), (0, 0.48), (0.17, 0.34), (0.17, 0)], 0.3, "wood", 0.015).move(0, -0.68, 0.04), slab([(-0.12, 0), (-0.12, 0.3), (0, 0.41), (0.12, 0.3), (0.12, 0)], 0.34, "ink", 0).move(0, -0.685, 0.04), bone="house")
    # A crossbow of a cannon on a turning foot.
    m.add(lathe([(1.88, 0.34), (1.96, 0.34), (2.02, 0.2), (2.16, 0.14)], 8, "mech_dark", axis="z"), bone="head")
    m.add(lathe([(-0.5, 0.08), (-0.46, 0.15), (-0.1, 0.16), (0.28, 0.13), (0.3, 0.1)], 8, "mech", turn=0.5).bevel(0.012, 45).move(0, 0, 2.3), ring((-0.26, 0, 2.3), 0.18, 0.07, 8, hole=0.12), ring((0.18, 0, 2.3), 0.165, 0.07, 8, hole=0.1), block((0.42, 0, 2.27), (0.7, 0.1, 0.1), "wood", 0.015), bone="gun")
    m.add(hull([(-0.36, 0.13, 2.44), (0.02, 0.13, 2.44), (-0.36, 0.13, 2.68), (0.02, 0.13, 2.68), (-0.4, 0.09, 2.56)], bevel=0.02, both=True).team(), both(block((-0.17, 0.135, 2.56), (0.3, 0.03, 0.05), "parchment", 0)), bone="gun")
    m.add(both(tube([(0.52, 0.04, 2.3), (0.56, 0.24, 2.3), (0.44, 0.46, 2.3), (0.22, 0.6, 2.3)], [0.05, 0.055, 0.045, 0.02], 6, "mech_pale").set(lift=0.12), rod((0.24, 0.58, 2.3), (0.05, 0.02, 2.33), 0.012, None, "parchment", 4)), bone="bow")
    m.add(rod((0.05, 0, 2.36), (0.78, 0, 2.36), 0.028, None, "gold", 5), lathe([(0, 0.08), (0.24, 0)], 5, "mech_pale").move(0.76, 0, 2.36).set(lift=0.2), bone="bolt")
    m.add(rod((-0.42, 0, 2.3), (-0.42, 0, 3.0), 0.026, None, "wood", 5), bone="head")
    m.add(slab([(-0.42, 2.98), (-0.62, 3.0), (-0.92, 2.9), (-0.8, 2.82), (-0.9, 2.7), (-0.62, 2.68), (-0.42, 2.64)], 0.026, bevel=0).team(), bone="flag")

    def attack(t):
        k = curve(t, (0, 0), (0.05, 1), (0.4, 0))
        l = curve(t, (0, 1), (0.05, 0), (0.3, 0), (0.85, 1))
        return {"gun": dict(r=(0, -5 * k, 0), p=(-0.09 * k, 0, 0)), "bow": dict(p=(0.05 * (1 - l), 0, 0)), "bolt": dict(p=(-0.28 * (1 - l), 0, 0), s=0.01 if 0.02 < t < 0.3 else 1), "flag": (0, 0, 12 * wave(t))}
    m.clip("idle", 5.0, lambda t: {"head": (0, 0, 22 * wave(t)), "gun": (0, -8 - 6 * wave(t, 2), 0), "flag": (0, 0, 14 * wave(t, 3))}, True)
    m.clip("attack", 0.6, attack, hit=0.0)
    ruin(m, "house", ("head",), 1.7, 14, 1.3)
    m.build()


def motor_pool():
    m = Model("motor_pool", "humans")
    m.bone("house", (0, 0, 0))
    m.bone("crane", (0.85, 0.35, 2.1), "house")
    m.bone("hook", (-0.62, 0.35, 2.62), "crane")
    z = base(m, 3)
    # A shed of iron: two walls, a back, a deck for a roof with the team's plates let in.
    m.add(oblong(0, 0.95, 2.6, 0.55, z, 1.72, "mech", 0.05), bone="house")
    for q in (1, -1):
        m.add(oblong(1.12 * q, 0.0, 0.42, 2.0, z, 1.72, "mech", 0.05, (0.94, 1)), bone="house")
        for y in (-0.6, 0.1, 0.8):
            m.add(hull([(1.36 * q, y - 0.09, z), (1.36 * q, y + 0.09, z), (1.2 * q, y - 0.09, z), (1.2 * q, y + 0.09, z), (1.32 * q, y - 0.07, 1.3), (1.32 * q, y + 0.07, 1.3), (1.26 * q, y, 1.66)], "mech_pale", 0.02), bone="house")
    m.add(oblong(0, 0.1, 2.76, 2.36, 1.72, 1.86, "gold", 0.03), oblong(0, 0.1, 2.7, 2.3, 1.86, 2.04, "mech_pale", 0.045), oblong(0, 0.1, 2.3, 1.9, 2.0, 2.08, "mech_dark", 0.02), bone="house")
    for x, y in ((-0.62, 0.6), (-0.62, -0.4), (0.3, -0.4)):
        m.add(oblong(x, y, 0.8, 0.8, 2.06, 2.15, "white", 0.03).team(), bone="house")
    # The gate: striped lintel, gold posts, dark inside and somebody's new tank.
    m.add(oblong(0, -0.4, 1.86, 1.4, z, z + 0.02, "ink", 0), oblong(0, 0.6, 1.86, 0.2, z, 1.7, "ink", 0), bone="house")
    for q in (1, -1):
        m.add(oblong(0.93 * q, -1.03, 0.2, 0.2, z, 1.52, "gold", 0.03), bone="house")
    for i in range(9):
        p = hull([(-1.02 + 0.227 * i + dx, y, h) for dx, h in ((0, 1.5), (0.22, 1.5), (0.09, 1.72), (0.31, 1.72)) for y in (-1.16, -0.98)], "gold" if i % 2 else "ink", 0)
        m.add(p.warp(lambda x, y, h: (min(1.04, x), y, h)), bone="house")
    m.add(oblong(0, -0.5, 0.96, 1.1, z + 0.14, 0.6, "mech", 0.04, (0.85, 0.8)), oblong(0, -0.42, 0.56, 0.5, 0.6, 0.9, "mech_pale", 0.05, (0.7, 0.7)), rod((0, -0.6, 0.76), (0, -1.22, 0.76), 0.085, 0.1, "mech_pale", 8), ring((0, -1.0, 0.76), 0.13, 0.08, 8, axis="y", hole=0.07), block((0, -0.72, 0.78), (0.2, 0.06, 0.07), bevel=0).glow(WHITE, CYAN, (0, -0.75, 0.78), 0.12), bone="house")
    for q in (1, -1):
        m.add(oblong(0.46 * q, -0.5, 0.2, 1.24, z, 0.5, "mech_dark", 0.05), bone="house")
        m.add(window((1.36 * q, -0.25, 0.7), 0.2, 0.44, WHITE, CYAN, 90 * q), bone="house")
    # A crane on the roof with a gold hook.
    m.add(lathe([(2.06, 0.3), (2.2, 0.28), (2.24, 0.16), (2.62, 0.13)], 8, "mech", axis="z").move(0.85, 0.35, 0), lathe([(2.3, 0.21), (2.36, 0.23), (2.5, 0.23), (2.56, 0.2)], 8, axis="z").move(0.85, 0.35, 0).glow(WHITE, CYAN, (0.8, 0.1, 2.5), 0.3), ring((0.85, 0.35, 2.27), 0.25, 0.06, 8, axis="z", hole=0.1), bone="crane")
    m.add(hull([(1.35, 0.35 + s * 0.11, 2.62) for s in (1, -1)] + [(1.35, 0.35 + s * 0.11, 2.8) for s in (1, -1)] + [(-0.75, 0.35 + s * 0.07, 2.66) for s in (1, -1)] + [(-0.75, 0.35 + s * 0.07, 2.76) for s in (1, -1)], "mech", 0.02), block((1.22, 0.35, 2.7), (0.34, 0.4, 0.38), "mech_dark", 0.035), rod((0.85, 0.35, 3.1), (-0.6, 0.35, 2.78), 0.035, None, "gold", 5), rod((0.85, 0.35, 3.1), (1.25, 0.35, 2.8), 0.035, None, "gold", 5), rod((0.85, 0.35, 2.7), (0.85, 0.35, 3.14), 0.06, 0.04, "mech_pale", 6), bone="crane")
    m.add(rod((-0.62, 0.35, 2.66), (-0.62, 0.35, 2.36), 0.022, None, "mech_dark", 4), block((-0.62, 0.35, 2.34), (0.16, 0.13, 0.14), "gold", 0.02), tube([(-0.62, 0.35, 2.3), (-0.6, 0.35, 2.17), (-0.7, 0.35, 2.08), (-0.82, 0.35, 2.14), (-0.82, 0.35, 2.24)], [0.05, 0.055, 0.055, 0.045, 0.01], 6, "gold", up=(0, 1, 0)), bone="hook")

    def idle(t):
        a = curve(t, (0.1, 0), (0.35, 1), (0.6, 1), (0.85, 0))
        return {"crane": (0, 0, 70 * a - 10), "hook": dict(r=(4 * wave(t, 3), 5 * wave(t, 3, 0.2), 0), p=(0, 0, 0.03 * wave(t, 2)))}
    m.clip("idle", 6.0, idle, True)
    ruin(m, "house", ("crane",), 1.8)
    m.build()


def smelter():
    m = Model("smelter", "humans")
    m.bone("house", (0, 0, 0))
    m.bone("melt", (0, 0.15, 2.0), "house")
    m.bone("pour", (0, -0.62, 1.15), "house")
    for q in "LR":
        m.bone(f"smoke{q}", ((-1.1 if q == "L" else 1.1), 0.75, 2.7), "house")
    z = base(m, 3)
    m.add(oblong(0, 0.55, 2.5, 1.4, z, 0.9, "mech_dark", 0.05), bone="house")
    for q in (1, -1):
        # Two towers that hold the pot, chimneys behind.
        m.add(oblong(1.1 * q, 0.05, 0.5, 0.7, z, 2.05, "mech", 0.05, (0.92, 0.9)), oblong(1.1 * q, 0.05, 0.6, 0.78, 0.5, 0.6, "gold", 0.02), oblong(1.1 * q, 0.05, 0.56, 0.74, 1.72, 1.84, "gold", 0.02), oblong(1.1 * q, 0.05, 0.6, 0.8, 2.05, 2.2, "mech_pale", 0.04),
              hull([(1.1 * q + sx * 0.24, 0.05 + sy * 0.32, 2.2) for sx in (1, -1) for sy in (1, -1)] + [(1.1 * q + sx * 0.12, 0.05 + sy * 0.18, 2.36) for sx in (1, -1) for sy in (1, -1)], bevel=0.02).team(), bone="house")
        m.add(window((1.1 * q, -0.32, 0.95), 0.18, 0.48, WHITE, CYAN), window((1.37 * q, 0.05, 0.95), 0.2, 0.5, WHITE, CYAN, 90 * q), bone="house")
        m.add(lathe([(z, 0.3), (0.4, 0.26), (2.4, 0.19), (2.4, 0.27), (2.62, 0.27), (2.62, 0.18), (2.5, 0)], 9, "mech_pale", axis="z", smooth=30).bevel(0.02, 45).move(1.1 * q, 0.95, 0), lathe([(2.46, 0.17), (2.6, 0.12), (2.64, 0)], 8, axis="z").move(1.1 * q, 0.95, 0).glow(HOT, FIRE, (1.1 * q, 0.95, 2.64), 0.2), bone="house")
        m.add(rock((1.1 * q, 0.95, 2.72), (0.17, 0.17, 0.15), 3, "cloth", 0, 12), bone="smokeL" if q < 0 else "smokeR")
        m.add(rod((0.86 * q, 0.1, 1.55), (0.6 * q, 0.1, 1.55), 0.12, None, "gold", 8), bone="house")
    # The pot, brimming.
    m.add(lathe([(0.72, 0.14), (0.8, 0.3), (1.15, 0.6), (1.6, 0.76), (1.92, 0.8), (1.92, 0.86), (2.06, 0.86), (2.06, 0.74), (1.96, 0.7)], 14, "mech", axis="z", smooth=35).move(0, 0.1, 0), ring((0, 0.1, 1.62), 0.8, 0.09, 14, axis="z", hole=0.6), hoop((0, 0.1, 2.02), 0.9, 0.09, "gold", 0.14, 14), bone="house")
    m.add(lathe([(1.9, 0.72), (2.0, 0.72), (2.03, 0.4), (2.05, 0)], 14, axis="z").move(0, 0.1, 0).glow("#fffbe0", "#ff8a28", (-0.1, 0.0, 2.05), 0.78), bone="melt")
    # It runs out in front, into a trough and four moulds.
    m.add(lathe([(-0.12, 0.17), (0.12, 0.2), (0.14, 0.13), (0.0, 0)], 8, "gold").rot("z", -90).move(0, -0.52, 1.18), bone="house")
    m.add(tube([(0, -0.6, 1.2), (0, -0.74, 1.14), (0, -0.82, 0.9), (0, -0.84, 0.44)], [(0.1, 0.07), (0.1, 0.07), (0.085, 0.06), (0.1, 0.07)], 7).glow("#fffbe0", "#ff9a30", (0, -0.8, 1.15), 0.9), bone="pour")
    m.add(oblong(0, -0.84, 2.2, 0.36, z, 0.5, "mech_pale", 0.04), block((0, -0.84, 0.49), (1.96, 0.2, 0.06), bevel=0).glow("#fff0c0", "#ff7a1e", (0, -0.84, 0.5), 1.0), bone="house")
    for i in range(4):
        x = -0.87 + 0.58 * i
        m.add(oblong(x, -1.18, 0.5, 0.36, z, 0.4, "mech_dark", 0.03), block((x, -1.18, 0.4), (0.36, 0.22, 0.05), bevel=0).glow(("#fff0c8", "#c83a14", "#ff7a1e", "#ffc070")[i]), bone="house")

    def idle(t):
        d = {"melt": dict(p=(0, 0, 0.02 * wave(t, 2)), s=(1 + 0.01 * wave(t, 3), 1 + 0.01 * wave(t, 3, 0.3), 1)), "pour": dict(s=(1 + 0.14 * wave(t, 4), 1 + 0.1 * wave(t, 5), 1))}
        for i, q in enumerate("LR"):
            p = (t + 0.5 * i) % 1.0
            d[f"smoke{q}"] = dict(p=(0.2 * p, 0, 0.9 * p), s=max(0.01, math.sin(math.pi * p) * (0.6 + 1.2 * p)))
        return d
    m.clip("idle", 2.4, idle, True)
    ruin(m, "house", (), 2.1, 5, 1.6, ("pour", "smokeL", "smokeR"))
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


def vault():
    m = Model("vault", "humans")
    m.bone("house", (0, 0, 0))
    m.bone("door", (0, -0.8, 0.98), "house")
    m.bone("core", (0, 0.3, 2.6), "house")
    m.bone("star", (0, 0.3, 3.86), "house")
    z = base(m, 3)
    m.add(oblong(0, 0.25, 2.3, 1.9, z, 1.9, "mech", 0.05, (0.97, 0.97)), oblong(0, 0.25, 2.5, 2.1, 1.9, 2.02, "gold", 0.03), oblong(0, 0.25, 2.44, 2.04, 2.02, 2.18, "mech_pale", 0.045), bone="house")
    for q in (1, -1):
        m.add(oblong(1.1 * q, -0.72, 0.2, 0.2, z, 1.9, "wood", 0.03), oblong(1.1 * q, 1.2, 0.2, 0.2, z, 1.9, "wood", 0.03), bone="house")
        m.add(window((1.16 * q, 0.25, 0.75), 0.34, 0.66, turn=90 * q), bone="house")
        m.add(lathe([(0, 0.07), (0.08, 0.1), (0.18, 0.05), (0.2, 0)], 7, axis="z").move(1.06 * q, -0.94, 1.42).glow(HOT, AMBER, (1.06 * q, -1.0, 1.55), 0.18), bone="house")
    # An awning in stripes of cream and the team's colour.
    for i in range(8):
        x0 = -1.2 + 0.3 * i
        p = hull([(x0, -0.7, 1.92), (x0 + 0.29, -0.7, 1.92), (x0, -0.98, 1.76), (x0 + 0.29, -0.98, 1.76), (x0, -0.98, 1.66), (x0 + 0.29, -0.98, 1.66), (x0, -0.7, 1.8), (x0 + 0.29, -0.7, 1.8)], "parchment", 0)
        m.add(p.team() if i % 2 else p, bone="house")
    # The door: a wheel of steel as wide as a cart, clock marks round it, a gold hand to turn.
    d = [lathe([(0, 0.8), (0.16, 0.8), (0.2, 0.74), (0.2, 0.66), (0.14, 0)], 18, "gold", smooth=30)]
    m.add([p.rot("z", -90).rot("x", -30).move(0, -0.8, 0.98) for p in d], bone="house")
    w = [lathe([(0.1, 0.64), (0.24, 0.62), (0.28, 0.5), (0.28, 0)], 18, "mech_pale", smooth=30)]
    for i in range(12):
        a = math.radians(30 * i)
        w.append(block((0.28, 0.54 * math.cos(a), 0.54 * math.sin(a)), (0.05, 0.07, 0.07), bevel=0).glow("#fff6d0"))
    for i in range(3):
        w.append(rod((0.34, 0.36 * math.cos(math.pi / 3 * i), 0.36 * math.sin(math.pi / 3 * i)), (0.34, -0.36 * math.cos(math.pi / 3 * i), -0.36 * math.sin(math.pi / 3 * i)), 0.045, None, "gold", 6))
    w.append(lathe([(0.26, 0.17), (0.42, 0.15), (0.46, 0.08), (0.46, 0)], 8, "gold"))
    m.add([p.rot("z", -90).rot("x", -30).move(0, -0.8, 0.98) for p in w], bone="door")
    # A lantern tower: the core burns in it.
    m.add(oblong(0, 0.3, 1.24, 1.24, 2.18, 2.34, "gold", 0.03), oblong(0, 0.3, 1.0, 1.0, 2.34, 2.42, "mech_dark", 0.02), bone="house")
    for x in (-0.92, 0.92):
        m.add(oblong(x, 0.1, 0.36, 1.1, 2.16, 2.25, "white", 0.025).team(), bone="house")
    for sx in (1, -1):
        for sy in (1, -1):
            m.add(oblong(0.5 * sx, 0.3 + 0.5 * sy, 0.14, 0.14, 2.32, 3.0, "wood", 0.02), bone="house")
        m.add(oblong(0.9 * sx, 0.95, 0.34, 0.34, 2.16, 2.4, "mech_dark", 0.03), lathe([(2.4, 0.13), (2.5, 0.14), (2.62, 0)], 7, "gold", axis="z").move(0.9 * sx, 0.95, 0), bone="house")
    m.add(lathe([(-0.3, 0.2), (-0.1, 0.36), (0.25, 0.38), (1.0, 0)], 6, axis="z", smooth=5).move(0, 0.3, 2.66).glow("#eaffff", "#2a78e8", (-0.15, 0.0, 3.2), 0.8), bone="core")
    # Gold beams from post to post; the core stands out over them.
    m.add(hoop((0, 0.3, 2.62), 0.52, 0.06, "gold", 0.06, 12), bone="house")
    for sx in (1, -1):
        m.add(oblong(0.5 * sx, 0.3, 0.12, 1.16, 2.96, 3.08, "gold", 0.02), oblong(0, 0.3 + 0.5 * sx, 1.16, 0.12, 2.96, 3.08, "gold", 0.02), bone="house")
        for sy in (1, -1):
            m.add(lathe([(3.06, 0.09), (3.12, 0.1), (3.36, 0)], 6, "gold", axis="z").move(0.5 * sx, 0.3 + 0.5 * sy, 0), bone="house")
    m.add(gem((0, 0.3, 3.86), (0.05, 0.14, 0.16), (0, -1, 0), "#fffbe0", AMBER), bone="star")
    # Takings by the door.
    m.add(barrel((1.22, -1.0, z), 0.17, 0.42, sign=False), oblong(-1.2, -1.02, 0.36, 0.32, z, 0.5, "wood", 0.025), oblong(-1.2, -1.02, 0.4, 0.36, 0.42, 0.5, "gold", 0.015), lathe([(0, 0.13), (0.1, 0.12), (0.16, 0)], 8, "gold", axis="z").move(1.22, -1.0, z + 0.4), bone="house")

    def idle(t):
        a = curve(t, (0.1, 0), (0.3, 1), (0.6, 1), (0.8, 0))
        turn = Matrix.Rotation(math.radians(90 * a), 3, Vector((0, -math.cos(math.radians(30)), 0.5))).to_euler()   # about its own leaning axle
        return {"door": tuple(math.degrees(x) for x in turn), "core": dict(r=(0, 0, 40 * wave(t)), p=(0, 0, 0.03 * wave(t, 2)), s=1 + 0.05 * wave(t, 3)), "star": dict(s=1 + 0.12 * wave(t, 2))}
    m.clip("idle", 5.0, idle, True)
    ruin(m, "house", ("door",), 2.1)
    m.build()
