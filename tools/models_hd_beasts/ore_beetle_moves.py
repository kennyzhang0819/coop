"""How the Ore Beetle moves: three legs and three, a shell that rattles, a shovel that goes in, heaves and throws."""
import math

from mathutils import Vector

from beasts_gait import stepping
from model import ease, hang, settle, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def feet(p, spots=None):
        for i in range(3):
            for s, k in (("L", 1), ("R", -1)):
                n = f"{i}.{s}"
                x, y, z = (spots or {}).get(n, (0, 0, 0))
                at = rest["foot" + n] + Vector((x, y, z))
                p.reach("hip" + n, "knee" + n, "foot" + n, at, (0, 0.5 * k, 1))

    def trail(loop):
        def after(poses, seconds):
            hang(poses, seconds, [(f"feel.{s}", rest[f"feel.{s}"] + Vector((0.22, 0.15 * k, 0.12))) for s, k in (("L", 1), ("R", -1))], loop, stiff=420, damp=11, weight=0, limit=35)
        return after

    def cases(p, a, ajar=0.0):
        for s, k in (("L", 1), ("R", -1)):
            p.turn(f"case.{s}", y=a, z=-k * ajar, x=k * ajar * 0.6)

    def nip(p, a):
        for s, k in (("L", 1), ("R", -1)):
            p.turn(f"jaw.{s}", z=k * a)

    def idle(p, t):
        b = wave(t, 3)
        look = ease(t, (0, 0), (0.1, 0), (0.18, 18), (0.36, 18), (0.45, -16), (0.62, -16), (0.70, 0), (1, 0))
        shrug = ease(t, (0.74, 0), (0.79, 1), (0.86, 0.9), (0.92, 0))
        p.move("body", 0, 0, -0.008 + 0.005 * b)
        p.turn("body", x=1.2 * wave(t, 1))
        p.turn("head", z=look, y=4 + 3 * wave(t, 2, 0.2))
        nip(p, 5 + 7 * max(0, wave(t, 4)))
        cases(p, 1.2 * b + 7 * shrug, 6 * shrug + shrug * 2.5 * math.sin(t * 230))
        for s, q in (("L", 0.3), ("R", 0.5)):
            p.turn(f"feel.{s}", y=8 * wave(t, 3, q), z=6 * wave(t, 2, q))
        feet(p)

    STANCE, STRIDE = 0.52, 0.72

    def walk(p, t):
        p.move("body", 0, 0.010 * wave(t, 1), 0.006 + 0.012 * wave(t, 2, 0.1))
        p.turn("body", x=3.5 * wave(t, 1, 0.05), z=3 * wave(t, 1, 0.25), y=1.5 * wave(t, 2, 0.3))
        p.turn("head", z=-4 * wave(t, 1, 0.25), y=2 + 3 * wave(t, 2, 0.35))
        nip(p, 6)
        cases(p, 1.5 + 1.5 * wave(t, 2, 0.45))
        spots = {}
        for i in range(3):
            for s, k in (("L", 1), ("R", -1)):
                ph = (0.0 if (i % 2 == 0) == (s == "L") else 0.5) + 0.03 * i
                f = stepping(t, ph, STRIDE * STANCE, STANCE, 0.085)
                spots[f"{i}.{s}"] = (f["x"] * 0.96, 0.02 * k * (f["z"] > 0), f["z"])
        feet(p, spots)

    def attack(p, t):
        s = t * 0.6
        back = ease(s, (0, 0), (0.12, 1, "out"), (0.20, 0, "in"))
        out = ease(s, (0.11, 0), (0.20, 1, "in"), (0.30, 0.8), (0.55, 0))
        shut = ease(s, (0, 0), (0.12, 1), (0.17, 1), (0.21, -0.35, "in"), (0.4, 0))
        rip = settle(s, 0.20, 1, 8, 10)
        p.move("body", -0.06 * back + 0.14 * out, 0, -0.03 * back + 0.02 * out)
        p.turn("body", y=6 * back - 8 * out)
        p.turn("head", y=-16 * back + 14 * out, x=12 * rip, z=7 * rip)
        nip(p, 34 * shut)
        cases(p, 7 * back)
        feet(p)

    def work(p, t):
        """In low, heave, throw over the shoulder; the shell takes the dust."""
        dig = ease(t, (0, 0), (0.20, -0.6, "out"), (0.42, 1, "in"), (0.52, 1), (0.74, 0), (1, 0))
        up = ease(t, (0.50, 0), (0.70, 1, "out"), (0.80, 0.8), (1, 0))
        shake = settle(t, 0.44, 1, 9, 9)
        neg = max(0, -dig)
        d = max(0, dig)
        p.move("body", 0.075 * dig, 0, -0.028 * d + 0.012 * up)
        p.turn("body", y=7 * d - 7 * up + 4 * neg, x=1.5 * shake)
        p.turn("head", y=20 * d - 32 * up - 9 * neg, z=9 * up * math.sin(math.pi * t), x=3 * shake)
        nip(p, 22 * neg - 6 * d + 12 * up)
        cases(p, 4 * abs(shake) + 6 * up, 2 * up)
        feet(p)

    def curl(p, k, tw=0.0):
        for i in range(3):
            for s, d in (("L", 1), ("R", -1)):
                j = 1 + 0.18 * math.sin(i * 2.3 + d)
                p.turn(f"hip{i}.{s}", x=d * (46 * j + 7 * tw) * k)
                p.turn(f"knee{i}.{s}", x=-d * (74 * j - 12 * tw) * k)

    def born(p, t):
        """Falls out of the egg on his back's edge, rights himself, lifts both cases and airs what lies under them."""
        s = t * 1.5
        over = ease(s, (0, 1), (0.34, -0.10, "in"), (0.50, 0))
        air = ease(s, (0.50, 0), (0.68, 1, "out"), (1.05, 0.85), (1.25, 0))
        buzz = ease(s, (0.66, 0), (0.72, 1), (1.02, 1), (1.10, 0)) * math.sin(s * 120)
        p.turn("body", x=-64 * over, y=-5 * air)
        p.move("body", 0, 0, 0.07 * over - 0.02 * air)
        p.turn("head", y=-14 * air, x=18 * over, z=10 * over)
        nip(p, 22 * over + 14 * air)
        cases(p, 30 * air + 2.5 * buzz, 22 * air + 2 * buzz)
        feet(p, {f"{i}.L": (0, 0.03 * over, 0.10 * max(0, over) * (1 + 0.5 * math.sin(s * 30 + i * 2))) for i in range(3)})

    def death3(p, t):
        """Burnt: he runs on the spot, the ore in him catches, his cases spring open and he sinks between his legs."""
        s = t * 1.7
        mad = ease(s, (0, 0), (0.06, 1), (0.70, 1), (0.95, 0))
        pop = ease(s, (0.62, 0), (0.74, 1, "out"), (1.7, 0.75))
        sink = ease(s, (0.80, 0), (1.25, 1, "in"))
        thud = settle(s, 1.25, 1, 6, 7)
        sw = math.sin(s * 17)
        p.turn("root", z=70 * ease(s, (0, 0), (0.8, 1, "line")))
        p.move("root", 0, 0, 0.02 * abs(math.sin(s * 30)) * mad - 0.125 * sink + 0.006 * thud)
        p.turn("body", x=9 * sw * mad + 5 * sink, y=5 * math.sin(s * 23) * mad)
        p.turn("head", y=-16 * mad * abs(sw) + 15 * sink, z=18 * math.sin(s * 13) * mad)
        nip(p, 24 * mad * abs(math.sin(s * 20)) + 12 * sink)
        cases(p, 6 * mad * abs(sw) + 44 * pop + 3 * thud, 34 * pop)
        for i in range(3):
            for q, d in (("L", 1), ("R", -1)):
                u = math.sin(s * 34 + i * 2.1 + (d > 0) * 3.1) * mad * (1 - sink)
                p.turn(f"hip{i}.{q}", x=d * (10 * u + 24 * sink), z=12 * u)
                p.turn(f"knee{i}.{q}", x=d * (26 * sink + 8 * u))

    def death(p, t):
        """Flips over on its back and draws its legs in."""
        s = t * 1.2
        over = ease(s, (0.05, 0), (0.48, 1, "in"), (0.56, 0.93), (0.66, 1))
        hop = math.sin(math.pi * min(s / 0.48, 1))
        k = ease(s, (0.1, 0), (0.45, 0.35), (0.95, 1))
        tw = settle(s, 0.5, 1, 6, 3.5)
        a = 172 * over
        p.turn("root", x=a, z=22 * over)
        p.move("root", 0, 0.25 * math.sin(math.radians(a)) + 0.10 * over, 0.25 + 0.20 * hop + 0.055 * over - 0.25 * math.cos(math.radians(a)))
        p.turn("root", y=3 * tw)
        p.turn("head", y=-14 * hop + 10 * k)
        nip(p, 26 * hop + 6)
        cases(p, 8 * hop, 5 * hop)
        curl(p, k, tw)

    def death2(p, t):
        """Its load goes up: the wing cases spring open, it drops flat with its legs out."""
        s = t * 1.0
        pop = ease(s, (0, 0), (0.09, 1, "out"), (0.30, 0.72), (0.38, 0.80), (1.0, 0.74))
        hop = math.sin(math.pi * min(s / 0.32, 1))
        flat = ease(s, (0.16, 0), (0.34, 1, "in"))
        thud = settle(s, 0.33, 1, 7, 8)
        p.move("root", 0, 0, 0.10 * hop - 0.115 * flat + 0.008 * thud)
        p.turn("body", y=-9 * hop, x=6 * flat + 2 * thud)
        p.turn("head", y=-18 * hop + 14 * flat + 3 * thud, z=10 * flat)
        nip(p, 30 * pop)
        cases(p, 46 * pop + 4 * thud, 30 * pop)
        for i in range(3):
            for q, d in (("L", 1), ("R", -1)):
                p.turn(f"hip{i}.{q}", x=d * (22 * flat - 20 * hop))
                p.turn(f"knee{i}.{q}", x=d * (30 * flat + 14 * hop))

    m.info["stride"] = STRIDE
    m.clip("idle", 4.0, idle, True, trail(True))
    m.clip("walk", 0.4, walk, True, trail(True))
    m.clip("attack", 0.6, attack, False, trail(False), hit=0.2)
    m.clip("work", 0.8, work, True, trail(True), hit=0.36)
    m.clip("born", 1.5, born, False, trail(False))
    m.clip("death3", 1.7, death3, False, trail(False))
    m.info["look"] = {"head": 0.5}
    m.clip("death", 1.2, death, False, trail(False))
    m.clip("death2", 1.0, death2, False, trail(False))
