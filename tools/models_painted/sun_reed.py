"""The Sun Reed, painted: a sunflower that wades like a heron. Four dark arched reeds as tall as a house, a seed boat between them
under broad leaves of the owner's, and on a bent neck a golden flower as wide as the whole unit, with a small sun for its heart."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

R = V(1, -1, 1)
BODY = V(-0.10, 0, 2.70)
LEGS = {"F": (V(0.30, 0.22, 2.70), V(0.84, 0.74, 2.62), V(0.86, 0.72, 0.15)), "B": (V(-0.52, 0.22, 2.70), V(-1.04, 0.74, 2.58), V(-1.02, 0.72, 0.15))}
NECK = [V(0.54, 0, 2.72), V(0.70, 0, 2.98), V(0.70, 0, 3.32), V(0.52, 0, 3.60)]
FACE = norm(V(1.0, 0, 0.92))
FLOWER = NECK[3] + FACE * 0.12
PETALS = 11
FLAPS = [(0.16, 0.34, 0.33), (-0.34, -0.14, 0.33)]
LAMPS = [(-0.44, 0.12, 2.48, 0.46), (0.06, -0.12, 2.46, 0.62)]
X = norm(np.cross(V(0, 1, 0), FACE))       # downward in the flower's plane
Y = np.cross(FACE, X)


def reed(c):
    """Dark stalks that turn green to the top, with pale knots: the feet belong to the mud."""
    s = c.q[:, 0]
    u = (s / 0.40) % 1.0
    k = step(0.9, 2.5, c.P[:, 2] + 0.5 * hand(c.P, 0.3, 3))
    a = mix(tile(c, "#40303a"), tile(c, "#59683a"), k)
    a = a * (0.90 + 0.20 * step(-0.1, 0.3, np.sin(c.q[:, 2] * TAU + 0.6)))[:, None]
    knot = np.exp(-((u - 0.5) / 0.05) ** 2)
    a = mix(a, tile(c, "#b79f6c"), step(0.35, 0.6, knot) * 0.8)
    a = mix(a, a * 0.6, step(0.56, 0.60, u) * step(0.74, 0.62, u))
    d = plain(c, a, 0.85, edge="#a8a36a", edgy=0.3)
    d["h"] = 0.014 * knot
    return d


def boat():
    l = [Limb([(-0.96, 0, 2.80), (-0.62, 0, 2.72), (-0.12, 0, 2.68), (0.36, 0, 2.72), (0.62, 0, 2.82)], [0.07, 0.24, 0.33, 0.25, 0.12], 0.030, 1.0, 0.13, flat=((0, 0, 1), 0.92))]
    seg = {"hull": ((-0.7, 0, 2.72), (0.40, 0, 2.72), 0.22)}
    for n, (a, b, c) in LEGS.items():
        for q, s in ((V(1, 1, 1), "L"), (R, "R")):
            l.append(Limb([(a + (0, -0.12, -0.02)) * q, (a + (0, 0.02, 0.0)) * q, (a * 0.66 + b * 0.34 + (0, 0, 0.05)) * q], [0.20, 0.175, 0.125], 0.020, 1.5, 0.11))
            seg[f"leg{n}.{s}"] = ((a * 0.85 + b * 0.15) * q, (a * 0.6 + b * 0.4) * q, 0.10)
    l.append(Limb(NECK[:2], [0.17, 0.11], 0.014, 1.5, 0.09))
    seg["neck1"] = (NECK[0] + (0.10, 0, 0.03), NECK[1], 0.02)
    return [grown(l, 1700, 0.035, 0.0105, wood()).on(follow(seg, 0.05)).set(name="boat", dens=0.8, reach=0.07)]


def leg(n):
    a, b, c = LEGS[n]
    sx = 1 if n == "F" else -1
    f = norm(V(sx * 0.7, 0.7, 0))
    out = [limb([a * 0.72 + b * 0.28 + (0, 0, 0.02), a * 0.35 + b * 0.65 + (0, 0, 0.09), b], [0.118, 0.110, 0.105], (8, 4), (40, 80), reed).on(f"leg{n}.L").set(soft=80, name="reed")]
    low = [b, b * 0.80 + c * 0.20 + f * 0.085, b * 0.45 + c * 0.55 + f * 0.030, c + (0, 0, 0.06)]
    out.append(limb(low, [0.108, 0.098, 0.074, 0.088], (8, 8), (40, 220), reed).on(f"shin{n}.L").set(soft=80, name="stilt", dens=0.9))
    # one big husk over the knee, its point up
    out.append(leaf([b + (0, 0, -0.62) + f * 0.145, b + (0, 0, -0.26) + f * 0.215, b + (0, 0, 0.04) + f * 0.175, b + (0, 0, 0.30) + f * 0.27], 0.205, [f, f, norm(f + (0, 0, 0.5)), norm(f + (0, 0, 0.2))], cup=1.0, keel=0.16, profile=[0.30, 0.75, 1.0, 1.0, 0.85, 0.6, 0.3, 0.0], thick=0.034,
                    lo=(5, 6), puff=0, skin=husk(line=0.026, lit=sx)).on(f"shin{n}.L").set(name="knee husk", dens=1.0))
    # the foot: three toes before, one behind
    l = [Limb([c + (0, 0, 0.20), c + (0, 0, -0.02)], [0.088, 0.105], 0.010, 1, 0.08)]
    for ang, long in ((0.1, 0.40), (1.15, 0.34), (-0.95, 0.34), (2.9, 0.28)):
        e = V(math.cos(ang) * sx, math.sin(ang), 0)
        o = V(c[0], c[1], 0)
        l.append(Limb([o + (0, 0, 0.16), o + e * long * 0.5 + (0, 0, 0.125), o + e * long + (0, 0, 0.040)], [0.085, 0.062, 0.032], 0.010, 1, 0.08))
        out.append(limb([o + e * (long - 0.04) + (0, 0, 0.055), o + e * (long + 0.06) + (0, 0, 0.048), o + e * (long + 0.16) + (0, 0, 0.004)], [0.042, 0.034, 0.0], (5, 3), (24, 28), spike(base=0.1)).on(f"foot{n}.L").set(name="claw"))
    out.append(grown(l, 380, 0.022, 0.008, wood("#40303a", "#241a24", "#7d6a5c"), cut=lambda x: 0.004 - x[:, 2]).on(f"foot{n}.L").set(name="foot", dens=0.8))
    return out


def saddle():
    """Two broad leaves of the owner's a side and one over the stern; a dark green one looks out between them."""
    out = []
    for q, lit in ((1, 1), (-1, -1)):
        s = "L" if q > 0 else "R"
        for i, (x, lean, w) in enumerate(FLAPS):
            out += fronds([((x, q * 0.05, 3.02), (lean, q * 1.0, 0.10), 0.98, w, (0, q * 0.25, 1), blade(team=1.0, lit=lit), f"flap{i}.{s}", 0.44)], "saddle", lo=(6, 7))
        out += fronds([((-0.10, q * 0.12, 2.92), (0.05, q * 1.0, 0.0), 0.86, 0.20, (0, q * 0.4, 1), blade(lit=lit), f"flap1.{s}", 0.52)], "under")
    out += fronds([((-0.66, 0, 2.98), (-1.0, 0, 0.28), 0.84, 0.28, (-0.2, 0, 1), blade(team=1.0), "tail", 0.40)], "stern", lo=(6, 7))
    for q in (1, -1):
        out += fronds([((-0.70, q * 0.06, 2.92), (-0.85, q * 0.55, 0.12), 0.74, 0.17, (-0.2, 0, 1), blade(lit=q), "tail", 0.42)], "stern under")
    return out


