"""What is drawn on the ground of the moor, thing by thing: stones of roads, round floors and steps, grass in tufts, flowers.
ground.py calls it between the brush and the light. What lies where: `floors`, `steps`, `paving`, `lights` and `roads` of the plan.
All of it is made once for the whole land from the plan's own seed, so that pictures fit together. Look: docs/painted.md, Drawn ground."""
import functools
import math

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import Voronoi

SUN = np.array([-0.81, 0.58])  # towards it, on the ground
GAP = 0.05  # half of what is between two stones


def col(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


STONE = [col(h) for h in ("#7f8a86", "#8b9089", "#74827f", "#8f8c7d", "#7a8878")]
PALE, DARK = col("#a19d8a"), col("#66756f")
MOSS, BED = col("#4a6340"), col("#2f3f38")


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def round_corners(line):
    p = np.array(line, float)
    for _ in range(3):
        p = np.concatenate([p[:1], np.stack([p[:-1] * 0.75 + p[1:] * 0.25, p[:-1] * 0.25 + p[1:] * 0.75], 1).reshape(-1, 2), p[-1:]])
    return p


def off_road(x, y, roads, but=-1):
    """From points to the edge of the nearest road, below 0 on it."""
    best = np.full(np.shape(x), 99.0)
    for n, way in enumerate(roads):
        if n == but:
            continue
        p = round_corners(way["line"])
        for a, b in zip(p, p[1:]):
            d = b - a
            l = (d ** 2).sum()
            if l > 1e-9:
                t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / l, 0, 1)
                best = np.minimum(best, np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1]) - way["wide"])
    return best


def soft(x, y, metres, seed):
    """Noise 0 to 1 at points."""
    g = np.random.default_rng(seed).random((420, 420))
    v = nd.map_coordinates(g, [(np.atleast_1d(y) + 60) / metres, (np.atleast_1d(x) + 60) / metres], order=3, mode="wrap")
    return np.clip((v - 0.5) * 1.5 + 0.5, 0, 1)


def sector(x, y, r0, r1, a0, a1):
    n = 4
    out = [(x + math.cos(a0 + (a1 - a0) * i / n) * r1, y + math.sin(a0 + (a1 - a0) * i / n) * r1) for i in range(n + 1)]
    return np.array(out + [(x + math.cos(a) * r0, y + math.sin(a) * r0) for a in (a1, a0)])


