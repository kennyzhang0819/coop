"""The Ore Root, the Plants' drill: a maple key, the seed that spins as it falls, has come down on the ore and never stopped. Its two
wings turn a root twisted like an auger down between the crystals. Nothing else: eight stand side by side, 1.4 cells apart, often one
behind the other, and stilts under each made a thicket that hid the ore. The wings stay within 0.8 of the axis."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V

AT = V(0, 0.10, 0)            # the axis, a little behind the middle of the heap
TOP = 1.62                    # of the root
NUT = AT + V(0, 0, 1.74)
TURNS = 2.6
NUT_COL, NUT_DARK, NUT_PALE = "#4c4433", "#2b2822", "#6f7148"


def auger():
    def core(c):
        a = mix(tile(c, "#3a2b2a"), tile(c, "#59443a"), step(-0.1, 0.1, hand(c.P, 0.2, 3)))
        return plain(c, a, 0.9, edge="#83695a", edgy=0.3)
    out = [lathe([(0.02, 0.0), (0.30, 0.045), (0.95, 0.11), (TOP + 0.05, 0.16), (TOP + 0.05, 0.0)], 8, 32, core, axis="z").move(*AT).on("auger").set(name="core", dens=0.7)]
    path, rad = [], []
    for k in range(40):
        t = k / 39
        z = 0.08 + (TOP - 0.18) * t
        w = 0.060 + 0.15 * t ** 0.8        # the thread widens upward
        a = TAU * TURNS * t
        r = 0.02 + 0.085 * t + w * 0.75
        path.append(AT + V(math.cos(a) * r, math.sin(a) * r, z))
        rad.append((w, 0.040 + 0.014 * t))
    rad[0], rad[-1] = (0.015, 0.015), (0.03, 0.03)

    def thread(c):
        a = mix(tile(c, "#a08d72"), tile(c, "#d3c19c"), step(-0.1, 0.25, c.N[:, 2]))
        a = a * (1 + 0.16 * hand(c.P, 0.16, 8))[:, None]
        return plain(c, a, 0.8, edge="#eadfc2", edgy=0.45)
    out.append(limb(path, rad, (5, 40), (16, 260), thread).on("auger").set(name="thread", dens=0.9))
    return out


def wing(lit):
    """Paper near the seed, the owner's beyond."""
    far, near = blade(team=1.0, rim=0.7, veins=0.8, lit=lit), blade("#8d7a55", "#5d4b38", "#a8966c", rim=0.5, veins=0.8, lit=lit)

    def skin(c, info):
        d, e = far(c, info), near(c, info)
        t, side, w = where_on(c, info)
        k = step(0.50, 0.53, t - 0.10 * side + 0.05 * hand(c.P, 0.12, 5))
        d["col"] = mix(e["col"], d["col"], k)
        d["team"] = d["team"] * k
        return d
    return skin


def key():
    def nut(c):
        p = c.P - NUT
        g = np.sin(np.arctan2(p[:, 1], p[:, 0]) * 6 + 5 * p[:, 2])
        a = mix(tile(c, NUT_DARK), tile(c, NUT_COL), step(-0.5, -0.2, g + c.N[:, 2]))
        a = mix(a, tile(c, NUT_PALE), step(0.55, 0.8, c.N[:, 2] + 0.15 * g))
        return plain(c, a, 0.7, edge=NUT_PALE, edgy=0.35)
    out = []
    for q, s in ((1, "L"), (-1, "R")):
        out.append(ball(1.0, 10, 40, nut).scale(0.200, 0.185, 0.175).move(*(NUT + (q * 0.145, 0, 0.02))).on("spin").set(name="nut", dens=1.0))
        o = NUT + V(q * 0.20, 0, 0.09)
        p = [o, o + (q * 0.16, -q * 0.03, 0.18), o + (q * 0.38, -q * 0.07, 0.34), o + (q * 0.60, -q * 0.15, 0.42)]
        n = norm(V(-q * 0.42, -q * 0.50, 0.80))       # pitched as a propeller is
        out.append(leaf(p, 0.33, [n, n, n, n], cup=0.22, keel=0.06, profile=[0.24, 0.42, 0.72, 0.96, 1.0, 0.82, 0.22], thick=0.034, lo=(6, 7), puff=0, veins=6, skin=wing(q)).on(f"wing.{s}").set(name="wing", dens=1.3))
        # its thick edge, as a real one has
        rib = [o + (-q * 0.03, 0, -0.04)] + [x + np.cross(n, norm(p[-1] - p[0])) * y for x, y in zip(p[1:], (-0.13 * q, -0.27 * q, -0.10 * q))]
        out.append(limb(rib, [0.060, 0.046, 0.034, 0.012], (5, 6), (16, 60), spike("#a89a68", NUT_COL, 0.25), up=(0.1, 1, 0)).on(f"wing.{s}").set(name="rib", dens=0.9))
    return out


def ore_root(textures=True):
    m = Model("ore_root", "plants", size=512)
    m.bone("spin", AT, "root")
    m.bones["auger"] = (tuple(AT), "spin")
    for q, s in ((1, "L"), (-1, "R")):
        m.bones[f"wing.{s}"] = (tuple(NUT + V(q * 0.20, 0, 0.09)), "spin")
    m.add(auger(), key())
    import ore_root_motion
    ore_root_motion.clips(m)
    m.build(textures)
    return m
