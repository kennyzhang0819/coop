"""The Storm Lotus: a rose lotus as wide as a house that carries a thunderhead in its bowl. Nine great petals beat like the bell of
a jellyfish, seven of the owner's stand round the cloud, two bare stamens lean over it as lightning rods, and long roots stream
behind. Before it shoots bolts run up the rods."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

C = V(0, 0, 1.12)                       # the middle of the bowl
OUTER, INNER = 9, 7
BALL = C + V(0.02, 0, 0.36)
ROSE, ROSE_DARK, ROSE_PALE = "#a8577a", "#5f2f55", "#dba3b2"
STORM, STORM_DARK, BOLT, BOLT_CORE = "#3a3744", "#1b1924", "#7fd4ff", "#f2fcff"
TAILS = [(150, 0.34, 1.25), (180, 0.40, 1.45), (210, 0.34, 1.25), (95, 0.30, 0.85), (265, 0.30, 0.85), (20, 0.22, 0.70)]


def ring(a, r, z):
    return C + V(math.cos(a) * r, math.sin(a) * r, z)


def petals():
    out = []

    def rose(lit):
        f = blade(ROSE, ROSE_DARK, ROSE_PALE, veins=0.55, rim=0.55, root=0.8, lit=lit)
        return f
    for k in range(OUTER):
        a = TAU * (k + 0.5) / OUTER
        d = V(math.cos(a), math.sin(a), 0)
        long = 1.50 + 0.07 * math.sin(k * 2.4)
        p = [ring(a, 0.26, -0.30), ring(a, 0.66, -0.20), ring(a, 1.10, 0.02), ring(a, long, 0.25)]
        up = [norm(V(0, 0, 1) - d * 0.5), norm(V(0, 0, 1) - d * 0.5), norm(V(0, 0, 1) - d * 0.45), norm(V(0, 0, 1) - d * 0.2)]
        out.append(leaf(p, 0.46, up, cup=-0.55, keel=0.10, profile=[0.34, 0.66, 0.90, 1.0, 0.96, 0.74, 0.40, 0.0], thick=0.045, lo=(6, 7), puff=0, veins=7, hi=(64, 90), skin=rose(1 if k % 2 else -1)).on(f"o{k}").set(name="petal", dens=0.85))
        # a dark sepal looks out between each two
        b = a + TAU / OUTER / 2
        e = V(math.cos(b), math.sin(b), 0)
        p = [ring(b, 0.22, -0.40), ring(b, 0.62, -0.36), ring(b, 1.00, -0.24), ring(b, 1.28, -0.14)]
        out.append(leaf(p, 0.22, [norm(V(0, 0, 1) - e * 0.3)] * 4, cup=-0.3, keel=0.1, profile="broad", thick=0.030, lo=(4, 5), puff=0, skin=blade(veins=0.0)).on(f"o{k}").set(name="sepal", dens=0.6))
    for k in range(INNER):
        a = TAU * k / INNER
        d = V(math.cos(a), math.sin(a), 0)
        p = [ring(a, 0.24, -0.12), ring(a, 0.52, -0.02), ring(a, 0.78, 0.20), ring(a, 0.95, 0.46)]
        up = [norm(V(0, 0, 1) - d * 0.7), norm(V(0, 0, 1) - d * 0.8), norm(V(0, 0, 1) - d * 1.0), norm(V(0, 0, 1) - d * 0.9)]
        out.append(leaf(p, 0.33, up, cup=-0.5, keel=0.10, profile=[0.40, 0.74, 0.98, 1.0, 0.88, 0.60, 0.0], thick=0.040, lo=(6, 6), puff=0, veins=5, hi=(60, 80), skin=blade(team=1.0, rim=0.9, lit=1 if k % 2 else -1)).on(f"i{k}").set(name="inner petal", dens=0.9))
    return out


def bowl():
    l = [Limb([C - V(0, 0, 0.62), C - V(0, 0, 0.40), C - V(0, 0, 0.16)], [0.15, 0.30, 0.36], 0.034, 0.6, 0.13)]
    for ang, r, long in TAILS:
        d = V(math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0)
        l.append(Limb([C - V(0, 0, 0.36) + d * 0.14, C - V(0, 0, 0.44) + d * 0.34, C - V(0, 0, 0.56) + d * 0.48], [0.15, 0.105, 0.075], 0.020, 1, 0.10))
    out = [grown(l, 1100, 0.045, 0.0125, wood(moss=0.3)).on("body").set(name="bowl", dens=0.6, reach=0.08)]
    for i, (ang, r, long) in enumerate(TAILS):
        d = V(math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0)
        o = C - V(0, 0, 0.55) + d * 0.46
        back = V(-1, 0, 0) * long * 0.62 + d * long * 0.25
        p = [o, o + d * 0.14 + back * 0.15 - V(0, 0, 0.12), o + back * 0.55 - V(0, 0, 0.26), o + back - V(0, 0, 0.30 + 0.06 * (i % 2))]
        out.append(limb(p, [0.078, 0.058, 0.040, 0.012], (6, 9), (28, 110), spike("#7d6a6e", "#3b2a3a", 0.55)).on(chain([f"t{i}", f"tb{i}"], [p[0], p[1] * 0.35 + p[2] * 0.65, p[3]])).set(name="tail root"))
        if long > 1:            # the long ones end in a leaf of the owner's
            e = norm(p[3] - p[2])
            q = p[3] - e * 0.10
            out.append(leaf([q, q + e * 0.20 + (0, 0, 0.03), q + e * 0.44 + (0, 0, 0.01), q + e * 0.66 - (0, 0, 0.06)], 0.155, [V(0, 0, 1)] * 4, cup=0.5, keel=0.12, profile="broad", thick=0.022, lo=(4, 5), puff=0, skin=blade(team=1.0)).on(f"tb{i}").set(name="tail leaf"))
    return out


def cloud():
    """A thunderhead: lumps of slate, pale on top, with light in the folds."""
    l = [Limb([BALL + V(-0.08, 0, -0.10), BALL + V(0.08, 0, -0.06)], [0.30, 0.30], 0.0, 0, 0.05)]
    lumps = [(a * TAU / 7 + 0.2, -0.05 + 0.12 * (a % 2), 0.37, 0.205 - 0.03 * (a % 2)) for a in range(7)]
    lumps += [(a * TAU / 5 + 0.5, 0.62, 0.35, 0.190 - 0.03 * (a % 2)) for a in range(5)] + [(0.3, 1.25, 0.43, 0.19), (3.3, 1.2, 0.36, 0.17)]
    for a, e, r0, r in lumps:
        d = V(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
        l.append(Limb([BALL + d * r0 * 0.8, BALL + d * r0], [r, r], 0.0, 0, 0.035))

    def skin(c):
        n = hand(c.P, 0.30, 5)
        up = c.N[:, 2] + 0.5 * n
        k = mix(tile(c, STORM_DARK), tile(c, STORM), step(-0.25, 0.05, up))
        k = mix(k, tile(c, "#85808e"), step(0.48, 0.90, up))
        d = plain(c, k, 0.9, edgy=0.0)
        glow = step(0.62, 0.34, c.ao + 0.2 * n)
        vein = np.abs(hand(c.P, 0.26, 31) * 2 + 0.25 * np.sin(c.P[:, 2] * 22 + 9 * hand(c.P, 0.2, 32)))
        lit = np.clip(np.maximum(step(0.060, 0.025, vein) * step(0.75, 0.45, up), 0.85 * glow * step(0.75, 0.3, up)), 0, 1)
        d["emit"] = lit
        d["col"] = mix(d["col"], mix(tile(c, BOLT), tile(c, BOLT_CORE), step(0.030, 0.010, vein)), lit)
        return d
    return [grown(l, 1500, 0.030, 0.0125, skin).on("storm").set(name="cloud", dens=1.1, alone=True, soft=60)]


def _rod(q):
    return [C + V(-0.18, q * 0.30, -0.05), C + V(-0.30, q * 0.66, 0.50), C + V(-0.06, q * 0.74, 1.02), C + V(0.34, q * 0.52, 1.22), C + V(0.62, q * 0.26, 1.16)]


def rods():
    """Two bare stamens that bend over the cloud, a drop of light at the end of each, and the bolts between."""
    out = []
    p = _rod(1)
    out.append(limb(p, [0.105, 0.088, 0.070, 0.055, 0.040], (7, 10), (32, 120), spike(DEAD, "#6d4a5c", 0.22)).on(chain(["rod.L", "rodb.L"], [p[0], p[2], p[4]])).set(name="rod", dens=0.9))
    out.append(ball(0.095, 9, 32, amber(BOLT_CORE, BOLT, by=lambda c: 0.5 + 0.5 * c.N[:, 2])).scale(1.15, 1, 1).move(*p[4]).on("rodb.L").set(name="drop", dens=1.2))
    for f, d, l in ((1, V(-0.5, 0.75, 0.3), 0.24), (2, V(-0.3, 0.55, 0.75), 0.20)):
        o = p[f]
        d = norm(d)
        out.append(limb([o, o + d * l * 0.6, o + d * l + V(0.03, 0, 0.03)], [0.055, 0.040, 0.0], (5, 3), (24, 28), spike(base=0.2)).on("rod.L" if f == 1 else "rodb.L").set(name="thorn"))
    out = both(*out)
    rng = np.random.default_rng(4)
    tips = [_rod(1)[4], _rod(-1)[4]]
    ways = [(BALL + V(0.20, 0.16, 0.34), tips[0]), (BALL + V(0.20, -0.16, 0.34), tips[1]), (tips[0], tips[1])]
    for i, (a, b) in enumerate(ways):
        n = 7
        side = norm(np.cross(b - a, V(1, 0, 0.3)))
        nor = norm(np.cross(b - a, side))
        pts = [a + (b - a) * k / (n - 1) + (side * (0.085 * (-1) ** k + rng.normal() * 0.02) + nor * rng.normal() * 0.05) * (0 < k < n - 1) for k in range(n)]
        # straight pieces, no curve: one flat ribbon from corner to corner
        for k in range(n - 1):
            out.append(limb([pts[k], (pts[k] + pts[k + 1]) / 2, pts[k + 1]], [0.028, 0.032, 0.028], (4, 2), (12, 8), amber(BOLT_CORE, BOLT_CORE)).on(f"bolt{i}").set(name="bolt", dens=0.4, alone=True, ghost=True))
    return out


def storm_lotus(textures=True):
    m = Model("storm_lotus", "plants", ground=False)
    m.hinges = {}
    m.bone("body", C)
    for n, many, r, z, off in (("o", OUTER, 0.26, -0.30, 0.5), ("i", INNER, 0.24, -0.12, 0.0)):
        for k in range(many):
            a = TAU * (k + off) / many
            m.bone(f"{n}{k}", ring(a, r, z), "body")
            m.hinges[f"{n}{k}"] = (-math.sin(a), math.cos(a), 0)
    m.bone("storm", BALL, "body")
    p = _rod(1)
    m.bone("rod.L", p[0], "body")
    m.bone("rodb.L", p[2], "rod.L")
    ends = [(BALL + V(0.20, 0.16, 0.34)), (BALL + V(0.20, -0.16, 0.34)), _rod(1)[4]]
    for i in range(3):
        m.bone(f"bolt{i}", ends[i], "body")
    for i, (ang, r, long) in enumerate(TAILS):
        d = V(math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0)
        o = C - V(0, 0, 0.55) + d * 0.46
        back = V(-1, 0, 0) * long * 0.62 + d * long * 0.25
        m.bone(f"t{i}", o, "body")
        m.bone(f"tb{i}", (o + d * 0.14 + back * 0.15 - V(0, 0, 0.12)) * 0.35 + (o + back * 0.55 - V(0, 0, 0.26)) * 0.65, f"t{i}")
    m.bone("tip", C + V(0.64, 0, 1.14), "body")
    m.add(petals(), bowl(), cloud(), rods())
    import storm_lotus_motion
    storm_lotus_motion.clips(m)
    m.build(textures)
    return m
