"""Writes data/land/painted/foundry.json: floors, ramps, rails, molten iron. python3.13 tools/hd_map/painted/foundry_plan.py, then foundry_ground.py."""
import json
import math
import os
import random

import strew

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "")
MAP = json.load(open(R + "data/maps/foundry.json"))
C = [[int(q) for q in row] for row in MAP["rows"]]
H, W = len(C), len(C[0])
ramps, seen = [], set()
for y in range(H):
    for x in range(W):
        if C[y][x] != 3 or (x, y) in seen:
            continue
        mine, todo = [], [(x, y)]
        seen.add((x, y))
        while todo:
            u, v = todo.pop()
            mine.append((u, v))
            for a, b in ((u + 1, v), (u - 1, v), (u, v + 1), (u, v - 1)):
                if 0 <= a < W and 0 <= b < H and C[b][a] == 3 and (a, b) not in seen:
                    seen.add((a, b))
                    todo.append((a, b))
        ends = {1: [], 2: []}  # where it meets low ground, and high
        for u, v in mine:
            for a, b in ((u + 1, v), (u - 1, v), (u, v + 1), (u, v - 1)):
                if 0 <= a < W and 0 <= b < H and C[b][a] in ends:
                    ends[C[b][a]].append(((u + a + 1) / 2, (v + b + 1) / 2))
        lo, hi = ([sum(q[k] for q in ends[e]) / max(1, len(ends[e])) for k in (0, 1)] for e in (1, 2))
        l = math.hypot(hi[0] - lo[0], hi[1] - lo[1])
        up = [(hi[k] - lo[k]) / l for k in (0, 1)]
        up = [round(q, 4) for q in ([round(q) for q in up] if min(map(abs, up)) < 0.15 else up)]  # most go straight
        side = [(q[0] - lo[0]) * up[1] - (q[1] - lo[1]) * up[0] for q in ends[1]]
        rows = [[v, min(u for u, w in mine if w == v), max(u for u, w in mine if w == v) + 1] for v in sorted({w for _, w in mine})]
        xs, ys = [u for u, _ in mine], [v for _, v in mine]
        ramps.append({"box": [min(xs), min(ys), max(xs) + 1, max(ys) + 1], "rows": rows, "foot": [round(q, 2) for q in lo], "up": up, "long": round(l, 2), "wide": round(max(side) - min(side) + 1, 2)})
rails, y = [], 0
while y < H:
    if C[y][60] == 4:
        y0 = y
        while C[y][60] == 4:
            y += 1
        rails.append([y0, y])
    y += 1
roads = [{"wide": 2.6, "line": [[37, 30], [37, 44], [37, 62], [34, 74], [33, 98], [36, 118]]}, {"wide": 2.6, "line": [[64, 30], [72, 44], [76, 58], [90, 72], [91.5, 98], [92, 118]]},
    {"wide": 3.0, "line": [[144, 40], [144, 60], [144, 74], [124, 82], [92, 82], [34, 82]]}, {"wide": 2.2, "line": [[144, 74], [153, 84], [153, 114]]}, {"wide": 2.4, "line": [[8, 118], [92, 119], [168, 119]]}]
edge = lambda x, y0: next(y for y in range(y0, H) if all(C[y][u] == 0 for u in range(int(x) - 2, int(x) + 3)))
MOUTHS = [(x, edge(x, y0) + 0.25) for x, y0 in ((10, 86), (50, 86), (70, 86), (108, 86), (124, 86), (141, 86), (166, 86), (96, 146), (122, 146), (160, 146))]
listed, blocks, glows = [], [], []
SIZE = {"furnace": (3.7, 2.3, 4.6), "hall": (5.3, 2.3, 3.4), "chimney": (2.0, 2.0, 7.0), "crane": (0, 0, 0), "crate": (1.7, 0.85, 1.3), "engine": (2.9, 1.4, 1.6), "wagon": (1.9, 1.1, 1.3), "tank": (1.4, 1.4, 2.6), "ingots": (1.6, 0.9, 0.5), "mouth": (0, 0, 0)}


