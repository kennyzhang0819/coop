"""How the Safehouse lives: the guns go to and fro in the slits; now and then the ladle goes down, the rim goes up, and four look out."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m, flag):
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}

    def trailing(loop):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=2.6, weight=2.0, wind=(7, 1.0, 1.0), limit=70)
            hang(poses, s, [(b, rest[b] + Vector((0, 0, -0.45))) for b in ("ringL", "ringR")], loop, stiff=14, damp=1.8, weight=14, limit=60)
            hang(poses, s, [("towel", rest["towel"] + Vector((0, 0, -0.4)))], loop, stiff=12, damp=2.4, weight=10, wind=(0.5, -1.0, 0), limit=30)
        return after

    def guns(p, t, out=1.0):
        for i in range(4):
            a = math.radians((-148, -116, -64, -32)[i])
            u = ease((t + 0.27 * i) % 1.0, (0, 1), (0.10, 1), (0.14, 0, "out"), (0.30, 0), (0.38, 1), (1, 1))
            k = 0.10 * u * out - 0.26 * (1 - out) - 0.06
            p.turn(f"gun{i}", z=7 * wave(t, 2, 0.21 * i))
            p.move(f"gun{i}", math.cos(a) * k, math.sin(a) * k, 0)

    def lift(p, k):
        """The rim goes up in front, and with it the near end of the ladle."""
        p.turn("kettle", x=-9.5 * k)
        p.turn("ladle", y=15 * k)

    def idle(p, t):
        up = ease(t, (0.50, 0), (0.535, 0.35), (0.55, 0.28), (0.60, 1, "out"), (0.78, 1), (0.805, 0, "in"))
        j = settle((t - 0.805) * 9, 0, 1, 3.6, 4.5) if t > 0.805 else 0
        lift(p, up + 0.07 * max(j, 0))
        p.turn("kettle", y=0.5 * j)
        guns(p, t)
        p.turn("heads", z=9 * ease(t, (0.62, 0), (0.65, 1), (0.69, 1), (0.72, -1), (0.76, -1), (0.79, 0)))

    def death(p, t):
        """It is struck like a gong, jumps, comes down askew and sinks over its broken edge; the ladle flies."""
        s = t * 2.2
        jump = math.sin(math.pi * ease(s, (0.0, 0), (0.55, 1, "line"))) if s < 0.55 else 0
        p.move("kettle", 0, 0, 0.42 * jump)
        ring = settle(s, 0.0, 1, 9, 5)
        j = settle(s, 0.55, 1, 3.2, 3.5)
        over = ease(s, (0.55, 0), (1.35, 1))
        p.turn("kettle", x=-16 * jump + 5 * j, y=2 * ring + 17 * over * (1 if s > 0.55 else 0) + 4 * j)
        p.move("kettle", 0, 0, -0.13 * over)
        p.size("kettle", (1 + 0.02 * ring, 1 + 0.02 * ring, 1 - 0.03 * ring))
        guns(p, t, 1 - ease(s, (0.0, 0), (0.25, 1)))
        fly = ease(s, (0.02, 0), (0.95, 1))
        p.turn("ladle", y=-170 * fly, z=70 * fly)
        p.move("ladle", 0.10 * fly, -0.55 * fly, 0.9 * math.sin(math.pi * fly) - 0.20 * fly)
        p.move("heads", 0, 0.1 * fly, -0.25 * fly)

    m.clip("idle", 9.0, idle, True, trailing(True))
    m.clip("death", 2.2, death, False, trailing(False))
