"""python3.13 tools/models/build.py [name ...]: writes art3d/units/<name>.glb, all of them without names.
Every function of a file in this folder that bears the name of a kind (its `art`) in data/units.json is a model."""
import glob
import json
import importlib
import inspect
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS = {d.get("art", k) for k, d in json.load(open(os.path.join(HERE, "..", "..", "data", "units.json"))).items()} | {"pollen_drone", "maggot", "pod"} # the last ones are no units of their own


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
