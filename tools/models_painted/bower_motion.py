"""The nursery: the pods breathe, the vines sway, the dormouse sleeps and now and then looks whether all is well. In `work` she is
awake and rocks the large pod with her hands; it swells, opens by a hand's breadth, and closes again."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, wave


def clips(m):
    import bower as B
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def after(loop, wind=(0.7, 0.2, 0), heavy=0):
        def go(poses, seconds):
            n = len(B.VINES)
            hang(poses, seconds, [(f"vine{i}", rest[f"vineb{i}"]) for i in range(n)], loop, stiff=30, damp=3, weight=heavy, wind=wind, limit=40)
            hang(poses, seconds, [(f"vineb{i}", rest[f"vineb{i}"] + Vector((0, 0, -0.4))) for i in range(n)], loop, stiff=22, damp=2.6, weight=heavy, wind=wind, limit=40)
        return go

    def doors(p, i, a):
        for q, s in ((-1, "L"), (1, "R")):
            p.turn(f"door{i}.{s}", y=-q * a, x=-a * 0.35)

    def breathe(p, t, big=1.0):
        for i in range(3):
            b = 0.5 + 0.5 * wave(t, 3 if i != 1 else 2, 0.3 * i)
            doors(p, i, (5 + 5 * b) * big)
            p.size(f"life{i}", (1 + 0.035 * b, 1 + 0.035 * b, 1 + 0.015 * b))

    def asleep(p, t, k, turns):
        """k: 1 curled up, 0 awake."""
        b = wave(t, turns)
        p.turn("mouse", x=10 * k)
        p.size("mouse", (1 + 0.02 * b, 1, 1 + 0.03 * b))
        p.turn("mousehead", x=34 * k + 2 * b * k, z=-10 * k)
        p.move("mousehead", 0, 0.02 * k, -0.11 * k)
        for q, s in ((1, "L"), (-1, "R")):
            p.turn(f"ear.{s}", y=q * 30 * k)

    def eyes(p, k):
        for s in "LR":
            p.size(f"eye.{s}", (1, 1, max(0.08, 1 - k)))

    def idle(p, t):
        s = t * 10.0
        breathe(p, t)
        for i in range(3):
            p.turn(f"pod{i}", y=2.2 * wave(t, 2, 0.25 * i), x=1.4 * wave(t, 1, 0.3 * i))
        up = ease(s, (6.0, 0), (6.5, 1, "out"), (8.6, 1), (9.5, 0))
        look = ease(s, (6.5, 0), (6.8, 1), (7.4, 1), (7.7, -0.8), (8.3, -0.8), (8.6, 0))
        asleep(p, t, 1 - up, 3)
        eyes(p, max(1 - up * 1.2, ease(s, (7.45, 0), (7.52, 1), (7.62, 0))))
        p.turn("mousehead", z=46 * look, x=6 * abs(look))
        flick = ease(s, (3.0, 0), (3.1, 1), (3.25, 0), (3.35, 0.7), (3.5, 0))
        p.turn("ear.L", y=-26 * flick)
        p.turn("tail0", x=4 * wave(t, 2), y=5 * wave(t, 2, 0.1))
        p.turn("tail1", x=7 * wave(t, 2, -0.1), y=9 * wave(t, 2, -0.05) + 14 * ease(s, (6.2, 0), (6.6, 1), (7.4, -0.6), (8.4, 0)))

    def work(p, t):
        s = t * 4.0
        breathe(p, t)
        rock = math.sin(2 * math.pi * 2 * t)
        lag = math.sin(2 * math.pi * (2 * t - 0.12))
        open_ = ease(s, (0.5, 0), (1.3, 1, "out"), (2.7, 1), (3.5, 0))
        p.turn("pod1", y=9 * rock)
        p.turn("pod0", y=4 * lag)
        p.turn("pod2", y=4 * lag)
        doors(p, 1, 26 * open_)
        k = 1 + 0.10 * open_ + 0.03 * math.sin(2 * math.pi * 4 * t)
        p.size("life1", (k, k, 1 + 0.05 * open_))
        p.turn("life1", z=7 * math.sin(2 * math.pi * 4 * t) * open_)
        p.turn("mouse", y=5 * rock, x=14)
        p.turn("mousehead", y=-6 * rock, x=8 + 10 * open_, z=-22)
        eyes(p, ease(s, (1.8, 0), (1.87, 1), (1.97, 0)))
        for q, n in ((1, "L"), (-1, "R")):
            p.turn(f"hand.{n}", x=-26 - 16 * rock * q, y=10 * rock)
        p.turn("tail0", y=10 * lag)
        p.turn("tail1", y=16 * math.sin(2 * math.pi * (2 * t - 0.2)))

    def death(p, t):
        """The lights go out, the pods fall and lie open, the two boughs part, and the dormouse runs."""
        s = t * 2.6
        wake = ease(s, (0, 0), (0.15, 1, "out"))
        leap = ease(s, (0.25, 0), (1.25, 1, "line"))
        asleep(p, t, 1 - wake, 1)
        eyes(p, 1 - wake)
        part = ease(s, (0.55, 0), (1.7, 1, "in"))
        j = settle(s, 1.7, 1, 3, 5)
        for q, n in ((-1, "L"), (1, "R")):
            p.turn(f"bough.{n}", x=-76 * part + 4 * j, y=q * 16 * part, z=-q * 10 * part)
        for i, (at, long, r) in enumerate(B.PODS):
            start = (0.50, 0.30, 0.66)[i]
            p.size(f"life{i}", ease(s, (0, 1), (0.25, 1.12, "out"), (start + 0.25, 0.001, "in")))
            fall = ease(s, (start, 0), (start + 0.45, 1, "in"))
            b = settle(s, start + 0.45, 1, 3, 5)
            doors(p, i, 8 + 52 * ease(s, (start + 0.40, 0), (start + 0.75, 1, "out")))
            place = Vector(tuple(at + (0, 0, 0.16)))
            low = Vector((place.x * 1.02, place.y - 0.05, 0.62 * r / 0.3))
            here = place.lerp(low, fall) + Vector((0, 0, 0.06 * max(b, 0)))
            R = Matrix.Rotation(math.radians(-68 * fall), 3, "X") @ Matrix.Rotation(math.radians((-14, 6, 16)[i] * fall), 3, "Z")
            p.put(f"pod{i}", here, R)
        up = 4 * leap * (1 - leap)
        p.put("mouse", rest["mouse"] + Vector((0.9 * leap, 0.95 * leap, 0.75 * up - 2.35 * leap ** 2)))
        p.turn("mouse", x=-20 * up, z=-140 * ease(s, (0.15, 0), (0.45, 1)))
        p.size("mouse", ease(s, (1.15, 1), (1.3, 0.001)))
        p.turn("tail0", x=-30 * up)
        p.size("bed", (1, 1, 1 - 0.35 * part))

    m.clip("idle", 10.0, idle, True, after(True))
    m.clip("work", 4.0, work, True, after(True))
    m.clip("death", 2.6, death, False, after(False, (0, 0, 0), 9), fades=[0.5, 2.3])