def put(name, x, y, up=0.0, turn=0, tip=0, size=1.0):
    listed.append({"piece": "painted_foundry/brick/" + name, "at": [x, y, up], "size": size, "turn": turn % 360, "tip": tip})
    a, b, h = (q * size for q in SIZE[name])
    a, b = (b, a) if turn % 180 > 60 and turn % 180 < 120 else (a, b)
    if h and up in (0.0, 2.0):
        blocks.append([round(x - a, 2), round(y - b, 2), round(x + a, 2), round(y + b, 2), h])


for x in (133, 155):  # behind the casting floor
    put("furnace", x, 16.7)
for x, y in MOUTHS:
    put("mouth", x, y)
# the steelworks: halls in front, low; furnaces and chimneys behind them, their iron runs off to the south
for x in (64.0, 76.0):
    put("hall", x, 137.6)
for x in (62.6, 70.0, 77.4):
    put("furnace", x, 146.4)
put("chimney", 60.6, 154.6)
put("chimney", 79.6, 154.6)
put("tank", 66.3, 153.5)
put("tank", 73.7, 153.5)
put("ingots", 66.3, 149.8)
put("ingots", 73.7, 149.8)
# the crane yard
for x in (114.6, 125.6):
    put("crane", x, 117.2)
for x, y, up, t in ((110.4, 114.2, 0, 0), (110.4, 114.2, 1.36, 3), (114.2, 114.4, 0, 0), (118.4, 118.9, 0, 90), (121.2, 114.3, 0, 0), (124.9, 114.3, 0, 0), (123.1, 114.3, 1.36, -2), (129.6, 115.2, 0, 90), (112.2, 119.4, 0, 0), (126.0, 119.5, 0, 0), (129.9, 119.4, 0, 0)):
    put("crate", x, y, float(up), t)
put("ingots", 122.2, 118.6)
put("ingots", 115.6, 119.5)
# the great chimney between the two starts, a furnace behind it
put("chimney", 43.6, 22.6, 2.0)
put("furnace", 43.5, 15.8, 2.0, 0, 0, 0.84)
# the wreck: an engine on its side, its wagons after it
put("engine", 63.3, 64.4, 0.95, -18, 84)
put("wagon", 59.2, 65.6, 0.55, 24, 70)
put("wagon", 58.6, 62.4, 0.0, -38)
put("wagon", 65.4, 62.0, 0.0, 12, 0, 0.95)
# the north works, along the edge of the map
for x, up in ((16, 2.0), (29, 2.0), (56, 2.0), (69, 2.0), (92, 0.0), (106, 0.0)):
    put("hall", x, 3.0, up)
for x, up in ((22.5, 2.0), (62.5, 2.0), (99, 0.0)):
    put("chimney", x, 1.4, up, 0, 0, 0.8)
# the islands: [what, x, y from the island's middle, turn, size, up]
FILL = {"tanks": [("tank", -1.0, -1.0, 0, 0.85), ("tank", 1.3, -0.9, 30, 0.72), ("crate", -0.7, 1.5, 4, 0.8), ("ingots", 1.3, 1.4, -6, 0.85)],
    "stack": [("crate", -0.6, -1.5, 2), ("crate", 0.5, -1.45, -3, 0.9, 1.36), ("crate", -0.5, 0.3, -4, 0.95), ("ingots", 0.9, 1.7, 8, 0.8)],
    "siding": [("wagon", -0.4, -1.3, 6, 0.95), ("wagon", 0.3, 1.0, -8, 0.9), ("crate", 1.2, -0.2, 90, 0.5)],
    "kiln": [("furnace", 0.0, -0.9, 0, 0.58), ("ingots", -1.2, 1.5, 5, 0.7), ("ingots", 1.2, 1.6, -10, 0.7)],
    "small": [("tank", 0.0, -0.8, 0, 0.72), ("crate", 0.0, 1.1, 90, 0.55)]}
