"""Builds everything the art map is made of, in both looks: python3.13 tools/hd_map/build.py [map textures decals ore rocks walls works yard]
QUICK=1 bakes at half the size in a minute, for trying things out. See docs/art-maps.md."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = {"map": ["map.py"], "textures": ["textures.py"], "decals": ["decals.py"], "ore": ["ore.py"], "rocks": ["rocks.py"], "walls": ["walls.py"], "works": ["props.py", "works"], "yard": ["props.py", "yard"], "foundry": ["foundry.py"], "foundry_plan": ["foundry_plan.py"]}
SMOOTH = {**STEPS, "textures": ["textures_smooth.py"]}  # the same, painted for the smooth look
for s in sys.argv[1:] or STEPS:
    print("==", s, flush=True)
    subprocess.run([sys.executable] + STEPS[s], cwd=HERE, check=True, env={**os.environ, "SMOOTH": "0"})
    if s not in ("map", "ore") and not s.startswith("foundry"):
        subprocess.run([sys.executable] + SMOOTH[s], cwd=HERE, check=True, env={**os.environ, "SMOOTH": "1"})
