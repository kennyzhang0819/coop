"""Writes data/land/foundry.json, what stands where on the map `foundry`: python3 tools/hd_map/foundry_plan.py"""
import json
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
r = random.Random(7)
listed, spots, decals, slag, lights, wires = [], [], [], [], [], []


def put(name, x, y, turn=0, size=1.0, h=None, tip=None, dust=None):
    q = {"piece" if "/" in name else "group": name, "at": [x, y] + ([h] if h is not None else [])}
    if turn:
        q["turn"] = turn
    if size != 1.0:
        q["size"] = size
    if tip:
        q["tip"] = tip
    if dust is not None:
        q["dust"] = dust
    listed.append(q)


# --- the steelworks: hall in front, crane, furnace and stoves behind, so that nothing hides the track
put("halls/cast_hall", 70.5, 141.6)
put("halls/gantry", 70.5, 147.2, size=1.0)
put("steel/blast_furnace", 66.5, 152.5)
for i in range(3):
    put("steel/stove", 74.2 + i * 3.7, 153.5)
put("works/chimney", 60.2, 154.5, size=1.1)
put("works/chimney", 84.0, 157.5)
put("halls/shed_a", 80.4, 146.6, 90, 0.8)
put("halls/silos", 60.6, 143.2, 90, 0.85)
put("lots/pipe_rack", 77.0, 148.6)
put("lots/rack_end", 71.0, 148.9, 180)
put("steel/pour_stand", 80.2, 140.0)
put("lots/flat_slabs", 62.0, 136.6, 4)
put("lots/ingots", 80.6, 136.4, 8)
put("lots/ingots", 78.6, 136.2, -4)
put("lots/floodlight", 58.8, 134.8)
put("lots/floodlight", 82.2, 134.8)
put("lots/coal", 60.0, 149.4)
lights += [[70.5, 140.6, 3.0, "ff7a2c", 4.0, 9.0], [66.5, 148.0, 3.0, "ff6a22", 5.0, 9.0], [66.5, 152.5, 14.5, "ff6a22", 2.0, 6.0]]
spots += [["dark", 70, 141, 11], ["floor", 70, 135.5, 6], ["junk", 80, 141, 5], ["dark", 66, 150, 9], ["junk", 61, 139, 4]]

# --- the yard of cranes
put("halls/gantry", 114.2, 116.4, 0, 0.74)
put("halls/gantry", 125.9, 116.4, 0, 0.74)
for x, y, g, t in ((111.2, 117.9, "row", 0), (117.4, 113.4, "stacked", 0), (121.2, 117.7, "row", 2), (129.0, 113.8, "stacked", 90), (112.0, 114.0, "goods", 0), (123.4, 113.8, "goods", 180)):
    put(g, x, y, t)
put("lots/flat_slabs", 126.6, 119.2, -2)
put("lots/floodlight", 109.0, 119.9)
put("lots/floodlight", 131.0, 119.9)
spots += [["floor", 114, 116, 7], ["floor", 126, 116, 7], ["junk", 120, 117, 4]]

# --- the stack between the starts
put("steel/great_stack", 43.5, 18.4, 0, 0.74)
put("lots/transformer", 42.2, 24.2, 0)
put("lots/transformer", 45.0, 24.2, 0)
put("yard/antenna", 45.0, 13.0, -30, 0.9)
put("works/tank", 43.4, 10.4, 0, 0.75)
lights += [[43.6, 22.4, 3.4, "ff7a2c", 3.5, 7.0]]
spots += [["dark", 43.5, 14, 9], ["floor", 43.5, 23, 5]]

# --- the slag heap
for x, y, t, s in ((99.6, 140.4, 0, 1.05), (103.6, 140.4, 40, 1.15), (107.2, 140.0, 90, 0.8), (97.9, 141.8, 130, 0.55), (101.8, 141.9, 200, 0.6), (106.2, 142.0, 20, 0.55), (101.6, 138.6, 70, 0.5)):
    put("lots/slag_a" if t % 40 else "lots/slag_b", x, y, t, s, 0.0)
lights += [[103, 139.6, 2.4, "ff5a1e", 3.0, 8.0]]
spots += [["dark", 103, 141, 10], ["scorch", 103, 141, 9], ["junk", 109, 141, 4]]

