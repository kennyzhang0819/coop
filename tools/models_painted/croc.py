"""The Burrower: a crocodile that has put its ribs on outside. Ten tusks arch over a back in the owner's colour, hands like spades carry
them under the ground, and when he lies there only the tusks look out."""
import math

import croc_moves
from beasts_brush import Locks, furrows, glare, locked, tile
from brush import *
from model import Model

EYE, LOOK = np.array((0.872, 0.118, 0.562)), np.array((0.42, 0.66, 0.60))
RIBS = ((0.36, 0.72), (0.15, 0.95), (-0.08, 1.05), (-0.31, 0.94), (-0.52, 0.70))


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def scutes(P):
    """Shields in rows down the back: (which row from the middle, 0 border .. 1 middle of its own, number along)"""
    q = fold(P)
    w = 0.108 * (1 - 0.42 * step(-0.55, -1.30, q[:, 0]))
    r = q[:, 1] / w
    row = np.floor(r).astype(int)
    l = 0.118
    s = (q[:, 0] + 0.5 * l * (row % 2)) / l
    i = np.floor(s).astype(int)
    u, v = (r - row - 0.5) * 2, (s - i - 0.5) * 2
    e = 1 - (np.abs(u) ** 2.6 + np.abs(v + 0.25 * u * u) ** 2.6) ** (1 / 2.6)      # rounded, its rear edge drawn out
    return row, np.clip(e, 0, 1), i


def back(P, N):
    """1 where the shields lie."""
    q = fold(P)
    wide = np.interp(q[:, 0], (-1.5, -1.0, -0.55, 0.3, 0.50, 0.62), (0.05, 0.13, 0.205, 0.215, 0.19, 0.10))
    return step(wide, wide - 0.012, q[:, 1]) * step(0.25, 0.45, N[:, 2]) * step(0.62, 0.58, q[:, 0]) * step(-1.52, -1.46, q[:, 0])


