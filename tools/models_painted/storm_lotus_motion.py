"""How the Storm Lotus moves: it swims. The great petals close and throw it on, open slowly and let it glide, and the roots follow
long after. To shoot it folds round its cloud, bolts climb the rods, and it bursts open."""
import math
import random

from mathutils import Matrix, Vector

from model import ease, hang, settle, tear, wave


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    O = [b for b in m.bones if b[0] == "o" and b[1:].isdigit()]
    I = [b for b in m.bones if b[0] == "i" and b[1:].isdigit()]
    T = [int(b[2:]) for b in m.bones if b.startswith("tb")]
    hinge = {k: Vector(v) for k, v in m.hinges.items()}
    dice = random.Random(7)
    flick = [[dice.random() for _ in range(400)] for _ in range(3)]

    def trail(loop, wind=(0, 0, 0), limit=60):
        def after(poses, seconds):
            hang(poses, seconds, [(f"t{i}", rest[f"tb{i}"]) for i in T], loop, stiff=42, damp=5, weight=1.5, wind=wind, limit=limit)
            hang(poses, seconds, [(f"tb{i}", rest[f"tb{i}"] + (rest[f"tb{i}"] - rest[f"t{i}"]) * 1.4) for i in T], loop, stiff=20, damp=3.2, weight=1.5, wind=wind, limit=limit + 15)
            hang(poses, seconds, [(f"rodb.{s}", rest[f"rodb.{s}"] + Vector((0.66, -0.45 * q, 0.14))) for s, q in (("L", 1), ("R", -1))], loop, stiff=260, damp=7, weight=0, limit=16)
        return after

    def petals(p, deg, lag=lambda k: 0.0, names=O):
        """+ closes them over the cloud, - opens."""
        for k, n in enumerate(names):
            p.r[n] = Matrix.Rotation(math.radians(-(deg + lag(k))), 3, hinge[n])

    def rods(p, deg):
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"rod.{s}", x=-q * deg, y=-deg * 0.5)

    def bolts(p, s, *on):
        """on: for each bolt whether it may strike now; it stands a frame or two at a time."""
        f = int(s * 30)
        for i in range(3):
            yes = on[i] > 0 and flick[i][f // 2 % 400] < on[i]
            k = 0.82 + 0.36 * flick[i][(f + 57) % 400]
            p.size(f"bolt{i}", (1, 1, 1) if yes else 0.001)
            if yes:
                p.size(f"bolt{i}", (1, k, 1))

    def hover(p, t, n=1):
        p.move("body", 0.015 * wave(t, n, 0.2), 0.03 * wave(t, 1, 0.1), 0.06 * wave(t, n))

    def idle(p, t):
        s = t * 6
        hover(p, t, 2)
        p.turn("body", x=2.0 * wave(t, 1, 0.15), y=2.0 * wave(t, 2, 0.25), z=3 * wave(t, 1, 0.4))
        petals(p, 5 + 9 * wave(t, 2, -0.10), lambda k: 4 * wave(t, 2, k / len(O)))
        petals(p, 4 + 7 * wave(t, 2, -0.22), lambda k: 3 * wave(t, 2, k / len(I)), I)
        # twice the storm stirs
        stir = max(ease(t, (0.22, 0), (0.25, 1), (0.33, 0.7), (0.37, 0)), 0.8 * ease(t, (0.70, 0), (0.72, 1), (0.77, 0)))
        k = 1 + 0.025 * wave(t, 4) + 0.07 * stir
        p.size("storm", (k, k, 1 + 0.03 * wave(t, 4, 0.3) + 0.06 * stir))
        p.turn("storm", z=18 * wave(t, 1, 0.1), y=5 * wave(t, 2))
        rods(p, 2 * wave(t, 2, -0.3) + 3 * stir)
        bolts(p, s, 0.55 * (stir > 0.3) * (t < 0.5), 0.55 * (stir > 0.3) * (t > 0.5), 0.45 * (0.27 < t < 0.33))

    def walk(p, t):
        """One stroke: a quick beat, a long glide."""
        beat = ease(t, (0, 0), (0.24, 1, "out"), (0.40, 0.92), (1, 0))
        late = ease((t - 0.07) % 1.0, (0, 0), (0.24, 1, "out"), (0.40, 0.92), (1, 0))
        push = math.sin(2 * math.pi * (t - 0.12))
        p.move("body", 0.10 * push, 0, 0.075 * math.sin(2 * math.pi * (t - 0.20)))
        p.turn("body", y=13 + 5 * math.sin(2 * math.pi * (t - 0.05)), x=1.6 * wave(t, 1, 0.4))
        petals(p, -10 + 40 * beat)
        petals(p, -2 + 18 * late, names=I)
        p.move("storm", -0.05 * push, 0, 0)
        k = 1 + 0.05 * math.sin(2 * math.pi * (t - 0.3))
        p.size("storm", (k, k, 2 - k))
        rods(p, 7 * late - 3)
        bolts(p, t * 1.5, 0, 0, 0)

    HIT, LONG = 0.27, 2.3

    def attack(p, t):
        """It claps shut, bursts open, rests, and gathers itself again while it reloads."""
        s = t * LONG
        again = ease(s, (1.25, 0), (2.2, 1))
        fold = ease(s, (0, 0.28), (0.20, 1, "out"), (HIT - 0.02, 1.06), (HIT + 0.06, -0.55, "out"), (HIT + 0.38, -0.35), (1.25, 0.0), (2.2, 0.28))
        load = ease(s, (0, 0.3), (HIT - 0.02, 1), (HIT + 0.03, 0), (1.25, 0), (2.2, 0.3))
        kick = ease(s, (HIT - 0.01, 0), (HIT + 0.09, 1, "out"), (0.95, -0.10), (1.35, 0))
        p.move("body", -0.05 * max(fold, 0) - 0.34 * kick, 0, -0.08 * max(fold, 0) + 0.05 * kick + 0.02 * settle(s, HIT + 0.1, 1, 2.5, 4))
        p.turn("body", y=9 * max(fold, 0) - 14 * kick, x=1.5 * math.sin(math.pi * again))
        petals(p, 5 + 42 * fold, lambda k: 5 * settle(s, HIT + 0.05 + 0.01 * k, 1, 3.5, 5) + 2 * again * math.sin(s * 9 + k))
        petals(p, 4 + 28 * ease(s, (0, 0.22), (0.22, 1, "out"), (HIT - 0.01, 1.1), (HIT + 0.08, -0.7, "out"), (1.25, 0), (2.2, 0.22)), lambda k: 4 * settle(s, HIT + 0.08, 1, 4, 5), I)
        k = 1 - 0.16 * load + 0.34 * ease(s, (HIT - 0.02, 0), (HIT + 0.04, 1, "out"), (HIT + 0.5, 0))
        p.size("storm", (k, k, k))
        p.turn("storm", z=-360 * ease(s, (0, 0), (HIT, 0.30), (LONG, 1)), x=3 * load * math.sin(s * 70))
        rods(p, 15 * load - 22 * kick)
        bolts(p, s, 0.95 * (s < HIT) + 0.35 * (1.5 < s), 0.95 * (s < HIT) + 0.45 * (1.8 < s), 0.95 * (0.06 < s < HIT + 0.08))

    def grow(p, t):
        """A bud as large as a cart, closed over its cloud; thunder in it, and it opens ring by ring."""
        outer = ease(t, (0.40, 1), (0.72, -0.10), (0.84, 0.04), (0.92, 0))
        inner = ease(t, (0.55, 1), (0.82, -0.12), (0.93, 0))
        rod = ease(t, (0.62, 1), (0.86, -0.1), (0.95, 0))
        p.move("body", 0, 0, 0.05 * wave(t, 2) - 0.10 * outer)
        p.turn("body", z=-150 * (1 - ease(t, (0.05, 0), (0.85, 1))), x=2.5 * wave(t, 3) * outer)
        petals(p, 5 + 62 * outer, lambda k: 6 * outer * math.sin(k * 2.2))
        petals(p, 4 + 42 * inner, names=I)
        k = 1 - 0.5 * inner
        p.size("storm", (k, k, k))
        rods(p, 40 * rod)
        for s in "LR":
            p.size(f"rod.{s}", 1 - 0.6 * max(rod, 0))
        on = 0.5 * (0.44 < t < 0.52 or 0.80 < t < 0.94)
        bolts(p, t * 3.6, on * (rod < 0.3), on * (rod < 0.3), on * (rod < 0.1))
        p.turn("storm", z=120 * t)

    low = rest["body"].z

    def fall(p, s, land):
        k = ease(s, (0.10, 0), (land, 1, "in"))
        p.move("body", 0, 0, -(low - 0.62) * k)
        return k

    def wither(p, t):
        """The cloud rains itself out; the petals fall open one by one and it lays itself down like a plate."""
        s = t * 2.6
        out = ease(s, (0.05, 0), (1.0, 1))
        k = fall(p, s, 1.3)
        jolt = settle(s, 1.3, 1, 3, 5)
        p.turn("body", x=12 * math.sin(math.pi * min(s / 1.3, 1)) + 5 * k + 1.6 * jolt, y=-9 * math.sin(math.pi * min(s / 1.3, 1)) + 3 * k, z=46 * ease(s, (0, 0), (1.3, 1)))
        p.move("body", 0, 0, 0.03 * max(jolt, 0))
        petals(p, 5, lambda n: 26 * out * (1 - k) - (30 + 9 * math.sin(n * 2.6)) * ease(s, (1.05 + 0.05 * n, 0), (1.5 + 0.06 * n, 1)))
        petals(p, 4, lambda n: 14 * out * (1 - k) - 34 * ease(s, (1.2 + 0.06 * n, 0), (1.8 + 0.06 * n, 1)), I)
        c = max(0.02, 1 - 1.02 * out)
        p.size("storm", (c ** 0.6, c ** 0.6, c))
        p.move("storm", 0, 0, -0.20 * out)
        rods(p, -10 * out - 30 * ease(s, (1.1, 0), (1.8, 1)))
        bolts(p, s, 0.5 * (s < 0.3), 0.5 * (s < 0.2), 0)

    torn = {}

    def shatter(p, t):
        """The cloud goes off in its own bowl."""
        s = t * 2.1
        boom = ease(s, (0, 0), (0.07, 1, "out"))
        k = fall(p, s, 1.25)
        jolt = settle(s, 1.25, 1, 4, 7)
        p.turn("body", x=-24 * k + 2 * jolt, y=-30 * boom * (1 - 0.8 * ease(s, (0.3, 0), (1.25, 1))), z=-40 * ease(s, (0, 0), (1.25, 1)))
        petals(p, -48 * boom + 20 * k, lambda n: 16 * math.sin(n * 2.2) * boom)
        petals(p, -60 * boom + 16 * k, lambda n: 18 * math.sin(n * 1.7) * boom, I)
        c = (1 + 0.8 * boom) * max(0.001, 1 - ease(s, (0.05, 0), (0.18, 1)))
        p.size("storm", c)
        rods(p, -34 * boom)
        bolts(p, s, 0.9 * (s < 0.14), 0.9 * (s < 0.14), 0.9 * (s < 0.14))
        tear(p, s, torn, [("o1", (1.0, 2.6, 3.4), (-180, 60, 120), 0.16, turn(z=30)), ("o4", (-2.8, 0.5, 3.0), (50, -200, 90), 0.16, turn(z=-20)), ("o7", (0.8, -2.8, 3.2), (200, 40, -100), 0.16, turn(z=50)),
                          ("i0", (2.4, 0.3, 4.0), (40, 260, 80), 0.10, turn(y=20)), ("i3", (-1.2, 1.8, 4.2), (-160, -120, 60), 0.10, turn(x=14)), ("rod.R", (1.2, -2.0, 3.6), (240, 90, 200), 0.12, turn(x=70, z=40))])

    def burn(p, t):
        """It closes over the fire, which comes out between the petals, and goes down as a burning bud."""
        s = t * 2.4
        fire = ease(s, (0, 0), (0.15, 1), (1.2, 0.8), (1.5, 0))
        shut = ease(s, (0.05, 0), (0.70, 1))
        k = fall(p, s, 1.3)
        jolt = settle(s, 1.3, 1, 3.5, 6)
        late = ease(s, (0.6, 0), (2.2, 1))
        p.turn("body", x=12 * math.sin(s * 7) * fire - 14 * k + 2 * jolt, y=10 * math.cos(s * 7) * fire, z=200 * ease(s, (0, 0), (1.3, 1)))
        petals(p, 5 + 52 * shut, lambda n: 9 * math.sin(s * 16 + n * 1.9) * fire + 8 * math.sin(n * 2.3) * late)
        petals(p, 4 + 36 * shut, lambda n: 7 * math.sin(s * 19 + n * 2.1) * fire, I)
        for n in O + I:
            p.size(n, 1 - 0.36 * late)
        c = max(0.01, 1 + 0.15 * fire - 1.1 * late)
        p.size("storm", c)
        rods(p, 20 * shut)
        for q in "LR":
            p.size(f"rod.{q}", 1 - 0.35 * late)
        bolts(p, s, 0.4 * (s < 0.5), 0.4 * (s < 0.6), 0)

    m.info["air"] = True
    m.info["down"] = 1.3
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", 1.5, walk, True, trail(True, (-4, 0, 0)))
    m.clip("attack", LONG, attack, False, trail(False), hit=HIT)
    m.clip("grow", 3.6, grow, False, trail(False))
    m.clip("death", 2.6, wither, False, trail(False, limit=80), fades=[0.5, 2.3])
    m.clip("death2", 2.1, shatter, False, trail(False, limit=80))
    m.clip("death3", 2.4, burn, False, trail(False, limit=80))
