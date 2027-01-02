"""Water lilies, painted/bloom: python3.13 tools/hd_map/painted/lilies.py. The moor's other places are made by moor_props.py."""
import math
import random

from brush import plain, sculpt
from sculpt import Vector, bmesh, hull


def lilies(seed, n):
    r = random.Random(seed)
    bm = bmesh.new()
    for i in range(n):
        a, d = i * 2.4 + r.random(), 0 if i == 0 else r.uniform(0.5, 1.1)
        c, s = Vector((math.cos(a) * d, math.sin(a) * d, 0.05)), r.uniform(0.20, 0.30)
        for ring, (m, up, k) in enumerate(((8, 0.35, 1.0), (6, 0.85, 0.72))):
            for j in range(m):
                b = j * 6.283 / m + ring * 0.4
                w = Vector((math.cos(b), math.sin(b), 0))
                side = Vector((-w.y, w.x, 0))
                tip = c + w * s * k + Vector((0, 0, s * up * k))
                mid = c + w * s * k * 0.55 + Vector((0, 0, s * up * k * 0.35))
                hull(bm, [c, c + Vector((0, 0, 0.05)), mid + side * s * 0.22, mid - side * s * 0.22, mid + Vector((0, 0, 0.04)), tip, tip + Vector((0, 0, 0.02))])
    return bm


def bloom():
    sculpt.SOFT = 1
    sculpt.bake("bloom", [("lily_a", lilies(1, 4), 420, plain, 0.016), ("lily_b", lilies(2, 2), 240, plain, 0.016)], ("#f2ecd8", "#d8c3cc", "#8f7f9c", "#fff8e6", None, None), 512, 8, 0.05)


if __name__ == "__main__":
    sculpt.begin()
    bloom()
