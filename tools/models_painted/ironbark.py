"""The Ironbark, painted: an old stag of a tree. Bare boughs for antlers, a carved face with lit eyes under a heavy brow and a beard
of roots; the log, the face and the pine behind turn on a stump of four legs; the owner's leaves lie over him like a saddle; the log he carries ends in a bud of wood that blooms with each shot."""
from brush import *
from model import Model
from paint import lay
from plants_brush import *

Z = 1.36                                   # the gun's height
LEGS = {"F": (V(0.36, 0.38, 0.86), V(0.74, 0.68, 0.76), V(0.68, 0.70, 0.20)), "B": (V(-0.38, 0.38, 0.84), V(-0.76, 0.68, 0.74), V(-0.74, 0.70, 0.20))}
TOES = ((0.10, 0.36), (1.00, 0.31), (-0.80, 0.31), (2.7, 0.22))
HEAD = V(0.19, 0, 1.90)
CROWNS = [("crown0", V(-0.84, 0.14, 1.52), 0.44, 0.25, V(-0.34, 0.06, 1.36)), ("crown1", V(-0.72, -0.34, 1.74), 0.30, 0.18, V(-0.32, -0.12, 1.44))]
BOUGHS = [("bough", V(0.06, 0.15, 1.78))]
LIPS = 7
MOUTH = V(1.36, 0, Z)
R = V(1, -1, 1)


def body():
    """A stump on four roots, and the trunk that twists on it with all he carries."""
    l = []
    seg = {"hull": ((-0.34, 0, 0.84), (0.3, 0, 0.86), 0.36)}
    for q, s in ((V(1, 1, 1), "L"), (R, "R")):
        for n, (a, b, c) in LEGS.items():
            sx = 1 if n == "F" else -1
            l.append(Limb([(a + (0, -0.14, 0.0)) * q, (a * 0.45 + b * 0.55 + (0, 0, 0.09)) * q, b * q], [0.25, 0.225, 0.175], 0.040, 1.4, 0.15))
            l.append(Limb([(b + (0, 0, 0.03)) * q, (b * 0.5 + c * 0.5 + (sx * 0.05, 0.03, 0)) * q, c * q], [0.175, 0.185, 0.165], 0.040, -1.4, 0.15))
            for ang, long in TOES:
                d = V(math.cos(ang) * sx, math.sin(ang), 0)
                o = V(c[0], c[1], 0)
                l.append(Limb([(o + (0, 0, 0.20)) * q, (o + d * long * 0.55 + (0, 0, 0.135)) * q, (o + d * long + (0, 0, 0.055)) * q], [0.14, 0.095, 0.050], 0.020, 1.4, 0.12))
            seg[f"leg{n}.{s}"] = ((a + (0, 0.06, 0)) * q, b * q, 0.05)
            seg[f"shin{n}.{s}"] = (b * q, c * q, 0.0)
            seg[f"foot{n}.{s}"] = ((c + (0, 0, -0.08)) * q, (c + (sx * 0.08, 0, -0.14)) * q, 0.08)
    l.append(Limb([(-0.44, 0, 0.82), (0.0, 0, 0.84), (0.42, 0, 0.82)], [0.32, 0.37, 0.31], 0.045, 1, 0.17))
    l.append(Limb([(0, 0, 0.80), (0, 0, 1.02)], [0.36, 0.33], 0.034, 1, 0.17))
    floor = lambda x: 0.004 - x[:, 2]
    sap = lambda P: step(0.50, 0.58, noise(P, 0.30, 1, 73)) * step(0.45, 0.75, P[:, 2])
    out = [grown(l, 4400, 0.05, 0.0125, wood(moss=0.5, sap=sap, foot=0.7), cut=floor).on(follow(seg, 0.06)).set(name="body", dens=0.66, reach=0.09)]
    t = [Limb([(0, 0, 1.00), (-0.01, 0, 1.18), (0.0, 0, 1.40)], [0.345, 0.325, 0.345], 0.040, 1.8, 0.16),
         Limb([(-0.34, 0, 1.34), (0.02, 0, 1.36), (0.34, 0, 1.36)], [0.31, 0.37, 0.31], 0.040, 1, 0.16),
         Limb([(0.02, 0, 1.44), (0.10, 0, 1.66), (HEAD[0], 0, HEAD[2] + 0.04)], [0.32, 0.25, 0.20], 0.034, 1.4, 0.15)]
    for n, at, r, h, base in CROWNS:       # low branches behind for the pine
        t.append(Limb([base, base * 0.45 + at * 0.55 + (0, 0, -0.08), at + (0, 0, -0.06)], [0.20, 0.13, 0.07] if n == "crown0" else [0.13, 0.09, 0.05], 0.030, 1.6, 0.13))
    for q in (1, -1):       # two roots that hold the log like arms
        t.append(Limb([(-0.20, q * 0.30, 1.50), (0.18, q * 0.41, 1.53), (0.50, q * 0.33, 1.36)], [0.12, 0.125, 0.07], 0.024, 3, 0.10))
    sap2 = lambda P: step(0.50, 0.58, noise(P, 0.30, 1, 73)) * step(1.85, 1.65, P[:, 2])
    out.append(grown(t, 2300, 0.05, 0.0125, wood(moss=0.5, sap=sap2)).on("turret").set(name="trunk", dens=0.66, reach=0.09))
    return out


