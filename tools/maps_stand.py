#!/usr/bin/env python3
"""The land of the Last Stand (docs/stand.md): writes data/maps/last_gate.json and docs/images/maps/last_gate-plan.jpg: python3 tools/maps_stand.py
Walls, towers and gates are no rock in the cells but pieces that break: `walls`, put up by sim/fort.gd; `fort` is the same for who paints the ground."""
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
import maps_large
from maps import HERE, LOW, VOID, Map, scene, sight

N = maps_large.N = 128
LONG = {"fort_wall": (4, 2), "fort_gate": (8, 2), "fort_tower": (4, 4), "old_wall": (4, 2), "old_gate": (6, 2), "old_tower": (3, 3), "fort_keep": (9, 9)}
QUARTER = {"south": 90, "north": -90, "west": 180, "east": 0}   # where a piece looks, as the sim's angles


class Stand(Map):
    def __init__(self):
        super().__init__(N, N, 77)
        self.walls = []

    def piece(self, kind, x, y, ring, side, run=0, twin=True):
        """A piece whose upper left cell is x, y, and its twin over the middle line; along the west and the east it stands turned."""
        b, h = LONG[kind]
        up = side in ("west", "east") and b != h
        if up:
            b, h = h, b
        two = [(x, side)] + ([(N - x - b, {"west": "east"}.get(side, side))] if twin else [])
        for i, (x0, s) in enumerate(two):
            self.walls.append({"k": kind + ("_up" if up else ""), "at": [x0 + b / 2, y + h / 2], "ring": ring, "side": s, "run": run * 2 + i, "face": QUARTER[s]})

    def size_of(self, w):
        b, h = LONG[w["k"].removesuffix("_up")]
        return (h, b) if w["k"].endswith("_up") else (b, h)


