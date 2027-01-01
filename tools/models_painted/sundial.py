"""The Sundial: the stump of a tree so old that one counts its years as hours. Round its rim stand twelve flowers, and each opens when its hour
comes; the hour itself is a snail that goes round the rings and has never been late. From the heart of the wood a new shoot has come up, which
is the hand. The owner's are its leaf and two more on the bark."""
from model import Model
from blight_sculpt import Clay, mould
from plants_houses_wild import *
import sundial_motion

HIGH = 0.86                                            # the cut
R = 1.02
HEART = V(0.06, 0.10, HIGH)
HONEY, HONEY_DARK, HONEY_PALE = "#b9986c", "#7d5f48", "#dcc79c"
PETALS = ("#efe3cc", "#eab58c", "#e58f83")             # cream, apricot, coral, by turns
PATH = 0.66                                            # how far from the middle the snail goes


def edge(a):
    """How far the bark reaches, by the way one looks."""
    return R * (1 + 0.045 * np.sin(3 * a + 0.6) + 0.035 * np.sin(5 * a + 2.0) + 0.02 * np.sin(11 * a))


def stump():
    c = Clay()
    feet = np.radians([-76, -30, 14, 62, 112, 160, 206, 248])

    def fn(P):
        a, q, z = np.arctan2(P[:, 1], P[:, 0]), np.hypot(P[:, 0], P[:, 1]), P[:, 2]
        foot = np.max([np.exp(-(np.angle(np.exp(1j * (a - f))) / 0.24) ** 2) for f in feet], axis=0)
        low = np.clip(1 - z / 0.55, 0, 1)
        r = edge(a) * (0.93 + 0.07 * np.clip(z / HIGH, 0, 1)) + 0.10 * low ** 2 + 0.26 * foot * low ** 1.6
        top = HIGH + 0.035 * np.exp(-((q - edge(a) + 0.07) / 0.06) ** 2)               # the bark stands a little over the wood
        split = np.maximum(np.abs(np.angle(np.exp(1j * (a - 2.35)))) * q - 0.05 * np.clip((q - 0.25) / 0.7, 0, 1), HIGH - 0.34 - z)     # it has cracked as it dried
        return np.maximum(np.maximum((q - r) * 0.85, z - top), -split * (q > 0.25))
    c.field(fn, (-1.45, -1.45, 0.0), (1.45, 1.45, HIGH + 0.10), "stump")
    c.dent = lambda P: -0.045 * np.abs(np.sin(np.arctan2(P[:, 1], P[:, 0]) * 21 + 2.5 * noise(P, 0.5, 2, 3))) * (P[:, 2] < HIGH - 0.02)

    def skin(c_):
        x, y, z = c_.P.T
        a, q = np.arctan2(y, x), np.hypot(x, y)
        h = hand(c_.P, 0.3, 4)
        k = np.abs(np.sin(a * 21 + 2.5 * noise(c_.P, 0.5, 2, 3)))
        b = mix(tile(c_, "#30241e"), tile(c_, OLD), step(0.20, 0.42, k + 0.15 * h))
        b = mix(b, tile(c_, OLD_PALE), step(0.80, 0.94, k + 0.1 * h) * 0.8)
        b = mix(b, tile(c_, MOSS), step(0.30, 0.16, z + 0.12 * h) * 0.85)
        # the cut: rings that are not quite round, a pale rim, a dark heart
        w = np.hypot(x - HEART[0], y - HEART[1]) / edge(a) + 0.018 * np.sin(4 * a + 1) + 0.012 * h
        ring = np.abs(((w * 15 + 0.9 * np.sin(w * 9)) % 1) - 0.5) * 2
        t = mix(tile(c_, HONEY), tile(c_, HONEY_PALE), step(0.25, 0.8, w))
        t = mix(t, tile(c_, HONEY_DARK), step(0.72, 0.90, ring) * 0.62)
        hour = np.abs(((a / TAU * 12 + 0.25 * 0) % 1) - 0.5) * 2
        mark = (hour > 1 - 0.055 / np.maximum(q, 0.2)) & (q > 0.80) & (q < 0.90)
        t = mix(t, tile(c_, WOOD_DARK), mark * 0.9)
        t = mix(t, tile(c_, "#d9cda0"), step(0.030, 0.014, np.abs(q - PATH + 0.01 * np.sin(a * 9))) * 0.75)          # where the snail has gone for all these years
        top = (c_.N[:, 2] > 0.55) & (z > HIGH - 0.10) & (q < edge(a) - 0.095)
        col = np.where(top[:, None], t, b)
        d = plain(c_, col, 0.9, edge=HONEY_PALE, edgy=0.4)
        deep = (z < HIGH - 0.06) & (np.abs(np.angle(np.exp(1j * (a - 2.35)))) * q < 0.07) & (q < 0.92) & (q > 0.2)
        d["col"] = mix(d["col"], tile(c_, AMBER), deep * 0.9)
        d["emit"] = np.maximum(d["emit"], deep * 0.8)
        return d
    return [mould(c, 1300, 0.017, skin, reach=0.06).on("stump").set(name="stump", dens=1.15)]


