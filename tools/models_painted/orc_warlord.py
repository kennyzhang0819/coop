"""The Hex Warlord: everybody else of the Blight is led by one light; six lead him, and so he leads the rest. They hang from an iron
wheel, a church's chandelier, that the growth out of his back holds round his head like a crown. He plucks them from it and throws
them; the wheel turns on and brings the next. Tall and narrow where the Hulk is broad, a long cape behind him."""
from blight_brush import *
from model import *

HIP, KNEE, ANKLE = V(-0.05, 0.23, 1.20), V(0.07, 0.29, 0.69), V(-0.08, 0.31, 0.22)
SH, EL, WR = V(-0.02, 0.60, 2.26), V(-0.16, 0.96, 1.76), V(0.36, 1.02, 1.46)
HEAD, JAW = V(0.10, 0, 2.58), V(0.20, 0, 2.60)
O = V(0.24, 0, 2.78)                                 # the middle of his skull
WHEEL, RIM = V(0.02, 0, 3.16), 1.06                  # the crown: its middle and how wide
LONG = 0.42                                          # how deep the lights hang under it
IRON = "#3c3d49"


def at_rim(i):
    a = math.radians(30 + 60 * i)
    return WHEEL + V(math.cos(a), math.sin(a), 0) * RIM


def iron(col=IRON, rusty=0.35, team=None):
    def f(c):
        n = c.noise(0.34, 2, 9)
        a = mix(tile(c, col), tile(c, "#6a4536"), step(0.72 - 0.25 * rusty, 0.80 - 0.25 * rusty, n))
        d = plain(c, a * (0.92 + 0.2 * c.noise(0.5, 1, 3))[:, None], 0.5, 0.2, edge="#a6a8b6", edgy=0.9)
        if team is not None:
            k = team(c).astype(np.float32)
            d["col"] = mix(d["col"], tile(c, "#a29ca0"), k)
            d["team"] = np.maximum(d["team"], k)
        return d
    return f


def dyed(hem=None, more=None):
    def f(c):
        n = c.noise(0.4, 2, 11)
        a = tile(c, "#9a9498") * (0.92 + 0.22 * n)[:, None]
        k = np.zeros(c.n, np.float32) if hem is None else hem(c).astype(np.float32)
        d = plain(c, mix(a, tile(c, "#4c444c"), k), 0.95, edgy=0.2)
        d["team"] = 1 - k
        if more is not None:
            d = more(c, d) or d
        return d
    return f


def clay():
    c = Clay()
    c.ball((0.0, 0, 2.02), (0.36, 0.50, 0.42), "chest", 0.10)
    c.tube([(-0.02, 0, 1.90), (-0.05, 0, 1.58), (-0.05, 0, 1.28)], [0.34, 0.25, 0.29], "chest", 0.10)
    c.tube([(-0.03, 0, 2.30), (0.05, 0, 2.48), (0.14, 0, 2.62)], [0.20, 0.15, 0.13], "chest", 0.06)
    c.both("tube", [(0.0, 0.1, 2.34), (-0.02, 0.38, 2.36), SH], [0.17, 0.18, 0.16], "chest", 0.08)
    c.ball((-0.05, 0, 1.24), (0.27, 0.34, 0.20), "hips", 0.08)
    c.both("tube", [HIP, (HIP + KNEE) / 2 + (0.02, 0, 0), KNEE], [0.19, 0.17, 0.125], "thigh.L", 0.06)
    c.both("tube", [KNEE, (KNEE + ANKLE) / 2 + (-0.02, 0, 0.04), ANKLE], [0.125, 0.14, 0.095], "shin.L", 0.04)
    c.both("tube", [ANKLE, (0.02, 0.32, 0.11), (0.17, 0.335, 0.085)], [0.115, 0.115, 0.095], "foot.L", 0.05, flat=((0, 0, 1), 0.85))
    c.field(lambda P: P[:, 2] - 0.004, (-0.5, -0.6, -0.2), (0.6, 0.6, 0.004), None, 0.01, True)
    for q, s in ((1, "L"), (-1, "R")):
        m = V(1, q, 1)
        c.ball(SH * m, 0.19, f"arm.{s}", 0.05)
        c.tube([SH * m, (SH + EL) / 2 * m, EL * m], [0.165, 0.145, 0.105], f"arm.{s}", 0.05)
        c.ball(EL * m, 0.115, f"fore.{s}", 0.04)
        c.tube([EL * m, (EL * 0.6 + WR * 0.4) * m, WR * m], [0.11, 0.14, 0.085], f"fore.{s}", 0.04)
        c.tube([WR * m, (WR + (0.14, 0, -0.03)) * m], [0.09, 0.115], f"hand.{s}", 0.04, flat=((0.2, 0, 0.98), 0.65))
    c.dent = lambda P: -0.02 * (noise(P, 0.25, 2, 50) - 0.5)
    return c


