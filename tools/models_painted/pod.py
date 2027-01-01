"""The drop pod: four doors, a cone, and one stool on a spring. The arrow on it says where down is; whoever packed it has read that.
What they are proud of: the cone; what is mended: one door, with half a crate."""
import math

import pod_moves
from humans_men import *
from model import Model

DOOR = np.array([(0.335, 0.10), (0.435, 0.24), (0.460, 0.50), (0.445, 0.78), (0.370, 1.02), (0.235, 1.22)])
HINGE = (0.335, 0.11)


def pod(textures=True):
    m = Model("pod", "humans")
    m.bone("base", (0, 0, 0), "root")
    for i in range(4):
        a = math.pi / 2 * i
        m.bone(f"door{i}", (HINGE[0] * math.cos(a), HINGE[0] * math.sin(a), HINGE[1]), "base")
    m.bone("cap", (0, 0, 1.22), "base")
    m.bone("stool", (0, 0, 0.16), "base")
    m.bone("seat", (0, 0, 0.44), "stool")
    m.bone("tip", (0, 0, 1.0), "base")

    def door(u, v):
        t = v * (len(DOOR) - 1)
        r = np.interp(t, range(len(DOOR)), DOOR[:, 0])
        z = np.interp(t, range(len(DOOR)), DOOR[:, 1])
        a = (u - 0.5) * 2 * math.radians(43.0)
        return np.stack([r * np.cos(a), r * np.sin(a), z], -1)

    def skin(i):
        def s(c):
            t = math.pi / 2 * i
            x, y, z = c.P[:, 0] * math.cos(t) + c.P[:, 1] * math.sin(t), c.P[:, 1] * math.cos(t) - c.P[:, 0] * math.sin(t), c.P[:, 2]
            a = np.degrees(np.arctan2(y, x))
            d = steel(IRON_PALE)(c)
            d = lay(d, steel(IRON_MID)(c), (z < 0.24).astype(np.float32))
            edge = (np.abs(a) > 38.5) | (z > 1.17) | (np.abs(z - 0.25) < 0.018) | (np.abs(z - 0.93) < 0.018)
            if i % 2 == 0:      # an arrow, as large as the door
                w = np.abs(y)
                arrow = (w < 0.062) & (z > 0.52) & (z < 0.86) | (w < (z - 0.30) * 0.85) & (z > 0.30) & (z <= 0.54)
                d = lay(d, steel(IRON_PALE, team=1.0)(c), arrow.astype(np.float32))
            else:
                band = np.sin((z + 0.9 * np.abs(y)) * 26) > 0.1
                d = lay(d, steel(IRON_PALE, team=1.0)(c), (band & (z > 0.32) & (z < 0.86)).astype(np.float32))
            d = lay(d, gold()(c), edge.astype(np.float32))
            slit = (np.abs(y) < 0.085) & (np.abs(z - 1.045) < 0.030)
            d = lay(d, light(*EMBER)(c), slit.astype(np.float32))
            inner = c.q[:, 2] < -0.5      # quilted, for the head
            quilt = np.abs(np.sin(a * 0.16 + z * 13)) * np.abs(np.sin(a * 0.16 - z * 13))
            d = lay(d, leather("#4a2c20")(c), inner.astype(np.float32))
            return lay(d, leather("#8f5f40")(c), (inner & (quilt > 0.10)).astype(np.float32))
        return s
    for i in range(4):
        sh = sheet(door, (8, 8), (70, 110), 0.045, skin(i)).set(name=f"door{i}", ghost=True, alone=True, dens=1.0)
        extra = [lathe([(-0.10, 0.0), (-0.10, 0.034), (0.10, 0.034), (0.10, 0.0)], 8, 30, gold(), 0.006).aim((0, 1, 0)).move(HINGE[0] + 0.02, 0, HINGE[1]).set(name=f"hinge{i}", ghost=True)]
        if i == 3:
            extra.append(bolted([(-0.15, -0.085), (0.13, -0.10), (0.15, 0.08), (-0.12, 0.10)], V(0.462, 0.0, 0.66), V(1, 0, 0.05), (0, 0.25, 1), size=0.72, turn=14, col="#8a5a38", thick=0.022).set(name="crate", ghost=True))
        for q in [sh, *extra]:
            m.add(q.rot("z", 90 * i).on(f"door{i}"))

    # what it stands on
    plate = lathe([(0.0, 0.0), (0.0, 0.30), (0.05, 0.37), (0.11, 0.33), (0.13, 0.29), (0.13, 0.0)], 16, 80, lambda c: lay(steel(IRON_MID)(c), gold()(c), (np.abs(c.q[:, 2] - 0.345) < 0.016).astype(np.float32)), 0.008, "z")
    m.add(plate.on("base").set(name="plate"))
    for i in range(4):
        a = math.pi / 4 + math.pi / 2 * i
        o, s = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        fin = block([tuple(o * r + s * w + V(0, 0, z)) for r, z, t in ((0.30, 0.03, 0.045), (0.30, 0.34, 0.030), (0.60, 0.0, 0.040), (0.63, 0.10, 0.030)) for w in (-t, t)], 0.014, lambda c: lay(steel(IRON)(c), gold()(c), (np.hypot(c.P[:, 0], c.P[:, 1]) > 0.565).astype(np.float32)))
        m.add(fin.on("base").set(name=f"fin{i}", ghost=True))

    # the stool
    coil = [(0.060 * math.cos(k * 1.05), 0.060 * math.sin(k * 1.05), 0.13 + 0.30 * k / 22) for k in range(23)]
    m.add(limb(coil, [0.013] * 23, (5, 44), (14, 190), steel("#a8a29a"), up=(0, 0, 1)).on("stool").set(name="coil", ghost=True))
    m.add(lathe([(0.41, 0.0), (0.41, 0.13), (0.45, 0.165), (0.50, 0.150), (0.515, 0.0)], 14, 64, lambda c: lay(leather("#8a8084", team=1.0)(c), gold()(c), (c.q[:, 0] < 0.435).astype(np.float32)), 0.010, "z").on("seat").set(name="seat", ghost=True))

    # the cone
    m.add(lathe([(1.19, 0.0), (1.19, 0.245), (1.25, 0.240), (1.38, 0.165), (1.48, 0.075), (1.52, 0.0)], 16, 84, lambda c: lay(lay(steel(IRON_PALE)(c), gold()(c), (c.q[:, 0] < 1.255).astype(np.float32)), gold()(c), (c.q[:, 0] > 1.44).astype(np.float32)), 0.006, "z").on("cap").set(name="cone", ghost=True))
    eye = [(0.0, 0.040 * math.cos(a), 1.545 + 0.040 * math.sin(a)) for a in np.linspace(0, math.tau, 11)]
    m.add(limb(eye, [0.012] * 11, (5, 10), (14, 50), steel(IRON), up=(1, 0, 0)).on("cap").set(name="eye"))
    pod_moves.clips(m)
    m.build(textures)
    return m
