"""The Dire Wolf, painted: a smooth hide in clean zones with a few big locks where fur would stand off, the mane two dozen broad blades in the owner's colour that read as one
flame, and the bare ribs that stand out of his back a size up, for they are what one knows him by."""
from brush import *


MANE = []
for x, z, l, w, bone in ((0.45, 0.895, 0.20, 0.12, "neck"), (0.37, 0.90, 0.30, 0.16, "mane"), (0.27, 0.875, 0.36, 0.19, "mane"), (0.17, 0.83, 0.36, 0.20, "mane2"), (0.07, 0.765, 0.30, 0.18, "mane2")):
    MANE += [((x - 0.03, 0.125, z - 0.105), (-1, 0.45, -0.22), l * 0.95, w, (0.1, 1, 0.45), bone), ((x - 0.01, 0.070, z - 0.045), (-1, 0.36, 0.22), l, w, (0.3, 0.75, 1), bone),
             ((x, 0, z - 0.03), (-1, 0, 0.55), l * 1.05, w, (0.5, 0, 1), bone)]
RUFF = [((0.40, 0.125, 0.70), (-0.8, 0.34, -0.55), 0.24, 0.14, (0, 1, 0.1), "neck"), ((0.37, 0.115, 0.61), (-0.8, 0.26, -0.8), 0.24, 0.14, (0, 1, 0), "neck"), ((0.27, 0.175, 0.56), (-0.85, 0.16, -0.65), 0.24, 0.15, (0, 1, 0), "chest"),
        ((0.38, 0.050, 0.55), (-0.6, 0.18, -1), 0.24, 0.13, (1, 0.5, -0.4), "chest")]
HAM = [((-0.24, 0.170, 0.47), (-0.9, 0.10, -0.5), 0.20, 0.13, (0, 1, 0.1), "legB.L"), ((-0.18, 0.165, 0.35), (-0.9, 0.06, -0.3), 0.15, 0.10, (0, 1, 0), "legB.L"), ((0.11, 0.185, 0.36), (-0.95, 0.06, -0.3), 0.13, 0.09, (0, 1, 0), "legF.L"),
       ((0.02, 0.05, 0.37), (-0.9, 0.05, -0.45), 0.18, 0.13, (0, 0.4, -1), "chest")]
TAIL = [((-0.36, 0, 0.535), (-1, 0, 0.10), 0.26, 0.13, (0.1, 0, 1), "tail"), ((-0.46, 0, 0.525), (-1, 0, 0.22), 0.27, 0.17, (0.2, 0, 1), "tail2"), ((-0.44, 0.022, 0.50), (-1, 0.14, 0.0), 0.27, 0.15, (0, 1, 0.2), "tail2"),
        ((-0.46, 0, 0.475), (-1, 0, -0.10), 0.26, 0.15, (0, 0, -1), "tail3")]


def grey(f, hd_):
    """The coat with less violet in it, as the painted light brings its own, darker, in clean zones: saddle, flank, pale legs. The
    face keeps its marks and gets a dark brow."""
    def g(P):
        x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
        t = lambda c: np.tile(rgb(c), (len(P), 1))
        q = (np.column_stack([x, y, z]) - hd_.PIV) / hd_.S + hd_.PIV
        a = mix(t("#5b575e"), t("#77737a"), step(0.36, 0.28, z))
        a = mix(a, f(P), step(0.38, 0.44, q[:, 0]) * step(0.60, 0.64, q[:, 2]))
        m = a.mean(1, keepdims=True)
        a = (m + (a - m) * 0.45) * 0.84
        saddle = step(0.50, 0.53, z + 0.10 * x + 0.02 * np.sin(x * 17)) * step(0.20, 0.15, x)
        brow = step(0.755, 0.775, q[:, 2] + 0.16 * (q[:, 0] - 0.5)) * step(0.42, 0.46, q[:, 0]) * step(0.66, 0.60, q[:, 0])
        return mix(a, t("#2c2a31"), np.maximum(saddle, brow) * 0.85)
    return g


def furred(skin, coat, hd_):
    """The red of the mouth ran down the throat: behind the jaw it is coat."""
    def s(c):
        d = skin(c)
        q = (c.P - hd_.PIV) / hd_.S + hd_.PIV
        d["col"] = mix(d["col"], coat(c.P) * 0.85, step(0.63, 0.59, q[:, 0]))
        return d
    return s


def wolf(textures=True):
    import wolf as hd
    hd.coat = coat = grey(hd.coat, hd)
    m = take("wolf")
    without(m, "lock")
    trunk = m.parts[0]
    trunk.skins[0] = furred(trunk.skins[0], coat, hd)
    stump = [p for p in m.parts if p.bone == "rib1.R"]
    assert len(stump) == 1
    stump[0].skins = [hd.bone("#dccba4", "#a08868", "#b89a78", 0.17, 0.5)]
    m.add(blades(MANE, hair("#a0a0a0", team=1.0), "mane"), blades(RUFF, hair("#767178"), "ruff"), blades(HAM, hair("#4c4950"), "ham"), blades(TAIL, hair("#46434b", tip=1.7), "brush"))
    ribs = {f"rib{i}.{s}": 1.25 for i in range(4) for s in "LR"}
    swell(m, {"head": 1.14, "jaw": (1.14, "head"), "ear.L": (1.14, "head"), "ear.R": (1.14, "head"), "pawF.L": 1.22, "pawF.R": 1.22, "pawB.L": 1.18, "pawB.R": 1.18, "tip": (1.14, "head"), **ribs})
    m.build(textures)
    return m