@functools.lru_cache(None)
def stones(of):
    """All stones of the land: [corners, colour, what is special: "", "carved", "step", "wheel", seed]."""
    import ground as G
    P, r, out = G.PLAN, np.random.default_rng(77), []
    roads, floors = P["roads"], P.get("floors", [])
    walk = G.CELLS > 0
    free = nd.distance_transform_edt(walk)

    def put(p, tone, what=""):
        x, y = p.mean(0)
        if 0 <= x < walk.shape[1] and 0 <= y < walk.shape[0] and free[int(y), int(x)] > 0.9:
            out.append((p, tone * r.uniform(0.90, 1.10) * np.array([1 + r.normal(0, 0.02), 1, 1 - r.normal(0, 0.02)]), what, len(out)))

    def some():
        return STONE[r.integers(0, len(STONE))]

    for x, y, size, gone in floors:  # rings round a middle, a border with a pattern, and where it breaks off
        q, n_ring = 1.5, 0
        put(np.array([(x + math.cos(a) * 1.5, y + math.sin(a) * 1.5) for a in np.arange(16) * math.pi / 8]), PALE, "wheel")
        while q < size:
            left = size - q
            border = n_ring % 4 == 1
            wide = 0.50 if border else r.uniform(0.85, 1.10)
            n = max(6, round(2 * math.pi * (q + wide / 2) / (0.75 if border else r.uniform(1.1, 1.4))))
            n += n % 2 if border else 0
            turn = r.uniform(0, 6.28)
            cuts = turn + (np.arange(n + 1) + np.append(r.uniform(-0.16, 0.16, n), 0) * (not border)) / n * 2 * math.pi
            cuts[n] = cuts[0] + 2 * math.pi
            for i in range(n):
                a = (cuts[i] + cuts[i + 1]) / 2
                u, v = x + math.cos(a) * (q + wide / 2), y + math.sin(a) * (q + wide / 2)
                lost = soft(u, v, 3.6, 91)[0] * 0.8 + r.random() * 0.2
                if lost < gone * (0.45 + 0.75 * step(0.35, 1.0, q / size)):
                    continue
                put(sector(x, y, q, q + wide, cuts[i], cuts[i + 1]), (DARK if i % 2 else PALE) if border else some(), "carved" if border and i % 2 == 0 and r.random() < 0.7 else "")
            q += wide
            n_ring += 1
        n = round(2 * math.pi * size / 0.95)
        for i in range(n):  # the kerb
            a = (i + 0.5) / n * 2 * math.pi
            u, v = x + math.cos(a) * size, y + math.sin(a) * size
            if off_road(np.array([u]), np.array([v]), roads)[0] > -0.2 and soft(u, v, 3.0, 92)[0] > gone * 0.95:
                put(sector(x, y, size + 0.05, size + 0.48, a - math.pi / n, a + math.pi / n), PALE)
    for x0, y0, x1, y1, every, bulge in P.get("steps", []):  # broad steps down to the right, bowed
        x, mid = x0, (y0 + y1) / 2
        while x < x1:
            bow = lambda y: x + bulge * (1 - ((y - mid) / (y1 - y0) * 2) ** 2)
            y = y0 + r.uniform(0, 0.4)
            while y < y1 - 0.4:
                l = min(r.uniform(1.0, 1.7), y1 - y)
                if soft(x, y, 3.0, 93)[0] > 0.20:
                    put(np.array([(bow(y) - every, y), (bow(y), y), (bow(y + l), y + l), (bow(y + l) - every, y + l)]), PALE * 0.97, "step")
                y += l
            x += every
    kerbs = []
    for n, way in enumerate(roads):
        p = round_corners(way["line"])
        p = p[np.append(True, np.hypot(*np.diff(p, axis=0).T) > 1e-6)]
        for side in (-1, 1):
            d = np.diff(p, axis=0)
            l = np.hypot(*d.T)
            m = np.stack([-d[:, 1], d[:, 0]], 1) / l[:, None] * side * (way["wide"] + 0.10)
            far = np.concatenate([[0], np.cumsum(l)])
            s = 0.0
            while s < far[-1] - 1:
                long = r.uniform(0.65, 1.15)
                i = min(len(l) - 1, np.searchsorted(far, s + long / 2) - 1)
                at = p[i] + d[i] * (s + long / 2 - far[i]) / l[i] + m[i]
                kerbs.append((at, d[i] / l[i], long, n))
                s += long
    at = np.array([k[0] for k in kerbs])
    good = paved(P, at[:, 0], at[:, 1])
    other = np.array([off_road(np.array([k[0][0]]), np.array([k[0][1]]), roads, k[3])[0] if g > 0.15 else 0 for k, g in zip(kerbs, good)])
    for (q, t, long, _), g, o, luck in zip(kerbs, good, other, soft(at[:, 0], at[:, 1], 2.4, 94)):
        if luck * 0.8 + 0.2 * r.random() < 1.05 - g or o < 0.25 or in_floor(floors, *q, 0.5):
            continue
        u, v = t * long / 2, np.array([-t[1], t[0]]) * r.uniform(0.18, 0.24)
        put(np.array([q - u - v, q + u - v, q + u + v, q - u + v]), PALE * 0.95)
    y, x = np.mgrid[-4:170:0.84, -4:180:0.98]  # flags of the roads, no two alike
    x = x + (np.arange(x.shape[0]) % 2)[:, None] * 0.49
    x, y = (x + r.uniform(-0.27, 0.27, x.shape)).ravel(), (y + r.uniform(-0.24, 0.24, y.shape)).ravel()
    good = paved(P, x, y)
    near = np.flatnonzero(good > 0.02)
    x, y, good = x[near], y[near], good[near]
    d = off_road(x, y, roads)
    near = d < 1.6
    x, y, good, d = x[near], y[near], good[near], d[near]
    if len(x) > 4:
        vor = Voronoi(np.stack([x, y], 1))
        lost = soft(x, y, 2.9, 95) * 0.78 + r.random(len(x)) * 0.22
        for i in np.flatnonzero((d < -0.32) & (lost > 1.02 - good)):
            c = vor.regions[vor.point_region[i]]
            if -1 in c or not c or in_floor(floors, x[i], y[i], 0.75) or any(a - 1 < x[i] < e and b < y[i] < g for a, b, e, g, *_ in P.get("steps", [])):
                continue
            p = vor.vertices[c]
            if np.ptp(p, 0).max() < 2.2:
                put(p, some(), "carved" if r.random() < 0.02 else "")
    return out