def claws():
    out = []
    for n, (a, b, c) in LEGS.items():
        sx = 1 if n == "F" else -1
        for ang, long in TOES[:3]:
            d = V(math.cos(ang) * sx, math.sin(ang), 0)
            o = V(c[0], c[1], 0)
            out.append(limb([o + d * (long - 0.07) + (0, 0, 0.085), o + d * (long + 0.06) + (0, 0, 0.075), o + d * (long + 0.19) + (0, 0, 0.010)], [0.062, 0.050, 0.0], (6, 3), (28, 32), spike(base=0.15)).on(f"foot{n}.L").set(name="claw"))
    return out


def gun():
    def strands(rad, x0, x1, many, deep, skin, lo=(14, 7)):
        def fn(u, v):
            r = spline(np.array(rad, float), v)[..., 0]
            a = TAU * u
            w = 1 + 0.045 * np.sin(2 * a + 4 * v) + 0.03 * np.sin(3 * a - 3 * v)
            return np.stack([x0 + (x1 - x0) * v, np.cos(a) * r * w, np.sin(a) * r * w], -1)

        def ridge(u, v):
            return np.abs(np.sin(many * math.pi * u + 1.0 * v + 0.9 * np.sin(4.2 * v + 9 * u))) ** 0.6

        def worn(c):
            r = ridge(c.q[:, 2], c.q[:, 0] / max(float(c.q[:, 0].max()), 1e-6))
            c.q = np.column_stack([r, np.zeros(c.n), np.zeros(c.n)])
            return skin(c)
        return loft(fn, lo, (160, 110), worn, caps=(True, False), bump=lambda u, v: deep * (ridge(u, v) - 0.6)).set(reach=0.07, soft=75)
    out = [strands([0.32, 0.375, 0.365, 0.31], 0.16, 0.74, 8, 0.030, wood()).move(0, 0, Z).on("turret").set(name="sleeve")]
    out.append(strands([0.235, 0.250, 0.245, 0.255, 0.290], 0.45, 1.42, 7, 0.026, wood("#7a5a45", "#41292b", "#b39672")).move(0, 0, Z).on("barrel").set(name="log", dens=1.0, alone=True))
    # the bud at its mouth: petals of split wood round the light
    for k in range(LIPS):
        a = TAU * (k + 0.5) / LIPS
        o = V(0, math.cos(a), math.sin(a))
        p = [MOUTH + o * 0.235 - (0.06, 0, 0), MOUTH + o * 0.325 + (0.10, 0, 0), MOUTH + o * 0.365 + (0.25, 0, 0), MOUTH + o * 0.400 + (0.42, 0, 0)]
        out.append(leaf(p, 0.168, [o, o, o, norm(o - (0.3, 0, 0))], cup=0.72, keel=0.10, profile=[0.72, 0.95, 1.0, 0.98, 0.84, 0.55, 0.25, 0.0], thick=0.040, lo=(4, 6), puff=0,
                        skin=husk("#8a6247", "#553836", "#d3b488", 0.026, lit=1 if o[1] > 0 else -1)).on(f"lip{k}").set(name="lip", dens=1.25, ghost=True))

    def forge(c):
        r = np.hypot(c.P[:, 1], c.P[:, 2] - Z)
        k = step(0.24, 0.06, r + 0.05 * hand(c.P, 0.2, 8))
        d = plain(c, mix(mix(tile(c, "#c8430c"), tile(c, "#ff9a24"), step(0.1, 0.4, k)), tile(c, "#fff0b0"), step(0.55, 0.85, k)), 0.6, edgy=0.0)
        d["emit"][:] = 1.0
        return d
    out.append(lathe([(0.0, 0.0), (0.0, 0.12), (0.03, 0.245)], 12, 48, forge, bevel=0, cut=0).move(*(MOUTH + (0.07, 0, 0))).on("forge").set(name="forge", dens=1.0, alone=True))
    # one girdle of the owner's leaves round the log
    for k in range(5):
        a = TAU * (k + 0.1) / 5
        o, s = V(0, math.cos(a), math.sin(a)), V(0, -math.sin(a), math.cos(a))
        out.append(leaf([V(0.93, 0, Z) + o * 0.24, V(1.03, 0, Z) + o * 0.30 + s * 0.03, V(1.17, 0, Z) + o * 0.31 + s * 0.05, V(1.30, 0, Z) + o * 0.335 + s * 0.06], 0.155, [o, o, o, o], cup=0.8, keel=0.08, profile="broad", thick=0.016, lo=(4, 4), puff=0, veins=4,
                        skin=blade(team=1.0)).on("barrel").set(name="girdle", dens=0.9))
    # the burl behind
    kn = [Limb([(-0.44, 0, Z - 0.02), (-0.78, 0, Z), (-0.94, 0, Z + 0.05)], [0.30, 0.26, 0.15], 0.036, 2, 0.14)]
    out.append(grown(kn, 420, 0.03, 0.012, wood()).on("burl").set(name="burl", dens=0.7, reach=0.06))
    return out


