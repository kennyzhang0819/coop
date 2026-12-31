"""The Beasts' units but the first three (beasts.py). What each is known by is in the line above it."""
from beasts_kit import *


# A round rust back, a steel shovel of a head, one glowing eye on each side, pale striped legs. The team's: the collar.
def ore_beetle():
    m = Model("ore_beetle", "beasts")
    m.bone("body", (-0.05, 0, 0.26))
    m.bone("head", (0.14, 0, 0.27), "body")
    m.bone("jaw.L", (0.3, 0.1, 0.18), "head")
    m.bone("back", (0.02, 0, 0.36), "body")
    for i, x in enumerate((0.12, -0.06, -0.24)):
        m.bone(f"leg{i}.L", (x, 0.17, 0.22), "body")
    m.add(ell((-0.12, 0, 0.27), (0.33, 0.24, 0.15), "b_chitin"), bone="body")
    # Two wing cases, a dark seam between, ember pits along the sides.
    case = shell((-0.16, 0.012, 0.25), (0.34, 0.29, 0.3), "b_rust", (4, 176), (-8, 82), (7, 4), 0.012)
    m.add(both(case), bone="back")
    for x, h in ((-0.06, 0.545), (-0.2, 0.545), (-0.34, 0.47)):   # ribs over the cases
        rib = tube([(x, 0.05, h), (x - 0.01, 0.16, h - 0.05), (x - 0.02, 0.24, h - 0.16)], [0.014, 0.026, 0.014], 5, "b_rust")
        m.add(both(rib.set(lift=0.16)), bone="back")
    m.add(both(*[horn([(x, 0.2, 0.47 - 0.02 * i), (x - 0.03, 0.25, 0.53 - 0.02 * i), (x - 0.09, 0.27, 0.56 - 0.03 * i)], 0.02, "b_rust", 5) for i, x in enumerate((-0.13, -0.27))]), bone="back")
    for x, y, z, s in ((-0.02, 0.255, 0.36, 0.034), (-0.18, 0.272, 0.36, 0.04), (-0.33, 0.225, 0.35, 0.034)):
        m.add(both(rock((x, y, z), (s, s * 0.7, s), 5, "b_rust", 0, 9).glow("#fff0a0", "#ff8a1e", (x, y + 0.02, z), s)), bone="back")
    # Collar.
    m.add(hull([(0.2, 0.11, 0.42), (0.2, 0.2, 0.3), (0.17, 0.23, 0.22), (0.02, 0.15, 0.545), (0.0, 0.27, 0.38), (0.0, 0.29, 0.24), (0.21, 0.0, 0.46), (0.0, 0.0, 0.58)], bevel=0.018, both=True).team(), bone="body")
    m.add(both(horn([(0.04, 0.2, 0.47), (0.05, 0.27, 0.53), (0.12, 0.3, 0.57)], 0.03, n=5)), bone="body")
    # The shovel.
    m.add(hull([(0.16, 0.14, 0.2), (0.17, 0.15, 0.36), (0.2, 0.06, 0.45), (0.33, 0.15, 0.34), (0.32, 0.17, 0.18), (0.36, 0.06, 0.4)], "b_chitin", 0.016, both=True).set(lift=0.12), bone="head")
    m.add(hull([(0.32, 0.18, 0.13), (0.31, 0.17, 0.35), (0.34, 0.07, 0.42), (0.48, 0.2, 0.1), (0.47, 0.17, 0.22), (0.5, 0.07, 0.27), (0.53, 0.09, 0.09)], "mech", 0.018, both=True).set(lift=0.12), bone="head")
    m.add(both(hull([(0.46, 0.2, 0.1), (0.46, 0.12, 0.1), (0.5, 0.16, 0.14), (0.61, 0.17, 0.05), (0.6, 0.12, 0.05)], "mech_pale", 0.01)), bone="head")
    m.add(hull([(0.48, 0.05, 0.12), (0.5, 0.0, 0.17), (0.65, 0.03, 0.06), (0.62, 0.0, 0.05)], "mech_pale", 0.01, both=True), bone="head")
    m.add(both(eye((0.27, 0.165, 0.33), (0.055, 0.045), (0.35, 1, 0.6))), bone="head")
    m.add(both(horn([(0.3, 0.12, 0.15), (0.42, 0.24, 0.12), (0.56, 0.24, 0.08), (0.64, 0.17, 0.05)], 0.034, "bone", 6)), bone="jaw.L")
    for i, (x, fx) in enumerate(((0.12, 0.2), (-0.06, -0.05), (-0.24, -0.33))):
        y = 0.35 if i != 1 else 0.38
        m.add(both(*limb(f"leg{i}.L", [(x, 0.15, 0.22), ((x + fx) / 2, y - 0.05, 0.25), (fx, y, 0.0)], [0.045, 0.04, 0], "b_chitin", "bone")))
    m.info["stride"] = 0.62

    def idle(t):
        return {"body": dict(p=(0, 0, 0.008 * wave(t))), "head": (0, 3 * wave(t, 1, 0.2), 7 * wave(t, 1, 0.4)), "jaw.L": (0, 0, 8 * max(0, wave(t, 2))), "jaw.R": (0, 0, -8 * max(0, wave(t, 2))), "back": dict(s=1 + 0.015 * wave(t, 1, 0.1))}

    def walk(t):
        d = scuttle(t, tripod(), 28, 26)
        d.update({"body": dict(p=(0, 0, 0.018 * wave(t, 2)), r=(4 * wave(t), 0, 3 * wave(t, 1, 0.2))), "head": (0, 3 * wave(t, 2, 0.2), -4 * wave(t, 1, 0.2))})
        return d

    def bite(t):
        k = curve(t, (0, 0), (0.2, -1), (0.4, 1), (0.55, 0.8), (1, 0))
        o = curve(t, (0, 0), (0.25, 1), (0.42, 0), (1, 0))
        return {"body": dict(p=(0.12 * k, 0, 0.02 * abs(k)), r=(0, -8 * k, 0)), "head": (0, -14 * o + 8 * max(0, k), 0), "jaw.L": (0, 0, 34 * o), "jaw.R": (0, 0, -34 * o)}

    def work(t):   # the shovel goes in low, lifts and throws
        k = curve(t, (0, 0), (0.25, -0.7), (0.45, 1), (0.7, 0.5), (1, 0))
        up = curve(t, (0.4, 0), (0.62, 1), (1, 0))
        return {"body": dict(p=(0.11 * k, 0, -0.01), r=(0, 7 * k - 5 * up, 0)), "head": (0, 16 * max(0, k) - 40 * up, 10 * up * math.sin(math.pi * t)), "jaw.L": (0, 0, 22 * curve(t, (0, 0), (0.3, 1), (0.5, 0), (1, 0))), "jaw.R": (0, 0, -22 * curve(t, (0, 0), (0.3, 1), (0.5, 0), (1, 0))),
                "back": dict(s=1 + 0.03 * up)}

    def death(t):
        k = curve(t, (0, 0), (0.55, 1), (0.7, 0.92), (1, 1))
        c = {f"leg{i}.{s}": ((-50 - 14 * i) * k * (1 if s == "L" else -1), 0, 0) for i in range(3) for s in "LR"}
        return {**c, "root": dict(r=(178 * k, 0, 14 * k), p=(0, 0, 0.52 * k + 0.3 * math.sin(math.pi * min(1, t / 0.55)))), "head": (0, 18 * k, 0), "jaw.L": (0, 0, 24 * k), "jaw.R": (0, 0, -24 * k)}
    m.clip("idle", 2.0, idle, True)
    m.clip("walk", 0.4, walk, True)
    m.clip("attack", 0.5, bite, hit=0.2)
    m.clip("work", 0.8, work, True, hit=0.36)
    m.clip("death", 0.7, death)
    m.build()


# A red ball about to burst: glowing blisters, spikes all round, a small cross face low in front. The team's: a ruff.
def puffer():
    m = Model("puffer", "beasts")
    m.bone("body", (0, 0, 0.36))
    m.bone("head", (0.28, 0, 0.26), "body")
    m.bone("jaw", (0.36, 0, 0.18), "head")
    m.bone("glands", (-0.05, 0, 0.42), "body")
    m.bone("legF.L", (0.16, 0.2, 0.18))
    m.bone("legB.L", (-0.2, 0.2, 0.18))
    c, R = Vector((-0.04, 0, 0.4)), (0.36, 0.36, 0.34)
    ball = ell(tuple(c), R, "b_flesh", 14, 10, smooth=60)
    ball.paint = lambda p, n: ("b_flesh", (0.07 if math.sin(p[0] * 21) * math.sin(p[1] * 19 + 1) * math.cos(p[2] * 17) > 0.2 else -0.06) + 0.08 * n.z)
    m.add(ball, bone="body")

    def on(a, e, k=1.0):
        a, e = math.radians(a), math.radians(e)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        return c + Vector((d.x * R[0], d.y * R[1], d.z * R[2])) * k, d
    # Blisters: a white core in amber, a swollen rim of skin.
    for a, e, s in ((62, 52, 0.15), (-58, 50, 0.15), (178, 62, 0.15), (118, 22, 0.12), (-122, 24, 0.12), (58, 8, 0.1), (-60, 6, 0.1), (180, 14, 0.11)):
        p, d = on(a, e, 0.93)
        rim = lathe([(-0.02, s * 1.1), (0.035, s * 1.12), (0.05, s * 0.9), (0.0, s * 0.8)], 9, "b_flesh", 30).aim(d).move(*p)
        m.add(rim.set(lift=-0.12), bone="glands")
        dome_ = lathe([(0, s * 0.92), (s * 0.4, s * 0.75), (s * 0.66, s * 0.4), (s * 0.74, 0)], 9, smooth=60).aim(d).move(*p)
        m.add(dome_.glow(SAC, SAC_RIM, p + d * s * 0.8, s * 0.8), bone="glands")
    for a, e, l in ((0, 88, 0.2), (112, 60, 0.17), (-112, 60, 0.17), (92, 34, 0.17), (-92, 34, 0.17), (150, 40, 0.18), (-150, 40, 0.18), (150, 2, 0.16), (-150, 2, 0.16), (88, -8, 0.13), (-88, -8, 0.13), (180, 38, 0.18)):
        p, d = on(a, e, 0.93)
        d2 = (d + Vector((-0.25, 0, 0.12))).normalized()
        m.add(horn([p, p + d * l * 0.55, p + d * l * 0.55 + d2 * l * 0.6], 0.05, n=6), bone="body")
    for k in range(9):   # the ruff, right behind the face
        a = math.radians((k - 4) * 34)
        q, z = math.sin(a), math.cos(a)
        m.add(tuft((0.23, q * 0.19, 0.36 + z * 0.2), (0.15, q * 0.8, z * 0.8 + 0.1), 0.25, 0.19, "white", 50, (-1, q * 0.3, z * 0.3), 0.03).team(), bone="body")
    m.add(hull([(0.2, 0.15, 0.24), (0.22, 0.13, 0.42), (0.36, 0.12, 0.42), (0.34, 0.16, 0.26), (0.46, 0.1, 0.33), (0.47, 0.09, 0.23), (0.4, 0.05, 0.45)], "b_flesh", 0.018, both=True).set(lift=0.03), bone="head")
    m.add(both(hull([(0.38, 0.03, 0.45), (0.5, 0.04, 0.38), (0.36, 0.17, 0.46), (0.45, 0.15, 0.38), (0.36, 0.1, 0.5)], "b_flesh", 0.01).set(lift=-0.18)), bone="head")
    m.add(both(eye((0.46, 0.09, 0.345), (0.05, 0.038), (1, 0.45, 0.4))), bone="head")
    m.add(hull([(0.28, 0.13, 0.24), (0.3, 0.12, 0.12), (0.49, 0.1, 0.22), (0.48, 0.08, 0.14)], "b_flesh", 0.014, both=True).set(lift=-0.05), bone="jaw")
    m.add(both(horn([(0.47, 0.085, 0.19), (0.52, 0.1, 0.24), (0.51, 0.1, 0.33)], 0.027, n=5), horn([(0.48, 0.03, 0.2), (0.51, 0.03, 0.24), (0.5, 0.03, 0.28)], 0.018, n=4)), bone="jaw")
    for n, x in (("F", 0.17), ("B", -0.22)):
        m.add(both(tube([(x, 0.17, 0.24), (x + 0.01, 0.23, 0.12), (x + 0.03, 0.24, 0.02)], [0.09, 0.08, 0.085], 8, "b_flesh").set(lift=-0.05).on(f"leg{n}.L"), *claws(x + 0.06, 0.24, 0.07, f"leg{n}.L")))
    m.info["stride"] = 0.7

    def idle(t):
        b = wave(t)
        return {"body": dict(s=(1 + 0.02 * b, 1 + 0.025 * b, 1 + 0.03 * b)), "glands": dict(s=1 + 0.035 * wave(t, 2, 0.1)), "head": (0, 3 * b, 8 * wave(t, 1, 0.3)), "jaw": (0, 6 + 5 * wave(t, 2), 0)}

    def walk(t):   # bounds along like a dropped ball
        h = abs(math.sin(math.pi * t * 2))
        d = {f"leg{n}": (0, a, 0) for n, a in (("F.L", 40 * wave(t)), ("B.R", 40 * wave(t)), ("F.R", -40 * wave(t)), ("B.L", -40 * wave(t)))}
        d.update({"body": dict(p=(0, 0, 0.07 * h), r=(7 * wave(t), 5 * wave(t, 2), 0), s=(1.05 - 0.07 * h, 1.05 - 0.07 * h, 0.93 + 0.1 * h)), "jaw": (0, 12, 0)})
        return d

    def swell(t):
        k = curve(t, (0, 0), (0.7, 1), (0.85, 0.96), (1, 0))
        q = 0.02 * wave(t, 6) * k
        return {"body": dict(p=(0, 0, 0.1 * k), s=1 + 0.26 * k + q), "glands": dict(s=1 + 0.08 * k + q), "head": (0, -20 * k, 0), "jaw": (0, 30 * k, 0)}

    def death(t):   # goes up like a bladder and is flat on the ground after
        b = curve(t, (0, 0), (0.16, 1), (0.3, 0))
        f = curve(t, (0.16, 0), (0.36, 1))
        return {"body": dict(p=(0, 0, 0.1 * b - 0.29 * f), s=(1 + 0.4 * b + 0.3 * f, 1 + 0.4 * b + 0.3 * f, 1 + 0.4 * b - 0.83 * f)), "glands": dict(s=1 + 0.3 * b - 0.7 * f), "head": (0, 10 * f, 20 * f), "jaw": (0, 30 * b, 0),
                "legF.L": dict(p=(0.16 * f, 0.18 * f, -0.02 * f), s=1 - 0.7 * f), "legF.R": dict(p=(0.16 * f, -0.18 * f, -0.02 * f), s=1 - 0.7 * f), "legB.L": dict(p=(-0.16 * f, 0.18 * f, -0.02 * f), s=1 - 0.7 * f), "legB.R": dict(p=(-0.16 * f, -0.18 * f, -0.02 * f), s=1 - 0.7 * f)}
    m.clip("idle", 1.8, idle, True)
    m.clip("walk", 0.5, walk, True)
    m.clip("attack", 0.3, swell, hit=0.2)
    m.clip("death", 0.8, death)
    m.build()


# A gold dome of plates with bone spikes, a rim like a wall, a small grey head with a hooked beak. The team's: the ridge.
def snapper():
    m = Model("snapper", "beasts")
    m.bone("body", (-0.05, 0, 0.36))
    m.bone("neck", (0.38, 0, 0.34), "body")
    m.bone("head", (0.56, 0, 0.44), "neck")
    m.bone("jaw", (0.62, 0, 0.36), "head")
    m.bone("tail", (-0.56, 0, 0.26), "body")
    m.bone("dirt", (-0.05, 0, 0.3))
    m.bone("legF.L", (0.3, 0.3, 0.28), "body")
    m.bone("legB.L", (-0.4, 0.3, 0.28), "body")
    g = "b_slate"
    m.add(ell((-0.06, 0, 0.26), (0.56, 0.42, 0.13), "b_tan", 12, 6).set(lift=-0.1), bone="body")
    # The rim, block by block.
    for k in range(14):
        a = math.radians(360 / 14 * (k + 0.5))
        c, q = math.cos(a), math.sin(a)
        m.add(hull([(x, y, z) for x, w, z in ((-0.07, 0.115, -0.04), (0.06, 0.135, -0.075), (-0.06, 0.11, 0.09), (0.045, 0.125, 0.04)) for y in (-w, w)], "b_honey", 0.014)
              .rot("z", math.degrees(math.atan2(q * 0.62, c * 0.47))).move(-0.06 + 0.6 * c, 0.46 * q, 0.34).set(lift=-0.12 + 0.05 * (k % 2)), bone="body")
    # Plates of the dome: eight round five on the ridge.
    rnd = random.Random(4)
    for k in range(10):
        a = 18 + 36 * k
        m.add(shell((-0.06, 0, 0.36), (0.57, 0.44, 0.4), "b_honey", (a - 16.5, a + 16.5), (4, 46), (2, 2), 0.02).set(lift=rnd.uniform(-0.06, 0.06)), bone="body")
        if k % 2 == 0 or k in (3, 7):
            c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
            p = Vector((-0.06 + 0.46 * c, 0.36 * q, 0.56))
            m.add(horn([p, p + Vector((c * 0.1 - 0.02, q * 0.1, 0.1)), p + Vector((c * 0.14 - 0.1, q * 0.15, 0.22))], 0.06, n=6), bone="body")
    m.add(shell((-0.06, 0, 0.36), (0.52, 0.4, 0.36), "b_honey", (0, 360), (40, 90), (10, 2), 0).set(lift=-0.35), bone="body")
    for x, w, z, l in ((0.2, 0.15, 0.665, 0.12), (-0.05, 0.17, 0.735, 0.14), (-0.31, 0.15, 0.68, 0.13)):
        m.add(hull([(x + l, w * 0.55, z), (x + l * 1.1, 0, z + 0.005), (x, w, z - 0.02), (x - l * 0.95, w * 0.6, z - 0.01), (x - l * 1.1, 0, z), (x + l * 0.4, w * 0.35, z + 0.07), (x - l * 0.5, w * 0.4, z + 0.075), (x + l, w * 0.5, z - 0.08), (x - l, w * 0.5, z - 0.08)], bevel=0.018, both=True).team(), bone="body")
        m.add(horn([(x, 0, z + 0.05), (x - 0.03, 0, z + 0.17), (x - 0.1, 0, z + 0.27)], 0.065, n=6), bone="body")
    # Neck and head.
    m.add(tube([(0.34, 0, 0.3), (0.48, 0, 0.36), (0.6, 0, 0.44)], [(0.17, 0.13), (0.14, 0.12), (0.12, 0.11)], 9, g).set(lift=-0.05), bone="neck")
    m.add(hull([(0.5, 0.12, 0.36), (0.49, 0.13, 0.52), (0.55, 0.07, 0.61), (0.68, 0.13, 0.5), (0.7, 0.05, 0.57), (0.7, 0.115, 0.37), (0.46, 0.06, 0.58)], g, 0.018, both=True).set(lift=0.08), bone="head")
    m.add(hull([(0.67, 0.105, 0.38), (0.67, 0.1, 0.5), (0.68, 0.04, 0.565), (0.84, 0.055, 0.46), (0.84, 0.05, 0.37), (0.93, 0.02, 0.36), (0.94, 0.015, 0.25), (0.9, 0.02, 0.43)], "bone", 0.014, both=True).set(lift=-0.05), bone="head")
    m.add(both(hull([(0.55, 0.07, 0.605), (0.72, 0.06, 0.56), (0.55, 0.16, 0.55), (0.7, 0.13, 0.51), (0.52, 0.13, 0.61)], g, 0.01).set(lift=-0.12)), bone="head")
    m.add(both(eye((0.655, 0.123, 0.475), (0.06, 0.045), (0.5, 1, 0.3))), bone="head")
    m.add(hull([(0.54, 0.1, 0.36), (0.56, 0.08, 0.28), (0.82, 0.045, 0.34), (0.8, 0.03, 0.28)], "bone", 0.012, both=True).set(lift=-0.22), bone="jaw")
    m.add(horn([(-0.55, 0, 0.28), (-0.68, 0, 0.24), (-0.8, 0, 0.16)], 0.09, g, 7), bone="tail")
    for n, x in (("F", 0.34), ("B", -0.42)):
        m.add(both(tube([(x - 0.02, 0.24, 0.3), (x + 0.01, 0.4, 0.2), (x + 0.03, 0.43, 0.02)], [(0.12, 0.13), 0.115, 0.115], 8, g).on(f"leg{n}.L"), *claws(x + 0.09, 0.43, 0.12, f"leg{n}.L")))
    earth(m, (-0.05, 0), (0.62, 0.5), 0.26, 3, 11)
    m.info["stride"] = 0.85
    legs = ("legF.L", "legF.R", "legB.L", "legB.R")

    def idle(t):
        return {"body": dict(p=(0, 0, 0.008 * wave(t))), "neck": (0, 4 * wave(t, 1, 0.1), 8 * wave(t, 1, 0.3)), "head": (0, -4 * wave(t, 1, 0.1), 6 * wave(t, 1, 0.2)), "jaw": (0, 3 + 3 * wave(t, 2), 0), "tail": (0, 0, 14 * wave(t)), "dirt": dug(0, t)}

    def walk(t):
        d = {n: (0, step(t, ph, 32, 0)[0], 0) for n, ph in zip(legs, (0, 0.5, 0.5, 0))}
        for n, ph in zip(legs, (0, 0.5, 0.5, 0)):
            d[n] = dict(r=d[n], p=(0, 0, step(t, ph, 0, 0.09)[1]))
        d.update({"body": dict(p=(0, 0, 0.02 * wave(t, 2, 0.1)), r=(5 * wave(t, 1, 0.2), 0, 4 * wave(t))), "neck": dict(p=(0.03 * wave(t, 2), 0, 0), r=(0, 4 * wave(t, 2), -5 * wave(t))), "tail": (0, 0, 18 * wave(t, 1, 0.1)), "dirt": dug(0, t)})
        return d

    def attack(t):   # the neck draws in, shoots out and spits
        k = curve(t, (0, 0), (0.14, -1), (0.28, 1), (0.45, 0.7), (1, 0))
        o = curve(t, (0, 0), (0.12, 0.3), (0.26, 1), (0.6, 0))
        return {"body": dict(p=(-0.04 * k, 0, 0), r=(0, -5 * k, 0)), "neck": dict(p=(0.11 * k, 0, 0.02 * k), r=(0, -10 * k, 0)), "head": (0, 6 * k - 16 * o, 0), "jaw": (0, 34 * o, 0), "dirt": dug(0, t)}

    def dig(t):
        k = curve(t, (0, 0), (0.12, 0), (0.8, 1))
        a = math.sin(math.pi * min(1, t * 1.1)) if t < 0.91 else 0
        d = {n: dict(r=((34 if n[-1] == "L" else -34) * k, 40 * wave(t, 4, 0.25 * i) * a, 0), p=(0, (-0.16 if n[-1] == "L" else 0.16) * k, 0.1 * k)) for i, n in enumerate(legs)}
        d.update({"body": dict(p=(0, 0, -0.36 * k), r=(4 * wave(t, 4) * a, 7 * a, 0)), "neck": dict(p=(-0.26 * k, 0, -0.06 * k), r=(0, 14 * k, 0)), "head": (0, -10 * k, 0), "tail": dict(p=(0.15 * k, 0, 0)), "dirt": dug(curve(t, (0.05, 0), (0.7, 1)), t)})
        return d

    def under(t):
        return mix(dig(1), {"body": dict(p=(0, 0, 0.01 * wave(t))), "dirt": dug(1, t)})

    def heave(t):
        k = curve(t, (0, 0), (0.3, 1), (1, 0))
        return mix(dig(1), {"body": dict(p=(0, 0, 0.08 * k), r=(0, -6 * k, 0)), "dirt": dict(s=1 + 0.05 * k)})

    def death(t):
        k = curve(t, (0, 0), (0.6, 1), (0.75, 0.9), (1, 1))
        d = {n: ((-24 if n[-1] == "L" else 24) * k, (10 if "F" in n else -14) * k, 0) for n in legs}
        d.update({"root": dict(r=(168 * k, 0, 20 * k), p=(0, 0, 0.78 * k + 0.25 * math.sin(math.pi * min(1, t / 0.6)))), "neck": (0, 26 * k, 12 * k), "head": (0, 14 * k, 0), "jaw": (0, 26 * k, 0), "dirt": dug(0, t)})
        return d
    m.clip("idle", 2.6, idle, True)
    m.clip("walk", 0.55, walk, True)
    m.clip("attack", 0.8, attack, hit=0.2)
    m.clip("death", 0.9, death)
    m.clip("set", 0.9, dig)
    m.clip("s_idle", 3.0, under, True)
    m.clip("s_attack", 0.6, heave, hit=0.15)
    m.build()


