#!/usr/bin/env python3
"""The three large maps anew, 240x240: writes data/maps/<name>_wide.json and its plan, docs/images/maps/<name>_wide-plan.jpg, with
the frame of a 1600x900 screen in it, and measures ways, lanes and empty screens: python3 tools/maps_wide.py [moor|foundry|mesa]
`compare` beside a name: docs/images/maps/<name>_wide-beside.jpg, the old and the new map at one scale."""
import json, math, os, sys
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
        self.guards = []   # [kind, x, y] for data/camps.json
        self.roads = []    # [name, from, to, seconds from, to]: what is promised about ways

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
        return at[np.array([min(math.hypot(x - q[0], y - q[1]) for q in self.starts) > 34 and min(math.hypot(x - q[0], y - q[1]) for q in self.more["enemy"]["halls"]) > 18 for x, y in at], bool)] if len(at) else at

    def fill(self, name, kind="rock"):
        """Small islands for props where a screen would be empty, as far from everything as there is room."""
        spots = [q[1:] for q in self.guards] + self.expands + self.starts + self.more["enemy"]["halls"] + [w["from"] for w in self.more["waves"]]
        for i in range(60):
            at = self.bare()
            if not len(at):
                return
            room = ndimage.distance_transform_edt(np.pad(self.c != VOID, 1))[1:-1, 1:-1]
            room = np.minimum(room, 13) + self.rng.random(room.shape) * 3
            ok = [(room[y, x], x, y) for x, y in at if all(math.hypot(x - q[0], y - q[1]) > (17 if q in self.more["enemy"]["halls"] else 13) for q in spots) and self.c[y, x] in (LOW, HIGH)]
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
    for t in m.get("tracks", []): d.line([t[0][0] * k, t[0][1] * k, t[1][0] * k, t[1][1] * k], fill="#e0a060", width=3)
    for s in m["scenery"]:
        if not s.get("quiet"):
            tag([(s["box"][0] + s["box"][2]) / 2, (s["box"][1] + s["box"][3]) / 2], s["name"], small, "#ffd9a0")
    for i, q in enumerate(m["starts"]): dot(q, 2.5, ("#2f7ff0", "#ffffff")[i]); tag([q[0], q[1] + 4.5], ("start", "expansion, or an ally")[i], f)
    for i, q in enumerate(m["expands"]): dot(q, 2, "#ffffff"); tag([q[0], q[1] + 4], f"expansion {i + 1}")
    if frame:
        q = screen(*m["starts"][0])
        d.line([(x * k, y * k) for x, y in q + q[:1]], fill="white", width=3)
        tag([m["starts"][0][0], q[2][1] + 2], "one screen", small)
    return im


def compare(name):
    """Old and new at one scale, a screen's frame in both."""
    k, pad = 4, 30
    camps = json.load(open(f"{HERE}/data/camps.json"))["maps"]
    ims = [picture(json.load(open(f"{HERE}/data/maps/{n}.json")), camps[n], k) for n in (name, name + "_wide")]
    out = Image.new("RGB", (sum(i.width for i in ims) + pad * 3, max(i.height for i in ims) + pad * 2), (18, 16, 22))
    d, x = ImageDraw.Draw(out), pad
    for im, t in zip(ims, ("now: 176 x 160", "new: 240 x 240")):
        out.paste(im, (x, pad))
        d.text((x, 4), t, fill="white", font=ImageFont.load_default(20))
        x += im.width + pad
    out.save(f"{HERE}/docs/images/maps/{name}_wide-beside.jpg", quality=82, optimize=True)