def flesh(c):
    sick = [((-0.30, 0, 2.25), 0.40)]
    skin = hide("#3f394c", "#2a2634", "#655c72", sick=sick, veins=0.0, rot=0.0, fold=0.2, size=1.6)
    out = []
    for name, bones, tris in (("trunk", ("chest", "hips", "thigh.L", "shin.L", "foot.L", "thigh.R", "shin.R", "foot.R", None), 2300), ("arm.L", ("arm.L", "fore.L", "hand.L"), 800), ("arm.R", ("arm.R", "fore.R", "hand.R"), 800)):
        k = Clay()
        k.vols, k.dent = [v for v in c.vols if v.bone in bones], c.dent
        out.append(mould(k, tris, 0.015, skin, reach=0.05, bind=0.045).set(name="flesh " + name, dens=0.85))
    palm = WR + (0.14, 0, -0.03)
    for y, l in ((0.085, 0.92), (0.03, 1.10), (-0.03, 1.10), (-0.085, 0.95)):
        out += both(spur([palm + (-0.02, y, 0.0), palm + V(0.13, y * 1.4, 0.03) * l, palm + V(0.25, y * 1.7, -0.02) * l, palm + V(0.33, y * 1.8, -0.15) * l], [0.050, 0.043, 0.034, 0.004], fang("#a59c8f", "#5b5462"), (5, 5)).on("fingers.L").set(name="finger", dens=0.9))
    out += both(spur([palm + (-0.05, -0.08, 0), palm + (0.05, -0.19, -0.02), palm + (0.14, -0.20, -0.11)], [0.048, 0.040, 0.004], fang("#a59c8f", "#5b5462"), (5, 4)).on("fingers.L").set(name="thumb", dens=0.9))
    return out