# A fat brown heap with a mouth from side to side, long teeth, a row of eyes, glowing sacs of bile. The team's: hide thrown over the back.
def toad():
    m = Model("toad", "beasts")
    m.bone("body", (-0.15, 0, 0.36))
    m.bone("head", (0.12, 0, 0.42), "body")
    m.bone("jaw", (0.16, 0, 0.27), "head")
    for i, (x, y) in enumerate(((-0.22, 0.16), (-0.24, -0.18), (-0.5, 0.0))):
        m.bone(f"sac{i}", (x, y, 0.62), "body")
    m.bone("legF.L", (0.2, 0.34, 0.34), "body")
    m.bone("legB.L", (-0.3, 0.38, 0.34), "body")
    m.bone("shinB.L", (-0.1, 0.56, 0.3), "legB.L")
    m.bone("tip", (-0.25, 0, 0.95), "body")
    g = "b_wart"
    skin = fuse([
        tube([(0.26, 0, 0.42), (0.05, 0, 0.45), (-0.25, 0, 0.44), (-0.5, 0, 0.36), (-0.66, 0, 0.26)], [(0.36, 0.24), (0.43, 0.32), (0.42, 0.33), (0.3, 0.24), (0.12, 0.1)], 14, g).on("body"),
        tube([(0.1, 0, 0.48), (0.35, 0, 0.5), (0.56, 0, 0.44)], [(0.38, 0.24), (0.37, 0.2), (0.24, 0.1)], 14, g).on("head"),
        *both(tube([(0.18, 0.3, 0.38), (0.26, 0.46, 0.24), (0.32, 0.46, 0.06)], [(0.13, 0.15), 0.1, 0.09], 8, g).on("legF.L"),
              tube([(-0.38, 0.28, 0.32), (-0.24, 0.46, 0.38), (-0.06, 0.54, 0.34)], [(0.18, 0.2), (0.16, 0.18), 0.12], 9, g).on("legB.L"),
              tube([(-0.04, 0.54, 0.34), (-0.2, 0.55, 0.18), (-0.26, 0.55, 0.08)], [0.12, 0.1, 0.08], 8, g).on("shinB.L"), tube([(-0.3, 0.55, 0.07), (-0.12, 0.56, 0.075), (0.0, 0.56, 0.055)], [(0.08, 0.06), (0.1, 0.07), (0.12, 0.05)], 8, g).on("shinB.L"))], 0.034, 1250, 3)
    skin.paint = lambda p, n: ("b_tan" if n.z < -0.15 and p[0] > 0.1 else g, (0.08 if math.sin(p[0] * 27 + 1) * math.sin(p[1] * 25) > 0.45 else -0.05))
    m.add(skin)
    m.add(both(*claws(0.36, 0.46, 0.12, "legF.L"), *claws(-0.04, 0.56, 0.13, "shinB.L")))
    rnd = random.Random(12)
    for i in range(26):   # warts
        a, q = rnd.uniform(-0.55, 0.2), rnd.uniform(0.24, 0.4)
        z = 0.42 + 0.3 * math.sqrt(max(0, 1 - (q / 0.45) ** 2)) * (1 - max(0, -a - 0.3))
        w = rnd.uniform(0.025, 0.05)
        m.add(rock((a, q * rnd.choice((1, -1)), z), (w, w, w), i, g, 0, 8).set(lift=0.14), bone="body")
    # The mouth: a dark gap with teeth from both sides.
    m.add(hull([(0.2, 0.36, 0.28), (0.2, 0.34, 0.4), (0.5, 0.2, 0.28), (0.52, 0.18, 0.38), (0.57, 0.0, 0.3)], "ink", 0, both=True), bone="head")
    lip = tube([(0.1, 0.42, 0.42), (0.36, 0.36, 0.42), (0.54, 0.2, 0.41), (0.6, 0.0, 0.41), (0.54, -0.2, 0.41), (0.36, -0.36, 0.42), (0.1, -0.42, 0.42)], [0.05, 0.065, 0.07, 0.07, 0.07, 0.065, 0.05], 7, g)
    m.add(lip.set(lift=0.12), bone="head")
    m.add(hull([(0.02, 0.36, 0.26), (0.05, 0.32, 0.12), (0.34, 0.33, 0.25), (0.5, 0.21, 0.24), (0.46, 0.18, 0.13), (0.6, 0.0, 0.24), (0.54, 0.0, 0.12)], g, 0.03, both=True).set(lift=-0.02), bone="jaw")
    for y, h, b in ((0.06, 0.15, "head"), (0.17, 0.18, "head"), (0.27, 0.14, "head"), (0.0, 0.17, "jaw"), (0.115, 0.13, "jaw"), (0.23, 0.2, "jaw"), (0.33, 0.13, "jaw")):
        x = 0.615 - 1.35 * y * y - (0.02 if b == "jaw" else 0)
        path = [(x, y, 0.39), (x + 0.025, y, 0.39 - h * 0.5), (x, y, 0.39 - h)] if b == "head" else [(x, y, 0.22), (x + 0.03, y, 0.22 + h * 0.5), (x + 0.01, y, 0.22 + h)]
        t = horn(path, 0.034, n=5)
        m.add(both(t) if y else t, bone=b)
    # Brow with six eyes, horns behind.
    m.add(hull([(0.4, 0.24, 0.6), (0.4, 0.2, 0.7), (0.18, 0.28, 0.62), (0.2, 0.18, 0.74), (0.5, 0.0, 0.66), (0.46, 0.0, 0.71), (0.52, 0.12, 0.6), (0.2, 0.0, 0.75)], g, 0.025, both=True).set(lift=0.02), bone="head")
    m.add(both(eye((0.525, 0.055, 0.63), (0.052, 0.045), (1, 0.1, 0.6)), eye((0.485, 0.16, 0.625), (0.06, 0.05), (1, 0.5, 0.6)), eye((0.385, 0.255, 0.635), (0.036, 0.03), (0.8, 1, 0.5))), bone="head")
    m.add(both(horn([(0.24, 0.17, 0.7), (0.17, 0.22, 0.83), (0.04, 0.24, 0.93)], 0.06, n=6), horn([(0.12, 0.3, 0.62), (0.05, 0.38, 0.71), (-0.06, 0.41, 0.77)], 0.045, n=6)), bone="head")
    # Hide in the team's colour under the sacs.
    for x, y, d, l, w in ((0.0, 0.12, (-0.2, 0.9, 0.0), 0.42, 0.42), (-0.28, 0.14, (-0.35, 0.9, 0.0), 0.42, 0.42), (-0.5, 0.1, (-0.8, 0.55, -0.2), 0.34, 0.36)):
        m.add(both(tuft((x, y, 0.79 if x > -0.4 else 0.66), d, l, w, "white", 62, (0, 0.1, 1), 0.04, 0.45).team()), bone="body")
    # Sacs: a skin of amber with a hot heart.
    for i, (x, y, z, s) in enumerate(((-0.2, 0.17, 0.82, 0.19), (-0.24, -0.18, 0.8, 0.165), (-0.52, 0.0, 0.66, 0.17))):
        egg = ell((x, y, z), (s, s, s * 1.05), n=11, rings=8, smooth=70)
        m.add(egg.glow("#fbf7a0", "#a89a10", (x + s * 0.3, y - s * 0.45, z + s), s * 1.15), bone=f"sac{i}")
        m.add(lathe([(-0.05, s * 1.02), (0.0, s * 1.12), (0.05, s * 1.0)], 10, g, axis="z").move(x, y, z - s * 0.45).set(lift=-0.1), bone=f"sac{i}")
    for x, y, z, s in ((-0.03, 0.02, 0.8, 0.075), (-0.42, 0.24, 0.65, 0.07), (-0.4, -0.25, 0.64, 0.08)):
        m.add(ell((x, y, z), (s, s, s), n=8, rings=6, smooth=70).glow("#f4ec78", "#a89a10", (x, y, z + s), s * 1.3), bone="body")
    m.info["stride"] = 1.1

    def idle(t):
        b = wave(t)
        return {"body": dict(s=(1, 1 + 0.02 * b, 1 + 0.025 * b)), "head": (0, 2 * wave(t, 1, 0.2), 5 * wave(t, 1, 0.4)), "jaw": (0, 3 + 3 * b, 0), **{f"sac{i}": dict(s=1 + 0.05 * wave(t, 2, 0.3 * i)) for i in range(3)}}

    def walk(t):   # hops
        h = math.sin(math.pi * min(1, t / 0.6)) if t < 0.6 else 0
        q = curve(t, (0, 1), (0.25, -1), (0.6, -0.4), (0.8, 1), (1, 1))
        return {"body": dict(p=(0, 0, 0.17 * h - 0.04 * max(0, q) * (1 - h)), r=(0, -9 * wave(t, 1, 0.05), 0)), "legB.L": (0, -34 * q + 26, 0), "legB.R": (0, -34 * q + 26, 0), "shinB.L": (0, 46 * max(0, -q), 0), "shinB.R": (0, 46 * max(0, -q), 0),
                "legF.L": (0, 24 * q - 12, 0), "legF.R": (0, 24 * q - 12, 0), "jaw": (0, 6 * h, 0), **{f"sac{i}": dict(s=1 + 0.07 * wave(t, 1, 0.3 + 0.1 * i)) for i in range(3)}}

    def attack(t):   # squats, throws the sacs' load over its head
        k = curve(t, (0, 0), (0.18, -1), (0.32, 1), (0.5, 0.6), (1, 0))
        lo, up = max(0, -k), max(0, k)
        return {"body": dict(p=(-0.05 * lo + 0.03 * up, 0, -0.08 * lo + 0.03 * up), r=(0, 10 * up - 14 * lo, 0)), "head": (0, -8 * lo - 6 * up, 0), "jaw": (0, 28 * up + 4 * lo, 0),
                "legF.L": (0, 12 * lo - 8 * up, 0), "legF.R": (0, 12 * lo - 8 * up, 0), **{f"sac{i}": dict(s=(1 + 0.22 * lo - 0.12 * up, 1 + 0.22 * lo - 0.12 * up, 1 + 0.1 * lo + 0.3 * up)) for i in range(3)}}

    def death(t):
        k = curve(t, (0, 0), (0.5, 1), (0.65, 0.93), (1, 1))
        f = curve(t, (0.3, 0), (0.9, 1))
        return {"root": dict(r=(0, 0, 14 * k)), "body": dict(p=(0, 0, -0.16 * k), s=(1 + 0.08 * k, 1 + 0.16 * k, 1 - 0.32 * k), r=(12 * k, 0, 0)), "head": (0, 10 * k, 8 * k), "jaw": (0, 8 * k, 0), **{f"sac{i}": dict(s=(1 + 0.1 * f, 1 + 0.1 * f, 1 - 0.75 * f)) for i in range(3)},
                "legF.L": (-40 * k, 0, 10 * k), "legF.R": (44 * k, 0, -10 * k), "legB.L": (-14 * k, 20 * k, 0), "legB.R": (14 * k, 30 * k, 0)}
    m.clip("idle", 2.8, idle, True)
    m.clip("walk", 0.6, walk, True)
    m.clip("attack", 0.8, attack, hit=0.22)
    m.clip("death", 0.9, death)
    m.build()


# Grey plates over orange scales, two bone scythes for arms, tall spines on the back, a long flat jaw. The team's: the scutes along the spine.
def croc():
    m = Model("croc", "beasts")
    m.bone("body", (-0.2, 0, 0.42))
    m.bone("head", (0.5, 0, 0.42), "body")
    m.bone("jaw", (0.58, 0, 0.34), "head")
    m.bone("tail", (-0.7, 0, 0.34), "body")
    m.bone("tail2", (-1.05, 0, 0.2), "tail")
    m.bone("spines", (-0.2, 0, 0.45), "body")
    m.bone("dirt", (-0.15, 0, 0.3))
    m.bone("arm.L", (0.36, 0.28, 0.56), "body")
    m.bone("blade.L", (0.62, 0.52, 0.86), "arm.L")
    m.bone("legF.L", (0.12, 0.3, 0.34), "body")
    m.bone("legB.L", (-0.5, 0.3, 0.34), "body")
    m.bone("tip", (0.9, 0, 0.5), "head")
    g = "b_rust"
    skin = fuse([
        tube([(0.5, 0, 0.42), (0.25, 0, 0.46), (-0.15, 0, 0.46), (-0.5, 0, 0.4), (-0.78, 0, 0.32)], [(0.2, 0.17), (0.31, 0.25), (0.33, 0.26), (0.27, 0.21), (0.16, 0.14)], 12, g).on("body"),
        tube([(-0.66, 0, 0.34), (-0.9, 0, 0.25), (-1.1, 0, 0.17)], [(0.18, 0.16), (0.12, 0.12), (0.085, 0.09)], 9, g).on("tail"),
        tube([(-1.04, 0, 0.19), (-1.22, 0, 0.13), (-1.36, 0, 0.13)], [(0.09, 0.09), (0.06, 0.07), (0.02, 0.03)], 8, g).on("tail2"),
        *both(tube([(0.1, 0.22, 0.4), (0.12, 0.46, 0.3), (0.16, 0.52, 0.05)], [(0.15, 0.16), 0.11, 0.085], 8, g).on("legF.L"),
              tube([(-0.48, 0.2, 0.38), (-0.44, 0.46, 0.3), (-0.5, 0.52, 0.05)], [(0.18, 0.18), 0.13, 0.09], 8, g).on("legB.L"))], 0.036, 1100, 3)
    skin.paint = lambda p, n: ("b_tan" if n.z < -0.4 else g, 0.1 * (1 if math.sin(p[0] * 40) * math.sin(p[1] * 30 + p[2] * 34) > 0 else -0.6))
    m.add(skin)
    m.add(both(*claws(0.21, 0.52, 0.13, "legF.L"), *claws(-0.45, 0.52, 0.13, "legB.L")))
    # Plates, lapped to the rear, each side of the ridge.
    for i, (x, w, z, l) in enumerate(((0.32, 0.3, 0.62, 0.17), (0.07, 0.35, 0.68, 0.18), (-0.2, 0.36, 0.68, 0.18), (-0.46, 0.31, 0.6, 0.17), (-0.7, 0.21, 0.47, 0.14))):
        m.add(both(hull([(x + l, 0.05, z + 0.01), (x - l, 0.05, z + 0.07), (x + l * 0.9, w * 0.62, z - 0.05), (x - l * 1.15, w * 0.68, z - 0.01), (x + l * 0.7, w, z - 0.22), (x - l, w * 1.08, z - 0.2), (x + l, 0.05, z - 0.07), (x - l, 0.05, z - 0.04), (x + l * 0.5, w * 0.97, z - 0.28), (x - l * 0.8, w, z - 0.27)], "b_slate", 0.02).set(lift=0.04 * (i % 2) - 0.02)), bone="body")
        s = (0.1, 0.115, 0.115, 0.1, 0.08)[i]
        m.add(hull([(x + l * 0.95, s * 0.6, z + 0.03), (x - l * 0.95, s, z + 0.08), (x + l, 0, z + 0.04), (x - l * 1.25, 0, z + 0.12), (x + l * 0.5, 0, z + 0.12), (x - l * 0.8, 0, z + 0.19), (x + l * 0.8, s * 0.6, z - 0.04), (x - l * 0.9, s, z - 0.02)], bevel=0.016, both=True).team(), bone="body")
    for x, y, h, z in ((0.14, 0.17, 0.42, 0.66), (-0.13, 0.19, 0.58, 0.7), (-0.4, 0.17, 0.5, 0.63), (-0.63, 0.12, 0.34, 0.52)):
        m.add(both(horn([(x, y, z - 0.05), (x - 0.03, y + 0.05, z + h * 0.45), (x - 0.13, y + 0.09, z + h * 0.8), (x - 0.26, y + 0.1, z + h)], 0.056, n=6)), bone="spines")
    for x, z in ((-0.88, 0.37), (-1.04, 0.29), (-1.18, 0.22)):
        m.add(horn([(x + 0.03, 0, z - 0.04), (x - 0.02, 0, z + 0.07), (x - 0.1, 0, z + 0.13)], 0.05, n=5), bone="tail" if x > -1 else "tail2")
    # Head: long, flat, plated on top, teeth outside.
    m.add(hull([(0.46, 0.19, 0.4), (0.46, 0.18, 0.52), (0.5, 0.09, 0.6), (0.7, 0.16, 0.5), (0.72, 0.17, 0.4), (0.7, 0.08, 0.56), (1.06, 0.1, 0.42), (1.05, 0.085, 0.48), (1.12, 0.05, 0.41), (1.1, 0.04, 0.48)], g, 0.018, both=True).set(lift=0.05), bone="head")
    m.add(hull([(0.42, 0.13, 0.56), (0.44, 0.0, 0.66), (0.72, 0.12, 0.55), (0.78, 0.0, 0.58), (0.68, 0.0, 0.64), (0.62, 0.17, 0.53), (0.42, 0.19, 0.5)], "b_slate", 0.016, both=True).set(lift=0.05), bone="head")
    m.add(both(hull([(0.62, 0.08, 0.6), (0.78, 0.07, 0.57), (0.62, 0.18, 0.56), (0.75, 0.15, 0.53), (0.63, 0.13, 0.63)], "b_slate", 0.01).set(lift=-0.08)), bone="head")
    m.add(both(eye((0.73, 0.155, 0.51), (0.055, 0.04), (0.6, 1, 0.5))), bone="head")
    m.add(both(rock((1.05, 0.055, 0.49), (0.035, 0.03, 0.025), 3, g, 0, 8)), bone="head")
    m.add(hull([(0.48, 0.16, 0.38), (0.5, 0.13, 0.28), (1.02, 0.08, 0.36), (1.0, 0.06, 0.3)], "b_tan", 0.016, both=True).set(lift=-0.1), bone="jaw")
    for i in range(5):
        x = 0.74 + 0.075 * i
        m.add(both(horn([(x, 0.155 - 0.013 * i, 0.42), (x + 0.01, 0.17 - 0.013 * i, 0.37), (x + 0.005, 0.165 - 0.013 * i, 0.32)], 0.024, n=4)), bone="head")
    # Arms: a grey upper arm up and out, then the scythe that comes down in front.
    m.add(both(tube([(0.3, 0.22, 0.54), (0.44, 0.42, 0.72), (0.62, 0.53, 0.88)], [(0.13, 0.13), (0.11, 0.11), (0.1, 0.1)], 8, g)), bone="arm.L")
    m.add(both(hull([(0.32, 0.3, 0.72), (0.4, 0.2, 0.74), (0.56, 0.48, 0.98), (0.64, 0.4, 0.96), (0.4, 0.42, 0.62), (0.6, 0.6, 0.84), (0.46, 0.34, 0.88)], "b_slate", 0.018)), bone="arm.L")
    m.add(both(tube([(0.55, 0.5, 0.83), (0.68, 0.56, 0.93), (0.88, 0.58, 0.86), (1.06, 0.55, 0.62), (1.14, 0.48, 0.32), (1.13, 0.4, 0.04)], [(0.05, 0.08), (0.065, 0.11), (0.06, 0.115), (0.05, 0.1), (0.035, 0.07), 0], 8, "bone", smooth=45)), bone="blade.L")
    m.add(both(ring_of((0.64, 0.55, 0.91), (1, 0.25, 0.25), 0.1, "b_slate")), bone="blade.L")
    earth(m, (-0.15, 0), (0.72, 0.56), 0.3, 5, 12)
    m.info["stride"] = 1.4
    legs = ("legF.L", "legF.R", "legB.L", "legB.R")

    def idle(t):
        b = wave(t)
        return {"body": dict(p=(0, 0, 0.01 * b)), "head": (0, 2 * b, 7 * wave(t, 1, 0.3)), "jaw": (0, 5 + 5 * wave(t, 2), 0), "tail": (0, 0, 9 * b), "tail2": (0, 0, 14 * wave(t, 1, -0.15)), "arm.L": (2 * b, -2 * b, 0), "arm.R": (-2 * b, -2 * b, 0), "blade.L": (0, 4 * wave(t, 1, 0.1), 0), "blade.R": (0, 4 * wave(t, 1, 0.1), 0), "dirt": dug(0, t)}

    def walk(t):
        d = scuttle(t, list(zip(legs, (0, 0.5, 0.5, 0))), 32, 20)
        d.update({"body": dict(p=(0, 0, 0.015 * wave(t, 2)), r=(3 * wave(t), 0, 6 * wave(t, 1, 0.2))), "head": (0, 0, -8 * wave(t, 1, 0.2)), "tail": (0, 0, -14 * wave(t, 1, 0.15)), "tail2": (0, 0, -18 * wave(t)), "jaw": (0, 6, 0),
                  "arm.L": (0, -14 * wave(t), 0), "arm.R": (0, 14 * wave(t), 0), "blade.L": (0, 10 * wave(t, 1, 0.1) - 14, 0), "blade.R": (0, -10 * wave(t, 1, 0.1) - 14, 0), "dirt": dug(0, t)})
        return d

    def attack(t):
        k = curve(t, (0, 0), (0.2, -1), (0.38, 1), (0.55, 0.7), (1, 0))
        up, dn = max(0, -k), max(0, k)
        return {"body": dict(p=(0.08 * k, 0, 0.03 * up), r=(0, -7 * up + 4 * dn, 0)), "arm.L": (0, -40 * up + 26 * dn, 0), "arm.R": (0, -40 * up + 26 * dn, 0), "blade.L": (0, -46 * up + 6 * dn, 0), "blade.R": (0, -46 * up + 6 * dn, 0), "jaw": (0, 26 * up, 0), "dirt": dug(0, t)}

    def dig(t):
        k = curve(t, (0, 0), (0.12, 0), (0.85, 1))
        a = math.sin(math.pi * min(1, t * 1.1)) if t < 0.91 else 0
        d = {n: dict(r=(0, 0, 40 * wave(t, 4, 0.25 * i) * a), p=(0, (-0.2 if n[-1] == "L" else 0.2) * k, 0.06 * k)) for i, n in enumerate(legs)}
        d.update({"body": dict(p=(0, 0, -0.5 * k), r=(4 * wave(t, 4) * a, 8 * a, 0)), "head": dict(p=(-0.26 * k, 0, -0.06 * k), r=(0, 14 * k, 0)), "tail": dict(p=(0.24 * k, 0, -0.06 * k)), "tail2": dict(p=(0.24 * k, 0, 0)), "spines": dict(p=(0, 0, 0.12 * k)),
                  "arm.L": dict(p=(-0.3 * k, -0.2 * k, -0.24 * k), r=(0, 50 * k + 20 * a * wave(t, 4), 0)), "arm.R": dict(p=(-0.3 * k, 0.2 * k, -0.24 * k), r=(0, 50 * k - 20 * a * wave(t, 4), 0)), "blade.L": (0, 40 * k, 0), "blade.R": (0, 40 * k, 0), "dirt": dug(curve(t, (0.05, 0), (0.75, 1)), t)})
        return d

    def under(t):
        return mix(dig(1), {"body": dict(p=(0, 0, 0.008 * wave(t))), "spines": (0, 3 * wave(t, 1, 0.2), 0), "dirt": dug(1, t)})

    def stab(t):   # the spines go down into the ground and come up again; the line of them is the view's
        k = curve(t, (0, 0), (0.12, 1), (0.4, 0.9), (0.62, -0.2), (1, 0))
        return mix(dig(1), {"spines": dict(p=(0, 0, -0.36 * max(0, k) + 0.12 * max(0, -k)), r=(0, 10 * k, 0)), "body": dict(p=(0, 0, 0.03 * k)), "dirt": dict(s=(1 + 0.05 * k, 1 + 0.05 * k, 1 + 0.12 * k))})

    def death(t):
        k = curve(t, (0, 0), (0.55, 1), (0.7, 0.93), (1, 1))
        return {"root": dict(r=(150 * k, 0, -14 * k), p=(0, 0, 0.62 * k + 0.12 * math.sin(math.pi * k))), "head": (0, 22 * k, 16 * k), "jaw": (0, 30 * k, 0), "tail": (0, 10 * k, 20 * k), "tail2": (0, 0, 24 * k), "arm.L": (-30 * k, -24 * k, 0), "arm.R": (20 * k, 30 * k, 0), "blade.R": (0, -60 * k, 0),
                "spines": dict(s=(1, 1, 1 - 0.45 * k)), "legF.L": (-26 * k, 0, 16 * k), "legF.R": (30 * k, 0, 0), "legB.L": (-30 * k, 0, -10 * k), "legB.R": (22 * k, 0, 10 * k), "dirt": dug(0, t)}
    m.clip("idle", 2.6, idle, True)
    m.clip("walk", 0.5, walk, True)
    m.clip("attack", 0.8, attack, hit=0.28)
    m.clip("death", 1.0, death)
    m.clip("set", 1.2, dig)
    m.clip("s_idle", 3.0, under, True)
    m.clip("s_attack", 0.8, stab, hit=0.1)
    m.build()