# --- the wreck
put("deadtrain", 62.3, 62.7, 0, 0.74)
put("yard/heap_b", 65.9, 62.2, 40, 0.5)
spots += [["scorch", 61.5, 64, 8], ["junk", 62, 66, 7]]
decals += [[5, 62, 71.0, 2.6, 2.2, 10], [2, 58, 57.8, 2.6, 1.6, 0], [12, 69.5, 64, 1.4, 1.4, 0]]

# --- the works along the north edge
x = 3.0
row = ["works/foundry", "tanks", "halls/shed_b", "halls/silos", "works/cooler", "halls/shed_a", "steel/gasometer", "works/foundry", "tanks", "steel/stove", "halls/shed_b"]
wide = {"works/foundry": 13.0, "tanks": 9.5, "halls/shed_b": 8.0, "halls/silos": 9.0, "works/cooler": 6.0, "halls/shed_a": 10.0, "steel/gasometer": 9.0, "steel/stove": 5.0}
i = 0
while x < 172:
    n = row[i % len(row)]
    if not (x < 50 and x + wide[n] > 38):  # room for the great stack to be seen
        put(n, x + (2.4 if n == "tanks" else wide[n] / 2), (-1.0 if n != "tanks" else 0.6) - (1.4 if n in ("steel/gasometer", "works/foundry") else 0))
    x += wide[n] + 0.8
    i += 1
for x in range(8, 78, 19):
    if not 34 < x < 48:
        put("racks", x, 4.4)
for x in (6, 30, 56, 77, 92, 112):
    put("works/chimney", x, -6.0, size=1.0)
for x in (25.5, 52, 74.5):
    put("lots/floodlight", x, 5.0)
# --- and the empty north east
for n, x, y, t in (("steel/gasometer", 124.5, 12.5, 0), ("steel/gasometer", 133.0, 11.5, 0), ("halls/shed_a", 142.5, 12.6, 0), ("halls/silos", 152.0, 11.0, 0), ("halls/shed_b", 160.5, 12.4, 0), ("racks", 126, 18.0, 0), ("racks", 146, 18.0, 0), ("lots/coal", 166.8, 12.0, 0), ("lots/coal", 166.2, 16.4, 40), ("works/cooler", 121.6, 17.2, 0), ("power", 140.4, 17.2, 0)):
    put(n, x, y, t)
# --- between the second base and the third
for n, x, y, t in (("works/tank", 83.7, 38.4, 0), ("halls/silos", 84.3, 14.8, 90), ("lots/water_tower", 84.4, 22.2, 0), ("halls/shed_b", 84.5, 29.0, 90)):
    put(n, x, y, t, 0.7 if n == "halls/silos" else (0.55 if "shed" in n else 0.75))

# --- the chasm: pipes across it, slag in it, what stands on its floor
for x in (18.0, 108.5, 130.5, 163.5):
    for y in (92.8, 104.6):
        put("halls/main_pipe", x, y, 90, h=-1.9)
put("halls/main_pipe", 48.6, 92.8, 90, h=-1.9)
put("halls/main_pipe", 48.6, 101.0, 90, 0.94, h=-1.9)
for x, y, k in ((8, 99, .7), (21, 101, .8), (45, 95, .8), (58, 97, 1.0), (70, 95, .9), (79, 100, .8), (104, 99, .9), (116, 101, 1.0), (124, 95, .8), (138, 99, 1.0), (146, 94, .7), (162, 99, .9), (172, 97, .7), (92, 156, .8), (112, 157, .9), (134, 157, .7), (156, 158, .8)):
    slag.append([x, y, r.uniform(5.5, 8), k * 0.8])
for x, y, s in ((55, 100, 1.0), (77, 92, .9), (113, 94, 1.0), (121, 104, .9), (143, 103, 1.0), (169, 103, .9), (6, 93, .9), (100, 155, .9), (146, 157, 1.0)):
    put("works/chimney", x, 101 if x == 113 else y, size=s, h=-11.5)  # off the light railway
for x, y, s in ((63, 90.6, 0.9), (135, 91, 1.0), (103, 105.6, .9), (125, 99, .8)):
    put("works/tank", x, y, size=s, h=-6.4)
