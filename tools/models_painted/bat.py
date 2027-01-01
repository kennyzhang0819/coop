"""The Glaive Bat: a flying fox with a lion's ruff, wings like sails in the owner's colour, and a tail that ends in a crescent of bone. It
throws the crescent; the next one has always begun to grow."""
import math

import bat_moves
from beasts_brush import Locks, flames, glare, locked, strands, tile
from beasts_flies import both, spline
from brush import *
from model import Model

EYE, LOOK = np.array((0.322, 0.072, 0.862)), np.array((0.62, 0.60, 0.50))
LEAD = np.array([(0.10, 0.07, 0.800), (0.17, 0.22, 0.870), (0.225, 0.365, 0.900), (0.130, 0.560, 0.890), (-0.060, 0.735, 0.850)])
ENDS = np.array([(-0.215, 0.060, 0.735), (-0.400, 0.235, 0.755), (-0.430, 0.435, 0.775), (-0.300, 0.610, 0.800), (-0.060, 0.738, 0.850)])
WRIST = LEAD[2]


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def sail(u, v):
    """u from the leading edge back, v from the body out."""
    a = spline(LEAD, v)
    k = np.clip(v, 0, 1) * 4
    i = np.clip(np.floor(k).astype(int), 0, 3)
    f = (k - i)[..., None]
    b = ENDS[i] * (1 - f) + ENDS[i + 1] * f
    b = b + (a - b) * (0.30 * np.sin(np.pi * f[..., 0]) ** 0.8)[..., None]      # scalloped between the fingers
    p = a + (b - a) * u[..., None]
    p[..., 2] += 0.045 * np.sin(np.pi * u) * np.sin(np.pi * np.clip(v, 0, 1)) + 0.018 * np.sin(np.pi * f[..., 0]) * u
    return p


def body():
    from beasts_kit import Clay
    c = Clay(0.006)
    f = (-1, 0, -0.25)
    c.ball((0.02, 0, 0.740), (0.205, 0.140, 0.145), k=0.04, bone="body", flow=f, tag="trunk")
    c.ball((0.12, 0, 0.775), (0.130, 0.130, 0.130), k=0.05, bone="body", flow=f, tag="trunk")
    c.ball((-0.15, 0, 0.705), (0.110, 0.095, 0.095), k=0.04, bone="body", flow=f, tag="trunk")
    h = dict(bone="head", tag="head", flow=(-1, 0, 0.1))
    c.ball((0.265, 0, 0.845), (0.112, 0.108, 0.102), k=0.03, **h)
    c.tube([(0.32, 0, 0.830), (0.40, 0, 0.800), (0.465, 0, 0.782)], [(0.062, 0.050), (0.044, 0.037), (0.030, 0.027)], k=0.025, up=(0, 1, 0), **h)
    c.ball((0.475, 0, 0.792), (0.022, 0.028, 0.022), k=0.008, **h)
    c.tube([(0.365, 0.040, 0.875), (0.315, 0.078, 0.912), (0.255, 0.085, 0.915)], [(0.012, 0.012), (0.018, 0.014), (0.012, 0.010)], k=0.012, sides=True, **h)
    c.ball(EYE + norm(LOOK[None])[0] * 0.008, 0.024, k=0.007, bone="head", cut=True, sides=True)
    e = dict(bone="ear.L", up=(0.85, 0.45, 0.1), sides=True)
    c.tube([(0.235, 0.070, 0.915), (0.205, 0.125, 1.010), (0.165, 0.165, 1.105)], [(0.040, 0.018), (0.056, 0.014), (0.008, 0.006)], k=0.014, flow=(-0.3, 0.3, 1), tag="ear", **e)
    c.tube([(0.250, 0.082, 0.935), (0.222, 0.130, 1.010), (0.182, 0.164, 1.080)], [(0.024, 0.011), (0.036, 0.009), (0.004, 0.004)], k=0.004, cut=True, **e)
    c.tube([(-0.20, 0, 0.700), (-0.31, 0, 0.680), (-0.41, 0, 0.665)], [0.052, 0.036, 0.030], k=0.03, bone="tail", flow=f, tag="tail")
    c.tube([(-0.40, 0, 0.666), (-0.53, 0, 0.660), (-0.665, 0, 0.665)], [0.030, 0.026, 0.030], k=0.015, bone="tail2", flow=f, tag="tail")
    c.muscle((-0.14, 0.055, 0.69), (-0.13, 0.095, 0.575), 0.050, 0.9, k=0.02, bone="leg.L", flow=(0, 0, -1), sides=True, tag="leg")
    return c.fire()


def jaw():
    from beasts_kit import Clay
    c = Clay(0.0045)
    c.tube([(0.30, 0, 0.785), (0.38, 0, 0.765), (0.445, 0, 0.757)], [(0.046, 0.018), (0.032, 0.015), (0.018, 0.012)], k=0.012, bone="jaw", tag="jaw", up=(0, 0, 1), flow=(-1, 0, 0))
    return c.fire()


