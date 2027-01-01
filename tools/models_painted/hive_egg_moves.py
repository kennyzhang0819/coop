"""The egg: a heart beats in it, and now and then whoever it is turns over. Then the ribbon goes."""
import math

from hive_egg import LEAVES
from model import ease, settle, wave


def clips(m):
    def leaf(p, i, a):
        """a > 0 falls away from the egg."""
        t = math.radians(LEAVES[i][0])
        p.turn(f"leaf{i}", x=-math.sin(t) * a, y=math.cos(t) * a)

    def idle(p, t):
        s = t * 4.8
        b = wave(t, 4)
        kick = settle(s, 2.7, 1, 4, 5) * (s > 2.7) * (1 - ease(s, (4.2, 0), (4.8, 1)))
        k = 1 + 0.016 * b
        p.size("egg", (k, k, 1 - 0.012 * b))
        p.turn("egg", x=7 * kick, y=-3 * kick)
        p.size("heart", (1 + 0.12 * max(0, b),) * 3)
        for i in range(5):
            leaf(p, i, 0.8 + 0.8 * wave(t, 2, 0.2 * i) + 2 * abs(kick))

    def open_(p, s, tall):
        """s: 0 shut, 1 done."""
        shake = math.sin(s * 70) * ease(s, (0, 0), (0.12, 1), (0.30, 1), (0.38, 0))
        burst = ease(s, (0.30, 0), (0.48, 1, "out"))
        flat = ease(s, (0.42, 0), (0.80, 1, "in"), (0.90, 0.94), (1, 1))
        p.turn("egg", x=6 * shake)
        swell = 1 + 0.10 * ease(s, (0, 0), (0.30, 1), (0.40, 0))
        p.size("egg", (swell, swell, swell))
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"half.{q}", x=-d * (16 * burst + 66 * flat))
            p.size(f"half.{q}", (1, 1, 1 - 0.18 * flat))
        for i in range(5):
            leaf(p, i, 40 * burst + 52 * flat)
        p.size("band", (1 + 0.30 * burst, 1 + 0.30 * burst, 1))
        p.move("band", 0, 0, 0.05 * burst - 0.34 * flat)
        p.turn("band", x=8 * burst * (1 - flat))
        n = max(0.02, (1 + 0.5 * burst) * (1 - ease(s, (0.45, 0), (0.85, 1))))
        if tall: # whoever comes out stands in the light when the clip ends
            n = 1 + 0.5 * burst + 1.3 * ease(s, (0.45, 0), (0.92, 1, "in"))
        p.size("heart", (n, n, n * (1 + tall * burst)))

    m.clip("idle", 4.8, idle, True)
    m.clip("hatch", 1.0, lambda p, t: open_(p, t, 0.8))
    m.clip("death", 0.9, lambda p, t: open_(p, min(1, 0.25 + 0.75 * t), 0.0))
