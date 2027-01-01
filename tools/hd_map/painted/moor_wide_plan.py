"""Writes data/land/painted/moor_wide.json: python3.13 tools/hd_map/painted/moor_wide_plan.py, then LAND=moor_wide ground.py and bodies.py.
Roads, floors, light and most scenes come by rule (rules.py, scenes.py). What is by hand hangs on the named places of the map's own
`scenery`, so that it moves with them."""
import json
import math
import os
import random

import numpy as np
from scipy import ndimage as nd

import moor_groups
import rules
import scenes
import strew

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "")
NAME = "moor_wide"
m = json.load(open(R + "data/maps/%s.json" % NAME))
camps = json.load(open(R + "data/camps.json"))["maps"][NAME]
land = rules.Land(m)
C, (H, W) = land.C, land.C.shape
k = land.lay()
r = random.Random(11)
props = scenes.Places(C)
trees, lamps, glow, level, courts, dark, flats, gates, moods, smokes = [], [], [], [], [], [], [], [], [], []
BOX = {s["name"]: s["box"] for s in m["scenery"]}
water = [s["box"] for s in m["scenery"] if s["kind"] == "water"]
L, O, S, P, T = "painted/leaves/", "painted/old/", "painted/stones/", "painted/props/", "painted/timber/"


def own(name):
    """The blocked cells of a place: their middle, and how far they go west, north, east, south of it."""
    x0, y0, x1, y1 = BOX[name]
    y, x = np.nonzero(C[y0:y1, x0:x1] == 0)
    lab, n = nd.label(C[y0:y1, x0:x1] == 0)
    big = 1 + int(np.argmax(nd.sum(C[y0:y1, x0:x1] == 0, lab, range(1, n + 1))))
    y, x = np.nonzero(lab == big)
    cx, cy = x0 + x.mean() + 0.5, y0 + y.mean() + 0.5
    return float(cx), float(cy), float(cx - x0 - x.min()), float(cy - y0 - y.min()), float(x0 + x.max() + 1 - cx), float(y0 + y.max() + 1 - cy)


FOOT = 0.0


def put(piece, x, y, up=0.0, size=1.0, turn=0, foot=None, tip=0):
    """There, or as far to the south of it as it has to be to hide nobody."""
    foot = FOOT if foot is None else foot
    for i in range(12):
        if not props.may(piece, x, y + i * 0.5, turn, size, foot):
            break
    before = len(props.listed)
    props.one(piece, x, y + (i * 0.5 if i < 11 else 0), turn, size, foot + up, foot)
    if tip and len(props.listed) > before:
        props.listed[-1]["tip"] = tip


def large(name, x, y, turn=0, but=()):
    """A group of moor_groups.py, as far to the south as its greatest piece has to be."""
    for i in range(12):
        first = moor_groups.placed(name, x, y + i * 0.5, turn)
        if not props.may(*first[0][:3], first[0][3], first[0][4], FOOT):
            break
    for piece, a, b, t, q, up in first:
        if piece.split("/")[-1] in but:
            continue
        n_ = len(props.listed)
        props.one(piece, a, b, t, q, FOOT + up, FOOT)
        if len(props.listed) == n_:
            continue
        if piece in moor_groups.FIRES:
            props.listed.append({"piece": "painted/lit/wick", "at": [round(a, 2), round(b, 2), round(FOOT + moor_groups.FIRES[piece][2] * q, 2)], "size": q, "turn": 0, "tip": 0})
            props.lamps.append([round(a, 2), round(b + 0.3, 2), 3.0, "#d09a34", FOOT + 0.05])
        if piece in moor_groups.SMOKE:
            u, v, h = moor_groups.SMOKE[piece]
            smokes.append([round(a + u, 1), round(b - v, 1), round(FOOT + h, 1), 5, 9, 2.4, 1.1, "c9c6c0", 0.5])


def tree(kind, x, y, size, foot, turn=None):
    t = r.randrange(-35, 36) if turn is None else turn
    trees.append({"piece": ("painted/elder/" if kind == "hollow" else "painted/trees/") + kind, "at": [round(x, 2), round(y, 2)], "size": round(size, 2), "turn": t, "foot": foot})


