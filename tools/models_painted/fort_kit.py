"""The fortress of the last stand: what its pieces share. All of it stands on whole cells, along x; the outer side of a wall is -y. Stone in
chunks that are loose from the start and only look like one wall: what has to fall is a bone of its own. It breaks in three clips, one after
the other: `crack`, `breach`, `death` (view/breaks3d.gd). Two stones: the outer ring new, pale and squared, the inner one older, round and mossy."""
import math

from mathutils import Matrix, Quaternion, Vector

from shapes import *
from paint import mix, rgb, step
from humans_houses import *
from model import Model, ease, fly, hang, settle, wave

WALK, TEETH = 2.4, 3.2
CORE = "#6f6558"                              # what one sees where it is broken
NEW = dict(col="#9c9385", dark="#7a7268", trim="#b6ac9b", h=0.30, w=0.62)
OLD = dict(col="#8b8a78", dark="#63655a", trim="#a3a08c", h=0.38, w=0.56)
WOOD, WOOD_PALE, SLATE = "#563f31", "#6e5745", "#4a4a55"


def masonry(s=NEW, foot=0.5, faces="xy", moss=None, lit=()):
    """Cut stone outside; rubble and mortar where a chunk parts from the next. faces: which sides are outside ("y", or "xy" round about).
    lit: windows, as for `windows`, with (w, h) at the end."""
    old = s is OLD

    def f(c):
        u, v = flat(c)
        if old:                               # laid by eye: rows that sink and swell
            v = v + 0.05 * np.sin(u * 2.1) + 0.03 * np.sin(u * 5.3 + 1)
            u = u + 0.07 * np.sin(v * 9)
        row = np.floor(v / s["h"])
        x = u / s["w"] + 0.5 * (row % 2) + 0.13 * np.sin(row * 7.7)
        a, b = np.abs((v / s["h"]) % 1 - 0.5) * s["h"], np.abs(x % 1 - 0.5) * s["w"]
        gap = np.minimum(0.5 * s["h"] - a, 0.5 * s["w"] - b)
        if old:                               # round corners
            gap = np.minimum(gap, 0.11 - np.hypot(np.maximum(a - 0.5 * s["h"] + 0.11, 0), np.maximum(b - 0.5 * s["w"] + 0.11, 0)))
        one = np.sin(row * 12.9898 + np.floor(x) * 78.233) * 43758.5453
        one = one - np.floor(one)
        n = c.noise(0.5, 2, 3)
        col = mix(np.tile(rgb(s["dark"]), (c.n, 1)), np.tile(rgb(s["col"]), (c.n, 1)), step(0.10, 0.55, one * 0.55 + n * 0.45 + 0.15))
        col = mix(col, np.tile(rgb(s["trim"]), (c.n, 1)), (one > 0.86).astype(np.float32) * 0.7)
        col = mix(col, np.tile(rgb("#4a4440"), (c.n, 1)), step(0.022, 0.010, gap))
        col = mix(col, np.tile(rgb(s["dark"]) * 0.86, (c.n, 1)), step(foot + 0.2, foot - 0.3, c.P[:, 2] + 0.25 * (n - 0.5)) * 0.6)
        m = (0.34 if old else 0.0) if moss is None else moss
        if m:
            g = c.noise(0.34, 2, 29) + 0.22 * np.maximum(c.N[:, 2], 0) + 0.16 * step(0.9, 0.0, c.P[:, 2])
            col = mix(col, mix(np.tile(rgb("#4d5738"), (c.n, 1)), np.tile(rgb("#67734a"), (c.n, 1)), step(0.2, 0.9, c.N[:, 2])), step(1.02 - 0.5 * m, 1.06 - 0.5 * m, g))
        d = plain(c, col, 0.9, edge=s["trim"] if old else "#dcd2c0", edgy=0.7)
        d["h"] += 0.018 * step(0.012, 0.045, gap)
        inner = np.abs(c.N[:, 0]) > 0.6 if faces == "y" else np.zeros(c.n, bool)
        k = np.hypot((c.P[:, 1] / 0.19 + 0.5 * (np.floor(c.P[:, 2] / 0.17) % 2)) % 1 - 0.5, (c.P[:, 2] / 0.17) % 1 - 0.5)
        r = plain(c, mix(np.tile(rgb("#554c43"), (c.n, 1)), np.tile(rgb("#948775"), (c.n, 1)), step(0.48, 0.36, k) * (0.5 + 0.5 * one)), 1.0, edge="#b5a892", edgy=0.3)
        d = lay(d, r, inner.astype(np.float32))
        for at, z0, n_, w, h in lit:
            d = windows(d, c, [(at, z0, n_)], w, h)
        return d
    return f


