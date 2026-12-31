"""The Ironbark: a tree older than the war, that has grown a cannon. A hollow log runs through him from the burl behind to a
mouth that glows like a forge; over it a cloven husk of a head; on top three tiers of foliage as a gardener cuts them."""
from model import *
from paint import *
from plants_kit import *
from shapes import *

Z = 1.02                                   # the gun's height
LEGS = {"F": (V(0.32, 0.36, 0.98), V(0.66, 0.60, 0.80), V(0.60, 0.62, 0.20)), "B": (V(-0.34, 0.36, 0.94), V(-0.66, 0.60, 0.78), V(-0.64, 0.62, 0.20))}
R = V(1, -1, 1)
CROWNS = [("crown0", V(-0.20, 0.02, 2.02), 0.52, 0.30, 64, V(-0.12, 0, 1.55)), ("crown1", V(-0.58, 0.46, 1.70), 0.36, 0.22, 44, V(-0.30, 0.18, 1.38)), ("crown2", V(-0.62, -0.44, 1.54), 0.32, 0.19, 38, V(-0.32, -0.18, 1.28))]
HEAD = V(0.10, 0, 1.42)


def body():
    l = []
    seg = {"hull": ((-0.3, 0, 0.98), (0.3, 0, 1.02), 0.34), "head": ((0.16, 0, 1.50), (0.2, 0, 1.6), 0.0)}
    for q, s in ((V(1, 1, 1), "L"), (R, "R")):
        for n, (a, b, c) in LEGS.items():
            sx = 1 if n == "F" else -1
            l.append(Limb([(a + (0, -0.12, 0.04)) * q, (a * 0.45 + b * 0.55 + (0, 0, 0.09)) * q, b * q], [0.225, 0.195, 0.155], 0.030, 3, 0.075))
            l.append(Limb([(b + (0, 0, 0.03)) * q, (b * 0.5 + c * 0.5 + (sx * 0.035, 0.02, 0)) * q, c * q], [0.155, 0.160, 0.140], 0.030, -3, 0.075))
            for k, (ang, long) in enumerate(((0.15, 0.34), (1.05, 0.29), (-0.85, 0.29), (2.7, 0.22))):
                d = V(math.cos(ang) * sx, math.sin(ang), 0)
                o = V(c[0], c[1], 0)
                l.append(Limb([(o + (0, 0, 0.17)) * q, (o + d * long * 0.55 + (0, 0, 0.115)) * q, (o + d * long + (0, 0, 0.045)) * q], [0.11, 0.075, 0.038], 0.016, 3, 0.06))
            seg[f"leg{n}.{s}"] = ((a + (0, 0.06, 0)) * q, b * q, 0.05)
            seg[f"shin{n}.{s}"] = (b * q, c * q, 0.0)
            seg[f"foot{n}.{s}"] = ((c + (0, 0, -0.08)) * q, (c + (sx * 0.08, 0, -0.14)) * q, 0.08)
    # the stump: a cradle of roots round the log, and the trunk that leans back out of it
    l.append(Limb([(-0.42, 0, 0.92), (0.0, 0, 0.90), (0.40, 0, 0.94)], [0.34, 0.40, 0.32], 0.034, 2, 0.09))
    l.append(Limb([(0.04, 0, 1.0), (-0.04, 0, 1.32), (-0.14, 0, 1.62), (-0.20, 0, 1.90)], [0.38, 0.285, 0.190, 0.10], 0.034, 2.2, 0.085))
    for k in range(4):      # strands that climb over the gun's shoulders into the trunk
        q = 1 if k % 2 else -1
        x = 0.40 if k < 2 else -0.40
        l.append(Limb([(x, q * 0.40, 0.86), (x * 0.85, q * 0.36, 1.16), (x * 0.4, q * 0.20, 1.40), (-0.10, q * 0.07, 1.68)], [0.085, 0.085, 0.070, 0.05], 0.018, 6, 0.06))
    for n, at, r, h, _, base in CROWNS[1:]:
        l.append(Limb([(-0.06, at[1] * 0.1, base[2] - 0.05), at * V(0.62, 0.62, 1) + (0, 0, -0.20), at + (0, 0, -0.03)], [0.14, 0.085, 0.045], 0.016, 5, 0.06))
    # a snapped branch, for age
    l.append(Limb([(-0.16, 0.10, 1.50), (-0.06, 0.34, 1.64), (0.02, 0.44, 1.80)], [0.09, 0.06, 0.045], 0.014, 5, 0.05))
    floor = lambda x: 0.004 - x[:, 2]
    return grown(l, 6200, 0.045, 0.0125, bark("#66452d", "#1d100c", "#b88d58", moss=1.0), cut=floor).on(follow(seg, 0.06)).set(name="body", dens=0.62, reach=0.075)


