"""Humans: cut gunmetal plate, gold trim, one light per unit. Hard edges everywhere, nothing round that is not turned."""
import math

from kit import *

CYAN, WHITE = "#35cdee", "#f0ffff"


def ring(at, r, w, n=12, ramp="gold", axis="x", hole=None):
    """A band round something: r outside, w wide."""
    h = r * 0.8 if hole is None else hole
    p = lathe([(-w / 2, h), (-w / 2, r * 0.94), (-w * 0.25, r), (w * 0.25, r), (w / 2, r * 0.94), (w / 2, h)], n, ramp, axis=axis)
    return p.move(*at)


def gem(at, size, d=(1, 0, 0), inner=WHITE, outer=CYAN):
    x, y, z = size
    p = hull([(x, 0, 0), (0, y, 0), (0, -y, 0), (0, 0, z), (0, 0, -z), (-x * 0.3, 0, 0)], bevel=0)
    return p.aim(d).move(*at).glow(inner, outer, at, max(size) * 1.5)


def howitzer():
    m = Model("howitzer", "humans")
    m.bone("hull", (0, 0, 0.3))
    m.bone("turret", (-0.08, 0, 0.72), "hull")
    m.bone("gun", (0.12, 0, 0.95), "turret")
    m.bone("barrel", (0.4, 0, 0.95), "gun")
    m.bone("tip", (1.38, 0, 0.95), "barrel")
    m.bone("low.L", (0, 0.56, 0.05))
    m.bone("high.L", (0, 0.56, 0.46))
    m.bone("nose.L", (0.62, 0.56, 0.255))
    m.bone("tail.L", (-0.62, 0.56, 0.255))
    m.bone("legF.L", (0.92, 0.57, 0.44), "hull")
    m.bone("legB.L", (-0.86, 0.57, 0.56), "hull")

    # Tracks: links go once round two wheels; a step of the walk is one link.
    y, r, half, pitch, wide = 0.56, 0.205, 0.62, 0.155, 0.34
    links = []
    for i in range(8):
        x = (i - 3.5) * pitch
        links.append((x, 0.05, 0, "low.L"))
        links.append((x, 0.46, 180, "high.L"))
    for i in range(4):
        a = math.radians(-67.5 + 45 * i)
        links.append((half + r * math.cos(a), 0.255 + r * math.sin(a), -90 - math.degrees(a), "nose.L"))
        links.append((-half - r * math.cos(a), 0.255 + r * math.sin(a), 90 + math.degrees(a), "tail.L"))
    for x, z, turn, bone in links:
        l = box(pitch * 0.8, wide, 0.075, "mech_dark", bevel=0, top=(0.7, 0.86)).move(z=-0.0375).rot("x", 180)
        m.add(both(l.rot("y", turn).move(x, y, z).set(lift=0.12).on(bone)))
    core = tube([(-half - 0.17, y, 0.255), (-half, y, 0.255), (half, y, 0.255), (half + 0.17, y, 0.255)],
                [(0.13, 0.05), (0.13, 0.185), (0.13, 0.185), (0.13, 0.05)], 8, "ink", power=6)
    m.add(both(core.on("root")))
    for i in range(5):
        w = lathe([(0, 0.13), (0.05, 0.13), (0.06, 0.1), (0.045, 0.055), (0.085, 0.045), (0.085, 0.0)], 8, "mech", axis="y")
        m.add(both(w.move((i - 2) * 0.29, y + 0.115, 0.235).on("root")))

    # Hull: fenders like shoulder plates over the tracks, a prow between them.
    fender = hull([(-0.86, 0.36, 0.5), (0.7, 0.36, 0.5), (-0.82, 0.77, 0.47), (0.72, 0.77, 0.47), (-0.74, 0.38, 0.65),
                   (0.46, 0.38, 0.65), (-0.7, 0.68, 0.61), (0.4, 0.68, 0.61), (0.93, 0.42, 0.34), (0.93, 0.72, 0.34)], "mech", 0.025)
    trim = box(1.38, 0.035, 0.05, "gold", 0.01).move(-0.06, 0.775, 0.475)
    m.add(both(fender, trim), bone="hull")
    m.add(hull([(-0.84, 0.36, 0.22), (-0.88, 0.36, 0.6), (-0.7, 0.34, 0.76), (0.28, 0.34, 0.76), (0.92, 0.3, 0.42),
                (0.86, 0.3, 0.2)], "mech_pale", 0.03, both=True).set(lift=-0.12), bone="hull")
    m.add(slab([(0.3, 0.0), (0.72, 0.0), (0.72, 0.13), (0.3, 0.24)], 0.03, "gold", 0.008, plane="xy").rot("y", 28.5)
          .move(-0.02, 0, 0.915), bone="hull")
    m.add(slab([(0.3, 0.0), (0.72, 0.0), (0.72, -0.13), (0.3, -0.24)], 0.03, "gold", 0.008, plane="xy").rot("y", 28.5)
          .move(-0.02, 0, 0.915), bone="hull")
    m.add(gem((0.66, 0, 0.62), (0.07, 0.1, 0.13), (0.5, 0, 0.9)), bone="hull")
    for x in (-0.35, 0.1):    # prayer slips under a red seal
        slip = box(0.1, 0.012, 0.21, "parchment", 0, top=(0.8, 1)).rot("x", -7).move(x, 0.8, 0.26)
        m.add(both(slip, lathe([(0, 0.05), (0.03, 0.04)], 6, axis="y").move(x, 0.8, 0.47).team()), bone="hull")
    # Reactor and stacks behind.
    m.add(lathe([(-0.2, 0.1), (-0.17, 0.13), (0.17, 0.13), (0.2, 0.1)], 8, axis="y").move(-0.8, 0, 0.76).glow(WHITE, CYAN, (-0.88, 0, 0.82), 0.22), bone="hull")
    for q in (-0.2, 0, 0.2):
        m.add(ring((-0.8, q, 0.76), 0.165, 0.07, 8, "mech_dark", "y", 0.11).set(lift=0.15), bone="hull")

    # Turret: a helm with a gold collar and a slit to see by.
    m.add(lathe([(0.7, 0.42), (0.78, 0.46), (0.83, 0.42)], 12, "gold", axis="z").move(-0.1), bone="turret")
    m.add(hull([(-0.52, 0.2, 0.8), (-0.44, 0.36, 0.8), (0.12, 0.38, 0.8), (0.34, 0.2, 0.8), (-0.6, 0.17, 1.0), (-0.42, 0.33, 1.06),
                (0.1, 0.3, 1.08), (0.32, 0.17, 1.0), (-0.42, 0.14, 1.27), (-0.08, 0.16, 1.27)], "mech_pale", 0.03, both=True), bone="turret")
    m.add(hull([(-0.47, 0.11, 1.262), (-0.06, 0.13, 1.262), (-0.6, 0.08, 1.05), (-0.44, 0.08, 1.33), (-0.1, 0.09, 1.33), (0.3, 0.085, 1.03),
                (0.3, 0.085, 1.08)], bevel=0.015, both=True).team(), bone="turret")
    m.add(both(hull([(0.05, 0.3, 0.95), (0.05, 0.3, 1.04), (0.28, 0.215, 0.94), (0.28, 0.2, 1.02), (0.06, 0.345, 0.95), (0.06, 0.325, 1.04),
                     (0.29, 0.235, 0.95), (0.28, 0.215, 1.02)], bevel=0).glow(WHITE, CYAN, (0.2, 0.25, 1), 0.2)), bone="turret")
    for q in (0.0,):   # cheek plates
        cheek = hull([(-0.36, 0.3, 0.86), (-0.02, 0.33, 0.86), (-0.38, 0.27, 1.05), (-0.06, 0.27, 1.06), (-0.34, 0.4, 0.88), (-0.05, 0.42, 0.88), (-0.35, 0.36, 1.03), (-0.08, 0.36, 1.04)], "mech", 0.018)
        m.add(both(cheek, gem((-0.2, 0.42, 0.95), (0.03, 0.05, 0.05), (0, 1, 0.2), "#fff0a0", "#fac94c").set(mat="body", ramp="gold")), bone="turret")
    for q in (0.2, 0.33):
        m.add(both(lathe([(0, 0.055), (0.3, 0.055), (0.3, 0.075), (0.38, 0.075), (0.38, 0.045), (0.34, 0.04)], 6, "mech_dark", axis="z")
                   .rot("y", -14).move(-0.5, q, 0.95 - (q - 0.2) * 0.4)), bone="turret")
    # Gun: as thick as an arm of the hull is long.
    m.add(hull([(0.1, 0.17, 0.8), (0.1, 0.17, 1.1), (0.46, 0.15, 0.82), (0.46, 0.13, 1.08), (0.3, 0.2, 0.85), (0.3, 0.2, 1.04)], "mech_dark", 0.02, both=True), bone="gun")
    b = lathe([(0.0, 0.12), (0.4, 0.12), (0.92, 0.12), (0.92, 0.15), (0.98, 0.16)], 8, "mech", turn=0.5)
    muzzle = lathe([(1.0, 0.16), (1.04, 0.2), (1.3, 0.2), (1.36, 0.17), (1.36, 0.12), (1.2, 0.1), (1.2, 0.0)], 8, "mech_pale", turn=0.5).bevel(0.012)
    muzzle.paint = lambda p, n: ("ink", 0) if p[0] > 1.15 and math.hypot(p[1], p[2]) < 0.125 else "mech_pale"
    m.add([p.move(0, 0, 0.95) for p in (b, muzzle, ring((0.99, 0, 0), 0.215, 0.1, 8, hole=0.12).rot("x", 22.5), ring((0.56, 0, 0), 0.165, 0.07, 8, hole=0.1).rot("x", 22.5))], bone="barrel")
    m.add(both(box(0.13, 0.03, 0.09, "ink", 0).move(1.17, 0.19, 0.905)), bone="barrel")

    # Four spades: they lie on the fenders and flip over to dig in when it sieges.
    for n, s, at, slope in (("F", 1, (0.92, 0.57, 0.44), 33), ("B", -1, (-0.86, 0.57, 0.56), 15)):
        blade = hull([(0.04, 0.13, 0.03), (0.04, 0.13, 0.1), (0.34, 0.17, 0.02), (0.34, 0.17, 0.09), (0.52, 0.1, 0.03), (0.3, 0.09, 0.13)], "mech_pale", 0.018, both=True)
        rib = hull([(0.0, 0.05, 0.08), (0.0, 0.05, 0.15), (0.4, 0.03, 0.08), (0.36, 0.03, 0.15)], "gold", 0.01, both=True)
        pin = lathe([(-0.17, 0.05), (-0.15, 0.065), (0.15, 0.065), (0.17, 0.05)], 8, "mech_dark", axis="y").move(z=0.03)
        for p in (blade, rib, pin):
            p.rot("y", -slope)
            if s > 0:
                p.scale(-1, 1, 1)
            m.add(both(p.move(*at).on(f"leg{n}.L")))

    def siege(k):
        """How the parts stand with k of the siege done."""
        a, b = curve(k, (0, 0), (0.45, 1)), curve(k, (0.35, 0), (1, 1))
        d = {"hull": dict(p=(0, 0, 0.07 * curve(k, (0.4, 0), (0.7, 1)))), "gun": (0, -30 * b, 0), "barrel": dict(p=(0.24 * b, 0, 0)),
             "turret": dict(p=(-0.1 * b, 0, 0.05 * b))}
        for side, q in (("L", 1), ("R", -1)):
            d[f"legF.{side}"] = dict(r=(0, 192 * a, 24 * q * a))
            d[f"legB.{side}"] = dict(r=(0, -210 * a, -24 * q * a))
        return d

    def idle(t):
        return {"turret": (0, 0, 2.5 * wave(t)), "hull": dict(p=(0, 0, 0.006 * wave(t, 4)))}

    def walk(t):
        d = {"hull": dict(p=(0, 0, 0.012 * wave(t, 2)), r=(0.6 * wave(t), 1.2 * wave(t, 1, 0.2), 0)), "gun": (0, 1.2 * wave(t, 1, 0.45), 0)}
        k = (t * 4) % 1.0
        for s in "LR":
            d[f"low.{s}"], d[f"high.{s}"] = dict(p=(-pitch * k, 0, 0)), dict(p=(pitch * k, 0, 0))
            d[f"nose.{s}"] = d[f"tail.{s}"] = (0, 45 * k, 0)
        return d

    def shot(t, up=0.0):
        kick = curve(t, (0, 0), (0.06, 1), (0.6, 0))
        rock = curve(t, (0, 0), (0.1, 1), (0.35, -0.25), (0.6, 0))
        return {"barrel": dict(p=(-0.3 * kick, 0, 0)), "turret": dict(p=(-0.05 * rock, 0, 0)), "hull": dict(r=(0, -3.5 * rock, 0), p=(-0.05 * rock, 0, 0)), "gun": (0, -3 * rock, 0)}

    def death(t):
        up = curve(t, (0, 0), (0.25, 0.75), (0.55, 0.02), (0.65, 0.09), (0.75, -0.02))
        return {"root": dict(p=(0, 0, -0.03 * curve(t, (0.1, 0), (0.4, 1))), r=(-5 * curve(t, (0, 0), (0.4, 1)), 3 * curve(t, (0, 0), (0.4, 1)), 0)),
                "turret": dict(p=(-0.3 * curve(t, (0, 0), (0.6, 1)), 0.45 * curve(t, (0, 0), (0.6, 1)), up - 0.12 * curve(t, (0.4, 0), (0.6, 1))),
                               r=(-42 * curve(t, (0, 0), (0.55, 1)), 24 * curve(t, (0, 0), (0.55, 1)), 50 * curve(t, (0, 0), (0.6, 1)))),
                "gun": (0, 16 * curve(t, (0.3, 0), (0.7, 1)), 0),
                "nose.L": dict(p=(0.1 * curve(t, (0, 0), (0.5, 1)), 0.05, 0)), "legF.R": (0, 150 * curve(t, (0.2, 0), (0.6, 1)), 0)}
    m.clip("idle", 4, idle, True)
    m.clip("walk", 1.0, walk, True)
    m.clip("attack", 0.74, shot, hit=0.0)
    m.clip("death", 1.4, death)
    m.clip("set", 1.6, siege)
    m.clip("s_idle", 4, lambda t: mix(siege(1), {"turret": (0, 0, 2 * wave(t))}), True)
    m.clip("s_attack", 1.2, lambda t: mix(siege(1), shot(t)), hit=0.0)
    m.build()


