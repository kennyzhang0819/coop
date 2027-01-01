"""What is drawn on the ground of the moor, thing by thing: stones of roads, round floors and steps, grass in tufts, flowers.
ground.py calls it between the brush and the light. What lies where: `floors`, `steps`, `paving`, `lights` and `roads` of the plan.
All of it is made once for the whole land from the plan's own seed, so that pictures fit together. Look: docs/painted.md, Drawn ground."""
import functools
import math

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import Voronoi

SUN = np.array([-0.81, 0.58])  # towards it, on the ground


def col(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


STONE = [col(h) for h in ("#7f8a86", "#8b9089", "#74827f", "#8f8c7d", "#7a8878")]
PALE, DARK = col("#a19d8a"), col("#66756f")
STRAW = col("#a49660")
MOSS, BED = col("#50683f"), col("#45473a")


MIDDLES = ("wheel", "star", "spiral", "blank")  # of round floors
EMBLEM = "leaves"  # what the builders of the land cut into their floors: "gear" in the foundry, "sun" on the mesa
WEEDS = 1.0  # how much grows at edges
SWELL = 1.0  # how much a meadow rises and falls
MASS = None  # and in the open, if not as much
IRON = [col(h) for h in ("#8d8f8c", "#82898a", "#969389", "#7c8988")]
COPPER = [col(h) for h in ("#8f6c56", "#866552", "#987560")]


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
    for x0, y0, x1, y1, *_ in P.get("nooks", []) + P.get("level", []):
        walk[max(0, int(y0)):max(0, int(y1)), max(0, int(x0)):max(0, int(x1))] = True
    free = nd.distance_transform_edt(walk)

    hot = np.array([np.array(a) + (np.array(b) - a) * t for q in P.get("molten", []) for a, b in zip(q["line"], q["line"][1:]) for t in np.linspace(0, 1, 40)]).reshape(-1, 2)

    def put(p, tone, what=""):
        x, y = p.mean(0)
        if len(hot) and ((hot > p.min(0) - 0.55) & (hot < p.max(0) + 0.55)).all(1).any():
            return  # nothing is laid over a runnel
        if 0 <= x < walk.shape[1] and 0 <= y < walk.shape[0] and free[int(y), int(x)] > 0.9:
            out.append((p, tone * r.uniform(0.90, 1.10) * np.array([1 + r.normal(0, 0.02), 1, 1 - r.normal(0, 0.02)]), what, len(out)))

    def some():
        return STONE[r.integers(0, len(STONE))]

    for x, y, size, gone in floors:  # rings round a middle, a border with a pattern, and where it breaks off
        q, n_ring = 1.5, 0
        middle(put, x, y, floors.index([x, y, size, gone]) == 0)
        while q < size:
            left = size - q
            border = n_ring % 4 == 1
            wide = 0.42 if border else (1.55, 0.80, 1.15, 0.60)[n_ring % 5 % 4] * r.uniform(0.92, 1.08)
            n = max(6, round(2 * math.pi * (q + wide / 2) / (0.62 if border else min(1.9, wide * r.uniform(1.15, 1.6)))))
            n += n % 2 if border else 0
            turn = r.uniform(0, 6.28)
            cuts = turn + (np.arange(n + 1) + np.append(r.uniform(-0.34, 0.34, n), 0) * (not border)) / n * 2 * math.pi
            cuts[n] = cuts[0] + 2 * math.pi
            for i in range(n):
                a = (cuts[i] + cuts[i + 1]) / 2
                u, v = x + math.cos(a) * (q + wide / 2), y + math.sin(a) * (q + wide / 2)
                if in_floor([], u, v, 0.35):
                    continue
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
            if not in_floor([], u, v, 0.35) and off_road(np.array([u]), np.array([v]), roads)[0] > -0.2 and soft(u, v, 3.0, 92)[0] > gone * 0.95:
                put(sector(x, y, size + 0.05, size + 0.48, a - math.pi / n, a + math.pi / n), PALE)
    for x0, y0, x1, y1, every, bulge, down in P.get("steps", []):  # broad steps, bowed; `down`: which way they go down
        long, wide = (x1 - x0, y1 - y0) if down in "ew" else (y1 - y0, x1 - x0)
        to = {"e": lambda a, b: (x0 + a, y0 + b), "w": lambda a, b: (x1 - a, y0 + b), "s": lambda a, b: (x0 + b, y0 + a), "n": lambda a, b: (x0 + b, y1 - a)}[down]
        a = 0.0
        while a < long:
            bow = lambda b: a + bulge * (1 - ((b - wide / 2) / wide * 2) ** 2)
            b = r.uniform(0, 0.4)
            while b < wide - 0.4:
                l = min(r.choice((0.7, 1.1, 1.6, 2.5)) * r.uniform(0.9, 1.1), wide - b)
                if soft(*to(a, b), 3.0, 93)[0] > 0.20:
                    put(np.array([to(bow(b) - every, b), to(bow(b), b), to(bow(b + l), b + l), to(bow(b + l) - every, b + l)]), PALE * 0.97, "step")
                b += l
            a += every
    for foot, up, long, wide, every, bulge in P.get("stairs", []):  # as `steps`, however a ramp slants: foot, the way up
        foot, up = np.array(foot), np.array(up)
        side, a = np.array([up[1], -up[0]]), 0.0
        to = lambda a, b: foot + up * (long - a) + side * (b - wide / 2)
        while a < long:
            bow = lambda b: a + bulge * (1 - ((b - wide / 2) / wide * 2) ** 2)
            b = r.uniform(0, 0.4)
            while b < wide - 0.4:
                l = min(r.choice((0.7, 1.1, 1.6, 2.5)) * r.uniform(0.9, 1.1), wide - b)
                if soft(*to(a, b), 3.0, 93)[0] > 0.20:
                    put(np.array([to(bow(b) - every, b), to(bow(b), b), to(bow(b + l), b + l), to(bow(b + l) - every, b + l)]), PALE * 0.97, "step")
                b += l
            a += every
    for box in P.get("iron", []):
        iron(put, r, box, free, floors, roads, P)
    for q in P.get("boards", []):  # across the way, however it slants: foot, the way up, how long, how wide, how deep a board
        boards(put, r, *q)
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
    if P.get("setts"):
        setts(put, r, roads, floors, P)
    x, y, good, d = darts(r, P, roads) if not P.get("setts") else ([], [], [], [])  # flags of the roads, great ones beside small
    if len(x) > 4:
        vor = Voronoi(np.stack([x, y], 1))
        lost = soft(x, y, 2.9, 95) * 0.78 + r.random(len(x)) * 0.22
        for i in np.flatnonzero((d < -0.32) & (lost > 1.02 - good)):
            c = vor.regions[vor.point_region[i]]
            if -1 in c or not c or in_floor(floors, x[i], y[i], 0.75) or any(a - 1 < x[i] < e and b < y[i] < g for a, b, e, g, *_ in P.get("steps", [])):
                continue
            p = vor.vertices[c]
            if np.ptp(p, 0).max() < 3.0:
                put(p, some(), "carved" if r.random() < 0.02 else "")
    n = 2600  # sunk in the grass beside what was built, one here, three there
    n = round(n * walk.size / 28160)  # as many a cell on a larger map
    x, y = r.uniform(0, walk.shape[1], n * 8), r.uniform(0, walk.shape[0], n * 8)
    d = off_road(x, y, roads)
    for a, b, q, _ in floors:
        d = np.minimum(d, np.hypot(x - a, y - b) - q)
    good, lump = paved(P, x, y), soft(x, y, 3.0, 97)
    laid = []
    for i in np.flatnonzero((good > 0.05) & (d > 0.9) & (d < 7.0) & (lump > 0.62) & (r.random(n * 8) < 0.55)):
        q = float(r.choice((0.26, 0.38, 0.58), p=(0.5, 0.35, 0.15)))
        if in_floor([], x[i], y[i], 0.9) or EMBLEM == "gear" and G.CELLS[int(y[i]), int(x[i])] != 1 or any((x[i] - a) ** 2 + (y[i] - b) ** 2 < (q + e + 0.25) ** 2 for a, b, e in laid):
            continue
        laid.append((x[i], y[i], q))
        m = int(r.integers(5, 7))
        a = r.uniform(0, 6.28) + (np.arange(m) + r.uniform(-0.2, 0.2, m)) / m * 2 * math.pi
        put(np.stack([x[i] + np.cos(a) * q, y[i] + np.sin(a) * q * 0.9], 1), some() * 0.94, "sunk")
    for q in P.get("trails", []):  # stepping stones along a footpath, some lost
        p = round_corners(q["line"])
        run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        for t in np.arange(0.6, run[-1] - 0.3, 1.12):
            u, v = np.interp(t, run, p[:, 0]) + r.normal(0, 0.10), np.interp(t, run, p[:, 1]) + r.normal(0, 0.10)
            if r.random() < q.get("lost", 0.25) or in_floor(floors, u, v, 0.7) or off_road(np.array([u]), np.array([v]), roads)[0] < 0.3:
                continue
            m, size = int(r.integers(5, 8)), r.uniform(0.36, 0.52)
            a = r.uniform(0, 6.28) + (np.arange(m) + r.uniform(-0.2, 0.2, m)) / m * 2 * math.pi
            put(np.stack([u + np.cos(a) * size, v + np.sin(a) * size * 0.86], 1), some(), "trail")
    for x, y, half, turn, gone in P.get("squares", []):
        square(put, r, x, y, half, math.radians(turn), gone)
    for x, y, turn, size in P.get("plates", []):  # lying apart, with a carving
        a = math.radians(turn)
        c, e = np.array([math.cos(a), math.sin(a)]) * size, np.array([-math.sin(a), math.cos(a)]) * size * 0.72
        q = np.array([x, y])
        put(np.array([q - c - e, q + c - e, q + c + e, q - c + e]), PALE * 0.97, "plate")
    return out


def iron(put, r, box, free, floors, roads, P):
    """Plates riveted down in fields, each field cut its own way, from one great sheet to twelve small; here and there one is gone."""
    x0, y0, x1, y1, how, tier = box
    import ground as G
    wide, high = 7.2, 5.4
    for j in range(math.floor(y0 / high), math.ceil(y1 / high)):
        for i in range(math.floor(x0 / wide) - 1, math.ceil(x1 / wide) + 1):
            left, top = (i + 0.37 * (j % 3)) * wide, j * high
            nx, ny = ((1, 1), (2, 1), (1, 2), (2, 2), (3, 2), (2, 1), (4, 3), (3, 1))[r.integers(0, 8)]
            tread = r.random() < 0.16
            green = IRON[r.integers(0, 4)]
            for v in range(ny):
                for u in range(nx):
                    a, b, c, d = left + u * wide / nx, top + v * high / ny, left + (u + 1) * wide / nx, top + (v + 1) * high / ny
                    x, y = (a + c) / 2, (b + d) / 2
                    ins = [(a + 0.5, b + 0.5), (c - 0.5, b + 0.5), (a + 0.5, d - 0.5), (c - 0.5, d - 0.5), (x, y)]
                    here = [int(G.CELLS[min(159, max(0, int(q))), min(175, max(0, int(p)))]) for p, q in ins]
                    if not (x0 <= x < x1 and y0 <= y < y1) or here.count(tier) < 2 or 3 in here or any(in_floor(floors, p, q, 0.2) for p, q in ins):
                        continue
                    if soft(x, y, 9.0, 101)[0] * 0.75 + soft(x, y, 2.6, 102)[0] * 0.25 > how or r.random() < 0.025:
                        continue
                    if P.get("setts") and off_road(np.array([x]), np.array([y]), roads)[0] < 0.2 and paved(P, x, y) > 0.3:
                        continue
                    put(np.array([(a, b), (c, b), (c, d), (a, d)]), green, "tread" if tread else "iron")


def boards(put, r, foot, up, long, wide, deep, tone=None):
    side = np.array([up[1], -up[0]])
    up, foot = np.array(up), np.array(foot)
    n = max(1, round(long / deep))
    for i in range(n):
        q = -wide / 2
        while q < wide / 2 - 0.1:
            l = min(float(r.choice((2.2, 3.4, 5.0))) * r.uniform(0.9, 1.1), wide / 2 - q)
            l = wide / 2 - q if wide / 2 - q - l < 0.9 else l
            a, b = foot + up * (i * long / n), foot + up * ((i + 1) * long / n)
            put(np.array([a + side * q, a + side * (q + l), b + side * (q + l), b + side * q]), COPPER[r.integers(0, 3)] * (1.0 if r.random() > 0.08 else 0.8), "board")
            q += l


def setts(put, r, roads, floors, P):
    """Bricks laid across the way, in rows."""
    laid = {}
    for n, way in enumerate(roads):
        p = round_corners(way["line"])
        p = p[np.append(True, np.hypot(*np.diff(p, axis=0).T) > 1e-6)]
        d = np.diff(p, axis=0)
        l = np.hypot(*d.T)
        far = np.concatenate([[0], np.cumsum(l)])
        k = 0
        s = 0.35
        while s < far[-1]:
            i = min(len(l) - 1, np.searchsorted(far, s) - 1)
            t = d[i] / l[i]
            m, at = np.array([-t[1], t[0]]), p[i] + d[i] * (s - far[i]) / l[i]
            q = -way["wide"] + 0.05 - (0.55 if k % 2 else 0.0)
            while q < way["wide"] - 0.3:
                w = r.uniform(0.95, 1.25)
                a, b = max(q, -way["wide"] + 0.05), min(q + w, way["wide"] - 0.05)
                c = at + m * (a + b) / 2
                q += w
                g = paved(P, c[0], c[1])
                key = (round(c[0] / 0.7), round(c[1] / 0.45))
                if b - a < 0.3 or soft(c[0], c[1], 2.9, 95)[0] * 0.8 + r.random() * 0.2 < 1.02 - g or in_floor(floors, *c, 0.35) or any(laid.get((key[0] + e, key[1] + f), n) != n for e in (-1, 0, 1) for f in (-1, 0, 1)):
                    continue
                laid[key] = n
                u = t * 0.285
                put(np.array([at + m * a - u, at + m * b - u, at + m * b + u, at + m * a + u]), STONE[r.integers(0, len(STONE))] * 0.96, "sett")
            s += 0.58
            k += 1


def darts(r, P, roads):
    """Middles of stones on the roads: thrown until none fits, each with the room it wants."""
    n = 60000
    x, y = r.uniform(-4, 180, n), r.uniform(-4, 166, n)
    good = paved(P, x, y)
    on = np.flatnonzero(good > 0.02)
    extra = 9 * len(on)  # more where it counts
    x, y = np.append(x[on], np.repeat(x[on], 9) + r.uniform(-1.5, 1.5, extra)), np.append(y[on], np.repeat(y[on], 9) + r.uniform(-1.5, 1.5, extra))
    d = off_road(x, y, roads)
    on = d < 1.6
    x, y, d = x[on], y[on], d[on]
    want = np.sort(r.choice((0.66, 0.44, 0.27), len(x), p=(0.05, 0.35, 0.60)))[::-1]  # great ones first
    grid, keep = {}, []
    for i in range(len(x)):
        a, b, free = int(x[i]), int(y[i]), True
        for u in range(a - 2, a + 3):
            for v in range(b - 2, b + 3):
                for j in grid.get((u, v), ()):
                    if (x[i] - x[j]) ** 2 + (y[i] - y[j]) ** 2 < (want[i] + want[j]) ** 2:
                        free = False
                        break
                if not free:
                    break
            if not free:
                break
        if free:
            grid.setdefault((a, b), []).append(i)
            keep.append(i)
    x, y, d = x[keep], y[keep], d[keep]
    return x, y, paved(P, x, y), d


def middle(put, x, y, own=False):
    """The middle of a floor: mostly the land's own sign, or an older one, or worn blank, or broken, one half gone."""
    k = np.random.default_rng((int(x * 10), int(y * 10), 5))
    what = "wheel" if own else k.choice(("wheel", "star", "spiral", "blank", "broken"), p=(0.34, 0.20, 0.16, 0.12, 0.18))
    a = np.arange(16) * math.pi / 8
    if what != "broken":
        put(np.array([(x + math.cos(q) * 1.5, y + math.sin(q) * 1.5) for q in a]), PALE, str(what))
        return
    a0 = k.uniform(0, 2 * math.pi)
    for b0, b1, out_ in ((0.0, 1.15, 0.0), (1.2, 2.5, 0.04), (2.6, 3.5, 0.16)):  # three pieces, each slid a little; grass has the rest
        b = a0 + np.linspace(b0, b1, 5)
        u, v = x + math.cos(a0 + (b0 + b1) / 2) * out_, y + math.sin(a0 + (b0 + b1) / 2) * out_
        put(np.array([(u + math.cos(q) * 1.5, v + math.sin(q) * 1.5) for q in b] + [(u + math.cos(q) * 0.16, v + math.sin(q) * 0.16) for q in (b[-1], b[0])]), PALE * 0.96)


def square(put, r, x, y, half, turn, gone):
    """An open square: a border of long stones, a band in two colours, slabs of all sizes, and the wheel in the middle."""
    t, s = np.array([math.cos(turn), math.sin(turn)]), np.array([-math.sin(turn), math.cos(turn)])

    def rect(a0, b0, a1, b1, tone, what="", hold=0.0):
        u, v = x + t[0] * (a0 + a1) / 2 + s[0] * (b0 + b1) / 2, y + t[1] * (a0 + a1) / 2 + s[1] * (b0 + b1) / 2
        out_ = max(abs(a0 + a1), abs(b0 + b1)) / 2 / half
        if soft(u, v, 2.8, 96)[0] * 0.8 + r.random() * 0.2 < gone * step(0.45, 1.0, out_) - hold:
            return
        p = np.array([(a0, b0), (a1, b0), (a1, b1), (a0, b1)])
        mid = p.mean(0)
        n = mid / max(1e-6, np.hypot(*mid))
        if (p @ n).min() < 2.10 and np.hypot(*np.clip(0, p.min(0), p.max(0))) < 2.10:  # it gives way to the ring in the middle
            side = p @ n - 2.10
            if side.max() < 0.35:
                return
            q = []
            for i in range(4):
                j = (i + 1) % 4
                q += [p[i]] if side[i] >= 0 else []
                if side[i] * side[j] < 0:
                    q.append(p[i] + (p[j] - p[i]) * side[i] / (side[i] - side[j]))
            p = np.array(q)
        put(np.stack([x + t[0] * p[:, 0] + s[0] * p[:, 1], y + t[1] * p[:, 0] + s[1] * p[:, 1]], 1), tone, what)
    for k in range(4):  # both borders, side by side round the square
        q = -half
        while q < half - 0.46:
            l = min(r.uniform(1.1, 1.9), half - 0.45 - q)
            l = l if half - 0.45 - q - l > 0.4 else half - 0.45 - q
            box = [(q, -half, q + l, -half + 0.45), (half - 0.45, q, half, q + l), (-q - l, half - 0.45, -q, half), (-half, -q - l, -half + 0.45, -q)][k]
            rect(*box, PALE * 0.98)
            q += l
        m, e = half - 0.45, 0.50
        n = max(3, round((2 * m - e) / 0.62))
        for i in range(n):
            a, b = -m + (2 * m - e) * i / n, -m + (2 * m - e) * (i + 1) / n
            box = [(a, -m, b, -m + e), (m - e, a, m, b), (-b, m - e, -a, m), (-m, -b, -m + e, -a)][k]
            rect(*box, DARK * 0.92 if i % 2 else PALE * 1.04, "" if i % 2 else "carved")
    m, b = half - 0.95, -(half - 0.95)
    rows = []
    while b < m - 0.01:
        h = float(r.choice((0.62, 1.0, 1.45)))
        h = m - b if m - b - h < 0.45 else h
        rows.append((b, h))
        b += h
    for b, h in rows:
        a = -m
        while a < m - 0.01:
            l = h * r.uniform(0.9, 1.9)
            l = m - a if m - a - l < 0.5 else l
            rect(a, b, a + l, b + h, STONE[r.integers(0, len(STONE))], "", 0.1)
            a += l
    n = 14
    for i in range(n):
        put(sector(x, y, 1.5, 2.05, turn + i / n * 2 * math.pi, turn + (i + 1) / n * 2 * math.pi), DARK if i % 2 else PALE, "over")
    middle(put, x, y)


def in_floor(floors, x, y, more):
    import ground as G
    for (a, b), up, long, wide, *_ in G.PLAN.get("boards", []) + G.PLAN.get("stairs", []):
        t, s = (x - a) * up[0] + (y - b) * up[1], (x - a) * up[1] - (y - b) * up[0]
        if -more < t < long + more and abs(s) < wide / 2 + more:
            return True
    for a, b, half, turn, _ in G.PLAN.get("squares", []):
        t = math.radians(turn)
        if max(abs((x - a) * math.cos(t) + (y - b) * math.sin(t)), abs(-(x - a) * math.sin(t) + (y - b) * math.cos(t))) < half + more:
            return True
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
    if what in ("star", "spiral", "blank"):
        q, a = np.hypot(u, v) / size, np.arctan2(v, u)
        ring = np.abs(q - 0.86)
        if what == "star":  # eight points, every other one shorter, each with a ridge
            k = a / (2 * math.pi / 8)
            f, far = np.abs(k - np.round(k)) * 2, np.where(np.round(k) % 2 == 0, 0.76, 0.54)
            edge = 0.24 + (far - 0.24) * (1 - f) ** 1.6
            return np.minimum(np.minimum(np.abs(q - edge) * 0.8, ring), np.where((q > 0.10) & (q < far * 0.94), np.abs(k - np.round(k)) * 2 * math.pi / 8 * q + 0.008, 9)) * size
        if what == "spiral":  # one line that winds outward three times
            turn = (a / (2 * math.pi)) % 1
            return np.minimum(np.where((q > 0.08) & (q < 0.80), np.abs((q / 0.235 - turn + 0.5) % 1 - 0.5) * 0.235, 9), ring) * size
        return np.where(np.sin(a * 2 + 1.0) > -0.35, ring, 9) * size  # worn: only part of its rim is left
    if what in ("wheel", "plate") and EMBLEM == "gear":  # a toothed wheel, six spokes, a hub
        q, a = np.hypot(u, v) / size, np.arctan2(v, u)
        tooth = 0.80 + 0.055 * np.tanh(6 * np.sin(a * 12))
        k = (a / (2 * math.pi / 6)) % 1 - 0.5
        spoke = np.where((q > 0.24) & (q < 0.58), np.abs(np.abs(k) * 2 * math.pi / 6 * q - 0.06), 9)
        return np.minimum(np.minimum(np.abs(q - 0.24), np.abs(q - 0.58)), np.minimum(np.abs(q - tooth), spoke)) * size
    if what in ("wheel", "plate") and EMBLEM == "sun":  # a disc with sixteen rays, long and short
        q, a = np.hypot(u, v) / size, np.arctan2(v, u) / (2 * math.pi / 16)
        k, far = a % 1 - 0.5, np.where(np.floor(a) % 2 == 0, 0.78, 0.60)
        ray = np.where((q > 0.40) & (q < far), np.abs(np.abs(k) * 2 * math.pi / 16 * q - 0.070 * (far - q) / (far - 0.40)), 9)
        return np.minimum(np.minimum(np.abs(q - 0.17), np.abs(q - 0.31)), np.minimum(np.abs(q - 0.87), ray)) * size
    if what in ("wheel", "plate"):
        q, a = np.hypot(u, v) / size, np.arctan2(v, u)
        k = (a / (2 * math.pi / 8)) % 1 - 0.5
        leaf = np.abs(np.abs(k) * 2 * math.pi / 8 * q - 0.16 * np.sin(np.clip((q - 0.26) / 0.48, 0, 1) * math.pi))
        leaf = np.where((q > 0.26) & (q < 0.74), leaf, 9)
        return np.minimum(np.minimum(np.abs(q - 0.20), np.abs(q - 0.84)), leaf) * size
    w = 0.10 * np.cos(np.clip(u / 0.24, -1, 1) * math.pi / 2)
    return np.minimum(np.where(np.abs(u) < 0.24, np.abs(np.abs(v) - w), 9), np.where(np.abs(u) < 0.15, np.abs(v), 9))


def outline(p, what, seed, x, y):
    """Of a stone at places: these places as its edge wobbles, how far out of it they are, which way out is, its dice, its waves."""
    r = np.random.default_rng(seed + 5000)
    k = r.random(6) * 6.28
    x = x + 0.016 * np.sin(y * 8 + k[0]) + 0.009 * np.sin(y * 21 + k[1])
    y = y + 0.016 * np.sin(x * 8 + k[2]) + 0.009 * np.sin(x * 21 + k[3])
    n, h = planes(p)
    if what not in ("step", *MIDDLES, "plate", "over", "iron", "tread", "board", "sett") and r.random() < 0.30:  # a corner is off
        i = r.integers(0, len(p))
        mid = p.mean(0)
        o = (p[i] - mid) / np.hypot(*(p[i] - mid))
        n, h = np.vstack([n, o]), np.append(h, (o * p[i]).sum() - r.uniform(0.10, 0.24))
    e = x[..., None] * n[:, 0] + y[..., None] * n[:, 1] - h
    top = e.max(-1, keepdims=True)
    w = np.exp((e - top) * 22)
    d = top[..., 0] + np.log(w.sum(-1)) / 22 + r.choice((0.012, 0.028, 0.036, 0.048))
    w = w @ n / w.sum(-1, keepdims=True)
    return x, y, d, (w[..., 0], w[..., 1]), r, k


def mood(seed, what):
    """How a stone lies: how deep it has sunk, 0 to 1, and how far and which way it leans."""
    r = np.random.default_rng(seed + 7000)
    luck, a = r.random(), r.uniform(0, 2 * math.pi)
    if what in (*MIDDLES, "over", "plate", "board", "step"):
        return 0.0, 0.0, 0.0
    return (r.uniform(0.6, 1.0), 0.0, a) if luck < 0.14 else (0.0, r.uniform(0.12, 0.24), a) if luck < 0.34 else (0.0, 0.0, a)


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
        x, y, d, (nx, ny), r, k = outline(p, what, seed, c.x[ys, xs], c.y[ys, xs])
        made.append((x, y, d, nx * SUN[0] + ny * SUN[1], r))
        under = step(0.15, 0.0, d) * 0.80  # the gap: brown, with moss in it
        sub = img[ys, xs]
        sub += (mix(np.broadcast_to(BED, sub.shape), MOSS * 0.80, step(0.35, 0.7, np.sin(x * 3.1 + k[0]) * np.sin(y * 2.7 + k[1]) * 0.5 + 0.5)) - sub) * under[..., None]
    for ((p, tone, what, seed), ys, xs), (x, y, d, sun, r) in zip(here, made):
        k = r.random(6) * 6.28
        mid = p.mean(0)
        u, v = x - mid[0], y - mid[1]
        on = step(0.018, -0.018, d)
        t = np.broadcast_to(tone, d.shape + (3,)).copy()
        wash = np.sin(u * 2.3 + k[0] + np.sin(v * 3 + k[1])) * np.sin(v * 2.7 + k[2])
        t *= (1 + 0.055 * step(-0.25, 0.1, wash) - 0.055 * step(0.1, 0.5, wash) + 0.06 * (u * SUN[0] + v * SUN[1]))[..., None]
        sunk, tilt, to = mood(seed, what)
        if tilt:
            t *= (1 + tilt * (u * math.cos(to) + v * math.sin(to)) / max(0.2, np.hypot(*(p - mid).T).max()))[..., None]
        if sunk:  # what stands round it throws its shade in, on the side of the sun
            t = t * np.array([0.84, 0.87, 0.92])
            sun = -sun * 0.8
        rim = step(-0.17, -0.06, d)
        t = mix(t, t * np.array([0.66, 0.74, 0.82]), rim * step(0.15, 0.85, -sun))
        t = mix(t, np.minimum(1, t * np.array([1.24, 1.20, 1.06])), rim * step(0.15, 0.80, sun))
        t = mix(t, np.minimum(1, t * np.array([1.30, 1.26, 1.10])), step(-0.075, -0.045, d) * step(0.35, 0.8, sun) * 0.8)
        luck = r.random()
        if what in ("iron", "tread", "board"):
            t = metal(t, tone, what, x, y, u, v, d, p, k, luck)
            luck = 1.0
        if what == "step":  # its riser on the side away from the sun
            t = mix(t, tone * np.array([0.50, 0.58, 0.68]), step(-0.24, -0.20, d) * step(0.55, 0.75, -sun))
        if what in ("carved", *MIDDLES, "plate"):
            a = math.atan2(*(np.roll(p, -1, 0) - p)[np.argmax(np.hypot(*(np.roll(p, -1, 0) - p).T))][::-1]) if what == "carved" else 0.0
            U, V = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
            cut, by = carving(what, U, V, 1.5 if what in MIDDLES else np.ptp(p, 0).min() * 0.42), 0.030
            lit = carving(what, U + by * (SUN[0] * math.cos(a) + SUN[1] * math.sin(a)), V + by * (-SUN[0] * math.sin(a) + SUN[1] * math.cos(a)), 1.5 if what in MIDDLES else np.ptp(p, 0).min() * 0.42)
            t = mix(t, np.minimum(1, t * 1.25), step(0.035, 0.015, lit) * 0.8)
            t = mix(t, tone * np.array([0.52, 0.60, 0.64]), step(0.038, 0.016, cut) * 0.85)
        elif luck < 0.20:  # a crack, light along one side
            a = r.uniform(0, math.pi)
            U, V = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
            line = V + 0.07 * np.abs((U * 2.2 + k[3]) % 1 - 0.5) * 2 + 0.03 * np.sin(U * 9) - 0.03
            runs = step(-0.25, -0.05, U + 0.2 * math.sin(k[4]))
            t = mix(t, np.minimum(1, t * 1.20), step(0.022, 0.008, np.abs(line - 0.030)) * runs)
            t = mix(t, tone * np.array([0.45, 0.53, 0.56]), step(0.024, 0.008, np.abs(line)) * runs * 0.9)
        elif EMBLEM != "sun" and (luck < 0.34 or what == "sunk" and luck < 0.75):  # moss over one side
            a = r.uniform(0, 6.28)
            t = mix(t, MOSS * 1.05, step(0.05, 0.16, u * math.cos(a) + v * math.sin(a) + 0.05 * np.sin(u * 17 + k[3]) * np.cos(v * 15) - 0.10) * 0.8)
        sub = img[ys, xs]
        if what in ("over", *MIDDLES):  # lies over others: its gap once more
            sub += (BED * 0.9 - sub) * (step(0.06, 0.02, d) * 0.85)[..., None]
        sub += (t - sub) * on[..., None]
        hard[ys, xs] = np.maximum(hard[ys, xs], on)


# blades, spread, length, lean, width, bend; what sort: a sheaf, long ones blown over, broad leaves, dry straw with ears, a low rosette, a mat
FORMS = ((8, 2.5, 0.95, 0.0, 0.095, 0.8), (6, 0.9, 1.35, 0.75, 0.070, 2.6), (7, 2.6, 0.70, 0.0, 0.200, 0.2), (7, 1.0, 1.30, -0.15, 0.042, 1.0), (11, 5.6, 0.72, 0.0, 0.110, 0.3), (15, 3.0, 0.52, 0.2, 0.060, 1.2))
DRY = 3  # which of them is straw
SIZES = (0.24, 0.36, 0.54, 0.80)


def metal(t, tone, what, x, y, u, v, d, p, k, luck):
    """Rivets along its rim, scratches, a worn tread, rust that ran from a seam."""
    a = math.atan2(*(p[1] - p[0])[::-1])
    U, V = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
    q = (p - p.mean(0)) @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    w, h = np.ptp(q[:, 0]) / 2, np.ptp(q[:, 1]) / 2
    if what == "board":
        grain = np.sin(V * 23 + 0.8 * np.sin(U * 1.7 + k[0])) * np.sin(U * 0.9 + k[1])
        t = t * (1 - 0.07 * step(0.55, 0.8, grain))[..., None]
        near = np.hypot(np.abs(np.abs(U) - (w - 0.22)), np.abs(np.abs(V) - h * 0.45))
    else:
        every = 2 * w / max(1, round(2 * w / 1.25)), 2 * h / max(1, round(2 * h / 1.25))
        along = np.hypot((np.abs(U) - (w - 0.20)), ((V + h) / every[1] % 1 - 0.5) * every[1])
        across = np.hypot((np.abs(V) - (h - 0.20)), ((U + w) / every[0] % 1 - 0.5) * every[0])
        corner = np.hypot(np.abs(U) - (w - 0.20), np.abs(V) - (h - 0.20))
        near = np.minimum(np.minimum(along, across), corner)
        if what == "tread":
            m, n = (U + V) / 0.46, (U - V) / 0.46
            bar = np.where((np.floor(m) + np.floor(n)) % 2 == 0, np.hypot((m % 1 - 0.5) * 0.35, n % 1 - 0.5), np.hypot(m % 1 - 0.5, (n % 1 - 0.5) * 0.35))
            inner = step(-0.34, -0.42, d)
            t = mix(t, t * 1.16, step(0.20, 0.14, bar) * inner)
            t = mix(t, t * np.array([0.80, 0.84, 0.88]), step(0.26, 0.20, bar) * step(0.16, 0.22, bar) * inner)
        else:
            t = mix(t, t * 1.07, step(0.10, 0.28, np.sin(U * 1.1 + k[2]) * np.sin(V * 1.3 + k[3]) * 0.5) * step(-0.25, -0.5, d))  # where feet have polished it
            if luck < 0.45:  # dragged over
                s = V * math.cos(k[4] * 0.2) + U * math.sin(k[4] * 0.2 - 0.6)
                t = mix(t, t * np.array([0.84, 0.87, 0.91]), step(0.030, 0.012, np.abs(s - 0.2 * math.sin(k[1]))) * step(-0.6, -0.2, np.sin(U * 1.2 + k[2])) * step(-0.3, -0.4, d))
            if luck > 0.72:  # rust from one side
                t = mix(t, col("#8a6450") * 0.96, step(0.35, 0.0, V + h - 0.15 * np.sin(U * 5 + k[0]) - 0.1) * step(-0.2, 0.3, np.sin(U * 1.6 + k[5])) * 0.55)
    t = mix(t, tone * np.array([0.55, 0.60, 0.66]), step(0.105, 0.075, near) * 0.9)
    return mix(t, np.minimum(1, tone * np.array([1.25, 1.22, 1.14])), step(0.060, 0.040, np.hypot(near, 0)) * 0.9)


@functools.lru_cache(None)
def sheaves(ppm):
    """Tufts of grass: six forms (blades, spread, length, lean, width) in four sizes, three hands: [how much, how light, its shade]."""
    out = {}
    for z, size in enumerate(SIZES):
        for m, (many, spread, long, lean, fat, bow) in enumerate(FORMS):
            for hand in range(3):
                r = np.random.default_rng(hand + 10 * m + 100 * z)
                n = int(size * ppm * 1.45) + 2
                y, x = np.mgrid[-n:n + 1, -n:n + 1] / ppm / size
                a_, t_ = np.zeros_like(x), np.zeros_like(x)
                for i in r.permutation(many):
                    e = i / (many - 1) - 0.5
                    a = -math.pi / 2 + lean + e * spread + r.normal(0, 0.10)
                    l, bend = r.uniform(0.60, 1.0) * long * (1 - 0.35 * abs(e)), (e * 0.8 + lean * 0.8) * bow
                    u, v = (x - e * 0.25) * math.cos(a) + (y - 0.35) * math.sin(a), -(x - e * 0.25) * math.sin(a) + (y - 0.35) * math.cos(a)
                    q = np.clip(u / l, 0, 1)
                    v = v - bend * q * q * 0.5
                    wide = fat * np.sin(np.clip(q * 0.80 + 0.20, 0, 1) * math.pi) ** 0.8 * (1.15 - 0.5 * q)
                    if m == DRY:  # an ear at its tip
                        wide = np.where(q > 0.68, 0.075 * np.sin(np.clip((q - 0.68) / 0.32, 0, 1) * math.pi) ** 0.7, wide)
                    on = step(wide + 0.022, wide - 0.022, np.abs(v)) * (u > 0) * (u < l)
                    lit = np.clip(0.75 * q + 0.28 * step(0.01, -0.03, v) + r.normal(0, 0.05), 0, 1)
                    t_ = t_ * (1 - on) + lit * on
                    a_ = np.maximum(a_, on)
                out[z, m, hand] = (a_ * step(0.0, 0.16, t_), t_, step(0.9, 0.1, np.hypot((x - 0.14) * 0.95, (y - 0.24) * 1.6)) * 0.5)
    return out


def cushions(c, img, hard, f):
    """The meadow as a mass: soft swells in the sun and out of it, darker beneath where it meets stone."""
    meadow = (1 - hard) * (1 - f["on_way"]) * (1 - f["trod"]) * (f["near"] > 0.9)
    swell = c.noise(1.9, 71, 2) * 0.65 + c.noise(0.85, 72, 1) * 0.35
    k = max(1, int(0.16 * c.ppm))
    lean = nd.shift(swell, (k * SUN[1], k * SUN[0]), order=1, mode="nearest") - nd.shift(swell, (-k * SUN[1], -k * SUN[0]), order=1, mode="nearest")
    lean = nd.gaussian_filter(lean, 0.05 * c.ppm)
    much = 0.35 + 0.65 * step(0.40, 0.62, c.noise(6.5, 73, 1))  # whole stretches stay calm
    img *= 1 + (SWELL * meadow * much * (0.13 * step(0.05, 0.085, -lean) - 0.14 * step(0.05, 0.09, lean)))[..., None]


def grow(c, img, hard, f):
    """Blades where grass ends, thick in corners and gone elsewhere; in the open hardly any, in a few groups."""
    kit = sheaves(c.ppm)
    cushions(c, img, hard, f)

    def wide(a, q):
        a = nd.zoom(nd.gaussian_filter(a[::4, ::4], q * c.ppm / 4), 4, order=1)[:c.h, :c.w]
        return np.pad(a, ((0, c.h - a.shape[0]), (0, c.w - a.shape[1])), mode="edge")
    around, thick, groups = wide(hard, 0.34), c.noise(2.3, 61, 2), c.noise(5.5, 62, 2)
    grass = (1 - hard) * (1 - f["on_way"])
    beside = wide(grass, 0.30)
    img *= 1 - (0.30 * np.array([1.0, 0.86, 0.74])) * (step(0.10, 0.55, around) * grass * (1 - f["trod"]))[..., None]  # deep grass by the stones
    todo = []
    for bx, by in c.patches(1.0):
        r = np.random.default_rng((bx + 1000, by + 1000, 9))
        for q in r.random((170, 7)).tolist():
            todo.append(((by + q[1]) * 4, (bx + q[0]) * 4, *q[2:]))
    built = hard.copy()
    petals = [col("#cfcbb8"), col("#a9a3cf"), col("#cdb878")]
    import ground as G
    n_edge = n_open = 0
    c.tufts = []  # for tufts.bin (bodies.py)
    for y, x, luck, form, size, own, hand in sorted(todo):
        i, j = int((y - c.y0) * c.ppm), int((x - c.x0) * c.ppm)
        if not (0 <= i < c.h and 0 <= j < c.w) or f["near"][i, j] < 0.9 or f["rock"][i, j] > 0.3 or f["trod"][i, j] > 0.4:
            continue
        w, s, k, g = f["way"][i, j], around[i, j], thick[i, j], beside[i, j]
        stony = built[i, j] > 0.5
        mass = False
        edge = (s > 0.10 or abs(w) < 0.35) and g > 0.14
        if edge:
            p = (0.10 + 0.90 * step(0.46, 0.66, k)) * (0.55 if stony else 1.0)
        elif s > 0.05 or stony or f["on_way"][i, j] > 0.5:
            p = 0.0
        else:
            p = 0.30 * step(0.64, 0.78, groups[i, j]) * step(0.5, 0.7, k)
            if luck > p and luck < p + 0.85 * step(0.38, 0.52, k):
                mass = True  # of the meadow itself: hardly seen one by one
        if luck > p * WEEDS and not (mass and own < (WEEDS if MASS is None else MASS)):
            continue
        n_edge, n_open = n_edge + edge, n_open + (not edge and not mass)
        z = (0 if size < 0.42 else 1 if size < 0.78 else 2 if size < 0.95 or k < 0.66 else 3) if edge else (0 if size < 0.5 else 1 if size < 0.9 else 2)
        on, lit, under = kit[z, int(form * 6), int(hand * 3)]
        if own > 0.5:
            on, lit, under = on[:, ::-1], lit[:, ::-1], under
        here = f["grass"][i, j] * (0.92 + 0.14 * own)
        if int(form * 6) == DRY:
            here = here * 0.25 + STRAW * 0.75
        much = (0.55, 0.75, 0.95, 1.0)[z] * (1.0 if edge else 0.75)
        if mass:
            much = 0.60
        if not mass:
            c.tufts.append((x, y, SIZES[z], int(form * 6) * 3 + int(hand * 3), own > 0.5, *np.clip(here * f["light"][i, j], 0, 1), much))
        m = on.shape[0] // 2
        y0, y1, x0, x1 = max(0, i - m), min(c.h, i + m + 1), max(0, j - m), min(c.w, j + m + 1)
        cut = (slice(y0 - i + m, y1 - i + m), slice(x0 - j + m, x1 - j + m))
        sub = img[y0:y1, x0:x1]
        sub *= 1 - (under[cut] * (0.30 if mass else 0.8 * much))[..., None] * np.array([0.72, 0.58, 0.48])
        t = mix(np.broadcast_to(here * (1 - 0.36 * much) * np.array([0.88, 0.98, 1.08]), sub.shape), np.minimum(1, here * (1 + 0.34 * much) * np.array([1.05, 1.02, 0.86])), lit[cut])
        sub += (t - sub) * on[cut][..., None]
        if edge and own < 0.05 and k > 0.60 and EMBLEM == "leaves":
            r = c.r = np.random.default_rng((int(x * 50) + 9000, int(y * 50) + 9000))
            for _ in range(r.integers(5, 11)):
                u, v, big, petal = x + r.normal(0, 0.45), y + r.normal(0, 0.30), r.uniform(0.07, 0.12), petals[int((x + y) // 9) % 3]
                G.flower(c, img, u, v, big, petal)
                c.tufts.append((u, v, big, 18 + int(r.integers(0, 6)), 0, *np.clip(petal * f["light"][i, j], 0, 1), 0.0))
    print("tufts at edges", n_edge, "in the open", n_open, flush=True)


def lights(c, P, n2):
    """Pools of warm light on the places that matter, 0 to 1."""
    out = np.zeros_like(c.x)
    for x, y, q, k in P.get("lights", []):
        out = np.maximum(out, k * step(q, q * 0.25, np.hypot(c.x - x, (c.y - y) * 1.25) + (n2 - 0.5) * q * 0.55))
    return out
