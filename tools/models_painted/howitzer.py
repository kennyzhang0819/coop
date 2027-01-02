"""The Howitzer, painted: turret, muzzle and wheels a size up; cables, rams, grilles and bolts left out."""
from brush import *


def howitzer(textures=True):
    m = take("howitzer")
    without(m, "mast", "hose", "tow eye", "recoil ram", "periscope", "inside")
    big = (1.11, "turret")
    swell(m, {"turret": 1.11, "gun": big, "barrel": big, "inner": big, "tip": big, "mast": big})
    grow(m, {"muzzle": (1.06, 1.20, 1.20), "sleeve": (1.0, 1.10, 1.10), "exhaust": 1.15, "launcher": 1.15, "road wheel": (1.06, 1.0, 1.06), "lamp": 1.3, "glacis": 1.04,
             "crest": (1.0, 1.12, 1.04), "fender nose": 1.07})
    import wall_clips
    wall_clips.howitzer(m)
    m.build(textures)
    return m
