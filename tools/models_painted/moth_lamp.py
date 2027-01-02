"""The Moth Lamp: the lamplighter did his round once more, and his hand still holds the lantern up, out of the ground. Moths come to it as they
always did. What flies over it gets to know them. It need not turn. The owner's is the cuff of his coat."""
from fort_bits import *

TOP = V(0.0, 0.0, 2.02)                       # the foot of the lantern
WRIST = V(0.03, 0.02, 1.62)
MOTHS = 5
FLIGHT = [(0.62, 2.15, 0.00), (0.58, 2.55, 0.23), (0.64, 2.35, 0.43), (0.52, 2.78, 0.61), (0.60, 2.45, 0.80)]    # how far out, how high, where on its round


def coat(c):
    n = c.noise(0.24, 2, 3)
    return plain(c, mix(tile(c, "#2f3138"), tile(c, "#565a62"), step(0.28, 0.68, n + 0.2 * c.N[:, 2])), 0.95, edge="#9a9ea6", edgy=0.5)


def arm():
    out = [mound(0.92, "ground", 0.15, tris=220)]
    out.append(limb([(-0.16, 0.05, 0.0), (-0.10, 0.05, 0.40), (-0.02, 0.03, 0.80), (0.01, 0.02, 1.06)], [(0.27, 0.25), (0.255, 0.24), (0.245, 0.235), (0.27, 0.26)], (10, 6), (40, 70), coat, up=(0, 1, 0)).on("arm").set(name="sleeve", dens=0.9, soft=60))
    out.append(lathe([(0.0, 0.0), (0.0, 0.30), (0.03, 0.325), (0.22, 0.335), (0.25, 0.31), (0.25, 0.20), (0.10, 0.18), (0.10, 0.0)], 12, 56, dyed(), 0.014, "z").rot("y", 4).move(0.0, 0.02, 0.92).on("arm").set(name="cuff", dens=0.9))
    for a in (-120, -60):                     # his buttons
        q = math.radians(a)
        out.append(ball(0.040, 5, 14, brass()).move(0.01 + 0.335 * math.cos(q), 0.02 + 0.335 * math.sin(q), 1.05).on("arm").set(name="button", dens=0.5))
    for y in (-0.075, 0.085):                 # two bones
        out.append(femur((0.0, y * 1.1, 0.98), WRIST + (0, y * 0.8, 0.02), 0.062).on("arm"))
    bone_ = old_bone("#b3a995", "#746b64")
    out.append(block([WRIST + (x * k, y * k, z) for z, k in ((0.0, 1.0), (0.24, 1.25)) for x, y in ((-0.11, -0.085), (0.10, -0.085), (0.10, 0.10), (-0.11, 0.10))], 0.03, bone_).on("hand").set(name="palm", dens=0.9, soft=50))
    for i in range(4):                        # fingers round the foot of the lantern
        a = math.radians(-130 + 62 * i)
        d = V(math.cos(a), math.sin(a), 0)
        base = V(WRIST[0], WRIST[1], WRIST[2] + 0.20)
        out.append(spur([base + d * 0.10, base + d * 0.25 + (0, 0, 0.08), base + d * 0.27 + (0, 0, 0.24), base + d * 0.17 + (0, 0, 0.37)], [0.052, 0.056, 0.048, 0.022], bone_, (5, 5), (18, 50)).on("hand").set(name="finger", dens=0.9))
    return out


