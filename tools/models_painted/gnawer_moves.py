"""The Gnawer: bores, lifts its nose, swallows, bores again. Only the nose works; the rest of it enjoys that."""
import math

from model import ease, settle, wave


def clips(m):
    def lids(p, k):
        """0 open, 1 shut."""
        for s in "LR":
            p.size(f"lid.{s}", (1 + 0.03 * k, 1 + 0.03 * k, 1 + 0.66 * k))
            p.move(f"lid.{s}", 0.010 * k, 0, -0.066 * k)

    def work(p, t):
        s = t * 3.2
        # two bites and a swallow
        down = ease(s, (0, 0), (0.25, 1, "in"), (0.95, 1), (1.10, 0.35), (1.25, 1, "in"), (1.95, 1), (2.25, 0), (3.2, 0))
        turn = ease(s, (0.1, 0), (2.05, 1080, "line"), (2.4, 1080))
        jar = math.sin(s * 62) * down * ease(s, (0.2, 0), (0.3, 1), (1.9, 1), (2.0, 0))
        gulp = ease(s, (2.25, 0), (2.5, 1), (2.8, 0))
        fat = ease(s, (2.45, 0), (2.75, 1), (3.2, 0))
        p.turn("nose", y=-9 + 9 * down + 0.5 * jar)
        p.move("nose2", 0, 0, 0.05 - 0.11 * down + 0.004 * jar)
        p.size("nose2", (1 + 0.16 * gulp, 1 + 0.16 * gulp, 1))
        p.turn("bit", z=turn)
        p.turn("head", y=-3 + 5 * down - 9 * gulp, x=0.6 * jar)
        p.size("body", (1 + 0.030 * fat, 1 + 0.045 * fat, 1 - 0.035 * down + 0.030 * fat))
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"case.{q}", x=d * (3.5 * fat + 0.5 * abs(jar)))
            p.turn(f"horn.{q}", y=6 * down - 10 * gulp, x=d * (3 * jar * 0.4 - 5 * gulp))
        lids(p, 0.35 * down * (1 - gulp) + 0.9 * gulp)

    def idle(p, t):
        """Nose up, looks about, taps the stone to hear whether it is ripe."""
        s = t * 5.0
        b = wave(t, 2)
        tap = sum(ease(s, (a, 0), (a + 0.10, 1, "in"), (a + 0.26, 0)) for a in (2.6, 2.95, 3.3))
        look = ease(s, (0.4, 0), (0.8, 1), (1.3, 1), (1.7, -1), (2.1, -1), (2.5, 0))
        p.size("body", (1 + 0.012 * b, 1 + 0.018 * b, 1 + 0.014 * b))
        p.turn("nose", y=-12 + 9 * tap)
        p.move("nose2", 0, 0, 0.05 - 0.07 * tap)
        p.turn("head", z=15 * look, y=-3 + 3 * tap + 1.5 * b)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"horn.{q}", x=d * 5 * wave(t, 3, 0.1), y=7 * wave(t, 2, 0.2))
        lids(p, max(ease(s, (1.45, 0), (1.52, 1), (1.62, 0)), ease(s, (4.2, 0), (4.3, 1), (4.55, 1), (4.7, 0))))

    def still(p, t):
        """Asleep on what is left."""
        b = wave(t, 1)
        p.move("body", 0, 0, -0.27)
        p.size("body", (1 + 0.020 * b, 1 + 0.030 * b, 0.94 + 0.030 * b))
        p.turn("head", y=20 + 1.5 * b, z=12)
        p.turn("nose", y=7)
        p.move("nose2", 0, 0, 0.06)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"horn.{q}", y=38 + 2 * b, x=-d * 12)
        lids(p, 1)

    def rise(p, t):
        """Comes up between the crystals, shakes the earth off, and tries the nose."""
        s = t * 1.6
        up = ease(s, (0, 0), (0.75, 1.06, "out"), (0.95, 1))
        shake = math.sin(s * 38) * ease(s, (0.7, 0), (0.8, 1), (1.15, 0))
        n = max(0.04, up)
        p.move("feet", 0, 0, -0.75 * (1 - up))
        p.size("feet", (0.6 + 0.4 * n, 0.6 + 0.4 * n, n))
        p.turn("body", z=3 * shake)
        p.turn("head", y=25 * (1 - min(up, 1)) - 3, x=6 * shake)
        p.turn("nose", y=-12 + 20 * (1 - min(up, 1)))
        p.move("nose2", 0, 0, 0.05)
        p.turn("bit", z=ease(s, (1.0, 0), (1.5, 360)))
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"case.{q}", x=d * 16 * abs(shake))

    def death(p, t):
        """The nose sticks, it does not: over it goes, and the cases fall shut on the place."""
        s = t * 1.8
        pull = math.sin(s * 30) * ease(s, (0, 0), (0.1, 1), (0.45, 1), (0.5, 0))
        k = ease(s, (0.5, 0), (1.05, 1, "in"), (1.15, 0.94), (1.25, 1))
        p.turn("bit", z=900 * ease(s, (0, 0), (0.5, 1, "out")))
        p.turn("head", y=-8 * pull + 35 * k)
        p.turn("nose", y=4 * pull + 22 * k)
        p.move("nose2", 0, 0, -0.10 * k)
        p.move("body", -0.04 * k, 0, -0.22 * k)
        p.turn("body", y=6 * pull - 6 * k, x=10 * k)
        p.size("body", (1 + 0.12 * k, 1 + 0.14 * k, 1 - 0.45 * k))
        p.size("feet", (1 + 0.06 * k, 1 + 0.04 * k, 1 - 0.35 * k))
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"case.{q}", x=d * (30 * ease(s, (0.05, 0), (0.25, 1), (0.9, 1), (1.1, 0.3))))
            p.turn(f"horn.{q}", y=50 * k)
        lids(p, k)

    m.clip("idle", 5.0, idle, True)
    m.clip("work", 3.2, work, True)
    m.clip("still", 4.0, still, True)
    m.clip("rise", 1.6, rise)
    m.clip("death", 1.8, death)
