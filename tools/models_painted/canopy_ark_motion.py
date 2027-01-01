"""How the Canopy Ark moves: as a whale does, slow, from the head to the flukes, and the wood on its back comes after. It opens its
mouth and sings to call the others home; its trees spread for the canopy; for the time warp one stroke of its tail does not want to end."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, tear, wave

SIDES = ((1, "L"), (-1, "R"))


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    T = [f"tree{i}" for i in range(5)]
    low = rest["body"].z

    def trail(loop, wind=(0, 0, 0), heavy=2.0, trees=True):
        def after(poses, seconds):
            hang(poses, seconds, [(f"root{i}", rest[f"rootb{i}"]) for i in range(4)], loop, stiff=40, damp=4, weight=heavy, wind=wind, limit=60)
            hang(poses, seconds, [(f"rootb{i}", rest[f"rootb{i}"] + Vector((-0.06, 0, -0.35))) for i in range(4)], loop, stiff=26, damp=3.2, weight=heavy, wind=wind, limit=60)
            if trees:
                hang(poses, seconds, [(n, rest[n] + Vector((0, 0, 0.6))) for n in T], loop, stiff=130, damp=5, weight=0, wind=(wind[0] * 0.5, 0, 0), limit=14)
        return after

    def swim(p, t, big=1.0, turns=1, sway=0.0):
        """One wave from the brow to the flukes; + y is nose down."""
        w = lambda lag: math.sin(2 * math.pi * (turns * t - lag))
        p.move("body", 0, 0, 0.07 * big * w(0.10))
        p.turn("body", y=3.2 * big * w(0.28))
        p.turn("head", y=-3.0 * big * w(0.16), z=sway)
        p.turn("tail0", y=5.5 * big * w(0.34), z=-sway * 0.5)
        p.turn("tail1", y=8.5 * big * w(0.44), z=-sway * 0.5)
        p.turn("tail2", y=12.0 * big * w(0.54))
        for q, s in SIDES:
            p.turn(f"fluke.{s}", y=16 * big * w(0.64), x=-q * 9 * big * w(0.64))

    def row(p, a, b, sweep=0.0, twist=0.0):
        for q, s in SIDES:
            p.turn(f"fin.{s}", x=q * a, z=q * sweep, y=twist)
            p.turn(f"finb.{s}", x=q * b)
            p.turn(f"fin2.{s}", x=q * a * 0.6, z=q * sweep * 0.5)

    def lamps(p, f):
        for i in range(3):
            for j, (_, s) in enumerate(SIDES):
                p.size(f"lamp{i}.{s}", f(i * 2 + j))

    def idle(p, t):
        w = 2 * math.pi
        yawn = ease(t, (0.56, 0), (0.64, 1), (0.72, 1), (0.80, 0))
        swim(p, t, 0.75, 2, 7 * wave(t, 1))
        p.move("body", 0.05 * wave(t, 1, 0.1), 0.06 * wave(t, 1, 0.35), 0)
        row(p, 7 * wave(t, 2, -0.2), 9 * wave(t, 2, -0.34), 4 * wave(t, 2, 0.1), -4 * wave(t, 2, -0.05))
        p.turn("jaw", y=1 + 1.5 * wave(t, 2) + 27 * yawn)
        lamps(p, lambda i: 1 + 0.16 * math.sin(w * (3 * t + i / 6)))
        for i, n in enumerate(T):
            p.size(n, 1 + 0.018 * wave(t, 2, i * 0.13))

    def walk(p, t):
        swim(p, t, 1.35, 1)
        w = lambda lag: math.sin(2 * math.pi * (t - lag))
        row(p, 15 * w(0.05), 17 * w(0.20), 10 + 9 * w(0.30), -11 * w(0.28))
        p.turn("jaw", y=1)

    HIT = 0.26

    def attack(p, t):
        """The lit knots go off one after the other, from the head backward; it leans into it like a ship."""
        s = t * 1.5
        pull = ease(s, (0, 0), (0.16, 1), (HIT, 0.2))
        gun = ease(s, (HIT - 0.02, 0), (HIT + 0.06, 1, "out"), (1.3, 0))
        swim(p, s / 1.5, 0.35, 1)
        p.move("body", -0.14 * gun - 0.05 * pull, 0, 0.05 * pull)
        p.turn("body", y=-4 * pull + 5 * gun * 0.6 + 1.5 * settle(s, HIT, 1, 3, 4))
        p.turn("head", y=-7 * pull + 5 * gun)
        p.turn("jaw", y=2 + 10 * gun)
        row(p, 14 * pull - 12 * gun, 10 * pull - 14 * gun, -6 * pull)

        def lamp(i):
            a = HIT + 0.045 * (i - 2)
            return max(0.4, 1 + 0.8 * ease(s, (0.0, 0), (a - 0.02, 1)) * (s < a) + 1.6 * ease(s, (a, 1), (a + 0.35, 0)) * (s >= a) - 0.35 * ease(s, (a + 0.2, 0), (a + 0.4, 1), (1.45, 0)))
        lamps(p, lamp)
        for i in range(3):
            for j, (q, x) in enumerate(SIDES):
                a = HIT + 0.045 * (i * 2 + j - 2)
                k = ease(s, (a - 0.01, 0), (a + 0.04, 1, "out"), (a + 0.4, 0))
                p.move(f"knot{i}.{x}", 0, -q * 0.05 * k, 0)
                p.size(f"knot{i}.{x}", 1 + 0.25 * k)

    def canopy(p, t):
        """It draws itself together, and the whole wood goes up and out at once."""
        s = t * 2.6
        pull = ease(s, (0, 0), (0.20, 1, "out"), (0.30, 0.2), (0.45, 0))
        go = ease(s, (0.22, 0), (0.46, 1.10, "out"), (0.70, 0.97), (0.90, 1), (1.70, 1), (2.5, 0))
        swim(p, t, 0.5, 1)
        p.move("body", 0, 0, -0.10 * pull + 0.14 * go)
        p.turn("body", y=-3 * go)
        p.turn("head", y=6 * pull - 9 * go)
        p.turn("jaw", y=12 * go)
        row(p, -16 * pull + 22 * go, -10 * pull + 16 * go, -8 * go)
        for i, n in enumerate(T):
            a = 1 - 0.13 * pull + (0.52 + 0.06 * (i % 2)) * go + 0.03 * go * math.sin(s * 9 + i * 1.7)
            p.size(n, (a, a, 1 - 0.15 * pull + 0.20 * go))
            d = rest[n] - Vector((-0.05, 0, 0))
            p.move(n, 0.30 * d.x * go, 0.75 * d.y * go, 0.12 * go)
        lamps(p, lambda i: 1 + 0.7 * go * (0.6 + 0.4 * math.sin(s * 8 + i)))

    def timewarp(p, t):
        """A stroke of the tail that begins like any other and then grows slow as honey."""
        s = t * 2.6
        lift = ease(s, (0, 0), (0.20, 1, "out"))
        slow = ease(s, (0.20, 0), (0.34, 0.45, "out"), (2.1, 1.0))
        back = ease(s, (2.0, 0), (2.6, 1))
        k = (lift * (1 - slow) - slow * 1.0) * (1 - back)
        p.move("body", 0, 0, 0.10 * k)
        p.turn("body", y=-9 * k, x=5 * slow * (1 - back))
        p.turn("head", y=7 * k, z=6 * slow * (1 - back))
        p.turn("jaw", y=8 * slow * (1 - back))
        p.turn("tail0", y=13 * k)
        p.turn("tail1", y=20 * k)
        p.turn("tail2", y=28 * k)
        for q, x in SIDES:
            p.turn(f"fluke.{x}", y=34 * k, x=-q * 14 * k)
        row(p, 24 * k, 24 * k, 8 * slow * (1 - back))
        lamps(p, lambda i: 1 + 0.9 * ease(s, (0.20, 0), (0.30, 1), (2.2, 0.2), (2.6, 0)) * (0.5 + 0.5 * math.cos(3.0 * math.sqrt(max(s, 0)) * 3 - i)))

    def recall(p, t):
        """The song: head up, mouth wide, and the light comes out of the throat in three long calls."""
        s = t * 2.8
        up = ease(s, (0, 0), (0.28, 1, "out"), (2.1, 1), (2.75, 0))
        call = max(ease(s, (0.10 + 0.72 * i, 0), (0.28 + 0.72 * i, 1, "out"), (0.52 + 0.72 * i, 0.8), (0.76 + 0.72 * i, 0.15 if i < 2 else 0)) if s > 0.10 + 0.72 * i else 0 for i in range(3))
        swim(p, t, 0.4, 1)
        p.move("body", 0, 0, 0.12 * up + 0.03 * call)
        p.turn("body", y=-13 * up)
        p.turn("head", y=-15 * up - 4 * call + 0.8 * math.sin(s * 60) * call)
        p.turn("jaw", y=8 * up + 30 * call)
        p.turn("tail0", y=-8 * up)
        p.turn("tail1", y=-10 * up)
        p.turn("tail2", y=-12 * up)
        row(p, -10 * up - 10 * call, -8 * up - 10 * call, 16 * up)
        lamps(p, lambda i: 1 + 0.9 * call)
        for i, n in enumerate(T):
            p.size(n, 1 + 0.05 * call)

    def grow(p, t):
        """A log in the air; it stretches, the flukes unroll, and the wood comes up on it tree by tree."""
        k = ease(t, (0.04, 0), (0.45, 1))
        p.size("body", 0.52 + 0.48 * k)
        p.move("body", 0, 0, 0.05 * wave(t, 2))
        b = 1 - ease(t, (0.15, 0), (0.55, 1))
        p.turn("body", z=-50 * (1 - ease(t, (0, 0), (0.8, 1))))
        p.turn("head", y=26 * b - 8 * ease(t, (0.72, 0), (0.82, 1), (0.95, 0)))
        p.turn("jaw", y=2 + 30 * ease(t, (0.74, 0), (0.82, 1), (0.94, 0)))
        f = ease(t, (0.48, 0), (0.66, 1))
        w = lambda lag: math.sin(2 * math.pi * (2 * t - lag)) * f
        p.turn("tail0", y=30 * b + 5 * w(0.3))
        p.turn("tail1", y=34 * b + 8 * w(0.4))
        p.turn("tail2", y=38 * b + 10 * w(0.5))
        for q, s in SIDES:
            a = ease(t, (0.34, 1), (0.60, -0.08), (0.70, 0))
            p.turn(f"fluke.{s}", x=q * 80 * a, y=8 * w(0.6))
            g = ease(t, (0.42, 1), (0.66, -0.10), (0.76, 0))
            p.turn(f"fin.{s}", x=-q * 74 * g, z=q * 34 * g)
            p.turn(f"finb.{s}", x=-q * 60 * g)
            p.turn(f"fin2.{s}", x=-q * 60 * g)
        for i, n in enumerate(T):
            a = 0.34 + 0.085 * i
            g = ease(t, (a, 0), (a + 0.16, 1.12), (a + 0.24, 1))
            p.size(n, max(0.03, g))
        for i in range(4):
            p.size(f"root{i}", max(0.05, ease(t, (0.5 + 0.05 * i, 0), (0.8 + 0.05 * i, 1))))
        lamps(p, lambda i: max(0.02, ease(t, (0.62 + 0.035 * i, 0), (0.68 + 0.035 * i, 1.7), (0.78 + 0.035 * i, 1))))

    DOWN = 2.0

    def fall(p, s, z, start=0.25):
        k = ease(s, (start, 0), (DOWN, 1, "in"))
        p.move("body", 0, 0, -(low - z) * k)
        return k

    def wither(p, t):
        """A last stroke; the lights go out from tail to head; it comes down like a whale that strands, and rolls a little."""
        s = t * 4.0
        k = fall(p, s, 0.58)
        land = ease(s, (DOWN - 0.05, 0), (DOWN + 0.20, 1, "out"))
        jolt = settle(s, DOWN, 1, 2.2, 3.5)
        roll = ease(s, (DOWN + 0.10, 0), (DOWN + 1.1, 1))
        air = 1 - land
        p.turn("body", y=(-9 * ease(s, (0, 0), (0.6, 1)) + 13 * k) * air + 1.5 * jolt, x=6 * k * air + 15 * roll, z=12 * k)
        p.turn("head", y=(-10 * ease(s, (0, 0), (0.5, 1), (1.5, 0))) * air + 5 * land, z=-6 * roll)
        p.turn("jaw", y=22 * ease(s, (0.1, 0), (0.5, 1), (1.4, 0.3), (DOWN, 0.2), (DOWN + 0.1, 0.7), (DOWN + 1.0, 0.25)))
        w = lambda lag: math.sin(2 * math.pi * (s * 0.55 - lag)) * ease(s, (0, 1), (1.6, 0.2), (DOWN, 0))
        for n, a, d in (("tail0", 8, 6), ("tail1", 12, 7), ("tail2", 16, 9)):
            p.turn(n, y=a * w(0.3) - 8 * k * air + d * land - 2 * jolt)
        flap = ease(s, (DOWN + 0.9, 0), (DOWN + 1.1, 1), (DOWN + 1.4, 0))
        for q, x in SIDES:
            p.turn(f"fluke.{x}", y=12 * w(0.6) - 14 * flap, x=-q * 16 * land)
        row(p, 26 * k * air - 6 * land + 6 * jolt, 24 * k * air - 10 * land, 18 * roll)
        lamps(p, lambda i: max(0.02, 1 - ease(s, (0.3 + 0.16 * (5 - i), 0), (0.45 + 0.16 * (5 - i), 1))))
        for i, n in enumerate(T):
            p.size(n, (1 - 0.10 * roll, 1 - 0.10 * roll, 1 - 0.30 * ease(s, (1.6 + 0.2 * i, 0), (3.0 + 0.2 * i, 1))))
            p.turn(n, x=3 * jolt + 8 * roll, y=3 * jolt)

    torn = {}

    def shatter(p, t):
        """Its wood is blown off its back, and it goes down nose first."""
        s = t * 3.2
        boom = ease(s, (0, 0), (0.08, 1, "out"))
        k = fall(p, s, 0.62, 0.15)
        land = ease(s, (DOWN - 0.05, 0), (DOWN + 0.15, 1, "out"))
        jolt = settle(s, DOWN, 1, 2.6, 4)
        p.turn("body", y=-16 * boom * (1 - k) + 24 * k * (1 - land) + 3 * land + 2 * jolt, x=-26 * k, z=-20 * k)
        p.turn("head", y=-12 * boom * (1 - k) + 8 * land)
        p.turn("jaw", y=34 * boom * (1 - 0.6 * land))
        for n, a in (("tail0", -12), ("tail1", -16), ("tail2", -20)):
            p.turn(n, y=a * boom * (1 - land) + 5 * land - 2 * jolt)
        row(p, 30 * boom * (1 - land), 26 * boom * (1 - land), 12 * land)
        lamps(p, lambda i: max(0.01, (1 + 1.6 * boom) * (1 - ease(s, (0.10 + 0.05 * i, 0), (0.22 + 0.05 * i, 1)))))
        tear(p, s, torn, [("tree0", (-0.8, 1.6, 5.2), (160, -260, 60), 0.30, turn(x=150)), ("tree1", (2.4, 1.3, 4.2), (200, 240, 90), 0.22, turn(x=60, y=40)), ("tree2", (-2.8, -1.1, 4.6), (-220, -160, 120), 0.24, turn(x=-80)),
                          ("tree3", (1.6, -2.3, 3.8), (-260, 120, 60), 0.18, turn(x=-110, z=40)), ("tree4", (-1.9, 2.3, 3.9), (240, -90, 90), 0.18, turn(x=100, z=-30)), ("fin.L", (0.6, 2.9, 2.8), (200, 60, 220), 0.05, turn(z=30)), ("fin2.R", (-2.0, -2.0, 3.0), (-240, 90, -200), 0.05, turn(z=-40))])

    def burn(p, t):
        """The wood on its back burns; it rolls to put it out, and cannot."""
        s = t * 3.6
        fire = ease(s, (0, 0), (0.15, 1), (1.9, 0.9), (2.4, 0))
        late = ease(s, (0.3, 0), (2.4, 1))
        k = fall(p, s, 0.56, 0.5)
        land = ease(s, (DOWN - 0.05, 0), (DOWN + 0.20, 1, "out"))
        jolt = settle(s, DOWN, 1, 2.4, 4)
        p.turn("body", x=(34 * math.sin(s * 3.1) * (1 - land)) * min(s, 1) - 10 * land, y=9 * math.cos(s * 3.1) * (1 - land) * min(s, 1) + 2 * jolt, z=40 * ease(s, (0, 0), (DOWN, 1)))
        p.turn("head", y=-18 * fire * (1 - k) + 5 * land, z=10 * math.sin(s * 4) * (1 - land))
        p.turn("jaw", y=30 * fire * (1 - 0.5 * land) + 4)
        w = lambda lag: math.sin(2 * math.pi * (s * 0.9 - lag)) * (1 - land)
        for n, a in (("tail0", 10), ("tail1", 15), ("tail2", 20)):
            p.turn(n, y=a * w(0.3) + 7 * land)
        for q, x in SIDES:
            p.turn(f"fluke.{x}", y=20 * w(0.6), x=-q * 14 * land)
            p.size(f"fluke.{x}", 1 - 0.35 * late)
            p.size(f"fin.{x}", 1 - 0.30 * late)
        row(p, 24 * w(0.1), 20 * w(0.25), 12 * land)
        lamps(p, lambda i: max(0.01, 1 - late))
        for i, n in enumerate(T):
            p.size(n, max(0.10, 1 - 0.85 * ease(s, (0.5 + 0.2 * i, 0), (1.9 + 0.2 * i, 1))) * (1 + 0.05 * math.sin(s * 23 + i * 2) * fire))

    m.info["air"] = True
    m.info["down"] = DOWN
    m.info["look"] = {"head": 0.35}
    m.clip("idle", 8.0, idle, True, trail(True))
    m.clip("walk", 2.6, walk, True, trail(True, (-5, 0, 0)))
    m.clip("attack", 1.5, attack, False, trail(False), hit=HIT)
    m.clip("canopy", 2.6, canopy, False, trail(False, trees=False), hit=0.40, upper="body")
    m.clip("timewarp", 2.6, timewarp, False, trail(False), hit=0.28, upper="body")
    m.clip("recall", 2.8, recall, False, trail(False), hit=0.28, upper="body")
    m.clip("grow", 4.5, grow, False)
    m.clip("death", 4.0, wither, False, trail(False, trees=False), fades=[0.3, 2.3])
    m.clip("death2", 3.2, shatter, False, trail(False, trees=False))
    m.clip("death3", 3.6, burn, False, trail(False, trees=False))
