"""The Glass Bud: a bud whose petals are glass, closed round a light; where it stands, things grow. Fireflies go round it and light
their lamps one after the other. Two of the green leaves that hold it are the owner's. It looks along -y."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V

GREEN, GREEN_DARK, GREEN_PALE = "#4a7a4e", "#22432f", "#93b377"
GLASS, GLASS_DEEP, GLASS_PALE = "#8aab74", "#466b42", "#e2eac8"
BASE, TOP = V(0, 0.04, 0.46), 1.72       # where the bud begins, and how high it is
PETALS = 5
FLIES = 5


def shape(v):
    """Radius of the bud along its height."""
    return spline(np.array([(0.12,), (0.47,), (0.60,), (0.56,), (0.36,), (0.13,), (0.03,)]), v)[..., 0]


def bud():
    out = []

    def core(c):
        p = (c.P - (BASE + (0, 0, TOP * 0.38))) / (0.36, 0.36, 0.54)
        k = p @ norm(V(0, -0.8, 0.5))
        d = plain(c, mix(tile(c, AMBER), tile(c, AMBER_CORE), step(0.0, 0.5, k)), 0.4, edgy=0.0)
        d["emit"][:] = 1.0
        return d
    out.append(ball(1.0, 12, 48, core).scale(0.36, 0.36, 0.54).move(*(BASE + (0, 0, TOP * 0.38))).on("light").set(name="light", dens=0.7, alone=True))

    def glass(c, info):
        """Glass as it is painted: the light inside shows through the middle, its edges are bright, one long gleam lies on it."""
        t, s, w = where_on(c, info)
        x = c.q[:, 0] / np.maximum(w, 1e-3)
        n = 0.05 * hand(c.P, 0.3, 3)
        a = mix(tile(c, GLASS_DEEP), tile(c, GLASS), step(0.10, 0.30, t + n))
        warm = step(1.0, 0.72, np.hypot(x / 0.62, (t - 0.42) / 0.25) + n)
        hot = step(1.0, 0.75, np.hypot(x / 0.30, (t - 0.40) / 0.14) + n)
        a = mix(a, tile(c, "#dba650"), warm * 0.85)
        a = mix(a, tile(c, "#ffdf98"), hot)
        a = mix(a, tile(c, GLASS_PALE), step(0.86, 0.95, t) * 0.6)
        edge = step(0.050, 0.038, w - s * w)
        inner = step(0.075, 0.065, w - s * w) * (1 - edge)
        a = mix(a, tile(c, "#375a34"), inner * 0.8)
        a = mix(a, tile(c, GLASS_PALE), edge)
        gleam = step(0.10, 0.06, np.abs(x + 0.48 - 0.25 * (t - 0.5) ** 2)) * step(0.40, 0.46, t) * step(0.80, 0.74, t)
        dot = step(1.0, 0.7, np.hypot((x + 0.46) / 0.08, (t - 0.34) / 0.025))
        a = mix(a, tile(c, "#ffffff"), np.maximum(gleam, dot) * 0.95)
        d = plain(c, a, 0.15, 0.0, 0.0, edgy=0.0)
        d["emit"] = (0.55 * np.maximum(warm * 0.6, hot) + 0.05).astype(np.float32)
        return d
    for i in range(PETALS):
        a = -math.pi / 2 + TAU * (i + 0.15) / PETALS
        v = np.linspace(0, 1, 8)
        r = shape(v)
        tw = 0.55 * v ** 1.5        # they lie over each other like those of a tulip, and turn
        p = [BASE + V(math.cos(a + k) * q, math.sin(a + k) * q, z * TOP) for q, z, k in zip(r, v, tw)]
        o = [norm(V(math.cos(a + k + 0.22), math.sin(a + k + 0.22), 0.0)) for k in tw]
        out.append(leaf(p, 0.47, o, cup=0.95, keel=0.0, profile=[0.35, 0.88, 1.0, 0.96, 0.78, 0.50, 0.24, 0.05], thick=0.030, lo=(7, 10), puff=0, hi=(70, 150), skin=glass).on(f"petal{i}").set(name="glass", dens=1.1, alone=True))
    return out


def stem():
    l = [Limb([(0, 0.06, 0.0), (0, 0.05, 0.22), (0, 0.04, 0.52)], [0.26, 0.18, 0.22], 0.014, 2, 0.07)]
    for i, a in enumerate((-90, -30, 28, 90, 150, 212)):
        a = math.radians(a + 12)
        d = V(math.cos(a), math.sin(a), 0)
        s = V(-d[1], d[0], 0) * (-1) ** i
        l.append(Limb([d * 0.10 + (0, 0, 0.26), d * 0.36 + (0, 0, 0.15), d * 0.62 + s * 0.06 + (0, 0, 0.08), d * (0.88 + 0.04 * (i % 2)) + (0, 0, 0.01)], [0.12, 0.10, 0.065, 0.02], 0.010, 3, 0.06))
    out = [grown(l, 900, 0.03, 0.011, wood(moss=0.3, foot=0.2), cut=lambda x: 0.004 - x[:, 2]).on("root").set(name="stem", dens=0.7, reach=0.05)]
    for i, (a, long, w, team) in enumerate(((-90 - 42, 0.86, 0.27, 1), (-90 + 42, 0.86, 0.27, 1), (18, 0.74, 0.23, 0), (90, 0.80, 0.25, 0), (162, 0.74, 0.23, 0))):
        a = math.radians(a)
        d = V(math.cos(a), math.sin(a), 0)
        o = BASE + d * 0.10 - V(0, 0, 0.06)
        p = [o, o + d * 0.40 * long + (0, 0, 0.02), o + d * 0.72 * long + (0, 0, 0.10), o + d * 0.98 * long + (0, 0, 0.02 if team else 0.16)]
        sk = blade(team=1.0, rim=0.7, lit=1 if i % 2 else -1) if team else blade(GREEN, GREEN_DARK, GREEN_PALE, rim=0.5, lit=1 if i % 2 else -1)
        out.append(leaf(p, w, [(0, 0, 1), norm(V(0, 0, 1) - d * 0.1), norm(V(0, 0, 1) - d * 0.2), (0, 0, 1)], cup=0.30, keel=0.12, profile="broad", thick=0.024, lo=(5, 7), puff=0, veins=5, skin=sk).on(f"sepal{i}").set(name="sepal", dens=1.0))
    return out


def orbit(i, t):
    """Where firefly i is at t, 0 to 1: each goes round in its own way and comes back."""
    a = TAU * (t * (1 if i % 2 else -1) * (1 + (i == 2)) + i / FLIES)
    r = 0.80 + 0.08 * math.sin(2 * a + i) - 0.10 * (i % 2)
    z = 0.80 + 0.30 * i + 0.16 * math.sin(a * (1 if i == 2 else 2) + 1.7 * i)
    return V(math.cos(a) * r, 0.04 + math.sin(a) * r, z), a


def flies():
    out = []
    for i in range(FLIES):
        o, a = orbit(i, 0)
        out.append(ball(0.058, 7, 20, amber("#ffe9a0", "#ffa82a")).scale(1, 1, 1.25).move(*(o - (0, 0, 0.045))).on(f"lamp{i}").set(name="lamp", ghost=True, alone=True, dens=0.9))
        out.append(ball(0.050, 7, 20, lambda c: plain(c, mix(tile(c, "#3a2a24"), tile(c, "#6d4a34"), step(0.1, 0.4, c.N[:, 2])), 0.7, edgy=0.0)).scale(1, 1, 1.15).move(*(o + (0, 0, 0.045))).on(f"fly{i}").set(name="firefly", ghost=True, alone=True, dens=0.8))
        for q, s in ((1, "L"), (-1, "R")):
            p = [o + (q * 0.02, 0, 0.07), o + (q * 0.09, 0, 0.11), o + (q * 0.19, 0, 0.11)]
            out.append(leaf(p, 0.050, (0, -0.4, 1), cup=0.1, keel=0, profile="petal", thick=0.008, lo=(3, 3), puff=0, hi=(16, 20), veins=3, skin=blade("#d9d0b0", "#a99c78", "#f4efda", veins=0.0)).on(f"wing{i}.{s}").set(name="wing", ghost=True, alone=True, dens=0.6))
    return out


def glass_bud(textures=True):
    m = Model("glass_bud", "plants", size=1024)
    m.bone("bud", BASE)
    m.bone("light", BASE + (0, 0, TOP * 0.38), "bud")
    m.bone("glow", BASE + (0, -0.2, TOP * 0.5), "light")
    for i in range(PETALS):
        a = -math.pi / 2 + TAU * (i + 0.15) / PETALS
        m.bone(f"petal{i}", BASE + V(math.cos(a) * 0.14, math.sin(a) * 0.14, 0.02), "bud")
    for i, a in enumerate((-132, -48, 18, 90, 162)):
        a = math.radians(a)
        m.bone(f"sepal{i}", BASE + V(math.cos(a) * 0.10, math.sin(a) * 0.10, -0.06))
    m.bone("leaf", BASE + (0, 0, 0.1))
    for i in range(FLIES):
        o, a = orbit(i, 0)
        m.bone(f"fly{i}", o)
        m.bone(f"lamp{i}", o, f"fly{i}")
        for q, s in ((1, "L"), (-1, "R")):
            m.bones[f"wing{i}.{s}"] = (tuple(o + (q * 0.02, 0, 0.07)), f"fly{i}")
    m.add(stem(), bud(), flies())
    import glass_bud_motion
    glass_bud_motion.clips(m)
    m.build(textures)
    return m