pillars = [[66.5, 100.2, -10.8, 1.5], [116.5, 90.6, -11, 1.4], [128, 106, -11, 1.5], [142, 90.2, -11, 1.5], [12, 106, -11, 1.5], [168, 90.5, -11, 1.5], [96.5, 151.5, -10.5, 1.4], [120, 154.5, -11, 1.5], [88, 152, -11, 1.5]]
put("works/wagon", 66.6, 100.0, 25, h=-2.75, tip=[-8, -14])
put("works/crane", 142.1, 90.2, 200, 0.8, h=-2.8)
put("lots/tanker", 128.0, 106.0, -30, h=-2.7, tip=[24, 0])

# --- what moves: slag carts on a light railway through the chasm, automata in the works
runs = []
for i in range(-5, 50):
    put("lots/trestle", i * 4 + 2, 95.3, h=-3.9)
runs.append({"pieces": ["lots/cart"] * 4, "gap": 2.15, "from": [-20, 95.3, -3.9], "to": [198, 95.3, -3.9], "speed": 1.7, "trains": 5, "light": "ff7a2c"})
runs.append({"pieces": ["lots/stoker"], "from": [64.8, 135.3, 0.05], "to": [77.0, 135.3, 0.05], "speed": 1.3, "back": True})
runs.append({"pieces": ["lots/stoker"], "from": [110.4, 119.5, 0.05], "to": [119.0, 119.5, 0.05], "speed": 1.2, "back": True})

# --- trains standing beyond the ends of the tracks
for z in (78.5, 127.5):
    for k, n in enumerate(("works/engine", "works/wagon", "lots/tanker")):
        put(n, -3.6 - k * 5.8, z, 0 if n == "works/engine" else 0, h=0.24)
        put(n if k else "works/engine", 179.4 + k * 5.8, z, 180, h=0.24)

# --- masts along the west
for a in ([[2.4, 20, 2.0], [2.4, 36, 2.0], [2.0, 52, 0.0], [2.0, 68, 0.0]], [[173.4, 24, 0.0], [173.4, 40, 0.0], [173.4, 56, 0.0], [173.4, 71, 0.0]], [[173.4, 112, 0.0], [173.4, 122, 0.0]]):
    for x, y, h in a:
        put("works/pylon", x, y, 90, 0.9, h)
    wires.append(a)

# --- marks: before and after ramps, round halls, where there was fighting
for x, y, w, t in ((37, 42.6, 3.6, 0), (37, 61.2, 3.6, 0), (112.6, 40, 3.4, 90), (129.4, 40, 3.4, 90), (144, 60.6, 4.4, 0), (144, 76.2, 4.4, 0), (38.6, 112, 2.6, 90), (53.4, 112, 2.6, 90), (68.6, 111, 2.6, 90), (83.2, 111, 2.6, 90), (125.6, 142, 3.6, 90), (143.6, 142, 3.6, 90),
        (33, 86.6, 5.2, 0), (33, 111.2, 5.2, 0), (91.5, 86.6, 5.2, 0), (91.5, 111.2, 5.2, 0), (153, 86.8, 2.6, 0), (153, 111.2, 2.6, 0)):
    decals.append([7, x, y, w, w * 0.42, t])
for x, y, s in ((27.5, 34.5, 2.2), (56.5, 28.5, 2.2), (60, 113, 2.4), (146, 46, 3.0), (152, 135, 2.6), (22, 65, 1.8), (91.5, 81.6, 2.2)):
    decals.append([8, x, y, s, s, 0])
for x, y in ((29, 20), (29, 38), (12, 40), (53, 33), (72, 31), (58, 40), (55, 108), (64, 118), (132, 34), (158, 34), (132, 56), (158, 56), (146, 58), (148, 150), (164, 136)):
    decals.append([6, x, y, 0.75, 0.75, 0])
for x, y in ((92, 100), (33, 98), (146, 46), (104, 128), (60, 112), (122, 142)):
    spots.append(["scorch", x + 3, y + 2, 2.4])
    if y not in (98, 100):
        spots.append(["junk", x - 3, y - 1, 3.0])
    decals.append([5, x + 3, y + 2, 2.2, 2.2, r.uniform(0, 360)])
# what lies where: iron at the crossings, stone where the yard was paved, gravel by the rails
for x in (33, 91.5, 144, 61, 118, 24, 153):
    spots.append(["floor", x, 78.5, 3.6])
    spots.append(["floor", x, 127.5, 3.6])
