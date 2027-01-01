"""The Safehouse: the helmet of a giant who has long gone home, set down on its chin, with sandbags round it. Four may shoot out of its
visor. What they are proud of: the plume. What is mended: a dent over the right eye, with a boiler plate."""
from humans_houses import *
from model import Model
import safehouse_moves

IRONWORK, OAK = "#5c5964", "#5f3f2b"
C = V(0, 0.10, 0)                    # the middle of the helmet
PROFILE = [(0.13, 1.14), (0.24, 1.19), (0.60, 1.17), (1.00, 1.12), (1.35, 1.00), (1.65, 0.80), (1.88, 0.53), (2.02, 0.24), (2.06, 0.0)]
SLIT = 1.06                          # how high the eyes are
HINGE = 1.14
CREST = V(0, 0.10, 2.06)


def radius(z):
    zs, rs = zip(*PROFILE)
    return np.interp(z, zs, rs)


def dome(m):
    m.bone("house", (0, 0, 0.1), "root")
    m.bone("helm", C + (0, 0, 0.13), "house")

    def skin(c):
        x, y, z = c.P[:, 0], c.P[:, 1] - C[1], c.P[:, 2]
        a = np.arctan2(y, x)
        d = steel("#6d6a75")(c)
        rib = np.abs(((a / math.tau * 12 + 0.5) % 1) - 0.5) * math.tau * np.hypot(x, y) / 12
        d["col"] = d["col"] * (0.90 + 0.16 * smooth(1 - rib / 0.26))[:, None]
        d = lay(d, steel(IRONWORK)(c), (rib < 0.018).astype(np.float32))
        for at, w in ((0.20, 0.065), (1.44, 0.060)):
            d = lay(d, gold()(c), (np.abs(z - at) < w).astype(np.float32))
            d = lay(d, steel("#4a4650")(c), (np.hypot(((a / math.tau * 36) % 1 - 0.5) * math.tau * np.hypot(x, y) / 36, z - at) < 0.026).astype(np.float32))
        for s in (0.35, math.pi - 0.35, math.pi / 2):                                  # slits for archers, on three sides
            u = np.angle(np.exp(1j * (a - s))) * np.hypot(x, y)
            k = np.minimum(np.maximum(np.abs(u) - 0.038, np.abs(z - 0.82) - 0.22), np.hypot(u, z - 0.62) - 0.085)
            d = lay(d, gold()(c), (k < 0.032).astype(np.float32))
            d = lay(d, light(*EMBER, by=lambda c, k=k: np.clip(0.35 - k * 9, 0, 1))(c), (k < 0).astype(np.float32))
        return lay(d, plain(c, "#1d181d", 0.9), (z < 0.135).astype(np.float32))
    shell = lathe([(0.13, 0.0)] + PROFILE, 30, 130, skin, 0.012, "z").move(*C)
    out = [shell.on("helm").set(name="helmet", dens=1.1)]
    # the comb over the crown
    P = []
    prof = [(r, z) for z, r in PROFILE if z > 1.3]
    line = [(-r, z) for r, z in prof] + [(r, z) for r, z in prof[::-1][1:]]
    for (ya, za), (y, z), (yb, zb) in zip([line[0]] + line[:-1], line, line[1:] + [line[-1]]):
        t = norm(V(0, yb - ya, zb - za))
        P.append(C + V(0, y, z) + V(0, -t[2], t[1]) * 0.035)
    out.append(limb(P, [(0.085, 0.050)] * len(P), (7, 14), (28, 90), gold(), power=3, up=(1, 0, 0)).on("helm").set(name="comb", dens=0.8))
    return out