def moor():
    """A ridge in the west with the start on it, a river from north to south with a lake in the middle, and the Blight in the far corner."""
    m = Wide(212)
    m.poly([(66, 9), (150, 7), (226, 10), (233, 60), (232, 150), (230, 224), (190, 232), (110, 229), (40, 231), (11, 222), (8, 150), (14, 124), (60, 118), (64, 70)], LOW, 0.9)
    m.poly([(8, 16), (24, 8), (54, 9), (66, 22), (64, 46), (71, 62), (66, 78), (69, 100), (58, 116), (18, 117), (7, 100), (9, 70)], HIGH, 0.8)   # the ridge
    # water
    m.path([(118, -4), (113, 22), (123, 46), (115, 70), (120, 92)], 5, VOID, 0.6)
    m.blob(124, 112, 33, 23, VOID)
    m.path([(128, 132), (138, 156), (129, 182), (139, 206), (134, 244)], 5.5, VOID, 0.6)
    # over it
    m.path([(96, 38), (142, 38)], 8, LOW, 0.3)                       # the north bridge
    m.path([(84, 114), (112, 107), (128, 114), (166, 110)], 6, LOW, 0.35)   # the causeway
    m.blob(122, 110, 13, 9, LOW)                                     # the isle
    m.path([(112, 169), (156, 169)], 9, LOW, 0.3)                    # the ford
    m.path([(112, 213), (158, 211)], 7, LOW, 0.3)                    # the lower bridge
    # what stands in the fields
    m.blob(92, 65, 9, 7, VOID)
    m.blob(150, 20, 13, 7, VOID)
    m.blob(146, 68, 13, 9, VOID)
    m.blob(186, 116, 15, 11, VOID)
    m.blob(38, 158, 17, 9, VOID)
    m.blob(98, 164, 8, 6, VOID)
    m.blob(155, 191, 7, 9, VOID)
    m.blob(24, 68, 9, 5, VOID)
    m.poly([(172, 16), (210, 12), (222, 30), (220, 58), (196, 66), (172, 56), (166, 34)], HIGH, 0.7)      # the barrow
    m.poly([(54, 186), (84, 183), (91, 200), (70, 211), (51, 203)], HIGH, 0.7)                            # gallows hill
    # the Blight's ring, and its heart on high ground
    for w in ([(160, 146), (176, 152)], [(194, 152), (216, 147)], [(160, 146), (167, 170)]):
        m.path(w, 3.5, VOID, 0.8)
    m.poly([(190, 184), (226, 180), (231, 224), (196, 227), (186, 206)], HIGH, 0.7)
    m.border(4)
    m.part()
    for r in ((84, 30, 64, 30, 6), (86, 98, 66, 98, 6), (34, 134, 34, 113, 6), (150, 42, 172, 42, 6), (196, 84, 196, 62, 7), (108, 196, 87, 195, 5.5), (40, 190, 57, 195, 5.5), (172, 194, 192, 196, 6), (170, 222, 192, 218, 6), (208, 164, 208, 186, 7)):
        m.ramp(*r)
    m.base(28, 36, "w", True); m.base(30, 94, "w", True)
    m.base(92, 19, "n"); m.base(78, 142, "s"); m.base(196, 32, "n"); m.base(24, 206, "w"); m.base(218, 92, "e")
    m.part()
    for q in (("bull", 46, 56), ("bull", 50, 88), ("bull", 78, 50), ("bull", 50, 134), ("hexer", 102, 48), ("hexer", 92, 86), ("hexer", 62, 150),
              ("brothers", 122, 110), ("brothers", 104, 142), ("brothers", 184, 46), ("bull", 20, 186), ("hexer", 70, 197), ("brothers", 160, 88), ("hexer", 110, 220)):
        m.camp(*q)
    m.more = {"waves": [{"from": [226, 130], "to": 1}, {"from": [150, 224], "to": 1}, {"from": [160, 10], "to": 0}],
              "camps": [[160, 88, .8], [184, 46, 1.2], [122, 110, 1.2], [110, 182, 1.0], [70, 197, 1.0]],
              "objectives": [[122, 110], [194, 46], [130, 169], [70, 197]],
              "enemy": {"halls": [[212, 206], [210, 120]], "spines": [[184, 158], [204, 172], [180, 206], [200, 100], [178, 136]], "spores": [[222, 190], [216, 128]]},
              "sights": [], "scenery": [
                  scene("the river", "water", [104, 0, 134, 88], "comes down from the north under one bridge"),
                  scene("the lake", "water", [88, 86, 160, 136], "a causeway over an isle"),
                  scene("the lower river", "water", [118, 136, 146, 240], "a wide ford, then a bridge"),
                  scene("the black pool", "water", [168, 102, 204, 130], "reeds, mist, lights"),
                  scene("the bog", "water", [18, 146, 58, 170], "peat, dead wood"),
                  scene("the mill", "ruin", [80, 55, 104, 75], "burnt out, its wheel still stands"),
                  scene("the fallen abbey", "ruin", [134, 11, 166, 29], "arches, a broken tower"),
                  scene("the drowned wood", "rock", [131, 57, 162, 80], "bare old trees"),
                  scene("the cairn", "ruin", [88, 156, 108, 172], "a heap of graves with one great tree"),
                  scene("the dead forest", "rock", [146, 179, 164, 203], "bare old trees, roots"),
                  scene("standing stones", "ruin", [12, 61, 35, 75], "a stone ring on the saddle of the ridge"),
                  scene("the southern mere", "water", [0, 226, 240, 240], "the land ends in water")]}
    m.fill("grove")
    s, heart = m.starts[0], [212, 206]
    m.roads = [["first camp", s, [46, 56], 3, 12], ["to the north bridge", s, [119, 38], 25, 35], ["to the isle", s, [122, 110], 25, 45], ["to the barrow", s, [194, 46], 40, 65],
               ["to the ford", s, [134, 169], 50, 75], ["to the eastern hall", s, [210, 120], 60, 85], ["to the Blight's heart", s, heart, 70, 95]]
    m.save_wide("moor_wide")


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
    m.poly([(184, 192), (234, 192), (234, 234), (190, 234), (184, 226)], HIGH, q)                   # the heart
    for b in (((57, 8), (65, 8), (65, 32), (57, 32)), ((60, 84), (76, 84), (76, 92), (60, 92)), ((134, 158), (160, 158), (160, 168), (134, 168)), ((82, 198), (110, 198), (110, 234), (82, 234)),
              ((132, 196), (150, 196), (150, 205), (132, 205)), ((30, 192), (46, 192), (46, 200), (30, 200)), ((140, 38), (152, 38), (152, 47), (140, 47)), ((10, 162), (18, 162), (18, 170), (10, 170))):
        m.poly(list(b), VOID, q)
    m.border(4)
    m.part()
    for r in ((40, 84, 40, 64, 6.5), (92, 78, 92, 58, 6), (128, 30, 110, 30, 6), (164, 52, 186, 52, 6), (206, 92, 206, 72, 7), (48, 160, 62, 158, 4.5), (100, 160, 86, 158, 4.5), (164, 214, 186, 214, 7), (208, 184, 208, 198, 7)):
        m.ramp(*r)
    m.base(28, 32, "w", True); m.base(88, 26, "n", True)
    m.base(17, 82, "w"); m.base(146, 20, "n"); m.base(206, 38, "n"); m.base(20, 218, "w"); m.base(222, 114, "e")
    tracks = [[[239, 100.5], [1, 100.5]], [[239, 180.5], [1, 180.5]]]
    for t in tracks:
        m.path([(-4, t[0][1]), (244, t[0][1])], 3, LOW, 0.1)
    m.part()
    for t in tracks:
        m.rail([(0, t[0][1]), (240, t[0][1])])
    for g in (("bull", 50, 48), ("bull", 74, 46), ("bull", 22, 108), ("bull", 58, 110), ("hexer", 72, 72), ("hexer", 126, 52), ("hexer", 122, 82),
              ("brothers", 74, 156), ("brothers", 198, 56), ("brothers", 204, 140), ("bull", 62, 218), ("hexer", 20, 200), ("brothers", 122, 222), ("hexer", 178, 20)):
        m.camp(*g)
    m.more = {"tracks": tracks,
              "waves": [{"from": [228, 92], "to": 1}, {"from": [128, 212], "to": 0}, {"from": [14, 188], "to": 0}, {"from": [226, 18], "to": 1}],
              "camps": [[114, 140, 1.0], [37, 138, .8], [200, 60, 1.4], [140, 186, 1.0], [74, 158, 1.0], [172, 200, 1.6]],
              "objectives": [[114, 140], [74, 158], [204, 140], [140, 90]],
              "enemy": {"halls": [[212, 214], [58, 200]], "spines": [[174, 200], [195, 186], [114, 170], [66, 190], [42, 166]], "spores": [[204, 204], [52, 206], [120, 168]]},
              "sights": [], "scenery": [
                  scene("great chasm", "chasm", [0, 122, 240, 158], "falls away right across the map; pipes and girders reach over"),
                  scene("steelworks", "ruin", [80, 196, 112, 240], "blast furnaces, chimneys, glowing windows"),
                  scene("crane yard", "ruin", [132, 156, 162, 170], "gantry cranes, stacked containers"),
                  scene("the stack", "ruin", [55, 4, 67, 34], "one great chimney on the plateau"),
                  scene("slag heap", "rock", [130, 194, 152, 207], "slag, still glowing in its cracks"),
                  scene("the wreck", "ruin", [58, 82, 78, 94], "a derailed engine"),
                  scene("the coke ovens", "ruin", [138, 36, 154, 49], "a row of ovens, two still burn"),
                  scene("the pump house", "ruin", [8, 160, 20, 172], "pipes go down into the chasm"),
                  scene("the western sheds", "ruin", [28, 190, 48, 202], "roofs fallen in"),
                  scene("north works", "ruin", [0, 0, 240, 8], "sheds and pipes along the whole edge"),
                  scene("south pit", "chasm", [0, 228, 240, 240], "the great yard ends at a pit")]}
    m.blob(213, 52, 4, 2.6, VOID)
    m.more["scenery"].append({**scene("the cold ladle", "ruin", [206, 47, 220, 57], "tipped over where it was let go"), "quiet": True})
    m.fill("pile")
    s = m.starts[0]
    m.roads = [["first camp", s, [50, 48], 3, 12], ["to the upper track", s, [56, 96], 20, 35], ["to the middle bridge", s, [114, 140], 35, 60], ["to the casting floor", s, [200, 60], 50, 75],
               ["to the lower track", s, [114, 176], 50, 70], ["to the western hall", s, [58, 200], 50, 75], ["to the Blight's heart", s, [212, 214], 70, 105]]
    m.save_wide("foundry_wide")


