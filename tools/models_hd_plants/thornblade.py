"""The Thornblade: a knight grown, not made. A cloven seed for a helm, lit from within, under two horns that sweep back;
a mantle of the owner's leaves; and a leaf of light as long as he is tall."""
from model import *
from paint import *
from plants_kit import *
from shapes import *

HIP, KNEE, ANKLE = V(-0.02, 0.105, 0.70), V(0.10, 0.165, 0.42), V(-0.05, 0.175, 0.13)
SHOULDER, ELBOW, WRIST = V(-0.02, 0.235, 1.10), V(-0.10, 0.36, 0.88), V(0.09, 0.40, 0.74)
NECK, CHEST = V(0.0, 0, 1.16), V(-0.02, 0, 0.80)
FORE = norm(WRIST - ELBOW)
R = V(1, -1, 1)
# the blade at rest lies along the right forearm's own way; clips aim it
BLADE = 1.12
AT = WRIST * R + FORE * R * 0.07


def body():
    l = []
    for q in (V(1, 1, 1), R):
        l.append(Limb([(HIP + (0.0, -0.02, 0.05)) * q, (HIP * 0.6 + KNEE * 0.4 + (0.05, 0.012, 0)) * q, KNEE * q], [0.098, 0.104, 0.064], 0.020, 5))
        l.append(Limb([(KNEE + (0.012, 0, 0.02)) * q, (KNEE * 0.62 + ANKLE * 0.38 + (-0.035, 0, 0)) * q, (ANKLE + (0, 0, 0)) * q], [0.064, 0.072, 0.044], 0.017, -6))
        # toes of root
        for a, long, w in ((0.32, 0.19, 0.032), (-0.42, 0.18, 0.030), (2.9, 0.13, 0.026)):
            d = V(math.cos(a), math.sin(a), 0)
            l.append(Limb([(ANKLE + (0, 0, 0.02)) * q, (V(ANKLE[0], ANKLE[1], 0) + d * long * 0.45 + (0, 0, 0.075)) * q, (V(ANKLE[0], ANKLE[1], 0) + d * long * 0.9 + (0, 0, 0.028)) * q], [0.042, w * 1.2, 0.020], 0.010, 4, 0.035))
        l.append(Limb([(SHOULDER + (0, -0.05, 0.0)) * q, (SHOULDER * 0.45 + ELBOW * 0.55 + (-0.012, 0.012, 0)) * q, ELBOW * q], [0.085, 0.074, 0.054], 0.017, 6))
        l.append(Limb([ELBOW * q, (ELBOW * 0.55 + WRIST * 0.45) * q, (WRIST + FORE * 0.05) * q], [0.056, 0.076, 0.050], 0.017, -7))
    # the trunk: three strands wound round one another, a waist one could close two hands round
    l.append(Limb([(-0.02, 0, 0.66), (0.01, 0, 0.80), (-0.02, 0, 0.98), (-0.02, 0, 1.12)], [0.115, 0.090, 0.165, 0.120], 0.020, 3, flat=((1, 0, 0), 0.80)))
    for k in range(3):
        a = [k * TAU / 3 + t * 2.6 for t in (0, 0.5, 1)]
        l.append(Limb([(0.075 * math.cos(a[0]) - 0.02, 0.10 * math.sin(a[0]), 0.66), (0.066 * math.cos(a[1]), 0.07 * math.sin(a[1]), 0.81), (0.09 * math.cos(a[2]) - 0.02, 0.13 * math.sin(a[2]), 1.0)], [0.042, 0.036, 0.036], 0.010, 6))
    l.append(Limb([(-0.03, -0.2, 1.09), (-0.05, 0, 1.13), (-0.03, 0.2, 1.09)], [0.07, 0.085, 0.07], 0.012, 5))
    l.append(Limb([(-0.03, 0, 1.12), (0.01, 0, 1.22)], [0.06, 0.055], 0.008, 8))
    b = {"hips": ((-0.02, 0, 0.64), (0.0, 0, 0.78), 0.05), "chest": ((-0.01, 0, 0.88), (-0.03, 0, 1.12), 0.10), "head": ((0.01, 0, 1.23), (0.03, 0, 1.35), 0.0)}
    for s, q in (("L", V(1, 1, 1)), ("R", R)):
        b[f"thigh.{s}"] = ((HIP + (0.015, 0.01, -0.05)) * q, KNEE * q, 0.03)
        b[f"shin.{s}"] = (KNEE * q, ANKLE * q, 0.02)
        b[f"foot.{s}"] = ((ANKLE + (0, 0, -0.06)) * q, (ANKLE + (0.03, 0, -0.10)) * q, 0.03)
        b[f"arm.{s}"] = ((SHOULDER + (0, 0.02, 0)) * q, ELBOW * q, 0.0)
        b[f"fore.{s}"] = (ELBOW * q, WRIST * q, 0.0)
    floor = lambda x: 0.004 - x[:, 2]
    return grown(l, 2700, 0.022, 0.0085, bark(moss=0.5, sap=0.9), cut=floor).on(follow(b, 0.028)).set(name="body", dens=0.8)


