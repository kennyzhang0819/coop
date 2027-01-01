"""The Bloater: he has swallowed the light that led him. The stalk runs over his head and down his throat, and it glows through the
stretched skin of his belly, with what else he has swallowed afloat in it. Two barrel hoops hold him together, for the time being."""
from blight_brush import *
from model import *

MID = V(0.10, 0, 0.66)                               # of his belly
BR = V(0.47, 0.51, 0.46)
HEAD, JAW = V(0.10, 0, 1.13), V(0.17, 0, 1.12)
SH, EL, WR = V(-0.10, 0.34, 1.02), V(-0.08, 0.60, 0.86), V(0.16, 0.68, 0.74)
HIP, KNEE, ANKLE = V(-0.04, 0.20, 0.34), V(0.03, 0.25, 0.22), V(-0.03, 0.27, 0.10)
MOUTH = V(0.32, 0, 1.24)
STALK = [(-0.26, 0.04, 1.04), (-0.44, 0.14, 1.30), (-0.38, 0.33, 1.57), (-0.06, 0.45, 1.70), (0.28, 0.40, 1.60), (0.44, 0.20, 1.37), (0.33, 0.03, 1.215)]     # past his ear, so that one sees his face
AX, UP = norm(V(0.86, 0, 0.55)), norm(V(-0.55, 0, 0.86))       # where the belly looks, and up on it


def body():
    """All of him as one lump: cloth and hoops lie on it. What is built are its parts (split), or the skin would stretch when he bursts."""
    c = Clay()
    c.ball(MID, BR, "belly", 0.06)
    c.ball((-0.14, 0, 0.98), (0.25, 0.32, 0.21), "chest", 0.10)
    c.ball((-0.16, 0, 0.50), (0.28, 0.32, 0.25), "hips", 0.10)
    c.tube([(-0.06, 0, 1.06), (0.04, 0, 1.13), (0.12, 0, 1.17)], [0.17, 0.13, 0.11], "chest", 0.06)
    c.both("ball", SH, (0.115, 0.11, 0.115), "arm.L", 0.05)
    c.both("tube", [SH, (SH + EL) / 2 + (0, 0, 0.01), EL], [0.105, 0.095, 0.072], "arm.L", 0.04)
    c.both("tube", [EL, EL * 0.5 + WR * 0.5 + (0, 0.01, 0), WR], [0.075, 0.095, 0.058], "fore.L", 0.03)
    c.both("tube", [WR, WR + (0.075, -0.01, -0.03)], [0.060, 0.072], "hand.L", 0.025, flat=((0.4, 0, 0.9), 0.75))
    c.both("tube", [HIP, (HIP + KNEE) / 2, KNEE], [0.17, 0.15, 0.115], "thigh.L", 0.06)
    c.both("tube", [KNEE, ANKLE], [0.115, 0.085], "shin.L", 0.04)
    c.both("tube", [ANKLE, (0.05, 0.285, 0.065), (0.13, 0.30, 0.055)], [0.085, 0.080, 0.070], "foot.L", 0.04, flat=((0, 0, 1), 0.85))
    for y, x in ((0.225, 0.19), (0.305, 0.215), (0.375, 0.175)):
        c.both("tube", [(0.06, 0.30 + (y - 0.30) * 0.6, 0.06), (x, y, 0.045)], [0.050, 0.042], "foot.L", 0.02)
    c.field(lambda P: P[:, 2] - 0.003, (-0.4, -0.6, -0.1), (0.4, 0.6, 0.003), None, 0.008, True)
    c.dent = lambda P: -0.016 * (noise(P, 0.14, 2, 50) - 0.5)
    return c


def skull2(x, y):
    """Distance to a skull of about one unit, drawn flat: (outside, holes)."""
    head_ = np.minimum(np.hypot(x / 1.0, (y - 0.12) / 0.92) - 0.62, np.maximum(np.abs(x) - 0.33, np.abs(y + 0.50) - 0.26))
    eyes = np.minimum(np.hypot((np.abs(x) - 0.25) / 1.0, (y - 0.02) / 1.1) - 0.19, np.maximum(np.abs(x) * 1.6 + (y + 0.25) * 0.9, -(y + 0.36)) - 0.06)
    teeth = np.maximum(np.abs(np.abs(x) - 0.12) - 0.035, np.abs(y + 0.62) - 0.14)
    return head_, np.minimum(eyes, teeth)


