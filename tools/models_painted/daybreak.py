"""The Daybreak: the Cruiser's hull in ivory and pale gold, white oars, and behind the king's head a sun. There is one of her."""
import math

import cruiser
from humans_men import *


def sun(m):
    """A wheel of rays that leans back as he does, to be seen from above."""
    at = V(1.24, 0, 1.66)
    lean = math.radians(50)
    n, up = V(math.cos(lean), 0, math.sin(lean)), V(-math.sin(lean), 0, math.cos(lean))
    m.bone("sun", at, "head")
    out = []
    for i in range(13):
        a = TAU * (i + 0.5) / 13 - TAU / 4
        d = V(0, 1, 0) * math.cos(a) + up * math.sin(a)
        if i % 13 == 12 or math.sin(a) < -0.55:
            continue
        long = i % 2 == 0
        l = 0.40 if long else 0.26
        ray = plate([(-0.060, 0.0), (-0.070, l * 0.35), (0.0, l), (0.070, l * 0.35), (0.060, 0.0)], 0.030, keel=0.22, corner=0.006, rim=0.007, lo=0.10, hi=0.012,
                    skin=(lambda c: lay(gold()(c), light("#ffffff", "#ffd873", by=lambda c: 0.55 + 0 * c.q[:, 0])(c), (c.rim > 0.022).astype(np.float32))) if long else gold())
        out.append(ray.face(tuple(n), tuple(d), tuple(at + d * 0.42)).set(name="ray", ghost=True))
    disc = lathe([(-0.025, 0.0), (-0.025, 0.45), (0.025, 0.45), (0.035, 0.38), (0.012, 0.36), (0.012, 0.0)], 20, 96, lambda c: lay(gold()(c), light("#fffdf0", "#ffc64a", by=lambda c: np.clip(1.25 - c.q[:, 2] / 0.40, 0, 1))(c), ((c.q[:, 2] < 0.355) & (c.q[:, 0] > 0)).astype(np.float32)), 0.006)
    out.append(disc.aim(tuple(n)).move(*at).set(name="sun", ghost=True))
    return [p.on("sun") for p in out]


def daybreak(textures=True):
    cruiser.WALNUT, cruiser.LEAD, cruiser.IRON_MID = "#b3a587", "#bd9a4e", "#8c7a58"
    cruiser.BLUE = ("#ffffff", "#ffe9b4")
    return cruiser.build("daybreak", textures, sun, larger=1.35)