def tier_of(name):
    """2 where high ground lies round a place, else 0."""
    x, y, w, n, e, s_ = own(name)
    near_ = [int(C[int(y + b), int(x + a)]) for a, b in ((-w - 1.5, 0), (e + 1.5, 0), (0, -n - 1.5), (0, s_ + 1.5), (-w - 2.5, 0), (e + 2.5, 0))]
    return 2 if near_.count(2) > near_.count(1) else 0


def floor_of(name, grow=0):
    """The place as flat ground, as high as what lies round it."""
    global FOOT
    tier = tier_of(name)
    FOOT = float(tier)
    x0, y0, x1, y1 = BOX[name]
    y, x = np.nonzero(C[y0:y1, x0:x1] == 0)
    b = [int(x0 + x.min()) - grow, int(y0 + y.min()) - grow, int(x0 + x.max()) + 1 + grow, int(y0 + y.max()) + 1 + grow]
    flats.append(b + [tier])
    props.rooms.append([(b[0] + b[2]) / 2, (b[1] + b[3]) / 2, max(b[2] - b[0], b[3] - b[1]) / 2])
    return b


# the fallen abbey: what stands of its nave along the north, the tower at its east end, graves and a court of old flags before it
x, y, w, n, e, s = own("the fallen abbey")
b = floor_of("the fallen abbey")
courts.append([b[0] + 1, b[1] + 1, b[2] - 1, b[3] - 1])
for i, p in enumerate(("arch", "arch", "arch_b", "arch")):
    put("painted/abbey/" + p, x - 9.6 + 4.4 * i, y - n * 0.30)
put("painted/abbey/tower", x + 9.0, y - 0.2, 0, 0.78)
for i, (p, u, v, t) in enumerate((("low_a", -7.4, 3.6, 182), ("low_b", -1.0, 4.0, 4), ("low_a", 4.6, 3.8, 178), ("low_b", -11.0, 0.6, 92))):
    put("painted/abbey/" + p, x + u, y + v, 0, 1.0, t)
for u, v, q, t in ((-5.0, 1.2, 0.6, 5), (-2.8, 1.6, 0.55, -12), (1.4, 1.4, 0.6, 9), (3.2, 1.0, 0.5, -6)):
    put(O + "menhir_b", x + u, y + v, -0.3, q, t)
for p, u, v in ((S + "scree_a", 6.2, 2.4), (S + "scree_b", -8.6, 1.4), (L + "fern_a", -3.8, 2.6), (L + "bush_a", 2.4, 2.9), (L + "fern_b", 7.0, 3.0), (L + "bush_b", -9.4, 2.8)):
    put(p, x + u, y + v, 0, 1.1)
props.put("lamp", x - 0.6, y + 2.6, 0, 1.0, 0.0)
props.taken.append((x, y))
# the mill, burnt out, its wheel still stands; somebody lives beside it again
x, y, w, n, e, s = own("the mill")
floor_of("the mill")
large("mill", x - 1.0, y - 2.4)
for name, u, v in (("well", -3.8, 5.6), ("trader", 4.4, 4.6)):
    props.scene(name, x + u, y + v, 0, FOOT)
# the drowned wood: bare trees over a black floor, one hollow giant among them
x, y, w, n, e, s = own("the drowned wood")
floor_of("the drowned wood")
tree("fir_b", x - 2.0, y - 0.6, 0.9, FOOT)
for i in range(8):
    a = i * 0.785 + 0.3
    put("painted/snags/snag_" + "ab"[i % 2], x + math.cos(a) * w * 0.62, y + math.sin(a) * n * 0.55, -0.1, r.uniform(0.8, 1.1), r.randrange(360))
for i in range(14):
    a, q = i * 2.4, math.sqrt((i + 1) / 15)
    put(("painted/caps/cap_a", "painted/caps/cap_c", L + "fern_a", "painted/giants/cap_e")[i % 4], x + math.cos(a) * w * 0.75 * q, y + math.sin(a) * n * 0.75 * q, 0, r.uniform(0.9, 1.2), r.randrange(360))