def claws():
    out = []
    for a, long in ((0.32, 0.19), (-0.42, 0.18), (2.9, 0.13)):
        d = V(math.cos(a), math.sin(a), 0)
        o = V(ANKLE[0], ANKLE[1], 0)
        out.append(thorn([o + d * long * 0.78 + (0, 0, 0.038), o + d * (long + 0.02) + (0, 0, 0.034), o + d * (long + 0.075) + (0, 0, 0.004)], 0.022, lo=(5, 3), base=0.12).on("foot.L"))
    return out


def hand(shut):
    """Fingers of root: round the hilt, or half open with claws."""
    f = FORE
    up = norm(np.cross(V(0, 1, 0), f))
    side = np.cross(f, up)
    k = 1.2
    l = [Limb([WRIST, WRIST + f * 0.08], [0.044, 0.056], 0.007, 4)]
    tips = []
    for i, z in enumerate((-0.044, -0.015, 0.015, 0.044)):
        o = WRIST + f * 0.075 + up * z
        if shut:
            l.append(Limb([o + side * 0.02, o + (f * 0.045 + side * 0.016) * k, o + (f * 0.05 - side * 0.03) * k, o + (f * 0.01 - side * 0.05) * k], [0.021, 0.021, 0.019, 0.011], 0.004, 5, 0.03))
        else:
            e = [o, o + f * 0.06 + side * 0.022 + up * z * 0.5, o + f * 0.115 + up * z * 0.9 - side * 0.005]
            l.append(Limb(e, [0.023, 0.022, 0.017], 0.005, 5, 0.03))
            tips.append(thorn([e[2] - f * 0.015, e[2] + f * 0.03 - side * 0.018, e[2] + f * 0.05 - side * 0.055], 0.0165, lo=(5, 3), base=0.1))
    if shut:
        l.append(Limb([WRIST + f * 0.03 - side * 0.01 + up * 0.04, WRIST + f * 0.07 - side * 0.05 + up * 0.06, WRIST + f * 0.11 - side * 0.055 + up * 0.02], [0.022, 0.021, 0.012], 0.004, 5, 0.03))
    else:
        t = [WRIST + f * 0.03 + up * 0.03 - side * 0.01, WRIST + f * 0.075 + up * 0.055 - side * 0.055, WRIST + f * 0.12 + up * 0.04 - side * 0.075]
        l.append(Limb(t, [0.024, 0.022, 0.016], 0.005, 5, 0.03))
        tips.append(thorn([t[2] - f * 0.012, t[2] + f * 0.03 - side * 0.01, t[2] + f * 0.055 - side * 0.035 - up * 0.01], 0.0155, lo=(5, 3), base=0.1))
    out = [grown(l, 340 if shut else 420, 0.008, 0.005, bark()).set(name="hand")] + tips
    return [(p.mirror() if shut else p).on("hand.R" if shut else "hand.L").set(twin=None) for p in out]


