"""The Thornblade: a seed pod for a head, split along a seam of sap, antlers, a blade that is a leaf. From behind: a cloak of
great leaves with their ribs, a thorn on each shoulder, the pod closed."""
from walker import *
from fall import *
import plants
from plants import petal, thorn, vine, claw_foot, BARK, FERN, AMBER, LEAFBLADE

CELL, FOOT = 63, 41
ROWS = [
    "...........b.b.b......",
    "......bccdccdccdcd....",
    "..12bcddddddddddddd...",
    "23h4ijjjjjjjjjjjjjjje.",
    "12g3bbbbbbbbbbbbbccd..",
    "..12abaabaabaabaabb...",
    ".....a..a..a..a.......",
]
FOLD = [  # shorter by nature at 0.86
    ".........b.b.b.....",
    ".....bccdccdccd....",
    ".12bcddddddddddd...",
    "23hijjjjjjjjjjjjje.",
    "12gbbbbbbbbbbbbcd..",
    ".12abaabaabaabb....",
    "....a..a..a..a.....",
]


class Thornblade(Look):
    make, kind, classes = plants.thornblades, "thornblade", (plants.Briar,)
    geo, k = dict(rig.ARMOR, neck=(9, 0), body=(7, 9), stand=(5, 13), step=4.0), 0.86
    ramps = (FERN, BARK, "bone", AMBER)
    head_z, body_z, hip_z, hip_s, sh_z, sh_s, head_f = 12, 5, 6, 3.2, 11.5, 4.2, 1.6
    slope = 0.42
    spread = 4.6
    weapon = (FOLD, (BARK, FERN, AMBER), (1, 3))
    lead = 3.4
    leads = {"up": 6.6, "back": 4.6}
    HEAD = {
        "back": ((4, 9), [
            "....Ab....",
            "...Acdb...",
            "..AbcddA..",
            ".AbbcAdeA.",
            ".AabcAddl.",
            "AaabcAcdl.",
            "AaabbAccm.",
            ".AabbAcA..",
            "..AabbA...",
            "...AAA....",
        ]),
        "up": ((4, 9), [
            "....Ab...",
            "...AcdA..",
            "..AbAdeA.",
            ".AabAcdeA",
            ".AabAcdeA",
            "AaabAcddA",
            "AaabAbcdA",
            ".AabAbcA.",
            "..AaAbA..",
            "...AAA...",
        ]),
        "front": ((4, 9), [
            "....de....",
            "...cdde...",
            "..bccmde..",
            ".AbccmddA.",
            ".AbclnddeA",
            "AabcloodeA",
            "AabcloodeA",
            ".AbcclnddA",
            "..AbcmdA..",
            "...AbbA...",
        ]),
        "down": ((4, 9), [
            "....de...",
            "...cmde..",
            "..Acmde..",
            ".AbcmddA.",
            ".AblnmdeA",
            "AabnoodeA",
            "AabnoodeA",
            ".AblnmdA.",
            "..AbmcA..",
            "...AAA...",
        ]),
    }
    BODY = {
        "back": ((4, 6), ["..bccdd..", ".abbccddd", ".abbbccdd", "..abbccd.", "..aabbcc.", "..122233.", ".0122334."]),
        "up": ((4, 6), ["..bccdd..", ".abbccddd", ".abbbccdd", "..abbccd.", "..aabbcc.", "..122233.", ".0122334."]),
        "front": ((4, 6), ["..bcddee.", ".abclndde", ".ablnomde", "..aclnmd.", "..abclcd.", "..222334.", ".0122334."]),
        "down": ((4, 6), ["..bcddee.", ".abclndde", ".ablnomde", "..alnmcd.", "..abclcd.", "..222334.", ".0122334."]),
    }

    def legs(self, sc, hip, foot, near, dark):
        q = [sc.way.at(*p) for p in (hip, ((hip[0] + foot[0]) / 2 + 1.2, foot[1] * 1.1, (hip[2] + foot[2]) / 2 + 0.6), (foot[0], foot[1], foot[2] + 1.5))]
        sc.add(sc.way.far(foot[0], foot[1]) - near, lambda f: vine(f, q, 2.9, 1.8, BARK, dark))

    def boots(self, sc, f, s, z, near, dark):
        x, y = sc.way.at(f, s, z)
        x, y = round(x), round(y)

        def draw(g):
            g.paint({(x + i, y - 1): (BARK, max(1, c - dark)) for i, c in ((-1, 2), (0, 3), (1, 3))})
            g.paint({(x + i, y): (BARK, max(1, c - dark)) for i, c in ((-2, 2), (-1, 3), (0, 2), (1, 3), (2, 3))})
            tips = ((-2, 1), (0, 1), (2, 1)) if sc.way.n < 0 else ((-3, 0), (3, 0))
            g.dot("bone", 4 - dark, *[(x + i, y + j) for i, j in tips])
        sc.add(sc.way.far(f, s) - near, draw)

    def hands(self, sc, at, near, dark):
        x, y = (round(v) for v in sc.way.at(*at))
        sc.add(sc.way.far(at[0], at[1]) - near, lambda f: f.paint({(x, y): (BARK, 4 - dark), (x + 1, y): (BARK, 4 - dark), (x, y + 1): (BARK, 2), (x + 1, y + 1): (BARK, 3 - dark), (x + 2, y + 1): ("bone", 4 - dark)}))

    def arms(self, sc, sh, h, near, dark):
        sag = max(0.0, 6 - math.dist(sh, h)) * 0.5
        q = [sc.way.at(*p) for p in (sh, ((sh[0] + h[0]) / 2, (sh[1] + h[1]) / 2 + (1 if h[1] > 0 else -1), (sh[2] + h[2]) / 2 - sag), h)]
        far = (sc.way.far(*sh[:2]) + sc.way.far(*h[:2])) / 2
        sc.add(far - near, lambda f: vine(f, q, 2.7, 2.1, BARK, dark))

    def over(self, sc, at, p, view):
        w = lambda i, a=6: plants.sw(p.t, i * 0.17, a) + (6 if p.d[0] > 0 else 0)
        up = sc.way.n > 0
        n = sc.way
        # skirt of leaves
        for i, (f, s) in enumerate(((0.6, 3.0), (0.6, -3.0), (1.6, 0.2))):
            x, y = n.at(*at(f, s, 6))
            d = 90 + (18 if x < 0 else -18 if x > 1 else 0) + w(i, 6)
            sc.add((-6.5 if up else -0.5) - i * 0.1, lambda g, x=x, y=y, d=d, i=i: petal(g, x, y, d, 4.4, 3.2, FERN, dark=0.5 - i * 0.2))
        # shoulder leaves, a thorn on each
        for s in (4.2, -4.2):
            x, y = n.at(*at(-0.4, s, 12.4))
            far = n.far(-0.4, s) > 0.5
            d = 158 if x < 0 else 22
            sc.add((1 if far and not up else -8.4 if up else -2.2), lambda g, x=x, y=y, d=d, far=far: (petal(g, x, y, d - (8 if x < 0 else -8), 5.6, 4.4, FERN, rib=True, dark=0.6 if far else 0), thorn(g, x + (-1 if x < 0 else 1), y - 1, -112 if x < 0 else -68, 3.6, 2.2, "bone")))
        if up:  # the cloak: five leaves, the middle one last
            x, y = n.at(*at(-2.0, 0, 12.6))
            back = 0 if view == "up" else -1
            for i, (d, L, W, o, dk) in enumerate(((146, 9, 4.4, -2, 0.6), (40, 8.4, 4.4, 2.4, 0.4), (118, 10.4, 5.0, -1.4, 0.2), (66, 10, 5.0, 1.6, 0.0), (92 + back * -6, 11, 5.4, 0, -0.4))):
                sc.add(-9 - i * 0.05, lambda g, d=d, L=L, W=W, o=o, i=i, dk=dk: petal(g, x + o, y, d + w(i, 5), L, W, FERN, rib=True, dark=dk))
        else:
            x, y = n.at(*at(-2.6, 0, 12))
            for i, (d, L) in enumerate(((150, 9.4), (176, 9.8), (204, 8)) if view == "front" else ((150, 8), (186, 7.4), (30, 8), (-6, 7.4))):
                sc.add(8 - i * 0.1, lambda g, d=d, L=L, i=i: petal(g, x, y, d + w(i, 6), L, 4.6, FERN, rib=True, dark=0.7))

    def head_over(self, sc, h, p, view):
        up = sc.way.n > 0
        x, y = h
        spots = {"back": ((2, 2, -128, 8, 3), (6, 1, -80, 7, 2)), "front": ((2, 2, -140, 8, 3), (6, 1, -92, 7.4, 3)), "up": ((2, 2, -126, 7.6, 2), (6, 2, -54, 7.6, -2)), "down": ((2, 2, -126, 7.6, 2), (6, 2, -54, 7.6, -2))}[view]
        for a, b, d, L, bend in spots:
            sc.add(-9.4 if up else -2.9, lambda f, a=a, b=b, d=d, L=L, bend=bend: thorn(f, x + a, y + b, d, L, 2.3, "bone", bend))
        if not up:
            lit = 5 if math.sin(2 * math.pi * p.t) > -0.2 else 4
            sc.add(-3.1, lambda f: f.dot(AMBER, lit, (x + 5, y + 5), (x + 5, y + 6)))


