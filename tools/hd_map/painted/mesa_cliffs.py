"""The red cliffs of the mesa, sharp: python3.13 tools/hd_map/painted/mesa_cliffs.py -> art3d/hd/painted_mesa/rocks.*
Great calm beds, each a clear step behind the one below. All part at the heights in BREAKS, and the same beds are pale or dark in every
piece, so that the bands run on along a wall. What each piece is for, and why its room is kept: cliffs.py."""
import math
import random

import crisp
import parts
from cliffs import FOOT, bake, stone

BREAKS = (0.0, 1.25, 2.04, 3.25, 4.1, 5.4)
BANDS = {1.25: 0.17, 3.25: 0.20}  # pale beds under these breaks, and how thick
PAINTS = {"red": ("#c9744a", "#a04a34", "#54304a", "#eeb27e"), "deep": ("#b56241", "#85392f", "#452845", "#d9936a"),
          "pale": ("#dba577", "#bd8159", "#683f5c", "#f2cf9e"), "dark": ("#6a3434", "#55283a", "#351d38", "#8a4c44")}
SIZE = {"block_a": (-1.35, 1.35, 1.44, 1.45, 2.05), "block_b": (-1.59, 1.51, 1.28, 1.48, 2.04), "block_c": (-1.47, 1.41, 1.42, 1.43, 2.05),
        "block_d": (-1.30, 1.24, 1.54, 1.41, 2.05), "block_e": (-1.54, 1.59, 1.38, 1.41, 2.04), "block_l": (-2.70, 2.74, 1.38, 1.41, 2.30),
        "wall_a": (-1.89, 1.86, 0.75, 1.91, 3.00), "wall_b": (-1.88, 1.86, 0.77, 1.91, 3.80), "wall_c": (-1.88, 1.88, 0.61, 1.91, 2.40),
        "wall_d": (-1.95, 1.91, 1.07, 2.10, 5.42), "wall_l": (-3.38, 3.35, 1.01, 1.91, 4.08), "needle": (-1.99, 1.82, 1.80, 1.67, 7.11),
        "bank_a": (-1.23, 1.21, 0.63, 1.21, 1.70), "bank_b": (-1.20, 1.21, 0.52, 1.20, 1.73), "bank_c": (-1.20, 1.25, 0.45, 1.21, 1.72)}


class Thing(parts.Thing):
    skins = list(PAINTS)


def beds(seed, w, h, lean, deep, joints, slab=None, chips=()):
    """joints: for each bed where it parts, in shares of the width; slab: one that came off the top and lies there."""
    t, r = Thing(), random.Random(seed)
    at = [z for z in BREAKS if z < h - 0.3] + [h]
    n = len(at) - 1
    for i, (a, b) in enumerate(zip(at, at[1:])):
        front = lean * (1 - i / max(1, n - 1)) + 0.10
        band = BANDS.get(b, 0) if i < n - 1 else 0
        cuts = [0, *joints[i % len(joints)], 1]
        for p, q in zip(cuts, cuts[1:]):
            out = front + r.uniform(-0.16, 0.16) * (len(cuts) > 2)
            x0, x1 = (p - 0.5) * w - 0.04, (q - 0.5) * w + 0.04
            same = r.random()
            last = i == n - 1
            stone(t, random.Random(same), "red" if last or i % 2 == 0 else "deep", x0, x1, out, FOOT if i == 0 else a - 0.06, b - band + (r.uniform(-0.05, 0.0) if last else 0), back=deep - r.uniform(0, 0.25) * last,
                  batter=0.07, cut=0.08, prow=0.15, ends=0.11, bite=0.35 if last or not band else 0)
            if band:  # harder than what lies below: it stands out
                stone(t, random.Random(same), "pale", x0, x1, out + 0.05, b - band - 0.02, b, back=deep * 0.8, batter=0.03, cut=0.05, prow=0.15, ends=0.11, bite=0)
    if slab:
        x, wide = slab
        stone(t, r, "red", (x - wide / 2) * w, (x + wide / 2) * w, -0.30, h - 0.05, h + 0.25, back=1.1, batter=0.05, cut=0.06, bite=0)
    for x, y, s in chips:
        parts.rock(t, r, r.choice(("deep", "red")), (x, y, 0), (s * 1.4, s, s * 0.9), r.uniform(0, 3), 9, 0.2)
    return t


def needle(seed):
    """It stands in the abyss, its head in the sun: 7 m, its foot is never seen."""
    t, r = Thing(), random.Random(seed)
    z = 0.0
    for paint, h, w in (("deep", 1.5, 3.5), ("red", 1.28, 2.7), ("pale", 0.22, 2.62), ("red", 1.45, 2.4), ("deep", 0.93, 2.1), ("pale", 0.22, 2.0), ("red", 1.5, 1.95)):
        k = [(i * math.tau / 7 + r.uniform(-0.25, 0.25), r.uniform(0.88, 1.08)) for i in range(7)]
        x, y, slant = r.uniform(-0.12, 0.12), r.uniform(-0.1, 0.1), r.uniform(-0.05, 0.05)
        t.hull(paint, [(x + math.cos(a) * w / 2 * q * s, y + math.sin(a) * w * 0.44 * q * s, v + math.cos(a) * w * slant * (v > z)) for a, q in k for v, s in ((z - 0.08, 1.0), (z + h - 0.10, 0.95), (z + h, 0.87))])
        z += h
    return t


SETS = {
    "block_a": lambda: beds(1, 2.7, 2.04, 0.95, 1.4, ((), ()), chips=((0.9, -1.25, 0.36),)),
    "block_b": lambda: beds(2, 3.1, 2.04, 0.80, 1.4, ((0.36,), ()), chips=((-0.5, -1.10, 0.40),)),
    "block_c": lambda: beds(3, 2.9, 2.04, 1.00, 1.4, ((), (0.34,))),
    "block_d": lambda: beds(4, 2.6, 2.04, 0.90, 1.4, ((), ()), chips=((-0.8, -1.30, 0.42),)),
    "block_e": lambda: beds(5, 3.2, 2.04, 0.90, 1.4, ((0.66,), ())),
    "block_l": lambda: beds(51, 5.4, 2.04, 0.95, 1.4, ((0.62,), (0.36,)), (0.12, 0.30), ((-1.2, -1.20, 0.44),)),
    "wall_a": lambda: beds(11, 3.7, 3.0, 0.50, 1.9, ((), (0.34,), ())),
    "wall_b": lambda: beds(12, 3.7, 3.8, 0.55, 1.9, ((), (0.64,), (), ())),
    "wall_c": lambda: beds(13, 3.7, 2.4, 0.45, 1.9, ((0.38,), (), ())),
    "wall_d": lambda: beds(14, 3.8, 5.4, 0.85, 2.1, ((), (), (0.62,), (), ())),
    "wall_l": lambda: beds(52, 6.7, 3.8, 0.70, 1.9, ((0.60,), (0.34,), (), (0.66,)), (-0.15, 0.26)),
    "needle": lambda: needle(31),
    "bank_a": lambda: beds(21, 2.4, 1.72, 0.35, 1.2, ((), (0.58,))),
    "bank_b": lambda: beds(22, 2.4, 1.72, 0.30, 1.2, ((), ())),
    "bank_c": lambda: beds(23, 2.4, 1.72, 0.25, 1.2, ((), (0.34,)))}

if __name__ == "__main__":
    crisp.VARY = 0.35
    bake("painted_mesa", SETS, SIZE, PAINTS)
