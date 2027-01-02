"""The Ore Drill: an iron woodpecker on a post behind the crystals. Its beak is the drill, a gold key in its back winds it. It stands
over an ore patch of 2 by 1 cells, so all of it keeps to the back and the left, and the crystals are seen before it."""
from humans_houses import *
from model import Model
import ore_drill_moves

IRONWORK = "#5c5964"
Y = 0.27                                 # how far behind the middle it stands
HIP = V(-0.56, Y, 1.36)
NECK = V(-0.10, Y, 1.86)
BEAK = V(0.15, Y - 0.07, 1.74)           # its root; in the resting pose it points straight down, so that it can turn round itself
LONG = 0.72
KEY = V(-0.55, Y, 1.72)
FOOT = V(-0.66, 0.33, 0.0)


def post(m):
    out = []
    boot = block([FOOT + V(x * k, y * k, z) for x in (-0.24, 0.24) for y in (-0.16, 0.16) for z, k in ((0.0, 1.0), (0.12, 1.0), (0.20, 0.72))], 0.016, steel(IRONWORK, trim=0.016))
    out.append(boot.set(name="boot", dens=0.8))
    top = HIP + V(0, 0, -0.10)
    mast = limb([FOOT + V(0, 0, 0.1), FOOT * 0.5 + top * 0.5, top], [(0.085, 0.085), (0.078, 0.078), (0.074, 0.074)], (7, 3), (36, 90), boards("#6a4630", 0.2), power=3, up=(0, 1, 0))
    out.append(mast.set(name="mast"))
    way = (top - FOOT - V(0, 0, 0.1)) / np.linalg.norm(top - FOOT - V(0, 0, 0.1))
    for t, col in ((0.16, None), (0.86, None)):
        at = FOOT + V(0, 0, 0.1) + way * (t * np.linalg.norm(top - FOOT - V(0, 0, 0.1)))
        out.append(lathe([(-0.035, 0.0), (-0.035, 0.105), (0.035, 0.105), (0.035, 0.0)], 9, 44, gold(), 0.008, "z").move(*at).set(name="band", dens=0.8))
    strut = limb([(-0.20, 0.40, 0.04), (-0.38, 0.35, 0.55), HIP + V(-0.02, 0.03, -0.34)], [(0.040, 0.046)] * 3, (5, 3), (22, 50), steel(IRON_MID), power=3, up=(0, 1, 0))
    out.append(strut.set(name="strut"))
    shoe = block([V(-0.20, 0.40, 0) + V(x, y, z) for x in (-0.10, 0.10) for y in (-0.08, 0.08) for z in (0.0, 0.09)], 0.014, steel(IRONWORK))
    out.append(shoe.set(name="shoe", dens=0.7))
    # where it was mended: a splint and two turns of rope
    a = FOOT + V(0.02, -0.095, 0.52)
    out.append(limb([a, a + V(0.03, 0, 0.44)], [(0.032, 0.046)] * 2, (5, 2), (20, 30), boards("#a8804e", 0.3), power=3, up=(0, 1, 0)).set(name="splint"))
    for z in (0.64, 0.86):
        out.append(limb([FOOT + V(0.02, -0.02, z - 0.032), FOOT + V(0.025, -0.02, z + 0.032)], [(0.118, 0.102)] * 2, (8, 2), (34, 24), leather("#cdb58a"), power=3, up=(0, 1, 0)).set(name="rope", dens=0.8))
    axle = lathe([(-0.25, 0.0), (-0.25, 0.085), (-0.20, 0.110), (-0.17, 0.110), (-0.17, 0.06), (0.17, 0.06), (0.17, 0.110), (0.20, 0.110), (0.25, 0.085), (0.25, 0.0)], 12, 56, gold(), 0.008, "y").move(*HIP)
    fork = [block([HIP + V(x, s * y, z) for x in (-0.075, 0.075) for y in (0.125, 0.165) for z in (-0.28, 0.06)], 0.012, steel(IRONWORK)).set(name="fork", dens=0.8) for s in (1, -1)]
    return [p.on("post") for p in out + fork + [axle.set(name="axle")]]


