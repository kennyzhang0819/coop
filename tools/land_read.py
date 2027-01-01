"""How the land reads: python3 tools/land_read.py <picture> ... ; pictures by tools/shot3d.gd at 1350x842 from a distance of 24, no HUD.
Beside what the owner's favourite picture of such a land gave (1 January 2027), whose ground is drawn stone by stone:
  mean 0.31  dark 0.12  light 0.64  fine 0.029  mid 0.042  pools 0.053  lines 0.090  empty 0.07
empty: the share with no drawn line within 12 pixels. pools: light and shade as large as a quarter of the picture. A guide, no law:
units must still stand out, so lines are soft in value and the ground stays darker and duller than they are. Needs numpy, scipy, pillow."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd


def read(path):
    im = Image.open(path).convert("RGB")
    im = im.resize((1350, round(im.height * 1350 / im.width)))
    light = np.asarray(im).astype(float) / 255 @ [0.2126, 0.7152, 0.0722]

    def soft(s):
        return nd.gaussian_filter(light, s)
    edge = np.hypot(nd.sobel(soft(1), 0), nd.sobel(soft(1), 1))
    return {"mean": light.mean(), "dark": np.percentile(light, 5), "light": np.percentile(light, 95), "fine": (soft(1) - soft(4)).std(), "mid": (soft(4) - soft(16)).std(),
            "pools": (soft(64) - soft(200)).std(), "lines": (edge > 0.25).mean(), "empty": (nd.maximum_filter(edge, 24) < 0.12).mean()}


for p in sys.argv[1:]:
    print("%-28s" % p.split("/")[-1], "  ".join("%s %.3f" % q for q in read(p).items()))
