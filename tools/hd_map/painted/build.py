"""Builds the painted moor, art3d/hd/painted/ and its plan: python3.13 tools/hd_map/painted/build.py [step ...], a step is a script here
In this order: the plan asks every piece how large it is, the ground paints the shade of what the plan names, and bodies.py lays its stones over it. QUICK=1: a rough one, faster.
Needs: python3.13 -m pip install bpy numpy scipy pillow. See docs/painted.md."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for s in sys.argv[1:] or ("leaves", "stones", "cliffs", "flora", "lilies", "flames", "riches", "clouds", "moor_props", "near", "blight_patch", "moor_plan", "ground", "bodies"):
    print("==", s, flush=True)
    subprocess.run([sys.executable, os.path.join(HERE, s + ".py")], check=True)
