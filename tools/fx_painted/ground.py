"""The mean colour of each painted ground, for the dust that flies from it: python3 tools/fx_painted/ground.py
Reads art3d/hd/**/ground_*.webp, writes art3d/fx/ground.json (linear light). Run it after a change to a ground."""
import glob, json, os
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
out = {}
for f in sorted(glob.glob(ROOT + "/art3d/hd/**/ground_*.webp", recursive=True)):
    name = os.path.relpath(f, ROOT + "/art3d/hd")[:-5].replace(os.sep, "/")
    if name.endswith("_n") or name.startswith("smooth"):
        continue
    a = np.asarray(Image.open(f).convert("RGB").resize((64, 64), Image.BOX), float) / 255
    out[name] = [round(float(c), 4) for c in (a ** 2.2).reshape(-1, 3).mean(0)]
json.dump(out, open(ROOT + "/art3d/fx/ground.json", "w"), indent=1, sort_keys=True)
print(len(out), "grounds")
