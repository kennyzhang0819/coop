"""The berry turns and its light goes up and down; the caterpillar inches on and back, lifts its head and looks. In `work` it goes
round faster, rears up, and the whole cage swells with the light."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m):
    import lattice as B
    from shapes import norm
    N = B.SEG
    rad = (0.165, 0.165, 0.180, 0.182, 0.172, 0.150, 0.110)
    at = lambda u, out: Vector(tuple(B.trail(u, out)))

    def crawl(p, along, lift, rear=0.0, nod=0.0, side=0.0):
        """along: how far on its way, lift(i): how high ring i is raised, rear: how far the front stands up."""
        for i in range(N):
            u = 1 - i / (N - 1) * 0.86
            d = rad[i] * 0.80 + 0.03
            up = max(0.0, 1 - i / 3.0) ** 1.5 * rear
            here = at(u + along(i), d + lift(i) + up) - at(u, d)
            here += Vector((side * max(0, 1 - i / 3.0), 0, 0.25 * up))
            p.move(f"cat{i}", here.x, here.y, here.z)
        n = B.norm(B.trail(1, 1.0) - B.trail(1, 0.0))
        p.turn("cat0", x=-nod * float(n[1]) * -1, y=nod * float(n[0]), z=side * 120)

    def husks(p, t, big):
        for i, a in enumerate((-128, -48, 18, 82, 160)):
            a = math.radians(a)
            k = big * wave(t, 2, 0.2 * i)
            p.turn(f"husk{i}", x=-math.sin(a) * k, y=math.cos(a) * k)

    def idle(p, t):
        s = t * 10.0
        p.size("fly", 0.001)
        b = 0.5 + 0.5 * wave(t, 3)
        p.size("berry", 1 + 0.030 * b)
        p.turn("berry", z=14 * wave(t, 1))
        p.size("cage", (1 + 0.008 * b, 1 + 0.008 * b, 1 + 0.006 * b))
        husks(p, t, 2.5)
        go = ease(s, (0.5, 0), (3.5, 1, "line"), (6.0, 1), (9.5, 0, "line"))
        rear = ease(s, (3.6, 0), (4.3, 1, "out"), (5.4, 1), (6.0, 0))
        move = ease(s, (0.4, 0), (0.8, 1), (3.3, 1), (3.6, 0), (5.9, 0), (6.3, 1), (9.3, 1), (9.7, 0))
        ph = lambda i: 2 * math.pi * (s * 0.8 + i / 5.0)
        crawl(p, lambda i: 0.10 * go - 0.05 + 0.020 * math.sin(ph(i)) * move, lambda i: 0.055 * max(0, math.sin(ph(i) + 1.2)) * move, 0.17 * rear, 14 * rear, 0.10 * rear * math.sin(s * 2.4))

    def work(p, t):
        p.size("fly", 0.001)
        b = 0.5 + 0.5 * wave(t, 2)
        p.size("berry", 1 + 0.085 * b)
        p.turn("berry", z=360 * t)
        p.size("cage", (1 + 0.030 * b, 1 + 0.030 * b, 1 + 0.018 * b))
        husks(p, t, 5)
        ph = lambda i: 2 * math.pi * (2 * t + i / 5.0)
        rear = 0.5 + 0.5 * wave(t, 1, -0.25)
        crawl(p, lambda i: 0.025 * math.sin(ph(i)), lambda i: 0.06 * max(0, math.sin(ph(i) + 1.2)), 0.20 * rear, 16 * rear, 0.13 * rear * wave(t, 2))

    def death(p, t):
        """The light goes out, the lace gives way, and a butterfly rises from it."""
        s = t * 2.6
        out = ease(s, (0, 1), (0.25, 1.14, "out"), (1.05, 0.34, "in"))
        p.size("berry", (out, out, out * 0.9))
        down = ease(s, (0.55, 0), (1.45, 1, "in"))
        j = settle(s, 1.45, 1, 3, 5)
        p.move("berry", 0, 0, -0.62 * down)
        p.size("cage", (1 + 0.16 * down, 1 + 0.16 * down, 1 - 0.74 * down + 0.04 * max(j, 0)))
        p.turn("cage", z=32 * down, x=7 * down, y=-5 * down)
        for i, a in enumerate((-128, -48, 18, 82, 160)):
            a = math.radians(a)
            k = ease(s, (0.6 + 0.08 * i, 0), (1.35 + 0.08 * i, 1, "in"))
            d = 46 * k
            p.turn(f"husk{i}", x=-math.sin(a) * d, y=math.cos(a) * d)
            p.size(f"husk{i}", (1, 1, 1 - 0.25 * k))
        # it curls up, and is another
        curl = ease(s, (0.0, 0), (0.40, 1, "in"))
        mid = at(0.55, 0.20)
        for i in range(N):
            u = 1 - i / (N - 1) * 0.86
            here = (mid - at(u, rad[i] * 0.80 + 0.03)) * curl
            p.move(f"cat{i}", here.x, here.y, here.z)
            p.size(f"cat{i}", max(0.001, ease(s, (0.30, 1), (0.52, 0.001))))
        born = ease(s, (0.42, 0), (0.75, 1.25, "out"))
        rise = ease(s, (0.55, 0), (2.5, 1, "line"))
        flap = math.sin(2 * math.pi * 5 * s)
        p.size("fly", max(0.001, born * ease(s, (2.1, 1), (2.5, 0.001))))
        p.move("fly", 0.35 * math.sin(3.4 * rise) + 0.5 * rise, -0.25 * math.sin(2.5 * rise), 2.3 * rise + 0.10 * flap)
        p.turn("fly", x=38, z=-40 * rise)
        for q, n in ((1, "L"), (-1, "R")):
            p.turn(f"flap.{n}", y=-q * (22 + 46 * flap))

    m.clip("idle", 10.0, idle, True)
    m.clip("work", 4.0, work, True)
    m.clip("death", 2.6, death, False, fades=[0.6, 2.2])
