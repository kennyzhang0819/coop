"""The piece of land the art test stands on, in the format of data/maps: python3 tools/hd_map/map.py
Rows of cells: 0 nobody walks, 1 low, 2 high, 3 ramp, 4 rail. `bridge` boxes are walked on but have no land under them."""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W, H = 56, 40


def inside(p, poly):
    x, y = p
    hit = False
    for i in range(len(poly)):
        (ax, ay), (bx, by) = poly[i], poly[i - 1]
        if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
            hit = not hit
    return hit


def main():
    c = [[0] * W for _ in range(H)]

    def fill(poly, kind):
        for y in range(H):
            for x in range(W):
                if inside((x + 0.5, y + 0.5), poly):
                    c[y][x] = kind

    fill([(1, 25), (4, 24), (40, 24), (34, 18), (34, 12), (38, 8), (52, 8), (55, 11), (55, 21), (52, 24), (45, 24), (41, 28), (41, 38), (7, 38), (1, 32)], 1)
    fill([(4, 7), (8, 3), (26, 3), (31, 8), (31, 17), (26, 22), (8, 22), (4, 18)], 0)
    fill([(4, 7), (8, 3), (26, 3), (31, 8), (31, 17), (26, 22), (8, 22), (4, 18)], 2)
    fill([(17, 22), (27, 22), (27, 28), (17, 28)], 0)
    fill([(19, 22), (25, 22), (25, 28), (19, 28)], 3)
    fill([(17, 28), (27, 28), (27, 29), (17, 29)], 1)
    for y in range(H):  # a rock in the open
        for x in range(W):
            if math.hypot((x + 0.5 - 44.5) / 3.6, (y + 0.5 - 16) / 2.6) < 1:
                c[y][x] = 0
    for y in (32, 33, 34):
        for x in range(W):
            c[y][x] = 4
    hall = [15.5, 12.5]
    ore = [[hall[0] - 6.5 - i % 2, hall[1] - 4 + i] for i in range(8)]
    vents = [[hall[0] - 2, hall[1] - 7], [hall[0] - 2, hall[1] + 7]]
    d = {"size": [W, H], "rows": ["".join(map(str, r)) for r in c], "ore": ore, "vents": vents, "starts": [hall], "expands": [],
         "tracks": [[[56, 33.5], [0, 33.5]]], "bridge": [[42, 32, 14, 3]],
         "paths": [[[15.5, 12.5], [22, 21]], [[22, 28], [3, 33.5]], [[22, 28], [40, 33.5]], [[22, 28], [51, 12]], [[51, 12], [37, 13]]]}
    os.makedirs(os.path.join(ROOT, "data", "art_maps"), exist_ok=True)
    json.dump(d, open(os.path.join(ROOT, "data", "art_maps", "foundry.json"), "w"), separators=(",", ":"))
    print("\n".join(d["rows"]))


main()