def belly_skin(old):
    def f(c):
        d = old(c)
        w = norm((c.P - MID) / BR)
        s, t, u = w[:, 1], w @ UP, w @ AX
        n = c.noise(0.25, 2, 15)
        r = np.hypot(s / 0.80, t / 0.74) + 0.14 * (n - 0.5) + 3 * (u < 0) + 4 * (np.abs(((c.P - MID) / BR) ** 2 @ np.ones(3) - 1) > 0.25)
        thin = step(0.98, 0.72, r)                                                     # where the skin is stretched
        k = step(0.84, 0.30, r)
        glow = mix(tile(c, "#7a2fd0"), tile(c, "#d9a2ff"), k)
        glow = mix(glow, tile(c, "#fbeaff"), step(0.55, 0.0, np.hypot(s, t - 0.28) + 0.1 * (n - 0.5)))
        for x0, y0, size, turn_ in ((-0.27, 0.06, 0.37, 0.30), (0.34, -0.10, 0.29, -0.45)):
            x, y = (s - x0) / size, (t - y0) / size
            x, y = x * math.cos(turn_) - y * math.sin(turn_), x * math.sin(turn_) + y * math.cos(turn_)
            a, b = skull2(x, y)
            glow = mix(glow, tile(c, "#4a1f8c"), step(0.05, -0.03, a) * step(-0.04, 0.03, b) * 0.95)
        vein = step(0.055, 0.02, np.abs(np.sin(np.arctan2(t, s) * 4.5 + 2.2 * np.sin(r * 5) + 3 * n)) * r) * step(0.62, 0.85, r)
        glow = mix(glow, tile(c, "#3a1670"), vein * 0.8)
        d["col"] = mix(d["col"], glow, thin)
        d["emit"] = np.maximum(d["emit"] * (1 - thin), thin * 0.92)
        d["edgy"] = d["edgy"] * (1 - thin)
        lip = step(0.72, 0.90, r) * step(1.14, 0.98, r) * (1 - thin)
        d["col"] = mix(d["col"], tile(c, "#574063"), lip * 0.8)
        return d
    return f


def split(c):
    """Belly, chest, arms and legs each a closed piece of its own."""
    out = {}
    for name, bones in (("belly", ("belly",)), ("chest", ("chest",)), ("arm.L", ("arm.L", "fore.L", "hand.L")), ("arm.R", ("arm.R", "fore.R", "hand.R")), ("legs", ("hips", "thigh.L", "shin.L", "foot.L", "thigh.R", "shin.R", "foot.R", None))):
        k = Clay()
        k.vols = [v for v in c.vols if v.bone in bones]
        k.dent = c.dent
        out[name] = k
    return out


def flesh(c):
    sick = [((-0.28, 0, 1.06), 0.22)]
    old = hide("#57504a", "#37322f", "#7c7264", sick=sick, veins=0.0, rot=0.0, fold=0.2, size=1.3, wounds=[((-0.06, 0.28, 0.98), 0.10), ((-0.06, -0.28, 0.98), 0.10), ((-0.10, 0, 0.66), 0.17)])
    out = []
    for name, k in split(c).items():
        p = mould(k, {"belly": 900, "chest": 620, "legs": 1000}.get(name, 420), 0.011, belly_skin(old) if name == "belly" else old, reach=0.05, bind=0.03)
        if name in ("belly", "chest"):
            p.bone = name
        out.append(p.set(name="flesh " + name, dens=1.25 if name == "belly" else 1.0))
    for y, l in ((0.055, 0.9), (0.0, 1.05), (-0.055, 0.95)):
        a = WR + V(0.085, -0.01 + y, -0.035)
        out += both(spur([a, a + V(0.07, y * 0.7, 0.0) * l, a + V(0.125, y * 0.9, -0.05) * l, a + V(0.13, y * 0.9, -0.12) * l], [0.038, 0.034, 0.026, 0.003], fang(), (5, 4)).on("hand.L").set(name="finger", dens=0.9))
    for y, x in ((0.225, 0.19), (0.305, 0.215), (0.375, 0.175)):
        out += both(spur([(x - 0.02, y, 0.05), (x + 0.035, y * 1.01, 0.045), (x + 0.075, y * 1.02, 0.006)], [0.040, 0.032, 0.004], fang(), (5, 2)).on("foot.L").set(name="toe"))
    return out


