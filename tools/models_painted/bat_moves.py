"""How the Glaive Bat moves: rows itself through the air by its elbows, and the body hangs from every stroke. To throw it turns head over heels."""
import math

from mathutils import Vector

from beasts_gait import turn
from model import ease, hang, settle, tear, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def trail(loop, tail=True):
        def after(poses, seconds):
            if tail:
                hang(poses, seconds, [("tail", rest["tail2"]), ("tail2", rest["glaive"]), ("glaive", rest["glaive"] + Vector((-0.2, 0, 0)))], loop, stiff=130, damp=8, weight=1, limit=28)
            hang(poses, seconds, [(f"ear.{s}", rest[f"ear.{s}"] + Vector((-0.07, 0.09 * d, 0.19))) for s, d in (("L", 1), ("R", -1))], loop, stiff=420, damp=13, weight=0, limit=26)
        return after

    def flap(p, t, high=40.0, low=-34.0, turns=1, tuck=26.0, hold=1.0):
        """Down with the whole sail open, up with the elbow first and the hand folded."""
        def beat(x):
            return ease((x * turns) % 1.0, (0, 1), (0.52, -1), (1, 1))
        a = lambda x: (high + low) / 2 + (high - low) / 2 * beat(x)
        rise = max(0.0, beat(t + 0.06 / turns) - beat(t - 0.06 / turns)) * 2.2
        v = beat(t + 0.02) - beat(t - 0.02)
        for s, d in (("L", 1), ("R", -1)):
            p.turn(f"wing.{s}", x=d * a(t) * hold, y=70 * v * hold, z=-d * 8 * beat(t - 0.2 / turns) * hold)
            p.turn(f"hand.{s}", x=d * ((a(t - 0.10 / turns) - a(t)) * 0.9 - 10 * rise) * hold, z=-d * tuck * rise * hold, y=24 * v * hold)
            p.turn(f"finger.{s}", x=d * (a(t - 0.20 / turns) - a(t - 0.08 / turns)) * 0.9 * hold, z=-d * tuck * 0.7 * rise * hold)
        return beat(t - 0.22 / turns)

    def wrap(p, k):
        """Both wings round itself like a cloak."""
        for s, d in (("L", 1), ("R", -1)):
            p.turn(f"wing.{s}", x=-d * 62 * k, z=-d * 24 * k)
            p.turn(f"hand.{s}", x=-d * 78 * k, z=-d * 20 * k)
            p.turn(f"finger.{s}", x=-d * 44 * k)

    def idle(p, t):
        """Hovers; turns an ear, then the head after it; yawns to the last tooth."""
        s = t * 4.0
        k = flap(p, t, 34, -30, 8)
        look = ease(s, (0.3, 0), (0.45, 26), (1.3, 26), (1.45, -24), (2.1, -24), (2.3, 0))
        yawn = ease(s, (2.5, 0), (2.9, 1), (3.3, 1), (3.5, 0))
        p.move("body", 0, 0.02 * wave(t, 1), -0.035 * k + 0.015 * wave(t, 2))
        p.turn("body", y=-5 + 3 * wave(t, 8, 0.1), x=4 * wave(t, 1, 0.2))
        p.turn("head", z=look, y=6 + 2 * wave(t, 8, 0.2) - 18 * yawn, x=look * 0.35)
        p.turn("jaw", y=34 * yawn)
        for q, d in (("L", 1), ("R", -1)):
            twitch = ease(s, (0.15, 0), (0.2, 1), (0.28, 0)) + ease(s, (1.7, 0), (1.75, 1), (1.85, 0))
            p.turn(f"ear.{q}", z=-30 * twitch * (d > 0), y=-26 * yawn)
            p.turn(f"leg.{q}", y=10 + 5 * wave(t, 8, 0.3))
        p.turn("tail", y=-8 + 6 * wave(t, 4, 0.1), z=10 * wave(t, 1))
        p.turn("tail2", y=-10 + 6 * wave(t, 4, -0.1), z=14 * wave(t, 1, -0.1))

    def walk(p, t):
        k = flap(p, t, 46, -42, 2, 34)
        p.move("body", 0.02 * wave(t, 2), 0, -0.055 * k)
        p.turn("body", y=14 + 5 * wave(t, 2, 0.1), x=5 * wave(t, 1))
        p.turn("head", y=-13 - 4 * wave(t, 2, 0.15))
        for q in "LR":
            p.turn(f"ear.{q}", y=-22)
            p.turn(f"leg.{q}", y=46)
        p.turn("tail", y=7 * wave(t, 2, 0.0))
        p.turn("tail2", y=12 * wave(t, 2, -0.12))

    def throw(p, t, side):
        """Rolls forward over its own nose; when the tail comes over the top the crescent lets go."""
        s = t * 1.0
        wind = ease(s, (0, 0), (0.12, 1, "out"), (0.20, 0))
        over = ease(s, (0.07, 0), (0.24, 0.50, "in"), (0.50, 1, "out"))
        back = ease(s, (0.50, 0), (0.60, 1), (0.95, 0))
        p.move("body", -0.05 * wind + 0.10 * math.sin(math.pi * over), 0, 0.05 * wind + 0.10 * math.sin(math.pi * over) - 0.05 * back)
        p.turn("body", y=360 * over - 20 * wind - 9 * back, x=side * 24 * math.sin(math.pi * over))
        p.turn("head", y=34 * math.sin(math.pi * over) - 10 * wind)
        p.turn("jaw", y=26 * ease(s, (0.12, 0), (0.2, 1), (0.45, 1), (0.6, 0)))
        curl = math.sin(math.pi * over)
        whip = ease(s, (0.10, 0), (0.20, -1), (0.26, 1, "in"), (0.6, 0))
        p.turn("tail", y=-30 * wind - 34 * whip)
        p.turn("tail2", y=-30 * wind - 44 * whip)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"wing.{q}", x=d * (30 * wind - 34 * curl + 24 * back * math.sin(s * 30)), z=-d * 34 * curl)
            p.turn(f"hand.{q}", x=-d * 30 * curl, z=-d * 52 * curl)
            p.turn(f"finger.{q}", z=-d * 30 * curl)
            p.turn(f"leg.{q}", y=40 * curl)
        g = ease(s, (0, 1), (0.285, 1, "line"), (0.295, 0.02, "line"), (0.50, 0.02), (1.0, 1, "out"))
        p.size("glaive", g)

    def attack(p, t):
        throw(p, t, 1)

    def attack2(p, t):
        throw(p, t, -1)

    def born(p, t):
        """Hangs head down in its own wings. One eye, an ear; then it drops, and the sails catch it."""
        s = t * 2.0
        fall = ease(s, (0.85, 0), (1.15, 1))
        open_ = ease(s, (0.80, 0), (1.05, 1, "out"))
        sway = math.sin(s * 5) * (1 - fall)
        p.move("root", 0, 0, 1.45 * (1 - fall) - 0.22 * ease(s, (1.0, 0), (1.18, 1), (1.6, 0)))
        p.turn("root", x=180 * (1 - fall) + 9 * sway)
        wrap(p, 1 - open_)
        if s > 0.8:
            flap(p, (s - 0.8) / 1.2, 42, -40, 4, 26, open_)
        peep = ease(s, (0.25, 0), (0.45, 1), (0.8, 1), (1.0, 0))
        p.turn("head", y=34 * (1 - fall) - 24 * peep, z=34 * peep * math.sin(s * 9))
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"ear.{q}", y=-44 * (1 - ease(s, (0.25, 0), (0.4, 1))))
            p.turn(f"leg.{q}", y=-20 * (1 - fall))
        p.turn("tail", y=-50 * (1 - fall))
        p.turn("tail2", y=-60 * (1 - fall))
        p.size("glaive", ease(s, (1.1, 0.02), (1.7, 1.12), (1.95, 1)))

    DOWN = 0.95

    def drop(p, s, tilt):
        fall = ease(s, (0.10, 0), (DOWN, 1, "in"))
        lie = ease(s, (DOWN - 0.05, 0), (DOWN + 0.25, 1, "out"))
        thud = settle(s, DOWN, 1, 4, 5)
        p.move("root", 0, 0, -0.34 * fall - 0.26 * lie + 0.02 * thud)
        p.turn("body", x=tilt * lie)
        return fall, lie, thud

    def spread(p, lie, thud, a=1.0, b=1.0):
        for s, d, j in (("L", 1, a), ("R", -1, b)):
            p.turn(f"wing.{s}", x=-d * (18 * lie * j + 9 * thud), z=-d * 12 * lie * j)
            p.turn(f"hand.{s}", x=-d * (8 * lie - 10 * thud), z=-d * 34 * lie * j)
            p.turn(f"finger.{s}", x=d * 6 * thud, z=-d * 20 * lie * j)

    def death(p, t):
        """One wing gives out, it turns round that one like a leaf, and lies under its own sail."""
        s = t * 1.7
        fall, lie, thud = drop(p, s, 18)
        up = 1 - lie
        p.turn("root", z=-310 * ease(s, (0, 0), (DOWN, 1)))
        p.turn("body", x=34 * math.sin(math.pi * min(s / DOWN, 1)), y=-14 * up + 10 * lie)
        p.turn("wing.L", x=(52 + 14 * math.sin(s * 24)) * up * min(1, s * 8))
        p.turn("hand.L", x=30 * up * min(1, s * 8), z=-30 * up * min(1, s * 8))
        p.turn("wing.R", x=-(10 + 34 * math.sin(s * 24)) * up * min(1, s * 8))
        spread(p, lie, thud, 0.6, 1.3)
        p.turn("head", y=-20 * up * min(1, s * 6) + 22 * lie, z=24 * lie)
        p.turn("jaw", y=24)
        p.turn("tail", y=-20 * up + 6 * lie, z=24 * lie)
        for q in "LR":
            p.turn(f"ear.{q}", y=-30 * lie)

    torn = {}

    def death2(p, t):
        """Blown apart: the sails go where the wind goes."""
        s = t * 1.7
        fall, lie, thud = drop(p, s, 150)
        p.turn("body", y=-420 * ease(s, (0.03, 0), (DOWN, 1)) + 60 * ease(s, (0.03, 0), (DOWN, 1)))
        p.turn("head", y=-30 * lie, z=20 * lie)
        p.turn("jaw", y=30)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"leg.{q}", x=d * 40 * lie)
            p.turn(f"ear.{q}", y=-30)
        p.turn("tail", z=40 * lie)
        tear(p, s, torn, [("wing.L", (-0.6, 1.7, 2.6), (160, 240, 340), 0.05, turn(x=4, z=50)), ("wing.R", (0.5, -1.9, 2.0), (-220, 160, -260), 0.05, turn(x=-4, z=-30)), ("glaive", (-1.6, 0.5, 3.0), (0, 0, 900), 0.04, turn(z=70))])

    def death3(p, t):
        """Burnt: beats twice as fast as it can, up, and then there is no sail left."""
        s = t * 1.9
        mad = ease(s, (0, 0), (0.06, 1), (0.60, 1), (0.85, 0))
        fall, lie, thud = drop(p, s, -14)
        if s < 0.85:
            flap(p, s / 0.85, 58, -52, 7, 20, mad)
        spread(p, lie, thud, 0.9, 1.1)
        g = ease(s, (0.15, 1), (0.95, 0.50), (1.9, 0.50))
        for q in "LR":
            p.size(f"hand.{q}", g)
            p.turn(f"ear.{q}", y=-40 * max(mad, lie))
        p.move("root", 0, 0, 0.40 * math.sin(math.pi * min(s / 0.75, 1)))
        p.turn("root", z=230 * ease(s, (0, 0), (1.0, 1)))
        p.turn("body", x=24 * math.sin(s * 19) * mad, y=-20 * mad + 8 * lie)
        p.turn("head", y=-20 * mad + 20 * lie, z=24 * math.sin(s * 23) * mad)
        p.turn("jaw", y=32 * mad + 10)
        p.turn("tail", y=40 * math.sin(s * 17) * mad)

    m.info["air"] = True
    m.info["down"] = DOWN
    m.info["look"] = {"head": 0.6}
    m.clip("idle", 4.0, idle, True, trail(True))
    m.clip("walk", 0.9, walk, True, trail(True))
    m.clip("attack", 1.0, attack, False, trail(False, False), hit=0.29)
    m.clip("attack2", 1.0, attack2, False, trail(False, False), hit=0.29)
    m.clip("born", 2.0, born, False, trail(False, False))
    m.clip("death", 1.7, death, False)
    m.clip("death2", 1.7, death2, False)
    m.clip("death3", 1.9, death3, False)