# A queen bee on her feet: striped honey belly with a sting, four blue wings, eyes like embers, a drop of royal jelly in her arms. The team's: the ruff.
def nurse():
    m = Model("nurse", "beasts")
    m.bone("body", (0.05, 0, 0.72))
    m.bone("belly", (-0.18, 0, 0.68), "body")
    m.bone("sting", (-0.95, 0, 0.42), "belly")
    m.bone("head", (0.38, 0, 0.88), "body")
    m.bone("drop", (0.55, 0, 0.42), "body")
    m.bone("wingA.L", (0.05, 0.14, 1.02), "body")
    m.bone("wingB.L", (-0.1, 0.12, 0.98), "body")
    for i, x in enumerate((0.26, 0.05, -0.1)):
        m.bone(f"leg{i}.L", (x, 0.18, 0.64), "body")
    m.bone("tip", (0.72, 0, 0.75), "head")
    # Belly: rings, each its own band.
    path = [(-0.12, 0.74, 0.17), (-0.24, 0.77, 0.27), (-0.4, 0.76, 0.33), (-0.57, 0.7, 0.34), (-0.73, 0.61, 0.3), (-0.87, 0.5, 0.21), (-0.98, 0.4, 0.1)]
    for i in range(6):
        (x0, z0, r0), (x1, z1, r1) = path[i], path[i + 1]
        a, b = Vector((x0, 0, z0)), Vector((x1, 0, z1))
        q = tube([a, a.lerp(b, 0.12), a.lerp(b, 0.85), a.lerp(b, 1.12)], [(r0 * 0.95, r0 * 0.9), (r0 * 1.04, r0 * 0.98), (max(r1, r0 * 0.9) * 1.06, max(r1, r0 * 0.9) * 1.0), (r1 * 0.92, r1 * 0.88)], 14, ("b_honey", "b_chitin")[i % 2], smooth=32)
        m.add(q.set(lift=0.05 if i % 2 == 0 else -0.02), bone="belly")
    m.add(horn([(-0.94, 0, 0.44), (-1.1, 0, 0.3), (-1.17, 0, 0.12)], 0.085, "b_chitin", 7).set(lift=0.1), bone="sting")
    # Chest, fur of the ruff.
    m.add(ell((0.1, 0, 0.8), (0.3, 0.26, 0.25), "b_slate", 12, 8), bone="body")
    rnd = random.Random(3)
    for row, (x, r, l, n) in enumerate(((0.3, 0.17, 0.27, 9), (0.17, 0.24, 0.3, 11), (0.02, 0.24, 0.28, 10))):
        for k in range(n):
            a = math.radians((k - (n - 1) / 2) * 280 / n + row * 5)
            q, z = math.sin(a), math.cos(a)
            t = tuft((x, q * r, 0.8 + z * r), (-0.7, q * 0.75, z * 0.6 + 0.05), l * rnd.uniform(0.9, 1.15), 0.2, "white" if row < 2 else "b_wing_pale", 40, (0.2, q, z), 0.035)
            m.add(t.team() if row < 2 else t, bone="body")
    # Head.
    m.add(hull([(0.32, 0.13, 0.78), (0.32, 0.16, 0.95), (0.36, 0.08, 1.08), (0.52, 0.16, 0.98), (0.56, 0.08, 1.04), (0.6, 0.12, 0.8), (0.67, 0.05, 0.92), (0.66, 0.05, 0.76), (0.46, 0.08, 0.7)], "b_chitin", 0.02, both=True).set(lift=0.08), bone="head")
    for s in (1, -1):
        m.add(ell((0.52, 0.145 * s, 0.93), (0.135, 0.085, 0.13), n=9, rings=7, smooth=70).glow("#ffb868", "#d0200c", (0.6, 0.23 * s, 1.02), 0.2), bone="head")
        m.add(tube([(0.5, 0.06 * s, 1.05), (0.6, 0.11 * s, 1.19), (0.74, 0.16 * s, 1.26)], [0.026, 0.02, 0.022], 6, "b_chitin"), bone="head")
        m.add(ell((0.77, 0.17 * s, 1.27), (0.05, 0.045, 0.045), n=7, rings=5).glow(SAC, SAC_RIM, (0.78, 0.17 * s, 1.31), 0.09), bone="head")
        m.add(horn([(0.62, 0.05 * s, 0.77), (0.72, 0.1 * s, 0.72), (0.75, 0.04 * s, 0.65)], 0.034, n=6), bone="head")
    for i in range(5):   # her crown
        a = (i - 2) * 0.55
        m.add(horn([(0.36, 0.11 * math.sin(a), 1.03), (0.31, 0.17 * math.sin(a), 1.16), (0.24, 0.21 * math.sin(a), 1.27 - 0.05 * abs(i - 2))], 0.036, "bone", 5), bone="head")
    # Wings, long and laid back.
    for b, root, tip, w, tr in (("wingA.L", (0.05, 0.12, 1.03), (-0.72, 0.8, 1.3), 0.16, 0.2), ("wingB.L", (-0.08, 0.1, 0.99), (-0.78, 0.42, 1.12), 0.1, 0.15)):
        wg = wing(root, tip, w, tr, "b_wing_blue", (7, 3), 0.05, 0.02)
        r0, d = Vector(root), (Vector(tip) - Vector(root))
        wg.paint = lambda p, n, r0=r0, d=d: ("b_wing_blue", 0.2 * ((Vector(p) - r0).dot(d) / d.length_squared) - 0.02)
        m.add(both(wg.set(noise=0.02), *veins(root, tip, w, tr, "b_wing_blue", 0.014, 3, 0.055)), bone=b)
    # Legs: four to stand on, two that hold the drop.
    for i, (hip, knee, foot, r) in enumerate((((0.26, 0.17, 0.68), (0.48, 0.27, 0.62), (0.56, 0.1, 0.44), 0.05), ((0.08, 0.2, 0.66), (0.2, 0.52, 0.6), (0.3, 0.62, 0.0), 0.06), ((-0.1, 0.2, 0.66), (-0.26, 0.54, 0.62), (-0.42, 0.66, 0.0), 0.06))):
        mid = tuple((a + b) / 2 for a, b in zip(knee, foot)) if i else None
        path = [hip, knee, foot] if not i else [hip, knee, (mid[0] + 0.02, mid[1] + 0.03, mid[2] - 0.02), foot]
        m.add(both(*limb(f"leg{i}.L", path, [r * 1.3, r, r * 0.9, 0][:len(path) - 1] + [0], "b_chitin", "b_chitin")))
    m.add(ell((0.56, 0, 0.42), (0.14, 0.14, 0.17), n=11, rings=8, smooth=70).glow("#fff4b0", "#f29a14", (0.6, 0, 0.5), 0.24), bone="drop")
    m.info["stride"] = 0.7

    def buzz(t, n, a=6):
        w = a * wave(t, n)
        return {"wingA.L": (w, 0, 0), "wingA.R": (-w, 0, 0), "wingB.L": (-w, 0, 0), "wingB.R": (w, 0, 0)}

    def idle(t):
        b = wave(t)
        return {**buzz(t, 2, 5), "body": dict(p=(0, 0, 0.015 * b)), "belly": dict(r=(0, 3 * wave(t, 1, 0.2), 0), s=1 + 0.02 * b), "sting": (0, 8 * b, 0), "head": (0, 3 * wave(t, 1, 0.1), 8 * wave(t, 1, 0.35)), "drop": dict(s=1 + 0.05 * wave(t, 2))}

    def walk(t):
        d = scuttle(t, [("leg1.L", 0), ("leg1.R", 0.5), ("leg2.L", 0.5), ("leg2.R", 0)], 20, 16)
        d.update({**buzz(t, 4, 9), "body": dict(p=(0, 0, 0.02 * wave(t, 2)), r=(3 * wave(t), 0, 0)), "belly": (0, 4 * wave(t, 2, 0.2), 5 * wave(t)), "head": (0, 2 * wave(t, 2), 0), "drop": dict(p=(0, 0, 0.01 * wave(t, 2, 0.3)))})
        return d

    def attack(t):   # the belly swings under and the sting shoots
        k = curve(t, (0, 0), (0.25, 1), (0.5, 0.85), (1, 0))
        q = curve(t, (0.1, 0), (0.25, 1), (0.4, 0))
        return {**buzz(t, 4, 14), "body": dict(p=(0.03 * k, 0, 0.1 * k), r=(0, -20 * k, 0)), "belly": (0, -44 * k, 0), "sting": dict(p=(0.08 * q, 0, -0.08 * q), r=(0, -20 * k, 0)), "head": (0, 24 * k, 0), "leg1.L": (0, 14 * k, 0), "leg1.R": (0, 14 * k, 0), "leg2.L": (0, 16 * k, 0), "leg2.R": (0, 16 * k, 0)}

    def death(t):
        k = curve(t, (0, 0), (0.6, 1), (0.74, 0.94), (1, 1))
        c = {f"leg{i}.{s}": ((-34 - 8 * i) * k * (1 if s == "L" else -1), 0, 0) for i in (1, 2) for s in "LR"}
        return {**c, "root": dict(r=(104 * k, 0, 16 * k), p=(0, 0.1 * k, 0.42 * k)), "belly": (0, -30 * k, 0), "head": (0, 28 * k, 10 * k), "drop": dict(p=(0.3 * k, 0, 0), s=1 - 0.9 * k), "wingA.L": (-20 * k, 0, 20 * k), "wingA.R": (30 * k, 0, -10 * k), "wingB.R": (20 * k, 0, 0)}
    m.clip("idle", 2.4, idle, True)
    m.clip("walk", 0.6, walk, True)
    m.clip("attack", 0.6, attack, hit=0.16)
    m.clip("death", 1.0, death)
    m.build()


# A grey bug with a red cap on its back as big as itself: yellow spots, an open white cup on top, shelves of fungus. The team's: the skirt under the cap.
def sporecap():
    m = Model("sporecap", "beasts")
    m.bone("body", (0, 0, 0.32))
    m.bone("head", (0.42, 0, 0.32), "body")
    m.bone("cap", (-0.1, 0, 0.5), "body")
    m.bone("cup", (-0.02, 0, 1.0), "cap")
    m.bone("buds", (-0.62, 0, 0.5), "body")
    for i, x in enumerate((0.26, 0.0, -0.3)):
        m.bone(f"leg{i}.L", (x, 0.24, 0.28), "body")
    m.bone("tip", (0, 0, 1.15), "cup")
    g = "b_slate"
    m.add(ell((-0.06, 0, 0.3), (0.56, 0.32, 0.17), g, 12, 8).set(lift=-0.06), bone="body")
    for i, x in enumerate((0.26, 0.02, -0.22, -0.44)):
        m.add(hull([(x + 0.13, 0.14, 0.43), (x - 0.14, 0.15, 0.47), (x + 0.12, 0.3, 0.32), (x - 0.13, 0.33, 0.34), (x + 0.1, 0.31, 0.22), (x - 0.1, 0.33, 0.22)], g, 0.018, both=True).set(lift=0.05), bone="body")
    m.add(hull([(0.4, 0.2, 0.24), (0.4, 0.2, 0.42), (0.44, 0.1, 0.5), (0.62, 0.14, 0.42), (0.66, 0.15, 0.24), (0.76, 0.06, 0.34), (0.74, 0.07, 0.22)], g, 0.02, both=True).set(lift=0.06), bone="head")
    m.add(both(eye((0.62, 0.155, 0.37), (0.055, 0.042), (0.6, 1, 0.4))), bone="head")
    m.add(both(horn([(0.68, 0.1, 0.22), (0.84, 0.17, 0.2), (0.91, 0.06, 0.15)], 0.048, n=6)), bone="head")
    m.add(both(tube([(0.62, 0.08, 0.46), (0.74, 0.16, 0.56), (0.86, 0.26, 0.55)], [0.02, 0.016, 0.01], 5, g)), bone="head")
    # Shelves of yellow fungus where cap meets bug.
    rnd = random.Random(6)
    for k in range(9):
        a = math.radians(40 * k + 20)
        c, q = math.cos(a), math.sin(a)
        s = rnd.uniform(0.13, 0.17)
        m.add(shell((-0.1 + 0.38 * c, 0.29 * q, 0.45 + 0.03 * (k % 2)), (s, s, 0.06), "b_honey", (0, 360), (-25, 90), (8, 2), 0.01), bone="body")
    # The skirt.
    for k in range(13):
        a = math.radians(360 / 13 * k)
        c, q = math.cos(a), math.sin(a)
        m.add(tuft((-0.1 + 0.3 * c, 0.28 * q, 0.62), (c, q, -0.25), 0.3 * rnd.uniform(0.92, 1.1), 0.24, "white", 40, (0, 0, 1), 0.035, 0.5).team(), bone="cap")
    # The cap, a low dome with a rim turned under.
    cap = lathe([(0.56, 0.5), (0.6, 0.9), (0.66, 1.0), (0.76, 0.985), (0.88, 0.86), (0.98, 0.64), (1.03, 0.36), (1.04, 0.0)], 16, "b_flesh", 45, "z").scale(0.52, 0.47, 1).move(-0.12, 0, 0)
    cap.rough(0.012, 2)
    cap.paint = lambda p, n: ("b_flesh", -0.02 if n.z > 0 else -0.25)
    m.add(cap, bone="cap")
    for a, e, s in ((20, 32, 0.075), (72, 46, 0.09), (118, 24, 0.08), (165, 44, 0.085), (215, 26, 0.07), (258, 44, 0.09), (308, 26, 0.08), (345, 52, 0.06), (45, 10, 0.055), (140, 62, 0.055), (285, 14, 0.055), (190, 10, 0.06)):
        a, e = math.radians(a), math.radians(e)
        d = Vector((math.cos(a) * math.cos(e) / 0.52, math.sin(a) * math.cos(e) / 0.47, math.sin(e) / 0.38)).normalized()
        p = (-0.12 + 0.52 * math.cos(a) * math.cos(e), 0.47 * math.sin(a) * math.cos(e), 0.68 + 0.36 * math.sin(e))
        m.add(lathe([(-0.02, s), (0.012, s * 0.9), (0.024, s * 0.5), (0.026, 0)], 8, "b_honey", 40).aim(d).move(*p).set(lift=0.18), bone="cap")
    # The cup: white points round a red throat with a spark in it.
    for k in range(9):
        a = math.radians(40 * k)
        c, q = math.cos(a), math.sin(a)
        m.add(horn([(-0.05 + 0.14 * c, 0.14 * q, 1.0), (-0.05 + 0.21 * c, 0.21 * q, 1.08), (-0.05 + 0.2 * c, 0.2 * q, 1.2)], 0.055, n=5), bone="cup")
    m.add(lathe([(0.98, 0.17), (1.06, 0.19), (1.05, 0.14), (1.01, 0.08)], 12, "b_flesh", 30, "z").move(-0.05, 0, 0).set(lift=-0.3), bone="cup")
    m.add(ell((-0.05, 0, 1.03), (0.09, 0.09, 0.05), n=8, rings=5).glow("#ffd0a0", "#e02a18", (-0.05, 0, 1.08), 0.11), bone="cup")
    for x, y, h, s in ((-0.58, 0.1, 0.16, 0.07), (-0.66, -0.06, 0.22, 0.085), (-0.72, 0.12, 0.08, 0.055)):
        m.add(tube([(x + 0.1, y, 0.36), (x, y, 0.36 + h)], [0.03, 0.026], 6, "b_wing_pale"), bone="buds")
        m.add(lathe([(0, s * 0.6), (0.01, s), (s * 0.6, s * 0.75), (s * 0.95, 0)], 9, "b_flesh", 40, "z").move(x, y, 0.35 + h).set(lift=0.1), bone="buds")
    for i, (x, fx) in enumerate(((0.26, 0.4), (0.0, 0.02), (-0.3, -0.42))):
        m.add(both(*limb(f"leg{i}.L", [(x, 0.24, 0.28), ((x + fx) / 2, 0.45, 0.32), (fx, 0.54, 0.0)], [0.07, 0.06, 0], g, "b_slate")))
    m.info["stride"] = 0.85

    def idle(t):
        b = wave(t)
        return {"body": dict(p=(0, 0, 0.01 * b)), "cap": dict(s=(1 + 0.015 * b, 1 + 0.015 * b, 1 + 0.03 * b)), "cup": dict(s=1 + 0.06 * wave(t, 2, 0.1)), "head": (0, 3 * b, 8 * wave(t, 1, 0.3)), "buds": (0, 5 * b, 6 * wave(t, 1, 0.2))}

    def walk(t):
        d = scuttle(t, tripod(), 26, 20)
        d.update({"body": dict(p=(0, 0, 0.02 * wave(t, 2)), r=(3 * wave(t), 0, 2 * wave(t, 1, 0.2))), "cap": (-4 * wave(t, 1, -0.1), 3 * wave(t, 2, -0.1), 0), "head": (0, 0, -5 * wave(t)), "buds": (8 * wave(t), 0, 0)})
        return d

    def attack(t):   # a cast: sinks, then the cup bursts open
        k = curve(t, (0, 0), (0.3, -1), (0.45, 1), (0.65, 0.5), (1, 0))
        lo, up = max(0, -k), max(0, k)
        return {"body": dict(p=(0, 0, -0.06 * lo + 0.03 * up), r=(0, -5 * up, 0)), "cap": dict(s=(1 + 0.1 * lo - 0.04 * up, 1 + 0.1 * lo - 0.04 * up, 1 - 0.14 * lo + 0.16 * up)), "cup": dict(s=1 - 0.3 * lo + 0.6 * up), "head": (0, 10 * lo - 12 * up, 0), "buds": (0, -14 * up, 0)}

    def death(t):
        k = curve(t, (0, 0), (0.5, 1), (0.65, 0.93), (1, 1))
        f = curve(t, (0.25, 0), (1, 1))
        c = {f"leg{i}.{s}": (32 * k * (1 if s == "L" else -1), 0, (14 - 14 * i) * k * (1 if s == "L" else -1)) for i in range(3) for s in "LR"}
        return {**c, "body": dict(p=(0, 0, -0.17 * k), r=(14 * k, 0, 0)), "cap": dict(r=(16 * k, 8 * k, 0), s=(1 + 0.12 * f, 1 + 0.12 * f, 1 - 0.45 * f)), "cup": dict(s=1 - 0.8 * f), "head": (0, 16 * k, 14 * k), "buds": (0, 30 * k, 0)}
    m.clip("idle", 2.8, idle, True)
    m.clip("walk", 0.5, walk, True)
    m.clip("attack", 0.7, attack, hit=0.3)
    m.clip("death", 1.0, death)
    m.build()


# A broad brown bug that is a nest: a crown of bone points round glowing eggs, a jaw full of teeth, many orange legs. The team's: hides hung over the flanks.
def nest():
    m = Model("nest", "beasts")
    m.bone("body", (0, 0, 0.42))
    m.bone("head", (0.5, 0, 0.42), "body")
    m.bone("jaw", (0.56, 0, 0.32), "head")
    m.bone("crown", (-0.14, 0, 0.72), "body")
    for i in range(3):
        m.bone(f"egg{i}", ((0.12, -0.2, -0.32)[i], (0.0, 0.2, -0.17)[i], 0.8), "crown")
    for i, x in enumerate((0.4, 0.1, -0.22, -0.52)):
        m.bone(f"leg{i}.L", (x, 0.42, 0.32), "body")
    g = "bark_dark"
    skin = fuse([tube([(0.62, 0, 0.42), (0.35, 0, 0.44), (-0.1, 0, 0.46), (-0.5, 0, 0.44), (-0.78, 0, 0.36)], [(0.3, 0.16), (0.48, 0.24), (0.58, 0.29), (0.5, 0.26), (0.24, 0.14)], 14, g).on("body"),
                 lathe([(0.4, 0.5), (0.62, 0.5), (0.78, 0.44)], 14, g, axis="z").move(-0.14, 0, 0).on("body")], 0.05, 800, 3)
    skin.paint = lambda p, n: ("b_rust" if n.z < 0.1 else g, 0.06 * math.sin(p[0] * 17 + 2 * math.sin(p[1] * 11)) - 0.1)
    m.add(skin)
    # Plates on the brow and sides.
    for k in range(7):
        a = math.radians((k - 3) * 30)
        c, q = math.cos(a), math.sin(a)
        m.add(hull([(0.1, y, z) for y, z in ((-0.13, 0.1), (0.13, 0.1), (-0.1, -0.09), (0.1, -0.09))] + [(-0.12, y, 0.15) for y in (-0.12, 0.12)] + [(0.0, y, 0.17) for y in (-0.09, 0.09)], "bark", 0.022).rot("z", math.degrees(a)).move(-0.1 + 0.55 * c, 0.5 * q, 0.55).set(lift=-0.1 + 0.05 * (k % 2)), bone="body")
    # Face: a wide jaw, six small eyes.
    m.add(hull([(0.45, 0.32, 0.36), (0.45, 0.3, 0.52), (0.5, 0.15, 0.62), (0.76, 0.24, 0.5), (0.8, 0.24, 0.36), (0.88, 0.1, 0.48), (0.92, 0.1, 0.36), (0.78, 0.1, 0.58)], g, 0.025, both=True).set(lift=0.04), bone="head")
    m.add(hull([(0.45, 0.28, 0.32), (0.5, 0.24, 0.16), (0.8, 0.25, 0.3), (0.78, 0.2, 0.17), (0.96, 0.1, 0.28), (0.9, 0.09, 0.17)], "b_wart", 0.022, both=True), bone="jaw")
    for i, y in enumerate((0.05, 0.15, 0.235)):
        x = 0.95 - 0.75 * y * y * 4
        m.add(both(horn([(x - 0.03, y, 0.38), (x + 0.03, y * 1.05, 0.3), (x + 0.01, y * 1.05, 0.2)], 0.042, n=5)), bone="head")
        m.add(both(horn([(x - 0.02, y + 0.05, 0.28), (x + 0.04, y + 0.055, 0.35), (x + 0.02, y + 0.055, 0.45)], 0.04, n=5)), bone="jaw")
    m.add(both(eye((0.85, 0.075, 0.555), (0.042, 0.036), (1, 0.2, 0.7)), eye((0.8, 0.17, 0.55), (0.05, 0.042), (1, 0.6, 0.8)), eye((0.67, 0.25, 0.53), (0.04, 0.034), (0.6, 1, 0.7))), bone="head")
    # The nest: a woven ring, points leaning out, eggs in it.
    rnd = random.Random(9)
    for r, z, w in ((0.44, 0.74, 0.075), (0.47, 0.83, 0.06)):
        ring = [(-0.14 + r * math.cos(2 * math.pi * k / 14), r * 0.98 * math.sin(2 * math.pi * k / 14), z + 0.02 * (-1) ** k) for k in range(14)]
        for k in range(14):
            m.add(tube([ring[k], ring[(k + 1) % 14]], [w, w * 0.85], 5, "b_wart", smooth=40).set(lift=0.05 * (k % 3)), bone="crown")
    for k in range(17):
        a = 2 * math.pi * (k + 0.5) / 17
        c, q = math.cos(a), math.sin(a)
        l = rnd.uniform(0.2, 0.27) + (0.13 if k in (3, 4, 12, 13) else 0)
        p = Vector((-0.14 + 0.45 * c, 0.44 * q, 0.79))
        m.add(horn([p, p + Vector((c * l * 0.55, q * l * 0.55, l * 0.55)), p + Vector((c * l * 0.7, q * l * 0.7, l * 1.25))], 0.06, n=5), bone="crown")
    m.add(lathe([(0.72, 0.42), (0.74, 0.0)][::-1], 12, "mane", axis="z").move(-0.14, 0, 0.02).set(lift=-0.3), bone="crown")
    for i, (x, y, s) in enumerate(((0.1, 0.02, 0.215), (-0.27, 0.2, 0.2), (-0.32, -0.19, 0.21))):
        m.add(ell((x, y, 0.9), (s, s * 0.95, s * 1.2), n=12, rings=8, smooth=70).glow("#ffe888", "#e07208", (x + s * 0.3, y - s * 0.4, 0.9 + s * 1.1), s * 1.25), bone=f"egg{i}")
    for x, y, s in ((-0.08, -0.27, 0.12), (0.0, 0.26, 0.11), (-0.5, 0.02, 0.11)):
        m.add(ell((x, y, 0.85), (s, s, s * 1.2), n=9, rings=6, smooth=70).glow("#ffde70", "#d66408", (x, y - s * 0.3, 0.86 + s), s * 1.3), bone="crown")
    # Hides hung over the flanks.
    for x, l in ((0.18, 0.36), (-0.12, 0.4), (-0.42, 0.36)):
        m.add(both(tuft((x, 0.42, 0.71), (-0.12, 1, -0.35), l, 0.38, "white", 55, (0, 0.3, 1), 0.04, 0.45).team()), bone="body")
    m.add(tuft((-0.56, 0, 0.68), (-1, 0, -0.3), 0.36, 0.44, "white", 55, (0, 0, 1), 0.04, 0.45).team(), bone="body")
    for i, (x, fx) in enumerate(((0.4, 0.62), (0.1, 0.18), (-0.22, -0.28), (-0.52, -0.72))):
        y = 0.84 if i in (1, 2) else 0.72
        m.add(both(*limb(f"leg{i}.L", [(x, 0.4, 0.34), ((x + fx) / 2, y - 0.1, 0.44), (fx, y, 0.0)], [0.095, 0.085, 0], "b_rust", "b_rust")))
        m.add(both(horn([(fx, y - 0.005, 0.1), (fx, y, 0.0)], 0.03, n=5)), bone=f"leg{i}.L")
    m.info["stride"] = 0.95

    def idle(t):
        return {"body": dict(p=(0, 0, 0.012 * wave(t))), "head": (0, 3 * wave(t, 1, 0.2), 5 * wave(t, 1, 0.4)), "jaw": (0, 5 + 5 * wave(t, 1), 0), **{f"egg{i}": dict(s=1 + 0.05 * wave(t, 2, 0.33 * i), r=(3 * wave(t, 1, 0.3 * i), 0, 0)) for i in range(3)}}

    def walk(t):
        d = scuttle(t, tripod(4), 22, 18)
        d.update({"body": dict(p=(0, 0, 0.02 * wave(t, 2)), r=(3 * wave(t), 0, 2 * wave(t, 1, 0.2))), "head": (0, 3 * wave(t, 2), 0), "crown": (-2 * wave(t, 1, -0.1), 0, 0)})
        return d

    def attack(t):   # squats and heaves its young out
        k = curve(t, (0, 0), (0.3, -1), (0.45, 1), (0.6, 0.4), (1, 0))
        lo, up = max(0, -k), max(0, k)
        return {"body": dict(p=(0, 0, -0.09 * lo + 0.04 * up), r=(0, -6 * lo + 5 * up, 0)), "jaw": (0, 26 * up, 0), "crown": dict(s=(1 - 0.08 * lo + 0.08 * up, 1 - 0.08 * lo + 0.08 * up, 1)), **{f"egg{i}": dict(p=(0, 0, 0.14 * up), s=1 + 0.15 * lo - 0.2 * up) for i in range(3)}}

    def death(t):
        k = curve(t, (0, 0), (0.5, 1), (0.65, 0.93), (1, 1))
        f = curve(t, (0.3, 0), (1, 1))
        c = {f"leg{i}.{s}": (30 * k * (1 if s == "L" else -1), 0, (16 - 11 * i) * k * (1 if s == "L" else -1)) for i in range(4) for s in "LR"}
        return {**c, "body": dict(p=(0, 0, -0.2 * k), r=(-10 * k, 6 * k, 0)), "head": (0, 12 * k, -10 * k), "jaw": (0, 24 * k, 0), "crown": (-6 * f, 0, 0), **{f"egg{i}": dict(p=(0.02 * f, 0, -0.1 * f), s=(1 + 0.05 * f, 1 + 0.05 * f, 1 - 0.75 * f)) for i in range(3)}}
    m.clip("idle", 3.0, idle, True)
    m.clip("walk", 0.55, walk, True)
    m.clip("attack", 0.8, attack, hit=0.34)
    m.clip("death", 1.0, death)
    m.build()


