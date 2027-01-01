"""How the Howitzer moves: a body on springs over treads that hold the ground, and a siege in clear steps."""
import math

import numpy as np
from mathutils import Matrix, Vector

from model import ease, hang, settle, tear, wave

CORNERS = [(n, s, sx, q) for n, sx in (("F", 1), ("B", -1)) for s, q in (("L", 1), ("R", -1))]


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    import howitzer as H
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def trail(loop, wind=(0, 0, 0)):
        def after(poses, seconds):
            hang(poses, seconds, [("mast", rest["mast"] + Vector((-0.02, 0, 0.4)))], loop, stiff=260, damp=3, weight=0, wind=wind, limit=35)
            hang(poses, seconds, [(f"slip.{s}", rest[f"slip.{s}"] + Vector((0, 0, -0.2))) for s in "LR"], loop, stiff=60, damp=5, weight=6, wind=wind, limit=50)
            hang(poses, seconds, [(f"skirt.{s}", rest[f"skirt.{s}"] + Vector((0, 0, -0.2))) for s in "LR"], loop, stiff=700, damp=12, weight=0, limit=7)
        return after

    def sieged(p, s):
        """s: seconds of the change, 2.7 in all. 1 brace, 2 legs swing out, 3 feet slam and lift, 4 gun back, up and out, 5 lock."""
        squat = ease(s, (0, 0), (0.22, 1), (0.5, 0.2), (1.0, 0.55), (1.12, 0))
        lift = ease(s, (1.08, 0), (1.45, 1))
        clank = settle(s, 1.08, 1, 5, 8) + 0.6 * settle(s, 2.28, 1, 6, 8)
        p.move("hull", 0, 0, -0.035 * squat + 0.085 * lift + 0.012 * clank)
        p.turn("hull", y=0.9 * clank)
        for i, (n, side, sx, q) in enumerate(CORNERS):
            late = 0.07 * (n == "B") + 0.035 * (side == "R")
            a = s - 0.12 - late
            home = p.point("hull", rest[f"foot{n}.{side}"])
            high = Vector((sx * 1.02, q * 0.96, 0.92))
            wide = Vector((sx * 1.2, q * 1.06, 0.46))
            down = Vector((sx * 1.16, q * 1.04, 0.045))
            k1, k2, k3 = ease(a, (0, 0), (0.42, 1)), ease(a, (0.34, 0), (0.70, 1)), ease(a, (0.72, 0), (0.88, 1, "in"))
            at = home.lerp(high, k1).lerp(wide, k2).lerp(down, k3)
            out = Vector((sx * 0.45, q * 0.6, 0.75))
            pole = (rest[f"shin{n}.{side}"] - rest[f"leg{n}.{side}"]).normalized().lerp(out, k1)
            if k1 > 0:
                p.reach(f"leg{n}.{side}", f"shin{n}.{side}", f"foot{n}.{side}", at, pole)
                p.to(f"foot{n}.{side}", turn(z=sx * q * 38 * k1))
        back = ease(s, (1.35, 0), (1.62, 1))
        up = ease(s, (1.55, 0), (2.05, 1.06), (2.2, 1))
        long = ease(s, (1.95, 0), (2.26, 1, "in"))
        p.move("turret", -0.13 * back, 0, 0.03 * back)
        p.turn("gun", y=-27 * up + 1.2 * clank)
        p.move("barrel", 0.08 * long)
        p.move("inner", 0.34 * long + 0.012 * settle(s, 2.28, 1, 9, 9))
        lid = ease(s, (1.7, 0), (2.0, 1, "out")) + 0.05 * settle(s, 2.0, 1, 5, 7)
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"lid.{side}", x=q * -72 * lid)
            for i in range(5):
                p.move(f"tread_wheel{i}.{side}", 0, 0, -0.022 * lift)

    def idle(p, t):
        hum = 0.0028 * wave(t, 24)
        p.move("hull", 0, 0, hum - 0.004 + 0.004 * wave(t, 2))
        look = ease(t, (0, 0), (0.15, 0), (0.32, 13), (0.5, 13), (0.68, -9), (0.82, -9), (0.98, 0))
        p.turn("turret", z=look)
        p.turn("gun", y=ease(t, (0.2, 0), (0.36, -4), (0.55, -4), (0.7, 1), (0.95, 0)))
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"lid.{s}", x=-q * (1.2 + 1.2 * wave(t, 12)))

    links = 8
    stride = links * H.PITCH

    def walk(p, t):
        k = (t * links) % 1.0
        if k > 0.999:
            k = 0.0
        for s, q in (("L", 1), ("R", -1)):
            p.move(f"tread_low.{s}", -H.PITCH * k)
            p.move(f"tread_high.{s}", H.PITCH * k)
            p.turn(f"tread_nose.{s}", y=45 * k)
            p.turn(f"tread_tail.{s}", y=45 * k)
            for i in range(5):     # a bump runs under the wheels from the front to the back
                b = max(0.0, math.cos(2 * math.pi * (t + i * 0.16 + (0.4 if s == "R" else 0)))) ** 3
                p.move(f"tread_wheel{i}.{s}", 0, 0, 0.017 * b)
                p.turn(f"tread_wheel{i}.{s}", y=(576 * t) % 72 if t < 0.999 else 0)
        p.move("hull", 0.004 * wave(t), 0, 0.009 * wave(t, 2, 0.1) + 0.003 * wave(t, 7))
        p.turn("hull", x=0.9 * wave(t, 1, 0.3), y=1.1 * wave(t, 1, 0.05) - 0.8)
        p.turn("turret", z=0.5 * wave(t, 1, 0.5))
        p.turn("gun", y=1.0 * wave(t, 1, 0.35) + 0.3 * wave(t, 3))
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"lid.{s}", x=-q * (3 + 3 * wave(t, 6)))

    def shot(p, s, power, planted):
        kick = ease(s, (0, 0), (0.035, 1, "out"), (0.12, 0.96), (0.12 + 0.42 * power ** 0.5, 0))
        rock = ease(s, (0, 0), (0.07, 1, "out"), (0.24, -0.32), (0.4, 0.1), (0.52, 0))
        p.move("barrel", -0.16 * kick)
        p.move("inner", -0.14 * kick)
        p.move("turret", -0.03 * rock * power)
        p.turn("gun", y=-2.2 * rock * power)
        p.move("hull", (-0.025 if planted else -0.055) * rock * power, 0, -0.018 * rock * power)
        p.turn("hull", y=(-1.5 if planted else -4.0) * rock * power)
        if not planted:
            for side in "LR":
                for i in range(5):
                    p.move(f"tread_wheel{i}.{side}", 0, 0, (0.012 if i < 2 else -0.004) * rock)

    torn = {}

    def blown(p, t):
        """The turret is thrown off and comes down beside the hull."""
        s = t * 1.5
        up = ease(s, (0, 0), (0.42, 0.95, "out"), (0.86, -0.30, "in")) + 0.10 * max(0, math.sin(math.pi * min(max((s - 0.86) / 0.24, 0), 1)))
        far = ease(s, (0, 0), (0.86, 1, "line"), (1.1, 1.1, "out"))
        fall = ease(s, (0, 0), (0.86, 1, "line"), (1.15, 1.06, "out"))
        p.move("turret", -0.28 * far, 0.72 * far, up)
        p.turn("turret", x=-40 * fall, y=22 * math.sin(math.pi * min(s / 0.86, 1)), z=125 * fall)
        p.turn("gun", y=ease(s, (0, 0), (0.3, -16), (0.9, 13, "in"), (1.1, 9)))
        jolt = settle(s, 0.0, 1, 4, 6) + 0.5 * settle(s, 0.88, 1, 6, 8)
        sag = ease(s, (0.05, 0), (0.45, 1))
        p.move("hull", 0, 0, -0.05 * sag + 0.05 * jolt)
        p.turn("hull", x=-5 * sag + 2 * jolt, y=4 * sag - 2.5 * jolt)
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"lid.{side}", x=-q * ease(s, (0, 0), (0.12, 150, "out"), (0.5, 122)))
        p.turn("skirt.R", x=-ease(s, (0, 0), (0.1, 34, "out"), (0.4, 9)))
        p.move("tread_nose.R", 0.12 * ease(s, (0.1, 0), (0.5, 1)), -0.05 * ease(s, (0.1, 0), (0.5, 1)))
        p.turn("tread_nose.R", z=-14 * ease(s, (0.1, 0), (0.5, 1)))
        tear(p, s, torn, [("legB.R", (-1.0, -1.7, 3.4), (300, 200, 90), 0.08, turn(x=10, z=50)), ("tread_wheel4.L", (1.1, 1.8, 3.0), (90, 500, 60), 0.06, turn(x=88)),
                          ("skirt.L", (0.2, 2.0, 2.2), (300, 20, 40), 0.10, turn(x=-86, z=14))])
        for n, side, q, a in (("F", "R", -1, 60), ("B", "L", 1, 40)):
            p.turn(f"leg{n}.{side}", x=-q * a * ease(s, (0.0, 0), (0.25, 0.8, "out"), (0.7, 1, "in")))

    def burnt(p, t):
        """Burns out from within: heaves twice, sinks on its left tracks and lets the gun fall."""
        s = t * 1.8
        a, b = settle(s, 0.0, 1, 3.5, 6), settle(s, 0.55, 1.3, 3.5, 5)
        sag = ease(s, (0.55, 0), (1.05, 1, "in"))
        thud = settle(s, 1.05, 1, 5, 9)
        p.move("hull", 0, 0.03 * sag, 0.05 * max(a, 0) + 0.075 * max(b, 0) - 0.10 * sag + 0.012 * thud)
        p.turn("hull", x=-9 * sag + 2 * a - 1.5 * thud, y=-3.5 * a + 4 * b + 4 * sag)
        p.turn("turret", y=5 * b, z=ease(s, (0.5, 0), (1.3, 26, "out")))
        p.move("turret", 0, 0, 0.09 * max(b, 0))
        p.turn("gun", y=ease(s, (0.55, 0), (0.7, -9, "out"), (1.12, 15, "in"), (1.22, 11), (1.32, 14)))
        p.move("inner", -0.10 * sag)
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"lid.{side}", x=-q * ease(s, (0, 0), (0.08, 70, "out"), (0.5, 40), (0.62, 140, "out"), (1.0, 118)))
        for i in range(5):
            p.move(f"tread_wheel{i}.L", 0, (0.10 if i == 1 else 0.02) * sag, -0.04 * sag)
            p.turn(f"tread_wheel{i}.L", x=(16 if i == 1 else 4) * sag)
        p.turn("skirt.L", x=26 * sag)
        p.move("tread_tail.L", -0.10 * sag, 0.05 * sag)
        p.turn("tread_tail.L", z=16 * sag)

    lost = {}

    def stopped(p, t):
        """Shot through: it heaves, sinks on its right tracks; the helm slides off its ring, the gun strikes the ground, a wheel rolls off."""
        s = t * 1.5
        a = settle(s, 0.0, 1, 3.5, 7)
        sag = ease(s, (0.10, 0), (0.50, 1, "in"))
        slide = ease(s, (0.30, 0), (0.88, 1, "in"))
        thud = settle(s, 0.5, 1, 5, 9) + 0.8 * settle(s, 0.88, 1, 5, 9)
        p.move("hull", -0.10 * ease(s, (0, 0), (0.12, 1, "out")), 0, 0.06 * max(a, 0) - 0.06 * sag + 0.014 * thud)
        p.turn("hull", x=13 * sag + 3 * a + 1.4 * thud, y=-5 * a + 3 * sag)
        p.turn("turret", x=17 * slide + 1.5 * thud, y=6 * slide, z=ease(s, (0.05, 0), (0.88, -46, "in")))
        p.move("turret", 0.10 * slide, -0.34 * slide, -0.10 * slide)
        p.turn("gun", y=ease(s, (0, 0), (0.1, -14, "out"), (0.50, 4), (0.90, 17, "in"), (1.0, 13), (1.1, 16)))
        p.turn("skirt.R", x=-ease(s, (0.05, 0), (0.3, 70, "out"), (0.7, 34)))
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"lid.{side}", x=-q * ease(s, (0, 0), (0.09, 120, "out"), (0.5, 96)))
        for i in range(5):
            p.move(f"tread_wheel{i}.R", 0, -0.03 * sag, -0.02 * sag)
        p.move("tread_nose.R", 0.14 * sag, -0.04 * sag, -0.05 * sag)
        p.turn("tread_nose.R", z=-12 * sag)
        tear(p, s, lost, [("tread_wheel0.L", (1.5, 1.3, 1.6), (40, 640, 30), 0.06, turn(x=86))])
        for n, side, q, k in (("F", "L", 1, 48), ("B", "R", -1, 62)):
            p.turn(f"leg{n}.{side}", x=-q * k * ease(s, (0.12, 0), (0.42, 1, "in"), (0.50, 0.86), (0.60, 1)))

    def s_idle(p, t):
        sieged(p, 2.7)
        p.turn("turret", z=ease(t, (0, 0), (0.12, 0), (0.3, 7), (0.52, 7), (0.72, -6), (0.86, -6), (1, 0)))
        p.turn("gun", y=1.2 * wave(t, 1, 0.1) - 0.7)
        p.move("hull", 0, 0, 0.0016 * wave(t, 24))

    def s_attack(p, t):
        sieged(p, 2.7)
        shot(p, t * 1.2, 1.7, True)

    m.info["stride"] = round(stride, 3)
    m.clip("idle", 5.0, idle, True, trail(True))
    m.clip("walk", 0.4, walk, True, trail(True, (-3, 0, 0)))
    m.clip("attack", 0.74, lambda p, t: shot(p, t * 0.74, 1.0, False), False, trail(False), hit=0.0)
    m.clip("death", 1.5, stopped, False, trail(False))
    m.clip("death2", 1.5, blown, False, trail(False))
    m.clip("death3", 1.8, burnt, False, trail(False))
    m.clip("set", 2.7, lambda p, t: sieged(p, t * 2.7), False, trail(False))
    m.clip("s_idle", 5.0, s_idle, True, trail(True))
    m.clip("s_attack", 1.2, s_attack, False, trail(False), hit=0.0)
