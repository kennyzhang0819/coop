"""The ground round a stronghold of the Blight, to lay over any floor: python3.13 tools/hd_map/painted/blight_patch.py [a|b|c ...]
-> art3d/hd/near/blight_<a|b|c>.webp, 24 cells across, the hall in the middle: blisters, cracked crust, folds, each with roots that run outwards.
blight_<..>_n.webp: how it leans (x, y), how deep a pool is (0.5 its edge, 2 m in all), how much further than the rest it reaches (8 m in all).
Light, size, pools and withering are painted_patch.gdshader's."""
import math
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree

import ground as G
from ground import col, mix, step

SIDE, DOTS = 24, 1024
PPM = DOTS / SIDE
OUT = os.path.join(G.ROOT, "art3d", "hd", "near")


def roots(r, count):
    """Lines that run outwards, fork and grow thin: [x, y, half width] each."""
    out = []

    def run(x, y, a, w, left):
        line, bend = [(x, y, w)], 0.0
        while w > 0.035 and math.hypot(x, y) < 11.6 and left > 0:
            bend = bend * 0.72 + r.normal(0, 0.16)
            a += bend
            home = math.atan2(y, x)
            a += 0.14 * math.sin(home - a)  # away from the hall, on the whole
            x, y, w, left = x + math.cos(a) * 0.3, y + math.sin(a) * 0.3, w * 0.968, left - 0.3
            line.append((x, y, w))
            if r.random() < 0.055 and w > 0.07:
                run(x, y, a + r.choice((-1, 1)) * r.uniform(0.5, 0.95), w * 0.72, left * 0.7)
        out.append(line)

    for i in range(count):
        a = math.tau * (i + r.uniform(-0.3, 0.3)) / count
        run(math.cos(a) * 1.6, math.sin(a) * 1.6, a + r.uniform(-0.3, 0.3), r.uniform(0.20, 0.36), 11.0)
    return out


