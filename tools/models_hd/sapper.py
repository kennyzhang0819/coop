"""The Sapper: a walking bunker. Round shoulders, a small helm, a furnace on his back and a grenade cannon at the hip."""
from men import *
from model import *
from soft import Soft, wrinkles

EMBER = ("#fff0c0", "#ff8a1c")
AXIS = V(0, -0.17, 0.80)                 # the cannon lies along x through here
J = dict(hips=(0, 0, 0.60), chest=(0, 0, 0.70), head=(0.05, 0, 1.13))
J["thigh.L"], J["shin.L"], J["foot.L"] = V(0, 0.155, 0.56), V(0.035, 0.19, 0.32), V(-0.012, 0.20, 0.10)
J["arm.L"], J["arm.R"] = V(0.0, 0.34, 1.02), V(0.0, -0.34, 1.02)
J["hand.L"], J["hand.R"] = V(0.33, 0.0, 0.74), V(0.04, -0.27, 0.70)
J["fore.L"] = elbow(J["arm.L"], J["hand.L"], 0.29, 0.31, (0.1, 1, -0.7))
J["fore.R"] = elbow(J["arm.R"], J["hand.R"], 0.26, 0.26, (-1, -0.7, -0.1))


def suit():
    """What shows between the plates, one body: quilted hide, with bellows where he bends and a thick collar round the neck."""
    s = Soft(0.05)
    s.egg((0.0, 0, 0.92), (0.21, 0.25, 0.17), "chest").egg((0.01, 0, 0.73), (0.185, 0.215, 0.13), "chest").egg((0, 0, 0.575), (0.18, 0.21, 0.11), "hips")
    s.tube([(-0.01, 0, 1.02), (0.02, 0, 1.17)], [0.125, 0.092], "chest")
    bend = []
    for side, q in (("L", 1), ("R", -1)):
        S_, E, W = (J[n + "." + side] for n in ("arm", "fore", "hand"))
        H, K, A = (J[n + ".L"] * (1, q, 1) for n in ("thigh", "shin", "foot"))
        n = "." + side
        s.egg(S_ - (0, 0.03 * q, 0.02), (0.095, 0.08, 0.095), "arm" + n)
        s.tube([S_, (S_ + E) / 2, E], [0.075, 0.094, 0.086], "arm" + n).tube([E, W], [0.088, 0.066], "fore" + n, blend=0.02)
        s.egg((-0.06, 0.12 * q, 0.55), (0.11, 0.10, 0.10), "hips")
        s.tube([H, (H + K) / 2, K], [0.125, 0.122, 0.092], "thigh" + n).tube([K, (K + A) / 2, A], [0.092, 0.094, 0.082], "shin" + n, blend=0.025)
        bend += [(E, norm((W - S_)[None])[0], 0.085), (K, V(0, 0, 1), 0.075), (S_ * 0.75 + E * 0.25, norm((E - S_)[None])[0], 0.05)]

    def bellows(p):
        """(where, how far along) of the joints."""
        k, x = np.zeros(len(p)), np.zeros(len(p))
        for at, way, long in bend:
            t = (p - at) @ way
            near = smooth((0.17 - np.linalg.norm(p - at, axis=1)) / 0.05) * smooth((long - np.abs(t)) / 0.02)
            k, x = np.maximum(k, near), np.where(near > k, t, x)
        neck = smooth((p[:, 2] - 1.06) / 0.01) * (np.hypot(p[:, 0], p[:, 1]) < 0.2)
        return np.maximum(k, neck), np.where(neck > 0.5, p[:, 2], x)

    def sculpt(p, n):
        k, x = bellows(p)
        return k * 0.011 * (2 * np.abs(np.sin(math.pi * x / 0.034)) ** 0.6 - 1) + wrinkles(p, 0.10, 0.010, (1, 1, 0.6), lambda p: 1 - k)

    def skin(c):
        p = c.P
        k, x = bellows(p)
        d = plain(c, np.tile(rgb("#38332f"), (c.n, 1)) * (0.7 + 0.6 * c.noise(0.09, 3, 6))[:, None], 0.72, 0.0, 0.0, edge="#7a6c5e", edgy=0.5, dirt=0.8)
        d["col"] *= mix(np.ones((c.n, 1), np.float32), (0.45 + 0.75 * np.abs(np.sin(math.pi * x / 0.034)) ** 0.6)[:, None], k)
        a, b = (p[:, 2] + p[:, 1]) / 0.062, (p[:, 2] - p[:, 1]) / 0.062
        w = np.minimum(np.abs(np.sin(math.pi * a)), np.abs(np.sin(math.pi * b))) ** 0.4
        d["h"] += 0.006 * w * (1 - k)
        raw_ = (p[:, 2] > 1.125) * (np.hypot(p[:, 0], p[:, 1]) < 0.16)
        d["col"] *= (0.62 + 0.42 * np.where(k > 0.5, 1, w))[:, None]
        # what is seen once helm, forearm or shin are gone: the neck, and the clay in the tubes, which shrinks into the stump
        for a, b, y in ((J["fore.L"], J["hand.L"], 1), (J["shin.L"], J["foot.L"], -1)):
            m = p * (1, y, 1)
            t = (m - a) @ norm((b - a)[None])[0]
            raw_ = raw_ | ((t > 0.02) & (np.linalg.norm(m - a, axis=1) < 0.4) & (np.linalg.norm(np.cross(m - a, norm((b - a)[None])[0]), axis=1) < 0.12) & (m[:, 1] > 0.02))
        return lay(d, wound((0.03, 0, 1.25), 0.03)(c), raw_.astype(np.float32))
    b = s.part(skin, tris=1900, sculpt=sculpt, cell=0.0075, soft=0.03)
    f = b.bone
    # what is in the tubes of forearm and shin hangs on bones of its own, and stays behind when they are torn off
    b.bone = lambda v: {("flesh." + k if k[:4] in ("fore", "shin") else k): w for k, w in f(v).items()}
    return b.set(name="suit", dens=0.65)


