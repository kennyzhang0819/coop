"""The Tall One: the grave digger. He has buried them all and none of them is where he put them; so he goes out at night with his spade and sends
them back. He is as thin as a post and goes in his good coat and tall hat, out of which the growth has come like smoke, and it holds the light
before his face. On his back he has his own coffin, made to measure: nobody else would fit."""
from blight_bosses import *

J = dict(HIP=V(-0.04, 0.17, 1.70), KNEE=V(0.10, 0.24, 0.93), ANKLE=V(-0.06, 0.27, 0.15), SH=V(0.02, 0.42, 2.60), EL=V(-0.14, 0.66, 1.92), WR=V(0.28, 0.64, 1.36))
HIP, KNEE, ANKLE, SH, EL, WR = (J[k] for k in ("HIP", "KNEE", "ANKLE", "SH", "EL", "WR"))
R_ = V(1, -1, 1)
BEAM = norm(V(0.80, 0.06, -0.60))                       # from the fist toward the blade
GRIP = WR * R_ + V(0.13, 0.01, -0.06)
BLADE, END = 0.98, 1.74                                 # where the iron begins and ends, from the fist
O = V(0.36, 0, 3.02)                                    # the middle of his skull
HEAD = V(0.20, 0, 2.86)
HAT = O + V(-0.06, 0, 0.13)
LAMP = V(1.02, 0, 3.10)
STALK = [HAT + V(-0.05, 0, 0.50), HAT + V(-0.02, 0.03, 0.86), HAT + V(0.22, 0.03, 1.10), HAT + V(0.56, 0, 1.00), HAT + V(0.74, 0, 0.72)]
BOX = V(-0.36, 0, 0)                                    # the coffin: its floor against his back
LONG, DEEP = 3.34, 0.54
FOOT = 0.62                                             # how high its foot end hangs


def wool(base="#4b4653", dark="#2a2633", light="#77707f", wide=0.075, worn=True):
    """Good black cloth that has been out in all weathers: moth grey, green with mud at the hem."""
    def f(c):
        k = np.sin(c.P[:, 1] / wide + 3.0 * noise(c.P, 0.5, 1, 31) * 2.4 + 1.2 * c.P[:, 2])
        a = mix(tile(c, dark), tile(c, base), step(-0.8, -0.45, k))
        a = mix(a, tile(c, light), step(0.66, 0.90, k) * 0.55)
        if worn:
            a = mix(a, tile(c, "#4f5140"), step(1.10, 0.70, c.P[:, 2] + 0.22 * (c.noise(0.3, 2, 9) - 0.5)) * 0.75)
        return plain(c, a * (0.92 + 0.18 * c.noise(0.5, 2, 6))[:, None], 0.95, edge=light, edgy=0.45)
    return f


def body():
    c = Clay()
    c.ball((-0.04, 0, 1.76), (0.17, 0.24, 0.17), "hips", 0.08)
    c.tube([(-0.04, 0, 1.72), (-0.06, 0, 2.02), (-0.02, 0, 2.30)], [0.19, 0.165, 0.22], "chest", 0.08)
    c.ball((0.0, 0, 2.42), (0.22, 0.35, 0.27), "chest", 0.08)
    c.both("tube", [(-0.02, 0.1, 2.66), (-0.02, 0.28, 2.68), SH], [0.12, 0.125, 0.125], "chest", 0.06)
    c.tube([(0.0, 0, 2.62), (0.08, 0, 2.78), (0.18, 0, 2.88)], [0.14, 0.10, 0.085], "chest", 0.05)
    for q, s in ((1, "L"), (-1, "R")):
        m = V(1, q, 1)
        c.ball(SH * m + V(0, 0, 0.03), 0.145, f"arm.{s}", 0.05)
        c.tube([SH * m, (SH + EL) / 2 * m, EL * m], [0.125, 0.105, 0.085], f"arm.{s}", 0.05)
        c.ball(EL * m, 0.095, f"fore.{s}", 0.04)
        c.tube([EL * m, (EL * 0.5 + WR * 0.5) * m, (EL * 0.14 + WR * 0.86) * m], [0.09, 0.100, 0.118], f"fore.{s}", 0.04)
    c.both("tube", [HIP, (HIP + KNEE) / 2, KNEE], [0.145, 0.105, 0.078], "thigh.L", 0.05)
    c.both("ball", KNEE + (0.02, 0, 0), 0.088, "shin.L", 0.03)
    c.both("tube", [KNEE, (KNEE + ANKLE) / 2 + (-0.02, 0, 0), ANKLE + (0, 0, 0.10)], [0.076, 0.086, 0.092], "shin.L", 0.03)
    c.dent = lambda P: -0.014 * (noise(P, 0.2, 2, 50) - 0.5) + 0.010 * np.sin(P[:, 2] * 30 + 5 * noise(P, 0.4, 1, 52)) * (P[:, 2] < 1.6)
    return c


