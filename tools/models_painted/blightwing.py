"""The Blightwing: a hawk moth that wears a skull where others have a back. Mouldered forewings, under them a pair in the owner's colour,
and a belly full of what makes things rot; it carries that behind and swings it forward to squirt."""
import math

import blightwing_moves
from beasts_brush import Locks, flames, locked, strands, tile
from beasts_flies import both, globe, sheet, spline, wing
from brush import *
from scipy.spatial import cKDTree
from model import Model

EYE = np.array((0.520, 0.095, 0.845))
AXIS = np.array([(-0.06, 0, 0.850), (-0.22, 0, 0.845), (-0.42, 0, 0.825), (-0.62, 0, 0.790), (-0.80, 0, 0.745), (-0.93, 0, 0.710)])
ROUND = (0.120, 0.175, 0.205, 0.180, 0.110, 0.045)


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def body():
    from beasts_kit import Clay
    c = Clay(0.008)
    f = (-1, 0, -0.2)
    c.ball((0.16, 0, 0.860), (0.285, 0.225, 0.205), k=0.04, bone="body", flow=f, tag="chest")
    c.ball((0.30, 0, 0.840), (0.160, 0.170, 0.165), k=0.05, bone="body", flow=f, tag="chest")
    c.ball((0.475, 0, 0.820), (0.105, 0.110, 0.100), k=0.02, bone="head", flow=(-1, 0, 0.2), tag="head")
    c.ball((0.560, 0, 0.785), (0.065, 0.060, 0.060), k=0.03, bone="head", flow=(-1, 0, 0.2), tag="head")
    c.ball(EYE, (0.066, 0.050, 0.066), k=0.01, bone="head", sides=True, cut=True)
    return c.fire()


def skull_at(u, v):
    """Over the back like a saddle: u from left to right, v from brow to chin; the brow looks to the tail."""
    a = (0.5 - u) * 2 * 1.02
    x = -0.085 + 0.400 * v
    w = 1.0 - 0.34 * np.clip((v - 0.55) / 0.45, 0, 1) ** 1.3 - 0.16 * np.clip((0.22 - v) / 0.22, 0, 1) ** 2
    a = a * w
    r = np.sqrt(np.clip(1 - ((x - 0.16) / 0.34) ** 2, 0.05, 1))
    return np.stack([x, 0.252 * r * np.sin(a), 0.860 + 0.235 * r * np.cos(a)], -1)


def features(x, y):
    """Holes of a face, seen from above: (eyes, nose, teeth)."""
    eyes = step(1.05, 0.90, np.hypot((x - 0.095 + 0.20 * (y - 0.085)) / 0.070, (y - 0.088) / 0.062))
    nose = step(1.05, 0.85, np.hypot((x - 0.190) / 0.034, (y - 0.012) / 0.020))
    teeth = step(0.011, 0.005, np.abs(((y / 0.034) % 1) - 0.5) * 0.034) * step(0.238, 0.246, x) * step(0.300, 0.292, x)
    line = step(0.007, 0.003, np.abs(x - 0.268)) * step(0.115, 0.105, y)
    return eyes, nose, np.maximum(teeth, line)


