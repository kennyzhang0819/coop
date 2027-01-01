"""The Safehouse: the army's soup kettle, turned upside down, feet in the air. Four sit under it and shoot out through slits that the smith has
cut; the ladle is the lever with which they lift the rim when they want to look. What they are proud of: that nothing has ever gone through
it. What is mended: a dent, with a boiler plate. The owner's is the tea towel in front, and the flag."""
from humans_houses import *
from model import Model
import safehouse_moves

IRONWORK, OAK, SOOT = "#5c5964", "#5f3f2b", "#302e36"
C = V(0, 0.16, 0)                    # the middle of the kettle
PROFILE = [(0.13, 1.20), (0.15, 1.24), (0.27, 1.24), (0.31, 1.09), (0.42, 1.08), (0.70, 1.16), (1.02, 1.18), (1.34, 1.10), (1.62, 0.92), (1.83, 0.64), (1.94, 0.32), (1.97, 0.0)]
SLIT = 0.98
REST_ = V(0.52, -1.27, 0.34)         # the stone the ladle turns on


def radius(z):
    zs, rs = zip(*PROFILE)
    return np.interp(z, zs, rs)


def kettle(m):
    m.bone("kettle", C + (0, 1.22, 0.13), "root")                                       # it is lifted in front and stands on its back rim

    def skin(c):
        x, y, z = c.P[:, 0], c.P[:, 1] - C[1], c.P[:, 2]
        a = np.arctan2(y, x)
        R = np.hypot(x, y)
        d = steel(SOOT)(c)
        d["col"] = d["col"] * (0.60 + 0.28 * step(1.7, 0.5, z + 0.25 * (c.noise(0.5, 2, 5) - 0.5)))[:, None]     # blackest where the fire was
        d = lay(d, steel("#8a5a38")(c), ((z > 0.26) & (z < 0.315)).astype(np.float32))
        for at, w in ((1.28, 0.050),):
            d = lay(d, steel("#9a6a3a")(c), (np.abs(z - at) < w).astype(np.float32))
            d = lay(d, gold()(c), (np.hypot(((a / math.tau * 30) % 1 - 0.5) * math.tau * R / 30, z - at) < 0.030).astype(np.float32))
        for s in (-148, -116, -64, -32, 90, 20, 160):                                  # the slits
            u = np.angle(np.exp(1j * (a - math.radians(s)))) * R
            k = np.maximum(np.abs(u) - 0.17, np.abs(z - SLIT) - 0.052)
            d = lay(d, gold()(c), (k < 0.036).astype(np.float32))
            d = lay(d, light(*EMBER, by=lambda c, k=k: np.clip(0.2 - k * 14, 0, 1))(c), (k < 0).astype(np.float32))
        # the sign of the kitchen: a spoon and a fork, crossed, in chalk
        u, v = x, (y + 0.60) * 1.15
        for q in (1, -1):
            p, r = (u + q * v) / 1.414 / 1.5, (v - q * u) / 1.414 / 1.5
            line = np.maximum(np.abs(p) - 0.018, np.abs(r) - 0.17)
            top = np.hypot(p / 0.055, (r - 0.17) / 0.075) - 1 if q > 0 else np.maximum(np.maximum(np.abs(p) - 0.055, np.abs(r - 0.18) - 0.065), -np.maximum(np.abs(np.abs(p) - 0.027) - 0.011, 0.155 - r))
            d = lay(d, plain(c, "#d6cfc0", 0.95), (((line < 0) | (top < 0)) & (z > 1.4) & (y < 0) & (np.hypot(u, v) < 0.5)).astype(np.float32))
        return lay(d, plain(c, "#1d181d", 0.9), (c.N[:, 2] < -0.6).astype(np.float32))
    out = [lathe([(0.20, 0.0), (0.20, 1.02), (0.13, 1.08)] + PROFILE, 30, 130, skin, 0.014, "z").move(*C).on("kettle").set(name="kettle", dens=1.1)]
    for a in (90, 210, 330):                                                           # three feet, in the air
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        o = C + d * 0.50
        out.append(limb([o + (0, 0, 1.70), o + d * 0.05 + (0, 0, 1.95), o + d * 0.11 + (0, 0, 2.14), o + d * 0.14 + (0, 0, 2.25)], [0.27, 0.185, 0.150, 0.135], (9, 7), (34, 50), lambda c: lay(steel(SOOT)(c), steel("#9a6a3a")(c), (c.q[:, 0] > 9).astype(np.float32)), up=(0, 1, 0)).on("kettle").set(name="foot", dens=0.8))
    for s, n in ((1, "ringR"), (-1, "ringL")):                                         # a ring to carry it by on either side
        p = V(C[0] + s * 1.20, C[1], 1.17)
        m.bone(n, p, "kettle")
        out.append(block([p + V(s * x, y, z) for x in (-0.10, 0.10) for y in (-0.13, 0.13) for z in (-0.075, 0.075)], 0.018, steel("#9a6a3a")).on("kettle").set(name="lug", dens=0.6))
        loop = [p + V(s * 0.055 + s * 0.05 * (1 - math.cos(a)), 0.235 * math.sin(a), -0.235 + 0.235 * math.cos(a)) for a in np.linspace(0, math.tau, 19)]
        out.append(limb(loop, [0.042] * 19, (7, 20), (24, 110), gold(), up=(s, 0, 0)).on(n).set(name="ring", ghost=True, dens=0.7))
    # the guns of those within
    for i, a in enumerate((-148, -116, -64, -32)):
        k = math.radians(a)
        d = V(math.cos(k), math.sin(k), 0)
        m.bone(f"gun{i}", C + d * 1.1 + (0, 0, SLIT), "kettle")
        out.append(lathe([(-0.10, 0.0), (-0.10, 0.034), (0.36, 0.031), (0.37, 0.046), (0.43, 0.048), (0.43, 0.022), (0.38, 0.020), (0.38, 0.0)], 8, 34, lambda c: lay(steel("#8e8a94")(c), gold()(c), (c.q[:, 0] > 0.36).astype(np.float32)), 0.004).rot("z", a).move(*(C + d * 1.1 + V(0, 0, SLIT))).on(f"gun{i}").set(name="gun", ghost=True, dens=0.6))
    return out


