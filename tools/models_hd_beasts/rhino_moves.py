"""How the Rhino moves: weight first. It charges in a gallop that shakes the ground, and hooks its horn up from below."""
import math

from mathutils import Vector

from beasts_gait import lay, limp, quadruped, stepping, turn
from model import ease, hang, settle, tear, wave


def clips(m):
    legs, rest = quadruped(m, 0.14, 0.17)

    def trail(loop, wind=(-2, 0, 0)):
        def after(poses, seconds):
            hang(poses, seconds, [("flag", rest["flag2"]), ("flag2", rest["flag3"]), ("flag3", rest["flag3"] + Vector((-0.26, 0, -0.03)))], loop, stiff=30, damp=3.2, weight=2.5, wind=wind, limit=70, floor=0.1)
            hang(poses, seconds, [("tail", rest["tail2"]), ("tail2", rest["tail2"] + Vector((-0.22, 0, -0.17)))], loop, stiff=60, damp=6, weight=6, limit=45, floor=0.16)
            hang(poses, seconds, [("mane", rest["mane"] + Vector((-0.1, 0, -0.45)))], loop, stiff=300, damp=11, weight=0, limit=9)
            hang(poses, seconds, [("belly", rest["belly"] + Vector((0, 0, -0.28)))], loop, stiff=260, damp=9, weight=0, limit=9)
            hang(poses, seconds, [(f"ear.{s}", rest[f"ear.{s}"] + Vector((-0.1, 0.17 if s == "L" else -0.17, 0.18))) for s in "LR"], loop, stiff=700, damp=20, weight=0, limit=30)
        return after

    def flap(p, t, k=1.0, n=2):
        for i, b in enumerate(("flag", "flag2", "flag3")):
            p.turn(b, z=(9 + 7 * i) * k * wave(t, n, -0.16 * i), y=4 * k * wave(t, n, 0.1 - 0.2 * i))

    def idle(p, t):
        b = wave(t, 2)
        sway = wave(t, 1)
        toss = ease(t, (0.50, 0), (0.56, -0.45), (0.61, 1), (0.66, 0.7), (0.74, 0))
        p.move("body", 0, 0.018 * sway, -0.018 - 0.006 * b)
        p.turn("body", x=1.3 * sway, y=0.5 * b)
        p.size("chest", (1, 1 + 0.016 * b, 1 + 0.012 * b))
        p.size("belly", (1, 1 + 0.035 * b, 1 + 0.02 * b))
        p.turn("chest", y=-3 * toss)
        p.turn("head", y=5 + 2 * b - 17 * toss, z=9 * wave(t, 1, 0.3) * (1 - abs(toss)), x=6 * toss)
        p.turn("jaw", y=2 + 2.5 * max(0, b) + 13 * max(0, toss))
        p.turn("tail", z=15 * wave(t, 2, 0.1), y=6)
        for s, q in (("L", 0.2), ("R", 0.42), ("L", 0.86)):
            p.turn(f"ear.{s}", x=settle(t * 6, q * 6, 30 if s == "L" else -30, 3, 5))
        flap(p, t, 0.8, 4)
        paw = ease(t, (0.76, 0), (0.80, 1), (0.84, 0.2), (0.87, 1), (0.92, 0))      # scrapes the ground
        legs.stand(p, FL=dict(x=0.03), FR=dict(x=-0.03 - 0.16 * paw * math.sin(t * 60) ** 2, z=0.05 * paw, pitch=22 * paw), BL=dict(x=-0.04), BR=dict(x=0.03))

    STANCE, STRIDE = 0.34, 2.35

    def walk(p, t):
        # hind left, hind right with fore left, fore right: a canter with three beats and one great heave
        a = 2 * math.pi
        heave = math.sin(a * (t - 0.12))
        p.move("body", 0.03 * math.cos(a * t), 0.012 * wave(t, 1, 0.2), -0.075 + 0.060 * math.sin(a * (t - 0.64)) + 0.016 * wave(t, 3, 0.1))
        p.turn("body", y=-6.5 * heave, x=2.8 * wave(t, 1, 0.3), z=2 * wave(t, 1, 0.1))
        p.turn("chest", y=8 * math.sin(a * (t - 0.20)), z=-2 * wave(t, 1, 0.1))
        p.turn("head", y=12 + 7 * math.sin(a * (t - 0.42)), x=-3 * wave(t, 1, 0.3))
        p.turn("jaw", y=8 + 6 * math.sin(a * (t - 0.50)))
        p.turn("tail", y=-20 - 9 * heave, z=5 * wave(t, 1))
        for s in "LR":
            p.turn(f"ear.{s}", y=-22)
        flap(p, t, 0.7, 2)
        kw = dict(travel=STRIDE * STANCE, stance=STANCE, fold=52, push=30)
        legs.set(p, "B.L", **stepping(t, 0.00, lift=0.20, early=0.10, **kw))
        legs.set(p, "B.R", **stepping(t, 0.20, lift=0.20, early=0.08, **kw))
        legs.set(p, "F.L", **stepping(t, 0.27, lift=0.24, early=0.08, **kw))
        legs.set(p, "F.R", **stepping(t, 0.50, lift=0.24, early=0.10, **kw))

    def attack(p, t):
        s = t * 0.61
        low = ease(s, (0, 0), (0.12, 1, "out"), (0.17, 0.9), (0.225, 0, "in"))
        up = ease(s, (0.16, 0), (0.24, 1, "out"), (0.33, 0.72), (0.61, 0))
        shock = settle(s, 0.22, 1, 7, 10)
        p.move("body", -0.08 * low + 0.26 * up, 0, -0.11 * low + 0.03 * up)
        p.turn("body", y=5 * low - 10 * up, z=-4 * low + 5 * up, x=2 * shock)
        p.turn("chest", y=9 * low - 9 * up, z=-5 * low + 6 * up)
        p.turn("head", y=24 * low - 40 * up + 3 * shock, z=-11 * low + 14 * up, x=8 * low - 15 * up)
        p.turn("jaw", y=5 * low + 20 * up)
        p.turn("tail", y=22 * low - 34 * up)
        for q in "LR":
            p.turn(f"ear.{q}", y=-26 * max(low, up))
        flap(p, t, 1.0, 1)
        hop = math.sin(math.pi * min(max((s - 0.15) / 0.13, 0), 1))
        back = math.sin(math.pi * min(max((s - 0.42) / 0.17, 0), 1))
        fwd = ease(s, (0.15, 0), (0.27, 1), (0.42, 1), (0.59, 0))
        legs.set(p, "F.L", x=0.24 * fwd, z=0.22 * hop + 0.05 * back, pitch=24 * hop)
        legs.set(p, "F.R", x=0.14 * fwd, z=0.13 * hop + 0.05 * back, pitch=34 * hop)
        legs.set(p, "B.L", x=-0.05, pitch=20 * up)
        legs.set(p, "B.R", x=0.05, pitch=26 * up)

    def attack2(p, t):
        """The other blow: the horn goes low to one side and mows across all who stand before him."""
        s = t * 0.61
        back = ease(s, (0, 0), (0.13, 1, "out"), (0.235, 0, "in"))
        sweep = ease(s, (0.13, 0), (0.25, 1, "in"), (0.34, 1.08, "out"), (0.61, 0))
        shock = settle(s, 0.23, 1, 6, 9)
        p.move("body", -0.05 * back + 0.13 * sweep, 0.05 * back - 0.07 * sweep, -0.07 * back - 0.05 * sweep)
        p.turn("body", y=3 * back + 3 * sweep, z=12 * back - 15 * sweep, x=-3 * back + 5 * sweep + 1.5 * shock)
        p.turn("chest", y=5 * back + 3 * sweep, z=12 * back - 14 * sweep)
        p.turn("head", y=17 * back + 16 * sweep - 24 * math.sin(math.pi * min(max((s - 0.24) / 0.3, 0), 1)), z=24 * back - 30 * sweep, x=-14 * back + 26 * sweep)
        p.turn("jaw", y=4 * back + 18 * sweep)
        p.turn("tail", y=8, z=-34 * back + 46 * sweep)
        for q in "LR":
            p.turn(f"ear.{q}", y=-26 * max(back, sweep))
        flap(p, t, 1.3, 1)
        hop = math.sin(math.pi * min(max((s - 0.13) / 0.12, 0), 1))
        hop2 = math.sin(math.pi * min(max((s - 0.42) / 0.17, 0), 1))
        fwd = ease(s, (0.13, 0), (0.25, 1), (0.42, 1), (0.59, 0))
        legs.set(p, "F.L", x=0.16 * fwd, y=-0.05 * fwd, z=0.16 * hop + 0.05 * hop2, pitch=24 * hop)
        legs.set(p, "F.R", x=-0.02 * fwd, y=-0.10 * fwd, z=0.05 * hop2, pitch=8 * fwd)
        legs.set(p, "B.L", x=-0.05, pitch=12 * sweep)
        legs.set(p, "B.R", x=0.05, pitch=18 * sweep)

    def born(p, t):
        """He heaves himself up, the rump first, as cattle do, and throws his head."""
        s = t * 2.2
        hind = ease(s, (0.10, 1), (0.70, 0))
        fore = ease(s, (0.55, 1), (1.20, 0))
        toss = ease(s, (1.05, 0), (1.25, -0.5), (1.45, 1), (1.65, 0.7), (2.05, 0))
        sh = ease(s, (1.15, 0), (1.3, 1), (1.7, 0.6), (2.0, 0)) * math.sin(s * 38)
        p.move("body", 0, 0, -0.20 * fore - 0.26 * hind)
        p.turn("body", y=12 * fore * (1 - hind), x=2.5 * sh)
        p.turn("chest", y=5 * fore, x=3 * sh)
        p.turn("head", y=14 * fore - 20 * toss, x=5 * sh, z=6 * math.sin(s * 5) * fore)
        p.turn("jaw", y=3 + 22 * max(0, toss))
        p.turn("tail", y=12 * hind, z=12 * math.sin(s * 7))
        for q, f in (("L", 1), ("R", -1)):
            p.turn(f"ear.{q}", y=20 * fore, x=9 * sh * f)
        flap(p, t, 1, 2)
        for leg, on, x in (("F.L", fore, 0.34), ("F.R", fore, 0.22), ("B.L", hind, 0.26), ("B.R", hind, 0.20)):
            legs.set(p, leg, x=x * on, y=(0.10 if leg[-1] == "L" else -0.10) * on)

    def death(p, t):
        """The knees go first. It ploughs down on its chin, the rump stays up a moment, then the whole hill tips over."""
        s = t * 2.0
        kn = ease(s, (0, 0), (0.34, 1, "in"), (1.1, 1))
        rump = ease(s, (0.45, 0), (0.85, 1, "in"), (0.93, 0.9), (1.0, 1))
        roll = ease(s, (0.75, 0), (1.30, 1, "in"), (1.38, 0.94), (1.46, 1))
        thud = settle(s, 0.34, 1, 5, 7) + settle(s, 1.32, 1.4, 5, 6)
        fade = ease(s, (1.4, 0), (1.9, 1))
        lay(p, 68 * roll, 0.88, 0.52, 0.22 * roll, 0.22 * ease(s, (0, 0), (0.5, 1, "out")), -12 * roll)
        p.move("body", 0, 0, (-0.24 * kn - 0.10 * rump) * (1 - roll))
        p.turn("body", y=15 * kn * (1 - rump) * (1 - roll))
        p.turn("chest", y=6 * kn * (1 - roll), z=-5 * roll)
        p.turn("head", y=-22 * kn + 18 * rump + 2.5 * thud + 6 * fade, z=-12 * roll, x=-10 * roll)
        p.turn("jaw", y=20 * ease(s, (0, 0), (0.2, 1), (0.4, 0.3), (1.3, 1), (2.0, 0.6)))
        p.turn("flag", y=26 * roll)
        flap(p, t, 1 - fade, 3)
        for (a, b_, c), k, d in ((("legF.L", "foreF.L", "pawF.L"), kn, 1), (("legF.R", "foreF.R", "pawF.R"), kn, 0.8), (("legB.L", "shinB.L", "pawB.L"), rump, -1), (("legB.R", "shinB.R", "pawB.R"), rump, -0.7)):
            p.turn(a, y=-44 * k * d)
            p.turn(b_, y=78 * k * d * (1 - 0.4 * roll))
            p.turn(c, y=20 * k * abs(d))

    torn = {}

    def death2(p, t):
        """Blown open: lifted off its feet and thrown on its side, the slates scatter, the great horn breaks off."""
        s = t * 2.0
        up = math.sin(math.pi * min(s / 0.55, 1))
        roll = ease(s, (0, 0), (0.62, 1, "in"), (0.76, 0.93), (0.90, 1))
        thud = settle(s, 0.58, 1, 4.5, 5)
        lay(p, -84 * roll, 0.88, 0.52, -0.30 * roll, -0.35 * ease(s, (0, 0), (0.7, 1, "out")), 24 * roll, 0.34 * up)
        p.turn("body", y=-10 * up)
        p.turn("chest", y=-12 * up + 2.5 * thud, z=-6 * up)
        p.turn("head", y=-30 * up + 14 * roll + 4 * thud, z=16 * roll, x=10 * roll)
        p.turn("jaw", y=26 * max(up, 0.6 * roll))
        limp(p, max(0.7 * up, roll), 1.3 * thud, (1.0, 0.6, 0.35, 0.6), (20, 34, 26))
        flap(p, t, 1 - roll, 3)
        flat = lambda k: turn(x=58 * k, z=30 * k)
        tear(p, s, torn, [("horn", (2.6, 0.9, 3.6), (60, -300, 260), 0.17, turn(x=88, z=35)),
                          ("slate0", (1.0, 1.7, 4.4), (300, 120, 160), 0.06, turn(z=40)), ("slate1", (0.4, -1.9, 5.0), (-260, 200, -120), 0.06, turn(x=180, z=-30)),
                          ("slate2", (-1.4, 1.2, 3.6), (150, -200, 90), 0.10, turn(x=78, z=20)), ("slate3", (-1.9, -1.4, 4.2), (-320, 160, 200), 0.06, turn(z=-50)),
                          ("slate4", (-2.6, 0.5, 3.4), (260, -260, 160), 0.06, turn(x=180)),
                          ("side0.L", (1.4, 2.4, 3.2), (340, 90, 120), 0.10, flat(1)), ("side1.L", (0.1, 2.9, 3.8), (420, 60, -160), 0.10, flat(1)), ("side2.L", (-1.2, 2.5, 3.0), (360, -120, 200), 0.10, flat(1)),
                          ("side1.R", (0.5, -2.6, 3.4), (-380, 100, 140), 0.10, flat(-1)), ("side3.R", (-2.0, -2.0, 3.0), (-300, -140, -200), 0.10, flat(-1))])

    def death3(p, t):
        """Burnt: it swings its head at the fire and stamps, its hind legs give, it sinks on its belly and the head comes down last."""
        s = t * 2.4
        mad = ease(s, (0, 0), (0.10, 1), (0.90, 1), (1.25, 0))
        hind = ease(s, (0.70, 0), (1.10, 1, "in"))
        fore = ease(s, (1.10, 0), (1.50, 1, "in"))
        nod = ease(s, (1.45, 0), (1.95, 1, "in"), (2.05, 0.94), (2.15, 1))
        thud = settle(s, 1.10, 0.7, 5, 7) + settle(s, 1.50, 1, 5, 7)
        sw = math.sin(s * 9)
        p.move("root", 0, 0.05 * sw * mad, 0)
        p.turn("root", z=26 * ease(s, (0, 0), (1.1, 1)))
        p.move("body", 0, 0, -0.30 * hind - 0.19 * fore + 0.03 * abs(math.sin(s * 14)) * mad)
        p.turn("body", y=-13 * hind * (1 - fore) + 0.8 * thud, x=5 * sw * mad + 11 * nod)
        p.turn("chest", y=6 * math.sin(s * 14) * mad, z=9 * sw * mad)
        p.turn("head", y=-16 * mad * (0.6 + 0.4 * math.sin(s * 11)) + 5 * nod, z=24 * math.sin(s * 9 + 0.7) * mad + 16 * nod, x=12 * sw * mad + 12 * nod)
        p.turn("jaw", y=20 * mad * (0.5 + 0.5 * math.sin(s * 11)) + 10 * nod)
        flap(p, t, 1 - nod, 5)
        for q in "LR":
            p.turn(f"ear.{q}", y=-22 * mad - 12 * nod)
        for i, (leg, ph) in enumerate((("F.L", 0.0), ("F.R", 0.5), ("B.L", 0.5), ("B.R", 0.0))):
            on = fore if leg[0] == "F" else hind
            u = max(0, math.sin(2 * math.pi * (s * 2.2 + ph))) * mad * (1 - on)
            out = 1 if leg[-1] == "L" else -1
            legs.set(p, leg, x=(0.42 if leg[0] == "F" else 0.30) * on, y=0.24 * out * on, z=0.15 * u, pitch=26 * u)

    m.info["stride"] = STRIDE
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", STRIDE / 4.13, walk, True, trail(True, (-12, 0, 0)))
    m.clip("attack", 0.61, attack, False, trail(False), hit=0.22)
    m.clip("attack2", 0.61, attack2, False, trail(False), hit=0.22)
    m.clip("born", 2.2, born, False, trail(False))
    m.info["look"] = {"chest": 0.12, "head": 0.55}
    m.clip("death", 2.0, death, False, trail(False, (0, 0, 0)))
    m.clip("death2", 2.0, death2, False, trail(False, (0, 0, 0)))
    m.clip("death3", 2.4, death3, False, trail(False, (-2, 0, 2)))