def lantern():
    out = []
    o = TOP
    metal = iron(col="#474955", rusty=0.35)
    out.append(lathe([(-0.10, 0.0), (-0.10, 0.10), (-0.02, 0.15), (0.0, 0.30), (0.07, 0.30), (0.09, 0.24), (0.09, 0.0)], 8, 40, metal, 0.010, "z").move(*o).on("lamp").set(name="foot", dens=0.8))
    out.append(lathe([(0.09, 0.0), (0.09, 0.19), (0.34, 0.335), (0.56, 0.36), (0.60, 0.30), (0.62, 0.0)], 8, 40, ember("#fff6ff", "#a24bff", 1.0, by=lambda c: 0.35 + 0.65 * step(0.34, 0.04, np.abs(c.P[:, 2] - o[2] - 0.36))), 0.0, "z").move(*o).on("lamp").set(name="light", dens=0.9, ghost=True))
    for i in range(4):
        a = math.radians(45 + 90 * i)
        d = V(math.cos(a), math.sin(a), 0)
        out.append(limb([o + d * 0.215 + (0, 0, 0.06), o + d * 0.355 + (0, 0, 0.34), o + d * 0.375 + (0, 0, 0.58)], [0.030] * 3, (4, 3), (12, 30), metal, up=(0.1, 0.2, 1)).on("lamp").set(name="bar", dens=0.6))
    out.append(lathe([(0.57, 0.0), (0.57, 0.27), (0.62, 0.28), (0.76, 0.13), (0.80, 0.08), (0.86, 0.09), (0.92, 0.04), (0.97, 0.0)], 8, 44, metal, 0.010, "z").move(*o).on("lamp").set(name="roof", dens=0.9))
    return out


def moth(i):
    """Thick body, two broad wings with an eye each. Built flying to +y, where it is on its round."""
    r, z, _ = FLIGHT[i]
    at = V(r, 0, z)
    k = 1.25 + 0.2 * (i % 3)
    fur = lambda c: plain(c, mix(tile(c, "#6c5f58"), tile(c, "#b8a892"), step(0.3, 0.7, c.noise(0.05, 2, 3) + 0.2 * c.N[:, 2])), 1.0, edge="#e6dac4", edgy=0.5)
    out = [limb([at + V(0, -0.11, -0.01) * k, at + V(0, -0.03, 0.0) * k, at + V(0, 0.06, 0.015) * k, at + V(0, 0.12, 0.01) * k], [0.012 * k, 0.036 * k, 0.042 * k, 0.018 * k], (5, 4), (16, 30), fur, up=(0, 0, 1)).on(f"moth{i}").set(name="body", dens=0.9, ghost=True)]
    for s, n in ((1, "a"), (-1, "b")):
        o_ = [(0.0, 0.05), (0.20, 0.13), (0.27, 0.07), (0.20, -0.02), (0.17, -0.13), (0.05, -0.12)]

        def wing(c, s=s):
            x, y = np.abs(c.P[:, 0] - at[0]) / k, (c.P[:, 1] - at[1]) / k
            a = mix(tile(c, "#8e7c70"), tile(c, "#cdbda4"), step(0.02, 0.15, x + 0.04 * np.sin(y * 50)))
            a = mix(a, tile(c, "#5a4a52"), step(0.018, 0.008, np.abs(np.hypot(x - 0.02, y) - 0.20)))
            e = np.hypot(x - 0.16, y - 0.035)
            a = mix(a, tile(c, "#3a2a44"), step(0.046, 0.038, e))
            a = mix(a, tile(c, "#d9a6ff"), step(0.022, 0.014, e))
            d = plain(c, a, 0.95, edge="#efe4cc", edgy=0.4)
            d["emit"] = 0.5 * step(0.022, 0.014, e)
            return d
        v = [(at + V(s * (x + 0.02), y, 0.0) * k) for x, y in o_]
        out.append(block([p + V(0, 0, h) for p in v for h in (-0.006, 0.008)], 0.0, wing, cut=0).on(f"wing{i}{n}").set(name="wing", dens=1.2, ghost=True))
    return out


def moth_lamp(textures=True):
    m = Model("moth_lamp", "blight", size=512)
    b = m.bone
    b("ground", (0, 0, 0))
    b("arm", (-0.14, 0.05, 0.05))
    b("hand", tuple(WRIST), "arm")
    b("lamp", tuple(TOP), "hand")
    b("tip", tuple(TOP + (0, 0, 0.36)), "lamp")
    for i, (r, z, _) in enumerate(FLIGHT):
        b(f"round{i}", (0, 0, z))
        b(f"moth{i}", (r, 0, z), f"round{i}")
        b(f"wing{i}a", (r, 0, z), f"moth{i}")
        b(f"wing{i}b", (r, 0, z), f"moth{i}")
    m.add(arm(), lantern())
    for i in range(MOTHS):
        m.add(moth(i))
    clips(m)
    m.build(textures)
    return m