moods.append(["south", x, y, 20])
# the dead forest, the same kin on dry ground
x, y, w, n, e, s = own("the dead forest")
floor_of("the dead forest")
for i in range(13):
    a, q = i * 2.4, math.sqrt((i + 0.6) / 13)
    u, v = x + math.cos(a) * w * 0.78 * q, y + math.sin(a) * n * 0.78 * q
    put("painted/snags/snag_" + "ab"[i % 2], u, v, -0.1, r.uniform(0.9, 1.25), r.randrange(360))
    put(("painted/trees/roots_a", L + "fern_b", "painted/caps/cap_b", "stump")[i % 4] if i % 4 < 3 else P + "stump", u + 1.5, v + 1.1, 0, 0.8, r.randrange(360))
# the cairn: graves under the one old tree
x, y, w, n, e, s = own("the cairn")
floor_of("the cairn")
put("painted/large/cairn", x, y - 0.3, 0, 0.72)
for i in range(11):
    a = i * 0.571 + 0.2
    if math.sin(a) > 0.6:
        continue
    put(O + ("menhir_a", "menhir_b")[i % 2], x + math.cos(a) * w * 0.7, y + math.sin(a) * n * 0.7, -0.3, r.uniform(0.5, 0.66), r.randrange(-25, 25))
for u, v, p in ((-1.6, 1.8, "painted/caps/cap_a"), (1.9, 1.5, L + "fern_a"), (0.2, 2.9, P + "milestone"), (-3.2, 3.4, L + "fern_b")):
    put(p, x + u, y + v, 0, 1.0)
glow.append([round(x, 1), round(y + 0.6, 1), 2.2])
# the standing stones between the starts
x, y, w, n, e, s = own("standing stones")
floor_of("standing stones")
for i in range(11):
    a = i * 0.571 + 0.3
    put(O + "menhir_" + "abcab"[i % 5], x + math.cos(a) * min(w, e) * 0.72, y + math.sin(a) * min(n, s) * 0.66, 0, r.uniform(0.8, 1.0), round(math.degrees(-a)) + 90, 2.0)
k["floors"].append([round(x, 1), round(y, 1), round(min(n, s) * 0.55, 1), 0.34])
props.taken.append((x, y))
# the ridge chapel: walls to the knee, a shrine where the altar was
x, y, w, n, e, s = own("the ridge chapel")
b = floor_of("the ridge chapel")
courts.append([b[0] + 1, b[1] + 1, b[2] - 1, b[3] - 1])
for p, u, v, t in (("painted/ruin/shrine", 0.2, -1.6, 0), ("painted/abbey/low_a", -4.4, -2.2, 2), ("painted/abbey/low_b", 4.0, -2.0, 176), ("painted/abbey/low_a", 5.6, 0.8, 90), ("painted/abbey/low_b", -6.0, 0.6, 92), ("painted/abbey/low_a", -2.8, 2.9, 183), ("painted/ruin/pillar_a", -2.0, 0.2, 15), ("painted/ruin/pillar_b", 2.4, 0.4, 40), (P + "milestone", 3.0, 2.6, -12), (L + "fern_a", -3.6, 1.0, 0), (L + "bush_a", 1.2, 2.2, 0), (S + "scree_b", 4.4, 2.0, 0)):
    put(p, x + u, y + v, 0, 1.0, t)
props.put("lamp", x - 0.4, y + 1.6, 0, 1.0, FOOT)
props.taken.append((x, y))
# the king's stones over the barrow: the tallest of the moor in a row, a door between them
x, y, w, n, e, s = own("the king's stones")
floor_of("the king's stones")
put(O + "door", x, y - 0.6, 0, 1.0)
for i, u in enumerate((-7.4, -5.2, -3.2, 3.2, 5.2, 7.4)):
    put(O + "menhir_" + "cacacb"[i], x + u, y - 0.2 + 0.25 * abs(i - 2.5), -0.1, 1.25 - 0.08 * abs(i - 2.5), r.randrange(-20, 20))
