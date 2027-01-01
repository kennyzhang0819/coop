"""The Quillback, painted: five tiers of broad blades like a rising sun, pale with one dark band and the owner's colour on the
points; under them a smooth barrel, big digging hands and the mask of bone."""
import math

from brush import *


def tiers():
    """(place along the back, how far it leans back, length, blades to a side, how far round, bone), the front one upright."""
    out = []
    for i, (x, lean, l, n, spread, bone) in enumerate(((0.04, 14, 0.52, 3, 74, "fan0"), (-0.13, 42, 0.70, 3, 80, "fan1"), (-0.21, 66, 0.44, 1, 42, "fan1"), (-0.30, 60, 0.64, 3, 78, "fan2"), (-0.45, 80, 0.50, 2, 62, "fan2"))):
        for k in range(n + 1):
            a = math.radians(spread * (k + (0.28 if i in (1, 4) and k else 0)) / n)
            ln = math.radians(lean + 9 * math.sin(a))
            p = (x, 0.19 * math.sin(a), 0.50 + 0.17 * math.cos(a) - (0, 0, 0.03, 0.07, 0.15)[i])
            d = (-math.sin(ln), math.sin(a) * math.cos(ln) * 1.05, math.cos(a) * math.cos(ln) + 0.10)
            out.append((p, d, l * (1 - 0.30 * math.sin(a) ** 2), (0.20, 0.25, 0.25, 0.25, 0.25)[i] - 0.02 * k, (0.9, 0.25 * math.sin(a), 0.55), "shot" if i == 1 and k % 2 else bone))
    return out


def quill(c):
    """Dark root, pale blade, one dark band, and the owner's point over more than a third of it."""
    s, x = c.q[:, 2], np.abs(c.q[:, 1])
    t = s - 0.06 * x
    a = mix(np.tile(rgb("#4a2f20"), (c.n, 1)), np.tile(rgb("#c9a873"), (c.n, 1)), step(0.20, 0.32, t))
    a = mix(a, np.tile(rgb("#3a241a"), (c.n, 1)), step(0.52, 0.55, t))
    team = step(0.60, 0.63, t)
    a = mix(a, np.tile(np.array((0.60, 0.59, 0.61), np.float32), (c.n, 1)) * (1 + 0.35 * step(0.80, 0.9, s))[:, None], team)
    a = a * ((1 + 0.14 * (c.q[:, 0] - 0.5)) * (1 - 0.18 * step(0.12, 0.0, x)))[:, None]
    d = paint.plain(c, np.clip(a, 0, 1), 0.8, 0.0, 0.0, edgy=0.45)
    d["team"] = team
    return d


def brown(f, hd_):
    """Three clean zones: a pale hood, warm brown flanks, dark hands and back, so that the pale quills stand on something dark."""
    def g(P):
        x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
        t = lambda c: np.tile(rgb(c), (len(P), 1))
        wob = 0.018 * np.sin(x * 21 + y * 9) + 0.010 * np.sin(z * 37)
        a = t("#7d4f2c")
        a = mix(a, t("#b98a52"), step(0.27, 0.30, x + 0.25 * (z - 0.45) + wob))
        a = mix(a, t("#4a2e20"), step(0.24, 0.17, z + wob))
        a = mix(a, t("#38231b"), np.maximum(step(0.53, 0.56, z + wob + 0.10 * np.clip(-x, 0, 1)) * step(0.20, 0.16, x + wob), 0))
        return mix(a, t("#22150f"), step(0.090, 0.060, np.linalg.norm(np.column_stack([x, y, z]) - hd_.EYE, axis=1)) * 0.95)
    return g


RUFF = [((0.43, 0, 0.690), (-1, 0, 0.20), 0.30, 0.23, (0.4, 0, 1), "chest"), ((0.41, 0.115, 0.655), (-1, 0.22, 0.05), 0.31, 0.22, (0.3, 0.8, 1), "chest"), ((0.40, 0.195, 0.540), (-1, 0.22, -0.20), 0.31, 0.22, (0.2, 1, 0.2), "chest"),
        ((0.40, 0.175, 0.415), (-0.9, 0.15, -0.45), 0.28, 0.19, (0.2, 1, -0.3), "chest")]
HAM = [((-0.28, 0.300, 0.42), (-0.9, 0.10, -0.45), 0.22, 0.16, (0, 1, 0), "legB.L"), ((-0.24, 0.320, 0.28), (-0.9, 0.05, -0.35), 0.18, 0.13, (0, 1, 0), "legB.L"), ((0.15, 0.310, 0.34), (-0.95, 0.05, -0.35), 0.18, 0.13, (0, 1, 0), "legF.L"),
       ((-0.58, 0, 0.40), (-1, 0, -0.25), 0.20, 0.16, (-0.3, 0, 1), "body")]


def quillback(textures=True):
    import quillback as hd
    hd.coat = brown(hd.coat, hd)
    m = take("quillback")
    without(m, "lock", "0", "1", "2", "3")
    m.add(blades(tiers(), quill, "quill", thick=0.22, bow=0.02, lo=(6, 6), root=0.55), blades(RUFF, hair("#c0935a"), "ruff"), blades(HAM, hair("#6a4226"), "ham"))
    swell(m, {"head": 1.12, "jaw": (1.12, "head"), "ear.L": (1.12, "head"), "ear.R": (1.12, "head"), "pawF.L": 1.22, "pawF.R": 1.22, "pawB.L": 1.14, "pawB.R": 1.14})
    m.build(textures)
    return m