def skull():
    c = Clay()
    o = O
    c.ball(o + (-0.03, 0, 0.05), (0.235, 0.190, 0.195), "head", 0.06)
    c.tube([o + (0.07, -0.165, 0.085), o + (0.190, 0, 0.060), o + (0.07, 0.165, 0.085)], [0.050, 0.064, 0.050], "head", 0.035)
    c.both("tube", [o + (0.185, 0.095, -0.055), o + (0.06, 0.170, -0.060), o + (-0.08, 0.155, -0.03)], [0.036, 0.042, 0.030], "head", 0.025)
    c.ball(o + (0.155, 0, -0.095), (0.085, 0.098, 0.080), "head", 0.03)
    sock = o + (0.172, 0.082, 0.005)
    c.both("ball", sock, (0.085, 0.064, 0.050), None, 0.02, cut=True)
    c.both("tube", [o + (0.27, 0.018, -0.035), o + (0.20, 0.030, -0.075)], [0.018, 0.030], None, 0.012, cut=True)
    out = [mould(c, 1100, 0.0095, bone_face(sock, (0.095, 0.068, 0.054)), reach=0.03).on("head").set(name="head", dens=1.35)]
    eye = ball(0.040, 8, 20, ember("#fff0ff", "#b04cff", 1.0, by=lambda c_: step(0.4, 0.95, c_.N[:, 0] * 0.65 + c_.N[:, 2] * 0.6)))      # his are of the light's own colour
    out += both(eye.scale(0.8, 1.35, 0.62).rot("x", 20).move(*(sock + (-0.015, 0, 0))).on("head").set(name="eye", dens=2.0))
    j = Clay()
    j.both("tube", [o + (-0.05, 0.155, -0.10), o + (0.02, 0.165, -0.235), o + (0.17, 0.115, -0.285), o + (0.265, 0.0, -0.275)], [0.045, 0.060, 0.058, 0.064], "jaw", 0.03, fine=9)
    j.tube([o + (0.24, 0, -0.28), o + (0.29, 0, -0.40)], [0.055, 0.022], "jaw", 0.03)
    out.append(mould(j, 420, 0.010, bone_face(None), reach=0.03).on("jaw").set(name="jaw", dens=1.1))
    low = [spur([o + (x, y, -0.255), o + (x + 0.02, y * 1.05, -0.255 + l)], [0.028, 0.006], fang("#c9c1ae"), (4, 2), (10, 8)) for x, y, l in ((0.262, 0.034, 0.085), (0.262, -0.034, 0.085), (0.215, 0.092, 0.115), (0.215, -0.092, 0.115))]
    top = [spur([o + (x, y, -0.145), o + (x + 0.008, y * 1.03, -0.145 - l)], [0.028, 0.006], fang("#c9c1ae"), (4, 2), (10, 8)) for x, y, l in ((0.225, 0.0, 0.08), (0.215, 0.060, 0.08), (0.215, -0.060, 0.08), (0.16, 0.100, 0.06), (0.16, -0.100, 0.06))]
    for group, b in ((low, "jaw"), (top, "head")):
        group[0].add(*group[1:])
        out.append(group[0].on(b).set(name="teeth"))
    out.append(ball(0.11, 6, 12, lambda c_: plain(c_, "#1a0d10", 0.6, edgy=0.1)).scale(1.25, 1.05, 0.75).move(*(o + (0.06, 0, -0.15))).on("head").set(name="maw", dens=0.3))
    # a war helm, open at the face, with a comb in the owner's colour and two long horns swept back
    h = Clay()
    h.ball(o + (-0.045, 0, 0.085), (0.275, 0.235, 0.225), "head", 0.05)
    h.ball(o + (0.26, 0, -0.06), (0.26, 0.175, 0.185), None, 0.03, cut=True)
    h.field(lambda P: P[:, 2] - (o[2] - 0.02 - 0.55 * np.clip(o[0] - 0.02 - P[:, 0], 0, 0.3)), o - 0.5, o + 0.5, None, 0.02, True)
    h.tube([o + (0.245, 0, 0.16), o + (0.262, 0, 0.06), o + (0.262, 0, -0.03)], [0.030, 0.034, 0.018], "head", 0.03)
    out.append(mould(h, 620, 0.011, iron(rusty=0.1), reach=0.04).on("head").set(name="helm", dens=1.1))
    comb = slab([(-0.33, 0.02), (-0.30, 0.20), (-0.20, 0.33), (-0.04, 0.39), (0.12, 0.36), (0.24, 0.25), (0.255, 0.14), (0.10, 0.25), (-0.06, 0.28), (-0.22, 0.17)], 0.055, 0.012, dyed())
    out.append(comb.move(*(o + (-0.035, 0, 0.02))).on("head").set(name="comb", dens=1.0, soft=30))
    out += both(spur([o + (-0.02, 0.20, 0.12), o + (-0.05, 0.38, 0.17), o + (-0.19, 0.53, 0.26), o + (-0.38, 0.56, 0.42)], [0.080, 0.068, 0.046, 0.004], fang("#a59c88", "#5d5348"), (7, 7)).on("head").set(name="horn", dens=0.9))
    out.append(spur([(0.06, 0, 2.50), (0.14, 0, 2.62), (0.20, 0, 2.70)], [0.06, 0.055, 0.035], fang(), (5, 2)).on("chest").set(name="neck bone", dens=0.5))
    return out


