"""Writes data/land/painted/foundry.json: floors, ramps, rails, molten iron. python3.13 tools/hd_map/painted/foundry_plan.py, then foundry_ground.py.
So far only the casting floor and its ramp are dressed."""
import json
import os

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "")
MAP = json.load(open(R + "data/maps/foundry.json"))
C = [[int(q) for q in row] for row in MAP["rows"]]
H, W = len(C), len(C[0])
ramps, seen = [], set()
for y in range(H):
    for x in range(W):
        if C[y][x] == 3 and (x, y) not in seen:
            x1, y1 = x, y
            while x1 < W and C[y][x1] == 3:
                x1 += 1
            while y1 < H and C[y1][x] == 3:
                y1 += 1
            seen |= {(u, v) for u in range(x, x1) for v in range(y, y1)}
            ends = {C[v][u] for v in (y - 1, y1) for u in range(x, x1) if 0 <= v < H}
            ramps.append([x, y, x1, y1, "y" if ends & {1, 2} else "x"])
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
plan = {"theme": "painted_foundry", "seed": 13, "shade": [0.80, -0.42], "roads": roads, "ramps": ramps, "decks": [[26, 87, 40, 111], [84, 87, 99, 111], [150, 87, 156, 111]], "rails": rails, "sunk": [[-20, 86, 196, 110], [84, 146, 196, 180]], "abyss": [-20, 84, 196, 180],
    "flats": [[127, 12, 139, 20, 0], [149, 12, 161, 20, 0]], "gates": [[133, 18, 4.6], [155, 18, 4.6]], "molten": [{"wide": 0.34, "every": 4.0, "plate": 1.9, "line": [[133, 31.5], [133, 40], [133, 50], [133, 59.5]]}, {"wide": 0.34, "every": 4.0, "plate": 1.9, "line": [[155, 31.5], [155, 40], [155, 50], [155, 59.5]]}],
    "casts": [], "glow": [[133, 20.6, 5.0], [155, 20.6, 5.0]], "listed": [{"piece": "painted_foundry/brick/furnace", "at": [x, 16.7, 0.0], "size": 1.0, "turn": 0, "tip": 0} for x in (133, 155)], "trees": [], "forest": [], "crowns": {}, "stones": [], "spots": [], "built": [], "held": [], "decals": [], "forms": []}
rows = []
for k, v in plan.items():
    many = isinstance(v, list) and v and isinstance(v[0], (list, dict))
    rows.append(' "%s": %s' % (k, "[\n  " + ",\n  ".join(json.dumps(q) for q in v) + "\n ]" if many else json.dumps(v)))
open(R + "data/land/painted/foundry.json", "w").write("{\n" + ",\n".join(rows) + "\n}\n")
print(len(ramps), "ramps", rails)
