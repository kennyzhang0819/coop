"""Writes data/land/painted/last_gate.json: python3.13 tools/hd_map/painted/last_gate_plan.py, then last_gate_ground.py, bodies.py last_gate and light.py last_gate.
The land of the Last Stand: what stands where hangs on the names in the map's `scenery`, roads on its `roads`, paving on its `fort`.
`houses` are pieces of their own, since they burn in a run (view/hd_painted/gate.gd): [piece, what is left of it, x, y, turn, size, name]."""
import json
import math
import os
import random

import numpy as np
from scipy import ndimage as nd

import scenes
import strew

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "")
m = json.load(open(R + "data/maps/last_gate.json"))
C = np.array([[int(c) for c in r] for r in m["rows"]])
H, W = C.shape
r = random.Random(41)
props = scenes.Places(C)
T, L, O, S, P, G = "painted_gate/things/", "painted/leaves/", "painted/old/", "painted/stones/", "painted/props/", "painted/large/"
houses, trees, smokes, flats, moods, fires = [], [], [], [], [], []
lab, n_ = nd.label(C == 0)
BOX = [[b.start, a.start, b.stop, a.stop] for a, b in nd.find_objects(lab)]
SCENERY = {s["name"]: s for s in m["scenery"]}
water = [s["box"] for s in m["scenery"] if s["kind"] == "water"]