def visor(m):
    """The face: it turns on two rosettes at the temples."""
    m.bone("visor", C + (0, 0, HINGE), "helm")
    wide = math.radians(82)

    def fn(u, v):
        a = -math.pi / 2 + (0.5 - u) * 2 * wide * -1
        s = np.abs(u - 0.5) * 2
        top, low = 1.32 - 0.10 * s ** 2, 0.70 + 0.16 * s ** 2 - 0.10 * np.maximum(0, 1 - s * 2.2)
        z = top + (low - top) * v
        r = radius(z) + 0.055 + 0.12 * np.maximum(0, 1 - s * 1.15) * np.sin(np.clip(v, 0, 1) * math.pi * 0.62 + 0.15)   # it comes to an edge in the middle, like a ship's bow
        return np.stack([C[0] + r * np.cos(a), C[1] + r * np.sin(a), z], -1)

    def skin(c):
        x, y, z = c.P[:, 0], c.P[:, 1] - C[1], c.P[:, 2]
        a = np.arctan2(y, x) + math.pi / 2
        u = a * 1.22
        d = steel("#85818c")(c)
        d = lay(d, gold()(c), ((c.q[:, 1] < c.q[:, 1].min() + 0.045) | (c.q[:, 1] > c.q[:, 1].max() - 0.045) | (np.abs(c.q[:, 0]) > np.abs(c.q[:, 0]).max() - 0.05)).astype(np.float32))
        k = np.maximum(np.abs(np.abs(u) - 0.47) - 0.33, np.abs(z - SLIT - 0.03 * np.abs(u)) - 0.055)
        d = lay(d, gold()(c), (k < 0.038).astype(np.float32))
        d = lay(d, light(*EMBER, by=lambda c: np.clip(0.2 - k * 14, 0, 1))(c), (k < 0).astype(np.float32))
        row = (z - 0.72) / 0.095
        hole = np.hypot(((u / 0.115 + 0.5 * (np.floor(row) % 2)) % 1 - 0.5) * 0.115, (row % 1 - 0.5) * 0.095) - 0.024
        on = (hole < 0) & (np.abs(u) > 0.10) & (np.abs(u) < 0.62 - 0.10 * np.floor(row)) & (row > 0) & (row < 2)
        d = lay(d, plain(c, "#231d22", 0.9), on.astype(np.float32))
        return lay(d, plain(c, "#2a252b", 0.9), (c.q[:, 2] < -0.5).astype(np.float32))
    out = [sheet(lambda u, v: fn(1 - u, v), (22, 7), (150, 60), 0.055, skin).on("visor").set(name="visor", dens=1.3)]
    for s in (1, -1):
        p = V(C[0] + s * 1.10, C[1] - 0.02, HINGE)
        out.append(lathe([(0.0, 0.0), (0.0, 0.20), (0.06, 0.20), (0.09, 0.15), (0.09, 0.10), (0.15, 0.07), (0.16, 0.0)], 14, 60, lambda c: lay(gold()(c), steel(IRONWORK)(c), ((c.q[:, 2] > 0.105) & (c.q[:, 2] < 0.145)).astype(np.float32)), 0.008).scale(s, 1, 1).move(*p).on("helm").set(name="rosette", dens=0.9))
    # the guns of those within
    for i, x in enumerate((-0.62, -0.30, 0.34, 0.66)):
        a = x / 1.22 - math.pi / 2
        d = V(math.cos(a), math.sin(a), 0)
        m.bone(f"gun{i}", C + d * 1.1 + (0, 0, SLIT), "visor")
        out.append(lathe([(-0.10, 0.0), (-0.10, 0.030), (0.36, 0.028), (0.37, 0.042), (0.43, 0.044), (0.43, 0.020), (0.38, 0.018), (0.38, 0.0)], 8, 34, lambda c: lay(steel("#6b6872")(c), gold()(c), (c.q[:, 0] > 0.36).astype(np.float32)), 0.004).rot("z", math.degrees(a)).move(*(C + d * 1.1 + V(0, 0, SLIT + 0.01))).on(f"gun{i}").set(name="gun", ghost=True, dens=0.6))
    return out


def patch():
    a, z = math.radians(-46), 1.62
    n = norm(V(math.cos(a), math.sin(a), 0.95))
    at = C + V(radius(z) * math.cos(a), radius(z) * math.sin(a), z) + n * 0.018
    o = [(-0.21, 0.15), (0.17, 0.18), (0.22, -0.13), (-0.16, -0.17)]
    out = [plate(o, 0.030, corner=0.03, rim=0.008, lo=0.09, hi=0.012, bulge=0.035, skin=steel("#8a5a38")).face(n, (0, 0, 1), at).on("helm").set(name="patch", dens=0.9)]
    side = norm(np.cross(V(0, 0, 1), n))
    up = np.cross(n, side)
    for x, y in ((-0.16, 0.11), (0.13, 0.135), (0.175, -0.09), (-0.12, -0.125)):
        out.append(ball(0.032, 6, 18, gold()).move(*(at - side * x + up * y + n * 0.022)).on("helm").set(name="bolt", dens=0.6))
    return out


