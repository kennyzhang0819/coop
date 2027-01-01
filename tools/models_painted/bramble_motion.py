"""How the Bramble Strider moves: a cat's trot with the head held level, the tail always aimed. The tail strikes over its head like a
scorpion's. Blinking, it comes out of the air as a tumbleweed, turns over once and lands on its paws."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, stride_foot, tear, wave
from plants_moves import reach

SIDES = ((1, "L"), (-1, "R"))
FEET = [(n, q, s) for n in "FB" for q, s in SIDES]


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    hinge = {k: Vector(v).normalized() for k, v in m.hinges.items()}

    def trail(loop, wind=(0, 0, 0)):
        def after(poses, seconds):
            hang(poses, seconds, [(f"flap.{s}", rest[f"flap.{s}"] + Vector((-0.2, 0.45 * q, -0.02))) for q, s in SIDES], loop, stiff=210, damp=8, weight=0, wind=wind, limit=32)
            hang(poses, seconds, [(f"ear.{s}", rest[f"ear.{s}"] + Vector((-0.4, 0.06 * q, 0.15))) for q, s in SIDES], loop, stiff=500, damp=14, weight=0, limit=18)
        return after

    def ruff(p, deg, lag=lambda i: 0.0):
        for q, s in SIDES:
            for i in range(3):
                n = f"ruff{i}.{s}"
                p.r[n] = Matrix.Rotation(math.radians(deg + lag(i)), 3, hinge[n])

    def barbs(p, deg):
        for k in range(4):
            p.r[f"barb{k}"] = Matrix.Rotation(math.radians(deg), 3, hinge[f"barb{k}"])

    def tail(p, a=0, b=0, c=0, d=0, z=0):
        """+ bends it forward over the back, from the root to the end."""
        for i, v in enumerate((a, b, c, d)):
            p.turn(f"tail{i}", y=v, z=z * (0.5 if i else 1))

    def feet(p, at=None):
        for n, q, s in FEET:
            x, y, z, pitch = (at or {}).get(f"{n}.{s}", (0, 0, 0, 0))
            reach(p, f"thigh{n}.{s}", f"shin{n}.{s}", f"paw{n}.{s}", rest[f"paw{n}.{s}"] + Vector((x, y * q, z)), (-1.0 if n == "F" else 1.0, 0.30 * q, 0.1))
            p.to(f"paw{n}.{s}", turn(y=pitch))

    def free(p, n, s, a, b, c=0):
        """A leg by its angles, in the air."""
        p.turn(f"thigh{n}.{s}", y=a)
        p.turn(f"shin{n}.{s}", y=b)
        p.turn(f"paw{n}.{s}", y=c)

    def idle(p, t):
        b = wave(t, 3)
        look = ease(t, (0.04, 0), (0.09, 30), (0.24, 30), (0.31, -22), (0.42, -22), (0.50, 0))
        # once it stretches like a cat: breast down, the tail up
        st = ease(t, (0.60, 0), (0.70, 1), (0.82, 1), (0.91, 0))
        p.move("hips", -0.03 * st, 0.012 * wave(t, 1), -0.022 - 0.010 * b + 0.02 * st)
        p.turn("hips", y=1.5 * b + 13 * st, x=1.5 * wave(t, 1, 0.2))
        p.turn("chest", y=-1.5 * b + 4 * st)
        p.turn("neck", y=2 * b - 16 * st, z=0.45 * look)
        p.turn("head", y=-2 * b - 8 * st, z=0.55 * look, x=0.15 * look)
        p.turn("jaw", y=26 * ease(t, (0.70, 0), (0.75, 1), (0.80, 1), (0.84, 0)))
        ruff(p, 3 * b + 20 * ease(t, (0.82, 0), (0.88, 1), (0.95, 0)) + 7 * math.sin(t * 130) * ease(t, (0.84, 0), (0.88, 1), (0.95, 0)))
        sw = 9 * wave(t, 2)
        tail(p, 3 * wave(t, 3, 0.1) - 14 * st, 4 * wave(t, 3, 0.0) - 8 * st, 5 * wave(t, 3, -0.1), 6 * wave(t, 3, -0.2) + 10 * st, sw)
        barbs(p, 4 + 5 * wave(t, 3, -0.2))
        feet(p, {f"F.{s}": (0.20 * st, 0.02 * st, 0, 0) for _, s in SIDES})

    STRIDE, STAND = 2.0, 0.40

    def walk(p, t):
        spots = {}
        for n, q, s in FEET:
            u = t + {"F.L": 0.0, "B.R": 0.06, "F.R": 0.5, "B.L": 0.56}[f"{n}.{s}"]
            x, z, pitch = stride_foot(u, STRIDE, STAND, 0.19 if n == "F" else 0.16, 0.50, (-12, 42), 36)
            spots[f"{n}.{s}"] = (x + (0.04 if n == "F" else -0.02), -0.06, z, pitch)
        w = 4 * math.pi
        p.move("hips", 0, 0.015 * math.sin(2 * math.pi * t), -0.060 - 0.040 * math.cos(w * (t - 0.20)))
        p.turn("hips", y=2 + 4.0 * math.sin(w * (t - 0.22)), x=3 * math.sin(2 * math.pi * t), z=5 * math.cos(2 * math.pi * (t - 0.05)))
        p.turn("chest", y=-3.5 * math.sin(w * (t - 0.28)) - 1, z=-9 * math.cos(2 * math.pi * (t - 0.05)), x=-4 * math.sin(2 * math.pi * t))
        p.turn("neck", y=9 + 3.0 * math.sin(w * (t - 0.12)), z=4 * math.cos(2 * math.pi * (t - 0.05)))
        p.turn("head", y=-7 - 3.0 * math.sin(w * (t - 0.14)), x=1.5 * math.sin(2 * math.pi * t))
        ruff(p, -9 + 6 * math.cos(w * (t - 0.34)), lambda i: 2 * i)
        k = w * (t - 0.30)
        tail(p, -10 + 5 * math.sin(k), -4 + 6 * math.sin(k - 0.7), 2 + 7 * math.sin(k - 1.4), 10 + 7 * math.sin(k - 2.1), 6 * math.sin(2 * math.pi * (t - 0.1)))
        barbs(p, 0)
        feet(p, spots)

    HIT, LONG = 0.20, 0.95

    def attack(p, t):
        s = t * LONG
        back = ease(s, (0, 0), (0.12, 1, "out"), (HIT - 0.01, 0))
        hit = ease(s, (0.13, 0), (HIT + 0.01, 1, "out"), (0.34, 0.75), (0.80, 0))
        sh = settle(s, HIT + 0.02, 1, 4.5, 6)
        p.move("hips", -0.07 * back + 0.05 * hit, 0, -0.07 * back - 0.09 * hit - 0.02)
        p.turn("hips", y=-5 * back - 6 * hit)
        p.turn("chest", y=-3 * back + 9 * hit)
        p.turn("neck", y=10 * back + 14 * hit)
        p.turn("head", y=-8 * back - 16 * hit)
        p.turn("jaw", y=20 * hit)
        ruff(p, 8 * back + 26 * hit + 5 * sh)
        tail(p, -20 * back + 44 * hit + 3 * sh, -22 * back + 14 * hit + 4 * sh, -20 * back - 30 * hit + 5 * sh, -16 * back - 22 * hit + 6 * sh)
        barbs(p, -4 * back + 58 * ease(s, (HIT - 0.03, 0), (HIT + 0.02, 1, "out"), (0.5, 0.5), (0.85, 0)))
        feet(p, {"F.L": (0.03 * hit, 0.04 * hit, 0, 0), "F.R": (0.03 * hit, 0.04 * hit, 0, 0)})

    BLINK = 0.95
    ROLL = (34, 16, 20, 26)

    def blink(p, t):
        """A ball of thorns that drops out of the air, turns over and comes open."""
        s = t * BLINK
        ball = ease(s, (0, 1), (0.16, 1), (0.36, 0))
        up = ease(s, (0, 0.22), (0.10, 0.30, "out"), (0.30, 0, "in"))
        land = ease(s, (0.28, 0), (0.36, 1, "out"), (0.62, 0))
        sh = settle(s, 0.32, 1, 3.2, 6)
        p.move("hips", 0.30 * ball - 0.30 * (1 - ease(s, (0, 0), (0.36, 1, "out"))), 0, up - 0.26 * ball * (s < 0.3) * 0.4 - 0.16 * land)
        spin = 400 * (1 - ease(s, (0, 0.0), (0.34, 1, "out")))
        p.turn("hips", y=-spin + 20 * ball + 5 * land)
        p.turn("chest", y=62 * ball - 4 * land)
        p.turn("neck", y=66 * ball + 10 * land)
        p.turn("head", y=52 * ball - 14 * land)
        p.turn("jaw", y=22 * land)
        ruff(p, -14 * ball + 34 * land + 6 * sh)
        for i, v in enumerate(ROLL):        # the tail goes round the outside, after the head
            p.turn(f"tail{i}", y=v * ball * (1 if i else 0.9) + (8 * sh if i else -10 * land))
        barbs(p, 20 * land)
        if ball > 0.02 and s < 0.30:
            for n, q, x in FEET:
                k = ball
                free(p, n, x, (64 if n == "F" else -74) * k, (-96 if n == "F" else 92) * k, 30 * k)
        else:
            k = 1 - ease(s, (0.28, 0), (0.36, 1))
            feet(p, {f"{n}.{x}": (0.07 * land * (1 if n == "F" else -1), 0.05 * land, 0.12 * k, 10 * k) for n, q, x in FEET})

    def grow(p, t):
        """A ball of thorns lies there and shivers; it rolls half over, puts out its paws, the tail uncoils, the leaves come."""
        ball = ease(t, (0.34, 1), (0.66, 0))
        up = ease(t, (0.44, 0), (0.70, 1.04), (0.78, 1))
        sh = math.sin(t * 70) * ease(t, (0.08, 0), (0.14, 1), (0.20, 0), (0.24, 0), (0.30, 1), (0.36, 0))
        p.move("hips", 0.20 * ball, 0, -0.22 * (1 - up) + 0.10 * ball - 0.02)
        p.turn("hips", y=30 * ball - 60 * (1 - ease(t, (0.22, 0), (0.44, 1))) + 3 * sh, x=8 * sh)
        p.turn("chest", y=62 * ball)
        p.turn("neck", y=66 * ball)
        p.turn("head", y=52 * ball - 18 * ease(t, (0.66, 0), (0.74, 1), (0.84, 0)), z=18 * math.sin((t - 0.76) * 34) * ease(t, (0.76, 0), (0.80, 1), (0.92, 0)))
        p.turn("jaw", y=24 * ease(t, (0.66, 0), (0.73, 1), (0.82, 0)))
        for i, v in enumerate(ROLL):
            k = ease(t, (0.50 + 0.06 * i, 1), (0.72 + 0.06 * i, -0.08), (0.80 + 0.05 * i, 0))
            p.turn(f"tail{i}", y=v * k)
        lv = ease(t, (0.66, 0), (0.84, 1.12), (0.92, 1))
        for q, s in SIDES:
            for n in [f"ruff{i}.{s}" for i in range(3)] + [f"flap.{s}"]:
                p.size(n, max(0.06, lv))
        ruff(p, -16 * ball + 14 * ease(t, (0.80, 0), (0.86, 1), (0.95, 0)))
        barbs(p, 30 * ease(t, (0.84, 0), (0.90, 1), (0.98, 0)))
        k = ease(t, (0.36, 0), (0.52, 1))
        if k < 1:
            a = 1 - k
            for n, q, s in FEET:
                free(p, n, s, (64 if n == "F" else -74) * a, (-96 if n == "F" else 92) * a, 30 * a)
                p.size(f"thigh{n}.{s}", 0.55 + 0.45 * k)
        if k >= 1:
            feet(p)
        elif k > 0.55:      # from folded to standing
            f = (k - 0.55) / 0.45
            old = {b: p.r[b].copy() for n, q, s in FEET for b in (f"thigh{n}.{s}", f"shin{n}.{s}", f"paw{n}.{s}")}
            feet(p)
            for b, r in old.items():
                p.r[b] = r.to_quaternion().slerp(p.r[b].to_quaternion(), f * f * (3 - 2 * f)).to_matrix()

    def wither(p, t):
        """Its forelegs fail first; it slides on its breast, falls on its side, and the tail uncoils along the ground."""
        s = t * 2.5
        a = ease(s, (0.05, 0), (0.45, 1, "in"))
        b = ease(s, (0.50, 0), (1.05, 1, "in"))
        jolt = settle(s, 0.45, 1, 4, 7) + settle(s, 1.05, 1, 4, 7)
        p.move("hips", 0.22 * ease(s, (0.1, 0), (0.9, 1, "out")), -0.10 * b, -0.20 * a - 0.38 * b + 0.015 * jolt)
        p.turn("hips", y=24 * a * (1 - b), x=62 * b, z=-14 * b)
        p.turn("chest", y=8 * a * (1 - b) - 8 * b, z=-10 * b)
        p.turn("neck", y=-16 * a * (1 - b) + 22 * b, z=14 * b)
        p.turn("head", y=14 * b + 2 * jolt, x=14 * b)
        p.turn("jaw", y=18 * b)
        ruff(p, -18 * b)
        k = ease(s, (0.6, 0), (1.8, 1))
        for i, v in enumerate((-40, -52, -58, -40)):
            p.turn(f"tail{i}", y=v * ease(s, (0.5 + 0.1 * i, 0), (1.3 + 0.15 * i, 1, "in")), z=14 * k)
        barbs(p, 26 * k)
        g = 1 - b
        feet(p, {"F.L": (-0.12 * a, 0.10 * a + 0.05 * b, 0.10 * b, 30 * a), "F.R": (-0.16 * a, 0.14 * a + 0.20 * b, 0.02 * b, 30 * a), "B.L": (-0.10 * b, -0.02 * b, 0.10 * b, 20 * b), "B.R": (-0.14 * b, 0.22 * b, 0, 10 * b)})

    torn = {}

    def shatter(p, t):
        s = t * 2.0
        boom = ease(s, (0, 0), (0.06, 1, "out"))
        down = ease(s, (0.05, 0), (0.42, 1, "in"))
        jolt = settle(s, 0.42, 1, 4, 7)
        p.move("hips", -0.20 * ease(s, (0, 0), (0.45, 1, "out")), 0, 0.16 * math.sin(math.pi * min(s / 0.42, 1)) - 0.60 * down + 0.02 * jolt)
        p.turn("hips", y=-30 * boom * (1 - down) - 4 * down, x=-88 * down)
        p.turn("chest", y=-26 * boom * (1 - 0.6 * down))
        p.turn("neck", y=-30 * boom)
        for n, q, x in FEET:
            free(p, n, x, (-34 if n == "F" else 30) * boom, (26 if n == "F" else -30) * boom)
        ruff(p, 50 * boom)
        for i in range(4):
            p.turn(f"tail{i}", y=-30 * boom)
        tear(p, s, torn, [("head", (2.0, 0.8, 3.6), (80, 380, 140), 0.14, turn(x=50, z=30)), ("tail1", (-2.2, 0.9, 3.8), (200, -260, 120), 0.07, turn(x=90, z=40)), ("thighF.L", (1.2, 2.2, 3.2), (300, 90, 160), 0.10, turn(x=-80)),
                          ("thighB.R", (-1.4, -2.0, 3.0), (-260, 160, 90), 0.10, turn(x=80)), ("flap.L", (0.3, 2.0, 4.2), (160, 200, 240), 0.05, turn(x=6)), ("ruff1.R", (1.0, -1.9, 4.0), (-200, 180, 200), 0.05, turn(x=-10))])

    def burn(p, t):
        """It rolls itself up against the fire and burns as what it is, a tumbleweed."""
        s = t * 2.5
        fire = ease(s, (0, 0), (0.1, 1), (1.2, 0.9), (1.5, 0))
        ball = ease(s, (0.20, 0), (0.62, 1))
        late = ease(s, (0.7, 0), (2.2, 1))
        jump = math.sin(math.pi * min(s / 0.42, 1))
        bump = abs(math.sin(math.pi * max(s - 0.42, 0) / 0.42)) * ease(s, (0.42, 1), (1.3, 0))
        p.move("hips", 0.20 * ball, 0.03 * math.sin(s * 30) * fire, 0.20 * jump - 0.16 * ball - 0.08 * late + 0.14 * bump)
        p.turn("hips", y=40 * ball + 330 * ease(s, (0.42, 0), (1.5, 1, "out")), x=5 * math.sin(s * 26) * fire)
        p.turn("chest", y=-16 * jump * (1 - ball) + 62 * ball)
        p.turn("neck", y=-24 * jump * (1 - ball) + 66 * ball)
        p.turn("head", y=52 * ball)
        p.turn("jaw", y=30 * jump * (1 - ball))
        for i, v in enumerate(ROLL):
            p.turn(f"tail{i}", y=v * ball)
        ruff(p, 24 * jump - 14 * ball + 8 * math.sin(s * 40) * fire)
        for q, x in SIDES:
            for n in [f"ruff{i}.{x}" for i in range(3)] + [f"flap.{x}"]:
                p.size(n, max(0.05, 1 - 0.9 * late))
        for n, q, x in FEET:
            free(p, n, x, (64 if n == "F" else -74) * ball - 20 * jump * (1 - ball), (-96 if n == "F" else 92) * ball, 30 * ball)
        p.size("hips", 1 - 0.28 * late)

    m.info["stride"] = STRIDE
    m.info["look"] = {"neck": 0.35, "head": 0.5}
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", STRIDE / 4.13, walk, True, trail(True, (-4, 0, 0)))
    m.clip("attack", LONG, attack, False, trail(False), hit=HIT)
    m.clip("blink", BLINK, blink, False, None, hit=0.3, upper="hips")
    m.clip("grow", 3.2, grow, False, None)
    m.clip("death", 2.5, wither, False, trail(False), fades=[0.3, 2.1])
    m.clip("death2", 2.0, shatter, False)
    m.clip("death3", 2.5, burn, False)