def mesa():
    """Rock with canyons in it: the start on a great mesa in the north west, three ways down, a temple where all meet, a dry river beyond."""
    m = Wide(307)
    q = 0.8
    m.blob(26, 104, 17, 15); m.blob(158, 30, 22, 20); m.blob(210, 32, 22, 19); m.blob(28, 206, 20, 17); m.blob(216, 122, 15, 17)
    m.blob(29, 92, 14, 9); m.blob(93, 88, 10, 12); m.blob(147, 86, 11, 12); m.blob(209, 84, 9, 14); m.path([(28, 78), (22, 112), (36, 146), (24, 178), (28, 206)], 9.5)                             # the western canyon
    m.path([(158, 36), (206, 40), (212, 66), (204, 92), (214, 124), (206, 156)], 9.5)               # the eastern
    m.path([(94, 72), (88, 92), (98, 110), (100, 126)], 9)                                          # the slot
    m.path([(152, 44), (146, 72), (152, 94), (144, 120)], 9)                                        # the second slot
    m.poly([(82, 122), (106, 112), (140, 112), (164, 122), (168, 146), (146, 166), (100, 168), (80, 150)], LOW, 0.9) # the temple's basin
    m.path([(36, 142), (84, 140)], 8.5); m.path([(212, 128), (164, 138)], 8.5)
    m.path([(22, 212), (70, 202), (120, 212), (176, 204)], 11.5)                                    # the dry river
    m.path([(104, 160), (96, 204)], 8.5); m.path([(146, 160), (156, 204)], 8.5)
    m.poly([(10, 13), (58, 7), (114, 9), (124, 26), (116, 48), (84, 56), (70, 64), (40, 68), (13, 60)], HIGH, q)   # the great mesa
    m.poly([(48, 86), (72, 82), (78, 100), (72, 126), (50, 126)], HIGH, 0.7)                        # the western shelf
    m.poly([(164, 62), (196, 58), (194, 92), (188, 112), (168, 110)], HIGH, 0.7)                    # the eastern shelf
    m.poly([(186, 176), (230, 172), (232, 224), (190, 227), (184, 204)], HIGH, 0.7)                 # the heart
    m.blob(124, 138, 13, 7.5, VOID)                                                                 # the temple
    m.blob(62, 20, 7, 8, VOID)
    m.blob(122, 212, 7, 4, VOID)
    m.border(4)
    m.part()
    for r in ((28, 86, 28, 64, 6.5), (94, 76, 94, 52, 6.5), (140, 32, 118, 30, 6.5), (34, 104, 52, 104, 5.5), (85, 98, 71, 98, 6), (156, 86, 170, 86, 6), (203, 88, 189, 86, 6), (168, 204, 188, 204, 7), (206, 156, 206, 178, 7)):
        m.ramp(*r)
    m.base(32, 34, "w", True); m.base(92, 26, "n", True)
    m.base(22, 108, "w"); m.base(162, 24, "n"); m.base(180, 74, "n"); m.base(24, 208, "w"); m.base(216, 26, "n")
    m.part()
    for g in (("bull", 54, 50), ("bull", 74, 46), ("bull", 24, 130), ("bull", 148, 52), ("hexer", 62, 108), ("hexer", 92, 94), ("hexer", 148, 72),
              ("brothers", 110, 128), ("brothers", 60, 141), ("brothers", 180, 98), ("bull", 24, 176), ("hexer", 64, 204), ("brothers", 212, 106), ("hexer", 210, 60)):
        m.camp(*g)
    m.more = {"waves": [{"from": [92, 212], "to": 0}, {"from": [224, 36], "to": 1}, {"from": [176, 206], "to": 0}],
              "camps": [[92, 94, .8], [62, 104, 1.0], [60, 141, 1.0], [190, 132, 1.0], [110, 148, 1.6], [150, 130, 1.2]],
              "objectives": [[110, 148], [62, 104], [120, 200], [180, 92]],
              "enemy": {"halls": [[212, 202], [146, 208]], "spines": [[204, 162], [164, 199], [128, 200], [150, 178], [218, 136]], "spores": [[200, 194], [138, 202], [160, 150]]},
              "sights": [], "scenery": [
                  scene("the old temple", "ruin", [108, 128, 140, 149], "steps, columns, a broken roof; the heart of the map"),
                  scene("the spire", "rock", [53, 8, 71, 30], "a needle of rock on the mesa"),
                  scene("the western wall", "rock", [38, 66, 82, 84], "strata, arches"),
                  scene("the slot's walls", "rock", [100, 54, 140, 112], "the highest cliffs of the map"),
                  scene("the hanging tombs", "ruin", [40, 152, 88, 192], "doors cut into the rock"),
                  scene("the eastern mesas", "rock", [168, 144, 198, 174], "steps of rock, dead trees"),
                  scene("the river rocks", "rock", [113, 206, 131, 218], "stones in the river's bed"),
                  scene("the abyss", "chasm", [0, 222, 240, 240], "south of the river the land ends")]}
    m.fill("stones")
    s = m.starts[0]
    m.roads = [["first camp", s, [54, 50], 3, 12], ["to the western shelf", s, [62, 104], 25, 40], ["to the temple", s, [110, 128], 40, 60], ["to the eastern shelf", s, [180, 92], 55, 75],
               ["to the dry river", s, [96, 200], 55, 80], ["to the river's hall", s, [146, 208], 65, 90], ["to the Blight's heart", s, [212, 202], 75, 105]]
    m.save_wide("mesa_wide")


if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a != "compare"] or ["moor", "foundry", "mesa"]
    for n in names:
        if n in globals():
            globals()[n]()
            if "compare" in sys.argv:
                compare(n)
