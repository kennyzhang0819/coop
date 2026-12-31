"""Plants: bark plates and bent roots, leaves and petals laid in layers, one light of sap or dew. Nothing straight, no face."""
import math

from kit import *

SAP, HOT = "#ffa51e", "#fffbd0"
DEW, FOAM = "#2ab4e8", "#eaffff"
RAMPS["ivory"] = ["#6a5440", "#a08a68", "#d2bd92", "#ecdcb6", "#fffae4"]
LIN["ivory"] = np.array([lin(h) for h in RAMPS["ivory"]])


def limb(a, b, ra, rb, ramp="bark", n=7, bow=(0, 0, 0), knot=0.12):
    """A root or branch from a to b, thick at both ends, bowed in the middle."""
    a, b = np.array(a, float), np.array(b, float)
    path = [a + (b - a) * t + np.array(bow) * math.sin(math.pi * t) for t in (0, 0.22, 0.5, 0.8, 1)]
    m = (ra + rb) / 2
    return tube(path, [ra * 0.92, ra * (1 + knot), m, rb * (1 + knot), rb * 0.85], n, ramp, ridge=(3, 0.07), smooth=50)


def toes(at, size, bone, spread=(-38, 0, 38), back=True, ramp="bark_dark", tip="bone", drop=None):
    """A foot of roots that grip the ground, each ending in a pale claw."""
    x, y, z = at
    out = []
    for a in list(spread) + ([180] if back else []):
        s = size * (0.7 if a == 180 else 1.0)
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        p = [(x, y, z), (x + c * s * 0.45, y + q * s * 0.45, z * 0.95), (x + c * s * 0.85, y + q * s * 0.85, size * 0.13)]
        out.append(tube(p, [size * 0.24, size * 0.2, size * 0.13], 6, ramp, smooth=50).on(bone))
        out.append(tube([p[2], (x + c * s * 1.02, y + q * s * 1.02, size * 0.1), (x + c * s * 1.25, y + q * s * 1.25, 0.0)], [size * 0.12, size * 0.1, 0], 5, tip).on(bone))
    return out


