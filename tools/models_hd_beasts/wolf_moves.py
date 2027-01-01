"""How the wolf moves: a rotary gallop with two moments in the air, a lunge that shakes what it has caught."""
import math

from mathutils import Vector

from beasts_gait import LIMBS, Legs, lay, stepping, turn
from model import ease, hang, settle, tear, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    legs = Legs(m, {
        "F.L": ("legF.L", "foreF.L", "pawF.L", rest["pawF.L"] + Vector((0.075, 0, -rest["pawF.L"].z)), (-1, 0.15, 0.2)),
        "F.R": ("legF.R", "foreF.R", "pawF.R", rest["pawF.R"] + Vector((0.075, 0, -rest["pawF.R"].z)), (-1, -0.15, 0.2)),
        "B.L": ("legB.L", "shinB.L", "pawB.L", rest["pawB.L"] + Vector((0.11, 0, -rest["pawB.L"].z)), (1, 0.3, 0.1)),
        "B.R": ("legB.R", "shinB.R", "pawB.R", rest["pawB.R"] + Vector((0.11, 0, -rest["pawB.R"].z)), (1, -0.3, 0.1))})

    def trail(loop, wind=(0, 0, 0), stiff=1.0, floor=0.03):
        def after(poses, seconds):
            hang(poses, seconds, [("tail", rest["tail2"]), ("tail2", rest["tail3"]), ("tail3", rest["tail3"] + Vector((-0.18, 0, -0.04)))], loop, stiff=150 * stiff, damp=9, weight=3, wind=wind, limit=60, floor=floor)
            hang(poses, seconds, [("mane", rest["mane"] + Vector((-0.2, 0, 0.1))), ("mane2", rest["mane2"] + Vector((-0.2, 0, 0.1)))], loop, stiff=420, damp=14, weight=0, wind=wind, limit=16)
            hang(poses, seconds, [(f"ear.{s}", rest[f"ear.{s}"] + Vector((-0.06, 0.05 if s == "L" else -0.05, 0.16))) for s in "LR"], loop, stiff=900, damp=24, weight=0, wind=wind, limit=35)
        return after

    def breathe(p, k):
        p.size("chest", (1, 1 + 0.022 * k, 1 + 0.014 * k))

    def idle(p, t):
        b = wave(t, 3)
        look = ease(t, (0, 0), (0.10, 0), (0.17, 30), (0.38, 34), (0.46, -8), (0.52, -30), (0.74, -26), (0.84, 0), (1, 0))
        sniff = ease(t, (0.18, 0), (0.24, 1), (0.36, 1), (0.42, 0)) * (0.6 + 0.4 * abs(math.sin(t * 110)))
        shift = wave(t, 1, 0.1)
        p.move("body", 0.01 * shift, 0.008 * wave(t, 1), -0.022 - 0.004 * b)
        p.turn("body", y=0.8 * b, x=1.4 * wave(t, 1), z=2 * shift)
        p.turn("chest", y=2, z=look * 0.10)
        breathe(p, b)
        p.turn("neck", y=9 + 1.5 * b, z=look * 0.35)
        p.turn("head", y=-4 - 5 * sniff - 1.5 * b, z=look * 0.55, x=look * 0.10)
        p.turn("jaw", y=3 + 5 * max(b, 0) + 3 * sniff)
        for s, q in (("L", 0.27), ("R", 0.63)):
            f = settle(t * 5, q * 5, 26, 4, 7)
            p.turn(f"ear.{s}", z=(f + look * 0.3), y=-abs(f) * 0.4)
        p.turn("tail", z=16 * wave(t, 2), y=-4)
        legs.stand(p, FL=dict(x=0.025), FR=dict(x=-0.035), BL=dict(x=-0.05), BR=dict(x=0.03))

    STANCE, STRIDE = 0.26, 1.78

    def walk(p, t):
        tr = STRIDE * STANCE
        flex = math.cos(2 * math.pi * (t - 0.86))      # 1 gathered under itself, -1 stretched
        air = math.sin(2 * math.pi * (t * 2 - 0.36))
        p.move("body", 0.02 * flex, 0, -0.060 + 0.045 * air + 0.015 * flex)
        p.turn("body", y=-15 * flex + 5 * math.sin(2 * math.pi * (t - 0.55)), x=2.5 * wave(t, 1, 0.2))
        p.turn("chest", y=27 * flex)
        p.move("chest", -0.025 * flex, 0, 0.012 * flex)
        p.turn("ribs", y=-6 * flex)
        p.turn("neck", y=22 - 12 * flex)
        p.turn("head", y=-18 - 1 * flex + 4 * air)
        p.turn("jaw", y=16 + 5 * air)
        p.turn("tail", y=-14 - 10 * flex)
        for s in "LR":
            p.turn(f"ear.{s}", y=-30)
        kw = dict(travel=tr, stance=STANCE)
        legs.set(p, "B.R", **stepping(t, 0.00, lift=0.19, fold=66, early=0.09, **kw))
        legs.set(p, "B.L", **stepping(t, 0.10, lift=0.19, fold=66, early=0.09, **kw))
        legs.set(p, "F.R", **stepping(t, 0.44, lift=0.22, fold=100, early=0.10, **kw))
        legs.set(p, "F.L", **stepping(t, 0.55, lift=0.22, fold=100, early=0.10, **kw))

    def attack(p, t):
        s = t * 0.5
        back = ease(s, (0, 0), (0.085, 1, "out"), (0.165, 0, "in"))
        out = ease(s, (0.07, 0), (0.17, 1, "in"), (0.27, 0.86), (0.5, 0))
        bite = ease(s, (0, 0), (0.10, 1), (0.145, 1), (0.175, 0, "in"))
        rip = settle(s, 0.18, 1, 6.5, 9)
        p.move("body", -0.07 * back + 0.17 * out, 0, -0.07 * back + 0.02 * out - 0.02)
        p.turn("body", y=7 * back - 9 * out, z=4 * rip)
        p.turn("chest", y=4 * back - 5 * out, z=9 * rip)
        p.turn("neck", y=-18 * back + 30 * out, z=14 * rip)
        p.turn("head", y=-14 * back - 22 * bite - 6 * out, z=16 * rip, x=26 * rip + 14 * out)
        p.turn("jaw", y=3 + 44 * bite)
        for q in "LR":
            p.turn(f"ear.{q}", y=-32 * max(back, out))
        p.turn("tail", y=-20 * out + 10 * back)
        hop = max(0, math.sin(math.pi * min(max((s - 0.09) / 0.12, 0), 1)))
        hop2 = max(0, math.sin(math.pi * min(max((s - 0.33) / 0.14, 0), 1)))
        fwd = ease(s, (0.09, 0), (0.2, 1), (0.34, 1), (0.47, 0))
        legs.set(p, "F.L", x=0.20 * fwd, z=0.13 * hop + 0.04 * hop2, pitch=30 * hop - 12 * hop)
        legs.set(p, "F.R", x=0.13 * fwd, z=0.09 * hop + 0.03 * hop2, pitch=40 * hop)
        legs.set(p, "B.L", x=-0.04, pitch=20 * out)
        legs.set(p, "B.R", x=0.04, pitch=28 * out)

    def attack2(p, t):
        """The other blow: he rears, and a paw rakes down across whom he has before him."""
        s = t * 0.5
        rear = ease(s, (0, 0), (0.095, 1, "out"), (0.165, -0.25, "in"), (0.28, -0.12), (0.5, 0))
        rake = ease(s, (0.085, 0), (0.185, 1, "in"), (0.27, 1), (0.47, 0))
        up = ease(s, (0, 0), (0.095, 1, "out"), (0.16, 0.55, "in"), (0.20, 0), (0.33, 0), (0.40, 0.25), (0.47, 0))
        back = ease(s, (0, 0), (0.095, 1, "out"), (0.17, 0))
        jar = settle(s, 0.18, 1, 6, 10)
        p.move("body", -0.03 * back + 0.10 * rake, -0.03 * rake, 0.045 * max(rear, 0) - 0.05 * rake - 0.015)
        p.turn("body", y=-27 * rear + 3 * jar, z=-10 * rake + 8 * back)
        p.turn("chest", y=-8 * rear, z=-16 * rake + 14 * back, x=-10 * back + 12 * rake)
        p.turn("neck", y=14 * max(rear, 0) + 14 * rake, z=14 * rake - 10 * back)
        p.turn("head", y=8 * max(rear, 0) - 12 * rake, z=12 * rake - 8 * back, x=-12 * rake + 8 * jar)
        p.turn("jaw", y=8 + 22 * ease(s, (0, 0), (0.1, 1), (0.25, 1), (0.42, 0)))
        for q in "LR":
            p.turn(f"ear.{q}", y=-34 * max(back, rake))
        p.turn("tail", y=-16 * back, z=18 * rake)
        legs.set(p, "F.L", x=0.20 * rake + 0.06 * back, y=0.10 * back - 0.17 * rake, z=0.42 * up, pitch=-46 * back + 24 * up * rake, yaw=-26 * rake)
        legs.set(p, "F.R", x=0.05 * rake, z=0.05 * max(rear, 0), pitch=14 * max(rear, 0))
        legs.set(p, "B.L", x=-0.05, pitch=10 * rake)
        legs.set(p, "B.R", x=0.05, pitch=18 * rake)

    def born(p, t):
        """Wet from the egg: he gets up, and a shake runs through him from the nose to the tail."""
        s = t * 1.5
        low = ease(s, (0, 1), (0.34, 0))
        k = lambda d: ease(s, (0.32 + d, 0), (0.46 + d, 1), (0.92 + d, 0.8), (1.14 + d, 0))
        w = lambda d: math.sin(2 * math.pi * 7.5 * (s - d))
        p.move("body", 0, 0.012 * k(0.1) * w(0.1), -0.14 * low - 0.03 * k(0.1) - 0.02)
        p.turn("body", x=13 * k(0.16) * w(0.16), y=6 * low)
        p.turn("chest", x=15 * k(0.08) * w(0.08), z=5 * k(0.08) * w(0.1))
        p.turn("neck", y=34 * low + 14 * k(0), x=14 * k(0.03) * w(0.03))
        p.turn("head", x=34 * k(0) * w(0), y=10 * low + 8 * k(0))
        p.turn("jaw", y=6 * k(0))
        p.turn("tail", z=40 * k(0.26) * w(0.26), y=-12 * k(0.26))
        for q, f in (("L", 1), ("R", -1)):
            p.turn(f"ear.{q}", y=-22 * k(0) + 24 * low, x=26 * k(0) * w(0.04))
        legs.stand(p, FL=dict(x=0.03, y=0.035 * k(0)), FR=dict(x=-0.02, y=-0.035 * k(0)), BL=dict(x=-0.04, y=0.03 * k(0.1)), BR=dict(x=0.03, y=-0.03 * k(0.1)))

    def limp(p, k, tw=0.0, order=(1, 0.6, 1, 0.7)):
        """Legs of a dead thing, k how dead."""
        for (a, b, c), j in zip((("legF.L", "foreF.L", "pawF.L"), ("legF.R", "foreF.R", "pawF.R"), ("legB.L", "shinB.L", "pawB.L"), ("legB.R", "shinB.R", "pawB.R")), order):
            f = 1 if "F" in a else -1
            p.turn(a, y=(-26 * j * f + 6 * tw) * k)
            p.turn(b, y=(34 * j * f + 14 * tw) * k)
            p.turn(c, y=42 * j * k)

    def death(p, t):
        """The forelegs go, he ploughs on over his chin and rolls to the side."""
        s = t * 1.1
        kn = ease(s, (0, 0), (0.16, 1), (0.5, 1), (0.8, 0.3))
        roll = ease(s, (0.16, 0), (0.50, 1, "in"), (0.58, 0.93), (0.68, 1))
        slide = ease(s, (0, 0), (0.62, 1, "out"))
        tw = settle(s, 0.6, 1, 4.5, 5)
        lay(p, 86 * roll, 0.5, 0.185, 0.06 * roll, 0.20 * slide, 16 * roll)
        p.turn("body", y=17 * kn * (1 - roll * 0.8))
        p.move("body", 0, 0, -0.13 * kn * (1 - roll))
        p.turn("chest", y=8 * kn - 10 * roll, z=-6 * roll)
        p.turn("neck", y=-20 * kn + 22 * roll, z=-12 * roll + 5 * tw)
        p.turn("head", y=-14 * kn + 20 * roll, z=-10 * roll, x=-10 * roll)
        p.turn("jaw", y=26 * ease(s, (0, 0), (0.1, 1), (0.4, 0.4), (0.7, 0.8), (1.1, 0.62)))
        limp(p, max(kn * 0.8, roll), tw)
        for q in "LR":
            p.turn(f"ear.{q}", y=-24 * kn)

    torn = {}

    def death2(p, t):
        """Blown apart: flung up and over, the ribs and the jaw fly each their own way."""
        s = t * 1.5
        up = math.sin(math.pi * min(s / 0.62, 1))
        roll = ease(s, (0, 0), (0.62, 1, "line"), (0.80, 0.93), (1.0, 0.96))
        go = ease(s, (0, 0), (0.75, 1, "out"))
        kick = settle(s, 0.62, 1, 3.4, 4)
        flop = 0.05 * max(0, math.sin(math.pi * min(max((s - 0.62) / 0.18, 0), 1)))
        lay(p, -270 * roll, 0.5, 0.185, -0.30 * go, -0.38 * go, -70 * go, 0.62 * up + flop)
        p.turn("body", y=-16 * up, z=14 * up)
        p.turn("chest", y=-20 * up + 4 * kick, z=16 * up - 8 * roll)
        p.turn("neck", y=-28 * up + 20 * roll, z=20 * up - 10 * roll)
        p.turn("head", y=-20 * up + 14 * roll, x=16 * up)
        limp(p, 0.95 * ease(s, (0, 0), (0.12, 1)), 1.4 * kick + 2.2 * math.sin(s * 19) * up, (0.4, 1.2, 0.7, 0.3))
        for q in "LR":
            p.turn(f"ear.{q}", y=-24)
        flat = lambda k: turn(x=k * 74, z=40 * k)
        tear(p, s, torn, [("jaw", (1.5, 0.5, 2.8), (260, -520, 200), 0.05, turn(x=168, z=60)),
                          ("rib0.L", (0.8, 1.6, 3.2), (420, 200, 260), 0.05, flat(1)), ("rib1.L", (-0.5, 1.9, 2.6), (300, 420, 200), 0.05, flat(1)),
                          ("rib2.L", (-1.7, 1.0, 3.0), (360, 260, 420), 0.05, flat(1)), ("rib3.L", (-1.3, 1.7, 2.0), (520, 100, 300), 0.05, flat(1)),
                          ("rib0.R", (1.2, -1.2, 2.7), (-380, 300, -260), 0.05, flat(-1)), ("rib2.R", (-1.0, -1.8, 3.3), (-300, 380, -330), 0.05, flat(-1)),
                          ("rib3.R", (-2.0, -0.8, 2.3), (-460, 180, -240), 0.05, flat(-1))])

    def death3(p, t):
        """Burnt: bucks and snaps at the fire on its back, throws itself down, rolls, and curls up small."""
        s = t * 1.8
        mad = ease(s, (0, 0), (0.07, 1), (0.62, 1), (0.85, 0))
        down = ease(s, (0.55, 0), (0.88, 1, "in"))
        over = ease(s, (0.55, 0), (0.88, 86), (1.10, 128), (1.34, 80), (1.8, 86))
        k = ease(s, (1.0, 0), (1.7, 1))
        buck = math.sin(s * 21)
        tw = math.sin(s * 34) * down * (1 - k)
        lay(p, over, 0.5, 0.185, 0.10 * down, 0.10 * math.sin(s * 6) * mad, 150 * ease(s, (0, 0), (0.75, 1, "line")), 0.10 * max(0, buck) * mad)
        p.turn("body", y=16 * buck * mad + 12 * k)
        p.turn("chest", y=-14 * buck * mad + 20 * k, z=20 * math.sin(s * 13) * mad)
        p.turn("neck", y=-22 * mad + 34 * k, z=34 * math.sin(s * 13 + 0.5) * mad)
        p.turn("head", y=-12 * mad + 30 * k, z=30 * math.sin(s * 17) * mad)
        p.turn("jaw", y=(14 + 18 * abs(math.sin(s * 24))) * mad + 14 * k)
        w = 1 - down
        for (a_, b_, c_), ph in zip(LIMBS, (0.0, 1.9, 3.6, 5.2)):
            f = 1 if "F" in a_ else -1
            u = math.sin(s * 24 + ph)
            p.turn(a_, y=24 * u * mad * w + (-52 * f) * k + 9 * tw)
            p.turn(b_, y=-16 * u * mad * w + 86 * f * k + 14 * tw)
            p.turn(c_, y=16 * abs(u) * mad * w + 40 * k)
        for q in "LR":
            p.turn(f"ear.{q}", y=-30)
        p.turn("tail", y=34 * k)

    m.info["stride"] = STRIDE
    m.clip("idle", 5.0, idle, True, trail(True))
    m.clip("walk", STRIDE / 4.13, walk, True, trail(True, (-5, 0, 0)))
    m.clip("attack", 0.5, attack, False, trail(False), hit=0.17)
    m.clip("attack2", 0.5, attack2, False, trail(False), hit=0.17)
    m.clip("born", 1.5, born, False, trail(False))
    m.info["look"] = {"neck": 0.40, "head": 0.55}
    m.clip("death", 1.1, death, False, trail(False, stiff=0.3))
    m.clip("death2", 1.5, death2, False, trail(False, stiff=0.3))
    m.clip("death3", 1.8, death3, False, trail(False, stiff=0.3))
