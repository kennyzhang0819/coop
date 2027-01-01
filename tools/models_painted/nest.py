"""The Brood Nest: a woodlouse as large as a cart, and as good a mother. Its shields part on the back round a comb of paper in which the
young glow; round that stands a fence of bones it has found."""
import math

import nest_moves
from beasts_brush import tile
from beasts_flies import both, globe, sheet
from brush import *
from scipy.spatial import cKDTree
from model import Model

# of each shield: middle, half width, height of its crown
SHIELDS = ((0.640, 0.400, 0.440), (0.440, 0.545, 0.545), (0.215, 0.630, 0.610), (-0.030, 0.660, 0.635), (-0.275, 0.635, 0.610), (-0.505, 0.550, 0.545), (-0.715, 0.400, 0.440))
COMB = np.array((-0.030, 0, 0.560))
LEGS = (0.530, 0.325, 0.090, -0.155, -0.390, -0.610)
EYE = np.array((0.815, 0.165, 0.335))


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def arch(i):
    x, w, h = SHIELDS[i]
    lean = (x + 0.03) * 0.55      # those at the ends look outward

    def fn(u, v):
        a = (u - 0.5) * 2 * 1.50
        k = np.abs(a) / 1.50
        grow = 1 + 0.040 * v
        y = w * np.sin(a) * (1 + 0.10 * k ** 5) * grow
        z = 0.115 + (h - 0.115) * np.cos(a * 0.985) ** 0.86 * grow
        s = 0.155 - 0.325 * v * (1 - 0.42 * k ** 5) - 0.10 * k ** 3      # the flanks are swept back
        return np.stack([x + s + lean * 0.16 * (1 - z / h), y, z - 0.10 * np.abs(lean) * (0.5 - v) * np.sign(lean) * 0], -1)
    return fn


def hexes(x, y, size):
    """(which cell, how far from its wall 0 .. 1)"""
    u, v = x / size, y / (size * 0.866)
    best, second, who = np.full(len(x), 9.0), np.full(len(x), 9.0), np.zeros(len(x))
    for o in (0.0, 0.5):
        r0 = np.round((v - o * 2) / 2) * 2 + o * 2
        c0 = np.round(u - o) + o
        for dr in (-2, 0, 2):
            for dc in (-1, 0, 1):
                d = np.hypot(u - c0 - dc, (v - r0 - dr) * 0.866)
                n = (c0 + dc) * 12.9898 + (r0 + dr) * 78.233
                second = np.where(d < best, best, np.minimum(second, d))
                who = np.where(d < best, n, who)
                best = np.minimum(best, d)
    return (np.sin(who) * 43758.5453) % 1, np.clip((second - best), 0, 1)