def thornblade():
    m = Model("thornblade", "plants")
    m.bone("hips", (0, 0, 0.56))
    m.bone("chest", (0.0, 0, 0.7), "hips")
    m.bone("head", (0.1, 0, 1.1), "chest")
    m.bone("cloak", (-0.16, 0, 1.0), "chest")
    m.bone("tail", (-0.3, 0, 0.66), "cloak")
    m.bone("leg.L", (0, 0.15, 0.56), "hips")
    m.bone("shin.L", (0.1, 0.19, 0.33), "leg.L")
    m.bone("foot.L", (-0.02, 0.2, 0.09), "shin.L")
    m.bone("arm.L", (0.02, 0.3, 1.0), "chest")
    m.bone("fore.L", (0.02, 0.42, 0.74), "arm.L")
    m.bone("blade", (0.3, -0.36, 0.7), "fore.R")
    m.bone("tip", (1.1, -0.3, 1.35), "blade")

    # Legs, bent, on gripping roots.
    m.add(both(limb((0, 0.13, 0.6), (0.1, 0.19, 0.32), 0.14, 0.11).on("leg.L"),
               limb((0.1, 0.19, 0.34), (-0.02, 0.2, 0.09), 0.115, 0.09, "bark_dark").on("shin.L"),
               hull([(0.13, 0.12, 0.42), (0.13, 0.26, 0.42), (0.21, 0.19, 0.45), (0.15, 0.14, 0.24), (0.15, 0.24, 0.24), (0.22, 0.19, 0.31), (0.06, 0.12, 0.34), (0.06, 0.26, 0.34)], "bark", 0.015).on("shin.L"),
               *toes((-0.02, 0.2, 0.09), 0.21, "foot.L")))
    # Trunk: waist of twisted root, breastplate of bark in two lapped halves.
    m.add(tube([(0, 0, 0.5), (-0.01, 0, 0.62), (0.02, 0, 0.78)], [(0.17, 0.14), (0.13, 0.11), (0.17, 0.14)], 8, "bark_dark", ridge=(4, 0.08), twist=20), bone="hips")
    m.add(hull([(0.2, 0.0, 0.72), (0.27, 0.0, 0.95), (0.13, 0.17, 0.7), (0.17, 0.24, 0.95), (0.07, 0.24, 1.08), (0.12, 0.0, 1.1), (-0.12, 0.17, 0.72),
                (-0.18, 0.24, 0.98), (-0.14, 0.18, 1.1)], "bark", 0.022, both=True), bone="chest")
    m.add(both(hull([(0.235, 0.02, 0.98), (0.2, 0.2, 1.04), (0.24, 0.02, 0.86), (0.18, 0.18, 0.86), (0.29, 0.03, 0.96), (0.235, 0.19, 0.99), (0.28, 0.03, 0.89), (0.12, 0.26, 0.92)], "bark", 0.015).set(lift=0.1)), bone="chest")
    m.add(gem_of(((0.285, 0, 0.93)), 0.05), bone="chest")
    # Loin leaves.
    for a, l, r in ((0, 0.36, "leaf"), (40, 0.32, "leaf_dark"), (-40, 0.32, "leaf_dark")):
        m.add(leaf(l, 0.2, r, bend=25).rot("y", 68).move(0.13).rot("z", a).move(0, 0, 0.62), bone="hips")

    # Mantle: three rows of leaves over the shoulders and down the back, the uppermost in the team's colour.
    for a in (75, 105, 135, 165, 195, 225, 255, 285):
        back = abs(a - 180) < 50
        m.add(leaf(0.7 if back else 0.5, 0.32, "leaf_dark", bend=38, tip=0.8).rot("y", 48).move(0.1).rot("z", a).move(-0.05, 0, 0.98).on("cloak" if back else "chest"))
    for a in (62, 95, 122, 150, 180, 210, 238, 265, 298):
        m.add(leaf(0.5 if abs(a - 180) < 50 else 0.42, 0.29, "leaf", bend=40, tip=0.8).rot("y", 32).move(0.09).rot("z", a).move(-0.04, 0, 1.04).on("chest"))
    m.add(leaf(0.6, 0.34, bend=20, tip=0.8).rot("y", 62).move(0.08).rot("z", 180).move(-0.17, 0, 1.03).team(), bone="cloak")
    for a in (55, 118):
        m.add(both(leaf(0.46, 0.34, bend=55, thick=0.03, tip=0.7).rot("y", 6).move(0.07).rot("z", a).move(-0.03, 0.09, 1.11).team()), bone="chest")

    # Helm: a seed husk with one slit of light and long thorns.
    m.add(hull([(0.3, 0.0, 1.13), (0.33, 0.0, 1.28), (0.2, 0.1, 1.1), (0.22, 0.15, 1.27), (0.23, 0.0, 1.47), (0.12, 0.12, 1.44), (0.0, 0.0, 1.62),
                (-0.05, 0.15, 1.33), (0.02, 0.11, 1.1), (-0.14, 0.0, 1.42), (-0.1, 0.0, 1.15)], "bark", 0.02, both=True), bone="head")
    m.add(hull([(0.33, 0, 1.14), (0.365, 0, 1.28), (0.27, 0, 1.46), (0.3, 0.028, 1.27), (0.27, 0.0, 1.2), (0.28, 0.02, 1.17), (0.25, 0.02, 1.42)], bevel=0, both=True).glow(HOT, SAP, (0.34, 0, 1.28), 0.2), bone="head")
    m.add(both(hull([(0.31, 0.03, 1.12), (0.34, 0.035, 1.28), (0.24, 0.03, 1.5), (0.2, 0.15, 1.13), (0.22, 0.17, 1.28), (0.1, 0.13, 1.47), (0.1, 0.17, 1.2)], "bark", 0.014).set(lift=0.14)), bone="head")
    m.add(both(tube([(0.0, 0.1, 1.42), (-0.06, 0.17, 1.55), (-0.15, 0.24, 1.7), (-0.2, 0.25, 1.88), (-0.17, 0.22, 2.02)], [0.07, 0.066, 0.052, 0.034, 0], 6, "bone")), bone="head")
    m.add(both(tube([(-0.06, 0.1, 1.3), (-0.2, 0.17, 1.36), (-0.33, 0.2, 1.47)], [0.055, 0.042, 0], 5, "bone")), bone="head")

    # Arms.
    m.add(both(limb((0.02, 0.27, 1.02), (0.02, 0.42, 0.74), 0.11, 0.09).on("arm.L"),
               limb((0.02, 0.42, 0.76), (0.28, 0.36, 0.7), 0.1, 0.135, bow=(0, 0.03, -0.02)).on("fore.L"),
               hull([(0.24, 0.29, 0.62), (0.24, 0.43, 0.62), (0.24, 0.29, 0.78), (0.24, 0.43, 0.78), (0.38, 0.31, 0.64), (0.38, 0.41, 0.64), (0.38, 0.31, 0.75), (0.38, 0.41, 0.75)], "bark_dark", 0.02).warp(lambda x, y, z: (0.3 + (x - 0.3) * 1.35, 0.36 + (y - 0.36) * 1.35, 0.7 + (z - 0.7) * 1.35)).on("fore.L")))
    m.add(tube([(0.12, 0.46, 0.75), (0.2, 0.55, 0.82), (0.32, 0.6, 0.94)], [0.045, 0.035, 0], 5, "bone").on("fore.L"))
    # The blade: a leaf as long as its bearer, light running down the rib.
    L = 1.25
    edge = [(0.0, 0.05), (0.12, 0.13), (0.4, 0.16), (0.8, 0.17), (1.05, 0.12), (L, 0.0), (1.02, -0.13), (0.75, -0.17), (0.4, -0.15), (0.12, -0.12), (0.0, -0.05)]
    b = slab(edge, 0.05, "leaf", 0.02, rim=0.72).set(noise=0.02)
    core = slab([(0.02, 0.05), (0.5, 0.085), (1.0, 0.055), (1.21, 0.0), (1.0, -0.055), (0.5, -0.085), (0.02, -0.05)], 0.066, bevel=0).glow("#8ff06a")
    heart = slab([(0.02, 0.02), (0.5, 0.042), (1.0, 0.025), (1.16, 0.0), (1.0, -0.025), (0.5, -0.042), (0.02, -0.02)], 0.08, bevel=0).glow("#fbffdc")
    grip = tube([(-0.2, 0, 0), (-0.1, 0, 0), (0.08, 0, 0)], [0.03, 0.04, 0.055], 6, "bark_dark")
    guard = both(tube([(0.0, 0, 0.0), (0.05, 0.0, 0.14), (0.16, 0.0, 0.23)], [0.045, 0.035, 0], 5, "bone").rot("x", 90))
    for p in [b, core, heart, grip] + guard:
        m.add(p.rot("x", 118).rot("y", -40).rot("z", 8).move(0.33, -0.36, 0.7), bone="blade")

    for p in m.parts:   # a big head reads from above
        if p.bone == "head":
            p.warp(lambda x, y, z: (0.08 + (x - 0.08) * 1.15, y * 1.15, 1.08 + (z - 1.08) * (1.15 if z < 1.5 else 1.05) + (0.042 if z >= 1.5 else 0)))
    m.info["stride"] = 1.25

    def idle(t):
        b = wave(t)
        return {"chest": (0, 1.5 * b, 0), "hips": dict(p=(0, 0, -0.012 * (1 + b))), "head": (0, -1.5 * wave(t, 1, -0.1), 3 * wave(t, 1, 0.3)),
                "cloak": (0, 3 * wave(t, 1, -0.2), 0), "blade": (0, -3 * b, 0), "leg.L": (0, 1.5 * (1 + b) - 3, 0), "leg.R": (0, 1.5 * (1 + b) - 3, 0)}

    def walk(t):
        d = {"hips": dict(p=(0, 0, 0.045 * abs(wave(t, 1, 0.12)) - 0.03), r=(0, 10, 0)), "chest": (0, 6, 9 * wave(t, 1, 0.25)), "head": (0, -12, -7 * wave(t, 1, 0.25)),
             "cloak": (0, 20 + 7 * wave(t, 2, -0.1), 0), "blade": (0, 14, 0)}
        for s, ph in (("L", 0.0), ("R", 0.5)):
            a, k = step(t, ph, 36, 62)
            d[f"leg.{s}"], d[f"shin.{s}"], d[f"foot.{s}"] = (0, a - 10, 0), (0, k, 0), (0, -a * 0.6 - k * 0.5, 0)
        d["arm.L"] = (0, 32 * wave(t, 1, 0.25) , 0)
        d["arm.R"] = (0, -14 * wave(t, 1, 0.25) + 10, 0)
        return d

    def attack(t):
        # Down from over the shoulder, then back across.
        a = curve(t, (0, 0), (0.17, -88), (0.3, 52), (0.45, 44), (0.6, 10), (1, 0))
        turn = curve(t, (0, 0), (0.17, -34), (0.3, 26), (0.48, 38), (0.62, -36), (0.8, -20), (1, 0))
        side = curve(t, (0, 0), (0.3, 0), (0.46, 60), (0.62, -48), (0.8, -20), (1, 0))
        push = curve(t, (0, 0), (0.17, -0.07), (0.3, 0.16), (0.7, 0.1), (1, 0))
        return {"hips": dict(p=(push, 0, -0.04 * curve(t, (0, 0), (0.3, 1), (1, 0)))), "chest": (0, curve(t, (0, 0), (0.17, -10), (0.3, 18), (0.7, 10), (1, 0)), turn),
                "head": (0, 0, -turn * 0.7), "arm.R": (0, a * 0.7, side * 0.5), "fore.R": (0, a * 0.4, side * 0.5), "blade": (0, a * 0.35, 0),
                "arm.L": (0, -a * 0.5, 0), "cloak": (0, 0.25 * abs(a), -turn * 0.4),
                "leg.L": (0, -26 * curve(t, (0, 0), (0.3, 1), (0.8, 0.8), (1, 0)), 0), "shin.L": (0, 22 * curve(t, (0, 0), (0.3, 1), (0.8, 0.8), (1, 0)), 0),
                "leg.R": (0, 16 * curve(t, (0, 0), (0.3, 1), (0.8, 0.8), (1, 0)), 0)}

    def death(t):
        k = curve(t, (0, 0), (0.35, 0.3), (0.75, 1), (0.85, 0.95), (1, 1))
        return {"root": dict(r=(0, -84 * k, 0), p=(-0.1 * k, 0, 0.13 * k)), "chest": (0, -10 * k, 12 * k), "head": (0, 24 * k, 25 * k), "leg.L": (0, -30 * k, 0), "shin.L": (0, 55 * k, 0),
                "leg.R": (0, 12 * k, 0), "shin.R": (0, 18 * k, 0), "arm.R": (30 * k, 60 * k, -40 * k), "arm.L": (-50 * k, -40 * k, 0), "blade": (0, 60 * k, -20 * k), "cloak": (0, 25 * k, 0)}
    m.clip("idle", 2.4, idle, True)
    m.clip("walk", 0.4, walk, True)
    m.clip("attack", 0.86, attack, hit=0.22, hit2=0.48)
    m.clip("death", 1.1, death)
    m.build()


