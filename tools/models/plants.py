"""Plants: bark plates and bent roots, leaves and petals laid in layers, one light of sap or dew. Nothing straight, no face."""
import math

from kit import *

SAP, HOT = "#ffa51e", "#fffbd0"
DEW, FOAM = "#2ab4e8", "#eaffff"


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