def under():
    """What one sees when the rim goes up: the light of a lamp on the ground, and four pairs of eyes."""
    out = [lathe([(0.0, 0.0), (0.0, 1.0), (0.012, 1.0), (0.012, 0.0)], 16, 60, light("#ffe08a", "#8a3a14", by=lambda c: np.clip(1.0 - np.hypot(c.P[:, 0], c.P[:, 1] + 0.55) / 1.0, 0, 1)), 0.0, "z").move(C[0], C[1], 0.125).on("root").set(name="lamplight", dens=0.5)]
    for x, y in ((-0.52, -0.66), (-0.17, -0.80), (0.20, -0.80), (0.54, -0.64)):
        head = ball(0.105, 7, 22, lambda c: lay(steel("#6b6872")(c), plain(c, "#1b1416", 0.9), (c.P[:, 2] < 0.215).astype(np.float32))).scale(1, 1, 0.95).move(x, y, 0.19)
        out.append(head.on("heads").set(name="head", dens=0.7, ghost=True))
        for s in (1, -1):
            out.append(ball(0.017, 5, 12, light("#fff6d8", "#ffb040", by=lambda c: 0.9)).move(x + 0.036 * s, y - 0.094, 0.185).on("heads").set(name="eye", dens=0.8, ghost=True))
    return out


def ladle(m):
    m.bone("ladle", REST_, "root")
    wood = boards("#8a6238", 0.4, True)
    P = [(-0.36, -1.20, 0.185), (0.10, -1.235, 0.27), (0.52, -1.27, 0.39), (1.02, -1.31, 0.52), (1.36, -1.335, 0.60)]
    out = [limb(P, [(0.050, 0.030), (0.044, 0.038), (0.044, 0.042), (0.040, 0.040), (0.046, 0.046)], (7, 8), (26, 70), wood).on("ladle").set(name="ladle", ghost=True, dens=0.8)]
    out.append(ball(0.20, 9, 40, lambda c: lay(wood(c), plain(c, "#4f3422", 0.9), (c.N[:, 2] > 0.75).astype(np.float32))).scale(1.0, 0.72, 0.30).move(-0.46, -1.215, 0.170).on("ladle").set(name="bowl", ghost=True, dens=0.8))
    out.append(block([REST_ + V(x, y, z) for x, y, z in ((-0.15, -0.12, -0.22), (0.15, -0.12, -0.22), (-0.15, 0.12, -0.22), (0.15, 0.12, -0.22), (-0.07, -0.10, 0.0), (0.07, -0.10, 0.0), (-0.07, 0.10, 0.0), (0.07, 0.10, 0.0))], 0.016, stone("#8a848c", h=0.3, w=0.3)).on("root").set(name="rest", dens=0.6))
    return out


