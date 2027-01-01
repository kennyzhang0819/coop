"""The Shambler, painted: a big drooping head, big hands and feet, his lamp before him. One look of his three."""
from brush import *


def basic(textures=True):
    m = take("basic")
    without(m, "splinter")
    swell(m, {"head": 1.10, "jaw": (1.10, "head"), "hand.L": 1.32, "hand.R": 1.32, "foot.L": 1.20, "foot.R": 1.20})
    grow(m, {"eye": 1.25})
    m.build(textures)
    return m
