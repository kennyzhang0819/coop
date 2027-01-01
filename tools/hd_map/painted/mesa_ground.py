"""The ground of the mesa, by the brush of ground.py (which see): pale sand, redder where it is hard, trodden ways, flags and steps.
python3.13 tools/hd_map/painted/mesa_ground.py [open] [00 01 ..] -> art3d/hd/painted_mesa/. Plan: mesa_plan.py."""
import json
import math
import os

import numpy as np
from scipy import ndimage as nd

import ground as G
from ground import col, mix, step

G.OUT = os.path.join(G.ROOT, "art3d", "hd", "painted_mesa")
G.PLAN = json.load(open(os.path.join(G.ROOT, "data", "land", "painted", "mesa.json")))
MAP = json.load(open(os.path.join(G.ROOT, "data", "maps", "mesa.json")))
G.CELLS = np.array([[int(c) for c in r] for r in MAP["rows"]])
G.SCENERY = MAP["scenery"]

SAND, LIT, DEEP = col("#dcbb92"), col("#efd6aa"), col("#c79f7c")
CLAY, CRACK = col("#c8926e"), col("#94645a")
WAY, WAYLIT = col("#e9cca2"), col("#f6deb4")
TOP, BAND, JOINT = col("#e3a070"), col("#cf8459"), col("#9a5d46")
POOL = [col(q) for q in ("#9cc9a4", "#55b3a6", "#2f8f97", "#2b6c86", "#8fd6c4")]
STONE, STONELIT = col("#e6cba6"), col("#fae6c4")
G.SHADE = np.array([0.50, 0.58, 0.75])


