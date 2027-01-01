"""Four fields of soft noise that lie in the water as its sky: python3.13 tools/hd_map/painted/clouds.py"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import textures as T
from textures import Tile, step

T.target("painted")
t = Tile(49)
T.put("clouds", np.dstack([step(0.1, 0.9, t.noise(1, k, 2.0)) for k in (9, 14, 8, 24)])[::2, ::2], 92)
