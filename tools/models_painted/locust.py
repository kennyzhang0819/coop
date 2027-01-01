"""The Locust: a grasshopper bred for one thing. Two thirds of it are hind legs; over its back two cases of straw green like a roof, with a
band of its owner's across; the head of a horse that bites."""
import math

import locust_moves
from beasts_brush import tile
from beasts_flies import both, globe, membrane, sheet, spline, wing
from brush import *
from model import Model

EYE = np.array((0.325, 0.076, 0.415))


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def body():
    from beasts_kit import Clay
    c = Clay(0.006)
    f = (-1, 0, 0)
    c.tube([(0.22, 0, 0.345), (0.08, 0, 0.330), (-0.06, 0, 0.305)], [(0.088, 0.105), (0.100, 0.108), (0.088, 0.092)], k=0.03, bone="body", flow=f, tag="trunk")
    c.tube([(-0.04, 0, 0.305), (-0.22, 0, 0.275), (-0.40, 0, 0.255), (-0.54, 0, 0.270)], [(0.086, 0.090), (0.078, 0.080), (0.056, 0.058), (0.018, 0.022)], k=0.02, bone="belly", flow=f, tag="trunk")
    h = dict(bone="head", tag="head", flow=f)
    c.tube([(0.245, 0, 0.415), (0.330, 0, 0.375), (0.395, 0, 0.285), (0.405, 0, 0.215)], [(0.062, 0.068), (0.070, 0.074), (0.054, 0.056), (0.030, 0.030)], k=0.02, up=(0, 1, 0), **h)
    c.ball(EYE, (0.048, 0.032, 0.056), k=0.008, bone="head", sides=True, cut=True)
    return c.fire()


