"""Writes data/land/painted/foundry_wide.json: python3.13 tools/hd_map/painted/foundry_wide_plan.py, then LAND=foundry_wide
foundry_ground.py and bodies.py foundry_wide. Roads, floors and light by rule (rules.py); what is by hand hangs on the named places of the
map's own `scenery`. What people left standing: foundry_groups.py."""
import json
import math
import os
import random

import numpy as np
from scipy import ndimage as nd

import foundry_groups
import rules
import scenes
import strew

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "")
NAME = "foundry_wide"
m = json.load(open(R + "data/maps/%s.json" % NAME))
camps = json.load(open(R + "data/camps.json"))["maps"][NAME]
land = rules.Land(m)
C, (H, W) = land.C, land.C.shape
k = land.lay()
r = random.Random(21)
props = scenes.Places(C)
B, I = "painted_foundry/brick/", "painted_foundry/"
BOX = {s["name"]: s["box"] for s in m["scenery"]}
blocks, glows, flats, smokes, sparks, molten, built, gates, drags, rings, out = [], [], [], [], [], [], [], [], [], [], []
SHADE = {"furnace": (3.7, 2.3, 4.6), "hall": (5.3, 2.3, 3.4), "chimney": (2.0, 2.0, 7.0), "crate": (1.7, 0.85, 1.3), "engine": (2.9, 1.4, 1.6), "wagon": (1.9, 1.1, 1.3), "tank": (1.4, 1.4, 2.6), "ingots": (1.6, 0.9, 0.5)}


