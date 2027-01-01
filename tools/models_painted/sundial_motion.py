"""How the Sundial lives: the snail goes once round in twenty-four seconds, and before it the flowers open and behind it they close. At work
the day is over in four."""
import math

from mathutils import Matrix, Vector

from model import ease, settle, wave


def clips(m):
    import sundial as T
    MID = Vector((0, 0, T.HIGH + 0.005))

    def crawl(p, t, turns=1):
        """Clockwise from the three; its body draws together and stretches as it goes."""
        a = -2 * math.pi * turns * t
        p.put("snail", MID + Vector((T.PATH * math.cos(a), T.PATH * math.sin(a), 0)), Matrix.Rotation(a, 3, "Z"))
        return (90 - math.degrees(a)) / 30 % 12                                         # the hour: 3 when it begins

    def flowers(p, hour, wide=2.2):
        for i in range(12):
            d = (hour - i + 6) % 12 - 6                                                 # hours since its own
            k = ease(d, (-6, 0), (-0.75, 0), (-0.10, 1.12, "out"), (0.2, 1), (wide, 1), (wide + 1.3, 0), (6, 0))
            p.size(f"flower{i}", (0.42 + 0.58 * k, 0.42 + 0.58 * k, 1.05 + 0.15 * (1 - k)))

    def idle(p, t):
        h = crawl(p, t)
        flowers(p, h)
        b = math.sin(2 * math.pi * 24 * t)
        p.size("snail", (1 - 0.02 * b, 1 + 0.06 * b, 1 - 0.03 * b))
        p.turn("horns", x=9 * math.sin(2 * math.pi * 7 * t), z=12 * math.sin(2 * math.pi * 5 * t))
        p.turn("shoot", x=1.5 * wave(t, 4), y=1.5 * wave(t, 5, 0.2))
        p.turn("hand", z=7 * wave(t, 3, 0.1), x=2.5 * wave(t, 6, 0.3))
        for i in range(5):
            p.turn(f"leaf{i}", x=2.0 * wave(t, 6, 0.19 * i), y=2.0 * wave(t, 5, 0.23 * i))

    def work(p, t):
        h = crawl(p, t)
        flowers(p, h, 3.2)
        b = math.sin(2 * math.pi * 8 * t)
        p.size("snail", (1 - 0.04 * b, 1 + 0.14 * b, 1 - 0.06 * b))
        p.turn("horns", x=22 + 6 * b)
        k = 0.5 - 0.5 * math.cos(2 * math.pi * 2 * t)
        p.size("shoot", (1 + 0.04 * k, 1 + 0.04 * k, 1 + 0.13 * k))
        p.turn("hand", z=-14 * math.sin(2 * math.pi * t), x=3 * math.sin(2 * math.pi * 2 * t))
        for i in range(5):
            p.turn(f"leaf{i}", x=3.0 * wave(t, 2, 0.19 * i), y=3.0 * wave(t, 2, 0.23 * i))

    def death(p, t):
        """All hours strike at once; then the flowers shut for good, one after another, the shoot goes down, the stump falls in. The snail draws in its head."""
        s = t * 2.8
        for i in range(12):
            k = ease(s, (0, 0.3), (0.28, 1.15, "out"), (0.50 + 0.07 * i, 1), (0.72 + 0.07 * i, -0.2, "in"))
            low = ease(s, (0.72 + 0.07 * i, 0), (1.2 + 0.07 * i, 1, "in"))
            p.size(f"flower{i}", (0.42 + 0.58 * k, 0.42 + 0.58 * k, 1.1 - 0.35 * low))
            a = math.radians(90 - 30 * i)
            p.turn(f"flower{i}", x=-62 * low * math.sin(a), y=62 * low * math.cos(a))
        crawl(p, 0.0)
        hide = ease(s, (0.20, 0), (0.45, 1))
        p.size("horns", max(0.02, 1 - hide))
        p.size("snail", (1, 1 - 0.28 * hide, 1 - 0.04 * hide))
        fall = ease(s, (0.55, 0), (1.35, 1, "in"))
        j = settle(s, 1.35, 1, 3, 5)
        p.turn("hand", x=40 * fall + 4 * j, y=18 * fall)
        p.turn("shoot", x=52 * fall + 3 * j, y=10 * fall)
        p.size("shoot", 1 - 0.18 * fall)
        sink = ease(s, (1.25, 0), (2.0, 1, "in"))
        p.size("stump", (1 + 0.05 * sink, 1 + 0.05 * sink, 1 - 0.42 * sink))
        p.turn("stump", y=3.5 * sink, x=2.5 * sink)
        for i in range(5):
            w = ease(s, (0.8 + 0.1 * i, 0), (1.9, 1))
            p.turn(f"leaf{i}", x=14 * w * (1 if i % 2 else -1), y=10 * w)
            p.size(f"leaf{i}", (1, 1, 1 - 0.45 * w))

    m.clip("idle", 24.0, idle, True)
    m.clip("work", 4.0, work, True)
    m.clip("death", 2.8, death, False)