def crown():
    """The wheel, its six lights, and the two arms of growth that hold it."""
    out = []
    a = np.linspace(0, TAU, 25)
    ring = limb([WHEEL + V(math.cos(t), math.sin(t), 0) * RIM for t in a], [(0.088, 0.066)] * 25, (6, 30), (16, 200), iron(rusty=0.45), caps=(False, False))
    out.append(ring.on("wheel").set(name="rim", soft=60, dens=0.9, reach=0.03))
    for i in range(6):
        p = at_rim(i)
        r = norm(p - WHEEL)
        t = math.radians(60 * i)
        q = WHEEL + V(math.cos(t), math.sin(t), 0) * RIM                                    # between two lights a tooth, as crowns have
        o = norm(q - WHEEL)
        out.append(spur([q + (0, 0, 0.02), q + o * 0.03 + (0, 0, 0.16), q + o * 0.07 + (0, 0, 0.30)], [0.055, 0.045, 0.005], growth(glow=0.5), (5, 3)).on("wheel").set(name="tooth", dens=0.7))
        b = f"light{i + 1}"
        low = p - (0, 0, LONG)
        out.append(tight(p, low + (0, 0, 0.10), 0.020, lambda c: plain(c, "#7a46c8", 0.5, edgy=0.4)).on(b).set(name="thread", dens=0.5, ghost=True))
        out += lamp(low, 0.165, b)
    pts = {"L": [(-0.26, 0.20, 2.20), (-0.56, 0.42, 2.34), (-0.86, 0.62, 2.72), (-0.84, 0.66, 3.12)]}

    def cane(c):
        t = np.clip(c.q[:, 0] / 1.3, 0, 1)
        ringed = step(0.30, 0.0, np.abs(np.sin(c.q[:, 0] * 13)))
        return plain(c, mix(tile(c, "#3a1d78"), tile(c, "#7540c4"), step(0.05, 0.9, t)) * (1 - 0.3 * ringed)[:, None], 0.5, edge="#b890f4", edgy=0.6)

    def who(P):
        t = smooth((P[:, 2] - 2.30) / 0.45)
        return {"chest": 1 - t, "hold": t}
    out += both(limb([V(*p) for p in pts["L"]], [0.155, 0.125, 0.095, 0.060], (7, 9), (32, 110), cane, up=(0, 1, 0)).on(who).set(name="holder", soft=75, reach=0.03, dens=0.9))
    for s in (1, -1):
        e = V(-0.84, 0.66 * s, 3.14)
        for d in ((0.10, 0.10 * s, 0.10), (-0.12, 0.03 * s, 0.09), (0.03, -0.13 * s, 0.08)):                                # it grips the rim
            d = V(*d)
            out.append(spur([e - (0, 0, 0.06), e + d * 0.9 - (0, 0, 0.02), e + d * 0.8 + (0, 0, 0.10), e + d * 0.25 + (0, 0, 0.13)], [0.045, 0.042, 0.032, 0.006], cane, (4, 4)).on("hold").set(name="grip", dens=0.6))
    return out


