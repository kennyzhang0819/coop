"""The Wound: where the lights come from. Something has pushed up from under a churchyard and torn the graves open; its roots hold the
rim, and over the glow hangs the mother of all lamps, with the small ones that are not yet given to anybody. Grave cloths in the
owner's colour hang out of it over the edge. The camera looks from -y."""
from blight_brush import *
from blight_rails import cane
from model import *

LIP, HOLE = 1.24, 0.94
polar = lambda a, r, z=0.0: V(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)
ROOTS = ((14, 0.84), (88, 0.72), (146, 0.84), (206, 0.80), (306, 0.84))     # angle, size
CLOTHS = ((284, 0.46), (176, 0.42), (50, 0.42), (344, 0.38), (232, 0.40))                            # angle, half width
TOP = V(0.10, -0.46, 2.58)                            # where the great lamp hangs from
BUD = V(0.10, -0.50, 1.92)
SMALL = {"s1": (V(-0.74, 0.50, 1.86), 0.17), "s2": (V(0.82, 0.46, 1.62), 0.16), "s3": (V(-0.46, 0.20, 2.44), 0.14)}


def rim_(a):
    """The torn edge is not round."""
    return 1 + 0.050 * np.sin(3 * a + 0.7) + 0.035 * np.sin(5 * a + 2.1)


def ground(r):
    return np.interp(r, [0.0, 0.98, 1.04, 1.16, 1.28, 1.42, 1.66, 1.90, 2.0], [0.19, 0.19, 0.24, 0.44, 0.54, 0.48, 0.28, 0.06, -0.06])


def high(x, y):
    a = np.arctan2(y, x)
    return ground(np.hypot(x, y) / rim_(a))


def earth():
    c = Clay()

    def fn(P):
        r = np.hypot(P[:, 0], P[:, 1]) / rim_(np.arctan2(P[:, 1], P[:, 0]))
        soft = sum(ground(r + o) for o in (-0.06, -0.03, 0, 0.03, 0.06)) / 5
        return np.maximum((P[:, 2] - soft) * 0.55, -P[:, 2] - 0.02)
    c.field(fn, (-2.0, -2.0, -0.02), (2.0, 2.0, 0.72), "rim")
    c.dent = lambda P: -0.05 * (noise(P, 0.30, 2, 9) - 0.5)

    def skin(c_):
        n = c_.noise(0.30, 2, 31)
        a_ = np.arctan2(c_.P[:, 1], c_.P[:, 0])
        r = np.hypot(c_.P[:, 0], c_.P[:, 1]) / rim_(a_)
        a = mix(tile(c_, "#3a4230"), tile(c_, "#535940"), step(0.48, 0.66, n) * 0.7)
        a = mix(a, tile(c_, "#473832"), step(1.54, 1.46, r + 0.16 * (n - 0.5)))                        # bare where it was thrown up
        a = mix(a, tile(c_, "#2c1c3c"), step(1.20, 1.10, r + 0.10 * (n - 0.5)))
        d = plain(c_, a, 1.0, edge="#8c9268", edgy=0.35)
        vein = np.abs(((a_ * 9 / TAU + 0.10 * np.sin(r * 11) + 0.03 * np.sin(r * 27)) % 1) - 0.5)      # light in the cracks that run outward
        k = step(0.05, 0.025, vein * r * np.clip(1.85 - r, 0.05, 1) ** -1) * step(1.78, 1.60, r)
        k = np.maximum(k * step(0.98, 1.04, r), step(1.10, 1.06, r) * step(0.98, 1.02, r))
        d["col"] = mix(d["col"], tile(c_, "#191022"), step(1.02, 0.98, r))                              # seen when the light is gone
        d["col"] = mix(d["col"], tile(c_, "#a45cff"), k)
        d["emit"] = np.maximum(d["emit"], 0.75 * k)
        return d
    return [mould(c, 1900, 0.030, skin, reach=0.10).on("rim").set(name="earth", dens=0.8)]


def deep():
    def light(c):
        x, y = c.P[:, 0], c.P[:, 1]
        r, a = np.hypot(x, y), np.arctan2(y, x)
        arm = 0.5 + 0.5 * np.sin(3 * a - 7.0 * r)
        return np.clip(1.10 - 1.60 * r + 0.95 * step(0.50, 0.80, arm) * np.clip(r * 2.2, 0, 1) * np.clip(1.25 - r, 0, 1), 0, 1)
    disc = lathe([(0.25, 1.08), (0.23, 0.45), (0.21, 0.0)], 20, 70, ember("#fbe8ff", "#45158c", 1.0, by=light), 0.0, "z")
    return [disc.on("swirl").set(name="deep", soft=80, dens=1.1, ghost=True)]