def head():
    """Thrown back, the jaw out of its hinge round the stalk."""
    c, o = Clay(), V(0.17, 0, 1.28)
    c.ball(o + (-0.05, 0, 0.03), (0.165, 0.145, 0.135), "head", 0.05)
    c.tube([o + (0.03, -0.12, 0.085), o + (0.11, 0, 0.080), o + (0.03, 0.12, 0.085)], [0.036, 0.046, 0.036], "head", 0.025)
    c.both("tube", [o + (0.135, 0.085, -0.005), o + (0.04, 0.135, -0.02), o + (-0.06, 0.125, -0.01)], [0.030, 0.034, 0.024], "head", 0.02)
    c.tube([o + (0.13, -0.07, 0.01), o + (0.165, 0, 0.02), o + (0.13, 0.07, 0.01)], [0.034, 0.036, 0.034], "head", 0.02)
    sock = o + (0.100, 0.072, 0.045)
    c.both("ball", sock, (0.060, 0.045, 0.036), None, 0.015, cut=True)
    c.tube([o + (0.20, 0, -0.06), o + (0.08, 0, -0.09), o + (-0.02, 0, -0.12)], [0.10, 0.095, 0.07], None, 0.02, cut=True)
    bare = bone_face(sock, (0.070, 0.050, 0.040))
    hid = hide("#6e655c", "#4c453f", "#8c8272", fold=0.2, rot=0.0, veins=0.0, size=0.8)

    def face(c_):
        a = hid(c_)
        t = step(-0.02, 0.02, c_.P[:, 0] - o[0] - 0.02 + 0.05 * np.sin(c_.P[:, 1] * 30))
        return lay(a, bare(c_), t)
    out = [mould(c, 760, 0.0078, face, reach=0.025).on("head").set(name="head", dens=1.3)]
    eye = ball(0.030, 8, 20, ember("#ffe0a0", "#ff3c0a", 1.0, by=lambda c_: step(0.5, 0.95, c_.N[:, 0] * 0.5 + c_.N[:, 2] * 0.75)))
    out += both(eye.scale(0.8, 1.3, 0.75).rot("x", 20).move(*(sock + (-0.010, 0, 0))).on("head").set(name="eye", dens=2.2))
    j = Clay()
    j.both("tube", [o + (-0.05, 0.12, -0.05), o + (0.02, 0.135, -0.16), o + (0.17, 0.095, -0.205), o + (0.25, 0.0, -0.195)], [0.034, 0.046, 0.044, 0.046], "jaw", 0.025, fine=9)
    out.append(mould(j, 300, 0.008, bone_face(None), reach=0.025).on("jaw").set(name="jaw", dens=1.1))
    low = [spur([o + (x, y, -0.18), o + (x + 0.03, y * 1.12, -0.18 + l)], [0.024, 0.004], fang("#d0c8b4"), (4, 2), (10, 8)) for x, y, l in ((0.245, 0.045, 0.10), (0.245, -0.045, 0.10), (0.17, 0.088, 0.07), (0.17, -0.088, 0.07))]
    top = [spur([o + (x, y, -0.005), o + (x + 0.01, y * 1.05, -0.005 - l)], [0.024, 0.004], fang("#d0c8b4"), (4, 2), (10, 8)) for x, y, l in ((0.165, 0.040, 0.085), (0.165, -0.040, 0.085), (0.12, 0.088, 0.055), (0.12, -0.088, 0.055))]
    for group, b in ((low, "jaw"), (top, "head")):
        group[0].add(*group[1:])
        out.append(group[0].on(b).set(name="teeth"))
    out.append(ball(0.085, 6, 12, ember("#e9b8ff", "#8a38e0", 1.0)).scale(1.2, 1.0, 0.5).move(*(o + (0.07, 0, -0.115))).on("head").set(name="throat", dens=0.4))
    return out


def stalk():
    pts = np.array(STALK, float)

    def who(P):
        t = np.array([np.argmin(np.linalg.norm(spline(pts, np.linspace(0, 1, 61)) - p, axis=1)) / 60 for p in P])
        a, b, e = 1 - smooth((t - 0.05) / 0.2), smooth((t - 0.38) / 0.22), smooth((t - 0.76) / 0.20)
        return {"chest": a, "stalk1": (1 - a) * (1 - b), "stalk2": (1 - a) * b * (1 - e), "head": e}

    def cane(c):
        t = np.clip(c.q[:, 0] / 1.9, 0, 1)
        gulp = step(0.30, 0.0, np.abs(np.sin(c.q[:, 0] * 11)))
        d = plain(c, mix(tile(c, "#3a1d78"), tile(c, "#8048d4"), step(0.05, 0.9, t)) * (1 - 0.30 * gulp)[:, None], 0.5, edge="#b890f4", edgy=0.6)
        return d
    bulge = lambda u, v: 0.010 * np.cos(v * 40)
    out = [limb(pts, [0.125, 0.112, 0.098, 0.088, 0.080, 0.074, 0.066], (7, 16), (40, 170), cane, up=(0, 1, 0), bump=bulge).on(who).set(name="stalk", soft=75, reach=0.03, dens=0.9)]
    for at, d, l, r in (((-0.34, 0.10, 1.02), (-1, 0.7, 0.8), 0.34, 0.075), ((-0.34, -0.12, 1.00), (-1, -0.8, 0.6), 0.28, 0.066)):
        out.append(crystal(at, d, l, r, 5, int(l * 100), 0.4, growth(), 0.05, 0.08).on("chest").set(name="growth", dens=0.8))
    return out


