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
