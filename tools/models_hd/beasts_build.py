"""python3.13 tools/models_hd/beasts_build.py [fast] [draft] [name ...]: as build.py, for the Beasts."""
import importlib
import sys

import model

UNITS = ("wolf", "quillback", "rhino", "moth", "ore_beetle", "great_den")

if __name__ == "__main__":
    args = sys.argv[1:]
    model.DRAFT = "draft" in args
    for name in [a for a in args if a not in ("fast", "draft")] or UNITS:
        getattr(importlib.import_module("beasts_" + name.replace("ore_", "").replace("great_", "")), name)(textures="fast" not in args)