def golden(dark, base, tip):
    def skin(c, info):
        d = blade(base, dark, tip, veins=0.0, rim=0.45, root=0.85)(c, info)
        t = np.clip(c.q[:, 1] / info["long"], 0, 1)
        d["col"] = mix(d["col"], tile(c, "#8a3510"), step(0.36, 0.10, t) * 0.7)
        return d
    return skin


def flower():
    out = []
    at = lambda a, r, h: FLOWER + (X * math.cos(a) + Y * math.sin(a)) * r + FACE * h
    way = lambda a: X * math.cos(a) + Y * math.sin(a)
    for k in range(PETALS):
        for row, (off, r0, long, w, h, skin) in enumerate(((0.5, 0.30, 1.08, 0.215, -0.03, golden("#8a3a0c", "#b5600f", "#cc8420")), (0.0, 0.28, 0.84, 0.185, 0.05, golden("#b9610c", "#dd9a1e", "#ecc255")))):
            a = TAU * (k + off) / PETALS
            d = way(a)
            p = [at(a, r0, h), at(a, r0 + (long - r0) * 0.35, h + 0.085), at(a, r0 + (long - r0) * 0.72, h + 0.085), at(a, long, h - 0.02 - 0.05 * (k % 2))]
            out.append(leaf(p, w, [FACE, FACE - d * 0.1, norm(FACE + d * 0.25), norm(FACE + d * 0.5)], cup=0.55, keel=0.16, profile="petal", thick=0.020, lo=(5, 5), puff=0, skin=skin).on(f"pt{k}").set(name="petal", dens=1.0))
    for k in range(7):          # behind it the sepals, the owner's: from the back one sees nothing else
        a = TAU * (k + 0.5) / 7
        d = way(a)
        p = [at(a, 0.06, -0.20), at(a, 0.28, -0.17), at(a, 0.56, -0.15), at(a, 0.80, -0.20)]
        out.append(leaf(p, 0.21, [-FACE + d * 0.3, -FACE + d * 0.2, -FACE, -FACE], cup=0.5, keel=0.12, profile="broad", thick=0.018, lo=(4, 5), puff=0, skin=blade(team=1.0)).on("flower").set(name="sepal"))

    def seeds(c):
        w = c.P - FLOWER
        x, y = w @ X, w @ Y
        r, a = np.hypot(x, y), np.arctan2(y, x)
        k = np.maximum(np.cos(13 * a + 15 * r), 0) * np.maximum(np.cos(-13 * a + 15 * r), 0)       # big seeds in crossing spirals
        d = plain(c, mix(tile(c, "#3c2018"), tile(c, "#8a4a1e"), step(0.10, 0.25, k)), 0.85, edge="#d89a4a", edgy=0.5)
        d["col"] = mix(d["col"], tile(c, "#d98a24"), step(0.315, 0.345, r) * 0.8)
        d["h"] = 0.014 * np.sqrt(k)
        hot = step(0.225, 0.185, r) * (w @ FACE > 0)
        d["emit"] = hot
        d["col"] = mix(d["col"], tile(c, "#ff8a18"), hot)
        return d
    out.append(lathe([(-0.20, 0.06), (-0.17, 0.24), (-0.03, 0.400, 0.02), (0.060, 0.380, 0.02), (0.105, 0.28), (0.09, 0.16), (0.07, 0.0)], 18, 72, seeds, bevel=0.01).aim(FACE, (0, 1, 0), FLOWER).on("flower").set(name="disc", dens=1.3))
    out.append(ball(0.180, 12, 40, amber("#fff6c8", "#ffa726", by=lambda c: norm(c.P - (FLOWER + FACE * 0.06)) @ FACE - 0.1)).scale(0.62, 1, 1).aim(FACE, (0, 1, 0), FLOWER + FACE * 0.095).on("sun").set(name="sun", dens=1.2, alone=True))
    return out


