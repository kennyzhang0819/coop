"""The Root Mole, painted: a seed that has just sprouted and dug itself out. Two halves of its coat lie on his back like a beetle's
cases, between them stands the sprout, two broad leaves of the owner's. A fat striped drill of a nose, big lit eyes, and hands
like spades that are half of him."""
from brush import *
from model import Model
from plants_brush import *
from plants_kit import V

R = V(1, -1, 1)
NOSE = V(0.23, 0, 0.265)
ARM, WRIST = V(0.10, 0.21, 0.235), V(0.22, 0.365, 0.125)
LEG, HEEL = V(-0.22, 0.17, 0.16), V(-0.24, 0.27, 0.055)
SPROUT = V(-0.05, 0, 0.545)


def body():
    l = [Limb([(-0.33, 0, 0.255), (-0.17, 0, 0.290), (0.03, 0, 0.295), (0.20, 0, 0.275)], [0.175, 0.250, 0.255, 0.195], 0.010, 0.4, 0.11)]
    seg = {"hull": ((-0.3, 0, 0.30), (0.04, 0, 0.30), 0.17), "head": ((0.22, 0, 0.28), (0.32, 0, 0.28), 0.11)}
    for q, s in ((V(1, 1, 1), "L"), (R, "R")):
        l.append(Limb([(ARM + (-0.04, -0.06, 0.02)) * q, (ARM * 0.45 + WRIST * 0.55 + (-0.02, 0.03, 0.05)) * q, WRIST * q], [0.135, 0.120, 0.105], 0.008, 1, 0.09))
        l.append(Limb([(LEG + (0, -0.04, 0.02)) * q, (LEG * 0.5 + HEEL * 0.5 + (0.02, 0.03, 0.01)) * q, HEEL * q, (HEEL + (0.13, 0.03, -0.02)) * q], [0.110, 0.092, 0.066, 0.046], 0.008, 1, 0.06))
        seg[f"arm.{s}"] = ((ARM + (0.02, 0.04, -0.03)) * q, WRIST * q, 0.03)
        seg[f"leg.{s}"] = ((LEG + (0, 0.03, -0.04)) * q, (HEEL + (0.06, 0, -0.03)) * q, 0.03)
    return grown(l, 2000, 0.020, 0.0062, wood("#5d4137", "#412c2d", "#7a5d4c", foot=0.16), cut=lambda x: 0.004 - x[:, 2]).on(follow(seg, 0.022)).set(name="body", dens=0.8)


def coat():
    """The seed's halves: dark, glossy, with a broad pale rim."""
    out = []

    def gloss(c, info):
        d = husk("#5a3430", "#351f28", "#d6b98c", 0.026, lit=1)(c, info)
        t, x = np.clip(c.q[:, 1] / info["long"], 0, 1), c.q[:, 0]
        d["col"] = mix(d["col"], tile(c, "#b98a72"), step(0.034, 0.022, np.abs(x - 0.045)) * step(0.16, 0.24, t) * step(0.56, 0.48, t) * 0.75)      # one light along its back
        return d
    path = [(0.190, 0.110, 0.445), (0.06, 0.170, 0.540), (-0.12, 0.180, 0.548), (-0.31, 0.145, 0.465), (-0.465, 0.070, 0.295)]
    n = [(0.45, 0.75, 1), (0.15, 0.8, 1), (-0.05, 0.8, 1), (-0.5, 0.7, 0.8), (-0.9, 0.4, 0.3)]
    out.append(leaf(path, 0.205, n, cup=1.15, keel=0.02, profile=[0.42, 0.80, 0.97, 1.0, 0.94, 0.76, 0.46, 0.12], thick=0.032, lo=(8, 8), puff=0, skin=gloss).on("coat.L").set(name="coat", dens=1.2).move(0, 0.018, 0.02))
    out = both(*out)
    out.append(limb([(0.16, 0, 0.525), (-0.06, 0, 0.575), (-0.34, 0, 0.500)], [0.020, 0.044, 0.016], (6, 5), (20, 40), amber()).on("hull").set(name="seam"))
    return out


def hands():
    """A spade each: a broad husk, three thick claws before it."""
    o = norm(V(0.25, 0.25, 1))
    f = norm(V(0.92, 0.36, -0.20))
    s = np.cross(o, f)
    out = [leaf([WRIST - f * 0.10 + o * 0.060, WRIST + o * 0.095, WRIST + f * 0.11 + o * 0.070, WRIST + f * 0.20 + o * 0.020], 0.150, [o, o, o, o], cup=0.85, keel=0.1, profile=[0.55, 0.9, 1.0, 0.98, 0.80, 0.45], thick=0.030, lo=(5, 5), puff=0,
                skin=husk("#8a6247", "#553836", "#d6b98c", 0.020)).on("arm.L").set(name="hand", dens=1.2)]
    for k in (-1, 0, 1):
        a = WRIST + s * k * 0.088 + f * 0.05
        d = norm(f + s * k * 0.22)
        out.append(limb([a, a + d * 0.13 + o * 0.022, a + d * (0.25 - 0.03 * abs(k)) - V(0, 0, 0.050)], [0.056, 0.048, 0.0], (6, 4), (28, 36), spike(base=0.20)).on("arm.L").set(name="claw"))
    for y in (-0.036, 0.036):
        a = HEEL + V(0.12, 0.03 + y, -0.010)
        out.append(limb([a, a + (0.05, y * 0.3, 0.008), a + (0.10, y * 0.6, -0.034)], [0.026, 0.022, 0.0], (5, 3), (24, 28), spike(base=0.1)).on("leg.L").set(name="toe"))
    return out