def in_floor(floors, x, y, more):
    return any(math.hypot(x - a, y - b) < q + more for a, b, q, _ in floors)


def paved(P, x, y):
    """How whole the paving of the roads is there, 0 to 1."""
    out = np.zeros(np.shape(x))
    for a, b, q, k in P.get("paving", []):
        out = np.maximum(out, k * step(q, q * 0.45, np.hypot(x - a, y - b)))
    return out


def planes(p):
    d = np.roll(p, -1, 0) - p
    l = np.hypot(*d.T)
    p, d, l = p[l > 0.03], d[l > 0.03], l[l > 0.03]
    n = np.stack([d[:, 1], -d[:, 0]], 1) / l[:, None]
    if ((p.mean(0) - p) * n).sum(1).mean() > 0:
        n = -n
    return n, (n * p).sum(1)


def carving(what, u, v, size):
    """Lines cut into a stone, as a distance: a wheel of leaves, of those who built the old road, and a leaf between two dots."""
    if what == "wheel":
        q, a = np.hypot(u, v) / size, np.arctan2(v, u)
        k = (a / (2 * math.pi / 8)) % 1 - 0.5
        leaf = np.abs(np.abs(k) * 2 * math.pi / 8 * q - 0.16 * np.sin(np.clip((q - 0.26) / 0.48, 0, 1) * math.pi))
        leaf = np.where((q > 0.26) & (q < 0.74), leaf, 9)
        return np.minimum(np.minimum(np.abs(q - 0.20), np.abs(q - 0.84)), leaf) * size
    w = 0.10 * np.cos(np.clip(u / 0.24, -1, 1) * math.pi / 2)
    return np.minimum(np.where(np.abs(u) < 0.24, np.abs(np.abs(v) - w), 9), np.where(np.abs(u) < 0.15, np.abs(v), 9))


