"""Humans' machines on the ground: wheels, walkers, traps and guns."""
import math

from humans_units import FIRE, HOT, LILAC, VIOLET, block, plume, rod
from humans import CYAN, WHITE, gem, ring
from kit import *


def wheel(at, r, w, bone, spokes=4, tyre="mech_dark", hub="gold", light=None, studs=0):
    """A spoked wheel lying in the direction of travel; w is its breadth. The outer face is at +y."""
    x, y, z = at
    out = [lathe([(-w / 2, r * 0.72), (-w / 2, r * 0.92), (-w * 0.3, r), (w * 0.3, r), (w / 2, r * 0.92), (w / 2, r * 0.72), (w * 0.2, r * 0.66), (w * 0.2, 0)], 14, tyre, axis="y", smooth=40)]
    for i in range(spokes // 2):
        out.append(box(r * 1.44, w * 0.3, r * 0.17, "mech_pale", 0).move(0, w * 0.32, -r * 0.085).rot("y", 180 * i / (spokes // 2) + 45))
    out.append(lathe([(w * 0.2, r * 0.3), (w * 0.5, r * 0.28), (w * 0.62, r * 0.16), (w * 0.62, 0)], 8, hub, axis="y"))
    if light:
        out.append(lathe([(w * 0.2, r * 0.44), (w * 0.44, r * 0.42), (w * 0.44, 0)], 10, axis="y").glow(light))
    for i in range(studs):
        a = 2 * math.pi * i / studs
        out.append(box(r * 0.16, w * 0.9, r * 0.12, "mech", 0).move(0, 0, r * 0.95).rot("y", math.degrees(a)))
    return [p.move(x, y, z).on(bone) for p in out]


def hull_limb(a, b, ra, rb, r="mech", n=6):
    """A straight strut, thicker in the middle, with cut ends."""
    a, b = np.array(a, float), np.array(b, float)
    return tube([a, a + (b - a) * 0.12, a + (b - a) * 0.55, b], [ra * 0.75, ra * 1.1, (ra + rb) * 0.55, rb], n, r, smooth=30)


ramp("red", "#5a1220 #942230 #cc3a38 #ee6a52 #ffb89a")
