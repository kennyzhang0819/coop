"""The hall lives slowly: its heart beats, the crowns sway one after the other, petals fall, and the mole looks out to see who comes.
In `work` the Ark up in the crown beats with its tail, and the mole looks up at it."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m):
    import bloomwood as B
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    banners = [(f"banner.{s}", rest[f"banner.{s}"] + Vector((0, -0.4, -0.9))) for s in "LR"]

    def after(loop, wind=(0, 0, 0)):
        def go(poses, seconds):
            hang(poses, seconds, banners, loop, stiff=60, damp=4, weight=0, wind=wind, limit=20)
        return go

    def beat(p, t, many, big=1.0):
        u = (t * many) % 1.0
        k = math.sin(math.pi * min(u / 0.22, 1)) + 0.6 * math.sin(math.pi * min(max((u - 0.26) / 0.22, 0), 1))
        p.size("heart", (1 + 0.075 * big * k, 1 + 0.075 * big * k, 1 + 0.05 * big * k))

    def sway(p, t, turns=1, big=1.0):
        for q, s in ((-1, "L"), (1, "R")):
            p.turn(f"bough.{s}", y=0.8 * big * wave(t, turns, 0.1 + 0.25 * (q > 0)), x=0.5 * big * wave(t, turns, 0.4))
        for i in range(5):
            k = 1.0 if i < 3 else 2.0
            p.turn(f"crown{i}", x=1.5 * big * k * wave(t, turns, 0.17 * i), y=1.6 * big * k * wave(t, turns, 0.25 + 0.17 * i))
            b = 1 + 0.012 * wave(t, 2 * turns, 0.2 * i)
            p.size(f"crown{i}", (b, b, 1 + 0.022 * wave(t, 2 * turns, 0.2 * i)))
        p.turn("heart", y=2.2 * big * wave(t, 2 * turns), x=1.5 * big * wave(t, turns, 0.3))

    def petals(p, t, turns=1):
        for i, at in enumerate(B.FALL):
            u = (t * turns + i * 0.37) % 1.0
            down = at[2] - 0.10
            p.move(f"fall{i}", 0.26 * math.sin(2 * math.pi * (2 * u + 0.1 * i)) + 0.10 * u * (1 if at[0] > 0 else -1), -0.34 * u + 0.10 * math.sin(6 * math.pi * u), -down * min(u / 0.86, 1))
            p.turn(f"fall{i}", x=38 * math.sin(6 * math.pi * u) * (u < 0.86), y=34 * math.sin(2 * math.pi * (2 * u + 0.3)) * (u < 0.86), z=300 * min(u, 0.86))
            p.size(f"fall{i}", max(0.001, min(1, u / 0.05, (1 - u) / 0.08)))

    def idle(p, t):
        s = t * 12.0
        p.size("ark", 0.001)
        beat(p, t, 9)
        sway(p, t)
        petals(p, t, 2)
        # in, out, left, right, a sniff, and something falls on its nose
        gone = ease(s, (0, 0), (8.6, 0), (8.9, 1, "out"), (10.8, 1), (11.5, 0))
        look = ease(s, (1.0, 0), (1.35, 1), (2.6, 1), (3.0, -1), (4.4, -1), (4.9, 0))
        sniff = ease(s, (5.2, 0), (5.5, 1), (7.0, 1), (7.4, 0)) * (1 + 0.35 * math.sin(s * 15))
        p.move("mole", 0.05 * look, 0.50 * gone - 0.05 * abs(look), -0.05 * gone + 0.012 * wave(t, 6))
        p.turn("mole", x=-7 * sniff + 8 * gone + 1.5 * wave(t, 6, 0.2), z=27 * look, y=5 * look)
        p.move("paws", 0, 0.50 * ease(s, (0, 0), (8.7, 0), (9.0, 1, "out"), (10.6, 1), (11.2, 0)), 0)

    def work(p, t):
        s = t * 5.0
        beat(p, t, 6, 1.3)
        sway(p, t, 1, 1.3)
        petals(p, t)
        up = ease(s, (0.3, 0), (1.3, 1, "out"), (3.6, 1), (4.5, 0, "in"))
        slap = ease(s, (1.2, 0), (1.7, -0.5), (1.95, 1, "in"), (2.5, -0.6), (2.75, 1, "in"), (3.4, 0))
        p.size("ark", max(0.001, min(1, up * 3)))
        p.move("ark", 0, 0.10 * (1 - up), -1.35 * (1 - up))
        p.turn("ark", x=42 * slap, y=5 * math.sin(s * 2) * up)
        hit = settle(s, 1.95, 1, 2.2, 4) + settle(s, 2.75, 1, 2.2, 4)
        p.turn("crown0", x=5 * hit)
        b = 1 + 0.06 * math.sin(math.pi * up) * (1 - up) + 0.05 * up
        p.size("crown0", (b, b, b - 0.07 * max(hit, 0)))
        for i in (1, 2):
            p.turn(f"crown{i}", y=3 * hit * (1 if i == 1 else -1))
        p.turn("mole", x=-20 * up - 5 * max(hit, 0), z=8 * wave(t, 1))
        p.move("mole", 0, -0.10 * up, 0.05 * up + 0.06 * max(hit, 0))

    def death(p, t):
        """The heart beats once more, goes out and falls; the boughs that held it break apart and the crowns go down with them."""
        s = t * 3.0
        p.size("ark", 0.001)
        sink = ease(s, (1.0, 0), (2.3, 1, "in"))
        last = ease(s, (0, 1), (0.20, 1.22, "out"), (0.50, 0.95), (0.95, 0.80))
        drop = ease(s, (0.55, 0), (1.05, 1, "in"))
        j = settle(s, 1.05, 1, 3, 5)
        p.size("heart", (last, last, last * (1 - 0.12 * max(j, 0))))
        far = ease(s, (0.60, 0), (1.05, 0.75, "line"), (1.6, 1, "out"))
        p.move("heart", 0.10 * far, -2.15 * far, -2.05 * drop + 0.16 * max(j, 0) + 0.55 * sink)
        p.turn("heart", x=38 * drop, z=24 * drop, y=14 * drop)
        p.move("trunk", 0, 0, -0.55 * sink)
        p.turn("trunk", x=-3 * sink)
        for q, n, start in ((-1, "L", 0.50), (1, "R", 0.72)):
            a = ease(s, (start, 0), (start + 0.25, 0.06), (start + 1.0, 1, "in"))
            k = settle(s, start + 1.0, 1, 3, 5)
            p.turn(f"bough.{n}", y=q * (72 * a - 4 * k), x=10 * a, z=q * 8 * a)
            p.turn(f"banner.{n}", x=12 * a)
        for i, start in ((1, 1.45), (2, 1.67), (3, 1.35), (4, 1.55)):
            u = ease(s, (start, 0), (start + 0.35, 1, "out"))
            p.size(f"crown{i}", (1 + 0.10 * u, 1 + 0.10 * u, 1 - 0.25 * u))
            p.turn(f"crown{i}", y=(1 if i in (1, 3) else -1) * 48 * u, x=8 * u)
        u = ease(s, (0.8, 0), (1.9, 1, "in"))
        k = settle(s, 1.9, 1, 3, 5)
        p.turn("back", x=-74 * u + 4 * k, y=7 * u)
        p.turn("crown0", x=62 * u, y=6 * u)
        p.size("crown0", (1 + 0.08 * u, 1 + 0.08 * u, 1 - 0.25 * u))
        out = ease(s, (0.1, 0), (0.3, 1, "out"), (0.75, 1), (0.95, 0))
        away = ease(s, (0.75, 0), (1.0, 1, "in"))
        p.move("mole", 0, -0.12 * out + 0.55 * away, 0.05 * out)
        p.turn("mole", x=-16 * out)
        p.move("paws", 0, 0.5 * away, 0)
        for i, at in enumerate(B.FALL):
            u = ease(s, (0.5 + 0.1 * i, 0), (2.3 + 0.08 * i, 1, "line"))
            p.move(f"fall{i}", 0.5 * math.sin(5 * u + i), -0.5 * u, -(at[2] - 0.08) * u + 0.55 * sink)
            p.turn(f"fall{i}", x=50 * math.sin(14 * u) * (1 - u), y=40 * math.sin(11 * u + 1) * (1 - u))
            p.size(f"fall{i}", 0.001 if s < 0.5 else 1.5)

    m.clip("idle", 12.0, idle, True, after(True, (0.8, 0.3, 0)))
    m.clip("work", 5.0, work, True, after(True, (0.8, 0.3, 0)))
    m.clip("death", 3.0, death, False, after(False), fades=[0.5, 2.7])
