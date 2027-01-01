"""The drop pod: the cone pops off, four doors fall, and the stool goes on for a while."""
import math

from model import ease, settle, wave


def clips(m):
    def opened(p, s):
        """s in seconds since it is down."""
        hit = settle(s, 0, 1, 7, 7)
        p.size("base", (1 + 0.05 * hit, 1 + 0.05 * hit, 1 - 0.08 * hit))
        fly = ease(s, (0.04, 0), (0.62, 1))
        land = settle(s, 0.62, 1, 5, 7) * (s > 0.62)
        p.move("cap", -0.95 * fly, 0.62 * fly, 0.95 * math.sin(math.pi * fly) - 1.02 * fly + 0.03 * abs(land))
        p.turn("cap", y=-470 * fly + 8 * land)
        for i in range(4):
            at = 0.10 + 0.045 * ((i * 3) % 4)
            k = ease(s, (at, 0), (at + 0.26, 1, "in"), (at + 0.35, 0.90, "out"), (at + 0.44, 1, "in"), (at + 0.49, 0.975), (at + 0.54, 1))
            a = math.pi / 2 * i
            p.turn(f"door{i}", x=-math.sin(a) * 84 * k, y=math.cos(a) * 84 * k)
        w = settle(s, 0.0, 1, 4.5, 2.0)
        p.size("stool", (1, 1, 1 - 0.30 * w))
        p.turn("stool", x=13 * settle(s, 0.1, 1, 3.2, 1.8) * (s > 0.1), y=10 * w)
        p.move("seat", 0, 0, 0)

    def idle(p, t):
        for i in range(4):
            a = math.pi / 2 * i
            k = 0.8 * max(0, wave(t, 4, 0.25 * i))
            p.turn(f"door{i}", x=-math.sin(a) * k, y=math.cos(a) * k)
        p.move("cap", 0, 0, 0.012 + 0.012 * wave(t, 4))

    def death(p, t):
        s = t * 0.9
        opened(p, 1.4)
        k = ease(s, (0, 0), (0.9, 1, "in"))
        p.size("base", (1, 1, 1 - 0.8 * k))

    m.clip("idle", 2.0, idle, True)
    m.clip("open", 1.4, lambda p, t: opened(p, t * 1.4))
    m.clip("death", 0.9, death)
