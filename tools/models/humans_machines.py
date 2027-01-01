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


ramp("red", "#5a1220 #942230 #cc3a38 #ee6a52 #ffb89a")
