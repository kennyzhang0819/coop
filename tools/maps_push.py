#!/usr/bin/env python3
"""The maps to push into, from the plans of tools/plans.py: writes data/maps/<name>_push.json, its camps and docs/images/maps/<name>_push-plan.jpg, and
measures them: python3 tools/maps_push.py [foundry|moor|mesa]. They stand beside the painted maps of maps_large.py until the owner has tried them."""
import json, math, sys
import numpy as np
from scipy import ndimage
from PIL import ImageDraw, ImageFont
from maps import HERE, HIGH, LOW, RAIL, RAMP, VOID, scene, sight
from maps_large import N, Wide, picture, roomy, thin
from plans import PLANS

R = {"small": 9, "strong": 14, "heart": 20}
WORDS = {"small": "an outpost of the Blight: a hedge of bone, a few guns, a dozen bodies", "strong": "a fortress of the Blight: guns in rows, mortars behind, a grub hole at the back", "heart": "the great hall of the Blight, and everything that guards it"}


def beside(p, a, b):
    """How far p is from the line between a and b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(1e-9, dx * dx + dy * dy)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


class Push(Wide):
    def __init__(self, seed, plan):
        super().__init__(seed)
        self.plan = PLANS[plan]
        self.holds, self.gates, self.ways = [], [], []

    def box(self, x0, y0, x1, y1, what, rough=0.22):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], what, rough)

    def hold(self, name, x, y, size, tier, *ways):
        """A stronghold: open ground on one level, looking toward the start unless told otherwise."""
        r = R[size]
        s = self.starts[0]
        face = math.degrees(math.atan2(s[1] - y, s[0] - x))
        self.holds.append({"name": name, "size": size, "at": [x, y], "r": r, "face": round(face), "tier": tier})

    def finish(self, name, filler, lanes, places):
        levels = []
        for h in self.holds:
            x, y = h["at"]
            inside = np.hypot(self.x - x, self.y - y) < h["r"]
            c = self.c[inside]
            lvl = [(c == HIGH).sum(), np.isin(c, (LOW, RAIL)).sum(), (c == VOID).sum(), (c == RAMP).sum()]
            if lvl[2] > 0.10 * c.size or lvl[3] > 0.02 * c.size or min(lvl[0], lvl[1]) > 0:
                print(f"    {h['name']}: high {lvl[0]}, low {lvl[1]}, rock {lvl[2]}, ramp {lvl[3]} of {c.size}")
        for kind, x, y in self.guards:
            if self.c[int(y), int(x)] not in (LOW, HIGH):
                print(f"    the {kind} at {x:.0f}, {y:.0f} stands in rock")
        if "draft" in sys.argv:
            self.more.update({"roads": [{"name": n, "line": q} for n, q in self.ways], "gates": [{"name": n, "at": [x, y], "wide": w} for n, x, y, w in self.gates]})
            return self.draw("draft")
        told = [(h["name"], "stronghold", h["at"][0], h["at"][1], h["r"], WORDS[h["size"]]) for h in self.holds]
        told += [(n, "gate", x, y, 7, "a way into the base that can be held") for n, x, y, _ in self.gates]
        self.tell(filler, lanes, told + places)
        free = self.c != VOID
        free[0, :] = free[-1, :] = free[:, 0] = free[:, -1] = False
        room = ndimage.distance_transform_edt(free)
        out = []
        for n, pts in self.ways:
            pts = [min(((x, y) for y in range(int(q[1]) - 9, int(q[1]) + 10) for x in range(int(q[0]) - 9, int(q[0]) + 10) if 0 <= x < N and 0 <= y < N and room[y, x] >= 3.5), key=lambda c: math.hypot(c[0] - q[0], c[1] - q[1])) for q in pts]
            line = []
            for a, b in zip(pts, pts[1:]):
                part = roomy(a, b, room)
                assert part, (n, a, b)
                line += part
            out.append({"name": n, "line": [[x + 0.5, y + 0.5] for x, y in thin(line)]})
            print(f"  road {n}: {sum(math.dist(a, b) for a, b in zip(line, line[1:])):.0f} cells, narrowest {min(2 * room[y, x] for x, y in line):.0f}")
        for h in self.holds: # whose waves it feeds: the nearest road within 25 cells of its rim; the heart feeds all
            far = [(min(beside(h["at"], a, b) for a, b in zip(q["line"], q["line"][1:])) - h["r"], q["name"]) for q in out]
            h["road"] = min(far)[1] if h["size"] != "heart" and min(far)[0] <= 25 else ""
            print(f"  {h['name']}: {h['road'] or 'on no road'}")
        gates = []
        for n, x, y, _ in self.gates:
            r = int(1 + room[max(0, y - 4):y + 5, max(0, x - 4):x + 5].max())
            gates.append({"name": n, "at": [x, y], "wide": int(2 * room[y - 2:y + 3, x - 2:x + 3].max())})
            print(f"  gate {n}: {gates[-1]['wide']} wide")
        self.more.update({"strongholds": self.holds, "gates": gates, "roads": out})
        self.save_wide(name)
        self.reached(room)

    def draw(self, name, k=6):
        m = {"rows": ["".join(map(str, r)) for r in self.c], "ore": self.ore, "vents": self.vents, "starts": self.starts, "expands": self.expands, **self.more}
        im = picture(m, self.guards, k, self.roads)
        d, f = ImageDraw.Draw(im), ImageFont.load_default(17)
        for r in self.more["roads"]:
            d.line([(x * k, y * k) for x, y in r["line"]], fill="#ffdf52", width=7)
        for h in self.holds:
            x, y, r, col = h["at"][0] * k, h["at"][1] * k, h["r"] * k, {"small": "#ff9a5a", "strong": "#ff4d3d", "heart": "#c02bff"}[h["size"]]
            d.ellipse((x - r, y - r, x + r, y + r), outline=col, width=6)
            a = math.radians(h["face"])
            d.line((x + r * math.cos(a), y + r * math.sin(a), x + r * 1.25 * math.cos(a), y + r * 1.25 * math.sin(a)), fill=col, width=6)
            d.text((x, y - r * 0.55), f"{h['name']} {h['tier']}", font=f, fill=col, anchor="mm", stroke_width=3, stroke_fill="black")
        for g in self.more["gates"]:
            x, y, r = g["at"][0] * k, g["at"][1] * k, (g["wide"] / 2 + 1) * k
            d.ellipse((x - r, y - r, x + r, y + r), outline="#57e0ff", width=5)
        im.save(f"{HERE}/docs/images/maps/{name}-plan.jpg", quality=80, optimize=True)

    def reached(self, room):
        """Large bodies get into every stronghold, and who comes from the start passes a gate."""
        ok = room >= 2
        lab = ndimage.label(ok)[0]
        s = self.starts[0]
        home = lab[int(s[1]), int(s[0]) + 6] or lab[int(s[1]) + 6, int(s[0])] or lab[int(s[1]) - 6, int(s[0])]
        for h in self.holds:
            x, y = h["at"]
            assert (lab[int(y) - 3:int(y) + 4, int(x) - 3:int(x) + 4] == home).any(), (h["name"], "large units do not get in")
        shut = self.c != VOID
        for n, x, y, w in self.gates:
            shut &= np.hypot(self.x - x, self.y - y) > w / 2 + 4
        lab = ndimage.label(shut)[0]
        out = [h["name"] for h in self.holds if lab[int(h["at"][1]), int(h["at"][0])] == lab[int(s[1]), int(s[0])]]
        print("  with the gates shut nobody gets to the base" if not out else f"    WAYS ROUND THE GATES from {out}")


def foundry():
    """Three yards one behind the other, each with a line of rails: the start on the works' plateau in the lower right corner, a chasm with three bridges, a wall with two gaps."""
    m = Push(101, "foundry")
    q = 0.22
    m.box(6, 148, 234, 182, LOW); m.box(20, 176, 160, 234, LOW)                       # the lower yard, and the yard below the base
    m.box(6, 84, 234, 124, LOW)                                                        # the middle yard
    m.box(6, 8, 234, 64, LOW)                                                          # the upper yard
    for x0, x1 in ((31, 47), (111, 128), (191, 207)):                                  # bridges over the chasm
        m.box(x0, 118, x1, 154, LOW, 0.15)
    for x0, x1 in ((87, 103), (141, 157)):                                             # gaps in the wall
        m.box(x0, 58, x1, 90, LOW, 0.15)
    m.box(158, 180, 236, 236, VOID); m.box(168, 184, 236, 236, HIGH)                   # the base
    m.box(192, 66, 236, 100, HIGH)                                                     # the furnace height
    m.box(4, 4, 62, 45, HIGH)                                                          # the heart
    m.box(74, 200, 114, 236, HIGH)                                                     # the slag bank
    for b in ((20, 208, 34, 236), (128, 190, 142, 198), (56, 84, 68, 92), (112, 6, 132, 18), (164, 115, 178, 124), (6, 196, 22, 236), (66, 6, 76, 12), (210, 6, 236, 14), (14, 84, 26, 92), (132, 166, 142, 173), (64, 184, 74, 192)):
        m.box(*b, VOID)
    m.border(4)
    m.part()
    for r in ((202, 167, 202, 187, 7), (152, 211, 172, 211, 7), (94, 184, 94, 203, 6.5), (173, 94, 194, 94, 6), (213, 57, 213, 74, 6.5), (82, 25, 59, 25, 7)):
        m.ramp(*r)
    m.base(210, 208, "e", True)
    m.base(134, 216, "s"); m.base(216, 84, "e")
    tracks = [[[239, y + 0.5], [1, y + 0.5]] for y in (160, 106, 52)]
    for t in tracks:
        m.path([(-4, t[0][1]), (244, t[0][1])], 3, LOW, 0.1)
    m.part()
    for t in tracks:
        m.rail([(0, t[0][1]), (240, t[0][1])])
    for g in (("bull", 180, 196), ("bull", 184, 226), ("bull", 148, 190), ("hexer", 224, 172), ("bull", 126, 150 + 24), ("hexer", 54, 212), ("brothers", 20, 176), ("hexer", 20, 115), ("brothers", 224, 30)):
        m.camp(*g)
    for h in m.plan["holds"]:
        n, x, y, size, tier = h
        x, y = {"the heart of the Blight": (30, 24), "the furnace height": (215, 85), "the long ramp": (149, 46), "the cold ramp": (95, 46), "the slag bank": (94, 219), "the middle bridge": (120, 109), "the eastern bridge": (199, 114), "the western bridge": (39, 112),
                "the coke ovens": (160, 97), "the wreck": (82, 96), "the north works": (122, 32), "the western yard": (46, 168)}.get(n, (x, y))
        m.hold(n, x, y, size, tier)
    m.gates = [("the north ramp", 202, 177, 14), ("the west ramp", 162, 211, 14)]
    m.ways = [("along line 1", [(10, 156), (150, 154), (202, 164), (202, 190)]), ("over the eastern bridge", [(230, 114), (199, 116), (199, 150), (202, 166), (202, 190)]), ("from the south west", [(28, 200), (70, 180), (120, 184), (146, 206), (178, 211)])]
    m.more = {"tracks": tracks, "waves": [{"from": w[1][0], "to": 0} for w in m.ways], "camps": [[120, 136, 1.0], [39, 136, .8], [199, 136, 1.0], [149, 74, 1.2], [95, 74, 1.2]],
              "objectives": [[120, 109], [199, 112], [149, 46], [95, 46]], "enemy": {"halls": [[30, 24]], "spines": [], "spores": []},
              "sights": [
                  sight("the eastern bridge", 199, 134, "two armies meet on a bridge over the chasm", True),
                  sight("the middle bridge", 120, 112, "a fortress at the head of a bridge", True),
                  sight("the cold ramp", 95, 60, "through the gap in the wall", True),
                  sight("the first base", 206, 206, "a base at work in the corner"),
                  sight("the north ramp", 202, 172, "the way out"),
                  sight("the lower yard", 104, 166, "a long yard with a line of rails"),
                  sight("the slag bank", 94, 214, "a bank of old slag"),
                  sight("the furnace height", 212, 84, "a second base worth a fight"),
                  sight("the upper yard", 122, 40, "the last yard before the heart"),
                  sight("the heart of the Blight", 32, 26, "its great hall")],
              "scenery": [
                  scene("great chasm", "chasm", [0, 122, 240, 150], "falls away right across the map; pipes and girders reach over"),
                  scene("the works' wall", "ruin", [0, 62, 240, 86], "a long wall of halls and chimneys with two gaps"),
                  scene("the base's walls", "ruin", [156, 178, 200, 200], "a retaining wall round the plateau"),
                  scene("the signal tower", "ruin", [162, 113, 180, 126], "its lamps still change"),
                  scene("the coal bunkers", "ruin", [126, 188, 144, 200], "half full, half burnt"),
                  scene("the drawing office", "ruin", [110, 4, 134, 20], "windows broken, plans on the floor"),
                  scene("the boiler house", "ruin", [18, 206, 36, 240], "a boiler that burst"),
                  scene("the derailed engine", "ruin", [54, 82, 70, 94], "on its side since the first night"),
                  scene("north works", "ruin", [0, 0, 240, 8], "sheds and pipes along the whole edge"),
                  scene("the crane", "ruin", [130, 164, 144, 175], "a gantry crane, stacked containers"),
                  scene("the eastern sheds", "ruin", [208, 4, 240, 16], "roofs fallen in"),
                  scene("the western sheds", "ruin", [2, 194, 24, 240], "roofs fallen in"),
                  scene("the pump house", "ruin", [12, 82, 28, 94], "pipes go down into the chasm"),
                  scene("the stack", "ruin", [62, 182, 76, 194], "one great chimney")]}
    m.nooks("plateau", "ruin", (174, 229, 7, 6), (230, 190, 7, 6), (184, 189, 7, 5))
    m.finish("foundry_push", "pile", [
        ("the lower yard", [(12, 168), (60, 156), (104, 156), (150, 156), (202, 164)]),
        ("the yard below", [(150, 208), (120, 184), (94, 180), (60, 178), (46, 170)]),
        ("the eastern bridge", [(202, 166), (199, 150), (199, 118)]), ("the middle bridge", [(120, 156), (120, 136), (120, 112)]), ("the western bridge", [(39, 156), (39, 136), (39, 112)]),
        ("the middle yard", [(12, 102), (39, 108), (82, 104), (120, 104), (160, 104), (199, 108), (228, 112)]),
        ("the long ramp", [(149, 98), (149, 74), (149, 52)]), ("the cold ramp", [(95, 98), (95, 74), (95, 52)]),
        ("the upper yard", [(228, 42), (186, 36), (149, 42), (122, 38), (95, 42), (76, 26)])],
        [("the eastern chasm bridge", "bridge", 199, 136, 8, "a bridge of girders with a pipe along it"), ("the middle chasm bridge", "bridge", 120, 136, 8, "iron plates over the chasm, wide enough for two wagons"),
         ("the western chasm bridge", "bridge", 39, 136, 8, "brick arches, the railing gone on one side"),
         ("the first crossing", "crossroads", 202, 161, 6, "planks between the rails before the base's ramp"), ("the middle crossing", "crossroads", 120, 161, 6, "the widest crossing, black with oil")])
    print()



