"""How the Locust moves: in jumps, always. Between two of them it is a spring that waits."""
import math

from mathutils import Vector

from beasts_gait import turn
from model import ease, hang, settle, tear, wave

STRIDE = 0.95


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def feet(p, x=0.0, z=(0, 0, 0), k=(0, 0, 0), who="ABC"):
        """x: how far they all stand ahead; z, k: height and reach ahead of each pair."""
        for i, n in enumerate("ABC"):
            if n not in who:
                continue
            for s, d in (("L", 1), ("R", -1)):
                at = rest[f"foot{n}.{s}"] + Vector((x + k[i], 0, z[i]))
                p.reach(f"hip{n}.{s}", f"knee{n}.{s}", f"foot{n}.{s}", at, ((0.2, 0.0, -0.9)[i], 0.45 * d, 1))

    def trail(loop):
        def after(poses, seconds):
            for s, d in (("L", 1), ("R", -1)):
                hang(poses, seconds, [(f"feel.{s}", rest[f"feel.{s}"] + Vector((0.24, 0.1 * d, 0.1)))], loop, stiff=260, damp=10, weight=0, limit=34)
            hang(poses, seconds, [("belly", rest["belly"] + Vector((-0.4, 0, -0.04)))], loop, stiff=240, damp=11, weight=0, limit=16)
        return after

    def jaws(p, a):
        for s, d in (("L", 1), ("R", -1)):
            p.turn(f"jaw.{s}", z=d * a)

    def sails(p, k, f=0.0):
        """Cases up and aside, the wings out under them, beating."""
        for s, d in (("L", 1), ("R", -1)):
            p.turn(f"case.{s}", z=-d * 44 * k, x=d * (30 + 8 * f) * k)
            p.turn(f"wing.{s}", z=-d * 66 * k, x=d * (4 + 38 * f) * k)

    def idle(p, t):
        s = t * 3.6
        look = ease(s, (0.4, 0), (0.48, 24), (1.2, 24), (1.28, -20), (1.9, -20), (1.98, 0))
        fidget = ease(s, (2.3, 0), (2.4, 1), (2.9, 1), (3.0, 0))
        p.move("body", 0, 0, -0.010 + 0.006 * wave(t, 3) - 0.02 * fidget)
        p.turn("body", y=-3 + 3 * fidget, x=2 * wave(t, 1))
        p.turn("head", z=look, y=3 * wave(t, 3, 0.2), x=look * 0.3)
        p.turn("belly", y=3 * wave(t, 3))
        jaws(p, 9 * max(0, wave(t, 6)))
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"feel.{q}", y=10 * wave(t, 2, 0.1 * d), z=8 * wave(t, 3, 0.2 * d))
            p.turn(f"case.{q}", x=d * 9 * fidget * abs(math.sin(s * 40)))
        feet(p, 0, (0, 0, 0.02 * fidget * (0.5 + 0.5 * math.sin(s * 40))))

    def walk(p, t):
        """Push, fly, land on the forelegs, gather. On the ground its feet stay where they are."""
        AIR = (0.16, 0.74)
        k = min(max((t - AIR[0]) / (AIR[1] - AIR[0]), 0), 1)
        h = math.sin(math.pi * k)
        gather = ease(t, (0, 0.7), (0.05, 1), (0.16, 0, "in"), (0.74, 0), (0.86, 0.9), (1, 0.7))
        p.move("body", 0, 0, 0.30 * h - 0.085 * gather)
        p.turn("body", y=-20 * math.cos(math.pi * k) * (0 < k < 1) - 6 * gather + 4)
        p.turn("head", y=14 * math.cos(math.pi * k) * (0 < k < 1))
        p.turn("belly", y=-10 * h)
        sails(p, 0.9 * ease(t, (0.14, 0), (0.24, 1), (0.62, 1), (0.76, 0)), math.sin(t * 2 * math.pi * 11))
        if t < AIR[0]:
            feet(p, -STRIDE * t + 0.10)
        elif t > AIR[1]:
            feet(p, -STRIDE * (t - 1) + 0.10)
        else:
            a = -STRIDE * AIR[0] + 0.10
            e = -STRIDE * (AIR[1] - 1) + 0.10
            x = ease(k, (0, a), (0.35, a - 0.12), (1, e))
            feet(p, 0, (0.24 * h + 0.06 * math.sin(math.pi * k), 0.26 * h, 0.16 * h), (x, x, x - 0.16 * math.sin(math.pi * min(k * 1.4, 1))))

    def attack(p, t):
        """A jerk of the head, and it has spat."""
        s = t * 0.43
        back = ease(s, (0, 0), (0.06, 1, "out"), (0.10, 0, "in"))
        out = ease(s, (0.06, 0), (0.10, 1, "in"), (0.18, 0.7), (0.42, 0))
        p.move("body", -0.03 * back + 0.045 * out, 0, -0.02 * back)
        p.turn("body", y=-7 * back + 5 * out)
        p.turn("head", y=-26 * back + 16 * out)
        p.turn("belly", y=8 * back - 8 * out)
        jaws(p, 40 * ease(s, (0.02, 0), (0.08, 1), (0.2, 0.8), (0.36, 0)))
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"case.{q}", x=d * 12 * out)
        feet(p)

    def born(p, t):
        """Shot out of the nest: it is a jump from the first moment."""
        s = t * 1.0
        k = min(s / 0.55, 1)
        h = math.sin(math.pi * k)
        land = settle(s, 0.55, 1, 5, 8)
        p.move("body", 0, 0, 0.55 * h - 0.05 * max(0, land))
        p.turn("body", y=-360 * ease(s, (0, 0), (0.5, 1)))
        sails(p, 0.9 * ease(s, (0.2, 0), (0.35, 1), (0.60, 1), (0.85, 0)), math.sin(s * 70))
        jaws(p, 30 * ease(s, (0.6, 0), (0.7, 1), (0.9, 0)))
        if k < 1:
            for n in "ABC":
                for q, d in (("L", 1), ("R", -1)):
                    p.turn(f"hip{n}.{q}", x=-d * 30 * h, y=20 * h * (n == "C"))
        else:
            feet(p)

    def curl(p, k, tw=0.0):
        for i, n in enumerate("ABC"):
            for s, d in (("L", 1), ("R", -1)):
                j = 1 + 0.2 * math.sin(i * 2 + d)
                p.turn(f"hip{n}.{s}", x=d * (34 * j + 10 * tw) * k, y=(0, 0, -14)[i] * k)
                p.turn(f"knee{n}.{s}", x=-d * (60 * j - 12 * tw) * k, y=(0, 0, 40)[i] * k)

    def death(p, t):
        """One last jump, a bad one: it comes down on its back and the long legs kick twice."""
        s = t * 1.5
        k = min(max((s - 0.05) / 0.42, 0), 1)
        h = math.sin(math.pi * k)
        over = ease(s, (0.05, 0), (0.47, 1))
        kick = ease(s, (0.6, 0), (0.64, 1), (0.74, 0)) + 0.6 * ease(s, (0.95, 0), (0.99, 1), (1.1, 0))
        a = 172 * over
        p.turn("root", x=a, z=30 * over)
        r = math.radians(a)
        p.move("root", 0, 0.30 * math.sin(r), 0.32 - 0.32 * math.cos(r) + 0.28 * h - 0.17 * over + 0.02 * settle(s, 0.47, 1, 5, 7))
        p.turn("head", y=-18 * over)
        p.turn("belly", y=20 * over)
        jaws(p, 30 * over)
        curl(p, over * (1 - 0.6 * kick), kick)
        for q in "LR":
            p.turn(f"hipC.{q}", y=34 * kick)
            p.turn(f"kneeC.{q}", y=-60 * kick)

    torn = {}

    def death2(p, t):
        """Blown apart: the legs go on without it."""
        s = t * 1.5
        up = math.sin(math.pi * min(s / 0.5, 1))
        d_ = ease(s, (0.1, 0), (0.50, 1, "in"))
        p.move("body", -0.25 * ease(s, (0, 0), (0.5, 1)), 0, 0.28 * up - 0.225 * d_)
        p.turn("body", y=-50 * up, x=40 * d_, z=50 * d_)
        p.turn("head", y=-20 * up + 20 * d_)
        p.turn("belly", z=-26 * d_)
        sails(p, 0.5 * d_, 0)
        jaws(p, 34)
        tear(p, s, torn, [("hipC.L", (-0.4, 1.6, 3.4), (200, 500, 140), 0.04, turn(x=80, z=30)), ("hipC.R", (0.8, -1.5, 3.0), (-240, 420, -160), 0.04, turn(x=-80, z=-50)), ("case.L", (-1.0, 0.7, 3.8), (400, 160, 300), 0.03, turn(x=40, z=70)), ("case.R", (-0.7, -1.3, 3.2), (-360, 120, -200), 0.03, turn(x=-40, z=10))])

    def death3(p, t):
        """Burnt: jumps on the spot like corn in a pan, lower each time."""
        s = t * 1.7
        out = [(0.0, 0.30, 0.34), (0.30, 0.58, 0.25), (0.58, 0.82, 0.16), (0.82, 1.00, 0.07)]
        h = 0.0
        for a, b, top in out:
            if a <= s < b:
                h = top * math.sin(math.pi * (s - a) / (b - a))
        mad = ease(s, (0, 0), (0.05, 1), (0.85, 1), (1.05, 0))
        down = ease(s, (0.95, 0), (1.25, 1, "in"))
        p.turn("root", z=230 * ease(s, (0, 0), (1.0, 1)))
        p.move("body", 0, 0, h - 0.225 * down)
        p.turn("body", x=26 * math.sin(s * 13) * mad + 18 * down, y=-24 * math.sin(s * 17) * mad)
        p.turn("head", z=26 * math.sin(s * 23) * mad, y=18 * down)
        sails(p, 0.9 * mad, math.sin(s * 80))
        for q in "LR":
            p.size(f"wing.{q}", ease(s, (0.1, 1), (0.8, 0.3)))
        jaws(p, 34 * mad)
        if s < 0.95:
            feet(p, 0, (h * 0.9, h * 0.9, h * 0.7))
        else:
            curl(p, 0.6 * down)

    m.info["stride"] = STRIDE
    m.info["look"] = {"head": 0.5}
    m.clip("idle", 3.6, idle, True, trail(True))
    m.clip("walk", 0.40, walk, True, trail(True))
    m.clip("attack", 0.43, attack, False, hit=0.10)
    m.clip("born", 1.0, born, False, trail(False))
    m.clip("death", 1.5, death, False, trail(False))
    m.clip("death2", 1.5, death2, False)
    m.clip("death3", 1.7, death3, False)
