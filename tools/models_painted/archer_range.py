"""The Archery Hall: a low house of oak with a tower that is a quiver. The arrows in it are as long as masts, and their feathers are light.
Before the door leans a target. What they are proud of: the quiver; what is mended: the roof, with a shield."""
from humans_houses import *
from model import Model
import archer_range_moves

OAK, PLASTER, ROOF = "#5f3f2b", "#b3a384", "#6b4a3a"
TOWER = V(0.72, 0.60, 0.0)
AIM = V(-0.86, -1.00, 0.80)
LEAN = 32                          # how far the target leans back


def hall(m):
    m.bone("house", (0, 0, 0.1), "root")
    x0, x1, y0, y1, eave = -1.22, 1.20, -0.62, 0.95, 1.12

    def wall(c):
        d = cloth(PLASTER)(c)
        u, z = flat(c)
        post = np.abs((u / 0.485 + 0.02) % 1 - 0.5) > 0.415
        brace = np.abs(np.abs((u / 0.97 + 0.5) % 1 - 0.5) * 0.97 - 0.10 - 0.62 * (z - 0.50)) < 0.030
        d = lay(d, boards(OAK, 0.2)(c), (post | (z < 0.52) | (np.abs(z - 1.05) < 0.07) | (brace & (z > 0.5))).astype(np.float32))
        d = lay(d, stone("#6f6972", h=0.13, w=0.25)(c), (z < 0.40).astype(np.float32))
        return windows(d, c, [(-0.10, 0.56, (-1, 0)), (0.42, 0.56, (-1, 0)), (-0.10, 0.56, (1, 0)), (-1.02, 0.56, (0, -1)), (-0.535, 0.56, (0, -1))], 0.17, 0.36)
    body = block([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (0.10, eave)], 0.018, wall)
    mid = (y0 + y1) / 2
    ends = [block([(x, y0, eave - 0.02), (x, y1, eave - 0.02), (x, mid, 2.02), (x - 0.1 * np.sign(x), y0, eave - 0.02), (x - 0.1 * np.sign(x), y1, eave - 0.02), (x - 0.1 * np.sign(x), mid, 2.02)], 0.012, lambda c: lay(cloth(PLASTER)(c), boards(OAK)(c), ((np.abs(c.P[:, 1] - mid) < 0.055) | (np.abs(np.abs(c.P[:, 1] - mid) - 0.95 * (2.0 - c.P[:, 2]) * 0.80) < 0.055)).astype(np.float32))) for x in (x0, x1)]
    roof = gable_roof(x0, x1, y0, y1, eave - 0.03, 2.10, shingles(ROOF), 0.15)
    ridge = limb([(x0 - 0.18, mid, 2.125), (0, mid, 2.105), (x1 + 0.18, mid, 2.125)], [(0.045, 0.040)] * 3, (6, 3), (28, 60), gold(), power=3)
    horns = [limb([(s * 1.36, mid, 2.12), (s * 1.47, mid, 2.24), (s * 1.40, mid, 2.40)], [0.042, 0.032, 0.008], (6, 5), (24, 36), gold()) for s in (1, -1)]
    shield = plate([(-0.17, 0.13), (-0.17, -0.04), (0.0, -0.24), (0.17, -0.04), (0.17, 0.13), (0.0, 0.18)], 0.030, keel=0.20, corner=0.02, rim=0.009, lo=0.09, hi=0.012, skin=steel("#a09aa6", trim=0.030, more=lambda c, d: emblem(lay(d, steel("#2b2730")(c), (np.abs(c.q[:, 0]) < 0.085).astype(np.float32)), c, (0, -0.02), 0.15, 1)))
    shield.scale(1.25).rot("z", 11).face((0, -0.74, 0.66), (0, 0.66, 0.74), (-0.52, -0.335, 1.735))
    parts = [(body.set(dens=0.9), "walls"), *[(e, "gable") for e in ends], (ridge, "ridge"), *[(h, "horn") for h in horns], (shield, "shield")]
    m.bone("roof", (0, mid, 1.6), "house")
    m.bone("walls", (0, mid, 0.1), "house")
    out = [p.on("walls" if n == "walls" else "roof").set(name=n) for p, n in parts]
    return out + [r.on("roof").set(dens=0.85) for r in roof]


