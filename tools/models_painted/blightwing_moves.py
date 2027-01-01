"""How the Blightwing moves: a hawk moth stands in the air on a blur and weighs nothing; only the belly has weight, and it knows how to
use that."""
import math

from mathutils import Vector

from beasts_gait import turn
from model import ease, hang, settle, tear, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def trail(loop, belly=True):
        def after(poses, seconds):
            if belly:
                hang(poses, seconds, [("belly", rest["belly2"]), ("belly2", rest["tip"])], loop, stiff=150, damp=9, weight=1, limit=20)
            for s, d in (("L", 1), ("R", -1)):
                hang(poses, seconds, [(f"feel.{s}", rest[f"feel.{s}"] + Vector((0.3, 0.17 * d, 0.03)))], loop, stiff=300, damp=11, weight=0, limit=24)
                hang(poses, seconds, [(f"foot{i}.{s}", rest[f"foot{i}.{s}"] + Vector(((0.07, 0, -0.1)[i], 0, -0.14))) for i in range(3)], loop, stiff=110, damp=8, weight=1, limit=34)
        return after

    def beat(p, t, beats, wide=36.0, up=6.0, sweep=12.0, k=1.0):
        for s, d in (("L", 1), ("R", -1)):
            a, b, c = (math.sin(2 * math.pi * t * beats - q) for q in (0, 0.9, -math.pi / 2))
            e = math.sin(2 * math.pi * t * beats - 0.5)
            p.turn(f"wing.{s}", x=d * (up + wide * a) * k, y=16 * c * k, z=-d * sweep * c * k)
            p.turn(f"wing2.{s}", x=d * wide * 0.55 * (b - 0.2 * a) * k, y=10 * c * k)
            p.turn(f"hind.{s}", x=d * (up * 0.5 + wide * 0.8 * e) * k, y=12 * c * k)
            p.turn(f"hind2.{s}", x=d * wide * 0.5 * (math.sin(2 * math.pi * t * beats - 1.4) - 0.2 * e) * k)

    def sacs(p, k):
        p.size("belly", (1, k, k))
        p.size("belly2", (1, k, k))

    def idle(p, t):
        s = t * 4.2
        look = ease(s, (0.5, 0), (0.7, 22), (1.5, 22), (1.65, -18), (2.3, -18), (2.5, 0))
        lick = ease(s, (2.8, 0), (3.1, 1), (3.5, 1), (3.8, 0))
        p.move("body", 0.02 * wave(t, 1, 0.3), 0.05 * wave(t, 1), 0.03 * wave(t, 2))
        p.turn("body", y=-6 + 2.5 * wave(t, 2, 0.2), x=6 * wave(t, 1, 0.1))
        p.turn("head", z=look, x=look * 0.3, y=4 + 8 * lick)
        p.turn("belly", y=5 + 4 * wave(t, 2, -0.1))
        p.turn("belly2", y=5 * wave(t, 2, -0.25))
        p.turn("tongue", y=-50 * lick)
        sacs(p, 1 + 0.03 * wave(t, 4))
        beat(p, t, 46)

    def walk(p, t):
        p.move("body", 0, 0.02 * wave(t, 1), 0.03 * wave(t, 2))
        p.turn("body", y=15 + 2 * wave(t, 2, 0.2), x=7 * wave(t, 1))
        p.turn("head", y=-11)
        p.turn("belly", y=-6 + 3 * wave(t, 2, -0.1))
        for i in range(3):
            for q in "LR":
                p.turn(f"leg{i}.{q}", y=34)
        beat(p, t, 13, 42, 4, 16)

    def under(p, k, aim=0.0):
        """The belly swings forward between the legs, until its end looks where the head looks."""
        p.turn("belly", y=-74 * k)
        p.turn("belly2", y=(-62 + aim) * k)
        for i in range(3):
            for s, d in (("L", 1), ("R", -1)):
                p.turn(f"leg{i}.{s}", x=d * 34 * max(0, k), z=d * (10, 0, -10)[i] * k)

    def attack(p, t):
        s = t * 1.1
        k = ease(s, (0, 0), (0.15, 1.05, "in"), (0.34, 1), (0.95, 0))
        load = ease(s, (0, 0), (0.13, 1), (0.17, 0, "in"))
        jet = ease(s, (0.13, 0), (0.17, 1, "in"), (0.28, 0.5), (0.5, 0))
        p.move("body", -0.11 * jet, 0, 0.10 * k + 0.03 * jet)
        p.turn("body", y=-26 * k - 8 * jet)
        p.turn("head", y=24 * k)
        under(p, k, 14 * jet)
        sacs(p, 1 + 0.14 * load - 0.16 * jet)
        beat(p, t, 13, 40, 10)

    def caustic(p, t):
        """Stays like that, and squeezes."""
        q = wave(t, 4)
        p.move("body", -0.07 - 0.015 * q, 0.03 * wave(t, 1), 0.12 + 0.01 * q)
        p.turn("body", y=-30 - 2 * q, x=4 * wave(t, 1, 0.2))
        p.turn("head", y=26)
        under(p, 1.0, 10 + 4 * q)
        sacs(p, 0.95 + 0.085 * q)
        beat(p, t, 18, 44, 12)

    def born(p, t):
        """Wet wings: they hang like rags, fill from the root, snap open, and then it is gone from the ground."""
        s = t * 2.0
        fill = ease(s, (0.25, 0), (0.95, 1))
        off = ease(s, (1.0, 0), (1.35, 1, "out"))
        p.move("body", 0, 0, -0.38 * (1 - off) + 0.05 * ease(s, (1.3, 0), (1.45, 1), (1.9, 0)))
        p.turn("body", y=-14 * math.sin(math.pi * min(max((s - 0.95) / 0.5, 0), 1)), x=5 * math.sin(s * 10) * (1 - off))
        p.turn("head", y=16 * (1 - fill), z=12 * math.sin(s * 6) * (1 - off))
        g = 0.38 + 0.62 * fill
        for q, d in (("L", 1), ("R", -1)):
            p.size(f"wing.{q}", g)
            p.size(f"hind.{q}", 0.30 + 0.70 * ease(s, (0.45, 0), (1.05, 1)))
            p.turn(f"wing.{q}", x=-d * 26 * (1 - fill), z=-d * 30 * (1 - fill))
            p.turn(f"wing2.{q}", x=-d * 30 * (1 - fill))
            p.turn(f"hind.{q}", x=-d * 20 * (1 - fill))
        pump = (1 - off) * math.sin(s * 20) * fill
        sacs(p, 0.70 + 0.30 * fill - 0.05 * pump)
        p.turn("belly", y=7 * pump)
        beat(p, t, 26, 40, 8, 12, ease(s, (0.85, 0), (1.05, 1)))

    DOWN = 1.0

    def drop(p, s, tilt):
        fall = ease(s, (0.10, 0), (DOWN, 1, "in"))
        lie = ease(s, (DOWN - 0.05, 0), (DOWN + 0.28, 1, "out"))
        thud = settle(s, DOWN, 1, 4, 5)
        p.move("root", 0, 0, -0.34 * fall - 0.28 * lie + 0.02 * thud)
        p.turn("body", x=tilt * lie)
        return fall, lie, thud

    def limp(p, lie, thud, a=1.0, b=1.0):
        for s, d, j in (("L", 1, a), ("R", -1, b)):
            p.turn(f"wing.{s}", x=-d * (16 * lie * j + 9 * thud), z=-d * 16 * lie * j)
            p.turn(f"wing2.{s}", x=-d * (6 * lie - 10 * thud))
            p.turn(f"hind.{s}", x=-d * (10 * lie + 6 * thud))
            p.turn(f"feel.{s}", y=26 * lie)
            for i in range(3):
                p.turn(f"leg{i}.{s}", x=d * 46 * lie)
                p.turn(f"foot{i}.{s}", x=-d * 60 * lie)

    def death(p, t):
        """One wing stops. It corkscrews round the other, the sacs go out, and the skull is what one still sees."""
        s = t * 1.8
        fall, lie, thud = drop(p, s, 8)
        up = (1 - lie) * min(1, s * 8)
        beat(p, min(t, 0.55), 14, 40, 6, 12, 1 - lie)
        limp(p, lie, thud, 0.6, 1.4)
        p.turn("wing.R", x=40 * up)
        p.turn("wing2.R", x=34 * up)
        p.turn("root", z=-400 * ease(s, (0, 0), (DOWN, 1)))
        p.turn("body", x=38 * math.sin(math.pi * min(s / DOWN, 1)), y=18 * up)
        p.turn("belly", y=-34 * up + 6 * lie, z=16 * lie)
        p.turn("belly2", y=-30 * up, z=22 * lie)
        sacs(p, 1 - 0.30 * ease(s, (0.1, 0), (1.5, 1)))
        p.turn("head", y=-14 * up + 18 * lie, z=12 * lie)

    torn = {}

    def death2(p, t):
        """Blown apart, from behind: what it carried goes off."""
        s = t * 1.7
        fall, lie, thud = drop(p, s, 170)
        pop = ease(s, (0, 1), (0.05, 1.45, "out"), (0.09, 0.12, "in"), (1.7, 0.12))
        p.size("belly", (min(pop, 1.0), pop, pop))
        p.turn("body", y=400 * ease(s, (0.05, 0), (DOWN, 1)) - 40 * ease(s, (0.05, 0), (DOWN, 1)))
        p.turn("head", y=-20 * lie)
        limp(p, lie, thud)
        tear(p, s, torn, [("wing.L", (-0.5, 1.8, 2.6), (160, 240, 340), 0.05, turn(x=4, z=50)), ("wing.R", (0.6, -1.9, 2.2), (-220, 160, -260), 0.05, turn(x=-4, z=-30)), ("hind.L", (-1.6, 0.9, 3.0), (300, 200, -200), 0.05, turn(x=6, z=120))])

    def death3(p, t):
        """Burnt: into the light, as moths do, round and round it, and then there is only the body."""
        s = t * 2.0
        mad = ease(s, (0, 0), (0.06, 1), (0.80, 1), (1.0, 0))
        fall, lie, thud = drop(p, s, -16)
        beat(p, min(t, 0.55), 24, 52, 8, 14, 1 - lie)
        limp(p, lie, thud)
        g = ease(s, (0.20, 1), (1.0, 0.45), (2.0, 0.45))
        for q in "LR":
            p.size(f"wing.{q}", g)
            p.size(f"hind.{q}", 0.5 + 0.5 * g)
        r = 0.42 * math.sin(math.pi * min(s / DOWN, 1))
        p.move("root", r * math.cos(s * 9), r * math.sin(s * 9), 0.30 * math.sin(math.pi * min(s / 0.8, 1)))
        p.turn("root", z=500 * ease(s, (0, 0), (DOWN, 1)))
        p.turn("body", x=22 * math.sin(s * 19) * mad - 26 * mad, y=12 * math.sin(s * 15) * mad)
        p.turn("belly", y=24 * math.sin(s * 21) * mad)
        p.turn("belly2", y=30 * math.sin(s * 21 - 0.8) * mad)
        sacs(p, ease(s, (0, 1), (0.6, 1.2), (1.0, 0.8), (1.6, 0.6)))

    m.info["air"] = True
    m.info["down"] = DOWN
    m.info["look"] = {"head": 0.55}
    m.clip("idle", 4.2, idle, True, trail(True))
    m.clip("walk", 1.0, walk, True, trail(True))
    m.clip("attack", 1.1, attack, False, trail(False, False), hit=0.17)
    m.clip("caustic", 1.4, caustic, True, trail(True, False))
    m.clip("born", 2.0, born, False, trail(False, False))
    m.clip("death", 1.8, death, False)
    m.clip("death2", 1.7, death2, False)
    m.clip("death3", 2.0, death3, False)
