"""The Thornblade, painted: helm, hands, mantle and blade a size up, the small leaves left out."""
from brush import *


def thornblade(textures=True):
    m = take("thornblade")
    without(m, "sepal", "tasset")
    swell(m, {"head": 1.15, "hand.L": 1.24, "hand.R": 1.24, "foot.L": 1.14, "foot.R": 1.14, "pad.L": 1.10, "pad.R": 1.10})
    along, at = np.array(m.bones["tip"][0]) - m.bones["blade"][0], np.array(m.bones["blade"][0])      # broader, not longer: its point is at the ground already
    along = along / np.linalg.norm(along)
    for p in m.parts:
        if p.name == "blade":
            p.warp(lambda v: v + 0.30 * ((v - at) - ((v - at) @ along)[:, None] * along))
    grow(m, {"horn": 1.06, "greave": 1.10, "vambrace": 1.14})
    m.build(textures)
    return m
