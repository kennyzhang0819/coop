"""Writes data/land/painted/mesa_wide.json: python3.13 tools/hd_map/painted/mesa_wide_plan.py, then LAND=mesa_wide mesa_ground.py and
bodies.py mesa_wide. Roads, floors and light by rule (rules.py); what is by hand hangs on the named places of the map's own `scenery`.
What people left standing: mesa_groups.py."""
import json
import math
import os
import random

import numpy as np
from scipy import ndimage as nd

import mesa_groups
import rules
import scenes
import strew

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "")
NAME = "mesa_wide"
m = json.load(open(R + "data/maps/%s.json" % NAME))
camps = json.load(open(R + "data/camps.json"))["maps"][NAME]
land = rules.Land(m)
C, (H, W) = land.C, land.C.shape
k = land.lay()
r = random.Random(27)
props = scenes.Places(C)
M, T, L, G_ = "painted_mesa/", "painted_mesa/temple/", "painted/leaves/", "painted_props_mesa/things/"
BOX = {s["name"]: s["box"] for s in m["scenery"]}
trees, casts, glow, fires, gates, flats, smokes, out = [], [], [], [], [], [], [], []
SHADE = {"old/pylon": (6.0, 1.0, 0.25), "old/pylon_b": (3.0, 0.9, 0.2), "old/bowl": (0.9, 0.45, 0), "old/jar_a": (0.8, 0.35, 0), "old/jar_b": (0.6, 0.3, 0), "temple/column_a": (3.3, 0.45, 0.1), "temple/column_b": (2.1, 0.45, 0.1), "sun/disc": (2.4, 1.5, 0.3), "rocks/needle": (6.0, 1.6, 0.6)}


def put(piece, x, y, up=0.0, size=1.0, turn=0, tip=0, ask=False, foot=0.0):
    """Of the mesa's pieces. `ask`: only where it hides nobody."""
    if ask and (why := props.may(piece, x, y, turn, size, foot)):
        out.append("%s at %.1f,%.1f %s" % (piece.split("/")[-1], x, y, why))
        return False
    props.listed.append({"piece": piece, "at": [round(x, 2), round(y, 2), None if up is None else round(up, 2)], "size": round(size, 2), "turn": round(turn) % 360, "tip": tip})
    shade = SHADE.get(piece.removeprefix(M))
    if shade and not tip:
        casts.append([round(x, 2), round(y, 2), shade[2], round(shade[0] * size, 2), round(shade[1] * size, 2)])
    return True


def fire(x, y, up=0.0, size=1.0):
    if put(M + "old/bowl", x, y, up, size, 0, 0, True, 2.0 if up >= 2 else 0.0):
        fires.append([round(x, 2), round(y, 2), round(up + 0.88 * size, 2), 1.3 * size])
        glow.append([round(x, 2), round(y, 2), 3.2])


def pylon(x, y, up=0.0, turn=0, foot=0.0):
    for p in ("old/pylon", "cloth/band", "sun/cap"):
        if not put(M + p, x, y, up, 1.0, turn, 0, p == "old/pylon", foot):
            return


def group(name, x, y, foot, turn=0, size=1.0):
    """One of the artist's groups, each piece asked by itself."""
    for piece, a, b, t, q, up in mesa_groups.placed(name, x, y, turn, size):
        before = len(props.listed)
        props.one(G_ + piece, a, b, t, q, foot + up, foot)
        if len(props.listed) == before:
            continue
        if ("painted_props_mesa/lit/" + piece) in scenes.SIZES:
            props.listed.append({**props.listed[-1], "piece": "painted_props_mesa/lit/" + piece})
        if piece == "brazier":
            fires.append([round(a, 2), round(b, 2), round(foot + 1.2 * q, 2), 1.0])
            glow.append([round(a, 2), round(b, 2), 2.8])
        z = scenes.SIZES[G_ + piece]
        if z[4] > 0.5:
            casts.append([round(a, 2), round(b, 2), 0.3, round(min(3.5, z[4] * 0.8) * q, 2), round(min(z[2] - z[0], z[3] - z[1]) * 0.42 * q, 2)])