for p, u, v in ((P + "torso", -3.0, 2.0), (L + "fern_a", 1.6, 1.8), (L + "bush_b", 5.6, 1.9), ("painted/caps/cap_b", -5.8, 1.8)):
    put(p, x + u, y + v, 0, 0.9)
props.taken.append((x, y))
# the ferryman's house: half in the mud, his boats beside it, nets to dry
x, y, w, n, e, s = own("the ferryman's house")
floor_of("the ferryman's house")
large("shepherd", x - 2.4, y - 1.6, 0, ("fence_a", "fence_b", "hay", "campfire", "bench"))
for p, u, v, t, up in ((T + "boat", 4.8, 0.6, 62, 0.05), (T + "boat", 2.8, 2.9, 12, 0.05), (P + "net", -4.4, 3.0, 8, 0), (P + "traps", -0.6, 3.2, 0, 0), (P + "crate_open", 5.4, -2.0, 20, 0), (L + "bush_a", -6.0, -1.4, 0, 0)):
    put(p, x + u, y + v, up, 1.0, t)
props.put("lamp", x + 1.4, y + 0.4, 0, 1.0, 0.0)
props.taken.append((x, y))
# the leaning tower, that gives way to the east
x, y, w, n, e, s = own("the leaning tower")
floor_of("the leaning tower")
put("painted/abbey/tower", x - 0.6, y - 0.6, -0.35, 0.88, 90, tip=9)
for p, u, v, q in ((S + "scree_a", 3.6, 1.6, 1.2), (S + "scree_b", 4.2, -1.0, 1.1), ("painted/abbey/low_b", -3.4, 2.6, 1.0), (P + "drums", 2.4, 3.2, 0.9), (L + "fern_b", -3.0, 0.6, 1.0)):
    put(p, x + u, y + v, 0, q)
props.taken.append((x, y))
FOOT = 0.0
# the black pool and the bog
dark += [BOX["the black pool"], BOX["the bog"]]
x, y, w, n, e, s = own("the black pool")
for i, (p, u, v, q) in enumerate(((O + "menhir_c", -3, -1, 1.0), (O + "menhir_a", 0.5, 0.4, 1.0), (O + "menhir_b", -1.8, 2.2, 1.1), (T + "log", -7, 4.6, 1.0), (T + "log", 6.6, -5.2, 0.9))):
    put(p, x + u, y + v, -0.95, q, 30 * i)
for u, v in ((-w * 0.72, -n * 0.25), (e * 0.70, -n * 0.1), (-1, s * 0.66)):
    for i in range(40):  # towards the middle of the pool till its crown is over nobody, nor before him
        if not any(C[int(y + v + b), int(x + u + a)] for a in range(-5, 6) for b in range(-7, 5) if math.hypot(a, b * 0.8) < 5.6):
            break
        u, v = u * 0.96, v * 0.96
    tree("willow", x + u, y + v, 1.0, -0.45)
    for i in range(5):
        a = i * 1.257
        put(S + "stone_" + "abc"[i % 3], x + u + math.cos(a), y + v + math.sin(a) * 0.9, -1.05, 1.15, r.randrange(360))
x, y, w, n, e, s = own("the bog")
for p, u, v, t in (("painted/hamlet/planks_a", -1.0, -1.6, 62), ("painted/hamlet/planks_b", 3.6, -3.4, 76), ("painted/giants/cap_d", -9, 0.5, 0), ("painted/giants/cap_e", 8, -2.4, 80), ("painted/giants/cap_e", -5, 4.4, 200), ("painted/snags/snag_a", 6.0, 2.4, 0), ("painted/snags/snag_b", -6.6, -3.2, 90), ("painted/snags/snag_a", 11.5, 1, 200), (T + "log", -2, 3.4, -15), (T + "log", 8.6, 0.4, 70)):
    put(p, x + u, y + v, -0.72, 1.0, t)
