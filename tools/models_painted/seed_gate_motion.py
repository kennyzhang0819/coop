"""How the Seed Gate moves: the keys whirl, the pod swings under them like a bell. Rooted, the husks are spread flat and the
light has slid down the roots, out from under them; the keys go round slowly, and four roots stand in the ground three cells below."""
import math

from mathutils import Matrix, Vector

from model import ease, settle, tear, wave


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    hinge = {k: Vector(v) for k, v in m.hinges.items()}
    low = rest["body"].z
    WIDE, BEAD = 88, 0.95        # rooted: how far the husks stand open, and how far down the roots the light hangs (half open they were a roof over it)
    REACH = (3.0 + 0.30 - 0.06 - 0.24) / 0.36       # how much longer a root gets to stand in the ground

    def husks(p, deg, lag=lambda k: 0.0):
        """+ opens them from below."""
        for k in range(4):
            p.r[f"husk{k}"] = Matrix.Rotation(math.radians(-(deg + lag(k))), 3, hinge[f"husk{k}"])

    def keys(p, turns, cone=0.0, flex=0.0, lag=lambda k: 0.0):
        """cone: degrees the blades stand up, flex: their ends more than that."""
        p.turn("rotor", z=360 * turns)
        for k in range(3):
            p.r[f"blade{k}"] = Matrix.Rotation(math.radians(-(cone + lag(k))), 3, hinge[f"blade{k}"])
            p.r[f"bladeb{k}"] = Matrix.Rotation(math.radians(-(flex + 0.5 * lag(k))), 3, hinge[f"blade{k}"])

    def roots(p, k, spread=0.0, sway=lambda i: 0.0, thick=1.0):
        """k: 0 curled up under the pod, 1 down in the ground."""
        for i in range(4):
            p.size(f"root{i}", (1 + 0.6 * k * thick, 1 + 0.6 * k * thick, 1 + (REACH - 1) * k))
            p.r[f"root{i}"] = Matrix.Rotation(math.radians(-(spread + sway(i))), 3, hinge[f"root{i}"])

    def idle(p, t):
        b = wave(t, 2)
        peek = ease(t, (0.30, 0), (0.36, 1), (0.52, 1), (0.60, 0))
        p.move("body", 0.02 * wave(t, 1), 0.03 * wave(t, 1, 0.25), 0.05 * b)
        p.turn("body", x=4 * wave(t, 2, 0.1), y=3 * wave(t, 1, 0.3) + 7 * peek, z=14 * wave(t, 1, 0.1) + 16 * math.sin((t - 0.36) * 24) * peek)
        keys(p, 6 * t, 7 + 3 * b, 4 + 3 * wave(t, 2, -0.1))
        husks(p, 2 + 2 * wave(t, 2, -0.1), lambda k: 9 * peek * (k == 0) + 1.5 * wave(t, 4, k / 4))
        p.turn("core", z=360 * t)
        p.size("core", 1 + 0.05 * wave(t, 4))
        roots(p, 0, 6 + 6 * wave(t, 2, -0.15), lambda i: 8 * wave(t, 2, i / 4))

    def walk(p, t):
        w = 2 * math.pi
        p.move("body", 0, 0.03 * math.sin(w * t), 0.04 * math.sin(w * (2 * t)))
        p.turn("body", y=17 + 3 * math.sin(w * (2 * t + 0.1)), x=6 * math.sin(w * t))
        keys(p, 3 * t, 11 + 2 * math.sin(w * 2 * t), 8)
        husks(p, 1, lambda k: (4 if k == 2 else 0) + 2 * math.sin(w * (2 * t + k / 4)))
        p.turn("core", z=360 * t)
        roots(p, 0, 0, lambda i: (-26 if i in (0, 3) else 30) + 6 * math.sin(w * (2 * t + i / 4)))

    def attack(p, t):
        """It has no weapon; the contract wants a blow of everybody: it swings its pod."""
        s = t * 1.0
        k = ease(s, (0, 0), (0.18, -0.6), (0.30, 1, "out"), (1.0, 0))
        p.turn("body", y=-26 * k)
        p.move("body", 0.10 * k, 0, 0)
        keys(p, 2 * t, 8, 5)
        husks(p, 4 * abs(k))
        roots(p, 0)

    def load(p, t):
        """It opens below, draws in, and shuts with a gulp."""
        s = t * 1.2
        op = ease(s, (0, 0), (0.16, 1, "out"), (0.45, 0.9), (0.60, -0.10, "in"), (0.80, 0))
        gulp = settle(s, 0.60, 1, 3.2, 5)
        p.move("body", 0, 0, -0.16 * op + 0.07 * gulp)
        p.size("body", (1 + 0.05 * gulp, 1 + 0.05 * gulp, 1 - 0.06 * gulp))
        keys(p, 3 * t, 7 - 9 * op + 8 * gulp, 4 - 8 * op)
        husks(p, 46 * op, lambda k: 3 * gulp)
        p.size("core", 1 + 0.7 * op + 0.25 * gulp)
        p.move("core", 0, 0, -0.10 * op)
        p.turn("core", z=720 * t)
        roots(p, 0.10 * op, 30 * op - 40 * ease(s, (0.40, 0), (0.58, 1), (0.8, 0)))

    def unload(p, t):
        """The husks fly open and somebody is set down."""
        s = t * 1.1
        op = ease(s, (0, 0), (0.12, 1, "out"), (0.45, 0.85), (0.85, 0))
        push = ease(s, (0.08, 0), (0.22, 1, "out"), (0.60, 0))
        p.move("body", 0, 0, 0.12 * push)
        keys(p, 3 * t, 7 + 12 * push, 4 + 10 * push)
        husks(p, 52 * op)
        p.size("core", 1 - 0.35 * push + 0.2 * settle(s, 0.3, 1, 3, 4))
        p.move("core", 0, 0, -0.16 * push)
        p.turn("core", z=-720 * t)
        roots(p, 0.22 * push, 16 * op)

    def rooted(p, t, k=1.0):
        """The set form, or part of the way to it (k)."""
        b = wave(t, 2)
        p.move("body", 0, 0, -0.10 * k + 0.02 * b * k)
        p.turn("body", z=5 * wave(t, 1) * k, x=1.0 * wave(t, 1, 0.2) * k)
        husks(p, WIDE * k + 3 * b * k, lambda i: 2.5 * wave(t, 2, i / 4) * k)
        p.size("core", 1 + (0.62 + 0.10 * wave(t, 3)) * k)
        p.move("core", 0, 0, -BEAD * k + 0.05 * wave(t, 3) * k)

    def s_idle(p, t):
        rooted(p, t)
        keys(p, t, 12 + 2 * wave(t, 2), 3 + 2 * wave(t, 2, -0.1))
        p.turn("core", z=720 * t)
        roots(p, 1, 2.0, lambda i: 0.5 * wave(t, 2, i / 4))

    def s_load(p, t):
        """Rooted: the light comes up the roots with whom it has taken, the husks clap, and it goes down again."""
        s = t * 1.2
        up = ease(s, (0, 0), (0.45, 1, "in"), (0.60, 1), (1.05, 0))
        gulp = settle(s, 0.45, 1, 3.2, 5)
        rooted(p, 0.0)
        p.move("core", 0, 0, 0.62 * up)
        p.size("core", 1.62 + 0.35 * ease(s, (0, 0), (0.12, 1), (0.45, -0.4), (1.0, 0)))
        p.turn("core", z=720 * t)
        for k in range(4):
            p.r[f"husk{k}"] = Matrix.Rotation(math.radians(38 * up + 4 * gulp), 3, hinge[f"husk{k}"]) @ p.r[f"husk{k}"]
        p.move("body", 0, 0, 0.05 * gulp)
        keys(p, t / 3, 12 - 6 * up + 6 * gulp, 3)
        roots(p, 1, 2.0, thick=1 + 0.25 * up)

    def s_unload(p, t):
        """Rooted: the light drops down the roots and sets somebody down."""
        s = t * 1.1
        push = ease(s, (0, 0), (0.16, 1, "in"), (0.40, 0.8), (0.90, 0))
        rooted(p, 0.0)
        p.move("core", 0, 0, -0.85 * push)
        p.size("core", 1.62 - 0.30 * push + 0.25 * settle(s, 0.16, 1, 3, 4))
        p.turn("core", z=-720 * t)
        for k in range(4):
            p.r[f"husk{k}"] = Matrix.Rotation(math.radians(-14 * push), 3, hinge[f"husk{k}"]) @ p.r[f"husk{k}"]
        p.move("body", 0, 0, 0.08 * push)
        keys(p, t / 3, 12 + 8 * push, 3 + 6 * push)
        roots(p, 1, 2.0)

    def set_(p, t):
        """1.4 seconds: the keys brake, the roots strike down, the husks open."""
        s = t * 1.4
        brake = ease(s, (0, 0), (1.15, 1, "out"))
        strike = ease(s, (0.30, 0), (0.62, 1, "in"))
        op = ease(s, (0.60, 0), (0.98, 1.12), (1.18, 0.97), (1.32, 1))
        jolt = settle(s, 0.62, 1, 3.5, 5)
        rooted(p, 0.0, op)
        p.move("body", 0, 0, 0.10 * ease(s, (0, 0), (0.30, 1), (0.60, 0)) + 0.04 * jolt)
        p.turn("body", x=2.5 * jolt)
        keys(p, 2 * brake, 7 + 5 * ease(s, (0.5, 0), (1.3, 1)) - 6 * jolt, 4 - 1 * ease(s, (0.5, 0), (1.3, 1)) - 9 * jolt)
        p.turn("core", z=360 * ease(s, (0.4, 0), (1.4, 1)))
        roots(p, strike, 26 * ease(s, (0, 0), (0.25, 1), (0.50, 0)) + 2 * op)

    def grow(p, t):
        """A bud of bark hangs in the air, its keys folded down over it; they lift, and it begins to turn."""
        up = ease(t, (0.34, 0), (0.64, 1.15), (0.74, 1))
        spin = ease(t, (0.50, 0), (1, 1, "in"))
        sh = math.sin(t * 60) * ease(t, (0.12, 0), (0.18, 1), (0.26, 0))
        p.size("body", 0.62 + 0.38 * ease(t, (0.1, 0), (0.6, 1)))
        p.move("body", 0, 0, 0.05 * wave(t, 2))
        p.turn("body", x=5 * sh + 10 * ease(t, (0.44, 0), (0.56, 1), (0.72, 0)), y=3 * sh)
        keys(p, 3 * spin, -94 + 101 * up, -40 + 44 * up, lambda k: 10 * math.sin(k * 2.1) * (1 - min(up, 1)))
        husks(p, 2 + 24 * ease(t, (0.68, 0), (0.78, 1), (0.90, 0)))
        p.size("core", 0.5 + 0.5 * ease(t, (0.4, 0), (0.75, 1)) + 0.5 * ease(t, (0.68, 0), (0.78, 1), (0.90, 0)))
        roots(p, 0, 10)
        for i in range(4):
            p.size(f"root{i}", max(0.05, ease(t, (0.6, 0), (0.85, 1))))

    DOWN = 1.15

    def fall(p, s, z):
        k = ease(s, (0.08, 0), (DOWN, 1, "in"))
        p.move("body", 0, 0, -(low - z) * k)
        return k

    def slack(p, s, was):
        """Roots that stood in the ground let go and curl up as it comes down."""
        roots(p, was * (1 - ease(s, (0.0, 0), (0.9, 1))), 10 * (1 - was) + 30 * ease(s, (0.6, 0), (1.3, 1)))

    def bead(p, s, was):
        """The light goes back up where it came from."""
        p.move("core", 0, 0, -BEAD * was * (1 - ease(s, (0.0, 0), (0.55, 1))))

    def wither(was):
        def fn(p, t):
            """The light goes out; it autorotates down as a key does, sits, and the husks fall open."""
            s = t * 2.6
            k = fall(p, s, 0.86)
            land = ease(s, (DOWN - 0.03, 0), (DOWN + 0.12, 1, "out"))
            jolt = settle(s, DOWN, 1, 4, 6)
            tip = ease(s, (DOWN + 0.05, 0), (DOWN + 0.55, 1, "in"))
            p.turn("body", x=13 * math.sin(s * 8) * (1 - land) * ease(s, (0, 0), (0.4, 1)) + 16 * tip + 2 * jolt, y=10 * math.cos(s * 8) * (1 - land) * ease(s, (0, 0), (0.4, 1)) - 9 * tip, z=-200 * ease(s, (0, 0), (DOWN, 1)))
            keys(p, 2.4 * ease(s, (0, 0), (DOWN + 0.5, 1, "out")), (12 if was else 7) * (1 - k) + 24 * k * (1 - land) - 16 * tip + 5 * jolt, 18 * k * (1 - land) - 18 * tip, lambda i: 12 * math.sin(i * 2.4 + 1) * tip)
            op = ease(s, (DOWN + 0.10, 0), (DOWN + 0.70, 1))
            husks(p, WIDE * was * (1 - ease(s, (0, 0), (0.7, 1))), lambda i: (16 + 22 * abs(math.sin(i * 1.7 + 0.4))) * op)
            p.size("core", max(0.02, 1 + 0.62 * was - (1 + 0.62 * was) * ease(s, (0.1, 0), (1.5, 1))))
            bead(p, s, was)
            slack(p, s, was)
        return fn

    def shatter(was):
        torn = {}

        def fn(p, t):
            s = t * 2.1
            boom = ease(s, (0, 0), (0.06, 1, "out"))
            k = fall(p, s, 0.42)
            land = ease(s, (DOWN - 0.03, 0), (DOWN + 0.10, 1, "out"))
            p.turn("body", x=230 * ease(s, (0, 0), (DOWN, 1)), y=-40 * boom * (1 - k) + 20 * k, z=80 * k)
            keys(p, 1.2 * ease(s, (0, 0), (DOWN, 1, "out")), -30 * boom * (1 - land), -20 * boom)
            husks(p, 90 * boom * (1 - 0.6 * land))
            p.size("core", max(0.001, (1 + 1.6 * boom) * (1 - ease(s, (0.06, 0), (0.25, 1)))))
            bead(p, s, was)
            slack(p, s, was)
            tear(p, s, torn, [("blade0", (2.2, 0.8, 3.4), (60, 90, 900), 0.05, turn(z=20)), ("blade1", (-1.6, 2.2, 3.0), (90, 60, -800), 0.05, turn(z=-50)), ("husk0", (2.6, -0.7, 2.4), (200, 320, 90), 0.20, turn(y=-84)),
                              ("husk2", (-2.6, -0.5, 2.7), (-160, -300, 120), 0.20, turn(y=84, z=20)), ("husk3", (0.3, -2.4, 3.2), (300, 90, 60), 0.20, turn(x=-84))])
        return fn

    def burn(was):
        def fn(p, t):
            """The keys burn first and like paper; it drops, and the birch goes on burning."""
            s = t * 2.5
            fire = ease(s, (0, 0), (0.1, 1), (1.2, 0.8), (1.5, 0))
            late = ease(s, (0.2, 0), (1.5, 1))
            k = ease(s, (0.25, 0), (DOWN, 1, "in"))
            land = ease(s, (DOWN - 0.03, 0), (DOWN + 0.10, 1, "out"))
            jolt = settle(s, DOWN, 1, 4, 7)
            p.move("body", 0.08 * math.sin(s * 10) * fire * (1 - k), 0, 0.14 * ease(s, (0, 0), (0.25, 1), (0.6, 0)) - (low - 0.56) * k + 0.02 * jolt)
            p.turn("body", x=15 * math.sin(s * 10) * (1 - land) + 76 * ease(s, (DOWN - 0.2, 0), (DOWN + 0.35, 1, "in")), y=12 * math.cos(s * 9) * (1 - land), z=260 * ease(s, (0, 0), (DOWN, 1)))
            keys(p, 3.0 * ease(s, (0, 0), (DOWN, 1, "out")), 20 * fire + 30 * late, 50 * late, lambda i: 12 * math.sin(s * 21 + i * 2) * fire)
            for i in range(3):
                p.size(f"blade{i}", max(0.16, 1 - 0.84 * ease(s, (0.10 + 0.1 * i, 0), (1.0 + 0.1 * i, 1))))
            husks(p, WIDE * was * (1 - ease(s, (0, 0), (0.6, 1))) + 10 * fire, lambda i: 7 * math.sin(s * 17 + i * 1.6) * fire + 12 * late * abs(math.sin(i * 1.9)))
            p.size("core", max(0.01, 1 + 0.5 * fire - 1.5 * late))
            bead(p, s, was)
            slack(p, s, was)
        return fn

    m.info["air"] = True
    m.info["down"] = DOWN
    m.clip("idle", 6.0, idle, True)
    m.clip("walk", 1.5, walk, True)
    m.clip("attack", 1.0, attack, False, hit=0.3)
    m.clip("load", 1.2, load, False, hit=0.55, upper="body")
    m.clip("unload", 1.1, unload, False, hit=0.12, upper="body")
    m.clip("s_load", 1.2, s_load, False, hit=0.45)
    m.clip("s_unload", 1.1, s_unload, False, hit=0.16)
    m.clip("set", 1.4, set_, False)
    m.clip("s_idle", 6.0, s_idle, True)
    m.clip("grow", 3.2, grow, False)
    for pre, was in (("", 0), ("s_", 1)):
        m.clip(pre + "death", 2.6, wither(was), False, fades=[0.3, 2.1])
        m.clip(pre + "death2", 2.1, shatter(was), False)
        m.clip(pre + "death3", 2.5, burn(was), False)
