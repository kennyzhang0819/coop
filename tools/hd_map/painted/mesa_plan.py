"""Writes data/land/painted/mesa.json: ways, stairs, water and what stands there. python3.13 tools/hd_map/painted/mesa_plan.py, then mesa_ground.py."""
import json
import math
import os
import random

import strew

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "")
r = random.Random(7)
M, L = "painted_mesa/", "painted/leaves/"
listed, trees, casts, glow, fires, gates = [], [], [], [], [], []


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
    fires.append([x, y, 0.88, 1.35])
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

# the temple: three steps, a gate with a bell, fires and cloth
T = M + "temple/"
TX, TY = 95.5, 108.5
put(T + "mount", TX, TY, 0.0, 1.0, 0)
put(T + "gate", TX, TY - 0.05, 3.2, 0.88)
put(M + "sun/bell", TX, TY - 0.05, 4.13, 0.88)
for s in (-1, 1):
    put(M + "cloth/frieze", TX + s * 3.1, TY + 1.74, 1.55)
    put(M + "cloth/frieze", TX + s * 3.5, TY + 2.54, 0.42)
    put(M + "sun/eye", TX + s * 5.35, TY + 2.52, 0.55, 0.62)
    put(M + "old/bowl", TX + s * 3.75, TY + 0.3, 2.15, 0.9)
    put(M + "old/bowl", TX + s * 5.5, TY - 1.5, 1.05, 0.9)
    fires += [[TX + s * 3.75, TY + 0.3, 2.95, 1.2], [TX + s * 5.5, TY - 1.5, 1.85, 1.2]]
    put(T + "column_b", TX + s * 2.6, TY + 2.98, 0.0, 0.7, 20 * s)
    put(T + "column_a", TX + s * 4.4, TY + 3.0, 0.0, 0.85, 8 * s, 0, (2.4, 0.4, 0))
put(M + "sun/eye", TX, TY + 0.42, 5.52, 0.5, 0)
put(T + "column_b", 103.1, 109.6, 0.0, 0.75, 30)
casts += [[TX + x, TY + 0.2, 0.35, 3.4, 2.3] for x in (-4.0, -2.0, 0.0, 2.0, 4.0)]
# the hanging tombs: doors and a sleeper's face in the cliff west of the basin
for p, x, y, s, t in (("front_b", 34.6, 129.4, 1.0, 0), ("front_a", 40.3, 128.7, 1.0, 0), ("head", 47.6, 128.1, 1.05, 0), ("front_a", 53.6, 127.7, 0.95, 0), ("front_b", 59.2, 128.9, 1.0, 0)):
    put(M + "tombs/" + p, x, y, 0.0, s, t)
    if p != "head":
        w, h = (2.5, 2.7) if p == "front_a" else (1.35, 2.25)
        listed.append({"piece": M + "dark/door", "at": [x, y + 0.12, 0.2], "size": [w * s, h * s, 1.0], "turn": 0, "tip": 0})
    gates.append([x, y - 0.3, 2.0 if p == "front_b" else 2.5])
for x, y in ((37.4, 129.4), (43.2, 129.2), (50.6, 128.3), (56.4, 128.3)):
    put(M + "old/bowl", x, y, 0.0, 0.85)
    gates.append([x, y - 0.8, 1.5])
    fires.append([x, y, 0.75, 1.15])
    glow.append([x, y, 3.0])
# needles of rock that stand in the abyss
for x, y, h, s in ((9, 154.5, -6.2, 1.0), (40, 152.5, -6.0, 1.15), (55, 155.5, -6.8, 0.9), (63, 152.8, -6.6, 0.8), (116, 155.5, -6.3, 1.1), (126, 152.6, -6.8, 0.85), (143, 153.5, -5.9, 1.2), (168, 153, -6.6, 1.0), (97, 158.5, -6.9, 0.8)):
    put(M + "rocks/needle", x, y, h, s, r.randrange(360))

