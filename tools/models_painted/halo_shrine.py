"""The Halo Shrine: a hollow snag in which an owl sleeps, and behind it stands a flower that opens only for the night, round its head like a
halo. Nobody knows whether the owl dreams the night or the night the owl. From here the Nightthorns go out. The owner's are two long
leaves that hang from the snag like the ends of a stole."""
from model import Model
from plants_houses_wild import *
import halo_shrine_motion

C = V(0, 0.08, 1.63)                                   # the middle of the halo, where it looks, its up
N = norm(V(0, -0.80, 0.60))
X, U = V(1, 0, 0), V(0, 0.60, 0.80)
SEAT = V(0, -0.20, 0.98)                                # where the owl sits
HEAD = SEAT + V(0, -0.03, 0.47)
BIG, PERCH = 1.38, V(0, -0.20, 1.15)                     # the owl is built small at SEAT and sits larger at PERCH
sits = lambda v: PERCH + (np.asarray(v) - SEAT) * BIG
small = lambda P: (P - PERCH) / BIG + SEAT
MOON, MOON_DARK, MOON_TIP = "#c9c8b0", "#7d8a72", "#efe9d2"
NIGHT, NIGHT_DARK, NIGHT_TIP = "#2c2d28", "#191b19", "#454a3e"
DOWN, DOWN_DARK, DOWN_PALE = "#6d5140", "#3b2b25", "#cbb692"
RAYS = 13                                               # pale and dark by turns, open below where the owl sits
turned = lambda i: math.radians(-126 + 252 * i / (RAYS - 1))


def at(a, r, d=0.0):
    """a from the top, clockwise."""
    return C + (X * math.sin(a) + U * math.cos(a)) * r + N * d


def halo():
    out = []
    for i in range(RAYS):
        a = turned(i)
        pale = i % 2 == 0
        r0, r1, w, d = (0.43, 1.02, 0.195, 0.03) if pale else (0.43, 0.94, 0.230, -0.05)
        p = [at(a, r0, d), at(a, r0 + 0.3 * (r1 - r0), d + 0.07), at(a, r0 + 0.7 * (r1 - r0), d + 0.09), at(a, r1, d + (0.02 if pale else -0.04))]
        skin = blade(MOON, MOON_DARK, MOON_TIP, veins=0.3, rim=0.5) if pale else blade(NIGHT, NIGHT_DARK, NIGHT_TIP, veins=0.3, rim=0.5)
        out.append(leaf(p, w, N, cup=0.35, keel=0.12, profile=[0.42, 0.72, 0.95, 1.0, 0.82, 0.50, 0.20, 0.0], thick=0.026, lo=(5, 6), hi=(56, 90), puff=0.0, veins=5, skin=skin).on(f"ray{i}").set(name="ray", dens=1.0, through=0.25))
    # the ring that holds them, and its light
    ring = [at(TAU * k / 20, 0.49, 0.07) for k in range(20)]

    def glow(c):
        d = plain(c, mix(tile(c, "#d8c27e"), tile(c, "#fff3c4"), step(0.0, 0.7, c.N @ N.astype(np.float32))), 0.5, edgy=0.0)
        d["emit"][:] = 0.75
        return d
    out.append(strap(ring, [N] * 20, 0.085, 0.05, glow, closed=True, lo=20, hi=120).on("light").set(name="ring", dens=0.9, alone=True))
    return out


def snag():
    """Broken off long ago: a throne with two horns."""
    l = [Old([(0, 0.12, 0.0), (0, 0.10, 0.45), (0, 0.08, 0.86)], [0.56, 0.46, 0.50], 0.030, 1.0, 0.13),
         Old([(0, 0.34, 0.50), (0, 0.44, 0.95), (0, 0.36, 1.30)], [0.34, 0.25, 0.15], 0.024, 1.5, 0.11)]
    for s, top in ((-1, 1.52), (1, 1.30)):
        l.append(Limb([(0.30 * s, 0.06, 0.62), (0.52 * s, 0.00, 0.98), (0.60 * s, -0.06, top - 0.14), (0.52 * s, -0.10, top)], [0.20, 0.15, 0.09, 0.018], 0.020, 2.5 * s, 0.09))
    rows = ((-52, 0.96, 0.13), (-8, 1.00, 0.13), (38, 0.96, 0.12), (88, 0.92, 0.12), (140, 0.97, 0.12), (188, 1.00, 0.13), (-128, 0.96, 0.13), (-90, 0.90, 0.10))
    bowl = lambda x: 0.46 - np.linalg.norm((x - (PERCH + V(0, -0.02, 0.30))) / V(1, 1, 0.95), axis=1)
    return rootwork([(a, 0.24, r, w, 0.42, 0.10) for a, r, w in rows], tris=2400, more=l, cut=bowl, bone="snag")


