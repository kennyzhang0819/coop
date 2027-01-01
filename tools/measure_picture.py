"""Holds pictures against the rules of docs/art-units.md: python3.13 tools/measure_picture.py picture.png:x0,y0,x1,y1 ...
For a box of ground in a picture (pixels): value, darkest to lightest twentieth and middle; its spread within 3 pixels;
saturation, middle and highest twentieth. The land wants 0.18 to 0.45, at most 0.03, 0.2 to 0.35 and at most 0.45."""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

for a in sys.argv[1:]:
    f, box = a.rsplit(":", 1)
    c = np.asarray(Image.open(f).convert("RGB"), float)[:, :, :] / 255
    x0, y0, x1, y1 = map(int, box.split(","))
    c = c[y0:y1, x0:x1]
    v = c.max(-1)
    s = (v - c.min(-1)) / np.maximum(v, 1e-6)
    m = nd.uniform_filter(v, 3)
    near = np.sqrt(np.maximum(nd.uniform_filter(v * v, 3) - m * m, 0)).mean()
    p = lambda q, z: np.percentile(q, z)
    print(f"{f.split('/')[-1]:14} value {p(v, 5):.2f} {p(v, 50):.2f} {p(v, 95):.2f}   spread {near:.3f}   saturation {p(s, 50):.2f} {p(s, 95):.2f}")
