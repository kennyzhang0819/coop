"""The Sky Yard: a tower that grew wings. With them it lifts what is built below out of the hatch in its yard. What they are proud of:
the wings; what is mended: one feather, which is a board."""
from humans_houses import *
from model import Model
from rover import ring
import drill_yard_moves

BRICK, IRONWORK = "#6a4034", "#4c4955"
YARD = V(0.0, -0.44, 0.0)
DECK = 0.60                               # how high the yard stands
ROOT = V(0.50, 0.42, 1.62)                # the left wing's shoulder
BACK = 38                                 # how far the wings lean back, to be seen from above
FAN = [(8, 0.86, 0.26), (26, 1.02, 0.29), (44, 1.20, 0.31), (62, 1.38, 0.32), (79, 1.46, 0.31)]      # each feather: degrees above level, length, width


def tower(m):
    m.bone("house", (0, 0, 0.1), "root")
    x, y0, y1, h = 0.66, 0.42, 1.28, 1.50

    def wall(c):
        d = lay(courses(c, BRICK, h=0.085, w=0.20, tone=0.20, gap=0.10), stone("#77717a", h=0.15, w=0.28)(c), (c.P[:, 2] < 0.40).astype(np.float32))
        d = lay(d, steel(IRONWORK)(c), (np.abs(c.P[:, 2] - h + 0.06) < 0.07).astype(np.float32))
        d = lay(d, gold()(c), (np.abs(np.abs(c.P[:, 2] - h + 0.06) - 0.066) < 0.011).astype(np.float32))
        return windows(d, c, [(0.72, 0.62, (1, 0)), (1.02, 0.62, (1, 0)), (0.72, 0.62, (-1, 0)), (1.02, 0.62, (-1, 0)), (-0.3, 0.62, (0, 1)), (0.3, 0.62, (0, 1))], 0.17, 0.46)
    out = [block([(s * x, y, z) for s in (1, -1) for y in (y0, y1) for z in (0.10, h)], 0.016, wall).set(name="tower", dens=0.9)]
    for s in (1, -1):
        for y in (y0 + 0.02, y1 - 0.04):
            out.append(block([(s * (x + a), y + b, z) for z, k in ((0.10, 1.0), (1.30, 0.55)) for a in (-0.06, 0.13 * k) for b in (-0.10, 0.10)], 0.014, steel(IRONWORK, more=lambda c, d: lay(d, gold()(c), (np.abs(c.P[:, 2] - 0.42) < 0.02).astype(np.float32)))).set(name="pier", dens=0.7))
    # the shoulders both wings hang from: a beam of iron with a round of light in the middle
    beam = block([(s * 0.74, ROOT[1] + a, z) for s in (1, -1) for a in (-0.13, 0.20) for z in (h - 0.02, h + 0.20)] + [(s * 0.34, ROOT[1] + a, h + 0.34) for s in (1, -1) for a in (-0.10, 0.18)], 0.02, steel(IRONWORK, trim=0.022))
    out.append(beam.set(name="beam"))

    def face(c):
        r, a = c.q[:, 2], c.q[:, 1] / 0.28
        d = lay(steel(IRONWORK)(c), gold()(c), ((r > 0.235) | (r < 0.05)).astype(np.float32))
        d = lay(d, light(*BLUE, by=lambda c: np.clip(1.15 - r / 0.25, 0.1, 1))(c), ((r < 0.225) & (r > 0.055) & (np.abs((np.arctan2(c.P[:, 2] - 1.42, c.P[:, 0]) / (2 * np.pi) * 6) % 1 - 0.5) < 0.455)).astype(np.float32))
        return d
    rose = lathe([(0.0, 0.0), (0.0, 0.33), (0.07, 0.33), (0.09, 0.27), (0.06, 0.25), (0.06, 0.0)], 18, 96, face, 0.01, "y").rot("z", 180).move(0, y0 - 0.02, 1.42)
    out.append(rose.set(name="rose", dens=1.1))
    roof = [r.set(dens=0.8) for r in gable_roof(-0.66, 0.66, 0.62, 1.28, h - 0.02, 1.98, shingles("#6b4a3a"), 0.08)]
    ridge = limb([(-0.78, 0.95, 2.0), (0.78, 0.95, 2.0)], [(0.040, 0.034)] * 2, (6, 2), (26, 50), gold(), power=3)
    gables = [block([(s * (0.62 + k), a, b) for k in (-0.03, 0.03) for a, b in ((0.62, h - 0.02), (1.28, h - 0.02), (0.95, 1.95))], 0.008, lambda c: courses(c, BRICK, h=0.085, w=0.20, tone=0.20, gap=0.10)).set(name="gable", dens=0.7) for s in (1, -1)]
    out += roof + [ridge.set(name="ridge")] + gables
    m.bone("stack0", (0.36, 1.12, 1.6), "house")
    m.bone("smoke", (0.36, 1.12, 2.62), "stack0")
    pipe = lathe([(0.0, 0.0), (0.0, 0.12), (0.80, 0.105), (0.82, 0.14), (0.96, 0.15), (0.96, 0.09), (0.84, 0.075), (0.84, 0.0)], 12, 56, lambda c: lay(steel("#7d5228")(c), gold()(c), ((c.q[:, 0] > 0.81) | (np.abs(c.q[:, 0] - 0.46) < 0.03)).astype(np.float32)), 0.008, "z").move(0.36, 1.12, 1.6)
    out.append(pipe.on("stack0").set(name="stack", dens=0.8))
    return [p.on("house") if p.bone == "root" else p for p in out]