def gauntlet():
    """A closed fist in heavy mail, in the hand's own frame (as fist()): knuckles of steel over fingers of leather."""
    s = Soft(0.010)
    s.egg((0.022, 0.012, 0.0), (0.046, 0.026, 0.045), blend=0.02).tube([(-0.055, 0.0, 0), (0.0, 0.006, 0)], [0.036, 0.032], blend=0.02)
    for i, z in enumerate((-0.033, -0.0115, 0.0105, 0.032)):
        k = 1 - 0.07 * abs(i - 1.4)
        s.tube([(0.044, 0.026, z * 0.95), (0.084 * k, 0.012, z), (0.086 * k, -0.026, z), (0.052, -0.046, z), (0.028, -0.036, z)], [0.0135, 0.0145, 0.0138, 0.0125, 0.010], blend=0.004)
    s.tube([(0.004, -0.002, 0.038), (0.028, -0.034, 0.050), (0.060, -0.052, 0.036), (0.068, -0.052, 0.010)], [0.016, 0.0175, 0.015, 0.011], blend=0.006)

    def sculpt(p, n):
        out = 0
        for x in (0.044, 0.088):
            for z in (-0.033, -0.0115, 0.0105, 0.032):
                d = np.linalg.norm((p - (x, 0.030 if x < 0.06 else 0.004, z)) / (0.015, 0.02, 0.011), axis=1)
                out = out + 0.006 * smooth((1 - d) * 3)
        return out

    def skin(c):
        d = leather("#33241a", rough=0.6)(c)
        iron = steel(STEEL, wear=1.0)(c)
        # q of clay is (x, z, which lump)
        x, z = c.q[:, 0], c.q[:, 1]
        return lay(d, iron, ((np.abs(x - 0.044) < 0.013) | (np.abs(x - 0.090) < 0.012)).astype(np.float32) * (np.abs(np.sin(math.pi * (z + 0.0225) / 0.0218)) > 0.25))
    g = s.part(skin, tris=430, sculpt=sculpt, cell=0.0022)
    out = plate([(-0.040, -0.034), (0.026, -0.036), (0.034, 0.0), (0.026, 0.036), (-0.040, 0.034), (-0.052, 0)], 0.012, corner=0.008, rim=0.004, lo=0.04, hi=0.006, bulge=0.006, back=False,
                skin=steel(STEEL_PALE, trim=0.007, rivets=[(-0.028, -0.02), (-0.028, 0.02)]))
    s.fit(out, (0, 1, 0), (0, 0, -1), (0.004, 0.036, 0), lift=0.006)
    return g, out


def _ended(skin, at, way):
    """A tube of armour whose upper end, out of sight in the joint, shows a wound."""
    return lambda c: lay(skin(c), wound(np.asarray(at) - way * 0.03, 0.026)(c), ((c.N @ way < -0.75) & (np.linalg.norm(c.P - at, axis=1) < 0.13)).astype(np.float32))


