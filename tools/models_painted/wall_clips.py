"""What those who hold the fortress do beside their clips (docs/stand.md): `watch`, as one waits on a wall; `cheer`, when a great enemy falls;
`retreat`, when a ring is lost: running, and looking back. Laid over the clips they have."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def people(m, arm="R", gun=False):
    """arm: which one goes up. gun: the other one has something heavy to hold."""
    of = {c[0]: c for c in m.clips}
    idle, walk = of["idle"], of["walk"]

    def watch(p, t):
        """He leans on the wall and looks along it, far to one side, far to the other, and once behind him, whether anybody comes."""
        idle[2](p, 0.0)
        b = wave(t, 3)
        look = ease(t, (0, -42), (0.16, -48), (0.26, 30), (0.48, 46), (0.56, 8), (0.74, 4), (0.80, -42), (1, -42))
        lean = 9 + 3 * ease(t, (0.16, 0), (0.28, 1), (0.50, 1), (0.60, 0))
        p.turn("chest", y=lean + 1.2 * b, z=look * 0.22)
        p.turn("head", y=-lean * 0.5 + 2 * b, z=look * 0.85)

    def cheer(p, t):
        """1.8 s: two leaps, an arm thrown up with each."""
        s = t * 1.8
        idle[2](p, 0.0)
        up = ease(s, (0, 0), (0.20, 1, "out"), (0.72, 0.55), (0.96, 1, "out"), (1.35, 0.85), (1.8, 0))
        pump = math.sin(min(s / 1.5, 1) * math.pi * 6) * up
        jump = max(0.0, math.sin(math.pi * min(max((s - 0.14) / 0.42, 0), 1))) * 0.24 + max(0.0, math.sin(math.pi * min(max((s - 0.88) / 0.40, 0), 1))) * 0.19
        crouch = ease(s, (0, 0), (0.10, 1), (0.18, 0), (0.56, 0), (0.64, 0.8), (0.76, 0.3), (0.84, 0.9), (0.92, 0), (1.28, 0), (1.36, 0.8), (1.6, 0))
        # the whole man: root has no weight of its own but carries him
        p.move("root", 0, 0, jump)
        p.move("hips", 0, 0, -0.07 * crouch * (1 - min(jump * 5, 1)))
        p.turn("chest", y=-13 * up + 4 * crouch, z=(-8 if arm == "R" else 8) * up)
        p.turn("head", y=-20 * up + 3 * pump)
        q = -1 if arm == "R" else 1
        p.turn(f"arm.{arm}", y=(-168 - 10 * pump) * up, x=q * -14 * up)
        p.turn(f"fore.{arm}", y=(18 - 16 * pump) * up)
        if not gun:
            other = "L" if arm == "R" else "R"
            p.turn(f"arm.{other}", y=-40 * up, x=-q * 26 * up)

    def retreat(p, t):
        """The run, four strides of it, bent low; twice he looks over his shoulder."""
        walk[2](p, (t * 4) % 1.0)
        back = ease(t, (0.08, 0), (0.20, 1), (0.42, 1), (0.52, 0))
        other = ease(t, (0.62, 0), (0.70, 1), (0.82, 1), (0.92, 0))
        p.turn("chest", y=9, z=38 * back - 26 * other)
        p.turn("head", y=-6, z=78 * back - 64 * other)
    m.clip("watch", 9.0, watch, True, idle[4])
    m.clip("cheer", 1.8, cheer, False, None)
    m.clip("retreat", walk[1] * 4, retreat, True, walk[4])


def howitzer(m):
    of = {c[0]: c for c in m.clips}
    idle = of["idle"]

    def cheer(p, t):
        """The crew lets it bow to the sky twice."""
        s = t * 1.8
        idle[2](p, 0.0)
        up = ease(s, (0, 0), (0.25, 1, "out"), (0.60, 0.25), (0.90, 1, "out"), (1.25, 0.9), (1.8, 0))
        p.turn("gun", y=-34 * up).turn("turret", z=14 * math.sin(min(s / 1.6, 1) * math.pi * 4) * up)
        p.turn("hull", y=-2.5 * settle(s, 0.25, 1, 4, 7) if s > 0.25 else 0)
    m.clip("cheer", 1.8, cheer, False, None)


def ambulance(m):
    of = {c[0]: c for c in m.clips}
    idle = of["idle"]

    def cheer(p, t):
        """A hop in the air, its lamp swings."""
        s = t * 1.8
        idle[2](p, 0.0)
        hop = max(0.0, math.sin(math.pi * min(s / 0.8, 1))) * 0.30 + max(0.0, math.sin(math.pi * min(max((s - 0.8) / 0.7, 0), 1))) * 0.20
        p.move("ship", 0, 0, hop).turn("ship", x=9 * math.sin(s * 7) * ease(s, (0, 0), (0.3, 1), (1.3, 1), (1.8, 0)), z=18 * math.sin(s * 3.6) * ease(s, (0, 0), (0.4, 1), (1.3, 1), (1.8, 0)))
    m.clip("cheer", 1.8, cheer, False, idle[4])