# A grasshopper: thighs like masts, a thin body, pale wings folded, long feelers, red eyes. The team's: the wing cases.
def locust():
    m = Model("locust", "beasts")
    m.bone("body", (0, 0, 0.26))
    m.bone("head", (0.22, 0, 0.3), "body")
    m.bone("jaw.L", (0.35, 0.04, 0.2), "head")
    m.bone("wing.L", (0.1, 0.05, 0.4), "body")
    m.bone("legA.L", (0.14, 0.08, 0.22), "body")
    m.bone("legB.L", (-0.06, 0.1, 0.24), "body")
    m.bone("shinB.L", (-0.28, 0.24, 0.56), "legB.L")
    m.bone("tip", (0.45, 0, 0.26), "head")
    g = "b_rust"
    for i in range(6):   # tail end in rings
        x, r = 0.02 - 0.085 * i, 0.13 - 0.017 * i
        m.add(tube([(x + 0.02, 0, 0.26 - 0.012 * i), (x - 0.06, 0, 0.255 - 0.012 * i), (x - 0.1, 0, 0.25 - 0.012 * i)], [(r, r), (r * 1.03, r * 1.03), (r * 0.8, r * 0.8)], 10, g, smooth=30).set(lift=0.06 if i % 2 else -0.05), bone="body")
    m.add(hull([(0.2, 0.1, 0.16), (0.22, 0.11, 0.32), (0.2, 0.05, 0.43), (0.02, 0.13, 0.17), (0.0, 0.14, 0.33), (-0.06, 0.05, 0.45)], "b_tan", 0.018, both=True).set(lift=0.08), bone="body")
    m.add(hull([(0.2, 0.09, 0.2), (0.2, 0.09, 0.4), (0.24, 0.04, 0.46), (0.33, 0.09, 0.36), (0.37, 0.05, 0.4), (0.38, 0.07, 0.17), (0.41, 0.03, 0.28), (0.28, 0.08, 0.14)], g, 0.016, both=True).set(lift=0.06), bone="head")
    for s in (1, -1):
        m.add(ell((0.31, 0.085 * s, 0.355), (0.065, 0.045, 0.06), n=8, rings=6, smooth=70).glow("#ffb070", "#d8220c", (0.35, 0.13 * s, 0.4), 0.09), bone="head")
        m.add(tube([(0.32, 0.03 * s, 0.43), (0.42, 0.09 * s, 0.56), (0.4, 0.17 * s, 0.68), (0.28, 0.23 * s, 0.72)], [0.016, 0.013, 0.011, 0.004], 5, "b_wing_pale"), bone="head")
    m.add(both(horn([(0.37, 0.06, 0.2), (0.45, 0.085, 0.16), (0.47, 0.02, 0.12)], 0.03, n=5)), bone="jaw.L")
    # Cases like roofs along the back, pale wings showing under them.
    case = wing((0.13, 0.05, 0.44), (-0.5, 0.2, 0.42), 0.1, 0.05, "b_wing_pale", (6, 2), 0.05, 0.035)
    m.add(both(case.team()), bone="wing.L")
    under = wing((0.08, 0.06, 0.4), (-0.56, 0.25, 0.37), 0.12, 0.08, "b_wing_pale", (6, 2), 0.03, 0.015)
    m.add(both(under, *veins((0.08, 0.06, 0.4), (-0.56, 0.25, 0.37), 0.12, 0.08, "b_wing_pale", 0.008, 2, 0.03)), bone="wing.L")
    m.add(both(*limb("legA.L", [(0.14, 0.08, 0.22), (0.2, 0.22, 0.26), (0.26, 0.27, 0.0)], [0.034, 0.03, 0], g, "b_tan")))
    m.add(both(*limb("legA.L", [(0.05, 0.08, 0.22), (0.02, 0.24, 0.25), (0.0, 0.3, 0.0)], [0.034, 0.03, 0], g, "b_tan")))
    m.add(both(tube([(-0.02, 0.1, 0.22), (-0.1, 0.16, 0.36), (-0.2, 0.21, 0.5), (-0.28, 0.24, 0.6)], [(0.05, 0.065), (0.06, 0.085), (0.045, 0.055), (0.035, 0.04)], 8, g, smooth=45).set(lift=0.1)), bone="legB.L")
    m.add(both(tube([(-0.28, 0.24, 0.59), (-0.36, 0.265, 0.3), (-0.42, 0.28, 0.03)], [0.032, 0.026, 0.024], 6, "b_tan")), bone="shinB.L")
    m.add(both(*[horn([(-0.31 - 0.05 * i, 0.25 + 0.01 * i, 0.46 - 0.15 * i), (-0.38 - 0.05 * i, 0.255 + 0.01 * i, 0.47 - 0.15 * i)], 0.02, n=4) for i in range(3)]), bone="shinB.L")
    m.add(both(horn([(-0.44, 0.28, 0.03), (-0.34, 0.285, 0.035), (-0.27, 0.285, 0.0)], 0.03, "b_tan", 5)), bone="shinB.L")
    m.info["stride"] = 0.8

    def idle(t):
        return {"body": dict(p=(0, 0, 0.008 * wave(t))), "head": (0, 4 * wave(t, 1, 0.2), 8 * wave(t, 1, 0.35)), "jaw.L": (0, 0, 14 * max(0, wave(t, 3))), "jaw.R": (0, 0, -14 * max(0, wave(t, 3))), "wing.L": (4 * max(0, wave(t, 2)), 0, 0), "wing.R": (-4 * max(0, wave(t, 2)), 0, 0)}

    def walk(t):   # small leaps with the wings half open
        h = math.sin(math.pi * min(1, t / 0.7)) if t < 0.7 else 0
        q = curve(t, (0, 1), (0.2, -1), (0.7, 0.2), (0.85, 1), (1, 1))
        f = 20 * h + 12 * h * wave(t, 4)
        return {"body": dict(p=(0, 0, 0.14 * h), r=(0, -8 * wave(t), 0)), "legB.L": (0, 26 - 26 * q, 0), "legB.R": (0, 26 - 26 * q, 0), "shinB.L": (0, 40 * max(0, -q), 0), "shinB.R": (0, 40 * max(0, -q), 0), "legA.L": (0, 24 * h, 0), "legA.R": (0, 24 * h, 0),
                "wing.L": (f, 0, -26 * h), "wing.R": (-f, 0, 26 * h)}

    def attack(t):
        k = curve(t, (0, 0), (0.15, -0.6), (0.3, 1), (0.55, 0.5), (1, 0))
        o = curve(t, (0, 0), (0.25, 1), (0.6, 0))
        return {"body": dict(p=(0.04 * k, 0, 0), r=(0, -10 * k, 0)), "head": (0, 14 * k - 10 * o, 0), "jaw.L": (0, 0, 36 * o), "jaw.R": (0, 0, -36 * o), "wing.L": (16 * o, 0, 0), "wing.R": (-16 * o, 0, 0)}

    def death(t):
        k = curve(t, (0, 0), (0.6, 1), (0.75, 0.93), (1, 1))
        return {"root": dict(r=(98 * k, 0, 30 * k), p=(0, 0.05 * k, 0.24 * k + 0.12 * math.sin(math.pi * k))), "head": (0, 24 * k, 0), "wing.L": (30 * k, 0, -30 * k), "wing.R": (-10 * k, 0, 24 * k), "legB.L": (0, 30 * k, 0), "shinB.L": (0, 50 * k, 0), "legB.R": (0, -20 * k, 0), "legA.L": (-30 * k, 0, 0), "legA.R": (30 * k, 0, 0)}
    m.clip("idle", 1.8, idle, True)
    m.clip("walk", 0.4, walk, True)
    m.clip("attack", 0.43, attack, hit=0.1)
    m.clip("death", 0.7, death)
    m.build()


def flap(t, bones, size, turns=1, phase=0.0, sweep=0.0, base=0.0):
    """Wings that beat together: up for the left is a positive turn about x."""
    d = {}
    for i, b in enumerate(bones):
        a = base + size * wave(t, turns, phase - 0.08 * i)
        w = sweep * wave(t, turns, phase - 0.25)
        d[b + ".L"], d[b + ".R"] = (a, 0, w), (-a, 0, -w)
    return d


# A fat fly: a banded rust belly that hangs, a dark chest, two red eyes as big as the head, one pair of broad pale wings, thin legs dangling. The team's: the shield on the chest.
def blowfly():
    m = Model("blowfly", "beasts", ground=False)
    m.bone("body", (0.1, 0, 0.85))
    m.bone("belly", (-0.12, 0, 0.8), "body")
    m.bone("head", (0.42, 0, 0.86), "body")
    m.bone("wing.L", (0.12, 0.16, 1.1), "body")
    m.bone("legsF.L", (0.25, 0.12, 0.62), "body")
    m.bone("legsB.L", (0.0, 0.14, 0.6), "body")
    path = [(-0.02, 0.84, 0.22), (-0.16, 0.83, 0.36), (-0.36, 0.77, 0.44), (-0.58, 0.67, 0.45), (-0.8, 0.54, 0.39), (-0.98, 0.41, 0.26), (-1.1, 0.31, 0.1)]
    for i in range(6):
        (x0, z0, r0), (x1, z1, r1) = path[i], path[i + 1]
        a, b = Vector((x0, 0, z0)), Vector((x1, 0, z1))
        r = max(r1, r0 * 0.92)
        q = tube([a, a.lerp(b, 0.1), a.lerp(b, 0.86), a.lerp(b, 1.1)], [r0 * 0.94, r0 * 1.05, r * 1.07, r1 * 0.94], 14, "b_rust", smooth=32)
        q.paint = lambda p, n: ("b_flesh" if n.z < -0.45 else ("b_tan" if n.z > 0.75 else "b_rust"), 0.03)
        m.add(q, bone="belly")
        if i:
            m.add(tube([a.lerp(b, -0.1), a.lerp(b, 0.13)], [r0 * 1.07, r0 * 1.075], 14, "b_chitin", smooth=32), bone="belly")
    for i, (x, z, r) in enumerate(((-0.36, 1.18, 0.05), (-0.6, 1.08, 0.055), (-0.82, 0.9, 0.05))):
        for s in (1, -1):
            m.add(horn([(x, 0.12 * s, z), (x - 0.06, 0.14 * s, z + 0.09), (x - 0.16, 0.15 * s, z + 0.13)], r * 0.7, "b_chitin", 5), bone="belly")
    m.add(ell((0.17, 0, 0.88), (0.33, 0.3, 0.29), "b_chitin", 12, 8).set(lift=0.04), bone="body")
    # The shield, with bristles round it.
    m.add(hull([(0.38, 0.1, 1.06), (0.36, 0.22, 0.98), (0.12, 0.29, 1.03), (0.12, 0.16, 1.2), (-0.12, 0.2, 1.1), (-0.2, 0.0, 1.14), (-0.08, 0.1, 1.2), (0.4, 0.0, 1.1), (0.2, 0.0, 1.23), (0.14, 0.27, 0.93)], bevel=0.022, both=True).team(), bone="body")
    for k in range(10):
        a = math.radians(36 * k + 18)
        m.add(horn([(0.08 + 0.26 * math.cos(a), 0.25 * math.sin(a), 1.06), (0.05 + 0.34 * math.cos(a), 0.34 * math.sin(a), 1.16), (-0.02 + 0.38 * math.cos(a), 0.38 * math.sin(a), 1.25)], 0.022, "ink", 4), bone="body")
    m.add(ell((0.5, 0, 0.84), (0.17, 0.17, 0.18), "b_chitin", 10, 7).set(lift=0.05), bone="head")
    for s in (1, -1):
        m.add(ell((0.55, 0.16 * s, 0.93), (0.18, 0.13, 0.19), n=12, rings=9, smooth=70).glow("#ffa070", "#a8140c", (0.68, 0.24 * s, 1.08), 0.27), bone="head")
        m.add(tube([(0.68, 0.04 * s, 0.98), (0.76, 0.06 * s, 1.04), (0.84, 0.08 * s, 1.0)], [0.018, 0.022, 0.006], 5, "b_chitin"), bone="head")
    m.add(tube([(0.6, 0, 0.76), (0.7, 0, 0.66), (0.74, 0, 0.56)], [0.06, 0.045, 0.06], 7, "b_slate"), bone="head")
    wg = wing((0.12, 0.14, 1.12), (-0.62, 0.98, 1.42), 0.2, 0.26, "b_wing_pale", (8, 4), 0.06, 0.022)
    m.add(both(wg.set(noise=0.02, lift=-0.05), *veins((0.12, 0.14, 1.12), (-0.62, 0.98, 1.42), 0.2, 0.26, "b_wart", 0.015, 4, 0.07, 6)), bone="wing.L")
    for b, x, d in (("legsF.L", 0.3, 0.06), ("legsF.L", 0.18, 0.02), ("legsB.L", 0.05, -0.05)):
        m.add(both(*limb(b, [(x, 0.14, 0.66), (x + d, 0.32, 0.5), (x + d * 1.5, 0.3, 0.24), (x + d * 2.4 - 0.04, 0.34, 0.08)], [0.04, 0.032, 0.024, 0], "b_chitin", "b_chitin", 5)))
    m.add(both(*limb("legsB.L", [(-0.08, 0.14, 0.62), (-0.14, 0.3, 0.42), (-0.2, 0.26, 0.18), (-0.28, 0.3, 0.02)], [0.04, 0.032, 0.024, 0], "b_chitin", "b_chitin", 5)))
    m.info["air"] = True

    def idle(t):
        b = wave(t)
        return {**flap(t, ("wing",), 13, 8, 0, 5, -3), "body": dict(p=(0, 0, 0.04 * b)), "belly": dict(r=(0, 4 * wave(t, 1, -0.15), 0), s=1 + 0.02 * wave(t, 1, 0.2)), "head": (0, 3 * wave(t, 1, 0.2), 9 * wave(t, 1, 0.4)), "legsF.L": (4 * b, 6 * b, 0), "legsF.R": (-4 * b, 6 * b, 0), "legsB.L": (4 * b, 8 * wave(t, 1, 0.2), 0), "legsB.R": (-4 * b, 8 * wave(t, 1, 0.2), 0)}

    def walk(t):
        b = wave(t)
        return {**flap(t, ("wing",), 17, 8, 0, 8), "body": dict(p=(0, 0, 0.03 * b), r=(2 * b, 7, 0)), "belly": (0, -9 + 4 * wave(t, 1, -0.15), 4 * b), "head": (0, -5, 0), "legsF.L": (0, 18 + 5 * b, 0), "legsF.R": (0, 18 + 5 * b, 0), "legsB.L": (0, 24 + 6 * b, 0), "legsB.R": (0, 24 + 6 * b, 0)}

    def attack(t):   # it has no weapon: a start of fright
        k = curve(t, (0, 0), (0.3, 1), (1, 0))
        return {**flap(t, ("wing",), 20, 4, 0, 8), "body": dict(p=(-0.06 * k, 0, 0.07 * k), r=(0, -12 * k, 0)), "belly": (0, -14 * k, 0)}

    def death(t):
        k = t * t
        return {"body": dict(p=(0.1 * t, 0, -0.35 * k), r=(150 * k, 20 * t, 40 * t)), "belly": dict(r=(0, -24 * k, 0), s=1 - 0.15 * k), "wing.L": (40 * k, 0, 40 * k), "wing.R": (30 * k, 0, 20 * k), "legsF.L": (-40 * k, 0, 0), "legsF.R": (40 * k, 0, 0), "legsB.L": (-30 * k, 0, 0), "legsB.R": (30 * k, 0, 0)}
    m.clip("idle", 2.4, idle, True)
    m.clip("walk", 2.0, walk, True)
    m.clip("attack", 0.7, attack, hit=0.2)
    m.clip("death", 1.0, death)
    m.build()


def slim(m, k):
    """Everything drawn in to the middle."""
    for p in m.parts:
        p.scale(1, k, 1)
    m.bones = {n: ((x, y * k, z), up) for n, ((x, y, z), up) in m.bones.items()}


def bat_wing(root, wrist, tips, back, inner, z=0.0, sag=0.05, ramp_="b_flesh", thick=0.02):
    """A skin between fingers: from the wrist to each tip, scalloped between them, then to `back` on the body."""
    w = Vector(wrist)
    ends = [Vector(p) for p in tips] + [Vector(back)]
    rows = []
    for i, e in enumerate(ends):
        rows.append([w.lerp(e, k) + Vector((0, 0, sag * math.sin(math.pi * k))) for k in (0.0, 0.35, 0.7, 1.0)])
        if i < len(ends) - 1:
            f = ends[i + 1]
            mid = (e + f) / 2
            rows.append([w.lerp(w + (mid - w) * 0.76, k) - Vector((0, 0, sag * math.sin(math.pi * k))) for k in (0.0, 0.35, 0.7, 1.0)])
    parts = []
    hub = [r[0] + (Vector(root) - w) * 0.02 * i for i, r in enumerate(rows)]   # no two points in one place
    rows = [[h] + r[1:] for h, r in zip(hub, rows)]
    p = sheet(rows, ramp_, thick, 25)
    parts.append(p)
    q = sheet([[Vector(root), Vector(root).lerp(w, 0.5), w], [Vector(inner), (Vector(back) + w) / 2 * 0.5 + Vector(inner) * 0.5, w + (Vector(back) - w) * 0.03], [Vector(inner) + (Vector(back) - Vector(inner)) * 0.6, Vector(back).lerp(w, 0.3), w + (Vector(back) - w) * 0.06], ], ramp_, thick, 25)
    return parts, q


# A round furry brute that is all face, wide red wings with long fingers, tall ears, a glaive of bone in its feet. The team's: the skin of the wings.
def bat():
    m = Model("bat", "beasts", ground=False)
    m.bone("body", (0, 0, 0.62))
    m.bone("jaw", (0.14, 0, 0.5), "body")
    m.bone("wing.L", (-0.02, 0.16, 0.74), "body")
    m.bone("hand.L", (0.12, 0.52, 0.94), "wing.L")
    m.bone("feet", (-0.04, 0, 0.38), "body")
    m.bone("glaive", (0.04, 0, 0.13), "feet")
    m.bone("tip", (0.25, 0, 0.14), "glaive")
    g = "b_wart"
    ball = ell((0.02, 0, 0.62), (0.25, 0.25, 0.26), g, 12, 8, smooth=50)
    ball.paint = lambda p, n: ("b_tan" if p[0] > 0.14 and p[2] < 0.62 else g, 0.06 * math.sin(p[1] * 40 + p[2] * 30))
    m.add(ball, bone="body")
    rnd = random.Random(2)
    for k in range(30):   # fur
        a, e = k * 2.4, -0.35 + 1.25 * (k + 0.5) / 30
        n = Vector((math.cos(a) * math.sqrt(max(0, 1 - e * e)), math.sin(a) * math.sqrt(max(0, 1 - e * e)), e))
        if n.x > 0.55 or abs(n.y) > 0.85 and n.z > 0.1:
            continue
        m.add(tuft((0.02 + 0.22 * n.x, 0.22 * n.y, 0.62 + 0.23 * n.z), (n.x - 0.9, n.y, n.z - 0.3), rnd.uniform(0.15, 0.2), 0.14, g, 30, tuple(n), 0.025).set(lift=0.06 * (k % 3)), bone="body")
    # Face: heavy brow, ember eyes, a snub nose, fangs.
    m.add(hull([(0.18, 0.2, 0.72), (0.22, 0.06, 0.84), (0.29, 0.12, 0.7), (0.29, 0.03, 0.72), (0.2, 0.17, 0.66), (0.1, 0.17, 0.8)], g, 0.014, both=True).set(lift=0.12), bone="body")
    m.add(both(eye((0.265, 0.1, 0.665), (0.052, 0.04), (1, 0.5, 0.35), "#fff0a0", "#ff6a10")), bone="body")
    m.add(hull([(0.24, 0.05, 0.62), (0.25, 0.04, 0.7), (0.35, 0.035, 0.6), (0.33, 0.03, 0.67), (0.24, 0.07, 0.56)], "b_tan", 0.01, both=True), bone="body")
    m.add(hull([(0.12, 0.15, 0.53), (0.14, 0.11, 0.42), (0.3, 0.09, 0.52), (0.27, 0.07, 0.45)], "b_tan", 0.012, both=True).set(lift=-0.12), bone="jaw")
    m.add(both(horn([(0.27, 0.08, 0.57), (0.31, 0.095, 0.52), (0.29, 0.09, 0.44)], 0.024, n=5)), bone="body")
    m.add(both(horn([(0.24, 0.1, 0.5), (0.29, 0.13, 0.56), (0.28, 0.13, 0.63)], 0.022, n=5)), bone="jaw")
    for s in (1, -1):   # ears
        m.add(hull([(0.08, 0.08 * s, 0.82), (0.12, 0.2 * s, 0.76), (0.0, 0.16 * s, 0.78), (0.0, 0.25 * s, 1.1), (0.06, 0.17 * s, 0.95)], g, 0.01), bone="body")
        m.add(hull([(0.105, 0.11 * s, 0.82), (0.115, 0.18 * s, 0.79), (0.035, 0.235 * s, 1.03), (0.09, 0.16 * s, 0.9)], "b_flesh", 0), bone="body")
    for i in range(3):
        m.add(horn([(-0.04 - 0.08 * i, 0, 0.85 - 0.05 * i), (-0.08 - 0.09 * i, 0, 0.95 - 0.06 * i), (-0.16 - 0.1 * i, 0, 1.0 - 0.08 * i)], 0.035, n=5), bone="body")
    # Wings.
    root, wrist = (0.02, 0.14, 0.76), (0.16, 0.5, 0.95)
    tips = [(0.12, 1.0, 1.0), (-0.24, 1.0, 0.86), (-0.46, 0.76, 0.78), (-0.5, 0.46, 0.72)]
    back = (-0.4, 0.2, 0.68)
    skin, arm = bat_wing(root, wrist, tips, back, (-0.12, 0.14, 0.7))
    m.add(both(*[p.team().set(noise=0.08) for p in skin]), bone="hand.L")
    m.add(both(arm.team()), bone="wing.L")
    m.add(both(tube([root, (0.12, 0.3, 0.83), wrist], [0.055, 0.045, 0.04], 6, g).set(lift=0.1)), bone="wing.L")
    for i, e in enumerate(tips):
        w, e = Vector(wrist), Vector(e)
        mid = w.lerp(e, 0.5) + Vector((0, 0, 0.065))
        m.add(both(tube([w, mid, e + (e - w).normalized() * 0.05], [0.032, 0.022, 0], 5, g).set(lift=0.12)), bone="hand.L")
    m.add(both(horn([wrist, (0.24, 0.54, 1.0), (0.3, 0.53, 0.97)], 0.04, n=5)), bone="hand.L")
    # Feet round the glaive, a crescent of bone lying flat.
    for s in (1, -1):
        m.add(tube([(-0.02, 0.08 * s, 0.42), (-0.03, 0.09 * s, 0.28), (0.0, 0.06 * s, 0.17)], [0.045, 0.032, 0.03], 6, "b_flesh"), bone="feet")
        m.add(horn([(-0.05, 0.05 * s, 0.2), (-0.03, 0.06 * s, 0.1), (0.05, 0.06 * s, 0.07)], 0.028, "b_flesh", 5), bone="feet")
    out = []
    for i in range(13):
        a = math.radians(-128 + 256 * i / 12)
        out.append((0.02 + 0.25 * math.cos(a), 0.25 * math.sin(a)))
    for i in range(12, -1, -1):
        a = math.radians(-128 + 256 * i / 12)
        r = 0.25 - 0.13 * math.cos(math.radians((i - 6) * 14)) - 0.0
        out.append((-0.03 + r * math.cos(a) * 1.02, r * math.sin(a) * 1.02))
    m.add(slab(out[:13] + out[14:25], 0.05, "bone", 0, 0.88, "xy").move(0.02, 0, 0.12).set(lift=0.05), bone="glaive")
    slim(m, 0.93)
    m.info["air"] = True

    def beat(t, size, turns=1):
        a = wave(t, turns)
        b = wave(t, turns, -0.18)
        return {"wing.L": (size * a, 0, 0), "wing.R": (-size * a, 0, 0), "hand.L": (size * 0.9 * b, 0, 0), "hand.R": (-size * 0.9 * b, 0, 0), "body": dict(p=(0, 0, -0.045 * a)), "feet": (0, 8 * b, 0)}

    def idle(t):
        return mix(beat(t, 24), {"jaw": (0, 6 + 5 * wave(t), 0)})

    def walk(t):
        return mix(beat(t, 34), {"body": (0, 14, 0), "feet": (0, 26, 0), "jaw": (0, 8, 0)})

    def attack(t):   # turns over and throws the glaive; a new one comes back to the feet
        k = curve(t, (0, 0), (0.15, -0.5), (0.35, 1), (0.6, 0.6), (1, 0))
        gone = 1 - 0.98 * (curve(t, (0.24, 0), (0.3, 1)) - curve(t, (0.7, 0), (0.95, 1)))
        return mix(beat(t, 22), {"body": dict(r=(0, -34 * k, 0)), "feet": (0, -44 * k, 0), "glaive": dict(r=(0, 0, 360 * curve(t, (0, 0), (0.28, 1)) if t < 0.5 else 0), s=gone), "jaw": (0, 26 * max(0, k), 0)})

    def death(t):
        k = t * t
        return {"body": dict(p=(0.25 * t, 0, -0.35 * k), r=(60 * k, 70 * t, 160 * t)), "wing.L": (60 * k, 0, 20 * k), "wing.R": (-50 * k, 0, 0), "hand.L": (70 * t, 0, 0), "hand.R": (-90 * t, 0, 0), "jaw": (0, 24, 0), "glaive": dict(p=(0.1 * t, 0.3 * t, -0.1 * t))}
    m.clip("idle", 0.7, idle, True)
    m.clip("walk", 0.5, walk, True)
    m.clip("attack", 0.65, attack, hit=0.18)
    m.clip("death", 0.9, death)
    m.build()