def clips(m):
    LOOP = 6.0

    def flies(p, i, turns, s, beats, near=0.0, up=0.0, tilt=0.0):
        """Where one of them is: turns round the light, wings at so many beats a second."""
        r, z, at = FLIGHT[i]
        q = -1 if i % 2 else 1
        a = turns + at
        p.turn(f"round{i}", z=360 * q * a)
        if q < 0:
            p.turn(f"moth{i}", z=180)
        p.move(f"moth{i}", -near * r + 0.08 * math.sin(2 * math.pi * (3 * turns + at)), 0, 0.10 * math.sin(2 * math.pi * (2 * turns + 2 * at)) + up)
        p.turn(f"moth{i}", y=-16, x=tilt)
        f = 20 + 48 * math.sin(2 * math.pi * (beats * s + at))
        p.turn(f"wing{i}a", y=-f).turn(f"wing{i}b", y=f)

    def idle(p, t):
        for i in range(MOTHS):
            flies(p, i, t * (2 if i in (1, 3) else 1), t * LOOP, 3.5)
        sway = wave(t, 1)
        p.turn("arm", x=1.5 * sway, y=1.5 * wave(t, 1, 0.3))
        p.turn("hand", x=-3 * sway, y=3 * wave(t, 2, 0.1))

    def attack(p, t):
        """0.55 s: the hand gives it a jerk, they dart up and out, and are back."""
        s = t * 0.55
        k = ease(s, (0, 0), (0.06, 1, "out"), (0.40, 0))
        go = ease(s, (0, 0), (0.14, 1, "out"), (0.50, 0))
        for i in range(MOTHS):
            flies(p, i, t, s, 1 / 0.55 * 4, -0.25 * go if i % 2 == 0 else 0.55 * go, 0.55 * go * (1 if i % 2 == 0 else 0.4), 30 * go)
        p.move("arm", 0, 0, 0.07 * k).turn("arm", y=-3 * k)
        p.turn("hand", y=-7 * k)
        p.size("lamp", 1 + 0.10 * k)

    def death(p, t):
        """The light goes out; the hand opens and drops it, the arm sinks back into its sleeve, the moths have somewhere else to be."""
        s = t * 2.2
        out = ease(s, (0.30, 0), (1.9, 1, "line"))
        for i in range(MOTHS):
            flies(p, i, 0.55 * s, s, 4.0, -2.0 * out, 1.5 * out * out)
            p.size(f"moth{i}", max(0.01, ease(s, (1.4, 1), (2.1, 0.01))))
        bow = ease(s, (0.25, 0), (1.0, 1, "in"))
        p.turn("arm", x=34 * bow, y=10 * bow).move("arm", 0, 0, -0.95 * ease(s, (0.9, 0), (1.9, 1)))
        p.turn("hand", x=40 * bow)
        if s > 0.55:
            fly(p, "lamp", s, 0.55, tuple(p.world("lamp")[1]) if s < 0.57 else DROP.setdefault("at", tuple(p.world("lamp")[1])), (0.3, -1.0, 0.6), (200, 30, 40), 0.30)

    def rise(p, t):
        breaks(p, t, "ground")
        climbs(p, t, "arm", 3.1, 3, 0.22)
        for i in range(MOTHS):
            flies(p, i, t, t * 2.4, 3.5)
            p.size(f"moth{i}", max(0.01, ease(t, (0.86, 0.01), (1, 1))))
    DROP = {}
    m.clip("idle", LOOP, idle, True)
    m.clip("attack", 0.55, attack, False, hit=0.06)
    m.clip("rise", 2.4, rise, False)
    m.clip("death", 2.2, death, False)