def last_gate():
    m = Stand()
    m.poly([(7, 8), (40, 7), (90, 7), (120, 8), (121, 60), (121, 106), (64, 108), (7, 106), (7, 60)], LOW, 0.9)
    m.path([(72, -6), (72, 12)], 7, LOW, 0.4); m.path([(-6, 52), (14, 56)], 7, LOW, 0.4); m.path([(134, 90), (112, 88)], 7, LOW, 0.4)
    # outside: knolls, a grove, and the blocks of houses; all of it can be walked round
    for q in ((20, 34, 4, 3), (112, 44, 4, 3), (110, 20, 5, 4), (18, 104, 4, 3), (104, 104, 4, 3)):
        m.blob(*q, VOID)
    village = [(56, 9), (57, 17), (48, 13), (80, 9), (79, 17), (87, 13)]
    houses = village + [(10, 66), (11, 74), (113, 68), (114, 76)]
    for x, y in houses:
        m.c[y:y + 5, x:x + 5] = VOID
    m.c[65:80, :10] = VOID; m.c[67:82, 119:] = VOID                               # the cottages stand against the forest
    m.c[14:23, 30:39] = VOID                                                     # the mill
    trees = [(98, 10), (102, 13), (97, 15), (106, 9), (101, 18)]
    for x, y in trees:
        m.c[y, x] = VOID
    m.c[38:110, 25:103][m.c[38:110, 25:103] == VOID] = LOW
    m.poly([(-3, 110), (16, 108), (30, 104), (64, 104), (98, 104), (112, 108), (131, 110), (131, 131), (-3, 131)], VOID, 0.0)    # the mere
    inside = {"houses by the inner north gate, west": (51, 53, 56, 58), "houses by the inner north gate, east": (72, 53, 77, 58), "the stables": (43, 61, 48, 67), "the cooper's": (80, 61, 85, 67), "the bakery": (43, 82, 48, 87), "the net house": (80, 82, 85, 87),
              "the well house": (50, 60, 53, 63), "the store": (75, 60, 78, 63), "the smithy": (50, 84, 55, 89), "the guard house": (73, 84, 78, 89), "the chapel": (50, 97, 59, 104), "the boat house": (76, 99, 82, 104)}
    for x0, y0, x1, y1 in inside.values():
        m.c[y0:y1, x0:x1] = VOID
    yard = {"the fountain": (84, 50, 88, 54), "a stall, west": (82, 45, 85, 47), "a stall, middle": (87, 45, 90, 47), "a stall, east": (91, 50, 93, 53), "the camp's tent": (35, 45, 39, 48), "the camp's cart": (40, 46, 43, 48), "the camp's store": (36, 51, 39, 54),
            "the wood yard": (34, 97, 38, 100), "the saw pit": (40, 99, 43, 101), "the kitchen garden": (90, 97, 94, 100), "the garden shed": (86, 99, 88, 101), "the village well": (67, 10, 70, 13)}
    for x0, y0, x1, y1 in yard.values():
        m.c[y0:y1, x0:x1] = VOID
    lamps = [(60, 46), (67, 46), (60, 53), (67, 53), (37, 70), (37, 77), (44, 70), (44, 77), (90, 70), (90, 77), (83, 70), (83, 77), (57, 79), (70, 79), (57, 86), (70, 86), (66, 15), (75, 15)]
    for x, y in lamps:
        m.c[y, x] = VOID
    for x, y in ((50, 57), (56, 57), (57, 57), (70, 57), (71, 57), (77, 57), (47, 60), (80, 60)):        # slots between a house and a tower
        m.c[y, x] = VOID
    m.c[:2, :] = VOID; m.c[:, :2] = VOID; m.c[:, -2:] = VOID
    lab = ndimage.label(m.c != VOID)[0]
    m.c[lab != lab[80, 64]] = VOID                                               # corners nobody gets to
    # the outer ring
    m.piece("fort_gate", 60, 39, 1, "north", twin=False); m.piece("fort_tower", 56, 38, 1, "north"); m.piece("fort_tower", 28, 38, 1, "north", 1)
    for i in range(6):
        m.piece("fort_wall", 52 - 4 * i, 39, 1, "north", i); m.piece("fort_wall", 29, 62 - 4 * i, 1, "west", i)
    m.piece("fort_tower", 28, 66, 1, "west"); m.piece("fort_gate", 29, 70, 1, "west"); m.piece("fort_tower", 28, 78, 1, "west", 1)
    for i in range(5):
        m.piece("fort_wall", 29, 82 + 4 * i, 1, "west", 6 + i)
    m.piece("fort_tower", 28, 102, 1, "west", 2)
    # the inner one
    m.piece("old_gate", 61, 58, 2, "north", twin=False); m.piece("old_tower", 58, 57, 2, "north"); m.piece("old_tower", 47, 57, 2, "north", 1)
    for i in range(2):
        m.piece("old_wall", 54 - 4 * i, 58, 2, "north", i); m.piece("old_wall", 48, 64 - 4 * i, 2, "west", i); m.piece("old_wall", 48, 80 + 4 * i, 2, "west", 2 + i)
    m.piece("old_tower", 47, 68, 2, "west"); m.piece("old_gate", 48, 71, 2, "west"); m.piece("old_tower", 47, 77, 2, "west", 1); m.piece("old_tower", 47, 88, 2, "south")
    m.piece("old_wall", 62, 89, 2, "south", twin=False)
    for i in range(3):
        m.piece("old_wall", 58 - 4 * i, 89, 2, "south", 1 + i)
    m.piece("fort_keep", 60, 66, 3, "south", twin=False)
    m.starts = [[64, 80]]
    gates = [{"name": n, "at": at, "ring": r, "side": s, "wide": w} for n, at, r, s, w in (
        ("the north gate", [64, 40], 1, "north", 6), ("the west gate", [30, 74], 1, "west", 6), ("the east gate", [98, 74], 1, "east", 6),
        ("the inner north gate", [64, 59], 2, "north", 4), ("the inner west gate", [49, 74], 2, "west", 4), ("the inner east gate", [79, 74], 2, "east", 4))]
    roads = [{"name": "north", "line": [[72, 4], [72, 12], [68, 22], [64, 32], [64, 40], [64, 59], [64, 63]]},
             {"name": "west", "line": [[4, 53], [13, 56], [19, 63], [22, 71], [30, 74], [49, 74], [57, 74]]},
             {"name": "east", "line": [[124, 89], [113, 88], [108, 82], [105, 75], [98, 74], [79, 74], [71, 74]]}]
    guns = [[54, 45, "gun"], [74, 45, "gun"], [35, 64, "gun"], [35, 84, "gun"], [93, 64, "gun"], [93, 84, "gun"], [58, 83, "mortar"], [70, 83, "mortar"]]
    fort = {"walls": [], "gates": [[g["at"][0], g["at"][1], g["wide"], g["side"][0], g["ring"], g["name"]] for g in gates], "towers": [], "keep": [64.5, 70.5, 9], "guns": guns}
    for w in m.walls:
        b, h = m.size_of(w)
        x, y = w["at"][0] - b / 2, w["at"][1] - h / 2
        if "_wall" in w["k"]:
            fort["walls"].append([int(x), int(y), int(x + b), int(y + h), w["ring"]])
        elif "_tower" in w["k"]:
            fort["towers"].append([*w["at"], b, w["ring"]])
    about = {"the stables": "stables on the inner wall", "the cooper's": "barrels, a workshop", "the bakery": "an oven, sacks", "the net house": "nets hung to dry", "the well house": "a roof over the well", "the store": "a small storehouse", "the smithy": "its fire lit",
             "the guard house": "bunks, shields on the wall", "the chapel": "a small chapel by the water", "the boat house": "boats drawn up on the shore"}
    grow = lambda q, n=1: [q[0] - n, q[1] - n, q[2] + n, q[3] + n]
    m.more = {
        "bare": True, "waves": [{"from": r["line"][0], "to": 0} for r in roads], "camps": [], "objectives": [[64, 80]], "enemy": {"halls": [], "spines": [], "spores": []},
        "walls": m.walls, "gates": gates, "roads": roads, "fort": fort,
        "lanes": [{"name": f"the {r['name']} road", "wide": 7, "line": r["line"]} for r in roads] + [
            {"name": "the yard between the rings", "wide": 8, "line": [[41, 95], [41, 56], [46, 50], [64, 49], [80, 49], [81, 54], [87, 60], [87, 95]]},
            {"name": "round the keep", "wide": 6, "line": [[56, 74], [57, 64], [64, 63], [72, 64], [72.5, 74], [72.5, 81], [68, 83], [60, 83], [56, 81], [56, 74]]}],
        "places": [{"name": n, "kind": k, "at": at, "r": r, "what": w} for n, k, at, r, w in (
            ("the court", "start", [64, 81], 6, "the paved court before the keep: here the last stand"), ("the market", "yard", [85, 48], 6, "stalls pushed together, a well"),
            ("the north yard", "yard", [64, 48], 7, "trampled ground behind the north gate, guns and braziers"), ("the west yard", "yard", [38, 74], 7, "the same behind the west gate"), ("the east yard", "yard", [90, 74], 7, "the same behind the east gate"),
            ("the landing", "yard", [67, 98], 6, "a landing on the mere behind the keep: barrels, nets"),
            ("before the north gate", "field", [64, 31], 8, "the killing ground: stakes, old arrows, wheel tracks"), ("before the west gate", "field", [22, 74], 6, "the same in the west"), ("before the east gate", "field", [106, 74], 6, "the same in the east"),
            ("the village", "village", [72, 14], 7, "one street of cottages, given up this evening, a cart still loaded"),
            ("the western cottages", "village", [18, 70], 4, "two cottages by the road"), ("the eastern cottages", "village", [110, 74], 4, "two cottages by the road"),
            ("the north mouth", "mouth", [72, 5], 5, "where the dead come from"), ("the west mouth", "mouth", [5, 53], 5, "where the dead come from"), ("the east mouth", "mouth", [123, 89], 5, "where the dead come from"))],
        "sights": [sight("the north gate", 64, 42, "the swarm breaks on the gate", True), sight("the west gate", 32, 74, "the western road and its gate", True), sight("the east gate", 96, 74, "the eastern road and its gate", True),
                   sight("the keep", 64, 76, "the keep and its court"), sight("the north yard", 64, 49, "guns behind the wall"), sight("the landing", 66, 97, "the shore behind the keep"), sight("the mill", 38, 24, "the mill before it burns"), sight("the village", 70, 16, "a village nobody defends")],
        "scenery": [scene(n, k, b, w) for n, k, b, w in [
            ("the mere", "water", [0, 103, 128, 128], "black water behind the fortress: nobody comes from there"),
            ("the village houses", "ruin", [47, 8, 93, 23], "six thatched cottages, 5x5 each, on both sides of the street"), ("the western cottages", "ruin", [9, 65, 17, 80], "two cottages"), ("the eastern cottages", "ruin", [112, 67, 120, 82], "two cottages"),
            ("the mill", "ruin", [29, 13, 40, 24], "a windmill with a stone foot, 9x9"), ("the orchard", "rock", [95, 7, 109, 21], "apple trees, one blocked cell each; one walks between them"),
            ("the mill's field", "field", [14, 12, 28, 22], "stubble, walkable"), ("the northern field", "field", [84, 24, 98, 34], "furrows, walkable"), ("the western field", "field", [9, 86, 23, 96], "furrows and stooks, walkable"), ("the eastern field", "field", [106, 54, 120, 64], "furrows, a scarecrow, walkable"),
            ("the western knoll", "rock", [14, 29, 26, 39], "a rocky knoll, standing stones"), ("the eastern knoll", "rock", [106, 39, 118, 49], "a rocky knoll"), ("the shrine hill", "rock", [103, 14, 117, 26], "rocks, a wayside shrine"),
            ("the south western rocks", "rock", [12, 99, 24, 109], "rocks by the water"), ("the south eastern rocks", "rock", [98, 99, 110, 109], "rocks by the water"),
            ("the northern forest", "rock", [0, 0, 128, 10], "old trees, close"), ("the western forest", "rock", [0, 10, 10, 103], "old trees, close"), ("the eastern forest", "rock", [118, 10, 128, 103], "old trees, close")]
            + [(n, "ruin", grow(q), about.get(n, "houses that lean on the inner wall")) for n, q in inside.items()]
            + [(n, "ruin", list(q), "small things in the corner of the yard") for n, q in yard.items()] + [(f"lamp {i + 1}", "ruin", [x, y, x + 1, y + 1], "a lamp or a brazier on its post, one cell") for i, (x, y) in enumerate(lamps)]]}
    m.more["islands"] = maps_large.boxes(m.c == VOID)
    return m