# Horned shell above, a red squid's mouth below: great bone mandibles, one burning eye, trailing arms, amber wings from under the cases. The team's: a broad stripe on each case.
def blightwing():
    m = Model("blightwing", "beasts", ground=False)
    m.bone("body", (0, 0, 0.62))
    m.bone("maw", (0.34, 0, 0.45), "body")
    m.bone("jaw.L", (0.55, 0.16, 0.42), "maw")
    m.bone("case.L", (0.18, 0.08, 0.86), "body")
    m.bone("wing.L", (0.08, 0.14, 0.86), "body")
    for i in range(3):
        m.bone(f"arm{i}", (-0.15, (0.2, 0, -0.2)[i], 0.42), "body")
        m.bone(f"arm{i}b", (-0.6, (0.28, 0, -0.28)[i], 0.36), f"arm{i}")
    m.bone("tip", (0.8, 0, 0.42), "maw")
    m.add(ell((-0.05, 0, 0.62), (0.52, 0.36, 0.24), "b_flesh", 12, 8).set(lift=-0.12), bone="body")
    # Fore shield with three horns.
    m.add(hull([(0.6, 0.16, 0.72), (0.56, 0.26, 0.6), (0.4, 0.38, 0.6), (0.38, 0.33, 0.78), (0.12, 0.42, 0.62), (0.12, 0.34, 0.86), (0.4, 0.14, 0.92), (0.14, 0.12, 0.98), (0.62, 0.0, 0.74)], "b_slate", 0.024, both=True).set(lift=0.04), bone="body")
    m.add(hull([(0.42, 0.09, 0.93), (0.4, 0.13, 0.86), (0.14, 0.11, 0.99), (0.13, 0.27, 0.9), (0.2, 0.0, 1.03), (0.46, 0.0, 0.93), (0.1, 0.0, 1.0), (0.38, 0.2, 0.84), (0.15, 0.24, 0.84)], bevel=0.018, both=True).team(), bone="body")
    m.add(horn([(0.5, 0, 0.84), (0.74, 0, 0.92), (0.92, 0, 1.08), (0.98, 0, 1.28)], 0.105, n=8), bone="body")
    m.add(both(horn([(0.44, 0.26, 0.76), (0.64, 0.36, 0.84), (0.78, 0.36, 0.98)], 0.07, n=6), horn([(0.2, 0.36, 0.72), (0.26, 0.54, 0.8), (0.18, 0.62, 0.92)], 0.06, n=6)), bone="body")
    # Wing cases, half open.
    case = shell((-0.3, 0.02, 0.62), (0.56, 0.4, 0.34), "b_slate", (8, 172), (0, 80), (6, 3), 0.02)
    m.add(both(case.rot("z", -9, (0.18, 0.08, 0)).rot("x", 7, (0, 0.08, 0.86))), bone="case.L")
    stripe = hull([(0.1, 0.1, 0.96), (0.12, 0.2, 0.92), (-0.3, 0.16, 1.01), (-0.32, 0.3, 0.93), (-0.68, 0.17, 0.86), (-0.66, 0.26, 0.82), (-0.3, 0.22, 0.86), (0.05, 0.17, 0.84), (-0.6, 0.2, 0.74)], bevel=0.014).team()
    m.add(both(stripe.rot("z", -6, (0.18, 0.08, 0)).move(0, 0.03, 0.005)), bone="case.L")
    m.add(both(*[horn([(x, 0.34, z), (x - 0.06, 0.46, z + 0.05), (x - 0.15, 0.51, z + 0.1)], 0.045, n=5) for x, z in ((-0.12, 0.8), (-0.36, 0.78), (-0.58, 0.7))]), bone="case.L")
    a, b = (0.06, 0.16, 0.88), (-0.62, 0.86, 1.1)
    wg = wing(a, b, 0.13, 0.2, "b_honey", (7, 3), 0.05, 0.02)
    m.add(both(wg.set(lift=-0.08), *veins(a, b, 0.13, 0.2, "b_wart", 0.013, 3, 0.06)), bone="wing.L")
    # The maw: red folds, a ring of teeth, the eye in it.
    m.add(tube([(0.2, 0, 0.5), (0.42, 0, 0.47), (0.6, 0, 0.44), (0.66, 0, 0.43)], [(0.27, 0.2), (0.27, 0.22), (0.21, 0.18), (0.16, 0.13)], 12, "b_flesh", smooth=40).set(lift=0.04), bone="maw")
    m.add(ell((0.63, 0, 0.44), (0.09, 0.14, 0.125), n=11, rings=8, smooth=70).glow("#fff2b0", "#f0780c", (0.72, 0, 0.47), 0.15), bone="maw")
    m.add(hull([(0.715, 0.018, 0.36), (0.715, 0.018, 0.52), (0.735, 0.0, 0.44), (0.66, 0.0, 0.44)], "ink", 0, both=True), bone="maw")
    m.add(both(tube([(0.48, 0.17, 0.42), (0.66, 0.33, 0.38), (0.88, 0.32, 0.34), (1.03, 0.17, 0.33), (1.06, 0.03, 0.35)], [0.085, 0.09, 0.075, 0.05, 0], 8, "bone", smooth=45)), bone="jaw.L")
    m.add(both(horn([(0.52, 0.12, 0.3), (0.68, 0.16, 0.24), (0.76, 0.1, 0.17)], 0.05, n=6)), bone="jaw.L")
    # Arms that trail.
    rnd = random.Random(7)
    for i, y in enumerate((0.2, 0.0, -0.2)):
        for j, dy in enumerate((0.0, 0.1) if y >= 0 else (0.0, -0.1)):
            y0 = y + (dy if y else (0.09, -0.09)[j])
            z = 0.42 - 0.08 * j - (0.05 if y == 0 else 0)
            y1 = y0 * 1.55
            x2 = -1.1 + 0.16 * j - (0.12 if y == 0 else 0)
            z2 = max(0.12, z - 0.12 + rnd.uniform(-0.05, 0.12))
            m.add(tube([(0.1, y0 * 0.7, z + 0.06), (-0.2, y0, z), (-0.62, y1, z - 0.06)], [0.095, 0.085, 0.066], 7, "b_flesh", smooth=50), bone=f"arm{i}")
            m.add(tube([(-0.6, y1, z - 0.055), (-0.86, y1 * 1.12, z2 - 0.03), (x2, y1 * 1.05, z2 + 0.06)], [0.068, 0.05, 0.0], 7, "b_flesh", smooth=50), bone=f"arm{i}b")
            for q in range(3):
                x = -0.25 - 0.17 * q
                m.add(rock((x, y0 + (y1 - y0) * (0.12 + 0.36 * q), z + 0.05 - 0.02 * q), (0.035, 0.035, 0.03), q, "b_flesh", 0, 7).glow("#ffe08a", "#f08a20", (x, y0, z + 0.1), 0.08), bone=f"arm{i}")
    slim(m, 0.94)
    m.info["air"] = True
    low = min(p.v[:, 2].min() for p in m.parts)
    for p in m.parts:
        p.move(0, 0, 0.03 - low)
        if p.flat_glow:
            f = p.flat_glow
            p.flat_glow = lambda q, f=f: f(np.array(q) - (0, 0, 0.03 - low))
    m.bones = {n: ((x, y, z + 0.03 - low), up) for n, ((x, y, z), up) in m.bones.items()}

    def drift(t, a, turns=1):
        d = {}
        for i in range(3):
            d[f"arm{i}"] = (0, a * wave(t, turns, 0.3 * i), 0.6 * a * wave(t, turns, 0.3 * i + 0.2))
            d[f"arm{i}b"] = (0, 1.5 * a * wave(t, turns, 0.3 * i - 0.2), a * wave(t, turns, 0.3 * i))
        return d

    def idle(t):
        return {**flap(t, ("wing",), 14, 6), **drift(t, 9), "body": dict(p=(0, 0, 0.03 * wave(t))), "case.L": (3 * wave(t, 1, 0.1), 0, 0), "case.R": (-3 * wave(t, 1, 0.1), 0, 0), "jaw.L": (0, 0, 6 * wave(t, 2)), "jaw.R": (0, 0, -6 * wave(t, 2))}

    def walk(t):
        return {**flap(t, ("wing",), 20, 4), **drift(t, 7), "body": dict(p=(0, 0, 0.02 * wave(t)), r=(0, 8, 0)), "case.L": (8, 0, 0), "case.R": (-8, 0, 0), "maw": (0, -6, 0)}

    def attack(t):
        k = curve(t, (0, 0), (0.22, -1), (0.36, 1), (0.6, 0.5), (1, 0))
        o = curve(t, (0, 0), (0.25, 1), (0.6, 0.6), (1, 0))
        return {**flap(t, ("wing",), 20, 4), "body": dict(p=(-0.07 * k, 0, 0), r=(0, -9 * o, 0)), "maw": dict(p=(0.07 * k, 0, 0), r=(0, -6 * o, 0)), "jaw.L": (0, 0, 34 * o), "jaw.R": (0, 0, -34 * o), **{f"arm{i}": (0, -14 * k, (8, 0, -8)[i] * k) for i in range(3)}, **{f"arm{i}b": (0, -18 * k, 0) for i in range(3)}}

    def death(t):
        k = t * t
        return {"body": dict(p=(0.2 * t, 0, -0.35 * k), r=(170 * k, 20 * t, -30 * t)), "case.L": (50 * t, 0, 20 * t), "case.R": (-70 * t, 0, 0), "wing.L": (40 * t, 0, 0), "wing.R": (30 * t, 0, 0), "jaw.L": (0, 0, 40 * t), "jaw.R": (0, 0, -30 * t), **{f"arm{i}": (0, -40 * t, (30, 0, -30)[i] * t) for i in range(3)}, **{f"arm{i}b": (0, -50 * t, 0) for i in range(3)}}
    m.clip("idle", 2.0, idle, True)
    m.clip("walk", 1.2, walk, True)
    m.clip("attack", 0.8, attack, hit=0.24)
    m.clip("death", 1.0, death)
    m.build()


# Wings that are the whole beast: pale, dark at the rim, with a gold eye on each; feathered feelers, two ember eyes, young hanging under it in amber. The team's: the band round the wings.
def moth():
    m = Model("moth", "beasts", ground=False)
    m.bone("body", (0, 0, 0.85))
    m.bone("belly", (-0.25, 0, 0.8), "body")
    m.bone("head", (0.55, 0, 0.85), "body")
    m.bone("feel.L", (0.7, 0.08, 1.0), "head")
    m.bone("wing.L", (0.15, 0.2, 1.0), "body")
    m.bone("out.L", (0.2, 0.95, 1.12), "wing.L")
    m.bone("hind.L", (-0.2, 0.2, 0.95), "body")
    m.bone("young", (-0.2, 0, 0.55), "belly")
    m.bone("tip", (-0.2, 0, 0.3), "young")
    # Upper wing as a grid: rings of the pattern are kept as rows of the skin.
    V3 = Vector

    def span(lead, trail, rows, cols, sag=0.04):
        """Points between two curves; lead and trail are lists of points from root to tip."""
        def at(path, t):
            k = t * (len(path) - 1)
            i = min(int(k), len(path) - 2)
            return V3(path[i]).lerp(V3(path[i + 1]), k - i)
        out = []
        for i in range(rows + 1):
            t = i / rows
            a, b = at(lead, t), at(trail, t)
            out.append([a.lerp(b, j / cols) + V3((0, 0, sag * math.sin(math.pi * j / cols))) for j in range(cols + 1)])
        return out
    lead = [(0.42, 0.12, 0.98), (0.62, 0.55, 1.05), (0.78, 1.05, 1.13), (0.76, 1.5, 1.2), (0.55, 1.86, 1.24)]
    trail = [(-0.08, 0.14, 0.97), (-0.12, 0.55, 1.03), (-0.2, 1.0, 1.1), (-0.14, 1.45, 1.17), (0.32, 1.84, 1.23)]
    g = span(lead, trail, 12, 8)
    where = lambda p: "out.L" if p[1] > 0.98 else "wing.L"

    def piece(rows, a, b, c, d):
        return [r[c:d + 1] for r in rows[a:b + 1]]
    inner = sheet(piece(g, 0, 9, 1, 6), "b_wing_moth", 0.025, 50)
    inner.paint = lambda p, n: ("b_wing_moth", 0.17 + 0.09 * (1 if math.sin(p[1] * 21) > 0.2 else -1))
    m.add(both(inner.set(noise=0.06, bone=lambda q: soft(q))))
    # The band in the team's colour, the dark rim round it.
    for part, look in ((piece(g, 9, 11, 1, 6), "team"), (piece(g, 0, 11, 6, 7), "team"), (piece(g, 0, 12, 0, 1), "dark"), (piece(g, 0, 12, 7, 8), "dark"), (piece(g, 11, 12, 1, 7), "dark")):
        q = sheet(part, "b_wing_moth", 0.03 if look == "team" else 0.04, 50).set(noise=0.07)
        m.add(both((q.team() if look == "team" else q.set(lift=-0.2)).set(bone=lambda p: soft(p))))
    # Ribs.
    for j, end in ((2, 11), (4, 11), (6, 9)):
        m.add(both(tube([g[i][j] + V3((0, 0, 0.012)) for i in range(0, end + 1, 2)], [0.022 - 0.0025 * i for i in range(len(range(0, end + 1, 2)))], 4, "b_wing_moth").set(lift=-0.06, bone=lambda p: soft(p))))
    # The eye on the wing.
    c = V3((0.26, 1.0, 1.185))
    n = V3((-0.02, -0.12, 1)).normalized()
    for r, z, col in ((0.24, 0.0, "ink"), (0.185, 0.012, "b_honey"), (0.115, 0.024, "ink")):
        m.add(both(lathe([(-0.01, r), (0.012, r * 0.96), (0.016, 0)], 14, col, 30).aim(n).move(*(c + n * z)).set(lift=0.12 if col == "b_honey" else 0, bone=lambda p: soft(p))))
    m.add(both(lathe([(0, 0.05), (0.016, 0.03), (0.018, 0)], 8).aim(n).move(*(c + n * 0.04 + V3((0.02, -0.02, 0)))).glow("#fff6c8", "#ffc040", c, 0.09).set(bone=lambda p: soft(p))))
    # Hind wings, darker, with tails.
    lead2 = [(-0.05, 0.12, 0.92), (-0.12, 0.55, 0.96), (-0.3, 1.0, 1.0), (-0.75, 1.2, 1.0)]
    trail2 = [(-0.4, 0.1, 0.9), (-0.66, 0.3, 0.9), (-0.95, 0.52, 0.92), (-1.1, 0.86, 0.95)]
    h = span(lead2, trail2, 8, 5)
    q = sheet(h, "b_wing_moth", 0.025, 50)
    q.paint = lambda p, n: ("b_wing_moth", -0.12 + 0.1 * (1 if math.sin(p[0] * 9 + p[1] * 16) > 0.3 else -0.5))
    m.add(both(q.set(noise=0.05)), bone="hind.L")
    m.add(both(sheet([[V3(r[-1]) * 1.0, V3(r[-1]) + V3((-0.09, -0.03, -0.01))] for r in h], "b_wing_moth", 0.035).set(lift=0.12)), bone="hind.L")
    c2 = V3((-0.52, 0.6, 1.0))
    for r, z, col in ((0.13, 0, "ink"), (0.09, 0.012, "b_honey"), (0.045, 0.024, "ink")):
        m.add(both(lathe([(-0.01, r), (0.012, r * 0.96), (0.016, 0)], 10, col, 30).aim((0, 0, 1)).move(*(c2 + V3((0, 0, z)))).set(lift=0.1 if col == "b_honey" else 0)), bone="hind.L")
    m.add(both(tube([(-0.9, 0.62, 0.93), (-1.14, 0.66, 0.92), (-1.36, 0.6, 0.96)], [(0.07, 0.025), (0.05, 0.02), 0], 6, "b_wing_moth").set(lift=-0.08)), bone="hind.L")
    # Body: fur on the shoulders, a ringed belly.
    m.add(ell((0.18, 0, 0.88), (0.42, 0.27, 0.25), "b_slate", 12, 8), bone="body")
    rnd = random.Random(8)
    for row, (x, r, l, k0) in enumerate(((0.5, 0.17, 0.3, 9), (0.34, 0.24, 0.34, 11), (0.14, 0.25, 0.34, 11), (-0.06, 0.22, 0.3, 9))):
        for k in range(k0):
            a = math.radians((k - (k0 - 1) / 2) * 300 / k0 + row * 6)
            y, z = math.sin(a), math.cos(a)
            m.add(tuft((x, y * r, 0.88 + z * r * 0.95), (-0.8, y * 0.55, z * 0.5), l * rnd.uniform(0.9, 1.15), 0.21, ("b_wing_pale", "b_slate", "b_wing_pale", "b_slate")[row], 35, (0.2, y, z), 0.035).set(lift=(0.02, 0.1, -0.08, 0.05)[row]), bone="body")
    for i in range(5):
        x, r, z = -0.2 - 0.17 * i, 0.235 - 0.034 * i, 0.82 - 0.035 * i
        m.add(tube([(x + 0.06, 0, z + 0.01), (x + 0.02, 0, z), (x - 0.12, 0, z - 0.025), (x - 0.17, 0, z - 0.03)], [r * 0.9, r * 1.05, r, r * 0.8], 11, "b_tan" if i % 2 == 0 else "b_slate", smooth=35).set(lift=0.02), bone="belly")
    # Head.
    m.add(hull([(0.52, 0.16, 0.76), (0.52, 0.17, 0.95), (0.58, 0.08, 1.05), (0.74, 0.13, 0.95), (0.76, 0.12, 0.78), (0.82, 0.04, 0.9), (0.8, 0.04, 0.74)], "b_slate", 0.02, both=True).set(lift=0.06), bone="head")
    for s in (1, -1):
        m.add(ell((0.7, 0.14 * s, 0.9), (0.11, 0.075, 0.11), n=10, rings=7, smooth=70).glow("#ffe890", "#e87808", (0.78, 0.2 * s, 0.98), 0.16), bone="head")
        root = V3((0.7, 0.07 * s, 1.0))
        path = [root, root + V3((0.18, 0.08 * s, 0.17)), root + V3((0.36, 0.2 * s, 0.24)), root + V3((0.5, 0.34 * s, 0.22))]
        m.add(tube(path, [0.026, 0.022, 0.017, 0.006], 5, "b_honey").set(lift=-0.05), bone="feel.L")
        for k in range(5):   # combs of the feelers
            t = 0.4 + 0.52 * k
            i = min(int(t), 2)
            p = path[i].lerp(path[i + 1], t - i)
            for w in (1, -1):
                d = V3((0.45, 0, 0.1)) + V3((-0.55 * w, 0.75 * w * s, 0.0))
                m.add(tuft(p, d, 0.17 - 0.012 * k, 0.05, "b_honey", 15, (0, 0, 1), 0.015).set(lift=0.05), bone="feel.L")
    m.add(both(horn([(0.74, 0.08, 0.76), (0.92, 0.13, 0.72), (1.02, 0.08, 0.6)], 0.045, n=6)), bone="head")
    for i, x in enumerate((0.35, 0.18, 0.02)):
        m.add(both(*limb("body", [(x, 0.14, 0.72), (x + 0.06, 0.27, 0.56), (x + 0.0, 0.22, 0.4)], [0.04, 0.032, 0], "b_slate", "bone", 5)))
    # Young in rows, in amber.
    for i, (x, y, z, l) in enumerate(((-0.05, 0.12, 0.62, 0.3), (-0.05, -0.12, 0.62, 0.3), (-0.26, 0.0, 0.62, 0.38), (-0.28, 0.17, 0.62, 0.3), (-0.28, -0.17, 0.62, 0.3), (-0.5, 0.0, 0.6, 0.3))):
        e = ell((0, 0, 0), (l / 2, 0.085, 0.085), n=8, rings=6, smooth=70).rot("y", 90).move(x, y, z - l / 2)
        m.add(e.glow("#ffe68a", "#d86a08", (x + 0.05, y, z - l * 0.75), l * 0.75), bone="young")
    m.info["air"] = True

    def beat(t, a, turns=1):
        u, v = wave(t, turns), wave(t, turns, -0.14)
        return {"wing.L": (a * u, 0, 3 * u), "wing.R": (-a * u, 0, -3 * u), "out.L": (a * 0.9 * v, 0, 0), "out.R": (-a * 0.9 * v, 0, 0), "hind.L": (a * 0.8 * v, 0, 0), "hind.R": (-a * 0.8 * v, 0, 0), "body": dict(p=(0, 0, -0.05 * u))}

    def idle(t):
        return mix(beat(t, 16), {"belly": (0, 3 * wave(t, 1, 0.2), 0), "young": dict(s=1 + 0.05 * wave(t, 2)), "head": (0, 3 * wave(t, 1, 0.3), 0), "feel.L": (0, 6 * wave(t, 1, 0.1), 0), "feel.R": (0, 6 * wave(t, 1, 0.1), 0)})

    def walk(t):
        return mix(beat(t, 24), {"body": (0, 4, 0), "belly": (0, -6 + 4 * wave(t, 1, 0.2), 0), "feel.L": (0, -10, 0), "feel.R": (0, -10, 0)})

    def attack(t):   # the belly swings forward and lets one go
        k = curve(t, (0, 0), (0.22, -0.7), (0.38, 1), (0.6, 0.6), (1, 0))
        return mix(beat(t, 18, 2), {"body": (0, -8 * k, 0), "belly": (0, -20 * k, 0), "young": dict(p=(0, 0, -0.06 * max(0, k)), s=1 + 0.16 * max(0, -k) - 0.12 * max(0, k)), "head": (0, 10 * k, 0)})

    def death(t):
        k = t * t
        return {"body": dict(p=(0.15 * t, 0, -0.5 * k), r=(50 * k, 40 * k, 50 * t)), "wing.L": (50 * t, 0, 0), "out.L": (30 * t, 0, 0), "wing.R": (-70 * t, 0, 0), "out.R": (-40 * t, 0, 0), "hind.L": (40 * t, 0, 0), "hind.R": (-50 * t, 0, 0), "belly": (0, -25 * k, 0), "young": dict(s=1 - 0.6 * k)}
    m.clip("idle", 1.8, idle, True)
    m.clip("walk", 1.3, walk, True)
    m.clip("attack", 1.0, attack, hit=0.34)
    m.clip("death", 1.2, death)
    m.build()


