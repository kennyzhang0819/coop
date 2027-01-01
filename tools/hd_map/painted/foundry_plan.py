"""Writes data/land/painted/foundry.json: floors, ramps, rails, molten iron. python3.13 tools/hd_map/painted/foundry_plan.py, then foundry_ground.py."""
import json
import math
import os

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
listed, blocks = [], []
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
plan = {"theme": "painted_foundry", "seed": 13, "shade": [0.80, -0.42], "roads": roads, "ramps": ramps, "decks": [[26, 87, 40, 111], [84, 87, 99, 111], [150, 87, 156, 111]], "rails": rails, "sunk": [[-20, 86, 196, 110], [84, 146, 196, 180]], "abyss": [-20, 84, 196, 180],
    "built_on": [q["box"] for q in MAP["scenery"] if q["kind"] == "ruin" and q["box"][1] > 5],
    "rings": [[144, 45, 7.4, 0.30], [144, 45, 6.7, 0.12], [61.5, 113, 4.6, 0.26]], "drags": [{"wide": 0.9, "line": [[133, 59], [136, 60.5], [141, 62], [142, 74]]}, {"wide": 0.8, "line": [[155, 59], [151, 61], [147, 62], [146.5, 75]]}, {"wide": 0.8, "line": [[133, 44], [122, 40], [108, 40]]}],
    "flats": [[9, 0, 76, 6, 2], [85, 0, 113, 8, 0], [127, 12, 139, 20, 0], [149, 12, 161, 20, 0]], "gates": [[x, 3, 6.5] for x in (16, 29, 56, 69, 92, 106)] + [[133, 18, 4.6], [155, 18, 4.6]], "molten": [*[{"wide": 0.42, "every": 90.0, "plate": 0.1, "line": [[x, 149.4], [x, 152.0], [x + d, 156], [x + d, 162]]} for x, d in ((62.6, 1.2), (70.0, 0.0), (77.4, -1.2))],
        {"wide": 0.34, "every": 4.0, "plate": 1.9, "line": [[133, 31.5], [133, 40], [133, 50], [133, 59.5]]}, {"wide": 0.34, "every": 4.0, "plate": 1.9, "line": [[155, 31.5], [155, 40], [155, 50], [155, 59.5]]}],
    "casts": [], "course": [[98, 3.0, 13], [154.5, 2.6, 8]], "mouths": [[x, y, 1.15] for x, y in MOUTHS], "glow": [[133, 20.6, 5.0], [155, 20.6, 5.0]], "listed": listed, "blocks": blocks, "trees": [], "forest": [], "crowns": {}, "stones": [], "spots": [], "built": [], "held": [], "decals": [], "forms": []}
rows = []
for k, v in plan.items():
    many = isinstance(v, list) and v and isinstance(v[0], (list, dict))
    rows.append(' "%s": %s' % (k, "[\n  " + ",\n  ".join(json.dumps(q) for q in v) + "\n ]" if many else json.dumps(v)))
open(R + "data/land/painted/foundry.json", "w").write("{\n" + ",\n".join(rows) + "\n}\n")
print(len(ramps), "ramps", rails)
