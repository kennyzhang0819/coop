"""The Bog Hexer, guard of a camp and nobody's: an old one who drowned so long ago that the bog thinks he is part of it. Cattails grow
on his hump, his cloak is reeds and his beard wet moss, a lily pad is his hat, and a frog lives on it. He goes bent over a crooked staff
with one large lantern, which others follow into the water."""
from wild_brush import *
from model import *

HIP, KNEE, ANKLE = V(-0.08, 0.20, 0.74), V(0.10, 0.27, 0.45), V(-0.05, 0.27, 0.14)
SH, EL, WR = V(0.06, 0.42, 1.50), V(0.06, 0.74, 1.12), V(0.46, 0.66, 0.98)
O = V(0.52, 0, 1.46)                                  # his head, low and far forward
GRIP = WR * (1, -1, 1) + V(0.08, 0, -0.01)            # where he holds the staff
HOOK, LIGHT = V(1.02, -0.62, 2.36), V(1.03, -0.62, 1.88)
PAD = O + V(-0.10, 0, 0.26)


def clay():
    c = Clay()
    c.ball((-0.30, 0, 1.46), (0.50, 0.50, 0.46), "chest", 0.14)
    c.ball((-0.02, 0, 1.04), (0.33, 0.36, 0.36), "chest", 0.14)
    c.tube([(0.02, 0, 1.56), (0.28, 0, 1.52), tuple(O + (-0.06, 0, 0.02))], [0.26, 0.17, 0.14], "chest", 0.08)
    c.both("tube", [(-0.05, 0.16, 1.58), SH], [0.24, 0.15], "chest", 0.08)
    c.ball((-0.06, 0, 0.78), (0.27, 0.31, 0.20), "hips", 0.08)
    c.both("tube", [HIP, KNEE], [0.16, 0.105], "thigh.L", 0.05)
    c.both("tube", [KNEE, ANKLE], [0.10, 0.075], "shin.L", 0.04)
    c.both("tube", [ANKLE, (0.10, 0.285, 0.07), (0.28, 0.30, 0.055)], [0.085, 0.085, 0.10], "foot.L", 0.04, flat=((0, 0, 1), 0.6))
    c.field(lambda P: P[:, 2] - 0.004, (-0.5, -0.6, -0.2), (0.6, 0.6, 0.004), None, 0.01, True)
    c.both("tube", [SH, EL], [0.125, 0.080], "arm.L", 0.04)
    c.both("tube", [EL, WR], [0.085, 0.062], "fore.L", 0.03)
    c.both("tube", [WR, WR + (0.10, 0, -0.01)], [0.070, 0.085], "hand.L", 0.03)
    c.dent = lambda P: -0.03 * (noise(P, 0.22, 2, 50) - 0.5)
    return c


def drowned(c):
    """Skin like the bark of something that lay in water."""
    n = c.noise(0.30, 2, 5)
    a = mix(tile(c, "#626c5c"), tile(c, "#98a088"), step(0.25, 0.65, n + 0.25 * c.N[:, 2]))
    a = moss(c, a, step(0.35, 0.60, c.N[:, 2] + 0.5 * (n - 0.5)) * step(1.30, 1.50, c.P[:, 2]) * step(0.30, 0.10, c.P[:, 0]))
    return plain(c, a, 0.8, edge="#b4bb98", edgy=0.6)