def dress(c):
    """A cape over his shoulders, his shirt burst long ago; and the hoops."""
    def region(P):
        x, y, z = P.T
        a = np.arctan2(y, x + 0.10)
        t = 0.075 * np.abs(((a * 3.2 + 0.3) % 2) - 1)
        low = np.where(np.abs(a) < 1.25, 1.02, 0.66) + 0.10 * np.sin(a * 2)
        return np.maximum.reduce([low + 1.2 * t - z, x - 0.16 + 0.30 * np.abs(y) - t, z - 1.16, 0.09 - np.hypot((x + 0.30) * 0.9, y - 0.05), y - 0.36 - t])
    fold = lambda P: -0.014 * (1 - 2 * np.abs(np.sin(np.arctan2(P[:, 1], P[:, 0] + 0.10) * 5.5)) ** 0.7) * np.clip((1.14 - P[:, 2]) * 4, 0.1, 1)

    def dye(c_):
        n = c_.noise(0.22, 2, 11)
        e = step(-0.030, -0.012, c_.q[:, 0])
        d = plain(c_, mix(tile(c_, "#9a9498"), tile(c_, "#6b6360"), e) * (0.94 + 0.2 * n)[:, None], 0.95, edgy=0.2)
        d["team"][:] = 1.0
        return d
    only = Clay()
    only.vols, only.dent = [v for v in c.vols if v.bone in ("belly", "chest", "hips", "arm.L", "arm.R")], c.dent
    p = (drape(only, 0.035, region, 900, 0.011, dye, folds=fold, reach=0.04, soft=60, inner=0.03, q=lambda P: np.column_stack([region(P), P[:, 0], P[:, 1]])))
    p.bone = only.bind(0.05, ("chest", "arm.R"))
    out = [p.set(name="cape", dens=1.0)]

    def flap(u, v):
        s = (u - 0.5) * 2
        tip = 1 - 0.30 * np.abs(((u * 2.5) % 1) * 2 - 1)
        return np.stack([0.40 - 0.30 * s * s * 0.5 - 0.16 * v, -s * (0.20 + 0.03 * v), 0.30 - 0.20 * v * tip], -1)

    def plain_dye(c_):
        d = plain(c_, tile(c_, "#9a9498") * (0.95 + 0.2 * c_.noise(0.2, 2, 5))[:, None], 0.95, edgy=0.2)
        d["team"][:] = 1.0
        return d
    out.append(sheet(flap, (7, 3), (60, 40), 0.02, plain_dye).on("hips").set(name="loin", dens=0.8))

    def iron(c_):
        n = c_.noise(0.3, 2, 9)
        a = mix(tile(c_, "#4e4f58"), tile(c_, "#6b4a38"), step(0.60, 0.70, n) * 0.8)
        edge = step(0.035, 0.042, np.abs(c_.q[:, 1]))
        return plain(c_, mix(a, tile(c_, "#777a86"), edge * 0.6), 0.5, 0.2, edge="#a5a8b4", edgy=0.8)
    for z, tilt in ((0.42, 0.05), (0.80, -0.06)):
        h = np.sqrt(max(1 - ((z - MID[2]) / BR[2]) ** 2, 0.05))
        P, O = around(z, BR[0] * h, BR[1] * h, 20, MID[0], 0, tilt=lambda a, k=tilt: k * math.cos(a))
        P = only.snap(P)
        out.append(strap(P + O * 0.012, O, 0.095, 0.030, iron, closed=True, lo=20, hi=130).on("belly").set(name="hoop", dens=0.9, reach=0.05))
    return out


def bloater(textures=True):
    m = Model("bloater", "blight")
    b = m.bone
    b("hips", (-0.08, 0, 0.42))
    b("belly", tuple(MID), "hips")
    b("chest", (-0.14, 0, 0.90), "hips")
    b("head", HEAD, "chest")
    b("jaw", JAW, "head")
    b("tip", MOUTH, "head")
    b("arm.L", SH, "chest")
    b("fore.L", EL, "arm.L")
    b("hand.L", WR, "fore.L")
    b("stalk1", STALK[0], "chest")
    b("stalk2", STALK[3], "stalk1")
    b("thigh.L", HIP, "hips")
    b("shin.L", KNEE, "thigh.L")
    b("foot.L", ANKLE, "shin.L")
    c = body()
    m.add(flesh(c), head(), stalk(), dress(c))
    import bloater_moves
    bloater_moves.clips(m)
    m.build(textures)
    return m