def bird(m):
    m.bone("body", HIP, "post")
    m.bone("head", NECK, "body")
    m.bone("bit", BEAK, "head")
    m.bone("sparks", BEAK + V(0, 0, -LONG), "root")

    def plates(c):
        under = smooth((0.05 - c.N[:, 2] + 0.5 * c.N[:, 0]) / 0.25)
        d = lay(steel("#5f5b68")(c), steel("#a59d9c")(c), under)
        seam = np.abs((c.q[:, 0] / 0.20) % 1 - 0.5) * 0.20
        d["col"] = d["col"] * np.where(seam < 0.010, 0.45, 1.0)[:, None]
        return d
    torso = limb([HIP + V(-0.20, 0, 0.00), HIP + V(-0.06, 0, 0.10), HIP + V(0.14, 0, 0.24), HIP + V(0.32, 0, 0.38), NECK + V(0.02, 0, 0.0)], [(0.09, 0.10), (0.19, 0.20), (0.225, 0.235), (0.18, 0.19), (0.12, 0.13)], (11, 7), (70, 90), plates, power=2.3, up=(0, 1, 0))
    out = [torso.set(name="torso", dens=1.1)]
    for i, (s, l) in enumerate(((0, 0.47), (1, 0.38), (-1, 0.38))):   # the tail it leans on
        t = plate([(-0.05, 0), (0.05, 0), (0.070, l * 0.75), (0.02, l), (-0.02, l), (-0.070, l * 0.75)], 0.030, corner=0.012, rim=0.008, lo=0.10, hi=0.012, skin=steel(IRON_MID, trim=0.010))
        out.append(t.rot("z", -13 * s).face((-0.55, 0, 0.84), (-0.83, 0, -0.56), HIP + V(-0.13, 0.055 * s, 0.045 - 0.02 * abs(s))).set(name="tail"))
    for s in (1, -1):                                       # wings folded on its flanks: the owner's paint, edged with gold
        w = plate([(0.02, -0.17), (0.17, -0.12), (0.21, 0.03), (0.14, 0.15), (-0.10, 0.17), (-0.34, 0.09), (-0.52, -0.05), (-0.30, -0.12)], 0.040, corner=0.03, rim=0.012, bulge=0.035, lo=0.10, hi=0.012,
                  skin=steel("#8b8792", trim=0.020, team=1.0))
        out.append(w.face((0, s, 0.30), (-0.62, 0, 0.78), HIP + V(0.14, 0.235 * s, 0.26)).set(name="wing", dens=1.1) if s > 0 else
                   w.rot("y", 180).face((0, 1, -0.30), (-0.62, 0, 0.78), HIP + V(0.14, 0.235 * s, 0.26)).set(name="wing", dens=1.1))

    def face(c):
        d = lay(steel("#8f8a95")(c), steel("#4a4753")(c), smooth((c.P[:, 2] - 1.985) / 0.02))
        line = (np.abs(c.P[:, 2] - 1.985) < 0.015)
        return lay(d, gold()(c), line.astype(np.float32))
    y = Y - 0.03
    skull = limb([(-0.12, Y, 1.84), (-0.06, Y, 1.96), (0.05, y, 1.99), (0.14, Y - 0.06, 1.91), (0.15, Y - 0.07, 1.76)], [(0.115, 0.125), (0.150, 0.155), (0.155, 0.160), (0.130, 0.135), (0.080, 0.080)], (10, 7), (64, 70), face, power=2.3, up=(0, 1, 0))
    top = [skull.set(name="skull", dens=1.2)]
    for s in (1, -1):
        eye = lathe([(-0.02, 0.0), (-0.02, 0.064), (0.018, 0.060), (0.022, 0.042), (0.030, 0.0)], 10, 44, lambda c: lay(gold()(c), light(*EMBER, by=lambda c: 0.7 + 0 * c.q[:, 0])(c), (c.q[:, 2] < 0.042).astype(np.float32)), 0.004, "y")
        if s < 0:
            eye.rot("z", 180)
        top.append(eye.move(0.085, y - 0.01 + 0.142 * s, 1.925).set(name="eye"))
    for i, (x, z, a, k) in enumerate(((0.03, 2.13, 100, 0.90), (-0.09, 2.11, 132, 1.10), (-0.17, 2.01, 160, 0.95))):   # the crest, as the horse's mane
        q = math.radians(a)
        t = plate([(-0.060, -0.07), (0.060, -0.07), (0.055, 0.06), (0.0, 0.22), (-0.045, 0.10)], 0.036, corner=0.012, rim=0.008, lo=0.10, hi=0.012, skin=gold())
        top.append(t.scale(k).face((0, -1, 0), (math.cos(q), 0, math.sin(q)), (x, y + 0.018, z)).set(name="crest"))
    collar = lathe([(-0.06, 0.0), (-0.06, 0.132), (0.0, 0.150), (0.06, 0.132), (0.06, 0.0)], 12, 56, gold(), 0.010, "z").move(BEAK[0], BEAK[1], BEAK[2] + 0.02)
    top.append(collar.set(name="chuck", dens=0.9))

    def thread(c):
        a = np.arctan2(c.P[:, 1] - BEAK[1], c.P[:, 0] - BEAK[0]) / TAU
        k = (a + (BEAK[2] - c.P[:, 2]) * 4.2) % 1.0
        return lay(steel("#c3bec6")(c), steel("#34323e")(c), (np.abs(k - 0.5) < 0.20).astype(np.float32))
    rows = [(0.0, 0.0), (0.0, 0.100), (-0.10, 0.112)]
    for i in range(5):                                      # five turns, each narrower
        z = -0.10 - 0.105 * i
        r = 0.116 * (1 - i / 6.0)
        rows += [(z - 0.055, r * 0.72), (z - 0.105, r * 0.90)]
    drill = lathe([(p, r) for p, r in rows + [(-LONG, 0.0)]][::-1], 9, 48, thread, 0.004, "z").move(*BEAK)
    # the key
    m.bone("key", KEY, "body")
    o = norm(V(-0.62, 0, 0.78)[None])[0]
    shaft = limb([HIP + V(0.06, 0, 0.26), HIP + V(0.06, 0, 0.26) + o * 0.26], [0.030, 0.030], (7, 2), (26, 30), gold())
    bow = []
    for s in (1, -1):
        bow.append(ring_of(0.082, 0.026).face((1e-3, 1, 0), o, HIP + V(0.06, 0, 0.26) + o * 0.30 + V(0.0, 0, 0) + norm(np.cross(o, V(0, 1, 0))[None])[0] * 0.080 * s))
    m.bones["key"] = (tuple(HIP + V(0.06, 0, 0.26)), "body")
    key = [p.on("key").set(name="key", ghost=True) for p in [shaft] + bow]
    chips = []                                              # what flies off where it strikes
    for i in range(6):
        a = TAU * i / 6 + 0.4
        o = norm(V(math.cos(a), math.sin(a), 0.75 + 0.35 * (i % 2))[None])[0]
        at = BEAK + V(0, 0, -LONG + 0.02) + o * (0.17 + 0.07 * (i % 2))
        chips.append(limb([at - o * 0.055, at, at + o * 0.085], [0.008, 0.045, 0.005], (4, 2), (14, 16), light(*BLUE, by=lambda c: 0.8 + 0 * c.q[:, 0])).on("sparks").set(name="chip", ghost=True, alone=True))
    return chips + [p.on("body").set(ghost=True) for p in out] + [p.on("head").set(ghost=True) for p in top] + [drill.on("bit").set(name="drill", ghost=True, dens=1.2)] + key


def ring_of(r, t):
    """A ring that looks along z."""
    way = [(math.cos(a) * r, math.sin(a) * r, 0) for a in np.linspace(0, TAU, 11)]
    return limb(way, [t] * 11, (6, 10), (22, 70), gold(), up=(0, 0, 1))


def ore_drill(textures=True):
    m = Model("ore_drill", "humans")
    m.bone("post", FOOT, "root")
    m.add(post(m), bird(m))
    ore_drill_moves.clips(m, BEAK + V(0, 0, -LONG), HIP)
    m.build(textures)
    return m