def helm():
    """A seed as large as a chest, cloven in front; what is in it looks out."""
    out = []
    c = V(0.035, 0, 1.36)
    axis = [c + (0.115, 0, -0.235), c + (0.060, 0, -0.12), c + (0.030, 0, 0.0), c + (0.0, 0, 0.12), c + (-0.10, 0, 0.225), c + (-0.255, 0, 0.275)]
    out.append(seed(axis, [0.035, 0.108, 0.150, 0.142, 0.082, 0.0], [0.045, 0.125, 0.168, 0.165, 0.100, 0.0], slit=(0.30, 0.050), lip=0.014).on("head").set(name="helm", dens=1.7))
    for q in (1, -1):
        # a cheek of darker wood behind, whose tips frame the jaw
        out.append(leaf([c + (-0.075, q * 0.135, 0.12), c + (-0.015, q * 0.182, 0.0), c + (0.060, q * 0.160, -0.13), c + (0.165, q * 0.090, -0.235)], 0.072, [(-0.1, q, 0.5), (0.0, q, 0.1), (0.3, q, -0.1), (0.6, q, -0.2)], cup=0.8, keel=0.14,
                        profile="petal", thick=0.016, lo=(5, 6), puff=0, skin=heartwood("#6f4526", "#3a2016", "#c99b5e", 0.012)).on("head").set(name="cheek", dens=1.3))
        horn = [c + (0.00, q * 0.105, 0.135), c + (-0.03, q * 0.225, 0.250), c + (-0.13, q * 0.315, 0.40), c + (-0.12, q * 0.290, 0.575), c + (-0.02, q * 0.215, 0.69)]
        out.append(limb(horn, [0.056, 0.053, 0.042, 0.025, 0.0], (8, 9), (40, 90), thorny(rings=0.05, base=0.28), up=(1, 0, 0)).on("head").set(name="horn", soft=80))
        out.append(thorn([c + (-0.075, q * 0.262, 0.32), c + (-0.155, q * 0.335, 0.33), c + (-0.235, q * 0.350, 0.40)], 0.028, base=0.1).on("head"))
    return out


def mantle():
    """The owner's colour: broad leaves from the collar over the shoulders, a green one under each."""
    out = []
    team = lambda **k: leafy("#4a8f56", team=1.0, rim=0.85, rough=0.45, **k)
    for q in (1, -1):
        s = "L" if q > 0 else "R"
        out.append(leaf([(0.0, q * 0.06, 1.20), (0.02, q * 0.21, 1.285), (0.03, q * 0.385, 1.23), (0.045, q * 0.535, 1.045)], 0.185, [(0, -q * 0.15, 1), (0, q * 0.25, 1), (0, q * 0.8, 0.7), (0, q, 0.25)],
                        cup=0.8, keel=0.14, profile="broad", thick=0.022, lo=(7, 7), skin=team(), veins=6, puff=0.009).on(f"pad.{s}").set(name="mantle", dens=1.25))
        out.append(leaf([(-0.10, q * 0.06, 1.18), (-0.20, q * 0.17, 1.235), (-0.31, q * 0.28, 1.15), (-0.375, q * 0.36, 0.97)], 0.155, [(-0.2, 0, 1), (-0.4, q * 0.3, 1), (-0.8, q * 0.6, 0.6), (-1, q * 0.6, 0.2)],
                        cup=0.75, keel=0.14, profile="broad", thick=0.020, lo=(7, 6), skin=team(), veins=6, puff=0.008, torn=(-1, 3 / 5) if q > 0 else None).on(f"pad.{s}").set(name="mantle back", dens=1.1))
        out.append(leaf([(-0.03, q * 0.16, 1.17), (-0.01, q * 0.36, 1.16), (-0.01, q * 0.50, 1.03), (0.0, q * 0.57, 0.86)], 0.150, [(0, 0, 1), (0, q * 0.5, 0.8), (0, q, 0.45), (0, q, 0.1)],
                        cup=0.8, keel=0.1, profile="broad", thick=0.014, lo=(5, 6), skin=leafy(), veins=6, puff=0.007).on(f"pad.{s}").set(name="under"))
        out.append(leaf([(0.03, q * 0.05, 1.18), (0.155, q * 0.115, 1.185), (0.225, q * 0.150, 1.07), (0.205, q * 0.130, 0.91)], 0.112, [(0.2, 0, 1), (0.7, q * 0.2, 0.8), (1, q * 0.35, 0.1), (1, q * 0.35, -0.1)],
                        cup=0.8, keel=0.12, profile="broad", thick=0.016, lo=(5, 6), skin=team(), veins=6, puff=0.006).on("chest").set(name="front", dens=1.1))
        out.append(thorn([(-0.05, q * 0.24, 1.26), (-0.10, q * 0.31, 1.36), (-0.20, q * 0.34, 1.46)], 0.036, base=0.2).on(f"pad.{s}"))
    out.append(leaf([(0.150, 0, 1.16), (0.215, 0, 1.06), (0.190, 0, 0.94), (0.150, 0, 0.84)], 0.080, (1, 0, 0.05), cup=0.8, keel=0.1, thick=0.012, lo=(5, 5), puff=0, skin=heartwood(line=0.012)).on("chest"))
    out.append(ball(0.044, 8, 28, sappy()).scale(0.7, 1, 1.25).move(0.215, 0, 1.065).on("chest").set(dens=1.4))
    return out


