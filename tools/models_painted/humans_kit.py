"""What the painted Humans share: dyes for skins, patches, and more than one cloth on a clip's trail."""
from mathutils import Vector
from scipy.spatial import cKDTree

from brush import *
from model import hang
from paint import gold, lay, leather, light, plain, steel
from shapes import norm, block, lathe, plate, rivet

BLUE = ("#f2ffff", "#26bfe8")       # the Humans' light
EMBER = ("#ffe9a8", "#ff7a14")      # and their fire
IRON, IRON_MID, IRON_PALE = "#1b1a22", "#3f3d45", "#6a655f"
BRASS = "#a8642a"


def dye(m, tones):
    """{part's name: how much lighter, or (r, g, b)}: gold, light and the owner's colour keep theirs."""
    def skin(s, k):
        def f(c):
            d = s(c)
            free = (1 - np.clip(d["team"], 0, 1)) * (d["emit"] < 0.02) * (d["metal"] < 0.5)
            d["col"] = mix(d["col"], np.clip(d["col"] * np.asarray(k, np.float32), 0, 1), free)
            return d
        return f
    for p in m.parts:
        if p.name in tones:
            p.skins = [skin(s, tones[p.name]) for s in p.skins]


def own(m, colours):
    """Takes the owner's colour off parts of the HD model and gives them one of their own: {name: colour}."""
    def wrap(skin, col):
        def f(c):
            d = dict(skin(c))
            d["col"] = mix(d["col"], steel(col)(c)["col"], d["team"])
            d["team"] = np.zeros_like(d["team"])
            return d
        return f
    for p in m.parts:
        if p.name in colours:
            p.skins = [wrap(s, colours[p.name]) if s else s for s in p.skins]


def spot(part, toward, near=0.05):
    """The place on a part that lies farthest `toward` a direction from its middle, and which way is out there."""
    v = part.hi.v
    mid = (v.min(0) + v.max(0)) / 2
    d = norm(np.asarray(toward, float)[None])[0]
    way = norm(v - mid)
    i = int((way @ d - 0.2 * np.linalg.norm(v - mid - d * ((v - mid) @ d)[:, None], axis=1)).argmax())
    q = v[np.linalg.norm(v - v[i], axis=1) < near]
    n = np.linalg.svd(q - q.mean(0))[2][2]
    return q[((q - q.mean(0)) @ n * np.sign(n @ d)).argmax()], n * np.sign(n @ d)


def press(p, onto, out, lift=0.003):
    """Beats a flat part onto another one's skin, seen along `out`: every point keeps how high it stood over its own plane."""
    o = norm(np.asarray(out, float)[None])[0]
    a = norm(np.cross(o, (0.31, 0.77, 0.55))[None])[0]
    flat = np.column_stack([a, np.cross(o, a)])
    v = onto.hi.v
    v = v[(v @ o) > np.median(v @ o) - 0.02]
    tree = cKDTree(v @ flat)
    base = np.median(p.hi.v @ o)

    def f(x):
        d, i = tree.query(x @ flat, 24)
        w = 1 / (d + 0.004)
        return x + ((((v @ o)[i] * w).sum(1) / w.sum(1)) + lift + (x @ o) - base - x @ o)[:, None] * o
    return p.warp(f)


def bolted(out, at, face, up, size=1.0, onto=None, col="#57504b", thick=0.014, rx=None, ry=None, turn=0):
    """The mended place every Human machine has: an iron patch a little askew, with bolts one can see from above."""
    p = plate(out, thick, rx=rx, ry=ry, corner=0.01, rim=0.005, lo=0.045, hi=0.009, back=False, skin=steel(col))
    lo, hi = np.min([q[:2] for q in out], 0), np.max([q[:2] for q in out], 0)
    for x in (0.16, 0.84):
        for y in (0.16, 0.84):
            p.add(rivet((lo[0] + (hi[0] - lo[0]) * x, lo[1] + (hi[1] - lo[1]) * y, 0.0), (0, 0, 1), 0.015, 0.013, steel("#a89f92")), lo=False)
    p.rot("z", turn).scale(size).face(face, up, at)
    return (press(p, onto, face, thick + 0.008) if onto is not None else p).set(name="patch", dens=1.2)


def trailing(m, chains, skip=()):
    """Hangs more bones on all clips: fn(clip's name, loops) -> [(chain, how for hang)]."""
    def more(name, loop, after):
        def f(poses, s):
            if after:
                after(poses, s)
            for chain, how in chains(name, loop):
                hang(poses, s, chain, loop, **how)
        return f
    m.clips = [(n, s, fn, loop, after if n in skip else more(n, loop, after), info) for n, s, fn, loop, after, info in m.clips]


def end(m, bone, x, y, z):
    return Vector(m.bones[bone][0]) + Vector((x, y, z))
