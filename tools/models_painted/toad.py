"""The Bile Toad: painted like the small frogs one must not touch, only that he is not small. Out of his back opens a crater with a rim
of bone, and what stands in it he throws over everybody's heads; his throat is the bellows for it."""
import math

import toad_moves
from beasts_brush import furrows, tile
from brush import *
from model import Model

EYE, LOOK = np.array((0.395, 0.262, 0.640)), np.array((0.62, 0.55, 0.58))
MOUTH = np.array((-0.215, 0.0, 0.665))      # the crater
PITS = ((-0.035, 0.235, 0.056), (-0.425, 0.205, 0.064))


def pit(x, y, r):
    """Its middle, on his skin."""
    return np.array((x, y, 0.385 + 0.27 * math.sqrt(max(0.05, 1 - (y / 0.42) ** 2 - ((x + 0.15) / 0.62) ** 2))))


def fold(P):
    return P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))


def body():
    from beasts_kit import Clay
    c = Clay(0.009)
    f = (-1, 0, -0.2)
    c.tube([(0.30, 0, 0.35), (0.02, 0, 0.40), (-0.32, 0, 0.39), (-0.62, 0, 0.27)], [(0.33, 0.20), (0.42, 0.26), (0.38, 0.26), (0.14, 0.11)], bone="body", flow=f, tag="trunk")
    c.ball(MOUTH + (0, 0, -0.085), (0.235, 0.225, 0.130), k=0.08, bone="body", flow=f, tag="trunk")
    h = dict(bone="head", tag="head", flow=(-1, 0, 0))
    c.tube([(0.16, 0, 0.44), (0.40, 0, 0.450), (0.60, 0, 0.415)], [(0.37, 0.19), (0.37, 0.150), (0.22, 0.085)], k=0.06, **h)
    c.ball((0.385, 0.255, 0.585), (0.105, 0.100, 0.095), k=0.035, sides=True, **h)      # the towers his eyes look out of
    c.tube([(0.17, 0.395, 0.375), (0.42, 0.335, 0.355), (0.60, 0.180, 0.350), (0.665, 0, 0.350)], [(0.040, 0.034), (0.046, 0.036), (0.046, 0.036), (0.046, 0.038)], k=0.022, sides=True, n=13, **h)      # lip
    c.ball((0.668, 0.045, 0.440), 0.011, k=0.006, bone="head", cut=True, sides=True)
    c.ball(EYE + norm(LOOK[None])[0] * 0.022, 0.066, k=0.010, bone="head", cut=True, sides=True)
    c.tube([(0.10, 0, 0.292), (0.80, 0, 0.292)], [(0.60, 0.032), (0.60, 0.032)], k=0.010, bone="head", cut=True)
    c.ball(MOUTH + (0, 0, 0.030), (0.140, 0.135, 0.085), k=0.020, bone="body", cut=True)
    for x, y, r in PITS:
        c.ball(pit(x, y, r) + np.array((-0.2, 0.55, 0.8)) * r * 0.30, r * 1.05, k=0.014, bone="body", cut=True, sides=True)
    bl, fl = dict(sides=True, tag="limbB"), dict(sides=True, tag="limbF")
    c.muscle((-0.42, 0.24, 0.35), (-0.03, 0.565, 0.310), 0.165, 0.80, k=0.030, bone="legB.L", flow=(0.5, 0.5, 0), belly=0.40, **bl)
    c.muscle((-0.02, 0.570, 0.315), (-0.345, 0.610, 0.105), 0.098, 0.85, k=0.022, bone="shinB.L", flow=(-0.6, 0, -0.6), belly=0.35, **bl)
    c.tube([(-0.350, 0.610, 0.115), (-0.22, 0.630, 0.060), (-0.08, 0.650, 0.045)], [(0.056, 0.052), (0.060, 0.042), (0.070, 0.036)], k=0.020, bone="pawB.L", flow=(1, 0, 0), **bl)
    for dy, dx in ((-0.085, 0.075), (-0.025, 0.125), (0.040, 0.120), (0.095, 0.060)):
        c.tube([(-0.10, 0.650 + dy * 0.5, 0.045), (-0.05 + dx, 0.655 + dy * 1.25, 0.030)], [(0.034, 0.030), (0.027, 0.022)], k=0.010, bone="pawB.L", flow=(1, 0, 0), n=3, **bl)
    c.muscle((0.14, 0.27, 0.36), (0.235, 0.515, 0.225), 0.110, 0.88, k=0.028, bone="legF.L", flow=(0.2, 0.8, -0.5), **fl)
    c.tube([(0.235, 0.510, 0.235), (0.310, 0.525, 0.140), (0.350, 0.500, 0.070)], [(0.072, 0.074), (0.070, 0.072), (0.052, 0.050)], k=0.020, bone="foreF.L", flow=(0.2, 0, -1), **fl)
    c.tube([(0.345, 0.500, 0.075), (0.395, 0.485, 0.045)], [(0.056, 0.046), (0.066, 0.036)], k=0.016, bone="pawF.L", flow=(1, -0.2, 0), **fl)
    for dy, dx in ((-0.085, 0.060), (-0.030, 0.105), (0.030, 0.100), (0.080, 0.055)):
        c.tube([(0.390, 0.485 + dy * 0.4, 0.042), (0.400 + dx, 0.475 + dy * 1.25, 0.030)], [(0.032, 0.028), (0.025, 0.021)], k=0.010, bone="pawF.L", flow=(1, 0, 0), n=3, **fl)
    return c.fire()


