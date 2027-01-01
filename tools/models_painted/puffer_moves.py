"""How the Puffer moves: he rolls. Standing he is a fat pup that cannot sit; told to go, he tucks in his head and lets himself fall."""
import math

from mathutils import Vector

from beasts_gait import turn
from model import ease, hang, settle, tear, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    LEGS = ("legF.L", "legF.R", "legB.L", "legB.R")
    R0 = 0.37      # of what he rolls on, hair and all
    mid = rest["body"].z

    def trail(loop):
        def after(poses, seconds):
            hang(poses, seconds, [("tail", rest["tail"] + Vector((-0.2, 0, 0.1)))] + [(f"ear.{s}", rest[f"ear.{s}"] + Vector((-0.05, 0.13 * k, 0.09))) for s, k in (("L", 1), ("R", -1))], loop, stiff=420, damp=12, weight=0, limit=40)
        return after

    def puff(p, k, wob=0.0):
        """Swollen by k; the ribs are pushed out with him."""
        bag(p, 1 + k + wob, 1 + k - wob, 1 + k * 0.9 - wob * 0.5)
        p.move("head", 0.30 * k, 0, 0)

    def bag(p, x, y, z, hoops=True):
        """His skin so much longer, wider, higher; the ribs go with it, each in its own frame, or they would be drawn out like wire."""
        p.size("sac", (x, y, z))
        p.move("ruff", 0.24 * max(0.0, x - 1) + 0.16 * max(0.0, y - 1), 0, 0.45 * min(0.0, z - 1) * 0.4)
        p.size("ruff", (1, 0.25 + 0.75 * y, 0.35 + 0.65 * min(z, 1.1)))
        if hoops:
            for i in range(4):
                for q in "LR":
                    at = rest[f"rib{i}.{q}"] - rest["body"]
                    p.move(f"rib{i}.{q}", at.x * (x - 1), at.y * (y - 1), at.z * (z - 1))
                    p.size(f"rib{i}.{q}", (x, y, max(z, 0.55)))

    def plant(p, down=0.0, tuck=0.0):
        """Legs keep their feet where they are while the body sinks by `down`; or are drawn up."""
        for l in LEGS:
            d = 1 if l[-1] == "L" else -1
            p.move(l, 0, -0.05 * d * tuck, down + 0.10 * tuck)
            p.size(l, 1 - 0.45 * tuck)
            p.turn(l, x=d * 50 * tuck, y=(-26 if "F" in l else 26) * tuck)

    def idle(p, t):
        b = wave(t, 2)
        hic = settle(t * 3.6, 2.30, 1, 3.2, 5)      # a hiccup lifts him off his feet, and he looks who did that
        up = max(0.0, math.sin(math.pi * min(max((t * 3.6 - 2.26) / 0.22, 0), 1)))
        look = ease(t, (0, 0), (0.1, 0), (0.18, 20), (0.34, 22), (0.42, 0), (0.70, 0), (0.76, -30), (0.90, -26), (1, 0))
        puff(p, 0.022 * b + 0.07 * up, 0.015 * wave(t, 4, 0.2) + 0.05 * hic)
        p.move("body", 0, 0.008 * wave(t, 1), 0.055 * up)
        p.turn("body", x=2.2 * wave(t, 1), z=look * 0.15)
        p.turn("head", z=look * 0.85, y=4 + 3 * b - 14 * up, x=look * 0.25)
        p.turn("ruff", z=look * 0.22, y=-5 * up)
        p.turn("jaw", y=10 + 5 * b + 22 * up)
        for s, q in (("L", 0.28), ("R", 0.52)):
            p.turn(f"ear.{s}", x=(1 if s == "L" else -1) * settle(t * 3.6, q * 3.6, 26, 4, 6))
        plant(p, 0.55 * -0.055 * up)

    STRIDE = 2 * math.pi * R0

    def walk(p, t):
        hop = abs(math.sin(2 * math.pi * t))
        p.move("body", 0, 0.012 * wave(t, 1), R0 - mid + 0.035 * hop)
        p.turn("body", y=360 * t)
        p.turn("body", x=4 * wave(t, 1, 0.2), z=3 * wave(t, 1))
        q = 0.035 * (1 - 2 * hop)      # flat as he lands, long as he flies: in the world, not in himself
        c, s = math.cos(2 * math.pi * t) ** 2, math.sin(2 * math.pi * t) ** 2
        bag(p, 1.02 + q * (c - s), 1.02 + q * 0.6, 1.02 - q * (c - s))
        p.move("head", -0.095, 0, -0.03)
        p.size("head", 0.86)
        p.turn("head", y=40)
        p.turn("jaw", y=-7)
        for e in "LR":
            p.turn(f"ear.{e}", y=-40)
        plant(p, 0, 1.0)

    def close(p, t):
        """The last stretch of his way: he rolls no more, he throbs; each landing blows him up a little further than he can bear."""
        walk(p, t)
        k = 0.17 + 0.07 * math.sin(2 * math.pi * t * 4)
        bag(p, 1 + k, 1 + k, 1 + k)
        p.turn("jaw", y=26)
        p.size("head", 0.95)
        p.move("body", 0, 0, 0.045)

    def attack(p, t):
        """He holds his breath: the last thing one sees of him."""
        s = t * 0.3
        k = ease(s, (0, 0), (0.05, -0.05), (0.20, 1), (0.25, 0.95), (0.3, 0))
        puff(p, 0.28 * k, 0.03 * math.sin(s * 150) * k)
        p.move("body", 0, 0, 0.09 * k)
        p.turn("head", y=-26 * k)
        p.turn("jaw", y=8 + 34 * k)
        plant(p, -0.05 * k)
        for e, d in (("L", 1), ("R", -1)):
            p.turn(f"ear.{e}", x=-d * 30 * k)
            for i in range(4):
                p.turn(f"rib{i}.{e}", x=-d * 7 * k)

    def born(p, t):
        """A limp skin with a pup in it, which fills in three gulps."""
        s = t * 1.5
        full = ease(s, (0.05, 0), (0.25, 0.35, "out"), (0.38, 0.30), (0.60, 0.70, "out"), (0.72, 0.64), (0.98, 1.08, "out"), (1.15, 0.98), (1.3, 1))
        wob = settle(s, 0.98, 1, 4, 5)
        gulp = sum(max(0.0, math.sin(math.pi * min(max((s - a) / 0.2, 0), 1))) for a in (0.05, 0.40, 0.76))
        f = 1 - full
        bag(p, 1 + 0.10 * f + 0.05 * wob, 1 + 0.14 * f - 0.05 * wob, 1 - 0.52 * f + 0.03 * wob)
        p.move("body", 0, 0, -0.17 * f)
        plant(p, 0.17 * f * 0.9)
        p.move("head", 0.02 * f, 0, 0.0)
        p.turn("head", y=14 * f - 24 * gulp, x=10 * wob)
        p.turn("jaw", y=8 + 26 * gulp)
        p.turn("body", x=6 * wob)

    torn = {}

    def burst(p, s, far, high):
        """The bag goes; hoops and knuckles fly, what is left of him lies flat in what he was full of."""
        b = ease(s, (0, 0), (0.07, 1, "out"), (0.11, 1), (0.16, 0, "in"))
        f = ease(s, (0.10, 0), (0.18, 0.75), (0.34, 1, "in"))
        jel = settle(s, 0.34, 1, 5, 6)
        p.move("body", 0, 0, 0.05 * b - 0.275 * f)
        pieces = []
        for i in range(4):
            for q, d in (("L", 1), ("R", -1)):
                pieces.append((f"rib{i}.{q}", ((1.2 - 0.9 * i) * far, d * (1.5 + 0.3 * i) * far, high - 0.4 * abs(i - 1.5)), (d * 420, 160 - 90 * i, 200 * d), 0.03, turn(x=d * 82, z=(30 - 40 * i) * d)))
        if s > 0.09:
            tear(p, s - 0.09, torn, pieces)
        elif s <= 0.02:
            torn.clear()
        if 0.09 < s < 0.14 and not torn:
            for name, *_ in pieces:
                torn[name] = (p.world(name)[1].copy(), p.world(name)[0].copy())
        bag(p, 1 + 0.34 * b + 0.20 * f + 0.02 * jel, 1 + 0.34 * b + 0.24 * f - 0.02 * jel, max(0.10, 1 + 0.30 * b - 0.88 * f + 0.03 * jel), s <= 0.09)
        p.turn("head", y=-30 * b + 20 * f, z=26 * f, x=16 * f)
        p.move("head", 0.03 * f, 0, 0.13 * f)
        p.turn("jaw", y=10 + 36 * b + 14 * f)
        p.turn("tail", y=30 * f)
        for l in LEGS:
            d = 1 if l[-1] == "L" else -1
            x = 1 if "F" in l else -1
            p.move(l, 0.07 * x * f, 0.09 * d * f, 0.19 * f - 0.05 * b)
            p.turn(l, x=d * 62 * f, z=d * x * 26 * f)
            p.size(l, 1 - 0.2 * f)

    def death(p, t):
        burst(p, t * 1.2, 0.8, 3.2)

    def death2(p, t):
        burst(p, t * 1.3, 1.6, 4.4)

    def death3(p, t):
        """Burnt he boils over: he leaks, and what comes out drives him round in circles until the skin is empty."""
        s = t * 1.9
        boil = ease(s, (0, 0), (0.25, 1), (0.45, 1))
        out = ease(s, (0.45, 0), (1.35, 1, "line"))
        fly = ease(s, (0.45, 0), (0.55, 1), (1.20, 1), (1.45, 0))
        a = 2 * math.pi * 1.6 * ease(s, (0.45, 0), (1.45, 1, "out"))
        f = out
        p.move("root", 0.30 * math.sin(a) * fly, 0.30 * (1 - math.cos(a)) * fly * 0.6, 0.22 * math.sin(math.pi * min(max((s - 0.45) / 0.95, 0), 1)) * (1 + 0.3 * math.sin(s * 30)))
        p.turn("root", z=math.degrees(a))
        p.turn("body", x=22 * math.sin(s * 31) * fly, y=24 * math.sin(s * 23) * fly)
        bag(p, 1 + 0.16 * boil - 0.02 * f + 0.03 * math.sin(s * 60) * boil * (1 - f), 1 + 0.16 * boil - 0.02 * f, max(0.12, 1 + 0.14 * boil * (1 - f) - 0.80 * f))
        p.move("body", 0, 0, -0.27 * f + 0.05 * boil * (1 - f))
        p.move("head", 0.02 * f, 0, 0.13 * f)
        p.turn("head", y=-20 * boil * (1 - f) + 18 * f, z=18 * f + 20 * math.sin(s * 27) * fly)
        p.turn("jaw", y=12 + 30 * boil * (1 - 0.6 * f))
        for i in range(4):
            for q, d in (("L", 1), ("R", -1)):
                p.turn(f"rib{i}.{q}", x=-d * 10 * boil * (1 - f) + d * 4 * f)
        for l in LEGS:
            d = 1 if l[-1] == "L" else -1
            x = 1 if "F" in l else -1
            p.move(l, 0.06 * x * f, 0.07 * d * f, 0.19 * f)
            p.turn(l, x=d * 55 * f, y=26 * math.sin(s * 34 + x + d) * (boil if s < 1.3 else 0) * (1 - f * 0.5))

    m.info["stride"] = STRIDE
    m.clip("idle", 3.6, idle, True, trail(True))
    m.clip("walk", STRIDE / 3.5, walk, True)
    m.clip("close", STRIDE / 3.5, close, True, stride=STRIDE)
    m.clip("attack", 0.3, attack, False, hit=0.2)
    m.clip("born", 1.5, born, False, trail(False))
    m.clip("death", 1.2, death, False, fades=[0.10, 0.55])
    m.clip("death2", 1.3, death2, False, fades=[0.10, 0.55])
    m.clip("death3", 1.9, death3, False, fades=[0.6, 1.6])
