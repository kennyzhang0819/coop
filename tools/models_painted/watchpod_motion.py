"""How the Watchpod moves: the lantern hangs quite still, the eyes never do. Each turns in jumps, as eyes turn, and now and then all
of them have seen the same thing. Watching, the husk stands open and the stalks reach out to all sides."""
import math
import random

from mathutils import Matrix, Vector

from model import ease, hang, settle, tear, wave


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    hinge = {k: Vector(v) for k, v in m.hinges.items()}
    ways = {k: Vector(v) for k, v in m.ways.items()}
    low = rest["body"].z
    dice = random.Random(5)
    # each eye's own glances: (when, yaw, pitch), and back to rest at the end
    glances = [sorted((dice.uniform(0.04, 0.93), dice.uniform(-46, 46), dice.uniform(-24, 30)) for _ in range(5)) for _ in range(7)]

    def trail(loop, wind=(0, 0, 0), heavy=1.5):
        def after(poses, seconds):
            hang(poses, seconds, [(f"stalk{k}", rest[f"stalkb{k}"]) for k in range(7)], loop, stiff=150, damp=7, weight=heavy * 0.3, wind=wind, limit=35)
            hang(poses, seconds, [(f"stalkb{k}", rest[f"eye{k}"]) for k in range(7)], loop, stiff=110, damp=6, weight=heavy * 0.5, wind=wind, limit=45)
        return after

    def husk(p, deg, lag=lambda k: 0.0):
        for k in range(5):
            p.r[f"seg{k}"] = Matrix.Rotation(math.radians(-(deg + lag(k))), 3, hinge[f"seg{k}"])

    def crown(p, deg, lag=lambda k: 0.0):
        """+ lifts it."""
        for k in range(5):
            p.r[f"leaf{k}"] = Matrix.Rotation(math.radians(-(deg + lag(k))), 3, hinge[f"leaf{k}"])

    def stalks(p, deg, knee=0.0, long=1.0):
        """+ raises them outward."""
        for k in range(7):
            f = 1.0 if k < 6 else 0.0
            p.r[f"stalk{k}"] = Matrix.Rotation(math.radians(-deg * f), 3, hinge[f"stalk{k}"])
            p.r[f"stalkb{k}"] = Matrix.Rotation(math.radians(-knee * f), 3, hinge[f"stalk{k}"])
            if f:
                p.size(f"stalk{k}", long)
                p.size(f"eye{k}", 1 / max(long, 0.2))

    def look(p, k, yaw, pitch):
        w = ways[f"eye{k}"]
        side = Vector((-w.y, w.x, 0)).normalized()
        p.r[f"eye{k}"] = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(-pitch), 3, side)

    def toward(p, k, to, share=1.0):
        """Turns an eye to a direction of the model."""
        w = ways[f"eye{k}"]
        q = w.rotation_difference(Vector(to).normalized())
        from mathutils import Quaternion
        p.r[f"eye{k}"] = Quaternion().slerp(q, share).to_matrix()

    def own_glance(k, t):
        keys = [(0.0, 0.0, 0.0)] + glances[k] + [(0.96, 0.0, 0.0)]
        yaw = pitch = 0.0
        for a, b in zip(keys, keys[1:]):
            if t >= b[0]:
                f = min((t - b[0]) / 0.010, 1.0)
                yaw, pitch = a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
        return yaw, pitch

    def idle(p, t):
        b = wave(t, 2)
        p.move("body", 0.02 * wave(t, 1, 0.1), 0.02 * wave(t, 1, 0.35), 0.045 * b)
        p.turn("body", x=3 * wave(t, 1, 0.2), y=2.5 * wave(t, 2, 0.3), z=10 * wave(t, 1))
        husk(p, 1.5 + 1.5 * wave(t, 2, -0.1))
        crown(p, 2 + 3 * wave(t, 2, -0.12))
        p.size("light", 1 + 0.06 * wave(t, 4))
        stalks(p, 2 * wave(t, 2, 0.1))
        all_ = ease(t, (0.52, 0), (0.535, 1), (0.66, 1), (0.675, 0))         # all at once
        spot = Vector((1.0, 0.9 - 2.2 * ease(t, (0.56, 0), (0.64, 1)), -0.15))
        for k in range(7):
            if all_ > 0:
                toward(p, k, spot, all_)
            else:
                look(p, k, *own_glance(k, t))

    def walk(p, t):
        w = 2 * math.pi
        p.move("body", 0, 0.03 * math.sin(w * t), 0.04 * math.sin(w * (t + 0.2)))
        p.turn("body", y=13 + 2.5 * math.sin(w * (t + 0.1)), x=3 * math.sin(w * t))
        husk(p, 0)
        crown(p, 6 + 5 * math.sin(w * (2 * t)))
        stalks(p, -6)
        for k in range(7):
            f = [0, 0, 0.9, 0.55, 0.9, 0, 0][k] if k < 6 else 0
            toward(p, k, (1, 0.25 * math.sin(w * t + k), 0.0), 0.75 - 0.75 * (f > 0.6))

    def attack(p, t):
        """It has no weapon; the contract wants a blow of everybody: all eyes at you."""
        k_ = ease(t, (0, 0), (0.2, 1, "out"), (0.7, 1), (1, 0))
        p.move("body", 0.06 * k_, 0, 0)
        stalks(p, 10 * k_)
        for k in range(7):
            toward(p, k, (1, 0, 0), k_)

    def open_(p, t, k=1.0):
        """The set form, or part of the way to it."""
        b = wave(t, 2)
        p.move("body", 0, 0, (0.16 + 0.025 * b) * k)
        husk(p, (82 + 2.5 * b) * k, lambda i: 2 * wave(t, 2, i / 5) * k)
        crown(p, 34 * k + 2 * b * k)
        p.size("light", 1 + (0.55 + 0.08 * wave(t, 3)) * k)
        stalks(p, (24 + 2 * b) * k, 14 * k, 1 + 0.42 * k)

    def s_idle(p, t):
        """Slow round and round, each eye its own way outward."""
        open_(p, t)
        p.turn("body", z=360 * t)
        for k in range(7):
            yaw, pitch = own_glance(k, t)
            look(p, k, 0.55 * yaw + (0 if k < 6 else -720 * t), 0.5 * pitch - 12)

    def set_(p, t):
        s = t * 0.7
        k = ease(s, (0.10, 0), (0.42, 1.10, "out"), (0.56, 0.97), (0.66, 1))
        duck = ease(s, (0, 0), (0.10, 1), (0.20, 0))
        open_(p, 0.0, k)
        p.turn("body", z=-30 * duck)
        husk(p, 82 * k - 6 * duck)
        for i in range(7):
            look(p, i, 0, -12 * k)

    def grow(p, t):
        """A green bud, a lantern that lights up, and then the eyes drop out one after the other and open."""
        h = ease(t, (0.10, 0), (0.50, 1))
        p.size("body", 0.50 + 0.50 * h)
        p.move("body", 0, 0, 0.04 * wave(t, 2) + 0.10 * (1 - h))
        p.turn("body", z=-160 * (1 - ease(t, (0, 0), (0.8, 1))))
        crown(p, -64 * (1 - ease(t, (0.15, 0), (0.45, 1.1), (0.55, 1))))
        husk(p, 20 * ease(t, (0.42, 0), (0.50, 1), (0.84, 1), (0.92, 0)))
        p.size("light", max(0.02, ease(t, (0.30, 0), (0.46, 1.3), (0.56, 1))))
        for k in range(7):
            a = 0.46 + 0.055 * ((k * 3) % 7)
            q = ease(t, (a, 0), (a + 0.08, 1.12, "out"), (a + 0.13, 1))
            p.r[f"stalk{k}"] = Matrix.Rotation(math.radians(60 * (1 - min(q, 1)) * (k < 6)), 3, hinge[f"stalk{k}"])
            p.size(f"stalk{k}", max(0.02, q))
            look(p, k, 50 * math.sin(k * 2.2 + t * 40) * ease(t, (a + 0.05, 0), (a + 0.08, 1), (0.95, 0)), 0)

    DOWN = 1.05

    def fall(p, s, z):
        k = ease(s, (0.06, 0), (DOWN, 1, "in"))
        p.move("body", 0, 0, -(low - z) * k)
        return k

    def was_open(s, was):
        return was * (1 - ease(s, (0, 0), (0.6, 1)))

    def wither(was):
        def fn(p, t):
            """The lantern goes out; the eyes look at each other, one by one they look down."""
            s = t * 2.5
            k = fall(p, s, 0.50)
            o = was_open(s, was)
            land = ease(s, (DOWN - 0.03, 0), (DOWN + 0.12, 1, "out"))
            jolt = settle(s, DOWN, 1, 4, 6)
            tip = ease(s, (DOWN, 0), (DOWN + 0.55, 1, "in"))
            p.turn("body", x=9 * math.sin(s * 7) * (1 - land) * min(s * 3, 1) + 52 * tip + 2 * jolt, y=7 * math.cos(s * 7) * (1 - land) * min(s * 3, 1), z=-60 * ease(s, (0, 0), (DOWN, 1)))
            p.move("body", 0, 0, -0.14 * tip)
            husk(p, 82 * o + 10 * tip)
            crown(p, 34 * o + 30 * k * (1 - land) - 24 * tip)
            p.size("light", max(0.02, 1 - ease(s, (0, 0), (0.7, 1)) + 0.25 * ease(s, (0.8, 0), (0.84, 1), (0.95, 0))))
            stalks(p, 24 * o + 22 * k * (1 - land) + 30 * land, 14 * o + 24 * land, 1 + 0.42 * o)
            for i in range(7):
                a = ease(s, (0.10 + 0.05 * i, 0), (0.18 + 0.05 * i, 1))
                d = ease(s, (1.0 + 0.11 * i, 0), (1.25 + 0.11 * i, 1))
                look(p, i, 42 * a * (1 - d) * (1 if i % 2 else -1), 16 * a * (1 - d) - 58 * d)
        return fn

    def shatter(was):
        torn = {}

        def fn(p, t):
            """Eyes everywhere."""
            s = t * 2.0
            boom = ease(s, (0, 0), (0.06, 1, "out"))
            k = fall(p, s, 0.26)
            land = ease(s, (DOWN - 0.03, 0), (DOWN + 0.10, 1, "out"))
            p.turn("body", x=210 * ease(s, (0, 0), (DOWN, 1)), y=-30 * boom * (1 - k), z=40 * k)
            husk(p, 100 * boom * (1 - 0.3 * land), lambda i: 18 * math.sin(i * 2) * boom)
            crown(p, 40 * boom)
            p.size("light", max(0.001, (1 + 2 * boom) * (1 - ease(s, (0.05, 0), (0.18, 1)))))
            stalks(p, 50 * boom, 30 * boom)
            V3 = [(2.0, 0.6), (1.0, 1.9), (-1.2, 1.6), (-2.0, -0.2), (-0.9, -1.8), (1.2, -1.6), (2.6, -0.4)]
            tear(p, s, torn, [(f"eye{i}", (V3[i][0], V3[i][1], 2.6 + 0.5 * (i % 3)), (500 * math.sin(i + 1), 620 * math.cos(i), 90), (0.108, 0.094)[i % 2] if i < 6 else 0.15, turn(x=70 * math.sin(i * 2), y=-50 * math.cos(i), z=60 * i)) for i in range(7)]
                 + [("seg1", (-1.3, 1.4, 3.0), (200, 90, 160), 0.05, turn(x=70)), ("seg3", (0.4, -1.9, 2.6), (-200, 60, 90), 0.05, turn(x=-70))])
        return fn

    def burn(was):
        def fn(p, t):
            """A paper lantern that has caught fire: up, bright, and then only the wire of it."""
            s = t * 2.3
            fire = ease(s, (0, 0), (0.1, 1), (1.0, 0.9), (1.3, 0))
            late = ease(s, (0.1, 0), (1.1, 1))
            k = ease(s, (0.40, 0), (DOWN + 0.1, 1, "in"))
            land = ease(s, (DOWN + 0.07, 0), (DOWN + 0.2, 1, "out"))
            o = was_open(s, was)
            p.move("body", 0.05 * math.sin(s * 12) * fire, 0, 0.30 * ease(s, (0, 0), (0.40, 1, "out"), (0.8, 0)) - (low - 0.40) * k)
            p.turn("body", x=14 * math.sin(s * 9) * fire + 60 * land, z=200 * ease(s, (0, 0), (DOWN, 1)))
            husk(p, 82 * o + 26 * late, lambda i: 10 * math.sin(s * 23 + i * 2) * fire)
            for i in range(5):
                p.size(f"seg{i}", max(0.10, 1 - 0.9 * ease(s, (0.15 + 0.08 * i, 0), (0.95 + 0.08 * i, 1))))
                p.size(f"leaf{i}", max(0.15, 1 - 0.8 * late))
            crown(p, 34 * o + 30 * fire)
            p.size("light", max(0.001, (1 + 1.1 * fire) * (1 - ease(s, (0.7, 0), (1.15, 1)))))
            stalks(p, 24 * o + 20 * fire - 20 * land, 14 * o + 20 * late)
            for i in range(7):
                look(p, i, 60 * math.sin(s * 21 + i * 1.9) * fire, 30 * math.cos(s * 17 + i) * fire - 30 * land)
                p.size(f"eye{i}", max(0.35, 1 - 0.65 * ease(s, (0.5 + 0.1 * i, 0), (0.62 + 0.1 * i, 1))))
        return fn

    m.info["air"] = True
    m.info["down"] = DOWN
    m.clip("idle", 8.0, idle, True, trail(True))
    m.clip("walk", 1.8, walk, True, trail(True, (-7, 0, 0)))
    m.clip("attack", 0.9, attack, False, hit=0.2)
    m.clip("set", 0.7, set_, False)
    m.clip("s_idle", 9.0, s_idle, True)
    m.clip("grow", 3.0, grow, False)
    for pre, was in (("", 0), ("s_", 1)):
        m.clip(pre + "death", 2.5, wither(was), False, fades=[0.3, 2.0])
        m.clip(pre + "death2", 2.0, shatter(was), False)
        m.clip(pre + "death3", 2.3, burn(was), False)
