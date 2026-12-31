"""Humans' ships. From above they are told apart by their plan: chapel with white wings, eagle, kite, sail, dragon."""
import math

from humans import CYAN, WHITE, gem, ring
from humans_units import FIRE, HOT, block, plume, rod
from kit import *

ramp("white", "#6f6f74 #a5a5a9 #d8d8da #f0f0f0 #ffffff")
ramp("ivory", "#6f6470 #a59a9c #d6cdc6 #f2ece0 #ffffff")
ramp("canvas", "#7c6046 #b09370 #dcc49a #f1e2bd #fff8e0")
ramp("sail", "#4a2a18 #7d4a28 #b4733c #d99a58 #f6cc8e")
BLUE = "#4aa8ff"


def feather(root, tip, w, r, bone, lift=0.0, thick=0.03, up=(0, 0, 1), edge=None):
    """A long blade from root to tip, w wide, a little broader toward its end; edge is a ramp for a trimmed point."""
    a, b = np.array(root, float), np.array(tip, float)
    d = b - a
    l = float(np.linalg.norm(d))
    o = [(0, -w * 0.32), (l * 0.65, -w * 0.5), (l * 0.92, -w * 0.3), (l, 0.05 * w), (l * 0.86, w * 0.42), (l * 0.6, w * 0.5), (0, w * 0.32)]
    out = [slab(o, thick, r, min(0.012, thick * 0.3), plane="xy").aim(d, up).move(*a).set(lift=lift).on(bone)]
    if edge:
        o = [(l * 0.72, -w * 0.5), (l * 0.93, -w * 0.33), (l * 1.02, 0.05 * w), (l * 0.87, w * 0.45), (l * 0.76, w * 0.5), (l * 0.84, 0)]
        out.append(slab(o, thick * 1.4, edge, 0.006, plane="xy").aim(d, up).move(*a).on(bone))
    return out


def hoop(at, r, h, ramp, wide=0.05, n=14):
    """A ring lying flat, open in the middle."""
    return lathe([(-h / 2, r - wide), (-h / 2, r), (h / 2, r), (h / 2, r - wide)], n, ramp, axis="z", hoop=True).move(*at)


def tumble(m, name, spin=260, wings=()):
    """Shot down: it rolls over, loses its wings and drops; the view takes it to the ground."""
    def fn(t):
        k = t * t
        d = {"root": dict(p=(0.35 * t, 0, -0.3 * k), r=(spin * k, 26 * t, 30 * k))}
        for i, w in enumerate(wings):
            q = 1 if w.endswith("L") else -1
            d[w] = dict(r=(45 * k * q, 0, 35 * k * q), p=(-0.3 * k, 0.35 * k * q, 0.15 * k))
        return d
    return fn