def lay(c, img, hard):
    """Draws the stones that touch this canvas; `hard` is 1 where there is one."""
    here = []
    for s in stones(0):
        lo, hi = s[0].min(0) - 0.3, s[0].max(0) + 0.3
        a, b = int((lo[0] - c.x0) * c.ppm), int((hi[0] - c.x0) * c.ppm) + 1
        e, f = int((lo[1] - c.y0) * c.ppm), int((hi[1] - c.y0) * c.ppm) + 1
        if b > 0 and f > 0 and a < c.w and e < c.h:
            here.append((s, slice(max(0, e), min(c.h, f)), slice(max(0, a), min(c.w, b))))
    made = []
    for (p, tone, what, seed), ys, xs in here:
        r = np.random.default_rng(seed + 5000)
        x, y = c.x[ys, xs], c.y[ys, xs]
        k = r.random(6) * 6.28
        x = x + 0.016 * np.sin(y * 8 + k[0]) + 0.009 * np.sin(y * 21 + k[1])
        y = y + 0.016 * np.sin(x * 8 + k[2]) + 0.009 * np.sin(x * 21 + k[3])
        n, h = planes(p)
        if what not in ("step", "wheel") and r.random() < 0.30:  # a corner is off
            i = r.integers(0, len(p))
            mid = p.mean(0)
            o = (p[i] - mid) / np.hypot(*(p[i] - mid))
            n, h = np.vstack([n, o]), np.append(h, (o * p[i]).sum() - r.uniform(0.10, 0.24))
        e = x[..., None] * n[:, 0] + y[..., None] * n[:, 1] - h
        top = e.max(-1, keepdims=True)
        w = np.exp((e - top) * 22)
        d = top[..., 0] + np.log(w.sum(-1)) / 22 + GAP
        w /= w.sum(-1, keepdims=True)
        made.append((x, y, d, (w @ n) @ SUN, r))
        under = step(0.13, 0.03, d) * 0.90  # the gap: dark, with moss in it
        sub = img[ys, xs]
        sub += (mix(np.broadcast_to(BED, sub.shape), MOSS * 0.72, step(0.5, 0.8, np.sin(x * 3.1 + k[0]) * np.sin(y * 2.7 + k[1]) * 0.5 + 0.5)) - sub) * under[..., None]
    for ((p, tone, what, seed), ys, xs), (x, y, d, sun, r) in zip(here, made):
        k = r.random(6) * 6.28
        mid = p.mean(0)
        u, v = x - mid[0], y - mid[1]
        on = step(0.018, -0.018, d)
        t = np.broadcast_to(tone, d.shape + (3,)).copy()
        wash = np.sin(u * 2.3 + k[0] + np.sin(v * 3 + k[1])) * np.sin(v * 2.7 + k[2])
        t *= (1 + 0.055 * step(-0.25, 0.1, wash) - 0.055 * step(0.1, 0.5, wash) + 0.06 * (u * SUN[0] + v * SUN[1]))[..., None]
        rim = step(-0.17, -0.06, d)
        t = mix(t, t * np.array([0.66, 0.74, 0.82]), rim * step(0.15, 0.85, -sun))
        t = mix(t, np.minimum(1, t * np.array([1.24, 1.20, 1.06])), rim * step(0.15, 0.80, sun))
        t = mix(t, np.minimum(1, t * np.array([1.30, 1.26, 1.10])), step(-0.075, -0.045, d) * step(0.35, 0.8, sun) * 0.8)
        luck = r.random()
        if what == "step":  # its riser on the side away from the sun
            t = mix(t, tone * np.array([0.50, 0.58, 0.68]), step(-0.24, -0.20, d) * step(0.55, 0.75, -sun))
        if what in ("carved", "wheel"):
            a = math.atan2(*(np.roll(p, -1, 0) - p)[np.argmax(np.hypot(*(np.roll(p, -1, 0) - p).T))][::-1]) if what == "carved" else 0.0
            U, V = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
            cut, by = carving(what, U, V, 1.5), 0.030
            lit = carving(what, U + by * (SUN[0] * math.cos(a) + SUN[1] * math.sin(a)), V + by * (-SUN[0] * math.sin(a) + SUN[1] * math.cos(a)), 1.5)
            t = mix(t, np.minimum(1, t * 1.25), step(0.035, 0.015, lit) * 0.8)
            t = mix(t, tone * np.array([0.52, 0.60, 0.64]), step(0.038, 0.016, cut) * 0.85)
        elif luck < 0.20:  # a crack, light along one side
            a = r.uniform(0, math.pi)
            U, V = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
            line = V + 0.07 * np.abs((U * 2.2 + k[3]) % 1 - 0.5) * 2 + 0.03 * np.sin(U * 9) - 0.03
            runs = step(-0.25, -0.05, U + 0.2 * math.sin(k[4]))
            t = mix(t, np.minimum(1, t * 1.20), step(0.022, 0.008, np.abs(line - 0.030)) * runs)
            t = mix(t, tone * np.array([0.45, 0.53, 0.56]), step(0.024, 0.008, np.abs(line)) * runs * 0.9)
        elif luck < 0.34:  # moss over one side
            a = r.uniform(0, 6.28)
            t = mix(t, MOSS * 1.05, step(0.05, 0.16, u * math.cos(a) + v * math.sin(a) + 0.05 * np.sin(u * 17 + k[3]) * np.cos(v * 15) - 0.10) * 0.8)
        sub = img[ys, xs]
        sub += (t - sub) * on[..., None]
        hard[ys, xs] = np.maximum(hard[ys, xs], on)


@functools.lru_cache(None)
def sheaves(ppm):
    """Tufts of grass seen from above and the south, in three sizes and sixteen hands: [how much, how light, its shade]."""
    out = []
    for size in (0.34, 0.46, 0.62):
        for hand in range(16):
            r = np.random.default_rng(hand + int(size * 1000))
            n = int(size * ppm * 1.25) + 2
            y, x = np.mgrid[-n:n + 1, -n:n + 1] / ppm / size
            a_, t_ = np.zeros_like(x), np.zeros_like(x)
            many = int(r.integers(6, 10))
            for i in r.permutation(many):
                a = -math.pi / 2 + (i - (many - 1) / 2) * 2.7 / many + r.normal(0, 0.12)
                l, bend = r.uniform(0.65, 1.0) * (1 - 0.25 * abs(i / (many - 1) - 0.5)), (i / (many - 1) - 0.5) * 0.7
                u, v = x * math.cos(a) + (y - 0.35) * math.sin(a), -x * math.sin(a) + (y - 0.35) * math.cos(a)
                q = np.clip(u / l, 0, 1)
                v = v - bend * q * q * 0.55
                wide = 0.105 * np.sin(np.clip(q * 0.80 + 0.20, 0, 1) * math.pi) ** 0.8 * (1.15 - 0.5 * q)
                on = step(wide + 0.022, wide - 0.022, np.abs(v)) * (u > 0) * (u < l)
                lit = np.clip(0.10 + 0.75 * q + 0.30 * step(0.01, -0.03, v) - 0.12 + r.normal(0, 0.06), 0, 1)
                t_ = t_ * (1 - on) + lit * on
                a_ = np.maximum(a_, on)
            s = step(0.85, 0.15, np.hypot((x - 0.18) * 0.95, (y - 0.22) * 1.5)) * 0.50
            out.append((a_, t_, s))
    return out


