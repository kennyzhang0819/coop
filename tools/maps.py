#!/usr/bin/env python3
"""Writes data/maps/<mission>.json and art/maps/<mission>.png: python3 tools/maps.py [mission]
Cells: 0 rock, 1 low ground, 2 high ground, 3 ramp, 4 rails."""
import json, math, os, sys
import numpy as np
from PIL import Image

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PX = 24
VOID, LOW, HIGH, RAMP, RAIL = range(5)


def noise(w, h, step, rng):
    g = rng.random((h // step + 3, w // step + 3))
    y, x = np.mgrid[0:h, 0:w] / step
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = y - yi, x - xi
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    return (g[yi, xi] * (1 - fx) + g[yi, xi + 1] * fx) * (1 - fy) + (g[yi + 1, xi] * (1 - fx) + g[yi + 1, xi + 1] * fx) * fy


class Map:
    def __init__(self, w, h, seed):
        self.w, self.h = w, h
        self.rng = np.random.default_rng(seed)
        self.c = np.zeros((h, w), int)
        self.wob = (noise(w, h, 7, self.rng) - 0.5) * 4.5 + (noise(w, h, 3, self.rng) - 0.5) * 1.6
        self.y, self.x = np.mgrid[0:h, 0:w] + 0.5
        self.ore, self.vents, self.starts, self.expands = [], [], [], []
        self.more = {}

    def blob(self, x, y, rx, ry, what=LOW):
        d = (np.hypot((self.x - x) / rx, (self.y - y) / ry) - 1) * min(rx, ry)
        self.c[d < self.wob * 0.7] = what

    def path(self, pts, r, what=LOW, rough=0.7):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx - ax, by - ay
            t = np.clip(((self.x - ax) * dx + (self.y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
            d = np.hypot(self.x - ax - t * dx, self.y - ay - t * dy) - r
            self.c[d < self.wob * rough] = what

    def rock(self, x, y, r):
        self.c[np.hypot(self.x - x, self.y - y) - r < self.wob * 0.5] = VOID

    def touching(self):
        """High cells beside or cornering low ones."""
        low = np.pad(np.isin(self.c, (LOW, RAIL)), 1)
        near = sum(np.roll(low, (dy, dx), (0, 1)) for dy in (-1, 0, 1) for dx in (-1, 0, 1))[1:-1, 1:-1] > 0
        return (self.c == HIGH) & near

    def part(self):
        """High and low ground part by a cliff. Whatever fills rock in has to end with this."""
        self.c[self.touching()] = VOID

    def cliffs(self, ramps):
        self.part()
        for ax, ay, bx, by, r in ramps:
            dx, dy = bx - ax, by - ay
            t = ((self.x - ax) * dx + (self.y - ay) * dy) / (dx * dx + dy * dy)
            off = np.abs((self.x - ax) * dy - (self.y - ay) * dx) / math.hypot(dx, dy)
            self.c[(t > 0) & (t < 1) & (off < r)] = RAMP
        self.c[0, :] = self.c[-1, :] = self.c[:, 0] = self.c[:, -1] = VOID

    def base(self, x, y, way, start=False):
        """A place for a hall at a cell's middle, its ore on the side `way` (n e s w)."""
        x, y = int(x) + 0.5, int(y) + 0.5
        lvl = self.c[int(y), int(x)] or LOW
        self.c[int(y) - 9:int(y) + 10, int(x) - 9:int(x) + 10][self.c[int(y) - 9:int(y) + 10, int(x) - 9:int(x) + 10] == VOID] = lvl
        self.part()
        s = -1 if way in "wn" else 1
        if way in "we":
            self.ore += [[x + s * (6.5 + (i % 2)), y - 4 + i] for i in range(8)]
            self.vents += [[x + s * 2, y - 7], [x + s * 2, y + 7]]
        else:
            self.ore += [[x - 7.5 + 2 * i + (0 if i else 1) * 0, y + s * (6 + (i % 2))] for i in range(8)]
            self.vents += [[x - 7, y - s * 1], [x + 7, y - s * 1]]
        (self.starts if start else self.expands).append([x, y])

    def rail(self, pts, half=1.6):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = int(math.hypot(bx - ax, by - ay) * 4)
            for i in range(n + 1):
                x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                self.c[np.maximum(np.abs(self.x - x), np.abs(self.y - y)) < half] = RAIL

    def mirror(self):
        """Turns north and south about, and all that was placed so far with it."""
        y = lambda q: [q[0], self.h - q[1], *q[2:]]
        self.c = self.c[::-1].copy()
        self.ore, self.vents, self.starts, self.expands = ([y(q) for q in a] for a in (self.ore, self.vents, self.starts, self.expands))
        for k, v in self.more.items():
            if k == "enemy":
                self.more[k] = {a: [y(q) for q in b] for a, b in v.items()}
            elif k == "waves":
                self.more[k] = [{**w, "from": y(w["from"])} for w in v]
            elif k == "tracks":
                self.more[k] = [[y(q) for q in t] for t in v]
            elif k == "bell":
                self.more[k] = y(v)
            else:
                self.more[k] = [y(q) for q in v]

    def save(self, name, tone, rails=()):
        for q in self.ore:
            assert self.c[int(q[1]), int(q[0])] != VOID, (name, q)
        self.check(name)
        d = {"size": [self.w, self.h], "rows": ["".join(map(str, r)) for r in self.c], "ore": self.ore, "vents": self.vents, "starts": self.starts, "expands": self.expands}
        d.update(self.more)
        json.dump(d, open(f"{HERE}/data/maps/{name}.json", "w"), separators=(",", ":"))
        self.paint(tone, rails).save(f"{HERE}/art/maps/{name}.png", optimize=True)
        print(name, self.c.shape, (self.c > 0).mean().round(2))

    def check(self, name):
        """High never touches low without a ramp, and everything that matters can be walked to from the first start."""
        assert not self.touching().any(), (name, "a cliff one can walk up", np.argwhere(self.touching())[:, ::-1].tolist())
        seen = np.zeros_like(self.c, bool)
        todo = [(int(self.starts[0][0]), int(self.starts[0][1]))]
        while todo:
            x, y = todo.pop()
            if not (0 <= x < self.w and 0 <= y < self.h) or seen[y, x] or self.c[y, x] == VOID:
                continue
            seen[y, x] = True
            todo += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        places = {"starts": self.starts, "expands": self.expands, "waves": [w["from"] for w in self.more["waves"]], **self.more["enemy"]}
        places.update({k: self.more.get(k, []) for k in ("camps", "huts", "lairs", "wounds")})
        for what, qs in places.items():
            for q in qs:
                assert seen[int(q[1]), int(q[0])], (name, what, q, "cannot be reached")

    def paint(self, tone, rails):
        W, H = self.w * PX, self.h * PX
        rng = self.rng
        big = np.kron(self.c, np.ones((PX, PX), int))
        def ramp_of(cols, v):
            cols = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in cols])
            return cols[np.clip((v * len(cols)).astype(int), 0, len(cols) - 1)]
        # ground: broad patches of a few near shades, broken up by a dither
        v = noise(W, H, 170, rng) * 0.5 + noise(W, H, 60, rng) * 0.32 + noise(W, H, 16, rng) * 0.18
        dith = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - 0.5
        v = (v - 0.5) * 1.7 + 0.5 + np.tile(dith, (H // 4 + 1, W // 4 + 1))[:H, :W] * 0.09
        img = ramp_of(tone["low"], v)
        img = np.where((big == HIGH)[..., None], ramp_of(tone["high"], v), img)
        # stones and tufts
        for _ in range(self.w * self.h // 5):
            x, y = int(rng.integers(6, W - 10)), int(rng.integers(6, H - 10))
            lvl = big[y, x]
            if lvl not in (LOW, HIGH):
                continue
            cols = [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in tone["bits"]]
            k = rng.integers(0, 4)
            if k == 0:
                a = int(rng.integers(3, 6))
                img[y:y + 3, x:x + a] = cols[0]; img[y, x:x + a - 1] = cols[1]
            elif k == 1:
                for i in range(4):
                    img[y - int(rng.integers(1, 4)):y + 1, x + i * 2] = cols[2]
            elif k == 2:
                img[y, x:x + 2] = cols[3]
            else:
                n = int(rng.integers(5, 14)); yy = y
                for i in range(n):
                    if x + i < W and 0 < yy < H: img[yy, x + i] = cols[4]
                    yy += int(rng.integers(-1, 2))
        # flagstones where bases are
        for (hx, hy) in self.starts + self.expands:
            for ty in range(int(hy) - 4, int(hy) + 5):
                for tx in range(int(hx) - 4, int(hx) + 5):
                    if math.hypot(tx + .5 - hx, ty + .5 - hy) > 4.6 or rng.random() < 0.12: continue
                    X, Y = tx * PX, ty * PX
                    img[Y + 1:Y + PX - 1, X + 1:X + PX - 1] = img[Y + 1:Y + PX - 1, X + 1:X + PX - 1] * 0.4 + np.array(ramp_of(tone["stone"], np.array([rng.random()]))[0]) * 0.6
                    img[Y + 1, X + 1:X + PX - 1] = np.minimum(255, img[Y + 1, X + 1:X + PX - 1] + 10)
        # ramps: steps
        rmask = big == RAMP
        steps = ((np.arange(H)[:, None] + np.arange(W)[None, :] // 3) % 12)
        rcol = ramp_of(tone["stone"], np.clip(v, 0, 1))
        img = np.where(rmask[..., None], rcol + np.where(steps < 2, -22, np.where(steps < 4, 12, 0))[..., None], img)
        # rock: dark on top, a lit rim, a face to the south
        void = big == VOID
        top = ramp_of(tone["rock"], v)
        img = np.where(void[..., None], top, img)
        depth = np.zeros((H, W), int)  # pixels up to the rock's south edge
        run = np.full(W, 99)
        for y in range(H - 1, -1, -1):
            run = np.where(void[y], run + 1, 0)
            depth[y] = run
        jag = (noise(W, H, 5, rng) * 6).astype(int)
        face = void & (depth <= 30 + jag) & (depth > 0)
        south_open = face
        fshade = np.clip(depth / 36, 0, 1)
        crack = (noise(W, H, 4, rng) > 0.68) | ((np.arange(W)[None, :] + jag * 3) % 13 == 0)
        fcol = ramp_of(tone["face"], np.clip(fshade * 0.8 + (noise(W, H, 9, rng) - .5) * .5, 0, .999)) - np.where(crack, 12, 0)[..., None]
        img = np.where(south_open[..., None], fcol, img)
        rim = void & (depth > 30 + jag) & (depth <= 33 + jag)
        img = np.where(rim[..., None], np.array([int(tone["rim"][i:i + 2], 16) for i in (0, 2, 4)]), img)
        # rim of light on the other sides, shade on the ground below a wall
        up = np.roll(void, 1, 0); lf = np.roll(void, 1, 1); rt = np.roll(void, -1, 1); dn = np.roll(void, -1, 0)
        edge = void & (~lf | ~rt | ~up)
        img = np.where(edge[..., None], np.array([int(tone["rim"][i:i + 2], 16) for i in (0, 2, 4)]) * 0.8, img)
        for i in range(1, 14):
            sh = ~void & np.roll(void, i, 0)
            img = np.where(sh[..., None], img * 0.955, img)
        img = img.clip(0, 255).astype(np.uint8)
        # rails
        for pts in rails:
            for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L
                n = int(L * PX)
                for i in range(n):
                    cx, cy = (ax + ux * i / PX) * PX, (ay + uy * i / PX) * PX
                    if i % 14 < 5:
                        for j in range(-22, 23):
                            X, Y = int(cx - uy * j), int(cy + ux * j)
                            if 0 <= X < W and 0 <= Y < H: img[Y, X] = (74, 52, 38) if i % 14 else (98, 70, 50)
                for i in range(n):
                    cx, cy = (ax + ux * i / PX) * PX, (ay + uy * i / PX) * PX
                    for j, col in ((-15, (150, 150, 160)), (-14, (92, 92, 104)), (-13, (60, 58, 66)), (13, (150, 150, 160)), (14, (92, 92, 104)), (15, (60, 58, 66))):
                        X, Y = int(cx - uy * j), int(cy + ux * j)
                        if 0 <= X < W and 0 <= Y < H: img[Y, X] = col
        return Image.fromarray(img).quantize(160).convert("RGB")


DUSK = {"low": ["2c2522", "322a26", "382f2a", "3e342e", "433931"], "high": ["3a332c", "413930", "483f35", "4f463a", "554b3e"], "stone": ["4a443e", "544d46", "5c554d"],
        "bits": ["544a42", "6a5e52", "4a5236", "6b5a48", "241e1c"], "rock": ["17131a", "1a161d", "1d1921"], "face": ["2a2430", "38303e", "463c4a", "554957"], "rim": "76667a"}
MOOR = {"low": ["1f2a26", "24302a", "29362e", "2e3c32", "334236"], "high": ["2f3a30", "354136", "3b483b", "415040", "475745"], "stone": ["454a46", "4e544f", "575d57"],
        "bits": ["4a544c", "5e6a5e", "4f7040", "7a6a4a", "18211e"], "rock": ["10151a", "13191e", "161d22"], "face": ["1f2a30", "2a3840", "35464e", "42555c"], "rim": "5f7a80"}
SAND = {"low": ["3b2f24", "42352a", "493b2e", "504133", "574738"], "high": ["4b3e2f", "534535", "5b4c3b", "635341", "6b5a47"], "stone": ["5a5044", "645a4c", "6e6354"],
        "bits": ["6a5a46", "836f56", "56602f", "8a7350", "2e241c"], "rock": ["1c1512", "201815", "241c18"], "face": ["3a2a22", "4b372b", "5d4535", "705441"], "rim": "94765a"}


def trains():
    m = Map(132, 108, 11)
    m.blob(26, 82, 23, 21, HIGH); m.blob(62, 88, 19, 15, HIGH); m.path([(30, 86), (62, 88)], 9, HIGH)
    m.blob(26, 46, 18, 12); m.blob(66, 58, 34, 11); m.blob(100, 80, 24, 20); m.path([(26, 48), (120, 56)], 7)
    m.blob(66, 24, 40, 12); m.blob(110, 26, 20, 18); m.path([(18, 24), (118, 22)], 7)
    m.path([(40, 24), (36, 50)], 6); m.path([(74, 22), (72, 58)], 6); m.path([(104, 60), (100, 84)], 8)
    m.path([(112, 34), (112, 60)], 5)
    r1 = [(0, 58.5), (132, 58.5)]; r2 = [(0, 27.5), (132, 27.5)]; r3 = [(0, 94.0), (0, 94.0)]
    m.path([(0, 58.5), (132, 58.5)], 4, LOW, .2); m.path([(0, 27.5), (92, 27.5)], 4, LOW, .2)
    m.rock(52, 42, 5); m.rock(88, 42, 6); m.rock(84, 70, 4)
    m.path([(90, 27.5), (132, 27.5)], 4, LOW, .1)
    m.cliffs([(30, 58, 30, 68, 3.2), (64, 66, 64, 78, 3.2), (76, 88, 88, 88, 3)])
    m.base(17, 86, "w", True); m.base(61, 92, "s", True)
    m.base(24, 43, "n"); m.base(107, 86, "s")
    m.rail(r1); m.rail(r2)
    m.more = {"tracks": [[[131, 58.5], [1, 58.5]], [[131, 27.5], [1, 27.5]]],
              "waves": [{"from": [126, 58], "to": 1}, {"from": [66, 16], "to": 0}, {"from": [116, 78], "to": 1}],
              "camps": [[72, 22, 1.0], [100, 60, 1.0], [40, 25, .8], [112, 72, .9], [108, 24, 1.6], [88, 24, 1.0]],
              "enemy": {"halls": [[114, 18]], "spines": [[98, 22], [104, 32], [66, 32], [82, 54], [96, 52], [36, 32]], "spores": [[108, 14], [72, 32], [100, 66]]}}
    m.mirror() # so that ramps and cliffs face the camera
    m.save("trains", DUSK, m.more["tracks"])


def nights():
    m = Map(128, 112, 23)
    m.blob(42, 60, 24, 17, HIGH); m.blob(84, 60, 24, 17, HIGH); m.path([(42, 60), (84, 60)], 13, HIGH)
    m.blob(63, 20, 52, 13); m.blob(63, 98, 52, 11); m.blob(12, 60, 9, 40); m.blob(116, 60, 9, 40)
    m.blob(22, 24, 16, 14); m.blob(106, 24, 16, 14); m.blob(22, 94, 15, 12); m.blob(104, 94, 15, 12)
    m.path([(62, 20), (62, 42)], 6); m.path([(62, 78), (62, 98)], 6); m.path([(12, 60), (24, 60)], 6); m.path([(102, 60), (116, 60)], 6)
    for q in ((44, 20, 4), (82, 22, 4), (46, 98, 3), (84, 96, 3)): m.rock(*q)
    m.cliffs([(62, 35, 62, 52, 3.5), (62, 69, 62, 88, 3.5), (15, 60, 31, 60, 3), (95, 60, 112, 60, 3)])
    m.base(38, 60, "s", True); m.base(87, 60, "s", True)
    m.base(20, 22, "n"); m.base(105, 22, "n"); m.base(22, 95, "s"); m.base(104, 95, "s")
    huts = []
    rng = np.random.default_rng(5)
    for cx, cy, n, rr in ((62, 16, 7, 10), (34, 16, 5, 7), (90, 16, 5, 7), (12, 44, 4, 7), (116, 44, 4, 7), (12, 78, 4, 7), (116, 78, 4, 7), (62, 99, 7, 10), (38, 98, 4, 7), (88, 98, 4, 7), (108, 14, 3, 5), (18, 12, 3, 5)):
        tries = 0
        while n and tries < 4000:
            tries += 1
            x, y = int(cx + rng.normal() * rr * .7), int(cy + rng.normal() * rr * .45)
            if not (4 < x < 123 and 4 < y < 107): continue
            if (m.c[y - 2:y + 4, x - 2:x + 4] != LOW).any(): continue
            if any(abs(x - a) < 5 and abs(y - b) < 5 for a, b in huts) or any(math.hypot(x - a, y - b) < 9 for a, b in m.expands): continue
            huts.append([x, y]); n -= 1
    m.more = {"huts": huts, "waves": [{"from": [62, 16], "to": 0}, {"from": [62, 99], "to": 1}, {"from": [12, 40], "to": 0}, {"from": [116, 80], "to": 1}],
              "camps": [], "enemy": {"halls": [], "spines": [], "spores": []}, "lairs": [[18, 40], [112, 98]]}
    m.save("nights", MOOR)


def bell():
    m = Map(124, 116, 37)
    m.blob(38, 96, 24, 15, HIGH); m.blob(86, 96, 24, 15, HIGH); m.path([(38, 96), (86, 96)], 12, HIGH)
    m.blob(62, 58, 24, 18); m.blob(20, 58, 16, 14); m.blob(104, 58, 16, 14); m.path([(20, 58), (104, 58)], 8)
    m.blob(62, 20, 40, 14); m.blob(16, 22, 13, 14); m.blob(108, 22, 13, 14); m.path([(16, 20), (108, 20)], 7)
    m.path([(62, 20), (62, 58)], 7); m.path([(16, 22), (20, 58)], 6); m.path([(108, 22), (104, 58)], 6)
    m.path([(62, 58), (62, 84)], 7)
    for q in ((40, 42, 5), (84, 42, 5), (44, 20, 3), (80, 20, 3)): m.rock(*q)
    m.cliffs([(62, 72, 62, 94, 3.8), (22, 68, 26, 86, 3), (102, 68, 98, 86, 3)])
    m.base(34, 98, "s", True); m.base(89, 98, "s", True)
    m.base(17, 58, "w"); m.base(107, 58, "e")
    m.more = {"bell": [62.5, 58.5], "waves": [{"from": [62, 12], "to": 2}, {"from": [10, 14], "to": 2}, {"from": [114, 14], "to": 2}],
              "camps": [[30, 20, .9], [94, 20, .9], [62, 18, 1.4]], "wounds": [[16, 16], [108, 16], [62, 14]],
              "enemy": {"halls": [], "spines": [[56, 24], [68, 24], [20, 26], [104, 26]], "spores": [[62, 20]]}}
    m.mirror()
    m.save("bell", SAND)


for f in (trains, nights, bell):
    if len(sys.argv) < 2 or f.__name__ == sys.argv[1]:
        f()