def slates(h=0.20, w=0.24, hem=0.09):
    """Dark slates in rows, no two alike, gold along the eave alone. For a sheet: q is (across, down)."""
    def f(c):
        u, v = c.q[:, 0], c.q[:, 1]
        v = v - v.min()
        row = np.floor(v / h)
        x = u / w + 0.5 * (row % 2)
        one = np.sin(row * 31.7 + np.floor(x) * 17.3) * 9631.1
        one = one - np.floor(one)
        col = mix(np.tile(rgb("#43444d"), (c.n, 1)), np.tile(rgb("#6b6c74"), (c.n, 1)), one * 0.8)
        deep = (v / h) % 1
        col = col * (np.where((deep > 0.86) | (np.abs(x % 1 - 0.5) > 0.46), 0.5, 1.0) * (1.10 - 0.22 * deep))[:, None]
        d = plain(c, col * np.where(c.q[:, 2] < -0.5, 0.5, 1.0)[:, None], 0.7, edge="#9a9ba3", edgy=0.5)
        d["h"] += 0.012 * deep
        return lay(d, gold()(c), (v > v.max() - hem).astype(np.float32))
    return f


def chunk(pts, y0, y1, skin, bevel=0.03):
    """An outline in x and z, from y0 to y1."""
    return slab(pts, y1 - y0, bevel, skin).move(0, (y0 + y1) / 2, 0)


def jagged(x, z0, z1, seed, wide=0.14, n=4):
    """A line up through the courses, as walls crack."""
    r = np.random.default_rng(seed)
    out = []
    for i in range(n):
        q = x + r.uniform(-wide, wide)
        out += [(q, z0 + (z1 - z0) * i / n), (q, z0 + (z1 - z0) * (i + 1) / n)]
    return [p for i, p in enumerate(out) if i in (0, len(out) - 1) or (i % 2 == 0) or n < 3 or True]


def timber(a, b, r=0.07, col=WOOD):
    return limb([V(*a), V(*b)], [(r, r)] * 2, (4, 2), (20, 40), boards(col, 0.2), power=4, up=(0.2, 0.3, 1)).set(name="timber", dens=0.6)


def plank(x0, x1, y0, y1, z, col=WOOD_PALE, t=0.06):
    return block([(x, y, q) for x in (x0, x1) for y in (y0, y1) for q in (z - t, z)], 0.008, boards(col, 0.22, x1 - x0 < y1 - y0)).set(name="planks", dens=0.7)


def colours(top, w, l, out=(0, -1, 0)):
    """The long banner: gold, with the sign of the helm's arrow, a dark hem."""
    return banner(top, w, l, out, True, 0.05).set(dens=0.9)


# --- how it breaks ---

def turned(x=0, y=0, z=0):
    r = lambda a, d: Matrix.Rotation(math.radians(d), 3, a)
    return r("Z", z) @ r("Y", y) @ r("X", x)


def topple(p, b, k, to, lie, high=0.5):
    """A stone that goes over the edge: k 0 to 1 from where it is to `to` (from its rest), lying turned by `lie`. It falls, it does not glide."""
    if k <= 0:
        return
    x, y, z = to
    out = min(1.0, k * 1.5)
    p.move(b, x * out, y * out, z * k * k + high * 4 * k * (1 - k) * 0.35)
    p.turn(b, x=lie[0] * k, y=lie[1] * k, z=lie[2] * k)


def after(s, start, seconds):
    return ease(s, (start, 0), (start + seconds, 1, "line"))