def ambulance():
    m = Model("ambulance", "humans", ground=False)
    H = 0.5
    m.bone("body", (0, 0, H))
    m.bone("wing.L", (-0.5, 0.24, H + 0.22), "body")
    m.bone("jetF.L", (0.34, 0.4, H - 0.16), "body")
    m.bone("jetB.L", (-0.56, 0.42, H - 0.16), "body")
    m.bone("lamp", (-0.12, 0, H + 0.66), "body")
    m.bone("tip", (0.3, 0, H - 0.2), "body")
    # A white hull with a chapel for a cabin.
    m.add(hull([(0.42, 0.2, H - 0.16), (0.42, 0.22, H + 0.06), (-0.7, 0.26, H - 0.18), (-0.78, 0.28, H + 0.14), (0.3, 0.3, H - 0.04), (-0.6, 0.36, H - 0.02), (0.36, 0.14, H + 0.2), (-0.72, 0.2, H + 0.3)], "ivory", 0.03, both=True), bone="body")
    m.add(hull([(0.4, 0.2, H - 0.12), (0.4, 0.2, H + 0.05), (0.36, 0.13, H + 0.18), (0.82, 0.1, H - 0.1), (0.8, 0.09, H + 0.02), (1.02, 0.02, H - 0.08)], "ivory", 0.02, both=True), bone="body")
    m.add(hull([(0.86, 0.075, H - 0.12), (0.86, 0.07, H + 0.0), (1.2, 0.012, H - 0.09), (1.2, 0.012, H - 0.06), (0.94, 0.07, H - 0.05)], "gold", 0.01, both=True), bone="body")
    m.add(hull([(0.76, 0.0, H + 0.04), (0.6, 0.09, H + 0.07), (0.4, 0.13, H + 0.18), (0.32, 0.08, H + 0.32), (0.3, 0.0, H + 0.36), (0.56, 0.05, H + 0.2)], bevel=0, both=True).glow("#e9ffff", "#1c8fc0", (0.42, 0.06, H + 0.36), 0.32), bone="body")
    m.add(both(block((-0.14, 0.315, H - 0.06), (1.08, 0.05, 0.05), "gold", 0.01)), bone="body")
    gable = [(-0.24, 0.0), (-0.24, 0.22), (0, 0.46), (0.24, 0.22), (0.24, 0.0)]
    m.add(slab([(x, H + 0.1 + z) for x, z in gable], 0.62, "ivory", 0.025).move(-0.12, 0, 0), bone="body")
    m.add(both(slab([(x * 1.12, H + 0.1 + z * 1.08) for x, z in gable], 0.05, "gold", 0.012).move(-0.12, 0.32, 0), slab([(-0.14, 0), (-0.14, 0.2), (0, 0.33), (0.14, 0.2), (0.14, 0)], 0.05, bevel=0).move(-0.12, 0.34, H + 0.12).glow("#fff3c0", "#ffc04a", (-0.12, 0.36, H + 0.2), 0.3),
               hull([(-0.2, 0.36, H + 0.12), (-0.04, 0.36, H + 0.12), (-0.12, 0.36, H + 0.4), (-0.17, 0.4, H + 0.12), (-0.07, 0.4, H + 0.12), (-0.12, 0.39, H + 0.37)], bevel=0).team()), bone="body")
    # The roof in the team's colour with a white cross: what one sees from above.
    for q in (1, -1):
        m.add(hull([(-0.12, 0.34, H + 0.57), (-0.12 + 0.3 * q, 0.34, H + 0.29), (-0.12, 0.34, H + 0.62), (-0.12 + 0.33 * q, 0.34, H + 0.31)], bevel=0.01, both=True).team(), bone="body")
        m.add(hull([(-0.12 + 0.05 * q, 0.05, H + 0.6), (-0.12 + 0.28 * q, 0.05, H + 0.385), (-0.12 + 0.05 * q, 0.05, H + 0.55), (-0.12 + 0.28 * q, 0.05, H + 0.33)], "ivory", 0, both=True).set(lift=0.15), bone="body")
        m.add(hull([(-0.12 + 0.14 * q, 0.16, H + 0.517), (-0.12 + 0.21 * q, 0.16, H + 0.452), (-0.12 + 0.14 * q, 0.16, H + 0.45), (-0.12 + 0.21 * q, 0.16, H + 0.4)], "ivory", 0, both=True).set(lift=0.15), bone="body")
    m.add(lathe([(-0.02, 0.07), (0.04, 0.1), (0.09, 0.05)], 8, "gold", axis="z").move(-0.12, 0, H + 0.58), bone="body")
    m.add(lathe([(0, 0.03), (0.07, 0.07), (0.24, 0)], 7, axis="z").move(-0.12, 0, H + 0.65).glow("#fff6d8", "#ff5a3a", (-0.12, 0, H + 0.7), 0.17), bone="lamp")
    # Wings of white feathers with golden tips, up and back.
    for i in range(6):
        a = i / 5
        tip = (-0.75 - 0.32 * a, 0.98 - 0.5 * a, H + 0.36 + 0.42 * a)
        m.add(both(*feather((-0.4 - 0.1 * a, 0.24 - 0.04 * a, H + 0.18 + 0.1 * a), tip, 0.24, "ivory", "wing.L", 0.1 - 0.06 * i, up=(-0.2, -0.45, 1), edge="gold")))
    m.add(both(hull([(-0.28, 0.2, H + 0.12), (-0.62, 0.2, H + 0.16), (-0.3, 0.42, H + 0.24), (-0.62, 0.44, H + 0.3), (-0.34, 0.24, H + 0.28), (-0.6, 0.22, H + 0.36)], "mech_pale", 0.02).on("wing.L")))
    # Four jets that point down.
    for b, x, y in (("jetF.L", 0.34, 0.36), ("jetB.L", -0.56, 0.42)):
        m.add(both(lathe([(-0.2, 0.07), (-0.16, 0.11), (-0.1, 0.1), (-0.1, 0.125), (0.0, 0.125), (0.06, 0.09), (0.08, 0)], 9, "mech", axis="z").move(x, y, H - 0.12), ring((x, y, H - 0.16), 0.14, 0.05, 9, axis="z", hole=0.1)), bone="body")
        m.add(both(plume((x, y, H - 0.31), (-0.15, 0, -1), 0.19, 0.075, "#f2fbff", BLUE).on(b)))
    m.info["air"] = True

    def jets(t, k):
        return {f"jet{a}.{s}": dict(s=(1, 1, k * (1 + 0.2 * wave(t, 6, i * 0.3)))) for i, (a, s) in enumerate((x, y) for x in "FB" for y in "LR")}

    def idle(t):
        w = wave(t, 1, -0.1)
        return {"body": dict(p=(0, 0, 0.035 * wave(t)), r=(1.5 * wave(t, 1, 0.3), 0, 0)), "wing.L": (6 * w, 0, 0), "wing.R": (-6 * w, 0, 0), "lamp": dict(s=1 + 0.15 * wave(t, 5)), **jets(t, 0.9)}

    def walk(t):
        w = wave(t, 1, -0.1)
        return {"body": dict(p=(0, 0, 0.03 * wave(t)), r=(2 * wave(t, 1, 0.25), 7, 0)), "wing.L": (-6 + 5 * w, 0, 10), "wing.R": (6 - 5 * w, 0, -10), "lamp": dict(s=1 + 0.15 * wave(t, 3)), **jets(t, 1.1)}

    def heal(t):
        return mix(idle(t), {"body": (0, 6, 0), "wing.L": (12, 0, -6), "wing.R": (-12, 0, 6), "lamp": dict(s=1.7 + 0.3 * wave(t, 4))})
    fall = tumble(m, "death", 200, ("wing.L", "wing.R"))
    m.clip("idle", 2.6, idle, True)
    m.clip("walk", 1.2, walk, True)
    m.clip("heal", 1.3, heal, True)
    m.clip("death", 1.0, lambda t: {**fall(t), **{f"jet{a}.{s}": dict(s=0.01) for a in "FB" for s in "LR"}})
    m.build()


