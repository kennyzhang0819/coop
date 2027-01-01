"""Lays out a painted land from its cells by rules, so that a map takes hours: roads where armies go, a floor at every place that matters,
steps on ramps, where roads are whole, pools of light, and islands for scenes. What it gives are the keys of the plan that drawn.py and
scenes.py read; a map's own plan script takes them and mends the finest places by hand.
python3.13 tools/hd_map/painted/rules.py <map.json> <picture.png> shows it."""
import heapq
import json
import math
import sys

import numpy as np
from scipy import ndimage as nd


class Land:
    def __init__(self, the_map):
        self.m = the_map
        self.C = np.array([[int(c) for c in r] for r in the_map["rows"]])
        self.h, self.w = self.C.shape
        self.rail = nd.distance_transform_edt(self.C != 4) if (self.C == 4).any() else np.full(self.C.shape, 99.0)
        self.free = nd.distance_transform_edt(np.pad(self.C > 0, 1))[1:-1, 1:-1]
        self.ramps = self._ramps()
        self.used = np.zeros(self.C.shape, bool)
        self.roads = []
        self.lane = np.ones(self.C.shape)  # roads like to go where the plan has its lanes
        y, x = np.mgrid[0:self.h, 0:self.w] + 0.5
        for l in the_map.get("lanes", []):
            for a, b in zip(l["line"], l["line"][1:]):
                d = np.array(b, float) - a
                t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / max(1e-6, d @ d), 0, 1)
                self.lane = np.minimum(self.lane, 0.45 + 0.55 * np.clip((np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1]) - 1.5) / 5, 0, 1))

    def _ramps(self):
        out = []
        for n, box in enumerate(nd.find_objects(nd.label(self.C == 3, np.ones((3, 3)))[0])):
            y, x = np.nonzero((nd.label(self.C == 3, np.ones((3, 3)))[0] == n + 1))
            if len(x) < 20:
                continue
            ends = {1: [], 2: []}
            for a, b in zip(x, y):
                for d, e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    k = self.cell(a + d, b + e)
                    if k in ends:
                        ends[k].append((a + d / 2 + 0.5, b + e / 2 + 0.5))
            if not ends[1] or not ends[2]:
                continue
            lo, hi = np.mean(ends[1], 0), np.mean(ends[2], 0)
            up = (hi - lo) / np.hypot(*(hi - lo))
            if min(abs(up)) < 0.2:
                up = np.round(up)
            side = (np.array(ends[1]) - lo) @ np.array([up[1], -up[0]])
            out.append({"foot": lo.round(2).tolist(), "head": hi.round(2).tolist(), "up": up.round(3).tolist(), "long": round(float(np.hypot(*(hi - lo))), 2), "wide": round(float(np.ptp(side)) + 1, 2),
                        "box": [int(x.min()), int(y.min()), int(x.max()) + 1, int(y.max()) + 1]})
        return out

    def cell(self, x, y):
        return int(self.C[int(y), int(x)]) if 0 <= x < self.w and 0 <= y < self.h else 0

    def near(self, q, room=3.0):
        """The nearest cell with room round it."""
        y, x = np.nonzero(self.free >= min(room, self.free.max()))
        i = np.hypot(x + 0.5 - q[0], y + 0.5 - q[1]).argmin()
        return int(x[i]), int(y[i])

    def road(self, a, b, wide=1.7):
        """From a to b in the middle of the lanes, and along what is a road already as far as that goes."""
        a, b = self.near(a), self.near(b)
        cost = 1 + 7.0 / np.maximum(self.free, 0.7)
        cost *= self.lane
        cost[self.used] *= 0.42
        cost[nd.binary_dilation(self.C == 4, iterations=2)] *= 5  # over a track, never along it
        cost[self.C == 0] = np.inf
        best, came, todo = {a: 0.0}, {}, [(0.0, a)]
        while todo:
            d, p = heapq.heappop(todo)
            if p == b:
                break
            if d > best[p]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)):
                q = (p[0] + dx, p[1] + dy)
                if 0 <= q[0] < self.w and 0 <= q[1] < self.h and np.isfinite(cost[q[1], q[0]]):
                    e = d + math.hypot(dx, dy) * cost[q[1], q[0]]
                    if e < best.get(q, 1e9):
                        best[q], came[q] = e, p
                        heapq.heappush(todo, (e, q))
        way = [b]
        while way[-1] != a and way[-1] in came:
            way.append(came[way[-1]])
        way.reverse()
        run = []
        fresh = [not self.used[y, x] for x, y in way]
        for i, p in enumerate(way):  # only what is new becomes a road, with a step into the old at both ends
            if any(fresh[max(0, i - 2):i + 3]):
                run.append(p)
            if (i == len(way) - 1 or not any(fresh[max(0, i - 2):i + 3])) and run:
                if len(run) > 6:
                    line = run[::6] + ([run[-1]] if (len(run) - 1) % 6 else [])
                    self.roads.append({"wide": wide, "line": [[x + 0.5, y + 0.5] for x, y in line]})
                run = []
        for x, y in way:
            self.used[max(0, y - 2):y + 3, max(0, x - 2):x + 3] = True

    def crossings(self, apart=16):
        """Where three roads meet: ends of roads that lie on another."""
        ends = [q for r in self.roads for q in (r["line"][0], r["line"][-1])]
        out = []
        for x, y in ends:
            n = sum(1 for r in self.roads if min(math.hypot(x - a, y - b) for a, b in self._dense(r)) < 3.5)
            if n >= 2 and self.free[int(y), int(x)] > 4.5 and all(math.hypot(x - a, y - b) > apart for a, b in out):
                out.append((x, y))
        return out

    @staticmethod
    def _dense(r):
        p = r["line"]
        return [(a[0] + (b[0] - a[0]) * t / 6, a[1] + (b[1] - a[1]) * t / 6) for a, b in zip(p, p[1:]) for t in range(7)]

    def along(self, q, far):
        """A point that far from q on the road that leaves it, and its heading."""
        best = None
        for r in self.roads:
            for (a, b), (c, d) in zip(self._dense(r), self._dense(r)[1:]):
                e = abs(math.hypot(a - q[0], b - q[1]) - far)
                if best is None or e < best[0]:
                    best = (e, a, b, math.degrees(math.atan2(d - b, c - a)))
        return best[1:]

    def lay(self, blight=True):
        m, k = self.m, {}
        start = m["starts"][0]
        camps = m.get("camps_of", [])
        goals = m["expands"] + [q for q in m["starts"][1:] if q not in m["expands"]] + [o[:2] for o in m["objectives"]] + m["enemy"]["halls"]
        for q in sorted(goals, key=lambda q: math.hypot(q[0] - start[0], q[1] - start[1])):
            self.road(start, q)
        for r in self.ramps:  # every ramp is there to be used
            self.road(start, r["foot"])
            self.road(r["foot"], r["head"])
            self.road(r["head"], start)
        for l in m.get("lanes", []):
            for a, b in zip(l["line"][::3], l["line"][::3][1:] + [l["line"][-1]]):
                self.road(a, b)
        for a, b in zip(m["enemy"]["halls"], m["enemy"]["halls"][1:]):
            self.road(a, b)
        floors = []

        def floor(q, size, gone):
            x, y = self.near(q, size + 0.6)
            x, y = (q if math.hypot(x + 0.5 - q[0], y + 0.5 - q[1]) < 1.5 else (x + 0.5, y + 0.5))
            size = min(size, float(self.free[int(y), int(x)]) - 0.4, float(self.rail[int(y), int(x)]) - 1.2)
            if size > 3.2 and all(math.hypot(x - a, y - b) > size + c + 2 for a, b, c, _ in floors) and self.cell(x, y) in (1, 2):
                floors.append([round(float(x), 2), round(float(y), 2), round(size, 2), gone])
        for q in m["starts"]:
            floor(q, 6.4, 0.28)
        for q in m["expands"]:
            floor(q, 5.6, 0.38)
        for q in m["enemy"]["halls"]:
            floor(q, 6.6, 0.55)
        for q in m["objectives"]:
            floor(q, 6.2, 0.36)
        for r in self.ramps:
            x, y = r["foot"][0] - r["up"][0] * 5.5, r["foot"][1] - r["up"][1] * 5.5
            floor((x, y), 4.8, 0.42)
        for p in m.get("places", []):
            if p["kind"] in ("crossroads", "bridge"):
                floor(p["at"], min(5.2, p["r"]), 0.40)
        for q in self.crossings():
            floor(q, 5.0, 0.42)
        squares = []
        for q in m["starts"]:
            x, y, turn = self.along(q, 12.0)
            squares.append([round(x, 2), round(y, 2), 4.2, round((turn + 45) % 90 - 45), 0.36])
        k["roads"], k["floors"], k["squares"] = self.roads, [f for f in floors if all(math.hypot(f[0] - s[0], f[1] - s[1]) > f[2] + s[2] - 1 or [f[0], f[1]] in m["starts"] for s in squares)], squares
        r = np.random.default_rng(len(k["floors"]))
        keep = {tuple(q) for q in m["starts"] + m["expands"] + m["enemy"]["halls"]}
        for f in list(k["floors"]):  # every third or so is a square, its corners no further out than the ring was
            if f[2] > 4.4 and (f[0], f[1]) not in keep and r.random() < 0.42:
                k["floors"].remove(f)
                squares.append([f[0], f[1], round(f[2] * 0.78, 2), int(r.integers(-44, 45)), round(f[3] + 0.04, 2)])
        k["boards"] = [[[round(r["foot"][0] - r["up"][0] * 0.3, 2), round(r["foot"][1] - r["up"][1] * 0.3, 2)], r["up"], r["long"] + 0.6, r["wide"], 1.2] for r in self.ramps]
        k["paving"] = [[self.w / 2, self.h / 2, 900, 0.42]] + [[f[0], f[1], round(f[2] * 2.9, 1), 0.86] for f in floors] + [[s[0], s[1], 13, 0.9] for s in squares] + [[*r["head"], 11, 0.8] for r in self.ramps]
        k["lights"] = [[f[0], f[1] + 0.8, round(f[2] * 1.55, 1), 1.0 if f[2] > 5 else 0.9] for f in floors] + [[s[0], s[1], 7.5, 0.95] for s in squares] + [[(r["foot"][0] + r["head"][0]) / 2, (r["foot"][1] + r["head"][1]) / 2, 7.5, 0.75] for r in self.ramps]
        k["lights"] += self._rest(k["lights"])
        k["islands"] = self.islands()
        return k

    def _rest(self, lights, apart=17):
        """A few more pools where a wide floor has none."""
        out = []
        r = np.random.default_rng(3)
        for x, y in r.uniform(0, 1, (4000, 2)) * [self.w, self.h]:
            if self.free[int(y), int(x)] > 5 and all(math.hypot(x - q[0], y - q[1]) > apart + q[2] * 0.4 for q in lights + out):
                out.append([round(float(x), 1), round(float(y), 1), round(float(r.uniform(5.5, 7.5)), 1), 0.55])
        return out

    def trails(self, spots, floors, seed=5, apart=11):
        """Footpaths from places off the road to the nearest road, over open ground of one height: [{wide, line}]."""
        r, out = np.random.default_rng(seed), []
        dots = [p for q in self.roads for p in self._dense(q)]
        for x, y in spots:
            near = sorted(dots, key=lambda p: math.hypot(p[0] - x, p[1] - y))[:1]
            if not near:
                continue
            a, b = near[0]
            far = math.hypot(a - x, b - y)
            if not 7 < far < 30:
                continue
            side = r.uniform(0.10, 0.26) * r.choice((-1, 1)) * far
            line = [(x, y), (x + (a - x) * 0.35 - (b - y) / far * side, y + (b - y) * 0.35 + (a - x) / far * side), (x + (a - x) * 0.70 - (b - y) / far * side * 0.4, y + (b - y) * 0.70 + (a - x) / far * side * 0.4), (a, b)]
            dense = self._dense({"line": line})
            while dense and self.cell(*dense[0]) == 0:  # begins where the rock ends
                dense.pop(0)
            if len(dense) < 9 or len({self.cell(*p) for p in dense}) != 1 or min(self.free[int(v), int(u)] for u, v in dense[3:]) < 1.5:
                continue
            mid = dense[len(dense) // 2]
            if any(math.hypot(mid[0] - q["line"][len(q["line"]) // 2][0], mid[1] - q["line"][len(q["line"]) // 2][1]) < apart for q in out):
                continue
            out.append({"wide": 0.42, "line": [[round(u, 2), round(v, 2)] for u, v in dense[::4] + [dense[-1]]], "lost": round(float(r.choice((0.15, 0.3, 0.55, 1.0))), 2)})
        return out

    def lawns(self, keep_off, apart=17):
        """The middles of wide ground with nothing on it: [(x, y, how far to the nearest thing)], the widest first."""
        y, x = np.mgrid[0:self.h, 0:self.w] + 0.5
        d = np.minimum(self.free, 30.0)
        for a, b, q in keep_off:
            d = np.minimum(d, np.hypot(x - a, y - b) - q)
        for r in self.roads:
            for a, b in self._dense(r)[::3]:
                d = np.minimum(d, np.hypot(x - a, y - b) - r["wide"])
        out = []
        d = d.copy()
        while d.max() > 4.5:
            v, u = np.unravel_index(d.argmax(), d.shape)
            out.append((float(u) + 0.5, float(v) + 0.5, float(d[v, u])))
            d[np.hypot(x - u, y - v) < apart] = 0
        return out

    def islands(self, most=420):
        """Blocked places that stand alone, with the height of the floor round them: [x0, y0, x1, y1, tier, cells]."""
        lab, n = nd.label(self.C == 0)
        out = []
        wet = np.zeros(self.C.shape, bool)
        for s in self.m["scenery"]:
            if s["kind"] in ("water", "chasm"):
                x0, y0, x1, y1 = s["box"]
                wet[y0:y1, x0:x1] = True
        for i, (b, a) in enumerate(nd.find_objects(lab)):
            own = lab[b, a] == i + 1
            size = int(own.sum())
            if size < 9 or size > most or (wet[b, a] & own).mean() > 0.3:
                continue
            ring = nd.binary_dilation(np.pad(own, 1)) & ~np.pad(own, 1)
            around = np.pad(self.C, 1)[b.start:b.stop + 2, a.start:a.stop + 2][ring]
            if 3 in around or a.stop - a.start > 3 * (b.stop - b.start) + 6 or b.stop - b.start > 3 * (a.stop - a.start) + 6:
                continue  # the cheek of a ramp, a strip of cliff
            out.append([a.start, b.start, a.stop, b.stop, 2 if (around == 2).sum() > (around == 1).sum() else 0, size])
        return out


def show(land, k, path):
    from PIL import Image, ImageDraw
    s = 6
    col = np.array([[30, 30, 36], [82, 104, 66], [140, 150, 104], [170, 140, 90], [96, 96, 140]], np.uint8)
    im = Image.fromarray(np.kron(col[land.C], np.ones((s, s, 1), np.uint8)))
    d = ImageDraw.Draw(im, "RGBA")
    for x, y, q, e in k["lights"]:
        d.ellipse([(x - q) * s, (y - q * 0.8) * s, (x + q) * s, (y + q * 0.8) * s], fill=(255, 230, 120, int(70 * e)))
    for r in k["roads"]:
        d.line([(x * s, y * s) for x, y in r["line"]], fill=(210, 190, 150, 255), width=int(r["wide"] * 2 * s))
    for f in k["floors"]:
        d.ellipse([(f[0] - f[2]) * s, (f[1] - f[2]) * s, (f[0] + f[2]) * s, (f[1] + f[2]) * s], fill=(220, 210, 180, 230), outline=(60, 50, 40, 255))
    for q in k["squares"]:
        d.rectangle([(q[0] - q[2]) * s, (q[1] - q[2]) * s, (q[0] + q[2]) * s, (q[1] + q[2]) * s], fill=(235, 225, 190, 230), outline=(60, 50, 40, 255))
    for q in k["islands"]:
        d.rectangle([v * s for v in q[:4]], outline=(255, 120, 220, 255), width=2)
    for w in land.m["enemy"]["halls"]:
        d.ellipse([(w[0] - 2) * s, (w[1] - 2) * s, (w[0] + 2) * s, (w[1] + 2) * s], fill=(200, 40, 200, 255))
    im.save(path)


if __name__ == "__main__":
    a = Land(json.load(open(sys.argv[1])))
    b = a.lay()
    show(a, b, sys.argv[2])
    print({q: len(v) for q, v in b.items()})
