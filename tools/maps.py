#!/usr/bin/env python3
"""Writes data/maps/<mission>.json, and for the large maps a plan, docs/images/maps/<mission>-plan.png: python3 tools/maps.py [mission]
Cells: 0 rock, 1 low ground, 2 high ground, 3 ramp, 4 rails."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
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

    def poly(self, pts, what=LOW, rough=0.7):
        """A shape with corners; `rough` is how far its edge wanders."""
        d = np.full(self.c.shape, 1e9)
        inside = np.zeros(self.c.shape, bool)
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            dx, dy = bx - ax, by - ay
            t = np.clip(((self.x - ax) * dx + (self.y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
            d = np.minimum(d, np.hypot(self.x - ax - t * dx, self.y - ay - t * dy))
            if ay != by:
                inside ^= ((ay > self.y) != (by > self.y)) & (self.x < (bx - ax) * (self.y - ay) / (by - ay) + ax)
        self.c[np.where(inside, -d, d) < self.wob * rough] = what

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

    def ramp(self, ax, ay, bx, by, r, cheek=1.8):
        """A ramp from the low place a to the high place b, with rock on both sides of it."""
        dx, dy = bx - ax, by - ay
        t = ((self.x - ax) * dx + (self.y - ay) * dy) / (dx * dx + dy * dy)
        off = np.abs((self.x - ax) * dy - (self.y - ay) * dx) / math.hypot(dx, dy)
        along = (t > 0) & (t < 1)
        self.c[along & (off >= r) & (off < r + cheek)] = VOID
        self.c[along & (off < r)] = RAMP

    def border(self, n=3):
        self.c[:n, :] = self.c[-n:, :] = VOID
        self.c[:, :n] = self.c[:, -n:] = VOID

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

    def save(self, name):
        for q in self.ore:
            assert self.c[int(q[1]), int(q[0])] != VOID, (name, q)
        self.check(name)
        d = {"size": [self.w, self.h], "rows": ["".join(map(str, r)) for r in self.c], "ore": self.ore, "vents": self.vents, "starts": self.starts, "expands": self.expands}
        d.update(self.more)
        json.dump(d, open(f"{HERE}/data/maps/{name}.json", "w"), separators=(",", ":"))
        print(name, self.c.shape, (self.c > 0).mean().round(2))

    def islands(self, name, boxes):
        """Small blocked places [x0, y0, x1, y1] for tall props, after all else is laid. They keep off whatever is needed, and leave
        lanes of twelve cells, or what there was."""
        camps = json.load(open(f"{HERE}/data/camps.json"))["maps"].get(name, [])
        keep = [(q, 13) for q in self.starts + self.expands] + [(q, 5.5) for q in self.ore + self.vents] + [(q[1:], 6) for q in camps] + [(q[1:], 2) for q in [[0, q[1], q[2] - 4.5] for q in camps if q[0] == "brothers"]]
        keep += [(w["from"], 5) for w in self.more["waves"]] + [(q, 9) for q in self.more["enemy"]["halls"]] + [(q, 4) for q in self.more["objectives"]]
        was = self.c.copy()
        self.more["islands"] = []
        for x0, y0, x1, y1 in boxes:
            for (a, b, *_), far in keep:
                d = math.hypot(max(x0 - a, 0, a - x1), max(y0 - b, 0, b - y1))
                assert d >= far, (name, "island", (x0, y0, x1, y1), "is", round(d, 1), "from", (a, b), "and has to be", far)
            part = was[y0:y1, x0:x1]
            on = set(part[part != VOID].tolist())
            assert len(on) == 1 and on <= {LOW, HIGH}, (name, "island", (x0, y0, x1, y1), "stands on", on)
            assert not (was[max(0, y0 - 6):y1 + 6, x0:x1] == RAIL).any(), (name, "island", (x0, y0), "is by a track")
            for line in [was[y, :x0][::-1] for y in range(y0, y1)] + [was[y, x1:] for y in range(y0, y1)] + [was[:y0, x][::-1] for x in range(x0, x1)] + [was[y1:, x] for x in range(x0, x1)]:
                gap = int(np.argmax(line == VOID)) if (line == VOID).any() else 99
                assert gap <= 2 or gap >= 12, (name, "island", (x0, y0, x1, y1), "leaves a lane of", gap)
            self.c[y0:y1, x0:x1] = VOID
            self.more["islands"].append([x0, y0, x1, y1, 2 if on == {HIGH} else 0])

    def save_plan(self, name):
        """The large maps come with a plan that has their names on it."""
        for q in self.ore + self.vents:
            assert self.c[int(q[1]), int(q[0])] in (LOW, HIGH), (name, q)
        self.plan(name)
        self.check(name)
        self.fair(name)
        d = {"size": [self.w, self.h], "rows": ["".join(map(str, r)) for r in self.c], "ore": self.ore, "vents": self.vents, "starts": self.starts, "expands": self.expands}
        d.update(self.more)
        json.dump(d, open(f"{HERE}/data/maps/{name}.json", "w"), separators=(",", ":"))

    def way(self, a):
        """Steps from a place to everywhere, 8 ways, not round corners."""
        far = np.full(self.c.shape, np.inf)
        far[int(a[1]), int(a[0])] = 0
        free = self.c != VOID
        for _ in range(900):
            was = far.copy()
            for dy, dx, k in ((0, 1, 1), (0, -1, 1), (1, 0, 1), (-1, 0, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)):
                n = np.roll(far, (dy, dx), (0, 1)) + k
                if dx and dy:
                    n = np.where(np.roll(free, dy, 0) & np.roll(free, dx, 1), n, np.inf)
                far = np.where(free, np.minimum(far, n), np.inf)
            if (far == was).all():
                break
        return far

    def fair(self, name):
        """Both starts have it as far to their own expansion, and to the third."""
        d = [self.way(s) for s in self.starts]
        far = lambda i, q: float(d[i][int(q[1]), int(q[0])])
        own = [far(0, self.expands[0]), far(1, self.expands[1])]
        third = [far(i, self.expands[2]) for i in (0, 1)]
        foe = [min(far(i, h) for h in self.more["enemy"]["halls"]) for i in (0, 1)]
        print(f"{name}: walkable {(self.c > 0).mean():.2f}; to the own expansion {own[0]:.0f} {own[1]:.0f}, the third {third[0]:.0f} {third[1]:.0f}, the nearest enemy hall {foe[0]:.0f} {foe[1]:.0f}")
        assert max(own) / min(own) < 1.15 and max(foe) / min(foe) < 1.35 and min(foe) > 90, (name, "is not fair", own, third, foe)

    def plan(self, name):
        k = 8
        col = np.array([[34, 30, 40], [120, 104, 84], [186, 170, 138], [226, 196, 110], [96, 84, 92]], np.uint8)
        img = col[np.kron(self.c, np.ones((k, k), int))]
        for s in self.more["scenery"]:
            x0, y0, x1, y1 = [int(v * k) for v in s["box"]]
            part = img[y0:y1, x0:x1]
            void = np.kron(self.c, np.ones((k, k), int))[y0:y1, x0:x1] == VOID
            tint = {"chasm": (12, 10, 18), "water": (30, 84, 112), "rock": (92, 62, 56), "ruin": (84, 76, 116)}[s["kind"]]
            part[void] = tint
        im = Image.fromarray(img)
        d = ImageDraw.Draw(im)
        f, small = ImageFont.load_default(20), ImageFont.load_default(16)
        def dot(q, r, c):
            d.ellipse([(q[0] - r) * k, (q[1] - r) * k, (q[0] + r) * k, (q[1] + r) * k], fill=c, outline="black")
        def tag(q, t, font=small, c="white"):
            d.text((q[0] * k, q[1] * k), t, fill=c, font=font, anchor="mm", stroke_width=3, stroke_fill="black")
        for q in self.ore: dot(q, 0.8, "#4aa3e8")
        for q in self.vents: dot(q, 1.2, "#5fd08a")
        for q in self.more["enemy"]["halls"]: dot(q, 2.5, "#d8402f")
        for q in self.more["enemy"]["spines"] + self.more["enemy"]["spores"]: dot(q, 1, "#d8402f")
        for i, q in enumerate(self.starts): dot(q, 2.5, ("#2f7ff0", "#35c46a")[i]); tag([q[0], q[1] + 4], f"start {i + 1}", f)
        for i, q in enumerate(self.expands): dot(q, 2, "#ffffff"); tag([q[0], q[1] + 3.5], f"expansion {i + 1}")
        for t in self.more.get("tracks", []): d.line([t[0][0] * k, t[0][1] * k, t[1][0] * k, t[1][1] * k], fill="#e0a060", width=3)
        for s in self.more["scenery"]: tag([(s["box"][0] + s["box"][2]) / 2, (s["box"][1] + s["box"][3]) / 2], s["name"], small, "#ffd9a0")
        for i, s in enumerate(self.more["sights"]): dot(s["cell"], 1.6, "#ff60d0"); tag(s["cell"], str(i + 1), small)
        os.makedirs(f"{HERE}/docs/images/maps", exist_ok=True)
        im.save(f"{HERE}/docs/images/maps/{name}-plan.png", optimize=True)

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
        places.update({k: self.more.get(k, []) for k in ("camps", "huts", "lairs", "wounds", "objectives")})
        for what, qs in places.items():
            for q in qs:
                assert seen[int(q[1]), int(q[0])], (name, what, q, "cannot be reached")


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
    m.save("trains")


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
    m.save("nights")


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
    m.save("bell")


def sight(name, x, y, what, shot=False):
    return {"name": name, "cell": [x, y], "what": what, "shot": shot}


def scene(name, kind, box, what):
    """Unwalkable cells within a box belong to it. kind: chasm, water (both lie low), rock, ruin (both stand up)."""
    return {"name": name, "kind": kind, "box": box, "what": what}


def foundry():
    """Straight edges: a plateau of works above a rail yard, a chasm right across, and the great yard beyond it."""
    m = Map(176, 160, 101)
    q = 0.22
    m.poly([(6, 44), (122, 44), (122, 84), (100, 84), (100, 88), (6, 86)], LOW, q)                  # the upper yard
    m.poly([(86, 8), (118, 8), (120, 48), (86, 50)], LOW, q)                                        # the coke dock
    m.poly([(114, 20), (171, 20), (171, 88), (114, 88)], LOW, q)                                    # round the casting floor
    m.poly([(5, 110), (171, 110), (171, 154), (100, 154), (96, 148), (5, 154)], LOW, q)             # the great yard
    m.poly([(26, 82), (40, 82), (40, 114), (26, 114)], LOW, q)                                      # three bridges
    m.poly([(84, 82), (99, 82), (99, 114), (84, 114)], LOW, q)
    m.poly([(150, 84), (156, 84), (156, 114), (150, 114)], LOW, 0.1)
    m.poly([(6, 6), (78, 6), (83, 11), (83, 36), (74, 47), (47, 47), (42, 42), (36, 50), (12, 50), (6, 44)], HIGH, q)
    m.poly([(124, 28), (166, 28), (166, 58), (158, 66), (130, 66), (124, 60)], HIGH, q)             # the casting floor
    m.poly([(46, 104), (76, 104), (76, 116), (70, 121), (46, 121)], HIGH, q)                        # the loading stage
    m.poly([(58, 134), (84, 134), (84, 160), (58, 160)], VOID, q)                                   # steelworks
    m.poly([(108, 112), (132, 112), (132, 121), (108, 121)], VOID, q)                               # crane yard
    m.poly([(40, 8), (47, 8), (47, 26), (40, 26)], VOID, q)                                         # the stack between the starts
    m.poly([(96, 137), (110, 137), (110, 144), (96, 144)], VOID, q)
    m.poly([(136, 131), (171, 131), (171, 154), (140, 154), (136, 150)], HIGH, q)                   # the far camp stands high
    m.poly([(8, 90), (12, 90), (12, 104), (8, 104)], VOID, q)
    m.poly([(56, 60), (68, 60), (68, 68), (56, 68)], VOID, q)                                       # a wreck in the upper yard
    m.border()
    m.part()
    for r in ((37, 60, 37, 44, 4), (74, 56, 66, 43, 4), (114, 40, 128, 40, 4), (144, 78, 144, 62, 5), (40, 112, 52, 112, 3.5), (82, 111, 70, 111, 3.5), (127, 142, 142, 142, 4.5)):
        m.ramp(*r)
    m.base(20, 28, "w", True); m.base(63, 22, "n", True)
    m.base(15, 65, "w"); m.base(91, 61, "e"); m.base(102, 21, "n")
    tracks = [[[175, 78.5], [1, 78.5]], [[175, 127.5], [1, 127.5]]]
    for t in tracks:
        m.path([(-4, t[0][1]), (180, t[0][1])], 3, LOW, 0.1)
    m.part()
    for t in tracks:
        m.rail([(0, t[0][1]), (176, t[0][1])])
    m.more = {"tracks": tracks,
              "waves": [{"from": [166, 78], "to": 1}, {"from": [90, 146], "to": 0}, {"from": [12, 128], "to": 0}, {"from": [164, 26], "to": 1}],
              "camps": [[92, 100, 1.0], [33, 98, .8], [146, 46, 1.4], [104, 128, 1.0], [60, 112, 1.0], [122, 142, 1.6]],
              "objectives": [[146, 44], [58, 112], [118, 130], [92, 74]],
              "enemy": {"halls": [[152, 142], [26, 142]], "spines": [[143, 136], [152, 122], [92, 118], [40, 126], [34, 118]], "spores": [[146, 148], [32, 136], [60, 116]]},
              "sights": [
                  sight("the ramp of the first start", 37, 54, "army going down from the plateau between two towers", True),
                  sight("the middle bridge", 91, 98, "two armies meet on a bridge over the chasm", True),
                  sight("the casting floor", 144, 68, "attack up the wide ramp, furnaces behind", True),
                  sight("the first base", 22, 27, "a base at work, ore to the west"),
                  sight("the second base", 62, 24, "a base at work, ore to the north"),
                  sight("the rail yard", 50, 76, "rails, lamps and wagons below the plateau's cliff"),
                  sight("over the chasm", 62, 96, "the chasm between two bridges, walls down into the haze"),
                  sight("the loading stage", 61, 116, "a stage of high ground over the great yard"),
                  sight("steelworks", 71, 131, "the works' front, glowing, over the second track"),
                  sight("crane yard", 120, 124, "cranes over the second track"),
                  sight("the catwalk", 153, 98, "a narrow way over the chasm"),
                  sight("the far camp", 146, 141, "the enemy's base on its high ground, the ramp to the west")],
              "scenery": [
                  scene("great chasm", "chasm", [0, 86, 176, 110], "falls away right across the map; pipes and girders reach over"),
                  scene("steelworks", "ruin", [56, 132, 86, 160], "blast furnaces, chimneys, glowing windows; faces north to the track, so keep its front low"),
                  scene("crane yard", "ruin", [106, 110, 134, 123], "gantry cranes, stacked containers"),
                  scene("the stack", "ruin", [38, 6, 49, 28], "one great chimney between the two starts"),
                  scene("slag heap", "rock", [94, 135, 112, 146], "slag, still glowing in its cracks"),
                  scene("the wreck", "ruin", [54, 58, 70, 70], "a derailed engine"),
                  scene("north works", "ruin", [0, 0, 176, 8], "sheds and pipes along the whole edge"),
                  scene("south pit", "chasm", [84, 146, 176, 160], "the great yard ends at a pit")]}
    m.islands("foundry", [(119, 46, 124, 51), (77, 45, 82, 50), (51, 63, 56, 68), (132, 66, 137, 71), (104, 110, 109, 115), (132, 110, 137, 115), (165, 110, 170, 115), (5, 110, 10, 115),
                          (110, 137, 115, 142), (53, 144, 58, 149), (35, 18, 40, 23), (47, 18, 50, 22)])
    m.save_plan("foundry")


def moor():
    """Water and long curves: the starts lie one above the other on a ridge in the west, their ramps lead east."""
    m = Map(176, 160, 212)
    m.poly([(50, 9), (112, 7), (150, 10), (170, 34), (168, 66), (171, 112), (156, 150), (112, 153), (60, 150), (22, 152), (8, 136), (14, 114), (56, 106), (52, 60)], LOW, 0.9)
    m.blob(97, 76, 33, 21, VOID)                                                                    # the lake
    m.path([(90, 48), (87, 66), (92, 82), (88, 104)], 3.2, LOW, 0.35)                               # the old causeway
    m.blob(143, 116, 15, 10, VOID)                                                                  # the black pool
    m.blob(38, 127, 13, 7, VOID)                                                                    # the bog
    m.blob(102, 131, 17, 7, VOID)                                                                   # the dead forest
    m.blob(106, 25, 11, 6, VOID)                                                                    # the fallen abbey
    m.blob(70, 134, 6, 4, VOID)
    m.poly([(8, 20), (22, 9), (42, 11), (50, 26), (47, 48), (54, 64), (51, 92), (42, 106), (16, 106), (7, 90), (12, 60)], HIGH, 0.8)
    m.poly([(130, 19), (152, 17), (161, 32), (158, 50), (142, 58), (128, 50), (126, 32)], HIGH, 0.7) # the barrow
    m.blob(20, 59, 8, 5, VOID)                                                                      # standing stones between the starts
    m.border()
    m.part()
    for r in ((62, 34, 44, 34, 4), (64, 86, 46, 86, 4), (144, 68, 143, 52, 4.5), (116, 40, 132, 38, 3.5)):
        m.ramp(*r)
    m.base(25, 34, "w", True); m.base(27, 84, "w", True)
    m.base(80, 24, "n"); m.base(67, 109, "s"); m.base(145, 34, "n")
    m.part()
    m.more = {"waves": [{"from": [164, 80], "to": 1}, {"from": [128, 146], "to": 1}, {"from": [128, 12], "to": 0}],
              "camps": [[90, 74, .8], [144, 44, 1.2], [132, 78, 1.2], [118, 112, 1.0], [84, 146, 1.0]],
              "objectives": [[89, 76], [143, 42], [120, 108], [30, 142]],
              "enemy": {"halls": [[156, 92], [130, 142]], "spines": [[142, 84], [146, 100], [118, 142], [122, 118]], "spores": [[150, 80], [126, 132]]},
              "sights": [
                  sight("the ford road", 58, 60, "army on the shore road under the ridge's cliff", True),
                  sight("the old causeway", 89, 76, "a fight on the causeway, water on both sides", True),
                  sight("the barrow's ramp", 143, 62, "attack up the ramp of the barrow", True),
                  sight("the upper base", 27, 34, "a base at work on the ridge"),
                  sight("the lower base", 29, 84, "a base at work on the ridge"),
                  sight("the ridge's ramp", 54, 34, "a ramp cut into the ridge"),
                  sight("the lake", 108, 86, "open water with the sunken temple"),
                  sight("the fallen abbey", 106, 34, "arches and walls over the northern road"),
                  sight("the dead forest", 102, 122, "bare trees over a wide field"),
                  sight("the black pool", 142, 104, "still water, lights over it"),
                  sight("the bog road", 40, 137, "a narrow way between bog and edge")],
              "scenery": [
                  scene("the lake", "water", [62, 52, 134, 100], "the sunken temple stands in its eastern half"),
                  scene("the black pool", "water", [125, 103, 161, 129], "reeds, mist, lights"),
                  scene("the bog", "water", [22, 118, 54, 137], "peat, dead wood"),
                  scene("the dead forest", "rock", [82, 122, 122, 141], "bare old trees, roots"),
                  scene("the fallen abbey", "ruin", [92, 16, 120, 34], "arches, a broken tower"),
                  scene("standing stones", "ruin", [9, 52, 31, 66], "a stone ring between the two bases"),
                  scene("the cairn", "ruin", [61, 128, 79, 140], "a heap of graves with one great tree"),
                  scene("the southern mere", "water", [0, 146, 176, 160], "the land ends in water")]}
    m.islands("moor", [(64, 10, 69, 14), (89, 8, 94, 12), (68, 40, 72, 44), (109, 52, 113, 57), (42, 40, 47, 44), (47, 76, 52, 80), (104, 120, 109, 124), (163, 60, 168, 64), (140, 127, 145, 131)])
    m.save_plan("moor")


def mesa():
    """Rock with canyons in it: the starts on one great mesa in the north, three ways down, a temple where all meet."""
    m = Map(176, 160, 307)
    m.blob(24, 32, 17, 17); m.blob(152, 38, 17, 17)
    m.path([(24, 40), (20, 62), (33, 84), (30, 110), (22, 138)], 7.5)                               # the western canyon
    m.path([(152, 44), (158, 64), (143, 86), (152, 112), (156, 138)], 7.5)                          # the eastern
    m.path([(88, 50), (83, 66), (90, 82), (88, 98)], 5)                                             # the slot
    m.poly([(56, 98), (76, 90), (104, 92), (126, 98), (130, 114), (112, 128), (72, 128), (54, 116)], LOW, 0.9) # the temple's basin
    m.path([(32, 96), (60, 106)], 6.5); m.path([(146, 98), (126, 107)], 6.5)
    m.path([(14, 142), (52, 137), (92, 146), (132, 138), (162, 142)], 8.5)                          # the dry river
    m.path([(74, 122), (70, 140)], 6); m.path([(114, 122), (122, 142)], 6)
    m.poly([(48, 8), (126, 7), (134, 20), (130, 38), (108, 46), (98, 40), (78, 40), (70, 47), (50, 43), (41, 26)], HIGH, 0.8)
    m.poly([(43, 58), (70, 56), (73, 72), (66, 86), (48, 84)], HIGH, 0.7)                           # the western shelf
    m.poly([(100, 56), (134, 57), (134, 74), (124, 84), (102, 80)], HIGH, 0.7)                      # the eastern shelf
    m.blob(94, 109, 9, 5.5, VOID)                                                                   # the temple
    m.blob(88, 16, 6, 6, VOID)                                                                      # a spire between the starts
    m.blob(94, 140, 5, 2.5, VOID)
    m.border()
    m.part()
    for r in ((33, 30, 50, 28, 4), (143, 34, 125, 30, 4), (88, 55, 88, 38, 4.5), (28, 72, 49, 70, 3.2), (82, 70, 66, 70, 3.2), (88, 74, 106, 70, 3.2), (116, 97, 116, 78, 4)):
        m.ramp(*r)
    m.base(64, 25, "n", True); m.base(111, 25, "n", True)
    m.base(20, 29, "w"); m.base(156, 36, "e"); m.base(118, 68, "e")
    m.part()
    m.more = {"waves": [{"from": [14, 142], "to": 0}, {"from": [162, 142], "to": 1}, {"from": [88, 144], "to": 0}],
              "camps": [[88, 86, .8], [58, 70, 1.0], [30, 96, 1.0], [148, 98, 1.0], [80, 118, 1.6], [112, 104, 1.2]],
              "objectives": [[80, 112], [58, 70], [80, 143], [118, 70]],
              "enemy": {"halls": [[26, 140], [152, 140]], "spines": [[30, 122], [152, 120], [66, 134], [122, 134], [66, 110]], "spores": [[38, 138], [140, 138], [108, 116]]},
              "sights": [
                  sight("the temple", 82, 114, "a great fight before the temple steps", True),
                  sight("the great ramp", 88, 48, "attack up the middle ramp, cliffs on both sides", True),
                  sight("the eastern shelf", 116, 88, "army on the ramp to the shelf over the basin", True),
                  sight("the first base", 64, 27, "a base at work"),
                  sight("the second base", 111, 27, "a base at work"),
                  sight("the slot", 86, 76, "a narrow canyon in deep shade"),
                  sight("the western canyon", 30, 92, "strata on both sides, late sun"),
                  sight("the western shelf", 58, 72, "high ground between two ramps"),
                  sight("the dry river", 56, 138, "a wide bed of sand and stones"),
                  sight("the river's end", 92, 150, "the edge of the land, falling away"),
                  sight("the eastern camp", 152, 134, "the enemy's base")],
              "scenery": [
                  scene("the old temple", "ruin", [82, 101, 106, 117], "steps, columns, a broken roof; the heart of the map"),
                  scene("the spire", "rock", [80, 8, 96, 24], "a needle of rock between the starts"),
                  scene("the western wall", "rock", [36, 44, 52, 60], "strata, arches"),
                  scene("the slot's walls", "rock", [68, 46, 104, 92], "the highest cliffs of the map"),
                  scene("the hanging tombs", "ruin", [36, 86, 58, 134], "doors cut into the rock west of the basin"),
                  scene("the eastern mesas", "rock", [122, 84, 146, 134], "steps of rock, dead trees"),
                  scene("the river rocks", "rock", [86, 135, 102, 145], "stones in the river's bed"),
                  scene("the abyss", "chasm", [0, 148, 176, 160], "south of the river the land ends")]}
    m.save_plan("mesa")


for f in (trains, nights, bell, foundry, moor, mesa):
    if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]:
        f()