def head():
    c = HEAD
    eye = V(0.345, 0.140, 0.140)
    up = 17      # he looks up a little, or the player never sees his eyes
    l = [Limb([c + (-0.02, 0, 0.16), c + (0.14, 0, 0.14), c + (0.26, 0, 0.02)], [0.215, 0.215, 0.135], 0.016, 0.6, 0.13),      # skull and muzzle
         Limb([c + (0.33, 0, 0.20), c + (0.385, 0, 0.09), c + (0.39, 0, -0.06)], [0.060, 0.066, 0.085], 0.010, 0, 0.10),          # nose
         Limb([c + (0.16, 0, -0.02), c + (0.30, 0, -0.12), c + (0.36, 0, -0.16)], [0.15, 0.12, 0.07], 0.014, 0, 0.10)]             # jaw
    for q in (V(1, 1, 1), R):
        l.append(Limb([c + V(0.355, 0.02, 0.215) * q, c + V(0.315, 0.15, 0.275) * q, c + V(0.17, 0.285, 0.290) * q], [0.060, 0.078, 0.050], 0.014, 1, 0.10))      # brow
        l.append(Limb([c + V(0.33, 0.075, -0.02) * q, c + V(0.26, 0.225, 0.030) * q, c + V(0.10, 0.27, 0.10) * q], [0.064, 0.080, 0.06], 0.012, 1, 0.10))       # cheek
    hollow = lambda x: np.maximum(*[0.098 - np.linalg.norm((x - (c + eye * q)) * (0.85, 0.72, 1.25), axis=1) for q in (V(1, 1, 1), R)])

    def face(c_):
        a = math.radians(up)
        P = c + (c_.P - c) @ np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
        d = lay(wood("#8f7057", "#3c272b", "#cdb38e")(c_), wood("#5a4238", "#2a1d22", "#8b6f5c", moss=0.8)(c_), step(0.17, 0.11, P[:, 0] - c[0]))
        x = np.stack([np.linalg.norm((P - (c + eye * q)) * (0.85, 0.72, 1.25), axis=1) for q in (V(1, 1, 1), R)]).min(0)
        d["col"] = mix(d["col"], tile(c_, "#2a181d"), step(0.125, 0.095, x))
        return d
    out = [grown(l, 1300, 0.018, 0.0075, face, cut=hollow).on("head").set(name="face", dens=1.5, reach=0.03)]
    for q in (V(1, 1, 1), R):       # eyes that burn under the brow, drawn up at their outer ends
        e = c + eye * q + (0.0, 0, 0.0)
        out.append(leaf([e + V(0.056, -0.085, -0.036) * q, e + V(0.052, -0.01, -0.002) * q, e + V(-0.005, 0.095, 0.050) * q], 0.056, norm(V(0.8, 0.35, 0.65) * q), cup=0.9, profile=[0.3, 0.8, 1, 1, 0.9, 0.7, 0.4, 0.1], thick=0.02, lo=(3, 4), puff=0,
                        skin=lambda c_, info: amber(by=lambda c__: 1 - np.abs(c__.q[:, 0]) / 0.040)(c_)).on("head").set(name="eye", dens=2.0))
    # a beard of roots, grey like lichen
    for k, (y, long, w) in enumerate(((0.0, 0.34, 0.085), (0.105, 0.46, 0.082), (-0.105, 0.43, 0.082), (0.205, 0.50, 0.075), (-0.205, 0.46, 0.075))):
        o = norm(V(1, y * 3, 0.35))
        p0 = c + V(0.37 - abs(y) * 0.55, y, -0.10 + abs(y) * 0.35)
        p = [p0, p0 + V(0.10, y * 0.5, -long * 0.25), p0 + V(0.15, y * 0.9, -long * 0.62), p0 + V(0.15, y * 1.1, -long)]
        out.append(leaf(p, w, o, cup=0.9, keel=0.2, profile="long", thick=0.022, lo=(3, 5), puff=0, skin=blade("#7d8a5e", "#47533f", "#b4b884", veins=0.0, rim=0.2)).on(f"beard{min(k, 2) if k < 3 else k - 2}").set(name="beard"))
    return [q.rot("y", -up, c) if q.name != "beard" else q.move(-0.02, 0, 0.08) for q in out]