def owl():
    def coat(c):
        p = small(c.P) - SEAT
        h = hand(c.P, 0.10, 3)
        row = np.sin(p[:, 2] * 46 + 2.2 * np.abs(np.sin(p[:, 0] * 24)))
        a = mix(tile(c, DOWN_DARK), tile(c, DOWN), step(-0.3, 0.2, row + 0.3 * h))
        front = step(0.10, 0.03, np.abs(p[:, 0]) - 0.11 + 0.1 * h) * step(-0.03, -0.10, p[:, 1])
        a = mix(a, mix(tile(c, DOWN_PALE), tile(c, DOWN), step(0.55, 0.8, row)), front)
        return plain(c, a, 0.85, edge=DOWN_PALE, edgy=0.35)

    def face(c):
        p = small(c.P) - HEAD
        x, z = np.abs(p[:, 0]), p[:, 2]
        h = hand(c.P, 0.08, 5)
        a = mix(tile(c, DOWN_DARK), tile(c, DOWN), step(-0.2, 0.3, np.sin(z * 50 + 8 * x) + h))
        front = step(-0.06, -0.12, p[:, 1])
        e = np.hypot(x - 0.125, z - 0.015)
        disc = step(0.175, 0.155, e + 0.01 * h) * front
        a = mix(a, tile(c, DOWN_PALE), disc)
        a = mix(a, tile(c, "#8d6f52"), step(0.155, 0.165, e) * step(0.19, 0.18, e) * front)
        a = mix(a, a * 0.82, disc * step(0.3, 0.8, np.sin(np.arctan2(z - 0.015, x - 0.125) * 11)) * step(0.06, 0.09, e))
        return plain(c, a, 0.85, edge=DOWN_PALE, edgy=0.3)
    o, h = SEAT, HEAD
    k = [limb([o + V(0, 0.02, -0.02), o + V(0, 0.01, 0.10), o + V(0, 0, 0.26), o + V(0, -0.01, 0.42)], [0.17, 0.255, 0.265, 0.17], (11, 8), (48, 70), coat).on("owl").set(name="owl", dens=1.1, ghost=True),
         ball(0.235, 13, 60, face).scale(1.16, 0.92, 0.90).move(*h).on("head").set(name="head", dens=1.5, ghost=True)]
    for s in (1, -1):
        n = "L" if s > 0 else "R"
        # tufts like two leaves
        q = h + V(0.14 * s, -0.03, 0.14)
        k.append(leaf([q - V(0.04 * s, 0, 0.03), q + V(0.07 * s, -0.01, 0.10), q + V(0.17 * s, 0.02, 0.22)], 0.072, (0, -1, 0.3), cup=0.4, keel=0.1, profile=[0.7, 1.0, 0.6, 0.0], thick=0.030, lo=(3, 4), hi=(30, 40), puff=0.0, skin=blade(DOWN, DOWN_DARK, DOWN_PALE)).on("head").set(name="tuft", ghost=True))
        # eyes: a lid of down that lifts from a light
        e = h + V(0.125 * s, -0.185, 0.015)

        def eye(c, e=e):
            P = small(c.P)
            r = np.hypot(P[:, 0] - e[0], P[:, 2] - e[2])
            a = mix(tile(c, AMBER), tile(c, "#ffd45a"), step(0.075, 0.05, r))
            a = mix(a, tile(c, "#140f0c"), step(0.046, 0.039, r))
            a = mix(a, tile(c, "#fff6dc"), step(0.019, 0.014, np.hypot(P[:, 0] - e[0] + 0.018, P[:, 2] - e[2] - 0.022)))
            d = plain(c, a, 0.3, edgy=0.0)
            d["emit"] = 0.7 * step(0.040, 0.048, r)
            return d
        k.append(ball(0.088, 8, 36, eye).scale(1, 0.62, 1).move(*e).on(f"eye{n}").set(name="eye", ghost=True, alone=True, dens=1.6))

        def lid(c, e=e):
            P = small(c.P)
            a = mix(tile(c, "#94765a"), tile(c, "#33241d"), step(0.030, 0.018, np.abs(P[:, 2] - e[2] + 0.030 - 3.0 * (P[:, 0] - e[0]) ** 2)))
            return plain(c, a, 0.8, edge=DOWN_PALE, edgy=0.3)
        k.append(ball(0.100, 8, 36, lid).scale(1, 0.66, 1).move(*(e + V(0, -0.006, 0))).on(f"lid{n}").set(name="lid", ghost=True, dens=1.4))
        # folded wings
        w = o + V(0.19 * s, 0.0, 0.38)
        k.append(leaf([w, w + V(0.095 * s, -0.03, -0.12), w + V(0.085 * s, -0.05, -0.27), w + V(0.02 * s, -0.04, -0.42)], 0.155, (s, -0.45, 0.25), cup=0.6, keel=0.1, profile=[0.55, 1.0, 0.95, 0.65, 0.0], thick=0.030, lo=(4, 6), hi=(44, 70), puff=0.0, veins=6, skin=blade("#57412f", DOWN_DARK, "#94765a")).on(f"wing{n}").set(name="wing", ghost=True))
    b = h + V(0, -0.215, -0.045)
    k.append(limb([b + V(0, 0.03, 0.04), b + V(0, -0.035, 0.0), b + V(0, -0.025, -0.075)], [0.030, 0.034, 0.005], (6, 4), (20, 24), spike("#c98f3e", "#7a4f28", 0.1)).on("head").set(name="beak", ghost=True))
    return [q.move(*-SEAT).scale(BIG).move(*PERCH) for q in k]