def jaw():
    from beasts_kit import Clay
    c = Clay(0.008)
    h = dict(bone="jaw", tag="jaw", flow=(-1, 0, -0.2))
    c.tube([(0.10, 0, 0.245), (0.36, 0, 0.225), (0.56, 0, 0.245)], [(0.365, 0.085), (0.325, 0.090), (0.165, 0.060)], k=0.03, **h)
    c.tube([(0.14, 0.375, 0.272), (0.40, 0.315, 0.276), (0.57, 0.165, 0.288), (0.625, 0, 0.292)], [(0.030, 0.026), (0.034, 0.028), (0.034, 0.028), (0.034, 0.030)], k=0.02, sides=True, n=13, **h)
    c.tube([(0.16, 0, 0.318), (0.40, 0, 0.318), (0.56, 0, 0.322)], [(0.300, 0.050), (0.255, 0.052), (0.120, 0.040)], k=0.012, cut=True, bone="jaw")
    return c.fire()


def dart(P):
    """Where the owner's colour runs: from the nostrils over the eyes down both flanks to the rump, and in bands round his limbs."""
    q = fold(P)
    x, y, z = q.T
    wob = 0.022 * np.sin(x * 17 + 1) + 0.014 * np.sin(x * 41 + y * 20)
    way = np.interp(x, (-0.62, -0.40, -0.05, 0.25, 0.45, 0.68), (0.10, 0.335, 0.385, 0.330, 0.170, 0.060))
    wide = np.interp(x, (-0.64, -0.45, -0.1, 0.2, 0.45, 0.70), (0.035, 0.070, 0.088, 0.072, 0.052, 0.02))
    stripe = (np.abs(y - way + wob) - wide) + 9 * (z < 0.36)
    hind = 0.046 - np.abs(((x * 0.75 + y * 0.9) / 0.235) % 1 - 0.5) * 0.235 + 0.3 * wob
    limb = np.where((y > 0.44) & (z < 0.44) & (z > 0.10), -hind - 0.006, 9.0)
    fore = np.where((y > 0.36) & (x > 0.12) & (z > 0.10) & (z < 0.33), np.abs(z - 0.215 + 0.5 * wob) - 0.030, 9.0)
    return np.minimum(stripe, np.where(x > 0.12, fore, limb))