def yard(m):
    """Round, a step above the ground, with a hatch of two leaves and lamps about it."""
    at = YARD
    R = 1.00

    def skin(c):
        r = c.q[:, 2]
        a = np.arctan2(c.P[:, 1] - at[1], c.P[:, 0] - at[0])
        top = c.N[:, 2] > 0.75
        d = courses(c, "#716c76", h=0.15, w=0.28)
        plates = steel("#5c5964")(c)
        joint = (np.abs((a / (2 * np.pi) * 12) % 1 - 0.5) > 0.485) | (np.abs(r - 0.76) < 0.008)
        plates["col"] = plates["col"] * np.where(joint, 0.5, 1.0)[:, None]
        band = (r > 0.80) & (r < 0.94)
        warn = lay(steel("#c8962f")(c), steel("#2b2730")(c), (((a / (2 * np.pi) * 24 + r * 2) % 1) < 0.5).astype(np.float32))
        d = lay(d, plates, top.astype(np.float32))
        d = lay(d, warn, (top & band).astype(np.float32))
        d = lay(d, gold()(c), (top & (r > 0.945)).astype(np.float32))
        return lay(d, light("#f2ffff", "#0f6f9a", by=lambda c: np.clip(1.0 - r / 0.62, 0, 1))(c), (top & (r < 0.575)).astype(np.float32))
    deck = lathe([(0.0, 0.0), (0.0, R + 0.02), (DECK - 0.16, R - 0.04), (DECK - 0.12, R), (DECK - 0.10, R), (DECK - 0.10, 0.58), (DECK - 0.13, 0.56), (DECK - 0.13, 0.0)], 24, 150, skin, 0.012, "z").move(at[0], at[1], 0.10)
    out = [deck.on("house").set(name="yard", dens=1.0)]
    hoop = ring(lathe([(-0.02, 0.56), (-0.02, 0.63), (0.05, 0.62), (0.05, 0.57), (-0.019, 0.56)], 24, 110, gold(), 0.008, "z")).move(at[0], at[1], DECK)
    out.append(hoop.on("house").set(name="hatchring"))
    for i, s in enumerate((-1, 1)):
        m.bone(f"leaf{i}", at + V(s * 0.56, 0, DECK + 0.02), "house")
        arc = [(0.57 * math.cos(t) * s, 0.57 * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 9)]
        if s < 0:
            arc = arc[::-1]
        leaf = plate(arc, 0.035, corner=0.01, rim=0.008, lo=0.10, hi=0.012, skin=lambda c: lay(steel("#8b8792", trim=0.03)(c), steel("#2b2730")(c), (np.abs((c.q[:, 1] / 0.19) % 1 - 0.5) < 0.06).astype(np.float32)))
        out.append(leaf.face((0, 0, 1), (0, 1, 0), at + V(0, 0, DECK + 0.015)).on(f"leaf{i}").set(name="leaf", ghost=True))
    for k in range(6):
        a = math.radians(60 * k + 30)
        p = at + V(0.87 * math.cos(a), 0.87 * math.sin(a), DECK - 0.02)
        if p[1] > 0.30:
            continue
        lamp = lathe([(0.0, 0.0), (0.0, 0.065), (0.05, 0.065), (0.06, 0.048), (0.13, 0.040), (0.16, 0.0)], 9, 36, lambda c: lay(gold()(c), light(*BLUE, by=lambda c: 0.6 + 0 * c.q[:, 0])(c), (c.q[:, 0] > 0.06).astype(np.float32)), 0.005, "z").move(*p)
        out.append(lamp.on("house").set(name="lamp", dens=0.8))
    # the way in, under the yard, and the cloths beside it
    y0 = at[1] - R + 0.02
    door = plate([(-0.24, 0.0), (-0.24, 0.30), (-0.13, 0.43), (0.0, 0.48), (0.13, 0.43), (0.24, 0.30), (0.24, 0.0)], 0.12, corner=0.012, rim=0.010, lo=0.10, hi=0.012, skin=lambda c: lay(stone("#8a848c", h=0.13, w=0.2)(c), boards("#7a5334", 0.095)(c), (arch(c.q[:, 0], c.q[:, 1], 0.34, 0.40) < 0).astype(np.float32)))
    out.append(door.face((0, -1, 0), (0, 0, 1), (0, y0 + 0.02, 0.10)).on("house").set(name="door"))
    m.bone("steam", at + V(-0.45, 0, DECK + 0.1), "house")
    m.bone("steam2", at + V(0.45, 0, DECK + 0.1), "house")
    m.bone("spark", at + V(0, 0, DECK), "house")
    return out