def armour():
    """Husks of polished wood on thighs, shins and forearms, like seed coats: they stand off, with their points free."""
    out = []
    hw = heartwood
    out.append(leaf([HIP + (0.10, 0.105, 0.05), HIP * 0.55 + KNEE * 0.45 + (0.150, 0.105, 0.0), KNEE + (0.135, 0.050, 0.02)], 0.135, [(0.8, 0.8, 0.3), (1, 0.7, 0.35), (1, 0.5, 0.3)], cup=1.1, keel=0.14, profile="petal",
                    thick=0.016, lo=(5, 6), puff=0, skin=hw("#96622f", trim="#d9b06d")).on("thigh.L").set(name="cuisse"))
    out.append(leaf([ANKLE + (0.085, 0.006, 0.02), KNEE * 0.45 + ANKLE * 0.55 + (0.105, 0.02, 0.0), KNEE + (0.105, 0.012, -0.03), KNEE + (0.185, 0.015, 0.13)], 0.122, [(1, 0.15, 0.1), (1, 0.15, -0.3), (1, 0.15, -0.35), (1, 0.1, -0.5)], cup=1.2, keel=0.18,
                    profile=[0.45, 0.75, 0.95, 1.0, 0.95, 0.75, 0.4, 0.0], thick=0.018, lo=(7, 7), puff=0, skin=hw("#b07a40", "#6a4022", trim="#ecca8c", line=0.018, sap=1.0)).on("shin.L").set(name="greave", dens=1.2))
    o = norm(V(-0.3, 1, 0.5))
    out.append(leaf([WRIST + o * 0.070 - FORE * 0.0, ELBOW * 0.5 + WRIST * 0.5 + o * 0.112, ELBOW + o * 0.112, ELBOW - FORE * 0.17 + o * 0.150], 0.120, [o, o, o, o], cup=1.2, keel=0.16, profile=[0.45, 0.8, 0.95, 1.0, 0.9, 0.7, 0.35, 0.0],
                    thick=0.018, lo=(7, 6), puff=0, skin=hw("#b07a40", "#6a4022", trim="#ecca8c", line=0.018, sap=1.0)).on("fore.L").set(name="vambrace", dens=1.15))
    return out


def skirt():
    out = []
    for q, s in ((1, "L"), (-1, "R")):
        top = V(0.01, q * 0.105, 0.80)
        out.append(leaf([top, top + (0.02, q * 0.085, -0.05), top + (0.01, q * 0.13, -0.19), top + (-0.02, q * 0.13, -0.35)], 0.125, [(0, q * 0.4, 1), (0, q, 0.7), (0, q, 0.15), (0, q, 0.05)], cup=0.7, keel=0.1, profile="broad", thick=0.01,
                        lo=(5, 6), skin=leafy(), veins=7).on(f"tass.{s}").set(name="tasset"))
    out.append(leaf([(0.095, 0, 0.80), (0.150, 0, 0.74), (0.155, 0, 0.58), (0.10, 0, 0.40)], 0.095, [(0.4, 0, 1), (1, 0, 0.4), (1, 0, 0), (1, 0, 0)], cup=0.6, keel=0.1, profile="broad", thick=0.01, lo=(5, 6),
                    skin=leafy(tip="#d98a2b"), veins=7).on("tab").set(name="tab"))
    # a girdle of root with a seed in it
    P, O = around(0.80, 0.092, 0.112, 14, -0.005, 0, tilt=lambda a: 0.012 * math.cos(2 * a))
    out.append(strap(P, O, 0.040, 0.014, leather("#7a4a26", stitch=0.02), closed=True, lo=12).on("hips"))
    out.append(ball(0.030, 7, 26, sappy()).scale(0.6, 1, 1).move(0.10, 0, 0.80).on("hips"))
    return out


