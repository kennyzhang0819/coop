"""The Quillback: a digger built like a barrel under a sunburst of banded quills, its face grown over with a mask of bone."""
import math

import numpy as np

import quillback_moves
from beasts_kit import Clay, bone, fur, hide, horn, iris, lock, v3
from model import Model
from paint import mix, noise, plain, rgb, step
from shapes import ball, both, limb, norm

GOLD, BROWN, LIGHT, NIGHT = rgb("#b56c22"), rgb("#452413"), rgb("#e8ac55"), rgb("#22130c")
EYE, LOOK = v3(0.650, 0.112, 0.560), v3(0.62, 0.62, 0.30)
TOES = ((-0.075, 0.060), (-0.027, 0.095), (0.027, 0.095), (0.075, 0.060))


def coat(P):
    n = len(P)
    x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
    a = np.tile(GOLD, (n, 1))
    wob = 0.035 * np.sin(x * 19 + z * 9) + 0.02 * np.sin(x * 43)
    a = mix(a, np.tile(LIGHT, (n, 1)), step(0.40, 0.55, z + wob) * step(0.16, 0.24, y) * 0.65)
    a = mix(a, np.tile(BROWN, (n, 1)), step(0.28, 0.16, z + wob) * 0.35)
    a = mix(a, np.tile(BROWN, (n, 1)), step(0.20, 0.10, y) * step(0.45, 0.55, z) * step(0.16, 0.08, x) * 0.95)      # under the quills
    band = np.abs(x + 0.35 * (z - 0.4) - 0.02 + wob * 0.4)       # a dark band behind the shoulder
    a = mix(a, np.tile(BROWN, (n, 1)), step(0.075, 0.035, band) * 0.8)
    a = mix(a, np.tile(LIGHT, (n, 1)), step(0.20, 0.34, x) * step(0.36, 0.46, z) * 0.85)
    a = mix(a, np.tile(NIGHT, (n, 1)), step(0.085, 0.05, np.linalg.norm(np.column_stack([x, y, z]) - EYE, axis=1)) * 0.95)
    return a


