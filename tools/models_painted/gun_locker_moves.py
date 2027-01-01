"""How the Gun Locker lives: now and then the lid is lifted a hand's breadth and someone looks out with a light; at work it stands open."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m, flag):
    def trailing(loop):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=2.6, weight=2.0, wind=(7, 1.0, 1.0), limit=70)
        return after

    def unlock(p, k, swing=0.0):
        """The shackle springs up and turns on its one leg; the lock hangs on it."""
        p.move("shackle", 0, 0, 0.09 * min(k * 2, 1))
        p.turn("shackle", z=-62 * max(0, k * 2 - 1))
        p.turn("lock", x=swing)

    def idle(p, t):
        peep = ease(t, (0.55, 0), (0.60, 1), (0.80, 1), (0.84, 0, "in"))
        j = settle((t - 0.84) * 8, 0, 1, 3.5, 5) if t > 0.84 else 0
        p.turn("lid", x=-7 * peep - 1.6 * max(j, 0))
        unlock(p, ease(t, (0.50, 0), (0.54, 0.5), (0.86, 0.5), (0.88, 0)), 2.5 * j)
        p.turn("gun", y=0.35 * wave(t, 1))

    def work(p, t):
        """Two seconds and a half: the lid breathes with the bellows inside, the lock swings open and shut in the draught."""
        a = 0.5 - 0.5 * math.cos(2 * math.pi * t)
        p.turn("lid", x=-40 - 7 * a)
        unlock(p, 0.92 + 0.08 * a, -3 - 3 * wave(t, 1, 0.2))
        for i in range(3):
            u = (t - i / 3) % 1.0
            k = ease(u, (0, 0), (0.03, 1, "out"), (0.16, 0), (1, 0))
            p.move("gun", 0, 0.03 * k, -0.035 * k)
        p.turn("gun", y=0.6 * wave(t, 3))

    def death(p, t):
        """The powder in it goes off: the lid flies up and over on its hinges, the walls burst a little apart and sag, the musket falls across."""
        s = t * 2.2
        pop = ease(s, (0.06, 0), (0.34, 1, "out"))
        back = ease(s, (0.34, 0), (0.95, 1, "in"))
        j = settle(s, 0.95, 1, 4, 6)
        p.turn("lid", x=-74 * pop - 52 * back + 4 * j)
        p.move("lid", 0, 0.08 * back, 0.16 * math.sin(math.pi * min(s / 0.6, 1)) - 0.30 * back)
        p.move("shackle", 0, 0, 0.12 * pop)
        fall = ease(s, (0.10, 0), (0.62, 1, "in"))
        p.move("lock", 0, -0.12 * fall, -0.10 * fall)
        p.turn("lock", x=68 * fall + 4 * settle(s, 0.62, 1, 5, 7))
        sink = ease(s, (0.55, 0), (1.15, 1, "in"))
        p.size("house", (1 + 0.05 * pop, 1 + 0.05 * pop, 1 - 0.38 * sink))
        p.turn("house", y=-3 * sink, x=2 * sink)
        g = ease(s, (0.45, 0), (1.15, 1, "in"))
        p.turn("gun", y=-50 * g - 3 * settle(s, 1.15, 1, 4, 6))
        p.move("gun", -0.10 * g, -0.10 * g, 0.15 * g)

    m.clip("idle", 9.0, idle, True, trailing(True))
    m.clip("work", 2.4, work, True, trailing(True))
    m.clip("death", 2.2, death, False, trailing(False))