def measure(m):
    """No piece in rock or on another, gates on the roads, room to fight, and with all pieces up nobody gets in but by a gate."""
    up = np.zeros((N, N), int)
    for w in m.walls:
        b, h = m.size_of(w)
        x, y = w["at"][0] - b / 2, w["at"][1] - h / 2
        assert x == int(x) and y == int(y), w
        x, y = int(x), int(y)
        assert (up[y:y + h, x:x + b] == 0).all(), (w, "on another")
        assert w["at"][1] > 100 or (m.c[y:y + h, x:x + b] != VOID).all(), (w, "in rock")
        up[y:y + h, x:x + b] = 2 if "_gate" in w["k"] else 1
    free = (m.c != VOID) & (up != 1)
    lab = ndimage.label(free & (up == 0))[0]
    keep, yard, out = lab[80, 64], lab[48, 64], lab[31, 64]
    assert len({keep, yard, out}) == 3 and min(keep, yard, out) > 0, "a ring is not shut"
    assert lab[97, 67] == yard and all(lab[int(r["line"][0][1]), int(r["line"][0][0])] == out for r in m.more["roads"])
    assert len(np.bincount(ndimage.label(m.c != VOID)[0].ravel())[1:]) == 1, "places nobody gets to"
    for g in m.more["gates"]:
        if g["ring"] == 1:
            far = np.hypot(m.x - g["at"][0], m.y - g["at"][1])
            assert (m.c[(far < 12) & ((m.x < 30) | (m.x > 98) | (m.y < 40))] != VOID).all(), (g["name"], "blocked near by")
    room = ndimage.distance_transform_edt(np.pad(free, 1))[1:-1, 1:-1]
    for l in m.more["lanes"]:
        pts, line = l["line"], []
        for a, b in zip(pts, pts[1:]):
            k = int(math.dist(a, b) * 2)
            line += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k + 1)]
        assert all(free[int(y), int(x)] for x, y in line), (l["name"], "runs into something")
        line = [(x, y) for x, y in line if up[int(y), int(x)] == 0]
        print(f"  {l['name']}: {len(line) / 2:.0f} cells, narrowest {min(2 * room[int(y), int(x)] for x, y in line):.0f}")
    alley = free & (up == 0)
    wide = ndimage.binary_opening(np.pad(alley, 3), np.ones((6, 6)))[3:-3, 3:-3]
    tight = alley & ~wide & (lab != out)
    print(f"  {len(m.walls)} pieces; cells of ground {int((lab == keep).sum())} in the keep's ring, {int((lab == yard).sum())} between, {int((lab == out).sum())} outside; {int(tight.sum())} cells inside narrower than 6: {np.argwhere(tight)[:8, ::-1].tolist()}")


