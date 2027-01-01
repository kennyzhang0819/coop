"""How the Auto-gun moves: it is a toy that takes itself seriously."""
import math

from mathutils import Matrix, Vector

from men import turn
from model import ease, settle, tear, wave

SHUT = 92                        # how far a side is folded up when it is still a crate


def clips(m, sides):
    def fold(p, i, k):
        a = math.radians(sides[i])
        p.r[f"flap{i}"] = Matrix.Rotation(math.radians(-SHUT * k), 3, Vector((-math.sin(a), math.cos(a), 0))) @ p.r[f"flap{i}"]

    def stand(p, lift=1.0):
        """lift: how far the post is out of the crate."""
        p.move("post", 0, 0, -0.34 * (1 - lift))

    def idle(p, t):
        """It looks about, turns its crank a notch now and then, and opens its lid to hear better."""
        yaw = ease(t, (0.05, 0), (0.12, 26, "out"), (0.34, 26), (0.42, -24, "out"), (0.64, -24), (0.72, 0, "out"))
        nod = ease(t, (0.36, 0), (0.42, -9), (0.46, 3), (0.50, 0))
        p.turn("house", z=yaw, y=nod + 1.5 * wave(t, 2))
        n = 72 * sum(ease(t, (a, 0), (a + 0.03, 1.15, "out"), (a + 0.05, 1)) for a in (0.20, 0.25, 0.55, 0.80, 0.85))
        p.turn("crank", y=n).turn("barrels", x=n)
        p.turn("hood", y=-16 * ease(t, (0.74, 0), (0.77, 1, "out"), (0.93, 1), (0.96, 0, "in")) + 2 * wave(t, 2, 0.1))
        p.move("post", 0, 0, 0.006 * wave(t, 2))

    def attack(p, t):
        """One shot: the barrels jump on by one, the crank with them, and the whole thing hops on its feet."""
        s = t * 0.5
        k = ease(s, (0, 0.2), (0.02, 1, "out"), (0.26, 0))
        n = ease(s, (0, 0), (0.05, 0), (0.17, 1.12, "out"), (0.24, 1))
        p.turn("barrels", x=72 * n).turn("crank", y=72 * n)
        p.move("house", -0.055 * k, 0, 0.008 * k).turn("house", y=-7 * k)
        p.turn("hood", y=-13 * ease(s, (0, 0), (0.05, 1, "out"), (0.20, -0.2), (0.3, 0)))
        p.move("post", 0, 0, -0.022 * k)
        for i in range(4):
            fold(p, i, 0.035 * k)

    def born(p, t):
        """It falls as a crate, the sides clap down one after another, and up comes the gun and shakes itself."""
        s = t * 1.1
        drop = ease(s, (0, 1), (0.16, 0, "in"))
        j = settle(s, 0.16, 1, 6, 10)
        p.move("base", 0, 0, 1.3 * drop + 0.05 * max(0.0, j))
        p.turn("base", x=10 * drop + 4 * j, y=-14 * drop)
        for i in range(4):
            a = 0.24 + 0.055 * i
            fold(p, i, ease(s, (a, 1), (a + 0.10, -0.03, "in"), (a + 0.14, 0.07, "out"), (a + 0.19, 0)))
        rise = ease(s, (0.34, 0), (0.58, 1.12, "out"), (0.68, 0.97), (0.76, 1))
        k = min(rise, 1)
        p.size("post", 0.42 + 0.58 * k).move("post", 0, 0, -0.06 * (1 - k) + 0.05 * max(0.0, rise - 1))
        p.move("house", -0.16 * (1 - min(rise, 1)), 0, -0.10 * (1 - min(rise, 1)))
        p.size("barrels", (0.55 + 0.45 * ease(s, (0.55, 0), (0.72, 1, "out")), 1, 1))
        p.turn("house", z=-200 * ease(s, (0.40, 1), (0.80, 0)), y=8 * settle(s, 0.72, 1, 5, 8))
        p.turn("barrels", x=720 * ease(s, (0.6, 0), (1.1, 1, "out")))
        p.turn("crank", y=720 * ease(s, (0.6, 0), (1.1, 1, "out")))
        p.turn("hood", y=-34 * ease(s, (0.60, 0), (0.68, 1, "out"), (0.84, 0)))

    def death(p, t):
        """Run down: the crank turns slower, the gun bows, and the post sinks back into the crate."""
        s = t * 1.5
        bow = ease(s, (0.10, 0), (0.55, 1, "in"))
        j = settle(s, 0.55, 1, 5, 8)
        sink = ease(s, (0.55, 0), (1.05, 1, "in"))
        p.turn("barrels", x=300 * ease(s, (0, 0), (0.8, 1, "out"))).turn("crank", y=300 * ease(s, (0, 0), (0.8, 1, "out")))
        p.turn("house", y=36 * bow - 5 * j, z=22 * bow)
        p.turn("hood", y=-60 * ease(s, (0.5, 0), (0.62, 1, "out")) + 8 * j)
        p.move("post", 0, 0, -0.16 * sink).turn("post", x=13 * sink, y=7 * sink)
        for i in range(4):
            fold(p, i, (0.12 if i % 2 else 0.05) * sink)
    torn = {}

    def burst(p, t):
        s = t * 1.4
        fl = [(f"flap{i}", (2.0 * math.cos(math.radians(a)), 2.0 * math.sin(math.radians(a)), 3.0 + 0.4 * i), (200, 300 - 150 * i, 120), 0.03, turn(x=6 * i, z=40 * i)) for i, a in enumerate(sides)]
        tear(p, s, torn, [("house", (0.5, 0.3, 4.3), (160, 420, 100), 0.13, turn(x=70, z=50)), ("barrels", (1.9, -0.7, 3.4), (100, 520, 60), 0.11, turn(z=-40)), ("hood", (-1.4, 0.9, 4.2), (300, 300, 90), 0.05, turn(x=175)), ("crank", (-0.6, 1.9, 3.0), (200, 500, 200), 0.03, turn(x=80)), *fl])
        p.turn("post", y=16 * ease(s, (0.05, 0), (0.25, 1, "out")))

    def burnt(p, t):
        """The powder in the hopper catches: it fires wildly round and round until nothing is left."""
        s = t * 1.7
        w = ease(s, (0, 0), (1.0, 1))
        end = ease(s, (0.95, 0), (1.3, 1, "in"))
        j = settle(s, 1.3, 1, 5, 8)
        kick = abs(math.sin(s * 24)) * ease(s, (0, 1), (0.9, 1), (1.0, 0))
        p.turn("house", z=560 * w, y=-9 * kick + 30 * end - 4 * j).move("house", 0, 0, 0.03 * kick)
        p.turn("barrels", x=1400 * w).turn("crank", y=1400 * w)
        p.turn("hood", y=-46 * kick - 20 * end)
        p.move("post", 0, 0, -0.20 * end).turn("post", x=-18 * end)
        for i in range(4):
            fold(p, i, 0.10 * kick * (1 if i % 2 else 0.5) + 0.07 * end)
    m.clip("idle", 5.0, idle, True)
    m.clip("attack", 0.5, attack, False, hit=0.02)
    m.clip("born", 1.1, born, False)
    m.clip("death", 1.5, death, False)
    m.clip("death2", 1.4, burst, False)
    m.clip("death3", 1.7, burnt, False)
