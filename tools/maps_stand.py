#!/usr/bin/env python3
"""The land of the Last Stand (docs/stand.md): writes data/maps/last_gate.json and docs/images/maps/last_gate-plan.jpg: python3 tools/maps_stand.py
Walls, towers and gates are no rock in the cells but pieces that break: `walls`, put up by sim/walls.gd. All is square: 2 cells a wall, 3 a gate's tower and
each of a gate's two leaves, 4 a corner tower of the outer ring."""
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
import maps_large
from maps import HERE, LOW, VOID, Map, scene, sight

N = maps_large.N = 128
K = (64, 74)   # the keep's middle
BIG = {"stand_wall": 2, "stand_tower": 3, "stand_gate": 3, "stand_corner": 4, "stand_keep": 6}


class Stand(Map):
    def __init__(self):
        super().__init__(N, N, 77)
        self.walls = []

    def piece(self, kind, x0, y0, ring, side, run=0):
        """A piece whose upper left cell is x0, y0, and its twin over the middle line."""
        b = BIG[kind]
        two = [(x0, side)] + ([(N - x0 - b, {"west": "east"}.get(side, side))] if 2 * x0 + b != N else [])
        for i, (x, s) in enumerate(two):
            self.walls.append({"k": kind, "at": [x + b / 2, y0 + b / 2], "ring": ring, "side": s, "run": run * 2 + i})