def head():
    c = Clay()
    o = O
    c.ball(o, (0.21, 0.19, 0.20), "head", 0.05)
    c.tube([o + (0.12, -0.13, 0.085), o + (0.19, 0, 0.075), o + (0.12, 0.13, 0.085)], [0.045, 0.055, 0.045], "head", 0.03)
    c.tube([o + (0.16, 0, 0.03), o + (0.32, 0, 0.02), o + (0.42, 0, -0.07), o + (0.43, 0, -0.17)], [0.065, 0.058, 0.060, 0.030], "head", 0.03, fine=9)
    c.both("tube", [o + (0.14, 0.10, -0.05), o + (0.02, 0.17, -0.05)], [0.055, 0.050], "head", 0.03)
    c.both("ball", o + (0.165, 0.085, 0.025), (0.050, 0.045, 0.034), None, 0.015, cut=True)

    def skin(c_):
        d = drowned(c_)
        k = step(0.085, 0.055, np.linalg.norm((np.column_stack([c_.P[:, 0], np.abs(c_.P[:, 1]), c_.P[:, 2]]) - (o + (0.18, 0.085, 0.025))), axis=1))
        d["col"] = mix(d["col"] * 1.12, tile(c_, "#1e241c"), k)
        return d
    out = [mould(c, 760, 0.012, skin, reach=0.03).on("head").set(name="head", dens=1.4)]
    out += both(ball(0.036, 7, 16, ember(*GREEN, 1.0, by=lambda c_: step(0.2, 0.8, c_.N[:, 0]))).move(*(o + (0.165, 0.085, 0.022))).on("head").set(name="eye", dens=1.6))
    out += both(spur([o + (-0.02, 0.17, 0.02), o + (-0.08, 0.34, 0.00), o + (-0.18, 0.48, -0.09)], [0.060, 0.050, 0.006], drowned, (6, 5)).on("head").set(name="ear", dens=0.9))
    # the beard: wet moss down to his knees
    for i, (y, l, x) in enumerate(((0.0, 0.86, 0.10), (0.085, 0.70, 0.085), (-0.085, 0.74, 0.085), (0.165, 0.50, 0.03), (-0.165, 0.46, 0.03), (0.045, 0.58, 0.16), (-0.045, 0.62, 0.16))):
        a = o + (x, y, -0.10)

        def who(P):
            t = smooth((o[2] - 0.36 - P[:, 2]) / 0.16)
            return {"beard1": 1 - t, "beard2": t}
        out.append(spur([a, a + (0.07, y * 0.3, -l * 0.25), a + (0.05, y * 0.5, -l * 0.65), a + (0.0, y * 0.5, -l)], [0.050, 0.075, 0.060, 0.006], wet_moss(l), (5, 7)).on(who).set(name="beard", dens=0.9))
    return out


