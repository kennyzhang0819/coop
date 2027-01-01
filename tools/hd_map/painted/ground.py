"""Paints the ground of the moor by day as one picture, stroke by stroke: art3d/hd/painted/ground_corner.webp (the ford road, fine) and
ground_land.webp (the whole map, broad). python3.13 tools/hd_map/painted/ground.py [corner|land]
What lies where comes from the cells of data/maps/moor.json and from data/land/painted/moor.json (`roads`, `trees`, `clear`).
Shade of cliffs and trees is painted in, as the sun of that plan throws it. Look: docs/painted.md."""
import json
import math
import os
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
OUT = os.path.join(ROOT, "art3d", "hd", "painted")
PLAN = json.load(open(os.path.join(ROOT, "data", "land", "painted", "moor.json")))
ROWS = json.load(open(os.path.join(ROOT, "data", "maps", "moor.json")))["rows"]
CELLS = np.array([[int(c) for c in r] for r in ROWS])
SCENERY = json.load(open(os.path.join(ROOT, "data", "maps", "moor.json")))["scenery"]


def col(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


class Canvas:
    """`box` in cells, `ppm` pixels a cell."""

    def __init__(self, box, size, seed):
        self.x0, self.y0, x1, y1 = box
        self.w, self.h = size
        self.ppm = self.w / (x1 - self.x0)
        self.r = np.random.default_rng(seed)
        y, x = np.mgrid[0:self.h, 0:self.w]
        self.x, self.y = self.x0 + (x + 0.5) / self.ppm, self.y0 + (y + 0.5) / self.ppm

    def noise(self, metres, seed, octaves=2):
        """Soft noise, 0 to 1; the same place gets the same value on every canvas."""
        out, amp, total = 0, 1.0, 0
        for o in range(octaves):
            g = np.random.default_rng(seed * 101 + o).random((420, 420))
            s = metres / 2 ** o
            out = out + amp * nd.map_coordinates(g, [(self.y + 60) / s, (self.x + 60) / s], order=3, mode="wrap")
            total += amp
            amp *= 0.5
        return np.clip((out / total - 0.5) * 1.5 + 0.5, 0, 1)

    def field(self, mask, blur=0.7):
        """Signed distance to a set of cells in metres, above 0 inside, its stairs rounded."""
        k = 4
        big = np.kron(np.pad(mask, 24), np.ones((k, k))) > 0
        d = nd.distance_transform_edt(big) - nd.distance_transform_edt(~big)
        d = nd.gaussian_filter(d / k, blur * k)
        return nd.map_coordinates(d, [(self.y + 24) * k - 0.5, (self.x + 24) * k - 0.5], order=1, mode="nearest")


def road(c, roads):
    """Distance to the middle of the nearest road less its half width, wandering a little, and its direction."""
    q = 4  # worked out on every fourth pixel
    cx, cy = c.x[::q, ::q], c.y[::q, ::q]
    best, ang = np.full(cx.shape, 99.0), np.zeros(cx.shape)
    for way in roads:
        p = np.array(way["line"], float)
        for _ in range(3):  # round its corners
            p = np.concatenate([p[:1], np.stack([p[:-1] * 0.75 + p[1:] * 0.25, p[:-1] * 0.25 + p[1:] * 0.75], 1).reshape(-1, 2), p[-1:]])
        for a, b in zip(p, p[1:]):
            d = b - a
            l = (d ** 2).sum()
            if l < 1e-9 or max(a[0], b[0]) < cx.min() - 6 or min(a[0], b[0]) > cx.max() + 6 or max(a[1], b[1]) < cy.min() - 6 or min(a[1], b[1]) > cy.max() + 6:
                continue
            t = np.clip(((cx - a[0]) * d[0] + (cy - a[1]) * d[1]) / l, 0, 1)
            e = np.hypot(cx - a[0] - t * d[0], cy - a[1] - t * d[1]) - way["wide"]
            on = e < best
            best, ang = np.where(on, e, best), np.where(on, math.atan2(d[1], d[0]), ang)
    return nd.zoom(best, q, order=1)[:c.h, :c.w], np.kron(ang, np.ones((q, q)))[:c.h, :c.w]


def brushes(r, px):
    """Dabs of one size at 24 angles in three hands: soft in their length, a little torn at the end."""
    out = []
    n = int(px * 1.15) + 2
    y, x = np.mgrid[-n:n + 1, -n:n + 1] / px
    for a in range(24):
        q = a * math.pi / 12
        for hand in range(3):
            bend = r.uniform(-0.35, 0.35)
            u, v = x * math.cos(q) + y * math.sin(q), -x * math.sin(q) + y * math.cos(q)
            v = v - bend * u * u
            hairs = 0.10 * np.sin(v * 34 + hand * 2) + 0.06 * np.sin(v * 71 + a)
            d = np.maximum(np.abs(u) + hairs, 0)
            wide = 0.30 * (1 - 0.35 * np.clip(u, -1, 1))
            out.append(step(1.0, 0.72, d) * step(1.0, 0.62, np.abs(v) / wide))
    return out


def strokes(c, img, guide, length, cover, strength, tone, angle, where=None, loose=0.5, warm=0.0):
    """Lays dabs of the guide's colour: `cover` times over, each `tone` lighter or darker, turned to `angle`."""
    px = length * c.ppm / 2
    if px < 1.5:
        return
    kit = brushes(c.r, px)
    n = int(cover * (c.w * c.h) / (px * px * 1.2))
    xs, ys = c.r.integers(0, c.w, n), c.r.integers(0, c.h, n)
    k = kit[0].shape[0] // 2
    jit, turn, hand = c.r.normal(0, tone, n), c.r.normal(0, loose, n), c.r.integers(0, 3, n)
    hue = c.r.normal(0, warm, n)
    luck = c.r.random(n)
    for i in range(n):
        x, y = xs[i], ys[i]
        if where is not None and where[y, x] < luck[i]:
            continue
        b = kit[int(round((angle[y, x] + turn[i]) / (math.pi / 12))) % 24 * 3 % 72 + hand[i]]
        x0, y0, x1, y1 = max(0, x - k), max(0, y - k), min(c.w, x + k + 1), min(c.h, y + k + 1)
        a = (b[y0 - y + k:y1 - y + k, x0 - x + k:x1 - x + k] * strength)[..., None]
        g = guide[y, x] * (1 + jit[i]) * np.array([1 + hue[i], 1.0, 1 - hue[i]])
        img[y0:y1, x0:x1] += (g - img[y0:y1, x0:x1]) * a


def tuft(c, img, x, y, size, root, tip, blades=6):
    """A few fat blades of grass, lying to the viewer: dark at the root, light along one side."""
    n = int(size * c.ppm * 1.1) + 3
    px, py = (x - c.x0) * c.ppm, (y - c.y0) * c.ppm
    x0, y0, x1, y1 = int(max(0, px - n)), int(max(0, py - n)), int(min(c.w, px + n)), int(min(c.h, py + n))
    if x1 - x0 < 3 or y1 - y0 < 3:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    u, v = (xx - px) / c.ppm / size, (yy - py) / c.ppm / size
    sub = img[y0:y1, x0:x1]
    s = step(0.75, 0.1, np.hypot(u, (v - 0.05) * 1.7)) * 0.30
    sub += (sub * np.array([0.60, 0.66, 0.80]) - sub) * s[..., None]
    for i in range(blades):
        a = -math.pi / 2 + (i - (blades - 1) / 2) * 0.42 + c.r.normal(0, 0.10)
        l = c.r.uniform(0.62, 1.0) * (1 - 0.10 * abs(i - blades / 2))
        t = np.clip(u * math.cos(a) + v * math.sin(a), 0, l) / l
        cx, cy = math.cos(a) * t * l, math.sin(a) * t * l + 0.18 * t * t * l
        d = np.hypot(u - cx, v - cy)
        w = 0.085 * np.sin(np.clip(t * 0.86 + 0.14, 0, 1) * math.pi) ** 0.7 * (1.05 - t * 0.5)
        on = step(w + 0.02, w - 0.02, d)
        side = step(-0.02, 0.03, (u - cx) * math.sin(a) - (v - cy) * math.cos(a))
        tone = mix(np.broadcast_to(root, u.shape + (3,)), tip, np.clip(t * 0.85 + side * 0.28, 0, 1))
        sub += (tone - sub) * on[..., None]


def stone(c, img, x, y, size, tone):
    """A rounded stone in three tones, its shade to the right."""
    n = int(size * c.ppm * 1.7) + 3
    px, py = (x - c.x0) * c.ppm, (y - c.y0) * c.ppm
    x0, y0, x1, y1 = int(max(0, px - n)), int(max(0, py - n)), int(min(c.w, px + n)), int(min(c.h, py + n))
    if x1 - x0 < 3 or y1 - y0 < 3:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    u, v = (xx - px) / c.ppm / size, (yy - py) / c.ppm / size
    sub = img[y0:y1, x0:x1]
    s = step(1.25, 0.7, np.hypot(u - 0.28, (v - 0.10) * 1.25)) * 0.42
    sub += (sub * np.array([0.58, 0.60, 0.78]) - sub) * s[..., None]
    a = np.arctan2(v, u)
    k = c.r.random(3) * 6.28
    r = 1 + 0.10 * np.sin(a * 2 + k[0]) + 0.07 * np.sin(a * 3 + k[1])
    d = np.hypot(u, v * 1.28) / r
    on = step(1.0, 0.90, d)
    lit = step(0.15, -0.35, u * 0.55 + v * 0.95 + 0.10)
    edge = step(0.66, 0.80, d) * step(0.98, 0.88, d) * step(0.1, -0.5, u * 0.6 + v)
    t = mix(np.broadcast_to(tone * np.array([0.74, 0.76, 0.88]), u.shape + (3,)), tone * 1.08, lit)
    t = mix(t, np.minimum(1, tone * 1.30), edge)
    sub += (t - sub) * on[..., None]


def slab(c, img, x, y, size, tone):
    """A flat stone sunk in the path: an uneven plate, lit along its upper left, sand over a corner."""
    n = int(size * c.ppm * 1.6) + 2
    px, py = (x - c.x0) * c.ppm, (y - c.y0) * c.ppm
    x0, y0, x1, y1 = int(max(0, px - n)), int(max(0, py - n)), int(min(c.w, px + n)), int(min(c.h, py + n))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    u, v = (xx - px) / c.ppm / size, (yy - py) / c.ppm / size
    turn = c.r.uniform(0, 6.28)
    d = np.zeros_like(u) - 9
    for i in range(6):
        a = turn + i * 1.047 + c.r.uniform(-0.22, 0.22)
        d = np.maximum(d, u * math.cos(a) + v * 1.15 * math.sin(a) - c.r.uniform(0.58, 1.0))
    d += 0.05 * np.sin(u * 9 + turn) * np.sin(v * 8 + turn * 2)
    sub = img[y0:y1, x0:x1]
    under = step(0.30, 0.0, d + 0.10 * (u * 0.6 - v * 0.3)) * 0.55
    sub += (sub * np.array([0.66, 0.68, 0.80]) - sub) * under[..., None]
    t = np.broadcast_to(tone, u.shape + (3,)) * (1 + 0.06 * np.sin(u * 5 + v * 3 + turn))[..., None]
    rim = step(-0.34, -0.06, d)
    t = mix(t, tone * 1.13, rim * step(0.1, -0.5, u * 0.6 + v))
    t = mix(t, tone * np.array([0.82, 0.82, 0.90]), rim * step(0.0, 0.6, u * 0.6 + v))
    w = u * math.cos(turn) + v * math.sin(turn) + 0.16 * np.sin(u * 7 + turn) * np.cos(v * 6)
    buried = np.maximum(step(-0.10, 0.42, w), 0.18)  # earth has crept over one side
    sub += (t - sub) * (step(0.03, -0.10, d) * (1 - buried))[..., None]


def flower(c, img, x, y, size, tone):
    n = int(size * c.ppm) + 2
    px, py = (x - c.x0) * c.ppm, (y - c.y0) * c.ppm
    x0, y0, x1, y1 = int(max(0, px - n)), int(max(0, py - n)), int(min(c.w, px + n)), int(min(c.h, py + n))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    u, v = (xx - px) / c.ppm / size, (yy - py) / c.ppm / size
    a, d = np.arctan2(v, u), np.hypot(u, v * 1.2)
    on = step(1.0, 0.8, d / (0.72 + 0.28 * np.cos(a * 5)))
    t = mix(np.broadcast_to(tone, u.shape + (3,)), col("#d8b65c"), step(0.34, 0.24, d))
    sub = img[y0:y1, x0:x1]
    sub += (t * (1 - 0.16 * step(0, 0.5, v))[..., None] - sub) * on[..., None]


# --- what the picture is of ---

GRASS, LIT, DEEP = col("#7a914c"), col("#9bac58"), col("#4c7558")
RIDGE, WILD = col("#8fa252"), col("#416a5a")
SAND, SANDLIT, SANDEDGE = col("#a38b65"), col("#b89f74"), col("#7c674b")
SHORE, MUD = col("#857a61"), col("#4c5a56")
ROCK, MOSS = col("#68716f"), col("#62773f")
SHADE = np.array([0.47, 0.64, 0.76])  # what shade does to a colour: cool, never black


def paint(box, size, seed, fine):
    t0 = time.time()
    c = Canvas(box, size, seed)
    walk = CELLS > 0
    low, high = (CELLS == 1) | (CELLS == 4), CELLS == 2
    ramp = CELLS == 3
    wet = np.zeros_like(walk)
    for s in SCENERY:
        if s["kind"] == "water":
            x0, y0, x1, y1 = s["box"]
            wet[y0:y1, x0:x1] |= ~walk[y0:y1, x0:x1]
    up = c.field(high | ramp, 0.6) + 0.7  # the land falls that far beyond its last cell
    water = c.field(wet, 0.9)
    rock = c.field(~walk & ~wet, 0.9)
    way, ang = road(c, PLAN["roads"])
    n1, n2, n3 = c.noise(9, 1), c.noise(4.5, 2), c.noise(2.0, 3)
    way = way + (n2 - 0.5) * 1.1 + (n3 - 0.5) * 0.5

    # --- large shapes, soft
    g = mix(mix(np.broadcast_to(GRASS, c.x.shape + (3,)), LIT, step(0.50, 0.72, n1) * 0.75), DEEP, step(0.46, 0.25, n1) * 0.7)
    g = mix(g, RIDGE, step(-0.3, 0.5, up) * 0.45)
    wild = np.maximum(step(3.2, 0.3, -rock + (n2 - 0.5) * 2.0) * (up < 0.3), 0)
    g = mix(g, WILD, wild * 0.70)
    for q in PLAN.get("clear", []):
        g = mix(g, LIT, step(q[2], q[2] * 0.3, np.hypot(c.x - q[0], c.y - q[1]) + (n2 - 0.5) * 3) * 0.6)
    near = -water + 0.6  # the bank stands that far beyond the last dry cell
    g = mix(g, col("#68805c"), step(5.0, 2.2, near + (n2 - 0.5) * 2) * 0.6)
    s = mix(mix(np.broadcast_to(SAND, c.x.shape + (3,)), SANDLIT, step(0.0, -1.5, way) * 0.8), SANDEDGE, step(-0.75, -0.05, way) * 0.45)
    on_way = step(0.16, -0.16, way)
    g = mix(g, DEEP * 0.95, step(0.9, 0.1, way) * 0.35)  # the meadow is a little darker where it meets the road
    g = mix(g, s, on_way)
    g = mix(g, SHORE, step(1.15, 0.45, near + (n3 - 0.5) * 0.8))
    for q in PLAN.get("bare", []):
        g = mix(g, GRASS, step(q[2] * 1.1, q[2] * 0.5, np.hypot(c.x - q[0], c.y - q[1]) + (n3 - 0.5) * 1.5) * step(-0.1, 0.3, near))
    g = mix(g, MUD, step(0.15, -0.7, near))
    gap = step(-0.1, 0.25, rock) * (1 - step(-0.15, 0.25, up))  # under the cliffs
    g = mix(g, mix(np.broadcast_to(ROCK * 0.82, c.x.shape + (3,)), MOSS * 0.8, n2), gap)
    forest = step(0.6, 1.8, rock)
    g = mix(g, col("#3f5a41"), forest * 0.85)

    # --- shade: of the high ground on the low, of trees, and where things meet
    sx, sy = PLAN["shade"]  # how far a metre of height throws it
    small = step(-0.05, 0.15, up)[::4, ::4]
    shade = np.zeros_like(small)
    for i in range(1, 9):
        k = i / 8 * 2.6 * c.ppm / 4
        shade = np.maximum(shade, nd.shift(small, (sy * k, sx * k), order=1, mode="nearest"))
    shade = nd.zoom(shade, 4, order=1)
    shade = shade * step(0.05, -0.15, up)
    shade = nd.gaussian_filter(shade, 0.14 * c.ppm)
    pool = c.noise(12.0, 9) * 0.7 + n2 * 0.3  # large pools of sun and shade, as under drifting clouds and far crowns
    shade = np.maximum(shade, step(0.50, 0.36, pool) * 0.42)
    dark = np.zeros_like(c.x)
    for q in PLAN.get("trees", []):
        x, y, size = q["at"][0], q["at"][1], q.get("size", 1.0)
        lay = np.zeros_like(c.x)
        for bx, by, bz, br in PLAN["crowns"][q["piece"].split("/")[-1]]:  # its clumps, seen from the sun
            a = math.radians(q.get("turn", 0))
            px, pz = (bx * math.cos(a) + by * math.sin(a)) * size, (-bx * math.sin(a) + by * math.cos(a)) * size
            h = bz * size
            lay = np.maximum(lay, step(1.12, 0.80, np.hypot(c.x - x - px - sx * h, c.y - y - pz - sy * h) / (br * size) + (n3 - 0.5) * 0.35))
        holes = step(0.60, 0.68, c.noise(0.60, 7, 1)) * 0.85  # light that falls through the leaves
        dark = np.maximum(dark, lay * (1 - holes))
        dark = np.maximum(dark, step(1.5 * size, 0.3, np.hypot(c.x - x, c.y - y)) * 0.8)
    shade = np.maximum(shade, dark * 0.9)
    contact = step(0.9, 0.0, np.abs(up)) * step(0.05, -0.1, up) * 0.55
    shade = np.clip(np.maximum(shade * 0.92, contact), 0, 1)
    shade *= 1 - 0.55 * gap  # plants stand there
    g = g * mix(np.ones(c.x.shape + (3,)), np.array([1.16, 1.10, 0.86]), step(0.52, 0.66, pool))
    deep = step(2.2, 0.2, -up) * step(0.05, -0.1, up)  # the foot of the cliff: darker than it is, so that it drops
    low_end = np.zeros_like(walk)  # where a ramp runs out into low ground nothing drops
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        low_end |= low & np.roll(ramp, (dy, dx), (0, 1))
    falls = step(-0.8, -3.0, c.field(low_end, 0.6))
    shade, deep = np.maximum(shade * falls, dark * 0.9), deep * falls
    shaded = g * mix(np.ones(c.x.shape + (3,)), np.array([0.50, 0.60, 0.77]), deep * 0.85) * mix(np.ones(c.x.shape + (3,)), SHADE, shade)
    print(f"  shapes {time.time() - t0:.0f}s", flush=True)

    # how much sun is left, five dots a metre: who walks there darkens by it; the dark grass under cliffs counts as half in shade
    small_ = (round(c.w / c.ppm * 5), round(c.h / c.ppm * 5))
    sun = nd.gaussian_filter(1 - np.maximum(np.maximum(shade, deep * 0.8), wild * 0.6), 0.16 * c.ppm)
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray((np.clip(sun, 0, 1) * 255 + 0.5).astype(np.uint8)).resize(small_, Image.BOX).convert("RGB").save(os.path.join(OUT, "open_%s.webp" % ("corner" if fine else "land")), quality=90, method=5)

    # --- strokes, large to small; along the road on it, downwards in the grass
    lie = np.where(on_way > 0.5, ang, -math.pi / 2 + (n2 - 0.5) * 1.6)
    img = shaded.copy()
    strokes(c, img, shaded, 2.4, 2.0, 0.75, 0.035, lie, None, 0.6, 0.012)
    strokes(c, img, shaded, 1.2, 2.2, 0.60, 0.040, lie, None, 0.5, 0.014)
    if fine:
        calm = 1 - 0.55 * step(0.3, -1.2, way)
        strokes(c, img, shaded, 0.60, 1.5, 0.50, 0.042, lie, calm * 0.9, 0.45, 0.014)
        strokes(c, img, shaded * 1.04, 0.34, 0.5, 0.45, 0.045, lie, calm * 0.5 * (1 - on_way), 0.4, 0.014)
        print(f"  strokes {time.time() - t0:.0f}s", flush=True)
        details(c, img, way, near, rock, up, shade, n1)
    print(f"  done {time.time() - t0:.0f}s", flush=True)
    return np.clip(img, 0, 1)


def details(c, img, way, near, rock, up, shade, n1):
    """At borders, hardly any where one walks: tufts over the road's edge, stones beside it, flowers in the open."""
    r = c.r
    at = lambda f, x, y: f[min(c.h - 1, max(0, int((y - c.y0) * c.ppm))), min(c.w - 1, max(0, int((x - c.x0) * c.ppm)))]
    todo = []
    for _ in range(9000):
        x, y = r.uniform(c.x0, c.x0 + c.w / c.ppm), r.uniform(c.y0, c.y0 + c.h / c.ppm)
        w, n, k, u = at(way, x, y), at(near, x, y), at(rock, x, y), at(up, x, y)
        if n < 0.9 or k > -0.25 or abs(u) < 0.3:
            continue
        luck = r.random()
        if 0.02 < w < 0.42 and luck < 0.42:
            todo.append((y, "tuft", x, r.uniform(0.34, 0.58)))
        elif -0.55 < w < 0.05 and luck < 0.07:
            todo.append((y, "stone", x, r.uniform(0.09, 0.24)))
        elif w > 0.8 and -1.4 < k and luck < 0.45:
            todo.append((y, "tuft", x, r.uniform(0.40, 0.70)))
        elif n < 2.0 and luck < 0.16:
            todo.append((y, "stone", x, r.uniform(0.12, 0.34)))
        elif w > 1.2 and at(n1, x, y) < 0.40 and luck < 0.10:
            todo.append((y, "tuft", x, r.uniform(0.40, 0.66)))
        elif w > 0.8 and at(n1, x, y) > 0.66 and luck < 0.05:
            for _ in range(r.integers(3, 8)):
                fx, fy = x + r.normal(0, 0.5), y + r.normal(0, 0.35)
                if at(way, fx, fy) > 0.5:
                    todo.append((fy, "flower", fx, r.uniform(0.07, 0.12)))
    for x, y, s in PLAN.get("slabs", []):
        if c.x0 < x < c.x0 + c.w / c.ppm and c.y0 < y < c.y0 + c.h / c.ppm:
            slab(c, img, x, y, s, (col("#9c917a") * c.r.uniform(0.88, 1.08)) * mix(np.ones(3), SHADE, at(shade, x, y)).reshape(3))
    petal = [col("#c9c3b4"), col("#b9a4bd"), col("#c9b070")]
    for y, kind, x, s in sorted(todo):
        k = mix(np.ones(3), SHADE, at(shade, x, y)).reshape(3)
        if kind == "tuft":
            own = r.uniform(0.92, 1.06)
            tuft(c, img, x, y, s, col("#587a4b") * k * own, col("#abbd66") * k * own, int(r.integers(5, 8)))
        elif kind == "stone":
            stone(c, img, x, y, s, (col("#8b8a80") if at(near, x, y) > 2 else col("#7c8785")) * k * r.uniform(0.9, 1.08))
        else:
            flower(c, img, x, y, s, petal[int(x // 7) % 3] * k)


def save(name, a):
    os.makedirs(OUT, exist_ok=True)
    grey = a.mean(2, keepdims=True)
    a = np.clip((grey + (a - grey) * 0.94) * 0.84 + 0.03, 0, 1)  # units are to have the strong colours
    Image.fromarray((a * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "ground_" + name + ".webp"), quality=92, method=5)


if __name__ == "__main__":
    for s in sys.argv[1:] or ("corner", "land"):
        if s == "corner":
            save(s, paint(PLAN["corner"], (2048, 2048), 5, True))
        else:
            save(s, paint(PLAN["land"], (2048, 2048), 6, False))
