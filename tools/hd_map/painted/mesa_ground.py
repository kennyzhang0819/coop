"""The ground of the mesa, by the brush of ground.py (which see): pale sand, redder where it is hard, trodden ways, flags and steps.
python3.13 tools/hd_map/painted/mesa_ground.py [open] [00 01 ..] -> art3d/hd/painted_mesa/. Plan: mesa_plan.py."""
import json
import math
import os

import numpy as np
from scipy import ndimage as nd

os.environ.setdefault("LAND", "mesa_wide")
import ground as G
from ground import col, mix, step
import drawn as D

G.OUT = os.path.join(G.ROOT, "art3d", "hd", G.PLAN.get("ground", "painted_mesa/"))
D.STONE = [col(h) for h in ("#cfae88", "#c6a480", "#d5b892", "#b99674", "#c9ab8e")]  # sandstone
D.PALE, D.DARK, D.STRAW = col("#e0c89e"), col("#a58468"), col("#c2ab72")
D.MOSS, D.BED, D.EMBLEM, D.WEEDS = col("#a5894f"), col("#8d6c52"), "sun", 0.22
D.MASS, D.SWELL = 0.03, 0.12
COOL, FAR, WARM = np.array([0.87, 0.80, 0.76]), np.array([0.79, 0.73, 0.73]), np.array([1.06, 0.965, 0.82])

SAND, LIT, DEEP = col("#e2caa4"), col("#f0dcb6"), col("#d6b992")
CLAY = col("#d3ab86")
WAY, WAYLIT = col("#ecd6b0"), col("#f6e4c0")
TOP, BAND, JOINT = col("#bf6a47"), col("#a95439"), col("#6f3436")
POOL = [col(q) for q in ("#9cc9a4", "#55b3a6", "#2f8f97", "#2b6c86", "#8fd6c4")]
STONE, STONELIT = col("#e3cdaa"), col("#f6e6c6")
G.SHADE = np.array([0.50, 0.58, 0.75])

G.CAMPS = {"bull": "#cfa67c", "hexer": "#8a6c52", "brothers": "#cbb695", "ring": "#b0845f", "lair": "#ead0a2", "crack": "#a98d74", "track": "#9a7355"}