for (x0, y0, x1, y1, up), what in zip(MAP["islands"], ("stack", "tanks", "siding", "kiln", "stack", "tanks", "siding", "stack", "tanks", "kiln", "tanks", "small")):
    for name, x, y, t, *more in FILL[what]:
        size, lift = (more + [1.0, 0.0][len(more):]) if len(more) < 2 else more
        put(name, (x0 + x1) / 2 + x, (y0 + y1) / 2 + y, float(up) + lift, t, 0, size)
# small things in groups, off the ways, by walls and rails rather than in the middle; none higher than one steps over
r = random.Random(21)
# who lives here, as data/camps.json has it: what lies about them is low, since one walks there
camps = json.load(open(R + "data/camps.json"))["maps"]["foundry"]
for n, (kind, x, y) in enumerate(camps):
    w = random.Random(n + 90)
    up = 2.0 if C[int(y)][int(x)] == 2 else 0.0
    what = {"bull": ("painted/bones/ribs", "painted/bones/bones", "painted/bones/skull", "painted/bones/bones"), "hexer": ("painted/bog/cattail_a", "painted/bog/cattail_b", "painted_foundry/brick/gear", "painted/bog/cattail_a", "painted/bog/cattail_b"),
        "brothers": ("painted_foundry/stones/scree_b", "painted_foundry/brick/bars", "painted_foundry/stones/stone_c", "painted_foundry/stones/scree_b", "painted_foundry/brick/bars", "painted_foundry/stones/stone_a")}[kind]
    size = {"ribs": 0.85, "skull": 0.8, "bones": 0.95, "cattail_a": 0.68, "cattail_b": 0.66, "scree_b": 0.5, "stone_a": 0.5, "stone_c": 0.6}
    for p, a, b in strew.about(w, x, y, what, 3.7, 4.2):
        k = p.split("/")[-1]
        if C[int(b)][int(a)] in (1, 2) and not (kind == "brothers" and math.hypot(a - x, b - y + 4.5) < 2.6):  # their vent
            listed.append({"piece": p, "at": [a, b, round(up - (0.14 if k in ("ribs", "skull") else 0.03), 2)], "size": size.get(k, 1.0), "turn": w.randrange(360), "tip": 0})
# the tracks: real rails, a tunnel at each end, and a signal before it that the view can light (painted.gd, signal_on)
TRACKS = {"north": 78.5, "south": 127.5}
signals = []
for name, y in TRACKS.items():
    for i in range(46):
        listed.append({"piece": "painted_foundry/brick/rails", "at": [-2.0 + 4.0 * i, y, 0.0], "size": 1.0, "turn": 180 * (i % 2), "tip": 0})
    for end, x, turn in (("in", 176.6, 270), ("out", -0.6, 90)):  # trains come from the east
        listed.append({"piece": "painted_foundry/brick/portal", "at": [x, y, 0.0], "size": 1.0, "turn": turn, "tip": 0})
    for end, x in (("in", 172.5), ("out", 3.2)):
        at = [x, y - (3.1 if name == "north" else 3.2 if end == "in" else 4.2)]
        if C[int(at[1])][int(at[0])]:
            raise SystemExit("a signal where one walks: %s %s" % (name, at))
        listed.append({"piece": "painted_foundry/brick/signal", "at": at + [0.0], "size": 1.0, "turn": 0, "tip": 0})
        signals.append([name + "_" + end, at[0], at[1]])
for x, y in ((34.0, 78.5), (91.0, 78.5), (144.0, 78.5), (153.0, 78.5), (35.0, 127.5), (92.0, 127.5), (146.0, 127.5)):
    for d in (-2, 2):
        listed.append({"piece": "painted_foundry/brick/crossing", "at": [x + d, y, 0.0], "size": 1.0, "turn": 0, "tip": 0})
