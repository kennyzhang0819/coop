"""How the Sporecap moves: the legs are a beetle's and do as they are told, a little late; the cap sways after them like something
under water. Everything it does begins in the stalks."""
import math

from mathutils import Vector

from beasts_gait import turn
from model import ease, hang, settle, tear, wave

STRIDE = 1.15


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def feet(p, spots=None, w=1.0):
        for i in range(3):
            for s, d in (("L", 1), ("R", -1)):
                x, y, z = (spots or {}).get((i, s), (0, 0, 0))
                p.reach(f"hip{i}.{s}", f"knee{i}.{s}", f"foot{i}.{s}", rest[f"foot{i}.{s}"] + Vector((x, y * d, z)), (0.35 * (1 - i), 0.6 * d, 1.2))

    def trail(loop):
        def after(poses, seconds):
            hang(poses, seconds, [("tails", rest["tails"] + Vector((-0.30, 0, -0.10)))], loop, stiff=120, damp=8, weight=0, limit=24)
            for s, d in (("L", 1), ("R", -1)):
                hang(poses, seconds, [(f"horn.{s}", rest[f"horn.{s}"] + Vector((0.19, 0.15 * d, 0.15)))], loop, stiff=220, damp=7, weight=0, limit=30)
                hang(poses, seconds, [(f"buds.{s}", rest[f"buds.{s}"] + Vector((-0.02, 0.05 * d, 0.14)))], loop, stiff=260, damp=8, weight=0, limit=24)
        return after

    def cap(p, squash=0.0, x=0.0, y=0.0):
        """squash > 0: pressed flat and wide; < 0: drawn up tall."""
        p.size("cap", (1 + 0.16 * squash, 1 + 0.16 * squash, 1 - 0.26 * squash))
        p.turn("cap", x=x, y=y)

    def jaws(p, a):
        for s, d in (("L", 1), ("R", -1)):
            p.turn(f"jaw.{s}", z=d * a)

    def idle(p, t):
        """The stalk looks round; the head under it follows a moment later, as if pulled."""
        s = t * 5.0
        look = lambda s: ease(s, (0.3, 0), (0.7, 34), (1.8, 30), (2.3, -36), (3.4, -32), (3.9, 0))
        b = wave(t, 2)
        twitch = ease(s, (4.2, 0), (4.26, 1), (4.34, -0.6), (4.45, 0))
        p.move("body", 0, 0, 0.008 * b - 0.010 * abs(twitch))
        p.turn("body", x=1.0 * wave(t, 1), z=2.5 * twitch)
        p.turn("stalk", z=look(s), y=3 * wave(t, 3))
        p.turn("stalk2", z=0.5 * look(s), y=5 * wave(t, 3, 0.15))
        p.turn("head", z=0.35 * look(max(0, s - 0.35)), x=6 * twitch, y=2 * b)
        cap(p, 0.10 * wave(t, 2, 0.2), 2.2 * wave(t, 1, 0.1), 1.8 * wave(t, 1, 0.35))
        p.turn("belly", y=1.5 * wave(t, 2, 0.3))
        p.size("bud", (1 + 0.05 * wave(t, 3),) * 3)
        jaws(p, 7 * max(0, wave(t, 2, 0.4)) + 12 * abs(twitch))
        feet(p, {(1, "L"): (0.05 * max(0, twitch), 0, 0.05 * max(0, twitch))})

    def walk(p, t):
        """Three and three."""
        st, spots = 0.55, {}
        for i in range(3):
            for s, d in (("L", 0), ("R", 1)):
                u = (t + 0.5 * ((i + d) % 2) + 0.06 * i) % 1.0
                if u < st:
                    spots[(i, s)] = (STRIDE * st * (0.5 - u / st), 0, 0)
                else:
                    k = (u - st) / (1 - st)
                    spots[(i, s)] = (STRIDE * st * (-0.5 + k * k * (3 - 2 * k)), 0.03 * math.sin(math.pi * k), 0.13 * math.sin(math.pi * k))
        b = wave(t, 2)
        p.move("body", 0, 0.012 * wave(t, 1), 0.010 * b - 0.012)
        p.turn("body", y=2, x=2.0 * wave(t, 1), z=2.4 * wave(t, 1, 0.2))
        p.turn("belly", z=-4 * wave(t, 1, 0.1), y=1.5 * b)
        p.turn("head", z=-3 * wave(t, 1, 0.2), y=3 * wave(t, 2, 0.2))
        p.turn("stalk", y=-10 + 4 * wave(t, 2, 0.3), z=4 * wave(t, 1))
        p.turn("stalk2", y=8 * wave(t, 2, 0.45))
        cap(p, 0.10 * wave(t, 2, 0.25), 3.5 * wave(t, 1, 0.25), -5 + 2.5 * wave(t, 2, 0.3))
        feet(p, spots)

    def fungus(p, t):
        """The cap draws up and comes down like a bellows; what it held is already where it points."""
        s = t * 1.1
        up = ease(s, (0, 0), (0.10, 1, "out"), (0.16, 0, "in"))
        down = ease(s, (0.12, 0), (0.17, 1, "in"), (0.55, 0.35), (0.95, 0))
        jar = settle(s, 0.17, 1, 5, 6)
        p.move("body", -0.03 * up + 0.02 * down, 0, 0.05 * up - 0.085 * down - 0.02 * jar)
        p.turn("body", y=-7 * up + 7 * down)
        cap(p, -0.9 * up + 1.25 * down + 0.35 * jar, 0, -10 * up + 9 * down)
        p.turn("head", y=-12 * up + 8 * down)
        p.turn("stalk", y=-24 * up + 26 * down + 8 * jar)
        p.turn("stalk2", y=-20 * up + 20 * down)
        jaws(p, 26 * down)
        feet(p, {(i, q): (0, 0.03 * down, 0) for i in range(3) for q in "LR"})

    def dominate(p, t):
        """It holds still; only the stalks are at work, stretched toward the other, and light beats in them."""
        b = wave(t, 2)
        fast = wave(t, 8)
        p.move("body", 0.03, 0, -0.035 + 0.006 * b)
        p.turn("body", y=5 + 0.8 * b)
        p.turn("head", y=-13 + 1.5 * fast, x=3 * wave(t, 1))
        p.turn("stalk", y=12 + 3 * b, z=5 * wave(t, 1, 0.1))
        p.turn("stalk2", y=-18 + 6 * b, z=8 * wave(t, 2, 0.2))
        p.size("stalk2", (1.22 + 0.05 * fast,) * 3)
        for s, d in (("L", 1), ("R", -1)):
            p.turn(f"horn.{s}", z=-d * (22 + 5 * b), y=10)
        cap(p, 0.22 + 0.20 * wave(t, 4), 2 * wave(t, 1, 0.3), 9 + 2 * b)
        p.turn("belly", y=-7 + 1.2 * fast)
        jaws(p, 20 + 4 * fast)
        feet(p, {(0, "L"): (0.05, 0.03, 0), (0, "R"): (0.05, 0.03, 0), (2, "L"): (-0.04, 0.03, 0), (2, "R"): (-0.04, 0.03, 0)})

    def sprout(p, t):
        """It bucks, and the oldest of the young ones is off; the next pushes up in its place."""
        s = t * 1.3
        kick = ease(s, (0, 0), (0.09, -0.5, "out"), (0.17, 1, "in"), (0.28, 0.8), (0.55, 0))
        jar = settle(s, 0.5, 1, 4, 7)
        grow = ease(s, (0, 1), (0.10, 1.45, "out"), (0.16, 1.5), (0.18, 0.03, "line"), (0.50, 0.03), (1.15, 1, "out"))
        p.turn("body", y=13 * kick)
        p.move("body", 0.02 * kick, 0, 0.05 * max(kick, 0) - 0.03 * jar)
        p.turn("belly", y=16 * kick)
        p.size("bud", (grow,) * 3)
        p.turn("head", y=-16 * kick)
        p.turn("stalk", y=14 * kick)
        cap(p, 0.4 * jar - 0.2 * max(kick, 0), 0, 9 * kick)
        feet(p)

    def born(p, t):
        """First the cap comes up out of the ground-dark, then it finds that there are legs."""
        s = t * 2.0
        pop = ease(s, (0.10, 0), (0.55, 1, "out"))
        rise = ease(s, (0.75, 0), (1.05, 0.45), (1.15, 0.40), (1.50, 1))
        jolt = settle(s, 0.75, 1, 6, 6)
        k = 0.35 + 0.65 * pop
        p.size("cap", (k * (1 + 0.1 * jolt), k * (1 + 0.1 * jolt), k))
        p.turn("cap", y=16 * (1 - rise), x=7 * jolt)
        p.size("bud", (ease(s, (1.3, 0.05), (1.8, 1, "out")),) * 3)
        p.move("body", 0, 0, -0.20 * (1 - rise))
        p.turn("body", x=7 * jolt * (1 - rise), y=-6 * (1 - rise))
        p.turn("head", y=28 * (1 - rise), z=12 * ease(s, (1.5, 0), (1.62, 1), (1.75, -1), (1.9, 0)))
        p.turn("stalk", y=46 * (1 - ease(s, (0.5, 0), (0.95, 1, "out"))))
        p.turn("stalk2", y=40 * (1 - ease(s, (0.6, 0), (1.05, 1, "out"))))
        feet(p, {(i, q): (0.10 * (i - 1) * (1 - rise), -0.05 * (1 - rise), 0) for i in range(3) for q in "LR"})

    def curl(p, k, tw=0.0, s=0.0):
        """Legs of a dead beetle fold over its breast."""
        for i in range(3):
            for q, d in (("L", 1), ("R", -1)):
                u = math.sin(s * 15 + i * 2.1 + d) * tw
                p.turn(f"hip{i}.{q}", x=d * (38 * k + 9 * u), z=d * (i - 1) * 10 * k)
                p.turn(f"knee{i}.{q}", x=-d * (72 * k + 14 * u))

    def death(p, t):
        """The light goes out of the stalks, and the beetle does what it ought to have done long ago."""
        s = t * 1.9
        wilt = ease(s, (0, 0), (0.50, 1, "in"))
        k = ease(s, (0.35, 0), (0.72, 1, "in"))
        jar = settle(s, 0.72, 1, 5, 6)
        late = ease(s, (0.8, 0), (1.6, 1))
        p.move("body", -0.03 * k, 0, 0.02 * wilt * (1 - k) - 0.185 * k + 0.02 * abs(jar))
        p.turn("body", x=6 * k + 3 * jar, y=3 * k)
        p.turn("head", y=17 * k, z=10 * k)
        p.turn("stalk", y=58 * wilt + 10 * k)
        p.turn("stalk2", y=54 * wilt)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"horn.{q}", y=40 * wilt)
        cap(p, 0.9 * k + 0.25 * late + 0.3 * jar, 9 * k + 4 * late, -6 * k)
        for i in range(3):
            for q, d in (("L", 1), ("R", -1)):
                p.turn(f"hip{i}.{q}", x=d * (-16 * k + 5 * math.sin(s * 16 + i) * ease(s, (0.5, 0), (0.7, 1), (1.3, 0))), z=d * (1 - i) * 8 * k)
                p.turn(f"knee{i}.{q}", x=d * 44 * k)
        p.size("bud", (1 - 0.25 * late,) * 3)

    torn = {}

    def death2(p, t):
        """The hat comes off and bowls away; under it there was only ever a beetle, and that lies on its back."""
        s = t * 1.9
        over = ease(s, (0, 0), (0.46, 1, "line"), (1.9, 1))
        up = math.sin(math.pi * min(s / 0.46, 1))
        jar = settle(s, 0.46, 1, 5, 7)
        a = 180 * over
        p.turn("root", x=a + 5 * jar, z=22 * over)
        r = math.radians(a)
        p.move("root", -0.20 * over, -0.30 * math.sin(r), 0.245 - 0.245 * math.cos(r) + 0.45 * up - 0.03 * over + 0.02 * abs(jar))
        p.turn("head", y=-12 * over)
        p.turn("stalk", y=-40 * over)
        p.turn("stalk2", y=-35 * over)
        curl(p, over * 0.8, ease(s, (0.45, 0), (0.6, 1), (1.4, 0)), s)
        tear(p, s, torn, [("cap", (-1.5, 2.3, 3.4), (210, -160, 120), 0.44, turn(x=104, y=0, z=40)), ("bud", (-2.0, -0.9, 3.0), (-300, 200, 90), 0.07, turn(x=80, z=30))])

    def death3(p, t):
        """Burnt: the cap shrivels from its rim, and it runs in a ring with its hat on fire."""
        s = t * 2.1
        mad = ease(s, (0, 0), (0.10, 1), (1.00, 1), (1.25, 0))
        k = ease(s, (1.00, 0), (1.30, 1, "in"))
        dry = ease(s, (0.25, 0), (1.9, 1))
        p.turn("root", z=250 * ease(s, (0.05, 0), (1.2, 1)))
        spots = {}
        for i in range(3):
            for j, q in enumerate("LR"):
                u = s * 5.5 + 0.5 * ((i + j) % 2)
                spots[(i, q)] = (0.12 * math.sin(2 * math.pi * u) * mad, 0.10 * k, 0.09 * max(0, math.cos(2 * math.pi * u)) * mad)
        p.move("body", 0, 0, 0.02 * abs(math.sin(s * 20)) * mad - 0.190 * k)
        p.turn("body", x=6 * math.sin(s * 17) * mad - 7 * k, y=-5 * mad)
        n = 1 - 0.42 * dry
        p.size("cap", (n, n * (1 + 0.05 * math.sin(s * 23) * mad), 1 - 0.50 * dry))
        p.turn("cap", x=12 * math.sin(s * 15) * mad - 14 * k, y=10 * math.sin(s * 11) * mad)
        p.turn("head", y=-14 * mad + 16 * k, z=14 * math.sin(s * 19) * mad)
        p.turn("stalk", y=-20 * mad + 75 * k, z=34 * math.sin(s * 14) * mad)
        p.turn("stalk2", y=65 * dry, z=30 * math.sin(s * 14 - 1) * mad)
        p.size("bud", (1 - 0.6 * dry,) * 3)
        jaws(p, 26 * mad)
        feet(p, spots)

    m.info["stride"] = STRIDE
    m.info["look"] = {"head": 0.5}
    m.clip("idle", 5.0, idle, True, after=trail(True))
    m.clip("walk", STRIDE / 3.15, walk, True, after=trail(True))
    m.clip("fungus", 1.1, fungus, False, hit=0.17, after=trail(False))
    m.clip("dominate", 2.4, dominate, True, after=trail(True))
    m.clip("sprout", 1.3, sprout, False, hit=0.17, after=trail(False))
    m.clip("born", 2.0, born, False, after=trail(False))
    m.clip("death", 1.9, death, False)
    m.clip("death2", 1.9, death2, False)
    m.clip("death3", 2.1, death3, False)