def wings(m):
    """Five feathers of steel in each, as long as a man is tall three times, and a row of short ones of gold over their roots."""
    out = []
    lean = math.radians(BACK)
    out_ = V(0, -math.cos(lean), math.sin(lean))                                         # where a wing's face looks
    up = V(0, math.sin(lean), math.cos(lean))
    for w, s in enumerate((1, -1)):
        root = V(ROOT[0] * s, ROOT[1], ROOT[2])
        m.bone(f"wing{w}", root, "house")

        def quill(a, l, wd, skin, lift, thick=0.032):
            d = V(s * math.cos(a), 0, 0) + up * math.sin(a)
            o = [(-wd * 0.26, 0.0), (-wd * 0.50, l * 0.34), (-wd * 0.50, l * 0.80), (-wd * 0.20, l * 0.97), (wd * 0.10, l), (wd * 0.42, l * 0.86), (wd * 0.50, l * 0.62), (wd * 0.46, l * 0.28), (wd * 0.26, 0.0)]
            p = plate(o, thick, keel=0.10, corner=0.016, rim=0.010, lo=0.12, hi=0.013, skin=skin)
            return p.face(tuple(out_), tuple(d), tuple(root + out_ * lift + d * 0.06))

        def feather(l, k):
            def f(c):
                d = steel("#77727e" if k % 2 else "#8d8894", trim=0.030)(c)
                barb = np.abs(((c.q[:, 1] + 0.9 * np.abs(c.q[:, 0])) / 0.13) % 1 - 0.5) > 0.44
                d["col"] = d["col"] * np.where(barb & (c.rim > 0.03), 0.62, 1.0)[:, None]
                return lay(d, gold()(c), (np.abs(c.q[:, 0]) < 0.016).astype(np.float32))
            return f
        for i, (deg, l, wd) in enumerate(FAN):
            b = f"quill{w}{i}"
            m.bone(b, root, f"wing{w}")
            bad = w == 1 and i == 2
            out.append(quill(math.radians(deg), l * (0.94 if bad else 1), wd, boards("#8a5f38", 0.085) if bad else feather(l, i), 0.02 + 0.020 * (i % 2)).on(b).set(name="board" if bad else "feather", ghost=True, dens=0.95))
        for i, deg in enumerate((16, 36, 56, 76)):
            out.append(quill(math.radians(deg), 0.56 + 0.05 * i, 0.235, steel("#4b4754", trim=0.030), 0.085 + 0.012 * (i % 2), 0.028).on(f"quill{w}{i}").set(name="covert", ghost=True, dens=0.9))
        boss = lathe([(-0.10, 0.0), (-0.10, 0.19), (0.13, 0.19), (0.17, 0.14), (0.20, 0.0)], 14, 64, lambda c: lay(steel(IRONWORK)(c), gold()(c), ((c.q[:, 2] > 0.155) & (c.q[:, 0] > 0.05) | (c.q[:, 2] < 0.06)).astype(np.float32)), 0.012)
        boss.aim(tuple(out_)).move(*root)
        out.append(boss.on("house").set(name="shoulder"))
    return out


