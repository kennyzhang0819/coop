"""How the painted Dew Lens moves: it rows slowly with four leaves, as if in water; the seed in its drop looks about. Under the
beam the iris races. Aligned (`a_`), the iris stands before the drop like the barrel of a glass and the wings lie back."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, tear, wave


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    N = sum(b.startswith("petal") for b in m.bones)
    drop = rest["drop"]
    axis = Vector((0.40, 0, 1.0)).normalized()
    ahead = Vector((1, 0, 0.10)).normalized()
    swing, far_round = axis.rotation_difference(ahead).to_axis_angle()
    outs = {k: (rest[f"petal{k}"] - drop - axis * (rest[f"petal{k}"] - drop).dot(axis)).normalized() for k in range(N)}
    wings = [(f"{w}.{s}", rest[f"{w}.{s}"] + Vector(v)) for s, q in (("L", 1), ("R", -1)) for w, v in (("fore", (-0.46, q * 0.80, 0.1)), ("hind", (-0.86, q * 0.48, 0.1)))]
    roots = [(f"root{i}", rest[f"root{i}"] + Vector((-0.08, 0, -0.5))) for i in range(3)]

    def trail(loop, wind=(0, 0, 0), limit=55, tail=True):
        def after(poses, seconds):
            hang(poses, seconds, roots, loop, stiff=40, damp=4.5, weight=5, wind=wind, limit=limit)
            hang(poses, seconds, wings, loop, stiff=210, damp=9, weight=0, limit=22)
            if tail:
                hang(poses, seconds, [("tail", Vector((-1.45, 0, 1.0)))], loop, stiff=85, damp=6, weight=0, limit=28)
        return after

    def iris(p, deg, stand=0.0, out=0.0, size=1.0, far=0.0):
        """deg: how far it has turned; stand: 0 lies round the drop, 1 stands before it; out: degrees its petals lift forward; far: cells ahead."""
        q = Matrix.Rotation(far_round * stand, 3, swing)
        p.r["iris"] = q @ Matrix.Rotation(math.radians(deg), 3, axis)
        p.p["iris"] = Vector((0.64 * stand + far, 0, 0.05 * stand))
        p.size("iris", size)
        for k in range(N):
            p.r[f"petal{k}"] = Matrix.Rotation(math.radians(out), 3, outs[k].cross(axis))

    def beads(p, t, turns=1):
        for i in range(2):
            p.r[f"bead{i}"] = Matrix.Rotation(2 * math.pi * turns * t * (-1 if i else 1), 3, Vector((0.3 * (i - 0.5), 0.2, 1)).normalized())

    def row(p, up, back=0.0, lag=0.0, fold=0.0):
        """Wings: up degrees lifted, back degrees swept, lag for the hind pair."""
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"fore.{s}", x=q * up, z=q * back, y=-0.25 * up)
            p.turn(f"hind.{s}", x=q * (up * 0.8 + lag), z=q * back * 0.5, y=-0.35 * (up + lag))

    def eye(p, z=0.0, y=0.0, squash=0.0):
        p.turn("drop", z=z, y=y)
        k = 1 + squash
        p.size("drop", (1 / k ** 0.5, 1 / k ** 0.5, k))

    def hover(p, t, n=1):
        b = wave(t, n)
        p.move("frame", 0.012 * wave(t, n, 0.25), 0.02 * wave(t, 1, 0.1), 0.055 * b)
        p.turn("frame", x=2.0 * wave(t, 1, 0.15), y=1.6 * wave(t, n, 0.25), z=2.5 * wave(t, 1, 0.4))
        p.move("drop", 0, 0, -0.030 * wave(t, n, -0.08))

    def idle(p, t):
        hover(p, t, 2)
        look = ease(t, (0, 0), (0.07, 24), (0.24, 24), (0.30, 0), (0.44, 0), (0.50, -32), (0.66, -32), (0.72, -6), (0.9, 0))
        eye(p, look, ease(t, (0.05, 0), (0.10, 9), (0.24, 9), (0.3, 0), (0.5, -8), (0.66, -8), (0.75, 0)) , 0.022 * wave(t, 6) + 0.05 * settle(t * 6, 0.50 * 6, 1, 2.5, 4) + 0.05 * settle(t * 6, 0.07 * 6, 1, 2.5, 4) * (t < 0.45))
        lid = sum(ease(t, (a - 0.014, 0), (a, 1), (a + 0.006, 1), (a + 0.030, 0)) for a in (0.27, 0.47, 0.515))      # the petals are its lids
        p.s["drop"] = tuple(x * (1 - 0.20 * lid) for x in p.s["drop"])
        row(p, 7 + 11 * wave(t, 2, -0.18), 3 * wave(t, 2, 0.05), 5 * wave(t, 2, -0.38))
        iris(p, 16 * wave(t, 1, 0.1), 0, 5 + 6 * wave(t, 2, 0.3) + 46 * lid, 1 + 0.16 * lid)
        p.move("iris", 0, 0, 0.10 * lid)
        beads(p, t)
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"claw.{s}", z=q * (1.5 + 2.5 * wave(t, 2, 0.1)))
        p.turn("tail", z=9 * wave(t, 1, -0.1), y=5 * wave(t, 2, 0.2))

    def walk(p, t):
        b = wave(t, 2)
        p.move("frame", 0.02 * wave(t, 2, 0.2), 0, 0.05 * wave(t, 2, -0.22))
        p.turn("frame", x=1.4 * wave(t, 1, 0.2), y=12 + 2.4 * wave(t, 2, 0.05))
        p.move("drop", -0.05 + 0.02 * wave(t, 2, 0.4), 0, -0.02 * b)
        eye(p, 5 * wave(t, 1), -8, -0.03 + 0.02 * wave(t, 2, 0.3))
        # a slow lift, a quick stroke down and back
        u = (t * 2) % 1.0
        k = ease(u, (0, 1), (0.38, -1), (1, 1))
        u2 = (u - 0.10) % 1.0
        k2 = ease(u2, (0, 1), (0.38, -1), (1, 1))
        row(p, 8 + 22 * k, 10 - 9 * k, 8 * (k2 - k) + 4)
        iris(p, 7 * wave(t, 1), 0, -14, 0.96)
        beads(p, t)
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"claw.{s}", z=q * -5)
        p.turn("tail", z=8 * wave(t, 1, 0.1), y=-7 + 4 * wave(t, 2, -0.3))

    def attack(p, t):
        """A loop under a steady beam: wings spread and still, the iris races and narrows, the drop throbs toward its aim."""
        b = wave(t, 2)
        p.move("frame", -0.03 + 0.008 * wave(t, 4), 0, 0.010 * b)
        p.turn("frame", y=3)
        p.move("drop", 0.07 + 0.016 * b)
        eye(p, 0, 26, -0.05 - 0.035 * b)
        row(p, 20 + 2.5 * wave(t, 4), 6, 2 * wave(t, 4, 0.3))
        iris(p, 360 * t, 0.10, 16 + 7 * b, 0.94 + 0.02 * wave(t, 2, 0.25))
        beads(p, t, 2)
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"claw.{s}", z=q * (-9 - 2.5 * b))
        p.turn("tail", y=-9 + 2 * b)

    def lens(p, t, k, spin=0.0, throb=0.0):
        """How it stands aligned, k from 0 to 1."""
        row(p, 7 + 13 * k, 34 * k, -6 * k)
        eye(p, 0, 34 * k, -0.07 * k + throb)
        p.move("drop", 0.10 * k)
        iris(p, spin, k, 36 * k, 1 - 0.10 * k)
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"claw.{s}", z=q * 5 * k, x=q * -6 * k)
        p.turn("tail", y=-16 * k)

    def align(p, t):
        """It gathers itself, the iris swings up before the drop and snaps into place."""
        s = t * 0.7
        k = ease(s, (0, 0), (0.12, -0.12), (0.40, 1.12, "in"), (0.52, 0.97), (0.62, 1))
        p.move("frame", -0.10 * ease(s, (0, 0), (0.12, 1), (0.40, -0.6), (0.62, 0)), 0, 0.03 * math.sin(math.pi * t))
        p.turn("frame", y=-9 * ease(s, (0, 0), (0.12, 1), (0.42, -0.5), (0.65, 0)))
        lens(p, t, k, 180 * ease(s, (0, 0), (0.42, 1, "in")), 0.10 * settle(s, 0.40, 1, 6, 9))
        beads(p, t)

    def a_idle(p, t):
        hover(p, t, 1)
        lens(p, t, 1, 360 * t, 0.018 * wave(t, 3))
        iris(p, 360 * t, 1, 36 + 4 * wave(t, 2), 0.90)
        beads(p, t, 2)

    def a_walk(p, t):
        p.move("frame", 0, 0.012 * wave(t, 1, 0.2), 0.035 * wave(t, 2))
        p.turn("frame", x=1.4 * wave(t, 1, 0.2), y=7 + 1.5 * wave(t, 2, 0.3))
        lens(p, t, 1, 0, 0.015 * wave(t, 2))
        iris(p, 360 * t, 1, 36, 0.90)
        row(p, 9 * wave(t, 2, 0.1), 0, 3 * wave(t, 2, -0.1))
        beads(p, t)

    def a_attack(p, t):
        b = wave(t, 2)
        p.move("frame", -0.05 + 0.012 * wave(t, 4), 0, 0.008 * b)
        p.turn("frame", y=2)
        lens(p, t, 1, 0, -0.03 * b)
        iris(p, 360 * t, 1, 42 + 7 * b, 0.86 + 0.03 * wave(t, 2, 0.25), 0.03 * b)
        row(p, 3 * wave(t, 4), 0, 2 * wave(t, 4, 0.3))
        beads(p, t, 3)

    def grow(p, t):
        """A bud of four leaves round a bead of dew; the drop swells, the wings open and beat themselves dry."""
        open_ = ease(t, (0.35, 0), (0.80, 1.12), (0.90, 1))
        swell = ease(t, (0.05, 0.12), (0.65, 0.92), (0.78, 1.10), (0.90, 1))
        flap = math.sin(2 * math.pi * 7 * (t - 0.78)) * ease(t, (0.78, 0), (0.82, 1), (0.97, 0))
        p.move("frame", 0, 0, 0.05 * wave(t, 2))
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"fore.{s}", x=q * (104 * (1 - open_) + 22 * flap), z=-q * 62 * (1 - open_))
            p.turn(f"hind.{s}", x=q * (88 * (1 - open_) + 18 * flap), z=-q * 30 * (1 - open_), y=42 * (1 - open_))
            p.turn(f"claw.{s}", z=q * -26 * (1 - open_))
        p.size("drop", (swell, swell, swell * (1 + 0.10 * settle(t * 3.6, 0.78 * 3.6, 1, 2.2, 3))))
        p.turn("drop", y=60 * (1 - open_), z=20 * math.sin(math.pi * ease(t, (0.84, 0), (1, 1))))
        iris(p, 120 * ease(t, (0.4, 0), (1, 1)), 0, 74 * (1 - open_), max(0.16, 1.02 * swell))
        for i in range(2):
            p.size(f"bead{i}", max(0.01, min(open_, 1)))
        p.turn("tail", y=-34 * (1 - open_))

    low = rest["frame"].z

    def down(p, s, land, tilt=(9, -4)):
        k = ease(s, (0.08, 0), (land, 1, "in"))
        p.move("frame", 0.05 * k, 0, -(low - 0.60) * k)
        return k

    def wither(p, t):
        """The drop runs out of its setting; the empty cradle turns down after it like a winged seed, its leaves closing."""
        s = t * 1.9
        leak = ease(s, (0.05, 0), (0.55, 1, "in"))
        k = down(p, s, 1.0)
        jolt = settle(s, 1.0, 1, 4.5, 8)
        mid = math.sin(math.pi * min(s / 1.0, 1))
        p.turn("frame", x=20 * mid + 9 * k + 3 * jolt, y=14 * mid - 4 * k, z=210 * ease(s, (0.05, 0), (1.0, 1, "in"), (1.45, 1.07, "out")))
        left = max(1 - leak, 0.001)
        p.move("drop", 0.05 * leak, 0, -0.60 * leak)
        p.size("drop", (left ** 0.6, left ** 0.6, left ** 0.6 * (1 + 1.1 * math.sin(math.pi * leak))))
        for i in range(2):
            p.size(f"bead{i}", max(0.001, left))
        w = ease(s, (0.85, 0), (1.05, 1, "in"))
        iris(p, 150 * ease(s, (0, 0), (1.0, 1, "out")), 0, -26 * w + 5 * jolt)
        p.move("iris", 0.08 * w, 0, -0.16 * w)
        late = ease(s, (1.0, 0), (1.8, 1))
        for q_, q in (("L", 1), ("R", -1)):
            p.turn(f"claw.{q_}", z=q * 14 * leak, y=8 * w)
            p.turn(f"fore.{q_}", x=q * (34 * mid - 14 * k + 8 * jolt), z=q * 18 * late)
            p.turn(f"hind.{q_}", x=q * (28 * mid - 10 * k + 6 * jolt), z=q * 10 * late)
            for w_ in ("fore", "hind"):
                p.size(f"{w_}.{q_}", (1 - 0.14 * late, 1 - 0.22 * late, 1))
        p.turn("tail", y=-20 * w + 12 * late, z=16 * k)

    torn = {}

    def shatter(p, t):
        """The drop bursts: iris, claws and two wings are thrown apart."""
        s = t * 1.7
        boom = ease(s, (0, 0), (0.07, 1, "out"))
        k = down(p, s, 0.95)
        jolt = settle(s, 0.95, 1, 5, 9)
        p.turn("frame", x=-28 * k + 3 * jolt, y=-50 * boom * (1 - 0.80 * ease(s, (0.3, 0), (0.95, 1))), z=-50 * ease(s, (0, 0), (0.95, 1)))
        p.size("drop", (1 + 0.6 * boom) * max(1 - ease(s, (0.05, 0), (0.15, 1)), 0.001))
        for i in range(2):
            p.size(f"bead{i}", max(0.001, 1 - boom))
        for q_, q in (("L", 1), ("R", -1)):
            p.turn(f"claw.{q_}", z=q * (36 * boom - 10 * k), y=12 * k * q)
            p.turn(f"fore.{q_}", x=q * (34 * boom - 46 * k))
            p.turn(f"hind.{q_}", x=q * (30 * boom - 34 * k))
        p.turn("tail", z=-30 * boom + 14 * jolt)
        tear(p, s, torn, [("iris", (2.0, 0.9, 3.0), (200, 260, 90), 0.36, turn(y=-22)), ("fore.L", (-0.6, 2.6, 2.6), (-200, 80, 120), 0.05, turn(x=-8, z=40)), ("hind.R", (-2.2, -1.6, 2.2), (170, 120, -140), 0.05, turn(x=6, z=-60))])

    def burn(p, t):
        """It boils: the drop swells and hisses away; wildly rowing it spins down and curls up."""
        s = t * 2.0
        k = down(p, s, 1.0)
        jolt = settle(s, 1.0, 1, 4.5, 8)
        mad = ease(s, (0, 0), (0.12, 1), (0.85, 0.8), (1.0, 0))
        boil = ease(s, (0, 0), (0.25, 1), (0.8, 0))
        left = max(0.001, 1 + 0.15 * boil - ease(s, (0.25, 0), (1.0, 1)))
        h = math.sin(2 * math.pi * 9 * s)
        p.size("drop", (left * (1 + 0.10 * boil * h), left * (1 - 0.10 * boil * h), left * (1 + 0.14 * boil * math.cos(2 * math.pi * 9 * s))))
        p.turn("frame", x=26 * math.sin(2 * math.pi * 1.6 * s) * mad - 14 * k + 3 * jolt, y=20 * mad * math.cos(2 * math.pi * 1.6 * s), z=-420 * ease(s, (0.05, 0), (1.0, 1, "in"), (1.4, 1.04, "out")))
        for i in range(2):
            p.size(f"bead{i}", max(0.001, 1 - ease(s, (0, 0), (0.3, 1))))
        late = ease(s, (0.5, 0), (1.9, 1))
        iris(p, -200 * ease(s, (0, 0), (1.0, 1)), 0, 50 * late + 20 * mad * h, 1 - 0.1 * late)
        p.move("iris", 0, 0, -0.14 * k)
        for q_, q in (("L", 1), ("R", -1)):
            p.turn(f"fore.{q_}", x=q * (30 * mad * math.sin(2 * math.pi * 5 * s + q) + 40 * late), z=-q * 20 * late)
            p.turn(f"hind.{q_}", x=q * (26 * mad * math.sin(2 * math.pi * 5 * s + q + 1) + 30 * late))
            for w_ in ("fore", "hind"):
                p.size(f"{w_}.{q_}", 1 - 0.34 * late)
            p.turn(f"claw.{q_}", z=-q * 16 * late)
        p.turn("tail", y=-26 * late)

    m.info["air"] = True
    m.info["look"] = {"drop": 0.7}       # the eye goes first
    m.info["down"] = 1.0       # seconds until it meets the ground in every death
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", 1.9, walk, True, trail(True, (-7, 0, 0)))
    m.clip("attack", 0.72, attack, True, trail(True), hit=0.0)
    m.clip("align", 0.7, align, False, trail(False))
    m.clip("a_idle", 4.0, a_idle, True, trail(True))
    m.clip("a_walk", 2.4, a_walk, True, trail(True, (-5, 0, 0)))
    m.clip("a_attack", 0.72, a_attack, True, trail(True), hit=0.0)
    m.clip("grow", 3.6, grow, False, trail(False))
    m.clip("death", 1.9, wither, False, trail(False), fades=[0.3, 1.7])
    m.clip("death2", 1.7, shatter, False, trail(False, tail=False))
    m.clip("death3", 2.0, burn, False, trail(False))
