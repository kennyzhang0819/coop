"""The Lattice: what winter leaves of a lantern fruit, a cage of lace with the berry still in it, and the berry shines. Of the husk a
few leaves are left at its foot; they are the owner's. On the lace lives a caterpillar. Here one learns how things grow: when the
house falls, it is a butterfly that leaves. It looks along -y."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V

LACE, LACE_DARK, LACE_PALE = "#a8926e", "#5d4a3c", "#dccba4"
SHAPE = np.array([(0.30, 0.34), (0.95, 0.52), (1.17, 0.95), (1.14, 1.45), (0.84, 1.95), (0.42, 2.34), (0.12, 2.66), (0.05, 2.92)])      # radius and height, from foot to tip
MID = V(0, 0.14, 0)
BERRY, ROUND = V(0, 0.14, 1.22), 0.66
SEG = 7
RIBS = 7


def cage(a, v, out=0.0):
    r, z = spline(SHAPE, v)
    e = spline(SHAPE, min(v + 0.01, 1)) - spline(SHAPE, max(v - 0.01, 0))
    n = norm(V(e[1], -e[0], 0))
    r, z = r + n[0] * out, z + n[1] * out
    return MID + V(math.cos(a) * r, math.sin(a) * r, z)


def trail(u, out=0.0):
    """The caterpillar's way over the front of the cage."""
    return cage(math.radians(-138 + 62 * u), 0.60 - 0.25 * u, out)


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


def caterpillar():
    """Fat and pale green, a dark belt on each ring, a cream face with two horns."""
    out = []
    for i in range(SEG):
        u = 1 - i / (SEG - 1) * 0.86
        r = (0.165, 0.165, 0.180, 0.182, 0.172, 0.150, 0.110)[i]
        o = trail(u, r * 0.80 + 0.03)
        n = norm(trail(u, 1.0) - trail(u, 0.0))
        way = norm(trail(min(u + 0.02, 1.02)) - trail(u - 0.02))
        side = np.cross(n, way)

        def skin(c, o=o, n=n, way=way, side=side, r=r, head=i == 0):
            p = (c.P - o) / r
            x, y, z = p @ way, p @ side, p @ n
            k = 0.06 * hand(c.P, 0.12, 3)
            if head:
                a = mix(tile(c, "#b59c70"), tile(c, "#e3d3a8"), step(-0.4, 0.0, z + k))
                e = np.hypot(np.abs(y) - 0.42, z - 0.66) + (x < 0) * 9
                a = mix(a, tile(c, "#2a1d1a"), step(0.25, 0.20, e))
                a = mix(a, tile(c, "#fff8e6"), step(0.10, 0.06, np.hypot(np.abs(y) - 0.37, z - 0.75) + (x < 0) * 9))
                a = mix(a, tile(c, "#8a5a44"), step(0.05, 0.03, np.abs(z - 0.30 - 0.5 * y * y)) * step(0.30, 0.26, np.abs(y)) * (x > 0))
            else:
                a = mix(tile(c, "#5f8046"), tile(c, "#9ab862"), step(-0.35, 0.05, z + k))
                a = mix(a, tile(c, "#c6d98c"), step(0.60, 0.74, z + k))
                a = mix(a, tile(c, "#2f3d2c"), step(0.20, 0.13, np.abs(x - 0.02 + k)) * step(-0.5, -0.3, z))
                a = mix(a, tile(c, "#ecdfb4"), step(0.20, 0.15, np.hypot(np.abs(y) - 0.60, x + 0.42)) * (z > 0))
            return plain(c, a, 0.8, 0.0, 0.0, edge="#e0e6b4", edgy=0.25)
        out.append(ball(r, 10, 40, skin).move(*o).on(f"cat{i}").set(name="caterpillar", dens=1.5, ghost=True))
        if i == 0:
            for q in (1, -1):
                h = o + n * r * 0.70 - way * r * 0.45 + side * q * r * 0.45
                out.append(limb([h - n * 0.03, h + n * 0.10 + side * q * 0.03, h + n * 0.19 + side * q * 0.09 - way * 0.05], [0.030, 0.024, 0.030], (5, 4), (18, 24), spike("#2f3d2c", "#2f3d2c", 0.5)).on("cat0").set(name="horn", ghost=True))
    return out


def butterfly():
    def wing(c, info):
        t, s, w = where_on(c, info)
        a = mix(tile(c, "#c9a06a"), tile(c, "#f0e2bc"), step(0.10, 0.45, t))
        rim = np.maximum(step(0.70, 0.80, s), step(0.84, 0.90, t))
        a = mix(a, tile(c, "#3a2a26"), rim)
        v = np.abs(((t * 5 - s * 0.9) % 1.0) - 0.5) * 2
        a = mix(a, tile(c, "#3a2a26"), step(0.86, 0.94, v) * (1 - rim))
        a = mix(a, tile(c, "#f6efd8"), step(0.5, 0.7, np.sin(t * 34)) * step(0.80, 0.86, s) * step(0.95, 0.92, s))
        return plain(c, a, 0.85, edgy=0.0)
    o = trail(0.55, 0.25)
    out = [limb([o + (0, 0.20, -0.05), o, o + (0, -0.16, 0.04)], [0.03, 0.055, 0.045], (6, 4), (20, 30), spike("#5a4236", "#3a2a26", 0.4)).on("fly").set(name="body", ghost=True, alone=True, dens=0.7)]
    for q, s in ((1, "L"), (-1, "R")):
        for (x, y, long, w) in ((0.62, -0.30, 0.66, 0.21), (0.48, 0.34, 0.52, 0.19)):
            d = norm(V(q * x, y, 0))
            p = [o + d * 0.03, o + d * long * 0.4 + (0, 0, 0.03), o + d * long * 0.75 + (0, 0, 0.03), o + d * long]
            out.append(leaf(p, w, (0, 0, 1), cup=0.15, keel=0.0, profile=[0.15, 0.55, 0.9, 1.0, 0.85, 0.35], thick=0.014, lo=(4, 5), puff=0, skin=wing).on(f"flap.{s}").set(name="butterfly", ghost=True, alone=True, dens=0.8))
    return out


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
    for i in range(SEG):
        r = (0.165, 0.165, 0.180, 0.182, 0.172, 0.150, 0.110)[i]
        m.bone(f"cat{i}", trail(1 - i / (SEG - 1) * 0.86, r * 0.80 + 0.03))
    o = trail(0.55, 0.25)
    m.bone("fly", o)
    for q, s in ((1, "L"), (-1, "R")):
        m.bones[f"flap.{s}"] = (tuple(o + (q * 0.03, 0, 0)), "fly")
    m.add(foot(), lace(), berry(), caterpillar(), butterfly())
    import lattice_motion
    lattice_motion.clips(m)
    m.build(textures)
    return m