def gem_of(at, r, hot=HOT, cold=SAP):
    """A bead of sap."""
    return lathe([(-r, 0), (-r * 0.6, r * 0.8), (r * 0.2, r), (r, 0)], 6, axis="x").move(*at).glow(hot, cold, (at[0] + r, at[1], at[2]), r * 2.2)


def flower(at, d, r, heart=True, count=6, bend=-30):
    """An open flower in the team's colour with a bead of sap in it."""
    d = Vector(d).normalized()
    s = d.orthogonal().normalized()
    t = d.cross(s)
    out = []
    for i in range(count):
        a = 2 * math.pi * i / count
        o = s * math.cos(a) + t * math.sin(a)
        out.append(tuft(Vector(at) + o * r * 0.12, o + d * 0.45, r, r * 0.8, "white", bend * -1, d, r * 0.09, 0.7).team())
    if heart:
        out.append(lathe([(-r * 0.05, r * 0.26), (r * 0.22, r * 0.2), (r * 0.3, 0)], 6).aim(d).move(*at).glow(HOT, SAP, Vector(at) + d * r * 0.3, r * 0.4))
    return out


def bloom(at, d, r):
    """A great flower: two rings of the team's petals, green below, a sun of sap in it."""
    d = Vector(d).normalized()
    s = d.orthogonal().normalized()
    t = d.cross(s)
    out = []
    for n, k, w, up, turn, ramp in ((7, 1.05, 0.6, 0.02, 0.5, "leaf"), (8, 1.0, 0.72, 0.28, 0.0, None), (6, 0.62, 0.62, 0.8, 0.3, None)):
        for i in range(n):
            a = 2 * math.pi * (i + turn) / n
            o = s * math.cos(a) + t * math.sin(a)
            p = tuft(Vector(at) + o * r * 0.1 + d * r * 0.1 * up, o + d * up, r * k, r * w, ramp or "white", 24, d, r * 0.07, 0.6)
            out.append(p if ramp else p.team())
    out.append(lathe([(0, r * 0.24), (r * 0.16, r * 0.22), (r * 0.3, 0)], 9).aim(d).move(*at).glow(HOT, SAP, Vector(at) + d * r * 0.3, r * 0.3))
    return out