def gates(m):
    """Two doors, for two are trained at a time."""
    out = []
    for i, x in enumerate((0.08, 0.76)):
        y = -0.66
        frame_ = plate([(-0.27, 0.0), (-0.27, 0.56), (-0.15, 0.78), (0.0, 0.90), (0.15, 0.78), (0.27, 0.56), (0.27, 0.0)], 0.10, corner=0.012, rim=0.010, lo=0.10, hi=0.012, skin=lambda c: lay(stone("#8a848c", h=0.13, w=0.2)(c), plain(c, "#1b1416", 0.9), (arch(c.q[:, 0], c.q[:, 1], 0.40, 0.76) < 0).astype(np.float32)))
        frame_.face((0, -1, 0), (0, 0, 1), (x, y - 0.03, 0.10))
        out.append(frame_.on("walls").set(name="portal"))
        m.bone(f"door{i}", (x - 0.19, y - 0.045, 0.1), "house")
        door = plate([(0.0, 0.0), (0.0, 0.50), (0.09, 0.64), (0.19, 0.74), (0.29, 0.64), (0.38, 0.50), (0.38, 0.0)], 0.035, corner=0.008, rim=0.006, lo=0.12, hi=0.012, skin=lambda c: lay(boards("#7a5334", 0.095)(c), gold()(c), ((np.abs(c.q[:, 1] - 0.16) < 0.022) | (np.abs(c.q[:, 1] - 0.46) < 0.022) | (np.hypot(c.q[:, 0] - 0.31, c.q[:, 1] - 0.32) < 0.026)).astype(np.float32)))
        out.append(door.face((0, -1, 0), (0, 0, 1), (x - 0.19, y - 0.045, 0.10)).on(f"door{i}").set(name="door", ghost=True))
        step_ = block([(x + a, b, z) for a in (-0.30, 0.30) for b in (-0.98, -0.68) for z in (0.08, 0.17)], 0.012, stone("#7f7982", h=0.3, w=0.3))
        out.append(step_.on("root").set(name="step", dens=0.6))
    return out


def quiver(m):
    """Leather on a frame of iron, sewn up one side, and eight arrows."""
    m.bone("quiver", TOWER + (0, 0, 0.1), "house")
    r = 0.56

    def skin(c):
        x = c.q[:, 0]
        a = np.arctan2(c.P[:, 1] - TOWER[1], c.P[:, 0] - TOWER[0])
        d = leather("#7a4a2c")(c)
        fold = np.cos(a * 9 + 0.6 * np.sin(x * 5))
        d["col"] = d["col"] * (1 - 0.12 * smooth(fold))[:, None]
        seam = np.abs(np.angle(np.exp(1j * (a + 2.25)))) * r
        lace = np.abs(seam - 0.09 * np.abs(((x / 0.17) % 1) * 2 - 1)) < 0.016
        d = lay(d, leather("#d2b98a")(c), (lace & (seam < 0.10) & (x > 0.2) & (x < 2.2)).astype(np.float32))
        for at in (0.16, 0.98, 1.72):
            d = lay(d, steel(IRON_MID)(c), (np.abs(x - at) < 0.070).astype(np.float32))
            d = lay(d, gold()(c), (np.abs(np.abs(x - at) - 0.062) < 0.012).astype(np.float32))
        d = lay(d, gold()(c), ((x > 2.18) | (x < 0.05)).astype(np.float32))
        sign = np.abs(np.angle(np.exp(1j * (a + 1.05))))
        k = arch(sign * r, x - 1.16, 0.20, 0.40)
        d = lay(d, gold()(c), (k < 0.030).astype(np.float32))
        d = lay(d, light(*EMBER, by=lambda c: np.clip(-k * 9 + 0.15, 0, 1))(c), ((k < 0) & (np.abs(x - 1.33) > 0.012)).astype(np.float32))
        return lay(d, plain(c, "#1d1517", 0.95), ((c.q[:, 2] < 0.50) & (x > 1.9)).astype(np.float32))
    case = lathe([(0.0, 0.0), (0.0, r - 0.02), (0.10, r - 0.02), (0.16, r - 0.05), (1.70, r + 0.015), (2.15, r + 0.06), (2.20, r + 0.10), (2.32, r + 0.10), (2.32, r - 0.03), (2.05, r - 0.06), (2.05, 0.0)], 18, 120, skin, 0.012, "z").move(*(TOWER + (0, 0, 0.1)))
    out = [case.on("quiver").set(name="quiver", dens=0.95)]
    for i, (a, d, h, t) in enumerate(((20, 0.34, 0.98, 7), (75, 0.30, 1.16, 6), (135, 0.35, 0.86, 9), (190, 0.32, 1.06, 7), (245, 0.34, 0.92, 9), (305, 0.33, 1.20, 8), (0, 0.03, 1.34, 0))):
        at = TOWER + (d * math.cos(math.radians(a)), d * math.sin(math.radians(a)), 2.12)
        m.bone(f"arrow{i}", at, "quiver")
        shaft = lathe([(-0.2, 0.0), (-0.2, 0.034), (h - 0.03, 0.034), (h, 0.052), (h + 0.06, 0.046), (h + 0.06, 0.0)], 7, 28, lambda c, h=h: lay(leather("#b08a58")(c), gold()(c), (c.q[:, 0] > h - 0.02).astype(np.float32)), 0.005, "z")
        bits = [shaft]
        for k in range(3):
            v = plate([(0.03, 0.0), (0.20, 0.10), (0.21, 0.44), (0.12, 0.56), (0.03, 0.50)], 0.026, corner=0.012, rim=0.006, lo=0.12, hi=0.014, skin=lambda c: light(*BLUE, by=lambda c: 0.42 - 4.0 * (c.q[:, 0] - 0.03) + 0.5 * (np.abs((c.q[:, 1] / 0.085) % 1 - 0.5) < 0.10))(c))
            bits.append(v.face((0, 1, 0), (0, 0, 1), (0, 0, h - 0.60)).rot("z", 120 * k + 50 * i))
        lean = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        for b in bits:
            b.rot((-lean[1], lean[0], 0), t).move(*at)
            out.append(b.on(f"arrow{i}").set(name="arrow" if b is bits[0] else "vane", ghost=True, dens=0.7))
    return out


