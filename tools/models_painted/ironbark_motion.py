"""How the painted Ironbark moves: an old stag on four roots. He breathes, shakes his antlers, sets a root anew; he trots with
his weight; the bud at his gun's mouth closes round the light and bursts open with the shot, which goes down through all four legs."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, tear, wave
from plants_moves import reach

FEET = [(n, s, sx, q) for n, sx in (("F", 1), ("B", -1)) for s, q in (("L", 1), ("R", -1))]
ALL = [f"{n}.{s}" for n, s, _, _ in FEET]


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    LIPS = sum(b.startswith("lip") for b in m.bones)
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    leaves = [(f"leaf{k}.{s}", rest[f"leaf{k}.{s}"] + Vector(v)) for s, q in (("L", 1), ("R", -1)) for k, v in (("F", (0.28, q * 0.66, -0.2)), ("B", (-0.32, q * 0.66, -0.2)), ("H", (-0.46, q * 0.44, -0.2)))]
    crown = [("crown0", Vector((-0.90, 0.14, 1.60))), ("crown1", Vector((-0.78, -0.36, 1.80)))]
    beard = [(f"beard{k}", rest[f"beard{k}"] + Vector((0.05, 0, -0.36))) for k in range(3)]

    def trail(loop, wind=(0, 0, 0), loose=1.0):
        def after(poses, seconds):
            hang(poses, seconds, crown, loop, stiff=230 / loose, damp=7, weight=0, wind=wind, limit=15 * loose)
            hang(poses, seconds, leaves, loop, stiff=170 / loose, damp=7.5, weight=0, wind=wind, limit=26)
            hang(poses, seconds, beard, loop, stiff=70, damp=5, weight=6, wind=wind, limit=46)
        return after

    def feet(p, at=None):
        for n, s, sx, q in FEET:
            k = f"{n}.{s}"
            x, y, z, pitch = (at or {}).get(k, (0, 0, 0, 0))
            reach(p, f"leg{k}", f"shin{k}", f"foot{k}", rest[f"foot{k}"] + Vector((x, y, z)), (sx * 0.8, q * 0.7, 0.9))
            p.to(f"foot{k}", turn(y=pitch))

    def bud(p, open_, each=0.0, t=0.0):
        """Degrees the petals stand out (+) or close (-) from their rest; each: how much they differ."""
        for k in range(LIPS):
            a = 2 * math.pi * (k + 0.5) / LIPS
            p.r[f"lip{k}"] = Matrix.Rotation(math.radians(open_ + each * math.sin(2 * math.pi * t + 2.1 * k)), 3, Vector((0, -math.sin(a), math.cos(a))))

    def idle(p, t):
        p.turn("turret", z=7 * ease(t, (0, 0), (0.10, 1), (0.26, 1), (0.44, -1), (0.56, -1), (0.70, 0.4), (0.94, 0)))      # the trunk creaks round a little after his look
        b, s = wave(t, 2), wave(t, 2, 0.20)
        # he shakes his antlers once, later he lifts a root and sets it anew
        shake = math.sin(2 * math.pi * 7.0 * (t - 0.20) * 1.6) * ease(t, (0.20, 0), (0.24, 1), (0.30, 0.55), (0.37, 0))
        paw = ease(t, (0.58, 0), (0.66, 1), (0.74, 0.85), (0.79, 0, "in"))
        lean = ease(t, (0.52, 0), (0.62, 1), (0.76, 1), (0.88, 0))
        jolt = settle(t * 6, 0.79 * 6, 1, 2.2, 5)
        p.move("hull", 0.008 * s - 0.03 * lean, 0.022 * b * (1 - lean) + 0.065 * lean, -0.05 - 0.016 * b - 0.012 * jolt)
        p.turn("hull", x=0.9 * b - 2.4 * lean, y=0.9 * s - 1.5 * lean, z=1.2 * wave(t, 1))
        p.turn("head", x=11 * shake, z=ease(t, (0, 0), (0.08, 9), (0.18, 9), (0.26, 0), (0.44, -12), (0.56, -12), (0.64, 10), (0.80, 10), (0.94, 0)) + 5 * shake, y=2.2 * wave(t, 2, 0.3) + 7 * lean)
        for i, (n, _) in enumerate(crown):
            p.turn(n, x=1.8 * wave(t, 2, 0.3 + 0.2 * i), y=1.5 * wave(t, 3, 0.13 * i))
        for i, k in enumerate("FBH"):
            for s_, q in (("L", 1), ("R", -1)):
                p.turn(f"leaf{k}.{s_}", x=-q * (2.0 + 2.6 * wave(t, 2, -0.10 * i - 0.05)))
        p.size("forge", 1 + 0.06 * wave(t, 2, 0.1))
        p.size("burl", 1 + 0.03 * b)
        bud(p, 1 + 6 * wave(t, 2, 0.05), 2.0, t)
        feet(p, {"F.R": (0.10 * paw, -0.02 * paw, 0.17 * paw, 16 * math.sin(math.pi * paw))})

    stride, ground = 1.80, 0.54

    def walk(p, t):
        spots = {}
        for n, s, sx, q in FEET:
            ph = {"F.L": 0.0, "B.R": 0.07, "F.R": 0.5, "B.L": 0.57}[f"{n}.{s}"]
            u = (t + ph) % 1.0
            half = stride * ground / 2
            if u < ground:
                k = u / ground
                spots[f"{n}.{s}"] = (half - 2 * half * k, 0, 0, ease(k, (0, -8), (0.14, 0), (0.72, 0), (1, 20)))
            else:
                k = (u - ground) / (1 - ground)
                spots[f"{n}.{s}"] = (ease(k, (0, -half), (0.85, half + 0.05), (1, half)), 0.03 * q * math.sin(math.pi * k), 0.27 * math.sin(math.pi * k ** 0.75), ease(k, (0, 20), (0.35, 30), (0.85, -14), (1, -8)))
        drop = math.cos(4 * math.pi * (t - 0.10))
        roll = math.sin(2 * math.pi * (t + 0.05))
        p.move("hull", 0.03 * math.sin(4 * math.pi * t), 0.030 * roll, -0.075 - 0.042 * drop)
        p.turn("hull", x=3.2 * roll, y=2.2 + 2.0 * math.cos(4 * math.pi * (t - 0.18)), z=2.6 * math.cos(2 * math.pi * t))
        p.turn("head", x=-2.4 * roll, y=-2 - 3.4 * math.cos(4 * math.pi * (t - 0.27)), z=-2.0 * math.cos(2 * math.pi * t))
        p.move("barrel", 0.016 * math.sin(4 * math.pi * (t - 0.1)))
        bud(p, -5 + 3 * math.cos(4 * math.pi * (t - 0.2)))
        feet(p, spots)

    SHOT = 0.17

    def attack(p, t):
        s = t * 1.04
        pull = ease(s, (0, 0), (SHOT - 0.03, 1), (SHOT, 1), (SHOT + 0.05, 0))        # he draws breath: the bud closes, the light swells
        kick = ease(s, (SHOT, 0), (SHOT + 0.045, 1, "out"), (SHOT + 0.14, 0.92), (0.80, 0))
        rock = ease(s, (0, 0), (SHOT - 0.03, -0.22), (SHOT, -0.22), (SHOT + 0.10, 1, "out"), (0.50, -0.20), (0.70, 0.08), (0.92, 0))
        sink = ease(s, (0, 0), (SHOT, 0.35), (SHOT + 0.14, 1, "out"), (0.52, -0.18), (0.80, 0))
        flare = ease(s, (SHOT - 0.01, 0), (SHOT + 0.04, 1, "out"), (SHOT + 0.20, 0.8), (0.72, 0))
        p.move("barrel", -0.09 * pull - 0.33 * kick)
        p.move("burl", -0.08 * max(rock, 0))
        k = 1 + 0.10 * pull + 0.16 * max(rock, 0)
        p.size("burl", (k, k, k))
        p.size("forge", 1 + 0.10 * pull + 0.22 * flare)
        bud(p, 1 - 28 * pull + 42 * flare + 5 * settle(s, SHOT + 0.06, 1, 7, 9), 5 * flare, 0.2)
        p.move("hull", -0.22 * max(rock, 0) - 0.05 * min(rock, 0), 0, -0.05 - 0.14 * sink)
        p.turn("hull", y=-10 * rock)
        p.turn("head", y=17 * rock - 7 * pull, x=2.5 * settle(s, SHOT + 0.1, 1, 4, 6))
        for s_, q in (("L", 1), ("R", -1)):      # the leaves fly up with the blast
            for i, b in enumerate("FBH"):
                p.turn(f"leaf{b}.{s_}", x=q * 24 * ease(s, (SHOT + 0.02 * i, 0), (SHOT + 0.11 + 0.03 * i, 1, "out"), (0.62, -0.12), (0.84, 0)) * (1, 0.8, 0.6)[i])
        slide = ease(s, (SHOT, 0), (SHOT + 0.10, 1, "out"), (0.55, 1), (0.90, 0))
        hop = 0.06 * math.sin(math.pi * ease(s, (0.55, 0), (0.90, 1, "line")))
        up = max(rock, 0)
        feet(p, {"B.L": (-0.09 * slide, 0, hop, 0), "B.R": (-0.09 * slide, 0, hop * 0.9, 0), "F.L": (0, 0, 0.055 * up, -12 * up), "F.R": (0, 0, 0.045 * up, -10 * up)})

    def grow(p, t):
        """Out of the ground: a knot of roots under folded leaves; he rises on them, unfolds, shakes himself awake."""
        rise = ease(t, (0.10, 0), (0.45, 0.45), (0.55, 0.42), (0.80, 1.04), (0.90, 1))
        open_ = ease(t, (0.30, 0), (0.78, 1.10), (0.90, 1))
        wake = ease(t, (0.55, 0), (0.82, 1.1), (0.92, 1))
        shake = math.sin(2 * math.pi * 10 * (t - 0.80)) * ease(t, (0.80, 0), (0.84, 1), (0.95, 0))
        p.move("hull", 0, 0, -0.05 - 0.60 * (1 - rise))
        p.turn("hull", x=2.5 * shake, y=10 * (1 - rise))
        p.turn("head", y=44 * (1 - wake), x=9 * shake)
        p.move("barrel", -0.42 * (1 - open_))
        bud(p, 1 - 30 * (1 - wake))
        p.size("forge", max(0.15, wake))
        for s_, q in (("L", 1), ("R", -1)):
            for i, b in enumerate("FBH"):
                p.turn(f"leaf{b}.{s_}", x=q * (100, 96, 84)[i] * (1 - open_), y=(14, -12, -10)[i] * (1 - open_))
            p.turn(f"bough.{s_}", x=q * 34 * (1 - wake), y=-40 * (1 - wake))
            k = 0.45 + 0.55 * min(wake, 1)
            p.size(f"bough.{s_}", k)
        for i, (n, _) in enumerate(crown):
            k = 0.5 + 0.5 * min(open_, 1)
            p.size(n, (k, k, 0.7 + 0.3 * min(open_, 1)))
            p.turn(n, y=(-20, -26)[i] * (1 - open_))
        feet(p, {k: (-sx * 0.20 * (1 - rise), -q * 0.16 * (1 - rise), 0, 0) for k, (_, _, sx, q) in zip(ALL, FEET)})

    def wither(p, t):
        """The light goes out of him: one knee, then the other; he settles into the earth like a tree again and bows his antlers."""
        s = t * 2.6
        sway = ease(s, (0, 0), (0.30, 1), (0.62, -0.6), (0.9, 0))
        knee = ease(s, (0.25, 0), (0.75, 1, "in"))
        a = ease(s, (0.70, 0), (1.20, 1, "in"))
        jolt = settle(s, 1.20, 1, 3.2, 6)
        b = ease(s, (1.1, 0), (2.3, 1))
        p.move("hull", 0.10 * knee - 0.04 * sway, 0.04 * sway, -0.05 - 0.20 * knee - 0.34 * a - 0.03 * b + 0.022 * jolt)
        p.turn("hull", x=5 * sway - 5 * knee + 7 * a + 1.3 * jolt, y=11 * knee - 5 * a + 2 * b)
        p.move("barrel", -0.06 * b, 0, 0.05 * knee - 0.05 * a)
        p.turn("barrel", y=-9 * knee + 7 * a + 3 * b)
        bud(p, 1 - 18 * knee + 46 * b, 9 * b, 0.3)
        p.size("forge", 1 - 0.75 * ease(s, (0.5, 0), (1.9, 1)))
        p.turn("head", x=-8 * sway + 7 * b, y=-10 * ease(s, (0, 0), (0.3, 1), (0.7, 0)) + 20 * a + 22 * b + 4 * jolt)
        feet(p, {"F.L": (0.12 * knee + 0.10 * a, 0.10 * knee, 0, 0), "F.R": (-0.10 * knee + 0.28 * a, -0.12 * a, 0, 0), "B.L": (-0.20 * a, 0.18 * a, 0, 0), "B.R": (-0.20 * a, -0.18 * a, 0, 0)})
        for i, (n, _) in enumerate(crown):
            p.turn(n, y=(-16, -24)[i] * a + (-10, -16)[i] * b, x=(-8, 18)[i] * b)
            k = 1 - 0.18 * b
            p.size(n, (k, k, k * (1 - 0.2 * b)))
        for s_, q in (("L", 1), ("R", -1)):
            for i, k in enumerate("FBH"):
                p.turn(f"leaf{k}.{s_}", x=-q * (16 * a + (10, 14, 8)[i] * b))
                p.size(f"leaf{k}.{s_}", (1 - 0.10 * b, 1 - 0.18 * b, 1))

    torn = {}

    def shatter(p, t):
        """A shell bursts under him: log, crown, antlers and leaves fly off, the trunk goes over."""
        s = t * 1.9
        boom = ease(s, (0, 0), (0.08, 1, "out"), (0.3, 0.2))
        over = ease(s, (0.12, 0), (0.80, 1, "in"))
        jolt = settle(s, 0.80, 1, 4, 7)
        p.move("hull", -0.12 * boom - 0.05 * over, -0.34 * over, -0.05 + 0.20 * math.sin(math.pi * min(s / 0.5, 1)) - 0.42 * over + 0.02 * max(jolt, 0))
        p.turn("hull", x=64 * over + 2.5 * jolt, y=-10 * boom, z=-8 * over)
        p.turn("head", y=-22 * boom + 16 * over, z=-24 * over)
        bud(p, 30 * boom, 14, 0.4)
        p.size("forge", 1 - 0.7 * over)
        for n, q_, sx, q in FEET:
            k = f"{n}.{q_}"
            p.turn(f"leg{k}", x=q * 18 * boom + (20 if q > 0 else -30) * over, y=sx * (-26 * boom - 10 * over))
            p.turn(f"shin{k}", x=(-44 if q > 0 else 22) * over * (0.7 if n == "F" else 1.0), y=sx * (26 * boom + 16 * over))
            p.turn(f"foot{k}", x=(-26 if q > 0 else 10) * over)
        tear(p, s, torn, [("barrel", (1.5, 1.3, 4.2), (40, -150, 70), 0.30, turn(y=4, z=42)), ("crown0", (-1.9, 0.9, 4.8), (-120, -160, 90), 0.14, turn(x=-24, y=-20, z=60)),
                          ("crown1", (-1.2, -2.0, 5.2), (160, -90, -120), 0.10, turn(x=30, z=-70)), ("bough.L", (0.4, 2.4, 4.6), (-220, 60, 130), 0.10, turn(x=-62, z=70)),
                          ("bough.R", (0.9, -2.0, 5.4), (200, 120, -90), 0.10, turn(x=66, z=-30)), ("leafF.L", (1.2, 2.2, 3.6), (-160, 90, 60), 0.05, turn(x=12, z=30)), ("leafB.R", (-0.9, -2.4, 3.9), (150, 90, -80), 0.05, turn(x=-10, z=-50))])

    def burn(p, t):
        """He rears, throws his head about to put it out, comes down, staggers and goes over on his side, his roots curling."""
        s = t * 2.3
        rear = ease(s, (0, 0), (0.30, 1, "out"), (0.48, 0.9), (0.72, 0, "in"))
        fling = math.sin(2 * math.pi * 2.4 * s) * ease(s, (0.05, 0), (0.25, 1), (0.95, 0.7), (1.25, 0))
        fall = ease(s, (0.80, 0), (1.35, 1, "in"))
        jolt = settle(s, 1.35, 1, 3.5, 6)
        p.move("hull", -0.20 * rear + 0.05 * fall, 0.05 * fling - 0.42 * fall, -0.05 + 0.13 * rear - 0.43 * fall + 0.02 * jolt)
        p.turn("hull", x=4 * fling + 66 * fall + 2.5 * jolt, y=-24 * rear + 4 * fall, z=5 * fling + 10 * fall)
        p.turn("barrel", y=4 * fall)
        p.turn("head", x=14 * fling, y=-14 * rear + 18 * fall + 4 * jolt, z=18 * fling - 22 * fall)
        bud(p, 24 * rear - 20 * fall, 12, s)
        p.size("forge", 1 + 0.25 * rear - 0.8 * fall)
        for i, (n, _) in enumerate(crown):
            k = 1 - 0.45 * ease(s, (0.5, 0), (2.0, 1))
            p.size(n, (k, k, k * 0.9))
        for s_, q in (("L", 1), ("R", -1)):
            for k in "FBH":
                p.turn(f"leaf{k}.{s_}", x=q * (26 * rear + 12 * fling * q) - q * 16 * fall)
                c = 1 - 0.40 * ease(s, (0.4, 0), (1.9, 1))
                p.size(f"leaf{k}.{s_}", (c, c, c))
        kick = 0.10 * math.sin(2 * math.pi * 2.4 * s)
        curl = ease(s, (1.2, 0), (2.1, 1))
        feet(p, {"F.L": (-0.02 * rear - 0.10 * curl, -0.10 * fall, 0.52 * rear + kick * rear + (0.95 - 0.12 * curl) * fall, 30 * rear), "F.R": (0.06 * rear + 0.10 * fall, -0.62 * fall, 0.46 * rear - kick * rear + 0.05 * fall, 22 * rear),
                 "B.L": (0.10 * curl, -0.05 * fall, (0.88 - 0.14 * curl) * fall, 0), "B.R": (-0.10 * fall, -0.58 * fall, 0.05 * fall, 0)})
        for n, s_, sx, q in FEET:
            p.turn(f"foot{n}.{s_}", x=40 * fall, y=sx * 30 * curl)

    m.info["stride"] = stride
    m.clip("idle", 6.0, idle, True, trail(True, (-0.5, 0.3, 0)))
    m.clip("walk", 0.6, walk, True, trail(True, (-3, 0, 0)))
    m.clip("attack", 1.04, attack, False, trail(False), hit=SHOT)
    m.clip("grow", 3.6, grow, False, trail(False))
    m.clip("death", 2.6, wither, False, trail(False, loose=1.4), fades=[0.5, 2.2])
    m.clip("death2", 1.9, shatter, False)
    m.clip("death3", 2.3, burn, False, trail(False))
