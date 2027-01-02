"""The light of the day on a painted ground, a picture of 256 x 256, a dot a cell, half of it a whole: python3.13 tools/hd_map/painted/light.py
[map ...] -> art3d/hd/<ground of the map>/light/{c2,c1,a}.webp, in a second. The pictures of the ground hold no light, only shade; painted_day.gdshaderinc
lays this on, on the ground as on all that lies and stands there. So a change here wants no bake. The game takes c2, `-- light=c1` another.
c2: it gathers at the places that matter, wide and weak; c1: narrower and stronger; a: wide drifts that know no places."""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
FROM, WIDE = -8, 256  # of a map of 240 x 240; `fit` has those of others
# cool and warm of `a`
DAYS = {"moor": ((0.66, 0.80, 0.78), (1.02, 1.04, 0.86)), "foundry": ((0.64, 0.73, 0.80), (0.98, 0.94, 0.86)), "mesa": ((0.87, 0.81, 0.765), (1.02, 0.93, 0.80))}
DAYS["last_gate"] = DAYS["moor"]
RANGE = {"moor": ((0.57, 0.74, 0.755), (1.42, 1.27, 0.94)), "foundry": ((0.58, 0.70, 0.81), (1.19, 1.12, 0.96)), "mesa": ((0.80, 0.75, 0.755), (1.10, 0.99, 0.82))}  # cool and warm of c1 and c2; the foundry keeps its blue evening
RANGE["last_gate"] = ((0.90, 1.00, 0.86), (1.66, 1.46, 1.04))  # a bright day, since dusk falls in a run (view/hd_painted/gate.gd)
GATHERED = {"c1": (8.5, 0.02, 0.88, 0.02, 20), "c2": (13.0, 0.10, 0.60, 0.04, 26)}  # how wide a light is, cells; what lies between; how strong; drifts; cells between two


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


WATER = np.array([0.85, 0.92, 0.82])  # water has its own light: painted_water.gdshader lays this on, and none of the above


def fit(name):
    """The square the pictures of a map cover, as ground.fit has it."""
    global FROM, WIDE
    w, h = json.load(open(os.path.join(ROOT, "data/maps/%s.json" % name)))["size"]
    WIDE = -(-(max(w, h) + 16) // 32) * 32
    FROM = (w - WIDE) // 2


def places(name, plan, apart=20):
    """Where light gathers: [x, y, how strong], none within `apart` cells of a stronger one."""
    m = json.load(open(os.path.join(ROOT, "data/maps/%s.json" % name)))
    all_ = [(*q[:2], 1.0) for q in m["starts"] + m["expands"]] + [(*q[:2], 0.9) for q in m["objectives"] + m["enemy"]["halls"]]
    all_ += [(f[0], f[1], 0.6) for f in plan["floors"] + plan["squares"]] + [(q["at"][0], q["at"][1], 0.5) for q in m["places"] if "ramp" in q["kind"]]
    out = []
    for x, y, k in all_:
        if all(np.hypot(x - a, y - b) > apart for a, b, _ in out):
            out.append((x, y, k))
    return out


def gathered(name, how, plan, far, bend, r):
    """Light that gathers at places, wide, each drawn out its own way and bent, so that none has a rim or is round."""
    wide, between, much, drift, apart = GATHERED[how]
    y, x = np.mgrid[0:WIDE, 0:WIDE] + 0.5 + FROM
    bend = [0.55 * q + nd.zoom(r.normal(0, 1, (14, 14)), WIDE / 14, order=3) * 4.5 for q in bend]
    sum_ = np.zeros((WIDE, WIDE))
    for a, b, k in places(name, plan, apart):
        t, long = r.uniform(0, np.pi), r.uniform(1.0, 1.35)
        p, q = (w - w[int(b) - FROM, int(a) - FROM] for w in bend)
        u, v = (x + p - a) * np.cos(t) + (y + q - b) * np.sin(t), -(x + p - a) * np.sin(t) + (y + q - b) * np.cos(t)
        sum_ += k * np.exp(-((u / long) ** 2 + (v * long ** 0.5) ** 2) / (2 * (wide * r.uniform(0.85, 1.2)) ** 2))
    k = nd.gaussian_filter(sum_ / (1 + 0.35 * sum_), wide * 0.45)
    k = (k - np.percentile(k, 3)) / (np.percentile(k, 98) - np.percentile(k, 3))
    return np.clip(between + much * np.clip(k, 0, 1.1) + drift * far, 0, 1.15)[..., None]


def day(name, how, plan):
    """The light, a dot a cell."""
    fit(name)
    cool, warm = (np.array(q) for q in DAYS[name])
    r = np.random.default_rng(plan["seed"] + 5)
    y, x = np.mgrid[0:WIDE, 0:WIDE] + 0.5
    bend = [nd.zoom(r.normal(0, 1, (7, 7)), WIDE / 7, order=3) * 13 for _ in range(2)]  # so that no drift is round
    far = np.zeros((WIDE, WIDE))
    for cells, much in ((62, 1.0), (34, 0.45)):
        n = WIDE // cells + 5
        g = nd.zoom(r.normal(0, 1, (n, n)), 8, order=3)
        far += much * nd.map_coordinates(g, [((y + bend[0]) / cells + 1.5) * 8, ((x * 0.8 + bend[1]) / cells + 1.5) * 8], order=1, mode="nearest")
    far = nd.gaussian_filter((far - far.mean()) / far.std(), 5)
    if how in GATHERED:
        cool, warm = (np.array(q) for q in RANGE[name])
        return cool + (warm - cool) * gathered(name, how, plan, far, bend, r)
    near = np.zeros((WIDE, WIDE))  # a little lighter along the ways
    for q in plan["roads"]:
        for (a, b), (c, d) in zip(q["line"], q["line"][1:]):
            for t in np.linspace(0, 1, 9):
                near[int(b + (d - b) * t) - FROM, int(a + (c - a) * t) - FROM] = 1
    near = nd.gaussian_filter(near, 11)
    near = near / near.max()
    k = np.clip(0.5 + 0.31 * far + 0.28 * (near - near.mean()), 0, 1)[..., None]
    return cool + (warm - cool) * k


def at(a, x, y):
    """The light at places."""
    return np.stack([nd.map_coordinates(a[..., i], [y - FROM - 0.5, x - FROM - 0.5], order=1, mode="nearest") for i in range(3)], -1)


def main(names):
    for name in names:
        plan = json.load(open(os.path.join(ROOT, "data/land/painted/%s.json" % name)))
        folder = os.path.join(ROOT, "art3d/hd", plan["ground"], "light")
        os.makedirs(folder, exist_ok=True)
        for how in ("c2", "c1", "a"):
            a = day(name, how, plan)
            Image.fromarray((np.clip(a / 2, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(folder, how + ".webp"), lossless=True)
            print(name, how, "on average", a.mean((0, 1)).round(2), "spread", a.std((0, 1)).round(2))


if __name__ == "__main__":
    main(sys.argv[1:] or ("moor", "foundry", "mesa", "last_gate"))
