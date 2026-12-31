"""Humans' machines on the ground: wheels, walkers, traps and guns."""
import math

from humans_units import FIRE, HOT, LILAC, VIOLET, block, plume, rod
from humans import CYAN, WHITE, gem, ring
from kit import *


def wheel(at, r, w, bone, spokes=4, tyre="mech_dark", hub="gold", light=None, studs=0):
    """A spoked wheel lying in the direction of travel; w is its breadth. The outer face is at +y."""
    x, y, z = at
    out = [lathe([(-w / 2, r * 0.72), (-w / 2, r * 0.92), (-w * 0.3, r), (w * 0.3, r), (w / 2, r * 0.92), (w / 2, r * 0.72), (w * 0.2, r * 0.66), (w * 0.2, 0)], 14, tyre, axis="y", smooth=40)]
    for i in range(spokes // 2):
        out.append(box(r * 1.44, w * 0.3, r * 0.17, "mech_pale", 0).move(0, w * 0.32, -r * 0.085).rot("y", 180 * i / (spokes // 2) + 45))
    out.append(lathe([(w * 0.2, r * 0.3), (w * 0.5, r * 0.28), (w * 0.62, r * 0.16), (w * 0.62, 0)], 8, hub, axis="y"))
    if light:
        out.append(lathe([(w * 0.2, r * 0.44), (w * 0.44, r * 0.42), (w * 0.44, 0)], 10, axis="y").glow(light))
    for i in range(studs):
        a = 2 * math.pi * i / studs
        out.append(box(r * 0.16, w * 0.9, r * 0.12, "mech", 0).move(0, 0, r * 0.95).rot("y", math.degrees(a)))
    return [p.move(x, y, z).on(bone) for p in out]


def buggy():
    m = Model("buggy", "humans")
    r1, r2 = 0.25, 0.31
    m.bone("hull", (0, 0, 0.34))
    m.bone("rider", (-0.18, 0, 0.5), "hull")
    m.bone("gun", (0.28, 0, 0.66), "hull")
    m.bone("tip", (0.86, 0, 0.68), "gun")
    m.bone("axleF", (0.47, 0, r1))
    m.bone("axleB", (-0.44, 0, r2))
    m.bone("flame", (-0.72, 0, 0.5), "hull")
    m.add(both(*wheel((0.47, 0.4, r1), r1, 0.15, "axleF", studs=10), *wheel((-0.44, 0.43, r2), r2, 0.19, "axleB", studs=12)))
    m.add(rod((0.47, -0.36, r1), (0.47, 0.36, r1), 0.045, None, "mech_dark", 6), bone="axleF")
    m.add(rod((-0.44, -0.36, r2), (-0.44, 0.36, r2), 0.055, None, "mech_dark", 6), bone="axleB")
    # A chariot: long low prow, high sides behind.
    m.add(hull([(0.86, 0.06, 0.32), (0.84, 0.07, 0.4), (0.3, 0.2, 0.22), (0.3, 0.22, 0.52), (-0.62, 0.22, 0.24), (-0.66, 0.25, 0.56), (-0.1, 0.25, 0.54)], "mech", 0.025, both=True), bone="hull")
    m.add(hull([(0.78, 0.045, 0.41), (0.32, 0.15, 0.525), (0.78, 0.035, 0.445), (0.3, 0.12, 0.565), (0.14, 0.15, 0.555), (0.14, 0.11, 0.59)], bevel=0.012, both=True).team(), bone="hull")
    m.add(both(hull([(0.0, 0.2, 0.5), (-0.6, 0.2, 0.52), (0.0, 0.27, 0.5), (-0.6, 0.29, 0.52), (-0.08, 0.22, 0.66), (-0.72, 0.23, 0.8), (-0.08, 0.27, 0.65), (-0.72, 0.28, 0.79)], "mech_pale", 0.018),
               tube([(0.0, 0.25, 0.665), (-0.4, 0.26, 0.74), (-0.74, 0.265, 0.82)], [0.025] * 3, 5, "gold"), block((0.12, 0.245, 0.43), (0.9, 0.03, 0.045), "gold", 0.008)), bone="hull")
    m.add(both(lathe([(-0.12, 0.05), (0.06, 0.07), (0.06, 0.05), (0.02, 0)][::-1], 7, "mech_dark").scale(-1, 1, 1).move(-0.68, 0.11, 0.46)), bone="hull")
    m.add(both(plume((-0.7, 0.11, 0.46), (-1, 0, 0.1), 0.28, 0.055)), bone="flame")
    # Its driver: a brass bullet of a helmet and little else.
    m.add(hull([(0.0, 0.12, 0.5), (-0.24, 0.13, 0.5), (0.02, 0.15, 0.74), (-0.24, 0.15, 0.76), (-0.05, 0.07, 0.82), (-0.18, 0.08, 0.82)], "leather", 0.025, both=True), bone="rider")
    m.add(both(tube([(-0.08, 0.17, 0.74), (0.04, 0.23, 0.63), (0.2, 0.12, 0.64)], [0.065, 0.06, 0.045], 6, "leather")), bone="rider")
    m.add(hull([(0.07, 0.06, 0.8), (0.1, 0.07, 0.94), (0.0, 0.14, 0.82), (0.0, 0.14, 0.98), (-0.2, 0.12, 0.8), (-0.21, 0.12, 0.98), (-0.02, 0.07, 1.13), (-0.17, 0.06, 1.12)], "brass", 0.02, both=True), bone="rider")
    m.add(hull([(0.085, 0.06, 0.915), (0.115, 0.0, 0.915), (0.09, 0.06, 0.965), (0.118, 0.0, 0.965), (0.0, 0.147, 0.92), (0.0, 0.147, 0.955)], bevel=0, both=True).glow(HOT, FIRE, (0.11, 0, 0.94), 0.16), bone="rider")
    m.add(hull([(0.08, 0.016, 1.0), (-0.05, 0.016, 1.12), (-0.24, 0.016, 1.0), (-0.05, 0.016, 1.2), (-0.28, 0.016, 1.1)], bevel=0.008, both=True).team(), bone="rider")
    # The burner over the prow.
    m.add(lathe([(-0.14, 0.05), (-0.12, 0.09), (0.18, 0.08), (0.18, 0.055), (0.42, 0.055), (0.46, 0.09), (0.58, 0.1), (0.58, 0.07), (0.48, 0)], 8, "mech_dark", turn=0.5).move(0.28, 0, 0.68), ring((0.52, 0, 0.68), 0.09, 0.06, 8), bone="gun")
    m.add(lathe([(-0.05, 0.095), (0.05, 0.095)], 8).move(0.38, 0, 0.68).glow(FIRE), block((0.26, 0, 0.6), (0.12, 0.1, 0.12), "mech", 0.015), bone="gun")
    m.info["stride"] = round(2 * math.pi * 0.28, 3)

    def jet(t, k):
        return {"flame": dict(s=(k * (1 + 0.15 * wave(t, 5)), 1, 1))}

    def walk(t):
        return {"axleF": (0, 360 * t, 0), "axleB": (0, 360 * t, 0), "hull": dict(p=(0, 0, 0.014 * wave(t, 2)), r=(1.2 * wave(t), -1.5 + 1.2 * wave(t, 2, 0.2), 0)), "rider": (0, 9 + 2 * wave(t, 2), 0), **jet(t, 1.4)}

    def attack(t):
        k = curve(t, (0, 0), (0.06, 1), (0.3, 0.8), (0.5, 0))
        return {"gun": dict(r=(0, -2 * k, 0), p=(-0.05 * k, 0, 0)), "hull": dict(r=(0, -2.5 * k, 0), p=(-0.03 * k, 0, 0)), "rider": (0, -6 * k, 0), **jet(t, 0.5)}

    def death(t):
        k = curve(t, (0, 0), (0.55, 1), (0.7, 0.94), (1, 1))
        u = curve(t, (0, 0), (0.25, 0.3), (0.55, 0))
        return {"root": dict(r=(96 * k, 0, 24 * k), p=(0.15 * k, -0.2 * k, 0.32 * k + u)), "axleF": dict(p=(0.5 * k, 0, 0), r=(0, 200 * t, 0)), "rider": dict(p=(0.1 * k, 0, 0.35 * k), r=(20 * k, 50 * k, 0)), "flame": dict(s=0.01)}
    m.clip("idle", 1.6, lambda t: {"hull": dict(p=(0, 0, 0.005 * wave(t, 4))), "rider": (0, 0, 7 * wave(t, 1)), "gun": (0, 0, 3 * wave(t, 1, 0.1)), **jet(t, 0.5)}, True)
    m.clip("walk", 0.4, walk, True)
    m.clip("attack", 1.0, attack, hit=0.0)
    m.clip("death", 1.0, death)
    m.build()


def rover():
    m = Model("rover", "humans")
    r = 0.24
    m.bone("hull", (0, 0, 0.45))
    m.bone("turret", (-0.18, 0, 0.78), "hull")
    m.bone("barrel", (0.15, 0, 0.92), "turret")
    m.bone("tip", (1.12, 0, 0.92), "barrel")
    m.bone("flag", (-0.42, 0, 1.0), "turret")
    xs = (-0.6, -0.02, 0.6)
    for i, x in enumerate(xs):
        m.bone(f"axle{i}", (x, 0, r))
        m.add(both(*wheel((x, 0.5, r), r, 0.2, f"axle{i}", light=CYAN, studs=12)))
    # Rocker arms, each wheel on its own.
    for i, x in enumerate(xs):
        m.add(both(hull([(x - 0.06, 0.32, r - 0.05), (x + 0.06, 0.32, r - 0.05), (x - 0.06, 0.4, r + 0.06), (x + 0.06, 0.4, r + 0.06), (x * 0.65 - 0.06, 0.3, 0.6), (x * 0.65 + 0.06, 0.3, 0.6), (x * 0.65, 0.4, 0.58)], "mech_dark", 0.014)), bone="hull")
    # A slim hull, high in the middle, its nose cut like a chisel.
    m.add(hull([(0.86, 0.13, 0.42), (0.8, 0.15, 0.52), (0.36, 0.28, 0.36), (0.3, 0.3, 0.7), (-0.66, 0.28, 0.38), (-0.74, 0.3, 0.68), (-0.1, 0.24, 0.8), (-0.6, 0.24, 0.78)], "mech", 0.025, both=True), bone="hull")
    m.add(hull([(0.77, 0.12, 0.535), (0.33, 0.24, 0.695), (0.75, 0.09, 0.57), (0.3, 0.2, 0.735), (0.13, 0.22, 0.745), (0.13, 0.18, 0.775)], bevel=0.012, both=True).team(), bone="hull")
    m.add(both(block((-0.18, 0.31, 0.66), (0.95, 0.03, 0.05), "gold", 0.008), hull([(0.12, 0.3, 0.62), (0.28, 0.3, 0.62), (0.4, 0.34, 0.42), (0.56, 0.32, 0.42), (0.12, 0.34, 0.6), (0.28, 0.34, 0.6)], bevel=0.008).team(),
               lathe([(0, 0.06), (0.05, 0.075), (0.05, 0.05), (0, 0)], 8, "gold").scale(-1, 1, 1).move(-0.74, 0.17, 0.6), gem((-0.77, 0.17, 0.6), (0.05, 0.05, 0.05), (-1, 0, 0))), bone="hull")
    # A small turret and a long rail of light.
    m.add(hull([(0.18, 0.12, 0.8), (0.16, 0.1, 0.98), (0.0, 0.2, 0.8), (-0.3, 0.18, 0.8), (-0.42, 0.12, 0.84), (-0.02, 0.13, 1.06), (-0.34, 0.11, 1.03)], "mech_pale", 0.02, both=True), bone="turret")
    m.add(gem((0.06, 0, 1.06), (0.1, 0.08, 0.07)), both(tube([(-0.05, 0.13, 1.06), (-0.4, 0.11, 1.05), (-0.52, 0.09, 1.0)], [0.022] * 3, 4, "gold")), bone="turret")
    for q in (0.075, -0.075):
        m.add(hull([(0.12, 0.03, 0.86), (0.12, 0.03, 0.98), (1.08, 0.022, 0.88), (1.08, 0.022, 0.96), (1.14, 0.015, 0.92)], "mech_dark", 0.01, both=True).move(0, q, 0), bone="barrel")
    m.add(lathe([(0.1, 0.075), (1.04, 0.065), (1.12, 0)], 8).move(0, 0, 0.92).glow(WHITE, CYAN, (1.05, 0, 0.92), 0.8), bone="barrel")
    for x in (0.28, 0.52, 0.76, 1.0):
        m.add(ring((x, 0, 0.92), 0.135, 0.06, 8, hole=0.08), bone="barrel")
    m.add(rod((-0.42, 0, 0.98), (-0.44, 0, 1.3), 0.018, None, "gold", 4), bone="turret")
    m.add(slab([(-0.44, 1.29), (-0.62, 1.32), (-0.86, 1.24), (-0.74, 1.2), (-0.86, 1.1), (-0.62, 1.12), (-0.44, 1.08)], 0.025, bevel=0).team(), bone="flag")
    m.info["stride"] = round(2 * math.pi * r, 3)

    def walk(t):
        d = {"hull": dict(p=(0, 0, 0.012 * wave(t, 2)), r=(1.5 * wave(t), 1.2 * wave(t, 2, 0.2), 0)), "turret": (0, -1.2 * wave(t, 2, 0.2), 0), "flag": (0, 0, 16 * wave(t, 2))}
        for i in range(3):
            d[f"axle{i}"] = dict(r=(0, 360 * t, 0), p=(0, 0, 0.012 * max(0, wave(t, 1, i / 3))))
        return d

    def attack(t):
        k = curve(t, (0, 0), (0.07, 1), (0.6, 0))
        return {"barrel": dict(p=(-0.16 * k, 0, 0), r=(0, -2 * k, 0)), "hull": dict(r=(0, -2.5 * k, 0), p=(-0.03 * k, 0, 0)), "flag": (0, 0, 12 * wave(t))}

    def death(t):
        k = curve(t, (0, 0), (0.6, 1))
        u = curve(t, (0, 0), (0.25, 0.4), (0.6, 0))
        return {"hull": dict(p=(0, 0, -0.2 * k), r=(8 * k, 7 * k, 0)), "turret": dict(p=(-0.35 * k, -0.3 * k, u - 0.12 * k), r=(35 * k, -14 * k, -40 * k)), "barrel": (0, 14 * k, 0), "axle2": dict(p=(0.35 * k, 0, 0), r=(0, 140 * k, 0)),
                "axle0": dict(p=(-0.15 * k, 0, 0), r=(0, -60 * k, 0))}
    m.clip("idle", 3.0, lambda t: {"turret": (0, 0, 6 * wave(t)), "hull": dict(p=(0, 0, 0.004 * wave(t, 6))), "flag": (0, 0, 12 * wave(t, 2))}, True)
    m.clip("walk", 0.4, walk, True)
    m.clip("attack", 0.7, attack, hit=0.0)
    m.clip("death", 1.1, death)
    m.build()


def snapmine():
    m = Model("snapmine", "humans")
    Z = 0.42
    m.bone("body", (0, 0, Z))
    m.bone("jaw.L", (0, 0.16, Z - 0.06), "body")
    m.bone("rocket", (0, 0, Z), "body")
    legs = (("legF.L", 1), ("legB.L", -1))
    for n, s in legs:
        m.bone(n, (0.16 * s, 0.17, Z), "body")
        m.bone(n.replace("leg", "shin"), (0.4 * s, 0.37, Z + 0.2), n)
    # A keg of a body in wood and iron, a red eye on top.
    m.add(lathe([(-0.16, 0.12), (-0.12, 0.21), (0.04, 0.25), (0.12, 0.22), (0.12, 0.15), (0.03, 0.12)], 10, "wood", axis="z", smooth=30).bevel(0.012, 40).move(0, 0, Z), bone="body")
    m.add(ring((0, 0, Z + 0.0), 0.265, 0.06, 10, "mech_dark", "z", 0.2), ring((0, 0, Z + 0.12), 0.225, 0.05, 10, "mech_dark", "z", 0.15), bone="body")
    m.add(lathe([(-0.05, 0.14), (0.1, 0.14), (0.19, 0.09), (0.24, 0)], 8, axis="z").move(0, 0, Z).glow("#ffc8a8", "#e8261f", (-0.04, -0.03, Z + 0.24), 0.13), bone="rocket")
    m.add(lathe([(-0.12, 0.08), (0.02, 0.08)], 8, "parchment", axis="z").move(0, 0, Z), bone="rocket")
    for x in (0.27, -0.27):
        m.add(hull([(x, 0.09, Z - 0.09), (x, 0.09, Z + 0.09), (x * 0.8, 0.12, Z - 0.1), (x * 0.8, 0.12, Z + 0.1), (x * 1.12, 0.05, Z + 0.04), (x * 1.12, 0.05, Z - 0.05)], bevel=0.012, both=True).team(), bone="body")
    # Trap jaws: two half hoops of steel teeth, up at the sides while it walks.
    jaw = [tube([(0.36 * math.cos(math.radians(a)), 0.2 + 0.0 * a, Z - 0.06 + 0.36 * math.sin(math.radians(a))) for a in range(0, 181, 30)], [0.03, 0.036, 0.036, 0.036, 0.036, 0.036, 0.03], 5, "mech")]
    for a in range(18, 180, 24):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        p = np.array((0.36 * c, 0.2, Z - 0.06 + 0.36 * q))
        jaw.append(tube([p, p + np.array((-0.17 * c * 0.6, -0.11, -0.17 * q * 0.6))], [0.052, 0], 4, "mech_pale").set(lift=0.12))
    m.add(both(*[p.rot("x", -48, (0, 0.2, Z - 0.06)).on("jaw.L") for p in jaw]))
    # Four legs, knees high, brass at the joints.
    for n, s in legs:
        a, k, f = (0.16 * s, 0.17, Z), (0.4 * s, 0.37, Z + 0.2), (0.5 * s, 0.47, 0.0)
        m.add(both(hull_limb(a, k, 0.05, 0.045, "wood").on(n), lathe([(-0.05, 0.05), (-0.03, 0.075), (0.03, 0.075), (0.05, 0.05)], 7, "brass", axis="y").move(*k).on(n.replace("leg", "shin")),
                   hull_limb(k, (0.49 * s, 0.46, 0.1), 0.045, 0.036, "wood").on(n.replace("leg", "shin")), tube([(0.49 * s, 0.46, 0.13), f], [0.042, 0.004], 5, "mech_pale").on(n.replace("leg", "shin"))))
    m.info["stride"] = 0.8

    def crawl(t):
        d = {"body": dict(p=(0, 0, 0.02 * wave(t, 2)), r=(3 * wave(t), 0, 0))}
        for n, ph in (("legF.L", 0), ("legB.R", 0), ("legF.R", 0.5), ("legB.L", 0.5)):
            a, k = step(t, ph, 20, 22)
            q = 1 if n.endswith("L") else -1
            d[n] = (k * q, 0, -a * q)
            d[n.replace("leg", "shin")] = (0, a * 0.4, 0)
        return d

    def dig(k):
        """Down into the ground: legs flat, jaws open round the eye."""
        a, b = curve(k, (0, 0), (0.6, 1)), curve(k, (0.45, 0), (1, 1))
        d = {"body": dict(p=(0, 0, -0.3 * b), r=(0, 0, 45 * b))}
        for n, s in legs:
            for side, q in (("L", 1), ("R", -1)):
                d[n[:-1] + side] = (-28 * a * q, 0, 0)
                d[n.replace("leg", "shin")[:-1] + side] = (62 * a * q, -50 * a * s, 0)
        d["jaw.L"], d["jaw.R"] = (-36 * b, 0, 0), (36 * b, 0, 0)
        return d

    def launch(t):
        up = curve(t, (0, 0), (0.05, 0.1), (0.3, 1))
        on = 1.0 if t < 0.3 else 0.001 if t < 0.75 else curve(t, (0.75, 0.001), (1, 1))
        snap = curve(t, (0.02, 0), (0.1, 1), (0.8, 0))
        return mix(dig(1), {"rocket": dict(p=(0, 0, 3.0 * up if t < 0.3 else 0), s=on), "jaw.L": (80 * snap, 0, 0), "jaw.R": (-80 * snap, 0, 0), "body": dict(p=(0, 0, -0.03 * snap))})

    def death(t):
        k = curve(t, (0, 0), (0.6, 1))
        u = curve(t, (0, 0), (0.25, 0.35), (0.6, 0))
        return {"body": dict(p=(0, 0, u - 0.18 * k), r=(160 * k, 20 * k, 0)), **{f"leg{a}.{s}": (0, (40 if a == "F" else -40) * k, 0) for a in "FB" for s in "LR"}}
    m.clip("idle", 2.0, lambda t: {"body": dict(p=(0, 0, 0.012 * wave(t)), r=(0, 0, 5 * wave(t, 1, 0.2))), "jaw.L": (5 * wave(t, 2), 0, 0), "jaw.R": (-5 * wave(t, 2), 0, 0)}, True)
    m.clip("walk", 0.4, crawl, True)
    m.clip("set", 1.0, dig)
    m.clip("s_idle", 2.0, lambda t: mix(dig(1), {"rocket": dict(p=(0, 0, 0.012 * wave(t)), s=1 + 0.06 * wave(t))}), True)
    m.clip("s_attack", 1.4, launch, hit=0.1)
    m.clip("death", 0.8, death)
    m.build()


def hull_limb(a, b, ra, rb, r="mech", n=6):
    """A straight strut, thicker in the middle, with cut ends."""
    a, b = np.array(a, float), np.array(b, float)
    return tube([a, a + (b - a) * 0.12, a + (b - a) * 0.55, b], [ra * 0.75, ra * 1.1, (ra + rb) * 0.55, rb], n, r, smooth=30)


def autogun():
    m = Model("autogun", "humans")
    m.bone("base", (0, 0, 0.3))
    m.bone("head", (0, 0, 0.62), "base")
    m.bone("barrel", (0.24, 0, 0.8), "head")
    m.bone("tip", (0.72, 0, 0.8), "barrel")
    # Three splayed legs on plates.
    for i, a in enumerate((60, 180, 300)):
        leg = [hull_limb((0.1, 0, 0.44), (0.42, 0, 0.3), 0.075, 0.065, "mech"), hull_limb((0.42, 0, 0.33), (0.5, 0, 0.05), 0.065, 0.05, "mech_dark"), box(0.22, 0.24, 0.07, "mech_pale", 0.016, (0.7, 0.7)).move(0.5, 0, 0),
               lathe([(-0.07, 0.05), (-0.05, 0.075), (0.05, 0.075), (0.07, 0.05)], 7, "gold", axis="y").move(0.42, 0, 0.32)]
        m.add([p.rot("z", a) for p in leg], bone="root")
    m.add(lathe([(0.3, 0.1), (0.34, 0.19), (0.48, 0.22), (0.54, 0.16), (0.62, 0.12)], 8, "cloth", axis="z", smooth=30).bevel(0.014, 40), bone="base")
    m.add(both(block((0.0, 0.21, 0.42), (0.12, 0.05, 0.16), "gold", 0.012)), bone="base")
    # The head: one block with one eye, a hood in the team's colour, a mast with a lamp.
    m.add(hull([(0.26, 0.14, 0.68), (0.28, 0.12, 0.88), (-0.24, 0.17, 0.62), (-0.32, 0.15, 0.84), (0.1, 0.18, 0.64), (-0.18, 0.12, 0.98), (0.14, 0.1, 0.96)], "mech_pale", 0.022, both=True), bone="head")
    m.add(hull([(0.16, 0.085, 0.965), (-0.2, 0.105, 0.985), (-0.35, 0.12, 0.86), (0.12, 0.06, 1.01), (-0.18, 0.075, 1.03), (-0.36, 0.09, 0.9)], bevel=0.012, both=True).team(), bone="head")
    m.add(both(gem((-0.02, 0.165, 0.8), (0.04, 0.07, 0.07), (0, 1, 0.1), HOT, "#ffae2a")), rod((-0.22, 0.09, 0.95), (-0.24, 0.09, 1.3), 0.024, 0.018, "mech", 5), bone="head")
    m.add(gem((-0.24, 0.09, 1.33), (0.045, 0.045, 0.065), (1, 0, 0), HOT, "#ffae2a"), bone="head")
    for q in (0.07, -0.07):
        m.add(lathe([(0, 0.055), (0.26, 0.05), (0.26, 0.075), (0.46, 0.08), (0.48, 0.06), (0.44, 0.035), (0.4, 0)], 8, "mech", turn=0.5).move(0.24, q * 1.1, 0.8), bone="barrel")
    m.add(block((0.4, 0, 0.8), (0.08, 0.28, 0.15), "gold", 0.012), bone="barrel")
    for p in m.parts:   # more gun than legs
        if p.bone in ("head", "barrel"):
            p.warp(lambda x, y, z: (x * 1.08, y * 1.25, 0.62 + (z - 0.62) * 1.15))

    def death(t):
        k = curve(t, (0, 0), (0.6, 1))
        u = curve(t, (0, 0), (0.25, 0.4), (0.6, 0))
        return {"base": dict(p=(0, 0, -0.16 * k), r=(0, 10 * k, 0)), "head": dict(p=(-0.28 * k, 0.24 * k, u - 0.28 * k), r=(48 * k, -20 * k, 60 * k))}
    m.clip("idle", 4.0, lambda t: {"head": (0, 0, 24 * wave(t))}, True)
    m.clip("attack", 0.56, lambda t: {"barrel": dict(p=(-0.12 * curve(t, (0, 0), (0.08, 1), (0.45, 0)), 0, 0)), "head": (0, -3 * curve(t, (0, 0), (0.1, 1), (0.5, 0)), 0)}, hit=0.0)
    m.clip("death", 1.0, death)
    m.build()


def pod():
    m = Model("pod", "humans")
    for i in range(4):
        a = math.radians(45 + 90 * i)
        m.bone(f"petal{i}", (0.3 * math.cos(a), 0.3 * math.sin(a), 0.14))
    m.bone("cap", (0, 0, 1.25))
    m.add(lathe([(0, 0.44), (0.06, 0.46), (0.16, 0.36), (0.18, 0)], 8, "mech_dark", axis="z", turn=0.5).bevel(0.02, 40), lathe([(0.16, 0.2), (0.24, 0.17), (0.3, 0)], 8, axis="z").glow(WHITE, CYAN, (0, 0, 0.3), 0.25), bone="root")
    for i in range(4):
        def q(a, r, z):
            a = math.radians(45 + 90 * i + a)
            return (r * math.cos(a), r * math.sin(a), z)
        shell = hull([q(a, r, z) for z, r in ((0.12, 0.42), (0.7, 0.42), (1.02, 0.33), (1.24, 0.2)) for a in (-43, 0, 43)] + [q(a, r - 0.09, z) for z, r in ((0.12, 0.42), (0.7, 0.42), (1.02, 0.33), (1.24, 0.2)) for a in (-43, 43)], "mech_pale", 0.02)
        band = hull([q(a, r, z) for z in (0.64, 0.73) for a in (-43, 0, 43) for r in (0.45, 0.36)], "gold", 0.01)
        sign = hull([q(a, r, z) for z, w in ((0.24, 14), (0.42, 22), (0.6, 14)) for a in (-w, w) for r in (0.445, 0.36)] + [q(0, 0.45, z) for z in (0.24, 0.42, 0.6)], bevel=0.01).team()
        slit = hull([q(a, r, z) for z in (0.82, 1.0) for a in (-5, 5) for r in (0.42 if z < 0.9 else 0.365, 0.28)], bevel=0).glow(CYAN)
        fin = hull([q(0, 0.4, 0.4), q(0, 0.42, 0.1), q(-6, 0.62, 0.0), q(6, 0.62, 0.0), q(-6, 0.4, 0.05), q(6, 0.4, 0.05), q(0, 0.6, 0.14)], "mech_dark", 0.014).set(lift=0.08)
        m.add(shell, band, sign, slit, fin, bone=f"petal{i}")
    m.add(lathe([(1.2, 0.21), (1.26, 0.2), (1.44, 0.1), (1.54, 0)], 8, "gold", axis="z", turn=0.5).bevel(0.015, 40), bone="cap")

    def opened(k):
        d = {"cap": dict(p=(-0.75 * k, 0.45 * k, -1.18 * k * k + 0.7 * math.sin(math.pi * k)), r=(0, -130 * k, 0))}
        for i in range(4):
            a = math.radians(45 + 90 * i)
            z = 82 * k
            d[f"petal{i}"] = dict(r=(0, 0, 0), p=(0, 0, 0), turn=(math.cos(a), math.sin(a), z))
        return d

    def pose(k, fall=0.0):
        d = opened(k)
        for i in range(4):
            c, q, z = d[f"petal{i}"].pop("turn")
            e = Matrix.Rotation(math.radians(z), 3, Vector((-q, c, 0))).to_euler()   # over its own outer edge
            d[f"petal{i}"]["r"] = tuple(math.degrees(x) for x in e)
            d[f"petal{i}"]["p"] = (0, 0, -0.06 * k)
        return d
    m.clip("idle", 2.0, lambda t: {"cap": dict(p=(0, 0, 0.02 + 0.02 * wave(t)))}, True)
    m.clip("open", 0.7, lambda t: pose(curve(t, (0, 0), (0.6, 1), (0.75, 0.94), (1, 1))))
    m.clip("death", 0.7, lambda t: {k: ({**v, "p": tuple(x - (0.5 * t if j == 2 else 0) for j, x in enumerate(v["p"]))}) for k, v in pose(1).items()})
    m.build()


def thunderer():
    m = Model("thunderer", "humans")
    m.bone("hips", (0, 0, 0.95))
    m.bone("chest", (0, 0, 1.12), "hips")
    m.bone("head", (0.42, 0, 1.75), "chest")
    m.bone("arm.L", (0.05, 0.72, 1.45), "chest")
    m.bone("gun.L", (0.4, 0.78, 1.12), "arm.L")
    m.bone("tip", (1.26, 0.78, 1.12), "gun.L")
    m.bone("cloth", (0.3, 0, 0.98), "hips")
    m.bone("leg.L", (0, 0.36, 0.95), "hips")
    m.bone("shin.L", (0.1, 0.42, 0.55), "leg.L")
    m.bone("foot.L", (-0.02, 0.42, 0.2), "shin.L")
    # Legs like bastions, a round shield on each knee.
    m.add(both(hull([(0.18, 0.2, 1.0), (0.18, 0.54, 0.96), (-0.2, 0.2, 1.0), (-0.2, 0.54, 0.96), (0.26, 0.26, 0.52), (0.26, 0.58, 0.52), (-0.1, 0.26, 0.5), (-0.1, 0.58, 0.5)], "mech_dark", 0.03).on("leg.L"),
               hull([(0.28, 0.24, 0.6), (0.28, 0.6, 0.6), (-0.12, 0.24, 0.58), (-0.12, 0.6, 0.58), (0.24, 0.22, 0.18), (0.24, 0.62, 0.18), (-0.26, 0.22, 0.16), (-0.26, 0.62, 0.16)], "mech", 0.03).on("shin.L"),
               lathe([(0, 0.2), (0.05, 0.19), (0.09, 0.1), (0.1, 0)], 10, "mech_pale", smooth=30).bevel(0.012, 50).move(0.27, 0.42, 0.56).on("shin.L"), ring((0.275, 0.42, 0.56), 0.215, 0.05, 10, hole=0.17).on("shin.L"),
               block((0.375, 0.42, 0.56), (0.03, 0.05, 0.17), "gold", 0.006).on("shin.L"), block((0.375, 0.42, 0.57), (0.03, 0.15, 0.05), "gold", 0.006).on("shin.L"),
               hull([(-0.34, 0.18, 0), (-0.34, 0.66, 0), (0.42, 0.2, 0), (0.42, 0.64, 0), (0.52, 0.42, 0), (-0.28, 0.23, 0.22), (-0.28, 0.61, 0.22), (0.2, 0.24, 0.26), (0.2, 0.6, 0.26), (0.46, 0.42, 0.1)], "mech", 0.03).set(lift=-0.05).on("foot.L"),
               hull([(0.4, 0.215, 0.0), (0.4, 0.625, 0.0), (0.51, 0.42, 0.0), (0.4, 0.215, 0.07), (0.4, 0.625, 0.07), (0.53, 0.42, 0.07), (0.3, 0.2, 0.07), (0.3, 0.64, 0.07)], "gold", 0.01).on("foot.L")))
    m.add(hull([(0.28, 0.24, 0.84), (0.28, 0.26, 1.1), (-0.28, 0.26, 0.84), (-0.3, 0.3, 1.1)], "mech_dark", 0.03, both=True), bone="hips")
    m.add(slab([(-0.15, 1.02), (0.15, 1.02), (0.18, 0.52), (0.05, 0.42), (0.0, 0.52), (-0.07, 0.38), (-0.18, 0.5)], 0.035, bevel=0.008).rot("z", 90).move(0.34, 0, 0).team(), bone="cloth")
    # A chest like a keep: core of violet light, shoulders over everything.
    m.add(hull([(0.42, 0.26, 1.08), (0.5, 0.3, 1.5), (0.3, 0.46, 1.08), (0.34, 0.52, 1.6), (-0.42, 0.42, 1.08), (-0.5, 0.5, 1.62), (0.3, 0.3, 1.8), (-0.44, 0.34, 1.84)], "mech", 0.04, both=True), bone="chest")
    m.add(block((0.0, 0, 1.12), (0.9, 0.96, 0.07), "gold", 0.016), bone="chest")
    for y in (-0.13, 0, 0.13):
        m.add(hull([(0.46, y - 0.04, 1.2), (0.46, y + 0.04, 1.2), (0.5, y - 0.04, 1.46), (0.5, y + 0.04, 1.46), (0.51, y, 1.2), (0.55, y, 1.46), (0.36, y, 1.3)], bevel=0).glow(LILAC, VIOLET, (0.52, y, 1.42), 0.2), bone="chest")
    for q in (1, -1):
        m.add(hull([(0.38, 0.4, 1.5), (0.34, 0.42, 1.9), (-0.42, 0.4, 1.5), (-0.42, 0.42, 1.94), (0.32, 0.92, 1.44), (0.26, 0.86, 1.72), (-0.36, 0.94, 1.44), (-0.34, 0.86, 1.74), (0.0, 0.66, 1.96)], "mech_pale", 0.04).scale(1, q, 1), bone="chest")
        m.add(hull([(0.39, 0.4, 1.44), (0.33, 0.95, 1.4), (-0.43, 0.4, 1.44), (-0.37, 0.97, 1.4), (0.4, 0.4, 1.52), (0.34, 0.95, 1.48), (-0.44, 0.4, 1.52), (-0.38, 0.97, 1.48)], "gold", 0.014).scale(1, q, 1), bone="chest")
    m.add(hull([(0.2, 0.5, 1.89), (-0.24, 0.5, 1.92), (0.16, 0.82, 1.76), (-0.2, 0.82, 1.78), (0.17, 0.52, 1.97), (-0.21, 0.52, 2.0), (0.13, 0.8, 1.83), (-0.17, 0.8, 1.86)], bevel=0.018).scale(1, -1, 1).team(), bone="chest")
    # A rack of rockets on the left shoulder.
    m.add(hull([(0.32, 0.46, 1.9), (0.32, 0.86, 1.84), (-0.28, 0.46, 1.9), (-0.28, 0.86, 1.84), (0.36, 0.46, 2.2), (0.36, 0.86, 2.18), (-0.24, 0.46, 2.2), (-0.24, 0.86, 2.18)], "mech_dark", 0.025), bone="chest")
    for i in range(6):
        y, z = 0.53 + 0.13 * (i % 3), 1.97 + 0.13 * (i // 3)
        m.add(lathe([(0, 0.052), (0.05, 0.05), (0.12, 0)], 6, "red").move(0.33, y, z), bone="chest")
    # Helm, small and low between the shoulders.
    m.add(hull([(0.74, 0.06, 1.62), (0.76, 0.08, 1.8), (0.5, 0.17, 1.6), (0.52, 0.19, 1.86), (0.28, 0.16, 1.62), (0.28, 0.17, 1.9), (0.6, 0.09, 1.98), (0.36, 0.1, 2.02)], "mech_pale", 0.022, both=True), bone="head")
    m.add(hull([(0.73, 0.1, 1.78), (0.78, 0.0, 1.78), (0.73, 0.1, 1.84), (0.78, 0.0, 1.84), (0.54, 0.2, 1.78), (0.54, 0.2, 1.83)], bevel=0, both=True).glow(LILAC, VIOLET, (0.78, 0, 1.8), 0.22), bone="head")
    m.add(hull([(0.72, 0.03, 1.88), (0.5, 0.03, 2.03), (0.24, 0.03, 1.98), (0.5, 0.02, 2.12), (0.2, 0.02, 2.1)], "gold", 0.01, both=True), bone="head")
    # Organ pipes on his back.
    m.add(hull([(-0.44, 0.36, 1.1), (-0.44, 0.38, 1.76), (-0.72, 0.32, 1.16), (-0.7, 0.34, 1.7)], "mech_dark", 0.03, both=True), bone="chest")
    for y, h in ((-0.26, 2.2), (-0.09, 2.42), (0.09, 2.42), (0.26, 2.2)):
        m.add(lathe([(1.5, 0.075), (h - 0.1, 0.075), (h - 0.1, 0.1), (h, 0.1), (h, 0.07), (h - 0.04, 0)], 8, "mech", axis="z").move(-0.6, y, 0), ring((-0.6, y, h - 0.05), 0.108, 0.04, 8, axis="z", hole=0.07),
              lathe([(h - 0.05, 0.065), (h + 0.02, 0.05), (h + 0.06, 0)], 6, axis="z").move(-0.6, y, 0).glow(LILAC, VIOLET, (-0.6, y, h + 0.05), 0.12), bone="chest")
    # Arms that are guns.
    m.add(both(hull([(0.18, 0.66, 1.5), (0.18, 0.9, 1.46), (-0.14, 0.66, 1.5), (-0.14, 0.9, 1.46), (0.34, 0.68, 1.16), (0.34, 0.9, 1.16), (0.0, 0.68, 1.06), (0.0, 0.9, 1.06)], "mech_dark", 0.025).on("arm.L"),
               hull([(-0.22, 0.6, 0.98), (-0.22, 0.96, 0.98), (-0.2, 0.62, 1.28), (-0.2, 0.94, 1.28), (0.62, 0.62, 0.96), (0.62, 0.94, 0.96), (0.62, 0.64, 1.26), (0.62, 0.92, 1.26), (0.2, 0.6, 1.33), (0.2, 0.96, 1.33)], "mech", 0.03).on("gun.L"),
               hull([(0.0, 0.93, 1.06), (0.0, 0.93, 1.2), (0.36, 0.93, 1.06), (0.36, 0.93, 1.2), (0.05, 0.98, 1.09), (0.05, 0.98, 1.17), (0.31, 0.98, 1.09), (0.31, 0.98, 1.17)], bevel=0).glow(LILAC, VIOLET, (0.18, 0.98, 1.13), 0.2).on("gun.L"),
               block((0.6, 0.78, 1.11), (0.08, 0.38, 0.37), "gold", 0.016).on("gun.L")))
    for y in (0.7, 0.87):
        m.add(both(lathe([(0.6, 0.075), (0.96, 0.07), (0.96, 0.1), (1.2, 0.105), (1.24, 0.085), (1.2, 0.05), (1.1, 0)], 8, "mech_dark", turn=0.5).bevel(0.01, 50).move(0, y, 1.11).on("gun.L")))
    m.info["stride"] = 1.5

    def idle(t):
        b = wave(t)
        return {"chest": (0, 0.8 * b, 0), "head": (0, 0, 9 * wave(t, 1, 0.2)), "hips": dict(p=(0, 0, -0.008 * (1 + b))), "cloth": (0, 2 * wave(t, 1, -0.2), 0), "gun.L": (0, 1.5 * wave(t, 1, -0.1), 0), "gun.R": (0, 1.5 * wave(t, 1, -0.15), 0)}

    def walk(t):
        d = {"hips": dict(p=(0, 0.06 * wave(t, 1), 0.05 * wave(t, 2, 0.1) - 0.04), r=(-4 * wave(t, 1), 3, 4 * wave(t, 1, 0.25))), "chest": (3 * wave(t, 1), 1, -7 * wave(t, 1, 0.25)), "head": (0, 0, 4 * wave(t, 1, 0.25)), "cloth": (0, 8 * wave(t, 2, -0.1), 0), "arm.L": (0, 6 * wave(t, 1, 0.25), 0), "arm.R": (0, -6 * wave(t, 1, 0.25), 0)}
        for s, ph in (("L", 0.0), ("R", 0.5)):
            a, k = step(t, ph, 25, 38, 0.56)
            d[f"leg.{s}"], d[f"shin.{s}"], d[f"foot.{s}"] = (0, a - 3, 0), (0, k, 0), (0, -a - k * 0.85, 0)
        return d

    def attack(t):
        l, r = curve(t, (0, 0), (0.05, 1), (0.35, 0)), curve(t, (0.24, 0), (0.29, 1), (0.6, 0))
        return {"gun.L": dict(p=(-0.2 * l, 0, 0), r=(0, -5 * l, 0)), "gun.R": dict(p=(-0.2 * r, 0, 0), r=(0, -5 * r, 0)), "chest": (0, -3 * (l + r), 5 * l - 5 * r), "head": (0, 2 * (l + r), 0), "hips": dict(p=(-0.03 * (l + r), 0, -0.02 * (l + r)))}

    def death(t):
        n, k = curve(t, (0, 0), (0.35, 1)), curve(t, (0.35, 0), (0.75, 1), (0.84, 0.96), (1, 1))
        return {"root": dict(r=(0, 74 * k, 0), p=(0.2 * k, 0, 0.36 * k)), "hips": dict(p=(0, 0, -0.32 * n)), "chest": (0, 14 * n, 14 * k), "head": (0, 12 * n, 0), "leg.L": (0, -62 * n + 40 * k, 0), "shin.L": (0, 92 * n - 40 * k, 0), "foot.L": (0, -30 * n, 0),
                "leg.R": (0, -46 * n + 30 * k, 0), "shin.R": (0, 84 * n - 34 * k, 0), "foot.R": (0, -38 * n, 0), "arm.L": (0, -50 * k, 24 * k), "arm.R": (0, -70 * k, -20 * k), "cloth": (0, -30 * n, 0)}
    m.clip("idle", 3.2, idle, True)
    m.clip("walk", 0.8, walk, True)
    m.clip("attack", 0.9, attack, hit=0.0, hit2=0.22)
    m.clip("death", 1.5, death)
    m.build()


ramp("red", "#5a1220 #942230 #cc3a38 #ee6a52 #ffb89a")
