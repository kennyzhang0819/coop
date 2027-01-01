"""How the Pack Alpha moves: nothing in haste. What a wolf does with the whole body he does with the shoulders, and then it is done.
Everything is measured in a wolf's size; the model is enlarged at the end, and stride with it."""
import math

from mathutils import Vector

from beasts_gait import LIMBS, lay, limp, quadruped, stepping, turn
from model import ease, hang, settle, tear, wave

STRIDE, STANCE, SPEED, ZOOM = 1.60, 0.32, 3.94, 2.05
FLIGHT = 0.45      # as in data/abilities.json


def clips(m):
    legs, rest = quadruped(m, 0.085, 0.125)

    def trail(loop, wind=(0, 0, 0), stiff=1.0, floor=0.03):
        def after(poses, seconds):
            hang(poses, seconds, [("tail", rest["tail2"]), ("tail2", rest["tail3"]), ("tail3", rest["tail3"] + Vector((-0.18, 0, -0.06)))], loop, stiff=110 * stiff, damp=9, weight=3, wind=wind, limit=50, floor=floor)
            hang(poses, seconds, [("mane", rest["mane"] + Vector((-0.25, 0, 0.06))), ("mane2", rest["mane2"] + Vector((-0.25, 0, 0.04)))], loop, stiff=300, damp=13, weight=0, wind=wind, limit=14)
            hang(poses, seconds, [(f"ear.{s}", rest[f"ear.{s}"] + Vector((-0.13, 0.11 if s == "L" else -0.11, 0.05))) for s in "LR"], loop, stiff=800, damp=22, weight=0, wind=wind, limit=30)
        return after

    def idle(p, t):
        """Breathes like a bellows; looks along his good side, then turns the whole head for the other; paws the ground once."""
        s = t * 6.0
        b = wave(t, 3)
        look = ease(s, (0.4, 0), (1.0, 24), (2.2, 27), (2.9, -40), (3.9, -38), (4.6, 0))
        sniff = ease(s, (3.0, 0), (3.2, 1), (3.8, 1), (4.0, 0)) * (0.6 + 0.4 * abs(math.sin(s * 15)))
        paw = ease(s, (4.7, 0), (4.95, 1), (5.15, 1), (5.45, 0))
        drag = ease(s, (4.9, 0), (5.05, 1), (5.45, -1), (5.8, 0))
        p.move("body", 0, 0.010 * wave(t, 1), -0.018 - 0.004 * b - 0.010 * paw)
        p.turn("body", x=1.0 * wave(t, 1), y=0.6 * b)
        p.size("chest", (1, 1 + 0.024 * b, 1 + 0.016 * b))
        p.turn("chest", z=0.08 * look, x=-2 * paw)
        p.turn("neck", y=6 + 1.5 * b + 3 * paw, z=0.38 * look)
        p.turn("head", y=-2 - 5 * sniff - 1.2 * b, z=0.50 * look, x=0.12 * look)
        p.turn("jaw", y=2 + 5 * max(b, 0) + 3 * sniff)
        p.turn("tail", z=9 * wave(t, 1, 0.2))
        for q, at in (("L", 1.5), ("R", 4.2)):
            f = settle(s, at, 22, 4, 7)
            p.turn(f"ear.{q}", z=f, y=-abs(f) * 0.4)
        legs.stand(p, FL=dict(x=0.03), FR=dict(x=-0.03 + 0.05 * drag * (paw > 0), z=0.050 * paw, pitch=24 * paw), BL=dict(x=-0.05), BR=dict(x=0.04))

    def walk(p, t):
        tr = STRIDE * STANCE
        flex = math.cos(2 * math.pi * (t - 0.88))
        air = math.sin(2 * math.pi * (t * 2 - 0.36))
        p.move("body", 0.02 * flex, 0, -0.050 + 0.026 * air + 0.012 * flex)
        p.turn("body", y=-9 * flex + 4 * math.sin(2 * math.pi * (t - 0.55)), x=3.0 * wave(t, 1, 0.2))
        p.turn("chest", y=17 * flex, x=-2.0 * wave(t, 1, 0.3))
        p.move("chest", -0.015 * flex, 0, 0.010 * flex)
        p.turn("neck", y=15 - 9 * flex)
        p.turn("head", y=-14 + 3 * air + 2 * flex)
        p.turn("jaw", y=9 + 5 * air)
        p.turn("tail", y=-8 - 8 * flex)
        kw = dict(travel=tr, stance=STANCE)
        legs.set(p, "B.R", **stepping(t, 0.00, lift=0.15, fold=58, early=0.06, **kw))
        legs.set(p, "B.L", **stepping(t, 0.16, lift=0.15, fold=58, early=0.06, **kw))
        legs.set(p, "F.R", **stepping(t, 0.44, lift=0.17, fold=84, early=0.06, **kw))
        legs.set(p, "F.L", **stepping(t, 0.62, lift=0.17, fold=84, early=0.06, **kw))

    def attack(p, t):
        """A hook with the crown from below, the jaws behind it."""
        s = t * 0.85
        back = ease(s, (0, 0), (0.13, 1, "out"), (0.21, 0, "in"))
        out = ease(s, (0.12, 0), (0.215, 1, "in"), (0.34, 0.9), (0.80, 0))
        rip = settle(s, 0.22, 1, 5, 7)
        p.move("body", -0.06 * back + 0.12 * out, 0, -0.06 * back + 0.02 * out - 0.01)
        p.turn("body", y=6 * back - 10 * out, z=3 * rip)
        p.turn("chest", y=5 * back - 8 * out, z=-9 * back + 12 * out)
        p.turn("neck", y=24 * back - 12 * out, z=-16 * back + 20 * out + 6 * rip)
        p.turn("head", y=26 * back - 34 * out, z=-8 * back + 8 * out, x=-14 * back + 20 * out + 8 * rip)
        p.turn("jaw", y=6 * back + 30 * ease(s, (0.14, 0), (0.20, 1), (0.25, 1), (0.30, 0.1), (0.5, 0)))
        for q in "LR":
            p.turn(f"ear.{q}", y=-24 * max(back, out))
        legs.set(p, "F.L", x=0.12 * out, z=0.07 * max(0, math.sin(math.pi * min(max((s - 0.10) / 0.12, 0), 1))))
        legs.set(p, "F.R", x=0.03 * out, pitch=10 * out)
        legs.set(p, "B.L", x=-0.05, pitch=16 * out)
        legs.set(p, "B.R", x=0.05, pitch=22 * out)

    def attack2(p, t):
        """Rears, and the left paw takes whoever stands there along."""
        s = t * 0.85
        back = ease(s, (0, 0), (0.14, 1, "out"), (0.215, 0, "in"))
        rake = ease(s, (0.12, 0), (0.215, 1, "in"), (0.36, 1), (0.78, 0))
        up = ease(s, (0, 0), (0.14, 1, "out"), (0.20, 0.5, "in"), (0.235, 0), (0.44, 0), (0.56, 0.20), (0.72, 0))
        jar = settle(s, 0.22, 1, 5, 8)
        p.move("body", -0.03 * back + 0.08 * rake, 0, 0.05 * back - 0.045 * rake - 0.01 * jar)
        p.turn("body", y=-22 * back + 7 * rake + 2 * jar, z=8 * back - 10 * rake)
        p.turn("chest", y=-7 * back, z=14 * back - 17 * rake, x=-12 * back + 13 * rake)
        p.turn("neck", y=14 * back + 9 * rake, z=-9 * back + 13 * rake)
        p.turn("head", y=7 * back - 8 * rake, z=-7 * back + 12 * rake, x=-10 * rake)
        p.turn("jaw", y=6 + 24 * ease(s, (0, 0), (0.14, 1), (0.32, 1), (0.6, 0)))
        legs.set(p, "F.L", x=0.05 * back + 0.20 * rake, y=0.10 * back - 0.18 * rake, z=0.40 * up, pitch=-40 * back + 24 * up * rake, yaw=-24 * rake)
        legs.set(p, "F.R", x=0.05 * rake, z=0.05 * back, pitch=14 * back)
        legs.set(p, "B.L", x=-0.05, pitch=8 * rake)
        legs.set(p, "B.R", x=0.05, pitch=14 * rake)

    def leap(p, t):
        """Off the hind legs, stretched out in the air, and down with all four. How high and how far is the game's; he lands after FLIGHT."""
        s = t * 1.35
        push = ease(s, (0, 0.6), (0.10, 1, "out"), (0.26, 0))
        tuck = ease(s, (0.12, 0), (0.25, 1), (0.34, 0.8), (FLIGHT, 0))
        reach = ease(s, (0.20, 0), (0.38, 1), (FLIGHT, 0.5), (FLIGHT + 0.05, 0))
        hit = ease(s, (FLIGHT - 0.02, 0), (FLIGHT + 0.05, 1, "out"), (FLIGHT + 0.27, 0.75), (1.25, 0))
        jar = settle(s, FLIGHT + 0.03, 1, 6, 7)
        p.move("body", 0, 0, -0.165 * hit - 0.02 * jar)
        p.turn("body", y=-20 * push + 17 * reach - 4 * hit + 3 * jar)
        p.turn("chest", y=-8 * push + 8 * hit)
        p.turn("neck", y=-6 * push - 14 * reach + 14 * hit)
        p.turn("head", y=10 * push - 8 * reach - 24 * hit, z=10 * jar)
        p.turn("jaw", y=26 * reach + 24 * hit)
        for q in "LR":
            p.turn(f"ear.{q}", y=-26 * max(push, hit))
        p.turn("tail", y=-14 * push + 24 * reach - 16 * hit)
        for q, d in (("L", 1), ("R", -1)):
            late = 1 if d > 0 else 0.85
            legs.set(p, f"F.{q}", x=(0.10 * push + 0.16 * reach) * late + 0.05 * hit, y=0.07 * d * hit, z=0.16 * push + 0.15 * tuck + 0.06 * reach, pitch=46 * tuck * (1 - reach) - 20 * reach)
            legs.set(p, f"B.{q}", x=-0.20 * push * late + 0.05 * tuck - 0.05 * reach + 0.03 * hit, y=0.06 * d * hit, z=0.02 * push + 0.17 * tuck + 0.08 * reach, pitch=58 * push + 30 * tuck)

    def roar(p, t):
        """First he takes the breath out of the place, then gives it back."""
        s = t * 1.7
        draw = ease(s, (0, 0), (0.14, 1, "out"), (0.20, 0, "in"))
        out = ease(s, (0.13, 0), (0.22, 1, "out"), (1.15, 1), (1.55, 0))
        shake = math.sin(s * 62) * out
        p.move("body", -0.03 * draw + 0.03 * out, 0, -0.03 * draw - 0.035 * out + 0.002 * shake)
        p.turn("body", y=4 * draw - 8 * out)
        p.size("chest", (1, 1 + 0.07 * draw - 0.02 * out, 1 + 0.06 * draw))
        p.turn("chest", y=-5 * out)
        p.turn("neck", y=12 * draw - 15 * out + 0.8 * shake)
        p.turn("head", y=16 * draw - 20 * out, z=9 * math.sin(s * 5) * out, x=1.4 * shake)
        p.turn("jaw", y=42 * out + 2 * shake)
        p.size("mane", (1 + 0.12 * out, 1 + 0.16 * out, 1 + 0.30 * out))
        p.size("mane2", (1 + 0.10 * out, 1 + 0.12 * out, 1 + 0.25 * out))
        for q in "LR":
            p.turn(f"ear.{q}", y=-28 * out)
        p.turn("tail", y=18 * out)
        legs.stand(p, FL=dict(x=0.06 * out, y=0.04 * out), FR=dict(x=0.02 * out, y=-0.04 * out), BL=dict(x=-0.05), BR=dict(x=0.03))

    def devour(p, t):
        """Bites, throws it up, and it goes down in one: one sees it pass the collar."""
        s = t * 1.5
        bite = ease(s, (0, 0), (0.10, 1, "in"), (0.26, 1), (0.40, 0))
        toss = ease(s, (0.28, 0), (0.48, 1, "out"), (0.95, 1), (1.30, 0))
        snap = ease(s, (0, 0), (0.06, 1), (0.12, 0.15, "in"), (0.44, 0.2), (0.52, 1), (0.60, 0, "in"), (0.68, 0.7), (0.76, 0, "in"))
        gulp = ease(s, (0.72, 0), (0.86, 1), (1.05, 0))
        shake = math.sin(s * 38) * ease(s, (0.12, 0), (0.16, 1), (0.28, 0))
        p.move("body", 0.12 * bite, 0, -0.07 * bite + 0.02 * toss)
        p.turn("body", y=7 * bite - 5 * toss)
        p.turn("chest", y=6 * bite - 6 * toss, z=5 * shake)
        p.turn("neck", y=20 * bite - 26 * toss, z=10 * shake)
        p.size("neck", (1, 1 + 0.13 * gulp, 1 + 0.13 * gulp))
        p.turn("head", y=8 * bite - 34 * toss, z=12 * shake, x=14 * shake)
        p.turn("jaw", y=44 * snap)
        p.size("chest", (1, 1 + 0.05 * ease(s, (0.95, 0), (1.10, 1), (1.45, 0)), 1))
        legs.stand(p, FL=dict(x=0.10 * bite + 0.02), FR=dict(x=0.02), BL=dict(x=-0.05, pitch=12 * bite), BR=dict(x=0.04, pitch=12 * bite))

    def born(p, t):
        """He has lain under the den. He gets up, and then the crown comes up too, and he lets them see it."""
        s = t * 2.4
        low = ease(s, (0.15, 1), (0.95, 0))
        hips = ease(s, (0.55, 1), (1.20, 0))
        bow = ease(s, (0.5, 1), (1.35, 0))
        proud = ease(s, (1.25, 0), (1.60, 1), (2.05, 1), (2.4, 0))
        shake = math.sin(s * 40) * ease(s, (0.95, 0), (1.05, 1), (1.35, 0))
        p.move("body", 0, 0, -0.235 * 0.5 * (low + hips))
        p.turn("body", y=9 * (hips - low), x=6 * shake)
        p.turn("chest", x=9 * shake)
        p.turn("neck", y=26 * bow - 15 * proud, x=8 * shake)
        p.turn("head", y=20 * bow - 8 * proud, x=12 * shake, z=10 * proud * math.sin((s - 1.25) * 4))
        p.turn("jaw", y=5 * proud)
        p.turn("tail", y=14 * proud, z=20 * shake)
        for q in "LR":
            p.turn(f"ear.{q}", y=-24 * bow)
        legs.stand(p, FL=dict(x=0.09 * low), FR=dict(x=0.05 * low), BL=dict(x=0.05 * hips - 0.03), BR=dict(x=0.07 * hips + 0.03))

    TALL, THICK = 0.56, 0.235

    def death(p, t):
        """It takes long. He sits first, as if to think about it; the head goes last."""
        s = t * 2.2
        sit = ease(s, (0.05, 0), (0.55, 1), (0.95, 1), (1.4, 0.3))
        kn = ease(s, (0.60, 0), (1.00, 1, "in"))
        roll = ease(s, (1.0, 0), (1.42, 1, "in"), (1.52, 0.95), (1.64, 1))
        fall = ease(s, (1.25, 0), (1.70, 1, "in"))
        tw = settle(s, 1.45, 1, 4, 5)
        lay(p, 82 * roll, TALL, THICK, 0.05 * roll, 0, 12 * roll)
        p.move("body", -0.05 * sit, 0, (-0.12 * sit - 0.12 * kn) * (1 - roll))
        p.turn("body", y=(-16 * sit + 15 * kn) * (1 - roll), x=5 * math.sin(s * 4) * sit * (1 - roll))
        p.turn("neck", y=-12 * sit * (1 - kn) + 16 * kn - 8 * roll, z=12 * roll * (1 - fall) - 10 * fall)
        p.turn("head", y=-16 * sit * (1 - kn) + 16 * kn, z=-10 * fall + 5 * tw, x=-10 * roll)
        p.turn("jaw", y=9 * sit + 16 * fall)
        w = 1 - roll
        if roll < 0.02:
            legs.stand(p, FL=dict(x=0.08 * kn), FR=dict(x=-0.02), BL=dict(x=0.12 * sit - 0.03), BR=dict(x=0.15 * sit))
        else:
            limp(p, min(1, 0.55 + roll), 0.6 * tw)
        for q in "LR":
            p.turn(f"ear.{q}", y=-18 * kn)

    torn = {}

    def death2(p, t):
        """Flung over; the crown breaks off him and stands in the ground beside him."""
        s = t * 2.0
        up = math.sin(math.pi * min(s / 0.60, 1))
        roll = ease(s, (0, 0), (0.60, 1, "line"), (0.78, 0.95), (0.95, 1))
        go = ease(s, (0, 0), (0.80, 1, "out"))
        kick = settle(s, 0.60, 1, 3.4, 4)
        lay(p, -92 * roll, TALL, THICK, -0.20 * go, -0.30 * go, -50 * go, 0.36 * up)
        p.turn("body", y=-16 * up, z=12 * up)
        p.turn("chest", y=-16 * up + 3 * kick, z=12 * up - 8 * roll)
        p.turn("neck", y=-22 * up + 14 * roll, z=16 * up)
        p.turn("head", y=-18 * up + 8 * roll, x=14 * up)
        p.turn("jaw", y=26 * max(up, 0.6 * roll))
        limp(p, 0.95 * ease(s, (0, 0), (0.14, 1)), 1.2 * kick + 1.8 * math.sin(s * 17) * up, (0.4, 1.2, 0.7, 0.3))
        tear(p, s, torn, [("crown.L", (1.0, 1.5, 3.2), (200, -360, 260), 0.10, turn(x=-62, y=14, z=40)), ("crown.R", (1.4, -1.3, 2.4), (-300, 260, -200), 0.05, turn(x=80, z=-30))])

    def death3(p, t):
        """Burnt: he walks through it, shakes it off, walks on, and then his legs are not there any more."""
        s = t * 2.4
        mad = ease(s, (0, 0), (0.10, 1), (1.15, 1), (1.45, 0))
        down = ease(s, (1.20, 0), (1.60, 1, "in"))
        k = ease(s, (1.6, 0), (2.3, 1))
        sh = math.sin(s * 26) * mad
        jar = settle(s, 1.60, 1, 5, 7)
        p.move("root", 0.35 * ease(s, (0.1, 0), (1.5, 1)), 0, 0)
        p.move("body", 0, 0, -0.02 * mad - 0.300 * down - 0.02 * k + 0.012 * jar)
        p.turn("body", x=9 * sh * (1 - down) + 9 * down, y=5 * down)
        p.turn("chest", x=10 * sh, y=4 * mad)
        p.turn("neck", y=-12 * mad + 22 * down + 6 * k, z=20 * math.sin(s * 9) * mad, x=10 * sh)
        p.turn("head", y=-10 * mad + 10 * down, z=16 * math.sin(s * 9 + 0.6) * mad - 14 * k, x=12 * sh)
        p.turn("jaw", y=(16 + 10 * math.sin(s * 19)) * mad + 8 * k)
        for i, (leg, ph) in enumerate((("B.R", 0.0), ("F.R", 0.25), ("B.L", 0.5), ("F.L", 0.75))):
            u = s * 1.7 + ph
            z = 0.10 * max(0, math.sin(2 * math.pi * u)) * mad * (1 - down)
            legs.set(p, leg, x=0.10 * math.cos(2 * math.pi * u) * mad * (1 - down) + (0.22 if leg[0] == "F" else 0.10) * down, y=(0.06 if leg[2] == "L" else -0.06) * down, z=z, pitch=30 * z / 0.1)
        for q in "LR":
            p.turn(f"ear.{q}", y=-26)

    m.info["stride"] = STRIDE
    m.info["look"] = {"neck": 0.40, "head": 0.50}
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", STRIDE * ZOOM / SPEED, walk, True, trail(True, (-3, 0, 0)))
    m.clip("attack", 0.85, attack, False, trail(False), hit=0.215)
    m.clip("attack2", 0.85, attack2, False, trail(False), hit=0.215)
    m.clip("leap", 1.35, leap, False, trail(False), hit=FLIGHT)
    m.clip("roar", 1.7, roar, False, trail(False), hit=0.20)
    m.clip("devour", 1.5, devour, False, trail(False), hit=0.10)
    m.clip("born", 2.4, born, False, trail(False))
    m.clip("death", 2.2, death, False, trail(False, stiff=0.3))
    m.clip("death2", 2.0, death2, False, trail(False, stiff=0.3))
    m.clip("death3", 2.4, death3, False, trail(False, stiff=0.3))
