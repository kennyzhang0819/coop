"""How the Smelter lives: the hammer hangs, the bellows breathe; at work it falls twice in two seconds and a half, and the anvil rings."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave

UP = 23                                                # degrees the hammer hangs above its blow
DOWN = -12.0                                           # where its face meets the iron


def clips(m, flag):
    rest = {b: Vector(at) for b, (at, _) in m.bones.items()}

    def trailing(loop):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=8, damp=2.6, weight=2.0, wind=(7, 1.0, 1.0), limit=70)
            hang(poses, s, [("apron", rest["apron"] + Vector((0, -0.03, -0.5)))], loop, stiff=14, damp=2.4, weight=10, wind=(0.8, -0.8, 0), limit=30)
        return after

    def breathe(p, k):
        """1: full."""
        h = 0.55 + 0.45 * k
        p.size("bellows", (1.06 - 0.06 * k, 1.06 - 0.06 * k, h))
        p.move("lidb", 0, 0, -0.56 * (1 - h))

    def idle(p, t):
        p.turn("hammer", x=-(UP - 4 + 1.2 * wave(t, 1)))
        p.turn("cog", x=4 * wave(t, 1, 0.1))
        breathe(p, 0.5 + 0.42 * math.sin(2 * math.pi * 2 * t))
        b = 0.5 + 0.5 * math.sin(2 * math.pi * 2 * t - 1.2)
        p.size("iron", (1, 1, 1 + 0.06 * b))

    def work(p, t):
        """Lifted by the cam, let go, a small rebound; the iron is pushed on a little each time and drawn back in between."""
        u = t * 2 % 1.0
        lift = ease(u, (0.0, 0), (0.12, 0.10, "out"), (0.17, 0), (0.24, 0), (0.80, 1), (0.88, 1), (1.0, 0, "in"))
        p.turn("hammer", x=-(DOWN + (UP + 8 - DOWN) * lift))
        p.turn("cog", x=-360 * t)
        hit = settle(u, 0.0, 1, 7, 9)
        p.move("anvil", 0, 0, -0.012 * max(0.0, ease(u, (0, 1), (0.10, 0), (1, 0))) + 0.004 * hit)
        flat = ease(u, (0, 1), (0.35, 0), (0.96, 0), (1.0, 1))
        p.size("iron", (1 + 0.10 * flat, 1 + 0.10 * flat, 1 - 0.30 * flat))
        p.move("iron", 0.05 * ease(u, (0.25, 0), (0.45, 1), (0.7, 0)), 0, 0.0)
        p.turn("iron", z=9 * ease(u, (0.30, 0), (0.50, 1), (0.75, 0)))
        breathe(p, 0.5 + 0.5 * math.cos(2 * math.pi * (u - 0.1)))
        k = ease(u, (0.0, 0), (0.06, 1, "out"), (0.30, 0))
        p.size("stack", (1 + 0.05 * k, 1 + 0.05 * k, 1 - 0.02 * k))

    def death(p, t):
        """A last blow, too hard: the furnace bursts under the anvil, which goes down through it nose first; the hammer falls after."""
        s = t * 2.2
        blow = ease(s, (0.0, 0), (0.20, 1, "in"))
        sink = ease(s, (0.26, 0), (0.85, 1, "in"))
        j = settle(s, 0.85, 1, 4, 6)
        p.turn("hammer", x=-(UP - 4 - (UP - 4 - DOWN) * blow) + 6 * sink)
        p.size("house", (1 + 0.05 * sink, 1 + 0.05 * sink, 1))
        p.move("anvil", -0.06 * sink, -0.06 * sink, -0.58 * sink + 0.02 * j)
        p.turn("anvil", y=-17 * sink - 2 * j, x=6 * sink)
        over = ease(s, (0.55, 0), (1.35, 1, "in"))
        k = settle(s, 1.35, 1, 4, 6)
        p.turn("frame", y=40 * over + 2 * k, x=-4 * over)
        p.turn("stack", y=-26 * over - 2 * k, x=-10 * over)
        p.move("stack", 0, 0, -0.35 * over)
        p.turn("cog", x=-500 * ease(s, (0.1, 0), (1.6, 1, "out")))
        breathe(p, 0.5 - 0.5 * ease(s, (0.2, 0), (0.7, 1)))
        p.size("iron", max(0.05, 1 - 0.3 * blow))

    m.clip("idle", 6.0, idle, True, trailing(True))
    m.clip("work", 2.6, work, True, trailing(True))
    m.clip("death", 2.2, death, False, trailing(False))
