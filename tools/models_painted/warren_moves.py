"""The Warren: up goes a roof, a look to the left, a look to the right. Then the two in front have seen each other."""
import math

from model import ease, settle, wave
from warren import HOMES


def clips(m):
    def about(i, a):
        """Lifts the front of a roof, whatever way it looks."""
        t = math.radians(HOMES[i][4])
        return dict(x=math.sin(t) * a, y=-math.cos(t) * a)

    def one(p, i, up, look=0.0, yawn=0.0, shut=0.0, s=0.0):
        """0 in, 1 out as far as the chin."""
        t = math.radians(HOMES[i][4])
        R = HOMES[i][3]
        back = -0.50 * R * (1 - up)
        p.turn(f"roof{i}", **about(i, 2 + 25 * up + 9 * yawn))
        p.move(f"neck{i}", math.cos(t) * back, math.sin(t) * back, -0.13 * R * (1 - up))
        a = 13 * up + 14 * yawn
        p.turn(f"neck{i}", **about(i, a))
        h = about(i, 0.2 * a + 10 * yawn)
        p.turn(f"head{i}", x=h["x"], y=h["y"], z=look)
        j = about(i, -(3 + 34 * yawn))
        p.turn(f"jaw{i}", **j)
        p.move(f"lid{i}", 0, 0, -0.040 * (R / 0.5) * max(shut, yawn))

    def idle(p, t):
        s = t * 10.0
        # first neighbour: up, left, right, and there is the other
        u1 = ease(s, (0.4, 0), (0.9, 0.55), (1.3, 0.50), (1.9, 1), (5.02, 1), (5.10, 1.12), (5.24, 0, "in"))
        l1 = ease(s, (1.9, 0), (2.3, 26), (2.9, 24), (3.3, -44), (5.1, -46), (5.3, 0))
        u2 = ease(s, (2.6, 0), (3.1, 0.55), (3.4, 0.5), (3.9, 1), (5.02, 1), (5.10, 1.12), (5.24, 0, "in"))
        l2 = ease(s, (3.9, 0), (4.2, -20), (4.5, -16), (4.75, 44), (5.1, 46), (5.3, 0))
        b1 = max(ease(s, (2.5, 0), (2.57, 1), (2.66, 0)), ease(s, (4.55, 0), (4.62, 1), (4.7, 0)))
        b2 = ease(s, (4.35, 0), (4.42, 1), (4.5, 0))
        clap = settle(s, 5.24, 1, 7, 7) * (s > 5.24)
        u0 = ease(s, (5.9, 0), (6.9, 0.6), (7.2, 0.55), (7.7, 1), (9.2, 1), (9.9, 0))
        yawn = ease(s, (8.2, 0), (8.5, 1), (8.95, 1), (9.2, 0))
        l0 = ease(s, (6.9, 0), (7.2, 24), (7.5, 20), (7.9, -22), (8.2, 0))
        one(p, 1, u1, l1, 0, b1)
        one(p, 2, u2, l2, 0, b2)
        one(p, 0, u0, l0, yawn, ease(s, (7.55, 0), (7.63, 1), (7.72, 0)))
        for i in (1, 2):
            p.size(f"roof{i}", (1, 1, 1 + 0.05 * clap))
        for i in (3, 4):
            k = max(0.0, wave(t, 2, 0.35 * i)) ** 6
            p.turn(f"roof{i}", **about(i, 5 * k + 1.5 * settle(s, 5.3, 1, 7, 6) * (s > 5.3)))
        for i in range(2):
            p.turn(f"wash{i}", y=7 * wave(t, 3, 0.2 * i) + 4 * wave(t, 7, 0.3 * i), x=2 * wave(t, 2, 0.4 * i))

    def death(p, t):
        """Everybody in, and the roofs come down one after the other. That is what they are for."""
        s = t * 2.0
        jolt = settle(s, 0, 1, 9, 5)
        k = ease(s, (0.5, 0), (1.15, 1, "in"), (1.25, 0.96), (1.35, 1))
        p.size("base", (1 + 0.04 * k, 1 + 0.04 * k, 1 - 0.42 * k))
        p.turn("base", x=2 * jolt)
        for i in (0, 1, 2):
            peep = ease(s, (0.0, 0), (0.15, 0.6, "out"), (0.30, 0, "in"))
            one(p, i, peep)
            n = 1 - 0.7 * ease(s, (0.35, 0), (0.6, 1))
            p.size(f"neck{i}", (n, n, n))
        for i in range(5):
            at = 0.5 + 0.12 * i
            f = ease(s, (at, 0), (at + 0.35, 1, "in"))
            p.size(f"roof{i}", (1 + 0.10 * f, 1 + 0.10 * f, 1 - 0.25 * f))
            a = about(i, -14 * f + 3 * jolt)
            p.turn(f"roof{i}", x=a["x"] + 7 * f * (-1) ** i, y=a["y"])
        for i in range(2):
            p.turn(f"wash{i}", y=40 * k)

    m.clip("idle", 10.0, idle, True)
    m.clip("work", 6.2, idle, True)
    m.clip("death", 2.0, death)
