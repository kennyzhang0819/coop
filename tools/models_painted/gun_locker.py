"""The Gun Locker: a gun case for giants. Its arched lid is the roof, and the gate is the padlock: who has the key may go in. A long musket leans
in the straps and looks over the whole town; its muzzle is the chimney. When something is thought out within, the lock springs, the lid
goes up, and one sees the racks. What they are proud of: the lock. What is mended: one hoop of the lid, with rope."""
from humans_houses import *
from model import Model
from shapes import slab
import gun_locker_moves

OAK, IRONWORK = "#62432f", "#5c5964"
X, Y0, Y1 = 1.16, -0.86, 0.86       # half the length of the case, its front and back
LOW, EDGE, HIGH = 0.13, 1.06, 1.72  # the floor, where the lid begins, its top
HINGE = V(0, Y1, EDGE)
LOCK = V(0.0, Y0 - 0.20, 0.50)
STRAPS = (-0.80, 0.80)


def vault(y):
    """The lid's height over a place across it."""
    k = np.clip((y - (Y0 + Y1) / 2) / ((Y1 - Y0) / 2), -1, 1)
    return EDGE + (HIGH - EDGE) * (1 - np.abs(k) ** 2.3) ** (1 / 2.3)


def case(m):
    m.bone("house", (0, 0, 0.1), "root")

    def wall(c):
        u, z = flat(c)
        d = boards(OAK, 0.155, True)(c)
        d = lay(d, steel(IRONWORK)(c), ((z < LOW + 0.16) | (z > EDGE - 0.10)).astype(np.float32))
        d = lay(d, gold()(c), ((np.abs(z - LOW - 0.16) < 0.011) | (np.abs(z - EDGE + 0.10) < 0.011)).astype(np.float32))
        return windows(d, c, [(-0.30, 0.42, (-1, 0)), (0.30, 0.42, (-1, 0)), (-0.30, 0.42, (1, 0)), (0.30, 0.42, (1, 0))], 0.22, 0.46)
    t = 0.10
    out = []
    for lo, hi in (((-X, Y0, LOW), (X, Y0 + t, EDGE)), ((-X, Y1 - t, LOW), (X, Y1, EDGE)), ((-X, Y0, LOW), (-X + t, Y1, EDGE)), ((X - t, Y0, LOW), (X, Y1, EDGE))):
        out.append(block([(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], 0.014, wall).on("house").set(name="walls", dens=0.9))
    # corners of iron, as on a sea chest, and feet like a lion's
    for x in (-X, X):
        for y in (Y0, Y1):
            sx, sy = np.sign(x), np.sign(y)
            out.append(block([(x + sx * a, y + sy * b, z) for a in (-0.13, 0.045) for b in (-0.13, 0.045) for z in (LOW + 0.02, EDGE - 0.005)], 0.016, steel(IRONWORK, more=lambda c, d: lay(d, gold()(c), ((np.abs(c.P[:, 2] - 0.42) < 0.02) | (np.abs(c.P[:, 2] - 0.80) < 0.02)).astype(np.float32)))).on("house").set(name="corner", dens=0.7))
            out.append(ball(0.17, 8, 30, gold()).scale(1, 1, 0.72).move(x + sx * 0.02, y + sy * 0.02, 0.19).on("house").set(name="foot", dens=0.7))
    for x in STRAPS:
        out.append(block([(x + a, Y0 - 0.035, z) for a in (-0.10, 0.10) for z in (LOW, EDGE - 0.02)] + [(x + a, Y0 + 0.02, z) for a in (-0.10, 0.10) for z in (LOW, EDGE - 0.02)], 0.010, strap_skin(x)).on("house").set(name="strap", dens=0.7))
    # what is within: a red-hot quiet light, and racks with six long guns
    glow = block([(x, y, z) for x in (-X + t, X - t) for y in (Y0 + t, Y1 - t) for z in (EDGE - 0.27, EDGE - 0.25)], 0.0, light("#ffe08a", "#e0701a", by=lambda c: np.clip(1.15 - np.hypot(c.P[:, 0] / 1.3, c.P[:, 1] / 1.0), 0, 1) ** 1.4), cut=0)
    out.append(glow.on("house").set(name="inside", dens=0.6))
    for y in (-0.36, 0.38):
        out.append(block([(x, y + b, EDGE + z) for x in (-0.98, 0.98) for b in (-0.05, 0.05) for z in (-0.24, -0.14)], 0.008, boards("#7a5334", 0.3, True)).on("house").set(name="rack", dens=0.5))
    for i in range(6):
        x = -0.80 + 0.32 * i
        out += [p.rot("z", 90).move(x, -0.58, EDGE - 0.09).on("house").set(ghost=True, dens=0.5) for p in musket(1.14, 0.8)]
    return out


def strap_skin(x):
    def f(c):
        d = steel(IRONWORK)(c)
        edge = np.abs(np.abs(c.P[:, 0] - x) - 0.080) < 0.014
        d = lay(d, gold()(c), edge.astype(np.float32))
        along = np.where(np.abs(c.N[:, 2]) > 0.6, c.P[:, 1], c.P[:, 2])
        return lay(d, steel("#b5aca0")(c), (np.hypot(c.P[:, 0] - x, (along / 0.20 % 1 - 0.5) * 0.20) < 0.026).astype(np.float32))
    return f


def musket(long, k=1.0):
    """Lies along +x, its butt at 0. k: how thick."""
    stock = [(0.0, -0.105), (0.0, 0.045), (0.05, 0.060), (0.30, 0.030), (0.42, 0.045), (long * 0.80, 0.030), (long * 0.80, -0.022), (0.46, -0.040), (0.36, -0.050), (0.24, -0.045), (0.05, -0.115)]
    o = [(x, z * k) for x, z in stock]
    parts = [slab(o, 0.085 * k, 0.014, boards("#7a5334", 0.5, True))]
    parts.append(lathe([(0.34, 0.0), (0.34, 0.040 * k), (long * 0.9, 0.031 * k), (long * 0.9, 0.042 * k), (long, 0.050 * k), (long, 0.022 * k), (long - 0.06, 0.020 * k), (long - 0.06, 0.0)], 8, 40, lambda c: lay(steel("#8e8a94")(c), gold()(c), (np.abs(c.q[:, 0] - long * 0.9) < 0.025).astype(np.float32)), 0.005).move(0, 0, 0.060 * k))
    return [p.set(name="musket") for p in parts]


def quilt(c):
    """The lining of the lid: padded leather, a brass nail at every crossing."""
    a, b = (c.P[:, 0] + c.P[:, 1]) / 0.34, (c.P[:, 0] - c.P[:, 1]) / 0.34
    k = np.minimum(np.abs(a % 1 - 0.5), np.abs(b % 1 - 0.5))
    d = leather("#5d4433")(c)
    d["col"] = d["col"] * (0.55 + 1.6 * np.clip(k, 0, 0.36))[:, None]
    return lay(d, gold()(c), (np.hypot(a % 1 - 0.5, b % 1 - 0.5) < 0.13).astype(np.float32))


def lid(m):
    m.bone("lid", HINGE, "house")
    out = []
    n = 13
    k = np.linspace(-1, 1, n)
    ys = np.sin(k * math.pi / 2) * (Y1 - Y0) / 2
    zs = vault(ys)

    def skin(c):
        """Long boards over the vault, each lying over the one below."""
        v = np.arctan2(c.P[:, 1], c.P[:, 2] - EDGE + 0.25)
        x = v / 0.235
        one = np.sin(np.floor(x) * 91.7) * 4375.85
        d = leather("#6b4a3a")(c)
        d["col"] = d["col"] * ((0.84 + 0.30 * (one - np.floor(one))) * np.where(np.abs(x % 1 - 0.5) > 0.45, 0.48, 1.0))[:, None]
        end = np.abs(c.P[:, 0]) > X - 0.06
        d = lay(d, gold()(c), (end & (np.abs(c.N[:, 0]) < 0.7)).astype(np.float32))
        side = np.abs(c.N[:, 0]) > 0.7
        face = boards("#7a5334", 0.16)(c)
        r = np.maximum(np.hypot(c.P[:, 1], (c.P[:, 2] - EDGE) * 1.15) - 0.50, -9)
        face = lay(face, gold()(c), (np.abs(r) < 0.022).astype(np.float32))
        face = lay(face, light(*EMBER, by=lambda c: np.clip(0.95 - 1.5 * np.hypot(c.P[:, 1], c.P[:, 2] - EDGE), 0, 1))(c), ((np.hypot(c.P[:, 1], (c.P[:, 2] - EDGE - 0.22)) < 0.17) & (np.minimum(np.abs(c.P[:, 1]), np.abs(c.P[:, 2] - EDGE - 0.22)) > 0.014)).astype(np.float32))
        face = lay(face, gold()(c), (np.abs(np.hypot(c.P[:, 1], c.P[:, 2] - EDGE - 0.22) - 0.185) < 0.018).astype(np.float32))
        d = lay(d, face, side.astype(np.float32))
        return lay(d, plain(c, "#33241f", 0.9), (c.N[:, 2] < -0.3).astype(np.float32))
    out.append(block([(s * (X + 0.02), y, z) for s in (1, -1) for y, z in zip(ys, zs)], 0.014, skin).on("lid").set(name="lid", dens=1.0))
    out.append(block([(s * (X + 0.045), y * 1.045, EDGE + z) for s in (1, -1) for y in (Y0, Y1) for z in (-0.02, 0.075)], 0.012, steel(IRONWORK, more=lambda c, d: lay(lay(d, gold()(c), (c.P[:, 2] > EDGE + 0.055).astype(np.float32)), quilt(c), ((c.N[:, 2] < -0.5) & (np.abs(c.P[:, 0]) < X - 0.10) & (np.abs(c.P[:, 1]) < Y1 - 0.10)).astype(np.float32)))).on("lid").set(name="rim", dens=0.7))
    for x in STRAPS + (0.0,):
        mended = x == 0.80
        P = [V(x, y * 1.01, vault(y) + 0.012) for y in ys]
        O = []
        for a, b in zip([P[0]] + P[:-1], P[1:] + [P[-1]]):
            t = norm(b - a)
            O.append(V(0, -t[2], t[1]))
        if mended:                                                                     # a hoop that broke, lashed with rope
            for dx in (-0.075, -0.025, 0.025, 0.075):
                out.append(limb([p + V(dx, 0, 0.012) for p in P], [0.032] * n, (6, 12), (18, 90), lambda c: lay(leather("#c9ad72")(c), leather("#7d683f")(c), (np.abs((c.q[:, 0] / 0.07) % 1 - 0.5) > 0.38).astype(np.float32)), up=(1, 0, 0)).on("lid").set(name="rope", dens=0.6))
        else:
            out.append(strap(P, O, 0.20 if x else 0.26, 0.045, strap_skin(x) if x else (lambda c: lay(steel(IRONWORK)(c), gold()(c), (np.abs(np.abs(c.P[:, 0]) - 0.105) < 0.016).astype(np.float32))), lo=14, hi=90).on("lid").set(name="hoop", dens=0.8))
    hasp = plate([(-0.15, 0.24), (0.15, 0.24), (0.15, -0.16), (0.08, -0.24), (-0.08, -0.24), (-0.15, -0.16)], 0.040, corner=0.016, rim=0.010, lo=0.10, hi=0.012, skin=steel(IRONWORK, trim=0.022))
    out.append(hasp.face((0, -1, 0), (0, 0, 1), (0, Y0 - 0.055, EDGE - 0.02)).on("lid").set(name="hasp"))
    for x in (-0.80, 0.80):                                                            # hinges behind
        out.append(lathe([(-0.13, 0.0), (-0.13, 0.060), (0.13, 0.060), (0.13, 0.0)], 9, 30, gold(), 0.006).move(x, Y1 + 0.05, EDGE).on("house").set(name="hinge", dens=0.5))
    return out


def padlock(m):
    """As high as a man. Its keyhole is the door."""
    m.bone("lock", LOCK + (0, 0.14, 0.40), "house")
    m.bone("shackle", LOCK + V(-0.20, 0.0, 0.34), "lock")
    o = [(-0.40, -0.16), (-0.33, -0.32), (-0.20, -0.37), (0.20, -0.37), (0.33, -0.32), (0.40, -0.16), (0.40, 0.18), (0.32, 0.33), (-0.32, 0.33), (-0.40, 0.18)]

    def skin(c):
        x, y = c.q[:, 0], c.q[:, 1]
        d = gold()(c)
        rim = np.maximum(np.abs(x) - 0.33, np.abs(y + 0.02) - 0.28)
        d = lay(d, steel("#8a6a3a")(c), (rim < 0).astype(np.float32))
        d = lay(d, gold()(c), ((np.abs(rim + 0.030) < 0.010)).astype(np.float32))
        d = lay(d, steel("#4a4650")(c), (np.hypot(np.abs(x) - 0.285, np.abs(y + 0.02) - 0.235) < 0.026).astype(np.float32))
        k = np.minimum(np.hypot(x, y - 0.085) - 0.125, np.maximum(np.abs(x) - 0.075 - 0.28 * np.maximum(-y + 0.02, 0), np.abs(y + 0.145) - 0.205))
        d = lay(d, gold()(c), (k < 0.030).astype(np.float32))
        return lay(d, light(*EMBER, by=lambda c: np.clip(-k * 6 + 0.1, 0, 1))(c), (k < 0).astype(np.float32))
    body = plate(o, 0.20, corner=0.03, rim=0.016, lo=0.10, hi=0.010, skin=skin)
    out = [body.face((0, -1, 0), (0, 0, 1), LOCK).on("lock").set(name="lock", dens=1.4)]
    c_ = LOCK + V(0, 0, 0.30)
    P = [c_ + V(-0.20, 0, 0.0), c_ + V(-0.20, 0, 0.20)] + [c_ + V(0.20 * math.cos(a), 0, 0.24 + 0.17 * math.sin(a)) for a in np.radians((160, 125, 90, 55, 20))] + [c_ + V(0.20, 0, 0.20), c_ + V(0.20, 0, 0.0)]
    out.append(limb(P, [0.056] * len(P), (9, 16), (32, 100), steel("#a9a4ac"), up=(0, 1, 0)).on("shackle").set(name="shackle", ghost=True))
    step_ = block([(a, b, z) for a, b in ((-0.34, Y0), (0.34, Y0), (-0.44, -1.44), (0.44, -1.44)) for z in (0.06, 0.155)], 0.010, stone("#7f7982", h=0.3, w=0.3))
    return out + [step_.on("root").set(name="step", dens=0.6)]


def long_gun(m):
    """The musket stands behind the right corner, twice as high as the case."""
    at, to = V(1.33, 1.17, 0.13), V(1.27, 1.23, 3.02)
    m.bone("gun", at, "house")
    m.bone("smoke", to, "gun")
    L = float(np.linalg.norm(to - at))
    out = musket(L, 2.0)
    for k, w, h in ((0.58, 0.20, 0.24), (1.15, 0.20, 0.22), (L * 0.70, 0.20, 0.20)):   # bands of brass round barrel and stock
        out.append(box(0.10, w, h, 0.012, gold()).move(k, 0, 0.05).set(name="band", dens=0.5))
    out.append(lathe([(-0.03, 0.0), (-0.03, 0.10), (0.03, 0.085), (0.03, 0.0)], 9, 36, steel("#8e8a94"), 0.006).rot("z", 90).move(0.52, 0.10, 0.02).set(name="gunlock", dens=0.7))
    out.append(limb([(0.50, 0.12, 0.03), (0.40, 0.13, 0.14), (0.46, 0.13, 0.25), (0.55, 0.12, 0.23)], [0.032, 0.032, 0.028, 0.018], (6, 6), (22, 40), gold(), up=(0, 1, 0)).set(name="hammer", dens=0.7))
    for p in out:
        p.rot("x", 90).rot("y", -90).rot("y", -1.2).rot("x", -1.2).move(*at).on("gun").set(ghost=True)
    return out


def gun_locker(textures=True):
    m = Model("gun_locker", "humans")
    m.zoom = 1.0
    m.add(footing(), case(m), lid(m), padlock(m), long_gun(m))
    at = (-1.30, 1.14, 2.95)
    pole = limb([(-1.30, 1.14, 0.1), (-1.30, 1.14, 1.6), at], [0.034, 0.030, 0.022], (6, 3), (24, 60), boards(OAK), up=(1, 0, 0))
    tip_ = lathe([(-0.02, 0.0), (0.0, 0.045), (0.06, 0.040), (0.20, 0.0)], 7, 28, gold(), 0.004, "z").move(*at)
    flag, chain = pennant(m, at, "house", 0.95, 0.27)
    m.add(pole.on("house").set(name="pole"), tip_.on("house").set(name="tip"), flag)
    m.add(*[banner((x, Y0 - 0.030, 0.98), 0.26, 0.74).on("house") for x in (-0.53, 0.53)])
    gun_locker_moves.clips(m, chain)
    m.build(textures)
    return m
