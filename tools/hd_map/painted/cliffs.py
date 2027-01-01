"""The rock of the moor's edges, sharp as what stands on it: python3.13 tools/hd_map/painted/cliffs.py -> art3d/hd/painted/rocks.*
block_* step down from high ground over the gap before it (their top edge at y = 0, their foot 1.5 m before it, 2 m high); wall_*
rise behind; bank_* hold the water back. view/hd_painted/builder.gd sets them 1.1 to 2 m apart and stretches them: how large each is
stays as in SIZE, and its ends run out to the back so that none looks cut."""
import random
import sys

import crisp
import parts
from parts import plant
from sculpt import Vector, bmesh, kit

# x from, to; how far it comes to the front; its back; its height
SIZE = {"block_a": (-1.35, 1.36, 1.50, 1.37, 2.10), "block_b": (-1.56, 1.63, 1.43, 1.37, 2.08), "block_c": (-1.41, 1.35, 1.46, 1.37, 2.07),
        "block_d": (-1.27, 1.29, 1.50, 1.37, 2.05), "block_e": (-1.58, 1.69, 1.52, 1.37, 2.10),
        "wall_a": (-1.94, 1.76, 0.80, 1.90, 3.02), "wall_b": (-1.98, 1.83, 0.96, 1.90, 3.78), "wall_c": (-1.94, 1.87, 0.90, 1.90, 2.42),
        "wall_d": (-1.95, 1.80, 0.83, 1.90, 5.42),
        "bank_a": (-1.36, 1.25, 0.51, 1.02, 1.60), "bank_b": (-1.36, 1.17, 0.58, 1.02, 1.58), "bank_c": (-1.29, 1.29, 0.51, 1.02, 1.57)}
PAINTS = {"rock": ("#a9a089", "#7a7974", "#464c66", "#cfc4a6"), "warm": ("#afa389", "#817a72", "#4b4b64", "#d4c7a6"),
          "cool": ("#9d9b8c", "#6f7274", "#3f4662", "#c0bfac"), "low": ("#8c8d82", "#5a606a", "#343c58", "#aeb1a2"),
          "dark": ("#3c3c48", "#2e2f40", "#1e2136", "#4c4c58"), "leaf": ("#86ab58", "#557f4c", "#2c4e50", "#b2cc7c")}
FOOT = -0.12


class Thing(parts.Thing):
    skins = list(PAINTS)


def stone(t, r, paint, x0, x1, front, z0, z1, back=1.3, batter=0.10, cut=0.09, prow=0.20, tip=0.0, ends=0.24, bite=0.5):
    """A great stone of few clean planes: its face broken once, its corners cut, its ends running back, its upper edge knocked off.
    front: how far before y = 0 its face stands at the foot; batter: how much less at the top; tip: its top falls to the front;
    bite: how often a corner of its top has come off."""
    w = x1 - x0
    a, b = min(w * 0.30, r.uniform(0.5, 1.2) * ends), min(w * 0.30, r.uniform(0.5, 1.2) * ends)
    m = x0 + w * r.choice((r.uniform(0.25, 0.42), r.uniform(0.58, 0.75)))
    y = -front
    face = [(x0, y + prow * 0.5 + a * r.uniform(0.9, 1.5)), (x0 + a * 0.8, y + prow * r.uniform(0.2, 1.0)), (m, y), (x1 - b * 0.8, y + prow * r.uniform(0.2, 1.0)), (x1, y + prow * 0.5 + b * r.uniform(0.9, 1.5))]
    slant = r.uniform(-0.10, 0.10) / max(1, w)
    off = {}
    if r.random() < bite:
        k = r.uniform(0.18, 0.42) * min(1, z1 - z0)
        off = {0: k, 1: k * 0.55} if r.random() < 0.5 else {4: k, 3: k * 0.55}
    pts = []
    for z, s, q in ((z0, 1.0, 0.0), (z1 - cut * 1.1, 0.985, batter), (z1, 1 - 2.0 * cut / w, batter + cut)):
        for i, (x, v) in enumerate(face):
            pts.append((m + (x - m) * s, v + q, z + ((x - m) * slant + (v - y) * tip - off.get(i, 0) if z > z0 else 0)))
        for x, d, v in ((x0, 0.1, back - 0.35), (x0, 0.28, back), (x1, 0.2, back), (x1, 0.05, back - 0.4)):
            pts.append((m + (x + (m - x) * d - m) * s, v, z + ((x - m) * slant + (v - y) * tip if z > z0 else 0)))
    t.hull(paint, pts)
    if w > 0.8 and z1 - z0 > 1.2 and r.random() < 0.5:  # a crack runs down from its upper edge, on the side that is whole
        x, v = face[3] if 0 in off else face[1]
        u, up, at = r.uniform(0.15, 0.6), z1 - cut * 1.3, []
        for i, side in enumerate((0, 0.10, 0.04, 0.16)[:r.choice((3, 4))]):
            k, z = u + side, up - i * r.uniform(0.16, 0.26)
            at.append((m + (x - m) * k, y + (v - y) * k + batter * (z - z0) / (up - z0) + 0.004, z + (x - m) * k * slant))
        t.limb("dark", at, [0.030, 0.024, 0.016, 0.006][:len(at)], 3)