def legs():
    H, K, A = J["thigh.L"], J["shin.L"], J["foot.L"]
    out = []
    out.append(tube_plate(H + (0.008, 0.012, -0.03), K + (0.0, 0.0, 0.07), [0.142, 0.146, 0.128], steel(STEEL, more=bands((0.01, 0.15)), wear=0.7)).on("thigh.L").set(name="cuisse"))
    out.append(tube_plate(K + (0.0, 0.004, -0.045), A + (0.004, 0, 0.02), [0.108, 0.125, 0.118, 0.13], _ended(steel(STEEL_PALE, more=bands((0.012, 0.165)), wear=0.8), K, norm((A - K)[None])[0]), lo=(10, 5)).on("shin.L").set(name="greave"))
    out.append(plate([(-0.05, 0.07), (0, 0.10), (0.05, 0.07), (0.044, -0.09), (0, -0.115), (-0.044, -0.09)], 0.02, rx=0.10, keel=0.45, corner=0.01, lo=0.08, skin=steel(STEEL, trim=0.012)).face((1, 0.12, 0.05), (0, 0, 1), (K[0] + 0.128, K[1] + 0.008, 0.205)).on("shin.L").set(name="shin ridge"))
    knee = plate([(-0.09, -0.02), (-0.07, 0.065), (0, 0.1), (0.07, 0.065), (0.09, -0.02), (0.05, -0.08), (0, -0.1), (-0.05, -0.08)], 0.024, rx=0.10, ry=0.11, keel=0.2, corner=0.014, lo=0.08, bulge=0.01, skin=steel(STEEL_PALE, trim=0.016, line=0.026))
    knee.add(rivet((0, 0, 0.006), (0, 0, 1), 0.022, 0.018, gold()), lo=False)
    out.append(knee.face((1, 0.1, 0.18), (0, 0, 1), (K[0] + 0.142, K[1] + 0.006, K[2] + 0.015)).on("shin.L").set(name="knee"))
    out.append(sabaton(A, 1.22, STEEL_PALE).on("foot.L"))
    return out


def arm(side):
    q = 1 if side == "L" else -1
    S, E, W = J["arm." + side], J["fore." + side], J["hand." + side]
    out = []
    f = norm((W - E)[None])[0]
    L = np.linalg.norm(W - E)
    out.append(tube_plate(E - f * 0.03, W - f * 0.015, [0.098, 0.118, 0.108, 0.086], _ended(steel(STEEL_PALE, more=bands((0.012, L - 0.0)), wear=0.9), E, f), lo=(10, 4), up=(0, 0, 1)).on("fore." + side).set(name="vambrace", use=1.4))
    out_ = norm(np.cross(f, V(0, 0, 1))[None])[0]
    out_ = out_ * np.sign(out_[1]) * q
    cop = plate([(-0.07, 0), (-0.045, 0.07), (0.045, 0.07), (0.07, 0), (0.03, -0.075), (-0.03, -0.075)], 0.02, rx=0.075, ry=0.08, corner=0.012, lo=0.07, bulge=0.008, skin=steel(STEEL, trim=0.012))
    away = E - (S + W) / 2
    out.append(cop.face(away + V(0, 0, 0.02), (0, 0, 1), E + norm(away[None])[0] * 0.088).on("fore." + side).set(name="elbow"))
    return out


def pads():
    """Shoulders like two shields: the owner's colour within a wide pale rim."""
    out = []
    at = J["arm.L"]
    top = [(-0.215, -0.10), (-0.205, 0.08), (-0.13, 0.19), (0.13, 0.19), (0.205, 0.08), (0.215, -0.10), (0.12, -0.19), (-0.12, -0.19)]
    p = plate(top, 0.034, rx=0.205, ry=0.215, corner=0.04, lo=0.085, hi=0.013, bulge=0.012, skin=steel(STEEL_PALE, trim=0.022, line=0.052, wear=0.9, team=lambda c: (c.rim > 0.056).astype(np.float32),
              more=lambda c, d: emblem(d, c, (0, -0.02), 0.078, -1), rivets=[(-0.172, -0.07), (0.172, -0.07), (-0.172, 0.06), (0.172, 0.06), (-0.1, 0.152), (0.1, 0.152)]))
    out.append(p.face((0.06, 0.66, 0.78), (0, -0.4, 1), at + (0, 0.035, 0.105)).set(name="pauldron", dens=1.2, use=1.3))
    for k, (w, h, d, pos, c) in enumerate((((0.198), 0.075, (0.05, 1, 0.22), (0, 0.172, -0.035), STEEL), (0.172, 0.062, (0.05, 1, 0.0), (0, 0.178, -0.125), STEEL_DARK))):
        o = [(-w, -h * 0.4), (-w * 0.95, h), (w * 0.95, h), (w, -h * 0.4), (w * 0.5, -h), (-w * 0.5, -h)]
        out.append(plate(o, 0.026, rx=0.2, ry=0.6, corner=0.018, lo=0.1, bulge=0.006, skin=steel(c, trim=0.014)).face(d, (0, 0, 1), at + pos).set(name=f"lame {k}"))
    for p in out:
        p.on("pad.L").move(*-at).scale(1.17).move(*at).move(0, -0.015, 0.0)
    return out[::-1]