def dressed(c):
    """Coat, a front that was white, trousers with a stripe."""
    P = c.P
    x, y, z = P.T
    coat = wool()(c)
    a = coat["col"]
    leg = z < 1.66
    line = step(0.25, 0.45, np.sin(np.arctan2(y - np.sign(y) * 0.22, x) * 6))
    a = np.where((leg)[:, None], mix(tile(c, "#3c3a3f"), tile(c, "#6c6660"), line * 0.8), a)
    a = mix(a, tile(c, "#4f5140"), leg * step(0.60, 0.30, z + 0.15 * (c.noise(0.2, 2, 9) - 0.5)) * 0.8)
    wide = np.interp(z, [1.95, 2.10, 2.55, 2.72], [0.0, 0.05, 0.145, 0.12])
    front = step(0.012, -0.004, np.abs(y) - wide) * (x > 0.02) * (np.abs(y) < 0.3)
    a = mix(a, mix(tile(c, "#a79c86"), tile(c, "#d2c7ae"), step(0.0, 0.5, np.sin(z * 46))), front)
    lapel = step(0.012, -0.004, np.abs(np.abs(y) - wide - 0.045) - 0.040) * (x > 0.02) * (z > 2.06) * (np.abs(y) < 0.3)
    a = mix(a, tile(c, "#8a8290"), lapel * 0.9)
    for zz in (1.90, 2.02, 2.20, 2.34, 2.48):
        b = step(0.030, 0.020, np.hypot(y, z - zz)) * (x > 0.05)
        a = mix(a, tile(c, "#2a2230" if zz > 2.1 else "#a88a4c"), b)
    d = plain(c, a, 0.95, edge="#8f8796", edgy=0.45)
    return d


