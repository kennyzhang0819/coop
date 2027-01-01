"""Paints the ground of the moor by day, stroke by stroke, in 4 x 4 pictures of 48 cells (art3d/hd/painted/ground_00.webp ..
ground_33.webp, row and column) and, as open.webp, how much sun its shade leaves. python3.13 tools/hd_map/painted/ground.py
[open] [00 01 ..]; without a name all of it, three at a time, some four minutes.
Everything hangs on the world: a stroke is drawn by the patch of land it lies in and comes at the same turn in every picture, and
all pictures share one grid of dots, so that none shows where the next begins.
What lies where comes from the cells of data/maps/moor.json and from data/land/painted/moor.json (`roads`, `trees`, `clear`).
Shade of cliffs and trees is painted in, as the sun of that plan throws it. Look: docs/painted.md."""
import json
import math
import os
import subprocess
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage as nd

import drawn

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
LAND = os.environ.get("LAND", "moor")  # the map; a script of another land sets its own
PLAN = json.load(open(os.path.join(ROOT, "data", "land", "painted", LAND + ".json")))
OUT = os.path.join(ROOT, "art3d", "hd", PLAN.get("ground", "painted/"))
ROWS = json.load(open(os.path.join(ROOT, "data", "maps", LAND + ".json")))["rows"]
CELLS = np.array([[int(c) for c in r] for r in ROWS])
SCENERY = json.load(open(os.path.join(ROOT, "data", "maps", LAND + ".json")))["scenery"]

MANY, MORE = 4, 112  # pictures a row, however large the map; dots that only paint sees
FROM, SIDE, PPM, EDGE = (-8, -16), 48, 42, 16  # first cell, cells a picture, dots a cell, dots over the edge that a picture keeps: see fit


