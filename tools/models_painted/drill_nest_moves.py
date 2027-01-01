"""The Dart Nest: two eyes that search the sky, each its own half. Then somebody sits down on one of them, and the other has to come and
look."""
import math

from mathutils import Vector

from model import ease, hang, settle, wave


def clips(m):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def stalk(p, q, z=0.0, y=0.0, x=0.0, ez=0.0, ey=0.0, size=1.0):
        d = 1 if q == "L" else -1
        p.turn(f"stalk.{q}", z=z * 0.3, y=y * 0.5, x=x * 0.5)
        p.turn(f"stalkb.{q}", z=z * 0.3, y=y * 0.5, x=x * 0.5)
        p.turn(f"eye.{q}", z=z * 0.6 + ez, y=ey)
        p.size(f"stalk.{q}", (1, 1, size))

    def flutter(p, s, x, y, z, flap, face=0.0):
        p.move("flut", x, y, z)
        p.turn("flut", z=face)
        a = 8 + (32 + 42 * math.sin(2 * math.pi * 5 * s)) * flap + 12 * (1 - flap) * (1 + math.sin(2 * math.pi * 0.5 * s))
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"fl.{q}", x=d * a)

    def idle(p, t):
        s = t * 10.0
        b = wave(t, 3)
        here = ease(s, (3.2, 0), (4.6, 1), (8.2, 1), (9.3, 0))       # the visitor sits
        fly = 1 - ease(s, (4.5, 0), (4.62, 1), (8.1, 1), (8.2, 0))
        r = 1 - here
        flutter(p, s, r * (0.55 * math.cos(4 * math.pi * t + 0.5) + 0.1), r * 0.75 * wave(t, 2), r * (0.30 + 0.12 * wave(t, 6)), fly, 90 * r * wave(t, 2))
        search = (1 - ease(s, (4.4, 0), (4.8, 1), (8.3, 1), (9.2, 0)))
        la = ease(s, (0, 0), (0.5, 35), (1.3, 30), (1.8, -12), (2.8, -16), (3.4, 24), (4.3, 10), (9.0, 0), (10, 0))
        lb = ease(s, (0, 0), (0.8, -38), (2.0, -30), (2.5, 14), (3.3, 10), (4.0, -20), (4.4, -8), (9.2, 0), (10, 0))
        ua = -16 + 9 * wave(t, 2, 0.1)
        ub = -16 + 9 * wave(t, 3, 0.4)
        weight = ease(s, (4.5, 0), (4.62, 1), (4.8, 0.7), (8.1, 0.7), (8.25, -0.3), (8.6, 0))
        come = ease(s, (5.0, 0), (5.7, 1), (7.9, 1), (8.5, 0))      # the other one comes to see
        wonder = math.sin((s - 5.7) * 2.6) * ease(s, (5.7, 0), (6.0, 1), (7.6, 1), (7.9, 0))
        stalk(p, "L", la * search, 6 * weight, 5 * weight, 0, ua * search - 42 * come, 1 - 0.07 * weight)
        stalk(p, "R", lb * search + 18 * come, -6 * come, -26 * come + 7 * wonder, 62 * come, ub * search + 8 * come, 1 + 0.08 * come)
        p.turn("head", z=0.12 * (la + lb) * search + 4 * come, x=7 * come + 3 * wonder, y=2 * b)
        p.turn("neck", y=-2 * b)
        p.size("foot", (1 + 0.010 * b, 1, 1 - 0.008 * b))
        p.turn("shell", x=1.2 * wave(t, 1), y=0.8 * b)
        for q, d in (("L", 1), ("R", -1)):
            p.turn(f"horn.{q}", y=9 * wave(t, 5, 0.2 * d), z=d * 7 * wave(t, 4, 0.3 * d))
        # somebody in there tries a pipe
        k = settle(s, 2.6, 1, 6, 6) * (s > 2.6) * (s < 4) + settle(s, 9.0, 0.7, 6, 7) * (s > 9.0) * (1 - ease(s, (9.5, 0), (10, 1)))
        p.size("pipes", (1, 1, 1 + 0.03 * k))

    def after_(loop):
        def after(poses, seconds):
            hang(poses, seconds, [("ends", rest["ends"] + Vector((0, 0, -0.3)))], loop, stiff=80, damp=7, weight=2, limit=30)
        return after

    def attack(p, t):
        """A volley out of the shell; the eyes are already where it goes."""
        s = t * 0.6
        out = ease(s, (0, 0), (0.05, 1, "line"), (0.13, 0.7), (0.42, 0))
        jar = settle(s, 0.05, 1, 8, 9) * (1 - ease(s, (0.45, 0), (0.6, 1)))
        p.size("pipes", (1 + 0.10 * out, 1 + 0.10 * out, 1 - 0.20 * out + 0.10 * jar))
        p.move("pipes", 0, 0, -0.05 * out)
        p.turn("shell", y=-5 * out + 2 * jar)
        p.size("foot", (1 + 0.05 * out, 1 + 0.03 * out, 1 - 0.10 * out))
        p.turn("head", y=-8 * out)
        for q, d in (("L", 1), ("R", -1)):
            stalk(p, q, -d * 10 * out, -12 * out, 0, 0, -14 * math.sin(math.pi * t), 1 + 0.06 * out)
        f = math.sin(math.pi * t)
        flutter(p, s, 0.65 * f + 0.1, 0.35 * f, 0.30 + 0.25 * f, 1, 60 * f)

    def death(p, t):
        """Eyes in first, then the rest of it; and the shell rolls on its side with everybody in it."""
        s = t * 2.0
        shut = ease(s, (0.02, 0), (0.20, 1, "in"))
        pull = ease(s, (0.15, 0), (0.50, 1, "in"))
        roll = ease(s, (0.55, 0), (1.10, 1, "in"), (1.25, 0.90), (1.42, 1))
        n = max(0.03, 1 - 0.97 * shut)
        for q in "LR":
            stalk(p, q, 0, 0, 0, 0, 0, n)
            p.size(f"eye.{q}", (max(0.25, 1 - 0.75 * shut),) * 3)
        k = max(0.05, 1 - 0.95 * pull)
        p.size("neck", (k, k, k))
        p.move("neck", -0.25 * pull, 0, 0)
        p.size("foot", (1 - 0.25 * pull, 1 - 0.1 * pull, 1 - 0.2 * pull))
        p.turn("shell", x=62 * roll, z=14 * roll)
        p.move("shell", 0, -0.22 * roll, 0.10 * math.sin(math.pi * roll) - 0.10 * roll)
        p.size("pipes", (1, 1, 1 - 0.35 * ease(s, (1.0, 0), (1.4, 1))))
        flutter(p, s, 0.3 * s, 0.3 * math.sin(s * 4), 0.35 * s + 0.15, 1, 80 * s)

    m.clip("idle", 10.0, idle, True, after_(True))
    m.clip("attack", 0.6, attack, False, after_(False), hit=0.05)
    m.clip("death", 2.0, death)