def soft(p):
    """The moth's wing bends where its outer half begins."""
    s = ".L" if p[1] > 0 else ".R"
    k = min(1.0, max(0.0, (abs(p[1]) - 0.8) / 0.4))
    return {b + s: w for b, w in (("wing", 1 - k), ("out", k)) if w > 0.02}


# A needle as long as the body, a belly of glowing blood in a dark cage, four rosy wings, hooked legs like a spider's. The team's: the plate on the hump and the wing tips.
def mosquito():
    m = Model("mosquito", "beasts", ground=False)
    m.bone("body", (0, 0, 0.85))
    m.bone("belly", (-0.12, 0, 0.78), "body")
    m.bone("head", (0.3, 0, 0.78), "body")
    m.bone("needle", (0.52, 0, 0.7), "head")
    m.bone("wingA.L", (0.0, 0.1, 1.06), "body")
    m.bone("wingB.L", (-0.1, 0.1, 1.02), "body")
    for i, x in enumerate((0.14, 0.0, -0.12)):
        m.bone(f"leg{i}.L", (x, 0.14, 0.74), "body")
    m.bone("tip", (1.2, 0, 0.44), "needle")
    m.add(ell((0.02, 0, 0.88), (0.25, 0.2, 0.2), "b_slate", 11, 8), bone="body")
    m.add(hull([(0.24, 0.07, 0.95), (0.2, 0.18, 0.88), (0.04, 0.22, 0.98), (0.02, 0.1, 1.14), (-0.18, 0.16, 1.02), (-0.24, 0.0, 1.02), (0.02, 0.0, 1.18), (0.26, 0.0, 0.98), (-0.14, 0.06, 1.12)], bevel=0.018, both=True).team(), bone="body")
    for x, z in ((0.14, 1.08), (0.0, 1.15), (-0.14, 1.08)):
        m.add(horn([(x, 0, z - 0.02), (x - 0.03, 0, z + 0.09), (x - 0.12, 0, z + 0.17)], 0.04, n=5), bone="body")
    # The belly, hanging: blood behind bars.
    axis = [(-0.1, 0.8, 0.1), (-0.24, 0.72, 0.18), (-0.42, 0.58, 0.225), (-0.58, 0.41, 0.215), (-0.7, 0.24, 0.14), (-0.77, 0.1, 0.0)]
    blood = tube([(x, 0, z) for x, z, _ in axis], [r for *_, r in axis], 12, smooth=70)
    m.add(blood.glow("#ff9a70", "#c0140e", (-0.4, 0.05, 0.78), 0.42), bone="belly")
    for k in range(5):   # bars along it, open on top
        a = math.radians(180 + (k - 2) * 52)
        path = []
        for i, (x, z, r) in enumerate(axis):
            d = Vector((-0.62, 0, -0.78))
            u = Vector((-0.78, 0, 0.62))
            q = math.sin(a) * (r + 0.012)
            w = math.cos(a) * (r + 0.012)
            path.append(Vector((x, q, z)) + u * w)
        m.add(tube(path, [(0.05, 0.02), (0.06, 0.025), (0.06, 0.025), (0.055, 0.025), (0.045, 0.02), 0.02], 6, "b_slate"), bone="belly")
    for i in (1, 2, 3):
        x, z, r = axis[i]
        d = (Vector((axis[i + 1][0], 0, axis[i + 1][1])) - Vector((axis[i - 1][0], 0, axis[i - 1][1]))).normalized()
        m.add(tube([Vector((x, 0, z)) - d * 0.03, Vector((x, 0, z)) + d * 0.03], [r + 0.02, r + 0.02], 12, "b_chitin", smooth=30).set(lift=0.1), bone="belly")
    # Head and needle.
    m.add(tube([(0.18, 0, 0.88), (0.34, 0, 0.82)], [0.1, 0.09], 8, "b_flesh"), bone="head")
    m.add(hull([(0.28, 0.11, 0.7), (0.28, 0.13, 0.86), (0.32, 0.06, 0.94), (0.5, 0.09, 0.82), (0.5, 0.08, 0.68), (0.6, 0.03, 0.74), (0.58, 0.03, 0.66)], "bone", 0.018, both=True).set(lift=-0.12), bone="head")
    for s in (1, -1):
        m.add(ell((0.4, 0.12 * s, 0.82), (0.09, 0.06, 0.085), n=9, rings=7, smooth=70).glow("#ffd27a", "#e85a0c", (0.46, 0.17 * s, 0.88), 0.12), bone="head")
        m.add(horn([(0.38, 0.05 * s, 0.9), (0.46, 0.13 * s, 1.08), (0.6, 0.18 * s, 1.18), (0.74, 0.16 * s, 1.16)], 0.036, "b_slate", 6), bone="head")
    m.add(tube([(0.52, 0, 0.72), (0.78, 0, 0.62), (1.0, 0, 0.53), (1.26, 0, 0.42)], [0.055, 0.036, 0.026, 0], 8, "bone", smooth=50), bone="needle")
    m.add(tube([(1.06, 0, 0.504), (1.17, 0, 0.458), (1.28, 0, 0.41)], [0.027, 0.021, 0], 7).glow("#ff7a50", "#c0140e", (1.28, 0, 0.41), 0.2), bone="needle")
    m.add(both(horn([(0.54, 0.05, 0.68), (0.66, 0.1, 0.58), (0.72, 0.07, 0.49)], 0.028, n=5)), bone="head")
    # Wings.
    for b, root, tip, w, tr in (("wingA.L", (0.02, 0.08, 1.08), (-0.34, 0.8, 1.32), 0.13, 0.16), ("wingB.L", (-0.1, 0.08, 1.04), (-0.74, 0.5, 1.2), 0.1, 0.14)):
        wg = wing(root, tip, w, tr, "b_wing_rose", (7, 3), 0.04, 0.02)
        m.add(both(wg.set(noise=0.03, lift=0.04), *veins(root, tip, w, tr, "b_flesh", 0.011, 3, 0.05)), bone=b)
        r0, t0 = Vector(root), Vector(tip)
        m.add(both(wing(r0.lerp(t0, 0.72) + Vector((0, 0, 0.034)), r0.lerp(t0, 1.03) + Vector((0, 0, 0.004)), w * 0.66, tr * 0.66, thick=0.03, n=(4, 2)).team()), bone=b)
    # Legs: up, out and down in a hook.
    for i, (x, fx, y) in enumerate(((0.14, 0.42, 0.6), (0.0, 0.04, 0.72), (-0.12, -0.38, 0.62))):
        m.add(both(*limb(f"leg{i}.L", [(x, 0.13, 0.76), (x + (fx - x) * 0.45, y * 0.66, 0.96), (fx, y, 0.5), (fx * 1.05 - 0.03, y * 0.88, 0.08)], [0.042, 0.034, 0.027, 0], "b_slate", "bone", 5)))
    m.info["air"] = True
    low = min(p.v[:, 2].min() for p in m.parts)
    for p in m.parts:
        p.move(0, 0, 0.02 - low)
    m.bones = {n: ((x, y, z + 0.02 - low), up) for n, ((x, y, z), up) in m.bones.items()}

    def legs(t, a, base=0):
        return {f"leg{i}.{s}": ((a * wave(t, 1, 0.2 * i)) * (1 if s == "L" else -1), base + a * wave(t, 1, 0.2 * i + 0.3), 0) for i in range(3) for s in "LR"}

    def idle(t):
        return {**flap(t, ("wingA", "wingB"), 12, 8, 0, 4), **legs(t, 5), "body": dict(p=(0, 0, 0.035 * wave(t))), "belly": dict(r=(0, 5 * wave(t, 1, -0.2), 0), s=1 + 0.03 * wave(t, 2)), "head": (0, 3 * wave(t, 1, 0.2), 8 * wave(t, 1, 0.4))}

    def walk(t):
        return {**flap(t, ("wingA", "wingB"), 16, 5, 0, 6), **legs(t, 5, 20), "body": dict(p=(0, 0, 0.02 * wave(t)), r=(0, 10, 0)), "belly": (0, 12 + 4 * wave(t, 1, -0.2), 0), "head": (0, -8, 0)}

    def attack(t):
        k = curve(t, (0, 0), (0.25, -1), (0.4, 1), (0.6, 0.8), (1, 0))
        up, lo = max(0, k), max(0, -k)
        return {**flap(t, ("wingA", "wingB"), 16, 5, 0, 6), "body": dict(p=(0.12 * k, 0, 0.02 * lo), r=(0, 16 * up - 14 * lo, 0)), "head": (0, -8 * up - 8 * lo, 0), "belly": dict(r=(0, -16 * k, 0), s=1 + 0.12 * up), **{f"leg0.{s}": (0, -30 * k, 0) for s in "LR"}, **{f"leg1.{s}": (0, -14 * k, 0) for s in "LR"}, "needle": dict(p=(0.06 * up, 0, -0.02 * up))}

    def death(t):
        k = t * t
        return {"body": dict(p=(0.15 * t, 0, -0.35 * k), r=(140 * k, 30 * t, -60 * t)), "belly": dict(r=(0, -30 * k, 0), s=1 - 0.35 * k), **{f"leg{i}.{s}": (-50 * t * (1 if s == "L" else -1), 0, 0) for i in range(3) for s in "LR"}, "wingA.L": (50 * t, 0, 0), "wingA.R": (30 * t, 0, 0), "wingB.L": (30 * t, 0, 0), "wingB.R": (40 * t, 0, 0)}
    m.clip("idle", 1.8, idle, True)
    m.clip("walk", 1.2, walk, True)
    m.clip("attack", 0.8, attack, hit=0.3)
    m.clip("death", 1.0, death)
    m.build()


# One huge eye under a pale skull in lobes, horned; a red bag below with five hanging arms. The team's: the lid and the band over the skull.
def gazer():
    m = Model("gazer", "beasts", ground=False)
    m.bone("body", (0, 0, 0.95))
    m.bone("eye", (0.38, 0, 0.98), "body")
    m.bone("lid", (0.38, 0, 1.0), "body")
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.6
        m.bone(f"arm{i}", (-0.1 + 0.24 * math.cos(a), 0.24 * math.sin(a), 0.62), "body")
        m.bone(f"arm{i}b", (-0.12 + 0.34 * math.cos(a), 0.36 * math.sin(a), 0.34), f"arm{i}")
    m.bone("tip", (0.8, 0, 0.98), "eye")
    bag = lathe([(0.52, 0), (0.56, 0.24), (0.68, 0.42), (0.85, 0.5), (1.0, 0.48), (1.1, 0.3), (1.12, 0)], 13, "b_flesh", 60, "z").scale(1.12, 1.0, 1).move(-0.1, 0, 0)
    m.add(bag, bone="body")
    for k in range(8):
        a = math.radians(45 * k + 65)
        if math.cos(a) < 0.75:
            p = (-0.1 + 0.545 * math.cos(a), 0.485 * math.sin(a), 0.78)
            m.add(rock(p, (0.045, 0.045, 0.03), k, "b_honey", 0, 8).glow("#fff0a0", "#f0a020", p, 0.06), bone="body")
    # The skull: lobes in two rows, lapped to the rear, a groove down the middle.
    lobes = ((0.3, 0.2, 1.24, 0.27, 0.23, 0.21), (-0.04, 0.26, 1.27, 0.27, 0.27, 0.23), (-0.38, 0.24, 1.18, 0.25, 0.25, 0.22), (-0.6, 0.14, 1.02, 0.19, 0.18, 0.19), (0.12, 0.45, 1.08, 0.22, 0.13, 0.17), (-0.24, 0.47, 1.04, 0.24, 0.14, 0.18))
    for i, (x, y, z, a, b, c) in enumerate(lobes):
        m.add(both(ell((x, y, z), (a * 1.12, b * 1.1, c * 1.1), "shell", 11, 7, 0.85, 60).rot("y", 8 - 9 * i, (x, y, z)).set(lift=0.0 - 0.06 * (i % 2))), bone="body")
    # The band along the groove, spikes on it.
    for x, z, l in ((0.3, 1.435, 0.2), (0.0, 1.47, 0.2), (-0.3, 1.42, 0.2), (-0.56, 1.25, 0.16)):
        m.add(hull([(x + l, 0.09, z - 0.02), (x - l, 0.12, z - 0.02), (x + l * 0.8, 0, z + 0.045), (x - l * 1.1, 0, z + 0.06), (x + l, 0.09, z - 0.12), (x - l, 0.12, z - 0.14)], bevel=0.016, both=True).team(), bone="body")
    for x, y, z, d, r in ((0.12, 0.3, 1.42, (0.1, 0.35), 0.075), (-0.3, 0.32, 1.35, (-0.18, 0.35), 0.07), (-0.62, 0.2, 1.12, (-0.4, 0.15), 0.06)):
        m.add(both(horn([(x, y, z - 0.04), (x + d[0] * 0.5, y + d[1] * 0.55, z + 0.12), (x + d[0] * 0.6 - 0.05, y + d[1] * 0.7, z + 0.3)], r, n=6)), bone="body")
    # The eye: white, iris in rings, slit.
    c = Vector((0.42, 0, 0.98))
    f = Vector((1, 0, 0.62)).normalized()   # it looks up a little, or from above one sees no eye
    ball = ell(tuple(c), (0.37, 0.37, 0.37), "white", 16, 12, smooth=70)
    ball.paint = lambda p, n: ("b_flesh", 0.2) if (Vector(p) - c).normalized().dot(f) < 0.12 else ("white", 0.12)
    m.add(ball, bone="eye")
    for r, z, col in ((0.215, 0.322, ("#ffb040", "#c8240c")), (0.13, 0.352, ("#ffe88a", "#ff8a14"))):
        m.add(lathe([(-0.02, r * 1.02), (0.012, r), (0.03, r * 0.6), (0.034, 0)], 16, smooth=60).glow(col[0], col[1], (0.036, 0, 0), r * 1.0).aim(f).move(*(c + f * z)), bone="eye")
    m.parts[-1].flat_glow = lambda p: lin("#ff9a1c")
    m.parts[-2].flat_glow = lambda p: lin("#c4260e")
    m.add(lathe([(0, 0.085), (0.02, 0.07), (0.026, 0)], 12, "ink", smooth=50).scale(1, 0.62, 1.25).aim(f).move(*(c + f * 0.378)), bone="eye")
    m.add(ell(tuple(c + f * 0.335 + Vector((0.0, 0.085, 0.09))), (0.03, 0.045, 0.045), n=8, rings=5).glow("#ffffff"), bone="eye")
    lid = shell(tuple(c), (0.42, 0.42, 0.42), az=(-86, 86), el=(66, 88), n=(7, 2), bevel=0.018, thick=0.1)
    m.add(lid.team(), bone="lid")
    m.add(shell(tuple(c), (0.41, 0.41, 0.41), "b_flesh", (-70, 70), (-52, -14), (7, 2), 0.018, thick=0.12).set(lift=0.05), bone="body")
    # Arms.
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.6
        cc, q = math.cos(a), math.sin(a)
        A = Vector((-0.1, 0, 0))
        p = [A + Vector((0.22 * cc, 0.22 * q, 0.68)), A + Vector((0.33 * cc, 0.33 * q, 0.5)), A + Vector((0.37 * cc, 0.37 * q, 0.33))]
        w = [p[2], A + Vector((0.42 * cc, 0.42 * q, 0.2)), A + Vector((0.5 * cc - 0.05, 0.5 * q, 0.1)), A + Vector((0.63 * cc - 0.08, 0.6 * q, 0.03 + 0.03 * (i % 2)))]
        m.add(tube(p, [0.12, 0.085, 0.066], 8, "b_flesh", smooth=55), bone=f"arm{i}")
        m.add(tube(w, [0.068, 0.056, 0.042, 0.018], 8, "b_flesh", smooth=55).set(lift=0.05), bone=f"arm{i}b")
        m.add(horn([w[3] + Vector((-0.04 * cc, -0.04 * q, 0)), w[3] + Vector((0.05 * cc, 0.05 * q, 0.0)), w[3] + Vector((0.1 * cc, 0.1 * q, -0.02))], 0.028, n=5), bone=f"arm{i}b")
    m.info["air"] = True

    def arms(t, a, back=0):
        d = {}
        for i in range(5):
            c, q = math.cos(2 * math.pi * i / 5 + 0.6), math.sin(2 * math.pi * i / 5 + 0.6)
            u, v = a * wave(t, 1, 0.13 * i), 1.5 * a * wave(t, 1, 0.13 * i - 0.18)
            d[f"arm{i}"], d[f"arm{i}b"] = (q * u, back - c * u, 0), (q * v, back * 0.8 - c * v, 0)
        return d

    def idle(t):
        look = curve(t, (0, 0), (0.15, 14), (0.4, 14), (0.5, -16), (0.8, -16), (0.95, 0))
        blink = curve(t, (0.42, 0), (0.46, 1), (0.5, 0))
        return {**arms(t, 8), "body": dict(p=(0, 0, 0.045 * wave(t))), "eye": (0, 4 * wave(t), look), "lid": (0, 62 * blink, 0)}

    def walk(t):
        return {**arms(t, 7, 22), "body": dict(p=(0, 0, 0.03 * wave(t)), r=(0, 7, 0)), "eye": (0, -6, 4 * wave(t))}

    def attack(t):
        k = curve(t, (0, 0), (0.3, 1), (0.55, 0.8), (1, 0))
        return {**arms(t, 10, -10 * k), "body": dict(p=(-0.04 * k, 0, 0.05 * k), r=(0, -8 * k, 0)), "eye": dict(s=1 + 0.09 * k), "lid": (0, -22 * k, 0)}

    def death(t):
        k = t * t
        return {**arms(t, 20, -30 * t), "body": dict(p=(0.05 * t, 0, -0.4 * k), r=(70 * k, 40 * t, 30 * t)), "eye": dict(r=(0, 30 * t, 0), s=1 - 0.12 * k), "lid": (0, 74 * t, 0)}
    m.clip("idle", 4.0, idle, True)
    m.clip("walk", 1.8, walk, True)
    m.clip("attack", 0.8, attack, hit=0.24)
    m.clip("death", 1.0, death)
    m.build()


# A fat pale grub on six short legs with a moth's ears, gold eyes, tusks, wings that are not grown yet. The team's: the wing buds.
def mothling():
    m = Model("mothling", "beasts")
    m.bone("body", (0, 0, 0.2))
    m.bone("tail", (-0.16, 0, 0.18), "body")
    m.bone("head", (0.18, 0, 0.24), "body")
    m.bone("jaw.L", (0.34, 0.06, 0.16), "head")
    m.bone("wing.L", (0.06, 0.07, 0.36), "body")
    for i, x in enumerate((0.14, 0.0, -0.14)):
        m.bone(f"leg{i}.L", (x, 0.12, 0.15), "body")
    for i, (x, r, z) in enumerate(((0.12, 0.155, 0.23), (-0.02, 0.17, 0.235), (-0.16, 0.16, 0.225), (-0.29, 0.13, 0.2), (-0.4, 0.09, 0.17))):
        m.add(tube([(x + 0.07, 0, z), (x + 0.04, 0, z), (x - 0.05, 0, z), (x - 0.09, 0, z)], [r * 0.8, r, r * 1.03, r * 0.82], 11, "b_tan" if i % 2 else "b_grub", smooth=32).set(lift=0.0 if i % 2 else -0.12), bone="body" if i < 2 else "tail")
    m.add(hull([(0.18, 0.12, 0.17), (0.18, 0.14, 0.32), (0.22, 0.06, 0.42), (0.35, 0.11, 0.32), (0.37, 0.1, 0.17), (0.41, 0.04, 0.28), (0.4, 0.05, 0.15)], "b_chitin", 0.016, both=True).set(lift=0.1), bone="head")
    for s in (1, -1):
        m.add(ell((0.33, 0.11 * s, 0.3), (0.062, 0.045, 0.06), n=9, rings=6, smooth=70).glow("#fff2a0", "#f0a010", (0.37, 0.15 * s, 0.34), 0.09), bone="head")
        m.add(tuft((0.26, 0.07 * s, 0.39), (0.35, 0.6 * s, 0.75), 0.17, 0.1, "b_honey", 25, (-1, 0, 0.6), 0.02).set(lift=0.05), bone="head")
        m.add(tuft((0.24, 0.05 * s, 0.4), (-0.1, 0.4 * s, 0.9), 0.14, 0.08, "b_honey", 25, (-1, 0, 0.3), 0.02), bone="head")
        for i in range(2):
            a = Vector((0.08 - 0.07 * i, 0.06 * s, 0.38 - 0.02 * i))
            b = a + Vector((-0.3 + 0.05 * i, (0.23 - 0.1 * i) * s, 0.12 - 0.08 * i))
            w = wing(a, b, 0.07, 0.09, "b_wing_moth", (5, 2), 0.02, 0.022)
            m.add(w.team() if i == 0 else w.set(lift=0.1), bone="wing.L")
        a, b = Vector((0.08, 0.06 * s, 0.4)), Vector((-0.22, 0.29 * s, 0.52))
        m.add(*[v.set(lift=-0.05) for v in veins(a, b, 0.07, 0.09, "b_wing_moth", 0.008, 3, 0.02)], bone="wing.L")
    for k in range(7):   # a ruff
        a = math.radians((k - 3) * 42)
        q, z = math.sin(a), math.cos(a)
        m.add(tuft((0.19, q * 0.12, 0.25 + z * 0.12), (-0.7, q * 0.6, z * 0.6), 0.16, 0.13, "b_wing_pale", 35, (0.2, q, z), 0.02), bone="body")
    m.add(both(horn([(0.36, 0.07, 0.17), (0.46, 0.1, 0.13), (0.5, 0.05, 0.08)], 0.036, n=6)), bone="jaw.L")
    for i, x in enumerate((0.14, 0.0, -0.14)):
        m.add(both(*limb(f"leg{i}.L", [(x, 0.11, 0.16), (x + 0.02 - 0.02 * i, 0.21, 0.17), (x + 0.05 - 0.05 * i, 0.25, 0.0)], [0.042, 0.036, 0], "b_chitin", "b_chitin")))
    m.info["stride"] = 0.55

    def idle(t):
        w = 14 * max(0, wave(t, 2))
        return {"body": dict(p=(0, 0, 0.006 * wave(t))), "head": (0, 4 * wave(t, 1, 0.2), 9 * wave(t, 1, 0.4)), "tail": (0, 6 * wave(t), 0), "wing.L": (w, 0, 0), "wing.R": (-w, 0, 0)}

    def walk(t):
        d = scuttle(t, tripod(), 30, 26)
        w = 22 + 18 * wave(t, 3)
        d.update({"body": dict(p=(0, 0, 0.02 * wave(t, 2)), r=(5 * wave(t), 0, 0)), "tail": (0, 7 * wave(t, 2), 9 * wave(t)), "wing.L": (w, 0, 0), "wing.R": (-w, 0, 0)})
        return d

    def attack(t):
        k = curve(t, (0, 0), (0.2, -1), (0.4, 1), (0.6, 0.6), (1, 0))
        o = curve(t, (0, 0), (0.25, 1), (0.42, 0))
        return {"body": dict(p=(0.09 * k, 0, 0.03 * max(0, k)), r=(0, -10 * k, 0)), "head": (0, 12 * k - 16 * o, 0), "jaw.L": (0, 0, 34 * o), "jaw.R": (0, 0, -34 * o), "wing.L": (34 * o, 0, 0), "wing.R": (-34 * o, 0, 0)}

    def death(t):
        k = curve(t, (0, 0), (0.6, 1), (0.75, 0.93), (1, 1))
        c = {f"leg{i}.{s}": (-46 * k * (1 if s == "L" else -1), 0, 0) for i in range(3) for s in "LR"}
        return {**c, "root": dict(r=(172 * k, 0, 20 * k), p=(0, 0, 0.42 * k + 0.15 * math.sin(math.pi * min(1, t / 0.6)))), "tail": (0, -26 * k, 0), "wing.L": (-20 * k, 0, 0), "wing.R": (24 * k, 0, 0)}
    m.clip("idle", 1.6, idle, True)
    m.clip("walk", 0.3, walk, True)
    m.clip("attack", 0.44, attack, hit=0.17)
    m.clip("death", 0.6, death)
    m.build()


