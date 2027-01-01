"""How the painted Root Mole moves: it bounds, hands first, rump after, the sprout flapping behind; digs with its whole body; and
when nobody wants anything it airs its seed coat like a beetle, sniffs about and scratches."""
import math

from mathutils import Matrix, Vector

from model import ease, hang, settle, tear, wave


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


SIDES = ((1, "L"), (-1, "R"))


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def trail(loop, wind=(0, 0, 0), limp=1.0):
        def after(poses, seconds):
            hang(poses, seconds, [("sprout", rest["sprout"] + Vector((-0.04, 0, 0.16)))], loop, stiff=300 / limp, damp=8, weight=0, wind=wind, limit=26 * limp)
            hang(poses, seconds, [("blade.L", rest["blade.L"] + Vector((-0.2, 0.42, 0.16))), ("blade.R", rest["blade.R"] + Vector((-0.05, -0.42, 0.16)))], loop, stiff=210 / limp, damp=7, weight=0, wind=wind, limit=34 * limp)
            hang(poses, seconds, [("tail", rest["tail"] + Vector((-0.22, 0.04, 0.02)))], loop, stiff=300, damp=8, weight=0, limit=30)
        return after

    def coat(p, deg):
        for q, s in SIDES:
            p.turn(f"coat.{s}", x=q * deg * 0.9, z=-q * deg * 0.5, y=-deg * 0.25)

    def leaves(p, deg):
        for q, s in SIDES:
            p.turn(f"blade.{s}", x=q * deg)

    def idle(p, t):
        b = wave(t, 4)
        sniff = ease(t, (0.05, 0), (0.09, 1), (0.28, 1), (0.33, 0))
        look = ease(t, (0, 0), (0.06, 0), (0.12, 26), (0.19, 26), (0.24, -26), (0.31, -26), (0.37, 0))
        air = ease(t, (0.42, 0), (0.47, 1.15), (0.50, 1), (0.60, 1), (0.63, 0, "in"))
        buzz = math.sin(2 * math.pi * 11 * t * 6) * ease(t, (0.49, 0), (0.51, 1), (0.59, 1), (0.61, 0))
        rub = ease(t, (0.70, 0), (0.74, 1), (0.88, 1), (0.93, 0))
        k = math.sin(2 * math.pi * 3.5 * t * 6) * rub
        p.move("hull", -0.01 * rub, 0, 0.008 * b - 0.006 + 0.02 * air + 0.035 * rub)
        p.turn("hull", z=look * 0.2, y=-4 * air - 13 * rub, x=0.8 * buzz)
        p.turn("head", z=look * 0.75, y=-13 * sniff + 2.6 * sniff * math.sin(2 * math.pi * 30 * t) + 2 * b + 18 * rub, x=5 * k)
        p.turn("nose", x=360 * ease(t, (0.34, 0), (0.42, 1)))
        coat(p, 46 * air + 7 * buzz)
        leaves(p, 5 * wave(t, 3, -0.1) + 14 * air)
        for q, s in SIDES:      # both hands over the nose
            p.turn(f"arm.{s}", y=(-52 - 13 * k * q) * rub, z=-q * 30 * rub)
            p.move(f"arm.{s}", 0.02 * rub, 0, (0.05 + 0.03 * k * q) * rub)

    stride = 1.30

    def walk(p, t):
        """A bound: both hands reach and pull, the back arches, the feet land outside of them and throw it on."""
        hand, foot = 0.34, 0.30          # how long they stand
        arch = math.cos(2 * math.pi * (t - 0.08))
        p.move("hull", 0.02 * math.sin(2 * math.pi * t), 0, 0.045 + 0.050 * math.sin(2 * math.pi * (t - 0.42)) - 0.016 * math.cos(4 * math.pi * t))
        p.turn("hull", y=-9 * math.sin(2 * math.pi * (t - 0.28)))
        p.turn("head", y=7 * math.sin(2 * math.pi * (t - 0.20)) - 3)
        p.turn("nose", x=360 * t)
        coat(p, 7 + 6 * arch)
        for bone, ph, stand, far, high in (("arm.L", 0.0, hand, 50, 0.10), ("arm.R", 0.07, hand, 50, 0.10), ("leg.L", 0.50, foot, 46, 0.07), ("leg.R", 0.45, foot, 46, 0.07)):
            u = (t - ph) % 1.0
            if u < stand:
                k, up = 1 - 2 * u / stand, 0.0
            else:
                w = (u - stand) / (1 - stand)
                k, up = -1 + 2 * w * w * (3 - 2 * w), math.sin(math.pi * w ** 0.8)
            p.turn(bone, y=-far * k - (16 * up if bone[0] == "a" else -20 * up))
            p.move(bone, 0.07 * k, 0, high * up - 0.022)

    def attack(p, t):
        s = t * 0.9
        back, go = ease(s, (0, 0), (0.13, 1, "out"), (0.21, 0, "in")), ease(s, (0.13, 0), (0.22, 1, "in"), (0.36, 0.85), (0.72, 0))
        jolt = settle(s, 0.22, 1, 7, 9)
        p.move("hull", -0.12 * back + 0.24 * go, 0, 0.06 * back + 0.02 * go)
        p.turn("hull", y=-20 * back + 9 * go + 2.5 * jolt)
        p.turn("head", y=-12 * back + 4 * go, x=5 * jolt)
        p.turn("nose", x=ease(s, (0.06, 0), (0.40, 1080), (0.75, 1440, "out")))
        coat(p, 10 * back + 26 * go)
        leaves(p, 20 * back - 16 * go)
        for q, side in SIDES:
            p.turn(f"arm.{side}", y=-62 * back + 42 * go, z=q * 16 * back)
            p.move(f"arm.{side}", 0, 0, 0.05 * back - 0.02 * go)
            p.turn(f"leg.{side}", y=20 * back + 34 * go)

    def work(p, t):
        """Nose in the earth: the drill turns, the spades throw aside by turns, the whole rump shakes."""
        b = wave(t, 4)
        dig = math.sin(2 * math.pi * 2 * t)
        p.move("hull", 0.06 + 0.02 * b, 0.008 * wave(t, 8), 0.065 + 0.012 * b)
        p.turn("hull", y=23 + 3 * b, z=7 * dig, x=5 * dig)
        p.turn("head", y=17 + 3 * wave(t, 4, 0.2), z=-9 * dig)
        p.turn("nose", x=720 * t)
        coat(p, 9 + 5 * wave(t, 4, 0.1))
        for q, side in SIDES:
            a = 2 * math.pi * 2 * t + (0 if q > 0 else math.pi)
            u, v = 0.5 + 0.5 * math.sin(a), max(-math.cos(a), 0)
            p.turn(f"arm.{side}", y=-44 + 78 * u, z=q * 34 * v)
            p.move(f"arm.{side}", 0, 0, 0.01 + 0.075 * v)
            p.turn(f"leg.{side}", y=-22)
            p.move(f"leg.{side}", 0, 0, -0.065)

    def grow(p, t):
        """A seed in the earth: it rocks, splits, the sprout shoots up, and out come hands, feet and a nose."""
        rock = math.sin(2 * math.pi * 5 * t) * ease(t, (0.05, 0), (0.25, 1), (0.48, 1.4), (0.56, 0))
        crack = ease(t, (0.30, 0), (0.50, 0.25), (0.58, 1.2, "out"), (0.70, 0.9), (0.90, 0))
        up = ease(t, (0.46, 0), (0.62, 1.18, "out"), (0.72, 1))
        out = ease(t, (0.60, 0), (0.78, 1.10), (0.86, 1))
        shake = math.sin(2 * math.pi * 12 * t) * ease(t, (0.84, 0), (0.88, 1), (0.98, 0))
        p.move("hull", 0, 0, -0.17 * (1 - out) + 0.05 * math.sin(math.pi * ease(t, (0.60, 0), (0.80, 1))))
        p.turn("hull", x=12 * rock + 7 * shake, y=-9 * math.sin(math.pi * ease(t, (0.60, 0), (0.80, 1))))
        coat(p, 52 * min(crack, 1.2) + 5 * shake)
        k = max(0.02, up)
        p.size("sprout", (k, k, k))
        leaves(p, 62 * (1 - min(ease(t, (0.58, 0), (0.80, 1)), 1)) + 9 * shake)
        h = max(0.05, out)
        p.move("head", -0.14 * (1 - out))
        p.size("nose", h)
        p.turn("nose", x=720 * ease(t, (0.60, 0), (0.95, 1)))
        p.turn("head", x=-9 * shake)
        for q, side in SIDES:
            p.turn(f"arm.{side}", y=56 * (1 - out), z=-q * 30 * (1 - out))
            p.move(f"arm.{side}", -0.08 * (1 - out), -q * 0.12 * (1 - out), 0)
            p.move(f"leg.{side}", 0.06 * (1 - out), -q * 0.12 * (1 - out), 0.04 * (1 - out))
            p.size(f"arm.{side}", 0.35 + 0.65 * min(out, 1.05))
            p.size(f"leg.{side}", 0.35 + 0.65 * min(out, 1.05))

    def wither(p, t):
        """It hops with the fright, rolls over on its back, kicks, and curls up; the sprout falls flat."""
        s = t * 1.6
        hop = ease(s, (0, 0), (0.20, 1, "out"), (0.46, 0, "in"))
        over = ease(s, (0.05, 0), (0.48, 1))
        jolt = settle(s, 0.48, 1, 5, 8)
        a = ease(s, (0.6, 0), (1.3, 1))
        p.move("hull", 0, 0.20 * over, 0.24 * hop + 0.05 * over + 0.02 * max(jolt, 0))
        p.turn("hull", x=-160 * over + 6 * jolt, z=16 * over)
        p.turn("head", y=-20 * hop + 26 * a)
        coat(p, 24 * hop + 10 * over * (1 - a))
        for q, side in SIDES:
            tw = math.sin(2 * math.pi * 7 * s + q) * (1 - a) * over
            p.turn(f"arm.{side}", y=-36 * hop + 52 * a + 20 * tw, x=-q * 24 * a)
            p.turn(f"leg.{side}", y=40 * hop - 44 * a - 20 * tw, x=-q * 20 * a)
        p.turn("sprout", x=70 * over, y=-24 * over)
        for q, side in SIDES:
            p.size(f"blade.{side}", 1 - 0.28 * a)

    torn = {}

    def shatter(p, t):
        """The coat bursts off both ways, the drill spins away, the sprout sails up."""
        s = t * 1.4
        g = min(s / 0.45, 1)
        far = ease(s, (0, 0), (0.45, 1, "line"), (0.75, 1.15, "out"))
        p.move("hull", -0.38 * far, 0, 0.34 * 4 * g * (1 - g) - 0.02 * g * g)
        p.turn("hull", y=-170 * ease(s, (0, 0), (0.45, 1, "line")) - 10 * settle(s, 0.45, 1, 5, 9), z=26 * far)
        for q, side in SIDES:
            p.turn(f"arm.{side}", x=q * 46 * far, y=-46 * far)
            p.turn(f"leg.{side}", x=q * 38 * far, y=40 * far)
        tear(p, s, torn, [("nose", (1.6, 0.7, 2.7), (900, 120, 200), 0.13, turn(x=40, z=60)), ("coat.L", (-0.2, 1.9, 2.6), (-420, 60, 200), 0.06, turn(x=30, z=40)), ("coat.R", (0.3, -1.7, 3.1), (380, -90, -160), 0.06, turn(x=160, z=-30)),
                          ("sprout", (-0.8, 0.5, 4.0), (60, -200, 420), 0.05, turn(y=-30, z=120))])

    def burn(p, t):
        """It runs in a circle, rolls in the dirt to put it out, and lies on its belly, hands over its nose."""
        s = t * 1.9
        run = ease(s, (0, 0), (0.95, 1))
        a = 2 * math.pi * 0.85 * run
        busy = ease(s, (0, 0), (0.1, 1), (0.85, 1), (1.0, 0))
        roll = ease(s, (0.80, 0), (1.25, 1))
        flat = ease(s, (1.2, 0), (1.45, 1))
        p.move("hull", 0.34 * math.sin(a), 0.34 * (1 - math.cos(a)), 0.06 * abs(math.sin(s * 20)) * busy + 0.16 * math.sin(math.pi * roll) - 0.11 * flat)
        p.turn("hull", x=16 * busy * math.sin(s * 20) - 360 * roll, z=math.degrees(a))
        p.turn("head", y=-16 * busy + 15 * flat, z=14 * math.sin(s * 26) * busy)
        coat(p, 26 * busy + 8 * math.sin(s * 30) * busy)
        for q, side in SIDES:
            p.turn(f"arm.{side}", y=-46 * math.sin(s * 20 + (0 if q > 0 else 3.14)) * busy - 46 * flat, z=-q * 34 * flat)
            p.move(f"arm.{side}", 0, 0, 0.08 * flat)
            p.turn(f"leg.{side}", y=46 * math.sin(s * 20 + (0 if q > 0 else 3.14)) * busy + 46 * flat)
            p.move(f"leg.{side}", 0, 0, 0.06 * flat)
            k = 1 - 0.55 * ease(s, (0.2, 0), (1.3, 1))
            p.size(f"blade.{side}", k)

    m.info["stride"] = stride
    m.info["look"] = {"head": 0.6}
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", 0.3667, walk, True, trail(True, (-10, 0, 0)))
    m.clip("attack", 0.9, attack, False, trail(False), hit=0.22)
    m.clip("work", 1.0, work, True, trail(True))
    m.clip("grow", 3.6, grow, False, trail(False))
    m.clip("death", 1.6, wither, False, trail(False, limp=2.0), fades=[0.5, 1.5])
    m.clip("death2", 1.4, shatter, False)
    m.clip("death3", 1.9, burn, False, trail(False))