def ironbark():
    m = Model("ironbark", "plants")
    m.bone("body", (-0.05, 0, 0.78))
    m.bone("crown", (-0.25, 0, 1.55), "body")
    m.bone("gun", (0.2, 0, 1.02), "body")
    m.bone("barrel", (0.5, 0, 1.0), "gun")
    m.bone("glow", (1.36, 0, 0.98), "barrel")
    m.bone("tip", (1.5, 0, 0.98), "barrel")
    m.bone("leg.L", (-0.08, 0.42, 0.8), "root")
    m.bone("shin.L", (0.08, 0.56, 0.46), "leg.L")
    m.bone("foot.L", (-0.1, 0.58, 0.16), "shin.L")

    # Legs like stumps, on wide roots.
    m.add(both(limb((-0.08, 0.36, 0.92), (0.1, 0.56, 0.44), 0.25, 0.2, "bark", 9).on("leg.L"),
               limb((0.1, 0.56, 0.52), (-0.1, 0.58, 0.16), 0.21, 0.18, "bark_dark", 9).on("shin.L"),
               hull([(0.16, 0.42, 0.62), (0.16, 0.72, 0.62), (0.32, 0.57, 0.66), (0.2, 0.46, 0.3), (0.2, 0.7, 0.3), (0.34, 0.57, 0.42), (0.02, 0.4, 0.5), (0.02, 0.75, 0.5), (0.1, 0.57, 0.74)], "bark", 0.03).set(lift=0.06).on("shin.L"),
               *toes((-0.08, 0.58, 0.18), 0.36, "foot.L", (-48, 0, 48))))
    # Trunk: a broad stump, cut off above, plated like an old oak.
    m.add(tube([(-0.08, 0, 0.55), (-0.08, 0, 0.72), (-0.06, 0, 1.05), (-0.1, 0, 1.4), (-0.14, 0, 1.62)], [(0.2, 0.26), (0.44, 0.36), (0.52, 0.44), (0.42, 0.37), (0.44, 0.38)], 14, "bark_dark", ridge=(7, 0.05), smooth=40), bone="body")
    rnd = random.Random(4)
    for z, r, ry, n, h in ((0.8, 0.40, 0.5, 9, 0.36), (1.12, 0.41, 0.49, 8, 0.38), (1.42, 0.36, 0.43, 8, 0.34)):
        for k in range(n):
            a = 2 * math.pi * (k + (0.5 if z == 1.12 else 0)) / n
            c, q = math.cos(a), math.sin(a)
            if c > 0.8:
                continue
            w = 0.19 * rnd.uniform(0.85, 1.15)
            pl = hull([(0, -w, -h / 2), (0, w, -h / 2), (-0.03, -w * 0.8, h / 2), (-0.03, w * 0.8, h / 2), (0.09, -w * 0.7, -h * 0.35), (0.09, w * 0.7, -h * 0.35), (0.06, -w * 0.5, h * 0.35), (0.06, w * 0.5, h * 0.35), (0.05, 0, -h * 0.62)], "bark", 0.018)
            m.add(pl.rot("z", math.degrees(a)).move(-0.08 + c * r, q * ry, z).set(lift=rnd.uniform(-0.16, 0.04)), bone="body")
    # The hollow with its light, high in the front, a brow of bark over it.
    m.add(slab([(0, -0.2), (0.15, -0.05), (0.13, 0.14), (0, 0.26), (-0.13, 0.14), (-0.15, -0.05)], 0.12, bevel=0).rot("z", 90).move(0.33, 0, 1.38).glow(HOT, "#ff8a14", (0.38, 0, 1.36), 0.22), bone="body")
    m.add(both(hull([(0.28, 0.0, 1.66), (0.42, 0.0, 1.66), (0.42, 0.14, 1.52), (0.42, 0.17, 1.3), (0.28, 0.26, 1.3), (0.26, 0.24, 1.6), (0.4, 0.1, 1.17), (0.28, 0.2, 1.15), (0.45, 0.19, 1.42), (0.44, 0.12, 1.6)], "bark", 0.02).set(lift=0.1)), bone=None)
    for p in m.parts[-2:]:
        # Only the frame round the light, not over it.
        p.warp(lambda x, y, z: (x, y + (0.075 if y > 0 else -0.075 if y < 0 else 0), z)).on("body")
    m.add(hull([(0.26, 0.26, 1.6), (0.5, 0.12, 1.6), (0.24, 0.25, 1.74), (0.46, 0.1, 1.7), (0.52, 0.0, 1.62), (0.48, 0.0, 1.73)], "bark", 0.02, both=True).set(lift=0.14), bone="body")
    # The gun: a hollow log as thick as a leg, bound with moss.
    log = lathe([(0.12, 0.2), (0.2, 0.27), (0.75, 0.25), (1.12, 0.23), (1.3, 0.3), (1.44, 0.36), (1.46, 0.31), (1.36, 0.22), (1.1, 0.16), (1.1, 0)], 12, "bark", smooth=40)
    log.warp(lambda x, y, z: (x, y * (1 + 0.05 * math.cos(6 * math.atan2(z, y))), z * (1 + 0.05 * math.cos(6 * math.atan2(z, y)))))
    log.paint = lambda p, n: ("mane", 0.1) if p[0] > 1.05 and math.hypot(p[1], p[2]) < 0.24 else (("bark", 0.16) if p[0] > 1.4 else "bark")
    m.add(log.move(0, 0, 0.99), bone="barrel")
    m.add(lathe([(1.4, 0.352), (1.47, 0.352), (1.49, 0.33), (1.47, 0.3), (1.4, 0.3)], 12).move(0, 0, 0.99).glow("#ffc04a", SAP, (1.45, 0, 1.4), 0.6), bone="barrel")
    m.add(lathe([(1.12, 0.17), (1.3, 0.21), (1.36, 0.0)], 10).move(0, 0, 0.99).glow(HOT, "#ff9418", (1.36, 0, 0.99), 0.24), bone="glow")
    for x, r in ((0.42, 0.285), (0.68, 0.275), (0.94, 0.262)):
        band = lathe([(-0.07, r * 0.9), (-0.05, r * 1.03), (0.05, r * 1.03), (0.07, r * 0.9)], 12, "moss")
        m.add(band.move(x, 0, 0.99), bone="barrel")
        for k in range(5):
            a = math.radians(rnd.uniform(-20, 200))
            m.add(tuft((x, math.cos(a) * r, 0.99 + math.sin(a) * r), (rnd.uniform(-0.6, 0.6), math.cos(a), math.sin(a) - 0.5), 0.17, 0.12, "moss", 40, (0, math.cos(a), math.sin(a))), bone="barrel")
    m.add(rock((0.18, 0, 0.99), (0.24, 0.32, 0.31), 5, "bark_dark", 0.03), bone="gun")
    for d in ((0.5, 0.25, 0.2), (0.8, -0.24, 0.14)):   # snapped twigs
        a = Vector((d[0], d[1] * 0.9, 0.99 + d[2]))
        m.add(tube([a, a + Vector((0.05, d[1] * 0.5, 0.1)), a + Vector((0.12, d[1] * 0.7, 0.2))], [0.05, 0.04, 0.03], 5, "bark"), bone="barrel")
    # Crown: three masses of leaf leaning back, ivy down the flanks, flowers.
    m.add(dome((-0.3, 0, 1.78), (0.52, 0.5, 0.36), 26, 0.38, ("leaf", "leaf_dark", "leaf")), bone="crown")
    m.add(both(*dome((-0.42, 0.44, 1.58), (0.36, 0.3, 0.26), 12, 0.32, ("leaf_dark", "leaf"), seed=6)), bone="crown")
    m.add(dome((-0.72, 0, 1.52), (0.33, 0.36, 0.27), 13, 0.33, ("leaf_dark", "leaf"), seed=9), bone="crown")
    for at, d, r in (((-0.12, 0.26, 2.1), (0.35, 0.5, 1), 0.25), ((-0.2, -0.28, 2.1), (0.2, -0.55, 1), 0.27), ((-0.66, 0.02, 1.98), (-0.4, 0, 1), 0.29), ((-0.4, 0.68, 1.75), (-0.1, 0.9, 0.8), 0.22), ((-0.4, -0.68, 1.75), (-0.1, -0.9, 0.8), 0.22)):
        m.add(flower(at, d, r), bone="crown")
    m.info["stride"] = 1.3

    def idle(t):
        b = wave(t)
        return {"body": dict(p=(0, 0, -0.012 * (1 + b))), "crown": (1.5 * wave(t, 1, 0.3), 2 * wave(t, 1, -0.15), 0), "gun": (0, 1.6 * wave(t, 1, -0.1), 0), "glow": dict(s=1 + 0.05 * wave(t, 2)),
                **{f"leg.{s}": (0, -0.8 * (1 + b), 0) for s in "LR"}, **{f"shin.{s}": (0, 1.2 * (1 + b), 0) for s in "LR"}}

    def walk(t):
        d = {"body": dict(p=(0, 0.05 * wave(t, 1, 0.0), 0.05 * wave(t, 2, 0.1) - 0.03), r=(-5 * wave(t, 1, 0.0), 3, 4 * wave(t, 1, 0.25))), "crown": (4 * wave(t, 1, -0.1), 4 * wave(t, 2, -0.1), 0), "gun": (0, -2 + 2.5 * wave(t, 2, -0.1), 0)}
        for s, ph in (("L", 0.0), ("R", 0.5)):
            a, k = step(t, ph, 27, 40, 0.56)
            d[f"leg.{s}"], d[f"shin.{s}"], d[f"foot.{s}"] = (0, a, 0), (0, k, 0), (0, -a - k * 0.8, 0)
        return d

    def attack(t):
        k = curve(t, (0, 0), (0.05, 1), (0.45, 0))
        r = curve(t, (0, 0), (0.09, 1), (0.35, -0.2), (0.55, 0))
        load = curve(t, (0, 1.5), (0.08, 0.35), (0.6, 0.6), (1, 1))
        return {"body": dict(p=(-0.1 * r, 0, -0.03 * r), r=(0, -9 * r, 0)), "barrel": dict(p=(-0.24 * k, 0, 0), s=(1, 1 + 0.08 * k, 1 + 0.08 * k)), "gun": (0, -5 * r, 0), "crown": (0, -10 * r + 5 * curve(t, (0.1, 0), (0.3, 1), (0.6, 0)), 0), "glow": dict(s=(1, load, load))}

    def death(t):
        k = curve(t, (0, 0), (0.2, 0.08), (0.65, 1), (0.76, 0.95), (1, 1))
        return {"body": dict(p=(0.25 * k, 0, -0.36 * k), r=(0, 40 * k, 0)), "gun": (0, -22 * k, 14 * k), "crown": dict(r=(0, 26 * k, 0), p=(0.12 * k, 0, 0)), "glow": dict(s=1 - 0.95 * k),
                "leg.L": (24 * k, 34 * k, 0), "leg.R": (-24 * k, 26 * k, 0), "shin.L": (0, 34 * k, 0), "shin.R": (0, 42 * k, 0), "foot.L": (0, -60 * k, 0), "foot.R": (0, -60 * k, 0)}
    m.clip("idle", 3.0, idle, True)
    m.clip("walk", 0.7, walk, True)
    m.clip("attack", 1.04, attack, hit=0.0)
    m.clip("death", 1.2, death)
    m.build()


