"""How the Mothling moves: like something wound up. It cannot sit still, cannot fly, and has not been told."""
import math

from mathutils import Vector

from beasts_gait import turn
from model import ease, hang, settle, tear, wave

STRIDE = 0.78


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def feet(p, spots=None):
        for i in range(3):
            for s, d in (("L", 1), ("R", -1)):
                x, z = (spots or {}).get((i, s), (0, 0))
                p.reach(f"hip{i}.{s}", f"knee{i}.{s}", f"foot{i}.{s}", rest[f"foot{i}.{s}"] + Vector((x, 0, z)), (0.3 * (1 - i), 0.5 * d, 1))

    def trail(loop):
        def after(poses, seconds):
            for s, d in (("L", 1), ("R", -1)):
                hang(poses, seconds, [(f"feel.{s}", rest[f"feel.{s}"] + Vector((0.16, 0.12 * d, 0.1)))], loop, stiff=300, damp=10, weight=0, limit=34)
            hang(poses, seconds, [("belly", rest["belly"] + Vector((-0.3, 0, 0.02)))], loop, stiff=260, damp=10, weight=0, limit=22)
        return after

    def flap(p, a, up=0.0):
        for s, d in (("L", 1), ("R", -1)):
            p.turn(f"wing.{s}", x=d * (up + a), z=0)

    def jaws(p, a):
        for s, d in (("L", 1), ("R", -1)):
            p.turn(f"jaw.{s}", z=d * a)

    def idle(p, t):
        """Looks here, looks there, tries the wings, falls on its feet."""
        s = t * 2.8
        look = ease(s, (0.15, 0), (0.2, 26), (0.7, 26), (0.75, -24), (1.2, -24), (1.26, 0))
        tilt = ease(s, (0.2, 0), (0.26, 1), (0.7, 1), (0.76, -1), (1.2, -1), (1.26, 0))
        hop = ease(s, (1.55, 0), (1.72, 1, "out"), (2.02, 0, "in"))
        squat = ease(s, (1.35, 0), (1.5, 1), (1.56, 0)) + ease(s, (2.0, 0), (2.08, 0.8), (2.25, 0))
        buzz = ease(s, (1.3, 0), (1.45, 1), (2.0, 1), (2.15, 0))
        p.move("body", 0, 0, 0.005 * wave(t, 4) + 0.14 * hop - 0.045 * squat)
        p.turn("body", y=-10 * hop, x=3 * wave(t, 1))
        p.turn("head", z=look, x=14 * tilt, y=-6 * hop)
        flap(p, 52 * buzz * math.sin(s * 60), 8 * buzz - 6 + 4 * wave(t, 2))
        jaws(p, 10 * max(0, wave(t, 4)))
        feet(p, {(i, q): (0, 0.12 * hop) for i in range(3) for q in "LR"})

    def walk(p, t):
        """A gallop on six legs: hind, middle, fore, and a flap to every bound."""
        spots = {}
        st = 0.45
        for i, ph in ((2, 0.0), (1, 0.14), (0, 0.30)):
            for s, d in (("L", 0.0), ("R", 0.07)):
                u = (t - ph - d) % 1.0
                if u < st:
                    spots[(i, s)] = (STRIDE * st * (0.5 - u / st), 0)
                else:
                    k = (u - st) / (1 - st)
                    spots[(i, s)] = (STRIDE * st * (-0.5 + k * k * (3 - 2 * k)), 0.10 * math.sin(math.pi * k))
        h = wave(t, 1, -0.50)
        p.move("body", 0, 0, 0.040 + 0.045 * h)
        p.turn("body", y=-11 * wave(t, 1, -0.28))
        p.turn("head", y=9 * wave(t, 1, -0.24))
        p.turn("belly", y=-9 * wave(t, 1, -0.45))
        flap(p, 44 * wave(t, 2, -0.3), 4)
        jaws(p, 10 + 8 * wave(t, 1))
        feet(p, spots)

    def nip(p, s, side):
        jump = ease(s, (0, 0), (0.10, 1, "in"), (0.18, 0.9), (0.42, 0))
        back = ease(s, (0, 0), (0.05, 1, "out"), (0.09, 0))
        h = math.sin(math.pi * min(s / 0.20, 1))
        p.move("body", -0.03 * back + 0.13 * jump, side * 0.03 * jump, 0.07 * h)
        p.turn("body", y=-14 * back + 8 * jump, x=side * 12 * h)
        p.turn("head", y=-16 * back + 12 * jump, x=side * 22 * settle(s, 0.10, 1, 7, 9), z=side * 8 * jump)
        jaws(p, 44 * ease(s, (0, 0), (0.06, 1), (0.085, 1), (0.10, -0.1, "in"), (0.3, 0)))
        flap(p, 50 * math.sin(s * 60) * max(0, 1 - s / 0.35), 10 * h)
        feet(p, {(i, q): (0.10 * jump, 0.05 * h) for i in range(3) for q in "LR"})

    def attack(p, t):
        nip(p, t * 0.46, 1)

    def attack2(p, t):
        nip(p, t * 0.46, -1)

    def born(p, t):
        """Falls from the moth like a ball of wool; one bounce, and it has legs."""
        s = t * 0.9
        k1, k2 = min(s / 0.22, 1), min(max((s - 0.22) / 0.26, 0), 1)
        h = (1 - k1 ** 2) * 0.55 * (k1 < 1) + 0.16 * math.sin(math.pi * k2)
        open_ = ease(s, (0.20, 0), (0.42, 1))
        land = ease(s, (0.48, 0), (0.54, 1), (0.72, 0))
        p.move("body", 0, 0, h - 0.10 * (1 - open_) - 0.04 * land)
        p.turn("body", y=-360 * ease(s, (0, 0), (0.48, 1)))
        for i in range(3):
            for q, d in (("L", 1), ("R", -1)):
                p.turn(f"hip{i}.{q}", x=-d * 50 * (1 - open_))
                p.turn(f"knee{i}.{q}", x=-d * 70 * (1 - open_))
        flap(p, 50 * open_ * math.sin(s * 60) * max(0, 1 - s / 0.8), -50 * (1 - open_))
        p.turn("head", y=30 * (1 - open_))
        if s > 0.48:
            feet(p)

    def curl(p, k, tw=0.0):
        for i in range(3):
            for s, d in (("L", 1), ("R", -1)):
                j = 1 + 0.2 * math.sin(i * 2 + d)
                p.turn(f"hip{i}.{s}", x=d * (30 * j + 12 * tw) * k)
                p.turn(f"knee{i}.{s}", x=-d * (70 * j - 14 * tw) * k)

    def death(p, t):
        """On its back, six legs in the air; they go on running for a moment."""
        s = t * 1.3
        over = ease(s, (0.02, 0), (0.28, 1))
        h = math.sin(math.pi * over)
        run = ease(s, (0.28, 0), (0.34, 1), (0.9, 0))
        a = 176 * over
        r = math.radians(a)
        p.turn("root", x=a, z=-40 * over)
        p.move("root", 0, 0.225 * math.sin(r), 0.225 - 0.225 * math.cos(r) + 0.16 * h - 0.10 * over + 0.015 * settle(s, 0.28, 1, 5, 7))
        curl(p, over * (1 - 0.3 * run), math.sin(s * 40) * run)
        flap(p, 30 * math.sin(s * 50) * run, 20 * over)
        p.turn("head", y=-16 * over, z=12 * over)
        jaws(p, 24 * over)

    torn = {}

    def death2(p, t):
        """Nothing much is left: wool, and two flags."""
        s = t * 1.3
        d_ = ease(s, (0.05, 0), (0.45, 1, "in"))
        up = math.sin(math.pi * min(s / 0.45, 1))
        p.move("body", -0.35 * ease(s, (0, 0), (0.45, 1)), 0, 0.34 * up - 0.13 * d_)
        p.turn("body", y=-400 * ease(s, (0, 0), (0.45, 1)) + 40 * d_, x=150 * d_)
        curl(p, 0.8 * d_ + 0.2)
        p.turn("head", y=-20 * d_)
        tear(p, s, torn, [("wing.L", (0.3, 1.1, 2.9), (200, 240, 340), 0.03, turn(x=-10, z=50)), ("wing.R", (-0.5, -1.2, 3.2), (-220, 160, -260), 0.03, turn(x=10, z=-30)), ("belly", (-1.3, 0.2, 2.1), (60, -300, 90), 0.07, turn(z=70))])

    def death3(p, t):
        """Burnt: wool burns quickly."""
        s = t * 1.5
        mad = ease(s, (0, 0), (0.05, 1), (0.6, 1), (0.8, 0))
        down = ease(s, (0.70, 0), (0.95, 1, "in"))
        a = 500 * ease(s, (0, 0), (0.85, 1))
        r = 0.20 * mad
        p.turn("root", z=a)
        p.move("root", r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 0)
        h = abs(math.sin(s * 15)) * mad
        g = ease(s, (0.2, 1), (1.2, 0.72))
        p.size("body", g)
        p.move("body", 0, 0, 0.10 * h - 0.125 * down - 0.05 * (1 - g) * (1 - down))
        p.turn("body", x=14 * math.sin(s * 23) * mad + 14 * down)
        p.turn("head", z=26 * math.sin(s * 27) * mad, y=20 * down)
        flap(p, 60 * math.sin(s * 60) * mad, -24 * down)
        jaws(p, 30 * mad)
        curl(p, 0.35 * mad * abs(math.sin(s * 30)) + 0.75 * down)

    m.info["stride"] = STRIDE
    m.info["look"] = {"head": 0.55}
    m.clip("idle", 2.8, idle, True, trail(True))
    m.clip("walk", 0.26, walk, True, trail(True))
    m.clip("attack", 0.46, attack, False, trail(False), hit=0.10)
    m.clip("attack2", 0.46, attack2, False, trail(False), hit=0.10)
    m.clip("born", 0.9, born, False, trail(False))
    m.clip("death", 1.3, death, False, trail(False))
    m.clip("death2", 1.3, death2, False)
    m.clip("death3", 1.5, death3, False)