def own(name):
    """The blocked cells of a place: first and last column and row, and the height of the floor round it."""
    x0, y0, x1, y1 = BOX[name]
    lab, n = nd.label(C[y0:y1, x0:x1] == 0)
    big = 1 + int(np.argmax(nd.sum(lab > 0, lab, range(1, n + 1))))
    y, x = np.nonzero(lab == big)
    a, b, c, d = int(x0 + x.min()), int(y0 + y.min()), int(x0 + x.max()) + 1, int(y0 + y.max()) + 1
    ring = [int(C[min(H - 1, max(0, v)), min(W - 1, max(0, u))]) for u, v in ((a - 2, (b + d) // 2), (c + 1, (b + d) // 2), ((a + c) // 2, b - 2), ((a + c) // 2, d + 1))]
    return a, b, c, d, 2.0 if ring.count(2) > ring.count(1) else 0.0


def ground_of(name):
    a, b, c, d, up = own(name)
    flats.append([a, b, c, d, int(up)])
    props.rooms.append([(a + c) / 2, (b + d) / 2, max(c - a, d - b) / 2])
    props.taken.append(((a + c) / 2, (b + d) / 2))
    return (a + c) / 2, b, d, up


def put(name, x, y, up=0.0, turn=0, tip=0, size=1.0, ask=True):
    """A piece of the works; what would hide somebody moves south till it does not."""
    foot = 2.0 if up >= 2.0 else 0.0
    if ask and not tip:
        tries = [(q, dx, 0.5 * dy) for q in (1.0, 0.92, 0.85, 0.78) for dx in (0, 0.5, -0.5, 1.0, -1.0) for dy in range(0, 7)]
        got = [(q, dx, dy) for q, dx, dy in tries if not props.may(B + name, x + dx, y + dy, turn, size * q, foot)]
        if not got:
            out.append("%s at %.1f,%.1f %s" % (name, x, y, props.may(B + name, x, y, turn, size, foot)))
            return
        q, dx, dy = got[0]
        x, y, size = x + dx, y + dy, round(size * q, 2)
    props.listed.append({"piece": B + name, "at": [round(x, 2), round(y, 2), round(up, 2)], "size": size, "turn": turn % 360, "tip": tip})
    if name in SHADE:
        a, b, h = (q * size for q in SHADE[name])
        a, b = (b, a) if 60 < turn % 180 < 120 else (a, b)
        blocks.append([round(x - a, 2), round(y - b, 2), round(x + a, 2), round(y + b, 2), h])
    if name == "chimney":
        smokes.append([round(x, 2), round(y, 2), round(up + 9.9 * size, 2), 7, 13, 5.0, 2.6, "77747a", 0.72])
    if name == "furnace":
        smokes.append([round(x, 2), round(y, 2), round(up + 5.9 * size, 2), 4, 8, 2.4, 1.2, "948e88", 0.6])
        sparks.append([round(x, 2), round(y + 2.6 * size, 2), round(up + 0.7, 2), 9, 1.7, 1.0, 1.1])
        glows.append([round(x, 2), round(y + 3.4 * size, 2), 4.2 * size])


def group(name, x, y, foot, turn=0, size=1.0, free=False):
    """One of the artist's groups, each piece asked by itself. `free`: it may look for a better place near by."""
    if free:
        full = [(q["at"][0], q["at"][1], 1.6) for q in props.listed if q["piece"].startswith("painted_props")]
        full += [((a + c) / 2 + (c - a) * t, (b + d) / 2, (d - b) / 2) for a, b, c, d, _ in blocks for t in (-0.3, 0, 0.3)]
        full += [(x0 + (x1 - x0) * t / 6, y0 + (y1 - y0) * t / 6, 0.9) for q in molten for (x0, y0), (x1, y1) in zip(q["line"], q["line"][1:]) for t in range(7)]
        best = scenes.fits(props, foundry_groups.placed, [name], [x - 3.2, y - 2.4, x + 3.2, y + 2.4], foot, "painted_props/things/", full, (), (turn,), 0.5)
        if not best:
            out.append("%s near %.1f,%.1f" % (name, x, y))
            return
        x, y, turn, size = best[2:]
    for piece, a, b, t, q, up in foundry_groups.placed(name, x, y, turn, size):
        full = "painted_props/things/" + piece
        before = len(props.listed)
        props.one(full, a, b, t, q, foot + up, foot)
        if len(props.listed) == before:
            continue
        if ("painted_props/lit/" + piece) in scenes.SIZES:
            props.listed.append({**props.listed[-1], "piece": "painted_props/lit/" + piece})
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        for u, v, h in foundry_groups.LAMPS.get(piece, ()):
            props.lamps.append([round(a + (u * c - v * s) * q, 2), round(b - (u * s + v * c) * q + 0.2, 2), 2.6 if piece == "signalbox" else 1.7, "#e0a050", foot + 0.05])
        for u, v, h in foundry_groups.STEAM.get(piece, ()):
            smokes.append([round(a + (u * c - v * s) * q, 2), round(b - (u * s + v * c) * q, 2), round(foot + h * q, 2), 4, 3.2, 1.3, 0.55, "c9cfc8", 0.5])


# --- the chasm and its bridges
CHASM, PIT = BOX["great chasm"], BOX["south pit"]
mid = (CHASM[1] + CHASM[3]) // 2
decks, x = [], 0
while x < W:
    if C[mid, x]:
        x0 = x
        while x < W and C[mid, x]:
            x += 1
        if x - x0 < 30:
            y0, y1 = mid, mid
            while C[y0 - 1, x0 - 1] == 0 and C[y0 - 1, min(W - 1, x)] == 0:
                y0 -= 1
            while C[y1, x0 - 1] == 0 and C[y1, min(W - 1, x)] == 0:
                y1 += 1
            decks.append([x0, y0, x, y1])
    x += 1
mouths = []
for x in range(10, W - 8, 19):
    y = next((y for y in range(CHASM[1] - 2, mid) if all(C[v, u] == 0 for u in range(x - 2, x + 3) for v in range(y, y + 6))), None)
    if y is not None and C[y - 1, x] in (1, 2) and all(not a - 3 < x < c + 3 for a, _, c, _ in decks):
        mouths.append([x, y + 0.25, 1.15])
        put("mouth", x, y + 0.25, 0.0, ask=False)
        sparks.append([x, y + 2.2, -3.4, 12, 1.5, 1.3, 1.6])

# --- the tracks
signals, TRACKS = [], {"north": m["tracks"][0][0][1], "south": m["tracks"][1][0][1]}
for name, y in TRACKS.items():
    for i in range((W + 8) // 4):
        props.listed.append({"piece": B + "rails", "at": [-2.0 + 4.0 * i, y, 0.0], "size": 1.0, "turn": 180 * (i % 2), "tip": 0})
    for end, x, turn in (("in", W + 0.6, 270), ("out", -0.6, 90)):  # trains come from the east
        put("portal", x, y, 0.0, turn, ask=False)
    for end, x in (("in", W - 3.5), ("out", 3.2)):
        v = next(y - 2.6 - 0.25 * i for i in range(40) if C[int(y - 2.6 - 0.25 * i), int(x)] == 0)
        put("signal", x, v - 0.3, ask=False)
        signals.append([name + "_" + end, x, round(v - 0.3, 2)])
    cross = []
    for road in k["roads"]:
        for a, b in land._dense(road):
            if abs(b - y) < 0.9 and all(abs(a - c) > 7 for c in cross):
                cross.append(a)
    for x in cross:
        for d in (-2, 2):
            props.listed.append({"piece": B + "crossing", "at": [round(x + d, 1), y, 0.0], "size": 1.0, "turn": 0, "tip": 0})
    flats += [[x0, y - 2.6, x1, y + 2.6, 0] for x0, x1 in ((-16, 1), (W - 1, W + 16))]
    gates += [[x, y, 5.5] for x in (-3.0, 0.5, W - 0.5, W + 3.0)]

# --- the works along the north, sheds and chimneys
high_to = next(x for x in range(20, W) if C[9, x] != 2 and C[9, min(W - 1, x + 6)] != 2 and C[10, x] != 2 and x > 70)
for x in range(18, W - 10, 27):
    up = 2.0 if x < high_to - 8 else 0.0
    if abs(x - high_to) < 9 or C[11, x] == 0 and C[9, x] == 0 and x > high_to + 60:
        continue
    flats.append([x - 7, 0, x + 7, 8 if C[8, x] else 7, int(up)])
    gates.append([x, 3, 6.5])
    put("hall", x, 3.0, up, ask=False)
    if x % 2:
        put("chimney", x + 8.5, 1.4, up, 0, 0, 0.8, ask=False)

# --- the named places
x, y0, y1, up = ground_of("steelworks")
for d in (-10.5, 0.0, 10.5):
    put("hall", x + d * 0.88, y0 + 3.0, up, 0, 0, 0.85)
for d in (-8.0, 0.0, 8.0):
    put("furnace", x + d, y0 + 12.2, up)
    molten.append({"wide": 0.42, "every": 90.0, "plate": 0.1, "line": [[x + d, y0 + 15.2], [x + d, y0 + 18.5], [x + d * 0.85, y0 + 23], [x + d * 0.85, y1 + 2]]})
for d in (-11.4, 11.4):
    put("chimney", x + d, y0 + 20.5, up)
for d in (-4.0, 4.0):
    put("tank", x + d, y0 + 19.4, up)
    put("ingots", x + d, y0 + 15.6, up)
group("yard", x - 3.5, y0 + 26.0, up, free=True)
group("siding", x + 3.5, y0 + 26.0, up, free=True)

x, y0, y1, up = ground_of("crane yard")
put("crane", x - 6.4, y0 + 5.0, up, ask=False)
put("crane", x + 6.6, y0 + 5.0, up, ask=False)
for a, b, h, t in ((-9.6, 2.2, 0, 0), (-9.6, 2.2, 1.36, 3), (-5.8, 2.4, 0, 0), (-1.6, 6.9, 0, 90), (1.2, 2.3, 0, 0), (4.9, 2.3, 0, 0), (3.1, 2.3, 1.36, -2), (9.6, 3.2, 0, 90), (-7.8, 7.4, 0, 0), (6.0, 7.5, 0, 0), (9.9, 7.4, 0, 0)):
    put("crate", x + a, y0 + b, up + h, t, ask=False)
put("ingots", x + 2.2, y0 + 6.6, up)
put("ingots", x - 4.4, y0 + 7.5, up)

x, y0, y1, up = ground_of("the stack")
put("chimney", x, y0 + 15.0, up)
put("furnace", x, y0 + 8.6, up, 0, 0, 0.84)
group("store", x, y1 - 2.4, up, free=True)

x, y0, y1, up = ground_of("the wreck")
put("engine", x + 2.3, y0 + 4.4, up + 0.95, -18, 84)
put("wagon", x - 2.8, y0 + 5.6, up + 0.55, 24, 70)
put("wagon", x - 4.4, y0 + 2.4, up, -38)
put("wagon", x + 4.4, y0 + 2.0, up, 12, 0, 0.95)
group("bench", x - 6.2, y1 - 1.9, up, free=True)

x, y0, y1, up = ground_of("the coke ovens")
for d in (-3.4, 3.4):
    put("furnace", x + d, y0 + 3.6, up, 0, 0, 0.72)
group("bench", x - 0.4, y1 - 1.3, up, free=True)

x, y0, y1, up = ground_of("the pump house")
put("tank", x - 2.0, y0 + 3.0, up, 0, 0, 0.95)
put("tank", x + 2.0, y0 + 3.0, up, 30, 0, 0.8)
group("post", x, y1 - 1.8, up, free=True)

x, y0, y1, up = ground_of("the western sheds")
put("hall", x - 2.0, y0 + 3.0, up, 0, 0, 0.8)
group("forge", x + 5.0, y0 + 4.0, up, 0, 0.9, free=True)

x, y0, y1, up = ground_of("the drawing office")
put("hall", x - 2.6, y0 + 3.6, up, 0, 0, 0.95)
group("founder", x + 5.6, y0 + 4.2, up, free=True)
group("bench", x - 3.2, y1 - 1.9, up, free=True)
group("wash", x + 2.0, y1 - 1.8, up, free=True)

x, y0, y1, up = ground_of("the furnaces")
for d in (-6.8, 0.0, 6.8):
    put("furnace", x + d, y0 + 4.0, up, 0, 0, 0.84)
CAST = next((p["at"], p["r"]) for p in m["places"] if p["name"] == "the casting floor")
for d in (-6.8, 0.0):
    molten.append({"wide": 0.34, "every": 4.0, "plate": 1.9, "line": [[x + d, y1 + 0.5], [x + d, y1 + 8], [x + d * 0.9, CAST[0][1] - 8.5]]})
    for i in range(3):
        sparks.append([x + d, y1 + 2 + 4 * i, up + 0.1, 5, 2.6 + i * 0.13, 0.8, 0.9])

x, y0, y1, up = ground_of("the boiler house")
put("tank", x - 4.2, y0 + 3.4, up + 0.7, 70, 84, 1.1)
put("hall", x + 2.0, y0 + 3.4, up, 0, 0, 0.75)
group("forge", x + 4.0, y1 - 3.0, up, 0, 0.95, free=True)
group("store", x - 4.6, y1 - 2.0, up, free=True)

x, y0, y1, up = ground_of("the signal tower")
put("chimney", x + 2.6, y0 + 5.2, up, 0, 0, 0.62)
group("post", x - 2.4, y0 + 3.2, up, 0, 1.15, free=True)
group("yard", x + 1.6, y1 - 2.8, up, 0, 0.9, free=True)

x, y0, y1, up = ground_of("slag heap")
for i in range(22):
    a, q = i * 2.4, 1.3 * math.sqrt(i)
    u, v = x + math.cos(a) * q * 1.5, (y0 + y1) / 2 + math.sin(a) * q * 0.8
    if C[int(min(H - 1, v)), int(u)] == 0:
        props.listed.append({"piece": B + "slag", "at": [round(u, 2), round(v, 2), up + 0.02], "size": round(1.35 - 0.02 * i, 2), "turn": i * 77 % 360, "tip": 0})
glows.append([x, (y0 + y1) / 2, 5.0])

x, y0, y1, up = ground_of("the cold ladle")
put("tank", x, y0 + 3.0, up + 0.8, 60, 80, 1.15)
put("ingots", x - 1.0, y1 - 2.0, up, 8, 0, 0.9)

# --- the other islands: one of the artist's groups each, whichever stands there best, never the same beside itself
FIVE, THREE = ["yard", "forge", "siding", "founder"], ["post", "store", "bench", "wash"]
last, empty = [], []
for name, box in BOX.items():
    if not name.startswith(("yard nook", "plateau nook", "pile")):
        continue
    a, b, c, d, up = own(name)
    flats.append([a, b, c, d, int(up)])
    props.rooms.append([(a + c) / 2, (b + d) / 2, max(c - a, d - b) / 2])
    props.taken.append(((a + c) / 2, (b + d) / 2))
    halves = [[a, b, c, d]] if c - a < 11 else [[a, b, (a + c) / 2, d], [(a + c) / 2, b, c, d]]
    for q in halves:
        best = scenes.fits(props, foundry_groups.placed, FIVE, q, up, "painted_props/things/", (), last[-2:]) or scenes.fits(props, foundry_groups.placed, THREE, q, up, "painted_props/things/", (), last[-2:])
        if best:
            last.append(best[1])
            group(best[1], best[2], best[3], up, best[4], best[5])
        else:
            empty.append(name)
print("empty:", empty)

# --- camps, the Blight, and small things on the floor
for n, (kind, x, y) in enumerate(camps):
    w = random.Random(n + 90)
    up = 2.0 if C[int(y)][int(x)] == 2 else 0.0
    what = {"bull": ("painted/bones/ribs", "painted/bones/bones", "painted/bones/skull", "painted/bones/bones"), "hexer": ("painted/bog/cattail_a", "painted/bog/cattail_b", B + "gear", "painted/bog/cattail_a", "painted/bog/cattail_b"),
            "brothers": (I + "stones/scree_b", B + "bars", I + "stones/stone_c", I + "stones/scree_b", B + "bars", I + "stones/stone_a")}[kind]
    size = {"ribs": 0.85, "skull": 0.8, "bones": 0.95, "cattail_a": 0.68, "cattail_b": 0.66, "scree_b": 0.5, "stone_a": 0.5, "stone_c": 0.6}
    for p, a, b in strew.about(w, x, y, what, 3.7, 4.2):
        q = p.split("/")[-1]
        if C[int(b)][int(a)] in (1, 2) and not (kind == "brothers" and math.hypot(a - x, b - y + 4.5) < 2.6):
            props.listed.append({"piece": p, "at": [a, b, round(up - (0.14 if q in ("ribs", "skull") else 0.03), 2)], "size": size.get(q, 1.0), "turn": w.randrange(360), "tip": 0})
    k["lights"].append([x, y + 0.5, 5.5, 0.6])
blight, roots = [], []
for n, (x, y) in enumerate(m["enemy"]["halls"]):
    blight.append([x + 0.5, y + 0.5])
    for i in range(8):
        a, q = n * 2.0 + i * 0.785 + r.uniform(-0.3, 0.3), r.uniform(2.5, 3.1)
        on = [(x + 0.5 + math.cos(a) * (q + j), y + 0.5 + math.sin(a) * (q + j)) for j in (0.0, 2.0, 4.0, 5.5)]
        tier = {int(C[int(v), int(u)]) for u, v in on}
        if tier in ({1}, {2}):
            roots.append({"den": n, "piece": I + "growth/creep_" + "abc"[i % 3], "at": [round(on[0][0], 2), round(on[0][1], 2), 2.0 if tier == {2} else 0.0], "size": round(r.uniform(0.85, 1.1), 2), "turn": round(-math.degrees(a)) % 360})
busy = [(x, y, 11) for x, y in m["starts"] + m["expands"]] + [(x, y, 4.0) for x, y in m["ore"] + m["vents"]] + [(x, y, 7) for _, x, y in camps] + [(f[0], f[1], f[2] + 1.5) for f in k["floors"]] + [(f[0], f[1], f[2] + 2) for f in k["squares"]]
busy += [(q["foot"][0], q["foot"][1], 6.0) for q in land.ramps] + [(x, y, 9.0) for a, b, c, d in decks for x in ((a + c) / 2,) for y in range(b, d + 1, 6)] + [(x, y, 6) for x, y in props.taken]
GROUPS = ((B + "mould", B + "mould", B + "bars"), (B + "coil", B + "coil", B + "chain"), (B + "hook", B + "chain"), ("low_lunch", "low_buckets"), (B + "gear", B + "gear", B + "bars"), ("low_wheels", "low_buckets"), (B + "cart", B + "chain"), ("low_lanterns", "low_lunch"), (B + "mould", B + "hook"), (B + "cart", B + "bars", B + "gear"), ("low_wheels", B + "chain"))
groups = strew.groups(r, C.tolist(), k["roads"], busy, 11.0)
for n, (x, y) in zip(strew.spread(len(GROUPS), groups), groups):
    up = 2.0 if C[int(y)][int(x)] == 2 else 0.0
    for q, a, b in strew.about(r, x, y, GROUPS[n % len(GROUPS)]):
        full = q if "/" in q else "painted_props/things/" + q
        turn = r.randrange(360)
        props.listed.append({"piece": full, "at": [a, b, up], "size": round(r.uniform(0.92, 1.0), 2), "turn": turn, "tip": 0})
        if q == "low_lanterns":
            props.listed.append({**props.listed[-1], "piece": "painted_props/lit/low_lanterns"})
            props.lamps.append([a, b, 2.2, "#e0a050", up + 0.05])
        if q.endswith("mould"):
            glows.append([a, b, 1.7])
grates = [(math.floor(x) + 0.5, math.floor(y) + 0.5) for x, y in strew.groups(r, C.tolist(), k["roads"], busy + [(x, y, 5) for x, y in groups], 20, 1.0, 2, 1.0)[:20]]
for x, y in grates:
    smokes.append([x, y, (2.0 if C[int(y)][int(x)] == 2 else 0.0) + 0.1, 5, 4.6, 2.0, 0.8, "c9cfc8", 0.5])

# --- floors, and what the painter asks of a foundry
rings += [[CAST[0][0], CAST[0][1], CAST[1] - 2.4, 0.30], [CAST[0][0], CAST[0][1], CAST[1] - 3.1, 0.12]]
plates = []
for x, y in strew.groups(r, C.tolist(), k["roads"], busy + [(x, y, 4) for x, y in groups], 17, 1.0, 2.5, 1.0)[:28]:
    plates.append([round(x, 1), round(y, 1), r.randrange(-30, 30), 0.8])
ramps = []
for q in land.ramps:
    x0, y0, x1, y1 = q["box"]
    rows = []
    for y in range(y0, y1):
        xs = [x for x in range(x0, x1) if C[y, x] == 3]
        if xs:
            rows.append([y, min(xs), max(xs) + 1])
    ramps.append({"box": q["box"], "rows": rows, "foot": q["foot"], "up": q["up"], "long": q["long"], "wide": q["wide"]})
boards = [b for b in k["boards"]] + [[[(x0 + x1) / 2, y0 - 0.5], [0, 1], y1 - y0 + 1, x1 - x0 + 0.6, 1.3] for x0, y0, x1, y1 in decks]
for a, b, c, d, *_ in flats:
    if b > 8:
        k["lights"].append([(a + c) / 2, (b + d) / 2 + 0.8, 5.0, 0.75])
for name, y in TRACKS.items():
    k["lights"] += [[x, y, 7.0, 0.6] for x in range(24, W - 10, 38)] + [[6, y, 6, 0.85], [W - 7, y, 6, 0.85]]
print("over ways:", scenes.settle(props, [smokes, sparks, glows, props.lamps], [(x, y, 6) for _, x, y in camps]))
plan = {"theme": "painted_foundry", "ground": "painted_foundry_ground/", "seed": 13, "shade": [0.80, -0.42], "roads": k["roads"], "floors": k["floors"], "squares": k["squares"], "plates": plates, "iron": [[0, 0, W, H, 0.84, 2], [0, 0, W, H, 0.60, 1]], "boards": boards, "setts": True,
        "paving": k["paving"], "lights": k["lights"], "ramps": ramps, "decks": decks, "camps": camps, "blight": blight, "roots": roots, "signals": signals, "grates": grates, "smokes": smokes, "sparks": sparks, "rails": [[int(y - 1.5), int(y + 1.5)] for y in TRACKS.values()],
        "sunk": [[-20, CHASM[1], W + 20, CHASM[3]], [-20, PIT[1], W + 20, H + 20]], "abyss": [-20, CHASM[1] - 2, W + 20, H + 20], "course": [[mid, 3.4, 13], [PIT[1] + 8, 2.6, 8]], "mouths": mouths, "nooks": [f for f in flats if f[1] > 8], "built_on": [],
        "rings": rings, "drags": drags, "flats": flats, "gates": gates, "molten": molten, "casts": [], "glow": glows, "lamps": props.lamps, "listed": props.listed, "blocks": blocks,
        "trees": [], "forest": [], "crowns": {}, "stones": [], "spots": [], "built": [], "held": [], "decals": [], "forms": []}
text = []
for a, v in plan.items():
    many = isinstance(v, list) and v and isinstance(v[0], (list, dict))
    text.append(' "%s": %s' % (a, "[\n  " + ",\n  ".join(json.dumps(q) for q in v) + "\n ]" if many else json.dumps(v)))
open(R + "data/land/painted/%s.json" % NAME, "w").write("{\n" + ",\n".join(text) + "\n}\n")
print(len(props.listed), "pieces,", len(decks), "bridges", decks, len(groups), "groups,", len(mouths), "mouths; left out:", out, props.out)
