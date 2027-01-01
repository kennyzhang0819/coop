"""The Puffer Pit: hop, hop, hop, and with each he is larger, till his feet leave the mud; then it all comes out the way it went in, and
the toad is thrown off the bellows by it. He climbs back. He likes his work."""
import math

from model import ease, settle, wave

JUMPS = (0.75, 1.75, 2.75, 3.75)      # when he lands
LONG_, OPEN_ = 0.80, 25.0


def clips(m):
    def press(s):
        """How far the upper board is down, 0 to 1, and how high the toad is over it."""
        down, air = 0.0, 0.0
        for at in JUMPS:
            down = max(down, ease(s, (at - 0.02, 0), (at + 0.10, 1, "out"), (at + 0.22, 1), (at + 0.62, 0)))
            u = (s - (at - 0.36)) / 0.38
            if 0 < u < 1:
                air = math.sin(math.pi * u)
        return down, air

    def idle(p, t):
        s = t * 9.0
        down, air = press(s)
        full = 0.0
        for i, at in enumerate(JUMPS):
            full += 0.25 * ease(s, (at + 0.02, 0), (at + 0.30, 1, "out"))
        burp = ease(s, (5.15, 0), (5.22, 1, "line"), (6.3, 1), (6.6, 0))      # all at once, back through the gut
        full *= 1 - ease(s, (5.15, 0), (6.35, 1, "out"))
        rush = ease(s, (5.15, 0), (5.25, 1), (6.1, 0.8), (6.4, 0))
        fling = ease(s, (5.20, 0), (5.50, 1, "out"), (5.52, 1), (5.85, 0, "in"))
        strain = ease(s, (4.0, 0), (4.4, 1), (5.12, 1), (5.2, 0))
        # bellows
        over = -0.35 * ease(s, (5.18, 0), (5.34, 1, "out"), (5.75, 0))
        ang = OPEN_ * 0.84 * (down if s < 5 else over)
        p.turn("board", y=ang)
        k = math.tan(math.radians(OPEN_ - ang)) / math.tan(math.radians(OPEN_))
        p.size("fold", (1, 1, max(0.08, k)))
        # toad
        a, a0 = math.radians(OPEN_ - ang), math.radians(OPEN_)
        ride = LONG_ * (math.sin(a) - math.sin(a0))
        crouch = max(ease(s, *[q for at in JUMPS for q in ((at - 0.60, 0), (at - 0.40, 1), (at - 0.34, 0))]), 0)
        p.move("toad", LONG_ * (math.cos(a) - math.cos(a0)) + 0.02 * fling, 0, ride + 0.30 * air + 0.55 * fling - 0.030 * crouch)
        p.turn("toad", y=ang * 0.6 - 10 * air - 360 * ease(s, (5.22, 0), (5.84, 1, "line")) * (s < 5.84) + 8 * crouch)
        p.size("toad", (1, 1 + 0.10 * down * (s < 5) + 0.08 * crouch, 1 - 0.14 * down * (s < 5) + 0.10 * air - 0.12 * crouch))
        for q, d in (("tl", 1), ("tr", -1)):
            p.turn(q, y=62 * air + 40 * fling, z=d * 10 * air)
        proud = ease(s, (6.9, 0), (7.2, 1), (8.1, 1), (8.4, 0))
        p.size("throat", (1 + 0.5 * proud * (0.5 + 0.5 * math.sin(s * 14)) + 0.06 * wave(t, 20), 1 + 0.4 * proud * (0.5 + 0.5 * math.sin(s * 14)), 1 + 0.8 * proud * (0.5 + 0.5 * math.sin(s * 14))))
        p.turn("thead", y=-9 * proud, z=14 * ease(s, (4.2, 0), (4.4, 1), (5.0, 1), (5.15, 0)))
        # gut
        for i, lag in enumerate((0.04, 0.12)):
            g = sum(ease(s, (at + lag, 0), (at + lag + 0.10, 1), (at + lag + 0.28, 0)) for at in JUMPS) + 0.8 * rush * (0.6 + 0.4 * math.sin(s * 30 + i * 2))
            p.size(f"gut{i}", (1 + 0.5 * g,) * 3)
        p.size("steam", (max(1.4 * rush, 0.001),) * 3)
        # he
        pop = sum(settle(s, at + 0.08, 1, 3.5, 6) * (s > at + 0.08) for at in JUMPS) * 0.03
        b = 0.012 * wave(t, 4)
        q = 1 + 0.36 * full + pop * (1 - rush) + b + 0.015 * math.sin(s * 46) * max(strain, rush)
        p.size("puff", (q, q, q))
        lift = ease(full, (0.70, 0), (1.0, 1))
        p.move("puff", 0.02 * math.sin(s * 31) * rush, 0.02 * math.sin(s * 37) * rush, 0.13 * lift + 0.01 * wave(t, 3))
        p.turn("puff", x=3 * wave(t, 2) + 5 * math.sin(s * 23) * rush, y=-8 * lift + 4 * down * (s < 5), z=6 * math.sin(s * 19) * rush)
        p.size("phead", (1 / q ** 0.8,) * 3)
        p.turn("phead", y=-12 * full + 10 * burp * (s < 6.3), z=9 * math.sin(s * 2.2) * (1 - full))
        p.turn("pjaw", y=4 + 30 * ease(s, (5.14, 0), (5.20, 1), (6.1, 0.8), (6.4, 0)) + 8 * ease(s, (3.0, 0), (3.1, 1), (3.5, 0)))
        for i in range(2):
            z = 1 + 0.06 * wave(t, 3, 0.5 * i)
            p.size(f"doze{i}", (z, z, z))
            jolt = settle(s, 5.2, 1, 3, 4) * (s > 5.2)
            p.move(f"doze{i}", 0, 0, 0.015 * wave(t, 3, 0.5 * i + 0.2) + 0.04 * abs(jolt))
            p.turn(f"doze{i}", x=4 * wave(t, 1, 0.3 * i))
        for i, (n, at) in enumerate(((4, 0.0), (5, 0.4), (3, 0.7))):
            u = (t * n + at) % 1.0
            k = ease(u, (0, 0.05), (0.75, 1, "out"), (0.84, 1.25), (0.86, 0.05, "line"), (1, 0.05))
            p.size(f"bubble{i}", (k, k, k))

    def death(p, t):
        """Three that are full of gas in a fire: the toad leaves first."""
        s = t * 2.0
        k = ease(s, (0.55, 0), (1.15, 1, "in"), (1.25, 0.95), (1.36, 1))
        for b, at, q in (("doze0", 0.20, 1.6), ("doze1", 0.36, 1.6), ("puff", 0.55, 1.75)):
            g = ease(s, (at - 0.20, 1), (at, q, "in"), (at + 0.03, 0.04, "line"), (2.0, 0.04))
            p.size(b, (g, g, g))
            p.move(b, 0, 0, 0.12 * ease(s, (at - 0.2, 0), (at, 1)) - 0.10 * (s > at + 0.02))
        go = ease(s, (0.05, 0), (0.50, 1, "line"))
        gone = ease(s, (0.50, 0), (0.62, 1))
        p.move("toad", 0.40 * go, -0.16 * go, 0.75 * math.sin(math.pi * go) - 0.62 * go - 0.30 * gone)
        p.turn("toad", y=-30 + 60 * go)
        for q in ("tl", "tr"):
            p.turn(q, y=60 * math.sin(math.pi * go))
        p.size("steam", (1.5 * ease(s, (0.5, 0.001), (0.6, 1), (1.4, 0.001)),) * 3)
        p.turn("board", y=OPEN_ * 0.9 * k)
        p.size("fold", (1, 1, max(0.08, 1 - 0.92 * k)))
        p.size("fence", (1 + 0.06 * k, 1 + 0.06 * k, 1 - 0.55 * k))
        p.turn("fence", x=5 * k, z=8 * k)
        p.size("base", (1 + 0.02 * k, 1 + 0.02 * k, 1 - 0.20 * k))
        p.size("gut1", (1 - 0.5 * k,) * 3)
        for i in range(3):
            p.size(f"bubble{i}", (max(0.05, 1 - k),) * 3)

    m.clip("idle", 9.0, idle, True)
    m.clip("work", 5.6, idle, True)      # the same, in a hurry
    m.clip("death", 2.0, death)
