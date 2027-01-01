"""The Bloodsucker: a hump of fur in the owner's colour on stilts that touch nothing, two plumes that smell blood a mile off, a needle as
long as the rest of it, and behind, in a cage of its own ribs, what it has drunk."""
import math

import mosquito_moves
from beasts_brush import Locks, flames, locked, strands, tile
from beasts_flies import both, globe, membrane, spline, wing
from brush import *
from model import Model

EYE = np.array((0.405, 0.088, 0.965))
AXIS = np.array([(-0.10, 0, 1.00), (-0.27, 0, 0.945), (-0.46, 0, 0.835), (-0.64, 0, 0.675), (-0.77, 0, 0.505), (-0.84, 0, 0.375)])
ROUND = (0.085, 0.140, 0.200, 0.215, 0.140, 0.012)
LEGS = (((0.15, 0.11, 0.90), (0.36, 0.38, 1.13), (0.50, 0.50, 0.62), (0.66, 0.50, 0.30)),
        ((0.03, 0.13, 0.88), (0.04, 0.50, 1.12), (-0.02, 0.68, 0.58), (0.08, 0.72, 0.24)),
        ((-0.08, 0.11, 0.91), (-0.32, 0.40, 1.18), (-0.58, 0.56, 0.86), (-0.84, 0.52, 1.14)))


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def body():
    from beasts_kit import Clay
    c = Clay(0.008)
    f = (-1, 0, -0.3)
    c.ball((0.04, 0, 1.06), (0.240, 0.195, 0.215), k=0.04, bone="body", flow=f, tag="chest")
    c.ball((0.17, 0, 1.02), (0.140, 0.150, 0.150), k=0.05, bone="body", flow=f, tag="chest")
    c.tube([(-0.10, 0, 1.01), (-0.20, 0, 0.97)], [0.105, 0.085], k=0.03, bone="body", flow=f, tag="chest")
    c.ball((0.345, 0, 0.935), (0.105, 0.098, 0.105), k=0.02, bone="head", flow=(-1, 0, 0.3), tag="head")
    c.tube([(0.39, 0, 0.90), (0.47, 0, 0.845), (0.54, 0, 0.795)], [0.066, 0.046, 0.030], k=0.03, bone="head", flow=(-1, 0, 0.3), tag="head")
    c.ball(EYE, (0.066, 0.052, 0.072), k=0.01, bone="head", sides=True, cut=True)
    return c.fire()


def plume():
    """A feather of a feeler: a stem that bends over, a comb on both sides of it."""
    from shapes import sheet
    stem = np.array([(0.395, 0.055, 1.020), (0.490, 0.140, 1.190), (0.660, 0.235, 1.290), (0.850, 0.300, 1.250), (0.985, 0.330, 1.130)])

    def fn(u, v):
        p = spline(stem, v)
        d = norm(spline(stem, np.minimum(v + 1e-3, 1)) - spline(stem, np.maximum(v - 1e-3, 0)))
        out = norm(np.array((-0.25, 0.25, 1.0)) - d * (d @ np.array((-0.25, 0.25, 1.0)))[..., None])
        s = norm(np.cross(out, d))
        k = (u - 0.5) * 2
        w = 0.105 * np.clip(np.sin(np.pi * np.clip(v * 0.86 + 0.10, 0, 1)), 0, 1) ** 0.7
        comb = 1 - 0.34 * np.abs(((v * 9) % 1) * 2 - 1) * np.abs(k)
        return p + s * (k * w * comb)[..., None] + d * (np.abs(k) * w * 0.55)[..., None] - out * (0.030 * k ** 2)[..., None]
    return sheet(fn, (4, 19), (36, 150), 0.012, None)


