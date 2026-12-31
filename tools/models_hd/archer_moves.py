"""How the Archer moves. Feet and hands are put where they belong and the joints follow; cloth, pouches and quiver
trail behind by themselves (model.hang)."""
import math

import numpy as np
from mathutils import Matrix, Vector

from model import ease, frame, hang, settle, tear, wave


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def clips(m):
    import archer as A
    fore, grip = Vector(A.FORE), Vector(A.GRIP)
    fore_r, grip_r = Vector(A.FORE * (1, -1, 1)), Vector(A.GRIP * (1, -1, 1))
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    tail = Vector((-0.4, 0, rest["cape3"].z - 0.2))
    cape = [("cape1", rest["cape2"]), ("cape2", rest["cape3"]), ("cape3", tail)]
    loose = [("tab", rest["tab"] + Vector((0.02, 0, -0.24)))] + [(f"{b}.{s}", rest[f"{b}.{s}"] + Vector((0, 0, -0.14))) for b in ("tass", "pouch") for s in "LR"]

    def trail(loop, wind=(0, 0, 0), floor=0.02, heavy=1.0):
        def after(poses, seconds):
            hang(poses, seconds, cape, loop, stiff=45 * heavy, damp=6 * heavy, weight=7, wind=wind, limit=75, floor=floor)
            hang(poses, seconds, loose[:1], loop, stiff=70, damp=6, weight=6, wind=wind, limit=60, floor=floor)
            hang(poses, seconds, loose[1:], loop, stiff=170, damp=10, weight=4, limit=26)
            hang(poses, seconds, [("quiver", rest["quiver"] + Vector((0.06, 0, -0.3)))], loop, stiff=420, damp=16, weight=0, limit=14)
        return after

    def feet(p, spots):
        """spots: side -> (x, y, z, pitch, yaw) of the ankle, z over its resting height."""
        for s, (x, y, z, pitch, yaw) in spots.items():
            p.reach(f"thigh.{s}", f"shin.{s}", f"foot.{s}", (x, y, rest[f"foot.{s}"].z + z), (1, 0.12 if s == "L" else -0.12, 0.1))
            p.to(f"foot.{s}", turn(y=pitch, z=yaw))

    def hand(p, side, to, pole, along=None, up=None):
        p.reach(f"arm.{side}", f"fore.{side}", f"hand.{side}", to, pole)
        if along is not None:
            a, u = (fore, grip) if side == "L" else (fore_r, grip_r)
            p.to(f"hand.{side}", frame(Vector(along), Vector(up)) @ frame(a, u).transposed())

    def pads(p, lift=0.35):
        """The shoulder plates ride on the arms, a part of the way."""
        for s in "LR":
            q = p.r[f"arm.{s}"].to_quaternion()
            p.r[f"pad.{s}"] = Matrix.Identity(3).to_quaternion().slerp(q, lift).to_matrix()

    stand = {"L": (0.055, 0.155, 0, 0, 14), "R": (-0.065, -0.15, 0, 0, -22)}

    def idle(p, t):
        breath = wave(t, 2)
        shift = wave(t, 1, 0.1)
        look = ease(t, (0, 0), (0.12, 0), (0.2, 34), (0.4, 38), (0.5, -26), (0.72, -30), (0.84, 0), (1, 0))
        p.move("hips", 0, 0.014 * shift, -0.018 - 0.004 * breath)
        p.turn("hips", x=1.8 * shift, z=-7)
        p.turn("chest", x=-2.2 * shift, y=1.5 - 1.8 * breath, z=4 + look * 0.16)
        p.move("chest", 0, 0, 0.004 * breath)
        p.turn("head", y=2 + 1.5 * breath + abs(look) * 0.06, z=look * 0.8 + 2)
        feet(p, stand)
        at = p.point("chest", rest["hand.L"] + Vector((0.13, 0.0, 0.10 + 0.006 * breath)))
        hand(p, "L", at, (-0.6, 0.8, -0.2), (0.80, -0.10, -0.42), (0.25, 0.80, 0.42))
        at = p.point("chest", rest["hand.R"] + Vector((0.005, 0.005, 0.02 + 0.006 * breath)))
        hand(p, "R", at, (-0.8, -0.7, 0))
        p.turn("hand.R", y=-8)
        pads(p)
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"pad.{s}", x=q * 1.6 * breath)
        p.size("arrow", 0.001)

    stride, ground = 1.26, 0.34

    def foot(t):
        """One foot over a stride of the run."""
        t %= 1.0
        if t < ground:
            s = t / ground
            return 0.19 - stride * ground * s, 0.05 * max(0, s - 0.62) ** 1.2 * 2.2, ease(s, (0, -12), (0.22, 0), (0.6, 4), (1, 46))
        s = (t - ground) / (1 - ground)
        x = ease(s, (0, 0.19 - stride * ground), (0.8, 0.27), (1, 0.19))
        return x, ease(s, (0, 0.035), (0.38, 0.24), (0.8, 0.09), (1, 0.0)), ease(s, (0, 46), (0.3, 72), (0.8, -18), (1, -12))

    def walk(p, t):
        bob = math.cos(4 * math.pi * (t - ground / 2))     # lowest over the standing foot
        swing = math.cos(2 * math.pi * (t - 0.02))              # 1: left foot forward
        p.move("hips", 0.01 * bob, 0.014 * math.sin(2 * math.pi * (t + 0.08)), -0.05 - 0.028 * bob)
        p.turn("hips", x=-5 * math.sin(2 * math.pi * (t + 0.08)), y=13, z=-13 * swing)
        p.turn("chest", x=3.5 * math.sin(2 * math.pi * (t + 0.02)), y=9 + 2.5 * bob, z=25 * math.cos(2 * math.pi * (t - 0.07)))
        p.to("head", turn(x=1.5 * swing, y=9 + 2 * math.cos(4 * math.pi * (t - 0.3)), z=2.5 * swing))
        spots = {}
        for s, ph, q in (("L", 0, 1), ("R", 0.5, -1)):
            x, z, pitch = foot(t + ph)
            spots[s] = (x, q * 0.1, z, pitch, q * 4)
        feet(p, spots)
        late = math.cos(2 * math.pi * (t - 0.09))
        # the bow hand keeps low and swings little, the free one pumps
        at = p.point("chest", rest["arm.L"] + Vector((0.12 - 0.075 * late, 0.10, -0.27 + 0.02 * late)))
        hand(p, "L", at, (-0.9, 0.55, -0.1), (0.45, 0.1, -0.8), (0.86, 0.2, 0.36 + 0.06 * late))
        at = p.point("chest", rest["arm.R"] + Vector((0.12 + 0.15 * late, 0.0 + 0.03 * late, -0.2 + 0.07 * late)))
        hand(p, "R", at, (-0.9, -0.6, -0.3))
        pads(p, 0.25)
        for s in "LR":
            p.move(f"pad.{s}", 0, 0, 0.01 * math.cos(4 * math.pi * (t - ground / 2 - 0.1)))
        p.size("arrow", 0.001)

    def attack(p, t):
        s = t * 0.6
        loose_at = 0.14
        draw = ease(s, (0, 0.45), (0.10, 1.0, "out"), (loose_at, 1.04), (loose_at + 0.02, -0.1, "line"), (0.2, 0.0), (0.45, 0.0), (0.6, 0.45))
        free = ease(s, (loose_at, 0), (loose_at + 0.05, 1, "out"), (0.44, 1), (0.47, 0))      # the hand is off the string
        kick = settle(s, loose_at, 1, 5.5, 13)
        lean = ease(s, (0, 0.4), (0.12, 1), (0.19, -0.5, "out"), (0.34, 0.1), (0.6, 0.4))
        p.move("hips", -0.022 * lean, 0, -0.055 - 0.008 * lean)
        p.turn("hips", y=-1.5 * lean, z=-48)
        p.turn("chest", x=0, y=-3.5 * lean + 4 * kick, z=-22 - 5 * lean)
        p.to("head", turn(x=9 + 2 * lean, y=4 - 3 * kick, z=-5))
        feet(p, {"L": (0.15, 0.10, 0, 0, -6), "R": (-0.16, -0.10, 0, 0, -62)})
        shoulder = p.world("arm.L")[1]
        aim = Vector((1, 0, 0.02))
        up = Vector((0, -0.86 - 0.2 * kick, 0.55))
        at = Vector((shoulder.x + 0.33 + 0.035 * kick - 0.01 * lean, 0.055, shoulder.z + 0.015 + 0.02 * kick - 0.03 * ease(s, (0.2, 0), (0.33, 1), (0.5, 0))))
        hand(p, "L", at, (0, 0.4, -1), aim + Vector((0, 0, 0.22 * kick)), up)
        p.move("string", *(-fore * (0.31 * max(draw, 0) + 0.02 * settle(s, loose_at, 1, 14, 16))))
        for b, q in (("limbT", 1), ("limbB", -1)):
            p.r[b] = Matrix.Rotation(math.radians(q * (-13 * max(draw, 0) + 7 * settle(s, loose_at, 1, 12, 15))), 3, fore.cross(grip))
        on = p.point("string", rest["string"]) - aim * 0.052
        back = p.point("chest", rest["arm.R"] + Vector((-0.13, 0.055, 0.21)))
        off = on.lerp(back, ease(s, (loose_at + 0.03, 0), (0.29, 1), (0.34, 1), (0.47, 0)))
        off += Vector((-0.09, -0.03, 0.0)) * settle(s, loose_at, 1, 3.2, 12)
        over = ease(s, (0.17, 0), (0.29, 1), (0.34, 1), (0.46, 0))
        hand(p, "R", on.lerp(off, free), (-0.75, -0.75, 0.35 + 0.8 * over), Vector((1, 0, 0)).lerp(Vector((-0.35, 0.45, 0.6)), over), Vector((0, 0.35, 0.9)))
        pads(p, 0.55)
        p.size("arrow", 0.001 if loose_at <= s < 0.4 else ease(s, (0.4, 0.001), (0.44, 1)) if s > loose_at else 1)

    def drop(p, t, start, hit, to, R0, R1):
        """The bow leaves the hand and falls."""
        if t <= start:
            return
        a = ease(t, (start, 0), (hit, 1, "in"))
        b = ease(t, (start, 0), (hit, 1, "line"))
        hop = 0.05 * max(0, math.sin(math.pi * min(max((t - hit) / 0.16, 0), 1)))
        x = drop.at.lerp(Vector(to), b)
        p.put("bow", (x.x, x.y, drop.at.z + (to[2] - drop.at.z) * a + hop), R0.to_quaternion().slerp(R1.to_quaternion(), b).to_matrix())

    def fall_back(p, t):
        """Struck in the chest: thrown off his feet and onto his back."""
        s = t * 1.1
        hit = ease(s, (0, 0), (0.09, 1, "out"), (0.35, 0.6))
        over = ease(s, (0.04, 0), (0.5, 1, "in"))
        jolt = settle(s, 0.5, 1, 4, 9)
        p.move("hips", -0.33 * ease(s, (0, 0), (0.5, 1)), 0.02, ease(s, (0, 0), (0.12, 0.035, "out"), (0.5, -0.425, "in")) + 0.03 * max(jolt, 0))
        p.turn("hips", x=4 * over, y=-84 * over - 3 * jolt, z=9 * over)
        p.turn("chest", x=-5 * over, y=-20 * hit * (1 - over) + 5 * over - 5 * jolt, z=-14 * hit)
        p.turn("head", y=24 * hit * (1 - over) - 14 * over - 12 * jolt, z=26 * over)
        lift = ease(s, (0.1, 0), (0.34, 1), (0.62, 0, "in"))
        p.turn("thigh.L", x=8 * over, y=-30 * hit - 34 * lift - 8 * over)
        p.turn("shin.L", y=22 * hit + 30 * lift + 34 * over)
        p.turn("thigh.R", x=-14 * over, y=-10 * hit - 48 * lift + 3 * over)
        p.turn("shin.R", y=16 * hit + 42 * lift + 5 * over)
        p.turn("foot.L", y=14 * over)
        p.turn("foot.R", x=-24 * over, y=22 * over)
        fling = ease(s, (0.02, 0), (0.22, 1, "out"))
        p.turn("arm.L", x=48 * fling + 14 * over, y=-46 * fling * (1 - over * 0.7))
        p.turn("fore.L", y=-34 * fling + 10 * over)
        p.turn("arm.R", x=-56 * fling - 6 * over, y=-60 * fling * (1 - over * 0.8))
        p.turn("fore.R", y=-46 * fling + 16 * over)
        pads(p, 0.5)
        flat = frame(Vector((0.35, 0.93, 0.02)), Vector((-0.9, 0.35, 0.06))) @ frame(fore, grip).transposed()
        if s <= 0.16:
            drop.at, drop.R = p.world("bow")[1], p.world("bow")[0]
        drop(p, s, 0.16, 0.56, (0.12, 0.44, 0.045), drop.R, flat)
        p.size("arrow", 0.001)

    def crumple(p, t):
        """Shot through: sinks to his knees, hangs there, and tips over onto his face."""
        s = t * 1.5
        a = ease(s, (0, 0), (0.34, 1, "in"))                       # down on the knees
        b = ease(s, (0.62, 0), (1.02, 1, "in"))                     # and over
        j1, j2 = settle(s, 0.34, 1, 4, 9), settle(s, 1.02, 1, 5, 11)
        hit = ease(s, (0, 0), (0.07, 1, "out"), (0.3, 0.3))
        p.move("hips", 0.02 * a + 0.27 * b, -0.05 * b, -0.235 * a - 0.19 * b + 0.02 * max(j2, 0) - 0.02 * j1)
        p.turn("hips", x=-10 * b, y=4 * a + 76 * b)
        p.turn("chest", x=6 * a, y=34 * hit * (1 - a) + 20 * a - 13 * b + 7 * j1 - 4 * j2, z=-9 * a - 14 * b)
        p.turn("head", x=-8 * a, y=16 * hit + 27 * a - 44 * b + 12 * j1, z=-28 * b)
        for side, q in (("L", 1), ("R", -1)):
            th = -(8 if q > 0 else 0) * a
            p.turn(f"thigh.{side}", x=q * 7 * a, y=th - 8 * hit * (1 - a) + 6 * b)
            p.turn(f"shin.{side}", y=92 * a - 76 * b + (8 if q > 0 else 0) * a)
            p.turn(f"foot.{side}", y=34 * a + 18 * b, z=q * 14 * b)
        clutch = ease(s, (0.02, 0), (0.16, 1), (0.6, 1), (0.95, 0))
        at = p.point("hand.R", rest["hand.R"]).lerp(p.point("chest", Vector((0.24, -0.02, rest["chest"].z + 0.06))), clutch)
        hand(p, "R", at, (-0.3, -1, -0.2))
        p.turn("arm.R", x=-8 * b, y=-70 * b)
        p.turn("arm.L", x=16 * a + 20 * b, y=10 * a - 95 * b)
        p.turn("fore.L", y=-18 * a - 20 * b)
        pads(p, 0.5)
        flat = frame(Vector((0.9, 0.42, 0.0)), Vector((-0.4, 0.9, 0.04))) @ frame(fore, grip).transposed()
        if s <= 0.3:
            drop.at, drop.R = p.world("bow")[1], p.world("bow")[0]
        drop(p, s, 0.3, 0.5, (0.2, 0.4, 0.045), drop.R, flat)
        p.size("arrow", 0.001)

    torn = {}

    def burst(p, t):
        """Blown apart: he is thrown on his back, a forearm, a leg, quiver and bow go their own ways."""
        s = t * 1.4
        fall_back(p, min(s / 1.1, 1))
        p.move("hips", -0.32 * ease(s, (0, 0), (0.55, 1, "out")), 0.05, 0.34 * math.sin(math.pi * min(s / 0.55, 1)))
        tear(p, s, torn, [("fore.R", (0.5, -1.3, 3.2), (300, -500, 90), 0.05, turn(y=70, z=-40)), ("shin.L", (0.9, 0.9, 2.5), (-160, -420, 60), 0.075, turn(y=-88, z=35)),
                          ("quiver", (-1.5, -0.6, 2.7), (120, 460, 0), 0.10, turn(y=80, z=60)), ("bow", (0.7, 0.9, 2.2), (260, 60, 240), 0.05, frame(Vector((0.35, 0.93, 0.02)), Vector((-0.9, 0.35, 0.06))) @ frame(fore, grip).transposed())])
        p.size("arrow", 0.001)

    m.info["stride"] = stride
    m.clip("idle", 5.0, idle, True, trail(True, (-0.5, 0.4, 0)))
    m.clip("walk", 0.4, walk, True, trail(True, (-13, 0, 0)))
    m.clip("attack", 0.6, attack, False, trail(False), hit=0.14)
    m.clip("death", 1.1, fall_back, False, trail(False, heavy=2.4))
    m.clip("death2", 1.4, burst, False, trail(False, heavy=2.4))
    m.clip("death3", 1.5, crumple, False, trail(False, heavy=3.0))
