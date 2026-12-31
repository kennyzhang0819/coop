"""How four-legged things stand, run and fall. Feet are led by their toes: those lie where the ground is, and wrist,
elbow and shoulder follow."""
import math

from mathutils import Matrix, Vector

from model import ease, wave


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


class Legs:
    """legs: name -> (upper, lower, end, toe (resting place), pole)."""

    def __init__(self, m, legs):
        self.rest = {k: Vector(v[0]) for k, v in m.bones.items()}
        self.legs = legs

    def set(self, p, leg, x=0.0, y=0.0, z=0.0, pitch=0.0, yaw=0.0, roll=0.0):
        """The toes stand so far from where they rest, the foot turned round them. +pitch lifts the heel."""
        up, low, end, toe, pole = self.legs[leg]
        toe = Vector(toe)
        R = turn(roll, pitch, yaw)
        at = toe + Vector((x, y, z)) + R @ (self.rest[end] - toe)
        p.reach(up, low, end, at, pole)
        p.to(end, R)

    def stand(self, p, **over):
        for k in self.legs:
            self.set(p, k, **over.get(k.replace(".", ""), {}))


def stepping(t, phase, travel, stance, lift, fold=70.0, reach=-14.0, push=34.0, early=0.0):
    """One foot in a gait: dict for Legs.set. It lands at `phase`, is on the ground for `stance` of the time and covers
    `travel` there."""
    u = (t - phase) % 1.0
    if u < stance:
        s = u / stance
        return dict(x=travel * (0.5 - s) + early, z=0.0, pitch=ease(s, (0, reach * 0.35), (0.2, 0), (0.6, 2), (1, push, "in")))
    s = (u - stance) / (1 - stance)
    x = ease(s, (0, -0.5), (0.16, -0.72), (0.80, 0.72), (1, 0.5)) * travel + early
    z = lift * ease(s, (0, 0), (0.32, 1.0), (0.62, 0.75), (1, 0))
    return dict(x=x, z=z, pitch=ease(s, (0, push), (0.28, fold), (0.55, fold * 0.55), (0.86, reach), (1, reach * 0.35)))


def lay(p, angle, tall, thick, y=0.0, x=0.0, z_turn=0.0, up=0.0):
    """Rolls the whole beast on its side: `tall` is how high its middle stands, `thick` how high it lies."""
    a = math.radians(angle)
    k = min(abs(angle) / 90.0, 1.0)
    p.turn("root", x=angle, z=z_turn)
    h = tall + (thick - tall) * (k * k * (3 - 2 * k)) + up
    p.move("root", x, math.sin(a) * tall + y, h - math.cos(a) * tall)


def quadruped(m, front, hind):
    """The usual four legs, by the usual names; front and hind: how far the toes lie before wrist and hock."""
    rest = {k: Vector(v[0]) for k, v in m.bones.items()}
    legs = {}
    for e, up, low, end, d, px in (("F", "legF", "foreF", "pawF", front, -1), ("B", "legB", "shinB", "pawB", hind, 1)):
        for s, y in (("L", 1), ("R", -1)):
            at = rest[f"{end}.{s}"]
            legs[f"{e}.{s}"] = (f"{up}.{s}", f"{low}.{s}", f"{end}.{s}", (at.x + d, at.y, 0.0), (px, 0.25 * y, 0.15))
    return Legs(m, legs), rest


LIMBS = (("legF.L", "foreF.L", "pawF.L"), ("legF.R", "foreF.R", "pawF.R"), ("legB.L", "shinB.L", "pawB.L"), ("legB.R", "shinB.R", "pawB.R"))


def limp(p, k, tw=0.0, order=(1, 0.6, 1, 0.7), bend=(26, 34, 42)):
    """Legs of a dead thing, k how dead; tw: how they twitch."""
    for (a, b, c), j in zip(LIMBS, order):
        f = 1 if "F" in a else -1
        p.turn(a, y=(-bend[0] * j * f + 6 * tw) * k)
        p.turn(b, y=(bend[1] * j * f + 14 * tw) * k)
        p.turn(c, y=bend[2] * j * k)
