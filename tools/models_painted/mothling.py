"""The Mothling: a powder puff that bites. Too young to fly: the wings are two little flags that it beats all the same, whenever
it jumps. Somebody has tied a ribbon round its neck."""
import math

import mothling_moves
from beasts_brush import Locks, flames, locked, strands, tile
from beasts_flies import both, globe, sheet, spline
from brush import *
from model import Model

EYE = np.array((0.250, 0.088, 0.275))
LEGS = (((0.13, 0.075, 0.165), (0.235, 0.190, 0.190), (0.300, 0.205, 0.0)), ((0.02, 0.085, 0.155), (0.020, 0.225, 0.190), (0.010, 0.265, 0.0)), ((-0.08, 0.080, 0.155), (-0.190, 0.200, 0.195), (-0.260, 0.220, 0.0)))


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def body():
    from beasts_kit import Clay
    c = Clay(0.0052)
    f = (-1, 0, -0.1)
    c.ball((0.04, 0, 0.230), (0.140, 0.118, 0.112), k=0.03, bone="body", flow=f, tag="trunk")
    c.ball((0.195, 0, 0.250), (0.090, 0.092, 0.086), k=0.02, bone="head", flow=f, tag="head")
    c.ball((0.262, 0, 0.218), (0.040, 0.046, 0.038), k=0.02, bone="head", flow=f, tag="head")
    c.tube([(-0.06, 0, 0.215), (-0.20, 0, 0.205), (-0.33, 0, 0.225), (-0.39, 0, 0.255)], [0.085, 0.092, 0.060, 0.014], k=0.025, bone="belly", flow=f, tag="trunk")
    c.ball(EYE, (0.046, 0.034, 0.050), k=0.006, bone="head", sides=True, cut=True)
    return c.fire()


