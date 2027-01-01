"""What the Sapper can beside his HD clips: the stimulant. The furnace gives him a dose when he beats his breast."""
import math

from mathutils import Matrix, Vector

import sapper as hd
from men import Man, turn
from model import ease, hang, settle

L_OUT, R_OUT = (0.2, 1, -0.75), (-1, -0.75, -0.1)
HIT = 0.30


def more(m):
    man = object.__new__(Man)
    man.m, man.j, man.k = m, {k: Vector(v) for k, v in hd.J.items()}, 1.12
    rest = man.rest

    def stim(p, t):
        s = t * 1.0
        wind = ease(s, (0, 0), (0.17, 1), (HIT, 0, "in"))                    # gathers
        blow = ease(s, (0.17, 0), (HIT, 1, "in"), (0.42, 0.75, "out"), (0.62, 0))     # the fist on the plate
        open_ = ease(s, (HIT, 0), (0.50, 1, "out"), (0.66, 0.85), (0.95, 0))  # and the dose goes through him
        up = ease(s, (0.02, 0), (0.24, 1), (0.66, 0.8), (0.93, 0))           # the cannon out of the way
        free = ease(s, (0.02, 0), (0.15, 1), (0.66, 1), (0.88, 0))           # the left hand leaves it
        j = settle(s, HIT, 1, 5, 7)
        shake = math.sin(s * 95) * 0.9 * ease(s, (HIT, 0), (0.38, 1), (0.66, 0))
        p.move("hips", -0.02 * wind, 0, -0.03 - 0.055 * wind - 0.035 * blow + 0.035 * open_ + 0.008 * j)
        p.turn("hips", y=5 * wind + 3 * blow, z=-10 - 8 * wind + 6 * open_)
        p.turn("chest", x=shake * 0.5, y=3 + 9 * wind + 7 * blow - 17 * open_ + 2 * j, z=6 - 14 * wind + 12 * blow)
        p.turn("head", x=shake, y=2 + 12 * wind + 6 * blow - 24 * open_ + 5 * j, z=4 * wind)
        p.move("gun", -0.03 * up, -0.06 * up, -0.04 + 0.10 * up).turn("gun", y=9 - 52 * up - 4 * j * up, z=6 - 42 * up)
        k = 1 + 0.13 * ease(s, (HIT - 0.02, 0), (0.36, 1, "out"), (0.60, 0.3), (0.85, 0)) + 0.03 * j
        p.size("pack", (k, k, 1 - 0.5 * (k - 1))).turn("pack", y=-5 * (k - 1) * 8)
        man.feet(p, {"L": (0.10, 0.23, 0, 0, 14), "R": (-0.11, -0.22, 0, 0, -26)})
        man.grip(p, "R", "gun", R_OUT)
        held = p.point("gun", rest("hand.L"))
        out, plate, flung = (p.point("chest", x) for x in ((0.50, 0.42, 1.04), (0.385, 0.06, 0.93), (0.22, 0.68, 0.98)))
        at = held.lerp(out, free).lerp(plate, blow).lerp(flung, open_ * free)
        R0 = p.world("gun")[0]
        p.reach("arm.L", "fore.L", "hand.L", at, Vector((0.1, 1, -0.5)))
        R1 = p.world("fore.L")[0]
        p.to("hand.L", R0.to_quaternion().slerp(R1.to_quaternion(), free).to_matrix())
        man.pads(p, 0.3)

    def after(poses, s):
        hang(poses, s, [("tab", rest("tab") + Vector((0.03, 0, -0.3)))], False, stiff=70, damp=7, weight=6, limit=55, floor=0.02)
        hang(poses, s, [(f"fauld.{q}", rest(f"fauld.{q}") + Vector((0, 0, -0.2))) for q in "LR"], False, stiff=260, damp=11, weight=3, limit=20)
    m.clip("stim_heavy", 1.0, stim, False, after, hit=HIT, upper="chest")
