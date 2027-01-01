"""The Mechanic's third death: blown apart, cap, wrench and bundle fly from him. The HD one's second is that of the burnt."""
import math

from mathutils import Matrix, Vector

import mechanic as hd
from men import Man, turn
from model import ease, frame, settle, tear


def more(m):
    man = object.__new__(Man)
    man.m, man.j, man.k = m, {k: Vector(v) for k, v in hd.J.items()}, 0.96
    torn = {}

    def burst(p, t):
        """Turned over in the air, he comes down on his face; his cap rolls away."""
        s = t * 1.5
        up = ease(s, (0, 0), (0.62, 1, "line"))
        air = math.sin(math.pi * min(s / 0.62, 1))
        over = ease(s, (0, 0), (0.62, 1))
        j = settle(s, 0.62, 1, 5, 9)
        z = man.rest("hips").z
        p.move("hips", -0.55 * up, 0.12 * up, 0.62 * air - (z - 0.17) * over + 0.03 * max(j, 0))
        p.turn("hips", x=20 * air, y=-286 * over + 3 * j, z=24 * over)
        p.turn("chest", x=8 * over, y=-24 * air - 3 * j, z=-10 * over)
        p.turn("head", y=18 * air - 24 * over, z=30 * over)
        for side, q in (("L", 1), ("R", -1)):
            flail = math.sin(s * 15 + q)
            p.turn(f"arm.{side}", x=q * (70 * air + 30 * over), y=-40 * air * flail - 70 * over)
            p.turn(f"fore.{side}", y=-30 * air - 20 * over)
            p.turn(f"thigh.{side}", x=q * 12 * over, y=-46 * air * (1 + 0.5 * flail) + 6 * over)
            p.turn(f"shin.{side}", y=70 * air + 12 * over * (q > 0))
            p.turn(f"foot.{side}", y=30 * over)
        for k in range(3):
            p.size(f"jaw{k}", 1)
        p.size("flame", 0.01)
        tear(p, s, torn, [("wrench", (1.4, -0.5, 4.0), (200, -640, 120), 0.05, turn(x=88, y=12, z=40)), ("sack", (-1.5, -0.7, 2.6), (160, -380, 60), 0.16, turn(y=-70, z=30)),
                          ("cap", (0.9, 1.3, 3.9), (420, 260, 300), 0.10, turn(x=168, y=8, z=50)), ("pad.R", (-0.2, -1.8, 2.9), (-380, 120, 100), 0.05, turn(x=-70, z=10))])
    walk = next(c for c in m.clips if c[0] == "walk")
    f = Vector(hd.norm((hd.J["hand.L"] - hd.J["fore.L"])[None])[0])

    def carry(p, t):
        """The run, slower in the shoulders: the claws hold what he brings against his chest."""
        walk[2](p, t)
        late = math.cos(2 * math.pi * (t - 0.09))
        bob = math.cos(4 * math.pi * (t - 0.28))
        p.turn("chest", y=-9, z=-9 * late)
        to = p.point("chest", Vector((0.255, 0.155, 0.665 + 0.012 * bob)))
        aim = Vector((0.62, -0.72, 0.10)).normalized()
        el = to - aim * (man.rest("hand.L") - man.rest("fore.L")).length
        p.reach("arm.L", "fore.L", "hand.L", to, el - p.world("arm.L")[1] + Vector((-0.2, 0.25, -0.1)))
        p.to("fore.L", frame(to - p.world("fore.L")[1], Vector((0, 0, 1))) @ frame(f, Vector((0, 0, 1))).transposed())
        for k in range(3):
            a = math.radians(90 + 120 * k)
            s_ = Vector((0, 0, 1)).cross(f).normalized()
            out = f.cross(s_) * math.sin(a) - s_ * math.cos(a)
            p.r[f"jaw{k}"] = Matrix.Rotation(math.radians(-(26 + 2 * bob)), 3, out.cross(f))
        p.size("flame", 0.01)
    m.clip("carry", walk[1], carry, True, walk[4])
    clips = []
    for c in m.clips:
        clips.append((("death3", *c[1:]) if c[0] == "death2" else c))
    m.clips = clips
    after = next(c[4] for c in clips if c[0] == "death")
    m.clip("death2", 1.5, burst, False, after)
