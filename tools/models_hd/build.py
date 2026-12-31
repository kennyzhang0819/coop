"""python3.13 tools/models_hd/build.py [fast] [draft] [name ...]: writes art3d/units_hd/.
fast leaves the textures as they are, draft bakes them at half the size in a quarter of the time."""
import sys

import model

from archer import archer
from howitzer import howitzer

UNITS = {"archer": archer, "howitzer": howitzer}

if __name__ == "__main__":
    args = sys.argv[1:]
    fast = "fast" in args
    model.DRAFT = "draft" in args
    for name in [a for a in args if a not in ("fast", "draft")] or UNITS:
        UNITS[name](textures=not fast)
