"""The Bramble Strider: a hunting cat that the briars wove. Canes wind round its body, pale thorns stand along its back, a skull of
dead wood looks out of a ruff of the owner's leaves, and its tail is a cane that arches over it and throws the thorns. To blink it
rolls itself into a tumbleweed."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V, chain

CANE, CANE_DARK, CANE_PALE = "#46312c", "#1a1214", "#8c6a52"
BONE, BONE_DARK = "#cdbfa6", "#6b5350"
MINT, MINT_CORE = "#3ff0a8", "#effff6"
SPINE = [V(-0.60, 0, 0.80), V(-0.36, 0, 0.86), V(-0.04, 0, 0.84), V(0.28, 0, 0.90), V(0.54, 0, 0.98), V(0.70, 0, 1.04)]
ROUND = [0.13, 0.215, 0.185, 0.240, 0.165, 0.11]
HEAD = V(0.84, 0, 1.06)
LEGS = {"F": (V(0.34, 0.20, 0.86), V(0.22, 0.285, 0.46), V(0.38, 0.27, 0.085)), "B": (V(-0.40, 0.18, 0.82), V(-0.20, 0.30, 0.50), V(-0.50, 0.28, 0.085))}
TAIL = [V(-0.58, 0, 0.84), V(-0.86, 0, 0.98), V(-1.02, 0, 1.26), V(-0.90, 0, 1.56), V(-0.60, 0, 1.70), V(-0.30, 0, 1.66)]


def _at(t):
    t = min(max(t, 0), 1) * (len(SPINE) - 1)
    i = min(int(t), len(SPINE) - 2)
    f = t - i
    f = f * f * (3 - 2 * f) * 0.5 + f * 0.5
    return SPINE[i] * (1 - f) + SPINE[i + 1] * f, ROUND[i] * (1 - f) + ROUND[i + 1] * f


def body():
    back = chain(["hips", "chest", "neck"], [SPINE[0], V(-0.02, 0, 0.85), V(0.50, 0, 0.97), SPINE[-1]])
    out = [limb(SPINE, [r * 0.80 for r in ROUND], (8, 9), (36, 90), lambda c: plain(c, mix(tile(c, "#140d14"), tile(c, CANE_DARK), step(0.0, 0.5, c.N[:, 2])), 0.9, edgy=0.0)).on(back).set(name="inside", dens=0.5)]
    l = []
    for k in range(5):
        w = 1 if k < 3 else -1
        pts, rad = [], []
        for i in range(10):
            t = i / 9
            p, r = _at(t)
            a = TAU * (k / (3 if k < 3 else 2) + 0.12 * (k > 2)) + w * TAU * 0.85 * t
            pts.append(p + V(0, math.cos(a), math.sin(a)) * r * (0.90 if k < 3 else 0.97))
            rad.append((0.072 if k < 3 else 0.055) * (1 - 0.35 * abs(2 * t - 1) ** 2))
        l.append(Limb(pts, [r * 1.12 for r in rad], 0.008, 0.6, 0.06))
    out.append(grown(l, 2100, 0.012, 0.0105, wood(CANE, CANE_DARK, CANE_PALE)).on(back).set(name="canes", dens=0.85, reach=0.06))
    for i, (x, z, l) in enumerate(((-0.46, 1.06, 0.18), (-0.27, 1.10, 0.23), (-0.07, 1.05, 0.22), (0.13, 1.09, 0.25), (0.32, 1.13, 0.22))):
        o = V(x, 0.045 * (-1) ** i, z - 0.05)
        out.append(limb([o, o + (-0.04, 0.03 * (-1) ** i, l * 0.75), o + (-0.16, 0.05 * (-1) ** i, l * 1.3)], [0.060, 0.042, 0.0], (6, 4), (22, 40), spike(DEAD, CANE_DARK, 0.28)).on(back).set(name="thorn", dens=0.8))
    return out


def leaves():
    rows = []
    for q in (1, -1):
        for i, (ang, l, w) in enumerate(((20, 0.44, 0.125), (62, 0.47, 0.135), (106, 0.40, 0.12))):
            a = math.radians(ang)
            d = V(-0.62, math.sin(a) * q * 0.9, math.cos(a) * 0.62)
            rows.append((V(0.56, 0.10 * math.sin(a) * q, 1.00 + 0.10 * math.cos(a)), d, l, w, norm(V(0.5, math.sin(a) * q * 0.7, 0.35 + math.cos(a))), blade(team=1.0, rim=0.8, lit=q if i % 2 else -q), f"ruff{i}.{'L' if q > 0 else 'R'}", 0.07))
        rows.append(((0.02, 0.05 * q, 1.055), (-0.30, 0.95 * q, 0.05), 0.47, 0.165, (0, 0.35 * q, 1), blade(team=1.0, rim=0.8, lit=-q), "flap.L" if q > 0 else "flap.R", 0.20))
        rows.append(((-0.26, 0.05 * q, 1.06), (-0.55, 0.85 * q, 0.05), 0.42, 0.145, (0, 0.35 * q, 1), blade(team=1.0, rim=0.8, lit=q), "flap.L" if q > 0 else "flap.R", 0.18))
    return fronds(rows, "leaf", 1.0, cup=0.45, lo=(4, 5))


def head():
    H = HEAD

    def skull(c):
        p = c.P - H
        y = np.abs(p[:, 1])
        a = mix(tile(c, BONE_DARK), tile(c, BONE), step(-0.35, -0.05, c.N[:, 2] + 0.25 * hand(c.P, 0.12, 3)))
        g = np.sin(p[:, 1] / 0.011 + 3 * np.sin(p[:, 0] * 9))
        a = a * (1 - 0.14 * step(0.6, 0.9, g))[:, None]
        e = np.maximum(np.abs(p[:, 0] - 0.095 + 0.6 * (y - 0.08)) / 0.075, np.abs(p[:, 2] - 0.045 - 0.55 * (y - 0.08)) / 0.034)
        pit = step(1.5, 1.15, e) * step(0.02, 0.05, y)
        lit = step(0.95, 0.75, e) * step(0.03, 0.06, y)
        nose = step(0.030, 0.020, np.hypot((p[:, 0] - 0.33) * 0.7, y - 0.030)) * step(-0.05, 0.0, p[:, 2] + 0.03)
        a = mix(a, tile(c, "#1a1016"), np.maximum(pit, nose))
        d = plain(c, a, 0.7, edge="#e6dcc8", edgy=0.45)
        d["emit"] = lit
        d["col"] = mix(d["col"], mix(tile(c, MINT), tile(c, MINT_CORE), step(0.55, 0.30, e)), lit)
        return d
    l = [Limb([H + (-0.10, 0, 0.02), H + (0.06, 0, 0.03)], [0.135, 0.125], 0.0, 0, 0.1), Limb([H + (0.06, 0, 0.0), H + (0.22, 0, -0.03), H + (0.36, 0, -0.075)], [0.105, 0.075, 0.050], 0.0, 0, 0.1),
         Limb([H + (-0.04, 0.09, 0.0), H + (0.10, 0.10, -0.015)], [0.06, 0.045], 0.0, 0, 0.1), Limb([H + (-0.04, -0.09, 0.0), H + (0.10, -0.10, -0.015)], [0.06, 0.045], 0.0, 0, 0.1)]
    out = [grown(l, 620, 0.022, 0.0085, skull).on("head").set(name="skull", dens=1.9, reach=0.04)]
    jaw = [H + (0.0, 0, -0.09), H + (0.16, 0, -0.115), H + (0.31, 0, -0.145)]
    out.append(limb(jaw, [0.066, 0.050, 0.022], (7, 6), (28, 50), spike(BONE, CANE_DARK, 0.15)).on("jaw").set(name="jaw", dens=1.2))
    horns = []
    for a, b, r in (((-0.04, 0.085, 0.10), ((-0.20, 0.06, 0.13), (-0.44, 0.10, 0.17)), 0.046), ((-0.02, 0.125, 0.02), ((-0.16, 0.10, 0.03), (-0.31, 0.19, 0.06)), 0.036)):
        o = H + a
        horns.append(limb([o, o + b[0], o + b[1]], [r, r * 0.72, 0.0], (6, 6), (22, 60), spike(BONE, CANE, 0.30)).on("ear.L").set(name="ear", dens=1.0))
    for x in (0.16, 0.24, 0.31):
        o = H + (x, 0.045 - 0.05 * (x - 0.16), -0.060 - 0.16 * (x - 0.16))
        horns.append(limb([o, o + (0.005, 0.004, -0.035), o + (0.0, 0, -0.068)], [0.017, 0.012, 0.0], (4, 2), (12, 14), spike("#efe6d2", BONE, 0.1)).on("head").set(name="tooth", dens=0.9))
    return out + both(*horns)


def legs():
    out = []
    for n, (a, b, c) in LEGS.items():
        f = 1 if n == "F" else -1
        l = [Limb([a, a * 0.5 + b * 0.5 + (-0.02 * f, 0.02, 0), b], [0.125 if n == "B" else 0.110, 0.088, 0.058], 0.010, 1.5, 0.06),
             Limb([b, b * 0.5 + c * 0.5 + (-0.025, 0, 0), c + (0, 0, 0.02)], [0.060, 0.046, 0.050], 0.008, -1.5, 0.05), Limb([c, c + (0.11, 0, -0.022)], [0.062, 0.054], 0.006, 0, 0.05)]
        out.append(grown(l, 520, 0.022, 0.0090, wood(CANE, CANE_DARK, CANE_PALE)).on(chain([f"thigh{n}.L", f"shin{n}.L", f"paw{n}.L"], [a, b, c + (0, 0, 0.02), c + (0.16, 0, -0.02)])).set(name="leg", dens=0.85, reach=0.05))
        for y in (-0.045, 0.0, 0.045):
            o = c + (0.14, y, -0.035)
            out.append(limb([o, o + (0.06, y * 0.4, 0.010), o + (0.125, y * 0.7, -0.046)], [0.027, 0.021, 0.0], (5, 3), (16, 24), spike(BONE, CANE_DARK, 0.2)).on(f"paw{n}.L").set(name="claw", dens=0.9))
        o = b + (-0.03, 0.03, 0.03)     # a thorn at each elbow
        out.append(limb([o, o + (-0.09 * f - 0.02, 0.05, 0.05), o + (-0.17 * f - 0.02, 0.06, 0.12)], [0.040, 0.027, 0.0], (5, 3), (18, 24), spike(DEAD, CANE_DARK, 0.3)).on(f"thigh{n}.L").set(name="thorn", dens=0.7))
    return both(*out)


def tail():
    hang = chain(["tail0", "tail1", "tail2", "tail3"], [TAIL[0], TAIL[1] * 0.5 + TAIL[2] * 0.5, TAIL[3], TAIL[4], TAIL[5]])
    out = [grown([Limb(TAIL, [0.095, 0.078, 0.066, 0.056, 0.048, 0.046], 0.008, 2.0, 0.06)], 640, 0.02, 0.0090, wood(CANE, CANE_DARK, CANE_PALE)).on(hang).set(name="tail", dens=0.95, reach=0.05)]
    for i, (t, l) in enumerate(((1, 0.15), (2, 0.16), (3, 0.15), (4, 0.11))):
        o = TAIL[t]
        d = norm(TAIL[min(t + 1, 5)] - TAIL[t - 1])
        n = V(-d[2], 0, d[0]) * 1.0
        n = n if (o - V(-0.55, 0, 1.25)) @ n > 0 else -n
        out.append(limb([o, o + n * l * 0.6 - d * 0.03, o + n * l - d * 0.09], [0.040, 0.026, 0.0], (5, 3), (18, 24), spike(DEAD, CANE_DARK, 0.3)).on(hang).set(name="thorn", dens=0.7))
    # the bud that throws: four thorn petals round a light
    o = TAIL[5]
    d = norm(V(0.95, 0, -0.18))
    u = V(0, 1, 0)
    w = np.cross(d, u)
    for k in range(4):
        a = TAU * (k + 0.5) / 4
        e = u * math.cos(a) + w * math.sin(a)
        p = [o + e * 0.030, o + e * 0.085 + d * 0.08, o + e * 0.075 + d * 0.18, o + e * 0.015 + d * 0.30]
        out.append(leaf(p, 0.070, [e] * 4, cup=0.7, keel=0.1, profile="broad", thick=0.018, lo=(4, 5), puff=0, hi=(30, 44), skin=husk("#8a6a5a", CANE_DARK, BONE, 0.012)).on(f"barb{k}").set(name="barb", dens=1.0))
    out.append(ball(0.062, 8, 28, amber(MINT_CORE, MINT, by=lambda c: 0.5 + 0.5 * (c.N @ d))).move(*(o + d * 0.09)).on("tail3").set(name="light", dens=1.0))
    return out


def bramble(textures=True):
    m = Model("bramble", "plants")
    m.hinges = {}
    m.bone("hips", (-0.38, 0, 0.84))
    m.bone("chest", (-0.02, 0, 0.85), "hips")
    m.bone("neck", (0.50, 0, 0.96), "chest")
    m.bone("head", HEAD + (-0.12, 0, 0.0), "neck")
    m.bone("jaw", HEAD + (-0.02, 0, -0.08), "head")
    m.bone("ear.L", HEAD + (-0.03, 0.09, 0.07), "head")
    for q, s in ((1, "L"), (-1, "R")):
        for i, ang in enumerate((20, 62, 106)):
            a = math.radians(ang)
            m.bone(f"ruff{i}.{s}", (0.56, 0.10 * math.sin(a) * q, 1.00 + 0.10 * math.cos(a)), "neck")
            n = norm(V(0.5, math.sin(a) * q * 0.7, 0.35 + math.cos(a)))
            m.hinges[f"ruff{i}.{s}"] = np.cross(V(-0.62, math.sin(a) * q * 0.9, math.cos(a) * 0.62), n)     # + lifts
        m.bone(f"flap.{s}", (-0.10, 0.05 * q, 1.05), "chest")
    for n, (a, b, c) in LEGS.items():
        up = "chest" if n == "F" else "hips"
        m.bone(f"thigh{n}.L", a, up)
        m.bone(f"shin{n}.L", b, f"thigh{n}.L")
        m.bone(f"paw{n}.L", c, f"shin{n}.L")
    at = [TAIL[0], TAIL[1] * 0.5 + TAIL[2] * 0.5, TAIL[3], TAIL[4]]
    for i, p in enumerate(at):
        m.bone(f"tail{i}", p, f"tail{i - 1}" if i else "hips")
    d = norm(V(0.95, 0, -0.18))
    for k in range(4):
        a = TAU * (k + 0.5) / 4
        e = V(0, 1, 0) * math.cos(a) + np.cross(d, V(0, 1, 0)) * math.sin(a)
        m.bone(f"barb{k}", TAIL[5] + e * 0.03, "tail3")
        m.hinges[f"barb{k}"] = np.cross(d, e)       # + opens
    m.bone("tip", TAIL[5] + d * 0.24, "tail3")
    m.add(body(), leaves(), head(), legs(), tail())
    import bramble_motion
    bramble_motion.clips(m)
    m.build(textures)
    return m
