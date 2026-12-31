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
    m.add(ell((-0.12, 0, 0.27), (0.33, 0.24, 0.15), "chitin"), bone="body")
    # Two wing cases, a dark seam between, ember pits along the sides.
    case = shell((-0.16, 0.012, 0.25), (0.34, 0.29, 0.3), "rust", (4, 176), (-8, 82), (5, 3), 0.016)
    m.add(both(case), bone="back")
    for x, h in ((-0.06, 0.545), (-0.2, 0.545), (-0.34, 0.47)):   # ribs over the cases
        rib = tube([(x, 0.05, h), (x - 0.01, 0.16, h - 0.05), (x - 0.02, 0.24, h - 0.16)], [0.014, 0.026, 0.014], 5, "rust")
        m.add(both(rib.set(lift=0.16)), bone="back")
    for x, y, z, s in ((-0.02, 0.255, 0.36, 0.034), (-0.18, 0.272, 0.36, 0.04), (-0.33, 0.225, 0.35, 0.034)):
        m.add(both(rock((x, y, z), (s, s * 0.7, s), 5, "rust", 0, 9).glow("#fff0a0", "#ff8a1e", (x, y + 0.02, z), s)), bone="back")
    # Collar.
    m.add(hull([(0.2, 0.11, 0.42), (0.2, 0.2, 0.3), (0.17, 0.23, 0.22), (0.02, 0.15, 0.545), (0.0, 0.27, 0.38), (0.0, 0.29, 0.24), (0.21, 0.0, 0.46), (0.0, 0.0, 0.58)], bevel=0.018, both=True).team(), bone="body")
    m.add(both(horn([(0.04, 0.2, 0.47), (0.05, 0.27, 0.53), (0.12, 0.3, 0.57)], 0.03, n=5)), bone="body")
    # The shovel.
    m.add(hull([(0.16, 0.14, 0.2), (0.17, 0.15, 0.36), (0.2, 0.06, 0.45), (0.33, 0.15, 0.34), (0.32, 0.17, 0.18), (0.36, 0.06, 0.4)], "chitin", 0.016, both=True).set(lift=0.12), bone="head")
    m.add(hull([(0.32, 0.18, 0.13), (0.31, 0.17, 0.35), (0.34, 0.07, 0.42), (0.48, 0.2, 0.1), (0.47, 0.17, 0.22), (0.5, 0.07, 0.27), (0.53, 0.09, 0.09)], "mech", 0.018, both=True).set(lift=0.12), bone="head")
    m.add(both(hull([(0.46, 0.2, 0.1), (0.46, 0.12, 0.1), (0.5, 0.16, 0.14), (0.61, 0.17, 0.05), (0.6, 0.12, 0.05)], "mech_pale", 0.01)), bone="head")
    m.add(hull([(0.48, 0.05, 0.12), (0.5, 0.0, 0.17), (0.65, 0.03, 0.06), (0.62, 0.0, 0.05)], "mech_pale", 0.01, both=True), bone="head")
    m.add(both(eye((0.27, 0.165, 0.33), (0.055, 0.045), (0.35, 1, 0.6))), bone="head")
    m.add(both(horn([(0.3, 0.12, 0.15), (0.42, 0.24, 0.12), (0.56, 0.24, 0.08), (0.64, 0.17, 0.05)], 0.034, "bone", 6)), bone="jaw.L")
    for i, (x, fx) in enumerate(((0.12, 0.2), (-0.06, -0.05), (-0.24, -0.33))):
        y = 0.35 if i != 1 else 0.38
        m.add(both(*limb(f"leg{i}.L", [(x, 0.15, 0.22), ((x + fx) / 2, y - 0.05, 0.25), (fx, y, 0.0)], [0.045, 0.04, 0], "chitin", "bone")))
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
    ball = ell(tuple(c), R, "flesh", 14, 10, smooth=60)
    ball.paint = lambda p, n: ("flesh", (0.07 if math.sin(p[0] * 21) * math.sin(p[1] * 19 + 1) * math.cos(p[2] * 17) > 0.2 else -0.06) + 0.08 * n.z)
    m.add(ball, bone="body")

    def on(a, e, k=1.0):
        a, e = math.radians(a), math.radians(e)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        return c + Vector((d.x * R[0], d.y * R[1], d.z * R[2])) * k, d
    # Blisters: a white core in amber, a swollen rim of skin.
    for a, e, s in ((62, 52, 0.15), (-58, 50, 0.15), (178, 62, 0.15), (118, 22, 0.12), (-122, 24, 0.12), (58, 8, 0.1), (-60, 6, 0.1), (180, 14, 0.11)):
        p, d = on(a, e, 0.93)
        rim = lathe([(-0.02, s * 1.1), (0.035, s * 1.12), (0.05, s * 0.9), (0.0, s * 0.8)], 9, "flesh", 30).aim(d).move(*p)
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
    m.add(hull([(0.2, 0.15, 0.24), (0.22, 0.13, 0.42), (0.36, 0.12, 0.42), (0.34, 0.16, 0.26), (0.46, 0.1, 0.33), (0.47, 0.09, 0.23), (0.4, 0.05, 0.45)], "flesh", 0.018, both=True).set(lift=0.03), bone="head")
    m.add(both(hull([(0.38, 0.03, 0.45), (0.5, 0.04, 0.38), (0.36, 0.17, 0.46), (0.45, 0.15, 0.38), (0.36, 0.1, 0.5)], "flesh", 0.01).set(lift=-0.18)), bone="head")
    m.add(both(eye((0.46, 0.09, 0.345), (0.05, 0.038), (1, 0.45, 0.4))), bone="head")
    m.add(hull([(0.28, 0.13, 0.24), (0.3, 0.12, 0.12), (0.49, 0.1, 0.22), (0.48, 0.08, 0.14)], "flesh", 0.014, both=True).set(lift=-0.05), bone="jaw")
    m.add(both(horn([(0.47, 0.085, 0.19), (0.52, 0.1, 0.24), (0.51, 0.1, 0.33)], 0.027, n=5), horn([(0.48, 0.03, 0.2), (0.51, 0.03, 0.24), (0.5, 0.03, 0.28)], 0.018, n=4)), bone="jaw")
    for n, x in (("F", 0.17), ("B", -0.22)):
        m.add(both(tube([(x, 0.17, 0.24), (x + 0.01, 0.23, 0.12), (x + 0.03, 0.24, 0.02)], [0.09, 0.08, 0.085], 8, "flesh").set(lift=-0.05).on(f"leg{n}.L"), *claws(x + 0.06, 0.24, 0.07, f"leg{n}.L")))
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
    g = "slate"
    m.add(ell((-0.06, 0, 0.26), (0.56, 0.42, 0.13), "tan", 12, 6).set(lift=-0.1), bone="body")
    # The rim, block by block.
    for k in range(14):
        a = math.radians(360 / 14 * (k + 0.5))
        c, q = math.cos(a), math.sin(a)
        m.add(hull([(x, y, z) for x, w, z in ((-0.07, 0.115, -0.04), (0.06, 0.135, -0.075), (-0.06, 0.11, 0.09), (0.045, 0.125, 0.04)) for y in (-w, w)], "honey", 0.014)
              .rot("z", math.degrees(math.atan2(q * 0.62, c * 0.47))).move(-0.06 + 0.6 * c, 0.46 * q, 0.34).set(lift=-0.12 + 0.05 * (k % 2)), bone="body")
    # Plates of the dome: eight round five on the ridge.
    rnd = random.Random(4)
    for k in range(10):
        a = 18 + 36 * k
        m.add(shell((-0.06, 0, 0.36), (0.57, 0.44, 0.4), "honey", (a - 16.5, a + 16.5), (4, 46), (2, 2), 0.02).set(lift=rnd.uniform(-0.06, 0.06)), bone="body")
        if k % 2 == 0 or k in (3, 7):
            c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
            p = Vector((-0.06 + 0.46 * c, 0.36 * q, 0.56))
            m.add(horn([p, p + Vector((c * 0.1 - 0.02, q * 0.1, 0.1)), p + Vector((c * 0.14 - 0.1, q * 0.15, 0.22))], 0.06, n=6), bone="body")
    m.add(shell((-0.06, 0, 0.36), (0.52, 0.4, 0.36), "honey", (0, 360), (40, 90), (10, 2), 0).set(lift=-0.35), bone="body")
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
    g = "wart"
    skin = fuse([
        tube([(0.26, 0, 0.42), (0.05, 0, 0.45), (-0.25, 0, 0.44), (-0.5, 0, 0.36), (-0.66, 0, 0.26)], [(0.36, 0.24), (0.43, 0.32), (0.42, 0.33), (0.3, 0.24), (0.12, 0.1)], 14, g).on("body"),
        tube([(0.1, 0, 0.48), (0.35, 0, 0.5), (0.56, 0, 0.44)], [(0.38, 0.24), (0.37, 0.2), (0.24, 0.1)], 14, g).on("head"),
        *both(tube([(0.18, 0.3, 0.38), (0.26, 0.46, 0.24), (0.32, 0.46, 0.06)], [(0.13, 0.15), 0.1, 0.09], 8, g).on("legF.L"),
              tube([(-0.38, 0.28, 0.32), (-0.24, 0.46, 0.38), (-0.06, 0.54, 0.34)], [(0.18, 0.2), (0.16, 0.18), 0.12], 9, g).on("legB.L"),
              tube([(-0.04, 0.54, 0.34), (-0.2, 0.55, 0.18), (-0.26, 0.55, 0.08)], [0.12, 0.1, 0.08], 8, g).on("shinB.L"), tube([(-0.3, 0.55, 0.07), (-0.12, 0.56, 0.075), (0.0, 0.56, 0.055)], [(0.08, 0.06), (0.1, 0.07), (0.12, 0.05)], 8, g).on("shinB.L"))], 0.034, 1250, 3)
    skin.paint = lambda p, n: ("tan" if n.z < -0.15 and p[0] > 0.1 else g, (0.08 if math.sin(p[0] * 27 + 1) * math.sin(p[1] * 25) > 0.45 else -0.05))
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
    g = "rust"
    skin = fuse([
        tube([(0.5, 0, 0.42), (0.25, 0, 0.46), (-0.15, 0, 0.46), (-0.5, 0, 0.4), (-0.78, 0, 0.32)], [(0.2, 0.17), (0.31, 0.25), (0.33, 0.26), (0.27, 0.21), (0.16, 0.14)], 12, g).on("body"),
        tube([(-0.66, 0, 0.34), (-0.9, 0, 0.25), (-1.1, 0, 0.17)], [(0.18, 0.16), (0.12, 0.12), (0.085, 0.09)], 9, g).on("tail"),
        tube([(-1.04, 0, 0.19), (-1.22, 0, 0.13), (-1.36, 0, 0.13)], [(0.09, 0.09), (0.06, 0.07), (0.02, 0.03)], 8, g).on("tail2"),
        *both(tube([(0.1, 0.22, 0.4), (0.12, 0.46, 0.3), (0.16, 0.52, 0.05)], [(0.15, 0.16), 0.11, 0.085], 8, g).on("legF.L"),
              tube([(-0.48, 0.2, 0.38), (-0.44, 0.46, 0.3), (-0.5, 0.52, 0.05)], [(0.18, 0.18), 0.13, 0.09], 8, g).on("legB.L"))], 0.036, 1100, 3)
    skin.paint = lambda p, n: ("tan" if n.z < -0.4 else g, 0.1 * (1 if math.sin(p[0] * 40) * math.sin(p[1] * 30 + p[2] * 34) > 0 else -0.6))
    m.add(skin)
    m.add(both(*claws(0.21, 0.52, 0.13, "legF.L"), *claws(-0.45, 0.52, 0.13, "legB.L")))
    # Plates, lapped to the rear, each side of the ridge.
    for i, (x, w, z, l) in enumerate(((0.32, 0.3, 0.62, 0.17), (0.07, 0.35, 0.68, 0.18), (-0.2, 0.36, 0.68, 0.18), (-0.46, 0.31, 0.6, 0.17), (-0.7, 0.21, 0.47, 0.14))):
        m.add(both(hull([(x + l, 0.05, z + 0.01), (x - l, 0.05, z + 0.07), (x + l * 0.9, w * 0.62, z - 0.05), (x - l * 1.15, w * 0.68, z - 0.01), (x + l * 0.7, w, z - 0.22), (x - l, w * 1.08, z - 0.2), (x + l, 0.05, z - 0.07), (x - l, 0.05, z - 0.04), (x + l * 0.5, w * 0.97, z - 0.28), (x - l * 0.8, w, z - 0.27)], "slate", 0.02).set(lift=0.04 * (i % 2) - 0.02)), bone="body")
        s = (0.1, 0.115, 0.115, 0.1, 0.08)[i]
        m.add(hull([(x + l * 0.95, s * 0.6, z + 0.03), (x - l * 0.95, s, z + 0.08), (x + l, 0, z + 0.04), (x - l * 1.25, 0, z + 0.12), (x + l * 0.5, 0, z + 0.12), (x - l * 0.8, 0, z + 0.19), (x + l * 0.8, s * 0.6, z - 0.04), (x - l * 0.9, s, z - 0.02)], bevel=0.016, both=True).team(), bone="body")
    for x, y, h, z in ((0.14, 0.17, 0.42, 0.66), (-0.13, 0.19, 0.58, 0.7), (-0.4, 0.17, 0.5, 0.63), (-0.63, 0.12, 0.34, 0.52)):
        m.add(both(horn([(x, y, z - 0.05), (x - 0.03, y + 0.05, z + h * 0.45), (x - 0.13, y + 0.09, z + h * 0.8), (x - 0.26, y + 0.1, z + h)], 0.056, n=6)), bone="spines")
    for x, z in ((-0.88, 0.37), (-1.04, 0.29), (-1.18, 0.22)):
        m.add(horn([(x + 0.03, 0, z - 0.04), (x - 0.02, 0, z + 0.07), (x - 0.1, 0, z + 0.13)], 0.05, n=5), bone="tail" if x > -1 else "tail2")
    # Head: long, flat, plated on top, teeth outside.
    m.add(hull([(0.46, 0.19, 0.4), (0.46, 0.18, 0.52), (0.5, 0.09, 0.6), (0.7, 0.16, 0.5), (0.72, 0.17, 0.4), (0.7, 0.08, 0.56), (1.06, 0.1, 0.42), (1.05, 0.085, 0.48), (1.12, 0.05, 0.41), (1.1, 0.04, 0.48)], g, 0.018, both=True).set(lift=0.05), bone="head")
    m.add(hull([(0.42, 0.13, 0.56), (0.44, 0.0, 0.66), (0.72, 0.12, 0.55), (0.78, 0.0, 0.58), (0.68, 0.0, 0.64), (0.62, 0.17, 0.53), (0.42, 0.19, 0.5)], "slate", 0.016, both=True).set(lift=0.05), bone="head")
    m.add(both(hull([(0.62, 0.08, 0.6), (0.78, 0.07, 0.57), (0.62, 0.18, 0.56), (0.75, 0.15, 0.53), (0.63, 0.13, 0.63)], "slate", 0.01).set(lift=-0.08)), bone="head")
    m.add(both(eye((0.73, 0.155, 0.51), (0.055, 0.04), (0.6, 1, 0.5))), bone="head")
    m.add(both(rock((1.05, 0.055, 0.49), (0.035, 0.03, 0.025), 3, g, 0, 8)), bone="head")
    m.add(hull([(0.48, 0.16, 0.38), (0.5, 0.13, 0.28), (1.02, 0.08, 0.36), (1.0, 0.06, 0.3)], "tan", 0.016, both=True).set(lift=-0.1), bone="jaw")
    for i in range(5):
        x = 0.74 + 0.075 * i
        m.add(both(horn([(x, 0.155 - 0.013 * i, 0.42), (x + 0.01, 0.17 - 0.013 * i, 0.37), (x + 0.005, 0.165 - 0.013 * i, 0.32)], 0.024, n=4)), bone="head")
    # Arms: a grey upper arm up and out, then the scythe that comes down in front.
    m.add(both(tube([(0.3, 0.22, 0.54), (0.44, 0.42, 0.72), (0.62, 0.53, 0.88)], [(0.13, 0.13), (0.11, 0.11), (0.1, 0.1)], 8, g)), bone="arm.L")
    m.add(both(hull([(0.32, 0.3, 0.72), (0.4, 0.2, 0.74), (0.56, 0.48, 0.98), (0.64, 0.4, 0.96), (0.4, 0.42, 0.62), (0.6, 0.6, 0.84), (0.46, 0.34, 0.88)], "slate", 0.018)), bone="arm.L")
    m.add(both(tube([(0.55, 0.5, 0.83), (0.68, 0.56, 0.93), (0.88, 0.58, 0.86), (1.06, 0.55, 0.62), (1.14, 0.48, 0.32), (1.13, 0.4, 0.04)], [(0.05, 0.08), (0.065, 0.11), (0.06, 0.115), (0.05, 0.1), (0.035, 0.07), 0], 8, "bone", smooth=45)), bone="blade.L")
    m.add(both(ring_of((0.64, 0.55, 0.91), (1, 0.25, 0.25), 0.1, "slate")), bone="blade.L")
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
        q = tube([a, a.lerp(b, 0.12), a.lerp(b, 0.85), a.lerp(b, 1.12)], [(r0 * 0.95, r0 * 0.9), (r0 * 1.04, r0 * 0.98), (max(r1, r0 * 0.9) * 1.06, max(r1, r0 * 0.9) * 1.0), (r1 * 0.92, r1 * 0.88)], 14, ("honey", "chitin")[i % 2], smooth=32)
        m.add(q.set(lift=0.05 if i % 2 == 0 else -0.02), bone="belly")
    m.add(horn([(-0.94, 0, 0.44), (-1.1, 0, 0.3), (-1.17, 0, 0.12)], 0.085, "chitin", 7).set(lift=0.1), bone="sting")
    # Chest, fur of the ruff.
    m.add(ell((0.1, 0, 0.8), (0.3, 0.26, 0.25), "slate", 12, 8), bone="body")
    rnd = random.Random(3)
    for row, (x, r, l, n) in enumerate(((0.3, 0.17, 0.27, 9), (0.17, 0.24, 0.3, 11), (0.02, 0.24, 0.28, 10))):
        for k in range(n):
            a = math.radians((k - (n - 1) / 2) * 280 / n + row * 5)
            q, z = math.sin(a), math.cos(a)
            t = tuft((x, q * r, 0.8 + z * r), (-0.7, q * 0.75, z * 0.6 + 0.05), l * rnd.uniform(0.9, 1.15), 0.2, "white" if row < 2 else "wing_pale", 40, (0.2, q, z), 0.035)
            m.add(t.team() if row < 2 else t, bone="body")
    # Head.
    m.add(hull([(0.32, 0.13, 0.78), (0.32, 0.16, 0.95), (0.36, 0.08, 1.08), (0.52, 0.16, 0.98), (0.56, 0.08, 1.04), (0.6, 0.12, 0.8), (0.67, 0.05, 0.92), (0.66, 0.05, 0.76), (0.46, 0.08, 0.7)], "chitin", 0.02, both=True).set(lift=0.08), bone="head")
    for s in (1, -1):
        m.add(ell((0.52, 0.145 * s, 0.93), (0.135, 0.085, 0.13), n=9, rings=7, smooth=70).glow("#ffb868", "#d0200c", (0.6, 0.23 * s, 1.02), 0.2), bone="head")
        m.add(tube([(0.5, 0.06 * s, 1.05), (0.6, 0.11 * s, 1.19), (0.74, 0.16 * s, 1.26)], [0.026, 0.02, 0.022], 6, "chitin"), bone="head")
        m.add(ell((0.77, 0.17 * s, 1.27), (0.05, 0.045, 0.045), n=7, rings=5).glow(SAC, SAC_RIM, (0.78, 0.17 * s, 1.31), 0.09), bone="head")
        m.add(horn([(0.62, 0.05 * s, 0.77), (0.72, 0.1 * s, 0.72), (0.75, 0.04 * s, 0.65)], 0.034, n=6), bone="head")
    for i in range(5):   # her crown
        a = (i - 2) * 0.55
        m.add(horn([(0.36, 0.11 * math.sin(a), 1.03), (0.31, 0.17 * math.sin(a), 1.16), (0.24, 0.21 * math.sin(a), 1.27 - 0.05 * abs(i - 2))], 0.036, "bone", 5), bone="head")
    # Wings, long and laid back.
    for b, root, tip, w, tr in (("wingA.L", (0.05, 0.12, 1.03), (-0.72, 0.8, 1.3), 0.16, 0.2), ("wingB.L", (-0.08, 0.1, 0.99), (-0.78, 0.42, 1.12), 0.1, 0.15)):
        wg = wing(root, tip, w, tr, "wing_blue", (7, 3), 0.05, 0.02)
        r0, d = Vector(root), (Vector(tip) - Vector(root))
        wg.paint = lambda p, n, r0=r0, d=d: ("wing_blue", 0.2 * ((Vector(p) - r0).dot(d) / d.length_squared) - 0.02)
        m.add(both(wg.set(noise=0.02), *veins(root, tip, w, tr, "wing_blue", 0.014, 3, 0.055)), bone=b)
    # Legs: four to stand on, two that hold the drop.
    for i, (hip, knee, foot, r) in enumerate((((0.26, 0.17, 0.68), (0.48, 0.27, 0.62), (0.56, 0.1, 0.44), 0.05), ((0.08, 0.2, 0.66), (0.2, 0.52, 0.6), (0.3, 0.62, 0.0), 0.06), ((-0.1, 0.2, 0.66), (-0.26, 0.54, 0.62), (-0.42, 0.66, 0.0), 0.06))):
        mid = tuple((a + b) / 2 for a, b in zip(knee, foot)) if i else None
        path = [hip, knee, foot] if not i else [hip, knee, (mid[0] + 0.02, mid[1] + 0.03, mid[2] - 0.02), foot]
        m.add(both(*limb(f"leg{i}.L", path, [r * 1.3, r, r * 0.9, 0][:len(path) - 1] + [0], "chitin", "chitin")))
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
    g = "slate"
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
        m.add(shell((-0.1 + 0.38 * c, 0.29 * q, 0.45 + 0.03 * (k % 2)), (s, s, 0.06), "honey", (0, 360), (-25, 90), (8, 2), 0.01), bone="body")
    # The skirt.
    for k in range(13):
        a = math.radians(360 / 13 * k)
        c, q = math.cos(a), math.sin(a)
        m.add(tuft((-0.1 + 0.3 * c, 0.28 * q, 0.62), (c, q, -0.25), 0.3 * rnd.uniform(0.92, 1.1), 0.24, "white", 40, (0, 0, 1), 0.035, 0.5).team(), bone="cap")
    # The cap, a low dome with a rim turned under.
    cap = lathe([(0.56, 0.5), (0.6, 0.9), (0.66, 1.0), (0.76, 0.985), (0.88, 0.86), (0.98, 0.64), (1.03, 0.36), (1.04, 0.0)], 16, "flesh", 45, "z").scale(0.52, 0.47, 1).move(-0.12, 0, 0)
    cap.rough(0.012, 2)
    cap.paint = lambda p, n: ("flesh", -0.02 if n.z > 0 else -0.25)
    m.add(cap, bone="cap")
    for a, e, s in ((20, 32, 0.075), (72, 46, 0.09), (118, 24, 0.08), (165, 44, 0.085), (215, 26, 0.07), (258, 44, 0.09), (308, 26, 0.08), (345, 52, 0.06), (45, 10, 0.055), (140, 62, 0.055), (285, 14, 0.055), (190, 10, 0.06)):
        a, e = math.radians(a), math.radians(e)
        d = Vector((math.cos(a) * math.cos(e) / 0.52, math.sin(a) * math.cos(e) / 0.47, math.sin(e) / 0.38)).normalized()
        p = (-0.12 + 0.52 * math.cos(a) * math.cos(e), 0.47 * math.sin(a) * math.cos(e), 0.68 + 0.36 * math.sin(e))
        m.add(lathe([(-0.02, s), (0.012, s * 0.9), (0.024, s * 0.5), (0.026, 0)], 8, "honey", 40).aim(d).move(*p).set(lift=0.18), bone="cap")
    # The cup: white points round a red throat with a spark in it.
    for k in range(9):
        a = math.radians(40 * k)
        c, q = math.cos(a), math.sin(a)
        m.add(horn([(-0.05 + 0.14 * c, 0.14 * q, 1.0), (-0.05 + 0.21 * c, 0.21 * q, 1.08), (-0.05 + 0.2 * c, 0.2 * q, 1.2)], 0.055, n=5), bone="cup")
    m.add(lathe([(0.98, 0.17), (1.06, 0.19), (1.05, 0.14), (1.01, 0.08)], 12, "flesh", 30, "z").move(-0.05, 0, 0).set(lift=-0.3), bone="cup")
    m.add(ell((-0.05, 0, 1.03), (0.09, 0.09, 0.05), n=8, rings=5).glow("#ffd0a0", "#e02a18", (-0.05, 0, 1.08), 0.11), bone="cup")
    for x, y, h, s in ((-0.58, 0.1, 0.16, 0.07), (-0.66, -0.06, 0.22, 0.085), (-0.72, 0.12, 0.08, 0.055)):
        m.add(tube([(x + 0.1, y, 0.36), (x, y, 0.36 + h)], [0.03, 0.026], 6, "wing_pale"), bone="buds")
        m.add(lathe([(0, s * 0.6), (0.01, s), (s * 0.6, s * 0.75), (s * 0.95, 0)], 9, "flesh", 40, "z").move(x, y, 0.35 + h).set(lift=0.1), bone="buds")
    for i, (x, fx) in enumerate(((0.26, 0.4), (0.0, 0.02), (-0.3, -0.42))):
        m.add(both(*limb(f"leg{i}.L", [(x, 0.24, 0.28), ((x + fx) / 2, 0.45, 0.32), (fx, 0.54, 0.0)], [0.07, 0.06, 0], g, "slate")))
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
    skin.paint = lambda p, n: ("rust" if n.z < 0.1 else g, 0.06 * math.sin(p[0] * 17 + 2 * math.sin(p[1] * 11)) - 0.1)
    m.add(skin)
    # Plates on the brow and sides.
    for k in range(7):
        a = math.radians((k - 3) * 30)
        c, q = math.cos(a), math.sin(a)
        m.add(hull([(0.1, y, z) for y, z in ((-0.13, 0.1), (0.13, 0.1), (-0.1, -0.09), (0.1, -0.09))] + [(-0.12, y, 0.15) for y in (-0.12, 0.12)] + [(0.0, y, 0.17) for y in (-0.09, 0.09)], "bark", 0.022).rot("z", math.degrees(a)).move(-0.1 + 0.55 * c, 0.5 * q, 0.55).set(lift=-0.1 + 0.05 * (k % 2)), bone="body")
    # Face: a wide jaw, six small eyes.
    m.add(hull([(0.45, 0.32, 0.36), (0.45, 0.3, 0.52), (0.5, 0.15, 0.62), (0.76, 0.24, 0.5), (0.8, 0.24, 0.36), (0.88, 0.1, 0.48), (0.92, 0.1, 0.36), (0.78, 0.1, 0.58)], g, 0.025, both=True).set(lift=0.04), bone="head")
    m.add(hull([(0.45, 0.28, 0.32), (0.5, 0.24, 0.16), (0.8, 0.25, 0.3), (0.78, 0.2, 0.17), (0.96, 0.1, 0.28), (0.9, 0.09, 0.17)], "wart", 0.022, both=True), bone="jaw")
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
            m.add(tube([ring[k], ring[(k + 1) % 14]], [w, w * 0.85], 5, "wart", smooth=40).set(lift=0.05 * (k % 3)), bone="crown")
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
        m.add(both(*limb(f"leg{i}.L", [(x, 0.4, 0.34), ((x + fx) / 2, y - 0.1, 0.44), (fx, y, 0.0)], [0.095, 0.085, 0], "rust", "rust")))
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
    g = "rust"
    for i in range(6):   # tail end in rings
        x, r = 0.02 - 0.085 * i, 0.13 - 0.017 * i
        m.add(tube([(x + 0.02, 0, 0.26 - 0.012 * i), (x - 0.06, 0, 0.255 - 0.012 * i), (x - 0.1, 0, 0.25 - 0.012 * i)], [(r, r), (r * 1.03, r * 1.03), (r * 0.8, r * 0.8)], 10, g, smooth=30).set(lift=0.06 if i % 2 else -0.05), bone="body")
    m.add(hull([(0.2, 0.1, 0.16), (0.22, 0.11, 0.32), (0.2, 0.05, 0.43), (0.02, 0.13, 0.17), (0.0, 0.14, 0.33), (-0.06, 0.05, 0.45)], "tan", 0.018, both=True).set(lift=0.08), bone="body")
    m.add(hull([(0.2, 0.09, 0.2), (0.2, 0.09, 0.4), (0.24, 0.04, 0.46), (0.33, 0.09, 0.36), (0.37, 0.05, 0.4), (0.38, 0.07, 0.17), (0.41, 0.03, 0.28), (0.28, 0.08, 0.14)], g, 0.016, both=True).set(lift=0.06), bone="head")
    for s in (1, -1):
        m.add(ell((0.31, 0.085 * s, 0.355), (0.065, 0.045, 0.06), n=8, rings=6, smooth=70).glow("#ffb070", "#d8220c", (0.35, 0.13 * s, 0.4), 0.09), bone="head")
        m.add(tube([(0.32, 0.03 * s, 0.43), (0.42, 0.09 * s, 0.56), (0.4, 0.17 * s, 0.68), (0.28, 0.23 * s, 0.72)], [0.016, 0.013, 0.011, 0.004], 5, "wing_pale"), bone="head")
    m.add(both(horn([(0.37, 0.06, 0.2), (0.45, 0.085, 0.16), (0.47, 0.02, 0.12)], 0.03, n=5)), bone="jaw.L")
    # Cases like roofs along the back, pale wings showing under them.
    case = wing((0.13, 0.05, 0.44), (-0.5, 0.2, 0.42), 0.1, 0.05, "wing_pale", (6, 2), 0.05, 0.035)
    m.add(both(case.team()), bone="wing.L")
    under = wing((0.08, 0.06, 0.4), (-0.56, 0.25, 0.37), 0.12, 0.08, "wing_pale", (6, 2), 0.03, 0.015)
    m.add(both(under, *veins((0.08, 0.06, 0.4), (-0.56, 0.25, 0.37), 0.12, 0.08, "wing_pale", 0.008, 2, 0.03)), bone="wing.L")
    m.add(both(*limb("legA.L", [(0.14, 0.08, 0.22), (0.2, 0.22, 0.26), (0.26, 0.27, 0.0)], [0.034, 0.03, 0], g, "tan")))
    m.add(both(*limb("legA.L", [(0.05, 0.08, 0.22), (0.02, 0.24, 0.25), (0.0, 0.3, 0.0)], [0.034, 0.03, 0], g, "tan")))
    m.add(both(tube([(-0.02, 0.1, 0.22), (-0.1, 0.16, 0.36), (-0.2, 0.21, 0.5), (-0.28, 0.24, 0.6)], [(0.05, 0.065), (0.06, 0.085), (0.045, 0.055), (0.035, 0.04)], 8, g, smooth=45).set(lift=0.1)), bone="legB.L")
    m.add(both(tube([(-0.28, 0.24, 0.59), (-0.36, 0.265, 0.3), (-0.42, 0.28, 0.03)], [0.032, 0.026, 0.024], 6, "tan")), bone="shinB.L")
    m.add(both(*[horn([(-0.31 - 0.05 * i, 0.25 + 0.01 * i, 0.46 - 0.15 * i), (-0.38 - 0.05 * i, 0.255 + 0.01 * i, 0.47 - 0.15 * i)], 0.02, n=4) for i in range(3)]), bone="shinB.L")
    m.add(both(horn([(-0.44, 0.28, 0.03), (-0.34, 0.285, 0.035), (-0.27, 0.285, 0.0)], 0.03, "tan", 5)), bone="shinB.L")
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
        q = tube([a, a.lerp(b, 0.1), a.lerp(b, 0.86), a.lerp(b, 1.1)], [r0 * 0.94, r0 * 1.05, r * 1.07, r1 * 0.94], 14, "rust", smooth=32)
        q.paint = lambda p, n: ("flesh" if n.z < -0.45 else ("tan" if n.z > 0.75 else "rust"), 0.03)
        m.add(q, bone="belly")
        if i:
            m.add(tube([a.lerp(b, -0.1), a.lerp(b, 0.13)], [r0 * 1.07, r0 * 1.075], 14, "chitin", smooth=32), bone="belly")
    for i, (x, z, r) in enumerate(((-0.36, 1.18, 0.05), (-0.6, 1.08, 0.055), (-0.82, 0.9, 0.05))):
        for s in (1, -1):
            m.add(horn([(x, 0.12 * s, z), (x - 0.06, 0.14 * s, z + 0.09), (x - 0.16, 0.15 * s, z + 0.13)], r * 0.7, "chitin", 5), bone="belly")
    m.add(ell((0.17, 0, 0.88), (0.33, 0.3, 0.29), "chitin", 12, 8).set(lift=0.04), bone="body")
    # The shield, with bristles round it.
    m.add(hull([(0.38, 0.1, 1.06), (0.36, 0.22, 0.98), (0.12, 0.29, 1.03), (0.12, 0.16, 1.2), (-0.12, 0.2, 1.1), (-0.2, 0.0, 1.14), (-0.08, 0.1, 1.2), (0.4, 0.0, 1.1), (0.2, 0.0, 1.23), (0.14, 0.27, 0.93)], bevel=0.022, both=True).team(), bone="body")
    for k in range(10):
        a = math.radians(36 * k + 18)
        m.add(horn([(0.08 + 0.26 * math.cos(a), 0.25 * math.sin(a), 1.06), (0.05 + 0.34 * math.cos(a), 0.34 * math.sin(a), 1.16), (-0.02 + 0.38 * math.cos(a), 0.38 * math.sin(a), 1.25)], 0.022, "ink", 4), bone="body")
    m.add(ell((0.5, 0, 0.84), (0.17, 0.17, 0.18), "chitin", 10, 7).set(lift=0.05), bone="head")
    for s in (1, -1):
        m.add(ell((0.55, 0.16 * s, 0.93), (0.18, 0.13, 0.19), n=12, rings=9, smooth=70).glow("#ffa070", "#a8140c", (0.68, 0.24 * s, 1.08), 0.27), bone="head")
        m.add(tube([(0.68, 0.04 * s, 0.98), (0.76, 0.06 * s, 1.04), (0.84, 0.08 * s, 1.0)], [0.018, 0.022, 0.006], 5, "chitin"), bone="head")
    m.add(tube([(0.6, 0, 0.76), (0.7, 0, 0.66), (0.74, 0, 0.56)], [0.06, 0.045, 0.06], 7, "slate"), bone="head")
    wg = wing((0.12, 0.14, 1.12), (-0.62, 0.98, 1.42), 0.2, 0.26, "wing_pale", (8, 4), 0.06, 0.022)
    m.add(both(wg.set(noise=0.02, lift=-0.05), *veins((0.12, 0.14, 1.12), (-0.62, 0.98, 1.42), 0.2, 0.26, "wart", 0.015, 4, 0.07, 6)), bone="wing.L")
    for b, x, d in (("legsF.L", 0.3, 0.06), ("legsF.L", 0.18, 0.02), ("legsB.L", 0.05, -0.05)):
        m.add(both(*limb(b, [(x, 0.14, 0.66), (x + d, 0.32, 0.5), (x + d * 1.5, 0.3, 0.24), (x + d * 2.4 - 0.04, 0.34, 0.08)], [0.04, 0.032, 0.024, 0], "chitin", "chitin", 5)))
    m.add(both(*limb("legsB.L", [(-0.08, 0.14, 0.62), (-0.14, 0.3, 0.42), (-0.2, 0.26, 0.18), (-0.28, 0.3, 0.02)], [0.04, 0.032, 0.024, 0], "chitin", "chitin", 5)))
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
        return {"root": dict(p=(0.1 * t, 0, -0.35 * k), r=(150 * k, 20 * t, 40 * t)), "belly": dict(r=(0, -24 * k, 0), s=1 - 0.15 * k), "wing.L": (40 * k, 0, 40 * k), "wing.R": (30 * k, 0, 20 * k), "legsF.L": (-40 * k, 0, 0), "legsF.R": (40 * k, 0, 0), "legsB.L": (-30 * k, 0, 0), "legsB.R": (30 * k, 0, 0)}
    m.clip("idle", 2.4, idle, True)
    m.clip("walk", 2.0, walk, True)
    m.clip("attack", 0.7, attack, hit=0.2)
    m.clip("death", 1.0, death)
    m.build()


