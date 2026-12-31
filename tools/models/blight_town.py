"""What the missions are about: the trains, the Blight's own buildings and the Old Bell. Buildings look at -y here (+Z in Godot)."""
import math

from kit import *
from blight_units import ACID, AMBER, CORE, FIRE, HEX, HOT, PUS, RED, boil, eye, gash, horn, shard

RAMPS.update({
    "basalt": ["#121016", "#25222c", "#403b48", "#645e6c", "#9a93a0"],
    "plank": ["#24150f", "#472a1b", "#74482b", "#a06f42", "#d4a56a"],
    "egg": ["#4a4438", "#827864", "#bfb393", "#e2d8b8", "#fffbe6"],
    "marble": ["#4a4556", "#787285", "#aaa4b2", "#d2cdd6", "#f6f3f6"],
    "worm": ["#4a3436", "#86645c", "#c8a68e", "#ead2b4", "#fff4dc"],
})
LIN.update({k: np.array([lin(h) for h in v]) for k, v in RAMPS.items()})
TEAM["neutral"], SURFACE["neutral"] = "#9a9a9a", (0.5, 0.05)
RAIL, GAUGE = 0.35, 0.72   # how high the rails' heads lie and how far from the middle (view/scenery.gd)


def polar(a, r, z=0.0):
    return Vector((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z))


def wheel(x, r, bone, hub=True):
    """A left wheel on its rail, spokes and a burning hub; the right one is its mirror image."""
    z = RAIL + r
    rim = lathe([(-0.13, r * 0.74), (-0.13, r + 0.07), (-0.07, r + 0.07), (-0.05, r), (0.12, r * 0.97), (0.12, r * 0.74)], 14, "iron", 30, "y")
    disc = lathe([(-0.06, r * 0.8), (0.0, r * 0.8), (0.0, 0)], 14, "ink", 30, "y")
    out = [rim.set(lift=0.24), disc]
    for k in range(6):
        out.append(box(0.1 * r + 0.05, 0.1, r * 0.8, "iron", 0, top=(1.3, 1)).set(lift=0.26).move(0, 0.03, 0).rot("y", 60 * k))
    out.append(lathe([(0.02, r * 0.3), (0.13, r * 0.28), (0.15, r * 0.2)], 8, "brass", 25, "y"))
    if hub:
        out.append(lathe([(0.1, r * 0.2), (0.18, r * 0.12), (0.2, 0)], 8, axis="y").glow(AMBER, FIRE, (0, 0.2, 0), r * 0.2))
    for p in out:
        old = p.flat_glow
        p.move(x, GAUGE, z)
        if p.mat == "glow":
            p.flat_glow = lambda q, old=old: old(np.array(q) - (x, GAUGE, z))
    return both(*[p.on(bone) for p in out])


def shine(p, inner, outer, at, reach):
    """For a mirrored pair: both sides burn alike."""
    return p.glow(inner, outer, at, reach)


def flames(at, w, h, n=(0, 1, 0)):
    """A pointed window with a fire behind bars, on a wall that looks along n."""
    frame = slab([(-w * 0.68, -0.05), (w * 0.68, -0.05), (w * 0.68, h * 0.72), (0, h * 1.18), (-w * 0.68, h * 0.72)], 0.1, "brass", 0.015)
    fire = slab([(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.68), (0, h), (-w / 2, h * 0.68)], 0.14, bevel=0).glow(AMBER, FIRE, (0, 0, h * 0.2), h * 0.8)
    bars = [box(w * 0.09, 0.2, h * 0.85, "ink", 0).move(q * w * 0.24) for q in (-1, 1)]
    turn = math.degrees(math.atan2(n[1], n[0])) + 90
    out = []
    for p in (frame, fire, *bars):
        old = p.flat_glow
        p.rot("z", turn).move(*at)
        if p.mat == "glow":
            c = np.cos(math.radians(-turn)), np.sin(math.radians(-turn))
            p.flat_glow = lambda q, old=old, c=c: old(((q[0] - at[0]) * c[0] - (q[1] - at[1]) * c[1], 0, q[2] - at[2]))
        out.append(p)
    return out


def ends(m, x, back=True):
    """Buffers and a coupling at x, so that whatever stands behind touches."""
    s = -1 if back else 1
    m.add(box(0.3, 0.22, 0.16, "iron", 0.02).move(x - s * 0.15, 0, 0.72), bone="body")
    m.add(both(lathe([(0, 0.07), (0.16, 0.07), (0.17, 0.15), (0.22, 0.15)], 8, "iron", 25).scale(s, 1, 1).move(x - s * 0.22, 0.48, 0.84)), bone="body")


def battle_bus():
    m = Model("battle_bus", "blight")
    m.bone("body", (0, 0, 0.8))
    m.bone("tower", (-1.85, 0, 1.0), "body")
    m.bone("bell", (-1.85, 0, 2.72), "tower")
    m.bone("flag", (-0.55, 0, 3.2), "body")
    for n, x, r in (("A", -1.35, 0.62), ("B", 0.75, 0.62), ("C", 1.95, 0.31)):
        m.bone(f"wheel{n}", (x, 0, RAIL + r))
        m.add(wheel(x, r, f"wheel{n}", n != "C"))
    m.bone("rod", (0, 0, RAIL + 0.62))
    m.add(both(box(2.35, 0.07, 0.13, "brass", 0.02).move(-0.3, GAUGE + 0.23, RAIL + 0.62 + 0.24)), bone="rod")
    # Frame, and a hull like a chapel's nave.
    m.add(box(4.9, 1.1, 0.34, "iron", 0.03).move(-0.2, 0, 0.62).set(lift=-0.1), bone="body")
    ends(m, -2.8)
    m.add(hull([(-1.3, 0.62, 0.95), (1.6, 0.62, 0.95), (-1.3, 0.8, 1.6), (1.6, 0.76, 1.6), (-1.3, 0.8, 1.95), (1.6, 0.72, 1.92)], "iron", 0.04, both=True), bone="body")
    m.add(hull([(-1.35, 0.92, 1.9), (1.65, 0.84, 1.88), (-1.35, 0.9, 2.02), (1.65, 0.82, 2.0), (-1.35, 0.0, 2.68), (1.6, 0.0, 2.56)], "basalt", 0.035, both=True).set(lift=0.04), bone="body")
    m.add(box(3.0, 0.16, 0.12, "brass", 0.025).rot("y", 2.3).move(0.13, 0, 2.6), bone="body")
    m.add(both(box(2.95, 0.05, 0.08, "brass", 0.012).rot("z", -1.5).move(0.15, 0.89, 1.88)), bone="body")
    for i, x in enumerate((-0.95, -0.3, 0.35, 1.0)):   # buttresses, each with its pinnacle
        w = 0.88 - 0.028 * (x + 1)
        m.add(both(hull([(x - 0.1, w - 0.12, 1.05), (x + 0.1, w - 0.12, 1.05), (x - 0.1, w + 0.12, 1.3), (x + 0.1, w + 0.12, 1.3), (x - 0.1, w + 0.12, 2.05), (x + 0.1, w + 0.12, 2.05), (x - 0.1, w - 0.1, 2.12), (x + 0.1, w - 0.1, 2.12), (x, w, 2.46)], "iron", 0.02).set(lift=0.12)), bone="body")
        if i < 3:
            m.add(both(*flames((x + 0.325, w - 0.06, 1.36), 0.3, 0.42)), bone="body")
    # The fire box between the wheels.
    m.add(both(hull([(-0.72, 0.55, 0.52), (0.12, 0.55, 0.52), (-0.72, 0.86, 0.55), (0.12, 0.86, 0.55), (-0.72, 0.86, 1.24), (0.12, 0.86, 1.24), (-0.3, 0.86, 1.4)], "iron", 0.03)), bone="body")
    m.add(both(*flames((-0.3, 0.87, 0.62), 0.52, 0.5)), bone="body")
    # The face: a drum of a helm with a burning slit, jaws of bone under it.
    m.add(lathe([(0.95, 0.66), (1.02, 0.72), (1.2, 0.72), (1.27, 0.66)], 10, "brass", 25, "z").move(2.0, 0, 0).set(lift=-0.05), bone="body")
    m.add(lathe([(0.75, 0.6), (1.75, 0.64), (1.8, 0.7), (1.98, 0.7), (2.05, 0.6), (2.6, 0.16), (2.78, 0.0)], 10, "iron", 25, "z", 0.5).bevel(0.02, 20).move(1.95, 0, 0).set(lift=0.06), bone="body")
    m.add(both(hull([(2.57, 0.06, 1.42), (2.57, 0.07, 1.54), (2.42, 0.42, 1.56), (2.42, 0.42, 1.68), (2.62, 0.07, 1.42), (2.62, 0.08, 1.52), (2.5, 0.42, 1.58), (2.48, 0.42, 1.69)], bevel=0).glow(HOT, RED, (2.6, 0.1, 1.5), 0.45)), bone="body")
    m.add(both(hull([(2.6, 0.03, 1.56), (2.36, 0.5, 1.72), (2.7, 0.04, 1.62), (2.48, 0.54, 1.78), (2.55, 0.03, 1.74), (2.36, 0.48, 1.84)], "iron", 0.02).set(lift=0.12)), bone="body")
    plow = hull([(2.0, 0.92, 0.42), (2.0, 0.85, 0.95), (2.3, 0.0, 1.05), (2.72, 0.0, 0.42), (2.45, 0.55, 0.42), (2.2, 0.5, 1.0)], "iron", 0.035, both=True)
    m.add(plow, bone="body")
    for k in range(5):
        y = (k + 0.35) * 0.19
        a = Vector((2.55 - 0.1 * k, y, 0.5))
        m.add(both(horn([a + Vector((-0.12, 0, 0.36)), a + Vector((0.12, 0.02, 0.22)), a + Vector((0.24, 0.03, -0.06))], 0.09, n=5)), bone="body")
    # Bell tower at the back.
    m.add(hull([(-2.45, 0.66, 0.72), (-1.28, 0.66, 0.72), (-2.4, 0.6, 2.3), (-1.32, 0.6, 2.3)], "iron", 0.045, both=True).set(lift=0.02), bone="tower")
    for z, w in ((1.55, 0.7), (2.3, 0.72)):
        m.add(box(w * 1.92, w * 2.02, 0.11, "brass", 0.025).move(-1.86, 0, z), bone="tower")
    m.add(both(*[box(0.17, 0.17, 0.72, "iron", 0.02).move(x, 0.48, 2.4).set(lift=0.12) for x in (-2.28, -1.44)]), bone="tower")
    m.add(box(0.7, 0.8, 0.1, "ink", 0).move(-1.86, 0, 2.39), bone="tower")
    m.add(lathe([(-0.32, 0.27), (-0.28, 0.28), (-0.1, 0.19), (0.1, 0.15), (0.2, 0.0)], 9, "brass", 30, "z").move(-1.86, 0, 2.86).set(lift=0.1), bone="bell")
    m.add(box(1.24, 1.32, 0.12, "brass", 0.025).move(-1.86, 0, 3.1), bone="tower")
    m.add(hull([(-2.42, 0.6, 3.2), (-1.3, 0.6, 3.2), (-2.2, 0.36, 3.52), (-1.52, 0.36, 3.52), (-1.86, 0.0, 4.35)], both=True, bevel=0.03).team(), bone="tower")
    m.add(both(*flames((-1.86, 0.62, 1.0), 0.34, 0.42)), bone="tower")
    m.add(both(*[horn([(x, 0.56, 3.18), (x * 1.0 + (x + 1.86) * 0.25, 0.72, 3.4), (x + (x + 1.86) * 0.1, 0.72, 3.68)], 0.08, n=5) for x in (-2.38, -1.34)]), bone="tower")
    # A torn cloth of the team's thrown over the nave, a banner over that.
    over = [(1.02, 1.62), (0.98, 1.98), (0.5, 2.36), (0.0, 2.74)]
    for x0, x1 in ((-0.75, 0.62),):
        pts = [(x, q * y, z) for x in (x0, x1) for y, z in over for q in (1, -1)]
        for (ya, za), (yb, zb) in zip(over, over[1:]):
            for q in (1, -1):
                m.add(hull([(x0, q * ya, za), (x1, q * ya, za), (x0, q * yb, zb), (x1, q * yb, zb), (x0, q * ya, za - 0.04), (x1, q * ya, za - 0.04), (x0, q * yb, zb - 0.05), (x1, q * yb, zb - 0.05)], bevel=0).team(), bone="body")
        for k in range(4):
            m.add(both(hull([(x0 + 0.34 * k, 1.03, 1.66), (x0 + 0.34 * k + 0.33, 1.03, 1.66), (x0 + 0.34 * k + 0.16, 1.06, 1.36 - 0.1 * (k % 2)), (x0 + 0.34 * k, 0.99, 1.66), (x0 + 0.34 * k + 0.33, 0.99, 1.66)], bevel=0).team()), bone="body")
    for x in (-0.55, 0.42):
        m.add(both(tube([(x, 0.98, 1.95), (x, 0.52, 2.39), (x, 0.05, 2.76)], [(0.035, 0.02)] * 3, 4, "brass", up=(0, 0, 1))), bone="body")
    # The growth has got in: it has split the roof before the cloth.
    m.add(*gash([(1.5, 0.12, 2.52), (1.25, 0.3, 2.46), (0.95, 0.22, 2.56), (0.72, 0.4, 2.42)], 0.17, (0, 0.5, 1)), bone="body")
    for at, d, l, r in (((1.4, -0.25, 2.42), (0.35, -0.5, 1), 0.62, 0.14), ((1.05, -0.4, 2.35), (-0.1, -0.7, 1), 0.8, 0.17), ((1.15, 0.52, 2.3), (0.15, 0.7, 1), 0.55, 0.13), ((-1.08, 0.55, 2.3), (-0.1, 0.6, 1), 0.65, 0.14), ((-1.05, -0.45, 2.35), (0.1, -0.5, 1), 0.5, 0.12), ((-2.46, 0.3, 1.9), (-1, 0.2, 0.7), 0.34, 0.12)):
        m.add(shard(at, d, l, r), bone="body")
    m.info["stride"] = round(2 * math.pi * 0.62, 2)
    m.info["long"] = 5.6   # from coupling to the foremost tooth

    def turn(t):
        a = 360 * t
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        return {"wheelA": (0, a, 0), "wheelB": (0, a, 0), "wheelC": (0, 2 * a, 0), "rod": dict(p=(0.24 * s, 0, 0.24 * c - 0.24))}

    def idle(t):
        return {"body": dict(p=(0, 0, 0.012 * wave(t, 6))), "bell": (0, 5 * wave(t, 1), 0), "tower": (0.5 * wave(t, 3), 0, 0)}

    def walk(t):
        return {**turn(t), "body": dict(p=(0, 0, 0.018 * wave(t, 4)), r=(0.9 * wave(t, 2), 0.35 * wave(t, 4, 0.2), 0)), "tower": (1.1 * wave(t, 2, -0.1), 0.6 * wave(t, 4), 0), "bell": (9 * wave(t, 2, 0.1), 24 * wave(t, 2), 0)}

    def death(t):
        k = curve(t, (0, 0), (0.35, 0.45), (0.6, 1), (0.7, 0.96), (0.8, 1))
        j = curve(t, (0, 0), (0.18, 1), (0.4, 0))
        return {"body": dict(r=(-24 * k, 7 * k, 5 * k), p=(0.35 * k, 0.35 * k, 0.3 * j - 0.2 * k)), "tower": dict(r=(-46 * curve(t, (0.25, 0), (0.75, 1), (0.85, 0.95), (1, 1)), -12 * k, 0), p=(0, 0, -0.15 * k)), "bell": (60 * wave(t, 3) * (1 - t), 0, 0),
                "wheelA": dict(r=(20 * k, 200 * t, 0), p=(-0.3 * k, 0.1 * k, 0)), "wheelB": dict(r=(-14 * k, 260 * t, 0), p=(0.2 * k, -0.1 * k, 0)), "wheelC": dict(r=(0, 300 * t, 24 * k), p=(0.5 * k, -0.5 * k, -0.2 * k)), "rod": dict(r=(0, 25 * k, 0), p=(0, 0, -0.3 * k))}
    m.clip("idle", 3.0, idle, True)
    m.clip("walk", 2.0, walk, True)
    m.clip("death", 2.0, death)
    m.build()


