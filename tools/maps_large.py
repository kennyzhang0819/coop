#!/usr/bin/env python3
"""The three large maps, 240x240: writes data/maps/<name>.json, its camps in data/camps.json and its plan, docs/images/maps/<name>-plan.jpg,
with the frame of a 1600x900 screen in it, and measures ways, lanes and empty screens: python3 tools/maps_large.py [moor|foundry|mesa]"""
import heapq, json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from maps import HERE, HIGH, LOW, RAIL, RAMP, VOID, Map, scene, sight

N = 240
ARCHER = 3.15  # cells a second
COLORS = np.array([[34, 30, 40], [120, 104, 84], [186, 170, 138], [226, 196, 110], [96, 84, 92]], np.uint8)
TINTS = {"chasm": (12, 10, 18), "water": (30, 84, 112), "rock": (92, 62, 56), "ruin": (84, 76, 116)}
GUARDS = {"bull": "#f0a030", "hexer": "#c060f0", "brothers": "#f05030"}


def screen(x, y, dist=34.0, pitch=56.0, lens=27.8, wide=16 / 9):
    """What the camera of view/camera3d.gd shows of flat ground when it looks at a cell: four corners."""
    p, t = math.radians(pitch), math.tan(math.radians(lens / 2))
    eye = (0.0, dist * math.sin(p), dist * math.cos(p))
    out = []
    for sx, sy in ((-1, 1), (1, 1), (1, -1), (-1, -1)):
        d = (sx * t * wide, -math.sin(p) + sy * t * math.cos(p), -math.cos(p) - sy * t * math.sin(p))
        k = -eye[1] / d[1]
        out.append((x + d[0] * k, y + eye[2] + d[2] * k))
    return out