def body():
    out = []
    chest = plate([(-0.27, 0.10), (-0.19, 0.185), (-0.08, 0.17), (0.08, 0.17), (0.19, 0.185), (0.27, 0.10), (0.265, -0.05), (0.17, -0.15), (0, -0.20), (-0.17, -0.15), (-0.265, -0.05)], 0.036, rx=0.235, ry=0.42, keel=0.2, corner=0.03, lo=0.1, hi=0.014, bulge=0.016,
                  skin=steel(STEEL_PALE, trim=0.02, line=0.034, wear=0.8, rivets=[(-0.215, 0.08), (0.215, 0.08), (-0.21, -0.04), (0.21, -0.04)], grooves=lambda q: np.abs(q[:, 1] + 0.05 - 0.5 * np.abs(q[:, 0])) + 9 * (np.abs(q[:, 0]) > 0.2) + 9 * (np.abs(q[:, 0]) < 0.03)))
    out.append(chest.face((1, 0, 0.14), (0, 0, 1), (0.292, 0, 0.92)).on("chest").set(name="breastplate", shade=1.15))
    out.append(plate([(-0.2, 0.17), (0.2, 0.17), (0.21, -0.1), (-0.21, -0.1)], 0.03, rx=0.235, corner=0.03, lo=0.14, skin=steel(STEEL)).face((-1, 0, 0), (0, 0, 1), (-0.24, 0, 0.93)).on("chest").set(name="back", dens=0.6))
    # a collar he sinks his chin in
    P, O = around(1.085, 0.155, 0.175, 18, 0.015, 0, tilt=lambda a: -0.035 * math.cos(a))
    out.append(strap(P, O + (0, 0, 0.5), 0.085, 0.022, steel(STEEL, more=lambda c, d: lay(d, gold()(c), (np.abs(c.q[:, 1]) > 0.03).astype(np.float32))), closed=True, lo=16, hi=120).on("chest").set(name="gorget"))
    for k, (z, x) in enumerate(((0.745, 0.245), (0.685, 0.25))):
        out.append(plate([(-0.18, 0.045), (0, 0.03), (0.18, 0.045), (0.17, -0.025), (0, -0.05), (-0.17, -0.025)], 0.022, rx=0.19, keel=0.1, corner=0.012, lo=0.1, skin=steel(STEEL, trim=0.012)).face((1, 0, -0.08), (0, 0, 1), (x, 0, z)).on("chest" if k == 0 else "hips").set(name=f"belly {k}"))
    # belt, faulds and a cloth in the owner's colour
    P, O = around(0.625, 0.195, 0.245, 18, power=2.4)
    out.append(strap(P, O, 0.06, 0.02, leather("#5a3520", stitch=0.03), closed=True, lo=16, hi=140).on("hips").set(name="belt"))
    b = plate([(-0.055, 0), (-0.034, 0.048), (0.034, 0.048), (0.055, 0), (0.034, -0.048), (-0.034, -0.048)], 0.02, corner=0.008, rim=0.006, hi=0.007, lo=0.08, back=False, skin=steel(STEEL_DARK, trim=0.013))
    b.add(rivet((0, 0, 0.004), (0, 0, 1), 0.02, 0.014, light(*EMBER, by=lambda c: smooth(1.2 - c.q[:, 2] / 0.02))), lo=False)
    out.append(b.face((1, 0, 0), (0, 0, 1), (0.236, 0, 0.62)).on("hips").set(name="buckle", dens=1.2))
    side = []
    for k, (a, w) in enumerate(((38, 0.12), (88, 0.135), (138, 0.12))):
        r = math.radians(a)
        o = [(-w, 0.09), (w, 0.09), (w * 1.05, -0.06), (0, -0.135), (-w * 1.05, -0.06)]
        d = V(math.cos(r), math.sin(r), 0.22)
        side.append(plate(o, 0.024, rx=0.24, corner=0.016, lo=0.12, bulge=0.006, skin=steel(STEEL if k != 1 else STEEL_PALE, trim=0.016, rivets=[(-w * 0.7, 0.05), (w * 0.7, 0.05)])).face(d, (0, 0, 1), (0.225 * math.cos(r), 0.275 * math.sin(r), 0.525)).on("fauld.L").set(name=f"fauld {k}"))
    out += both(*side)
    tab = lambda u, v: np.stack([0.235 + 0.04 * v * v + 0.01 * np.cos((u - 0.5) * 13) * v, (0.5 - u) * (0.17 + 0.05 * v), 0.60 - 0.30 * v - 0.03 * np.maximum(0, 1 - np.abs(u - 0.5) * 3) * smooth(v * 3 - 2)], -1)

    def hem(c, d):
        e = np.minimum(0.085 + 0.025 * c.q[:, 1] / 0.3 - np.abs(c.q[:, 0]), 0.315 - c.q[:, 1])
        d = lay(d, gold()(c), ((np.abs(e - 0.017) < 0.0045) & (c.q[:, 2] > -0.5)).astype(np.float32))
        return emblem(d, c, (0, 0.13), 0.055, -1)
    out.append(sheet(tab, (6, 5), (60, 60), 0.014, cloth(team=1.0, more=hem)).on(lambda v: {"tab": smooth((0.60 - v[:, 2]) / 0.08), "hips": 1 - smooth((0.60 - v[:, 2]) / 0.08)}).set(name="tabard"))
    return out


