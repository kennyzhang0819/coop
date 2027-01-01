"""The Bower: a nursery. Two boughs bend to each other and make an arbour, grown over with jade vine; from it hang three pods in
which units grow, the largest in the middle, and a dormouse on the beam minds them: she sleeps, and while something grows she
rocks it. The caps of the pods are the owner's. It looks along -y."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

BARK, BARK_DARK, BARK_PALE = "#5f4a40", "#2c2027", "#a08774"
GREEN, GREEN_DARK, GREEN_PALE = "#4a7a4e", "#22432f", "#93b377"
JADE, JADE_DARK, JADE_PALE = "#5a9c78", "#2c6448", "#cfe2bd"      # the flowers of the jade vine, which are so in truth
PODS = [(V(-0.80, -0.50, 2.02), 0.86, 0.285), (V(0.02, -0.66, 2.10), 1.22, 0.385), (V(0.82, -0.50, 2.02), 0.90, 0.295)]      # where it hangs, how long, how wide
MOUSE, BIG = V(0.42, 0.02, 2.50), 1.25
VINES = [(V(-1.28, -0.12, 2.12), 0.95), (V(1.30, -0.10, 2.10), 0.88), (V(-1.02, 0.62, 2.42), 0.80), (V(1.05, 0.62, 2.40), 0.86), (V(-0.34, 0.84, 2.60), 0.90), (V(0.40, 0.86, 2.58), 0.84)]
FACE = norm(V(0, -0.86, 0.50))


def boughs():
    bark = lambda: wood(BARK, BARK_DARK, BARK_PALE, moss=0.3, foot=0.5)
    out = []
    for q, s in ((-1, "L"), (1, "R")):
        l = [Limb([(1.22 * q, 0.42, 0.0), (1.16 * q, 0.36, 0.55), (1.20 * q, 0.24, 1.25), (1.02 * q, 0.12, 1.95), (0.50 * q, 0.06, 2.34), (-0.12 * q, 0.04 + 0.10 * q, 2.44)], [0.34, 0.235, 0.20, 0.185, 0.155, 0.07], 0.026, 3 * q, 0.10, n=22),
             Limb([(0.92 * q, 0.66, 0.0), (1.02 * q, 0.56, 0.60), (1.30 * q, 0.40, 1.20), (1.12 * q, 0.50, 1.90), (0.55 * q, 0.62, 2.40), (-0.16 * q, 0.62, 2.52)], [0.24, 0.17, 0.14, 0.135, 0.12, 0.05], 0.020, -3 * q, 0.09, n=22)]
        for a, far in ((-65, 0.62), (-10, 0.34), (50, 0.50), (120, 0.55)):
            a = math.radians(a if q > 0 else 180 - a)
            d = V(math.cos(a), math.sin(a), 0)
            o = V(1.16 * q, 0.44, 0)
            l.append(Limb([o + (0, 0, 0.34), o + d * 0.24 + (0, 0, 0.16), o + d * far + (0, 0, 0.02)], [0.17, 0.13, 0.03], 0.016, 3, 0.08))
        for i, (at, long, r) in enumerate(PODS):        # the hooks that carry the pods
            if (i == 0) == (q < 0):
                o = V(at[0] * 0.92, 0.06, 2.22 if i != 1 else 2.38)
                l.append(Limb([o, o + (0, -0.22, 0.13), V(at[0], at[1] + 0.03, at[2] + 0.28), at + (0, 0, -0.02)], [0.10, 0.082, 0.066, 0.050], 0.010, 2, 0.06))
        out.append(grown(l, 2150, 0.035, 0.013, bark(), cut=lambda x: 0.004 - x[:, 2]).on(f"bough.{s}").set(name="bough", dens=0.8, reach=0.07))
    return out


def pods():
    out = []
    for i, (at, long, r) in enumerate(PODS):
        mid = at - V(0, 0, long * 0.56)
        # the light, and who grows in it
        def inner(c, mid=mid, r=r, long=long, i=i):
            w = (c.P - mid) / (r, r, long * 0.5)
            a = mix(tile(c, "#e07a14"), tile(c, "#ffb845"), step(0.1, 0.35, -w[:, 1] * 0.9 + 0.3 * w[:, 2]))
            glow = np.ones(c.n) * 0.85
            x, z = w[:, 0], w[:, 2]
            front = w[:, 1] < 0
            a = mix(a, tile(c, AMBER_CORE), step(0.95, 0.75, np.hypot(x / 0.75, (z - 0.05) / 0.85)) * front)
            # somebody asleep: a head bent down with a leaf on it, knees drawn up
            bean = np.hypot((x + 0.06 + 0.30 * (z + 0.15) ** 2) / 0.40, (z + 0.24) / 0.36)       # curled up, the back to one side
            head = np.hypot((x - 0.10) / 0.36, (z - 0.16) / 0.23)
            sprout = np.minimum(np.hypot(((x + 0.16) * 0.9 + (z - 0.50) * 0.45) / 0.24, ((z - 0.50) * 0.9 - (x + 0.16) * 0.45) / 0.085), np.hypot(((x - 0.20) * 0.9 - (z - 0.52) * 0.45) / 0.20, ((z - 0.52) * 0.9 + (x - 0.20) * 0.45) / 0.075))
            who = np.maximum.reduce([step(1.0, 0.86, q) for q in (bean, head, sprout, np.hypot((x - 0.02) / 0.035, (z - 0.42) / 0.09))]) * front
            shut = step(0.03, 0.015, np.abs(z - 0.13 + 1.2 * (x - 0.22) ** 2)) * step(0.11, 0.09, np.abs(x - 0.22))      # an eye that sleeps
            who = who * (1 - 0.8 * shut) * (1 - 0.6 * step(1.14, 1.0, head) * step(0.96, 1.02, head) * step(0.1, 0.0, z))
            a = mix(a, tile(c, "#a04c16"), who)
            glow = glow * (1 - 0.6 * who)
            d = plain(c, a, 0.4, 0.0, 0.0, edgy=0.0)
            d["emit"] = glow.astype(np.float32)
            return d
        out.append(ball(1.0, 12, 60, inner).scale(r * 0.90, r * 0.90, long * 0.46).move(*mid).on(f"life{i}").set(name="life", dens=1.1, alone=True))
        # husks: two before it that stand ajar, three behind
        for k, (a, w) in enumerate(((-90 - 62, 0.86), (-90 + 62, 0.86), (20, 0.80), (90, 0.84), (160, 0.80))):
            a = math.radians(a)
            d = V(math.cos(a), math.sin(a), 0)
            p = [at + d * r * 0.16 - (0, 0, 0.03 * long), at + d * r * 0.98 - (0, 0, 0.26 * long), at + d * r * 1.10 - (0, 0, 0.58 * long), at + d * r * 0.62 - (0, 0, 0.92 * long), at + d * r * 0.05 - (0, 0, 1.12 * long)]
            g = ("#7d5740", "#8a6247", "#6d4b3a")[k % 3]
            out.append(leaf(p, r * w, [d + (0, 0, 0.8), d + (0, 0, 0.25), d, d - (0, 0, 0.4), d - (0, 0, 0.9)], cup=0.95, keel=0.05, profile=[0.20, 0.72, 0.98, 1.0, 0.86, 0.56, 0.10], thick=0.040, lo=(6, 8), puff=0, hi=(60, 110), skin=husk(g, "#4a3236", "#d6bb90", 0.020, lit=1 if k % 2 else -1)).on(f"door{i}.{'L' if k == 0 else 'R'}" if k < 2 else f"pod{i}").set(name="husk", dens=1.0))
        # its cap, the owner's
        for k in range(5):
            a = TAU * k / 5 - math.pi / 2 + TAU / 10
            d = V(math.cos(a), math.sin(a), 0)
            p = [at + d * 0.02 + (0, 0, 0.05), at + d * r * 0.70 + (0, 0, 0.02), at + d * r * 1.14 - (0, 0, 0.12 * long), at + d * r * 1.36 - (0, 0, 0.27 * long)]
            out.append(leaf(p, r * 0.56, [V(0, 0, 1), V(0, 0, 1) + d * 0.5, d + (0, 0, 0.5), d + (0, 0, 0.3)], cup=0.55, keel=0.12, profile="broad", thick=0.022, lo=(5, 6), puff=0, veins=5, skin=blade(team=1.0, rim=0.7, lit=1 if k % 2 else -1)).on(f"pod{i}").set(name="cap", dens=1.0))
    return out


def vines():
    """The jade vine: strings of claws, widest above."""
    out = []
    rng = np.random.default_rng(3)
    for i, (o, long) in enumerate(VINES):
        end = o - V(0, 0, long)
        out.append(limb([o + (0.0, 0.05, 0.10), o + (0.02, 0, -0.1), o * 0.5 + end * 0.5 + (0.02, 0.01, 0), end], [0.03, 0.035, 0.03, 0.01], (5, 5), (16, 40), spike("#8fa35a", "#4f6a3c", 0.1)).on(chain([f"vine{i}", f"vineb{i}"], [o, o * 0.5 + end * 0.5, end])).set(name="string", dens=0.5))
        tiers = 6
        for t in range(tiers):
            z = o[2] - 0.06 - long * 0.90 * t / (tiers - 1)
            r = 0.20 * (1 - 0.62 * t / (tiers - 1))
            for k in range(5 if t < 3 else 4):
                a = TAU * (k + 0.5 * (t % 2)) / (5 if t < 3 else 4) + rng.uniform(-0.15, 0.15)
                d = V(math.cos(a), math.sin(a), 0)
                c = V(o[0], o[1], z)
                p = [c, c + d * r * 0.9 - (0, 0, 0.02), c + d * r * 1.35 - (0, 0, 0.12 - 0.05 * t / tiers), c + d * r * 1.10 - (0, 0, 0.24 - 0.10 * t / tiers)]
                out.append(leaf(p, 0.075 - 0.030 * t / tiers, [V(0, 0, 1), V(0, 0, 1) + d, d, d - (0, 0, 0.4)], cup=0.8, keel=0.12, profile="petal", thick=0.018, lo=(3, 4), puff=0, hi=(20, 30), veins=3, skin=blade(JADE, JADE_DARK, JADE_PALE, veins=0.0, rim=0.4, root=0.8, lit=1 if k % 2 else -1)).on(f"vine{i}" if t < tiers / 2 else f"vineb{i}").set(name="flower", dens=0.7, alone=True))
    # leaves over the beams: few, broad, none before the pods
    for x, y, z, a, l, w in ((-1.16, 0.30, 2.10, 165, 0.46, 0.20), (-0.80, 0.55, 2.38, 120, 0.56, 0.24), (-0.45, 0.50, 2.52, 75, 0.58, 0.25), (0.02, 0.62, 2.58, 100, 0.60, 0.25), (0.50, 0.55, 2.52, 60, 0.58, 0.25), (0.85, 0.52, 2.36, 50, 0.56, 0.24), (1.18, 0.30, 2.10, 10, 0.44, 0.20),
                             (-0.62, 0.24, 2.42, 200, 0.44, 0.19), (-0.16, 0.34, 2.54, 150, 0.46, 0.20), (0.92, 0.22, 2.26, -25, 0.44, 0.19)):
        a = math.radians(a)
        d = V(math.cos(a), math.sin(a), 0.10)
        o = V(x, y, z)
        p = [o, o + d * l * 0.35 + (0, 0, 0.10), o + d * l * 0.72 + (0, 0, 0.07), o + d * l - (0, 0, 0.08)]
        out.append(leaf(p, w, [V(0, -0.1, 1)] * 4, cup=0.5, keel=0.14, profile="broad", thick=0.022, lo=(5, 6), puff=0, veins=5, skin=blade(GREEN, GREEN_DARK, GREEN_PALE, rim=0.45, lit=1 if x < 0 else -1)).on("bough.L" if x < 0 else "bough.R").set(name="leaf", dens=0.8))
    return out


def bed():
    """A bed of leaves and moss under the pods: who is ready falls softly."""
    out = []
    def moss(c):
        r = np.hypot(c.P[:, 0] / 0.98, (c.P[:, 1] + 0.52) / 0.62)
        n = hand(c.P, 0.25, 7)
        a = mix(tile(c, "#3f5f3e"), tile(c, "#6b8c4c"), step(-0.05, 0.10, 0.5 * n + 1.5 * (c.N[:, 2] - 0.93)))
        a = mix(a, tile(c, "#86a45a"), step(0.34, 0.40, n))
        return plain(c, a * (0.75 + 0.25 * step(1.0, 0.8, r))[:, None], 0.95, edgy=0.2)
    out.append(ball(1.0, 16, 60, moss).scale(0.98, 0.62, 0.17).move(0, -0.52, 0.02).warp(lambda v: np.column_stack([v[:, :2], np.maximum(v[:, 2], 0.0)])).on("bed").set(name="moss", dens=0.6))
    for k in range(9):
        a = math.radians(180 + 180 * k / 8)
        d = V(math.cos(a) * 1.0, math.sin(a) * 0.66, 0)
        o = V(0, -0.52, 0) + d * 0.80
        p = [o + (0, 0, 0.05), o + d * 0.20 + (0, 0, 0.15), o + d * 0.40 + (0, 0, 0.17), o + d * 0.56 + (0, 0, 0.10)]
        out.append(leaf(p, 0.21, [V(0, 0, 1)] * 4, cup=-0.35, keel=-0.05, profile="broad", thick=0.022, lo=(5, 5), puff=0, veins=5, skin=blade(GREEN, GREEN_DARK, GREEN_PALE, rim=0.5, lit=1 if k % 2 else -1)).on("bed").set(name="bed leaf", dens=0.8))
    return out


def mouse():
    """The dormouse: round, apricot, with ears like petals and a tail like a brush that hangs down."""
    FUR, DARK, PALE = "#96694a", "#5c3e30", "#e4d6bd"
    o = MOUSE
    at = lambda x, y, z: o + V(x, y, z) * BIG

    def coat(c):
        p = (c.P - o) / BIG
        n = 0.04 * hand(c.P, 0.14, 3)
        a = mix(tile(c, DARK), tile(c, FUR), step(-0.30, 0.05, c.N[:, 2] + 2 * n))
        a = mix(a, tile(c, "#b5855c"), step(0.55, 0.70, c.N[:, 2] + 2 * n))
        a = mix(a, tile(c, PALE), step(-0.02, 0.03, -p[:, 1] - 0.20 - 0.3 * np.abs(p[:, 0]) + n) * step(0.30, 0.24, p[:, 2]))
        return plain(c, a, 0.9, 0.0, 0.0, edge="#d0ab80", edgy=0.3)

    def face(c):
        p = (c.P - at(0, -0.19, 0.36)) / BIG
        n = 0.04 * hand(c.P, 0.14, 3)
        a = mix(tile(c, FUR), tile(c, "#b5855c"), step(0.45, 0.60, c.N[:, 2] + 2 * n))
        a = mix(a, tile(c, PALE), step(-0.005, 0.02, -p[:, 1] - 0.065 - 0.3 * np.abs(p[:, 0]) - 0.5 * p[:, 2]))
        for q in (1, -1):       # a dark mask round each eye
            d = np.hypot((p[:, 0] - q * 0.088) / 0.062, (p[:, 2] - 0.025) / 0.050) + (p[:, 1] > 0) * 9
            a = mix(a, tile(c, "#4a2f26"), step(1.0, 0.85, d))
        a = mix(a, tile(c, "#3a2022"), step(1.0, 0.8, np.hypot(p[:, 0] / 0.030, (p[:, 2] + 0.022) / 0.022) + (p[:, 1] > -0.13) * 9))
        return plain(c, a, 0.9, 0.0, 0.0, edge="#d0ab80", edgy=0.3)
    L = lambda path, r: Limb([at(*p) for p in path], [x * BIG for x in r], 0.003, 0, 0.05)
    out = [grown([L([(0, 0.08, 0.10), (0, 0.02, 0.15), (0, -0.07, 0.20)], [0.165, 0.185, 0.14])], 300, 0.02, 0.009, coat).on("mouse").set(name="mouse", dens=1.3),
           grown([L([(0, -0.14, 0.37), (0, -0.20, 0.36), (0, -0.30, 0.335)], [0.13, 0.135, 0.055])], 380, 0.02, 0.008, face).on("mousehead").set(name="mouse head", dens=1.7)]
    for q, s in ((1, "L"), (-1, "R")):
        e = at(q * 0.095, -0.15, 0.44)
        p = [e, e + V(q * 0.05, 0.0, 0.085) * BIG, e + V(q * 0.085, 0.005, 0.165) * BIG]
        out.append(leaf(p, 0.085 * BIG, norm(V(q * 0.25, -1, 0.35)), cup=-0.5, keel=0, profile=[0.55, 0.95, 1.0, 0.85, 0.15], thick=0.018, lo=(4, 4), puff=0, hi=(28, 32), skin=lambda c, info: _ear(c, info)).on(f"ear.{s}").set(name="ear", dens=1.3))

        def eye(c, m=at(q * 0.088, -0.285, 0.388)):
            k = (c.P - m) @ norm(V(-0.35, -0.6, 0.8)) / (0.036 * BIG)
            return plain(c, mix(tile(c, "#1a1212"), tile(c, "#fff6e0"), step(0.90, 0.95, k)), 0.3, edgy=0.0)
        out.append(ball(0.036 * BIG, 7, 24, eye).move(*at(q * 0.088, -0.285, 0.388)).on(f"eye.{s}").set(name="eye", dens=1.6, alone=True))
        # hands hold the beam's edge, and the string of the pod
        out.append(limb([at(q * 0.11, -0.10, 0.19), at(q * 0.13, -0.20, 0.11), at(q * 0.10, -0.24, 0.02)], [0.05 * BIG, 0.038 * BIG, 0.030 * BIG], (5, 4), (20, 26), spike("#b5855c", FUR, 0.6)).on(f"hand.{s}").set(name="hand"))
    t = [at(0.10, 0.16, 0.08), at(0.24, 0.14, 0.12), at(0.36, 0.0, 0.06), at(0.38, -0.10, -0.16), at(0.34, -0.12, -0.40)]

    def brushy(c):
        v = c.q[:, 0] / max(float(c.q[:, 0].max()), 1e-6)
        a = mix(tile(c, FUR), tile(c, DARK), step(0.45, 0.60, v + 0.10 * hand(c.P, 0.12, 5)))
        a = mix(a, tile(c, PALE), step(0.84, 0.90, v + 0.06 * hand(c.P, 0.08, 6)))
        return plain(c, a * (0.88 + 0.24 * step(-0.2, 0.3, c.N[:, 2]))[:, None], 0.95, edgy=0.2)
    out.append(limb(t, [0.040 * BIG, 0.055 * BIG, 0.075 * BIG, 0.095 * BIG, 0.02 * BIG], (7, 9), (30, 70), brushy).on(chain(["tail0", "tail1"], [t[0], t[2], t[4]])).set(name="tail", dens=1.0))
    return [p.set(ghost=True) for p in out]


def _ear(c, info):
    t, s, w = where_on(c, info)
    a = mix(tile(c, "#96694a"), tile(c, "#dba58c"), step(0.80, 0.68, s) * step(0.95, 0.85, t) * (c.q[:, 2] > -0.5))
    return plain(c, a, 0.9, edge="#d0ab80", edgy=0.3)


def bower(textures=True):
    m = Model("bower", "plants", size=1024)
    m.zoom = 0.94
    for q, s in ((-1, "L"), (1, "R")):
        m.bones[f"bough.{s}"] = ((1.16 * q, 0.44, 0.10), "root")
    for i, (at, long, r) in enumerate(PODS):
        m.bone(f"pod{i}", at + (0, 0, 0.16), "bough.L" if i == 0 else "bough.R")
        m.bone(f"life{i}", at - (0, 0, long * 0.56), f"pod{i}")
        for q, s in ((-1, "L"), (1, "R")):
            m.bones[f"door{i}.{s}"] = (tuple(at + (q * r * 0.25, -r * 0.1, -0.03)), f"pod{i}")
    m.bone("glow", PODS[1][0] - (0, 0.45, PODS[1][1] * 0.56), "life1")
    m.bone("leaf", (0.02, 0.62, 2.58), "bough.R")
    for i, (o, long) in enumerate(VINES):
        m.bone(f"vine{i}", o, "bough.L" if o[0] < 0 else "bough.R")
        m.bone(f"vineb{i}", o - V(0, 0, long * 0.5), f"vine{i}")
    m.bone("bed", (0, -0.5, 0))
    at = lambda x, y, z: MOUSE + V(x, y, z) * BIG
    m.bone("mouse", at(0, 0.05, 0.02), "bough.R")
    m.bone("mousehead", at(0, -0.10, 0.32), "mouse")
    for q, s in ((1, "L"), (-1, "R")):
        m.bones[f"ear.{s}"] = (tuple(at(q * 0.095, -0.15, 0.44)), "mousehead")
        m.bones[f"eye.{s}"] = (tuple(at(q * 0.088, -0.285, 0.388)), "mousehead")
        m.bones[f"hand.{s}"] = (tuple(at(q * 0.11, -0.10, 0.19)), "mouse")
    m.bone("tail0", at(0.10, 0.16, 0.08), "mouse")
    m.bone("tail1", at(0.36, 0.0, 0.06), "tail0")
    m.add(boughs(), pods(), vines(), bed(), mouse())
    import bower_motion
    bower_motion.clips(m)
    m.build(textures)
    return m
