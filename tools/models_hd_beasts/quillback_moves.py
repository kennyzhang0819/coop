"""How the Quillback moves: a rolling trot, the fan always a moment late; a volley that throws it back on its haunches."""
import math

from mathutils import Vector

from beasts_gait import lay, limp, quadruped, stepping
from model import ease, hang, settle, wave


def clips(m):
    legs, rest = quadruped(m, 0.12, 0.18)

    def trail(loop, stiff=1.0):
        def after(poses, seconds):
            for b, k in (("fan0", 520), ("fan1", 430), ("fan2", 360), ("shot", 430)):
                hang(poses, seconds, [(b, rest[b] + Vector((-0.12, 0, 0.42)))], loop, stiff=k * stiff, damp=13, weight=0, limit=22)
            hang(poses, seconds, [(f"ear.{s}", rest[f"ear.{s}"] + Vector((-0.05, 0.05 if s == "L" else -0.05, 0.1))) for s in "LR"], loop, stiff=900, damp=22, weight=0, limit=30)
        return after

    def bristle(p, k):
        """k over 0 lays the quills flat, under 0 raises them."""
        for b, f in (("fan0", 1.0), ("fan1", 1.0), ("fan2", 0.8), ("shot", 1.0)):
            p.turn(b, y=-k * f)

    def idle(p, t):
        b = wave(t, 3)
        look = ease(t, (0, 0), (0.08, 0), (0.16, -24), (0.34, -28), (0.42, 0), (0.55, 22), (0.72, 24), (0.82, 0), (1, 0))
        sniff = ease(t, (0.42, 0), (0.47, 1), (0.66, 1), (0.72, 0))
        p.move("body", 0.008 * wave(t, 1), 0.012 * wave(t, 1, 0.1), -0.02 - 0.005 * b)
        p.turn("body", x=1.6 * wave(t, 1, 0.1), y=0.6 * b)
        p.size("chest", (1, 1 + 0.018 * b, 1 + 0.014 * b))
        p.turn("chest", z=look * 0.12)
        p.turn("head", z=look * 0.8, y=5 + 9 * sniff + 1.5 * b + 2.5 * sniff * math.sin(t * 120))
        p.turn("jaw", y=2 + 3 * max(0, b) + 4 * sniff * abs(math.sin(t * 60)))
        rattle = ease(t, (0.76, 0), (0.80, 1), (0.88, 1), (0.95, 0))
        bristle(p, 3 * b - 9 * rattle)
        for b_, ph in (("fan0", 0), ("fan1", 0.3), ("fan2", 0.6), ("shot", 0.5)):
            p.turn(b_, x=2.6 * rattle * math.sin(t * 190 + ph * 6))
        for s, q in (("L", 0.3), ("R", 0.55)):
            p.turn(f"ear.{s}", z=settle(t * 5, q * 5, 22, 4, 7))
        legs.stand(p, FL=dict(x=0.03), FR=dict(x=-0.03), BL=dict(x=-0.035), BR=dict(x=0.03))

    STANCE, STRIDE = 0.40, 1.16

    def walk(p, t):
        two = wave(t, 2, -0.02)
        p.move("body", 0, 0.022 * wave(t, 1, 0.02), -0.035 + 0.026 * two)
        p.turn("body", x=6.0 * wave(t, 1, 0.05), y=2.2 * wave(t, 2, 0.2), z=3.5 * wave(t, 1, 0.25))
        p.turn("chest", z=-6 * wave(t, 1, 0.25), y=2.5 * wave(t, 2, 0.35))
        p.turn("head", y=8 + 4.5 * wave(t, 2, 0.3), z=3 * wave(t, 1, 0.25), x=-5 * wave(t, 1, 0.05))
        p.turn("jaw", y=5 + 4 * wave(t, 2, 0.4))
        bristle(p, 12)
        kw = dict(travel=STRIDE * STANCE, stance=STANCE, fold=55)
        legs.set(p, "F.L", **stepping(t, 0.02, lift=0.10, early=0.02, **kw))
        legs.set(p, "B.R", **stepping(t, 0.00, lift=0.09, early=0.03, **kw))
        legs.set(p, "F.R", **stepping(t, 0.52, lift=0.10, early=0.02, **kw))
        legs.set(p, "B.L", **stepping(t, 0.50, lift=0.09, early=0.03, **kw))

    def attack(p, t):
        s = t * 0.59
        fire = ease(s, (0, 0), (0.05, 1, "in"), (0.14, 0.75), (0.42, 0))
        kick = ease(s, (0, 0), (0.035, 0), (0.11, 1, "out"), (0.45, 0))
        shiver = settle(s, 0.07, 1, 9, 9)
        p.move("body", -0.085 * kick, 0, -0.055 * kick - 0.02 * fire)
        p.turn("body", y=-5 * kick + 9 * fire * (1 - kick), x=1.6 * shiver)
        p.turn("chest", y=5 * fire)
        p.turn("head", y=17 * fire - 8 * kick, x=3 * shiver)
        p.turn("jaw", y=22 * fire)
        for b, f in (("fan0", 0.55), ("fan1", 0.9), ("fan2", 1.25), ("shot", 0.9)):
            p.turn(b, y=44 * f * fire - 20 * ease(s, (0.10, 0), (0.24, 1), (0.52, 0)), x=3 * shiver)
        gone = ease(s, (0, 1), (0.045, 1), (0.055, 0.02, "line"), (0.26, 0.02), (0.55, 1, "out"))
        p.size("shot", gone)
        for q in "LR":
            p.turn(f"ear.{q}", y=-26 * fire)
        legs.stand(p, FL=dict(x=0.03, pitch=-4 * kick), FR=dict(x=0.02), BL=dict(x=-0.03), BR=dict(x=-0.01))

    def death(p, t):
        """The hind legs go, it sits, sways and falls over, its quills spreading as it does."""
        s = t * 1.3
        sit = ease(s, (0, 0), (0.24, 1), (0.6, 0.7))
        roll = ease(s, (0.30, 0), (0.68, 1, "in"), (0.76, 0.92), (0.86, 1))
        tw = settle(s, 0.78, 1, 4, 5)
        lay(p, 74 * roll, 0.44, 0.30, 0.10 * roll, -0.05 * sit, -14 * roll)
        p.move("body", 0, 0, -0.10 * sit * (1 - roll))
        p.turn("body", y=-15 * sit * (1 - roll))
        p.turn("chest", y=-8 * sit, z=8 * roll)
        p.turn("head", y=-26 * sit + 44 * roll, z=-16 * roll, x=-8 * roll)
        p.turn("jaw", y=26 * ease(s, (0, 0), (0.12, 1), (0.5, 0.4), (0.8, 0.9), (1.3, 0.7)))
        bristle(p, -14 * sit * (1 - roll) + 20 * roll)
        limp(p, max(0.75 * sit, roll), tw, (0.8, 0.5, 1.2, 0.9), (22, 26, 34))

    def death2(p, t):
        """Shot in front: up on the hind legs, over backwards onto the quills, which give way."""
        s = t * 1.3
        rear = ease(s, (0, 0), (0.30, 1, "out"), (0.62, 0.2, "in"))
        fall = ease(s, (0.26, 0), (0.60, 1, "in"), (0.70, 0.93), (0.80, 1))
        tw = settle(s, 0.62, 1, 3.6, 4)
        lay(p, -96 * fall, 0.44, 0.30, -0.12 * fall, -0.16 * rear, 28 * fall, 0.10 * rear)
        p.turn("body", y=-34 * rear)
        p.turn("chest", y=-10 * rear + 6 * tw)
        p.turn("head", y=-24 * rear + 14 * fall, z=20 * fall)
        p.turn("jaw", y=30 * max(rear, 0.7 * fall))
        bristle(p, 26 * fall - 16 * rear)
        limp(p, max(0.6 * rear, fall), 1.4 * tw, (1.1, 0.6, 0.7, 1.0), (24, 30, 36))

    m.info["stride"] = STRIDE
    m.clip("idle", 5.0, idle, True, trail(True))
    m.clip("walk", STRIDE / 3.15, walk, True, trail(True))
    m.clip("attack", 0.59, attack, False, trail(False, 2.0), hit=0.05)
    m.clip("death", 1.3, death, False, trail(False))
    m.clip("death2", 1.3, death2, False, trail(False))
