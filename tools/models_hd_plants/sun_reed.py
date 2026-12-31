"""The Sun Reed: a flower that carries its own noon. Four reeds as tall as a house, a seed boat between them under the owner's
leaves, and on a bent neck a sunflower whose heart is a small sun."""
from model import *
from paint import *
from plants_kit import *
from shapes import *

R = V(1, -1, 1)
BODY = V(-0.10, 0, 2.78)
LEGS = {"F": (V(0.36, 0.24, 2.80), V(0.72, 0.62, 2.28), V(0.80, 0.70, 0.13)), "B": (V(-0.52, 0.24, 2.80), V(-0.88, 0.62, 2.28), V(-0.92, 0.70, 0.13))}
NECK = [V(0.52, 0, 2.82), V(0.84, 0, 3.02), V(0.88, 0, 3.34), V(0.74, 0, 3.62)]
FACE = norm(V(1.0, 0, 0.72))
FLOWER = NECK[3] + FACE * 0.10
GROUPS = 7


def boat():
    """The body: a pod of dark wood with a keel, and the hips the reeds grow out of."""
    l = [Limb([(-0.92, 0, 2.86), (-0.62, 0, 2.80), (-0.12, 0, 2.76), (0.36, 0, 2.80), (0.66, 0, 2.90)], [0.05, 0.20, 0.285, 0.215, 0.09], 0.024, 1.5, 0.075, flat=((0, 0, 1), 0.92))]
    seg = {"hull": ((-0.7, 0, 2.8), (0.45, 0, 2.8), 0.18)}
    for n, (a, b, c) in LEGS.items():
        for q, s in ((V(1, 1, 1), "L"), (R, "R")):
            l.append(Limb([(a + (0, -0.12, 0.0)) * q, (a + (0, 0.02, 0.02)) * q, (a * 0.72 + b * 0.28 + (0, 0, 0.05)) * q], [0.16, 0.145, 0.105], 0.016, 4, 0.06))
            seg[f"leg{n}.{s}"] = ((a * 0.85 + b * 0.15) * q, (a * 0.7 + b * 0.3) * q, 0.10)
    for k in range(5):      # roots that hang from the keel
        x = -0.55 + 0.22 * k
        l.append(Limb([(x, 0.05 * (-1) ** k, 2.62), (x - 0.03, 0.08 * (-1) ** k, 2.44), (x - 0.06, 0.06 * (-1) ** k, 2.28 + 0.05 * (k % 3))], [0.055, 0.032, 0.010], 0.006, 4, 0.04))
    l.append(Limb(NECK[:2], [0.13, 0.085], 0.012, 4, 0.05))
    seg["neck1"] = (NECK[0] + (0.10, 0, 0.03), NECK[1], 0.02)
    out = [grown(l, 2600, 0.035, 0.0105, bark("#66432c", "#20110c", "#b8905c", moss=0.5)).on(follow(seg, 0.05)).set(name="boat", dens=0.85, reach=0.06)]
    for i, (x, q, h) in enumerate(((-0.62, 1, 0.34), (-0.40, -1, 0.40), (-0.12, 1, 0.42), (0.14, -1, 0.34), (-0.78, -1, 0.24))):
        out.append(thorn([(x, q * 0.07, 2.98), (x - 0.05, q * 0.11, 3.04 + h * 0.45), (x - 0.16, q * 0.13, 3.02 + h)], 0.055, lo=(6, 4), base=0.2).on("hull"))
    return out


