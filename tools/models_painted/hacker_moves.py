"""How the Hacker moves: its rings never rest, the eye in the middle never hurries. Everything hangs from the eye."""
import math

from mathutils import Matrix, Vector

from men import turn
from model import ease, hang, settle, tear, wave


def clips(m, chain, tilt):
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    axis = Vector((-math.sin(math.radians(tilt)), 0, math.cos(math.radians(tilt))))       # of the inner ring

    def spin(p, a, b, rock=(0, 0)):
        """a, b: degrees the outer and the inner ring have turned."""
        p.turn("equator", z=a).turn("equator", x=rock[0], y=rock[1])
        p.r["orbit"] = Matrix.Rotation(math.radians(b), 3, axis) @ p.r["orbit"]

    def hand(p, side, at, pole=None, R=None):
        q = 1 if side == "L" else -1
        p.reach(f"up.{side}", f"fore.{side}", f"hand.{side}", p.point("soul", rest[f"hand.{side}"] + Vector((at[0], q * at[1], at[2]))), pole or (-0.5, q, -0.4))
        p.to(f"hand.{side}", p.world("soul")[0] @ (R or Matrix.Identity(3)))

    def trailing(loop, wind):
        def after(poses, s):
            hang(poses, s, chain, loop, stiff=10, damp=3.0, weight=7.0, wind=wind, limit=70)
        return after

    def blink(t, *at):
        return max(ease(t, (a - 0.02, 0), (a, 1), (a + 0.012, 1), (a + 0.035, 0)) for a in at)

    def base(p, t, lid=0.0):
        p.turn("lid", y=-34 + 62 * lid)
        p.size("crate", 0.001)

    def idle(p, t):
        """The eye goes from thing to thing; it blinks; it shakes the flask and looks whether it is still angry."""
        p.move("soul", 0, 0.015 * wave(t, 2, 0.3), 0.045 * wave(t, 2))
        p.turn("soul", x=2 * wave(t, 1, 0.1), y=2 * wave(t, 2, 0.2))
        spin(p, 360 * t, 720 * t, (4 * wave(t, 1), 4 * wave(t, 1, 0.25)))
        look = ease(t, (0.05, 0), (0.09, 34, "out"), (0.24, 34), (0.28, -30, "out"), (0.42, -30), (0.46, -26), (0.72, -26), (0.77, 0, "out"))
        down = ease(t, (0.44, 0), (0.49, 24), (0.72, 24), (0.77, 0))
        p.turn("eye", y=down - 15 - 4 * wave(t, 2), z=look)
        p.turn("hood", z=0.45 * look, y=0.3 * down)
        base(p, t, blink(t, 0.26, 0.75, 0.90))
        lift = ease(t, (0.44, 0), (0.50, 1), (0.72, 1), (0.79, 0))
        shake = math.sin(t * 2 * math.pi * 14) * ease(t, (0.52, 0), (0.54, 1), (0.62, 1), (0.65, 0))
        hand(p, "R", (0.0 + 0.03 * wave(t, 2, 0.1), -0.05 * lift, 0.10 * lift + 0.02 * wave(t, 2, 0.1) + 0.03 * shake), None, turn(y=14 * shake))
        hand(p, "L", (0.02 * wave(t, 2, 0.15), 0, 0.02 * wave(t, 2, 0.2)), None, turn(x=-10 + 4 * wave(t, 1, 0.3), y=8))

    def walk(p, t):
        p.move("soul", 0, 0, 0.02 * wave(t, 2))
        p.turn("soul", y=17 + 1.5 * wave(t, 2, 0.2), x=2 * wave(t, 2, 0.1))
        spin(p, 360 * t, 720 * t, (0, -6))
        p.turn("eye", y=-28)
        base(p, t, 0.12)
        hand(p, "L", (-0.10, 0.02, -0.02 + 0.015 * wave(t, 2, 0.2)), None, turn(x=-16, y=-30))
        hand(p, "R", (-0.12, 0.02, 0.015 * wave(t, 2, 0.3)), None, turn(y=-16))

    def jam(p, t):
        """The fork is struck on the ring, held out, and sings: everything round it trembles in one beat."""
        s = t * 1.2
        out = ease(s, (0, 0), (0.06, -0.7), (0.12, 1, "out"), (0.75, 1), (1.15, 0))
        sing = ease(s, (0.10, 0), (0.13, 1), (0.9, 0))
        q = math.sin(s * 2 * math.pi * 17) * sing
        p.turn("soul", z=-12 * out, y=-5 * out)
        p.move("soul", -0.05 * out, 0, 0.03 * out)
        spin(p, 360 * ease(s, (0, 0), (0.12, 0.10), (1.2, 1)), 360 * ease(s, (0, 0), (1.2, 1)), (4 * q, 3 * q))
        p.turn("eye", z=10 * out, y=-4 * out)
        base(p, t, 0.35 * ease(s, (0.05, 0), (0.12, 1), (0.8, 1), (1.1, 0)) - 0.3 * sing)
        hand(p, "L", (0.16 * max(out, -0.3), -0.14 * max(out, 0), 0.17 * out), None, turn(y=24 * out, x=-10 * (1 - max(out, 0))))
        p.turn("fork", x=5 * q)
        p.size("fork", (1, 1 + 0.35 * q, 1 + 0.25 * sing))
        hand(p, "R", (-0.08 * max(out, 0), 0.03, -0.02))

    def corrode(p, t):
        """An overarm throw. The next flask is fished out of the robe."""
        s = t * 1.3
        back = ease(s, (0, 0), (0.07, 1, "out"), (0.13, -0.9, "in"), (0.35, -0.7), (0.60, 0))
        p.turn("soul", z=-16 * back, y=-8 * back)
        p.move("soul", -0.04 * back, 0, 0.03 * back)
        spin(p, 360 * ease(t, (0, 0), (1, 1)), 360 * t, (0, -6 * back))
        p.turn("eye", z=14 * back, y=3)
        dig = ease(s, (0.50, 0), (0.68, 1), (0.80, 1), (1.10, 0))
        base(p, t, 0.15 * dig)
        p.size("flask", ease(s, (0, 1), (0.115, 1), (0.13, 0.001), (0.78, 0.001), (0.84, 1)))
        hand(p, "R", (-0.20 * max(back, 0) + 0.20 * max(-back, 0) - 0.26 * dig, 0.10 * max(back, 0) - 0.16 * dig, 0.34 * max(back, 0) + 0.16 * max(-back, 0) - 0.06 * dig), None, turn(y=-50 * max(back, 0) + 60 * max(-back, 0)))
        hand(p, "L", (-0.04 * abs(back), 0.04 * abs(back), 0), None, turn(x=-10))

    def autogun(p, t):
        """The crate comes out from under the robe, both hands lift it off, and let go."""
        s = t * 1.0
        out = ease(s, (0, 0), (0.10, 1, "out"))
        fall = ease(s, (0.12, 0), (0.42, 1, "in"))
        free = ease(s, (0.10, 0), (0.25, 1, "out"), (0.9, 0))
        p.move("soul", 0, 0, -0.06 * ease(s, (0, 0), (0.10, 1), (0.22, 0)) + 0.14 * free)
        p.turn("soul", y=14 * ease(s, (0, 0), (0.1, 1), (0.5, 1), (0.9, 0)))
        spin(p, 360 * ease(t, (0, 0), (1, 1)), 360 * t)
        p.turn("eye", y=34 * ease(s, (0, 0), (0.1, 1), (0.6, 1), (0.9, 0)))
        base(p, t)
        if 0 < s < 0.16:          # then it is the gun itself that falls, in its clip `born`
            p.size("crate", max(out, 0.001)).move("crate", 0.10, 0, -2.3 * fall).turn("crate", y=40 * fall, x=25 * fall)
        for side in "LR":
            hand(p, side, (-0.06 + 0.02 * free, -0.10 * (1 - free) * out + 0.12 * free, -0.24 * out * (1 - free) - 0.10 * free), None, turn(y=50 * out * (1 - 0.6 * free) * ease(s, (0.5, 1), (0.95, 0))) if s < 0.95 else None)
            if s > 0.5:
                back = ease(s, (0.5, 0), (1.0, 1))
                hand(p, side, (-0.04 * (1 - back), 0.12 * (1 - back), -0.10 * (1 - back)))

    def death(p, t):
        """The rings run down and fall askew, the eye shuts, and the hood comes to rest on top of all."""
        s = t * 1.7
        fall = ease(s, (0.10, 0), (0.92, 1, "in"))
        j = settle(s, 0.92, 1, 5, 8)
        p.move("soul", 0.12 * fall, 0, 0.04 * ease(s, (0, 0), (0.1, 1), (0.3, 0)) - 0.585 * fall + 0.03 * abs(j))
        p.turn("soul", x=26 * math.sin(s * 9) * (1 - fall) + 10 * fall, z=70 * fall, y=12 * fall)
        k = ease(s, (0, 0), (1.3, 1, "out"))
        flat = ease(s, (0.80, 0), (1.15, 1, "in"))
        spin(p, 200 * k, 500 * k, (12 * math.sin(s * 14) * (1 - flat) + 7 * settle(s, 1.1, 1, 6, 8), 0))
        p.move("equator", 0, 0, -0.16 * flat)
        p.turn("orbit", y=(tilt - 8) * flat, x=10 * flat).move("orbit", 0, 0, -0.10 * flat)
        p.turn("eye", y=-38 * fall, x=16 * fall)
        base(p, t, ease(s, (0.9, 0), (1.35, 1.25)))
        sag = ease(s, (0.95, 0), (1.5, 1))
        p.turn("hood", y=16 * sag).move("hood", 0.03 * sag, 0, -0.03 * sag)
        p.size("robe0", (1 + 0.5 * fall, 1 + 0.5 * fall, 1 - 0.80 * ease(s, (0.75, 0), (0.95, 1))))
        for side, q in (("L", 1), ("R", -1)):
            hand(p, side, (0.06 * fall, 0.16 * fall, (0.10 * math.sin(s * 13 + q)) * (1 - fall) + 0.10 * fall), None, turn(x=-q * 82 * fall))
    torn = {}

    def burst(p, t):
        s = t * 1.5
        base(p, t, -0.3)
        tear(p, s, torn, [("soul", (-0.2, 0.2, 2.2), (150, 200, 90), 0.20, turn(y=40, x=30)), ("equator", (1.3, -1.7, 3.6), (260, 300, 90), 0.02, turn(x=3)), ("orbit", (-1.5, 1.6, 4.0), (-300, 260, 90), 0.03, turn(y=tilt + 3)),
                          ("hood", (-0.9, -0.8, 4.3), (120, 160, 300), 0.16, turn(y=170, z=40)), ("up.L", (1.5, 1.5, 3.1), (400, 200, 90), 0.04, turn(x=70)), ("up.R", (-0.6, -2.0, 3.2), (-400, 200, 90), 0.04, turn(x=-70))])
        p.size("robe0", ease(s, (0, 1), (0.25, 0.001)))

    def burnt(p, t):
        """The cloth burns off; naked, the instrument whirls faster and faster, and drops."""
        s = t * 1.8
        k = ease(s, (0.1, 0), (0.9, 1))
        fall = ease(s, (0.55, 0), (1.05, 1, "in"))
        j = settle(s, 1.05, 1, 5, 8)
        p.move("soul", 0, 0, 0.10 * ease(s, (0, 0), (0.5, 1), (0.9, 0)) - 0.60 * fall + 0.03 * abs(j))
        w = ease(s, (0, 0), (1.05, 1, "in"), (1.06, 1.0), (1.5, 1.1, "out"))
        p.turn("soul", x=18 * math.sin(s * 21) * (1 - fall) - 14 * fall, z=-90 * w)
        flat = ease(s, (0.95, 0), (1.2, 1, "in"))
        spin(p, 900 * w, -1500 * w, (20 * math.sin(s * 17) * (1 - flat), 0))
        p.move("equator", 0, 0, -0.15 * flat)
        p.turn("orbit", y=(tilt - 6) * flat).move("orbit", 0, 0, -0.11 * flat)
        p.size("hood", (1 - 0.45 * k, 1 - 0.30 * k, 1 - 0.45 * k))
        p.size("robe0", (1 - 0.3 * k, 1 - 0.3 * k, max(0.05, 1 - 0.95 * k)))
        p.turn("eye", y=-24 * ease(s, (0, 0), (0.15, 1), (1.0, 1), (1.4, -0.6)))
        base(p, t, -0.3 + 1.5 * ease(s, (1.2, 0), (1.55, 1)))
        for side, q in (("L", 1), ("R", -1)):
            hand(p, side, (0.05 * math.sin(s * 23 + q), 0.05 + 0.12 * fall, 0.22 * (1 - fall) + 0.12 * fall), None, turn(x=-q * 82 * fall))
    wind = (-1.5, 0.3, 0)
    m.clip("RESET", 0.1, lambda p, t: idle(p, 0.0), False)
    m.clip("idle", 6.0, idle, True, trailing(True, wind))
    m.clip("walk", 2.4, walk, True, trailing(True, (-13, 0, 1)))
    m.clip("jam", 1.2, jam, False, trailing(False, wind), hit=0.12)
    m.clip("corrode", 1.3, corrode, False, trailing(False, wind), hit=0.12)
    m.clip("autogun", 1.0, autogun, False, trailing(False, wind), hit=0.1)
    m.clip("death", 1.7, death, False, trailing(False, (0, 0, 3)))
    m.clip("death2", 1.5, burst, False)
    m.clip("death3", 1.8, burnt, False)