TAIL = [V(-0.13, 0, 1.13), V(-0.245, 0, 0.86), V(-0.30, 0, 0.56), V(-0.36, 0, 0.24)]


def cloak():
    """Three long leaves down the back; the middle one bears the owner's colour."""
    out = []
    for q, s, w, team in ((0, "", 0.165, 1.0), (1, ".L", 0.145, 0.0), (-1, ".R", 0.145, 0.0)):
        sh = V(0.03 if q else 0.0, q * 0.135, -0.02 if q else 0.0)
        path = [p + sh * (1, 1 + 0.35 * i, 1) + (0, 0, 0.09 * i * abs(q)) for i, p in enumerate(TAIL)]
        path = [path[0] + (0.05, -q * 0.04, 0.05)] + path
        n = [(-0.4, q * 0.3, 1), (-1, q * 0.5, 0.5), (-1, q * 0.55, 0.2), (-1, q * 0.55, 0.1), (-1, q * 0.5, 0.3)]
        p = leaf(path, w, n, cup=0.85, keel=0.12, profile="long", thick=0.012, wave=0.06, lo=(5, 9), veins=10, puff=0.006, phase=q, torn={0: (1, 6 / 8), 1: None, -1: (-1, 5 / 8)}[q], skin=leafy(team=team, rim=0.8 if team else 0.5, tip=None if team else "#2f7a5c"))
        out.append(p.on(chain([f"tail{i}{s}" for i in (1, 2, 3)], path[1:])).set(name="cloak"))
    return out


