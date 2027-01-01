"""The Snap Mine: a bear trap that walks like a crab. Two toothed shells on a spring, a rocket between them for a tongue, a key at the back
that winds it up. What they are proud of: the key; what is mended: the right shell."""
import math
import random

from humans_men import *
from model import Model
import snapmine_moves

MID = V(0, 0, 0.23)
A, B, C = 0.47, 0.40, 0.33               # half the shell's length, width, height
HINGE = V(0, 0.33, 0.235)
LEGS = [0.25, 0.0, -0.25]


def leg_at(i):
    x = LEGS[i]
    return V(x, 0.27, 0.235), V(x * 1.45 + 0.02, 0.52, 0.37), V(x * 1.95 + 0.02, 0.655, 0.02)


def half(side):
    """One shell, as if it were the left one. Its edge has the teeth; closed they close the seam."""
    def fn(u, v):
        a = np.pi * (0.03 + 0.94 * u)                      # front to back
        b = np.radians(3 + 84 * v)                         # from the seam down to the hinge
        r = 1.0
        x = np.cos(a) * A
        w = np.sin(a) ** 0.75
        return np.stack([x * r, np.sin(b) * B * w, MID[2] + np.cos(b) * C * w ** 0.9], -1)

    def skin(c):
        d = steel(IRON_PALE, team=1.0)(c)
        v = c.q[:, 1]
        d = lay(d, steel(IRON_MID)(c), (v > v.max() * 0.56).astype(np.float32))
        rib = np.abs(np.abs(c.P[:, 0]) - 0.17) < 0.016
        d = lay(d, gold()(c), ((v < 0.045) | (np.abs(v - v.max() * 0.56) < 0.014) | rib & (v < v.max() * 0.56)).astype(np.float32))
        inner = c.q[:, 2] < -0.5
        d = lay(d, steel("#3a3440")(c), inner.astype(np.float32))
        lining = inner & (v > 0.07) & (v < v.max() - 0.05) & ~rib          # his colour in the open mouth too, or nobody knows whose it is
        return lay(d, steel(IRON_PALE, team=1.0)(c), lining.astype(np.float32))
    shell = sheet(lambda u, v: fn(1 - u, v), (12, 6), (90, 60), 0.030, skin)
    out = [shell.set(name="shell", dens=1.15, soft=60.0)]
    for k in range(5):
        u = (k + (0.5 if side > 0 else 1.0)) / 5.5
        at = fn(np.array(u), np.array(0.0))
        t = lathe([(-0.02, 0.0), (0.0, 0.058), (0.04, 0.048), (0.185, 0.0)], 5, 20, steel("#d9d3c8"), 0.003)
        out.append(t.aim((0.0, -1, -0.15), (0, 0, 1)).move(*(at + V(0, 0.012, -0.018))).set(name="tooth", dens=0.8))
    if side < 0:
        at, o = spot(shell, (-0.5, 0.75, 0.75))
        out.append(bolted([(-0.085, -0.065), (0.075, -0.075), (0.09, 0.055), (-0.07, 0.07)], at, o, (1, 0, 0), onto=shell, turn=12, col="#8a5a38", thick=0.012))
    return out


def shells(m):
    m.bone("jaw.L", HINGE, "body")
    m.bone("jaw.R", HINGE * (1, -1, 1), "body")
    out = [p.on("jaw.L") for p in half(1)]
    for p in half(-1):
        out.append(p.scale(1, -1, 1).on("jaw.R").set(name=p.name + "2"))
    return [p.set(ghost=True, alone=True) for p in out]


