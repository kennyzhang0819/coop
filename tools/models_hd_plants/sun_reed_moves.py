"""How the Sun Reed moves: long slow strides that carry the boat level, a head that follows, and a noon that it sweeps over the ground."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, wave

FEET = [(n, s, sx, q) for n, sx in (("F", 1), ("B", -1)) for s, q in (("L", 1), ("R", -1))]


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    import sun_reed as S
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    lamps = [(f"lamp{i}", rest[f"lamp{i}"] + Vector((0, 0, -q[3] - 0.07))) for i, q in enumerate(S.LAMPS)]
    flaps = [(f"flap{i}.{s}", rest[f"flap{i}.{s}"] + Vector((0, q * 0.5, -0.25))) for i in range(3) for s, q in (("L", 1), ("R", -1))]

    def trail(loop, wind=(0, 0, 0), limp=1.0):
        def after(poses, seconds):
            hang(poses, seconds, lamps, loop, stiff=8, damp=1.6, weight=14, wind=wind, limit=60)
            hang(poses, seconds, flaps, loop, stiff=130 / limp, damp=8, weight=0, wind=wind, limit=22 * limp)
            hang(poses, seconds, [("tail", rest["tail"] + Vector((-0.55, 0, -0.15)))], loop, stiff=60, damp=5, weight=1, wind=wind, limit=40)
        return after

    def feet(p, at=None):
        for n, s, sx, q in FEET:
            k = f"{n}.{s}"
            x, y, z, pitch = (at or {}).get(k, (0, 0, 0, 0))
            p.reach(f"leg{k}", f"shin{k}", f"foot{k}", rest[f"foot{k}"] + Vector((x, y, z)), (sx * 0.8, q * 0.9, 0.9))
            p.to(f"foot{k}", turn(y=pitch))

    def petals(p, deg, lag=lambda k: 0.0):
        """Folds the outer petals: + toward the sun, - back."""
        for k in range(S.GROUPS):
            p.r[f"pt{k}"] = Matrix.Rotation(math.radians(-(deg + lag(k))), 3, Vector(m.hinges[k]))

    def idle(p, t):
        b, s = wave(t, 1), wave(t, 1, 0.25)
        p.move("hull", 0.03 * s, 0.045 * b, -0.05 + 0.02 * wave(t, 2))
        p.turn("hull", x=1.6 * b, y=0.8 * s)
        look = ease(t, (0, 0), (0.1, 0), (0.28, 32), (0.46, 32), (0.64, -30), (0.82, -30), (0.98, 0))
        p.turn("neck1", z=look * 0.3, y=1.5 * wave(t, 2, 0.1))
        p.turn("neck2", z=look * 0.3, y=2 * wave(t, 2, 0.0))
        p.turn("flower", z=look * 0.5, y=2.5 * wave(t, 2, -0.1), x=2 * b)
        petals(p, 5 * wave(t, 2, 0.1), lambda k: 3 * wave(t, 2, k / S.GROUPS))
        k = 1 + 0.05 * wave(t, 4)
        p.size("sun", k)
        feet(p)

    stride, ground = 2.9, 0.62

    def walk(p, t):
        spots = {}
        half = stride * ground / 2
        for n, s, sx, q in FEET:      # one foot after another, two or three always stand
            u = (t + {"B.L": 0.0, "F.L": 0.22, "B.R": 0.5, "F.R": 0.72}[f"{n}.{s}"]) % 1.0
            if u < ground:
                k = u / ground
                spots[f"{n}.{s}"] = (half - 2 * half * k, 0, 0.10 * max(0, k - 0.86) / 0.14 * 0.5, ease(k, (0, -8), (0.12, 0), (0.8, 0), (1, 26)))
            else:
                k = (u - ground) / (1 - ground)
                spots[f"{n}.{s}"] = (ease(k, (0, -half), (0.9, half + 0.07), (1, half)), 0.05 * q * math.sin(math.pi * k), 0.05 * (1 - k) + 0.62 * math.sin(math.pi * k ** 0.85), ease(k, (0, 26), (0.3, 44), (0.85, -14), (1, -8)))
        sway = math.sin(2 * math.pi * (t + 0.12))
        p.move("hull", 0.03 * math.sin(4 * math.pi * t), 0.07 * sway, -0.20 + 0.035 * math.cos(4 * math.pi * (t + 0.05)))
        p.turn("hull", x=2.6 * sway, y=1.8 * math.sin(4 * math.pi * (t + 0.1)) + 1, z=2.2 * math.cos(2 * math.pi * (t + 0.1)))
        # the neck gives, the flower stays level
        nod = math.cos(4 * math.pi * (t - 0.04))
        p.turn("neck1", y=4 + 3 * nod, x=-1.5 * sway)
        p.turn("neck2", y=-2 - 4 * nod)
        p.turn("flower", y=3 * math.cos(4 * math.pi * (t - 0.12)), x=-2 * sway, z=-2 * math.cos(2 * math.pi * (t + 0.1)))
        petals(p, -8 + 4 * math.cos(4 * math.pi * (t - 0.18)))
        feet(p, spots)

    def attack(p, t):
        """The noon falls at once and goes from left to right; then the petals close a little and it breathes in."""
        s = t * 1.05
        go = ease(s, (0, 0.55), (0.04, 1, "out"), (0.42, 1), (0.62, 0), (0.9, 0), (1.05, 0.55))
        side = ease(s, (0, 30), (0.36, -30, "line"), (0.46, -36, "out"), (0.95, 30), (1.05, 30))
        kick = settle(s, 0.0, 1, 3, 7)
        p.move("hull", -0.05 * go + 0.03 * kick, 0.02 * side / 30, -0.09 - 0.03 * go)
        p.turn("hull", y=1.5 * go, z=side * 0.12)
        p.turn("neck1", y=10 * go, z=side * 0.25)
        p.turn("neck2", y=8 * go - 5 * kick, z=side * 0.25)
        p.turn("flower", y=30 * go + 6, z=side * 0.5)
        gather = ease(s, (0.5, 0), (0.95, 1), (1.05, 0.85))
        petals(p, -26 * go + 24 * gather * (1 - go), lambda k: 5 * go * math.sin(s * 60 + k * 2))
        p.size("sun", 1 + 0.38 * go - 0.14 * gather)
        feet(p)

    def wither(p, t):
        """The sun sets: the petals close over it, the neck bows, and the reeds fold to the ground one after another."""
        s = t * 2.2
        a = ease(s, (0.25, 0), (1.35, 1, "in"))
        jolt = settle(s, 1.35, 1, 3, 6)
        b = ease(s, (0.0, 0), (0.9, 1))
        p.move("hull", 0.10 * a, 0.05 * a, -2.28 * a + 0.05 * max(jolt, 0))
        p.turn("hull", x=9 * a + 2 * jolt, y=6 * a - 2 * jolt)
        out = {}
        for i, (n, side, sx, q) in enumerate(FEET):
            k = ease(s, (0.25 + 0.06 * i, 0), (1.35, 1, "in"))
            out[f"{n}.{side}"] = (sx * 0.28 * k, q * 0.42 * k, 0, 0)
        feet(p, out)
        for n, side, sx, q in FEET:       # the long shins lie down at the end
            pass
        p.turn("neck1", y=24 * b + 14 * a, z=10 * a)
        p.turn("neck2", y=30 * b - 4 * jolt, z=8 * a)
        p.turn("flower", y=26 * b - 22 * a + 5 * jolt, x=12 * a)
        petals(p, 78 * b, lambda k: 9 * math.sin(k * 2.1) * b)
        p.size("sun", max(1 - 0.75 * b, 0.05))
        for i in range(3):
            for side, q in (("L", 1), ("R", -1)):
                p.turn(f"flap{i}.{side}", x=-q * 14 * b)

    def shatter(p, t):
        """The reeds on one side break: he goes over like a felled mast, and the flower comes off and rolls."""
        s = t * 1.7
        over = ease(s, (0.05, 0), (1.05, 1, "in"))
        jolt = settle(s, 1.05, 1, 4, 7)
        z = rest["hull"].z
        ang = math.radians(78 * over)
        p.move("hull", 0.15 * over, -1.35 * math.sin(ang), -(z - 0.34) * ease(s, (0.05, 0), (1.05, 1, "in")) + 0.05 * max(jolt, 0))
        p.turn("hull", x=78 * over + 2.5 * jolt, z=-10 * over)
        for n, side, sx, q in FEET:
            k = f"{n}.{side}"
            snap = ease(s, (0.0, 0), (0.35, 1), (1.05, 0.8))
            if q < 0:
                p.turn(f"leg{k}", x=-38 * over, y=sx * -16 * snap)
                p.turn(f"shin{k}", x=(64 if sx > 0 else 48) * over + 16 * snap, y=sx * 22 * snap)
            else:
                p.turn(f"leg{k}", x=16 * snap - 10 * over, y=sx * -8 * over)
                p.turn(f"shin{k}", x=-22 * snap + 6 * over, y=sx * 14 * over)
            p.turn(f"foot{k}", x=q * 26 * over, y=20 * snap)
        p.turn("neck1", y=18 * over)
        p.turn("neck2", y=20 * over)
        e, r = 0.80, rest["flower"]
        if s > 0.04:
            g = min((s - 0.04) / e, 1)
            far = ease(s, (0.04, 0), (0.04 + e, 1, "line"), (1.5, 1.35, "out"))
            hop = 0.22 * max(0, math.sin(math.pi * min(max((s - 0.84) / 0.32, 0), 1)))
            p.put("flower", (r.x + 0.70 * far, r.y - 0.55 * far, r.z + 0.35 * 4 * g * (1 - g) - (r.z - 0.18) * g * g + hop), turn(x=20 * far, y=ease(s, (0.04, 0), (0.84, 300, "line"), (1.4, 322, "out")), z=-40 * far))
        burst = ease(s, (0, 0), (0.1, 1, "out"))
        petals(p, -30 * burst, lambda k: 14 * math.sin(k * 2.7) * burst)
        p.size("sun", max(1 + 0.7 * burst - 1.65 * ease(s, (0.1, 0), (0.9, 1)), 0.05))

    m.info["stride"] = stride
    m.clip("idle", 5.0, idle, True, trail(True, (-0.6, 0.4, 0)))
    m.clip("walk", 0.9333, walk, True, trail(True, (-3.5, 0, 0)))
    m.clip("attack", 1.05, attack, False, trail(False), hit=0.0)
    m.clip("death", 2.2, wither, False, trail(False, limp=1.5), fades=[0.2, 1.8])
    m.clip("death2", 1.7, shatter, False, trail(False, limp=1.5))