def body():
    c = Clay(0.0075)
    f = (-1, 0, -0.35)
    c.tube([(0.40, 0, 0.46), (0.22, 0, 0.47), (0.04, 0, 0.46)], [(0.19, 0.18), (0.265, 0.235), (0.27, 0.235)], bone="chest", flow=f, tag="trunk")
    c.tube([(0.08, 0, 0.46), (-0.18, 0, 0.45), (-0.42, 0, 0.40), (-0.60, 0, 0.34)], [(0.27, 0.235), (0.295, 0.245), (0.26, 0.215), (0.10, 0.09)], bone="body", flow=f, tag="trunk")
    c.tube([(0.34, 0, 0.50), (0.50, 0, 0.525), (0.62, 0, 0.505)], [(0.205, 0.185), (0.180, 0.150), (0.120, 0.110)], k=0.06, bone="head", flow=(-1, 0, 0.05), tag="head")
    c.tube([(0.60, 0, 0.500), (0.76, 0, 0.445), (0.90, 0, 0.400)], [(0.105, 0.085), (0.062, 0.055), (0.042, 0.040)], k=0.05, bone="head", flow=(-1, 0, 0), tag="head")
    c.ball((0.545, 0.125, 0.455), (0.10, 0.055, 0.075), k=0.04, bone="head", flow=(-1, 0.2, -0.3), sides=True, tag="head")
    c.ball((0.912, 0, 0.405), (0.028, 0.040, 0.030), k=0.012, bone="head", tag="head")
    c.ball((0.936, 0.018, 0.405), 0.011, k=0.006, bone="head", cut=True, sides=True)
    c.ball(EYE + norm(LOOK[None])[0] * 0.012, 0.030, k=0.014, bone="head", cut=True, sides=True)
    c.tube([(0.62, 0, 0.385), (0.86, 0, 0.350)], [(0.060, 0.026), (0.030, 0.016)], k=0.014, bone="head", cut=True)
    # ears
    c.tube([(0.440, 0.145, 0.610), (0.410, 0.185, 0.670), (0.375, 0.205, 0.715)], [(0.040, 0.018), (0.040, 0.014), (0.008, 0.006)], k=0.02, bone="ear.L", flow=(-0.4, 0.3, 1), up=(0.9, 0.3, 0.3), sides=True, tag="limbear")
    c.tube([(0.462, 0.158, 0.625), (0.430, 0.192, 0.672), (0.400, 0.205, 0.700)], [(0.025, 0.010), (0.025, 0.009), (0.004, 0.004)], k=0.006, bone="ear.L", up=(0.9, 0.3, 0.3), cut=True, sides=True)
    # shoulder and ham
    c.muscle((0.14, 0.14, 0.64), (0.29, 0.255, 0.36), 0.135, 0.62, k=0.04, bone="legF.L", flow=(-0.5, 0, -1), sides=True, tag="trunk")
    c.muscle((-0.22, 0.13, 0.60), (-0.33, 0.260, 0.29), 0.165, 0.62, k=0.04, bone="legB.L", flow=(-0.5, 0, -1), sides=True, tag="trunk")
    # legs: short pillars on hands made for digging
    c.tube([(0.26, 0.225, 0.42), (0.16, 0.265, 0.27)], [(0.105, 0.115), (0.080, 0.085)], k=0.04, bone="legF.L", flow=(-0.4, 0, -1), sides=True, tag="limbF")
    c.tube([(0.165, 0.265, 0.28), (0.21, 0.275, 0.18), (0.25, 0.275, 0.10)], [(0.080, 0.088), (0.074, 0.078), (0.066, 0.064)], k=0.03, bone="foreF.L", flow=(-0.2, 0, -1), sides=True, tag="limbF")
    c.tube([(0.25, 0.275, 0.10), (0.30, 0.275, 0.055)], [(0.074, 0.062), (0.080, 0.050)], k=0.025, bone="pawF.L", flow=(0.3, 0, -1), sides=True, tag="limbF")
    c.tube([(-0.30, 0.21, 0.40), (-0.20, 0.265, 0.25)], [(0.120, 0.135), (0.090, 0.100)], k=0.04, bone="legB.L", flow=(-0.4, 0, -1), sides=True, tag="limbB")
    c.tube([(-0.205, 0.265, 0.26), (-0.30, 0.275, 0.18), (-0.36, 0.275, 0.12)], [(0.086, 0.092), (0.068, 0.074), (0.056, 0.060)], k=0.03, bone="shinB.L", flow=(-0.5, 0, -1), sides=True, tag="limbB")
    c.tube([(-0.36, 0.275, 0.12), (-0.29, 0.275, 0.055)], [(0.060, 0.056), (0.076, 0.048)], k=0.025, bone="pawB.L", flow=(0.4, 0, -1), sides=True, tag="limbB")
    for b, x in (("pawF.L", 0.30), ("pawB.L", -0.285)):
        for dy, dx in TOES:
            c.tube([(x, 0.275 + dy * 0.6, 0.060), (x + dx * 0.7, 0.275 + dy, 0.058), (x + dx, 0.275 + dy * 1.05, 0.038)], [(0.032, 0.036), (0.034, 0.038), (0.028, 0.028)], k=0.014, bone=b, flow=(1, 0, -0.5), sides=True, tag="limbF" if b == "pawF.L" else "limbB", n=4)
    return c.fire()


def jaw():
    c = Clay(0.006)
    h = dict(bone="jaw", tag="jaw", flow=(-1, 0, -0.2))
    c.tube([(0.53, 0, 0.425), (0.70, 0, 0.352), (0.855, 0, 0.340)], [(0.092, 0.040), (0.058, 0.028), (0.028, 0.018)], k=0.02, **h)
    c.tube([(0.62, 0, 0.408), (0.74, 0, 0.372), (0.86, 0, 0.360)], [(0.048, 0.022), (0.036, 0.016), (0.018, 0.010)], k=0.010, cut=True, bone="jaw")
    return c.fire()


def mask():
    """Bone from the brow to the end of the snout, with holes for the eyes."""
    c = Clay(0.006)
    h = dict(bone="head", tag="mask")
    c.tube([(0.46, 0, 0.630), (0.62, 0, 0.585), (0.76, 0, 0.490), (0.905, 0, 0.428)], [(0.138, 0.098), (0.130, 0.078), (0.078, 0.056), (0.044, 0.032)], k=0.02, **h)
    c.tube([(0.46, 0.035, 0.695), (0.590, 0.085, 0.655), (0.705, 0.135, 0.600)], [(0.040, 0.034), (0.044, 0.034), (0.020, 0.016)], k=0.055, sides=True, **h)      # brow
    c.tube([(0.56, 0.128, 0.520), (0.68, 0.100, 0.475), (0.80, 0.062, 0.430)], [(0.020, 0.030), (0.022, 0.024), (0.010, 0.012)], k=0.025, sides=True, **h)      # cheek
    c.tube([(0.54, 0, 0.715), (0.70, 0, 0.590), (0.88, 0, 0.462)], [(0.022, 0.026), (0.016, 0.020), (0.012, 0.010)], k=0.030, **h)      # keel
    c.ball(EYE + v3(0.006, 0.016, -0.006), (0.044, 0.040, 0.030), k=0.010, d=(1, -0.35, -0.25), cut=True, sides=True, **h)
    c.tube([(0.30, 0, 0.42), (0.62, 0, 0.440), (0.95, 0, 0.345)], [(0.30, 0.095), (0.30, 0.075), (0.2, 0.055)], k=0.008, cut=True, **h)      # open below
    c.ball((0.345, 0, 0.60), (0.11, 0.30, 0.30), k=0.02, cut=True, **h)
    return c.fire()