def bomber():
    m = Model("bomber", "humans", ground=False)
    H = 0.36
    m.bone("body", (0, 0, H))
    m.bone("wing.L", (-0.12, 0.2, H + 0.06), "body")
    m.bone("fan.L", (-0.45, 0.14, H + 0.18), "body")
    m.bone("gun", (0.0, 0, H - 0.12), "body")
    m.bone("barrel", (0.34, 0, H - 0.17), "gun")
    m.bone("tip", (0.92, 0, H - 0.17), "barrel")
    m.bone("jets", (-0.72, 0, H + 0.04), "body")
    m.bone("flash", (0.84, 0, H - 0.17), "barrel")
    # An eagle's head and shoulders in gunmetal.
    m.add(hull([(0.5, 0.15, H - 0.1), (0.48, 0.17, H + 0.08), (0.1, 0.27, H - 0.12), (0.05, 0.29, H + 0.1), (-0.66, 0.18, H - 0.08), (-0.7, 0.2, H + 0.14), (0.3, 0.1, H + 0.22), (-0.55, 0.12, H + 0.28)], "mech", 0.03, both=True), bone="body")
    m.add(hull([(0.46, 0.14, H - 0.06), (0.46, 0.15, H + 0.1), (0.4, 0.09, H + 0.22), (0.74, 0.1, H - 0.03), (0.74, 0.1, H + 0.1), (0.9, 0.05, H + 0.07), (0.72, 0.05, H + 0.16)], "mech_pale", 0.022, both=True), bone="body")
    m.add(tube([(0.8, 0, H + 0.05), (0.96, 0, H + 0.04), (1.06, 0, H - 0.04), (1.06, 0, H - 0.16)], [(0.09, 0.09), (0.075, 0.08), (0.05, 0.06), 0], 7, "white", smooth=40), bone="body")
    m.add(both(hull([(0.66, 0.08, H + 0.13), (0.46, 0.13, H + 0.12), (0.3, 0.14, H + 0.18), (0.24, 0.08, H + 0.3), (0.56, 0.06, H + 0.21), (0.34, 0.15, H + 0.13)], bevel=0).glow("#dffcff", "#168cb8", (0.42, 0.1, H + 0.26), 0.24)), bone="body")
    m.add(hull([(0.82, 0.03, H + 0.13), (0.3, 0.04, H + 0.27), (-0.1, 0.05, H + 0.3), (0.78, 0.02, H + 0.175), (0.28, 0.025, H + 0.34), (-0.1, 0.03, H + 0.36)], "gold", 0.01, both=True), bone="body")
    m.add(hull([(-0.12, 0.08, H + 0.25), (-0.6, 0.07, H + 0.25), (-0.12, 0.05, H + 0.31), (-0.6, 0.045, H + 0.32)], bevel=0.012, both=True).team(), bone="body")
    # Wings: broad blades laid over one another, edged in gold, swept back.
    m.add(both(hull([(0.2, 0.2, H - 0.04), (0.18, 0.2, H + 0.1), (-0.42, 0.18, H - 0.02), (-0.42, 0.18, H + 0.12), (0.04, 0.5, H + 0.0), (0.02, 0.5, H + 0.08), (-0.36, 0.52, H + 0.02), (-0.36, 0.52, H + 0.09)], "mech_dark", 0.02).on("wing.L")))
    for i in range(6):
        a = i / 5
        m.add(both(*feather((0.1 - 0.42 * a, 0.36 - 0.08 * a, H + 0.08 + 0.015 * i), (-0.62 - 0.36 * a, 1.02 - 0.52 * a, H + 0.04 + 0.07 * a), 0.27, "mech_pale" if i % 2 else "mech", "wing.L", 0.03, up=(0, 0.1, 1), edge="gold")))
    m.add(both(slab([(0.0, 0.3), (-0.12, 0.52), (-0.42, 0.66), (-0.5, 0.56), (-0.3, 0.3)], 0.04, bevel=0.012, plane="xy").move(0, 0, H + 0.165).team().on("wing.L"), lathe([(0, 0.09), (0.04, 0.09), (0.06, 0.05), (0.06, 0)], 9, "gold", axis="z").move(-0.02, 0.34, H + 0.12).on("wing.L")))
    # Tail blades that stand up when it settles on a target.
    for i in range(3):
        m.add(both(*feather((-0.42 - 0.05 * i, 0.13, H + 0.2), (-0.98 - 0.02 * i, 0.3 - 0.09 * i, H + 0.38 + 0.03 * i), 0.18, "mech" if i % 2 else "mech_pale", "fan.L", up=(0.3, 0, 1), edge="gold")))
    for y in (0.1, -0.1):
        m.add(lathe([(-0.12, 0.06), (-0.1, 0.095), (0.05, 0.085), (0.05, 0), ], 8, "mech_dark").move(-0.68, y, H + 0.03), bone="body")
        m.add(plume((-0.78, y, H + 0.03), (-1, 0, 0), 0.34, 0.07, "#f2fbff", BLUE), bone="jets")
    # The great gun under the belly.
    m.add(lathe([(-0.32, 0.08), (-0.28, 0.12), (0.26, 0.12), (0.3, 0.09)], 8, "mech_dark", turn=0.5).bevel(0.012, 45).move(0.06, 0, H - 0.17), ring((-0.08, 0, H - 0.17), 0.14, 0.07, 8, hole=0.1), ring((0.24, 0, H - 0.17), 0.14, 0.07, 8, hole=0.1), bone="gun")
    m.add(lathe([(-0.4, 0.06), (0.2, 0.07), (0.2, 0.1), (0.46, 0.105), (0.5, 0.08), (0.44, 0)], 8, "mech_pale", turn=0.5).move(0.36, 0, H - 0.17), ring((0.6, 0, H - 0.17), 0.12, 0.06, 8, hole=0.08), lathe([(0.02, 0.085), (0.13, 0.085)], 8).move(0.36, 0, H - 0.17).glow(CYAN), bone="barrel")
    m.add(lathe([(0, 0.06), (0.1, 0.13), (0.4, 0)], 7).move(0.82, 0, H - 0.17).glow(WHITE, CYAN, (0.86, 0, H - 0.17), 0.3), bone="flash")
    m.info["air"] = True
    dark = {"flash": dict(s=0.01)}

    def jets(t, k):
        return {"jets": dict(s=(k * (1 + 0.15 * wave(t, 6)), 1, 1))}

    def siege(k):
        a, b = curve(k, (0, 0), (0.6, 1)), curve(k, (0.35, 0), (1, 1))
        return {**dark, "wing.L": (34 * a, 0, -16 * a), "wing.R": (-34 * a, 0, 16 * a), "fan.L": (28 * a, -38 * a, 0), "fan.R": (-28 * a, -38 * a, 0), "gun": dict(r=(0, 44 * b, 0), p=(0.06 * b, 0, -0.06 * b)), "barrel": dict(p=(0.3 * b, 0, 0)), "body": (0, -5 * b, 0), "jets": dict(s=1 - 0.6 * a)}

    def idle(t):
        w = wave(t, 1, -0.1)
        return {**dark, **jets(t, 0.6), "body": dict(p=(0, 0, 0.03 * wave(t)), r=(1.5 * wave(t, 1, 0.3), 0, 0)), "wing.L": (3 * w, 0, 0), "wing.R": (-3 * w, 0, 0)}

    def walk(t):
        w = wave(t, 1, -0.1)
        return {**dark, **jets(t, 1.3), "body": dict(p=(0, 0, 0.02 * wave(t)), r=(2.5 * wave(t, 1, 0.25), 7, 0)), "wing.L": (-3 + 3 * w, 0, 8), "wing.R": (3 - 3 * w, 0, -8), "fan.L": (0, 6, 0), "fan.R": (0, 6, 0)}

    def shot(t):
        k = curve(t, (0, 0), (0.05, 1), (0.4, 0))
        return {"barrel": dict(p=(-0.18 * k, 0, 0)), "body": dict(r=(0, -3 * k, 0), p=(-0.04 * k, 0, 0.02 * k))}, {"flash": dict(s=max(0.01, 1.3 * curve(t, (0, 1), (0.16, 0)) * (1.0 if t < 0.16 else 0.01)))}

    def attack(t):
        a, b = shot(t)
        return {**a, **b, **jets(t, 0.6)}

    def s_attack(t):
        a, b = shot(t)
        return {**mix(siege(1), a), **b}
    m.clip("idle", 2.4, idle, True)
    m.clip("walk", 1.2, walk, True)
    m.clip("attack", 0.9, attack, hit=0.0)
    fall = tumble(m, "death", 300, ("wing.L", "wing.R"))
    m.clip("death", 1.0, lambda t: {**fall(t), **dark, "jets": dict(s=0.01)})
    m.clip("set", 1.4, siege)
    m.clip("s_idle", 2.4, lambda t: {**mix(siege(1), {"body": dict(p=(0, 0, 0.02 * wave(t))), "wing.L": (2 * wave(t, 1, 0.2), 0, 0), "wing.R": (-2 * wave(t, 1, 0.2), 0, 0)}), **dark}, True)
    m.clip("s_attack", 1.0, s_attack, hit=0.0)
    m.build()


