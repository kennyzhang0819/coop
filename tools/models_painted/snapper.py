"""The Snapper: a fortress with a beak. A low broad shell in three rows of spiked plates, each with a daub of the owner's colour, round
it a saw of bone; before it a head as wide as a man's chest, all jaw; behind it a saw of a tail."""
import math

import snapper_moves
from beasts_brush import Locks, furrows, glare, locked, tile
from brush import *
from model import Model

EYE, LOOK = np.array((0.790, 0.128, 0.512)), np.array((0.62, 0.62, 0.46))
MID = np.array([(x, 0.0) for x in (0.36, 0.13, -0.13, -0.39)] + [(x, y) for x, y in ((0.27, 0.255), (0.01, 0.300), (-0.25, 0.265), (-0.45, 0.165))])      # the plates, seen from above


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def plates(P):
    """(which plate, how far from its border, how far from its middle 0 .. 1)"""
    q = fold(P)[:, :2] / np.array((1.0, 0.92))
    both_ = np.concatenate([MID, MID[4:] * (1, -1)])
    d = np.linalg.norm(q[:, None] - both_[None], axis=2)
    s = np.sort(d, 1)
    i = d.argmin(1)
    i = np.where(i >= len(MID), i - 4, i)
    edge = (s[:, 1] - s[:, 0]) * 0.5
    return i, edge, s[:, 0] / np.maximum(s[:, 0] + edge, 1e-4)


def rim(P):
    """0 on the dome, 1 on the saw round it."""
    q = fold(P)
    e = np.hypot((q[:, 0] + 0.05) / 0.60, q[:, 1] / 0.49)
    return step(0.885, 0.915, e)


def dome(P, N):
    i, edge, m = plates(P)
    r = rim(P)
    h = 0.060 * np.clip(1 - m, 0, 1) ** 1.3 - 0.022 * step(0.022, 0.0, edge)      # each rises to a boss, a furrow between them
    ring = np.sin(m * math.pi * 5) * 0.005
    return (h + ring) * (1 - r) * step(0.2, 0.5, N[:, 2])


def shell():
    from beasts_kit import Clay
    c = Clay(0.009)
    h = dict(bone="shell", tag="shell", flow=(-1, 0, 0))
    c.ball((-0.05, 0, 0.300), (0.575, 0.465, 0.385), k=0.02, **h)
    for k in range(11):      # the saw: eleven plates a side, the rear ones longer
        a = math.radians(14 + 15.6 * k)
        u = np.array((math.cos(a) * 0.60, math.sin(a) * 0.49, 0))
        d = norm(np.array([[math.cos(a) * 0.49, math.sin(a) * 0.60, 0]]))[0]
        at = np.array((-0.05, 0, 0.325)) + u * 0.90
        l = 0.125 + 0.060 * step(1.3, 2.8, a)
        c.tube([at - d * 0.04, at + d * l * 0.5, at + d * l + np.array((-0.045, 0, 0.035))], [(0.072, 0.050), (0.056, 0.034), (0.006, 0.006)], k=0.010, up=(0, 0, 1), sides=True, n=5, **h)
    c.tube([(-0.9, 0, 0.04), (0.9, 0, 0.04)], [(0.9, 0.225), (0.9, 0.225)], k=0.02, bone="shell", cut=True)
    c.ball((0.56, 0, 0.30), (0.20, 0.190, 0.155), k=0.03, bone="shell", cut=True)      # where the neck comes out
    return c.fire()