def head():
    """A beaked helm, all in pale steel, with one slit."""
    y = lambda *p: [(a, b, c) for a, b, c in p]
    helm = block(y((-0.13, 0.075, 1.12), (-0.135, 0.09, 1.25), (-0.09, 0.075, 1.36), (0.0, 0.06, 1.415), (0.06, 0.05, 1.40), (0.05, 0.118, 1.25), (0.05, 0.11, 1.12), (0.10, 0.085, 1.29), (0.12, 0.08, 1.12)), 0.018, steel(STEEL_PALE, wear=0.8), both=True)
    out = [helm.set(name="helm", dens=1.2)]
    beak = block(y((0.08, 0.107, 1.235), (0.075, 0.105, 1.10), (0.155, 0.055, 1.225), (0.215, 0.0, 1.205), (0.15, 0.05, 1.09), (0.17, 0.0, 1.075)), 0.01, steel(STEEL, grooves=lambda q: np.where((q[:, 2] < 1.19) & (q[:, 2] > 1.11) & (np.abs(q[:, 1]) > 0.02), np.abs((q[:, 2] / 0.022) % 1 - 0.5) * 0.022, 9)), both=True)
    out.append(beak.set(name="beak", dens=1.3))
    slit = block(y((0.075, 0.106, 1.243), (0.075, 0.104, 1.27), (0.158, 0.045, 1.24), (0.14, 0.045, 1.272), (0.18, 0.0, 1.238), (0.155, 0.0, 1.272)), 0.0, light(*EMBER, by=lambda c: smooth(1.1 - np.abs(np.abs(c.q[:, 1]) - 0.045) / 0.045), heat=0.85), both=True, cut=0)
    out.append(slit.set(name="slit", dens=1.4))
    brow = block(y((0.07, 0.112, 1.27), (0.06, 0.112, 1.31), (0.17, 0.045, 1.27), (0.14, 0.045, 1.315), (0.195, 0.0, 1.268), (0.155, 0.0, 1.33)), 0.007, gold(), both=True)
    out.append(brow.set(name="brow"))
    crest = block(y((-0.15, 0.018, 1.23), (-0.19, 0.014, 1.28), (-0.12, 0.024, 1.42), (-0.02, 0.026, 1.485), (0.075, 0.02, 1.455), (0.12, 0.014, 1.385), (-0.05, 0.024, 1.38)), 0.008, steel(STEEL_PALE, team=1.0), both=True)
    out.append(crest.set(name="crest", dens=1.2))
    return [p.on("head").move(0, 0, -1.10).scale(0.95).move(0.015, 0, 1.075) for p in out]


def pack():
    """The furnace: a drum lying across, fire behind bars, two stacks, and shells in a row."""
    out = [block([(-0.20, 0.20, 0.72), (-0.20, 0.20, 1.08), (-0.38, 0.17, 0.74), (-0.36, 0.17, 1.02), (-0.30, 0.18, 1.12)], 0.02, steel(STEEL_DARK), both=True).set(name="pack", dens=0.8)]
    fire = lathe([(-0.16, 0.0), (-0.16, 0.10), (0.16, 0.10), (0.16, 0.0)], 12, 64, light(*EMBER, by=lambda c: smooth(c.noise(0.06, 2, 80) * 1.7 - 0.4)), 0.0, "y").move(-0.385, 0, 0.90)
    out.append(fire.set(name="fire", dens=0.8))
    rib = lathe([(-0.022, 0.085), (-0.022, 0.12), (-0.012, 0.128), (0.012, 0.128), (0.022, 0.12), (0.022, 0.085)], 12, 64, steel(STEEL), 0.003, "y")
    plain_ = rib.copy()
    for i, y in enumerate((-0.165, -0.055, 0.055, 0.165)):
        out.append((rib if i == 0 else plain_.copy().set(twin=rib)).move(-0.385, y, 0.90).set(name="rib"))
    pipe = lathe([(0, 0.036), (0.02, 0.044), (0.24, 0.044), (0.245, 0.056), (0.31, 0.056), (0.312, 0.046), (0.245, 0.036), (0.24, 0.0)], 9, 48, lambda c: lay(raw("#565a65", 0.45, 0.6, rings=0.03)(c), light(*EMBER, by=lambda c: smooth(1.2 - c.q[:, 2] / 0.03))(c), ((c.q[:, 0] > 0.19) & (c.q[:, 0] < 0.25) & (c.q[:, 2] < 0.0365)).astype(np.float32)), 0.004, "z").rot("y", -14).move(-0.30, 0.13, 1.06)
    out += both(pipe.set(name="stack"))
    return [p.on("pack") for p in out]