def boughs():
    """Antlers: dead wood, broad enough to be seen from above, a sprig of the owner's leaves near one end."""
    l = [Limb([(0.10, 0.10, 2.12), (-0.02, 0.38, 2.34), (-0.02, 0.66, 2.48), (0.14, 0.88, 2.74)], [0.085, 0.070, 0.055, 0.014], 0.012, 1, 0.09),
         Limb([(-0.02, 0.38, 2.34), (0.18, 0.50, 2.50), (0.32, 0.52, 2.70)], [0.060, 0.045, 0.012], 0.010, 1, 0.08),
         Limb([(-0.02, 0.62, 2.46), (-0.20, 0.76, 2.60), (-0.28, 0.80, 2.80)], [0.052, 0.038, 0.012], 0.010, 1, 0.08)]
    p = grown(l, 420, 0.016, 0.0075, wood(DEAD, DEAD_DARK, "#d6ccb6"))
    return both(p.on("bough.L").set(name="bough", dens=1.0, reach=0.03))


def leaves():
    """Six broad leaves of the owner's: two to each side of the neck, one over each haunch; under them a darker one each."""
    out = []
    for q, lit in ((1, 1), (-1, -1)):
        s = "L" if q > 0 else "R"
        out += fronds([((0.16, q * 0.20, 1.74), (0.34, q * 0.86, 0.05), 0.92, 0.315, (0.25, q * 0.35, 1), blade(team=1.0, lit=lit), f"leafF.{s}", 0.36),
                       ((-0.10, q * 0.20, 1.75), (-0.40, q * 0.88, 0.08), 0.90, 0.300, (-0.2, q * 0.35, 1), blade(team=1.0, lit=lit), f"leafB.{s}", 0.30)], "mantle", lo=(6, 7), dens=0.9)
        out += fronds([((-0.46, q * 0.28, 1.00), (-0.62, q * 0.66, 0.06), 0.74, 0.250, (-0.4, q * 0.4, 1), blade(team=1.0, lit=-lit), f"leafH.{s}", 0.34)], "haunch leaf")
        out += fronds([((0.02, q * 0.22, 1.66), (0.0, q * 1.0, 0.0), 0.86, 0.20, (0, q * 0.4, 1), blade(lit=lit), f"leafB.{s}", 0.40)], "under leaf")
    return out