def freighter():
    m = Model("freighter", "blight")
    m.bone("body", (0, 0, 0.7))
    m.bone("lid", (0.95, 0, 2.3), "body")
    m.bone("gun", (-1.05, 0, 2.35), "body")
    m.bone("eyes", (0, 0, 1.4), "body")
    for n, x in zip("ABCD", (-1.75, -0.85, 0.85, 1.75)):
        m.bone(f"wheel{n}", (x, 0, RAIL + 0.36))
        m.add(wheel(x, 0.36, f"wheel{n}", False))
    m.add(both(box(1.35, 0.1, 0.2, "iron", 0.03).move(-1.3, GAUGE + 0.2, 0.63), box(1.35, 0.1, 0.2, "iron", 0.03).move(1.3, GAUGE + 0.2, 0.63)), bone="body")
    m.add(box(4.3, 1.2, 0.26, "iron", 0.03).move(0, 0, 0.78).set(lift=-0.1), bone="body")
    ends(m, -2.4)
    ends(m, 2.4, False)
    # A riveted barrel of a hull.
    ring = [(0.88, 0.98), (0.99, 1.2), (0.99, 1.75), (0.8, 2.1), (0.42, 2.33), (0, 2.38)]
    m.add(hull([(x, y, z) for x in (-1.95, 1.95) for y, z in ring] + [(x, y * 0.72, 1.0 + (z - 1.0) * 0.8) for x in (-2.14, 2.14) for y, z in ring], "iron", 0.04, both=True, flat=3), bone="body")
    for x in (-1.62, -0.42, 0.34, 1.62):
        band = hull([(x + d, y * 1.045 + 0.02, 1.0 + (z - 1.0) * 1.03 + (0.03 if z > 2 else 0)) for d in (-0.09, 0.09) for y, z in ring], "brass" if x in (-1.62, 1.62) else "rust", 0.02, both=True, flat=3)
        m.add(band, bone="body")
    m.add(both(box(3.96, 0.06, 0.1, "brass", 0.015).move(0, 1.01, 1.12)), bone="body")
    # Cages in the sides: something looks out.
    for x, w in ((-1.02, 0.9), (0.98, 0.94)):
        m.add(both(box(w, 0.05, 0.52, "ink", 0).move(x, 0.995, 1.24), box(w + 0.12, 0.09, 0.08, "rust", 0.015).move(x, 1.01, 1.74), *[box(0.05, 0.05, 0.54, "iron", 0).move(x + (k - 2) * w * 0.22, 1.035, 1.23).set(lift=0.12) for k in range(5)]), bone="body")
        m.add(both(*[eye((x + dx, 1.025, z), (0.055, 0.04), (0, 1, 0)) for dx, z in ((-0.31, 1.52), (-0.19, 1.52), (0.1, 1.4), (0.21, 1.41))]), bone="eyes")
    m.add(both(*[tube([(x, 1.02, z), (x + 0.03, 1.1, z + 0.02), (x + 0.02, 1.1, z - 0.13)], [0.03, 0.028, 0], 4, "old_bone") for x, z in ((-1.34, 1.36), (-1.26, 1.37), (0.72, 1.5), (0.8, 1.51), (1.3, 1.34))]), bone="body")
    # The team's cloth across the middle.
    cloth = [(x, y * 1.075 + 0.02, 1.0 + (z - 1.0) * 1.05 + (0.05 if z > 2 else 0)) for x in (-0.33, 0.25) for y, z in ring[1:]]
    m.add(hull(cloth, bevel=0.012, both=True, flat=3).team(), bone="body")
    for k in range(3):
        m.add(both(hull([(-0.33 + 0.195 * k, 1.1, 1.24), (-0.33 + 0.195 * k + 0.19, 1.1, 1.24), (-0.24 + 0.195 * k, 1.11, 0.94 - 0.08 * (k % 2)), (-0.33 + 0.195 * k, 1.05, 1.24), (-0.33 + 0.195 * k + 0.19, 1.05, 1.24)], bevel=0).team()), bone="body")
    # What it carries has split the hatch and grows out of it.
    m.add(lathe([(-0.08, 0.68), (0.0, 0.74), (0.1, 0.7), (0.1, 0.52), (0.0, 0.5)], 8, "brass", 25, "z", 0.5).move(0.98, 0, 2.33), bone="body")
    m.add(lathe([(0, 0.52), (0.1, 0.4), (0.17, 0.0)], 8, axis="z", turn=0.5).move(0.98, 0, 2.33).glow(CORE, HEX, (0.98, 0, 2.5), 0.42), bone="lid")
    for a, l, r, t in ((20, 0.62, 0.15, 0.55), (95, 0.8, 0.17, 0.5), (165, 0.5, 0.13, 0.7), (230, 0.86, 0.18, 0.45), (305, 0.6, 0.14, 0.6)):
        d = polar(a, t, 1)
        m.add(shard(Vector((0.98, 0, 2.32)) + polar(a, 0.36), d, l, r), bone="lid")
    m.add(hull([(-0.5, -0.42, 0), (0.5, -0.42, 0), (-0.5, 0.42, 0), (0.5, 0.42, 0), (-0.42, -0.34, 0.09), (0.42, -0.34, 0.09), (-0.42, 0.34, 0.09), (0.42, 0.34, 0.09)], "rust", 0.02).rot("y", 48).rot("z", 24).move(0.2, 0.42, 2.66).set(lift=0.05), bone="body")
    # A look-out's cupola with bolts of bone.
    m.add(lathe([(-0.06, 0.56), (0.08, 0.56), (0.1, 0.46)], 9, "brass", 25, "z").move(-1.05, 0, 2.34), bone="body")
    m.add(lathe([(0.02, 0.46), (0.3, 0.42), (0.46, 0.26), (0.52, 0)], 9, "iron", 25, "z").bevel(0.015).move(-1.05, 0, 2.36).set(lift=0.08), bone="gun")
    m.add(hull([(-0.64, 0.2, 2.52), (-0.64, 0.2, 2.62), (-0.6, 0.0, 2.52), (-0.6, 0.0, 2.62), (-0.72, 0.3, 2.53), (-0.72, 0.3, 2.62)], bevel=0, both=True).glow(HOT, RED, (-0.6, 0, 2.57), 0.3), bone="gun")
    m.add(both(horn([(-1.1, 0.4, 2.52), (-1.08, 0.66, 2.7), (-0.98, 0.7, 2.98)], 0.1, n=6)), bone="gun")
    for at, d, l, r in (((-1.8, 0.5, 2.1), (-0.6, 0.7, 1), 0.42, 0.12), ((-1.75, -0.3, 2.28), (-0.6, -0.3, 1), 0.5, 0.13)):
        m.add(shard(at, d, l, r), bone="body")
    m.info["stride"] = round(2 * math.pi * 0.36, 2)
    m.info["long"] = 4.8   # from coupling to coupling

    def idle(t):
        blink = curve(t, (0.4, 1), (0.43, 0.05), (0.46, 1))
        return {"body": dict(p=(0, 0, 0.008 * wave(t, 4))), "gun": (0, 0, 24 * wave(t)), "lid": dict(s=1 + 0.03 * wave(t, 2)), "eyes": dict(s=(1, 1, blink), p=(0.03 * wave(t, 2), 0, 0.16 * (1 - blink)))}

    def walk(t):
        return {**{f"wheel{n}": (0, 360 * t, 0) for n in "ABCD"}, "body": dict(p=(0, 0, 0.016 * wave(t, 2)), r=(1.2 * wave(t, 1), 0.4 * wave(t, 2, 0.2), 0)), "gun": (0, 0, 12 * wave(t)), "lid": dict(s=1 + 0.02 * wave(t, 2)), "eyes": dict(p=(0.02 * wave(t, 2), 0, 0))}

    def death(t):
        k = curve(t, (0, 0), (0.35, 0.4), (0.62, 1), (0.72, 0.95), (0.82, 1))
        go = curve(t, (0, 0), (0.12, 1.5), (0.3, 1.1), (1, 0.7))
        return {"body": dict(r=(33 * k, -5 * k, -6 * k), p=(0, -0.4 * k, 0.35 * curve(t, (0, 0), (0.18, 1), (0.4, 0)) - 0.15 * k)), "lid": dict(s=max(0.7, go)), "gun": dict(p=(-0.5 * k, -0.2 * k, 0.4 * curve(t, (0, 0), (0.2, 1), (0.6, 0)) - 0.1 * k), r=(40 * k, -30 * k, 0)),
                "eyes": dict(s=0.01), **{f"wheel{n}": dict(r=(q * 16 * k, 160 * t, q * 10 * k), p=(q * 0.12 * k, q * 0.2 * k, 0)) for n, q in zip("ABCD", (-1, 1, -1, 1))}}
    m.clip("idle", 3.6, idle, True)
    m.clip("walk", 1.2, walk, True)
    m.clip("death", 1.8, death)
    m.build()