def bat_wing(root, wrist, tips, back, inner, z=0.0, sag=0.05, ramp_="flesh", thick=0.02):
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
    g = "wart"
    ball = ell((0.02, 0, 0.62), (0.25, 0.25, 0.26), g, 12, 8, smooth=50)
    ball.paint = lambda p, n: ("tan" if p[0] > 0.14 and p[2] < 0.62 else g, 0.06 * math.sin(p[1] * 40 + p[2] * 30))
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
    m.add(hull([(0.24, 0.05, 0.62), (0.25, 0.04, 0.7), (0.35, 0.035, 0.6), (0.33, 0.03, 0.67), (0.24, 0.07, 0.56)], "tan", 0.01, both=True), bone="body")
    m.add(hull([(0.12, 0.15, 0.53), (0.14, 0.11, 0.42), (0.3, 0.09, 0.52), (0.27, 0.07, 0.45)], "tan", 0.012, both=True).set(lift=-0.12), bone="jaw")
    m.add(both(horn([(0.27, 0.08, 0.57), (0.31, 0.095, 0.52), (0.29, 0.09, 0.44)], 0.024, n=5)), bone="body")
    m.add(both(horn([(0.24, 0.1, 0.5), (0.29, 0.13, 0.56), (0.28, 0.13, 0.63)], 0.022, n=5)), bone="jaw")
    for s in (1, -1):   # ears
        m.add(hull([(0.08, 0.08 * s, 0.82), (0.12, 0.2 * s, 0.76), (0.0, 0.16 * s, 0.78), (0.0, 0.25 * s, 1.1), (0.06, 0.17 * s, 0.95)], g, 0.01), bone="body")
        m.add(hull([(0.105, 0.11 * s, 0.82), (0.115, 0.18 * s, 0.79), (0.035, 0.235 * s, 1.03), (0.09, 0.16 * s, 0.9)], "flesh", 0), bone="body")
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
        m.add(tube([(-0.02, 0.08 * s, 0.42), (-0.03, 0.09 * s, 0.28), (0.0, 0.06 * s, 0.17)], [0.045, 0.032, 0.03], 6, "flesh"), bone="feet")
        m.add(horn([(-0.05, 0.05 * s, 0.2), (-0.03, 0.06 * s, 0.1), (0.05, 0.06 * s, 0.07)], 0.028, "flesh", 5), bone="feet")
    out = []
    for i in range(13):
        a = math.radians(-128 + 256 * i / 12)
        out.append((0.02 + 0.25 * math.cos(a), 0.25 * math.sin(a)))
    for i in range(12, -1, -1):
        a = math.radians(-128 + 256 * i / 12)
        r = 0.25 - 0.13 * math.cos(math.radians((i - 6) * 14)) - 0.0
        out.append((-0.03 + r * math.cos(a) * 1.02, r * math.sin(a) * 1.02))
    m.add(slab(out[:13] + out[14:25], 0.05, "bone", 0, 0.88, "xy").move(0.02, 0, 0.12).set(lift=0.05), bone="glaive")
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
        return {"root": dict(p=(0.25 * t, 0, -0.35 * k), r=(60 * k, 70 * t, 160 * t)), "wing.L": (60 * k, 0, 20 * k), "wing.R": (-50 * k, 0, 0), "hand.L": (70 * t, 0, 0), "hand.R": (-90 * t, 0, 0), "jaw": (0, 24, 0), "glaive": dict(p=(0.1 * t, 0.3 * t, -0.1 * t))}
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
    m.add(ell((-0.05, 0, 0.62), (0.52, 0.36, 0.24), "flesh", 12, 8).set(lift=-0.12), bone="body")
    # Fore shield with three horns.
    m.add(hull([(0.6, 0.16, 0.72), (0.56, 0.26, 0.6), (0.4, 0.38, 0.6), (0.38, 0.33, 0.78), (0.12, 0.42, 0.62), (0.12, 0.34, 0.86), (0.4, 0.14, 0.92), (0.14, 0.12, 0.98), (0.62, 0.0, 0.74)], "slate", 0.024, both=True).set(lift=0.04), bone="body")
    m.add(horn([(0.5, 0, 0.84), (0.74, 0, 0.92), (0.92, 0, 1.08), (0.98, 0, 1.28)], 0.105, n=8), bone="body")
    m.add(both(horn([(0.44, 0.26, 0.76), (0.64, 0.36, 0.84), (0.78, 0.36, 0.98)], 0.07, n=6), horn([(0.2, 0.36, 0.72), (0.26, 0.54, 0.8), (0.18, 0.62, 0.92)], 0.06, n=6)), bone="body")
    # Wing cases, half open.
    case = shell((-0.3, 0.02, 0.62), (0.56, 0.4, 0.34), "slate", (8, 172), (0, 80), (6, 3), 0.02)
    m.add(both(case.rot("z", -9, (0.18, 0.08, 0)).rot("x", 7, (0, 0.08, 0.86))), bone="case.L")
    stripe = hull([(0.1, 0.1, 0.96), (0.12, 0.2, 0.92), (-0.3, 0.16, 1.01), (-0.32, 0.3, 0.93), (-0.68, 0.17, 0.86), (-0.66, 0.26, 0.82), (-0.3, 0.22, 0.86), (0.05, 0.17, 0.84), (-0.6, 0.2, 0.74)], bevel=0.014).team()
    m.add(both(stripe.rot("z", -6, (0.18, 0.08, 0)).move(0, 0.03, 0.005)), bone="case.L")
    m.add(both(*[horn([(x, 0.34, z), (x - 0.06, 0.46, z + 0.05), (x - 0.15, 0.51, z + 0.1)], 0.045, n=5) for x, z in ((-0.12, 0.8), (-0.36, 0.78), (-0.58, 0.7))]), bone="case.L")
    a, b = (0.06, 0.16, 0.88), (-0.62, 0.86, 1.1)
    wg = wing(a, b, 0.13, 0.2, "honey", (7, 3), 0.05, 0.02)
    m.add(both(wg.set(lift=-0.08), *veins(a, b, 0.13, 0.2, "wart", 0.013, 3, 0.06)), bone="wing.L")
    # The maw: red folds, a ring of teeth, the eye in it.
    m.add(tube([(0.2, 0, 0.5), (0.42, 0, 0.47), (0.6, 0, 0.44), (0.66, 0, 0.43)], [(0.27, 0.2), (0.27, 0.22), (0.21, 0.18), (0.16, 0.13)], 12, "flesh", smooth=40).set(lift=0.04), bone="maw")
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
            m.add(tube([(0.1, y0 * 0.7, z + 0.06), (-0.2, y0, z), (-0.62, y1, z - 0.06)], [0.095, 0.085, 0.066], 7, "flesh", smooth=50), bone=f"arm{i}")
            m.add(tube([(-0.6, y1, z - 0.055), (-0.86, y1 * 1.12, z2 - 0.03), (x2, y1 * 1.05, z2 + 0.06)], [0.068, 0.05, 0.0], 7, "flesh", smooth=50), bone=f"arm{i}b")
            for q in range(3):
                x = -0.25 - 0.17 * q
                m.add(rock((x, y0 + (y1 - y0) * (0.12 + 0.36 * q), z + 0.05 - 0.02 * q), (0.035, 0.035, 0.03), q, "flesh", 0, 7).glow("#ffe08a", "#f08a20", (x, y0, z + 0.1), 0.08), bone=f"arm{i}")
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
        return {"root": dict(p=(0.2 * t, 0, -0.35 * k), r=(170 * k, 20 * t, -30 * t)), "case.L": (50 * t, 0, 20 * t), "case.R": (-70 * t, 0, 0), "wing.L": (40 * t, 0, 0), "wing.R": (30 * t, 0, 0), "jaw.L": (0, 0, 40 * t), "jaw.R": (0, 0, -30 * t), **{f"arm{i}": (0, -40 * t, (30, 0, -30)[i] * t) for i in range(3)}, **{f"arm{i}b": (0, -50 * t, 0) for i in range(3)}}
    m.clip("idle", 2.0, idle, True)
    m.clip("walk", 1.2, walk, True)
    m.clip("attack", 0.8, attack, hit=0.24)
    m.clip("death", 1.0, death)
    m.build()


UNITS = (ore_beetle, puffer, snapper, toad, croc, nurse, sporecap, nest, locust, blowfly, bat, blightwing)
