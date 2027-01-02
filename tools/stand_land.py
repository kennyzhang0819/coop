"""A stand-in for the land of Last Stand, flat and plain: python3 tools/stand_land.py writes data/maps/stand.json. The names are what
sim/missions/stand.gd asks for."""
import json, os

N, KEEP = 128, (64, 74)
SIDES = {"north": (0, -1), "west": (-1, 0), "east": (1, 0), "south": (0, 1)}
walls, places = [], [{"name": "the keep", "kind": "keep", "at": list(KEEP), "r": 8, "what": "the last house"}]
for ring, half, gate in (("outer", 30, 4), ("inner", 14, 4)):
    for side, (x, y) in SIDES.items():
        if side != "south":
            places.append({"name": "the %s%s gate" % ("inner " if ring == "inner" else "", side), "kind": "gate", "at": [KEEP[0] + x * half, KEEP[1] + y * half], "r": 5, "what": "a gate"})
        for i in range(-half, half + 1, 2):
            if side != "south" and abs(i) <= gate - 1:
                continue
            if side in ("west", "east") and abs(i) == half:
                continue  # the corners belong to north and south
            at = [KEEP[0] + x * half + i * abs(y), KEEP[1] + y * half + i * abs(x)]
            walls.append({"ring": ring, "side": side, "kind": "fort_wall", "at": at})
        if side != "south":
            for i in (-2, 2):
                walls.append({"ring": ring, "side": side, "kind": "fort_gate", "gate": True, "at": [KEEP[0] + x * half + i * abs(y), KEEP[1] + y * half + i * abs(x)]})
gates = [{"name": q["name"], "at": q["at"], "ring": 2 if "inner" in q["name"] else 1, "side": q["name"].split()[-2], "wide": 8} for q in places if q["kind"] == "gate"]
rows = ["".join("0" if x < 2 or x >= N - 2 or y < 2 or y >= 108 else "1" for x in range(N)) for y in range(N)]
roads = [{"name": "north", "line": [[64, 5], [64, 44], list(KEEP)]}, {"name": "west", "line": [[5, 62], [34, 74], list(KEEP)]}, {"name": "east", "line": [[123, 62], [94, 74], list(KEEP)]}]
out = {"size": [N, N], "rows": rows, "ore": [], "vents": [], "starts": [list(KEEP)], "expands": [], "waves": [], "camps": [], "objectives": [], "enemy": {"halls": [], "spines": [], "spores": []},
       "sights": [], "scenery": [], "lanes": [], "places": places, "islands": [], "strongholds": [], "gates": gates, "roads": roads, "walls": walls, "bare": True}
json.dump(out, open(os.path.join(os.path.dirname(__file__), "../data/maps/stand.json"), "w"), separators=(",", ":"))
print(len(walls), "pieces of wall")