def claws():
    out = []
    for n, (a, b, c) in LEGS.items():
        sx = 1 if n == "F" else -1
        for ang, long in ((0.15, 0.34), (1.05, 0.29), (-0.85, 0.29)):
            d = V(math.cos(ang) * sx, math.sin(ang), 0)
            o = V(c[0], c[1], 0)
            out.append(thorn([o + d * (long - 0.05) + (0, 0, 0.065), o + d * (long + 0.05) + (0, 0, 0.055), o + d * (long + 0.14) + (0, 0, 0.006)], 0.045, lo=(6, 3), base=0.1).on(f"foot{n}.L"))
    return out


def gun():
    out = []

    def log(rad, x0, x1, deep=0.018, many=11):
        def fn(u, v):
            r = spline(np.array(rad, float), v)[..., 0]
            a = TAU * u
            w = 1 + 0.03 * np.sin(2 * a + 5 * v) + 0.025 * np.sin(3 * a - 3 * v)
            return np.stack([x0 + (x1 - x0) * v, np.cos(a) * r * w, np.sin(a) * r * w], -1)

        def ridge(u, v):
            n = noise(np.column_stack([np.cos(TAU * u).ravel() * 0.25, np.sin(TAU * u).ravel() * 0.25, v.ravel() * (x1 - x0) * 0.3]), 0.10, 2, 5).reshape(u.shape)
            return np.abs(np.sin(many * math.pi * u + 1.4 * v + 4 * n)) ** 0.5
        def skin(c):
            u, v = c.q[:, 2], c.q[:, 0] / max(float(c.q[:, 0].max()), 1e-6)
            r = ridge(u, v)
            c.q = np.column_stack([r, v, np.zeros(c.n)])
            return bark("#7a5232", "#22120d", "#c79c66", moss=0.7)(c)
        return loft(fn, (14, 8), (160, 110), skin, caps=(True, False), bump=lambda u, v: deep * (ridge(u, v) - 0.6)).set(reach=0.05, soft=75)
    # the sleeve stays, the log slides in it
    out.append(log([0.30, 0.345, 0.335, 0.30], 0.18, 0.72).move(0, 0, Z).on("hull").set(name="sleeve"))
    b = log([0.215, 0.232, 0.225, 0.228, 0.262, 0.335], 0.45, 1.52, 0.016).move(0, 0, Z)
    out.append(b.set(name="log", dens=1.15, alone=True).on("barrel"))
    # the mouth: a lip of polished wood, a throat of light
    lip = lathe([(0, 0.325), (0.02, 0.362, 0.02), (0.075, 0.366, 0.02), (0.095, 0.325, 0.02), (0.075, 0.262, 0.012), (-0.02, 0.232)], 18, 72,
                steel("#a8743c", rough=0.4, wear=0.7), bevel=0.012, flute=lambda a, x, r: r + 0.006 * np.sin(9 * a))
    lip.skins = [lambda c: plain(c, mix(np.tile(rgb("#6e4322"), (c.n, 1)), np.tile(rgb("#e0b06a"), (c.n, 1)), 0.25 + 0.7 * c.noise(0.06, 3, 7, (4, 1, 1))), 0.36, 0.1, 0.6, edge="#ffe2a8", edgy=0.7)]
    out.append(lip.move(1.47, 0, Z).on("barrel").set(name="lip", dens=1.3))

    def forge(c):
        r = np.hypot(c.P[:, 1], c.P[:, 2] - Z)
        n = c.noise(0.06, 3, 17)
        k = step(0.30, 0.04, r + 0.05 * (n - 0.5))
        d = plain(c, mix(np.tile(rgb("#c23c06"), (c.n, 1)), np.tile(rgb("#ff9a1c"), (c.n, 1)), step(0.1, 0.6, k)), 0.6, edgy=0.0, dirt=0.0)
        d["col"] = mix(d["col"], np.tile(rgb("#fff0a8"), (c.n, 1)), step(0.5, 0.95, k))
        d["emit"][:] = 1.0
        return d
    out.append(lathe([(0.0, 0.0), (0.0, 0.10), (0.075, 0.245)], 14, 48, forge, bevel=0, cut=0).scale(1.0, 1.22, 1.22).move(1.445, 0, Z).on("barrel").set(name="forge", dens=1.0, alone=True))
    # two girdles of plaited vine, one in the owner's colour
    for x, r, team in ((0.92, 0.232, 1.0), (1.16, 0.240, 0.0)):
        a = np.linspace(0, TAU, 25)[:-1]
        P = np.stack([np.full(24, x), np.cos(a) * r, np.sin(a) * r + Z], 1)
        O = np.stack([np.zeros(24), np.cos(a), np.sin(a)], 1)
        def plait(c, team=team):
            w = np.abs(np.sin(c.q[:, 0] * 34 + c.q[:, 1] * 30)) * np.abs(np.sin(c.q[:, 0] * 34 - c.q[:, 1] * 30))
            k = np.full(c.n, team, np.float32)
            col = mix(np.tile(rgb("#4c7a34"), (c.n, 1)), np.full((c.n, 3), 0.62, np.float32), k) * (0.55 + 0.6 * step(0.0, 0.5, w))[:, None]
            d = plain(c, col, 0.55, edgy=0.4, dirt=0.4, team=k)
            d["h"] = 0.010 * np.sqrt(w)
            return d
        out.append(strap(P, O, 0.10 if team else 0.07, 0.024, plait, closed=True, lo=14).on("barrel").set(name="girdle"))
    # the burl behind
    kn = [Limb([(-0.40, 0, Z - 0.02), (-0.72, 0, Z), (-0.86, 0, Z + 0.04)], [0.30, 0.25, 0.15], 0.030, 6, 0.08)]
    for k in range(5):
        a = k * TAU / 5
        kn.append(Limb([(-0.45, 0.24 * math.cos(a), Z + 0.24 * math.sin(a)), (-0.72, 0.26 * math.cos(a + 0.5), Z + 0.26 * math.sin(a + 0.5)), (-0.92, 0.12 * math.cos(a + 1.1), Z + 0.03 + 0.12 * math.sin(a + 1.1))], [0.08, 0.075, 0.04], 0.014, 6, 0.05))
    out.append(grown(kn, 620, 0.03, 0.012, bark("#66452d", "#1d100c", "#b88d58", moss=0.8)).on("burl").set(name="burl", dens=0.75, reach=0.06))
    return out


