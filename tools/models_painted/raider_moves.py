"""How the Raider moves: he never stands still, he bounds. The springs give under him and throw him up again."""
import math

from mathutils import Matrix, Vector

from humans_men import thrown
from men import turn
from model import ease, hang, settle, stride_foot, wave

OUT = {"L": (-0.5, 1, -0.5), "R": (-0.5, -1, -0.5)}


def clips(m, man, cape):
    rest = man.rest
    plume = [("plume", rest("plume") + Vector((-0.32, -0.06, 0.02)))]

    def trail(loop, wind=(0, 0, 0), heavy=1.0):
        def after(poses, s):
            hang(poses, s, cape, loop, stiff=48 * heavy, damp=6.5 * heavy, weight=6, wind=wind, limit=75, floor=0.03)
            hang(poses, s, plume, loop, stiff=120, damp=7, weight=2, wind=(wind[0] * 0.5, 0, 0), limit=45, floor=0.03)
        return after

    def hand(p, side, at, aim, roll=0.0):
        """A pistol at a place of the chest's, pointing along aim (pitch, yaw in the model)."""
        q = 1 if side == "L" else -1
        p.reach(f"arm.{side}", f"fore.{side}", f"hand.{side}", p.point("chest", Vector((at[0], at[1] * q, at[2]))), OUT[side])
        p.to(f"hand.{side}", turn(x=roll * q, y=aim[0], z=aim[1] * q))

    def spring(p, give):
        """How far the springs are pressed: the boot sinks toward the ground."""
        for s, g in give.items():
            p.size(f"foot.{s}", (1 + 0.10 * g, 1, 1 - 0.38 * g))

    def idle(p, t):
        """Rocks on his springs; then spins one pistol on his finger and catches it."""
        b = abs(math.sin(2 * math.pi * 2 * t))
        sh = wave(t, 1, 0.1)
        spin = ease(t, (0.46, 0), (0.66, 1))
        up = ease(t, (0.42, 0), (0.48, 1), (0.66, 1), (0.74, 0))
        look = ease(t, (0.05, 0), (0.10, 28), (0.24, 28), (0.29, -22), (0.40, -22), (0.45, 0), (0.80, 0), (0.85, 20), (0.95, 20), (1, 0))
        p.move("hips", 0, 0.018 * sh, -0.045 + 0.026 * b)
        p.turn("hips", x=2.2 * sh, z=-14).turn("chest", x=-2.5 * sh, y=6 - 2 * b, z=8 + 5 * up)
        p.to("head", turn(y=5 + 2 * b - 6 * up, z=look - 8 * up))
        man.feet(p, {"L": (0.09, 0.15, 0, 0, 10), "R": (-0.10, -0.145, 0, 0, -34)})
        spring(p, {"L": 0.5 - 0.45 * b, "R": 0.5 - 0.45 * b})
        hand(p, "L", (0.245, 0.215, 0.790 + 0.010 * b), (28, -18), 12)
        hand(p, "R", (0.25 + 0.02 * up, 0.20 + 0.05 * up, 0.775 + 0.11 * up + 0.01 * b), (26 - 60 * up, -14), 10)
        p.turn("gun.R", y=-720 * spin)
        man.pads(p, 0.35)

    stride = 1.86

    def walk(p, t):
        """A bound from leg to leg, in the air longer than on the ground."""
        c = math.cos
        up = c(4 * math.pi * (t - 0.14))                     # lowest as the spring is pressed
        sw = c(2 * math.pi * (t - 0.02))
        p.move("hips", 0.015 * up, 0.012 * wave(t + 0.08), -0.045 - 0.062 * up)
        p.turn("hips", x=-6 * wave(t + 0.08), y=18, z=-13 * sw)
        p.turn("chest", x=4 * wave(t + 0.02), y=12 + 4 * up, z=24 * c(2 * math.pi * (t - 0.06)))
        p.to("head", turn(x=2 * sw, y=9 + 2 * c(4 * math.pi * (t - 0.28)), z=2 * sw))
        spots, give = {}, {}
        for s, ph, q in (("L", 0, 1), ("R", 0.5, -1)):
            k = (t + ph) % 1
            x, z, pitch = stride_foot(k, stride, 0.27, 0.30, 0.42, (-16, 52), 34)
            spots[s] = (x, q * 0.075, z, pitch, q * 4)
            give[s] = math.sin(math.pi * k / 0.27) ** 0.7 if k < 0.27 else -0.25 * math.exp(-(k - 0.27) * 14)
        man.feet(p, spots)
        spring(p, give)
        late = c(2 * math.pi * (t - 0.09))
        hand(p, "L", (0.10 - 0.16 * late, 0.27, 0.775 - 0.02 * late), (38 + 18 * late, -12), 8)
        hand(p, "R", (0.10 + 0.16 * late, 0.27, 0.775 + 0.02 * late), (38 - 18 * late, -12), 8)
        man.pads(p, 0.3)

    def attack(p, t):
        """Right, left, each with a kick of its own; he leans into it and springs back up."""
        s = t * 0.78
        k = ease(s, (0, 0.7), (0.04, 1, "out"), (0.45, 1), (0.78, 0.7))
        r = ease(s, (0.02, 0), (0.05, 1, "out"), (0.22, 0))
        l = ease(s, (0.18, 0), (0.21, 1, "out"), (0.40, 0))
        both_ = r + l
        p.move("hips", 0.02 * k - 0.035 * both_, 0, -0.085 * k + 0.030 * both_)
        p.turn("hips", y=4 * k, z=-6 + 5 * r - 5 * l).turn("chest", y=8 * k - 6 * both_, z=6 + 15 * r - 15 * l)
        p.to("head", turn(y=5 - 3 * both_, z=0))
        man.feet(p, {"L": (0.17, 0.13, 0, 0, 2), "R": (-0.15, -0.14, 0, 0, -40)})
        spring(p, {"L": 0.55 + 0.35 * both_, "R": 0.45 + 0.3 * both_})
        twirl = ease(s, (0.42, 0), (0.66, 1))                     # both go round once as they are loaded
        for side, x in (("R", r), ("L", l)):
            at = p.point("chest", rest("chest"))
            hand(p, side, (0.335 - 0.11 * x, 0.115, 0.895 + 0.055 * x), (0 - 40 * x - p.r["chest"].to_euler().y * 0, 0), 14)
            p.turn(f"gun.{side}", y=-360 * twirl)
        man.pads(p, 0.45)

    def blast_charge(p, t):
        """Plucks a bomb from his belt and sends it off underhand, spinning round after it."""
        s = t * 0.8
        take = ease(s, (0, 0), (0.07, 1, "out"), (0.11, 0.6), (0.17, 0))
        send = ease(s, (0.08, 0), (0.17, 1, "in"), (0.34, 1), (0.8, 0))
        j = settle(s, 0.17, 1, 4, 8)
        p.move("hips", 0.05 * send, 0, -0.05 - 0.05 * take + 0.03 * send)
        p.turn("hips", y=6 * send, z=-14 - 20 * take + 22 * send).turn("chest", x=6 * take, y=6 + 10 * take - 4 * send + 2 * j, z=8 - 22 * take + 26 * send)
        p.to("head", turn(y=4, z=0))
        man.feet(p, {"L": (0.11 + 0.05 * send, 0.15, 0, 0, 6), "R": (-0.12, -0.15, 0.03 * send, 20 * send, -34)})
        spring(p, {"L": 0.3 + 0.4 * send, "R": 0.5 * (1 - send)})
        hand(p, "L", (0.245, 0.215, 0.79), (28, -18), 12)
        low, far, idle_ = Vector((-0.02, 0.27, 0.60)), Vector((0.40, 0.10, 0.90)), Vector((0.25, 0.20, 0.775))
        at = idle_.lerp(low, min(take * 1.3, 1)).lerp(far, send)
        hand(p, "R", at, (26 + 40 * take - 70 * send, -14), 10)
        gone = ease(s, (0.0, 1), (0.05, 0.01), (0.55, 0.01), (0.72, 1))
        p.size("gun.R", gone)                          # in the coat while the hand is busy
        if s < 0.165:
            p.put("bomb", p.point("hand.R", rest("gun.R") + Vector((0.01, 0, 0.0))) if s > 0.05 else p.world("bomb")[1])
        else:
            p.size("bomb", ease(s, (0.55, 0.01), (0.75, 1)))
        man.pads(p, 0.35)

    def leap(p, t):
        """Over a cliff: pressed down, thrown up with his knees drawn in, arms and cape wide, and landed."""
        up = ease(t, (0, 0), (0.18, 1, "out"), (0.72, 1), (0.92, 0, "in"))
        press = ease(t, (0, 1), (0.14, 0)) + ease(t, (0.86, 0), (0.94, 1, "out"), (1, 0.6))
        tuck = math.sin(math.pi * min(max((t - 0.10) / 0.72, 0), 1))
        p.move("hips", 0, 0, -0.10 * press + 0.10 * up)
        p.turn("hips", y=16 - 26 * tuck + 16 * press, z=-8).turn("chest", y=14 * tuck + 6, z=10)
        p.to("head", turn(y=12))
        spots = {}
        for s, q, lag in (("L", 1, 0.10), ("R", -1, -0.10)):
            spots[s] = (lag + 0.05 * tuck, q * 0.13, 0.30 * tuck + 0.08 * up, 34 * tuck, q * 10)
        man.feet(p, spots)
        spring(p, {"L": press - 0.25 * up, "R": press - 0.25 * up})
        hand(p, "L", (0.06, 0.24 + 0.13 * up, 0.78 + 0.16 * up), (20 + 10 * tuck, 24 * up), 20)
        hand(p, "R", (0.06, 0.24 + 0.13 * up, 0.78 + 0.16 * up), (20 + 10 * tuck, 24 * up), 20)
        man.pads(p, 0.4)

    def still(p):
        for s in "LR":
            p.turn(f"gun.{s}", y=0)

    def death(p, t):
        s = t * 1.2
        man.fall_back(p, s, 0.52, 0.14)
        for k, (side, q) in enumerate((("R", -1), ("L", 1))):
            drops[side](p, s, 0.10 + 0.06 * k, 0.46 + 0.10 * k, (-0.05 - 0.2 * k, 0.55 * q, 0.05), turn(x=86 * q, y=4, z=40 * q + 20 * k))

    class Drop:
        def __init__(self, side):
            self.bone = f"gun.{side}"

        def __call__(self, p, s, start, hit, to, R):
            man_left, man.left = getattr(man, "left", None), getattr(self, "left", None)
            man.drop(p, s, self.bone, start, hit, to, R)
            self.left, man.left = man.left, man_left
    drops = {s: Drop(s) for s in "LR"}
    torn = {}

    def burst(p, t):
        """One of his own bombs went with him."""
        s = t * 1.5
        thrown(man, p, s, [("gun.R", (1.0, -1.5, 3.6), (200, -500, 200), 0.05, turn(x=86, z=50)), ("gun.L", (-0.5, 1.8, 3.2), (300, 420, 100), 0.05, turn(x=-88, z=-30)),
                           ("plume", (-1.4, 0.5, 2.6), (160, 90, 220), 0.04, turn(x=70, z=40)), ("bomb.L", (0.6, 1.2, 4.2), (300, 200, 0), 0.05, turn()), ("bomb.R", (-1.0, -1.6, 3.0), (300, 200, 0), 0.05, turn())], torn, back=0.7, high=0.85, lie=0.14, land=0.66)

    def crumple(p, t):
        s = t * 1.5
        man.crumple(p, s, 0.15)
        for k, (side, q) in enumerate((("R", -1), ("L", 1))):
            drops2[side](p, s, 0.04 + 0.1 * k, 0.34 + 0.1 * k, (0.34 - 0.1 * k, 0.34 * q, 0.05), turn(x=86 * q, z=-30 * q))
    drops2 = {s: Drop(s) for s in "LR"}
    m.info["stride"] = stride
    m.clip("idle", 4.4, idle, True, trail(True))
    m.clip("walk", 0.36, walk, True, trail(True, (-13, 0, 0)))
    m.clip("attack", 0.78, attack, False, trail(False), hit=0.02, hit2=0.18)
    m.clip("blast_charge", 0.8, blast_charge, False, trail(False), hit=0.17, upper="chest")
    m.clip("leap", 0.46, leap, False, trail(False, (-6, 0, 5)))
    m.clip("death", 1.2, death, False, trail(False, heavy=2.0))
    m.clip("death2", 1.5, burst, False, trail(False, heavy=1.8))
    m.clip("death3", 1.5, crumple, False, trail(False, heavy=2.2))