def locust(textures=True):
    from beasts_kit import horn
    from shapes import limb
    m = Model("locust", "beasts")
    b = m.bone
    b("body", (0.02, 0, 0.320))
    b("belly", (-0.06, 0, 0.305), "body")
    b("head", (0.22, 0, 0.385), "body")
    b("tip", (0.43, 0, 0.235), "head")
    b("jaw.L", (0.385, 0.036, 0.255), "head")
    b("feel.L", (0.355, 0.030, 0.450), "head")
    b("case.L", (0.150, 0.045, 0.435), "body")
    b("wing.L", (0.100, 0.050, 0.415), "body")
    LEG = {"A": ((0.170, 0.078, 0.270), (0.250, 0.215, 0.335), (0.335, 0.255, 0.0)), "B": ((0.060, 0.085, 0.262), (0.035, 0.250, 0.330), (0.020, 0.315, 0.0)), "C": ((-0.050, 0.088, 0.285), (-0.300, 0.200, 0.600), (-0.395, 0.265, 0.0))}
    for k, (h, n, a) in LEG.items():
        b(f"hip{k}.L", h, "body")
        b(f"knee{k}.L", n, f"hip{k}.L")
        b(f"foot{k}.L", a, f"knee{k}.L")
    c = body()

    def shell(t):
        x, y, z = fold(t.P).T
        T = lambda col: tile(col, t.n)
        ring = np.abs((((x + 0.02 * np.cos(z * 30)) / 0.075) % 1) - 0.5) * 2
        back = step(-0.03, -0.05, x)
        a = mix(T("#403c28"), T("#665f3c"), step(0.27, 0.36, z))
        a = mix(a, T("#3a2c1c"), back * step(0.20, 0.08, ring))
        a = mix(a, T("#8b8a52"), back * step(0.80, 0.90, ring))
        a = mix(a, T("#a39a78"), step(0.250, 0.235, z) * step(0.30, 0.25, x))
        H = step(0.235, 0.25, x + 0.3 * (z - 0.38))
        a = mix(a, T("#665f3c"), H)
        a = mix(a, T("#bdb391"), H * step(0.030, 0.022, np.abs(y - 0.055 + 0.25 * (0.35 - z))) * step(0.37, 0.35, z))      # two pale tears down the face
        a = mix(a, T("#3a2c1c"), H * step(0.26, 0.245, z))
        collar = step(0.014, 0.008, np.abs(x - 0.212 + 0.15 * (z - 0.35)))
        return paint.plain(t, mix(a, T("#3a2c1c"), collar), 0.8, 0.0, 0.0, edgy=0.7)
    m.add(both(c.part(620, [shell], off=0.002, regions=c.cuts)))

    def eye(t):
        q = norm(fold(t.P) - EYE)
        up = q @ norm(np.array([[0.4, 0.5, 0.76]]))[0]
        a = mix(tile("#4a2c10", t.n), tile("#b98420", t.n), step(0.1, 0.45, up))
        a = mix(a, tile("#ffeab0", t.n), step(0.86, 0.92, up))
        d = paint.plain(t, a, 0.3, 0.0, 0.0, edgy=0.0)
        d["emit"] = (0.7 * step(0.86, 0.92, up) + 0.15).astype(np.float32)
        return d
    m.add(both(globe((0.050, 0.034, 0.058), (9, 6), (36, 24), eye).move(*EYE).on("head").set(dens=2.0, ghost=True)))

    def ivory(long, root="#3a2c1c"):
        def s(t):
            k = t.q[:, 0] / long
            return paint.plain(t, mix(mix(tile(root, t.n), tile("#a08d6c", t.n), step(0.06, 0.16, k)), tile("#dccfb2", t.n), step(0.45, 0.55, k)), 0.8, 0.0, 0.0, edgy=0.6)
        return s
    m.add(both(horn([(0.385, 0.040, 0.262), (0.440, 0.050, 0.218), (0.452, 0.010, 0.170)], 0.021, ivory(0.11), (5, 4), (16, 20)).on("jaw.L"),
               limb([(0.355, 0.028, 0.445), (0.470, 0.075, 0.560), (0.600, 0.135, 0.570)], [0.013, 0.010, 0.006], (4, 5), (12, 30), lambda t: paint.plain(t, tile("#3a2c1c", t.n), 0.9, edgy=0.3)).on("feel.L")))
    m.add(horn([(0.235, 0, 0.440), (0.16, 0, 0.505), (0.04, 0, 0.535)], 0.040, ivory(0.24), (6, 4), (20, 24), flat=0.6).on("body"))      # a crest

    # the roof
    def roof(u, v):
        ridge = np.stack([0.175 - 0.80 * v, 0.006 + 0.012 * v, 0.448 - 0.055 * v - 0.055 * v ** 2], -1)
        w = 0.155 * np.clip(np.sin(np.pi * np.clip(0.13 + 0.80 * v, 0, 1)), 0, 1) ** 0.6
        out = np.array((-0.06, 0.66, -0.75))
        k = u
        return ridge + out * (k * w)[..., None] + np.array((0, 0.20, 0.12)) * (w * np.sin(np.pi * np.clip(k, 0, 1)))[..., None] * 0.9

    def cased(t):
        u = (t.q[:, 0] - t.q[:, 0].min()) / np.ptp(t.q[:, 0])
        v = (t.q[:, 1] - t.q[:, 1].min()) / np.ptp(t.q[:, 1])
        rim = np.maximum(step(0.88, 0.92, u), np.maximum(step(0.955, 0.97, v), step(0.03, 0.015, v)))
        vein = step(0.020, 0.008, np.abs((((u * 1.0 - 0.9 * v) * 3.2) % 1) - 0.5) / 3.2)
        tip = step(0.86, 0.89, v + 0.04 * np.sin(u * 9))
        band = step(0.235, 0.245, v + 0.03 * u) * step(0.475, 0.465, v + 0.03 * u)
        sew = np.maximum(step(0.222, 0.230, v + 0.03 * u) * (1 - step(0.237, 0.245, v + 0.03 * u)), step(0.467, 0.475, v + 0.03 * u) * (1 - step(0.482, 0.490, v + 0.03 * u)))
        a = mix(tile("#5e5836", t.n), tile("#8f824e", t.n), step(0.2, 0.9, v)) * (1.14 - 0.40 * vein - 0.18 * step(0.45, 0.7, u))[:, None]
        a = mix(a, tile((0.45, 0.44, 0.46), t.n), band)
        a = mix(a, tile("#c4b27c", t.n), sew)
        a = mix(a, tile("#4a3a22", t.n), tip)
        a = mix(a, tile("#c4b27c", t.n), rim)
        under = (t.q[:, 2] < -0.5).astype(np.float32)
        a = mix(a, tile("#3a2c1c", t.n), under)
        d = paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.5)
        d["team"] = (band * (1 - rim) * (1 - under)).astype(np.float32)
        return d
    m.add(both(sheet(roof, (5, 9), (50, 100), 0.012, cased).on("case.L").set(ghost=True, dens=1.2)))
    w = wing((0.100, 0.040, 0.372), (-0.500, 0.045, 0.318), (0.008, 0.016, 0.020, 0.018, 0.006), (0.008, 0.020, 0.032, 0.030, 0.010), membrane("#a89a70", "#6e5c3c", "#4a3018", veins=4), ("wing.L", "wing.L"), lo=(4, 7))
    m.add(both(w.on("wing.L").set(ghost=True)))

    def shank(t):
        s = t.q[:, 0]
        a = mix(tile("#46432c", t.n), tile("#716b46", t.n), step(0.2, 0.8, t.N[:, 2]))
        a = mix(a, tile("#3a2c1c", t.n), step(0.66, 0.74, np.abs(np.sin(s * 15))))
        return paint.plain(t, a, 0.85, 0.0, 0.0, edgy=0.6)
    for k in "AB":
        h, n, a = (np.array(x) for x in LEG[k])
        m.add(both(limb([h, (h + n) / 2 + (0, 0, 0.02), n], [0.030, 0.026, 0.019], (5, 4), (16, 24), shank).on(f"hip{k}.L"), limb([n + (0, 0, 0.006), (n + a) / 2 + (0, 0.02, 0), a + (0.01, 0, 0.012), a + (0.045, 0.01, 0.008)], [0.020, 0.015, 0.011, 0.008], (4, 5), (16, 30), shank).on(f"knee{k}.L")))
    h, n, a = (np.array(x) for x in LEG["C"])
    m.add(both(limb([h + (0.01, 0, -0.01), h * 0.7 + n * 0.3 + (0, 0.012, 0), h * 0.35 + n * 0.65, n], [(0.046, 0.056), (0.052, 0.074), (0.036, 0.046), (0.026, 0.028)], (7, 6), (28, 44), shank, up=(-0.8, 0, 0.5)).on("hipC.L"),
               limb([n + (0.004, 0, 0.012), n * 0.5 + a * 0.5 + (-0.012, 0.01, 0), a + (0, 0, 0.022)], [0.026, 0.020, 0.016], (5, 5), (18, 36), shank).on("kneeC.L"),
               limb([a + (-0.012, 0, 0.020), a + (0.055, 0.006, 0.018), a + (0.125, 0.012, 0.010)], [0.019, 0.018, 0.010], (5, 3), (16, 20), shank).on("footC.L")))
    for i in range(4):
        q = n * (0.72 - 0.17 * i) + a * (0.28 + 0.17 * i)
        m.add(both(horn([q + (0.01, 0, 0), q + (-0.035, 0.004, 0.010), q + (-0.070, 0.006, -0.006)], 0.012, ivory(0.08), (4, 3), (10, 12)).on("kneeC.L")))
    locust_moves.clips(m)
    m.build(textures)
    return m