def mothling(textures=True):
    from beasts_kit import horn
    from shapes import limb
    m = Model("mothling", "beasts")
    b = m.bone
    b("body", (0.03, 0, 0.225))
    b("belly", (-0.07, 0, 0.215), "body")
    b("head", (0.13, 0, 0.245), "body")
    b("tip", (0.32, 0, 0.190), "head")
    b("jaw.L", (0.280, 0.030, 0.205), "head")
    b("feel.L", (0.235, 0.040, 0.325), "head")
    b("wing.L", (0.05, 0.070, 0.315), "body")
    for i, (h, k, a) in enumerate(LEGS):
        b(f"hip{i}.L", h, "body")
        b(f"knee{i}.L", k, f"hip{i}.L")
        b(f"foot{i}.L", a, f"knee{i}.L")
    c = body()
    locks = Locks(c, 340, 0.070, 0.032, lambda P, N: 1.0 * (P[:, 0] < 0.24), 3)

    def fluff(t):
        x, y, z = fold(t.P).T
        T = lambda col: tile(col, t.n)
        a = mix(T("#6d645e"), T("#a89e90"), step(0.19, 0.27, z))
        ring = np.abs(((x / 0.085) % 1) - 0.5) * 2
        back = step(-0.08, -0.10, x)
        a = mix(a, T("#4a3f3e"), back * step(0.55, 0.35, ring))
        H = step(0.135, 0.15, x + 0.2 * (z - 0.25))
        a = mix(a, T("#c2b8a6"), H)
        a = mix(a, T("#4a3f3e"), H * step(0.028, 0.018, y) * step(0.26, 0.28, z))
        a = mix(a, T("#4a3f3e"), H * step(0.205, 0.195, z))
        return paint.plain(t, a, 0.95, 0.0, 0.0, edgy=0.3)
    m.add(both(c.part(520, [locked(fluff, locks, lambda P, N: step(0.25, 0.21, P[:, 0]), root=0.68, tip=1.28)], off=0.002, regions=c.cuts)))

    def eye(t):
        q = norm(fold(t.P) - EYE)
        up = q @ norm(np.array([[0.45, 0.4, 0.8]]))[0]
        low = q @ norm(np.array([[0.5, 0.5, -0.4]]))[0]
        a = mix(tile("#1a1216", t.n), tile("#c8621a", t.n), step(0.35, 0.80, low))
        a = mix(a, tile("#ffffff", t.n), step(0.90, 0.93, up))
        d = paint.plain(t, a, 0.3, 0.0, 0.0, edgy=0.0)
        d["emit"] = np.maximum(0.9 * step(0.90, 0.93, up), 0.5 * step(0.35, 0.80, low)).astype(np.float32)
        return d
    m.add(both(globe((0.048, 0.036, 0.052), (9, 7), (36, 24), eye).move(*EYE).on("head").set(dens=2.4, ghost=True)))

    def ivory(long):
        return lambda t: paint.plain(t, mix(mix(tile("#4a3a36", t.n), tile("#a08d6c", t.n), step(0.06, 0.16, t.q[:, 0] / long)), tile("#e4d8bc", t.n), step(0.35, 0.45, t.q[:, 0] / long)), 0.8, 0.0, 0.0, edgy=0.5)
    m.add(both(horn([(0.282, 0.030, 0.212), (0.335, 0.046, 0.185), (0.345, 0.008, 0.145)], 0.020, ivory(0.12), (5, 4), (16, 18)).on("jaw.L")))

    def vane(u, v):
        stem = np.array([(0.235, 0.040, 0.325), (0.300, 0.100, 0.415), (0.400, 0.165, 0.430)])
        p = spline(stem, v)
        s = np.array((0.62, -0.74, 0.25))
        k = (u - 0.5) * 2
        w = 0.046 * np.sin(np.pi * np.clip(0.12 + 0.84 * v, 0, 1)) ** 0.7 * (1 - 0.30 * np.abs(((v * 6) % 1) * 2 - 1) * np.abs(k))
        return p + s * (k * w)[..., None] - np.array((0, 0, 1)) * (0.012 * k ** 2)[..., None]
    m.add(both(sheet(vane, (2, 9), (24, 70), 0.008, lambda t: paint.plain(t, mix(tile("#5d4a3e", t.n), tile("#3a2a24", t.n), step(0.012, 0.006, np.abs(t.q[:, 0]))), 0.9, edgy=0.3)).on("feel.L").set(ghost=True, dens=0.9)))

    def flag(u, v):
        lead = spline(np.array([(0.085, 0.070, 0.320), (0.085, 0.215, 0.400), (-0.030, 0.380, 0.425)]), v)
        trail = spline(np.array([(-0.040, 0.065, 0.305), (-0.160, 0.185, 0.345), (-0.185, 0.355, 0.385)]), v)
        p = lead + (trail - lead) * u[..., None]
        p[..., 0] -= 0.018 * np.abs(np.sin(u * math.pi * 3)) * step(0.7, 1.0, v)
        p[..., 2] += 0.016 * np.sin(np.pi * u) * v
        return p

    def banner(t):
        u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        hem = np.maximum(step(0.90, 0.93, v + 0.02 * np.sin(u * 20)), np.maximum(step(0.07, 0.04, u), step(0.93, 0.96, u)))
        e = np.hypot((u - 0.50) * 0.9, v - 0.58)
        ring, pupil, rim = step(0.155, 0.14, e), step(0.08, 0.065, e), step(0.20, 0.185, e)
        a = mix(tile("#6d645e", t.n), tile("#a9a6a4", t.n), step(0.16, 0.30, v))
        a = mix(a, tile("#4a4048", t.n), np.maximum(hem, rim))
        a = mix(a, tile("#e8a42a", t.n), ring)
        a = mix(a, tile("#1a1216", t.n), pupil)
        d = paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.2)
        d["emit"] = (0.5 * ring * (1 - pupil)).astype(np.float32)
        return d
    m.add(both(sheet(flag, (7, 6), (60, 50), 0.007, banner).on("wing.L").set(ghost=True, dens=1.5, through=0.3)))
    sock = lambda t: paint.plain(t, mix(tile("#a89e90", t.n), tile("#3a3032", t.n), step(0.10, 0.07, t.P[:, 2])), 0.95, 0.0, 0.0, edgy=0.3)
    for i, (h, k, a) in enumerate(LEGS):
        h, k, a = np.array(h), np.array(k), np.array(a)
        m.add(both(limb([h, (h + k) / 2 + (0, 0, 0.012), k], [0.034, 0.026, 0.018], (5, 4), (16, 20), sock).on(f"hip{i}.L"), limb([k + (0, 0, 0.006), (k + a) / 2, a + (0, 0, 0.010), a + (0.035, 0.006, 0.006)], [0.019, 0.019, 0.012, 0.007], (5, 5), (16, 26), sock).on(f"knee{i}.L")))
    rows = []
    for j, (x, n, l, w) in enumerate(((0.145, 4, 0.115, 0.075), (0.07, 4, 0.130, 0.085))):
        for q in range(n):
            if j == 0 and q < 2:      # room for the bow
                continue
            a = (q + 0.5 * j) * 0.62
            o = np.array((0.1, math.sin(a), math.cos(a)))
            at = c.onto((np.array((x, 0, 0.235)) + o * 0.12)[None], 0.0, 6)[0]
            rows.append((tuple(at), (-0.75, 0.6 * math.sin(a), 0.6 * math.cos(a) + 0.15), l, w, tuple(o), "body"))
    m.add(flames(rows, strands("#c9bfae", tip=1.25, root=0.5), "ruff", hook=0.12, lo=(3, 4), side=0))
    def silk(t):
        d = paint.plain(t, tile((0.46, 0.45, 0.47), t.n) * (1.0 + 0.14 * np.sin(t.q[:, 0] * 130))[:, None], 0.9, 0.0, 0.0, edgy=0.4)
        d["team"][:] = 1.0
        return d
    neck = [(0.128 + 0.030 * math.cos(a), 0.117 * math.sin(a), 0.243 + 0.112 * math.cos(a)) for a in np.linspace(math.pi, 3 * math.pi, 17)]
    m.add(limb(neck, [(0.020, 0.013)] * 17, (6, 18), (18, 110), silk, up=(1, 0, 0)).on("body").set(ghost=True))

    def loop(u, v):
        r = np.sin(np.pi * np.clip(v, 0, 1)) ** 0.6
        y = 0.006 + 0.125 * v
        return np.stack([0.155 - 0.045 * v + (u - 0.5) * 0.105 * (0.30 + 0.85 * v), y, 0.372 + 0.050 * r + 0.018 * np.cos((u - 0.5) * 2 * np.pi)], -1)

    def end(u, v):
        return np.stack([0.135 - 0.150 * v + (u - 0.5) * 2 * (0.018 + 0.012 * v), 0.012 + 0.085 * v, 0.378 + 0.030 * np.sin(v * 3.0) - 0.020 * np.abs(u - 0.5) * step(0.8, 1, v)], -1)
    m.add(both(sheet(loop, (4, 5), (30, 40), 0.016, silk).on("body").set(ghost=True), sheet(end, (2, 4), (20, 40), 0.008, silk).on("body").set(ghost=True)))
    m.add(globe((0.024, 0.022, 0.020), (7, 5), (20, 14), silk).move(0.155, 0, 0.378).on("body").set(ghost=True))
    mothling_moves.clips(m)
    m.build(textures)
    return m