def stones():
    out = []
    for a, r, w, h, kind, out_, side in ((110, 1.52, 0.27, 0.86, "round", 20, 8), (66, 1.50, 0.22, 0.72, "peak", 26, -12), (128, 1.66, 0.19, 0.58, "cross", 30, 16), (4, 1.56, 0.25, 0.74, "round", 30, -8),
                                         (222, 1.56, 0.25, 0.72, "peak", 32, 10), (184 + 32, 1.74, 0.17, 0.42, "broken", 18, -14), (322, 1.62, 0.22, 0.54, "broken", 30, 9)):
        p = headstone(w, h, kind, 0.14)
        if r > 1.7 or kind == "cross":
            p.scale(0.95)
        q = polar(a, r)
        turn_ = 0 if 200 < a < 345 else (18 if a < 90 else -18)                                          # all show the camera their face
        lean = V(*(q[:2] / r), 0)
        p = p.rot("x", -out_ * lean[1]).rot("y", out_ * lean[0]).rot("y", side * abs(lean[1])).rot("z", turn_ + 25 * lean[0] * (1 if lean[1] < 0 else -1))
        out.append(p.move(q[0], q[1], float(high(q[0], q[1])) - 0.03).on("rim").set(dens=0.9))
    # what stood in the earth: a coffin on end, half out
    from blight_rails import coffin, turned, wood
    out += [p.on("rim").set(dens=0.8) for p in turned(coffin(1.20, wood("#85745f", wide=0.13, across=1)), (-1.26, 0.62, 0.62), 150, -48, 14)]
    return out


def roots():
    out = []
    for i, (a, s) in enumerate(ROOTS):
        k = float(rim_(np.radians(a)))
        P = [polar(a - 12, 0.86, 0.02), polar(a - 7, 1.02 * k, 0.42), polar(a, 1.24 * k, 0.76), polar(a + 6, 1.50 * k, 0.64), polar(a + 13, 1.72 * k, 0.30), polar(a + 24, 1.80, 0.13), polar(a + 36, 1.82, 0.09)]
        R = [0.21 * s, 0.20 * s, 0.175 * s, 0.14 * s, 0.11 * s, 0.075 * s, 0.014]

        def who(Q, i=i, k=k):
            t = smooth((np.hypot(Q[:, 0], Q[:, 1]) - 1.30 * k) / 0.30)
            return {f"arm{i}": 1 - t, f"claw{i}": t}
        out.append(spur(P, R, cane(1.9), (8, 14), (30, 80)).on(who).set(name="root", dens=1.0, reach=0.05))
        for t, l in ((0.20, 0.30), (0.62, 0.24)):                                                       # thorns that grow on it
            b = P[1] * (1 - t) + P[2] * t if t < 0.5 else P[2] * 0.4 + P[3] * 0.6
            o = norm(polar(a + (50 if t < 0.5 else -50), 0.5, 1.0))
            out.append(crystal(b + o * 0.10 * s, o, l * s, 0.075 * s, 6, i + 3, skin=growth(glow=0.5)).on(f"arm{i}").set(name="thorn", dens=0.7))
    return out


def mother():
    out = []
    P = [V(0.05, 0.58, 0.0), V(0.12, 0.62, 0.70), V(-0.04, 0.62, 1.40), V(-0.08, 0.44, 2.08), V(-0.02, 0.06, 2.56), V(0.06, -0.30, 2.72), TOP]

    def who(Q):
        a, b = smooth((Q[:, 2] - 0.85) / 0.50), smooth((0.36 - Q[:, 1]) / 0.34) * (Q[:, 2] > 1.9)
        return {"stalk1": 1 - a, "stalk2": a * (1 - b), "stalk3": a * b}
    out.append(limb(P, [0.30, 0.215, 0.175, 0.145, 0.115, 0.085, 0.055], (10, 18), (48, 160), cane(3.0), up=(1, 0, 0)).on(who).set(name="stalk", soft=75, reach=0.06, dens=1.1))
    out.append(tight(TOP + (0, 0, 0.02), BUD + (0, 0, 0.28), 0.034, lambda c: plain(c, "#7a46c8", 0.5, edgy=0.4)).on("bud").set(name="thread", dens=0.4, ghost=True))
    out += lamp(BUD, 0.36, "bud")
    for (n, (at, r)), base in zip(SMALL.items(), (V(-0.04, 0.62, 1.40), V(0.08, 0.62, 1.00), V(-0.09, 0.40, 2.12))):
        top = at + (0, 0, 0.36)
        mid = (base + top) / 2 + (0, 0, 0.22)
        out.append(spur([base, mid, top + (0, 0, 0.10), top], [0.085, 0.060, 0.040, 0.018], cane(1.0), (5, 7)).on("stalk2" if n != "s2" else "stalk1").set(name="twig", dens=0.7))
        out.append(tight(top + (0, 0, 0.01), at + (0, 0, r * 0.8), 0.018, lambda c: plain(c, "#7a46c8", 0.5, edgy=0.4)).on(n).set(name="thread", dens=0.3, ghost=True))
        out += lamp(at, r, n)
    for a, l in ((52, 0.50), (128, 0.60)):
        o = polar(a, 1)
        out.append(crystal(polar(a, 0.80, 0.10), o * 0.45 + (0, 0, 1), l, 0.14, 6, 5, skin=growth(glow=0.9)).on("swirl0").set(name="crystal", dens=0.8))
    return out