def head():
    out = []
    c = HEAD
    axis = [c + (0.35, 0, -0.14), c + (0.34, 0, 0.00), c + (0.31, 0, 0.16), c + (0.20, 0, 0.33), c + (0.00, 0, 0.44)]
    out.append(seed(axis, [0.10, 0.205, 0.225, 0.165, 0.0], [0.05, 0.12, 0.165, 0.15, 0.0], front=(1, 0, 0.25), slit=(0.26, 0.06), lip=0.02, col="#6a3f22", dark="#2c170e", trim="#b07c40").on("head").set(name="face", dens=1.4))
    for q in (1, -1):    # a heavy brow and a jaw, so that he scowls
        out.append(leaf([c + (0.46, q * 0.085, 0.27), c + (0.37, q * 0.21, 0.35), c + (0.16, q * 0.33, 0.37), c + (-0.10, q * 0.38, 0.42)], 0.095, [(0.7, 0, 1), (0.6, q * 0.5, 0.9), (0.2, q, 0.8), (0, q, 0.7)], cup=0.8, keel=0.16,
                        profile="petal", thick=0.03, lo=(5, 6), puff=0, skin=heartwood("#96622f", "#4a2a18", "#d9b06d", 0.02)).on("head").set(name="brow", dens=1.1))
        out.append(leaf([c + (0.02, q * 0.31, 0.10), c + (0.24, q * 0.27, -0.02), c + (0.43, q * 0.13, -0.17)], 0.10, [(0, q, 0.2), (0.4, q, 0), (0.9, q * 0.7, -0.1)], cup=0.8, keel=0.12, profile="petal", thick=0.026, lo=(5, 5), puff=0,
                        skin=heartwood("#6f4526", "#3a2016", "#c08a4a", 0.018)).on("head").set(name="jaw"))
    return out