def hacker():
    m = Model("hacker", "humans", ground=False)
    H = 0.5
    m.bone("body", (0, 0, H))
    m.bone("wing.L", (-0.05, 0.08, H + 0.1), "body")
    m.bone("tail", (-0.5, 0, H + 0.04), "body")
    m.bone("lamp", (0.62, 0, H + 0.02), "body")
    m.bone("cargo", (-0.02, 0, H - 0.12), "body")
    m.bone("tip", (0.72, 0, H), "body")
    # A keel of poles.
    for y in (0.07, -0.07):
        m.add(tube([(-0.55, y * 0.5, H + 0.06), (-0.2, y, H + 0.08), (0.2, y, H + 0.06), (0.52, y * 0.6, H + 0.02)], [0.035, 0.045, 0.045, 0.035], 6, "wood"), bone="body")
    for x in (-0.3, 0.0, 0.26):
        m.add(block((x, 0, H + 0.075), (0.06, 0.24, 0.07), "brass", 0.01), bone="body")
    m.add(hull([(-0.22, 0.09, H + 0.1), (0.2, 0.08, H + 0.1), (-0.26, 0.05, H + 0.22), (0.1, 0.05, H + 0.24)], "leather", 0.018, both=True), gem((0.02, 0, H + 0.25), (0.08, 0.06, 0.06)), bone="body")
    # The lamp that sees: a great amber eye in a brass cage.
    m.add(lathe([(-0.17 * math.cos(math.pi * i / 8), 0.17 * math.sin(math.pi * i / 8)) for i in range(9)], 12, axis="z").move(0.66, 0, H + 0.0).glow("#fff2b0", "#ff8a1c", (0.72, -0.05, H + 0.14), 0.22), bone="lamp")
    m.add(ring((0.66, 0, H), 0.215, 0.06, 12, "brass", "y", 0.165), ring((0.66, 0, H), 0.2, 0.05, 12, "brass", "x", 0.16), lathe([(0.15, 0.09), (0.21, 0.07), (0.27, 0)], 8, "brass", axis="z").move(0.66, 0, H), bone="lamp")
    # Wings: ribs like a bat's, cloth between them, torn at the edge, every second panel in the team's colour.
    tips = [(0.34, 0.86, 0.14), (0.06, 1.02, 0.17), (-0.26, 0.98, 0.17), (-0.52, 0.76, 0.13), (-0.6, 0.46, 0.08)]
    root = np.array((-0.04, 0.09, H + 0.1))
    P = [np.array((x, y, H + z)) for x, y, z in tips]
    for p in P:
        m.add(both(tube([root, root + (p - root) * 0.5 + (0, 0, 0.05), p], [0.034, 0.028, 0.012], 5, "wood").on("wing.L"), tube([p, p + (p - root) * 0.09], [0.022, 0], 4, "bone").on("wing.L")))
    for i, (a, b) in enumerate(zip(P, P[1:])):
        mid = root + ((a + b) / 2 - root) * 0.8
        top = [root + (0, 0, 0.01), a * 0.97 + root * 0.03, mid, b * 0.97 + root * 0.03]
        lift = np.array((0, 0, 0.028))
        s = Part([*top, *[q + lift for q in top]], [(0, 1, 2), (0, 2, 3), (6, 5, 4), (7, 6, 4), (1, 0, 4, 5), (2, 1, 5, 6), (3, 2, 6, 7), (0, 3, 7, 4)], "sail" if i % 2 else "cloth", 20)
        s = s.team() if i % 2 else s
        m.add(both(s.on("wing.L")))
    # A tail fan of the same make.
    for a in (-34, 0, 34):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        m.add(*feather((-0.48, 0.03 * q, H + 0.07), (-0.48 - 0.42 * c, 0.42 * q, H + 0.2), 0.2, "sail", "tail", up=(0.3, 0, 1)))
    # What it carries: a keg on ropes, folded legs, a pale snout.
    m.add(tube([(-0.32, 0, H - 0.24), (-0.18, 0, H - 0.26), (0.08, 0, H - 0.26), (0.26, 0, H - 0.23), (0.36, 0, H - 0.2)], [0.03, 0.14, 0.15, 0.09, 0], 8, "leather", smooth=40), lathe([(0, 0.1), (0.1, 0.06), (0.16, 0)], 8, "mech_pale").move(0.22, 0, H - 0.225), ring((-0.04, 0, H - 0.26), 0.17, 0.05, 8, "brass", hole=0.13), bone="cargo")
    m.add(both(rod((-0.16, 0.07, H - 0.14), (-0.22, 0.05, H + 0.06), 0.018, None, "red", 4), rod((0.1, 0.07, H - 0.14), (0.14, 0.05, H + 0.06), 0.018, None, "red", 4)), bone="cargo")
    m.info["air"] = True

    def flap(t, k, turns=1):
        w = wave(t, turns)
        return {"wing.L": (4 + k * w, 0, 0), "wing.R": (-4 - k * w, 0, 0), "body": dict(p=(0, 0, 0.035 * wave(t, turns, 0.5))), "tail": (0, 4 * wave(t, turns, 0.3), 0), "cargo": (0, 5 * wave(t, 1, 0.2), 0)}

    def attack(t):   # lets go of what it carries, or sends its beam out: the lamp flares, the cargo dips
        k = curve(t, (0, 0), (0.25, 1), (0.6, 0.6), (1, 0))
        return {**mix(flap(t, 8), {"body": (0, 10 * k, 0)}), "lamp": dict(s=1 + 0.28 * k), "cargo": dict(p=(0, 0, -0.12 * k), r=(0, 12 * k, 0))}
    m.clip("idle", 1.8, lambda t: {**flap(t, 11), "lamp": (0, 0, 10 * wave(t))}, True)
    m.clip("walk", 0.9, lambda t: mix(flap(t, 17), {"body": (0, 8, 0), "tail": (0, -6, 0)}), True)
    m.clip("attack", 0.8, attack, hit=0.2)
    fall = tumble(m, "death", 220, ("wing.L", "wing.R"))
    m.clip("death", 1.0, lambda t: {**fall(t), "cargo": dict(p=(0.1 * t, 0, -0.5 * t * t), r=(0, 90 * t, 0))})
    m.build()