def body():
    from beasts_kit import Clay
    c = Clay(0.0075)
    f = (-1, 0, -0.2)
    c.tube([(0.42, 0, 0.31), (0.10, 0, 0.30), (-0.30, 0, 0.29), (-0.56, 0, 0.28)], [(0.20, 0.13), (0.38, 0.15), (0.34, 0.14), (0.10, 0.08)], bone="body", flow=f, tag="trunk")
    c.tube([(0.34, 0, 0.345), (0.50, 0, 0.400), (0.64, 0, 0.440)], [(0.165, 0.125), (0.150, 0.125), (0.140, 0.125)], k=0.05, bone="neck", flow=f, tag="neck")
    h = dict(bone="head", tag="head")
    c.ball((0.700, 0, 0.475), (0.175, 0.170, 0.115), k=0.04, flow=(-1, 0, 0), **h)
    c.ball((0.655, 0.118, 0.425), (0.115, 0.066, 0.088), k=0.02, d=(1, -0.2, 0), flow=(-1, 0.3, -0.2), sides=True, **h)      # jaw muscle
    c.tube([(0.77, 0, 0.490), (0.885, 0, 0.460), (0.975, 0, 0.395), (0.985, 0, 0.300)], [(0.128, 0.075), (0.092, 0.070), (0.046, 0.058), (0.010, 0.014)], k=0.035, flow=(-1, 0, 0), up=(0, 1, 0), **h)
    c.tube([(0.79, 0.090, 0.425), (0.88, 0.062, 0.395), (0.945, 0.025, 0.360)], [(0.026, 0.036), (0.022, 0.034), (0.014, 0.026)], k=0.018, flow=(-1, 0, 0), sides=True, **h)      # the cutting edge
    c.tube([(0.850, 0.052, 0.560), (0.770, 0.122, 0.580), (0.650, 0.152, 0.590)], [(0.020, 0.020), (0.030, 0.024), (0.022, 0.018)], k=0.016, flow=(-1, 0, 0.1), sides=True, **h)      # brow
    c.ball((0.935, 0.022, 0.468), 0.010, k=0.006, bone="head", cut=True, sides=True)
    c.ball(EYE + norm(LOOK[None])[0] * 0.012, 0.030, k=0.010, bone="head", cut=True, sides=True)
    c.tube([(0.60, 0, 0.365), (0.90, 0, 0.365)], [(0.115, 0.022), (0.045, 0.018)], k=0.012, bone="head", cut=True)
    c.tube([(-0.50, 0, 0.300), (-0.68, 0, 0.260), (-0.84, 0, 0.190)], [(0.110, 0.095), (0.080, 0.070), (0.052, 0.048)], k=0.04, bone="tail", flow=(-1, 0, -0.3), tag="tail")
    c.tube([(-0.83, 0, 0.195), (-1.00, 0, 0.105)], [(0.052, 0.048), (0.014, 0.014)], k=0.02, bone="tail2", flow=(-1, 0, -0.3), tag="tail")
    fl, bl = dict(sides=True, tag="limbF"), dict(sides=True, tag="limbB")
    c.muscle((0.22, 0.20, 0.32), (0.27, 0.475, 0.215), 0.115, 0.9, k=0.03, bone="legF.L", flow=(0, 1, -0.4), belly=0.5, **fl)
    c.tube([(0.255, 0.470, 0.235), (0.315, 0.505, 0.150), (0.355, 0.510, 0.095)], [(0.088, 0.088), (0.082, 0.078), (0.070, 0.066)], k=0.025, bone="foreF.L", flow=(0.2, 0.2, -1), **fl)
    c.tube([(0.350, 0.510, 0.100), (0.400, 0.515, 0.055)], [(0.074, 0.062), (0.084, 0.050)], k=0.02, bone="pawF.L", flow=(0.5, 0, -1), **fl)
    c.muscle((-0.36, 0.17, 0.31), (-0.37, 0.445, 0.205), 0.118, 0.9, k=0.03, bone="legB.L", flow=(0, 1, -0.4), belly=0.5, **bl)
    c.tube([(-0.375, 0.440, 0.225), (-0.455, 0.475, 0.145), (-0.485, 0.480, 0.095)], [(0.086, 0.086), (0.078, 0.076), (0.066, 0.062)], k=0.025, bone="shinB.L", flow=(-0.2, 0.2, -1), **bl)
    c.tube([(-0.485, 0.480, 0.100), (-0.425, 0.485, 0.050)], [(0.068, 0.056), (0.078, 0.046)], k=0.02, bone="pawB.L", flow=(0.5, 0, -1), **bl)
    return c.fire()


def jaw():
    from beasts_kit import Clay
    c = Clay(0.006)
    h = dict(bone="jaw", tag="jaw", flow=(-1, 0, -0.2))
    c.tube([(0.60, 0, 0.345), (0.76, 0, 0.318), (0.90, 0, 0.318), (0.945, 0, 0.350)], [(0.125, 0.050), (0.098, 0.038), (0.044, 0.030), (0.012, 0.016)], k=0.02, **h)
    c.tube([(0.66, 0, 0.362), (0.80, 0, 0.345), (0.89, 0, 0.345)], [(0.090, 0.022), (0.066, 0.018), (0.022, 0.012)], k=0.010, cut=True, bone="jaw")
    return c.fire()


