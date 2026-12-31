"""python3.13 tools/models_hd/plants_build.py [fast] [draft] [name ...]: the Plants, as build.py does the others."""
import importlib
import sys

import model

UNITS = ["thornblade", "ironbark", "dew_lens", "sun_reed", "root_mole", "bloomwood"]

if __name__ == "__main__":
    args = sys.argv[1:]
    model.DRAFT = "draft" in args
    for name in [a for a in args if a not in ("fast", "draft")] or UNITS:
        getattr(importlib.import_module("plants_" + name), name)(textures="fast" not in args)