def nest(textures=True):
    from beasts_kit import horn
    from shapes import limb
    m = Model("nest", "beasts")
    b = m.bone
    b("body", (-0.03, 0, 0.34))
    b("seg3", (-0.030, 0, 0.330), "body")
    for i, up in ((2, 3), (1, 2), (0, 1), (4, 3), (5, 4), (6, 5)):
        b(f"seg{i}", ((SHIELDS[i][0] + SHIELDS[up][0]) / 2, 0, 0.250), f"seg{up}")
    b("head", (0.720, 0, 0.300), "seg0")
    b("tip", (0.930, 0, 0.260), "head")
    b("jaw.L", (0.870, 0.070, 0.220), "head")
    b("feel.L", (0.840, 0.090, 0.370), "head")
    b("feel2.L", (1.040, 0.260, 0.470), "feel.L")
    b("comb", tuple(COMB), "seg3")
    for i, x in enumerate(LEGS):
        b(f"leg{i}.L", (x, 0.250, 0.270), f"seg{(0, 1, 2, 4, 5, 6)[i]}")
    dark, slate_, pale = "#38292a", "#5f4742", "#ab9374"

    def shield(i):
        def s(t):
            u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
            v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
            k = np.abs(u - 0.5) * 2
            wob = 0.03 * np.sin(k * 23 + i)
            a = mix(tile(dark, t.n), tile(slate_, t.n), step(0.18, 0.30, v + wob))
            a = a * (1 - 0.26 * step(0.050, 0.020, np.abs(v - 0.41 - wob)))[:, None]
            # a paler band over the back of each, and a row of pale warts behind it
            side = step(0.80, 0.76, k + 0.02 * np.sin(v * 30))
            team = step(0.45, 0.48, v + 0.5 * wob) * step(0.81, 0.78, v + 0.5 * wob) * side
            a = mix(a, tile("#785a4c", t.n) * (1.10 - 0.22 * step(0.30, 0.55, k))[:, None], team)
            rim = np.maximum(step(0.86, 0.90, v + 0.02 * np.sin(k * 40)), step(0.955, 0.970, k))
            a = mix(a, tile(pale, t.n), rim)
            wart = step(0.34, 0.24, np.hypot(((k * 11) % 1) - 0.5, (v - 0.845) * 9)) * side
            a = mix(a, tile(pale, t.n), wart)
            under = (t.q[:, 2] < -0.5).astype(np.float32)
            a = mix(a, tile("#2c2426", t.n), under)
            d = paint.plain(t, a, 0.85, 0.0, 0.0, edgy=0.9)
            return d
        return s
    for i in range(7):
        bump = lambda u, v: 0.012 * np.exp(-((v - 0.62) / 0.16) ** 2) - 0.008 * np.exp(-((v - 0.46) / 0.05) ** 2)
        m.add(sheet(arch(i), (17, 5), (150, 50), 0.030, shield(i), bump=bump).rot("y", (26, 11, 3, 0, -3, -11, -28)[i], (SHIELDS[i][0], 0, 0.16)).on(f"seg{i}").set(dens=1.0, ghost=True))

    cap = lambda t: paint.plain(t, mix(tile(dark, t.n), tile(slate_, t.n), step(0.2, 0.4, t.P[:, 2])), 0.85, 0.0, 0.0, edgy=0.8)
    m.add(globe((0.165, 0.270, 0.150), (12, 7), (50, 34), cap).move(-0.800, 0, 0.190).on("seg6"))

    # what is under them: a soft ringed body
    def soft(t):
        a = mix(tile("#6a5a52", t.n), tile("#93806f", t.n), step(0.4, 0.6, np.abs(np.sin(t.P[:, 0] * 26))))
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.3)
    for i, (x, w, h) in enumerate(SHIELDS):
        m.add(globe((0.170, w * 0.66, (h - 0.12) * 0.60), (10, 6), (36, 24), soft).move(x, 0, 0.12 + (h - 0.12) * 0.46).on(f"seg{i}").set(dens=0.5))

    # comb
    def paper(t):
        q = t.P - COMB
        who, wall = hexes(q[:, 0], q[:, 1], 0.118)
        r = np.hypot(q[:, 0] / 0.345, q[:, 1] / 0.360)
        in_ = step(0.16, 0.24, wall)
        full = (who > 0.24) * in_ * step(0.93, 0.88, r)
        empty = (who <= 0.24) * in_
        a = mix(tile("#a08a68", t.n), tile("#c9b68e", t.n), step(0.10, 0.02, wall))
        a = mix(a, tile("#4a3426", t.n), empty)
        heart = step(0.35, 0.80, wall + 0.12 * (who - 0.5))
        g = mix(tile("#c2601a", t.n), tile("#f2a22c", t.n), step(0.1, 0.5, heart))
        g = mix(g, tile("#ffe9a0", t.n), step(0.75, 0.95, heart))
        a = mix(a, g, full)
        curl = step(0.09, 0.05, np.abs(np.hypot(((q[:, 0] / 0.118 + who * 7) % 1) - 0.5, ((q[:, 1] / 0.102 + who * 3) % 1) - 0.5) - 0.24))      # somebody lies in there
        a = mix(a, tile("#a04a14", t.n), curl * full * 0.55)
        d = paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.4)
        d["emit"] = (0.60 * full * step(0.0, 0.5, heart)).astype(np.float32)
        return d

    def cells(u, v):
        a = np.pi * (0.004 + 0.992 * v)
        x, y = -np.cos(a) * 0.345, np.sin(a) * np.cos(2 * np.pi * u) * 0.360
        who, wall = hexes(x.ravel(), y.ravel(), 0.118)
        who, wall = who.reshape(x.shape), wall.reshape(x.shape)
        return 0.020 * np.where(who > 0.24, step(0.16, 0.7, wall), -1.6 * step(0.16, 0.30, wall)) + 0.008 * step(0.16, 0.08, wall)
    from shapes import loft

    def dome(u, v):
        a = np.pi * (0.004 + 0.992 * v)
        return np.stack([-np.cos(a) * 0.345, np.sin(a) * np.cos(2 * np.pi * u) * 0.360, np.sin(a) * np.sin(2 * np.pi * u) * 0.190], -1)
    m.add(loft(dome, (22, 12), (160, 130), paper, bump=cells).move(*COMB).on("comb").set(soft=80, dens=1.7, ghost=True))

    def ivory(long, root="#5a4638", tip="#dccfb2"):
        def s(t):
            k = t.q[:, 0] / long
            return paint.plain(t, mix(mix(tile(root, t.n), tile("#a08d6c", t.n), step(0.06, 0.16, k)), tile(tip, t.n), step(0.45, 0.55, k)), 0.8, 0.0, 0.0, edgy=0.6)
        return s
    # the fence: ribs, a few long, a few broken
    rnd = np.random.default_rng(6)
    n = 17
    for j in range(n):
        a = 2 * math.pi * (j + 0.5) / n
        c, q = math.cos(a), math.sin(a)
        l = rnd.uniform(0.20, 0.27) * (1.35 if j in (3, 4, 12, 13) else 1.0)
        at = COMB + np.array((c * 0.340, q * 0.355, 0.045))
        out = np.array((c, q, 0))
        m.add(horn([at - (0, 0, 0.05), at + out * l * 0.42 + (0, 0, l * 0.38), at + out * l * 0.52 + (0, 0, l * 0.95)], 0.042, ivory(l * 1.3), (5, 4), (16, 24), rings=0.002, blunt=1.8 if j % 5 else 4.0).on("comb").set(dens=0.9))

    # somebody has crowned her: a garland of twisted cloth, woven through the fence
    def cloth(t):
        s = t.q[:, 0]
        twist = np.sin(s * 42 + np.arctan2(t.N[:, 2], t.N[:, 0] * 0.7 + t.N[:, 1] * 0.7) * 1.0)
        d = paint.plain(t, tile((0.46, 0.45, 0.47), t.n) * (1.02 + 0.20 * step(-0.2, 0.2, twist))[:, None], 0.95, 0.0, 0.0, edgy=0.5)
        d["team"][:] = 1.0
        return d

    def round_(a):
        return COMB + np.array((math.cos(a) * 0.435, math.sin(a) * 0.450, 0.125 - 0.075 * math.sin(a) ** 2 - 0.01 * math.cos(a * 2)))
    m.add(limb([round_(a) for a in np.linspace(0, 2 * math.pi, 25)], [0.038 + 0.009 * (i % 2) for i in range(25)], (6, 30), (24, 170), cloth, up=(0, 0, 1)).on("comb").set(ghost=True))

    def tail(side, x0):
        def fn(u, v):
            w = 0.048 + 0.022 * v
            notch = 0.05 * np.abs((u - 0.5) * 2) * step(0.85, 1.0, v)
            y = 0.470 + 0.250 * np.sin(v * 1.35)
            z = 0.625 - 0.335 * v ** 1.5 + 0.03 * np.sin(v * 3.1)
            return np.stack([x0 - 0.05 * v + (u - 0.5) * 2 * w, side * y, z - notch], -1)
        return sheet(fn if side > 0 else (lambda u, v: fn(1 - u, v)), (3, 7), (30, 70), 0.014, cloth).on("comb").set(ghost=True)
    m.add(tail(1, 0.06), tail(1, -0.14), tail(-1, 0.06), tail(-1, -0.14))

    # head
    def face(t):
        P = fold(t.P)
        a = mix(tile("#4a403c", t.n), tile("#7a6b5e", t.n), step(0.27, 0.36, P[:, 2]))
        a = mix(a, tile("#b3a085", t.n), step(0.040, 0.030, np.abs(P[:, 1] - 0.075)) * step(0.33, 0.35, P[:, 2]))
        return paint.plain(t, a, 0.85, 0.0, 0.0, edgy=0.7)
    m.add(globe((0.150, 0.215, 0.130), (14, 8), (60, 40), face).move(0.775, 0, 0.300).on("head"))

    def eye(t):
        q = norm(fold(t.P) - EYE)
        up = q @ norm(np.array([[0.5, 0.4, 0.76]]))[0]
        a = mix(tile("#2a1712", t.n), tile("#a8501a", t.n), step(0.1, 0.5, up))
        a = mix(a, tile("#ffe0a8", t.n), step(0.84, 0.90, up))
        d = paint.plain(t, a, 0.3, 0.0, 0.0, edgy=0.0)
        d["emit"] = (0.8 * step(0.84, 0.90, up) + 0.15).astype(np.float32)
        return d
    m.add(both(globe((0.055, 0.050, 0.055), (9, 6), (36, 24), eye).move(*EYE).on("head").set(dens=2.0, ghost=True)))
    m.add(both(horn([(0.865, 0.085, 0.235), (0.965, 0.105, 0.195), (0.985, 0.025, 0.165)], 0.038, ivory(0.18), (6, 4), (20, 22)).on("jaw.L")))
    ring = lambda t: paint.plain(t, mix(tile("#3c3230", t.n), tile("#8d7a66", t.n), step(0.35, 0.65, np.abs(np.sin(t.q[:, 0] * 24)))), 0.85, 0.0, 0.0, edgy=0.5)
    m.add(both(limb([(0.830, 0.085, 0.360), (0.935, 0.170, 0.465), (1.040, 0.260, 0.470)], [0.032, 0.028, 0.024], (5, 4), (18, 34), ring).on("feel.L"),
               limb([(1.032, 0.253, 0.470), (1.150, 0.340, 0.440), (1.240, 0.400, 0.330)], [0.025, 0.019, 0.008], (5, 4), (18, 34), ring).on("feel2.L")))
    for i, x in enumerate(LEGS):
        r = (x + 0.03) * 0.34
        pts = np.array([(x, 0.230, 0.270), (x + r * 0.5, 0.500, 0.300), (x + r * 1.0, 0.690, 0.200), (x + r * 1.25, 0.745, 0.030)]) * (1, 1 - 0.20 * abs(x + 0.03), 1)
        m.add(both(limb(pts, [0.058, 0.050, 0.036, 0.018], (6, 6), (20, 50), ring).on(f"leg{i}.L").set(dens=0.8),
                   horn([pts[-1] + (0, -0.004, 0.02), pts[-1] + (0.01, 0.03, 0.0), pts[-1] + (0.03, 0.055, -0.028)], 0.020, ivory(0.08), (4, 3), (12, 12)).on(f"leg{i}.L")))
    m.add(both(horn([(-0.80, 0.130, 0.240), (-0.95, 0.200, 0.215), (-1.10, 0.215, 0.250)], 0.050, ivory(0.32), (6, 4), (20, 24)).on("seg6")))
    nest_moves.clips(m)
    m.build(textures)
    return m