def leg(n):
    a, b, c = LEGS[n]
    sx = 1 if n == "F" else -1
    out = []
    reed = stem("#7d9a3c", "#cfd97a", "#36501f", knots=0.30)
    f = norm(V(sx * 0.6, 0.8, 0))
    out.append(limb([a * 0.80 + b * 0.20, a * 0.4 + b * 0.6 + (0, 0, 0.03), b], [0.095, 0.082, 0.078], (8, 5), (40, 80), reed).on(f"leg{n}.L").set(soft=80, name="reed", dens=0.95))
    out.append(ball(0.105, 8, 32, bark("#6b4529")).move(*b).on(f"shin{n}.L").set(name="knee"))
    out[-1].skins = [heartwood_ball()]
    low = [b, b * 0.72 + c * 0.28 + f * 0.035, b * 0.4 + c * 0.6 + f * 0.02, c + (0, 0, 0.10)]
    out.append(limb(low, [0.078, 0.070, 0.062, 0.072], (8, 9), (40, 220), reed, bump=lambda u, v: 0.010 * np.exp(-(((v * 6.6) % 1.0 - 0.5) / 0.06) ** 2)).on(f"shin{n}.L").set(soft=80, name="stilt", dens=0.95))
    # sheaths: long leaves that clasp the reed and stand off at the tip
    d = norm(b - c)
    out.append(leaf([b + (0, 0, -0.42) + f * 0.085, b + (0, 0, -0.16) + f * 0.125, b + (0, 0, 0.06) + f * 0.125, b + (0, 0, 0.36) + f * 0.215], 0.150, [f, f, f + (0, 0, 0.2), f + (0, 0, 0.1)], cup=1.1, keel=0.16, profile=[0.35, 0.8, 1.0, 1.0, 0.85, 0.6, 0.3, 0.0], thick=0.022,
                    lo=(7, 7), puff=0, skin=heartwood("#a8743c", "#6a4022", "#ecca8c", 0.022, sap=1.0)).on(f"shin{n}.L").set(name="knee husk", dens=1.1))
    for k, (t, turn_, w) in enumerate(((0.44, 1.2, 0.105), (0.68, -1.4, 0.090))):
        p = low[0] * (1 - t) + low[3] * t + f * 0.02
        g = V(f[0] * math.cos(turn_) - f[1] * math.sin(turn_), f[0] * math.sin(turn_) + f[1] * math.cos(turn_), 0)
        out.append(leaf([p + g * 0.055 + (0, 0, -0.04), p + g * 0.12 + (0, 0, 0.14), p + g * 0.25 + (0, 0, 0.24), p + g * 0.42 + (0, 0, 0.18)], w, [g + (0, 0, -0.1), g * 0.6 + (0, 0, 0.5), (0, 0, 1), g * 0.4 + V(0, 0, 1)], cup=0.6, keel=0.1, profile="long",
                        thick=0.012, lo=(5, 5), hi=(40, 60), skin=leafy("#3f7a35", "#1a4228", "#7fa648")).on(f"shin{n}.L").set(name="sheath"))
    # the foot: roots spread like a heron's
    l = [Limb([c + (0, 0, 0.16), c + (0, 0, -0.02)], [0.075, 0.085], 0.010, 4, 0.05)]
    for ang, long in ((0.1, 0.36), (1.15, 0.30), (-0.95, 0.30), (2.9, 0.24)):
        e = V(math.cos(ang) * sx, math.sin(ang), 0)
        o = V(c[0], c[1], 0)
        l.append(Limb([o + (0, 0, 0.13), o + e * long * 0.5 + (0, 0, 0.105), o + e * long + (0, 0, 0.030)], [0.065, 0.045, 0.022], 0.010, 4, 0.04))
        out.append(thorn([o + e * (long - 0.03) + (0, 0, 0.045), o + e * (long + 0.05) + (0, 0, 0.038), o + e * (long + 0.12) + (0, 0, 0.004)], 0.028, lo=(5, 3), base=0.1).on(f"foot{n}.L"))
    out.append(grown(l, 460, 0.02, 0.008, bark("#6d5a2c", "#2a2410", "#b3a35a"), cut=lambda x: 0.004 - x[:, 2]).on(f"foot{n}.L").set(name="foot", dens=0.85))
    return out