def cloths():
    out = []
    for i, (a, w) in enumerate(CLOTHS):
        ax, side = polar(a, 1), polar(a + 90, 1)

        def fn(u, v, ax=ax, side=side, w=w, a=a):
            s = (u - 0.5) * 2
            tip = 1 - 0.12 * np.abs(((u * 2.5) % 1) * 2 - 1)
            r = 1.08 + 0.84 * v * tip
            wide = w * (0.86 + 0.20 * v)
            p = ax * r[..., None] + side * (s * wide)[..., None]
            z = sum(high(p[..., 0] * f, p[..., 1] * f) for f in (0.97, 1.0, 1.03)) / 3 + 0.055 + 0.022 * np.cos(s * 8 + 1) * (0.3 + v)
            p[..., 2] = z
            return p

        def sign(c, d, ax=ax, side=side):                                                                # the lamp itself
            r, y = c.P @ ax - 1.50, c.P @ side
            e = np.hypot(r, y) - 0.105
            for q in (-1, 0, 1):
                t = y * math.cos(0.7 * q) - (r - 0.02) * math.sin(0.7 * q)
                l = y * math.sin(0.7 * q) + (r - 0.02) * math.cos(0.7 * q)
                e = np.minimum(e, np.maximum(np.abs(t) - 0.020, np.abs(l - 0.17) - 0.055))
            k = step(0.012, -0.006, e)
            d["col"] = mix(d["col"], tile(c, "#cfc3a4"), k)
            d["team"] = d["team"] * (1 - k)
            return d
        hem = lambda c, ax=ax, side=side: step(1.80, 1.84, c.P @ ax + 0.03 * np.sin((c.P @ side) * 23))
        out.append(sheet(fn, (7, 9), (70, 100), 0.045, dyed(hem, sign)).on("rim").set(name="cloth", dens=1.0))
    return out


def dead():
    """One who wants out again."""
    sh = polar(262, 1.08, 0.24)
    grip = polar(263, 1.36, 0.60)
    out = [limb([sh, (sh + grip) / 2 + (0.02, 0.06, 0.22), grip], [0.075, 0.060, 0.070], (6, 5), (22, 30), hide("#6f6a70", "#4b4650", "#8d868c", veins=0.0, rot=0.0, fold=0.2), up=(1, 0, 0)).on("hand").set(name="wrist", dens=0.9)]
    f = polar(263, 1)
    s = polar(-7, 1)
    for k, l in ((-1.5, 0.20), (-0.5, 0.25), (0.5, 0.25), (1.5, 0.20)):
        a = grip + s * 0.040 * k
        out.append(spur([a, a + f * l * 0.45 + s * 0.018 * k + (0, 0, 0.05), a + f * l + s * 0.03 * k - (0, 0, 0.03), a + f * l * 1.2 + s * 0.03 * k - (0, 0, 0.13)], [0.044, 0.038, 0.031, 0.006], fang(), (5, 4)).on("fingers").set(name="finger", dens=0.8))
    return out


def wound(textures=True):
    m = Model("wound", "blight")
    b = m.bone
    b("rim", (0, 0, 0))
    b("swirl0", (0, 0, 0.1))
    b("swirl", (0, 0, 0.1))
    b("stalk1", (0.05, 0.58, 0.10))
    b("stalk2", (0.06, 0.62, 1.08), "stalk1")
    b("stalk3", (-0.06, 0.24, 2.34), "stalk2")
    b("bud", tuple(TOP), "stalk3")
    for n, (at, r) in SMALL.items():
        b(n, tuple(at + (0, 0, 0.36)), "stalk1" if n == "s2" else "stalk2")
    for i, (a, s) in enumerate(ROOTS):
        k = float(rim_(np.radians(a)))
        b(f"arm{i}", tuple(polar(a - 8, 1.00 * k, 0.34)))
        b(f"claw{i}", tuple(polar(a + 4, 1.45 * k, 0.66)), f"arm{i}")
    b("hand", tuple(polar(262, 1.08, 0.24)))
    b("fingers", tuple(polar(263, 1.36, 0.60)), "hand")
    m.add(earth(), deep(), stones(), roots(), mother(), cloths(), dead())
    import wound_moves
    wound_moves.clips(m)
    m.build(textures)
    return m