def dew_lens():
    m = Model("dew_lens", "plants", ground=False)
    H = 0.84
    m.bone("body", (0, 0, H))
    m.bone("dew", (0, 0, H), "body")
    m.bone("claw.L", (0.24, 0.5, H), "body")
    m.bone("spark", (0.98, 0, H - 0.02), "body")
    m.bone("tip", (1.02, 0, H - 0.02), "body")
    m.bone("tail", (-0.55, 0, H + 0.02), "body")
    m.bone("curl", (-0.95, 0, H + 0.22), "tail")
    m.bone("fin.L", (-0.25, 0.5, H + 0.05), "body")
    for i, (x, y) in enumerate(((0.18, 0.2), (-0.2, 0.0), (0.12, -0.22))):
        m.bone(f"root{i}", (x, y, H - 0.42), "body")

    # The drop of dew: painted as water is, dark at the rim, a light within, one glint.
    n, k = 22, 13
    drop = lathe([(-0.47 * math.cos(math.pi * i / k), 0.47 * math.sin(math.pi * i / k)) for i in range(k + 1)], n, axis="z")
    deep, mid, pale, foam, heart = lin("#0f5a94"), lin("#1f9fd6"), lin("#62dcf2"), lin("#ffffff"), lin("#fff3b0")

    def water(p):
        d = Vector(p) - Vector((0, 0, H))
        d.normalize()
        see = d.dot(Vector((0.1, -0.45, 0.88)).normalized())     # toward the game's camera
        glint = d.dot(Vector((-0.5, 0.05, 0.86)).normalized())
        ember = d.dot(Vector((0.42, -0.42, 0.8)).normalized())
        c = deep + (mid - deep) * min(1, max(0, see * 1.2 + 0.25))
        c = c + (pale - c) * max(0, min(1, (ember - 0.55) * 1.7))
        c = c + (heart - c) * max(0, min(1, (ember - 0.9) * 14))
        return c + (foam - c) * max(0, min(1, (glint - 0.92) * 25))
    m.add(drop.move(0, 0, H).set(mat="glow", flat_glow=water), bone="dew")
    # Its setting: a hoop of grown wood, thick behind, open in front, thorned.
    def hoop(a, r, lift=0.0):
        a = math.radians(a)
        return (math.cos(a) * r, math.sin(a) * r, H + lift)
    path = [hoop(a, 0.6, 0.05 * math.sin(math.radians(a * 3))) for a in range(45, 316, 27)]
    m.add(tube(path, [0.1, 0.12, 0.13, 0.15, 0.17, 0.18, 0.17, 0.15, 0.13, 0.12, 0.1][:len(path)], 8, "bark", ridge=(3, 0.12), twist=24, smooth=45), bone="body")
    over = [(-0.62, 0.0, H + 0.02), (-0.5, 0.05, H + 0.36), (-0.2, 0.08, H + 0.55), (0.1, 0.06, H + 0.56), (0.34, 0.02, H + 0.44)]
    m.add(tube(over, [0.11, 0.09, 0.07, 0.05, 0], 7, "bark", ridge=(3, 0.1), twist=20), bone="body")
    under = [(-0.6, 0.0, H - 0.02), (-0.46, 0, H - 0.4), (-0.1, 0, H - 0.56), (0.25, 0, H - 0.5), (0.46, 0, H - 0.3)]
    m.add(tube(under, [0.11, 0.1, 0.09, 0.07, 0], 7, "bark_dark", ridge=(3, 0.1), twist=20), bone="body")
    # Claws that reach forward and hold the beam between their tips.
    claw = tube([(0.16, 0.6, H), (0.5, 0.68, H), (0.82, 0.6, H - 0.01), (1.04, 0.4, H - 0.03), (1.12, 0.19, H - 0.04)], [0.13, 0.14, 0.11, 0.07, 0.035], 8, "bark", ridge=(3, 0.1), twist=20, smooth=45).on("claw.L")
    m.add(both(claw, tube([(1.09, 0.27, H - 0.035), (1.125, 0.17, H - 0.04), (1.12, 0.05, H - 0.04)], [0.055, 0.05, 0], 6).glow(HOT, SAP, (1.12, 0.05, H), 0.16).on("claw.L"),
               tube([(0.6, 0.67, H + 0.05), (0.66, 0.8, H + 0.13), (0.8, 0.88, H + 0.16)], [0.06, 0.045, 0], 5, "bone").on("claw.L"),
               tube([(0.84, 0.55, H + 0.04), (0.98, 0.62, H + 0.12), (1.12, 0.6, H + 0.14)], [0.05, 0.035, 0], 5, "bone").on("claw.L"),
               tube([(0.3, 0.64, H + 0.06), (0.28, 0.78, H + 0.17), (0.18, 0.88, H + 0.22)], [0.055, 0.04, 0], 5, "bone").on("claw.L")))
    m.add(lathe([(-0.1, 0), (-0.05, 0.08), (0.05, 0.08), (0.12, 0)], 6).move(0.98, 0, H - 0.02).glow("#ffffff", "#5fe0f5", (0.98, 0, H), 0.12), bone="spark")
    # Leaves as fins, the uppermost pair in the team's colour.
    for a, l, w, r, z, d in ((128, 0.62, 0.36, "leaf", 0.02, 22), (156, 0.56, 0.32, "leaf_dark", 0.06, 30), (100, 0.44, 0.28, "leaf_dark", 0.0, 28)):
        x, y, q = hoop(a, 0.6, 0.1 + z)
        c, s = math.cos(math.radians(a + 14)), math.sin(math.radians(a + 14))
        m.add(both(tuft((x, y, q), (c, s, 0.22), l, w, r, d, (0, 0, 1), 0.035, 0.75).on("fin.L")))
    for a, l in ((140, 0.52), (112, 0.4)):
        x, y, q = hoop(a, 0.56, 0.17)
        c, s = math.cos(math.radians(a + 10)), math.sin(math.radians(a + 10))
        m.add(both(tuft((x, y, q), (c, s, 0.4), l, 0.33, "white", 34, (0, 0, 1), 0.04, 0.7).team().on("fin.L")))
    # A fern's tail, rolled up at the end.
    stem = [(-0.55, 0, H), (-0.75, 0, H + 0.02), (-0.95, 0, H + 0.12)]
    m.add(tube(stem, [0.13, 0.12, 0.11], 8, "leaf"), bone="tail")
    roll = [(-0.9, 0, H + 0.1)] + [(-1.1 + 0.33 * (1 - i / 14) * math.sin(math.radians(35 - 46 * i)), 0.012 * i, H + 0.42 - 0.33 * (1 - i / 14) * math.cos(math.radians(35 - 46 * i))) for i in range(12)]
    m.add(tube(roll, [0.115 - 0.006 * i for i in range(13)], 7, "leaf", smooth=60).set(lift=0.06), bone="curl")
    for i in range(1, 7):
        a = math.radians(35 - 46 * i)
        d = Vector((math.sin(a), 0, -math.cos(a)))
        at = Vector((-1.1, 0, H + 0.42)) + d * 0.36 * (1 - i / 14)
        m.add(both(tuft(at, d + Vector((0, 0.8, 0)), 0.2, 0.11, "leaf", 30, d)), bone="curl")
    # Roots that trail below.
    for i, (x, y) in enumerate(((0.18, 0.2), (-0.2, 0.0), (0.12, -0.22))):
        l = (0.34, 0.37, 0.3)[i]
        m.add(tube([(x, y, H - 0.38), (x - 0.03, y * 1.2, H - 0.42 - l * 0.45), (x - 0.12, y * 1.1, H - 0.42 - l)], [0.075, 0.05, 0.02], 6, "bark_dark"), bone=f"root{i}")
        m.add(gem_of((x - 0.13, y * 1.1, H - 0.42 - l), 0.045), bone=f"root{i}")
    m.info["air"] = True

    def sway(t, back=0.0):
        return {f"root{i}": (6 * wave(t, 1, 0.3 * i), back + 7 * wave(t, 1, 0.2 * i), 0) for i in range(3)}

    def idle(t):
        return {**sway(t), "body": dict(p=(0, 0, 0.04 * wave(t)), r=(1.5 * wave(t, 1, 0.3), 1.5 * wave(t, 1, 0.1), 0)), "claw.L": (0, 0, 3 * wave(t, 1, 0.2)), "claw.R": (0, 0, -3 * wave(t, 1, 0.2)), "dew": dict(s=1 + 0.012 * wave(t, 2)),
                "spark": dict(s=0.35 + 0.15 * wave(t, 3)), "tail": (0, 4 * wave(t, 1, -0.1), 0), "curl": (0, 7 * wave(t, 1, -0.25), 0), "fin.L": (6 * wave(t, 1, -0.1), 0, 0), "fin.R": (-6 * wave(t, 1, -0.1), 0, 0)}

    def walk(t):
        return {**sway(t, 32), "body": dict(p=(0, 0, 0.03 * wave(t)), r=(2.5 * wave(t, 1, 0.25), 8, 0)), "claw.L": (0, 0, -4), "claw.R": (0, 0, 4), "spark": dict(s=0.3), "tail": (0, -8 + 4 * wave(t), 5 * wave(t, 1, 0.1)), "curl": (0, 6 * wave(t, 1, -0.2), 0),
                "fin.L": (-10 + 9 * wave(t, 2), 0, 8), "fin.R": (10 - 9 * wave(t, 2), 0, -8)}

    def attack(t):   # one length of a beam that goes on: it loops
        w = wave(t, 2)
        return {**sway(t, 8), "body": (0, -2 + 0.8 * w, 0), "claw.L": (0, 0, 7 + 1.5 * w), "claw.R": (0, 0, -7 - 1.5 * w), "spark": dict(s=1.7 + 0.35 * wave(t, 3)), "dew": dict(s=1.03 + 0.025 * w), "curl": (0, 5 * w, 0), "fin.L": (9 + 3 * w, 0, 0), "fin.R": (-9 - 3 * w, 0, 0)}

    def death(t):
        k = t * t
        burst = curve(t, (0, 1), (0.25, 1.2), (0.35, 0.02))
        return {"root": dict(p=(0, 0, -0.35 * k), r=(26 * k, -20 * k, 40 * k)), "dew": dict(s=burst), "spark": dict(s=0.01), "claw.L": dict(r=(0, 30 * k, 50 * k), p=(0.2 * k, 0.4 * k, 0)), "claw.R": dict(r=(0, 40 * k, -60 * k), p=(0.2 * k, -0.4 * k, 0)),
                "tail": (0, -40 * k, 0), "curl": (0, -50 * k, 0), "fin.L": (-50 * k, 0, 0), "fin.R": (50 * k, 0, 0)}
    m.clip("idle", 3.0, idle, True)
    m.clip("walk", 1.4, walk, True)
    m.clip("attack", 0.72, attack, True, hit=0.0)
    m.clip("death", 1.0, death)
    m.build()


