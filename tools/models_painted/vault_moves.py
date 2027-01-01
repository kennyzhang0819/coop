"""How the Vault lives: it ticks, a tooth a second. At work the wheels run, the hands fly round and the light swells."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, wave


def clips(m, flag):
    import vault as T
    OUT = Vector(T.OUT)
    one = 360 / T.TEETH

    def trailing(loop):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=2.6, weight=2.0, wind=(7, 1.0, 1.0), limit=70)
        return after

    def hand(p, n, degrees):
        """Clockwise, as one looks at the dial."""
        p.r[n] = Matrix.Rotation(math.radians(-degrees), 3, OUT) @ p.r[n]

    def train(p, a):
        for i in range(4):
            p.turn(f"wheel{i}", z=a if i % 2 else -a)

    def tick(x):
        """Whole numbers with a jerk and a small rebound between them."""
        k = math.floor(x + 1e-6)
        return k + ease(x - k, (0, 0), (0.80, 0), (0.90, 1.10, "out"), (1.0, 1))

    def idle(p, t):
        """Sixteen seconds, one turn of every wheel."""
        p.size("spring", 0.02)
        n = tick(t * T.TEETH)
        train(p, one * n)
        hand(p, "minute", one * n)
        hand(p, "hour", -52)
        p.turn("crown", x=0)
        p.turn("balance", z=40 * math.sin(2 * math.pi * 16 * t))
        b = 0.5 + 0.5 * math.cos(2 * math.pi * 16 * t)
        p.size("core", (1 + 0.05 * b, 1 + 0.05 * b, 1 + 0.07 * b))
        p.turn("core", z=360 * t)
        p.turn("lid", x=0.5 * wave(t, 2))

    def work(p, t):
        p.size("spring", 0.02)
        train(p, 360 * t)
        hand(p, "minute", 360 * 3 * t)
        hand(p, "hour", -52 + 360 * t)
        p.turn("crown", x=360 * t)
        p.turn("balance", z=75 * math.sin(2 * math.pi * 6 * t))
        b = 0.5 + 0.5 * math.sin(2 * math.pi * 3 * t)
        p.size("core", (1.14 + 0.16 * b, 1.14 + 0.16 * b, 1.20 + 0.22 * b))
        p.move("core", 0, 0, 0.06 + 0.04 * b)
        p.turn("core", z=720 * t)
        p.turn("lid", x=1.0 * math.sin(2 * math.pi * 6 * t))

    def death(p, t):
        """The works run away, the mainspring leaps out, the light goes, and the lid falls shut."""
        s = t * 2.6
        run = ease(s, (0, 0), (0.9, 1, "in"), (1.3, 1.1, "out"))
        train(p, 620 * run)
        hand(p, "minute", 1500 * run)
        hand(p, "hour", -52 + 700 * run)
        p.turn("balance", z=300 * run)
        leap = ease(s, (0.55, 0), (0.75, 1, "out"))
        j = settle(s, 0.75, 1, 4, 3)
        p.size("spring", (max(0.02, leap), max(0.02, leap), max(0.02, leap * (1.25 + 0.5 * j) * (1 - 0.66 * ease(s, (1.20, 0), (1.50, 1, "in"))))))
        p.move("spring", 0, 0, 0.16 * leap)
        for i in range(4):
            a = math.radians(T.WHEELS[i][0])
            u = ease(s, (0.55, 0), (1.15 + 0.06 * i, 1))
            p.move(f"wheel{i}", 0.20 * u * math.cos(a), 0.20 * u * math.sin(a), 0.45 * math.sin(math.pi * u) + 0.04 * u)
            p.turn(f"wheel{i}", x=(18 if i < 2 else -18) * u, y=(14 if i in (0, 3) else -14) * u)
        glow = ease(s, (0, 1), (0.45, 1.5), (0.55, 1.7), (0.62, 0.02, "out"))
        p.size("core", max(0.02, glow))
        shut = ease(s, (0.95, 0), (1.50, 1, "in"))
        k = settle(s, 1.50, 1, 4, 5)
        p.turn("lid", x=62 * shut - 4 * k)
        sink = ease(s, (1.50, 0), (1.9, 1))
        p.turn("house", x=2.5 * sink, y=-2.5 * sink)
        p.move("house", 0, 0, -0.05 * sink)

    m.clip("idle", 16.0, idle, True, trailing(True))
    m.clip("work", 4.0, work, True, trailing(True))
    m.clip("death", 2.6, death, False, trailing(False))
