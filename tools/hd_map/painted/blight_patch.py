"""The ground round a den of the Blight, one picture to lay over any floor: python3.13 tools/hd_map/painted/blight_patch.py
-> art3d/hd/painted_foundry/blight.webp, 24 cells across, how much of it there is in alpha. The view shows it while the den stands."""
import os

import numpy as np
from PIL import Image

import ground as G
from ground import col, mix, step

SIDE, PPM = 24, 42
c = G.Canvas(100, 100, (SIDE * PPM, SIDE * PPM), PPM)
n1, n2, n3 = c.noise(11, 1), c.noise(4.5, 2), c.noise(2.0, 3)
d = np.hypot(c.x - 112, (c.y - 112) * 1.1) + (n2 - 0.5) * 5.0 + (n3 - 0.5) * 1.5
k = step(11.0, 8.5, d)
g = mix(mix(col("#6f6078") * np.ones(c.x.shape + (3,)), col("#857389"), step(0.48, 0.60, n1 * 0.5 + n2 * 0.5)), col("#564763"), step(0.44, 0.36, n2))
vein = np.minimum(np.abs(c.noise(5.0, 81, 2) - 0.5), np.abs(c.noise(3.1, 82, 2) - 0.5) * 1.4)
side = np.roll(vein, (2, -2), (0, 1)) - vein
g = mix(g, col("#41314f"), step(0.050, 0.026, vein) * 0.85)
g = mix(g, col("#8d69b0"), step(0.022, 0.012, vein) * 0.9)
g = mix(g, col("#b797d6"), step(0.010, 0.004, vein) * step(0.0, 0.004, side) * 0.8)
for bx, by in c.patches():  # blisters, each with its own light
    r = np.random.default_rng((bx + 1000, by + 1000, 3))
    for _ in range(5):
        x, y, q = (bx + r.random()) * 4, (by + r.random()) * 4, r.uniform(0.10, 0.34)
        w = c.window(x, y, q * 1.6)
        if c.x[w].size:
            u, v = (c.x[w] - x) / q, (c.y[w] - y) / q * 1.2
            e = np.hypot(u, v)
            g[w] = mix(g[w], col("#372844"), step(1.35, 1.0, e) * 0.7)
            g[w] = mix(g[w], mix(col("#7c6290") * np.ones(u.shape + (3,)), col("#b59aca"), step(0.1, 0.7, -u * 0.8 + v * 0.58)), step(1.0, 0.86, e))
rim = step(1.0, 0.2, np.abs(d - 10.2))
g = mix(g, col("#4a3a59"), rim * 0.5)
a = np.dstack([np.clip(g * 0.86, 0, 1), k * 0.94])
Image.fromarray((a * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(G.ROOT, "art3d", "hd", "painted_foundry", "blight.webp"), quality=88, method=5)