def bloomwood():
    m = Model("bloomwood", "plants")
    m.bone("trunk", (0, 0, 0))
    m.bone("heart", (0, -0.85, 1.32), "trunk")
    m.bone("crown", (0, 0, 2.5), "trunk")
    m.bone("side0", (-1.0, 0.25, 2.1), "trunk")
    m.bone("side1", (1.0, 0.25, 2.1), "trunk")
    rnd = random.Random(2)
    # Eight roots that hold the whole plot.
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        c, q = math.cos(a), math.sin(a)
        r = 2.42 if i % 2 else 2.3
        b = rnd.uniform(-0.25, 0.25)
        t = [(0.5 * c, 0.5 * q, 1.15), (0.95 * c - b * q * 0.5, 0.95 * q + b * c * 0.5, 0.75), (1.5 * c - b * q, 1.5 * q + b * c, 0.42), (2.0 * c - b * q * 0.7, 2.0 * q + b * c * 0.7, 0.2), (r * c, r * q, 0.03)]
        m.add(tube(t, [0.42, 0.38, 0.28, 0.18, 0.05], 8, "bark_pale", ridge=(4, 0.08), twist=12, smooth=45), bone="trunk")
        if i % 2:
            s = Vector((-q, c, 0))
            p = Vector(t[2])
            m.add(tube([p, p + Vector((c * 0.25, q * 0.25, -0.1)) + s * 0.35, p + Vector((c * 0.45, q * 0.45, -0.38)) + s * 0.6], [0.17, 0.13, 0.03], 6, "bark_pale").set(lift=-0.05), bone="trunk")
        m.add(tuft((1.35 * c, 1.35 * q, 0.62), (c, q, 0.1), 0.5, 0.34, "moss", 50, (0, 0, 1), 0.05, 0.6), bone="trunk")
    # Trunk, fluted, twisting; the heart in a hollow in front.
    m.add(tube([(0, 0, 0.0), (0, 0, 0.6), (0, 0.02, 1.2), (0.03, 0.05, 1.8), (0, 0.05, 2.4), (0, 0.05, 2.7)], [1.05, 0.95, 0.82, 0.68, 0.72, 0.85], 18, "bark_pale", ridge=(6, 0.08), twist=9, smooth=40), bone="trunk")
    frame = [(0, -0.62), (0.38, -0.2), (0.46, 0.2), (0.24, 0.46), (0, 0.32), (-0.24, 0.46), (-0.46, 0.2), (-0.38, -0.2)]
    m.add(slab([(x * 1.35, z * 1.3) for x, z in frame], 0.42, "bark_pale", 0.06, rim=0.86).move(0, -0.78, 1.32).set(lift=0.12), bone="trunk")
    m.add(slab([(x * 1.08, z * 1.06) for x, z in frame], 0.47, "bark_dark", 0).move(0, -0.785, 1.32).set(lift=-0.1), bone="trunk")
    m.add(slab([(x * 0.86, z * 0.86) for x, z in frame], 0.56, bevel=0, rim=0.7).move(0, -0.79, 1.32).glow(HOT, "#ff9a1c", (0, -1.07, 1.36), 0.42), bone="heart")
    for s in (1, -1):
        m.add(tube([(0.3 * s, 0.1, 1.9), (0.8 * s, 0.2, 2.15), (1.15 * s, 0.25, 2.45)], [0.32, 0.25, 0.2], 8, "bark_pale", ridge=(3, 0.08)), bone="trunk")
        # Lamps of sap on twigs.
        m.add(tube([(0.62 * s, -0.5, 1.75), (1.0 * s, -0.95, 1.9), (1.2 * s, -1.2, 1.75)], [0.12, 0.08, 0.04], 6, "bark_pale"), bone="trunk")
        m.add(lathe([(-0.24, 0), (-0.12, 0.13), (0.05, 0.14), (0.16, 0)], 7, axis="z").move(1.21 * s, -1.21, 1.6).glow(HOT, SAP, (1.21 * s, -1.21, 1.5), 0.24), bone="trunk")
    # Crowns lean back from the trunk, so that its heart is seen from above; pale, so that the team's blooms on them show.
    m.add(tube([(0, 0.1, 2.3), (0, 0.45, 2.65), (0, 0.75, 2.9)], [0.6, 0.45, 0.4], 10, "bark_pale", ridge=(4, 0.08)), bone="trunk")
    m.add(dome((0, 0.85, 3.0), (1.3, 1.08, 0.78), 38, 0.78, ("ivory", "ivory", "leaf_dark"), low=-0.12, droop=35, seed=4, spread=0.6), bone="crown")
    for s, b in ((-1, "side0"), (1, "side1")):
        m.add(dome((1.5 * s, 0.3, 2.45), (0.68, 0.7, 0.48), 20, 0.52, ("ivory", "leaf_dark", "ivory"), seed=8 + s), bone=b)
        m.add(dome((0.95 * s, 1.55, 2.3), (0.72, 0.6, 0.45), 16, 0.54, ("leaf_dark", "ivory"), seed=11 + s), bone=b)
        m.add(bloom((1.52 * s, 0.05, 2.86), (0.35 * s, -0.55, 1), 0.68), bone=b)
        m.add(bloom((1.3 * s, 1.75, 2.62), (0.5 * s, 0.2, 1), 0.46), bone=b)
        for x, y, z in ((0.55, -0.12, 2.42), (0.95, -0.3, 2.2)):
            m.add(tuft((x * s, y, z), (0.2 * s, -1, -0.35), 0.62, 0.36, "leaf", 45, (0, 0, 1), 0.05, 0.6), bone="trunk")
    m.add(bloom((0, 0.42, 3.66), (0, -0.55, 1), 1.02), bone="crown")

    def idle(t):
        return {"crown": dict(r=(1.2 * wave(t), 1.2 * wave(t, 1, 0.25), 0), s=(1, 1, 1 + 0.012 * wave(t, 2))), "side0": (2 * wave(t, 1, -0.1), 2 * wave(t, 1, 0.2), 0), "side1": (2 * wave(t, 1, 0.4), 2 * wave(t, 1, 0.1), 0), "heart": dict(s=1 + 0.05 * max(0, wave(t, 4)))}

    def death(t):
        k = curve(t, (0, 0), (1, 1)) ** 1.4
        return {"trunk": dict(p=(0, 0, -0.5 * k), r=(5 * k, 4 * k, 0), s=(1, 1, 1 - 0.45 * k)), "crown": dict(p=(0.5 * k, -0.4 * k, -1.3 * k), r=(20 * k, 22 * k, 0), s=(1.05, 1.05, 1.0)), "heart": dict(s=1 - 0.95 * k),
                "side0": dict(r=(0, -50 * k, 0), p=(0, 0, -0.5 * k)), "side1": dict(r=(0, 50 * k, 0), p=(0, 0, -0.5 * k))}
    m.clip("idle", 5, idle, True)
    m.clip("death", 1.8, death)
    m.build()