def flesh(c):
    out = []
    for name, bones_, tris in (("trunk", ("chest", "hips", "thigh.L", "shin.L", "thigh.R", "shin.R", None), 1900), ("arm.L", ("arm.L", "fore.L"), 520), ("arm.R", ("arm.R", "fore.R"), 520)):
        k = Clay()
        k.vols, k.dent = [v for v in c.vols if v.bone in bones_], c.dent
        out.append(mould(k, tris, 0.013, dressed, reach=0.045, bind=0.045).set(name="clothes " + name, dens=1.0))
    for q, s in ((1, "L"), (-1, "R")):
        m = V(1, q, 1)
        d = norm((WR - EL) * m)
        a_ = norm(np.cross(d, V(0, 0, 1)))
        b_ = np.cross(a_, d)
        t = TAU * np.arange(12) / 12
        ring = np.cos(t)[:, None] * a_ + np.sin(t)[:, None] * b_
        out.append(strap((EL * 0.14 + WR * 0.86) * m + ring * 0.112, ring, 0.10, 0.034, linen("#b5aa94", "#8a806c", "#d6ccb4", 0.04), closed=True, lo=10, hi=50).on(f"fore.{s}").set(name="cuff", dens=0.8))
    # shoes, long and split
    shoe = lambda c_: plain(c_, mix(tile(c_, "#2b252b"), tile(c_, "#55494a"), step(0.2, 0.7, c_.N[:, 2])), 0.5, edge="#8d7c74", edgy=0.7)
    for s in (1, -1):
        k = Clay()
        k.tube([(-0.17, 0.27 * s, 0.085), (0.02, 0.275 * s, 0.11), (0.22, 0.285 * s, 0.085), (0.38, 0.29 * s, 0.07)], [0.085, 0.105, 0.10, 0.07], f"foot.{'L' if s > 0 else 'R'}", 0.03, flat=((0, 0, 1), 0.85))
        k.tube([(-0.05, 0.27 * s, 0.10), (-0.06, 0.27 * s, 0.24)], [0.105, 0.098], f"foot.{'L' if s > 0 else 'R'}", 0.04)
        k.field(lambda P: P[:, 2] - 0.004, (-0.5, -0.6, -0.2), (0.6, 0.6, 0.004), None, 0.01, True)
        out.append(mould(k, 300, 0.012, shoe, reach=0.03).on(f"foot.{'L' if s > 0 else 'R'}").set(name="shoe", dens=0.9))
        for y in (0.25, 0.32):
            out.append(spur([(0.36, y * s, 0.075), (0.46, y * s, 0.07), (0.52, y * s, 0.015)], [0.034, 0.028, 0.004], fang(), (5, 2)).on(f"foot.{'L' if s > 0 else 'R'}").set(name="toe", dens=0.7))
    # hands of bone: one open, one round the spade
    bone = fang("#bdb39f", "#6d6257")
    palm = WR + V(0.10, 0, -0.10)
    k = Clay()
    k.tube([WR + (-0.01, 0, 0.02), palm], [0.066, 0.086], "hand.L", 0.03, flat=((0.6, 0, 0.8), 0.55))
    k.tube([WR * R_ + (-0.01, 0, 0.02), GRIP + V(-0.02, 0, 0.06)], [0.066, 0.075], "hand.R", 0.03)
    fist(k, "hand.R", GRIP, BEAM, 0.088)
    out.append(mould(k, 760, 0.010, lambda c_: plain(c_, mix(tile(c_, "#8f8472"), tile(c_, "#c2b8a3"), step(0.1, 0.5, c_.noise(0.1, 2, 4) + 0.3 * c_.N[:, 2])), 0.7, edge="#e2d9c4", edgy=0.7), reach=0.03).set(name="hands", dens=1.1))
    for y, l in ((0.072, 0.92), (0.026, 1.08), (-0.024, 1.08), (-0.070, 0.94)):
        out.append(spur([palm + (-0.02, y, 0.0), palm + V(0.11, y * 1.5, -0.06) * l, palm + V(0.19, y * 1.8, -0.18) * l, palm + V(0.20, y * 1.8, -0.34) * l], [0.034, 0.032, 0.026, 0.005], bone, (5, 6)).on("fingers.L").set(name="finger", dens=0.9))
    out.append(spur([palm + (-0.05, -0.06, 0.02), palm + (0.03, -0.15, -0.05), palm + (0.08, -0.16, -0.17)], [0.034, 0.030, 0.005], bone, (5, 4)).on("hand.L").set(name="thumb", dens=0.9))
    return out


