"""Writes data/land/painted/mesa.json: ways, stairs, water and what stands there. python3.13 tools/hd_map/painted/mesa_plan.py, then mesa_ground.py.
So far only the great ramp and its canyon are dressed."""
import json
import os
import random

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "")
r = random.Random(7)
M, L = "painted_mesa/", "painted/leaves/"
old = json.load(open(R + "data/land/mesa.json"))
listed, trees, casts, glow = [], [], [], []


def put(piece, x, y, up=0.0, size=1.0, turn=0, tip=0, cast=None):
    listed.append({"piece": piece, "at": [x, y, up], "size": size, "turn": turn % 360, "tip": tip})
    if cast:
        casts.append([x, y, cast[2], cast[0], cast[1]])  # where, narrower by, how high, how wide


# the gate of the great ramp: two posts with cloth about them, fire before them
for x, t in ((79.7, 4), (95.1, -3)):
    put(M + "old/pylon", x, 53.9, 0.0, 1.0, t, 0, (6.0, 1.0, 0.25))
    put(M + "cloth/band", x, 53.9, 0.0, 1.0, t)
    put(M + "sun/cap", x, 53.9, 0.0, 1.0, t)
for x in (82.9, 93.1):
    y = 51.2
    put(M + "old/bowl", x, y, 0.0, 1.0, 0, 0, (0.9, 0.45, 0))
    put(M + "fire/fire", x, y, 0.0, 1.0)
    glow.append([x, y, 3.2])
put(M + "old/pylon_b", 81.2, 46.3, 0.0, 1.0, 12, 0, (3.0, 0.9, 0.2))
put(M + "old/pylon_b", 94.9, 46.6, 0.0, 1.0, -160, 0, (3.0, 0.9, 0.2))
for p, x, y, s in (("jar_a", 78.0, 54.9, 1.0), ("jar_b", 78.7, 55.5, 1.0), ("jar_b", 77.4, 55.4, 1.1), ("jar_a", 96.9, 53.2, 0.9)):
    put(M + "old/" + p, x, y, 0.0, s, r.randrange(360), 0, (0.8, 0.35, 0))
# the sun that fell
put(M + "sun/disc", 77.3, 60.3, 0.95, 1.25, 20, -30, (2.6, 1.7, 0.3))
put(M + "stones/scree_b", 77.8, 61.4, -0.05, 1.0, 40)
put(M + "stones/scree_a", 74.2, 61.6, -0.05, 1.0, 160)
# the spring under the eastern wall
for k, x, y, s, t in (("palm_b", 97.5, 65.4, 1.0, 30), ("palm_a", 95.3, 66.9, 0.85, 15), ("palm_b", 97.2, 58.2, 0.95, 30)):
    trees.append({"piece": M + "palms/" + k, "at": [x, y], "size": s, "turn": t, "foot": -0.15})
for x, y in ((97.2, 58.2),):  # one stands on stones in the water
    for dx, dy, q in ((-0.7, 0.3, 0.9), (0.6, 0.4, 1.0), (0.1, 0.8, 0.8), (0.1, -0.7, 0.9)):
        put(M + "stones/stone_" + r.choice("abc"), round(x + dx, 2), round(y + dy, 2), -1.0, q, r.randrange(360))
for k, x, y, s in (("fern_a", 99.4, 63.5, 1.1), ("bush_b", 98.4, 66.2, 1.0), ("fern_b", 96.4, 66.6, 1.1), ("bush_a", 99.9, 60.6, 1.0), ("fern_b", 99.6, 57.6, 1.0)):
    put(L + k, x, y, -0.2, s, r.randrange(360))
for k, x, y in (("reed_a", 98.3, 60.2), ("reed_b", 97.3, 63.9), ("reed_a", 94.2, 65.4), ("reed_b", 95.6, 57.2)):
    put("painted/green/" + k, x, y, -0.75, 1.1, r.randrange(360))
for x, y in ((95.3, 60.2), (96.1, 62.7), (95.7, 58.0)):
    put("painted/green/pad_" + r.choice("ab"), x, y, -0.68, 1.1, r.randrange(360))

