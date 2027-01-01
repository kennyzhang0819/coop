"""What the clips of the painted Plants share."""
import math

from mathutils import Vector

from model import frame


def reach(p, upper, lower, end, target, pole):
    """As Pose.reach, but held by the normal of the bend: there a short thigh on a long shin turns half round its own axis as it
    passes square to the leg."""
    A, B, C = p.rest(upper), p.rest(lower), p.rest(end)
    at = p.world(upper)[1]
    l1, l2 = (B - A).length, (C - B).length
    way = Vector(target) - at
    d = min(max(way.length, abs(l1 - l2) + 1e-3), (l1 + l2) * 0.999)
    way = way.normalized()
    pole = Vector(pole)
    side = (pole - way * pole.dot(way)).normalized()
    a = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    joint = at + way * (math.cos(a) * l1) + side * (math.sin(a) * l1)
    full = (C - A).normalized()
    n0 = full.cross((B - A) - full * (B - A).dot(full)).normalized()
    n = way.cross(side).normalized()
    p.to(upper, frame(joint - at, n) @ frame(B - A, n0).transposed())
    p.to(lower, frame(at + way * d - joint, n) @ frame(C - B, n0).transposed())