# all over the rock, where no one walks close behind
CELLS = [[int(q) for q in row] for row in json.load(open(R + "data/maps/mesa.json"))["rows"]]
free = lambda x, y, w, n, s_: all(CELLS[v][u] == 0 for v in range(max(0, int(y) - n), min(160, int(y) + s_)) for u in range(max(0, int(x) - w), min(176, int(x) + w + 1)))
grown = [(q["at"][0], q["at"][1]) for q in listed]
for _ in range(6000):
    x, y = round(r.uniform(2, 174), 1), round(r.uniform(3, 144), 1)
    if not free(x, y, 2, 5, 3) or 84 < x < 107 and 101 < y < 118 or any(math.hypot(x - a, y - b) < 5.5 for a, b in grown):
        continue
    grown.append((x, y))
    p = r.choice(("dry/thorn_a", "dry/thorn_b", "cactus/cactus_a", "cactus/cactus_b", "cactus/barrel", "cactus/barrel"))
    put(M + p, x, y, None, round(r.uniform(0.9, 1.2), 2), r.randrange(360) if "barrel" in p else r.randrange(-30, 30))
    if r.random() < 0.4:
        put(M + "stones/stone_" + r.choice("abc"), round(x + 1.3, 2), round(y + r.uniform(-0.5, 0.5), 2), None, round(r.uniform(0.8, 1.2), 2), r.randrange(360))

# who lives here, as data/camps.json has it: what lies about them is low, since one walks there
camps, slabs = json.load(open(R + "data/camps.json"))["maps"]["mesa"], []


def lies(piece, x, y, size, turn, up=0.0):
    k = CELLS[int(y)][int(x)]
    if k in (1, 2) and not any(q == "brothers" and math.hypot(x - a, y - b + 4.5) < 2.6 for q, a, b in camps):  # their vent
        put(piece, round(x, 2), round(y, 2), round((2.0 if k == 2 else 0.0) + up, 2), round(size, 2), turn)


for n, (kind, x, y) in enumerate(camps):
    w = random.Random(n + 70)

    def about(q0, q1, a=None):
        a = w.uniform(0, 6.283) if a is None else a
        q = w.uniform(q0, q1)
        return x + math.cos(a) * q * 1.1, y + math.sin(a) * q * 0.9

    if kind == "bull":  # ribs the sun has bleached
        lies("painted/bones/ribs", *about(3.7, 4.0, 2.5 + n), 0.85, w.randrange(360), -0.16)
        lies("painted/bones/skull", *about(3.5, 3.8, 5.6 + n), 0.8, w.randrange(-40, 40), -0.08)
        for _ in range(2):
            lies("painted/bones/bones", *about(2.9, 4.2), w.uniform(0.9, 1.05), w.randrange(360))
    elif kind == "hexer":  # the one wet place far and wide
        for i in range(5):
            lies("painted/bog/cattail_" + "ab"[i % 2], *about(3.4, 4.0, i * 1.257 + 0.4), w.uniform(0.62, 0.72), w.randrange(360), -0.05)
        for i in range(3):
            lies(M + "stones/stone_" + w.choice("abc"), *about(3.8, 4.4), w.uniform(0.35, 0.5), w.randrange(360), -0.05)
    else:  # an altar sunk in the sand between the two, its paving broken about it
        lies(M + "temple/altar", x, y + 0.2, 1.0, w.randrange(360), -0.02)
        for i in range(7):
            lies(M + "stones/" + w.choice(("stone_a", "stone_c", "scree_b")), *about(4.2, 5.0, i * 0.898 + w.uniform(-0.2, 0.2)), w.uniform(0.4, 0.65), w.randrange(360), -0.05)
        for i in range(16):
            a, b = about(2.0, 4.0)
            slabs.append([round(a, 2), round(b, 2), round(w.uniform(0.45, 0.85), 2)])
# at the rim of the great sands in the south: a fallen giant's head, a post that marks an old road
put(M + "tombs/head", 93.2, 134.8, 2.0, 1.02, 10, -72)
put(M + "old/pylon", 134.0, 119.6, None, 1.0, 8)
put(M + "cloth/band", 134.0, 119.6, None, 1.0, 8)
put(M + "sun/cap", 134.0, 119.6, None, 1.0, 8)

