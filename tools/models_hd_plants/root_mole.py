"""The Root Mole: the gardener's smallest servant, a seed that has just sprouted and dug itself out: two halves of its coat still lie
on his back, and the sprout stands between them. A striped cone of a nose that turns like a drill, spades of root for hands,
two leaves over the back like a sail, and the owner's flower on the rump."""
from model import *
from paint import *
from plants_kit import *
from shapes import *

R = V(1, -1, 1)
NOSE = V(0.31, 0, 0.265)
ARM, WRIST = V(0.17, 0.17, 0.23), V(0.30, 0.285, 0.085)
LEG, HEEL = V(-0.24, 0.15, 0.20), V(-0.27, 0.225, 0.055)


def body():
    l = [Limb([(-0.40, 0, 0.29), (-0.20, 0, 0.325), (0.06, 0, 0.315), (0.31, 0, 0.27)], [0.140, 0.212, 0.200, 0.126], 0.009, 0.6, 0.036, flat=((0, 1, 0), 1.04))]
    seg = {"hull": ((-0.3, 0, 0.30), (0.05, 0, 0.30), 0.16), "head": ((0.24, 0, 0.27), (0.34, 0, 0.27), 0.10)}
    for q, s in ((V(1, 1, 1), "L"), (R, "R")):
        l.append(Limb([(ARM + (-0.03, -0.05, 0.02)) * q, (ARM * 0.45 + WRIST * 0.55 + (-0.02, 0.03, 0.04)) * q, WRIST * q], [0.095, 0.080, 0.062], 0.009, 4, 0.035))
        l.append(Limb([(LEG + (0, -0.04, 0.02)) * q, (LEG * 0.5 + HEEL * 0.5 + (0.02, 0.03, 0.01)) * q, HEEL * q, (HEEL + (0.10, 0.02, -0.03)) * q], [0.092, 0.075, 0.050, 0.030], 0.008, 4, 0.035))
        seg[f"arm.{s}"] = ((ARM + (0.02, 0.03, -0.03)) * q, WRIST * q, 0.02)
        seg[f"leg.{s}"] = ((LEG + (0, 0.03, -0.04)) * q, (HEEL + (0.05, 0, -0.03)) * q, 0.02)
    return grown(l, 2300, 0.018, 0.0062, bark("#74492b", "#2a1610", "#c2935c", moss=0.3), cut=lambda x: 0.004 - x[:, 2]).on(follow(seg, 0.02)).set(name="body", dens=0.8)


def coat():
    """The seed's two halves, polished, a finger apart along the spine; between them it is still warm."""
    out = []
    for q in (1, -1):
        path = [(0.245, q * 0.105, 0.400), (0.10, q * 0.150, 0.500), (-0.12, q * 0.160, 0.525), (-0.33, q * 0.125, 0.455), (-0.47, q * 0.055, 0.320)]
        n = [(0.45, q * 0.75, 1), (0.15, q * 0.8, 1), (-0.05, q * 0.8, 1), (-0.5, q * 0.7, 0.8), (-0.9, q * 0.4, 0.3)]
        out.append(leaf(path, 0.158, n, cup=1.15, keel=0.02, profile=[0.42, 0.80, 0.97, 1.0, 0.94, 0.76, 0.46, 0.12], thick=0.020, lo=(9, 9), puff=0, hi=(90, 110), skin=heartwood("#a5682f", "#54301b", "#e2b872", 0.014)).on("hull").set(name="coat", dens=1.35).move(0, q * 0.012, 0.026))
    out.append(limb([(0.17, 0, 0.500), (-0.04, 0, 0.545), (-0.26, 0, 0.510)], [0.012, 0.026, 0.012], (6, 5), (20, 40), sappy()).on("hull").set(name="seam"))
    return out


def limbs():
    out = []
    # a spade of four claws
    for k, y in enumerate((-0.055, -0.018, 0.020, 0.056)):
        long = (0.13, 0.165, 0.16, 0.125)[k]
        o = WRIST + V(0.01, y, 0.005)
        out.append(thorn([o + (-0.02, 0, 0.01), o + (long * 0.55, y * 0.35, 0.020), o + (long, y * 0.7, -0.072)], 0.026, lo=(5, 4), base=0.15).on("arm.L"))
    out.append(leaf([WRIST + (0.075, 0.0, 0.055), WRIST + (0.0, 0.01, 0.085), ARM * 0.5 + WRIST * 0.5 + (-0.045, 0.05, 0.10), ARM + (-0.10, 0.07, 0.135)], 0.078, [(0.2, 0.2, 1), (0.1, 0.5, 1), (0, 0.8, 0.8), (-0.2, 0.8, 0.8)], cup=1.0, keel=0.15, profile="petal", thick=0.014, lo=(5, 5), puff=0,
                    skin=heartwood("#a8743c", "#6a4022", "#ecca8c", 0.012)).on("arm.L").set(name="guard"))
    for y in (-0.03, 0.03):
        o = HEEL + V(0.09, 0.02 + y, -0.022)
        out.append(thorn([o, o + (0.045, y * 0.3, 0.008), o + (0.085, y * 0.6, -0.026)], 0.016, lo=(5, 3), base=0.1).on("leg.L"))
    return out


