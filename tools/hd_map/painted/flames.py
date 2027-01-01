"""The moor's flames, painted/lit: python3.13 tools/hd_map/painted/flames.py. `flame` burns in the sleeping builder's bowl, `wick` in lamps."""
import brush
from brush import plain, sculpt
from sculpt import Vector, bmesh, limb

LAMP = Vector((0, -1.30, 1.18))


def flame(at=LAMP, s=1.0):
    bm = bmesh.new()
    limb(bm, [at + Vector((x, 0, z)) * s for x, z in ((0, -0.02), (0, 0.10), (0.02, 0.32), (-0.02, 0.56), (0.03, 0.84))], [q * s for q in (0.24, 0.30, 0.24, 0.13, 0.01)], 12)
    return bm


def lit():
    brush.HIGH, sculpt.SOFT = [], 2
    sculpt.bake("lit", [("flame", flame(), 160, plain, 0.022), ("wick", flame(Vector((0, 0, 0.02)), 0.55), 120, plain, 0.015)], ("#ffe9a8", "#ffc25e", "#ff9a3c", "#fff3cc", None, None), 256, 8, 0.05)


if __name__ == "__main__":
    sculpt.begin()
    lit()
