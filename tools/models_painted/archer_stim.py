"""The Archer's stimulant: one of his own arrows of light, out of the quiver and into his breast."""
import math

from mathutils import Matrix, Vector

import archer as A      # the HD one
from archer_moves import turn
from model import ease, frame, hang, settle

HIT = 0.40


def more(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    fore, grip = Vector(A.FORE), Vector(A.GRIP)
    R_ = Vector(A.FORE * (1, -1, 1)), Vector(A.GRIP * (1, -1, 1))

    def stim(p, t):
        s = t * 1.0
        back = ease(s, (0, 0), (0.15, 1, "out"), (0.19, 1), (0.31, 0))          # to the quiver
        high = ease(s, (0.17, 0), (0.30, 1, "out"), (0.33, 1), (HIT, 0, "in"))    # holds it up before him
        stab = ease(s, (0.31, 0), (HIT, 1, "in"), (0.50, 1), (0.66, 0))
        open_ = ease(s, (HIT + 0.04, 0), (0.62, 1, "out"), (0.72, 0.9), (1.0, 0))
        jolt = settle(s, HIT, 1, 5, 7)
        shake = math.sin(s * 100) * ease(s, (HIT, 0), (0.48, 1), (0.74, 0))
        home = ease(s, (0.70, 0), (1.0, 1)) + ease(s, (0, 1), (0.1, 0))
        p.move("hips", -0.015 * open_, 0, -0.018 - 0.05 * stab + 0.02 * open_ + 0.008 * jolt)
        p.turn("hips", y=4 * stab - 2 * open_, z=-7)
        p.turn("chest", x=-5 * back + 0.5 * shake, y=1.5 - 6 * back - 4 * high + 15 * stab * (1 - open_) - 15 * open_ + 3 * jolt, z=4 - 16 * back - 4 * high + 14 * stab * (1 - open_))
        p.turn("head", x=shake, y=2 + 4 * back + 16 * stab * (1 - open_) - 22 * open_ + 5 * jolt, z=2 + 8 * high)
        for side, (x, y, yaw) in {"L": (0.055, 0.155, 14), "R": (-0.065, -0.15, -22)}.items():
            p.reach(f"thigh.{side}", f"shin.{side}", f"foot.{side}", (x, y, rest[f"foot.{side}"].z), (1, 0.12 if side == "L" else -0.12, 0.1))
            p.to(f"foot.{side}", turn(z=yaw))
        # the bow arm goes out of the way, and wide open at the end
        at = p.point("chest", rest["hand.L"] + Vector((0.13 - 0.06 * open_, 0.05 * stab + 0.12 * open_, 0.10 + 0.13 * open_)))
        p.reach("arm.L", "fore.L", "hand.L", at, Vector((-0.6, 0.8, -0.2)))
        p.to("hand.L", frame(Vector((0.80, -0.10 + 0.7 * open_, -0.42 + 0.5 * open_)), Vector((0.25, 0.80, 0.42))) @ frame(fore, grip).transposed())
        idle = p.point("chest", rest["hand.R"] + Vector((0.005, 0.005, 0.02)))
        spots = [(home, idle), (back, p.point("chest", Vector((-0.17, -0.16, 1.03)))), (high, p.point("chest", Vector((0.40, -0.26, 0.98)))),
                 (stab * (1 - open_), p.point("chest", Vector((0.315, -0.03, 0.80)))), (open_, p.point("chest", Vector((0.06, -0.52, 0.88))))]
        sum_ = sum(max(w, 0) for w, _ in spots) or 1
        at = Vector()
        for w, x in spots:
            at += x * (max(w, 0) / sum_)
        p.reach("arm.R", "fore.R", "hand.R", at, Vector((-0.5, -0.9, -0.1 + 0.9 * back)))
        # the arrow lies in the fist, its head toward his heart
        heart = p.point("chest", Vector((0.10, 0.0, 0.79)))
        way = (heart - at).normalized().lerp(p.world("fore.R")[0] @ R_[0], back).normalized()
        sunk = ease(s, (HIT - 0.02, 0), (HIT + 0.05, 1))
        p.put("arrow", at - way * 0.16, frame(way, Vector((0, 1, 0.1))) @ frame(fore, grip).transposed())
        k = ease(s, (0.13, 0.001), (0.18, 1.4)) * (1 - 0.999 * sunk)
        p.size("arrow", max(k, 0.001))
        for side in "LR":
            p.r[f"pad.{side}"] = Matrix.Identity(3).to_quaternion().slerp(p.r[f"arm.{side}"].to_quaternion(), 0.35).to_matrix()

    def after(poses, seconds):
        cape = [("cape1", rest["cape2"]), ("cape2", rest["cape3"]), ("cape3", Vector((-0.4, 0, rest["cape3"].z - 0.2)))]
        hang(poses, seconds, cape, False, stiff=45, damp=6, weight=7, limit=75, floor=0.02)
        hang(poses, seconds, [("tab", rest["tab"] + Vector((0.02, 0, -0.24)))], False, stiff=70, damp=6, weight=6, limit=60, floor=0.02)
    m.clip("stim", 1.0, stim, False, after, hit=HIT, upper="chest")