def flowers(m):
    """Each open as it is built; its bone draws it together to a bud."""
    out = []
    for i in range(12):
        a = math.radians(90 - 30 * i)                                                   # clockwise, twelve behind
        d = V(math.cos(a), math.sin(a), 0)
        side = V(-d[1], d[0], 0)
        r = float(edge(np.array([math.atan2(d[1], d[0])]))[0])
        o = d * (r + 0.035) + V(0, 0, HIGH + 0.05)
        up = norm(V(0, 0, 1) + d * 0.35)
        m.bone(f"flower{i}", o, "stump")
        out.append(limb([d * (r - 0.02) + V(0, 0, HIGH - 0.34), d * (r + 0.09) + V(0, 0, HIGH - 0.16), o], [0.020, 0.022, 0.030], (5, 4), (16, 24), lambda c: plain(c, "#5d7048", 0.8, edge="#a3b07a", edgy=0.4)).on("stump").set(name="stalk", dens=0.5))
        col = PETALS[i % 3]
        k = 1.25
        x = norm(np.cross(up, side))

        def petals(u, v, o=o, x=x, side=side, up=up):                                  # one piece, or the coarser meshes of the game lose it
            b = TAU * u
            lobe = np.abs(np.cos(b * 3))
            r = k * (0.012 + 0.215 * v * (1 - 0.40 * (1 - lobe ** 0.6) * v))
            z = k * (0.075 * np.sin(np.clip(v, 0, 1) * 1.9) - 0.030 * (1 - lobe) * v)
            return o + (x * np.cos(b)[..., None] + side * np.sin(b)[..., None]) * r[..., None] + up * z[..., None]

        def petal(c, col=col, o=o, x=x, side=side):
            d = c.P - o
            r, b = np.hypot(d @ x, d @ side) / k, np.arctan2(d @ side, d @ x)
            lobe = np.abs(np.cos(b * 3))
            a = mix(tile(c, "#f6e9c8"), tile(c, col), step(0.045, 0.10, r))
            a = mix(a, tile(c, col) * 0.72, step(0.30, 0.10, lobe) * step(0.05, 0.10, r) * 0.9)
            a = mix(a, tile(c, col) * 0.84, step(0.985, 0.998, lobe) * step(0.05, 0.09, r) * 0.6)
            return plain(c, a, 0.8, edge="#fff3da", edgy=0.35)
        out.append(sheet(petals, (18, 4), (96, 20), 0.014, petal).on(f"flower{i}").set(name="corolla", dens=1.2, through=0.3))
        out.append(ball(0.050 * k, 5, 18, amber(by=lambda c: 0.5 + 0.5 * c.N[:, 2])).scale(1, 1, 0.8).move(*(o + up * 0.035)).on(f"flower{i}").set(name="eye", dens=0.8, alone=True))
    return out


def shoot(m):
    m.bone("shoot", HEART, "stump")
    m.bone("hand", HEART + V(0, 0.02, 0.30), "shoot")
    green = lambda c: plain(c, mix(tile(c, "#3d5442"), tile(c, "#8b9f68"), step(-0.3, 0.3, np.sin(np.arctan2(c.q[:, 2], c.q[:, 1]) * 3))), 0.8, edge="#b6c48a", edgy=0.4)
    o = HEART
    out = [limb([o + V(0, 0, -0.05), o + V(0.01, 0.01, 0.16), o + V(0, 0.02, 0.36)], [0.075, 0.052, 0.045], (7, 4), (26, 40), green).on("shoot").set(name="stem", dens=0.8)]
    # the hand: one tall leaf that stands like a sail
    p = [o + V(0, 0.02, 0.28), o + V(0, 0.07, 0.72), o + V(0, 0.20, 1.18), o + V(0, 0.44, 1.56)]
    out.append(leaf(p, 0.36, [(0.25, -1, 0.15), (0.25, -1, 0.35), (0.25, -0.9, 0.6), (0.2, -0.7, 0.9)], cup=0.35, keel=0.14, profile=[0.10, 0.70, 1.0, 0.92, 0.66, 0.34, 0.03], thick=0.024, lo=(7, 9), hi=(80, 110), puff=0.0, veins=8, skin=blade(team=1.0)).on("hand").set(name="leaf", dens=1.0, through=0.3))
    for s, l in ((1, 0.44), (-1, 0.38)):
        q = o + V(0, 0.01, 0.16)
        out.append(leaf([q, q + V(0.20 * s, -0.04, 0.12), q + V(l * s, -0.10, 0.06)], 0.125, [(0, -0.3, 1), (0, -0.2, 1), (0.5 * s, -0.2, 1)], cup=0.3, keel=0.1, profile=[0.12, 0.85, 1.0, 0.55, 0.04], thick=0.018, lo=(4, 5), hi=(40, 50), puff=0.0, skin=blade("#5d7350", "#37493c", "#94a672")).on("shoot").set(name="leaf", dens=0.8, through=0.3))
    return out


