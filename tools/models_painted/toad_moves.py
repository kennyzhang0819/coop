"""How the Bile Toad moves: long stillness, then all of it at once. He goes by leaps, lands on his hands and folds up behind them."""
import math

from mathutils import Vector

from beasts_gait import LIMBS, lay, quadruped, stepping
from model import ease, settle, wave


def clips(m):
    legs, rest = quadruped(m, 0.10, 0.22)
    for s, y in (("L", 1), ("R", -1)):      # hind knees point up and out
        leg = legs.legs[f"B.{s}"]
        legs.legs[f"B.{s}"] = leg[:4] + ((1, 0.55 * y, 0.35),)
        leg = legs.legs[f"F.{s}"]
        legs.legs[f"F.{s}"] = leg[:4] + ((-0.5, 0.9 * y, 0.1),)

    def throat(p, k):
        """The bellows: 0 hangs slack, 1 as large as his head."""
        p.size("throat", (1 + 0.28 * k, 1 + 0.30 * k, 0.75 + 1.45 * k))
        p.move("throat", 0.055 * k, 0, 0.005 - 0.030 * k)

    def load(p, k):
        """What stands in the crater: 1 full, 0 thrown."""
        p.size("load", (0.35 + 0.65 * min(k, 1.15), 0.35 + 0.65 * min(k, 1.15), max(0.05, k)))

    def squint(p, k):
        """Toads press their eyes into the head to swallow."""
        for s in "LR":
            p.move(f"eye.{s}", -0.01 * k, (-0.02 if s == "L" else 0.02) * k, -0.062 * k)

    def idle(p, t):
        s = t * 5.0
        b = wave(t, 2)
        pulse = 0.14 + 0.14 * max(0.0, math.sin(2 * math.pi * t * 15)) * (1 if s < 3.0 or s > 4.0 else 0.2)
        look = ease(s, (0, 0), (0.5, 0), (0.75, 15), (2.0, 17), (2.3, -12), (2.95, -14), (3.1, 0), (5, 0))
        snap = ease(s, (3.0, 0), (3.10, -0.5), (3.18, 1, "in"), (3.30, 0.9), (3.42, 0))      # a fly. it was a fly.
        gulp = ease(s, (3.5, 0), (3.62, 1), (3.80, 1), (3.95, 0)) + 0.7 * ease(s, (4.05, 0), (4.15, 1), (4.3, 0))
        p.move("body", 0.035 * snap, 0, -0.012 + 0.006 * b)
        p.turn("body", y=-3 * max(snap, 0) + 0.8 * b, x=0.8 * wave(t, 1))
        p.size("body", (1, 1 + 0.014 * b, 1 + 0.016 * b))
        p.turn("head", z=look, y=-12 * snap + 7 * gulp + 1.5 * b, x=look * 0.3)
        p.turn("jaw", y=1 + 34 * max(0, snap))
        throat(p, pulse + 0.35 * gulp)
        squint(p, gulp + 0.9 * ease(s, (1.5, 0), (1.56, 1), (1.62, 0)))
        load(p, 1 + 0.10 * wave(t, 5) + 0.05 * wave(t, 13))
        legs.stand(p, FL=dict(x=0.02), FR=dict(x=-0.02))

    STRIDE, ST = 1.62, 0.34

    def walk(p, t):
        """Hind feet drive from 0 to 0.34; he flies; hands catch him at 0.70, and the hind feet swing through beside them."""
        fly = math.sin(math.pi * min(max((t - 0.20) / 0.62, 0), 1))
        land = ease(t, (0, 0.8), (0.10, 1), (0.30, 0), (0.74, 0), (0.92, 0.8), (1, 0.8))
        push = ease(t, (0.05, 0), (0.30, 1), (0.50, 0.3), (0.68, 0))
        p.move("body", 0.03 * push, 0, 0.215 * fly - 0.085 * land)
        p.turn("body", y=-17 * push + 15 * ease(t, (0.45, 0), (0.72, 1), (0.95, 0)))
        p.turn("head", y=10 * push - 11 * ease(t, (0.5, 0), (0.75, 1), (1, 0)))
        p.turn("jaw", y=2 + 9 * ease(t, (0.68, 0), (0.80, 1), (0.95, 0)))
        throat(p, 0.10 + 0.42 * ease(t, (0, 0.6), (0.15, 0), (0.70, 0), (0.88, 1), (1, 0.6)))
        squint(p, 0.8 * ease(t, (0.66, 0), (0.76, 1), (0.95, 0)))
        slosh = ease(t, (0, 0.5), (0.20, 1), (0.50, -1), (0.85, 0.3), (1, 0.5))
        load(p, 1 - 0.28 * slosh)
        kw = dict(travel=STRIDE * ST, stance=ST)
        for s, d in (("L", 1), ("R", -1)):
            f = stepping(t, 0.0, lift=0.20, fold=58, push=62, early=0.10, **kw)
            f["x"] *= 0.94
            legs.set(p, f"B.{s}", y=0.05 * d * (f["z"] > 0.02), **f)
            f = stepping(t, 0.68, lift=0.16, fold=46, push=36, early=-0.02, **kw)
            legs.set(p, f"F.{s}", y=0.03 * d * (f["z"] > 0.02), **f)

    def heave(p, s, at, big):
        """Breathes in with the throat, squats; the throat goes flat and the crater throws."""
        draw = ease(s, (0, 0), (at * 0.72, 1, "out"), (at * 0.86, 1), (at, 0, "in"))
        out = ease(s, (at * 0.86, 0), (at, 1, "in"), (at + 0.10, 0.8), (at + 0.45, 0))
        jar = settle(s, at, 1, 5.5, 7)
        p.move("body", -0.035 * draw + 0.02 * out, 0, (-0.085 * draw + 0.045 * out - 0.035 * jar) * big)
        p.turn("body", y=(-5 * draw + 9 * out + 2 * jar) * big)
        p.size("body", (1 - 0.03 * draw, 1 + 0.07 * draw * big - 0.05 * out, 1 + 0.06 * draw * big - 0.07 * out))
        p.turn("head", y=(6 * draw - 12 * out) * big)
        p.turn("jaw", y=3 + 10 * out * big)
        throat(p, (1.0 * draw) * (0.55 + 0.45 * big))
        squint(p, out)
        load(p, ease(s, (0, 1), (at * 0.8, 1.55), (at * 0.97, 1.9), (at, 0.05, "line"), (at + 0.15, 0.05), (at + 0.62, 1, "out")))
        legs.stand(p, FL=dict(x=0.03 * big, pitch=5 * out), FR=dict(x=-0.01, pitch=5 * out))

    def attack(p, t):
        heave(p, t * 0.85, 0.22, 0.7)

    def attack2(p, t):
        heave(p, t * 0.85, 0.22, 0.85)
        s = t * 0.85
        k = ease(s, (0, 0), (0.17, 1, "out"), (0.24, -0.8, "in"), (0.7, 0))
        p.turn("body", x=8 * k, z=-5 * k)
        p.turn("head", x=-8 * k, z=6 * k)

    def bile(p, t):
        """The great one: he stands up on his hands, blows himself up, and it goes out of him like a cork."""
        s = t * 1.15
        heave(p, s, 0.30, 1.45)
        up = ease(s, (0, 0), (0.24, 1, "out"), (0.31, -0.3, "in"), (0.55, 0))
        p.move("body", 0, 0, 0.13 * max(up, 0))
        p.turn("body", y=-15 * max(up, 0))
        shake = math.sin(s * 70) * ease(s, (0.10, 0), (0.24, 1), (0.30, 0))
        p.turn("body", x=2.4 * shake)
        # his feet stay where they are
        legs.stand(p, FL=dict(x=0.03, pitch=8 * max(up, 0)), FR=dict(x=-0.01, pitch=8 * max(up, 0)))

    def born(p, t):
        """Folds himself out of a lump, tries his voice, and it frightens him."""
        s = t * 1.7
        low = ease(s, (0, 1), (0.55, 0))
        croak = ease(s, (0.55, 0), (0.80, 1, "out"), (1.05, 1), (1.13, 0, "in"))
        start = max(0.0, math.sin(math.pi * min(max((s - 1.13) / 0.24, 0), 1)))
        jar = settle(s, 1.37, 1, 5, 7)
        p.move("body", 0, 0, -0.17 * low + 0.10 * start - 0.03 * jar)
        p.turn("body", x=5 * low * math.sin(s * 14), y=-9 * croak)
        p.size("body", (1, 1 + 0.05 * croak, 1 + 0.05 * croak))
        p.turn("head", y=12 * low - 8 * croak + 6 * start)
        p.turn("jaw", y=4 * croak + 12 * start)
        throat(p, 1.15 * croak)
        squint(p, max(low, ease(s, (1.12, 0), (1.2, 1), (1.45, 0))))
        load(p, 1 - 0.7 * low + 0.3 * croak)
        for leg in legs.legs:
            d = 1 if leg[-1] == "L" else -1
            legs.set(p, leg, x=(-0.10 if leg[0] == "F" else 0.05) * low, y=-0.09 * d * low, z=0.04 * start, pitch=20 * start)

    def flop(p, k, s, tw):
        """All four from under him."""
        for i, (a, b, c) in enumerate(LIMBS):
            d = 1 if a[-1] == "L" else -1
            fore = "F" in a
            u = math.sin(s * 17 + i * 2.1) * tw
            p.turn(a, x=d * (24 if fore else 12) * k + 6 * u, z=d * (26 if fore else -24) * k + 8 * u)
            p.turn(b, z=d * (20 if fore else -46) * k, x=d * 16 * k + 8 * u)
            p.turn(c, y=14 * k)

    def death(p, t):
        """His breath leaves him, all he ever held."""
        s = t * 1.7
        gasp = ease(s, (0, 0), (0.22, 1, "out"), (0.40, 0, "in"))
        k = ease(s, (0.26, 0), (0.62, 1, "in"), (1.7, 1))
        tw = settle(s, 0.62, 1, 5, 6)
        sag = ease(s, (0.6, 0), (1.5, 1))
        p.move("body", 0, 0, 0.06 * gasp - 0.165 * k + 0.008 * tw)
        p.turn("body", y=-13 * gasp + 2 * tw, x=-7 * k, z=8 * k)
        p.size("body", (1 + 0.05 * k, 1 + 0.08 * gasp + 0.10 * k + 0.05 * sag, 1 + 0.10 * gasp - 0.16 * k - 0.12 * sag))
        p.turn("head", y=-16 * gasp + 9 * k, z=-10 * k)
        p.turn("jaw", y=26 * gasp + 5 * k)
        throat(p, 0.9 * gasp)
        squint(p, k)
        load(p, 1 + 0.5 * gasp - 0.9 * sag)
        flop(p, k, s, ease(s, (0.5, 0), (0.6, 1), (1.2, 0)))

    def death2(p, t):
        """Thrown on his back; the legs of a frog go on for a while."""
        s = t * 1.9
        over = ease(s, (0, 0), (0.50, 1, "line"), (1.9, 1))
        up = math.sin(math.pi * min(s / 0.50, 1))
        jar = settle(s, 0.50, 1, 4.5, 6)
        kick = ease(s, (0.5, 0), (0.6, 1), (1.5, 0))
        a = -180 * over
        r = math.radians(a)
        p.turn("root", x=a + 5 * jar, z=-35 * over)
        p.move("root", -0.25 * over, 0.38 * math.sin(r), 0.38 + 0.50 * up - 0.38 * math.cos(r) - 0.06 * over + 0.02 * abs(jar))
        p.turn("head", y=-14 * up + 10 * over)
        p.turn("jaw", y=24 * max(up, 0.5 * over))
        throat(p, 0.5 * up + 0.25 * kick * max(0, math.sin(s * 16)))
        squint(p, over)
        load(p, ease(s, (0, 1), (0.12, 1.6), (0.18, 0.05, "line")))
        for i, (x, b, c) in enumerate(LIMBS):
            d = 1 if x[-1] == "L" else -1
            u = math.sin(s * 13 + i * 2.6) * kick
            fore = "F" in x
            p.turn(x, z=d * (18 if fore else -30) * over + 16 * u * d, x=d * 12 * over)
            p.turn(b, z=d * (10 if fore else -50) * over * (1 - 0.4 * abs(u)) + 24 * u * d)

    def death3(p, t):
        """Burnt: he boils over, pit by pit, blind with it, and dries out flat."""
        s = t * 2.0
        mad = ease(s, (0, 0), (0.08, 1), (0.95, 1), (1.15, 0))
        k = ease(s, (0.85, 0), (1.20, 1, "in"))
        dry = ease(s, (1.1, 0), (1.9, 1))
        hop = abs(math.sin(s * 8.5)) * mad
        p.turn("root", z=-70 * math.sin(s * 3.1) * mad - 30 * k)
        p.move("body", 0, 0, 0.13 * hop - 0.175 * k)
        p.turn("body", x=9 * math.sin(s * 17) * mad, y=-9 * hop)
        p.size("body", (1 - 0.05 * dry, 1 + 0.10 * mad - 0.08 * dry, 1 + 0.10 * mad - 0.34 * dry))
        p.turn("head", y=-14 * mad + 10 * k, z=16 * math.sin(s * 13) * mad)
        p.turn("jaw", y=20 * mad * (0.5 + 0.5 * math.sin(s * 21)) + 14 * dry)
        throat(p, 0.7 * mad * (0.5 + 0.5 * math.sin(s * 15)) - 0.2 * dry)
        squint(p, max(mad, k))
        load(p, 1 + 0.9 * mad * abs(math.sin(s * 11)) - 0.95 * k)
        w = 1 - k
        for i, leg in enumerate(legs.legs):
            legs.set(p, leg, z=0.11 * hop * w, x=0.03 * math.sin(s * 17 + i) * mad, pitch=18 * hop * w, y=(0.10 if leg[-1] == "L" else -0.10) * k)

    m.info["stride"] = STRIDE
    m.info["look"] = {"head": 0.5}
    m.clip("idle", 5.0, idle, True)
    m.clip("walk", STRIDE / 3.85, walk, True)
    m.clip("attack", 0.85, attack, False, hit=0.22)
    m.clip("attack2", 0.85, attack2, False, hit=0.22)
    m.clip("bile", 1.15, bile, False, hit=0.30)
    m.clip("born", 1.7, born, False)
    m.clip("death", 1.7, death, False)
    m.clip("death2", 1.9, death2, False)
    m.clip("death3", 2.0, death3, False)