def last_gate():
    m = Stand()
    m.poly([(8, 8), (40, 6), (90, 7), (120, 9), (122, 60), (121, 106), (64, 108), (7, 106), (6, 60)], LOW, 0.9)
    m.path([(72, -4), (70, 12)], 8, LOW, 0.5); m.path([(-4, 70), (12, 70)], 8, LOW, 0.5); m.path([(132, 79), (114, 78)], 8, LOW, 0.5)
    m.poly([(-3, 105), (18, 106), (32, 103), (48, 103), (64, 104), (80, 103), (96, 103), (110, 106), (131, 105), (131, 131), (-3, 131)], VOID, 0.3)   # the mere
    # villages, groves and the mill: all of it can be walked round
    for q in ((18, 56, 5, 4), (16, 87, 5, 4), (24, 97, 4, 3), (112, 58, 5, 4), (111, 91, 5, 4), (104, 99, 4, 3), (40, 22, 5, 4), (22, 26, 6, 5), (92, 24, 5, 4), (108, 30, 6, 5), (50, 12, 4, 3), (20, 40, 4, 3), (106, 44, 4, 3)):
        m.blob(*q, VOID)
    m.c[32:110, 27:101][m.c[32:110, 27:101] == VOID] = LOW                      # nothing nearer than that to the walls
    m.poly([(20, 106), (30, 103.5), (64, 103.5), (98, 103.5), (108, 106), (108, 120), (20, 120)], VOID, 0.0)
    for x0, y0, x1, y1 in ((51, 53, 56, 58), (72, 53, 77, 58), (43, 62, 48, 67), (80, 62, 85, 67), (43, 82, 48, 87), (80, 82, 85, 87),      # houses that lean on the inner ring
                           (50, 84, 55, 89), (73, 84, 78, 89), (50, 60, 54, 64), (74, 60, 78, 64)):                                       # and a chapel, a smithy, a well house and a store in it
        m.c[y0:y1, x0:x1] = VOID
    m.c[:3, :] = VOID; m.c[:, :3] = VOID; m.c[:, -3:] = VOID
    # the outer ring
    m.piece("stand_gate", 61, 41, 1, "north"); m.piece("stand_tower", 58, 40, 1, "north"); m.piece("stand_corner", 30, 40, 1, "west")
    for i in range(12):
        m.piece("stand_wall", 56 - 2 * i, 41, 1, "north", i); m.piece("stand_wall", 31, 66 - 2 * i, 1, "west", i)
    m.piece("stand_tower", 30, 68, 1, "west"); m.piece("stand_gate", 31, 71, 1, "west"); m.piece("stand_gate", 31, 74, 1, "west", 1); m.piece("stand_tower", 30, 77, 1, "west", 1)
    for i in range(10):
        m.piece("stand_wall", 31, 80 + 2 * i, 1, "west", 12 + i)
    m.piece("stand_corner", 30, 100, 1, "west", 1)
    # the inner one
    m.piece("stand_gate", 61, 58, 2, "north"); m.piece("stand_tower", 58, 57, 2, "north"); m.piece("stand_tower", 47, 57, 2, "west")
    for i in range(4):
        m.piece("stand_wall", 56 - 2 * i, 58, 2, "north", i); m.piece("stand_wall", 48, 66 - 2 * i, 2, "west", i); m.piece("stand_wall", 48, 80 + 2 * i, 2, "west", 4 + i)
    m.piece("stand_tower", 47, 68, 2, "west", 1); m.piece("stand_gate", 48, 71, 2, "west"); m.piece("stand_gate", 48, 74, 2, "west", 1); m.piece("stand_tower", 47, 77, 2, "west", 2)
    m.piece("stand_tower", 47, 88, 2, "south", 3)
    for i in range(7):
        m.piece("stand_wall", 62 - 2 * i, 89, 2, "south", i)
    m.piece("stand_keep", 61, 71, 3, "keep")
    m.starts = [list(K)]
    gates = [{"name": n, "at": at, "ring": r, "side": s, "wide": 6} for n, at, r, s in (
        ("the north gate", [64, 42.5], 1, "north"), ("the west gate", [32.5, 74], 1, "west"), ("the east gate", [95.5, 74], 1, "east"),
        ("the inner north gate", [64, 59.5], 2, "north"), ("the inner west gate", [49.5, 74], 2, "west"), ("the inner east gate", [78.5, 74], 2, "east"))]
    roads = [{"name": "north", "line": [[72, 5], [70, 14], [62, 24], [64, 34], [64, 42.5], [64, 59.5], [64, 70]]},
             {"name": "west", "line": [[5, 70], [13, 70], [22, 75], [32.5, 74], [49.5, 74], [60, 74]]},
             {"name": "east", "line": [[123, 79], [114, 78], [105, 73], [95.5, 74], [78.5, 74], [68, 74]]}]
    m.more = {
        "bare": True, "waves": [{"from": r["line"][0], "to": 0} for r in roads], "camps": [], "objectives": [list(K)], "enemy": {"halls": [], "spines": [], "spores": []},
        "walls": m.walls, "gates": gates, "roads": roads,
        "lanes": [{"name": f"the {r['name']} road", "wide": 7, "line": r["line"]} for r in roads] + [
            {"name": "the yard between the rings", "wide": 8, "line": [[40, 96], [40, 74], [40, 50], [64, 50], [88, 50], [88, 74], [88, 96]]},
            {"name": "round the keep", "wide": 6, "line": [[57, 74], [58, 67], [64, 66], [70, 67], [71, 74], [70, 80], [64, 81], [58, 80], [57, 74]]}],
        "places": [{"name": n, "kind": k, "at": at, "r": r, "what": w} for n, k, at, r, w in (
            ("the keep", "start", [64, 74], 10, "the paved court round the keep"),
            ("the north yard", "yard", [64, 50], 7, "trampled ground behind the north gate, guns and braziers stand here"),
            ("the west yard", "yard", [40, 74], 7, "the same behind the west gate"), ("the east yard", "yard", [88, 74], 7, "the same behind the east gate"),
            ("the landing", "yard", [64, 97], 8, "a landing on the mere behind the keep, boats, barrels, nets"),
            ("before the north gate", "field", [64, 32], 9, "the killing ground: stakes, old arrows, wheel tracks"), ("before the west gate", "field", [22, 74], 8, "the same in the west"), ("before the east gate", "field", [106, 74], 8, "the same in the east"),
            ("the western village", "village", [18, 64], 7, "cottages given up this evening, a cart still loaded"), ("the eastern village", "village", [110, 66], 7, "cottages, a well, washing on a line"),
            ("the western fields", "crops", [21, 84], 6, "furrows and stooks beside the road"), ("the eastern fields", "crops", [108, 84], 7, "furrows, a scarecrow"), ("the mill's field", "crops", [46, 28], 6, "stubble round the mill"),
            ("the north mouth", "mouth", [72, 7], 6, "where the dead come from"), ("the west mouth", "mouth", [7, 70], 6, "where the dead come from"), ("the east mouth", "mouth", [121, 79], 6, "where the dead come from"))],
        "sights": [sight("the north gate", 64, 44, "the swarm breaks on the gate", True), sight("the west gate", 34, 74, "the western road and its gate", True), sight("the east gate", 94, 74, "the eastern road and its gate", True),
                   sight("the keep", 64, 74, "the keep in its court"), sight("the north yard", 64, 51, "guns behind the wall"), sight("the landing", 64, 96, "boats on the mere"), sight("the mill", 42, 24, "the mill before it burns"), sight("the western village", 17, 62, "a village nobody defends")],
        "scenery": [scene(n, k, b, w) for n, k, b, w in (
            ("the mere", "water", [0, 100, 128, 128], "black water behind the fortress: nobody comes from there"),
            ("the western cottages", "ruin", [10, 49, 27, 63], "thatched cottages close together"), ("the western barn", "ruin", [9, 81, 23, 93], "a barn and its yard"), ("the western orchard", "rock", [18, 93, 30, 102], "apple trees"),
            ("the eastern cottages", "ruin", [104, 51, 120, 65], "thatched cottages round a well"), ("the eastern barn", "ruin", [104, 85, 118, 96], "a barn, hay"), ("the eastern orchard", "rock", [98, 96, 111, 104], "apple trees"),
            ("the mill", "ruin", [33, 15, 47, 29], "a windmill with a stone foot"), ("the western grove", "rock", [14, 18, 30, 33], "old oaks"), ("the northern farm", "ruin", [85, 17, 99, 31], "a farmhouse, its roof fallen in"), ("the eastern grove", "rock", [100, 22, 116, 37], "old oaks"),
            ("the shrine", "ruin", [44, 7, 56, 17], "a wayside shrine"), ("the western stones", "rock", [14, 35, 26, 45], "standing stones"), ("the eastern stones", "rock", [100, 39, 112, 49], "standing stones"),
            ("houses by the north gate, west", "ruin", [51, 53, 56, 58], "houses that lean on the inner wall"), ("houses by the north gate, east", "ruin", [72, 53, 77, 58], "houses that lean on the inner wall"),
            ("the stables", "ruin", [43, 62, 48, 67], "stables on the inner wall"), ("the cooper's", "ruin", [80, 62, 85, 67], "barrels, a workshop"), ("the bakery", "ruin", [43, 82, 48, 87], "an oven, sacks"), ("the net house", "ruin", [80, 82, 85, 87], "nets hung to dry"),
            ("the chapel", "ruin", [50, 84, 55, 89], "a small chapel in the inner ring"), ("the smithy", "ruin", [73, 84, 78, 89], "a smithy, its fire lit"), ("the well house", "ruin", [50, 60, 54, 64], "a roof over the well"), ("the store", "ruin", [74, 60, 78, 64], "a storehouse"))]}
    return m