def heartwood_ball():
    def skin(c):
        n = c.noise(0.06, 3, 31, (1, 1, 3))
        return plain(c, mix(np.tile(rgb("#5b371f"), (c.n, 1)), np.tile(rgb("#a8743c"), (c.n, 1)), n), 0.45, 0.0, 0.3, edge="#ecca8c", edgy=0.5)
    return skin


def saddle():
    """The owner's leaves, laid over the boat like a howdah's cloth; green ones show beneath."""
    out = []
    for q, s in ((1, "L"), (-1, "R")):
        for i, (x, lean, w, team) in enumerate(((0.24, 0.24, 0.235, 1.0), (-0.20, 0.02, 0.255, 1.0), (-0.60, -0.26, 0.230, 1.0))):
            top = V(x, q * 0.03, 3.045 - 0.03 * abs(i - 1))
            out.append(leaf([top, top + (lean * 0.4, q * 0.24, 0.045), top + (lean * 0.9, q * 0.46, -0.10), top + (lean * 1.4, q * 0.60, -0.40)], w, [(0, -q * 0.1, 1), (0, q * 0.3, 1), (0, q * 0.9, 0.7), (0, q, 0.1)], cup=0.7, keel=0.13, profile="broad",
                            thick=0.022, lo=(7, 7), veins=6, puff=0.011, torn=(1, 4 / 6) if (i, q) in ((1, 1), (2, -1)) else None, skin=leafy(team=team, rim=0.5)).on(f"flap{i}.{s}").set(name="saddle", dens=1.0))
        for i, (x, lean) in enumerate(((0.02, 0.1), (-0.42, -0.1))):
            top = V(x, q * 0.10, 2.99)
            out.append(leaf([top, top + (lean * 0.4, q * 0.24, 0.02), top + (lean, q * 0.40, -0.16), top + (lean * 1.4, q * 0.47, -0.52)], 0.185, [(0, 0, 1), (0, q * 0.4, 1), (0, q, 0.6), (0, q, 0.05)], cup=0.65, keel=0.1, profile="broad",
                            thick=0.014, lo=(5, 6), veins=6, puff=0.009, skin=leafy()).on(f"flap{i}.{s}").set(name="under", dens=0.85))
    # a tail of two long leaves
    for q in (1, -1):
        out.append(leaf([(-0.82, q * 0.03, 2.94), (-1.02, q * 0.12, 3.02), (-1.24, q * 0.20, 2.94), (-1.44, q * 0.24, 2.70)], 0.120, [(0, 0, 1), (-0.1, 0, 1), (-0.6, 0, 1), (-1, 0, 0.6)], cup=0.6, keel=0.12, profile="long", thick=0.014, lo=(5, 6), skin=leafy()).on("tail").set(name="tail"))
    return out


