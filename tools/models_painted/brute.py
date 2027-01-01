"""The Brute, painted: jaw, teeth, open hand and headstone larger, the splinters fewer and thicker."""
from brush import *


def bony(skin):
    """The same skin, its pale places old bone: a greyish beige, a step under what they were, so that the eyes are the brightest."""
    def f(c):
        d = skin(c)
        pale = step(0.42, 0.60, d["col"].mean(1))
        d["col"] = mix(d["col"], d["col"].mean(1, keepdims=True) * np.array((0.96, 0.91, 0.81), np.float32), pale)
        d["edge"] = np.tile(rgb("#a89f8d"), (c.n, 1))
        return d
    return f


def brute(textures=True):
    m = take("brute")
    without(m, "bolt", "growth 5", "growth 6", "flank rib", "rib")
    for p in m.parts:
        if p.name in ("head", "teeth", "jaw"):
            p.skins = [bony(s) for s in p.skins]
    swell(m, {"head": 1.16, "jaw": (1.16, "head"), "hand.L": 1.22, "foot.L": 1.10, "foot.R": 1.10, "maul": (1.14, "maul"), "tip": (1.14, "maul")})
    grow(m, {"growth 0": (1.25, 1.25, 1.05), "growth 2": (1.25, 1.25, 1.05), "growth 3": (1.2, 1.2, 1.05), "eye": 1.35, "tusk": 1.45, "teeth": (1.06, 1.06, 1.35), "jaw": (1.05, 1.10, 1.08),
             "claw": 1.35, "toe": 1.2})
    m.build(textures)
    return m