def fit(wide, high):
    """The grid of pictures over a map, each 2048 dots, at least 8 cells beyond the map all round; view/hd_painted/land.gd, `box_of`, has the same."""
    global FROM, SIDE, PPM, EDGE
    SIDE = math.ceil((max(wide, high) + 16) / MANY / 8) * 8
    FROM = ((wide - MANY * SIDE) // 2, (high - MANY * SIDE) // 2)
    PPM = 2016 // SIDE
    EDGE = (2048 - SIDE * PPM) // 2


def col(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


class Canvas:
    """Lands at `x0, y0` cells with `ppm` dots a cell."""

    def __init__(self, x0, y0, size, ppm):
        self.x0, self.y0, self.ppm = x0, y0, ppm
        self.w, self.h = size
        y, x = np.mgrid[0:self.h, 0:self.w]
        self.x, self.y = self.x0 + (x + 0.5) / self.ppm, self.y0 + (y + 0.5) / self.ppm
        self.r = None

    def patches(self, reach=0.0, span=4):
        """The patches of the world that can touch this canvas."""
        x0, y0 = math.floor((self.x0 - reach) / span), math.floor((self.y0 - reach) / span)
        x1, y1 = math.ceil((self.x0 + self.w / self.ppm + reach) / span), math.ceil((self.y0 + self.h / self.ppm + reach) / span)
        return [(x, y) for y in range(y0, y1) for x in range(x0, x1)]

    def window(self, x, y, reach):
        a, b = int((x - reach - self.x0) * self.ppm), int((x + reach - self.x0) * self.ppm) + 1
        c, d = int((y - reach - self.y0) * self.ppm), int((y + reach - self.y0) * self.ppm) + 1
        return slice(max(0, c), max(0, min(self.h, d))), slice(max(0, a), max(0, min(self.w, b)))

    def noise(self, metres, seed, octaves=2, x=None, y=None):
        """Soft noise, 0 to 1; the same place gets the same value on every canvas."""
        out, amp, total = 0, 1.0, 0
        for o in range(octaves):
            g = np.random.default_rng(seed * 101 + o).random((420, 420))
            s = metres / 2 ** o
            out = out + amp * nd.map_coordinates(g, [((self.y if y is None else y) + 60) / s, ((self.x if x is None else x) + 60) / s], order=3, mode="wrap")
            total += amp
            amp *= 0.5
        return np.clip((out / total - 0.5) * 1.5 + 0.5, 0, 1)

    def field(self, mask, blur=0.7):
        """Signed distance to a set of cells in metres, above 0 inside, its stairs rounded."""
        k = 4
        big = np.kron(np.pad(mask, 24, mode="edge"), np.ones((k, k))) > 0  # what lies at the rim goes on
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


def strokes(c, img, guide, layer, length, cover, strength, tone, angle, where=None, loose=0.5, warm=0.0):
    """Lays dabs of the guide's colour: `cover` times over, each `tone` lighter or darker, turned to `angle`."""
    px = length * c.ppm / 2
    kit = brushes(np.random.default_rng(layer), px)
    span = 4
    n = int(round(cover * span * span / ((length / 2) ** 2 * 1.2)))
    all_ = []
    for bx, by in c.patches(length):
        r = np.random.default_rng((layer, bx + 1000, by + 1000))
        all_.append(np.stack([(bx + r.random(n)) * span, (by + r.random(n)) * span, r.normal(0, tone, n), r.normal(0, loose, n), r.integers(0, 3, n), r.normal(0, warm, n), r.random(n), r.random(n)], 1))
    all_ = np.concatenate(all_)
    all_ = all_[np.argsort(all_[:, 7])]  # one order for the whole world
    k = kit[0].shape[0] // 2
    xs, ys = np.floor((all_[:, 0] - c.x0) * c.ppm).astype(int), np.floor((all_[:, 1] - c.y0) * c.ppm).astype(int)
    for x, y, (_, _, jit, turn, hand, hue, luck, _) in zip(xs.tolist(), ys.tolist(), all_.tolist()):
        if x < 0 or y < 0 or x >= c.w or y >= c.h or (where is not None and where[y, x] < luck):
            continue
        b = kit[int(round((angle[y, x] + turn) / (math.pi / 12))) % 24 * 3 % 72 + int(hand)]
        x0, y0, x1, y1 = max(0, x - k), max(0, y - k), min(c.w, x + k + 1), min(c.h, y + k + 1)
        a = (b[y0 - y + k:y1 - y + k, x0 - x + k:x1 - x + k] * strength)[..., None]
        g = guide[y, x] * (1 + jit) * np.array([1 + hue, 1.0, 1 - hue])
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

GRASS, LIT, DEEP = col("#668648"), col("#8fa550"), col("#44705a")
RIDGE, WILD = col("#8fa252"), col("#416a5a")
# grass, in the sun, in the deep, of each part of the map: the west has the three above
MOODS = {"north": ("#ad8f45", "#d6a44c", "#87704a"), "middle": ("#5f9166", "#88b06c", "#3f766c"), "south": ("#647e40", "#84973f", "#3b5d42")}
SAND, SANDLIT, SANDEDGE = col("#877c64"), col("#988b6e"), col("#655d4c")
SHORE, MUD = col("#857a61"), col("#4c5a56")
WATER = [col(h) for h in ("#86b8a4", "#4c9096", "#3c7486", "#2c5870", "#68a3a6")]  # shoal, near, far, deep, where the wind runs
ROCK, MOSS = col("#68716f"), col("#62773f")
COOL, FAR, WARM = np.array([0.55, 0.73, 0.75]), np.array([0.50, 0.69, 0.73]), np.array([1.42, 1.27, 0.94])  # the light of the day, and of the places that matter
SHADE = np.array([0.47, 0.64, 0.76])  # what shade does to a colour: cool, never black


def cast(c, up, n2, n3):
    """The shade the plan's sun throws: of high ground on low, of trees, and the pools under drifting clouds."""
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
    holes = step(0.60, 0.68, c.noise(0.60, 7, 1)) * 0.85  # light that falls through the leaves
    woods = [{"piece": k, "at": [x, y], "size": s, "turn": t} for k, x, y, s, t in PLAN.get("forest", [])]
    for q in PLAN.get("trees", []) + woods:
        x, y, size = q["at"][0], q["at"][1], q.get("size", 1.0)
        w = c.window(x, y, 9.0 * size)
        cx, cy = c.x[w], c.y[w]
        if cx.size == 0:
            continue
        lay = np.zeros_like(cx)
        for bx, by, bz, br in PLAN["crowns"][q["piece"].split("/")[-1]]:  # its clumps, seen from the sun
            a = math.radians(q.get("turn", 0))
            px, pz = (bx * math.cos(a) + by * math.sin(a)) * size, (-bx * math.sin(a) + by * math.cos(a)) * size
            h = bz * size
            lay = np.maximum(lay, step(1.12, 0.80, np.hypot(cx - x - px - sx * h, cy - y - pz - sy * h) / (br * size) + (n3[w] - 0.5) * 0.35))
        lay = np.maximum(lay * (1 - holes[w]), step(1.5 * size, 0.3, np.hypot(cx - x, cy - y)) * 0.8)
        dark[w] = np.maximum(dark[w], lay)
    shade = np.maximum(shade, dark * 0.9)
    contact = step(0.9, 0.0, np.abs(up)) * step(0.05, -0.1, up) * 0.55
    return shade, dark, contact, pool


# of bare ground by who lives there: trodden, wet, broken; the bull's ring, where he lies
CAMPS = {"bull": "#8d7350", "hexer": "#47432f", "brothers": "#857f72", "ring": "#6b5440", "lair": "#b0935f", "crack": "#5c5750"}


def camps(c, g, rock, n2, n3):
    """The ground of camps: trodden bare by who lives there."""
    for kind, x0, y0 in PLAN.get("camps", []):
        u, v = (c.x - x0) / 1.1, (c.y - y0) / 0.9
        near = np.hypot(u, v)
        d = near + (n3 - 0.5) * 1.5 + (n2 - 0.5) * 1.2
        bare = step(4.3, 3.0, d) * step(-0.1, -0.5, rock)
        g = mix(g, col(CAMPS[kind]), bare * 0.85)
        if kind == "bull":  # he goes round and round, and digs his horns in
            g = mix(g, col(CAMPS["ring"]), step(0.55, 0.15, np.abs(d - 2.6)) * bare * 0.6)
            g = mix(g, col(CAMPS["lair"]), step(1.5, 0.4, d) * 0.5)
            if "track" in CAMPS:  # hoofs in the sand, two and two
                a = np.arctan2(v, u)
                for q, w in ((3.25, 0.0), (3.75, 1.57)):
                    foot = np.hypot((((a * 11 + w) / 6.283) % 1 - 0.5) * 6.283 / 11 * q, near - q - 0.25 * np.sin(a * 3))
                    g = mix(g, col(CAMPS["track"]), step(0.21, 0.13, foot) * step(-0.2, -0.6, rock) * 0.75)
        elif kind == "hexer":  # a wet place, whatever lies round it: puddles, duckweed, a pale green light in them
            wet = c.noise(1.5, 42) * 0.7 + n3 * 0.3 + step(3.6, 0.5, near) * 0.10
            pool = step(0.56, 0.60, wet) * step(3.9, 3.3, d)
            g = mix(g, col("#7c8a55"), step(0.51, 0.56, wet) * step(4.2, 3.5, d) * 0.55)
            g = mix(g, mix(np.broadcast_to(col("#2c4a45"), g.shape), col("#4f8074"), step(0.62, 0.74, wet)), pool)
            weed = step(0.54, 0.60, c.noise(0.55, 43, 2)) * step(0.80, 0.60, wet)
            g = mix(g, col("#8fae52"), weed * pool * 0.85)
            g = mix(g, col("#cdeaa0"), step(0.66, 0.72, c.noise(0.42, 44, 1)) * pool * (1 - weed) * 0.75)
        else:
            g = mix(g, col(CAMPS["crack"]), step(0.56, 0.66, c.noise(0.8, 41)) * bare * 0.45)
    return g


SWARDS = {"dry": ((0.92, 0.72, 0.58), "#a8945a"), "clover": ((0.62, 0.76, 0.74), "#3f7a5c"), "mown": ((0.84, 0.92, 0.66), "#9fb45c")}  # what stays of the meadow there, what comes to it


def shapes(c):
    """All that lies there in large soft shapes: the coloured guide for the brush, and what else it goes by."""
    walk = CELLS > 0
    low, high = (CELLS == 1) | (CELLS == 4), CELLS == 2
    for x0, y0, x1, y1 in PLAN.get("level", []):  # nobody walks there, but it is meadow like all round it
        high[y0:y1, x0:x1] = True
        walk = walk.copy()
        walk[y0:y1, x0:x1] = True
    for x0, y0, x1, y1, tier in PLAN.get("nooks", []):  # cut into the rock for what stands there (scenes.py)
        walk = walk.copy()
        part = (slice(max(0, round(y0)), max(0, round(y1))), slice(max(0, round(x0)), max(0, round(x1))))
        high[part] |= (tier == 2) & ~walk[part]
        walk[part] = True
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
    wx, wy = c.x + (c.noise(17, 21) - 0.5) * 26, c.y + (c.noise(17, 22) - 0.5) * 26  # no straight border between the moods
    part = {"north": step(46, 24, wy) * step(66, 84, wx) * step(96, 106, c.x + np.maximum(0, 34 - c.y) * 3), "middle": step(80, 98, wx) * step(38, 54, wy) * step(108, 92, wy), "south": step(96, 116, wy)}
    if "moods" in PLAN:  # [which, x, y, reach]
        part = {name: np.zeros_like(wx) for name in MOODS}
        for name, x0, y0, q in PLAN["moods"]:
            part[name] = np.maximum(part[name], step(q, q * 0.6, np.hypot(wx - x0, wy - y0)))
    tones = []
    for i, own in enumerate((GRASS, LIT, DEEP)):
        t = np.broadcast_to(own, c.x.shape + (3,))
        for name, k in part.items():
            t = mix(t, col(MOODS[name][i]), k)
        tones.append(t)
    g = mix(mix(tones[0], tones[1], step(0.54, 0.68, n1 + (n3 - 0.5) * 0.14) * 0.70), tones[2], step(0.45, 0.33, n1 + (n3 - 0.5) * 0.14) * 0.75)
    g = mix(g, RIDGE, step(-0.3, 0.5, up) * 0.45 * (1 - 0.6 * part["north"]))
    wild = np.maximum(step(3.2, 0.3, -rock + (n2 - 0.5) * 2.0) * (up < 0.3), 0)
    g = mix(g, mix(np.broadcast_to(WILD, g.shape), tones[2] * 0.85, np.maximum(part["north"], part["south"]) * 0.8), wild * 0.70)
    for q in PLAN.get("clear", []):
        g = mix(g, LIT, step(q[2], q[2] * 0.3, np.hypot(c.x - q[0], c.y - q[1]) + (n2 - 0.5) * 3) * 0.6)
    for kind, x0, y0, q in PLAN.get("swards", []):  # meadows of another grass, wide and soft at their rims
        if abs(x0 - c.x.mean()) > q + np.ptp(c.x) or abs(y0 - c.y.mean()) > q + np.ptp(c.y):
            continue
        k = step(q, q * 0.55, np.hypot((c.x - x0) * 0.85, c.y - y0) + (n1 - 0.5) * 9 + (n2 - 0.5) * 4 + (n3 - 0.5) * 1.2)
        g = mix(g, g * np.array(SWARDS[kind][0]) + col(SWARDS[kind][1]) * 0.25, k * 0.85)
    near = -water + 0.6  # the bank stands that far beyond the last dry cell
    g = mix(g, col("#68805c"), step(5.0, 2.2, near + (n2 - 0.5) * 2) * 0.6)
    s = mix(mix(np.broadcast_to(SAND, c.x.shape + (3,)), SANDLIT, step(0.0, -1.5, way) * 0.8), SANDEDGE, step(-0.75, -0.05, way) * 0.45)
    on_way = step(0.16, -0.16, way)
    if PLAN.get("trails"):  # footpaths: earth shows through worn grass
        trail, _ = road(c, PLAN["trails"])
        trail = trail + (n2 - 0.5) * 0.7 + (n3 - 0.5) * 0.7
        g = mix(g, g * 0.60 + SAND * 0.34, step(0.25, -0.35, trail) * (0.55 + 0.45 * step(0.36, 0.56, c.noise(1.6, 61))))
        way = np.minimum(way, trail + 0.55)  # less grows there
    meadow = g
    g = mix(g, DEEP * 0.95, step(0.9, 0.1, way) * 0.35)  # the meadow is a little darker where it meets the road
    g = mix(g, s, on_way)
    g = mix(g, SHORE, step(1.15, 0.45, near + (n3 - 0.5) * 0.8))
    for q in PLAN.get("bare", []):
        g = mix(g, GRASS, step(q[2] * 1.1, q[2] * 0.5, np.hypot(c.x - q[0], c.y - q[1]) + (n3 - 0.5) * 1.5) * step(-0.1, 0.3, near))
    g = mix(g, MUD, step(0.15, -0.3, near))
    # the water lies over this part of the land and shows it (painted_water.gdshader): paler by the shore, lanes of wind further out
    far = -near - 0.3
    sea = mix(mix(np.broadcast_to(WATER[0], g.shape), WATER[1], step(0.5, 1.5, far + (n3 - 0.5) * 0.5)), WATER[2], step(1.7, 3.6, far + (n2 - 0.5) * 1.6))
    sea = mix(sea, WATER[3], step(4.0, 13.0, far + (n1 - 0.5) * 6))
    u, v = c.x * 0.97 + c.y * 0.24 + (n1 - 0.5) * 5, -c.x * 0.24 + c.y * 0.97 + (n1 - 0.5) * 7
    lanes = step(0.56, 0.70, c.noise(1.0, 31, 2, u / 11.0, v / 1.9)) * step(0.42, 0.62, c.noise(15, 32))
    sea = mix(sea, WATER[4], lanes * step(1.5, 3.0, far) * 0.55)
    sea = mix(sea, WATER[3], step(0.42, 0.28, c.noise(1.0, 33, 2, u / 13.0, v / 3.0)) * step(2.5, 5.0, far) * 0.5)
    for x0, y0, x1, y1 in PLAN.get("dark", []):  # peat water
        inside = (c.x > x0) & (c.x < x1) & (c.y > y0) & (c.y < y1)
        sea = np.where(inside[..., None], sea * mix(np.array([0.80, 0.84, 0.76]) * np.ones(g.shape), np.array([0.52, 0.55, 0.60]), step(0.8, 6.0, far + (n2 - 0.5) * 2)), sea)
    wet_ = step(0.0, 0.25, far)
    gap = step(-0.1, 0.25, rock) * (1 - step(-0.15, 0.25, up))  # under the cliffs
    g = mix(g, mix(np.broadcast_to(ROCK * 0.82, c.x.shape + (3,)), MOSS * 0.8, n2), gap)
    forest = step(0.6, 1.8, rock)
    g = mix(g, mix(np.broadcast_to(col("#3f5a41"), g.shape), tones[2] * 0.85, part["north"] * (step(12, 15, c.y) if "moods" not in PLAN else 1.0)), forest * 0.85)
    for x0, y0, x1, y1 in PLAN.get("courts", []):  # old flags, grass where they are gone
        edge = np.minimum(np.minimum(c.x - x0, x1 - c.x), np.minimum(c.y - y0, y1 - c.y))
        u, v = c.x / 1.5 + (n3 - 0.5) * 0.10, c.y / 1.15 + (n2 - 0.5) * 0.10
        u = u + 0.5 * (np.floor(v) % 2)
        own = np.sin(np.floor(u) * 12.9898 + np.floor(v) * 78.233) * 43758.5453
        own = own - np.floor(own)
        fu, fv = np.abs(u - np.floor(u) - 0.5), np.abs(v - np.floor(v) - 0.5)
        joint = np.maximum(step(0.43, 0.49, fu), step(0.42, 0.485, fv))
        flag = mix(np.broadcast_to(col("#8f8570"), g.shape) * (0.86 + 0.26 * own)[..., None], col("#56574f"), joint * 0.85)
        lies = step(0.0, 1.2, edge + (n2 - 0.5) * 2.0) * step(0.30, 0.42, own * 0.55 + n3 * 0.45)
        g = mix(g, tones[0] * 0.92, step(-1.5, 0.5, edge) * forest)
        g = mix(g, flag, lies)

    for x0, y0, q in PLAN.get("rounds", []):  # trodden earth under round pavings; their stones are `slabs`
        u, v = c.x - x0, c.y - y0
        d = np.hypot(u, v) + (n3 - 0.5) * 0.25
        g = mix(g, tones[0], step(q + 2.5, q + 0.5, d) * step(-0.1, 0.25, rock))
        g = mix(g, s, step(q, q - 1.5, d + (n2 - 0.5) * 2) * 0.55)

    g = camps(c, g, rock, n2, n3)
    trod = np.zeros_like(c.x)
    for _, x0, y0 in PLAN.get("camps", []):
        trod = np.maximum(trod, step(4.3, 3.0, np.hypot((c.x - x0) / 1.1, (c.y - y0) / 0.9)))

    shade, dark, contact, pool = cast(c, up, n2, n3)
    shade = np.clip(np.maximum(shade * 0.92, contact), 0, 1)
    shade *= 1 - 0.55 * gap  # plants stand there
    warm = np.maximum(drawn.lights(c, PLAN, n2), step(0.58, 0.78, pool) * 0.22)
    deep = step(2.2, 0.2, -up) * step(0.05, -0.1, up)  # the foot of the cliff: darker than it is, so that it drops
    low_end = np.zeros_like(walk)  # where a ramp runs out into low ground nothing drops
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        low_end |= low & np.roll(ramp, (dy, dx), (0, 1))
    falls = step(-0.8, -3.0, c.field(low_end, 0.6))
    shade, deep = np.maximum(shade * falls, dark * 0.9), deep * falls
    off = way
    for x0, y0, q, *_ in PLAN.get("floors", []) + PLAN.get("squares", []):
        off = np.minimum(off, np.hypot(c.x - x0, c.y - y0) - q)
    day = mix(mix(np.broadcast_to(COOL, g.shape), FAR, step(2.5, 8.0, off + (n2 - 0.5) * 3)), WARM, warm)  # darker only away from roads and floors, where fights are
    light = day * mix(np.ones(g.shape), np.array([0.50, 0.60, 0.77]), deep * 0.85) * mix(np.ones(g.shape), SHADE, shade)
    shaded = g * light
    shaded = mix(shaded, sea * mix(np.ones(g.shape), SHADE, dark * 0.5), wet_)
    for x0, y0, q in PLAN.get("glow", []):  # a pale light on the ground, from nobody knows where
        shaded = mix(shaded, col("#d6d79a"), step(q, 0.2, np.hypot(c.x - x0, c.y - y0) + (n3 - 0.5) * 0.5) * 0.75)
    sun = 1 - np.maximum(np.maximum(shade, deep * 0.8), wild * 0.6)  # the dark grass under cliffs counts as half in shade
    lie = np.where(on_way > 0.5, ang, -math.pi / 2 + (n2 - 0.5) * 1.6)  # along the road on it, downwards in the grass
    lie = np.where(wet_ > 0.5, 0.24 + (n2 - 0.5) * 0.5, lie)
    return shaded, sun, {"way": way, "near": near, "rock": rock, "up": up, "shade": shade, "n1": n1, "on_way": on_way, "lie": lie,
                         "base": mix(g, shaded, wet_), "light": mix(light, np.ones(g.shape), wet_), "grass": meadow, "trod": trod, "day": day}


def open_():
    """How much sun is left, five dots a cell: who walks there darkens by it. And what colour dust has there."""
    c = Canvas(*FROM, (SIDE * MANY * 10,) * 2, 10)
    seen, sun, f = shapes(c)
    if "day" in f:  # for what stands on the ground (painted_piece.gdshader), half of it a whole
        Image.fromarray((np.clip(f["day"][4::10, 4::10] / 2, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "day.webp"), lossless=True)
        half = np.clip(nd.zoom(f["light"], (0.5, 0.5, 1), order=1) / 2, 0, 1)  # all of it, for stones and blades (bodies.py)
        Image.fromarray((half * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "light.webp"), quality=94, method=5)
    hard = getattr(c, "crisp", np.zeros_like(sun))  # cut stone and iron, where a shell leaves no crater
    dust = np.dstack([np.clip(seen, 0, 1), (hard > 0.7).astype(float)])[5::10, 5::10]
    Image.fromarray((dust * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "dust.webp"), lossless=True, exact=True)  # a dot a cell
    sun = nd.gaussian_filter(sun, 1.6)
    im = Image.fromarray((np.clip(sun, 0, 1) * 255 + 0.5).astype(np.uint8))
    im.resize((SIDE * MANY * 5,) * 2, Image.BOX).convert("RGB").save(os.path.join(OUT, "open.webp"), quality=90, method=5)


def tile(row, column):
    size = SIDE * PPM + 2 * (EDGE + MORE)
    c = Canvas(FROM[0] + column * SIDE - (EDGE + MORE) / PPM, FROM[1] + row * SIDE - (EDGE + MORE) / PPM, (size, size), PPM)
    guide, _, f = shapes(c)
    guide = f.get("base", guide)  # what is drawn gets its light last
    img = guide.copy()
    strokes(c, img, guide, 1, 2.4, 2.0, 0.75, 0.035, f["lie"], None, 0.6, 0.012)
    strokes(c, img, guide, 2, 1.2, 2.2, 0.60, 0.040, f["lie"], None, 0.5, 0.014)
    calm = 1 - 0.55 * step(0.3, -1.2, f["way"])
    strokes(c, img, guide, 3, 0.60, 1.5, 0.50, 0.042, f["lie"], calm * 0.9, 0.45, 0.014)
    strokes(c, img, guide * 1.04, 4, 0.34, 0.5, 0.45, 0.045, f["lie"], calm * 0.5 * (1 - f["on_way"]), 0.4, 0.014)
    c.guide = guide
    if "light" in f:
        f["shade"] = f["shade"] * 0
    details(c, img, f["way"], f["near"], f["rock"], f["up"], f["shade"], f["n1"])
    if "light" in f:
        hard = np.zeros_like(c.x)
        drawn.lay(c, img, hard)
        drawn.grow(c, img, hard, f)
        x0, y0 = FROM[0] + column * SIDE, FROM[1] + row * SIDE
        mine = [q for q in c.tufts if x0 <= q[0] < x0 + SIDE and y0 <= q[1] < y0 + SIDE]
        np.array(mine, "<f4").reshape(-1, 9).tofile(os.path.join(OUT, f"tufts_{row}{column}.bin"))
        img = img * f["light"]
        if "after" in f:  # what shines by itself
            img = f["after"](img)
    return np.clip(img[MORE:-MORE, MORE:-MORE], 0, 1)


def details(c, img, way, near, rock, up, shade, n1):
    """At borders, hardly any where one walks: tufts over the road's edge, stones beside it, flowers in the open."""
    at = lambda f, x, y: f[min(c.h - 1, max(0, int((y - c.y0) * c.ppm))), min(c.w - 1, max(0, int((x - c.x0) * c.ppm)))]
    inside = lambda x, y: c.x0 <= x < c.x0 + c.w / c.ppm and c.y0 <= y < c.y0 + c.h / c.ppm
    todo = []
    for bx, by, i in [(bx, by, i) for bx, by in c.patches() for i in range(46)]:
        r = np.random.default_rng((bx + 1000, by + 1000, i))
        x, y = (bx + r.random()) * 4, (by + r.random()) * 4
        if not inside(x, y):
            continue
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
                if inside(fx, fy) and at(way, fx, fy) > 0.5:
                    todo.append((fy, "flower", fx, r.uniform(0.07, 0.12)))
    for x, y, s in PLAN.get("slabs", []):
        if inside(x, y):
            c.r = np.random.default_rng((int(x * 100), int(y * 100)))
            slab(c, img, x, y, s, (col("#9c917a") * c.r.uniform(0.88, 1.08)) * mix(np.ones(3), SHADE, at(shade, x, y)).reshape(3))
    petal = [col("#c9c3b4"), col("#b9a4bd"), col("#c9b070")]
    for y, kind, x, s in sorted(todo):
        r = c.r = np.random.default_rng((int((x + 100) * 1000), int((y + 100) * 1000)))
        k = mix(np.ones(3), SHADE, at(shade, x, y)).reshape(3)
        if kind == "tuft":
            own = r.uniform(0.92, 1.06)
            here = at(c.guide, x, y)  # of the ground it stands on, so that none stands out
            tuft(c, img, x, y, s, here * 0.72 + col("#587a4b") * k * 0.08, np.minimum(1, here * 1.22 * own + col("#abbd66") * k * 0.06), int(r.integers(5, 8)))
        elif kind == "stone":
            stone(c, img, x, y, s, (col("#8b8a80") if at(near, x, y) > 2 else col("#7c8785")) * k * r.uniform(0.9, 1.08))
        else:
            flower(c, img, x, y, s, petal[int(x // 7) % 3] * k)


def save(name, a):
    grey = a.mean(2, keepdims=True)
    a = np.clip((grey + (a - grey) * 0.94) * 0.84 + 0.03, 0, 1)  # units are to have the strong colours
    Image.fromarray((a * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, "ground_" + name + ".webp"), quality=90, method=5)


def main(script):
    os.makedirs(OUT, exist_ok=True)
    fit(CELLS.shape[1], CELLS.shape[0])
    asked = sys.argv[1:] or ["open"] + [f"{r}{c}" for r in range(MANY) for c in range(MANY)]
    if len(asked) > 1:
        from concurrent.futures import ThreadPoolExecutor
        each = lambda n: subprocess.run([sys.executable, os.path.abspath(script), n]).returncode
        if "open" in asked:  # four GB by itself on a large map
            asked.remove("open")
            assert each("open") == 0, "open"
        with ThreadPoolExecutor(3) as them:
            lost = [n for n, bad in zip(asked, them.map(each, asked)) if bad]
        for n in lost:  # most likely for lack of memory: once more, alone
            assert each(n) == 0, n
    else:
        t0 = time.time()
        if asked[0] == "open":
            open_()
        else:
            save(asked[0], tile(int(asked[0][0]), int(asked[0][1])))
        print(f"{asked[0]} {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main(__file__)