# the Blight's bases
roots = []  # shown while a den stands (painted.gd, dens)
BLIGHT = [[x, y, 11.5] for x, y in MAP["enemy"]["halls"]]
for n, (x, y, q0) in enumerate(BLIGHT):
    w = random.Random(n + 50)
    for i in range(8):  # roots from the hall, closer on one side than on the other
        a = n * 2.0 + i * 0.785 + w.uniform(-0.30, 0.30)
        q, big = w.uniform(2.5, 3.1), round(w.uniform(0.85, 1.1), 2)
        on = [(x + math.cos(a) * (q + k), y + math.sin(a) * (q + k)) for k in (0.0, 2.0, 4.0, 5.5)]
        k = {C[int(v)][int(u)] for u, v in on}
        if k in ({1}, {2}):
            roots.append({"den": n, "piece": "painted_foundry/growth/creep_" + "abc"[i % 3], "at": [round(on[0][0], 2), round(on[0][1], 2), 2.0 if k == {2} else 0.0], "size": big, "turn": round(-math.degrees(a)) % 360, "tip": 0})
DECKS = [[26, 87, 40, 111], [84, 87, 99, 111], [150, 87, 156, 111]]
busy = strew.busy(MAP, camps) + [(x, y, q + 1) for x, y, q in BLIGHT] + [(q["foot"][0], q["foot"][1], 6.0) for q in ramps] + [(144, 45, 9.0), (61.5, 113, 6.5)] + [(x, y, 9.0) for a, b, c, d in DECKS for x in (a + 3, c - 3) for y in range(b, d + 1, 6)]
GROUPS = (("mould", "mould", "bars"), ("coil", "coil", "chain"), ("hook", "chain"), ("gear", "gear", "bars"), ("cart", "chain"), ("mould", "hook"), ("cart", "bars", "gear"), ("coil", "bars"))
# slag is tipped near the works: three heaps, and nowhere else
for x, y in ((90.5, 140.5), (52.0, 146.0), (144.0, 23.5)):
    x, y = min(((u + 0.5, v + 0.5) for v in range(int(y) - 12, int(y) + 13) for u in range(int(x) - 12, int(x) + 13) if strew.open_(C, u + 0.5, v + 0.5, 2.6) and not any(math.hypot(u - a, v - b) < c for a, b, c in busy)), key=lambda q: math.hypot(q[0] - x, q[1] - y))
    for i in range(7):
        a, q = i * 2.4, 0.8 * math.sqrt(i)
        listed.append({"piece": "painted_foundry/brick/slag", "at": [round(x + math.cos(a) * q, 2), round(y + math.sin(a) * q * 0.85, 2), 0.0], "size": round(1.0 - 0.05 * i, 2), "turn": i * 77 % 360, "tip": 0})
    glows.append([x, y, 3.6])
    busy.append((x, y, 7.0))
groups = strew.groups(r, C, roads, busy, 14.5)
for n, (x, y) in enumerate(groups):
    for k, a, b in strew.about(r, x, y, GROUPS[n % len(GROUPS)]):
        listed.append({"piece": "painted_foundry/brick/" + k, "at": [a, b, 2.0 if C[int(y)][int(x)] == 2 else 0.0], "size": round(r.uniform(0.92, 1.0), 2), "turn": r.randrange(360), "tip": 0})
        if k == "mould":
            glows.append([a, b, 1.7])
grates = [(math.floor(x) + 0.5, math.floor(y) + 0.5) for x, y in strew.groups(r, C, roads, busy + [(x, y, 5) for x, y in groups], 22, 1.0, 2, 1.0)[:11]]
up_ = lambda x, y: 2.0 if C[int(y)][int(x)] == 2 else 0.0
smokes = [[x, y, up_(x, y) + 0.1, 5, 4.6, 2.0, 0.8, "c9cfc8", 0.5] for x, y in grates]
for q in listed:
    what, (x, y, z), s = q["piece"].split("/")[-1], q["at"], q["size"]
    if what == "chimney":
        smokes.append([x, y, round(z + 9.9 * s, 2), 7, 13, 5.0, 2.6, "77747a", 0.72])
    elif what == "furnace":
        smokes.append([x, y, round(z + 5.9 * s, 2), 4, 8, 2.4, 1.2, "948e88", 0.6])