def paint(name):
    n = "abc".index(name)
    r = np.random.default_rng(70 + n)
    c = G.Canvas(0, 0, (DOTS, DOTS), PPM)
    x, y = c.x - c.x0 - SIDE / 2, c.y - c.y0 - SIDE / 2
    noise = lambda metres, seed, octaves=2: c.noise(metres, seed + 100 * n, octaves)  # the canvas lies near 0, where no noise has its seam
    one = np.ones(x.shape + (3,))
    n1, n2, n3 = noise(9, 1), noise(3.6, 2), noise(1.3, 3)
    high = (n2 - 0.5) * 0.25 + (n3 - 0.5) * 0.06  # metres
    g = mix(mix(col("#66566f") * one, col("#7f6a86"), step(0.46, 0.60, n1 * 0.4 + n2 * 0.6)), col("#4e3e5c"), step(0.42, 0.34, n2))
    if name == "a":  # blisters in clusters
        for _ in range(46):
            a, q = r.uniform(0, math.tau), 11.5 * math.sqrt(r.random())
            for i in range(r.integers(2, 7)):
                bx, by, s = q * math.cos(a) + r.normal(0, 0.42), q * math.sin(a) + r.normal(0, 0.42), r.uniform(0.10, 0.36)
                w = c.window(bx + c.x0 + SIDE / 2, by + c.y0 + SIDE / 2, s * 1.5)
                e = np.hypot(x[w] - bx, y[w] - by) / s
                g[w] = mix(g[w], col("#33253f"), step(1.4, 1.0, e) * 0.7)
                g[w] = mix(g[w], mix(col("#9a7fb0") * np.ones(e.shape + (3,)), col("#75598a"), step(0.3, 0.9, e)), step(1.02, 0.92, e))
                high[w] += np.sqrt(np.clip(1 - e * e, 0, 1)) * s * 0.8
    elif name == "b":  # a crust that broke, and light under it
        dots = r.uniform(-13, 13, (230, 2))
        wx, wy = x + (noise(1.8, 21) - 0.5) * 1.1, y + (noise(1.8, 22) - 0.5) * 1.1
        d, who = cKDTree(dots).query(np.dstack([wx, wy]), k=2)
        gap = d[..., 1] - d[..., 0]
        tone = r.random(len(dots))[who[..., 0]][..., None]
        g = g * (0.86 + 0.26 * tone)
        open_ = step(0.50, 0.64, noise(4.2, 23))
        g = mix(g, col("#2c1f38"), step(0.20, 0.07, gap) * (0.30 + 0.6 * open_))
        g = mix(g, col("#9a5fd0"), step(0.065, 0.02, gap) * open_ * 0.9)
        g = mix(g, col("#8f7a98"), step(0.16, 0.24, gap) * step(0.40, 0.28, gap) * 0.35)
        high = high + step(0.04, 0.34, gap) * (0.05 + 0.08 * tone[..., 0])
    else:  # folds, one over the other, like fungus on a stump
        f = (noise(6.5, 31, 1) + 0.05 * (noise(1.1, 32) - 0.5) + np.hypot(x, y) * 0.03) * 6
        t = f % 1.0
        g = g * (0.90 + 0.18 * (np.floor(f) % 2))[..., None]
        g = mix(g, col("#2f2240"), step(0.16, 0.0, t) * 0.7)
        g = mix(g, col("#a48bb4"), step(0.72, 0.97, t) * 0.5)
        high = high + 0.20 * t ** 1.5
    # pools: bowls round the hall
    pool = np.full(x.shape, -9.0)
    turn = r.uniform(0, math.tau)
    for i in range(7):
        a, q = turn + math.tau * (i + r.uniform(-0.25, 0.25)) / 7, r.uniform(3.9, 6.2)
        for k in range(3):
            s = r.uniform(0.55, 1.15) * (1.0 if k == 0 else 0.62)
            px, py = q * math.cos(a) + (k > 0) * r.normal(0, 0.9), q * math.sin(a) + (k > 0) * r.normal(0, 0.9)
            e = s - np.hypot(x - px, (y - py))
            m = np.clip(0.5 + 0.5 * (pool - e) / 0.5, 0, 1)
            pool = e * (1 - m) + pool * m + 0.5 * m * (1 - m) * 0.5
    pool += (noise(1.5, 41) - 0.5) * 0.55
    g = mix(g, col("#9b82aa"), step(-0.34, -0.14, pool) * step(0.04, -0.08, pool) * 0.6)
    g = mix(g, col("#2a1c36"), step(-0.05, 0.12, pool))
    high = np.where(pool > -0.3, high * step(0.1, -0.3, pool) + 0.16 * step(-0.34, -0.12, pool) * step(0.2, -0.1, pool), high) - 0.25 * step(-0.06, 0.25, pool)
    # roots
    best, wide = np.full(x.shape, 9.0), np.zeros(x.shape)
    for line in roots(r, 9 - n):
        for (ax, ay, aw), (bx, by, bw) in zip(line, line[1:]):
            w = c.window((ax + bx) / 2 + c.x0 + SIDE / 2, (ay + by) / 2 + c.y0 + SIDE / 2, 0.2 + aw * 3.2)
            dx, dy = bx - ax, by - ay
            t = np.clip(((x[w] - ax) * dx + (y[w] - ay) * dy) / 0.09, 0, 1)
            half = aw + (bw - aw) * t
            e = np.hypot(x[w] - ax - dx * t, y[w] - ay - dy * t) / half
            near = e < best[w]
            best[w] = np.where(near, e, best[w])
            wide[w] = np.where(near, half, wide[w])
    best += (noise(0.5, 51) - 0.5) * 0.25
    g = mix(g, col("#291b35"), step(2.1, 1.0, best) * 0.75)
    bark = mix(mix(col("#5c4763") * one, col("#7d6288"), step(0.55, 0.1, best)), col("#43324b"), step(0.56, 0.66, noise(0.45, 52)) * 0.5)
    on = step(1.06, 0.94, best)
    g = mix(g, bark, on)
    high = np.where(best < 1, np.sqrt(np.clip(1 - best ** 2, 0, 1)) * wide * 0.8 + 0.06, high)
    pool = np.minimum(nd.gaussian_filter(pool, 3), 1.0) - 2.0 * on * (wide > 0.05)  # they lie over the pools
    reach = (noise(4.5, 61) - 0.5) * 3.4 + (noise(1.1, 62) - 0.5) * 0.9
    reach = reach + step(1.9, 0.9, best) * (2.4 - np.minimum(reach, 1.5))
    high = nd.gaussian_filter(high, 0.9)
    lean = np.stack([-np.gradient(high, axis=1), -np.gradient(high, axis=0)], -1) * PPM
    lean = lean / np.sqrt(1 + (lean ** 2).sum(-1, keepdims=True))
    a = np.dstack([0.5 + 0.5 * lean, 0.5 + 0.5 * np.clip(pool, -1, 1), 0.5 + np.clip(reach / 8, -0.5, 0.5)])
    keep = lambda what, v, q: Image.fromarray((np.clip(v, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, what + ".webp"), quality=q, method=5)
    keep("blight_" + name, g, 86)
    keep("blight_%s_n" % name, a, 88)


if __name__ == "__main__":
    for s in sys.argv[1:] or "abc":
        paint(s)
