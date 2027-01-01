"""How the Wound lives: a slow beat comes up from below; the roots feel it, then the stalk, last the lamps."""
from blight_moves import *


def clips(m):
    import wound as W
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}
    LONG = {"bud": 0.68, **{n: 0.36 for n in W.SMALL}}

    def dangles(loop, wind=(0, 0, 0), floor=None):
        def do(poses, seconds):
            for b, l in LONG.items():
                hang(poses, seconds, [(b, rest[b] + Vector((0, 0, -l)))], loop, stiff=9, damp=2.2, weight=12, wind=wind, limit=80, floor=floor)
        return do

    def pry(p, i, lift, curl=0.0, swing=0.0):
        """A root rises from the rim (degrees), its end curls."""
        a = math.radians(W.ROOTS[i][0] + 90)
        x, y = math.cos(a), math.sin(a)
        p.turn(f"arm{i}", x=x * -lift, y=y * -lift, z=swing)
        p.turn(f"claw{i}", x=x * curl, y=y * curl, z=swing * 1.6)

    def idle(p, t):
        """Three beats. In the second a hand comes over the rim and feels for hold; a root lays itself over it, and it goes."""
        beat = lambda d: max(0.0, math.sin(2 * math.pi * (3 * t - d))) ** 2
        p.turn("swirl", z=-360 * t)
        p.size("swirl", (1, 1, 1 + 0.25 * beat(0)))
        p.turn("stalk1", x=2.4 * wave(t, 1, 0.1), y=2.0 * wave(t, 1, 0.35))
        p.size("stalk1", (1 + 0.05 * beat(0.06), 1 + 0.05 * beat(0.06), 1))
        p.turn("stalk2", x=3.0 * wave(t, 1, 0.22), y=2.6 * wave(t, 1, 0.47), z=3 * wave(t, 1, 0.3))
        p.turn("stalk3", x=4.5 * wave(t, 1, 0.32) + 2.5 * beat(0.25), y=3 * wave(t, 1, 0.55))
        p.size("bud", 1 + 0.10 * beat(0.34))
        for i, n in enumerate(W.SMALL):
            p.size(n, 1 + 0.12 * beat(0.28 + 0.07 * i))
        shoo = ease(t, (0.60, 0), (0.68, 1, "out"), (0.74, 0, "in"))
        for i in range(len(W.ROOTS)):
            pry(p, i, 2.5 * beat(0.10 + 0.03 * i) + 1.4 * wave(t, 2, i * 0.37), 3 * wave(t, 1, i * 0.29), 1.8 * wave(t, 1, i * 0.41))
        pry(p, 4, 20 * shoo, 12 * shoo, 15 * shoo)
        up = ease(t, (0.34, 0), (0.42, 1, "out"), (0.66, 1), (0.74, 0, "in"))
        feel = noisy(t, 4, (9, 13, 7)) * up
        p.move("hand", -0.05 * (1 - up), 0.26 * (1 - up), -0.46 * (1 - up))
        p.turn("hand", x=-34 * (1 - up) + 4 * feel, z=6 * feel)
        p.turn("fingers", x=-16 * up * ease(t, (0.40, 1), (0.46, 0), (0.62, 0), (0.68, 1)) + 7 * feel)

    def death(p, t):
        """It is torn out by its own roots: the lamp flares and bursts, the stalk goes down into the hole, everything it held is dragged
        after it, and the earth closes over."""
        s = t * 2.6
        flare = ease(s, (0, 0), (0.30, 1, "out"), (0.42, 0, "in"))
        down = ease(s, (0.42, 0), (1.35, 1, "in"))
        drag = ease(s, (0.70, 0), (1.65, 1, "in"))
        shut = ease(s, (1.25, 0), (2.10, 1))
        p.turn("swirl", z=-500 * ease(s, (0, 0), (1.9, 1, "in")))
        p.size("swirl", max(0.02, 1 + 0.10 * flare - 0.98 * ease(s, (1.1, 0), (1.85, 1))))
        p.size("swirl0", max(0.02, 1 - 0.98 * ease(s, (0.9, 0), (1.5, 1))))
        p.turn("stalk1", x=-9 * flare + 16 * down, y=10 * math.sin(s * 9) * ease(s, (0.3, 0), (0.5, 1), (1.1, 0)))
        p.move("stalk1", 0, 0, 0.12 * flare - 2.75 * down)
        p.size("stalk1", (1 - 0.30 * down, 1 - 0.30 * down, 1))
        p.turn("stalk2", x=-12 * flare + 50 * ease(s, (0.42, 0), (1.0, 1)), y=16 * math.sin(s * 9 - 0.7) * ease(s, (0.3, 0), (0.5, 1), (1.2, 0)))
        p.turn("stalk3", x=-20 * flare + 40 * ease(s, (0.42, 0), (1.0, 1)))
        p.size("bud", max(0.02, ease(s, (0, 1), (0.34, 1.55, "out"), (0.42, 0.02, "in"))))
        for i, n in enumerate(W.SMALL):
            p.size(n, max(0.02, ease(s, (0.40 + 0.1 * i, 1), (0.48 + 0.1 * i, 1.4), (0.56 + 0.1 * i, 0.02))))
        for i, (a, _) in enumerate(W.ROOTS):
            late = 0.06 * ((i * 3) % 5)
            hold = ease(s, (0.10, 0), (0.40, 1), (0.75 + late, 1), (1.0 + late, 0))
            k = ease(s, (0.75 + late, 0), (1.45 + late, 1, "in"))
            inn = -1.15 * k
            x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.move(f"arm{i}", x * inn * 0.75, y * inn * 0.75, -0.95 * k)
            pry(p, i, 16 * hold - 38 * k, -14 * hold - 46 * k, 10 * hold * math.sin(s * 13 + i))
            p.size(f"arm{i}", max(0.05, 1 - 0.55 * k - 0.4 * shut))
        p.move("hand", 0, 0.30 * ease(s, (0.3, 0), (0.8, 1)), -0.60 * ease(s, (0.3, 0), (0.8, 1)))
        shake = 0.020 * math.sin(s * 41) * ease(s, (0.30, 0), (0.5, 1), (1.6, 1), (2.1, 0))
        p.move("rim", shake, 0.6 * shake, 0)
        p.size("rim", (1 - 0.10 * shut, 1 - 0.10 * shut, 1 - 0.30 * shut))

    m.clip("idle", 7.2, idle, True, dangles(True, (-0.5, 0.3, 0)))
    m.clip("death", 2.6, death, False, dangles(False))
