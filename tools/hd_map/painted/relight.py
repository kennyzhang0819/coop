"""Another light of the day on a painted ground that is baked already, in seconds: python3.13 tools/hd_map/painted/relight.py <map> <smeared|removed>
It takes the day out of the pictures (day.webp holds it) and lays a new one on; the shade of cliffs and trees stays. Writes over
ground_*, light, day, dust .webp and tufts_*.bin: always from the pictures as git has them (HEAD), never from its own."""
import io
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
FROM, SIDE, PPM, EDGE, WIDE = -8, 64, 31, 32, 256  # of a map of 240 x 240, ground.fit
# an even light, and how far drifts go to either side of it: toward cool, toward warm
DAYS = {"moor": ((0.81, 0.91, 0.82), (0.66, 0.80, 0.78), (1.02, 1.04, 0.86)), "foundry": ((0.82, 0.84, 0.82), (0.68, 0.75, 0.79), (1.00, 0.94, 0.84)), "mesa": ((0.95, 0.875, 0.785), (0.87, 0.81, 0.765), (1.02, 0.93, 0.80))}


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def day(name, how, plan):
    """The new day, a dot a cell."""
    even, cool, warm = (np.array(q) for q in DAYS[name])
    if how == "removed":
        return np.broadcast_to(even, (WIDE, WIDE, 3)).copy()
    r = np.random.default_rng(plan["seed"] + 5)
    y, x = np.mgrid[0:WIDE, 0:WIDE] + 0.5
    bend = [nd.zoom(r.normal(0, 1, (7, 7)), WIDE / 7, order=3) * 13 for _ in range(2)]  # so that no drift is round
    far = np.zeros((WIDE, WIDE))
    for cells, much in ((62, 1.0), (34, 0.45)):
        n = WIDE // cells + 5
        g = nd.zoom(r.normal(0, 1, (n, n)), 8, order=3)
        far += much * nd.map_coordinates(g, [((y + bend[0]) / cells + 1.5) * 8, ((x * 0.8 + bend[1]) / cells + 1.5) * 8], order=1, mode="nearest")
    far = nd.gaussian_filter((far - far.mean()) / far.std(), 5)
    near = np.zeros((WIDE, WIDE))  # a little lighter along the ways
    for q in plan["roads"]:
        for (a, b), (c, d) in zip(q["line"], q["line"][1:]):
            for t in np.linspace(0, 1, 9):
                near[int(b + (d - b) * t) - FROM, int(a + (c - a) * t) - FROM] = 1
    near = nd.gaussian_filter(near, 11)
    near = near / near.max()
    k = np.clip(0.5 + 0.31 * far + 0.28 * (near - near.mean()), 0, 1)[..., None]
    return cool + (warm - cool) * k


def raw(path):
    return subprocess.run(["git", "-C", ROOT, "show", "HEAD:" + path], capture_output=True, check=True).stdout


def read(path):
    return np.asarray(Image.open(io.BytesIO(raw(path))).convert("RGB")).astype(np.float32) / 255


def at(a, x, y, per=1):
    """A picture of the whole land, `per` dots a cell, at places."""
    return np.stack([nd.map_coordinates(a[..., i], [(y - FROM) * per - 0.5, (x - FROM) * per - 0.5], order=1, mode="nearest") for i in range(a.shape[-1])], -1)


def tile(job):
    folder, name, ratio, keep = job
    v, u = np.mgrid[0:2048, 0:2048]
    x, y = FROM + int(name[1]) * SIDE + (u + 0.5 - EDGE) / PPM, FROM + int(name[0]) * SIDE + (v + 0.5 - EDGE) / PPM
    a = (read(folder + "ground_%s.webp" % name) - 0.03) / 0.84  # as ground.save pressed it
    grey = a.mean(2, keepdims=True)
    a = np.maximum(grey + (a - grey) / 0.94, 0)
    k = at(keep[..., None], x, y, 5)
    a = np.clip(a * (at(ratio, x, y) * (1 - k) + k), 0, None)
    grey = a.mean(2, keepdims=True)
    a = np.clip((grey + (a - grey) * 0.94) * 0.84 + 0.03, 0, 1)
    Image.fromarray((a * 255 + 0.5).astype(np.uint8)).save(os.path.join(ROOT, folder, "ground_%s.webp" % name), quality=92, method=4)


def main(name, how):
    plan = json.load(open(os.path.join(ROOT, "data/land/painted/%s.json" % name)))
    folder = "art3d/hd/" + plan["ground"]
    old = read(folder + "day.webp") * 2
    new = day(name, how, plan)
    ratio = new / np.maximum(old, 0.05)
    light = read(folder + "light.webp") * 2
    wet = nd.gaussian_filter((np.abs(light - 1).max(2) < 0.05).astype(np.float32), 0.6) if name == "moor" else np.zeros(light.shape[:2], np.float32)  # water has its own light
    if plan.get("molten"):  # what shines by itself
        y, x = (np.mgrid[0:1280, 0:1280] + 0.5) / 5 + FROM
        for q in plan["molten"]:
            for (a, b), (c, d) in zip(q["line"], q["line"][1:]):
                t = np.clip(((x - a) * (c - a) + (y - b) * (d - b)) / max(1e-6, (c - a) ** 2 + (d - b) ** 2), 0, 1)
                wet = np.maximum(wet, step(q["wide"] + 0.5, q["wide"], np.hypot(x - a - t * (c - a), y - b - t * (d - b))))
    with ProcessPoolExecutor(4) as them:
        list(them.map(tile, [(folder, "%d%d" % (r, c), ratio, wet) for r in range(4) for c in range(4)]))
    put = lambda f, a, **how: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(ROOT, folder, f), **how)
    put("day.webp", new / 2, lossless=True)
    wide = np.stack([nd.zoom(ratio[..., i], 5, order=1) for i in range(3)], -1)
    put("light.webp", light * (wide * (1 - wet[..., None]) + wet[..., None]) / 2, quality=94, method=5)
    dust = np.asarray(Image.open(io.BytesIO(raw(folder + "dust.webp"))).convert("RGBA")).astype(np.float32) / 255
    dust[..., :3] *= ratio
    put("dust.webp", dust, lossless=True, exact=True)
    for r in range(4):
        for c in range(4):
            f = folder + "tufts_%d%d.bin" % (r, c)
            a = np.frombuffer(raw(f), "<f4").reshape(-1, 9).copy()
            if len(a):
                a[:, 5:8] = np.clip(a[:, 5:8] * at(ratio, a[:, 0], a[:, 1]), 0, 1)
            a.tofile(os.path.join(ROOT, f))
    print(name, how, "mean day", old.mean((0, 1)).round(2), "->", new.mean((0, 1)).round(2), "spread", old.std((0, 1)).round(2), "->", new.std((0, 1)).round(2))


if __name__ == "__main__":
    main(*sys.argv[1:3])
