"""Humans: cut gunmetal plate, gold trim, one light per unit. Hard edges everywhere, nothing round that is not turned."""
import math

from kit import *

CYAN, WHITE = "#35cdee", "#f0ffff"


def ring(at, r, w, n=12, ramp="gold", axis="x", hole=None):
    """A band round something: r outside, w wide."""
    h = r * 0.8 if hole is None else hole
    p = lathe([(-w / 2, h), (-w / 2, r * 0.94), (-w * 0.25, r), (w * 0.25, r), (w / 2, r * 0.94), (w / 2, h)], n, ramp, axis=axis)
    return p.move(*at)


def gem(at, size, d=(1, 0, 0), inner=WHITE, outer=CYAN):
    x, y, z = size
    p = hull([(x, 0, 0), (0, y, 0), (0, -y, 0), (0, 0, z), (0, 0, -z), (-x * 0.3, 0, 0)], bevel=0)
    return p.aim(d).move(*at).glow(inner, outer, at, max(size) * 1.5)