def flower():
    """Twenty-one petals in three rows, folded sepals behind, seeds in their spirals, and the sun."""
    out = []
    X = norm(np.cross(V(0, 1, 0), FACE))       # downward in the flower's plane, y the other way
    Y = np.cross(FACE, X)
    at = lambda a, r, h: FLOWER + (X * math.cos(a) + Y * math.sin(a)) * r + FACE * h
    outer = leafy("#ee7a12", "#a8300a", "#ffb236", tip="#d63d0a", rim=0.25, rough=0.5, through=0.42)
    inner = leafy("#ffb21e", "#d85c08", "#ffd964", rim=0.25, rough=0.5, through=0.42)
    for k in range(14):
        a = TAU * (k + 0.5) / 14
        d = X * math.cos(a) + Y * math.sin(a)
        long = 0.70 * (1.0 + 0.05 * math.sin(k * 2.3))
        p = [at(a, 0.24, -0.02), at(a, 0.42, 0.045), at(a + 0.03, long * 0.82, 0.05), at(a + 0.05, long, -0.04)]
        out.append(leaf(p, 0.115, [FACE, FACE - d * 0.1, FACE + d * 0.2, FACE + d * 0.5], cup=0.5, keel=0.14, profile="petal", thick=0.012, lo=(5, 6), hi=(40, 60), veins=5, skin=outer).on(f"pt{k // 2}").set(name="petal", dens=1.0))
    for k in range(12):
        a = TAU * k / 12
        d = X * math.cos(a) + Y * math.sin(a)
        p = [at(a, 0.23, 0.03), at(a, 0.33, 0.09), at(a, 0.43, 0.10)]
        out.append(leaf(p, 0.066, [FACE - d * 0.5, FACE - d * 0.3, FACE], cup=0.5, keel=0.12, profile="petal", thick=0.010, lo=(3, 5), hi=(32, 40), veins=4, skin=inner).on("flower").set(name="petal inner"))
    for k in range(9):
        a = TAU * (k + 0.3) / 9
        d = X * math.cos(a) + Y * math.sin(a)
        p = [at(a, 0.08, -0.13), at(a, 0.26, -0.10), at(a, 0.44, -0.12), at(a, 0.56, -0.22)]
        out.append(leaf(p, 0.105, [-FACE + d * 0.3, -FACE + d * 0.2, -FACE, -FACE], cup=0.5, keel=0.1, thick=0.012, lo=(3, 5), hi=(32, 40), veins=5, skin=leafy()).on("flower").set(name="sepal"))

    def seeds(c):
        w = c.P - FLOWER
        x, y = w @ X, w @ Y
        r = np.hypot(x, y)
        a = np.arctan2(y, x)
        s1, s2 = np.sin(13 * a + 46 * np.sqrt(np.maximum(r, 1e-6))), np.sin(-21 * a + 46 * np.sqrt(np.maximum(r, 1e-6)))
        k = np.clip(0.5 + 0.5 * s1 * s2, 0, 1)
        col = mix(np.tile(rgb("#3a1c0c"), (c.n, 1)), np.tile(rgb("#a55e1c"), (c.n, 1)), k)
        col = mix(col, np.tile(rgb("#f2b23c"), (c.n, 1)), step(0.20, 0.245, r) * 0.6 * k)
        d = plain(c, col, 0.6, 0.0, 0.0, edge="#e8a84a", edgy=0.5, dirt=0.2)
        d["h"] = 0.012 * np.sqrt(k)
        hot = step(0.215, 0.165, r) * (1 - step(0.30, 0.12, k))
        d["emit"] = hot * 0.9
        d["col"] = mix(d["col"], np.tile(rgb("#ff8a14"), (c.n, 1)), hot)
        return d
    disc = lathe([(-0.14, 0.05), (-0.13, 0.17), (-0.03, 0.265, 0.02), (0.045, 0.250, 0.02), (0.075, 0.18), (0.06, 0.10), (0.05, 0.0)], 18, 72, seeds, bevel=0.01).aim(FACE, (0, 1, 0), FLOWER)
    out.append(disc.on("flower").set(name="disc", dens=1.5))

    def sun(c):
        n = norm(c.P - (FLOWER + FACE * 0.075))
        k = np.clip(n @ FACE, 0, 1)
        b = noise(c.P, 0.06, 3, 77)
        d = plain(c, mix(np.tile(rgb("#ff9416"), (c.n, 1)), np.tile(rgb("#fff4b4"), (c.n, 1)), step(0.35, 0.95, k + 0.35 * (b - 0.5))), 0.4, edgy=0.0, dirt=0.0)
        d["emit"][:] = 1.0
        return d
    out.append(ball(0.140, 12, 40, sun).scale(0.62, 1, 1).aim(FACE, (0, 1, 0), FLOWER + FACE * 0.085).on("sun").set(name="sun", dens=1.5, alone=True))
    return out