def skull():
    """Long, with the smile of one who has time."""
    c = Clay()
    o = O
    c.ball(o + (-0.05, 0, 0.07), (0.185, 0.145, 0.165), "head", 0.05)
    c.ball(o + (0.07, 0, -0.10), (0.095, 0.095, 0.15), "head", 0.05)
    c.tube([o + (0.05, -0.125, 0.07), o + (0.135, 0, 0.055), o + (0.05, 0.125, 0.07)], [0.034, 0.045, 0.034], "head", 0.03)
    c.both("tube", [o + (0.12, 0.072, -0.06), o + (0.02, 0.130, -0.06), o + (-0.08, 0.118, -0.03)], [0.030, 0.034, 0.024], "head", 0.02)
    sock = o + V(0.118, 0.063, 0.005)
    c.both("ball", sock, (0.072, 0.050, 0.052), None, 0.015, cut=True)
    c.both("tube", [o + (0.19, 0.014, -0.055), o + (0.14, 0.022, -0.10)], [0.014, 0.024], None, 0.01, cut=True)
    out = [mould(c, 1000, 0.0085, bone_face(sock, (0.080, 0.054, 0.056), "#c0b7a4", "#7d7263"), reach=0.03).on("head").set(name="head", dens=1.5)]
    eye = ball(0.030, 8, 20, ember("#fff0ff", "#b04cff", 1.0))
    out += both(eye.scale(0.8, 1.1, 0.9).move(*(sock + (-0.012, 0, 0.0))).on("head").set(name="eye", dens=1.6))
    j = Clay()
    j.both("tube", [o + (-0.05, 0.110, -0.10), o + (-0.02, 0.105, -0.27), o + (0.09, 0.065, -0.335), o + (0.145, 0.0, -0.335)], [0.032, 0.040, 0.040, 0.046], "jaw", 0.025, fine=9)
    out.append(mould(j, 360, 0.009, bone_face(None, col="#c0b7a4", shade="#7d7263"), reach=0.03).on("jaw").set(name="jaw", dens=1.1))
    teeth = lambda c_: plain(c_, mix(tile(c_, "#3a2c30"), tile(c_, "#e3dac4"), step(0.10, 0.22, np.abs(((np.arctan2(c_.P[:, 1], c_.P[:, 0] - o[0] + 0.10) * 9) % 1) - 0.5))), 0.6, edgy=0.2)
    for z, b, h in ((-0.232, "head", 0.060), (-0.288, "jaw", 0.050)):
        a = np.radians(np.linspace(-62, 62, 9))
        p = [o + V(-0.02 + 0.165 * math.cos(t), 0.100 * math.sin(t), z) for t in a]
        out.append(strap(p, [V(math.cos(t), math.sin(t), 0) for t in a], h, 0.030, teeth, lo=8, hi=70).on(b).set(name="teeth", dens=1.3))
    out.append(ball(0.075, 6, 12, lambda c_: plain(c_, "#1a0d10", 0.6, edgy=0.1)).scale(1.2, 0.95, 1.1).move(*(o + (0.03, 0, -0.23))).on("head").set(name="maw", dens=0.3))
    # whiskers of the growth
    for s in (1, -1):
        for k, (x, z, l) in enumerate(((0.00, -0.10, 0.22), (-0.03, -0.16, 0.28), (0.02, -0.22, 0.24))):
            out.append(spur([o + (x, 0.115 * s, z), o + (x - 0.02, 0.175 * s, z - l * 0.45), o + (x + 0.02, 0.16 * s, z - l)], [0.034, 0.030, 0.004], growth(glow=0.2), (5, 3)).on("jaw").set(name="whisker", dens=0.6))
    # a stand-up collar
    def collar(u, v):
        a = math.radians(38) + (TAU - math.radians(76)) * u
        r = 0.135 + 0.055 * v
        return np.stack([0.10 + r * np.cos(a) * 1.0 + 0.07 * v, r * np.sin(a) * 1.12, 2.68 + 0.27 * v + 0.10 * (r * np.cos(a))], -1)
    out.append(sheet(lambda u, v: collar(u, 1 - v), (12, 3), (80, 24), 0.024, linen("#b5aa94", "#8a806c", "#d6ccb4", 0.05)).on("chest").set(name="collar", dens=0.9))
    return out