def shapes(c):
    walk = G.CELLS > 0
    low, high, ramp = G.CELLS == 1, G.CELLS == 2, G.CELLS == 3
    up = c.field(high | ramp, 0.6) + 0.7
    wet = np.zeros_like(walk)
    for x0, y0, x1, y1 in G.PLAN["sunk"]:
        x0, y0 = max(0, x0), max(0, y0)
        wet[y0:y1, x0:x1] |= ~walk[y0:y1, x0:x1]
    water, rock = c.field(wet, 0.9), c.field(~walk & ~wet, 0.9)
    near = -water + 0.6
    way, ang = G.road(c, G.PLAN["roads"])
    n1, n2, n3 = c.noise(10, 1), c.noise(4.5, 2), c.noise(2.0, 3)
    way = way + (n2 - 0.5) * 1.3 + (n3 - 0.5) * 0.5
    g = mix(mix(np.broadcast_to(SAND, c.x.shape + (3,)), LIT, step(0.50, 0.72, n1) * 0.8), DEEP, step(0.44, 0.24, n1) * 0.7)
    hard = step(0.54, 0.64, c.noise(7.5, 51) + (n3 - 0.5) * 0.15) * step(0.0, 1.2, way)  # where the wind has taken the sand
    g = mix(g, CLAY, hard * 0.75)
    cell = np.abs(c.noise(1.3, 52, 1) - 0.5)
    g = mix(g, CRACK, step(0.05, 0.015, cell) * hard * 0.45)
    u, v = c.x * 0.92 + c.y * 0.39, -c.x * 0.39 + c.y * 0.92  # ripples lie across the wind, in a few places
    dune = step(0.58, 0.72, c.noise(9.0, 53)) * (1 - hard) * step(0.6, 1.6, way)
    wave = np.sin((v + (n2 - 0.5) * 2.2) * 6.283 / 0.95 + np.sin(u * 0.8) * 0.6)
    g = mix(g, LIT * 1.03, step(0.25, 0.95, wave) * dune * 0.6)
    g = mix(g, DEEP, step(-0.45, -0.95, wave) * dune * 0.45)
    on_way = step(0.35, -0.5, way)
    g = mix(g, mix(np.broadcast_to(WAY, g.shape), WAYLIT, step(0.0, -1.5, way)), on_way * 0.85)
    foot = step(2.4, 0.2, -rock + (n2 - 0.5) * 1.6) * (up < 0.3)  # redder dust gathers under the rock
    g = mix(g, CLAY * 0.97, foot * 0.55)
    # the tops of the rock: worn beds, each a step, seen as lines that run along the edge
    t = (rock + (n2 - 0.5) * 2.6 + (n3 - 0.5) * 0.7) / 1.45
    bed = t - np.floor(t)
    own = np.sin(np.floor(t) * 12.9898) * 43758.5453
    own = own - np.floor(own)
    tops = mix(mix(np.broadcast_to(TOP, g.shape), BAND, own * 0.9), LIT, step(0.30, 0.06, bed) * 0.55)
    tops = mix(tops, JOINT, step(0.86, 0.98, bed) * 0.65)
    g = mix(g, tops, step(-0.1, 0.35, rock))
    crisp = np.zeros_like(rock)
    for x0, y0, x1, y1 in G.PLAN.get("courts", []):  # large flags, sand over their edges
        edge = np.minimum(np.minimum(c.x - x0, x1 - c.x), np.minimum(c.y - y0, y1 - c.y))
        p, q = c.x / 1.9 + (n3 - 0.5) * 0.05, c.y / 1.45 + (n2 - 0.5) * 0.05
        p = p + 0.5 * (np.floor(q) % 2)
        own = np.sin(np.floor(p) * 12.9898 + np.floor(q) * 78.233) * 43758.5453
        own = own - np.floor(own)
        fp, fq = np.abs(p - np.floor(p) - 0.5), np.abs(q - np.floor(q) - 0.5)
        joint = np.maximum(step(0.455, 0.49, fp), step(0.445, 0.485, fq))
        flag = mix(mix(np.broadcast_to(STONE, g.shape) * (0.90 + 0.18 * own)[..., None], STONELIT, step(0.40, 0.455, np.maximum(fp, fq)) * 0.5), col("#8a6a5c"), joint * 0.85)
        lies = step(-0.2, 1.4, edge + (n2 - 0.5) * 3.0) * step(0.22, 0.36, own * 0.45 + n3 * 0.55) * step(0.1, -0.2, rock)
        g = mix(g, flag, lies)
        crisp = np.maximum(crisp, lies)
    for x0, y0, x1, y1 in G.PLAN.get("steps", []):  # a stair up the ramp: pale treads, a dark line under each
        inside = step(-0.1, 0.25, np.minimum(c.x - x0, x1 - c.x)) * step(-0.1, 0.25, np.minimum(c.y - y0, y1 - c.y))
        q = (c.y - y0) / 1.18 + (n3 - 0.5) * 0.06
        row, f = np.floor(q), q - np.floor(q)
        p = c.x / 2.1 + 0.37 * row
        own = np.sin(np.floor(p) * 12.9898 + row * 78.233) * 43758.5453
        own = own - np.floor(own)
        fp = np.abs(p - np.floor(p) - 0.5)
        tread = mix(np.broadcast_to(STONE, g.shape) * (0.92 + 0.15 * own)[..., None], STONELIT * 1.04, step(0.55, 0.78, f) * step(0.86, 0.80, f) * 0.9)
        tread = mix(tread, col("#7d6070"), np.maximum(step(0.84, 0.90, f), step(0.475, 0.492, fp) * 0.7) * 0.85)
        blown = step(0.56, 0.70, c.noise(3.2, 54) + step(1.8, 0.2, np.minimum(c.x - x0, x1 - c.x)) * 0.16)
        g = mix(g, mix(tread, LIT, blown * 0.9), inside)
        crisp = np.maximum(crisp, inside)
    g = mix(g, col("#a9a070"), step(3.2, 1.2, near + (n2 - 0.5) * 2.4) * step(0.45, 0.60, n3 * 0.5 + n2 * 0.5) * 0.8)  # green where it is wet
    g = mix(g, CLAY * 0.86, step(0.95, 0.35, near + (n3 - 0.5) * 0.7))
    far = -near - 0.3
    sea = mix(mix(np.broadcast_to(POOL[0], g.shape), POOL[1], step(0.3, 1.1, far + (n3 - 0.5) * 0.6)), POOL[2], step(1.3, 2.8, far + (n2 - 0.5) * 1.6))
    sea = mix(sea, POOL[3], step(3.0, 8.0, far + (n1 - 0.5) * 4))
    lanes = step(0.56, 0.70, c.noise(1.0, 31, 2, c.x / 7.0 + n1, c.y / 1.4 + n1 * 2))
    sea = mix(sea, POOL[4], lanes * step(1.0, 2.2, far) * 0.5)
    shade, dark, contact, pool = G.cast(c, up, n2, n3)
    shade = shade * (0.60 + 0.40 * step(0.43, 0.60, shade))  # few clouds here
    shade = np.clip(np.maximum(shade * 0.95, contact), 0, 1) * (1 - 0.45 * step(0.0, 0.4, rock))
    g = g * mix(np.ones(g.shape), np.array([1.08, 1.05, 0.95]), step(0.52, 0.66, pool))
    deep = step(2.4, 0.2, -up) * step(0.05, -0.1, up)
    low_end = np.zeros_like(walk)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        low_end |= low & np.roll(ramp, (dy, dx), (0, 1))
    falls = step(-0.8, -3.0, c.field(low_end, 0.6))
    shade, deep = np.maximum(shade * falls, dark * 0.9), deep * falls
    sx, sy = G.PLAN["shade"]  # walls that are higher than the ground behind them throw further
    wall = step(-0.05, 0.3, rock)[::4, ::4]
    throw = np.zeros_like(wall)
    for i in range(1, 11):
        k = i / 10 * 3.4 * c.ppm / 4
        throw = np.maximum(throw, nd.shift(wall, (sy * k, sx * k), order=1, mode="nearest"))
    throw = nd.gaussian_filter(nd.zoom(throw, 4, order=1), 0.18 * c.ppm) * step(0.3, -0.1, rock)
    shade = np.maximum(shade, throw * 0.85 * step(-1.0, 0.6, n3 * 0.6 + 0.4))
    shaded = g * mix(np.ones(g.shape), np.array([0.50, 0.62, 0.76]), deep * 0.7) * mix(np.ones(g.shape), G.SHADE, shade)
    for x0, y0, q, l, wide in G.PLAN.get("casts", []):  # what stands alone: a shadow as long as it is high
        k = np.clip((c.x - x0) * sx + (c.y - y0) * sy, 0, l * (sx * sx + sy * sy)) / (sx * sx + sy * sy)
        d = np.hypot(c.x - x0 - sx * k, c.y - y0 - sy * k) - wide * (1 - q * k / l) + (n3 - 0.5) * 0.12
        fall = step(0.10, -0.10, d) * (1 - shade)
        shaded = shaded * mix(np.ones(g.shape), G.SHADE, fall)
        shade = np.maximum(shade, fall)
    shaded = mix(shaded, sea * mix(np.ones(g.shape), G.SHADE, shade * 0.6), step(0.0, 0.25, far))
    for x0, y0, q in G.PLAN.get("glow", []):  # firelight in the shade
        shaded = shaded + col("#ff9440") * (step(q, 0.3, np.hypot(c.x - x0, (c.y - y0) * 1.1) + (n3 - 0.5) * 0.6) * (0.06 + 0.16 * shade))[..., None]
    sun = 1 - np.maximum(shade, deep * 0.7)
    lie = np.where(on_way > 0.5, ang, 0.40 + (n1 - 0.5) * 0.9)  # the brush goes with the wind
    lie = np.where(far > 0.1, 0.2 + (n2 - 0.5) * 0.5, lie)
    c.crisp = (0.40 + 0.45 * crisp) * step(0.3, -0.2, far)
    return shaded, sun, {"way": way, "near": near, "rock": rock, "up": up, "shade": shade, "n1": n1, "on_way": on_way, "lie": lie}