def draw(m, k=10):
    maps_large.TINTS.setdefault("field", (110, 120, 60))
    im = maps_large.picture({"rows": ["".join(map(str, r)) for r in m.c], "ore": [], "vents": [], "starts": m.starts, "expands": [], **m.more}, [], k)
    p, f = ImageDraw.Draw(im), ImageFont.load_default(15)
    for s in m.more["scenery"]:
        if s["kind"] == "field":
            p.rectangle([v * k for v in s["box"]], outline="#c8d060", width=3)
    for r in m.more["roads"]:
        p.line([(x * k, y * k) for x, y in r["line"]], fill="#ffdf52", width=5)
    for w in m.walls:
        b, h = m.size_of(w)
        x, y = w["at"]
        col = "#c98a45" if "_gate" in w["k"] else "#e8d9b0" if w["ring"] == 3 else "#8d8fa8" if "_tower" in w["k"] else "#b9b4ae"
        p.rectangle([(x - b / 2) * k + 1, (y - h / 2) * k + 1, (x + b / 2) * k - 1, (y + h / 2) * k - 1], fill=col, outline="#2b2930")
    for x, y, kind in m.more["fort"]["guns"]:
        p.ellipse([(x - 1) * k, (y - 1) * k, (x + 1) * k, (y + 1) * k], fill="#e06030" if kind == "gun" else "#a050d0")
    for q in m.more["places"]:
        p.text((q["at"][0] * k, q["at"][1] * k), q["name"], font=f, fill="#bff0ff", anchor="mm", stroke_width=3, stroke_fill="black")
    im.save(f"{HERE}/docs/images/maps/last_gate-plan.jpg", quality=82, optimize=True)


if __name__ == "__main__":
    m = last_gate()
    draw(m)
    measure(m)
    json.dump({"size": [N, N], "rows": ["".join(map(str, r)) for r in m.c], "ore": [], "vents": [], "starts": m.starts, "expands": [], **m.more}, open(f"{HERE}/data/maps/last_gate.json", "w"), separators=(",", ":"))