def pole(m, at, h, bone, w=0.4, l=0.62, lean=(0, 0, 1), turn=0.0):
    """A crooked stake with a rag in the team's colour."""
    a, d = Vector(at), Vector(lean).normalized()
    top = a + d * h
    m.add(tube([a, a + d * h * 0.5 + Vector((0.03, 0.02, 0)), top + d * 0.12], [0.055, 0.045, 0.03], 5, "old_bone"), bone=bone)
    rag = slab([(-w / 2, 0), (w / 2, 0.02), (w * 0.58, -l * 0.7), (w * 0.2, -l * 0.55), (0, -l), (-w * 0.25, -l * 0.62), (-w * 0.55, -l * 0.85)], 0.035, bevel=0).rot("x", -16).rot("z", turn)
    m.add(tube([Vector((-w * 0.62, 0, 0)), Vector((w * 0.62, 0, 0))], [0.03, 0.03], 5, "old_bone").rot("z", turn).move(*(top - d * 0.02)), bone=bone)
    m.add(rag.move(*(top - d * 0.03 + Vector((0, 0, 0)))).team(), bone=bone)


def put_in(p, k):
    """Draws a part in toward the middle, so that all of it fits its plot."""
    p.scale(k, k, 1)
    if p.mat == "glow":
        old = p.flat_glow
        p.flat_glow = lambda q: old((q[0] / k, q[1] / k, q[2]))


def fit(m, k):
    for p in m.parts:
        put_in(p, k)
    m.bones = {n: ((x * k, y * k, z), up) for n, ((x, y, z), up) in m.bones.items()}


def facing(parts):
    """What looks at -y, with its image on the other side (x to -x), as `both` does for what looks at +x."""
    out = []
    for p in parts:
        q = p.copy().scale(-1, 1, 1)
        if p.bone.endswith(".L"):
            q.bone = p.bone[:-2] + ".R"
        if p.mat == "glow":
            q.flat_glow = lambda v, old=p.flat_glow: old((-v[0], v[1], v[2]))
        out += [p, q]
    return out


def wound():
    m = Model("wound", "blight")
    m.bone("rim", (0, 0, 0))
    m.bone("swirl", (0, 0, 0.2))
    m.bone("core", (0, 0, 0.25))
    m.bone("teeth", (0, 0, 0.3))
    feel = ((12, 1.0), (62, 0.85), (118, 1.1), (170, 0.9), (232, 1.05), (292, 0.9), (335, 0.8))
    for i, (a, _) in enumerate(feel):
        m.bone(f"arm{i}", polar(a, 1.45, 0.35)[:])
        m.bone(f"hand{i}", polar(a + 12, 1.62, 0.85)[:], f"arm{i}")
    rnd = random.Random(17)
    # The land lifted and broken round it, a lip of wet violet flesh on that.
    for k in range(15):
        a = k * 24 + rnd.uniform(-5, 5)
        r, s = 1.58 + 0.1 * (k % 2), rnd.uniform(0.7, 1.1)
        m.add(hull([p for q in ((-0.34, -0.3), (0.34, -0.26), (0.3, 0.34), (-0.28, 0.36)) for p in ((q[1], q[0], -0.05), (q[1] * 0.6 + 0.08, q[0] * 0.7, 0.42 * s))], "basalt", 0.035).rot("y", 24).rot("z", a).move(*polar(a, r)).set(lift=0.05), bone="rim")
    for k in range(9):   # slabs thrown up like broken teeth
        a = k * 40 + 14 + rnd.uniform(-8, 8)
        h = rnd.uniform(0.55, 1.05)
        m.add(hull([(0, -0.22, 0), (0, 0.24, 0), (0.16, -0.18, 0), (0.18, 0.2, 0), (0.3, -0.1, h * 0.75), (0.34, 0.03, h), (0.42, 0.0, h * 0.7)], "basalt", 0.025).rot("z", a).move(*polar(a, 1.38 if h > 0.8 else 1.5, 0)).set(lift=0.1), bone="rim")
    n = 22
    lip = []
    for j, (r, z) in enumerate(((1.5, 0.12), (1.42, 0.46), (1.2, 0.56), (0.98, 0.4), (0.9, 0.1))):
        for k in range(n):
            w = 1 + 0.07 * math.sin(k * 3.1) + 0.05 * math.sin(k * 5.3)
            p = polar(360 * k / n, r * (1 + (w - 1) * (0.6 if j in (0, 4) else 1)), z * (w if j in (1, 2) else 1))
            lip.append(p[:])
    faces = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(4) for k in range(n)]
    m.add(Part(lip, faces, "violet", 40).set(lift=-0.05, noise=0.09), bone="rim")
    # Into the deep: dark, a slow whirl of acid light, a white heart.
    m.add(lathe([(0.1, 1.0), (0.14, 1.0), (0.12, 0.0)], 20, "ink", 30, "z"), bone="rim")
    for arm in range(3):
        for wide, z, hot in ((1.0, 0.19, False), (0.5, 0.215, True)):
            top, k0 = [], 9
            for k in range(k0 + 1):
                t = k / k0
                a, r = 120 * arm + 205 * t, 0.1 + 0.86 * t
                w = 0.22 * wide * math.sin(math.pi * min(1, 0.25 + 0.75 * t)) + 0.01
                top += [polar(a, r - w * 0.7, z)[:], polar(a + (4 if hot else 0), r + w * 0.7, z)[:]]
            f = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(k0)]
            p = Part(top, f, smooth=60)
            p.glow(PUS if hot else "#a8ee3a", ACID if hot else "#1d5a2a", (0, 0, z), 0.95)
            m.add(p, bone="swirl")
    m.add(lathe([(0.2, 0.42), (0.27, 0.3), (0.29, 0.0)], 12, axis="z").glow("#e6ff70", ACID, (0, 0, 0.28), 0.42), lathe([(0.27, 0.22), (0.34, 0.12), (0.36, 0)], 10, axis="z").glow("#ffffff", PUS, (0, 0, 0.36), 0.24), bone="core")
    for k in range(13):   # bone teeth round the mouth
        a = k * 360 / 13 + rnd.uniform(-5, 5)
        l = rnd.uniform(0.8, 1.15)
        m.add(horn([polar(a, 1.14, 0.42), polar(a, 0.94, 0.42 + 0.28 * l), polar(a, 0.66, 0.4 + 0.3 * l)], 0.085, n=5), bone="teeth")
    for a, s in ((38, 0.2), (95, 0.15), (145, 0.18), (205, 0.16), (262, 0.21), (318, 0.15)):
        m.add(*boil(polar(a, 1.28, 0.46), s, polar(a, 0.25, 1), n=8), bone="rim")
    # Feelers that reach out of it.
    for i, (a, l) in enumerate(feel):
        p = [polar(a, 1.25, 0.3), polar(a + 3, 1.42, 0.62 * l), polar(a + 12, 1.6, 0.92 * l), polar(a + 26, 1.8, 1.0 * l), polar(a + 40, 1.88, 0.72 * l), polar(a + 50, 1.72, 0.5 * l)]
        m.add(tube(p[:3] + [p[2].lerp(p[3], 0.2)], [0.17, 0.15, 0.125, 0.115], 7, "violet", smooth=50).set(lift=0.08), bone=f"arm{i}")
        m.add(tube(p[2:], [0.125, 0.1, 0.07, 0], 7, "violet", smooth=50).set(lift=0.13), bone=f"hand{i}")
    for a, r in ((78, 1.72), (190, 1.7), (278, 1.72), (352, 1.72)):
        q = polar(a, r)
        pole(m, q, 0.95 + 0.1 * (a % 3), "rim", 0.4, 0.55, (q.x * 0.1, q.y * 0.1, 1), 12 * math.sin(a))

    fit(m, 0.945)

    def move(t, k=1.0):
        d = {"swirl": (0, 0, 120 * t), "core": dict(s=1 + 0.12 * wave(t, 3)), "teeth": dict(s=(1 + 0.03 * wave(t, 3), 1 + 0.03 * wave(t, 3), 1))}
        for i, (a, _) in enumerate(feel):
            x = polar(a + 90, 1)
            s = wave(t, 1 + i % 2, i * 0.23)
            d[f"arm{i}"] = (x.x * 9 * s, x.y * 9 * s, 8 * wave(t, 1, i * 0.37))
            d[f"hand{i}"] = (x.x * 15 * wave(t, 1 + i % 2, i * 0.23 - 0.15), x.y * 15 * wave(t, 1 + i % 2, i * 0.23 - 0.15), 14 * wave(t, 1, i * 0.37 - 0.15))
        return d

    def death(t):   # it closes
        k = curve(t, (0, 0), (0.25, -0.12), (0.75, 1), (1, 1))
        s = max(0.02, 1 - 0.98 * max(0, k)) + max(0, -k)
        d = {"swirl": dict(r=(0, 0, 700 * t), s=s), "core": dict(s=max(0.01, curve(t, (0, 1), (0.6, 1.8), (0.8, 0)))), "teeth": dict(s=(1 - 0.75 * max(0, k), 1 - 0.75 * max(0, k), 1), p=(0, 0, -0.35 * max(0, k))), "rim": dict(s=(1 - 0.12 * max(0, k), 1 - 0.12 * max(0, k), 1 - 0.55 * max(0, k)))}
        for i, (a, _) in enumerate(feel):
            x = polar(a + 90, 1) * 70 * k
            d[f"arm{i}"] = dict(r=(x.x, x.y, 0), p=(0, 0, -0.35 * max(0, k)))
            d[f"hand{i}"] = (x.x * 0.4, x.y * 0.4, 40 * k)
        return d
    m.clip("idle", 6, move, True)
    m.clip("death", 1.8, death)
    m.build()


