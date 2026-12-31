"""Builds all the mesa's look is made of: python3.13 tools/hd_mesa/build.py [ground decals mesa_cliffs ...], two at a time.
QUICK=1 bakes at half the size, for trying things out. Needs bpy numpy scipy pillow scikit-image. See docs/art-maps.md, The mesa."""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
STEPS = {"ground": ["textures.py"], "decals": ["decals.py"]}
STEPS.update({s: ["rocks.py", s] for s in ("mesa_cliffs", "mesa_ledges", "mesa_stones")})
STEPS.update({s: ["temple.py", s] for s in ("mesa_walls", "mesa_temple", "mesa_bones")})
STEPS.update({s: ["props.py", s] for s in ("mesa_yard", "mesa_cloth", "mesa_green")})


def run(s):
    t = time.time()
    p = subprocess.run([sys.executable] + STEPS[s], cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    print(f"{s}: {'done' if p.returncode == 0 else 'FAILED'} in {time.time() - t:.0f}s", flush=True)
    if p.returncode:
        print(p.stdout[-2000:])
    return p.returncode


with ThreadPoolExecutor(2) as pool:
    sys.exit(max(pool.map(run, sys.argv[1:] or STEPS)))