def neck():
    out = [limb([NECK[0] + (0.10, 0, 0.03), NECK[1], NECK[2], NECK[3] + FACE * -0.02], [0.085, 0.078, 0.068, 0.085], (8, 9), (44, 120), stem("#5f8f3a", "#b9d368", "#2c4a26", knots=0.16), up=(0, 1, 0)).on(chain(["neck1", "neck2", "flower"], [NECK[0], NECK[1] * 0.5 + NECK[2] * 0.5, NECK[3], NECK[3] + FACE * 0.1])).set(name="neck", soft=80)]
    for q in (1, -1):
        out.append(leaf([NECK[1] + (0, q * 0.06, 0.02), NECK[1] + (0.12, q * 0.20, 0.10), NECK[1] + (0.20, q * 0.38, 0.06), NECK[1] + (0.24, q * 0.50, -0.12)], 0.110, [(0, 0, 1), (0.1, 0, 1), (0.2, q * 0.4, 1), (0.2, q, 0.6)], cup=0.6, keel=0.12, thick=0.012, lo=(5, 6), skin=leafy()).on("neck1").set(name="neck leaf"))
    return out


LAMPS = [(-0.34, 0.10, 2.52, 0.42), (0.10, -0.10, 2.52, 0.54)]


def lamps():
    out = []
    for i, (x, y, z, long) in enumerate(LAMPS):
        out.append(vine([(x, y, z), (x + 0.02, y, z - long * 0.5), (x, y, z - long)], 0.020, 0.014, lo=(5, 4)).on(f"lamp{i}"))
        out.append(ball(0.085, 9, 28, sappy()).scale(0.85, 0.85, 1.25).move(x, y, z - long - 0.07).on(f"lamp{i}").set(dens=1.2))
        for k in range(4):
            a = k * TAU / 4
            d = V(math.cos(a), math.sin(a), 0)
            c = V(x, y, z - long)
            out.append(leaf([c + d * 0.015 + (0, 0, 0.05), c + d * 0.075 + (0, 0, 0.0), c + d * 0.090 + (0, 0, -0.10)], 0.045, [d + (0, 0, 1), d, d], cup=0.7, thick=0.008, lo=(3, 4), hi=(20, 24), veins=3, skin=leafy()).on(f"lamp{i}"))
    return out


def sun_reed(textures=True, build=True):
    m = Model("sun_reed", "plants")
    m.bone("hull", BODY)
    m.bone("neck1", NECK[0], "hull")
    m.bone("neck2", NECK[1] * 0.5 + NECK[2] * 0.5, "neck1")
    m.bone("flower", NECK[3], "neck2")
    m.bone("sun", FLOWER + FACE * 0.085, "flower")
    m.bone("tip", FLOWER + FACE * 0.20, "flower")
    X = norm(np.cross(V(0, 1, 0), FACE))
    Y = np.cross(FACE, X)
    m.hinges = []
    for k in range(GROUPS):
        a = TAU * (2 * k + 1.0) / 14
        d = X * math.cos(a) + Y * math.sin(a)
        m.bone(f"pt{k}", FLOWER + d * 0.24, "flower")
        m.hinges.append(np.cross(FACE, d))
    for i, x in enumerate((0.24, -0.20, -0.60)):
        m.bone(f"flap{i}.L", (x, 0.05, 3.03), "hull")
    m.bone("tail", (-0.82, 0, 2.94), "hull")
    for i, (x, y, z, long) in enumerate(LAMPS):
        m.bone(f"lamp{i}", (x, y, z), "hull")
    for n, (a, b, c) in LEGS.items():
        m.bone(f"leg{n}.L", a, "hull")
        m.bone(f"shin{n}.L", b, f"leg{n}.L")
        m.bone(f"foot{n}.L", c, f"shin{n}.L")
    m.add(boat(), both(*leg("F")), both(*leg("B")), saddle(), neck(), flower(), lamps())
    import sun_reed_moves
    sun_reed_moves.clips(m)
    if build:
        m.build(textures)
    return m