def plots(name, least=3):
    """The blocked places in the box of a name, with the middle of each."""
    x0, y0, x1, y1 = SCENERY[name]["box"]
    out = [b for b in BOX if b[0] >= x0 - 1 and b[1] >= y0 - 1 and b[2] <= x1 + 1 and b[3] <= y1 + 1 and least <= b[2] - b[0] < 14]
    if not out and least < 5:  # it has grown together with the forest or the mere: its box has a margin of one cell
        out = [[x0 + 1, y0 + 1, x1 - 1, y1 - 1]]
    return [(b, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for b in sorted(out)]


def cottages(*at):
    """5x5 each; two of them have grown together with the forest."""
    for x, y in at:
        assert not C[y:y + 5, x:x + 5].any(), (x, y)
    return [([x, y, x + 5, y + 5], x + 2.5, y + 2.5) for x, y in at]


def flat(b, grow=0):
    flats.append([b[0] - grow, b[1] - grow, b[2] + grow, b[3] + grow, 0])
    props.rooms.append([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2, max(b[2] - b[0], b[3] - b[1]) / 2])


def house(piece, ruin, x, y, turn=0, size=1.0, name=""):
    houses.append([piece, ruin, round(x, 2), round(y, 2), turn, size, name])
    props.taken.append((x, y))


def put(piece, x, y, turn=0, size=1.0, up=0.0, tip=0, sure=False):
    """sure: though it hides a cell."""
    n = len(props.listed)
    if sure and props.may(piece, x, y, turn, size, 0.0).startswith("hides"):
        return lies(piece, x, y, turn, size, up)
    props.one(piece, x, y, turn, size, up, 0.0)
    if tip and len(props.listed) > n:
        props.listed[-1]["tip"] = tip


def lies(piece, x, y, turn=0, size=1.0, up=0.0):
    """Without asking: for what is low."""
    props.listed.append({"piece": piece, "at": [round(x, 2), round(y, 2), round(up, 2)], "size": round(size, 2), "turn": round(turn) % 360, "tip": 0})


def tree(kind, x, y, size, turn=None):
    trees.append({"piece": "painted/trees/" + kind, "at": [round(x, 2), round(y, 2)], "size": size, "turn": r.randrange(-35, 36) if turn is None else turn, "foot": 0.0})


# --- the village and the cottages by the roads
for i, (b, x, y) in enumerate(plots("the village houses", 5) + cottages((10, 66), (11, 74), (113, 68), (114, 76))):
    flat(b)
    kind = ("cottage", "cottage_b", "cottage", "barn", "cottage_b", "cottage", "cottage", "cottage_b", "cottage_b", "cottage")[i % 10]
    house(kind, kind + "_ruin", x, y - 0.1, r.choice((-7, -3, 4, 8)), 1.0, "village")
    for p, u, v, t in ((L + "bush_b", -1.9, 1.75, 0), (P + "sacks", 1.8, 1.85, 0), (L + "bush_a", -1.8, -1.7, 0), (L + "fern_a", 1.8, -1.8, 0))[i % 2::1]:
        put(p, x + u, y + v, t, 0.62, sure=True)
# --- the mill
for b, x, y in plots("the mill"):
    flat(b)
    house("windmill", "windmill_ruin", x, y + 0.2, 0, 1.0, "mill")
    for p, u, v, t in ((P + "handcart", 2.6, 2.6, -24), (P + "sacks", -3.2, 2.6, 0), (P + "logs", -3.1, -1.6, 80), (P + "barrels", 3.3, -0.6, 0), (L + "bush_a", 3.4, -3.2, 0), (L + "bush_b", -3.5, -3.3, 0), (P + "fence_b", -0.4, 3.6, 3)):
        put(p, x + u, y + v, t)
# --- the town inside
INSIDE = {"houses by the inner north gate, west": ("town_a", "town_ruin"), "houses by the inner north gate, east": ("town_b", "town_ruin"), "the stables": ("barn", "barn_ruin"), "the cooper's": ("town_c", "town_ruin"),
          "the bakery": ("town_b", "town_ruin"), "the net house": ("cottage_b", "cottage_b_ruin"), "the smithy": ("town_c", "town_ruin"), "the guard house": ("town_a", "town_ruin"), "the chapel": ("chapel", "chapel_ruin"), "the boat house": ("barn", "barn_ruin")}
BESIDE = {"the cooper's": ((P + "barrels", -1.5, 2.3, 0), (P + "barrel_lies", 1.4, 2.4, 20)), "the stables": ((P + "hay", -1.5, 2.1, 0), (P + "sacks", 1.5, 2.2, 0)), "the net house": ((P + "traps", 1.4, 1.95, 4),), "the smithy": ((P + "logs", -1.3, 1.9, 0),)}
for name, (kind, ruin) in INSIDE.items():
    for b, x, y in plots(name)[:1]:
        flat(b)
        house(kind, ruin, x, y - 0.15, 90 if name == "the boat house" else 0, 1.0 if kind != "barn" else 0.96, "town")
        for p, u, v, t in BESIDE.get(name, ()):
            put(p, x + u, y + v, t, 0.8, sure=True)
for b, x, y in plots("the well house"):
    flat(b)
    put(P + "well", x, y, 0, 0.95, sure=True)
for b, x, y in plots("the store"):
    flat(b)
    for p, u, v, t in ((P + "crates", -0.4, -0.5, 8), (P + "sacks", 0.5, 0.7, 0)):
        put(p, x + u, y + v, t, 0.9, sure=True)
# --- market, camp, yards and lamps, as far as the map has cells for them
BY_SIZE = {"market": {(4, 4): "fountain", (3, 2): ("market_a", "market_b", "market_c"), (2, 3): "market_c"}}
known = {tuple(q[2:4]) for q in houses}
stalls = 0
for b in BOX:
    w, h = b[2] - b[0], b[3] - b[1]
    x, y = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    if not (28 < x < 100 and 40 < y < 103) or max(w, h) > 4 or any(math.hypot(x - a, y - c) < 1.5 for a, c in props.taken) or any(f[0] <= b[0] and f[1] <= b[1] and f[2] >= b[2] and f[3] >= b[3] for f in flats):
        continue
    flat(b)
    if (w, h) == (1, 1):
        if 55 < x < 73 and 76 < y < 88 or int(x + y) % 2:
            props.put("lamp", x, y, 0, 1.0, 0.0)
        else:
            lies(P + "campfire", x, y, 0, 0.72)
            fires.append([x, y, 0.1, 0.8])
            props.lamps.append([x, y + 0.3, 3.4, "#d09a34", 0.05])
    elif y < 57 and x > 64:
        if w >= 4 and h >= 4:
            put(T + "fountain", x, y, 0, 0.95, sure=True)
        else:
            put(T + ("market_a", "market_b", "market_c")[stalls % 3], x, y, 90 if h > w else 0, 0.9, sure=True)
            stalls += 1
    elif y < 57:
        for p, u, v, t in (((P + "tent", 0.9, 0.1, 12), (P + "handcart", -1.1, 0.5, 60)), ((P + "crates", 0, 0, 6),), ((P + "tent", 0, 0, -14),))[stalls % 3 if w < 4 else 0]:
            put(p, x + u, y + v, t, 0.85, sure=True)
        stalls += w < 4
    elif x < 64:
        put(P + "logs", x - (0.7 if w > 3 else 0), y, 4)
        if w > 3:
            put(P + "stump", x + 1.2, y + 0.2, 0, 0.7, sure=True)
    else:
        put(P + ("scarecrow" if w > 3 else "hives"), x, y, 0, 1.0)
        if w > 3:
            put(P + "barrels", x - 1.2, y, 0, 0.9)
for b, x, y in [q for q in [(b, (b[0] + b[2]) / 2, (b[1] + b[3]) / 2) for b in BOX] if q[0][2] - q[0][0] <= 3 and q[2] < 22 and 62 < q[1] < 80]:
    flat(b)
    if b[2] - b[0] == 1:
        props.put("lamp", x, y, 0, 1.0, 0.0)
    else:
        put(P + "well", x, y, 0, 1.0, sure=True)
# --- the fields: rows of what grows, walked through
for name, kind in (("the mill's field", "low_wheat"), ("the northern field", "low_wheat"), ("the western field", "low_stubble"), ("the eastern field", "low_cabbage")):
    x0, y0, x1, y1 = SCENERY[name]["box"]
    for j in range(int((y1 - y0) // 3.2)):
        for i in range(int((x1 - x0) // 4)):
            x, y = x0 + 1.0 + 4.0 * i + 2, y0 + 0.4 + 3.2 * j + 1.6
            if x + 2 <= x1 + 1 and (C[int(y) - 1:int(y) + 2, max(0, int(x) - 2):int(x) + 2] == 1).all() and r.random() > 0.08:
                lies(T + kind, x, y, r.choice((0, 180)), 1.0, -0.01)
# --- the orchard, the knolls, the shrine
for b, x, y in plots("the orchard", 1):
    if b[2] - b[0] <= 1:
        flat(b)
        tree("wood_" + "ab"[int(x) % 2], x, y, 0.52)
        for k in range(3):
            lies("painted/posies/bed_" + "ab"[k % 2], x + math.cos(k * 2.1) * 1.3, y + 0.9 + math.sin(k * 2.1) * 0.8, r.randrange(360), 0.8)
for name in ("the western knoll", "the shrine hill", "the eastern knoll"):
    b = max((q for q in BOX if q[0] >= SCENERY[name]["box"][0] - 1 and q[1] >= SCENERY[name]["box"][1] - 1 and q[2] <= SCENERY[name]["box"][2] + 1 and q[3] <= SCENERY[name]["box"][3] + 1), key=lambda q: (q[2] - q[0]) * (q[3] - q[1]), default=None)
    if not b:
        continue
    x, y = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    flat(b)
    if name == "the shrine hill":
        put("painted/ruin/shrine", x, y - 0.4, sure=True)
        props.put("lamp", x + 1.8, y + 0.6, 0, 1.0, 0.0)
    else:
        for i in range(5):
            a = i * 1.257 + 0.5
            put(O + "menhir_" + "abcab"[i], x + math.cos(a) * (b[2] - b[0]) * 0.30, y + math.sin(a) * (b[3] - b[1]) * 0.24, r.randrange(-20, 20), r.uniform(0.75, 1.0), -0.1, sure=True)
    for i in range(8):
        a = i * 0.785
        put((S + "scree_a", L + "fern_a", S + "stone_a", L + "bush_a")[i % 4], x + math.cos(a) * (b[2] - b[0]) * 0.42, y + math.sin(a) * (b[3] - b[1]) * 0.40, r.randrange(360), 0.9)
    props.taken.append((x, y))

# --- roads: outside a worn way, inside a paved street; the village street; footpaths
way = {q["name"]: q["line"] for q in m["roads"]}
cut = {"north": lambda p: p[1] < 41, "west": lambda p: p[0] < 31, "east": lambda p: p[0] > 97}
roads = [{"wide": 2.5, "line": [p for p in way[n] if cut[n](p)]} for n in way]
for n, edge in (("north", [72, -6]), ("west", [-6, 51]), ("east", [134, 90])):
    roads[list(way).index(n)]["line"].insert(0, edge)
streets = [{"wide": 2.6, "line": [[64, 38], [64, 50], [64, 62]]}, {"wide": 2.6, "line": [[28, 74], [40, 74], [51, 74]]}, {"wide": 2.6, "line": [[100, 74], [88, 74], [77, 74]]}]
roads.append({"wide": 1.5, "line": [[55, 15.6], [64, 15.2], [71, 15.6], [78, 15.4], [86, 15.8]]})
ring = [[37, 99], [37, 74], [37, 47], [64, 47], [91, 47], [91, 74], [91, 99]]  # worn by those who go round
squares = [[64.0, 81.7, 5.6, 0, 0.04]]
fx, fy = next(((q["at"][0], q["at"][1] + 0.0) for q in props.listed if q["piece"].endswith("fountain")), (85.0, 50.0))
floors = [[fx, fy, 5.0, 0.16]]
trails = [{"wide": 0.5, "line": [[54, 16], [47, 20], [42, 22], [37, 25]], "lost": 0.3}, {"wide": 0.5, "line": [[35, 25], [32, 24], [26, 22]], "lost": 1.0}, {"wide": 0.5, "line": [[88, 17], [95, 20], [99, 17]], "lost": 0.5},
          {"wide": 0.5, "line": [[18, 64], [15, 72], [18, 80]], "lost": 0.5}, {"wide": 0.5, "line": [[107, 78], [111, 74], [112, 70]], "lost": 0.4}, {"wide": 0.5, "line": [[18, 80], [17, 85]], "lost": 1.0},
          {"wide": 0.6, "line": [[60, 95], [57, 95], [54.5, 105]], "lost": 0.1}, {"wide": 0.6, "line": [[37, 96], [48, 94.5], [60, 95], [72, 95.5], [84, 95], [91, 96]], "lost": 0.15}, {"wide": 0.5, "line": [[72, 96], [74, 100], [73, 104]], "lost": 0.1}]
inner = [50.0, 60.0, 78.0, 89.0]  # paved from wall to wall
town = [31.0, 41.0, 97.0, 104.0]  # trodden earth, grass only in its corners
trod = [[64, 31, 12.0], [21, 74, 10.0], [107, 74, 10.0]]  # where armies have stood
# --- what lies about: low things, by where they belong
MUD = ("low_rope", "wheel_lies", "planks", "sherds", "low_tools")
KEPT = ("low_straw", "low_arrows", "low_shields", "low_straw", "low_ladder", "low_arrows")
camps = []  # of those who hold the walls: all along their foot, never in a street
spots = [(x, 43.6, 0) for x in range(35, 96, 7)] + [(33.4, y, 90) for y in range(48, 101, 7)] + [(94.6, y, 90) for y in range(48, 101, 7)] + [(x, 101.2, 0) for x in range(62, 75, 7)]
for i, (x, y, t) in enumerate(spots):
    x, y = x + r.uniform(-1, 1) * (t == 0), y + r.uniform(-1, 1) * (t == 90)
    if min(abs(x - 64) + (y > 60) * 99, abs(y - 74)) < 5 or not strew.open_(C.tolist(), x, y, 1.4) or any(math.hypot(x - a, y - b) < 3.0 for a, b in props.taken):
        continue
    lies(T + KEPT[i % 6], x, y, t + r.randrange(-14, 15) + 180 * (i % 2), 1.0)
    camps.append((x, y))
for x, y, kind in m["fort"]["guns"]:
    lies(T + "low_shot", x + (1.9 if x < 64 else -1.9), y + 1.3, r.randrange(-25, 25), 0.95)
    camps.append((x, y))
for x, y, t in ((58.5, 33.5, 8), (69.5, 33.5, -8), (55.0, 35.2, 4), (73.0, 35.2, -5), (24.5, 68.0, 80), (24.5, 80.5, 98), (103.5, 68.0, 96), (103.5, 80.5, 84)):
    if strew.open_(C.tolist(), x, y, 1.2):
        lies(T + "low_stakes", x, y, t, 1.0)
        camps.append((x, y))
for x, y in ((61.0, 30.0), (68.0, 28.5), (19.5, 76.5), (108.5, 72.0)):
    lies(T + "low_shields", x, y, r.randrange(360), 0.9)
busy = [(x, y, 4.0) for x, y in camps] + [(x, y, 3.0) for x, y in props.taken] + [(x, y, 3.0) for x, y, *_ in [f for f in floors]]
done = []
for _ in range(4000):
    x, y = r.uniform(33, 95), r.uniform(43, 102)
    if inner[0] - 3 < x < inner[2] + 3 and inner[1] - 4 < y < inner[3] + 3 or not strew.open_(C.tolist(), x, y, 1.6) or strew.to_road(roads + streets, x, y) < 1.2 or any(math.hypot(x - a, y - b) < q for a, b, q in busy) or any(math.hypot(x - a, y - b) < 8.5 for a, b in done):
        continue
    done.append((x, y))
    for k in range(r.randint(1, 3)):
        put(P + r.choice(MUD), x + r.uniform(-1.2, 1.2), y + r.uniform(-1, 1), r.randrange(360), 0.9)
theme = lambda x, y, side="": ("woodcutter", "camp", "bees", "king", "hand") if y < 60 else ("fisher", "woodcutter", "hand", "camp")
print("rim", props.rim(5, 17.0, theme, water), "shores", props.shores(2, [[32, 103, 96, 120]], 13, scenes.SHORES))
off = [(x, y, 4) for x, y in props.taken] + [(SCENERY[n]["box"][0] + 7, SCENERY[n]["box"][1] + 5, 9) for n in SCENERY if SCENERY[n]["kind"] == "field"] + [(64, 72, 42)] + [(x, y, q) for x, y, q in trod]
print("low", props.low(9, 9.0, off, roads, strew))

# --- meadows: flowers in drifts, other grass
q_ = random.Random(77)
swards = [["clover", 42, 32, 11], ["dry", 24, 50, 6], ["mown", 90, 14, 12], ["dry", 110, 30, 7], ["clover", 106, 96, 10], ["mown", 20, 20, 10], ["clover", 50, 27, 9]]
spots = []
for _ in range(3000):
    x, y = q_.uniform(8, W - 8), q_.uniform(8, 102)
    if 27 < x < 101 and 37 < y < 106 or not strew.open_(C.tolist(), x, y, 2.0) or strew.to_road(roads, x, y) < 2.0 or any(math.hypot(x - a, y - b) < q + 2 for a, b, q in trod) or any(math.hypot(x - a, y - b) < 9 for a, b in spots) or any(s["kind"] == "field" and s["box"][0] - 1.5 < x < s["box"][2] + 1.5 and s["box"][1] - 1.5 < y < s["box"][3] + 1.5 for s in m["scenery"]):
        continue
    spots.append((x, y))
drifts = 0
for i, (x, y) in enumerate(spots):
    kinds = (("posies/bed_a", "posies/bed_a", "bells/bed_a"), ("bells/bed_a", "bells/bed_b"), ("posies/bed_b", "posies/bed_a"))[i % 3]
    a, long = q_.uniform(-0.5, 0.5) + q_.choice((0.3, 2.6)), q_.uniform(2.5, 6)
    for _ in range(q_.randint(6, 12)):
        t, s_ = max(-1.3, min(1.3, q_.gauss(0, 0.55))) * long, q_.gauss(0, 0.8)
        u, v = x + math.cos(a) * t - math.sin(a) * s_, y + math.sin(a) * t * 0.8 + math.cos(a) * s_
        if strew.open_(C.tolist(), u, v, 1.0) and strew.to_road(roads, u, v) > 0.5:
            lies("painted/" + q_.choice(kinds), u, v, q_.randrange(360), q_.uniform(0.75, 1.05))
            drifts += 1
print(len(spots), "meadows,", drifts, "flowers")

# --- reeds and lilies, the forest
wet = nd.distance_transform_edt(C == 0)


def wild(kinds, count, up, size, apart, lo, hi, box):
    got, x0, y0, x1, y1 = [], *box
    all_ = [(x, y) for y in range(max(0, y0), min(H, y1)) for x in range(max(0, x0), min(W, x1)) if lo < wet[y, x] <= hi]
    r.shuffle(all_)
    for x, y in all_:
        if len(got) >= count:
            break
        u, v = x + r.random(), y + r.random()
        if any(math.hypot(u - a, v - b) < apart for a, b in got) or any(math.hypot(u - q["at"][0], v - q["at"][1]) < 2.2 for q in props.listed if "jetty" in q["piece"] or "boat" in q["piece"]) or any(b[0] - 1 < u < b[2] + 1 and b[1] - 1 < v < b[3] + 1.0 for b in flats):
            continue
        got.append((u, v))
        lies(r.choice(kinds), u, v, r.randrange(360), r.uniform(*size), up)


SEA = [0, 104, 128, 126]
wild(["painted/green/pad_a", "painted/green/pad_b"], 26, -0.68, (0.9, 1.3), 2.6, 1.5, 5.0, SEA)
wild(["painted/green/reed_a", "painted/green/reed_b"], 46, -0.75, (1.0, 1.5), 1.6, 0.9, 1.9, SEA)
wild(["painted/bloom/lily_a", "painted/bloom/lily_b"], 12, -0.68, (0.9, 1.3), 3.0, 1.5, 6.0, SEA)
crowns = json.load(open(R + "art3d/hd/painted/crowns.json"))
g = random.Random(12)
B = np.pad(C, 16, mode="edge")
B[:16, 16 + 68:16 + 76] = np.maximum(B[:16, 16 + 68:16 + 76], 1)
walk = nd.distance_transform_edt(B == 0)
lakes = np.zeros(B.shape, bool)
lakes[103 + 16:, :] = B[103 + 16:, :] == 0
for b in BOX:
    if b[1] >= 97 and b[3] <= 110 and b[2] - b[0] < 14:
        lakes[b[1] + 16:b[3] + 16, b[0] + 16:b[2] + 16] = False
dry = nd.distance_transform_edt(~lakes)
forest, near = [], {}
for _ in range(70000):
    x, y = g.uniform(-11, W + 11), g.uniform(-11, H + 11)
    i, j = int(y) + 16, int(x) + 16
    d = walk[i, j]
    if d < 2.6 or dry[i, j] < 3.0 or any(math.hypot(x - a, y - b) < q + 1.0 for a, b, q in props.rooms) or (B[max(0, i - 6):i, j - 2:j + 3] > 0).any():
        continue
    gap = 2.7 if d < 7 else 3.5
    cell = (int(x // 4), int(y // 4))
    if any(math.hypot(x - q[1], y - q[2]) < gap for a in (-1, 0, 1) for b in (-1, 0, 1) for q in near.get((cell[0] + a, cell[1] + b), ())):
        continue
    kind = g.choices(["wood_a", "wood_b", "fir_a", "fir_b"], (4, 3, 2, 2))[0]
    size, turn = round(g.uniform(0.85, 1.2) * (0.85 if kind[0] == "f" else 1), 2), g.randrange(-35, 36)
    a = math.radians(turn)

    def room(bx, by, bz, br):
        u, v = x + (bx * math.cos(a) + by * math.sin(a)) * size, y + (-bx * math.sin(a) + by * math.cos(a)) * size
        return walk[min(H + 31, max(0, int(v) + 16)), min(W + 31, max(0, int(u) + 16))] - br * size
    if min(room(*q) for q in crowns[kind]) < 0.75:
        continue
    q = [kind, round(x, 2), round(y, 2), size, turn]
    forest.append(q)
    near.setdefault(cell, []).append(q)

moods = [["middle", 100, 20, 34], ["south", 20, 96, 30], ["south", 108, 98, 30], ["middle", 24, 44, 20]]
fort = m["fort"]
plan = {"theme": "painted_gate", "ground": "painted_gate/", "seed": 18, "shade": [0.667, -0.48], "roads": roads, "streets": streets, "ring": ring, "inner": inner, "town": town, "trampled": trod, "floors": floors, "squares": squares, "plates": [], "stairs": [],
        "paving": [[64, 60, 400, 0.30], [72, 15, 16, 0.55], [64, 36, 9, 0.75], [25, 74, 9, 0.75], [103, 74, 9, 0.75]], "fort": fort, "furrows": [s["box"] + [int(s["name"] in ("the mill's field", "the northern field"))] for s in m["scenery"] if s["kind"] == "field"], "moods": moods, "smokes": smokes, "fires": fires, "trees": trees, "forest": forest, "crowns": crowns,
        "trails": trails, "swards": swards, "listed": props.listed, "houses": houses, "courts": [], "dark": [[0, 108, 128, 140]], "camps": [], "glow": [], "blight": [], "level": [], "nooks": props.nooks + flats, "flats": props.nooks + flats, "slabs": [], "bare": [],
        "gates": [[x, y, min(q + 0.4, 6.0)] for x, y, q in props.rooms], "lamps": props.lamps, "stones": [], "spots": [], "built": [], "held": [], "decals": [], "forms": [], "paths": []}
text = []
for a, v in plan.items():
    many = isinstance(v, list) and v and isinstance(v[0], (list, dict))
    text.append(' "%s": %s' % (a, "[\n  " + ",\n  ".join(json.dumps(q) for q in v) + "\n ]" if many else json.dumps(v)))
open(R + "data/land/painted/last_gate.json", "w").write("{\n" + ",\n".join(text) + "\n}\n")
print(len(props.listed), "pieces,", len(houses), "houses,", len(forest), "crowns,", len(props.out), "left out:", props.out)
