"""How the Snapvine moves: it rows with its leaves like a ray, the jaws ajar, and its vines come after in waves. Its beam leaves the
open throat. To reveal it gapes at the sky and lets its light out; to lay a trap it fills its cheeks and spits it below."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, tear, wave

SIDES = ((1, "L"), (-1, "R"))


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    low = rest["body"].z

    def trail(loop, wind=(0, 0, 0), heavy=2.0, limit=70):
        def after(poses, seconds):
            hang(poses, seconds, [(f"vine{i}", rest[f"vineb{i}"]) for i in range(4)], loop, stiff=70, damp=5, weight=heavy, wind=wind, limit=limit)
            hang(poses, seconds, [(f"vineb{i}", rest[f"vineb{i}"] * 2 - rest[f"vine{i}"]) for i in range(4)], loop, stiff=30, damp=3.4, weight=heavy, wind=wind, limit=limit)
            hang(poses, seconds, [(f"eye.{s}", rest[f"eye.{s}"] + Vector((0.05, 0.07 * q, 0.16))) for q, s in SIDES], loop, stiff=420, damp=9, weight=0, limit=26)
        return after

    def jaws(p, gape, bias=0.5):
        """Degrees between the lobes more than at rest; bias: how much of it the upper one takes."""
        p.turn("upper", y=-gape * bias)
        p.turn("lower", y=gape * (1 - bias))

    def row(p, a, b, sweep=0.0, twist=0.0):
        """a: the arm of the front pair, b: its end; the back pair follows in proportion."""
        for q, s in SIDES:
            for k, g in ((0, 1.0), (1, 0.75)):
                p.turn(f"wing{k}.{s}", x=q * a * g, z=q * sweep * (1 + 0.3 * k), y=twist)
                p.turn(f"wingk{k}.{s}", x=q * b * g, z=q * sweep * 0.4)

    def beat(p, u, big=1.0, lift=4, sweep=0.0):
        w = 2 * math.pi * u
        for q, s in SIDES:
            for k, lag in ((0, 0.0), (1, 0.9)):
                p.turn(f"wing{k}.{s}", x=q * (lift + 24 * big * math.cos(w - lag)), y=-9 * big * math.sin(w - lag), z=q * sweep * (1 + 0.3 * k))
                p.turn(f"wingk{k}.{s}", x=q * 26 * big * math.cos(w - lag - 1.2), z=q * sweep * 0.4)

    def little(p, deg, lag=lambda i: 0.0):
        for i in (2, 3):
            p.turn(f"snap{i}u", y=deg + lag(i))
            p.turn(f"snap{i}d", y=-deg - lag(i))

    def idle(p, t):
        """It hangs there, sees something small go by, follows it with the whole head, and has it."""
        b = wave(t, 2)
        see = ease(t, (0.34, 0), (0.40, 1), (0.60, 1), (0.72, 0))
        arc = ease(t, (0.40, -30), (0.56, 34), (0.62, 34), (0.76, 0)) if t > 0.40 else ease(t, (0.30, 0), (0.40, -30))
        snap = ease(t, (0.555, 0), (0.575, 1, "out"), (0.66, 1), (0.74, 0))
        chew = math.sin(t * 2 * math.pi * 18) * ease(t, (0.60, 0), (0.64, 1), (0.84, 1), (0.90, 0))
        p.move("body", 0.12 * snap * (1 - ease(t, (0.60, 0), (0.72, 1))), 0.03 * wave(t, 1), 0.055 * wave(t, 4, 0.1) + 0.03 * see)
        p.turn("body", y=-4 + 2.5 * wave(t, 4, 0.3) - 7 * see, x=3 * wave(t, 1, 0.2) + 0.15 * arc * see, z=0.35 * arc)
        p.turn("neck", y=-9 - 8 * see + 16 * snap, z=0.65 * arc)
        jaws(p, 17 + 5 * b + 22 * see * (1 - snap) - 32 * snap * (1 - ease(t, (0.62, 0), (0.80, 1))) + 4 * chew)
        beat(p, t * 4, 0.8)
        p.size("throat", 0.9 + 0.08 * b - 0.3 * snap)
        little(p, 8 * wave(t, 4, 0.3) + 4)

    def walk(p, t):
        w = 2 * math.pi
        p.move("body", 0.05 * math.sin(w * (t - 0.1)), 0, 0.075 * math.sin(w * (t - 0.16)))
        p.turn("body", y=9 + 4 * math.sin(w * (t - 0.02)))
        p.turn("neck", y=-5 - 4 * math.sin(w * (t - 0.10)))
        jaws(p, 12 + 6 * math.sin(w * (t - 0.3)))
        beat(p, t, 1.35, 2, 10)
        little(p, -6)

    def attack(p, t):
        """The beam stands as long as it has somebody, and it shakes with it."""
        u = t * 2 * math.pi
        p.move("body", -0.04 + 0.012 * math.sin(3 * u), 0, 0.03 * math.sin(u))
        p.turn("body", y=5 + 1.5 * math.sin(u + 1))
        p.turn("neck", y=3 + 1.5 * math.sin(3 * u), z=2.0 * math.sin(2 * u), x=2 * math.sin(3 * u + 1))
        jaws(p, 50 + 5 * math.sin(3 * u), 0.55)
        beat(p, t, 0.9, 10, -8)
        p.size("throat", 1.35 + 0.16 * math.sin(4 * u))
        little(p, 20 + 10 * math.sin(3 * u))

    HIT, FALLS = 0.42, 0.22         # the sim casts at once: the wind-up is played in half its time

    def quick(s, long):
        return s * HIT / FALLS if s < FALLS else HIT + (s - FALLS) * (long - HIT) / (long - FALLS)

    def reveal(p, t):
        """It rears, gapes at the sky, and its light goes up."""
        s = quick(t * 1.5, 1.5)
        up = ease(s, (0, 0), (0.30, 1), (0.85, 1), (1.35, 0))
        gape = ease(s, (0.10, 0), (0.28, -0.25), (HIT, 1, "out"), (0.90, 0.85), (1.20, 0))
        sh = settle(s, HIT, 1, 4, 5)
        p.move("body", -0.10 * up, 0, 0.16 * up + 0.05 * sh)
        p.turn("body", y=-34 * up)
        p.turn("neck", y=-26 * up)
        jaws(p, 84 * gape + 5 * sh)
        p.size("throat", 1 + 1.3 * ease(s, (0.25, 0), (HIT, 1), (0.9, 0.7), (1.2, 0)) + 0.1 * sh)
        row(p, 30 * up - 44 * ease(s, (0.28, 0), (HIT + 0.04, 1, "out"), (1.1, 0)), 18 * up - 30 * ease(s, (0.32, 0), (HIT + 0.10, 1, "out"), (1.1, 0)), -10 * up)
        little(p, 46 * gape)

    def stasis(p, t):
        """Its cheeks fill, it whips its head down and spits the trap below."""
        s = quick(t * 1.4, 1.4)
        rear = ease(s, (0, 0), (0.24, 1), (HIT - 0.04, 0.9), (HIT + 0.04, 0))
        spit = ease(s, (HIT - 0.06, 0), (HIT + 0.02, 1, "out"), (0.62, 0.9), (1.10, 0))
        gulp = math.sin(s * 40) * ease(s, (0.05, 0), (0.15, 1), (HIT - 0.08, 0.8), (HIT, 0))
        sh = settle(s, HIT + 0.02, 1, 4, 5)
        p.move("body", -0.12 * rear + 0.10 * spit, 0, 0.16 * rear + 0.10 * spit + 0.03 * sh)
        p.turn("body", y=-24 * rear + 22 * spit + 3 * sh)
        p.turn("neck", y=-30 * rear + 42 * spit + 4 * sh, x=3 * gulp)
        jaws(p, 10 * (1 - min(rear + spit, 1)) - 8 * rear + 78 * spit + 5 * sh)
        for n in ("upper", "lower"):
            p.size(n, (1, 1 + 0.10 * rear + 0.03 * gulp, 1 + 0.22 * rear + 0.06 * gulp))
        p.size("throat", 1 + 0.5 * rear + 0.9 * ease(s, (HIT - 0.05, 0), (HIT, 1), (0.8, 0)))
        row(p, 34 * rear - 26 * spit, 22 * rear - 18 * spit, 8 * spit - 8 * rear)
        little(p, 34 * spit)

    def grow(p, t):
        """A green fist of a bud, hung in its own leaves; the leaves unwrap, the vines drop, the jaws yawn for the first time."""
        un = ease(t, (0.30, 1), (0.62, -0.08), (0.72, 0))
        un2 = ease(t, (0.40, 1), (0.72, -0.08), (0.82, 0))
        yawn = ease(t, (0.62, 0), (0.76, 1), (0.84, 1), (0.92, -0.15), (0.96, 0))
        k = ease(t, (0.68, 0), (0.84, 1))
        sh = math.sin(t * 74) * ease(t, (0.10, 0), (0.16, 1), (0.22, 0))
        p.size("body", 0.60 + 0.40 * ease(t, (0.15, 0), (0.65, 1)))
        p.move("body", 0, 0, 0.05 * wave(t, 2) - 0.10 * un)
        p.turn("body", y=-64 * max(un, 0) - 12 * yawn, x=6 * sh, z=90 * (1 - ease(t, (0, 0), (0.75, 1))))
        p.turn("neck", y=-12 * yawn)
        jaws(p, -16 * max(un, 0) + 66 * yawn)
        p.size("throat", 0.6 + 0.4 * k + 0.5 * max(yawn, 0))
        w = 2 * math.pi * 5 * t
        for q, s in SIDES:
            for i, u in ((0, un), (1, un2)):
                p.turn(f"wing{i}.{s}", x=q * (-96 * u + k * (4 + 20 * math.cos(w - 0.9 * i))), z=q * (-24 if i == 0 else 6) * u)
                p.turn(f"wingk{i}.{s}", x=q * (-70 * u + k * 22 * math.cos(w - 0.9 * i - 1.2)))
        for i in range(4):
            p.size(f"vine{i}", max(0.08, ease(t, (0.45 + 0.05 * i, 0), (0.80 + 0.05 * i, 1))))
        little(p, 30 * math.sin(t * 50) * ease(t, (0.82, 0), (0.88, 1), (0.97, 0)))

    DOWN = 1.10

    def fall(p, s, z=0.36):
        k = ease(s, (0.08, 0), (DOWN, 1, "in"))
        p.move("body", 0, 0, -(low - z) * k)
        return k

    def wither(p, t):
        """It gasps, goes over on its side, and its jaws snap once more when it is already on the ground."""
        s = t * 2.6
        gasp = ease(s, (0, 0), (0.20, 1, "out"), (0.60, 0.5), (DOWN, 0.9))
        k = fall(p, s)
        land = ease(s, (DOWN - 0.03, 0), (DOWN + 0.10, 1, "out"))
        jolt = settle(s, DOWN, 1, 4, 6)
        last = ease(s, (1.72, 0), (1.78, 1, "out"), (2.1, 0.75))
        p.turn("body", x=-48 * ease(s, (0.1, 0), (DOWN, 1)) + 26 * land + 3 * jolt, y=-20 * gasp * (1 - k) + 16 * k - 8 * land, z=-70 * ease(s, (0, 0), (DOWN, 1)))
        p.turn("neck", y=-14 * gasp * (1 - land) + 8 * land, z=16 * land)
        jaws(p, 44 * gasp - 40 * last, 0.7)
        p.size("throat", max(0.02, 1 - ease(s, (0.1, 0), (1.7, 1))))
        f = math.sin(s * 15) * (1 - ease(s, (0.1, 0), (0.8, 1)))
        row(p, 30 * k * (1 - land) - 12 * land + 18 * f + 5 * jolt, 30 * k * (1 - land) - 4 * land + 14 * f, 14 * land)
        little(p, 20 * gasp - 20 * ease(s, (1.9, 0), (1.95, 1)))

    torn = {}

    def shatter(p, t):
        s = t * 2.0
        boom = ease(s, (0, 0), (0.06, 1, "out"))
        k = fall(p, s, 0.20)
        land = ease(s, (DOWN - 0.03, 0), (DOWN + 0.10, 1, "out"))
        p.turn("body", x=300 * ease(s, (0, 0), (DOWN, 1)) + 50 * land, y=-30 * boom * (1 - k), z=50 * k)
        jaws(p, 110 * boom)
        p.size("throat", max(0.01, (1 + 1.2 * boom) * (1 - ease(s, (0.06, 0), (0.25, 1)))))
        row(p, 26 * boom * (1 - land), 20 * boom * (1 - land), 10)
        tear(p, s, torn, [("upper", (1.0, 0.7, 4.2), (160, -380, 90), 0.22, turn(x=12, y=8)), ("lower", (2.0, -1.0, 1.6), (120, 300, 60), 0.28, turn(x=180, z=40)), ("wing0.L", (0.4, 2.6, 2.6), (240, 60, 200), 0.05, turn(z=20)),
                          ("wing1.R", (-1.6, -2.2, 2.8), (-260, 90, -180), 0.05, turn(z=-20)), ("vine2", (-2.4, 1.2, 1.8), (90, 120, 260), 0.05, turn(z=70))])

    def burn(p, t):
        """It bites at its own flames, round and round, and comes down as a fist of coal."""
        s = t * 2.5
        fire = ease(s, (0, 0), (0.1, 1), (0.95, 0.9), (1.2, 0))
        late = ease(s, (0.4, 0), (2.1, 1))
        k = ease(s, (0.35, 0), (DOWN, 1, "in"))
        land = ease(s, (DOWN - 0.03, 0), (DOWN + 0.10, 1, "out"))
        jolt = settle(s, DOWN, 1, 4, 7)
        p.move("body", 0, 0, 0.14 * ease(s, (0, 0), (0.3, 1), (0.8, 0)) - (low - 0.32) * k + 0.02 * jolt)
        p.turn("body", z=430 * ease(s, (0, 0), (DOWN, 1)), x=20 * math.sin(s * 9) * fire - 10 * land, y=-12 * fire)
        p.turn("neck", z=38 * fire, y=10 * math.sin(s * 14) * fire + 10 * land)
        jaws(p, (26 + 30 * math.sin(s * 24)) * fire - 14 * late)
        p.size("throat", max(0.02, 1 + 0.4 * fire - 1.4 * late))
        w = s * 2 * math.pi * 3.5
        row(p, (6 + 34 * math.cos(w)) * fire - 34 * late, 28 * math.cos(w - 1.2) * fire - 70 * late, 20 * late)
        for _, n in SIDES:
            for i in (0, 1):
                p.size(f"wing{i}.{n}", 1 - 0.38 * late)
        for i in range(4):
            p.size(f"vine{i}", 1 - 0.4 * late)
        little(p, 20 * math.sin(s * 30) * fire)

    m.info["air"] = True
    m.info["down"] = DOWN
    m.info["look"] = {"neck": 0.6}
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", 0.9, walk, True, trail(True, (-14, 0, 0)))
    m.clip("attack", 0.8, attack, True, trail(True, (-4, 0, 0)), hit=0.0)
    m.clip("reveal", 1.5, reveal, False, trail(False), hit=FALLS, upper="body")
    m.clip("stasis", 1.4, stasis, False, trail(False), hit=FALLS, upper="body")
    m.clip("grow", 3.4, grow, False, trail(False))
    m.clip("death", 2.6, wither, False, trail(False, heavy=6), fades=[0.3, 2.1])
    m.clip("death2", 2.0, shatter, False, trail(False, heavy=6))
    m.clip("death3", 2.5, burn, False, trail(False, heavy=6))
