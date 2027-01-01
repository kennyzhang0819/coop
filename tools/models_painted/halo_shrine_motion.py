"""How the Halo Shrine lives: the owl sleeps, opens one eye, then both, turns its head nearly all the way round and sleeps again; the halo turns
petal by petal like a breath going round."""
import math

from mathutils import Matrix, Vector

from model import ease, settle, wave


def clips(m):
    import halo_shrine as T
    n = T.RAYS
    axis = Vector(T.N)

    def ray(p, i, k):
        """By degrees toward the one who looks, out of the plane of the halo."""
        a = T.turned(i)
        d = Vector(T.X) * math.sin(a) + Vector(T.U) * math.cos(a)
        p.r[f"ray{i}"] = Matrix.Rotation(math.radians(k), 3, d.cross(axis)) @ p.r[f"ray{i}"]

    def eyes(p, l, r):
        """0 shut, 1 open: the lid goes up under the brow."""
        for s, k in (("L", l), ("R", r)):
            p.size(f"lid{s}", (1, 1, max(0.10, 1 - 0.90 * k)))
            p.size(f"eye{s}", 0.80 + 0.20 * k)

    def idle(p, t):
        s = t * 14
        b = wave(t, 4)
        p.size("owl", (1 + 0.022 * b, 1 + 0.022 * b, 1 + 0.012 * b))
        for i in range(n):
            ray(p, i, 5 + 9 * max(0.0, math.cos(2 * math.pi * (2 * t - i / n))) ** 3)
        p.size("light", 1 + 0.06 * b)
        one = ease(s, (4.0, 0), (4.25, 0.75, "out"), (5.0, 0.75), (5.2, 1), (10.3, 1), (10.9, 0))
        two = ease(s, (5.0, 0), (5.2, 1, "out"), (10.6, 1), (11.3, 0))
        blink = 1 - max(0.0, 1 - abs(s - 7.3) / 0.11)
        eyes(p, one * blink, two * blink)
        nod = ease(s, (0, 1), (4.0, 1), (5.2, 0), (11.0, 0), (12.6, 1), (14, 1))
        turn = ease(s, (5.5, 0), (6.1, 62), (7.0, 62), (7.9, -150), (8.9, -150), (9.6, 8), (9.9, 0))
        p.turn("head", z=turn)
        p.turn("head", x=9 * nod + 2 * b * nod, y=7 * nod)
        for k, q in (("L", 1), ("R", -1)):
            p.turn(f"stole{k}", x=2.5 * wave(t, 3, 0.1 * q), y=2.0 * q * wave(t, 4, 0.2))
            f = ease(s, (9.9, 0), (10.1, 1), (10.25, 0.2), (10.4, 1), (10.8, 0))
            p.turn(f"wing{k}", y=-24 * q * f)

    def work(p, t):
        """What the thorns learn here: to go out and to be elsewhere. The owl shuts like an eye, and comes again."""
        s = t * 4
        gone = ease(s, (0.5, 0), (0.75, 1, "in"), (1.35, 1), (1.55, -0.12, "out"), (1.75, 0))
        k = max(0.02, 1 - gone)
        p.size("owl", (k, k, k if gone > 0 else 1 - 0.6 * gone))
        eyes(p, 1, 1)
        p.turn("head", z=ease(s, (1.9, 0), (2.2, 48), (2.7, 48), (3.1, -48), (3.5, -48), (3.9, 0)))
        shut = ease(s, (0.35, 0), (0.75, 1), (1.3, 1), (1.6, -0.25, "out"), (2.0, 0))
        for i in range(n):
            ray(p, i, 5 + 9 * max(0.0, math.cos(2 * math.pi * (t - i / n))) ** 3 * (1 - abs(shut)) + 62 * shut)
        p.size("light", 1 + 0.3 * shut)
        for q, j in (("L", 1), ("R", -1)):
            p.turn(f"stole{q}", x=-7 * shut, y=3 * j * wave(t, 2))

    def death(p, t):
        """The halo shuts over the light; the owl wakes, looks round and is away; then the petals fall one by one and the snag breaks down."""
        s = t * 3.0
        open_ = ease(s, (0.10, 0), (0.25, 1))
        eyes(p, open_, open_)
        p.turn("head", z=ease(s, (0.3, 0), (0.45, 40), (0.6, -30), (0.72, 0)))
        up = ease(s, (0.80, 0), (2.0, 1, "in"))
        crouch = ease(s, (0.55, 0), (0.75, 1), (0.9, 0))
        p.move("owl", 1.1 * up, -0.5 * up + 0.2 * math.sin(3 * up), 2.6 * up ** 0.8)
        beat = math.sin(2 * math.pi * 5.5 * s) * ease(s, (0.75, 0), (0.9, 1))
        for q, j in (("L", 1), ("R", -1)):
            p.turn(f"wing{q}", y=-(70 + 48 * beat) * j * ease(s, (0.70, 0), (0.88, 1)))
            p.size(f"wing{q}", 1 + 0.9 * ease(s, (0.70, 0), (0.95, 1)))
        far = max(0.02, 1 - ease(s, (1.75, 0), (2.25, 1)))
        p.size("owl", (far, far, far * (1 - 0.14 * crouch)))
        out = ease(s, (0.0, 1), (0.25, 1.25), (0.7, 0.02))
        p.size("light", out)
        for i in range(n):
            j = (i * 5) % n * 1.3
            w = ease(s, (0.55 + 0.045 * j, 0), (1.25 + 0.045 * j, 1, "in"))
            ray(p, i, 5 + 40 * ease(s, (0.1, 0), (0.6, 1)) + 75 * w)
            p.move(f"ray{i}", 0, -0.35 * w, -0.55 * w)
            p.size(f"ray{i}", 1 - 0.25 * w)
        fall = ease(s, (1.35, 0), (2.15, 1, "in"))
        j = settle(s, 2.15, 1, 3, 5)
        p.turn("halo", x=42 * fall + 3 * j)
        p.move("halo", 0, -0.20 * fall, -0.60 * fall)
        p.size("snag", (1 + 0.08 * fall, 1 + 0.08 * fall, 1 - 0.50 * fall - 0.02 * j))
        for q, k in (("L", 1), ("R", -1)):
            p.turn(f"stole{q}", y=-16 * k * fall, x=-22 * fall)

    m.clip("idle", 14.0, idle, True)
    m.clip("work", 4.0, work, True)
    m.clip("death", 3.0, death, False)