def plume(m):
    """Three ostrich feathers in a socket of gold, in the owner's colour; the wind is the one of the whole town."""
    out = [lathe([(-0.04, 0.0), (-0.04, 0.17), (0.03, 0.17), (0.06, 0.10), (0.20, 0.085), (0.25, 0.13), (0.28, 0.12), (0.28, 0.0)], 12, 54, gold(), 0.008, "z").move(*CREST).on("helm").set(name="socket", dens=0.8)]
    chain = []
    for i, (dy, high, long) in enumerate(((0.10, 0.62, 1.12), (-0.16, 0.50, 1.02), (-0.03, 0.80, 0.95))):
        o = CREST + V(0, 0, 0.22)
        P = [o, o + V(0.10, dy * 0.5, high * 0.72), o + V(long * 0.45, dy * 1.2, high), o + V(long * 0.85, dy * 2.0, high * 0.62), o + V(long, dy * 2.3, high * 0.12)]
        knots = np.array(P, float)

        def who(Q, i=i, knots=knots):
            t = np.array([np.argmin(np.linalg.norm(spline(knots, np.linspace(0, 1, 31)) - q, axis=1)) / 30 for q in Q])
            a, b = smooth((t - 0.26) / 0.2), smooth((t - 0.60) / 0.2)
            return {f"plume{i}a": 1 - a, f"plume{i}b": a * (1 - b), f"plume{i}c": a * b}

        def feather(u, v, knots=knots, i=i):
            x = (u - 0.5) * 2
            t = np.clip(v, 0, 1)
            Q = spline(knots, t.ravel()).reshape(t.shape + (3,))
            w = 0.24 * np.sin(np.clip(0.10 + 0.90 * t, 0, 1) * math.pi) ** 0.55 * (1 - 0.10 * np.abs(((t * 11 + 0.8 * np.abs(x)) % 1) * 2 - 1)) + 0.02
            lean = (0.55, -0.55, 0.0)[i]
            Q[..., 1] += x * w * math.cos(lean)
            Q[..., 2] += x * w * math.sin(lean) - 0.10 * x * x * w * 2
            Q[..., 0] += 0.16 * np.abs(x) * w                                          # the barbs sweep toward the point
            return Q

        def vane(c):
            d = cloth(team=1.0)(c)
            x, v = c.q[:, 0], c.q[:, 1]
            k = np.abs(((v * 7.5 - 1.6 * np.abs(x)) % 1) - 0.5) * 2
            d["col"] = d["col"] * (0.74 + 0.40 * smooth(k))[:, None]
            return lay(d, gold()(c), (np.abs(x) < 0.016).astype(np.float32))
        out.append(sheet(feather, (6, 12), (40, 110), 0.030, vane).on(who).set(name="plume", ghost=True, dens=1.0, soft=70))
        b, c_ = spline(knots, np.array([0.36]))[0], spline(knots, np.array([0.70]))[0]
        m.bone(f"plume{i}a", o, "helm")
        m.bone(f"plume{i}b", b, f"plume{i}a")
        m.bone(f"plume{i}c", c_, f"plume{i}b")
        chain += [(f"plume{i}a", Vector(b)), (f"plume{i}b", Vector(c_)), (f"plume{i}c", Vector(P[-1]))]
    return out, chain


def bags():
    """Sacks of sand, two rows; before the door none."""
    out = []
    sack = lambda c: lay(cloth("#9c8a66")(c), leather("#5f5038")(c), (np.abs(np.abs(c.q[:, 0]) - 0.155) < 0.012).astype(np.float32))
    rnd = np.random.default_rng(4)
    for row, (r, z, n) in enumerate(((1.27, 0.205, 20), (1.245, 0.345, 20))):
        for i in range(n):
            a = -90 + 360 * (i + 0.5 * row) / n
            if abs((a + 90 + 180) % 360 - 180) < (26 if row == 0 else 34) or (row == 1 and 60 < a < 130):
                continue
            k = math.radians(a)
            b = ball(0.19, 7, 24, sack).scale(1.05, 0.62, 0.46).rot("z", a + 90 + rnd.uniform(-6, 6))
            x, y = C[0] + r * math.cos(k), C[1] + r * math.sin(k)
            out.append(b.move(np.clip(x, -1.30, 1.30), np.clip(y, -1.34, 1.34), z + rnd.uniform(-0.01, 0.01)).on("root").set(name="sandbag", dens=0.5))
    return out


def door():
    y = C[1] - 1.20
    w, h = 0.40, 0.56
    skin = lambda c: lay(stone("#8a848c", h=0.13, w=0.2)(c), lay(boards("#7a5334", 0.095)(c), gold()(c), ((np.abs(c.q[:, 1] - 0.13) < 0.022) | (np.abs(c.q[:, 1] - 0.36) < 0.022) | (np.hypot(c.q[:, 0] - 0.11, c.q[:, 1] - 0.25) < 0.026)).astype(np.float32)), (arch(c.q[:, 0], c.q[:, 1], w, h) < 0).astype(np.float32))
    p = plate([(-0.30, 0.0), (-0.30, 0.36), (-0.18, 0.54), (0.0, 0.66), (0.18, 0.54), (0.30, 0.36), (0.30, 0.0)], 0.16, corner=0.012, rim=0.010, lo=0.10, hi=0.012, skin=skin)
    out = [p.face((0, -1, 0), (0, 0, 1), (0, y, 0.12)).on("helm").set(name="portal")]
    out.append(block([(a, b, z) for a in (-0.34, 0.34) for b in (-1.44, y - 0.04) for z in (0.06, 0.165)], 0.012, stone("#7f7982", h=0.3, w=0.3)).on("root").set(name="step", dens=0.6))
    return out


def safehouse(textures=True):
    m = Model("safehouse", "humans")
    m.zoom = 1.0
    m.add(footing(), dome(m), visor(m), patch(), bags(), door())
    feathers, chain = plume(m)
    m.add(feathers)
    at = (-1.30, 1.28, 2.70)
    pole = limb([(-1.30, 1.28, 0.1), (-1.30, 1.28, 1.5), at], [0.034, 0.030, 0.022], (6, 3), (24, 60), boards(OAK), up=(1, 0, 0))
    tip_ = lathe([(-0.02, 0.0), (0.0, 0.045), (0.06, 0.040), (0.20, 0.0)], 7, 28, gold(), 0.004, "z").move(*at)
    flag, wind = pennant(m, at, "root", 0.95, 0.27)
    m.add(pole.on("root").set(name="pole"), tip_.on("root").set(name="tip"), flag)
    safehouse_moves.clips(m, wind, chain)
    m.build(textures)
    return m