def hat():
    """Tall, leaning, its lid torn up by what came out of it."""
    lean = lambda z: -0.10 * z - 0.05 * z ** 2
    felt = lambda c: plain(c, mix(tile(c, "#312c38"), tile(c, "#575060"), step(0.45, 0.62, c.noise(0.18, 2, 5) + 0.18 * c.N[:, 2])), 0.9, edge="#8d8496", edgy=0.6)

    def bend(p):
        for g in (p.lo, p.hi):
            z = g.v[:, 2].copy()
            g.v[:, 0] += lean(np.clip(z, 0, None))
            g.v[:, 2] += 0.05 * g.v[:, 0] * (z < 0.06)
        return p.move(*HAT)
    out = [bend(lathe([(-0.02, 0.10), (-0.025, 0.28), (-0.005, 0.305), (0.02, 0.30), (0.035, 0.185), (0.08, 0.178), (0.34, 0.172), (0.56, 0.215), (0.575, 0.205), (0.56, 0.15), (0.50, 0.0)], 15, 64, felt, 0.008, "z")).on("hat").set(name="hat", dens=1.2)]
    out.append(bend(lathe([(0.05, 0.176), (0.055, 0.198), (0.165, 0.194), (0.17, 0.170)], 15, 60, lambda c: plain(c, mix(tile(c, "#14101a"), tile(c, "#2f2739"), step(0.0, 0.6, np.sin(c.P[:, 2] * 160))), 0.9, edgy=0.3), 0.006, "z")).on("hat").set(name="band", dens=0.8))
    lid = lathe([(0.0, 0.0), (0.0, 0.20), (0.03, 0.205), (0.035, 0.0)], 13, 50, felt, 0.006, "z").rot("y", -62).move(*(HAT + V(lean(0.56) - 0.24, 0.02, 0.70)))
    out.append(lid.on("hat").set(name="lid", dens=0.8))
    # crape, two long ends down his back
    for s in (1, -1):
        def fn(u, v, s=s):
            w = (u - 0.5) * 0.17 * (1 + 0.3 * v)
            return np.stack([HAT[0] - 0.19 - 0.16 * v - 0.05 * np.sin(v * 5), HAT[1] + s * (0.05 + 0.10 * v) + w, HAT[2] + 0.12 - 0.95 * v * (1 - 0.12 * np.abs(((u * 2) % 1) * 2 - 1))], -1)
        out.append(sheet(fn, (4, 8), (30, 90), 0.018, lambda c: plain(c, mix(tile(c, "#19141f"), tile(c, "#3d3349"), step(-0.2, 0.4, np.sin(c.P[:, 1] * 70 + c.P[:, 2] * 5))), 0.9, edge="#6e6280", edgy=0.4)).on("crape" + ("L" if s > 0 else "R")).set(name="crape", dens=0.8))

    def who(P):
        b = smooth((P[:, 0] - (HAT[0] + 0.10)) / 0.25)
        return {"stalk1": 1 - b, "stalk2": b}

    def cane(c):
        ringed = step(0.30, 0.0, np.abs(np.sin(c.q[:, 0] * 13)))
        return plain(c, mix(tile(c, "#3a1d78"), tile(c, "#7540c4"), step(0.05, 1.3, c.q[:, 0])) * (1 - 0.3 * ringed)[:, None], 0.5, edge="#b890f4", edgy=0.6)
    out.append(limb([HAT + V(-0.03, 0, 0.30)] + STALK, [0.13, 0.125, 0.095, 0.072, 0.052, 0.030], (8, 13), (32, 130), cane, up=(0, 1, 0)).on(who).set(name="stalk", dens=1.0, soft=70))
    for a, l in ((60, 0.30), (150, 0.36), (235, 0.28), (320, 0.34)):
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        o = HAT + V(lean(0.5), 0, 0.50)
        out.append(spur([o + d * 0.08, o + d * 0.17 + (0, 0, 0.10), o + d * (0.20 + l * 0.35) + (0, 0, 0.12 + l * 0.6)], [0.055, 0.050, 0.005], growth(glow=0.5), (5, 4)).on("hat").set(name="sprout", dens=0.7))
    e = STALK[-1]
    out.append(tight(e + (0, 0, 0.02), LAMP + (0, 0, 0.12), 0.020, lambda c_: plain(c_, "#7a46c8", 0.5, edgy=0.4)).on("bud").set(name="thread", dens=0.4, ghost=True))
    out += lamp(LAMP, 0.165, "bud")
    return out


