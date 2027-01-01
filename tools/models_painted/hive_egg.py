"""The egg a Beast changes in, and the Moss Bulb, which is one that took root: amber under a coat of moss leaves, tied up with a ribbon in
the owner's colour so that nobody opens it too early."""
import math

import hive_egg_moves
from beasts_brush import tile
from beasts_flies import both, globe, sheet, spline
from beasts_houses import dyed, wood
from brush import *

PROF = np.array([(0.05, 0.03), (0.22, 0.07), (0.325, 0.22), (0.345, 0.38), (0.285, 0.56), (0.165, 0.71), (0.065, 0.80), (0.012, 0.88)])
LEAVES = ((20, 0.56), (92, 0.50), (164, 0.58), (236, 0.50), (308, 0.54))


def hive_egg(textures=True):
    from beasts_kit import Facing, horn
    from shapes import limb
    m = Facing("hive_egg", "beasts")
    b = m.bone
    b("egg", (0, 0, 0.05))
    b("half.L", (0, 0.06, 0.05), "egg")
    b("heart", (0, 0, 0.36), "egg")
    b("band", (0, 0, 0.44), "egg")
    b("roots", (0, 0, 0))
    b("tip", (0, 0, 0.5), "egg")
    for i, (a, _) in enumerate(LEAVES):
        t = math.radians(a)
        b(f"leaf{i}", (0.24 * math.cos(t), 0.24 * math.sin(t), 0.05), "egg")

    def at(a, v, grow=0.0):
        q = spline(np.column_stack([PROF, np.zeros(len(PROF))]), v)
        r = q[..., 0] * (1 + 0.035 * np.cos(5 * a)) + grow
        return np.stack([r * np.cos(a), r * np.sin(a), q[..., 1]], -1)

    def amber(t):
        x, y, z = t.P[:, 0], np.abs(t.P[:, 1]), t.P[:, 2]
        a_ = np.arctan2(y, x)
        T = lambda k: tile(k, t.n)
        a = mix(T("#4a2616"), T("#70391c"), step(0.10, 0.28, z))
        a = mix(a, T("#8a4a20"), step(0.36, 0.50, z + 0.04 * np.sin(a_ * 5)))
        a = mix(a, T("#4c2818"), step(0.68, 0.78, z))
        w = np.abs(np.sin(a_ * 2.5 + 1.1 * np.sin(z * 9)))
        vein = step(0.11, 0.06, w)
        a = mix(a, T("#e09a3c"), vein)
        # who is in there
        u, v = (x - 0.02) / 0.19, (z - 0.34) / 0.19
        an, rr = np.arctan2(v, u), np.hypot(u, v)
        curl = step(0.03, -0.03, np.abs(rr - 0.72) - np.interp(an, (-3.15, -1.5, 0.6, 2.0, 3.15), (0.10, 0.26, 0.30, 0.20, 0.10)))
        curl = np.maximum(curl, step(0.04, -0.02, np.hypot(u - 0.30, v - 0.62) - 0.33)) * step(0.10, 0.16, y)
        a = mix(a, T("#4a2012"), curl * (1 - vein) * 0.85)
        under = t.q[:, 2] < -0.5
        a = np.where(under[:, None], rgb("#d09048"), a)
        d = paint.plain(t, a, 0.5, 0.0, 0.0, edgy=0.1)
        d["emit"] = np.where(under, 0.5, 0.75 * vein + 0.14 * (1 - curl) * step(0.3, 0.5, z)).astype(np.float32)
        return d
    m.add(both(sheet(lambda u, v: at(np.pi * u, v), (13, 12), (90, 90), 0.020, amber).on("half.L").set(ghost=True, dens=1.3)))

    def light(t):
        d = paint.plain(t, mix(tile("#d8862e", t.n), tile("#ffe3a0", t.n), step(0.0, 0.5, t.N[:, 2])), 0.4, 0.0, 0.0, edgy=0.0)
        d["emit"][:] = 0.9
        return d
    m.add(globe((0.15, 0.15, 0.18), (13, 9), (30, 24), light).move(0, 0, 0.34).on("heart").set(ghost=True))

    def moss(t):
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        u = np.abs((t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0]) - 0.5) * 2
        a = mix(tile("#262b1b", t.n), tile("#3e4427", t.n), step(0.15, 0.32, v + 0.05 * np.sin(u * 20)))
        a = mix(a, tile("#585c35", t.n), step(0.60, 0.72, v + 0.06 * np.sin(u * 17)))
        a = mix(a, tile("#85834e", t.n), step(0.90, 0.94, v + 0.05 * u))
        a = mix(a, tile("#33391f", t.n), step(0.60, 0.65, paint.noise(t.P, 0.07, 2, 6)) * 0.8)
        a = a * (1 - 0.30 * step(0.10, 0.04, u))[:, None]
        return paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.4)
    for i, (a0, tall) in enumerate(LEAVES):
        def leaf(u, v, a0=math.radians(a0), tall=tall):
            w = 0.62 * np.sin(np.pi * np.clip(0.16 + 0.84 * v, 0, 1)) ** 0.75
            a = a0 + (u - 0.5) * 2 * w
            q = at(a, 0.06 + tall * v, 0.026 + 0.010 * np.cos((u - 0.5) * np.pi) + 1.1 * np.clip(v - 0.78, 0, 1) ** 1.5)
            return q
        m.add(sheet(lambda u, v, l=leaf: l(u, v), (4, 5), (34, 44), 0.020, moss).on(f"leaf{i}").set(ghost=True))
    for i, a in enumerate((-4, 48, 110, 172, 236, 296)):
        t = math.radians(a)
        o, s = np.array((math.cos(t), math.sin(t), 0)), np.array((-math.sin(t), math.cos(t), 0))
        l = (0.46, 0.43, 0.47, 0.44, 0.47, 0.43)[i]
        m.add(horn([o * 0.14 + (0, 0, 0.10), o * 0.30 + s * 0.03 + (0, 0, 0.075), o * (l - 0.05) - s * 0.03 + (0, 0, 0.035), o * l + (0, 0, 0.0)], 0.062, wood("#3c2c20", "#6a523a"), (6, 5), (20, 34), blunt=2.0).on("roots"))

    def band(u, v):
        a = 2 * np.pi * u
        return at(a, 0.404 + 0.050 * v, 0.060 + 0.006 * np.sin(np.pi * v))
    m.add(sheet(band, (16, 2), (110, 16), 0.012, dyed()).on("band").set(ghost=True))
    K = np.array((0.408, 0.0, 0.372))
    m.add(globe((0.030, 0.042, 0.038), (7, 5), (18, 14), dyed()).move(*K).on("band").set(ghost=True))

    def loop(u, v):
        r = np.sin(np.pi * np.clip(0.08 + 0.86 * v, 0, 1)) ** 0.7
        return K + np.stack([0.015 + 0.030 * r - 0.07 * v ** 2, 0.015 + 0.120 * v, 0.035 * r + (u - 0.5) * 0.095 * (0.35 + 0.75 * v)], -1)

    def end(u, v):
        return K + np.stack([0.012 + 0.03 * np.sin(v * 2), 0.01 + 0.085 * v + (u - 0.5) * 2 * (0.016 + 0.014 * v), -0.13 * v - 0.02 * np.abs(u - 0.5) * v], -1)
    m.add(both(sheet(loop, (3, 4), (24, 30), 0.014, dyed()).on("band").set(ghost=True), sheet(end, (2, 3), (14, 24), 0.009, dyed()).on("band").set(ghost=True)))
    hive_egg_moves.clips(m)
    m.build(textures)
    return m