for p, x, y, s in (("stone_a", 92.5, 58.2, 0.8), ("stone_c", 92.8, 61.0, 0.6), ("stone_b", 92.6, 63.7, 0.85), ("stone_a", 92.4, 65.6, 0.6), ("stone_b", 93.3, 66.7, 1.2), ("stone_a", 95.1, 67.2, 1.1), ("stone_c", 97.0, 67.1, 1.2)):
    put(M + "stones/" + p, x, y, 0.0, s, r.randrange(360), 0, (0.5, 0.4, 0))
for k, x, y in (("reed_a", 93.9, 59.4), ("reed_b", 93.9, 62.4)):
    put("painted/green/" + k, x, y, -0.75, 1.0, r.randrange(360))
put(L + "fern_a", 92.7, 59.6, 0.0, 0.8, 30)
put(L + "fern_b", 92.7, 62.4, 0.0, 0.8, 200)
# dry scrub on the rock
for x, y in ((78.9, 43.4), (74.3, 50.8), (99.5, 45.9), (64.4, 52.6), (108.3, 51.2)):
    put(L + r.choice(("bush_a", "bush_b")), x, y, None, round(r.uniform(0.8, 1.15), 2), r.randrange(360))
    put(M + "stones/stone_" + r.choice("abc"), round(x + r.uniform(0.7, 1.3), 2), round(y + r.uniform(-0.6, 0.6), 2), None, round(r.uniform(0.7, 1.2), 2), r.randrange(360))

# what grows without water: on the rock, and at its foot where nobody walks
for p, x, y, s in (("dry/thorn_a", 76.6, 47.6, 1.0), ("dry/thorn_b", 100.8, 50.6, 1.1), ("dry/thorn_b", 74.8, 64.0, 0.9), ("cactus/cactus_a", 81.0, 44.4, 0.95), ("cactus/cactus_b", 96.9, 46.2, 1.0),
        ("cactus/cactus_a", 104.6, 50.4, 1.0), ("cactus/barrel", 82.0, 45.6, 1.0), ("cactus/barrel", 98.0, 45.0, 1.0), ("cactus/cactus_b", 70.6, 52.0, 1.1), ("cactus/barrel", 66.5, 51.0, 1.1)):
    put(M + p, x, y, None, s, r.randrange(-30, 30))
put(M + "cactus/barrel", 77.9, 57.3, 0.0, 0.9, 40, 0, (0.6, 0.5, 0))

roads = [{"wide": 2.4, "line": [[64.5, 30], [72, 33], [80, 34.5], [88, 36]]}, {"wide": 2.4, "line": [[111.5, 30], [104, 33], [96, 34.5], [88, 36]]},
    {"wide": 2.2, "line": [[88, 36], [88, 46], [87.6, 55], [86, 61], [84.4, 67], [84, 73], [85, 79], [87.5, 85], [88, 92]]}]
roads += [{"wide": 1.9, "line": p} for p in old["paths"][3:]]
plan = {"theme": "painted_mesa", "seed": 15, "shade": [0.667, -0.48], "roads": roads, "sunk": [[-20, 148, 196, 180], [93, 56, 100, 67]], "flats": [[77.6, 49.5, 83.9, 56.5, 0], [92.0, 49.5, 98.4, 55.5, 0], [72.6, 56.5, 80, 63, 0], [91.0, 55.5, 93.6, 68, 0]],
    "steps": [[84, 38, 92, 55]], "courts": [[80, 54.5, 95, 62], [80, 31, 96, 38]], "casts": casts, "glow": glow, "trees": trees, "forest": [], "listed": listed, "slabs": [],
    "crowns": {k: v for k, v in json.load(open(R + "art3d/hd/painted/crowns.json")).items() if k.startswith("palm")},
    "stones": [[97.2, 58.3, 1.2]], "spots": [], "built": [], "held": [], "decals": [], "forms": []}
rows = []
for k, v in plan.items():
    many = isinstance(v, list) and v and isinstance(v[0], (list, dict))
    rows.append(' "%s": %s' % (k, "[\n  " + ",\n  ".join(json.dumps(x) for x in v) + "\n ]" if many else json.dumps(v)))
open(R + "data/land/painted/mesa.json", "w").write("{\n" + ",\n".join(rows) + "\n}\n")