def blightwing(textures=True):
    from beasts_kit import horn
    from shapes import limb
    m = Model("blightwing", "beasts", ground=False)
    b = m.bone
    b("body", (0.12, 0, 0.855))
    b("head", (0.40, 0, 0.835), "body")
    b("tongue", (0.60, 0, 0.765), "head")
    b("feel.L", (0.50, 0.055, 0.905), "head")
    b("belly", (-0.08, 0, 0.850), "body")
    b("belly2", (-0.48, 0, 0.820), "belly")
    b("tip", (-0.99, 0, 0.695), "belly2")
    b("wing.L", (0.20, 0.17, 0.975), "body")
    b("wing2.L", (-0.10, 0.56, 1.030), "wing.L")
    b("hind.L", (0.02, 0.16, 0.930), "body")
    b("hind2.L", (-0.26, 0.42, 0.950), "hind.L")
    for i, x in enumerate((0.32, 0.20, 0.07)):
        b(f"leg{i}.L", (x, 0.13, 0.700), "body")
        b(f"foot{i}.L", (x + (0.13, 0.0, -0.14)[i], 0.27, 0.640), f"leg{i}.L")
    c = body()
    locks = Locks(c, 300, 0.100, 0.044, lambda P, N: step(0.42, 0.38, P[:, 0]), 5)

    def coat(t):
        x, y, z = fold(t.P).T
        T = lambda col: tile(col, t.n)
        a = mix(T("#2a2426"), T("#4a3f3f"), step(0.74, 0.90, z))
        H = step(0.40, 0.42, x)
        a = mix(a, T("#54463f"), H)
        a = mix(a, T("#8d7a66"), H * step(0.045, 0.030, y))
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.5)
    m.add(both(c.part(1000, [locked(coat, locks, lambda P, N: step(0.42, 0.38, P[:, 0]), root=0.7, tip=1.3)], off=0.003, regions=c.cuts)))

    # the skull
    def mask(t):
        P = fold(t.P)
        x, y = P[:, 0], P[:, 1]
        eyes, nose, teeth = features(x, y)
        a = mix(tile("#cfc2a6", t.n), tile("#9a8a72", t.n), step(0.62, 0.95, np.abs(t.q[:, 0]) / np.abs(t.q[:, 0]).max()))
        a = mix(a, tile("#e6dcc4", t.n), step(0.050, 0.040, np.abs(x - 0.010)) * step(0.15, 0.13, y))      # brow
        crack = step(0.0065, 0.003, np.abs(t.P[:, 1] + 0.045 + 0.25 * (x + 0.08) + 0.010 * np.sin(x * 90))) * step(0.06, 0.05, x)
        a = mix(a, tile("#4a3a32", t.n), np.maximum(crack, teeth) * 0.9)
        rim = step(1.30, 1.15, np.hypot((x - 0.095 + 0.20 * (y - 0.085)) / 0.070, (y - 0.088) / 0.062))
        a = mix(a, tile("#8a7860", t.n), rim)
        a = mix(a, tile("#1c1716", t.n), np.maximum(eyes, nose))
        glow = step(0.58, 0.40, np.hypot((x - 0.100 + 0.20 * (y - 0.085)) / 0.070, (y - 0.088) / 0.062))
        a = mix(a, tile("#c2d83a", t.n), glow)
        under = (t.q[:, 2] < -0.5).astype(np.float32)
        a = mix(a, tile("#3a3030", t.n), under)
        d = paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.9)
        d["emit"] = (glow * (1 - under)).astype(np.float32)
        return d

    def carved(u, v):
        p = skull_at(u, v)
        e, n, t = features(p[..., 0], np.abs(p[..., 1]))
        brow = np.exp(-((p[..., 0] - 0.030) / 0.030) ** 2) * (np.abs(p[..., 1]) < 0.16)
        return 0.016 * brow - 0.022 * e - 0.014 * n - 0.006 * t
    m.add(sheet(skull_at, (13, 9), (120, 120), 0.026, mask, bump=carved).on("body").set(dens=1.6, ghost=True))

    def ivory(long, root="#4a3a36"):
        def s(t):
            k = t.q[:, 0] / long
            a = mix(mix(tile(root, t.n), tile("#a08d6c", t.n), step(0.06, 0.16, k)), tile("#dccfb2", t.n), step(0.45, 0.55, k))
            return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.6)
        return s
    m.add(both(horn([(-0.06, 0.13, 0.985), (-0.16, 0.20, 1.065), (-0.31, 0.22, 1.090)], 0.040, ivory(0.28), (6, 4), (22, 26)).on("body"),      # its horns
               horn([(0.50, 0.055, 0.900), (0.64, 0.150, 0.985), (0.80, 0.230, 0.965), (0.90, 0.250, 0.890)], 0.027, ivory(0.46, "#2a2426"), (5, 6), (18, 36), flat=0.6, blunt=2.2).on("feel.L")))

    def eye(t):
        q = norm(fold(t.P) - EYE)
        up = q @ norm(np.array([[0.45, 0.45, 0.77]]))[0]
        a = mix(tile("#6a2a08", t.n), tile("#d8741a", t.n), step(0.1, 0.5, up))
        a = mix(a, tile("#ffdc8a", t.n), step(0.70, 0.80, up))
        d = paint.plain(t, a, 0.3, 0.0, 0.0, edgy=0.0)
        d["emit"] = (0.6 * step(0.1, 0.5, up)).astype(np.float32)
        return d
    m.add(both(globe((0.068, 0.052, 0.068), (10, 7), (40, 28), eye).move(*EYE).on("head").set(dens=2.0, ghost=True)))
    # the tongue, rolled up
    turns = np.linspace(0, 1, 9)
    roll = [(0.600 + 0.055 * math.sin(t * 7.5) * (1 - 0.5 * t) + 0.02, 0, 0.720 + 0.055 * math.cos(t * 7.5) * (1 - 0.5 * t)) for t in turns]
    m.add(limb(roll, [0.018 - 0.010 * t for t in turns], (5, 14), (16, 90), lambda t: paint.plain(t, tile("#7a5a48", t.n), 0.85, edgy=0.3)).on("tongue").set(dens=0.7))

    # belly: dark hoops, and between them what it is full of
    def rot(t):
        s = spline(AXIS, np.linspace(0, 1, 200))
        v = cKDTree(s).query(t.P)[1] / 199
        r = np.interp(v, np.linspace(0, 1, 6), ROUND)
        y = np.abs(t.P[:, 1]) / r
        i = np.floor(v * 6.0)
        k = (v * 6.0) % 1
        top = t.N[:, 2]
        sac = step(1.02, 0.88, np.hypot((k - 0.52) / 0.36, (y - 0.93) / 0.52)) * step(5.0, 4.9, v * 6) * step(-0.75, -0.55, top) * step(0.92, 0.80, top)
        hoop = step(0.10, 0.05, np.minimum(k, 1 - k))
        a = mix(tile("#4a3f3d", t.n), tile("#76624f", t.n), step(0.30, 0.75, k))
        a = mix(a, tile("#b9a486", t.n), step(0.80, 0.86, k) * step(0.96, 0.90, k))
        a = mix(a, tile("#241e1f", t.n), hoop)
        heart = step(0.75, 0.35, np.hypot((k - 0.50) / 0.36, (y - 0.90) / 0.52))
        g = mix(tile("#6c7a14", t.n), tile("#b4cc2c", t.n), step(0.2, 0.5, heart))
        g = mix(g, tile("#eef59a", t.n), step(0.85, 0.98, heart))
        a = mix(a, g, sac)
        a = mix(a, tile("#8a4a3a", t.n), step(0.955, 0.965, v))
        d = paint.plain(t, a, 0.7, 0.0, 0.0, edgy=0.3)
        d["emit"] = (0.65 * sac * step(0.1, 0.5, heart)).astype(np.float32)
        return d

    def lumps(u, v):
        k = (v * 6.0) % 1
        side = np.abs(np.cos(2 * np.pi * u))
        return -0.014 * step(0.14, 0.03, np.minimum(k, 1 - k)) + 0.016 * np.exp(-((k - 0.5) / 0.26) ** 2) * side ** 2 * (v < 0.8)
    bag = limb(AXIS, ROUND, (14, 19), (90, 130), rot, up=(0, 0, 1), caps=(True, True), bump=lumps)
    bag.bone = lambda P: (lambda k: {"belly": 1 - k, "belly2": k})(step(-0.36, -0.60, P[:, 0]))
    m.add(bag.set(dens=1.2))
    for v in (0.17, 0.34, 0.50, 0.67):
        p = spline(AXIS, np.array([v]))[0]
        r = float(np.interp(v, np.linspace(0, 1, 6), ROUND))
        m.add(horn([p + (0, 0, r - 0.03), p + (-0.02, 0, r + 0.045), p + (-0.085, 0, r + 0.085)], 0.032, ivory(0.13), (5, 4), (16, 18)).on("belly" if v < 0.45 else "belly2"))

    # mouldered sails, and clean ones under them
    def mould(t):
        u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        n = paint.noise(t.P, 0.11, 2, 17)
        zig = 0.022 * (np.abs(((u * 6) % 1) - 0.5) * 4 - 1)
        a = mix(tile("#4a403c", t.n), tile("#75675a", t.n), step(0.22, 0.25, v + zig))
        a = mix(a, tile("#a3937a", t.n), step(0.46, 0.49, v + zig) * step(0.62, 0.59, v + zig))
        a = mix(a, tile("#4a403c", t.n), step(0.64, 0.67, v + zig))
        rotten = step(0.63, 0.67, n) * step(0.15, 0.25, v)
        a = mix(a, tile("#77802c", t.n), step(0.58, 0.62, n) * step(0.15, 0.25, v) * 0.9)
        a = mix(a, tile("#2b2622", t.n), rotten)
        vein = step(0.018, 0.008, np.abs(((u * 5) % 1) - 0.5) / 5 * 1.6)
        a = mix(a, tile("#2f2828", t.n), vein * 0.75)
        hem = np.maximum(step(0.95, 0.97, v), np.maximum(step(0.07, 0.045, u), step(0.94, 0.965, u + 0.02 * np.sin(v * 60))))
        a = mix(a, tile("#2b2426", t.n), hem)
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.25)

    def clean(t):
        u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        team = step(0.24, 0.28, v + 0.03 * np.sin(u * 20)) * step(0.93, 0.90, v + 0.025 * np.cos(u * math.pi * 10)) * step(0.04, 0.07, u) * step(0.95, 0.92, u)
        vein = step(0.018, 0.008, np.abs(((u * 5) % 1) - 0.5) / 5 * 1.6)
        a = mix(tile("#3a3032", t.n), tile((0.45, 0.44, 0.46), t.n) * (1.20 - 0.38 * step(0.50, 0.75, v) - 0.25 * vein)[:, None], team)
        d = paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.25)
        d["team"] = (team * (1 - 0.3 * vein)).astype(np.float32)
        return d
    k = np.linspace(0, 1, 5)
    m.add(both(wing((0.22, 0.17, 0.975), (-0.42, 0.900, 1.06), (0.05, 0.11, 0.13, 0.10, 0.02), (0.08, 0.16, 0.17, 0.13, 0.03), mould, ("wing.L", "wing2.L"), lo=(8, 13), thick=0.014, bow=0.04).set(ghost=True)))
    m.add(both(wing((0.03, 0.16, 0.925), (-0.56, 0.640, 0.955), (0.06, 0.14, 0.16, 0.12, 0.03), (0.07, 0.16, 0.20, 0.17, 0.05), clean, ("hind.L", "hind2.L"), lo=(8, 11), thick=0.012, bow=0.03).set(ghost=True)))

    chitin = lambda t: paint.plain(t, mix(tile("#2a2426", t.n), tile("#5a4a42", t.n), step(0.3, 0.7, np.abs(np.sin(t.q[:, 0] * 30)))), 0.8, 0.0, 0.0, edgy=0.5)
    for i, x in enumerate((0.32, 0.20, 0.07)):
        q = np.array((x + (0.13, 0.0, -0.14)[i], 0.27, 0.640))
        e = np.array((x + (0.20, -0.02, -0.25)[i], 0.24, 0.500))
        m.add(both(limb([(x, 0.10, 0.73), (x + (q[0] - x) * 0.5, 0.21, 0.69), q], [0.036, 0.031, 0.024], (5, 4), (18, 26), chitin).on(f"leg{i}.L"),
                   limb([q + (0, 0, 0.005), (q + e) / 2 + (0, 0.02, 0), e], [0.025, 0.021, 0.014], (5, 4), (18, 26), chitin).on(f"foot{i}.L"),
                   horn([e, e + (0.0, -0.01, -0.05), e + (0.05, -0.03, -0.075)], 0.015, ivory(0.09), (4, 3), (12, 12)).on(f"foot{i}.L")))
    rows = []
    for j in range(7):
        a = 0.42 * j
        o = np.array((0.25, math.sin(a), math.cos(a)))
        at = c.onto((np.array((0.37, 0, 0.845)) + o * (0, 0.25, 0.25))[None], 0.0, 6)[0]
        at[1] = 0 if j == 0 else at[1]
        rows.append((tuple(at), (-0.65, 0.75 * math.sin(a), 0.60 * math.cos(a) + 0.10), (0.13, 0.15, 0.21, 0.23, 0.22, 0.20, 0.18)[j], 0.105, tuple(o), "body"))
    m.add(flames(rows, strands("#75675a", tip=1.5, root=0.42), "ruff", hook=0.12, lo=(4, 5), side=0.5))
    blightwing_moves.clips(m)
    m.build(textures)
    return m