def measure(m):
    """No piece in rock or on another, gates on the roads, room to fight, and with all pieces up nobody gets in but by a gate."""
    up = np.zeros((N, N), int)
    for w in m.walls:
        b = BIG[w["k"]]
        x, y = int(w["at"][0] - b / 2), int(w["at"][1] - b / 2)
        part = up[y:y + b, x:x + b]
        assert (part == 0).all(), (w, "on another")
        assert w["k"] == "stand_corner" or (m.c[y:y + b, x:x + b] != VOID).all(), (w, "in rock")
        part[:] = 2 if w["k"] == "stand_gate" else 1
    free = (m.c != VOID) & (up != 1)
    lab = ndimage.label(free & (up == 0))[0]
    keep, yard, out = lab[66, 64], lab[50, 64], lab[32, 64]
    assert len({keep, yard, out}) == 3 and min(keep, yard, out) > 0, "a ring is not shut"
    assert lab[97, 64] == yard and all(lab[int(r["line"][0][1]), int(r["line"][0][0])] == out for r in m.more["roads"])
    small = ndimage.label(m.c != VOID)
    sizes = np.bincount(small[0].ravel())[1:]
    assert len(sizes) == 1, ("places nobody gets to", sizes)
    room = ndimage.distance_transform_edt(np.pad(free, 1))[1:-1, 1:-1]
    for name, pts in [(l["name"], l["line"]) for l in m.more["lanes"]]:
        line = []
        for a, b in zip(pts, pts[1:]):
            k = int(math.dist(a, b) * 2)
            line += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k + 1)]
        line = [(x, y) for x, y in line if up[int(y), int(x)] == 0]
        print(f"  {name}: {len(line) / 2:.0f} cells, narrowest {min(2 * room[int(y), int(x)] for x, y in line):.0f}")
    alley = free & (up == 0)
    wide = ndimage.binary_opening(np.pad(alley, 3), np.ones((6, 6)))[3:-3, 3:-3]
    tight = alley & ~wide
    print(f"  {len(m.walls)} pieces; cells of ground {int((lab == keep).sum())} in the keep's ring, {int((lab == yard).sum())} between, {int((lab == out).sum())} outside; {int((tight & (lab != out)).sum())} cells inside narrower than 6")
    return tight


def draw(m, k=10):
    d = {"rows": ["".join(map(str, r)) for r in m.c], "ore": [], "vents": [], "starts": m.starts, "expands": [], **m.more}
    im = maps_large.picture(d, [], k)
    p, f = ImageDraw.Draw(im), ImageFont.load_default(15)
    for r in m.more["roads"]:
        p.line([(x * k, y * k) for x, y in r["line"]], fill="#ffdf52", width=5)
    col = {"stand_wall": "#b9b4ae", "stand_tower": "#8d8fa8", "stand_corner": "#8d8fa8", "stand_gate": "#c98a45", "stand_keep": "#e8d9b0"}
    for w in m.walls:
        b = BIG[w["k"]] / 2 - 0.08
        x, y = w["at"]
        p.rectangle([(x - b) * k, (y - b) * k, (x + b) * k, (y + b) * k], fill=col[w["k"]], outline="#2b2930")
    for q in m.more["places"]:
        p.text((q["at"][0] * k, q["at"][1] * k), q["name"], font=f, fill="#bff0ff", anchor="mm", stroke_width=3, stroke_fill="black")
    im.save(f"{HERE}/docs/images/maps/last_gate-plan.jpg", quality=82, optimize=True)


if __name__ == "__main__":
    m = last_gate()
    draw(m)
    measure(m)
    json.dump({"size": [N, N], "rows": ["".join(map(str, r)) for r in m.c], "ore": [], "vents": [], "starts": m.starts, "expands": [], **m.more}, open(f"{HERE}/data/maps/last_gate.json", "w"), separators=(",", ":"))