def chip(t, r, x, y, s, z=0.0):
    """A stone that came down."""
    parts.rock(t, r, r.choice(("low", "cool")), (x, y, z), (s * r.uniform(1.0, 1.5), s, s * r.uniform(0.8, 1.1)), r.uniform(0, 3), 9, 0.2)


def cut_up(r, w, n, rough=0.22):
    e = [0] + [(i + r.uniform(-rough, rough)) / n for i in range(1, n)] + [1]
    return [(a * w - w / 2, b * w - w / 2) for a, b in zip(e, e[1:])]


def block(seed, high, ledges, chips, paints="rcw"):
    """high: how far before the edge each of its tall stones stands, and how much lower than the ground. ledges: (from, to, front, height)."""
    t, r = Thing(), random.Random(seed)
    of = {"r": "rock", "c": "cool", "w": "warm", "l": "low"}
    for i, ((x0, x1), (front, less)) in enumerate(zip(cut_up(r, 2.9, len(high), 0.34), high)):
        stone(t, r, of[paints[i % len(paints)]], x0 - 0.10, x1 + 0.10, front, FOOT, 2.06 - less, batter=r.uniform(0.10, 0.22), cut=r.uniform(0.07, 0.11), tip=-0.02)
    for x0, x1, front, h in ledges:
        stone(t, r, r.choice(("low", "low", "cool")), x0, x1, front, FOOT, h, back=0.1, batter=0.12, cut=0.07, tip=0.05)
    for x, y, s in chips:
        chip(t, r, x, y, s)
    return t


def wall(seed, h, tall, ledges, chips, sink=0.04):
    """Pillars side by side, none as wide, as high or as far out as the next. tall: (from, to, front, how much lower than the ground,
    where it is broken through); ledges: what stands before them, (from, to, front, height)."""
    t, r = Thing(), random.Random(seed)
    for k, (x0, x1, front, less, broken) in enumerate(tall):
        paint, z = r.choice(("rock", "rock", "warm")), FOOT
        same = r.random()  # all its parts have one outline, or their faces would run through each other
        for i, q in enumerate(broken):
            stone(t, random.Random(same), "cool", x0 - 0.06, x1 + 0.06, front + 0.15 * (len(broken) - i), z, q * h + 0.06 * i, back=0.9, batter=0.03, cut=0.08, bite=0)
            z = q * h - 0.45
        stone(t, random.Random(same), paint, x0 - 0.06, x1 + 0.06, front, z, h - less, back=1.85 - r.uniform(0, 0.5), batter=0.16, cut=r.uniform(0.08, 0.13), tip=-sink)
    for x0, x1, front, up in ledges:
        stone(t, r, r.choice(("low", "cool")), x0, x1, front, FOOT, up, back=0.2, batter=0.10, cut=0.07, tip=0.06)
    for x, y, s in chips:
        chip(t, r, x, y, s)
    return t


def bank(seed, stones, feet):
    """Flat stones along the water, each a hand higher or lower than the next. feet: what lies before them, half in the water."""
    t, r = Thing(), random.Random(seed)
    for x0, x1, front, top in stones:
        stone(t, r, r.choice(("rock", "warm")), x0 - 0.05, x1 + 0.05, front, 0.45, top, back=r.uniform(0.6, 1.0), batter=0.12, cut=0.07, prow=0.14, tip=-0.24)
    for x, y, s, z in feet:
        parts.rock(t, r, "low", (x, y, z), (s * 1.3, s, s * 0.8), r.uniform(0, 3), 9, 0.2)
    return t


def with_(t, *plants):
    r = random.Random(7)
    for x, y, z, s in plants:
        t.at(0, 0, z)
        plant(t, r, "leaf", x, y, s, 5)
    t.at()
    return t