roads = [{"wide": 2.4, "line": [[64.5, 30], [72, 33], [80, 34.5], [88, 36]]}, {"wide": 2.4, "line": [[111.5, 30], [104, 33], [96, 34.5], [88, 36]]},
    {"wide": 2.2, "line": [[88, 36], [88, 46], [87.6, 55], [86, 61], [84.4, 67], [84, 73], [85, 79], [87.5, 85], [88, 92]]}]
roads += [{"wide": 1.9, "line": p} for p in (((88, 92), (70, 112)), ((116, 98), (108, 118)), ((116, 77), (118, 72)), ((70, 112), (56, 138)), ((108, 118), (126, 136)), ((26, 140), (152, 140)), ((88, 96), (30, 96)),
    ((30, 96), (20, 40)), ((116, 99), (148, 99)), ((148, 99), (156, 46)), ((20, 36), (44, 28)), ((156, 40), (134, 30)), ((30, 96), (26, 130)), ((148, 100), (152, 132)))]
# few things in the great sands, half covered; and sand that the wind takes off the rims
q = random.Random(17)
MAP = json.load(open(R + "data/maps/mesa.json"))
kinds = (("drum", "tiles"), ("tiles", "jars"), ("drum", "jars", "tiles"), ("tiles", "tiles"))
for n, (x, y) in enumerate(strew.groups(q, CELLS, roads, strew.busy(MAP, camps) + [(95, 110, 13), (88, 46, 9), (88, 58, 8)], 15, 0.5)):
    for k, a, b in strew.about(q, x, y, kinds[n % 4], 0.8, 1.4):
        put(M + "relics/" + k, a, b, 2.0 if CELLS[int(y)][int(x)] == 2 else 0.0, round(q.uniform(0.9, 1.0), 2), q.randrange(360))
smokes = []
for _ in range(4000):
    x, y = q.uniform(8, 168), q.uniform(10, 142)
    if CELLS[int(y)][int(x)] == 0 and CELLS[int(y)][int(x) + 2] != 0 and not any(math.hypot(x - a[0], y - a[1]) < 17 for a in smokes):
        smokes.append([round(x, 1), round(y, 1), None, 5, round(q.uniform(6, 8), 1), 1.5, 1.9, "d8b98c", 0.40])
plan = {"theme": "painted_mesa", "seed": 15, "shade": [0.667, -0.48], "roads": roads, "sunk": [[-20, 145, 196, 180], [93, 56, 100, 67]], "abyss": [-20, 145, 196, 180], "pools": [[91, 54, 102, 69]], "fires": fires, "smokes": smokes, "gates": gates, "built_on": [[86, 102, 104, 116]],
    "river": [{"wide": 6.3, "line": [[-6, 141], [20, 138], [44, 139], [66, 140], [80, 143], [92, 146], [104, 143], [118, 139], [134, 138], [158, 139], [182, 141]]}, {"wide": 4.5, "line": [[90, 144], [92, 149], [92, 156]]}], "rugged": ["the hanging tombs"], "flats": [[77.6, 49.5, 83.9, 56.5, 0], [92.0, 49.5, 98.4, 55.5, 0], [72.6, 56.5, 80, 63, 0], [91.0, 55.5, 93.6, 68, 0]],
    "steps": [[84, 38, 92, 55]], "courts": [[84, 101, 107, 118], [80, 54.5, 95, 62], [80, 31, 96, 38]], "casts": casts, "glow": glow, "trees": trees, "forest": [], "listed": listed, "slabs": slabs, "camps": camps,
    "crowns": {k: v for k, v in json.load(open(R + "art3d/hd/painted/crowns.json")).items() if k.startswith("palm")},
    "stones": [[97.2, 58.3, 1.2]], "spots": [], "built": [], "held": [], "decals": [], "forms": []}
rows = []
for k, v in plan.items():
    many = isinstance(v, list) and v and isinstance(v[0], (list, dict))
    rows.append(' "%s": %s' % (k, "[\n  " + ",\n  ".join(json.dumps(x) for x in v) + "\n ]" if many else json.dumps(v)))
open(R + "data/land/painted/mesa.json", "w").write("{\n" + ",\n".join(rows) + "\n}\n")
