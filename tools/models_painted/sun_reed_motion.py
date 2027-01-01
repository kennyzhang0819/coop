"""How the painted Sun Reed moves: it wades. Each leg is folded high, carried over and set down with care while the boat stays
level and the head hangs back and follows. It drinks light with its face to the sky, folds its petals round the sun, and throws
them open: the noon that falls out goes over the ground from left to right."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, tear, wave
from plants_moves import reach

FEET = [(n, s, sx, q) for n, sx in (("F", 1), ("B", -1)) for s, q in (("L", 1), ("R", -1))]


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    N = len(m.hinges)
    LEAST = (rest["footF.L"] - rest["shinF.L"]).length - (rest["shinF.L"] - rest["legF.L"]).length + 0.06
    lamps = [(f"lamp{i}", rest[f"lamp{i}"] + Vector((0, 0, -0.65))) for i in range(2)]
    flaps = [(f"flap{i}.{s}", rest[f"flap{i}.{s}"] + Vector((0.1 - 0.2 * i, q * 0.9, -0.25))) for i in range(2) for s, q in (("L", 1), ("R", -1))]

    def trail(loop, wind=(0, 0, 0), limp=1.0):
        def after(poses, seconds):
            hang(poses, seconds, lamps, loop, stiff=8, damp=1.6, weight=14, wind=wind, limit=60)
            hang(poses, seconds, flaps, loop, stiff=120 / limp, damp=7, weight=0, wind=wind, limit=24 * limp)
            hang(poses, seconds, [("tail", rest["tail"] + Vector((-0.8, 0, -0.05)))], loop, stiff=70, damp=5, weight=0.5, wind=wind, limit=34)
        return after

    def feet(p, at=None):
        for n, s, sx, q in FEET:
            k = f"{n}.{s}"
            x, y, z, pitch = (at or {}).get(k, (0, 0, 0, 0))
            to = rest[f"foot{k}"] + Vector((x, y, z))
            hip = p.world(f"leg{k}")[1]
            d = to - hip
            flat = math.hypot(d.x, d.y)
            need = math.sqrt(max(LEAST ** 2 - d.z ** 2, 0))      # a long shin on a short thigh: nearer than this it turns over
            if flat < need:
                out = Vector((d.x, d.y, 0)).normalized() if flat > 0.15 else Vector((sx, q, 0)).normalized()
                to = Vector((hip.x + out.x * need, hip.y + out.y * need, to.z))
            w = (to - hip).normalized()
            s_, c_ = abs(w.z), math.hypot(w.x, w.y)
            reach(p, f"leg{k}", f"shin{k}", f"foot{k}", to, (sx * 0.66 * s_, q * 0.75 * s_, c_))      # never along the leg, or the knee turns over
            p.to(f"foot{k}", turn(y=pitch))

    def petals(p, deg, lag=lambda k: 0.0):
        """Folds the petals: + round the sun, - back."""
        for k in range(N):
            p.r[f"pt{k}"] = Matrix.Rotation(math.radians(-(deg + lag(k))), 3, Vector(m.hinges[k]))

    def idle(p, t):
        b, s = wave(t, 2), wave(t, 2, 0.25)
        # it turns its face to the sky and drinks, then looks about; once it lifts a foot like a heron
        sky = ease(t, (0.04, 0), (0.14, 1), (0.34, 1), (0.42, 0))
        look = ease(t, (0.40, 0), (0.50, 30), (0.60, 30), (0.70, -26), (0.82, -26), (0.94, 0))
        lift = ease(t, (0.50, 0), (0.60, 1), (0.78, 0.94), (0.86, 0))
        p.move("hull", 0.02 * s - 0.04 * lift, 0.07 * lift, -0.06 + 0.035 * b)
        p.turn("hull", x=1.2 * wave(t, 1) - 1.6 * lift, y=0.8 * s - 2 * sky)
        p.turn("neck1", z=look * 0.25, y=-10 * sky + 1.5 * b)
        p.turn("neck2", z=look * 0.35, y=-9 * sky + 2 * wave(t, 2, -0.08))
        p.turn("flower", z=look * 0.45, y=-16 * sky + 3 * wave(t, 2, -0.16), x=3 * wave(t, 1, 0.1))
        petals(p, 7 - 19 * sky + 4 * wave(t, 2, 0.1), lambda k: 4 * wave(t, 3, k / N) + 7 * sky * math.sin(2 * math.pi * (6 * t + 2 * k / N)))
        p.size("sun", 1 + 0.05 * wave(t, 4) + 0.12 * sky)
        feet(p, {"F.L": (-0.10 * lift, -0.06 * lift, 0.46 * lift, 46 * lift)})

    stride, ground = 3.0, 0.62

    def walk(p, t):
        spots = {}
        half = stride * ground / 2
        for n, s, sx, q in FEET:
            u = (t + {"B.L": 0.0, "F.L": 0.25, "B.R": 0.5, "F.R": 0.75}[f"{n}.{s}"]) % 1.0
            if u < ground:
                k = u / ground
                spots[f"{n}.{s}"] = (half - 2 * half * k, 0, 0.12 * max(0, k - 0.88) / 0.12 * 0.5, ease(k, (0, -4), (0.10, 0), (0.82, 0), (1, 28)))
            else:       # drawn up sharply, carried, and reached out with the toes
                k = (u - ground) / (1 - ground)
                spots[f"{n}.{s}"] = (ease(k, (0, -half), (0.30, -half * 0.75), (0.88, half + 0.08), (1, half)), 0.04 * q * math.sin(math.pi * k), 0.06 * (1 - k) + ease(k, (0, 0), (0.38, 0.50, "out"), (0.72, 0.36), (1, 0, "in")), ease(k, (0, 28), (0.35, 58), (0.85, -6), (1, -4)))
        sway = math.sin(2 * math.pi * (t + 0.12))
        p.move("hull", 0.03 * math.sin(4 * math.pi * t), 0.075 * sway, -0.20 + 0.045 * math.cos(4 * math.pi * (t + 0.05)))
        p.turn("hull", x=3.0 * sway, y=1.8 * math.sin(4 * math.pi * (t + 0.1)) + 1, z=2.4 * math.cos(2 * math.pi * (t + 0.1)))
        # the head stays where it was and then catches up, as a bird's does
        c = math.cos(4 * math.pi * (t - 0.05))
        p.turn("neck1", y=3 + 5 * c, x=-1.6 * sway)
        p.turn("neck2", y=-1 - 7 * c)
        p.turn("flower", y=4 * math.cos(4 * math.pi * (t - 0.13)), x=-2.4 * sway, z=-2.4 * math.cos(2 * math.pi * (t + 0.1)))
        petals(p, -4 + 7 * math.cos(4 * math.pi * (t - 0.20)), lambda k: 3 * math.sin(2 * math.pi * (2 * t + k / N)))
        feet(p, spots)

    SHOT = 0.20

    def attack(p, t):
        """The petals close over the sun, then fly open; the head follows its own light from left to right."""
        s = t * 1.07
        gather = ease(s, (0, 0), (SHOT - 0.03, 1), (SHOT, 1), (SHOT + 0.05, 0, "out"))
        go = ease(s, (SHOT - 0.01, 0), (SHOT + 0.05, 1, "out"), (SHOT + 0.36, 1), (0.84, 0))
        side = ease(s, (0, 0), (SHOT - 0.02, 30), (SHOT + 0.38, -30, "line"), (SHOT + 0.46, -35, "out"), (1.05, 0))
        kick = settle(s, SHOT, 1, 3, 7)
        p.move("hull", -0.10 * gather + 0.06 * go + 0.04 * kick, 0.03 * side / 30, -0.06 - 0.07 * go + 0.05 * gather)
        p.turn("hull", y=-3 * gather + 2.5 * go, z=side * 0.12)
        p.turn("neck1", y=-15 * gather + 12 * go, z=side * 0.25)
        p.turn("neck2", y=-12 * gather + 10 * go - 6 * kick, z=side * 0.25)
        p.turn("flower", y=-6 * gather + 30 * go, z=side * 0.5)
        petals(p, 5 + 52 * gather - 30 * go, lambda k: 6 * go * math.sin(s * 60 + k * 2) + 5 * settle(s, 0.80, 1, 3, 6))
        p.size("sun", 1 - 0.20 * gather + 0.50 * go)
        for i in range(2):
            for s_, q in (("L", 1), ("R", -1)):
                p.turn(f"flap{i}.{s_}", x=q * 13 * ease(s, (SHOT, 0), (SHOT + 0.1, 1, "out"), (0.7, 0)))
        feet(p)

    def grow(p, t):
        """A shoot in the mud: knees together, the bud bowed; it unfolds joint by joint, and the flower opens last."""
        rise = ease(t, (0.08, 0), (0.50, 0.62), (0.58, 0.60), (0.80, 1.03), (0.88, 1))
        neck = ease(t, (0.45, 0), (0.80, 1.08), (0.90, 1))
        open_ = ease(t, (0.66, 0), (0.88, 1.15, "out"), (0.96, 1))
        p.move("hull", 0, 0, -0.06 - 1.55 * (1 - rise))
        p.turn("hull", x=3 * wave(t, 3) * (1 - rise), y=4 * (1 - rise))
        p.turn("neck1", y=38 * (1 - neck))
        p.turn("neck2", y=46 * (1 - neck))
        p.turn("flower", y=34 * (1 - neck), z=5 * settle(t * 3.6, 0.88 * 3.6, 1, 3, 4))
        petals(p, 88 - 83 * open_, lambda k: 5 * math.sin(k * 2.3) * (1 - min(open_, 1)))
        p.size("sun", 0.3 + 0.7 * min(open_, 1))
        k = 0.45 + 0.55 * min(neck, 1)
        p.size("flower", k)
        for i in range(2):
            for s_, q in (("L", 1), ("R", -1)):
                p.turn(f"flap{i}.{s_}", x=q * 74 * (1 - min(neck, 1.0)))
        p.turn("tail", y=-40 * (1 - neck))
        feet(p, {f"{n}.{s}": (-sx * 0.34 * (1 - rise), -q * 0.22 * (1 - rise), 0, 0) for n, s, sx, q in FEET})

    def fold(p, a, wide=(0.85, 0.80)):
        feet(p, {f"{n}.{s}": (sx * wide[0] * a, q * wide[1] * a, 0, 0) for n, s, sx, q in FEET})

    def wither(p, t):
        """The sun sets: the petals close over it, the neck bows, and the reeds fold to the ground."""
        s = t * 2.7
        b = ease(s, (0.0, 0), (1.1, 1))
        a = ease(s, (0.70, 0), (1.75, 1, "in"))
        jolt = settle(s, 1.75, 1, 3, 6)
        p.move("hull", 0.10 * a, 0.05 * a, -0.06 - 2.10 * a + 0.05 * max(jolt, 0))
        p.turn("hull", x=9 * a + 2 * jolt + 2 * math.sin(s * 5) * b * (1 - a), y=6 * a - 2 * jolt)
        fold(p, a)
        p.turn("neck1", y=26 * b + 8 * a, z=10 * a)
        p.turn("neck2", y=34 * b - 8 * a - 4 * jolt, z=8 * a)
        p.turn("flower", y=30 * b - 34 * a + 5 * jolt, x=12 * a)
        petals(p, 76 * b, lambda k: 9 * math.sin(k * 2.1) * b)
        p.size("sun", max(1 - 0.75 * b, 0.05))
        for i in range(2):
            for side, q in (("L", 1), ("R", -1)):
                p.turn(f"flap{i}.{side}", x=-q * (18 * b - 30 * a))

    torn = {}

    def shatter(p, t):
        """The reeds on one side break: it goes over like a felled mast, and the flower comes off and rolls."""
        s = t * 2.0
        over = ease(s, (0.05, 0), (1.10, 1, "in"))
        jolt = settle(s, 1.10, 1, 4, 7)
        z = rest["hull"].z
        ang = math.radians(78 * over)
        p.move("hull", 0.15 * over, -1.30 * math.sin(ang), -(z - 0.40) * over + 0.05 * max(jolt, 0))
        p.turn("hull", x=78 * over + 2.5 * jolt, z=-10 * over)
        for n, side, sx, q in FEET:
            k = f"{n}.{side}"
            snap = ease(s, (0.0, 0), (0.35, 1), (1.10, 0.8))
            if q < 0:
                p.turn(f"leg{k}", x=-38 * over, y=sx * -16 * snap)
                p.turn(f"shin{k}", x=(64 if sx > 0 else 48) * over + 16 * snap, y=sx * 22 * snap)
            else:
                p.turn(f"leg{k}", x=16 * snap - 10 * over, y=sx * -8 * over)
                p.turn(f"shin{k}", x=-22 * snap + 6 * over, y=sx * 14 * over)
            p.turn(f"foot{k}", x=q * 26 * over, y=20 * snap)
        p.turn("neck1", y=18 * over)
        p.turn("neck2", y=20 * over)
        burst = ease(s, (0, 0), (0.1, 1, "out"))
        petals(p, -34 * burst, lambda k: 16 * math.sin(k * 2.7) * burst)
        p.size("sun", max(1 + 0.7 * burst - 1.65 * ease(s, (0.1, 0), (0.9, 1)), 0.05))
        tear(p, s, torn, [("flower", (1.9, 0.9, 2.6), (60, 250, 50), 0.26, turn(x=8, y=-44, z=30)), ("flap0.L", (0.9, 2.4, 2.2), (-190, 60, 100), 0.05, turn(x=-10, z=30)), ("tail", (-2.4, 0.6, 1.8), (60, -200, 90), 0.05, turn(y=-12, z=40))])

    def burn(p, t):
        """Its crown burns like a torch; it staggers a step on its stilts, the legs give way and it comes down on its chin."""
        s = t * 2.5
        fire = ease(s, (0, 0), (0.20, 1, "out"), (1.0, 1), (1.5, 0))
        sway = math.sin(2 * math.pi * 1.5 * s) * fire
        a = ease(s, (0.85, 0), (1.55, 1, "in"))
        jolt = settle(s, 1.55, 1, 3.5, 6)
        step_ = ease(s, (0.25, 0), (0.60, 1))
        p.move("hull", 0.20 * step_ * (1 - a) + 0.35 * a, 0.14 * sway, -0.06 - 2.12 * a + 0.05 * max(jolt, 0))
        p.turn("hull", x=6 * sway - 7 * a + 2 * jolt, y=-5 * fire + 9 * a)
        hop = math.sin(math.pi * step_)
        feet(p, {"F.L": (0.30 * step_ + 0.45 * a, 0.95 * a, 0.30 * hop, 20 * hop), "F.R": (0.95 * a, -0.55 * a, 0, 0), "B.L": (-0.95 * a, 0.45 * a, 0, 0), "B.R": (0.20 * step_ - 0.80 * a, -0.95 * a, 0.25 * math.sin(math.pi * ease(s, (0.5, 0), (0.8, 1))), 0)})
        p.turn("neck1", y=-22 * fire + 26 * a, z=14 * sway)
        p.turn("neck2", y=-24 * fire + 20 * a, z=18 * sway)
        p.turn("flower", y=-16 * fire + 8 * a + 5 * jolt, x=16 * sway)
        late = ease(s, (0.5, 0), (2.2, 1))
        petals(p, -26 * fire + 96 * late, lambda k: 14 * math.sin(s * 22 + k * 1.7) * fire + 12 * math.sin(k * 2.3) * late)
        for k in range(N):
            p.size(f"pt{k}", 1 - 0.38 * late)
        p.size("sun", max(1 + 0.35 * fire - 0.95 * late, 0.05))
        for i in range(2):
            for side, q in (("L", 1), ("R", -1)):
                p.turn(f"flap{i}.{side}", x=q * (26 * fire - 8 * late + 24 * a))
                p.size(f"flap{i}.{side}", 1 - 0.34 * late)

    m.info["stride"] = stride
    m.info["look"] = {"neck1": 0.15, "neck2": 0.25, "flower": 0.35}      # the flower turns to whom it is after
    m.clip("idle", 7.0, idle, True, trail(True, (-0.6, 0.4, 0)))
    m.clip("walk", 0.9667, walk, True, trail(True, (-3.5, 0, 0)))
    m.clip("attack", 1.07, attack, False, trail(False), hit=SHOT)
    m.clip("grow", 3.6, grow, False, trail(False))
    m.clip("death", 2.7, wither, False, trail(False, limp=1.5), fades=[0.3, 2.3])
    m.clip("death2", 2.0, shatter, False, trail(False, limp=1.5))
    m.clip("death3", 2.5, burn, False, trail(False))