moods.append(["south", x, y, 26])
# the isle's temple stands in the lake, north of the causeway where it hides nobody
lx0, ly0, lx1, ly1 = BOX["the lake"]
wet = nd.distance_transform_edt(C == 0)
inside = np.zeros_like(wet)
inside[ly0:ly1, lx0:lx1] = wet[ly0:ly1, lx0:lx1]
for _ in range(3):  # where the lake is widest: the temple, then the piers of a bridge that fell
    v, u = np.unravel_index(inside.argmax(), inside.shape)
    if inside[v, u] < 4:
        break
    if _ == 0 and inside[v, u] > 6:
        put("painted/temple/rotunda", u + 0.5, v + 0.5, -0.5)
    else:
        put(O + "pier_" + "abc"[_], u + 0.5, v + 0.5, -0.7, 1.0, 5)
    inside[max(0, v - 9):v + 10, max(0, u - 11):u + 12] = 0

# --- bridges: a parapet of low stones and lamps where the water begins
for q in m.get("places", []):
    if q["kind"] == "bridge":
        k["lights"].append([q["at"][0], q["at"][1], q["r"] + 3, 0.9])

# --- by rule
ARMS = ("well", "trader", "woodcutter", "camp", "bees", "washing", "store")
OLD = ("king", "hand", "camp", "king", "woodcutter", "turtle")
home = lambda x, y: math.hypot(x - m["starts"][0][0], y - m["starts"][0][1]) < 75
far = lambda x, y: any(math.hypot(x - a, y - b) < 55 for a, b in m["enemy"]["halls"])
theme = lambda x, y, side="": ARMS if home(x, y) else ("king", "hand", "camp") if far(x, y) else OLD + ("bees", "trader")
named = {tuple(round(v) for v in BOX[q]) for q in BOX if not q.startswith(("grove", "field nook", "ridge nook"))}
quiet = [i for i in k["islands"] if not any(a - 1 <= (i[0] + i[2]) / 2 <= c + 1 and b - 1 <= (i[1] + i[3]) / 2 <= d + 1 for a, b, c, d in named)]
print("islands", len(quiet), "scenes", props.fill(3, quiet, theme))
print("rim", props.rim(5, 13.0, theme, water), "shores", props.shores(2, water, 24, scenes.SHORES), "feet", props.feet(6, 7.0), "strips", props.strips(8, 19.0))
off = [(x, y, 8) for x, y in m["starts"] + m["expands"]] + [(x, y, 3.6) for x, y in m["ore"] + m["vents"]] + [(x, y, 6.5) for _, x, y in camps] + [(q[0], q[1], q[2] + 1.4) for q in k["floors"]] + [(q[0], q[1], q[2] + 2) for q in k["squares"]]
print("low", props.low(9, 9.0, off, k["roads"], strew))

# --- the Blight's ground round its dens: shown while they stand (painted.gd, show_dens)
blight, roots = [], []
for n_, (x, y) in enumerate(m["enemy"]["halls"]):
    blight.append([x + 0.5, y + 0.5])
    for i in range(8):
        a, q = n_ * 2.0 + i * 0.785 + r.uniform(-0.3, 0.3), r.uniform(2.5, 3.1)
        on = [(x + 0.5 + math.cos(a) * (q + j), y + 0.5 + math.sin(a) * (q + j)) for j in (0.0, 2.0, 4.0, 5.5)]
        tier = {int(C[int(v), int(u)]) for u, v in on}
        if tier in ({1}, {2}):
            roots.append({"den": n_, "piece": "painted_foundry/growth/creep_" + "abc"[i % 3], "at": [round(on[0][0], 2), round(on[0][1], 2), 2.0 if tier == {2} else 0.0], "size": round(r.uniform(0.85, 1.1), 2), "turn": round(-math.degrees(a)) % 360})
