"""python3.13 tools/models_hd/blight_build.py [draft] [fast] [name ...]: the Blight's units into art3d/units_hd/, as build.py does the others."""
import importlib
import sys

import blight_sculpt
import model

UNITS = ("brute", "runner", "basic", "hulk")

if __name__ == "__main__":
    args = sys.argv[1:]
    model.DRAFT = "draft" in args
    blight_sculpt.COARSE = 1.5 if model.DRAFT else 1.0
    for name in [a for a in args if a not in ("fast", "draft")] or UNITS:
        getattr(importlib.import_module("blight_" + name), name)(textures="fast" not in args)
