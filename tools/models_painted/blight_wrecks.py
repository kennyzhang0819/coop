"""Pieces torn off a train: like `fly` of blight_moves.py, but a piece turns whole turns on its way to how it will lie, so that it never flips."""
import math

from mathutils import Matrix, Vector

from shapes import smooth


def toss(p, bone, s, start, frm, vel, spin, floor, R0, end, g=9.0):
    """spin: about which axis, and by its length how often: one whole turn for every 200."""
    u = s - start
    if u <= 0:
        return
    vz = vel[2]
    tb = (vz + math.sqrt(max(vz * vz + 2 * g * max(frm[2] - floor, 0.0), 0))) / g       # when it lands
    lie = tb + 0.36
    if u < tb:
        at = Vector((frm[0] + vel[0] * u, frm[1] + vel[1] * u, frm[2] + vz * u - g * u * u / 2))
    else:
        w = min((u - tb) / 0.36, 1)
        k = 1 - (1 - w) ** 2
        at = Vector((frm[0] + vel[0] * (tb + 0.12 * k), frm[1] + vel[1] * (tb + 0.12 * k), floor + 0.09 * max(0, math.sin(math.pi * min(w / 0.7, 1)))))
    k = smooth(min(u / lie, 1))
    axis = Vector(spin)
    n = round(axis.length / 200)
    R = R0.to_quaternion().slerp(end.to_quaternion(), k).to_matrix()
    if n:
        R = Matrix.Rotation(2 * math.pi * n * min(u / lie, 1), 3, axis) @ R
    p.put(bone, at, R)
