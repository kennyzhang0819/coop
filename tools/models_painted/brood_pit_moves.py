"""The Brood Pit by day: the old one goes round her eggs, pushes one right with the beak, looks who is there, and nods off over it."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def egg(p, i, s, x, z):
        """Rocks on the spot it lies on."""
        p.turn(f"egg{i}", x=x, y=z)

    def idle(p, t):
        s = t * 10.0
        b = wave(t, 3)
        a = ease(s, (0.6, 0), (1.3, 1), (2.6, 1), (3.3, 0))            # to the one on her left
        c = ease(s, (3.3, 0), (4.0, 1), (5.2, 1), (5.9, 0))            # and on her right
        poke = ease(s, (1.6, 0), (1.75, 1), (1.95, 0), (2.1, 1), (2.35, 0))
        poke2 = ease(s, (4.3, 0), (4.45, 1), (4.75, 0))
        who = ease(s, (6.0, 0), (6.3, 1), (7.1, 1), (7.4, 0))            # who is there?
        nod = ease(s, (7.4, 0), (8.9, 1, "in"), (9.02, 1.06), (9.14, -0.25, "out"), (9.6, 0))
        bow = max(a, c)
        z = 21 * a - 21 * c
        p.turn("neck", y=20 * bow + 3 * b - 6 * who + 6 * nod, z=z * 0.55, x=-3 * a + 3 * c)
        p.turn("neck2", y=24 * bow + 2 * b - 4 * who + 9 * nod, z=z * 0.5)
        p.turn("neck3", y=12 * bow - 3 * b + 12 * nod, z=z * 0.35)
        p.turn("head", y=10 * bow + 11 * max(poke, poke2) + 24 * nod - 3 * who, x=17 * who - 12 * a + 12 * c, z=8 * who)
        p.turn("jaw", y=6 * max(0, math.sin(s * 9)) * bow + 5 * max(0, nod))
        shut = max(ease(s, (0.25, 0), (0.33, 1), (0.42, 0)), ease(s, (6.55, 0), (6.63, 1), (6.73, 0)), ease(s, (7.4, 0), (8.4, 1), (9.02, 1), (9.08, 0)))
        p.move("lid", 0.012 * shut, 0, -0.050 * shut)
        p.size("matron", (1, 1 + 0.016 * b, 1 + 0.016 * b))
        egg(p, 0, s, 13 * settle(s, 1.72, 1, 1.5, 2.2) - 9 * settle(s, 2.1, 1, 1.5, 2.2), 0)
        egg(p, 1, s, -13 * settle(s, 4.42, 1, 1.5, 2.2), 4 * settle(s, 4.42, 1, 1.9, 2.4))
        egg(p, 2, s, 9 * settle(s, 6.9, 1, 3, 3.5), -7 * settle(s, 9.05, 1, 2.4, 3))      # that one kicked
        for i in range(3):
            k = 1 + 0.018 * wave(t, 5, 0.3 * i)
            p.size(f"egg{i}", (k, k, 1 + 0.018 * wave(t, 5, 0.3 * i + 0.5)))

    def after(poses, seconds):
        hang(poses, seconds, [("ends", rest["ends"] + Vector((0.02, 0, -0.18)))], True, stiff=60, damp=6, weight=5, limit=50)

    def death(p, t):
        """The fence falls out, the eggs run, and she lays her head down where they were."""
        s = t * 2.2
        jolt = settle(s, 0.0, 1, 9, 5)
        k = ease(s, (0.25, 0), (1.0, 1, "in"))
        late = ease(s, (0.6, 0), (1.5, 1, "in"), (1.62, 0.95), (1.75, 1))
        p.move("nest", 0.03 * jolt, 0.02 * jolt, 0)
        p.size("nest", (1 + 0.04 * k, 1 + 0.04 * k, 1 - 0.34 * k))
        p.size("fence", (1 + 0.05 * k, 1 + 0.05 * k, 1 - 0.45 * late))
        p.turn("fence", z=14 * k, x=5 * late)
        for i in range(3):
            q = ease(s, (0.15 + 0.22 * i, 0), (0.22 + 0.22 * i, -0.22), (0.45 + 0.22 * i, 1, "in"))
            p.size(f"egg{i}", (1 + 0.22 * max(q, 0) - 0.1 * min(q, 0), 1 + 0.22 * max(q, 0), max(0.10, 1 - 0.90 * q)))
        p.size("small", (1 + 0.1 * k, 1 + 0.1 * k, 1 - 0.75 * k))
        up = ease(s, (0, 0), (0.25, 1, "out"), (0.6, 0))
        p.turn("neck", y=-16 * up + 38 * late, z=9 * late)
        p.turn("neck2", y=-10 * up + 40 * late)
        p.turn("neck3", y=-6 * up + 22 * late)
        p.turn("head", y=-16 * up - 12 * late, x=26 * late)
        p.turn("jaw", y=26 * up + 12 * late)
        p.move("lid", 0.012 * late, 0, -0.050 * late)

    m.clip("idle", 10.0, idle, True, after)
    m.clip("work", 6.0, idle, True, after)
    m.clip("death", 2.2, death)