def towel(m):
    """The cook's, hung over the band in front to dry."""
    o = V(0, C[1] - 1.17, 1.36)
    m.bone("towel", o + (0, -0.03, -0.10), "kettle")

    def fn(u, v):
        x = (u - 0.5) * 2
        z = o[2] - 0.74 * v
        r_ = np.interp(z, *zip(*PROFILE)) + 0.035 + 0.07 * v * v + 0.012 * np.cos(x * 7 + 1) * v
        a = x * 0.25 * (1 + 0.10 * v)
        return np.stack([C[0] + r_ * np.sin(a), C[1] - r_ * np.cos(a), z + 0.03 * x * x * v], -1)
    low = o[2] - 0.56
    stripes = lambda c, d: lay(d, cloth("#d8ccae")(c), (np.abs(np.abs(c.P[:, 2] - low) - 0.06) < 0.022).astype(np.float32))
    return [sheet(fn, (7, 8), (50, 80), 0.022, cloth(team=1.0, more=stripes)).on("towel").set(name="towel", ghost=True, dens=1.1)]


def patch():
    a, z = math.radians(-50), 1.60
    n = norm(V(math.cos(a), math.sin(a), 0.95))
    at = C + V(radius(z) * math.cos(a), radius(z) * math.sin(a), z) + n * 0.018
    o = [(-0.21, 0.15), (0.17, 0.18), (0.22, -0.13), (-0.16, -0.17)]
    out = [plate(o, 0.030, corner=0.03, rim=0.008, lo=0.09, hi=0.012, bulge=0.035, skin=steel("#8a5a38")).face(n, (0, 0, 1), at).on("kettle").set(name="patch", dens=0.9)]
    side = norm(np.cross(V(0, 0, 1), n))
    up = np.cross(n, side)
    for x, y in ((-0.16, 0.11), (0.13, 0.135), (0.175, -0.09), (-0.12, -0.125)):
        out.append(ball(0.032, 6, 18, gold()).move(*(at - side * x + up * y + n * 0.022)).on("kettle").set(name="bolt", dens=0.6))
    return out


def bags():
    """Sacks of sand, two rows; in front, where it is lifted, none."""
    out = []
    sack = lambda c: lay(cloth("#9c8a66")(c), leather("#5f5038")(c), (np.abs(np.abs(c.q[:, 0]) - 0.155) < 0.012).astype(np.float32))
    rnd = np.random.default_rng(4)
    for row, (r, z, n) in enumerate(((1.30, 0.205, 20), (1.27, 0.345, 20))):
        for i in range(n):
            a = -90 + 360 * (i + 0.5 * row) / n
            if abs((a + 90 + 180) % 360 - 180) < (76 if row == 0 else 88):
                continue
            k = math.radians(a)
            b = ball(0.19, 7, 24, sack).scale(1.05, 0.62, 0.46).rot("z", a + 90 + rnd.uniform(-6, 6))
            x, y = C[0] + r * math.cos(k), C[1] + r * math.sin(k)
            out.append(b.move(np.clip(x, -1.30, 1.30), np.clip(y, -1.34, 1.34), z + rnd.uniform(-0.01, 0.01)).on("root").set(name="sandbag", dens=0.5))
    return out


def safehouse(textures=True):
    m = Model("safehouse", "humans")
    m.zoom = 1.0
    m.bone("heads", C + (0, -0.6, 0.13), "root")
    m.add(footing(), kettle(m), patch(), under(), ladle(m), towel(m), bags())
    at = (-1.30, 1.28, 2.90)
    pole = limb([(-1.30, 1.28, 0.1), (-1.30, 1.28, 1.5), at], [0.034, 0.030, 0.022], (6, 3), (24, 60), boards(OAK), up=(1, 0, 0))
    tip_ = lathe([(-0.02, 0.0), (0.0, 0.045), (0.06, 0.040), (0.20, 0.0)], 7, 28, gold(), 0.004, "z").move(*at)
    flag, wind = pennant(m, at, "root", 0.95, 0.27)
    m.add(pole.on("root").set(name="pole"), tip_.on("root").set(name="tip"), flag)
    safehouse_moves.clips(m, wind)
    m.build(textures)
    return m
