"""The caterpillar humps along the upper bough, there and back. When somebody is being woven the shuttle flies, the threads change, and
something behind the cloth presses against it, and glows."""
import math

from model import ease, settle, wave


def clips(m):
    import loom as L

    def moth(p, k):
        p.size("moth", max(k, 0.001))

    def crawl(p, x, turned, hump):
        """x: how far along; turned: 0 looks along +x, 1 back; hump: a wave of its back, in turns."""
        p.move("crawler", x, 0, 0)
        p.turn("crawler", z=180 * turned)
        for i in range(L.SEGS):
            a = math.sin(2 * math.pi * (hump - i * 0.20))
            p.move(f"seg{i}", 0.020 * math.cos(2 * math.pi * (hump - i * 0.20)), 0, 0.055 * max(a, 0))

    def sway(p, t, k=1.0):
        for n, q in (("L", -1), ("R", 1)):
            p.turn(f"top{n}", x=0.8 * k * wave(t, 1), y=0.9 * k * wave(t, 2, 0.1))
            p.turn(f"twig{n}", x=5 * wave(t, 2, 0.2), y=q * 4 * wave(t, 2, 0.4))
        p.move("train", 0, 0, 0)

    def idle(p, t):
        """There, a look down at its work, back again."""
        sway(p, t)
        x = ease(t, (0.02, -0.28), (0.34, 0.62), (0.52, 0.62), (0.86, -0.28))
        turned = ease(t, (0.44, 0), (0.52, 1), (0.92, 1), (1.0, 2))
        go = 5 * ease(t, (0.02, 0), (0.34, 1, "line")) + 5 * ease(t, (0.52, 0), (0.86, 1, "line"))
        crawl(p, x, turned, go)
        peek = ease(t, (0.35, 0), (0.38, 1), (0.43, 1), (0.45, 0))
        p.turn(f"seg{L.SEGS - 1}", y=36 * peek, x=12 * wave(t, 8) * peek)
        p.turn("cloth", x=1.2 * wave(t, 2, 0.3))
        p.move("bulge", 0, -0.02 * wave(t, 2), 0)
        p.size("glow", 0.3)
        moth(p, 0)

    def work(p, t):
        """Four throws, to and fro; after each the threads change and the cloth jerks. Twice a knee or a fist shows in it."""
        sway(p, t, 1.4)
        n = 4
        k = t * n
        i, u = int(k + 1e-6) % n, k % 1.0
        out = ease(u, (0.06, 0), (0.42, 1, "line"))
        x = (out if i % 2 == 0 else 1 - out) * 1.20
        p.move("shuttle", x, -0.03 * math.sin(math.pi * out), 0).turn("shuttle", x=720 * out)
        beat = ease(u, (0, 0), (0.50, 0), (0.58, 1, "in"), (0.72, 0), (1, 0))
        flip = ease(u, (0.60, 0), (0.85, 1))
        a = (-1) ** i * (1 - 2 * flip)
        p.turn("threadA", x=3.2 * a).turn("threadB", x=-3.2 * a)
        p.move("roll", 0, 0, -0.03 * beat).turn("roll", x=-90 * t * 4)
        p.turn("cloth", x=2.0 * beat)
        p.move("bough", 0, 0, -0.025 * beat)
        push = ease(t, (0.05, 0), (0.25, 1, "out"), (0.34, 0.75), (0.42, 0.95), (0.50, 0), (0.55, 0), (0.72, 1.15, "out"), (0.84, 0.9), (0.95, 0))
        side = ease(t, (0, 0.10), (0.48, 0.10), (0.55, -0.12), (0.97, -0.12), (1, 0.10))
        p.move("bulge", side * min(push, 1), -0.36 * push, 0.10 * math.sin(2 * math.pi * 3 * t) * push)
        p.size("bulge", 1 + 0.10 * push)
        p.size("glow", 0.4 + 1.0 * push)
        crawl(p, 0.20 + 0.10 * wave(t, 1), 0.0, 4 * t)
        p.turn(f"seg{L.SEGS - 1}", y=14 + 16 * beat)
        moth(p, 0)

    def death(p, t):
        """The saplings spring apart, the cloth tears off and sinks; out of the caterpillar comes a moth and flies away."""
        s = t * 2.4
        spring = ease(s, (0.05, 0), (0.30, 1, "out")) + 0.25 * settle(s, 0.30, 1, 3.5, 5)
        fall = ease(s, (0.55, 0), (1.55, 1, "in"))
        j = settle(s, 1.55, 1, 4, 6)
        for n, q in (("L", -1), ("R", 1)):
            p.turn(f"tree{n}", y=q * (9 * spring + 58 * fall + 2 * j), x=-18 * fall)
            p.turn(f"top{n}", y=q * (16 * spring + 10 * fall + 4 * j), x=-14 * fall)
            p.turn(f"twig{n}", y=q * 30 * fall)
        drop = ease(s, (0.18, 0), (0.80, 1, "in"))
        b = settle(s, 0.80, 1, 5, 7)
        p.move("bough", 0.10 * drop, 0.55 * drop, -1.86 * drop + 0.05 * b).turn("bough", z=9 * drop, y=3 * b)
        p.move("roll", 0, 0.05 * drop, -0.48 * ease(s, (0.25, 0), (0.70, 1, "in")))
        p.turn("cloth", x=-58 * drop).move("cloth", 0, 0.05 * drop, -0.44 * drop)
        p.move("bulge", 0, -0.10 * math.sin(math.pi * drop), 0)
        for n in ("threadA", "threadB"):
            p.size(n, (1, 1, max(0.05, 1 - 1.2 * ease(s, (0.05, 0), (0.35, 1, "out")))))
        p.move("shuttle", 0.35 * drop, -0.75 * drop, -1.35 * drop).turn("shuttle", z=130 * drop)
        change = ease(s, (0.10, 0), (0.45, 1))
        for i in range(L.SEGS):
            p.size(f"seg{i}", max(0.001, 1 - change)).move(f"seg{i}", -0.15 * (i - (L.SEGS - 1) / 2) * change, 0, 0)
        up = ease(s, (0.35, 0), (2.1, 1, "in"))
        p.size("moth", ease(s, (0.25, 0.001), (0.50, 1.25, "out"), (0.60, 1.0), (1.9, 1.0), (2.3, 0.001)))
        p.move("moth", 1.5 * up + 0.18 * math.sin(s * 9) * (up > 0), -1.0 * up, 1.9 * up + 0.10 * math.sin(s * 14))
        flap = math.sin(s * 26)
        for q, n in ((1, "L"), (-1, "R")):
            p.turn(f"moth.{n}", x=q * (18 + 48 * flap))
        p.size("glow", max(0.8 * (1 - drop), 0.001))
    m.clip("idle", 9.0, idle, True)
    m.clip("work", 5.2, work, True)
    m.clip("death", 2.4, death, False, fades=[0.5, 2.2])