def dragon_nest():
    m = Model("dragon_nest", "blight")
    m.bone("rocks", (0, 0, 0))
    m.bone("horns", (0, 0, 0.6))
    m.bone("fire", (0, 0, 0))
    eggs = (((0.0, -0.35, 2.0), 0.72, 1.0, (4, -3)), ((-1.02, -0.1, 1.72), 0.5, 0.72, (10, -14)), ((0.98, -0.25, 1.72), 0.52, 0.74, (8, 13)), ((-0.55, 0.78, 1.9), 0.52, 0.78, (-14, -8)), ((0.62, 0.72, 1.9), 0.5, 0.74, (-12, 10)))
    for i, (at, *_) in enumerate(eggs):
        m.bone(f"egg{i}", (at[0], at[1], 1.5))
    rnd = random.Random(23)
    # Two rings of black rock with fire between the stones.
    m.add(lathe([(0.02, 1.98), (0.6, 1.88), (1.15, 1.58), (1.5, 1.2), (1.42, 0.0)], 22, axis="z", smooth=50).glow("#ffb040", "#e03804", (0, 0, 1.6), 1.7), bone="fire")
    for n, r, z, s, tall in ((16, 1.9, 0.38, 0.5, 0.6), (15, 1.63, 1.02, 0.45, 0.45), (12, 1.25, 1.5, 0.43, 0.34)):
        for k in range(n):
            a = 360 / n * (k + 0.5 * (z > 1 and z < 1.2)) + rnd.uniform(-3, 3)
            q = polar(a, r, z)
            w = s * rnd.uniform(0.92, 1.1)
            p = rock((0, 0, 0), (0.38, w, tall * rnd.uniform(0.9, 1.08)), int(z * 100) + k, "basalt", 0.045, 13).rot("y", -22 if z > 0.9 else -8).rot("z", a)
            m.add(p.move(*q).set(lift=0.06 + rnd.uniform(-0.06, 0.06)), bone="rocks")
    m.add(lathe([(1.35, 1.15), (1.55, 1.0), (1.5, 0.0)], 14, "rag", 30, "z").set(lift=-0.1), bone="rocks")
    # The eggs: the great one is splitting.
    for i, (at, r, h, lean) in enumerate(eggs):
        e = lathe([(-h * 0.8, 0), (-h * 0.62, r * 0.62), (-h * 0.2, r * 0.98), (h * 0.18, r * 0.9), (h * 0.6, r * 0.58), (h * 0.9, r * 0.22), (h, 0)], 11, "egg", 60, "z", i * 0.3)
        spots = []
        parts = [e.set(lift=-0.02 if i else 0.03, noise=0.07)]
        tree = BVHTree.FromPolygons([tuple(p) for p in e.v], e.f)
        for path, w in ((((-100, 70), (-80, 42), (-104, 22), (-82, 0), (-98, -18)), 0.1), (((-80, 42), (-48, 32), (-30, 12)), 0.075), (((-104, 22), (-136, 24), (-150, 4)), 0.07), (((60, 78), (30, 52), (48, 30), (20, 12)), 0.075)):
            if i and w > 0.09:
                w = 0.075
            pts = []
            for a, el in path:
                d = polar(a, math.cos(math.radians(el)), math.sin(math.radians(el)))
                pts.append(tree.ray_cast(d * 3, -d)[0] + d * 0.006)
            nrm = sum((p.normalized() for p in pts), Vector()).normalized()
            g = tube(pts, [0] + [(w * r * 0.95, w * 0.3)] * (len(pts) - 2) + [0], 5, up=nrm)
            parts.append(g.glow(CORE, HEX, pts[1][:], r * 1.3))
        for k in range(7):
            a, el = rnd.uniform(0, 360), rnd.uniform(-10, 65)
            d = polar(a, math.cos(math.radians(el)), math.sin(math.radians(el)))
            c = tree.ray_cast(d * 3, -d)[0]
            parts.append(lathe([(0, r * 0.13), (0.02, r * 0.1)], 5, "violet", axis="x").aim(d).move(*c))
        for p in parts:
            old, back = p.flat_glow, p.v.copy()
            p.rot("x", lean[0]).rot("y", lean[1]).move(*at)
            if p.mat == "glow":
                look = {tuple(np.round(b, 5)): old(a) for a, b in zip(back, p.v)}
                p.flat_glow = lambda q, look=look: look[tuple(np.round(q, 5))]
            m.add(p, bone=f"egg{i}")
    # Horns: two that rise over it all, two that close before it, ribs behind.
    for q in (-1, 1):
        m.add(tube([(1.45 * q, -1.45, 0.3), (2.0 * q, -1.55, 0.75), (2.25 * q, -1.45, 1.6), (2.15 * q, -1.25, 2.6), (1.85 * q, -1.05, 3.5)], [0.3, 0.32, 0.25, 0.16, 0], 8, "old_bone", smooth=45).set(lift=0.05), bone="horns")
        m.add(tube([(1.35 * q, 1.2, 1.0), (1.95 * q, 1.4, 1.5), (2.15 * q, 1.45, 2.4), (1.85 * q, 1.35, 3.3), (1.35 * q, 1.2, 4.0)], [0.27, 0.28, 0.22, 0.14, 0], 8, "old_bone", smooth=45), bone="horns")
        m.add(tube([(2.15 * q, -0.85, 0.22), (2.0 * q, -1.75, 0.3), (1.35 * q, -2.25, 0.3), (0.55 * q, -2.42, 0.38), (-0.12 * q, -2.3, 0.72)], [0.26, 0.29, 0.24, 0.15, 0], 8, "old_bone", smooth=45).set(lift=0.04), bone="horns")
        m.add(lathe([(-0.12, 0.3), (-0.08, 0.34), (0.08, 0.34), (0.12, 0.3)], 8, "iron", 25).aim((0.25 * q, 0.1, 0.9)).move(2.16 * q, -1.5, 1.25), bone="horns")
        # Hides of the team's colour hang over the wall.
        for a, w, l in ((-90 + q * 38, 0.8, 1.15), (90 - q * 68, 0.85, 1.1), (90 - q * 22, 0.7, 1.0)):
            strip = []
            for r, z, k in ((1.42, 1.86, 0.7), (1.86, 1.5, 0.9), (2.16, 1.0, 1.0), (2.36, 1.62 - l, 0.8)):
                strip.append((r, z, k * w / 2))
            v = [p for r, z, k in strip for p in ((r, -k, z), (r + 0.05, 0, z + 0.03), (r, k, z))]
            v[9], v[11] = (v[9][0] + 0.02, v[9][1], v[9][2] + 0.22), (v[11][0], v[11][1], v[11][2] + 0.12)
            f = [(3 * j + c, 3 * j + 3 + c, 3 * j + 4 + c, 3 * j + 1 + c) for j in range(3) for c in (0, 1)]
            p = Part(v + [(x - 0.07, y, z - 0.03) for x, y, z in v], f + [tuple(12 + i for i in g[::-1]) for g in f] + [(3 * j, 3 * j + 12, 3 * j + 15, 3 * j + 3) for j in range(3)] + [(3 * j + 2, 3 * j + 5, 3 * j + 17, 3 * j + 14) for j in range(3)] + [(9, 21, 22, 10), (10, 22, 23, 11)], smooth=25)
            m.add(p.rot("z", a).team(), bone="rocks")
            for y in (-w * 0.3, w * 0.3):
                m.add(horn([Vector((1.5, y, 1.76)), Vector((1.66, y, 1.98)), Vector((1.76, y * 1.05, 2.22))], 0.085, n=5).rot("z", a), bone="rocks")
    # Growth between the stones.
    for a, r, z, l, s in ((-90, 1.96, 0.9, 0.7, 0.17), (-104, 1.86, 1.25, 0.5, 0.13), (-74, 1.9, 1.1, 0.55, 0.14), (2, 1.9, 1.25, 0.75, 0.17), (16, 2.0, 0.95, 0.5, 0.13), (178, 1.9, 1.25, 0.7, 0.17), (163, 2.0, 1.0, 0.5, 0.14), (90, 1.75, 1.5, 0.8, 0.18), (76, 1.8, 1.4, 0.5, 0.13)):
        m.add(shard(polar(a, r, z), polar(a, 0.75, 1), l, s), bone="rocks")

    def idle(t):
        d = {"fire": dict(s=(1 + 0.006 * wave(t, 3), 1 + 0.006 * wave(t, 3), 1))}
        for i in range(5):
            b = max(0.0, wave(t, 2, i * 0.21)) ** 3   # each knocks from within in its turn
            d[f"egg{i}"] = dict(r=(3 * b * wave(t, 14), 3 * b * wave(t, 12, 0.2), 0), s=1 + 0.02 * wave(t, 2, i * 0.21))
        return d

    def death(t):
        k = curve(t, (0.1, 0), (1, 1)) ** 1.3
        d = {"rocks": dict(p=(0, 0, -0.5 * k), s=(1 + 0.04 * k, 1 + 0.04 * k, 1 - 0.45 * k), r=(3 * k, -3 * k, 0)), "fire": dict(s=(1 - 0.1 * k, 1 - 0.1 * k, max(0.05, 1 - 0.95 * k))), "horns": dict(p=(0, 0, -0.7 * k), r=(6 * k, 5 * k, 0), s=(1, 1, 1 - 0.35 * k))}
        for i, (at, *_ ) in enumerate(eggs):
            b = curve(t, (0.1 + 0.07 * i, 1), (0.2 + 0.07 * i, 1.18), (0.34 + 0.07 * i, 0.5), (1, 0.4))
            d[f"egg{i}"] = dict(s=(b, b, b * (1 - 0.5 * k)), p=(0, 0, -0.9 * k), r=(at[1] * -30 * k, at[0] * 30 * k, 0))
        return d
    m.clip("idle", 6, idle, True)
    m.clip("death", 2.0, death)
    m.build()