def hat():
    """A lily pad, its notch behind his right ear, a flower, and who lives there."""
    def pad(c):
        x, y = c.P[:, 0] - PAD[0], c.P[:, 1]
        r, a = np.hypot(x, y), np.arctan2(y, x)
        up = step(0.0, 0.3, c.N[:, 2])
        base = mix(tile(c, "#6f4a48"), mix(tile(c, "#3f6244"), tile(c, "#628457"), step(0.35, 0.65, c.noise(0.3, 2, 4))), up)
        rib = np.abs(((a * 11 / TAU) % 1) - 0.5) * r
        d = plain(c, mix(base, tile(c, "#8fa070"), step(0.014, 0.007, rib) * up * step(0.56, 0.48, r)), 0.6, edge="#c3cc8c", edgy=0.8)
        return d
    t = np.linspace(math.radians(-148), math.radians(178), 15)
    rim = [(0.60 * (1 + 0.05 * math.sin(3 * a + 1)) * math.cos(a), 0.56 * (1 + 0.05 * math.sin(3 * a + 1)) * math.sin(a)) for a in t] + [(-0.05, -0.01)]
    n = len(rim)
    dish = lambda x, y: 0.10 * (math.hypot(x, y) / 0.6) ** 2 - 0.04
    v = [(0, 0, -0.04)] + [(x * 0.55, y * 0.55, dish(x * 0.55, y * 0.55)) for x, y in rim] + [(x, y, dish(x, y) + 0.05) for x, y in rim]
    v += [(x, y, z - 0.035) for x, y, z in v]
    k = 1 + 2 * n
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
    f += [tuple(k + q for q in g[::-1]) for g in f] + [(1 + n + i, k + 1 + n + i, k + 1 + n + (i + 1) % n, 1 + n + (i + 1) % n) for i in range(n)]
    out = [poly(np.array(v, float), f, 0.008, pad, cut=0).rot("y", -9).move(*PAD).on("hat").set(name="pad", dens=1.1, soft=60)]
    at = PAD + (-0.20, 0.20, 0.02)                                                        # the flower
    for ring, m_, l, up in ((0, 7, 0.17, 0.55), (1, 5, 0.12, 1.2)):
        for i in range(m_):
            a = TAU * (i + 0.5 * ring) / m_
            d = V(math.cos(a), math.sin(a), 0)
            out.append(spur([at, at + d * l * 0.6 + (0, 0, l * 0.35 * up), at + d * l + (0, 0, l * 0.9 * up)], [0.022, 0.042, 0.004], lambda c: plain(c, mix(tile(c, "#cfc6a8"), tile(c, "#b98d86"), step(0.05, 0.0, c.q[:, 0])), 0.7, edge="#f2ecd6", edgy=0.7), (4, 2), (12, 16)).on("hat").set(name="petal", dens=0.8))
    g = Clay()                                                                            # the frog
    f0 = PAD + V(0.20, -0.16, 0.07)
    g.ball(f0, (0.100, 0.080, 0.058), "frog", 0.02)
    g.both("ball", f0 * (1, 0, 1) + (0.055, 0.040, 0.050), (0.030, 0.028, 0.030), "frog", 0.01)
    g.vols[-2].d, g.vols[-1].d = (lambda P: np.linalg.norm(P - (f0 + (0.055, 0.042, 0.052)), axis=1) - 0.030), (lambda P: np.linalg.norm(P - (f0 + (0.055, -0.042, 0.052)), axis=1) - 0.030)
    for q in (g.vols[-2], g.vols[-1]):
        q.lo, q.hi = f0 - 0.15, f0 + 0.15
    for s in (1, -1):
        g.tube([f0 + (-0.05, 0.065 * s, 0.01), f0 + (0.0, 0.115 * s, 0.00), f0 + (-0.05, 0.125 * s, -0.045)], [0.030, 0.026, 0.020], "frog", 0.012)
        g.tube([f0 + (0.06, 0.05 * s, -0.01), f0 + (0.10, 0.070 * s, -0.045)], [0.020, 0.018], "frog", 0.01)
    out.append(mould(g, 240, 0.008, lambda c: plain(c, mix(tile(c, "#a07a34"), tile(c, "#c9a24a"), step(0.3, 0.7, c.noise(0.06, 2, 3) + 0.3 * c.N[:, 2])), 0.5, edge="#f0d890", edgy=0.8), reach=0.02).on("frog").set(name="frog", dens=1.5))
    for s in (1, -1):
        out.append(ball(0.014, 5, 10, lambda c: plain(c, "#14140e", 0.3, edgy=0.0)).move(*(f0 + (0.080, 0.050 * s, 0.060))).on("frog").set(name="frog eye", dens=1.4))
    return out