class Fall:
    """What lies where after each stage: {bone: (stage it goes in, second it goes, how long, to, turned)}."""

    def __init__(self, m, loose, leans=None, seconds=(1.1, 1.6, 2.0), idle=None, also=None):
        self.loose, self.leans, self.sec, self.also = loose, leans or {}, seconds, also
        m.clip("idle", 8.0, idle or (lambda p, t: None), True)
        m.clip("crack", seconds[0], lambda p, t: self.at(p, 1, t * seconds[0]), False)
        m.clip("breach", seconds[1], lambda p, t: self.at(p, 2, t * seconds[1]), False)
        m.clip("death", seconds[2], lambda p, t: self.at(p, 3, t * seconds[2]), False)
        m.clip("rise", 2.0, lambda p, t: self.rise(p, t), False)
        m.info["stays"] = True
        self.m = m

    def at(self, p, stage, s):
        for b, steps in self.loose.items():
            for st, start, long, to, lie in steps:
                if st < stage:
                    topple(p, b, 1.0, to, lie)
                elif st == stage:
                    topple(p, b, after(s, start, long), to, lie)
        for b, by in self.leans.items():     # {stage: (x, y, z moved, x, y, z turned)}: settles there with a jolt
            was = (0,) * 6
            for st in range(1, stage):
                was = by.get(st, was)
            now = by.get(stage, was)
            k = ease(s, (0.05, 0), (0.30, 1, "in"))
            j = settle(s, 0.30, 1, 6, 9) * 0.25 if s > 0.30 else 0
            q = [a + (c - a) * (k + j * (0.6 if c != a else 0)) for a, c in zip(was, now)]
            p.move(b, *q[:3]).turn(b, *q[3:])
        if self.also:
            self.also(p, stage, s)

    def rise(self, p, t):
        """Built, or built up again: course by course."""
        names = [b for b in self.loose if p.bones[b][1] in (None, "root", "all")]
        z = {b: p.bones[b][0][2] for b in names}
        for b in names:
            i = z[b] / max(max(z.values()), 0.1)
            k = ease(t, (0.55 * i, 0), (0.55 * i + 0.42, 1, "out"))
            p.move(b, 0, 0, -(z[b] + 1.6) * (1 - k))


def ring(n, r, turn=0.0):
    return [(r * math.cos(TAU * (i + 0.5) / n + turn), r * math.sin(TAU * (i + 0.5) / n + turn)) for i in range(n)]


def round_masonry(at, r, s=NEW, lit=(), foot=0.5):
    """For what is round: courses that run about it. lit: (degrees, foot, width, height) of windows."""
    base = masonry(s, foot, "xy")
    at = V(*at)

    def f(c):
        P, N = c.P, c.N
        a = np.arctan2(P[:, 1] - at[1], P[:, 0] - at[0])
        c.P = np.column_stack([a * r, np.zeros(c.n), P[:, 2]]).astype(P.dtype)
        c.N = np.column_stack([np.zeros(c.n), -np.ones(c.n), np.zeros(c.n)]).astype(N.dtype)
        top = N[:, 2] > 0.75
        c.P[top] = P[top]
        c.N[top] = N[top]
        try:
            d = base(c)
        finally:
            c.P, c.N = P, N
        for to, z0, w, h in lit:
            q = np.angle(np.exp(1j * (a - math.radians(to)))) * r
            e = arch(q, P[:, 2] - z0, w, h)
            d = lay(d, plain(c, NEW["trim"], 0.9), ((e < 0.075) & ~top).astype(np.float32))
            bar = (np.abs(q) < 0.018) | (np.abs(P[:, 2] - z0 - h * 0.45) < 0.018)
            d = lay(d, light(*EMBER, by=lambda c: np.clip(-e * 7 + 0.15, 0, 1))(c), ((e < 0) & ~bar & ~top).astype(np.float32))
        return d
    return f


def cone(at, r, z, high, n=10, trim=True):
    """A pointed roof of slates, a little hollow, a gold ball on it."""
    at = V(*at)
    fn = lambda u, v: np.stack([at[0] + r * (v ** 0.92 * 0.97 + 0.03) * np.cos(-TAU * u), at[1] + r * (v ** 0.92 * 0.97 + 0.03) * np.sin(-TAU * u), z + high * (1 - v) + 0 * u], -1)
    out = [sheet(fn, (n, 3), (110, 60), 0.07, slates(0.22, 0.26)).set(name="cone", dens=0.8, soft=50)]
    out.append(lathe([(-0.06, 0.0), (-0.05, 0.10), (0.06, 0.09), (0.12, 0.045), (0.20, 0.09), (0.29, 0.06), (0.52, 0.0)], 8, 36, gold(), 0.008, "z").move(at[0], at[1], z + high - 0.05).set(name="ball", dens=0.7))
    return out


def wedge(at, r0, r1, z0, z1, a0, a1, skin, n=3, hole=0.0):
    """A quarter of something round."""
    pts = []
    for z, r in ((z0, r0), (z1, r1)):
        for i in range(n):
            a = a0 + (a1 - a0) * i / (n - 1)
            pts.append((at[0] + r * math.cos(a), at[1] + r * math.sin(a), z))
        pts.append((at[0] + hole * math.cos((a0 + a1) / 2), at[1] + hole * math.sin((a0 + a1) / 2), z))
    return block(pts, 0.03, skin)
