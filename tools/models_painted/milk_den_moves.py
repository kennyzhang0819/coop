"""The Milk Den: a drop falls, rings run over the milk, heads go down and come up again with a beard. One of them always hiccups."""
import math

from beasts_gait import turn
from mathutils import Vector

from milk_den import GRUBS
from model import ease, settle, wave

DROP = 2.0


def clips(m):
    def nod(p, i, a):
        """Turns neck and head of one toward the middle, whatever side it lies on: +a down."""
        t = math.radians(GRUBS[i][0])
        ax, ay = math.sin(t), -math.cos(t)      # level, across its way
        for b, k in (("neck", 0.45), ("head", 0.75)):
            p.turn(f"{b}{i}", x=ax * a * k * -1, y=ay * a * k * -1 * -1 * -1)

    def idle(p, t):
        s = t * DROP * 4
        u = s % DROP
        swell = ease(u, (0, 0.05), (1.2, 1), (1.45, 1))
        fall = max(0.0, u - 1.45)
        z = -min(0.5 * 7.5 * fall ** 2, 0.42)
        k = swell if u < 1.45 + 0.335 else 0.05
        p.move("drop", 0, 0, z)
        p.size("drop", (k * (1 - 0.12 * (fall > 0)), k * (1 - 0.12 * (fall > 0)), k * (1 + 0.25 * (fall > 0))))
        r = (u - 1.785) % DROP
        g = ease(r, (0, 0.3), (1.0, 4.0, "out"), (DROP, 4.2))
        flat = ease(r, (0, 1.6), (0.9, 0.4), (1.1, 0.02), (DROP, 0.02))
        p.size("ring", (g, g, flat))
        p.move("ring", 0, 0, -0.02 * (r > 1.05))
        p.turn("comb", x=1.2 * wave(t, 2), y=1.5 * wave(t, 3, 0.2))
        p.turn("cloth", z=1.0 * wave(t, 3, 0.3))
        for i in range(5):
            w = (t * 2 + 0.21 * i) % 1.0
            down = ease(w, (0, 0), (0.12, 1), (0.52, 1), (0.62, -0.35, "out"), (0.80, -0.25), (1, 0))
            lap = 0.14 * math.sin(s * 15 + i) * (0.14 < w < 0.52)
            hic = settle(w * 4, 2.9, 1, 3, 4) * (w * 4 > 2.9) * (i == 1)
            nod(p, i, 24 * (down + lap) - 12 * abs(hic))
            b = 1 + 0.03 * wave(t, 4, 0.2 * i) + 0.05 * abs(hic)
            p.size(f"grub{i}", (b, b, b))

    def death(p, t):
        """The ribs give, the comb goes into the bowl, and five of them are off through the grass."""
        s = t * 2.2
        jolt = settle(s, 0, 1, 9, 5)
        k = ease(s, (0.35, 0), (0.85, 1, "in"), (0.95, 0.96), (1.05, 1))
        late = ease(s, (0.6, 0), (1.4, 1, "in"))
        p.move("comb", 0, 0, -1.18 * k)
        p.size("comb", (1 + 0.16 * k, 1 + 0.16 * k, 1 - 0.28 * k))
        p.size("cage", (1 + 0.05 * late, 1 + 0.05 * late, 1 - 0.52 * late))
        p.turn("cage", x=5 * late + 2 * jolt, z=8 * late)
        p.size("drop", (0.05,) * 3)
        p.size("milk", (1 + 0.24 * k, 1 + 0.24 * k, 1))
        p.move("milk", 0, 0, 0.05 * k - 0.22 * late)
        for i, (a, _) in enumerate(GRUBS):
            r = math.radians(a)
            go = ease(s, (0.15 + 0.05 * i, 0), (0.75 + 0.05 * i, 1, "in"))
            hop = abs(math.sin(s * 11 + i)) * (1 - go)
            p.move(f"grub{i}", 0.05 * math.cos(r) * go, 0.05 * math.sin(r) * go, 0.06 * hop - 0.95 * go)
            nod(p, i, -30 * ease(s, (0, 0), (0.1, 1)))

    m.clip("idle", DROP * 4, idle, True)
    m.clip("death", 2.2, death)
