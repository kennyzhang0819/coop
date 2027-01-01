"""How the Gazer moves: the body sways under its bag like a boat at anchor; the eye does not sway. It is never still, and blinks seldom."""
import math

from mathutils import Vector

from beasts_gait import turn
from model import ease, hang, settle, tear, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def trail(loop):
        def after(poses, seconds):
            hang(poses, seconds, [("bag", rest["bag2"]), ("bag2", rest["bag2"] + Vector((-0.3, 0, -0.05)))], loop, stiff=70, damp=7, weight=0, limit=24)
            hang(poses, seconds, [("trunk", rest["trunk2"]), ("trunk2", rest["tip"])], loop, stiff=80, damp=6, weight=2, limit=45)
            for s, d in (("L", 1), ("R", -1)):
                hang(poses, seconds, [(f"foot{i}.{s}", rest[f"foot{i}.{s}"] + Vector((-0.08, 0, -0.28))) for i in range(3)], loop, stiff=90, damp=7, weight=2, limit=40)
        return after

    def buzz(p, t, seconds, beats, wide=32, up=10):
        """So many beats in the clip: whole ones, or a loop would jump."""
        for s, d in (("L", 1), ("R", -1)):
            a = math.sin(2 * math.pi * t * beats)
            b = math.sin(2 * math.pi * t * beats - 0.9)
            c = math.cos(2 * math.pi * t * beats)
            p.turn(f"wing.{s}", x=d * (up + wide * a), y=16 * c)
            p.turn(f"wing2.{s}", x=d * wide * 0.5 * (b - a * 0.2), y=8 * c)

    def lids(p, k, squint=0.0):
        """k: 0 wide open, 1 shut. Under 0 it stares."""
        p.turn("lid", y=46 * k + 14 * squint)
        p.turn("lid2", y=-40 * k - 10 * squint)

    def look(p, z=0.0, y=0.0):
        p.turn("eye", y=y)
        p.turn("eye", z=z)

    def basket(p, k, one=None):
        """The ribs let go: k how far."""
        for i in range(4):
            for s, d in (("L", 1), ("R", -1)):
                j = k if one is None else k * max(0.0, 1 - abs(i - one))
                p.turn(f"rib{i}.{s}", x=d * 52 * j, z=-d * 6 * (i - 1.5) * j)

    def breathe(p, k):
        p.size("bag", (1 + 0.02 * k, 1 + 0.045 * k, 1 + 0.045 * k))

    def idle(p, t):
        s = t * 6.0
        b = wave(t, 2)
        x = ease(s, (0, 0), (0.5, 0), (0.62, 30), (1.5, 30), (1.6, 8), (2.0, 8), (2.1, -34), (3.2, -34), (3.32, 0), (4.4, 0), (4.5, 16), (4.9, 16), (5.0, 0), (6, 0))
        y = ease(s, (0, 0), (0.5, 0), (0.62, 8), (1.5, 8), (1.6, -6), (2.0, -6), (2.1, 10), (3.2, 10), (3.32, 0), (6, 0))
        blink = ease(s, (3.5, 0), (3.60, 1), (3.66, 1), (3.82, 0)) + ease(s, (3.95, 0), (4.03, 1), (4.08, 1), (4.2, 0))
        p.move("body", 0.02 * wave(t, 1, 0.2), 0.03 * wave(t, 1), 0.05 * b)
        p.turn("body", y=2.5 * wave(t, 2, 0.2), x=3 * wave(t, 1, 0.1), z=x * 0.18)
        look(p, x - x * 0.18, y)
        lids(p, blink, 0.25 * (abs(x) > 20) * 1.0)
        breathe(p, wave(t, 2, 0.35))
        basket(p, 0.05 + 0.04 * wave(t, 2, 0.5))
        buzz(p, t, 6.0, 60)

    def walk(p, t):
        p.move("body", 0, 0.02 * wave(t, 1), 0.045 * wave(t, 2))
        p.turn("body", y=12 + 2 * wave(t, 2, 0.2), x=4 * wave(t, 1))
        look(p, 6 * wave(t, 1, 0.3), -9)
        lids(p, 0, 0.5)
        breathe(p, 0.6 * wave(t, 2, 0.3))
        for i in range(3):
            for q in "LR":
                p.turn(f"leg{i}.{q}", y=24)
        buzz(p, t, 1.6, 18, 38, 8)

    def attack(p, t):
        """A stare that hurts."""
        s = t * 0.8
        k = ease(s, (0, 0), (0.18, 1, "out"), (0.24, -0.45, "in"), (0.5, -0.3), (0.8, 0))
        p.move("body", -0.06 * k, 0, 0)
        lids(p, max(0.75 * k, -0.25 * (k < 0)))
        p.size("eye", 1 + 0.05 * max(0, -k))
        buzz(p, t, 0.8, 9)

    def gum(p, t):
        """Draws gum out of the bag, wave by wave, and the trunk lets fly."""
        s = t * 1.2
        load = ease(s, (0, 0), (0.34, 1), (0.40, 0, "in"))
        out = ease(s, (0.34, 0), (0.41, 1, "in"), (0.55, 0.7), (1.1, 0))
        jar = settle(s, 0.41, 1, 4, 5)
        p.move("body", 0.05 * load - 0.16 * out, 0, 0.04 * load + 0.03 * jar)
        p.turn("body", y=-9 * load + 13 * out + 3 * jar)
        p.size("bag", (1 - 0.05 * load, 1 + 0.13 * load - 0.12 * out, 1 + 0.13 * load - 0.12 * out))
        p.size("bag2", (1, 1 + 0.10 * load - 0.16 * out, 1 + 0.10 * load - 0.16 * out))
        p.turn("trunk", y=34 * load - 62 * out)
        p.turn("trunk2", y=30 * load - 52 * out)
        g = ease(s, (0.12, 1), (0.34, 1.65), (0.42, 0.85), (0.7, 1))
        p.size("trunk2", (1, g, g))
        lids(p, 0.55 * load - 0.2 * out, load)
        look(p, 0, 12 * out)
        buzz(p, t, 1.2, 14, 36 + 8 * out)

    def impostor(p, t):
        """It shuts its eye, thinks hard of somebody, and lets him drop out of its bag."""
        s = t * 1.4
        shut = ease(s, (0, 0), (0.16, 1), (0.62, 1), (0.72, -0.35), (1.1, -0.2), (1.4, 0))
        squeeze = ease(s, (0.10, 0), (0.50, 1), (0.62, -0.4, "in"), (1.0, 0))
        shake = math.sin(s * 62) * ease(s, (0.15, 0), (0.5, 1), (0.6, 0))
        p.move("body", 0, 0, -0.07 * squeeze + 0.07 * ease(s, (0.55, 0), (0.75, 1), (1.3, 0)))
        p.turn("body", y=-14 * squeeze, x=2 * shake)
        p.turn("bag", y=-24 * max(0, squeeze))
        p.turn("bag2", y=-42 * max(0, squeeze))
        p.size("bag", (1 + 0.06 * squeeze, 1 - 0.10 * squeeze, 1 - 0.10 * squeeze))
        p.size("bag2", (1, 1 + 0.34 * max(0, squeeze) + 0.02 * shake, 1 + 0.34 * max(0, squeeze)))
        lids(p, shut)
        basket(p, 0.35 * ease(s, (0.5, 0), (0.64, 1), (1.3, 0)))
        buzz(p, t, 1.4, 17)

    def load(p, t):
        """Sinks a little, opens its ribs on both sides and closes them round whoever comes up."""
        s = t * 1.1
        o = ease(s, (0, 0), (0.22, 1, "out"), (0.50, 1), (0.66, -0.10, "in"), (0.8, 0.03), (0.95, 0))
        p.move("body", 0, 0, -0.26 * ease(s, (0, 0), (0.28, 1), (0.5, 1), (1.05, 0)) + 0.03 * settle(s, 0.66, 1, 4, 5))
        p.turn("body", y=7 * max(0, o))
        basket(p, o)
        look(p, 0, 30 * max(0, o))
        lids(p, 0, max(0, o))
        for i in range(3):
            for q, d in (("L", 1), ("R", -1)):
                p.turn(f"leg{i}.{q}", x=d * 26 * max(0, o))
        buzz(p, t, 1.1, 13, 40)

    def unload(p, t):
        """The other way: the ribs spring, a shake, out."""
        s = t * 1.1
        o = ease(s, (0, 0), (0.12, 1.15, "out"), (0.2, 1), (0.66, 1), (1.05, 0))
        sh = math.sin(s * 44) * ease(s, (0.12, 0), (0.2, 1), (0.5, 0))
        p.move("body", 0, 0, -0.20 * ease(s, (0, 0), (0.14, 1), (0.4, 1), (1.05, -0.0)) + 0.06 * ease(s, (0.4, 0), (0.6, 1), (1.05, 0)))
        p.turn("body", x=5 * sh, y=5 * o)
        basket(p, o)
        look(p, 0, 34 * ease(s, (0, 0), (0.15, 1), (0.7, 1), (1.0, 0)))
        buzz(p, t, 1.1, 13, 40)

    def born(p, t):
        """First there is a lid. It opens, sees everything at once, and shuts again."""
        s = t * 2.0
        up = ease(s, (0.1, 0), (1.1, 1))
        o = ease(s, (0, 1), (0.55, 1), (0.70, -0.25, "out"), (0.95, -0.25), (1.03, 1, "in"), (1.15, 1), (1.45, 0))
        dart = ease(s, (0.70, 0), (0.76, 32), (0.82, 32), (0.87, -36), (0.94, -36), (1.05, 0))
        p.move("body", 0, 0, -0.30 * (1 - up))
        p.turn("body", y=18 * (1 - up), x=5 * (1 - up) * math.sin(s * 9))
        for b in ("bag", "bag2"):
            g = 0.55 + 0.45 * ease(s, (0.05, 0), (0.5, 0.5), (0.6, 0.45), (1.1, 1.06), (1.3, 1))
            p.size(b, (1, g, g) if b == "bag" else (1, 1, 1))
        lids(p, o)
        look(p, dart, -6 * (o < 0))
        basket(p, -0.1 * (1 - up))
        buzz(p, t, 2.0, 24, 12 + 22 * up, 30 - 20 * up)

    DOWN = 1.10

    def drop(p, s, tilt):
        """To the ground at DOWN; the view brings the node down, here it comes to lie."""
        fall = ease(s, (0.12, 0), (DOWN, 1, "in"))
        lie = ease(s, (DOWN - 0.04, 0), (DOWN + 0.30, 1, "out"))
        thud = settle(s, DOWN, 1, 4, 5)
        p.move("root", 0, 0, -0.30 * fall - 0.10 * lie + 0.025 * thud)
        p.turn("body", x=tilt * lie, y=10 * lie)
        return fall, lie, thud

    def limp(p, lie, thud):
        for s, d in (("L", 1), ("R", -1)):
            p.turn(f"wing.{s}", x=-d * (26 * lie + 8 * thud), z=-d * 20 * lie)
            p.turn(f"wing2.{s}", x=-d * (16 * lie + 14 * thud))
            for i in range(3):
                p.turn(f"leg{i}.{s}", x=d * 44 * lie)
            for i in range(4):
                p.turn(f"rib{i}.{s}", x=d * (34 + 7 * i) * lie)

    def death(p, t):
        """The gas goes out of it; the eye turns up, and the lids come down by halves."""
        s = t * 1.9
        fall, lie, thud = drop(p, s, 16)
        buzz(p, min(t, 0.56), 1.9, 20, 34 * (1 - lie), 10)
        limp(p, lie, thud)
        p.turn("root", z=70 * fall)
        p.turn("body", x=18 * math.sin(s * 7) * (1 - lie))
        g = 1 - 0.45 * ease(s, (0.05, 0), (1.5, 1))
        p.size("bag", (1, 0.55 + 0.45 * g, g))
        look(p, 10 * math.sin(s * 9) * (1 - lie), -34 * ease(s, (0.1, 0), (0.6, 1)))
        lids(p, -0.2 * (1 - lie) + 0.66 * ease(s, (1.25, 0), (1.5, 0.5), (1.6, 0.5), (1.85, 1)))
        p.turn("trunk", y=-26 * lie)

    torn = {}

    def death2(p, t):
        """Blown apart: the bag bursts, the lids fly off, and the eye rolls a little way by itself."""
        s = t * 1.9
        fall, lie, thud = drop(p, s, -24)
        buzz(p, min(t, 0.5), 1.9, 18, 20 * (1 - lie), 30)
        limp(p, lie, thud)
        pop = ease(s, (0, 1), (0.06, 1.35, "out"), (0.10, 0.20, "in"), (1.9, 0.20))
        p.size("bag", (0.5 + 0.5 * min(1, pop), pop, pop))
        p.turn("body", y=-34 * math.sin(math.pi * min(s / DOWN, 1)), x=-30 * math.sin(math.pi * min(s / DOWN, 1)))
        tear(p, s, torn, [("lid", (1.3, 1.7, 2.6), (240, 300, 160), 0.88, turn(x=170, z=40)), ("lid2", (1.6, -1.6, 1.6), (-300, 200, -140), 0.88, turn(x=-20, z=-30)), ("rib0.L", (0.8, 2.2, 1.8), (300, 0, 160), 0.88, turn(x=80, z=10)), ("rib2.R", (-0.9, -2.3, 2.0), (-320, 60, -150), 0.88, turn(x=-80, z=20)),
                          ("rib3.L", (-1.9, 1.5, 2.2), (260, 120, 200), 0.88, turn(x=80, z=-40))])
        look(p, 0, 40 * lie)

    def death3(p, t):
        """Burnt: it screws its eye shut, the bag takes fire from within and carries it up once more before it drops it."""
        s = t * 2.0
        mad = ease(s, (0, 0), (0.07, 1), (0.65, 1), (0.9, 0))
        fall, lie, thud = drop(p, s, 10)
        buzz(p, min(t, 0.55), 2.0, 26, 44 * (1 - lie), 12)
        limp(p, lie, thud)
        p.turn("root", z=-260 * ease(s, (0, 0), (1.05, 1)))
        p.move("root", 0, 0, 0.35 * math.sin(math.pi * min(s / 0.75, 1)))
        p.turn("body", x=20 * math.sin(s * 15) * mad, y=14 * math.sin(s * 19) * mad)
        swell = ease(s, (0, 0), (0.45, 1), (0.85, -1.6), (1.5, -2.0))
        p.size("bag", (1 + 0.08 * swell, 1 + 0.18 * swell, 1 + 0.18 * swell))
        lids(p, 1 * ease(s, (0, 0), (0.08, 1), (1.6, 1), (1.9, 0.75)))
        p.turn("trunk", y=40 * math.sin(s * 17) * mad - 20 * lie)

    m.info["air"] = True
    m.info["down"] = DOWN
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", 1.6, walk, True, trail(True))
    m.clip("attack", 0.8, attack, False, trail(False), hit=0.24)
    m.clip("gum", 1.2, gum, False, trail(False), hit=0.40)
    m.clip("impostor", 1.4, impostor, False, trail(False), hit=0.60)
    m.clip("load", 1.1, load, False, trail(False), hit=0.5)
    m.clip("unload", 1.1, unload, False, trail(False), hit=0.14)
    m.clip("born", 2.0, born, False, trail(False))
    m.clip("death", 1.9, death, False)
    m.clip("death2", 1.9, death2, False)
    m.clip("death3", 2.0, death3, False)
