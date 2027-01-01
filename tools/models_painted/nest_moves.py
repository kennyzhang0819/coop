"""How the Brood Nest moves: twelve legs in a wave, and above them nothing that spills. What is in the comb is never quite still."""
import math

from mathutils import Vector

from beasts_gait import turn
from model import ease, hang, settle, tear, wave

STRIDE, STANCE = 0.62, 0.62
FRONT, REAR = ("seg2", "seg1", "seg0"), ("seg4", "seg5", "seg6")


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def trail(loop):
        def after(poses, seconds):
            for s, d in (("L", 1), ("R", -1)):
                hang(poses, seconds, [(f"feel.{s}", rest[f"feel2.{s}"]), (f"feel2.{s}", rest[f"feel2.{s}"] + Vector((0.2, 0.14 * d, -0.13)))], loop, stiff=180, damp=9, weight=0, limit=32)
        return after

    def legs(p, fn):
        """fn(i, side) -> (ahead in degrees, lift in degrees)"""
        for i in range(6):
            for s, d in (("L", 1), ("R", -1)):
                a, up = fn(i, d)
                p.turn(f"leg{i}.{s}", z=d * -a, x=d * up)

    def jaws(p, a):
        for s, d in (("L", 1), ("R", -1)):
            p.turn(f"jaw.{s}", z=d * a)

    def brood(p, t, n=3, k=1.0):
        g = 1 + 0.030 * k * max(0, wave(t, n)) + 0.015 * k * wave(t, n * 2, 0.3)
        p.size("comb", (1, 1, g))

    def feel(p, t, n=2, k=1.0):
        for s, q in (("L", 0.0), ("R", 0.37)):
            p.turn(f"feel.{s}", y=12 * k * wave(t, n, q), z=14 * k * wave(t, n + 1, q))

    def idle(p, t):
        """Feels about; something turns over in the comb, and the shields ripple after it from front to rear."""
        s = t * 5.0
        b = wave(t, 2)
        p.move("body", 0, 0, 0.008 * b)
        p.turn("head", z=14 * wave(t, 1, 0.1), y=4 * b)
        brood(p, t)
        kick = ease(s, (2.2, 0), (2.28, 1), (2.42, -0.4), (2.55, 0)) + 0.7 * ease(s, (2.6, 0), (2.67, 1), (2.85, 0))
        p.turn("comb", x=5 * kick, y=-4 * kick)
        for i, n in enumerate(("seg0", "seg1", "seg2", "seg4", "seg5", "seg6")):
            r = math.exp(-((s - 2.7 - 0.13 * i) / 0.13) ** 2)
            p.turn(n, y=(5 if i < 3 else -5) * r + 0.8 * wave(t, 2, -0.08 * i))
        jaws(p, 8 * max(0, wave(t, 5)))
        feel(p, t)
        legs(p, lambda i, d: (0, 0))

    def walk(p, t):
        """The wave runs from the last pair to the first."""
        def leg(i, d):
            u = (t + i / 6 + (0.5 if d < 0 else 0)) % 1.0
            reach = math.degrees(math.asin(min(1, STRIDE * STANCE / 2 / 0.52)))
            if u < STANCE:
                return reach * (1 - 2 * u / STANCE), 0
            k = (u - STANCE) / (1 - STANCE)
            return reach * (-1 + 2 * (k * k * (3 - 2 * k))), 20 * math.sin(math.pi * k)
        legs(p, leg)
        p.move("body", 0, 0.010 * wave(t, 1), 0.012 + 0.008 * wave(t, 2))
        p.turn("body", x=1.5 * wave(t, 1, 0.1))
        for i, n in enumerate(FRONT):
            p.turn(n, z=2.2 * wave(t, 1, 0.08 * i), y=1.2 * wave(t, 2, 0.08 * i))
        for i, n in enumerate(REAR):
            p.turn(n, z=-2.2 * wave(t, 1, -0.08 * i), y=1.2 * wave(t, 2, -0.08 * i))
        p.turn("head", z=-4 * wave(t, 1, 0.3), y=3 * wave(t, 2, 0.3))
        p.turn("comb", x=-1.5 * wave(t, 1, 0.05), y=1.5 * wave(t, 2))
        brood(p, t, 2)
        feel(p, t, 1, 0.8)

    def attack(p, t):
        """Shoves with the brow."""
        s = t * 0.8
        k = ease(s, (0, 0), (0.16, -0.6, "out"), (0.24, 1, "in"), (0.75, 0))
        p.move("body", 0.10 * k, 0, 0)
        p.turn("seg0", y=-9 * max(0, -k) + 7 * max(0, k))
        p.turn("head", y=-8 * k)
        jaws(p, 30 * max(0, -k))
        legs(p, lambda i, d: (-10 * k, 0))

    def hatch(p, t):
        """Crouches, and everything opens from the middle: the fence leans out, the comb comes up, two are gone."""
        s = t * 1.6
        load = ease(s, (0, 0), (0.05, 1, "out"), (0.10, 0, "in"))
        open_ = ease(s, (0.04, 0), (0.12, 1, "out"), (0.75, 0.85), (1.35, 0))
        pop = ease(s, (0.05, 0), (0.12, 1, "out"), (0.30, -0.25), (0.45, 0.35), (0.62, 0))
        jar = settle(s, 0.12, 1, 5, 6)
        p.move("body", 0, 0, -0.05 * load + 0.06 * pop - 0.02 * open_)
        for i, n in enumerate(FRONT):
            p.turn(n, y=(5 + 2 * i) * open_ + 2 * jar)
        for i, n in enumerate(REAR):
            p.turn(n, y=-(5 + 2 * i) * open_ - 2 * jar)
        p.move("comb", 0, 0, 0.11 * open_ + 0.05 * pop)
        g = 1 + 0.10 * open_ + 0.06 * jar
        p.size("comb", (g, g, 1 + 0.45 * pop))
        p.turn("comb", x=4 * jar)
        p.turn("head", y=-16 * open_)
        jaws(p, 30 * open_)
        feel(p, t, 2, 1.2)
        legs(p, lambda i, d: (0, -5 * load + 4 * pop))

    def roll(p, k, comb=True):
        """Into a ball, as its kind does; 1 is shut."""
        for i, n in enumerate(FRONT):
            p.turn(n, y=(40, 46, 50)[i] * k)
        for i, n in enumerate(REAR):
            p.turn(n, y=-(40, 46, 50)[i] * k)
        p.turn("head", y=44 * k)
        for i in range(6):
            for s, d in (("L", 1), ("R", -1)):
                p.turn(f"leg{i}.{s}", x=-d * 62 * k)
        for s in "LR":
            p.turn(f"feel.{s}", y=70 * k)
            p.turn(f"feel2.{s}", y=50 * k)
        p.move("body", 0, 0, 0.16 * k)

    def born(p, t):
        """A ball lies there, and opens."""
        s = t * 2.0
        k = ease(s, (0, 1), (0.55, 1), (0.75, 0.80), (0.85, 0.86), (1.35, 0), (2, 0))
        roll(p, k)
        rock = math.sin(s * 8) * ease(s, (0, 1), (0.9, 0))
        p.turn("body", y=10 * rock)
        g = ease(s, (0, 0.55), (1.0, 0.55), (1.55, 1.06), (1.8, 1))
        p.size("comb", (g, g, g))
        sh = ease(s, (1.35, 0), (1.45, 1), (1.8, 0)) * math.sin(s * 36)
        p.turn("body", x=5 * sh)
        if k < 0.02:
            legs(p, lambda i, d: (0, 0))

    def death(p, t):
        """Rolls itself up round its young, rolls a little way, and comes undone."""
        s = t * 2.2
        k = ease(s, (0.05, 0), (0.45, 1, "in"), (1.35, 1), (1.75, 0.52), (1.85, 0.58), (2.0, 0.55))
        away = ease(s, (0.35, 0), (1.10, 1, "out"))
        side = ease(s, (1.30, 0), (1.70, 1, "in"))
        roll(p, k)
        p.move("root", -0.70 * away, 0, 0.10 * k * (1 - side) + 0.02 * settle(s, 1.7, 1, 5, 7))
        p.turn("body", y=-360 * away)
        p.turn("root", x=64 * side, z=26 * away)
        p.move("body", 0, 0, -0.06 * side)
        p.size("comb", (1, 1, 1 - 0.35 * side))

    torn = {}

    def death2(p, t):
        """Blown open: every shield goes its own way, and the comb looks at the sky."""
        s = t * 1.8
        up = math.sin(math.pi * min(s / 0.4, 1))
        flat = ease(s, (0.1, 0), (0.42, 1, "in"))
        thud = settle(s, 0.42, 1, 6, 7)
        p.move("body", 0, 0, 0.12 * up - 0.13 * flat + 0.01 * thud)
        p.turn("head", y=20 * flat, z=14 * flat)
        jaws(p, 30 * flat)
        for i in range(6):
            for q, d in (("L", 1), ("R", -1)):
                p.turn(f"leg{i}.{q}", x=d * (16 + 8 * math.sin(i * 2.1 + d)) * flat, z=d * 16 * math.sin(i * 1.7) * flat)
        p.size("comb", (1, 1, 1 - 0.4 * ease(s, (0.1, 0), (1.5, 1))))
        tear(p, s, torn, [("seg0", (2.3, 0.6, 2.6), (60, 260, 90), 0.14, turn(x=20, z=20)), ("seg6", (-2.4, -0.5, 2.9), (-80, -300, 120), 0.14, turn(x=160, z=-20)), ("comb", (0.1, 0.5, 2.4), (40, 30, 160), 0.30, turn(x=8, z=60))])

    def death3(p, t):
        """Burnt: shut tight, and the glow goes out between the shields."""
        s = t * 2.0
        mad = ease(s, (0, 0), (0.08, 1), (0.55, 1), (0.75, 0))
        k = ease(s, (0.55, 0), (0.95, 1, "in"), (1.55, 1), (2.0, 0.72))
        roll(p, k)
        p.move("body", 0, 0, 0.03 * abs(math.sin(s * 22)) * mad - 0.04 * k)
        p.turn("body", x=7 * math.sin(s * 19) * mad, z=14 * math.sin(s * 9) * mad)
        if k < 0.02:
            legs(p, lambda i, d: (26 * math.sin(s * 30 + i * 2 + d) * mad, 12 * max(0, math.sin(s * 30 + i * 2 + d + 1)) * mad))
        p.size("comb", (1, 1, ease(s, (0, 1), (0.5, 1.18), (1.2, 0.7), (1.8, 0.55))))
        jaws(p, 30 * mad)
        tip = ease(s, (1.30, 0), (1.6, 1, "in"))
        p.turn("root", x=-24 * tip)

    m.info["stride"] = STRIDE
    m.info["look"] = {"head": 0.45}
    m.clip("idle", 5.0, idle, True, trail(True))
    m.clip("walk", 0.55, walk, True, trail(True))
    m.clip("attack", 0.8, attack, False, trail(False), hit=0.24)
    m.clip("hatch", 1.6, hatch, False, trail(False), hit=0.10)
    m.clip("born", 2.0, born, False)
    m.clip("death", 2.2, death, False)
    m.clip("death2", 1.8, death2, False)
    m.clip("death3", 2.0, death3, False)