def archer():
    m = Model("archer", "humans")
    m.bone("hips", (0, 0, 0.42))
    m.bone("chest", (0, 0, 0.52), "hips")
    m.bone("head", (0.02, 0, 0.8), "chest")
    m.bone("cape", (-0.12, 0, 0.76), "chest")
    m.bone("hem", (-0.24, 0, 0.45), "cape")
    m.bone("leg.L", (0, 0.1, 0.42), "hips")
    m.bone("shin.L", (0.03, 0.11, 0.24), "leg.L")
    m.bone("arm.L", (0.02, 0.2, 0.75), "chest")
    m.bone("fore.L", (0.12, 0.25, 0.58), "arm.L")
    m.bone("bow", (0.34, 0.16, 0.6), "fore.L")
    m.bone("arrow", (0.3, 0.0, 0.7), "chest")
    m.bone("tip", (0.75, 0.0, 0.7), "chest")

    m.add(both(tube([(0, 0.1, 0.46), (0.03, 0.11, 0.24), (0.03, 0.11, 0.2)], [0.095, 0.085, 0.08], 7, "cloth").set(lift=-0.1).on("leg.L"),
               tube([(0.03, 0.11, 0.27), (0.01, 0.11, 0.16), (0.0, 0.11, 0.05)], [0.1, 0.085, 0.085], 7, "leather").on("shin.L"),
               hull([(-0.09, 0.03, 0), (-0.09, 0.19, 0), (0.2, 0.04, 0), (0.2, 0.18, 0), (0.24, 0.11, 0.02), (-0.09, 0.05, 0.12), (-0.09, 0.17, 0.12), (0.1, 0.05, 0.14), (0.1, 0.17, 0.14), (0.2, 0.11, 0.09)], "leather", 0.018).set(lift=-0.08).on("shin.L")))
    # Coat, belt, breastplate.
    m.add(tube([(0, 0, 0.3), (0, 0, 0.44), (0, 0, 0.5)], [(0.23, 0.2), (0.18, 0.15), (0.17, 0.14)], 8, "cloth", smooth=30), bone="hips")
    m.add(tube([(0, 0, 0.45), (0, 0, 0.52)], [(0.185, 0.16), (0.185, 0.16)], 8, "leather", smooth=30).bevel(0.012), bone="hips")
    m.add(box(0.05, 0.12, 0.09, "gold", 0.014).move(0.165, 0, 0.44), bone="hips")
    m.add(hull([(0.15, 0.1, 0.51), (0.19, 0.0, 0.62), (0.17, 0.13, 0.76), (0.1, 0.18, 0.8), (-0.14, 0.12, 0.5), (-0.16, 0.16, 0.78), (0.0, 0.2, 0.66)], "mech", 0.018, both=True), bone="chest")
    # Mantle in the team's colour, cape behind it.
    mantle = tube([(-0.03, 0, 0.62), (-0.03, 0, 0.73), (0, 0, 0.84)], [(0.35, 0.28), (0.29, 0.23), (0.14, 0.14)], 9, "cloth", smooth=25, twist=0).bevel(0.012, 40).team()
    mantle.warp(lambda x, y, z: (x, y, z - 0.12 * max(0, -x) + 0.05 * abs(math.sin(4.5 * math.atan2(y, x))) * (z < 0.66)))
    m.add(mantle, bone="chest")
    for bone, z0, z1, a, b, c, d in (("cape", 0.76, 0.42, 0.17, 0.25, -0.15, -0.28), ("hem", 0.45, 0.13, 0.245, 0.31, -0.265, -0.42)):
        m.add(hull([(c, a, z0), (c - 0.07, a * 0.6, z0 + 0.02), (d, b, z1), (d - 0.09, b * 0.55, z1 - 0.02), (d - 0.05, 0, z1 - 0.1 * (bone == "hem")), (c + 0.05, a * 0.8, z0), (d + 0.05, b * 0.8, z1)], "cloth", 0.016, both=True), bone=bone)
    # Hood: a deep cowl drawn to a point behind, two lights in the dark.
    hood = hull([(0.16, 0.0, 1.21), (0.2, 0.08, 1.15), (0.17, 0.15, 1.02), (0.12, 0.14, 0.84), (-0.1, 0.17, 0.85), (-0.16, 0.18, 1.02), (-0.08, 0.13, 1.19), (-0.26, 0.05, 1.12), (-0.34, 0.0, 1.03),
                 (-0.2, 0.08, 0.84), (0.0, 0.05, 1.26), (0.0, 0.19, 1.0)], "cloth", 0.022, both=True).set(lift=0.1)
    face = hull([(0.17, 0.0, 1.17), (0.175, 0.085, 1.09), (0.16, 0.11, 0.98), (0.14, 0.09, 0.86), (0.2, 0.0, 1.0), (0.16, 0.0, 0.84), (0.05, 0.08, 1.0)], "ink", 0, both=True)
    crest = hull([(0.17, 0.035, 1.2), (0.0, 0.045, 1.245), (-0.26, 0.03, 1.12), (-0.36, 0.0, 1.03), (0.18, 0.02, 1.235), (0.0, 0.03, 1.295), (-0.27, 0.015, 1.165), (-0.22, 0.03, 1.0)], bevel=0.01, both=True).team()
    m.add(hood, face, crest, bone="head")
    m.add(both(hull([(0.2, 0.035, 1.05), (0.2, 0.085, 1.075), (0.215, 0.04, 1.0), (0.2, 0.09, 1.015), (0.17, 0.06, 1.03)], bevel=0).glow(WHITE, CYAN, (0.21, 0.04, 1.02), 0.09)), bone="head")
    m.add(hull([(0.215, 0.0, 0.97), (0.18, 0.09, 0.96), (0.16, 0.08, 0.86), (0.19, 0.0, 0.84)], "mech", 0.012, both=True), bone="head")
    m.add(both(tube([(0.215, 0.05, 1.17), (0.2, 0.135, 1.03), (0.145, 0.12, 0.87)], [0.018, 0.022, 0.018], 4, "gold")), bone="head")
    # Quiver.
    q = lathe([(0, 0.06), (0.36, 0.085), (0.38, 0.095), (0.42, 0.095), (0.42, 0.06), (0.4, 0)], 8, "leather", axis="z")
    q = [q, ring((0, 0, 0.4), 0.1, 0.05, 8, axis="z", hole=0.07)] + [lathe([(0.35, 0.02), (0.5, 0.02), (0.5, 0.045), (0.6, 0.0)], 4, axis="z").move(a, b, 0).glow(WHITE, CYAN, (a, b, 0.6), 0.16) for a, b in ((0.03, 0.03), (-0.03, 0.02), (0, -0.04))]
    m.add([p.rot("x", 28).rot("y", -16).move(-0.17, 0.12, 0.5) for p in q], bone="chest")
    # Arms and the bow of light, held aslant so that it is seen from above.
    m.add(both(tube([(0.0, 0.2, 0.77), (0.06, 0.25, 0.68), (0.12, 0.25, 0.58)], [0.085, 0.08, 0.07], 7, "cloth").on("arm.L"),
               tube([(0.1, 0.25, 0.6), (0.2, 0.22, 0.6), (0.3, 0.17, 0.6)], [0.07, 0.085, 0.07], 7, "leather", smooth=30).bevel(0.01, 40).on("fore.L"),
               hull([(0.28, 0.12, 0.55), (0.28, 0.21, 0.55), (0.28, 0.12, 0.65), (0.28, 0.21, 0.65), (0.39, 0.13, 0.56), (0.39, 0.2, 0.56), (0.39, 0.13, 0.64), (0.39, 0.2, 0.64)], "leather", 0.015).set(lift=0.15).on("fore.L")))
    bow = [hull([(0.0, 0.03, -0.12), (0.0, 0.03, 0.12), (0.09, 0.025, -0.16), (0.09, 0.025, 0.16), (0.12, 0.02, 0)], "mech_pale", 0.012, both=True)]
    for s in (1, -1):
        bow.append(slab([(0.03, 0.12 * s), (0.13, 0.13 * s), (0.17, 0.3 * s), (0.1, 0.47 * s), (-0.1, 0.6 * s), (0.03, 0.43 * s), (0.06, 0.28 * s)], 0.05, bevel=0, rim=0.8).glow(WHITE, CYAN, (0.04, 0, 0.3 * s), 0.3))
        bow.append(slab([(0.085, 0.14 * s), (0.13, 0.16 * s), (0.15, 0.3 * s), (0.09, 0.44 * s), (-0.04, 0.54 * s), (0.055, 0.42 * s), (0.1, 0.28 * s)], 0.062, bevel=0, rim=0.8).glow("#e2ffff"))
        bow.append(ring((0.055, 0, 0.13 * s), 0.055, 0.04, 6, axis="z", hole=0.02))
    m.add([p.rot("x", 50).move(0.33, 0.16, 0.6) for p in bow], bone="bow")
    shaft = [lathe([(-0.28, 0.012), (0.24, 0.014), (0.24, 0.045), (0.42, 0.0)], 4).glow(WHITE, CYAN, (0.4, 0, 0), 0.5)]
    m.add([p.move(0.33, 0, 0.7) for p in shaft], bone="arrow")

    hide = {"arrow": dict(s=0.001)}
    m.info["stride"] = 1.26

    def idle(t):
        b = wave(t)
        return {**hide, "chest": (0, 1.5 * b, 0), "hips": dict(p=(0, 0, -0.006 * (1 + b))), "head": (0, 0, 8 * wave(t, 1, 0.2)), "cape": (0, 3 * wave(t, 1, -0.2), 0), "hem": (0, 5 * wave(t, 1, -0.3), 0), "bow": (3 * b, 0, 0)}

    def walk(t):
        d = {**hide, "hips": dict(p=(0, 0, 0.035 * abs(wave(t, 1, 0.12)) - 0.015), r=(0, 12, 0)), "chest": (0, 4, 8 * wave(t, 1, 0.25)), "head": (0, -13, -8 * wave(t, 1, 0.25)),
             "cape": (0, 13 + 4 * wave(t, 2), 0), "hem": (0, 9 + 9 * wave(t, 2, -0.2), 0), "arm.L": (0, 12 + 10 * wave(t, 1, 0.25), 0), "arm.R": (0, 20 - 34 * wave(t, 1, 0.25), 0)}
        for s, ph in (("L", 0.0), ("R", 0.5)):
            a, k = step(t, ph, 42, 70)
            d[f"leg.{s}"], d[f"shin.{s}"] = (0, a - 14, 0), (0, k, 0)
        return d

    def attack(t):
        # Fires at once, then nocks and draws the next.
        up = curve(t, (0, 1), (0.85, 1), (1, 1))
        pull = curve(t, (0, 1), (0.05, 0), (0.45, 0), (0.9, 1), (1, 1))
        reach = curve(t, (0.05, 0), (0.25, 1), (0.45, 1), (0.5, 0))
        kick = curve(t, (0, 0), (0.08, 1), (0.35, 0))
        return {"chest": (0, -4 * kick, -34 * up), "head": (0, 0, 30 * up), "arm.L": (0, -30, 34), "fore.L": (0, -10 + 6 * kick, 26), "bow": (-34, 32 + 8 * kick, -26),
                "arm.R": (0, -44 + 60 * pull - 60 * reach, 18 - 40 * pull), "fore.R": (0, -16 - 30 * reach, 40 * pull),
                "arrow": dict(p=(-0.16 * pull + 0.07, -0.0, 0.16), r=(0, 0, 34), s=0.001 if 0.0 < t < 0.45 else 1.0),
                "leg.L": (0, -14, 0), "leg.R": (0, 14, 0), "cape": (0, 7 * kick, 0), "hips": dict(p=(-0.03 * kick, 0, -0.01))}

    def death(t):
        k = curve(t, (0, 0), (0.3, 0.2), (0.7, 1), (0.82, 0.94), (1, 1))
        return {**hide, "root": dict(r=(0, -86 * k, 0), p=(-0.05 * k, 0, 0.17 * k)), "head": (0, 20 * k, 20 * k), "arm.L": (-60 * k, -20 * k, 0), "arm.R": (50 * k, -70 * k, 0),
                "leg.L": (0, -34 * k, 0), "shin.L": (0, 60 * k, 0), "leg.R": (12 * k, 6 * k, 0), "cape": (0, 14 * k, 0), "bow": (20 * k, 0, 40 * k)}
    m.clip("idle", 2.6, idle, True)
    m.clip("walk", 0.4, walk, True)
    m.clip("attack", 0.6, attack, hit=0.0)
    m.clip("death", 0.9, death)
    m.build()