def tiles(m, bone, corners, rows, cols, ramp=None, holes=(), seed=1):
    """A roof's face laid with tiles: corners are its eave from left to right, then its top from left to right."""
    a, b, c, d = [Vector(p) for p in corners]
    n = (b - a).cross(c - a).normalized()
    rnd = random.Random(seed)
    m.add(hull([p - n * k for p in (a, b, c, d) for k in (0.02, 0.1)], "plank", 0).set(lift=-0.25), bone=bone)
    for r in range(rows):
        v0, v1 = r / rows, min(1.02, (r + 1.3) / rows)
        l0, r0, l1, r1 = a.lerp(c, v0), b.lerp(d, v0), a.lerp(c, v1), b.lerp(d, v1)
        k = max(1, round(cols * (r0 - l0).length / (b - a).length))
        off = 0.5 / k if r % 2 else 0.0
        for i in range(k + (1 if r % 2 else 0)):
            u0, u1 = max(0, i / k - off), min(1, (i + 1) / k - off)
            if (r, i) in holes or u1 - u0 < 0.02:
                continue
            g = 0.012
            low, top = n * rnd.uniform(0.055, 0.1), n * 0.015
            q = [l0.lerp(r0, u0 + g) + low, l0.lerp(r0, u1 - g) + low, l1.lerp(r1, u0 + g) + top, l1.lerp(r1, u1 - g) + top]
            down = (a - c).normalized() * rnd.uniform(-0.02, 0.05)
            q[0] += down
            q[1] += down
            p = Part([x[:] for x in q] + [(x - n * 0.06)[:] for x in q], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (0, 2, 6, 4), (1, 5, 7, 3)], ramp or "white", 20)
            p.set(lift=rnd.uniform(-0.12, 0.08), noise=0.03)
            m.add(p if ramp else p.team(), bone=bone)


def pane(at, w, h, n, boards=2, seed=1, hot=PUS, cold=ACID):
    """A window with sickly light behind boards."""
    rnd = random.Random(seed)
    turn = math.degrees(math.atan2(n[1], n[0])) + 90
    parts = [box(w + 0.12, 0.07, h + 0.12, "plank", 0.012).move(0, 0, -0.06).set(lift=-0.15), box(w, 0.1, h, bevel=0).glow(hot, cold, (*at[:2], at[2] + h / 2), w * 0.8)]
    parts += [box(w * 1.25, 0.05, 0.075, "plank", 0.01).rot("y", rnd.uniform(-24, 24)).move(0, -0.075, h * (0.25 + 0.5 * k)).set(lift=0.1) for k in range(boards)]
    return [p.rot("z", turn).move(*at) for p in parts]


def root_(path, r, bone="house"):
    """Violet growth creeping over a wall."""
    k = len(path)
    return tube(path, [r * (1 - 0.8 * i / (k - 1)) for i in range(k - 1)] + [0], 6, "violet", smooth=45).set(lift=0.05).on(bone)


def tavern():
    m = Model("tavern", "blight")
    m.bone("house", (0, 0, 0))
    m.bone("roof", (0, 0, 1.6), "house")
    m.bone("sign", (1.3, -1.06, 1.62), "house")
    m.bone("grow", (0.55, -0.3, 2.1), "roof")
    rnd = random.Random(31)
    m.add(box(2.5, 2.3, 0.16, "basalt", 0.04).set(lift=0.05), bone="house")
    m.add(box(2.25, 2.0, 0.85, "rock", 0.04, (0.97, 0.97)).set(lift=-0.16), bone="house")
    for q, x, z, w in ((-1, -0.95, 0.1, 0.36), (-1, 0.98, 0.12, 0.3), (-1, 0.9, 0.42, 0.42), (-1, -0.98, 0.42, 0.3), (1, 0.4, 0.2, 0.4), (1, -0.5, 0.45, 0.4)):
        m.add(box(w, 0.14, 0.26, "rock", 0.03).move(x, q * 1.0, z).set(lift=rnd.uniform(-0.15, 0.02)), bone="house")
    for q in (1, -1):
        for y, z, w in ((-0.7, 0.15, 0.4), (0.1, 0.4, 0.45), (0.7, 0.12, 0.34)):
            m.add(box(0.14, w, 0.26, "rock", 0.03).move(q * 1.12, y, z).set(lift=rnd.uniform(-0.15, 0.02)), bone="house")
    # The timbered floor, wider than what bears it.
    m.add(box(2.4, 2.16, 0.78, "fur", 0.02).move(0, 0, 0.88).set(lift=0.06), bone="house")
    m.add(box(2.62, 2.38, 0.15, "plank", 0.03).move(0, 0, 0.8).set(lift=0.05), bone="house")
    for x in (-1.2, -0.42, 0.42, 1.2):
        m.add(both(box(0.15, 0.13, 0.72, "plank", 0.02).move(x, 1.08, 0.92).set(lift=0.05)), bone="house")
    for y in (-0.36, 0.36):
        m.add(box(0.13, 0.14, 0.72, "plank", 0.02).move(1.2, y, 0.92), box(0.13, 0.14, 0.72, "plank", 0.02).move(-1.2, y, 0.92), bone="house")
    for i, x in enumerate((-0.81, 0.0, 0.81)):
        m.add(*pane((x, -1.09, 1.08), 0.42, 0.36, (0, -1, 0), 2 - (i == 1), i + 3), bone="house")
    for i, y in enumerate((-0.7, 0.72)):
        m.add(*pane((1.21, y, 1.08), 0.36, 0.36, (1, 0, 0), 1, i + 9), *pane((-1.21, y, 1.08), 0.36, 0.36, (-1, 0, 0), 2, i + 12), bone="house")
    m.add(*pane((-0.72, -1.0, 0.32), 0.36, 0.28, (0, -1, 0), 1, 20), bone="house")
    # The door stands open; nobody has come out for a while.
    m.add(slab([(-0.3, 0), (0.3, 0), (0.3, 0.5), (0.16, 0.7), (-0.16, 0.7), (-0.3, 0.5)], 0.12, "plank", 0.02).scale(1.25, 1, 1.1).move(0.12, -1.02, 0), bone="house")
    m.add(slab([(-0.27, 0), (0.27, 0), (0.27, 0.5), (0.15, 0.68), (-0.15, 0.68), (-0.27, 0.5)], 0.16, bevel=0).move(0.12, -1.04, 0.02).glow(PUS, ACID, (0.12, -1.1, 0.1), 0.62), bone="house")
    m.add(slab([(0, 0), (0.5, 0), (0.5, 0.52), (0.3, 0.68), (0, 0.62)], 0.07, "plank", 0.015).rot("z", -112).move(-0.17, -1.1, 0.02).set(lift=0.06), bone="house")
    m.add(lathe([(0, 0.17), (0.16, 0.22), (0.3, 0.22), (0.46, 0.17), (0.46, 0.0)], 9, "plank", 25, "z").move(0.86, -1.24, 0), lathe([(0.1, 0.2), (0.15, 0.235), (0.2, 0.2)], 9, "iron", 25, "z").move(0.86, -1.24, 0), bone="house")
    m.add(*boil((0.86, -1.24, 0.42), 0.12, n=7), bone="house")
    # A hipped roof in the team's colour, with a hole that the growth has made.
    e, z0, z1 = (1.5, 1.36), 1.52, 2.72
    r = 0.46
    c = [(-e[0], -e[1], z0), (e[0], -e[1], z0), (e[0], e[1], z0), (-e[0], e[1], z0)]
    tl, tr = (-r, 0, z1), (r, 0, z1)
    tiles(m, "roof", (c[0], c[1], tl, tr), 5, 8, holes=((2, 5), (3, 3), (2, 4), (1, 6), (3, 4), (1, 5)), seed=2)
    tiles(m, "roof", (c[1], c[2], tr, tr), 5, 7, holes=((3, 1),), seed=3)
    tiles(m, "roof", (c[2], c[3], tr, tl), 5, 8, holes=((1, 2),), seed=4)
    tiles(m, "roof", (c[3], c[0], tl, tl), 5, 7, holes=((2, 1), (2, 2)), seed=5)
    m.add(box(1.12, 0.2, 0.12, "brass", 0.03).move(0, 0, 2.7), bone="roof")
    m.add(both(horn([(0.5, 0.0, 2.76), (0.72, 0.03, 2.9), (0.76, 0.02, 3.16)], 0.09, n=5)), horn([(-0.5, 0.0, 2.76), (-0.72, 0, 2.9), (-0.76, 0, 3.16)], 0.09, n=5), bone="roof")
    m.add(box(0.36, 0.36, 1.0, "rock", 0.03).move(0.75, 0.62, 1.95).set(lift=-0.12), box(0.46, 0.46, 0.13, "rock", 0.03).move(0.75, 0.62, 2.9), box(0.22, 0.22, 0.05, bevel=0).move(0.75, 0.62, 3.02).glow(PUS, ACID, (0.75, 0.62, 3.05), 0.16), bone="roof")
    m.add(*[p.on("grow") for p in boil((0.5, -0.66, 2.14), 0.27, (0.1, -0.75, 0.9), CORE, HEX, n=10)])
    for at, d, l, s in (((0.32, -0.5, 2.24), (-0.4, -0.5, 1), 0.7, 0.15), ((0.72, -0.5, 2.2), (0.45, -0.4, 1), 0.85, 0.17), ((0.78, -0.88, 1.9), (0.5, -1, 0.7), 0.5, 0.13), ((0.24, -0.9, 1.92), (-0.4, -1, 0.7), 0.42, 0.12), ((0.52, -0.34, 2.38), (0.05, 0.1, 1), 0.6, 0.14)):
        m.add(shard(at, d, l, s), bone="grow")
    m.add(root_([(0.78, -1.15, 1.62), (1.02, -1.28, 1.2), (1.1, -1.2, 0.7), (1.25, -1.18, 0.25), (1.4, -1.3, 0.04)], 0.13), root_([(0.2, -1.25, 1.6), (0.33, -1.24, 1.2), (0.42, -1.16, 0.82), (0.55, -1.14, 0.4)], 0.1),
          root_([(-1.32, 0.5, 1.5), (-1.32, 0.35, 1.0), (-1.24, 0.1, 0.5), (-1.38, -0.05, 0.03)], 0.12), root_([(1.28, 0.2, 1.5), (1.33, 0.05, 1.0), (1.24, -0.2, 0.5), (1.4, -0.35, 0.03)], 0.11))
    for at, d, l in (((-1.25, 0.55, 0.0), (-0.4, 0.3, 1), 0.42), ((1.3, 0.6, 0.0), (0.4, 0.3, 1), 0.5), ((-1.15, -1.22, 0), (-0.3, -0.3, 1), 0.36)):
        m.add(shard(at, d, l, 0.12), bone="house")
    # The sign on its arm: a mug, cracked.
    m.add(box(0.1, 0.62, 0.08, "iron", 0.01).move(1.3, -1.12, 1.6), bone="house")
    m.add(box(0.07, 0.4, 0.4, "brass", 0.02).move(1.3, -1.22, 1.12), box(0.1, 0.2, 0.2, "ink", 0).move(1.3, -1.22, 1.2), bone="sign")

    fit(m, 0.955)

    def idle(t):
        b = wave(t, 2)
        return {"sign": (0, 13 * wave(t, 2), 0), "grow": dict(s=(1 + 0.04 * b, 1 + 0.04 * b, 1 + 0.05 * b)), "roof": (0.35 * wave(t), 0, 0)}
    m.clip("idle", 4, idle, True)
    m.clip("death", 1.7, fall({"sign": (0, 0, 120)}))
    m.build()


