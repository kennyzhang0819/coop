#!/usr/bin/env python3
"""The layouts to push into, before they are cells: python3 tools/plans.py writes docs/images/maps/<name>-push.jpg and prints the tables of
docs/strongholds.md. PLANS is what tools/maps_large.py builds from. Cells of 240x240, x to the right, y down."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
K = 6  # pixels a cell
VOID, WATER, LOW, HIGH, RAMP, RAIL = "#15121c", "#1d536f", "#7b6a55", "#bba988", "#e3c26c", "#54506a"
INK = {"small": "#ff9a5a", "strong": "#ff4d3d", "heart": "#c02bff"}
BODIES = {"small": "10 to 15 bodies, 2 or 3 guns", "strong": "25 to 40, 6 to 10 guns", "heart": "60 and more, 12 guns"}

# land, in the order it is painted: (what, "box", x0, y0, x1, y1) | (what, "egg", x, y, rx, ry) | (what, "way", width, [points])
PLANS = {
    "moor": {
        "title": "The Long Night, the moor: in the middle, on an isle; out by day, home by night",
        "land": [
            (LOW, "box", 8, 8, 232, 232),
            (WATER, "way", 15, [(118, 0), (112, 30), (116, 58)]), (WATER, "egg", 120, 120, 59, 62), (LOW, "egg", 120, 120, 43, 46),
            (WATER, "way", 15, [(126, 180), (132, 210), (126, 240)]),
            (HIGH, "egg", 114, 114, 27, 26),
            (RAMP, "way", 12, [(114, 141), (114, 151)]), (RAMP, "way", 12, [(141, 112), (151, 112)]), (RAMP, "way", 12, [(87, 114), (77, 114)]),
            (LOW, "way", 13, [(80, 116), (56, 116)]), (LOW, "way", 13, [(146, 88), (164, 70)]), (LOW, "way", 13, [(160, 126), (184, 126)]), (LOW, "way", 13, [(92, 156), (76, 174)]),
            (HIGH, "egg", 198, 42, 27, 24), (RAMP, "way", 12, [(178, 62), (170, 72)]), (RAMP, "way", 12, [(200, 66), (200, 76)]),
            (HIGH, "egg", 54, 204, 26, 19), (RAMP, "way", 12, [(76, 192), (84, 184)]), (RAMP, "way", 12, [(38, 188), (36, 178)]),
            (HIGH, "egg", 206, 204, 28, 26), (RAMP, "way", 12, [(186, 184), (178, 176)]), (RAMP, "way", 12, [(177, 212), (167, 214)]),
            (VOID, "egg", 222, 108, 9, 14), (VOID, "egg", 84, 52, 9, 6), (VOID, "egg", 168, 184, 6, 8), (VOID, "egg", 30, 130, 8, 9), (VOID, "egg", 156, 26, 8, 6),
        ],
        "start": (114, 112), "expansions": [("first expansion", 136, 145, "inside the water, below the rise"), ("second expansion", 46, 48, "held by foes")],
        "gates": [("west bridge", 68, 116, 13), ("north east bridge", 155, 79, 13), ("east bridge", 172, 126, 13), ("south west ford", 84, 165, 13)],
        "goals": [("its houses stand in every stronghold: all must burn", 0, 0)],
        "holds": [
            ("the mill", 42, 104, "small", 1), ("the abbey", 178, 82, "small", 1), ("the cairn", 62, 166, "small", 1), ("the heath", 200, 132, "strong", 2),
            ("the standing stones", 22, 78, "small", 2), ("the orchard", 46, 58, "strong", 2), ("the ferry", 92, 22, "small", 3), ("the barrow", 200, 38, "strong", 3),
            ("the chapel", 142, 36, "small", 2), ("the bog", 28, 158, "small", 2), ("gallows hill", 52, 204, "strong", 3), ("the lower bridge", 104, 214, "small", 3),
            ("the black pool", 216, 156, "small", 3), ("the gate of the ring", 180, 162, "strong", 4), ("the dead forest", 152, 214, "small", 4), ("the heart of the Blight", 208, 206, "heart", 5)],
        "roads": [("west", [(14, 116), (68, 116), (88, 114)]), ("north east", [(196, 62), (172, 64), (146, 88), (134, 104)]), ("east", [(226, 132), (172, 126), (140, 112)]), ("south west", [(54, 186), (84, 165), (114, 140)])]},
    "mesa": {
        "title": "The Old Bell, the mesa: the bell in the middle, the base beside it behind three gates",
        "land": [
            (LOW, "egg", 120, 112, 28, 24),
            (LOW, "way", 18, [(100, 112), (40, 112)]), (LOW, "egg", 36, 112, 20, 18), (LOW, "way", 17, [(34, 104), (30, 48)]), (LOW, "egg", 34, 42, 22, 20), (LOW, "way", 17, [(34, 120), (32, 168)]), (LOW, "egg", 34, 172, 21, 20), (LOW, "way", 14, [(38, 184), (52, 214), (84, 216)]),
            (LOW, "way", 18, [(122, 96), (126, 58), (108, 30)]), (LOW, "egg", 104, 26, 25, 17),
            (LOW, "way", 18, [(140, 114), (198, 116)]), (LOW, "egg", 200, 116, 20, 18), (LOW, "way", 17, [(204, 104), (212, 78), (206, 44)]), (LOW, "way", 17, [(204, 124), (208, 160)]), (LOW, "egg", 208, 168, 20, 16), (LOW, "way", 17, [(208, 176), (212, 212)]), (LOW, "egg", 208, 212, 22, 18), (LOW, "way", 14, [(196, 216), (164, 212)]),
            (HIGH, "egg", 118, 186, 40, 30), (RAMP, "way", 13, [(118, 158), (119, 142)]), (RAMP, "way", 12, [(80, 206), (72, 214)]), (RAMP, "way", 12, [(156, 202), (168, 212)]),
            (HIGH, "egg", 72, 76, 18, 17), (RAMP, "way", 12, [(70, 91), (70, 104)]), (RAMP, "way", 12, [(56, 72), (42, 68)]),
            (HIGH, "egg", 166, 68, 18, 16), (RAMP, "way", 12, [(150, 66), (134, 62)]), (RAMP, "way", 12, [(170, 82), (174, 106)]),
            (HIGH, "egg", 202, 32, 29, 24), (RAMP, "way", 12, [(208, 54), (210, 66)]), (RAMP, "way", 12, [(174, 30), (130, 28)]),
        ],
        "start": (114, 190), "expansions": [("first expansion", 142, 186, "on the same shelf, behind the east gate"), ("second expansion", 32, 182, "held by foes")],
        "gates": [("the stairs to the bell", 118, 150, 13), ("the west gate", 76, 210, 12), ("the east gate", 162, 208, 12)],
        "goals": [("THE BELL", 120, 112)],
        "holds": [
            ("the broken stair", 80, 112, "small", 1), ("the slot", 124, 74, "small", 1), ("the columns", 164, 114, "small", 1),
            ("the canyon's bend", 36, 112, "strong", 2), ("the eastern gate", 202, 114, "strong", 2), ("the western shelf", 72, 74, "small", 2), ("the eastern shelf", 166, 66, "small", 3),
            ("the last well", 32, 166, "strong", 3), ("the sand pit", 58, 214, "small", 2), ("the tombs", 208, 166, "strong", 3), ("the quarry road", 178, 214, "small", 2),
            ("the west feeder", 34, 40, "strong", 4), ("the north feeder", 102, 25, "strong", 4), ("the east feeder", 212, 212, "strong", 4), ("the heart of the Blight", 204, 30, "heart", 5)],
        "roads": [("west", [(34, 52), (36, 108), (104, 112)]), ("north", [(104, 30), (126, 58), (121, 96)]), ("east", [(212, 204), (206, 126), (138, 114)]), ("the Bellbreaker", [(206, 44), (212, 76), (204, 110)])]},
    "foundry": {
        "title": "Night Freight, the foundry: from the lower right corner along three lines of rails",
        "land": [
            (LOW, "box", 6, 148, 234, 234), (VOID, "box", 6, 190, 20, 234), (VOID, "box", 158, 176, 234, 184),
            (HIGH, "box", 166, 180, 234, 234), (VOID, "box", 160, 180, 166, 234), (RAMP, "box", 196, 168, 209, 184), (RAMP, "box", 154, 204, 170, 217),
            (LOW, "box", 6, 84, 234, 124), (LOW, "box", 32, 120, 46, 152), (LOW, "box", 112, 120, 127, 152), (LOW, "box", 192, 120, 206, 152),
            (LOW, "box", 6, 10, 234, 62), (RAMP, "box", 88, 58, 102, 88), (RAMP, "box", 142, 58, 156, 88), (HIGH, "box", 196, 62, 234, 92), (RAMP, "box", 186, 72, 198, 85), (RAMP, "box", 206, 52, 219, 64),
            (HIGH, "box", 6, 10, 62, 54), (RAMP, "box", 60, 28, 72, 42), (RAMP, "box", 28, 52, 42, 64), (LOW, "box", 6, 58, 50, 66),
            (HIGH, "box", 76, 198, 112, 232), (RAMP, "box", 86, 186, 99, 200), (VOID, "box", 20, 204, 34, 234), (VOID, "box", 130, 186, 146, 196), (VOID, "box", 56, 86, 68, 93), (VOID, "box", 108, 10, 132, 19), (VOID, "box", 174, 86, 184, 92),
            (RAIL, "box", 0, 158, 240, 163), (RAIL, "box", 0, 104, 240, 109), (RAIL, "box", 0, 40, 240, 45)],
        "start": (208, 208), "expansions": [("first expansion", 134, 214, "below the west ramp"), ("second expansion", 216, 77, "on a height, held by foes")],
        "gates": [("the north ramp", 202, 176, 13), ("the west ramp", 162, 210, 13)],
        "goals": [("LINE 1: trains 1 to 3", 212, 160), ("LINE 2: trains 4 to 6", 226, 106), ("LINE 3: trains 7 and 8", 222, 42)],
        "holds": [
            ("the signal box", 158, 156, "small", 1), ("the scales", 104, 170, "small", 1), ("the western yard", 46, 172, "strong", 2), ("the slag bank", 94, 216, "small", 2),
            ("the eastern bridge", 198, 114, "strong", 2), ("the middle bridge", 120, 112, "strong", 3), ("the western bridge", 40, 112, "small", 3), ("the coke ovens", 160, 98, "small", 2), ("the wreck", 78, 98, "small", 3),
            ("the furnace height", 216, 76, "strong", 3), ("the long ramp", 149, 47, "strong", 4), ("the cold ramp", 95, 47, "strong", 4),
            ("the crane yard", 186, 30, "small", 4), ("the north works", 122, 31, "small", 4), ("the heart of the Blight", 32, 30, "heart", 5)],
        "roads": [("along line 1", [(6, 156), (150, 156), (202, 166), (202, 186)]), ("over the eastern bridge", [(232, 98), (199, 112), (199, 150), (202, 186)]), ("from the south west", [(28, 190), (70, 182), (120, 192), (150, 208), (176, 210)])]},
}


def font(px):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, px)
    return ImageFont.load_default(px)


def draw(name, p):
    im = Image.new("RGB", (240 * K, 240 * K + 130), VOID)
    d = ImageDraw.Draw(im)
    s = lambda v: [q * K for q in v]

    def egg(x, y, rx, ry, **kw):
        d.ellipse(s((x - rx, y - ry, x + rx, y + ry)), **kw)

    def way(wide, pts, fill):
        d.line([tuple(s(q)) for q in pts], fill=fill, width=int(wide * K), joint="curve")

    for l in p["land"]:
        if l[1] == "box":
            d.rectangle(s(l[2:6]), fill=l[0])
        elif l[1] == "egg":
            egg(*l[2:6], fill=l[0])
        else:
            way(l[2], l[3], l[0])

    def say(x, y, text, col="#ffffff", px=17):
        x = min(max(x * K, len(text) * px * 0.31 + 4), 240 * K - len(text) * px * 0.31 - 4)
        d.text((x, y * K), text, font=font(px), fill=col, anchor="mm", stroke_width=3, stroke_fill="#000000")

    for _, pts in p["roads"]:
        q = [tuple(s(v)) for v in pts]
        d.line(q, fill="#ffdf52", width=7, joint="curve")
        (x0, y0), (x1, y1) = q[-2:]
        n = max(1.0, ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5)
        ux, uy = (x1 - x0) / n, (y1 - y0) / n
        d.polygon([(x1 + ux * 24, y1 + uy * 24), (x1 - uy * 14, y1 + ux * 14), (x1 + uy * 14, y1 - ux * 14)], fill="#ffdf52")
    R = {"small": 9, "strong": 14, "heart": 20}
    for n, x, y, size, tier in p["holds"]:
        egg(x, y, R[size], R[size], outline=INK[size], width=7)
        for i in range({"small": 3, "strong": 8, "heart": 12}[size]):  # its guns, toward us and round it
            import math
            a = math.atan2(p["start"][1] - y, p["start"][0] - x) + (i - {"small": 1, "strong": 3.5, "heart": 5.5}[size]) * 0.42
            r = R[size] * (0.82 if i % 2 else 0.6)
            gx, gy = (x + r * math.cos(a)) * K, (y + r * math.sin(a)) * K
            d.rectangle((gx - 6, gy - 6, gx + 6, gy + 6), fill=INK[size], outline="#000000")
        say(x, y, str(tier), INK[size], 26)
        say(x, y + 4, n, px=15)
    for n, x, y, t in p["expansions"]:
        egg(x, y, 4, 4, fill="#ffffff", outline="#000000", width=3)
        say(x, y - 6, n, "#ffffff", 16)
    for n, x, y, wide in p["gates"]:
        egg(x, y, wide / 2 + 1, wide / 2 + 1, outline="#57e0ff", width=6)
        say(x, y, n, "#57e0ff", 15)
    for n, x, y in p["goals"]:
        if x:
            if n.isupper():
                egg(x, y, 4, 4, fill="#ffd23c", outline="#000000", width=3)
            say(x, y - (7 if n.isupper() else 0), n, "#ffd23c", 20)
    x, y = p["start"]
    egg(x, y, 5, 5, fill="#2f8cff", outline="#ffffff", width=4)
    say(x, y - 8, "START", "#9cc8ff", 22)
    d.rectangle((0, 240 * K, 240 * K, 240 * K + 130), fill="#0c0a11")
    d.text((16, 240 * K + 14), p["title"], font=font(24), fill="#ffffff")
    x = 16
    for col, text in ((INK["small"], "small stronghold"), (INK["strong"], "strong"), (INK["heart"], "heart"), ("#57e0ff", "gate of ours"), ("#ffdf52", "roads of the waves"), ("#ffffff", "expansion"), ("#ffd23c", "goal")):
        d.rectangle((x, 240 * K + 62, x + 20, 240 * K + 82), fill=col)
        d.text((x + 28, 240 * K + 72), text, font=font(18), fill="#dddddd", anchor="lm")
        x += 60 + len(text) * 11
    d.text((16, 240 * K + 108), "The number in a stronghold: how strong, 1 to 5. Pale ground is high, yellow are ramps. A screen is 36 by 21 cells.", font=font(18), fill="#aaaaaa", anchor="lm")
    im.resize((1080, int(im.size[1] * 0.75)), Image.LANCZOS).save(os.path.join(HERE, "../docs/images/maps", name + "-push.jpg"), quality=84)


if __name__ == "__main__":
    for name, p in PLANS.items():
        draw(name, p)
        for n, x, y, size, tier in p["holds"]:
            print("| %s | %s | %d, %d | %d |" % (n, size, x, y, tier))
        sizes = [h[3] for h in p["holds"]]
        print(name, len(sizes), {k: sizes.count(k) for k in BODIES})