def moor():
    """The base in the middle on a rise, water all round it, four ways over: then the land of the Blight on every side."""
    m = Push(219, "moor")
    m.poly([(8, 10), (60, 7), (150, 9), (226, 8), (233, 70), (232, 160), (231, 232), (150, 231), (70, 232), (9, 229), (7, 150), (9, 70)], LOW, 0.9)
    m.path([(118, -4), (112, 30), (116, 62)], 7, VOID, 0.6)
    m.path([(126, 176), (132, 210), (126, 244)], 7, VOID, 0.6)
    m.blob(120, 120, 62, 64, VOID); m.blob(120, 120, 48, 50, LOW); m.path([(176, 92), (180, 112)], 6.5, VOID, 0.4)   # the water, and the isle in it
    m.poly([(88, 96), (106, 84), (132, 86), (146, 100), (147, 122), (134, 138), (106, 141), (87, 130)], HIGH, 0.7)   # the rise
    m.path([(78, 116), (48, 116)], 7.5, LOW, 0.3); m.path([(150, 90), (176, 68)], 7.5, LOW, 0.3)
    m.path([(162, 126), (192, 126)], 7.5, LOW, 0.3); m.path([(90, 158), (70, 182)], 7.5, LOW, 0.3)
    m.path([(164, 92), (165, 124)], 7, LOW, 0.3)                                         # room at the foot of the eastern ramp
    m.path([(100, 34), (136, 32)], 7.5, LOW, 0.3); m.path([(114, 212), (146, 214)], 7.5, LOW, 0.3)       # a bridge in the north, one in the south
    m.poly([(174, 20), (200, 12), (228, 16), (231, 50), (222, 62), (186, 62), (172, 44)], HIGH, 0.7)      # the barrow
    m.poly([(28, 190), (54, 184), (78, 190), (80, 212), (62, 226), (32, 224), (24, 208)], HIGH, 0.7)      # gallows hill
    m.poly([(184, 182), (208, 176), (232, 182), (233, 231), (192, 231), (180, 212)], HIGH, 0.7)           # the heart
    for q in ((222, 104, 8, 11), (84, 46, 8, 5), (160, 196, 6, 7), (14, 132, 7, 9), (160, 16, 9, 6), (70, 86, 7, 5), (182, 104, 7, 5), (40, 138, 6, 5), (90, 196, 6, 5), (20, 30, 8, 7), (236, 78, 6, 8)):
        m.blob(*q, VOID)
    m.border(4)
    m.part()
    for r in ((70, 116, 90, 116, 6.5), (162, 112, 143, 112, 6.5), (116, 157, 116, 137, 6.5), (196, 80, 196, 60, 6.5), (160, 52, 178, 46, 6), (96, 206, 76, 206, 6), (46, 172, 46, 191, 6), (168, 212, 187, 212, 6.5), (206, 162, 206, 181, 6.5)):
        m.ramp(*r)
    m.base(114, 108, "n", True)
    m.base(142, 142, "e"); m.base(50, 50, "w")
    m.part()
    for g in (("bull", 126, 126), ("bull", 98, 124), ("bull", 96, 150), ("bull", 136, 78), ("hexer", 46, 128), ("hexer", 164, 102), ("hexer", 152, 176), ("brothers", 18, 184), ("brothers", 224, 84), ("hexer", 76, 60)):
        m.camp(*g)
    at = {"the mill": (34, 104), "the abbey": (196, 90), "the cairn": (60, 158), "the heath": (212, 130), "the standing stones": (20, 72), "the orchard": (50, 50), "the ferry": (92, 20), "the barrow": (203, 36),
          "the chapel": (142, 36), "the bog": (22, 158), "gallows hill": (54, 207), "the lower bridge": (108, 214), "the black pool": (222, 158), "the gate of the ring": (184, 164), "the dead forest": (150, 216), "the heart of the Blight": (210, 206)}
    for n, _, _, size, tier in m.plan["holds"]:
        m.hold(n, *at[n], size, tier)
    m.gates = [("the west bridge", 60, 116, 15), ("the north east bridge", 163, 79, 15), ("the east bridge", 177, 126, 15), ("the south west ford", 80, 170, 15)]
    m.ways = [("west", [(12, 116), (56, 116), (80, 116), (96, 116)]), ("north east", [(204, 72), (176, 68), (152, 92), (154, 112), (138, 112)]), ("east", [(226, 126), (190, 126), (167, 122), (164, 112), (138, 112)]), ("south west", [(54, 178), (72, 178), (90, 160), (116, 150), (116, 132)])]
    m.more = {"waves": [{"from": w[1][0], "to": 0} for w in m.ways], "camps": [[176, 126, 1.0], [62, 116, 1.0], [162, 80, 1.0], [150, 176, 1.2], [180, 38, 1.2]],
              "objectives": [[203, 36], [54, 207], [212, 130], [178, 162]], "enemy": {"halls": [[210, 206]], "spines": [], "spores": []},
              "sights": [
                  sight("the west bridge", 60, 116, "the swarm on the western bridge", True),
                  sight("the east bridge", 178, 126, "two armies meet over the water", True),
                  sight("the south west ford", 80, 170, "a fight in shallow water", True),
                  sight("the first base", 114, 112, "a base on a rise, water round it"),
                  sight("the north east bridge", 163, 79, "the short way to the abbey"),
                  sight("the barrow", 203, 38, "the king's grave under its stones"),
                  sight("the orchard", 50, 52, "a second base worth a fight"),
                  sight("gallows hill", 54, 206, "a bare hill in the south west"),
                  sight("the gate of the ring", 180, 162, "where the Blight's land begins"),
                  sight("the heart of the Blight", 210, 204, "its great hall")], "scenery": [
                  scene("the mere", "water", [56, 54, 184, 186], "black water all round the isle"),
                  scene("the upper river", "water", [102, 0, 128, 60], "comes down from the north"),
                  scene("the lower river", "water", [114, 184, 142, 240], "goes on to the south"),
                  scene("the fallen abbey", "ruin", [172, 97, 192, 111], "arches, a broken tower"),
                  scene("the mill", "ruin", [60, 79, 80, 93], "burnt out, its wheel still stands"),
                  scene("the sleeping giant", "rock", [74, 39, 94, 53], "a hill like somebody asleep"),
                  scene("the king's stones", "ruin", [148, 8, 172, 24], "tall stones on the way to the barrow"),
                  scene("the leaning tower", "ruin", [212, 91, 234, 117], "a watchtower that gives way to the east"),
                  scene("the dead forest", "rock", [152, 187, 168, 205], "bare old trees, roots"),
                  scene("the peat", "water", [5, 121, 23, 143], "peat, dead wood"),
                  scene("the ferryman's house", "ruin", [32, 131, 48, 145], "half in the mud, boats beside it"),
                  scene("the cairn's trees", "rock", [82, 189, 98, 203], "one great tree among graves"),
                  scene("standing stones", "ruin", [10, 21, 30, 39], "a stone ring in the corner"),
                  scene("the eastern rocks", "rock", [228, 68, 240, 88], "bare rock over the edge")]}
    m.nooks("isle", "rock", (90, 92, 7, 6), (142, 90, 7, 6), (92, 136, 7, 5))
    m.finish("moor_push", "grove", [
        ("the west road", [(12, 116), (34, 116), (60, 116), (82, 116), (98, 114)]), ("the east road", [(138, 112), (158, 116), (178, 126), (200, 126), (226, 130)]),
        ("the abbey road", [(152, 94), (164, 79), (178, 68), (196, 76), (196, 54)]), ("the ford road", [(116, 130), (116, 156), (90, 158), (72, 178), (50, 176)]),
        ("the northern ring", [(28, 92), (36, 66), (54, 34), (92, 24)]), ("the chapel road", [(176, 66), (148, 44), (134, 32), (98, 32)]),
        ("the eastern ring", [(212, 130), (218, 156), (196, 160), (176, 164), (152, 180), (150, 210)]), ("the southern ring", [(48, 172), (60, 158), (30, 156), (22, 176)]),
        ("the hill's back", [(74, 206), (98, 206), (110, 212), (150, 214)]), ("the heart's road", [(152, 214), (170, 212), (196, 210)])],
        [("the north bridge", "bridge", 117, 33, 7, "an old stone bridge, one rail gone"), ("the southern bridge", "bridge", 130, 213, 7, "planks on piles, mended many times"), ("the abbey's yard", "ruin", 184, 78, 6, "graves and a broken arch"), ("the western shore", "crossroads", 44, 116, 6, "two posts with dead lanterns where the bridge begins"), ("the eastern shore", "crossroads", 198, 124, 6, "the same posts, torn out")])