def fall(more):
    """A house coming down: the walls sink, the roof slides off them."""
    def death(t):
        k = curve(t, (0, 0), (0.75, 1), (0.82, 0.97), (1, 1))
        s = curve(t, (0, 0), (0.15, 1), (0.3, 0.4), (1, 0)) * wave(t, 9)
        return {"house": dict(p=(0.03 * s, 0, -0.35 * k), s=(1 + 0.05 * k, 1 + 0.05 * k, 1 - 0.55 * k), r=(1.2 * s, -4 * k, 0)), "roof": dict(r=(9 * k, -13 * k, 5 * k), p=(0.12 * k, -0.12 * k, -0.1 * k)), "grow": dict(s=max(0.05, curve(t, (0, 1), (0.3, 1.35), (0.7, 0.4)))),
                **{b: tuple(k * x for x in r) for b, r in more.items()}}
    return death


def gear(r, teeth, thick, ramp="brass", hole=0.3):
    """A toothed wheel or a saw in x and z."""
    o = []
    for k in range(teeth):
        for d, q in ((0, 0.8), (0.3, 1.0), (0.55, 1.0), (0.8, 0.8)):
            a = 2 * math.pi * (k + d) / teeth
            o.append((r * q * math.cos(a), r * q * math.sin(a)))
    return slab(o, thick, ramp, 0.012)


def chop_shop():
    m = Model("chop_shop", "blight")
    m.bone("house", (0, 0, 0))
    m.bone("roof", (0, 0, 1.7), "house")
    m.bone("gear", (-1.2, -1.36, 1.45), "house")
    m.bone("saw", (-0.1, -1.0, 0.62), "house")
    m.bone("grow", (0.75, 0.3, 2.2), "roof")
    m.add(box(2.7, 2.5, 0.12, "plank", 0.03).set(lift=-0.12), bone="house")
    m.add(box(2.3, 1.5, 1.55, "plank", 0.03).move(0.05, 0.32, 0.1).set(lift=-0.2), bone="house")
    for k in range(7):   # boards of the back and the sides
        m.add(box(0.3, 0.08, 1.45 + 0.09 * k, "plank", 0.015).move(-1.0 + 0.35 * k, 1.1, 0.12).set(lift=(-0.1, 0.02, -0.05)[k % 3]), bone="house")
    for q in (1, -1):
        for k in range(4):
            m.add(box(0.08, 0.34, 1.5 + 0.55 * (q > 0), "plank", 0.015).move(0.06 + q * 1.18, -0.24 + 0.39 * k, 0.12).set(lift=(-0.08, 0.03, -0.03)[k % 3]), bone="house")
    for x, h in ((-1.15, 1.55), (0.42, 1.98), (1.24, 2.2)):   # posts of the open front
        m.add(box(0.17, 0.17, h, "plank", 0.025).move(x, -1.08, 0.08).set(lift=0.1), bone="house")
    m.add(box(2.62, 0.16, 0.16, "plank", 0.03).move(0.05, -1.08, 1.32).set(lift=0.12), bone="house")
    m.add(box(1.4, 0.06, 1.15, bevel=0).move(-0.36, -0.44, 0.14).glow("#7fae2a", "#16300f", (-0.3, -0.45, 0.4), 0.85), bone="house")
    # The saw at its bench, and what was being cut.
    m.add(box(1.05, 0.5, 0.1, "plank", 0.02).move(-0.36, -0.98, 0.46).set(lift=0.1), *[box(0.1, 0.1, 0.46, "plank", 0.01).move(x, y, 0.02) for x in (-0.8, 0.08) for y in (-1.16, -0.8)], bone="house")
    m.add(gear(0.5, 14, 0.05, "iron").move(-0.1, -1.0, 0.66).set(lift=0.22), lathe([(-0.06, 0.13), (0.06, 0.13)], 8, "rust", axis="y").move(-0.1, -1.0, 0.66), bone="saw")
    m.add(tube([(-0.85, -1.1, 0.62), (-0.35, -1.1, 0.62)], [0.085, 0.06], 6, "old_bone"), tube([(-0.72, -0.9, 0.62), (-0.42, -0.95, 0.62)], [0.07, 0.05], 6, "flesh"), bone="house")
    # A rack of tools.
    m.add(box(0.68, 0.07, 1.0, "plank", 0.015).move(0.84, -0.98, 0.2).set(lift=-0.15), bone="house")
    for x, h, r in ((0.62, 0.5, "iron"), (0.82, 0.62, "brass"), (1.03, 0.44, "iron")):
        m.add(box(0.05, 0.05, h, "plank", 0).move(x, -1.05, 0.95 - h).set(lift=0.1), hull([(x - 0.1, -1.09, 0.93), (x + 0.1, -1.09, 0.95), (x - 0.08, -1.01, 1.12), (x + 0.1, -1.01, 1.1), (x, -1.1, 1.12)], r, 0.012).set(lift=0.12), bone="house")
    # One slope of a roof, bowed, in the team's colour, higher on the right.
    prof = [(-1.5, 1.6), (-0.75, 1.72), (0.0, 1.95), (0.75, 2.3), (1.5, 2.78)]
    for i, ((x0, a), (x1, b)) in enumerate(zip(prof, prof[1:])):
        gone = {1: ((0, 5), (1, 5)), 2: ((0, 4), (1, 4), (0, 5), (1, 5), (1, 6)), 3: ((0, 4), (0, 5), (1, 3))}.get(i, ())
        tiles(m, "roof", ((x0, 1.4, a), (x0, -1.4, a), (x1, 1.4, b), (x1, -1.4, b)), 2, 8, holes=gone, seed=40 + i)
    m.add(both(*[tube([(x0, 1.43, a + 0.02), (x1, 1.43, b + 0.02)], [0.065, 0.065], 5, "plank").set(lift=0.12) for (x0, a), (x1, b) in zip(prof, prof[1:])]), bone="roof")
    m.add(box(0.12, 2.95, 0.12, "brass", 0.025).rot("y", -30).move(1.47, 0, 2.77), bone="roof")
    m.add(both(horn([(1.48, 1.3, 2.86), (1.6, 1.38, 3.06), (1.5, 1.42, 3.34)], 0.09, n=5)), bone="roof")
    m.add(lathe([(0, 0.18), (0.62, 0.18), (0.62, 0.25), (0.76, 0.25), (0.76, 0.15), (0.7, 0)], 9, "iron", 25, "z").move(0.6, 0.85, 2.1).set(lift=0.08), lathe([(0.0, 0.15), (0.03, 0)], 8, axis="z").move(0.6, 0.85, 2.82).glow(PUS, ACID, (0.6, 0.85, 2.85), 0.15), bone="roof")
    # The gear on its beam.
    m.add(box(0.13, 0.85, 0.13, "plank", 0.02).move(-1.2, -1.02, 1.42).set(lift=0.15), bone="house")
    m.add(box(0.05, 0.05, 0.4, "iron", 0).move(-1.2, -1.36, 1.1), bone="gear")
    m.add(gear(0.36, 9, 0.13, "brass").move(-1.2, -1.36, 0.82), lathe([(-0.1, 0.12), (0.1, 0.12)], 8, "iron", axis="y").move(-1.2, -1.36, 0.82), bone="gear")
    # Growth: it sits in the hole like a second hearth.
    m.add(*[p.on("grow") for p in boil((0.42, 0.42, 2.08), 0.3, (-0.4, 0, 1), CORE, HEX, n=10)])
    for at, d, l, s in (((0.68, 0.1, 2.24), (0.3, -0.5, 1), 0.8, 0.16), ((0.1, 0.66, 2.0), (-0.7, 0.3, 1), 0.6, 0.14), ((0.12, 0.14, 2.0), (-0.7, -0.5, 1), 0.7, 0.15), ((0.78, 0.55, 2.32), (0.4, 0.3, 1), 0.95, 0.17)):
        m.add(shard(at, d, l, s), bone="grow")
    m.add(root_([(1.35, -0.2, 2.35), (1.4, -0.35, 1.7), (1.32, -0.2, 1.0), (1.4, -0.4, 0.4), (1.46, -0.6, 0.04)], 0.14), root_([(1.36, 0.6, 2.3), (1.36, 0.7, 1.5), (1.33, 0.5, 0.8), (1.44, 0.62, 0.04)], 0.12), root_([(-1.22, 0.4, 1.4), (-1.26, 0.5, 0.9), (-1.2, 0.3, 0.4), (-1.42, 0.25, 0.03)], 0.12),
          root_([(0.44, -1.2, 1.75), (0.36, -1.2, 1.2), (0.5, -1.2, 0.7), (0.42, -1.3, 0.05)], 0.09))
    m.add(*boil((1.1, -1.28, 0.14), 0.14, (0.2, -0.3, 1), n=7), shard((1.35, 0.95, 0), (0.3, 0.3, 1), 0.5, 0.13), shard((-1.3, 0.8, 0), (-0.3, 0.3, 1), 0.42, 0.12), bone="house")

    fit(m, 0.94)

    def idle(t):
        b = wave(t, 2)
        return {"gear": (7 * wave(t, 2), 7 * wave(t, 1), 0), "saw": (0, 360 * t, 0), "grow": dict(s=(1 + 0.04 * b, 1 + 0.04 * b, 1 + 0.05 * b)), "roof": (0.3 * wave(t), 0, 0)}
    m.clip("idle", 5, idle, True)
    m.clip("death", 1.7, fall({"gear": (70, 0, 40), "saw": (0, 500, 0)}))
    m.build()