def cannon():
    x, y, z = AXIS
    out = []
    barrel = lathe([(-0.02, 0.0), (-0.02, 0.10), (0.05, 0.115), (0.36, 0.105), (0.38, 0.13), (0.44, 0.13), (0.46, 0.11), (0.60, 0.115), (0.62, 0.15), (0.66, 0.158), (0.74, 0.158), (0.76, 0.145), (0.76, 0.11), (0.64, 0.095), (0.63, 0.0)], 14, 96,
                   steel(STEEL_DARK, wear=1.0, more=lambda c, d: _bore(c, d)), 0.007).move(0.12, y, z)
    out.append(barrel.set(name="barrel", use=1.4))
    drum = lathe([(-0.10, 0.0), (-0.10, 0.10), (-0.085, 0.145), (0.085, 0.145), (0.10, 0.10), (0.10, 0.0)], 14, 96, steel(STEEL_PALE, wear=0.9), 0.006, flute=lambda a, al, r: np.where((r > 0.12), r - 0.022 * smooth((np.cos(a * 6) - 0.45) * 3), r))
    for k in range(6):
        a = TAU * (k + 0.5) / 6
        drum.add(lathe([(-0.112, 0.0), (-0.112, 0.026), (-0.09, 0.03)], 6, 20, light(*EMBER, by=lambda c: np.full(c.n, 0.35), heat=0.8), 0.002).move(0, 0.085 * math.cos(a), 0.085 * math.sin(a)), lo=False)
    out.append(drum.move(0.02, y, z).on("drum").set(name="drum", alone=True))
    stock = block([(-0.08, -0.05, -0.07), (-0.08, 0.05, -0.07), (-0.08, -0.055, 0.09), (-0.08, 0.055, 0.09), (-0.30, -0.035, -0.06), (-0.30, 0.035, -0.06), (-0.32, -0.04, 0.05), (-0.32, 0.04, 0.05)], 0.012, steel(STEEL)).move(0, y, z)
    out.append(stock.set(name="stock"))
    frame_ = block([(-0.12, -0.045, 0.13), (-0.12, 0.045, 0.13), (0.18, -0.045, 0.13), (0.18, 0.045, 0.13), (-0.08, -0.03, 0.185), (-0.08, 0.03, 0.185), (0.14, -0.03, 0.185), (0.14, 0.03, 0.185)], 0.01, steel(STEEL, team=0.0, more=bands((), 0))).move(0, y, z)
    out.append(frame_.set(name="top strap"))
    for hand, top in (("hand.R", z - 0.06), ("hand.L", z - 0.09)):
        W = J[hand]
        g = lathe([(-0.10, 0.02), (-0.09, 0.026), (0.07, 0.024), (0.08, 0.02)], 7, 32, leather("#3a2418"), 0.004, "z")
        out.append(g.move(*(HOLD[hand])).set(name="handle", dens=0.6))
    arm_ = block([(-0.02, -0.03, 0.0), (0.05, -0.03, 0.0), (-0.02, 0.03, 0.0), (0.05, 0.03, 0.0), (-0.02, -0.03, 0.09), (0.05, -0.03, 0.09), (-0.02, 0.03, 0.09), (0.05, 0.03, 0.09)], 0.008, steel(STEEL_DARK))
    a1, a2 = arm_, arm_.copy()
    out.append(a1.move(HOLD["hand.L"][0] - 0.015, (HOLD["hand.L"][1] + y) / 2, z - 0.115).set(name="bracket"))
    out.append(a2.set(twin=a1).move(HOLD["hand.R"][0] - 0.015, (HOLD["hand.R"][1] + y) / 2, z - 0.10).set(name="bracket"))
    for p in out:
        if p.bone == "root":
            p.on("gun")
    return out