def dress(c):
    out = []
    # a cape from both shoulders to the heels, six marks in a ring on it: his sign
    def cape(u, v):
        s = (u - 0.5) * 2
        w = 0.66 + 0.34 * v ** 0.8
        torn = 1 - 0.10 * np.abs(((u * 5.5) % 1) * 2 - 1) - 0.05 * np.cos(u * 15)
        x = -0.20 - 0.32 * (1 - s * s) ** 0.5 * np.clip(v * 5, 0, 1) - 0.30 * v ** 1.3 + 0.045 * np.cos(s * 9) * v
        return np.stack([x - 0.02 * s * s, -s * w, 2.44 - 2.16 * v * torn - 0.10 * s * s * (1 - v)], -1)

    def sign(c_, d):
        y, z = c_.P[:, 1], c_.P[:, 2] - 1.42
        e = np.full(c_.n, 9.0)
        for i in range(6):
            a = math.radians(60 * i)
            e = np.minimum(e, np.hypot(y - 0.30 * math.cos(a), z - 0.30 * math.sin(a)) - 0.060)
        e = np.minimum(e, np.abs(np.hypot(y, z) - 0.30) - 0.016)
        k = step(0.010, -0.004, e)
        d["col"] = mix(d["col"], tile(c_, "#cfc3a4"), k)
        d["team"] = d["team"] * (1 - k)
        return d
    bones = ((2.10, "cape1"), (1.40, "cape2"), (0.75, "cape3"))

    def who(P):
        z = P[:, 2]
        a, b_, d = smooth((2.34 - z) / 0.35), smooth((1.62 - z) / 0.40), smooth((0.98 - z) / 0.40)
        return {"chest": 1 - a, "cape1": a * (1 - b_), "cape2": a * b_ * (1 - d), "cape3": a * b_ * d}
    hem = lambda c_: step(0.52, 0.44, c_.P[:, 2] + 0.06 * np.sin(c_.P[:, 1] * 11))
    out.append(sheet(cape, (12, 11), (110, 130), 0.026, dyed(hem, sign), bump=lambda u, v: 0.014 * np.sin(u * 31) * v).on(who).set(name="cape", dens=0.95))

    def panel(y0, wide, x0, x1, z0, long):
        def fn(u, v):
            s = (u - 0.5) * 2
            tip = 1 - 0.16 * np.abs(((u * 2.5) % 1) * 2 - 1)
            return np.stack([x0 + (x1 - x0) * v - 0.05 * s * s, y0 - s * wide * (1 + 0.12 * v), z0 - long * v * tip], -1)
        return fn
    low = lambda z: (lambda c_: step(z + 0.08, z, c_.P[:, 2] + 0.03 * np.sin(c_.P[:, 1] * 23)))
    hold = lambda b: (lambda P: (lambda t: {"hips": 1 - t, b: t})(smooth((1.34 - P[:, 2]) / 0.14)))
    out.append(sheet(panel(0, 0.20, 0.27, 0.36, 1.40, 0.92), (6, 7), (60, 80), 0.024, dyed(low(0.60)), bump=lambda u, v: 0.008 * np.sin(u * 17) * v).on(hold("flap")).set(name="tabard", dens=0.9))
    dark = lambda c_: plain(c_, tile(c_, "#3f3a48") * (0.9 + 0.3 * c_.noise(0.3, 2, 4))[:, None], 0.95, edge="#6b6478", edgy=0.3)
    side = sheet(lambda u, v: np.stack([0.20 - 0.40 * u + 0.02 * np.cos(u * 12) * v, 0.335 + 0.15 * v + 0.04 * np.sin(u * 9) * v, 1.36 - 0.86 * v * (1 - 0.14 * np.abs(((u * 2.5) % 1) * 2 - 1))], -1), (6, 6), (60, 80), 0.024, dark)
    sides = both(side)
    for p, s in zip(sides, "LR"):
        out.append(p.on(hold(f"side.{s}")).set(name="skirt", dens=0.8))
    P, Out = around(1.38, 0.285, 0.345, 18, -0.05, 0)
    out.append(strap(P + Out * 0.012, Out, 0.13, 0.045, iron(rusty=0.2), closed=True, lo=16, hi=90).on("hips").set(name="belt", dens=0.9))
    out.append(ball(0.085, 7, 22, bone_face(None)).scale(0.55, 1.0, 1.0).move(0.255, 0, 1.385).on("hips").set(name="buckle", dens=1.0))
    # breastplate, and shoulders as broad as a door
    k = Clay()
    k.ball((0.07, 0, 2.02), (0.39, 0.54, 0.40), "chest", 0.06)
    k.field(lambda P_: P_[:, 0] - 0.02 - 0.25 * np.abs(P_[:, 1]), (-0.6, -0.7, 1.4), (0.6, 0.7, 2.6), None, 0.03, True)
    out.append(mould(k, 520, 0.014, iron(rusty=0.25), reach=0.05).on("chest").set(name="breast", dens=0.9))
    for z, w, r_ in ((2.20, 0.44, 0.040), (2.07, 0.47, 0.044), (1.94, 0.43, 0.042), (1.82, 0.34, 0.036)):                   # somebody's ribs, nailed over it
        def on(y):
            f = max(1 - (y / 0.54) ** 2 - ((z - 2.02) / 0.40) ** 2, 0.02)
            return V(0.07 + 0.39 * f ** 0.5 + 0.005, y, z - 0.10 * (1 - y / w))
        out += both(spur([on(0.03), on(w * 0.45), on(w * 0.80), on(w) + (-0.02, 0, 0.03)], [r_, r_, r_ * 0.85, 0.010], fang("#c3bba6", "#6d6460"), (6, 4)).on("chest").set(name="rib", dens=0.8))
    for q, s in ((1, "L"), (-1, "R")):
        m = V(1, q, 1)
        for i, (dz, r, y) in enumerate(((0.10, (0.33, 0.30, 0.22), 0.10), (-0.10, (0.29, 0.25, 0.20), 0.15))):
            g = Clay()
            ctr = (SH + V(-0.02, y, dz)) * m
            g.ball(ctr, r, f"arm.{s}", 0.03)
            g.field(lambda P_, z=ctr[2] - 0.09 - 0.05 * i: P_[:, 2] - z, ctr - 0.6, ctr + 0.6, None, 0.02, True)
            trim = (lambda c_, z=ctr[2] - 0.06 - 0.05 * i: step(0.06, 0.085, c_.P[:, 2] - z)) if i == 0 else None
            out.append(mould(g, 330, 0.013, iron(rusty=0.15 + 0.2 * i, team=trim), reach=0.04).on(f"arm.{s}").set(name=f"shoulder {i}", dens=0.95))
        for x, l in ((-0.16, 0.30), (0.05, 0.38)):
            a0 = (SH + V(x, 0.16, 0.26)) * m
            out.append(spur([a0, a0 + V(-0.02, 0.08, 0.55 * l) * m, a0 + V(-0.06, 0.06, l) * m], [0.060, 0.048, 0.004], fang(), (6, 4)).on(f"arm.{s}").set(name="spike", dens=0.7))
        d = norm((WR - EL) * m)
        n_ = norm(np.cross(d, (0, 0, 1)))
        u_ = np.cross(n_, d)
        t = TAU * np.arange(14) / 14
        R_ = np.cos(t)[:, None] * n_ + np.sin(t)[:, None] * u_
        out.append(strap((EL * 0.30 + WR * 0.70) * m + R_ * 0.125, R_, 0.26, 0.040, iron(rusty=0.1), closed=True, lo=10, hi=60).on(f"fore.{s}").set(name="bracer", dens=0.9))
    for s in (1, -1):
        g = Clay()
        g.ball(KNEE * (1, s, 1) + (0.07, 0, 0.0), (0.12, 0.13, 0.17), "shin", 0.03)
        out.append(mould(g, 150, 0.012, iron(rusty=0.2), reach=0.03).on(f"shin.{'L' if s > 0 else 'R'}").set(name="knee", dens=0.8))
        for y, x in ((0.25, 0.20), (0.335, 0.235), (0.415, 0.19)):
            out.append(spur([(x - 0.02, y * s, 0.085), (x + 0.06, y * s, 0.080), (x + 0.13, y * s, 0.010)], [0.052, 0.042, 0.005], fang(), (5, 2)).on(f"foot.{'L' if s > 0 else 'R'}").set(name="toe", dens=0.8))
    return out