def target(m):
    m.bone("target", AIM + (0, 0.1, -0.55), "root")
    m.bone("shot", AIM, "target")
    m.bone("shot2", AIM, "target")
    R = 0.60

    def face_(c):
        r = c.q[:, 2]
        front = c.q[:, 0] > 0.05
        d = leather("#c9ad72")(c)                                  # straw, wound in rings
        d["col"] = d["col"] * (0.86 + 0.16 * np.cos(c.q[:, 0] * 90))[:, None]
        for lo, hi, s in ((0.47, 0.60, cloth("#d8ccae")), (0.345, 0.47, cloth(team=1.0)), (0.235, 0.345, cloth("#d8ccae")), (0.12, 0.235, cloth(team=1.0)), (0.0, 0.12, gold())):
            d = lay(d, s(c), ((r >= lo) & (r < hi) & front).astype(np.float32))
        line = np.min([np.abs(r - x) for x in (0.47, 0.345, 0.235, 0.12)], axis=0) < 0.010
        return lay(d, plain(c, "#2a211f", 0.9), (line & front).astype(np.float32))
    disc = lathe([(-0.07, 0.0), (-0.07, R - 0.05), (-0.03, R), (0.05, R), (0.09, R - 0.03), (0.09, 0.0)], 22, 120, face_, 0.012)
    set_ = lambda p: p.rot("z", -90).rot("x", -LEAN).move(*AIM)
    out = [set_(disc).on("target").set(name="target", dens=1.15)]
    for s in (1, -1):
        out.append(limb([AIM + (0.46 * s, 0.16, 0.34), AIM + (0.50 * s, -0.10, -0.30), AIM + (0.53 * s, -0.19, -0.69)], [(0.045, 0.040)] * 3, (6, 3), (24, 40), boards(OAK), power=3, up=(1, 0, 0)).on("target").set(name="stand", dens=0.7))
    out.append(limb([AIM + (0, 0.30, 0.30), AIM + (0, 0.52, -0.70)], [(0.045, 0.040)] * 2, (6, 2), (24, 30), boards(OAK), power=3, up=(1, 0, 0)).on("target").set(name="stand", dens=0.7))
    for b, x, z in (("shot", 0.10, 0.06), ("shot2", -0.26, 0.20)):
        a = [lathe([(0.02, 0.0), (0.02, 0.020), (0.48, 0.020), (0.52, 0.0)], 6, 22, leather("#b08a58"), 0.003)]
        for k in range(3):
            a.append(plate([(0.0, 0.01), (0.03, 0.085), (0.18, 0.085), (0.24, 0.01)], 0.014, corner=0.006, rim=0.004, lo=0.10, hi=0.012, skin=light(*BLUE, by=lambda c: 0.5 + 0 * c.q[:, 0])).face((0, 0, 1), (0, 1, 0), (0.28, 0, 0)).rot("x", 120 * k))
        for p in a:
            p.move(0.06, x, z)
            out.append(set_(p).on(b).set(name="stuck", ghost=True, alone=True, dens=0.8))
    return out


def archer_range(textures=True):
    m = Model("archer_range", "humans")
    m.zoom = 1.0
    m.add(footing(), hall(m), gates(m), quiver(m), target(m))
    at = (-1.24, 0.90, 3.0)
    pole = limb([(-1.24, 0.90, 0.1), (-1.24, 0.90, 1.6), at], [0.034, 0.030, 0.022], (6, 3), (24, 60), boards(OAK), up=(1, 0, 0))
    tip_ = lathe([(-0.02, 0.0), (0.0, 0.045), (0.06, 0.040), (0.20, 0.0)], 7, 28, gold(), 0.004, "z").move(*at)
    flag, chain = pennant(m, at, "house", 0.95, 0.27)
    m.add(pole.on("house").set(name="pole"), tip_.on("house").set(name="tip"), flag)
    n = V(0, -math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN)))
    archer_range_moves.clips(m, chain, Vector(n))
    m.build(textures)
    return m
