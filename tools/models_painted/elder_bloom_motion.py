"""How the Elder Bloom moves: it does not walk, it is carried by its own light; wood, leaves and roots come after. It gathers light
over its head between its hands and casts it down; the mane closes and opens with it."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, tear, wave
from plants_moves import reach

SIDES = ((1, "L"), (-1, "R"))


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    M = [b for b in m.bones if b.startswith("mane")]
    RO = [int(b[5:]) for b in m.bones if b.startswith("rootb")]
    LO = [b for b in m.bones if b.startswith("loose")]
    hinge = {k: Vector(v) for k, v in m.hinges.items()}
    REST = {s: rest[f"hand.{s}"] for _, s in SIDES}
    far = {"0": (0.55, 0.85), "1": (-0.20, 1.0), "2": (-0.85, 0.62)}

    def trail(loop, wind=(0, 0, 0), limp=1.0, floor=None):
        def after(poses, seconds):
            hang(poses, seconds, [(f"root{k}", rest[f"rootb{k}"]) for k in RO], loop, stiff=75 / limp, damp=6, weight=2 * limp, wind=wind, limit=50)
            hang(poses, seconds, [(f"rootb{k}", rest[f"rootb{k}"] + (rest[f"rootb{k}"] - rest[f"root{k}"]) * 1.0) for k in RO], loop, stiff=36 / limp, damp=4, weight=2 * limp, wind=wind, limit=60)
            hang(poses, seconds, [(f"tail{k}", rest[f"tailb{k}"]) for k in (0, 1)], loop, stiff=60, damp=6, weight=3, wind=wind, limit=50)
            hang(poses, seconds, [(f"tailb{k}", rest[f"tailb{k}"] + Vector((-0.2, 0, -0.4))) for k in (0, 1)], loop, stiff=34, damp=4, weight=3, wind=wind, limit=60)
            hang(poses, seconds, [(f"cape{i}.{s}", rest[f"cape{i}.{s}"] + Vector((far[str(i)][0], far[str(i)][1] * q, 0)) * 0.6) for i in range(3) for q, s in SIDES], loop, stiff=150, damp=7, weight=0, wind=wind, limit=35)
            hang(poses, seconds, [("beard", rest["beard"] + Vector((0.02, 0, -0.4)))], loop, stiff=60, damp=5, weight=8, wind=wind, limit=60)
        return after

    def mane(p, deg, lag=lambda k: 0.0):
        """+ closes it over the face."""
        for k, n in enumerate(M):
            p.r[n] = Matrix.Rotation(math.radians(deg + lag(k)), 3, hinge[n])

    def hands(p, at=None, roll=None, claw=0.0, free=0.0):
        """Hands to places in the chest's frame (given for the left one), pole outward and back."""
        R, P = p.world("chest")
        for q, s in SIDES:
            d = Vector((at or {}).get(s, (0, 0, 0)))
            t = P + R @ (REST[s] + Vector((d.x, d.y * q, d.z)) - rest["chest"])
            reach(p, f"arm.{s}", f"fore.{s}", f"hand.{s}", t, R @ Vector((-0.7, 0.9 * q, -0.1)))
            a = (roll or {}).get(s, (0, 0, 0))
            p.turn(f"hand.{s}", x=a[0] * q, y=a[1], z=a[2] * q)
            p.turn(f"claw.{s}", y=claw)

    def orbit(p, turns, wide=1.0, up=0.0, size=1.0, bob=0.0):
        for k, n in enumerate(LO):
            a = turns * 360
            c = Matrix.Rotation(math.radians(a), 3, "Z") @ rest[n]
            p.p[n] = Vector((c.x * wide, c.y * wide, c.z + up + 0.10 * math.sin(2 * math.pi * (bob + k / 3)))) - rest[n]
            p.turn(n, z=a)
            p.size(n, size)

    def orb(p, at=None, size=0.0):
        """Between the palms, or at a place."""
        if at is None:
            at = (p.world("claw.L")[1] + p.world("claw.R")[1]) / 2
        p.p["orb"] = Vector(at) - rest["orb"]
        p.size("orb", max(size, 0.001))

    def idle(p, t):
        b = wave(t, 2)
        gaze = ease(t, (0.55, 0), (0.66, 1), (0.84, 1), (0.95, 0))      # it lifts a hand and looks at the light in it
        p.move("body", 0, 0.03 * wave(t, 1, 0.1), 0.045 * b + 0.05)
        p.turn("body", x=1.6 * wave(t, 1, 0.3), y=1.5 * wave(t, 2, 0.2), z=3 * wave(t, 1))
        p.turn("chest", y=2.4 * wave(t, 2, -0.12) - 2 * gaze, x=1.4 * wave(t, 1, 0.15), z=-4 * gaze)
        p.turn("head", y=2 * wave(t, 2, -0.2) + 9 * gaze, z=6 * wave(t, 1, -0.1) * (1 - gaze) + 24 * gaze, x=5 * gaze)
        mane(p, -2 + 5 * wave(t, 2, -0.15), lambda k: 2.5 * wave(t, 2, k / len(M)))
        hands(p, {"L": (0.05 * wave(t, 2, -0.1) + 0.12 * gaze, -0.28 * gaze, 0.05 * wave(t, 2, -0.18) + 0.42 * gaze), "R": (0.05 * wave(t, 2, 0.05), 0, 0.05 * wave(t, 2, -0.3))},
              {"L": (40 * gaze, -46 * gaze + 5 * b, 0), "R": (0, 5 * b, 0)}, 8 * wave(t, 2, -0.3) + 10 * gaze)
        orbit(p, t, 1 + 0.05 * b, 0, 1, t)
        R, P = p.world("claw.L")
        orb(p, P + Vector((0.06, 0, 0.20 + 0.03 * wave(t, 6))), 0.72 * ease(t, (0.60, 0), (0.68, 1.1), (0.72, 1), (0.84, 1), (0.89, 0)))

    def walk(p, t):
        """It leans into it and sails; two long strokes of the hands to a round."""
        w = 2 * math.pi
        surge = math.sin(w * (2 * t))
        p.move("body", 0.05 * surge, 0.05 * math.sin(w * t), 0.07 + 0.045 * math.sin(w * (2 * t + 0.2)))
        p.turn("body", y=14 + 3 * math.sin(w * (2 * t + 0.1)), x=-3.5 * math.sin(w * (t + 0.1)), z=5 * math.cos(w * t))
        p.turn("chest", y=5 + 2.5 * math.sin(w * (2 * t - 0.05)), x=2 * math.sin(w * t), z=5 * math.cos(w * (t - 0.06)))
        p.turn("head", y=-13 - 3 * math.sin(w * (2 * t - 0.02)), z=-8 * math.cos(w * (t - 0.04)), x=1.5 * math.sin(w * t))
        mane(p, -12 + 4 * math.sin(w * (2 * t - 0.2)), lambda k: 3 * math.sin(w * (2 * t + k / len(M))))
        at, roll = {}, {}
        for q, s in SIDES:
            u = t + (0 if q > 0 else 0.5)
            at[s] = (-0.16 + 0.34 * math.cos(w * u), 0.10 - 0.06 * math.cos(w * u), 0.08 + 0.14 * math.sin(w * u))
            roll[s] = (0, 14 + 24 * math.sin(w * (u - 0.08)), 0)
        hands(p, at, roll, 10)
        orbit(p, 0.06 * math.sin(w * t), 1.0, 0, 1, t)
        for n in LO:
            p.p[n] += Vector((-0.10, 0, 0.05))
        orb(p)

    HIT, LONG = 0.26, 1.2

    def attack(p, t):
        s = t * LONG
        pull = ease(s, (0, 0.35), (0.16, 1, "out"), (HIT, 0.1, "in"), (HIT + 0.04, 0), (0.75, 0), (1.2, 0.35))
        push = ease(s, (0.18, 0), (HIT + 0.03, 1, "out"), (0.50, 0.80), (0.95, 0))
        p.move("body", -0.10 * pull + 0.20 * push, 0, 0.05 + 0.07 * pull - 0.04 * push)
        p.turn("body", y=-7 * pull + 10 * push)
        p.turn("chest", y=-9 * pull + 9 * push + 2 * settle(s, HIT + 0.05, 1, 3, 5))
        p.turn("head", y=8 * pull - 14 * push)
        mane(p, 24 * pull - 26 * push, lambda k: 4 * settle(s, HIT + 0.04, 1, 4, 5))
        # both hands round a light before the breast, then out
        g = {k: Vector((-0.22, -0.46, 1.50)) * pull + Vector((0.42, -0.34, 0.30)) * push for k in "LR"}
        hands(p, g, {k: (20 * pull, -105 * pull - 30 * push, -10 * pull + 8 * push) for k in "LR"}, 26 * pull - 24 * push)
        orbit(p, ease(s, (0, 0), (HIT, 0.12, "in"), (1.2, 0)), 1 - 0.34 * pull + 0.20 * push, 0.14 * pull, 1, t)
        orb(p, None, ease(s, (0, 0.25), (0.14, 1.2), (HIT - 0.01, 1.5), (HIT + 0.03, 0), (0.85, 0), (1.2, 0.25)))

    def grow(p, t):
        """Two lights circle each other on the ground and become one; roots knot, the cage closes, the hands come, and last the
        mane opens. Nine seconds in the game: it is made for slowness."""
        s = t * 6.0
        rise = ease(s, (0.5, 0), (2.8, 1), (3.6, 0.95), (4.8, 1))
        cage = ease(s, (0.5, 0), (2.2, 1))
        arms = ease(s, (2.6, 0), (3.8, 1.08), (4.2, 1))
        head = ease(s, (3.0, 0), (3.9, 1))
        bloom = ease(s, (4.2, 0), (5.1, 1.25), (5.7, 1))
        cape = ease(s, (3.4, 0), (4.8, 1))
        p.move("body", 0.10 * (1 - rise) * math.cos(s * 2.2), 0.10 * (1 - rise) * math.sin(s * 2.2), -0.62 * (1 - rise) + 0.05)
        p.turn("body", z=-300 * (1 - ease(s, (0, 0), (4.0, 1))), y=14 * (1 - rise))
        p.size("body", 0.42 + 0.58 * cage)
        p.turn("chest", y=34 * (1 - head), x=3 * wave(t, 5) * (1 - rise))
        p.turn("head", y=46 * (1 - ease(s, (3.6, 0), (4.7, 1.1), (5.3, 1))))
        p.size("head", 0.2 + 0.8 * head)
        mane(p, 82 * (1 - bloom), lambda k: 5 * math.sin(k * 2.3) * (1 - bloom))
        for q, n in SIDES:
            for b in ("arm", "fore", "hand"):
                p.size(f"{b}.{n}", 1)
            p.size(f"arm.{n}", max(0.02, arms))
            for i in range(3):
                p.size(f"cape{i}.{n}", 0.05 + 0.95 * ease(s, (3.4 + 0.25 * i, 0), (4.5 + 0.25 * i, 1)))
        for k in (0, 1):
            p.size(f"tail{k}", 0.05 + 0.95 * cape)
        up = ease(s, (4.4, 0), (5.0, 1), (5.5, 0))
        hands(p, {k: (-0.25 * (1 - arms) + 0.1 * up, 0.10 * up - 0.2 * (1 - arms), 0.55 * up) for k in "LR"}, {k: (0, -40 * up, 0) for k in "LR"}, -18 * up)
        for k in RO:
            p.size(f"root{k}", 0.3 + 0.7 * ease(s, (0.1 * k, 0), (1.6 + 0.1 * k, 1)))
        orbit(p, ease(s, (0, -2.5), (6, 0, "out")), 0.45 + 0.55 * ease(s, (1.5, 0), (5, 1)), -0.55 * (1 - rise), 1, t)
        orb(p, p.world("chest")[1] + Vector((0.02, 0, 0.10)), 2.3 * ease(s, (0, 0.6), (0.5, 1), (1.4, 1.1), (2.8, 0)) * (1 + 0.06 * math.sin(s * 9)))

    def sink(p, s, down):
        p.move("body", 0, 0, -0.56 * down)

    def wither(p, t):
        """The light goes up out of it and the wood has nothing left to hold it: hands first, then it kneels into its roots and the
        petals fall."""
        s = t * 3.0
        out = ease(s, (0.1, 0), (1.3, 1))
        down = ease(s, (0.55, 0), (1.30, 1, "in"))
        jolt = settle(s, 1.30, 1, 3.5, 6)
        p.move("body", -0.04 * down, 0, 0.05 + 0.10 * math.sin(math.pi * min(s / 0.6, 1)) - 0.66 * down + 0.02 * jolt)
        p.turn("body", y=-8 * math.sin(math.pi * min(s / 0.8, 1)) + 6 * down, x=6 * down)
        p.turn("chest", y=-12 * ease(s, (0, 0), (0.4, 1), (0.9, 0)) + 30 * ease(s, (1.0, 0), (1.7, 1)) + 2 * jolt, x=7 * down)
        p.turn("head", y=-16 * ease(s, (0, 0), (0.4, 1), (1.0, 0)) + 26 * ease(s, (1.2, 0), (2.0, 1)), z=12 * down)
        mane(p, -8 * out, lambda k: -34 * ease(s, (1.2 + 0.09 * ((k * 4) % 9), 0), (1.7 + 0.09 * ((k * 4) % 9), 1)))
        hands(p, {"L": (0.05, 0.10 * down, 0.25 * math.sin(math.pi * min(s / 0.9, 1)) - 0.05 * down), "R": (-0.05, 0.10 * down, 0.18 * math.sin(math.pi * min(s / 0.7, 1)) - 0.05 * down)}, None, 30 * down)
        for q, n in SIDES:          # they drop as the light lets go
            k = ease(s, (0.75 if q > 0 else 0.60, 0), (1.15 if q > 0 else 0.98, 1, "in"))
            R, P = p.world(f"fore.{n}")
            g = P.copy()
            land = Vector((0.45 if q > 0 else 0.20, 1.0 * q, 0.13))
            p.put(f"fore.{n}", g.lerp(land, k), (turn(y=34 * k, x=14 * q * k) @ R))
        orbit(p, 0.5 * ease(s, (0, 0), (1.6, 1)), 1 + 0.25 * out, 0.0, 1, t)
        for k, n in enumerate(LO):
            f = ease(s, (0.3 + 0.12 * k, 0), (1.5 + 0.12 * k, 1, "in"))
            z = (rest[n] + p.p[n]).z
            p.p[n].z += (0.04 - z) * f
            p.p[n].x += 0.10 * math.sin(s * 5 + k) * (1 - f) * out
        orb(p, p.world("chest")[1] + Vector((0.25, 0, 0.2 + 2.0 * ease(s, (0.1, 0), (1.5, 1)))), 1.1 * ease(s, (0.05, 0), (0.3, 1), (1.5, 0)))

    torn = {}

    def shatter(p, t):
        """The light bursts the cage."""
        s = t * 2.2
        boom = ease(s, (0, 0), (0.06, 1, "out"))
        down = ease(s, (0.05, 0), (0.45, 1, "in"))
        jolt = settle(s, 0.45, 1, 4, 7)
        p.move("body", -0.10 * boom, 0, -0.62 * down + 0.02 * jolt)
        p.turn("body", y=-18 * boom + 8 * down, x=-10 * down)
        p.turn("chest", y=-26 * boom - 20 * down)
        mane(p, -50 * boom)
        hands(p)
        orbit(p, 0.2 * boom, 1 + 1.6 * ease(s, (0, 0), (0.7, 1, "out")), 0, 1, t)
        for k, n in enumerate(LO):
            z = (rest[n] + p.p[n]).z
            p.p[n].z += (0.04 - z) * ease(s, (0.2, 0), (1.2 + 0.1 * k, 1, "in"))
        orb(p, p.world("chest")[1] + Vector((0, 0, 0.2)), 4.0 * boom * (1 - ease(s, (0.06, 0), (0.16, 1))))
        tear(p, s, torn, [("head", (1.8, 0.7, 4.0), (60, 300, 120), 0.24, turn(y=-30, z=40)), ("fore.L", (1.0, 2.0, 3.6), (200, 160, 90), 0.13, turn(y=30, z=30)), ("fore.R", (1.3, -1.8, 4.0), (-160, 240, -60), 0.13, turn(y=30, z=-50)),
                          ("arm.L", (-1.0, 2.0, 2.6), (240, 40, 60), 0.12, turn(x=-60)), ("arm.R", (-1.3, -1.7, 2.9), (-220, 80, 30), 0.12, turn(x=60)), ("cape1.L", (-0.4, 2.2, 4.2), (200, 120, 200), 0.08, turn(x=16)), ("cape1.R", (0.3, -2.3, 3.9), (-240, 60, -160), 0.08, turn(x=-16))])

    def burn(p, t):
        """It opens its arms to the fire, which goes up through the mane, and falls in on itself as coal."""
        s = t * 2.8
        fire = ease(s, (0, 0), (0.15, 1), (1.3, 0.9), (1.6, 0))
        up = ease(s, (0.05, 0), (0.50, 1), (1.1, 1), (1.45, 0))
        down = ease(s, (1.10, 0), (1.60, 1, "in"))
        jolt = settle(s, 1.60, 1, 4, 7)
        late = ease(s, (0.5, 0), (2.5, 1))
        p.move("body", 0, 0, 0.05 + 0.16 * up - 0.64 * down + 0.02 * jolt)
        p.turn("body", z=170 * ease(s, (0.1, 0), (1.6, 1)), x=4 * math.sin(s * 13) * fire, y=-7 * up + 8 * down)
        p.turn("chest", y=-16 * up + 34 * down, x=5 * math.sin(s * 17) * fire)
        p.turn("head", y=-24 * up + 30 * down)
        mane(p, -16 * up + 46 * down, lambda k: 9 * math.sin(s * 19 + 2 * k) * fire)
        for n in M:
            p.size(n, 1 - 0.55 * late)
        hands(p, {k: (-0.10 * up + 0.10 * down, 0.15 * up - 0.1 * down, 0.75 * up - 0.10 * down) for k in "LR"}, {k: (0, -50 * up + 30 * down, 0) for k in "LR"}, -20 * up + 34 * down)
        for q, n in SIDES:
            for i in range(3):
                p.size(f"cape{i}.{n}", 1 - 0.5 * late)
        orbit(p, 0.9 * ease(s, (0, 0), (1.6, 1)), 1 - 0.35 * late, 0.7 * ease(s, (0, 0), (1.5, 1)), max(0.001, 1 - ease(s, (0.5, 0), (1.5, 1))), t)
        orb(p)

    m.info["stride"] = 3.15
    m.info["look"] = {"chest": 0.25, "head": 0.55}
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", 1.6, walk, True, trail(True, (-5, 0, 0)))
    m.clip("attack", LONG, attack, False, trail(False), hit=HIT)
    m.clip("grow", 6.0, grow, False, trail(False))
    m.clip("death", 3.0, wither, False, trail(False, limp=1.6), fades=[0.1, 2.2])
    m.clip("death2", 2.2, shatter, False, trail(False, limp=1.6))
    m.clip("death3", 2.8, burn, False, trail(False))
