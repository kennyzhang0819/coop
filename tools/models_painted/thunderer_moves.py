"""How the Thunderer moves: like a tower that has learned to walk. Every step is a blow, the bells hang on behind and answer it."""
import math

from mathutils import Matrix, Vector

from men import turn
from model import ease, hang, settle, stride_foot, tear, wave

STRIDE = 2.0


def clips(m, flag, pennant):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def stand(p, feet=None):
        """Feet where they are told, knees forward."""
        for s, q in (("L", 1), ("R", -1)):
            x, y, z, pitch = (feet or {}).get(s, (0, 0, 0, 0))
            p.reach(f"thigh.{s}", f"shin.{s}", f"foot.{s}", rest[f"foot.{s}"] + Vector((x, y, z)), (1, 0.12 * q, 0))
            p.to(f"foot.{s}", turn(y=pitch))

    def trailing(loop, wind=(0, 0, 0)):
        def after(poses, s):
            hang(poses, s, flag, loop, stiff=12, damp=3.0, weight=9.0, wind=wind, limit=60)
            hang(poses, s, pennant, loop, stiff=7, damp=2.6, weight=2.0, wind=(-5 + 3 * wind[0], 1.0 + wind[1], 1.2), limit=80)
        return after

    def swing(p, left, right=None):
        """Mouth up is more than 0."""
        p.turn("bell.L", y=-left).turn("bell.R", y=-(left if right is None else right))

    def idle(p, t):
        """It breathes with its whole nave; now and then one bell is rung softly, and the organ clears its throat."""
        b = wave(t, 2)
        p.move("hips", 0, 0.015 * wave(t, 1), -0.035 - 0.018 * b)
        p.turn("house", y=1.2 * wave(t, 2, 0.12), x=1.0 * wave(t, 1, 0.1), z=5 * wave(t, 1, 0.3))
        ring = settle(t * 5, 2.0, 1, 1.5, 1.7) * ease(t, (0.38, 0), (0.42, 1), (0.95, 0))
        swing(p, 2 * wave(t, 2, 0.2), 2 * wave(t, 2, 0.2) + 17 * ring)
        puff = ease(t, (0.70, 0), (0.73, 1, "out"), (0.80, 0))
        p.move("organ", 0, 0, 0.035 * puff + 0.008 * b)
        p.turn("organ", y=-4 * puff)
        stand(p)

    def walk(p, t):
        feet = {}
        for s, ph in (("L", 0.0), ("R", 0.5)):
            x, z, pitch = stride_foot(t + ph, STRIDE, 0.58, 0.24, 0.52, (-9, 20), 6)
            feet[s] = (x, 0, z + 0.34 * max(0.0, math.sin(math.radians(pitch))) * 0.9, pitch)
        # down as a foot takes the weight, just after it lands
        b = math.cos(2 * math.pi * (2 * t - 0.22))
        p.move("hips", 0.02 * wave(t, 2, 0.1), 0.065 * wave(t, 1, 0.02), -0.095 - 0.045 * b)
        p.turn("hips", z=-7 * math.cos(2 * math.pi * t), x=-3.5 * wave(t, 1, 0.02))
        p.turn("house", z=9 * math.cos(2 * math.pi * (t - 0.05)), x=5 * wave(t, 1, -0.06), y=4 + 2.2 * math.cos(2 * math.pi * (2 * t - 0.30)))
        for s, ph in (("L", 0.0), ("R", 0.5)):
            p.turn(f"bell.{s}", y=-(13 * math.sin(2 * math.pi * (t + ph - 0.10)) + 4 * math.sin(4 * math.pi * (t + ph))))
        p.move("organ", 0, 0, -0.018 * math.cos(2 * math.pi * (2 * t - 0.38))).turn("organ", y=-2.5 * math.cos(2 * math.pi * (2 * t - 0.38)))
        stand(p, feet)

    def toll(p, s, hit, side=None, hard=1.0):
        """A bell fires: it flies up by its mouth, comes down past its rest, and goes on swinging."""
        for b in "LR":
            if side in (None, b):
                k = ease(s, (0, 0), (hit * 0.8, -0.25), (hit, 0), (hit + 0.07, 1, "out"), (hit + 0.28, -0.42), (hit + 0.48, 0.20), (hit + 0.66, -0.06), (hit + 0.80, 0)) * hard
                p.turn(f"bell.{b}", y=-46 * k).move(f"bell.{b}", -0.09 * max(k, 0), 0, 0)

    def attack(p, t):
        """Both at once. The tower is thrown back on its heels."""
        s = t * 0.9
        toll(p, s, 0.05)
        k = ease(s, (0, 0), (0.05, -0.15), (0.12, 1, "out"), (0.62, 0))
        j = settle(s, 0.12, 1, 4, 6)
        p.move("hips", -0.12 * k, 0, -0.035 - 0.07 * k)
        p.turn("house", y=-11 * k - 2 * j)
        p.move("organ", 0, 0, 0.03 * j)
        stand(p)

    def attack_air(p, t):
        """It bows, and the organ plays: pipe after pipe jumps in its chest."""
        s = t * 1.2
        bow = ease(s, (0, 0), (0.05, 0.75), (0.14, 1, "out"), (0.60, 0.8), (1.1, 0))
        p.move("hips", 0.02 * bow, 0, -0.035 - 0.10 * bow)
        p.turn("house", y=13 * bow)
        shake = sum(settle(s, 0.05 + 0.09 * i, 1, 9, 14) for i in range(4))
        p.move("organ", 0, 0, -0.05 * shake - 0.02 * bow).turn("organ", y=5 * bow + 2 * shake)
        swing(p, -10 * bow)
        stand(p)

    def barrage(p, t):
        """It sits down on its heels and tolls, left, right, left, right, without a breath between."""
        p.move("hips", -0.04, 0.035 * wave(t, 1, 0.1), -0.16 - 0.03 * abs(wave(t, 1, 0.05)))
        p.turn("house", z=7 * wave(t, 1, 0.12), y=-4 - 3 * abs(wave(t, 1, 0.05)), x=3 * wave(t, 1, 0.1))
        for s, ph in (("L", 0.0), ("R", 0.5)):
            u = (t - ph) % 1.0
            k = ease(u, (0, 0.0), (0.12, 1, "out"), (0.55, -0.30), (0.85, -0.12), (1, 0))
            p.turn(f"bell.{s}", y=-38 * k).move(f"bell.{s}", -0.10 * max(k, 0), 0, 0)
        p.move("organ", 0, 0, 0.02 * wave(t, 4)).turn("organ", y=-2 * wave(t, 2))
        feet = {"L": (0.14, 0.05, 0, 0), "R": (-0.16, -0.05, 0, 0)}
        stand(p, feet)

    def death(p, t):
        """One knee breaks, it kneels, and topples forward over it on its face; the bells toll once more as it lies."""
        s = t * 2.3
        kneel = ease(s, (0.05, 0), (0.50, 1, "in"))
        j = settle(s, 0.50, 1, 4, 7)
        over = ease(s, (0.85, 0), (1.55, 1, "in"))
        k = settle(s, 1.55, 1, 5, 8)
        p.move("hips", 0.06 * kneel + 0.55 * over, 0.07 * kneel, -0.42 * kneel - 0.34 * over + 0.02 * j)
        p.turn("hips", x=9 * kneel * (1 - over), y=8 * kneel + 34 * over, z=10 * kneel)
        p.turn("house", y=10 * kneel + 42 * over + 2.5 * k, x=-6 * kneel + 12 * over)
        for b, q in (("L", 1), ("R", -1)):
            p.turn(f"bell.{b}", y=24 * kneel * (1 - over) + 26 * over - 20 * k - 9 * j * q)
        p.turn("organ", y=14 * over + 5 * k, x=6 * over)
        stand(p, {"L": (0.24 * kneel + 0.10 * over, 0.02, 0, 0), "R": (-0.50 * kneel - 0.10 * over, -0.03, 0.10 * kneel, 52 * kneel)})
    torn = {}

    def burst(p, t):
        """The powder in the nave goes up. The roof takes off; the bells come down where they like."""
        s = t * 1.9
        stand(p)
        tear(p, s, torn, [("house", (-0.5, 0.3, 2.6), (30, -60, 70), 0.34, turn(x=82, z=60)), ("bell.L", (1.2, 1.9, 4.4), (200, 320, 120), 0.36, turn(y=-78, z=30)), ("bell.R", (0.6, -2.4, 3.9), (-240, 300, 100), 0.36, turn(y=80, z=-60)),
                          ("organ", (-2.3, -0.4, 4.0), (120, -300, 60), 0.16, turn(y=-82, z=20))])
        fall = ease(s, (0.15, 0), (0.75, 1, "in"))
        j = settle(s, 0.75, 1, 5, 8)
        p.move("hips", -0.18 * fall, 0.02, -0.50 * fall + 0.02 * j).turn("hips", y=-24 * fall, x=14 * fall)
        for q, sgn in (("L", 1), ("R", -1)):
            p.turn(f"thigh.{q}", x=sgn * 12 * fall)
        stand(p, {"L": (0.30 * fall, 0.14 * fall, 0, 0), "R": (0.10 * fall, -0.20 * fall, 0, 0)})

    def burnt(p, t):
        """A burning church: it stands and burns, the spire leans, then floor after floor comes down into its own legs."""
        s = t * 2.4
        sway = math.sin(s * 7) * ease(s, (0, 0), (0.3, 1), (1.3, 0.6), (1.6, 0))
        a = ease(s, (0.9, 0), (1.25, 1, "in"))
        b = ease(s, (1.35, 0), (1.75, 1, "in"))
        j = settle(s, 1.25, 1, 5, 8) + settle(s, 1.75, 1, 5, 8)
        p.move("hips", 0, 0.03 * sway, -0.035 - 0.26 * a - 0.28 * b + 0.02 * j)
        p.turn("hips", x=3 * sway + 6 * b, y=-4 * a)
        p.turn("house", x=4 * sway - 15 * b, y=6 * a - 14 * b, z=14 * b)
        ring = math.sin(s * 13)
        p.turn("bell.L", y=-20 * ring * (1 - b) + 64 * b).turn("bell.R", y=20 * ring * (1 - b) + 40 * b - 8 * a)
        p.turn("organ", y=-20 * a - 24 * b, x=10 * b)
        stand(p, {"L": (0.22 * a + 0.16 * b, 0.10 * b, 0, 0), "R": (0.08 * a, -0.14 * b, 0, 0)})
    m.clip("idle", 5.0, idle, True, trailing(True, (-0.6, 0.5, 0)))
    m.clip("walk", 0.8, walk, True, trailing(True, (-2.5, 0, 0)))
    m.clip("attack", 0.9, attack, False, trailing(False), hit=0.05)
    m.clip("attack_air", 1.2, attack_air, False, trailing(False), hit=0.05)
    m.clip("barrage", 0.8, barrage, True, trailing(True))
    m.clip("death", 2.3, death, False, trailing(False))
    m.clip("death2", 1.9, burst, False)
    m.clip("death3", 2.4, burnt, False, trailing(False))
