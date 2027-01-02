"""One thing moves: the key turns. `work` takes two bites a turn. `idle`: it waits for the wind. `still`: nothing left to drill, its wings
hang. `rise`: it comes down spinning, as such seeds do, and bites. `death`: it tears loose and whirls off."""
import math

from model import ease, settle, wave


def clips(m):
    import ore_root as B

    def wings(p, a, flat=0.0):
        """a: degrees both hang down from where they stand."""
        for q, n in ((1, "L"), (-1, "R")):
            p.turn(f"wing.{n}", y=q * a, x=flat * q)

    def work(p, t):
        u = (t * 2) % 1.0
        turn = (math.floor(t * 2 + 1e-9) + 0.25 * u + 0.75 * ease(u, (0.10, 0), (0.80, 1))) * 180
        bite = ease(u, (0.05, 0), (0.55, 1), (0.95, 0))
        p.turn("spin", z=-turn)
        p.move("spin", 0, 0, -0.07 * bite)
        wings(p, 9 * ease(u, (0.1, 0), (0.45, 1), (1.0, 0)))

    def idle(p, t):
        p.turn("spin", z=9 * wave(t, 1))
        wings(p, 4 + 2.5 * wave(t, 2, 0.15))

    def still(p, t):
        p.turn("spin", z=28 + 2 * wave(t, 1), y=7, x=4)
        p.move("spin", 0, 0, -0.05)
        for q, n in ((1, "L"), (-1, "R")):
            p.turn(f"wing.{n}", y=q * (88 + (8 if q > 0 else 0) + 2 * wave(t, 1, 0.2 * q)))

    def rise(p, t):
        """Down it comes, touches the ore with its point, and bites its way in."""
        s = t * 2.6
        high = 4.6 * (1 - ease(s, (0, 0), (1.15, 1))) + 0.95 * (1 - ease(s, (1.15, 0), (2.25, 1, "out")))
        p.turn("spin", z=360 * 3.5 * (1 - ease(s, (0, 0), (2.4, 1, "out"))), x=5 * math.sin(s * 7) * ease(s, (0.8, 1), (1.3, 0)))
        p.move("spin", 0.9 * ease(s, (0, 1), (1.15, 0)), 0, high)
        wings(p, 20 * ease(s, (1.1, 1), (1.9, 0)) + 8 * settle(s, 2.1, 1, 3, 6))
        k = ease(s, (0.0, 0.4), (1.2, 0.75), (1.6, 1))
        p.size("spin", k)

    def death(p, t):
        """Torn loose it whirls up once more and comes down flat beside the ore."""
        s = t * 2.4
        up = ease(s, (0.08, 0), (0.70, 1, "out"))
        fall = ease(s, (0.70, 0), (1.75, 1, "in"))
        over = ease(s, (0.9, 0), (1.75, 1, "in"))
        p.turn("spin", z=-720 * ease(s, (0, 0), (1.75, 1, "out")), x=12 * up * math.sin(s * 8) * (1 - fall) + 90 * over)
        p.move("spin", 0.25 * ease(s, (0.1, 0), (1.75, 1)), 0.45 * ease(s, (0.1, 0), (1.75, 1)), 1.1 * up - 0.92 * fall + 0.06 * settle(s, 1.75, 1, 3, 6))
        wings(p, 24 * up - 14 * fall + 30 * ease(s, (1.7, 0), (2.0, 1)))

    m.clip("idle", 6.0, idle, True)
    m.clip("work", 4.0, work, True)
    m.clip("still", 7.0, still, True)
    m.clip("rise", 2.6, rise, False)
    m.clip("death", 2.4, death, False, fades=[0.6, 2.2])