def coat():
    """The tails, to his calves."""
    out = []
    for s, n in ((1, "L"), (-1, "R")):
        def fn(u, v, s=s):
            a = math.radians(66) + math.radians(112) * u                      # from his side round to the back
            r = 0.20 + 0.13 * v
            torn = 1 - 0.10 * np.abs(((u * 3.5) % 1) * 2 - 1) - 0.20 * (1 - u)
            return np.stack([-0.03 + r * np.cos(a) * (1.0 + 0.5 * v), s * (r * np.sin(a) * 1.25 + 0.02), 1.88 - 1.18 * v * torn + 0.0 * u], -1)
        f = fn if s < 0 else (lambda u, v, f=fn: f(1 - u, v))
        who = lambda P, n=n: (lambda t: {"hips": 1 - t, f"tail{n}": t})(smooth((1.80 - P[:, 2]) / 0.22))
        out.append(sheet(f, (8, 9), (80, 110), 0.026, wool(wide=0.05), bump=lambda u, v: 0.010 * np.sin(u * 21) * v).on(who).set(name="tail", dens=1.0))
    P, N_ = around(1.86, 0.165, 0.225, 16, -0.045, 0)
    out.append(strap(P + N_ * 0.030, N_, 0.075, 0.030, lambda c: plain(c, mix(tile(c, "#3a2a22"), tile(c, "#6b4f3a"), step(0.3, 0.7, c.noise(0.15, 2, 3))), 0.8, edge="#a5835f", edgy=0.6), closed=True, lo=14, hi=70).on("hips").set(name="belt", dens=0.8))
    # the keys of the yard
    o = V(0.06, 0.25, 1.80)
    ring = [o + V(0.02 * math.sin(a), 0.03 + 0.008 * math.cos(a), -0.13 + 0.12 * math.cos(a)) + V(0.115 * math.sin(a), 0, 0) for a in np.linspace(0, TAU, 13)]
    out.append(limb(ring, [0.016] * 13, (5, 12), (14, 60), iron(rusty=0.3), caps=(False, False)).on("keys").set(name="ring", dens=0.7))
    for x, l in ((-0.06, 0.25), (0.02, 0.30), (0.08, 0.22)):
        a = o + V(x, 0.03, -0.24)
        out.append(slab([(-0.014, 0), (0.014, 0), (0.014, -l + 0.07), (0.060, -l + 0.07), (0.060, -l + 0.03), (0.030, -l + 0.03), (0.060, -l), (-0.014, -l)], 0.022, 0.004, bronze([], col="#6e4e2c", light="#a47a3e")).move(*a).on("keys").set(name="key", dens=0.7))
    return out


def spade():
    X = BEAM
    Y = norm(np.cross(V(0, 0, 1), X))
    M = np.stack([X, Y, np.cross(X, Y)], 1)

    def put(p):
        for g in (p.lo, p.hi):
            g.v = g.v @ M.T + GRIP
        return p.on("maul")
    ash = lambda c: plain(c, mix(tile(c, "#5f4936"), tile(c, "#93765a"), step(-0.2, 0.4, np.sin(np.arctan2(c.q[:, 2], c.q[:, 1]) * 4 + 3 * c.noise(0.5, 1, 7) + c.q[:, 0]))), 0.9, edge="#c4a582", edgy=0.6)
    out = [put(limb([(-1.06, 0, 0), (-0.4, 0, 0.01), (0.4, 0, -0.01), (BLADE + 0.10, 0, 0)], [0.046, 0.052, 0.054, 0.060], (7, 6), (28, 120), ash)).set(name="shaft", dens=1.0)]
    out.append(put(limb([(-1.07, -0.20, 0), (-1.09, 0, 0), (-1.07, 0.20, 0)], [0.044, 0.050, 0.044], (7, 4), (24, 50), ash)).set(name="handle", dens=0.9))
    out.append(put(lathe([(BLADE - 0.24, 0.058), (BLADE - 0.22, 0.082), (BLADE + 0.02, 0.092), (BLADE + 0.06, 0.06)], 10, 40, iron(rusty=0.3), 0.01)).set(name="socket", dens=0.9))

    def blade_(u, v):
        s = (u - 0.5) * 2
        w = np.interp(v, [0, 0.08, 0.16, 0.70, 0.88, 1.0], [0.24, 0.33, 0.345, 0.335, 0.25, 0.05])
        return np.stack([BLADE + (END - BLADE) * v + 0.0 * s, s * w, 0.075 * (1 - s * s) - 0.10 * v ** 2 - 0.02], -1)

    def steel(c):
        d = iron("#5d5c66", rusty=0.55)(c)
        x = (c.P - GRIP) @ X
        y = np.abs((c.P - GRIP) @ Y)
        rim = np.interp(x, [BLADE, BLADE + 0.12, BLADE + 0.53, BLADE + 0.67, END], [0.24, 0.34, 0.335, 0.25, 0.05]) - y
        d["col"] = mix(d["col"], tile(c, "#c9cad2"), np.maximum(step(0.060, 0.030, rim + 0.03 * (c.noise(0.1, 2, 4) - 0.5)) * (x > BLADE + 0.25), step(END - 0.12, END - 0.06, x)))      # bright where the earth has ground it
        d["col"] = mix(d["col"], tile(c, "#4a3a2e"), step(0.56, 0.68, c.noise(0.22, 2, 23)) * step(END - 0.10, END - 0.22, x) * 0.8)
        d["h"] += 0.016 * step(0.05, 0.02, y)
        return d
    out.append(put(sheet(lambda u, v: blade_(1 - u, v), (8, 7), (80, 90), 0.045, steel)).set(name="blade", dens=1.3))
    out.append(put(box(0.07, 0.72, 0.055, 0.012, iron("#5d5c66", rusty=0.3)).move(BLADE + 0.02, 0, 0.0)).set(name="tread", dens=0.8))
    out.append(put(limb([(0.24, 0.03, 0.05), (0.42, -0.06, 0.03), (0.60, 0.0, -0.06), (0.78, 0.07, 0.02), (0.96, 0.02, 0.10), (1.16, -0.10, 0.10), (1.36, -0.16, 0.09)], [0.020, 0.030, 0.034, 0.036, 0.036, 0.030, 0.006], (5, 12), (18, 110), growth(glow=0.4))).set(name="vine", dens=0.7))
    return out


