"""The Brute, painted: head, open hand and headstone larger, the splinters fewer and thicker, no lace, links or nails."""
from brush import *


def brute(textures=True):
    m = take("brute")
    without(m, "bolt", "growth 5", "growth 6", "flank rib", "rib")
    swell(m, {"head": 1.16, "jaw": (1.16, "head"), "hand.L": 1.22, "foot.L": 1.10, "foot.R": 1.10, "maul": (1.14, "maul"), "tip": (1.14, "maul")})
    grow(m, {"growth 0": (1.25, 1.25, 1.05), "growth 2": (1.25, 1.25, 1.05), "growth 3": (1.2, 1.2, 1.05), "eye": 1.2, "claw": 1.35, "toe": 1.2, "tusk": 1.2})
    m.build(textures)
    return m