def quills(m, c):
    """Rows from the neck to the rump, each leaning farther back than the last."""
    rnd = np.random.default_rng(7)

    def skin(c_):
        t = np.clip(c_.q[:, 0] / 0.60, 0, 1.2)
        n = c_.noise(0.05, 2, 21)
        dark = np.maximum(step(0.20, 0.06, t + 0.10 * (n - 0.5)), 0.8 * step(0.57, 0.60, t + 0.04 * (n - 0.5)) * step(0.675, 0.665, t))      # one band, or a crowd of them flickers
        a = mix(np.tile(rgb("#3a2218"), (c_.n, 1)), np.tile(rgb("#b08d5c"), (c_.n, 1)), step(0.24, 0.62, t + 0.10 * (n - 0.5)))      # dark at the root, or a group is a bed of flowers
        a = mix(a, np.tile(rgb("#3a2118"), (c_.n, 1)), dark)
        g = noise(np.column_stack([c_.q[:, 0] * 0.1, c_.q[:, 1], np.zeros(c_.n)]), 0.010, 2, 22)
        team = step(0.665, 0.68, t)
        a = mix(a, np.tile(np.array((0.78, 0.76, 0.76), np.float32), (c_.n, 1)), team)
        a = a * ((0.80 + 0.35 * g) * (0.70 + 0.30 * step(0.10, 0.36, t)))[:, None]      # baked alone, so the shade of the others is painted
        d = plain(c_, np.clip(a, 0, 1), 0.42, 0.0, 0.0, edgy=0.45, dirt=0.3, seamy=0.6)
        d["team"] = team
        d["h"] += 0.0015 * g
        return d
    kinds = []
    for i in range(4):
        b = rnd.uniform(-0.03, 0.03, 2)
        q = limb([(0, 0, 0), (0.20, b[0], 0.035), (0.42, b[1], 0.030), (0.62, 0, -0.045)], [(0.022, 0.014), (0.046, 0.019), (0.044, 0.016), (0.001, 0.001)], (4, 5), (22, 44), skin, up=(0, 0, 1), caps=(False, False),
                 bump=lambda u, v: 0.0022 * np.cos(u * 2 * math.pi * 5) * (1 - v))
        kinds.append(q.set(soft=75, reach=0.030, dens=0.95, alone=True, name=str(i)))
    used, first = set(), {}
    out = []
    for i, (x, lean, size, rows, spread) in enumerate(((0.03, 17, 0.92, 6, 76), (-0.10, 31, 1.12, 6, 82), (-0.26, 49, 1.08, 6, 82), (-0.43, 66, 0.92, 5, 76))):
        for k in range(rows):
            a = math.radians((k + (0.5 if i % 2 else 0)) / (rows - 0.5) * spread + rnd.uniform(-2, 2) * (k > 0))
            on = c.onto(np.array([[x, 0.35 * math.sin(a), 0.44 + 0.33 * math.cos(a)]]), 0.0, 6)[0]
            ln = math.radians(lean + rnd.uniform(-3, 3) + 10 * math.sin(a))
            d = v3(-math.sin(ln), math.sin(a) * math.cos(ln) * 1.05, math.cos(a) * math.cos(ln) + 0.10)
            j = int(rnd.integers(4))
            s = size * rnd.uniform(0.93, 1.07) * (1 - 0.34 * math.sin(a) ** 2)
            p = kinds[j].copy()
            if j in used:
                p.twin = first[j]
            else:
                first[j] = p
                used.add(j)
            wide = rnd.uniform(1.15, 1.35)
            p.scale(s, wide, wide).aim(d, (0.9, 0, 0.5), on - d / np.linalg.norm(d) * 0.03)
            shot = i in (1, 2) and (k + i) % 3 == 1
            p.on("shot" if shot else f"fan{min(2, i)}")
            if k == 0 and i % 2 == 0:
                out.append(p)
            else:
                out += both(p)
    # twins must follow what they share the picture with
    out.sort(key=lambda p: p.twin is not None)
    m.add(out)