def greaves():
    out = []
    for n, (a, b, c) in LEGS.items():
        sx = 1 if n == "F" else -1
        d = norm(V(sx * 0.7, 0.75, 0))
        out.append(leaf([c + d * 0.235 + (0, 0, 0.0), c * 0.5 + b * 0.5 + d * 0.290, b + d * 0.285 + (0, 0, 0.04), b + d * 0.37 + (0, 0, 0.28)], 0.255, [d, d + (0, 0, 0.1), d + (0, 0, 0.35), d + (0, 0, 0.4)], cup=0.95, keel=0.16,
                        profile=[0.55, 0.80, 0.95, 1.0, 0.95, 0.78, 0.45, 0.0], thick=0.045, lo=(5, 6), puff=0, skin=husk(line=0.030, lit=sx)).on(f"shin{n}.L").set(name="greave", dens=0.9))
    return both(*out)


def crowns():
    """Two cushions of needles, dark and blue as pines are, each of few big tufts: so that he does not drown in the grass."""
    out = []
    skins = [blade(PINE, PINE_DARK, PINE_TIP, veins=0.0, rim=0.25), blade("#2f5547", "#1b3138", "#6a8852", veins=0.0, rim=0.25), blade("#20403c", "#152430", "#4d6c4c", veins=0.0, rim=0.25)]
    for k, (n, at, r, h, _) in enumerate(CROWNS):
        ps = cushion(at, r, h, 18, rim=(10, 8)[k], leaf_=0.37, skins=skins, seed_=k + 2, tilt=(-0.10, (0.12, -0.16)[k], 1), lo=(14, 6), under="#14242b")
        for p in ps:
            p.on(n)
        out += ps
    return out


def ironbark(textures=True):
    m = Model("ironbark", "plants")
    m.zoom = 0.92
    m.bone("hull", (0, 0, 0.84))
    m.bone("turret", (0, 0, 1.02), "hull")
    m.bone("barrel", (0.45, 0, Z), "turret")
    m.bone("tip", (1.62, 0, Z), "barrel")
    m.bone("forge", MOUTH, "barrel")
    for k in range(LIPS):
        a = TAU * (k + 0.5) / LIPS
        m.bone(f"lip{k}", MOUTH + V(-0.04, 0.235 * math.cos(a), 0.235 * math.sin(a)), "barrel")
    m.bone("burl", (-0.45, 0, Z), "turret")
    m.bone("head", HEAD, "turret")
    for k, y in enumerate((0, 0.13, -0.13)):
        m.bone(f"beard{k}", HEAD + V(0.34, y, -0.08), "head")
    m.bone("bough.L", (0.10, 0.10, 2.12), "head")
    for n, at, r, h, base in CROWNS:
        m.bone(n, base, "turret")
    m.bone("leafF.L", (0.16, 0.20, 1.74), "turret")
    m.bone("leafB.L", (-0.10, 0.20, 1.75), "turret")
    m.bone("leafH.L", (-0.46, 0.28, 1.00), "hull")
    for n, (a, b, c) in LEGS.items():
        m.bone(f"leg{n}.L", a, "hull")
        m.bone(f"shin{n}.L", b, f"leg{n}.L")
        m.bone(f"foot{n}.L", c, f"shin{n}.L")
    m.add(body(), both(*claws()), gun(), head(), boughs(), leaves(), greaves(), crowns())
    import ironbark_motion
    ironbark_motion.clips(m)
    m.build(textures)
    return m