def chopper():
    m = Model("chopper", "humans", ground=False)
    H = 0.42
    m.bone("body", (0, 0, H))
    m.bone("sail", (-0.05, 0, H + 0.52), "body")
    m.bone("flag", (-0.62, 0, H + 0.52), "sail")
    m.bone("pilot", (0.02, 0, H + 0.08), "body")
    m.bone("rotor.L", (0.02, 0.72, H + 0.12), "body")
    m.bone("tip", (0.4, 0, H - 0.2), "body")
    # A raft of a hull with a carved bow.
    m.add(tube([(-0.62, 0, H + 0.1), (-0.5, 0, H + 0.02), (0.0, 0, H - 0.02), (0.5, 0, H + 0.0), (0.74, 0, H + 0.14), (0.8, 0, H + 0.3)], [(0.05, 0.05), (0.18, 0.09), (0.24, 0.1), (0.17, 0.09), (0.06, 0.07), (0.02, 0.02)], 8, "wood", smooth=35), bone="body")
    m.add(hull([(0.42, 0.16, H + 0.05), (-0.44, 0.18, H + 0.05), (0.38, 0.2, H + 0.13), (-0.42, 0.22, H + 0.13), (0.4, 0.13, H + 0.13), (-0.42, 0.15, H + 0.13)], "leather", 0.014, both=True).set(lift=-0.1), bone="body")
    for x in (-0.3, 0.3):
        m.add(block((x, 0, H + 0.0), (0.07, 0.5, 0.22), "brass", 0.014), bone="body")
    # Rotors on outriggers, in brass hoops with a blue glint.
    m.add(both(rod((0.02, 0.18, H + 0.04), (0.02, 0.44, H + 0.1), 0.05, 0.04, "wood", 6), hoop((0.02, 0.72, H + 0.12), 0.35, 0.09, "wood"), hoop((0.02, 0.72, H + 0.175), 0.34, 0.03, "gold"), rod((0.02, 0.42, H + 0.1), (0.02, 1.02, H + 0.1), 0.022, None, "mech_dark", 5)), bone="body")
    for i in range(3):
        b = hull([(0.03, 0.02, -0.012), (0.03, -0.03, 0.012), (0.27, 0.05, -0.016), (0.27, -0.05, 0.02), (0.03, 0.02, 0.0), (0.27, 0.05, 0.0)], "mech_pale", 0).set(lift=0.1)
        m.add(both(b.rot("z", 120 * i).move(0.02, 0.72, H + 0.15).on("rotor.L")))
    m.add(both(lathe([(0.0, 0.06), (0.05, 0.05), (0.08, 0)], 7, axis="z").move(0.02, 0.72, H + 0.14).glow(WHITE, BLUE, (0.02, 0.72, H + 0.2), 0.08).on("rotor.L")))
    # Pilot, bent over the stick.
    m.add(hull([(0.1, 0.09, H + 0.12), (-0.12, 0.1, H + 0.12), (0.12, 0.11, H + 0.3), (-0.08, 0.12, H + 0.32), (0.02, 0.06, H + 0.37)], "cloth", 0.02, both=True), both(tube([(0.04, 0.12, H + 0.31), (0.16, 0.14, H + 0.2), (0.27, 0.05, H + 0.2)], [0.045, 0.04, 0.03], 5, "leather")), bone="pilot")
    m.add(hull([(0.17, 0.05, H + 0.4), (0.15, 0.06, H + 0.52), (-0.02, 0.09, H + 0.38), (-0.04, 0.09, H + 0.52), (0.1, 0.05, H + 0.6), (0.0, 0.05, H + 0.6)], "skin", 0.016, both=True), hull([(0.16, 0.07, H + 0.51), (-0.07, 0.1, H + 0.42), (-0.06, 0.1, H + 0.56), (0.06, 0.05, H + 0.64), (0.18, 0.03, H + 0.55)], "leather", 0.014, both=True), bone="pilot")
    # The sail: a kite of canvas over the back half, a stripe and a torn tail in the team's colour.
    for x, y in ((0.2, 0.2), (-0.42, 0.2)):
        m.add(both(rod((x, y * 0.9, H + 0.1), (x - 0.08, y * 0.5, H + 0.74), 0.026, 0.02, "wood", 5)), bone="body")
    def canvas(o, low=0.0, thick=0.03):
        """Cloth hung over a ridge along x."""
        p = slab(o, thick, "canvas", 0, plane="xy")
        p.v = p.v.copy()
        return p.warp(lambda x, y, z: (x, y, H + 0.84 + z + low - 0.55 * abs(y) + 0.12 * x))
    for q in (1, -1):
        m.add(canvas([(0.42, 0), (0.2, 0.36 * q), (-0.26, 0.5 * q), (-0.74, 0.44 * q), (-0.6, 0.2 * q), (-0.72, 0)]).set(lift=0.05), bone="sail")
        m.add(canvas([(0.02, 0), (-0.08, 0.455 * q), (-0.27, 0.51 * q), (-0.2, 0)], 0.022).team(), bone="sail")
        m.add(canvas([(-0.62, 0), (-0.55, 0.2 * q), (-0.72, 0.42 * q), (-0.98, 0.34 * q), (-0.8, 0.2 * q), (-0.94, 0.02 * q)], 0.015).team(), bone="flag")
    m.add(rod((0.48, 0, H + 0.9), (-0.74, 0, H + 0.76), 0.028, None, "wood", 5), bone="sail")
    # Rockets, a bundle under the keel.
    for i in range(6):
        y, z = -0.13 + 0.13 * (i % 3), H - 0.16 - 0.12 * (i // 3)
        m.add(rod((-0.28, y, z), (0.2, y, z), 0.05, None, "parchment", 6).set(lift=-0.05), lathe([(0.2, 0.052), (0.36, 0)], 6, "red").move(0, y, z), bone="body")
    m.add(block((-0.15, 0, H - 0.22), (0.05, 0.42, 0.27), "leather", 0.01), block((0.08, 0, H - 0.22), (0.05, 0.42, 0.27), "leather", 0.01), bone="body")
    m.info["air"] = True

    def spin(t, n):
        return {"rotor.L": (0, 0, 360 * n * t), "rotor.R": (0, 0, -360 * n * t)}

    def idle(t):
        return {**spin(t, 4), "body": dict(p=(0, 0, 0.03 * wave(t)), r=(2 * wave(t, 1, 0.3), 0, 0)), "sail": (0, 2 * wave(t, 2), 0), "flag": (4 * wave(t, 2, 0.1), 8 * wave(t, 2, -0.2), 0), "pilot": (0, 0, 7 * wave(t, 1, 0.1))}

    def walk(t):
        return {**spin(t, 3), "body": dict(p=(0, 0, 0.02 * wave(t)), r=(2 * wave(t, 1, 0.3), 9, 0)), "sail": (0, 4 + 2 * wave(t, 2), 0), "flag": (4 * wave(t, 2, 0.1), 14 * wave(t, 2, -0.2), 0), "pilot": (0, 8, 0)}

    def attack(t):
        k = curve(t, (0, 0), (0.07, 1), (0.45, 0)) + 0.8 * curve(t, (0.2, 0), (0.27, 1), (0.6, 0))
        return {**spin(t, 2), "body": dict(r=(0, -6 * k, 0), p=(-0.07 * k, 0, 0.01 * k)), "sail": (0, -4 * k, 0), "flag": (0, 10 * wave(t), 0), "pilot": (0, -6 * k, 0)}
    fall = tumble(m, "death", 240, ("rotor.L", "rotor.R"))
    m.clip("idle", 2.0, idle, True)
    m.clip("walk", 1.5, walk, True)
    m.clip("attack", 0.88, attack, hit=0.0, hit2=0.18)
    m.clip("death", 1.0, lambda t: {**fall(t), "sail": dict(r=(0, -60 * t, 0), p=(-0.3 * t, 0, 0.3 * t))})
    m.build()


def cruiser():
    m = Model("cruiser", "humans", ground=False)
    H = 0.85
    m.bone("body", (0, 0, H))
    m.bone("jaw", (0.3, 0, H - 0.18), "body")
    m.bone("head", (0.5, 0, H + 0.12), "body")
    m.bone("jets", (-1.4, 0, H), "body")
    m.bone("tip", (1.75, 0, H - 0.05), "body")
    m.bone("spark", (1.36, 0, H - 0.02), "body")
    m.bone("cloth.L", (-0.1, 0.62, H + 0.05), "body")
    # The hull: a whale of iron, deck over deck.
    m.add(hull([(0.62, 0.34, H - 0.2), (0.6, 0.4, H + 0.1), (0.2, 0.56, H - 0.24), (0.1, 0.62, H + 0.06), (-0.9, 0.56, H - 0.22), (-1.0, 0.62, H + 0.1), (-1.36, 0.42, H - 0.12), (-1.36, 0.44, H + 0.14), (0.3, 0.3, H - 0.4), (-0.9, 0.3, H - 0.4), (0.5, 0.28, H + 0.26), (-1.2, 0.36, H + 0.3)], "mech_dark", 0.045, both=True).set(lift=0.06), bone="body")
    m.add(both(hull([(0.52, 0.42, H + 0.02), (0.1, 0.64, H + 0.02), (-1.0, 0.64, H + 0.04), (-1.3, 0.48, H + 0.06), (0.52, 0.4, H + 0.12), (0.1, 0.6, H + 0.14), (-1.0, 0.6, H + 0.16), (-1.3, 0.44, H + 0.17), (0.1, 0.7, H + 0.08), (-1.0, 0.7, H + 0.1)], "gold", 0.016)), bone="body")
    # Side batteries.
    for i, x in enumerate((-0.95, -0.62, 0.05)):
        m.add(both(hull([(x - 0.13, 0.5, H - 0.2), (x + 0.13, 0.5, H - 0.2), (x - 0.13, 0.5, H + 0.0), (x + 0.13, 0.5, H + 0.0), (x - 0.1, 0.74, H - 0.17), (x + 0.1, 0.74, H - 0.17), (x - 0.1, 0.72, H - 0.02), (x + 0.1, 0.72, H - 0.02)], "mech", 0.02),
                   lathe([(0, 0.045), (0.24, 0.04), (0.24, 0.06), (0.32, 0.06), (0.3, 0.03), (0.26, 0)], 6, "mech_pale").move(x + 0.08, 0.68, H - 0.1)), bone="body")
    # A cathedral on its back: golden windows, a ridge roof in the team's colour.
    m.add(hull([(0.2, 0.3, H + 0.22), (0.12, 0.27, H + 0.56), (-1.0, 0.32, H + 0.22), (-0.96, 0.28, H + 0.56)], "mech", 0.03, both=True), bone="body")
    for i in range(5):
        x = 0.02 - 0.21 * i
        m.add(both(slab([(-0.055, 0), (-0.055, 0.15), (0, 0.23), (0.055, 0.15), (0.055, 0)], 0.04, bevel=0).rot("x", 6).move(x, 0.3, H + 0.3).glow("#fff3b0", "#ffb52e", (x, 0.33, H + 0.36), 0.22),
                   hull([(x + 0.085, 0.28, H + 0.22), (x + 0.125, 0.28, H + 0.22), (x + 0.085, 0.4, H + 0.22), (x + 0.125, 0.4, H + 0.22), (x + 0.085, 0.27, H + 0.62), (x + 0.125, 0.27, H + 0.62), (x + 0.085, 0.33, H + 0.5), (x + 0.125, 0.33, H + 0.5)], "mech_pale", 0.008)), bone="body")
    m.add(hull([(0.2, 0.33, H + 0.55), (-1.04, 0.35, H + 0.55), (0.06, 0.05, H + 0.82), (-0.94, 0.05, H + 0.84), (0.2, 0.32, H + 0.6), (-1.04, 0.34, H + 0.6)], bevel=0.02, both=True).team(), bone="body")
    m.add(hull([(0.12, 0.03, H + 0.78), (-1.0, 0.03, H + 0.8), (0.02, 0.022, H + 0.89), (-0.96, 0.022, H + 0.92)], "gold", 0.01, both=True), bone="body")
    for x in (0.02, -0.46, -0.94):
        m.add(lathe([(0.0, 0.07), (0.05, 0.08), (0.12, 0.04), (0.34, 0)], 6, "gold", axis="z").move(x, 0, H + 0.84), bone="body")
    m.add(both(slab([(-0.14, 0), (0.14, 0), (0.14, -0.4), (0, -0.52), (-0.14, -0.4)], 0.035, bevel=0.008).rot("x", 3).move(-0.28, 0.72, H + 0.06).team()), bone="cloth.L")
    # The prow is a dragon: brow, golden eyes, a long upper jaw and a ram for the lower.
    m.add(hull([(0.42, 0.34, H + 0.06), (0.4, 0.3, H + 0.36), (0.9, 0.24, H + 0.06), (0.86, 0.2, H + 0.3), (0.6, 0.12, H + 0.46), (0.98, 0.1, H + 0.26), (0.7, 0.3, H + 0.02)], "mech", 0.03, both=True), bone="head")
    m.add(hull([(0.86, 0.21, H + 0.05), (0.86, 0.17, H + 0.24), (1.62, 0.09, H + 0.1), (1.6, 0.08, H + 0.18), (1.74, 0.05, H + 0.06), (1.74, 0.05, H + 0.2), (1.5, 0.1, H + 0.06)], "mech_pale", 0.022, both=True), bone="head")
    m.add(both(gem((0.84, 0.235, H + 0.2), (0.06, 0.12, 0.075), (0.5, 1, 0.35), "#fff6c0", "#ffb52e"), hull([(0.68, 0.24, H + 0.3), (0.98, 0.15, H + 0.25), (0.66, 0.28, H + 0.25), (0.98, 0.2, H + 0.22), (0.5, 0.26, H + 0.46), (0.42, 0.32, H + 0.42)], "gold", 0.012),
               tube([(0.5, 0.24, H + 0.38), (0.3, 0.34, H + 0.5), (0.08, 0.42, H + 0.72)], [0.06, 0.05, 0], 6, "gold")), bone="head")
    m.add(both(hull([(1.6, 0.05, H + 0.19), (1.7, 0.05, H + 0.19), (1.65, 0.09, H + 0.2), (1.66, 0.05, H + 0.28)], "gold", 0.006)), bone="head")
    m.add(hull([(0.9, 0.215, H + 0.02), (1.66, 0.09, H + 0.03), (0.9, 0.2, H + 0.06), (1.66, 0.08, H + 0.08)], "gold", 0.008, both=True), bone="head")
    m.add(hull([(0.3, 0.32, H - 0.36), (0.36, 0.34, H - 0.12), (0.9, 0.2, H - 0.36), (0.9, 0.22, H - 0.16), (1.7, 0.02, H - 0.34), (1.56, 0.05, H - 0.2), (0.6, 0.12, H - 0.46)], "mech", 0.028, both=True), bone="jaw")
    m.add(both(hull([(0.5, 0.33, H - 0.18), (1.5, 0.075, H - 0.24), (0.5, 0.34, H - 0.13), (1.5, 0.08, H - 0.19), (1.0, 0.24, H - 0.17)], "gold", 0.008)), bone="jaw")
    m.add(lathe([(-0.16, 0), (-0.06, 0.1), (0.08, 0.1), (0.2, 0)], 8).move(1.32, 0, H - 0.05).glow("#ffffff", "#ff6a3a", (1.32, 0, H - 0.05), 0.16), bone="spark")
    # Engines: three drums across the stern.
    for y, z in ((-0.36, 0.02), (0, 0.14), (0.36, 0.02), (0, -0.2)):
        m.add(lathe([(-0.18, 0.1), (-0.15, 0.17), (0.02, 0.17), (0.02, 0.15), (0.2, 0.15)], 9, "mech", smooth=30).bevel(0.012, 45).move(-1.42, y, H + z), ring((-1.46, y, H + z), 0.19, 0.06, 9, hole=0.14), bone="body")
        m.add(plume((-1.58, y, H + z), (-1, 0, 0), 0.42, 0.13), bone="jets")
    # A lantern on the keel.
    m.add(lathe([(-0.32, 0), (-0.2, 0.07), (-0.05, 0.1), (0.05, 0.05)], 7, "gold", axis="z").move(-0.3, 0, H - 0.42), bone="body")
    m.info["air"] = True

    def base(t, k=0.7, spark=0.01):
        return {"jets": dict(s=(k * (1 + 0.12 * wave(t, 6)), 1, 1)), "spark": dict(s=spark), "cloth.L": (3 * wave(t, 2), 4 * wave(t, 2, 0.2), 0), "cloth.R": (-3 * wave(t, 2), 4 * wave(t, 2, 0.2), 0)}

    def idle(t):
        return {**base(t), "body": dict(p=(0, 0, 0.03 * wave(t)), r=(0.8 * wave(t, 1, 0.3), 0.6 * wave(t, 1, 0.1), 0)), "jaw": (0, 1.5 + 1.5 * wave(t, 1, 0.2), 0)}

    def walk(t):
        return {**base(t, 1.2), "body": dict(p=(0, 0, 0.025 * wave(t)), r=(1.2 * wave(t, 1, 0.3), 2.5, 0)), "jaw": (0, 1, 0)}

    def attack(t):   # its beams come without a pause: this goes round
        return {**base(t, 0.8, 0.8 + 0.3 * wave(t, 3)), "body": dict(p=(-0.015 * (1 + wave(t, 2)), 0, 0)), "jaw": (0, 9 + 2 * wave(t, 2), 0), "head": (0, -3, 0)}

    def cast(t):    # the colossal shot: the jaws open, light gathers, it kicks
        k = curve(t, (0, 0), (0.6, 1), (0.72, 1), (1, 0))
        kick = curve(t, (0.62, 0), (0.67, 1), (1, 0))
        return {**base(t, 0.8, max(0.01, (2.6 * k if t < 0.66 else 0.01))), "jaw": (0, 24 * k, 0), "head": (0, -12 * k, 0), "body": dict(p=(-0.25 * kick, 0, 0), r=(0, -4 * kick, 0))}

    def death(t):
        k = t * t
        return {**base(t, 0.5), "root": dict(r=(-24 * k, 24 * k, 16 * k), p=(0.3 * t, 0, -0.45 * k)), "jaw": dict(r=(0, 40 * k, 14 * k), p=(0.2 * k, 0, -0.2 * k)), "head": dict(r=(20 * k, -16 * k, -20 * k), p=(0.3 * k, 0, 0.1 * k)), "jets": dict(s=max(0.01, 1 - t))}
    m.clip("idle", 4.0, idle, True)
    m.clip("walk", 2.0, walk, True)
    m.clip("attack", 0.8, attack, True, hit=0.0)
    m.clip("cast", 1.6, cast, hit=1.05)
    m.clip("death", 1.6, death)
    m.build()