def shapes(c):
    walk = G.CELLS > 0
    low, high, ramp = G.CELLS == 1, G.CELLS == 2, G.CELLS == 3
    up = c.field(high | ramp, 0.6) + 0.7
    wet = np.zeros_like(walk)
    for x0, y0, x1, y1 in G.PLAN.get("wet", []):
        x0, y0 = max(0, x0), max(0, y0)
        wet[y0:y1, x0:x1] |= ~walk[y0:y1, x0:x1]
    gone = np.zeros_like(walk)  # the land ends here
    for x0, y0, x1, y1 in G.PLAN["sunk"]:
        if [x0, y0, x1, y1] not in G.PLAN.get("wet", []):
            gone[max(0, y0):max(0, y1), max(0, x0):x1] |= ~walk[max(0, y0):max(0, y1), max(0, x0):x1]
    for x0, y0, x1, y1 in G.PLAN["built_on"]:  # paved up to what stands there
        walk = walk.copy()
        walk[y0:y1, x0:x1] = True
    for x0, y0, x1, y1, tier in G.PLAN.get("nooks", []):  # cut into the rock for what stands there
        walk = walk.copy()
        part = (slice(max(0, round(y0)), max(0, round(y1))), slice(max(0, round(x0)), max(0, round(x1))))
        walk[part] = True
        high[part] |= tier == 2
    up = c.field(high | ramp, 0.6) + 0.7
    water, rock, void = c.field(wet, 0.9), c.field(~walk & ~wet & ~gone, 0.9), c.field(gone, 0.9)
    near = -water + 0.6
    way, ang = G.road(c, G.PLAN["roads"])
    n1, n2, n3 = c.noise(10, 1), c.noise(4.5, 2), c.noise(2.0, 3)
    way = way + (n2 - 0.5) * 1.3 + (n3 - 0.5) * 0.5
    g = mix(mix(np.broadcast_to(SAND, c.x.shape + (3,)), LIT, step(0.50, 0.72, n1) * 0.8), DEEP, step(0.44, 0.24, n1) * 0.35)
    hard = step(0.54, 0.64, c.noise(7.5, 51) + (n3 - 0.5) * 0.15) * step(0.0, 1.2, way)  # where the wind has taken the sand
    g = mix(g, CLAY, hard * 0.25)
    u, v = c.x * 0.92 + c.y * 0.39, -c.x * 0.39 + c.y * 0.92  # ripples lie across the wind, in a few places
    dune = step(0.58, 0.72, c.noise(9.0, 53)) * (1 - hard) * step(0.6, 1.6, way)
    wave = np.sin((v + (n2 - 0.5) * 2.2) * 6.283 / 0.95 + np.sin(u * 0.8) * 0.6)
    g = mix(g, LIT * 1.03, step(0.25, 0.95, wave) * dune * 0.35)
    g = mix(g, DEEP, step(-0.45, -0.95, wave) * dune * 0.25)
    bed, run = G.road(c, G.PLAN["river"])  # dry for most of the year: lanes of silt, flat mud, a damp thread in its middle
    bed = bed + (n2 - 0.5) * 2.2 + (n3 - 0.5) * 0.4
    inside = step(0.6, -0.6, bed)
    far_in = np.clip(-bed, 0, 9)
    silt = np.sin(far_in * 2.1 + (c.noise(6.0, 61) - 0.5) * 5.0)
    r_ = mix(mix(np.broadcast_to(col("#d9c6a8"), g.shape), col("#efe2c6"), step(0.1, 0.9, silt) * 0.8), col("#c3a58c"), step(-0.35, -0.95, silt) * 0.6)
    mud = step(0.54, 0.66, c.noise(6.5, 62)) * step(1.0, 2.5, far_in)
    r_ = mix(r_, col("#bfa58f"), mud * 0.7)
    damp = step(5.2, 6.6, far_in + (c.noise(5.0, 64) - 0.5) * 3.0)
    r_ = mix(r_, col("#9fa79a"), damp * 0.55)
    g = mix(g, r_, inside)
    g = mix(g, col("#b98f72"), step(0.55, 0.1, np.abs(bed - 0.3)) * 0.55)
    on_way = step(0.35, -0.5, way)
    g = mix(g, mix(np.broadcast_to(WAY, g.shape), WAYLIT, step(0.0, -1.5, way)), on_way * 0.85)
    foot = step(2.4, 0.2, -rock + (n2 - 0.5) * 1.6) * (up < 0.3)  # redder dust gathers under the rock
    g = mix(g, CLAY * 0.97, foot * 0.35)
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
    g = G.camps(c, g, rock, n2, n3)
    shade, dark, contact, pool = G.cast(c, up, n2, n3)
    shade = shade * (0.42 + 0.58 * step(0.43, 0.60, shade))  # few clouds here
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
    for x0, y0, q, l, wide in G.PLAN.get("casts", []):  # what stands alone: a shadow as long as it is high
        k = np.clip((c.x - x0) * sx + (c.y - y0) * sy, 0, l * (sx * sx + sy * sy)) / (sx * sx + sy * sy)
        d = np.hypot(c.x - x0 - sx * k, c.y - y0 - sy * k) - wide * (1 - q * k / l) + (n3 - 0.5) * 0.12
        shade = np.maximum(shade, step(0.10, -0.10, d))
    off = way
    for q in G.PLAN.get("floors", []) + G.PLAN.get("squares", []):
        off = np.minimum(off, np.hypot(c.x - q[0], c.y - q[1]) - q[2])
    full = np.ones(g.shape)
    warm = np.maximum(D.lights(c, G.PLAN, n2), step(0.44, 0.74, pool) * 0.45)  # open sand lies in the sun
    day = mix(mix(COOL * full, FAR, step(2.5, 8.0, off + (n2 - 0.5) * 3)), WARM, warm)
    light = day * mix(full, np.array([0.50, 0.62, 0.76]), deep * 0.7) * mix(full, G.SHADE, shade)
    wet_ = step(0.0, 0.25, far)

    def after(shaded):
        """What shines by itself, and the rim of the land."""
        shaded = mix(shaded, sea * mix(full, G.SHADE, shade * 0.6), wet_)
        for x0, y0, q in G.PLAN.get("glow", []):  # firelight in the shade
            shaded = shaded + col("#ff9440") * (step(q, 0.3, np.hypot(c.x - x0, (c.y - y0) * 1.1) + (n3 - 0.5) * 0.6) * (0.06 + 0.16 * shade))[..., None]
        shaded = mix(shaded, col("#ffe9c0"), step(1.1, 0.1, -void + (n3 - 0.5) * 0.5) * 0.5)
        return mix(shaded, col("#bf6a47"), step(-0.25, 0.1, void))
    sun = 1 - np.maximum(shade, deep * 0.7)
    lie = np.where(on_way > 0.5, ang, 0.40 + (n1 - 0.5) * 0.9)  # the brush goes with the wind
    lie = np.where((inside > 0.5) & (on_way < 0.5), run, lie)
    lie = np.where(far > 0.1, 0.2 + (n2 - 0.5) * 0.5, lie)
    c.crisp = (0.88 + 0.06 * crisp) * step(0.3, -0.2, far)
    trod = np.zeros_like(rock)
    for _, x0, y0 in G.PLAN["camps"]:
        trod = np.maximum(trod, step(4.3, 3.0, np.hypot((c.x - x0) / 1.1, (c.y - y0) / 0.9) + (n2 - 0.5) * 1.5))
    return after(g * light), sun, {"way": way, "near": near, "rock": rock, "up": up, "shade": shade, "n1": n1, "on_way": on_way, "lie": lie,
                                   "base": g, "light": light, "after": after, "day": day, "trod": trod, "grass": mix(col("#b09a5c") * full, col("#9a9058"), n1)}


def details(c, img, way, near, rock, up, shade, n1):
    """Sand is smooth and cut stone has edges: less of the brush than in a meadow."""
    img[:] = mix(img, c.guide, c.crisp)


G.shapes, G.details = shapes, details
if __name__ == "__main__":
    os.makedirs(G.OUT, exist_ok=True)
    G.main(__file__)