def works(m):
    m.bone("body", MID, "root")
    base = lathe([(-0.10, 0.0), (-0.10, 0.20), (-0.05, 0.30), (0.0, 0.345), (0.035, 0.345), (0.05, 0.31), (0.05, 0.22), (0.0, 0.0)], 18, 88, lambda c: lay(steel(IRON_MID)(c), gold()(c), ((c.q[:, 2] > 0.318) | (np.abs(c.q[:, 2] - 0.235) < 0.014) & (c.q[:, 0] > 0)).astype(np.float32)), 0.006, "z").scale(1.22, 1.0, 1.0).move(*MID)
    hinges = [lathe([(-0.10, 0.0), (-0.10, 0.032), (0.10, 0.032), (0.10, 0.0)], 8, 32, gold(), 0.006).move(x, HINGE[1], HINGE[2]) for x in (-0.13, 0.13)]
    # eyes on short stalks, as crabs have them
    m.bone("eye.L", (0.43, 0.10, 0.28), "body")
    stalk = limb([(0.38, 0.085, 0.24), (0.46, 0.10, 0.27), (0.50, 0.115, 0.335)], [0.026, 0.021, 0.024], (6, 4), (20, 30), steel(IRON))
    eye = lathe([(-0.045, 0.0), (-0.035, 0.040), (0.0, 0.054), (0.030, 0.052), (0.034, 0.038), (0.046, 0.0)], 9, 40, lambda c: lay(gold()(c), light(*BLUE, by=lambda c: smooth(1.3 - c.q[:, 2] / 0.036))(c), ((c.q[:, 2] < 0.041) & (c.q[:, 0] > 0.0)).astype(np.float32)), 0.003).aim((1, 0.18, 0.55)).move(0.51, 0.118, 0.365)
    # the key
    m.bone("key", (-0.52, 0, 0.26), "body")
    shaft = lathe([(-0.24, 0.0), (-0.24, 0.022), (-0.02, 0.022), (0.0, 0.050), (0.03, 0.050), (0.05, 0.0)], 7, 32, gold(), 0.004).move(-0.50, 0, 0.26)
    bow = []
    for s in (1, -1):
        ring_ = [(0.0, 0.02 * s), (-0.02, 0.085 * s), (0.02, 0.150 * s), (0.085, 0.145 * s), (0.110, 0.080 * s), (0.070, 0.022 * s)]
        bow.append(limb([(-0.66 - x * 1.15, y, 0.26) for x, y in [*ring_, ring_[0]]], [(0.022, 0.030)] * 7, (6, 10), (28, 90), gold(), power=3))
    drum = lathe([(-0.06, 0.0), (-0.06, 0.07), (0.02, 0.085), (0.10, 0.085), (0.10, 0.0)], 10, 44, steel(IRON), 0.006).move(-0.46, 0, 0.26)
    # the rocket stands on its tail, nose up
    m.bone("rocket", MID + (0, 0, 0.0), "body")
    rocket = lathe([(0.02, 0.0), (0.02, 0.062), (0.06, 0.078), (0.17, 0.078), (0.20, 0.062), (0.28, 0.0)], 10, 48, lambda c: lay(lay(steel("#c8c2b8")(c), gold()(c), (np.abs(c.q[:, 0] - 0.085) < 0.014).astype(np.float32)), light(*EMBER, by=lambda c: smooth((c.q[:, 0] - 0.16) / 0.10))(c), (c.q[:, 0] > 0.175).astype(np.float32)), 0.004, "z").move(*MID)
    m.bone("tip", MID + (0, 0, 0.30), "rocket")
    out = [base.on("body").set(name="base")] + [q.on("body").set(name="hinge") for h in hinges for q in both(h)] + [drum.on("body").set(name="drum")]
    out += both(stalk.on("eye.L").set(name="stalk")) + both(eye.on("eye.L").set(name="eye", dens=1.4))
    out += [p.on("key").set(name=n, ghost=True) for p, n in ((shaft, "shaft"), (bow[0], "bow"), (bow[1], "bow2"))]
    return out + [rocket.on("rocket").set(name="rocket", ghost=True, alone=True)]


def legs(m):
    out = []
    for i in range(3):
        a, b, c = leg_at(i)
        m.bone(f"up{i}.L", a, "body")
        m.bone(f"low{i}.L", b, f"up{i}.L")
        m.bone(f"toe{i}.L", c, f"low{i}.L")
        up = limb([a, (a + b) / 2 + (0, 0, 0.02), b], [(0.050, 0.040), (0.046, 0.038), (0.042, 0.036)], (6, 4), (28, 36), steel(IRON_MID), power=3)
        low = limb([b + (0, -0.01, 0.01), (b * 0.5 + c * 0.5) + (0, 0.025, 0.02), c * 0.9 + b * 0.1, c + (0, 0.0, -0.02)], [(0.050, 0.048), (0.042, 0.040), (0.024, 0.024), 0.006], (6, 6), (28, 50), lambda q: lay(steel(IRON_PALE)(q), gold()(q), ((q.q[:, 0] < -0.11) | (q.P[:, 2] < 0.10)).astype(np.float32)), power=3)
        knee = lathe([(-0.05, 0.0), (-0.05, 0.046), (0.05, 0.046), (0.05, 0.0)], 8, 32, gold(), 0.008).move(*b)
        out += [q for p, bone, n in ((up, f"up{i}.L", "upper"), (low, f"low{i}.L", "lower"), (knee, f"low{i}.L", "knee")) for q in both(p.on(bone).set(name=n, ghost=True))]
    return out


def dirt(m):
    """The heap it throws up as it digs in: clods in a ring, nothing in the middle."""
    m.bone("dirt", (0, 0, 0), "root")
    rnd, out = random.Random(4), []
    for k in range(11):
        a = TAU * k / 11 + rnd.uniform(-0.1, 0.1)
        r, h = rnd.uniform(0.10, 0.15), rnd.uniform(0.06, 0.12)
        x, y = 0.60 * math.cos(a), 0.56 * math.sin(a)
        pts = [(x + r * math.cos(b) * rnd.uniform(0.8, 1.2), y + r * math.sin(b) * rnd.uniform(0.8, 1.2), z) for z, s in ((-0.04, 1),) for b in np.linspace(0, TAU, 6)[:-1]] + [(x + r * 0.5 * math.cos(b), y + r * 0.5 * math.sin(b), h * rnd.uniform(0.7, 1)) for b in np.linspace(0.4, TAU + 0.4, 5)[:-1]]
        out.append(block(pts, 0.016, lambda c: plain(c, "#5f4630", 0.9)).on("dirt").set(name="clod", ghost=True, alone=True, dens=0.7))
    return out


def snapmine(textures=True):
    m = Model("snapmine", "humans")
    m.zoom = 1.0
    m.add(works(m), shells(m), legs(m), dirt(m))
    snapmine_moves.clips(m, [leg_at(i) for i in range(3)])
    m.info["stride"] = snapmine_moves.STRIDE
    m.info["dug"] = True
    m.build(textures)
    return m