def quillback(textures=True):
    m = Model("quillback", "beasts")
    b = m.bone
    b("body", (-0.14, 0, 0.44))
    b("chest", (0.10, 0, 0.46), "body")
    b("head", (0.40, 0, 0.50), "chest")
    b("jaw", (0.56, 0, 0.42), "head")
    b("ear.L", (0.435, 0.150, 0.62), "head")
    b("fan0", (0.08, 0, 0.62), "body")
    b("fan1", (-0.07, 0, 0.62), "body")
    b("fan2", (-0.36, 0, 0.54), "body")
    b("shot", (-0.14, 0, 0.60), "body")
    b("tip", (0.10, 0, 1.05), "body")
    b("legF.L", (0.24, 0.225, 0.42), "chest")
    b("foreF.L", (0.165, 0.265, 0.275), "legF.L")
    b("pawF.L", (0.25, 0.275, 0.10), "foreF.L")
    b("legB.L", (-0.29, 0.21, 0.40), "body")
    b("shinB.L", (-0.205, 0.265, 0.255), "legB.L")
    b("pawB.L", (-0.36, 0.275, 0.12), "shinB.L")

    c = body()
    fold = lambda P: P * np.where(P[:, 1:2] < 0, (1, -1, 1), (1, 1, 1))
    head = lambda P: step(0.42, 0.52, P[:, 0])
    leg = lambda P: step(0.32, 0.22, P[:, 2])

    def thick(P, N):
        q = fold(P)
        bare = np.maximum(step(0.70, 0.76, q[:, 0]), step(0.06, 0.045, np.linalg.norm(q - EYE, axis=1)))
        return (1 - bare) * (1 - step(0.3, 0.6, N[:, 0]) * step(0.63, 0.65, q[:, 2])) * (1 - 0.8 * step(0.06, 0.035, P[:, 2]))
    size = lambda P: 0.150 - 0.060 * head(P) - 0.065 * leg(P) - 0.02 * step(0.10, 0.06, P[:, 2])
    under = c.fur(1500, lambda P: size(P) * 0.8, lambda P: size(P) * 0.40, 0.010, thick, 1)
    over = c.fur(1500, size, lambda P: size(P) * 0.44, lambda P: 0.030 - 0.017 * head(P) - 0.016 * leg(P), thick, 2)

    def skin(P):
        q = fold(P)
        a = mix(coat(P) * 0.72, np.tile(rgb("#6a4038"), (len(P), 1)), step(0.66, 0.74, q[:, 0]) * 0.85)
        return mix(a, np.tile(rgb("#1c1214"), (len(P), 1)), step(0.895, 0.905, q[:, 0]))
    m.add(both(c.part(2700, [hide(skin, 0.7, wet=lambda P: step(0.895, 0.905, P[:, 0])), fur(coat, root=0.60, calm=0.45), fur(coat, root=0.55, vary=0.32, tip=1.45, calm=0.3)], [under, over],
                      off=lambda P: 0.014 - 0.009 * head(P) - 0.007 * leg(P), keep=lambda P: 0.35 + 0.4 * head(P) + 0.35 * leg(P), regions=c.cuts, big=lambda P: 1 + 0.25 * head(P))))
    j = jaw()
    mouth = lambda P: mix(np.tile(rgb("#6a4326"), (len(P), 1)), np.tile(rgb("#6b2a2c"), (len(P), 1)), step(0.375, 0.385, P[:, 2] + 0.25 * (P[:, 0] - 0.7)))
    m.add(both(j.part(280, [hide(mouth, 0.5)], off=0.003, regions=j.cuts)))
    k = mask()

    def old_bone(c_):
        d = bone("#ddcba0", "#6b4526", None, 0.02, 0.5, cracks=0.9, dark=0.2)(c_)
        P = fold(c_.P)
        n = c_.noise(0.10, 3, 31)
        d["col"] = d["col"] * mix(np.ones((c_.n, 3)), np.tile(rgb("#a9805a"), (c_.n, 1)), np.clip(step(0.62, 0.48, P[:, 0]) + 0.5 * step(0.5, 0.75, n), 0, 1))
        cut = np.abs((P[:, 0] - 0.70) * 0.80 + (P[:, 2] - 0.56) * 0.55 + 0.012 * np.sin(P[:, 1] * 70)) + 9 * (P[:, 1] > 0.085)      # a scar right across
        d["h"] -= 0.006 * step(0.006, 0.002, cut)
        d["col"] = mix(d["col"], np.tile(rgb("#4a2c1e"), (c_.n, 1)), step(0.007, 0.003, cut) * 0.8)
        return d
    m.add(both(k.part(620, [old_bone], off=0.002, regions=k.cuts, reach=0.03, big=lambda P: np.full(len(P), 1.25))))
    m.add(both(ball(0.030, 7, 28, iris(EYE, LOOK, 0.030, "#ffd9a0", "#ff3414", ring=0.70)).move(*EYE).on("head").set(dens=3.4, ghost=True)))

    tooth = lambda l: bone("#e2d3b0", "#8a5a3a", "#fff6dc", l, 0.3)
    m.add(both(horn([(0.745, 0.040, 0.350), (0.775, 0.088, 0.395), (0.765, 0.100, 0.500)], 0.022, tooth(0.17), (6, 5)).on("jaw").set(dens=1.1),
               horn([(0.815, 0.028, 0.350), (0.835, 0.052, 0.385), (0.830, 0.056, 0.430)], 0.013, tooth(0.09), (5, 4)).on("jaw").set(dens=1.1)))
    claw = bone("#c9b48a", "#3a2418", "#f0e4c4", 0.11, 0.4, cracks=0.4)
    for bn, x, L in (("pawF.L", 0.30, 1.35), ("pawB.L", -0.285, 0.95)):
        for dy, dx in TOES:
            a = v3(x + dx, 0.275 + dy * 1.05, 0.050)
            m.add(both(horn([a, a + v3(0.055 * L, dy * 0.10, 0.004), a + v3(0.095 * L, dy * 0.16, -0.045)], 0.022, claw, (5, 3), (14, 16)).on(bn)))
    quills(m, c)
    # a ruff that hides where the quills grow, cheeks, elbows
    deep, shag = fur(coat, tip=1.3, root=0.5, vary=0.3, calm=0.5), fur(coat, tip=1.35, vary=0.3, calm=0.5)
    n = 0
    for x0, y0, z0, L, w, bn, o in ((0.41, 0.00, 0.690, 0.20, 0.10, "chest", (0.5, 0, 1)), (0.40, 0.085, 0.675, 0.21, 0.10, "chest", (0.5, 0.5, 1)), (0.38, 0.160, 0.615, 0.22, 0.10, "chest", (0.4, 1, 0.7)), (0.37, 0.205, 0.520, 0.22, 0.10, "chest", (0.4, 1, 0.2)),
                                    (0.37, 0.195, 0.420, 0.20, 0.095, "chest", (0.4, 1, -0.2)), (0.38, 0.13, 0.340, 0.18, 0.09, "chest", (0.4, 0.8, -0.8)), (0.52, 0.170, 0.455, 0.14, 0.07, "head", (0.2, 1, 0)), (0.50, 0.160, 0.390, 0.13, 0.065, "head", (0.2, 1, -0.4)),
                                    (0.13, 0.330, 0.30, 0.13, 0.065, "foreF.L", (0, 1, 0)), (-0.30, 0.335, 0.40, 0.18, 0.09, "legB.L", (0, 1, 0)), (-0.40, 0.255, 0.40, 0.18, 0.09, "legB.L", (-0.4, 1, 0)), (-0.34, 0.325, 0.27, 0.14, 0.07, "legB.L", (0, 1, 0)),
                                    (0.10, 0.335, 0.47, 0.17, 0.085, "legF.L", (0, 1, 0.2)), (-0.08, 0.270, 0.32, 0.18, 0.09, "body", (0, 1, -0.4)), (0.02, 0.265, 0.30, 0.16, 0.085, "chest", (0, 1, -0.4)), (-0.60, 0.04, 0.38, 0.17, 0.09, "body", (-0.6, 0.6, 0.6))):
        o = norm(v3(*o)[None])[0]
        p0 = c.onto(v3(x0, y0, z0)[None], 0.012 if x0 > 0.3 else 0.004)[0]
        d = v3(-0.85, 0.12 * (y0 > 0.01), -0.35 if z0 < 0.6 else 0.12)
        q = lock([p0 - d * 0.03 - o * 0.03, p0 + d * L * 0.5 + o * 0.022, p0 + d * L + o * 0.010], w, o, 0.32, deep if x0 > 0.3 else shag, (4, 4), seed=n).on(bn)
        n += 1
        m.add(q if y0 == 0 else both(q))
    quillback_moves.clips(m)
    m.build(textures)