class Wide(Map):
    def __init__(self, seed):
        super().__init__(N, N, seed)
        self.open = []
        self.guards = []   # [kind, x, y] for data/camps.json
        self.roads = []    # [name, from, to, seconds from, to]: what is promised about ways

    def ramp(self, ax, ay, bx, by, r, cheek=1.8):
        self.ramps = getattr(self, "ramps", []) + [(ax, ay, bx, by, r)]
        super().ramp(ax, ay, bx, by, r, cheek)

    def nooks(self, name, kind, *at):
        """Blocked corners and strips beside starts and roads, where tall things may stand: [x, y, width, height] of each."""
        for i, (x, y, w, h) in enumerate(at):
            x0, y0 = int(x - w / 2), int(y - h / 2)
            self.c[y0:y0 + h, x0:x0 + w] = VOID
            self.blob(x0 + w / 2, y0 + h / 2, w / 2 + 0.6, h / 2 + 0.6, VOID)
            self.more["scenery"].append({**scene(f"{name} nook {i + 1}", kind, [x0 - 2, y0 - 2, x0 + w + 2, y0 + h + 2], "a corner for tall things beside the way"), "quiet": True})

    def tell(self, filler, lanes, places):
        """For who paints: `lanes` where armies go, `places` that deserve a floor and a story, `islands` of rock at least 5x5 near them."""
        self.open = [(q[2], q[3]) for q in places if q[4] >= 16]   # battlefields are empty on purpose
        self.fill(filler, keep=[(x, y, 9) for _, pts in lanes for x, y in pts] + [(q[2], q[3], q[4] + 4) for q in places] + [(q[0], q[1], 11) for q in self.ramps])
        free = self.c != VOID
        free[0, :] = free[-1, :] = free[:, 0] = free[:, -1] = False
        room = ndimage.distance_transform_edt(free)
        out, near = [], np.zeros_like(free)
        for name, pts in lanes:
            line, wide = [], []
            pts = [min(((x, y) for y in range(int(q[1]) - 9, int(q[1]) + 10) for x in range(int(q[0]) - 9, int(q[0]) + 10) if 0 <= x < N and 0 <= y < N and room[y, x] >= 3.5), key=lambda c: math.hypot(c[0] - q[0], c[1] - q[1])) for q in pts]
            for a, b in zip(pts, pts[1:]):
                way = roomy(a, b, room)
                assert way, (name, a, b)
                line += way
            for x, y in line[::2]:
                wide.append(room[y, x])
                near |= np.hypot(self.x - x, self.y - y) < 16
            wide = int(np.clip(2 * np.percentile(wide, 25), 6, 22))
            out.append({"name": name, "wide": wide, "line": [[x + 0.5, y + 0.5] for x, y in thin(line)]})
        told = [{"name": "the start", "kind": "start", "at": self.starts[0], "r": 14, "what": "the player's hall on high ground, its ore to one side, ways down in front"}]
        told += [{"name": ("the first expansion", "the second expansion")[i], "kind": "expansion", "at": q, "r": 11, "what": ("a yard close to home, ore and two vents, given up in a hurry", "ore and two vents further out, worth a fight")[i]} for i, q in enumerate(self.expands)]
        told += [{"name": n, "kind": k, "at": [x, y], "r": r, "what": w} for n, k, x, y, r, w in places]
        words = {"bull": "trodden ground round a Moor Bull and his wolves", "hexer": "the fire of a Bog Hexer", "brothers": "two Stone Brothers beside an old vent"}
        told += [{"name": f"camp {i + 1}", "kind": "camp", "at": q[1:], "r": 5, "what": words[q[0]]} for i, q in enumerate(self.guards)]
        for i, (ax, ay, bx, by, r) in enumerate(self.ramps):
            d = math.hypot(bx - ax, by - ay)
            told.append({"name": f"foot of ramp {i + 1}", "kind": "ramp foot", "at": [round(ax - (bx - ax) / d * 3, 1), round(ay - (by - ay) / d * 3, 1)], "r": int(r), "what": "worn by everybody who goes up or comes down"})
        for q in told:
            assert self.c[int(q["at"][1]), int(q["at"][0])] != VOID or q["kind"] == "ruin", (q["name"], "stands in rock")
        for s_ in self.starts:
            near |= np.hypot(self.x - s_[0], self.y - s_[1]) < 34
        self.more.update({"lanes": out, "places": told, "islands": boxes(~free & near)})
        print(f"  {len(out)} lanes, {len(told)} places, {len(self.more['islands'])} islands of 5x5 and more near them")

    def camp(self, kind, x, y):
        self.guards.append([kind, x + 0.5, y + 0.5])

    def save_wide(self, name):
        for q in self.ore + self.vents:
            assert self.c[int(q[1]), int(q[0])] in (LOW, HIGH), (name, q)
        lab = ndimage.label(self.c != VOID)[0]
        self.c[(lab > 0) & (lab != lab[int(self.starts[0][1]), int(self.starts[0][0])])] = VOID   # corners nobody gets to
        self.check(name)
        self.measure(name)
        d = {"size": [self.w, self.h], "rows": ["".join(map(str, r)) for r in self.c], "ore": self.ore, "vents": self.vents, "starts": self.starts, "expands": self.expands}
        d.update(self.more)
        json.dump(d, open(f"{HERE}/data/maps/{name}.json", "w"), separators=(",", ":"))
        self.draw(name)
        path = f"{HERE}/data/camps.json"
        text = open(path).read()
        camps = json.loads(text)
        line = f'"{name}":{json.dumps(self.guards, separators=(",", ":"))}'
        if name in camps["maps"]:
            old = f'"{name}":{json.dumps(camps["maps"][name], separators=(",", ":"))}'
            assert old in text, "data/camps.json was written another way"
            text = text.replace(old, line)
        else:
            text = text.replace('"maps": {', '"maps": {\n' + line + ",", 1)
        json.loads(text)
        open(path, "w").write(text)

    def bare(self):
        """Middles of screens on which nothing stands out. Round the start and the Blight's halls that is as it should be: there one builds."""
        mark = (self.c == VOID) | (self.c == RAMP) | (self.c == RAIL)
        for q in self.guards:
            mark[int(q[2]) - 2:int(q[2]) + 3, int(q[1]) - 2:int(q[1]) + 3] = True
        for q in self.ore + self.more["enemy"]["halls"] + self.more["enemy"]["spines"]:
            mark[int(q[1]) - 1:int(q[1]) + 2, int(q[0]) - 1:int(q[0]) + 2] = True
        s = np.pad(mark.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        W, H = 30, 20
        n = s[H:, W:] - s[:-H, W:] - s[H:, :-W] + s[:-H, :-W]
        at = np.argwhere(n < 9)[:, ::-1] + [W // 2, H // 2]
        return at[np.array([min(math.hypot(x - q[0], y - q[1]) for q in self.starts) > 34 and min(math.hypot(x - q[0], y - q[1]) for q in self.more["enemy"]["halls"]) > 18 and all(math.hypot(x - q[0], y - q[1]) > 21 for q in self.open) for x, y in at], bool)] if len(at) else at

    def fill(self, name, kind="rock", keep=()):
        """Small islands for props where a screen would be empty, as far from everything as there is room."""
        spots = [q[1:] for q in self.guards] + self.expands + self.starts + self.more["enemy"]["halls"] + [w["from"] for w in self.more["waves"]]
        for i in range(60):
            at = self.bare()
            if not len(at):
                return
            room = ndimage.distance_transform_edt(np.pad(self.c != VOID, 1))[1:-1, 1:-1]
            room = np.minimum(room, 13) + self.rng.random(room.shape) * 3
            ok = [(room[y, x], x, y) for x, y in at if all(math.hypot(x - q[0], y - q[1]) > (17 if q in self.more["enemy"]["halls"] else 13) for q in spots) and all(math.hypot(x - a, y - b) > r for a, b, r in keep) and self.c[y, x] in (LOW, HIGH)]
            if not ok:
                print("    no room to fill", at[:3].tolist())
                return
            _, x, y = max(ok)
            x, y, rx, ry = int(x), int(y), self.rng.uniform(3.2, 5), self.rng.uniform(2.4, 3.6)
            self.blob(x, y, rx, ry, VOID)
            self.c[y - 1:y + 2, x - 2:x + 3] = VOID
            self.more["scenery"].append({**scene(f"{name} {i + 1}", kind, [x - 7, y - 6, x + 8, y + 7], "a few trees or stones, so that no screen is empty"), "quiet": True})

    def route(self, a, b, free):
        """The way from a to b over cells in `free`, as cells, or []."""
        keep = self.c
        self.c = np.where(free, LOW, VOID)
        far = self.way(b)
        self.c = keep
        x, y = int(a[0]), int(a[1])
        if not np.isfinite(far[y, x]):
            return [], math.inf
        out = [(x, y)]
        while far[y, x] > 0:
            x, y = min(((x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and (not (i and j) or free[y, x + i] and free[y + j, x])), key=lambda q: far[q[1], q[0]])
            out.append((x, y))
        return out, float(far[int(a[1]), int(a[0])])

    def measure(self, name):
        free = self.c != VOID
        free[0, :] = free[-1, :] = free[:, 0] = free[:, -1] = False   # Map.way goes round the world otherwise
        room = ndimage.distance_transform_edt(np.pad(free, 1))[1:-1, 1:-1]
        print(f"{name}: {free.sum()} cells to walk on, {free.mean():.2f} of the map")
        for what, a, b, low, high in self.roads:
            ways, shut = [], free.copy()
            lane = next((r for r in (11, 10, 9, 8, 7, 6, 5, 4, 3, 2) if self.route_wide(a, b, room, r)), 1)
            for _ in range(4):
                path, far = self.route(a, b, shut)
                if not path or ways and far > ways[0] * 1.9:
                    break
                ways.append(far)
                yy, xx = self.y, self.x
                for x, y in path[::3]: # another way is one that keeps off the first, but for both ends
                    if math.hypot(x - a[0], y - a[1]) > 26 and math.hypot(x - b[0], y - b[1]) > 26:
                        shut &= np.hypot(xx - x, yy - y) > 7
            s = ways[0] / ARCHER
            print(f"  {what}: {ways[0]:.0f} cells, {s:.0f} s; {len(ways)} ways ({', '.join(f'{w / ARCHER:.0f} s' for w in ways)}), the widest {lane * 2 - 1} wide at its narrowest")
            if not low <= s <= high:
                print(f"    NOT between {low} and {high} s")
        at = self.bare()
        print(f"  screens without a reason: {len(at)}", at[:: max(1, len(at) // 8)].tolist())
        free2 = (self.c == LOW) | (self.c == HIGH)
        t = np.pad(free2.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        W, H = 30, 24
        t = np.argwhere(t[H:, W:] - t[:-H, W:] - t[H:, :-W] + t[:-H, :-W] == W * H)[:, ::-1] + [15, 12]
        t = [q for q in t if all(math.hypot(q[0] - b[0], q[1] - b[1]) > 26 for b in self.starts + self.expands + self.more["enemy"]["halls"])]
        out = []
        for q in t:
            if all(math.hypot(q[0] - b[0], q[1] - b[1]) > 30 for b in out):
                out.append(q.tolist())
        print(f"  open places of 30x24 off the bases: {out}")
        home = ndimage.label(self.c == HIGH)[0]
        print(f"  high ground round the start: {(home == home[int(self.starts[0][1]), int(self.starts[0][0])]).sum()} cells")

    def route_wide(self, a, b, room, r):
        ok = (room >= r) | (np.hypot(self.x - a[0], self.y - a[1]) < 10) & (self.c != VOID) | (np.hypot(self.x - b[0], self.y - b[1]) < 10) & (self.c != VOID)
        lab = ndimage.label(ok)[0]
        return lab[int(a[1]), int(a[0])] == lab[int(b[1]), int(b[0])] > 0

    def draw(self, name, k=6):
        im = picture(json.loads(json.dumps({"rows": ["".join(map(str, r)) for r in self.c], "ore": self.ore, "vents": self.vents, "starts": self.starts, "expands": self.expands, **self.more})), self.guards, k, self.roads)
        os.makedirs(f"{HERE}/docs/images/maps", exist_ok=True)
        im.save(f"{HERE}/docs/images/maps/{name}-plan.jpg", quality=82, optimize=True)


def roomy(a, b, room):
    """The way from cell a to cell b that armies would be drawn on: short, but rather in the middle than along a wall."""
    a, b = (int(a[0]), int(a[1])), (int(b[0]), int(b[1]))
    dear = 1 + 2.5 * np.clip(1 - room / 8, 0, 1)
    far, came, todo = {a: 0.0}, {}, [(0.0, a)]
    while todo:
        d, q = heapq.heappop(todo)
        if q == b:
            out = [q]
            while q != a:
                q = came[q]
                out.append(q)
            return out[::-1]
        if d > far[q]:
            continue
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                x, y = q[0] + i, q[1] + j
                if (i or j) and 0 <= x < N and 0 <= y < N and room[y, x] > 1 and room[q[1], x] > 0 and room[y, q[0]] > 0:
                    k = d + math.hypot(i, j) * dear[y, x]
                    if k < far.get((x, y), math.inf):
                        far[(x, y)], came[(x, y)] = k, q
                        heapq.heappush(todo, (k, (x, y)))
    return []


def thin(line, slack=1.3):
    """A line of cells with as few points as keep within `slack` of it."""
    if len(line) < 3:
        return line
    (ax, ay), (bx, by) = line[0], line[-1]
    d = math.hypot(bx - ax, by - ay) or 1e-9
    off = [abs((x - ax) * (by - ay) - (y - ay) * (bx - ax)) / d if d > 1e-6 else math.hypot(x - ax, y - ay) for x, y in line]
    i = int(np.argmax(off))
    return [line[0], line[-1]] if off[i] <= slack else thin(line[:i + 1], slack)[:-1] + thin(line[i:], slack)


def boxes(rock, least=5, most=24):
    """Boxes of rock, the largest first, that do not overlap: [x0, y0, x1, y1]."""
    rock, out = rock.copy(), []
    while len(out) < 120:
        best, up = (0,), np.zeros(rock.shape[1], int)
        for y in range(rock.shape[0]):
            up = np.where(rock[y], np.minimum(up + 1, most), 0)
            for x in np.flatnonzero(up >= least):
                low = up[x]
                for k in range(x, max(x - most, -1), -1):
                    low = min(low, up[k])
                    if low < least:
                        break
                    w = x - k + 1
                    if w >= least and w * low > best[0]:
                        best = (int(w * low), int(k), int(y - low + 1), int(x + 1), int(y + 1))
        if not best[0]:
            break
        _, x0, y0, x1, y1 = best
        rock[y0:y1, x0:x1] = False
        out.append([x0, y0, x1, y1])
    return out


def picture(m, guards, k, roads=(), frame=True):
    cells = np.array([[int(c) for c in r] for r in m["rows"]])
    big = np.kron(cells, np.ones((k, k), int))
    img = COLORS[big]
    for s in m["scenery"]:
        x0, y0, x1, y1 = [int(max(v, 0) * k) for v in s["box"]]
        part = img[y0:y1, x0:x1]
        part[big[y0:y1, x0:x1] == VOID] = TINTS[s["kind"]]
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    f, small = ImageFont.load_default(20), ImageFont.load_default(14)

    def dot(q, r, c):
        d.ellipse([(q[0] - r) * k, (q[1] - r) * k, (q[0] + r) * k, (q[1] + r) * k], fill=c, outline="black")

    def tag(q, t, font=small, c="white"):
        d.text((q[0] * k, q[1] * k), t, fill=c, font=font, anchor="mm", stroke_width=3, stroke_fill="black")
    for q in m["ore"]: dot(q, 0.8, "#4aa3e8")
    for q in m["vents"]: dot(q, 1.2, "#5fd08a")
    for q in m["enemy"]["halls"]: dot(q, 3, "#d8402f"); tag([q[0], q[1] + 5], "Blight", f, "#ff9080")
    for q in m["enemy"]["spines"] + m["enemy"]["spores"]: dot(q, 1, "#d8402f")
    for q in guards: dot(q[1:], 1.8, GUARDS[q[0]])
    for l in m.get("lanes", []): d.line([(x * k, y * k) for x, y in l["line"]], fill="#f4e6b0", width=max(2, k // 2))
    for q in m.get("places", []):
        if q["kind"] in ("crossroads", "bridge", "objective"):
            d.ellipse([(q["at"][0] - q["r"]) * k, (q["at"][1] - q["r"]) * k, (q["at"][0] + q["r"]) * k, (q["at"][1] + q["r"]) * k], outline="#ff60d0", width=2)
            if k > 5: tag(q["at"], q["name"], small, "#ffb0e8")
    for t in m.get("tracks", []): d.line([t[0][0] * k, t[0][1] * k, t[1][0] * k, t[1][1] * k], fill="#e0a060", width=3)
    for s in m["scenery"]:
        if not s.get("quiet"):
            tag([(s["box"][0] + s["box"][2]) / 2, (s["box"][1] + s["box"][3]) / 2], s["name"], small, "#ffd9a0")
    for i, q in enumerate(m["starts"]): dot(q, 2.5, ("#2f7ff0", "#ffffff")[i]); tag([q[0], q[1] + 4.5], ("start", "second start")[i], f)
    for i, q in enumerate(m["expands"]): dot(q, 2, "#ffffff"); tag([q[0], q[1] + 4], f"expansion {i + 1}")
    if frame:
        q = screen(*m["starts"][0])
        d.line([(x * k, y * k) for x, y in q + q[:1]], fill="white", width=3)
        tag([m["starts"][0][0], q[2][1] + 2], "one screen", small)
    return im


def moor():
    """A ridge in the west with the start on it, a river from north to south with a lake in the middle, and the Blight in the far corner."""
    m = Wide(212)
    m.poly([(66, 9), (150, 7), (226, 10), (233, 60), (232, 150), (230, 224), (190, 232), (110, 229), (40, 231), (11, 222), (8, 150), (14, 124), (60, 118), (64, 70)], LOW, 0.9)
    m.poly([(8, 16), (24, 8), (54, 9), (66, 20), (65, 36), (72, 43), (70, 51), (61, 57), (62, 65), (73, 73), (71, 82), (62, 88), (69, 100), (58, 116), (18, 117), (7, 100), (9, 70)], HIGH, 0.8)   # the ridge
    # water
    m.path([(118, -4), (113, 22), (123, 46), (115, 70), (120, 92)], 5, VOID, 0.6)
    m.blob(124, 112, 33, 23, VOID)
    m.path([(128, 132), (138, 156), (129, 182), (139, 206), (134, 244)], 5.5, VOID, 0.6)
    # over it
    m.path([(96, 38), (142, 38)], 8, LOW, 0.3)                       # the north bridge
    m.path([(84, 114), (112, 107), (128, 114), (166, 110)], 7.5, LOW, 0.35)   # the causeway
    m.blob(122, 110, 13, 9, LOW)                                     # the isle
    m.path([(112, 169), (156, 169)], 9, LOW, 0.3)                    # the ford
    m.path([(112, 213), (158, 211)], 7, LOW, 0.3)                    # the lower bridge
    # where nobody settles: ruins with room round them
    m.blob(27, 94, 9, 6, VOID); m.blob(23, 208, 8, 6, VOID); m.blob(222, 92, 6, 6, VOID)
    # what stands in the fields
    m.blob(92, 65, 9, 7, VOID)
    m.blob(150, 20, 13, 7, VOID)
    m.blob(186, 116, 15, 11, VOID)
    m.blob(38, 158, 17, 9, VOID)
    m.blob(155, 191, 7, 9, VOID)
    m.blob(24, 68, 9, 5, VOID)
    m.poly([(172, 16), (210, 12), (222, 30), (220, 58), (196, 66), (172, 56), (166, 34)], HIGH, 0.7)      # the barrow
    m.poly([(54, 186), (84, 183), (91, 200), (70, 211), (51, 203)], HIGH, 0.7)                            # gallows hill
    m.poly([(136, 55), (160, 54), (165, 62), (163, 78), (140, 80), (133, 70)], HIGH, 0.7)                 # the drowned wood's terrace
    m.poly([(91, 145), (121, 143), (126, 155), (117, 161), (91, 160)], HIGH, 0.6)                          # the cairn's bluff over the ford
    m.poly([(152, 123), (177, 125), (176, 146), (154, 145)], HIGH, 0.6)                                    # the heath's bluff, its back to the ring
    # the Blight's ring, and its heart on high ground
    for w in ([(160, 146), (176, 152)], [(194, 152), (216, 147)], [(160, 146), (167, 170)]):
        m.path(w, 3.5, VOID, 0.8)
    m.poly([(190, 184), (226, 180), (231, 224), (196, 227), (186, 206)], HIGH, 0.7)
    m.border(4)
    m.part()
    for r in ((84, 30, 64, 30, 6), (86, 98, 66, 98, 6), (34, 134, 34, 113, 6), (150, 42, 172, 42, 7), (196, 84, 196, 62, 7), (108, 196, 87, 195, 5.5), (40, 190, 57, 195, 5.5), (172, 194, 192, 196, 6), (170, 222, 192, 218, 6), (208, 164, 208, 186, 7), (148, 92, 148, 77, 6), (178, 70, 161, 70, 6), (98, 131, 98, 147, 6), (105, 176, 105, 158, 6), (138, 133, 155, 133, 5.5), (192, 136, 174, 136, 6)):
        m.ramp(*r)
    m.blob(144, 62, 6, 4, VOID); m.blob(198, 29, 9, 5, VOID); m.blob(110, 153, 5, 3.5, VOID)
    m.base(28, 36, "w", True)
    m.base(92, 19, "n"); m.base(73, 141, "s")
    m.part()
    for q in (("bull", 46, 56), ("bull", 50, 88), ("bull", 78, 50), ("bull", 50, 134), ("hexer", 102, 48), ("hexer", 92, 86), ("hexer", 56, 148),
              ("brothers", 122, 110), ("brothers", 84, 126), ("brothers", 184, 46), ("bull", 20, 186), ("hexer", 70, 197), ("brothers", 168, 88), ("hexer", 110, 220)):
        m.camp(*q)
    m.more = {"waves": [{"from": [226, 130], "to": 0}, {"from": [150, 224], "to": 0}, {"from": [160, 10], "to": 0}],
              "camps": [[160, 88, .8], [184, 46, 1.2], [122, 110, 1.2], [110, 182, 1.0], [70, 197, 1.0]],
              "objectives": [[122, 110], [194, 46], [130, 169], [70, 197]],
              "enemy": {"halls": [[212, 206], [210, 120]], "spines": [[184, 158], [204, 172], [180, 206], [200, 100], [178, 136]], "spores": [[222, 190], [216, 128]]},
              "sights": [
                  sight("the north bridge", 119, 42, "armies meet on the bridge over the river", True),
                  sight("the isle", 122, 112, "a fight on the green isle, water on both sides", True),
                  sight("the cairn's bluff", 105, 158, "attack up the ramp over the ford", True),
                  sight("the upper base", 30, 38, "a base at work on the ridge"),
                  sight("the ridge road", 50, 92, "the ridge between its chapel and the cliff"),
                  sight("the drowned wood", 150, 74, "a terrace of dead trees"),
                  sight("the barrow", 194, 48, "the king's grave under its stones"),
                  sight("the ford", 133, 170, "shallow water over flat stones"),
                  sight("gallows hill", 70, 197, "a bare hill over bog and mere"),
                  sight("the gate of the ring", 184, 158, "where the Blight's land begins"),
                  sight("the heart of the Blight", 208, 202, "its great hall")], "scenery": [
                  scene("the river", "water", [104, 0, 134, 88], "comes down from the north under one bridge"),
                  scene("the lake", "water", [88, 86, 160, 136], "a causeway over an isle"),
                  scene("the lower river", "water", [118, 136, 146, 240], "a wide ford, then a bridge"),
                  scene("the black pool", "water", [168, 102, 204, 130], "reeds, mist, lights"),
                  scene("the bog", "water", [18, 146, 58, 170], "peat, dead wood"),
                  scene("the mill", "ruin", [80, 55, 104, 75], "burnt out, its wheel still stands"),
                  scene("the fallen abbey", "ruin", [134, 11, 166, 29], "arches, a broken tower"),
                  scene("the drowned wood", "rock", [134, 55, 154, 69], "bare old trees"),
                  scene("the cairn", "ruin", [102, 147, 118, 159], "a heap of graves with one great tree"),
                  scene("the dead forest", "rock", [146, 179, 164, 203], "bare old trees, roots"),
                  scene("standing stones", "ruin", [12, 61, 35, 75], "a stone ring on the saddle of the ridge"),
                  scene("the ridge chapel", "ruin", [16, 86, 38, 103], "walls to the knee and a bell that fell"),
                  scene("the king's stones", "ruin", [187, 22, 209, 37], "tall stones over the barrow"),
                  scene("the ferryman's house", "ruin", [13, 200, 33, 217], "half in the mud, boats beside it"),
                  scene("the leaning tower", "ruin", [214, 84, 232, 101], "a watchtower that gives way to the east"),
                  scene("the southern mere", "water", [0, 226, 240, 240], "the land ends in water")]}
    m.nooks("ridge", "rock", (50, 15, 9, 7), (11, 24, 6, 6), (11, 54, 7, 8), (68, 46, 6, 6), (11, 80, 7, 7), (68, 77, 6, 6), (13, 110, 7, 6), (52, 110, 9, 6))
    m.nooks("field", "rock", (70, 126, 9, 6), (163, 130, 7, 6), (184, 168, 8, 6), (209, 47, 7, 6))
    m.tell("grove", [("the bridge road", [(40, 34), (74, 30), (119, 38), (134, 38), (147, 42), (182, 44)]),
            ("the ridge road", [(40, 36), (46, 66), (50, 96), (88, 98), (94, 112)]),
            ("the mill road", [(92, 36), (78, 60), (82, 84), (92, 100)]),
            ("the causeway", [(90, 114), (122, 110), (160, 110)]),
            ("the bog road", [(36, 104), (34, 137), (62, 156), (30, 180), (36, 190)]),
            ("the ford road", [(94, 116), (98, 128), (100, 152), (106, 172), (118, 170), (156, 169), (186, 158)]),
            ("the mere road", [(62, 158), (78, 174), (114, 186), (120, 211), (152, 211), (168, 221), (194, 218), (208, 210)]),
            ("the terrace road", [(132, 42), (128, 60), (128, 80)]), ("the drowned road", [(162, 110), (152, 94), (150, 76), (160, 70), (180, 70), (181, 88)]),
            ("the east road", [(160, 110), (176, 92), (196, 88), (222, 110), (224, 140), (208, 160), (208, 190), (208, 202)])],
           [("the north bridge", "bridge", 119, 38, 9, "an old stone bridge, broad enough for a wagon train, one rail gone"),
            ("the isle", "objective", 122, 110, 10, "a green isle in the lake with the floor of a temple that sank"),
            ("the causeway's west end", "bridge", 92, 113, 6, "two posts with dead lanterns where the stones go into the lake"),
            ("the causeway's east end", "bridge", 160, 110, 6, "the same posts, torn out"),
            ("the ford", "bridge", 133, 169, 9, "shallow water over flat stones, ruts on both sides"),
            ("the lower bridge", "bridge", 135, 211, 7, "planks on piles, mended many times"),
            ("the mill cross", "crossroads", 88, 46, 7, "the road from the ridge parts here for the bridge and the mill"),
            ("the lake cross", "crossroads", 94, 106, 7, "ridge road, mill road and causeway meet at a stone with three names"),
            ("the bog cross", "crossroads", 62, 158, 6, "a signpost that leans, one arm to the mere, one to the hill"),
            ("the heath cross", "crossroads", 174, 94, 7, "where the barrow's road comes down, first violet growth in the cracks"),
            ("the barrow", "objective", 194, 46, 10, "a king's grave under turf, its door to the south"),
            ("the drowned wood", "objective", 152, 73, 8, "a terrace of dead trees between the bridge and the lake, open to the south"),
            ("the cairn's bluff", "objective", 103, 153, 6, "high ground over the ford, a heap of graves at its edge"),
            ("the heath's bluff", "objective", 168, 138, 7, "a shelf under the ring's rock: who holds it sees the causeway and the gate"),
            ("gallows hill", "objective", 70, 197, 8, "a bare hill with a view over the bog and the mere"),
            ("the gate of the ring", "crossroads", 184, 156, 8, "the gap in the Blight's rock, everything beyond it is sick"),
            ("the heart of the Blight", "objective", 208, 204, 14, "its great hall on high ground, ground that breathes"),
            ("the abbey's yard", "ruin", 148, 31, 7, "graves and a broken arch beside the bridge road")])
    s, heart = m.starts[0], [212, 206]
    m.roads = [["first camp", s, [46, 56], 3, 12], ["to the first expansion", s, [92, 24], 15, 28], ["to the second expansion", s, [73, 136], 30, 50], ["to the north bridge", s, [119, 38], 25, 35], ["to the isle", s, [122, 110], 25, 45], ["to the barrow", s, [194, 46], 40, 65],
               ["to the ford", s, [134, 169], 50, 75], ["to the eastern hall", s, [210, 120], 60, 85], ["to the Blight's heart", s, heart, 70, 100]]
    m.save_wide("moor")


def foundry():
    """Straight edges: a plateau of works with the start, a long yard with a track below it, a chasm right across, and the great yard beyond."""
    m = Wide(101)
    q = 0.22
    m.poly([(6, 56), (172, 56), (172, 74), (234, 74), (234, 126), (6, 124)], LOW, q)                # the upper yard
    m.poly([(116, 8), (172, 8), (172, 64), (116, 64)], LOW, q)                                      # the coke dock
    m.poly([(168, 12), (234, 12), (234, 100), (168, 100)], LOW, q)                                  # round the casting floor
    m.poly([(6, 156), (234, 156), (234, 232), (6, 232)], LOW, q)                                    # the great yard
    for x0, x1 in ((28, 46), (104, 124), (196, 212)):                                               # three bridges, a catwalk
        m.poly([(x0, 120), (x1, 120), (x1, 160), (x0, 160)], LOW, 0.15)
    m.poly([(160, 120), (168, 120), (168, 160), (160, 160)], LOW, 0.1)
    m.poly([(8, 8), (106, 8), (112, 14), (112, 50), (100, 60), (78, 60), (72, 54), (58, 66), (16, 66), (8, 58)], HIGH, q)
    m.poly([(184, 26), (226, 26), (226, 66), (216, 74), (190, 74), (184, 68)], HIGH, q)             # the casting floor
    m.poly([(56, 150), (92, 150), (92, 162), (86, 167), (56, 167)], HIGH, q)                        # the loading stage
    m.poly([(124, 66), (156, 66), (156, 88), (124, 88)], HIGH, q)                                   # the weighing platform
    m.poly([(62, 108), (96, 108), (96, 125), (62, 125)], HIGH, q)                                   # the chasm's terrace
    m.poly([(122, 206), (154, 206), (154, 234), (122, 234)], HIGH, q)                               # the slag bank
    m.poly([(184, 192), (234, 192), (234, 234), (190, 234), (184, 226)], HIGH, q)                   # the heart
    for b in (((57, 8), (65, 8), (65, 32), (57, 32)), ((60, 84), (76, 84), (76, 92), (60, 92)), ((134, 158), (160, 158), (160, 168), (134, 168)), ((82, 198), (110, 198), (110, 234), (82, 234)),
              ((130, 222), (148, 222), (148, 234), (130, 234)), ((30, 192), (46, 192), (46, 200), (30, 200)), ((140, 38), (152, 38), (152, 47), (140, 47)), ((10, 162), (18, 162), (18, 170), (10, 170)), ((80, 18), (98, 18), (98, 29), (80, 29)), ((196, 31), (216, 31), (216, 41), (196, 41)), ((12, 212), (28, 212), (28, 224), (12, 224)), ((218, 108), (230, 108), (230, 120), (218, 120))):
        m.poly(list(b), VOID, q)
    m.border(4)
    m.part()
    for r in ((40, 84, 40, 64, 6.5), (92, 78, 92, 58, 6), (128, 30, 110, 30, 6), (164, 52, 186, 52, 6), (206, 92, 206, 72, 7), (48, 160, 62, 158, 4.5), (100, 160, 86, 158, 4.5), (164, 214, 186, 214, 7), (208, 184, 208, 198, 7), (106, 77, 126, 77, 6), (174, 77, 154, 77, 6), (48, 116, 64, 116, 5.5), (110, 116, 94, 116, 5.5), (138, 190, 138, 208, 6)):
        m.ramp(*r)
    m.base(28, 32, "w", True)
    m.base(17, 82, "w"); m.base(146, 20, "n")
    tracks = [[[239, 100.5], [1, 100.5]], [[239, 180.5], [1, 180.5]]]
    for t in tracks:
        m.path([(-4, t[0][1]), (244, t[0][1])], 3, LOW, 0.1)
    m.part()
    for t in tracks:
        m.rail([(0, t[0][1]), (240, t[0][1])])
    for g in (("bull", 50, 48), ("bull", 74, 46), ("bull", 22, 108), ("bull", 152, 112), ("hexer", 72, 72), ("hexer", 126, 52), ("hexer", 140, 82),
              ("brothers", 74, 156), ("brothers", 198, 56), ("brothers", 204, 140), ("bull", 62, 218), ("hexer", 20, 200), ("brothers", 138, 214), ("hexer", 178, 20)):
        m.camp(*g)
    m.more = {"tracks": tracks,
              "waves": [{"from": [228, 92], "to": 0}, {"from": [118, 200], "to": 0}, {"from": [14, 188], "to": 0}, {"from": [226, 18], "to": 0}],
              "camps": [[114, 140, 1.0], [37, 138, .8], [200, 60, 1.4], [140, 186, 1.0], [74, 158, 1.0], [170, 200, 1.6]],
              "objectives": [[114, 140], [74, 158], [204, 140], [140, 90]],
              "enemy": {"halls": [[212, 214], [58, 200]], "spines": [[174, 200], [195, 186], [114, 170], [66, 190], [42, 166]], "spores": [[204, 204], [52, 206], [120, 168]]},
              "sights": [
                  sight("the middle bridge", 114, 140, "two armies meet on a bridge over the chasm", True),
                  sight("the middle crossing", 112, 102, "a fight across the upper track", True),
                  sight("the casting floor", 200, 62, "attack up the wide ramp, furnaces behind", True),
                  sight("the first base", 30, 34, "a base at work, ore to the west"),
                  sight("the western crossing", 40, 98, "planks between the rails"),
                  sight("the weighing platform", 140, 80, "high ground over the upper track"),
                  sight("the chasm's terrace", 79, 113, "the drop at its back"),
                  sight("the loading stage", 74, 160, "a raised stage over the great yard"),
                  sight("the lower crossing", 116, 180, "rails sunk in slag"),
                  sight("the slag bank", 138, 214, "a bank of old slag"),
                  sight("the heart of the Blight", 210, 208, "its great hall")], "scenery": [
                  scene("great chasm", "chasm", [0, 122, 240, 158], "falls away right across the map; pipes and girders reach over"),
                  scene("steelworks", "ruin", [80, 196, 112, 240], "blast furnaces, chimneys, glowing windows"),
                  scene("crane yard", "ruin", [132, 156, 162, 170], "gantry cranes, stacked containers"),
                  scene("the stack", "ruin", [55, 4, 67, 34], "one great chimney on the plateau"),
                  scene("slag heap", "rock", [128, 220, 150, 236], "slag, still glowing in its cracks"),
                  scene("the wreck", "ruin", [58, 82, 78, 94], "a derailed engine"),
                  scene("the coke ovens", "ruin", [138, 36, 154, 49], "a row of ovens, two still burn"),
                  scene("the pump house", "ruin", [8, 160, 20, 172], "pipes go down into the chasm"),
                  scene("the western sheds", "ruin", [28, 190, 48, 202], "roofs fallen in"),
                  scene("north works", "ruin", [0, 0, 240, 8], "sheds and pipes along the whole edge"),
                  scene("the drawing office", "ruin", [78, 16, 100, 31], "windows broken, plans on the floor"),
                  scene("the furnaces", "ruin", [194, 29, 218, 43], "three in a row, one still hot"),
                  scene("the boiler house", "ruin", [10, 210, 30, 226], "a boiler that burst"),
                  scene("the signal tower", "ruin", [216, 106, 232, 122], "its lamps still change"),
                  scene("south pit", "chasm", [0, 228, 240, 240], "the great yard ends at a pit")]}
    m.blob(213, 52, 4, 2.6, VOID)
    m.more["scenery"].append({**scene("the cold ladle", "ruin", [206, 47, 220, 57], "tipped over where it was let go"), "quiet": True})
    m.nooks("plateau", "ruin", (13, 14, 8, 8), (48, 13, 8, 7), (10, 45, 6, 6), (12, 56, 8, 7), (108, 47, 7, 8), (72, 12, 7, 7))
    m.nooks("yard", "ruin", (52, 74, 9, 6), (140, 70, 9, 6), (150, 30, 6, 5), (83, 89, 6, 5), (176, 92, 8, 5), (79, 120, 12, 7), (140, 120, 10, 6), (182, 120, 8, 6), (20, 150, 8, 8), (182, 164, 9, 7), (31, 112, 6, 6))
    m.tell("pile", [
        ("the works road", [(40, 36), (40, 60), (40, 90), (46, 110), (37, 124), (37, 158), (44, 174), (52, 190)]),
        ("the plateau", [(42, 40), (70, 42), (104, 30), (132, 30), (122, 60), (114, 92)]),
        ("the upper yard", [(20, 92), (56, 94), (114, 92), (164, 92), (206, 96), (224, 92)]),
        ("the middle bridge", [(92, 54), (92, 82), (108, 108), (114, 124), (114, 158), (116, 176)]),
        ("the eastern bridge", [(206, 76), (206, 96), (204, 124), (204, 158), (208, 176), (208, 200), (210, 208)]),
        ("the casting road", [(130, 56), (164, 52), (190, 52), (204, 62), (206, 92)]),
        ("the lower yard", [(20, 186), (62, 186), (118, 188), (160, 200), (160, 214), (190, 214), (206, 212)])],
        [("the middle bridge", "bridge", 114, 140, 10, "iron plates over the chasm, wide enough for two wagons, warm air from below"),
         ("the western bridge", "bridge", 37, 140, 9, "brick arches, the railing gone on one side"),
         ("the eastern bridge", "bridge", 204, 140, 8, "a bridge of girders with a pipe along it"),
         ("the catwalk", "bridge", 164, 140, 4, "a narrow way of gratings, for who knows it"),
         ("the western crossing", "crossroads", 40, 100, 7, "planks between the rails, a dead signal beside them"),
         ("the middle crossing", "crossroads", 110, 100, 7, "the widest crossing, black with oil"),
         ("the eastern crossing", "crossroads", 206, 100, 7, "the last crossing before the tunnel"),
         ("the lower crossing", "crossroads", 116, 180, 7, "rails sunk in slag, footprints of the Blight"),
         ("the casting floor", "objective", 200, 60, 10, "a high floor with moulds still in the sand, furnaces behind"),
         ("the loading stage", "objective", 74, 158, 9, "a raised stage over the lower track, cranes without loads"),
         ("the coke dock", "crossroads", 130, 62, 7, "heaps of coke, carts left where they stood"),
         ("the heart of the Blight", "objective", 210, 212, 14, "its great hall where the works' office was"),
         ("the weighing platform", "objective", 140, 80, 8, "high ground over the upper track, its great scale still hangs"),
         ("the chasm's terrace", "objective", 79, 113, 7, "a terrace between two bridges, the drop at its back"),
         ("the slag bank", "objective", 138, 214, 8, "a bank of old slag over the lower track, one way up"),
         ("the western den", "objective", 58, 200, 9, "a hall of the Blight between broken sheds")])
    s = m.starts[0]
    m.roads = [["first camp", s, [50, 48], 3, 12], ["to the first expansion", s, [22, 82], 15, 28], ["to the second expansion", s, [146, 26], 30, 50], ["to the upper track", s, [56, 96], 20, 35], ["to the middle bridge", s, [114, 140], 35, 60], ["to the casting floor", s, [200, 60], 50, 75],
               ["to the lower track", s, [114, 176], 50, 70], ["to the western hall", s, [58, 200], 50, 75], ["to the Blight's heart", s, [212, 214], 70, 105]]
    m.save_wide("foundry")


def mesa():
    """Rock with canyons in it: the start on a great mesa in the north west, three ways down, a temple where all meet, a dry river beyond."""
    m = Wide(307)
    q = 0.8
    m.blob(26, 104, 17, 15); m.blob(158, 30, 22, 20); m.blob(210, 32, 22, 19); m.blob(28, 206, 20, 17); m.blob(208, 126, 23, 18); m.blob(76, 203, 24, 16)
    m.blob(29, 92, 14, 9); m.blob(93, 88, 10, 12); m.blob(147, 86, 11, 12); m.blob(209, 84, 9, 14); m.path([(28, 78), (22, 112), (36, 146), (24, 178), (28, 206)], 9.5)                             # the western canyon
    m.path([(158, 36), (206, 40), (212, 66), (204, 92), (214, 124), (206, 156)], 9.5)               # the eastern
    m.path([(94, 72), (88, 92), (98, 110), (100, 126)], 9)                                          # the slot
    m.path([(152, 44), (146, 72), (152, 94), (144, 120)], 9)                                        # the second slot
    m.poly([(82, 122), (106, 112), (140, 112), (164, 122), (170, 150), (154, 176), (96, 177), (78, 152)], LOW, 0.9) # the temple's basin
    m.path([(36, 142), (84, 140)], 8.5); m.path([(212, 128), (164, 138)], 8.5)
    m.path([(22, 212), (70, 202), (120, 212), (176, 204)], 11.5)                                    # the dry river
    m.path([(104, 170), (96, 204)], 8.5); m.path([(148, 170), (156, 204)], 8.5)
    m.poly([(10, 13), (58, 7), (114, 9), (124, 26), (116, 48), (84, 56), (70, 64), (40, 68), (13, 60)], HIGH, q)   # the great mesa
    m.poly([(48, 86), (72, 82), (78, 100), (72, 126), (50, 126)], HIGH, 0.7)                        # the western shelf
    m.poly([(164, 62), (196, 58), (194, 92), (188, 112), (168, 110)], HIGH, 0.7)                    # the eastern shelf
    m.poly([(186, 176), (230, 172), (232, 224), (190, 227), (184, 204)], HIGH, 0.7)                 # the heart
    m.blob(124, 130, 13, 6.5, VOID)                                                                 # the temple
    m.blob(62, 20, 7, 8, VOID)
    m.blob(94, 26, 9, 6, VOID); m.blob(180, 73, 7, 5, VOID); m.blob(22, 208, 7, 6, VOID); m.blob(218, 26, 8, 6, VOID)
    m.blob(122, 212, 7, 4, VOID)
    m.border(4)
    m.part()
    for r in ((28, 86, 28, 64, 6.5), (94, 76, 94, 52, 6.5), (140, 32, 118, 30, 6.5), (34, 104, 52, 104, 5.5), (85, 98, 71, 98, 6), (156, 86, 170, 86, 6), (203, 88, 189, 86, 6), (168, 204, 188, 204, 7), (206, 156, 206, 178, 7)):
        m.ramp(*r)
    m.base(32, 34, "w", True)
    m.base(22, 108, "w"); m.base(162, 24, "n")
    m.part()
    for g in (("bull", 54, 50), ("bull", 74, 46), ("bull", 24, 130), ("bull", 148, 52), ("hexer", 62, 108), ("hexer", 92, 94), ("hexer", 148, 72),
              ("brothers", 102, 128), ("brothers", 60, 141), ("brothers", 180, 98), ("bull", 24, 176), ("hexer", 50, 206), ("brothers", 212, 102), ("hexer", 210, 60)):
        m.camp(*g)
    m.more = {"waves": [{"from": [92, 212], "to": 0}, {"from": [224, 36], "to": 0}, {"from": [176, 206], "to": 0}],
              "camps": [[92, 94, .8], [62, 104, 1.0], [60, 141, 1.0], [190, 132, 1.0], [122, 160, 1.6], [150, 130, 1.2]],
              "objectives": [[122, 156], [62, 104], [120, 200], [180, 92]],
              "enemy": {"halls": [[212, 202], [146, 208]], "spines": [[204, 162], [164, 199], [128, 200], [150, 178], [218, 136]], "spores": [[200, 194], [138, 202], [160, 150]]},
              "sights": [
                  sight("the temple's front", 123, 156, "a great fight before the temple steps", True),
                  sight("the eastern gate", 207, 127, "two pillars, room for two armies", True),
                  sight("the river's bend", 77, 203, "a fight in the dry river", True),
                  sight("the first base", 34, 36, "a base at work"),
                  sight("the western canyon", 27, 120, "strata on both sides, late sun"),
                  sight("the slot", 92, 94, "a narrow canyon in deep shade"),
                  sight("the western shelf", 62, 104, "a shelf with a look into two canyons"),
                  sight("the eastern shelf", 180, 94, "an old camp of who cut the tombs"),
                  sight("the canyon's bend", 36, 142, "the way to the basin goes off here"),
                  sight("the river's den", 146, 208, "a hall of the Blight in the dry bed"),
                  sight("the heart of the Blight", 210, 200, "its great hall on a red mesa")], "scenery": [
                  scene("the old temple", "ruin", [108, 121, 140, 140], "steps, columns, a broken roof; the heart of the map"),
                  scene("the spire", "rock", [53, 8, 71, 30], "a needle of rock on the mesa"),
                  scene("the western wall", "rock", [38, 66, 82, 84], "strata, arches"),
                  scene("the slot's walls", "rock", [100, 54, 140, 112], "the highest cliffs of the map"),
                  scene("the hanging tombs", "ruin", [40, 152, 88, 192], "doors cut into the rock"),
                  scene("the eastern mesas", "rock", [168, 144, 198, 174], "steps of rock, dead trees"),
                  scene("the river rocks", "rock", [113, 206, 131, 218], "stones in the river's bed"),
                  scene("the watch stones", "ruin", [84, 18, 104, 34], "a ring of cut stone on the mesa"),
                  scene("the quarry", "ruin", [172, 66, 188, 80], "blocks half cut out of the rock"),
                  scene("the last well", "ruin", [13, 200, 31, 216], "a well with steps down into it"),
                  scene("the eastern tomb", "ruin", [208, 18, 228, 34], "a tomb with its door open"),
                  scene("the abyss", "chasm", [0, 222, 240, 240], "south of the river the land ends")]}
    m.nooks("mesa", "rock", (17, 54, 8, 7), (46, 13, 8, 7), (78, 14, 8, 7), (60, 58, 9, 6), (112, 42, 7, 7), (114, 16, 7, 6))
    m.nooks("canyon", "rock", (14, 94, 7, 8), (44, 152, 8, 6), (162, 164, 7, 6), (190, 116, 6, 6), (60, 214, 8, 6), (170, 38, 8, 6), (88, 166, 7, 7))
    m.tell("stones", [
        ("the western canyon", [(38, 42), (28, 62), (28, 92), (26, 118), (36, 146), (26, 176), (32, 204)]),
        ("the slot", [(44, 40), (94, 50), (92, 82), (96, 106), (100, 122), (108, 124)]),
        ("the eastern way", [(96, 38), (120, 30), (146, 34), (182, 36), (210, 48), (208, 80), (210, 112), (210, 140), (206, 156), (206, 182), (208, 194)]),
        ("the second slot", [(148, 38), (146, 72), (150, 98), (144, 122)]),
        ("the basin", [(36, 142), (70, 140), (96, 146), (122, 154), (152, 144), (180, 136), (208, 128)]),
        ("the western steps", [(104, 164), (98, 186), (96, 202)]),
        ("the eastern steps", [(146, 164), (151, 186), (156, 202)]),
        ("the dry river", [(36, 210), (70, 202), (118, 204), (160, 205), (192, 204), (204, 200)]),
        ("the western shelf", [(28, 104), (56, 104), (72, 98), (90, 98)]),
        ("the eastern shelf", [(150, 86), (176, 88), (206, 88)])],
        [("the temple's front", "objective", 123, 156, 17, "a great open court, worn steps and a paved court, the sun on them in the evening"),
         ("the temple's north yard", "crossroads", 104, 124, 7, "where the slot opens into the basin, fallen columns"),
         ("the second yard", "crossroads", 144, 124, 7, "the same on the other side, half under sand"),
         ("the western shelf", "objective", 62, 104, 9, "a high shelf with a look into two canyons"),
         ("the eastern shelf", "objective", 180, 94, 9, "an old camp of who cut the tombs"),
         ("the canyon's bend", "crossroads", 36, 142, 7, "strata on both sides, the way to the basin goes off here"),
         ("the eastern gate", "crossroads", 207, 127, 16, "two pillars cut out of the rock, one fallen"),
         ("the river's bend", "crossroads", 77, 203, 16, "a wide bed of sand with room for two armies"),
         ("the western landing", "crossroads", 96, 200, 7, "stairs end in the river's sand"),
         ("the eastern landing", "crossroads", 156, 200, 7, "the same stairs, with the Blight's growth on them"),
         ("the river's den", "objective", 146, 208, 8, "a hall of the Blight in the dry bed"),
         ("the heart of the Blight", "objective", 210, 200, 14, "its great hall on a red mesa of its own")])
    s = m.starts[0]
    m.roads = [["first camp", s, [54, 50], 3, 12], ["to the first expansion", s, [28, 108], 15, 30], ["to the second expansion", s, [162, 30], 30, 50], ["to the western shelf", s, [62, 104], 25, 40], ["to the temple", s, [104, 124], 40, 60], ["to the eastern shelf", s, [180, 92], 55, 75],
               ["to the dry river", s, [96, 200], 55, 80], ["to the river's hall", s, [146, 208], 65, 90], ["to the Blight's heart", s, [212, 202], 75, 105]]
    m.save_wide("mesa")


if __name__ == "__main__":
    for n in sys.argv[1:] or ["moor", "foundry", "mesa"]:
        globals()[n]()