def mesa():
    """Rock with canyons in it: the bell's court in the middle, where three canyons end, and the base on a shelf south of it."""
    m = Push(311, "mesa")
    m.blob(120, 110, 31, 25)
    m.path([(100, 112), (40, 112)], 10); m.blob(36, 112, 22, 20); m.path([(34, 104), (30, 48)], 10); m.blob(36, 42, 23, 21); m.path([(34, 120), (32, 168)], 10); m.blob(34, 172, 22, 21); m.path([(36, 184), (50, 212), (84, 214)], 9.5)
    m.path([(122, 96), (126, 58), (110, 30)], 10.5); m.blob(104, 27, 27, 18)
    m.path([(140, 114), (198, 116)], 10); m.blob(202, 116, 22, 20); m.path([(206, 104), (212, 78), (208, 56)], 10); m.path([(206, 124), (210, 160)], 10); m.blob(209, 168, 22, 18); m.path([(210, 176), (212, 212)], 10); m.blob(211, 211, 21, 20); m.path([(200, 214), (150, 214)], 9.5)
    m.blob(128, 72, 13, 12); m.path([(120, 126), (120, 144)], 10); m.path([(112, 30), (164, 30)], 8)
    m.poly([(84, 170), (100, 164), (146, 164), (156, 172), (158, 200), (150, 224), (96, 226), (82, 212)], HIGH, 0.7)   # the base's shelf
    m.poly([(58, 62), (88, 60), (92, 88), (58, 92)], HIGH, 0.7)                                                       # the western shelf
    m.poly([(152, 52), (184, 52), (184, 82), (152, 84)], HIGH, 0.7)                                                   # the eastern shelf
    m.poly([(180, 8), (232, 8), (232, 52), (180, 54)], HIGH, 0.7)                                                     # the heart
    m.blob(120, 96, 13, 6, VOID)                                                                                      # the temple, north of the bell
    for q in ((14, 84, 6, 9), (226, 92, 6, 7), (18, 140, 6, 6), (230, 190, 6, 7), (76, 12, 7, 6)):
        m.blob(*q, VOID)
    m.border(4)
    m.part()
    for r in ((120, 142, 120, 168, 7), (66, 212, 87, 206, 6.5), (172, 212, 153, 206, 6.5), (72, 108, 72, 88, 6), (40, 74, 60, 74, 6), (136, 66, 154, 66, 6), (170, 108, 170, 80, 6), (210, 72, 210, 50, 7), (162, 30, 183, 30, 7)):
        m.ramp(*r)
    m.base(112, 194, "w", True)
    m.base(142, 184, "e"); m.base(31, 180, "w")
    m.part()
    for g in (("bull", 132, 212), ("bull", 104, 218), ("bull", 104, 128), ("hexer", 140, 126), ("bull", 62, 116), ("brothers", 48, 198), ("brothers", 212, 90), ("hexer", 186, 124)):
        m.camp(*g)
    at = {"the broken stair": (89, 112), "the slot": (128, 70), "the columns": (162, 116), "the canyon's bend": (36, 112), "the eastern gate": (203, 117), "the western shelf": (75, 76), "the eastern shelf": (168, 67), "the last well": (34, 172),
          "the sand pit": (53, 210), "the tombs": (209, 168), "the quarry road": (182, 214), "the west feeder": (36, 42), "the north feeder": (102, 27), "the east feeder": (211, 210), "the heart of the Blight": (206, 30)}
    for n, _, _, size, tier in m.plan["holds"]:
        m.hold(n, *at[n], size, tier)
    m.gates = [("the stairs to the bell", 120, 155, 14), ("the west gate", 76, 209, 13), ("the east gate", 163, 209, 13)]
    m.ways = [("west", [(34, 56), (36, 108), (80, 112), (106, 116), (118, 138), (120, 166)]), ("north", [(104, 34), (126, 58), (138, 90), (138, 116), (122, 138), (120, 166)]), ("east", [(212, 200), (206, 126), (162, 114), (136, 120), (122, 138), (120, 166)]), ("the Bellbreaker", [(210, 60), (212, 78), (204, 110), (162, 114), (132, 116), (120, 138), (120, 166)])]
    m.more = {"waves": [{"from": w[1][0], "to": 0} for w in m.ways], "camps": [[80, 112, .8], [162, 116, .8], [126, 74, 1.0], [34, 140, 1.0], [208, 146, 1.2]],
              "objectives": [[120, 116], [36, 112], [203, 117], [102, 27]], "enemy": {"halls": [[206, 30]], "spines": [], "spores": []},
              "sights": [
                  sight("the bell's court", 120, 118, "a great fight before the bell", True),
                  sight("the canyon's bend", 36, 114, "a fortress where two canyons meet", True),
                  sight("the eastern gate", 204, 118, "two pillars, room for two armies", True),
                  sight("the first base", 114, 196, "a base at work on its shelf"),
                  sight("the stairs to the bell", 120, 154, "wide stairs up from the court"),
                  sight("the western canyon", 32, 78, "strata on both sides, late sun"),
                  sight("the slot", 126, 74, "a narrow canyon in deep shade"),
                  sight("the eastern shelf", 168, 68, "a shelf with a look into two canyons"),
                  sight("the last well", 34, 174, "a second base worth a fight"),
                  sight("the heart of the Blight", 206, 32, "its great hall on a red mesa")], "scenery": [
                  scene("the old temple", "ruin", [106, 88, 134, 104], "steps, columns, a broken roof, its gate to the bell"),
                  scene("the western wall", "rock", [44, 124, 96, 164], "the highest cliffs of the map"),
                  scene("the eastern wall", "rock", [146, 126, 196, 162], "strata, arches"),
                  scene("the hanging tombs", "ruin", [50, 176, 80, 200], "doors cut into the rock"),
                  scene("the quarry", "ruin", [162, 172, 192, 200], "blocks half cut out of the rock"),
                  scene("the spire", "rock", [66, 30, 84, 56], "a needle of rock"),
                  scene("the western columns", "ruin", [6, 74, 22, 94], "columns cut out of the wall"),
                  scene("the watch stones", "ruin", [218, 84, 234, 100], "a ring of cut stone"),
                  scene("the eastern tomb", "ruin", [222, 182, 238, 198], "a tomb with its door open"),
                  scene("the dry fall", "rock", [10, 133, 26, 147], "where a river once came down"),
                  scene("the northern wall", "rock", [132, 40, 178, 52], "red rock with swallows' holes"),
                  scene("the abyss", "chasm", [0, 228, 240, 240], "south of the shelf the land ends"),
                  scene("the two brothers", "rock", [140, 88, 160, 104], "two towers of rock side by side"),
                  scene("the swallows' wall", "rock", [56, 2, 78, 22], "red rock full of nests"),
                  scene("the far towers", "ruin", [140, 2, 176, 20], "a fort of somebody older, nobody in it"),
                  scene("the corner mesa", "rock", [2, 2, 18, 24], "a red table with one tree on it"),
                  scene("the sunken stairs", "ruin", [84, 124, 102, 144], "stairs that end in the sand")]}
    m.nooks("shelf", "rock", (90, 176, 6, 6), (152, 220, 6, 6), (126, 220, 8, 5))
    m.finish("mesa_push", "stones", [
        ("the western canyon", [(36, 48), (30, 78), (34, 108)]), ("the western way", [(38, 112), (80, 112), (104, 114)]), ("the lower western canyon", [(34, 120), (32, 160), (38, 188), (54, 212), (68, 212)]),
        ("the slot", [(108, 34), (126, 58), (136, 88), (136, 110)]), ("the eastern way", [(136, 116), (162, 114), (200, 116)]), ("the eastern canyon", [(206, 108), (212, 78), (210, 50)]),
        ("the lower eastern canyon", [(206, 124), (210, 160), (212, 206), (176, 214)]), ("the bell's court", [(106, 116), (120, 124), (134, 116)]), ("the stairs", [(120, 126), (120, 150), (120, 172)]), ("the north gate", [(118, 30), (150, 30), (190, 30)])],
        [("the temple's front", "objective", 120, 114, 11, "a paved court before the temple, the bell in its middle")])

if __name__ == "__main__":
    for n in [a for a in sys.argv[1:] if a != "draft"] or ["foundry", "moor", "mesa"]:
        globals()[n]()
