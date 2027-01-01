"""The Rhino Cavern: he breathes, the horn goes up and down, and whoever lives on it goes along. Then the bird finds something in his
ear, and he sneezes."""
import math

from model import ease, settle, wave


def clips(m):
    def idle(p, t):
        s = t * 9.0
        b = wave(t, 3)
        breath = 0.5 - 0.5 * math.cos(2 * math.pi * t * 3)
        out = max(0.0, -math.sin(2 * math.pi * t * 3))
        itch = ease(s, (5.0, 0), (5.9, 1, "in"), (6.0, 0, "in"))
        sneeze = ease(s, (5.96, 0), (6.05, 1, "in"), (6.5, 0))
        jar = settle(s, 6.05, 1, 4, 5) * (s > 6.05) * (1 - ease(s, (8.0, 0), (9.0, 1)))
        p.move("him", -0.02 * itch + 0.05 * sneeze, 0, 0.035 * breath + 0.06 * itch - 0.02 * sneeze)
        p.turn("him", y=-2.5 * breath - 9 * itch + 6 * sneeze + 1.5 * jar)
        p.turn("jaw", y=2 + 3 * out + 8 * itch + 14 * sneeze)
        p.size("blanket", (1, 1 + 0.035 * breath, 1 + 0.045 * breath))
        # one eye, for a moment; it was nothing
        look = ease(s, (6.2, 0), (6.5, 1), (7.3, 1), (7.9, 0))
        p.move("lid", -0.02 * look, 0, 0.030 * look - 0.032 * (1 - look))
        for q, d in (("L", 1), ("R", -1)):
            f = settle(s, 3.0 if d > 0 else 1.2, 1, 5, 5) * (s > (3.0 if d > 0 else 1.2)) + 0.8 * itch * math.sin(s * 30)
            p.turn(f"ear.{q}", x=-d * 16 * f, z=8 * f)
        p.size("steam", (max(0.001, 0.8 * out + 2.2 * sneeze),) * 3)
        p.size("roof", (1, 1, 1 + 0.004 * b + 0.012 * jar))
        # the bird: hops, looks, pecks, is blown off, comes back and says what it thinks
        hop = max(0.0, math.sin(math.pi * min(max((s - 1.5) / 0.25, 0), 1))) + max(0.0, math.sin(math.pi * min(max((s - 2.3) / 0.25, 0), 1)))
        face = ease(s, (1.5, 0), (1.75, 150), (2.3, 150), (2.55, 20), (4.0, 20), (4.2, 180), (6.0, 180), (7.0, 180), (7.2, 0), (8.6, 0), (9.0, 0))
        peck = ease(s, (4.4, 0), (4.5, 1), (4.6, 0), (4.75, 1), (4.85, 0), (4.95, 1), (5.05, 0))
        off = ease(s, (6.0, 0), (6.35, 1, "out"), (6.75, 0.85), (7.15, 0, "in"))
        scold = ease(s, (7.2, 0), (7.35, 1), (8.5, 1), (8.7, 0)) * (0.5 + 0.5 * math.sin(s * 24))
        fl = math.sin(s * 46) * (off > 0.02)
        p.move("bird", 0.10 * off, 0.16 * off * math.sin(s * 5), 0.10 * hop + 0.52 * off)
        p.turn("bird", z=face, y=22 * peck - 9 * scold)
        p.turn("bhead", y=28 * peck - 14 * scold, z=24 * math.sin(s * 3.1) * (1 - off) * (s < 4) * (1 - ease(s, (3.4, 0), (4.0, 1))))
        p.turn("btail", y=-22 * scold - 8 * peck)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"bwing.{q}", x=d * (62 * fl + 25 * (off > 0.02) + 18 * scold + 30 * hop))

    def death(p, t):
        """The hill goes down on him, and he has not even noticed."""
        s = t * 2.2
        jolt = settle(s, 0, 1, 9, 5)
        k = ease(s, (0.35, 0), (1.05, 1, "in"), (1.15, 0.95), (1.28, 1))
        p.move("roof", 0, 0, -0.42 * k)
        p.size("roof", (1 + 0.10 * k, 1 + 0.10 * k, 1 - 0.42 * k))
        p.turn("roof", x=6 * k + 2 * jolt, y=-4 * k)
        p.size("hill", (1 + 0.02 * k, 1 + 0.02 * k, 1 - 0.22 * k))
        start = ease(s, (0.05, 0), (0.25, 1, "out"), (0.7, 0))
        p.move("him", -0.10 * k, 0, 0.06 * start - 0.10 * k)
        p.turn("him", y=-12 * start + 5 * k, x=9 * k)
        p.turn("jaw", y=12 * start)
        p.move("lid", -0.02 * start, 0, 0.030 * start - 0.032 * (1 - start))
        p.size("steam", (max(0.001, 2 * start),) * 3)
        fly = ease(s, (0.10, 0), (1.3, 1, "in"))
        n = max(0.02, 1 - ease(s, (0.8, 0), (1.3, 1)))
        p.move("bird", 0.3 * fly, 0.5 * fly, 1.0 * fly)
        p.size("bird", (n, n, n))
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"bwing.{q}", x=d * (25 + 62 * math.sin(s * 46)))

    m.clip("idle", 9.0, idle, True)
    m.clip("work", 6.0, idle, True)
    m.clip("death", 2.2, death)