def bat(textures=True):
    from beasts_kit import horn
    from shapes import ball, limb, sheet
    m = Model("bat", "beasts", ground=False)
    b = m.bone
    b("body", (0.02, 0, 0.745))
    b("head", (0.18, 0, 0.825), "body")
    b("jaw", (0.30, 0, 0.795), "head")
    b("ear.L", (0.235, 0.075, 0.92), "head")
    b("wing.L", (0.06, 0.085, 0.800), "body")
    b("hand.L", tuple(WRIST), "wing.L")
    b("finger.L", (-0.02, 0.56, 0.860), "hand.L")
    b("leg.L", (-0.14, 0.065, 0.675), "body")
    b("tail", (-0.20, 0, 0.700), "body")
    b("tail2", (-0.41, 0, 0.665), "tail")
    b("glaive", (-0.585, 0, 0.665), "tail2")
    b("tip", (-0.66, 0, 0.665), "glaive")
    c = body()
    locks = Locks(c, 420, 0.085, 0.036, lambda P, N: 1 - step(0.33, 0.37, P[:, 0]), 8)

    def coat(t):
        x, y, z = fold(t.P).T
        T = lambda col: tile(col, t.n)
        wob = 0.008 * np.sin(x * 50 + y * 30)
        a = mix(T("#3a2620"), T("#5e3f2c"), step(0.68, 0.80, z + wob))
        H = step(0.19, 0.21, x + 0.4 * (z - 0.84))
        a = mix(a, T("#8a5a34"), H)
        a = mix(a, T("#2b1d1c"), H * step(0.055, 0.040, np.hypot((x - 0.34) * 0.5, z - 0.862 + 0.10 * (x - 0.34))) * step(0.02, 0.04, y))      # a mask round the eyes
        a = mix(a, T("#c9ab7c"), H * step(0.022, 0.014, y) * step(0.84, 0.86, z))
        a = mix(a, T("#d0b78e"), H * step(0.805, 0.79, z + wob))
        a = mix(a, T("#1c1416"), step(0.462, 0.468, x))
        ear = step(0.935, 0.95, z) * step(0.06, 0.07, y)
        a = mix(a, T("#3a2620"), ear)
        a = mix(a, T("#a45a50"), ear * step(0.35, 0.6, t.N[:, 0]) * step(1.085, 1.06, z))
        a = mix(a, T("#2b1d1c"), step(-0.24, -0.27, x))
        a = mix(a, T("#140d0d"), step(0.036, 0.026, np.linalg.norm(fold(t.P) - EYE, axis=1)))
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.4)
    m.add(both(c.part(1500, [locked(coat, locks, lambda P, N: 1 - step(0.33, 0.37, P[:, 0]), root=0.66, tip=1.3)], off=0.002, regions=c.cuts, big=lambda P: 1 + 0.5 * step(0.18, 0.24, P[:, 0]))))
    j = jaw()
    m.add(both(j.part(120, [lambda t: paint.plain(t, mix(tile("#d0b78e", t.n), tile("#8a3c3c", t.n), step(0.4, 0.6, t.N[:, 2])), 0.9, edgy=0.3)], off=0.001, regions=j.cuts)))
    m.add(both(ball(0.025, 7, 26, glare(EYE, LOOK, 0.025, core="#fff3a0", rim="#ff8a12", up=(0.3, -0.3, 1), high=0.9, wide=1.0)).move(*EYE).on("head").set(dens=3.5, ghost=True)))

    def ivory(long, root="#4a3626"):
        def s(t):
            k = t.q[:, 0] / long
            a = mix(mix(tile(root, t.n), tile("#a08d6c", t.n), step(0.06, 0.16, k)), tile("#dccfb2", t.n), step(0.42, 0.52, k))
            return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.6)
        return s
    m.add(both(horn([(0.440, 0.022, 0.785), (0.446, 0.028, 0.755), (0.436, 0.026, 0.722)], 0.010, ivory(0.06, "#dccfb2"), (4, 3), (10, 12)).on("head")))

    # the sails
    segs = [(WRIST, e) for e in ENDS[1:4]]

    def cloth(t):
        P = fold(t.P)
        u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        d = np.full(t.n, 9.0)
        for a_, b_ in segs:
            ab = (b_ - a_)[:2]
            k = np.clip(((P[:, :2] - a_[:2]) @ ab) / (ab @ ab), 0, 1)
            d = np.minimum(d, np.linalg.norm(P[:, :2] - a_[:2] - k[:, None] * ab, axis=1))
        hem = step(0.86, 0.90, u + 0.02 * np.sin(v * 70))
        inner = step(0.30, 0.26, v + 0.10 * np.sin(u * 5) * 0.4)
        light = 1.12 - 0.34 * step(0.075, 0.020, d) + 0.16 * step(0.55, 0.75, u) * (1 - hem)
        fine = step(0.16, 0.05, np.abs(((u * 7 + v * 3) % 1) - 0.5)) * 0.16
        team = (1 - hem) * (1 - inner)
        a = tile((0.45, 0.44, 0.46), t.n) * (light - fine)[:, None]
        dark = mix(tile("#3a2620", t.n), tile("#6a4636", t.n), step(0.2, 0.7, u) * (1 - hem)) * (1 - fine)[:, None]
        a = mix(dark, a, team)
        a = mix(a, tile("#2b1d1c", t.n), step(0.016, 0.010, d))
        q = paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.2)
        q["team"] = (team * (1 - step(0.016, 0.010, d))).astype(np.float32)
        q["h"] += 0.004 * step(0.020, 0.005, d)
        return q
    s = sheet(sail, (6, 25), (70, 130), 0.010, cloth)

    def weights(P):
        y = np.abs(P[:, 1])
        o = step(0.28, 0.44, y)
        e = step(0.48, 0.64, y)
        return {"wing.L": 1 - o, "hand.L": o * (1 - e), "finger.L": o * e}
    s.bone = weights
    m.add(both(s.set(dens=1.2, through=0.3, ghost=True)))
    arm = lambda t: paint.plain(t, mix(tile("#3a2620", t.n), tile("#8a5a34", t.n), step(0.2, 0.8, t.N[:, 2])), 0.85, edgy=0.4)
    m.add(both(limb([LEAD[0] + (0, -0.03, -0.01), LEAD[1] + (0.008, 0, 0.01), LEAD[2]], [0.040, 0.030, 0.022], (6, 5), (24, 44), arm).on("wing.L"),
               limb([LEAD[2], LEAD[3] + (0.006, 0, 0.004), LEAD[4]], [0.021, 0.015, 0.006], (5, 5), (20, 44), arm).on("hand.L")))
    # a thumb of bone on each wrist, a nail at each finger's end
    m.add(both(horn([WRIST + (-0.01, 0, 0), WRIST + (0.055, 0.015, 0.040), WRIST + (0.110, 0.005, 0.030)], 0.024, ivory(0.14), (5, 4), (16, 18)).on("hand.L")))
    for e, bn in ((ENDS[1], "wing.L"), (ENDS[2], "hand.L"), (ENDS[3], "finger.L"), (ENDS[4], "finger.L")):
        o = norm(((e - WRIST) * (1, 1, 0.3))[None])[0]
        m.add(both(horn([e - o * 0.030, e + o * 0.022, e + o * 0.060 + (-0.01, 0, -0.01)], 0.013, ivory(0.08), (4, 3), (12, 12)).on(bn)))

    # feet folded under
    for dy in (-0.022, 0.0, 0.022):
        m.add(both(horn([(-0.125, 0.095 + dy * 0.4, 0.580), (-0.105, 0.097 + dy, 0.535), (-0.125, 0.097 + dy * 1.1, 0.495)], 0.012, ivory(0.08), (4, 3), (12, 12)).on("leg.L")))

    # the crescent, flat, its horns forward round the tail
    def moon(u, v):
        a = (v - 0.5) * 2 * 2.05
        w = 0.085 * np.cos((v - 0.5) * math.pi) ** 0.55
        r = 0.170 + (u - 0.42) * w * 1.9
        return np.stack([-0.545 - r * np.cos(a) * 0.98, r * np.sin(a) * 1.05, 0.665 + 0.012 * np.cos(a * 2)], -1)

    def edge(t):
        u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        r = np.hypot((t.P[:, 0] + 0.545) / 0.98, t.P[:, 1] / 1.05)
        k = step(0.150, 0.185, r)
        a = mix(tile("#8a7454", t.n), tile("#c4b48f", t.n), k)
        a = mix(a, tile("#efe6cf", t.n), step(0.208, 0.222, r + 0.03 * np.abs(v - 0.5)))
        a = a * (1 - 0.3 * step(0.10, 0.03, np.abs(((v * 11) % 1) - 0.5)) * step(0.20, 0.17, r))[:, None]
        return paint.plain(t, a, 0.7, 0.0, 0.0, edgy=0.9)
    m.add(sheet(moon, (3, 15), (30, 110), 0.026, edge, bump=lambda u, v: 0.010 * np.sin(np.pi * u)).on("glaive").set(dens=1.5, ghost=True))

    rows = []
    for j, (x, n, l, w, lift) in enumerate(((0.185, 5, 0.155, 0.088, 0.35), (0.105, 5, 0.185, 0.100, 0.16), (0.01, 4, 0.165, 0.095, 0.02))):
        for k in range(n):
            a = (k + (0.5 if j == 1 else 0.0)) * 0.60
            o = np.array((0.15, math.sin(a), math.cos(a)))
            at = c.onto((np.array((x, 0, 0.775)) + o * 0.15)[None], 0.0, 6)[0]
            if k == 0 and j != 1:
                at[1] = 0
            rows.append((tuple(at), (-0.85, 0.55 * math.sin(a), 0.50 * math.cos(a) - 0.05 + lift), l, w, tuple(o), "body"))
    m.add(flames(rows, strands(lambda P: mix(tile("#8a4c20", len(P)), tile("#c07c3c", len(P)), step(0.70, 0.90, P[:, 2])), tip=1.35, root=0.40), "ruff", hook=0.14, lo=(4, 5), side=0.5))
    m.zoom = 0.94
    bat_moves.clips(m)
    m.build(textures)
    return m
