"""How the Sporeling moves: a waddle with the whole hat in it. Its shot is a squeeze, and the squeeze takes it off its feet."""
import math

from mathutils import Vector

from beasts_gait import turn
from model import ease, hang, settle, tear, wave

STRIDE = 0.42


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def feet(p, spots=None):
        for s, d in (("L", 1), ("R", -1)):
            x, z = (spots or {}).get(s, (0, 0))
            p.reach(f"hip.{s}", f"knee.{s}", f"foot.{s}", rest[f"foot.{s}"] + Vector((x, 0, z)), (1, 0.25 * d, 0))

    def trail(loop):
        def after(poses, seconds):
            hang(poses, seconds, [("tails", rest["tails"] + Vector((-0.24, 0, -0.08)))], loop, stiff=150, damp=8, weight=0, limit=30)
        return after

    def cap(p, squash=0.0, x=0.0, y=0.0, z=0.0):
        p.size("cap", (1 + 0.14 * squash, 1 + 0.14 * squash, 1 - 0.24 * squash))
        p.turn("cap", x=x, y=y - 13, z=z)      # worn on the back of the head, so that one sees who is under it

    def bag(p, k):
        """1 squeezed flat, below 0 full of breath."""
        p.size("bag", (1 + 0.10 * k, 1 - 0.42 * k, 1 - 0.20 * k))
        p.turn("arm.L", z=-16 * k)
        p.turn("hand.L", z=-20 * k)
        p.turn("arm.R", z=14 * k, x=5 * k)
        p.turn("hand.R", x=14 * k)

    def idle(p, t):
        """Shifts from foot to foot; the hat slides over its eyes and it shoves it back with a jerk."""
        s = t * 3.6
        b = wave(t, 3)
        slip = ease(s, (0.8, 0), (1.9, 1, "in"), (2.02, 1), (2.14, -0.5, "out"), (2.35, 0))
        jerk = ease(s, (1.98, 0), (2.10, 1), (2.30, 0))
        side = wave(t, 1)
        p.move("body", 0, 0.012 * side, 0.006 * b - 0.012 + 0.02 * jerk)
        p.turn("body", x=-3 * side, y=-8 * jerk + 3 * max(slip, 0), z=5 * wave(t, 1, 0.2))
        cap(p, 0.06 * b, 3 * side, 17 * slip, 4 * wave(t, 1, 0.3))
        bag(p, 0.10 * b)
        feet(p)

    def walk(p, t):
        st, spots = 0.5, {}
        for s, ph in (("L", 0.0), ("R", 0.5)):
            u = (t + ph) % 1.0
            if u < st:
                spots[s] = (STRIDE * st * (0.5 - u / st), 0)
            else:
                k = (u - st) / (1 - st)
                spots[s] = (STRIDE * st * (-0.5 + k * k * (3 - 2 * k)), 0.055 * math.sin(math.pi * k))
        side = math.sin(2 * math.pi * (t - 0.02))
        b = wave(t, 2, 0.1)
        p.move("body", 0, 0.020 * side, 0.010 * b - 0.018)
        p.turn("body", x=-8 * side, y=5, z=6 * math.cos(2 * math.pi * t))
        cap(p, 0.16 * wave(t, 2, 0.3), 7 * math.sin(2 * math.pi * (t - 0.14)), -3 + 3 * b)
        bag(p, 0.14 * wave(t, 2, 0.2))
        feet(p, spots)

    def attack(p, t):
        """Breath in, squeeze, and it is set back by it."""
        s = t * 1.0
        full = ease(s, (0, 0), (0.15, 1, "out"), (0.20, 0, "in"))
        squeeze = ease(s, (0.15, 0), (0.20, 1, "in"), (0.34, 0.85), (0.75, 0))
        jar = settle(s, 0.20, 1, 5, 7)
        p.move("body", 0.02 * full - 0.045 * squeeze, 0, 0.022 * full - 0.030 * squeeze)
        p.turn("body", y=6 * full - 13 * squeeze + 3 * jar, z=-5 * full + 6 * squeeze)
        bag(p, -0.45 * full + squeeze)
        cap(p, -0.25 * full + 0.5 * squeeze + 0.3 * jar, 3 * jar, 5 * full - 12 * squeeze)
        feet(p)

    def born(p, t):
        """A hat on the ground. It lifts; there is somebody in it."""
        s = t * 1.5
        up = ease(s, (0.25, 0), (0.45, 0.35), (0.62, 0.30), (0.90, 1, "out"))
        peep = ease(s, (0.40, 0), (0.5, 1), (0.58, -1), (0.68, 0))
        jar = settle(s, 0.90, 1, 5, 7)
        k = ease(s, (0, 0.72), (0.35, 1, "out"))
        p.size("cap", (k, k, k * (1 - 0.1 * jar)))
        p.turn("cap", z=40 * peep, y=-8 * abs(peep) - 13 * up, x=4 * jar)
        p.move("cap", 0, 0, -0.05 * (1 - up))
        w = 0.12 + 0.88 * up
        p.move("body", 0, 0, -0.165 * (1 - up) + 0.02 * jar)
        p.size("body", (1, 1, max(0.3, w)))
        p.size("bag", (max(0.05, ease(s, (0.85, 0.05), (1.3, 1, "out"))),) * 3)
        feet(p, {"L": (0, 0), "R": (0, 0)})

    def limp(p, k, tw=0.0, s=0.0):
        for q, d in (("L", 1), ("R", -1)):
            u = math.sin(s * 15 + d) * tw
            p.turn(f"hip.{q}", y=-44 * k + 10 * u, x=d * 14 * k)
            p.turn(f"knee.{q}", y=26 * k)
            p.turn(f"arm.{q}", x=d * 30 * k + 8 * u)

    def death(p, t):
        """It goes over on its back like something cut, and the hat comes down over the face."""
        s = t * 1.5
        k = ease(s, (0.06, 0), (0.46, 1, "in"))
        jar = settle(s, 0.46, 1, 5, 7)
        r = math.radians(-84 * k)
        p.turn("root", y=-84 * k + 4 * jar, x=9 * k)
        p.move("root", -0.10 * k, 0, 0.165 * k)
        cap(p, 0.25 * k + 0.3 * jar, 0, 24 * ease(s, (0.46, 0), (0.75, 1, "in")))
        limp(p, k, ease(s, (0.4, 0), (0.55, 1), (1.0, 0)), s)
        bag(p, 0.9 * ease(s, (0.6, 0), (1.4, 1)))

    torn = {}

    def death2(p, t):
        """Out of its hat."""
        s = t * 1.7
        k = ease(s, (0, 0), (0.40, 1, "line"), (1.7, 1))
        up = math.sin(math.pi * min(s / 0.40, 1))
        jar = settle(s, 0.40, 1, 5, 7)
        p.turn("root", y=-450 * k + 4 * jar, z=20 * k)
        p.move("root", -0.55 * k, 0.08 * k, 0.16 * k + 0.34 * up)
        limp(p, k, ease(s, (0.4, 0), (0.55, 1), (1.1, 0)), s)
        tear(p, s, torn, [("cap", (0.3, 1.3, 3.8), (260, -200, 180), 0.33, turn(x=104, z=35)), ("bag", (1.2, -1.2, 2.6), (160, 340, 90), 0.10, turn(x=40, z=-60))])

    def death3(p, t):
        """Burnt: it hops, smaller each time, until only the hat is there."""
        s = t * 1.8
        mad = ease(s, (0, 0), (0.08, 1), (0.95, 1), (1.15, 0))
        dry = ease(s, (0.2, 0), (1.3, 1))
        hop = abs(math.sin(s * 9)) * mad * (1 - 0.6 * dry)
        p.turn("root", z=200 * ease(s, (0, 0), (1.1, 1)))
        p.move("body", 0, 0, 0.11 * hop - 0.155 * dry)
        p.size("body", (1 - 0.1 * dry, 1 - 0.1 * dry, 1 - 0.62 * dry))
        p.turn("body", x=10 * math.sin(s * 16) * mad)
        p.size("cap", (1 - 0.28 * dry, 1 - 0.28 * dry, 1 + 0.2 * dry))
        p.turn("cap", x=10 * math.sin(s * 13) * mad + 9 * dry, y=-8 * mad)
        bag(p, 0.8 * dry + 0.4 * math.sin(s * 19) * mad)
        feet(p, {"L": (0.03 * math.sin(s * 18) * mad, 0.10 * hop), "R": (-0.03 * math.sin(s * 18) * mad, 0.10 * hop)})

    m.info["stride"] = STRIDE
    m.info["look"] = {"body": 0.6}
    m.clip("idle", 3.6, idle, True, after=trail(True))
    m.clip("walk", STRIDE / 1.31, walk, True, after=trail(True))
    m.clip("attack", 1.0, attack, False, hit=0.20, after=trail(False))
    m.clip("born", 1.5, born, False, after=trail(False))
    m.clip("death", 1.5, death, False)
    m.clip("death2", 1.7, death2, False)
    m.clip("death3", 1.8, death3, False)