def cloak(c):
    """Three rows of reeds over his back, as thatch lies."""
    out = []
    rnd = np.random.default_rng(3)
    for row, (z0, l, n, wide, spread) in enumerate(((1.20, 0.72, 11, 0.090, 0.16), (1.52, 0.66, 11, 0.090, 0.13), (1.78, 0.52, 9, 0.085, 0.09))):
        for i in range(n):
            a = math.radians(np.interp(i, [0, n - 1], [82, 278])) + rnd.uniform(-0.06, 0.06)
            d = V(math.cos(a), math.sin(a), 0)
            mid = V(-0.26, 0, z0)
            p, _ = c.hit(mid + d * 1.6, -d)
            p = p + d * 0.02
            k = l * rnd.uniform(0.85, 1.12)
            path = [p + (0, 0, 0.08), p + d * 0.06 - (0, 0, 0.25 * k), p + d * (0.06 + spread * 0.7) - (0, 0, 0.65 * k), p + d * (0.05 + spread) - (0, 0, k)]

            def who(P):
                t = smooth((1.34 - P[:, 2]) / 0.44)
                return {"chest": 1 - t, "cloak": t}
            out.append(spur(path, [wide * 0.7, wide, wide * 0.8, 0.006], reed(k, *(("#b5a478", "#665a44") if i % 4 else ("#8d9060", "#50563c"))), (4, 5), flat=0.35).on(who).set(name="reed", dens=0.8))
    for i, (x, y, l, lx, ly) in enumerate(((-0.46, 0.16, 0.95, -0.24, 0.16), (-0.34, -0.20, 1.08, -0.12, -0.20), (-0.62, -0.04, 0.78, -0.40, -0.02), (-0.22, 0.30, 0.66, 0.02, 0.26), (-0.50, -0.30, 0.64, -0.26, -0.30))):      # cattails
        b = "reeds1" if i % 2 else "reeds2"
        p, _ = c.hit(V(x, y, 3.0), (0, 0, -1))
        e = p + V(lx, ly, l)
        out.append(spur([p - (0, 0, 0.06), p + V(lx * 0.25, ly * 0.25, l * 0.5), e], [0.026, 0.022, 0.014], reed(l), (4, 4)).on(b).set(name="stem", dens=0.6))
        w = norm(V(lx, ly, l))
        out.append(lathe([(0, 0.02), (0.02, 0.052), (0.22, 0.052), (0.25, 0.018), (0.34, 0.010)], 7, 20, lambda c_: plain(c_, "#5b3b28", 0.95, edge="#9a7350", edgy=0.7), 0.01).aim(w).move(*(e - w * 0.26)).on(b).set(name="cattail", dens=0.9))
        f = p + V(lx * 0.1, ly * 0.1 + 0.04, 0)
        out.append(spur([f, f + V(lx * 0.5 - 0.06, ly * 0.9, l * 0.55), f + V(lx * 1.0 - 0.14, ly * 2.0, l * 0.72)], [0.028, 0.034, 0.004], reed(l, "#6d7a48", "#3a4232"), (4, 4), flat=0.4).on(b).set(name="leaf", dens=0.6))
    return out