def grub_hole():
    m = Model("grub_hole", "blight")
    m.bone("mound", (0, 0, 0))
    m.bone("low", (0, 0.1, 0.35))
    m.bone("mid", (0, 0.16, 0.8), "low")
    m.bone("head", (0, -0.02, 1.3), "mid")
    m.bone("jaw.L", (0.14, -0.4, 1.28), "head")
    for i in range(3):
        m.bone(f"egg{i}", (((-0.62, -0.55), (0.66, -0.5), (0.55, 0.62))[i] + (0.1,)))
    rnd = random.Random(41)
    # A burrow: the earth thrown up round a wet hole.
    for k in range(11):
        a = 360 / 11 * k + rnd.uniform(-6, 6)
        q = polar(a, 0.76, 0.1)
        m.add(rock((0, 0, 0), (0.22, 0.25, 0.26 * rnd.uniform(0.85, 1.3)), k + 60, "basalt", 0.03, 11).rot("z", a).move(*q), bone="mound")
    m.add(lathe([(0.02, 0.8), (0.3, 0.68), (0.42, 0.5), (0.3, 0.38), (0.1, 0.3), (0.1, 0)], 14, "violet", 45, "z").rough(0.025, 3).set(lift=-0.12), bone="mound")
    # The grub: pale rings, each lapped over the next, a horned black head bowed to the front.
    path = [((0, 0.08, 0.3), 0.4, 0, "low"), ((0, 0.16, 0.56), 0.43, 6, "low"), ((0, 0.18, 0.83), 0.41, 16, "mid"), ((0, 0.12, 1.09), 0.36, 32, "mid")]
    for i, (at, r, lean, bone) in enumerate(path):
        ring = lathe([(-0.2, r * 0.6), (-0.13, r * 0.98), (0.02, r * 1.04), (0.12, r * 0.86), (0.18, r * 0.5), (0.18, 0)], 11, "worm", 45, "z", 0.5 * (i % 2))
        m.add(ring.rot("x", lean).move(*at).set(lift=-0.03), bone=bone)
        for a in ((-150, -30) if i else ()):
            q = Vector(at) + polar(a, r * 0.95)
            m.add(horn([q, q + polar(a, 0.13, -0.03), q + polar(a, 0.2, -0.14)], 0.055, "basalt", 5), bone=bone)
        if i in (1, 2, 3):
            m.add(shard(Vector(at) + Vector((0, r * 0.85, 0.05)), (0, 1, 0.6), 0.3, 0.085), bone=bone)
    m.add(tube([(0, 0.17, 0.66), (0, 0.18, 0.73)], [0.435, 0.44], 12, smooth=30).rot("x", 11, (0, 0.17, 0.7)).team(), bone="low")
    for a, l in ((-125, 0.3), (-88, 0.36), (-52, 0.26), (30, 0.3), (150, 0.34), (90, 0.28)):
        q = polar(a, 0.42) + Vector((0, 0.17, 0.72))
        m.add(tuft(q, polar(a, 0.35, -1), l, 0.24, "white", 8, polar(a, 1, 0.3), 0.035).team(), bone="low")
    skull = [(0.2, 0.18, 1.16), (0.31, 0.0, 1.2), (0.29, -0.26, 1.2), (0.13, -0.42, 1.2), (0.25, 0.1, 1.42), (0.23, -0.2, 1.5), (0.1, -0.38, 1.42), (0.1, 0.12, 1.52), (0.09, -0.12, 1.58)]
    m.add(hull(skull + [(-x, y, z) for x, y, z in skull], "basalt", 0.03).set(lift=0.12).on("head"))
    m.add(facing([hull([(0.05, -0.43, 1.36), (0.24, -0.33, 1.46), (0.06, -0.42, 1.28), (0.26, -0.33, 1.34), (0.16, -0.45, 1.38)], bevel=0).glow(AMBER, FIRE, (0.12, -0.43, 1.37), 0.18).on("head"),
                  tube([(0.22, -0.05, 1.42), (0.46, -0.08, 1.52), (0.58, -0.22, 1.76), (0.46, -0.38, 2.0)], [0.11, 0.1, 0.07, 0], 7, "old_bone", smooth=45).on("head"),
                  horn([(0.16, -0.36, 1.22), (0.3, -0.56, 1.16), (0.1, -0.74, 1.12)], 0.08, n=5).on("jaw.L")]))
    # Eggs that shine through their skins.
    for i, (x, y) in enumerate(((-0.62, -0.55), (0.66, -0.5), (0.55, 0.62))):
        for dx, dy, r in ((0, 0, 0.2), (0.2 if x < 0 else -0.19, -0.14, 0.13), (-0.05, 0.24, 0.14)):
            e = lathe([(-r * 0.6, r * 0.6), (0, r), (r * 0.7, r * 0.75), (r * 1.25, 0)], 8, axis="z").move(x + dx, y + dy, r * 0.6)
            m.add(e.glow("#ffe9a0", "#d8480c", (x + dx, y + dy - r * 0.5, r * 1.4), r * 1.5), lathe([(-r * 0.6, r * 0.75), (-r * 0.2, r * 1.12), (r * 0.1, r * 1.08), (r * 0.05, r * 0.9)], 8, "flesh", 40, "z").move(x + dx, y + dy, r * 0.6), bone=f"egg{i}")
    m.bones["jaw.L"], m.bones["jaw.R"] = ((0.14, -0.38, 1.22), "head"), ((-0.14, -0.38, 1.22), "head")

    def idle(t):
        b = wave(t)
        bite = curve(t, (0.55, 0), (0.6, 1), (0.66, 0), (0.7, 1), (0.76, 0))
        return {"low": (3 * b, 4 * wave(t, 1, 0.2), 0), "mid": (4 * wave(t, 1, -0.1), 5 * wave(t, 1, 0.1), 0), "head": (6 * wave(t, 1, -0.2), 0, 14 * wave(t, 1, 0.05)), "jaw.L": (0, 0, -14 * bite), "jaw.R": (0, 0, 14 * bite), **{f"egg{i}": dict(s=1 + 0.05 * wave(t, 2, i * 0.3)) for i in range(3)}}

    def death(t):
        k = curve(t, (0, 0), (0.2, -0.15), (0.75, 1), (1, 1))
        p = max(0, k)
        return {"low": dict(r=(16 * k, 0, 0), p=(0, 0, -0.5 * p)), "mid": (34 * k, 0, 0), "head": (24 * k, 0, 20 * k), "jaw.L": (0, 0, 20 * p), "jaw.R": (0, 0, -20 * p), "mound": dict(s=(1, 1, 1 - 0.35 * p)), **{f"egg{i}": dict(s=max(0.05, curve(t, (0.1 * i, 1), (0.15 + 0.1 * i, 1.35), (0.3 + 0.1 * i, 0.1)))) for i in range(3)}}
    m.clip("idle", 3.2, idle, True)
    m.clip("death", 1.4, death)
    m.build()


