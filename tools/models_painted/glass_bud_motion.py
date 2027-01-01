"""The bud breathes light and opens by a hair's breadth; the fireflies go round and flash one after the other. At the end the glass
breaks, petal by petal, and they fly off in all directions."""
import math

from mathutils import Matrix, Vector

from model import ease, settle, wave


def clips(m):
    import glass_bud as B
    sep = [math.radians(a) for a in (-132, -48, 18, 90, 162)]

    def petal(p, i, out, twist=0.0):
        a = -math.pi / 2 + 2 * math.pi * (i + 0.15) / B.PETALS
        p.turn(f"petal{i}", x=-math.sin(a) * out, y=math.cos(a) * out, z=twist)

    def fly(p, i, t, beat):
        o, _ = B.orbit(i, 0)
        here, a = B.orbit(i, t)
        d = here - o
        p.move(f"fly{i}", *[float(x) for x in d])
        p.turn(f"fly{i}", z=math.degrees(a - 2 * math.pi * i / B.FLIES))
        for q, s in ((1, "L"), (-1, "R")):
            p.turn(f"wing{i}.{s}", y=-q * 38 * math.sin(2 * math.pi * beat * t + i))

    def idle(p, t):
        b = 0.5 + 0.5 * wave(t, 3)
        p.size("light", 0.94 + 0.12 * b)
        p.turn("bud", z=5 * wave(t, 1), x=1.5 * wave(t, 1, 0.2), y=1.5 * wave(t, 2, 0.4))
        for i in range(B.PETALS):
            petal(p, i, 2.0 + 3.5 * b + 0.8 * wave(t, 3, 0.1 * i))
        for i, a in enumerate(sep):
            k = 3 * wave(t, 2, 0.2 * i)
            p.turn(f"sepal{i}", x=-math.sin(a) * k, y=math.cos(a) * k)
        for i in range(B.FLIES):
            fly(p, i, t, 80)
            u = (t * 4 - i / B.FLIES) % 1.0
            p.size(f"lamp{i}", 0.75 + 0.75 * max(0, math.sin(math.pi * min(u / 0.35, 1))))

    def death(p, t):
        s = t * 2.2
        p.size("light", max(0.001, ease(s, (0, 1), (0.22, 1.25, "out"), (0.55, 0.001, "in"))))
        for i in range(B.PETALS):
            start = 0.25 + 0.07 * ((i * 2) % B.PETALS)
            a = -math.pi / 2 + 2 * math.pi * (i + 0.15) / B.PETALS
            k = ease(s, (start, 0), (start + 0.75, 1, "in"))
            j = settle(s, start + 0.75, 1, 4, 6)
            # falls outward from its foot and lies on its back
            p.turn(f"petal{i}", x=-math.sin(a) * (104 * k - 5 * j), y=math.cos(a) * (104 * k - 5 * j))
            p.move(f"petal{i}", 0.05 * math.cos(a) * k, 0.05 * math.sin(a) * k, -0.16 * k)
            p.size(f"petal{i}", (1 - 0.30 * k, 1 - 0.30 * k, 1 - 0.42 * k))
        for i, a in enumerate(sep):
            k = ease(s, (0.5 + 0.06 * i, 0), (1.3 + 0.06 * i, 1, "in"))
            p.turn(f"sepal{i}", x=-math.sin(a) * 22 * k, y=math.cos(a) * 22 * k)
        for i in range(B.FLIES):
            fly(p, i, 0.10 * s, 40)
            o, a = B.orbit(i, 0)
            u = ease(s, (0.20, 0), (1.5, 1, "in"))
            p.move(f"fly{i}", 1.5 * math.cos(a) * u, 1.5 * math.sin(a) * u, 1.1 * u)
            p.size(f"fly{i}", max(0.001, ease(s, (1.1, 1), (1.6, 0.001))))
            p.size(f"lamp{i}", 1.4)

    m.clip("idle", 10.0, idle, True)
    m.clip("death", 2.2, death, False, fades=[0.4, 2.0])