def grow(c, img, hard, f):
    """Tufts hang over every edge of stone and road; in the open they stand in groups, with calm grass between."""
    kit = sheaves(c.ppm)
    around = nd.zoom(nd.gaussian_filter(hard[::4, ::4], 0.42 * c.ppm / 4), 4, order=1)[:c.h, :c.w]
    around = np.pad(around, ((0, c.h - around.shape[0]), (0, c.w - around.shape[1])), mode="edge")
    groups = c.noise(3.2, 61, 2)
    todo = []
    for bx, by in c.patches(1.0):
        r = np.random.default_rng((bx + 1000, by + 1000, 9))
        for x, y, a, b, e, g in r.random((150, 6)).tolist():
            todo.append(((by + y) * 4, (bx + x) * 4, a, b, e, g))
    built = hard.copy()
    petals = [col("#cfcbb8"), col("#a9a3cf"), col("#cdb878")]
    import ground as G
    for y, x, luck, which, size, own in sorted(todo):
        i, j = int((y - c.y0) * c.ppm), int((x - c.x0) * c.ppm)
        if not (0 <= i < c.h and 0 <= j < c.w):
            continue
        w, s = f["way"][i, j], around[i, j]
        if f["near"][i, j] < 0.9 or f["rock"][i, j] > 0.3 or built[i, j] > 0.5 and s > 0.72:
            continue
        edge = s > 0.06 or abs(w) < 0.55
        if f["on_way"][i, j] > 0.5 or built[i, j] > 0.5:
            p = 0.55 * step(0.75, 0.35, s) * (s > 0.06) + 0.45 * step(-0.55, -0.05, w) * (built[i, j] < 0.5)
        else:
            p = 0.95 if edge else 0.10 + 0.80 * step(0.44, 0.60, groups[i, j])
        if f["trod"][i, j] > 0.4:
            p *= 0.08
        if luck > p:
            continue
        here = f["grass"][i, j] * (0.93 + 0.14 * own)
        n = min(2, int(size * (3 if edge else 2.5)))
        on, lit, under = kit[n * 16 + int(which * 16)]
        k = on.shape[0] // 2
        y0, y1, x0, x1 = max(0, i - k), min(c.h, i + k + 1), max(0, j - k), min(c.w, j + k + 1)
        cut = (slice(y0 - i + k, y1 - i + k), slice(x0 - j + k, x1 - j + k))
        sub, much = img[y0:y1, x0:x1], 1.0 if edge else 0.72
        sub *= 1 - (under[cut] * (0.75 if edge else 0.45))[..., None] * np.array([0.72, 0.58, 0.48])
        t = mix(np.broadcast_to(here * (1 - 0.34 * much) * np.array([0.88, 0.98, 1.08]), sub.shape), np.minimum(1, here * (1 + 0.40 * much) * np.array([1.05, 1.02, 0.86])), lit[cut])
        sub += (t - sub) * on[cut][..., None]
        if edge and own < 0.030 and groups[i, j] > 0.45 or own < 0.012 and groups[i, j] > 0.60:
            r = np.random.default_rng((i % 48 + 7, int(x * 50) + 9000, int(y * 50) + 9000))
            for _ in range(r.integers(4, 9)):
                c.r = r
                G.flower(c, img, x + r.normal(0, 0.45), y + r.normal(0, 0.30), r.uniform(0.07, 0.115), petals[int((x + y) // 9) % 3])


def lights(c, P, n2):
    """Pools of warm light on the places that matter, 0 to 1."""
    out = np.zeros_like(c.x)
    for x, y, q, k in P.get("lights", []):
        out = np.maximum(out, k * step(q, q * 0.25, np.hypot(c.x - x, (c.y - y) * 1.25) + (n2 - 0.5) * q * 0.55))
    return out