def halo_shrine(textures=True):
    m = Model("halo_shrine", "plants")
    b = m.bone
    b("ground", (0, 0, 0))
    b("snag", (0, 0.1, 0.1), "ground")
    b("halo", C, "snag")
    b("light", C + N * 0.07, "halo")
    for i in range(RAYS):
        b(f"ray{i}", at(turned(i), 0.46), "halo")
    b("owl", PERCH, "snag")
    b("head", sits(HEAD - V(0, 0, 0.14)), "owl")
    for s, n in ((1, "L"), (-1, "R")):
        e = HEAD + V(0.125 * s, -0.185, 0.015)
        b(f"eye{n}", sits(e), "head")
        b(f"lid{n}", sits(e + V(0, 0, 0.07)), "head")
        b(f"wing{n}", sits(SEAT + V(0.19 * s, 0, 0.38)), "owl")
        b(f"stole{n}", (0.50 * s, -0.26, 0.86), "snag")
    m.add(snag(), halo(), owl())
    for s, n, l in ((1, "L", 0.74), (-1, "R", 0.66)):
        o = V(0.50 * s, -0.26, 0.86)
        m.add(leaf([o + V(-0.02 * s, 0.14, 0.02), o + V(0.03 * s, -0.06, 0.02), o + V(0.08 * s, -0.20, -0.24), o + V(0.10 * s, -0.36, -l)], 0.185, [(0.2 * s, -0.4, 1), (0.2 * s, -0.7, 1), (0.25 * s, -1, 0.5), (0.2 * s, -1, 0.5)], cup=0.45, keel=0.12, profile="long", thick=0.024, lo=(5, 8), hi=(54, 90), puff=0.0, veins=6, skin=blade(team=1.0, rim=0.7, lit=s)).on(f"stole{n}").set(name="stole", dens=1.0))
    halo_shrine_motion.clips(m)
    m.build(textures)
    return m