def blade():
    """Built along +x, its flat looking up z: a hilt of wound roots, then the leaf."""
    def fn(u, v):
        t = np.clip((v - 0.0) / 1.0, 0, 1)
        w = spline(V(0.036, 0.064, 0.096, 0.122, 0.134, 0.122, 0.070, 0.0), t)[..., 0]
        h = 0.030 * (1 - t) ** 0.6 + 0.006 * (t < 0.999)
        a = TAU * u
        x = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 1.25 * w
        z = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 1.25 * h
        # a sabre's bend, and one side fuller than the other
        barb = np.exp(-((t - 0.40) / 0.035) ** 2) + 0.8 * np.exp(-((t - 0.60) / 0.035) ** 2)
        x = np.where(x > 0, x * 1.15, x * (0.80 + 0.55 * barb * np.abs(np.cos(a)) ** 6)) + 0.13 * np.sin(math.pi * t * 0.95) - 0.03 * t
        return np.stack([0.14 + BLADE * t, x, z], -1)

    def skin(c):
        t = np.clip(c.q[:, 0] / BLADE, 0, 1)
        a = TAU * c.q[:, 2]
        x = np.abs(np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 1.25)
        w = spline(V(0.036, 0.064, 0.096, 0.122, 0.134, 0.122, 0.070, 0.0), t)[..., 0]
        n = c.noise(0.1, 3, 33)
        core = step(0.40 - 0.16 * t, 0.22 - 0.10 * t, x) * step(1.0, 0.93, t)
        vein = np.abs(((t * 9 - x * 0.9) % 1.0) - 0.5) * 2
        side = step(0.88, 0.97, vein) * step(0.80, 0.55, x)
        edge = step(0.80, 0.93, x)
        col = mix(np.tile(rgb("#0f5a3c"), (c.n, 1)), np.tile(rgb("#2fa04c"), (c.n, 1)), step(0.1, 0.9, t * 0.6 + 0.5 * x + 0.3 * (n - 0.5)))
        col = mix(col, np.tile(rgb("#e6f7a8"), (c.n, 1)), edge * 0.85)
        d = plain(c, col, 0.28 + 0.15 * (n - 0.5), 0.1, 0.0, edge="#f3ffcf", edgy=0.5, dirt=0.0)
        glow = np.clip(core + 0.45 * side, 0, 1)
        d["h"] = 0.004 * core + 0.002 * side
        halo = step(0.62, 0.20, x)
        d["col"] = mix(d["col"], np.tile(rgb("#79d95a"), (c.n, 1)), halo * 0.55)
        d["col"] = mix(d["col"], mix(np.tile(rgb("#a6f05a"), (c.n, 1)), np.tile(rgb("#fbffdc"), (c.n, 1)), step(0.4, 1.0, core)), glow)
        d["emit"] = glow
        return d
    p = loft(fn, (8, 16), (96, 120), skin, seam=0.0).set(name="blade", dens=1.35, soft=50, reach=0.02)
    out = [p]
    l = [Limb([(-0.09, 0, 0), (0.06, 0, 0), (0.20, 0.0, 0)], [0.020, 0.024, 0.030], 0.005, 20, 0.03)]
    for k in range(3):
        a = lambda t: k * TAU / 3 + t * 7
        l.append(Limb([(-0.11 + 0.37 * t, (0.024 + 0.045 * t * t) * math.cos(a(t)) + 0.02 * t, (0.024 + 0.012 * t) * math.sin(a(t))) for t in np.linspace(0, 1, 6)], [0.013, 0.013, 0.013, 0.014, 0.013, 0.005], 0.003, 9, 0.03))
    out.append(grown(l, 420, 0.006, 0.005, bark("#8a5a32", pale="#d9b06d")).set(name="hilt"))
    for q in (1, -1):    # two sepals hold it
        out.append(leaf([(0.10, q * 0.02, 0.012), (0.20, q * 0.095, 0.020), (0.33, q * 0.150 + 0.03, 0.0)], 0.040, (0, 0, 1), cup=0.5, thick=0.014, lo=(5, 4), puff=0.002, skin=leafy()).set(name="sepal"))
    for x in out:
        x.aim(FORE * R, (0, 0, 1), AT).set(ghost=True).on("blade")
    return out


def thornblade(textures=True, build=True):
    m = Model("thornblade", "plants")
    m.bone("hips", (0, 0, 0.72))
    m.bone("chest", CHEST, "hips")
    m.bone("head", NECK, "chest")
    m.bone("tab", (0.085, 0, 0.80), "hips")
    m.bone("tass.L", (0.01, 0.12, 0.80), "hips")
    m.bone("thigh.L", HIP, "hips")
    m.bone("shin.L", KNEE, "thigh.L")
    m.bone("foot.L", ANKLE, "shin.L")
    m.bone("arm.L", SHOULDER, "chest")
    m.bone("fore.L", ELBOW, "arm.L")
    m.bone("hand.L", WRIST, "fore.L")
    m.bone("pad.L", (-0.02, 0.10, 1.18), "chest")
    m.bone("tail1", TAIL[0], "chest")
    m.bone("tail2", TAIL[1], "tail1")
    m.bone("tail3", TAIL[2], "tail2")
    side = lambda i: TAIL[i] + V(0.03, 0.135 * (1 + 0.35 * i), -0.02 + 0.09 * i)
    m.bone("tail1.L", side(0), "chest")
    m.bone("tail2.L", side(1), "tail1.L")
    m.bone("tail3.L", side(2), "tail2.L")
    m.bone("blade", AT, "hand.R")
    m.bone("tip", AT + FORE * R * (0.14 + BLADE), "blade")
    m.side = side
    m.add(body(), both(*claws()), hand(True), hand(False), helm(), mantle(), both(*armour()), skirt(), cloak(), blade())
    import thornblade_moves
    thornblade_moves.clips(m)
    if build:
        m.build(textures)
    return m
