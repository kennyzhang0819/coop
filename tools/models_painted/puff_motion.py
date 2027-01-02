"""The Puffs: they run like spilled beads, and burst. Short clips, since there are forty of them."""
import math

from model import ease, settle, wave


def clips(m, caps):
    def squash(p, k):
        """+ wide and low, - thin and high."""
        p.size("body", (1 + 0.5 * k, 1 + 0.5 * k, 1 - k))

    def nod(p, a, b=0.0):
        for k in range(caps):
            p.turn(f"cap{k}", y=a * (1 if k == 0 else 1.3), x=b * (1 if k == 0 else -1))

    def idle(p, t):
        squash(p, 0.06 * wave(t, 3))
        nod(p, 5 * wave(t, 1), 7 * wave(t, 2, 0.2))
        for i in range(4):
            p.turn(f"leg{i}", z=8 * wave(t, 2, i * 0.27))

    def walk(p, t):
        """Two hops a turn of the legs."""
        up = abs(math.sin(2 * math.pi * t))
        p.move("body", 0, 0, 0.11 * up)
        squash(p, 0.16 * (0.5 - up))
        p.turn("body", y=12)
        nod(p, -9 + 15 * (0.5 - up), 6 * wave(t, 1))
        for i in range(4):
            u = (t + (0.5 if i in (0, 2) else 0.0)) % 1.0
            far = 0.55 * 0.5
            x, z = (far * (0.5 - u / 0.5), 0.0) if u < 0.5 else (far * (-0.5 + ease((u - 0.5) * 2, (0, 0), (1, 1))), 0.12 * math.sin(math.pi * (u - 0.5) * 2))
            p.move(f"leg{i}", x, 0, z)

    def attack(p, t):
        """Throws itself at it, cap first."""
        s = t * 0.5
        k = ease(s, (0, 0), (0.09, -0.5), (0.16, 1, "in"), (0.24, 0.7), (0.5, 0))
        p.move("body", 0.24 * k, 0, 0.10 * max(0, k))
        p.turn("body", y=46 * k)
        squash(p, -0.16 * k + 0.25 * settle(s, 0.16, 1, 4, 9))
        nod(p, 16 * k)

    def hit(p, t):
        s = t * 0.25
        k = ease(s, (0, 0), (0.05, 1, "out"), (0.25, 0))
        squash(p, 0.28 * k)
        p.turn("body", y=-16 * k)

    def rise(p, t):
        """Shoots up out of the ground."""
        s = t * 0.7
        k = max(0.02, ease(s, (0, 0.02), (0.30, 1.18, "out"), (0.45, 0.94), (0.58, 1.02), (0.7, 1)))
        p.size("body", (k ** 1.6, k ** 1.6, k))
        p.move("body", 0, 0, -0.12 * (1 - min(1, k)))
        for i in range(4):
            p.size(f"leg{i}", max(0.02, ease(s, (0.22 + 0.03 * i, 0.02), (0.45 + 0.03 * i, 1.1), (0.6, 1))))

    def death(p, t):
        """Swells, and is gone: what flies about is an effect's business. A rag of it stays."""
        s = t * 0.9
        big = ease(s, (0, 0), (0.17, 1, "out"), (0.21, 1.15))
        gone = ease(s, (0.20, 0), (0.25, 1))
        flat = ease(s, (0.25, 0), (0.6, 1))
        w = (1 + 0.55 * big) * (1 + 0.25 * gone)
        p.size("body", (w, w, (1 + 0.35 * big) * (1 - 0.88 * gone) * (1 - 0.3 * flat)))
        p.move("body", 0, 0, -0.10 * gone)
        nod(p, 0, 9 * math.sin(s * 60) * big * (1 - gone))
        for i in range(4):
            p.size(f"leg{i}", 1 + 0.3 * gone - 0.4 * flat)
            p.turn(f"leg{i}", y=0, z=20 * gone * (1 if i % 2 else -1))

    m.info["stride"] = 0.55
    m.clip("idle", 2.0, idle, True)
    m.clip("walk", 0.3333, walk, True)
    m.clip("attack", 0.5, attack, False, hit=0.16)
    m.clip("hit", 0.25, hit, False)
    m.clip("rise", 0.7, rise, False)
    m.clip("death", 0.9, death, False, fades=[0.45, 0.9])