def mosquito(textures=True):
    from beasts_kit import horn
    from shapes import limb
    m = Model("mosquito", "beasts", ground=False)
    b = m.bone
    b("body", (0.02, 0, 1.04))
    b("belly", (-0.16, 0, 0.985), "body")
    b("blood", (-0.34, 0, 0.91), "belly")
    b("belly2", (-0.50, 0, 0.805), "belly")
    b("head", (0.28, 0, 0.97), "body")
    b("needle", (0.50, 0, 0.825), "head")
    b("tip", (1.06, 0, 0.415), "needle")
    b("plume.L", (0.395, 0.055, 1.02), "head")
    b("plume2.L", (0.66, 0.235, 1.29), "plume.L")
    b("wing.L", (0.02, 0.12, 1.215), "body")
    b("wing2.L", (-0.22, 0.52, 1.33), "wing.L")
    for i, (h, k, a, f) in enumerate(LEGS):
        b(f"hip{i}.L", h, "body")
        b(f"knee{i}.L", k, f"hip{i}.L")
        b(f"foot{i}.L", a, f"knee{i}.L")
    c = body()
    locks = Locks(c, 260, 0.11, 0.048, lambda P, N: step(0.27, 0.22, P[:, 0]), 2)

    def coat(t):
        x, y, z = fold(t.P).T
        T = lambda col: tile(col, t.n)
        a = mix(T("#2b2426"), T("#51433f"), step(0.90, 1.05, z))
        H = step(0.255, 0.27, x)
        a = mix(a, T("#3a3032"), H)
        a = mix(a, T("#b7a78f"), H * step(0.030, 0.020, y) * step(0.97, 0.99, z))
        a = mix(a, T("#a39480"), H * step(0.43, 0.46, x))
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.5)
    m.add(both(c.part(1100, [locked(coat, locks, lambda P, N: step(0.27, 0.22, P[:, 0]), root=0.7, tip=1.3)], off=0.003, regions=c.cuts)))

    def eye(t):
        q = norm(fold(t.P) - EYE)
        up = q @ norm(np.array([[0.45, 0.45, 0.77]]))[0]
        a = mix(tile("#0e3d3a", t.n), tile("#1f8a74", t.n), step(0.0, 0.4, up))
        a = mix(a, tile("#7fe0b0", t.n), step(0.55, 0.72, up))
        a = a * (1 - 0.3 * step(0.25, 0.1, np.abs(np.sin(t.P[:, 2] * 260)) * np.abs(np.sin(t.P[:, 0] * 260))))[:, None]
        a = mix(a, tile("#f4fff0", t.n), step(0.90, 0.94, up))
        d = paint.plain(t, a, 0.3, 0.0, 0.0, edgy=0.0)
        d["emit"] = (0.9 * step(0.90, 0.94, up) + 0.25 * step(0.0, 0.4, up)).astype(np.float32)
        return d
    m.add(both(globe((0.068, 0.054, 0.074), (10, 7), (40, 28), eye).move(*EYE).on("head").set(dens=2.2, ghost=True)))

    # blood, lit, in a bag that is clear where it is not full
    way = norm((AXIS[4] - AXIS[1])[None])[0]
    up = norm(np.cross(way, (0, -1.0, 0))[None])[0]

    def blood(t):
        s = spline(AXIS, np.linspace(0, 1, 200))
        i = cKDTree(s).query(t.P)[1]
        r = np.interp(i / 199, np.linspace(0, 1, 6), ROUND)
        h = ((t.P - s[i]) @ up) / r
        v = i / 199
        level = 0.66 + 0.06 * np.sin(v * 30)
        a = mix(tile("#560a2c", t.n), tile("#a5163e", t.n), step(-1.0, -0.25, h))
        a = mix(a, tile("#ee4352", t.n), step(-0.30, 0.15, h) * step(-0.02, -0.12, h - level))
        a = mix(a, tile("#ffb08a", t.n), step(0.10, 0.05, np.abs(h - level)))
        a = mix(a, tile("#8c5a58", t.n), step(0.05, 0.10, h - level))
        for k in np.linspace(0.30, 0.86, 5):
            a = mix(a, tile("#3a2528", t.n), step(0.022, 0.014, np.abs(v - k - 0.02 * np.abs(h))) * 0.8)
        d = paint.plain(t, a, 0.35, 0.0, 0.0, edgy=0.0)
        d["emit"] = (0.50 * step(0.12, 0.02, h - level) * step(-0.7, 0.2, h)).astype(np.float32)
        return d
    bag = limb(AXIS, ROUND, (14, 13), (80, 90), blood, up=(0, 1, 0))
    bag.bone = lambda P: (lambda k: {"blood": 1 - k, "belly2": k})(step(-0.36, -0.60, P[:, 0]))
    m.add(bag.set(dens=1.2))

    def ivory(long, root="#4a3a36"):
        def s(t):
            k = t.q[:, 0] / long
            a = mix(mix(tile(root, t.n), tile("#a08d6c", t.n), step(0.06, 0.16, k)), tile("#dccfb2", t.n), step(0.45, 0.55, k))
            return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.6)
        return s
    # its ribs, and the ridge they hang from
    for v in (0.24, 0.40, 0.56, 0.72):
        p = spline(AXIS, np.array([v]))[0]
        r = np.interp(v, np.linspace(0, 1, 6), ROUND) + 0.012
        path = [p + up * (math.cos(a) * r) + np.array((0, 1, 0)) * (math.sin(a) * r) + way * 0.07 * a / 2.2 for a in np.radians((4, 40, 78, 112, 140))]
        m.add(both(horn(path, 0.030, ivory(0.42), (5, 7), (18, 40), flat=0.6, blunt=2.2).on("blood" if v < 0.5 else "belly2")))
        q = p + up * (r - 0.02)
        m.add(horn([q, q + up * 0.07 + way * 0.01, q + up * 0.125 + way * 0.06], 0.032, ivory(0.15), (5, 4), (16, 18)).on("blood" if v < 0.5 else "belly2"))
    e = AXIS[-2] * 0.45 + AXIS[-1] * 0.55
    m.add(horn([e, e + (-0.05, 0, -0.10), e + (-0.03, 0, -0.20)], 0.050, ivory(0.22), (6, 4), (20, 20)).on("belly2"))

    # needle: a sheath, and out of it the thing itself with a barb
    def sheath(t):
        k = t.q[:, 0]
        a = mix(tile("#2b2426", t.n), tile("#6a5850", t.n), step(0.3, 0.7, np.abs(np.sin(k * 40))))
        return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.4)
    m.add(limb([(0.49, 0, 0.835), (0.63, 0, 0.745), (0.74, 0, 0.665)], [0.036, 0.031, 0.024], (7, 4), (28, 40), sheath).on("needle"))

    def steel(t):
        k = t.q[:, 0]
        a = mix(tile("#a08d6c", t.n), tile("#e4dac2", t.n), step(0.06, 0.10, k))
        a = mix(a, tile("#b0202c", t.n), step(0.30, 0.33, k))
        return paint.plain(t, a, 0.6, 0.0, 0.0, edgy=0.5)
    m.add(horn([(0.72, 0, 0.680), (0.90, 0, 0.545), (1.08, 0, 0.400)], 0.021, steel, (6, 4), (20, 40), blunt=3.0).on("needle"))
    m.add(both(horn([(0.99, 0.004, 0.475), (0.955, 0.030, 0.520), (0.90, 0.050, 0.545)], 0.013, ivory(0.11, "#dccfb2"), (4, 3), (12, 14)).on("needle")))

    def comb(t):
        u, v = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0]), (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        k = np.abs(u - 0.5) * 2
        rib = step(0.14, 0.08, k)
        barb = np.abs((((v - 0.10 * k) * 27) % 1) - 0.5) * 2
        a = tile((0.45, 0.44, 0.46), t.n) * (0.72 + 0.50 * step(0.25, 0.7, k) - 0.30 * step(0.70, 0.95, barb) * step(0.1, 0.3, k))[:, None]
        team = (1 - rib) * step(0.10, 0.16, v)
        a = mix(a, tile("#2b2426", t.n), 1 - team)
        d = paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.3)
        d["team"] = team.astype(np.float32)
        return d
    f = plume()
    f.skins = [comb]
    f.bone = lambda P: (lambda k: {"plume.L": 1 - k, "plume2.L": k})(step(0.58, 0.74, P[:, 0]))
    m.add(both(f.set(dens=1.2, ghost=True)))

    w = wing((0.02, 0.12, 1.215), (-0.50, 0.915, 1.42), (0.03, 0.07, 0.09, 0.08, 0.02), (0.03, 0.08, 0.12, 0.12, 0.03), membrane("#b0a8a4", "#786c6a", "#33282c", veins=4, team=0.76), ("wing.L", "wing2.L"), lo=(7, 11))
    m.add(both(w.set(through=0.4, ghost=True)))

    # the hump
    rows = []
    for j, (x, n, l, wd, lift) in enumerate(((0.19, 4, 0.22, 0.130, 0.20), (0.06, 4, 0.25, 0.145, 0.22), (-0.07, 4, 0.21, 0.130, 0.05))):
        for k in range(n):
            a = (k + (0.5 if j == 1 else 0.0)) * 0.50
            o = np.array((0.05, math.sin(a), math.cos(a)))
            at = c.onto((np.array((x, 0, 1.05)) + o * 0.24)[None], 0.0, 6)[0]
            if k == 0 and j != 1:
                at[1] = 0
            rows.append((tuple(at), (-0.85, 0.42 * math.sin(a), 0.40 * math.cos(a) - 0.10 + lift), l, wd, tuple(o), "body"))
    m.add(flames(rows, strands("#a0a0a0", team=1.0, tip=1.7, root=0.40), "hump", hook=0.14, lo=(4, 5), side=0.55))

    def shank(t):
        s = t.q[:, 0]
        a = mix(tile("#2b2426", t.n), tile("#c4b69c", t.n), step(0.42, 0.50, np.abs(((s * 5.5) % 1) - 0.5) * 2) * step(0.10, 0.13, s))
        return paint.plain(t, a, 0.85, 0.0, 0.0, edgy=0.4)
    for i, L in enumerate(LEGS):
        h, k, a, f = (np.array(x) for x in L)
        bow = (k - h) * 0.5 + h + (0, 0, 0.04)
        m.add(both(limb([h, bow, k], [0.036, 0.030, 0.022], (5, 4), (18, 34), shank).on(f"hip{i}.L"),
                   limb([k + (0, 0, 0.006), (k + a) / 2 + (0, 0.02, 0), a], [0.023, 0.019, 0.015], (5, 4), (18, 40), shank).on(f"knee{i}.L"),
                   limb([a + (0, 0, 0.004), (a + f) / 2 + (-0.02, 0, 0), f], [0.015, 0.012, 0.009], (4, 4), (14, 30), shank).on(f"foot{i}.L"),
                   horn([f, f + (0.025, 0, -0.035 if i < 2 else 0.035), f + (0.065, 0, -0.03 if i < 2 else 0.03)], 0.011, ivory(0.07), (4, 3), (10, 10)).on(f"foot{i}.L")))
    m.zoom = 0.98
    mosquito_moves.clips(m)
    m.build(textures)
    return m