def neck():
    def skin(c):
        u = (c.q[:, 0] / 0.22) % 1.0
        a = mix(tile(c, "#4b5a34"), tile(c, "#7d8c48"), step(0.0, 0.5, np.sin(c.q[:, 2] * TAU)))
        return plain(c, mix(a, tile(c, "#b79f6c"), np.exp(-((u - 0.5) / 0.09) ** 2) * 0.6), 0.85, edgy=0.3)
    out = [limb([NECK[0] + (0.10, 0, 0.03), NECK[1], NECK[2], NECK[3] + FACE * -0.06], [0.120, 0.112, 0.098, 0.115], (8, 9), (44, 120), skin, up=(0, 1, 0)).on(chain(["neck1", "neck2", "nape"], [NECK[0], NECK[1] * 0.5 + NECK[2] * 0.5, NECK[3], NECK[3] + FACE * 0.1])).set(name="neck", soft=80)]
    for q in (1, -1):
        out += fronds([(tuple(NECK[1] + (-0.02, q * 0.07, 0.02)), (0.45, q * 0.9, 0.25), 0.58, 0.16, (0.1, 0, 1), blade(lit=q), "neck1", 0.26)], "neck leaf")
    return out


def lamps():
    out = []
    for i, (x, y, z, long) in enumerate(LAMPS):
        out.append(limb([(x, y, z), (x + 0.02, y, z - long * 0.5), (x, y, z - long)], [0.030, 0.026, 0.022], (5, 4), (24, 50), reed).on(f"lamp{i}").set(name="thread"))
        out.append(ball(0.125, 10, 32, amber(by=lambda c: 0.6 + 0.5 * c.N[:, 2])).scale(0.85, 0.85, 1.25).move(x, y, z - long - 0.11).on(f"lamp{i}").set(name="lamp"))
        for k in range(3):
            d = V(math.cos(k * TAU / 3), math.sin(k * TAU / 3), 0)
            c = V(x, y, z - long)
            out.append(leaf([c + d * 0.02 + (0, 0, 0.06), c + d * 0.115 + (0, 0, 0.0), c + d * 0.150 + (0, 0, -0.14)], 0.085, [norm(d + (0, 0, 1)), d, d], cup=0.7, thick=0.014, lo=(3, 4), hi=(24, 28), puff=0, skin=blade(veins=0.0)).on(f"lamp{i}").set(name="cap"))
    return out


