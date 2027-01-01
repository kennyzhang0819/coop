"""The Kennel: the nose comes out, works, sneezes, and is gone again. Watch the tail meanwhile."""
import math

from model import ease, settle, wave

IN = -0.44      # how far back he lies when one sees only his eyes


def clips(m):
    def idle(p, t):
        s = t * 9.0
        out = ease(s, (0, 0), (0.8, 0), (1.9, 0.55), (2.4, 0.50), (3.1, 1), (5.9, 1), (6.05, 1.06), (6.2, 0.35, "in"), (7.0, 0.3), (8.0, 0))
        sniff = ease(s, (1.7, 0), (2.0, 1), (5.2, 1), (5.5, 0)) * (0.5 + 0.5 * math.sin(s * 19))
        look = ease(s, (3.1, 0), (3.5, 17), (4.2, 15), (4.6, -18), (5.2, -16), (5.6, 0))
        itch = ease(s, (5.35, 0), (5.95, 1, "in"), (6.06, 0, "in"))
        sneeze = ease(s, (6.00, 0), (6.08, 1, "in"), (6.45, 0))
        b = wave(t, 3)
        p.move("guest", IN + (0.16 - IN) * out, 0, 0.008 * b + 0.03 * itch - 0.04 * sneeze)
        p.turn("guest", z=look, y=-9 * itch + 13 * sneeze + 2 * b)
        p.turn("nose", y=-5 * sniff * out - 6 * itch + 6 * sneeze)
        p.turn("jaw", y=3 + 12 * itch + 20 * sneeze)
        shut = max(ease(s, (0.5, 0), (0.58, 1), (0.68, 0)), ease(s, (2.6, 0), (2.66, 1), (2.75, 0)), ease(s, (5.5, 0), (5.9, 0.8), (6.2, 1), (6.4, 0)), ease(s, (7.6, 0), (7.68, 1), (7.8, 0)))
        p.move("lid", 0.012 * shut, 0, -0.045 * shut)
        glad = ease(s, (1.6, 0), (2.2, 0.5), (3.2, 1), (5.4, 1), (5.9, 0), (6.6, 0), (7.1, 0.3), (8.2, 0))
        wag = math.sin(s * 15) * glad
        p.turn("tail", z=30 * wag, x=14 * glad - 14 * sneeze)
        p.turn("tail2", z=22 * math.sin(s * 15 - 0.9) * glad)
        p.move("tail", 0, 0.04 - 0.08 * out, 0)
        k = 1 + 0.010 * b + 0.05 * settle(s, 6.04, 1, 4, 5) * (s > 6.04)
        p.size("thatch", (k, k, k))
        p.turn("awning", y=1.6 * wave(t, 2, 0.2) + 1.0 * wave(t, 5) - 7 * settle(s, 6.04, 1, 3, 4) * (s > 6.04))

    def death(p, t):
        """It comes down with a cloud of quills; he was out under it before the ridge pole broke."""
        s = t * 2.0
        jolt = settle(s, 0, 1, 9, 5)
        k = ease(s, (0.30, 0), (0.95, 1, "in"), (1.05, 0.95), (1.18, 1))
        gone = ease(s, (0.05, 0), (0.45, 1, "in"))
        p.size("hut", (1 + 0.10 * k, 1 + 0.10 * k, 1 - 0.55 * k))
        p.turn("hut", y=2 * jolt, x=2 * jolt + 4 * k)
        burst = ease(s, (0.75, 0), (1.0, 1, "out"), (1.7, 0.75))
        p.size("thatch", (1 + 0.16 * burst, 1 + 0.16 * burst, 1 + 0.45 * burst - 0.2 * k))
        p.turn("thatch", y=-8 * k)
        p.move("guest", -0.95 * gone, 0, -0.02)
        p.size("guest", (1 - 0.25 * gone,) * 3)
        p.move("tail", 0, -0.70 * gone, -0.05 * gone)
        p.size("tail", (1 - 0.6 * gone,) * 3)
        p.turn("awning", y=34 * k, x=9 * k)

    m.clip("idle", 9.0, idle, True)
    m.clip("work", 5.4, idle, True)
    m.clip("death", 2.0, death)