SETS = {
    "block_a": lambda: block(1, ((1.10, 0.0), (0.72, 0.05)), ((0.25, 1.15, 1.42, 1.02),), ((-0.75, -1.35, 0.42), (1.18, -1.25, 0.34)), "rw"),
    "block_b": lambda: with_(block(2, ((0.55, 0.0), (0.98, 0.10), (0.48, 0.02)), ((-1.40, -0.45, 1.30, 0.92), (0.62, 1.45, 1.18, 1.25)), ((-0.20, -1.42, 0.40),), "rwr"), (-0.85, -0.85, 0.90, 0.9)),
    "block_c": lambda: block(3, ((0.95, 0.03), (0.62, 0.0)), ((-0.15, 0.62, 1.38, 0.70), (0.45, 1.25, 1.12, 1.30)), ((-0.85, -1.28, 0.46),), "wr"),
    "block_d": lambda: with_(block(4, ((0.50, 0.03), (1.05, 0.0)), ((-1.20, -0.25, 1.38, 1.28), (-0.95, -0.35, 1.50, 0.55)), ((0.80, -1.34, 0.44),), "rw"), (-0.35, -0.72, 1.24, 0.8)),
    "block_e": lambda: block(5, ((0.90, 0.02), (0.60, 0.0), (1.12, 0.08)), ((-0.55, 0.35, 1.36, 0.88),), ((-1.10, -1.25, 0.44), (0.20, -1.50, 0.32)), "rwr"),
    "wall_a": lambda: wall(11, 3.0, ((-1.85, -0.55, 0.42, 0.0, (0.52,)), (-0.55, 0.05, 0.66, 0.42, ()), (0.05, 1.75, 0.30, 0.06, (0.36,))),
                           ((-1.35, -0.25, 0.92, 0.85), (1.05, 1.70, 0.84, 1.55)), ((0.45, -0.95, 0.46), (-1.6, -0.85, 0.34))),
    "wall_b": lambda: wall(12, 3.8, ((-1.90, -1.15, 0.28, 0.55, ()), (-1.15, 0.45, 0.50, 0.0, (0.30, 0.66)), (0.45, 1.05, 0.72, 0.85, ()), (1.05, 1.80, 0.32, 0.10, (0.58,))),
                           ((-1.75, -0.95, 0.80, 1.25), (0.15, 0.80, 0.98, 0.70)), ((1.35, -0.85, 0.44),)),
    "wall_c": lambda: with_(wall(13, 2.4, ((-1.85, -1.20, 0.60, 0.30, ()), (-1.20, 0.55, 0.38, 0.0, (0.40,)), (0.55, 1.80, 0.58, 0.05, (0.66,))),
                           ((-0.45, 0.35, 0.92, 1.05), (1.25, 1.80, 0.90, 0.60)), ((-1.0, -0.90, 0.42),)), (0.75, -0.66, 1.56, 0.8)),
    "wall_d": lambda: wall(14, 5.4, ((-1.85, -0.75, 0.30, 0.0, (0.48,)), (-0.75, -0.10, 0.62, 0.9, ()), (-0.10, 1.70, 0.36, 0.05, (0.40, 0.74))),
                           ((-1.55, -0.60, 0.80, 2.1), (0.70, 1.55, 0.86, 1.5)), ()),
    "bank_a": lambda: bank(21, ((-1.30, 0.10, 0.34, 1.58), (0.02, 1.20, 0.46, 1.50)), ((-0.35, -0.50, 0.34, 0.95),)),
    "bank_b": lambda: bank(22, ((-1.30, -0.05, 0.42, 1.52), (-0.10, 0.52, 0.26, 1.58), (0.42, 1.12, 0.44, 1.38)), ((0.15, -0.52, 0.40, 0.90),)),
    "bank_c": lambda: bank(23, ((-1.24, -0.62, 0.30, 1.42), (-0.70, 0.30, 0.44, 1.57), (0.22, 1.24, 0.34, 1.50)), ((0.55, -0.48, 0.36, 0.95), (-0.95, -0.44, 0.28, 1.0)))}


def fitted(t, size):
    """In the room the piece has always had."""
    p = [v.co for _, bm in t.parts for v in bm.verts]
    x0, x1, front, back, h = size
    a0, a1, f, top = min(v.x for v in p), max(v.x for v in p), -min(v.y for v in p), max(v.z for v in p)
    for _, bm in t.parts:
        for v in bm.verts:
            c = v.co
            c.x = x0 + (c.x - a0) / (a1 - a0) * (x1 - x0)
            c.y = c.y * front / f if c.y < 0 else min(c.y, back)
            c.z = c.z * h / top if c.z > 0 else c.z
    return t


def bake(target, sets, sizes, paints, moss=None):
    kit.target(target)
    crisp.GRAIN.update({k: -1 for k in paints})
    crisp.PAINTED = {}
    crisp.MOSSY = moss or {}
    crisp.LOOKS_OF.update({n: [v for v in crisp.LOOKS if v.y < 0.45] for n in sets if n.startswith(("block", "bank"))})  # of a wall one sees the back where the ground behind it is lower
    crisp.DEEP.update({n: -0.05 for n in sets})
    crisp.INK = 0.013
    crisp.bake_all("rocks", {n: (lambda n=n: fitted(sets[n](), sizes[n]), 0) for n in sets}, paints, 2048, None, True)


if __name__ == "__main__":
    bake("painted", SETS, SIZE, PAINTS, {"rock": 1.0, "warm": 0.9, "cool": 1.0, "low": 1.0})