def details(c, img, way, near, rock, up, shade, n1):
    """Pebbles by the ways and under the rock, a few dry tufts; slabs as the plan has them."""
    img[:] = mix(img, c.guide, c.crisp)  # sand is smooth and cut stone has edges: less of the brush than in a meadow
    at = lambda f, x, y: f[min(c.h - 1, max(0, int((y - c.y0) * c.ppm))), min(c.w - 1, max(0, int((x - c.x0) * c.ppm)))]
    inside = lambda x, y: c.x0 <= x < c.x0 + c.w / c.ppm and c.y0 <= y < c.y0 + c.h / c.ppm
    for x, y, s in G.PLAN.get("slabs", []):
        if inside(x, y):
            c.r = np.random.default_rng((int(x * 100), int(y * 100)))
            G.slab(c, img, x, y, s, STONE * c.r.uniform(0.9, 1.06) * mix(np.ones(3), G.SHADE, at(shade, x, y)).reshape(3))
    todo = []
    for bx, by, i in [(bx, by, i) for bx, by in c.patches() for i in range(20)]:
        r = np.random.default_rng((bx + 1000, by + 1000, i))
        x, y = (bx + r.random()) * 4, (by + r.random()) * 4
        if not inside(x, y) or at(rock, x, y) > -0.2 or abs(at(up, x, y)) < 0.3 or at(near, x, y) < 0.7:
            continue
        w, k, luck = at(way, x, y), at(rock, x, y), r.random()
        if (0.0 < w < 0.5 and luck < 0.08) or (k > -1.5 and luck < 0.30):
            todo.append((y, "stone", x, r.uniform(0.10, 0.30)))
        elif w > 1.0 and at(n1, x, y) < 0.42 and luck < 0.06:
            todo.append((y, "tuft", x, r.uniform(0.32, 0.55)))
    for y, kind, x, s in sorted(todo):
        r = c.r = np.random.default_rng((int((x + 100) * 1000), int((y + 100) * 1000)))
        k = mix(np.ones(3), G.SHADE, at(shade, x, y)).reshape(3)
        if kind == "tuft":
            here = at(c.guide, x, y)
            G.tuft(c, img, x, y, s, here * 0.5 + col("#6f6a44") * k * 0.25, here * 0.45 + col("#b5ab6c") * k * 0.5, int(r.integers(5, 8)))
        else:
            G.stone(c, img, x, y, s, col("#c49a7c") * k * r.uniform(0.9, 1.1))


G.shapes, G.details = shapes, details
if __name__ == "__main__":
    os.makedirs(G.OUT, exist_ok=True)
    G.main(__file__)