def heap():
    """The earth he lies under."""
    from beasts_kit import Clay
    rnd = np.random.default_rng(5)
    c = Clay(0.014)
    h = dict(bone="dirt", tag="dirt")
    c.ball((-0.05, 0, 0.0), (0.66, 0.56, 0.20), k=0.03, **h)
    for k in range(13):
        a = math.radians(8 + 14 * k)
        r = rnd.uniform(0.055, 0.105)
        c.stone((-0.05 + 0.64 * math.cos(a), 0.54 * math.sin(a), 0.03 + 0.02 * rnd.random()), (r * 1.15, r, r * 0.8), seed=k, k=0.03, bone="dirt", sides=True, tag="dirt")
    c.tube([(-1, 0, -0.30), (1, 0, -0.30)], [(1, 0.30), (1, 0.30)], k=0.004, bone="dirt", cut=True)
    return c.fire()


HIDE, DARK, BONE = "#4d565a", "#2b3036", "#b3a58d"


def hide_(P):
    q = fold(P)
    x, y, z = q.T
    t = lambda c: tile(c, len(P))
    wob = 0.012 * np.sin(x * 31 + y * 17)
    a = mix(t(HIDE), t("#76797a"), step(0.17, 0.10, np.abs(z - 0.20)) * step(0.34, 0.44, y) * 0.35)
    a = mix(a, t(DARK), step(0.33, 0.24, z + wob) * step(0.34, 0.28, y))
    a = mix(a, t(DARK), step(0.12, 0.07, z + wob))
    head = step(0.58, 0.64, x)
    a = mix(a, t("#616a6c"), head * step(0.50, 0.54, z + wob))
    a = mix(a, t("#8f8a80"), head * step(0.43, 0.39, z + wob))      # pale throat
    f = x - 0.838 - 0.30 * np.clip(0.44 - z, 0, 1) - 0.10 * np.clip(z - 0.46, 0, 1)      # the beak ends in a clean edge before the eyes
    beak = step(0.0, 0.010, f)
    a = mix(a, t("#2a2528"), step(-0.020, -0.010, f))
    a = mix(a, t("#39414a"), head * step(0.556, 0.566, z) * (1 - beak))
    a = mix(a, mix(t(BONE), t("#7d6b5a"), step(0.90, 0.875, x)), beak)
    return mix(a, t("#14110f"), step(0.050, 0.036, np.linalg.norm(q - EYE, axis=1)))


def carapace(c):
    i, edge, m = plates(c.P)
    r = rim(c.P)
    q = fold(c.P)
    tone = np.array((0.95, 1.06, 0.97, 1.05, 1.02, 0.94, 1.04, 0.97))[i]
    a = mix(tile("#3a302d", c.n), tile("#564840", c.n), step(0.90, 0.84, m))
    line = step(0.030, 0.012, np.abs(m - 0.87))
    a = a * (tone * (1 - 0.30 * line))[:, None]
    wave_ = 0.06 * np.sin(np.arctan2(q[:, 1] - MID[i, 1], q[:, 0] - MID[i, 0]) * 5 + i)
    team = step(0.76, 0.71, m + wave_) * (1 - r)
    team = team * np.where(i == 7, 0, 1) * step(0.34, 0.38, c.P[:, 2])
    a = mix(a, tile((0.45, 0.44, 0.46), c.n) * (tone * (1.16 - 0.30 * step(0.25, 0.50, m)))[:, None], team)
    a = mix(a, tile("#241d1d", c.n), step(0.016, 0.006, edge) * (1 - r))
    bony = mix(tile("#54463d", c.n), tile(BONE, c.n), step(0.965, 0.995, np.hypot((q[:, 0] + 0.05) / 0.60, q[:, 1] / 0.49)))
    gap = step(0.90, 0.99, np.abs(np.cos((np.degrees(np.arctan2(q[:, 1] / 0.49, (q[:, 0] + 0.05) / 0.60)) - 14) / 15.6 * math.pi + math.pi / 2)))
    a = mix(a, bony * (1 - 0.40 * gap)[:, None], r)
    a = mix(a, tile("#2a2224", c.n), step(0.285, 0.272, c.P[:, 2]))      # its underside
    d = paint.plain(c, a, 0.9, 0.0, 0.0, edgy=0.8)
    d["team"] = (team * step(0.27, 0.28, c.P[:, 2])).astype(np.float32)
    return d