def coffin_():
    """Hollow: he has to go in. It stands on his back with its floor to him, its head end up."""
    half = lambda z: np.interp((z - FOOT) / LONG, [0, 0.70, 1.0], [0.27, 0.56, 0.33])
    plank = lambda col, dark: wood_(col, dark)
    out = []
    zs = [FOOT, FOOT + 0.70 * LONG, FOOT + LONG]
    x0, x1 = BOX[0], BOX[0] - DEEP
    dark = lambda c: plain(c, mix(tile(c, "#241a26"), tile(c, "#3d2d40"), step(0.0, 0.6, np.sin(c.P[:, 2] * 17))), 0.95, edgy=0.1)

    def board(pts, t, skin):
        """A flat piece through four corners, so thick toward its left."""
        a, b, c, d = (V(*p) for p in pts)
        n = norm(np.cross(b - a, d - a)) * t
        v = np.array([a, b, c, d, a + n, b + n, c + n, d + n])
        p = poly(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], 0.010, skin)
        for g in (p.lo, p.hi):
            g.q = g.v.copy()
        return p
    # floor
    o = [(half(z), z) for z in zs]
    pts = [(y, z) for y, z in o] + [(-y, z) for y, z in o[::-1]]
    v = [(x0, y, z) for y, z in pts] + [(x0 - 0.05, y, z) for y, z in pts]
    n = len(pts)
    fl = poly(np.array(v, float), [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], 0.010, lambda c: plain(c, np.where((c.N[:, 0] < -0.5)[:, None], dark(c)["col"], plank("#54433a", "#2c2126")(c)["col"]), 0.9, edge="#a48a6c", edgy=0.5))
    for g in (fl.lo, fl.hi):
        g.q = g.v.copy()
    out.append(fl.on("coffin").set(name="floor", dens=0.8))
    side = plank("#5b473d", "#2f2428")
    for s in (1, -1):
        for a, b in ((0, 1), (1, 2)):
            A, B = (x0, s * o[a][0], zs[a]), (x0, s * o[b][0], zs[b])
            C, D = (x1, s * o[b][0], zs[b]), (x1, s * o[a][0], zs[a])
            out.append(board((A, B, C, D) if s < 0 else (B, A, D, C), 0.05, side).on("coffin").set(name="side", dens=0.8))
    for z, k in ((zs[0], 0), (zs[2], 2)):
        y = o[k][0]
        q = [(x0, -y, z), (x0, y, z), (x1, y, z), (x1, -y, z)]
        out.append(board(q if k == 2 else q[::-1], 0.05, side).on("coffin").set(name="end", dens=0.7))
    # the lid, a cross and his measure on it
    def lid_skin(c):
        d = plank("#665145", "#34272a")(c)
        y, z = c.P[:, 1], c.P[:, 2] - FOOT
        cross = np.minimum(np.maximum(np.abs(y) - 0.035, np.abs(z - 2.05) - 0.62), np.maximum(np.abs(z - 2.32) - 0.035, np.abs(y) - 0.30))
        k = step(0.008, -0.004, cross) * (c.N[:, 0] < -0.3)
        d["col"] = mix(d["col"], tile(c, "#cdbf9c"), k)
        rot = step(0.10, -0.12, np.hypot(y - 0.40, (z - 0.55) * 0.55) - 0.20 + 0.22 * (c.noise(0.16, 2, 8) - 0.5))
        d["col"] = mix(d["col"], tile(c, "#4a2c78"), rot * 0.8)
        return d
    v = [(x1 - 0.005, y * 1.06, FOOT + LONG * 0.5 + (z - FOOT - LONG * 0.5) * 1.015) for y, z in pts] + [(x1 - 0.085, y * 0.90, FOOT + LONG * 0.5 + (z - FOOT - LONG * 0.5) * 0.965) for y, z in pts]
    ld = poly(np.array(v, float), [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], 0.014, lid_skin)
    for g in (ld.lo, ld.hi):
        g.q = g.v.copy()
    out.append(ld.on("coffinlid").set(name="lid", dens=1.0))
    for z in (FOOT + 0.35, FOOT + 1.25, FOOT + 2.95):                          # nails as large as fists
        for s in (1, -1):
            out.append(ball(0.040, 6, 18, iron(rusty=0.5)).scale(0.6, 1, 1).move(x1 - 0.085, s * half(z) * 0.80, z).on("coffinlid").set(name="nail", dens=0.5))
    # ropes over his shoulders
    for s in (1, -1):
        p = [(-0.38, 0.30 * s, 2.52), (-0.20, 0.27 * s, 2.72), (0.02, 0.24 * s, 2.79), (0.18, 0.22 * s, 2.62), (0.24, 0.22 * s, 2.36), (0.16, 0.25 * s, 2.10), (-0.06, 0.27 * s, 1.98), (-0.38, 0.30 * s, 1.98)]
        out.append(limb(p, [0.034] * 8, (6, 14), (18, 120), hemp(turns=40)).on("chest").set(name="rope", dens=0.7))
    return out