sparks = [[x, y, 2.1, 5, 2.6 + i * 0.13, 0.8, 0.9] for i, (x, y) in enumerate([(133, 36), (133, 44), (133, 52), (155, 40), (155, 48), (155, 56)])]
sparks += [[x, y + 2.0, -3.4, 12, 1.5, 1.3, 1.6] for x, y in MOUTHS]
sparks += [[q["at"][0], q["at"][1] + 2.6, q["at"][2] + 0.7, 9, 1.7, 1.0, 1.1] for q in listed if q["piece"].endswith("/furnace")]
# the drawn floor (drawn.py), as on the moor
ISLANDS = MAP["islands"]
floors = [[20.5, 28.5, 6.2, 0.28], [63.5, 22.5, 6.2, 0.28], [15.5, 65.5, 5.4, 0.40], [91.5, 61.5, 5.4, 0.40], [102.5, 21.5, 5.4, 0.40], [145.5, 45.3, 7.6, 0.30], [61.0, 112.6, 5.6, 0.32], [153.5, 116.6, 4.4, 0.45], [92.0, 116.6, 4.6, 0.42], [34.5, 116.6, 4.4, 0.45], [152.5, 142.5, 7.0, 0.5], [24.5, 142.5, 7.0, 0.5]]
squares = [[27.0, 37.6, 3.9, 6, 0.34], [64.5, 32.4, 3.9, -4, 0.34], [144.0, 84.6, 3.4, 0, 0.30], [37.0, 65.6, 3.6, 4, 0.40]]
plates = [[48.6, 32.0, 20, 0.8], [75.5, 22.0, -15, 0.8], [112.0, 30.0, 12, 0.8], [88.0, 38.0, -25, 0.8], [26.5, 70.5, 8, 0.8], [158.0, 55.0, 30, 0.8], [132.5, 38.5, -12, 0.8], [75.0, 120.5, 14, 0.8], [122.5, 133.5, -18, 0.8], [66.0, 124.0, 0, 0.7], [18.0, 116.0, 25, 0.8], [150.0, 134.5, -20, 0.8]]
iron = [[0, 0, 176, 160, 0.86, 2], [0, 0, 176, 160, 0.40, 1]]
boards = [[[q["foot"][0] - q["up"][0] * 0.3, q["foot"][1] - q["up"][1] * 0.3], q["up"], q["long"] + 0.6, q["wide"], 0.92] for q in ramps]
boards += [[[(x0 + x1) / 2, y0 - 0.5], [0, 1], y1 - y0 + 1, x1 - x0 + 0.6, 1.3] for x0, y0, x1, y1 in DECKS]
paving = [[88, 80, 400, 0.30], [37, 38, 16, 0.9], [37, 66, 14, 0.86], [66, 34, 14, 0.88], [88, 66, 16, 0.84], [144, 44, 18, 0.9], [144, 76, 16, 0.9], [92, 80, 14, 0.9], [34, 82, 12, 0.88], [34, 114, 14, 0.9], [92, 114, 14, 0.9], [153, 114, 14, 0.9], [120, 119, 16, 0.7], [62, 119, 16, 0.75], [60, 82, 14, 0.7], [120, 82, 14, 0.75]]
lights = [[22, 30, 9.5, 0.95], [27, 37.6, 7, 0.9], [63.5, 24, 9.5, 0.95], [64.5, 32.4, 7, 0.9], [15.5, 65.5, 8.5, 0.9], [91.5, 61.5, 8.5, 0.9], [102.5, 22, 8.5, 0.9], [145.5, 46, 10.5, 1.0], [61, 112.6, 8.5, 0.95], [144, 84, 7.5, 0.95], [144, 70, 7, 0.75], [37, 52, 7, 0.75], [37, 65.6, 7, 0.85], [71, 50, 7, 0.75], [33, 99, 8, 0.8], [91.5, 99, 8, 0.8], [153, 99, 6.5, 0.8], [92, 116.6, 7.5, 0.9], [34.5, 116.6, 7.5, 0.9], [153.5, 116.6, 7.5, 0.9], [121, 40, 6.5, 0.7],
          [37.5, 34.5, 6.5, 0.7], [54.5, 37.5, 6, 0.6], [53.5, 53.5, 6, 0.55], [23.5, 56.5, 6, 0.65], [97.5, 35.5, 6, 0.55], [110.5, 67.5, 6, 0.55], [145.5, 118.5, 6, 0.7], [47.5, 138.5, 6, 0.7], [60, 78.5, 8, 0.6], [115, 78.5, 8, 0.65], [168, 78.5, 6, 0.8], [7, 78.5, 6, 0.8], [168, 127.5, 6, 0.8], [7, 127.5, 6, 0.8], [75, 128, 8, 0.7], [120, 127.5, 8, 0.75], [135, 142, 7, 0.7], [102, 50, 7, 0.55], [100, 132, 6, 0.55], [150, 24, 7, 0.55], [168, 46, 6, 0.55], [70, 133, 7, 0.8]]
