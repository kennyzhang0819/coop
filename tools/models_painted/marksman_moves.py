"""How the Marksman moves: still as a heron, and then one blow. Cloak, scarf and skirts trail by themselves."""
import math

from mathutils import Matrix, Vector

from humans_men import along, thrown
from men import turn
from model import ease, frame, hang, settle, wave


def clips(m, man, axis, tails, cape):
    rest = man.rest
    L_OUT, R_OUT = (-0.1, 0.8, -1.0), (-0.7, -1, -0.5)
    skirts = [(f"skirt.{s}", rest(f"skirt.{s}") + Vector((0.03, 0, -0.3))) for s in "LR"]

    def trail(loop, wind=(0, 0, 0), heavy=1.0, floor=0.02):
        def after(poses, s):
            hang(poses, s, cape, loop, stiff=42 * heavy, damp=6.5 * heavy, weight=7, wind=wind, limit=70, floor=floor)
            hang(poses, s, skirts, loop, stiff=80, damp=7, weight=6, wind=(wind[0] * 0.4, 0, 0), limit=45, floor=floor)
            for k in range(0, len(tails), 2):
                hang(poses, s, tails[k:k + 2], loop, stiff=16, damp=3.0 + 0.5 * k, weight=5, wind=(wind[0] * 1.5 - 2.2, 0.8 - 0.9 * k, 1.2) if heavy < 1.5 else (0, 0, 0), limit=100, floor=floor)
        return after

    def hold(p, left=True):
        man.grip(p, "R", "gun", R_OUT)
        if left:
            along(man, p, "L", "gun", L_OUT)
        man.pads(p, 0.35)

    def gun(p, at, R):
        """The arbalest at a place of the chest's, turned as in the model."""
        p.put("gun", p.point("chest", axis) + Vector(at), R)

    def idle(p, t):
        """Stands with it slanting before him; twice a while he lifts the glass to his lens and looks far."""
        b, sh = wave(t, 2), wave(t, 1, 0.1)
        look = ease(t, (0.30, 0), (0.37, 1), (0.66, 1), (0.74, 0))
        pan = ease(t, (0.40, 0), (0.50, -13), (0.62, 9), (0.70, 0))
        turn_ = ease(t, (0.02, 0), (0.08, 20), (0.20, 20), (0.26, 0), (0.80, 0), (0.85, -18), (0.94, -18), (1, 0))
        p.move("hips", 0, 0.012 * sh, -0.012 - 0.004 * b)
        p.turn("hips", x=1.5 * sh, z=-16 + 0.3 * pan).turn("chest", x=-1.5 * sh, y=1 - 1.4 * b, z=-4 + 0.7 * pan)
        p.to("head", turn(x=9 * look, y=3 + 2 * look + 0.8 * b, z=(1 - look) * (turn_ - 3) + pan))
        man.feet(p, {"L": (0.07, 0.135, 0, 0, 4), "R": (-0.08, -0.13, 0, 0, -44)})
        rest_ = turn(x=-14, y=-38 + 1.2 * b, z=34)
        up = turn(y=-3 + 0.8 * b, z=pan)
        k = look
        R = rest_.to_quaternion().slerp(up.to_quaternion(), k).to_matrix()
        gun(p, Vector((0.10, 0.04, -0.17 + 0.004 * b)).lerp(Vector((0.055, 0.075, 0.115)), k), R)
        hold(p)
        p.size("bolt", 0.001)

    stride = 1.42

    def walk(p, t):
        """Long low strides, the arbalest carried across him."""
        man.run(p, t, stride, 0.33, 15, 0.9, 0.024, 0.085, 0.06)
        late = math.cos(2 * math.pi * (t - 0.08))
        bob = math.cos(4 * math.pi * (t - 0.28))
        gun(p, (0.07, 0.05, -0.15 + 0.014 * bob), turn(x=-8, y=-16 + 3 * bob, z=30 + 8 * late))
        hold(p)
        p.size("bolt", 0.001)

    def stance(p, k=1.0, kick=0.0, kneel=0.0):
        """Side on, glass at the lens. kneel: down on the right knee."""
        p.move("hips", -0.02 * k - 0.07 * kick, 0, -0.035 * k - 0.215 * kneel)
        p.turn("hips", y=(-2 - 5 * kick) * k, z=-52 * k)
        p.turn("chest", y=(3 - 8 * kick + 4 * kneel) * k, z=16 * k)
        p.to("head", turn(x=11 * k, y=3 - 7 * kick, z=-3 * k))
        man.feet(p, {"L": (0.15 + 0.06 * kneel, 0.085, 0, 0, -8), "R": (-0.17 - 0.06 * kneel, -0.10, 0.045 * kneel, 52 * kneel, -58 + 30 * kneel)})

    def bows(p, draw):
        """The blades bend back as it is drawn."""
        for s, q in (("L", 1), ("R", -1)):
            p.turn(f"bow.{s}", z=q * (22 * draw - 8 * (draw < 0)))
        p.move("nock", *(Vector((-0.16 * draw, 0, 0))))

    def attack(p, t):
        s = t * 1.05
        k = ease(s, (0, 0.55), (0.09, 1, "out"), (0.75, 1), (1.05, 0.55))
        kick = ease(s, (0.12, 0), (0.155, 1, "out"), (0.24, 0.75), (0.46, 0))
        cock = ease(s, (0.44, 0), (0.56, 1), (0.66, 1), (0.80, 0))                # works the lever for the next one
        stance(p, k, kick)
        R = turn(x=-16 * cock, y=-2 - 11 * kick - 3 * settle(s, 0.3, 0.5, 4, 8) - 12 * cock, z=6 * cock)
        gun(p, Vector((0.055 - 0.12 * kick, 0.085, 0.115 + 0.02 * kick - 0.05 * cock)) * k + Vector((0.09, 0.04, -0.06)) * (1 - k), turn(x=-6, y=-18, z=20).to_quaternion().slerp(R.to_quaternion(), k).to_matrix())
        p.turn("lever", y=-70 * cock)
        hold(p)
        draw = ease(s, (0, 0.6), (0.10, 1), (0.12, 1), (0.135, -1, "line"), (0.22, 0), (0.46, 0), (0.62, 0.6))
        bows(p, max(draw, 0) + 0.3 * min(draw, 0))
        p.size("bolt", ease(s, (0, 0.8), (0.1, 1.1)) if s < 0.12 else max(0.001, ease(s, (0.60, 0.001), (0.78, 0.8))))

    def snipe(p, t):
        """Down on a knee, one breath, one shot, and the whole man is thrown back by it."""
        s = t * 2.1
        HIT = 1.43
        kneel = ease(s, (0, 0), (0.34, 1), (1.72, 1), (2.1, 0.1))
        kick = ease(s, (HIT, 0), (HIT + 0.045, 1, "out"), (HIT + 0.16, 0.8), (HIT + 0.5, 0))
        breath = wave(s / 1.1, 1) * (1 - ease(s, (0.5, 0), (1.0, 1)))
        k = ease(s, (0, 0.3), (0.26, 1), (1.85, 1), (2.1, 0.4))
        stance(p, k, 1.35 * kick, kneel)
        p.turn("chest", y=-1.2 * breath)
        up = ease(s, (0, 0), (0.30, 1), (1.85, 1), (2.1, 0.3))
        R = turn(y=-2 - 0.8 * breath - 24 * kick, z=0)
        gun(p, Vector((0.055 - 0.15 * kick, 0.085, 0.115 + 0.05 * kick)) * up + Vector((0.09, 0.04, -0.12)) * (1 - up), turn(x=-8, y=-26, z=26).to_quaternion().slerp(R.to_quaternion(), up).to_matrix())
        hold(p)
        draw = ease(s, (0.25, 0), (1.2, 1.5), (HIT, 1.6), (HIT + 0.02, -1, "line"), (HIT + 0.15, 0))
        bows(p, max(draw, 0) + 0.5 * min(draw, 0) + 0.15 * settle(s, HIT, 1, 9, 9))
        p.size("bolt", max(0.001, ease(s, (0.25, 0.001), (1.2, 1.5))) if s < HIT else 0.001)

    def nuke(p, t):
        """Kneels and keeps the glass on the place; his left hand holds the lamp that shows it."""
        b = wave(t, 1)
        stance(p, 1, 0, 1)
        p.move("hips", 0, 0, 0.006 * b).turn("chest", y=-1.0 * b)
        gun(p, (0.055, 0.085, 0.112 + 0.004 * b), turn(y=-1 - 0.7 * b, z=0.8 * wave(t, 1, 0.3)))
        hold(p)
        bows(p, 0.5 + 0.1 * wave(t, 4))
        p.size("bolt", 0.55 + 0.45 * abs(wave(t, 2)))

    def blackout(p, t):
        """Throws out his left hand, and every light before it goes out."""
        s = t * 0.9
        out = ease(s, (0, 0), (0.08, 1, "out"), (0.38, 1), (0.9, 0))
        j = settle(s, 0.08, 1, 6, 8)
        p.move("hips", 0.05 * out, 0, -0.03 - 0.03 * out)
        p.turn("hips", y=4 * out, z=-16 - 16 * out).turn("chest", x=3 * out, y=3 * out + 2 * j, z=-4 - 18 * out)
        p.to("head", turn(y=4 + 6 * out, z=-2))
        man.feet(p, {"L": (0.07 + 0.09 * out, 0.13, 0, 0, 2), "R": (-0.10, -0.13, 0, 0, -46)})
        gun(p, Vector((0.10, 0.04, -0.17)).lerp(Vector((-0.02, -0.08, -0.16)), out), turn(x=-14, y=-38 - 24 * out, z=34 - 26 * out))
        hold(p, False)
        held = p.point("gun", rest("hand.L"))
        to = p.point("chest", Vector((0.47, 0.20, 0.98)))
        p.reach("arm.L", "fore.L", "hand.L", held.lerp(to, out), Vector((0, 0.9, -0.6)))
        R0, R1 = p.world("gun")[0], p.world("fore.L")[0] @ turn(y=-50)
        p.to("hand.L", R0.to_quaternion().slerp(R1.to_quaternion(), out).to_matrix())
        man.pads(p, 0.35)
        p.size("bolt", 0.001)

    def cloak(p, t):
        """Spins on his heel, the cloak flies round him, and he is not there."""
        s = t * 0.8
        a = 360 * ease(s, (0.04, 0), (0.52, 1))
        low = ease(s, (0, 0), (0.12, 1), (0.45, 0.8), (0.8, 0))
        p.move("hips", 0, 0, -0.012 - 0.09 * low)
        p.turn("hips", z=-16 + a).turn("chest", y=8 * low, z=14 * low)
        p.turn("head", y=12 * low, z=-10 * low)
        r = math.radians(a)
        c, n = math.cos(r), math.sin(r)
        spots = {}
        for side, (x, y, yaw) in {"L": (0.07, 0.135, 4), "R": (-0.08, -0.13, -44)}.items():
            lift = 0.05 * max(0, math.sin(r if side == "R" else r + math.pi))
            spots[side] = (x * c - y * n, x * n + y * c, lift, 20 * lift / 0.05, yaw + a)
        for side, (x, y, z, pitch, yaw) in spots.items():
            pole = Vector((c, n, 0.1))
            p.reach(f"thigh.{side}", f"shin.{side}", f"foot.{side}", (x, y, rest(f"foot.{side}").z + z), pole)
            p.to(f"foot.{side}", turn(y=pitch, z=yaw))
        R = turn(z=a) @ turn(x=-14, y=-38 - 30 * low, z=34 - 10 * low)
        p.put("gun", p.point("chest", Vector(axis) + Vector((0.08, 0.04, -0.17)) - Vector((0.05, 0.02, 0)) * low), R)
        hold(p)
        p.size("bolt", 0.001)

    def death(p, t):
        s = t * 1.2
        man.fall_back(p, s, 0.55, 0.14)
        man.drop(p, s, "gun", 0.12, 0.56, (0.05, -0.48, 0.07), turn(x=82, y=3, z=-28))
        p.size("bolt", 0.001)
    torn = {}

    def burst(p, t):
        s = t * 1.5
        thrown(man, p, s, [("gun", (1.3, -0.9, 3.9), (160, -420, 300), 0.07, turn(x=84, y=2, z=35)), ("pad.L", (-0.5, 1.7, 3.0), (380, 90, 120), 0.05, turn(x=78, z=20)),
                           ("pad.R", (0.4, -1.6, 2.6), (-380, 90, 120), 0.05, turn(x=-70, z=10)), ("scarf0a", (-1.3, 0.6, 2.8), (90, -200, 60), 0.05, turn(y=80, z=10))], torn, lie=0.14)
        p.size("bolt", 0.001)

    def crumple(p, t):
        s = t * 1.5
        man.crumple(p, s, 0.15)
        man.drop(p, s, "gun", 0.05, 0.38, (0.40, -0.26, 0.07), turn(x=86, y=0, z=-20))
        p.size("bolt", 0.001)
    m.info["stride"] = stride
    m.clip("idle", 6.0, idle, True, trail(True))
    m.clip("walk", 0.42, walk, True, trail(True, (-12, 0, 0)))
    m.clip("attack", 1.05, attack, False, trail(False), hit=0.12)
    m.clip("snipe", 2.1, snipe, False, trail(False), hit=1.43)
    m.clip("nuke", 2.4, nuke, True, trail(True), hit=0.0)
    m.clip("blackout", 0.9, blackout, False, trail(False), hit=0.08, upper="chest")
    m.clip("cloak", 0.8, cloak, False, trail(False, heavy=0.8), hit=0.3, upper="chest")
    m.clip("death", 1.2, death, False, trail(False, heavy=2.2))
    m.clip("death2", 1.5, burst, False, trail(False, heavy=2.0))
    m.clip("death3", 1.5, crumple, False, trail(False, heavy=2.6))
