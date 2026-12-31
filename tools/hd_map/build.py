"""Builds everything the art map is made of: python3.13 tools/hd_map/build.py [map textures decals ore rocks walls works yard]
QUICK=1 bakes at half the size in a minute, for trying things out. See docs/art-maps.md."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = {"map": ["map.py"], "textures": ["textures.py"], "decals": ["decals.py"], "ore": ["ore.py"], "rocks": ["rocks.py"], "walls": ["walls.py"], "works": ["props.py", "works"], "yard": ["props.py", "yard"]}
for s in sys.argv[1:] or STEPS:
    print("==", s, flush=True)
    subprocess.run([sys.executable] + STEPS[s], cwd=HERE, check=True)