def skin(clay):
    line = furrows(clay, 0.012, ("limbF", "limbB", "trunk"))
    rnd = np.random.default_rng(8)
    warts = np.array([(rnd.uniform(-0.55, 0.30), rnd.uniform(0.0, 0.40)) for _ in range(46)])
    size = rnd.uniform(0.012, 0.026, len(warts))

    def s(c):
        q = fold(c.P)
        x, y, z = q.T
        t = lambda k: tile(k, c.n)
        wob = 0.016 * np.sin(x * 23 + y * 13)
        a = mix(t("#2e2a2d"), t("#474144"), step(0.50, 0.58, z + wob) * step(0.66, 0.60, z))
        a = mix(a, t("#8d8272"), step(0.285, 0.235, z + wob) * step(0.46, 0.38, y))      # pale below
        a = mix(a, t("#211e21"), step(0.10, 0.05, z))
        head = step(0.16, 0.22, x)
        face = head * step(0.012, -0.012, y - np.interp(x, (0.17, 0.42, 0.60, 0.72), (0.440, 0.388, 0.245, 0.10)))
        lip = face * step(0.392, 0.380, z) * step(0.300, 0.306, z)
        a = mix(a, t("#9c907e"), lip)
        d, i = cKDTree(warts).query(np.column_stack([x, y]))
        bump = step(size[i], size[i] * 0.55, d) * step(0.46, 0.52, z) * step(0.44, 0.40, y)
        f = dart(c.P)
        bump = bump * step(0.02, 0.03, f)
        a = mix(a, t("#6e6666"), bump)
        team = step(0.006, -0.006, f)
        edge = step(0.026, 0.016, np.abs(f - 0.008)) * (1 - team)
        a = mix(a, t("#171416"), edge)
        a = mix(a, t((0.45, 0.44, 0.46)) * (1.20 - 0.34 * step(-0.050, -0.010, f))[:, None], team)
        # the crater and the small pits: a pale swollen rim, dark down inside
        holes = [(np.hypot(x - MOUTH[0], y - MOUTH[1]) + 9 * (z < 0.42), 0.152)] + [(np.linalg.norm(q - pit(*p), axis=1), p[2] * 1.10) for p in PITS]
        for e, r in holes:
            rim = step(r * 1.42, r * 1.30, e)
            a = mix(a, t("#a89a86"), rim)
            a = mix(a, t("#5a5230"), step(r * 1.04, r * 0.94, e))
            team = team * (1 - rim)
        a = mix(a, t("#161316"), step(0.096, 0.082, np.linalg.norm(q - EYE, axis=1)))
        a = mix(a, t("#8a4150"), face * step(0.300, 0.292, z) * step(0.262, 0.268, z))      # the roof of his mouth
        a = a * (1 - 0.35 * line(c.P) * (1 - head))[:, None]
        d_ = paint.plain(c, a, 0.8, 0.0, 0.0, edgy=0.75)
        d_["edgy"] = (0.75 - 0.60 * head).astype(np.float32)
        d_["team"] = team.astype(np.float32)
        d_["h"] += 0.004 * bump
        return d_
    return s


def goo(c):
    """Bile, standing: a skin of light on something deep."""
    up = np.clip(c.N[:, 2], 0, 1)
    q = c.P
    a = mix(tile("#6f8212", c.n), tile("#b6c832", c.n), step(0.35, 0.50, up))
    a = mix(a, tile("#e8ee70", c.n), step(0.78, 0.86, up))
    d = paint.plain(c, a, 0.5, 0.0, 0.0, edgy=0.0)
    d["emit"] = (0.35 + 0.6 * step(0.3, 0.8, up)).astype(np.float32)
    return d


def toad_eye(c):
    """Gold, with a pupil that lies on its side; the lid cuts it off above."""
    q = (fold(c.P) - EYE) / 0.082
    look = norm(LOOK[None])[0]
    s = norm(np.cross((0, 0, 1.0), look)[None])[0]
    w = np.cross(look, s)
    x, y = q @ s, q @ w
    a = mix(tile("#ffe07a", c.n), tile("#e8820e", c.n), step(0.20, 0.62, np.hypot(x * 0.8, y)))
    pupil = step(1.0, 0.78, np.hypot(x / 0.56, y / 0.19))
    a = mix(a, tile("#140c0a", c.n), pupil)
    glint = step(0.17, 0.11, np.hypot(x + 0.26, y - 0.24))
    a = mix(a, np.ones((c.n, 3), np.float32), glint)
    lid = np.maximum(step(0.44, 0.50, y + 0.12 * x), step(0.80, 0.86, np.hypot(x, y)))
    a = mix(a, tile("#2b2729", c.n), lid)
    d = paint.plain(c, a, 0.4, 0.0, 0.0, edgy=0.0)
    d["emit"] = ((1 - lid) * np.maximum(1 - pupil, glint) * 0.85).astype(np.float32)
    return d