def side():
    """The sap goes out, he dries and falls apart: blade, leaves, pod."""
    a, idle = was("thornblade", 0, "rest"), was("thornblade", 0)
    blade = part(idle, lambda x, y: x > 4 and y < -7 or x > 6)
    body = {q: c for q, c in idle.items() if q not in blade}
    head = part(body, lambda x, y: y < -9 and x > -7)
    rest = {q: c for q, c in body.items() if q not in head}
    dry = lambda px, k: {q: ((BARK if c[0] == FERN and k > 1 else "leather" if c[0] == AMBER and k else c[0]), max(min(1, c[1]), c[1] - (k > 0))) if isinstance(c, tuple) else c for q, c in px.items()}
    out = []
    for i, (hd, hp, bd, bp, sq) in enumerate(((-8, (-1, 0), 14, (1, 1), 1.0), (10, (2, 2), 40, (3, 4), 0.86), (46, (5, 7), 66, (4, 8), 0.62), (88, (9, 11), 78, (4, 11), 0.42), (96, (10, 14), 80, (4, 12), 0.32), (96, (10, 14), 80, (4, 12), 0.3))):
        f = Fig()
        stamp(f, dry(squash(rest, sq), i // 2))
        b = tilt(blade, (4, -8), bd, bp)
        stamp(f, dry(shift(b, 0, min(0, 1 - max(y for _, y in b))), max(0, i - 3)))
        h = tilt(head, (0, -10), hd, hp)
        stamp(f, dry(shift(h, 0, min(0, 1 - max(y for _, y in h))), i // 2))
        for j in range(6 if 0 < i < 5 else 3):  # leaves come down
            x, y = -9 + j * 4 + round(2 * math.sin(i + j)), min(0, -16 + i * 4 + (j * 5) % 7)
            f.dot(FERN, 3 - (j + i) % 2, (x, y), (x + 1, y)); f.dot(FERN, 1, (x + 1, y + (y < 0)))
        out.append(f)
    return {"clips": {"death": out}, "cell": 63, "foot": 44}


def views():
    me = Thornblade()
    return {"side": side(), **{v: me.view(v) for v in ("back", "front", "up", "down")}}
