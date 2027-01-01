"""The Archer, painted: the same man with a bigger hood, hands, boots and bow, and without straps and small plates."""
from brush import *


def archer(textures=True):
    m = take("archer")
    without(m, "ankle strap", "wrist strap", "belly 1", "tasset 1", "sling")
    swell(m, {"head": 1.13, "hand.L": 1.24, "hand.R": 1.30, "foot.L": 1.16, "foot.R": 1.16, "pad.L": 1.12, "pad.R": 1.14,
              "bow": (1.10, "hand.L"), "limbT": (1.16, "hand.L"), "limbB": (1.16, "hand.L"), "string": (1.16, "hand.L"), "quiver": 1.15})
    grow(m, {"blade": (1.25, 1.5, 1.0), "knee": 1.08, "buckle": 1.25})
    m.build(textures)
    return m