def _bore(c, d):
    x, r = c.q[:, 0], c.q[:, 2]
    d = lay(d, gold()(c), (((x > 0.37) & (x < 0.45) & (r > 0.115)) | ((x > 0.615) & (x < 0.655) & (r > 0.12))).astype(np.float32))
    d = lay(d, ink("#0a0908")(c), ((x > 0.625) & (r < 0.112)).astype(np.float32))
    d = tone_(c, d, ((x > 0.66) & (r > 0.112)).astype(np.float32), STEEL_PALE)
    return lay(d, light(*EMBER, by=lambda c: np.full(c.n, 0.3), heat=0.7)(c), ((x > 0.17) & (x < 0.33) & (np.abs(np.sin(c.q[:, 1] / 0.105 * 2)) > 0.93)).astype(np.float32))


def tone_(c, d, k, col):
    d["col"] = mix(d["col"], np.tile(rgb(col), (c.n, 1)) * (0.85 + 0.3 * c.noise(0.12, 3, 61))[:, None], k)
    return d


def _hold(hand):
    """Where the fist closes: its frame's own (0.05, -0.02, 0)."""
    W, E = J[hand], J[hand.replace("hand", "fore")]
    f, g = W - E, V(0, 0, 1)
    f = norm(f[None])[0]
    g = norm((g - f * (g @ f))[None])[0]
    q = -0.016 if hand.endswith("L") else 0.016
    return W + f * 0.06 + np.cross(g, f) * q * 1.2, f, g


HOLD = {h: _hold(h)[0] for h in ("hand.L", "hand.R")}


def sapper(textures=True):
    m = Model("sapper", "humans")
    m.zoom = 1.14
    man = Man(m, J, 1.12)
    for k in ("fore.L", "shin.L"):
        m.bone("flesh." + k, J[k], k)
    m.bones["flesh.fore.R"] = (tuple(J["fore.R"]), "fore.R")
    m.bone("tab", (0.23, 0, 0.60), "hips")
    m.bone("fauld.L", (0, 0.25, 0.62), "hips")
    m.bone("pack", (-0.2, 0, 0.95), "chest")
    m.bone("gun", AXIS + (0, 0, 0), "chest")
    m.bone("drum", AXIS + (0.02, 0, 0), "gun")
    m.bone("tip", AXIS + (0.90, 0, 0), "gun")
    m.add(suit(), both(*legs()), arm("L"), arm("R"), both(*pads()), body(), head(), pack(), cannon())
    parts = [p.scale(1.32) for p in gauntlet()]
    plain_ = [p.copy() for p in parts]
    for side in "LR":
        at, along, up = _hold("hand." + side)
        for p, c in zip(parts, plain_):
            p = p if side == "L" else c.scale(1, -1, 1).set(twin=p)
            m.add(p.aim(along, up, J["hand." + side]).on("hand." + side).set(name="gauntlet", dens=1.2, use=1.4))
    clips(m, man)
    m.build(textures)
    return m


