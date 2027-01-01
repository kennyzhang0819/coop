"""Driving, walking, and the change between them. Every part of the car is a bone at the root: `driving` and `wearing` say where each
is, and the change leads it from one to the other on an arc, each in its own time."""
import math

from mathutils import Matrix, Quaternion, Vector

from men import turn
from model import Pose, ease, hang, settle, stride_foot, tear, wave

REAR, FRONT = 0.340, 0.255
ROLL = 2 * math.pi * REAR * 3          # three turns of the rear wheels, four of the front ones
# when each part leaves and when it arrives, in parts of the change; how high it flies
WAY = {"man": (0.05, 0.42, 0.0), "floor": (0.10, 0.40, 0.0), "prow": (0.34, 0.66, 0.10), "tank": (0.26, 0.60, 0.16), "sB.L": (0.30, 0.66, 0.20), "sB.R": (0.34, 0.70, 0.20),
       "sF.L": (0.46, 0.80, 0.26), "sF.R": (0.50, 0.84, 0.26), "ring": (0.40, 0.62, 0.0), "gun": (0.56, 0.86, 0.12)}


def clips(m, man, name):
    rest = man.rest
    mount = "turret" if name == "buggy" else "mount"
    GUN = rest("gun")
    HAND_R, HAND_L = Vector((-0.015, 0, -0.075)), Vector((0.23, 0, -0.045))      # of the gun

    def wheels(p, roll):
        for s in "LR":
            p.turn(f"wB.{s}", y=math.degrees(roll / REAR))
            p.turn(f"wF.{s}", y=math.degrees(roll / FRONT))

    def hand(p, side, at, pole, R=None):
        p.reach(f"arm.{side}", f"fore.{side}", f"hand.{side}", at, pole)
        if R is not None:
            p.to(f"hand.{side}", R)

    def driving(p, t, bounce=0.0, lean=0.0, tip=0.0, look=0.0, give=(0, 0, 0, 0)):
        """He sits low in it, hands on the levers; the body rides on its wheels."""
        for b in ("prow", "floor", "tank", mount):
            p.move(b, 0, 0, bounce)
        at = Vector((-0.10, 0, 0.22))

        def rock(b):       # the whole car nods and leans about its middle
            R = turn(x=lean, y=tip)
            p.put(b, at + R @ (p.world(b)[1] - at), R)
        for b in ("prow", "floor", "tank", mount):
            rock(b)
        R = turn(x=lean, y=tip)
        p.put("hips", at + R @ (Vector((-0.17, 0, 0.42 + bounce)) - at), R @ turn(y=-10))
        p.turn("chest", y=14).turn("head", y=-3, z=look)
        for s, q in (("L", 1), ("R", -1)):
            p.size(f"thigh.{s}", 0.70).turn(f"thigh.{s}", y=-76, z=-3 * q).turn(f"shin.{s}", y=12).turn(f"foot.{s}", y=-20)      # drawn in under the prow
            hand(p, s, at + R @ (Vector((0.19, 0.17 * q, 0.665 + bounce)) - at), (-0.3, q, -0.6), R @ turn(y=-20))
        for k, (b, q) in enumerate((("sF.L", 1), ("sF.R", -1), ("sB.L", 1), ("sB.R", -1))):
            p.move(b, 0, 0, bounce * 0.5 + give[k] * 0.5).turn(b, x=q * give[k] * 60)
        man.pads(p, 0.2)

    def parts(p):
        """The car as armour, all of it told from where his chest and hips are."""
        C, H = p.world("chest")[0], p.world("hips")[0]
        on = lambda x, y, z: p.point("chest", Vector((x, y, z)))

        def sit(b, sub, center, R, size=1.0):
            """Puts a strut so that its wheel lies at `center`."""
            p.size(b, size)
            p.put(b, center - R @ (rest(sub) - rest(b)) * size, R)
        for s, q in (("L", 1), ("R", -1)):
            A = p.world(f"arm.{s}")[0].to_quaternion()
            half = Quaternion().slerp(C.transposed().to_quaternion() @ A, 0.18).to_matrix()       # shoulders ride on the arms a little
            sit(f"sF.{s}", f"wF.{s}", on(-0.03, 0.345 * q, 0.955), C @ half @ turn(z=90 * q) @ turn(x=0) @ turn(y=0) @ turn(z=-90 * q) @ turn(x=q * 48) @ turn(y=0), 0.86)
            sit(f"sB.{s}", f"wB.{s}", on(-0.30, 0.300 * q, 0.600), C @ turn(z=q * 52) @ turn(x=q * 16), 0.72)
        p.size("tank", 0.95)
        p.put("tank", on(-0.335, 0, 0.845), C @ turn(y=-90) @ turn(x=180))
        p.size("prow", 0.66)
        p.put("prow", on(0.120, 0, 0.935), C @ turn(y=72))
        p.size("floor", 0.62)
        p.put("floor", on(-0.17, 0, 0.70), C @ turn(y=-90))
        p.size("ring", 0.70)
        p.put("ring", p.point("hips", Vector((0.0, 0, 0.545))), H)

    def hold(p, left=True):
        R = p.world("gun")[0]
        at = p.world("gun")[1]
        fist = lambda s: rest(f"hand.{s}")
        hand(p, "R", at + R @ (HAND_R + Vector((-0.085, -0.02, 0))), (-1, -0.8, -0.2), R)
        if left:
            hand(p, "L", at + R @ (HAND_L + Vector((-0.07, 0.03, 0))), (-0.2, 1, -0.8), R @ turn(x=-60))
        man.pads(p, 0.3)

    def wearing(p, feet, low=0.0, gun=(0.16, -0.27, 0.735), aim=(4, 8), nod=0.0):
        """He stands in it. Call after hips, chest and head are posed."""
        man.feet(p, feet)
        p.put("gun", p.point("chest", Vector(gun)), p.world("chest")[0] @ turn(y=aim[0], z=aim[1]))
        hold(p)
        parts(p)

    STAND = {"L": (0.10, 0.20, 0, 0, 14), "R": (-0.10, -0.20, 0, 0, -28)}

    def smoke(p, k):
        pass

    # --- the car

    def idle(p, t):
        """The engine shakes it; he leans out, looks about, and pats the tank."""
        j = 0.0045 * wave(t, 26) + 0.003 * wave(t, 19)
        look = ease(t, (0.05, 0), (0.12, 48), (0.28, 48), (0.36, -42), (0.52, -42), (0.60, 0))
        rev = ease(t, (0.70, 0), (0.74, 1, "out"), (0.80, 0.2), (0.84, 1, "out"), (0.94, 0))       # two kicks at the pedal
        driving(p, t, j + 0.010 * rev, 1.2 * wave(t, 13) * (0.4 + rev), -2.2 * rev + 0.5 * wave(t, 2), look)
        p.turn("chest", z=look * 0.25, x=-3 * wave(t, 1))
        p.turn("gun", y=2 * wave(t, 1)).turn("jaw", y=3 + 5 * rev)
        wheels(p, 0.0)

    def walk(p, t):
        """Flat out: it hops over every stone, wheel by wheel."""
        hop = 0.016 * wave(t, 5) + 0.010 * wave(t, 8, 0.3)
        give = [0.030 * max(0, wave(t, n, ph)) for n, ph in ((6, 0.0), (7, 0.4), (5, 0.2), (6, 0.65))]
        driving(p, t, 0.012 + hop, 2.4 * wave(t, 3, 0.1) + 1.2 * wave(t, 7), -2.0 + 1.8 * wave(t, 5, 0.2), 4 * wave(t, 1), give)
        p.turn("chest", x=-4 * wave(t, 3, 0.05), y=8).turn("head", x=3 * wave(t, 3), y=-6)
        p.turn("jaw", y=3)
        wheels(p, t * ROLL)

    def attack(p, t):
        """The salamander rears, opens its jaw, and the car is pushed back on its springs."""
        s = t * 1.5
        gasp = ease(s, (0, 0.5), (0.10, 1, "out"), (0.14, 0.2))
        spit = ease(s, (0.10, 0), (0.15, 1, "out"), (0.62, 1), (0.85, 0))
        shake = spit * (0.5 * math.sin(s * 88) + 0.5 * math.sin(s * 61))
        driving(p, t, 0.004 * wave(t, 30), 1.0 * shake, -3.5 * spit + 0.6 * shake, 0)
        p.move("gun", -0.07 * gasp - 0.045 * spit + 0.006 * shake).turn("gun", y=-7 * gasp + 2.5 * spit + 0.8 * shake)
        p.turn("jaw", y=3 + 9 * gasp + 20 * spit)
        p.turn("chest", y=5 * spit, x=2 * shake).turn("head", y=8 * spit)
        wheels(p, -0.05 * spit)

    # --- the man

    def s_idle(p, t):
        """Heavy breath; now and then the salamander coughs a flame, and he shakes it."""
        b, sh = wave(t, 2), wave(t, 1, 0.1)
        look = ease(t, (0.04, 0), (0.12, 30), (0.28, 30), (0.38, -26), (0.50, -26), (0.58, 0))
        cough = ease(t, (0.66, 0), (0.685, 1, "out"), (0.74, 0), (0.76, 0.8, "out"), (0.82, 0))
        knock = ease(t, (0.84, 0), (0.88, 1), (0.90, -0.3, "in"), (0.93, 0.5), (0.95, 0))
        p.move("hips", 0, 0.018 * sh, -0.030 - 0.006 * b)
        p.turn("hips", x=2 * sh, z=-8).turn("chest", x=-2.2 * sh, y=4 - 2 * b + 3 * cough, z=5 + 0.15 * look)
        p.turn("head", y=3 + b + 12 * (cough + max(knock, 0)), z=0.8 * look - 14 * max(cough, knock))
        wearing(p, STAND, 0, (0.16, -0.265, 0.700 + 0.006 * b + 0.05 * knock), (14 - 7 * cough - 16 * knock, 8))
        p.turn("jaw", y=4 + 16 * cough)

    stride = 1.36

    def s_walk(p, t):
        """A stamp, hip and shoulder against each other; the tyres on him sway a beat late."""
        man.run(p, t, stride, 0.46, 9, 1.25, 0.030, 0.155, 0.055)
        bob = math.cos(2 * math.tau * (t - 0.30))
        feet = {}
        for s, ph, q in (("L", 0, 1), ("R", 0.5, -1)):
            x, z, pitch = stride_foot(t + ph, stride, 0.46, 0.20, 0.46, (-12, 38))
            feet[s] = (x, q * 0.155, z, pitch, q * 8)
        wearing(p, feet, 0, (0.15, -0.265, 0.690 + 0.016 * bob), (10 + 3 * bob, 12 - 9 * math.cos(math.tau * (t - 0.08))))
        for s, q in (("L", 1), ("R", -1)):
            p.move(f"sF.{s}", 0, 0, 0.012 * bob).move(f"sB.{s}", 0, 0, 0.016 * math.cos(2 * math.tau * (t - 0.36)))

    def s_attack(p, t):
        """Plants himself, and sweeps the flame from one side to the other."""
        s = t * 1.35
        k = ease(s, (0, 0.6), (0.10, 1), (0.95, 1), (1.35, 0.6))
        gasp = ease(s, (0, 0), (0.07, 1, "out"), (0.12, 0))
        spit = ease(s, (0.08, 0), (0.13, 1, "out"), (0.72, 1), (0.92, 0))
        sweep = ease(s, (0, 0), (0.10, 26), (0.72, -26, "line"), (1.1, 0))
        shake = spit * (0.5 * math.sin(s * 84) + 0.5 * math.sin(s * 59))
        p.move("hips", -0.03 * k - 0.03 * spit, 0, -0.085 * k)
        p.turn("hips", y=3 - 5 * spit, z=-10 + 0.25 * sweep).turn("chest", x=0.6 * shake, y=8 * k - 5 * spit, z=6 + 0.75 * sweep)
        p.to("head", turn(y=5 + 3 * spit, z=0.7 * sweep))
        wearing(p, {"L": (0.19, 0.20, 0, 0, 4), "R": (-0.17, -0.20, 0, 0, -44)}, 0, (0.20 - 0.06 * gasp - 0.03 * spit, -0.235, 0.745), (-2 - 8 * gasp + 0.8 * shake, 4))
        p.turn("jaw", y=3 + 8 * gasp + 22 * spit)

    # --- between

    HAND = {"wF.L": "sF.L", "wF.R": "sF.R", "wB.L": "sB.L", "wB.R": "sB.R", "tip": "gun", "jaw": "gun", "vent": "tank", "vent2": "tank", mount: "ring", "root": "man"}

    def change(u):
        """u from 0, the car, to 1, the man."""
        def f(p, t):
            k = u(t)
            a, b = Pose(m.bones), Pose(m.bones)
            idle(a, 0.0)
            s_idle(b, 0.0)
            for bone in m.bones:
                part = bone if bone in WAY else HAND.get(bone, "man")
                start, end, high = WAY[part]
                w = ease(k, (start, 0), (end, 1))
                over = 0.05 * settle(k * 2.9, end * 2.9, 1, 3.2, 7) if part not in ("man",) else 0.0
                q0, q1 = a.r[bone].to_quaternion(), b.r[bone].to_quaternion()
                p.r[bone] = q0.slerp(q1, w).to_matrix()
                arc = Vector((0, 0, high * math.sin(math.pi * w))) if bone in WAY and bone != "gun" else Vector()
                side = {"L": 1, "R": -1}.get(bone[-1], 0) * 0.20 * math.sin(math.pi * w) if bone[:2] in ("sF", "sB") else 0
                p.p[bone] = a.p[bone].lerp(b.p[bone], w) + arc + Vector((0, side, over))
                p.s[bone] = tuple(x + (y - x) * w for x, y in zip(a.s[bone], b.s[bone]))
            up = ease(k, (0.05, 0), (0.25, 1), (0.42, 0))
            land = settle(k * 2.9, 0.84 * 2.9, 1, 3, 6)
            p.move("hips", 0, 0, 0.16 * up - 0.02 * land)
            p.turn("chest", y=-10 * up + 3 * land)
            armed = ease(k, (0.56, 0), (0.86, 1))
            # between levers and gun his arms are spread, guiding the wheels onto himself
            wide = math.sin(math.pi * min(max((k - 0.22) / 0.62, 0), 1)) ** 1.2
            for s, q in (("L", 1), ("R", -1)):
                now = p.world(f"hand.{s}")[1]
                out = p.point("chest", Vector((0.20, 0.55 * q, 0.90)))
                if 0.05 < k < 0.98:
                    p.reach(f"arm.{s}", f"fore.{s}", f"hand.{s}", now.lerp(out, wide), Vector((-0.6, q, -0.5)))
            # feet stand on the ground as soon as he is up
            grounded = ease(k, (0.16, 0), (0.42, 1))
            if grounded > 0:
                for s, (x, y, z, pitch, yaw) in STAND.items():
                    was = p.world(f"foot.{s}")[1]
                    to = Vector((x, y, rest(f"foot.{s}").z))
                    p.reach(f"thigh.{s}", f"shin.{s}", f"foot.{s}", was.lerp(to, grounded), (1, 0.15 if s == "L" else -0.15, 0.2))
                    p.to(f"foot.{s}", turn(y=-30 * (1 - grounded), z=yaw * grounded))
        return f

    fall = lambda s: turn(x=90 * s)

    def wreck(p, t):
        """The plain end of the car: a wheel goes, the nose digs in, it lies down on its side."""
        s = t * 1.4
        dig, roll = ease(s, (0, 0), (0.20, 1, "out")), ease(s, (0.22, 0), (0.74, 1, "in"))
        j = settle(s, 0.74, 1, 4, 8)
        driving(p, t, -0.08 * dig, 0, 13 * dig * (1 - roll), 0)
        pivot = Vector((0, 0.50, 0.05))
        R = turn(x=84 * roll + 3 * j, z=14 * roll)
        R = turn(x=-(84 * roll + 3 * j), z=14 * roll)
        for b in [b for b, (_, up) in m.bones.items() if up == "root"]:
            at, r = p.world(b)[1], p.world(b)[0]
            p.put(b, pivot + R @ (at - pivot), R @ r)
        slump = ease(s, (0.1, 0), (0.7, 1))
        p.turn("chest", x=-24 * slump, y=20 * slump).turn("head", y=34 * slump, x=-14 * slump)
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"arm.{side}", x=-40 * slump, y=18 * slump)
        fly = ease(s, (0, 0), (0.9, 1, "line"))
        p.put("wF.R", Vector((0.62 + 1.1 * fly, -0.47 - 0.25 * fly, max(0.08, 0.255 + 0.10 * math.sin(math.pi * min(fly * 1.6, 1)) - 0.17 * ease(s, (0.7, 0), (1.05, 1, "in"))))), turn(x=82 * ease(s, (0.68, 0), (1.05, 1, "in"))) @ turn(y=620 * fly))
        wheels_left = 200 * ease(s, (0, 0), (1.4, 1, "out"))
        p.turn("wB.R", y=wheels_left)
        p.turn("jaw", y=14)
    def wreck_burnt(p, t):
        """It rolls on burning, he beats at the flames; then its springs give and it sits down on four splayed wheels."""
        s = t * 1.7
        go, down = ease(s, (0, 0), (0.9, 1, "out")), ease(s, (0.70, 0), (0.95, 1, "in"))
        j = settle(s, 0.95, 1, 4, 7)
        beat = ease(s, (0.05, 0), (0.15, 1), (0.75, 1), (1.0, 0))
        driving(p, t, -0.125 * down + 0.015 * j, 3 * down, 4 * down + 2 * j, 0)
        for b, q, a in (("sF.L", 1, 40), ("sF.R", -1, 34), ("sB.L", 1, 32), ("sB.R", -1, 42)):
            p.turn(b, x=q * a * down, z=q * (14 if b[1] == "F" else -12) * down).move(b, 0, 0, 0.065 * down)
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"arm.{side}", x=q * (50 * beat + 20 * beat * math.sin(s * 26 + q)), y=-50 * beat)
            p.turn(f"fore.{side}", y=-30 * beat * (1 + math.sin(s * 31 + 2 * q)))
        slump = ease(s, (0.75, 0), (1.15, 1, "in"))
        p.turn("chest", x=14 * beat * math.sin(s * 17) - 12 * slump, y=26 * slump).turn("head", x=10 * beat * math.sin(s * 23), y=-14 * beat + 34 * slump)
        p.turn("gun", y=14 * slump).turn("jaw", y=16 * slump)
        for b in [b for b, (_, up) in m.bones.items() if up == "root"]:
            p.p[b] = p.p[b] + Vector((0.55 * go, 0, 0))
        wheels(p, 0.55 * go)
    torn, torn2 = {}, {}
    flat = lambda x=0, y=0, z=0: turn(x, y, z)

    def wreck_burst(p, t):
        """The tank goes up, and everything that was bolted to it its own way."""
        s = t * 1.5
        driving(p, t, 0, 0, 0, 0)
        tear(p, s, torn, [("sF.L", (1.3, 1.6, 3.0), (280, 300, 60), 0.10, flat(x=88, z=30)), ("sF.R", (1.6, -1.3, 2.4), (-300, 260, 40), 0.10, flat(x=-88, z=-20)), ("sB.L", (-0.8, 1.9, 3.6), (300, -200, 90), 0.12, flat(x=86, z=70)),
                          ("sB.R", (-1.3, -1.7, 2.8), (-260, 240, 20), 0.12, flat(x=-86)), ("prow", (1.5, 0.3, 2.6), (60, -300, 40), 0.10, flat(x=172, y=8, z=20)), ("tank", (-1.5, 0.3, 4.0), (120, 520, 40), 0.20, flat(y=10, z=40)),
                          (mount, (0.3, -0.9, 3.9), (120, 320, 200), 0.10, flat(x=60, z=70)), ("floor", (0.0, 0.2, 1.2), (30, 60, 10), 0.06, flat(x=176, z=12)), ("hips", (-0.3, 0.7, 3.4), (60, -260, 50), 0.20, flat(y=82, z=30))])
        for side, q in (("L", 1), ("R", -1)):
            p.turn(f"arm.{side}", x=q * 60 * min(s * 4, 1), y=-30).turn(f"thigh.{side}", x=q * 14, y=40).turn(f"shin.{side}", y=-30)

    def man_falls(p, t, how):
        s = t * (1.4 if how == "back" else 1.6)
        (man.fall_back(p, s, 0.62, 0.25) if how == "back" else man.crumple(p, s, 0.27))
        for b in ("arm.L", "arm.R"):
            pass
        p.put("gun", p.point("chest", Vector((0.16, -0.27, 0.72))), p.world("chest")[0] @ turn(y=10, z=8))
        parts(p)

    def s_death(p, t):
        s = t * 1.4
        man_falls(p, t, "back")
        man.drop(p, s, "gun", 0.12, 0.60, (0.25, -0.62, 0.09), turn(x=30, y=4, z=-30))

    def s_death3(p, t):
        s = t * 1.6
        man_falls(p, t, "knees")
        man.drop(p, s, "gun", 0.08, 0.42, (0.42, -0.30, 0.09), turn(x=-20, y=0, z=18))

    def s_death2(p, t):
        """The tank on his back goes up with him."""
        s = t * 1.5
        man.fall_back(p, min(s, 0.02), 0.56, 0.22)
        p.put("gun", p.point("chest", Vector((0.16, -0.27, 0.72))), turn(y=10))
        parts(p)
        keep = {b: p.world(b) for b in ("sF.L", "sF.R", "sB.L", "sB.R", "tank", "prow", "gun", "floor")}
        q = Pose(m.bones)
        from humans_men import thrown
        thrown(man, q, s, [], {}, back=-0.35, high=0.75, lie=0.20, land=0.66)
        for b in m.bones:
            if b.split(".")[0] in ("hips", "chest", "head", "arm", "fore", "hand", "thigh", "shin", "foot", "pad"):
                p.r[b], p.p[b] = q.r[b], q.p[b]
        p.put("ring", p.point("hips", Vector((0, 0, 0.545))), p.world("hips")[0])
        tear(p, s, torn2, [("sF.L", (0.7, 1.9, 3.4), (300, 300, 60), 0.10, flat(x=88, z=30)), ("sF.R", (1.0, -1.8, 2.9), (-300, 260, 40), 0.10, flat(x=-88, z=-20)), ("sB.L", (-1.3, 1.5, 3.0), (300, -200, 90), 0.10, flat(x=86, z=70)),
                           ("sB.R", (-1.5, -1.2, 3.5), (-260, 240, 20), 0.10, flat(x=-86)), ("prow", (1.7, 0.2, 2.6), (60, -300, 40), 0.07, flat(x=172, y=8, z=20)), ("tank", (-1.9, 0.2, 4.2), (120, 520, 40), 0.18, flat(y=10, z=40)),
                           ("gun", (1.1, -0.9, 3.3), (200, 320, 200), 0.09, flat(x=60, z=70)), ("floor", (-0.9, 0.5, 2.2), (30, 160, 10), 0.05, flat(x=176, z=12))])

    def tails(loop, wind=(0, 0, 0)):
        return None
    # what Godot fills a cross-fade up with: without it the bones' rest, which is the car with a man standing in it
    m.clip("RESET", 0.1, lambda p, t: idle(p, 0.0) if name == "buggy" else s_idle(p, 0.0), False)
    if name == "buggy":
        m.info["stride"], m.info["height"] = ROLL, 1.45
        m.clip("idle", 4.0, idle, True)
        m.clip("walk", 1.1, walk, True)
        m.clip("attack", 1.5, attack, False, hit=0.10)
        m.clip("to_flamer", 2.9, change(lambda t: t), False, hit=2.9)
        m.clip("death", 1.4, wreck, False)
        m.clip("death2", 1.5, wreck_burst, False)
        m.clip("death3", 1.7, wreck_burnt, False)
    else:
        m.info["stride"], m.info["height"] = stride, 1.62
        m.info["look"] = {"head": 0.8}
        m.clip("idle", 4.6, s_idle, True)
        m.clip("walk", 0.50, s_walk, True)
        m.clip("attack", 1.35, s_attack, False, hit=0.10)
        m.clip("to_buggy", 2.9, change(lambda t: 1 - t), False, hit=2.9)
        m.clip("death", 1.4, s_death, False)
        m.clip("death2", 1.5, s_death2, False)
        m.clip("death3", 1.6, s_death3, False)
