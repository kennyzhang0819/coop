"""What the Blight's clips share: feet and hands that go where they are put, a twist shared by the whole arm, falls."""
import math

import numpy as np
from mathutils import Matrix, Quaternion, Vector

from model import Pose, ease, frame, hang, settle, wave
from shapes import smooth


def _reach(self, upper, lower, end, target, pole):
    """Pose.reach, but a limb folded past a right angle does not turn over about its own length (there its `side` changes sign)."""
    A, B, C = self.rest(upper), self.rest(lower), self.rest(end)
    at = self.world(upper)[1]
    l1, l2 = (B - A).length, (C - B).length
    way = Vector(target) - at
    d = min(max(way.length, abs(l1 - l2) + 1e-3), (l1 + l2) * 0.999)
    way = way.normalized() if way.length > 1e-6 else Vector((0, 0, -1))
    pole = Vector(pole)
    side = (pole - way * pole.dot(way)).normalized()
    a = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    x, y = math.cos(a) * l1, math.sin(a) * l1
    full = (C - A).normalized()
    bent = (B - A) - full * (B - A).dot(full)
    self.to(upper, frame(way * x + side * y, side * x - way * y) @ frame(B - A, bent).transposed())
    self.to(lower, frame(way * (d - x) - side * y, side * (d - x) + way * y) @ frame(C - B, bent).transposed())
    return self


Pose.reach = _reach          # for the Blight's own scripts: the kit's stays as the other factions know it


def turn(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def noisy(t, seed, turns=(1, 2, 3)):
    """A loop that seems to have no order: -1 to 1."""
    return sum(math.sin(2 * math.pi * (t * k + ((seed * 0.37 * (i + 1)) % 1))) / (i + 1) for i, k in enumerate(turns)) / 1.6


class Rig:
    def __init__(self, m):
        self.rest = {k: Vector(v[0]) for k, v in m.bones.items()}

    def feet(self, p, spots, pole=(1, 0.2, 0.1)):
        """side -> (x, y, z over the rest, pitch, yaw) of the ankle."""
        for s, (x, y, z, pitch, yaw) in spots.items():
            q = 1 if s == "L" else -1
            p.reach(f"thigh.{s}", f"shin.{s}", f"foot.{s}", (x, y, self.rest[f"foot.{s}"].z + z), (pole[0], pole[1] * q, pole[2]))
            p.to(f"foot.{s}", turn(y=pitch, z=yaw))

    def arm(self, p, s, to, pole, R=None, share=0.5):
        """Brings the hand there; R is how it stands in the model. A part of its twist goes into the forearm."""
        a, f, h = f"arm.{s}", f"fore.{s}", f"hand.{s}"
        p.reach(a, f, h, to, pole)
        if R is None:
            return
        ax = (self.rest[h] - self.rest[f]).normalized()
        F = p.world(f)[0]
        q = (F.transposed() @ R).to_quaternion()
        if q.w < 0:
            q.negate()
        ang = 2 * math.atan2(Vector((q.x, q.y, q.z)).dot(ax), q.w)
        p.to(f, F @ Matrix.Rotation(ang * share, 3, ax))
        p.to(h, R)


def stride_foot(t, stride, ground, front, lift, heel=-14, toe=38, drag=0.0):
    """One foot over a walk: (x, z, pitch). drag keeps it low and late."""
    t %= 1.0
    if t < ground:
        s = t / ground
        return front - stride * ground * s, 0.06 * max(0, s - 0.7) / 0.3, ease(s, (0, heel), (0.18, 0), (0.7, 0), (1, toe))
    s = (t - ground) / (1 - ground)
    x = ease(s, (0, front - stride * ground), (0.86, front + 0.03), (1, front))
    return x, ease(s, (0, 0.06), (0.45 + 0.2 * drag, lift), (1, 0.0, "in" if drag < 0.5 else "")), ease(s, (0, toe), (0.4, toe * (0.8 + drag)), (0.85, heel * (1 - drag)), (1, heel))


def fly(p, bone, s, start, frm, vel, spin, floor=0.08, g=9.0, R0=None, end=None):
    """A piece torn off: thrown from frm with vel, spinning (degrees a second about x, y, z), it bounces once and lies."""
    u = s - start
    if u <= 0:
        return
    x, y, z = frm
    vx, vy, vz = vel
    tb = (vz + math.sqrt(max(vz * vz + 2 * g * max(z - floor, 0.0), 0))) / g           # when it lands
    lie = tb + 0.34
    v = min(u, lie)
    if u < tb:
        at = Vector((x + vx * u, y + vy * u, z + vz * u - g * u * u / 2))
    else:
        w = min(u - tb, 0.34)
        k = 1 - (1 - w / 0.34) ** 2
        at = Vector((x + vx * (tb + 0.12 * k), y + vy * (tb + 0.12 * k), floor + 0.07 * max(0, math.sin(math.pi * min(w / 0.24, 1)))))
    a = v if v < tb else tb + (1 - (1 - (v - tb) / 0.34) ** 2) * 0.12
    R = turn(spin[0] * a, spin[1] * a, spin[2] * a) @ (R0 or Matrix.Identity(3))
    if end is not None:       # how it comes to lie
        k = smooth(min(u / lie, 1))
        R = R.to_quaternion().slerp(end.to_quaternion(), k).to_matrix()
    p.put(bone, at, R)