def face():
    prof = [(-0.02, 0.150), (0.02, 0.198, 0.012), (0.11, 0.184), (0.22, 0.134), (0.33, 0.074), (0.42, 0.027), (0.46, 0.0)]
    wind = lambda a, x: np.sin(2 * a + 24 * x)

    def drill(c):
        x = c.q[:, 0]
        a = np.arctan2(c.P[:, 1] - NOSE[1], c.P[:, 2] - NOSE[2])
        w = wind(a, x)
        d = plain(c, mix(tile(c, "#a8492a"), tile(c, "#d9c6a2"), step(-0.12, 0.12, w)), 0.8, edge="#eadcbc", edgy=0.45)
        d["col"] = mix(d["col"], tile(c, "#4e2420"), step(0.30, 0.16, np.abs(w + 0.12)) * 0.8)
        d["h"] = 0.010 * step(-0.3, 0.3, w)
        return d
    out = [lathe(prof, 14, 56, drill, bevel=0.01, flute=lambda a, x, r: r + 0.010 * np.sin(2 * a + 24 * x)).move(*NOSE).on("nose").set(name="nose", dens=1.5, soft=75)]
    for k in range(6):          # a ruff where it joins
        a = TAU * (k + 0.5) / 6
        d = V(0, math.sin(a), math.cos(a))
        out.append(leaf([NOSE + (-0.07, 0, 0) + d * 0.175, NOSE + (0.02, 0, 0) + d * 0.230, NOSE + (0.10, 0, 0) + d * 0.250, NOSE + (0.15, 0, 0) + d * 0.300], 0.105, [d, d, d, norm(d + (-0.4, 0, 0))], cup=0.8, keel=0.1, thick=0.014, lo=(3, 4), puff=0, skin=blade(veins=0.0, rim=0.45)).on("head").set(name="ruff"))

    def eye(c):
        n = norm(c.P - c.P.mean(0))
        k = n @ norm(V(0.55, np.sign(c.P[:, 1].mean()) * 0.35, 0.75))
        d = plain(c, mix(tile(c, "#e07a12"), mix(tile(c, "#ffb63a"), tile(c, "#fff6cc"), step(0.80, 0.90, k)), step(0.15, 0.40, k)), 0.3, edgy=0.0)
        d["emit"][:] = 1.0
        return d
    for q in (1, -1):
        out.append(ball(0.070, 9, 32, eye).scale(1.0, 0.95, 1.1).move(0.205, q * 0.170, 0.435).on("head").set(name="eye", dens=1.8))
        out.append(leaf([(0.275, q * 0.115, 0.505), (0.195, q * 0.175, 0.530), (0.07, q * 0.245, 0.495)], 0.056, [norm(V(0.3, q * 0.4, 1))] * 3, cup=0.8, keel=0.1, profile="petal", thick=0.020, lo=(3, 4), puff=0, skin=husk("#8a6247", "#553836", "#d6b98c", 0.012)).on("head").set(name="brow"))
    return out


def sprout():
    j = SPROUT + V(-0.02, 0, 0.09)
    out = [limb([SPROUT + (0, 0, -0.06), SPROUT + (0, 0, 0.03), j + (0, 0, 0.01)], [0.048, 0.040, 0.034], (6, 3), (24, 36), spike("#8fa35a", "#4f6a3c", 0.4)).on("sprout").set(name="stalk")]
    out += fronds([(tuple(j), (-0.42, 0.90, 0.42), 0.66, 0.235, (-0.1, -0.15, 1), blade(team=1.0, lit=1, veins=0.3), "blade.L", 0.10),
                   (tuple(j), (-0.10, -1.0, 0.42), 0.58, 0.210, (0, 0.15, 1), blade(team=1.0, lit=-1, veins=0.3), "blade.R", 0.10)], "sprout", lo=(6, 6), thick=0.018, dens=1.1)
    # a stub of root for a tail
    out.append(limb([(-0.44, 0, 0.25), (-0.56, 0.02, 0.22), (-0.65, 0.05, 0.28)], [0.055, 0.036, 0.006], (6, 4), (24, 36), spike(base=0.55)).on("tail").set(name="tail"))
    return out


def root_mole(textures=True):
    m = Model("root_mole", "plants", size=512)
    m.zoom = 0.95
    m.bone("hull", (-0.05, 0, 0.28))
    m.bone("head", (0.14, 0, 0.29), "hull")
    m.bone("nose", NOSE, "head")
    m.bone("tip", NOSE + (0.46, 0, 0), "nose")
    m.bone("coat.L", (0.16, 0.07, 0.50), "hull")
    m.bone("sprout", SPROUT - (0, 0, 0.05), "hull")
    m.bone("blade.L", SPROUT + (-0.02, 0, 0.09), "sprout")
    m.bone("tail", (-0.44, 0, 0.25), "hull")
    m.bone("arm.L", ARM, "hull")
    m.bone("leg.L", LEG, "hull")
    m.add(body(), coat(), both(*hands()), face(), sprout())
    import root_mole_motion
    root_mole_motion.clips(m)
    m.build(textures)
    return m
