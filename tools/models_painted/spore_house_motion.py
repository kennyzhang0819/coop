"""The mushroom breathes, slowly when nobody works, in time with the blows when somebody does; the beetle leans on his hammer, turns
the blade over, looks up, and in `work` strikes four times a round, hop and all."""
import math

from model import ease, settle, wave


def clips(m):
    import spore_house as B
    yaw = math.radians(B.YAW)

    def own(p, bone, roll=0.0, pitch=0.0, turn=0.0):
        """About the smith's own axes: + pitch nods him forward."""
        p.turn(bone, x=math.cos(yaw) * roll - math.sin(yaw) * pitch, y=math.sin(yaw) * roll + math.cos(yaw) * pitch, z=turn)

    def go(p, bone, x=0.0, y=0.0, z=0.0):
        p.move(bone, math.cos(yaw) * x - math.sin(yaw) * y, math.sin(yaw) * x + math.cos(yaw) * y, z)

    def bellows(p, b):
        """b from -1, pressed out, to 1, full."""
        p.size("cap", (1 - 0.035 * b, 1 - 0.035 * b, 1 + 0.10 * b))
        p.move("cap", 0, 0, 0.05 * b)
        p.size("neck", (1 + 0.03 * b, 1 + 0.03 * b, 1))

    def small(p, t, turns):
        for i, n in enumerate(("l", "r")):
            p.size(f"cap{n}", (1, 1, 1 + 0.05 * wave(t, turns, 0.3 + 0.3 * i)))
            p.turn(f"cap{n}", x=2 * wave(t, turns, 0.2 * i), y=2 * wave(t, turns, 0.5 * i))

    def float_(p, t, turns, big=1.0):
        for i, at in enumerate(B.SPORES):
            u = (t * turns + i / len(B.SPORES)) % 1.0
            out = at - B.BIGCAP
            p.move(f"spore{i}", 0.9 * out[0] * u + 0.10 * math.sin(6 * u + i), 0.5 * out[1] * u, 0.9 * u - 0.15 * math.sin(math.pi * u))
            p.size(f"spore{i}", max(0.001, big * math.sin(math.pi * min(u * 1.1, 1)) ** 0.7))

    def still(p):
        for s in "LR":
            p.size(f"wing.{s}", 0.001)

    def idle(p, t):
        s = t * 9.0
        still(p)
        bellows(p, wave(t, 3))
        small(p, t, 3)
        float_(p, t, 2, 0.8)
        p.size("glow", 0.6 + 0.3 * wave(t, 3))
        p.size("spark", 0.001)
        b = wave(t, 3, 0.1)
        look = ease(s, (1.0, 0), (1.4, 1), (2.6, 1), (3.0, 0))           # up at the cap
        poke = ease(s, (4.0, 0), (4.5, 1), (5.0, 0.6), (5.3, 1), (5.8, 0))           # turns the blade over
        tap = ease(s, (6.4, 0), (6.9, 1), (7.05, -0.12, "in"), (7.4, 0.5), (7.55, -0.12, "in"), (8.1, 0))
        p.size("smith", (1 + 0.012 * b, 1 + 0.012 * b, 1 + 0.018 * b))
        own(p, "smith", pitch=4 + 7 * poke - 6 * look)
        own(p, "smithhead", pitch=-16 * look + 10 * poke, turn=-24 * look, roll=5 * look)
        own(p, "arm", pitch=32 - 46 * tap, roll=-4)
        own(p, "other", pitch=-6 + 12 * poke)
        p.turn("blade", x=150 * ease(s, (4.5, 0), (4.95, 1)) + 210 * ease(s, (5.0, 0), (5.35, 1)))
        p.move("blade", 0, 0, 0.14 * math.sin(math.pi * ease(s, (4.45, 0), (5.4, 1, "line"))))
        nip = ease(s, (2.9, 0), (3.1, 1), (3.3, 0), (3.5, 1), (3.7, 0))
        for q, n in ((1, "L"), (-1, "R")):
            p.turn(f"jaw.{n}", z=q * 9 * nip)

    def work(p, t):
        still(p)
        u = (t * 4) % 1.0
        hit = 0.62
        swing = ease(u, (0, 0), (0.36, 1, "out"), (0.50, 1), (hit, -0.42, "in"), (0.72, -0.30), (1, 0))
        since = (u - hit) % 1.0
        ring = settle(since * 0.8, 0, 1, 7, 7)
        bellows(p, 1.0 * math.sin(2 * math.pi * (u - 0.35)))
        small(p, t, 4)
        float_(p, t, 2, 1.25)
        p.size("glow", 1.0 + 0.5 * math.sin(2 * math.pi * (u - 0.35)))
        p.size("spark", ease(since, (0, 1), (0.16, 0.9), (0.24, 0.001), (1, 0.001)))
        hop = ease(u, (0.10, 0), (0.42, 1, "out"), (hit, 0, "in"))
        go(p, "smithy", x=0.0, z=0.05 * hop)
        own(p, "smith", pitch=6 - 13 * max(swing, 0) - 30 * min(swing, 0))
        own(p, "smithhead", pitch=4 * swing + 6)
        own(p, "arm", pitch=14 - 88 * max(swing, 0) - 30 * min(swing, 0))
        p.move("anvil", 0, 0, -0.012 * max(ring, 0))
        p.move("blade", 0, 0, 0.05 * max(ring, 0))
        p.turn("blade", x=7 * ring)
        p.turn("tub", y=2.5 * ring)
        for q, n in ((1, "L"), (-1, "R")):
            p.turn(f"case.{n}", z=-q * 6 * max(swing, 0))

    def death(p, t):
        """One breath too many: the cap bursts out its spores and folds down over the foot; the beetle flies."""
        s = t * 2.6
        full = ease(s, (0, 0), (0.40, 1, "out"), (0.55, -0.8, "in"), (0.9, 0))
        p.size("spark", 0.001)
        p.size("glow", ease(s, (0, 1), (0.4, 1.8), (0.9, 0.001)))
        sag = ease(s, (0.55, 0), (1.55, 1, "in"))
        j = settle(s, 1.55, 1, 3, 5)
        p.size("neck", (1 + 0.28 * sag, 1 + 0.28 * sag, 1 - 0.80 * sag))
        p.size("foot", (1 + 0.10 * sag, 1 + 0.10 * sag, 1 - 0.42 * sag))
        p.turn("neck", x=-16 * sag)
        p.size("cap", ((1 - 0.06 * full) * (1 + 0.16 * sag), (1 - 0.06 * full) * (1 + 0.16 * sag), (1 + 0.28 * full) * (1 + 1.7 * sag) * (1 - 0.10 * max(j, 0))))
        p.turn("cap", x=-10 * sag + 3 * j, y=9 * sag)
        for i, n in enumerate(("l", "r")):
            k = ease(s, (0.8 + 0.25 * i, 0), (1.5 + 0.25 * i, 1, "in"))
            p.turn(f"foot{n}", y=(-64 if i == 0 else 66) * k, x=-14 * k)
            p.size(f"cap{n}", (1, 1, 1 - 0.25 * k))
        for i, at in enumerate(B.SPORES):
            u = ease(s, (0.48 + 0.03 * i, 0), (2.3, 1, "out"))
            out = at - B.BIGCAP
            p.move(f"spore{i}", 1.3 * out[0] * u, 1.3 * out[1] * u, 0.7 * u - 0.9 * u * u)
            p.size(f"spore{i}", max(0.001, 2.2 * math.sin(math.pi * min(max(u, 0), 1)) ** 0.6))
        fall = ease(s, (0.9, 0), (1.4, 1, "in"))
        p.turn("anvil", y=-58 * fall, x=12 * fall)
        p.turn("tub", y=-50 * fall)
        up = ease(s, (0.35, 0), (1.5, 1, "in"))
        open_ = ease(s, (0.10, 0), (0.30, 1, "out"))
        beat = math.sin(s * 42)
        go(p, "smithy", x=-0.7 * up, y=0.9 * up, z=0.12 * open_ * (1 - up) + 2.9 * up)
        own(p, "smithy", pitch=34 * up, turn=-70 * up)
        own(p, "legs", pitch=40 * up)
        own(p, "arm", pitch=32 * open_)
        for q, n in ((1, "L"), (-1, "R")):
            own(p, f"case.{n}", roll=q * 62 * open_, pitch=-30 * open_)
            p.size(f"wing.{n}", max(0.001, open_))
            own(p, f"wing.{n}", roll=q * 34 * beat * open_)
        p.size("smithy", ease(s, (1.25, 1), (1.55, 0.001)))

    m.clip("idle", 9.0, idle, True)
    m.clip("work", 4.0, work, True)
    m.clip("death", 2.6, death, False, fades=[0.5, 2.3])
