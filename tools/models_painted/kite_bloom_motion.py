"""How the Kite Bloom moves: it stands in the air as a hummingbird does, and travels like a swift, a few quick strokes and a glide on
one wing. To lift somebody it stands upright with its throat open and fans."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, tear, wave

SIDES = ((1, "L"), (-1, "R"))


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    hinge = {k: Vector(v) for k, v in m.hinges.items()}
    low = rest["body"].z

    def trail(loop, wind=(0, 0, 0), limit=70, heavy=2.0):
        def after(poses, seconds):
            ends = {s: rest[f"tailb.{s}"] * 2 - rest[f"tail.{s}"] for _, s in SIDES}
            hang(poses, seconds, [(f"tail.{s}", rest[f"tailb.{s}"]) for _, s in SIDES], loop, stiff=90, damp=6, weight=heavy, wind=wind, limit=limit)
            hang(poses, seconds, [(f"tailb.{s}", ends[s]) for _, s in SIDES], loop, stiff=34, damp=3.6, weight=heavy, wind=wind, limit=limit)
            hang(poses, seconds, [("crest", rest["crest"] + Vector((-0.4, 0, 0.1)))], loop, stiff=240, damp=8, weight=0, wind=wind, limit=30)
        return after

    def wings(p, up, hand=0.0, sweep=0.0, pitch=0.0, sides=(1, 1)):
        """up: degrees the arm lifts, hand: the outer half beside it; sweep: + folds it back; pitch: + leading edge down."""
        for (q, s), k in zip(SIDES, sides):
            p.turn(f"wing.{s}", x=q * up * k, y=pitch, z=q * sweep)
            p.turn(f"wingk.{s}", x=q * hand * k, z=q * sweep * 0.9)

    def beat(p, u, big=1.0, sweep=0.0, pitch=0.0, lift=8):
        """One stroke, u from 0 to 1: the hand comes after the arm."""
        w = 2 * math.pi * u
        wings(p, lift + 40 * big * math.cos(w), 30 * big * math.cos(w - 1.1), sweep + 7 * big * math.sin(w), pitch - 12 * big * math.sin(w))

    def throat(p, deg, glow=1.0):
        for k in range(5):
            p.r[f"bud{k}"] = Matrix.Rotation(math.radians(deg), 3, hinge[f"bud{k}"])
        p.size("heart", glow)

    def idle(p, t):
        s = t * 5.0
        dart = ease(t, (0.40, 0), (0.45, 1, "out"), (0.66, 1), (0.71, 0, "out"))        # it shifts sideways in one jerk and back, as they do
        tilt = ease(t, (0.39, 0), (0.42, 1), (0.47, 0)) - ease(t, (0.65, 0), (0.68, 1), (0.73, 0))
        look = ease(t, (0.08, 0), (0.11, 26), (0.24, 26), (0.27, -24), (0.36, -24), (0.39, 0)) + ease(t, (0.78, 0), (0.81, 18), (0.90, 18), (0.94, 0))
        p.move("body", 0.02 * wave(t, 2), 0.20 * (dart - 0.5) * 1.0 + 0.10, 0.05 * wave(t, 2, 0.1) + 0.015 * math.cos(2 * math.pi * 20 * t + 2.6))
        p.turn("body", x=-22 * tilt, y=-20 + 2 * wave(t, 2, 0.3), z=4 * wave(t, 1))
        p.turn("head", y=16 + 2 * wave(t, 2), z=look, x=18 * tilt)
        beat(p, t * 20, 1.0, 4, -4)
        p.turn("tail", y=-10 + 5 * wave(t, 2, 0.5), x=20 * tilt)
        throat(p, 4 * wave(t, 4))

    def walk(p, t):
        """Three strokes, then a glide that leans."""
        k = ease(t, (0, 0), (0.05, 1), (0.52, 1), (0.62, 0), (0.95, 0), (1, 0))
        bank = math.sin(2 * math.pi * (t - 0.05))
        p.move("body", 0.05 * math.sin(2 * math.pi * t), 0.07 * bank, 0.07 * math.sin(2 * math.pi * (t - 0.12)) + 0.02 * k * math.cos(2 * math.pi * t * 6 + 2.6))
        p.turn("body", x=-13 * bank, y=5 - 5 * math.cos(2 * math.pi * (t - 0.20)), z=-4 * math.cos(2 * math.pi * (t - 0.05)))
        p.turn("head", x=10 * bank, y=-4 + 4 * math.cos(2 * math.pi * (t - 0.20)), z=3 * math.cos(2 * math.pi * t))
        u = t * 6
        w = 2 * math.pi * u
        glide = 1 - k
        wings(p, k * (10 + 38 * math.cos(w)) + 11 * glide, k * 28 * math.cos(w - 1.1) - 12 * glide, 8 * k + 20 * glide, -10 * k * math.sin(w))
        p.turn("tail", y=3 * math.sin(2 * math.pi * (t - 0.3)), x=8 * bank)
        throat(p, -6)

    HIT, LONG = 0.10, 0.62

    def attack(p, t):
        s = t * LONG
        cock = ease(s, (0, 0), (0.07, 1, "out"), (HIT + 0.02, 0))
        kick = ease(s, (HIT - 0.01, 0), (HIT + 0.04, 1, "out"), (0.50, 0))
        flap = ease(s, (0.22, 0), (0.34, 1), (0.52, 1), (0.62, 0))
        p.move("body", 0.05 * cock - 0.16 * kick, 0, 0.03 * kick)
        p.turn("body", y=5 * cock - 13 * kick)
        p.turn("head", y=-4 * cock + 10 * kick)
        u = (s - 0.22) * 7.5
        wings(p, 16 + 22 * cock - 26 * kick + 26 * flap * math.cos(2 * math.pi * u), 18 * cock - 14 * kick + 18 * flap * math.cos(2 * math.pi * u - 1.1), -14 * cock + 22 * kick + 6, 10 * cock - 16 * kick)
        for i, (q, n) in enumerate(SIDES):
            k = ease(s, (HIT - 0.01 + 0.05 * i, 0), (HIT + 0.02 + 0.05 * i, 1, "out"), (HIT + 0.26 + 0.05 * i, 0))
            p.move(f"horn.{n}", -0.10 * k, 0, 0)
            p.size(f"horn.{n}", (1 - 0.18 * k, 1 + 0.25 * k, 1 + 0.25 * k))
        p.turn("tail", y=-12 * kick)

    def lift(p, t):
        """It stands on its tail, the throat wide open, and fans what it holds up. Round and round."""
        b = wave(t, 1)
        p.move("body", -0.05 + 0.02 * b, 0.03 * wave(t, 1, 0.25), 0.24 + 0.05 * wave(t, 1, 0.1))
        p.turn("body", y=-74 + 5 * b, x=5 * wave(t, 1, 0.25), z=4 * wave(t, 1, 0.5))
        p.turn("head", y=78 - 4 * b)
        u = t * 7
        w = 2 * math.pi * u
        wings(p, 12 + 34 * math.cos(w), 26 * math.cos(w - 1.1), -16 + 14 * math.sin(w), -14 * math.sin(w))
        throat(p, 52 + 9 * wave(t, 3), 1.7 + 0.3 * wave(t, 3))
        for _, n in SIDES:
            p.size(f"horn.{n}", 0.9)
        p.turn("tail", y=34 + 10 * wave(t, 1, 0.3))

    def grow(p, t):
        """A bud that hangs in the air, beak down; it shivers, a wing breaks out, then the other, and it beats itself awake."""
        openL = ease(t, (0.34, 1), (0.50, -0.12, "out"), (0.58, 0))
        openR = ease(t, (0.44, 1), (0.60, -0.12, "out"), (0.68, 0))
        up = ease(t, (0.45, 0), (0.70, 1))
        k = ease(t, (0.58, 0), (0.70, 1))
        shake = math.sin(t * 90) * ease(t, (0.10, 0), (0.18, 1), (0.24, 0), (0.28, 0), (0.34, 1), (0.42, 0))
        p.move("body", 0, 0, 0.10 * (1 - up) + 0.04 * wave(t, 2))
        p.turn("body", y=-20 + 88 * (1 - up) - 10 * math.sin(math.pi * up), x=5 * shake, z=-120 * (1 - ease(t, (0, 0), (0.8, 1))))
        p.turn("head", y=34 * (1 - ease(t, (0.52, 0), (0.68, 1))) + 16 * up)
        w = 2 * math.pi * 14 * t
        for (q, n), o in zip(SIDES, (openL, openR)):
            p.turn(f"wing.{n}", x=q * (-82 * o + k * (8 + 38 * math.cos(w))), y=10 * o, z=q * 34 * o)
            p.turn(f"wingk.{n}", x=q * (-74 * o + k * 28 * math.cos(w - 1.1)), z=q * 20 * o)
        throat(p, -14 * (1 - up))
        p.turn("tail", y=-10 * up)
        for _, n in SIDES:
            p.size(f"tail.{n}", 0.15 + 0.85 * ease(t, (0.50, 0), (0.85, 1)))
        s = 0.72 + 0.28 * ease(t, (0.30, 0), (0.62, 1))
        p.size("body", s)

    DOWN = 1.05

    def fall(p, s, z=0.20):
        k = ease(s, (0.05, 0), (DOWN, 1, "in"))
        p.move("body", 0, 0, -(low - z) * k)
        return k

    def wither(p, t):
        """The wings fail in the middle of a stroke; it turns about one of them like a maple seed and lies with that wing under it."""
        s = t * 2.3
        k = fall(p, s)
        fail = ease(s, (0, 0), (0.25, 1))
        land = ease(s, (DOWN - 0.03, 0), (DOWN + 0.10, 1, "out"))
        jolt = settle(s, DOWN, 1, 4, 6)
        p.turn("body", z=-520 * ease(s, (0.05, 0), (DOWN, 0.94, "in"), (DOWN + 0.35, 1, "out")), x=34 * fail * (1 - land) + 12 * land + 3 * jolt, y=-20 * (1 - fail) + 22 * fail * (1 - land) + 4 * land)
        p.turn("head", z=30 * land, y=14 * land, x=-20 * land)
        f = math.sin(s * 30) * (1 - ease(s, (0, 0), (0.5, 1)))
        for (q, n), (a, b) in zip(SIDES, ((52, -6), (-20, -10))):
            last = ease(s, (DOWN + 0.35, 0), (DOWN + 0.50, 1), (DOWN + 0.75, 0))          # one last stroke
            p.turn(f"wing.{n}", x=q * (a * fail * (1 - land) + b * land + 26 * f + (16 * last if q > 0 else 0)), z=q * (8 * fail + 14 * land))
            p.turn(f"wingk.{n}", x=q * (20 * fail * (1 - land) + 3 * land + 16 * f + (12 * last if q > 0 else 0)), z=q * 18 * land)
        throat(p, 30 * land, max(0.05, 1 - ease(s, (0.3, 0), (1.5, 1))))

    torn = {}

    def shatter(p, t):
        s = t * 1.9
        boom = ease(s, (0, 0), (0.06, 1, "out"))
        k = fall(p, s, 0.18)
        land = ease(s, (DOWN - 0.03, 0), (DOWN + 0.08, 1, "out"))
        p.turn("body", x=400 * ease(s, (0, 0), (DOWN, 1)) - 220 * 0 + 0 * land, y=-50 * boom * (1 - k), z=-70 * k)
        p.turn("head", y=40 * k)
        wings(p, 30 * boom * (1 - land), 20 * boom * (1 - land), 20)
        throat(p, 60 * boom, max(0.01, 1 - 2 * s))
        tear(p, s, torn, [("wing.L", (1.0, 2.4, 2.6), (320, 120, 260), 0.05, turn(z=40)), ("wingk.R", (-1.8, -2.2, 3.2), (-200, 340, -200), 0.05, turn(z=-50)), ("horn.R", (2.2, -1.2, 2.4), (300, 200, 90), 0.08, turn(z=70)),
                          ("tail", (-2.4, 0.6, 1.8), (60, 200, 240), 0.06, turn(z=30)), ("crest", (1.4, 0.8, 3.4), (200, 300, 60), 0.05, turn(y=10, z=90))])

    def burn(p, t):
        """It beats against the fire, climbs, and drops as a cinder with its wings shrunk to hooks."""
        s = t * 2.3
        fire = ease(s, (0, 0), (0.1, 1), (0.75, 0.9), (1.0, 0))
        late = ease(s, (0.3, 0), (1.9, 1))
        k = ease(s, (0.35, 0), (DOWN, 1, "in"))
        land = ease(s, (DOWN - 0.03, 0), (DOWN + 0.08, 1, "out"))
        jolt = settle(s, DOWN, 1, 4, 7)
        p.move("body", 0.10 * math.sin(s * 9) * fire, 0.10 * math.cos(s * 9) * fire, 0.20 * ease(s, (0, 0), (0.35, 1), (0.8, 0)) - (low - 0.19) * k + 0.02 * jolt)
        p.turn("body", z=420 * ease(s, (0, 0), (DOWN, 1)), y=-34 * fire + 8 * land, x=24 * math.sin(s * 12) * fire + 14 * land)
        p.turn("head", y=-20 * fire + 30 * land)
        w = s * 2 * math.pi * 7
        wings(p, (10 + 50 * math.cos(w)) * fire + 30 * late, 34 * math.cos(w - 1.1) * fire - 74 * late, 12 + 34 * late)
        for _, n in SIDES:
            p.size(f"wing.{n}", 1 - 0.34 * late)
            p.size(f"tail.{n}", 1 - 0.4 * late)
        throat(p, 30 * fire - 20 * late, max(0.01, 1 - late))

    m.info["air"] = True
    m.info["down"] = DOWN
    m.info["look"] = {"head": 0.6}
    m.clip("idle", 5.0, idle, True, trail(True))
    m.clip("walk", 1.3, walk, True, trail(True, (-16, 0, 0)))
    m.clip("attack", LONG, attack, False, trail(False, (-8, 0, 0)), hit=HIT)
    m.clip("lift", 1.4, lift, True, trail(True))
    m.clip("grow", 3.2, grow, False, trail(False))
    m.clip("death", 2.3, wither, False, trail(False, heavy=6), fades=[0.3, 2.0])
    m.clip("death2", 1.9, shatter, False, trail(False, heavy=6))
    m.clip("death3", 2.3, burn, False, trail(False, heavy=6))