# A fox on its hind legs in somebody else's hood, a grinning green mask before its face, a brush too big to hide. The team's: the cloak, whose colour it takes to be let in.
def changeling():
    m = Model("changeling", "beasts")
    m.bone("hips", (0, 0, 0.32))
    m.bone("chest", (0, 0, 0.42), "hips")
    m.bone("head", (0.02, 0, 0.62), "chest")
    m.bone("mask", (0.2, 0, 0.7), "head")
    m.bone("cloak", (-0.08, 0, 0.56), "chest")
    m.bone("tail", (-0.12, 0, 0.3), "hips")
    m.bone("tail2", (-0.36, 0, 0.36), "tail")
    m.bone("arm.L", (0.02, 0.15, 0.52), "chest")
    m.bone("leg.L", (0.0, 0.09, 0.3), "hips")
    fur = "b_rust"
    m.add(tube([(0, 0, 0.26), (0, 0, 0.36), (0.01, 0, 0.48), (0.0, 0, 0.6)], [(0.11, 0.1), (0.15, 0.13), (0.14, 0.12), (0.09, 0.08)], 10, "b_purple", smooth=40), bone="chest")
    m.add(tube([(0, 0, 0.35), (0, 0, 0.4)], [(0.158, 0.138), (0.158, 0.138)], 10, "b_honey", smooth=30), bone="chest")
    # Hood with the ears through it.
    m.add(hull([(-0.14, 0.09, 0.6), (-0.16, 0.12, 0.76), (-0.1, 0.09, 0.9), (0.06, 0.12, 0.93), (0.1, 0.17, 0.78), (0.08, 0.14, 0.6), (0.14, 0.06, 0.88), (-0.2, 0.0, 0.72), (-0.1, 0.0, 0.94), (0.06, 0.0, 0.96)], "b_purple", 0.022, both=True).set(lift=0.02), bone="head")
    for s in (1, -1):
        m.add(hull([(0.05, 0.06 * s, 0.9), (0.0, 0.17 * s, 0.85), (-0.05, 0.1 * s, 0.88), (-0.02, 0.17 * s, 1.1), (0.04, 0.12 * s, 0.98)], fur, 0.01).set(lift=0.08), bone="head")
        m.add(hull([(0.052, 0.085 * s, 0.91), (0.035, 0.15 * s, 0.88), (0.005, 0.165 * s, 1.05), (0.055, 0.12 * s, 0.96)], "ink", 0), bone="head")
    m.add(hull([(0.06, 0.12, 0.62), (0.06, 0.14, 0.78), (0.17, 0.09, 0.8), (0.17, 0.09, 0.62), (0.08, 0.06, 0.86)], fur, 0.014, both=True), bone="head")
    m.add(hull([(0.14, 0.055, 0.6), (0.14, 0.05, 0.655), (0.34, 0.03, 0.6), (0.33, 0.025, 0.63)], "b_wing_pale", 0.01, both=True), bone="head")
    m.add(hull([(0.33, 0.022, 0.605), (0.33, 0.02, 0.64), (0.365, 0.015, 0.61), (0.36, 0.015, 0.635)], "ink", 0, both=True), bone="head")
    # The mask, pushed up on the brow so that one sees it from above.
    face = []
    for z, w, x in ((0.0, 0.05, 0.02), (0.06, 0.12, 0.035), (0.15, 0.155, 0.04), (0.23, 0.13, 0.03), (0.28, 0.07, 0.01)):
        face += [(x, w, z), (x - 0.045, w * 1.02, z)]
    face += [(0.075, 0, 0.14), (0.07, 0, 0.06)]
    tilt = lambda p: p.rot("y", -34).move(0.19, 0, 0.665)
    m.add(tilt(hull(face, "leaf", 0.016, both=True).set(lift=-0.02)), bone="mask")
    for s in (1, -1):
        e = hull([(0.045, 0.03 * s, 0.16), (0.045, 0.115 * s, 0.215), (0.045, 0.105 * s, 0.15), (0.075, 0.06 * s, 0.175)], bevel=0)
        m.add(tilt(e.glow("#fff6b0", "#ffc020", (0.07, 0.07 * s, 0.18), 0.07)), bone="mask")
        m.add(tilt(hull([(0.03, 0.02 * s, 0.2), (0.03, 0.14 * s, 0.27), (0.035, 0.12 * s, 0.235), (0.07, 0.03 * s, 0.195), (0.06, 0.12 * s, 0.25)], "leaf_dark", 0.006)), bone="mask")
        for i in range(3):
            m.add(tilt(horn([(0.055 - 0.008 * i, (0.018 + 0.03 * i) * s, 0.085 + 0.006 * i), (0.075 - 0.01 * i, (0.018 + 0.03 * i) * s, 0.06), (0.06 - 0.01 * i, (0.018 + 0.03 * i) * s, 0.035)], 0.015, n=4)), bone="mask")
    m.add(tilt(hull([(0.045, 0.09, 0.09), (0.05, 0.0, 0.09), (0.045, 0.07, 0.035), (0.05, 0.0, 0.03), (0.063, 0, 0.06)], "ink", 0, both=True)), bone="mask")
    # Cloak: broad locks from the shoulders, a scarf.
    for y, d, l, w in ((0.0, (-0.75, 0.0, -0.85), 0.44, 0.27), (0.1, (-0.6, 0.32, -0.8), 0.45, 0.25), (0.16, (-0.22, 0.6, -0.75), 0.36, 0.24)):
        q = tuft((-0.08 + 0.06 * (y > 0.12), y, 0.6), d, l, w, "white", 20, (-0.6, y * 3, 0.7), 0.03, 0.45).team()
        m.add(both(q) if y else q, bone="cloak")
    for y, d, l in ((0.05, (-0.8, 0.15, -0.6), 0.28), (0.13, (-0.55, 0.6, -0.5), 0.27)):   # a shorter cape over it
        m.add(both(tuft((-0.06, y, 0.63), d, l, 0.2, "white", 30, (-0.5, y * 3, 0.9), 0.03, 0.5).team()), bone="cloak")
    for y in (-0.05, 0.0, 0.05):
        m.add(tuft((0.13, y, 0.56), (0.5, y * 4, -0.8), 0.13, 0.07, "b_wing_pale", 20, (1, 0, 0.3), 0.02), bone="chest")
    m.add(tube([(0.0, 0, 0.56), (0.0, 0, 0.6), (0.0, 0, 0.64)], [(0.15, 0.14), (0.18, 0.165), (0.14, 0.13)], 10, smooth=30).team(), bone="cloak")
    m.add(both(tube([(0.02, 0.14, 0.53), (0.1, 0.21, 0.44), (0.2, 0.17, 0.41)], [0.052, 0.045, 0.036], 7, "b_purple"), rock((0.23, 0.155, 0.41), (0.045, 0.04, 0.035), 3, fur, 0, 9)), bone="arm.L")
    m.add(both(tube([(0.0, 0.09, 0.3), (0.05, 0.11, 0.18), (-0.02, 0.11, 0.05)], [(0.07, 0.08), 0.055, 0.04], 7, "b_purple").on("leg.L"), tube([(-0.03, 0.11, 0.035), (0.06, 0.115, 0.045), (0.13, 0.115, 0.03)], [(0.04, 0.034), (0.05, 0.044), (0.04, 0.025)], 7, fur).on("leg.L"), *claws(0.13, 0.115, 0.045, "leg.L")))
    m.add(tube([(-0.1, 0, 0.3), (-0.2, 0, 0.26), (-0.34, 0, 0.33)], [0.045, 0.085, 0.115], 9, fur, smooth=50), bone="tail")
    m.add(tube([(-0.32, 0, 0.32), (-0.42, 0, 0.45), (-0.43, 0, 0.6), (-0.4, 0, 0.66)], [0.115, 0.125, 0.09, 0.07], 9, fur, smooth=50).set(lift=0.06), bone="tail2")
    m.add(horn([(-0.415, 0, 0.62), (-0.38, 0, 0.73), (-0.3, 0, 0.8)], 0.088, "b_wing_pale", 9), bone="tail2")
    m.info["stride"] = 0.62

    def idle(t):   # looks round; now and then the mask slips
        slip = curve(t, (0.55, 0), (0.62, 1), (0.8, 1), (0.88, 0))
        return {"chest": dict(p=(0, 0, 0.006 * wave(t, 2))), "head": (0, 2 * wave(t), 20 * wave(t, 1, 0.1)), "mask": (10 * slip, 16 * slip, 0), "arm.R": (0, -44 * slip, 0), "tail": (0, 0, 14 * wave(t, 2)), "tail2": (0, 0, 12 * wave(t, 2, -0.15)), "cloak": (0, 3 * wave(t, 2), 0)}

    def walk(t):   # on tiptoe
        a, b = step(t, 0, 30, 0.05), step(t, 0.5, 30, 0.05)
        return {"leg.L": dict(r=(0, a[0], 0), p=(0, 0, a[1])), "leg.R": dict(r=(0, b[0], 0), p=(0, 0, b[1])), "hips": dict(p=(0, 0, 0.02 * wave(t, 2, 0.1)), r=(0, 10, 0)), "head": (0, -8, 6 * wave(t)), "arm.L": (0, 22 * wave(t), 0), "arm.R": (0, -22 * wave(t), 0), "tail": (0, 12, 16 * wave(t)), "tail2": (0, 0, 14 * wave(t, 1, -0.15)), "cloak": (0, 14 + 5 * wave(t, 2), 0)}

    def attack(t):
        k = curve(t, (0, 0), (0.3, 1), (0.6, 0.9), (1, 0))
        return {"hips": dict(p=(0, 0, 0.05 * math.sin(math.pi * t))), "head": (0, -10 * k, 0), "mask": (0, -26 * k, 0), "arm.L": (0, -80 * k, 0), "arm.R": (0, -80 * k, 0), "tail": (0, -18 * k, 0)}

    def death(t):
        k = curve(t, (0, 0), (0.6, 1), (0.75, 0.94), (1, 1))
        return {"root": dict(r=(0, -84 * k, 10 * k), p=(0.1 * k, 0, 0.16 * k)), "mask": dict(p=(0.12 * math.sin(math.pi * k) - 0.04 * k, 0.26 * k, 0.05 * k), r=(0, 20 * k, 40 * k)), "head": (0, 24 * k, 20 * k), "arm.L": (-50 * k, 0, 0), "arm.R": (60 * k, 0, 0), "leg.L": (0, -30 * k, 0), "tail": (0, 40 * k, 30 * k), "tail2": (0, 30 * k, 0)}
    m.clip("idle", 3.0, idle, True)
    m.clip("walk", 0.45, walk, True)
    m.clip("attack", 0.6, attack, hit=0.2)
    m.clip("death", 0.8, death)
    m.build()


# A mushroom that walks: a cap wider than its shoulders, a pale stump with embers for eyes, grey boots, a pod that spits held in one hand. The team's: the spots.
def sporeling():
    m = Model("sporeling", "beasts")
    m.bone("hips", (0, 0, 0.2))
    m.bone("body", (0, 0, 0.32), "hips")
    m.bone("cap", (0, 0, 0.56), "body")
    m.bone("gun", (0.1, -0.2, 0.4), "body")
    m.bone("arm.L", (0.02, 0.19, 0.42), "body")
    m.bone("leg.L", (0, 0.1, 0.2), "hips")
    m.bone("tip", (0.52, -0.22, 0.38), "gun")
    m.add(lathe([(0.12, 0), (0.13, 0.15), (0.2, 0.215), (0.32, 0.205), (0.46, 0.165), (0.62, 0.15), (0.66, 0)], 12, "b_wing_pale", 45, "z").set(lift=0.12), bone="body")
    for k in range(9):   # folds of a skirt
        a = math.radians(40 * k)
        m.add(tuft((0.17 * math.cos(a), 0.17 * math.sin(a), 0.33), (math.cos(a) * 0.35, math.sin(a) * 0.35, -1), 0.19, 0.16, "b_slate", 14, (math.cos(a), math.sin(a), 0.2), 0.02).set(lift=0.05), bone="body")
    for s in (1, -1):
        m.add(eye((0.158, 0.068 * s, 0.5), (0.042, 0.036), (1, 0.4 * s, 0), "#fff0a0", "#ff7a10"), bone="body")
        m.add(hull([(0.15, 0.02 * s, 0.525), (0.13, 0.13 * s, 0.56), (0.185, 0.03 * s, 0.53), (0.165, 0.11 * s, 0.555), (0.12, 0.07 * s, 0.59)], "b_wing_pale", 0.006).set(lift=-0.15), bone="body")
    m.add(hull([(0.17, 0.05, 0.42), (0.17, 0.05, 0.4), (0.15, 0.07, 0.43), (0.185, 0, 0.41)], "ink", 0, both=True), bone="body")
    # The cap: gills under it, a peach rim, red above, and it sits a little askew.
    r = 0.44
    cap = lathe([(0.60, 0.13), (0.56, 0.36), (0.565, r), (0.61, r * 1.03), (0.68, r * 0.95), (0.77, r * 0.76), (0.84, r * 0.5), (0.875, r * 0.24), (0.88, 0)], 16, "b_flesh", 45, "z").rough(0.008, 3)
    cap.paint = lambda p, n: ("b_wing_pale", -0.12) if n.z < -0.2 else (("b_grub", 0.02) if p[2] < 0.65 else ("b_flesh", 0.16 + 0.25 * (0.8 - p[2])))
    m.add(cap, bone="cap")
    for k in range(18):
        a = math.radians(20 * k)
        m.add(hull([(0.15, 0, 0.6), (0.4, 0, 0.555), (0.4, 0, 0.575), (0.15, 0.008, 0.615), (0.4, 0.01, 0.57)], "b_wing_pale", 0).rot("z", math.degrees(a)).set(lift=-0.05), bone="cap")
    for a, e, s in ((10, 40, 0.1), (75, 32, 0.085), (135, 44, 0.095), (200, 30, 0.085), (255, 42, 0.1), (320, 28, 0.075), (0, 84, 0.105), (45, 16, 0.05), (165, 16, 0.055), (290, 14, 0.05), (105, 12, 0.045), (230, 12, 0.045)):
        a, e = math.radians(a), math.radians(e)
        d = Vector((math.cos(a) * math.cos(e) / r, math.sin(a) * math.cos(e) / r, math.sin(e) / 0.29)).normalized()
        p = (r * 0.99 * math.cos(a) * math.cos(e), r * 0.99 * math.sin(a) * math.cos(e), 0.6 + 0.285 * math.sin(e))
        m.add(lathe([(-0.03, s), (0.004, s * 0.95), (0.016, s * 0.6), (0.02, 0)], 10, smooth=40).aim(d).move(*p).team(), bone="cap")
    # Arms; the pod that spits.
    m.add(both(tube([(0.0, 0.17, 0.45), (0.08, 0.25, 0.36), (0.19, 0.22, 0.34)], [0.055, 0.05, 0.05], 7, "b_wing_pale")))
    for p, b in zip(m.parts[-2:], ("arm.L", "gun")):
        p.bone = b
    m.add(rock((0.21, 0.215, 0.34), (0.05, 0.05, 0.045), 2, "b_slate", 0, 9), bone="arm.L")
    m.add(lathe([(0.0, 0), (0.02, 0.06), (0.1, 0.085), (0.2, 0.06), (0.3, 0.05), (0.37, 0.075), (0.39, 0.06), (0.33, 0.03)], 9, "bark", 30).move(0.13, -0.225, 0.37), bone="gun")
    m.add(lathe([(0.24, 0.063), (0.28, 0.063)], 9, "b_honey", 30).move(0.13, -0.225, 0.37), bone="gun")
    m.add(ell((0.49, -0.225, 0.37), (0.035, 0.055, 0.055), n=9, rings=6, smooth=70).glow("#fff6b0", "#ff9a1e", (0.52, -0.225, 0.39), 0.07), bone="gun")
    m.add(ell((0.22, -0.225, 0.45), (0.06, 0.05, 0.05), n=8, rings=6, smooth=70).glow("#fff2a0", "#e8860c", (0.23, -0.225, 0.49), 0.09), bone="gun")
    m.add(both(tube([(0, 0.1, 0.22), (0.0, 0.11, 0.1)], [0.07, 0.065], 8, "b_wing_pale"), hull([(-0.07, 0.05, 0), (-0.07, 0.17, 0), (-0.06, 0.06, 0.12), (-0.06, 0.16, 0.12), (0.13, 0.05, 0), (0.13, 0.17, 0), (0.1, 0.07, 0.07), (0.1, 0.15, 0.07), (0.05, 0.06, 0.12), (0.05, 0.16, 0.12)], "b_chitin", 0.014).set(lift=0.1)), bone="leg.L")
    m.info["stride"] = 0.4

    def idle(t):
        b = wave(t)
        return {"body": dict(s=(1 + 0.015 * b, 1 + 0.015 * b, 1 + 0.02 * b)), "cap": (3 * wave(t, 1, 0.2), 3 * b, 0), "gun": (0, 4 * wave(t, 1, 0.1), 0), "arm.L": (0, 5 * b, 0)}

    def walk(t):   # waddles
        a, b = step(t, 0, 28, 0.05), step(t, 0.5, 28, 0.05)
        return {"leg.L": dict(r=(0, a[0], 0), p=(0, 0, a[1])), "leg.R": dict(r=(0, b[0], 0), p=(0, 0, b[1])), "hips": dict(p=(0, 0, 0.012 * wave(t, 2)), r=(7 * wave(t, 1, 0.25), 0, 5 * wave(t))), "cap": (-8 * wave(t, 1, 0.1), 3 * wave(t, 2), 0), "arm.L": (0, 24 * wave(t), 0), "gun": (0, 4 * wave(t, 2), 0)}

    def attack(t):
        k = curve(t, (0, 0), (0.08, 1), (0.35, 0.3), (1, 0))
        return {"gun": dict(p=(-0.09 * k, 0, 0), r=(0, -16 * k, 0)), "body": (0, -9 * k, 0), "cap": (0, -10 * curve(t, (0, 0), (0.15, 1), (0.4, -0.4), (1, 0)), 0)}

    def death(t):
        k = curve(t, (0, 0), (0.5, 1), (0.65, 0.93), (1, 1))
        f = curve(t, (0.2, 0), (0.9, 1))
        return {"root": dict(r=(0, 80 * k, 0), p=(-0.12 * k, 0, 0.16 * k)), "cap": dict(p=(0, 0, 0.1 * f), r=(20 * f, 0, 0), s=(1, 1, 1 - 0.3 * f)), "gun": dict(p=(0, -0.12 * k, 0), r=(0, 0, -50 * k)), "arm.L": (0, -60 * k, 0), "leg.L": (0, 24 * k, 0)}
    m.clip("idle", 2.2, idle, True)
    m.clip("walk", 0.7, walk, True)
    m.clip("attack", 0.7, attack, hit=0.05)
    m.clip("death", 0.8, death)
    m.build()


# What hatches in the den: a pale ringed grub, a brown head, small bone jaws. The team's: a stripe down the back.
def maggot():
    m = Model("maggot", "beasts")
    xs = (0.2, 0.06, -0.08, -0.22, -0.35)
    rs = (0.115, 0.145, 0.15, 0.13, 0.09)
    for i, x in enumerate(xs):
        m.bone(f"ring{i}", (x, 0, 0.1))
    m.bone("head", (0.28, 0, 0.12), "ring0")
    m.bone("jaw.L", (0.4, 0.04, 0.08), "head")
    for i, (x, r) in enumerate(zip(xs, rs)):
        z = r * 0.92
        q = tube([(x + 0.09, 0, z * 0.95), (x + 0.06, 0, z), (x, 0, z), (x - 0.06, 0, z), (x - 0.095, 0, z * 0.95)], [(r * 0.72, r * 0.68), (r * 0.98, r * 0.9), (r * 1.08, r * 1.0), (r * 0.98, r * 0.9), (r * 0.7, r * 0.66)], 14, "b_grub", smooth=50)
        q.v[:, 2] = np.maximum(q.v[:, 2], 0)
        m.add(q.set(lift=-0.07 + 0.05 * (i % 2)), bone=f"ring{i}")
        t = r * 0.42
        m.add(hull([(x + 0.045, t, z + r * 0.93), (x - 0.045, t, z + r * 0.93), (x + 0.055, 0, z + r * 1.0), (x - 0.06, 0, z + r * 1.02), (x + 0.02, t * 0.7, z + r * 1.1), (x - 0.03, t * 0.7, z + r * 1.12), (x + 0.03, t, z + r * 0.7), (x - 0.03, t, z + r * 0.7)], bevel=0.01, both=True).team(), bone=f"ring{i}")
        for s in (1, -1):
            m.add(rock((x, r * 1.03 * s, z * 0.95), (0.018, 0.014, 0.018), i, "b_rust", 0, 7), bone=f"ring{i}")
            m.add(horn([(x + 0.01, r * 0.75 * s, 0.05), (x + 0.02, r * 1.05 * s, 0.03), (x + 0.03, r * 1.12 * s, 0.0)], 0.026, "b_tan", 5), bone=f"ring{i}")
    m.add(hull([(0.27, 0.085, 0.06), (0.27, 0.09, 0.16), (0.3, 0.04, 0.225), (0.4, 0.07, 0.16), (0.41, 0.06, 0.06), (0.44, 0.02, 0.13)], "b_rust", 0.014, both=True).set(lift=0.03), bone="head")
    m.add(both(eye((0.385, 0.066, 0.155), (0.03, 0.026), (0.8, 1, 0.6))), bone="head")
    m.add(both(horn([(0.41, 0.045, 0.08), (0.49, 0.06, 0.07), (0.53, 0.015, 0.05)], 0.026, n=6)), bone="jaw.L")
    m.add(horn([(-0.4, 0, 0.1), (-0.46, 0, 0.15), (-0.47, 0, 0.21)], 0.035, "b_rust", 6), bone="ring4")
    slim(m, 1.08)
    m.info["stride"] = 0.16

    def crawl(t, a):
        d = {f"ring{i}": dict(p=(a * 0.25 * wave(t, 1, 0.17 * i), 0, a * 0.3 * (1 + wave(t, 1, 0.17 * i + 0.25))), s=1 + 0.35 * a * wave(t, 1, 0.17 * i)) for i in range(5)}
        return d

    def idle(t):
        d = crawl(t, 0.09)
        d.update({"head": (0, 6 * wave(t, 1, 0.2), 16 * wave(t, 1, 0.4)), "jaw.L": (0, 0, 12 * max(0, wave(t, 3))), "jaw.R": (0, 0, -12 * max(0, wave(t, 3)))})
        return d

    def attack(t):
        k = curve(t, (0, 0), (0.3, 1), (1, 0))
        return {"ring0": dict(p=(0.05 * k, 0, 0.05 * k), r=(0, -16 * k, 0)), "jaw.L": (0, 0, 36 * k), "jaw.R": (0, 0, -36 * k)}

    def death(t):
        k = curve(t, (0, 0), (0.8, 1))
        return {**{f"ring{i}": dict(s=(1 + 0.1 * k, 1 + 0.2 * k, 1 - 0.65 * k), r=(0, 0, 10 * k * (i - 2))) for i in range(5)}, "head": (30 * k, 10 * k, 0)}
    m.clip("idle", 2.0, idle, True)
    m.clip("walk", 0.8, lambda t: {**crawl(t, 0.17), "head": (0, 0, 8 * wave(t))}, True)
    m.clip("attack", 0.5, attack, hit=0.15)
    m.clip("death", 0.7, death)
    m.build()


