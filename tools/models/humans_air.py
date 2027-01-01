"""Humans' ships. From above they are told apart by their plan: chapel with white wings, eagle, kite, sail, dragon."""
import math

from humans import CYAN, WHITE, gem, ring
from humans_units import FIRE, HOT, block, plume, rod
from kit import *

ramp("white", "#6f6f74 #a5a5a9 #d8d8da #f0f0f0 #ffffff")
ramp("ivory", "#6f6470 #a59a9c #d6cdc6 #f2ece0 #ffffff")
ramp("canvas", "#7c6046 #b09370 #dcc49a #f1e2bd #fff8e0")
ramp("sail", "#4a2a18 #7d4a28 #b4733c #d99a58 #f6cc8e")
BLUE = "#4aa8ff"


def feather(root, tip, w, r, bone, lift=0.0, thick=0.03, up=(0, 0, 1), edge=None):
    """A long blade from root to tip, w wide, a little broader toward its end; edge is a ramp for a trimmed point."""
    a, b = np.array(root, float), np.array(tip, float)
    d = b - a
    l = float(np.linalg.norm(d))
    o = [(0, -w * 0.32), (l * 0.65, -w * 0.5), (l * 0.92, -w * 0.3), (l, 0.05 * w), (l * 0.86, w * 0.42), (l * 0.6, w * 0.5), (0, w * 0.32)]
    out = [slab(o, thick, r, min(0.012, thick * 0.3), plane="xy").aim(d, up).move(*a).set(lift=lift).on(bone)]
    if edge:
        o = [(l * 0.72, -w * 0.5), (l * 0.93, -w * 0.33), (l * 1.02, 0.05 * w), (l * 0.87, w * 0.45), (l * 0.76, w * 0.5), (l * 0.84, 0)]
        out.append(slab(o, thick * 1.4, edge, 0.006, plane="xy").aim(d, up).move(*a).on(bone))
    return out


def hoop(at, r, h, ramp, wide=0.05, n=14):
    """A ring lying flat, open in the middle."""
    return lathe([(-h / 2, r - wide), (-h / 2, r), (h / 2, r), (h / 2, r - wide)], n, ramp, axis="z", hoop=True).move(*at)


def tumble(m, name, spin=260, wings=()):
    """Shot down: it rolls over, loses its wings and drops; the view takes it to the ground."""
    def fn(t):
        k = t * t
        d = {"root": dict(p=(0.35 * t, 0, -0.3 * k), r=(spin * k, 26 * t, 30 * k))}
        for i, w in enumerate(wings):
            q = 1 if w.endswith("L") else -1
            d[w] = dict(r=(45 * k * q, 0, 35 * k * q), p=(-0.3 * k, 0.35 * k * q, 0.15 * k))
        return d
    return fn