def last_bell():
    m = Model("last_bell", "neutral")
    m.bone("stone", (0, 0, 0))
    m.bone("yoke", (0, 0, 3.55), "stone")
    m.bone("bell", (0, 0, 3.5), "yoke")
    m.bone("clapper", (0, 0, 2.6), "bell")
    m.bone("ring", (0, 0, 1.6))
    m.bone("pennant.L", (0, 1.62, 2.55), "stone")
    # Steps, eight-sided, with a rim of gold let in.
    for z, h, r, l in ((0, 0.2, 2.62, -0.12), (0.18, 0.2, 2.25, -0.04), (0.36, 0.18, 1.86, 0.04)):
        m.add(lathe([(z, r), (z + h, r * 0.985), (z + h, 0)], 8, "marble", 25, "z", 0.5).bevel(0.035).set(lift=l), bone="stone")
    for z, r in ((0.2, 2.42), (0.38, 2.05)):
        m.add(lathe([(z - 0.02, r - 0.05), (z + 0.015, r - 0.05), (z + 0.015, r + 0.03), (z - 0.02, r + 0.03)], 8, "gold", 25, "z", 0.5), bone="stone")
    m.add(lathe([(0.53, 1.3), (0.555, 1.3), (0.555, 1.16), (0.53, 1.16)], 24, "gold", 25, "z"), bone="stone")
    for k in range(8):   # a star in the floor that answers the bell
        a = 45 * k
        s = 1.08 if k % 2 == 0 else 0.7
        m.add(Part([polar(a, s, 0.56)[:], polar(a + 14, 0.34, 0.56)[:], polar(a, 0.2, 0.56)[:], polar(a - 14, 0.34, 0.56)[:]], [(0, 1, 2, 3)]).glow("#e8ffff", "#58cfe0", (0, 0, 0.56), 1.0), bone="stone")
    # Pillars.
    for q in (1, -1):
        x = 1.62 * q
        shaft = [box(0.92, 0.92, 0.24, "gold", 0.05).move(x, 0, 0.5), box(0.74, 0.74, 0.16, "marble", 0.04).move(x, 0, 0.72),
                 tube([(x, 0, 0.8), (x, 0, 2.0), (x, 0, 3.1)], [0.33, 0.31, 0.29], 8, "marble", 6, up=(0, 1, 0), smooth=25).rot("z", 0, (x, 0, 0)),
                 box(0.76, 0.76, 0.2, "gold", 0.045).move(x, 0, 1.9), box(0.72, 0.72, 0.13, "marble", 0.035).move(x, 0, 3.02), box(0.82, 0.82, 0.14, "gold", 0.04).move(x, 0, 3.13)]
        m.add(*shaft, bone="stone")
        for s in (1, -1):
            m.add(gem_((x, s * 0.38, 2.0), 0.1, (0, s, 0)), bone="stone")
        m.add(tube([(x + 0.1 * q, 0, 3.2), (x + 0.36 * q, 0, 3.42), (x + 0.5 * q, 0, 3.75), (x + 0.42 * q, 0, 4.2)], [(0.2, 0.15), (0.19, 0.13), (0.13, 0.1), 0], 6, "gold", up=(0, 1, 0), smooth=30), bone="yoke")
        m.add(tube([(x, 0, 3.24), (1.25 * q, 0, 3.72), (0.7 * q, 0, 3.98), (0.18 * q, 0, 4.0)], [(0.2, 0.17), (0.2, 0.16), (0.18, 0.14), (0.15, 0.11)], 6, "gold", up=(0, 1, 0), smooth=30).bevel(0.015, 40), bone="yoke")
    m.add(hull([(0.32, 0.0, 4.02), (0.0, 0.2, 4.0), (0.0, 0.0, 4.5), (0.0, 0.0, 3.72), (0.16, 0.16, 4.16), (0.2, 0.12, 3.86)], "gold", 0.02, both=True), hull([(-0.32, 0.0, 4.02), (0.0, 0.2, 4.0), (0.0, 0.0, 4.5), (0.0, 0.0, 3.72), (-0.16, 0.16, 4.16), (-0.2, 0.12, 3.86)], "gold", 0.02, both=True), bone="yoke")
    # The bell: white, with bands of gold and lights in it.
    body = lathe([(1.36, 1.0), (1.5, 0.97), (1.8, 0.8), (2.3, 0.68), (2.95, 0.6), (3.2, 0.44), (3.3, 0.2), (3.3, 0.0)], 16, "marble", 35, "z").set(lift=0.17, noise=0.02)
    lip = lathe([(1.22, 1.02), (1.2, 1.2), (1.3, 1.24), (1.5, 1.05), (1.58, 0.9), (1.4, 0.8), (1.25, 0.86)], 16, "gold", 25, "z").bevel(0.012, 45)
    m.add(body, lip, bone="bell")
    m.add(lathe([(1.4, 0.9), (1.9, 0.62), (2.7, 0.48)], 14, "ink", 60, "z"), bone="bell")
    for z, r in ((2.86, 0.64), (2.98, 0.62)):
        m.add(lathe([(z - 0.045, r - 0.05), (z - 0.03, r + 0.02), (z + 0.03, r + 0.01), (z + 0.045, r - 0.06)], 16, "gold", 25, "z"), bone="bell")
    m.add(lathe([(3.24, 0.3), (3.34, 0.32), (3.42, 0.22), (3.6, 0.13)], 8, "gold", 25, "z"), bone="bell")
    for k in range(8):
        a = 45 * k + 22.5
        c = (("#f4ffff", "#48d4e4"), ("#fff2ff", "#f07ad8"))[k % 2]
        p = hull([(0.05, 0, -0.17), (0.05, 0.085, 0), (0.05, -0.085, 0), (0.05, 0, 0.17), (-0.05, 0, 0)], bevel=0)
        q = polar(a, 0.735, 2.12)
        m.add(p.rot("y", -13).rot("z", a).move(*q).glow(*c, q[:], 0.16), bone="bell")
    m.add(tube([(0, 0, 2.7), (0, 0, 1.3)], [0.05, 0.06], 6, "gold"), bone="clapper")
    m.add(rock((0, 0, 0.98), (0.27, 0.27, 0.27), 5, bevel=0, n=22).set(noise=0), bone="clapper")
    ball = m.parts[-1]
    ball.glow("#ffffff", "#ffffff").flat_glow = lambda q: lin("#5fe0ea") * (1 - k_(q)) + lin("#ff86dc") * k_(q)
    m.add(lathe([(1.2, 0.2), (1.24, 0.29), (1.32, 0.24), (1.34, 0.1)], 10, "gold", 25, "z"), bone="clapper")
    # Four lanterns on the steps, one to a corner; pennants in the team's colour on both pillars.
    for a in (45, 135, 225, 315):
        x, y, _ = polar(a, 2.3)
        m.add(box(0.36, 0.36, 0.5, "marble", 0.035, (0.8, 0.8)).move(x, y, 0.12), box(0.4, 0.4, 0.1, "gold", 0.025).move(x, y, 0.6), hull([(0.13, 0, 0.7), (0, 0.13, 0.7), (-0.13, 0, 0.7), (0, -0.13, 0.7), (0.17, 0.0, 0.88), (0, 0.17, 0.88), (-0.17, 0, 0.88), (0, -0.17, 0.88), (0, 0, 1.2)], bevel=0).move(x, y, 0).glow("#ffffff", "#5fdcec", (x, y, 0.95), 0.3), bone="stone")
    for q in (1, -1):
        for s in (1, -1):
            flag = slab([(-0.24, 0.0), (0.24, 0.0), (0.24, -1.0), (0.0, -1.22), (-0.24, -1.0)], 0.05, bevel=0.01).team()
            m.add(flag.rot("x", s * 5).move(1.62 * q, s * 0.43, 1.86), box(0.58, 0.07, 0.07, "gold", 0.015).move(1.62 * q, s * 0.42, 1.82), bone="stone")
    for x in (-1, 1):   # and a runner down the steps
        for s in (1, -1):
            m.add(hull([(-0.3, s * 1.2, 0.57), (0.3, s * 1.2, 0.57), (-0.3, s * 1.75, 0.57), (0.3, s * 1.75, 0.57), (-0.3, s * 1.2, 0.54), (0.3, s * 1.75, 0.5), (0.3, s * 1.2, 0.54), (-0.3, s * 1.75, 0.5)], bevel=0).team(), bone="stone") if x > 0 else None
    for s in (1, -1):
        m.add(hull([(-0.3, s * 1.73, 0.57), (0.3, s * 1.73, 0.57), (-0.3, s * 1.8, 0.4), (0.3, s * 1.8, 0.4), (-0.3, s * 1.66, 0.4), (0.3, s * 1.66, 0.4)], bevel=0).team(),
              hull([(-0.3, s * 1.76, 0.41), (0.3, s * 1.76, 0.41), (-0.3, s * 2.1, 0.41), (0.3, s * 2.1, 0.41), (0.0, s * 2.25, 0.41), (-0.3, s * 1.76, 0.36), (0.3, s * 1.76, 0.36), (0.0, s * 2.25, 0.37)], bevel=0).team(), bone="stone")
    del m.bones["pennant.L"], m.bones["pennant.R"]
    # The sound, seen: two hoops, hidden until it rings.
    hoop = [lathe([(-0.05, r - w), (0.03, r - w * 0.4), (0.03, r), (-0.05, r + 0.02)], 28, axis="z").move(0, 0, 1.6 + z).glow(a, b, (0, 0, 1.6), 1.6) for r, w, z, a, b in ((1.0, 0.14, 0, "#f2ffff", "#66dfee"), (0.78, 0.08, 0.02, "#ffffff", "#ff9ae4"))]
    m.add(*hoop, bone="ring")

    def idle(t):
        return {"bell": (2.2 * wave(t), 0, 0), "clapper": (3.5 * wave(t, 1, -0.12), 0, 0), "ring": dict(s=0.001)}

    def ring(t):   # three strokes, each with its wave
        f = curve(t, (0, 0), (0.1, 1), (0.75, 0.9), (1, 0))
        a = math.sin(2 * math.pi * 3 * t)
        k = (t * 3 - 0.25) % 1.0
        on = 0.08 < t < 0.98 and (t * 3 - 0.25) >= 0 and k < 0.8
        return {"bell": (27 * f * a, 0, 0), "clapper": (-34 * f * math.sin(2 * math.pi * (3 * t - 0.1)), 0, 0), "yoke": dict(p=(0, 0.02 * f * a, 0)), "ring": dict(s=(1 + 1.4 * k, 1 + 1.4 * k, 1 - k) if on else 0.001, p=(0, 0, 0.0))}

    def death(t):
        k = curve(t, (0.25, 0), (0.6, 1), (0.68, 0.94), (0.76, 1))
        y = curve(t, (0.1, 0), (0.8, 1))
        return {"bell": dict(p=(0.15 * k, -0.35 * k, -0.72 * k), r=(-8 * wave(t, 3) * (1 - t) + 34 * k, 16 * k, 0)), "clapper": (-34 * k, 0, 0), "yoke": dict(p=(0, 0.1 * y, -0.7 * curve(t, (0.35, 0), (0.8, 1))), r=(-18 * y, 14 * y, 0)), "stone": dict(p=(0, 0, -0.15 * y), s=(1, 1, 1 - 0.18 * y), r=(1.5 * y, -2 * y, 0)), "ring": dict(s=0.001)}
    m.clip("idle", 4, idle, True)
    m.clip("ring", 3.0, ring, hit=0.25)
    m.clip("death", 2.2, death)
    m.build()


def k_(q):
    """From cyan on one side of the clapper to pink on the other."""
    return min(1.0, max(0.0, 0.5 + q[0] * 1.6 + (q[2] - 1.08) * 0.8))


def gem_(at, r, d):
    p = hull([(r * 0.8, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r * 1.3), (0, 0, -r * 1.3), (-r * 0.4, 0, 0)], bevel=0)
    return p.aim(d).move(*at).glow("#f2ffff", "#48d4e4", at, r * 1.4)