def body():
    from beasts_kit import Clay
    c = Clay(0.0085)
    f = (-1, 0, -0.15)
    c.tube([(0.55, 0, 0.37), (0.28, 0, 0.400), (0.0, 0, 0.405)], [(0.190, 0.155), (0.275, 0.190), (0.300, 0.205)], bone="chest", flow=f, tag="trunk")
    c.tube([(0.02, 0, 0.405), (-0.28, 0, 0.400), (-0.58, 0, 0.345)], [(0.300, 0.205), (0.295, 0.200), (0.185, 0.155)], bone="body", flow=f, tag="trunk")
    c.tube([(0.42, 0, 0.385), (0.62, 0, 0.410), (0.80, 0, 0.420)], [(0.200, 0.160), (0.172, 0.140), (0.165, 0.120)], k=0.05, bone="neck", flow=f, tag="neck")
    h = dict(bone="head", tag="head", flow=(-1, 0, 0))
    c.ball((0.860, 0, 0.430), (0.190, 0.180, 0.110), k=0.04, **h)
    c.ball((0.790, 0.140, 0.395), (0.135, 0.070, 0.090), k=0.025, sides=True, **h)
    c.tube([(0.93, 0, 0.425), (1.08, 0, 0.385), (1.24, 0, 0.365), (1.34, 0, 0.365)], [(0.130, 0.080), (0.088, 0.055), (0.074, 0.046), (0.070, 0.044)], k=0.03, up=(0, 1, 0), **h)
    c.ball((1.335, 0, 0.385), (0.066, 0.078, 0.046), k=0.02, **h)
    c.ball((1.350, 0.032, 0.425), (0.026, 0.022, 0.020), k=0.012, sides=True, **h)
    c.ball((1.368, 0.034, 0.440), 0.010, k=0.006, bone="head", cut=True, sides=True)
    c.ball((0.865, 0.105, 0.525), (0.070, 0.055, 0.060), k=0.02, sides=True, **h)      # eyes on knobs, as who looks out of water
    c.tube([(0.945, 0.088, 0.535), (0.865, 0.108, 0.592), (0.765, 0.112, 0.560)], [(0.020, 0.018), (0.034, 0.022), (0.028, 0.022)], k=0.025, sides=True, **h)
    c.ball(EYE + norm(LOOK[None])[0] * 0.014, 0.026, k=0.008, bone="head", cut=True, sides=True)
    c.tube([(0.78, 0, 0.325), (1.05, 0, 0.300), (1.5, 0, 0.300)], [(0.20, 0.026), (0.14, 0.022), (0.14, 0.022)], k=0.008, bone="head", cut=True)
    t = dict(flow=(-1, 0, -0.1), tag="trunk")
    c.tube([(-0.52, 0, 0.355), (-0.76, 0, 0.295), (-0.98, 0, 0.235)], [(0.185, 0.150), (0.140, 0.125), (0.110, 0.102)], k=0.05, bone="tail", **t)
    c.tube([(-0.96, 0, 0.240), (-1.18, 0, 0.180), (-1.34, 0, 0.140)], [(0.110, 0.102), (0.078, 0.080), (0.056, 0.060)], k=0.03, bone="tail2", **t)
    c.tube([(-1.32, 0, 0.145), (-1.50, 0, 0.110), (-1.68, 0, 0.100)], [(0.058, 0.060), (0.036, 0.042), (0.008, 0.012)], k=0.02, bone="tail3", **t)
    fl, bl = dict(sides=True, tag="limbF"), dict(sides=True, tag="limbB")
    c.muscle((0.34, 0.19, 0.42), (0.40, 0.475, 0.285), 0.130, 0.95, k=0.03, bone="legF.L", flow=(0, 1, -0.4), belly=0.5, **fl)
    c.tube([(0.385, 0.470, 0.305), (0.455, 0.545, 0.205), (0.500, 0.565, 0.130)], [(0.096, 0.100), (0.100, 0.096), (0.082, 0.076)], k=0.025, bone="foreF.L", flow=(0.2, 0.2, -1), **fl)
    c.tube([(0.490, 0.565, 0.125), (0.570, 0.590, 0.080), (0.655, 0.605, 0.065)], [(0.090, 0.064), (0.128, 0.050), (0.140, 0.040)], k=0.02, bone="pawF.L", flow=(1, 0, -0.3), up=(0, 0, 1), **fl)
    c.muscle((-0.38, 0.17, 0.38), (-0.36, 0.435, 0.245), 0.128, 0.9, k=0.03, bone="legB.L", flow=(0, 1, -0.4), belly=0.5, **bl)
    c.tube([(-0.365, 0.430, 0.265), (-0.455, 0.485, 0.175), (-0.495, 0.495, 0.105)], [(0.088, 0.090), (0.078, 0.076), (0.062, 0.060)], k=0.025, bone="shinB.L", flow=(-0.2, 0.2, -1), **bl)
    c.tube([(-0.495, 0.495, 0.105), (-0.400, 0.505, 0.050)], [(0.064, 0.054), (0.084, 0.042)], k=0.02, bone="pawB.L", flow=(0.5, 0, -1), **bl)
    return c.fire()


def jaw():
    from beasts_kit import Clay
    c = Clay(0.0065)
    h = dict(bone="jaw", tag="jaw", flow=(-1, 0, 0), up=(0, 1, 0))
    c.tube([(0.74, 0, 0.330), (0.95, 0, 0.312), (1.15, 0, 0.302), (1.335, 0, 0.302)], [(0.150, 0.045), (0.112, 0.036), (0.070, 0.030), (0.062, 0.028)], k=0.02, **{**h, "up": (0, 0, 1)})
    return c.fire()


def heap():
    """The earth he lies under, long as he is."""
    from beasts_kit import Clay
    rnd = np.random.default_rng(9)
    c = Clay(0.016)
    h = dict(bone="dirt", tag="dirt")
    c.ball((0.02, 0, 0.0), (0.92, 0.50, 0.19), k=0.04, **h)
    c.ball((-0.95, 0, 0.0), (0.42, 0.22, 0.10), k=0.06, **h)
    for k in range(15):
        a = math.radians(6 + 12 * k)
        r = rnd.uniform(0.06, 0.115)
        c.stone((0.02 + 0.88 * math.cos(a), 0.48 * math.sin(a), 0.03 + 0.02 * rnd.random()), (r * 1.2, r, r * 0.8), seed=k, k=0.03, bone="dirt", sides=True, tag="dirt")
    c.tube([(-2, 0, -0.30), (2, 0, -0.30)], [(1, 0.30), (1, 0.30)], k=0.004, bone="dirt", cut=True)
    return c.fire()


