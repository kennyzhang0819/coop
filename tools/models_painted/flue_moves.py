"""The Flue: the small one lies on the warm air and is very pleased with itself, till a gust comes. Everybody else sleeps through it."""
import math

from mathutils import Vector

from flue import SLEEP
from model import ease, hang, settle, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def wings(p, a, tip):
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"kwing.{q}", x=d * a)
            p.turn(f"ktip.{q}", x=d * tip)

    def idle(p, t):
        s = t * 9.0
        gust = ease(s, (4.0, 0), (4.35, 1, "out"), (5.0, 0.95), (5.45, -0.75, "in"), (5.9, -0.70), (6.9, 0))
        loop = ease(s, (4.05, 0), (5.0, 1))
        fall = ease(s, (5.0, 0), (5.3, 1), (5.45, 1), (5.7, 0))
        cling = ease(s, (5.40, 0), (5.50, 1), (5.95, 1), (6.15, 0))
        row = ease(s, (5.95, 0), (6.15, 1), (6.9, 1), (7.3, 0))
        proud = ease(s, (7.4, 0), (7.7, 1), (8.3, 1), (8.7, 0))
        b = wave(t, 4)
        p.move("kid", 0.04 * wave(t, 2, 0.1) + 0.24 * ease(s, (5.0, 0), (5.4, 1), (5.9, 1), (6.8, 0)), 0.05 * wave(t, 3), 0.055 * b + 0.52 * gust)
        p.turn("kid", x=8 * wave(t, 3, 0.1) + 720 * loop * (s < 5.0), y=-6 + 4 * b - 50 * cling + 35 * fall * (1 - cling), z=14 * wave(t, 2, 0.3) * (1 - abs(gust)))
        flap = math.sin(s * 34) * row
        quiver = 2.5 * math.sin(s * 23)
        wings(p, 9 + 6 * b + quiver * (1 - row) + 48 * flap + 40 * fall * (1 - cling) - 20 * cling + 16 * proud, 6 * wave(t, 4, 0.15) + quiver + 30 * math.sin(s * 34 - 0.8) * row - 30 * cling)
        p.turn("khead", y=-8 * proud + 10 * cling + 4 * b, z=22 * wave(t, 1, 0.1) * (1 - abs(gust)) * (1 - proud))
        p.size("steam", (1 + 1.2 * ease(s, (3.8, 0), (4.1, 1), (4.7, 1), (5.2, 0)),) * 3)
        p.size("steam2", (0.45 + 0.35 * ease(s, (3.6, 0), (3.9, 1), (4.5, 1), (5.0, 0)),) * 3)
        p.size("steam3", (0.35,) * 3)
        for i, (x, y, z, k) in enumerate(SLEEP):
            w = wave(t, 2, 0.17 * i) + 0.4 * wave(t, 5, 0.3 * i)
            g = settle(s, 4.15 + 0.07 * i, 1, 1.5, 1.6) * (s > 4.15 + 0.07 * i) * (1 - ease(s, (7.5, 0), (8.9, 1)))
            p.turn(f"hang{i}", x=4 * w + 15 * g, y=3 * wave(t, 3, 0.2 * i) + 7 * g)
            q = 1 + 0.03 * wave(t, 3, 0.25 * i)
            p.size(f"hang{i}", (q, q, 1))
        p.turn("sock", x=-4 + 4 * wave(t, 3) + 3 * wave(t, 7, 0.2) + 14 * max(gust, 0), z=9 * wave(t, 2, 0.3))
        p.turn("sock2", x=6 * wave(t, 3, 0.15) + 5 * wave(t, 8, 0.1) + 16 * max(gust, 0), z=10 * wave(t, 2, 0.45) + 4 * wave(t, 7))

    def death(p, t):
        """It breaks in the middle, and everybody is awake."""
        s = t * 2.0
        jolt = settle(s, 0, 1, 9, 5)
        k = ease(s, (0.25, 0), (1.0, 1, "in"), (1.1, 0.96), (1.2, 1))
        p.move("stack", 0, 0, -0.55 * k)
        p.turn("stack", x=-16 * k + 2 * jolt, y=10 * k)
        p.size("stack", (1 + 0.14 * k, 1 + 0.14 * k, 1 - 0.50 * k))
        up = ease(s, (0.05, 0), (1.0, 1, "in"))
        n = max(0.02, 1 - ease(s, (0.5, 0), (1.05, 1)))
        p.move("kid", 0.2 * up, 0.5 * up, 1.1 * up)
        p.size("kid", (n, n, n))
        wings(p, 50 * math.sin(s * 30), 30 * math.sin(s * 30 - 0.8))
        for i, (x, y, z, _) in enumerate(SLEEP):
            g = ease(s, (0.08 + 0.05 * i, 0), (0.75 + 0.05 * i, 1, "in"))
            j = max(0.02, 1 - ease(s, (0.35 + 0.05 * i, 0), (0.75 + 0.05 * i, 1)))
            p.move(f"hang{i}", 0.5 * x * g, 0.6 * y * g, 0.9 * g)
            p.turn(f"hang{i}", x=170 * ease(s, (0.08, 0), (0.35, 1)) + 20 * math.sin(s * 30 + i))
            p.size(f"hang{i}", (j, j, j))
        p.turn("sock", x=-50 * k)
        p.turn("sock2", x=-25 * k)
        p.size("steam", (1 + 2 * ease(s, (0.2, 0), (0.5, 1), (1.6, -0.45)),) * 3)
        for q in ("steam2", "steam3"):
            p.size(q, (max(0.001, 0.4 - k),) * 3)
        p.size("glow", (max(0.001, 1 - k),) * 3)

    m.clip("idle", 9.0, idle, True)
    m.clip("work", 5.6, idle, True)
    m.clip("death", 2.0, death)