def nose():
    out = []
    prof = [(0.0, 0.118), (0.03, 0.132, 0.01), (0.10, 0.122), (0.19, 0.090), (0.28, 0.052), (0.36, 0.018), (0.395, 0.0)]

    def skin(c):
        x = c.q[:, 0]
        a = np.arctan2(c.P[:, 1] - NOSE[1], c.P[:, 2] - NOSE[2])
        w = np.sin(a * 2 + x * 38 + 0.5 * (c.noise(0.05, 2, 8) - 0.5))      # two stripes that wind to the point
        col = mix(np.tile(rgb("#c4521a"), (c.n, 1)), np.tile(rgb("#f4e3c0"), (c.n, 1)), step(-0.25, 0.25, w))
        col = mix(col, np.tile(rgb("#5e2410"), (c.n, 1)), (1 - step(0.0, 0.35, np.abs(w + 0.05))) * 0.75)
        d = plain(c, col * (0.88 + 0.2 * c.noise(0.04, 3, 9))[:, None], 0.35, 0.0, 0.2, edge="#fff3d8", edgy=0.5, dirt=0.4)
        d["h"] = 0.006 * step(-0.4, 0.3, w)
        return d
    p = lathe(prof, 14, 56, skin, bevel=0.01, flute=lambda a, x, r: r + 0.007 * np.sin(2 * a + 38 * x)).move(*NOSE).on("nose").set(name="nose", dens=1.6, soft=75)
    out.append(p)
    # a ruff of sepals where it joins, brows of wood, and two seeds for eyes
    for k in range(7):
        a = TAU * (k + 0.5) / 7
        d = V(0, math.sin(a), math.cos(a))
        out.append(leaf([NOSE + (-0.05, 0, 0) + d * 0.115, NOSE + (0.02, 0, 0) + d * 0.150, NOSE + (0.09, 0, 0) + d * 0.158, NOSE + (0.14, 0, 0) + d * 0.195], 0.062, [d, d, d, d + (-0.4, 0, 0)], cup=0.8, keel=0.1, thick=0.010, lo=(3, 5), hi=(28, 36), veins=4, skin=leafy()).on("head").set(name="ruff"))
    for q in (1, -1):
        out.append(ball(0.040, 8, 28, sappy()).scale(1.0, 0.9, 1.15).move(0.318, q * 0.118, 0.372).on("head").set(name="eye", dens=1.8))
        out.append(leaf([(0.352, q * 0.085, 0.418), (0.29, q * 0.130, 0.436), (0.18, q * 0.190, 0.425)], 0.036, [(0.3, q * 0.5, 1), (0.1, q * 0.6, 1), (0, q * 0.7, 1)], cup=0.8, keel=0.1, profile="petal", thick=0.012, lo=(3, 4), puff=0, hi=(28, 32), skin=heartwood("#8a5a32", line=0.009)).on("head").set(name="brow"))
    return out


def sail():
    """The sprout on his back: a tall leaf and a smaller one."""
    out = []
    base = V(-0.06, 0, 0.545)
    out.append(vine([base + (0, 0, -0.05), base + (-0.01, 0, 0.03), base + (-0.03, 0, 0.09)], 0.034, 0.026, lo=(6, 3)).on("sprout"))
    j = base + V(-0.03, 0, 0.08)
    out.append(leaf([j, j + (-0.09, 0.11, 0.115), j + (-0.21, 0.19, 0.145), j + (-0.38, 0.25, 0.085)], 0.150, [(0.2, -0.5, 1), (-0.1, -0.1, 1), (-0.2, 0.1, 1), (-0.5, 0.3, 1)], cup=0.6, keel=0.14, profile="leaf", thick=0.013, lo=(7, 7), veins=6, puff=0.008, skin=leafy("#4a9a48", "#1d5140", "#a5d65c")).on("sprout").set(name="sail", dens=1.2))
    out.append(leaf([j, j + (0.05, -0.12, 0.100), j + (0.02, -0.24, 0.115), j + (-0.06, -0.36, 0.045)], 0.122, [(0.2, 0.5, 1), (0, 0.1, 1), (0, -0.2, 1), (-0.1, -0.6, 1)], cup=0.6, keel=0.14, profile="leaf", thick=0.013, lo=(5, 7), veins=6, puff=0.007, skin=leafy("#4a9a48", "#1d5140", "#a5d65c")).on("sprout").set(name="sail 2", dens=1.2))
    return out


def rump():
    o = norm(V(-0.72, 0, 0.75))
    at = V(-0.445, 0, 0.440)
    out = blossom(at, 0.215, o, 6, 1.0, turn=0.3, lo=(5, 5), open_=0.22)
    out += blossom(at + o * 0.02, 0.125, o, 5, 1.0, turn=0.8, lo=(3, 4), open_=0.45, heart=False)
    for k in range(5):
        a = k * TAU / 5
        X = norm(np.cross(o, V(0, 1, 0)))
        d = X * math.cos(a) + V(0, 1, 0) * math.sin(a)
        out.append(leaf([at - o * 0.03 + d * 0.05, at - o * 0.015 + d * 0.16, at - o * 0.05 + d * 0.245], 0.065, o, cup=0.5, thick=0.010, lo=(3, 4), hi=(24, 30), veins=4, skin=leafy()))
    return [p.on("flower") for p in out]


def root_mole(textures=True, build=True):
    m = Model("root_mole", "plants", size=512)
    m.bone("hull", (-0.05, 0, 0.28))
    m.bone("head", (0.16, 0, 0.28), "hull")
    m.bone("nose", NOSE, "head")
    m.bone("tip", NOSE + (0.395, 0, 0), "nose")
    m.bone("sprout", (-0.06, 0, 0.50), "hull")
    m.bone("flower", (-0.34, 0, 0.36), "hull")
    m.bone("arm.L", ARM, "hull")
    m.bone("leg.L", LEG, "hull")
    m.add(body(), coat(), both(*limbs()), nose(), sail(), rump())
    import root_mole_moves
    root_mole_moves.clips(m)
    if build:
        m.build(textures)
    return m