def croc(textures=True):
    from beasts_kit import horn
    from shapes import ball, both
    from snapper import earth
    m = Model("croc", "beasts")
    b = m.bone
    b("body", (-0.10, 0, 0.40))
    b("chest", (0.02, 0, 0.405), "body")
    b("neck", (0.50, 0, 0.395), "chest")
    b("head", (0.72, 0, 0.410), "neck")
    b("jaw", (0.78, 0, 0.345), "head")
    b("tip", (1.34, 0, 0.345), "head")
    b("tail", (-0.54, 0, 0.350), "body")
    b("tail2", (-0.97, 0, 0.238), "tail")
    b("tail3", (-1.33, 0, 0.143), "tail2")
    b("dirt", (0.0, 0, 0.0))
    for i, (x, h) in enumerate(RIBS):
        b(f"rib{i}.L", (x, 0.205, 0.500), "chest" if i < 2 else "body")
    b("legF.L", (0.35, 0.22, 0.40), "chest")
    b("foreF.L", (0.390, 0.475, 0.300), "legF.L")
    b("pawF.L", (0.500, 0.565, 0.125), "foreF.L")
    b("legB.L", (-0.38, 0.21, 0.36), "body")
    b("shinB.L", (-0.360, 0.430, 0.260), "legB.L")
    b("pawB.L", (-0.495, 0.495, 0.105), "shinB.L")
    c = body()
    head = lambda P: step(0.70, 0.76, P[:, 0])
    scales = Locks(c, 700, lambda P: 0.100 - 0.045 * head(P), lambda P: 0.082 - 0.034 * head(P), lambda P, N: 1 - 0.9 * back(P, N), 7, 0.12)
    line = furrows(c, 0.010, ("limbF", "limbB", "trunk", "neck"))

    def relief(P, N):
        row, e, i = scutes(P)
        k = back(P, N)
        keel = np.exp(-((fold(P)[:, 1] / 0.108 - row - 0.5) / 0.16) ** 2)
        return k * (0.030 * step(0.0, 0.35, e) + 0.022 * keel * step(0.2, 0.7, e))

    def skin(t):
        q = fold(t.P)
        x, y, z = q.T
        T = lambda col: tile(col, t.n)
        wob = 0.014 * np.sin(x * 23 + y * 15) + 0.008 * np.sin(z * 41)
        a = mix(T("#6b5636"), T("#85704a"), step(0.34, 0.44, z + wob))
        bar = step(0.22, 0.10, np.abs((((x + 0.10 * y) / 0.23) % 1) - 0.5)) * step(0.15, 0.21, y) * step(0.20, 0.26, z) * step(0.70, 0.60, x)
        a = mix(a, T("#3b2d22"), bar)
        a = mix(a, T("#a8966e"), step(0.27, 0.20, z + wob) * step(0.34, 0.28, y))      # pale belly
        a = mix(a, T("#3b2d22"), step(0.16, 0.10, z + wob) * step(0.38, 0.44, y))      # dark hands
        H = head(t.P)
        a = mix(a, T("#4a3a29"), H * step(0.455, 0.480, z + wob + 0.06 * np.clip(x - 0.95, 0, 1)))
        a = mix(a, T("#a8966e"), H * step(0.385, 0.365, z + wob))
        row, e, i = scutes(t.P)
        k = back(t.P, t.N)
        odd = 1 + 0.10 * np.sin(i * 2.7 + row * 1.9)
        shield = mix(T("#3b2d22"), T((0.45, 0.44, 0.46)) * (odd * (0.80 + 0.42 * step(0.30, 0.65, e)))[:, None], step(0.02, 0.08, e))
        a = a * (1 - 0.35 * line(t.P) * (1 - H) * (1 - k))[:, None]
        a = mix(a, shield, k)
        a = mix(a, T("#14100d"), step(0.054, 0.038, np.linalg.norm(q - EYE, axis=1)))
        d = paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.6)
        d["team"] = (k * step(0.02, 0.08, e)).astype(np.float32)
        return d
    bare = lambda P, N: (1 - back(P, N)) * (1 - step(1.18, 1.26, P[:, 0])) * (1 - step(0.064, 0.048, np.linalg.norm(fold(P) - EYE, axis=1)))
    m.add(both(c.part(2500, [locked(skin, scales, bare, root=0.80, tip=1.18, under=0.38, vary=0.12)], bump=relief, off=-0.002, regions=c.cuts, keep=lambda P: 0.40 + 0.5 * head(P), big=lambda P: 1 + 0.4 * head(P))))
    j = jaw()
    m.add(both(j.part(260, [lambda t: paint.plain(t, mix(tile("#a8966e", t.n), tile("#8a4442", t.n), step(0.5, 0.7, t.N[:, 2])), 0.9, 0.0, 0.0, edgy=0.6)], off=0.002, regions=j.cuts)))
    d = heap()
    m.add(both(d.part(380, [earth], off=0.0, regions=d.cuts, big=lambda P: np.full(len(P), 0.45)).set(ghost=True)))
    m.add(both(ball(0.033, 8, 28, glare(EYE, LOOK, 0.033, core="#f2ffb0", rim="#9ad01a", lid="#14100d", up=(0.2, -0.4, 1), high=0.85, wide=1.0, slit=0.13)).move(*EYE).on("head").set(dens=3.5, ghost=True)))

    def ivory(long, root="#4a3626"):
        def s(t):
            k = t.q[:, 0] / long
            a = mix(mix(tile(root, t.n), tile("#a08d6c", t.n), step(0.06, 0.16, k)), tile("#dccfb2", t.n), step(0.42, 0.52, k))
            return paint.plain(t, a, 0.8, 0.0, 0.0, edgy=0.7)
        return s
    for i, (x, h) in enumerate(RIBS):
        k = h / 1.05
        path = [(x + 0.02, 0.180, 0.455), (x, 0.320 * (0.9 + 0.1 * k), 0.50 + 0.14 * k), (x - 0.04, 0.400 * (0.85 + 0.15 * k), 0.50 + 0.34 * k), (x - 0.12, 0.345 * k, 0.50 + 0.55 * k), (x - 0.24, 0.215 * k, 0.50 + 0.66 * k)]
        m.add(both(horn(path, (0.062, 0.070, 0.070, 0.068, 0.056)[i], ivory(0.95 * k), (7, 7), (28, 54), rings=0.003, flat=0.72, up=(1, 0, 0), blunt=2.1).on(f"rib{i}.L").set(dens=1.1)))
    for x, h, bn in ((-0.72, 0.13, "tail"), (-0.86, 0.13, "tail"), (-1.02, 0.12, "tail2"), (-1.17, 0.105, "tail2")):
        at = c.onto(np.array([[x, 0.075, 0.6]]), 0.0, 5)[0]
        m.add(both(horn([at - (0, 0.01, 0.03), at + (-0.01, 0.02, h * 0.5), at + (-0.06, 0.035, h)], 0.036, ivory(h * 1.4), (5, 4), (16, 20)).on(bn)))
    # teeth that do not fit in the mouth
    for n, (x, y, up, l) in enumerate(((1.335, 0.066, 0, 0.085), (1.255, 0.070, 1, 0.080), (1.170, 0.078, 0, 0.075), (1.085, 0.094, 1, 0.075), (1.000, 0.118, 0, 0.070))):
        z = 0.322 if up else 0.352
        s = 1 if up else -1
        m.add(both(horn([(x, y - 0.014, z - s * 0.018), (x + 0.004, y + 0.012, z + s * l * 0.45), (x - 0.006, y + 0.006, z + s * l)], 0.019, ivory(l * 1.3, "#8a6a50"), (4, 3), (12, 14)).on("jaw" if up else "head")))
    # spades before, toes behind
    for dy, dx, l in ((-0.105, 0.045, 0.19), (-0.036, 0.075, 0.23), (0.036, 0.070, 0.22), (0.104, 0.035, 0.18)):
        a = np.array((0.655 + dx, 0.605 + dy, 0.072))
        m.add(both(horn([a - (0.05, 0, 0), a + (l * 0.45, dy * 0.25, 0.012), a + (l, dy * 0.45, -0.052)], 0.040, ivory(l * 1.25), (6, 4), (18, 20), flat=0.55, up=(0, 0, 1), blunt=2.4).on("pawF.L")))
    for dy, dx in ((-0.055, 0.045), (0.0, 0.065), (0.055, 0.045)):
        a = np.array((-0.385 + dx, 0.505 + dy, 0.050))
        m.add(both(horn([a - (0.03, 0, 0), a + (0.050, dy * 0.2, 0.004), a + (0.095, dy * 0.35, -0.040)], 0.023, ivory(0.13), (5, 3), (14, 16)).on("pawB.L")))
    croc_moves.clips(m)
    swell(m, {"head": 1.16, "jaw": (1.16, "head"), "tip": (1.16, "head"), "pawF.L": 1.10, "pawF.R": 1.10})
    m.build(textures)
    return m