def wood_(col, dark):
    def f(c):
        y = c.P[:, 1] + 0.3 * c.P[:, 0]
        k = np.floor(y / 0.17)
        tone = 0.84 + 0.30 * np.abs(np.sin(k * 12.9898 + 1.3) * 43.7 % 1)
        seam = step(0.08, 0.03, np.abs(y / 0.17 - k - 0.5) * -1 + 0.5)
        return plain(c, mix(tile(c, col) * (tone * (0.90 + 0.22 * c.noise(0.4, 2, 3)))[:, None], tile(c, dark), seam), 0.9, edge="#94806c", edgy=0.55)
    return f


def tall_one(textures=True):
    m = Model("tall_one", "blight", size=2048)
    m.zoom = 1.92
    bones_of(m, J, (-0.05, 0, 2.06), (-0.04, 0, 1.76))
    b = m.bone
    b("head", tuple(HEAD), "chest")
    b("jaw", tuple(O + (-0.05, 0, -0.10)), "head")
    b("hat", tuple(HAT))                                  # hat, spade and coffin stand on their own: they outlast him (ride in the moves)
    b("stalk1", tuple(HAT + V(-0.04, 0, 0.40)), "hat")
    b("stalk2", tuple(HAT + V(0.16, 0.02, 1.06)), "stalk1")
    b("bud", tuple(STALK[-1]), "stalk2")
    b("tip", tuple(GRIP + BEAM * 1.5), "hand.R")
    b("crapeL", tuple(HAT + V(-0.19, 0.05, 0.12)), "hat")
    b("crapeR", tuple(HAT + V(-0.19, -0.05, 0.12)), "hat")
    b("fingers.L", tuple(WR + V(0.10, 0, -0.10)), "hand.L")
    b("maul", tuple(GRIP))
    b("tailL", (-0.10, 0.22, 1.80), "hips")
    b("tailR", (-0.10, -0.22, 1.80), "hips")
    b("keys", (0.06, 0.25, 1.80), "hips")
    b("coffin", (BOX[0], 0, FOOT + LONG * 0.55))
    b("coffinlid", (BOX[0] - DEEP, 0, FOOT + LONG * 0.55), "coffin")
    c = body()
    m.add(flesh(c), skull(), hat(), coat(), spade(), coffin_())
    import tall_one_moves
    tall_one_moves.clips(m)
    m.build(textures)
    return m