def snail(m):
    """It looks along +x and stands at the three; the clip carries it round."""
    o = V(PATH, 0, HIGH + 0.005)
    m.bone("snail", o, "stump")
    m.bone("horns", o + V(0, -0.20, 0.13), "snail")
    flesh = lambda c: plain(c, mix(tile(c, "#8c7a68"), tile(c, "#c9b79a"), step(0.02, 0.12, c.P[:, 2] - HIGH + 0.03 * hand(c.P, 0.06, 3))), 0.4, edge="#eadcc0", edgy=0.5)
    # it goes clockwise: at the three, toward -y
    out = [limb([o + V(0, 0.27, 0.012), o + V(0, 0.10, 0.045), o + V(0, -0.10, 0.055), o + V(0, -0.20, 0.10), o + V(0, -0.235, 0.15)], [(0.02, 0.012), (0.075, 0.045), (0.080, 0.055), (0.062, 0.058), (0.045, 0.040)], (8, 9), (34, 60), flesh, up=(0, 0, 1)).on("snail").set(name="snail", dens=1.1, ghost=True)]
    for s in (1, -1):
        out.append(limb([o + V(0.025 * s, -0.235, 0.165), o + V(0.05 * s, -0.27, 0.235), o + V(0.075 * s, -0.31, 0.285)], [0.012, 0.010, 0.016], (4, 4), (12, 20), flesh).on("horns").set(name="horn", dens=0.7, ghost=True))

    def shell(c):
        y, z = c.P[:, 1] - o[1] - 0.05, c.P[:, 2] - o[2] - 0.185
        r, a = np.hypot(y, z), np.arctan2(z, y)
        k = ((np.log(np.maximum(r, 1e-3) / 0.02) / 0.52 - a / TAU) % 1)
        line = step(0.16, 0.08, np.minimum(k, 1 - k))
        d = plain(c, mix(mix(tile(c, "#d98b4a"), tile(c, "#f4dcae"), step(0.05, 0.17, r)), tile(c, "#8a4f34"), line), 0.35, edge="#fff0cc", edgy=0.5)
        d["emit"] = 0.22 * step(0.20, 0.05, r)
        return d
    out.append(ball(0.19, 12, 48, shell).scale(0.60, 1.0, 1.0).move(*(o + V(0, 0.05, 0.185))).on("snail").set(name="shell", dens=1.4, ghost=True))
    return out


def sundial(textures=True):
    m = Model("sundial", "plants")
    b = m.bone
    b("ground", (0, 0, 0))
    b("stump", (0, 0, 0.06), "ground")
    m.add(rootwork([(a, 0.80, r, w, 0.36, e) for a, r, w, e in ((-76, 1.44, 0.165, 0.10), (-30, 1.46, 0.15, 0.14), (14, 1.46, 0.165, 0.12), (62, 1.40, 0.15, 0.12), (112, 1.44, 0.165, 0.12), (160, 1.46, 0.15, 0.14), (206, 1.46, 0.165, 0.12), (-112, 1.40, 0.14, 0.10))], tris=1300), stump(), flowers(m), shoot(m), snail(m))
    out = []
    for i, (a, mine, l) in enumerate(((-118, True, 0.62), (-62, True, 0.70), (20, False, 0.60), (150, False, 0.64), (-90, False, 0.52))):
        k = math.radians(a)
        d = V(math.cos(k), math.sin(k), 0)
        o = d * 1.08 + V(0, 0, 0.12)
        b(f"leaf{i}", o, "ground")
        out.append(leaf([o, o + d * 0.14 + V(0, 0, 0.30), o + d * 0.26 + V(0, 0, 0.36 * l / 0.6), o + d * 0.33 + V(0, 0, 0.14)], 0.235, [norm(d * -0.2 + V(0, 0, 1)), norm(d * 0.2 + V(0, 0, 1)), norm(d * 0.7 + V(0, 0, 1)), norm(d + V(0, 0, 0.3))], cup=0.3, keel=0.12, profile=[0.14, 0.85, 1.0, 0.60, 0.04], thick=0.022, lo=(5, 6), hi=(54, 60), puff=0.0, skin=blade(team=1.0) if mine else blade("#48604a", "#2b3b36", "#7c8f62")).on(f"leaf{i}").set(name="leaf", dens=0.9, through=0.3))
    m.add(out)
    sundial_motion.clips(m)
    m.build(textures)
    return m