lights += [[(a + b) / 2, (c + d) / 2 + 1.0, 5.0, 0.8] for a, c, b, d, _ in ISLANDS]
plan = {"floors": floors, "squares": squares, "plates": plates, "iron": iron, "boards": boards, "setts": True, "paving": paving, "lights": lights, "islands": ISLANDS, "roots": roots, "theme": "painted_foundry", "seed": 13, "shade": [0.80, -0.42], "roads": roads, "ramps": ramps, "decks": DECKS, "camps": camps, "blight": BLIGHT, "signals": signals, "grates": grates, "smokes": smokes, "sparks": sparks, "rails": rails, "sunk": [[-20, 86, 196, 110], [84, 146, 196, 180]], "abyss": [-20, 84, 196, 180],
    "built_on": [q["box"] for q in MAP["scenery"] if q["kind"] == "ruin" and q["box"][1] > 5],
    "rings": [[144, 45, 7.4, 0.30], [144, 45, 6.7, 0.12], [61.5, 113, 4.6, 0.26]], "drags": [{"wide": 0.9, "line": [[133, 59], [136, 60.5], [141, 62], [142, 74]]}, {"wide": 0.8, "line": [[155, 59], [151, 61], [147, 62], [146.5, 75]]}, {"wide": 0.8, "line": [[133, 44], [122, 40], [108, 40]]}],
    "flats": [q[:5] for q in ISLANDS] + [[x0, y - 2.6, x1, y + 2.6, 0] for y in TRACKS.values() for x0, x1 in ((-16, 1), (175, 192))] + [[9, 0, 76, 6, 2], [85, 0, 113, 8, 0], [127, 12, 139, 20, 0], [149, 12, 161, 20, 0]], "gates": [[x, y, 5.5] for y in TRACKS.values() for x in (-3.0, 0.5, 175.5, 179.0)] + [[x, 3, 6.5] for x in (16, 29, 56, 69, 92, 106)] + [[133, 18, 4.6], [155, 18, 4.6]], "molten": [*[{"wide": 0.42, "every": 90.0, "plate": 0.1, "line": [[x, 149.4], [x, 152.0], [x + d, 156], [x + d, 162]]} for x, d in ((62.6, 1.2), (70.0, 0.0), (77.4, -1.2))],
        {"wide": 0.34, "every": 4.0, "plate": 1.9, "line": [[133, 31.5], [133, 40], [133, 50], [133, 59.5]]}, {"wide": 0.34, "every": 4.0, "plate": 1.9, "line": [[155, 31.5], [155, 40], [155, 50], [155, 59.5]]}],
    "casts": [], "course": [[98, 3.0, 13], [154.5, 2.6, 8]], "mouths": [[x, y, 1.15] for x, y in MOUTHS], "glow": glows + [[133, 20.6, 5.0], [155, 20.6, 5.0]], "listed": listed, "blocks": blocks, "trees": [], "forest": [], "crowns": {}, "stones": [], "spots": [], "built": [], "held": [], "decals": [], "forms": []}
rows = []
for k, v in plan.items():
    many = isinstance(v, list) and v and isinstance(v[0], (list, dict))
    rows.append(' "%s": %s' % (k, "[\n  " + ",\n  ".join(json.dumps(q) for q in v) + "\n ]" if many else json.dumps(v)))
open(R + "data/land/painted/foundry.json", "w").write("{\n" + ",\n".join(rows) + "\n}\n")
print(len(groups), "groups,", len(grates), "grates,", len(ramps), "ramps", rails)