def orc_warlord(textures=True):
    m = Model("orc_warlord", "blight")
    b = m.bone
    b("hips", (-0.05, 0, 1.28))
    b("chest", (-0.05, 0, 1.55), "hips")
    b("head", HEAD, "chest")
    b("jaw", JAW, "head")
    b("arm.L", SH, "chest")
    b("fore.L", EL, "arm.L")
    b("hand.L", WR, "fore.L")
    b("fingers.L", tuple(WR + (0.16, 0, -0.03)), "hand.L")
    b("tip", tuple(WR * (1, -1, 1) + (0.34, 0, -0.06)), "hand.R")
    b("thigh.L", HIP, "hips")
    b("shin.L", KNEE, "thigh.L")
    b("foot.L", ANKLE, "shin.L")
    b("hold", (-0.50, 0, 2.38), "chest")
    b("wheel", tuple(WHEEL), "hold")
    for i in range(6):
        b(f"light{i + 1}", tuple(at_rim(i)), "wheel")
    b("cape1", (-0.36, 0, 2.30), "chest")
    b("cape2", (-0.60, 0, 1.55), "cape1")
    b("cape3", (-0.72, 0, 0.92), "cape2")
    b("flap", (0.28, 0, 1.34), "hips")
    b("side.L", (-0.02, 0.34, 1.34), "hips")
    c = clay()
    m.add(flesh(c), skull(), crown(), dress(c))
    import orc_warlord_moves
    orc_warlord_moves.clips(m)
    m.build(textures)
    return m