def ship(m):
    """What is being built: a small bird of steel, still without its paint. It waits below the hatch."""
    at = YARD + V(0, 0, DECK + 0.02)
    m.bone("lift", at, "house")
    pts = [(0.0, -0.46, 0.20), (0.10, -0.22, 0.14), (0.12, 0.10, 0.12), (0.07, 0.34, 0.16), (0.09, -0.16, 0.30), (0.09, 0.12, 0.31), (0.05, 0.36, 0.26)]
    hull = block([at + V(s * x, y, z) for x, y, z in pts for s in (1, -1)], 0.014, lambda c: lay(steel("#a19ca8")(c), gold()(c), (c.P[:, 1] < at[1] - 0.46).astype(np.float32)))
    out = [hull.set(name="hull")]
    for s in (1, -1):
        o = [(0.07 * s, 0.14), (0.44 * s, -0.14), (0.42 * s, -0.24), (0.07 * s, -0.16)]
        out.append(plate(o if s < 0 else o[::-1], 0.03, corner=0.01, rim=0.006, lo=0.12, hi=0.013, skin=steel("#7d7984", trim=0.02)).face((0, 0, 1), (0, -1, 0), at + V(0, 0, 0.22)).set(name="blade"))
    out.append(block([at + V(x, y, z) for x in (-0.05, 0.05) for y, z in ((-0.16, 0.28), (0.02, 0.28), (-0.10, 0.37), (0.0, 0.37))], 0.012, light(*BLUE, by=lambda c: 0.4 + 0 * c.q[:, 0])).set(name="window"))
    return [p.move(*-at).scale(1.35).move(*at).on("lift").set(ghost=True, alone=True) for p in out]


def drill_yard(textures=True):
    m = Model("drill_yard", "humans")
    m.zoom = 1.0
    m.add(footing(), tower(m), yard(m), wings(m), ship(m))
    for s in (1, -1):
        m.add(banner((0.44 * s, YARD[1] - 0.925, 0.60), 0.20, 0.44, (0.43 * s, -0.90, 0), False).on("house"))
    at = (-1.22, 1.22, 2.75)
    pole = limb([(-1.22, 1.22, 0.1), (-1.22, 1.22, 1.5), at], [0.034, 0.030, 0.022], (6, 3), (24, 60), steel(IRONWORK), up=(1, 0, 0))
    tip_ = lathe([(-0.02, 0.0), (0.0, 0.045), (0.06, 0.040), (0.20, 0.0)], 7, 28, gold(), 0.004, "z").move(*at)
    flag, chain = pennant(m, at, "house", 0.95, 0.27)
    m.add(pole.on("house").set(name="pole"), tip_.on("house").set(name="tip"), flag)
    drill_yard_moves.clips(m, chain, len(FAN))
    m.build(textures)
    return m