def clips(m, man):
    rest = man.rest
    stand = {"L": (0.10, 0.23, 0, 0, 14), "R": (-0.11, -0.22, 0, 0, -26)}
    L_OUT, R_OUT = (0.2, 1, -0.75), (-1, -0.75, -0.1)

    def arms(p):
        man.grip(p, "R", "gun", R_OUT)
        man.grip(p, "L", "gun", L_OUT)
        man.pads(p, 0.25)

    def trail(loop, wind=(0, 0, 0)):
        def after(poses, s):
            hang(poses, s, [("tab", rest("tab") + Vector((0.03, 0, -0.3)))], loop, stiff=70, damp=7, weight=6, wind=wind, limit=55, floor=0.02)
            hang(poses, s, [(f"fauld.{q}", rest(f"fauld.{q}") + Vector((0, 0, -0.2))) for q in "LR"], loop, stiff=260, damp=11, weight=3, limit=20)
            hang(poses, s, [("pack", rest("pack") + Vector((-0.2, 0, 0.05)))], loop, stiff=700, damp=16, weight=0, limit=8)
        return after

    def idle(p, t):
        b = wave(t, 2)
        shift = wave(t, 1, 0.1)
        look = ease(t, (0, 0), (0.1, 0), (0.18, 30), (0.36, 30), (0.46, -34), (0.66, -34), (0.78, 0), (1, 0))
        heft = ease(t, (0.78, 0), (0.83, 1, "out"), (0.9, -0.25, "in"), (0.95, 0))        # hitches the gun up
        p.move("hips", 0, 0.016 * shift, -0.03 - 0.005 * b - 0.012 * max(-heft, 0) * 2)
        p.turn("hips", x=1.6 * shift, z=-10).turn("chest", x=-2 * shift, y=3 - 1.6 * b, z=6 + 0.12 * look)
        p.turn("head", y=2 + b, z=0.8 * look)
        p.move("gun", 0.0, 0, -0.04 + 0.006 * b + 0.05 * heft).turn("gun", y=9 - 1.5 * b - 7 * heft, z=6)
        man.feet(p, stand)
        arms(p)

    stride = 1.6

    def walk(p, t):
        man.run(p, t, stride, 0.40, 9, 0.8, 0.03, 0.17, 0.06)
        p.move("gun", 0.02 * math.cos(TAU * (t - 0.1)), 0, -0.02 - 0.022 * math.cos(2 * TAU * (t - 0.29)))
        p.turn("gun", y=-2 + 3.5 * math.cos(2 * TAU * (t - 0.32)), z=-14 * math.cos(TAU * (t - 0.07)) + 6)
        arms(p)

    def attack(p, t):
        s = t * 1.05
        brace = ease(s, (0, 0.5), (0.13, 1), (0.6, 1), (1.05, 0.5))
        kick = ease(s, (0.16, 0), (0.20, 1, "out"), (0.28, 0.85), (0.62, 0))
        sway = ease(s, (0.17, 0), (0.27, 1, "out"), (0.50, -0.22), (0.68, 0.0))
        p.move("hips", -0.02 - 0.085 * sway + 0.02 * brace, 0, -0.055 * brace - 0.03 * sway)
        p.turn("hips", y=5 * brace - 11 * sway, z=-22)
        p.turn("chest", y=4 * brace - 13 * sway, z=14 - 9 * kick)
        p.to("head", turn(y=2 - 9 * sway + 5 * brace, z=-2, x=5))
        p.move("gun", 0.05 * brace - 0.20 * kick, 0, 0.03 * brace + 0.02 * kick)
        R = turn(y=-15 * kick - 4 * settle(s, 0.5, 0.6, 4, 9), z=0)
        p.to("gun", R)
        spin = ease(s, (0.55, 0), (0.80, 60), (0.84, 64), (0.88, 60))
        p.turn("drum", x=spin if s < 1.049 else 60)
        man.feet(p, {"L": (0.20, 0.20, 0, 0, 2), "R": (-0.20 - 0.03 * sway, -0.20, 0, 0, -48)})
        arms(p)

    def death(p, t):
        s = t * 1.3
        man.fall_back(p, s, 0.62, 0.21)
        man.drop(p, s, "gun", 0.14, 0.60, (0.30, -0.52, 0.16), turn(x=70, y=4, z=-38))

    def death2(p, t):
        s = t * 1.6
        man.crumple(p, s, 0.24)
        # he leans on the cannon before he goes over
        man.drop(p, s, "gun", 0.10, 0.40, (0.34, -0.30, 0.17), turn(x=-40, y=10, z=16))
    torn = {}

    def burst(p, t):
        """Blown apart: helm, a forearm, a leg, a shoulder and the cannon part from him; what was in the plate stays."""
        s = t * 1.5
        man.fall_back(p, s, 0.56, 0.21)
        p.move("hips", -0.22 * ease(s, (0, 0), (0.56, 1, "out")), 0, 0.30 * math.sin(math.pi * min(s / 0.56, 1)))
        tear(p, s, torn, [("head", (-0.5, 0.7, 3.4), (200, -420, 60), 0.10, turn(x=80, z=40)), ("fore.L", (0.8, 1.3, 2.9), (300, 420, 90), 0.09, turn(y=40, z=70)),
                          ("shin.R", (0.9, -1.0, 2.3), (160, -400, -60), 0.12, turn(y=-86, z=-30)), ("pad.L", (-0.4, 1.7, 2.8), (420, 80, 120), 0.10, turn(x=100, z=20)),
                          ("gun", (1.0, -0.9, 2.3), (200, 90, -160), 0.16, turn(x=70, y=4, z=-38))])
        if s > 0.02:
            for up, b in (("arm.L", "fore.L"), ("thigh.R", "shin.R")):
                p.put("flesh." + b, p.point(up, rest(b)))
                p.size("flesh." + b, 0.02)
    m.info["stride"] = stride
    m.clip("idle", 5.0, idle, True, trail(True))
    m.clip("walk", 0.5, walk, True, trail(True, (-5, 0, 0)))
    m.clip("attack", 1.05, attack, False, trail(False), hit=0.17)
    m.clip("death", 1.3, death, False, trail(False))
    m.clip("death2", 1.5, burst, False, trail(False))
    m.clip("death3", 1.6, death2, False, trail(False))