# --- what floats and grows at the shore
def wild(kinds, count, up, size, apart, lo, hi, boxes):
    got = []
    spots = [(x, y) for x0, y0, x1, y1 in boxes for y in range(max(0, y0), min(H, y1)) for x in range(max(0, x0), min(W, x1)) if lo < wet[y, x] <= hi]
    r.shuffle(spots)
    for x, y in spots:
        if len(got) >= count:
            break
        u, v = x + 0.05 + 0.9 * r.random(), y + 0.05 + 0.9 * r.random()
        if any(math.hypot(u - a, v - b) < apart for a, b in got) or any(math.hypot(u - q["at"][0], v - q["at"][1]) < 2.2 for q in props.listed if "jetty" in q["piece"] or "boat" in q["piece"]):
            continue
        got.append((u, v))
        props.listed.append({"piece": r.choice(kinds), "at": [round(u, 2), round(v, 2), up], "size": round(r.uniform(*size), 2), "turn": r.randrange(360), "tip": 0})


for box in water:
    size = (box[2] - box[0]) * (box[3] - box[1])
    wild(["painted/green/pad_a", "painted/green/pad_b"], size // 110, -0.68, (0.9, 1.3), 2.6, 1.0, 3.2, [box])
    wild(["painted/green/reed_a", "painted/green/reed_b"], size // 42, -0.75, (1.0, 1.55), 1.5, 0.9, 1.7, [box])
wild(["painted/bloom/lily_a", "painted/bloom/lily_b"], 18, -0.68, (0.9, 1.3), 3.0, 1.0, 6.0, [BOX["the black pool"], BOX["the lake"]])

# --- camps, as on the old moor
paved = []
for n_, (kind, x, y) in enumerate(camps):
    g = random.Random(n_ + 40)
    up = 2.0 if C[int(y)][int(x)] == 2 else 0.0

    def about(q0, q1, a=None):
        a = g.uniform(0, 6.283) if a is None else a
        q = g.uniform(q0, q1)
        return x + math.cos(a) * q * 1.1, y + math.sin(a) * q * 0.9

    def lies(piece, at, size, turn, lift=0.0):
        if C[int(at[1])][int(at[0])] and not (kind == "brothers" and math.hypot(at[0] - x, at[1] - y + 4.5) < 2.6):
            props.listed.append({"piece": piece, "at": [round(at[0], 2), round(at[1], 2), round(up + lift, 2)], "size": round(size, 2), "turn": turn % 360, "tip": 0})
    if kind == "bull":
        lies("painted/bones/ribs", about(3.6, 4.0, 2.5 + n_), 0.85, g.randrange(360), -0.16)
        lies("painted/bones/skull", about(3.4, 3.8, 5.6 + n_), 0.8, g.randrange(-40, 40), -0.08)
        for _ in range(2):
            lies("painted/bones/bones", about(2.8, 4.2), g.uniform(0.9, 1.05), g.randrange(360))
        lies("painted/nest/nest", about(3.8, 4.2, 4.1 + n_), 0.8, g.randrange(360))
    elif kind == "hexer":
        for i in range(7):
            lies("painted/bog/cattail_" + "ab"[i % 2], about(3.4, 4.0, i * 0.898 + 0.4), g.uniform(0.60, 0.68), g.randrange(360), -0.05)
        for _ in range(3):
            lies("painted/caps/cap_b", about(3.0, 4.3), g.uniform(0.6, 0.85), g.randrange(360))
    else:
        for i in range(9):
            lies(S + g.choice(["stone_a", "stone_c", "scree_a", "scree_b"]), about(3.6, 4.9, i * 0.698 + g.uniform(-0.2, 0.2)), g.uniform(0.45, 0.8), g.randrange(360), -0.05)
    k["lights"].append([x, y + 0.5, 5.5, 0.6])
# where the named monsters of The Long Night sleep: a ring of bones, the middle free
for n_, (x, y) in enumerate([(126, 104), (147, 169), (36, 200), (152, 73), (101, 155), (166, 140), (117, 213)]):
    g = random.Random(n_ + 70)
    for p, a, b in strew.about(g, x, y, ("painted/bones/ribs", "painted/bones/bones", "painted/bones/skull", "painted/bones/bones", "painted/nest/nest"), 3.3, 4.1):
        if C[int(b), int(a)] in (1, 2):
            sink = {"ribs": -0.16, "skull": -0.08}.get(p.split("/")[-1], 0.0)
            props.listed.append({"piece": p, "at": [a, b, round((2.0 if C[int(b), int(a)] == 2 else 0.0) + sink, 2)], "size": round(g.uniform(0.75, 0.9), 2), "turn": g.randrange(360), "tip": 0})
# small flowers and ferns in the wide meadows
q_ = random.Random(31)
busy = strew.busy(m, camps) + [(a, b, 4.5) for a, b in props.taken] + [(q[0], q[1], q[2] + 1) for q in k["floors"]]
for n_, (x, y) in enumerate(strew.groups(q_, C.tolist(), k["roads"], busy, 8.5, 0.6)):
    kinds = [("posies/bed_a", "posies/bed_b", "leaves/fern_b"), ("bells/bed_a", "posies/bed_b"), ("leaves/fern_a", "bells/bed_b"), ("posies/bed_a", "posies/bed_a", "bells/bed_b")][n_ % 4]
    for kind, a, b in strew.about(q_, x, y, kinds, 0.9, 1.5):
        props.listed.append({"piece": "painted/" + kind, "at": [a, b, 2.0 if C[int(y)][int(x)] == 2 else 0.0], "size": round(q_.uniform(0.85, 1.0), 2), "turn": q_.randrange(360), "tip": 0})

# --- the lawns: footpaths to what stands off the road, grass of other kinds, drifts of flowers
q_ = random.Random(77)
trails = land.trails(props.taken, k["floors"])
room = [(a, b, 3.0) for a, b in props.taken] + [(q[0], q[1], q[2]) for q in k["floors"] + k["squares"]] + [(x, y, 7) for x, y in m["starts"] + m["expands"]] + [(x, y, 4.5) for _, x, y in camps]
lawns = land.lawns(room)
swards = [[("dry", "clover", "mown")[i % 3], round(x, 1), round(y, 1), round(min(13.0, d * 1.1 + 4.5), 1)] for i, (x, y, d) in enumerate(lawns)]
drifts = 0
for i, (x, y, d) in enumerate(lawns + [(a + 4, b + 9, 5) for a, b in m["starts"]]):
    kinds = (("posies/bed_a", "posies/bed_a", "bells/bed_a"), ("bells/bed_a", "bells/bed_b"), ("posies/bed_b", "posies/bed_a"))[i % 3]
    a, long = q_.uniform(-0.5, 0.5) + q_.choice((0.3, 2.6)), min(10.0, d + 3)
    for _ in range(q_.randint(9, 15)):  # long and thin, dense in its middle, bent a little
        t, s_ = max(-1.3, min(1.3, q_.gauss(0, 0.55))) * long, q_.gauss(0, 0.9)
        u, v = x + math.cos(a) * t - math.sin(a) * (s_ + 0.06 * t * t / 2), y + math.sin(a) * t * 0.8 + math.cos(a) * (s_ + 0.06 * t * t / 2)
        if 2 < u < W - 2 and 2 < v < H - 2 and C[int(v), int(u)] in (1, 2) and strew.open_(props.list, u, v, 1.0) and strew.to_road(k["roads"], u, v) > 0.4 and all(math.hypot(u - q[0], v - q[1]) > q[2] + 0.5 for q in k["floors"] + k["squares"]):
            props.listed.append({"piece": "painted/" + q_.choice(kinds), "at": [round(u, 2), round(v, 2), 2.0 if C[int(v), int(u)] == 2 else 0.0], "size": round(q_.uniform(0.75, 1.05), 2), "turn": q_.randrange(360), "tip": 0})
            drifts += 1
print(len(trails), "footpaths,", len(lawns), "lawns,", drifts, "flowers in drifts")

# --- the forest all round, and on wide rock between
crowns = json.load(open(R + "art3d/hd/painted/crowns.json"))
g = random.Random(12)
B = np.pad(C, 16, mode="edge")
walk = nd.distance_transform_edt(B == 0)
lakes = np.zeros(B.shape, bool)
for x0, y0, x1, y1 in water:
    x0, y0, x1, y1 = -16 if x0 <= 0 else x0, -16 if y0 <= 0 else y0, W + 16 if x1 >= W else x1, H + 16 if y1 >= H else y1
    lakes[y0 + 16:y1 + 16, x0 + 16:x1 + 16] = B[y0 + 16:y1 + 16, x0 + 16:x1 + 16] == 0
dry = nd.distance_transform_edt(~lakes)
forest, near = [], {}
for _ in range(110000):
    x, y = g.uniform(-11, W + 11), g.uniform(-11, H + 11)
    i, j = int(y) + 16, int(x) + 16
    d = walk[i, j]
    if d < 2.6 or dry[i, j] < 3.0 or any(math.hypot(x - a, y - b) < q + 1.0 for a, b, q in props.rooms) or (B[max(0, i - 6):i, j - 2:j + 3] > 0).any():
        continue
    gap = 2.7 if d < 7 else 3.5
    cell = (int(x // 4), int(y // 4))
    if any(math.hypot(x - q[1], y - q[2]) < gap for a in (-1, 0, 1) for b in (-1, 0, 1) for q in near.get((cell[0] + a, cell[1] + b), ())):
        continue
    deep = y > H * 0.66
    kind = g.choices(["wood_a", "wood_b", "fir_a", "fir_b"], (2, 4, 2, 2) if deep else (4, 2, 1, 2))[0]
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

moods += [["north", BOX["the fallen abbey"][0] + 20, 22, 46], ["middle", (lx0 + lx1) / 2, (ly0 + ly1) / 2, 52], ["middle", BOX["the black pool"][0] + 16, BOX["the black pool"][1] + 12, 34], ["south", 200, 205, 48], ["south", 40, 214, 40]]
for x, y, _ in props.rooms:
    k["lights"].append([round(x, 1), round(y + 0.6, 1), 4.2, 0.7])
plates = [[round(q["at"][0] + 2.6, 1), round(q["at"][1] + 1.8, 1), r.randrange(-35, 35), 0.8] for q in props.listed if q["piece"].endswith(("low_face", "low_column")) and C[int(q["at"][1] + 1.8), int(q["at"][0] + 2.6)]]
plan = {"theme": "painted", "ground": "painted_moor/", "seed": 18, "shade": [0.667, -0.48], "roads": k["roads"], "floors": k["floors"], "squares": k["squares"], "plates": plates,
        "stairs": [[*b[:4], 1.24, 1.0] for b in k["boards"]], "paving": k["paving"], "lights": k["lights"], "moods": [[q[0]] + [round(float(v), 1) for v in q[1:]] for q in moods], "smokes": smokes, "trees": trees, "forest": forest, "crowns": crowns,
        "trails": trails, "swards": swards, "listed": props.listed, "courts": courts, "dark": dark, "camps": camps, "glow": glow, "blight": blight, "roots": roots, "level": [], "nooks": [n_ for n_ in props.nooks] + flats, "flats": props.nooks + flats, "slabs": [], "bare": [],
        "gates": [[x, y, min(q + 0.4, 6.0)] for x, y, q in props.rooms], "lamps": props.lamps, "stones": [], "spots": [], "built": [], "held": [], "decals": [], "forms": [], "paths": []}
text = []
for a, v in plan.items():
    many = isinstance(v, list) and v and isinstance(v[0], (list, dict))
    text.append(' "%s": %s' % (a, "[\n  " + ",\n  ".join(json.dumps(q) for q in v) + "\n ]" if many else json.dumps(v)))
open(R + "data/land/painted/%s.json" % NAME, "w").write("{\n" + ",\n".join(text) + "\n}\n")
by_hand = [o for o in props.out if "painted" in o or o.split(" ")[0] in ("arch", "arch_b", "tower", "mill", "sails", "hut", "low_a", "low_b", "rotunda") or o.startswith(("menhir", "snag", "cairn", "grave", "wheel"))]
print(len(props.listed), "pieces,", len(forest), "crowns,", len(props.out), "left out; by hand:", by_hand)
