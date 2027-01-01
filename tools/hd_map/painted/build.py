"""Builds the painted moor, art3d/hd/painted/ and its plan: python3.13 tools/hd_map/painted/build.py [leaves plan ground stones flora places riches clouds]
In this order: the plan needs the crowns of leaves.py, the ground paints the shade of what the plan names. QUICK=1: a rough one, faster.
Needs: python3.13 -m pip install bpy numpy scipy pillow. See docs/painted.md."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for s in sys.argv[1:] or ("leaves", "plan", "ground", "stones", "flora", "places", "riches", "clouds"):
    print("==", s, flush=True)
    subprocess.run([sys.executable, os.path.join(HERE, s + ".py")], check=True)