def staff():
    a = GRIP
    path = [V(0.56, -0.68, 0.0), V(0.50, -0.64, 0.50), a, V(0.60, -0.70, 1.50), V(0.50, -0.64, 2.02), V(0.62, -0.63, 2.42), V(0.88, -0.62, 2.52), HOOK]
    out = [limb(path, [0.040, 0.050, 0.047, 0.060, 0.058, 0.058, 0.046, 0.028], (7, 17), (20, 120), old_wood, up=(0, 1, 0), bump=lambda u, v: 0.008 * np.sin(v * 60)).on("staff").set(name="staff", dens=1.0)]
    out.append(spur([V(0.52, -0.64, 1.96), V(0.34, -0.60, 2.16), V(0.28, -0.52, 2.34)], [0.040, 0.030, 0.006], old_wood, (5, 4)).on("staff").set(name="twig", dens=0.7))
    for z, x in ((1.98, 0.50), (2.03, 0.50)):
        P, Out = around(z, 0.066, 0.066, 10, x, -0.64)
        out.append(strap(P, Out, 0.035, 0.016, reed(1.0), closed=True, lo=8, hi=30).on("staff").set(name="band", dens=0.5))
    for k, (dy, l) in enumerate(((0.05, 0.30), (-0.05, 0.40))):                               # moss that caught on it
        p = V(0.58, -0.63 + dy, 2.40)
        out.append(spur([p, p + (0.02, dy * 0.5, -l * 0.5), p + (-0.01, dy * 0.4, -l)], [0.045, 0.048, 0.005], wet_moss(l), (4, 4)).on("staff").set(name="rag", dens=0.7))
    # the lantern: a cage of bent wood round a light as big as his head
    o = LIGHT
    out.append(tight(HOOK, o + (0, 0, 0.27), 0.016, reed(1.0)).on("lantern").set(name="cord", dens=0.4))
    out.append(ball(0.175, 9, 26, ember(*GREEN, 1.0, by=lambda c: 0.35 + 0.6 * step(0.35, 0.95, np.abs(c.N[:, 0]) + 0.4 * c.N[:, 2]) + 0.35 * c.N[:, 2])).scale(1, 1, 1.10).move(*o).on("glow").set(name="light", dens=1.0, ghost=True))
    for i in range(5):
        a_ = TAU * i / 5 + 0.3
        d = V(math.cos(a_), math.sin(a_), 0)
        out.append(spur([o + d * 0.07 + (0, 0, 0.25), o + d * 0.20 + (0, 0, 0.14), o + d * 0.225, o + d * 0.18 - (0, 0, 0.16), o + d * 0.06 - (0, 0, 0.24)], [0.020, 0.024, 0.024, 0.022, 0.016], old_wood, (4, 6), (14, 40)).on("lantern").set(name="cage", dens=0.6))
    out.append(lathe([(0.20, 0.0), (0.20, 0.15), (0.24, 0.13), (0.31, 0.03), (0.31, 0.0)], 9, 30, old_wood, 0.008, "z").move(*o).on("lantern").set(name="cap", dens=0.7))
    out.append(lathe([(-0.27, 0.0), (-0.27, 0.05), (-0.22, 0.10), (-0.20, 0.0)], 9, 30, old_wood, 0.008, "z").move(*o).on("lantern").set(name="foot of it", dens=0.5))
    return out


def rest_(c):
    out = []
    for q, s in ((1, "L"), (-1, "R")):
        m = V(1, q, 1)
        palm = (WR + (0.11, 0, -0.01)) * m
        if s == "L":
            for k, l in ((-1, 0.9), (0, 1.0), (1, 0.9)):
                a = palm + (0.02, 0.045 * k, 0)
                out.append(spur([a, a + V(0.12, 0.022 * k, 0.03) * l, a + V(0.22, 0.03 * k, -0.02) * l, a + V(0.29, 0.03 * k, -0.11) * l], [0.034, 0.030, 0.024, 0.004], drowned, (5, 5)).on("fingers.L").set(name="finger", dens=0.9))
            out.append(spur([palm - (0.05, 0.06, 0), palm + (0.04, -0.14, -0.01), palm + (0.10, -0.15, -0.07)], [0.032, 0.027, 0.004], drowned, (5, 4)).on("fingers.L").set(name="thumb", dens=0.8))
        else:                                                                               # closed round the staff
            for k in (-1, 0, 1):
                a = palm + (-0.01, 0.05, 0.045 * k)
                out.append(spur([a, a + (0.09, 0.02, 0), a + (0.11, -0.07, 0), a + (0.03, -0.11, -0.01)], [0.034, 0.031, 0.027, 0.008], drowned, (5, 5)).on("hand.R").set(name="finger", dens=0.9))
        for k in (-1, 0, 1):                                                                # webbed feet, far too large
            a = V(0.24, (0.30 + 0.05 * k) * q, 0.05)
            out.append(spur([a - (0.06, 0, 0), a + V(0.10, 0.035 * k * q, 0.005), a + V(0.22, 0.06 * k * q, -0.025)], [0.045, 0.036, 0.004], drowned, (5, 3)).on(f"foot.{s}").set(name="toe", dens=0.8))
    dark = lambda c_: plain(c_, mix(tile(c_, "#3a3730"), tile(c_, "#524c3c"), step(0.35, 0.65, c_.noise(0.3, 2, 4))), 0.95, edge="#857b5e", edgy=0.4)

    def skirt(u, v):
        a = -TAU * u
        torn = 1 - 0.22 * np.abs(((u * 7) % 1) * 2 - 1)
        r = 0.34 + 0.13 * v
        return np.stack([-0.05 + r * np.cos(a), 1.02 * r * np.sin(a), 0.92 - 0.58 * v * torn], -1)
    out.append(sheet(skirt, (15, 4), (120, 40), 0.03, dark).on(lambda P: (lambda t: {"hips": 1 - t, "skirt": t})(smooth((0.84 - P[:, 2]) / 0.22))).set(name="skirt", dens=0.7))
    for i, (y, z) in enumerate(((0.20, 0.80), (0.30, 0.66), (-0.24, 0.74))):                # bones of those who followed him
        a = V(0.30, y, z + 0.16)
        out.append(lathe([(0, 0.0), (0.0, 0.034), (0.03, 0.036), (0.05, 0.016), (0.15, 0.016), (0.17, 0.036), (0.20, 0.034), (0.20, 0.0)], 6, 16, fang(BONE, BONE_DARK), 0.006, "z").move(a[0] + 0.06, a[1], a[2] - 0.22).on("skirt").set(name="charm", dens=0.7))
    P, Out = around(0.92, 0.345, 0.365, 14, -0.05, 0)
    out.append(strap(P, Out, 0.10, 0.04, reed(2.0), closed=True, lo=12, hi=60).on("hips").set(name="rope", dens=0.7))
    return out