def toad(textures=True):
    from beasts_kit import egg, horn
    from shapes import ball, both
    m = Model("toad", "beasts")
    b = m.bone
    b("body", (-0.14, 0, 0.38))
    b("head", (0.12, 0, 0.42), "body")
    b("jaw", (0.12, 0, 0.29), "head")
    b("throat", (0.30, 0, 0.200), "jaw")
    b("eye.L", tuple(EYE), "head")
    b("load", tuple(MOUTH + (0, 0, -0.045)), "body")
    b("tip", tuple(MOUTH + (0.02, 0, 0.10)), "body")
    b("legF.L", (0.145, 0.300, 0.355), "body")
    b("foreF.L", (0.235, 0.512, 0.230), "legF.L")
    b("pawF.L", (0.350, 0.500, 0.070), "foreF.L")
    b("legB.L", (-0.38, 0.270, 0.350), "body")
    b("shinB.L", (-0.025, 0.567, 0.312), "legB.L")
    b("pawB.L", (-0.350, 0.610, 0.110), "shinB.L")
    c = body()
    head = lambda P: step(0.14, 0.22, P[:, 0]) * step(0.27, 0.30, P[:, 2])
    hide = skin(c)
    m.add(both(c.part(2700, [hide], off=0.003, regions=c.cuts, keep=lambda P: 0.35 + 0.35 * head(P) + 0.3 * step(0.12, 0.06, P[:, 2]), big=lambda P: 1 + 0.25 * head(P))))
    j = jaw()

    def under(t):
        q = fold(t.P)
        a = mix(tile("#8d8272", t.n), tile("#b0a38e", t.n), step(0.268, 0.276, q[:, 2]))
        a = mix(a, tile("#8a4150", t.n), step(0.272, 0.280, q[:, 2] + 0.02 * q[:, 0]) * step(0.0, 0.02, 0.290 - 0.52 * np.clip(q[:, 0] - 0.30, 0, 1) ** 1.2 - q[:, 1]))
        return paint.plain(t, a, 0.9, 0.0, 0.0, edgy=0.6)
    m.add(both(j.part(420, [under], off=0.002, regions=j.cuts)))
    sac = lambda t: paint.plain(t, mix(mix(tile("#a59880", t.n), tile("#c9bb98", t.n), step(0.20, 0.10, t.P[:, 2])), tile("#7f7266", t.n), step(0.90, 0.97, np.abs(np.sin(t.P[:, 0] * 34 + 3 * t.P[:, 1] ** 2)))), 0.8, 0.0, 0.0, edgy=0.3)
    m.add(egg((0.215, 0.245, 0.085), 12, 30, sac).move(0.315, 0, 0.190).on("throat").set(ghost=True))
    m.add(both(ball(0.082, 9, 32, toad_eye).move(*EYE).on("eye.L").set(dens=2.2, ghost=True)))
    m.add(egg((0.142, 0.136, 0.070), 12, 30, goo).move(*(MOUTH + (0, 0, -0.030))).on("load").set(dens=1.3, ghost=True))
    for x, y, r in PITS:
        at = pit(x, y, r) - np.array((-0.1, 0.25, 0.4)) * r * 0.5
        m.add(both(egg((r * 0.92, r * 0.92, r * 0.80), 8, 22, goo).move(*at).on("body").set(dens=1.2, ghost=True)))
    bony = lambda long: (lambda t: paint.plain(t, mix(mix(tile("#54484a", t.n), tile("#a99c86", t.n), step(0.10, 0.22, t.q[:, 0] / long)), tile("#d8ccb2", t.n), step(0.55, 0.66, t.q[:, 0] / long)), 0.8, 0.0, 0.0, edgy=0.8))
    for k in range(7):      # the rim of the crater: what is left of his ribs
        a = math.radians(-154 + 51.3 * k)
        u = np.array((math.cos(a), math.sin(a), 0))
        at = c.onto((MOUTH + u * 0.185 + (0, 0, 0.05))[None], -0.012, 5)[0]
        h = 0.155 - 0.045 * math.cos(a)
        m.add(horn([at, at + u * h * 0.30 + (0, 0, h * 0.50), at + u * h * 0.18 + (0, 0, h * 1.05)], 0.036, bony(h * 1.1), (6, 4), (20, 24), blunt=1.8).on("body"))
    m.add(both(horn([(0.29, 0.300, 0.650), (0.205, 0.355, 0.735), (0.085, 0.385, 0.790)], 0.040, bony(0.25), (6, 5), (20, 26), rings=0.002).on("head"),
               horn([(0.255, 0.345, 0.480), (0.185, 0.445, 0.545), (0.075, 0.490, 0.585)], 0.036, bony(0.2), (5, 4), (18, 24)).on("head")))
    for x, y, h, r in ((0.585, 0.185, 0.145, 0.026), (0.455, 0.305, 0.125, 0.024), (0.625, 0.065, 0.085, 0.018)):      # out of the lower jaw
        o = np.array((0.35, 0.35 if y > 0.1 else 0.1, 0))
        m.add(both(horn([(x, y, 0.270), (x + o[0] * h * 0.5, y + o[1] * h * 0.5, 0.270 + h * 0.5), (x + o[0] * h * 0.3, y + o[1] * h * 0.3, 0.270 + h)], r, bony(h * 1.1), (5, 4), (16, 20)).on("jaw")))
    toad_moves.clips(m)
    swell(m, {"pawF.L": 1.12, "pawF.R": 1.12, "pawB.L": 1.10, "pawB.R": 1.10})
    m.build(textures)
    return m
