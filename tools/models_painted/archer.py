"""The Archer, painted: the same man with a bigger hood, hands, boots and bow, and without straps and small plates. His face is
a mask of two planes with lit eyes."""
from brush import *
from paint import gold, lay, light, steel
from shapes import block, both, smooth


def mask(old):
    """Where the HD one is: a keel down the middle, a plane to each side, and an eye slanting across each."""
    lo, hi = old.lo.v.min(0), old.lo.v.max(0)
    x, w, top, low = hi[0] + 0.008, 0.088, hi[2] - 0.01, lo[2] - 0.012
    eye, cheek = low + (top - low) * 0.60, low + (top - low) * 0.34
    side = lambda y: x - 0.72 * y                     # how far a plane has fallen back
    face = block([(x - 0.050, 0, top), (x, 0, eye + 0.030), (x + 0.004, 0, cheek), (x - 0.030, 0, low), (side(w) - 0.02, w, top - 0.035), (side(w), w, eye + 0.01), (side(w * 0.9), w * 0.9, cheek),
                  (side(0.05) - 0.02, 0.05, low + 0.012), (x - 0.15, 0.07, top - 0.02), (x - 0.15, 0.08, cheek), (x - 0.14, 0.04, low + 0.02)], 0.006, lambda c: _sockets(c, eye), both=True)
    # a brow like a roof over both eyes, its keel gilt
    roof = block([(x + 0.016, 0, eye + 0.028), (x + 0.004, 0, eye + 0.085), (side(0.10) + 0.016, 0.10, eye + 0.062), (side(0.10) + 0.004, 0.10, eye + 0.100), (x - 0.03, 0, eye + 0.04), (side(0.10) - 0.03, 0.10, eye + 0.07)], 0.005,
                 lambda c: lay(steel("#85807f", wear=0.0)(c), gold()(c), (np.abs(c.q[:, 1]) < 0.013).astype(np.float32)), both=True)
    at = lambda y, z, out: (side(y) + out, y, z)
    lit = block([at(0.016, eye - 0.016, 0.012), at(0.082, eye + 0.018, 0.012), at(0.080, eye + 0.040, 0.010), at(0.020, eye + 0.010, 0.012), at(0.016, eye - 0.016, -0.02), at(0.082, eye + 0.018, -0.02), at(0.080, eye + 0.040, -0.02), at(0.020, eye + 0.010, -0.02)],
                0.0, light(heat=1.0, by=lambda c: smooth((0.075 - c.q[:, 1]) / 0.04)), cut=0)
    return [roof.on("head").set(name="brow", dens=1.4), face.on("head").set(name="mask", dens=1.5)] + [p.on("head").set(name="eye", dens=2.0) for p in both(lit)]


def _sockets(c, eye):
    """Iron, dark round the eyes, a gilt line down the keel and on the chin."""
    d = steel("#6a676c", wear=0.0)(c)
    y, z = np.abs(c.q[:, 1]), c.q[:, 2]
    line = eye + 0.006 + 0.45 * (y - 0.045)
    k = step(0.040, 0.022, np.abs(z - line)) * step(0.008, 0.016, y)
    d["col"] = mix(d["col"], np.tile(rgb("#17141c"), (c.n, 1)), k)
    return lay(d, gold()(c), ((y < 0.009) & (z < eye)).astype(np.float32))


def archer(textures=True):
    m = take("archer")
    new = mask(next(p for p in m.parts if p.name == "mask"))
    without(m, "ankle strap", "wrist strap", "belly 1", "tasset 1", "sling", "mask", "eye")
    m.add(new)
    swell(m, {"head": 1.13, "hand.L": 1.24, "hand.R": 1.30, "foot.L": 1.16, "foot.R": 1.16, "pad.L": 1.12, "pad.R": 1.14,
              "bow": (1.10, "hand.L"), "limbT": (1.16, "hand.L"), "limbB": (1.16, "hand.L"), "string": (1.16, "hand.L"), "quiver": 1.15})
    grow(m, {"blade": (1.25, 1.5, 1.0), "knee": 1.08, "buckle": 1.25})
    import archer_stim
    archer_stim.more(m)
    import wall_clips
    wall_clips.people(m)
    m.info["look"] = {"head": 0.8}
    m.build(textures)
    return m