def bog_hexer(textures=True):
    m = Model("bog_hexer", "wild")
    b = m.bone
    b("hips", (-0.06, 0, 0.82))
    b("chest", (-0.06, 0, 0.98), "hips")
    b("head", tuple(O + (-0.16, 0, 0.02)), "chest")
    b("hat", tuple(PAD - (0, 0, 0.06)), "head")
    b("frog", tuple(PAD + (0.20, -0.16, 0.02)), "hat")
    b("beard1", tuple(O + (0.10, 0, -0.12)), "head")
    b("beard2", tuple(O + (0.14, 0, -0.44)), "beard1")
    b("arm.L", SH, "chest")
    b("fore.L", EL, "arm.L")
    b("hand.L", WR, "fore.L")
    b("fingers.L", tuple(WR + (0.13, 0, -0.01)), "hand.L")
    b("thigh.L", HIP, "hips")
    b("shin.L", KNEE, "thigh.L")
    b("foot.L", ANKLE, "shin.L")
    b("staff", tuple(GRIP), "hand.R")
    b("lantern", tuple(HOOK), "staff")
    b("glow", tuple(LIGHT), "lantern")
    b("tip", tuple(LIGHT), "lantern")
    b("cloak", (-0.40, 0, 1.36), "chest")
    b("reeds1", (-0.40, 0, 1.84), "chest")
    b("reeds2", (-0.46, 0, 1.84), "chest")
    b("skirt", (-0.05, 0, 0.86), "hips")
    c = clay()
    flesh = []
    for name, bones, tris in (("trunk", ("chest", "hips", "thigh.L", "shin.L", "foot.L", "thigh.R", "shin.R", "foot.R", None), 1200), ("arm.L", ("arm.L", "fore.L", "hand.L"), 380), ("arm.R", ("arm.R", "fore.R", "hand.R"), 380)):
        k = Clay()                                                                          # pieces of their own, or skin stretches when he is torn
        k.vols, k.dent = [v for v in c.vols if v.bone in bones], c.dent
        flesh.append(mould(k, tris, 0.016, drowned, reach=0.05, bind=0.04).set(name="flesh " + name, dens=0.9))
    m.add(flesh, head(), hat(), cloak(c), staff(), rest_(c))
    import bog_hexer_moves
    bog_hexer_moves.clips(m)
    m.build(textures)
    return m
