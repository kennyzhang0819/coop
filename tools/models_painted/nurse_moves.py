"""How the Nurse Bee moves: like somebody with a full pail. The globe swings after every step, and a little late; the feelers do the talking."""
import math

from mathutils import Vector

from beasts_gait import stepping, turn
from model import ease, hang, settle, tear, wave

STANCE, STRIDE = 0.60, 0.95


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def feet(p, spots=None):
        for i in range(3):
            for s, k in (("L", 1), ("R", -1)):
                n = f"{i}.{s}"
                x, y, z = (spots or {}).get(n, (0, 0, 0))
                at = rest["foot" + n] + Vector((x, y, z))
                p.reach("hip" + n, "knee" + n, "foot" + n, at, (0.25 * (1 - i), 0.55 * k, 1))

    def trail(loop):
        def after(poses, seconds):
            for s, k in (("L", 1), ("R", -1)):
                hang(poses, seconds, [(f"feel.{s}", rest[f"feel2.{s}"]), (f"feel2.{s}", rest[f"feel2.{s}"] + Vector((0.21, 0.10 * k, -0.13)))], loop, stiff=300, damp=11, weight=0, limit=34)
        return after

    def larder(p, side=0.0, up=0.0, full=0.0, along=0.0):
        """The globe as a skin full of something heavy: what it loses in one way it gains in another."""
        p.turn("belly", y=up, z=side)
        p.size("larder", (1 + 0.05 * along - 0.03 * full, 1 + 0.06 * full - 0.025 * along, 1 + 0.06 * full - 0.025 * along))

    def jaws(p, a):
        for s, k in (("L", 1), ("R", -1)):
            p.turn(f"jaw.{s}", z=k * a)

    def feel(p, t, n=2, k=1.0, y=0.0):
        for s, q in (("L", 0.3), ("R", 0.52)):
            p.turn(f"feel.{s}", y=y + 9 * k * wave(t, n, q), z=8 * k * wave(t, n, q + 0.2))

    def fan(p, a, open_=0.0):
        for s, k in (("L", 1), ("R", -1)):
            p.turn(f"wing.{s}", z=-k * 46 * open_, x=k * (10 * open_ + 30 * a * open_))
            p.turn(f"wing2.{s}", x=k * 16 * a * open_)
            p.turn(f"hind.{s}", z=-k * 40 * open_, x=-k * 26 * a * open_)

    def idle(p, t):
        """Breathes, looks left and right, and now and then fans her larder cool."""
        s = t * 5.6
        b = wave(t, 2)
        look = ease(s, (0, 0), (0.5, 0), (0.9, 20), (1.9, 20), (2.3, -15), (2.9, -15), (3.3, 0), (5.6, 0))
        air = ease(s, (3.5, 0), (3.8, 1), (4.8, 1), (5.1, 0))
        p.move("body", 0, 0.012 * wave(t, 1, 0.1), 0.010 * b - 0.01 * air)
        p.turn("body", x=1.2 * wave(t, 1), y=1.0 * b)
        p.turn("head", z=look, y=3 * wave(t, 2, 0.2) + 7 * air, x=look * 0.25)
        larder(p, -2.5 * wave(t, 1, 0.15), 1.5 * wave(t, 2, 0.3) + 3 * air, 0.7 * wave(t, 2, 0.1))
        p.size("crop", 1 + 0.05 * wave(t, 2, 0.35))
        jaws(p, 3 + 5 * max(0, wave(t, 4)))
        feel(p, t, 3)
        fan(p, math.sin(s * 2 * math.pi * 12.0), 0.08 + 0.92 * air)
        feet(p)

    def walk(p, t):
        p.move("body", 0, 0.022 * wave(t, 1), 0.016 * wave(t, 2, 0.1))
        p.turn("body", x=3 * wave(t, 1, 0.05), z=3 * wave(t, 1, 0.25), y=1.5 * wave(t, 2, 0.3))
        p.turn("head", z=-4 * wave(t, 1, 0.25), y=2 + 3.5 * wave(t, 2, 0.35))
        larder(p, -8 * wave(t, 1, 0.02), 2.4 * wave(t, 2, -0.10), 0.7 * wave(t, 2, -0.2), 0.5 * wave(t, 2, 0.1))
        p.size("crop", 1 + 0.06 * wave(t, 2, 0.1))
        jaws(p, 4)
        feel(p, t, 2, 0.8)
        fan(p, 0, 0.05)
        spots = {}
        for i in range(3):
            for s, k in (("L", 1), ("R", -1)):
                ph = (0.0 if (i % 2 == 0) == (s == "L") else 0.5) + 0.04 * (2 - i)
                f = stepping(t, ph, STRIDE * STANCE, STANCE, 0.13)
                spots[f"{i}.{s}"] = (f["x"] * 0.98, 0.03 * k * (f["z"] > 0), f["z"])
        feet(p, spots)

    def attack(p, t):
        """Two barbs, one after the other, each with a nod and a squeeze."""
        s = t * 0.7
        wind = ease(s, (0, 0), (0.11, 1, "out"), (0.16, 0, "in"))
        one = ease(s, (0.10, 0), (0.16, 1, "in"), (0.26, 0.15), (0.33, 0.85, "in"), (0.44, 0.4), (0.68, 0))
        p.move("body", -0.05 * wind + 0.06 * one, 0, -0.02 * wind)
        p.turn("body", y=-4 * wind + 4 * one)
        p.turn("head", y=-20 * wind + 15 * one)
        larder(p, 0, -3 * one, 0.6 * wind - 1.0 * one, 0.8 * one)
        g = 1 + 0.16 * wind - 0.14 * one
        p.size("crop", g)
        jaws(p, 30 * wind + 8 * one)
        feel(p, t, 1, 0.0, -18 * wind)
        fan(p, math.sin(s * 120), 0.35 * wind)
        feet(p)

    def attack_air(p, t):
        """At flyers she sits back on her larder and spits over her own brow."""
        s = t * 0.7
        sit = ease(s, (0, 0), (0.14, 1, "out"), (0.42, 1), (0.69, 0))
        one = ease(s, (0.11, 0), (0.16, 1, "in"), (0.34, 0.3), (0.6, 0))
        p.move("body", -0.10 * sit - 0.04 * one, 0, 0.05 * sit)
        p.turn("body", y=-17 * sit - 4 * one)
        p.turn("head", y=-26 * sit + 9 * one)
        larder(p, 0, 15 * sit, 0.9 * sit - 1.2 * one)
        p.size("crop", 1 + 0.18 * sit - 0.25 * one)
        jaws(p, 30 * sit)
        fan(p, math.sin(s * 120), 0.6 * sit)
        feet(p, {"0.L": (-0.06 * sit, 0, 0.20 * sit), "0.R": (-0.03 * sit, 0, 0.13 * sit)})

    def transfuse(p, t):
        """She bows at once and gives the drop away whole; then the globe pumps until a new one hangs there."""
        s = t * 1.3
        gift = ease(s, (0, 0), (0.10, 1, "out"), (0.42, 0.9), (0.62, 0))
        pump = ease(s, (0.50, 0), (0.64, 1), (1.05, 1), (1.25, 0))
        beat = pump * math.sin(s * 30)
        p.move("body", 0.13 * gift - 0.05 * pump, 0, -0.06 * gift + 0.02 * pump)
        p.turn("body", y=9 * gift - 5 * pump)
        p.turn("head", y=14 * gift - 12 * pump)
        larder(p, 0, 5 * pump - 3 * gift, 1.2 * beat - 0.5 * pump, 0.7 * pump)
        g = ease(s, (0, 1), (0.08, 1.75, "out"), (0.45, 0.35), (0.60, 0.35), (1.05, 1.25), (1.25, 1))
        p.size("crop", g)
        jaws(p, 36 * gift + 10 * pump)
        feel(p, t, 1, 0.3, 30 * gift - 12 * pump)
        fan(p, math.sin(s * 110), 0.9 * max(gift, 0.5 * pump))
        feet(p)

    def tumor(p, t):
        """Kneels, lays a bulb of moss on the ground before her, and pats it firm."""
        s = t * 1.8
        kneel = ease(s, (0, 0), (0.35, 1), (1.30, 1), (1.75, 0))
        gulp = ease(s, (0.25, 0), (0.50, 1), (0.66, 0, "in"))
        put = ease(s, (0.50, 0), (0.66, 1, "in"), (0.90, 0.4), (1.3, 0))
        pat = [ease(s, (a, 0), (a + 0.10, 1, "out"), (a + 0.18, 0, "in")) for a in (0.90, 1.10)]
        p.move("body", 0.02 * kneel, 0, -0.15 * kneel)
        p.turn("body", y=13 * kneel + 5 * put)
        p.turn("head", y=14 * kneel - 14 * gulp + 20 * put, z=8 * (pat[0] - pat[1]))
        larder(p, 0, 5 * kneel, -1.0 * gulp + 0.5 * math.sin(s * 24) * gulp)
        g = 1 + 0.7 * gulp - 0.45 * put
        p.size("crop", g)
        jaws(p, 34 * max(gulp, put))
        feel(p, t, 2, 0.6, 20 * put)
        fan(p, 0, 0.2 * kneel)
        feet(p, {"0.L": (0.10 * pat[0], -0.30 * max(0, kneel - 0.0) * (pat[0] > 0), 0.28 * pat[0]), "0.R": (0.10 * pat[1], 0.30 * kneel * (pat[1] > 0), 0.28 * pat[1])})

    def born(p, t):
        """Comes out hungry and small behind; then the globe fills."""
        s = t * 2.0
        up = ease(s, (0.10, 0), (0.75, 1))
        fill = ease(s, (0.55, 0), (1.05, 0.75), (1.20, 0.68), (1.60, 1.06), (1.85, 1))
        stretch = ease(s, (1.15, 0), (1.40, 1), (1.95, 0))
        p.move("body", 0, 0, -0.34 * (1 - up) + 0.03 * stretch)
        p.turn("body", y=7 * (1 - up) - 7 * stretch, x=4 * math.sin(s * 11) * (1 - up))
        p.turn("head", y=34 * (1 - up) - 16 * stretch)
        g = 0.52 + 0.48 * fill
        p.size("larder", (0.62 + 0.38 * fill, g, g))
        p.turn("belly", y=10 * (1 - up) * 0 + 3 * stretch)
        p.size("crop", 0.35 + 0.65 * fill)
        feel(p, t, 2, 0.6, 46 * (1 - up))
        fan(p, math.sin(s * 110), 0.9 * stretch)
        feet(p)

    def crumple(p, k, tw=0.0):
        for i in range(3):
            for s, d in (("L", 1), ("R", -1)):
                j = 1 + 0.15 * math.sin(i * 2.1 + d)
                p.turn(f"hip{i}.{s}", x=d * (28 * j + 6 * tw) * k)
                p.turn(f"knee{i}.{s}", x=-d * (62 * j - 10 * tw) * k)

    def sprawl(p, k, dx=0.0, dy=0.0):
        """Sinks between her own knees."""
        feet(p, {f"{i}.{s}": (dx + 0.06 * k * (1 - i), dy - d * (0.06 + 0.10 * ((i + (d > 0)) % 2)) * k, 0) for i in range(3) for s, d in (("L", 1), ("R", -1))})

    def death(p, t):
        """The globe runs dry, she sits down beside it, and the crown goes last."""
        s = t * 1.7
        reel = ease(s, (0, 0), (0.16, 1, "out"), (0.45, 0.3))
        down = ease(s, (0.25, 0), (0.85, 1, "in"))
        bow = ease(s, (0.75, 0), (1.20, 1, "in"))
        thud = settle(s, 0.85, 1, 4, 6)
        dry = ease(s, (0.05, 0), (1.5, 1))
        p.move("root", 0, 0.05 * down, -0.43 * down + 0.02 * thud)
        p.turn("body", y=-14 * reel + 5 * down, x=13 * down)
        p.turn("head", y=-24 * reel + 34 * bow, z=14 * bow, x=10 * bow)
        p.size("larder", (1 + 0.05 * dry, 1 + 0.07 * dry + 0.03 * thud, 1 - 0.38 * dry - 0.05 * thud))
        p.turn("belly", y=9 * down)
        p.size("crop", 1 - 0.6 * dry)
        feel(p, t, 2, 0.5, 46 * bow)
        fan(p, 0, 0.55 * down)
        sprawl(p, down)

    torn = {}

    def death2(p, t):
        """Blown apart: so much honey does not burst twice. The globe goes, its shields fly, she is thrown forward."""
        s = t * 1.7
        up = math.sin(math.pi * min(s / 0.62, 1))
        down = ease(s, (0.30, 0), (0.64, 1, "in"))
        thud = settle(s, 0.64, 1, 5, 6)
        pop = ease(s, (0, 1), (0.05, 1.22, "out"), (0.09, 0.16, "in"), (1.7, 0.16))
        p.move("root", 0.45 * ease(s, (0.04, 0), (0.64, 1, "out")), 0, 0.34 * up - 0.42 * down + 0.02 * thud)
        p.turn("body", y=46 * up * 0.7 + 14 * down, x=26 * down)
        p.turn("head", y=-20 * up + 26 * down, z=-14 * down)
        p.size("larder", (pop, pop, pop))
        p.turn("belly", y=14 * down)
        fan(p, math.sin(s * 90) * (1 - down), 0.4 + 0.5 * down)
        feel(p, t, 2, 0.8, 40 * down)
        crumple(p, 0.35 * up + 0.95 * down, thud)
        tear(p, s, torn, [("knee2.L", (-1.3, 1.9, 2.6), (300, 120, 200), 0.10, turn(x=90, z=30)), ("knee1.R", (0.4, -2.3, 2.3), (-260, 200, 100), 0.10, turn(x=-90, z=10))])

    def death3(p, t):
        """Burnt: she fans at the flames with everything she has, and the honey boils."""
        s = t * 1.9
        mad = ease(s, (0, 0), (0.07, 1), (0.85, 1), (1.05, 0))
        down = ease(s, (0.85, 0), (1.30, 1, "in"))
        thud = settle(s, 1.30, 1, 5, 6)
        boil = ease(s, (0, 0), (0.6, 1), (0.95, 1.3), (1.5, -1.5))
        p.move("root", 0, 0, 0.02 * abs(math.sin(s * 26)) * mad - 0.43 * down + 0.02 * thud)
        p.turn("body", z=20 * math.sin(s * 11) * mad, x=8 * math.sin(s * 15) * mad - 10 * down, y=-12 * mad + 5 * down)
        p.turn("head", y=-26 * mad + 30 * down, z=18 * math.sin(s * 19) * mad)
        w = 0.04 * math.sin(s * 40) * mad
        p.size("larder", (1 + 0.03 * boil, 1 + 0.07 * max(boil, -0.5) + w, 1 + (0.07 if boil > 0 else 0.30) * boil - w))
        p.turn("belly", y=8 * down, z=10 * math.sin(s * 15) * mad)
        jaws(p, 32 * mad)
        fan(p, math.sin(s * 100), 1.0 * mad + 0.3 * down)
        feel(p, t, 5, 1.6 * mad, 44 * down)
        if s < 0.85:
            feet(p, {f"{i}.{q}": (0, 0, 0.10 * mad * max(0, math.sin(s * 26 + (i + (q == "L")) * math.pi))) for i in range(3) for q in "LR"})
        else:
            sprawl(p, down)

    m.info["stride"] = STRIDE
    m.info["look"] = {"body": 0.10, "head": 0.55}
    m.clip("idle", 5.6, idle, True, trail(True))
    m.clip("walk", 1.0, walk, True, trail(True))
    m.clip("attack", 0.7, attack, False, trail(False), hit=0.16)
    m.clip("attack_air", 0.7, attack_air, False, trail(False), hit=0.16)
    m.clip("transfuse", 1.3, transfuse, False, trail(False), hit=0.10)
    m.clip("tumor", 1.8, tumor, False, trail(False), hit=0.66)
    m.clip("born", 2.0, born, False, trail(False))
    m.clip("death", 1.7, death, False, trail(False))
    m.clip("death2", 1.7, death2, False)
    m.clip("death3", 1.9, death3, False)
