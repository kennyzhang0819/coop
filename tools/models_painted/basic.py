"""The Shambler, painted: a big drooping head, big hands and feet, his lamp before him. One look of his three."""
from brush import *


def louder(skin, eye):
    """He is small: the owner's cloth lighter, the eyes nearly white in the middle."""
    def f(c):
        d = skin(c)
        d["col"] = np.clip(d["col"] * (1 + 0.45 * np.clip(d["team"], 0, 1))[:, None], 0, 1)
        if eye:
            d["col"] = mix(np.tile(rgb("#ff5a1e"), (c.n, 1)), np.tile(rgb("#ffe9a0"), (c.n, 1)), step(0.2, 0.8, d["col"].mean(1)))
            d["emit"][:] = 1.0
        return d
    return f


def basic(textures=True):
    m = take("basic")
    without(m, "splinter")
    for p in m.parts:
        p.skins = [louder(s, p.name == "eye") for s in p.skins]
    swell(m, {"head": 1.10, "jaw": (1.10, "head"), "hand.L": 1.32, "hand.R": 1.32, "foot.L": 1.20, "foot.R": 1.20})
    grow(m, {"eye": 1.25})
    m.build(textures)
    return m
