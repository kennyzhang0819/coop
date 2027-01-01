"""How the Pollen Mother moves: she drifts like something without weight, and dozes. To fight she wakes, leans out of her hair and
blows; eight seeds after one another come loose, sail off and grow again. She is soft in everything but that."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, wave
from plants_moves import reach

SIDES = ((1, "L"), (-1, "R"))


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    way = {k: Vector(v) for k, v in m.ways.items()}
    LOCKS = [b for b in way if b.startswith("lock")]
    SEEDS = [b for b in way if b.startswith("seed")]
    G = [int(b[5:]) for b in m.bones if b.startswith("gownb")]
    hinge = {k: Vector(v).normalized() for k, v in m.hinges.items()}
    low = rest["body"].z

    def trail(loop, wind=(0, 0, 0), heavy=2.0, limp=1.0):
        def after(poses, seconds):
            hang(poses, seconds, [(f"gown{k}", rest[f"gownb{k}"]) for k in G], loop, stiff=70 / limp, damp=6, weight=heavy * 0.5, wind=wind, limit=40)
            hang(poses, seconds, [(f"gownb{k}", rest[f"gownb{k}"] * 2 - rest[f"gown{k}"]) for k in G], loop, stiff=34 / limp, damp=4, weight=heavy, wind=wind, limit=50)
            hang(poses, seconds, [("stem", rest["stemb"]), ("stemb", rest["stemb"] + Vector((-0.1, 0, -0.5)))], loop, stiff=30, damp=3.6, weight=heavy, wind=wind, limit=60)
            hang(poses, seconds, [(f"bow{i}", rest[f"bow{i}"] + Vector((0, 0.3 * q, 0.15))) for i, q in ((0, 1), (1, -1))], loop, stiff=260, damp=7, weight=0, limit=24)
        return after

    def hair(p, puff=0.0, sway=(0, 0, 0), ripple=lambda k: 0.0):
        """puff: how much further out the locks stand; sway: degrees the whole lags about x and y."""
        for k, n in enumerate(LOCKS + SEEDS):
            f = puff + ripple(k)
            d = way[n] * f
            p.move(n, d.x, d.y, d.z)
            p.turn(n, x=sway[0], y=sway[1], z=sway[2])

    def lids(p, shut):
        """0: eyes wide open, 1: asleep."""
        for _, s in SIDES:
            p.turn(f"lid.{s}", y=-48 + 108 * shut)

    def hands(p, at=None, curl=None):
        R, P = p.world("body")
        for q, s in SIDES:
            d = Vector((at or {}).get(s, (0, 0, 0)))
            t = P + R @ (rest[f"hand.{s}"] + Vector((d.x, d.y * q, d.z)) - rest["body"])
            reach(p, f"arm.{s}", f"fore.{s}", f"hand.{s}", t, R @ Vector((-0.5, 0.9 * q, -0.4)))
            c = (curl or {}).get(s, (0, 0, 0))
            p.turn(f"hand.{s}", x=c[0] * q, y=c[1], z=c[2] * q)

    def fly(p, n, k, far=3.4):
        """A seed on its way: k from 0 (on her) to 1 (gone); then it is small on its old place."""
        d = way[n]
        g = k ** 1.5
        to = d * (0.5 * k) + Vector((far * g, 0.22 * math.sin(k * 7 + d.y * 9) + d.y * 0.5 * k, 0.25 * math.sin(k * 5) - 0.75 * g))
        p.move(n, to.x, to.y, to.z)
        p.turn(n, x=40 * math.sin(k * 9 + d.y * 5), y=70 * k, z=50 * math.sin(k * 6))
        p.size(n, max(0.001, 1 - ease(k, (0.72, 0), (1, 1))))

    def idle(p, t):
        """She nods off; her head sinks; a seed comes loose, and she catches it and puts it back."""
        b = wave(t, 2)
        nod = ease(t, (0.05, 0), (0.30, 1), (0.335, 0.72), (0.40, 1), (0.47, 1), (0.50, -0.25, "out"), (0.58, 0))
        get = ease(t, (0.50, 0), (0.60, 1), (0.74, 1), (0.86, 0))
        p.move("body", 0.03 * wave(t, 1, 0.2), 0.04 * wave(t, 1), 0.07 * wave(t, 2, 0.1))
        p.turn("body", x=2 * wave(t, 1, 0.15), y=2 * wave(t, 2, 0.3), z=4 * wave(t, 1, 0.4))
        p.turn("head", y=2 * b + 11 * nod - 5 * get, x=5 * max(nod, 0) + 4 * get, z=8 * get)
        p.turn("face", y=4 * nod)
        lids(p, 0.50 + 0.50 * max(nod, 0) - 0.40 * ease(t, (0.48, 0), (0.50, 1), (0.74, 1), (0.86, 0)))
        for _, s in SIDES:
            p.move(f"brow.{s}", 0, 0, 0.022 * ease(t, (0.48, 0), (0.50, 1), (0.70, 1), (0.84, 0)))
        p.size("mouth", 0.25 + 0.75 * ease(t, (0.48, 0), (0.50, 1), (0.60, 0.4), (0.80, 0)) + 0.3 * max(nod, 0) * max(wave(t, 8), 0))
        hair(p, 0.02 * b, (2.5 * wave(t, 1, -0.1), 3 * wave(t, 2, 0.05) - 5 * settle(t * 7, 3.5, 1, 1.6, 2.5), 0), lambda k: 0.022 * wave(t, 2, k * 0.13))
        # the seed that got away
        off = ease(t, (0.42, 0), (0.60, 1), (0.74, 1), (0.86, 0))
        d = way["seed0"]
        p.move("seed0", 0.62 * off, 0.10 * off + d.y * 0.1, -0.22 * off + 0.10 * math.sin(math.pi * off))
        p.turn("seed0", x=30 * math.sin(off * 5), y=46 * off)
        hands(p, {"L": (0.22 * get, 0.06 * get, 0.60 * get + 0.03 * b), "R": (0.02 * b, 0, 0.03 * b)}, {"L": (0, -50 * get, 0), "R": (0, 8 * b, 0)})

    def walk(p, t):
        w = 2 * math.pi
        p.move("body", 0, 0.05 * math.sin(w * t), 0.07 * math.sin(w * (t + 0.2)))
        p.turn("body", y=11 + 2 * math.sin(w * (t + 0.1)), x=3 * math.sin(w * (t + 0.05)))
        p.turn("head", y=-6 + 2.5 * math.sin(w * (t - 0.05)), x=-2 * math.sin(w * t))
        lids(p, 0.36)
        p.size("mouth", 0.25)
        hair(p, 0, (2 * math.sin(w * (t - 0.1)), -7 + 2.5 * math.sin(w * (t - 0.12)), 0), lambda k: 0.03 * math.sin(w * (t + k * 0.17)))
        hands(p, {"L": (-0.16 + 0.05 * math.sin(w * t), 0.16, -0.05 + 0.05 * math.cos(w * t)), "R": (-0.16 - 0.05 * math.sin(w * t), 0.16, -0.05 - 0.05 * math.cos(w * t))}, {k: (0, 24, 0) for k in "LR"})

    def attack(p, t):
        """A long breath out, over and over; a seed leaves every quarter of a second."""
        w = 2 * math.pi
        puffs = 0.5 + 0.5 * math.sin(w * 4 * t)
        p.move("body", 0.10 + 0.03 * puffs, 0.03 * math.sin(w * t), 0.05 * math.sin(w * (t + 0.1)))
        p.turn("body", y=7 + 2 * puffs, z=5 * math.sin(w * t))
        p.turn("head", y=5 + 3 * puffs, z=7 * math.sin(w * (t - 0.05)))
        p.turn("face", y=-3)
        lids(p, 0.10)
        for _, s in SIDES:
            p.move(f"brow.{s}", 0.01, 0, -0.018)
            p.turn(f"brow.{s}", y=14)
        p.size("mouth", 1.35 + 0.35 * puffs)
        hair(p, 0.02, (0, 5 * puffs + 2, 0), lambda k: 0.05 * max(0, math.sin(w * (4 * t - k * 0.31))))
        for i, n in enumerate(SEEDS):
            k = ((t - ((i * 5) % 8) / 8) % 1.0)
            if k < 0.55:
                fly(p, n, k / 0.55)
            else:
                p.move(n, 0, 0, 0)
                p.turn(n)
                p.size(n, max(0.001, ease(k, (0.58, 0), (0.86, 1.12), (0.95, 1))))
        # one hand at her lips, the other shows them the way
        hands(p, {"L": (0.10, -0.36, 0.34 + 0.02 * puffs), "R": (0.20, 0.10 + 0.05 * math.sin(w * t), 0.34 + 0.05 * math.sin(w * (2 * t)))}, {"L": (40, -40, -20), "R": (0, -12 + 10 * puffs, 0)})

    def grow(p, t):
        """A green bud as large as she; the bracts turn back one after the other, and the clock stands up seed by seed."""
        p.move("body", 0, 0, 0.05 * wave(t, 2) - 0.30 * (1 - ease(t, (0.1, 0), (0.7, 1))))
        p.turn("body", z=-120 * (1 - ease(t, (0, 0), (0.85, 1))), x=2.5 * math.sin(t * 40) * ease(t, (0.08, 0), (0.14, 1), (0.24, 0)))
        for k in G:
            a = ease(t, (0.26 + 0.03 * k, 1), (0.52 + 0.03 * k, -0.10), (0.62 + 0.03 * k, 0))
            p.r[f"gown{k}"] = Matrix.Rotation(math.radians(-118 * a), 3, hinge[f"gown{k}"])
            p.r[f"gownb{k}"] = Matrix.Rotation(math.radians(-34 * a), 3, hinge[f"gown{k}"])
        for i, n in enumerate(LOCKS + SEEDS):
            z = 0.5 - 0.5 * way[n].z
            s = ease(t, (0.40 + 0.22 * z, 0.12), (0.60 + 0.22 * z, 1.10), (0.70 + 0.22 * z, 1))
            p.size(n, s)
        h = ease(t, (0.20, 0.62), (0.55, 1))
        p.size("ribbon", 0.42 + 0.58 * ease(t, (0.44, 0), (0.80, 1.03), (0.86, 1)))
        p.size("head", h)
        for i in (0, 1):
            p.size(f"bow{i}", max(0.02, ease(t, (0.74, 0), (0.86, 1.2), (0.93, 1))))
        p.size("face", 0.55 + 0.45 * ease(t, (0.40, 0), (0.62, 1)))
        lids(p, 1 - 0.95 * ease(t, (0.76, 0), (0.80, 1), (0.84, 0.3), (0.88, 1), (0.98, 0.55)))
        p.size("mouth", 0.25 + 1.2 * ease(t, (0.66, 0), (0.71, 1), (0.77, 0)))
        k = ease(t, (0.50, 0), (0.72, 1))
        for _, s in SIDES:
            p.size(f"arm.{s}", max(0.05, k))
        st = ease(t, (0.66, 0), (0.76, 1), (0.84, 1), (0.95, 0))
        hands(p, {s: (-0.25 * (1 - k) - 0.1 * st, 0.30 * st - 0.2 * (1 - k), 0.55 * st) for s in "LR"}, {s: (0, -30 * st, 0) for s in "LR"})
        p.size("stem", max(0.1, ease(t, (0.30, 0.2), (0.7, 1))))

    DOWN = 1.35

    def fall(p, s, z=0.46):
        k = ease(s, (0.10, 0), (DOWN, 1, "in"))
        p.move("body", 0, 0, -(low - z) * k)
        return k

    def spread(p, k, up=58):
        for g in G:
            p.r[f"gown{g}"] = Matrix.Rotation(math.radians(-up * k), 3, hinge[f"gown{g}"])
            p.r[f"gownb{g}"] = Matrix.Rotation(math.radians(up * 0.55 * k), 3, hinge[f"gown{g}"])

    def wither(p, t):
        """The wind takes her hair, lock by lock; she looks after it, closes her eyes and sits down in her gown."""
        s = t * 3.0
        k = fall(p, s)
        land = ease(s, (DOWN - 0.10, 0), (DOWN + 0.20, 1))
        p.turn("body", y=-8 * ease(s, (0, 0), (0.4, 1), (1.2, 0)), z=-24 * ease(s, (0, 0), (1.6, 1)), x=5 * k)
        bow = ease(s, (1.2, 0), (2.2, 1))
        p.turn("head", y=-16 * ease(s, (0, 0), (0.5, 1), (1.2, 0)) + 30 * bow, x=8 * bow)
        lids(p, 0.25 + 0.75 * ease(s, (0.9, 0), (1.8, 1)))
        p.size("mouth", 0.25 + 0.8 * ease(s, (0, 0), (0.2, 1), (1.0, 0)))
        for i, n in enumerate(LOCKS + SEEDS):
            at = 0.10 + 0.085 * ((i * 7) % 18)
            f = max(0.0, min((s - at) / 1.35, 1))
            d = way[n]
            p.move(n, d.x * 0.5 * f - 2.2 * f * f, d.y * 0.6 * f + 0.25 * math.sin(f * 7 + i), d.z * 0.5 * f + 1.3 * f * f)
            p.turn(n, x=60 * f * math.sin(i), y=-50 * f, z=40 * f * math.cos(i * 2))
            p.size(n, max(0.001, 1 - ease(f, (0.45, 0), (1, 1))))
        p.size("ribbon", 1 - 0.50 * ease(s, (0.3, 0), (1.7, 1)))      # it slides down on her bald head
        spread(p, k)
        hands(p, {"L": (0.05 - 0.30 * land, 0.10, 0.50 * ease(s, (0, 0), (0.5, 1), (1.3, 0)) - 0.10 * land), "R": (-0.30 * land, 0.10, 0.30 * ease(s, (0.1, 0), (0.6, 1), (1.2, 0)) - 0.10 * land)}, {q: (0, 20 * land, 0) for q in "LR"})
        p.turn("stem", y=-80 * k)

    def shatter(p, t):
        """One gust, and the whole clock is in the air."""
        s = t * 2.3
        boom = ease(s, (0, 0), (0.06, 1, "out"))
        k = fall(p, s, 0.40)
        jolt = settle(s, DOWN, 1, 4, 6)
        p.turn("body", y=-26 * boom * (1 - k), x=34 * k + 3 * jolt, z=60 * ease(s, (0, 0), (DOWN, 1)))
        p.turn("head", y=-20 * boom * (1 - k) + 22 * k, x=14 * k)
        lids(p, 0.05 + 0.95 * ease(s, (0.7, 0), (DOWN + 0.2, 1)))
        p.size("mouth", 1.6 * boom * (1 - k) + 0.25)
        for i, n in enumerate(LOCKS + SEEDS):
            d = way[n]
            f = ease(s, (0.02, 0), (1.0, 1, "out"))
            far = 1.7 + 0.9 * abs(math.sin(i * 2.7))
            z = d.z * far * 0.8 * f + 0.5 * f - 1.9 * max(0, s - 0.5) ** 2 * 0.5
            p.move(n, d.x * far * f, d.y * far * f, z)
            p.turn(n, x=150 * f * math.sin(i * 1.3), y=150 * f * math.cos(i * 1.7), z=90 * f)
            p.size(n, max(0.001, 1.15 - 1.15 * ease(s, (0.55 + 0.04 * (i % 6), 0), (1.7 + 0.05 * (i % 7), 1))))
        p.size("ribbon", 1 - 0.50 * ease(s, (0.05, 0), (0.6, 1)))
        spread(p, max(0.5 * boom, k), 66)
        hands(p, {q: (-0.35 * boom, 0.35 * boom, 0.45 * boom * (1 - k) - 0.12 * k) for q in "LR"})
        p.turn("stem", y=-80 * k)

    def burn(p, t):
        """Down burns in one breath: a flash, and she is bald; then the gown."""
        s = t * 2.7
        k = fall(p, s, 0.38)
        fire = ease(s, (0, 0), (0.1, 1), (1.2, 0.9), (1.5, 0))
        late = ease(s, (0.5, 0), (2.3, 1))
        jolt = settle(s, DOWN, 1, 4, 7)
        p.turn("body", z=240 * ease(s, (0, 0), (DOWN, 1)), x=9 * math.sin(s * 11) * fire + 3 * jolt, y=8 * math.cos(s * 11) * fire + 10 * k)
        p.turn("head", y=-18 * fire * (1 - k) + 26 * k, x=12 * k)
        lids(p, 0.0 + ease(s, (0.9, 0), (1.6, 1)))
        p.size("mouth", 0.25 + 1.3 * fire)
        for i, n in enumerate(LOCKS + SEEDS):
            at = 0.05 + 0.25 * (0.5 - 0.5 * way[n].x)
            f = ease(s, (at, 0), (at + 0.55, 1))
            d = way[n] * (0.22 * math.sin(math.pi * f) - 0.35 * f)
            p.move(n, d.x, d.y, d.z + 0.25 * f * (1 - f) * 4)
            p.size(n, max(0.001, 1 - f))
        p.size("ribbon", max(0.01, 1 - 0.5 * ease(s, (0.05, 0), (0.6, 1)) - 0.5 * late))
        spread(p, k, 40)
        for g in G:
            p.size(f"gown{g}", 1 - 0.42 * late)
        hands(p, {q: (-0.15 * fire, 0.10 * fire, (0.75 + 0.1 * math.sin(s * 20)) * fire - 0.12 * k) for q in "LR"}, {q: (0, -40 * fire, 0) for q in "LR"})
        p.turn("stem", y=-80 * k)

    m.info["air"] = True
    m.info["down"] = DOWN
    m.info["look"] = {"head": 0.55}
    m.clip("idle", 8.0, idle, True, trail(True))
    m.clip("walk", 2.4, walk, True, trail(True, (-5, 0, 0)))
    m.clip("attack", 2.14, attack, True, trail(True, (-3, 0, 0)), hit=0.0)
    m.clip("grow", 4.0, grow, False)
    m.clip("death", 3.0, wither, False, None, fades=[0.8, 2.7])
    m.clip("death2", 2.3, shatter, False)
    m.clip("death3", 2.7, burn, False)