def armour():
    out = []
    for n, (a, b, c) in LEGS.items():
        sx = 1 if n == "F" else -1
        d = norm(V(sx * 0.7, 0.75, 0))
        # shin husk with sap in its seam
        out.append(leaf([c + d * 0.215 + (0, 0, -0.02), c * 0.5 + b * 0.5 + d * 0.260, b + d * 0.260 + (0, 0, 0.02), b + d * 0.33 + (0, 0, 0.24)], 0.235, [d, d + (0, 0, 0.1), d + (0, 0, 0.35), d + (0, 0, 0.3)], cup=0.95, keel=0.14,
                        profile=[0.45, 0.75, 0.95, 1.0, 0.95, 0.75, 0.4, 0.0], thick=0.034, lo=(7, 7), puff=0, skin=heartwood("#a8743c", "#6a4022", "#ecca8c", 0.030, sap=1.0)).on(f"shin{n}.L").set(name="greave", dens=0.9))
        # hip leaf of the owner's
        t = a + (0, 0.02, 0.24)
        out.append(leaf([t + (-sx * 0.10, -0.12, 0.05), t + (sx * 0.12, 0.08, 0.10), t + (sx * 0.30, 0.24, 0.03), t + (sx * 0.42, 0.36, -0.18)], 0.235, [(0, 0, 1), (sx * 0.2, 0.2, 1), (sx * 0.5, 0.5, 0.9), (sx, 1, 0.4)], cup=0.8, keel=0.14,
                        profile="broad", thick=0.026, lo=(7, 7), skin=leafy(team=1.0, rim=0.5), veins=6, puff=0.012, torn=(1, 4 / 6) if n == "B" else None).on(f"hip{n}.L").set(name="hip leaf", dens=0.95))
        out.append(leaf([t + (-sx * 0.02, 0.0, -0.02), t + (sx * 0.10, 0.20, 0.0), t + (sx * 0.20, 0.36, -0.12), t + (sx * 0.24, 0.44, -0.33)], 0.19, [(0, 0, 1), (0, 0.4, 1), (sx * 0.3, 0.8, 0.6), (sx * 0.4, 1, 0.1)], cup=0.8, keel=0.12,
                        profile="broad", thick=0.02, lo=(5, 6), skin=leafy(), veins=6, puff=0.010).on(f"hip{n}.L").set(name="hip leaf green", dens=0.8))
    return out


def crowns():
    out = []
    for k, (n, at, r, h, many, _) in enumerate(CROWNS):
        ps = cushion(at, r, h, many, rim=(16, 12, 11)[k], leaf_=0.20, seed_=k + 1, tilt=(0.10 if k == 0 else -0.12, (0, 0.18, -0.2)[k], 1), lo=(16, 6))
        for p in ps:
            p.on(n)
        out += ps
        spots = [[(0.62, 0.55), (2.6, 0.50), (4.5, 0.62)], [(1.4, 0.45), (3.7, 0.6)], [(5.2, 0.5)]][k]
        for a, c in spots:
            d = V(math.cos(a) * math.sin(c), math.sin(a) * math.sin(c), math.cos(c))
            out += [p.on(n) for p in blossom(at + d * V(r, r, h) * 1.02 + d * 0.005, (0.17, 0.15, 0.14)[k], d + (0.1, 0, 0.3), turn=a)]
    return out


def ironbark(textures=True, build=True):
    m = Model("ironbark", "plants")
    m.bone("hull", (0, 0, 0.95))
    m.bone("barrel", (0.45, 0, Z), "hull")
    m.bone("tip", (1.58, 0, Z), "barrel")
    m.bone("burl", (-0.45, 0, Z), "hull")
    m.bone("head", HEAD, "hull")
    for n, at, r, h, _, base in CROWNS:
        m.bone(n, base, "hull")
    for n, (a, b, c) in LEGS.items():
        m.bone(f"leg{n}.L", a, "hull")
        m.bone(f"shin{n}.L", b, f"leg{n}.L")
        m.bone(f"foot{n}.L", c, f"shin{n}.L")
        m.bone(f"hip{n}.L", a + (0, -0.08, 0.26), "hull")
    m.add(body(), both(*claws()), gun(), head(), both(*armour()), crowns())
    import ironbark_moves
    ironbark_moves.clips(m)
    if build:
        m.build(textures)
    return m
