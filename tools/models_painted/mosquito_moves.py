"""How the Bloodsucker moves: hangs in the air from its own shoulders, everything else dangles; and then, all at once, the needle."""
import math

from mathutils import Vector

from beasts_gait import turn
from model import ease, hang, settle, tear, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def trail(loop):
        def after(poses, seconds):
            for s, d in (("L", 1), ("R", -1)):
                for i in range(3):
                    out = Vector((0.10, 0, -0.34)) if i < 2 else Vector((-0.28, 0, 0.26))
                    hang(poses, seconds, [(f"knee{i}.{s}", rest[f"foot{i}.{s}"]), (f"foot{i}.{s}", rest[f"foot{i}.{s}"] + out)], loop, stiff=75, damp=6, weight=0, limit=40)
                hang(poses, seconds, [(f"plume.{s}", rest[f"plume2.{s}"]), (f"plume2.{s}", rest[f"plume2.{s}"] + Vector((0.33, 0.1 * d, -0.16)))], loop, stiff=210, damp=9, weight=0, limit=32)
        return after

    def buzz(p, t, beats, wide=40, up=8):
        for s, d in (("L", 1), ("R", -1)):
            a, b, c = (math.sin(2 * math.pi * t * beats - q) for q in (0, 0.9, -math.pi / 2))
            p.turn(f"wing.{s}", x=d * (up + wide * a), y=18 * c)
            p.turn(f"wing2.{s}", x=d * wide * 0.5 * (b - 0.2 * a))

    def bag(p, full, swing=0.0, side=0.0):
        """1 as it hangs, over that fuller."""
        p.turn("belly", y=swing, z=side)
        p.size("blood", (1, 1 + 0.5 * (full - 1), 1 + 0.5 * (full - 1)))
        p.size("belly2", (1 + 0.3 * (full - 1), full, full))

    def legs(p, k, spread=0.0):
        """Drawn in under the body (over 0), or thrown out."""
        for i in range(3):
            for s, d in (("L", 1), ("R", -1)):
                p.turn(f"hip{i}.{s}", x=d * (-18 * k + 16 * spread), y=(20, 0, -16)[i] * k)

    def idle(p, t):
        """Bobs; cleans the needle with its forelegs, thinks of something, tastes the air with both plumes."""
        s = t * 4.8
        b = wave(t, 3)
        rub = ease(s, (1.1, 0), (1.4, 1), (2.4, 1), (2.7, 0))
        look = ease(s, (2.9, 0), (3.1, 26), (3.6, 26), (3.75, -20), (4.2, -20), (4.45, 0))
        p.move("body", 0.02 * wave(t, 1, 0.2), 0.045 * wave(t, 1), 0.045 * b)
        p.turn("body", y=3 * wave(t, 3, 0.2), x=4 * wave(t, 1, 0.1))
        p.turn("head", z=look, y=3 * wave(t, 3, 0.35) - 10 * rub, x=look * 0.3)
        p.turn("needle", y=6 * rub * math.sin(s * 14))
        bag(p, 1 + 0.025 * wave(t, 3, 0.2), 5 * wave(t, 3, -0.15), 4 * wave(t, 1, -0.1))
        legs(p, 0.06 * b)
        for q, d in (("L", 1), ("R", -1)):
            r = rub * math.sin(s * 14 + (0 if d > 0 else math.pi))
            p.turn(f"hip0.{q}", z=-d * 34 * rub, y=-10 * rub + 10 * r)
            p.turn(f"knee0.{q}", z=-d * 26 * rub, y=-26 * rub + 12 * r)
            p.turn(f"plume.{q}", y=-8 * abs(look) / 26)
        buzz(p, t, 62)

    def walk(p, t):
        p.move("body", 0, 0.02 * wave(t, 1), 0.04 * wave(t, 2))
        p.turn("body", y=16 + 2 * wave(t, 2, 0.2), x=5 * wave(t, 1))
        p.turn("head", y=-12)
        bag(p, 1, 14 + 4 * wave(t, 2, -0.15), 5 * wave(t, 1, -0.15))
        legs(p, 0.45 + 0.05 * wave(t, 2, 0.3))
        for q in "LR":
            p.turn(f"plume.{q}", y=-16)
            for i in range(2):
                p.turn(f"knee{i}.{q}", y=26)
        buzz(p, t, 16, 44, 6)

    def stab(p, s, far=1.0, at=0.14):
        """Draws up, folds over, and the needle goes in to the head."""
        wind = ease(s, (0, 0), (at - 0.06, 1, "out"), (at, 0, "in"))
        hit = ease(s, (at - 0.06, 0), (at, 1, "in"))
        p.move("body", -0.10 * wind * far + 0.24 * hit * far, 0, 0.06 * wind)
        return wind, hit

    def attack(p, t):
        s = t * 0.7
        wind, hit = stab(p, s)
        hit *= 1 - ease(s, (0.28, 0), (0.66, 1))
        p.move("body", -0.24 * ease(s, (0.28, 0), (0.66, 1)) * (s > 0.14), 0, 0)
        p.turn("body", y=-16 * wind + 16 * hit)
        p.turn("head", y=-20 * wind + 8 * hit)
        p.move("needle", 0.08 * hit, 0, -0.06 * hit)
        bag(p, 1 + 0.10 * hit, 14 * wind - 20 * hit)
        legs(p, 0.6 * wind, 0.9 * hit)
        buzz(p, t, 9)

    def abduct(p, t):
        """Throws the needle like a line, feels the bite, and hauls with the whole body."""
        s = t * 1.2
        cast = ease(s, (0, 0), (0.07, 1, "in"), (0.14, 0.9))
        out = cast * (1 - ease(s, (0.14, 0), (0.30, 1, "in")))
        haul = ease(s, (0.12, 0), (0.30, 1, "out"), (0.55, 0.85), (1.15, 0))
        jar = settle(s, 0.30, 1, 5, 6)
        p.move("body", 0.26 * out - 0.34 * haul, 0, 0.10 * haul + 0.02 * jar)
        p.turn("body", y=20 * out - 32 * haul + 5 * jar)
        p.turn("head", y=12 * out - 14 * haul, z=7 * jar)
        p.move("needle", 0.30 * out, 0, -0.22 * out)
        bag(p, 1, -22 * out + 30 * haul)
        legs(p, 0.0, 1.0 * out)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"hip0.{q}", y=-46 * haul, z=-d * 20 * haul)
            p.turn(f"hip1.{q}", y=-30 * haul)
        buzz(p, t, 16, 40 + 14 * haul, 8 + 8 * haul)

    def murk(p, t):
        """Curls the belly under, aims it, and presses out a cloud."""
        s = t * 1.3
        press = ease(s, (0, 0), (0.12, 1, "out"), (0.70, 0.9), (1.1, 0))
        pump = press * math.sin(s * 34) * ease(s, (0, 1), (0.8, 0.4))
        p.move("body", -0.10 * press, 0, 0.10 * press + 0.02 * pump)
        p.turn("body", y=-30 * press)
        p.turn("head", y=22 * press)
        g = ease(s, (0, 1), (0.10, 1.18, "out"), (0.60, 0.68), (1.25, 1))
        bag(p, g + 0.05 * pump, -42 * press)
        p.turn("belly2", y=-36 * press)
        legs(p, 0.3 * press, 0.8 * press)
        buzz(p, t, 18, 52, 10)

    def plague(p, t):
        """Shakes the needle like a wet brush."""
        s = t * 1.1
        load = ease(s, (0, 0), (0.10, 1, "out"), (0.17, 0, "in"))
        fling = ease(s, (0.08, 0), (0.17, 1, "in"), (0.5, 0.6), (1.0, 0))
        sh = math.sin(s * 30) * ease(s, (0.16, 0), (0.22, 1), (0.8, 0))
        p.move("body", 0.10 * fling - 0.05 * load, 0, 0.05 * load)
        p.turn("body", y=-10 * load - 8 * fling, x=8 * sh)
        p.turn("head", y=-26 * load - 20 * fling, z=24 * sh)
        p.turn("needle", y=-10 * fling, z=14 * sh)
        bag(p, 1 + 0.08 * load - 0.16 * fling, 10 * load - 12 * fling, -10 * sh)
        legs(p, 0.3 * load, 0.3 * fling)
        buzz(p, t, 14)

    def drink(p, t):
        """In and out with slow strokes; the belly takes what the needle brings, lump by lump."""
        k = wave(t, 2)
        p.move("body", 0.05 + 0.03 * k, 0, -0.02 + 0.015 * wave(t, 2, 0.25))
        p.turn("body", y=14 + 3 * k)
        p.turn("head", y=12 + 5 * k)
        p.move("needle", 0.05 + 0.05 * k, 0, -0.035 - 0.035 * k)
        bag(p, 1.20 + 0.09 * wave(t, 2, -0.25), -8 + 4 * wave(t, 2, -0.2))
        legs(p, 0, 0.35)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"hip0.{q}", y=-22, z=-d * 8)
            p.turn(f"plume.{q}", y=-14 - 5 * k)
        buzz(p, t, 20, 30, 12)

    def born(p, t):
        """Folded like an umbrella; the legs come loose one by one, the wings try twice and then hold."""
        s = t * 1.9
        up = ease(s, (0.45, 0), (1.15, 1))
        a = ease(s, (0.25, 0), (0.33, 1), (0.48, 0.2), (0.60, 1), (1.9, 1))
        p.move("body", 0, 0, -0.42 * (1 - up) + 0.05 * ease(s, (1.1, 0), (1.3, 1), (1.7, 0)))
        p.turn("body", y=30 * (1 - up), x=10 * math.sin(s * 12) * (1 - up))
        p.turn("head", y=-20 * (1 - up), z=20 * ease(s, (1.2, 0), (1.3, 1), (1.5, -0.8), (1.75, 0)))
        g = 0.55 + 0.45 * ease(s, (0.9, 0), (1.6, 1))
        bag(p, g, -30 * (1 - up))
        for i in range(3):
            o = 1 - ease(s, (0.50 + 0.16 * i, 0), (0.80 + 0.16 * i, 1, "out"))
            for q, d in (("L", 1), ("R", -1)):
                p.turn(f"hip{i}.{q}", x=-d * 40 * o, z=d * (-30, 0, 20)[i] * o)
                p.turn(f"knee{i}.{q}", x=d * 22 * o)
        for q in "LR":
            p.turn(f"plume.{q}", y=44 * (1 - ease(s, (0.8, 0), (1.2, 1))))
        buzz(p, t, 24, 46 * a, 8)

    DOWN = 1.0

    def drop(p, s, tilt):
        fall = ease(s, (0.10, 0), (DOWN, 1, "in"))
        lie = ease(s, (DOWN - 0.05, 0), (DOWN + 0.28, 1, "out"))
        thud = settle(s, DOWN, 1, 4, 5)
        p.move("root", 0, 0, -0.25 * fall - 0.43 * lie + 0.02 * thud)
        p.turn("body", x=tilt * lie, y=8 * lie)
        return fall, lie, thud

    def limp(p, lie, thud):
        for s, d in (("L", 1), ("R", -1)):
            p.turn(f"wing.{s}", x=-d * (34 * lie + 8 * thud), z=-d * 26 * lie)
            p.turn(f"wing2.{s}", x=-d * 10 * lie)
            p.turn(f"plume.{s}", y=34 * lie)
            for i in range(3):
                p.turn(f"hip{i}.{s}", x=-d * (16 + 9 * i) * lie, z=d * (-16, 0, 14)[i] * lie)
                p.turn(f"knee{i}.{s}", x=d * (52, 60, 10)[i] * lie)

    def death(p, t):
        """It spins round its own needle, and the needle arrives first."""
        s = t * 1.8
        fall, lie, thud = drop(p, s, 34)
        buzz(p, min(t, 0.55), 20, 44 * (1 - lie), 12 * (1 - lie))
        limp(p, lie, thud)
        p.turn("root", z=-430 * ease(s, (0, 0), (DOWN, 1)))
        p.turn("body", y=34 * math.sin(math.pi * min(s / DOWN, 1)), x=16 * math.sin(s * 11) * (1 - lie))
        bag(p, 1 - 0.42 * ease(s, (0.05, 0), (1.5, 1)), -18 * lie + 26 * fall * (1 - lie))
        p.turn("head", y=-16 * lie, z=18 * lie)

    torn = {}

    def death2(p, t):
        """Blown apart: the bag goes first."""
        s = t * 1.7
        fall, lie, thud = drop(p, s, -60)
        buzz(p, min(t, 0.3), 10, 30 * (1 - lie), 20)
        limp(p, lie, thud)
        pop = ease(s, (0, 1), (0.05, 1.4, "out"), (0.09, 0.14, "in"), (1.7, 0.14))
        bag(p, pop, 20 * lie)
        p.turn("body", y=300 * ease(s, (0.05, 0), (DOWN, 1)) * (1 - 0) + 60 * ease(s, (0.05, 0), (DOWN, 1)))
        tear(p, s, torn, [("wing.L", (-0.8, 1.6, 2.2), (200, 160, 300), 0.05, turn(x=10, z=60)), ("hip1.R", (0.3, -1.9, 1.9), (300, 60, 160), 0.05, turn(x=-60, z=20)), ("hip0.L", (1.4, 1.4, 1.5), (-260, 100, 120), 0.05, turn(x=50, z=70)), ("needle", (1.9, -0.4, 2.0), (80, 340, 60), 0.05, turn(y=28, z=30))])

    def death3(p, t):
        """Burnt: the wings go like paper; without them it is only legs."""
        s = t * 1.9
        mad = ease(s, (0, 0), (0.06, 1), (0.75, 1), (1.0, 0))
        fall, lie, thud = drop(p, s, -28)
        buzz(p, min(t, 0.5), 22, 54 * (1 - lie), 10 * (1 - lie))
        limp(p, lie, thud)
        burn = ease(s, (0.15, 1), (0.85, 0.35), (1.9, 0.35))
        for q, d in (("L", 1), ("R", -1)):
            p.size(f"wing.{q}", burn)
            p.turn(f"plume.{q}", y=30 * mad * math.sin(s * 31 + d))
        p.move("root", 0, 0, 0.25 * math.sin(math.pi * min(s / 0.6, 1)))
        p.turn("root", z=190 * ease(s, (0, 0), (1.0, 1)))
        p.turn("body", x=26 * math.sin(s * 17) * mad, y=20 * math.sin(s * 13) * mad)
        p.turn("head", y=-20 * mad + 10 * lie, z=24 * math.sin(s * 21) * mad)
        legs(p, 0, 1.2 * mad * math.sin(s * 23))
        bag(p, ease(s, (0, 1), (0.6, 1.22), (0.95, 0.9), (1.5, 0.45)), 16 * math.sin(s * 15) * mad)

    m.info["air"] = True
    m.info["down"] = DOWN
    m.info["look"] = {"body": 0.10, "head": 0.55}
    m.clip("idle", 4.8, idle, True, trail(True))
    m.clip("walk", 1.2, walk, True, trail(True))
    m.clip("attack", 0.7, attack, False, trail(False), hit=0.14)
    m.clip("abduct", 1.2, abduct, False, trail(False), hit=0.07)
    m.clip("murk", 1.3, murk, False, trail(False), hit=0.12)
    m.clip("plague", 1.1, plague, False, trail(False), hit=0.17)
    m.clip("drink", 1.6, drink, True, trail(True))
    m.clip("born", 1.9, born, False, trail(False))
    m.clip("death", 1.8, death, False)
    m.clip("death2", 1.7, death2, False)
    m.clip("death3", 1.9, death3, False)
