"""How the Ironbark moves: a heavy trot on roots, a shot that goes down through all four of them, a crown that nods after."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, wave

FEET = [(n, s, sx, q) for n, sx in (("F", 1), ("B", -1)) for s, q in (("L", 1), ("R", -1))]


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    import ironbark as I
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    crown = [(n, Vector(at) + Vector((0, 0, 0.05))) for n, at, *_ in I.CROWNS]

    def trail(loop, wind=(0, 0, 0), loose=1.0):
        def after(poses, seconds):
            hang(poses, seconds, crown, loop, stiff=240 / loose, damp=7, weight=0, wind=wind, limit=16 * loose)
            hang(poses, seconds, [(f"hip{n}.{s}", rest[f"hip{n}.{s}"] + Vector((sx * 0.4, q * 0.35, -0.1))) for n, s, sx, q in FEET], loop, stiff=300, damp=10, weight=0, limit=18)
        return after

    def feet(p, at=None, flat=None):
        for n, s, sx, q in FEET:
            k = f"{n}.{s}"
            x, y, z, pitch = (at or {}).get(k, (0, 0, 0, 0))
            f = rest[f"foot{k}"] + Vector((x, y, z))
            p.reach(f"leg{k}", f"shin{k}", f"foot{k}", f, (sx * 0.8, q * 0.7, 0.9))
            p.to(f"foot{k}", turn(y=pitch))

    def idle(p, t):
        b, s = wave(t, 1), wave(t, 1, 0.22)
        p.move("hull", 0.008 * s, 0.022 * b, -0.03 - 0.013 * wave(t, 2))
        p.turn("hull", x=1.2 * b, y=0.8 * s, z=1.5 * s)
        look = ease(t, (0, 0), (0.12, 0), (0.25, 13), (0.45, 13), (0.6, -14), (0.8, -14), (0.94, 0))
        p.turn("head", z=look, y=1.5 * wave(t, 2, 0.2))
        for i, (n, _) in enumerate(crown):
            p.turn(n, x=2.2 * wave(t, 1, 0.3 + 0.2 * i), y=1.8 * wave(t, 2, 0.13 * i))
        feet(p)

    stride, ground = 1.70, 0.56

    def walk(p, t):
        spots = {}
        for n, s, sx, q in FEET:
            ph = {"F.L": 0.0, "B.R": 0.06, "F.R": 0.5, "B.L": 0.56}[f"{n}.{s}"]
            u = (t + ph) % 1.0
            half = stride * ground / 2
            if u < ground:
                k = u / ground
                spots[f"{n}.{s}"] = (half - 2 * half * k, 0, 0, ease(k, (0, -6), (0.15, 0), (0.75, 0), (1, 16)))
            else:
                k = (u - ground) / (1 - ground)
                spots[f"{n}.{s}"] = (ease(k, (0, -half), (0.85, half + 0.04), (1, half)), 0.02 * q * math.sin(math.pi * k), 0.24 * math.sin(math.pi * k ** 0.8), ease(k, (0, 16), (0.35, 24), (0.85, -10), (1, -6)))
        # he drops onto each pair of roots and rises between
        drop = math.cos(4 * math.pi * (t - 0.09))
        roll = math.sin(2 * math.pi * (t + 0.05))
        p.move("hull", 0.02 * math.sin(4 * math.pi * t), 0.022 * roll, -0.055 - 0.034 * drop)
        p.turn("hull", x=2.6 * roll, y=1.6 + 1.5 * math.cos(4 * math.pi * (t - 0.18)), z=2.0 * math.cos(2 * math.pi * t))
        p.turn("head", x=-1.5 * roll, y=-1.6 * math.cos(4 * math.pi * (t - 0.24)))
        p.move("barrel", 0.012 * math.sin(4 * math.pi * (t - 0.1)))
        feet(p, spots)

    def attack(p, t):
        s = t * 1.05
        kick = ease(s, (0, 0), (0.04, 1, "out"), (0.14, 0.95), (0.62, 0))
        rock = ease(s, (0, 0), (0.09, 1, "out"), (0.32, -0.28), (0.50, 0.10), (0.7, 0))
        sink = ease(s, (0.02, 0), (0.13, 1, "out"), (0.40, -0.25), (0.62, 0))
        p.move("barrel", -0.30 * kick)
        p.move("burl", -0.07 * rock)
        p.size("burl", (1 + 0.12 * rock, 1 + 0.10 * rock, 1 + 0.10 * rock))
        p.move("hull", -0.20 * rock, 0, -0.03 - 0.13 * sink)
        p.turn("hull", y=-9 * rock)
        p.turn("head", y=13 * rock)
        # the roots of the hind legs slide and grip
        slide = ease(s, (0.02, 0), (0.12, 1, "out"), (0.45, 1), (0.8, 0))
        hop = 0.05 * math.sin(math.pi * ease(s, (0.45, 0), (0.8, 1, "line")))
        feet(p, {"B.L": (-0.07 * slide, 0, hop, 0), "B.R": (-0.07 * slide, 0, hop, 0), "F.L": (0, 0, 0.035 * max(rock, 0), -8 * max(rock, 0)), "F.R": (0, 0, 0.035 * max(rock, 0), -8 * max(rock, 0))})

    def wither(p, t):
        """The forge goes cold: he settles into the earth like a tree again, and bows his crown."""
        s = t * 2.0
        a = ease(s, (0, 0), (0.10, 0.10, "out"), (0.7, 1, "in"))
        jolt = settle(s, 0.7, 1, 3.5, 7)
        b = ease(s, (0.6, 0), (1.7, 1))
        p.move("hull", 0.05 * a, 0, -0.03 - 0.50 * a - 0.03 * b + 0.02 * jolt)
        p.turn("hull", x=-4 * a + 1.2 * jolt, y=5 * a + 3 * b - 1.5 * jolt)
        p.turn("barrel", y=3 * b)
        p.move("barrel", -0.05 * b, 0, -0.05 * b)
        p.turn("head", y=16 * a + 16 * b + 3 * jolt, x=6 * b)
        out = {f"{n}.{q_}": (sx * 0.26 * a, q * 0.20 * a, 0, sx * -6 * a) for n, q_, sx, q in FEET}
        feet(p, out)
        for i, (n, _) in enumerate(crown):
            p.turn(n, y=(14, -16, -20)[i] * a + (12, -12, -14)[i] * b, x=(4, -18, 20)[i] * (a + 0.7 * b))
            k = 1 - 0.14 * b
            p.size(n, (k, k, k * (1 - 0.12 * b)))

    def shatter(p, t):
        """The charge bursts in him: the log is blown out forward, the crown off, the trunk goes over on its side."""
        s = t * 1.6
        boom = ease(s, (0, 0), (0.08, 1, "out"), (0.3, 0.2))
        over = ease(s, (0.12, 0), (0.78, 1, "in"))
        jolt = settle(s, 0.78, 1, 4, 7)
        p.move("hull", -0.12 * boom - 0.05 * over, -0.30 * over, 0.09 * boom - 0.44 * over + 0.02 * max(jolt, 0))
        p.turn("hull", x=62 * over + 2.5 * jolt, y=-9 * boom, z=-8 * over)
        f = ease(s, (0, 0), (0.55, 1, "line"), (0.95, 1.12, "out"))
        g = min(s / 0.55, 1)
        hop = 0.07 * max(0, math.sin(math.pi * min(max((s - 0.55) / 0.25, 0), 1)))
        p.put("barrel", (0.45 + 0.42 * f, 0.55 * f, I.Z + 0.40 * 4 * g * (1 - g) - (I.Z - 0.33) * g * g + hop), turn(x=30 * f, y=ease(s, (0, 0), (0.25, -26), (0.55, 4), (0.7, 0)), z=38 * f))
        p.turn("head", y=-20 * boom + 14 * over, z=-20 * over)
        for n, q_, sx, q in FEET:
            k = f"{n}.{q_}"
            p.turn(f"leg{k}", x=q * 14 * boom + (20 if q > 0 else -34) * over, y=sx * -10 * over)
            p.turn(f"shin{k}", x=(-46 if q > 0 else 26) * over * (0.7 if n == "F" else 1.0), y=sx * 20 * over)
            p.turn(f"foot{k}", x=(-26 if q > 0 else 10) * over)
        for i, (n, _) in enumerate(crown):
            d = Vector(((-0.75, -0.30, 0), (-0.95, 0.65, 0), (-0.75, -1.05, 0))[i])
            e = 0.62 + 0.08 * i
            g = min(s / e, 1)
            if s > 0.0:
                r = rest[n]
                low = (0.10, 0.02, 0.02)[i] - (I.CROWNS[i][1][2] - r.z) * 0.0
                spin = ease(s, (0, 0), (e, 1, "line"), (e + 0.35, 1.12, "out"))
                p.put(n, (r.x + d.x * spin, r.y + d.y * spin, r.z + 0.55 * 4 * g * (1 - g) - (r.z - low) * g * g), turn(x=(-26, -40, 48)[i] * spin, y=(-30, -34, -20)[i] * spin, z=(50, 80, -70)[i] * spin))

    m.info["stride"] = stride
    m.clip("idle", 5.0, idle, True, trail(True, (-0.5, 0.3, 0)))
    m.clip("walk", 0.6, walk, True, trail(True, (-3, 0, 0)))
    m.clip("attack", 1.05, attack, False, trail(False), hit=0.0)
    m.clip("death", 2.0, wither, False, trail(False, loose=1.4), fades=[0.2, 1.6])
    m.clip("death2", 1.6, shatter, False)