def skyhawk():
    m = Model("skyhawk", "humans", ground=False)
    H = 0.42
    m.bone("body", (0, 0, H))
    m.bone("wing.L", (-0.1, 0.24, H + 0.06), "body")
    m.bone("pod.L", (0.0, 0.72, H - 0.1), "wing.L")
    m.bone("rack.L", (0.3, 0.72, H - 0.1), "pod.L")
    m.bone("flame", (-0.74, 0, H + 0.02), "body")
    m.bone("jet.L", (-0.45, 0.72, H - 0.1), "pod.L")
    m.bone("tip", (0.5, 0.72, H - 0.1), "rack.L")

    red = hull([(0.42, 0.13, H - 0.12), (0.42, 0.15, H + 0.06), (0.36, 0.08, H + 0.17), (-0.25, 0.25, H - 0.13), (-0.3, 0.27, H + 0.08), (-0.4, 0.12, H + 0.23), (-0.66, 0.16, H - 0.09), (-0.66, 0.17, H + 0.1), (-0.66, 0.08, H + 0.2)], bevel=0.03, both=True).team()
    nose = hull([(0.4, 0.15, H - 0.13), (0.4, 0.165, H + 0.06), (0.36, 0.09, H + 0.18), (0.72, 0.11, H - 0.12), (0.72, 0.1, H + 0.04), (1.02, 0.03, H - 0.07), (1.02, 0.03, H - 0.02)], "mech_pale", 0.025, both=True)
    glass = hull([(0.62, 0.0, H + 0.1), (0.5, 0.09, H + 0.14), (0.36, 0.1, H + 0.2), (0.3, 0.06, H + 0.31), (0.08, 0.09, H + 0.21), (0.0, 0.0, H + 0.27), (0.42, 0.045, H + 0.26)], bevel=0, both=True)
    glass.glow("#f2ffff", "#1e8fc8", (0.4, 0.05, H + 0.32), 0.34)
    m.add(red, nose, glass, bone="body")
    m.add(hull([(-0.02, 0.075, H + 0.2), (-0.02, 0.05, H + 0.3), (-0.55, 0.05, H + 0.2), (-0.5, 0.03, H + 0.27)], "mech_pale", 0.018, both=True), bone="body")
    for x, w in ((0.41, 0.17), (-0.62, 0.18)):
        m.add(hull([(x - 0.03, w, H - 0.12), (x + 0.03, w, H - 0.12), (x - 0.03, w + 0.01, H + 0.09), (x + 0.03, w + 0.01, H + 0.09), (x - 0.03, 0.09, H + 0.21), (x + 0.03, 0.09, H + 0.21)], "gold", 0.012, both=True), bone="body")
    m.add(gem((1.02, 0, H - 0.045), (0.08, 0.035, 0.035), inner="#fff2b0", outer="#ffb52e"), bone="body")
    m.add(lathe([(-0.04, 0.17), (0.0, 0.19), (0.14, 0.15), (0.14, 0.1), (-0.02, 0.13), (0.02, 0.0)][::-1], 10, "mech_dark").move(-0.78, 0, H + 0.03), bone="body")
    fl = lathe([(-0.52, 0.0), (-0.3, 0.07), (-0.08, 0.125), (0, 0.11)], 8).move(-0.76, 0, H + 0.03).glow("#fff6c0", "#ff6a1c", (-0.76, 0, H + 0.03), 0.42)
    m.add(fl, bone="flame")
    # Tail fins, swept.
    fin = slab([(-0.36, 0.0), (-0.62, 0.0), (-0.84, 0.38), (-0.72, 0.42), (-0.58, 0.36)], 0.05, "mech_pale", 0.014, rim=0.9).rot("x", -24).move(0, 0.12, H + 0.13)
    top = slab([(-0.585, 0.3), (-0.79, 0.3), (-0.86, 0.42), (-0.73, 0.46), (-0.6, 0.4)], 0.065, "gold", 0.01, rim=0.9).rot("x", -24).move(0, 0.12, H + 0.13)
    m.add(both(fin, top), bone="body")
    # Gull wings: up from the body, down to the pods.
    wing = hull([(0.2, 0.22, H + 0.02), (0.2, 0.22, H + 0.1), (-0.36, 0.22, H + 0.02), (-0.36, 0.22, H + 0.11), (0.1, 0.46, H + 0.12), (0.1, 0.46, H + 0.2), (-0.4, 0.46, H + 0.13), (-0.4, 0.46, H + 0.2)], "mech_pale", 0.018)
    out = hull([(0.1, 0.45, H + 0.12), (0.1, 0.45, H + 0.2), (-0.4, 0.45, H + 0.13), (-0.4, 0.45, H + 0.2), (0.12, 0.72, H - 0.02), (0.12, 0.72, H + 0.06), (-0.4, 0.72, H - 0.02), (-0.4, 0.72, H + 0.06)], "mech", 0.018)
    stripe = hull([(0.0, 0.44, H + 0.12), (0.0, 0.44, H + 0.215), (-0.12, 0.44, H + 0.12), (-0.12, 0.44, H + 0.215), (0.0, 0.6, H + 0.05), (0.0, 0.6, H + 0.14), (-0.12, 0.6, H + 0.05), (-0.12, 0.6, H + 0.14)], bevel=0.01).team()
    m.add(both(wing.on("wing.L"), out.on("wing.L"), stripe.on("wing.L")))
    pod = tube([(-0.44, 0.72, H - 0.1), (-0.36, 0.72, H - 0.1), (0.26, 0.72, H - 0.1), (0.32, 0.72, H - 0.1)], [(0.11, 0.11), (0.165, 0.165), (0.165, 0.165), (0.14, 0.14)], 8, "mech", twist=0, smooth=30, power=2.6).bevel(0.016)
    m.add(both(pod.on("pod.L"), ring((-0.12, 0.72, H - 0.1), 0.185, 0.08, 8, hole=0.15).on("pod.L"),
               lathe([(-0.1, 0.08), (0.02, 0.1), (0.02, 0.0)], 8, "mech_dark").move(-0.46, 0.72, H - 0.1).on("pod.L")))
    m.add(both(lathe([(-0.24, 0.0), (-0.08, 0.05), (0, 0.055)], 6).move(-0.54, 0.72, H - 0.1).glow("#fff6c0", "#ff6a1c", (-0.54, 0.72, H - 0.1), 0.2).on("jet.L")))
    for i in range(3):
        a = math.radians(90 + 120 * i)
        y, z = 0.72 + 0.072 * math.cos(a), H - 0.1 + 0.072 * math.sin(a)
        m.add(both(lathe([(0.2, 0.055), (0.42, 0.055), (0.46, 0.05)], 6, "parchment").move(0, y, z).on("rack.L"),
                   lathe([(0.46, 0.058), (0.5, 0.055), (0.6, 0.0)], 6, "mane").move(0, y, z).set(lift=0.12).on("rack.L")))
    m.info["air"] = True

    def fire(t, k=1.0):
        return dict(s=(k * (1 + 0.12 * wave(t, 7) + 0.08 * wave(t, 4, 0.3)), 1, 1))

    def idle(t):
        return {"body": dict(p=(0, 0, 0.035 * wave(t)), r=(2.5 * wave(t, 1, 0.2), 0, 0)), "flame": fire(t, 0.6), "jet.L": fire(t), "jet.R": fire(t), "wing.L": (1.5 * wave(t, 1, 0.4), 0, 0), "wing.R": (-1.5 * wave(t, 1, 0.4), 0, 0)}

    def walk(t):
        return {"body": dict(p=(0, 0, 0.025 * wave(t)), r=(3 * wave(t, 1, 0.2), 9, 0)), "flame": fire(t, 1.25), "jet.L": fire(t, 1.5), "jet.R": fire(t, 1.5)}

    def attack(t):
        a, b = curve(t, (0, 0), (0.05, 1), (0.3, 0)), curve(t, (0.12, 0), (0.17, 1), (0.45, 0))
        load = lambda s: dict(p=(-0.3 + 0.3 * curve(t, (s, 0), (s + 0.3, 1)), 0, 0)) if t > 0.03 else {}
        return {"body": dict(r=(-5 * a + 5 * b, -5 * max(a, b), 3 * a - 3 * b), p=(-0.05 * max(a, b), 0, 0)), "pod.L": dict(p=(-0.09 * a, 0, 0)), "pod.R": dict(p=(-0.09 * b, 0, 0)),
                "rack.L": load(0.45), "rack.R": load(0.6) if t > 0.14 else {}, "flame": fire(t, 0.6)}

    def death(t):
        k = t * t
        return {"root": dict(p=(0.5 * t, 0, -0.3 * k), r=(300 * k, 28 * t, 0)), "wing.L": dict(r=(50 * k, 0, 30 * k), p=(-0.3 * k, 0.4 * k, 0.1 * k)), "flame": dict(s=1 + 0.5 * wave(t, 5)), "jet.L": dict(s=0.01)}
    m.clip("idle", 2.4, idle, True)
    m.clip("walk", 1.2, walk, True)
    m.clip("attack", 1.4, attack, hit=0.0, hit2=0.2)
    m.clip("death", 1.0, death)
    m.build()


