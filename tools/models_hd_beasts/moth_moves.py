"""How the Brood Moth flies: slow and heavy, the wing bending as it beats, the body sinking and rising against it."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def trail(loop):
        def after(poses, seconds):
            hang(poses, seconds, [("belly", rest["belly2"]), ("belly2", rest["belly2"] + Vector((-0.48, 0, -0.07)))], loop, stiff=130, damp=8, weight=0, limit=22)
            hang(poses, seconds, [("young", rest["young"] + Vector((0, 0, -0.26))), ("young2", rest["young2"] + Vector((0, 0, -0.22))), ("shot", rest["shot"] + Vector((0, 0, -0.26))), ("legs", rest["legs"] + Vector((0.05, 0, -0.35)))], loop, stiff=90, damp=6, weight=0, limit=24)
            for s, y in (("L", 1), ("R", -1)):
                hang(poses, seconds, [(f"feel.{s}", rest[f"feel2.{s}"]), (f"feel2.{s}", rest[f"feel2.{s}"] + Vector((0.3, 0.28 * y, 0.06)))], loop, stiff=190, damp=10, weight=0, limit=30)
        return after

    def flap(p, t, high=34.0, low=-24.0, turns=1, sweep=5.0):
        """One beat: down in the longer part, the outer wing always late and twisted into the air."""
        def beat(x):
            x = (x * turns) % 1.0
            return ease(x, (0, 1), (0.54, -1), (1, 1))
        a = lambda x: (high + low) / 2 + (high - low) / 2 * beat(x)
        for s, k in (("L", 1), ("R", -1)):
            v = beat(t + 0.02) - beat(t - 0.02)
            p.turn(f"wing.{s}", x=k * a(t), y=60 * v, z=-k * sweep * beat(t - 0.25))
            p.turn(f"wing2.{s}", x=k * (a(t - 0.09) - a(t)) * 0.75, y=26 * v)
            p.turn(f"wing3.{s}", x=k * (a(t - 0.17) - a(t - 0.05)) * 0.80)
            p.turn(f"hind.{s}", x=k * a(t - 0.07) * 0.72, y=34 * v)
            p.turn(f"hind2.{s}", x=k * (a(t - 0.18) - a(t - 0.07)) * 0.8)
        return beat(t - 0.22)

    def swell(p, t):
        for b, ph in (("young", 0.0), ("young2", 0.35), ("shot", 0.15)):
            g = 1 + 0.035 * wave(t, 2, ph)
            p.size(b, (g, g, 1 + 0.02 * wave(t, 2, ph + 0.2)))

    def idle(p, t):
        k = flap(p, t, 30, -20, 2)
        p.move("body", 0, 0.03 * wave(t, 1), -0.055 * k)
        p.turn("body", y=2.5 * wave(t, 2, 0.1) + 1, x=2 * wave(t, 1, 0.2))
        p.turn("head", y=4 + 3 * wave(t, 2, 0.3), z=9 * wave(t, 1, 0.1))
        for s, d in (("L", 1), ("R", -1)):
            p.turn(f"jaw.{s}", z=d * 9 * max(0, wave(t, 3)))
        swell(p, t)

    def walk(p, t):
        k = flap(p, t, 38, -30, 1, 9)
        p.move("body", 0.02 * wave(t, 1), 0, -0.075 * k)
        p.turn("body", y=9 + 3 * wave(t, 1, 0.1))
        p.turn("head", y=-6 + 3 * wave(t, 1, 0.35))
        p.turn("legs", y=22)
        swell(p, t)

    def attack(p, t):
        """The belly draws up, and throws one of its young."""
        s = t * 1.2
        draw = ease(s, (0, 0), (0.27, 1), (0.34, 0, "in"))
        push = ease(s, (0.27, 0), (0.36, 1, "out"), (0.80, 0))
        k = flap(p, t, 40, -26, 1, 6)
        p.move("body", 0.05 * draw - 0.06 * push, 0, -0.05 * k + 0.05 * draw + 0.13 * push - 0.02)
        p.turn("body", y=-11 * draw + 12 * push)
        p.turn("belly", y=22 * draw - 26 * push)
        p.turn("belly2", y=24 * draw - 30 * push)
        p.turn("head", y=10 * draw - 9 * push)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"jaw.{q}", z=d * 24 * max(draw, push * 0.6))
        big = ease(s, (0, 1), (0.26, 1.35), (0.33, 1.2), (0.345, 0.02, "line"), (0.55, 0.02), (1.2, 1, "out"))
        p.size("shot", big)
        p.size("young", 1 + 0.10 * draw - 0.12 * push)

    def fold(p, k):
        for s, d in (("L", 1), ("R", -1)):
            p.turn(f"wing.{s}", x=d * 58 * k, z=-d * 34 * k)
            p.turn(f"wing2.{s}", x=d * 24 * k)
            p.turn(f"hind.{s}", x=d * 40 * k, z=-d * 20 * k)

    def death(p, t):
        """One wing gives, and it goes down turning about it. The view lets it fall; here it lands."""
        s = t * 1.6 * 0.97 / 1.02      # the view brings it down in 1.02 s (Units.falls, by the old model's clip)
        fall = ease(s, (0.1, 0), (0.95, 1, "in"))
        lie = ease(s, (0.90, 0), (1.15, 1))
        thud = settle(s, 0.96, 1, 4, 5)
        k = 1 - ease(s, (0.0, 0), (0.7, 1))
        flap(p, min(t, 0.64), 44 * k + 26 * (1 - k), -30 * k + 14 * (1 - k), 3)
        fold(p, 0.55 * fall * (1 - 0.7 * lie))
        p.turn("wing.L", x=-34 * fall)
        p.move("root", 0, 0, -0.42 * fall + 0.02 * thud)
        p.turn("root", z=105 * fall)
        p.turn("body", y=26 * math.sin(math.pi * fall), x=30 * math.sin(math.pi * fall * 0.9) + 8 * lie)
        p.turn("belly", y=-12 * fall + 5 * thud)
        p.turn("head", y=22 * fall)
        p.size("young", 1 - 0.35 * lie)
        p.size("young2", 1 - 0.35 * lie)

    def death2(p, t):
        """It rears, the young burst, and the wings close over it like a book."""
        s = t * 1.6 * 0.97 / 1.02      # the view brings it down in 1.02 s (Units.falls, by the old model's clip)
        rear = ease(s, (0, 0), (0.28, 1, "out"), (0.7, 0))
        fall = ease(s, (0.25, 0), (1.0, 1, "in"))
        burst = ease(s, (0.12, 1), (0.22, 1.5), (0.27, 0.02, "line"), (1.5, 0.02))
        flap(p, min(t, 0.64), 30 * (1 - fall) + 8, -20 * (1 - fall), 3)
        fold(p, ease(s, (0.2, 0), (0.9, 1)))
        thud = settle(s, 1.0, 1, 4, 6)
        p.move("root", -0.15 * fall, 0, 0.12 * rear - 0.42 * fall + 0.02 * thud)
        p.turn("body", y=-42 * rear + 12 * fall, x=16 * fall)
        p.turn("belly", y=26 * rear - 10 * fall)
        p.turn("head", y=-14 * rear + 24 * fall)
        for b in ("young", "young2", "shot"):
            p.size(b, burst)

    m.clip("idle", 3.2, idle, True, trail(True))
    m.clip("walk", 1.2, walk, True, trail(True))
    m.clip("attack", 1.2, attack, False, trail(False), hit=0.34)
    m.clip("death", 1.6, death, False, trail(False))
    m.clip("death2", 1.6, death2, False, trail(False))
