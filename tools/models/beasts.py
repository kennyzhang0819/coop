"""Beasts: hides melted into one skin, plates of shell, bone for all that hurts, dyed hair in the team's colour."""
import math

from kit import *

EYE, EMBER = "#fff6b0", "#ff9a1e"


def eye(at, size, d=(1, 0.6, 0.1), hot=EYE, cold=EMBER):
    a, b = size
    return hull([(0, a, 0), (0, -a, 0), (0, 0, b), (0, a * 0.4, b * 0.8), (0, 0, -b), (b * 0.7, a * 0.2, 0), (-b * 0.5, 0, 0)], bevel=0).aim(d).move(*at).glow(hot, cold, at, a * 1.6)


def horn(path, r, ramp="bone", n=7):
    """A tusk or claw along a path, thinning to a point."""
    k = len(path) - 1
    return tube(path, [r * (1 - (i / k) ** 1.6) if i < k else 0 for i in range(k + 1)], n, ramp, smooth=50)


def claws(x, y, size, bone, count=3, ramp="bone"):
    out = []
    for i in range(count):
        a = (i - (count - 1) / 2) * size * 0.62
        out.append(tube([(x, y + a, size * 0.42), (x + size * 0.5, y + a * 1.15, size * 0.36), (x + size * 0.95, y + a * 1.2, 0.0)], [size * 0.26, size * 0.22, 0], 5, ramp).on(bone))
    return out


def legs4(t, stride, lift, order=(0.0, 0.5, 0.5, 0.0), stand=0.5):
    """Front left, front right, hind left, hind right: a trot, or as `order` says."""
    d = {}
    for name, ph in zip(("legF.L", "legF.R", "legB.L", "legB.R"), order):
        a, k = step(t, ph, stride, lift, stand)
        d[name] = (0, a, 0)
        d[name.replace("leg", "shin")] = (0, k if "F" in name else k * 0.8, 0)
    return d


def ring_of(at, d, r, ramp="mane"):
    p = lathe([(-0.09, r * 0.85), (-0.06, r), (0.06, r), (0.09, r * 0.85)], 8, ramp)
    return p.aim(d).move(*at)