for x, y, q in ((60, 124, 7), (92, 118, 8), (46, 134, 7), (118, 132, 7), (30, 122, 6), (92, 134, 6), (104, 114, 4), (50, 73, 7), (100, 73, 6), (122, 78, 6), (110, 50, 6), (102, 32, 6), (18, 74, 5), (148, 118, 7), (26, 142, 7)):
    spots.append(["paving", x, y, q])
for x, y, q in ((40, 145, 7), (16, 134, 6), (134, 128, 6), (160, 112, 6), (76, 66, 7), (118, 60, 6), (94, 44, 6), (160, 24, 5)):
    spots.append(["crust", x, y, q])

plan = {
    "theme": "foundry",
    "edges": {"upper": {"depth": 0.62, "push": 0.04, "slack": 0.16}},
    "districts": [
        {"box": [120, 26, 170, 78], "modules": ["walls2/wall_chute", "walls2/wall_great", "walls/wall_pipes", "walls2/wall_steam", "walls2/wall_chute", "walls/wall_fan", "walls2/wall_boiler", "walls2/wall_great", "walls/wall_panels"]},
        {"box": [38, 102, 86, 124], "modules": ["walls2/wall_gate", "walls/wall_plain", "walls2/wall_gate", "walls2/wall_ladder", "walls/wall_panels", "walls2/wall_broken"]},
        {"box": [124, 129, 176, 160], "modules": ["walls/wall_arches", "walls2/wall_broken", "walls/wall_plain", "walls2/wall_ladder", "walls/wall_panels", "walls2/wall_boiler", "walls/wall_fan"]}],
    "flats": [[94, 134, 112, 147], [119.5, 7, 171, 20], [80, 7, 87, 43], [-20, 76, 7, 81], [170, 76, 200, 81], [-20, 125, 6, 130], [170, 125, 200, 130]],
    "bridges": [
        {"box": [26, 88, 14, 22], "deck": ["walls2/road_plain", "walls2/road_patched", "walls2/road_plain", "walls2/road_torn"], "length": 4.0, "wide": 14.5, "pier": "walls2/road_pier", "every": 2, "along": "y"},
        {"box": [84, 88, 15, 22], "deck": ["walls2/road_plain", "walls2/road_patched", "walls2/road_plain", "walls2/road_torn"], "length": 4.0, "wide": 14.5, "pier": "walls2/road_pier", "every": 2, "along": "y"},
        {"box": [150, 88, 6, 22], "deck": "walls2/walk", "length": 3.0, "wide": 6.0, "pier": "works/pier", "every": 2, "along": "y"}],
    "spots": spots, "listed": listed,
    "scatter": [
        {"region": "steelworks", "pieces": ["yard/barrels", "yard/crates", "yard/heap_a", "yard/heap_b", "lots/ingots", "yard/girders"], "many": 14, "size": [0.75, 1.0], "turn": 0},
        {"region": "crane yard", "pieces": ["yard/barrels", "yard/crates", "yard/spool", "yard/girders"], "many": 12, "size": [0.75, 1.0], "turn": 0},
        {"box": [119, 8, 171, 20], "groups": ["goods", "scrapyard", "stacked", "power"], "many": 10},
        {"box": [0, -4, 176, 7], "pieces": ["yard/barrels", "yard/crates", "lots/transformer", "yard/heap_a", "lots/coal"], "many": 40, "size": [0.8, 1.0], "turn": 0},
        {"box": [54, 58, 70, 70], "pieces": ["yard/heap_a", "yard/girders", "rocks/boulder_c", "yard/barrels"], "many": 9, "size": [0.5, 0.8], "turn": 0}],
    "pillars": pillars, "slag": slag, "lights": lights, "wires": wires, "runs": runs,
    "decals": [[*d[:3], round(d[3], 2), round(d[4], 2), round(d[5])] for d in decals],
}
out = ["{"]
for i, (k, v) in enumerate(plan.items()):
    c = "," if i < len(plan) - 1 else ""
    if isinstance(v, list) and v and isinstance(v[0], dict):
        out += [f' "{k}": ['] + ["  " + json.dumps(q) + ("," if j < len(v) - 1 else "") for j, q in enumerate(v)] + [f" ]{c}"]
    else:
        out.append(f' "{k}": {json.dumps(v)}{c}')
open(os.path.join(ROOT, "data", "land", "foundry.json"), "w").write("\n".join(out + ["}"]) + "\n")
print(len(listed), "listed,", len(spots), "spots")
