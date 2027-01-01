"""How the Recall Lotus lives: it thinks of one thing after another, and the seed of each lifts; the frog counts along, and when one has come
out too far it calls it back."""
import math

from mathutils import Matrix, Vector

from model import ease, settle, wave

ORDER = (12, 3, 7, 0, 14, 9, 1, 5)


def clips(m):
    import recall_lotus as T
    n = len(T.SEEDS)
    N = Vector(T.N)
    rows = (-158, -112, -66, -22, 28, 152)
    hinge = [(Vector(T.X) * math.cos(math.radians(a)) + Vector(T.U) * math.sin(math.radians(a))).cross(N) for a in rows]

    def seed(p, i, k, big=0.35):
        """0 in its hole, 1 out of it."""
        v = N * (0.24 * k)
        p.move(f"seed{i}", *v)
        p.size(f"seed{i}", 1 + big * k)
        p.r[f"seed{i}"] = Matrix.Rotation(math.pi * min(1.0, 1.25 * k), 3, Vector(T.X))         # its bright side comes up

    def petal(p, i, k):
        """By degrees, up toward the pod when above 0."""
        p.r[f"petal{i}"] = Matrix.Rotation(math.radians(k), 3, hinge[i]) @ p.r[f"petal{i}"]

    def air(p, t, much=1.0):
        p.turn("stem", x=0.8 * much * wave(t, 2, 0.1), y=0.9 * much * wave(t, 1, 0.3))
        p.turn("pod", x=1.2 * much * wave(t, 2, 0.25), y=1.5 * much * wave(t, 1, 0.45))
        for i in range(6):
            petal(p, i, 3.0 * wave(t, 3, 0.17 * i))
        for i in range(3):
            p.turn(f"pad{i}", x=1.6 * wave(t, 2, 0.3 * i), y=1.6 * wave(t, 3, 0.21 * i))

    def idle(p, t):
        s = t * 16
        air(p, t)
        look = 0.0
        for j, i in enumerate(ORDER):
            a = 2 * j + 0.1
            k = ease(s, (a, 0), (a + 0.5, 1, "out"), (a + 1.25, 0.85), (a + 1.75, 0, "in"))
            seed(p, i, k)
            x = float((T.spot(i) - T.FROG)[0])
            look += -math.degrees(math.atan2(-x, 2.0)) * ease(s, (a + 0.1, 0), (a + 0.5, 1), (a + 1.6, 1), (a + 2.0, 0))
        # it sits with its back to no one: a glance over the shoulder, and the throat goes
        hop = ease(s, (12.5, 0), (12.7, 1, "out"), (12.95, 0, "in"))
        sit = settle(s, 12.95, 1, 4, 6)
        p.move("frog", 0, 0, 0.16 * hop)
        p.size("frog", (1 - 0.05 * hop + 0.05 * sit, 1 - 0.05 * hop, 1 + 0.12 * hop - 0.07 * sit))
        p.turn("froghead", x=-10 - 6 * wave(t, 8), z=0.5 * look)
        c = max(0.0, math.sin(2 * math.pi * 12 * t)) ** 0.6 * (1 if int(t * 12) % 3 else 0)
        p.size("throat", (1 + 0.55 * c, 1 + 0.75 * c, 1 + 0.45 * c))

    def work(p, t):
        """It goes through all it knows of storms: light runs round the pod, ring by ring, and the middle one jumps."""
        air(p, t)
        for i, (r, a) in enumerate(T.SEEDS):
            if i == 0:
                k = max(0.0, math.sin(2 * math.pi * 4 * t)) ** 2
            else:
                turns = 2 if r < 0.6 else -1
                k = max(0.0, math.cos(a - 2 * math.pi * turns * 2 * t)) ** 4
            seed(p, i, 0.9 * k, 0.45)
        shake = 1.3 * math.sin(2 * math.pi * 16 * t)
        p.turn("pod", y=shake)
        q = abs(math.sin(2 * math.pi * 4 * t))
        p.size("frog", (1 + 0.03 * q, 1 + 0.03 * q, 1 - 0.06 * q))
        p.turn("froghead", x=-16, z=16 * math.sin(2 * math.pi * 2 * t))
        p.size("throat", (1 + 0.5 * q, 1 + 0.7 * q, 1 + 0.4 * q))

    def death(p, t):
        """It forgets: one seed after another goes dark, the last rolls out; then the pod is only a pod, and nods to the ground. The frog goes."""
        s = t * 3.0
        order = [0, 3, 1, 4, 2, 5] + [6 + (k * 3) % 10 for k in range(10)]
        for k, i in enumerate(order):
            a = 0.05 + 0.055 * k
            up = ease(s, (a, 0), (a + 0.10, 0.8, "out"), (a + 0.22, 0.2, "in"))
            gone = ease(s, (a + 0.10, 1), (a + 0.24, 0.02))
            p.move(f"seed{i}", *(N * (0.24 * up - 0.10 * (1 - gone))))
            p.size(f"seed{i}", gone * (1 + 0.3 * up))
            p.r[f"seed{i}"] = Matrix.Rotation(math.pi * min(1.0, 1.25 * up), 3, Vector(T.X))
        nod = ease(s, (0.85, 0), (1.75, 1, "in"))
        j = settle(s, 1.75, 1, 3, 5)
        p.turn("pod", x=46 * nod + 4 * j, y=-7 * nod)
        p.size("pod", (1 - 0.06 * nod, 1 - 0.06 * nod, 1 - 0.16 * nod))
        p.turn("stem", x=38 * nod + 2 * j, y=6 * nod)
        p.size("stem", (1, 1, 1 - 0.34 * nod))
        for i in range(6):
            w = ease(s, (0.9 + 0.07 * i, 0), (1.7 + 0.07 * i, 1))
            petal(p, i, -16 * w)
            p.size(f"petal{i}", (1 - 0.15 * w,) * 3)
        jump = ease(s, (0.95, 0), (1.55, 1))
        two = ease(s, (1.70, 0), (2.25, 1))
        duck = ease(s, (0.70, 0), (0.92, 1), (1.02, 0))
        z = 0.75 * math.sin(math.pi * jump) - 0.50 * jump + 0.55 * math.sin(math.pi * two)
        p.move("frog", -0.55 * jump - 0.8 * two, -0.35 * jump - 0.45 * two, z)
        p.turn("frog", z=-50 * ease(s, (0.95, 0), (1.3, 1)))
        air_ = math.sin(math.pi * jump) + math.sin(math.pi * two)
        far = max(0.02, 1 - ease(s, (2.25, 0), (2.7, 1)))
        p.size("frog", (far * (1 - 0.1 * air_), far * (1 + 0.16 * air_), far * (1 - 0.18 * duck)))
        for i in range(3):
            w = ease(s, (1.1 + 0.15 * i, 0), (2.0 + 0.1 * i, 1))
            p.size(f"pad{i}", (1 - 0.1 * w, 1 - 0.1 * w, 1 - 0.55 * w))

    m.clip("idle", 16.0, idle, True)
    m.clip("work", 4.0, work, True)
    m.clip("death", 3.0, death, False)
