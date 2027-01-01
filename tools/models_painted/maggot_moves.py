"""The larva: a hump runs through it from the tail to the head, and so it gets on. When it lies still it asks for more."""
import math

from model import ease, settle, wave

STRIDE = 0.16


def clips(m):
    def walk(p, t):
        for i in range(5):
            w = wave(t, 1, 0.16 * (4 - i))
            up = max(0.0, w)
            p.move(f"ring{i}", 0.035 * wave(t, 1, 0.16 * (4 - i) + 0.25), 0, 0.050 * up * (1.2 if 0 < i < 4 else 0.5))
            p.size(f"ring{i}", (1, 1 + 0.06 * w, 1 + 0.06 * w))
        p.turn("head", y=7 * wave(t, 1, 0.3), x=5 * wave(t, 1, 0.1))
        p.turn("bib", y=4 * wave(t, 1, 0.2))

    def idle(p, t):
        """Looks left, looks right, gets up on its belly and opens its arms, falls on its chin."""
        s = t * 5.0
        b = wave(t, 3)
        up = ease(s, (2.0, 0), (2.5, 1), (3.5, 1), (3.72, -0.08, "in"), (3.9, 0))
        beg = math.sin(s * 15) * ease(s, (2.5, 0), (2.7, 1), (3.3, 1), (3.5, 0))
        look = ease(s, (0.3, 0), (0.6, 30), (1.1, 28), (1.4, -28), (1.8, -26), (2.1, 0))
        thud = settle(s, 3.72, 1, 5, 6) * (s > 3.72) * (1 - ease(s, (4.5, 0), (5.0, 1)))
        for i in range(5):
            k = 1 + 0.025 * wave(t, 3, 0.12 * i) + 0.05 * thud * (i < 2)
            p.size(f"ring{i}", (1, k, 1 + (k - 1) * (-1 if thud else 1)))
        p.move("ring0", -0.035 * up, 0.012 * beg, 0.100 * up)
        p.turn("ring0", y=-32 * up, x=6 * beg)
        p.move("ring1", -0.005 * up, 0, 0.030 * up)
        p.turn("ring1", y=-16 * up)
        p.move("ring4", 0, 0.018 * wave(t, 5), 0)
        p.turn("head", y=-10 * up + 3 * b + 8 * thud, z=look + 12 * beg, x=9 * wave(t, 2, 0.1) * (1 - abs(look) / 30))
        p.turn("bib", y=-6 * up)

    def death(p, t):
        s = t * 1.2
        k = ease(s, (0, 0), (0.35, 1, "in"), (0.45, 0.92), (0.55, 1))
        for i in range(5):
            p.size(f"ring{i}", (1 + 0.1 * k, 1 + 0.35 * k, 1 - 0.55 * k))
            p.move(f"ring{i}", 0, 0, -0.055 * k)
        p.turn("head", y=25 * k, z=12 * settle(s, 0.0, 1, 8, 5))

    m.clip("idle", 5.0, idle, True)
    m.clip("walk", 0.8, walk, True)
    m.clip("death", 1.2, death)