# An egg of rust leather with light in its cracks, set in straw between bone claws. The team's: the leaves of its cup. Stands still: it is also the bulb that spreads the ground.
def hive_egg():
    m = Model("hive_egg", "beasts")
    m.bone("egg", (0, 0, 0.05))
    m.bone("heart", (0, 0, 0.4), "egg")
    m.bone("cup", (0, 0, 0))
    r0 = lambda z: 0.29 * math.sin(math.pi * min(1, (z - 0.02) / 0.84) ** 0.8) ** 0.65 if 0.02 < z < 0.86 else 0
    zs = (0.03, 0.12, 0.24, 0.37, 0.5, 0.62, 0.73, 0.81, 0.86)
    egg = lathe([(z, r0(z)) for z in zs], 14, "b_rust", 50, "z").rough(0.008, 4)
    egg.paint = lambda p, n: ("b_rust", 0.04 + 0.08 * math.sin(p[2] * 13 + 3 * math.atan2(p[1], p[0])))
    m.add(egg, bone="egg")
    # Ribs over the skin and glowing cracks between them.
    for k in range(6):
        a0 = math.radians(60 * k + 10)
        path, crack = [], []
        for i in range(7):
            z = 0.1 + 0.12 * i
            a = a0 + 0.35 * math.sin(i * 0.9 + k)
            q = r0(z)
            path.append(((q + 0.006) * math.cos(a), (q + 0.006) * math.sin(a), z))
            b = a + 0.5 + 0.12 * (-1) ** i
            crack.append(((q - 0.004) * math.cos(b), (q - 0.004) * math.sin(b), z))
        m.add(tube(path, [0.028, 0.032, 0.03, 0.026, 0.022, 0.018, 0.01], 5, "mane", smooth=50).set(lift=0.05), bone="egg")
        m.add(tube(crack[1:6], [0.006, 0.02, 0.026, 0.018, 0.004], 5).glow("#fff0a0", "#ff9a1a", crack[3], 0.22), bone="heart")
    rnd = random.Random(5)
    for k in range(26):   # straw
        a = math.radians(360 / 26 * k + rnd.uniform(-6, 6))
        c, q = math.cos(a), math.sin(a)
        b = a + rnd.choice((-1, 1)) * rnd.uniform(0.35, 0.7)
        m.add(tube([(0.3 * c, 0.3 * q, 0.05 + rnd.uniform(0, 0.12)), (0.4 * math.cos((a + b) / 2), 0.4 * math.sin((a + b) / 2), 0.09 + rnd.uniform(0, 0.08)), (0.4 * math.cos(b), 0.4 * math.sin(b), 0.03 + rnd.uniform(0, 0.06))], [0.024, 0.026, 0.012], 5, ("b_tan", "b_honey", "b_wart")[k % 3]).set(lift=-0.05), bone="cup")
    m.add(lathe([(0, 0.44), (0.05, 0.42), (0.09, 0.33), (0.1, 0.0)], 14, "dirt", 25, "z").rough(0.008, 2, lambda p: p[2] > 0.01), bone="cup")
    for k in range(6):
        a = math.radians(60 * k + 40)
        c, q = math.cos(a), math.sin(a)
        m.add(tuft((0.24 * c, 0.24 * q, 0.07), (c * 0.75, q * 0.75, 0.8), 0.3, 0.24, "white", 60, (-c * 0.8, -q * 0.8, 0.75), 0.03, 0.55).team(), bone="cup")
        a += math.radians(30)
        c, q = math.cos(a), math.sin(a)
        m.add(horn([(0.36 * c, 0.36 * q, 0.0), (0.475 * c, 0.475 * q, 0.13), (0.46 * c, 0.46 * q, 0.28), (0.36 * c, 0.36 * q, 0.4)], 0.052, n=6), bone="cup")

    def idle(t):   # a heart beats in it
        b = max(0, wave(t, 2)) ** 2
        return {"egg": dict(s=(1 + 0.02 * b, 1 + 0.02 * b, 1 - 0.012 * b), r=(1.5 * wave(t), 1.5 * wave(t, 1, 0.25), 0)), "heart": dict(s=(1 + 0.025 * b, 1 + 0.025 * b, 1))}

    def hatch(t):
        k = curve(t, (0, 0), (0.6, 1))
        o = curve(t, (0.6, 0), (0.8, 1))
        return {"egg": dict(s=(1 + 0.1 * k + 0.25 * o, 1 + 0.1 * k + 0.25 * o, 1 + 0.05 * k - 0.88 * o), r=(7 * wave(t, 6) * k * (1 - o), 5 * wave(t, 5) * k * (1 - o), 0)), "heart": dict(s=1 - 0.6 * o), "cup": dict(s=(1 + 0.05 * o, 1 + 0.05 * o, 1 - 0.3 * o))}

    def death(t):
        k = curve(t, (0, 0), (0.5, 1), (1, 1))
        return {"egg": dict(s=(1 + 0.4 * k, 1 + 0.4 * k, 1 - 0.85 * k)), "heart": dict(s=1 - 0.9 * k), "cup": dict(s=(1 + 0.05 * k, 1 + 0.05 * k, 1 - 0.55 * k))}
    m.clip("idle", 2.4, idle, True)
    m.clip("hatch", 1.0, hatch)
    m.clip("death", 0.6, death)
    m.build()


# THE HERO. A lion as heavy as a rhino: a mane like a fire, a crown of golden horns, sabre teeth, a saddle of steel, golden spines, a hand of flame at the end of his tail. The team's: the long locks of the mane and the cloth under the saddle.
def pack_alpha():
    m = Model("pack_alpha", "beasts")
    m.bone("body", (-0.35, 0, 1.0))
    m.bone("chest", (0.3, 0, 1.08), "body")
    m.bone("neck", (0.62, 0, 1.25), "chest")
    m.bone("head", (0.9, 0, 1.42), "neck")
    m.bone("jaw", (1.06, 0, 1.22), "head")
    m.bone("tail", (-1.05, 0, 1.02), "body")
    m.bone("tail2", (-1.46, 0, 1.28), "tail")
    m.bone("flame", (-1.5, 0, 1.82), "tail2")
    m.bone("legF.L", (0.42, 0.34, 0.95), "chest")
    m.bone("shinF.L", (0.36, 0.44, 0.48), "legF.L")
    m.bone("legB.L", (-0.78, 0.32, 0.92), "body")
    m.bone("shinB.L", (-0.94, 0.4, 0.5), "legB.L")
    m.bone("tip", (1.62, 0, 1.3), "head")
    g = "hide_gold"
    skin = fuse([
        tube([(0.7, 0, 1.14), (0.42, 0, 1.08), (0.1, 0, 1.03)], [(0.36, 0.38), (0.46, 0.47), (0.4, 0.38)], 13, g).on("chest"),
        tube([(0.15, 0, 1.03), (-0.3, 0, 1.0), (-0.72, 0, 1.0), (-1.06, 0, 0.98)], [(0.4, 0.38), (0.33, 0.31), (0.38, 0.36), (0.18, 0.2)], 13, g).on("body"),
        tube([(0.5, 0, 1.2), (0.78, 0, 1.36), (1.0, 0, 1.44)], [(0.34, 0.34), (0.3, 0.3), (0.22, 0.22)], 10, g).on("neck"),
        *both(tube([(0.42, 0.28, 1.12), (0.44, 0.42, 0.82), (0.36, 0.45, 0.46)], [(0.21, 0.28), (0.17, 0.22), 0.13], 9, g).on("legF.L"),
              tube([(0.36, 0.45, 0.52), (0.4, 0.46, 0.26), (0.43, 0.46, 0.1)], [0.135, 0.115, 0.13], 9, g).on("shinF.L"),
              tube([(0.36, 0.46, 0.1), (0.5, 0.465, 0.12), (0.62, 0.465, 0.09)], [(0.13, 0.1), (0.18, 0.125), (0.16, 0.09)], 9, g).on("shinF.L"),
              tube([(-0.72, 0.24, 1.04), (-0.68, 0.4, 0.76), (-0.92, 0.41, 0.5)], [(0.24, 0.32), (0.2, 0.25), 0.12], 9, g).on("legB.L"),
              tube([(-0.94, 0.41, 0.54), (-0.86, 0.42, 0.28), (-0.8, 0.42, 0.1)], [0.12, 0.1, 0.115], 9, g).on("shinB.L"),
              tube([(-0.86, 0.42, 0.1), (-0.72, 0.425, 0.11), (-0.6, 0.425, 0.08)], [(0.12, 0.1), (0.16, 0.115), (0.145, 0.08)], 9, g).on("shinB.L"))], 0.05, 1100, 3)
    skin.paint = lambda p, n: (g, (-0.13 if n.z < -0.2 or p[2] < 0.35 else -0.02) + (0.05 if n.z > 0.6 else 0))
    m.add(skin)
    m.add(both(*claws(0.68, 0.465, 0.17, "shinF.L"), *claws(-0.54, 0.425, 0.15, "shinB.L")))
    for s in (1, -1):   # guards on the legs
        m.add(hull([(0.52, 0.4 * s, 0.5), (0.52, 0.5 * s, 0.5), (0.36, 0.58 * s, 0.5), (0.26, 0.56 * s, 0.46), (0.55, 0.42 * s, 0.24), (0.55, 0.52 * s, 0.24), (0.4, 0.6 * s, 0.24), (0.5, 0.44 * s, 0.6), (0.38, 0.56 * s, 0.62)], "mech_dark", 0.018).set(lift=0.08), bone="shinF.L")
        m.add(hull([(0.545, 0.41 * s, 0.32), (0.56, 0.5 * s, 0.32), (0.4, 0.61 * s, 0.32), (0.545, 0.41 * s, 0.38), (0.55, 0.5 * s, 0.38), (0.39, 0.605 * s, 0.38)], "gold", 0.008), bone="shinF.L")
    # Saddle: cloth in the team's colour, steel over it, gold at its rim.
    for i, x in enumerate((-0.05, -0.3, -0.55)):
        m.add(both(tuft((x, 0.26, 1.31), (-0.06, 0.8, -0.75), 0.62, 0.36, "white", 30, (0, 0.8, 0.7), 0.045, 0.4).team()), bone="body")
    for i, (x, z) in enumerate(((0.02, 1.385), (-0.24, 1.33), (-0.5, 1.33))):
        mid = hull([(0.17, 0.2, 0.0), (0.19, 0.0, 0.05), (-0.18, 0.22, 0.02), (-0.2, 0.0, 0.08), (0.12, 0.15, 0.08), (-0.14, 0.16, 0.11), (0.12, 0, 0.12), (-0.15, 0, 0.16), (0.15, 0.2, -0.1), (-0.15, 0.22, -0.1)], "mech_dark", 0.02, both=True).rot("y", (4, 0, -4)[i])
        side = hull([(0.16, 0.0, 0.0), (-0.17, 0.0, 0.02), (0.14, 0.24, -0.16), (-0.18, 0.26, -0.15), (0.12, 0.03, 0.07), (-0.13, 0.03, 0.09), (0.1, 0.22, -0.07), (-0.13, 0.24, -0.05), (0.13, 0.22, -0.22), (-0.15, 0.24, -0.22)], "mech", 0.02)
        rim = hull([(0.15, 0.22, -0.17), (-0.19, 0.24, -0.16), (0.15, 0.27, -0.24), (-0.19, 0.29, -0.23), (0.13, 0.27, -0.13), (-0.17, 0.29, -0.12)], "gold", 0.012)
        m.add(mid.move(x, 0, z).set(lift=0.1), bone="body")
        m.add(both(side.move(x, 0.2, z), rim.move(x, 0.19, z)), bone="body")
        m.add(both(rock((x, 0.36, z + 0.0), (0.035, 0.035, 0.035), i, "gold", 0, 9)), bone="body")
        # Golden spines on the saddle, two and two.
        h = (0.44, 0.56, 0.48)[i]
        m.add(both(tube([(x, 0.13, z + 0.08), (x - 0.05, 0.17, z + h * 0.5), (x - 0.16, 0.21, z + h * 0.85), (x - 0.3, 0.23, z + h * 1.1)], [0.085, 0.07, 0.042, 0], 6, "gold", smooth=45).set(lift=-0.14)), bone="body")
        m.add(both(lathe([(0, 0.105), (0.05, 0.1), (0.07, 0.08)], 8, "mech_dark", 30, "z").move(x, 0.13, z + 0.06)), bone="body")
    for x, z, h in ((-0.78, 1.33, 0.26), (-0.95, 1.22, 0.2)):
        m.add(horn([(x, 0, z - 0.04), (x - 0.05, 0, z + h * 0.6), (x - 0.16, 0, z + h)], 0.065, "gold", 6).set(lift=-0.1), bone="body")
    # Mane: rings of locks, red near the face, the team's long ones over them and down the shoulders.
    rnd = random.Random(21)
    C = Vector((0.86, 0, 1.4))
    ax = Vector((0.88, 0, 0.36)).normalized()   # the way the neck goes
    up = Vector((-ax.z, 0, ax.x))
    for row, (off, r, l, w, n, flare, look, bone) in enumerate((
            (0.2, 0.27, 0.36, 0.22, 11, 1.25, "mane", "head"),
            (0.06, 0.33, 0.52, 0.27, 13, 0.75, "team", "neck"),
            (-0.1, 0.37, 0.52, 0.29, 11, 0.6, "mane", "neck"),
            (-0.28, 0.4, 0.62, 0.32, 12, 0.42, "team", "neck"),
            (-0.44, 0.4, 0.56, 0.36, 7, 0.28, "mane", "chest"))):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (row % 2)) / n
            if row == 4 and math.cos(a) < -0.2:
                continue
            d = Vector((0, math.sin(a), 0)) + up * math.cos(a)
            low = max(0.0, -math.cos(a))
            at = C + ax * off + Vector((d.x * r, d.y * r * 1.02, d.z * r))
            ln = l * rnd.uniform(0.85, 1.18) * (1 + 0.15 * low)
            t = tuft(at, -ax * (1.0 - 0.45 * low) + d * flare + Vector((0, 0, -0.35 * low)), ln, w * rnd.uniform(0.9, 1.1), "mane" if look == "mane" else "white", 34, d + ax * 0.2, 0.05, 0.62)
            if look == "team":
                t.team()
            else:
                t.lift = rnd.uniform(-0.16, 0.02) + (0.0 if row == 0 else -0.08)
            m.add(t, bone=bone)
    # Beard.
    for y, l in ((0.0, 0.42), (0.1, 0.36), (0.19, 0.3)):
        q = tuft((1.06 - y * 0.6, y, 1.12), (-0.25, y * 0.8, -1), l, 0.2, "mane", 20, (1, y, 0.1), 0.045).set(lift=-0.06)
        m.add(both(q) if y else q, bone="head")
    # Head.
    m.add(hull([(0.92, 0.22, 1.28), (0.9, 0.24, 1.52), (0.96, 0.13, 1.7), (1.16, 0.2, 1.56), (1.2, 0.09, 1.65), (1.2, 0.23, 1.36), (1.26, 0.14, 1.27), (1.24, 0.13, 1.54), (1.0, 0.0, 1.74)], g, 0.024, both=True).set(lift=0.03), bone="head")
    m.add(hull([(1.18, 0.15, 1.27), (1.18, 0.16, 1.45), (1.2, 0.08, 1.57), (1.5, 0.12, 1.3), (1.49, 0.11, 1.42), (1.54, 0.05, 1.44), (1.55, 0.06, 1.3), (1.46, 0.05, 1.5)], g, 0.022, both=True).set(lift=0.14), bone="head")
    m.add(hull([(1.5, 0.07, 1.43), (1.5, 0.06, 1.5), (1.59, 0.05, 1.42), (1.57, 0.04, 1.48), (1.57, 0.02, 1.38)], "ink", 0.006, both=True).set(lift=0.1), bone="head")
    m.add(both(hull([(1.4, 0.05, 1.42), (1.4, 0.17, 1.34), (1.56, 0.03, 1.38), (1.55, 0.12, 1.3), (1.38, 0.14, 1.26), (1.53, 0.05, 1.27), (1.5, 0.14, 1.27)], "b_tan", 0.018).set(lift=0.16)), bone="head")   # lips
    m.add(both(hull([(1.08, 0.06, 1.68), (1.08, 0.22, 1.6), (1.32, 0.05, 1.56), (1.28, 0.18, 1.5), (1.1, 0.14, 1.74), (1.26, 0.11, 1.61)], g, 0.014).set(lift=-0.14)), bone="head")   # brow
    m.add(both(eye((1.245, 0.165, 1.5), (0.075, 0.052), (1, 0.75, 0.45), "#fffbd0", "#ff8a10")), bone="head")
    m.add(both(hull([(1.0, 0.2, 1.28), (1.0, 0.27, 1.44), (1.2, 0.24, 1.28), (1.18, 0.25, 1.4), (1.1, 0.28, 1.33), (0.92, 0.3, 1.34)], g, 0.018).set(lift=0.06)), bone="head")   # cheeks
    for s in (1, -1):
        m.add(hull([(0.96, 0.17 * s, 1.66), (1.02, 0.25 * s, 1.58), (0.9, 0.25 * s, 1.58), (0.9, 0.36 * s, 1.77), (0.99, 0.3 * s, 1.72)], g, 0.014).set(lift=0.05), bone="head")
    # Teeth: two sabres above, two tusks below, small ones between.
    m.add(both(tube([(1.47, 0.105, 1.32), (1.52, 0.125, 1.2), (1.51, 0.13, 1.06), (1.46, 0.13, 0.94)], [0.042, 0.044, 0.03, 0], 7, "bone", smooth=45)), bone="head")
    m.add(both(*[horn([(1.555 - 0.02 * i, 0.03 + 0.03 * i, 1.29), (1.57 - 0.02 * i, 0.03 + 0.03 * i, 1.24), (1.56 - 0.02 * i, 0.03 + 0.03 * i, 1.19)], 0.018, n=4) for i in range(2)]), bone="head")
    m.add(hull([(1.0, 0.18, 1.26), (1.02, 0.15, 1.12), (1.46, 0.09, 1.24), (1.44, 0.08, 1.13), (1.5, 0.03, 1.22), (1.46, 0.03, 1.12), (1.2, 0.16, 1.25)], "b_tan", 0.02, both=True).set(lift=0.0), bone="jaw")
    m.add(hull([(1.06, 0.13, 1.265), (1.42, 0.07, 1.255), (1.1, 0.0, 1.285), (1.42, 0.0, 1.27), (1.2, 0.08, 1.2)], "b_flesh", 0, both=True).set(lift=-0.1), bone="jaw")
    m.add(both(horn([(1.42, 0.075, 1.22), (1.47, 0.1, 1.31), (1.45, 0.1, 1.4)], 0.032, n=6)), bone="jaw")
    # The crown: golden horns from the brow back, the middle one tallest.
    for i in range(7):
        a = (i - 3) * 0.42
        c, q = math.cos(a), math.sin(a)
        l = 0.56 - 0.05 * abs(i - 3)
        p = Vector((1.1 - 0.12 * (1 - c), 0.2 * q, 1.66 + 0.05 * c))
        m.add(tube([p, p + Vector((-0.02, 0.1 * q, l * 0.42)), p + Vector((-0.14, 0.24 * q, l * 0.78)), p + Vector((-0.32, 0.34 * q, l * 0.98))], [0.07, 0.064, 0.042, 0], 5, "gold", smooth=45).set(lift=-0.08), bone="head")
    m.add(tube([(1.02, 0.25, 1.62), (1.13, 0.17, 1.685), (1.17, 0.0, 1.71), (1.13, -0.17, 1.685), (1.02, -0.25, 1.62)], [(0.035, 0.05), (0.04, 0.055), (0.045, 0.065), (0.04, 0.055), (0.035, 0.05)], 7, "gold", smooth=35).bevel(0.008).set(lift=-0.16), bone="head")
    m.add(rock((1.2, 0, 1.7), (0.04, 0.06, 0.06), 3, "b_flesh", 0, 10).glow("#ffd0a0", "#e8240c", (1.24, 0, 1.73), 0.09), bone="head")
    # Tail, and the hand of flame.
    m.add(tube([(-1.0, 0, 1.0), (-1.2, 0, 1.06), (-1.36, 0, 1.16), (-1.48, 0, 1.32)], [0.12, 0.09, 0.075, 0.066], 8, g), bone="tail")
    m.add(tube([(-1.45, 0, 1.27), (-1.54, 0, 1.46), (-1.54, 0, 1.66), (-1.5, 0, 1.82)], [0.068, 0.062, 0.058, 0.062], 8, g), bone="tail2")
    m.add(lathe([(-0.05, 0.075), (0.0, 0.1), (0.05, 0.085)], 8, "gold", 30, "z").move(-1.5, 0, 1.8), bone="tail2")
    for k, (dx, dy, h, w) in enumerate(((0.0, 0.0, 0.56, 0.12), (0.16, 0.12, 0.42, 0.09), (0.13, -0.14, 0.44, 0.09), (-0.17, 0.1, 0.4, 0.09), (-0.14, -0.13, 0.36, 0.08))):
        b = Vector((-1.5, 0, 1.84))
        path = [b, b + Vector((dx * 0.7, dy * 0.8, h * 0.35)), b + Vector((dx * 1.35, dy * 1.4, h * 0.7)), b + Vector((dx * 1.1 - 0.06, dy * 1.1, h))]
        m.add(tube(path, [w * 0.8, w, w * 0.62, 0], 7, smooth=60).glow("#ffc23a", "#d8300a", b + Vector((dx * 0.3, dy * 0.3, 0.0)), h * 1.05), bone="flame")
    m.add(ell((-1.5, 0, 1.93), (0.135, 0.135, 0.13), n=9, rings=7, smooth=70).glow("#fffbd8", "#ffd050", (-1.5, 0, 2.0), 0.18), bone="flame")
    # Broader than drawn above, and a head to be known by.
    P = Vector((0.92, 0, 1.4))

    def grow(q, head):
        x, y, z = q
        return (P.x + (x - P.x) * 1.16, y * 1.36, P.z + (z - P.z) * 1.18) if head else (x, y * 1.18, z)

    def shrink(q, head):
        x, y, z = q
        return (P.x + (x - P.x) / 1.16, y / 1.36, P.z + (z - P.z) / 1.18) if head else (x, y / 1.18, z)
    for q in m.parts:
        h = q.bone in ("head", "jaw")
        q.warp(lambda *v, h=h: grow(v, h))
        if q.flat_glow:
            q.flat_glow = lambda v, f=q.flat_glow, h=h: f(shrink(v, h))
    m.bones = {n: (tuple(grow(at, n in ("head", "jaw", "tip"))), up) for n, (at, up) in m.bones.items()}
    drawn = skin.bone
    skin.bone = lambda q: drawn(shrink(q, False))
    m.info["stride"] = 2.3

    def fire(t):
        return {"flame": dict(r=(7 * wave(t, 3), 8 * wave(t, 2, 0.3), 0), s=(1, 1, 1 + 0.12 * wave(t, 4)))}

    def idle(t):
        b = wave(t)
        return {**fire(t), "body": dict(p=(0, 0, 0.012 * b)), "chest": (0, 1.4 * b, 0), "neck": (0, 2.5 * wave(t, 1, 0.1), 0), "head": (0, -2 * wave(t, 1, 0.1), 9 * wave(t, 1, 0.35)), "jaw": (0, 8 + 6 * wave(t, 1, -0.1), 0), "tail": (0, 4 * b, 14 * wave(t, 1, 0.2)), "tail2": (0, 0, 16 * wave(t, 1, 0.05))}

    def walk(t):   # a heavy gallop
        d = legs4(t, 34, 58, (0.0, 0.14, 0.5, 0.64), 0.48)
        a, b = wave(t, 1, 0.1), wave(t, 1, 0.3)
        d.update({**fire(t), "body": dict(p=(0, 0, 0.075 * a), r=(0, -5 * b, 0)), "chest": (0, 8 * b, 0), "neck": (0, 8 - 6 * b, 0), "head": (0, -4 + 4 * b, 0), "jaw": (0, 16, 0), "tail": (0, 8 * a, 6 * wave(t)), "tail2": (0, 14 * wave(t, 1, -0.1), 0)})
        return d

    def attack(t):   # rears, falls on it with a paw and the teeth
        k = curve(t, (0, 0), (0.22, -1), (0.4, 1), (0.58, 0.85), (1, 0))
        up, dn = max(0, -k), max(0, k)
        o = curve(t, (0, 0), (0.24, 1), (0.36, 1), (0.44, 0.1), (1, 0))
        return {**fire(t), "body": dict(p=(-0.08 * up + 0.3 * dn, 0, 0.12 * up - 0.02 * dn), r=(0, -16 * up + 5 * dn, 0)), "chest": (0, -10 * up + 8 * dn, 8 * dn), "neck": (0, -8 * up + 8 * dn, 0), "head": (0, -10 * up + 6 * dn, 12 * dn), "jaw": (0, 40 * o, 0),
                "legF.L": (0, -58 * up - 34 * dn, 0), "shinF.L": (0, 50 * up + 4 * dn, 0), "legF.R": (0, -20 * up - 14 * dn, 0), "shinF.R": (0, 40 * up, 0), "legB.L": (0, 14 * up + 18 * dn, 0), "legB.R": (0, 14 * up + 26 * dn, 0), "tail": (0, 20 * up - 16 * dn, 0), "tail2": (0, 24 * up - 10 * dn, 0)}

    def death(t):   # one last roar, then over on his side; the flame goes out
        r = curve(t, (0, 0), (0.18, 1), (0.36, 0.8), (0.55, 0))
        k = curve(t, (0.3, 0), (0.7, 1), (0.8, 0.95), (0.9, 1))
        out = curve(t, (0.5, 0), (1, 1))
        return {"root": dict(r=(84 * k, 0, -8 * k), p=(0, -0.2 * k, 0.4 * k)), "body": dict(r=(0, -8 * r, 0)), "neck": (0, -18 * r + 14 * k, 0), "head": (0, -14 * r + 12 * k, -12 * k), "jaw": (0, 36 * r + 18 * k, 0), "legF.L": (0, -26 * k, 0), "shinF.L": (0, 30 * k, 0), "legF.R": (0, -46 * k, 0), "shinF.R": (0, 40 * k, 0),
                "legB.L": (0, 22 * k, 0), "legB.R": (0, 38 * k, 0), "tail": (0, -20 * k, 20 * k), "tail2": (0, -60 * k, 0), "flame": dict(s=1 + 0.3 * r - 0.95 * out)}
    m.clip("idle", 3.0, idle, True)
    m.clip("walk", 0.58, walk, True)
    m.clip("attack", 0.75, attack, hit=0.3)
    m.clip("death", 1.6, death)
    m.build()


UNITS = (ore_beetle, puffer, snapper, toad, croc, nurse, sporecap, nest, locust, blowfly, bat, blightwing, moth, mosquito, gazer,
         mothling, changeling, sporeling, maggot, hive_egg, pack_alpha)
