"""python3.13 tools/models/build.py [name ...]: writes art3d/units/<name>.glb, all of them without names.
Every function of a file in this folder that bears the name of a picture in art/kinds is a model."""
import glob
import importlib
import inspect
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = {os.path.basename(p)[:-4] for p in glob.glob(os.path.join(HERE, "..", "..", "art", "kinds", "*.png"))} | {"pollen_drone"}


def units():
    out = {}
    for path in sorted(glob.glob(os.path.join(HERE, "*.py"))):
        name = os.path.basename(path)[:-3]
        if name in ("kit", "build"):
            continue
        for n, f in inspect.getmembers(importlib.import_module(name), inspect.isfunction):
            if f.__module__ == name and n in KINDS:
                out[n] = f
    return out


if __name__ == "__main__":
    all_units = units()
    for unit in sys.argv[1:] or all_units:
        all_units[unit]()