def citadel():
    m = Model("citadel", "humans")
    m.bone("crystal", (0, 0, 3.1))
    for i in range(2):
        m.bone(f"shard{i}", ((-0.5, 0.5)[i], 0, 2.9))
    m.bone("keep", (0, 0, 0.3))
    for n, x, y in (("a", -1.9, -1.9), ("b", 1.9, -1.9), ("c", 1.9, 1.9), ("d", -1.9, 1.9)):
        m.bone("tower_" + n, (x, y, 0.2))

    def oct(r, z0, z1, ramp, r1=None, bevel=0.05, n=8):
        return lathe([(z0, r), (z1, r if r1 is None else r1)], n, ramp, axis="z", turn=0.5, smooth=30).bevel(bevel)
    # Two steps of foundation with the corners cut.
    for r, z0, z1, c, ramp in ((2.5, 0, 0.16, 0.62, "mech_dark"), (2.36, 0.16, 0.34, 0.6, "mech")):
        o = [(-r, -r + c), (-r + c, -r), (r - c, -r), (r, -r + c), (r, r - c), (r - c, r), (-r + c, r), (-r, r - c)]
        m.add(slab(o, z1 - z0, ramp, 0.05, plane="xy").move(z=(z0 + z1) / 2))
    # Keep: leaning walls, buttresses, a gold cornice, battlements.
    m.add(box(3.1, 3.1, 1.75, "mech", 0.07, top=(0.9, 0.9)).move(z=0.32), bone="keep")
    m.add(box(3.05, 3.05, 0.13, "gold", 0.035).move(z=1.98), bone="keep")
    m.add(box(3.2, 3.2, 0.24, "mech_pale", 0.05, top=(0.95, 0.95)).move(z=2.09), bone="keep")
    for s in range(4):
        side = []
        for q in (-1.05, -0.35, 0.35, 1.05):
            side.append(box(0.4, 0.26, 0.24, "mech_pale", 0.03, top=(0.9, 0.8)).move(q, -1.42, 2.3))
        for q in (-0.95, 0.95):
            side.append(hull([(q - 0.16, -1.95, 0.3), (q + 0.16, -1.95, 0.3), (q - 0.16, -1.4, 0.3), (q + 0.16, -1.4, 0.3), (q - 0.12, -1.8, 1.05), (q + 0.12, -1.8, 1.05), (q - 0.12, -1.38, 1.85), (q + 0.12, -1.38, 1.85)], "mech_pale", 0.035).set(lift=-0.1))
        if s:   # a long banner on every side that is no gate, and lit slits
            side.append(slab([(-0.36, 1.92), (0.36, 1.92), (0.36, 0.72), (0.0, 0.48), (-0.36, 0.72)], 0.05, bevel=0.012).rot("x", 5.2).move(0, -1.74, 0.12).team())
            side.append(slab([(0, 1.6), (0.14, 1.38), (0, 1.0), (-0.14, 1.38)], 0.04, "gold", 0.01).rot("x", 5.2).move(0, -1.79, 0.12))
        for p in side:
            m.add(p.rot("z", 90 * s), bone="keep")
    # Roof: sunk deck, four slabs in the team's colour round the spire.
    m.add(box(2.5, 2.5, 0.05, "mech_dark", 0.02).move(z=2.3), bone="keep")
    for i in range(4):
        m.add(slab([(0.95, -0.42), (1.17, -0.62), (1.17, 0.62), (0.95, 0.42)], 0.1, bevel=0.02, plane="xy").rot("z", 90 * i).move(z=2.38).team(), bone="keep")
        m.add(slab([(0.72, 0.9), (0.9, 0.72), (1.16, 0.98), (1.16, 1.16), (0.98, 1.16)], 0.14, "mech", 0.025, plane="xy").rot("z", 90 * i).move(z=2.39), bone="keep")
    # Gate, in a porch of its own.
    arch = [(-0.72, 0.3), (-0.72, 1.25), (-0.45, 1.68), (0, 1.9), (0.45, 1.68), (0.72, 1.25), (0.72, 0.3)]
    m.add(slab([(x * 1.32, 0.3 + (z - 0.3) * 1.13) for x, z in arch], 0.62, "mech_pale", 0.05).move(0, -1.75, 0), bone="keep")
    m.add(slab(arch, 0.7, "gold", 0.05).move(0, -1.78, 0), bone="keep")
    m.add(slab([(x * 0.78, 0.3 + (z - 0.3) * 0.84) for x, z in arch], 0.76, "mech_dark", 0).move(0, -1.785, 0), bone="keep")
    m.add(box(0.05, 0.05, 1.2, "ink", 0).move(0, -2.15, 0.32), bone="keep")
    m.add(gem((0, -2.17, 1.02), (0.12, 0.17, 0.24), (0, -1, 0)), bone="keep")
    for q in (-1, 1):
        m.add(slab([(-0.17, 1.85), (0.17, 1.85), (0.17, 0.75), (0, 0.55), (-0.17, 0.75)], 0.05, bevel=0.01).move(1.14 * q, -2.0, 0).team(), bone="keep")
    for i in range(3):
        m.add(box(1.5 + 0.22 * i, 0.2, 0.34 - 0.11 * i, "mech_pale", 0.025).move(0, -2.2 - 0.1 * i, 0))
    # Towers.
    for n, x, y in (("a", -1.9, -1.9), ("b", 1.9, -1.9), ("c", 1.9, 1.9), ("d", -1.9, 1.9)):
        t = [oct(0.6, 0.2, 0.6, "mech_dark", 0.55), oct(0.5, 0.55, 1.9, "mech", 0.45), oct(0.53, 1.5, 1.62, "gold", bevel=0.025), oct(0.48, 1.85, 2.05, "mech_pale", 0.62), oct(0.62, 2.05, 2.22, "mech_pale")]
        for i in range(4):
            t.append(box(0.3, 0.17, 0.2, "mech_pale", 0.025).move(0, -0.49, 2.2).rot("z", 90 * i + 45 * 0))
        t.append(lathe([(2.2, 0.42), (2.32, 0.4), (2.85, 0.0)], 8, axis="z", turn=0.5, smooth=30).bevel(0.02).team())
        t.append(lathe([(2.7, 0.05), (2.85, 0.07), (3.1, 0.0)], 6, "gold", axis="z"))
        for a in (-90, 0, 90, 180):
            if (a in (-90,) and y < 0) or (a == 0 and x > 0) or (a == 90 and y > 0) or (a == 180 and x < 0):
                c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
                t.append(gem((0.44 * c, 0.44 * q, 1.12), (0.09, 0.12, 0.24), (c, q, 0)))
        m.add([p.move(x, y, 0) for p in t], bone="tower_" + n)
    # The spire: a crystal held up by four gold claws.
    m.add(oct(1.0, 2.3, 2.5, "mech_dark", 0.92), oct(0.78, 2.5, 2.62, "gold", 0.7, 0.03), bone="keep")
    for i in range(4):
        c = tube([(0.62, 0, 2.5), (0.86, 0, 2.85), (0.78, 0, 3.25), (0.5, 0, 3.5)], [(0.13, 0.13), (0.12, 0.13), (0.09, 0.1), 0], 5, "gold", smooth=30).rot("z", 45 + 90 * i)
        m.add(c, bone="keep")

    def shard(at, r, h, lean=0, n=6):
        x, y, z = at
        p = lathe([(-h * 0.3, 0.0), (-h * 0.05, r * 0.9), (h * 0.18, r), (h * 0.7, 0.0)], n, axis="z", smooth=5)
        v0 = p.v.copy()
        mid = {f: v0[list(f)].mean(0) for f in p.f}
        p.rot("x", lean).move(x, y, z)
        # Each facet its own blue, as cut stone has.
        p.v = np.vstack([p.v[list(f)] for f in p.f])
        k, faces, tone_of = 0, [], {}
        for j, f in enumerate(p.f):
            faces.append(tuple(range(k, k + len(f))))
            for i in range(k, k + len(f)):
                a = math.atan2(mid[f][1], mid[f][0])
                tone_of[tuple(np.round(p.v[i], 4)) + (j,)] = a
            k += len(f)
        cols = []
        for j, f in enumerate(p.f):
            a = math.atan2(mid[f][1], mid[f][0])
            cols += [0.5 + 0.5 * math.cos(a + 2.2) * (1 if j % 2 else 0.75)] * len(f)
        p.f, p.edge = faces, [False] * len(faces)
        p.mat = "glow"
        lo, md, hi = lin("#2a6fd0"), lin("#38c8ee"), lin("#eaffff")
        table = p.v.copy()

        def col(q, it=iter(range(10 ** 9))):
            i = next(it)
            c = min(1.0, cols[i] * 0.8 + 0.3 * (table[i][2] - z) / h)
            return lo + (md - lo) * c * 2 if c < 0.5 else md + (hi - md) * (c - 0.5) * 2
        p.flat_glow = col
        return p
    m.add(shard((0, 0, 3.3), 0.44, 2.1), bone="crystal")
    for i, x in enumerate((-0.5, 0.5)):
        m.add(shard((x * 0.9, (0.2, -0.25)[i], 2.95), 0.17, 0.85), bone=f"shard{i}")

    def idle(t):
        return {"crystal": dict(p=(0, 0, 0.07 * wave(t)), r=(0, 0, 60 * t)), "shard0": dict(p=(0, 0, 0.06 * wave(t, 1, 0.3))), "shard1": dict(p=(0, 0, 0.06 * wave(t, 1, 0.6)))}

    def death(t):
        d = {"crystal": dict(p=(0, 0, -2.6 * curve(t, (0.1, 0), (0.6, 1)) ), r=(0, 60 * curve(t, (0.1, 0), (0.6, 1)), 40 * t), s=1 - 0.7 * curve(t, (0.5, 0), (0.9, 1))),
             "keep": dict(p=(0, 0, -1.7 * curve(t, (0.25, 0), (0.95, 1))), r=(4 * curve(t, (0.2, 0), (1, 1)), -5 * curve(t, (0.2, 0), (1, 1)), 0)), "shard0": dict(s=1 - 0.99 * t), "shard1": dict(s=1 - 0.99 * t)}
        for i, (n, x, y) in enumerate((("a", -1, -1), ("b", 1, -1), ("c", 1, 1), ("d", -1, 1))):
            k = curve(t, (0.1 + 0.12 * i, 0), (0.6 + 0.12 * i, 1)) ** 1.6
            d["tower_" + n] = dict(r=(-y * 62 * k, x * 62 * k, 0), p=(-x * 0.3 * k, -y * 0.3 * k, -0.9 * k - 1.2 * curve(t, (0.8, 0), (1, 1))))
        return d
    m.clip("idle", 6, idle, True)
    m.clip("death", 2.0, death)
    m.build()
