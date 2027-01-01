"""The Sporeling: a stump with a grudge. It wears the Sporecap's hat, much too early; under one arm it has a puffball, and when it
squeezes that, somebody is sorry."""
import copy
import math

import sporeling_moves
from beasts_brush import tile
from beasts_flies import both, globe
from brush import *
from model import Model
from sporecap import CX, T_, hat

K, UP = 0.70, np.array((0.045, 0.0, 0.000))      # how much smaller its hat is, and where it sits
BAG = np.array((0.195, -0.115, 0.255))


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def sporeling(textures=True):
    from shapes import limb, loft
    m = Model("sporeling", "beasts")
    b = m.bone
    b("body", (0, 0, 0.200))
    b("cap", (-0.030, 0, 0.470), "body")
    b("tails", (-0.300, 0, 0.620), "cap")
    b("bag", tuple(BAG), "body")
    b("tip", (0.470, -0.115, 0.300), "bag")
    b("arm.L", (0.020, 0.140, 0.345), "body")
    b("hand.L", (0.110, 0.215, 0.250), "arm.L")
    b("hip.L", (0.000, 0.080, 0.185), "body")
    b("knee.L", (0.045, 0.092, 0.105), "hip.L")
    b("foot.L", (0.010, 0.095, 0.020), "knee.L")
    eye_at = np.array((0.150, 0.066, 0.385))

    def stump(t):
        x, y, z = fold(t.P).T
        T = lambda c: tile(c, t.n)
        fib = np.sin(np.arctan2(y, x + 0.0001) * 13 + 2 * np.sin(z * 17))
        a = mix(T("#857868"), T("#b3a68e"), step(-0.2, 0.4, fib))
        a = mix(a, T("#615a50"), step(0.245, 0.205, z + 0.012 * np.sin(np.arctan2(y, x) * 9)))
        front = step(0.06, 0.09, x)
        socket = step(0.058, 0.046, np.linalg.norm((fold(t.P) - eye_at) * (1, 1, 1.15), axis=1))
        a = mix(a, T("#1f2e28"), socket * front)
        brow = step(0.013, 0.007, np.abs(z - 0.424 - 0.45 * (y - 0.05))) * step(0.005, 0.015, y) * step(0.115, 0.105, y)
        a = mix(a, T("#26392f"), brow * front)
        grin = step(0.013, 0.007, np.abs(z - 0.300 + 2.2 * y ** 2)) * step(0.078, 0.070, y)
        a = mix(a, T("#1f2e28"), grin * front)
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.4)
    PROF = np.array([(0.004, 0.130), (0.110, 0.135), (0.170, 0.185), (0.176, 0.260), (0.150, 0.350), (0.138, 0.430), (0.170, 0.510), (0.004, 0.520)])

    def trunk(u, v):
        p = spline_(PROF, v)
        a = 2 * np.pi * u
        r = np.maximum(p[..., 0], 0.002) * (1 + 0.05 * np.sin(3 * a + 1) * step(0.16, 0.20, p[..., 1]))
        return np.stack([r * np.cos(a), r * np.sin(a) * 1.04, p[..., 1]], -1)
    m.add(loft(trunk, (14, 9), (110, 90), stump).on("body").set(soft=70, dens=1.5, ghost=True))

    def eye(t):
        q = norm(fold(t.P) - eye_at)
        up = q @ norm(np.array([[0.6, 0.2, 0.76]]))[0]
        a = mix(tile("#a8a038", t.n), tile("#ecea8c", t.n), step(-0.3, 0.2, up))
        a = mix(a, tile("#fffbe0", t.n), step(0.80, 0.88, up))
        d = paint.plain(t, a, 0.4, 0.0, 0.0, edgy=0.0)
        d["emit"] = (0.55 + 0.45 * step(0.80, 0.88, up)).astype(np.float32)
        return d
    m.add(both(globe((0.022, 0.030, 0.027), (9, 6), (30, 20), eye).move(*eye_at).on("body").set(dens=2.0, ghost=True)))

    def where(skin):
        def s(t):
            c = copy.copy(t)
            c.P = (t.P - UP) / K
            return skin(c)
        return s
    top = hat()
    for i, q in enumerate(top):
        q.skins = [where(f) for f in q.skins]
        m.add(q.scale(K).move(*UP).on("tails" if i in (2, 3) else "cap"))

    def puff(t):
        q = (t.P - BAG) / 0.12
        ring = np.arctan2(q[:, 1], q[:, 2])
        a = mix(tile("#6d5a4a", t.n), tile("#a08a68", t.n), step(-0.5, 0.0, q[:, 2]))
        a = mix(a, tile("#c6b48c", t.n), step(0.25, 0.45, q[:, 2] + 0.10 * np.sin(ring * 7)))
        spot = np.sin(ring * 6) * np.sin(q[:, 0] * 7.5)
        a = mix(a, tile("#4b3a34", t.n), step(0.55, 0.70, spot))
        mouth = step(0.262, 0.270, t.P[:, 0] - BAG[0])
        a = mix(a, tile("#3a2c28", t.n), mouth)
        d = paint.plain(t, a, 0.85, 0.0, 0.0, edgy=0.5)
        return d
    BP = np.array([(0.002, -0.125), (0.070, -0.112), (0.118, -0.040), (0.118, 0.030), (0.078, 0.100), (0.042, 0.150), (0.040, 0.215), (0.062, 0.268), (0.050, 0.278), (0.020, 0.250)])

    def bagged(u, v):
        p = spline_(BP, v)
        a = 2 * np.pi * u
        r = np.maximum(p[..., 0], 0.002)
        return BAG + np.stack([p[..., 1], r * np.cos(a), r * np.sin(a) + 0.16 * np.clip(p[..., 1], 0, 1)], -1)
    m.add(loft(bagged, (12, 11), (70, 90), puff).on("bag").set(soft=60, dens=1.3, ghost=True))

    def glow(t):
        d = paint.plain(t, tile("#dfe070", t.n), 0.5, 0.0, 0.0, edgy=0.0)
        d["emit"][:] = 0.8
        return d
    m.add(globe((0.014, 0.036, 0.036), (7, 5), (20, 14), glow).move(*(BAG + (0.258, 0, 0.041))).on("bag").set(ghost=True))

    def root(t):
        s = t.q[:, 0]
        a = mix(tile("#4a443c", t.n), tile("#94866f", t.n), step(-0.2, 0.4, t.N[:, 2] + 0.3 * np.sin(s * 70)))
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.4)
    for d, h in ((1, ((0.110, 0.215, 0.250), (0.190, 0.120, 0.205))), (-1, ((0.085, -0.235, 0.290), (0.200, -0.180, 0.365)))):
        q = "L" if d > 0 else "R"
        n, e = (np.array(x) for x in h)
        m.add(limb([(0.010, 0.125 * d, 0.350), (0.035, 0.190 * d, 0.325), tuple(n)], [0.042, 0.036, 0.034], (6, 5), (20, 24), root).on(f"arm.{q}").set(ghost=True),
              limb([tuple(n), tuple((n + e) / 2 + (0.02, 0.01 * d, 0.01)), tuple(e)], [0.035, 0.036, 0.046], (6, 5), (20, 24), root).on(f"hand.{q}").set(ghost=True))
    m.add(both(limb([(0, 0.075, 0.205), (0.030, 0.088, 0.150), (0.045, 0.092, 0.100)], [0.064, 0.060, 0.054], (7, 4), (22, 20), root).on("hip.L").set(ghost=True),
               limb([(0.045, 0.092, 0.110), (0.025, 0.095, 0.060), (0.005, 0.096, 0.030)], [0.054, 0.056, 0.056], (7, 4), (22, 20), root).on("knee.L").set(ghost=True),
               limb([(-0.060, 0.096, 0.024), (0.020, 0.098, 0.034), (0.095, 0.108, 0.022), (0.130, 0.112, 0.014)], [(0.034, 0.024), (0.054, 0.034), (0.046, 0.022), (0.016, 0.010)], (7, 5), (22, 30), root).on("foot.L").set(ghost=True)))
    sporeling_moves.clips(m)
    m.build(textures)
    return m


def spline_(prof, v):
    from shapes import spline
    return spline(np.column_stack([prof, np.zeros(len(prof))]), v)