def earth(c):
    n = c.noise(0.25, 2, 7)
    a = mix(tile("#4a3a2c", c.n), tile("#6f573c", c.n), step(0.06, 0.13, c.P[:, 2] + 0.05 * (n - 0.5)))
    a = mix(a, tile("#8a7050", c.n), step(0.55, 0.80, c.N[:, 2]) * step(0.10, 0.17, c.P[:, 2]))
    return paint.plain(c, a, 0.95, 0.0, 0.0, edgy=0.4)


def snapper(textures=True):
    from beasts_kit import horn
    from shapes import ball, both
    m = Model("snapper", "beasts")
    b = m.bone
    b("body", (-0.05, 0, 0.31))
    b("shell", (-0.05, 0, 0.36), "body")
    b("neck", (0.36, 0, 0.345), "body")
    b("head", (0.58, 0, 0.425), "neck")
    b("jaw", (0.62, 0, 0.375), "head")
    b("tip", (0.96, 0, 0.37), "head")
    b("tail", (-0.52, 0, 0.295), "body")
    b("tail2", (-0.82, 0, 0.20), "tail")
    b("dirt", (-0.05, 0, 0.0))
    b("legF.L", (0.24, 0.24, 0.31), "body")
    b("foreF.L", (0.250, 0.470, 0.235), "legF.L")
    b("pawF.L", (0.355, 0.510, 0.100), "foreF.L")
    b("legB.L", (-0.36, 0.22, 0.30), "body")
    b("shinB.L", (-0.365, 0.440, 0.225), "legB.L")
    b("pawB.L", (-0.480, 0.480, 0.100), "shinB.L")
    c = body()
    head = lambda P: step(0.56, 0.62, P[:, 0])
    scales = Locks(c, 620, lambda P: 0.105 - 0.040 * head(P), lambda P: 0.090 - 0.034 * head(P), None, 4, 0.15)
    line = furrows(c, 0.010, ("limbF", "limbB", "trunk", "neck"))
    folds = lambda P: step(0.02, 0.0, np.abs(((P[:, 0] + 0.25 * P[:, 2]) * 17) % 1 - 0.5) * 0.2) * step(0.40, 0.44, P[:, 0]) * step(0.60, 0.56, P[:, 0])

    def skin(t):
        a = hide_(t.P)
        a = mix(a, tile("#7c3c3c", t.n), step(0.375, 0.365, t.P[:, 2]) * step(0.64, 0.66, t.P[:, 0]) * step(0.90, 0.86, t.P[:, 0]) * step(0.10, 0.07, np.abs(t.P[:, 1])))
        a = a * (1 - 0.35 * line(t.P) * (1 - head(t.P)))[:, None] * (1 - 0.35 * folds(t.P))[:, None]
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.6)
    bare = lambda P, N: (1 - step(0.80, 0.84, P[:, 0])) * (1 - step(0.060, 0.045, np.linalg.norm(fold(P) - EYE, axis=1))) * (1 - 0.8 * step(0.40, 0.44, P[:, 0]) * step(0.60, 0.56, P[:, 0]))
    m.add(both(c.part(2100, [locked(skin, scales, bare, root=0.80, tip=1.18, under=0.38, vary=0.12)], off=0.004, regions=c.cuts, keep=lambda P: 0.35 + 0.55 * head(P), big=lambda P: 1 + 0.5 * head(P))))
    j = jaw()
    m.add(both(j.part(300, [lambda t: paint.plain(t, mix(mix(tile("#8f8a80", t.n), tile(BONE, t.n), step(0.80, 0.83, t.P[:, 0])), tile("#8a4442", t.n), step(0.335, 0.345, t.P[:, 2]) * step(0.085, 0.07, np.abs(t.P[:, 1])) * step(0.90, 0.88, t.P[:, 0])), 0.9, 0.0, 0.0, edgy=0.7)], off=0.002, regions=j.cuts)))
    s = shell()
    m.add(both(s.part(1500, [carapace], bump=dome, off=-0.012, regions=s.cuts, big=lambda P: np.full(len(P), 1.1), reach=0.10)))
    d = heap()
    m.add(both(d.part(330, [earth], off=0.0, regions=d.cuts, big=lambda P: np.full(len(P), 0.5)).set(ghost=True)))
    m.add(both(ball(0.030, 7, 28, glare(EYE, LOOK, 0.030, core="#fff6b0", rim="#ff9a1a", up=(0.3, -0.3, 1), high=0.8, wide=1.0)).move(*EYE).on("head").set(dens=3.5, ghost=True)))
    brown = lambda long: (lambda t: paint.plain(t, mix(tile("#3a302d", t.n), mix(tile("#7a6856", t.n), tile("#b3a58d", t.n), step(0.55, 0.68, t.q[:, 0] / long)), step(0.14, 0.26, t.q[:, 0] / long)), 0.8, 0.0, 0.0, edgy=0.7))
    ivory = lambda long: (lambda t: paint.plain(t, mix(mix(tile("#4a3d36", t.n), tile("#a5957c", t.n), step(0.12, 0.24, t.q[:, 0] / long)), tile("#d2c5ab", t.n), step(0.55, 0.68, t.q[:, 0] / long)), 0.8, 0.0, 0.0, edgy=0.7))
    # a spike on each plate, leaning back; the ridge's are the tallest
    for i, (x, y) in enumerate(MID[:7]):
        at = s.onto(np.array([[x, y, 0.30 + 0.385 * math.sqrt(max(0, 1 - ((x + 0.05) / 0.575) ** 2 - (y / 0.465) ** 2))]]), 0.035, 3)[0]
        at[1] = 0 if y == 0 else at[1]
        n = s.normal(at[None])[0] * (1, 1 if y else 0, 1)
        h = (0.17, 0.21, 0.20, 0.15, 0.13, 0.15, 0.14, 0.10)[i]
        way = norm((n + np.array((-0.45, 0, 0.15)))[None])[0]
        p = horn([at - n * 0.05, at + n * h * 0.35 + way * h * 0.15, at + way * h * 0.72 + np.array((-0.01, 0, 0)), at + way * h + np.array((-0.045, 0, -0.015))], 0.060 if y == 0 else 0.050, (ivory if y == 0 else brown)(h * 1.2), (6, 5), (20, 26), rings=0.002, blunt=1.5).on("shell")
        m.add(p if y == 0 else both(p))
    for x, z, h, bn in ((-0.60, 0.355, 0.10, "tail"), (-0.72, 0.310, 0.10, "tail"), (-0.845, 0.235, 0.085, "tail2"), (-0.93, 0.18, 0.065, "tail2")):
        m.add(horn([(x + 0.02, 0, z - 0.05), (x - 0.01, 0, z + h * 0.5), (x - 0.06, 0, z + h)], 0.036, ivory(h * 1.4), (5, 4), (16, 20)).on(bn))
    m.add(both(horn([(0.67, 0.140, 0.585), (0.585, 0.170, 0.615), (0.49, 0.185, 0.675)], 0.030, ivory(0.22), (5, 4), (18, 24)).on("head"),
               horn([(0.645, 0.165, 0.455), (0.57, 0.205, 0.450), (0.49, 0.225, 0.480)], 0.026, ivory(0.2), (5, 4), (18, 24)).on("head")))
    for bn, x, y in (("pawF.L", 0.415, 0.515), ("pawB.L", -0.410, 0.485)):
        for dy, dx in ((-0.060, 0.045), (-0.020, 0.072), (0.022, 0.072), (0.062, 0.045)):
            a = np.array((x + dx * 0.6, y + dy, 0.056))
            m.add(both(horn([a - (0.03, 0, 0), a + (0.055, dy * 0.2, 0.004), a + (0.105, dy * 0.35, -0.050)], 0.025, ivory(0.15), (5, 3), (14, 18)).on(bn)))
    snapper_moves.clips(m)
    swell(m, {"head": 1.24, "jaw": (1.24, "head"), "tip": (1.24, "head"), "pawF.L": 1.16, "pawF.R": 1.16, "pawB.L": 1.08, "pawB.R": 1.08})
    m.build(textures)
    return m
