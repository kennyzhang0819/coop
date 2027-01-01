"""How the Bomber moves: flying it beats its sails slowly and butts the air; on guard it stands on its tail of fire, nose down, and is a
bow: drawn, loosed, drawn again."""
import math

from mathutils import Matrix, Vector

from men import turn
from model import ease, frame, settle, tear, wave

FLY = (22, 16, 9)                # how far each rib is turned back from the middle, flying
GUARD = (-28, -17, -6)           # and on guard
NOCK = Vector((-0.30, 0, 0.80))  # where the string is drawn to
SLACK = Vector((0.16, 0, 0.80))  # and where it lies when loosed
NOSE = 30


def clips(m, end, angles):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    gap = (end - Vector((end.x, 0, end.z))).length

    def spread(p, f, flap=(0, 0, 0), bend=0.0, sweep=0.0):
        """f: 0 flying, 1 on guard."""
        for i in range(3):
            a = FLY[i] + (GUARD[i] - FLY[i]) * f + sweep * (1 - 0.3 * i) + (bend if i == 0 else 0.3 * bend)
            for s, q in (("L", 1), ("R", -1)):
                p.turn(f"rib{i}.{s}", z=q * a)
                p.turn(f"rib{i}.{s}", x=q * flap[i] if not isinstance(flap[i], tuple) else q * flap[i][0 if q > 0 else 1])

    def rays(p, at, bright=1.0):
        """Both halves of the string go from the bow's ends to a place of the hull."""
        to = p.point("hull", at)
        for s in "LR":
            _, P = p.world(f"ray.{s}")
            d = to - P
            p.to(f"ray.{s}", frame(d, Vector((0, 0, 1))))
            p.size(f"ray.{s}", (d.length / 0.30, bright, bright) if bright > 0.02 else 0.001)

    def dark(p):
        for s in "LR":
            p.size(f"ray.{s}", 0.001)
        p.size("bolt", 0.001)

    def idle(p, t):
        """It treads the air; now and then it lowers its head and shakes its horns."""
        b = wave(t, 2)
        p.move("hull", 0, 0, 0.040 * wave(t, 2, -0.2))
        p.turn("hull", y=2.0 * wave(t, 2, 0.1), x=2.0 * wave(t, 1, 0.2))
        spread(p, 0.12 + 0.05 * wave(t, 2, 0.1), (-11 * b - 3, -13 * wave(t, 2, -0.06) - 3, -14 * wave(t, 2, -0.11) - 3))
        low = ease(t, (0.52, 0), (0.60, 1), (0.84, 1), (0.92, 0))
        shake = math.sin(t * 2 * math.pi * 11) * ease(t, (0.62, 0), (0.66, 1), (0.78, 0))
        p.turn("head", y=17 * low - 2 * wave(t, 2, 0.15), z=9 * shake + 12 * wave(t, 1, 0.1) * (1 - low), x=7 * shake)
        p.turn("rudder", z=7 * wave(t, 1, 0.3))
        dark(p)

    def walk(p, t):
        """Arms laid back, short hard beats, head first."""
        b = wave(t, 1)
        p.move("hull", 0, 0, 0.022 * wave(t, 1, -0.2))
        p.turn("hull", y=5 + 1.5 * wave(t, 1, 0.1), x=1.5 * wave(t, 1, 0.3))
        spread(p, -0.25, (-6 * b - 2, -9 * wave(t, 1, -0.08) - 2, -12 * wave(t, 1, -0.16) - 2))
        p.turn("head", y=-3 + 2.5 * wave(t, 1, 0.2))
        p.turn("rudder", z=5 * wave(t, 1, 0.1))
        dark(p)

    def attack(p, t):
        """A butt of the head, and both boxes let fly."""
        s = t * 0.8
        k = ease(s, (0, 0), (0.05, 0.5), (0.10, 1, "out"), (0.55, 0))
        j = settle(s, 0.08, 1, 4, 7)
        p.move("hull", -0.09 * k, 0, 0.02 * k).turn("hull", y=-5 * k - 1.5 * j)
        p.turn("head", y=20 * ease(s, (0, 0), (0.06, 1, "out"), (0.16, -0.5), (0.40, 0)))
        spread(p, 0.12 - 0.3 * k, (10 * k, 12 * k, 14 * k))
        dark(p)

    def guard(p, draw=1.0, bolt=1.0, kick=0.0, t=0.0, lit=1.0):
        """Standing on its tail over its place. draw: how far the string is back."""
        p.move("hull", 0.10 - 0.10 * kick, 0, 0.16 + 0.025 * wave(t, 1) + 0.05 * kick)
        p.turn("hull", y=NOSE - 5 * kick, x=1.0 * wave(t, 1, 0.3))
        spread(p, 1.0, (5 + 1.5 * wave(t, 1, 0.1), 2 + 2 * wave(t, 1, 0), 2 * wave(t, 1, -0.1)), bend=13 * draw)
        p.turn("head", y=-8 + 2 * wave(t, 1, 0.2))
        nock = SLACK.lerp(NOCK, draw)
        rays(p, nock, lit * (1 + 0.15 * wave(t, 4)))
        p.move("bolt", nock.x + 0.32, 0, 0)
        p.size("bolt", max(bolt, 0.001))

    def s_idle(p, t):
        guard(p, 1.0 + 0.02 * wave(t, 2), 1.0 + 0.05 * wave(t, 4), 0, t)
        p.turn("rudder", z=5 * wave(t, 1, 0.3))

    def s_attack(p, t):
        """Loosed: the arms spring forward and quiver. Then hand over hand it is drawn again, and a new bolt lights up on the rail."""
        s = t * 1.1
        hit = 0.05
        draw = ease(s, (0, 1), (hit, 1.04), (hit + 0.035, -0.18, "in"), (hit + 0.10, 0.10, "out"), (hit + 0.17, 0.0), (0.42, 0.0), (0.58, 0.42), (0.66, 0.42), (0.82, 0.80), (0.89, 0.80), (1.02, 1))
        bolt = ease(s, (0, 1), (hit + 0.015, 1), (hit + 0.03, 0.001), (0.72, 0.001), (0.98, 1.15, "out"), (1.1, 1))
        kick = ease(s, (0, 0), (hit, 0), (hit + 0.05, 1, "out"), (0.45, 0))
        guard(p, draw, bolt, kick, 0)
        q = settle(s, hit + 0.04, 1, 10, 9)
        for side, k in (("L", 1), ("R", -1)):
            p.turn(f"rib0.{side}", z=k * 3.0 * q)
            p.turn(f"rib1.{side}", x=k * 6 * q)

    def set_(p, t):
        """It rears up, throws its arms forward as one opens a shutter, and the string runs from end to end as light."""
        s = t * 2.0
        rear = ease(s, (0, 0), (0.35, 1), (0.75, 0))
        down = ease(s, (0.45, 0), (1.15, 1))
        f = ease(s, (0.25, 0), (0.55, -0.45), (0.95, 1.12, "out"), (1.15, 0.97), (1.3, 1))
        lit = ease(s, (1.15, 0), (1.35, 1))
        draw = ease(s, (1.3, 0), (1.85, 1.0))
        p.move("hull", 0.10 * down - 0.08 * rear, 0, 0.16 * down + 0.08 * rear)
        p.turn("hull", y=-16 * rear + NOSE * down)
        beat = math.sin(s * 13) * ease(s, (0, 1), (1.0, 0))
        spread(p, 0.12 * (1 - f) + f, tuple(-9 * beat * (1 + 0.15 * i) + (5, 2, 0)[i] * down - 3 * (1 - down) for i in range(3)), bend=13 * draw)
        p.turn("head", y=-10 * rear - 8 * down + 14 * ease(s, (0.5, 0), (0.8, 1), (1.1, 0)))
        p.turn("rudder", z=10 * math.sin(s * 6) * (1 - down))
        nock = SLACK.lerp(NOCK, draw)
        rays(p, nock, lit)
        p.move("bolt", nock.x + 0.32, 0, 0)
        p.size("bolt", max(0.001, ease(s, (1.55, 0), (1.9, 1))))

    def crash(f):
        def death(p, t):
            """An arm breaks: it rolls over that side, falls and ploughs in, horns first."""
            s = t * 1.6
            fall = ease(s, (0.05, 0), (0.92, 1, "in"))
            j = settle(s, 0.92, 1, 5, 8)
            fold = ease(s, (0, 0), (0.12, 1, "out"))
            slide = ease(s, (0.92, 0), (1.4, 1, "out"))
            y0 = NOSE * f
            p.move("hull", 0.10 * f * (1 - fall) + 0.35 * slide, 0, 0.16 * f * (1 - fall) - 0.30 * fall + 0.03 * abs(j))
            p.turn("hull", x=(-200 * ease(s, (0.05, 0), (0.85, 1)) - 140 * ease(s, (0.5, 0), (0.95, 1))) + 4 * j, y=y0 * (1 - fall) + 30 * math.sin(math.pi * min(s / 0.95, 1)) + 7 * fall, z=35 * fall)
            spread(p, f * (1 - fold) - 0.2 * fall, ((-14 * fall + 6 * j, -14 * fall + 6 * j), (-12 * fall, -12 * fall), (-8 * fall, -8 * fall)))
            p.turn("rib0.L", z=58 * fold, x=-24 * fold).turn("rib1.L", z=24 * fold)
            p.turn("head", y=16 * fall, z=-14 * slide)
            p.turn("rudder", z=30 * fall)
            dark(p)
        return death
    torn = [{}, {}]

    def burst(f):
        def go(p, t):
            s = t * 1.5
            if s <= 0.02:
                p.turn("hull", y=NOSE * f)
            spread(p, f)
            tear(p, s, torn[int(f)], [("hull", (-0.3, 0.2, 1.9), (160, 40, 90), 0.14, turn(x=160, z=40)), ("head", (2.2, -0.3, 3.0), (100, 420, 130), 0.13, turn(x=70, z=-20)), ("rib0.L", (0.6, 2.0, 3.4), (200, 120, 420), 0.05, turn(x=10, z=60)), ("rib1.L", (-0.7, 1.7, 2.9), (160, 100, 300), 0.05, turn(x=-6, z=100)),
                                      ("rib2.L", (-0.9, 1.6, 2.7), (160, 100, 300), 0.05, turn(x=-6, z=104)), ("rib0.R", (0.3, -2.1, 3.7), (-220, 100, -380), 0.05, turn(x=170, z=-30)), ("rib1.R", (0.25, -2.0, 3.6), (-220, 100, -380), 0.05, turn(x=170, z=-34)), ("rib2.R", (0.2, -2.0, 3.5), (-220, 100, -380), 0.05, turn(x=170, z=-38)),
                                      ("rudder", (-1.9, 0.4, 3.4), (300, 200, 100), 0.03, turn(x=86))])
            dark(p)
        return go

    def burnt(f):
        def go(p, t):
            """The sails go up like paper; only the arms beat on, and it comes down flat."""
            s = t * 1.8
            fall = ease(s, (0.20, 0), (0.95, 1, "in"))
            j = settle(s, 0.95, 1, 5, 8)
            frantic = math.sin(s * 30) * ease(s, (0, 0), (0.1, 1), (0.9, 0.6), (1.0, 0))
            p.move("hull", 0.10 * f * (1 - fall), 0, 0.16 * f * (1 - fall) - 0.31 * fall + 0.03 * abs(j))
            p.turn("hull", y=NOSE * f * (1 - fall) + 14 * math.sin(math.pi * min(s / 0.95, 1)) + 3 * j, x=10 * math.sin(s * 11) * (1 - fall) + 7 * fall, z=-50 * fall)
            lie = ease(s, (0.95, 0), (1.3, 1))
            spread(p, f * (1 - 0.6 * lie), (30 * frantic - 15 * lie, 36 * frantic - 14 * lie, 36 * frantic - 10 * lie))
            k = ease(s, (0.1, 0), (0.95, 1))
            for side in "LR":                                 # the sail shrivels toward the arm
                p.turn(f"rib1.{side}", z=(-1 if side == "L" else 1) * 17 * k).turn(f"rib2.{side}", z=(-1 if side == "L" else 1) * 36 * k)
                p.size(f"rib1.{side}", 1 - 0.30 * k).size(f"rib2.{side}", 1 - 0.45 * k)
            p.turn("head", y=-26 * ease(s, (0, 0), (0.15, 1), (0.8, 0.7), (1.0, 0)) + 20 * lie, z=12 * frantic * 0.5)
            dark(p)
        return go
    m.clip("RESET", 0.1, lambda p, t: idle(p, 0.0), False)
    m.clip("idle", 3.2, idle, True)
    m.clip("walk", 0.8, walk, True)
    m.clip("attack", 0.8, attack, False, hit=0.06)
    m.clip("set", 2.0, set_, False)
    m.clip("s_idle", 2.4, s_idle, True)
    m.clip("s_attack", 1.1, s_attack, False, hit=0.06)
    for pre, f in (("", 0.0), ("s_", 1.0)):
        m.clip(pre + "death", 1.6, crash(f), False)
        m.clip(pre + "death2", 1.5, burst(f), False)
        m.clip(pre + "death3", 1.8, burnt(f), False)
