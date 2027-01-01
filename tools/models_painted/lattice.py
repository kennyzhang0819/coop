"""The Lattice: what winter leaves of a lantern fruit, a cage of lace with the berry still in it, and the berry shines. Of the husk a
few leaves are left at its foot; they are the owner's. On a twig before it sits a chameleon and studies how things change: its eyes
look each its own way. It looks along -y."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V

LACE, LACE_DARK, LACE_PALE = "#a8926e", "#5d4a3c", "#dccba4"
SHAPE = np.array([(0.30, 0.34), (0.95, 0.52), (1.17, 0.95), (1.14, 1.45), (0.84, 1.95), (0.42, 2.34), (0.12, 2.66), (0.05, 2.92)])      # radius and height, from foot to tip
MID = V(0, 0.14, 0)
BERRY, ROUND = V(0, 0.14, 1.22), 0.66
RIBS = 7
TWIG = [V(-1.02, -0.62, 0.16), V(-0.84, -0.98, 0.50), V(-0.20, -1.20, 0.74), V(0.46, -1.13, 1.00), V(0.86, -0.88, 1.36)]
PERCH, BIG = V(0.00, -1.19, 0.885), 1.30
AHEAD = norm(V(0.66, 0.02, 0.255))
OVER = norm(V(0.0, -0.42, 1.0) - AHEAD * (AHEAD @ V(0.0, -0.42, 1.0)))      # it leans toward the camera, or one would see its back alone
LEFT = np.cross(OVER, AHEAD)


def cage(a, v, out=0.0):
    r, z = spline(SHAPE, v)
    e = spline(SHAPE, min(v + 0.01, 1)) - spline(SHAPE, max(v - 0.01, 0))
    n = norm(V(e[1], -e[0], 0))
    r, z = r + n[0] * out, z + n[1] * out
    return MID + V(math.cos(a) * r, math.sin(a) * r, z)


def lace():
    out = []
    bark = lambda: wood(LACE, LACE_DARK, LACE_PALE)
    for i in range(RIBS):
        a = -math.pi / 2 + TAU * (i + 0.5) / RIBS
        p = [cage(a + 0.16 * math.sin(3.0 * v), v) for v in np.linspace(0, 1, 11)]
        out.append(limb(p, [0.085, 0.078, 0.072, 0.070, 0.068, 0.064, 0.058, 0.050, 0.044, 0.036, 0.008], (6, 13), (24, 150), spike(LACE_PALE, LACE_DARK, 0.10)).on("cage").set(name="rib", dens=0.8))
    # the veins between: they cross, and leave windows
    for i in range(RIBS):
        for q in (1, -1):
            a = -math.pi / 2 + TAU * (i + 0.5) / RIBS
            p = [cage(a + 0.16 * math.sin(3.0 * v) + q * TAU / RIBS * 2.0 * (v - 0.10) / 0.78, v, -0.012 * q) for v in np.linspace(0.10, 0.88, 10)]
            out.append(limb(p, [0.034, 0.036, 0.036, 0.035, 0.033, 0.031, 0.028, 0.025, 0.022, 0.018], (4, 11), (14, 120), spike(LACE, LACE_DARK, 0.0)).on("cage").set(name="vein", dens=0.45))
    # its tip curls over
    t = cage(0, 1.0)
    out.append(limb([t - (0.05, 0, 0.05), t + (-0.02, -0.05, 0.10), t + (0.05, -0.16, 0.10), t + (0.05, -0.17, -0.02)], [0.060, 0.050, 0.036, 0.008], (6, 6), (20, 40), spike("#7f8f58", "#4a5c3c", 0.2)).on("cage").set(name="tip", dens=0.8))
    return out


def foot():
    l = [Limb([(0, 0.14, 0.0), (0, 0.14, 0.20), (0, 0.14, 0.46)], [0.50, 0.40, 0.33], 0.022, 1, 0.10)]
    for i, a in enumerate((-118, -62, -12, 38, 88, 140, 196)):
        a = math.radians(a)
        d, s = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0) * (-1) ** i
        o = MID
        far = (1.26, 1.30, 1.38, 1.26, 1.18, 1.28, 1.38)[i]
        l.append(Limb([o + d * 0.25 + (0, 0, 0.34), o + d * 0.62 + (0, 0, 0.22), o + d * 0.98 + s * 0.10 + (0, 0, 0.11), o + d * far + s * 0.04 + (0, 0, 0.02)], [0.19, 0.17, 0.115, 0.03], 0.018, 3, 0.08))
    out = [grown(l, 1500, 0.035, 0.014, wood(moss=0.3, foot=0.3), cut=lambda x: 0.004 - x[:, 2]).on("root").set(name="foot", dens=0.7, reach=0.06)]
    # what is left of the husk, the owner's: broad leaves that lean away from the cage
    for i, (a, long, w) in enumerate(((-128, 0.96, 0.27), (-48, 1.00, 0.28), (18, 0.84, 0.24), (82, 0.90, 0.26), (160, 0.86, 0.25))):
        a = math.radians(a)
        d = V(math.cos(a), math.sin(a), 0)
        o = MID + d * 0.42 + V(0, 0, 0.34)
        p = [o, o + d * 0.52 * long - (0, 0, 0.04), o + d * 0.88 * long + (0, 0, 0.10 * long), o + d * 1.00 * long + (0, 0, 0.44 * long), o + d * 1.10 * long + (0, 0, 0.72 * long)]
        out.append(leaf(p, w, [(0, 0, 1), norm(V(0, 0, 1) - d * 0.5), norm(V(0, 0, 0.5) - d), -d, norm(V(0, 0, 0.6) - d)], cup=-0.30, keel=-0.04, profile="broad", thick=0.030, lo=(6, 7), puff=0, veins=6, skin=blade(team=1.0, rim=0.8, lit=1 if i % 2 else -1)).on(f"husk{i}").set(name="husk", dens=0.9))
    return out


def berry():
    def skin(c):
        p = (c.P - BERRY) / ROUND
        up = p @ norm(V(-0.35, -0.60, 0.75))
        n = hand(c.P, 0.4, 4)
        a = mix(tile(c, "#96330c"), tile(c, "#d96a12"), step(-0.55, -0.35, up + 0.1 * n))
        a = mix(a, tile(c, "#f59422"), step(0.05, 0.25, up + 0.1 * n))
        # its seeds stand in rings, dark against the light
        ang, hgt = np.arctan2(p[:, 1], p[:, 0]), np.arcsin(np.clip(p[:, 2], -1, 1))
        row = np.floor(hgt / 0.36 + 0.5)
        many = np.maximum(np.round(15 * np.cos(row * 0.36)), 1)
        f = ((ang / TAU * many + 0.5 * (row % 2)) % 1.0 - 0.5) / many * TAU * np.cos(hgt)
        g = hgt - row * 0.36
        d = np.hypot(f / 0.034, (g + 0.02) / 0.075)
        seed_ = step(1.0, 0.85, d)
        a = mix(a, tile(c, "#ffbe55"), step(0.42, 0.60, up + 0.1 * n))
        a = mix(a, a * 0.72, seed_)
        gleam = step(0.90, 0.93, up)
        a = mix(a, tile(c, "#fff6d6"), gleam)
        out = plain(c, a, 0.3, 0.0, 0.0, edgy=0.0)
        out["emit"] = (0.75 * (1 - 0.3 * seed_)).astype(np.float32)
        return out
    return [ball(ROUND, 18, 96, skin).move(*BERRY).on("berry").set(name="berry", dens=1.1, alone=True)]


def put(v):
    """From the chameleon's own frame, where it looks along +x and the twig is under it, into the model's."""
    return np.atleast_2d(np.asarray(v, float)) @ np.array([AHEAD, LEFT, OVER]) * BIG + PERCH


def own(P):
    return (P - PERCH) / BIG @ np.array([AHEAD, LEFT, OVER]).T


def twig():
    l = [Limb(TWIG, [0.085, 0.070, 0.062, 0.055, 0.030], 0.008, 2, 0.05), Limb([TWIG[3], TWIG[3] + (0.14, -0.10, 0.16), TWIG[3] + (0.18, -0.12, 0.36)], [0.045, 0.034, 0.016], 0.006, 2, 0.05)]
    out = [grown(l, 420, 0.02, 0.010, wood("#6d5a4a", "#3a2c2a", "#a89276")).on("twig").set(name="twig", dens=0.8)]
    for o, d, long, w, lit in ((TWIG[4], (0.55, 0.10, 0.60), 0.36, 0.13, 1), (TWIG[3] + V(0.18, -0.12, 0.34), (0.10, -0.55, 0.60), 0.32, 0.12, -1), (TWIG[1], (-0.75, -0.35, 0.45), 0.34, 0.13, 1)):
        d = norm(V(*d))
        p = [o, o + d * long * 0.4 + (0, 0, 0.03), o + d * long * 0.75 + (0, 0, 0.02), o + d * long - (0, 0, 0.05)]
        out.append(leaf(p, w, [(0, -0.35, 1)] * 4, cup=0.45, keel=0.12, profile="broad", thick=0.018, lo=(4, 5), puff=0, veins=4, skin=blade("#4a7a4e", "#22432f", "#93b377", rim=0.5, lit=lit)).on("twig").set(name="leaf", dens=0.8))
    return out


def chameleon():
    """Flat and high, with a helmet, eyes on turrets and a tail rolled up like a fern."""
    way = lambda v: norm(put([v])[0] - PERCH)

    def coat(c):
        p = own(c.P)
        k = 0.05 * hand(c.P, 0.16, 3)
        up = c.N @ OVER
        a = mix(tile(c, "#3f6a3a"), tile(c, "#6f9a48"), step(-0.35, 0.05, up + k))
        a = mix(a, tile(c, "#9cbf5e"), step(0.55, 0.72, up + k))
        bars = np.abs(((p[:, 0] + 0.16 * p[:, 2] + 0.5 * k) / 0.155) % 1.0 - 0.5) * 2
        a = mix(a, tile(c, "#2f4f34"), step(0.70, 0.82, bars) * step(0.10, 0.16, p[:, 2]) * step(0.30, 0.25, p[:, 0]))
        flank = step(0.035, 0.025, np.abs(p[:, 2] - 0.235 + k * 0.5)) * step(0.28, 0.24, p[:, 0]) * step(-0.28, -0.22, p[:, 0])
        a = mix(a, tile(c, "#e6d9a8"), flank)
        a = mix(a, tile(c, "#d8c98f"), step(0.145, 0.120, p[:, 2] + k * 0.4) * step(0.34, 0.40, p[:, 0]))        # its lips
        return plain(c, a, 0.8, 0.0, 0.0, edge="#d5e09a", edgy=0.35)
    L = lambda path, r, flat=None: Limb(put(path), [x * BIG for x in r], 0.004, 0, 0.05, flat=(LEFT, flat) if flat else None)
    out = [grown([L([(-0.32, 0, 0.17), (-0.12, 0, 0.25), (0.10, 0, 0.25), (0.28, 0, 0.21)], [0.075, 0.165, 0.155, 0.10], 0.66)], 360, 0.02, 0.009, coat).on("lizard").set(name="chameleon", dens=1.4),
           grown([L([(0.28, 0, 0.23), (0.40, 0, 0.25), (0.55, 0, 0.18)], [0.105, 0.115, 0.045], 0.80), L([(0.38, 0, 0.31), (0.27, 0, 0.44), (0.20, 0, 0.50)], [0.085, 0.050, 0.010], 0.55)], 380, 0.025, 0.008, coat).on("lizardhead").set(name="chameleon head", dens=1.6)]
    for q, s in ((1, "L"), (-1, "R")):
        m = put([(0.405, q * 0.088, 0.275)])[0]
        o = norm(way((0.25, q, 0.25)))

        def eye(c, m=m, o=o):
            k = norm(c.P - m) @ o
            a = mix(tile(c, "#57813f"), tile(c, "#a9c866"), step(0.30, 0.45, k))
            a = mix(a, tile(c, "#f0e2b0"), step(0.72, 0.78, k))
            a = mix(a, tile(c, "#1d1616"), step(0.88, 0.91, k))
            return plain(c, a, 0.5, edgy=0.0)
        out.append(ball(0.066 * BIG, 9, 32, eye).move(*m).on(f"eye.{s}").set(name="eye", dens=1.9, alone=True))
        for n, x in (("a", 0.20), ("b", -0.22)):
            p = put([(x, q * 0.07, 0.19), (x + 0.05, q * 0.17, 0.12), (x, q * 0.12, 0.03), (x - 0.01, q * 0.02, -0.01)])
            out.append(limb(p, [0.055 * BIG, 0.040 * BIG, 0.036 * BIG, 0.040 * BIG], (5, 5), (20, 40), spike("#8fb256", "#3f6a3a", 0.35)).on(f"leg{n}.{s}").set(name="leg", dens=0.9))
    roll = [(-0.30, 0, 0.17), (-0.44, 0, 0.13)] + [(-0.50 + 0.155 * (1 - 0.085 * k) * math.cos(a) * 1.0, 0, -0.035 + 0.155 * (1 - 0.085 * k) * math.sin(a)) for k, a in enumerate(np.linspace(1.9, 1.9 + 8.6, 11))]

    def rings(c):
        t = c.q[:, 0]
        a = mix(tile(c, "#3f6a3a"), tile(c, "#7da450"), step(-0.3, 0.2, c.N @ norm(OVER - LEFT * 0.6)))
        return plain(c, mix(a, tile(c, "#2f4f34"), step(0.55, 0.75, np.sin(t / BIG * 42))), 0.8, edge="#d5e09a", edgy=0.3)
    out.append(limb(put(roll), [BIG * r for r in np.linspace(0.066, 0.020, len(roll))], (6, 20), (24, 130), rings).on("curl").set(name="tail", dens=1.0))
    out.append(limb(put([(0.50, 0, 0.175), (0.75, 0, 0.19), (1.00, 0, 0.20), (1.05, 0, 0.20)]), [0.018 * BIG, 0.014 * BIG, 0.020 * BIG, 0.040 * BIG], (5, 5), (16, 40), spike("#d98a86", "#a85a5e", 0.3)).on("tongue").set(name="tongue", alone=True, dens=0.5))
    return [p.set(ghost=True) for p in out]


def lattice(textures=True):
    m = Model("lattice", "plants", size=1024)
    m.zoom = 0.97
    m.bone("cage", MID + (0, 0, 0.34))
    m.bone("berry", BERRY)
    m.bone("glow", BERRY + (0, -0.3, 0), "berry")
    for i, a in enumerate((-128, -48, 18, 82, 160)):
        a = math.radians(a)
        m.bone(f"husk{i}", MID + V(math.cos(a) * 0.42, math.sin(a) * 0.42, 0.34))
    m.bone("leaf", MID + (0, 0, 2.4), "cage")
    at = lambda *v: tuple(put([v])[0])
    m.bone("twig", TWIG[0])
    m.bone("lizard", at(0, 0, 0.02), "twig")
    m.bone("lizardhead", at(0.28, 0, 0.23), "lizard")
    m.bone("tongue", at(0.50, 0, 0.175), "lizardhead")
    m.bone("curl", at(-0.30, 0, 0.17), "lizard")
    for q, s in ((1, "L"), (-1, "R")):
        m.bones[f"eye.{s}"] = (at(0.405, q * 0.088, 0.275), "lizardhead")
        for n, x in (("a", 0.20), ("b", -0.22)):
            m.bones[f"leg{n}.{s}"] = (at(x, q * 0.07, 0.19), "lizard")
    m.add(foot(), lace(), berry(), twig(), chameleon())
    import lattice_motion
    lattice_motion.clips(m)
    m.build(textures)
    return m