def sun_reed(textures=True):
    m = Model("sun_reed", "plants")
    m.bone("hull", BODY)
    m.bone("turret", (0.58, 0, 2.80), "hull")
    m.bone("neck1", NECK[0], "turret")
    m.bone("neck2", NECK[1] * 0.5 + NECK[2] * 0.5, "neck1")
    m.bone("nape", NECK[3], "neck2")
    m.bone("flower", NECK[3], "nape")
    m.bone("sun", FLOWER + FACE * 0.095, "flower")
    m.bone("tip", FLOWER + FACE * 0.24, "flower")
    m.hinges = []
    for k in range(PETALS):
        a = TAU * (k + 0.25) / PETALS
        d = X * math.cos(a) + Y * math.sin(a)
        m.bone(f"pt{k}", FLOWER + d * 0.30, "flower")
        m.hinges.append(np.cross(FACE, d))
    for i, (x, *_) in enumerate(FLAPS):
        m.bone(f"flap{i}.L", (x, 0.06, 3.0), "hull")
    m.bone("tail", (-0.68, 0, 2.94), "hull")
    for i, (x, y, z, long) in enumerate(LAMPS):
        m.bone(f"lamp{i}", (x, y, z), "hull")
    for n, (a, b, c) in LEGS.items():
        m.bone(f"leg{n}.L", a, "hull")
        m.bone(f"shin{n}.L", b, f"leg{n}.L")
        m.bone(f"foot{n}.L", c, f"shin{n}.L")
    m.add(boat(), both(*leg("F")), both(*leg("B")), saddle(), neck(), flower(), lamps())
    import sun_reed_motion
    sun_reed_motion.clips(m)
    m.build(textures)
    return m
