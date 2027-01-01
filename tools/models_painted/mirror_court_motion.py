"""How the Mirror Court lives: the flower looks at itself, nods, turns its head; the one in the water does the same, a little later, and now and
then first."""
import math

from mathutils import Matrix, Vector

from model import ease, settle, wave


def clips(m):
    import mirror_court as T
    axes = [Vector(n) for _, n, _ in (T.MAIN, *T.YOUNG)]

    def roll(p, i, k):
        """The flower about where it looks, by degrees."""
        p.r[f"flower{i}"] = Matrix.Rotation(math.radians(k), 3, axes[i]) @ p.r[f"flower{i}"]

    def ripple(p, i, k):
        """0 a drop, 1 at the rim, where it is thin and gone."""
        s = 0.12 + 1.45 * k
        p.size(f"ripple{i}", (s, s, 1) if 0.0 < k < 0.97 else 0.02)

    def leaves(p, t, much=1.0):
        for i in range(len(T.LEAVES)):
            p.turn(f"leaf{i}", x=2.2 * much * wave(t, 3, 0.17 * i), y=2.4 * much * wave(t, 2, 0.23 * i))

    def nods(s, late=0.0):
        """(nod, turn, roll) of the old one at a second of twelve."""
        s = (s - late) % 12
        return (ease(s, (0, 0), (1.0, 0), (1.7, 14), (2.6, 14), (3.2, 0), (9.0, 0), (9.5, 10), (9.9, 2), (10.3, 10), (10.9, 0), (12, 0)),
                ease(s, (0, 0), (4.0, 0), (4.7, 24), (5.6, 24), (6.5, -22), (7.4, -22), (8.1, 0), (12, 0)),
                ease(s, (0, 0), (4.0, 0), (4.7, 14), (5.6, 14), (6.5, -14), (7.4, -14), (8.1, 0), (12, 0)))

    def idle(p, t):
        s = t * 12
        leaves(p, t)
        a, z, r = nods(s)
        p.turn("stem0", x=0.25 * a + 1.0 * wave(t, 2), y=1.0 * wave(t, 1, 0.2))
        roll(p, 0, r)
        p.turn("flower0", x=a, z=z)
        # the other is late at first, and when they look aside it goes before
        b, w, q = nods(s, 0.45 if s < 3.8 or s > 8.6 else -0.45)
        p.turn("double", x=0.35 * b, z=-1.6 * w)
        k = 1 + 0.02 * wave(t, 5) + 0.010 * b
        p.size("double", (k, k, 1))
        for i in (1, 2):                                                                # the young ones look up at the old one and do it after
            c, v, g = nods(s, 0.7 + 0.3 * i)
            p.turn(f"stem{i}", x=1.5 * wave(t, 2, 0.3 * i), y=1.5 * wave(t, 3, 0.2 * i))
            roll(p, i, 0.8 * g)
            p.turn(f"flower{i}", x=0.9 * c - 5, z=0.8 * v)
        for i, at in enumerate((2.0, 9.6)):
            ripple(p, i, ease(s, (at, 0), (at + 2.2, 1, "out")) if at < s < at + 2.2 else 0.0)

    def work(p, t):
        """What one learns here: to be there before oneself. The one in the water comes up out of it, turns once and goes back."""
        s = t * 4
        leaves(p, t, 1.0)
        up = ease(s, (0.3, 0), (1.3, 1), (2.5, 1), (3.3, 0, "in"))
        p.move("double", 0, -0.10 * up, 0.62 * up + 0.03 * math.sin(2 * math.pi * 3 * t) * up)
        p.turn("double", x=34 * up, z=0)
        p.r["double"] = p.r["double"] @ Matrix.Rotation(-2 * math.pi * ease(s, (0.6, 0), (3.0, 1)), 3, "Z")
        p.size("double", (1 - 0.22 * up, 1 - 0.22 * up, 1 + 3.0 * up))
        p.turn("stem0", x=-7 * up)
        p.turn("flower0", x=16 - 10 * up)
        roll(p, 0, 9 * math.sin(2 * math.pi * 2 * t) * up)
        for i in (1, 2):
            p.turn(f"stem{i}", x=-4 * up)
            p.turn(f"flower{i}", x=-4 + 6 * up, z=6 * math.sin(2 * math.pi * 2 * t + i) * up)
        for i, at in enumerate((0.45, 3.1)):
            q = (s - at) % 4
            ripple(p, i, ease(q, (0, 0), (1.5, 1, "out")) if 0 < q < 1.5 else 0.0)

    def death(p, t):
        """The one in the water goes out first. Then the flower bends down to look for it, and lies with its face in the pool."""
        s = t * 3.0
        gone = ease(s, (0.15, 1), (0.65, 0.02, "in"))
        p.size("double", (gone, gone, 1))
        p.turn("double", z=90 * (1 - gone))
        start = ease(s, (0.55, 0), (0.75, 1, "out"), (1.0, 0))
        down = ease(s, (0.95, 0), (1.85, 1, "in"))
        j = settle(s, 1.85, 1, 3, 5)
        p.turn("stem0", x=-9 * start + 46 * down + 3 * j)
        p.size("stem0", (1, 1, 1 - 0.20 * down))
        p.turn("flower0", x=-10 * start + 30 * down + 5 * j)
        p.size("flower0", (1 - 0.12 * down, 1 - 0.30 * down, 1 - 0.12 * down))
        for i, a in ((1, 1.25), (2, 1.5)):
            d = ease(s, (a, 0), (a + 0.8, 1, "in"))
            q = settle(s, a + 0.8, 1, 3, 5)
            p.turn(f"stem{i}", x=40 * d + 3 * q, y=(30 if i == 2 else -30) * d)
            p.turn(f"flower{i}", x=34 * d)
            p.size(f"flower{i}", 1 - 0.28 * d)
        for i in range(len(T.LEAVES)):
            w = ease(s, (1.0 + 0.12 * i, 0), (1.9 + 0.1 * i, 1))
            side = 1 if T.LEAVES[i][2] > 0 else -1
            p.turn(f"leaf{i}", y=34 * side * w, x=16 * w)
            p.size(f"leaf{i}", (1, 1, 1 - 0.30 * w))
        ripple(p, 0, ease(s, (0.5, 0), (1.5, 1, "out")) if 0.5 < s < 1.5 else 0.0)
        ripple(p, 1, ease(s, (1.85, 0), (2.9, 1, "out")) if 1.85 < s < 2.9 else 0.0)

    m.clip("idle", 12.0, idle, True)
    m.clip("work", 4.0, work, True)
    m.clip("death", 3.0, death, False)