def own(name):
    """The blocked cells of a place: its box and the height of the floor round it."""
    x0, y0, x1, y1 = BOX[name]
    lab, _ = nd.label(C[y0:y1, x0:x1] == 0)
    y, x = np.nonzero(lab == 1 + int(np.argmax(np.bincount(lab.ravel())[1:])))
    a, b, c, d = int(x0 + x.min()), int(y0 + y.min()), int(x0 + x.max()) + 1, int(y0 + y.max()) + 1
    ring = [int(C[min(H - 1, max(0, v)), min(W - 1, max(0, u))]) for u, v in ((a - 2, (b + d) // 2), (c + 1, (b + d) // 2), ((a + c) // 2, b - 2), ((a + c) // 2, d + 1))]
    return a, b, c, d, 2.0 if ring.count(2) > ring.count(1) else 0.0


nooks, last = [], []


def level(name):
    a, b, c, d, up = own(name)
    nooks.append([a, b, c, d, int(up)])
    props.rooms.append([(a + c) / 2, (b + d) / 2, max(c - a, d - b) / 2])
    props.taken.append(((a + c) / 2, (b + d) / 2))
    return a, b, c, d, up


def best(names, box, up, full=()):
    """Whichever of these groups stands best in the box."""
    got = scenes.fits(props, mesa_groups.placed, names, box, up, G_, full, last[-2:])
    if got:
        last.append(got[1])
        group(got[1], got[2], got[3], up, got[4], got[5])
        props.taken.append((got[2], got[3]))
        return [(got[2], got[3], 2.6)]
    return []


FIVE, THREE = ["camp", "market", "giant", "ribs", "idol"], ["well", "weaver", "totem", "rugs", "axe"]

# --- the old temple, and before it the court of its bell
a, b, c, d, up = level("the old temple")
TX, TY = 124.0, 131.0
put(T + "mount", TX, TY, 0.0, 1.1)
put(T + "gate", TX, TY - 0.05, 3.5, 0.95)
put(M + "sun/eye", TX, TY + 0.42, 6.05, 0.55)
for s in (-1, 1):
    put(M + "cloth/frieze", TX + s * 3.4, TY + 1.9, 1.7)
    put(M + "cloth/frieze", TX + s * 3.9, TY + 2.8, 0.46)
    put(M + "sun/eye", TX + s * 5.9, TY + 2.8, 0.6, 0.66)
    for x, y, h in ((4.1, 0.3, 2.36), (6.0, -1.6, 1.15)):
        put(M + "old/bowl", TX + s * x, TY + y, h, 0.95)
        fires.append([TX + s * x, TY + y, h + 0.84, 1.25])
    put(M + "tombs/head", TX + s * 9.6, TY - 0.6, 0.0, 0.9, -8 * s, 0, True)
    for i, (x, y) in enumerate(((8.1, 2.0), (11.8, 1.0))):
        put(T + ("column_a", "column_b")[i], TX + s * x, TY + y, 0.0, 0.95, 20 * s, 0, True)
    put(M + "relics/drum", TX + s * 7.4, TY + 4.2, 0.0, 1.0, 30 * s, 0, True)
casts += [[TX + x, TY + 0.2, 0.35, 3.6, 2.5] for x in (-4.4, -2.2, 0.0, 2.2, 4.4)]
BELL = (123.0, 156.0)
k["floors"] = [f for f in k["floors"] if math.hypot(f[0] - BELL[0], f[1] - BELL[1]) > f[2] + 9.5] + [[BELL[0], BELL[1], 8.8, 0.18]]
k["lights"] += [[BELL[0], BELL[1] + 0.5, 14, 1.0], [124, 143, 8, 0.9]]
k["paving"] += [[BELL[0], BELL[1], 24, 0.95], [124, 143, 11, 0.95]]
stairs = [[[124.0, 141.6], [0, -1], 4.2, 11.0, 0.84, 0.6]]
k["roads"].append({"wide": 2.3, "line": [[124, 142], [123.6, 147], [123, 150]]})
k["roads"] += [{"wide": 1.8, "line": p} for p in ([[100, 157], [107, 157], [115, 156]], [[131, 157], [139, 162], [146, 165]])]

# --- the hanging tombs: doors and sleepers' faces in the cliff over the river
DOORS = []


def doors(x0, x1, y0, y1, what, every):
    """In a wall that looks south."""
    i = 0
    x = x0
    while x < x1:
        y = next((v for v in range(y1, y0, -1) if C[v, int(x)] and not C[v - 1, int(x)]), None)
        if y is not None and all(not C[y - 1 - v, int(x) + u] for u in (-2, -1, 0, 1, 2) for v in (1, 2)):
            p = what[i % len(what)]
            e = y - 0.45
            put(M + "tombs/" + p, x, e, 0.0, 1.0)
            if p != "head":
                w, h = (2.5, 2.7) if p == "front_a" else (1.35, 2.25)
                props.listed.append({"piece": M + "dark/door", "at": [round(x, 2), round(e + 0.12, 2), 0.2], "size": [w, h, 1.0], "turn": 0, "tip": 0})
            gates.append([round(x, 2), round(e - 0.3, 2), 2.0 if p == "front_b" else 2.5])
            props.taken.append((x, e))
            DOORS.append((x, e))
            if i % 2:
                q = x - every / 2
                v = next((v for v in range(y1, y0, -1) if C[v, int(q)] and not C[v - 1, int(q)]), None)
                if v:
                    put(M + "old/bowl", q, v - 0.45, 0.0, 0.85)
                    gates.append([round(q, 2), round(v - 1.2, 2), 1.5])
                    fires.append([round(q, 2), round(v - 0.45, 2), 0.75, 1.15])
                    glow.append([round(q, 2), round(v - 0.45, 2), 3.0])
            i += 1
        x += every


doors(52, 88, 180, 198, ("front_b", "front_a", "head", "front_a"), 5.6)
doors(112, 131, 182, 202, ("front_a", "head", "front_b"), 6.0)
doors(40, 70, 130, 136, ("front_b", "front_a"), 8.0)
doors(222, 232, 30, 60, ("front_a",), 7.0)

# --- the other named places
a, b, c, d, up = level("the spire")
put(M + "rocks/needle", (a + c) / 2 + 0.5, b + 8.0, up - 0.1, 1.15, 20, 0, True, up)
best(["giant"], [a, b + 8, c, d], up, [((a + c) / 2, b + 8, 2)])
a, b, c, d, up = level("the watch stones")
for x, t in ((a + 4.2, 4), (c - 7.0, -3)):
    pylon(x, b + 5.5, up, t, up)
put(M + "old/pylon_b", (a + c) / 2 - 1, b + 5.6, up, 1.0, 12, 0, True, up)
best(["market"], [a + 3, b + 5, c - 4, d], up, [(a + 4.2, b + 5.5, 1.2), (c - 7.0, b + 5.5, 1.2)])
a, b, c, d, up = level("the quarry")
best(["market", "camp"], [a, b + 1, a + 6, d], up)
put(T + "column_a", c - 3.2, b + 4.0, up, 0.9, 10, 0, True, up)
put(M + "relics/drum", c - 2.6, b + 6.0, up, 1.0, 50, 0, True, up)
a, b, c, d, up = level("the last well")
PALMS = ((c - 3.6, b + 5.4, "palm_a", 0.9), (a + 3.4, b + 5.6, "palm_b", 1.0), (c - 1.9, b + 7.2, "palm_b", 0.9), ((a + c) / 2 + 2.6, b + 5.0, "palm_b", 0.95))
full = [(x, y, 0.5) for x, y, _, _ in PALMS]
full += best(["well"], [(a + c) / 2 - 3, (b + d) / 2 - 1, (a + c) / 2 + 3, (b + d) / 2 + 4], up, full)
full += best(["camp"], [a, b + 4, (a + c) / 2 - 1, d], up, full)
full += best(["weaver", "rugs"], [(a + c) / 2 + 1, b + 4, c, d - 1], up, full)
for x, y, p, q in PALMS:
    trees.append({"piece": M + "palms/" + p, "at": [round(x - (0.9 if x > c - 2 else 0.0), 1), round(y, 1)], "size": q, "turn": 15, "foot": -0.15})  # the last one's leaves would hang over a way
for x, y, p in ((a + 4, b + 3.4, "fern_a"), (c - 5.4, b + 3.3, "bush_b"), (c - 3, b + 5.4, "fern_b")):
    put(L + p, x, y, 0.0, 1.0, r.randrange(360), 0, True)
a, b, c, d, up = level("the eastern tomb")
put(M + "tombs/front_a", (a + c) / 2, b + 5.6, up, 1.05, 0, 0, True)
props.listed.append({"piece": M + "dark/door", "at": [(a + c) / 2, b + 5.72, 0.2], "size": [2.62, 2.83, 1.0], "turn": 0, "tip": 0})
for s in (-1, 1):
    pylon((a + c) / 2 + s * 4.2, b + 6.6, up, 4 * s)
    fire((a + c) / 2 + s * 2.6, b + 8.0, up, 0.85)
best(["idol", "giant"], [a + 3, b + 7, c - 3, d], up, [((a + c) / 2 + q, b + 7, 1.3) for q in (-4.2, -2.6, 2.6, 4.2)])
a, b, c, d, up = level("the river rocks")
best(["ribs"], [a, b, c, d], up)

# --- nooks and stones: one of the artist's groups each
empty = []
for name in BOX:
    if "nook" not in name and not name.startswith("stones "):
        continue
    a, b, c, d, up = own(name)
    if (c - a) * (d - b) > 180:
        continue
    full = []
    for q in ([[a, b, c, d]] if c - a < 11 else [[a, b, (a + c) / 2, d], [(a + c) / 2, b, c, d]]):
        full += best(FIVE, q, up, full) or best(THREE, q, up, full)
    if full:
        level(name)
    else:
        empty.append(name)

# --- nooks along the edges of the canyons
H_ = [v for v in nooks]
spots = []
for y in range(6, H - 6):
    for x in range(6, W - 6):
        if C[y, x] in (1, 2):
            for side, dx, dy in (("north", 0, -1), ("west", -1, 0), ("east", 1, 0)):
                if C[y + dy, x + dx] == 0:
                    spots.append((side, x, y))
r.shuffle(spots)
made = 0
for side, x, y in spots:
    w, h = (6.0, 5.0) if side == "north" else (5.2, 5.2)
    cx, cy = (x + 0.5, y - h / 2 + 0.1) if side == "north" else ((x - w / 2 + 0.1) if side == "west" else (x + 1 + w / 2 - 0.1), y + 0.5)
    if any(math.hypot(cx - u, cy - v) < 15 for u, v in props.taken) or any(math.hypot(cx - u, cy - v) < 11 for u, v in DOORS):
        continue
    box = [round(cx - w / 2), round(cy - h / 2), round(cx + w / 2), round(cy + h / 2)]
    part = C[box[1]:box[3], box[0]:box[2]]
    if (part > 0).mean() > 0.14:
        continue
    up = 2.0 if C[y, x] == 2 else 0.0
    if best(FIVE, box, up) or best(THREE, box, up):
        nooks.append(box + [int(up)])
        props.rooms.append([cx, cy, max(w, h) / 2 + 0.6])
        props.taken.append((cx, cy))
        made += 1

# --- at the foot of the rock: fallen stones and thorn, in clumps, so that no cliff runs out in a straight line
spots = [(x, y, a, b) for y in range(4, H - 4) for x in range(4, W - 4) if not C[y, x] for a, b in ((0, 1), (1, 0), (-1, 0), (0, -1)) if C[y + b, x + a] in (1, 2)]
r.shuffle(spots)
feet = []
for x, y, a, b in spots:
    if any(math.hypot(x - u, y - v) < 6.5 for u, v in feet) or any(math.hypot(x - u, y - v) < 4.2 for u, v in props.taken):
        continue
    feet.append((x, y))
    up = 2.0 if C[y + b, x + a] == 2 else 0.0
    for i in range(r.randint(2, 4)):
        kind, lo, hi = r.choice((("stones/scree_a", 0.7, 1.0), ("stones/scree_b", 0.7, 1.0), ("stones/stone_c", 0.7, 1.0)) if i == 0 else (("stones/stone_a", 0.5, 0.9), ("stones/stone_b", 0.5, 0.8), ("cactus/barrel", 0.6, 0.9), ("stones/scree_c", 0.5, 0.7), ("dry/thorn_b", 0.5, 0.7)))
        t = (i - 1) * r.uniform(0.9, 1.4)
        put(M + kind, x + 0.5 + b * t - a * r.uniform(0.0, 0.5), y + 0.5 + a * t - b * r.uniform(0.0, 0.5), up - 0.05, r.uniform(lo, hi), r.randrange(360), 0, True, up)

# --- gates of the ramps, where there is rock beside them
for q in land.ramps:
    for end, foot in (("foot", 0.0), ("head", 2.0)):
        for s in (-1, 1):
            x0 = q[end][0] + s * q["up"][1] * (q["wide"] / 2 + 1.1)
            y0 = q[end][1] - s * q["up"][0] * (q["wide"] / 2 + 1.1)
            for u, v in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0), (0, 2), (0, -2)):
                if not props.may(M + "old/bowl", x0 + u, y0 + v, 0, 1.0, foot) and all(math.hypot(x0 + u - f[0], y0 + v - f[1]) > 3 for f in fires):
                    fire(x0 + u, y0 + v, foot, 0.95)
                    break

# --- all over the rock: thorn and cactus, none where one walks close behind
walk = nd.distance_transform_edt(C == 0)
grown = {}
n = 0
for _ in range(26000):
    x, y = round(r.uniform(2, W - 2), 1), round(r.uniform(3, 220), 1)
    d = walk[int(y), int(x)]
    if d < 2.5 or any(math.hypot(x - a, y - b) < c + 1 for a, b, c in props.rooms) or any(math.hypot(x - a, y - b) < 4 for a, b in DOORS):
        continue
    gap = 4.5 if d < 9 else 7.5
    g = (int(x // 8), int(y // 8))
    if any(math.hypot(x - a, y - b) < gap for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in grown.get((g[0] + i, g[1] + j), ())):
        continue
    if (C[max(0, int(y) - 6):int(y), max(0, int(x) - 2):int(x) + 3] > 0).any():
        continue
    grown.setdefault(g, []).append((x, y))
    p = r.choice(("dry/thorn_a", "dry/thorn_b", "cactus/cactus_a", "cactus/cactus_b", "cactus/barrel", "stones/scree_a"))
    put(M + p, x, y, None, r.uniform(0.9, 1.2), r.randrange(-30, 30))
    n += 1
    if r.random() < 0.4:
        put(M + "stones/stone_" + r.choice("abc"), x + 1.3, y + r.uniform(-0.5, 0.5), None, r.uniform(0.8, 1.2), r.randrange(360))
for x, y, h, s in ((9, 232.5, -6.2, 1.0), (38, 230.5, -6.0, 1.15), (62, 233.5, -6.8, 0.9), (70, 230.8, -6.6, 0.8), (104, 234, -6.3, 1.1), (128, 230.6, -6.8, 0.85), (151, 232, -5.9, 1.2), (176, 231, -6.6, 1.0), (201, 234.5, -6.9, 0.8), (226, 231.5, -6.2, 1.05)):
    put(M + "rocks/needle", x, y, h, s, r.randrange(360))

# --- camps, the Blight, and few things in the sand
for n_, (kind, x, y) in enumerate(camps):
    w = random.Random(n_ + 70)
    up = 2.0 if C[int(y), int(x)] == 2 else 0.0
    what = {"bull": ("painted/bones/ribs", "painted/bones/bones", "painted/bones/skull", "painted/bones/bones"), "hexer": ("painted/bog/cattail_a", M + "stones/stone_a", "painted/bog/cattail_b", "painted/bog/cattail_a", M + "stones/stone_c", "painted/bog/cattail_b"),
            "brothers": (M + "stones/stone_a", M + "stones/scree_b", M + "stones/stone_c", M + "stones/stone_a", M + "stones/scree_b", M + "stones/stone_c")}[kind]
    if kind == "brothers":
        put(T + "altar", x, y + 0.2, up - 0.02, 1.0, w.randrange(360))
    for p, a, b in strew.about(w, x, y, what, 3.8, 4.4):
        if C[int(b), int(a)] in (1, 2) and not (kind == "brothers" and math.hypot(a - x, b - y + 4.5) < 2.6):
            q = p.split("/")[-1]
            put(p, a, b, up - {"ribs": 0.16, "skull": 0.08}.get(q, 0.04), {"ribs": 0.85, "skull": 0.8, "bones": 0.95, "cattail_a": 0.64, "cattail_b": 0.66}.get(q, 0.42), w.randrange(360))
    k["lights"].append([x, y + 0.5, 5.5, 0.6])
blight, roots = [], []
for n_, (x, y) in enumerate(m["enemy"]["halls"]):
    blight.append([x + 0.5, y + 0.5])
    for i in range(8):
        a, q = n_ * 2.0 + i * 0.785 + r.uniform(-0.3, 0.3), r.uniform(2.5, 3.1)
        on = [(x + 0.5 + math.cos(a) * (q + j), y + 0.5 + math.sin(a) * (q + j)) for j in (0.0, 2.0, 4.0, 5.5)]
        tier = {int(C[int(v), int(u)]) for u, v in on}
        if tier in ({1}, {2}):
            roots.append({"den": n_, "piece": "painted_foundry/growth/creep_" + "abc"[i % 3], "at": [round(on[0][0], 2), round(on[0][1], 2), 2.0 if tier == {2} else 0.0], "size": round(r.uniform(0.85, 1.1), 2), "turn": round(-math.degrees(a)) % 360})
busy = strew.busy(m, camps) + [(f[0], f[1], f[2] + 1.2) for f in k["floors"]] + [(f[0], f[1], f[2] + 2) for f in k["squares"]] + [(124, 144, 8)] + [(x, y, 7) for x, y in m["enemy"]["halls"]]
KINDS = ((M + "relics/drum", M + "relics/tiles"), ("low_sherds", "low_bones"), (M + "relics/tiles", M + "relics/jars"), ("low_bones",), (M + "relics/drum", "low_sherds", M + "relics/tiles"), ("low_baskets", "low_sherds"), ("low_tea",))
few = strew.groups(r, C.tolist(), k["roads"], busy, 12, 0.5)
for n_, (x, y) in zip(strew.spread(len(KINDS), few), few):
    up = 2.0 if C[int(y), int(x)] == 2 else 0.0
    for q, a, b in strew.about(r, x, y, KINDS[n_ % len(KINDS)], 0.8, 1.4):
        full = q if "/" in q else G_ + q
        put(full, a, b, up, r.uniform(0.85, 1.0) * (0.72 if scenes.SIZES[full][4] > 0.5 else 1.0), r.randrange(360))
        if ("painted_props_mesa/lit/" + q) in scenes.SIZES:
            props.listed.append({**props.listed[-1], "piece": "painted_props_mesa/lit/" + q})
for _ in range(6000):  # sand that the wind takes off the rims
    x, y = r.uniform(8, W - 8), r.uniform(10, 216)
    if C[int(y), int(x)] == 0 and C[int(y), int(x) + 2] != 0 and not any(math.hypot(x - a[0], y - a[1]) < 20 for a in smokes):
        smokes.append([round(x, 1), round(y, 1), None, 5, round(r.uniform(6, 8), 1), 1.5, 1.9, "d8b98c", 0.40])
k["lights"] += [[round((a + c) / 2, 1), round((b + d) / 2 + 1.0, 1), 5.0, 0.7] for a, b, c, d, _ in nooks]
abyss = BOX["the abyss"]
print("over ways:", scenes.settle(props, [fires, glow, casts], [(x, y, 6) for _, x, y in camps]))
plan = {"theme": "painted_mesa", "ground": "painted_mesa_ground/", "seed": 15, "shade": [0.667, -0.48], "roads": k["roads"], "floors": k["floors"], "squares": k["squares"], "plates": [], "trails": land.trails(props.taken, k["floors"]), "boards": [], "stairs": stairs + [[q["foot"], q["up"], q["long"], q["wide"], 0.92, 0.0] for q in land.ramps],
        "paving": k["paving"], "lights": k["lights"], "river": [{"wide": 6.3, "line": next(l["line"] for l in m["lanes"] if l["name"] == "the dry river")}], "sunk": [[-20, abyss[1], W + 20, H + 20]], "abyss": [-20, abyss[1], W + 20, H + 20], "pools": [], "fires": fires, "smokes": smokes,
        "gates": gates + [[round(x, 2), round(y, 2), round(min(q + 0.4, 6.0), 2)] for x, y, q in props.rooms], "built_on": [], "nooks": nooks, "flats": nooks + flats, "rugged": [s["name"] for s in m["scenery"] if s["kind"] == "ruin"], "steps": [], "courts": [], "casts": casts, "glow": glow, "blight": blight, "roots": roots,
        "trees": trees, "forest": [], "listed": props.listed, "slabs": [], "camps": camps, "crowns": {a: v for a, v in json.load(open(R + "art3d/hd/painted/crowns.json")).items() if a.startswith("palm")},
        "stones": [], "spots": [], "built": [], "held": [], "decals": [], "forms": []}
rows = []
for a, v in plan.items():
    many = isinstance(v, list) and v and isinstance(v[0], (list, dict))
    rows.append(' "%s": %s' % (a, "[\n  " + ",\n  ".join(json.dumps(x) for x in v) + "\n ]" if many else json.dumps(v)))
open(R + "data/land/painted/%s.json" % NAME, "w").write("{\n" + ",\n".join(rows) + "\n}\n")
print(len(props.listed), "pieces,", made, "nooks,", n, "on the rock,", len(feet), "feet,", len(DOORS), "doors,", len(fires), "fires,", len(few), "groups; empty:", empty, "left out:", out[:30], len(out))
